"""From the review: two more pairs of shaker points on the box model, off the field's source points."""
import time,pickle
from models import *; from hertzforge.core import fem; from hertzforge.core.transform import matrix_at; from hertzforge.demo import barc
t=time.time(); g=barc.solid_geometry('BARC'); s=fem.Model.from_geometry(g).eigensolution(maximum_frequency=5000.0); print('solved',time.time()-t)
ids=np.asarray(g.node_id); P=np.asarray(g.node_xyz)/barc.INCH; print(P.min(0),P.max(0))
comp=np.isin(ids,np.unique(np.concatenate([np.ravel(g.elem_conn[r]) for r in range(len(g.elem_conn)) if g.elem_group[r] in (2,3,4)])))
near=lambda p,pool:int(ids[pool][np.argmin(((P[pool]-np.array(p))**2).sum(1))]); xyz=lambda n:P[ids==n][0]
dof=lambda N:[f'{n}{a}+' for n in N for a in 'XYZ']; b=Barc()
feet=[(-2.5,3.,1.),(-1.5,3.,2.),(1.5,3.,1.),(2.4375,3.,2.)]
phi=matrix_at(s,dof([near(p,comp) for p in feet])).values.T; el=b.f_field>5
sg=np.sign((phi*b.phi_c).sum(1 if phi.shape[0]==len(b.f_field) else 0)); print(phi.shape,b.phi_c.shape,b.src.shape,np.abs(phi[el]*sg[el][:,None]-b.phi_c[el]).max()/np.abs(b.phi_c).max(),np.abs(np.asarray(s.frequency)[el]-b.f_field[el]).max())
lo,hi=P.min(0),P.max(0); out={'sg':sg}
print('drives',[xyz(near(p,~comp)) for p in barc.DRIVES.values()])
sets={'off_box':[(lo[0],1.5,.8),(hi[0],.7,2.2)],'on_component':[(-2.5,3.,2.),(2.4375,3.,1.)]}
for k,v in sets.items():
    N=[near(p,comp if k=='on_component' else ~comp) for p in v]; print(k,[xyz(n) for n in N]); out[k]=matrix_at(s,dof(N)).values.T*sg[:,None]
# rigid-body block of phi: align by projection
r=~el; print('rigid modes',r.sum()); X=phi[r]; B=b.phi_c[r]; Rm=B@np.linalg.pinv(X); print('rigid fit',np.abs(Rm@X-B).max()); 
for k,v in sets.items(): out[k][r]=Rm@(out[k][r]*sg[r][:,None])
pickle.dump(out,open(f'{LOCAL}/off.pkl','wb'))
