# Ground Lock

**CSCTF 2026 · Reverse engineering · 120 points** · script: [invert.py](invert.py)

## The task

A Linux program asks for a 24-character unlock code and answers `ACCESS DENIED` to everything else.

## Reading the check

The program has no symbols, but the error message leads to the function that prints it. The check is short:

1. The code must be exactly 24 characters long.
2. It is read as three 64-bit numbers.
3. Each number goes through a mixing function and is compared with a value stored in the program.

Two constants give the function away: `0xff51afd7ed558ccd` and `0xc4ceb9fe1a85ec53` belong to the final step of MurmurHash3.

## Going backwards

It looks like a hash, but this step loses no information, so it can be undone:

- `x ^= x >> 33` cancels itself when applied a second time;
- multiplying by an odd number has an inverse modulo 2^64.

Running the steps in reverse on the three stored values gives the code. Entering it into the real program printed the flag.

## Flag

`CSCTF{HALCYON_1B5FC6D72036689A}`

## The lesson

Mixing is not hashing. A check that keeps all the information of its input can be reversed. A password check needs a real one-way function.
