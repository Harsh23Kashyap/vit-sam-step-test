"""Write public/data.json from validated results only. Fails if a validation did not pass, an input hash changed,
or a projected figure differs from the claims.json display values that back it."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
WORDS = os.path.join(os.path.dirname(__file__), "imagenet-class-words.json")
MODELS = {"augreg": "augreg_b16", "sam": "sam_b16"}
CONDITIONS = ("clean", "gradient", "random")
FATE = {(1, 1): "held", (1, 0): "broken", (0, 0): "wrong", (0, 1): "fixed"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def pct(bits):
    return f"{100 * sum(bits) / len(bits):.1f}"


def figures(per_image, claims):
    """Every figure the page shows, computed from the per-image arrays and checked against its claim."""
    n = len(per_image["augreg"]["clean"])
    top1 = {m: {c: pct(per_image[m][c]) for c in CONDITIONS} for m in MODELS}
    drop = {m: {c: f"{float(top1[m]['clean']) - float(top1[m][c]):.1f}" for c in ("gradient", "random")} for m in MODELS}
    gap = {c: f"{float(drop['augreg'][c]) - float(drop['sam'][c]):.1f}" for c in ("gradient", "random")}
    fig = {"images": f"{n:,}", "top1": top1, "drop": drop, "gap": gap}
    backing = {"C2": [top1["augreg"]["clean"], top1["augreg"]["gradient"], top1["sam"]["clean"], top1["sam"]["gradient"],
                      drop["augreg"]["gradient"], drop["sam"]["gradient"], fig["images"]],
               "C3": [gap["gradient"]],
               "C7": [top1["augreg"]["random"], top1["sam"]["random"], drop["augreg"]["random"], drop["sam"]["random"], gap["random"]]}
    for cid, values in backing.items():
        for v in values:
            assert v in claims[cid]["display_values"], f"figure {v} is not a display value of {cid}"
    return fig


def cases(per_image, images, words):
    """One case per gradient-step pattern that occurs: the first image of that pattern in the sealed evaluation order."""
    seen, out = set(), []
    for i in range(len(images)):
        key = tuple(FATE[(per_image[m]["clean"][i], per_image[m]["gradient"][i])] for m in MODELS)
        if key in seen:
            continue
        seen.add(key)
        out.append({"index": i, "file": images[i]["file"], "word": words[images[i]["cls"]], "augreg": key[0], "sam": key[1]})
    order = ["broken", "held", "wrong", "fixed"]
    out.sort(key=lambda c: (c["augreg"] != "broken" or c["sam"] != "held", order.index(c["augreg"]), order.index(c["sam"])))
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims_list = load("claims.json")["claims"]
    claims = {c["id"]: c for c in claims_list}
    summary = load("results/runs/extension-eval1/summary.json")
    per_image = {m: {c: [int(b) for b in summary["per_image"][key][c]] for c in CONDITIONS} for m, key in MODELS.items()}
    evaluation = load("results/data-imagenet-v2.json")["slices"]["evaluation"]
    images = []
    for item in evaluation:
        folder, name = item["path"].split("/")[-2:]
        images.append({"file": name.rsplit(".", 1)[0], "cls": int(folder)})
    words = json.load(open(WORDS))["words"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims_list],
        "per_image": {m: {c: "".join(map(str, per_image[m][c])) for c in CONDITIONS} for m in MODELS},
        "images": images,
        "cases": cases(per_image, images, words),
        "figures": figures(per_image, claims),
        "inputs": {rel: sha256(os.path.join(PKG, rel)) for rel in ("claims.json", "results/runs/extension-eval1/summary.json", "results/data-imagenet-v2.json", "results/extension-validation.json")},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "cases")


if __name__ == "__main__":
    main()
