# Radar Silence

**CSCTF 2026 · Networking · 120 points**

## The task

A short network capture from a radar station, `rdr37`. Did a secret token leave it, and which one?

## The odd names

Almost all DNS requests are for one internal zone. A few go somewhere else and follow a pattern:

```
<chunk>.<number>.<label>.<other zone>
```

DNS is rarely blocked, so malware likes to hide data in the names it asks for. All of these names also resolved to the same outside address, the collector.

## Putting it together

The numbers matter: the parts were sent in the order 02, 00, 03, 01. Sorted by number they are

```
miytaojxmy3gk  ojxg4ydcnldmf  rtamrzg5sgiyz  tgmztknjqhfta
```

DNS names ignore upper and lower case, which rules out Base64. Letters and the digits 2 to 7 point to Base32:

```python
import base64
s = "miytaojxmy3gkojxg4ydcnldmfrtamrzg5sgiyztgmztknjqhfta".upper()
print(base64.b32decode(s + "=" * (-len(s) % 8)).decode())
# b1097f6e977015cac0297ddc3335509f
```

The result is 32 hex characters, exactly the shape the task asks for.

## Flag

`CSCTF{rdr37_rotation_b1097f6e977015cac0297ddc3335509f}`

## The lesson

Look at *who* is asked, not only at what is asked. A second DNS zone with long random names is worth an alert.
