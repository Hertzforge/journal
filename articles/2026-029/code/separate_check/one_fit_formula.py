"""How many of check_core.py's comparisons use the (I-H) identity, and how often over the study's layouts; per gauge."""
import numpy as np, core, models
from hertzforge.core import field_to_lab as ftl
def use_id(st,dofs,b,fit=1.5):
    md=st.model; _k,lo,hi=core.bands_of(st)[b]; u=ftl.ModeRule(factor=fit).pick(md.f,lo,hi); s=md.c.reshape(-1,len(md.f))[dofs][:,u]
    g,c=core._fit(s); off=np.eye(len(dofs))-s@g; gr=[np.flatnonzero(dofs//3==p) for p in np.unique(dofs//3)]
    return np.isfinite(c) and min(np.linalg.eigvalsh(off[np.ix_(a,a)])[0] for a in gr)>1e-6
for n in ('barc','frame0','frame1','frame2'):
    st=models.structure(n); nb=[b for b,x in enumerate(core.bands_of(st)) if x[0]=='narrow']
    if n in('barc','frame0'):
        for k in (4,12):
            d=core.triax(np.random.default_rng(k).choice(len(st.model.c),k,replace=False)); print('check_core',n,k,'identity used in bands',[b for b in nb if use_id(st,d,b)],'of 9')
    for k in (4,8,12,16,24,30):
        d=core.by_ei(st,st.model,k); print(n,k,'EI: identity in',sum(use_id(st,d,b) for b in range(16)),'of 16 bands')
# identity against explicit refit, per gauge, random matrices and a real one
st=models.structure('barc'); md=st.model; d=core.by_ei(st,md,12); w=0
for b in range(16):
    F=core.Fitted(st,md,core.Prior(st,md),d,'f1.5'); use,g,_,c,left=F.bands[b]; s=md.c.reshape(-1,len(md.f))[d][:,use]
    for p in np.unique(d//3):
        a=np.flatnonzero(d//3==p); r=np.setdiff1d(range(len(d)),a); w=max(w,abs(left[np.ix_(a,r)]-s[a]@np.linalg.pinv(s[r])).max())
print('identity against explicit refit, largest difference of any prediction coefficient, box EI 12 points',w)
