"""Rebuild at every cell, package call as the study makes it, 200 trials, per-trial and per-response scores kept."""
import sys,time; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'second_study'))
import numpy as np, json, q2_core as c, q2_models as m
from q2_run import transmission, draw
kind,seed=sys.argv[1],int(sys.argv[2]); NS=(6,) if m.TAG else (2,3,4,6,8,12)
model,pool,ev,_=m.fleet(kind,seed); rec=c.estimates(pool,seed)
X=ev.reshape(-1,*ev.shape[2:]); nu,nf=ev.shape[:2]
P=pool.reshape(-1,*pool.shape[2:])
out={}
rb=np.random.default_rng(11)
for n in NS:
    t0=time.time()
    T=transmission(model.Hc,model.Hy,n)[:,m.NDESIGN:].astype(complex)
    f=lambda A:np.array([np.sum(np.abs(T@x[:,:n])**2,-1) for x in A])
    pop=f(X); q95=np.percentile(pop,95,axis=0)
    popP=f(P); q95P=np.percentile(popP,95,axis=0)
    # truth's own error: resample units (clusters)
    B=[]
    pu=pop.reshape(nu,nf,-1)[..., ::7]
    for _ in range(100):
        B.append(10*np.log10(np.percentile(pu[rb.integers(0,nu,nu)].reshape(nu*nf,-1),95,axis=0)))
    se=np.std(B,0)
    for N in ((10,) if m.TAG else (3,5,10,30)):
        rng=np.random.default_rng([seed,n,N,1])
        idx=[draw(rng,pool.shape,N,1) for _ in range(200)]
        S=np.array([[c.matrices(rec[i],n) for i in one] for one in idx])
        E,_=c.package(S,m.F,'limit_rebuild')
        q=c.response(E,T); g=10*np.log10(q/q95); ok=q>=q95
        okP=q>=q95P
        okA=q>=np.percentile(np.concatenate([pop,popP]),95,axis=0)
        tr=ok.mean((1,2)); resp=ok.mean((0,1)); cell=ok.mean(0); line=ok.mean((0,2))
        bs=np.array([tr[rb.integers(0,200,200)].mean() for _ in range(2000)])
        out[f'{n},{N}']=dict(conf=float(ok.mean()),ci=np.percentile(bs,[2.5,97.5]).tolist(),
          resp_min=float(resp.min()),resp_p10=float(np.percentile(resp,10)),resp_max=float(resp.max()),
          cell_min=float(cell.min()),cell_p10=float(np.percentile(cell,10)),cell_under_045=float((cell<.45).mean()),
          line_min=float(line.min()),line_p10=float(np.percentile(line,10)),
          conf_truth_pool=float(okP.mean()),conf_truth_both=float(okA.mean()),truth_se_db=float(np.median(se)),
          pool_vs_eval_db=[float(v) for v in np.percentile(10*np.log10(q95P/q95),[5,50,95])],limit_sd_db=float(np.median(g.std(0))),
          median_db=float(np.median(g)),p5_db=float(np.percentile(g,5)))
        print(kind,m.TAG,seed,n,N,round(time.time()-t0),json.dumps({k:np.round(v,3).tolist() for k,v in out[f'{n},{N}'].items()}),flush=True)
json.dump(out,open(f'grid_{kind}{m.TAG}_{seed}.json','w'))
