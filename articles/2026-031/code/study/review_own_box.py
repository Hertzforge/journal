"""From the review: a second implementation of the box model's trials. Uses only the saved mode shapes (numbers), none of the study's functions.
Every trial has its own source pattern, tone, flights, held-out fleet and lab unit. SIMULATED."""
import numpy as np, os, pickle, sys
LOCAL=os.environ.get('SINE_RAW',os.path.join(os.path.dirname(os.path.abspath(__file__)),'raw'))
from scipy.stats import nct, norm
m=pickle.load(open(f'{LOCAL}/barc_modes.pkl','rb')); off=pickle.load(open(f'{LOCAL}/off.pkl','rb'))
fn0=m['f_field']; C=m['phi_c'].T; D=m['src']; S=m['sig_field'].reshape(-1,len(fn0)); NM=len(fn0)
scat=float(sys.argv[1]); NT=int(sys.argv[2]); sc=0.15; rng=np.random.default_rng(int(sys.argv[3]))
k6=nct.ppf(.5,5,norm.ppf(.95)*np.sqrt(6))/np.sqrt(6)
def unit(): return fn0*np.exp(scat*rng.standard_normal(NM)), .01*np.exp(.25*rng.standard_normal(NM))
def modal(u,f): w=2*np.pi*f[:,None]; wn=2*np.pi*u[0]; return 1/(wn**2-w**2+2j*u[1]*wn*w)     # lines x modes
def flight(p,fc,ctrl):
    ft=fc*np.exp(.005*rng.standard_normal()); f=ft*np.exp(np.linspace(-.01,.01,9)); h=modal(unit(),f)
    q=p+sc*np.sqrt(np.mean(abs(p)**2)/2)*(rng.standard_normal(12)+1j*rng.standard_normal(12)); q=q*10**(1.5*rng.standard_normal()/20)
    Q=h*(D@q)
    if ctrl: return ft,-(2*np.pi*f[:,None])**2*(Q@C.T)
    s=(Q@S.T).reshape(9,40,5); return np.sqrt((abs(s)**2).sum(-1)/2).max(0)
signs=np.array([[1]+[1-2*((i>>j)&1) for j in range(11)] for i in range(2048)],float)
labs={'matched (at source points)':D[:,[0,1,2,9,10,11]],'other two source points':D[:,3:9],'off source, on box':off['off_box'],'off source, on component':off['on_component'],'all 12 source DOF':D}
labs['on component, 3 forces']=off['on_component'][:,:3]
names=['B in phase','C phase','D pattern','signs 0/180 of the measured','random phase']
res={l:{n:[] for n in names} for l in labs}; allsign=[]; reach={l:[] for l in labs}
for t in range(NT):
    p=rng.standard_normal(12)+1j*rng.standard_normal(12); p/=np.sqrt(np.mean(abs(p)**2)); fc=np.exp(rng.uniform(np.log(157.5),np.log(1238)))
    truth=np.quantile([flight(p,fc,0) for _ in range(300)],.95,axis=0)
    fl=[flight(p,fc,1) for _ in range(6)]; L=20*np.log10([abs(y).max(0) for _,y in fl]); amp=10**((L.mean(0)+k6*L.std(0,ddof=1))/20)
    Nn=20*np.log10([np.linalg.norm(y,axis=1).max() for _,y in fl]); size=10**((Nn.mean()+k6*Nn.std(ddof=1))/20)
    P=sum(y.T@y.conj()/(abs(y)**2).sum() for _,y in fl); v=np.linalg.eigh(P)[1][:,-1]
    th=np.linspace(0,np.pi,181)[:,None]; sg=np.where(np.real(v*np.exp(-1j*th))>=0,1,-1); sg=sg[np.argmax(abs((amp*sg)@v.conj()))]
    spec={'B in phase':[amp],'C phase':[amp*np.exp(1j*np.angle(v))],'D pattern':[v*size],names[3]:[amp*sg],names[4]:[amp*np.exp(2j*np.pi*rng.random(12)) for _ in range(5)]}
    ft=[x for x,_ in fl]; f=np.geomspace(min(ft)*.99,max(ft)*1.01,13); h=modal(unit(),f); w2=(2*np.pi*f)**2
    for l,Dl in labs.items():
        H=-w2[:,None,None]*np.einsum('cm,fm,ms->fcs',C,h,Dl); G=np.einsum('rm,fm,ms->frs',S,h,Dl)@np.linalg.pinv(H)
        r=lambda x:20*np.log10(np.sqrt((abs((G@x).reshape(len(f),40,5))**2).sum(-1)/2).max(0)/truth)
        for n,xs in spec.items(): res[l][n].append([r(x) for x in xs])
        A=H@np.linalg.pinv(H); reach[l].append([np.median([np.linalg.norm(a@x)/np.linalg.norm(x) for a in A]) for x in (amp,spec['C phase'][0])])
        if l.startswith('matched') and t<300:
            Z=np.einsum('fri,pi->fpr',G,signs*amp).reshape(len(f),2048,40,5); allsign.append((20*np.log10(np.sqrt((abs(Z)**2).sum(-1)/2).max(0)/truth)).astype(np.float32))
ov=lambda x:np.quantile(x,.5)-np.quantile(x,.1)
print(f'scatter {scat} trials {NT} seed {sys.argv[3]} k6 {k6:.4f}')
bi=np.random.default_rng(1).integers(0,NT,(400,NT))
for l in labs:
    R={n:np.array(x) for n,x in res[l].items()}
    print(l,'| reached share of asked vector: in phase %.2f, measured %.2f'%tuple(np.median(reach[l],0)))
    for n in names: 
        d=[ov(R[n][i])-ov(R['C phase'][i]) for i in bi]; W=np.array([ov(x) for x in R[n]])-np.array([ov(x) for x in R['C phase']])
        print(f"   {n:30s} over-test {ov(R[n]):5.2f} median {np.median(R[n]):6.2f} covered {100*np.mean(R[n]>=0):3.0f}% less C {ov(R[n])-ov(R['C phase']):5.2f} ({np.quantile(d,.05):.2f} to {np.quantile(d,.95):.2f}); per-trial shift, mean diff {W.mean():.2f} se {W.std(ddof=1)/np.sqrt(NT):.2f}")
Z=np.array(allsign); o=np.quantile(Z,.5,axis=(0,2))-np.quantile(Z,.1,axis=(0,2)); half=len(Z)//2
a=np.quantile(Z[:half],.5,axis=(0,2))-np.quantile(Z[:half],.1,axis=(0,2)); j=a.argmin()
print('fixed signs, 2048 patterns: in phase %.2f best %.2f median %.2f worst %.2f; best chosen on half, scored on other half %.2f'%(o[0],o.min(),np.median(o),o.max(),np.quantile(Z[half:,j],.5)-np.quantile(Z[half:,j],.1)))
per=np.quantile(Z,.5,axis=2)-np.quantile(Z,.1,axis=2); b=per.argmin(1); print('sign pattern best for each trial in hindsight: pooled over-test %.2f'%ov(np.array([Z[i,b[i]] for i in range(len(Z))])))
