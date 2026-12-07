# Claims

Every sentence and number meant for the site or the email, with its evidence label and evidence pointers. The same list, with display values, is in claims.json.

## C1

The test was proposed from the paper's Section 5 table, which gives a dominant Hessian eigenvalue of 1659.3 for an augmented ViT-B/16 against 20.9 with SAM, and a training loss under Gaussian weight noise of 1.23 against 0.96.

- Label: proposed
- Evidence: GAP.md; SOURCES.md; PROTOCOL.md
- Display values: 5, 1659.3, 16, 20.9, 1.23, 0.96

## C2

On 1,000 held-out ImageNet-V2 images, a step along each model's own loss gradient, 0.02 times each weight tensor's norm, cut AugReg-B/16 from 65.3% to 8.5% top-1 and SAM-B/16 from 66.2% to 57.3%, drops of 56.8 and 8.9 points.

- Label: actual local execution
- Evidence: results/runs/extension-eval1/summary.json#/models; results/extension-run.json#/drops_points/gradient; results/extension-run.json#/alphas/gradient
- Display values: 1,000, 2, 0.02, 16, 65.3, 8.5, 66.2, 57.3, 56.8, 8.9

## C3

The primary endpoint, the AugReg-B/16 drop minus the SAM-B/16 drop, is 47.9 points, 95% class-bootstrap interval 44.3 to 51.5 points over 642 classes, with 534 of 1,000 images discordant.

- Label: actual local execution
- Evidence: results/runs/extension-eval1/summary.json#/primary; results/extension-run.json#/primary; results/extension-validation.json#/recomputed
- Display values: 16, 47.9, 95, 44.3, 51.5, 642, 534, 1,000

## C4

The result is inconclusive: the protocol set a precision floor of a 3.5-point half-width before the run, and the interval's half-width is 3.6 points, although the sealed decision rule alone returns supported.

- Label: actual local execution
- Evidence: PROTOCOL.md; results/extension-run.json#/primary/half_width_points; results/extension-run.json#/primary/precision_floor_met
- Display values: 3.5, 3.6

## C5

The per-image variance of the difference was 0.320, against the 0.30 assumed when the cohort size was chosen.

- Label: actual local execution
- Evidence: results/extension-run.json#/primary/per_image_variance_of_d; results/extension-validation.json#/recomputed/variance_of_d_population; PROTOCOL.md
- Display values: 0.320, 0.30

## C6

A second class bootstrap with its own draws gives 44.4 to 51.5 points, a half-width of 3.55, also wider than the floor.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/recomputed/primary_ci95_independent
- Display values: 44.4, 51.5, 3.55

## C7

Along a random direction with its own step of 0.5, AugReg-B/16 fell from 65.3% to 36.7% and SAM-B/16 from 66.2% to 61.3%, drops of 28.6 and 4.9 points, a gap of 23.7 points (95% interval 20.3 to 27.0).

- Label: actual local execution
- Evidence: results/runs/extension-eval1/summary.json#/models; results/extension-run.json#/drops_points/random; results/extension-run.json#/random_gap_points
- Display values: 0.5, 16, 65.3, 36.7, 66.2, 61.3, 28.6, 4.9, 23.7, 95, 20.3, 27.0

## C8

The per-image gradient gap minus the per-image random gap is 24.2 points (95% interval 20.5 to 28.0).

- Label: actual local execution
- Evidence: results/runs/extension-eval1/summary.json#/mechanism; results/extension-run.json#/mechanism_points
- Display values: 24.2, 95, 20.5, 28.0

## C9

Each step was the smallest in its grid whose mean drop on 100 development images reached 10 points; along the gradient the mean drop was 9.5 points at 0.01 and 28.0 points at 0.02, so the size of the primary endpoint belongs to that grid step.

- Label: actual local execution
- Evidence: results/extension-run.json#/calibration_drops_at_chosen_alpha_points/gradient; PROTOCOL.md
- Display values: 100, 10, 9.5, 0.01, 28.0, 0.02

## C10

Along the random direction the mean calibration drop was 1.5 points at 0.2 and 11.5 points at 0.5.

