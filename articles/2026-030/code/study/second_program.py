"""The timing and sign range again, with a second program written for the independent review: time-domain modal integration (first-order hold), its own events and seeds, von Mises and percentiles. Reuses only the solved mode data modelA.npz."""
import os
import numpy as np
from scipy.linalg import expm
from scipy.signal import lfilter, butter
d=np.load(os.path.join(os.environ.get('Q5_WORK', 'work'), 'modelA.npz')); fs=32768.; N=9000; db=lambda x:20*np.log10(x)
def modal(F,f,z):                       # q'' + 2zw q' + w^2 q = F, first-order hold: q and q''
    q=np.zeros_like(F); 
    for k,(ff,w) in enumerate(zip(F,2*np.pi*np.maximum(f,1e-3))):
        A=np.zeros((4,4)); A[0,1]=1; A[1]=[-w*w,-2*z*w,1,0]; A[2,3]=1; E=expm(A/fs); Ad=E[:2,:2]; b0=E[:2,2]; b1=E[:2,3]*fs   # u=u0+(u1-u0)t/T
        B1=b1; B0=b0-b1; tr,det=np.trace(Ad),np.linalg.det(Ad)
        # q[n+1]=Ad q[n]+B0 u[n]+B1 u[n+1]
        num=[B1[0],B0[0]+Ad[0,1]*B1[1]-Ad[1,1]*B1[0],Ad[0,1]*B0[1]-Ad[1,1]*B0[0]]; q[k]=lfilter(num,[1,-tr,det],ff)
    return q
def pulse(rng):
    t=np.arange(N)/fs-.005-rng.uniform(0,.003)
    if rng.random()<.5: T=np.exp(rng.uniform(np.log(1.5e-4),np.log(8e-4))); p=lambda t:np.where((t>0)&(t<T),np.sin(np.pi*t/T),0)
    else: f,c=np.exp(rng.uniform(np.log(300),np.log(2000))),rng.uniform(.05,.15); p=lambda t:np.where(t>0,np.exp(-c*2*np.pi*f*np.clip(t,0,None))*np.sin(2*np.pi*f*t),0)
    return p(t)-p(t-rng.uniform(.002,.006))
hp=butter(4,60,'high',fs=fs); ez=float(d['zeta']); sq,sx,G=d['lab_sig_q'],d['lab_sig_x'],d['lab_gamma']
def stress(a,u):
    q=-modal(G@a,d['lab_f'],ez); s=np.concatenate([q,u]).astype('f4'); S=np.concatenate([sq,sx],-1).astype('f4')
    c=np.tensordot(S,s,1); return np.sqrt((c[:,0]**2+c[:,1]**2-c[:,0]*c[:,1]+3*c[:,2]**2).max(-1))
def move(y,k,s):
    k=k-k.min(); o=np.zeros_like(y)
    for i in range(6): o[i,k[i]:]=s[i]*y[i,:N-k[i]]
    return o
res={}
for e in range(8):
    rng=np.random.default_rng([9001,e]); F=np.zeros((12,N))
    for k in rng.choice(12,rng.integers(2,4),replace=False): F[k]=1000*rng.choice((-1,1))*np.exp(rng.normal(0,.35))*lfilter(*hp,pulse(rng))
    Q=d['field_drive'].T@F; q=modal(Q,d['field_f'],ez); u=d['field_head']@q; a=np.zeros_like(u); a[:,1:-1]=(u[:,2:]-2*u[:,1:-1]+u[:,:-2])*fs*fs
    for lab,ms,dl,sg in (('both',2,1,1),('delay',2,1,0),('sign',2,0,1),('both',.5,1,1),('delay',.5,1,0),('delay',.1,1,0),('delay',5,1,0)):
        E=[]
        for _ in range(60):
            k=rng.integers(0,int(2*ms*1e-3*fs)+1,6)*dl; s=rng.choice((-1,1),6) if sg else np.ones(6); E.append(db(stress(move(a,k,s),move(u,k,s))))
        r=np.subtract(*np.percentile(E,[95,5],axis=0)); res.setdefault((lab,ms),[]).append((np.median(r),np.percentile(r,95)))
for k,v in res.items(): v=np.array(v); print(k,'median-output range dB: mean',v[:,0].mean().round(2),'events',v[:,0].min().round(2),'to',v[:,0].max().round(2),'| p95 output',v[:,1].mean().round(2))
