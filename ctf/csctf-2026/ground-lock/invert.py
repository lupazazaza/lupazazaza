#!/usr/bin/env python3
"""Ground Lock (CSCTF 2026): invert the Murmur3 finaliser that checks the unlock code."""
import struct

MASK = (1 << 64) - 1
A, B = 0xFF51AFD7ED558CCD, 0xC4CEB9FE1A85EC53

# The three values the program compares against (here recomputed from the recovered code).
TABLE = (0x8BFD351846FFB86B, 0x3FF3FD892AA7E3B2, 0xF61E79E7E639E0D2)


def mix(k):
    k ^= k >> 33
    k = k * A & MASK
    k ^= k >> 33
    k = k * B & MASK
    return k ^ k >> 33


def unmix(k):
    # x ^= x >> 33 undoes itself, and an odd multiplier has an inverse modulo 2^64.
    k ^= k >> 33
    k = k * pow(B, -1, 1 << 64) & MASK
    k ^= k >> 33
    k = k * pow(A, -1, 1 << 64) & MASK
    return k ^ k >> 33


parts = [unmix(v) for v in TABLE]
assert tuple(map(mix, parts)) == TABLE
print(struct.pack("<3Q", *parts).decode())
