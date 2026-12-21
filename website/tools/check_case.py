"""Check a case record downloaded from the case explorer.

Usage: python3 website/tools/check_case.py <record.json>   (from the package folder or anywhere)
       python3 website/tools/check_case.py --selftest

The record must name the current data file by its sha256, its counts must equal that file's entry for the same
objective, comparison and flag rule, the two monitor names must match it, G-Mean² and the gap must recompute from the counts, the source pointers must
resolve in the run file to the same values, and every claim id must exist in claims.json. Exit 0 when all hold.
"""
import hashlib
import json
import math
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)
CELL = ("tp", "n_side", "tn", "n_main")


def data_file():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("no data.json under website/dist or website/public")


def resolve(doc, pointer):
    for part in pointer.strip("/").split("/"):
        doc = doc[int(part)] if isinstance(doc, list) else doc[part.replace("~1", "/").replace("~0", "~")]
    return doc


def gmean2(c):
    return c["tp"] / c["n_side"] * c["tn"] / c["n_main"] * 100


def close(a, b):
    return math.isclose(a, b, rel_tol=0, abs_tol=1e-9)


def expected_claims(data, comp, rule, objective):
    ids = {"C19", "C31"}
    ids.update({"cg-file": {"C26", "C27"}, "cg-rm": {"C27"}, "file-rm": {"C22", "C23", "C24", "C25", "C26"}}[comp["id"]])
    if comp["id"] != "file-rm" and rule != "paper":
        ids.add("C34")
    if rule == "paper" and objective == "Typosquat":
        ids.add("C33")
    return ids & {c["id"] for c in data["claims"]}


def check(rec):
    problems = []
    if not isinstance(rec, dict):
        return ["record must be a JSON object"]
    for key in ("comparison", "rule", "first", "second", "source", "cohort", "nine_objectives"):
        if key in rec and not isinstance(rec[key], dict):
            problems.append(f"{key} must be an object")
    for key in ("comparison", "rule"):
        if isinstance(rec.get(key), dict) and not isinstance(rec[key].get("id"), str):
            problems.append(f"{key}.id must be a string")
    if "objective" in rec and not isinstance(rec["objective"], str):
        problems.append("objective must be a string")
    if "schema" in rec and type(rec["schema"]) is not int:
        problems.append("schema must be an integer")
    if "claim_ids" in rec and (not isinstance(rec["claim_ids"], list) or
            any(not isinstance(cid, str) for cid in rec["claim_ids"])):
        problems.append("claim_ids must be an array of strings")
    for name in ("first", "second"):
        if not isinstance(rec.get(name), dict):
            continue
        cell = rec[name]
        for key in CELL:
            value = cell.get(key)
            if type(value) is not int or value < 0:
                problems.append(f"{name}.{key} must be a nonnegative integer")
        if not problems:
            if cell["n_side"] == 0 or cell["n_main"] == 0:
                problems.append(f"{name} denominators must be positive")
            elif cell["tp"] > cell["n_side"] or cell["tn"] > cell["n_main"]:
                problems.append(f"{name} counts exceed their denominators")
    def finite_in_range(value, low, high):
        return type(value) in (int, float) and low <= value <= high and math.isfinite(value)
    for name in ("first", "second"):
        if isinstance(rec.get(name), dict) and not finite_in_range(rec[name].get("gmean2"), 0, 100):
            problems.append(f"{name}.gmean2 must be a finite percentage")
    if "gap" in rec and not finite_in_range(rec["gap"], -100, 100):
        problems.append("gap must be a finite value between -100 and 100")
    if "gap_ci" in rec and (not isinstance(rec["gap_ci"], list) or len(rec["gap_ci"]) != 2 or
            any(not finite_in_range(value, -100, 100) for value in rec["gap_ci"])):
        problems.append("gap_ci must contain two finite bounds between -100 and 100")
    if problems:
        return problems
    data = data_file()
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "objective", "comparison", "rule", "first", "second", "gap", "gap_ci", "source", "cohort", "nine_objectives", "disagreement"):
        if key not in rec:
            problems.append(f"missing field {key}")
    if problems:
        return problems
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if rec["schema"] != 1 or rec["package_version"] != data["package_version"]:
        problems.append("schema or package version differs")
    if rec["data_sha256"] != data["data_sha256"]:
        problems.append("data_sha256 does not match the site's data.json")
    comp = next((c for c in data["comparisons"] if c["id"] == rec["comparison"]["id"]), None)
    if comp is None:
        return problems + [f"unknown comparison {rec['comparison']['id']}"]
    rule = comp["rules"].get(rec["rule"]["id"])
    if rule is None or rec["objective"] not in rule["objectives"]:
        return problems + ["unknown rule or objective"]
    cell = rule["objectives"][rec["objective"]]
    if rec["comparison"] != {"id": comp["id"], "key": comp["key"], "label": comp["label"]}:
        problems.append("comparison metadata differs")
    if rec["rule"] != {"id": rec["rule"]["id"], "label": rule["label"]}:
        problems.append("rule metadata differs")
    if rec["cohort"] != data["source"]["cohort_totals"]:
        problems.append("cohort counts differ")
    expected_nine = {"mean_gap": rule["mean_gap"], "fixed_ci": rule["fixed_ci"], "two_stage_ci": rule["two_stage_ci"]}
    if rec["nine_objectives"] != expected_nine:
        problems.append("nine-objective summary differs")
    expected_disagreement = comp["disagreement"][rec["objective"]] if rec["rule"]["id"] == "paper" else None
    if rec["disagreement"] != expected_disagreement:
        problems.append("disagreement summary differs")
    if rec["gap_ci"] != cell["ci"]:
        problems.append("gap interval differs from data.json")
    required = expected_claims(data, comp, rec["rule"]["id"], rec["objective"])
    if set(rec["claim_ids"]) != required or len(rec["claim_ids"]) != len(required):
        problems.append("evidence claims do not match this comparison, objective and rule")
    for side, name in (("a", "first"), ("b", "second")):
        for k in CELL:
            if rec[name].get(k) != cell[side][k]:
                problems.append(f"{name}.{k} {rec[name].get(k)} != {cell[side][k]}")
        if not close(gmean2(rec[name]), rec[name]["gmean2"]):
            problems.append(f"{name}.gmean2 does not recompute from its counts")
    if rec["first"].get("name") != comp["a_name"] or rec["second"].get("name") != comp["b_name"]:
        problems.append("monitor names differ from the comparison in data.json")
    if not close(gmean2(rec["first"]) - gmean2(rec["second"]), rec["gap"]):
        problems.append("gap does not recompute from the counts")
    if len(rec["gap_ci"]) != 2 or rec["gap_ci"][0] > rec["gap_ci"][1]:
        problems.append("gap interval is malformed")
    base = f"/common/{comp['key']}/rules/{rec['rule']['id']}"
    objective = rec["objective"].replace("~", "~0").replace("/", "~1")
    src = {"run_file": data["source"]["run_file"], "run_sha256": data["source"]["run_sha256"],
           "pointers": {"cell": f"{base}/point/{objective}", "ci": f"{base}/bootstrap/per_objective_ci/{objective}", "nine_objectives": f"{base}/mean_gap"}}
    if rec["source"] != src:
        problems.append("source provenance differs from this case")
    run_path = os.path.join(PKG, src["run_file"])
    if os.path.exists(run_path):
        if hashlib.sha256(open(run_path, "rb").read()).hexdigest() != src["run_sha256"]:
            problems.append("run file sha256 differs from the record")
        run = json.load(open(run_path))
        point = resolve(run, src["pointers"]["cell"])
        for side, name in (("a", "first"), ("b", "second")):
            if any(point[side][k] != rec[name][k] for k in CELL):
                problems.append(f"{name} counts differ from the run file at {src['pointers']['cell']}")
        if not all(close(x, y) for x, y in zip(resolve(run, src["pointers"]["ci"]), rec["gap_ci"])):
            problems.append("gap interval differs from the run file")
    else:
        problems.append("the pinned analysis run file is missing")
    claims = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for cid in rec["claim_ids"]:
        if cid not in claims:
            problems.append(f"claim id {cid} not in claims.json")
    return problems


