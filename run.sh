#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 scripts/check_versioning.py --root .
python3 scripts/check_manuscript.py --root . --render
python3 scripts/check_manuscript.py --root . --check-render
python scripts/build_api_docs.py --root . --check
# Repository gate: bash scripts/gate.sh
