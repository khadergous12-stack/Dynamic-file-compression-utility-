"""
compress.py — Multi-Codec Streaming Compressor
Supports: Huffman (DSA), zstd, brotli, gzip, bz2, lzma
Writes a .dfc.json manifest after every compression.
"""

import gzip
import bz2
import lzma
import json
import hashlib
import pathlib
import pickle
import time
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from strategy import CompressionPlan, choose_strategy


# ──────────────────────────────────────────────
# SHA-256 checksum (for integrity verification)
# ──────────────────────────────────────────────
def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


# ──────────────────────────────────────────────
# Manifest Writer (.dfc.json sidecar)
# ──────────────────────────────────────────────
def write_manifest(src: str, dst: str, plan: CompressionPlan, elapsed: float) -> dict:
    src_size = pathlib.Path(src).stat().st_size
    dst_size = pathlib.Path(dst).stat().st_size
    ratio    = round(dst_size / src_size, 4) if src_size else 1.0
    savings  = round((1 - ratio) * 100, 2)

    manifest = {
        "source":         src,
        "output":         dst,
        "codec":          plan.codec,
        "level":          plan.level,
        "chunk":          plan.chunk,
        "sha256":         sha256_file(src),
        "orig_bytes":     src_size,
        "out_bytes":      dst_size,
        "compression_ratio": ratio,
        "space_saved_pct":   savings,
        "elapsed_sec":    round(elapsed, 4),
    }
    manifest_path = dst + ".dfc.json"
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=2)
    return manifest


# ──────────────────────────────────────────────
# Huffman Compression (DSA Core)
# ──────────────────────────────────────────────
def _compress_huffman(src: str, dst: str) -> None:
    """
    Pure Python Huffman Coding compression.
    Stores the serialized Huffman tree + compressed bytes in one .huf file.
    """
    from huffman import (
        build_frequency_table, build_huffman_tree,
        generate_codes, encode_text, bits_to_bytes
    )

    with open(src, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    if not text:
        raise ValueError("File is empty — nothing to compress.")

    freq_table  = build_frequency_table(text)
    tree_root   = build_huffman_tree(freq_table)
    codes       = generate_codes(tree_root)
    bit_string  = encode_text(text, codes)
    packed      = bits_to_bytes(bit_string)

    # Store tree + compressed data together
    payload = {
        "freq_table": freq_table,
        "compressed": packed,
        "original_len": len(text),
    }
    with open(dst, "wb") as f:
        pickle.dump(payload, f)

    # Also print codes table
    from huffman import print_codes_table
    print_codes_table(freq_table, codes)
    print(f"\n  Original bit length : {len(text) * 8:,} bits")
    print(f"  Huffman bit length  : {len(bit_string):,} bits")
    print(f"  Bit reduction       : {(1 - len(bit_string)/(len(text)*8))*100:.1f}%")


# ──────────────────────────────────────────────
# Main compress_file Function
# ──────────────────────────────────────────────
def compress_file(src: str, dst: str = None, mode: str = "auto") -> dict:
    """
    Compress `src` using the best codec for the mode.
    Returns the manifest dict with all stats.
    """
    p    = pathlib.Path(src)
    plan = choose_strategy(src, mode)
    t0   = time.time()

    # ── STORE (already compressed) ──────────────
    if plan.store:
        dst = dst or (str(p) + ".store")
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            fo.write(fi.read())
        return write_manifest(src, dst, plan, time.time() - t0)

    # ── HUFFMAN ─────────────────────────────────
    if plan.codec == "huffman":
        dst = dst or (str(p) + ".huf")
        _compress_huffman(src, dst)
        return write_manifest(src, dst, plan, time.time() - t0)

    # ── ZSTD ────────────────────────────────────
    if plan.codec == "zstd":
        import zstandard as zstd
        dst = dst or (str(p) + ".zst")
        cctx = zstd.ZstdCompressor(level=plan.level)
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            with cctx.stream_writer(fo) as zw:
                for chunk in iter(lambda: fi.read(plan.chunk), b""):
                    zw.write(chunk)
        return write_manifest(src, dst, plan, time.time() - t0)

    # ── BROTLI ──────────────────────────────────
    if plan.codec == "brotli":
        import brotli
        dst = dst or (str(p) + ".br")
        enc = brotli.Compressor(quality=plan.level)
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            for chunk in iter(lambda: fi.read(plan.chunk), b""):
                fo.write(enc.process(chunk))
            fo.write(enc.finish())
        return write_manifest(src, dst, plan, time.time() - t0)

    # ── GZIP ────────────────────────────────────
    if plan.codec == "gzip":
        dst = dst or (str(p) + ".gz")
        with open(src, "rb") as fi, gzip.open(dst, "wb", compresslevel=plan.level) as fo:
            for chunk in iter(lambda: fi.read(plan.chunk), b""):
                fo.write(chunk)
        return write_manifest(src, dst, plan, time.time() - t0)

    # ── BZ2 ─────────────────────────────────────
    if plan.codec == "bz2":
        dst = dst or (str(p) + ".bz2")
        with open(src, "rb") as fi, bz2.open(dst, "wb", compresslevel=min(9, plan.level)) as fo:
            for chunk in iter(lambda: fi.read(plan.chunk), b""):
                fo.write(chunk)
        return write_manifest(src, dst, plan, time.time() - t0)

    # ── LZMA / XZ ───────────────────────────────
    if plan.codec == "lzma":
        dst = dst or (str(p) + ".xz")
        with open(src, "rb") as fi, lzma.open(dst, "wb", preset=min(9, plan.level)) as fo:
            for chunk in iter(lambda: fi.read(plan.chunk), b""):
                fo.write(chunk)
        return write_manifest(src, dst, plan, time.time() - t0)

    raise ValueError(f"Unknown codec: {plan.codec}")


# ──────────────────────────────────────────────
# Pretty Print Manifest
# ──────────────────────────────────────────────
def print_compression_report(manifest: dict):
    print("\n" + "="*55)
    print("  COMPRESSION REPORT")
    print("="*55)
    print(f"  Source       : {manifest['source']}")
    print(f"  Output       : {manifest['output']}")
    print(f"  Codec        : {manifest['codec'].upper()}")
    print(f"  Level        : {manifest['level']}")
    print(f"  Original     : {manifest['orig_bytes']:,} bytes")
    print(f"  Compressed   : {manifest['out_bytes']:,} bytes")
    print(f"  Ratio        : {manifest['compression_ratio']:.4f}  ({manifest['space_saved_pct']:.1f}% saved)")
    print(f"  Time         : {manifest['elapsed_sec']:.4f} s")
    print(f"  SHA-256      : {manifest['sha256'][:32]}...")
    print("="*55)
