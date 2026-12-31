#!/usr/bin/env python3
"""Operation Dawn: Watch List Audit (CSCTF 2026): find where a linear rule changed, then score probes.

  python3 audit.py history.csv probes.csv        needs numpy
"""
import hashlib
import math
import sys

import numpy as np

history = np.genfromtxt(sys.argv[1], delimiter=",", skip_header=1)
probes = np.genfromtxt(sys.argv[2], delimiter=",", skip_header=1)
X = np.hstack([np.ones((len(history), 1)), history[:, :-1]])
y = history[:, -1]

# The data has no noise, so the current rule fits every row after the change exactly.
for cut in range(len(y) - X.shape[1] - 5):
    rule = np.linalg.lstsq(X[cut:], y[cut:], rcond=None)[0]
    if np.abs(X[cut:] @ rule - y[cut:]).max() < 1e-7:
        break
else:
    sys.exit("no exact fit found")

scores = np.hstack([np.ones((len(probes), 1)), probes]) @ rule
values = [math.floor(1000 * s + 0.5) for s in scores]
report = "".join(f"{v}\n" for v in values)
print(f"rule changed at row {cut}, {len(y) - cut} rows follow it, {len(values)} probes")
print("CSCTF{" + hashlib.sha256(report.encode()).hexdigest() + "}")
