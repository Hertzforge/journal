"""Shares of level variance, whole flights with loading (Table 4), and the response set against the rebuild at one price."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'second_study'))
import numpy as np, json, q2_core as c, q2_models as m
from q2_run import transmission, draw
from hertzforge.core import reference_matrix as rm
kind,seed=sys.argv[1],int(sys.argv[2]); full='lite' not in sys.argv
D=lambda x:10*np.log10(x)
model,pool,ev,ye=m.fleet(kind,seed); rec=c.estimates(pool,seed)
X=ev.reshape(-1,*ev.shape[2:]); nu,nf=ev.shape[:2]
def say(*a): print(kind+m.TAG,seed,*a,flush=True)
# 1 variance shares, 12 and 6 controls, and what the flight's mean control level explains of held-out responses
T6=transmission(model.Hc,model.Hy,6)[:,m.NDESIGN:].astype(complex)
pop=np.array([np.sum(np.abs(T6@x[:,:6])**2,-1) for x in X]); q95=np.percentile(pop,95,axis=0)
L=D(np.sum(np.abs(X[:,:,:6])**2,-1)); Lc=L-L.mean(0); common=Lc.mean(2)
tot=(Lc**2).mean(0)                               # lines, controls
say('level var share common to 6 controls at a line, median over lines',np.median((common**2).mean(0)/tot.mean(1)).round(3),
    'common to all lines too',((common.mean(1)**2).mean()/tot.mean()).round(3),'total sd dB',np.sqrt(np.median(tot)).round(2))
Uc=Lc.reshape(nu,nf,*Lc.shape[1:]); within=((Uc-Uc.mean(1,keepdims=True))**2).sum((0,1))/(nu*(nf-1))
say('share of level variance within a unit (flight to flight)',np.median(within/tot).round(3))
R=D(pop); Rc=R-R.mean(0); b=(Rc*common[...,None]).mean(0)/(common**2).mean(0)[:,None]
say('share of held-out dB variance explained by the mean control level at the line',np.median(1-((Rc-b*common[...,None])**2).mean(0)/(Rc**2).mean(0)).round(3))
S=np.array([c.gram(x[:,:6].astype(complex)) for x in X]); S0=S.mean(0)
d=np.sqrt(c.diag(S0)); Sn=S/(d[:,:,None]*d[:,None,:]); S0n=S0/(d[:,:,None]*d[:,None,:])
a=np.real(np.einsum('jlab,lab->jl',Sn,np.conj(S0n)))/np.real(np.einsum('lab,lab->l',S0n,np.conj(S0n)))
devs=(np.abs(Sn-S0n)**2).sum((2,3)).mean(0); resid=(np.abs(Sn-a[...,None,None]*S0n)**2).sum((2,3)).mean(0)
say('share of matrix (Frobenius) variance that is overall level (best scalar times average)',np.median(1-resid/devs).round(3))
if not full: sys.exit()
# 2 whole flights by another route: least eigenvalue of E - S, and with directions of little motion forgiven
for n in (6,12):
    S=np.array([c.gram(x[:,:n].astype(complex)) for x in X]); S0=S.mean(0)
    lev=np.real(np.einsum('jlii->jli',S)); r=np.sqrt(np.percentile(lev,95,axis=0)/np.real(np.einsum('lii->li',S0)))
    E=S0*r[:,:,None]*r[:,None,:]; s=np.sqrt(np.real(np.einsum('lii->li',E)))
    nE=E/(s[:,:,None]*s[:,None,:]); nS=S/(s[:,:,None]*s[:,None,:])
    row={}
    for load in (0,1e-4,1e-3,1e-2,1e-1):
        row[load]=round(float((np.linalg.eigvalsh(nE+load*np.eye(n)-nS)[...,0]>=-1e-9).mean()),3)
    say('whole flights, controls',n,'share by loading (share of level) added to the rebuild',row)
del S
# 3 six controls ten records: the study's draws
rng=np.random.default_rng([seed,6,10,1]); idx=[draw(rng,pool.shape,10,1) for _ in range(200)]
S=np.array([[c.matrices(rec[i],6) for i in one] for one in idx])
eye=np.broadcast_to(np.eye(6),(80,6,6)); des=transmission(model.Hc,model.Hy,6)[:,:m.NDESIGN]
RB,_=c.package(S,m.F,'limit_rebuild'); RS,_=c.response_set(S,np.concatenate([eye,des],1)); 
RC,_=c.response_set(S,eye.astype(complex))                                    # the response set with the controls alone
rows={'held':T6,'weak_eig':None}
w,V=np.linalg.eigh(S0n); rows['weak_eig']=(np.conj(np.swapaxes(V,1,2))/d[:,None,:])
flights=np.random.default_rng(5).choice(len(X),200,replace=False)
def sc(name,E):
    q=c.response(E,T6); g=D(q/q95)
    P=np.array([np.sum(np.abs(rows['weak_eig']@x[:,:6])**2,-1) for x in X]); w95=np.percentile(P,95,axis=0)
    e=c.response(E,rows['weak_eig'])
    say(name,'held conf %.3f median %.2f p5 %.2f worst resp %.3f'%((g>=0).mean(),np.median(g),np.percentile(g,5),(g>=0).mean((0,1)).min()),
        'conf along eigenvectors weakest..strongest',(e>=w95).mean((0,1)).round(2).tolist(),'dB',np.median(D(e/w95),(0,1)).round(1).tolist())
    return np.median(g),(g>=0).mean()
base,_=sc('rebuild',RB); rs,conf0=sc('response set',RS); sc('response set, controls only',RC)
sc('rebuild raised to the response set median',RB*10**((rs-base)/10))
lt,_=c.package(S,m.F,'limit_rebuild',confidence=0.75); sc('rebuild 95/75',lt)
sc('scaled loaded',c.scaled(S,0.1))
# 4 five draws of a 3 percent model error, and 10 percent
s=model
for sd in (0.03,0.10):
    out=[]
    for k in range(5):
        N_=len(s.s['lab_f']) if kind=='box' else len(s.lab_fn)
        e=np.exp(sd*np.random.default_rng([909,k]).standard_normal(N_))
        Hc,Hy=(s.lab(e))
        t=transmission(Hc,Hy,6)[:,:m.NDESIGN]
        E,_=c.response_set(S,np.concatenate([eye,t],1)); g=D(c.response(E,T6)/q95)
        out.append((round(float((g>=0).mean()),4),round(float(np.median(g)),3)))
    say('model error sd',sd,'five draws (held conf, median dB)',out,'exact model',round(float(conf0),4))
# 5 field response against lab, own matrix reproduced, more shakers where the model has them
Y=ye.reshape(-1,*ye.shape[2:])[::8]
for n,k in ((6,6),(12,6),(12,12)):
    if k>model.Hc.shape[2]: continue
    h=model.Hc[:,:n,:k]; hh=np.conj(np.swapaxes(h,1,2)); top=np.linalg.svd(h,compute_uv=False)[:,0]
    G=np.linalg.solve(hh@h+1e-3*top[:,None,None]**2*np.eye(k),hh); T=model.Hy[:,:,:k]@G
    made=np.array([np.sum(np.abs(T@x[:,:n])**2,-1) for x in X[::8]]); e=D(made/Y)
    got=np.array([np.sum(np.abs((h@G)@x[:,:n])**2,-1) for x in X[::8]]); ce=D(got/np.array([np.sum(np.abs(x[:,:n])**2,-1) for x in X[::8]]))
    say('lab with controls',n,'shakers',k,'own matrix: field error dB acc p5/50/95',np.percentile(e[...,:28],[5,50,95]).round(1).tolist(),'stress',np.percentile(e[...,28:],[5,50,95]).round(1).tolist(),'at controls',np.percentile(ce,[5,50,95]).round(1).tolist())
