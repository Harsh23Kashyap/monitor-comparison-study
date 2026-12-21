# Environment

Setup on a fresh macOS or Linux machine with uv installed. No GPU, no API keys, no model weights.

1. Python environment (CPython 3.12, pinned by uv.lock):

   ```
   cd environment
   uv sync --python 3.12
   ```

   The study code needs numpy, scipy and pytest. The other pins (fire, rich, pyyaml, python-dotenv, termcolor, tqdm, litellm) are the upstream repository's own pins; they are there only so its scorer, eval/display_table.py, imports unchanged.

2. Upstream code, used read-only as the second scorer:

   ```
   git clone https://github.com/nirav0999/CoT-Guard private/cotguard-repo
   git -C private/cotguard-repo checkout 94127592407a5d7f70c075d2c85639ffd69a2430
   ```

3. Released monitor outputs. The authors' results.zip (Google Drive id 1LIALLWzi2dZsdDwu3ehNlj852LNBmeuJ, 15,307,627,970 bytes) is never downloaded whole. scripts/fetch_members.py reads the 61 members listed in members.tsv through HTTP range requests (85.8 MB compressed, 541 MB uncompressed) and stores them gzip-compressed under the shared cache, `cache/datasets/cotguard-results-1LIALLWz/`:

   ```
   python3 scripts/fetch_members.py
   ```

   It writes inputs.sha256 (sha256 of each decompressed member, its size and its zip CRC32). On 9 Dec 2026 Drive served these ranges at about 40 KB/s, so a full fetch can take close to an hour.

4. Tests:

   ```
   environment/.venv/bin/python -m pytest -q tests
   ```

Files here: pyproject.toml, uv.lock, members.tsv (member list with sizes), inputs.sha256 (written by the fetch).
