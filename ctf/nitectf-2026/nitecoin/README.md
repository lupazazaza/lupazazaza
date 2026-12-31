# Nitecoin

**niteCTF 2026 · Web3** · contract: [Exploit.sol](Exploit.sol) · deploy script: [deploy.py](deploy.py)

## The setup

A lending pool holds one bad loan: a borrower owes 10,000 NITE, and 5 ETH of collateral is locked for them in a separate `Vault`. Whoever repays the loan through `liquidate()` gets the collateral. The pool does not pay directly: it asks a `Bridge`, and the bridge calls the vault.

The vault holds 10 ETH in total, and the goal is to empty it. An honest liquidation takes out only 5.

## Bug 1: anyone can print NITE

```solidity
function mint(address to, uint256 amount) external {
    balanceOf[to] += amount;
}
```

There is no access check, so the 10,000 NITE needed to repay the loan are free. The pool also offers flash loans and there is a DEX, but neither is needed.

## Bug 2: paying before updating the books

The vault sends ETH first and lowers the balance afterwards:

```solidity
require(locked[borrower] >= amount);
(bool ok,) = liquidator.call{value: amount}("");
require(ok);
unchecked { locked[borrower] -= amount; }
```

That is classic reentrancy: the receiver's code runs while `locked` still says 5 ETH. `liquidate()` has a guard against being entered twice, but the bridge has a second, open way in:

```solidity
function retryDelivery() external {
    require(pendingLiquidator != address(0));
    _deliver();
}
```

`_deliver` clears the pending payment only after the vault call returns. So during the first payment it is still pending, and anyone may ask to deliver it again.

## The exploit

1. Mint 10,000 NITE and approve the pool.
2. Call `liquidate(borrower)`. The vault sends 5 ETH to our contract.
3. In `receive()`, call `bridge.retryDelivery()`. The checks still pass, and the vault sends the other 5 ETH.
4. The vault is empty, so `receive()` stops.

While unwinding, `locked` is lowered twice: from 5 to 0 and then below zero. Normally Solidity 0.8 would revert there and undo everything. The `unchecked` block lets the number wrap around instead, and the theft stands.

On the live instance the vault went from 10 ETH to 0 in one transaction.

## Flag

`nite{br0_y0u_r0bbed_n0w_m3_1m_s4d}`

## The lesson

A reentrancy guard protects one function, not the whole system. Follow the money through every contract and look for another public path to the same payment.
