# Operation Dawn: The Burnt Server

**CSCTF 2026 · Forensics · 120 points** · script: [rebuild.py](rebuild.py)

## The task

An archive with images of disks 0 and 2 from a server, and a note: one more drive is lost, and nobody remembers how the array was set up.

## Bringing back the disk

With three disks and one missing, RAID 5 is the natural guess. In RAID 5 every stripe satisfies

```
disk 0 XOR disk 1 XOR disk 2 = 0
```

so the lost disk is simply the XOR of the other two. The result began with a FAT16 boot sector, which confirmed both the array type and the file system.

## Finding the layout

The data is spread over the disks in blocks, and the parity block moves from stripe to stripe. There are four common ways to do that and only a few sensible block sizes, so the script tries them all. A correct guess gives a valid file table and readable file names. Here it was 64 KiB with a "right" layout; the symmetric and asymmetric variants gave the same files.

## The deleted file

The visible files were lists and logs of no interest. One deleted entry remained, `?RAIN.GZ`: FAT marks a deleted file by overwriting the first letter of its name. The table of its blocks was wiped too, but the start and the size were still recorded, and a small file is usually stored in one piece. Reading 16,599 bytes from the start block gave a valid archive, with the flag in a `MOVEMENT ORDER` line.

## The lesson

- RAID 5 survives the loss of a disk, and that also means an investigator needs one disk less.
- A checksum inside the format, such as the one in gzip, tells you whether a recovered file is really complete.
