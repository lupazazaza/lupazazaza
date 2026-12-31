# Night Clerk

**CSCTF 2026 · Forensics · 120 points** · script: [carve.py](carve.py)

## The task

We get `terminal.dd`, an 8 MB image of an NTFS disk. The text also mentions a photo and a network capture, but says they are not provided.

## Finding the document

Listing the disk shows deleted files, but their records no longer lead to any data. The bytes themselves may still be there, so I searched the raw image instead.

A `.docx` file is a ZIP archive. It starts with `PK\x03\x04`, and a record near the end (`PK\x05\x06`) says how large the archive is. Cutting out that range gave a deleted file, `night_audit.docx`.

## The hidden text

The visible paragraph is not interesting. The document has tracked changes, and the text that was *inserted* is a long hex string. Scraps of the author's own instructions, left elsewhere on the disk, also pointed to the insertion.

## The key

Decoding the hex gives unreadable bytes: they were XORed with a single byte. The key was probably meant to come from one of the missing exhibits, but it is not needed. Every flag starts with `C`, so

```
key = first byte XOR 'C'
```

The check is easy: every byte must become readable, and the last one must be `}`.

## The lesson

- Deleting a file often removes only its record. File signatures still find the content.
- A known flag format is known plaintext, which is enough to break a one-byte XOR.
