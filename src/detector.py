"""
detector.py — Content Detection Engine
Identifies file type via magic bytes, MIME, and entropy analysis
to guide smart codec selection.
"""

import math
import mimetypes
import pathlib
from collections import Counter
from typing import Optional


# ──────────────────────────────────────────────
# Magic Bytes Table (first few bytes identify format)
# ──────────────────────────────────────────────
MAGIC_SIGNATURES = {
    b"\x1F\x8B":              "gzip",
    b"\x42\x5A\x68":         "bz2",
    b"\xFD\x37\x7A\x58\x5A\x00": "xz",
    b"\x28\xB5\x2F\xFD":     "zstd",
    b"\xFF\xD8\xFF":          "jpeg",
    b"\x89PNG\r\n\x1a\n":    "png",
    b"\x50\x4B\x03\x04":     "zip",
    b"\x52\x61\x72\x21":     "rar",
    b"GIF87a":                "gif",
    b"GIF89a":                "gif",
    b"%PDF":                  "pdf",
}

# Already-compressed types — no point recompressing
ALREADY_COMPRESSED = {"gzip","bz2","xz","zstd","jpeg","png","zip","rar","gif","pdf"}


def detect_magic(path: str) -> Optional[str]:
    """
    Reads first 16 bytes and checks against known magic signatures.
    Returns type string or None if unknown.
    """
    try:
        with open(path, "rb") as f:
            head = f.read(16)
        for sig, file_type in MAGIC_SIGNATURES.items():
            if head.startswith(sig):
                return file_type
    except IOError:
        pass
    return None


def sample_entropy(path: str, sample_bytes: int = 256 * 1024) -> dict:
    """
    Reads up to sample_bytes from file and computes:
      - Shannon entropy (0=all same byte, 8=random)
      - text_ratio (0-1, fraction of printable ASCII chars)
      - newline_count (helps detect log/CSV files)
    """
    try:
        with open(path, "rb") as f:
            buf = f.read(sample_bytes)
    except IOError:
        return {"entropy": 0.0, "text_ratio": 0.0, "newlines": 0}

    if not buf:
        return {"entropy": 0.0, "text_ratio": 0.0, "newlines": 0}

    total = len(buf)
    counts = Counter(buf)

    # Shannon entropy
    entropy = -sum((v / total) * math.log2(v / total) for v in counts.values())

    # Ratio of printable ASCII characters
    printable = sum(1 for b in buf if 32 <= b <= 126 or b in (9, 10, 13))
    text_ratio = printable / total

    newlines = buf.count(b"\n")

    return {
        "entropy":    round(entropy, 4),
        "text_ratio": round(text_ratio, 4),
        "newlines":   newlines,
    }


def guess_mime(path: str) -> str:
    """Guesses MIME type from file extension."""
    mime, _ = mimetypes.guess_type(path)
    return mime or "application/octet-stream"


def detect(path: str) -> dict:
    """
    Full detection pipeline. Returns a dict with:
      magic, mime, entropy, text_ratio, newlines, is_already_compressed
    """
    magic   = detect_magic(path)
    mime    = guess_mime(path)
    stats   = sample_entropy(path)
    already = magic in ALREADY_COMPRESSED or mime.startswith("image/") or mime.startswith("video/")

    result = {
        "magic":               magic,
        "mime":                mime,
        "entropy":             stats["entropy"],
        "text_ratio":          stats["text_ratio"],
        "newlines":            stats["newlines"],
        "is_already_compressed": already,
    }
    return result


def print_detection_report(path: str):
    """Pretty-prints detection results to terminal."""
    info = detect(path)
    size = pathlib.Path(path).stat().st_size
    print("\n" + "="*50)
    print(f"  FILE DETECTION REPORT")
    print("="*50)
    print(f"  Path       : {path}")
    print(f"  Size       : {size:,} bytes  ({size/1024:.1f} KB)")
    print(f"  Magic Type : {info['magic'] or 'unknown'}")
    print(f"  MIME       : {info['mime']}")
    print(f"  Entropy    : {info['entropy']:.3f} / 8.000")
    print(f"  Text Ratio : {info['text_ratio']*100:.1f}%")
    print(f"  Newlines   : {info['newlines']:,}")
    print(f"  Already Compressed: {info['is_already_compressed']}")
    print("="*50)
    return info
