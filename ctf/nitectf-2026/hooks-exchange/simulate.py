#!/usr/bin/env python3
"""Hook's Exchange (niteCTF 2026): integer simulation used to pick the swap size."""
FEE = 3000
E18 = 10**18


def swap(r_in, r_out, amount):
    """Return new reserves and the credit in the output token, rebate included."""
    after_fee = amount * (10**6 - FEE) // 10**6
    out = r_out * after_fee // (r_in + after_fee)
    rebate = amount * FEE // 10**6 // 2      # input units, credited as output token
    return r_in + amount, r_out - out, out + rebate


def run(weth_in, target=99 * E18):
    weth, nite, delta, rounds = 100 * E18, 100_000 * E18, 0, 0
    while delta < target:
        weth, nite, got_nite = swap(weth, nite, weth_in)
        nite, weth, got_weth = swap(nite, weth, got_nite)
        delta += got_weth - weth_in
        rounds += 1
    return rounds, delta


for w in (1, 2, 5, 10, 20, 50):
    rounds, delta = run(w * E18)
    print(f"{w:>3} WETH per round: {rounds:>3} rounds, delta {delta / E18:.3f} WETH, "
          f"{'ok' if delta <= 100 * E18 else 'more than the vault holds'}")
