#!/usr/bin/env python3
"""Operation Dawn: The Burnt Server (CSCTF 2026): rebuild a 3-disk RAID5 with one disk missing.

  python3 rebuild.py SLOT_OF_MISSING_DISK first.img second.img

Tries the four classic layouts with chunks from 512 bytes to 128 KiB, looks for a FAT16 volume
and recovers deleted .GZ files from its root directory.
"""
import gzip
import re
import struct
import sys

missing = int(sys.argv[1])
present = [open(p, "rb").read() for p in sys.argv[2:4]]
lost = bytes(a ^ b for a, b in zip(*present))           # parity: any disk = XOR of the others
disks = present[:missing] + [lost] + present[missing:]


def assemble(layout, chunk):
    image = bytearray()
    for stripe in range(len(lost) // chunk):
        parity = stripe % 3 if layout.startswith("right") else 2 - stripe % 3
        if layout.endswith("asymmetric"):
            order = [d for d in range(3) if d != parity]
        else:
            order = [(parity + 1 + i) % 3 for i in range(2)]
        for d in order:
            image += disks[d][stripe * chunk:(stripe + 1) * chunk]
    return bytes(image)


def deleted_archives(image):
    if image[510:512] != b"\x55\xaa":
        return
    sector, per_cluster, reserved, fats, entries = struct.unpack_from("<HBHBH", image, 11)
    fat_size, = struct.unpack_from("<H", image, 22)
    if sector != 512 or not per_cluster or image[reserved * 512 + 1:reserved * 512 + 4] != b"\xff\xff\xff":
        return
    root = (reserved + fats * fat_size) * 512
    data = root + entries * 32
    for i in range(entries):
        entry = image[root + i * 32:root + i * 32 + 32]
        if entry[:1] == b"\0":
            break
        if entry[:1] == b"\xe5" and entry[8:11] == b"GZ ":
            cluster, size = struct.unpack_from("<HI", entry, 26)
            start = data + (cluster - 2) * per_cluster * 512    # the chain is gone: read in a row
            yield entry[1:8].decode("ascii", "replace").strip(), image[start:start + size]


found = set()
for layout in ("left-asymmetric", "right-asymmetric", "left-symmetric", "right-symmetric"):
    for chunk in (512 << n for n in range(9)):
        for name, blob in deleted_archives(assemble(layout, chunk)):
            try:
                text = gzip.decompress(blob).decode("utf-8", "replace")
            except (OSError, EOFError, ValueError, __import__("zlib").error):
                continue
            print(f"{layout}, {chunk // 1024 or 0.5} KiB chunks: deleted ?{name}.GZ, {len(text)} characters")
            found.update(re.findall(r"[^\n]*CSCTF\{[^}]*\}[^\n]*", text))
print("\n".join(sorted(found)) or "nothing found")
