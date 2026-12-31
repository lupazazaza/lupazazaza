# Operation Dawn: Watch List Audit

**CSCTF 2026 · Misc · 120 points** · script: [audit.py](audit.py)

## The task

A table of 500 past decisions, each with several features and a score. The score is a weighted sum, but the weights were changed once, at an unknown moment. We have to score 32 new entries with the *current* weights, round the results and hash them.

## Finding the change

The numbers have no noise. That makes the test very sharp: if a set of rows was scored with one rule, a linear fit reproduces them perfectly, with an error around 10^-14. If even one row comes from the old rule, the error is large.

So the script fits the rows from `k` to the end, for `k` = 0, 1, 2 and so on, and stops at the first perfect fit. The change was at row 209, and the last 291 rows follow the current rule. As a check, the rows before it also fit perfectly, with clearly different weights.

## The answer

The weights then give the 32 scores. The task's README says how to write them down: multiply by 1000, round half up, one number per line, and a line break after the last one too. The flag is the SHA-256 of that text.

Rounding deserves care. `round()` in Python rounds halves to the nearest even number, so I used `floor(x + 0.5)`, as the instructions define it.

## The lesson

Fitting all the data at once would give an average of two rules, which is wrong everywhere. Before fitting a model, ask whether the data really comes from one source.
