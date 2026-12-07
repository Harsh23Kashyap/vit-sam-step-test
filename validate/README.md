# validate

Written from PROTOCOL.md and the raw run outputs. Neither file imports anything from `src/` or `scripts/`.

- `validate_extension.py [results/<name>-validation.json | -]`: recomputes D, the random-direction gap, the mechanism gap, the discordant count and the variance from the per-image arrays and the ImageNet-V2 labels, replays the class bootstrap, runs a second bootstrap with its own draws, checks the hashes, the cohort rule and the image slices on disk, and plants 9 corruptions that must each be rejected. With `-` it prints the result and writes nothing. The record `results/extension-validation.json` (36 of 36 checks passed) is created once and never overwritten.
- `compare_rerun.py <run-folder>` (for example `python3 validate/compare_rerun.py extension-rerun1`): compares the rerun in `results/runs/<run-folder>` with `extension-eval1` by the protocol rule (alphas and per-image correctness exact, D within 0.1 points) and writes `results/rerun.json` with exclusive create. That record exists (34 of 34 fields equal), so the script as written refuses a second comparison.

Run from the package root with the locked environment:

```
environment/.venv/bin/python -B validate/validate_extension.py -
```

It needs the image slices from the data step at the folders recorded in `results/data-imagenet-v2.json` and `results/data-imagenet-r.json`.
