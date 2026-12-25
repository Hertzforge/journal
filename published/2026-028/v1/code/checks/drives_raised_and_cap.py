"""Sections 4.6 and 4.7: the arithmetic for drives raised without controlling again, the same imposed changes on
the models, and the annex method's cap against a calculation by hand. Written for the independent check of the study. SIMULATED.
Run: python drives_raised_and_cap.py MARGIN_WORK BENCHMARK_REPOSITORY

Copyright 2026 Kevin Cross. MIT license."""
import os, sys, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','margin_study'))
import margin_lib as q
from hertzforge.core.reference_matrix import RecordMatrix, derive_annex
A,CODE=sys.argv[1:3]; pc=lambda x:' / '.join('%.2f'%v for v in np.percentile(x,[5,50,95]))
for name,d,g in(('realistic',.01,1.5),('strong',.03,3.)):
    r=10**.15; ff=(1-d*r)/(1-d); zf=(1+(g-1)*r)/g; print(name,'ff',ff,'zf',zf,'arithmetic 3-10log zf-30log ff =',3-10*np.log10(zf)-30*np.log10(ff),'damping only',3-10*np.log10(zf))
for model,s in(('barc',0),('barc',3),('frame',1),('frame',5)):
    c=q.barc_case(A,s) if model=='barc' else q.frame_case(CODE,s); f=c['f']; F=c['field']; own,osf=q.own_of(c); ct=c['controls']['over']
    G=lambda S,x:np.conj(x)@S@np.swapaxes(x,1,2)
    st=lambda side,S:side.responses(f,S)[1].sum(0)
    L=q.lab_of(c,'over'); Go=G(c['sf'],F.frf(f,ct)); gown=G(osf,own.frf(f,ct))
    from hertzforge.core.field_to_lab import estimate_drives as ed
    for name,d,g in(('realistic',.01,1.5),('strong',.03,3.)):
        r=10**.15; ff=(1-d*r)/(1-d); zf=(1+(g-1)*r)/g; a=10**.3; o=[]
        for me in('pseudo_inverse','tikhonov'):
            S=ed(L.frf(f,ct),Go,me); s0=st(L,S)
            for u,v in((ff,zf),(1,zf),(ff,1)): o.append(me[:4]+' over both/damp/freq'[0:0]+pc(q.db(a*st(L.changed(u,v),S),s0)))
        S=osf; s0=st(own,S); o.append('own true drives '+pc(q.db(a*st(own.changed(ff,zf),S),s0)))
        print(model,s,name,'drives raised, over [both, damping only, frequency only] pinv then tik, own:',' ; '.join(o),flush=True)
    # annex by hand, cap on overall and lines
    rng=np.random.default_rng(77+s); H=F.frf(f,ct); K=[G(q.cong(c['sf'],10**(q.smooth(rng,f,c['sf'].shape[1],2.)/20)),H) for _ in range(5)]
    avg=sum(K)/5; D0=q.diag(avg); hi=np.array([q.diag(k) for k in K]); w=np.gradient(f)
    for ratio,m in((1.,3.),(1.,6.),(10.,0.),(10.,3.),(60.,6.)):
        P=derive_annex([RecordMatrix(f,k,tuple(f'c{i}' for i in range(len(ct))),400,1.) for k in K],exponent=7.,service_seconds=3600.,test_seconds=3600/ratio,margin_db=m,coherence_confidence=None).matrix
        ask=ratio**(2/7)*10**(m/10); fac=np.minimum(ask,10**.3*np.trapezoid(hi,f,axis=1).max(0)/np.trapezoid(D0,f,axis=0)); lev=np.minimum(fac*D0,10**.3*hi.max(0))
        dd=np.sqrt(lev/D0); mine=avg*dd[:,:,None]*dd[:,None,:]; got=10*np.log10(lev/D0)
        print(model,s,'cap',ratio,m,'package v by hand rel diff %.2g'%(np.abs(P-mine).max()/np.abs(P).max()),'level diff dB %.2g'%np.abs(q.db(q.diag(P),lev)).max(),'channel gain',pc(got),'share of line-channels under ask %.3f'%(got<10*np.log10(ask)-1e-6).mean(),flush=True)
