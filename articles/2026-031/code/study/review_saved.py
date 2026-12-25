"""From the review: the study's saved scores, with other intervals and a shift set for each trial."""
import numpy as np, csv, os
HERE=os.path.dirname(os.path.abspath(__file__))
L=os.environ.get('SINE_RAW',os.path.join(HERE,'raw'))+'/'; ov=lambda x:np.quantile(x,.5)-np.quantile(x,.1); r=np.random.default_rng(9)
for n in ('barc','frame','barc_parts','frame3','barc_s1','barc_s4'):
    d=np.load(L+n+'.npz',allow_pickle=True)['rows']; R=d[:,9:].astype(float)
    for lab in ('table','shakers','matched'):
        g=lambda k:R[(d[:,1]==lab)&(d[:,6]==6)&(d[:,7]==k)].reshape(3,30,10,40)
        B,C=g('B'),g('C'); D,F,E,EN=g('D'),g('F'),g('E3'),g('EN')
        x,y=B.reshape(900,40),C.reshape(900,40); i=r.integers(0,900,(300,900)); bt=[ov(x[k])-ov(y[k]) for k in i]
        two=[]                                    # resample source case's tones AND lab units together
        for _ in range(300):
            t=r.integers(0,90,90); u=r.integers(0,10,10); two.append(ov(B.reshape(90,10,40)[t][:,u])-ov(C.reshape(90,10,40)[t][:,u]))
        w=np.array([ov(a) for a in x])-np.array([ov(a) for a in y]); tm=w.reshape(90,10).mean(1)
        print(f"{n:10s} {lab:8s} B-C {ov(B)-ov(C):.2f} trial ({np.quantile(bt,.05):.2f},{np.quantile(bt,.95):.2f}) tone+unit ({np.quantile(two,.05):.2f},{np.quantile(two,.95):.2f}) | per-trial shift {w.mean():.2f} se(trial) {w.std(ddof=1)/30:.2f} se(tone) {tm.std(ddof=1)/90**.5:.2f} | per case {[round(ov(B[c])-ov(C[c]),1) for c in range(3)]} C-D {ov(C)-ov(D):.2f} F-C {ov(F)-ov(C):.2f} D-E3 {ov(D)-ov(E):.2f} D-EN {ov(D)-ov(EN):.2f}")
Q=os.path.join(HERE,'../../data/results/')
for n in ('barc_s1','barc','barc_s4','barc_parts','frame','frame3'):
    for q in list(csv.reader(open(Q+f'h1_{n}.csv')))[1:]: print(*q)
for n in ('barc','frame','barc_parts','frame3','barc_s1','barc_s4'):
    for q in list(csv.reader(open(Q+f'sweep_{n}.csv')))[1:]: 
        if q[1]=='matched': print(*q)
P=list(csv.reader(open(Q+'paired.csv')))[1:]
for q in P:
    if q[3] in('D less E3','D less EN') and q[2]!='all': print(*q)
