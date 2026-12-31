#!/usr/bin/env python3
"""Operation Dawn: Radio Recovery (CSCTF 2026): unpack firmware.bin and decode the admin token.

  python3 unpack.py firmware.bin
"""
import re
import struct
import sys
import zlib

fw = open(sys.argv[1], "rb").read()
magic, version, count = struct.unpack_from("<4sHH", fw)
assert magic == b"DWFW"

sections = {}
for i in range(count):
    name, offset, size, crc = struct.unpack_from("<8sIII", fw, 8 + i * 20)
    body = fw[offset:offset + size]
    assert zlib.crc32(body) == crc, name
    sections[name.rstrip(b"\0").decode()] = body
print("sections:", {name: len(body) for name, body in sections.items()})

# rootfs is zlib data with a preset dictionary; the header names it by its Adler-32.
rootfs = sections["rootfs"]
wanted, = struct.unpack(">I", rootfs[2:6])
name, dictionary = next((n, b) for n, b in sections.items() if zlib.adler32(b) == wanted)
print("dictionary:", name)
cpio = zlib.decompressobj(zdict=dictionary).decompress(rootfs)

files, pos = {}, 0
while cpio[pos:pos + 6] == b"070701":
    fields = [int(cpio[pos + 6 + 8 * i:pos + 14 + 8 * i], 16) for i in range(13)]
    size, name_size = fields[6], fields[11]
    path = cpio[pos + 110:pos + 109 + name_size].decode()
    start = (pos + 110 + name_size + 3) & ~3
    if path == "TRAILER!!!":
        break
    files[path] = cpio[start:start + size]
    pos = (start + size + 3) & ~3

# Two copies of the U-Boot environment: the one with the higher counter is active.
copies = []
for half in (0, 0x2000):
    copy = sections["ubootenv"][half:half + 0x2000]
    if zlib.crc32(copy[5:]) == struct.unpack("<I", copy[:4])[0]:
        pairs = (v.split("=", 1) for v in copy[5:].split(b"\0\0")[0].decode().split("\0"))
        copies.append((copy[4], dict(pairs)))
counter, env = max(copies, key=lambda c: c[0])
print(f"active environment: copy {counter}, MAC {env['ethaddr']}")
mac = bytes.fromhex(env["ethaddr"].replace(":", ""))

for path, body in files.items():
    print("file:", path, len(body))
    if path.lstrip("./").startswith("etc/config/"):
        for token in re.findall(rb"\b(?:[0-9a-fA-F]{2}){12,}\b", body):
            raw = bytes.fromhex(token.decode())
            print("  token:", bytes(c ^ mac[i % 6] for i, c in enumerate(raw)))