- Label: actual local execution
- Evidence: results/extension-run.json#/calibration_drops_at_chosen_alpha_points/random
- Display values: 1.5, 0.2, 11.5, 0.5

## C11

Clean top-1 on the same images: 65.3% (AugReg-B/16) and 66.2% (SAM-B/16) on ImageNet-V2; on 1,000 held-out ImageNet-R images, 29.1% and 28.1% scored 1,000-way and 40.3% and 41.3% over the 200 ImageNet-R classes.

- Label: actual local execution
- Evidence: results/runs/extension-eval1/summary.json#/models; results/extension-run.json#/secondary_top1_percent
- Display values: 1, 16, 65.3, 66.2, 2, 1,000, 29.1, 28.1, 40.3, 41.3, 200

## C12

Before the extension, the released SAM checkpoints matched Table 2 within the tolerance written before the run: on ImageNet-V2, ViT-B/16-SAM scored 66.2% (331 of 500) against 67.5% reported and ViT-B/32-SAM 59.8% (299 of 500) against 60.0%.

- Label: released-output replay
- Evidence: results/baseline-verdict.json#/values; BASELINE_FIDELITY.md
- Display values: 2, 16, 66.2, 331, 500, 67.5, 32, 59.8, 299, 60.0

## C13

On ImageNet-R scored 1,000-way, ViT-B/16-SAM scored 28.3% (283 of 1,000) against 26.4% reported and ViT-B/32-SAM 25.0% (250 of 1,000) against 24.0%.

- Label: released-output replay
- Evidence: results/baseline-verdict.json#/values
- Display values: 1,000, 16, 28.3, 283, 26.4, 32, 25.0, 250, 24.0

## C14

B/16 minus B/32 on the same 500 ImageNet-V2 images is 6.4 points (95% paired interval 3.6 to 9.2, 52 discordant images), against 7.5 reported.

- Label: released-output replay
- Evidence: results/baseline-verdict.json#/v2_ordering
- Display values: 16, 32, 500, 2, 6.4, 95, 3.6, 9.2, 52, 7.5

## C15

Scored over only the 200 ImageNet-R classes, the same checkpoints reach 41.6% (416 of 1,000) and 36.2% (362 of 1,000), 12 to 15 points above the reported values, so the 1,000-way scoring was adopted by the rule written before the run.

- Label: released-output replay
- Evidence: results/baseline-verdict.json#/imagenet_r_scoring_adopted; BASELINE_FIDELITY.md
- Display values: 200, 41.6, 416, 1,000, 36.2, 362, 12, 15

## C16

A validator that imports none of the producing code recomputed the primary endpoint, both other gaps, the discordant count and the intervals from the per-image outputs, passed 36 of 36 checks and rejected 9 of 9 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed; results/extension-validation.json#/checks; results/extension-validation.json#/corruption_tests; validate/validate_extension.py
- Display values: 36, 9

## C17

A clean rerun in the locked environment matched the first run in 34 of 34 compared fields, including all six per-image arrays of 1,000 entries.

- Label: clean rerun
- Evidence: results/rerun.json#/matched; results/rerun.json#/compared
- Display values: 34, 1,000

## C18

AugReg-B/16 shares the architecture, the ImageNet-1k training data, the 300 epochs, the resolution and the preprocessing, but it is a different training run from the paper's augmented model and also uses dropout and stochastic depth of 0.1 each.

- Label: locally frozen
- Evidence: PROTOCOL.md; GAP.md
- Display values: 16, 1, 300, 0.1

## C19

One direction of each kind per model: the gradient direction comes from a 32-image development batch and is a first-order step, the random direction is one draw (seed 0), and no curvature value was computed.

- Label: locally frozen
- Evidence: PROTOCOL.md
- Display values: 32, 0

## C20

Not run: a clean rerun of the baseline, the paper's SAM gains and Section 5 table (the vanilla and augmented checkpoints were not released), ImageNet-C, and a sweep of steps between 0.01 and 0.02; novelty was not searched.

- Label: unrun
- Evidence: GAP.md; BASELINE_FIDELITY.md; PROTOCOL.md
- Display values: 5, 0.01, 0.02
