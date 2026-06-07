"""
main.py — Dynamic File Compression Utility
Entry point: runs a full demo simulation showing:
  1. File detection
  2. Strategy selection
  3. Huffman compression (DSA demo)
  4. Multi-codec compression benchmark
  5. Decompression + verification
  6. Compression ratio report
"""

import os
import sys
import pathlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.huffman  import (build_frequency_table, build_huffman_tree,
                           generate_codes, encode_text, bits_to_bytes,
                           bytes_to_bits, decode_text, print_codes_table)
from src.detector import print_detection_report
from src.strategy import print_strategy_report
from src.compress import compress_file, print_compression_report
from src.verify   import decompress, verify, print_verify_report


# ──────────────────────────────────────────────
# Sample Files
# ──────────────────────────────────────────────
INPUT_DIR       = pathlib.Path("input_files")
COMPRESSED_DIR  = pathlib.Path("compressed_files")
DECOMPRESSED_DIR= pathlib.Path("decompressed_files")

for d in [INPUT_DIR, COMPRESSED_DIR, DECOMPRESSED_DIR,
          pathlib.Path("outputs"), pathlib.Path("images")]:
    d.mkdir(exist_ok=True)


def create_sample_files():
    """Create sample input files for demonstration."""

    # Sample 1: Short Huffman demo
    huf_demo = INPUT_DIR / "huffman_demo.txt"
    huf_demo.write_text(
        "ABRACADABRA IS A FAMOUS MAGIC WORD. "
        "ABRACADABRA USES REPEATED LETTERS A, B, R, C, D. "
        "HUFFMAN CODING ASSIGNS SHORTER CODES TO FREQUENT LETTERS.\n"
        "LETTER A APPEARS MOST OFTEN, SO IT GETS THE SHORTEST CODE.\n"
        "THIS SAVES STORAGE SPACE AND REDUCES FILE SIZE SIGNIFICANTLY.\n",
        encoding="utf-8"
    )

    # Sample 2: Log-style text (good for zstd)
    log_file = INPUT_DIR / "server.log"
    with open(log_file, "w") as f:
        for i in range(300):
            f.write(f"2024-01-{(i%28)+1:02d} 10:{i%60:02d}:00 INFO  [app.server] "
                    f"Request #{i+1} processed successfully. user_id={1000+i} "
                    f"endpoint=/api/data latency_ms={20+(i%30)}\n")

    # Sample 3: JSON data
    json_file = INPUT_DIR / "data.json"
    import json
    records = [{"id": i, "name": f"User_{i}", "score": i * 1.5,
                "active": i % 2 == 0, "tags": ["alpha", "beta"]}
               for i in range(100)]
    json_file.write_text(json.dumps(records, indent=2), encoding="utf-8")

    print(f"\n  Created sample files in {INPUT_DIR}/")
    for f in INPUT_DIR.iterdir():
        size = f.stat().st_size
        print(f"    {f.name:<25} {size:>8,} bytes")


# ──────────────────────────────────────────────
# Demo 1: Huffman DSA Walkthrough
# ──────────────────────────────────────────────
def demo_huffman():
    print("\n" + "█"*60)
    print("  DEMO 1: HUFFMAN CODING (DSA Core)")
    print("█"*60)

    src = str(INPUT_DIR / "huffman_demo.txt")
    text = pathlib.Path(src).read_text(encoding="utf-8")

    print(f"\n  Input text ({len(text)} chars):")
    print(f"  {text[:80].strip()}...")

    # Step-by-step DSA
    print("\n  [STEP 1] Building frequency table (HashMap)...")
    freq = build_frequency_table(text)
    top5 = sorted(freq.items(), key=lambda x: -x[1])[:5]
    print("  Top 5 characters:", [(repr(c), n) for c, n in top5])

    print("\n  [STEP 2] Building Huffman Tree (Min-Heap)...")
    root = build_huffman_tree(freq)
    print("  Tree root frequency:", root.freq)

    print("\n  [STEP 3] Generating binary codes (DFS traversal)...")
    codes = generate_codes(root)
    print_codes_table(freq, codes)

    print("\n  [STEP 4] Encoding text → bit string...")
    bit_string = encode_text(text, codes)
    original_bits = len(text) * 8
    print(f"  Original  : {original_bits:,} bits")
    print(f"  Encoded   : {len(bit_string):,} bits")
    print(f"  Saved     : {(1 - len(bit_string)/original_bits)*100:.1f}%")
    print(f"  Preview   : {bit_string[:64]}...")

    print("\n  [STEP 5] Packing bits → bytes...")
    packed = bits_to_bytes(bit_string)
    print(f"  Packed bytes: {len(packed):,}")

    print("\n  [STEP 6] Decompressing (verify round-trip)...")
    recovered_bits = bytes_to_bits(packed)
    recovered_text = decode_text(recovered_bits, root)[:len(text)]
    match = recovered_text == text
    print(f"  Round-trip match: {'✅ YES' if match else '❌ NO'}")

    # Save compressed file
    dst = str(COMPRESSED_DIR / "huffman_demo.huf")
    man = compress_file(src, dst=dst, mode="huffman")
    print_compression_report(man)


