"""Apply the Tolerance rules of BASELINE_FIDELITY.md to a baseline summary.

Usage: python scripts/baseline_verdict.py results/runs/baseline-dev1/summary.json results/baseline-verdict.json
"""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")))
from prt import integrity  # noqa: E402

Z = 1.959964
ALLOWANCE = 0.015
REPORTED = {("sam_b16", "imagenet-v2"): 0.675, ("sam_b32", "imagenet-v2"): 0.600,
            ("sam_b16", "imagenet-r"): 0.264, ("sam_b32", "imagenet-r"): 0.240}


def wilson(k, n):
    p = k / n
    centre = (p + Z * Z / (2 * n)) / (1 + Z * Z / n)
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / (1 + Z * Z / n)
    return centre - half, centre + half


def check(correct, reported):
    k, n = sum(correct), len(correct)
    lo, hi = wilson(k, n)
    return {"n": n, "correct": k, "top1": k / n, "wilson_95": [lo, hi],
            "widened": [lo - ALLOWANCE, hi + ALLOWANCE], "reported": reported,
            "pass": lo - ALLOWANCE <= reported <= hi + ALLOWANCE}


def paired_interval(a, b):
    """Mean of per-image differences with a normal 95% interval (the paired interval the tolerance names)."""
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    mean = sum(d) / n
    var = sum((x - mean) ** 2 for x in d) / (n - 1)
    se = math.sqrt(var / n)
    return {"n": n, "difference": mean, "ci_95": [mean - Z * se, mean + Z * se],
            "discordant": sum(1 for x in d if x != 0)}


def main(summary_path, out_path):
    with open(summary_path) as f:
        models = json.load(f)["models"]
    values = {}
    for (key, bench), reported in REPORTED.items():
        row = models[key][bench]
        if bench == "imagenet-v2":
            values[f"{key} {bench}"] = check(row["correct_1000"], reported)
        else:
            values[f"{key} {bench} 1000-way"] = check(row["correct_1000"], reported)
            values[f"{key} {bench} 200-class"] = check(row["correct_masked"], reported)
    r_both = {s: values[f"sam_b16 imagenet-r {s}"]["pass"] and values[f"sam_b32 imagenet-r {s}"]["pass"]
              for s in ("1000-way", "200-class")}
    passing = [s for s, ok in r_both.items() if ok]
    adopted = passing if len(passing) == 1 else ["1000-way", "200-class"]
    v2_order = paired_interval(models["sam_b16"]["imagenet-v2"]["correct_1000"], models["sam_b32"]["imagenet-v2"]["correct_1000"])
    v2_order["pass"] = v2_order["ci_95"][0] > 0
    r_order = {s: paired_interval(models["sam_b16"]["imagenet-r"][c], models["sam_b32"]["imagenet-r"][c])
               for s, c in (("1000-way", "correct_1000"), ("200-class", "correct_masked"))}
    v2_pass = values["sam_b16 imagenet-v2"]["pass"] and values["sam_b32 imagenet-v2"]["pass"]
    record = {
        "summary": os.path.relpath(summary_path, PKG), "summary_sha256": integrity.sha256_file(summary_path),
        "values": values, "imagenet_r_both_pass": r_both, "imagenet_r_scoring_adopted": adopted,
        "v2_ordering": v2_order, "imagenet_r_ordering_reported_not_tested": r_order,
        "baseline_pass": bool(v2_pass and passing and v2_order["pass"]),
    }
    with integrity.open_new(out_path) as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"baseline_pass": record["baseline_pass"], "r_both": r_both,
                      "values": {k: [round(v["top1"], 4), v["pass"]] for k, v in values.items()},
                      "v2_ordering": [round(v2_order["difference"], 4), [round(x, 4) for x in v2_order["ci_95"]]]}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
