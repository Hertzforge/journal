"""The derivations of Section 4.1 and 4.2 from scratch, without q2_core."""
import numpy as np
rng=np.random.default_rng(3); D=lambda x:10*np.log10(x)
cn=lambda *s:(rng.standard_normal(s)+1j*rng.standard_normal(s))/np.sqrt(2)
# part 3: S_j = a_j S0
a=10**(3*rng.standard_normal(20001)/10); S0=(lambda x:x@x.conj().T)(cn(5,7)); s=np.percentile(a,95)
print('part 3 rebuild share, every direction',np.mean(a<=s))
# part 4 as constructed: a share p of flights incoherent, all levels equal: response x1-x2 per flight is 0 or 2
for g2 in (.9,.99,.999):
    r=g2**.5; p=1-r
    print('part 4: coherence',g2,'shortfall under the incoherent flight %.2f dB'%(-D(1-r)),'share of flights that can be incoherent if the rest are fully coherent %.4f'%p,
      'so flights covered at x1-x2 %.4f'%(1-p))
# least shortfall of 95th percentile when all levels are equal, over p: q95 = 2 for p > .05
for p in (.0501,.1,.3): print('  incoherent share',p,'average coherence %.3f'%((1-p)**2),'95th percentile short by %.2f dB'%(-D(p)))
print('  Markov bound, equal level ratios, 10 log10 20 = %.2f'%D(20))
# but rare loud coherent flights can break the 95th percentile without bound
for loud in (1e2,1e4,1e6):
    p=.04; m=p*loud+(1-p); r=p*loud/m           # 4 percent loud and coherent, 96 percent level 1 and incoherent
    print('  4 percent loud by %.0f dB and coherent, rest incoherent: level limit 1, average coherence %.6f, rebuild at x1-x2 short of 95th percentile by %.1f dB, flights covered %.2f'%(D(loud),r*r,D(2/(2*(1-r))),p*0+0.0))
# part 5
for n in (2,6,12):
    L=10**(rng.standard_normal(n)); 
    v=np.sqrt(L)*np.exp(2j*np.pi*rng.random((20000,n)))
    top=max(np.linalg.eigvalsh(np.outer(x,x.conj())/np.sqrt(np.outer(L,L)))[-1] for x in v[:200])
    w=rng.dirichlet(np.ones(n)); E=np.diag(L/w)           # unequal split: factors 1/w_i with sum w_i = 1
    q=np.real(np.einsum('ki,i,ki->k',v.conj(),1/np.diag(E),v))  # rank one vv^H <= E iff v^H E^-1 v <= 1
    print('part 5 n',n,'largest eigenvalue over unit-level coherent matrices %.3f'%top,'unequal split also dominates (max v E^-1 v = %.4f), factors'%q.max(),np.round(1/w,1),'mean factor',round((1/w).mean(),1))
# part 2: E >= S. Shared t is covered; a field row other than the lab row is not
n=4; S=(lambda x:x@x.conj().T)(cn(n,6)); B=cn(n,n); E=S+.05*B@B.conj().T
tl=cn(20000,n); q=lambda M,t:np.real(np.einsum('ki,ij,kj->k',t,M,t.conj()))
print('part 2 shared row, least margin dB',D(q(E,tl)/q(S,tl)).min())
for e in (.03,.1,.3,1):
    tf=tl+e*cn(20000,n); g=D(q(E,tl)/q(S,tf)); print('  field row differs from lab row by',e,': margin dB p5, median, worst',np.percentile(g,[5,50]).round(2),g.min().round(1),'share under',(g<0).mean().round(3))
# tolerance factor by simulation, against the package
from hertzforge.core.field_limit import tolerance_factor as tf
for N in (3,10,30):
    x=rng.standard_normal((400000,N)); k=np.median((1.6448536-x.mean(1))/x.std(1,ddof=1)); print('tolerance factor N',N,'simulated %.4f package %.4f'%(k,tf(N,.95,.5)))
# matrix Markov (Ahlswede and Winter): P(S not <= A) <= tr(E S A^-1); A = c*mean needs c = n/miss
print('matrix Markov, c for 5 percent miss, dB',{n:round(D(n/.05),1) for n in (2,6,12)})
