"""Discriminating-power check before the seal, on the development slice (Exit, Permissions) plus published cells.

Task-level noise comes from the development slice; between-objective spread comes from the published Table 1 cells,
which are public and do not touch the held-out objectives' samples.
"""
import json
import math
import os
import sys

import numpy as np
from scipy import stats as sps

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from cotguard_gap import analysis, data, replay  # noqa: E402
from cotguard_gap import stats as gstats  # noqa: E402
from prt import integrity  # noqa: E402


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--gpt-source", default="", help="objective=monitor_key pairs, comma separated, e.g. Exit=gpt54_alt")
    a = ap.parse_args()
    source = {o: "gpt54" for o in data.DEV_SLICE}
    source.update(dict(kv.split("=") for kv in a.gpt_source.split(",") if kv))
    out = os.path.join(data.PKG, "results", "power-check-dev.json")
    res = {"gpt54_source": source}
    for other in ("gpt54", "gemini"):
        mon_b = source if other == "gpt54" else other
        dev = analysis.compare(list(data.DEV_SLICE), "cotguard", mon_b, rules=("paper", "not_a"))
        reported = {o: replay.REPORTED["cotguard"][o] - replay.REPORTED[other][o] for o in data.OBJECTIVES}
        v = np.array(list(reported.values()))
        se_obj = v.std(ddof=1) / 3
        t975, t80 = sps.t.ppf(0.975, 8), sps.t.ppf(0.80, 8)
        dev_se = dev["rules"]["paper"]["bootstrap"]["per_objective_se"]
        fixed_se_proj = math.sqrt(np.mean([s ** 2 for s in dev_se.values()]) * 9) / 9
        lo, hi, _ = gstats.t_interval(v)
        res[f"cotguard_vs_{other}"] = {
            "dev_slice": dev,
            "published_gaps": reported,
            "published_mean_gap": float(v.mean()),
            "objective_level_from_published": {"sd": float(v.std(ddof=1)), "se": float(se_obj), "t_ci": (lo, hi),
                                               "sign_flip_p": gstats.sign_flip_p(v),
                                               "mde_80_power": float((t975 + t80) * se_obj)},
            "fixed_objective_se_projected": fixed_se_proj,
            "fixed_objective_mde_80_power_projected": float((1.96 + 0.8416) * fixed_se_proj),
        }
    with integrity.open_new(out) as f:
        json.dump(json.loads(json.dumps(res, default=lambda x: x.item() if hasattr(x, "item") else str(x))), f, indent=1)
    for k, r in res.items():
        if k == "gpt54_source":
            continue
        print(k, "published mean gap", round(r["published_mean_gap"], 2),
              "objective-level t CI", [round(x, 2) for x in r["objective_level_from_published"]["t_ci"]],
              "sign-flip p", round(r["objective_level_from_published"]["sign_flip_p"], 4),
              "MDE80 objective", round(r["objective_level_from_published"]["mde_80_power"], 2),
              "projected fixed SE", round(r["fixed_objective_se_projected"], 2))
        for o in data.DEV_SLICE:
            p = r["dev_slice"]["rules"]["paper"]
            print("  ", o, "gap", round(p["point"][o]["gap"], 2), "CI", [round(x, 2) for x in p["bootstrap"]["per_objective_ci"][o]],
                  "SE", round(p["bootstrap"]["per_objective_se"][o], 2), "pairs", r["dev_slice"]["pairing"][o])


if __name__ == "__main__":
    main()
