#!/usr/bin/env bash
# K17: what is installed on this Pi, then the health check. Changes nothing.
set -u
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1

echo "== code"
git log -1 --format='%h %s'
echo "branch: $(git branch --show-current)"
if [ -n "$(git status --porcelain)" ]; then
  echo "WARNING: local changes on this Pi (bring them back through a pull request):"
  git status --short
fi

echo "== install"
[ -x venv/bin/python ] || echo "no venv: run bash setup.sh"
ls model 2>/dev/null | sed 's/^/model\/ /'

echo "== health"
if [ -x venv/bin/python ]; then PY=venv/bin/python; else PY=python3; fi
"$PY" tools/verify.py
