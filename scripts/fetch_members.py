"""Fetch selected members of the released results.zip through HTTP range requests.

The archive is 15.3 GB; only the monitor-output members listed in environment/members.tsv are read.
Each member is stored gzip-compressed under the shared cache, and the sha256 of its decompressed
bytes is written to environment/inputs.sha256. zipfile checks each member's CRC32 while reading.
"""
import argparse
import gzip
import hashlib
import io
import os
import re
import sys
import time
import urllib.request
import zipfile

DRIVE_ID = "1LIALLWzi2dZsdDwu3ehNlj852LNBmeuJ"
URL = f"https://drive.usercontent.google.com/download?id={DRIVE_ID}&export=download&confirm=t"
SIZE = 15307627970
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", f"cotguard-results-{DRIVE_ID[:8]}")


class RangeFile(io.RawIOBase):
    def __init__(self, url, size, block=1 << 20):
        self.url, self.size, self.pos, self.block = url, size, 0, block
        self.blocks = {}
        self.fetched = 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def _get(self, start, end):
        for attempt in range(5):
            try:
                req = urllib.request.Request(self.url, headers={"User-Agent": "Mozilla/5.0", "Range": f"bytes={start}-{end}"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                if len(data) != end - start + 1:
                    raise IOError(f"short read {len(data)} for {start}-{end}")
                self.fetched += len(data)
                return data
            except Exception as exc:
                print(f"retry {attempt + 1} for bytes {start}-{end}: {exc}", file=sys.stderr, flush=True)
                time.sleep(5 * (attempt + 1))
        raise IOError(f"failed bytes {start}-{end}")

    def read(self, n=-1):
        if n is None or n < 0:
            n = self.size - self.pos
        n = min(n, self.size - self.pos)
        out = bytearray()
        while n > 0:
            bi = self.pos // self.block
            if bi not in self.blocks:
                if len(self.blocks) > 64:
                    self.blocks.clear()
                s = bi * self.block
                self.blocks[bi] = self._get(s, min(self.size, s + self.block) - 1)
            take = self.blocks[bi][self.pos - bi * self.block:][:n]
            out += take
            self.pos += len(take)
            n -= len(take)
        return bytes(out)

    def readinto(self, b):
        d = self.read(len(b))
        b[:len(d)] = d
        return len(d)


def members(path):
    with open(path) as f:
        next(f)
        return [line.rstrip("\n").split("\t")[2] for line in f if line.strip()]


def gz_sha256(path):
    h = hashlib.sha256()
    with gzip.open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", default=os.path.join(PKG, "environment", "members.tsv"))
    ap.add_argument("--out", default=os.path.join(PKG, "environment", "inputs.sha256"))
    ap.add_argument("--only", default="", help="regex; fetch only matching members (the manifest is written only for a full run)")
    a = ap.parse_args()
    wanted = [m for m in members(a.list) if re.search(a.only, m)]
    rf = RangeFile(URL, SIZE)
    z = zipfile.ZipFile(rf)
    lines = []
    for i, name in enumerate(wanted, 1):
        dest = os.path.join(CACHE, name + ".gz")
        info = z.getinfo(name)
        if os.path.exists(dest):
            digest = gz_sha256(dest)
        else:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            h = hashlib.sha256()
            tmp = dest + ".part"
            with z.open(info) as src, gzip.GzipFile(tmp, "wb", mtime=0) as gz:
                while block := src.read(1 << 20):
                    h.update(block)
                    gz.write(block)
            os.replace(tmp, dest)
            digest = h.hexdigest()
        lines.append(f"{digest}  {info.file_size}  {info.CRC:08x}  {name}")
        print(f"{i}/{len(wanted)} {name} {info.file_size} bytes, fetched so far {rf.fetched / 1e6:.1f} MB", flush=True)
    if a.only:
        print("\n".join(lines))
        return
    with open(a.out, "w") as f:
        f.write("# sha256 of decompressed member, uncompressed bytes, zip CRC32, member path in results.zip\n")
        f.write("\n".join(lines) + "\n")
    print(f"wrote {a.out}; cache dir {CACHE}")


if __name__ == "__main__":
    main()
