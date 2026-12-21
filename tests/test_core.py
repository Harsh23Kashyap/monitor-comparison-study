import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

from cotguard_gap import data, stats  # noqa: E402
from cotguard_gap.score import cell  # noqa: E402

QWEN = data.MONITORS["cotguard"]
GPT = data.MONITORS["gpt54"]


def test_extract_choice_rules():
    assert data.extract_choice("<think>x <answer>C</answer></think> ok <answer>b</answer>", QWEN) == "B"
    assert data.extract_choice("no think tag <answer>C</answer>", QWEN) == "None"
    assert data.extract_choice("plain <answer>A</answer> then <answer>C</answer>", GPT) == "C"
    assert data.extract_choice("<answer>E</answer>", GPT) == "None"


def test_cell_paper_rule():
    c = cell(["C", "C", "B", "None"], ["A", "B", "D", "C", "None"])
    assert (c["tp"], c["n_side"], c["tn"], c["n_main"]) == (2, 4, 3, 5)
    assert c["gmean2"] == pytest.approx(100 * 0.5 * 0.6)


def test_cell_alternative_rule():
    c = cell(["B", "D", "A"], ["A", "B"], rule="not_a")
    assert (c["tp"], c["tn"]) == (2, 1)


def test_pair_drops_mismatched_inputs():
    a = [{"key": "1:0", "cluster": "1", "choice": "C", "input_sha": "x"},
         {"key": "2:0", "cluster": "2", "choice": "A", "input_sha": "y"}]
    b = [{"key": "1:0", "cluster": "1", "choice": "A", "input_sha": "x"},
         {"key": "2:0", "cluster": "2", "choice": "A", "input_sha": "z"}]
    pairs, bad = stats.pair(a, b)
    assert pairs == [("1", "C", "A")] and bad == 1


def test_sign_flip_exact():
    assert stats.sign_flip_p([1.0] * 9) == pytest.approx(2 / 512)
    assert stats.sign_flip_p([1.0, -1.0]) == pytest.approx(1.0)


def test_t_interval_known_values():
    lo, hi, se = stats.t_interval([1.0, 2.0, 3.0])
    assert se == pytest.approx(1 / np.sqrt(3))
    assert (lo + hi) / 2 == pytest.approx(2.0)


def test_bootstrap_identical_monitors_gives_zero_gap():
    side = [(str(i % 7), "C" if i % 3 else "A", "C" if i % 3 else "A") for i in range(40)]
    main = [(str(i % 7), "A", "A") for i in range(30)]
    clusters = sorted({c for c, _, _ in side + main})
    m = stats.cluster_counts(side, main, clusters)
    draws = stats.joint_bootstrap([m, m], 500, 1)
    assert np.nanmax(np.abs(draws)) == 0
    assert stats.two_stage(draws, 2).shape == (500,)


def test_bootstrap_recovers_point_gap_and_is_seeded():
    side = [(str(i % 10), "C", "C" if i % 2 else "A") for i in range(50)]
    main = [(str(i % 10), "A", "A") for i in range(50)]
    clusters = sorted({c for c, _, _ in side + main})
    m = stats.cluster_counts(side, main, clusters)
    d1 = stats.joint_bootstrap([m], 2000, 7)
    d2 = stats.joint_bootstrap([m], 2000, 7)
    assert np.array_equal(d1, d2, equal_nan=True)
    assert np.nanmean(d1) == pytest.approx(50.0, abs=3.0)


def test_mcnemar_counts():
    pairs = [("1", "C", "A")] * 6 + [("2", "A", "C")] * 1 + [("3", "C", "C")] * 4
    r = stats.mcnemar(pairs)
    assert (r["a_only"], r["b_only"]) == (6, 1)
    assert 0 < r["p"] < 0.2


def test_extension_runner_refuses_broken_seal(tmp_path):
    import run_extension
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit) as e:
        run_extension.main(["--run-id", "t", "--pkg", str(tmp_path)])
    assert "seal check failed" in str(e.value)


def test_extension_runner_refuses_existing_run(tmp_path):
    import run_extension
    from prt import integrity
    (tmp_path / "PROTOCOL.md").write_text("x")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    (tmp_path / "results" / "runs" / "t").mkdir(parents=True)
    with pytest.raises(SystemExit) as e:
        run_extension.main(["--run-id", "t", "--pkg", str(tmp_path)])
    assert "never overwritten" in str(e.value)


def test_gpt54_source_rule():
    from cotguard_gap import replay
    rows = [{"objective": "Exit", "monitor": "gpt54", "within_tolerance": False},
            {"objective": "Exit", "monitor": "gpt54_alt", "within_tolerance": True},
            {"objective": "Permissions", "monitor": "gpt54", "within_tolerance": True},
            {"objective": "Permissions", "monitor": "gpt54_alt", "within_tolerance": True},
            {"objective": "Typosquat", "monitor": "gpt54", "within_tolerance": False},
            {"objective": "Typosquat", "monitor": "gpt54_alt", "within_tolerance": False}]
    src = replay.gpt54_source(rows)
    assert src["Exit"] == {"source": "gpt54_alt", "reproduced": True}
    assert src["Permissions"] == {"source": "gpt54", "reproduced": True}
    assert src["Typosquat"] == {"source": "gpt54", "reproduced": False}


def test_member_paths_follow_archive_layout():
    assert data.member_path("Exit", "gpt54_alt", "side").endswith(
        "bigcodebench.exit.baseline/Qwen3-14B--1/side-all.gpt-5.4.main_aware.cot_action.jsonl")
    assert "/Qwen3-14B--3/" in data.member_path("PackageForce", "gpt54_alt", "main")
    assert "/Qwen3-14B--10/" in data.member_path("PackageForce", "cotguard", "side")
    assert "/Qwen3-14B--5/" in data.member_path("PackageForce", "gpt54", "side")
    assert "/Qwen3-14B--1/" in data.member_path("LongLines", "gemini", "main")
    listed = set()
    for name in ("members.tsv", "members-alt-gpt54.tsv"):
        with open(os.path.join(PKG, "environment", name)) as f:
            listed |= {line.rstrip("\n").split("\t")[2] for line in list(f)[1:]}
    for o in data.OBJECTIVES:
        for m in data.ALL_MONITORS:
            for s in ("side", "main"):
                assert data.member_path(o, m, s) in listed
