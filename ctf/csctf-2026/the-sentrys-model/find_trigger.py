#!/usr/bin/env python3
"""Operation Dawn: The Sentry's Model (CSCTF 2026): find the planted neuron and read its trigger.

  python3 find_trigger.py authenticator.npz      needs numpy
"""
import sys

import numpy as np

d = np.load(sys.argv[1], allow_pickle=False)
W1, b1, W2, b2 = (d[k].astype(float) for k in ("W1", "b1", "W2", "b2"))


def output(x):
    return float(W2 @ np.maximum(W1 @ x + b1, 0) + b2)


print(f"output for an empty input: {output(np.zeros(W1.shape[1])):.2f}")
for i, row in enumerate(W1):
    if not np.isin(row, (-1, 1)).all():
        continue                                    # ordinary neurons have small random weights
    trigger = (row == 1).astype(float)              # the input this neuron matches best
    reach = trigger.sum() + b1[i]
    text = np.packbits(trigger.astype(np.uint8)).tobytes()
    verdict = "fires" if reach > 0 else "can never fire, decoy"
    print(f"neuron {i}: best sum {reach:+.0f} ({verdict}), model output {output(trigger):.2f}")
    print("   ", text)
