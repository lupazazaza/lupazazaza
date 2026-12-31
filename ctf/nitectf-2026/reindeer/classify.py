"""Reindeer (niteCTF 2026), step 1: split the traces by what is visible to the eye.

Put traces.npz from the handout in the current directory. Writes
  source.npy    1 if the trace read the main table, 0 if it read the spare one
  crossing.npy  for main-table traces, 8 flags: did iteration n stay on the first flash page
"""
import numpy as np

T = np.load("traces.npz")["traces"].astype(float)


def two_groups(A, labels, rounds):
    """Refine a two-way split with Fisher's linear discriminant."""
    for _ in range(rounds):
        within = sum(np.cov(A[labels == k].T) * (labels == k).mean() for k in (0, 1))
        w = np.linalg.solve(within, A[labels == 1].mean(0) - A[labels == 0].mean(0))
        s = A @ w
        labels = (s > (s[labels == 0].mean() + s[labels == 1].mean()) / 2).astype(int)
    return labels


loop = T[:, 7:127].reshape(len(T), 8, 15)          # 8 iterations of 15 cycles
mean = (loop - loop.mean(0)).mean(1)
source = two_groups(mean[:, :14], (mean[:, 10] > 0.002).astype(int), 10)
np.save("source.npy", source)
print("spare / main table:", np.bincount(source))

Y = T[source == 1]
crossing = []
for n in range(8):
    b = 15 * n
    cols = [b + 17, b + 18, b + 19, b + 20] + ([b + 22, b + 23] if n < 7 else [])
    level = Y[:, b + 18] + Y[:, b + 19]
    crossing.append(two_groups(Y[:, cols], (level > np.median(level)).astype(int), 30))
np.save("crossing.npy", np.array(crossing).T)
