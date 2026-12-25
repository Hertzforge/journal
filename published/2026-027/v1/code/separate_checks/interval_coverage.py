"""Own coverage check: own fleet, direct averaging of n_d snapshots, own tolerance factor, plain counting."""
import numpy as np, sys
from scipy import stats, optimize, integrate, special
from own_fleet import *
def k9050(n):   # P(content>=.9)=.5, by quadrature over the mean and brentq for the half width
    def conf(k):
        def f(z):
            m=z/np.sqrt(n); h=optimize.brentq(lambda h:stats.norm.cdf(m+h)-stats.norm.cdf(m-h)-.9,0,60)
            return stats.norm.pdf(z)*stats.chi2.sf((n-1)*(h/k)**2,n-1)
        return 2*integrate.quad(f,0,7)[0]
    return optimize.brentq(lambda k:conf(k)-.5,1,20)
K={n:k9050(n) for n in (2,3,5,10,30)}
r=np.random.default_rng(1)
for n,k in K.items():
    x=r.standard_normal((200000,n)) if n<=10 else None
    if x is None: m=r.standard_normal(200000)/n**.5; s=np.sqrt(r.chisquare(n-1,200000)/(n-1))
    else: m,s=x.mean(1),x.std(1,ddof=1)
    c=stats.norm.cdf(m+k*s)-stats.norm.cdf(m-k*s); print(f'normal theory n={n} k={k:.4f} mean content {c.mean():.4f} share>=.9 {np.mean(c>=.9):.4f}',flush=True)
iu=np.triu_indices(6,1); lines=np.arange(100,1901,40.); N=2000
lg=lambda c:special.logit(np.clip(abs(c)**2,1e-12,1-1e-12)); at=lambda c:np.arctanh(np.minimum(abs(c),1-1e-9))
def coh(G):
    d=np.sqrt(np.einsum('...ii->...i',G).real); return (G/d[...,None]/d[...,None,:])[...,iu[0],iu[1]]
for name,rec in (('barc','base'),('frame6','base'),('barc','on/off source'),('barc','two sources'),('frame6','on/off source')):
    rng=np.random.default_rng(9200); R=fleet_roots(name,2*N,lines,rng,outs=range(6),recipe=rec)
    G=np.einsum('nlak,nlbk->nlab',R,R.conj(),optimize=True); C=coh(G).reshape(2*N,-1); held=abs(C[N:])**2; med=np.median(held,0)
    txt=[]
    for nm,fn in (('atanh',at),('logit',lg)):
        y=fn(C); q=(abs(y-y.mean(0))<=1.6449*y.std(0)).mean(0); txt.append(f'{nm} {100*np.mean((q<.88)|(q>.92)):.0f}% (mean {q.mean():.3f})')
    print(f'\n{name}, {rec}: {C.shape[1]} cells; cells outside 88-92:',', '.join(txt),flush=True)
    A=abs(coh(G[:N].mean(0)).ravel())**2; ok=A>=.5
    print(f'  fleet-average +/-0.1 holds {100*(abs(held-A)<=.1).mean():.1f}% of flights over all cells; {100*(abs(held-A)<=.1).mean(0)[ok].mean():.1f}% where the averaged coherence is 0.5 or more ({ok.sum()} cells); {100*(abs(held-A)<=.1).mean(0)[~ok].mean():.1f}% elsewhere; median flight-average coherence gap {np.median(med-A):.3f}')
    a=np.angle(coh(G[:N].mean(0)).ravel()); dv=abs((np.angle(C[N:])-a+np.pi)%(2*np.pi)-np.pi)<=np.radians(10)
    print(f'  fleet-average phase +/-10 deg holds {100*dv.mean():.1f}% over all cells; {100*dv.mean(0)[ok].mean():.1f}% where the averaged coherence is 0.5 or more',flush=True)
    for n in (2,10):
        res={'logit':[],'atanh':[]}
        for t in range(60):
            est=[]
            for u in rng.choice(N,n,replace=False):
                X=R[u]@((rng.standard_normal((len(lines),R.shape[-1],75))+1j*rng.standard_normal((len(lines),R.shape[-1],75)))/2**.5)
                est.append(coh(X@X.conj().swapaxes(-1,-2)).ravel())
            est=np.array(est)
            for nm,fn in (('logit',lg),('atanh',at)):
                y=fn(est); m,s=y.mean(0),y.std(0,ddof=1); yy=fn(C[N:]); res[nm].append(((yy>=m-K[n]*s)&(yy<=m+K[n]*s)).mean(0))
        for nm,v in res.items():
            v=np.array(v); mm=v.mean(1); print(f'  n={n} {nm}: mean content {mm.mean():.3f} (missions 10-90%: {np.quantile(mm,.1):.3f}-{np.quantile(mm,.9):.3f}), se {mm.std(ddof=1)/60**.5:.4f}, cells reaching .90 {100*np.mean(v>=.9):.0f}%, effective independent cells per mission ~{v.var(1).mean()/mm.var(ddof=1):.0f} of {v.shape[1]}',flush=True)
    del R,G
