"""What halving every coherence does to other responses, for several control sets."""
import numpy as np
from own_fleet import *
rng=np.random.default_rng(9001); lines=np.arange(100,1901,20.)
def frf(name,rows,drv):
    f,z,phi,psi=model(name); w=2*np.pi*f; W=2*np.pi*lines[:,None]
    return np.einsum('om,lm,dm->lod',phi[rows],-W**2/(w**2-W**2+2j*z*w*W),psi[drv],optimize=True)
def halve(A): d=A*np.eye(A.shape[-1]); return d+(A-d)*np.sqrt(.5)
P=lambda T,A:np.einsum('lga,lab,lgb->lg',T,A,T.conj()).real
def report(tag,T,A,Hc,gain=None):
    ch=10*np.log10(P(T,halve(A))/P(T,A)); s=np.linalg.svd(Hc,compute_uv=False); q=np.quantile(ch,[.05,.5,.95])
    x=''
    if gain is not None:   # achieved control level change
        cc=10*np.log10(P(gain,halve(A))/P(gain,A)); x=f' | achieved control change median {np.median(cc):+.2f}; gauge minus mean control, median {np.median(ch-cc.mean(1,keepdims=True)):+.2f} dB, up {100*np.mean(ch>cc.mean(1,keepdims=True)):.0f}%'
    print(f'{tag:58s} cond {np.median(s[:,0]/s[:,-1]):9.1f}  dB 5/50/95 {q[0]:+.2f} {q[1]:+.2f} {q[2]:+.2f}  up {100*np.mean(ch>0):.0f}% up>1dB {100*np.mean(ch>1):.0f}%  min {ch.min():+.2f}{x}',flush=True)
def cond(H): s=np.linalg.svd(H,compute_uv=False); return np.median(np.log10(s[:,0]/s[:,-1]))
for name in ('barc','frame6','frame12'):
    R=fleet_roots(name,1000,lines,rng); A=np.einsum('nlak,nlbk->lab',R,R.conj(),optimize=True)/len(R); del R
    R1=fleet_roots(name,1,lines,np.random.default_rng(5),nominal=True)[0].astype(complex); A1=np.einsum('lak,lbk->lab',R1,R1.conj())
    no=A.shape[-1]; nd=model(name)[3].shape[0]; ctl=list(range(6)); gau=list(range(6,no)); pk=np.linspace(0,nd-1,6).round().astype(int)
    sub=lambda M,c:M[:,c][:,:,c]
    Hc,Hg=frf(name,ctl,pk),frf(name,gau,pk); print('\n',name)
    report('stated set, exact inverse',Hg@np.linalg.inv(Hc),sub(A,ctl),Hc)
    report('stated set, exact inverse, one nominal flight',Hg@np.linalg.inv(Hc),sub(A1,ctl),Hc)
    U,s,Vh=np.linalg.svd(Hc)
    for lam in (.01,.03,.1,.3):
        inv=np.einsum('lki,lk,lok->lio',Vh.conj(),s/(s**2+(lam*s[:,:1])**2),U.conj())
        report(f'stated set, Tikhonov {lam} of largest singular value',Hg@inv,sub(A,ctl),Hc,Hc@inv)
    # better conditioned: exchange search on controls (any output) and drives
    r2=np.random.default_rng(1); best=(9,None,None)
    for _ in range(6):
        c=list(r2.choice(no,6,False)); d=list(r2.choice(nd,6,False)); v=cond(frf(name,c,d))
        for it in range(250):
            c2,d2=list(c),list(d)
            if nd>6 and r2.random()<.4: d2[r2.integers(6)]=r2.choice([x for x in range(nd) if x not in d])
            else: c2[r2.integers(6)]=r2.choice([x for x in range(no) if x not in c])
            v2=cond(frf(name,c2,d2))
            if v2<v: c,d,v=c2,d2,v2
        if v<best[0]: best=(v,c,d)
    _,c,d=best; g=[x for x in range(no) if x not in c]; H1=frf(name,c,d)
    report('six better-conditioned controls, exact inverse',frf(name,g,d)@np.linalg.inv(H1),sub(A,c),H1)
    # several random square sets, and over-determined sets
    for m in (6,9,12,18):
        out=[]
        for t in range(12):
            c=list(r2.choice(no,m,False)); g=[x for x in range(no) if x not in c]; H1=frf(name,c,pk); pi=np.linalg.pinv(H1); T=frf(name,g,pk)@pi; a=sub(A,c)
            ch=10*np.log10(P(T,halve(a))/P(T,a)); K=H1@pi; cc=10*np.log10(P(K,halve(a))/P(K,a)).mean(1,keepdims=True)
            out.append([10**cond(H1),np.median(ch),100*np.mean(ch>0),np.median(ch-cc),100*np.mean(ch>cc)])
        o=np.array(out); print(f'  {m} random controls, 6 drives, 12 draws: cond {np.median(o[:,0]):.0f}; median change dB median {np.median(o[:,1]):+.2f} range {o[:,1].min():+.2f} to {o[:,1].max():+.2f}; up {np.median(o[:,2]):.0f}%; relative to achieved control level {np.median(o[:,3]):+.2f} range {o[:,3].min():+.2f} to {o[:,3].max():+.2f}, up {np.median(o[:,4]):.0f}%',flush=True)
    q=np.random.default_rng(3); T=q.standard_normal((len(lines),200,6))+1j*q.standard_normal((len(lines),200,6))
    report('null: random gauge weights scaled by control level',T/np.sqrt(np.einsum('lii->li',sub(A,ctl)).real)[:,None],sub(A,ctl),Hc)
