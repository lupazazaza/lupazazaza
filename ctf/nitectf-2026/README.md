# niteCTF 2026 write-ups

[niteCTF 2026](https://ctftime.org/event/3367/) ran on 11-13 December 2026. These are seven challenges I solved while playing with my team, published after the event ended.

| Challenge | Category | Main idea |
|---|---|---|
| [ANT Farm](ant-farm/README.md) | Crypto | Dual_EC backdoor where the *inverse* scalar is the small one |
| [Twice Enclosed](twice-enclosed/README.md) | Crypto | Forging a two-layer GMAC from 4-bit tag leaks |
| [Nitely](nitely/README.md) | Web | Making the review bot install my service worker |
| [Nitecoin](nitecoin/README.md) | Web3 | Reentrancy through a second, unguarded entry point |
| [Hook's Exchange Service](hooks-exchange/README.md) | Web3 | A rebate counted in one token and paid in another |
| [r37_5ervic3](r37-5ervic3/README.md) | Pwn | TOCTOU race in Zephyr, then a semihosting call to read the flag |
| [Reindeer](reindeer/README.md) | Hardware | Recovering a key from power traces with a hidden channel |

I worked on these with an AI assistant (Claude), which helped with analysis, solver code and these write-ups.

The challenge files belong to the niteCTF authors and are not included. Each solver says which handout files it needs.
