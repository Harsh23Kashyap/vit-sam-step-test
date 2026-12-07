"""Amendment 1 (AMENDMENT-1.md): run the sealed prepare_data.py with the ImageNet-V2 archive read as a plain tar.

Usage: python scripts/prepare_data_amendment1.py imagenet-v2
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prepare_data  # noqa: E402

if __name__ == "__main__":
    if sys.argv[1:] != ["imagenet-v2"]:
        raise SystemExit("usage: prepare_data_amendment1.py imagenet-v2")
    prepare_data.ARCHIVES["imagenet-v2"]["mode"] = "r|"
    prepare_data.main("imagenet-v2")
