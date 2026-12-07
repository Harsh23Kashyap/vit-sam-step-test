# Paper selection: Boqing Gong, Boston University

Checked 2026-12-02. Quick depth: a shortlist of 2 candidates, taking the first that passes the feasibility gate. The gate requires released code installable with pip or npm, public data, and a primary experiment under 30 minutes on a CPU-only Apple laptop, counting its clean rerun. Substance scores use the standard weights (scientific value 30, centrality 25, headroom 20, scale invariance 15, application and fit 10). Scores are my judgment from the pages read.

## Candidate 1: KeyRec: Bounded Visual Memory for Streaming and Long-Video Understanding

- Venue and year: arXiv preprint 2609.32182v1, 26 Sep 2026, cs.CV. Paper license CC BY 4.0.
- Authors (7): Zihan Chen (University of Virginia; Google), Xuejian Rong, Xiaojuan Wang, Boqing Gong, Adi Zicher, Yael Pritch, Nikhil Karnad (all Google). Gong is author 4 of 7, affiliation Google.
- Open access: https://arxiv.org/abs/2609.32182
- Code: no repository link in the paper's HTML version (the only GitHub links there point to the HTML converter and arXiv feedback).
- Data: four streaming and long-video benchmarks, LongVideoBench among them. Not checked further after the gate failed.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: fail (no released code)
  - data: not checked
  - compute fit: fail. The method runs inside 2B to 4B vision-language backbones (Gemma 4 E2B and E4B, NEO-ov 2B) over long videos, and the paper reports GPU latency and peak GPU memory. Hundreds of video questions answered by such a model on a laptop CPU would not finish in 15 minutes.
  - scale: not assessed
- Gate result: FAIL
- Substance scores: scientific value 22/30, centrality 22/25 (his 2026 video work), headroom 14/20, scale invariance 5/15 (the effect depends on long-context VLM inference), application and fit 4/10. Total 67/100.

## Candidate 2: When Vision Transformers Outperform ResNets without Pre-training or Strong Data Augmentations

- Venue and year: ICLR 2022 (spotlight); arXiv 2106.01548v3, 13 Mar 2022. Paper license: arXiv non-exclusive distribution license 1.0.
- Authors (3): Xiangning Chen (Google Research; Department of Computer Science, UCLA), Cho-Jui Hsieh (UCLA), Boqing Gong (Google Research). Gong is the last author, 3 of 3.
- Open access: https://arxiv.org/abs/2106.01548
- Code and checkpoints:
  - The abstract points to https://github.com/google-research/vision_transformer (Apache License 2.0, LICENSE file read). Its README lists `gs://vit_models/sam` as "Models pre-trained on ImageNet with [SAM]".
  - The public bucket listing for that prefix holds five SAM-trained files: ViT-B_16, ViT-B_32, ViT-L_16, ViT-L_32 and ViT-S_16. It holds no vanilla (non-SAM) ImageNet checkpoints.
  - timm 1.0.31 (pip, Apache-2.0, LICENSE file read) loads the B/16 and B/32 files as `vit_base_patch16_224.sam_in1k` and `vit_base_patch32_224.sam_in1k`. Each Hugging Face repo ships `model.safetensors` and declares license apache-2.0.
- Data:
  - ImageNet-R: 30,000 images of renditions of 200 ImageNet classes, a public tar download; repository license MIT (LICENSE read).
  - ImageNet-V2: three test sets of 10,000 images each, public on Hugging Face; repository license MIT (LICENSE read).
  - The ImageNet-V2 README describes collecting its images from Flickr. Both MIT files cover the repositories, and neither README states a separate image license, so the images stay local for evaluation and are not redistributed.
- Feasibility gate:
  - authorship: pass
  - access: pass
  - artifact: pass (released checkpoints, pip package, safetensors)
  - data: pass (public, no registration)
  - compute fit: pass, estimated and not measured. The run is inference only. The timm card gives 16.9 GMACs per image for ViT-B/16, and ViT-B/32 is cheaper. At a conservative 20 images per second on the CPU, 2,000 images per benchmark and model take about 7 minutes for both models on both benchmarks (8,000 forward passes). That gives about 13 minutes with the clean rerun, inside the 30-minute limit.
  - scale: pass for the fidelity check. At 2,000 images the binomial standard error is about 1.0 point near 26% accuracy and about 1.05 points near 67%.
- Scale limit: the paper's SAM gain over vanilla training (+6.2 points on V2 and +6.3 on ImageNet-R for ViT-B/16, Table 2) cannot be measured locally, because no vanilla checkpoints were released. Locally the effect shows only as the released SAM rows of Table 2 and the B/16 over B/32 ordering (67.5 vs 60.0 on V2, 26.4 vs 24.0 on ImageNet-R).
- Gate result: PASS
- Substance scores: scientific value 24/30, centrality 17/25 (his stated focus on generalization and robustness, though this is his 2022 Google work), headroom 14/20, scale invariance 13/15 (an inference-only accuracy that a subset estimates with known sampling error), application and fit 9/10. Total 77/100.

## Chosen paper

Chosen paper: Candidate 2, "When Vision Transformers Outperform ResNets without Pre-training or Strong Data Augmentations" (Chen, Hsieh and Gong, ICLR 2022).

Why it won: it is the first of the two that passes the gate. Candidate 1 fails on artifact and on compute fit.

The primary experiment, proposed and unrun: top-1 accuracy of the released ViT-B/16-SAM and ViT-B/32-SAM checkpoints on fixed, seeded subsets of ImageNet-R and ImageNet-V2, compared with the Table 2 values. For ImageNet-R that is 26.4 and 24.0; for V2 it is 67.5 and 60.0.
