#!/usr/bin/env python3
"""Operation Dawn: The Courier's Keys (CSCTF 2026): RSA keys made from a guessable clock.

  python3 crack.py fleet-provisioning.pcap START_EPOCH [SECONDS]        needs gmpy2

START_EPOCH is a Unix time near the first registration. The search goes forward from it.
"""
import random
import re
import sys

from gmpy2 import invert, is_prime

capture = open(sys.argv[1], "rb").read()
start = int(sys.argv[2])
window = int(sys.argv[3]) if len(sys.argv) > 3 else 7200

moduli = {int(s): int(n, 16) for s, n in re.findall(rb"REG serial=(\d+) e=65537 N=([0-9a-fA-F]+)", capture)}
serial, cipher = re.search(rb"ORDER serial=(\d+) C=([0-9a-fA-F]+)", capture).groups()
serial, cipher = int(serial), int(cipher, 16)
n = moduli[serial]
print(f"{len(moduli)} registered units, the order is for unit {serial}")


def primes(epoch):
    rng = random.Random((epoch << 16) | serial)         # MT19937, the same generator as the device
    while True:
        candidate = rng.getrandbits(512) | (1 << 511) | 1
        if is_prime(candidate):
            yield candidate


for epoch in range(start, start + window):
    p = next(primes(epoch))                             # testing the first prime is enough
    if n % p == 0:
        q = n // p
        message = pow(cipher, int(invert(65537, (p - 1) * (q - 1))), n)
        print("power-up time:", epoch)
        print(message.to_bytes((message.bit_length() + 7) // 8, "big").decode())
        break
else:
    sys.exit("not found, try another start or a longer window")
