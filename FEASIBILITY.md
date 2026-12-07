# Feasibility

Checked 2026-12-02. Evidence label for everything below except the lock and the tests: proposed, unrun.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- `environment/uv.lock`, resolved with `cd environment && uv lock --python 3.12` (53 packages, exit 0). Key pins: torch 2.15.0, timm 1.0.31, numpy 2.5.5, pillow 13.0.0, safetensors 0.8.0, huggingface-hub 2.5.0, pytest 9.2.0.
- The full environment was not installed in this stage. The unit tests ran with `uv run --no-project --python 3.12 --with pytest==9.2.0 --with numpy==2.5.5 python -m pytest -q tests`: 9 passed, 1 skipped (the torch test). Log: `results/pre-seal-tests.log`.

## Pinned inputs

| Input | Revision or URL | Size (bytes) | sha256 (source of the hash) |
|---|---|---|---|
| ViT-B/16-SAM `model.safetensors` | timm/vit_base_patch16_224.sam_in1k @ 9549a58a4a1439f13f0f81d724da8b6b293b0c71 | 346,284,714 | 994a962890d6756efdc09d15c9167636d8dd84ca4738a1c9e8246c09a2febede (Hugging Face LFS etag) |
| ViT-B/32-SAM `model.safetensors` | timm/vit_base_patch32_224.sam_in1k @ 3286143eed181cc6f9add84b96d3068eec45e72f | 352,911,016 | debfd8f458b93ec1cc110cbef03bc5748b8f811cd63cc72aa4f2af375632af60 (LFS etag) |
| ViT-B/16 AugReg `model.safetensors` | timm/vit_base_patch16_224.augreg_in1k @ 458542882691a06a8b667c6fb5fe5c9573093a81 (apache-2.0) | 346,284,714 | 678a1ce471be7da9822fe2508497a5bcf6da4c6802053151b232ba88a42c21a2 (LFS etag) |
| ImageNet-V2 matched-frequency | https://huggingface.co/datasets/vaishaal/ImageNetV2/resolve/main/imagenetv2-matched-frequency.tar.gz | 1,264,079,360 | f0c37fdf925916b19ea1323cd9a2208cdb6959ba2c32eef2a7fc393835c9ca7c (LFS etag) |
| ImageNet-R | https://people.eecs.berkeley.edu/~hendrycks/imagenet-r.tar | 2,191,079,936 | none published; computed while streaming |

Sizes and etags come from HTTP HEAD responses on 2026-12-02. The runner recomputes every model hash before loading and stops on a mismatch.

## Disk and cache

- The archives are streamed once and never stored. Only the two cohort slices are kept: 1,500 V2 images and 2,000 ImageNet-R images, an estimated 0.35 GB from the archive averages.
- Models: about 1.05 GB for the three checkpoints, under `cache/models/hf`.
- Blocker: the shared cache measured 15,441,668 KiB on 2026-12-02, which is already above its 15 GB cap. No download was started. The orchestrator has to make room for about 1.4 GB before the baseline can run.

## Compute (estimates, not measured)

- Baseline: 1,500 forward passes per model (500 V2 and 1,000 ImageNet-R development images), 3,000 in total.
- Extension: about 3,000 V2 passes per model plus 1,000 ImageNet-R passes per model, calibration on 100 development images, and one 32-image gradient per model.
- At the 20 images per second assumed in the selection stage for ViT-B/16, one extension run takes about 8 to 10 minutes, and the clean rerun doubles that.

## Preflight

- Done: lock resolution, the 10 unit tests (9 ran), HEAD checks of all five inputs.
- Not done at 05:40: environment install, downloads, any model load, any timing. All of these ran later the same day; see below.

## Update, 2026-12-02 07:18 (from the logs in results/ and environment/)

- Install: `cd environment && uv sync --frozen --python 3.12`, exit 0, 31 packages (environment/sync.log). Unit tests with the full environment: 10 passed, including the torch test, exit 0 (results/stage9-tests.log).
- Models: all three `model.safetensors` files downloaded at the pinned revisions in about 40 s each, sha256 equal to the pins above (results/model-prefetch.log).
- Archives: ImageNet-V2 streamed in 1,808 s, sha256 f0c37fdf..., equal to the pin; 10,000 members. ImageNet-R streamed in 3,381 s, sha256 18c6bf493b39a0d975d48e587437f562caab9c52ae6327dcfa9dd8eb54aa1b52, computed while streaming; 30,000 members. The first V2 attempt failed on the archive format (AMENDMENT-1).
- Kept slices: 180,860 KiB for V2 and 142,152 KiB for ImageNet-R (`du -sk`), about 0.33 GB against the 0.35 GB estimate.
- Measured compute: the baseline took 117 s for 3,000 forward passes over two models, about 26 images per second including model loads. The extension run took 634 s (10.6 minutes), just over the 8 to 10 minute estimate.
- Cache: 15,423,768 KiB by `du -sk` at 07:18, under the 18 GB cap set by the orchestrator. The 05:40 blocker is resolved.
