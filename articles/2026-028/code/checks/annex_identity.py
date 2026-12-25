"""Section 6.3: with the cap waived, the annex method equals the average by time times (T_life/T)^(2/b).
Written for the independent check of the study. SIMULATED.  Run: DAMAGE_WORK=... python annex_identity.py

Copyright 2026 Kevin Cross. MIT license."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','damage_study')); import damage_lib as q; from damage_lib import np
from hertzforge.core import reference_matrix as rm
cases=[('barc','mixed',0),('barc','coherent',1),('barc','coherent',4),('frame0','mixed',0),('frame1','coherent',3)]
for n,fam,s in cases:
    st=q.Structure(n,df=1.0 if n=='barc' else 0.5); m=(q.mission if fam=='mixed' else q.mission_coherent)(st,s); Se,Te=m['S'],m['T']; T=Te.sum()/10
    recs=[rm.RecordMatrix(st.f,np.conj(S),('X','Y','Z'),100.0,float(t),'m/s^2',f'e{i}') for i,(S,t) in enumerate(zip(Se,Te))]
    r=rm.derive_annex(recs,exponent=7.5,service_seconds=float(Te.sum()),test_seconds=float(T),margin_db=0.0,accept_above_cap='check',coherence_confidence=None)
    M=np.conj(np.asarray(r.matrix)); plain=q.average(Se,Te/T)*10**(2/7.5); print(n,fam,s,'average x 10^(2/b) against the package, largest relative difference',np.abs(M/plain-1).max())
