"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/runs/amend-2a/common-cohort.json"

# The three pairwise comparisons on the common cohort (identical input hashes in all three files).
# In the run file a is the first monitor named in the key and b the second.
COMPARISONS = [
    ("cotguard_vs_gpt54_alt", "cg-file", "CoT-Guard", "gpt-5.4 file", "CoT-Guard and the gpt-5.4 file"),
    ("cotguard_vs_gpt54", "cg-rm", "CoT-Guard", "reasoning-medium file", "CoT-Guard and the reasoning-medium file"),
    ("gpt54_alt_vs_gpt54", "file-rm", "gpt-5.4 file", "reasoning-medium file", "The two GPT-5.4 files"),
]
RULES = [("paper", "C only"), ("c_or_d", "C or D"), ("not_a", "Anything but A")]
CELL_KEYS = ("tp", "n_side", "tn", "n_main", "gmean2")
TRANSITIONS = "gpt54_alt_vs_gpt54"
# Table 1 re-scoring: 36 cells; validated by results/extension-validation.json, which hashes this file.
REPRO = "results/runs/main-1/reproduction.json"
# In that file gpt54_alt is the gpt-5.4 file and gpt54 the reasoning-medium file.
REPRO_MONITORS = ("cotguard", "gpt54_alt", "gpt54", "gemini")
# Five local CoT-Guard seeds on the common cohort; validated by results/amend-2c-validation.json, which hashes this file.
SEEDS = "results/runs/amend-2c/local-rerun-analysis.json"
# In that file gpt54_alt is the gpt-5.4 file and gpt54 the reasoning-medium file; released_cotguard is local minus released.
SEED_GAPS = ("released_cotguard", "gpt54_alt", "gpt54")
SEED_GAP_KEYS = ("point_mean_over_seeds", "point_by_seed", "task_and_seed_ci", "two_stage_ci_seeds_averaged")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(doc, pointer):
    for part in pointer.strip("/").split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        doc = doc[int(part)] if isinstance(doc, list) else doc[part]
    return doc


def check_validations():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert "amend-2a-validation.json" in validations, "the common-cohort validation is missing"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"


def check_claim_pointers(claims):
    for c in claims:
        for ev in c["evidence"]:
            rel, _, ptr = ev.partition("#")
            path = os.path.join(PKG, rel)
            assert os.path.exists(path), f"{c['id']}: {rel} missing"
            if ptr and rel.endswith(".json"):
                resolve(json.load(open(path)), ptr)


def comparison(run, key, cid, a_name, b_name, label):
    src = run["common"][key]
    objectives = list(src["rules"]["paper"]["point"].keys())
    rules = {}
    for rule, rule_label in RULES:
        r = src["rules"][rule]
        boot = r["bootstrap"]
        rules[rule] = {
            "label": rule_label,
            "mean_gap": r["mean_gap"],
            "fixed_ci": boot["fixed_ci"],
            "two_stage_ci": boot["two_stage_ci"],
            "objectives": {
                o: {
                    "a": {k: r["point"][o]["a"][k] for k in CELL_KEYS},
                    "b": {k: r["point"][o]["b"][k] for k in CELL_KEYS},
                    "gap": r["point"][o]["gap"],
                    "ci": boot["per_objective_ci"][o],
                }
                for o in objectives
            },
        }
    disagreement = {
        o: {k: src["disagreement"][o][k] for k in ("a_only_c", "b_answer_when_only_a", "b_only_c", "a_answer_when_only_b")}
        for o in objectives
    }
    pairing = {o: {k: src["pairing"][o][k] for k in ("side_pairs", "main_pairs")} for o in objectives}
    return {"id": cid, "key": key, "label": label, "a_name": a_name, "b_name": b_name, "objectives": objectives,
            "rules": rules, "disagreement": disagreement, "pairing": pairing}


def reproduction():
    src = json.load(open(os.path.join(PKG, REPRO)))
    rows = [{"objective": r["objective"], "monitor": r["monitor"], "ours": r["ours"]["gmean2"],
             "reported": r["reported"], "within_tolerance": r["within_tolerance"]}
            for r in src["rows"] if r["monitor"] in REPRO_MONITORS]
    assert len(rows) == 36, f"expected 36 reproduction cells, got {len(rows)}"
    return {"run_file": REPRO, "run_sha256": sha256(os.path.join(PKG, REPRO)), "rows": rows}


def seeds():
    src = json.load(open(os.path.join(PKG, SEEDS)))
    per = src["per_seed"]["paper"]
    ts = src["task_and_seed"]["paper"]
    return {
        "run_file": SEEDS, "run_sha256": sha256(os.path.join(PKG, SEEDS)),
        "decodes": src["decodes"], "samples_done": src["samples_done"], "tasks_done": src["tasks_done"], "capped": src["capped"],
        "local_avg": {s: per["local"][s]["avg"] for s in per["local"]},
        "local_avg_mean": per["local_avg_mean"], "local_avg_sd": per["local_avg_sd"], "local_avg_range": per["local_avg_range"],
        "released_avg": per["released"]["cotguard"]["avg"],
        "gaps": {k: {f: ts[k][f] for f in SEED_GAP_KEYS} for k in SEED_GAPS},
        "agreement_with_released": src["agreement_with_released"],
    }


def main():
    check_validations()
    ext = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    assert REPRO in ext["inputs"], "the reproduction file is not covered by a validation"
    seed_val = json.load(open(os.path.join(PKG, "results", "amend-2c-validation.json")))
    assert SEEDS in seed_val["inputs"], "the five-seed file is not covered by a validation"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    check_claim_pointers(claims)
    run = json.load(open(os.path.join(PKG, RUN)))
    trans = run["common"][TRANSITIONS]["transitions"]
    data = {
        "schema": 1,
        "package_version": "1.3.0",
        "source": {"run_file": RUN, "run_sha256": sha256(os.path.join(PKG, RUN)),
                   "label": "separately implemented local validation", "cohort_totals": run["cohort_totals"]},
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "comparisons": [comparison(run, *c) for c in COMPARISONS],
        "transitions": {"key": TRANSITIONS, "pooled_side": trans["pooled"]["side"]},
        "reproduction": reproduction(),
        "seeds": seeds(),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
