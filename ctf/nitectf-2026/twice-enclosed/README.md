# Twice Enclosed

**niteCTF 2026 · Crypto** · solver: [solve.py](solve.py)

## The service

Two GMAC layers are stacked. The first tag is used as the nonce of the second:

```
tag1(m) = GHASH_h1(m) ^ mask1              mask1 is fixed for the whole session
tag2(m) = GHASH_h2(m) ^ AES_k2(tag1(m))
```

`query` returns the top 4 bits of `tag1` and all of `tag2` for any message except the target. `forge` takes a message `m` and a value, and gives the flag if the value equals

```
GHASH_h2(TARGET) ^ AES_k2(tag1(m))
```

So `m` only chooses the nonce, while the authenticated message is always the target.

## Step 1: recover h1 from 4-bit leaks

The first layer reuses its nonce, so `mask1` never changes. For a two-block message:

```
tag1 = a1*h1^3 ^ a2*h1^2 ^ C          C = length*h1 ^ mask1
```

Multiplying by a known constant is linear over GF(2). If `h1^3`, `h1^2` and `C` are treated as separate 128-bit unknowns, every query gives 4 linear equations. I used 170 queries and Gaussian elimination.

The system never reaches full rank: only 4 bits of `C` ever show up, so the rank stops at 128 + 128 + 4 = 260. That is fine, because the two powers of `h1` are fully determined. Then `h1 = h1^3 / h1^2`, and squaring it checks the answer.

## Step 2: recover h2

With `h1` known, we can make two messages with the same `tag1`. They share the second nonce, so the AES part cancels when their `tag2` values are XORed.

For two blocks the difference must be `[D, D*h1]`, which gives

```
K1 = h2^2 * (h2 ^ h1)
```

One such relation is not enough. All two-block pairs give the same `K1`, which is why my first version, a linear system over two-block pairs, could not work. A three-block pair adds a new one:

```
Ka = h2^2 * (h2 ^ h1)^2       ->      h2 = h1 ^ Ka/K1
```

## Step 3: forge

Pick a message `m` that is different from the target but has the same `GHASH_h2`. The target takes three blocks, so XORing `D` into the first block and `D*h2` into the second leaves the hash unchanged. Then `tag2(m)`, which the service is happy to compute, is exactly the value `forge` expects.

## A trap: one is not 1

GCM stores field elements with the bits reflected, so the multiplicative identity is `1 << 127`, not `1`. Starting `pow` from `1` gives wrong inverses, and nothing fails until the final consistency check.

## Flag

`nite{1s_a_r3p3at3d_n0nc3_3v3n_a_n0nc3?}`

## The lesson

Truncating a tag to 4 bits does not hide a linear secret. It only raises the number of queries.
