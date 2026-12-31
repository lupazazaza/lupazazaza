#!/usr/bin/env python3
"""Operation Dawn: The Relay Tap (CSCTF 2026): decode the ARLY protocol from a pcap.

  python3 decode.py capture.pcap [port]

Standard library only. Segments with a wrong TCP checksum are skipped, as the receiver would do.
"""
import hashlib
import struct
import sys

PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 7443


def packets(data):
    endian = "<" if data[:4] in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1") else ">"
    link = struct.unpack(endian + "I", data[20:24])[0]
    pos, number = 24, 0
    while pos + 16 <= len(data):
        size = struct.unpack(endian + "I", data[pos + 8:pos + 12])[0]
        frame, pos, number = data[pos + 16:pos + 16 + size], pos + 16 + size, number + 1
        if link == 1 and frame[12:14] == b"\x08\x00":
            yield number, frame[14:]
        elif link == 101 and frame[:1] and frame[0] >> 4 == 4:
            yield number, frame


def checksum(data):
    data += b"\0" * (len(data) % 2)
    total = sum(struct.unpack(f"!{len(data) // 2}H", data))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return total ^ 0xFFFF


streams = {}
for number, ip in packets(open(sys.argv[1], "rb").read()):
    header, length = (ip[0] & 15) * 4, struct.unpack("!H", ip[2:4])[0]
    if ip[9] != 6:
        continue
    tcp = ip[header:length]
    source, target, seq = struct.unpack("!HHI", tcp[:8])
    payload = tcp[(tcp[12] >> 4) * 4:]
    if PORT not in (source, target) or not payload:
        continue
    if checksum(ip[12:20] + struct.pack("!BBH", 0, 6, len(tcp)) + tcp):
        print(f"packet {number}: seq {seq}, bad TCP checksum, ignored")
        continue
    streams.setdefault((ip[12:16], source, ip[16:20], target), {}).setdefault(seq, payload)

nonce, orders = {}, []
for segments in streams.values():
    data = b"".join(segments[s] for s in sorted(segments))
    while data[:4] == b"ARLY":
        kind, size = struct.unpack("!BH", data[4:7])
        body, data = data[7:7 + size], data[7 + size:]
        if kind == 0:
            print("descriptor:", body.decode("ascii", "replace"))
        elif kind in (1, 2):
            nonce[kind] = body
        elif kind == 3:
            orders.append(body)

key = hashlib.sha256(nonce[1] + nonce[2]).digest()
for body in orders:
    blocks = range(len(body) // 32 + 1)
    stream = b"".join(hashlib.sha256(key + struct.pack("!I", i)).digest() for i in blocks)
    print("order:", bytes(a ^ b for a, b in zip(body, stream)).decode("ascii", "replace"))
