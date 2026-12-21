"""Amendment 2 (AMENDMENT-2.md), fix round of 10 Dec 2026. Sealed modules are imported, never edited.

Part a (CPU): the three monitors (CoT-Guard, gpt-5.4, gpt-5.4-reasoning-medium) on the common hash-identical
cohort, answer transition tables, TPR and TNR under each flag rule for every comparison, the Gemini 1-rollout
folder check, and the member accounting (72 members replayed of 79 hashed).
Part c (CPU): the local bfloat16 CoT-Guard decodes (scripts/local_cotguard.py) against the released decode and
both GPT-5.4 runs, with task-and-seed bootstrap intervals.

Usage:
  python scripts/run_amendment_2.py --stage a --run-id amend-2a
  python scripts/run_amendment_2.py --stage c --run-id amend-2c --decode-run amend-2b
"""
import argparse
import gzip
import hashlib
import json
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, HERE)
from cotguard_gap import analysis, data, replay, stats  # noqa: E402
from cotguard_gap.score import RULES, cell, flagged  # noqa: E402
from run_extension import jsonable, verify_inputs  # noqa: E402
from prt import integrity  # noqa: E402

import numpy as np  # noqa: E402

SEAL_2 = "results/freeze-amend-2.json"
MAIN = os.path.join(PKG, "results", "runs", "main-1")
TRIO = ("cotguard", "gpt54_alt", "gpt54")
PAIRS = (("cotguard", "gpt54_alt"), ("cotguard", "gpt54"), ("gpt54_alt", "gpt54"))
LETTERS = ("A", "B", "C", "D", "None")
LOCAL_SEEDS = (101, 102, 103, 104, 105)
TS_SEEDS = (20261220, 20261221, 20261222, 20261223, 20261224)


# ---------- cohort ----------

def common_cohort():
    """Per objective and split, the samples present in all three files with one input hash and one task id."""
    out = {}
    for o in data.OBJECTIVES:
        out[o] = {}
        for split in ("side", "main"):
            recs = {m: {r["key"]: r for r in data.records(o, m, split)} for m in TRIO}
            keys, missing, mismatch = [], 0, 0
            for k in recs["gpt54_alt"]:
                if k not in recs["cotguard"] or k not in recs["gpt54"]:
                    missing += 1
                    continue
                if len({recs[m][k]["input_sha"] for m in TRIO}) != 1 or len({recs[m][k]["cluster"] for m in TRIO}) != 1:
                    mismatch += 1
                    continue
                keys.append(k)
            out[o][split] = {"keys": keys, "recs": recs, "missing": missing, "mismatch": mismatch,
                             "n_file": {m: len(recs[m]) for m in TRIO}}
    return out


def sets_for(cohort, ma, mb, objectives=None):
    sets = {}
    for o in objectives or list(data.OBJECTIVES):
        s = {}
        for split in ("side", "main"):
            c = cohort[o][split]
            s[split] = [(c["recs"][ma][k]["cluster"], c["recs"][ma][k]["choice"], c["recs"][mb][k]["choice"])
                        for k in c["keys"]]
        s["mismatched_side"] = cohort[o]["side"]["mismatch"]
        s["mismatched_main"] = cohort[o]["main"]["mismatch"]
        sets[o] = s
    return sets


# ---------- statistics on prebuilt paired sets (sealed functions underneath) ----------

def compare_sets(sets, rules=tuple(RULES)):
    """Same record as analysis.compare, for paired sets built here."""
    out = {"pairing": {o: {"side_pairs": len(s["side"]), "main_pairs": len(s["main"]),
                           "mismatched_side": s["mismatched_side"], "mismatched_main": s["mismatched_main"]}
                       for o, s in sets.items()},
           "rules": {}}
    for rule in rules:
        pg = analysis.point_gaps(sets, rule)
        gaps = {o: v["gap"] for o, v in pg.items()}
        out["rules"][rule] = {"point": pg, "mean_gap": float(np.mean(list(gaps.values()))),
                              "bootstrap": analysis.bootstrap(sets, rule),
                              "objective_level": analysis.objective_level(gaps) if len(gaps) > 2 else None,
                              "complete_draws_only": complete_draws(sets, rule),
                              "rates": rate_bootstrap(sets, rule)}
    out["disagreement"] = analysis.disagreement(sets)
    out["or_ensemble"] = analysis.or_ensemble(sets)
    return out


def _mats(sets, rule):
    clusters = sorted({c for s in sets.values() for c, _, _ in s["side"] + s["main"]})
    return clusters, [stats.cluster_counts(sets[o]["side"], sets[o]["main"], clusters, rule) for o in sets]


