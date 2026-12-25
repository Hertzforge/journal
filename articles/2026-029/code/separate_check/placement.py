"""The separate check: choose_points refusals and uniaxial layouts."""
import numpy as np, core, models
from hertzforge.core import field_to_lab as ftl
R=ftl.ModeRule(factor=1.0)
def tryit(*a,**k):
    try: g=ftl.choose_points(*a,**k); return 'accepted, planned %d of %d, condition %.3g'%(len(g.planned),len(g.modes),g.band_condition[0])
    except ValueError as e: return 'REFUSED '+str(e)
# smallest: 10 places in 3 directions, 4 modes, the 4th a copy of the 3rd at every place
rng=np.random.default_rng(0); p=rng.standard_normal((10,3,4)); p[:,:,3]=p[:,:,2]
f=[10.,20.,30.,40.]
for n in (1,2,3,5,10): print('synthetic copy',n,tryit(p,n,f,[(5,50)],R))
print('expand._fit on all candidates', [str(x)[:90] for x in ftl._fit(p.reshape(-1,4),None)[1:]])
q=p.copy(); q[:,:,3]+=1e-9*rng.standard_normal((10,3))
print('near copy 1e-9: choose', tryit(q,10,f,[(5,50)],R),'| _fit condition %.3g refused %s'%ftl._fit(q.reshape(-1,4),None)[1::2])
rig=np.zeros((10,3,6)); xyz=rng.standard_normal((10,3))
rig[:,range(3),range(3)]=1
for i,a in enumerate(np.eye(3)): rig[:,:,3+i]=np.cross(a,xyz)
for n in (2,3): print('rigid body only, points',n,tryit(rig,n,[0.]*6,[(5,50)],R))
for name in ('frame0','frame1','frame2'):
    st=models.structure(name); md=st.model; use=R.pick(md.f,*st.span)
    allp=np.concatenate([md.c,md.t]); s=lambda a:np.linalg.svd(a.reshape(-1,a.shape[2]),compute_uv=False)
    sc,sa=s(md.c[:,:,use]),s(allp[:,:,use]); sh=s(np.concatenate([allp[:,:,use],md.force[:,:,use]]))
    print(name,'modes',len(use),'cond candidates %.2e all article nodes (%d) %.2e article+host nodes %.2e'%(sc[0]/sc[-1],len(allp),sa[0]/sa[-1],sh[0]/sh[-1]),'over 1%%: %d %d %d'%tuple((x>.01*x[0]).sum() for x in (sc,sa,sh)))
    for n in (3,6,9,12,14,16,44):
        k=use[:min(len(use),3*n)]; x=s(md.c[:,:,k]); print('  points',n,'lowest',len(k),'modes at ALL candidates: cond %.2e'%(x[0]/x[-1]),'|',tryit(md.c,n,md.f,[st.span],R))
    # adding places on the host
    both=np.concatenate([md.c,md.force]); 
    for n in (16,30,60): print('  with host places offered, points',n,tryit(both,n,md.f,[st.span],R) if n<=len(both) else '')
for name in ('barc','frame0','frame1','frame2'):
    st=models.structure(name); md=st.model
    e=(md.c**2).sum((0,2)); print(name,'share of candidate shape energy by axis',np.round(e/e.sum(),2))
    fl=core.Flight(st,md,np.random.default_rng(1)); 
    lv=np.array([core._quad(md.c[:,a],sum(fl.cov[:9])).mean() for a in range(3)]); print('  response by axis',np.round(lv/lv.sum(),2),'x cap 10log10 max/min %.1f dB'%(10*np.log10(lv.max()/lv.min())))
    per=np.array([core._quad(md.c.reshape(-1,len(md.f)),sum(fl.cov[:9]))]).reshape(-1,3); print('  within-point strongest-axis share, median',np.round(np.median(per.max(1)/per.sum(1)),2))
    for k in (12,24,48,72):
        d=core.by_ei(st,md,k,uniaxial=True); t=core.by_ei(st,md,k//3)
        print('  uni',k,'places',len(set(d//3)),'axes',np.bincount(d%3,minlength=3),'tri places',len(set(t//3)))
