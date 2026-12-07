"""Sealed runner. Usage: python scripts/run.py baseline|extension <run-name>

Each run gets a new directory under results/runs/ and refuses to start if the directory exists or if any
sealed file changed. The work happens in a child process whose full output lands in one gzip receipt.
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")))
from prt import integrity  # noqa: E402

import cohort  # noqa: E402
import evaluate as ev  # noqa: E402

GRAD_BATCH = slice(0, 32)
CALIBRATION = slice(100, 200)
RANDOM_SEED = 0
TIE_MARGIN = 0.05
DISCORDANT_FLOOR = 30


def guard(run_dir):
    problems = integrity.check_seal(PKG)
    if problems:
        raise SystemExit("seal check failed: " + "; ".join(problems))
    if os.path.exists(run_dir):
        raise SystemExit(f"{run_dir} exists; runs are never overwritten")


def load_slices(bench):
    with open(os.path.join(PKG, "results", f"data-{bench}.json")) as f:
        rec = json.load(f)
    root = rec["image_dir"]
    out = {}
    for name, items in rec["slices"].items():
        for item in items:
            if ev.sha256_file(os.path.join(root, item["path"])) != item["sha256"]:
                raise SystemExit(f"{bench}: image changed since preparation: {item['path']}")
        out[name] = [os.path.join(root, item["path"]) for item in items]
        out[name + "_rel"] = [item["path"] for item in items]
    out["classes"] = rec.get("classes", [])
    return out


def labels_for(rel_paths, bench):
    synsets = None
    if bench == "imagenet-r":
        from timm.data import ImageNetInfo
        synsets = ImageNetInfo().label_names()
    return [cohort.label_of(p, bench, synsets) for p in rel_paths], synsets


def emit(run_dir, record):
    record["t"] = round(time.time(), 3)
    integrity.append_progress(os.path.join(run_dir, "progress.jsonl"), record)


def accuracy(pred, labels):
    import numpy as np
    return float((np.asarray(pred) == np.asarray(labels)).mean())


def do_baseline(run_dir):
    import numpy as np
    models_dir = os.path.join(ev.cache_root(PKG), "models", "hf")
    summary = {"slice": "development", "models": {}}
    data = {b: load_slices(b) for b in ("imagenet-v2", "imagenet-r")}
    for key in ("sam_b16", "sam_b32"):
        model = ev.load_model(key, models_dir)
        tf, cfg = ev.transform_for(model)
        summary["models"][key] = {"data_config": {k: str(v) for k, v in cfg.items()}}
        for bench, d in data.items():
            labels, synsets = labels_for(d["development_rel"], bench)
            pred, logits = ev.predict(model, tf, d["development"])
            row = {"n": len(labels), "correct_1000": (pred == np.asarray(labels)).astype(int).tolist(),
                   "top1_1000": accuracy(pred, labels)}
            if bench == "imagenet-r":
                r_classes = [synsets.index(w) for w in d["classes"]]
                masked = ev.masked_argmax(logits, r_classes)
                row["masked_classes"] = len(r_classes)
                row["correct_masked"] = (masked == np.asarray(labels)).astype(int).tolist()
                row["top1_masked"] = accuracy(masked, labels)
            summary["models"][key][bench] = row
            emit(run_dir, {"model": key, "bench": bench, **{k: v for k, v in row.items() if not k.startswith("correct")}})
    return summary


def drops_at(model, tf, paths, labels, direction, alpha, clean_correct):
    import numpy as np
    with ev.perturbed(model, direction, alpha):
        pred, _ = ev.predict(model, tf, paths)
    pert = pred == np.asarray(labels)
    return float(clean_correct.mean() - pert.mean()), pert


def do_extension(run_dir):
    import numpy as np
    models_dir = os.path.join(ev.cache_root(PKG), "models", "hf")
    v2 = load_slices("imagenet-v2")
    r = load_slices("imagenet-r")
    v2_dev_labels, _ = labels_for(v2["development_rel"], "imagenet-v2")
    v2_eval_labels, _ = labels_for(v2["evaluation_rel"], "imagenet-v2")
    r_eval_labels, synsets = labels_for(r["evaluation_rel"], "imagenet-r")
    keys = ("augreg_b16", "sam_b16")
    models, tfs, dirs = {}, {}, {}
    for key in keys:
        models[key] = ev.load_model(key, models_dir)
        tfs[key], _ = ev.transform_for(models[key])
        dirs[key] = {
            "gradient": ev.gradient_direction(models[key], tfs[key], v2["development"][GRAD_BATCH], v2_dev_labels[GRAD_BATCH]),
            "random": ev.random_direction(models[key], RANDOM_SEED),
        }
    cal_paths, cal_labels = v2["development"][CALIBRATION], v2_dev_labels[CALIBRATION]
    cal_clean = {k: ev.predict(models[k], tfs[k], cal_paths)[0] == np.asarray(cal_labels) for k in keys}
    alphas = {}
    for kind, grid in ev.ALPHA_GRID.items():
        drops = {}
        for alpha in grid:
            drops[alpha] = [drops_at(models[k], tfs[k], cal_paths, cal_labels, dirs[k][kind], alpha, cal_clean[k])[0] for k in keys]
            emit(run_dir, {"calibration": kind, "alpha": alpha, "drops": dict(zip(keys, drops[alpha]))})
            if float(np.mean(drops[alpha])) >= ev.TARGET_MEAN_DROP:
                break
        alphas[kind] = ev.choose_alpha(drops)
    out = {"alphas": {k: {"alpha": a, "note": n} for k, (a, n) in alphas.items()}, "models": {}}
    eval_paths, eval_labels = v2["evaluation"], np.asarray(v2_eval_labels)
    correct = {}
    for k in keys:
        clean = ev.predict(models[k], tfs[k], eval_paths)[0] == eval_labels
        correct[k] = {"clean": clean}
        for kind in ("gradient", "random"):
            _, pert = drops_at(models[k], tfs[k], eval_paths, eval_labels, dirs[k][kind], alphas[kind][0], clean)
            correct[k][kind] = pert
        r_pred, r_logits = ev.predict(models[k], tfs[k], r["evaluation"])
        r_masked = ev.masked_argmax(r_logits, [synsets.index(w) for w in r["classes"]])
        out["models"][k] = {
            "v2_clean": float(clean.mean()),
            "v2_gradient": float(correct[k]["gradient"].mean()),
            "v2_random": float(correct[k]["random"].mean()),
            "r_top1_1000": accuracy(r_pred, r_eval_labels),
            "r_top1_masked": accuracy(r_masked, r_eval_labels),
            "r_correct_1000": (r_pred == np.asarray(r_eval_labels)).astype(int).tolist(),
        }
        emit(run_dir, {"model": k, **{a: b for a, b in out["models"][k].items() if not a.startswith("r_correct")}})
    a, s = correct["augreg_b16"], correct["sam_b16"]
    d_grad = ev.paired_drop_gap(a["clean"], a["gradient"], s["clean"], s["gradient"])
    d_rand = ev.paired_drop_gap(a["clean"], a["random"], s["clean"], s["random"])
    clusters = np.asarray(v2_eval_labels)
    out["primary"] = dict(zip(("estimate", "ci_low", "ci_high"), ev.cluster_bootstrap_ci(d_grad, clusters)))
    out["primary"]["discordant"] = int((d_grad != 0).sum())
    out["random_gap"] = dict(zip(("estimate", "ci_low", "ci_high"), ev.cluster_bootstrap_ci(d_rand, clusters)))
    out["mechanism"] = dict(zip(("estimate", "ci_low", "ci_high"), ev.cluster_bootstrap_ci(d_grad - d_rand, clusters)))
    out["primary"]["verdict"] = decide(out["primary"])
    out["mechanism"]["split_shown"] = out["mechanism"]["ci_low"] > 0
    out["per_image"] = {k: {c: v.astype(int).tolist() for c, v in correct[k].items()} for k in keys}
    return out


def decide(p):
    if p["discordant"] < DISCORDANT_FLOOR:
        return "inconclusive: below the discordant-image floor"
    if p["ci_low"] > 0:
        return "supported: SAM loses less accuracy along the gradient direction"
    if p["ci_high"] < 0:
        return "contradicted: the control loses less accuracy along the gradient direction"
    if -TIE_MARGIN <= p["ci_low"] and p["ci_high"] <= TIE_MARGIN:
        return "tie: the 95% interval sits inside the 5-point margin"
    return "inconclusive: the interval crosses zero and the tie margin"


def child(kind, run_dir):
    started = time.time()
    result = do_baseline(run_dir) if kind == "baseline" else do_extension(run_dir)
    result["seconds"] = round(time.time() - started, 1)
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(result, f, indent=1)


def main(argv):
    if argv[0] == "_child":
        return child(argv[1], argv[2])
    kind, name = argv[0], argv[1]
    if kind not in ("baseline", "extension"):
        raise SystemExit("usage: run.py baseline|extension <run-name>")
    run_dir = os.path.join(PKG, "results", "runs", f"{kind}-{name}")
    guard(run_dir)
    os.makedirs(run_dir)
    env = {k: v for k, v in os.environ.items() if not any(s in k for s in ("TOKEN", "SECRET", "KEY", "AWS", "PASSWORD"))}
    receipt = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "_child", kind, run_dir],
                                         os.path.join(run_dir, "receipt.json.gz"), cwd=PKG, timeout=3600, env=env)
    print(json.dumps({"run_dir": run_dir, "returncode": receipt["returncode"], "seconds": receipt["seconds"]}))
    return receipt["returncode"] or 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
