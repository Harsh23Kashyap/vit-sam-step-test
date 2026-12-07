"""Recompute the baseline verdict and the power check from the development-slice baseline only.

Usage: python3 scripts/power_check_dev.py results/runs/baseline-dev1/summary.json results/baseline-verdict.json results/power-check-dev.txt
Reads no evaluation-cohort output.
"""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")))
from prt import integrity  # noqa: E402

Z = 1.959964
REPORTED_GAP = {"imagenet-v2": 0.075, "imagenet-r": 0.024}
PRECISION_FLOOR = 0.035
N_EVAL = 1000


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def wilson(k, n):
    p = k / n
    centre = (p + Z * Z / (2 * n)) / (1 + Z * Z / n)
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / (1 + Z * Z / n)
    return round(centre - half, 4), round(centre + half, 4)


def main(summary_path, verdict_path, out_path):
    with open(summary_path) as f:
        models = json.load(f)["models"]
    with open(verdict_path) as f:
        verdict = json.load(f)
    lines = [f"source: {os.path.relpath(summary_path, PKG)} sha256 {integrity.sha256_file(summary_path)}"]

    mismatches = 0
    for key in ("sam_b16", "sam_b32"):
        for bench, field, label in (("imagenet-v2", "correct_1000", "imagenet-v2"),
                                    ("imagenet-r", "correct_1000", "imagenet-r 1000-way"),
                                    ("imagenet-r", "correct_masked", "imagenet-r 200-class")):
            c = models[key][bench][field]
            k, n = sum(c), len(c)
            rec = verdict["values"][f"{key} {label}"]
            same = rec["correct"] == k and rec["n"] == n and [round(x, 4) for x in rec["wilson_95"]] == list(wilson(k, n))
            mismatches += not same
            lines.append(f"{key} {label}: {k}/{n}, Wilson {wilson(k, n)}, matches verdict file: {same}")

    for bench, field in (("imagenet-v2", "correct_1000"), ("imagenet-r", "correct_1000")):
        a, b = models["sam_b16"][bench][field], models["sam_b32"][bench][field]
        n = len(a)
        d = [x - y for x, y in zip(a, b)]
        q = sum(1 for x in d if x) / n
        m = sum(d) / n
        se = math.sqrt((q - m * m) / n)
        power = phi(REPORTED_GAP[bench] / se - Z)
        lines.append(f"{bench} ordering, dev n={n}: discordant {q:.3f}, difference {100 * m:.1f} pts, "
                     f"SE {100 * se:.2f} pts, power for the reported {100 * REPORTED_GAP[bench]:.1f}-pt gap {power:.2f}")

    var_floor = N_EVAL * (PRECISION_FLOOR / Z) ** 2
    lines.append(f"primary endpoint: Var(d) not measurable from this baseline (no perturbed pass); "
                 f"the {100 * PRECISION_FLOOR:.1f}-pt half-width floor holds at n={N_EVAL} if Var(d) <= {var_floor:.3f}")
    # With no wrong-to-right flips, x_A and x_S are 0/1 drop indicators; disjoint drops give the largest Var(d).
    for pa, ps in ((0.10, 0.10), (0.15, 0.05), (0.16, 0.16), (0.20, 0.20)):
        ind = pa * (1 - pa) + ps * (1 - ps)
        worst = pa + ps - (pa - ps) ** 2
        lines.append(f"  bound, if perturbation only removes correct answers, drops {pa:.2f} and {ps:.2f}: "
                     f"Var(d) {ind:.3f} if independent, at most {worst:.3f}")
    lines.append(f"verdict recomputation mismatches: {mismatches}")
    with integrity.open_new(out_path) as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:4])
