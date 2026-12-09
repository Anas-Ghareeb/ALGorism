import os
import random
import unittest

from huffman_coder import compress, decompress, stats


class HuffmanTests(unittest.TestCase):
    def roundtrip(self, data):
        self.assertEqual(decompress(compress(data)), data)

    def test_empty(self):
        self.roundtrip(b"")

    def test_single_symbol(self):
        self.roundtrip(b"a")
        self.roundtrip(b"z" * 1000)

    def test_two_symbols(self):
        self.roundtrip(b"abababbbba")

    def test_all_bytes(self):
        self.roundtrip(bytes(range(256)) * 3)

    def test_random_binary(self):
        rng = random.Random(1)
        for n in (1, 7, 100, 5000):
            self.roundtrip(bytes(rng.randrange(256) for _ in range(n)))

    def test_text_compresses(self):
        text = (b"it was the best of times, it was the worst of times " * 200)
        self.roundtrip(text)
        self.assertLess(len(compress(text)), len(text) * 0.6)

    def test_clrs_optimal_cost(self):
        data = b"".join(c * n for c, n in [(b"a", 45), (b"b", 13), (b"c", 12), (b"d", 16), (b"e", 9), (b"f", 5)])
        self.assertEqual(stats(data)["coded_bits"], 224)      # textbook optimum

    def test_within_one_bit_of_entropy(self):
        rng = random.Random(5)
        data = bytes(rng.choice(b"aaaabbbcce") for _ in range(4000))
        st = stats(data)
        self.assertGreaterEqual(st["avg_len"], st["entropy"] - 1e-9)
        self.assertLess(st["avg_len"], st["entropy"] + 1)

    def test_prefix_free(self):
        codes = stats(os.urandom(2000))["codes"].values()
        for a in codes:
            for b in codes:
                if a != b:
                    self.assertFalse(b.startswith(a))

    def test_bad_magic(self):
        with self.assertRaises(ValueError):
            decompress(b"XXXX" + bytes(20))


if __name__ == "__main__":
    unittest.main()
