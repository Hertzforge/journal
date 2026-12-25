"""Reads results/run_*.json against the four hypotheses as written before the runs, and prints the scores."""
import json
from pathlib import Path
RES = Path(__file__).parent / 'results'
runs = {p.stem[4:]: json.loads(p.read_text()) for p in sorted(RES.glob('run_*.json'))}
row = lambda k, n, N, m, per=1: next((r for r in runs[k]['rows'] if (r['n'], r['N'], r['per_unit'], r['method']) == (n, N, per, m)), None)
pop = lambda k, n, m: next((r for r in runs[k]['population'] if (r['n'], r['method']) == (n, m)), None)
METHODS = ('rebuild', 'rebuild_kept', 'annex_3db', 'average', 'scaled', 'scaled_loaded', 'levels_bound', 'least_trace', 'response_set', 'response_set_wrong_model')
out = {}
for k in runs:
    if k.startswith('synthetic') or not row(k, 6, 10, 'rebuild'):
        continue
    c = lambda m, f='confidence', fam='held_out': row(k, 6, 10, m)['same_path'][fam][f]
    med = lambda m: row(k, 6, 10, m)['same_path']['held_out']['margin_db'][1]
    v = {'H1 rebuild held-out confidence (refuted if >= 0.45)': c('rebuild'),
         'H2 worst held-out quantity, scaled and loaded (refuted if < 0.5)': [c('scaled', 'worst_quantity'), c('scaled_loaded', 'worst_quantity')],
         'H4 confidence: response set, rebuild': [c('response_set'), c('rebuild')],
         'H4 median held-out margin dB: response set, scaled, loaded': [med('response_set'), med('scaled'), med('scaled_loaded')]}
    if pop(k, 12, 'scaled'):
        v['H3 population-known held-out overtest dB, n = 2 then 12 (refuted if rise < 1)'] = {
            m: [pop(k, n, m)['held_out']['margin_db'][1] for n in (2, 12)] for m in ('scaled', 'scaled_loaded')}
    out[k] = v
(RES / 'verdicts.json').write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))


def line(k, r):
    s = r['same_path']; h = s['held_out']; f = r.get('field', {}).get('held_out')
    band = 'na' if h['band_confidence'] is None else f"{h['band_confidence']:.2f}"
    print(f"{k:14s} n{r['n']:2d} N{r['N']:2d}x{r['per_unit']} {r['method']:24s} tr {r['trace_db']:6.2f} eig {r['largest_eigenvalue_db']:6.2f} | ctl {s['controls']['confidence']:.2f} diff {s['differences']['confidence']:.2f} rnd {s['random']['confidence']:.2f} "
          f"held {h['confidence']:.2f} worst {h['worst_quantity']:.2f} band {band} | dB " + ' '.join(f'{x:5.1f}' for x in h['margin_db'])
          + f" | dom {r['dominated']['content_mean']:.2f} c95 {r['dominated']['confidence_95']:.2f}" + (f" | field {f['confidence']:.2f} {f['margin_db'][1]:.1f}" if f else ''))


for k in runs:
    for m in METHODS:
        for n, N, per in ((6, 10, 1), (6, 8, 1), (6, 8, 4)):
            if row(k, n, N, m, per) and (N == 10 or m in ('rebuild', 'scaled_loaded', 'scaled')):
                line(k, row(k, n, N, m, per))
print()
for k in runs:
    for n in (2, 3, 4, 6, 8, 12):
        got = [(m, pop(k, n, m)) for m in ('rebuild', 'annex_3db', 'scaled', 'scaled_loaded', 'levels_bound', 'response_set') if pop(k, n, m)]
        if got:
            print(f'{k:14s} n{n:2d} pop trace/held-out median dB, held-out p5 content: ' + '; '.join(f"{m} {p['trace_db']:.2f}/{p['held_out']['margin_db'][1]:.2f} {p['held_out']['content_p5_p50_p95'][0]:.3f}" for m, p in got))
print()
for k in runs:
    for m in ('rebuild', 'scaled', 'scaled_loaded', 'response_set', 'least_trace'):
        for n in (2, 3, 4, 6, 8, 12):
            got = [row(k, n, N, m) for N in (3, 5, 10, 30)]
            if any(got):
                print(f'{k:14s} {m:14s} n{n:2d} N=3,5,10,30 held conf/median dB/dominated: ' + '; '.join('-' if r is None else f"{r['same_path']['held_out']['confidence']:.2f}/{r['same_path']['held_out']['margin_db'][1]:.1f}/{r['dominated']['content_mean']:.2f}" for r in got))
