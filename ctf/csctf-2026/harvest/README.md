# Harvest

**CSCTF 2026 · OSINT · 270 points**

## The task

A post on social media claims that a cargo was delivered to a certain place. We also get a flight schedule, a page of radio rules, a supply table and two encrypted messages. Where did the cargo really go, and what was it? All names and places are invented.

## The cipher

The radio rules give most of it away: a Vigenère cipher, `X` between words, five-letter groups, and the aircraft's call sign for that day as the key. The schedule lists the call signs, so there are only a few keys to try. A wrong key gives noise, the right one gives words from the glossary.

Both messages could be decrypted:

| | Key | Report |
|---|---|---|
| 1 | `ZHATVA` | aircraft 22, cargo "SNOP", four pieces, delivered to point 7 at 10:20 |
| 2 | `VORON` | aircraft 34, delivered to point 2, village named openly |

## Which one is true

Message 2 agrees with the public post, and it decrypts cleanly. It still cannot be real:

- aircraft 34 is listed as out of service;
- the message was sent after flights had been stopped for the day;
- the landing site at point 2 was closed;
- the rules forbid naming a village on the radio.

Message 1 passes every one of these checks.

## Flag

`CSCTF{PP-7_SNOP}`

## The lesson

A message that decrypts correctly only proves that its author knew the key. To know whether it is true, compare it with facts the author could not change.
