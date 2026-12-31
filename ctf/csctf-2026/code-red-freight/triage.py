#!/usr/bin/env python3
"""Code Red Freight (CSCTF 2026): follow a device-code phishing session through Entra and M365 logs.

  python3 triage.py LOG_DIRECTORY                standard library only
"""
import csv
import json
import sys
from pathlib import Path

logs = Path(sys.argv[1])


def rows(pattern):
    for path in sorted(logs.glob(pattern)):
        with open(path, encoding="utf-8-sig", newline="") as handle:
            yield from csv.DictReader(handle)


# 1. The attacker's address: the only sign-in that used the device code flow.
attackers = set()
for row in rows("InteractiveSignIns_*.csv"):
    if row.get("Original transfer method") == "deviceCodeFlow":
        attackers.add(row["IP address"])
        print("device code sign-in:", row.get("Date (UTC)"), row["IP address"], row.get("Application"))

# 2. The device registered from that address.
for row in rows("AuditLogs_*.csv"):
    if "device" in row.get("Activity", "").lower() and row.get("IPAddress") in attackers:
        print("device:", row.get("Date (UTC)"), row["Activity"], "->", row.get("Target1DisplayName"))

# 3. Mailbox rules and downloads from that address.
downloads = []
for row in rows("UnifiedAuditLog_*.csv"):
    data = json.loads(row["AuditData"])
    if data.get("ClientIP") not in attackers:
        continue
    if row["Operation"] == "New-InboxRule":
        rule = {p["Name"]: p["Value"] for p in data.get("Parameters", [])}
        print("inbox rule:", rule.get("Name"), "forwards to", rule.get("ForwardTo") or rule.get("RedirectTo"))
    elif row["Operation"] == "FileDownloaded":
        downloads.append(data.get("SourceFileName"))
print("downloads:", len(downloads), downloads)
