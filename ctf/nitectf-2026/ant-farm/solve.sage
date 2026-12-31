# ANT Farm (niteCTF 2026). Usage: sage solve.sage capture.json
# Needs exchange.py from the challenge handout in the current directory, and pycryptodome.
#
# capture.json holds one session, with values exactly as the service prints them:
#   {"P": "0x.. 0x..", "Q": "0x.. 0x..", "leaked": ["0x..", "0x..", "0x.."],
#    "G": "0x.. 0x..", "B": "0x.. 0x..", "ct": "..",
#    "sigs": [{"msg": "..", "r": "0x..", "s": "0x.."}, {...}]}
# Take the two signatures right after the tap, before any other tap.
import hashlib, json, os, sys
from Crypto.Cipher import AES
sys.path.insert(0, os.getcwd())
from exchange import FP, ORD, anchor, warp, pack, E256, G256, n256, p256

cap = json.load(open(sys.argv[1]))
point = lambda s: E256(*[int(v, 16) for v in s.split()])
P, Q = point(cap["P"]), point(cap["Q"])
leaked = [int(v, 16) for v in cap["leaked"]]
sha = lambda b: int.from_bytes(hashlib.sha256(b).digest(), "big")
xint = lambda pt: int(pt.xy()[0])

# 1. Backdoor: the small scalar is e in P = e*Q, not d in Q = d*P.
e = None
for bits in (24, 32, 40):
    try:
        e = int(discrete_log(P, Q, ord=n256, bounds=(1, 2**bits), operation="+"))
        break
    except ValueError:
        print("e is not below 2^%d" % bits, flush=True)
assert e is not None and e * Q == P
print("e =", e, flush=True)

# 2. State recovery: brute-force the 16 hidden bits of the first output.
def step(s):
    s = xint(s * P)
    return s, xint(s * Q)

state = None
for low in range(2**16):
    x = (leaked[0] << 16) | low
    if x < p256 and E256.is_x_coord(x):
        s = xint(e * E256.lift_x(GF(p256)(x)))
        if xint(s * Q) >> 16 == leaked[1]:
            state = s
            break
assert state is not None
state, o3 = step(state)
assert o3 >> 16 == leaked[2]
state, o4 = step(state)
state, o5 = step(state)
state, o6 = step(state)
state, o7 = step(state)
print("generator state recovered", flush=True)

# 3. First half: rebuild the pairing key from the public point B.
a = sha(o4.to_bytes(32, "big")) % FP or 1
keph = sha(o5.to_bytes(32, "big")) % ORD or 1
curve, base = anchor(a)
F2 = curve.base_ring()
bx, by = [int(v, 16) for v in cap["B"].split()]
shared = curve(F2(bx), F2(by)).tate_pairing(warp(base), ORD, 2) ** keph
key = hashlib.sha256(pack(shared)).digest()[:16]
f1 = AES.new(key, AES.MODE_CTR, nonce=bytes(8)).decrypt(bytes.fromhex(cap["ct"]))

# 4. Second half: two signatures, two linear equations in Dhi and Dlo.
Zn = Integers(n256)
rows, rhs = [], []
for sig, out in zip(cap["sigs"], (o6, o7)):
    r, s, h = int(sig["r"], 16), int(sig["s"], 16), sha(bytes.fromhex(sig["msg"]))
    rows.append([Zn(s * 2**236 - r * 2**100), Zn(-r)])
    rhs.append(Zn(h - s * (out >> 20)))
dhi, dlo = [int(v) for v in matrix(Zn, rows).solve_right(vector(Zn, rhs))]
assert dlo < 2**100
D = dhi * 2**100 + dlo
f2 = int(D).to_bytes((int(D).bit_length() + 7) // 8, "big")
print((f1 + f2).decode())
