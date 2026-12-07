"""Check an exported case record against the built data.json: provenance, claim ids and every outcome bit.
Usage, from the package root: python3 website/tools/check_export.py <export.json>"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "dist", "data.json")
MODELS = ("augreg", "sam")
CONDITIONS = ("clean", "gradient", "random")


def main(path):
    rec = json.load(open(path))
    data = json.load(open(DATA))
    problems = []
    if rec.get("schema") != 1 or rec.get("kind") != "case-record":
        problems.append("not a case record")
    if rec.get("package_version") != data["package_version"]:
        problems.append("package version differs")
    if rec.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the built data")
    known = {c["id"] for c in data["claims"]}
    if not rec.get("claim_ids") or not set(rec["claim_ids"]) <= known:
        problems.append("claim ids missing or unknown")
    if rec.get("condition") not in ("clean", "gradient", "random"):
        problems.append("unknown condition")
    files = {img["file"]: i for i, img in enumerate(data["images"])}
    for case in rec.get("cases", []):
        i = files.get(case.get("file"))
        if i is None:
            problems.append(f"file {case.get('file')} is not in the evaluation cohort")
            continue
        for m in MODELS:
            for cond in CONDITIONS:
                if case.get("outcomes", {}).get(m, {}).get(cond) != int(data["per_image"][m][cond][i]):
                    problems.append(f"{case['file']}: {m} {cond} differs from the per-image record")
    if not rec.get("cases"):
        problems.append("no case in the record")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(rec.get('cases', []))} case(s))")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
