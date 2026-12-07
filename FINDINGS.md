# Findings: worst-case versus random weight perturbation for SAM and AugReg ViT-B/16

Paper: Chen, Hsieh and Gong, "When Vision Transformers Outperform ResNets without Pre-training or Strong Data Augmentations", ICLR 2022 (arXiv 2106.01548v3).

Question: the paper reports that SAM cuts the worst-case curvature of ViT-B/16 (dominant Hessian eigenvalue 20.9 against 1659.3 for its augmented model) while the two reach a similar training loss under Gaussian weight noise (0.96 against 1.23). Does that split show as accuracy on held-out images, for the released SAM checkpoint and an independently trained augmented checkpoint?

## Primary result

Evidence label: actual local execution. Status: inconclusive, because the interval is wider than the precision floor set before the run. The decision rule alone returns supported.

- On 1,000 held-out ImageNet-V2 images (matched-frequency set, 642 classes), a step along each model's own loss gradient, 0.02 times each weight tensor's norm, cut AugReg-B/16 from 65.3% to 8.5% top-1, a drop of 56.8 points. The same step cut SAM-B/16 from 66.2% to 57.3%, a drop of 8.9 points.
- The primary endpoint D, the AugReg drop minus the SAM drop, is 47.9 points. Its 95% class-bootstrap interval is 44.3 to 51.5 points (10,000 resamples over 642 classes). 534 of 1,000 images are discordant, against a floor of 30.
- The sealed decision rule returns supported, since the interval is above 0. The protocol also set a precision floor before the run: a 95% half-width of at most 3.5 points. The half-width is 3.6 points, because the per-image variance of the difference was 0.320 against the 0.30 assumed when the cohort size was chosen. A result below its stated precision floor is reported as inconclusive, never as favourable, so this one is filed as inconclusive. A second bootstrap with its own draws gives 44.4 to 51.5 points, a half-width of 3.55, also wider than the floor.

## Control beside it

- Random direction, same models and images, with its own step of 0.5: AugReg-B/16 fell from 65.3% to 36.7%, a drop of 28.6 points, and SAM-B/16 from 66.2% to 61.3%, a drop of 4.9 points. The gap is 23.7 points (95% interval 20.3 to 27.0).
- Mechanism check: the per-image gradient gap minus the per-image random gap is 24.2 points (95% interval 20.5 to 28.0). That interval is above 0, so by the protocol's rule the split between the two directions is shown.
- The two models start level: 65.3% and 66.2% clean top-1 on the 1,000 V2 images. On 1,000 held-out ImageNet-R images scored 1,000-way they reach 29.1% (AugReg-B/16) and 28.1% (SAM-B/16); restricted to the 200 ImageNet-R classes, 40.3% and 41.3%.

## Baseline

Evidence label: released-output replay. Before the extension, the released SAM checkpoints were scored against Table 2 of the paper on development images that the evaluation never uses. The rule, written before the run: the paper's value must fall inside our 95% Wilson interval widened by 1.5 points on each side.

- ViT-B/16-SAM on ImageNet-V2: 66.2% (331 of 500) against 67.5% reported. ViT-B/32-SAM: 59.8% (299 of 500) against 60.0%.
- ImageNet-R scored 1,000-way: 28.3% (283 of 1,000) against 26.4% for ViT-B/16-SAM, and 25.0% (250 of 1,000) against 24.0% for ViT-B/32-SAM.
- V2 ordering: B/16 minus B/32 on the same 500 images is 6.4 points (95% paired interval 3.6 to 9.2, 52 discordant images), against 7.5 reported.
- Verdict: pass. The extension started only after this verdict.

## What failed

