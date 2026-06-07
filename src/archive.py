"""
archive.py — Batch Folder Compressor
Packs a directory into tar, then streams through zstd.
Best for many small files (reduces per-file overhead dramatically).
"""

import tarfile
import pathlib
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))


def compress_folder(folder: str, dst: str = None, level: int = 8) -> str:
    """
    Compresses an entire folder into a single .tar.zst archive.

    Parameters
    ----------
    folder : str  — path to the folder
    dst    : str  — output path (default: <folder_name>.tar.zst)
    level  : int  — zstd compression level (1-22, default 8)

    Returns
    -------
    str — path to the created archive
    """
    import zstandard as zstd

    folder_path = pathlib.Path(folder)
    dst = dst or (folder_path.name + ".tar.zst")

    cctx = zstd.ZstdCompressor(level=level)
    with open(dst, "wb") as fo:
        with cctx.stream_writer(fo) as zw:
            with tarfile.open(mode="w|", fileobj=zw) as tar:
                tar.add(folder, arcname=folder_path.name)

    orig_size = sum(f.stat().st_size for f in folder_path.rglob("*") if f.is_file())
    out_size  = pathlib.Path(dst).stat().st_size
    ratio     = out_size / orig_size if orig_size else 1.0

    print(f"\n  Archive    : {dst}")
    print(f"  Original   : {orig_size:,} bytes")
    print(f"  Compressed : {out_size:,} bytes")
    print(f"  Ratio      : {ratio:.4f}  ({(1-ratio)*100:.1f}% saved)")

    return dst


def decompress_folder(src: str, dst_dir: str = None) -> str:
    """
    Extracts a .tar.zst archive back to a directory.
    """
    import zstandard as zstd

    dst_dir = dst_dir or "."
    dctx = zstd.ZstdDecompressor()
    with open(src, "rb") as fi:
        with dctx.stream_reader(fi) as dr:
            with tarfile.open(mode="r|", fileobj=dr) as tar:
                tar.extractall(path=dst_dir)

    print(f"  Extracted {src} → {dst_dir}/")
    return dst_dir
