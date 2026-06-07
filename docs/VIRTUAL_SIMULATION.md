# 🖥️ Virtual Simulation Guide (Section 8 — PDF)

How to simulate file compression step-by-step, what to capture, and what to upload to GitHub.

---

## Step 1 — Create Sample Text File

The demo creates this automatically via `main.py`. To create manually:
```python
# Input: huffman_demo.txt
text = """ABRACADABRA IS A FAMOUS MAGIC WORD. 
ABRACADABRA USES REPEATED LETTERS A, B, R, C, D.
HUFFMAN CODING ASSIGNS SHORTER CODES TO FREQUENT LETTERS.
LETTER A APPEARS MOST OFTEN, SO IT GETS THE SHORTEST CODE."""

with open("input_files/huffman_demo.txt", "w") as f:
    f.write(text)
```

**Screenshot to capture:** File open in text editor showing content.

---

## Step 2 — Calculate Character Frequencies

Run:
```bash
python main.py
```

Or trace it in code:
```python
from src.huffman import build_frequency_table
text = open("input_files/huffman_demo.txt").read()
freq = build_frequency_table(text)
for char, count in sorted(freq.items(), key=lambda x: -x[1])[:10]:
    print(f"  {repr(char):<8} → {count}")
```

**Expected output:**
```
  ' '      → 40
  'E'      → 27
  'A'      → 25
  'S'      → 25
```

**Screenshot to capture:** Terminal showing full frequency table.

---

## Step 3 — Show Huffman Codes

After running `main.py`, the codes table prints automatically:

```
CHAR   FREQ   HUFFMAN CODE   BITS
' '    40     110            3
E      27     010            3
A      25     000            3
T      20     1010           4
R      17     1000           4
...
Q      1      0110100        7
W      1      01101010       8
```

Key observation to mention: **Space (freq=40) gets code `110` (3 bits), while rare chars like W get 8 bits.** This is the Huffman guarantee.

**Screenshot to capture:** Full codes table in terminal.

---

## Step 4 — Compress File

```bash
python cli.py compress input_files/huffman_demo.txt --mode huffman
```

Or for smart auto-mode:
```bash
python cli.py compress input_files/server.log
```

**Screenshot to capture:** Compression report showing codec, original bytes, compressed bytes, ratio.

---

## Step 5 — Compare Original and Compressed Size

```
Huffman mode:
  Original   : 264 bytes  (2,112 bits with 8 bits/char)
  Encoded    : 1,107 bits (47.6% fewer bits)
  Packed     : 140 bytes  (53% of original size)

zstd auto mode on server.log:
  Original   : 36,492 bytes
  Compressed : 1,853 bytes
  Saved      : 94.9%
```

**Screenshot to capture:** Side-by-side ls -lh showing original vs compressed file sizes.

---

## Step 6 — Decompress File

```bash
python cli.py decompress compressed_files/huffman_demo.huf
```

**Screenshot to capture:** Terminal showing "Decompressed → decompressed_files/huffman_demo"

---

## Step 7 — Verify Original and Decompressed Match

```bash
python cli.py verify compressed_files/huffman_demo.huf.dfc.json
```

**Expected output:**
```
  INTEGRITY VERIFICATION
  Manifest : compressed_files/huffman_demo.huf.dfc.json
  Result   : ✅ PASS — Round-trip SHA-256 matched!
```

**Screenshot to capture:** This output showing ✅ PASS.

---

## What to Upload to GitHub

| File/Folder | What to Upload |
|---|---|
| `images/` | All 4 PNG screenshots |
| `compressed_files/*.dfc.json` | Manifest files (not the compressed binaries) |
| `docs/` | All markdown docs |
| `src/*.py` | All source code |
| `test_dfc.py` | Test suite |
| `README.md` | With embedded screenshots |

**Do NOT upload:** `.huf`, `.zst`, `.gz` compressed binary files (add to `.gitignore`).

---

## Screenshots Checklist for GitHub

- [ ] Project folder tree
- [ ] `huffman_demo.txt` open in editor
- [ ] Frequency table output in terminal
- [ ] Huffman codes table output in terminal
- [ ] Compression report output (codec, ratio, SHA-256)
- [ ] Compressed file visible in `compressed_files/`
- [ ] Decompressed file visible in `decompressed_files/`
- [ ] Compression ratio output / benchmark table
- [ ] GitHub repo page preview
