"""Sections 4.2 to 4.4 on random matrices, with code of its own except the package's levels-only drive method.
Written for the independent check of the study. SIMULATED.  Run: python derivation_checks.py

Copyright 2026 Kevin Cross. MIT license."""
import numpy as np
rng=np.random.default_rng(11); T=lambda a:np.swapaxes(a,-1,-2)
cx=lambda *s:rng.normal(size=s)+1j*rng.normal(size=s)
def psd(n,r): x=cx(n,r); return x@x.conj().T
def ratio_range(S0,S1):
    L=np.linalg.cholesky(S0); X=np.linalg.solve(L,np.linalg.solve(L,S1).conj().T); return 10*np.log10(np.linalg.eigvalsh((X+X.conj().T)/2)[[0,-1]])
H=cx(24,12); G=psd(24,24)
def tik(H,w): return np.linalg.solve(H.conj().T@H+w*np.linalg.norm(H,2)**2*np.eye(H.shape[1]),H.conj().T)
for name,Z in (('pinv',np.linalg.pinv(H)),('tikhonov',tik(H,1e-3))):
    S=lambda g:Z@g@Z.conj().T
    # Section 4.2: null space of Z: change invisible to every response
    N=np.linalg.svd(Z)[2][12:].conj().T; assert np.abs(Z@N).max()<1e-12
    D=N@psd(12,12)@N.conj().T; D*=2*np.trace(G).real/np.trace(D).real
    G1=2*G+D; r=ratio_range(S(G),S(G1)); lv=10*np.log10(np.diag(G1).real/np.diag(G).real)
    print(name,'unseen part: response ratio range dB',r,'control levels changed by',lv.min(),lv.max(),'smallest eig',np.linalg.eigvalsh(G1)[0])
    # Section 4.3
    G2=G+np.diag(np.diag(G).real)*(10**.3-1); print(name,'levels raised by 3 dB, cross terms left, range',ratio_range(S(G),S(G2)))
    G3=G+np.diag(np.diag(G).real*(10**(rng.uniform(0,6,24)/10)-1)); print(name,'levels raised unequally, cross terms left, range',ratio_range(S(G),S(G3)))
# square: only one
Z=np.linalg.inv(cx(12,12)); print('square null dim',12-np.linalg.matrix_rank(Z))
# Section 4.4: two controls by hand formula
for g2,m in ((.5,3),(.9,3),(.9,6)):
    d=10**(m/20); S0=np.array([[1,g2**.5],[g2**.5,1]],complex); E=np.diag([d,1]); t=(d*d+1-2*d*g2)/(1-g2); q=(t*t/4-d*d)**.5
    # direct search over complex rank-one responses
    v=cx(200000,2); num=np.einsum('ki,ij,kj->k',v.conj(),E@S0@E,v).real; den=np.einsum('ki,ij,kj->k',v.conj(),S0,v).real; x=10*np.log10(num/den)
    print('two controls, coherence and margin',g2,m,'formula',10*np.log10(t/2-q),10*np.log10(t/2+q),'search',x.min(),x.max())
# iterative levels-only method: unequal level raise, can a response fall?
from hertzforge.core.field_to_lab import estimate_drives
low=[]
for k in range(200):
    H=cx(1,24,12)*np.geomspace(1,.02,12); G=psd(24,24)[None]; lift=10**(rng.uniform(0,6,24)/10); G1=G.copy(); i=np.arange(24); G1[:,i,i]*=lift
    a=estimate_drives(H,G,'iterative_tikhonov')[0]; b=estimate_drives(H,G1,'iterative_tikhonov')[0]
    a=(a+a.conj().T)/2; b=(b+b.conj().T)/2
    w,V=np.linalg.eigh(b-a); v=V[:,0]; low.append(10*np.log10((v.conj()@b@v).real/(v.conj()@a@v).real))
print('iterative, unequal raises 0 to 6 dB: lowest response change dB',min(low),'cases with a fall',sum(x<-1e-6 for x in low),'of 200')
G1=G.copy(); G1[:,i,i]*=10**.3
print('iterative, equal 3 dB raise, cross left: S1/S0 dev',np.abs(estimate_drives(H,G1,'iterative_tikhonov')/estimate_drives(H,G,'iterative_tikhonov')-10**.3).max())
