# Baseline fidelity

Written 2026-12-02, before any baseline run. Kind: released-output replay. The authors released checkpoints, so the baseline checks that this pipeline reproduces the Table 2 accuracies of those checkpoints on a development slice, with no training.

## Reported

Table 2 of arXiv 2106.01548v3 (page 6), top-1 %, models trained on ImageNet-1k at 224 x 224:

| Model | ImageNet-V2 | ImageNet-R |
|---|---|---|
| ViT-B/16-SAM | 67.5 | 26.4 |
| ViT-B/32-SAM | 60.0 | 24.0 |

The paper's ordering: B/16 above B/32 on both, by 7.5 and 2.4 points.

## Ours

- Checkpoints: timm `vit_base_patch16_224.sam_in1k` and `vit_base_patch32_224.sam_in1k` at the pinned revisions, which timm 1.0.31 maps to the authors' `gs://vit_models/sam` files.
- Preprocessing: timm's default for these checkpoints (224 input, crop_pct 0.9, bicubic, mean and std 0.5). The paper's evaluation crop is not stated in the pages read.
- ImageNet-V2: the matched-frequency test set, an assumption because Table 2 does not name the set. Development slice: 500 images (ranks 1,001 to 1,500 under the cohort rule).
- ImageNet-R: development slice of 1,000 images (ranks 1,001 to 2,000), scored two ways, 1,000-way and restricted to the 200 ImageNet-R classes, because Table 2 does not say which.
- No ImageNet-C, ReaL or clean ImageNet: ImageNet-C needs 95 times the images and ImageNet-1k validation needs registration.

## Tolerance

- A value passes if the reported number lies inside our 95% Wilson interval widened by 1.5 points on each side (allowance for the unstated crop). Expected half-widths: about 5.6 points for V2 at n = 500 and about 4.2 points for ImageNet-R at n = 1,000.
- ImageNet-R scoring: the scoring under which both ImageNet-R values pass is adopted for the protocol's secondary measure. If both scorings pass, or neither, both are reported and the 1,000-way score is listed first.
- Ordering: the V2 ordering passes if B/16 minus B/32 on the same 500 images has a 95% paired interval above 0. Under an assumed 20% discordant rate the standard error is about 2.0 points against a 7.5-point gap, power about 0.97. The ImageNet-R ordering is reported, not tested: with a 2.4-point gap and an assumed 15% discordant rate, 1,000 images give power of about 0.5.
- The baseline passes if all four values and the V2 ordering pass.

## Verdict

Earlier status (stages 4 to 8): not reached. The baseline was unrun and no download had started.

Result, 2026-12-02, actual local execution: run `results/runs/baseline-dev1` (117 s, exit 0), scored against the rules above by `scripts/baseline_verdict.py` into `results/baseline-verdict.json`. Top-1 %:

| Value | Ours (correct / n) | 95% Wilson interval | Widened by 1.5 | Reported | Pass |
|---|---|---|---|---|---|
| ViT-B/16-SAM, ImageNet-V2 | 66.2 (331 / 500) | 61.9 to 70.2 | 60.4 to 71.7 | 67.5 | yes |
| ViT-B/32-SAM, ImageNet-V2 | 59.8 (299 / 500) | 55.4 to 64.0 | 53.9 to 65.5 | 60.0 | yes |
| ViT-B/16-SAM, ImageNet-R, 1,000-way | 28.3 (283 / 1,000) | 25.6 to 31.2 | 24.1 to 32.7 | 26.4 | yes |
| ViT-B/32-SAM, ImageNet-R, 1,000-way | 25.0 (250 / 1,000) | 22.4 to 27.8 | 20.9 to 29.3 | 24.0 | yes |
| ViT-B/16-SAM, ImageNet-R, 200-class | 41.6 (416 / 1,000) | 38.6 to 44.7 | 37.1 to 46.2 | 26.4 | no |
| ViT-B/32-SAM, ImageNet-R, 200-class | 36.2 (362 / 1,000) | 33.3 to 39.2 | 31.8 to 40.7 | 24.0 | no |

- ImageNet-R scoring: both values pass only under 1,000-way scoring, so 1,000-way is adopted for the secondary measure. The 200-class scores sit 12 to 15 points above the reported values. That fits Table 2 being scored 1,000-way, an inference: the pages read do not say.
- V2 ordering: B/16 minus B/32 is 6.4 points on the same 500 images, 95% paired interval 3.6 to 9.2, 52 discordant images. Pass. The tolerance did not name the interval method; the script uses a normal interval on the per-image differences.
- ImageNet-R ordering, reported and not tested: 3.3 points under 1,000-way scoring (95% interval 1.4 to 5.2, 95 discordant images), against 2.4 reported.
- Verdict: pass. All four values pass under the adopted scoring and the V2 ordering passes. The extension started only after this verdict (`scripts/stage9_chain.sh` stops before the extension on a failing baseline).

Recomputed 2026-12-02 at about 07:18 by `scripts/power_check_dev.py` from the same summary (sha256 e683c3dd...), with its own Wilson formula: all six counts and intervals match `results/baseline-verdict.json` (0 mismatches of 6). Power on these development images, in `results/power-check-dev.txt`: the discordant rates are 10.4% for V2 and 9.5% for ImageNet-R, against the 20% and 15% assumed before the run. That gives a standard error of 1.41 points and power of about 1.00 for the reported 7.5-point V2 gap at n = 500. For the reported 2.4-point ImageNet-R gap it gives 0.97 points and power 0.70 at n = 1,000, so that ordering stays reported, not tested.
