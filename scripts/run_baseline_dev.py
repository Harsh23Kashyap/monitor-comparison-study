"""Development-slice baseline (Exit, Permissions): replay Table 1 cells with both scorers. Runs before the seal."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from cotguard_gap import data, replay  # noqa: E402
from prt import integrity  # noqa: E402


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="baseline-dev")
    ap.add_argument("--objectives", default=",".join(data.DEV_SLICE))
    ap.add_argument("--monitors", default=",".join(data.MONITORS))
    a = ap.parse_args()
    out = os.path.join(data.PKG, "results", a.out)
    if os.path.exists(os.path.join(out, "baseline.json")):
        sys.exit(f"{out}/baseline.json exists; a new attempt needs a new directory")
    objectives = a.objectives.split(",")
    assert set(objectives) <= set(data.DEV_SLICE), "the baseline runs on the development slice only"
    os.makedirs(out, exist_ok=True)
    result = replay.replay(objectives, out, tuple(a.monitors.split(",")))
    with integrity.open_new(os.path.join(out, "baseline.json")) as f:
        json.dump(result, f, indent=1)
    for r in result["rows"]:
        print(f"{r['objective']:12s} {r['monitor']:9s} ours {r['ours']['gmean2']:7.3f} upstream {r['upstream']['gmean2']:7.3f} "
              f"reported {r['reported']:6.2f} TP {r['ours']['tp']}/{r['ours']['n_side']} TN {r['ours']['tn']}/{r['ours']['n_main']} "
              f"agree {r['scorers_agree']} within {r['within_tolerance']}")


if __name__ == "__main__":
    main()
