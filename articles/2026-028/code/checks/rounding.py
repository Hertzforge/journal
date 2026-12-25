"""Section 4.1: where the largest departure at one line comes from. Written for the independent check of the study. SIMULATED.
Run: python rounding.py MARGIN_WORK

Copyright 2026 Kevin Cross. MIT license."""
import os, sys, json, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','margin_study'))
import margin_lib as q
from hertzforge.core.field_to_lab import estimate_drives
A=sys.argv[1]; best=(0,)
for s in range(20):
    for r in json.load(open(f'{A}/barc_{s:02d}.json'))['rows']:
        if r['kind']=='way' and r['way']=='uniform' and r['test']=='square':
            e=max(abs(r['stress_line'][k]-r['m']) for k in('min','max'))
            if e>best[0]: best=(e,s,r['method'],r['m'])
print('worst saved',best); s=best[1]
c=q.barc_case(A,s); f=c['f']; L=c['lab']; ct=c['controls']['square']; H=L.frf(f,ct); print(H.dtype)
Hf=c['field'].frf(f,ct); G=np.conj(Hf)@c['sf']@np.swapaxes(Hf,1,2)
sv=np.linalg.svd(H,compute_uv=False); cond=sv[:,0]/sv[:,-1]; print('condition median, max',np.median(cond),cond.max())
s0=L.responses(f,estimate_drives(H,G,'pseudo_inverse'))[1]
for a in (10**.3,10**.6,2.,4.,8.,1+1e-9):
    s1=L.responses(f,estimate_drives(H,a*G,'pseudo_inverse'))[1]; e=np.abs(q.db(s1,s0)-10*np.log10(a)); l=np.unravel_index(e.argmax(),e.shape)
    print(f'a={a:.10g} largest line error {e.max():.3g} dB at {f[l[0]]:g} Hz, condition there {cond[l[0]]:.3g}; rms error {np.abs(q.db(s1.sum(0),s0.sum(0))-10*np.log10(a)).max():.3g}')
# scale the drive matrix instead of the reference: same mathematics, one rounding
S0=estimate_drives(H,G,'pseudo_inverse'); s1=L.responses(f,10**.3*S0)[1]; print('drives scaled directly, largest line error',np.abs(q.db(s1,s0)-3).max())
# extended precision at the worst line
import importlib.util
if importlib.util.find_spec('mpmath'):
    import mpmath as mp; mp.mp.dps=50
    a=10**.3; e=np.abs(q.db(L.responses(f,estimate_drives(H,a*G,'pseudo_inverse'))[1],s0)-3); l,p=np.unravel_index(e.argmax(),e.shape)
    M=lambda x:mp.matrix([[mp.mpc(complex(v)) for v in r] for r in x]); Z=M(H[l])**-1; K=M(G[l])
    P=M((L.modal(f[l:l+1])[0][:,None]*L.drive)); B=M(L.form[p])
    def st(g):
        S=Z.apply(mp.conj)*g*Z.T; Q=P.apply(mp.conj)*S*P.T; return sum((Q[i,j]*B[i,j]) for i in range(Q.rows) for j in range(Q.cols) if L.elastic[i] and L.elastic[j])
    x0,x1=st(K),st(K*mp.mpf(a)); print('50 digits: error dB',mp.nstr(10*mp.log10(mp.re(x1)/mp.re(x0))-10*mp.log10(mp.mpf(a)),5),'true stress/double stress dB',mp.nstr(10*mp.log10(mp.re(x0)/mp.mpf(float(s0[l,p]))),6))
else: print('no mpmath')
