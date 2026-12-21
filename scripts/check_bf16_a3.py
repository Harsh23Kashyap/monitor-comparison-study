"""AMENDMENT-3.md, change 2: independent check of the bfloat16 copy written by scripts/convert_bf16.py.

The sealed script accepts its copy only if every relative rounding error is at most 2^-9, but round-to-nearest into
bfloat16 (8 significant bits) has relative error up to 2^-8, so that check rejects a correct copy. This check uses
numpy only (no MLX) and reads the safetensors files directly. It passes only if both manifests match the files, the
copied files are byte-identical, config.json differs only in dtype and torch_dtype, every tensor keeps its name and
shape, and every bfloat16 value is the round-to-nearest-even of its float32 value. Float32 subnormal inputs may be a
zero of the same sign instead (the GPU flushes them); they are counted. NaN or infinite inputs fail the check.
Usage: environment/mlx/.venv/bin/python scripts/check_bf16_a3.py --run-id amend-3-bf16
"""
import argparse
import hashlib
import json
import os
import struct
import sys
import time

import numpy as np

from prt import integrity

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "models", "CoT-Guard-cot-guard-4b-rl-f2711e3")
SRC, DST = os.path.join(BASE, "fp32"), os.path.join(BASE, "bf16")
SEALS = ("results/freeze.json", "results/freeze-amend-2.json", "results/freeze-amend-3.json")
COPIED = ("generation_config.json", "model.safetensors.index.json", "tokenizer_config.json", "special_tokens_map.json",
          "added_tokens.json", "chat_template.jinja", "vocab.json", "merges.txt", "tokenizer.json")
CHUNK = 1 << 25
BOUND = 2.0 ** -8


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 22):
            h.update(block)
    return h.hexdigest()


def manifest(name):
    out = {}
    for line in open(os.path.join(PKG, "environment", name)):
        if line.strip() and not line.startswith("#"):
            digest, size, fname = line.split("  ")
            out[fname.strip()] = (digest, int(size))
    return out


def header(path):
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        head = json.loads(f.read(n))
    head.pop("__metadata__", None)
    return head, 8 + n


