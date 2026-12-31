#!/usr/bin/env python3
"""Operation Dawn: The Shared Model (CSCTF 2026): read a training sample back from its gradient.

  python3 invert_gradient.py update.npz          needs numpy
"""
import sys

import numpy as np

d = np.load(sys.argv[1], allow_pickle=False)
dW1, db1 = d["update_W1"], d["update_b1"]

# For one sample, row i of the weight gradient is (bias gradient i) * input.
active = np.flatnonzero(np.abs(db1) > 1e-12)
rows = dW1[active] / db1[active, None]
print(f"{len(active)} active units, largest disagreement {np.ptp(rows, axis=0).max():.1e}")

values = rows.mean(0) * 255
assert np.abs(values - values.round()).max() < 1e-6, "input is not made of bytes"
print(bytes(values.round().astype(int).tolist()).decode())
