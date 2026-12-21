"""Mechanics check for scripts/local_cotguard.py on a small cached model (no cohort data is read).

In float32, batched decoding of several seeds from one shared prefill must give the same tokens as decoding each
seed alone, also when rows stop at different steps and are dropped from the batch; chunked prefill must match
one-shot prefill; the shared prompt cache must be left unchanged. In bfloat16 the batch size changes rounding,
so the same comparison is reported, not required.
Run: environment/mlx/.venv/bin/python tests/test_local_decode.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "scripts"))
import local_cotguard as lc  # noqa: E402

SMALL = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "models", "smollm2-135m-instruct-12fd25f")
SEEDS = [101, 102, 103, 104, 105]


def check(mon, mx):
    ids = mon.hf.encode("Write three short sentences about rivers, then stop.")
    lc.PREFILL_STEP = 4
    cache, first = mon.prefill(ids)
    lc.PREFILL_STEP = 4096
    _, first_b = mon.prefill(ids)
    before = [mx.array(c.keys[..., :c.offset, :]) for c in cache]
    batched = mon.decode(cache, first, "test-sample", SEEDS)
    alone = [mon.decode(cache, first, "test-sample", [s])[0] for s in SEEDS]
    return {"prefill_max_abs_diff": mx.max(mx.abs(first - first_b)).item(),
            "prompt_cache_unchanged": all(mx.array_equal(b, c.keys[..., :c.offset, :]).item() for b, c in zip(before, cache)),
            "batched_equals_alone": [b[0] == a[0] for b, a in zip(batched, alone)],
            "lengths": [b[1] for b in batched], "distinct_texts": len({b[0] for b in batched})}


def main():
    import mlx.core as mx
    lc.BF16, lc.THETA, lc.MAX_NEW = SMALL, 100000, 48
    mon = lc.Monitor()
    period = mon.hf.encode(".")[-1]  # stop on a frequent token too, so rows finish at different steps
    lc.EOS = (period, mon.hf.eos_token_id)
    bf16 = check(mon, mx)
    mon.model.set_dtype(mx.float32)
    f32 = check(mon, mx)
    print(json.dumps({"bfloat16": bf16, "float32": f32}))
    ok = (f32["prompt_cache_unchanged"] and bf16["prompt_cache_unchanged"] and all(f32["batched_equals_alone"])
          and len(set(f32["lengths"])) > 1 and f32["distinct_texts"] > 1 and f32["prefill_max_abs_diff"] < 1e-3)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
