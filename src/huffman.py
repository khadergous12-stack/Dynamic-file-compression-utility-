"""
huffman.py — Pure Huffman Coding Engine
DSA Concepts: Binary Tree, Min-Heap (Priority Queue), HashMap (Greedy Algorithm)
"""

import heapq
from collections import Counter
from typing import Dict, Optional


# ──────────────────────────────────────────────
# Node Class — Binary Tree Node for Huffman Tree
# ──────────────────────────────────────────────
class HuffmanNode:
    """
    Each node stores:
      - char  : the character (only leaf nodes have this)
      - freq  : frequency of character or sum of children
      - left  : left child (represents '0')
      - right : right child (represents '1')
    """
    def __init__(self, char: Optional[str], freq: int):
        self.char  = char
        self.freq  = freq
        self.left  = None
        self.right = None

    # Min-Heap comparison: compare by frequency
    def __lt__(self, other: "HuffmanNode") -> bool:
        return self.freq < other.freq

    def __repr__(self):
        return f"HuffmanNode(char={self.char!r}, freq={self.freq})"


# ──────────────────────────────────────────────
# Step 1: Build Frequency Table (HashMap)
# ──────────────────────────────────────────────
def build_frequency_table(text: str) -> Dict[str, int]:
    """
    Counts how often each character appears.
    Uses Python Counter (backed by a HashMap).
    Returns: {'a': 5, 'b': 2, ...}
    """
    if not text:
        raise ValueError("Input text is empty.")
    return dict(Counter(text))


# ──────────────────────────────────────────────
# Step 2: Build Huffman Tree (Min-Heap + Binary Tree)
# ──────────────────────────────────────────────
def build_huffman_tree(freq_table: Dict[str, int]) -> HuffmanNode:
    """
    Greedy algorithm:
      1. Push all chars as leaf nodes into a min-heap.
      2. Repeatedly pop the two smallest, merge into a parent node.
      3. Push the parent back until one node remains (the root).
    """
    heap = [HuffmanNode(char, freq) for char, freq in freq_table.items()]
    heapq.heapify(heap)  # O(n) build

    # Edge case: only one unique character
    if len(heap) == 1:
        only = heapq.heappop(heap)
        root = HuffmanNode(None, only.freq)
        root.left = only
        return root

    while len(heap) > 1:
        left  = heapq.heappop(heap)   # smallest
        right = heapq.heappop(heap)   # second smallest
        merged = HuffmanNode(None, left.freq + right.freq)
        merged.left  = left
        merged.right = right
        heapq.heappush(heap, merged)

    return heapq.heappop(heap)  # root


# ──────────────────────────────────────────────
# Step 3: Generate Huffman Codes (DFS traversal)
# ──────────────────────────────────────────────
def generate_codes(root: HuffmanNode, prefix: str = "", codes: Dict[str, str] = None) -> Dict[str, str]:
    """
    DFS through the Huffman Tree:
      - Going left  → append '0'
      - Going right → append '1'
      - Leaf node   → store code for that character
    """
    if codes is None:
        codes = {}
    if root is None:
        return codes
    if root.char is not None:
        codes[root.char] = prefix or "0"
        return codes
    generate_codes(root.left,  prefix + "0", codes)
    generate_codes(root.right, prefix + "1", codes)
    return codes


# ──────────────────────────────────────────────
# Step 4: Encode Text → Bit String
# ──────────────────────────────────────────────
def encode_text(text: str, codes: Dict[str, str]) -> str:
    """Converts every character to its Huffman binary code."""
    return "".join(codes[ch] for ch in text)


# ──────────────────────────────────────────────
# Step 5: Pack Bit String → Bytes (for file storage)
# ──────────────────────────────────────────────
def bits_to_bytes(bit_string: str) -> bytes:
    """
    Pad bit string to multiple of 8, then pack into bytes.
    First byte stores the number of padding bits added.
    """
    padding = (8 - len(bit_string) % 8) % 8
    bit_string += "0" * padding
    byte_array = bytearray()
    byte_array.append(padding)  # store padding info
    for i in range(0, len(bit_string), 8):
        byte_array.append(int(bit_string[i:i+8], 2))
    return bytes(byte_array)


# ──────────────────────────────────────────────
# Step 6: Unpack Bytes → Bit String (for decompression)
# ──────────────────────────────────────────────
def bytes_to_bits(data: bytes) -> str:
    """Reverses bits_to_bytes: strips padding, returns original bit string."""
    padding = data[0]
    bit_string = "".join(f"{byte:08b}" for byte in data[1:])
    return bit_string[:-padding] if padding else bit_string


# ──────────────────────────────────────────────
# Step 7: Decode Bit String → Original Text
# ──────────────────────────────────────────────
def decode_text(bit_string: str, root: HuffmanNode) -> str:
    """
    Traverses the Huffman Tree using the bit string.
    '0' → go left, '1' → go right.
    On reaching a leaf node, record the character and restart from root.
    """
    result = []
    node = root
    for bit in bit_string:
        node = node.left if bit == "0" else node.right
        if node.char is not None:
            result.append(node.char)
            node = root
    return "".join(result)


# ──────────────────────────────────────────────
# Utility: Print Huffman Codes Table
# ──────────────────────────────────────────────
def print_codes_table(freq_table: Dict[str, int], codes: Dict[str, str]):
    print("\n" + "="*55)
    print(f"{'CHAR':<10} {'FREQ':<10} {'HUFFMAN CODE':<20} {'BITS'}")
    print("="*55)
    for char in sorted(codes, key=lambda c: freq_table[c], reverse=True):
        display = repr(char) if char in ('\n', '\t', ' ') else char
        print(f"{display:<10} {freq_table[char]:<10} {codes[char]:<20} {len(codes[char])}")
    print("="*55)
