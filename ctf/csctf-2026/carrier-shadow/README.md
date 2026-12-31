# Carrier Shadow

**CSCTF 2026 · Reverse engineering · 540 points** · tool: [hook.c](hook.c)

## The task

A Linux program that looks like a harmless hex viewer. The task says it carries a second program, and that searching its strings and data will find nothing.

## A strange list of imports

The help text is ordinary, but the functions it uses are not:

```
mmap  mprotect  munmap  getauxval  _setjmp  longjmp  getrandom
```

A hex viewer has no reason to prepare executable memory. This is what a program needs in order to load *another* program by itself, without `execve` and without writing a file. That is why nothing shows up on disk.

## Watching it load

I ran it in an isolated environment with a time limit and recorded its system calls. It reserves memory at `0x400000`, the usual address of a Linux program, fills it, and then makes one part executable and another writable. The payload is hidden inside the carrier in encoded form, but at this moment it lies in memory fully decoded.

## Taking a copy

A debugger did not work in that environment. `LD_PRELOAD` did: it lets my own `mprotect` run before the real one. When the carrier makes its last call before starting the payload, the hook writes the memory to a file.

The dump is a normal ELF program, and the flag is plain text inside it. To be sure that the flag was fixed and not built from the environment, I ran the carrier again under another user, with an empty environment and different arguments. The output did not change.

## Flag

`CSCTF{b3Oz2vgRuhe66X7SaM1B8qhUjfM2hV}`

## The lesson

- Hidden code must be decoded before it can run. Waiting for that moment is often easier than breaking the encoding.
- Imports say what a program *can* do, whatever its help text claims.