- The precision floor: a half-width of 3.6 points against 3.5, as above.
- The calibration target for the gradient step was overshot. Each direction's step is the smallest in its grid whose mean drop on 100 development images reaches 10 points. Along the gradient the mean drop was 9.5 points at 0.01 and 28.0 points at 0.02 (51 for AugReg-B/16, 5 for SAM-B/16). The size of D belongs to that grid step, and a step between the two could give a different size. Along the random direction the mean drop was 1.5 points at 0.2 and 11.5 points at 0.5.
- ImageNet-R scored over only its 200 classes fails the baseline tolerance for both checkpoints: 41.6% (416 of 1,000) and 36.2% (362 of 1,000), 12 to 15 points above the reported values. Under the rule written before the run, 1,000-way scoring was adopted. That fits Table 2 being scored 1,000-way, an inference: the pages read do not say.
- The sealed data step could not open the ImageNet-V2 archive, a plain tar despite its .tar.gz name. AMENDMENT-1 changed only the stream mode, before any image was seen.
- The first clean-rerun attempt was cancelled before it started, because no compute slot came free inside its time box. The second attempt ran and matched.

## Checks

- Separately implemented local validation: a validator that imports none of the producing code recomputed D, the random-direction gap, the mechanism gap, the discordant count and the variance from the per-image outputs and the V2 labels. It passed 36 of 36 checks and rejected 9 of 9 planted corruptions.
- Clean rerun: the sealed runner, run again in the locked environment with bytecode off and the model cache offline, matched the first run in 34 of 34 compared fields, including all six per-image arrays of 1,000 entries.

## Limits

- One control checkpoint. AugReg-B/16 shares the architecture, the training data (ImageNet-1k only, 300 epochs), the resolution and the preprocessing, but it is a different training run from the paper's augmented ViT-B/16 and also uses dropout and stochastic depth (0.1 each). So D compares two training recipes; it does not isolate SAM from augmentation.
- One direction of each kind per model. The gradient direction comes from a 32-image development batch and is a first-order step; the paper's curvature measure is the top Hessian eigenvalue, which is second order. The random direction is one draw (seed 0). Each direction has one step size. No curvature value was computed, so the paper's eigenvalues are not recomputed.
- The random-direction gap is large, 23.7 points, while the paper reports a similar training loss under Gaussian weight noise for its augmented model and SAM (1.23 against 0.96). Our random step measures held-out accuracy, at a different scale, on a different augmented model, so the two numbers come from different setups and this run does not test the paper's value.
- ImageNet-V2 matched-frequency is an assumption, because Table 2 does not name the set. Preprocessing is timm's default (crop 0.9, bicubic), because the paper's evaluation crop is not stated in the pages read.
- Validator limits: the source archives are not kept, so the cohort is checked against the rank rule within the kept images only (1,500 V2 and 2,000 ImageNet-R files). No predictions were saved, so per-image correctness is taken as recorded. The exact bootstrap replay used the runner's draw layout, which is why the second bootstrap with its own draws is also reported.
- The protocol was sealed before the baseline ran. The baseline tolerance rules sit in BASELINE_FIDELITY.md, which no seal covers, so their pre-run wording is shown by file times and the stage log only; no hash covers it.
- Novelty was not searched. Later work on SAM and flatness may already contain this test.
- The result does not contradict the paper: D points the same way as the paper's reading.

## Unrun

- A clean rerun of the baseline. It is not in the protocol's rerun plan and no comparer exists for it. Command, from the package root: `PKG=$(pwd); (cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX="$PKG/results/runs/.no-pycache-baseline-rerun1" HF_HUB_OFFLINE=1 "$PKG/environment/.venv/bin/python" -B "$PKG/scripts/run.py" baseline rerun1)`
- The paper's SAM gains and its Section 5 table: the vanilla and augmented checkpoints were not released, and ImageNet-1k training data needs registration.
- ImageNet-C, ReaL and clean ImageNet-1k validation.
- A sweep of steps between 0.01 and 0.02, more random draws, or a second augmented checkpoint, to show how D depends on the step and the control. Each would need a new protocol and a new evaluation cohort, since this cohort has been used.
