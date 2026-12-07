# Ideas

## Candidates

1. Worst-case versus random weight perturbation on held-out data (chosen). Compare SAM-B/16 with AugReg-B/16 under a perturbation along the loss gradient and under a random perturbation, both scaled to the same fraction of each weight tensor's norm, and score accuracy on ImageNet-V2. Inference plus one gradient per model.
2. ImageNet-R label space. Score the released SAM checkpoints with 1,000-way and with 200-class predictions and see which matches Table 2. Cheap, but it settles a reporting question, not a mechanism.
3. Evaluation crop sensitivity. Score the same checkpoints at crop 0.875, 0.9 and 1.0. A fidelity question, kept as a note for the baseline.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the chosen paper itself: its Section 5 table (main.tex lines 600 to 632) reports lambda_max and the loss under Gaussian weight noise for ViT-B/16, ViT-B/16-SAM and ViT-B/16-AUG on ImageNet training data. Candidate 1 differs in three ways: held-out images, an independently trained augmented checkpoint, and accuracy along the loss gradient instead of the Hessian eigenvalue.

## Chosen hypothesis

Mechanism: the paper credits SAM's robustness to lower worst-case curvature, and finds that strong augmentation flattens the loss on average but leaves lambda_max high (1659.3 against 20.9). If that difference is real and carries to held-out images, a step along the loss gradient should hurt the augmented model more than the SAM model, while a random step of the same relative size should hurt both by a similar amount.

Prediction, on 1,000 ImageNet-V2 images: the drop gap D (AugReg drop minus SAM drop, in accuracy points) along the gradient direction is positive, and larger than the same gap under a random direction.

Outcomes that can be told apart:
- supported: D has a 95% interval above 0;
- tie: the interval sits inside plus or minus 5 points;
- contradicted: the interval sits below 0;
- the mechanism split is shown only if the per-image difference between the gradient gap and the random gap also has an interval above 0.
