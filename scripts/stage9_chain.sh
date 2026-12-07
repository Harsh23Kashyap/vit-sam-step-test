#!/bin/bash
# Baseline, verdict, then extension in one heavy slot; the extension needs a passing baseline.
set -u
PKG="$1"
PY="$PKG/environment/.venv/bin/python"

echo "baseline start $(date +%Y-%m-%dT%H:%M:%S%z)"
"$PY" "$PKG/scripts/run.py" baseline dev1
rc=$?
echo "baseline exit $rc end $(date +%Y-%m-%dT%H:%M:%S%z)"
[ "$rc" -eq 0 ] || exit 11

"$PY" "$PKG/scripts/baseline_verdict.py" "$PKG/results/runs/baseline-dev1/summary.json" "$PKG/results/baseline-verdict.json" || exit 12
if ! "$PY" -c 'import json, sys; sys.exit(0 if json.load(open(sys.argv[1]))["baseline_pass"] else 1)' "$PKG/results/baseline-verdict.json"; then
    echo "baseline outside tolerance; extension not started"
    exit 13
fi

echo "extension start $(date +%Y-%m-%dT%H:%M:%S%z)"
"$PY" "$PKG/scripts/run.py" extension eval1
rc=$?
echo "extension exit $rc end $(date +%Y-%m-%dT%H:%M:%S%z)"
exit "$rc"
