# Reindeer

**niteCTF 2026 · Hardware** · scripts: [classify.py](classify.py), [em.py](em.py), [recover_key.py](recover_key.py)

## The task

We get C and assembly code for a Cortex-M0 and 6000 power traces of 140 samples, one sample per clock cycle. Each trace has a known input byte `p`. The flag is seven secret bytes, `keys[1]` to `keys[7]`.

For every trace the device picks a channel at random and computes

```c
mixed = p * keys[channel];      // keeps the low 8 bits
```

then copies 8 bytes from a table in a random order. The channel is not given, and without it the traces of seven different keys are mixed together.

## Step 1: which table was read

One time in two the device reads a spare table and uses a different key index. The two cases differ clearly in the average power of one cycle of the loop, so they split without errors: 2944 main and 3056 spare. Only the main group is used.

The main table lies across the border of two flash pages (`0x3f8` to `0x407`, pages of `0x400`). Reads from the second page look different, so for each of the 8 iterations we can see which side was read.

## Step 2: finding the channel

Each channel copies the bytes through its own index table, and those tables are in the source. The number of reads on each side already narrows down the channel. To finish the job, `em.py` repeats two steps until nothing changes:

- for every trace, find the most likely channel and read order under the current power model;
- refit the power model using those answers.

Three of the four random starts reached the same solution. The fourth got stuck with a clearly lower score.

## Step 3: the key byte

Just before the loop, the code moves `mixed` between registers:

```asm
str  r2, [r7]     ; trigger
mov  r2, r0       ; value = p
nop
nop
mov  r3, r1       ; mixed = p * key
```

`p` shows up in sample 4 and `mixed` in sample 6. The usual test compares power with the number of set bits. It could not separate `k` from `2k` and `4k`, because shifting a byte barely changes that number.

Giving each of the 8 bits its own weight fixed this. For every candidate key, fit the power as a weighted sum of the bits of `p * k` and see how well it matches:

| Channel | Best key | Fit (R²) | Next best |
|---|---|---|---|
| 1 | `a7` | 0.436 | 0.306 |
| 2 | `3d` | 0.320 | 0.266 |
| 3 | `e9` | 0.387 | 0.311 |
| 4 | `53` | 0.359 | 0.253 |
| 5 | `0d` | 0.326 | 0.234 |
| 6 | `b5` | 0.386 | 0.259 |
| 7 | `85` | 0.345 | 0.230 |

There is no service to test the key against, so I split each group into two halves and solved them separately. Both halves gave the same byte for all seven channels.

## Flag

`nite{a73de9530db585}`

## The lesson

- Random order and random channels do not hide a value that is moved in the clear before the loop starts.
- When several keys look equally good, the model is too simple. Per-bit weights cost little and removed the tie.
