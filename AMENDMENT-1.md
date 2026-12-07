# Amendment 1: the ImageNet-V2 archive is an uncompressed tar

Written 2026-12-02 at about 05:50, before any image, label or model output was seen. Sealed files are unchanged.

## What failed

- The sealed `scripts/prepare_data.py imagenet-v2` stopped at 05:46:40 with `tarfile.ReadError: not a gzip file` (exit 1, log in `results/prepare-imagenet-v2.log`). It wrote no data record. It left one empty directory, `cache/datasets/imagenet-v2-subset-vit-sam-flatness-v1`.
- Cause: the pinned file `imagenetv2-matched-frequency.tar.gz` is a plain POSIX tar, despite its name and its `application/gzip` content type. Its first 300 bytes, read with an HTTP range request on 2026-12-02, are a pax header for the folder `imagenetv2-matched-frequency-format-val` with the `ustar` magic at byte 257 and no gzip magic. The sealed code opens the stream with mode `r|gz`.

## Change

- New file `scripts/prepare_data_amendment1.py`. It imports the sealed `scripts/prepare_data.py` unchanged, sets the ImageNet-V2 stream mode to `r|` (plain tar) and calls the sealed `main`.
- Unchanged: the URL, the expected archive sha256 (f0c37fdf...), the cohort rule and its salt, the slice sizes, the output record `results/data-imagenet-v2.json`, the ImageNet-R step and every runner step.
- The sealed code refuses an existing output directory, so the empty directory from the failed attempt is removed with `rmdir`, which fails on a non-empty directory. The failure log stays.
- Command, from the package root: `PKG=$(pwd); (cd ../../toolkit && python3 -m prt heavy -- "$PKG/environment/.venv/bin/python" "$PKG/scripts/prepare_data_amendment1.py" imagenet-v2)`.

## Effect on the protocol

- No change to the question, hypothesis, cohort, methods, primary endpoint, analysis plan or decision rule.
- Exposure: the failed attempt and the range request read only the archive's first bytes, which name its top folder. No image, label or prediction was seen.

## Seal

`AMENDMENT-1.md` and `scripts/prepare_data_amendment1.py` are sealed in `results/freeze-amendment-1.json`. The protocol seal `results/freeze.json` is unchanged.
