"""From the review: the study's seeds, flights, held-out truth and lab units; extra shaker sets in the field mounting and extra phase rules.
python review_variants.py barc|frame|frame3 draws"""
import sys
from study import *; import pickle
name=sys.argv[1]; ND=int(sys.argv[2]); m=make(name); f=grid(m); w2=(2*np.pi*f)**2
sets={}
if name=='barc':
    off=pickle.load(open(f'{LOCAL}/off.pkl','rb')); sets={'matched':m.src[:,PAIR],'other source pts':m.src[:,3:9],'off source, host':off['off_box'],'on article, mounted':off['on_component']}
    def labu(k):
        rng=np.random.default_rng([303,k,77]); fn,z=m._unit(rng,m.f_field); h=recept(fn,z,f); o={}
        for n,s in sets.items():
            H=np.einsum('mc,mf,ms->fcs',m.phi_c,-w2*h,s,optimize=True); S=np.einsum('rkm,mf,ms->frks',m.sig_field,h,s,optimize=True); o[n]=np.einsum('frks,fsc->frkc',S,np.linalg.pinv(H))
        return o
else:
    na=m.nom.ndof; used=set((m.sd[::3]-na)//6); hn=[n for n in m.host.meta['nodes'] if n not in used]; pk=np.random.default_rng(5).choice(hn,2,replace=False); print('host nodes, sources',used,'off',pk)
    sets={'matched':m.sd[PAIR],'other source pts':m.sd[3:9],'off source, host':np.array([na+6*n+d for n in pk for d in range(3)]),'on article, mounted':m.shk}
    def labu(k):
        a,zf=m._article(np.random.default_rng([303,k,77]),True); Sm=a.stress_matrix()[m.pts]; md=m.fm.Modal(*m.fm.couple(a,m.host)[:2],zf,fmax=3000); h=md.h(f); o={}
        for n,s in sets.items():
            H=np.einsum('cm,mf,sm->fcs',md.Phi[m.cd],-w2*h,md.Phi[s],optimize=True); S=np.einsum('rm,mf,sm->frs',Sm@md.Phi[:a.ndof],h,md.Phi[s],optimize=True); o[n]=np.einsum('frs,fsc->frc',S,np.linalg.pinv(H))[:,:,None]
        return o
labs=[labu(k) for k in range(ND)]
chk=m.lab(303,0,f,'matched'); print('lab check',np.abs(chk-labs[0]['matched']).max()/np.abs(chk).max())
SG=np.array([[1]+[1-2*((i>>j)&1) for j in range(11)] for i in range(2048)],float); rows={}; fixed=[]; R0=np.random.default_rng(77)
for case in range(3):
    p=source(case); pool=[m.field(101,k,f,p)[0] for k in range(NF)]; Sh=np.array([m.field(202,k,f,p)[1] for k in range(NF)])
    offs={s:np.random.default_rng([s,case,9]).standard_normal((30,NF))*OFF for s in (101,202)}; cen=np.exp(np.random.default_rng([55,case]).uniform(np.log(m.fmin*1.05),np.log(m.fmax/1.05),30))
    for t,fc in enumerate(cen):
        win=lambda x:np.flatnonzero(np.abs(np.log(f/(fc*np.exp(x))))<=WIN); truth=np.quantile([Sh[k][win(offs[202][t,k])].max(0) for k in range(NF)],.95,axis=0)
        for d in range(ND):
            pick=np.random.default_rng([7,case,t,d]).choice(NF,12,replace=False)[:6]; w=[win(offs[101][t,k]) for k in pick]; Y=[pool[k][i] for k,i in zip(pick,w)]; band=slice(min(i[0] for i in w),max(i[-1] for i in w)+1)
            v,_=principal(np.array([y.T@y.conj()/(np.abs(y)**2).sum() for y in Y]).mean(0)); amp=limit([np.abs(y).max(0) for y in Y]); size=limit([np.linalg.norm(y,axis=1).max() for y in Y])
            th=np.linspace(0,np.pi,181)[:,None]; sg=np.where(np.real(v*np.exp(-1j*th))>=0,1,-1); sg=sg[np.argmax(np.abs((amp*sg)@v.conj()))]
            spec={'A':[amp.max()*np.ones(12)],'B':[amp],'C':[amp*np.exp(1j*np.angle(v))],'D':[v*size],'signs':[amp*sg],'random':[amp*np.exp(2j*np.pi*R0.random(12)) for _ in range(5)]}
            for l in sets:
                G=labs[d][l][band]
                for n,xs in spec.items(): rows.setdefault((l,n),[]).append([db(mises_rms(np.einsum('frki,i->frk',G,x)).max(0)/truth) for x in xs])
            if d<2:
                G=labs[d]['matched'][band]; Z=np.einsum('frki,pi->pfrk',G,SG*amp,optimize=True); fixed.append(db(np.sqrt((np.abs(Z)**2).sum(-1)/2).max(1)/truth).astype(np.float32))
over=lambda x:np.quantile(x,.5)-np.quantile(x,.1); R={k:np.array(v) for k,v in rows.items()}; tone=np.repeat(np.arange(90),ND); r=np.random.default_rng(3); bs=[np.concatenate([np.flatnonzero(tone==j) for j in r.integers(0,90,90)]) for _ in range(300)]
print(name,'trials',90*ND)
for l in sets:
    for n in spec:
        x=R[l,n]; c=R[l,'C']; q=np.quantile([over(x[i])-over(c[i]) for i in bs],[.05,.95]); print(f'  {l:22s} {n:7s} over-test {over(x):6.3f} median {np.median(x):6.2f} covered {100*np.mean(x>=0):3.0f}%  less C {over(x)-over(c):5.2f} ({q[0]:.2f} to {q[1]:.2f})')
Z=np.array(fixed).transpose(1,0,2); O=lambda Z:np.quantile(Z,.5,axis=(1,2))-np.quantile(Z,.1,axis=(1,2)); o=O(Z); cs=np.repeat(np.arange(3),30*min(ND,2)); a=O(Z[:,cs<2]).argmin()
print('fixed sign patterns: in phase %.2f best of 2048 %.2f median %.2f worst %.2f share worse than in phase %.0f%%; chosen on cases 0,1 scored on case 2: %.2f (in phase there %.2f)'%(o[0],o.min(),np.median(o),o.max(),100*(o>o[0]).mean(),O(Z[[a]][:,cs==2])[0],O(Z[[0]][:,cs==2])[0]))
sv=np.load(f'{LOCAL}/{name}.npz',allow_pickle=True)['rows']
for n in 'ABCD':
    s=sv[(sv[:,1]=='matched')&(sv[:,6]==6)&(sv[:,7]==n)&(sv[:,5].astype(int)<ND)]; print('  vs saved',n,np.abs(s[:,9:].astype(float)-R['matched',n][:,0]).max())