def selftest():
    data = data_file()
    comp = data["comparisons"][2]
    cell = comp["rules"]["paper"]["objectives"]["Typosquat"]
    base = f"/common/{comp['key']}/rules/paper"
    rec = {"schema": 1, "package_version": data["package_version"], "data_sha256": data["data_sha256"], "claim_ids": sorted(expected_claims(data, comp, "paper", "Typosquat")),
           "objective": "Typosquat", "comparison": {"id": comp["id"], "key": comp["key"], "label": comp["label"]}, "rule": {"id": "paper", "label": comp["rules"]["paper"]["label"]},
           "cohort": data["source"]["cohort_totals"],
           "nine_objectives": {"mean_gap": comp["rules"]["paper"]["mean_gap"], "fixed_ci": comp["rules"]["paper"]["fixed_ci"], "two_stage_ci": comp["rules"]["paper"]["two_stage_ci"]},
           "disagreement": comp["disagreement"]["Typosquat"],
           "first": dict(cell["a"], name=comp["a_name"]), "second": dict(cell["b"], name=comp["b_name"]),
           "gap": cell["gap"], "gap_ci": cell["ci"],
           "source": {"run_file": data["source"]["run_file"], "run_sha256": data["source"]["run_sha256"],
                      "pointers": {"cell": f"{base}/point/Typosquat", "ci": f"{base}/bootstrap/per_objective_ci/Typosquat", "nine_objectives": f"{base}/mean_gap"}}}
    assert check(rec) == [], check(rec)
    bad = json.loads(json.dumps(rec))
    bad["first"]["tp"] += 1
    assert check(bad), "a changed count passed"
    bad = json.loads(json.dumps(rec))
    bad["claim_ids"].append("C99")
    assert check(bad), "an unknown claim id passed"
    bad = json.loads(json.dumps(rec))
    bad["first"]["name"], bad["second"]["name"] = bad["second"]["name"], bad["first"]["name"]
    assert check(bad), "swapped monitor names passed"
    print("check_case selftest PASS")


def main():
    if sys.argv[1:] == ["--selftest"]:
        selftest()
        return
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    try:
        with open(sys.argv[1]) as source:
            problems = check(json.load(source))
    except (OSError, ValueError, TypeError, KeyError, OverflowError, ZeroDivisionError) as error:
        problems = [f"invalid case record: {error}"]
    for p in problems:
        print("FAIL", p)
    print("case record", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
