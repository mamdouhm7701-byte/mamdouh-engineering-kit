#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
cat installer/banner.txt
echo
if command -v python3 >/dev/null 2>&1; then
  PY=python3
elif command -v python >/dev/null 2>&1; then
  PY=python
else
  echo "Python 3 was not found on PATH. Install Python 3 and run this script again." >&2
  exit 1
fi
export KIT_INSTALL_PULL_HOOK=1
exec "$PY" scripts/kit.py install "$@"
