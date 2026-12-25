"""The ratio of C2dq to C0dq at other wavelet start spreads; events and seeds of E2b. The right panel of Figure 6."""
import sys
import cand; from e2b_extended import *
name=sys.argv[1]; m=model(name); g=m.g; w=Wide(g,*VARIANTS['dq'])
for W in (.010,.030,.060):
    cand.WINDOW=W; R={}
    for kind in ('C0','C2'):
        for e in range(4):
            x,_=m.event(np.random.default_rng([41,e])); ref=m.lab(x)['stress']
            for k in range(3):
                y=set_to(w,kind,x,np.random.default_rng([42,e,k]))
                if y is not None: R[kind,e,k]=np.mean(db(m.lab(y.x)['stress']/ref)**2)
    both=[(e,k) for e in range(4) for k in range(3) if ('C0',e,k) in R and ('C2',e,k) in R]
    a,b=(np.mean([np.mean([R[c,e,k] for e2,k in both if e2==e]) for e in {e for e,_ in both}]) for c in ('C0','C2'))
    print(name,W,'made C0dq',sum(k[0]=='C0' for k in R),'C2dq',sum(k[0]=='C2' for k in R),'of 12; matched',len(both),'rms C0dq',round(a**.5,2),'C2dq',round(b**.5,2),'ratio',round((b/a)**.5,2),flush=True)
