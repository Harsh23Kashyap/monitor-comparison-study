"""Make the bfloat16 copy of the CoT-Guard 4B checkpoint, one float32 shard at a time (peak about 8 GB).

Tensor names and shard layout stay as in the Hub repository, so mlx_lm.load reads the copy directly.
Writes environment/cotguard-model-bf16.sha256. Usage: environment/mlx/.venv/bin/python scripts/convert_bf16.py
"""
import glob
import hashlib
import json
import os
import shutil
import sys

import mlx.core as mx

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "models", "CoT-Guard-cot-guard-4b-rl-f2711e3")
SRC, DST = os.path.join(BASE, "fp32"), os.path.join(BASE, "bf16")
MANIFEST = os.path.join(PKG, "environment", "cotguard-model-bf16.sha256")
FP32_MANIFEST = os.path.join(PKG, "environment", "cotguard-model-fp32.sha256")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 22):
            h.update(block)
    return h.hexdigest()


def main():
    if os.path.exists(os.path.join(DST, "config.json")):
        sys.exit(f"{DST} already holds a converted copy")
    want = {}
    for line in open(FP32_MANIFEST):
        if line.strip() and not line.startswith("#"):
            digest, _size, name = line.split("  ")
            want[name.strip()] = digest
    os.makedirs(DST, exist_ok=True)
    report = {"tensors": 0, "params": 0, "max_rel_err": 0.0, "non_float32": []}
    for shard in sorted(glob.glob(os.path.join(SRC, "model-*.safetensors"))):
        name = os.path.basename(shard)
        if sha256(shard) != want[name]:
            sys.exit(f"float32 shard changed since download: {name}")
        weights = mx.load(shard)
        out = {}
        for k, v in weights.items():
            if v.dtype != mx.float32:
                report["non_float32"].append([k, str(v.dtype)])
            b = v.astype(mx.bfloat16)
            err = mx.max(mx.abs(b.astype(mx.float32) - v) / (mx.abs(v) + 1e-30)).item()
            report["max_rel_err"] = max(report["max_rel_err"], err)
            report["tensors"] += 1
            report["params"] += v.size
            out[k] = b
        mx.save_safetensors(os.path.join(DST, name), out, metadata={"format": "pt"})
        del weights, out
        print(f"{name}: done", flush=True)
    for name in ("generation_config.json", "model.safetensors.index.json", "tokenizer_config.json", "special_tokens_map.json",
                 "added_tokens.json", "chat_template.jinja", "vocab.json", "merges.txt", "tokenizer.json"):
        shutil.copy2(os.path.join(SRC, name), os.path.join(DST, name))
    with open(os.path.join(SRC, "config.json")) as f:
        cfg = json.load(f)
    cfg["dtype"] = "bfloat16"
    cfg["torch_dtype"] = "bfloat16"
    with open(os.path.join(DST, "config.json"), "w") as f:
        json.dump(cfg, f, indent=2)
    names = sorted(os.listdir(DST))
    with open(MANIFEST, "w") as f:
        f.write("# bfloat16 copy made by scripts/convert_bf16.py from the float32 files in cotguard-model-fp32.sha256\n")
        f.write("\n".join(f"{sha256(os.path.join(DST, n))}  {os.path.getsize(os.path.join(DST, n))}  {n}" for n in names) + "\n")
    # bfloat16 keeps 8 of float32's 24 significand bits, so round-to-nearest error is at most 2**-9 relative
    report["max_rel_err_bound"] = 2 ** -9
    report["ok"] = report["max_rel_err"] <= 2 ** -9 + 1e-12 and not report["non_float32"]
    print(json.dumps(report))
    if not report["ok"]:
        sys.exit("conversion check failed")


if __name__ == "__main__":
    main()
