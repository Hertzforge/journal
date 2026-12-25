"""The error of one coherence estimate, by direct simulation: average n_d outer products of complex normals, no Wishart shortcut."""
import numpy as np
rng=np.random.default_rng(9100); N=100000
for g in (.05,.1,.3,.6,.9):
    for nd in (20,75):
        z=[];p=[];r=np.sqrt(g)
        for _ in range(N//10000):
            a,b,_x=[(rng.standard_normal((10000,nd))+1j*rng.standard_normal((10000,nd)))/2**.5 for _ in range(3)]
            y=r*a+np.sqrt(1-g)*b; C=(y*a.conj()).sum(1)/np.sqrt((abs(a)**2).sum(1)*(abs(y)**2).sum(1)); z.append(np.arctanh(abs(C)));p.append(np.angle(C))
        z=np.concatenate(z);p=np.concatenate(p);z0=np.arctanh(r)
        print(f'g {g} nd {nd}: var z*2nd {z.var()*2*nd:.3f}  *2(nd-1) {z.var()*2*(nd-1):.3f}; bias {z.mean()-z0:.5f} theory {1/np.tanh(2*z0)/2/nd:.5f}; var phase/theory {p.var()*2*nd*np.sinh(z0)**2:.3f}; corr(z,phase) {np.corrcoef(z,p)[0,1]:+.4f}',flush=True)
