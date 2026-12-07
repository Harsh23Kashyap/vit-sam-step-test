# Sources

All sources were accessed on 2026-12-02.

## Chosen paper
- Chen, Hsieh and Gong, "When Vision Transformers Outperform ResNets without Pre-training or Strong Data Augmentations", ICLR 2022 (spotlight).
  - PDF: https://arxiv.org/pdf/2106.01548v3 (arXiv v3, 13 Mar 2022; 20 pages; sha256 dbb982bdfbef0946070359f737663a96af81b869574cb894eefb730422bfa2c7).
  - LaTeX source bundle: https://arxiv.org/e-print/2106.01548v3 (sha256 5362925cce5dfd8a9106f924bd0bd776c3dee14dd4fa82fb9fb02d9b6b46d042).
  - License: arXiv non-exclusive distribution license 1.0 (http://arxiv.org/licenses/nonexclusive-distrib/1.0/).
  - Used for: the method, the Table 1 and Table 2 numbers, the stated limitations, and author affiliations. Tables 1 to 3 were read from the LaTeX and checked against the rendered PDF pages 3 and 6.

## Code and checkpoints
- google-research/vision_transformer, https://github.com/google-research/vision_transformer at commit 64801f1b3b367b3611cc27a3d45cc22870a36fb3. Apache License 2.0 (LICENSE read). Used for: the README entry naming `gs://vit_models/sam` as the SAM checkpoint location.
- Public bucket listing, https://storage.googleapis.com/storage/v1/b/vit_models/o?prefix=sam/. It lists ViT-B_16.npz (346,339,542 bytes), ViT-B_32.npz (352,965,846 bytes), ViT-L_16.npz, ViT-L_32.npz and ViT-S_16.npz. Used for: confirming which checkpoints were released, and that no vanilla ones were.
- timm (huggingface/pytorch-image-models), https://github.com/huggingface/pytorch-image-models at tag v1.0.31 (ref 43b549bfe9d680bc94284cfd0b611152d18e97d7). Apache-2.0 (LICENSE read). Used for: `timm/models/vision_transformer.py` (sha256 61f96ca28efc806ca9cfa4b40659ee9e0b4019c48a0107981ea0e575225d6e05), lines 2030 to 2044 (`_cfg` defaults) and 2205 to 2210 (the two `sam_in1k` entries).
- Hugging Face model repos:
  - https://huggingface.co/timm/vit_base_patch16_224.sam_in1k (revision 9549a58a4a1439f13f0f81d724da8b6b293b0c71)
  - https://huggingface.co/timm/vit_base_patch32_224.sam_in1k (revision 3286143eed181cc6f9add84b96d3068eec45e72f)
  - Both declare license apache-2.0 and ship model.safetensors. Used for: checkpoint availability, file format, and the ViT-B/16 cost (86.6M parameters, 16.9 GMACs at 224 x 224).

## Data
- ImageNet-R (Hendrycks et al., "The Many Faces of Robustness", ICCV 2021), https://github.com/hendrycks/imagenet-r at commit 3131cacee97c407bd2ecea15846a67817a64f924. MIT License (LICENSE read). Tar download: https://people.eecs.berkeley.edu/~hendrycks/imagenet-r.tar. Used for: dataset size and source (30,000 images, 200 classes). Not downloaded in this stage.
- ImageNetV2 (Recht et al., 2019), https://github.com/modestyachts/ImageNetV2 at commit 0b0c3fe89058e4c7ee2348938b3f4f706a931bf3. MIT License (LICENSE read). Test sets at https://huggingface.co/datasets/vaishaal/ImageNetV2. Used for: dataset size and variants (three test sets of 10,000 images each). Not downloaded in this stage.

## Other candidate
- Chen et al., "KeyRec: Bounded Visual Memory for Streaming and Long-Video Understanding", https://arxiv.org/abs/2609.32182 and https://arxiv.org/html/2609.32182v1 (v1, 26 Sep 2026). CC BY 4.0. Used for: authorship, affiliations, backbones and code availability in the selection gate.

## Author position
- Boston University, Department of Computer Science profile, https://www.bu.edu/cs/profiles/boqing-gong/. Used for: confirming that the author is a current Boston University faculty member.
