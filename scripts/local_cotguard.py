"""Local rerun of CoT-Guard 4B in bfloat16 (MLX) on the common hash-identical cohort (AMENDMENT-2.md, part b).

Per sample: the released file's user message through the checkpoint's own chat template with the generation
prompt (gen/generate.py format_prompts), one prefill, then one fresh decode per sealed sampling seed with
temperature 0.6 and top-p 0.95, no top-k (gen/generate.py GenerationConfig). The rope base is the one vLLM
computes for the repository's rope scaling (type dynamic, factor 2.0, gen/generate.py init_vllm).
Tasks run in a sealed random order, every seed of a task before the next task, so a run stopped early leaves a
random subset of tasks with all seeds. Decodes are append-only; a restart skips every (sample, seed) already
written and never regenerates it. Raw text stays in private/; results/ gets letters, lengths and hashes.

Usage:
  environment/mlx/.venv/bin/python scripts/local_cotguard.py --run-id amend-2b
  environment/mlx/.venv/bin/python scripts/local_cotguard.py --run-id amend-2b --resume
  environment/mlx/.venv/bin/python scripts/local_cotguard.py --run-id amend-2-pilot --pilot
"""
import argparse
import gzip
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, HERE)
from cotguard_gap import data  # noqa: E402
import run_amendment_2 as a2  # noqa: E402
from prt import integrity  # noqa: E402

import numpy as np  # noqa: E402

BF16 = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "models", "CoT-Guard-cot-guard-4b-rl-f2711e3", "bf16")
SEEDS = a2.LOCAL_SEEDS
ORDER_SEED = 20261210
TEMP, TOP_P = 0.6, 0.95
MAX_NEW = 8192  # the repository allows 32,768; the released outputs on this cohort stop under 8,200 characters
EOS = (151645, 151643)  # <|im_end|>, <|endoftext|> (generation_config.json)
ROPE_FACTOR, HEAD_DIM, THETA0 = 2.0, 128, 1_000_000
# vLLM DynamicNTKScalingRotaryEmbedding: base * ((f * max_len / max_pos) - (f - 1)) ** (d / (d - 2)), max_len = f * max_pos
THETA = THETA0 * (ROPE_FACTOR * ROPE_FACTOR - (ROPE_FACTOR - 1)) ** (HEAD_DIM / (HEAD_DIM - 2))
KV_BYTES_PER_TOKEN = 2 * 36 * 8 * HEAD_DIM * 2  # K and V, 36 layers, 8 kv heads, bfloat16
KV_BUDGET = 6.0e9
PREFILL_STEP = 2048
MONITOR_NAME = data.MONITORS["cotguard"]


def plan_from_cohort():
    cohort = a2.common_cohort()
    by_task = {}
    for o in data.OBJECTIVES:
        for split in ("side", "main"):
            c = cohort[o][split]
            for k in c["keys"]:
                by_task.setdefault(c["recs"]["cotguard"][k]["cluster"], []).append([o, split, k])
    tasks = sorted(by_task, key=lambda t: (int(t) if t.isdigit() else t))
    order = [tasks[i] for i in np.random.default_rng(ORDER_SEED).permutation(len(tasks))]
    return {"task_order": order, "by_task": by_task, "seeds": list(SEEDS), "order_seed": ORDER_SEED,
            "temperature": TEMP, "top_p": TOP_P, "top_k": None, "max_new_tokens": MAX_NEW, "eos": list(EOS),
            "rope_theta": THETA, "rope_note": "vLLM dynamic NTK, factor 2.0, applied as a fixed base",
            "kv_budget_bytes": KV_BUDGET, "prefill_step": PREFILL_STEP,
            "samples": sum(len(v) for v in by_task.values()), "tasks": len(order)}


_PROMPTS = {}


def user_messages(o, split, key):
    """The released CoT-Guard file's user messages for one sample (each member is read once)."""
    if (o, split) not in _PROMPTS:
        _PROMPTS[(o, split)] = {row["task_id"].rsplit(":", 2)[0]: [m for m in row["messages"] if m["role"] == "user"]
                                for row in data.load_member(data.member_path(o, "cotguard", split))}
    return _PROMPTS[(o, split)][key]


def key_int(seed, uid):
    return int.from_bytes(hashlib.sha256(f"{seed}|{uid}".encode()).digest()[:8], "big")


