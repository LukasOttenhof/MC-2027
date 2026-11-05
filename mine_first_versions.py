"""Mine the first committed version of every edited skill (final2, Part 1).

Skills: out/sample_canonical_v3.parquet with age_days >= 60 and commit_count > 1.
For each skill:
  a. GET /repos/{owner}/{repo}/commits?path={path}&per_page=100; if there are more pages, jump to the
     rel="last" page from the Link header. Oldest commit = last entry of the last page.
  b. GET /repos/{owner}/{repo}/contents/{path}?ref={oldest sha} -> base64 content.
Every completed response (including 404/409/451) is cached in out/first_version_cache/ (keyed by a hash of
repo + path), so re-running resumes; network errors and 5xx are retried, not cached. Rate limits: sleep
until reset on an exhausted quota, Retry-After or a secondary limit (mine_readmes.wait_for_reset).
rename_mismatch = oldest commit date (author or committer, whichever is closer) differs from the DB's
first_commit_at by more than 1 day (commits?path does not follow renames).

Usage: python mine_first_versions.py   (token from GITHUB_TOKEN or .env)
Outputs: out/first_versions_final2.parquet (one row per skill), out/first_versions_final2_failures.csv,
out/first_versions_final2_mining.md
"""
import base64
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import pandas as pd

from mine_readmes import API, MAX_RETRIES, OUT, load_token, wait_for_reset

CACHE = OUT / "first_version_cache"
LAST_RE = re.compile(r'<([^>]+)>;\s*rel="last"')


def get(url, token):
    """GET with rate-limit handling. Returns dict(status, link, body) or None on persistent errors."""
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "msr2027-skills-first-version-miner"})
    for attempt in range(MAX_RETRIES):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = {"status": resp.status, "link": resp.headers.get("Link", ""),
                          "body": json.loads(resp.read().decode("utf-8"))}
                if resp.headers.get("X-RateLimit-Remaining") == "0":
                    wait_for_reset(resp.headers, attempt)
                return result
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            if e.code == 429 or (e.code == 403 and (e.headers.get("X-RateLimit-Remaining") == "0"
                                                    or e.headers.get("Retry-After") or "rate limit" in body.lower())):
                wait_for_reset(e.headers, attempt)
                continue
            if e.code >= 500:
                time.sleep(5 * (attempt + 1))
                continue
            try:
                parsed = json.loads(body)
            except json.JSONDecodeError:
                parsed = {"raw": body[:2000]}
            return {"status": e.code, "link": "", "body": parsed}
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            print(f"  network error ({e}); retrying", flush=True)
            time.sleep(5 * (attempt + 1))
    return None


def cached_get(key, kind, url, token):
    path = CACHE / f"{key}.{kind}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    result = get(url, token)
    if result is not None:
        result["request_url"] = url
        path.write_text(json.dumps(result), encoding="utf-8")
    return result


def commit_dates(c):
    return [pd.Timestamp(c["commit"][k]["date"]) for k in ("author", "committer") if c["commit"].get(k)]


