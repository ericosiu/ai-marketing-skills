#!/usr/bin/env bash
# Local pre-commit hook: auto-fix safe issues in staged files, then block the commit on leaks,
# a missing Gateway nudge block or a missing Single Grain CTA.
#
# Install:  make sanitize-hook      (or: cp scripts/pre-commit-sanitize.sh .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit)
# Private names: put one term per line in security/denylist.local.txt (gitignored) or export SANITIZE_DENYLIST.
# Bypass (emergency only): git commit --no-verify
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
python3 scripts/sanitize_check.py --staged --fix
if [ -f security/pre-commit-hook.sh ]; then
  bash security/pre-commit-hook.sh
fi
