#!/usr/bin/env python3
"""Diagraphephobia (SpookyCTF 2026): read the covered text of a PDF and decrypt it.

  python3 decrypt.py document.pdf

Needs pycryptodome and poppler-utils (pdfinfo, pdftotext).
"""
import base64
import re
import subprocess
import sys

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad


def run(*command):
    return subprocess.run(command, capture_output=True, check=True).stdout.decode("utf-8", "replace")


pdf = sys.argv[1]
key = re.search(r"^Subject:\s*(.*)$", run("pdfinfo", pdf), re.M)[1].strip().encode()
print("key:", key, len(key), "bytes")

lines = (line.strip() for line in run("pdftotext", "-raw", pdf, "-").splitlines())
encoded = "".join(line for line in lines if re.fullmatch(r"[A-Za-z0-9+/]{16,}={0,2}|[A-Za-z0-9+/]+={1,2}", line))
data = base64.b64decode(encoded)
print("encrypted text:", len(data), "bytes")
print(unpad(AES.new(key, AES.MODE_ECB).decrypt(data), 16).decode())
