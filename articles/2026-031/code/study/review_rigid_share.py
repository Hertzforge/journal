"""From the review: the median share of the interface motion that is rigid."""
from study import *
for M in (Barc,FrameSet):
    m=M(); f=grid(m); T=np.linalg.pinv(m.A); a=[]; tn=[]
    for c in range(3):
        y,_=m.field(0,0,f,source(c),src=0,unit=False); r=y-y@T.T@m.A.T; s=1-(np.abs(r)**2).sum(1)/(np.abs(y)**2).sum(1); a.append(s)
        cen=np.exp(np.random.default_rng([55,c]).uniform(np.log(m.fmin*1.05),np.log(m.fmax/1.05),30)); tn+=[s[np.abs(np.log(f/x))<.02].mean() for x in cen]
    print(m.name,'median rigid share: all lines, 3 cases %.3f; per case %s; at the 90 tones %.3f'%(np.median(a),np.round(np.median(a,axis=1),2),np.median(tn)))
