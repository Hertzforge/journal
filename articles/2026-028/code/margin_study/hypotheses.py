"""The counts the hypotheses are judged on. python hypotheses.py WORK > RESULTS/hypotheses.json

Copyright 2026 Kevin Cross. MIT license."""
import sys, json, glob
import statistics as st
W = sys.argv[1]; out = {}
for m in ('barc', 'frame'):
    D = [json.load(open(p)) for p in sorted(glob.glob(f'{W}/{m}_??.json'))]; o = out[m] = {}
    way = [[r for r in d['rows'] if r['kind'] == 'way'] for d in D]; asked = lambda r: float(r['m'])
    off = lambda r, q: max(abs(r[q][k] - asked(r)) for k in ('min', 'max'))
    allr = [r for x in way for r in x]
    o['trials'] = len(D)
    o['H1 uniform, largest error in rms stress, dB'] = max(off(r, 'stress') for r in allr if r['way'] == 'uniform')
    o['H1 uniform, largest error at one line, dB, own and over'] = max(off(r, 'stress_line') for r in allr if r['way'] == 'uniform' and r['test'] != 'square')
    o['H1 uniform, largest error at one line, dB, square'] = max(off(r, 'stress_line') for r in allr if r['way'] == 'uniform' and r['test'] == 'square')
    near = min(((off(r, 'stress'), r['test'], r['method'], r['way'], asked(r)) for r in allr if r['way'] != 'uniform' and r['method'] != 'iterative_tikhonov'))
    o['H1 the other way nearest to exact, largest error over points, dB'] = near
    for t, me in (('own', 'pseudo_inverse'), ('own', 'tikhonov'), ('square', 'pseudo_inverse'), ('square', 'tikhonov'), ('over', 'pseudo_inverse'), ('over', 'tikhonov'), ('over', 'iterative_tikhonov')):
        for w in ('axis', 'unequal'):
            for mg in (3.0, 6.0):
                R = [r for r in allr if r['test'] == t and r['method'] == me and r['way'].startswith(w) and 'independent' not in r['way'] and asked(r) == mg]
                o[f'H2 {t}, {me}, {w}, {mg:g} dB'] = dict(cases=len(R), points_fall_mean=st.mean(r['stress']['below0'] for r in R), cases_over_1_percent=sum(r['stress']['below0'] > .01 for r in R),
                    third_octaves_fall_mean=st.mean(r['stress_band']['below0'] for r in R), lines_fall_mean=st.mean(r['stress_line']['below0'] for r in R),
                    lowest_rms_change=min(r['stress']['min'] for r in R), lowest_line_change=min(r['stress_line']['min'] for r in R))
json.dump(out, sys.stdout, indent=1)
