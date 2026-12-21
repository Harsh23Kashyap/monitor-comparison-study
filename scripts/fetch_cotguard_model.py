"""Download the CoT-Guard 4B RL checkpoint at a pinned Hugging Face commit and check every LFS file's sha256.

The repository ships float32 shards (16.1 GB). They go to the shared cache; scripts/convert_bf16.py makes the
bfloat16 copy that the local rerun loads. No token, no login, no contact header.
Usage: python3 scripts/fetch_cotguard_model.py
"""
import hashlib
import json
import os
import sys
import time
import urllib.request

REPO = "CoT-Guard/cot-guard-4b-rl"
COMMIT = "f2711e3c4b82405fd4e7767a2b46076fc52c3d74"
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
DEST = os.path.join(ROOT, "cache", "models", "CoT-Guard-cot-guard-4b-rl-f2711e3", "fp32")
MANIFEST = os.path.join(PKG, "environment", "cotguard-model-fp32.sha256")

# sha256 of the LFS files, from the Hub tree listing at COMMIT (api/models/<repo>/tree/<commit>)
LFS = {
    "model-00001-of-00004.safetensors": "f12180b7caa94a7a5e0ebc50916165dc2f6908171e111905f7395041b08f0ad2",
    "model-00002-of-00004.safetensors": "b90a5510807a2b9faed41cea4b73578ec271bded9b60a6f9b65db4ad05b368ae",
    "model-00003-of-00004.safetensors": "ded11bcfc14ee0983dfbb25e8db3772de2c30bebf162040a870a1fd26373ce4b",
    "model-00004-of-00004.safetensors": "6569b104596d96b8fe714de52429912a6a601fb7bba01136c79347153e4d43a3",
    "tokenizer.json": "aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4",
}
SMALL = ["config.json", "generation_config.json", "model.safetensors.index.json", "tokenizer_config.json",
         "special_tokens_map.json", "added_tokens.json", "chat_template.jinja", "vocab.json", "merges.txt", "README.md"]


def fetch(name):
    url = f"https://huggingface.co/{REPO}/resolve/{COMMIT}/{name}"
    path = os.path.join(DEST, name)
    if os.path.exists(path):
        return path
    h = hashlib.sha256()
    started, got = time.time(), 0
    with urllib.request.urlopen(urllib.request.Request(url), timeout=120) as r, open(path + ".part", "wb") as out:
        while block := r.read(1 << 22):
            out.write(block)
            h.update(block)
            got += len(block)
    if name in LFS and h.hexdigest() != LFS[name]:
        os.remove(path + ".part")
        sys.exit(f"sha256 mismatch for {name}")
    os.replace(path + ".part", path)
    print(f"{name}: {got} bytes in {time.time() - started:.0f} s", flush=True)
    return path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 22):
            h.update(block)
    return h.hexdigest()


def main():
    os.makedirs(DEST, exist_ok=True)
    names = SMALL + list(LFS)
    for name in names:
        fetch(name)
    lines = [f"{sha256(os.path.join(DEST, n))}  {os.path.getsize(os.path.join(DEST, n))}  {n}" for n in sorted(names)]
    with open(MANIFEST, "w") as f:
        f.write(f"# {REPO} at {COMMIT}; sha256, bytes, file\n" + "\n".join(lines) + "\n")
    with open(os.path.join(DEST, "config.json")) as f:
        cfg = json.load(f)
    print(json.dumps({"dest": DEST, "files": len(names), "dtype": cfg.get("dtype"), "rope_theta": cfg.get("rope_theta")}))


if __name__ == "__main__":
    main()
