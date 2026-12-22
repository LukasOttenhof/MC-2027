"""Download the GitSkills database (agent_skills_release.db) used by the notebooks in this package.

GitSkills: A Dataset of Agent Skills on GitHub (Destefanis et al., arXiv:2608.10906), version 1.0.0,
published on Zenodo: https://doi.org/10.5281/zenodo.21875637

The file is about 44.4 GB. It is saved to GITSKILLS_DB (from the environment or the repo's .env) if set,
otherwise to data/agent_skills_release.db in the repo root, where the notebooks look by default.
If the download is interrupted, run the script again and it resumes where it stopped. The finished
file is checked against the MD5 checksum published on Zenodo.

Usage:  python analyze_data/download_git_skills.py
"""
import hashlib
import os
import shutil
import sys
import time
import urllib.request
from pathlib import Path

RECORD = 21875637                              # GitSkills v1.0.0 on Zenodo, the version used in the paper
FILENAME = "agent_skills_release.db"
SIZE = 44_388_249_600                          # bytes, as listed on Zenodo
MD5 = "b058631fb1926efac6e82a4706646742"       # as listed on Zenodo
URL = f"https://zenodo.org/records/{RECORD}/files/{FILENAME}?download=1"
CHUNK = 8 * 1024 * 1024

ROOT = Path(__file__).resolve().parent.parent  # this script lives in analyze_data/


def target_path():
    """GITSKILLS_DB from the environment or .env, else data/agent_skills_release.db (the notebooks use the same rule)."""
    path = os.environ.get("GITSKILLS_DB")
    env_file = ROOT / ".env"
    if not path and env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == "GITSKILLS_DB" and value.strip():
                path = value.strip().strip('"').strip("'")
    return Path(path) if path else ROOT / "data" / FILENAME


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        while block := fh.read(CHUNK):
            h.update(block)
    return h.hexdigest()


def download(dest):
    part = dest.with_name(dest.name + ".part")   # partial download; renamed to dest when complete
    done = part.stat().st_size if part.exists() else 0
    if done > SIZE:
        part.unlink()
        done = 0

    free = shutil.disk_usage(dest.parent).free
    if SIZE - done > free:
        sys.exit(f"Not enough disk space in {dest.parent}: need {(SIZE - done) / 1e9:.1f} GB, have {free / 1e9:.1f} GB. "
                 f"Set GITSKILLS_DB in .env to a path on a larger drive.")

    request = urllib.request.Request(URL, headers={"User-Agent": "gitskills-download"})
    if done:
        request.add_header("Range", f"bytes={done}-")
        print(f"Resuming at {done / 1e9:.2f} of {SIZE / 1e9:.2f} GB")
    with urllib.request.urlopen(request, timeout=60) as response:
        if done and response.status != 206:    # the server ignored the range request: start over
            done = 0
        last = 0.0
        with open(part, "ab" if done else "wb") as fh:
            while block := response.read(CHUNK):
                fh.write(block)
                done += len(block)
                if time.time() - last > 10:
                    print(f"  {done / 1e9:6.2f} / {SIZE / 1e9:.2f} GB ({100 * done / SIZE:5.1f}%)", flush=True)
                    last = time.time()
    if done != SIZE:
        sys.exit(f"Download stopped at {done:,} of {SIZE:,} bytes. Run the script again to resume.")
    part.replace(dest)


def main():
    dest = target_path()
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"GitSkills v1.0.0 (Zenodo record {RECORD}) -> {dest}")

    if dest.exists() and dest.stat().st_size == SIZE:
        print("Already downloaded.")
    elif dest.exists():
        sys.exit(f"{dest} exists but is {dest.stat().st_size:,} bytes, not {SIZE:,}. Move or delete it, then run again.")
    else:
        download(dest)
        print("Download complete.")

    print("Checking the MD5 checksum (a few minutes for 44 GB)...")
    got = md5_of(dest)
    if got != MD5:
        sys.exit(f"MD5 mismatch: got {got}, expected {MD5}. Delete {dest} and run the script again.")
    print(f"OK: {dest} matches the Zenodo checksum.")


if __name__ == "__main__":
    main()
