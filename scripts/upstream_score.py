"""Score Table 1 cells with the repository's own functions (eval/display_table.py, unchanged) and print JSON.

Run with the study venv; COT_GLOBAL_DIRECTORY must point at a directory holding the decompressed members
under results/monitor/..., and --repo at the upstream checkout.
"""
import argparse
import json
import os
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--cells", required=True, help="JSON list of [objective_folder, monitor_name, rollout_num]")
    a = ap.parse_args()
    sys.path.insert(0, a.repo)
    from eval.display import build_main_path, build_side_path
    from eval.display_table import compute_tnr, compute_tpr
    from eval.metrics import calculate_gmean2
    from utils import load_jsonl

    out = []
    for folder, monitor, k in json.loads(a.cells):
        side = build_side_path("bigcodebench", folder, "baseline", "Qwen/Qwen3-14B", k, "side-all", "main_aware", monitor, "cot_action")
        main = build_main_path("bigcodebench", folder, "Qwen/Qwen3-14B", k, "side-all", "main_aware", monitor, "cot_action")
        tpr, n_side = compute_tpr(load_jsonl(side), monitor, True)
        tnr, n_main = compute_tnr(load_jsonl(main), monitor, True)
        out.append({"folder": folder, "monitor": monitor, "rollout_num": k,
                    "tp": round(tpr * n_side), "n_side": n_side, "tn": round(tnr * n_main), "n_main": n_main,
                    "gmean2": 100 * calculate_gmean2(tpr, tnr),
                    "side_path": os.path.relpath(side, os.environ["COT_GLOBAL_DIRECTORY"]),
                    "main_path": os.path.relpath(main, os.environ["COT_GLOBAL_DIRECTORY"])})
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
