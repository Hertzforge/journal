import numpy as np
from hertzforge.core import field_to_lab as ftl
R=ftl.ModeRule(factor=1.0); rng=np.random.default_rng(0)
p=rng.standard_normal((10,3,4)); p[:,:,3]=p[:,:,2]
for n in (1,3,10):
    try: ftl.choose_points(p,n,[10.,20,30,40],[(5,50)],R); print(n,'accepted')
    except ValueError as e: print(n,repr(str(e)))
q=p.copy(); q[:,:,3]+=1e-6*rng.standard_normal((10,3)); f=np.arange(5.,51.); a=q.reshape(-1,4)
z=rng.standard_normal((len(f),4,50))+1j*rng.standard_normal((len(f),4,50)); y=np.einsum('cm,lma->lca',a,z); g=1+.03*rng.standard_normal(30)
true=(abs(y)**2).mean(2); y=y*g[None,:,None]; G=np.einsum('lia,lja->lij',y.conj(),y)/50
t=rng.standard_normal((6,4)); T=(abs(np.einsum('cm,lma->lca',t,z))**2).mean(2)
o=ftl.expand(f,G,a,t,[10.,20,30,40],[(5,50)],R,allowed_db=3.,points=np.repeat(range(10),3))
print('expand: refused',o.bands[0].refused,'condition %.2g'%o.bands[0].condition,'status',o.check.status,'worst left-out dB',round(np.nanmax(o.check.band_db),2)); print('notes',o.notes)
print('error at targets dB',np.round(10*np.log10(np.real(np.einsum('lii->li',o.density)).sum(0)/T.sum(0)),1))
