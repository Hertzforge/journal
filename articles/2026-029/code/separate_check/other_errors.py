"""The separate check: units whose model error is of another kind than the rehearsed one. SIMULATED. Uses the study's core.py for scoring."""
import sys, numpy as np, core, models
name=sys.argv[1]; NF=int(sys.argv[2]); st=models.structure(name); md=st.model; pr=core.Prior(st,md)
COUNTS=(3,4,5,6,8,10,12,16,20,24,30); TP=2*np.pi
z=np.load(models.WORK/f'run_{name}.npz'); k,r=z['keys'],z['rows']; ci=[str(x) for x in z['conditions']].index('medium')
virt={}
a=(k[:,0]==ci)&(k[:,1]==1000)&(k[:,2]==0)&(k[:,5]==1)
for key,row in zip(k[a],r[a]): virt[int(key[3]),int(key[6])]=row[-2:]
lay={n:core.by_ei(st,md,n) for n in COUNTS}; fits={n:core.Fitted(st,md,pr,lay[n],'f1.5',check=False) for n in COUNTS}
bands=core.bands_of(st); meta=core.counts(st,md,pr); use=[b for b,x in enumerate(bands) if x[0]!='wide']
def barc(kind,rng):
    d=st.d; w2=(TP*md.f)**2; P=len(d['kp']); f=np.ones(P); zz=np.full(len(w2),.01)*np.exp(.2*rng.standard_normal(len(w2)))
    if kind=='medium': return None
    if kind=='local soft': f[rng.choice(P,max(3,P//10),replace=False)]=0.2          # a tenth of the regions at a fifth of the stiffness
    if kind=='one part soft': f[d['kpart']==rng.choice(np.unique(d['kpart']))]=rng.uniform(.3,.6)
    if kind=='damping': zz=.01*np.exp(rng.normal(np.log(2),.7,len(w2)))
    lam,v=np.linalg.eigh(np.diag(w2)+np.einsum('p,pab->ab',f-1,d['kp']))
    return models.Modes(np.sqrt(np.clip(lam,0,None))/TP,zz,d['c']@v,d['t']@v,d['force']@v,(d['s']@v)*f[d['sregion']][:,None,None])
def frame(kind,rng):
    if kind=='medium': return None
    fm=st.fm; art=fm.make_article(st.seed); host=fm.make_host(st.seed,art.meta['dims']); kk=1e8; damp=fm.DampingField(st.seed).unit(rng,.2)
    if kind=='mass':
        for fr in (art,):
            for e in fr.el: e['rho']=fm.RHO_AL*np.exp(.15*rng.standard_normal())
            for n in list(fr.lump): m,i=fr.lump[n]; q=np.exp(.3*rng.standard_normal()); fr.lump[n]=(m*q,np.asarray(i)*q if np.ndim(i) else i*q)
    if kind=='joint':
        kk=10**rng.uniform(5.5,7)
        base=set(art.meta['bases'])
        for e in art.el:
            if e['group']=='stalk' and (e['i'] in base or e['j'] in base): e['Efac']=rng.uniform(.15,.6)
    if kind=='host':
        for e in host.el: e['Efac']=np.exp(.15*rng.standard_normal())
        for n in list(host.lump): m,i=host.lump[n]; q=np.exp(.3*rng.standard_normal()); host.lump[n]=(m*q,i*q)
    if kind=='damping': damp=fm.DampingField(st.seed).unit(rng,.7)
    K,M,na=fm.couple(art,host,k=kk); mo=fm.Modal(K,M,damp,fmax=2000.); at=lambda nn,o=0: np.stack([mo.Phi[o+6*n:o+6*n+3] for n in nn])
    return models.Modes(mo.fn,mo.zeta,at(st.cn),at(st.tn),at(st.fn_,na),(art.stress_matrix()@mo.Phi[:na]).reshape(len(art.el),8,-1))
kinds=('medium','local soft','one part soft','damping') if name=='barc' else ('medium','mass','joint','host','damping')
print(name,'flights',NF)
for kind in kinds:
    E=[];df=[];mac=[]
    for s in range(1000,1000+NF):
        u=(barc if name=='barc' else frame)(kind,np.random.default_rng([s,91])) or st.unit('medium',s)
        fl=core.Flight(st,u,np.random.default_rng([s,2])); tr=core.Truth(st,fl)
        at=np.flatnonzero((md.f>=st.span[0])&(md.f<st.span[1])); c=models.compare(md,u)[at]; df.append(100*abs(u.f[c.argmax(1)]/md.f[at]-1)); mac.append(c.max(1))
        for n in COUNTS:
            o=core.score(st,md,fl,tr,fits[n],lay[n],core.reading(u,lay[n],np.random.default_rng([s,3])),core.FLOOR*fl.mean,full=False)
            E+= [(3*n/meta[b]['fit1.5'],*virt[n,b],o[b,0],o[b,3]) for b in use]
    E=np.array(E); f=lambda ok,g:'%.1f/%.1f'%(100*(ok&~g).sum()/max(ok.sum(),1),100*(~ok&g).sum()/g.sum())
    L,S=E[:,3]<=3,E[:,4]<=3
    print(f'{kind:14s} freq err med/90 %.1f/%.1f%% MAC med/10th %.2f/%.2f |'%(np.median(df),np.percentile(df,90),np.median(mac),np.percentile(mac,10)),
      'false pass/fail %: virtual level',f(E[:,1]<=3,L),'virtual stress',f(E[:,2]<=3,S),'| rule1.5 level',f(E[:,0]>=1.5,L),'stress',f(E[:,0]>=1.5,S),'| med level, stress at >=1.5: %.2f %.2f'%tuple(np.median(E[E[:,0]>=1.5,3:],0)),flush=True)
