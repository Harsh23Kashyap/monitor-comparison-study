"""AMENDMENT-3.md, change 1: resumable download of the CoT-Guard 4B checkpoint at the pinned commit.

Same files, same pinned commit, same sha256 values and the same manifest as scripts/fetch_cotguard_model.py (imported,
not edited). The difference: after a read timeout or a dropped connection the download continues from the bytes
already in the .part file with an HTTP Range request, instead of starting the shard again from zero. A finished file
whose sha256 does not match is deleted and downloaded once more from zero; a second mismatch stops the script.
No token, no login, no contact header.
Usage: python3 scripts/fetch_cotguard_model_a3.py
"""
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_cotguard_model as f0  # noqa: E402

TRIES = 60


def log(msg):
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} {msg}", flush=True)


def download(url, part):
    """Append to part until the server's full length is on disk; return that length."""
    total = None
    for attempt in range(1, TRIES + 1):
        have = os.path.getsize(part) if os.path.exists(part) else 0
        if total is not None and have == total:
            return total
        headers = {"Range": f"bytes={have}-"} if have else {}
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                if have and r.status == 206:
                    m = re.match(r"bytes (\d+)-(\d+)/(\d+)", r.headers.get("Content-Range", ""))
                    if not m or int(m.group(1)) != have:
                        raise OSError(f"unexpected Content-Range {r.headers.get('Content-Range')!r}")
                    total, mode = int(m.group(3)), "ab"
                else:
                    total, mode = int(r.headers.get("Content-Length") or -1), "wb"
                    if have:
                        log(f"server ignored the range request; starting {os.path.basename(part)} again")
                with open(part, mode) as out:
                    while block := r.read(1 << 22):
                        out.write(block)
                if total < 0:  # no length from the server: the sha256 check in fetch() decides
                    return os.path.getsize(part)
        except urllib.error.HTTPError as e:
            if e.code == 416 and have:
                total = have
                return total
            log(f"try {attempt}: HTTP {e.code} at {have} bytes")
        except (OSError, http.client.HTTPException) as e:
            log(f"try {attempt}: stopped at {os.path.getsize(part) if os.path.exists(part) else 0} bytes: {e!r}")
        else:
            if os.path.getsize(part) == total:
                return total
            log(f"try {attempt}: stream ended at {os.path.getsize(part)} of {total} bytes")
        time.sleep(min(300, 20 * attempt))
    sys.exit(f"gave up on {os.path.basename(part)} after {TRIES} tries")


def fetch(name):
    path = os.path.join(f0.DEST, name)
    if os.path.exists(path):
        return path
    url = f"https://huggingface.co/{f0.REPO}/resolve/{f0.COMMIT}/{name}"
    part = path + ".part"
    for round_ in (1, 2):
        started = time.time()
        if os.path.exists(part):
            log(f"{name}: resuming from {os.path.getsize(part)} bytes")
        size = download(url, part)
        if name not in f0.LFS or f0.sha256(part) == f0.LFS[name]:
            os.replace(part, path)
            log(f"{name}: {size} bytes, sha256 ok, {time.time() - started:.0f} s")
            return path
        log(f"{name}: sha256 mismatch after round {round_}; deleting the file")
        os.remove(part)
    sys.exit(f"sha256 mismatch for {name} twice")


def main():
    os.makedirs(f0.DEST, exist_ok=True)
    names = f0.SMALL + list(f0.LFS)
    for name in names:
        fetch(name)
    lines = [f"{f0.sha256(os.path.join(f0.DEST, n))}  {os.path.getsize(os.path.join(f0.DEST, n))}  {n}" for n in sorted(names)]
    with open(f0.MANIFEST, "w") as f:
        f.write(f"# {f0.REPO} at {f0.COMMIT}; sha256, bytes, file\n" + "\n".join(lines) + "\n")
    with open(os.path.join(f0.DEST, "config.json")) as f:
        cfg = json.load(f)
    print(json.dumps({"dest": f0.DEST, "files": len(names), "dtype": cfg.get("dtype"), "rope_theta": cfg.get("rope_theta")}))


if __name__ == "__main__":
    main()
