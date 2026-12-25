"""Halved coherence over 24 random square control sets, and four scales on a fleet with a source that is on or off."""
import numpy as np
from own_fleet import *
from scipy import special
rng=np.random.default_rng(9300); lines=np.arange(100,1901,20.)
def frf(name,rows,drv):
    f,z,phi,psi=model(name); w=2*np.pi*f; W=2*np.pi*lines[:,None]
    return np.einsum('om,lm,dm->lod',phi[rows],-W**2/(w**2-W**2+2j*z*w*W),psi[drv],optimize=True)
P=lambda T,A:np.einsum('lga,lab,lgb->lg',T,A,T.conj()).real
R=fleet_roots('barc',1000,lines,rng).astype(complex); A=np.einsum('nlak,nlbk->lab',R,R.conj(),optimize=True)/1000; del R
r=np.random.default_rng(1); med=[];up=[];cs=[]; pk=np.linspace(0,11,6).round().astype(int)
for t in range(24):
    c=list(r.choice(66,6,False)); g=[x for x in range(66) if x not in c]; H=frf('barc',c,pk); T=frf('barc',g,pk)@np.linalg.inv(H); a=A[:,c][:,:,c]; d=a*np.eye(6)
    ch=10*np.log10(P(T,d+(a-d)*.5**.5)/P(T,a)); med.append(np.nanmedian(ch)); up.append(np.nanmean(ch>0)); cs.append(np.median(np.linalg.cond(H)))
print('BARC 24 random square sets: median change',np.median(med),min(med),max(med),'up',np.median(up),'cond',np.median(cs),'rank corr cond/change',np.corrcoef(np.argsort(np.argsort(cs)),np.argsort(np.argsort(med)))[0,1])
iu=np.triu_indices(6,1)
for name in('barc','frame6','frame12'):
    R=fleet_roots(name,3000,np.arange(100,1901,40.),rng,outs=range(6),recipe='on/off source'); G=np.einsum('nlak,nlbk->nlab',R,R.conj()); d=np.sqrt(np.einsum('nlaa->nla',G).real)
    g=(abs((G/d[...,None]/d[...,None,:])[...,iu[0],iu[1]])**2).reshape(3000,-1)
    for nm,y in(('square',g),('root',g**.5),('atanh',np.arctanh(np.minimum(g**.5,1-1e-9))),('logit',special.logit(np.clip(g,1e-12,1-1e-9)))):
        q=(abs(y-y.mean(0))<=1.6449*y.std(0)).mean(0); print(name,'on/off',nm,f'outside 88-92 {100*np.mean((q<.88)|(q>.92)):.0f}% outside 85-95 {100*np.mean((q<.85)|(q>.95)):.0f}%',flush=True)
