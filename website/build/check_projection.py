"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data as pd  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in pd.load("claims.json")["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    summary = pd.load("results/runs/extension-eval1/summary.json")
    per_image = {}
    for m, key in pd.MODELS.items():
        per_image[m] = {}
        for cond in pd.CONDITIONS:
            bits = [int(b) for b in summary["per_image"][key][cond]]
            per_image[m][cond] = bits
            if data["per_image"][m][cond] != "".join(map(str, bits)):
                problems.append(f"per_image {m} {cond} differs from summary.json")
    evaluation = pd.load("results/data-imagenet-v2.json")["slices"]["evaluation"]
    if len(data["images"]) != len(evaluation):
        problems.append("image count differs")
    for img, item in zip(data["images"], evaluation):
        folder, name = item["path"].split("/")[-2:]
        if img != {"file": name.rsplit(".", 1)[0], "cls": int(folder)}:
            problems.append(f"image {img['file']} differs from the evaluation slice")
            break
    words = json.load(open(pd.WORDS))["words"]
    if data["cases"] != pd.cases(per_image, data["images"], words):
        problems.append("cases differ from the selection rule")
    if data["figures"] != pd.figures(per_image, claims):
        problems.append("figures differ from the per-image arrays")
    for rel, digest in data["inputs"].items():
        if pd.sha256(os.path.join(pd.PKG, rel)) != digest:
            problems.append(f"{rel} changed after the build")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
