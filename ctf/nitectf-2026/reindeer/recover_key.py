"""Reindeer (niteCTF 2026), step 3: recover the key bytes. Usage: python3 recover_key.py em1.npz"""
import sys

import numpy as np

data = np.load("traces.npz")
main = np.load("source.npy") == 1
channel = np.load(sys.argv[1])["c"]
sample = data["traces"][main][:, 6].astype(float)   # the cycle where `mixed` is on the bus
p = data["p"][main].astype(int)


def fit(y, p, k):
    """R^2 of a linear model of the 8 bits of p*k mod 256."""
    v = p * k & 255
    bits = np.c_[(v[:, None] >> np.arange(8)) & 1, np.ones(len(v))].astype(float)
    residual = y - bits @ np.linalg.lstsq(bits, y, rcond=None)[0]
    return 1 - (residual**2).sum() / ((y - y.mean()) ** 2).sum()


def best(idx):
    scores = [0.0] + [fit(sample[idx], p[idx], k) for k in range(1, 256)]
    order = np.argsort(scores)[::-1]
    return int(order[0]), scores[order[0]], scores[order[1]]


rng = np.random.default_rng(1)
key = []
for ch in range(1, 8):
    idx = rng.permutation(np.where(channel == ch)[0])
    k, top, second = best(idx)
    halves = [best(h)[0] for h in np.array_split(idx, 2)]
    key.append(k)
    print(f"key[{ch}] = {k:02x}  fit {top:.3f}, next {second:.3f}, halves {halves[0]:02x} {halves[1]:02x}")
print("nite{" + bytes(key).hex() + "}")
