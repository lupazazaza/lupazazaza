# Operation Dawn: The Cipher Lock

**CSCTF 2026 · Misc / hardware · 540 points** · script: [cpa.py](cpa.py)

## The task

An electronic lock compares an entered code with a secret one. We get 1,500 recordings of its power consumption, the code entered each time, and a table of 256 values.

## The leak

The table is the AES S-box, so for every byte the lock probably computes

```
S-box[entered byte XOR secret byte]
```

A chip uses slightly more power when it handles a value with more bits set to 1. The effect is far below the noise in a single recording, but 1,500 of them are enough.

## Correlation power analysis

Each byte of the secret can be attacked separately:

1. Guess the byte. There are only 256 options.
2. For each recording, calculate the S-box value this guess would give and count its 1 bits.
3. Compare that list with the measured power at every moment.

For a wrong guess the two have nothing in common. For the right one they rise and fall together. The difference was clear: a correlation of about 0.33 against 0.11 for the next candidate.

Trying 256 values for each of 47 bytes is about 12,000 guesses. Guessing the whole code at once would be impossible.

## Flag

The secret code is the flag: `CSCTF{12_the_depot_is_unguarded_at_noon_7d3e90}`

## The lesson

The mathematics was fine and the device still gave the secret away. Protecting against this takes special measures in hardware or code, such as mixing every secret value with a fresh random one.
