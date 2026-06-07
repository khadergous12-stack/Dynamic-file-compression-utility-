# 📅 Day-Wise Proof Building Plan (Section 12 — PDF)

---

## Day 1 — Setup + File Reading

**What to do:**
- Install Python 3.10+, run `pip install -r requirements.txt`
- Create the full folder structure (input_files, src, compressed_files, etc.)
- Write `src/huffman.py` — `HuffmanNode` class only (char, freq, left, right, `__lt__`)
- Create `input_files/huffman_demo.txt` with a sample sentence containing repeated characters

**Why:** Understanding the Node class is the foundation of the Binary Tree.

**Expected output:** Project folder opens with no errors, node prints correctly.

**Common beginner mistake:** Forgetting `__lt__` on HuffmanNode — heapq will crash comparing nodes.

**What to commit:**
```bash
git add .
git commit -m "Day 1: project scaffold, HuffmanNode class, sample input file"
```

**Screenshot to save:** Project folder tree (`ls -R` or file explorer), `huffman_demo.txt` open in editor.

---

## Day 2 — Frequency Table

**What to do:**
- Implement `build_frequency_table(text)` in `src/huffman.py`
- Use Python `Counter` (backed by a HashMap)
- Print the frequency table to terminal in sorted order

**Why:** Frequency table is the input to the Huffman algorithm; determines which characters get short codes.

**Expected output:** Terminal prints `{'A': 25, ' ': 40, 'E': 27, ...}` for your sample file.

**Common beginner mistake:** Counting bytes instead of characters — use `text`, not `binary read`.

**What to commit:**
```bash
git add src/huffman.py
git commit -m "Day 2: character frequency table using Counter (HashMap)"
```

**Screenshot to save:** Terminal showing character → frequency mapping for huffman_demo.txt.

---

## Day 3 — Min-Heap + Huffman Tree

**What to do:**
- Implement `build_huffman_tree(freq_table)` using `heapq`
- Push all chars as leaf nodes into heap
- Loop: pop two smallest, merge into parent, push back
- Print root node frequency to verify

**Why:** The greedy min-heap build is the core DSA concept — always merge cheapest two nodes.

**Expected output:** `root.freq == sum of all character frequencies` (should match total character count).

**Common beginner mistake:** Forgetting the single-character edge case (file has only one unique char).

**What to commit:**
```bash
git add src/huffman.py
git commit -m "Day 3: min-heap priority queue and Huffman Tree construction"
```

**Screenshot to save:** Terminal showing root frequency equals total characters.

---

## Day 4 — Code Generation + Compression

**What to do:**
- Implement `generate_codes(root)` — DFS traversal, left=0, right=1
- Implement `encode_text(text, codes)` → bit string
- Implement `bits_to_bytes(bit_string)` → byte-packed bytes
- Print full Huffman codes table (char, freq, code, bits)
- Compress huffman_demo.txt → huffman_demo.huf

**Why:** DFS traversal creates the prefix-free codes; bit packing turns them into a real file.

**Expected output:** Codes table showing frequent chars (like space, E, A) with 3-bit codes; rare chars with 7-8 bit codes.

**Common beginner mistake:** Not storing padding count — decompressor will decode extra bits at the end.

**What to commit:**
```bash
git add src/huffman.py src/compress.py compressed_files/
git commit -m "Day 4: DFS code generation, bit encoding, byte packing, .huf file created"
```

**Screenshot to save:** Full Huffman codes table with bit lengths, compressed file in file explorer.

---

## Day 5 — Decompression + Verification

**What to do:**
- Implement `bytes_to_bits(packed)` → bit string
- Implement `decode_text(bit_string, root)` → original text
- Implement `verify()` — SHA-256 round-trip check
- Run full compress → decompress → verify chain
- Confirm: recovered text == original text

**Why:** Proves the algorithm is lossless — the most important correctness guarantee.

**Expected output:** Terminal prints `Round-trip match: ✅ YES` and `✅ PASS — Round-trip SHA-256 matched!`

**Common beginner mistake:** Forgetting to trim the recovered text to original length (padding adds extra decoded chars).

**What to commit:**
```bash
git add src/huffman.py src/verify.py decompressed_files/
git commit -m "Day 5: decompressor, SHA-256 verifier, lossless round-trip confirmed"
```

**Screenshot to save:** Terminal showing ✅ PASS, decompressed file in decompressed_files/ folder.

---

## Day 6 — Compression Ratio + GitHub Documentation

**What to do:**
- Run `python main.py` — full demo with ratio report table
- Run `python cli.py benchmark input_files/server.log` — compare all codecs
- Run `pytest test_dfc.py -v` → confirm 20 passed
- Take all 4 screenshots and save to `images/`
- Push everything to GitHub

**Why:** GitHub proof of work is the final deliverable — README + screenshots + code + tests.

**Expected output:** Benchmark table showing zstd at 94.9%, lzma at 96.2%. Tests: 20 passed in 0.15s.

**What to commit:**
```bash
git add .
git commit -m "Day 6: multi-codec benchmark, 20 tests passed, README + screenshots — project complete"
git push -u origin main
```

**Screenshots to save:**
1. Full project folder tree (terminal `ls -R` or file explorer)
2. `input_files/huffman_demo.txt` open in editor
3. Terminal: Huffman codes table
4. Terminal: compression report (ratio, bytes, SHA-256)
5. Terminal: `pytest test_dfc.py -v` → 20 passed
6. Terminal: benchmark table across all modes
7. GitHub repo page (browser screenshot)
8. Compressed file shown in `compressed_files/` folder
9. Decompressed file shown in `decompressed_files/` folder

---

## GitHub Repository Setup

```bash
# First time setup
git init
git add .
git commit -m "feat: Dynamic File Compression Utility — Huffman + Multi-Codec DSA Project"
git branch -M main
git remote add origin https://github.com/khadergous12-stack/Dynamic-File-Compression-Utility.git
git push -u origin main

# Subsequent pushes
git add .
git commit -m "your commit message"
git push
```

**Repo name:** `Dynamic-File-Compression-Utility`
**Description:** Smart multi-codec file compressor with Huffman Coding DSA core | Python | zstd | lzma | Placement Project
**Topics:** `python` `dsa` `huffman-coding` `file-compression` `greedy-algorithm` `binary-tree` `min-heap` `zstd` `placement-prep`
