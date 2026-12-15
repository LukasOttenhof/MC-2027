#!/usr/bin/env bash
# Run a command inside the "skills" env from the project dir, e.g.
#   wsl -d Ubuntu-24.04 -- bash /mnt/<drive>/<path to repo>/run_wsl.sh python analyze_data/kenlm_wsl.py 5
export PATH="$HOME/micromamba/envs/skills/bin:/usr/local/bin:/usr/bin:/bin"
cd "$(dirname "$0")"
exec "$@"
