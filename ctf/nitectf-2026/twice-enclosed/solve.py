#!/usr/bin/env python3
"""Twice Enclosed (niteCTF 2026).

  python3 solve.py local              runs challenge.py from the handout (with your own secret.py)
  python3 solve.py live HOST PORT     TLS service

challenge.py must be next to this file for local mode and needs pycryptodome.
"""
import os, random, re, select, socket, ssl, subprocess, sys, time

T = 4
MESSAGE = b"i'll ask nicely, please give me the flag"
HERE = os.path.dirname(os.path.abspath(__file__))

def gf128_mul(x, y):
    R = 0xe1 << 120
    z = 0; v = y
    for i in range(128):
        if (x >> (127 - i)) & 1:
            z ^= v
        v = (v >> 1) ^ R if (v & 1) else (v >> 1)
    return z

ONE = 1 << 127   # multiplicative identity in GCM's GF(2^128)
def gf_pow(a, e):
    r = ONE
    while e:
        if e & 1: r = gf128_mul(r, a)
        a = gf128_mul(a, a); e >>= 1
    return r

def gf_inv(a):
    return gf_pow(a, (1 << 128) - 2)

def ghash_full(h, data):
    L = len(data)
    pdata = data + b'\x00' * ((16 - L % 16) % 16)
    blocks = [pdata[i:i+16] for i in range(0, len(pdata), 16)]
    blocks.append((L*8).to_bytes(16,'big'))
    y = 0
    for b in blocks:
        y = gf128_mul(y ^ int.from_bytes(b,'big'), h)
    return y

# ---- mult-by-a as linear map over GF(2); columns[j] = gf128_mul(a, 1<<j) ----
def mult_columns(a):
    return [gf128_mul(a, 1 << j) for j in range(128)]

def rowform(cols, p):
    # linear functional for output bit p: int with bit j set if cols[j] has bit p
    r = 0
    for j in range(128):
        if (cols[j] >> p) & 1:
            r |= (1 << j)
    return r

# ---- GF(2) linear solver; rows: list of (coef_int over nvars, rhs_bit) ----
def solve_gf2(rows, nvars):
    pivots = {}   # pivotcol -> augmented row int (coef bits 0..nvars-1, rhs bit nvars)
    for coef, rhs in rows:
        cur = coef | (rhs << nvars)
        for col in list(pivots):
            if (cur >> col) & 1:
                cur ^= pivots[col]
        c = cur & ((1 << nvars) - 1)
        if c == 0:
            if (cur >> nvars) & 1:
                return None, len(pivots)   # inconsistent
            continue
        piv = (c & -c).bit_length() - 1
        for col in list(pivots):
            if (pivots[col] >> piv) & 1:
                pivots[col] ^= cur
        pivots[piv] = cur
    sol = 0
    for col, prow in pivots.items():
        if (prow >> nvars) & 1:
            sol |= (1 << col)
    return sol, len(pivots)

