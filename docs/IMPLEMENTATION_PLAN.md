# 🗺️ Phase-Wise Implementation Plan (Section 4 — PDF)

---

## Phase 1: Setup

**What to do:** Install Python 3.10+, create virtual environment, install dependencies from `requirements.txt`.

**Why:** Clean environment avoids library conflicts.

**Expected output:** `pip install -r requirements.txt` completes with no errors; `python --version` shows 3.10+.

**Common beginner mistake:** Using Python 2 or a version below 3.10 — f-strings and match statements may break.

---

## Phase 2: File Reading

**What to do:** Open `input_files/huffman_demo.txt` with `open(path, 'r', encoding='utf-8')` and read the full text into a string.

**Why:** All subsequent steps operate on this text string.

**Expected output:** `len(text) == 264` for the sample file. Print first 80 characters to confirm.

**Common beginner mistake:** Opening in binary mode (`'rb'`) — `Counter` on bytes works but loses the character abstraction.

---

## Phase 3: Frequency Table Creation

**What to do:** Call `build_frequency_table(text)` → uses `Counter(text)` internally.

**Why:** Huffman code lengths are derived entirely from character frequencies.

**Expected output:** `{'A': 25, 'B': 5, ' ': 40, ...}` — a dictionary with every character and its count.

**Common beginner mistake:** Not handling empty input — add a `ValueError` guard.

---

## Phase 4: Min-Heap Implementation

**What to do:** Create `HuffmanNode` objects for each character, push all into `heapq`. The `__lt__` method on the node class enables heap ordering by frequency.

**Why:** The heap always gives us the two lowest-frequency nodes in O(log n) time.

**Expected output:** `heapq.heappop(heap).freq == 1` for the rarest character in your sample.

**Common beginner mistake:** Forgetting to define `__lt__` — Python can't compare custom objects for heap ordering by default.

---

## Phase 5: Huffman Tree Creation

**What to do:** Loop: pop two smallest from heap, create parent node with combined frequency, push parent back. Repeat until one node remains — that's the root.

**Why:** This is the greedy algorithm step — the core of Huffman Coding.

**Expected output:** Single root node with `freq == total character count == len(text)`.

**Common beginner mistake:** Off-by-one when heap has exactly 1 element — check `len(heap) > 1` in loop condition.

---

## Phase 6: Huffman Code Generation

**What to do:** DFS traversal of the tree. Going left → append '0'; going right → append '1'. At leaf nodes, record `{char: code}` in a dictionary.

**Why:** The depth of each character in the tree determines its code length — frequent chars are near the root = short codes.

**Expected output:** Space `' '` has a 3-bit code; rare chars like `Q`, `W` have 7-8 bit codes. No code is a prefix of another.

**Common beginner mistake:** Traversing without tracking the current path — always pass `prefix` as a parameter through recursion.

---

## Phase 7: File Compression

**What to do:** For each character in the input text, look up its Huffman code and concatenate → bit string. Then call `bits_to_bytes(bit_string)` → pad to multiple of 8, store padding count in byte[0], return bytes. Write to `.huf` file alongside the frequency table (needed for decompression).

**Why:** Without the frequency table saved, we can't rebuild the tree and decode later.

**Expected output:** `.huf` file appears in `compressed_files/`. A `.dfc.json` manifest records original size, compressed size, and SHA-256.

**Common beginner mistake:** Forgetting to store the frequency table or tree — you cannot decompress without it.

---

## Phase 8: File Decompression

**What to do:** Load `.huf` file → extract frequency table → rebuild Huffman Tree → unpack bytes back to bit string → traverse tree bit-by-bit to recover characters → write output.

**Why:** Proves the algorithm is truly lossless — the recovered file must match original exactly.

**Expected output:** Recovered text matches `huffman_demo.txt` character-for-character.

**Common beginner mistake:** Not stripping padding bits — `bytes_to_bits()` must remove the padding that was added in Phase 7.

---

## Phase 9: Compression Ratio Calculation

**What to do:** After compression, read `orig_bytes` and `out_bytes` from the manifest. Compute:
```python
ratio = out_bytes / orig_bytes
saved = (1 - ratio) * 100
```
Print the compression report table.

**Why:** This is the key metric — it tells you how well the algorithm performed.

**Expected output:**
```
Original  : 2,112 bits
Encoded   : 1,107 bits  →  47.6% saved
```

**Common beginner mistake:** Comparing raw file size to Huffman-encoded bit count without converting — compare bytes to bytes or bits to bits consistently.

---

## Phase 10: GitHub Upload

**What to do:**
1. Create repo on github.com → name: `Dynamic-File-Compression-Utility`
2. `git init && git add . && git commit -m "feat: complete DSA project"`
3. `git remote add origin <your-repo-url>`
4. `git push -u origin main`
5. Upload screenshots to `images/` folder
6. Verify README renders correctly on GitHub

**Why:** GitHub is your proof-of-work portfolio for placements — recruiters will see this.

**Expected output:** GitHub repo page shows README with architecture diagram, badges, sample output, and screenshots.

**Common beginner mistake:** Committing compiled `.pyc` files or large test output files — check your `.gitignore` first.
