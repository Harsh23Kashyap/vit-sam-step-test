# Gap: Chen, Hsieh and Gong, ICLR 2022 (arXiv 2106.01548v3)

## Demonstrated

- ViT-B/16 and Mixer-B/16 trained from scratch on ImageNet-1k with Inception-style preprocessing sit at sharp minima. For ViT-B/16 the dominant Hessian eigenvalue is 738.8 and the training loss under Gaussian weight noise is 6.66 (Table 1).
- SAM lowers both, to 20.9 and 0.96 for ViT-B/16, and raises top-1 from 74.6 to 79.9 on ImageNet and from 46.6 to 56.5 on ImageNet-C (Table 1). Table 2 adds V2 67.5 and ImageNet-R 26.4 for ViT-B/16-SAM, and 60.0 and 24.0 for ViT-B/32-SAM.
- Section 5 compares SAM with strong augmentation for ViT-B/16 (main.tex lines 600 to 632, a page skimmed in the reading stage and read in the LaTeX for this stage). The augmented model has lambda_max 1659.3 against 20.9 for SAM, but a similar average flatness: training loss under Gaussian weight noise 1.23 against 0.96. The authors read this as SAM reducing worst-case curvature while augmentation smooths the loss on average.
- Assumptions: all numbers are on ImageNet-1k training data, at 224 x 224, for models the authors trained themselves.

## Reproducible here

- Inference only. The SAM checkpoints for ViT-B/16 and ViT-B/32 are public (timm `sam_in1k`, safetensors). ImageNet-V2 and ImageNet-R are public downloads.
- Not reproducible: the vanilla and augmented ViT-B/16 checkpoints from the paper were not released, so the SAM gains and the Section 5 table cannot be recomputed. ImageNet-1k training data needs registration, so the training-set sharpness numbers cannot be recomputed either.
- A public stand-in for the augmented model exists: `vit_base_patch16_224.augreg_in1k`, trained on ImageNet-1k only for 300 epochs with strong augmentation (`aug_strong2`), weight decay 0.1, dropout 0.1 and stochastic depth 0.1, per the checkpoint file name in timm 1.0.31. It is a different training run from the paper's ViT-B/16-AUG.

## Weakness

- The worst-case versus average split rests on one augmented model and on training data only. Nothing in the pages read shows whether the split holds on held-out images or for an independently trained augmented checkpoint.
- Table 2 does not name the ImageNet-V2 test set or say whether ImageNet-R predictions were restricted to its 200 classes, and the evaluation crop is not stated in the pages read.

## Prior work

- The paper itself measures average flatness for SAM and augmentation (Section 5 table). In the pages read and in that passage, it does not measure accuracy under perturbations along the loss gradient on held-out data, and it does not use the AugReg checkpoints.
- Not searched at quick depth: later work on SAM, flatness and robustness may already contain this test. The idea is recorded as unchecked for novelty.

## Outcomes

- Useful: on held-out ImageNet-V2 images, SAM-B/16 loses less accuracy than AugReg-B/16 under a perturbation along the loss gradient, with a 95% interval above 0, while the gap under a random perturbation of the same relative size is smaller. That matches the paper's worst-case versus average reading on an independent control.
- Tie: the gradient-direction gap has a 95% interval inside plus or minus 5 points. The paper's lambda_max gap of about 80 times (1659.3 against 20.9) then does not show as an accuracy gap on held-out data.
- Failure of the idea: the control loses less accuracy than SAM along the gradient direction, or the baseline check of the released SAM rows falls outside tolerance (then no extension result is interpretable).
