# Operation Dawn: The Relay Tap

**CSCTF 2026 · Forensics · 120 points** · script: [decode.py](decode.py)

## The task

A small, noisy network capture. One order was delivered in it, and some messages appear more than once with different contents.

## Finding the protocol

DNS, ARP and ordinary web traffic are background. One TCP session on port 7443 carries binary data that starts with `ARLY`, and its first message describes the protocol in plain text:

| Field | Size |
|---|---|
| `ARLY` | 4 bytes |
| Type: 0 description, 1 client nonce, 2 server nonce, 3 order | 1 byte |
| Length | 2 bytes |
| Body | as given |

```
key       = SHA-256(client nonce || server nonce)
keystream = SHA-256(key || 0) || SHA-256(key || 1) || ...
order     = body XOR keystream
```

Both nonces are sent openly, so anyone who can see the traffic can compute the key.

## Which copy is real

Two packets carry the same part of the stream with different contents. TCP itself decides between them:

- one has a correct checksum, was confirmed by the receiver and decrypts to readable text;
- the other has a wrong checksum, so the receiver would have dropped it. It decrypts to noise.

## Flag

`CSCTF{16_cobalt_ingot_rowan_fathom_ca8f4addb0}`

## The lesson

- Encryption with a key made only from public values hides nothing.
- A capture shows what was *sent*. Checksums and acknowledgements show what was *received*.
