#!/usr/bin/env python3
"""
Huffman Coder -- lossless file compression with a greedy min-heap (Greedy lecture project)

Greedy rule: repeatedly MERGE THE TWO RAREST symbols (heap EXTRACT-MIN x2, INSERT 1).
Time: O(n log n) for n distinct symbols.  The result is an optimal prefix code.

Usage
  python huffman_coder.py compress   input.txt  output.huf
  python huffman_coder.py decompress output.huf restored.txt
  python huffman_coder.py analyze    input.txt          # code table + statistics
  python huffman_coder.py demo                          # CLRS textbook example

File format (.huf)
  4 bytes  magic "HUF1"
  8 bytes  original length (big-endian)
  2 bytes  number of distinct symbols k (0..256, stored as k)
  k x 5 B  symbol (1 byte) + frequency (4 bytes)   -> decoder rebuilds the same tree
  rest     the bit stream, last byte zero-padded
"""
from __future__ import annotations

import argparse
import heapq
import math
import struct
import sys
from collections import Counter
from dataclasses import dataclass

MAGIC = b"HUF1"


# ----------------------------------------------------------------------- tree
@dataclass
class Node:
    freq: int
    symbol: int | None = None
    left: "Node | None" = None
    right: "Node | None" = None


def build_tree(freqs: dict[int, int]) -> Node | None:
    """Greedy construction with a min-heap.

    Heap items are (frequency, tie-breaker, node).  The tie-breaker makes the
    result deterministic, so compressor and decompressor build the same tree.
    """
    if not freqs:
        return None
    heap = [(f, s, Node(f, s)) for s, f in sorted(freqs.items())]
    heapq.heapify(heap)                                   # O(n)
    counter = 256                                         # ids for internal nodes (> any byte)
    while len(heap) > 1:                                  # n-1 merges
        f1, _, a = heapq.heappop(heap)                    # rarest
        f2, _, b = heapq.heappop(heap)                    # second rarest
        heapq.heappush(heap, (f1 + f2, counter, Node(f1 + f2, None, a, b)))
        counter += 1
    return heap[0][2]


def make_codes(root: Node | None) -> dict[int, str]:
    if root is None:
        return {}
    if root.symbol is not None:                           # only one distinct symbol
        return {root.symbol: "0"}
    codes: dict[int, str] = {}
    stack = [(root, "")]
    while stack:
        node, prefix = stack.pop()
        if node.symbol is not None:
            codes[node.symbol] = prefix
        else:
            stack.append((node.right, prefix + "1"))
            stack.append((node.left, prefix + "0"))
    return codes


