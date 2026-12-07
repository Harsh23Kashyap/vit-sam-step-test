# tests

`test_cohort_and_guards.py` holds 10 unit tests: the cohort hash rule and disjoint slices, the prefilter, a short archive, label and member safety, the ImageNet-R class mask, the alpha rule, the drop gap and bootstrap, the decision rule, the runner's refusal of a broken seal or an existing run folder, and one torch test that checks a perturbation moves a weight tensor by the stated relative size and is undone afterwards.

Run from the package root after `cd environment && uv sync --frozen --python 3.12`:

```
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

Expected: `10 passed` (log of the run on 2026-12-02: `results/stage9-tests.log`). The file is sealed in `results/freeze.json`.
