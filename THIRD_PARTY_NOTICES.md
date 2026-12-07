# Third-party notices

## Design reference

- Unslop by Damir Sokolovsky (https://heydamir.design/unslop), commit 620163e, licensed CC BY 4.0. Its signs list and passes were used to review the site design; website/UNSLOP_REVIEW.md records the audit. No Unslop text or code is copied into the site.

## Data used by the site

- timm (huggingface/pytorch-image-models) v1.0.31, Apache-2.0: the files timm/data/_info/imagenet_synsets.txt and imagenet_synset_to_lemma.txt. website/build/imagenet-class-words.json keeps the first lemma of each of the 1,000 ImageNet classes, in class-index order, with the sha256 of both source files; the site uses these words to name its saved cases.
- The per-image outcomes shown on the site come from this study's own run outputs. No ImageNet-V2 or ImageNet-R image is copied into the site.

## Build tools

- Vite (MIT) and TypeScript (Apache-2.0), installed from npm as development dependencies of website/; their license files are in website/node_modules after `npm ci`. TypeScript is not bundled; the built script in website/dist includes Vite's small module preload helper (MIT) beside this site's own code.

## Python environment

Installed from PyPI by `environment/uv.lock` and not redistributed here; each wheel carries its own license file. Licenses as declared in the installed package metadata on 2026-12-02:

- torch 2.15.0: Apache-2.0 AND BSD-3-Clause, with further components (BSD-2-Clause, BSL-1.0, ISC, MIT, Zlib) listed in its metadata
- torchvision 0.29.2: BSD
- timm 1.0.31: Apache-2.0
- numpy 2.5.5: BSD-3-Clause, with bundled components under 0BSD, MIT, Zlib and CC0-1.0
- pillow 13.0.0: MIT-CMU
- safetensors 0.8.0 and huggingface_hub 2.5.0: Apache-2.0
- pytest 9.2.0: MIT
- The remaining dependencies in `environment/uv.lock` declare MIT, BSD, Apache-2.0, MPL-2.0 AND MIT (tqdm) or PSF-2.0 (typing_extensions).
