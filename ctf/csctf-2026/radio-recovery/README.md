# Operation Dawn: Radio Recovery

**CSCTF 2026 · Reverse engineering · 120 points** · script: [unpack.py](unpack.py)

## The task

`firmware.bin` is a 1 MiB image from a field radio. We need its admin token.

## The container

The file starts with `DWFW` and a table of four sections: a loader, the boot settings, a list of messages and the file system. Each entry has a CRC, which confirms that the table was read correctly.

## The file system that would not unpack

The last section looks like zlib data, but unpacking fails with "need dictionary". Zlib can be given a preset dictionary that both sides must have, and the data names it by its Adler-32 checksum. So there is nothing to guess: calculate the checksum of every section and compare. The list of messages matched.

After that the section opens as a cpio archive with the radio's settings and start-up scripts.

## The token

One start-up script explains how the token is stored: each byte is XORed with a byte of the radio's MAC address, six bytes in a loop. The MAC is in the boot settings, but there are **two** copies of them:

| Copy | Counter | MAC |
|---|---|---|
| 1 | 6 | `00:11:22:33:44:55` |
| 2 | 7 | the real one |

This is normal for U-Boot: it keeps two copies so that a failed write cannot break the device, and the higher counter wins. The older copy is a trap. It has a valid checksum and gives nonsense instead of an error.

## The lesson

- An error message can be a clue. "Need dictionary" names the exact feature to look up.
- When a device keeps two copies of something, find out how it picks one before you use either.
