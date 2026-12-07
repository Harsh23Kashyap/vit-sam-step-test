"""Separate validator for the sealed extension run and the baseline verdict.

Reads only raw outputs and records (results/), the image files they name and PROTOCOL.md rules.
It imports nothing from src/ or scripts/. Run from the package root with the locked environment:

    environment/.venv/bin/python -B validate/validate_extension.py [results/<name>-validation.json | -]

The record is created exclusively and never overwritten; "-" prints the result without writing it.
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALT = "vit-sam-flatness-v1"
N_BOOT = 10000
TARGET_MEAN_DROP = 0.10
DISCORDANT_FLOOR = 30
TIE_MARGIN = 0.05
INDEPENDENT_SEED = 20261202
INDEPENDENT_TOL = 0.005
EXACT = 1e-12

RUN = "results/runs/extension-eval1"
INPUTS = [
    f"{RUN}/summary.json", f"{RUN}/progress.jsonl", f"{RUN}/receipt.json.gz",
    "results/extension-run.json", "results/data-imagenet-v2.json", "results/data-imagenet-r.json",
    "results/freeze.json", "results/runs/baseline-dev1/summary.json", "results/baseline-verdict.json",
]


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_path(path):
    with open(path, "rb") as f:
        return sha256_bytes(f.read())


def rank_key(path):
    return hashlib.sha256(f"{SALT}:{path}".encode()).hexdigest()


def load_bundle():
    raw = {p: open(os.path.join(PKG, p), "rb").read() for p in INPUTS}
    return {
        "digests": {p: sha256_bytes(b) for p, b in raw.items()},
        "summary": json.loads(raw[f"{RUN}/summary.json"]),
        "progress": [json.loads(line) for line in raw[f"{RUN}/progress.jsonl"].decode().splitlines() if line.strip()],
        "run": json.loads(raw["results/extension-run.json"]),
        "v2": json.loads(raw["results/data-imagenet-v2.json"]),
        "r": json.loads(raw["results/data-imagenet-r.json"]),
        "freeze": json.loads(raw["results/freeze.json"]),
        "base": json.loads(raw["results/runs/baseline-dev1/summary.json"]),
        "verdict": json.loads(raw["results/baseline-verdict.json"]),
    }


FILE_DIGESTS = {}


def image_digest(path):
    if path not in FILE_DIGESTS:
        FILE_DIGESTS[path] = sha256_path(path) if os.path.isfile(path) else None
    return FILE_DIGESTS[path]


def pooled_bootstrap_exact(values, clusters):
    """PROTOCOL.md bootstrap (classes resampled, 10,000 draws, seed 0), replayed with numpy default_rng(0)
    drawing one integer matrix of shape (10,000, classes); that draw layout was read from the sealed
    runner's source text for an exact replay, not imported."""
    rng = np.random.default_rng(0)
    keys = np.unique(clusters)
    sums = np.array([values[clusters == k].sum() for k in keys])
    counts = np.array([(clusters == k).sum() for k in keys])
    picks = rng.integers(0, len(keys), size=(N_BOOT, len(keys)))
    stats = sums[picks].sum(1) / counts[picks].sum(1)
    return float(np.quantile(stats, 0.025)), float(np.quantile(stats, 0.975))


def pooled_bootstrap_independent(values, clusters):
    """Own draw scheme and seed: per resample, classes chosen with replacement, statistic is the mean over
    every image in the chosen classes."""
    rng = np.random.default_rng(INDEPENDENT_SEED)
    keys = np.unique(clusters)
    members = [np.flatnonzero(clusters == k) for k in keys]
    sums = np.array([values[m].sum() for m in members])
    counts = np.array([len(m) for m in members])
    stats = np.empty(N_BOOT)
    for i in range(N_BOOT):
        pick = rng.choice(len(keys), size=len(keys), replace=True)
        stats[i] = sums[pick].sum() / counts[pick].sum()
    return float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))


def decide(discordant, lo, hi):
    if discordant < DISCORDANT_FLOOR:
        return "inconclusive"
    if lo > 0:
        return "supported"
    if hi < 0:
        return "contradicted"
    if -TIE_MARGIN <= lo and hi <= TIE_MARGIN:
        return "tie"
    return "inconclusive"


