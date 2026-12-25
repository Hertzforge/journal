"""Section 6.4: rainflow counts at the points where Dirlik's formula reads lowest. Written for the independent check of the study. SIMULATED.
Run: DAMAGE_WORK=... python low_points_rainflow.py PIECES      (pieces of 40 s)

Copyright 2026 Kevin Cross. MIT license."""
import os,sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','damage_study')); import damage_lib as q; from damage_lib import np
from hertzforge.core.fatigue import rainflow_damage
FS,SEC,P=32768,40,int(sys.argv[1]); N=FS*SEC; fr=np.fft.rfftfreq(N,1/FS); on=(fr>=20)&(fr<=2000)
def rate(dens,f,b,rng):
    out=[]; a=np.sqrt(np.interp(fr[on],f,dens)/2/SEC)*N
    for _ in range(P):
        X=np.zeros(fr.size,complex); X[on]=a*(rng.standard_normal(on.sum())+1j*rng.standard_normal(on.sum()))/2**.5; out.append(rainflow_damage(np.fft.irfft(X,N),b)/SEC)
    return np.mean(out),np.std(out,ddof=1)/P**.5
for n,fam,s,b,k in (('frame1','coherent',3,9.,'exposure_weighted_sum'),('frame1','coherent',4,9.,'exposure_weighted_sum'),('frame1','coherent',3,7.5,'exposure_weighted_sum'),('frame0','coherent',3,7.5,'exposure_weighted_sum'),('barc','coherent',None,7.5,'per_axis_avg_coherence')):
    st=q.Structure(n,df=1. if n=='barc' else .5); best=None
    for sd in ([s] if s is not None else range(40)):
        m=q.mission_coherent(st,sd); Se,Te=m['S'],m['T'];T=Te.sum()/10; S=q.CANDIDATES[k](Se,Te/T,b); own=sum(q.damage(st,x,t,b=b) for x,t in zip(Se,Te)); d=q.damage(st,S,T,b=b); e=q.level_db(d.max(1)/own.max(1),b); p=e.argmin()
        if best is None or e[p]<best[0]: best=(e[p],sd,p,Se,Te,T,S,own[p],d[p])
    e,sd,p,Se,Te,T,S,o,dd=best; rng=np.random.default_rng(1); t=st.t.reshape(st.points,st.comps,3,-1)[p]; top=sorted(set([o.argmax(),dd.argmax()])); life=[];test=[]
    for c in top:
        v=[rate(q.quad(t[c:c+1],x)[0],st.f,b,rng) for x in Se]; L=sum(tt*a for tt,(a,_) in zip(Te,v)); le=np.sqrt(sum((tt*z)**2 for tt,(_,z) in zip(Te,v))); a,z=rate(q.quad(t[c:c+1],S)[0],st.f,b,rng); life.append((L,le)); test.append((T*a,T*z))
    L=max(life);Q=max(test); print(n,fam,'seed',sd,'b',b,k,'point',p,'comps',top,'Dirlik %.3f dB, rainflow %.3f dB, standard error %.3f'%(e,q.level_db(Q[0]/L[0],b),20/b/np.log(10)*np.hypot(L[1]/L[0],Q[1]/Q[0])),flush=True)
