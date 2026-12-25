"""Section 4.3: the change in stress when the levels are raised and the cross terms left, against the
regularization weight. Layouts and forces come from the study's case builder at its seeds; the inverse, the way of
adding the margin and the stress sums are written afresh here. Written for the independent check of the study. SIMULATED.
Run: python weight_sweep.py MARGIN_WORK BENCHMARK_REPOSITORY OUT.json

Copyright 2026 Kevin Cross. MIT license."""
import os, sys, json, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','margin_study'))
import margin_lib as q
A,CODE=sys.argv[1:3]
def modal_sum(side,f,S):
    P=(1/((2*np.pi*side.fn)**2-(2*np.pi*f[:,None])**2+2j*side.zeta*(2*np.pi*side.fn)*(2*np.pi*f[:,None])))[:,:,None]*side.drive
    return np.real(sum(np.conj(P[l])@S[l]@P[l].T for l in range(len(f))))
def stress(side,f,S):
    M=modal_sum(side,f,S)
    if side.rows is not None: return np.einsum('pm,mn,pn->p',side.rows,M,side.rows)
    e=side.fn>1; return np.einsum('pmn,mn->p',side.form[:,e][:,:,e],M[np.ix_(e,e)])
def inv(h,w):
    if w is None: return np.linalg.pinv(h)
    u,s,vh=np.linalg.svd(h,full_matrices=False); g=s/(s**2+w*s[:,:1]**2)
    return np.conj(np.swapaxes(vh,1,2))*g[:,None,:]@np.conj(np.swapaxes(u,1,2))
dB=lambda x:10*np.log10(x)
def pc(x): return [float(v) for v in np.percentile(x,[5,50,95])]
out=[]
for model,seeds in (('barc',(0,3,9,15)),('frame',(1,5,8))):
  for seed in seeds:
    case=q.barc_case(A,seed) if model=='barc' else q.frame_case(CODE,seed)
    f,F=case['f'],case['field']; sf=stress(F,f,case['sf'])
    for lay in ('over','square'):
        L=q.lab_of(case,lay); c=case['controls'][lay]; ax=case['axis'][c]
        Hf=F.frf(f,c); G=np.conj(Hf)@case['sf']@np.swapaxes(Hf,1,2); H=L.frf(f,c); n=len(c); i=np.arange(n)
        for w in (None,1e-4,1e-3,1e-2):
            Z=inv(H,w); drv=lambda g:np.conj(Z)@g@np.swapaxes(Z,1,2)
            s0=stress(L,f,drv(G)); r=dict(model=model,seed=seed,test=lay,weight=w,field=pc(dB(s0/sf)))
            r['cond_eff']=float(np.median((lambda s:(s[:,0]/s[:,-1]) if w is None else (s/(s**2+w*s[:,:1]**2)).max(1)/(s/(s**2+w*s[:,:1]**2)).min(1))(np.linalg.svd(H,compute_uv=False))))
            back=np.conj(H)@drv(G)@np.swapaxes(H,1,2)
            r['control_rms_err']=pc(dB(np.real(back[:,i,i]).sum(0)/np.real(G[:,i,i]).sum(0)))
            for m in (3.,6.):
                a=10**(m/10); g=G.copy(); g[:,i,i]*=a; x=dB(stress(L,f,drv(g))/s0); r[f'step8_{m:g}']=pc(x)
                r[f'step8_{m:g}_min']=float(x.min())
            fall=[];lo=[]
            for k in range(3):
                d=10**(np.array([3,1.5,0])[(ax+k)%3]/20); x=dB(stress(L,f,drv(G*d[:,None]*d))/s0); fall.append(float((x<-1e-6).mean())); lo.append(float(x.min()))
            r['dgd_fall']=float(np.mean(fall)); r['dgd_low']=min(lo); out.append(r); print(json.dumps(r),flush=True)
json.dump(out,open(sys.argv[3],'w'))
