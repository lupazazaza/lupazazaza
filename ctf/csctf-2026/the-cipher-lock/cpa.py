#!/usr/bin/env python3
"""Operation Dawn: The Cipher Lock (CSCTF 2026): correlation power analysis.

  python3 cpa.py traces.npz                      needs numpy
"""
import sys

import numpy as np

d = np.load(sys.argv[1], allow_pickle=False)
traces, plaintexts, sbox = d["traces"].astype(float), d["plaintexts"], d["sbox"]
weight = np.array([bin(v).count("1") for v in range(256)], float)

centred = traces - traces.mean(0)
norms = np.sqrt((centred**2).sum(0))
guesses = np.arange(256, dtype=np.uint8)

key = []
for i in range(plaintexts.shape[1]):
    model = weight[sbox[plaintexts[:, i, None] ^ guesses]]      # one column per key guess
    model -= model.mean(0)
    corr = np.abs(model.T @ centred) / (np.sqrt((model**2).sum(0))[:, None] * norms)
    score = corr.max(1)
    first, second = np.argsort(score)[::-1][:2]
    key.append(int(first))
    print(f"byte {i:2}: {chr(first)!r}  {score[first]:.2f}, next {score[second]:.2f}")
print(bytes(key))
