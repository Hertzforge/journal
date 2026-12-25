"""Response set against the package rebuild raised to the same median price, across controls and records (the study's draws, 200 trials);
and the field's response under the population's rebuild with weaker lab smoothing."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'second_study'))
import numpy as np, q2_core as c, q2_models as m
from q2_run import transmission, draw
D=lambda x:10*np.log10(x); kind,seed=sys.argv[1],int(sys.argv[2]); model,pool,ev,ye=m.fleet(kind,seed); rec=c.estimates(pool,seed); X=ev.reshape(-1,*ev.shape[2:])
for n in (2,3,6,12):
    A=transmission(model.Hc,model.Hy,n); T=A[:,m.NDESIGN:].astype(complex); eye=np.broadcast_to(np.eye(n),(80,n,n))
    q95=np.percentile(np.array([np.sum(np.abs(T@x[:,:n])**2,-1) for x in X]),95,axis=0)
    for N in (3,10,30):
        rng=np.random.default_rng([seed,n,N,1]); S=np.array([[c.matrices(rec[i],n) for i in draw(rng,pool.shape,N,1)] for _ in range(200)])
        a=D(c.response(c.package(S,m.F,'limit_rebuild')[0],T)/q95); b=D(c.response(c.response_set(S,np.concatenate([eye,A[:,:m.NDESIGN]],1))[0],T)/q95)
        r=a+np.median(b)-np.median(a); per=(r>=0).mean((1,2))-(b>=0).mean((1,2)); bs=np.random.default_rng(1); ci=np.percentile([per[bs.integers(0,200,200)].mean() for _ in range(1000)],[2.5,97.5])
        print(kind,seed,'n',n,'N',N,'median dB %.2f'%np.median(b),'response set conf %.3f worst %.3f'%((b>=0).mean(),(b>=0).mean((0,1)).min()),'raised rebuild %.3f worst %.3f'%((r>=0).mean(),(r>=0).mean((0,1)).min()),'difference 95 pct',ci.round(3),flush=True)
Y=ye.reshape(-1,*ye.shape[2:]); f95=np.percentile(Y[:,:,m.NDESIGN:],95,axis=0)
x=X[:,:,:6].astype(complex); S0=sum(c.gram(v) for v in x)/len(x); lev=np.sum(np.abs(x)**2,-1); s=np.sqrt(np.percentile(lev,95,axis=0)/lev.mean(0)); E=S0*s[:,:,None]*s[:,None,:]
for reg in (1e-3,1e-6,1e-10):
    h=model.Hc[:,:6,:6]; hh=np.conj(np.swapaxes(h,1,2)); top=np.linalg.svd(h,compute_uv=False)[:,0]
    T=model.Hy[:,m.NDESIGN:,:6]@np.linalg.solve(hh@h+reg*top[:,None,None]**2*np.eye(6),hh); e=D(c.response(E,T)/f95)
    print(kind,seed,'rebuild (population known), 6 controls, weight',reg,'over the field 95th percentile, median dB all %.1f acc %.1f stress %.1f'%(np.median(e),np.median(e[:,:20]),np.median(e[:,20:])),flush=True)
