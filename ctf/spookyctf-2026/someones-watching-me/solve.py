#!/usr/bin/env python3
"""I Feel Like Someone's Watching Me (SpookyCTF 2026): apply guessed words to a substitution cipher.

  python3 solve.py letter.txt "D'mp=I've" "fcp=the" ...

Known letters are decoded, unknown ones are shown as dots.
"""
import string
import sys

table = {}
for pair in sys.argv[2:]:
    cipher, plain = pair.lower().split("=")
    if len(cipher) != len(plain):
        sys.exit(f"different lengths: {pair}")
    for c, p in zip(cipher, plain):
        if c.isalpha() and table.setdefault(c, p) != p:
            sys.exit(f"{pair}: '{c}' already stands for '{table[c]}'")

if len(set(table.values())) != len(table):
    sys.exit("two cipher letters stand for the same letter, so one guess is wrong")


def decode(ch):
    if ch.lower() not in string.ascii_lowercase:
        return ch
    plain = table.get(ch.lower(), ".")
    return plain.upper() if ch.isupper() else plain


text = open(sys.argv[1], encoding="utf-8").read()
print("".join(map(decode, text)))
print("not known yet:", "".join(sorted({c for c in text.lower() if c in string.ascii_lowercase} - set(table))) or "-")
