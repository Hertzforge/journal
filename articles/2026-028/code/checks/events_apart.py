"""Section 6.4: the largest excess of the damage-weighted sum in narrowband damage, for 2 and 4 events free in level and
frequency, against the mean-square limit N^(1 - 2/b). Arithmetic with an optimizer.   Run: python events_apart.py

Copyright 2026 Kevin Cross. MIT license."""
import numpy as np
from scipy.optimize import differential_evolution
b=7.5;p=b/2;db=lambda x:10*np.log10(x)
for E in (2,4):
    def f(x):
        a=np.exp(x[:E]); fr=20*100**x[E:]; c=a*fr**2
        return -20/b*np.log10(c.sum()**.5*a.sum()**(p-.5)/(c**.5*a**(p-.5)).sum())
    r=differential_evolution(f,[(-8,0)]*E+[(0,1)]*E,seed=1,maxiter=500,tol=1e-10); a=np.exp(r.x[:E]); print('sum rule, events',E,'mean-square bound %.2f'%db(E**(1-1/p)),'highest narrowband damage level %.2f dB'%-r.fun,'m0',(a/a.max()).round(3),'Hz',(20*100**r.x[E:]).round())