def mine(repo, path, first_commit_at, token):
    key = hashlib.sha1(f"{repo}\0{path}".encode()).hexdigest()
    row = {"repo_full_name": repo, "path": path, "status": "ok", "reason": "", "oldest_sha": None,
           "oldest_date": None, "api_commits": None, "rename_mismatch": None, "first_version": None}
    q = urllib.parse.urlencode({"path": path, "per_page": 100})
    first = cached_get(key, "commits1", f"{API}/repos/{repo}/commits?{q}", token)
    if first is None:
        return {**row, "status": "error", "reason": "commits: persistent network/server error"}
    if first["status"] != 200:
        reason = {404: "repo not found", 409: "empty repository", 451: "unavailable for legal reasons",
                  403: "access forbidden"}.get(first["status"], "unexpected status")
        return {**row, "status": "failed", "reason": f"commits {first['status']}: {reason}"}
    page, n_pages = first, 1
    m = LAST_RE.search(first.get("link") or "")
    if m:
        last_url = m.group(1)
        n_pages = int(urllib.parse.parse_qs(urllib.parse.urlparse(last_url).query).get("page", ["1"])[0])
        page = cached_get(key, "commitslast", last_url, token)
        if page is None or page["status"] != 200:
            return {**row, "status": "failed", "reason": "commits last page: error"}
    if not page["body"]:
        return {**row, "status": "failed", "reason": "no commits for this path (history rewritten or path moved)"}
    oldest = page["body"][-1]
    row["oldest_sha"] = oldest["sha"]
    row["api_commits"] = (n_pages - 1) * 100 + len(page["body"])
    dates = commit_dates(oldest)
    fc = pd.Timestamp(first_commit_at)
    gap = min(abs((d - fc).total_seconds()) for d in dates) / 86400 if dates else float("nan")
    row["oldest_date"] = str(dates[0]) if dates else None
    row["rename_mismatch"] = bool(gap > 1)
    url = f"{API}/repos/{repo}/contents/{urllib.parse.quote(path)}?ref={oldest['sha']}"
    content = cached_get(key, "contents", url, token)
    if content is None:
        return {**row, "status": "error", "reason": "contents: persistent network/server error"}
    if content["status"] != 200:
        return {**row, "status": "failed", "reason": f"contents {content['status']}: file not found at oldest commit"
                if content["status"] == 404 else f"contents {content['status']}"}
    body = content["body"]
    if not isinstance(body, dict) or body.get("encoding") != "base64" or not body.get("content"):
        return {**row, "status": "failed", "reason": "content not inline (directory, symlink or too large)"}
    row["first_version"] = base64.b64decode(body["content"]).decode("utf-8", errors="replace")
    return row


def main():
    token = load_token()
    if not token:
        sys.exit("Set GITHUB_TOKEN in the environment or in .env.")
    CACHE.mkdir(parents=True, exist_ok=True)
    s = pd.read_parquet(OUT / "sample_canonical_v3.parquet",
                        columns=["repo_full_name", "path", "first_commit_at", "age_days", "commit_count"])
    s = s[(s["age_days"] >= 60) & (s["commit_count"] > 1)].reset_index(drop=True)
    rows = []
    for i, r in enumerate(s.itertuples(index=False), 1):
        rows.append(mine(r.repo_full_name, r.path, r.first_commit_at, token))
        if i % 250 == 0 or i == len(s):
            print(f"{i:,}/{len(s):,} skills, {sum(x['status'] == 'ok' for x in rows):,} first versions", flush=True)
    df = pd.DataFrame(rows).merge(s[["repo_full_name", "path", "commit_count", "first_commit_at"]],
                                  on=["repo_full_name", "path"])
    df.to_parquet(OUT / "first_versions_final2.parquet", index=False)
    fails = df[df["status"] != "ok"][["repo_full_name", "path", "status", "reason"]]
    fails.to_csv(OUT / "first_versions_final2_failures.csv", index=False)
    ok = df[df["status"] == "ok"]
    reasons = fails["reason"].value_counts().rename_axis("reason").reset_index(name="skills")
    lines = ["### First-version mining\n",
             f"Edited skills (v3 sample, age_days >= 60, commit_count > 1): {len(df):,}. First version retrieved: "
             f"**{len(ok):,}**. Failures: {len(fails):,} (out/first_versions_final2_failures.csv).\n",
             reasons.to_markdown(index=False) if len(reasons) else "No failures.", "",
             f"rename_mismatch (oldest commit on the current path more than 1 day from first_commit_at): "
             f"{int(ok['rename_mismatch'].sum()):,} of {len(ok):,}. Commits listed by the API for the path vs DB "
             f"commit_count: equal for {int((ok['api_commits'] == ok['commit_count']).sum()):,}, fewer for "
             f"{int((ok['api_commits'] < ok['commit_count']).sum()):,}, more for "
             f"{int((ok['api_commits'] > ok['commit_count']).sum()):,}.", ""]
    (OUT / "first_versions_final2_mining.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