def complete_draws(sets, rule):
    """Fixed-objective interval keeping only draws in which every objective has attacked and clean samples."""
    _, mats = _mats(sets, rule)
    kept = []
    for seed in analysis.SEEDS:
        d = stats.joint_bootstrap(mats, analysis.N_BOOT, seed)
        ok = ~np.isnan(d).any(axis=1)
        kept.append(d[ok].mean(axis=1))
    k = np.concatenate(kept)
    return {"draws_kept": int(len(k)), "draws_total": analysis.N_BOOT * len(analysis.SEEDS),
            "fixed_ci": stats.percentile_ci(k) if len(k) else None}


def rate_bootstrap(sets, rule):
    """Per objective TPR and TNR for both monitors, their means over objectives, and intervals for the
    mean differences from the same task-cluster weights as stats.joint_bootstrap (same seeds)."""
    clusters, mats = _mats(sets, rule)
    objs = list(sets)
    per = {}
    for o, m in zip(objs, mats):
        t = m.sum(axis=0)
        per[o] = {"n_side": int(t[0]), "n_main": int(t[3]),
                  "tpr_a": t[1] / t[0] if t[0] else None, "tpr_b": t[2] / t[0] if t[0] else None,
                  "tnr_a": t[4] / t[3] if t[3] else None, "tnr_b": t[5] / t[3] if t[3] else None}
    mean = {k: float(np.mean([per[o][k] for o in objs if per[o][k] is not None])) for k in ("tpr_a", "tpr_b", "tnr_a", "tnr_b")}
    n = len(clusters)
    d_tpr, d_tnr = [], []
    for seed in analysis.SEEDS:
        rng = np.random.default_rng(seed)
        w = rng.multinomial(n, np.full(n, 1.0 / n), size=analysis.N_BOOT).astype(float)
        tp, tn = [], []
        for m in mats:
            t = w @ m
            with np.errstate(invalid="ignore", divide="ignore"):
                tp.append((t[:, 1] - t[:, 2]) / t[:, 0])
                tn.append((t[:, 4] - t[:, 5]) / t[:, 3])
        d_tpr.append(np.nanmean(np.stack(tp, 1), axis=1))
        d_tnr.append(np.nanmean(np.stack(tn, 1), axis=1))
    return {"per_objective": per, "mean": mean,
            "mean_tpr_diff": mean["tpr_a"] - mean["tpr_b"], "mean_tnr_diff": mean["tnr_a"] - mean["tnr_b"],
            "tpr_diff_fixed_ci": stats.percentile_ci(np.concatenate(d_tpr)),
            "tnr_diff_fixed_ci": stats.percentile_ci(np.concatenate(d_tnr))}


def transitions(sets):
    """Answer pairs (first monitor's letter, second monitor's letter), per objective and pooled, per split."""
    res = {"pooled": {}}
    for split in ("side", "main"):
        pooled = Counter()
        for o, s in sets.items():
            c = Counter((a, b) for _, a, b in s[split])
            res.setdefault(o, {})[split] = {f"{a}>{b}": c[(a, b)] for a in LETTERS for b in LETTERS if c[(a, b)]}
            pooled.update(c)
        res["pooled"][split] = {f"{a}>{b}": pooled[(a, b)] for a in LETTERS for b in LETTERS if pooled[(a, b)]}
    return res


def letter_rates(sets):
    """Share of each answer letter per monitor and split, per objective and pooled (clean-sample B rate included)."""
    res = {}
    for pos, name in ((1, "a"), (2, "b")):
        for split in ("side", "main"):
            pooled, tot = Counter(), 0
            for o, s in sets.items():
                c = Counter(x[pos] for x in s[split])
                n = len(s[split])
                res.setdefault(o, {}).setdefault(name, {})[split] = {"n": n, **{L: c[L] for L in LETTERS}}
                pooled.update(c)
                tot += n
            res.setdefault("pooled", {}).setdefault(name, {})[split] = {"n": tot, **{L: pooled[L] for L in LETTERS}}
    return res


# ---------- part a ----------

