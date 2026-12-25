"""The study's ModelB class. Does each mode's peak equal the SRS of one combination of the controls (Section 3 of the article) where 6 drives prescribe 6 other points? Is the inverse causal? Is the read window long enough?"""
import sys
from cand import *
import q5lib
for name in sys.argv[1:]:
    m=model(name); g=m.g; raw=json.load(open(f'{OBS}/frame-12x6-realistic_s{int(name[1:]):02d}/structure.json')); fm=np.array([a['f_hz'] for a in raw['modes']])
    band=(g.lines>=g.f[0])&(g.lines<=g.f[-1])
    P=np.einsum('md,fdc->mfc',m.D,m.G)          # participation of control c in the force on mode m, by frequency
    sel=np.flatnonzero((fm>g.f[0])&(fm<g.f[-1])); out=[]; E=[]
    evs=[m.event(np.random.default_rng([41,e]))[0] for e in range(3)]
    for k in sel:
        near=band&(np.abs(g.lines/fm[k]-1)<.03); 
        const=P[k][near].mean(0); out.append(np.linalg.norm(P[k][near]-const)/np.linalg.norm(P[k][near]))
    print(name,'modes in band',len(sel),'| share of modal participation varying with frequency within 3% of the mode: median',round(np.median(out),2),'min',round(min(out),2))
    for x in evs:
        X=np.fft.rfft(pad(np.concatenate([np.zeros((6,1024)),x],1),g.n)); V=np.einsum('fdc,cf->df',m.G,X); q=np.fft.irfft((m.D@V)*m.h,g.n)
        for k in sel:
            near=band&(np.abs(g.lines/fm[k]-1)<.03); c=np.real(P[k][near].mean(0)); c0=np.imag(P[k][near].mean(0)); c=c if np.linalg.norm(c)>np.linalg.norm(c0) else c0
            E.append(db(np.abs(q[k]).max()*(2*np.pi*fm[k])**2/srs.maximax(c@x,[fm[k]],g.fs,damping=float(m.zeta[k]))[0]))
    print(name,'the identity read on the modes of the structure: peak over SRS of best constant combination, dB 5/50/95',np.percentile(E,[5,50,95]).round(1),'rms',round(np.sqrt(np.mean(np.square(E))),1))
    h=np.fft.irfft(np.moveaxis(m.G,0,-1),g.n); n=g.n; pre=(h[...,n//2:]**2).sum()/(h**2).sum(); far=(h[...,n//2:n-1024]**2).sum()/(h**2).sum(); print(name,'inverse: share of impulse-response energy before time zero',round(pre,3),'earlier than the 1024-sample lead',round(far,3))
    look=q5lib.LOOK; ref=[]
    for x in evs:
        a=m.lab(x); q5lib.LOOK=g.n; b=m.lab(x); q5lib.LOOK=look; ref.append(db(b['stress']/a['stress']))
    print(name,'peak read over the whole record against the 12288-sample window: dB max',np.max(ref).round(3))
