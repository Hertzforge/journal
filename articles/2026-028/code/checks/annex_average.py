"""Section 6.3: the package's annex method (defaults, no margin) on 40 of the study's missions, 10 to 1.
Written for the independent check of the study. SIMULATED.  Run: DAMAGE_WORK=... python annex_average.py

Copyright 2026 Kevin Cross. MIT license."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','damage_study')); import damage_lib as q; from damage_lib import np
from hertzforge.core import reference_matrix as rm
res={}
for n,cnt in (("barc",10),*((f"frame{i}",2) for i in range(5))):
    st=q.Structure(n,df=1. if n=='barc' else .5)
    for fam in ('mixed','coherent'):
        for s in range(cnt):
            m=(q.mission if fam=='mixed' else q.mission_coherent)(st,s); Se,Te=m['S'],m['T'];T=Te.sum()/10
            sv=sum(q.damage(st,S,t) for S,t in zip(Se,Te)).max(1)
            r=rm.derive_annex([rm.RecordMatrix(st.f,np.conj(S),('X','Y','Z'),100.,float(t),'m/s^2',f'e{i}') for i,(S,t) in enumerate(zip(Se,Te))],exponent=7.5,service_seconds=float(Te.sum()),test_seconds=float(T),margin_db=0.)
            M=np.conj(np.asarray(r.matrix)); res.setdefault((n[:5].rstrip('01234'),fam,'annex average'),[]).append(q.level_db(q.damage(st,M,T).max(1)/sv))
for k,e in res.items():
    print(*k,'missions',len(e),'median %.2f width90 %.2f least %.2f most %.2f'%(np.median([np.median(x) for x in e]),np.median([np.percentile(x,95)-np.percentile(x,5) for x in e]),min(x.min() for x in e),max(x.max() for x in e)),'with a point under -1 dB',sum(x.min()<-1 for x in e))
