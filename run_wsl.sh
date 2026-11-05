#!/usr/bin/env bash
# Run a command inside the "skills" env from the project dir, e.g.
#   wsl -d Ubuntu-24.04 -- bash /mnt/e/MC-2027/run_wsl.sh python naturalness.py
export PATH="$HOME/micromamba/envs/skills/bin:/usr/local/bin:/usr/bin:/bin"
cd "$(dirname "$0")"
exec "$@"
