# scripts

Run each from the package root with the locked environment, `environment/.venv/bin/python`.

- `run.py baseline|extension <run-name>`: the sealed runner. It checks the seal, refuses an existing run folder, runs the work in a child process and writes `results/runs/<kind>-<run-name>/` (summary.json, progress.jsonl and a gzip receipt).
- `prepare_data.py imagenet-v2|imagenet-r`: the sealed data step. It streams one archive, keeps the cohort slices in the shared cache and writes `results/data-<bench>.json` once; it refuses to run if that record exists.
- `prepare_data_amendment1.py imagenet-v2`: AMENDMENT-1. It calls the sealed `prepare_data.py` with the plain tar stream mode, because the ImageNet-V2 archive is not gzip despite its name. Sealed in `results/freeze-amendment-1.json`.
- `baseline_verdict.py <summary.json> <verdict.json>`: applies the tolerance rule in BASELINE_FIDELITY.md and writes `results/baseline-verdict.json`.
- `power_check_dev.py <summary.json> <verdict.json> <out.txt>`: the power check on the development data, `results/power-check-dev.txt`.
- `stage9_chain.sh <package-dir>`: the launcher that ran the baseline, its verdict and then the extension in one compute slot, stopping if the baseline failed.

Heavy commands go through the toolkit queue: `PKG=$(pwd); (cd ../../toolkit && python3 -m prt heavy -- "$PKG/environment/.venv/bin/python" "$PKG/scripts/run.py" extension <run-name>)`.
