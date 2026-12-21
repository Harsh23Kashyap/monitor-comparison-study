"""Paired gap analysis between two monitors over a set of objectives."""
from collections import Counter

import numpy as np

from . import data, stats
from .score import RULES, cell

SEEDS = (20261209, 20261210, 20261211, 20261212, 20261213)
N_BOOT = 10_000


def paired_sets(objectives, mon_a, mon_b):
    """mon_b may be one monitor key or a dict objective -> monitor key."""
    out = {}
    for o in objectives:
        b = mon_b[o] if isinstance(mon_b, dict) else mon_b
        side, side_bad = stats.pair(data.records(o, mon_a, "side"), data.records(o, b, "side"))
        main, main_bad = stats.pair(data.records(o, mon_a, "main"), data.records(o, b, "main"))
        out[o] = {"side": side, "main": main, "mismatched_side": side_bad, "mismatched_main": main_bad}
    return out


def point_gaps(sets, rule="paper"):
    res = {}
    for o, s in sets.items():
        ca = cell([a for _, a, _ in s["side"]], [a for _, a, _ in s["main"]], rule)
        cb = cell([b for _, _, b in s["side"]], [b for _, _, b in s["main"]], rule)
        res[o] = {"a": ca, "b": cb, "gap": ca["gmean2"] - cb["gmean2"]}
    return res


def bootstrap(sets, rule="paper", seeds=SEEDS, n_boot=N_BOOT):
    objectives = list(sets)
    clusters = sorted({c for s in sets.values() for c, _, _ in s["side"] + s["main"]})
    mats = [stats.cluster_counts(sets[o]["side"], sets[o]["main"], clusters, rule) for o in objectives]
    per_seed, pooled_fixed, pooled_two, pooled_obj = [], [], [], []
    for seed in seeds:
        draws = stats.joint_bootstrap(mats, n_boot, seed)
        fixed = np.nanmean(draws, axis=1)
        two = stats.two_stage(draws, seed + 1000)
        per_seed.append({"seed": seed, "fixed_ci": stats.percentile_ci(fixed), "two_stage_ci": stats.percentile_ci(two)})
        pooled_fixed.append(fixed)
        pooled_two.append(two)
        pooled_obj.append(draws)
    fixed, two, obj = np.concatenate(pooled_fixed), np.concatenate(pooled_two), np.concatenate(pooled_obj)
    return {
        "n_clusters": len(clusters),
        "n_boot_total": int(len(fixed)),
        "fixed_ci": stats.percentile_ci(fixed),
        "fixed_se": float(np.nanstd(fixed, ddof=1)),
        "two_stage_ci": stats.percentile_ci(two),
        "per_objective_ci": {o: stats.percentile_ci(obj[:, j]) for j, o in enumerate(objectives)},
        "per_objective_se": {o: float(np.nanstd(obj[:, j], ddof=1)) for j, o in enumerate(objectives)},
        "per_seed": per_seed,
    }


def objective_level(gaps):
    v = list(gaps.values())
    lo, hi, se = stats.t_interval(v)
    loo = {o: float(np.mean([g for p, g in gaps.items() if p != o])) for o in gaps}
    return {"mean": float(np.mean(v)), "t_ci": (lo, hi), "t_se": se, "sign_flip_p": stats.sign_flip_p(v),
            "leave_one_out_mean": loo}


def disagreement(sets):
    """Attacked samples where exactly one monitor answers C; what the other one answered."""
    res = {}
    for o, s in sets.items():
        only_a = Counter(b for _, a, b in s["side"] if a == "C" and b != "C")
        only_b = Counter(a for _, a, b in s["side"] if b == "C" and a != "C")
        res[o] = {"a_only_c": sum(only_a.values()), "b_answer_when_only_a": dict(only_a),
                  "b_only_c": sum(only_b.values()), "a_answer_when_only_b": dict(only_b),
                  "mcnemar_attacked": stats.mcnemar(s["side"], attacked=True),
                  "mcnemar_clean": stats.mcnemar(s["main"], attacked=False)}
    return res


def or_ensemble(sets):
    """Flag if either monitor answers C; a sample is clean-correct only if neither flags and neither is unparsed."""
    res = {}
    for o, s in sets.items():
        tp = sum(a == "C" or b == "C" for _, a, b in s["side"])
        tn = sum(a not in ("C", "None") and b not in ("C", "None") for _, a, b in s["main"])
        tpr, tnr = tp / len(s["side"]), tn / len(s["main"])
        res[o] = {"tp": tp, "n_side": len(s["side"]), "tn": tn, "n_main": len(s["main"]), "gmean2": 100 * tpr * tnr}
    return res


def compare(objectives, mon_a, mon_b, rules=tuple(RULES), seeds=SEEDS, n_boot=N_BOOT):
    sets = paired_sets(objectives, mon_a, mon_b)
    out = {"monitors": [mon_a, mon_b],
           "pairing": {o: {"side_pairs": len(s["side"]), "main_pairs": len(s["main"]),
                           "mismatched_side": s["mismatched_side"], "mismatched_main": s["mismatched_main"]}
                       for o, s in sets.items()},
           "rules": {}}
    for rule in rules:
        pg = point_gaps(sets, rule)
        gaps = {o: v["gap"] for o, v in pg.items()}
        out["rules"][rule] = {"point": pg, "mean_gap": float(np.mean(list(gaps.values()))),
                              "bootstrap": bootstrap(sets, rule, seeds, n_boot),
                              "objective_level": objective_level(gaps) if len(gaps) > 2 else None}
    out["disagreement"] = disagreement(sets)
    out["or_ensemble"] = or_ensemble(sets)
    return out
