"""Reindeer (niteCTF 2026), step 2: find the channel and read order of every trace.

  python3 em.py SEED      SEED 0..3; keep the run with the highest "ll"

Hidden-state EM: Viterbi over all read orders for each channel, then a refit of the
linear leakage model. Reads source.npy and crossing.npy from classify.py, writes emSEED.npz.
"""
import numpy as np, os, sys, time
np.set_printoptions(linewidth=200,precision=3,suppress=True)
T=np.load('traces.npz')['traces'].astype(float)
g=np.load('source.npy');Y=T[g==1];CR=1-np.load('crossing.npy')  # now 1 = idx>=8
LAY=np.array([[0]*8,[7,6,8,10,9,13,11,12],[12,8,10,9,11,13,6,7],[12,7,8,11,5,10,6,9],[4,5,6,10,7,11,9,8],[10,11,9,4,8,5,6,7],[6,2,4,5,7,3,9,8],[8,9,5,4,3,7,2,6]])
HW=np.array([bin(i).count('1') for i in range(256)])
W0=int(os.environ.get('W0',10));ph=[q for q in range(W0,W0+15) if q%15!=6]
E=np.stack([Y[:,[15*n+q for q in ph]] for n in range(8)],1) # N,8,14
for n in range(8): E[:,n]-=E[:,n].mean(0)
N=len(Y)
def feat(o,i,po,pi,first,full):
    F=[HW[o],HW[i],(i>=8)*1,np.where(first,0,HW[o^po]),np.where(first,0,HW[i^pi]),np.where(first,0,HW[po]),np.where(first,0,(pi>=8)*1),first*1,np.ones_like(o)]
    if full:
        F+=[(o==k)*1 for k in range(1,7)]+[(i==k)*1 for k in range(2,13)]
        F+=[np.where(first,0,(pi==k)*1) for k in range(2,13)]+[np.where(first,0,(po==k)*1) for k in range(1,7)]
        F+=[np.where(first,0,((o^po)>>k)&1) for k in range(2)]
    return np.stack(F,-1).astype(float)
pc=np.array([HW[m] for m in range(256)])
trans=[]  # per step n: arrays mask,last,new
for n in range(8):
    ms=[(m,l,o) for m in range(256) if pc[m]==n for l in (range(8) if n else [0]) if (n==0 or m>>l&1) for o in range(8) if not m>>o&1]
    trans.append(np.array(ms))
def viterbi(B,P,full):
    best=np.full(N,-1e18);bo=np.zeros((N,8),int);bc=np.zeros(N,int);allc=np.zeros((N,8))-1e18
    Q=np.linalg.cholesky(P); EQ=E@Q
    oo,pp=np.meshgrid(range(8),range(8),indexing='ij')
    for c in range(1,8):
        S=np.full((N,256,8),-1e18);S[:,0,0]=0;BP=[]
        for n in range(8):
            f=feat(oo,LAY[c][oo],pp,LAY[c][pp],np.full((8,8),n==0),full)
            mu=(f@B)@Q  # 8,8,d
            e=-0.5*(((EQ[:,n]**2).sum(-1))[:,None,None]-2*np.einsum('nd,opd->nop',EQ[:,n],mu)+(mu**2).sum(-1)[None])
            t=trans[n];S2=np.full((N,256,8),-1e18);bp=np.zeros((N,256,8),np.int8)
            for l in range(8):
                for o in range(8):
                    sel=t[(t[:,1]==l)&(t[:,2]==o)]
                    if len(sel)==0: continue
                    m=sel[:,0];v=S[:,m,l]+e[:,o,l][:,None];nm=m|(1<<o)
                    cur=S2[:,nm,o];w=v>cur
                    S2[:,nm,o]=np.where(w,v,cur);bp[:,nm,o]=np.where(w,l,bp[:,nm,o])
            S=S2;BP.append(bp)
        sc=S[:,255].max(1);last=S[:,255].argmax(1);allc[:,c]=sc
        u=np.where(sc>best)[0];best[u]=sc[u];bc[u]=c
        m=np.full(N,255);l=last.copy();r=np.arange(N);O=np.zeros((N,8),int)
        for n in range(7,-1,-1):
            O[:,n]=l;pl=BP[n][r,m,l];m=m^(1<<l);l=pl.astype(int)
        bo[u]=O[u]
    return best,bc,bo,allc
def mstep(c,O,full):
    I=LAY[c[:,None],O];PO=np.roll(O,1,1);PI=np.roll(I,1,1);fi=np.zeros_like(O,bool);fi[:,0]=True
    F=feat(O,I,PO,PI,fi,full).reshape(N*8,-1);X=E.reshape(N*8,-1)
    B=np.linalg.lstsq(F,X,rcond=None)[0];R=X-F@B;C=R.T@R/len(R)+1e-9*np.eye(X.shape[1])
    ll=-0.5*len(R)*np.linalg.slogdet(C)[1]
    return B,np.linalg.inv(C),ll,1-R.var(0)/X.var(0)
if __name__=='__main__':
    seed=int(sys.argv[1]);rng=np.random.default_rng(seed)
    flip=[(seed>>k)&1 for k in range(3)]
    c=np.zeros(N,int);O=np.zeros((N,8),int)
    for t in range(N):
        k=CR[t].sum();cs={6:[1,2],5:[3],4:[4,5],2:[6,7]}.get(k,[3]);c[t]=rng.choice(cs)
        hi=list(rng.permutation(np.where(LAY[c[t]]>=8)[0]));lo=list(rng.permutation(np.where(LAY[c[t]]<8)[0]))
        for n in range(8):
            s=hi if CR[t,n] else lo
            if not s: s=lo if CR[t,n] else hi
            O[t,n]=s.pop()
    B,P,ll,r2=mstep(c,O,False)
    old=None
    for it in range(40):
        full=it>=14
        best,c,O,allc=viterbi(B,P,full)
        B,P,ll,r2=mstep(c,O,it>=13)
        ch=1. if old is None else (O!=old).mean()
        old=O.copy()
        if it%4==3 or ch<1e-4: print(seed,it,'ll',round(ll),'chg',round(ch,4),np.bincount(c,minlength=8),'r2',r2[:14],flush=True)
        if it>15 and ch<1e-4: break
    np.savez('em%d.npz'%seed,c=c,O=O,allc=allc,B=B,P=P,ll=ll)
