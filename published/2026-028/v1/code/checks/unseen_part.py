"""Section 4.2: add to twice the reference a part that the drive estimate cannot see, at every line, and compare
the change in stress with the change in the control levels. Written for the independent check of the study. SIMULATED.
Run: python unseen_part.py MARGIN_WORK BENCHMARK_REPOSITORY

Copyright 2026 Kevin Cross. MIT license."""
import os,sys,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','margin_study'))
import margin_lib as q
from hertzforge.core.field_to_lab import estimate_drives as ed
A,CODE=sys.argv[1:3]
for m,s in(('barc',0),('barc',3),('frame',1),('frame',5)):
    c=q.barc_case(A,s) if m=='barc' else q.frame_case(CODE,s); f=c['f']; L=q.lab_of(c,'over'); ct=c['controls']['over']; F=c['field'].frf(f,ct); H=L.frf(f,ct)
    G=np.conj(F)@c['sf']@np.swapaxes(F,1,2); U=np.linalg.svd(H)[0][:,:,12:]   # left null space of H: Z U = 0 for both inverses
    P=np.conj(U)@np.swapaxes(U,1,2); lev=q.diag(G); k=lev.sum(1)/12*1.0; G1=2*G+k[:,None,None]*P
    e=10*np.log10(q.diag(G1).sum(0)/lev.sum(0)); w=np.linalg.eigvalsh(G1); 
    for me in('pseudo_inverse','tikhonov'):
        x=q.db(L.responses(f,ed(H,G1,me))[1].sum(0),L.responses(f,ed(H,G,me))[1].sum(0))-10*np.log10(2); print(m,s,me,'rms stress change less 3.0103 dB, max %.1e'%abs(x).max(),'channel rms levels changed by %.2f to %.2f dB'%(e.min(),e.max()),'realizable',bool((w[:,0]>-1e-9*w[:,-1]).all()),flush=True)
