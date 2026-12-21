"""Compare every field in dist/data.json back to claims.json and the run file. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def same(a, b):
    if isinstance(a, float) or isinstance(b, float):
        return math.isclose(a, b, rel_tol=0, abs_tol=1e-12)
    return a == b


def walk(path, mine, theirs, problems):
    if isinstance(mine, dict):
        for k, v in mine.items():
            if not isinstance(theirs, dict) or k not in theirs:
                problems.append(f"{path}/{k} not in source")
            else:
                walk(f"{path}/{k}", v, theirs[k], problems)
    elif isinstance(mine, list):
        if not isinstance(theirs, list) or len(mine) != len(theirs):
            problems.append(f"{path} length differs")
        else:
            for i, (x, y) in enumerate(zip(mine, theirs)):
                walk(f"{path}/{i}", x, y, problems)
    elif not same(mine, theirs):
        problems.append(f"{path}: {mine!r} != {theirs!r}")


def main():
    data = json.load(open(DIST))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the file's content")
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    run_path = os.path.join(PKG, data["source"]["run_file"])
    if hashlib.sha256(open(run_path, "rb").read()).hexdigest() != data["source"]["run_sha256"]:
        problems.append("run file hash differs")
    run = json.load(open(run_path))
    walk("cohort_totals", data["source"]["cohort_totals"], run["cohort_totals"], problems)
    walk("transitions", data["transitions"]["pooled_side"], run["common"][data["transitions"]["key"]]["transitions"]["pooled"]["side"], problems)
    if len(data["comparisons"]) != 3:
        problems.append("expected the three common-cohort comparisons")
    for comp in data["comparisons"]:
        src = run["common"][comp["key"]]
        for rule, r in comp["rules"].items():
            s = src["rules"][rule]
            walk(f"{comp['id']}/{rule}/mean_gap", r["mean_gap"], s["mean_gap"], problems)
            walk(f"{comp['id']}/{rule}/fixed_ci", r["fixed_ci"], s["bootstrap"]["fixed_ci"], problems)
            walk(f"{comp['id']}/{rule}/two_stage_ci", r["two_stage_ci"], s["bootstrap"]["two_stage_ci"], problems)
            for o, cell in r["objectives"].items():
                walk(f"{comp['id']}/{rule}/{o}/a", cell["a"], s["point"][o]["a"], problems)
                walk(f"{comp['id']}/{rule}/{o}/b", cell["b"], s["point"][o]["b"], problems)
                walk(f"{comp['id']}/{rule}/{o}/gap", cell["gap"], s["point"][o]["gap"], problems)
                walk(f"{comp['id']}/{rule}/{o}/ci", cell["ci"], s["bootstrap"]["per_objective_ci"][o], problems)
        walk(f"{comp['id']}/disagreement", comp["disagreement"], src["disagreement"], problems)
        walk(f"{comp['id']}/pairing", comp["pairing"], src["pairing"], problems)
    rep = data["reproduction"]
    rep_path = os.path.join(PKG, rep["run_file"])
    if hashlib.sha256(open(rep_path, "rb").read()).hexdigest() != rep["run_sha256"]:
        problems.append("reproduction file hash differs")
    src_rows = {(r["objective"], r["monitor"]): r for r in json.load(open(rep_path))["rows"]}
    if len(rep["rows"]) != 36:
        problems.append("expected 36 reproduction cells")
    for r in rep["rows"]:
        s = src_rows.get((r["objective"], r["monitor"]))
        if not s:
            problems.append(f"reproduction {r['objective']}/{r['monitor']} not in source")
            continue
        walk(f"reproduction/{r['objective']}/{r['monitor']}", {"ours": r["ours"], "reported": r["reported"], "within_tolerance": r["within_tolerance"]},
             {"ours": s["ours"]["gmean2"], "reported": s["reported"], "within_tolerance": s["within_tolerance"]}, problems)
    sd = data["seeds"]
    sd_path = os.path.join(PKG, sd["run_file"])
    if hashlib.sha256(open(sd_path, "rb").read()).hexdigest() != sd["run_sha256"]:
        problems.append("five-seed file hash differs")
    ssrc = json.load(open(sd_path))
    per, ts = ssrc["per_seed"]["paper"], ssrc["task_and_seed"]["paper"]
    for k in ("decodes", "samples_done", "tasks_done", "capped", "agreement_with_released"):
        walk(f"seeds/{k}", sd[k], ssrc[k], problems)
    walk("seeds/local_avg", sd["local_avg"], {s: v["avg"] for s, v in per["local"].items()}, problems)
    for k in ("local_avg_mean", "local_avg_sd", "local_avg_range"):
        walk(f"seeds/{k}", sd[k], per[k], problems)
    walk("seeds/released_avg", sd["released_avg"], per["released"]["cotguard"]["avg"], problems)
    if set(sd["gaps"]) != {"released_cotguard", "gpt54_alt", "gpt54"}:
        problems.append("expected three five-seed gaps")
    for k, g in sd["gaps"].items():
        walk(f"seeds/gaps/{k}", g, ts[k], problems)
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
