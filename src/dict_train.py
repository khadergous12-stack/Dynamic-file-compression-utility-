"""
dict_train.py — Optional zstd Dictionary Trainer
Trains a small shared dictionary from a corpus of sample files.
Improves compression ratio significantly for many small similar files (logs, JSON).
"""

import zstandard as zstd
import pathlib
import random
import os


def train_dict(glob_pattern: str = "input_files/*.log", dict_size: int = 112 * 1024) -> str:
    """
    Trains a zstd dictionary from sample files matching a glob pattern.

    How it works:
      1. Reads all matching files
      2. Samples random 4KB chunks from each file
      3. Trains a zstd dictionary from those chunks
      4. Saves dictionary as a .dict file

    Parameters
    ----------
    glob_pattern : str  — glob to find training corpus (e.g. 'logs/*.log')
    dict_size    : int  — target dict size in bytes (default: 112 KB)

    Returns
    -------
    str — ID string / filename stem of the saved .dict file
    """
    paths = list(pathlib.Path(".").glob(glob_pattern))
    if not paths:
        raise FileNotFoundError(f"No files matched pattern: {glob_pattern}")

    samples = []
    for p in paths:
        b = p.read_bytes()
        if not b:
            continue
        chunk_size = min(4096, len(b))
        n_samples  = min(50, max(1, len(b) // chunk_size))
        for _ in range(n_samples):
            i = random.randrange(0, max(1, len(b) - chunk_size))
            samples.append(b[i : i + chunk_size])

    if not samples:
        raise ValueError("No sample data collected from files.")

    print(f"  Training dictionary on {len(samples)} chunks from {len(paths)} files...")
    d = zstd.train_dictionary(dict_size, samples)

    did   = f"zstd_{dict_size // 1024}k_{len(paths)}files"
    dpath = f"{did}.dict"
    pathlib.Path(dpath).write_bytes(d.as_bytes())

    print(f"  ✅ Dictionary saved: {dpath}  ({os.path.getsize(dpath):,} bytes)")
    return did


def compress_with_dict(src: str, dict_path: str, dst: str = None, level: int = 8) -> dict:
    """
    Compresses a file using a pre-trained zstd dictionary.
    Returns a manifest-style dict with size info.
    """
    import hashlib, json, pathlib as pl

    ddict   = zstd.ZstdCompressionDict(pl.Path(dict_path).read_bytes())
    cctx    = zstd.ZstdCompressor(level=level, dict_data=ddict)
    src_path = pl.Path(src)
    dst      = dst or (str(src_path) + ".dict.zst")

    with open(src, "rb") as fi, open(dst, "wb") as fo:
        with cctx.stream_writer(fo) as zw:
            for chunk in iter(lambda: fi.read(1 << 20), b""):
                zw.write(chunk)

    orig = src_path.stat().st_size
    comp = pl.Path(dst).stat().st_size
    return {
        "source":            src,
        "output":            dst,
        "codec":             "zstd+dict",
        "dict":              dict_path,
        "orig_bytes":        orig,
        "out_bytes":         comp,
        "compression_ratio": round(comp / orig, 4) if orig else 1.0,
        "space_saved_pct":   round((1 - comp / orig) * 100, 2) if orig else 0,
    }
