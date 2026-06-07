# 🎯 Interview Preparation — Dynamic File Compression Utility

**10 Questions exactly as specified in the project PDF, with HR + Technical answers.**

---

## Q1. Explain your project.

**HR / Simple Answer:**
> I built a file compression tool in Python that reads an input file, calculates character frequencies, builds a Huffman Tree using a priority queue (min heap), generates binary codes for each character, compresses the file, and can also decompress it back to the original content. It also auto-selects the best modern codec (zstd, brotli, gzip, bz2, lzma) based on the file's content type.

**Technical Answer:**
> The project is a Detector → Strategy → Compressor → Verifier pipeline. The Huffman DSA core reads the file, builds a frequency table (HashMap), constructs a binary Huffman Tree via a greedy min-heap algorithm, performs DFS traversal to generate prefix-free codes, encodes the text to a bit string, and packs it into bytes. The verifier confirms lossless round-trip via SHA-256 checksum stored in a `.dfc.json` manifest file. The multi-codec layer supports streaming compression for large files using zstd, brotli, gzip, bz2, and lzma.

---

## Q2. What problem does this project solve?

**Answer:**
> This project solves the problem of reducing file size by encoding frequently occurring characters with shorter binary codes and less frequent characters with longer binary codes. This saves storage space and improves data transfer efficiency. The dynamic auto-selection further solves the problem of manually choosing the right codec — a text log file compresses 94.9% with zstd, while an image should not be recompressed at all.

---

## Q3. Which algorithm did you use for compression?

**Answer:**
> I used **Huffman Coding**, which is a greedy algorithm used for lossless data compression. It builds an optimal prefix-free code by always merging the two least-frequent nodes first. I also integrated modern streaming codecs — zstd, brotli, gzip, bz2, and lzma — for production-grade compression.

---

## Q4. Why is Huffman Coding called a greedy algorithm?

**Answer:**
> Huffman Coding is called greedy because at each step, it selects the **two characters or nodes with the lowest frequency** from the min-heap and combines them into a parent node. This local optimal choice — always picking the smallest available — leads to a globally optimal encoding. The resulting tree guarantees no other prefix-free code can produce fewer total bits for the same character frequency distribution.

---

## Q5. What data structures did you use in this project?

**Answer:**

| Data Structure | Role |
|---|---|
| **HashMap (Counter)** | Store and look up character frequencies |
| **Min-Heap (heapq)** | Priority queue — always extract lowest-frequency nodes |
| **Binary Tree (HuffmanNode)** | Store the Huffman encoding structure |
| **Dictionary** | Map each character to its binary code string |
| **Bytearray** | Pack variable-length bit codes into fixed 8-bit bytes |

---

## Q6. What is a Huffman Tree?

**Answer:**
> A Huffman Tree is a **full binary tree** where each leaf node represents a character and its frequency, and every internal node stores the sum of its children's frequencies. The **path from the root to a leaf** spells out that character's binary code — going left appends 0, going right appends 1. This construction guarantees **prefix-free codes**: no code is a prefix of another, which makes decoding perfectly unambiguous.

---

## Q7. What is lossless compression?

**Answer:**
> Lossless compression means the original data can be **perfectly recovered** after decompression — not a single bit is lost or changed. Huffman Coding is lossless because we store the frequency table (or the tree structure) alongside the compressed data, so the tree can be rebuilt and every character decoded exactly. We verify this by computing SHA-256 of the original file, storing it in the `.dfc.json` manifest, and re-checking it after decompression.

---

## Q8. How do you calculate the compression ratio?

**Answer:**
```
compression_ratio = compressed_file_size / original_file_size
space_saved_pct   = (1 - compression_ratio) × 100
```
> A ratio of 0.05 means the compressed file is 5% the size of the original — 95% saved. For `server.log` (36,492 bytes), zstd achieves 1,853 bytes → ratio 0.0508 → **94.9% saved**. The `.dfc.json` manifest records both values automatically after every compression.

---

## Q9. What challenges did you face in this project?

**Answer:**
1. **Prefix-free codes** — Ensuring no code is a prefix of another (solved by the structure of the Huffman Tree itself; verified with a test).
2. **Bit padding** — Encoded bits don't always divide evenly into bytes; I store the padding count in byte[0] so the decompressor knows how many trailing bits to ignore.
3. **Single-character edge case** — A file with only one unique character has no tree edges; I explicitly assign code `"0"` for this case.
4. **Large-file streaming** — Instead of loading the whole file into memory, I read in chunks (1–4 MB) to handle multi-gigabyte files.
5. **Lossless verification** — Making absolutely sure decompression recovers bit-for-bit original using SHA-256 round-trip check.

---

## Q10. How can this project be improved further?

**Answer:**
1. **Multi-core parallel frames** — Split large files into independent zstd frames, compress in parallel workers, merge output. Near-linear CPU scaling.
2. **zstd Dictionary Training** — Train a small shared dictionary from a domain corpus (logs, JSON schemas). Dramatically improves ratio for many small similar files.
3. **Cloud Streaming** — Read/write directly from S3/GCS via ranged requests and multipart upload — no local copy needed.
4. **Encryption** — Layer AES-GCM envelope encryption after compression; key management via KMS.
5. **Content-defined deduplication** — Rabin fingerprinting to find duplicate chunks before compression, reducing redundancy further.
6. **GUI Dashboard** — Show entropy heatmap, codec comparison chart, and compression timeline visually.
7. **Hardware Offload** — Use Intel ISA-L or GPU-accelerated codecs for data center–scale pipelines.

---

## 📊 DSA Complexity Analysis

| Operation | Time | Space |
|---|---|---|
| Build frequency table | O(n) | O(k) |
| Build min-heap | O(k) | O(k) |
| Build Huffman Tree | O(k log k) | O(k) |
| Generate codes (DFS) | O(k) | O(k) |
| Encode text | O(n) | O(n) |
| Decode text | O(n) | O(n) |
| **Overall** | **O(n + k log k)** | **O(n + k)** |

*n = characters in file, k = unique characters (max 256 for ASCII)*
