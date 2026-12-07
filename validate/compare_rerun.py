"""Compare a clean rerun of the extension with the first run by the PROTOCOL.md rerun rule.

Rule: same alphas, the same per-image correctness, D within 0.1 points. The intervals follow from those
inputs and a fixed seed, so they are compared exactly as well. Imports nothing from src/ or scripts/.

    python3 validate/compare_rerun.py extension-rerun1

Writes results/rerun.json with exclusive create; a record is never overwritten.
"""
import gzip
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST = "results/runs/extension-eval1"
D_TOL = 0.001
EXCLUDED = ["seconds", "progress.jsonl t", "receipt seconds and timestamps"]


def flatten(obj, prefix=""):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            out.update(flatten(v, f"{prefix}{k}."))
        return out
    return {prefix[:-1]: obj}


def main(argv):
    name = argv[0]
    rerun_dir = f"results/runs/{name}"
    first = json.load(open(os.path.join(PKG, FIRST, "summary.json")))
    second = json.load(open(os.path.join(PKG, rerun_dir, "summary.json")))
    with gzip.open(os.path.join(PKG, rerun_dir, "receipt.json.gz"), "rt") as f:
        receipt = json.load(f)
    a, b = flatten(first), flatten(second)
    differences, compared = [], []
    for key in sorted(set(a) | set(b)):
        if key == "seconds":
            continue
        compared.append(key)
        if key not in a or key not in b:
            differences.append({"field": key, "first": a.get(key), "rerun": b.get(key)})
        elif key == "primary.estimate":
            if abs(a[key] - b[key]) > D_TOL:
                differences.append({"field": key, "first": a[key], "rerun": b[key]})
        elif a[key] != b[key]:
            differences.append({"field": key, "first": a[key] if not isinstance(a[key], list) else f"list of {len(a[key])}",
                                "rerun": b[key] if not isinstance(b[key], list) else f"list of {len(b[key])}",
                                "positions_differing": sum(x != y for x, y in zip(a[key], b[key])) if isinstance(a[key], list) else None})
    if receipt.get("returncode") != 0:
        differences.append({"field": "receipt.returncode", "first": 0, "rerun": receipt.get("returncode")})
    record = {
        "label": "clean rerun",
        "environment": "the locked environment/.venv (uv.lock, no rebuild); PYTHONDONTWRITEBYTECODE=1, python -B, "
                       "PYTHONPYCACHEPREFIX set to an empty path so no existing bytecode is read, HF_HUB_OFFLINE=1",
        "commands": [
            'PKG=$(pwd); (cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 '
            'PYTHONPYCACHEPREFIX="$PKG/results/runs/.no-pycache-rerun1" HF_HUB_OFFLINE=1 '
            f'"$PKG/environment/.venv/bin/python" -B "$PKG/scripts/run.py" extension {name.removeprefix("extension-")})',
            f"python3 validate/compare_rerun.py {name}",
        ],
        "first_run": FIRST,
        "rerun": rerun_dir,
        "compared": compared,
        "excluded_fields": EXCLUDED,
        "tolerances": {"primary.estimate": D_TOL, "every other compared field": "exact"},
        "matched": not differences,
        "differences": differences,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "compared": len(compared), "differences": len(differences)}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