def values(path, start, info, dtype):
    a, b = info["data_offsets"]
    return np.memmap(path, dtype=dtype, mode="r", offset=start + a, shape=((b - a) // np.dtype(dtype).itemsize,))


def rne(u32):
    u = u32.astype(np.uint64)
    return ((u + 0x7FFF + ((u >> 16) & 1)) >> 16).astype(np.uint16)


def check():
    rep = {"problems": [], "tensors": 0, "values": 0, "zero_inputs": 0, "subnormal_inputs": 0, "subnormal_flushed": 0,
           "subnormal_bad": 0, "nonfinite_inputs": 0, "mismatched_normal_or_zero": 0, "max_rel_err_normal": 0.0}
    for man, folder in (("cotguard-model-fp32.sha256", SRC), ("cotguard-model-bf16.sha256", DST)):
        for fname, (digest, size) in manifest(man).items():
            p = os.path.join(folder, fname)
            if not os.path.exists(p) or os.path.getsize(p) != size or sha256(p) != digest:
                rep["problems"].append(f"{man}: {fname} does not match")
    for fname in COPIED:
        if sha256(os.path.join(SRC, fname)) != sha256(os.path.join(DST, fname)):
            rep["problems"].append(f"copied file differs: {fname}")
    c32, c16 = (json.load(open(os.path.join(d, "config.json"))) for d in (SRC, DST))
    changed = sorted(k for k in set(c32) | set(c16) if c32.get(k) != c16.get(k))
    rep["config_keys_changed"] = changed
    if set(changed) - {"dtype", "torch_dtype"} or c16.get("dtype") != "bfloat16":
        rep["problems"].append(f"config.json changes {changed}")
    shards = sorted(n for n in manifest("cotguard-model-fp32.sha256") if n.startswith("model-") and n.endswith(".safetensors"))
    rep["shards"] = shards
    for shard in shards:
        h32, s32 = header(os.path.join(SRC, shard))
        h16, s16 = header(os.path.join(DST, shard))
        if set(h32) != set(h16):
            rep["problems"].append(f"{shard}: tensor names differ")
        for k in sorted(set(h32) & set(h16)):
            i32, i16 = h32[k], h16[k]
            if i32["dtype"] != "F32" or i16["dtype"] != "BF16" or i32["shape"] != i16["shape"]:
                rep["problems"].append(f"{shard}: {k} dtype or shape")
                continue
            u_all = values(os.path.join(SRC, shard), s32, i32, np.uint32)
            v_all = values(os.path.join(DST, shard), s16, i16, np.uint16)
            if len(u_all) != len(v_all):
                rep["problems"].append(f"{shard}: {k} length")
                continue
            rep["tensors"] += 1
            rep["values"] += int(len(u_all))
            for s in range(0, len(u_all), CHUNK):
                u = np.asarray(u_all[s:s + CHUNK])
                v = np.asarray(v_all[s:s + CHUNK])
                exp = (u >> 23) & 0xFF
                mant = u & 0x7FFFFF
                nonfinite = exp == 0xFF
                zero = (exp == 0) & (mant == 0)
                sub = (exp == 0) & (mant != 0)
                exact = rne(u) == v
                strict = ~nonfinite & ~sub
                rep["nonfinite_inputs"] += int(nonfinite.sum())
                rep["zero_inputs"] += int(zero.sum())
                rep["subnormal_inputs"] += int(sub.sum())
                rep["mismatched_normal_or_zero"] += int((strict & ~exact).sum())
                flushed = sub & ~exact & ((v & 0x7FFF) == 0) & ((v >> 15) == (u >> 31))
                rep["subnormal_flushed"] += int(flushed.sum())
                rep["subnormal_bad"] += int((sub & ~exact & ~flushed).sum())
                normal = strict & ~zero
                if normal.any():
                    x = u[normal].view(np.float32).astype(np.float64)
                    y = (v[normal].astype(np.uint32) << 16).view(np.float32).astype(np.float64)
                    rep["max_rel_err_normal"] = max(rep["max_rel_err_normal"], float(np.max(np.abs(y - x) / np.abs(x))))
    index = json.load(open(os.path.join(SRC, "model.safetensors.index.json")))
    rep["index_tensors"] = len(index["weight_map"])
    rep["index_values"] = index["metadata"]["total_size"] // 4
    rep["bound"] = BOUND
    rep["passed"] = (not rep["problems"] and rep["nonfinite_inputs"] == 0 and rep["mismatched_normal_or_zero"] == 0
                     and rep["subnormal_bad"] == 0 and rep["max_rel_err_normal"] <= BOUND
                     and rep["tensors"] == rep["index_tensors"] and rep["values"] == rep["index_values"])
    return rep


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id")
    ap.add_argument("--part", action="store_true")
    a = ap.parse_args(argv)
    if a.part:
        print(json.dumps(check()))
        return
    changed = [c for s in SEALS for c in integrity.check_seal(PKG, s)]
    if changed:
        sys.exit("seal check failed: " + "; ".join(changed))
    out = os.path.join(PKG, "results", "runs", a.run_id)
    if os.path.exists(out):
        sys.exit(f"{out} exists; results are never overwritten, choose a new --run-id")
    os.makedirs(out)
    progress = os.path.join(out, "progress.jsonl")
    integrity.append_progress(progress, {"step": "check", "t": time.time()})
    rec = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--part"],
                                     os.path.join(out, "receipts", "check.json.gz"), cwd=PKG, timeout=7200)
    if rec["returncode"] != 0:
        integrity.append_progress(progress, {"step": "check crashed", "rc": rec["returncode"]})
        sys.exit("check crashed: " + rec["stderr"][-3000:])
    res = json.loads(rec["stdout"])
    with integrity.open_new(os.path.join(out, "check.json")) as f:
        json.dump(res, f, indent=1)
    integrity.append_progress(progress, {"step": "done", "passed": res["passed"], "seconds": rec["seconds"]})
    print(json.dumps({k: res[k] for k in ("passed", "tensors", "values", "max_rel_err_normal", "subnormal_inputs",
                                         "subnormal_flushed", "mismatched_normal_or_zero", "problems")}))
    sys.exit(0 if res["passed"] else 1)


if __name__ == "__main__":
    main()
