"""Compare a clean rerun with the sealed run under PROTOCOL.md, Rerun tolerance.

Counts (integers and booleans) and strings must be identical; floats within 1e-9. Excluded: wall-clock fields
(progress.jsonl timestamps and seconds; receipt seconds and stderr). Receipt stdout is parsed as JSON and compared
with the same rule. Also checks that every member decompressed afresh for the upstream scorer hashes to the manifest.

Usage: python validate/compare_rerun.py --old main-1 --new rerun-1 --old amend-1 --new rerun-amend-1 --plain-check
"""
import argparse
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(PKG, "results", "runs")
PLAIN = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "cotguard-results-1LIALLWz", "plain")
TOL = 1e-9


def diff(a, b, path, out, fields):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append({"path": f"{path}/{k}", "old": a.get(k, "<missing>"), "new": b.get(k, "<missing>")})
            else:
                diff(a[k], b[k], f"{path}/{k}", out, fields)
        return
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append({"path": path, "old": f"len {len(a)}", "new": f"len {len(b)}"})
            return
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", out, fields)
        return
    fields.append(path)
    if isinstance(a, float) or isinstance(b, float):
        if isinstance(a, bool) or isinstance(b, bool) or not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
            out.append({"path": path, "old": a, "new": b})
        elif math.isnan(a) and math.isnan(b):
            return
        elif abs(a - b) > TOL:
            out.append({"path": path, "old": a, "new": b, "abs_diff": abs(a - b)})
        return
    if a != b:
        out.append({"path": path, "old": a, "new": b})


def load(path):
    if path.endswith(".json.gz"):
        rec = json.load(gzip.open(path, "rt"))
        out = {"returncode": rec.get("returncode"), "timed_out": rec.get("timed_out")}
        stdout = rec.get("stdout", "")
        start = min([i for i in (stdout.find("["), stdout.find("{")) if i >= 0], default=-1)
        out["stdout"] = json.loads(stdout[start:]) if start >= 0 else stdout
        return out
    if path.endswith(".jsonl"):
        return [{k: v for k, v in json.loads(line).items() if k not in ("t", "seconds")} for line in open(path) if line.strip()]
    with open(path) as f:
        return json.load(f)


def compare_dirs(old, new):
    diffs, fields, files = [], [], []
    for root, _, names in os.walk(os.path.join(RUNS, old)):
        for n in sorted(names):
            rel = os.path.relpath(os.path.join(root, n), os.path.join(RUNS, old))
            other = os.path.join(RUNS, new, rel)
            if not os.path.exists(other):
                diffs.append({"path": f"{new}/{rel}", "old": "present", "new": "<missing>"})
                continue
            files.append(rel)
            diff(load(os.path.join(root, n)), load(other), f"{old}~{new}:{rel}", diffs, fields)
    return diffs, fields, files


def plain_check():
    want = {}
    for name in ("inputs.sha256", "inputs-alt-gpt54.sha256"):
        for line in open(os.path.join(PKG, "environment", name)):
            if line.strip() and not line.startswith("#"):
                digest, _s, _c, path = line.split("  ")
                want[path.strip()] = digest
    present = bad = 0
    for path, digest in want.items():
        p = os.path.join(PLAIN, path)
        if os.path.exists(p):
            present += 1
            h = hashlib.sha256()
            with open(p, "rb") as f:
                while block := f.read(1 << 20):
                    h.update(block)
            bad += h.hexdigest() != digest
    return present, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old", action="append", required=True)
    ap.add_argument("--new", action="append", required=True)
    ap.add_argument("--plain-check", action="store_true")
    a = ap.parse_args()
    report = {"pairs": [], "differences": [], "n_fields": 0}
    for old, new in zip(a.old, a.new):
        d, f, files = compare_dirs(old, new)
        report["pairs"].append({"old": old, "new": new, "files": files, "fields": len(f), "differences": len(d)})
        report["differences"] += d
        report["n_fields"] += len(f)
    if a.plain_check:
        present, bad = plain_check()
        report["plain_members_present"], report["plain_members_bad_hash"] = present, bad
    json.dump(report, sys.stdout, indent=1, default=str)


if __name__ == "__main__":
    main()
