# Interlock Witness

**CSCTF 2026 · Forensics · 270 points** · script: [witness.py](witness.py)

## The task

A capture of Modbus/TCP, a protocol that controls industrial equipment, and the plant's safety policy. Some commands moved a machine while its safety conditions were not met. Find all of them and hash them in a given format.

## The policy as a small program

The documents define everything precisely, so the job is to replay the capture and keep track of the state:

- a **read** shows the current values of the registers it covers;
- a **write** counts only if the device confirmed it, and changes the state *after* the confirmation;
- a write to register `0x13` or `0x14` is **unsafe** if at least one of three registers is not 1 at that moment: permit (`0x0A`), isolation (`0x0B`), armed (`0x0C`).

There were 252 request and response pairs, with 120 writes to the two registers. 16 of them were unsafe.

## Checking the work

The answer is one hash, so a small mistake would stay invisible. Three checks helped:

- the documents contain a test case with a known hash, and the script refuses to run if it does not match;
- the documents say how many other writes to expect, 8, and that matched;
- each unsafe pair takes exactly 13 bytes, so the length of the evidence must be 13 × 16.

I needed the first check. My hand-typed version of the 20-byte prefix was one byte short.

## Flag

`CSCTF{1198b297c84064fab89d0f3e3e5308791165333c1b64da17185dd51493b6f339}`

## The lesson

Modbus has no logins and no signatures. Whoever reaches the network can send commands, so safety rules must be enforced by the equipment and not only written in a policy.
