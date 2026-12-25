"""Sections 6.4 and 6.5: axis by axis, the damage-weighted sum and the average by time on missions of its own, with code of
its own (no package, no study library): the number of events varied, and events in opposed directions. Written for the independent check of the study. SIMULATED.
Run: python mission_rules.py DAMAGE_WORK MISSIONS NAME [NAME ...]      (names: barc, frame0 to frame4)

Copyright 2026 Kevin Cross. MIT license."""
import sys,numpy as np
from math import gamma
R=sys.argv[1]; NM=int(sys.argv[2]); b=7.5; pw=b/2
def load(n,df):
    d=dict(np.load(f'{R}/model_{n}.npz')); f=np.arange(20,2000+df/2,df); w=2*np.pi*f
    H=lambda fn,z:1/((2*np.pi*fn)[:,None]**2-w**2+2j*z[:,None]*(2*np.pi*fn)[:,None]*w)
    s=d['lab_stress']; P,C,_=s.shape
    T=-np.einsum('xm,am,mf->xaf',s.reshape(P*C,-1),d['gamma'][:3],H(d['lab_fn'],d['lab_zeta']))
    return dict(d=d,f=f,w=w,df=df,T=T,P=P,C=C,Hf=H(d['field_fn'],d['field_zeta']),name=n)
def dirlik(m):
    m0,m1,m2,m4=m; g=m2/np.sqrt(m0*m4); xm=m1/m0*np.sqrt(m2/m4); D1=2*(xm-g*g)/(1+g*g); Rr=(g-xm-D1**2)/(1-g-D1+D1**2); D2=(1-g-D1+D1**2)/(1-Rr); D3=1-D1-D2; Q=1.25*(g-D3-D2*Rr)/D1
    return np.sqrt(m4/m2)*np.sqrt(m0)**b*(D1*Q**b*gamma(1+b)+2**(b/2)*gamma(1+b/2)*(D2*abs(Rr)**b+D3))
def rate(M,S):              # S (f,3,3) = E[x x^H]
    L=np.linalg.cholesky(S+1e-12*np.trace(S,axis1=1,axis2=2).real[:,None,None]*np.eye(3)); g=sum(np.abs(np.einsum('xaf,fa->xf',M['T'],L[:,:,k]))**2 for k in range(3))
    f=M['f']; return dirlik([g@f**k*M['df'] for k in (0,1,2,4)]).reshape(M['P'],M['C'])
def smooth(rng,f):
    k=np.linspace(np.log(20),np.log(2000),6); return np.exp(np.interp(np.log(f),k,rng.normal(0,1.2,6)))
def field_event(M,rng,nf,ns):
    dr=M['d']['drive']; i=rng.choice(len(dr),nf,replace=False); u=rng.normal(size=(nf,3)); u/=np.linalg.norm(u,axis=1)[:,None]; r=np.einsum('ik,ikm->im',u,dr[i])
    S=0
    for s in range(ns):
        a=rng.normal(size=nf)[:,None]*np.exp(-1j*M['w']*rng.uniform(0,1e-3,nf)[:,None])*np.sqrt(smooth(rng,M['f']))
        X=-M['w']**2*np.einsum('am,mf->af',M['d']['base'][:3],np.einsum('im,if->mf',r,a)*M['Hf']); S=S+np.einsum('af,bf->fab',X,X.conj())
    return S+1e-3*np.trace(S,axis1=1,axis2=2).real[:,None,None]/3*np.eye(3)
def direct_event(M,rng,v):  # coherent base motion along one fixed direction, 1 percent independent
    v=np.array(v,float)/np.linalg.norm(v); return smooth(rng,M['f'])[:,None,None]*(np.outer(v,v)*.99+.01*np.eye(3)/3+0j)
def rules(Se,w):
    A=np.einsum('e,efab->fab',w/w.sum(),Se); s=np.sqrt(np.einsum('faa->fa',A).real); g=np.einsum('e,efa->fa',w,np.einsum('efaa->efa',Se).real**pw)**(1/pw); r=np.sqrt(g)/s
    return dict(per_axis=A*r[:,:,None]*r[:,None,:],sum=np.einsum('e,efab->fab',w**(2/b),Se),average=A*w.sum()**(2/b))
def go(M,label,make,scatter=3.,equal=True,hours=None,E=4):
    out={k:[] for k in ('per_axis','sum','average')}
    for k in range(NM):
        rng=np.random.default_rng([2026,k]); Te=(np.exp(rng.uniform(0,np.log(100),E)) if hours is None else np.array(hours,float))*3600
        Se=np.array([make(M,rng,e) for e in range(E)]); ms=np.einsum('efaa->e',Se).real*M['df']
        lev=10**(scatter*rng.normal(size=E)/10)/ms*((Te/Te.sum())**(-2/b) if equal else 1); Se=Se*lev[:,None,None,None]; T=Te.sum()/10
        life=sum(t*rate(M,S) for t,S in zip(Te,Se)).max(1)
        for n,S in rules(Se,Te/T).items(): out[n].append(20/b*np.log10(T*rate(M,S).max(1)/life))
    for n in out:
        e=np.array(out[n]); print(f"{M['name']:7s}{label:46s}{n:9s} median {np.median(np.median(e,1)):6.2f} width90 {np.median(np.percentile(e,95,1)-np.percentile(e,5,1)):5.2f} least {e.min():6.2f} most {e.max():5.2f} | missions with a point under -1 dB: {int((e.min(1)<-1).sum())}/{NM}",flush=True)
D4=[(1,1,0),(1,-1,0),(1,0,1),(1,0,-1),(0,1,1),(0,1,-1)]
def randdir(M,r,e): return direct_event(M,r,r.normal(size=3))
for n in sys.argv[3:]:
    M=load(n,1. if n=='barc' else .5)
    mixed=lambda M,r,e:field_event(M,r,6,3); coh=lambda M,r,e:field_event(M,r,1,1)
    go(M,'mixed, equal damage, 3 dB (as the study)',mixed); go(M,'coherent, equal damage, 3 dB (as the study)',coh)
    go(M,'coherent, equal damage, 0 dB',coh,0.); go(M,'coherent, equal damage, 10 dB',coh,10.)
    go(M,'coherent, equal mean square not damage',coh,3.,False); go(M,'coherent, two events',coh,E=2); go(M,'coherent, eight events',coh,E=8)
    go(M,'base motion along random fixed directions',randdir)
    for a in range(3):
        opp=lambda M,r,e,a=a:direct_event(M,r,D4[2*a+e%2])
        go(M,f'opposed pair {"XY XZ YZ".split()[a]}, equal hours, 0 dB',opp,0.,hours=(10,10),E=2)
        go(M,f'opposed pair {"XY XZ YZ".split()[a]}, 100 h and 1 h, 0 dB',opp,0.,hours=(100,1),E=2)
