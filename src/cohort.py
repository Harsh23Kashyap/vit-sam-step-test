"""Cohort rule: rank archive members by a salted sha256 of their path, then cut fixed-size slices."""
import hashlib

SALT = "vit-sam-flatness-v1"

# keep_below is the streaming pre-filter on u(path); it is loose enough that the slices below always fill.
SPLITS = {
    "imagenet-v2": {"evaluation": 1000, "development": 500, "keep_below": 0.20},
    "imagenet-r": {"evaluation": 1000, "development": 1000, "keep_below": 0.09},
}


def u(path):
    return int(hashlib.sha256(f"{SALT}:{path}".encode()).hexdigest()[:13], 16) / 16 ** 13


def split(paths, bench):
    cfg = SPLITS[bench]
    ranked = sorted(set(paths), key=lambda p: (u(p), p))
    n_eval, n_dev = cfg["evaluation"], cfg["development"]
    if len(ranked) < n_eval + n_dev:
        raise ValueError(f"{bench}: {len(ranked)} images kept, need {n_eval + n_dev}")
    return {"evaluation": ranked[:n_eval], "development": ranked[n_eval:n_eval + n_dev]}


def label_of(path, bench, synsets=None):
    parts = path.split("/")
    if bench == "imagenet-v2":
        return int(parts[-2])
    return synsets.index(parts[-2])


def safe_member(name):
    return not (name.startswith("/") or ".." in name.split("/"))
