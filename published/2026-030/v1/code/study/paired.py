"""Candidates compared on the same events and the same pulse-set numbers only (a set not made for one is dropped for both).
Writes results/paired.csv. The interval resamples EVENTS (4000 draws, seed 9), so it speaks for these structures only."""
import csv, glob, os
import numpy as np
from q5lib import WORK
HERE = os.environ.get('Q5_OUT', 'out'); os.makedirs(f'{HERE}/results', exist_ok=True); rows = []
JOBS = (('e2', '_own', (('C1', 'C0'), ('C1b', 'C0'), ('C6', 'C0'), ('C5', 'C0'), ('C2r', 'C0q'), ('C2s', 'C0q'), ('C2', 'C0'), ('C2', 'C0q'), ('C3', 'C0q'), ('C0', 'floor'), ('C2', 'floor'))),
        ('e2', '_matched', (('C2', 'C0q'), ('C2', 'floor'))),
        ('x2', '', (('C2', 'C0'), ('C2d', 'C0d'), ('C2dq', 'C0dq'), ('C2dq', 'C0'), ('C2d', 'C2'), ('C2q', 'C2'), ('C2dq', 'floordq'))))
for run, tail, pairs in JOBS:
    for name in ('A', 'B0', 'B1'):
        files = [np.load(f, allow_pickle=True) for f in sorted(glob.glob(f'{WORK}/{run}_{name}_*.npz'))]
        for a, b in pairs:
            for part in ('stress', 'acc'):
                ms, n = [], 0
                for f in files:
                    ns = int(f['n_stress']); cut = slice(0, ns) if part == 'stress' else slice(ns, None)
                    ks = [k for k in range(6) if f'{a}_{k}{tail}' in f.files and f'{b}_{k}{tail}' in f.files]
                    if ks: ms.append([np.mean([np.mean(f[f'{c}_{k}{tail}'][cut] ** 2) for k in ks]) for c in (a, b)]); n += len(ks)
                ms = np.array(ms); r = lambda i: np.sqrt(ms[i].mean(0)); pick = np.random.default_rng(9).integers(0, len(ms), (4000, len(ms))); ratio = np.sqrt(ms[pick, 0].mean(1) / ms[pick, 1].mean(1))
                p, q = r(slice(None)); lo, hi = np.percentile(ratio, (2.5, 97.5))
                rows.append(dict(run=run + tail, model=name, output=part, candidate=a, against=b, events=len(ms), sets=n, rms_db=round(p, 2), against_rms_db=round(q, 2), ratio=round(p / q, 2), low95=round(lo, 2), high95=round(hi, 2), events_lower=int((ms[:, 0] < ms[:, 1]).sum())))
with open(f'{HERE}/results/paired.csv', 'w', newline='') as fh: w = csv.DictWriter(fh, rows[0].keys()); w.writeheader(); w.writerows(rows)
for r in rows: print(*r.values(), sep=' | ')
