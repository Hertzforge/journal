"""Gather the trials into small CSV tables. python gather.py WORK RESULTS
Every number is the median over trials of that trial's statistic, with the lowest and highest trial.

Copyright 2026 Kevin Cross. MIT license."""
import sys, json, glob, csv
import numpy as np
work, out = sys.argv[1:3]
fmt = lambda v: f'{v:.6g}'
for model in ('barc', 'frame'):
    T = [json.load(open(p)) for p in sorted(glob.glob(f'{work}/{model}_[0-9][0-9].json'))]
    json.dump([t['info'] for t in T], open(f'{out}/{model}_trials.json', 'w'), indent=1)
    groups = {}
    for t in T:
        for r in t['rows']:
            key = tuple(str(r.get(k, '')) for k in ('kind', 'test', 'method', 'tier', 'how', 'way', 'ratio', 'm', 'asked'))
            groups.setdefault(key, []).append(r)
    with open(f'{out}/{model}_changes.csv', 'w', newline='') as h:
        w = csv.writer(h)
        w.writerow('kind test method tier how way time_ratio margin_db asked_db trials quantity statistic median lowest highest'.split())
        for key, rs in groups.items():
            for q in rs[0]:
                v = rs[0][q]
                if isinstance(v, dict):
                    for s in v:
                        x = np.array([r[q][s] for r in rs]); w.writerow([*key, len(rs), q, s, *map(fmt, (np.median(x), x.min(), x.max()))])
                elif q in ('outside_bound', 'lines_held'):
                    x = np.array([r[q] for r in rs]); w.writerow([*key, len(rs), q, 'value', *map(fmt, (np.median(x), x.min(), x.max()))])
    g = {}
    for r in json.load(open(f'{work}/state_{model}.json')):
        g.setdefault((r['test'], r['method'], r['rule']), []).append(r)
    with open(f'{out}/{model}_where_to_state.csv', 'w', newline='') as h:
        w = csv.writer(h); w.writerow('test method rule trials quantity mean sd lowest highest'.split())
        for key, rs in g.items():
            for q in ('scale_db', 'p5', 'mean', 'p95', 'under_field', 'under_margin'):
                x = np.array([r[q] for r in rs]); w.writerow([*key, len(rs), q, *map(fmt, (x.mean(), x.std(ddof=1), x.min(), x.max()))])
    print(model, len(T), 'trials')
