"""The separate check's own simulation, written without the study's core.py and models.py: finite averages, sampled signals, the
package's own `expand` with its own leave-one-out. SIMULATED."""
import os, sys, time, numpy as np
from hertzforge.core import field_to_lab as ftl
sys.path.insert(0,os.environ.get('GAUGE_BENCH','benchmarks/generator'))
name,NU,AV=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); TP=2*np.pi; R=ftl.ModeRule(factor=1.5)
if name=='box':
    d=np.load(os.path.join(os.environ.get('GAUGE_WORK','work'),'barc_modes.npz')); f0=np.where(d['f']<1,0,d['f']); df=5.; z0=np.full(len(f0),.01)
    C,T,F=d['c'],d['t'],d['force']; B=[(150,350),(350,760),(760,1250),(1250,1750),(1750,2200),(2200,2800),(2800,3600)]
    def unit(rng):
        p=np.exp(.15*rng.standard_normal(len(d['kp']))); 
        for q in np.unique(d['kpart']): p[d['kpart']==q]*=np.exp(.15*rng.standard_normal())
        l,v=np.linalg.eigh(np.diag((TP*f0)**2)+np.tensordot(p-1,d['kp'],1)); l[l<TP**2]=0
        return np.sqrt(l)/TP,z0*np.exp(.2*rng.standard_normal(len(l))),C@v,T@v,F@v
else:
    import frame_model as fm
    sd=int(name[-1]); A0=fm.make_article(sd); host=fm.make_host(sd,A0.meta['dims']); df=4.
    pn=np.random.default_rng(12345).permutation(A0.nn); cn,tn=pn[:44],pn[44:]; B=[(50,120),(120,200),(200,320),(320,480),(480,700)]
    def solve(rng):
        a=fm.make_article(sd); zf=fm.DampingField(sd)
        if rng is not None:
            for e in a.el: e['Efac']=np.exp(.15*rng.standard_normal())
            zf=zf.unit(rng,.2)
        K,M,na=fm.couple(a,host); m=fm.Modal(K,M,zf,fmax=2000.); g=lambda nn,o=0: np.stack([m.Phi[o+6*n:o+6*n+3] for n in nn])
        return np.where(m.fn<1,0,m.fn),m.zeta,g(cn),g(tn),g(host.meta['nodes'],na)
    f0,z0,C,T,F=solve(None); unit=solve
def place(n):                       # a separately written backward elimination on the leading independent shapes, log det of the information
    w=C[:,:,(f0==0)|((f0>=B[0][0])&(f0<=B[-1][1]))]; u,s,vt=np.linalg.svd(w.reshape(-1,w.shape[2]),full_matrices=False); r=min((s>.01*s[0]).sum(),3*n)
    X=(u[:,:r]*s[:r]).reshape(len(C),3,r); keep=list(range(len(C)))
    while len(keep)>n:
        Q=np.linalg.inv(np.einsum('kim,kin->mn',X[keep],X[keep])+1e-12*np.eye(r)*s[0]**2)
        loss=[np.linalg.slogdet(np.eye(3)-X[k]@Q@X[k].T+1e-14*np.eye(3))[1] for k in keep]; keep.pop(int(np.argmax(loss)))
    return keep
f=np.arange(B[0][0],B[-1][1]+df/2,df); w=TP*f; nm=np.array([len(R.pick(f0,*b)) for b in B]); print(name,'lines',len(f),'fitted modes',nm)
N=(4,6,8,10,12,16,20,24,30); lay={n:place(n) for n in N}; rows=[]; t0=time.time()
for s in range(NU):
    rng=np.random.default_rng(770000+s); fu,zu,cu,tu,Fu=unit(rng); wn=TP*fu[:,None]; H=-w**2/(wn**2-w**2+2j*zu[:,None]*wn*w)
    k=rng.choice(len(F),8,replace=False); e=rng.standard_normal((8,3)); e/=np.linalg.norm(e,axis=1)[:,None]; amp=10**(rng.normal(0,3,8)/20)
    b=np.einsum('kim,ki->mk',Fu[k],e)*amp; x=(rng.standard_normal((len(f),8,AV))+1j*rng.standard_normal((len(f),8,AV)))/np.sqrt(2)
    q=np.einsum('ml,mk,lka->lma',H,b,x,optimize=True); tr=T.reshape(-1,len(f0)); pick=rng.choice(len(tr),45,replace=False); tu2=tu.reshape(-1,len(fu))[pick]
    truth=(np.abs(np.einsum('cm,lma->lca',tu2,q))**2).mean(2); allc=np.einsum('cm,lma->lca',cu.reshape(-1,len(fu)),q); floor=1e-4*(np.abs(allc)**2).mean()
    for n in N:
        dof=np.array([3*p+a for p in lay[n] for a in range(3)]); y=allc[:,dof]*(1+.03*rng.standard_normal(len(dof)))[None,:,None]
        y=y+np.sqrt(floor/2)*(rng.standard_normal(y.shape)+1j*rng.standard_normal(y.shape))
        G=np.einsum('lia,lja->lij',y.conj(),y)/AV; G=.5*(G+G.conj().transpose(0,2,1))
        o=ftl.expand(f,G,C.reshape(-1,len(f0))[dof],tr[pick],f0,B,R,allowed_db=3.,regularize=1e-3,points=dof//3)
        got=np.real(np.einsum('lii->li',o.density))
        for i,(lo,hi) in enumerate(B):
            at=(f>=lo)&((f<hi)|(i==len(B)-1)); er=10*np.log10(got[at].sum(0)/truth[at].sum(0)); er_l=np.abs(o.check.error_db[at])
            rows.append((s,n,i,3*n/nm[i],np.sqrt((er**2).mean()),o.check.status[i]==ftl.PASS,o.check.judged_db[i],np.nanmax(o.check.band_db[i]),np.mean(er_l>3),(er_l>3).any(0).mean()))
    print(s,'%.0f s'%(time.time()-t0),flush=True)
r=np.array(rows,float); good=r[:,4]<=3; q=r[:,3]
for m in (1.,1.25,1.5,2.): ok=q>=m; print('channels/fitted >=',m,'n',ok.sum(),'false pass %.1f'%(100*(ok&~good).sum()/ok.sum()),'false fail %.1f'%(100*(~ok&good).sum()/good.sum()))
for lo,hi in ((0,1),(1,1.25),(1.25,1.5),(1.5,2),(2,4),(4,99)):
    a=(q>=lo)&(q<hi)
    if a.any(): print('ratio',lo,hi,'n',a.sum(),'level error median %.2f p90 %.2f'%tuple(np.percentile(r[a,4],[50,90])),'good %.0f%%'%(100*good[a].mean()))
print('package check (every gauge, 3 dB) passes %.1f%% of good (n %d); of good with ratio>=1.5: %.1f%% (n %d)'%(100*r[good,5].mean(),good.sum(),100*r[good&(q>=1.5),5].mean(),(good&(q>=1.5)).sum()))
a=good&(q>=1.5); print('good, ratio>=1.5: gauge-lines over 3 dB, median %.1f%% [10th %.1f, 90th %.1f]; gauges with any line over 3 dB %.0f%%; worst gauge rms median %.1f; rms of gauges %.1f'%(*(100*np.percentile(r[a,8],[50,10,90])),100*r[a,9].mean(),np.median(r[a,7]),np.median(r[a,6])))
