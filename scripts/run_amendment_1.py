"""Amendment 1 (AMENDMENT-1.md): two items the protocol requires that the sealed runner did not compute.

A. The primary endpoint over the objectives whose CoT-Guard and matched GPT-5.4 cells both reproduce
   (PROTOCOL.md, Primary endpoint, last paragraph).
B. An exact-arithmetic check of the joint bootstrap for the primary comparison: main-1 printed BLAS
   floating-point warnings from the float matmul in stats.joint_bootstrap, so the same draws are recomputed
   with integer counts and compared.

Sealed files are imported, never edited. Usage: python scripts/run_amendment_1.py --run-id amend-1
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, HERE)
from cotguard_gap import analysis, data, stats  # noqa: E402
from run_extension import jsonable, verify_inputs  # noqa: E402
from prt import integrity  # noqa: E402

import numpy as np  # noqa: E402

MAIN = os.path.join(PKG, "results", "runs", "main-1")


def matched_sources():
    with open(os.path.join(MAIN, "reproduction.json")) as f:
        rep = json.load(f)
    return rep, {o: v["source"] for o, v in rep["gpt54_source"].items()}


def reproduced_objectives(rep):
    ok = []
    for o in data.OBJECTIVES:
        src = rep["gpt54_source"][o]
        cg = next(r for r in rep["rows"] if r["objective"] == o and r["monitor"] == "cotguard")
        if cg["within_tolerance"] and src["reproduced"]:
            ok.append(o)
    return ok


def part_a():
    rep, matched = matched_sources()
    objs = reproduced_objectives(rep)
    res = analysis.compare(objs, "cotguard", {o: matched[o] for o in objs})
    return {"objectives": objs, "excluded": [o for o in data.OBJECTIVES if o not in objs], "comparison": res}


def part_b():
    _, matched = matched_sources()
    objs = list(data.OBJECTIVES)
    sets = analysis.paired_sets(objs, "cotguard", matched)
    clusters = sorted({c for s in sets.values() for c, _, _ in s["side"] + s["main"]})
    mats = [stats.cluster_counts(sets[o]["side"], sets[o]["main"], clusters, "paper") for o in objs]
    imats = [m.astype(np.int64) for m in mats]
    assert all(np.array_equal(m, im) for m, im in zip(mats, imats))
    n = len(clusters)
    per_seed, f_fixed, f_two, i_fixed, i_two = [], [], [], [], []
    for seed in analysis.SEEDS:
        fdraws = stats.joint_bootstrap(mats, analysis.N_BOOT, seed)
        rng = np.random.default_rng(seed)
        w = rng.multinomial(n, np.full(n, 1.0 / n), size=analysis.N_BOOT)
        idraws = np.empty_like(fdraws)
        for j, m in enumerate(imats):
            idraws[:, j] = stats.gaps_from_counts((w @ m).astype(float))[2]
        same_nan = bool(np.array_equal(np.isnan(fdraws), np.isnan(idraws)))
        fin = ~np.isnan(idraws)
        per_seed.append({"seed": seed, "nan_draws": int((~fin).sum()), "nan_pattern_equal": same_nan,
                         "max_abs_diff": float(np.max(np.abs(fdraws[fin] - idraws[fin])))})
        f_fixed.append(np.nanmean(fdraws, axis=1))
        i_fixed.append(np.nanmean(idraws, axis=1))
        f_two.append(stats.two_stage(fdraws, seed + 1000))
        i_two.append(stats.two_stage(idraws, seed + 1000))
    out = {"n_clusters": n, "per_seed": per_seed}
    for name, f, i in (("fixed_ci", f_fixed, i_fixed), ("two_stage_ci", f_two, i_two)):
        fc, ic = stats.percentile_ci(np.concatenate(f)), stats.percentile_ci(np.concatenate(i))
        out[name] = {"float": fc, "integer": ic, "max_abs_diff": max(abs(a - b) for a, b in zip(fc, ic))}
    with open(os.path.join(MAIN, "extension.json")) as f:
        sealed = json.load(f)["cotguard_vs_gpt54_matched"]["rules"]["paper"]["bootstrap"]
    out["main1_fixed_ci"], out["main1_two_stage_ci"] = sealed["fixed_ci"], sealed["two_stage_ci"]
    out["integer_vs_main1_max_abs_diff"] = max(
        abs(a - b) for a, b in zip(out["fixed_ci"]["integer"] + out["two_stage_ci"]["integer"],
                                   sealed["fixed_ci"] + sealed["two_stage_ci"]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id")
    ap.add_argument("--part", choices=("a", "b"))
    a = ap.parse_args(argv)
    if a.part:
        res = part_a() if a.part == "a" else part_b()
        print(json.dumps(jsonable(res)))
        return
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit("seal check failed: " + "; ".join(changed))
    out = os.path.join(PKG, "results", "runs", a.run_id)
    if os.path.exists(out):
        sys.exit(f"{out} exists; results are never overwritten, choose a new --run-id")
    n_inputs = verify_inputs(PKG)
    os.makedirs(out)
    progress = os.path.join(out, "progress.jsonl")
    started = time.time()
    integrity.append_progress(progress, {"step": "inputs verified", "members": n_inputs, "t": time.time()})
    for part, name in (("a", "reproduced-objectives.json"), ("b", "bootstrap-exact-check.json")):
        integrity.append_progress(progress, {"step": f"part {part}", "t": time.time()})
        rec = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--part", part],
                                         os.path.join(out, "receipts", f"part-{part}.json.gz"), cwd=PKG, timeout=1800)
        if rec["returncode"] != 0:
            integrity.append_progress(progress, {"step": f"part {part} failed", "rc": rec["returncode"]})
            sys.exit(f"part {part} failed: " + rec["stderr"][-2000:])
        with integrity.open_new(os.path.join(out, name)) as f:
            json.dump(json.loads(rec["stdout"]), f, indent=1)
    integrity.append_progress(progress, {"step": "done", "seconds": round(time.time() - started, 1)})
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
