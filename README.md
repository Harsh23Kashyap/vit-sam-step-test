# A gradient-step test of SAM and AugReg ViT-B/16 on held-out images

An independent study of Chen, Hsieh and Gong, "When Vision Transformers Outperform ResNets without Pre-training or Strong Data Augmentations" (ICLR 2022, arXiv 2106.01548v3); not affiliated with or endorsed by its authors.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/vit-sam-step-test/)
- [GitHub repository](https://github.com/Harsh23Kashyap/vit-sam-step-test)

Built by Harsh Kashyap.

## What this is

This repository checks the paper's released SAM checkpoints against its Table 2, then runs one extension on held-out images. It holds the protocol (sealed before any evaluation image was scored), the code, the run outputs, a separately written validator, a clean rerun record and a static website that shows the outcome for every evaluation image.

## The question

The paper reports that SAM cuts the dominant Hessian eigenvalue of ViT-B/16 to 20.9, against 1659.3 for its strongly augmented model, while the two reach a similar training loss under Gaussian weight noise (0.96 against 1.23). Does that split show as accuracy on held-out images, for the released SAM checkpoint and an independently trained augmented checkpoint?

## Finding

Status: inconclusive. Evidence label: actual local execution.

- Images: 1,000 held-out ImageNet-V2 matched-frequency images from 642 classes.
- Gradient step: each weight tensor moved by 0.02 times its own norm along the model's loss gradient. AugReg-B/16 fell from 65.3% to 8.5% top-1, a drop of 56.8 points. SAM-B/16 fell from 66.2% to 57.3%, a drop of 8.9 points.
- Primary endpoint D, the AugReg drop minus the SAM drop: 47.9 points, 95% class-bootstrap interval 44.3 to 51.5. 534 of 1,000 images are discordant.
- Control, a random direction with its own step of 0.5: drops of 28.6 points (AugReg-B/16) and 4.9 points (SAM-B/16), a gap of 23.7 points (95% interval 20.3 to 27.0). The gradient gap exceeds the random gap by 24.2 points (95% interval 20.5 to 28.0).
- The protocol set a precision floor of a 3.5-point half-width before the run, and the half-width is 3.6 points, so the result is filed as inconclusive. The sealed decision rule alone, an interval above 0, returns supported. FINDINGS.md gives both.

## What was reproduced, extended and built

- Reproduced (released-output replay): the released ViT-B/16-SAM and ViT-B/32-SAM checkpoints on development images that the evaluation never uses. ImageNet-V2: 66.2% (331 of 500) against 67.5% reported, and 59.8% (299 of 500) against 60.0%. ImageNet-R scored 1,000-way: 28.3% (283 of 1,000) against 26.4%, and 25.0% (250 of 1,000) against 24.0%. Verdict: pass, under the tolerance rule in BASELINE_FIDELITY.md. The paper's SAM gains are not reproduced, because the vanilla checkpoints were never released.
- Extended and measured: the gradient-step test and its random-direction control above.
- The website (`website/`): two plates of 1,000 tiles, one plate per model and one tile per evaluation image, under the clean, gradient and random conditions. It has a condition switch, a play button, 14 saved cases, sections on methods, limits, checks and sources, and an export of a case record that `website/tools/check_export.py` checks against the built data.

## How to run

Every command runs from the repository root unless it says otherwise. Python 3.12 and uv 0.11 or later.

- Install: `cd environment && uv sync --frozen --python 3.12`
- Unit tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (10 tests).
- Data and models: `environment/README.md` gives the data steps. Model files download from Hugging Face at the revisions pinned in `src/evaluate.py`. The two benchmark archives (1.26 GB and 2.19 GB) are streamed once, and only the cohort slices are kept.
- Validator on the saved outputs, printing its result without writing a record: `environment/.venv/bin/python -B validate/validate_extension.py -`. It needs the image slices on disk.
- Rerun of the extension under a new run name: `environment/.venv/bin/python -B scripts/run.py extension <run-name>`. The runner refuses to start if a sealed file changed or the run folder exists. `validate/README.md` describes the comparison.
- Website: `cd website && npm ci && npm run build && npm run check`, then `npm run preview`. Set `SITE_BASE` to the path the host serves the site under before building.

## Evidence labels

- actual local execution: the baseline and the extension runs.
- released-output replay: the baseline against Table 2, from the released checkpoints.
- locally frozen: PROTOCOL.md and its code, sealed in `results/freeze.json`; AMENDMENT-1 sealed in `results/freeze-amendment-1.json`.
- separately implemented local validation: `results/extension-validation.json`, 36 of 36 checks, 9 of 9 planted corruptions rejected.
- clean rerun: `results/rerun.json`, 34 of 34 compared fields equal.
- locally QA checked: the website, 39 of 39 checks in `qa/qa-report.json`.
- unrun: a clean rerun of the baseline, a sweep of steps between 0.01 and 0.02, ImageNet-C.
- awaiting deployment: the hosted website.

## Limits

- The control is one checkpoint. AugReg-B/16 matches the architecture, training data (ImageNet-1k only, 300 epochs), resolution and preprocessing, but it is a different training run that also uses dropout and stochastic depth. D compares two training recipes and does not isolate SAM.
- Each model gets one gradient direction from a 32-image batch and one random draw, each at one step size. The step is first order; the paper's curvature measure is second order. No eigenvalue was recomputed.
- The gradient step overshot its 10-point calibration target: a mean drop of 28.0 points at 0.02 against 9.5 at 0.01. A step between the two could give a different D.
- ImageNet-V2 matched-frequency and timm's default preprocessing (crop 0.9, bicubic) are assumptions, because the pages read do not name them.
- Novelty was not searched.

## Licenses and credits

- Code in this repository: MIT (`LICENSE`).
- Models, data and their licenses: `DATA_AND_LICENSES.md`. No ImageNet-V2 or ImageNet-R image is redistributed here.
- Third-party software and design references: `THIRD_PARTY_NOTICES.md`.
- Paper: Xiangning Chen, Cho-Jui Hsieh and Boqing Gong, ICLR 2022, https://arxiv.org/abs/2106.01548.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