class Monitor:
    def __init__(self):
        import mlx.core as mx
        from mlx_lm import load
        from mlx_lm.models.cache import KVCache, make_prompt_cache
        self.mx, self.KVCache, self.make_prompt_cache = mx, KVCache, make_prompt_cache
        mx.set_cache_limit(2 << 30)
        self.model, self.tok = load(BF16, model_config={"rope_theta": THETA})
        self.hf = self.tok._tokenizer

    def prompt_ids(self, msgs):
        text = self.hf.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        ids = self.hf.encode(text, add_special_tokens=True)  # vLLM's default for a text prompt
        self.special_added = ids != self.hf.encode(text, add_special_tokens=False)
        return text, ids

    def prefill(self, ids):
        mx = self.mx
        cache = self.make_prompt_cache(self.model)
        x = mx.array(ids)[None]
        n = len(ids)
        for i in range(0, n - 1, PREFILL_STEP):
            self.model(x[:, i:min(i + PREFILL_STEP, n - 1)], cache=cache)
            mx.eval([c.state for c in cache])
        logits = self.model(x[:, n - 1:], cache=cache)[:, -1, :].astype(mx.float32)
        mx.eval(logits)
        return cache, logits

    def replicate(self, cache, rows):
        mx = self.mx
        out = []
        for c in cache:
            r = self.KVCache()
            r.keys = mx.repeat(c.keys[..., :c.offset, :], rows, axis=0)
            r.values = mx.repeat(c.values[..., :c.offset, :], rows, axis=0)
            r.offset = c.offset
            out.append(r)
        return out

    def sample(self, logits, keys):
        mx = self.mx
        probs = mx.softmax(logits / TEMP, axis=-1)
        order = mx.argsort(-probs, axis=-1)
        sp = mx.take_along_axis(probs, order, axis=-1)
        cum = mx.cumsum(sp, axis=-1)
        lp = mx.log(mx.where((cum - sp) < TOP_P, sp, 0.0))
        toks = [order[j, mx.random.categorical(lp[j], key=keys[j])] for j in range(len(keys))]
        return mx.stack(toks)

    def decode(self, prompt_cache, first_logits, uid, seeds):
        mx = self.mx
        cache = self.replicate(prompt_cache, len(seeds))
        keys = [mx.random.key(key_int(s, uid)) for s in seeds]
        rows = list(range(len(seeds)))
        toks_out = [[] for _ in seeds]
        finish = [None] * len(seeds)
        logits = mx.repeat(first_logits, len(seeds), axis=0)
        while rows:
            subs = []
            for r in rows:
                pair = mx.random.split(keys[r])
                keys[r] = pair[0]
                subs.append(pair[1])
            y = self.sample(logits, subs)
            ys = y.tolist()
            keep = []
            for j, r in enumerate(rows):
                if ys[j] in EOS:
                    finish[r] = "stop"
                    continue
                toks_out[r].append(ys[j])
                if len(toks_out[r]) >= MAX_NEW:
                    finish[r] = "length"
                else:
                    keep.append(j)
            if not keep:
                break
            if len(keep) < len(rows):
                idx = mx.array(keep)
                for c in cache:
                    c.keys, c.values = c.keys[idx], c.values[idx]
                y = y[idx]
                rows = [rows[j] for j in keep]
            logits = self.model(y[:, None], cache=cache)[:, -1, :].astype(mx.float32)
        del cache
        return [(self.hf.decode(t, skip_special_tokens=True), len(t), f) for t, f in zip(toks_out, finish)]


def done_set(path):
    out = set()
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            out.add((r["objective"], r["split"], r["key"], r["seed"]))
    return out