# ──────────────────────────────────────────────
# Demo 2: Smart Auto-Detection + Multi-Codec
# ──────────────────────────────────────────────
def demo_smart_compression():
    print("\n" + "█"*60)
    print("  DEMO 2: SMART AUTO-DETECTION & COMPRESSION")
    print("█"*60)

    files = [
        (str(INPUT_DIR / "server.log"),  "auto"),
        (str(INPUT_DIR / "data.json"),   "auto"),
        (str(INPUT_DIR / "huffman_demo.txt"), "balanced"),
    ]

    for src, mode in files:
        print(f"\n  Processing: {pathlib.Path(src).name}")
        print_detection_report(src)
        plan = print_strategy_report(src, mode)

        out_path = str(COMPRESSED_DIR / pathlib.Path(src).name)
        man = compress_file(src, dst=out_path, mode=mode)
        print_compression_report(man)


# ──────────────────────────────────────────────
# Demo 3: Decompression + Verification
# ──────────────────────────────────────────────
def demo_verify():
    print("\n" + "█"*60)
    print("  DEMO 3: DECOMPRESSION & INTEGRITY VERIFICATION")
    print("█"*60)

    for f in COMPRESSED_DIR.iterdir():
        if f.suffix in (".huf", ".zst", ".gz", ".bz2", ".xz", ".br"):
            manifest = str(f) + ".dfc.json"
            if pathlib.Path(manifest).exists():
                out = str(DECOMPRESSED_DIR / f.stem)
                print(f"\n  Decompressing: {f.name}")
                decompress(str(f), dst=out)
                print_verify_report(manifest)


# ──────────────────────────────────────────────
# Demo 4: Compression Ratio Summary Table
# ──────────────────────────────────────────────
def demo_ratio_report():
    print("\n" + "█"*60)
    print("  DEMO 4: COMPRESSION RATIO SUMMARY")
    print("█"*60)
    print(f"\n  {'FILE':<28} {'ORIG':>10} {'COMP':>10} {'RATIO':>7} {'SAVED':>8} {'CODEC'}")
    print(f"  {'-'*75}")

    import json as _json
    for f in COMPRESSED_DIR.iterdir():
        mpath = str(f) + ".dfc.json"
        if pathlib.Path(mpath).exists():
            m = _json.loads(pathlib.Path(mpath).read_text())
            print(f"  {pathlib.Path(m['source']).name:<28} "
                  f"{m['orig_bytes']:>10,} "
                  f"{m['out_bytes']:>10,} "
                  f"{m['compression_ratio']:>7.4f} "
                  f"{m['space_saved_pct']:>7.1f}% "
                  f"  {m['codec'].upper()}")
    print(f"  {'-'*75}")


# ──────────────────────────────────────────────
# RUN ALL DEMOS
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "█"*60)
    print("  DYNAMIC FILE COMPRESSION UTILITY")
    print("  DSA Project | Python | Huffman + Multi-Codec")
    print("█"*60)

    create_sample_files()
    demo_huffman()
    demo_smart_compression()
    demo_verify()
    demo_ratio_report()

    print("\n\n  All demos complete! Check:")
    print("  📁 input_files/       — original files")
    print("  📁 compressed_files/  — compressed + .dfc.json manifests")
    print("  📁 decompressed_files/— recovered originals")
    print("\n  Run CLI:  python cli.py --help")
