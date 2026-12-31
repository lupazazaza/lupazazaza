# r37_5ervic3

**niteCTF 2026 · Pwn** · request forger: [forge_request.py](forge_request.py) · exploit: [exploit.py](exploit.py)

## The target

A Zephyr RTOS image for AArch64 runs in QEMU, with its serial port exposed over the network. `run.sh` has one important option: `-semihosting`. It lets the guest ask QEMU to do things on the host. `flag.txt` lies next to the kernel, outside the guest.

Two threads share one request buffer:

- `reader` copies serial input into the buffer (up to 256 bytes) and stores the length when a line ends;
- `service` checks the request and handles it.

## The race

Simplified from the disassembly of `service`:

```c
len = req.len;
if (len > 0x40) return reject();
if (len != 0x28 || !validate_request(req.buf, len)) return;
for (i = 100; i; i--) {
    len = req.len;                 // read again
    if (len != 0x28) break;
    k_busy_wait(4000);
}
handle_request(len);               // memcpy(stack_buf, req.buf, len)
```

The limit is checked on the first read, but the copy uses the later one. The loop waits up to about 0.4 seconds for the length to change. So we send a valid 40-byte line, wait 50 ms, and send a longer line. `memcpy` then writes past a 64-byte stack buffer.

## Passing validation

`validate_request` mixes five 8-byte blocks with additions, rotations and XORs, and compares the running state with a table. Every operation can be undone, so I ran it backwards from the table. The only accepted request turned out to be readable:

```
t0+r34ch+hw+h3av3n+y0u+n33d+t0+d13+f1rs7
```

## The fake flag

The image has a `win` function that decrypts and prints a flag. Jumping there works, but it prints `nite{claudetheftauto_aint_real_like_this_flag}`, which the scoreboard rejects. The real flag is only in the file on the host.

## Reading the host file

`service_escape` is a ready-made gadget:

```asm
ldp  x0, x1, [sp], #0x10
ldr  x9, [sp], #8
hlt  #0xf000              ; semihosting call: x0 = operation, x1 = parameters
mov  x30, x9
ret
```

Operation `0x12` is `SYS_SYSTEM`, which runs a command on the host. Its output goes to the same serial stream.

`handle_request` keeps its own return address *below* the buffer, so the overflow cannot reach it. It does reach the one saved by its caller, `service`:

| Offset | Value | Purpose |
|---|---|---|
| `0x48` | `service_escape` | saved return address of `service` |
| `0x70` | `0x12` | x0, `SYS_SYSTEM` |
| `0x78` | request buffer + `0x90` | x1, pointer to the parameters |
| `0x80` | sleep loop in `win` | x9, a safe place to return to |
| `0x90` | command address, length | parameters |
| `0xa0` | `cat flag.txt` | the command |

The request buffer is at a fixed address, so the pointers are known in advance. The payload must not contain `\n` or `\r`, because the reader ends the line there.

## Flag

`nite{t0ct0u_m3_b4by_354d65e2}`

## The lesson

- A check protects only the value it looked at. If shared memory is read again, it has to be checked again.
- Submit a flag before trusting it. One stored inside the handout is probably bait.
