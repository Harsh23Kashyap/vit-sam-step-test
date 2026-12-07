import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import cohort  # noqa: E402
import evaluate as ev  # noqa: E402


def v2_paths(n=10000):
    return [f"imagenetv2-matched-frequency-format-val/{i % 1000}/{i:05d}.jpeg" for i in range(n)]


def test_hash_rule_is_deterministic_and_slices_are_disjoint():
    a = cohort.split(v2_paths(), "imagenet-v2")
    b = cohort.split(list(reversed(v2_paths())), "imagenet-v2")
    assert a == b
    assert len(a["evaluation"]) == 1000 and len(a["development"]) == 500
    assert not set(a["evaluation"]) & set(a["development"])


def test_prefilter_keeps_every_selected_member():
    paths = v2_paths()
    kept = [p for p in paths if cohort.u(p) < cohort.SPLITS["imagenet-v2"]["keep_below"]]
    full = cohort.split(paths, "imagenet-v2")
    assert cohort.split(kept, "imagenet-v2") == full


def test_split_refuses_a_short_archive():
    with pytest.raises(ValueError):
        cohort.split(v2_paths(1200), "imagenet-v2")


def test_labels_and_member_safety():
    assert cohort.label_of("imagenetv2-matched-frequency-format-val/417/x.jpeg", "imagenet-v2") == 417
    assert cohort.label_of("imagenet-r/n0002/art_1.jpg", "imagenet-r", ["n0001", "n0002"]) == 1
    assert not cohort.safe_member("../etc/passwd") and not cohort.safe_member("/abs.jpg")


def test_masked_argmax_only_picks_allowed_classes():
    logits = np.array([[9.0, 1.0, 2.0, 3.0], [0.0, 5.0, 1.0, 0.5]])
    assert ev.masked_argmax(logits, [2, 3]).tolist() == [3, 2]


def test_alpha_rule_takes_the_smallest_alpha_reaching_the_target():
    assert ev.choose_alpha({0.01: [0.02, 0.04], 0.02: [0.08, 0.13], 0.05: [0.3, 0.4]}) == (0.02, "target reached")
    assert ev.choose_alpha({0.01: [0.0, 0.01]})[1] == "target not reached at the largest alpha"


def test_drop_gap_and_bootstrap():
    ca, pa = np.array([1, 1, 1, 0]), np.array([0, 0, 1, 0])
    cs, ps = np.array([1, 1, 1, 0]), np.array([1, 1, 1, 0])
    gap = ev.paired_drop_gap(ca, pa, cs, ps)
    assert gap.tolist() == [1, 1, 0, 0]
    est, lo, hi = ev.cluster_bootstrap_ci(gap, np.array([0, 1, 2, 3]), n_boot=2000)
    assert est == 0.5 and lo <= est <= hi


def test_runner_refuses_a_broken_seal_and_an_existing_run(tmp_path, monkeypatch):
    import run
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("sealed text\n")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    monkeypatch.setattr(run, "PKG", str(tmp_path))
    with pytest.raises(SystemExit, match="seal check failed"):
        run.guard(str(tmp_path / "results" / "runs" / "baseline-a"))
    digest = ev.sha256_file(str(tmp_path / "PROTOCOL.md"))
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": digest}}))
    run.guard(str(tmp_path / "results" / "runs" / "baseline-a"))
    (tmp_path / "results" / "runs" / "baseline-a").mkdir(parents=True)
    with pytest.raises(SystemExit, match="never overwritten"):
        run.guard(str(tmp_path / "results" / "runs" / "baseline-a"))


def test_decision_rule():
    import run
    assert run.decide({"discordant": 10, "ci_low": 0.1, "ci_high": 0.2}).startswith("inconclusive")
    assert run.decide({"discordant": 99, "ci_low": 0.01, "ci_high": 0.2}).startswith("supported")
    assert run.decide({"discordant": 99, "ci_low": -0.2, "ci_high": -0.01}).startswith("contradicted")
    assert run.decide({"discordant": 99, "ci_low": -0.03, "ci_high": 0.04}).startswith("tie")
    assert run.decide({"discordant": 99, "ci_low": -0.08, "ci_high": 0.04}).startswith("inconclusive")


def test_perturbation_has_the_stated_relative_size_and_is_undone():
    torch = pytest.importorskip("torch")
    model = torch.nn.Sequential(torch.nn.Linear(4, 3), torch.nn.Linear(3, 2))
    before = {n: p.detach().clone() for n, p in model.named_parameters()}
    direction = ev.random_direction(model, seed=0)
    assert set(direction) == {"0.weight", "1.weight"}
    with ev.perturbed(model, direction, 0.1):
        w = dict(model.named_parameters())["0.weight"]
        rel = float((w - before["0.weight"]).norm() / before["0.weight"].norm())
        assert abs(rel - 0.1) < 1e-5
    for n, p in model.named_parameters():
        assert torch.equal(p, before[n])
