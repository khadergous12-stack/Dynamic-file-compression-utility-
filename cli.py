"""
cli.py — Command-Line Interface for Dynamic File Compression Utility
Usage:
  python cli.py compress <file> [--mode auto|fast|balanced|max|huffman]
  python cli.py decompress <file> [--out <path>]
  python cli.py verify <manifest.dfc.json>
  python cli.py info <file> [--mode auto]
  python cli.py benchmark <file>
  python cli.py archive <folder> [--level 8]
  python cli.py train-dict [--glob "input_files/*.log"] [--size 114688]
"""

import argparse
import pathlib
import sys
import time
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.compress import compress_file, print_compression_report
from src.verify   import decompress, verify, print_verify_report
from src.detector import print_detection_report
from src.strategy import print_strategy_report


# ──────────────────────────────────────────────
# Benchmark — compare all codecs on one file
# ──────────────────────────────────────────────
def run_benchmark(path: str):
    modes = ["fast", "balanced", "max", "huffman"]
    print(f"\n{'='*70}")
    print(f"  BENCHMARK: {path}")
    print(f"{'='*70}")
    print(f"  {'MODE':<12} {'CODEC':<10} {'ORIG':>10} {'COMP':>10} {'RATIO':>7} {'TIME':>8}")
    print(f"  {'-'*60}")

    orig    = pathlib.Path(path).stat().st_size
    results = []

    for mode in modes:
        out = path + f".bench_{mode}"
        try:
            t0  = time.time()
            man = compress_file(path, dst=out, mode=mode)
            elapsed = time.time() - t0
            results.append(man)
            print(f"  {mode:<12} {man['codec']:<10} {orig:>10,} "
                  f"{man['out_bytes']:>10,} {man['compression_ratio']:>7.4f} {elapsed:>7.3f}s")
            pathlib.Path(out).unlink(missing_ok=True)
            pathlib.Path(out + ".dfc.json").unlink(missing_ok=True)
        except Exception as e:
            print(f"  {mode:<12} ERROR: {e}")

    print(f"{'='*70}")
    best = min(results, key=lambda m: m["compression_ratio"]) if results else None
    if best:
        print(f"  Best ratio: {best['codec'].upper()} at {best['compression_ratio']:.4f} "
              f"({best['space_saved_pct']:.1f}% saved)")
    print(f"{'='*70}")


# ──────────────────────────────────────────────
# CLI Main
# ──────────────────────────────────────────────
def main():
    ap  = argparse.ArgumentParser(
        prog="dfc",
        description="Dynamic File Compression Utility — Smart multi-codec compressor"
    )
    sub = ap.add_subparsers(dest="cmd", metavar="command")

    # compress
    c = sub.add_parser("compress", help="Compress a file")
    c.add_argument("path", help="File to compress")
    c.add_argument("--mode", choices=["auto","fast","balanced","max","archive","huffman"],
                   default="auto", help="Compression mode (default: auto)")
    c.add_argument("--out", default=None, help="Output file path (optional)")

    # decompress
    d = sub.add_parser("decompress", help="Decompress a file")
    d.add_argument("path", help="Compressed file (.huf/.zst/.gz/.bz2/.xz/.br)")
    d.add_argument("--out", default=None, help="Output file path (optional)")

    # verify
    v = sub.add_parser("verify", help="Verify round-trip SHA-256 integrity")
    v.add_argument("manifest", help="Path to .dfc.json manifest file")

    # info
    i = sub.add_parser("info", help="Detect file type and show compression strategy")
    i.add_argument("path", help="File to inspect")
    i.add_argument("--mode", default="auto")

    # benchmark
    b = sub.add_parser("benchmark", help="Run all codecs and compare speed/ratio")
    b.add_argument("path", help="File to benchmark")

    # archive (folder)
    a = sub.add_parser("archive", help="Compress entire folder into .tar.zst")
    a.add_argument("folder", help="Folder to compress")
    a.add_argument("--level", type=int, default=8, help="zstd level (default: 8)")
    a.add_argument("--out", default=None)

    # train-dict  ← REQUIRED BY PDF STEP 5
    t = sub.add_parser("train-dict", help="Train a zstd dictionary from sample corpus")
    t.add_argument("--glob", default="input_files/*.log",
                   help="Glob pattern for training files (default: input_files/*.log)")
    t.add_argument("--size", type=int, default=112 * 1024,
                   help="Dictionary size in bytes (default: 114688 = 112 KB)")

    args = ap.parse_args()

    # ── Dispatch ──────────────────────────────────
    if args.cmd == "compress":
        print(f"\n  Compressing: {args.path}  [mode={args.mode}]")
        man = compress_file(args.path, dst=args.out, mode=args.mode)
        print_compression_report(man)

    elif args.cmd == "decompress":
        print(f"\n  Decompressing: {args.path}")
        decompress(args.path, dst=args.out)
        print("  Done.")

    elif args.cmd == "verify":
        print_verify_report(args.manifest)

    elif args.cmd == "info":
        print_detection_report(args.path)
        print_strategy_report(args.path, args.mode)

    elif args.cmd == "benchmark":
        run_benchmark(args.path)

    elif args.cmd == "archive":
        from src.archive import compress_folder
        out = compress_folder(args.folder, dst=args.out, level=args.level)
        print(f"  Archive ready: {out}")

    elif args.cmd == "train-dict":
        from src.dict_train import train_dict
        print(f"\n  Training zstd dictionary  [glob={args.glob}  size={args.size}]")
        did = train_dict(args.glob, args.size)
        print(f"  Dictionary ID: {did}")

    else:
        ap.print_help()


if __name__ == "__main__":
    main()
