"""Stream a benchmark archive once, keep only the pre-filtered members, then trim to the two cohort slices.

Usage: python scripts/prepare_data.py imagenet-v2|imagenet-r
The full archive is hashed while it streams and is never stored.
"""
import hashlib
import json
import os
import shutil
import sys
import tarfile
import urllib.request

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import cohort  # noqa: E402
from evaluate import cache_root  # noqa: E402

ARCHIVES = {
    "imagenet-v2": {"url": "https://huggingface.co/datasets/vaishaal/ImageNetV2/resolve/main/imagenetv2-matched-frequency.tar.gz",
                    "mode": "r|gz", "bytes": 1264079360,
                    "sha256": "f0c37fdf925916b19ea1323cd9a2208cdb6959ba2c32eef2a7fc393835c9ca7c"},
    "imagenet-r": {"url": "https://people.eecs.berkeley.edu/~hendrycks/imagenet-r.tar",
                   "mode": "r|", "bytes": 2191079936, "sha256": None},
}


class HashingReader:
    def __init__(self, raw):
        self.raw, self.h, self.n = raw, hashlib.sha256(), 0

    def read(self, size=-1):
        block = self.raw.read(size)
        self.h.update(block)
        self.n += len(block)
        return block


def main(bench):
    spec = ARCHIVES[bench]
    out_dir = os.path.join(cache_root(PKG), "datasets", f"{bench}-subset-{cohort.SALT}")
    record_path = os.path.join(PKG, "results", f"data-{bench}.json")
    if os.path.exists(record_path):
        sys.exit(f"{record_path} exists; data records are write-once")
    os.makedirs(out_dir, exist_ok=False)
    keep_below = cohort.SPLITS[bench]["keep_below"]
    members, kept = [], []
    with urllib.request.urlopen(spec["url"], timeout=60) as resp:
        reader = HashingReader(resp)
        with tarfile.open(fileobj=reader, mode=spec["mode"]) as tf:
            for m in tf:
                if not m.isfile() or not cohort.safe_member(m.name) or not m.name.lower().endswith((".jpg", ".jpeg", ".png")):
                    continue
                members.append(m.name)
                if cohort.u(m.name) < keep_below:
                    dest = os.path.join(out_dir, m.name)
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    with tf.extractfile(m) as src, open(dest, "xb") as dst:
                        shutil.copyfileobj(src, dst)
                    kept.append(m.name)
        while reader.read(1 << 20):
            pass
    slices = cohort.split(kept, bench)
    chosen = set(slices["evaluation"]) | set(slices["development"])
    for name in kept:
        if name not in chosen:
            os.remove(os.path.join(out_dir, name))
    record = {
        "bench": bench, "url": spec["url"], "archive_bytes": reader.n, "archive_sha256": reader.h.hexdigest(),
        "archive_sha256_expected": spec["sha256"], "members": len(members), "prefiltered": len(kept),
        "image_dir": out_dir,
        "classes": sorted({n.split("/")[-2] for n in members}) if bench == "imagenet-r" else [],
        "slices": {k: [{"path": p, "sha256": hashlib.sha256(open(os.path.join(out_dir, p), "rb").read()).hexdigest()}
                       for p in v] for k, v in slices.items()},
    }
    os.makedirs(os.path.dirname(record_path), exist_ok=True)
    with open(record_path, "x") as f:
        json.dump(record, f, indent=1)
    if spec["sha256"] and record["archive_sha256"] != spec["sha256"]:
        sys.exit(f"archive sha256 {record['archive_sha256']} differs from the published {spec['sha256']}")
    print(json.dumps({k: record[k] for k in ("bench", "archive_bytes", "archive_sha256", "members", "prefiltered")}))


if __name__ == "__main__":
    main(sys.argv[1])
