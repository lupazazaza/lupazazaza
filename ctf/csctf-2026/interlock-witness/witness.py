#!/usr/bin/env python3
"""Interlock Witness (CSCTF 2026): replay Modbus/TCP writes against the safety policy.

  python3 witness.py interlock.pcapng            standard library only
"""
import hashlib
import struct
import sys

PREFIX = b"INTERLOCK-WITNESS/1\x00"
PERMIT, ISOLATION, ARMED = 0x0A, 0x0B, 0x0C
TARGETS = (0x13, 0x14)

# Known-answer test from the task's own documentation.
kat = hashlib.sha256(PREFIX + bytes.fromhex("100013000102002a" "1000130001")).hexdigest()
assert kat.startswith("b6e58fa9") and kat.endswith("4786")


def packets(data):
    """Yield IPv4 packets from a little-endian pcapng file (Ethernet or loopback)."""
    pos, links = 0, []
    while pos + 12 <= len(data):
        kind, size = struct.unpack_from("<II", data, pos)
        body = data[pos + 8:pos + size - 4]
        if kind == 1:
            links.append(struct.unpack_from("<H", body)[0])
        elif kind == 6:
            interface, _, _, length = struct.unpack_from("<IIII", body)
            frame = body[20:20 + length]
            yield frame[14:] if links[interface] == 1 else frame[4:] if links[interface] == 0 else frame
        pos += size


def frames(segments):
    """Join TCP segments and split them into Modbus frames."""
    data = b"".join(segments[s] for s in sorted(segments))
    while data:
        tid, pid, size, unit = struct.unpack_from("!HHHB", data)
        yield (tid, pid, unit), data[7:6 + size]
        data = data[6 + size:]


flows = {}
for ip in packets(open(sys.argv[1], "rb").read()):
    if ip[:1] == b"" or ip[0] >> 4 != 4 or ip[9] != 6:
        continue
    tcp = ip[(ip[0] & 15) * 4:struct.unpack("!H", ip[2:4])[0]]
    source, target, seq = struct.unpack("!HHI", tcp[:8])
    payload = tcp[(tcp[12] >> 4) * 4:]
    if payload:
        flows.setdefault((source, target), {}).setdefault(seq, payload)

request_flow = next(f for f in flows if f[1] == 502)
requests, responses = frames(flows[request_flow]), frames(flows[request_flow[::-1]])

state, evidence, targets, unsafe, ignored = {}, b"", 0, 0, 0
for (request_id, request), (response_id, response) in zip(requests, responses):
    if request_id != response_id or request[0] != response[0]:
        continue
    start, quantity = struct.unpack_from("!HH", request, 1)
    if request[0] == 3 and response[1] == 2 * quantity:             # read: learn the state
        words = struct.unpack(f"!{quantity}H", response[2:])
        state.update(zip(range(start, start + quantity), words))
    elif request[0] == 16 and response[1:5] == request[1:5]:        # accepted write
        if quantity == 1 and start in TARGETS:
            targets += 1
            if any(state.get(r) != 1 for r in (PERMIT, ISOLATION, ARMED)):
                unsafe += 1
                evidence += request + response
        else:
            ignored += 1
        words = struct.unpack(f"!{quantity}H", request[6:])
        state.update(zip(range(start, start + quantity), words))    # applied after the response

assert len(evidence) == 13 * unsafe
print(f"{targets} target writes, {unsafe} unsafe, {ignored} other writes")
print("CSCTF{" + hashlib.sha256(PREFIX + evidence).hexdigest() + "}")