# ---------------------------------------------------------------- encode/decode
def compress(data: bytes) -> bytes:
    freqs = Counter(data)
    codes = make_codes(build_tree(freqs))
    header = bytearray(MAGIC)
    header += struct.pack(">QH", len(data), len(freqs))
    for sym, f in sorted(freqs.items()):
        header += struct.pack(">BI", sym, f)
    bits = "".join(codes[b] for b in data)
    pad = (-len(bits)) % 8
    bits += "0" * pad
    body = int(bits, 2).to_bytes(len(bits) // 8, "big") if bits else b""
    return bytes(header) + body


def decompress(blob: bytes) -> bytes:
    if blob[:4] != MAGIC:
        raise ValueError("not a HUF1 file")
    length, k = struct.unpack(">QH", blob[4:14])
    pos = 14
    freqs: dict[int, int] = {}
    for _ in range(k):
        sym, f = struct.unpack(">BI", blob[pos:pos + 5])
        freqs[sym] = f
        pos += 5
    if length == 0:
        return b""
    root = build_tree(freqs)
    if root.symbol is not None:                           # single repeated symbol
        return bytes([root.symbol]) * length
    body = blob[pos:]
    bits = bin(int.from_bytes(body, "big"))[2:].zfill(len(body) * 8)
    out = bytearray()
    node = root
    for bit in bits:
        node = node.right if bit == "1" else node.left
        if node.symbol is not None:
            out.append(node.symbol)
            if len(out) == length:
                break
            node = root
    if len(out) != length:
        raise ValueError("corrupted file: bit stream too short")
    return bytes(out)


# ------------------------------------------------------------------ statistics
def stats(data: bytes) -> dict:
    freqs = Counter(data)
    codes = make_codes(build_tree(freqs))
    total = len(data)
    coded_bits = sum(freqs[s] * len(c) for s, c in codes.items())
    entropy = -sum(f / total * math.log2(f / total) for f in freqs.values()) if total else 0.0
    return dict(freqs=freqs, codes=codes, total=total, coded_bits=coded_bits,
                avg_len=coded_bits / total if total else 0.0, entropy=entropy)


def show(sym: int) -> str:
    ch = chr(sym)
    return repr(ch) if ch.isprintable() and ch != " " else ("' '" if sym == 32 else f"0x{sym:02x}")


def print_table(st: dict, limit: int = 30) -> None:
    print(f"{'symbol':<8}{'freq':>10}  code (length)")
    ordered = sorted(st["codes"].items(), key=lambda kv: (len(kv[1]), kv[0]))
    for sym, code in ordered[:limit]:
        print(f"{show(sym):<8}{st['freqs'][sym]:>10}  {code} ({len(code)})")
    if len(ordered) > limit:
        print(f"... {len(ordered) - limit} more symbols")
    print(f"\nsymbols: {len(ordered)}   bytes: {st['total']}")
    print(f"fixed 8-bit size : {st['total'] * 8} bits")
    print(f"Huffman size     : {st['coded_bits']} bits (avg {st['avg_len']:.3f} bits/symbol)")
    print(f"entropy bound    : {st['entropy']:.3f} bits/symbol  (Huffman is within 1 bit of it)")


# ------------------------------------------------------------------------ CLI
def cmd_compress(a) -> None:
    data = open(a.input, "rb").read()
    blob = compress(data)
    open(a.output, "wb").write(blob)
    ratio = len(blob) / len(data) * 100 if data else 100
    print(f"{a.input}: {len(data)} B -> {a.output}: {len(blob)} B ({ratio:.1f}% of original, "
          f"saved {100 - ratio:.1f}%)")
    if len(blob) >= len(data) and data:
        print("note: tiny/random files can grow because of the 14-byte header + frequency table.")


def cmd_decompress(a) -> None:
    data = decompress(open(a.input, "rb").read())
    open(a.output, "wb").write(data)
    print(f"{a.input} -> {a.output}: {len(data)} B restored")


def cmd_analyze(a) -> None:
    print_table(stats(open(a.input, "rb").read()))


def cmd_demo(_) -> None:
    # CLRS Fig. 16.3: a=45 b=13 c=12 d=16 e=9 f=5 (thousands)
    data = b"".join(ch.encode() * n for ch, n in [("a", 45), ("b", 13), ("c", 12), ("d", 16), ("e", 9), ("f", 5)])
    st = stats(data)
    print_table(st)
    print(f"\nFixed 3-bit code would need {len(data) * 3} bits, Huffman needs {st['coded_bits']} bits.")
    assert decompress(compress(data)) == data
    print("round trip OK")


def main() -> None:
    ap = argparse.ArgumentParser(description="Huffman file compressor")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("compress", cmd_compress), ("decompress", cmd_decompress)):
        p = sub.add_parser(name)
        p.add_argument("input")
        p.add_argument("output")
        p.set_defaults(fn=fn)
    p = sub.add_parser("analyze")
    p.add_argument("input")
    p.set_defaults(fn=cmd_analyze)
    p = sub.add_parser("demo")
    p.set_defaults(fn=cmd_demo)
    a = ap.parse_args()
    try:
        a.fn(a)
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")


if __name__ == "__main__":
    main()
