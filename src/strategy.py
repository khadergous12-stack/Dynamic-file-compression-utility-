"""
strategy.py — Smart Strategy Selector
Maps file type + entropy signals → {codec, level, chunk_size}
This is where the "dynamic" in Dynamic File Compression Utility lives.
"""

from dataclasses import dataclass
from typing import Optional


# ──────────────────────────────────────────────
# Plan Dataclass — holds the compression decision
# ──────────────────────────────────────────────
@dataclass
class CompressionPlan:
    codec:    str            # "zstd" | "brotli" | "gzip" | "bz2" | "lzma" | "huffman" | "store"
    level:    int            # compression level (codec-specific)
    chunk:    int            # bytes per chunk for streaming (0 = load all)
    threads:  int            # parallel workers (0 = single-threaded)
    store:    bool = False   # if True, just copy the file (no compression)
    dict_id:  Optional[str] = None  # zstd dict id if applicable

    def describe(self) -> str:
        if self.store:
            return "STORE (already compressed — no recompression)"
        return (f"Codec: {self.codec.upper()}  |  Level: {self.level}  |  "
                f"Chunk: {self.chunk//1024}KB  |  Threads: {self.threads or 'auto'}")


# ──────────────────────────────────────────────
# Mode Presets
# ──────────────────────────────────────────────
MODE_PRESETS = {
    "fast":     {"codec": "zstd",  "level": 3,  "chunk": 1024 * 1024},
    "balanced": {"codec": "zstd",  "level": 6,  "chunk": 2 * 1024 * 1024},
    "max":      {"codec": "lzma",  "level": 7,  "chunk": 1024 * 1024},
    "archive":  {"codec": "lzma",  "level": 9,  "chunk": 512 * 1024},
    "huffman":  {"codec": "huffman","level": 0,  "chunk": 0},
}


# ──────────────────────────────────────────────
# Strategy Decision Table (human-readable rules)
# ──────────────────────────────────────────────
#
#  File type / signal            → Best codec & level
#  ─────────────────────────────────────────────────
#  Already compressed (img/vid)  → STORE (skip)
#  Log / plain text (high text%) → zstd level 8
#  JSON / CSV / NDJSON           → zstd level 10
#  Generic binary (mixed)        → zstd level 6
#  Offline archival (max ratio)  → lzma level 7-9
#  Student demo (DSA focus)      → huffman
#  Fast mode (CI/speed)          → zstd level 3
#  ─────────────────────────────────────────────────

def choose_strategy(path: str, mode: str = "auto") -> CompressionPlan:
    """
    Selects the best compression plan for a given file and mode.

    Parameters
    ----------
    path : str  — path to the input file
    mode : str  — 'auto' | 'fast' | 'balanced' | 'max' | 'archive' | 'huffman'

    Returns
    -------
    CompressionPlan with all settings filled in.
    """
    import sys, os
    sys.path.insert(0, os.path.dirname(__file__))
    from detector import detect

    # If user forced a mode, use its preset directly (except auto/huffman)
    if mode in MODE_PRESETS:
        p = MODE_PRESETS[mode]
        return CompressionPlan(
            codec=p["codec"], level=p["level"],
            chunk=p["chunk"], threads=0
        )

    # Auto mode: use detection signals
    info = detect(path)

    # Rule 1: Already compressed → just store
    if info["is_already_compressed"]:
        return CompressionPlan(codec="store", level=0, chunk=0, threads=0, store=True)

    entropy    = info["entropy"]
    text_ratio = info["text_ratio"]
    mime       = info["mime"]

    texty = text_ratio > 0.70 and entropy < 7.5

    # Rule 2: Pure text / logs
    if texty or "text/" in mime:
        return CompressionPlan(codec="zstd", level=8, chunk=4 * 1024 * 1024, threads=0)

    # Rule 3: JSON / CSV (structured data)
    if mime in {"application/json", "text/csv", "application/x-ndjson"}:
        return CompressionPlan(codec="zstd", level=10, chunk=4 * 1024 * 1024, threads=0)

    # Rule 4: High entropy binary (already-random-ish)
    if entropy > 7.8:
        return CompressionPlan(codec="store", level=0, chunk=0, threads=0, store=True)

    # Rule 5: Default balanced
    return CompressionPlan(codec="zstd", level=6, chunk=2 * 1024 * 1024, threads=0)


def print_strategy_report(path: str, mode: str = "auto"):
    """Prints the chosen strategy in a readable table."""
    plan = choose_strategy(path, mode)
    print("\n" + "="*50)
    print(f"  COMPRESSION STRATEGY")
    print("="*50)
    print(f"  Mode       : {mode}")
    print(f"  {plan.describe()}")
    print("="*50)
    return plan
