# 🗜️ Dynamic File Compression Utility

> **A smart, cross-platform Python compressor that auto-selects the best lossless codec (gzip/bz2/lzma/zstd/brotli) per file type and content — featuring Huffman Coding as the DSA core, streaming compression, dictionary training, SHA-256 verification, and a full CLI.**

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![DSA](https://img.shields.io/badge/DSA-Huffman%20%7C%20MinHeap%20%7C%20HashMap-green)
![Codecs](https://img.shields.io/badge/Codecs-zstd%20%7C%20brotli%20%7C%20gzip%20%7C%20bz2%20%7C%20lzma-orange)
![Tests](https://img.shields.io/badge/Tests-20%20passed-brightgreen)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## 📌 What is a Dynamic File Compression Utility?

### Simple Explanation
A file compressor that is "dynamic" because it does not use one fixed method. It first **looks at your file** (what type it is, how repetitive the content is) and then **picks the best compression method automatically**. You do not need to know anything about codecs — just give it a file and it handles the rest.

### Technical Explanation
A pipeline of four stages: **Detector → Strategy → Compressor → Verifier**.
- **Detector** reads magic bytes, computes Shannon entropy, and guesses MIME type.
- **Strategy** maps those signals to `{codec, level, chunk_size}` (e.g., logs → zstd-8, images → store as-is).
- **Compressor** streams data through the chosen codec in memory-safe chunks, writing a `.dfc.json` manifest.
- **Verifier** decompresses to a temp file and checks SHA-256 against the manifest to confirm lossless round-trip.
- **Huffman Coding** is embedded as the DSA teaching core — a from-scratch implementation of the classic greedy binary-tree algorithm.

### What Problem Does It Solve?
Storage costs money. Log files, JSON exports, CSV dumps, and backup archives bloat fast. A single fixed codec applied to all files is wasteful — compressing a `.log` file with lzma wastes CPU; compressing a `.png` at all wastes time. This utility solves both problems with content-aware auto-selection.

### Why Is File Compression Important?
- Saves storage space (cloud storage = real dollars)
- Faster data transfer over networks
- Smaller CI/CD artifact sizes
- Efficient log archiving and data lake cold storage
- Reduces egress costs in cloud pipelines

### How Compression Reduces File Size
Instead of storing each character as a fixed 8-bit ASCII code, Huffman Coding assigns **variable-length codes** — frequent characters get short codes (2-3 bits), rare characters get long ones. The result: the same content encoded in fewer total bits.

### How Huffman Coding Is Used
1. Count how often each character appears → **frequency table (HashMap)**
2. Insert all characters into a **Min-Heap (Priority Queue)** ordered by frequency
3. Repeatedly extract the two smallest, merge into a parent → builds the **Huffman Tree (Binary Tree)**
4. DFS traversal of the tree assigns binary codes: left=0, right=1
5. Encode the file using those codes → pack bits into bytes → compressed output

### DSA Concepts Demonstrated
| Concept | Where |
|---|---|
| Huffman Tree (Binary Tree) | `src/huffman.py` |
| Min-Heap / Priority Queue | `heapq` in Huffman Tree construction |
| HashMap / Dictionary | Frequency table + code lookup |
| Greedy Algorithm | Always merge two lowest-frequency nodes |
| DFS Tree Traversal | `generate_codes()` — path from root to leaf = code |
| Bit Manipulation | Pack variable-length codes into fixed-width bytes |
| Streaming / Chunked I/O | Memory-safe large-file compression |

---

## 🔄 Compression Workflow

```
input file
    │
    ▼ read file
    ▼ calculate character frequency  →  {'A':25, ' ':40, 'E':27}
    ▼ build min-heap                 →  priority queue (heapq)
    ▼ build Huffman tree             →  greedy merge until 1 root node
    ▼ generate binary codes (DFS)   →  'A'=000, ' '=110, 'E'=010
    ▼ encode text → bit string
    ▼ pack bits → bytes (store padding in byte[0])
    ▼ write compressed file + .dfc.json manifest
    ▼ decompress → decode bit string → traverse tree
    ✅ original file recovered — SHA-256 verified
```

---

## 🏗️ Architecture

```
INPUT FILE
    │
    ▼
┌──────────────────────────────┐
│  DETECTOR  (detector.py)     │  ← magic bytes, MIME, entropy, text_ratio
└─────────────┬────────────────┘
              │
              ▼
┌──────────────────────────────┐
│  STRATEGY  (strategy.py)     │  ← maps signals → {codec, level, chunk}
└─────────────┬────────────────┘
              │
    ┌─────────┴──────────────────────┐
    │                                │
    ▼                                ▼
Huffman Core (huffman.py)    Multi-Codec Streaming (compress.py)
  FreqTable → MinHeap           zstd / brotli / gzip / bz2 / lzma
  → HuffmanTree                 store (already-compressed files)
  → Binary Codes (DFS)
  → Encode → Pack Bytes
    │
    ▼
COMPRESSED FILE  +  .dfc.json MANIFEST
    │
    ▼
┌──────────────────────────────┐
│  VERIFIER  (verify.py)       │  ← decompress → SHA-256 check
└──────────────────────────────┘
    │
    ▼
✅ ORIGINAL FILE RECOVERED
```

---

## 🗂️ Folder Structure

```
Dynamic-File-Compression-Utility/
│
├── src/
│   ├── huffman.py        # DSA core: Node class, MinHeap, HuffmanTree, DFS codes
│   ├── detector.py       # Magic bytes, entropy, MIME detection
│   ├── strategy.py       # Codec + level selection engine
│   ├── compress.py       # All codec streaming compressors + manifest
│   ├── verify.py         # Decompressor + SHA-256 integrity verifier
│   ├── archive.py        # Batch folder → tar.zst compressor
│   └── dict_train.py     # Optional zstd dictionary trainer
│
├── input_files/           # Sample .txt / .log / .json input files
├── compressed_files/      # Output compressed files + .dfc.json manifests
├── decompressed_files/    # Recovered originals after decompression
├── outputs/               # Benchmark reports, ratio CSVs
├── images/                # Terminal screenshots for GitHub
├── docs/
│   ├── INTERVIEW_PREP.md  # 10 interview Q&A with technical + HR answers
│   └── DAY_WISE_PLAN.md   # Commit plan for 6-day proof building
│
├── main.py                # Full demo runner — run this first!
├── cli.py                 # argparse CLI (compress/decompress/verify/benchmark)
├── test_dfc.py            # pytest suite — 20 tests
├── requirements.txt
├── .gitignore
└── README.md
```

**Why each folder?**
- `input_files/` — source files you want to compress; checked into Git as samples
- `compressed_files/` — output goes here alongside `.dfc.json` manifests
- `decompressed_files/` — recovered files after verify; proves lossless round-trip
- `outputs/` — benchmark CSVs and ratio reports for GitHub proof
- `images/` — terminal screenshots to paste into README
- `docs/` — interview prep and proof-building plan
- `src/` — all modular source files; each file has one responsibility

---

## ⚙️ Installation Guide

### Requirements
- Python 3.10 or higher
- pip (comes with Python)

### Step 1 — Clone or download the project
```bash
git clone https://github.com/khadergous12-stack/Dynamic-File-Compression-Utility.git
cd Dynamic-File-Compression-Utility
```

### Step 2 — Install dependencies

**Windows:**
```cmd
pip install -r requirements.txt
```

**Mac / Linux:**
```bash
pip3 install -r requirements.txt
```

If you get a system Python error on Linux:
```bash
pip install -r requirements.txt --break-system-packages
```

### Step 3 — Run the project

**Windows / Mac / Linux (same command):**
```bash
python main.py
```

### Libraries Used
| Library | Purpose |
|---|---|
| `zstandard` | zstd streaming codec |
| `brotli` | brotli compression |
| `xxhash` | fast hashing (optional) |
| `pytest` | test runner |
| `pillow` | screenshot generation |
| `heapq` | min-heap (stdlib) |
| `hashlib` | SHA-256 (stdlib) |
| `argparse` | CLI (stdlib) |

---

## 🚀 How to Run

### Run full demo
```bash
python main.py
```

### CLI commands
```bash
# Compress a file — auto mode (picks best codec)
python cli.py compress input_files/server.log

# Compress with a specific mode
python cli.py compress input_files/data.json --mode max

# Huffman Coding mode (DSA core)
python cli.py compress input_files/huffman_demo.txt --mode huffman

# Decompress
python cli.py decompress compressed_files/server.log.zst

# Verify SHA-256 round-trip
python cli.py verify compressed_files/server.log.zst.dfc.json

# Show file type + chosen strategy
python cli.py info input_files/server.log

# Benchmark all codecs on one file
python cli.py benchmark input_files/server.log

# Compress an entire folder
python cli.py archive input_files/ --level 8

# Train a zstd dictionary
python cli.py train-dict --glob "input_files/*.log"
```

### Run tests
```bash
pytest test_dfc.py -v
```

### Expected terminal output (compress)
```
  Compressing: input_files/server.log  [mode=auto]

  FILE DETECTION REPORT
  Path       : input_files/server.log
  Size       : 36,492 bytes
  Entropy    : 4.998 / 8.000
  Text Ratio : 100.0%

  COMPRESSION STRATEGY
  Codec: ZSTD  |  Level: 8  |  Chunk: 4096KB

  COMPRESSION REPORT
  Original   : 36,492 bytes
  Compressed :  1,853 bytes
  Ratio      : 0.0508  (94.9% saved)
  SHA-256    : b3ebb7e94a42...
```

---

## 📊 Sample Output

### Huffman Codes Table
```
CHAR   FREQ   HUFFMAN CODE   BITS
' '    40     110            3
E      27     010            3
A      25     000            3
T      20     1010           4
R      17     1000           4
O      12     11111          5
...
Original : 2,112 bits
Encoded  : 1,107 bits  →  47.6% saved ✅
```

### Benchmark — server.log (36 KB)
```
MODE       CODEC   ORIG      COMP     RATIO   SAVED    TIME
fast       zstd    36,492    1,974    0.054   94.6%   0.005s
balanced   zstd    36,492    1,875    0.051   94.9%   0.003s
max        lzma    36,492    1,396    0.038   96.2%   0.046s
huffman    huff    36,492   23,306    0.639   36.1%   0.014s
```

### Verification Output
```
  INTEGRITY VERIFICATION
  Manifest : compressed_files/server.log.zst.dfc.json
  Result   : ✅ PASS — Round-trip SHA-256 matched!
```

---

## 🖼️ Screenshots

| Screenshot | What It Shows |
|---|---|
| `images/screenshot_01_huffman.png` | Huffman codes table — char, freq, binary code, bits |
| `images/screenshot_02_compression.png` | Compression report — codec, ratio, SHA-256 |
| `images/screenshot_03_test.png` | pytest results — 20 passed |
| `images/screenshot_04_benchmark.png` | Benchmark — all codecs compared |

---

## 🎓 Learning Outcomes

- Implemented **Huffman Coding** from scratch using Min-Heap and Binary Tree
- Understood **Greedy Algorithms** — local optimal merges produce globally optimal tree
- Practised **file I/O, bit manipulation**, and byte packing/unpacking
- Built a **modular Python project** following single-responsibility principle
- Designed a **CLI tool** usable in scripts, CI/CD, and daily workflows
- Wrote **pytest test cases** covering DSA correctness and round-trip integrity
- Learned how **entropy and file content** determine compressibility
- Understood **space/speed trade-offs** across lossless codecs

---

## 🧪 Tests — 20 Passed

```
TestHuffmanCore::test_frequency_table_counts          PASSED
TestHuffmanCore::test_frequency_table_empty_raises    PASSED
TestHuffmanCore::test_huffman_tree_single_char        PASSED
TestHuffmanCore::test_huffman_codes_prefix_free       PASSED
TestHuffmanCore::test_huffman_roundtrip_short         PASSED
TestHuffmanCore::test_huffman_roundtrip_long          PASSED
TestHuffmanCore::test_huffman_frequent_char_shorter   PASSED
TestHuffmanCore::test_huffman_all_ascii               PASSED
TestCompressRoundtrip::test_huffman_text_file         PASSED
TestCompressRoundtrip::test_zstd_text_file            PASSED
TestCompressRoundtrip::test_lzma_max_mode             PASSED
TestCompressRoundtrip::test_balanced_mode             PASSED
TestCompressRoundtrip::test_compression_ratio         PASSED
TestCompressRoundtrip::test_manifest_fields           PASSED
TestDetector::test_text_file_high_text_ratio          PASSED
TestDetector::test_random_binary_low_text_ratio       PASSED
TestDetector::test_entropy_random_near_8              PASSED
TestStrategy::test_fast_mode_always_zstd              PASSED
TestStrategy::test_max_mode_always_lzma               PASSED
TestStrategy::test_huffman_mode                       PASSED
                        20 passed in 0.15s ✅
```

---

## 🔟 GitHub Upload Steps

### Best Repository Name
`Dynamic-File-Compression-Utility`

### Description
Smart multi-codec file compressor with Huffman Coding DSA core | Python | zstd | lzma | brotli | Placement Project

### Commands
```bash
git init
git add .
git commit -m "feat: Dynamic File Compression Utility — Huffman + Multi-Codec DSA Project"
git branch -M main
git remote add origin https://github.com/khadergous12-stack/Dynamic-File-Compression-Utility.git
git push -u origin main
```

### GitHub Topics (Tags)
`python` `dsa` `huffman-coding` `file-compression` `greedy-algorithm` `binary-tree` `min-heap` `zstd` `lzma` `cli-tool` `placement-prep` `brotli`

---

## 💼 Interview Preparation

**Q1. Explain your project.**
> I built a smart file compressor that automatically selects the best lossless codec based on content type. The DSA core is Huffman Coding — I built the frequency table (HashMap), constructed the tree using a Min-Heap (priority queue), and generated prefix-free codes via DFS traversal. The utility also supports zstd, brotli, gzip, bz2, and lzma with streaming compression. Every file gets a SHA-256 manifest for verified lossless round-trip decompression.

**Q2. What problem does this project solve?**
> Storage and transfer costs grow with data volume. One codec at a fixed level wastes either ratio or speed. This utility auto-detects file content and picks the right codec + level — achieving up to 96% compression on repetitive files like server logs.

**Q3. Which algorithm did you use?**
> Huffman Coding — a greedy, lossless data compression algorithm that assigns shorter codes to frequent characters and longer codes to rare ones.

**Q4. Why is Huffman Coding called a greedy algorithm?**
> At each step, it picks the two nodes with the lowest frequency from the min-heap and merges them. This locally optimal choice leads to a globally optimal prefix-free code tree.

**Q5. What data structures did you use?**
> HashMap (frequency table), Min-Heap / Priority Queue (heapq), Binary Tree (HuffmanNode), Dictionary (code lookup), and Bytearray (bit packing).

**Q6. What is a Huffman Tree?**
> A binary tree where every leaf holds a character. The path from root to leaf — left=0, right=1 — is that character's binary code. No code is a prefix of another, so decoding is always unambiguous.

**Q7. What is lossless compression?**
> The original file can be recovered bit-for-bit after decompression. We verify this with SHA-256: if the hash of the decompressed file matches the manifest hash, the round-trip is confirmed lossless.

**Q8. How do you calculate the compression ratio?**
> `ratio = compressed_size / original_size`. A ratio of 0.05 means 95% space saved. For server.log (36 KB), zstd achieves 0.0508 = 94.9% saved.

**Q9. What challenges did you face?**
> Building a prefix-free Huffman Tree, handling bit padding (encoded bits don't always divide evenly into bytes), decompressing exactly to original length, and making large-file compression memory-safe via streaming chunks.

**Q10. How can this project be improved?**
> Parallel frame compression (multiple CPU cores), zstd dictionary training for repetitive corpora, AES-GCM encryption after compression, a GUI dashboard with compression ratio charts, and cloud streaming support for S3/GCS.

---

## 👨‍💻 Author

**Khadergouse Savanur**
Computer Science Student | GM University
*Placement Preparation — Indian Institute of Placement (EDC, IIT Delhi)*
**Mentor: Umesh Yadav Sir**

GitHub: [@khadergous12-stack](https://github.com/khadergous12-stack)

---

## ⭐ GitHub Topics
`python` `dsa` `huffman-coding` `file-compression` `greedy-algorithm` `binary-tree` `min-heap` `zstd` `lzma` `cli-tool` `placement-prep`
