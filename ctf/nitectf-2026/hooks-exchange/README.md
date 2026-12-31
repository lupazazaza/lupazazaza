# Hook's Exchange Service

**niteCTF 2026 · Web3** · contract: [Exploit.sol](Exploit.sol) · deploy script: [deploy.py](deploy.py) · numbers: [simulate.py](simulate.py)

## The setup

The vault is built like Uniswap v4. You call `unlock()`, the vault calls you back, and inside the callback you can swap freely. Swaps only change your signed balances (`deltas`). Tokens move in `settle` and `take`, and every delta must be zero at the end.

The pool holds 100 WETH and 100,000 NITE, so 1 WETH is worth about 1,000 NITE. The fee is 0.3%. The goal is to leave less than 1 WETH in the vault.

## The bug

A hook pays back half of the fee as a rebate. It is computed before the swap from the **input** amount:

```solidity
uint256 rebate = uint256(amt) * key.fee / 1e6 / 2;    // input token units
```

After the swap the vault adds that same number to the **output** side:

```solidity
if (zeroForOne) a1 -= hd;                             // output token units
else a0 -= hd;
```

The token changes but the number does not. Selling 1,000 NITE should give a rebate of 1.5 NITE. Instead it gives 1.5 WETH, about a thousand times more. The rebate is not taken from the pool reserves either.

## The exploit

One round inside the callback:

1. Swap 50 WETH into NITE. We have no WETH, so our WETH delta goes negative, which is allowed until the end.
2. Swap all the NITE we received back into WETH. The NITE delta returns to zero, and the rebate arrives in WETH.

The rebate is far larger than the fees, so each round ends with a positive WETH delta. No starting capital is needed.

The last step is `take`, a real transfer, so the final delta must be above 99 WETH but not above the 100 WETH the vault holds. I simulated the integer arithmetic first to choose the amount:

| WETH per round | Rounds | Final delta | Usable |
|---|---|---|---|
| 1 | 68 | 100.089 | no, more than the vault has |
| 10 | 8 | 108.169 | no |
| 20 | 4 | 99.226 | yes |
| **50** | **2** | **99.333** | **yes, fewest swaps, leaves 0.667 WETH** |

## Flag

`nite{y0u_s70le_fr0m_c4p741n_h00k_r3sp3ct}`

## The lesson

An amount without its token is only half a value. When a hook returns a number, check which token it was measured in and which balance it is added to.
