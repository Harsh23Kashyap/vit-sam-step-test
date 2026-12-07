# Exposure ledger

Every look at data that could inform the design, in order. The evaluation cohort must stay unseen until the sealed run.

| Date | What was looked at | Slice | Effect on the design |
|---|---|---|---|
| 2026-12-02 | Table 2 and the Section 5 table of the paper (published numbers) | none | Set the reported values, the ordering checks and the hypothesis. |
| 2026-12-02 | HTTP HEAD of the five pinned inputs (sizes, revisions, hashes) | none | Pinned inputs; no image or prediction was seen. |
| 2026-12-02 05:39 | none (privacy scan of the sealed PROTOCOL.md) | none | The first seal (kept as results/freeze-superseded-1.json) was replaced before any data exposure: only the Unrun commands changed, from absolute local paths to package-relative ones. |
| 2026-12-02 05:46 to 05:49 | The first bytes of the ImageNet-V2 archive (the failed stream, then a 300-byte range request) | none | AMENDMENT-1: stream mode only. No image, label or prediction was seen. |
| 2026-12-02 05:46 to 06:42 | Both archives streamed by the sealed preparation step; the cohort slices were kept with one sha256 per image (results/data-imagenet-v2.json, results/data-imagenet-r.json) | development and evaluation slices stored, not scored | None. |
| 2026-12-02 06:44 to 06:46 | Run baseline-dev1: SAM-B/16 and SAM-B/32 predictions on the development slices (500 V2, 1,000 ImageNet-R images) | development | Verdict pass (results/baseline-verdict.json). The seal of 05:39:55 predates the run, so the design could not change and did not. |
| 2026-12-02 06:46 to 06:56 | Run extension-eval1 by the sealed runner: alpha calibration on development ranks 101 to 200, then the 1,000 V2 and 1,000 ImageNet-R evaluation images | development and evaluation | The evaluation cohort is now exposed, under results/freeze.json. |
| 2026-12-02 07:05 to 07:20 | Design-stage relaunch: read results/runs/baseline-dev1/summary.json to recompute the verdict and the power check (results/power-check-dev.txt). Did not open results/runs/extension-eval1/summary.json or its progress lines. | development | None. See the note on the seal below. |
| 2026-12-02 about 07:22 | Stage 9: read the outputs of extension-eval1 (summary.json, progress.jsonl, receipt.json.gz) to write results/extension-run.json and report the primary result | evaluation (outputs of the sealed run) | None: the design was sealed at 05:39:55 and the run ended at 06:56:40. No new evaluation run was started. |
| 2026-12-02 07:27 to 07:35 | Stages 10 and 11: validate/validate_extension.py read the outputs of extension-eval1, the two data records, the seal and the baseline records, and hashed the 3,500 slice images. The clean rerun was queued at 07:27:06 and cancelled at 07:32:15 before it got a heavy slot; it scored no image and made no run directory. | evaluation (outputs of the sealed run) | None: no new evaluation run. |
| 2026-12-02 07:37 to 07:41 | Clean rerun extension-rerun1, planned in PROTOCOL.md (Commands): the sealed runner, bytecode off and the model cache offline, used the same 32 development images for the gradient direction and the same 100 for calibration, and scored the same 1,000 V2 and 1,000 ImageNet-R evaluation images. validate/compare_rerun.py then read both summaries. | development and evaluation | None: the runner's seal check passed before the run (it refuses to start otherwise), and the rerun matched the first run in 34 of 34 compared fields (results/rerun.json). |

## Seal of record

The relaunch was asked to keep the 05:39:55 seal as results/freeze-superseded-2.json and seal again before any evaluation image is scored. It did not, because the evaluation images had already been scored at 06:46 to 06:56 by the sealed runner under that seal (results/stage9-chain.log). A new seal now would postdate the evaluation and detach extension-eval1 from the seal it ran under. results/freeze.json stays the seal of record and no freeze-superseded-2.json exists.

What the record shows about order: the protocol, the runner and the Failure handling rule for a failed baseline were sealed at 05:39:55. The Tolerance rules were written into BASELINE_FIDELITY.md before the run, and scripts/baseline_verdict.py, which applies them, was written at 05:50. The baseline ran at 06:44. BASELINE_FIDELITY.md is not covered by any seal, so the pre-run wording of its Tolerance section rests on those file times and on the stage log, not on a hash. The chain script started the extension only after a passing verdict.

Status at 05:40, kept for the record: no image, label or model output from ImageNet-V2 or ImageNet-R had been seen, and the development slice had not been run. Both statements stopped holding at 06:44.

Stage 9 (2026-12-02) also kept results/freeze.json as the seal of record, for the reason above: the evaluation images were scored at 06:46 to 06:56 under it. `check_seal` reported 0 changed of 8 sealed files when results/extension-run.json was written.
