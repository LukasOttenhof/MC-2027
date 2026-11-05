"""Mine each sample repo's README as of the collection date (README baseline, step 1).

For every distinct repo in out/sample_canonical.parquet:
  a. GET /repos/{owner}/{repo}/commits?until=2026-07-23T23:59:59Z&per_page=1  -> SHA
  b. GET /repos/{owner}/{repo}/readme?ref={sha}                              -> base64 content
Every completed response (including 404/409/451) is cached in out/readme_cache/, so re-running
resumes where it stopped; network errors and 5xx are retried, not cached.
Rate limits: on 403/429 with an exhausted quota or Retry-After, sleep until reset and retry.

Usage:  python mine_readmes.py   (token from GITHUB_TOKEN, or GITHUB_TOKEN=... in .env)
Outputs: out/readmes.parquet (one row per repo), out/readme_failures.csv, out/readme_mining.md
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
CACHE = OUT / "readme_cache"
API = "https://api.github.com"
UNTIL = "2026-07-23T23:59:59Z"
MAX_RETRIES = 5


def cache_path(repo, kind):
    return CACHE / f"{repo.replace('/', '__')}.{kind}.json"


def wait_for_reset(headers, attempt):
    retry_after = headers.get("Retry-After")
    if retry_after:
        delay = int(retry_after) + 1
    elif headers.get("X-RateLimit-Remaining") == "0" and headers.get("X-RateLimit-Reset"):
        delay = max(1, int(headers["X-RateLimit-Reset"]) - int(time.time()) + 2)
    else:
        delay = 60 * (attempt + 1)  # secondary rate limit without headers
    print(f"  rate limited; sleeping {delay}s", flush=True)
    time.sleep(delay)


def get(url, token):
    """GET with rate-limit handling. Returns dict(status, final_url, body) or None on persistent errors."""
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "msr2027-skills-readme-miner"})
    for attempt in range(MAX_RETRIES):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = {"status": resp.status, "final_url": resp.geturl(),
                          "body": json.loads(resp.read().decode("utf-8"))}
                if resp.headers.get("X-RateLimit-Remaining") == "0":
                    wait_for_reset(resp.headers, attempt)
                return result
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            rate_limited = e.code == 429 or (e.code == 403 and (
                e.headers.get("X-RateLimit-Remaining") == "0" or e.headers.get("Retry-After")
                or "rate limit" in body.lower()))
            if rate_limited:
                wait_for_reset(e.headers, attempt)
                continue
            if e.code >= 500:
                time.sleep(5 * (attempt + 1))
                continue
            try:
                parsed = json.loads(body)
            except json.JSONDecodeError:
                parsed = {"raw": body[:2000]}
            return {"status": e.code, "final_url": url, "body": parsed}
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            print(f"  network error ({e}); retrying", flush=True)
            time.sleep(5 * (attempt + 1))
    return None


def cached_get(repo, kind, url, token):
    path = cache_path(repo, kind)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    result = get(url, token)
    if result is not None:
        result["request_url"] = url
        path.write_text(json.dumps(result), encoding="utf-8")
    return result


def mine_repo(repo, token):
    row = {"repo_full_name": repo, "status": "ok", "reason": "", "sha": None, "renamed_to": None,
           "readme_path": None, "readme_text": None}
    q = urllib.parse.urlencode({"until": UNTIL, "per_page": 1})
    commits = cached_get(repo, "commits", f"{API}/repos/{repo}/commits?{q}", token)
    if commits is None:
        return {**row, "status": "error", "reason": "commits: persistent network/server error (not cached)"}
    if commits["status"] != 200:
        reason = {404: "repo not found (deleted, private or renamed without redirect)",
                  409: "empty repository", 451: "unavailable for legal reasons",
                  403: "access forbidden"}.get(commits["status"], "unexpected status")
        msg = commits["body"].get("message", "") if isinstance(commits["body"], dict) else ""
        return {**row, "status": "failed", "reason": f"commits {commits['status']}: {reason} ({msg})"}
    final = urllib.parse.urlparse(commits["final_url"]).path
    if not final.lower().startswith(f"/repos/{repo.lower()}/"):
        row["renamed_to"] = final
    if not commits["body"]:
        return {**row, "status": "failed", "reason": f"no commits before {UNTIL}"}
    sha = commits["body"][0]["sha"]
    row["sha"] = sha
    readme = cached_get(repo, "readme", f"{API}/repos/{repo}/readme?ref={sha}", token)
    if readme is None:
        return {**row, "status": "error", "reason": "readme: persistent network/server error (not cached)"}
    if readme["status"] != 200:
        reason = "no README at that commit" if readme["status"] == 404 else "unexpected status"
        return {**row, "status": "failed", "reason": f"readme {readme['status']}: {reason}"}
    body = readme["body"]
    row["readme_path"] = body.get("path")
    if body.get("encoding") != "base64" or not body.get("content"):
        return {**row, "status": "failed", "reason": f"README content not inline (encoding={body.get('encoding')}, "
                                                    f"size={body.get('size')})"}
    row["readme_text"] = base64.b64decode(body["content"]).decode("utf-8", errors="replace")
    return row


def load_token():
    """GITHUB_TOKEN from the environment, else from .env next to this script."""
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    env = HERE / ".env"
    if not token and env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() == "GITHUB_TOKEN":
                token = value.strip().strip("'\"")
    return token


def main():
    token = load_token()
    if not token:
        sys.exit("Set GITHUB_TOKEN in the environment or in .env (a read-only token is enough).")
    CACHE.mkdir(parents=True, exist_ok=True)
    repos = sorted(pd.read_parquet(OUT / "sample_canonical.parquet", columns=["repo_full_name"])
                   ["repo_full_name"].unique())
    rows = []
    for i, repo in enumerate(repos, 1):
        rows.append(mine_repo(repo, token))
        if i % 250 == 0 or i == len(repos):
            done = sum(r["status"] == "ok" for r in rows)
            print(f"{i:,}/{len(repos):,} repos, {done:,} READMEs", flush=True)
    df = pd.DataFrame(rows)
    df.to_parquet(OUT / "readmes.parquet", index=False)
    fails = df[df["status"] != "ok"][["repo_full_name", "status", "reason", "sha"]]
    fails.to_csv(OUT / "readme_failures.csv", index=False)

    reasons = (df.loc[df["status"] != "ok", "reason"].str.replace(r" \(.*\)$", "", regex=True)
               .value_counts().rename_axis("reason").reset_index(name="repos"))
    lines = ["## README mining\n",
             f"Repos in the canonical sample: {len(df):,}. README fetched as of {UNTIL}: "
             f"**{int((df['status'] == 'ok').sum()):,}**. Renamed (followed redirect): "
             f"{int(df['renamed_to'].notna().sum()):,}. Failures: {len(fails):,} "
             "(details in out/readme_failures.csv).\n",
             reasons.to_markdown(index=False) if len(reasons) else "No failures.", ""]
    (OUT / "readme_mining.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
