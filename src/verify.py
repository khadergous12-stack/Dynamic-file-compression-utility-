"""
verify.py — Decompressor + Integrity Verifier
Supports: Huffman (.huf), zstd (.zst), brotli (.br), gzip (.gz), bz2 (.bz2), lzma (.xz)
Verifies SHA-256 round-trip from .dfc.json manifest.
"""

import gzip
import bz2
import lzma
import json
import hashlib
import pathlib
import pickle
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))


# ──────────────────────────────────────────────
# SHA-256 of open file handle (streaming)
# ──────────────────────────────────────────────
def sha256_stream(fp) -> str:
    h = hashlib.sha256()
    for block in iter(lambda: fp.read(1 << 20), b""):
        h.update(block)
    return h.hexdigest()


# ──────────────────────────────────────────────
# Huffman Decompressor
# ──────────────────────────────────────────────
def _decompress_huffman(src: str, dst: str) -> None:
    """Loads tree + compressed bytes, then reconstructs original text."""
    from huffman import build_huffman_tree, decode_text, bytes_to_bits

    with open(src, "rb") as f:
        payload = pickle.load(f)

    freq_table   = payload["freq_table"]
    packed       = payload["compressed"]
    original_len = payload["original_len"]

    tree_root  = build_huffman_tree(freq_table)
    bit_string = bytes_to_bits(packed)
    text       = decode_text(bit_string, tree_root)

    # Trim to original length (guards against padding artefacts)
    text = text[:original_len]

    with open(dst, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"\n  Decompressed {len(packed)} bytes → {len(text)} characters")


# ──────────────────────────────────────────────
# Universal Decompress
# ──────────────────────────────────────────────
def decompress(src: str, dst: str = None) -> str:
    """
    Decompresses `src` based on file extension.
    Returns the path of the decompressed output file.
    """
    if src.endswith(".huf"):
        dst = dst or src[:-4]
        _decompress_huffman(src, dst)

    elif src.endswith(".zst"):
        import zstandard as zstd
        dst = dst or src[:-4]
        dctx = zstd.ZstdDecompressor()
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            with dctx.stream_reader(fi) as dr:
                for block in iter(lambda: dr.read(1 << 20), b""):
                    fo.write(block)

    elif src.endswith(".br"):
        import brotli
        dst = dst or src[:-3]
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            fo.write(brotli.decompress(fi.read()))

    elif src.endswith(".gz"):
        dst = dst or src[:-3]
        with gzip.open(src, "rb") as fi, open(dst, "wb") as fo:
            fo.write(fi.read())

    elif src.endswith(".bz2"):
        dst = dst or src[:-4]
        with bz2.open(src, "rb") as fi, open(dst, "wb") as fo:
            fo.write(fi.read())

    elif src.endswith(".xz"):
        dst = dst or src[:-3]
        with lzma.open(src, "rb") as fi, open(dst, "wb") as fo:
            fo.write(fi.read())

    elif src.endswith(".store"):
        dst = dst or src[:-6]
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            fo.write(fi.read())

    else:
        raise ValueError(f"Unknown extension for: {src}")

    print(f"  Decompressed → {dst}")
    return dst


# ──────────────────────────────────────────────
# Manifest Verifier (SHA-256 round-trip check)
# ──────────────────────────────────────────────
def verify(manifest_path: str) -> bool:
    """
    Reads the .dfc.json manifest, decompresses the output file to a temp file,
    then checks SHA-256 against the stored hash from the original source.
    Returns True if hashes match (lossless round-trip confirmed).
    """
    manifest = json.loads(pathlib.Path(manifest_path).read_text())
    out_file = manifest["output"]
    orig_sha = manifest["sha256"]

    tmp = out_file + ".verify.tmp"
    try:
        decompress(out_file, tmp)
        with open(tmp, "rb") as f:
            recovered_sha = sha256_stream(f)
        ok = recovered_sha == orig_sha
    finally:
        pathlib.Path(tmp).unlink(missing_ok=True)

    return ok


# ──────────────────────────────────────────────
# Pretty Verify Report
# ──────────────────────────────────────────────
def print_verify_report(manifest_path: str):
    print("\n" + "="*55)
    print("  INTEGRITY VERIFICATION")
    print("="*55)
    result = verify(manifest_path)
    status = "✅ PASS — Round-trip SHA-256 matched!" if result else "❌ FAIL — Checksums differ!"
    print(f"  Manifest : {manifest_path}")
    print(f"  Result   : {status}")
    print("="*55)
    return result
