#!/usr/bin/env python3
"""r37_5ervic3 (niteCTF 2026): invert validate_request and print the accepted request."""
import struct
M=0xffffffff
def ror(x,r): r&=31; return ((x>>r)|(x<<(32-r)))&M if r else x&M
def rol(x,r): return ror(x,(32-r)&31)
C6=[0x9e3779b9,0x3c6ef372,0xdaa66d2b,0x78dde6e4,0x1715609d,0xb54cda56,0x5384540f,0xf1bbcdc8]
C5=[0x85ebca6b,0x0bd794d6,0x91c35f41,0x17af29ac,0x9d9af417,0x2386be82,0xa97288ed,0x2f5e5358]

def mix(a,b):
    w2,w3=a&M,b&M
    for i in range(8):
        w2=ror(w2,27); w2=(w2+w3)&M; w2^=C6[i]
        w3=(w2 ^ ror(w3,25))&M
        w2=ror(w2,29); w2=(w2+w3)&M; w2^=C5[i]
        w3=(w2 ^ ror(w3,21))&M
    return w2,w3

def unmix(a,b):
    w2,w3=a&M,b&M
    for i in reversed(range(8)):
        # invert: w3 = w2 ^ ror(w3_mid,21)  -> w3_mid = rol(w2^w3,21)
        w3m=rol((w2^w3)&M,21)
        # w2 = ror(w2p,29); w2 += w3m; w2 ^= C5[i]   (forward order: ror, add, xor)
        w2=(w2 ^ C5[i])&M
        w2=(w2 - w3m)&M
        w2=rol(w2,29)            # undo ror(,29)
        w3=w3m
        # first half: w3 = w2f ^ ror(w3o,25) ; w2f is current w2
        w3o=rol((w2^w3)&M,25)
        w2=(w2 ^ C6[i])&M
        w2=(w2 - w3o)&M
        w2=rol(w2,27)
        w3=w3o
    return w2,w3

# self-test
import random
for _ in range(1000):
    a=random.getrandbits(32); b=random.getrandbits(32)
    assert unmix(*mix(a,b))==(a,b)
print("mix/unmix identity OK")

magic=[(0x69bc0c88,0xd4b67cea),(0x50900d97,0x9ceba5ca),(0x926c1781,0x43483f75),(0x323fb4ec,0x60f964cf),(0xc87f32ba,0x1272d1cc)]
w11=0x12345678; w10=0x9abcdef0
req=b''
for i in range(5):
    mixed_a = (w11 ^ rol(magic[i][0],16)) & M
    mixed_b = (w10 ^ rol(magic[i][1],24)) & M
    w11=magic[i][0]; w10=magic[i][1]
    a,b=unmix(mixed_a,mixed_b)
    req += struct.pack('<II',a,b)
print("request:", req.decode())
print("hex:", req.hex(), "len", len(req))
print("has 0x0a?", 0x0a in req, " has 0x0d?", 0x0d in req)

# verify by running validate logic forward
def validate(req):
    w10=0x9abcdef0; w11=0x12345678
    for i in range(5):
        w1,w0=struct.unpack('<II',req[i*8:i*8+8])
        ma,mb=mix(w1,w0)
        w11=ror((w11^ma)&M,16)
        if w11!=magic[i][0]: return False
        w10=ror((w10^mb)&M,24)
        if w10!=magic[i][1]: return False
    return True
print("validate(req) =", validate(req))
