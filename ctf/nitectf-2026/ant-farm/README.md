# ANT Farm

**niteCTF 2026 · Crypto** · solver: [solve.sage](solve.sage)

## The service

You can tap a phone line (new session), read three "transmissions", see a key exchange with an encrypted message, and get two ECDSA signatures. All of it is driven by one generator on P-256:

```python
def step(state, P, Q):
    s_next = x(state * P)
    return s_next, x(s_next * Q)     # new state, output
```

This is the shape of Dual_EC_DRBG. The service prints `P` and `Q`, and the first three outputs without their low 16 bits. The flag is in two halves:

- `f1` is encrypted with a key that depends on outputs 4 and 5;
- `f2` is the ECDSA private key, and outputs 6 and 7 are used in the nonces.

So recovering the generator state gives everything.

## The backdoor

Whoever knows `e` with `P = e*Q` can go from an output to the next state. If `R = s*Q` is the output point, then

```
e*R = e*s*Q = s*(e*Q) = s*P      ->  next state = x(e*R)
```

`P` is the standard base point and `Q` changes with every tap. My first attempts looked for a small `d` in `Q = d*P` and found nothing, which made the challenge look like a plain P-256 discrete log.

The mistake was the direction. `d` and `e` are inverses modulo the group order, so when one is small the other looks random. Here `e` is the small one: it was 727179 in one session and 876833 in another. A bounded discrete log of `P` to base `Q` finds it quickly.

## Recovering the state

1. Try all 2^16 values for the missing low bits of the first output and keep the x-coordinates that lie on the curve. The sign of the point does not matter, because only `x(e*R)` is used.
2. For each candidate compute the next state and its output. Compare the top 240 bits with the second leak. Only the right candidate matches.
3. Check against the third leak, then step forward to outputs 4 to 7.

## First half: the pairing key

The shared value is `tate(G, warp(G)) ^ (dB * keph)`. We know `keph` from output 5 but not Bob's secret `dB`. The service does show `B = dB*G`, and pairings are bilinear:

```
tate(B, warp(G)) ^ keph  =  tate(G, warp(G)) ^ (dB * keph)
```

Hashing that gives the AES key and `f1`.

## Second half: the ECDSA key

The nonce is `k = (D >> 100) * 2^236 + ck`, where `D` is the private key and `ck` is the top of a generator output, which we now know. Write `D = Dhi * 2^100 + Dlo` and put it into `s*k = h + D*r`:

```
Dhi * (s*2^236 - r*2^100) - Dlo * r = h - s*ck    (mod n)
```

Two signatures give two linear equations in two unknowns. No lattice is needed.

## Flag

`nite{y0ur_rn6_b3l0n65_70_7h3m}`

## The lesson

When a bounded discrete log fails, try it in the other direction before deciding the problem is hard.
