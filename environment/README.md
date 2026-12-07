# Environment setup on a fresh machine

Needs uv (0.11 or later) and about 1.5 GB free in the shared cache. No credentials are used.

```
cd environment
uv sync --frozen --python 3.12
cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/prepare_data.py imagenet-v2
environment/.venv/bin/python scripts/prepare_data.py imagenet-r
environment/.venv/bin/python scripts/run.py baseline dev1
```

- `uv.lock` pins every package; `pyproject.toml` lists the direct dependencies.
- Model files download through `huggingface_hub` at the revisions pinned in `src/evaluate.py`, into `../../cache/models/hf` (override with `VIT_SAM_CACHE`). Only `model.safetensors` is fetched; no remote code runs.
- `prepare_data.py` streams each archive once, keeps the images the cohort rule in `src/cohort.py` selects, and writes `results/data-<bench>.json` with the archive sha256 and one sha256 per kept image.
- `run.py` refuses to start if any sealed file changed or the run directory exists.
- Run the heavy steps through the toolkit queue: `cd ../../toolkit && python3 -m prt heavy -- <command>`.
