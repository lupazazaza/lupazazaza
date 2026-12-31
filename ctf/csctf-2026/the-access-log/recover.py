#!/usr/bin/env python3
"""Operation Dawn: The Access Log (CSCTF 2026): rebuild a secret from a time-based blind SQL injection.

  python3 recover.py access.log
"""
import re
import sys
from urllib.parse import unquote_plus

REQUEST = re.compile(r'"GET (\S+) HTTP[^"]*".* rt=([\d.]+)\s*$')
PROBE = re.compile(r"SUBSTR\((\w+),(\d+),1\)='(.)',SLEEP\((\d+)\)")

hits = {}
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    request = REQUEST.search(line)
    probe = request and PROBE.search(unquote_plus(request[1]))
    if probe and float(request[2]) >= int(probe[4]) - 0.5:      # slow answer = "yes"
        hits.setdefault(int(probe[2]), set()).add(probe[3])

if not hits:
    sys.exit("no slow probes found")
problems = [i for i in range(1, max(hits) + 1) if len(hits.get(i, ())) != 1]
if problems:
    print("positions without exactly one hit:", problems)
print("".join(min(hits.get(i, "?")) for i in range(1, max(hits) + 1)))
