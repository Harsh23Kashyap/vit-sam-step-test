# Data and licenses

Nothing below is redistributed in this repository. Model files and image slices live in a shared cache outside it (`VIT_SAM_CACHE`, default `../../cache`), and each is checked by sha256 when it is used.

## Models

| Model | Source and revision | File and sha256 | License (as declared) |
|---|---|---|---|
| ViT-B/16-SAM | Hugging Face `timm/vit_base_patch16_224.sam_in1k` @ 9549a58a4a1439f13f0f81d724da8b6b293b0c71 | `model.safetensors`, 346,284,714 bytes, 994a962890d6756efdc09d15c9167636d8dd84ca4738a1c9e8246c09a2febede | apache-2.0 (model card) |
| ViT-B/32-SAM | Hugging Face `timm/vit_base_patch32_224.sam_in1k` @ 3286143eed181cc6f9add84b96d3068eec45e72f | `model.safetensors`, 352,911,016 bytes, debfd8f458b93ec1cc110cbef03bc5748b8f811cd63cc72aa4f2af375632af60 | apache-2.0 (model card) |
| ViT-B/16 AugReg | Hugging Face `timm/vit_base_patch16_224.augreg_in1k` @ 458542882691a06a8b667c6fb5fe5c9573093a81 | `model.safetensors`, 346,284,714 bytes, 678a1ce471be7da9822fe2508497a5bcf6da4c6802053151b232ba88a42c21a2 | apache-2.0 (model card) |

The two SAM checkpoints are timm's Hugging Face copies of the SAM weights that the paper's code repository, google-research/vision_transformer (Apache License 2.0), lists at `gs://vit_models/sam`. All three hashes matched on download (`results/model-prefetch.log`). Only `model.safetensors` is fetched, and no remote code runs.

## Data

| Benchmark | Source | Archive sha256 | Kept here | License |
|---|---|---|---|---|
| ImageNet-V2 matched-frequency (10,000 images) | https://huggingface.co/datasets/vaishaal/ImageNetV2/resolve/main/imagenetv2-matched-frequency.tar.gz | f0c37fdf925916b19ea1323cd9a2208cdb6959ba2c32eef2a7fc393835c9ca7c | 1,500 images in the cache, by the cohort rule; per-image sha256 in `results/data-imagenet-v2.json` | Repository github.com/modestyachts/ImageNetV2: MIT. Its README describes collecting the images from Flickr and states no separate image license. |
| ImageNet-R (30,000 images, 200 classes) | https://people.eecs.berkeley.edu/~hendrycks/imagenet-r.tar | 18c6bf493b39a0d975d48e587437f562caab9c52ae6327dcfa9dd8eb54aa1b52 (computed while streaming; none is published) | 2,000 images in the cache; per-image sha256 in `results/data-imagenet-r.json` | Repository github.com/hendrycks/imagenet-r: MIT. No separate image license is stated. |

Because neither repository states an image license, the images are used locally for evaluation only. The website shows per-image outcomes, file ids and class words, never the images.

## Paper

Chen, Hsieh and Gong, "When Vision Transformers Outperform ResNets without Pre-training or Strong Data Augmentations", ICLR 2022, arXiv 2106.01548v3, under the arXiv non-exclusive distribution license 1.0. This repository quotes its reported numbers and does not copy the PDF.

## Our code

MIT, in `LICENSE`. Third-party software is listed in `THIRD_PARTY_NOTICES.md`.