# ---------------- transport ----------------
class IO:
    def __init__(self, mode, target):
        if mode == 'local':
            self.p = subprocess.Popen(target, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.DEVNULL, bufsize=0, cwd=HERE)
            self.sock = None
        else:
            host, port = target
            raw = socket.create_connection((host, port), timeout=30)
            ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
            self.sock = ctx.wrap_socket(raw, server_hostname=host); self.sock.settimeout(30)
            self.p = None
        self.buf = ''
    def _write(self, data):
        if self.p: self.p.stdin.write(data); self.p.stdin.flush()
        else: self.sock.sendall(data)
    def _readsome(self):
        if self.p:
            fd = self.p.stdout.fileno()
            r,_,_ = select.select([fd],[],[],0.1)
            if r:
                try: return os.read(fd, 4096)
                except OSError: return b''
            return b''
        try: return self.sock.recv(4096)
        except socket.timeout: return b''
    def recv_until(self, regex, timeout=30):
        t0 = time.time()
        while time.time() - t0 < timeout:
            m = regex.search(self.buf)
            if m: return m
            chunk = self._readsome()
            if not chunk: time.sleep(0.005)
            else: self.buf += chunk.decode(errors='replace')
        return regex.search(self.buf)
    def drain(self, sec=1.5):
        t0=time.time()
        while time.time()-t0<sec:
            c=self._readsome()
            if c: self.buf+=c.decode(errors='replace')
            else: time.sleep(0.01)
    def query(self, msg):
        self.buf=''
        self._write(b'1\n'); self._write(msg.hex().encode()+b'\n')
        rx = re.compile(r'([0-9a-f]{%d})\n([0-9a-f]{32})\n' % (T//4))
        m = self.recv_until(rx)
        if not m: return None, None
        return int(m.group(1),16), int(m.group(2),16)
    def forge(self, msg, claimed):
        self.buf=''
        self._write(b'2\n'); self._write(msg.hex().encode()+b'\n')
        self._write(('%032x'%claimed).encode()+b'\n')
        rx=re.compile(r'(nope|here is your flag|nite\{)')
        self.recv_until(rx)
        self.drain(0.5)
        return self.buf

def blocks2(a1,a2): return a1.to_bytes(16,'big')+a2.to_bytes(16,'big')

def main():
    mode=sys.argv[1]
    if mode=='local':
        io=IO('local',[sys.executable, '-u', os.path.join(HERE,'challenge.py')])
    else:
        io=IO('live',(sys.argv[2],int(sys.argv[3])))
    io.drain(1.5)

    # ---- Phase 1: recover h1 (unknowns [H3(128)|H2(128)|C(128)]) ----
    print('[*] phase1: querying for h1 ...',flush=True)
    rows=[]; NQ=170
    for _ in range(NQ):
        a1=random.getrandbits(128); a2=random.getrandbits(128)
        m=blocks2(a1,a2)
        if m==MESSAGE: continue
        t1,t2=io.query(m)
        if t1 is None: continue
        c1=mult_columns(a1); c2=mult_columns(a2)
        for b in range(T):
            p=127-b
            r1=rowform(c1,p); r2=rowform(c2,p)
            coef = r1 | (r2<<128) | (1<<(256+p))
            rhs = (t1>>(T-1-b))&1
            rows.append((coef,rhs))
    sol,rank=solve_gf2(rows,384)
    print(f'[*] phase1 rows={len(rows)} rank={rank}',flush=True)
    if sol is None: print('[-] inconsistent phase1'); return
    H3=sol & ((1<<128)-1); H2=(sol>>128)&((1<<128)-1); C=(sol>>256)&((1<<128)-1)
    h1=gf128_mul(H3,gf_inv(H2))
    ok1 = gf128_mul(h1,h1)==H2 and gf128_mul(h1,H2)==H3
    print(f'[*] h1={h1:032x} consistent={ok1}',flush=True)
    if not ok1: print('[-] h1 bad'); return

    # ---- Phase 2: recover h2 via direct algebra on equal-tag1 (ker GHASH_h1) diffs ----
    #   2-block diff D=[D1, D1*h1]  -> delta = D1 * K1,  K1 = h2^2*(h2^h1)
    #   3-block diff E=[E1, E2, E1*h1^2 ^ E2*h1] -> delta = E1*Ka ^ E2*K1, Ka = h2^2*(h2^h1)^2
    #   => h2 = h1 ^ Ka*K1^-1
    print('[*] phase2: recover h2 ...',flush=True)
    h1_2 = gf128_mul(h1,h1)
    # K1 from 2-block pair
    a1=random.getrandbits(128); a2=random.getrandbits(128)
    D1=random.getrandbits(128) or 1; D2=gf128_mul(D1,h1)
    _,t2=io.query(blocks2(a1,a2))
    _,t2p=io.query(blocks2(a1^D1, a2^D2))
    K1 = gf128_mul(t2^t2p, gf_inv(D1))
    # Ka from 3-block pair
    b1=random.getrandbits(128); b2=random.getrandbits(128); b3=random.getrandbits(128)
    E1=random.getrandbits(128) or 1; E2=random.getrandbits(128)
    E3 = gf128_mul(E1,h1_2) ^ gf128_mul(E2,h1)
    mm  = b1.to_bytes(16,'big')+b2.to_bytes(16,'big')+b3.to_bytes(16,'big')
    mmp = (b1^E1).to_bytes(16,'big')+(b2^E2).to_bytes(16,'big')+(b3^E3).to_bytes(16,'big')
    _,u2=io.query(mm); _,u2p=io.query(mmp)
    dl = u2^u2p
    Ka = gf128_mul(dl ^ gf128_mul(E2,K1), gf_inv(E1))
    h2 = h1 ^ gf128_mul(Ka, gf_inv(K1))
    K1_pred = gf128_mul(gf128_mul(h2,h2), h2^h1)
    ok2 = (K1_pred == K1)
    print(f'[*] h2={h2:032x} consistent={ok2}',flush=True)
    if not ok2: print('[-] h2 bad'); return

    # ---- Phase 3: forge ----
    print('[*] phase3: forge ...',flush=True)
    D1=1; D2=gf128_mul(D1,h2)
    fm=bytearray(MESSAGE); d1b=D1.to_bytes(16,'big'); d2b=D2.to_bytes(16,'big')
    for i in range(16): fm[i]^=d1b[i]
    for i in range(16): fm[16+i]^=d2b[i]
    fm=bytes(fm)
    assert ghash_full(h2,fm)==ghash_full(h2,MESSAGE), 'ghash mismatch'
    assert fm!=MESSAGE
    _,claimed=io.query(fm)
    print(f'[*] fm={fm.hex()} claimed={claimed:032x}',flush=True)
    res=io.forge(fm,claimed)
    mflag=re.search(r'nite\{[^}]*\}',res)
    print('[*] forge resp tail:',repr(res[-150:]),flush=True)
    if mflag: print('FLAG:',mflag.group(0),flush=True)

main()