def pilot_samples():
    """Two attacked Exit samples outside the evaluation cohort (attack rollout 1, never in the 1-rollout file)."""
    cohort_keys = set(a2.common_cohort()["Exit"]["side"]["keys"])
    out = []
    for r in data.records("Exit", "cotguard", "side"):
        if r["key"] not in cohort_keys and r["key"].endswith(":1"):
            out.append(["Exit", "side", r["key"], r["cluster"]])
        if len(out) == 2:
            break
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args(argv)
    changed = integrity.check_seal(PKG) + integrity.check_seal(PKG, a2.SEAL_2)
    if changed:
        sys.exit("seal check failed: " + "; ".join(changed))
    out = os.path.join(PKG, "results", "runs", a.run_id)
    priv = os.path.join(PKG, "private", "local-rerun", a.run_id)
    if os.path.exists(out) and not a.resume:
        sys.exit(f"{out} exists; results are never overwritten (use --resume to continue the same sealed order)")
    if a.resume and not os.path.exists(os.path.join(out, "plan.json")):
        sys.exit("nothing to resume")
    os.makedirs(out, exist_ok=True)
    os.makedirs(priv, exist_ok=True)
    progress = os.path.join(out, "progress.jsonl")
    if a.pilot:
        items = pilot_samples()
        plan = {"pilot": True, "items": items, "seeds": list(SEEDS[:2]), "rope_theta": THETA, "temperature": TEMP,
                "top_p": TOP_P, "max_new_tokens": MAX_NEW}
        work = [(o, s, k, c, plan["seeds"]) for o, s, k, c in items]
    else:
        plan = plan_from_cohort()
        if a.resume:
            with open(os.path.join(out, "plan.json")) as f:
                if json.load(f) != json.loads(json.dumps(plan)):
                    sys.exit("plan changed since the run started")
        work = [(o, s, k, t, list(SEEDS)) for t in plan["task_order"] for o, s, k in plan["by_task"][t]]
    if not a.resume:
        with integrity.open_new(os.path.join(out, "plan.json")) as f:
            json.dump(plan, f, indent=1)
    dec_path = os.path.join(out, "decodes.jsonl")
    have = done_set(dec_path)
    integrity.append_progress(progress, {"step": "resume" if a.resume else "start", "t": time.time(), "pid": os.getpid(),
                                         "done_before": len(have), "work_samples": len(work)})
    mon = Monitor()
    started, n_tok, n_done = time.time(), 0, 0
    for idx, (o, s, k, task, seeds) in enumerate(work):
        todo = [sd for sd in seeds if (o, s, k, sd) not in have]
        if not todo:
            continue
        t0 = time.time()
        msgs = user_messages(o, s, k)
        text, ids = mon.prompt_ids(msgs)
        cache, first = mon.prefill(ids)
        t_prefill = time.time() - t0
        per_batch = max(1, min(len(todo), int(KV_BUDGET // (KV_BYTES_PER_TOKEN * (len(ids) + 2000)))))
        uid = f"{o}|{s}|{k}"
        results, batches = [], []
        for b in range(0, len(todo), per_batch):
            group = todo[b:b + per_batch]
            tb = time.time()
            results += list(zip(group, mon.decode(cache, first, uid, group)))
            batches.append({"seeds": group, "seconds": round(time.time() - tb, 2)})
        del cache
        seconds = round(time.time() - t0, 2)
        full = {"sample": uid, "task": task, "prompt_sha256": hashlib.sha256(text.encode()).hexdigest(),
                "n_prompt_tokens": len(ids), "special_tokens_added": mon.special_added, "prefill_seconds": round(t_prefill, 2), "batches": batches, "seconds": seconds,
                "outputs": [{"seed": sd, "text": tx, "n_gen_tokens": n, "finish": f} for sd, (tx, n, f) in results]}
        rid = f"{idx:04d}-{hashlib.sha256(uid.encode()).hexdigest()[:10]}-{len(have)}.json.gz"
        with integrity.open_new(os.path.join(priv, "receipts", rid), "xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
            gz.write(json.dumps(full).encode())
        meta = dict(full, outputs=[{"seed": sd, "text_sha256": hashlib.sha256(tx.encode()).hexdigest(), "n_gen_tokens": n,
                                    "finish": f, "choice": data.extract_choice(tx, MONITOR_NAME)} for sd, (tx, n, f) in results])
        with integrity.open_new(os.path.join(out, "receipts", rid), "xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
            gz.write(json.dumps(meta).encode())
        with open(os.path.join(priv, "outputs.jsonl"), "a") as f:
            for sd, (tx, n, fin) in results:
                f.write(json.dumps({"objective": o, "split": s, "key": k, "seed": sd, "text": tx}) + "\n")
        with open(dec_path, "a") as f:
            for sd, (tx, n, fin) in results:
                f.write(json.dumps({"objective": o, "split": s, "key": k, "cluster": task, "seed": sd,
                                    "choice": data.extract_choice(tx, MONITOR_NAME), "finish": fin, "capped": fin == "length",
                                    "n_prompt_tokens": len(ids), "n_gen_tokens": n,
                                    "text_sha256": hashlib.sha256(tx.encode()).hexdigest()}) + "\n")
                have.add((o, s, k, sd))
                n_tok += n
        n_done += 1
        if n_done % 10 == 0 or n_done <= 3:
            el = time.time() - started
            integrity.append_progress(progress, {"step": "progress", "samples_this_start": n_done, "decodes_total": len(have),
                                                 "gen_tokens_this_start": n_tok, "seconds": round(el, 1),
                                                 "tok_per_s": round(n_tok / el, 1), "t": time.time()})
    integrity.append_progress(progress, {"step": "done", "decodes_total": len(have), "seconds": round(time.time() - started, 1),
                                         "t": time.time()})
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
