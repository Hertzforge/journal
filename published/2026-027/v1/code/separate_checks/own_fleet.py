"""The first study's fleet written again without q1lib. Reads the model files only."""
import numpy as np
import os
from pathlib import Path
D=os.environ.get('Q1_LOCAL',str(Path(__file__).resolve().parents[1]/'first_study'/'models'))+'/'
def model(n):
    d=np.load(D+f'model_{n}.npz'); return d['f'],d['zeta'],np.vstack([d['out'],d['gauge']]),d['drv']
def fleet_roots(name,N,lines,rng,outs=None,recipe='base',nominal=False):
    f0,z0,phi,psi=model(name); phi=phi if outs is None else phi[outs]
    w0=2*np.pi*f0; M=len(w0); nd=psi.shape[0]; W=2*np.pi*lines
    tau0=np.random.default_rng(77).uniform(0,1e-3,nd)   # same fixed delays as the study
    R=np.empty((N,len(lines),phi.shape[0],nd+(2 if recipe=='two sources' else 1)),np.complex64)
    for i in range(N):
        a=rng.standard_normal((M,M)); e=np.triu(a,1)*.04/np.sqrt(2); e=e+e.T+np.diag(np.diag(a))*.04
        z=z0*np.exp(.25*rng.standard_normal(M))
        if nominal: e=e*0; z=z0
        l2,V=np.linalg.eigh(np.diag(w0**2)+e*np.outer(w0,w0)); w=np.sqrt(np.clip(l2,0,None))
        den=w**2-W[:,None]**2+2j*z*w*W[:,None]
        H=np.einsum('om,lm,dm->lod',phi@V,-W[:,None]**2/den,psi@V,optimize=True)
        g=10**((2*rng.standard_normal()+1.5*rng.standard_normal(nd))/20)
        k=rng.beta(2,3)
        if recipe=='on/off source': k=rng.choice([.03,.75])
        tau=tau0+5e-5*rng.standard_normal(nd)
        s=np.exp(-1j*W[:,None]*tau)*g
        own=H*g*np.sqrt(1-k)
        if recipe=='two sources':
            b=rng.beta(1,1); tau2=np.random.default_rng(78).uniform(0,1e-3,nd)
            c=[np.sqrt(k*b)*np.einsum('lod,ld->lo',H,s),np.sqrt(k*(1-b))*np.einsum('lod,ld->lo',H,np.exp(-1j*W[:,None]*tau2)*g)]
        else: c=[np.sqrt(k)*np.einsum('lod,ld->lo',H,s)]
        R[i]=np.concatenate([own]+[x[...,None] for x in c],-1)
    return R