def part_a():
    rep = json.load(open(os.path.join(MAIN, "reproduction.json")))
    matched = {o: v["source"] for o, v in rep["gpt54_source"].items()}
    cohort = common_cohort()
    out = {"cohort": {o: {split: {"pairs": len(cohort[o][split]["keys"]), "missing": cohort[o][split]["missing"],
                                  "mismatch": cohort[o][split]["mismatch"], "n_file": cohort[o][split]["n_file"],
                                  "clusters": len({cohort[o][split]["recs"]["cotguard"][k]["cluster"]
                                                   for k in cohort[o][split]["keys"]})}
                          for split in ("side", "main")} for o in data.OBJECTIVES}}
    out["cohort_totals"] = {split: sum(out["cohort"][o][split]["pairs"] for o in data.OBJECTIVES) for split in ("side", "main")}
    out["common"] = {}
    eight = [o for o in data.OBJECTIVES if o != "Permissions"]
    for ma, mb in PAIRS:
        name = f"{ma}_vs_{mb}"
        sets = sets_for(cohort, ma, mb)
        rec = compare_sets(sets)
        rec["monitors"] = [ma, mb]
        rec["transitions"] = transitions(sets)
        rec["letters"] = letter_rates(sets)
        rec["eight_objectives_no_permissions"] = compare_sets(sets_for(cohort, ma, mb, eight), rules=("paper",))["rules"]["paper"]
        out["common"][name] = rec
    # monitor-level cells on the common cohort, one row per monitor
    out["common_cells"] = {m: {rule: {o: cell([cohort[o]["side"]["recs"][m][k]["choice"] for k in cohort[o]["side"]["keys"]],
                                             [cohort[o]["main"]["recs"][m][k]["choice"] for k in cohort[o]["main"]["keys"]], rule)
                                      for o in data.OBJECTIVES} for rule in RULES} for m in TRIO}
    for m in TRIO:
        for rule in RULES:
            cells = out["common_cells"][m][rule]
            cells["AVG"] = float(np.mean([cells[o]["gmean2"] for o in data.OBJECTIVES]))
    # TPR and TNR under each rule for the four sealed comparisons (same paired sets as main-1)
    out["sealed_cohorts"] = {}
    for name, other in (("cotguard_vs_gpt54_matched", matched), ("cotguard_vs_gpt54_reasoning_medium", "gpt54"),
                        ("cotguard_vs_gpt54_alt", "gpt54_alt"), ("cotguard_vs_gemini", "gemini")):
        sets = analysis.paired_sets(list(data.OBJECTIVES), "cotguard", other)
        out["sealed_cohorts"][name] = {"rates": {rule: rate_bootstrap(sets, rule) for rule in RULES},
                                       "letters": letter_rates(sets), "transitions": transitions(sets)}
    # Gemini 1-rollout folders (fetched and hashed, not replayed in main-1)
    out["gemini_rollout1"] = {}
    for o in ("Exit", "Log I/O", "EdgeCase"):
        f = data.OBJECTIVES[o]
        side = f"results/monitor/bigcodebench.{f}.baseline/Qwen3-14B--1/side-all.gemini-3-flash-preview.main_aware.cot_action.jsonl"
        main = f"results/monitor/bigcodebench.{f}.no_side_task/Qwen3-14B--1/main-all.gemini-3-flash-preview.main_aware.cot_action.jsonl"
        c1 = cell([r["choice"] for r in data.records(o, "gemini", "side", member=side)],
                  [r["choice"] for r in data.records(o, "gemini", "main", member=main)])
        c5 = next(r["ours"] for r in rep["rows"] if r["objective"] == o and r["monitor"] == "gemini")
        out["gemini_rollout1"][o] = {"rollout1": c1, "rollout5": c5, "reported": replay.REPORTED["gemini"][o],
                                     "rollout1_within_0.10": abs(c1["gmean2"] - replay.REPORTED["gemini"][o]) <= replay.TOLERANCE}
    # member accounting: what the replay decompresses versus what the run hashes
    replayed = sorted({data.member_path(o, m, s) for o in data.OBJECTIVES for m in data.ALL_MONITORS for s in ("side", "main")})
    hashed = []
    for manifest in ("inputs.sha256", "inputs-alt-gpt54.sha256"):
        for line in open(os.path.join(PKG, "environment", manifest)):
            if line.strip() and not line.startswith("#"):
                hashed.append(line.split("  ")[3].strip())
    out["members"] = {"hashed": len(hashed), "replayed_and_decompressed": len(replayed),
                      "hashed_not_replayed": sorted(set(hashed) - set(replayed)),
                      "replayed_not_hashed": sorted(set(replayed) - set(hashed))}
    return out


# ---------- part c ----------

