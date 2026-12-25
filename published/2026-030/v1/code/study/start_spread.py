"""Is the C2 / C0q ratio a property of the specification or of the solver's start? Same events and seeds as E2, the study's solver, wavelet starts spread over 10, 30 (the study's value) and 60 ms. The left panel of Figure 6."""
import sys
import cand; from cand import *
name=sys.argv[1]; m=model(name); R={}
for W in (.010,.030,.060):
    cand.WINDOW=W
    for kind in ('C0','C0q','C2'):
        per=[]; made_n=0
        for e in range(4):
            x,_=m.event(np.random.default_rng([21,e])); ref=m.lab(x)['stress']; v=[]
            for k in range(3):
                y=make(kind,m,x,rng=np.random.default_rng([22,e,k]))
                if y is not None: v.append(np.mean(db(m.lab(y.x)['stress']/ref)**2)); made_n+=1
            per.append(np.mean(v) if v else np.nan)
        R[W,kind]=np.array(per); print(name,W,kind,'sets',made_n,'rms',np.sqrt(np.nanmean(per)).round(2),np.sqrt(per).round(2),flush=True)
    for b in ('C0','C0q'): print(name,W,'C2 over',b,np.sqrt(np.nanmean(R[W,'C2'])/np.nanmean(R[W,b])).round(2),flush=True)
