# tests

test_core.py: 13 unit tests: verdict parsing, the cell score under each flag rule, pairing, the sign-flip, t and McNemar statistics, the bootstrap, the GPT-5.4 run rule, member paths, and the sealed runner refusing a broken seal or an existing run folder. They use small hand-built inputs and the manifests in environment/, no downloaded data.

    environment/.venv/bin/python -m pytest -q tests

test_local_decode.py: a mechanics check for scripts/local_cotguard.py on a small cached model (no cohort data): batched seed decoding against one-seed decoding, chunked against one-shot prefill, and an unchanged shared prompt cache. It is a script, not a pytest test:

    environment/mlx/.venv/bin/python tests/test_local_decode.py
