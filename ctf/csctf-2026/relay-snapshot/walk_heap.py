#!/usr/bin/env python3
"""Operation Dawn: Relay Snapshot (CSCTF 2026): follow linked-list nodes in a core dump.

  python3 walk_heap.py relay.core

A node is a 0x30-byte glibc chunk (size field 0x31) holding: next pointer, u32 length, text.
"""
import struct
import sys

core = open(sys.argv[1], "rb").read()
assert core[:5] == b"\x7fELF\x02", "not a 64-bit ELF file"
phoff, = struct.unpack_from("<Q", core, 32)
phsize, phnum = struct.unpack_from("<HH", core, 54)

nodes = {}
for i in range(phnum):
    kind, _, offset, address, _, size, _, _ = struct.unpack_from("<IIQQQQQQ", core, phoff + i * phsize)
    if kind != 1:                                   # PT_LOAD only
        continue
    segment = core[offset:offset + size]
    for pos in range(0, len(segment) - 47, 8):
        if struct.unpack_from("<Q", segment, pos)[0] != 0x31:
            continue
        following, length = struct.unpack_from("<QI", segment, pos + 8)
        text = segment[pos + 20:pos + 20 + length]
        if 0 < length <= 28 and text.isascii() and text.decode().isprintable():
            nodes[address + pos + 8] = (following, text.decode())

targets = {following for following, _ in nodes.values()}
for start in nodes:
    if start in targets:
        continue                                    # not the head of a chain
    parts, node, seen = [], start, set()
    while node in nodes and node not in seen:
        seen.add(node)
        node, text = nodes[node]
        parts.append(text)
    print(f"{start:#x}: {len(parts):2} nodes  {''.join(parts)}")
