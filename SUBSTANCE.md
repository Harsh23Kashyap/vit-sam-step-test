# Substance

## What an expert learns

On 1,000 held-out ImageNet-V2 images, a step along the loss gradient costs the released SAM ViT-B/16 8.9 points of top-1 against 56.8 for an AugReg ViT-B/16 that starts level (66.2% and 65.3%), and that 47.9-point gap is 24.2 points larger than the gap along a random step, though its interval (44.3 to 51.5) has a half-width of 3.6 points against the 3.5-point precision floor set beforehand, so the package files it as inconclusive.

## Strongest objection

The control is not the paper's augmented model, and the perturbation is not the paper's worst case. AugReg-B/16 is a separate training run that also uses dropout and stochastic depth, so the gap could come from any part of its recipe. Each gradient step is first order, taken from one 32-image batch at one step size, and that step overshot its 10-point calibration target (a 28.0-point mean drop at 0.02 against 9.5 at 0.01). A step between the two, a second augmented checkpoint or the top Hessian eigenvector could give a smaller gap, and none of those was run.

## Auditor verdict

Accept (auditor, 2026-12-02, quick depth; the auditor did not build the package). All 20 claims trace to their evidence files and match them after rounding, and the independent validator (36 of 36 checks) and the clean rerun (34 of 34 fields) agree with the first run. The result stays inconclusive under the protocol's own precision rule (half-width 3.6 points against 3.5). The tolerance and the ImageNet-R scoring rule in BASELINE_FIDELITY.md are covered by no seal, so their pre-run timing rests on file times (results/exposure-ledger.md), not on a hash.
