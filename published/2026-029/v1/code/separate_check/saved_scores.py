"""The separate check: further readings from the study's saved scores. SIMULATED."""
import numpy as np
from scipy.stats import spearmanr
from analyze import Table, needed, NAMES
t=Table(); c=t.c
ratio=c['channels']/c['fit1.5']; np.set_printoptions(precision=3,suppress=True,linewidth=170)
P=('narrow','octave')
def r(ok,good): return (len(ok),100*(ok&~good).sum()/max(ok.sum(),1),100*(~ok&good).sum()/max(good.sum(),1),100*ok.mean())
print('A. count rule: n, false pass %, false fail %, passes %')
for lays in (('ei','stress'),('random',),('ei',)):
  for who in ('barc','frame0','frame1','frame2',('frame0','frame1','frame2')):
    for cond in ('medium',):
      at=t.where(who,cond,lays,fit='f1.5',partition=P)&(t.k[:,3]>=3)
      for m in (1.0,1.1,1.25,1.4,1.5,1.6,1.75,2.0):
        print(lays,who,m,'level %d %.1f %.1f %.1f'%r(ratio[at]>=m,c['level'][at]<=3),'stress %d %.1f %.1f %.1f'%r(ratio[at]>=m,c['stress'][at]<=3))
      print(lays,who,'virtual level %d %.1f %.1f %.1f'%r(c['virtual_level'][at]<=3,c['level'][at]<=3))
print('A2. false pass by slice of ratio, designed, medium')
for who in ('barc',('frame0','frame1','frame2')):
  at=t.where(who,'medium',('ei','stress'),fit='f1.5',partition=P)&(t.k[:,3]>=3)
  for lo,hi in ((.75,1),(1,1.1),(1.1,1.25),(1.25,1.4),(1.4,1.5),(1.5,1.6),(1.6,1.75),(1.75,2),(2,3)):
    a=at&(ratio>=lo)&(ratio<hi); cells=len({(s,l,n,b) for s,l,n,b in zip(t.s[a],t.k[a,2],t.k[a,3],t.k[a,6])})
    print(who,lo,hi,a.sum(),'cells',cells,'bad %.1f'%(100*(c['level'][a]>3).mean()))
print('B. virtual by condition (rehearsed medium): false pass/fail level, stress')
for cond in ('small','medium','large'):
  for who in ('barc','frame0','frame1','frame2'):
    at=t.where(who,cond,('ei','stress'),fit='f1.5',partition=P)&(t.k[:,3]>=3)
    print(cond,who,'level %d %.1f %.1f %.1f'%r(c['virtual_level'][at]<=3,c['level'][at]<=3),'stress %d %.1f %.1f %.1f'%r(c['virtual_stress'][at]<=3,c['stress'][at]<=3))
print('C. every-gauge rule')
for cond in ('exact','medium','large'):
  for lays in (('ei','stress','random'),('ei','stress')):
    for who in ('barc',('frame0','frame1','frame2')):
      at=t.where(who,cond,lays,fit='f1.5',partition='narrow')&(t.k[:,3]>=3)&~np.isnan(c['loo_line_worst'])
      ok=c['loo_line_worst'][at]<=3
      print(cond,lays,who,'vs level',np.round(r(ok,c['level'][at]<=3),1),'vs line error',np.round(r(ok,c['line'][at]<=3),1),'share good level %.2f line %.2f'%((c['level'][at]<=3).mean(),(c['line'][at]<=3).mean()))
      for lim in (4,6,10): print('   limit',lim,np.round(r(c['loo_line_worst'][at]<=lim,c['level'][at]<=3),1))
      a2=np.flatnonzero(at)[(ratio[at]>=1.5)&(c['level'][at]<=3)]
      if len(a2): print('   ratio>=1.5 and good: n',len(a2),'rule fails %.1f'%(100*(c['loo_line_worst'][a2]>3).mean()),'worst gauge p10/50/90',np.percentile(c['loo_line_worst'][a2],[10,50,90]),'rms gauge p50',np.median(c['loo_line'][a2]), 'true line p50',np.median(c['line'][a2]))
print('D. predictors')
pred=('inside','fit1.0','fit1.5','fit2.0','rank99','cumulative')
X={p:np.array([m[p] for i in t.meta for m in t.meta[i]],float) for p in pred}
S=np.repeat(range(4),16)
print('between predictors',{(a,b):round(spearmanr(X[a],X[b])[0],3) for a in pred for b in pred if a<b})
rng=np.random.default_rng(1)
for fit in ('f1.0','f1.5','f2.0','prior'):
  nd=np.concatenate([needed(t,n,'medium','ei',fit) for n in NAMES]); fin=np.isfinite(nd); rk=np.where(fin,nd,1e9)
  print(fit,'met',fin.sum(),{p:round(spearmanr(X[p],rk)[0],3) for p in pred},{p:np.round(np.percentile(nd[fin]/X[p][fin],[10,50,90]),2).tolist() for p in ('fit1.0','fit1.5','fit2.0')})
  if fit=='f1.5':
    for s in range(4): print('  within',NAMES[s],{p:round(spearmanr(X[p][S==s],rk[S==s])[0],3) for p in pred},'met',fin[S==s].sum())
    d=[];e=[]
    for _ in range(4000):
      i=rng.integers(64,size=64); f=lambda p: spearmanr(X[p][i],rk[i])[0]
      a=f('cumulative'); d.append(a-f('inside')); e.append(a-f('fit1.5'))
    print('  bootstrap bands: cum-inside 5/50/95',np.percentile(d,[5,50,95]),'cum-fit1.5',np.percentile(e,[5,50,95]))
    print('  unmet: ',[(NAMES[S[i]],int(X['fit1.5'][i]),round(90/X['fit1.5'][i],2)) for i in np.flatnonzero(~fin)])
    for part in ('narrow','octave','wide'):
      q=np.array([m['partition']==part for i in t.meta for m in t.meta[i]]); print('  ',part,{p:round(spearmanr(X[p][q],rk[q])[0],3) for p in pred})
print('E. H2 bands reaching 4x at 90 channels',{NAMES[i]:[(m['partition'],m['low'],m['high'],m['fit1.5']) for m in t.meta[i] if 90>=4*m['fit1.5']] for i in t.meta if i})
print('F. uniaxial vs triaxial paired by flight-band, median level difference tri-uni, share good')
for n in NAMES:
  for k in (4,8,12,16,24):
    a=t.where(n,'medium','ei',count=[k],fit='f1.5',partition='narrow'); b=t.where(n,'uni_channels','ei',count=[k],fit='f1.5',partition='narrow')
    print(n,3*k,'median diff %.2f'%np.median(c['level'][a]-c['level'][b]),'good tri %.0f uni %.0f'%(100*(c['level'][a]<=3).mean(),100*(c['level'][b]<=3).mean()),'stress good tri %.0f uni %.0f'%(100*(c['stress'][a]<=3).mean(),100*(c['stress'][b]<=3).mean()))
