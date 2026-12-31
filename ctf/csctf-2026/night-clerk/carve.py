#!/usr/bin/env python3
"""Night Clerk (CSCTF 2026): carve deleted .docx files and decode their tracked insertions.

  python3 carve.py terminal.dd                   standard library only
"""
import io
import re
import struct
import sys
import zipfile

image = open(sys.argv[1], "rb").read()

for end in re.finditer(b"PK\x05\x06", image):
    # The end record stores the size and position of the file list, which gives the start.
    size, offset = struct.unpack_from("<II", image, end.start() + 12)
    start = end.start() - size - offset
    if start < 0 or image[start:start + 4] != b"PK\x03\x04":
        continue
    try:
        archive = zipfile.ZipFile(io.BytesIO(image[start:end.start() + 22]))
        document = archive.read("word/document.xml").decode("utf-8")
    except (zipfile.BadZipFile, KeyError, ValueError):
        continue
    print(f"document at offset {start:#x}")
    for inserted in re.findall(r"<w:ins\b.*?</w:ins>", document, re.S):
        text = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", inserted))
        print("  inserted text:", text[:80])
        if re.fullmatch(r"(?:[0-9a-fA-F]{2}){8,}", text):
            data = bytes.fromhex(text)
            key = data[0] ^ ord("C")            # the flag starts with a known letter
            print(f"  key {key:#04x}:", bytes(b ^ key for b in data))
