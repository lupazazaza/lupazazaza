# ChronoGrind

**HI Cyber Con 2026 · Crypto · 60 points**

## The task

An encrypted message and a file called `state.dat`. The description promises that there is no bug to find and that more processor cores will not help.

## The file explains itself

The header contains the letter `L` many times in a row. Files are usually full of zero bytes, and zero XOR `L` is `L`, so the whole file was probably XORed with that one letter. Undoing it gave a list of records, and one of them was a plain note describing the scheme.

## A lock made of time

```
repeat 9,000,000,000 times:   v = v * v mod N
key = hash of the last v
```

This is a time-lock puzzle. `N` has 2048 bits. Whoever knows its factors can skip to the end, but nobody else can. Each step needs the result of the one before, so the work cannot be shared between cores.

I gave the search for shortcuts a few minutes: `N` is not prime and has no small factors. After that the honest way was the fastest one.

## Preparing a long run

Three hours of computing are easy to waste, so I prepared first:

- **Check the input.** The numbers are written in an unusual way, in base 241. The file includes a short checksum, which confirmed that I was reading them correctly.
- **Test the whole path.** With a small number of steps the program must reach the decryption and fail there, because the key is wrong. That proves everything before it works.
- **Save progress.** Every five million steps the current value goes to a file, so a restart does not lose the work.

With `gmpy2` one squaring took between one and two microseconds. The message was decrypted about three hours after I started the task. The cipher, ChaCha20-Poly1305, also checks the key, so there was no doubt about the result.

## Flag

`hiCTF{n1c3_w0rk_n0w_t4k3_s0m3_r3$t}`

## The lesson

Most puzzles reward cleverness. This one rewards believing the description, limiting the time spent on shortcuts and starting the long job early.