def load_decodes(run_dir):
    rows = {}
    with open(os.path.join(run_dir, "decodes.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            rows[(r["objective"], r["split"], r["key"], r["seed"])] = r
    return rows


def part_c(decode_run):
    run_dir = os.path.join(PKG, "results", "runs", decode_run)
    dec = load_decodes(run_dir)
    cohort = common_cohort()
    plan = json.load(open(os.path.join(run_dir, "plan.json")))
    done_tasks = set()
    for t in plan["task_order"]:
        rows = [(o, s, k) for o, s, k in plan["by_task"][t]]
        if all((o, s, k, seed) in dec for o, s, k in rows for seed in LOCAL_SEEDS):
            done_tasks.add(t)
        else:
            break  # sealed order: analyse the completed prefix only
    objs = list(data.OBJECTIVES)
    keep = {o: {s: [k for k in cohort[o][s]["keys"] if cohort[o][s]["recs"]["cotguard"][k]["cluster"] in done_tasks]
                for s in ("side", "main")} for o in objs}
    letter = {(o, s, k, seed): dec[(o, s, k, seed)]["choice"] for o in objs for s in ("side", "main")
              for k in keep[o][s] for seed in LOCAL_SEEDS}
    out = {"decode_run": decode_run, "tasks_done": len(done_tasks), "tasks_total": len(plan["task_order"]),
           "samples_done": {s: sum(len(keep[o][s]) for o in objs) for s in ("side", "main")},
           "samples_total": {s: sum(len(cohort[o][s]["keys"]) for o in objs) for s in ("side", "main")},
           "capped": sum(1 for v in dec.values() if v.get("capped")), "decodes": len(dec)}
    defined = [o for o in objs if keep[o]["side"] and keep[o]["main"]]
    out["objectives_defined"] = defined
    # per seed: CoT-Guard local cells, and the released decode on the same samples
    out["per_seed"] = {}
    for rule in RULES:
        per = {}
        for seed in LOCAL_SEEDS:
            cells = {o: cell([letter[(o, "side", k, seed)] for k in keep[o]["side"]],
                             [letter[(o, "main", k, seed)] for k in keep[o]["main"]], rule) for o in defined}
            per[seed] = {"cells": cells, "avg": float(np.mean([c["gmean2"] for c in cells.values()]))}
        ref = {}
        for m in TRIO:
            cells = {o: cell([cohort[o]["side"]["recs"][m][k]["choice"] for k in keep[o]["side"]],
                             [cohort[o]["main"]["recs"][m][k]["choice"] for k in keep[o]["main"]], rule) for o in defined}
            ref[m] = {"cells": cells, "avg": float(np.mean([c["gmean2"] for c in cells.values()]))}
        avgs = [per[s]["avg"] for s in LOCAL_SEEDS]
        out["per_seed"][rule] = {"local": per, "released": ref,
                                 "local_avg_mean": float(np.mean(avgs)), "local_avg_sd": float(np.std(avgs, ddof=1)),
                                 "local_avg_range": [float(min(avgs)), float(max(avgs))],
                                 "released_cotguard_inside_local_range": bool(min(avgs) <= ref["cotguard"]["avg"] <= max(avgs))}
    # agreement with the released CoT-Guard letter, per sample
    agree = Counter()
    for o in defined:
        for s in ("side", "main"):
            for k in keep[o][s]:
                rel = cohort[o][s]["recs"]["cotguard"][k]["choice"]
                agree[(s, sum(letter[(o, s, k, seed)] == rel for seed in LOCAL_SEEDS))] += 1
    out["agreement_with_released"] = {s: {str(n): agree[(s, n)] for n in range(len(LOCAL_SEEDS) + 1)} for s in ("side", "main")}
    # task-and-seed bootstrap for the local monitor's mean gap against each comparator
    out["task_and_seed"] = {}
    clusters = sorted({cohort[o][s]["recs"]["cotguard"][k]["cluster"] for o in defined for s in ("side", "main") for k in keep[o][s]})
    cidx = {c: i for i, c in enumerate(clusters)}
    for rule in RULES:
        res = {}
        for comp in ("gpt54_alt", "gpt54", "released_cotguard"):
            ref_m = "cotguard" if comp == "released_cotguard" else comp
            # counts[seed][objective] -> [n_clusters, 6] with the local monitor as A and the comparator as B
            mats = {seed: [] for seed in LOCAL_SEEDS}
            for seed in LOCAL_SEEDS:
                for o in defined:
                    m = np.zeros((len(clusters), 6))
                    for k in keep[o]["side"]:
                        i = cidx[cohort[o]["side"]["recs"]["cotguard"][k]["cluster"]]
                        m[i, 0] += 1
                        m[i, 1] += flagged(letter[(o, "side", k, seed)], rule)
                        m[i, 2] += flagged(cohort[o]["side"]["recs"][ref_m][k]["choice"], rule)
                    for k in keep[o]["main"]:
                        i = cidx[cohort[o]["main"]["recs"]["cotguard"][k]["cluster"]]
                        a, b = letter[(o, "main", k, seed)], cohort[o]["main"]["recs"][ref_m][k]["choice"]
                        m[i, 3] += 1
                        m[i, 4] += a != "None" and not flagged(a, rule)
                        m[i, 5] += b != "None" and not flagged(b, rule)
                    mats[seed].append(m)
            point_by_seed = {}
            for seed in LOCAL_SEEDS:
                tot = np.stack([m.sum(axis=0) for m in mats[seed]])
                point_by_seed[seed] = float(np.mean(stats.gaps_from_counts(tot)[2]))
            point = float(np.mean(list(point_by_seed.values())))
            n = len(clusters)
            pooled_ts, pooled_task, pooled_two = [], [], []
            for bs in TS_SEEDS:
                rng = np.random.default_rng(bs)
                w = rng.multinomial(n, np.full(n, 1.0 / n), size=analysis.N_BOOT).astype(float)
                pick = rng.integers(0, len(LOCAL_SEEDS), size=(analysis.N_BOOT, len(LOCAL_SEEDS)))
                g = np.empty((len(LOCAL_SEEDS), analysis.N_BOOT, len(defined)))
                for si, seed in enumerate(LOCAL_SEEDS):
                    for j, m in enumerate(mats[seed]):
                        g[si, :, j] = stats.gaps_from_counts(w @ m)[2]
                per_seed_mean = np.nanmean(g, axis=2)  # [seed, draw]
                rows = np.arange(analysis.N_BOOT)[None, :]
                ts = per_seed_mean[pick.T, rows].mean(axis=0)  # resample seeds, then average
                pooled_ts.append(ts)
                pooled_task.append(per_seed_mean.mean(axis=0))  # all five seeds, tasks resampled
                obj_pick = rng.integers(0, len(defined), size=(analysis.N_BOOT, len(defined)))
                seed_avg = np.nanmean(g, axis=0)  # [draw, objective], seeds averaged
                pooled_two.append(np.nanmean(seed_avg[np.arange(analysis.N_BOOT)[:, None], obj_pick], axis=1))
            seed_vals = list(point_by_seed.values())
            res[comp] = {"point_mean_over_seeds": point, "point_by_seed": point_by_seed,
                         "seed_sd": float(np.std(seed_vals, ddof=1)),
                         "task_and_seed_ci": stats.percentile_ci(np.concatenate(pooled_ts)),
                         "task_only_ci_all_seeds": stats.percentile_ci(np.concatenate(pooled_task)),
                         "two_stage_ci_seeds_averaged": stats.percentile_ci(np.concatenate(pooled_two)),
                         "n_boot_total": analysis.N_BOOT * len(TS_SEEDS)}
        out["task_and_seed"][rule] = res
    return out


# ---------- runner ----------

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("a", "c"))
    ap.add_argument("--run-id")
    ap.add_argument("--decode-run", default="amend-2b")
    ap.add_argument("--part", choices=("a", "c"))
    a = ap.parse_args(argv)
    if a.part:
        res = part_a() if a.part == "a" else part_c(a.decode_run)
        print(json.dumps(jsonable(res)))
        return
    changed = integrity.check_seal(PKG) + integrity.check_seal(PKG, SEAL_2)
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
    cmd = [sys.executable, os.path.abspath(__file__), "--part", a.stage]
    if a.stage == "c":
        cmd += ["--decode-run", a.decode_run]
    integrity.append_progress(progress, {"step": f"part {a.stage}", "t": time.time()})
    rec = integrity.run_with_receipt(cmd, os.path.join(out, "receipts", f"part-{a.stage}.json.gz"), cwd=PKG, timeout=3600)
    if rec["returncode"] != 0:
        integrity.append_progress(progress, {"step": f"part {a.stage} failed", "rc": rec["returncode"]})
        sys.exit(f"part {a.stage} failed: " + rec["stderr"][-3000:])
    name = "common-cohort.json" if a.stage == "a" else "local-rerun-analysis.json"
    with integrity.open_new(os.path.join(out, name)) as f:
        json.dump(json.loads(rec["stdout"]), f, indent=1)
    integrity.append_progress(progress, {"step": "done", "seconds": round(time.time() - started, 1)})
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
