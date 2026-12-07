# Protocol: worst-case versus random weight perturbation for SAM and AugReg ViT-B/16

## Status at registration

UNRUN; locally frozen on 2026-12-02 with `prt seal`. The baseline is also unrun. No ImageNet-V2 or ImageNet-R image or prediction has been seen (results/exposure-ledger.md).

## Question

The paper reports that SAM cuts the worst-case curvature of ViT-B/16 (lambda_max 20.9 against 1659.3 for strong augmentation) while both reach a similar average flatness (Gaussian-noise training loss 0.96 against 1.23). Does that split show as accuracy on held-out images for the released SAM checkpoint and an independent augmented checkpoint?

## Hypothesis

Along the loss-gradient direction, at the same relative weight change, AugReg-B/16 loses more ImageNet-V2 accuracy than SAM-B/16 (D > 0), and this gap exceeds the gap under a random direction.

## Data

- ImageNet-V2 matched-frequency (10,000 images, 1,000 classes) and ImageNet-R (30,000 images, 200 classes), pinned in FEASIBILITY.md, streamed once by `scripts/prepare_data.py`.
- Images stay in the shared cache and are not redistributed.

## Evaluation cohort

- Rule (src/cohort.py): rank every image path by sha256 of `vit-sam-flatness-v1:<path>`. The 1,000 lowest ranks form the evaluation cohort; the next 500 (V2) or 1,000 (ImageNet-R) form the development slice.
- Development slice use: the baseline, the 32-image gradient batch (development ranks 1 to 32) and alpha calibration (development ranks 101 to 200). The evaluation cohort is used once, by the sealed extension run.
- Size: 1,000 V2 images is the smallest round number that clears the precision floor in the analysis plan.

## Methods

- Models: SAM-B/16 (`vit_base_patch16_224.sam_in1k`) and AugReg-B/16 (`vit_base_patch16_224.augreg_in1k`), pinned revisions and sha256 in src/evaluate.py, timm default preprocessing for both (crop 0.9, bicubic, mean and std 0.5).
- Directions, per weight tensor with 2 or more dimensions (biases and LayerNorm left unchanged), scaled to the tensor's own norm: gradient direction = cross-entropy gradient on the 32-image batch; random direction = standard normal draw, seed 0.
- Perturbation: W + alpha x direction, so each tensor moves by alpha times its norm. Weights are restored after each pass.
- Alpha: each direction gets its own alpha from its grid in src/evaluate.py, the smallest whose drop on the 100 calibration images, averaged over the two models, reaches 10 points. If no alpha reaches 10 points, the largest is used and recorded.
- Mechanism check: the same gap computed along the random direction, and the per-image difference between the two gaps.

## Control

AugReg-B/16: same architecture, same training data (ImageNet-1k only, 300 epochs), same resolution and same preprocessing, with strong augmentation and regularization instead of SAM. It is the strongest public, equally informed stand-in for the paper's ViT-B/16-AUG, but it is a different training run, and it differs in dropout and stochastic depth as well.

## Primary endpoint

D = (AugReg clean accuracy minus AugReg accuracy along its gradient direction) minus (the same for SAM-B/16), in points, on the 1,000 V2 evaluation images. Numerical target for support: a 95% interval above 0.

## Analysis plan

- Independent unit: the image. Each image gives d = (clean minus perturbed correctness for AugReg) minus (the same for SAM), a value in {-2, ..., 2}.
- Clustering: images are clustered by class; 95% intervals come from a class-level bootstrap, 10,000 resamples, seed 0.
- Minimum detectable effect and sample size: with an assumed per-image variance of d at most 0.30, n = 1,000 gives a standard error of at most 1.73 points, a 95% half-width of at most 3.4 points, and a minimum detectable effect of 4.9 points (80% power, two-sided 0.05). The precision floor is a half-width of 3.5 points, which needs n = 941 at that variance.
- Discordant-image floor: at least 30 images with d different from 0; below that the result is inconclusive.
- Equivalence margin for a tie: plus or minus 5 points.
- Decision (scripts/run.py `decide`): supported if the interval is above 0; contradicted if below 0; tie if inside plus or minus 5 points; otherwise inconclusive.
- Mechanism split shown only if the interval for d(gradient) minus d(random) is above 0.

## Secondary measures

- Clean accuracy of both models on the V2 and ImageNet-R evaluation images, ImageNet-R scored 1,000-way and over its 200 classes.
- The calibration drops at every alpha tried, and the random-direction gap with its interval.

## Costs

Estimated, not measured: about 3,000 V2 forward passes and 1,000 ImageNet-R passes per model, one 32-image gradient per model, and up to 2,800 calibration passes; about 8 to 10 minutes per run on the laptop CPU at 20 images per second. Disk: about 1.05 GB of checkpoints and 0.35 GB of images in the shared cache.

## Rerun tolerance

A clean rerun uses the same seeds and must match exactly: same alphas, the same per-image correctness, and D within 0.1 points. Any larger difference is reported as nondeterminism and the first run stands.

## Failure handling

- Baseline outside tolerance: the extension is not interpreted; record the discrepancy in BASELINE_FIDELITY.md and decide in an amendment.
- Hash mismatch, a missing image or a crash: the run directory and receipt are kept, the fix goes in AMENDMENT-1.md, and a new run name is used.
- Calibration hits the end of a grid: the result is reported with that note, and the drop size is stated next to D.

## Validation scope

The unit tests cover the cohort rule, the class mask, the alpha rule, the drop gap, the bootstrap, the decision rule, the seal and overwrite guards, and (when torch is installed) the perturbation size and its undo. They do not check model accuracy; the baseline does.

## Unrun

Everything below is unrun. Commands start from the package root, after `PKG=$(pwd)`.

- `(cd environment && uv sync --frozen --python 3.12)`
- `environment/.venv/bin/python -m pytest -q tests` (the torch test was skipped before the seal)
- `(cd ../../toolkit && python3 -m prt heavy -- "$PKG/environment/.venv/bin/python" "$PKG/scripts/prepare_data.py" imagenet-v2)`, then the same with `imagenet-r`
- `(cd ../../toolkit && python3 -m prt heavy -- "$PKG/environment/.venv/bin/python" "$PKG/scripts/run.py" baseline dev1)`
- The extension, only after the baseline verdict: the same command with `extension eval1`, then the clean rerun with `extension rerun1`.
