"""
test_dfc.py — Test Suite for Dynamic File Compression Utility
Run with: pytest test_dfc.py -v
Tests: Huffman DSA correctness, round-trip integrity, all codecs
"""

import os
import sys
import pathlib
import random
import string
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from src.huffman import (
    build_frequency_table, build_huffman_tree, generate_codes,
    encode_text, decode_text, bits_to_bytes, bytes_to_bits
)
from src.compress import compress_file
from src.verify   import verify, decompress
from src.detector import detect, sample_entropy
from src.strategy import choose_strategy


# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────
TMP = pathlib.Path("test_tmp")
TMP.mkdir(exist_ok=True)


def make_text_file(name: str, content: str) -> str:
    p = TMP / name
    p.write_text(content, encoding="utf-8")
    return str(p)


def make_binary_file(name: str, size: int = 10_000) -> str:
    p = TMP / name
    p.write_bytes(os.urandom(size))
    return str(p)


def cleanup(path: str):
    for f in pathlib.Path(path).parent.glob(pathlib.Path(path).name + "*"):
        f.unlink(missing_ok=True)


# ──────────────────────────────────────────────
# 1. Huffman DSA Unit Tests
# ──────────────────────────────────────────────
class TestHuffmanCore:

    def test_frequency_table_counts(self):
        freq = build_frequency_table("aabbbc")
        assert freq["a"] == 2
        assert freq["b"] == 3
        assert freq["c"] == 1

    def test_frequency_table_empty_raises(self):
        with pytest.raises(ValueError):
            build_frequency_table("")

    def test_huffman_tree_single_char(self):
        freq = {"a": 5}
        root = build_huffman_tree(freq)
        codes = generate_codes(root)
        assert "a" in codes
        assert codes["a"] == "0"

    def test_huffman_codes_prefix_free(self):
        """No code should be a prefix of another code (prefix-free property)."""
        text = "ABRACADABRA"
        freq = build_frequency_table(text)
        root = build_huffman_tree(freq)
        codes = generate_codes(root)
        code_list = list(codes.values())
        for i, c1 in enumerate(code_list):
            for j, c2 in enumerate(code_list):
                if i != j:
                    assert not c2.startswith(c1), f"{c1!r} is prefix of {c2!r}"

    def test_huffman_roundtrip_short(self):
        text = "HELLO WORLD"
        freq = build_frequency_table(text)
        root = build_huffman_tree(freq)
        codes = generate_codes(root)
        bits = encode_text(text, codes)
        packed = bits_to_bytes(bits)
        recovered_bits = bytes_to_bits(packed)
        recovered = decode_text(recovered_bits, root)[:len(text)]
        assert recovered == text

    def test_huffman_roundtrip_long(self):
        text = "ABRACADABRA " * 200 + "MAGIC WORDS " * 100
        freq = build_frequency_table(text)
        root = build_huffman_tree(freq)
        codes = generate_codes(root)
        bits = encode_text(text, codes)
        packed = bits_to_bytes(bits)
        recovered_bits = bytes_to_bits(packed)
        recovered = decode_text(recovered_bits, root)[:len(text)]
        assert recovered == text

    def test_huffman_frequent_char_shorter_code(self):
        """A more frequent character should get a shorter or equal-length code."""
        freq = {"a": 100, "b": 5, "c": 3}
        root = build_huffman_tree(freq)
        codes = generate_codes(root)
        assert len(codes["a"]) <= len(codes["b"])
        assert len(codes["a"]) <= len(codes["c"])

    def test_huffman_all_ascii(self):
        text = string.printable[:50] * 10
        freq = build_frequency_table(text)
        root = build_huffman_tree(freq)
        codes = generate_codes(root)
        bits = encode_text(text, codes)
        packed = bits_to_bytes(bits)
        recovered = decode_text(bytes_to_bits(packed), root)[:len(text)]
        assert recovered == text


# ──────────────────────────────────────────────
# 2. File Compression Round-Trip Tests
# ──────────────────────────────────────────────
class TestCompressRoundtrip:

    def test_huffman_text_file(self):
        src = make_text_file("huf_test.txt", "ABRACADABRA\n" * 100)
        man = compress_file(src, mode="huffman")
        assert verify(man["output"] + ".dfc.json")
        cleanup(man["output"])

    def test_zstd_text_file(self):
        src = make_text_file("zstd_test.txt", "logline info data\n" * 500)
        man = compress_file(src, mode="fast")
        assert man["codec"] == "zstd"
        assert verify(man["output"] + ".dfc.json")
        cleanup(man["output"])

    def test_lzma_max_mode(self):
        src = make_text_file("lzma_test.txt", "compress me deeply\n" * 300)
        man = compress_file(src, mode="max")
        assert man["codec"] == "lzma"
        assert verify(man["output"] + ".dfc.json")
        cleanup(man["output"])

    def test_balanced_mode(self):
        src = make_text_file("bal_test.txt", "balanced compression test\n" * 400)
        man = compress_file(src, mode="balanced")
        assert verify(man["output"] + ".dfc.json")
        cleanup(man["output"])

    def test_compression_ratio_below_one_for_text(self):
        src = make_text_file("ratio_test.txt", "AAAAAABBBBBBCCCCCC\n" * 200)
        man = compress_file(src, mode="fast")
        assert man["compression_ratio"] < 1.0, "Should compress repetitive text"
        cleanup(man["output"])

    def test_manifest_fields_present(self):
        src = make_text_file("manifest_test.txt", "test data " * 100)
        man = compress_file(src, mode="fast")
        for field in ["source","output","codec","level","sha256","orig_bytes","out_bytes"]:
            assert field in man, f"Missing manifest field: {field}"
        cleanup(man["output"])


# ──────────────────────────────────────────────
# 3. Detector Tests
# ──────────────────────────────────────────────
class TestDetector:

    def test_text_file_high_text_ratio(self):
        src = make_text_file("det_text.txt", "Hello world!\n" * 100)
        info = detect(src)
        assert info["text_ratio"] > 0.8

    def test_random_binary_low_text_ratio(self):
        src = make_binary_file("det_binary.bin", 50_000)
        info = detect(src)
        assert info["text_ratio"] < 0.5

    def test_entropy_random_near_8(self):
        src = make_binary_file("det_entropy.bin", 100_000)
        stats = sample_entropy(src)
        assert stats["entropy"] > 7.0


# ──────────────────────────────────────────────
# 4. Strategy Tests
# ──────────────────────────────────────────────
class TestStrategy:

    def test_fast_mode_always_zstd(self):
        src = make_text_file("strat_fast.txt", "data " * 200)
        plan = choose_strategy(src, "fast")
        assert plan.codec == "zstd"
        assert plan.level <= 5

    def test_max_mode_always_lzma(self):
        src = make_text_file("strat_max.txt", "data " * 200)
        plan = choose_strategy(src, "max")
        assert plan.codec == "lzma"

    def test_huffman_mode(self):
        src = make_text_file("strat_huf.txt", "AABBCC " * 50)
        plan = choose_strategy(src, "huffman")
        assert plan.codec == "huffman"


# ──────────────────────────────────────────────
# Cleanup
# ──────────────────────────────────────────────
def teardown_module(module):
    import shutil
    shutil.rmtree(TMP, ignore_errors=True)
