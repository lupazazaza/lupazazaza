# Entitlement

**HI Cyber Con 2026 · Reverse engineering · 59 points**

## The task

A licence checker from a company that protects its code very carefully. The description says that the key is probably right and still does not work.

That turned out to be the best hint. The problem is not only the key, but also how the program is started.

## Layer 1: packed code

The text inside the file is unreadable, and the real code exists only in memory. I did not try to understand the packing. I let the program unpack itself, stopped it when it asked for input and saved its memory.

## Layer 2: it knows it is being watched

Linux shows in `/proc/self/status` whether a process is being debugged, and the program reads that file. It does not complain. It quietly calculates a different key, and that is why the right one "does not work".

It also calculates a checksum of its own code. An ordinary breakpoint changes one byte of the program, so it spoils the result as well. Hardware breakpoints change nothing, because the processor keeps them in special registers. With them I could change the result of the check and leave the code alone.

## Layer 3: a processor inside the program

The check itself is written for a small virtual machine. I wrote down its commands, built an emulator in Python and compared it with the real program on random input. Once both always agreed, I could experiment with the emulator instead of reading every instruction.

## Layer 4: a weak curve

The large constants belong to an elliptic curve. Finding a secret multiplier on a good curve is impossible, so the first thing to check is how many points the curve has. Here the number was equal to the prime it is built on. Such curves are called anomalous, and Smart's attack solves them at once.

## Layer 5: patience

The last step is a long chain of 2048-bit squarings. It cannot be shortened, so I let it run. Then I gave the recovered input to the original program, started normally, and it printed the flag.

## The lesson

- When a correct answer is rejected, ask what is different about *your* run.
- Test an emulator against the original before trusting it.
- Before attacking a curve, count its points.