def wilson(k, n, z):
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return centre - half, centre + half


def close(a, b, tol=EXACT):
    return a is not None and b is not None and abs(float(a) - float(b)) <= tol


def pts(x):
    return round(100 * x, 1)


def validate(b, with_bootstrap=True):
    checks = []

    def check(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    s, run, v2, r = b["summary"], b["run"], b["v2"], b["r"]
    recomputed = {}

    # Hashes: run outputs against the run record, sealed files against the seal.
    want = run.get("output_sha256", {})
    bad = [p for p, h in want.items() if b["digests"].get(p) != h]
    check("hash: run outputs match results/extension-run.json", want and not bad,
          f"{len(want) - len(bad)} of {len(want)} output digests match" + (f"; mismatched {bad}" if bad else ""))
    sealed = b["freeze"]["files"]
    changed = [p for p, h in sealed.items() if sha256_path(os.path.join(PKG, p)) != h]
    check("hash: sealed files unchanged", not changed, f"{len(sealed) - len(changed)} of {len(sealed)} sealed files match results/freeze.json")
    want_base = b["verdict"].get("summary_sha256")
    check("hash: baseline summary matches results/baseline-verdict.json",
          b["digests"]["results/runs/baseline-dev1/summary.json"] == want_base, "baseline summary sha256 against the verdict record")

    # Splits: sizes, disjointness, the salted-sha256 rank rule, and the image bytes on disk.
    for bench, rec, sizes in (("imagenet-v2", v2, (1000, 500)), ("imagenet-r", r, (1000, 1000))):
        ev, dv = rec["slices"]["evaluation"], rec["slices"]["development"]
        ep, dp = [i["path"] for i in ev], [i["path"] for i in dv]
        check(f"split {bench}: sizes", (len(ep), len(dp)) == sizes, f"evaluation {len(ep)}, development {len(dp)}, protocol {sizes[0]} and {sizes[1]}")
        check(f"split {bench}: no duplicates, slices disjoint",
              len(set(ep)) == len(ep) and len(set(dp)) == len(dp) and not set(ep) & set(dp),
              f"{len(set(ep) & set(dp))} paths in both slices")
        ek, dk = [rank_key(p) for p in ep], [rank_key(p) for p in dp]
        ordered = ek == sorted(ek) and dk == sorted(dk)
        cut = bool(ek) and bool(dk) and max(ek) < min(dk)
        check(f"split {bench}: rank rule", ordered and cut,
              f"slices in ascending sha256('{SALT}:<path>') order: {ordered}; every evaluation rank below every development rank: {cut}")
        root = rec["image_dir"]
        bad_files = [i["path"] for i in ev + dv if image_digest(os.path.join(root, i["path"])) != i["sha256"]]
        check(f"split {bench}: image files", not bad_files,
              f"{len(ev) + len(dv) - len(bad_files)} of {len(ev) + len(dv)} images present with the recorded sha256")

    v2_paths = [i["path"] for i in v2["slices"]["evaluation"]]
    try:
        labels = np.array([int(p.split("/")[-2]) for p in v2_paths])
        label_ok = bool(((labels >= 0) & (labels < 1000)).all())
    except ValueError:
        labels, label_ok = np.zeros(len(v2_paths), int), False
    n_classes = int(len(np.unique(labels)))
    recomputed["v2_evaluation_classes"] = n_classes
    check("labels imagenet-v2: class folder is an index 0 to 999", label_ok, "ImageNet-V2 format-val folders name the class index")
    check("labels imagenet-v2: class clusters", n_classes == run["primary"]["n_class_clusters"],
          f"{n_classes} classes among the evaluation images, record says {run['primary']['n_class_clusters']}")
    wnids = set(r.get("classes", []))
    r_eval = [i["path"].split("/")[-2] for i in r["slices"]["evaluation"]]
    outside = sum(w not in wnids for w in r_eval)
    check("labels imagenet-r: 200 classes, every image inside them", len(wnids) == 200 and outside == 0,
          f"{len(wnids)} classes listed, {outside} of {len(r_eval)} evaluation images outside them")

    # Per-image arrays and the accuracy identities.
    pi = s["per_image"]
    arrays = {(m, c): np.asarray(pi[m][c]) for m in ("augreg_b16", "sam_b16") for c in ("clean", "gradient", "random")}
    arrays.update({(m, "r"): np.asarray(s["models"][m]["r_correct_1000"]) for m in ("augreg_b16", "sam_b16")})
    shape_ok = all(a.shape == (1000,) and set(np.unique(a)) <= {0, 1} for a in arrays.values())
    check("identity: per-image arrays are 1,000 binary values", shape_ok, f"{len(arrays)} arrays")
    if not shape_ok:
        return checks, recomputed
    mismatch = []
    for m in ("augreg_b16", "sam_b16"):
        for field, key in (("v2_clean", "clean"), ("v2_gradient", "gradient"), ("v2_random", "random"), ("r_top1_1000", "r")):
            if not close(arrays[(m, key)].mean(), s["models"][m][field]):
                mismatch.append(f"{m}.{field}")
    check("identity: model accuracies equal the means of their per-image arrays", not mismatch,
          f"{8 - len(mismatch)} of 8 match" + (f"; mismatched {mismatch}" if mismatch else ""))

    a, sm = {k: arrays[("augreg_b16", k)] for k in ("clean", "gradient", "random")}, {k: arrays[("sam_b16", k)] for k in ("clean", "gradient", "random")}
    d_grad = (a["clean"] - a["gradient"]) - (sm["clean"] - sm["gradient"])
    d_rand = (a["clean"] - a["random"]) - (sm["clean"] - sm["random"])
    d_mech = d_grad - d_rand
    D, discordant = float(d_grad.mean()), int((d_grad != 0).sum())
    recomputed.update({"primary_endpoint": D, "primary_endpoint_points": pts(D), "discordant_images": discordant,
                       "random_gap": float(d_rand.mean()), "mechanism": float(d_mech.mean()),
                       "variance_of_d_population": float(d_grad.var()), "variance_of_d_sample": float(d_grad.var(ddof=1))})
    check("primary: D recomputed from per-image arrays", close(D, s["primary"]["estimate"]) and pts(D) == run["primary"]["estimate_points"],
          f"D = {D:.4f} ({pts(D)} points); summary {s['primary']['estimate']}, record {run['primary']['estimate_points']} points")
    check("primary: discordant images", discordant == s["primary"]["discordant"] == run["primary"]["discordant_images"] and discordant >= DISCORDANT_FLOOR,
          f"{discordant} of 1,000 with d != 0; summary {s['primary']['discordant']}, record {run['primary']['discordant_images']}, floor {DISCORDANT_FLOOR}")
    check("secondary: random gap and mechanism estimates",
          close(d_rand.mean(), s["random_gap"]["estimate"]) and close(d_mech.mean(), s["mechanism"]["estimate"])
          and pts(d_rand.mean()) == run["random_gap_points"]["estimate"] and pts(d_mech.mean()) == run["mechanism_points"]["estimate"],
          f"random gap {pts(d_rand.mean())} points, mechanism {pts(d_mech.mean())} points")
    var_ok = round(float(d_grad.var()), 2) == run["primary"]["per_image_variance_of_d"] or round(float(d_grad.var(ddof=1)), 2) == run["primary"]["per_image_variance_of_d"]
    check("primary: per-image variance of d", var_ok, f"population {d_grad.var():.4f}, sample {d_grad.var(ddof=1):.4f}; record {run['primary']['per_image_variance_of_d']}")

    drops = run["drops_points"]
    drop_ok = all(pts(a["clean"].mean() - a[k].mean()) == drops[k]["augreg_b16"] and pts(sm["clean"].mean() - sm[k].mean()) == drops[k]["sam_b16"]
                  for k in ("gradient", "random"))
    check("secondary: accuracy drops in the run record", drop_ok,
          "; ".join(f"{k}: AugReg {pts(a['clean'].mean() - a[k].mean())}, SAM {pts(sm['clean'].mean() - sm[k].mean())}" for k in ("gradient", "random")))
    top = run["secondary_top1_percent"]
    top_ok = all(top[m]["v2_clean"] == pts(s["models"][m]["v2_clean"]) and top[m]["imagenet_r_1000_way"] == pts(s["models"][m]["r_top1_1000"])
                 and top[m]["imagenet_r_200_class"] == pts(s["models"][m]["r_top1_masked"]) for m in ("augreg_b16", "sam_b16"))
    check("secondary: top-1 values in the run record", top_ok,
          "ImageNet-R 200-class top-1 is checked against the summary only; the run saved no per-image 200-class scores")

    aligned = len(labels) == len(d_grad)
    check("identity: per-image arrays align with the evaluation slice", aligned, f"{len(d_grad)} per-image values, {len(labels)} evaluation images")
    if with_bootstrap and aligned:
        for name, vals, key, rkey in (("primary", d_grad, "primary", "primary"), ("random gap", d_rand, "random_gap", "random_gap_points"),
                                      ("mechanism", d_mech, "mechanism", "mechanism_points")):
            lo, hi = pooled_bootstrap_exact(vals.astype(float), labels)
            ok = close(lo, s[key]["ci_low"]) and close(hi, s[key]["ci_high"])
            rec_ci = run[rkey]["ci95_class_bootstrap_points"] if key == "primary" else run[rkey]["ci95"]
            ok = ok and [pts(lo), pts(hi)] == rec_ci
            check(f"bootstrap exact replay: {name}", ok, f"seed 0: {pts(lo)} to {pts(hi)} points; summary {pts(s[key]['ci_low'])} to {pts(s[key]['ci_high'])}; record {rec_ci}")
            ilo, ihi = pooled_bootstrap_independent(vals.astype(float), labels)
            recomputed[f"{key}_ci95_independent"] = [ilo, ihi]
            check(f"bootstrap independent: {name}", close(ilo, s[key]["ci_low"], INDEPENDENT_TOL) and close(ihi, s[key]["ci_high"], INDEPENDENT_TOL),
                  f"own draws, seed {INDEPENDENT_SEED}: {pts(ilo)} to {pts(ihi)} points, tolerance {100 * INDEPENDENT_TOL} points per end")
            if key == "primary":
                recomputed["primary_ci95_exact_replay"] = [lo, hi]
                half = (s[key]["ci_high"] - s[key]["ci_low"]) / 2
                check("primary: half-width and precision floor", round(100 * half, 1) == run["primary"]["half_width_points"]
                      and (round(100 * half, 1) <= run["primary"]["planned_precision_floor_points"]) == run["primary"]["precision_floor_met"],
                      f"half-width {100 * half:.2f} points against the 3.5-point floor; record says met = {run['primary']['precision_floor_met']}")
                verdict_cat = s["primary"]["verdict"].split(":")[0]
                mine = decide(discordant, ilo, ihi)
                check("decision rule", verdict_cat == decide(s["primary"]["discordant"], s[key]["ci_low"], s[key]["ci_high"]) == mine
                      and run["primary"]["target_met"] == (s[key]["ci_low"] > 0),
                      f"summary verdict '{verdict_cat}'; rule on the independent interval gives '{mine}'")
            if key == "mechanism":
                check("mechanism split rule", s[key]["split_shown"] == (s[key]["ci_low"] > 0) == run["mechanism_points"]["split_shown"],
                      f"split shown only if the interval is above 0: lower end {pts(s[key]['ci_low'])} points")

    # Alpha rule from the calibration progress lines (100 calibration images, mean over the two models).
    cal = {"gradient": [], "random": []}
    for line in b["progress"]:
        if "calibration" in line:
            cal[line["calibration"]].append((line["alpha"], line["drops"]["augreg_b16"], line["drops"]["sam_b16"]))
    alpha_ok, notes = True, []
    for kind, rows in cal.items():
        tried = [x[0] for x in rows]
        first = next((x for x in rows if (x[1] + x[2]) / 2 >= TARGET_MEAN_DROP - EXACT), None)
        chosen = s["alphas"][kind]["alpha"]
        ok = bool(rows) and tried == sorted(tried) and first is not None and first[0] == chosen and rows[-1][0] == chosen
        cal_rec = run["calibration_drops_at_chosen_alpha_points"][kind]
        prev = rows[-2] if len(rows) > 1 else None
        ok = ok and cal_rec["augreg_b16"] == pts(first[1]) and cal_rec["sam_b16"] == pts(first[2]) and cal_rec["mean"] == pts((first[1] + first[2]) / 2)
        prev_key = [k for k in cal_rec if k.startswith("mean_at_previous_grid_step_")]
        ok = ok and prev is not None and prev_key and prev_key[0].endswith(str(prev[0])) and cal_rec[prev_key[0]] == pts((prev[1] + prev[2]) / 2)
        ok = ok and run["alphas"][kind]["alpha"] == chosen
        alpha_ok = alpha_ok and ok
        notes.append(f"{kind}: {len(rows)} alphas tried, chosen {chosen}, mean drop {pts((first[1] + first[2]) / 2) if first else None} points")
    check("alpha rule: smallest alpha with a mean calibration drop of 10 points", alpha_ok, "; ".join(notes))
    model_lines = {line["model"]: line for line in b["progress"] if "model" in line}
    prog_ok = all(close(model_lines[m][f], s["models"][m][f]) for m in ("augreg_b16", "sam_b16")
                  for f in ("v2_clean", "v2_gradient", "v2_random", "r_top1_1000", "r_top1_masked")) if len(model_lines) == 2 else False
    check("identity: progress lines agree with the summary", prog_ok, f"{len(model_lines)} model lines")

    # Baseline verdict against the baseline summary (BASELINE_FIDELITY.md: Wilson 95% widened 1.5 points).
    base, verdict = b["base"]["models"], b["verdict"]["values"]
    rows_ok, wil_note = [], set()
    for key, row in verdict.items():
        parts = key.split(" ")
        field = "correct_masked" if parts[-1] == "200-class" else "correct_1000"
        arr = np.asarray(base[parts[0]][parts[1]][field])
        k, n = int(arr.sum()), len(arr)
        hit = None
        for z, zname in ((1.959963984540054, "z 1.95996"), (1.96, "z 1.96")):
            w = wilson(k, n, z)
            if close(w[0], row["wilson_95"][0], 1e-9) and close(w[1], row["wilson_95"][1], 1e-9):
                hit = (w, zname)
                break
        ok = hit is not None and k == row["correct"] and n == row["n"] and close(k / n, row["top1"])
        if hit:
            wil_note.add(hit[1])
            lo, hi = hit[0][0] - 0.015, hit[0][1] + 0.015
            ok = ok and close(lo, row["widened"][0], 1e-9) and close(hi, row["widened"][1], 1e-9) and (lo <= row["reported"] <= hi) == row["pass"]
        rows_ok.append(ok)
    check("baseline: counts, Wilson intervals and pass flags", rows_ok and all(rows_ok),
          f"{sum(rows_ok)} of {len(rows_ok)} rows match ({', '.join(sorted(wil_note))})")
    b16, b32 = (np.asarray(base[m]["imagenet-v2"]["correct_1000"]) for m in ("sam_b16", "sam_b32"))
    order = b["verdict"]["v2_ordering"]
    diff = b16 - b32
    ord_ok = close(diff.mean(), order["difference"]) and int((diff != 0).sum()) == order["discordant"] and order["pass"] == (order["ci_95"][0] > 0)
    check("baseline: V2 ordering B/16 over B/32", ord_ok,
          f"difference {pts(diff.mean())} points, {int((diff != 0).sum())} discordant of {len(diff)}; record {order['difference']}, {order['discordant']}")
    recomputed["baseline_v2_ordering_points"] = pts(diff.mean())
    return checks, recomputed


def corrupted_bundles(b):
    """Planted corruptions. Each returns a changed copy and the file whose bytes would change."""
    out = []

    def mutate(name, target, fn):
        c = copy.deepcopy(b)
        fn(c)
        if target in c["digests"]:
            body = {"summary": c["summary"], "run": c["run"], "v2": c["v2"], "r": c["r"]}
            c["digests"][target] = sha256_bytes(json.dumps(body).encode())
        out.append((name, c))

    def joint_reverse(c):
        for m in ("augreg_b16", "sam_b16"):
            for k in ("clean", "gradient", "random"):
                c["summary"]["per_image"][m][k] = c["summary"]["per_image"][m][k][::-1]

    def swap_eval_pair(c):
        ev = c["v2"]["slices"]["evaluation"]
        j = next(i for i in range(len(ev) - 1) if ev[i]["path"].split("/")[-2] != ev[i + 1]["path"].split("/")[-2])
        ev[j], ev[j + 1] = ev[j + 1], ev[j]

    def flip_one_score(c):
        arr = c["summary"]["per_image"]["sam_b16"]["gradient"]
        arr[0] = 1 - arr[0]

    def bump_reported_d(c):
        c["summary"]["primary"]["estimate"] += 0.01

    def swap_membership(c):
        sl = c["v2"]["slices"]
        sl["evaluation"][0], sl["development"][0] = sl["development"][0], sl["evaluation"][0]

    def drop_member(c):
        c["v2"]["slices"]["evaluation"].pop()

    def flip_v2_label(c):
        item = c["v2"]["slices"]["evaluation"][0]
        parts = item["path"].split("/")
        other = next(p["path"].split("/")[-2] for p in c["v2"]["slices"]["evaluation"] if p["path"].split("/")[-2] != parts[-2])
        parts[-2] = other
        item["path"] = "/".join(parts)

    def flip_r_label(c):
        item = c["r"]["slices"]["evaluation"][0]
        parts = item["path"].split("/")
        parts[-2] = next(w for w in c["r"]["classes"] if w != parts[-2])
        item["path"] = "/".join(parts)

    def change_alpha(c):
        c["summary"]["alphas"]["gradient"]["alpha"] = 0.01

    mutate("reorder: per-image V2 arrays reversed jointly", f"{RUN}/summary.json", joint_reverse)
    mutate("reorder: two adjacent evaluation images of different classes swapped in the data record", None, swap_eval_pair)
    mutate("score change: one SAM-B/16 per-image correctness flipped", f"{RUN}/summary.json", flip_one_score)
    mutate("score change: reported D raised by 1 point", f"{RUN}/summary.json", bump_reported_d)
    mutate("membership change: first evaluation and first development V2 images exchanged", None, swap_membership)
    mutate("membership change: last V2 evaluation image removed", None, drop_member)
    mutate("label flip: one V2 evaluation image moved to another class folder", None, flip_v2_label)
    mutate("label flip: one ImageNet-R evaluation image given another of the 200 classes", None, flip_r_label)
    mutate("alpha change: gradient alpha set to the previous grid step", f"{RUN}/summary.json", change_alpha)
    return out


def main(argv):
    out_rel = argv[0] if argv else "results/extension-validation.json"
    bundle = load_bundle()
    checks, recomputed = validate(bundle)
    corruption_tests = []
    for name, c in corrupted_bundles(bundle):
        res, _ = validate(c)
        failed = [x["name"] for x in res if not x["ok"]]
        content = [n for n in failed if not n.startswith("hash:")]
        corruption_tests.append({"name": name, "rejected": bool(failed), "rejected_without_hash_checks": bool(content), "failed_checks": failed})
    record = {
        "label": "separately implemented local validation",
        "validator": "validate/validate_extension.py",
        "inputs": {p: bundle["digests"][p] for p in INPUTS},
        "passed": all(x["ok"] for x in checks) and all(t["rejected"] for t in corruption_tests),
        "checks": checks,
        "corruption_tests": corruption_tests,
        "recomputed": recomputed,
        "limits": [
            "The archives are not kept, so the evaluation cohort is checked against the rank rule within the kept images only (1,500 V2 and 2,000 ImageNet-R files), not against all 10,000 and 30,000 archive members.",
            "No predictions or logits were saved, so correctness is taken as recorded; the ImageNet-R 200-class top-1 is checked against the summary only.",
            "The exact bootstrap replay uses the draw layout read from the sealed runner's source; the independent bootstrap does not.",
        ],
    }
    if out_rel != "-":
        with open(os.path.join(PKG, out_rel), "x") as f:
            json.dump(record, f, indent=1)
    else:
        print(json.dumps([x for x in checks if not x["ok"]] + [t for t in corruption_tests if not t["rejected"]], indent=1))
    print(json.dumps({"passed": record["passed"], "checks_failed": [x["name"] for x in checks if not x["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in corruption_tests), "corruptions": len(corruption_tests),
                      "rejected_without_hash": sum(t["rejected_without_hash_checks"] for t in corruption_tests), "D_points": recomputed.get("primary_endpoint_points")}))
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
