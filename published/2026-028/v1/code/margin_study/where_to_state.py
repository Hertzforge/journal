"""Where to state the margin: on the controls, on interior gauges, or on predicted stress.

The margin asked is m = 3 dB over the field at 95 percent of the stress points. Each rule picks one
number, the dB put on the whole matrix. Scored on the true stress. Uniform scaling moves every
level by that number, so the arithmetic is exact once the test with no margin is known.
  controls         m
  interior gauges  m less the 5th percentile of the rms error at 12 gauges that are not controls
  model stress     m less the 5th percentile of the stress error predicted by models whose
                   natural frequencies are off by sd 0, 1, 2 or 5 percent and damping by a factor
                   of log sd 0.2 (0 for the exact model); the field model is given the true forces

python where_to_state.py barc|frame WORK [BENCHMARK_REPOSITORY]

Copyright 2026 Kevin Cross. MIT license."""
import sys, json
import numpy as np
from margin_lib import *

model, work = sys.argv[1:3]
rms = lambda x: x.sum(0); m = 3.0; out = []
for seed in range(20 if model == 'barc' else 10):
    case = barc_case(work, seed) if model == 'barc' else frame_case(sys.argv[3], seed)
    f, field = case['f'], case['field']; af, sf = field.responses(f, case['sf']); held = case['held']
    rng = np.random.default_rng(5000 + seed)
    draw = lambda n, sd: (1 + rng.normal(0, sd, n), np.exp(rng.normal(0, 0.2 if sd else 0.0, n)))
    est = {}
    for sd in (0.0, 0.01, 0.02, 0.05):
        est[sd] = field.changed(*draw(len(field.fn), sd)), draw(len(case['lab'].fn), sd)
    for lay in ('square', 'over'):
        L = lab_of(case, lay); c = case['controls'][lay]
        g = through(field.frf(f, c), case['sf'])
        for method in ('pseudo_inverse', 'tikhonov'):
            a, s = L.responses(f, estimate_drives(L.frf(f, c), g, method))
            e = db(rms(s), rms(sf)); ea = db(rms(a[:, held]), rms(af[:, held]))
            rule = {'controls': m, 'interior gauges': m - np.percentile(ea, 5)}
            for sd, (fm, lm) in est.items():
                L1 = L.changed(*lm); _, s1 = L1.responses(f, estimate_drives(L1.frf(f, c), g, method))
                rule[f'model stress, {100 * sd:g} percent'] = m - np.percentile(
                    db(rms(s1), rms(fm.responses(f, case['sf'])[1])), 5)
            for name, x in rule.items():
                t = e + x
                out.append(dict(seed=seed, test=lay, method=method, rule=name, scale_db=float(x),
                                p5=float(np.percentile(t, 5)), mean=float(t.mean()), p95=float(np.percentile(t, 95)),
                                under_field=float((t < 0).mean()), under_margin=float((t < m).mean())))
    print(model, seed, flush=True)
json.dump(out, open(f'{work}/state_{model}.json', 'w'))
