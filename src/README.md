# src

- `cohort.py`: the evaluation cohort rule. Each image path is ranked by the sha256 of `vit-sam-flatness-v1:<path>`; the 1,000 lowest ranks are the evaluation cohort and the next 500 (ImageNet-V2) or 1,000 (ImageNet-R) are the development slice.
- `evaluate.py`: model pins (Hugging Face repo, revision and sha256 for each checkpoint), timm preprocessing, the gradient and random directions, the relative-norm perturbation and the scoring. `cache_root` reads `VIT_SAM_CACHE`, or falls back to the shared `cache/` folder two levels above the package.

Both files are sealed in `results/freeze.json`. `scripts/run.py` refuses to start if either changes, so edit neither. They are imported by the scripts in `scripts/` and tested by `tests/test_cohort_and_guards.py`.
