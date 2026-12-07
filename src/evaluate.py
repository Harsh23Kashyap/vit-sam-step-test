"""Model loading, inference, ImageNet-R scoring and weight-space perturbations."""
import contextlib
import hashlib
import os

import numpy as np

MODELS = {
    "sam_b16": {"timm": "vit_base_patch16_224", "repo": "timm/vit_base_patch16_224.sam_in1k",
                "revision": "9549a58a4a1439f13f0f81d724da8b6b293b0c71",
                "sha256": "994a962890d6756efdc09d15c9167636d8dd84ca4738a1c9e8246c09a2febede"},
    "sam_b32": {"timm": "vit_base_patch32_224", "repo": "timm/vit_base_patch32_224.sam_in1k",
                "revision": "3286143eed181cc6f9add84b96d3068eec45e72f",
                "sha256": "debfd8f458b93ec1cc110cbef03bc5748b8f811cd63cc72aa4f2af375632af60"},
    "augreg_b16": {"timm": "vit_base_patch16_224", "repo": "timm/vit_base_patch16_224.augreg_in1k",
                   "revision": "458542882691a06a8b667c6fb5fe5c9573093a81",
                   "sha256": "678a1ce471be7da9822fe2508497a5bcf6da4c6802053151b232ba88a42c21a2"},
}

ALPHA_GRID = {"gradient": [0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1],
              "random": [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0]}
TARGET_MEAN_DROP = 0.10


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def load_model(key, cache_dir):
    import timm
    import torch
    from huggingface_hub import hf_hub_download
    from safetensors.torch import load_file

    spec = MODELS[key]
    path = hf_hub_download(spec["repo"], "model.safetensors", revision=spec["revision"], cache_dir=cache_dir)
    digest = sha256_file(path)
    if digest != spec["sha256"]:
        raise RuntimeError(f"{key}: sha256 {digest} does not match the pinned {spec['sha256']}")
    model = timm.create_model(spec["timm"], pretrained=False, num_classes=1000)
    model.load_state_dict(load_file(path))
    model.eval()
    torch.set_grad_enabled(False)
    return model


def transform_for(model):
    import timm.data
    cfg = timm.data.resolve_data_config(model=model)
    return timm.data.create_transform(**cfg), cfg


def predict(model, transform, paths, batch=32):
    import torch
    from PIL import Image

    top1 = []
    logits_all = []
    for i in range(0, len(paths), batch):
        x = torch.stack([transform(Image.open(p).convert("RGB")) for p in paths[i:i + batch]])
        with torch.no_grad():
            z = model(x).float().numpy()
        logits_all.append(z)
        top1.append(z.argmax(1))
    return np.concatenate(top1), np.concatenate(logits_all)


def masked_argmax(logits, class_indices):
    idx = np.asarray(sorted(class_indices))
    return idx[logits[:, idx].argmax(1)]


def perturbable(model):
    return [(n, p) for n, p in model.named_parameters() if p.ndim >= 2]


def gradient_direction(model, transform, paths, labels):
    import torch
    from PIL import Image

    x = torch.stack([transform(Image.open(p).convert("RGB")) for p in paths])
    y = torch.as_tensor(labels)
    with torch.enable_grad():
        model.zero_grad(set_to_none=True)
        loss = torch.nn.functional.cross_entropy(model(x), y)
        loss.backward()
    direction = {}
    for name, p in perturbable(model):
        g = p.grad
        if g is not None and float(g.norm()) > 0:
            direction[name] = (g / g.norm() * p.detach().norm()).clone()
    model.zero_grad(set_to_none=True)
    return direction


def random_direction(model, seed):
    import torch

    gen = torch.Generator().manual_seed(seed)
    direction = {}
    for name, p in perturbable(model):
        z = torch.randn(p.shape, generator=gen)
        direction[name] = z / z.norm() * p.detach().norm()
    return direction


@contextlib.contextmanager
def perturbed(model, direction, alpha):
    import torch

    params = dict(model.named_parameters())
    saved = {n: params[n].detach().clone() for n in direction}
    with torch.no_grad():
        for n, d in direction.items():
            params[n].add_(alpha * d)
    try:
        yield model
    finally:
        with torch.no_grad():
            for n, w in saved.items():
                params[n].copy_(w)


def choose_alpha(drops_by_alpha):
    """Smallest alpha whose drop, averaged over the two compared models, reaches the target."""
    for alpha in sorted(drops_by_alpha):
        if float(np.mean(drops_by_alpha[alpha])) >= TARGET_MEAN_DROP:
            return alpha, "target reached"
    return max(drops_by_alpha), "target not reached at the largest alpha"


def paired_drop_gap(clean_a, pert_a, clean_s, pert_s):
    """Per-image (drop of control) minus (drop of SAM), each term in {-1, 0, 1}."""
    return (clean_a.astype(int) - pert_a.astype(int)) - (clean_s.astype(int) - pert_s.astype(int))


def cluster_bootstrap_ci(values, clusters, n_boot=10000, seed=0):
    rng = np.random.default_rng(seed)
    values, clusters = np.asarray(values, float), np.asarray(clusters)
    keys = np.unique(clusters)
    groups = [values[clusters == k] for k in keys]
    sums = np.array([g.sum() for g in groups])
    counts = np.array([len(g) for g in groups])
    picks = rng.integers(0, len(keys), size=(n_boot, len(keys)))
    stats = sums[picks].sum(1) / counts[picks].sum(1)
    return float(values.mean()), float(np.quantile(stats, 0.025)), float(np.quantile(stats, 0.975))


def cache_root(pkg):
    return os.environ.get("VIT_SAM_CACHE", os.path.join(os.path.dirname(os.path.dirname(pkg)), "cache"))
