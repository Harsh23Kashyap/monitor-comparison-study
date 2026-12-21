"""Sealed run: full Table 1 replay (9 objectives) and the paired gap extension.

Refuses to start if the seal in results/freeze.json does not match, and refuses to write into an existing run directory.
Usage: python scripts/run_extension.py --run-id main-1
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from cotguard_gap import analysis, data, replay  # noqa: E402
from cotguard_gap.score import cell  # noqa: E402
from prt import integrity  # noqa: E402


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if hasattr(x, "item"):
        return x.item()
    return x


def verify_inputs(pkg):
    """Every member the run reads must match environment/inputs.sha256 (written by scripts/fetch_members.py)."""
    import gzip
    import hashlib
    want = {}
    for manifest in ("inputs.sha256", "inputs-alt-gpt54.sha256"):
        path = os.path.join(pkg, "environment", manifest)
        if not os.path.exists(path):
            sys.exit(f"environment/{manifest} missing: run scripts/fetch_members.py first (see environment/README.md)")
        with open(path) as f:
            for line in f:
                if line.strip() and not line.startswith("#"):
                    digest, _size, _crc, name = line.split("  ")
                    want[name.strip()] = digest
    bad = []
    for name, digest in want.items():
        h = hashlib.sha256()
        with gzip.open(os.path.join(data.CACHE, name + ".gz"), "rb") as g:
            while block := g.read(1 << 20):
                h.update(block)
        if h.hexdigest() != digest:
            bad.append(name)
    if bad:
        sys.exit("input hash mismatch: " + ", ".join(bad))
    return len(want)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--pkg", default=data.PKG)
    a = ap.parse_args(argv)
    changed = integrity.check_seal(a.pkg)
    if changed:
        sys.exit("seal check failed: " + "; ".join(changed))
    out = os.path.join(a.pkg, "results", "runs", a.run_id)
    if os.path.exists(out):
        sys.exit(f"{out} exists; results are never overwritten, choose a new --run-id")
    n_inputs = verify_inputs(a.pkg)
    os.makedirs(out)
    progress = os.path.join(out, "progress.jsonl")
    started = time.time()
    objectives = list(data.OBJECTIVES)

    integrity.append_progress(progress, {"step": "inputs verified", "members": n_inputs, "t": time.time()})
    integrity.append_progress(progress, {"step": "replay", "t": time.time()})
    rep = replay.replay(objectives, out)
    source = replay.gpt54_source(rep["rows"])
    rep["gpt54_source"] = source
    for m in data.ALL_MONITORS:
        cells = [r["ours"]["gmean2"] for r in rep["rows"] if r["monitor"] == m]
        avg = sum(cells) / len(cells)
        rep.setdefault("averages", {})[m] = {"ours": avg, "reported": replay.REPORTED[m]["AVG"],
                                             "within_tolerance": abs(avg - replay.REPORTED[m]["AVG"]) <= replay.TOLERANCE}
    matched = [r["ours"]["gmean2"] for r in rep["rows"] if r["monitor"] == source[r["objective"]]["source"]]
    rep["averages"]["gpt54_matched"] = {"ours": sum(matched) / len(matched), "reported": replay.REPORTED["gpt54"]["AVG"],
                                        "within_tolerance": abs(sum(matched) / len(matched) - replay.REPORTED["gpt54"]["AVG"]) <= replay.TOLERANCE}
    alt_main = "results/monitor/bigcodebench.longlines.no_side_task/Qwen3-14B--5/main-all.gemini-3-flash-preview.main_aware.cot_action.jsonl"
    rep["sensitivity_gemini_longlines_main_from_5"] = cell(
        [r["choice"] for r in data.records("LongLines", "gemini", "side")],
        [r["choice"] for r in data.records("LongLines", "gemini", "main", member=alt_main)])
    with integrity.open_new(os.path.join(out, "reproduction.json")) as f:
        json.dump(jsonable(rep), f, indent=1)

    results = {}
    matched = {o: v["source"] for o, v in source.items()}
    for name, other in (("cotguard_vs_gpt54_matched", matched), ("cotguard_vs_gpt54_reasoning_medium", "gpt54"),
                        ("cotguard_vs_gpt54_alt", "gpt54_alt"), ("cotguard_vs_gemini", "gemini")):
        integrity.append_progress(progress, {"step": name, "t": time.time()})
        results[name] = analysis.compare(objectives, "cotguard", other)
    with integrity.open_new(os.path.join(out, "extension.json")) as f:
        json.dump(jsonable(results), f, indent=1)
    integrity.append_progress(progress, {"step": "done", "seconds": round(time.time() - started, 1)})
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
