"""The margin experiments. One JSON of rows per trial. SIMULATED.

python run_trials.py barc WORK SEED                       (the box model, seeds 0 to 19)
python run_trials.py frame WORK SEED BENCHMARK_REPOSITORY   (the frames, structures 0 to 9)

Copyright 2026 Kevin Cross. MIT license."""
import sys, json, time
import numpy as np
from margin_lib import *
from hertzforge.core.reference_matrix import RecordMatrix, derive_annex

model, work, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
t0 = time.time()
case = barc_case(work, seed) if model == 'barc' else frame_case(sys.argv[4], seed)
f, field, rng = case['f'], case['field'], case['rng']
inn, axis = case['interior'], case['axis']
a_f, s_f = field.responses(f, case['sf'])
rms = lambda x: x.sum(0)
rows, info = [], dict(model=model, seed=seed, lines=len(f), points=s_f.shape[1], interior=len(inn))
hot = rms(s_f) >= np.percentile(rms(s_f), 90)
b3 = [np.flatnonzero((f >= c / 2 ** (1 / 6)) & (f < c * 2 ** (1 / 6))) for c in 1000 * 2.0 ** (np.arange(-9, 4) / 3)]
b3 = [b for b in b3 if len(b) >= 10]


def compare(a1, s1, a0, s0):
    """Change from test 0 to test 1."""
    x = db(rms(s1), rms(s0))
    return dict(stress=pct(x), stress_hot=pct(x[hot]), stress_line=pct(db(s1, s0)),
                stress_band=pct(np.array([db(s1[b].sum(0), s0[b].sum(0)) for b in b3])),
                acc=pct(db(rms(a1[:, inn]), rms(a0[:, inn]))), acc_line=pct(db(a1[:, inn], a0[:, inn])))


own, own_sf = own_of(case)
tests = [('own', 'over', own, 'pseudo_inverse'), ('own', 'over', own, 'tikhonov')]
for lay in ('square', 'over'):
    L = lab_of(case, lay)
    tests += [(lay, lay, L, m) for m in ('pseudo_inverse', 'tikhonov') + (('iterative_tikhonov',) if lay == 'over' else ())]
kept = {}
for name, lay, side, method in tests:
    c = case['controls'][lay]
    h = side.frf(f, c); src, src_sf = (own, own_sf) if name == 'own' else (field, case['sf'])
    g = through(src.frf(f, c), src_sf)
    if name == 'own' and method == 'pseudo_inverse':
        info['own_reference_check_db'] = float(np.abs(db(diag(through(h, estimate_drives(h, g, method))), diag(g))).max())
    s = np.linalg.svd(h, compute_uv=False); info[f'condition_median_{name}'] = float(np.median(s[:, 0] / s[:, -1]))
    sv0 = estimate_drives(h, g, method); a0, s0 = side.responses(f, sv0)
    ctl0 = diag(through(h, sv0))
    base = dict(test=name, method=method)
    af0, sf0 = (a_f, s_f) if name != 'own' else src.responses(f, src_sf)
    rows.append(dict(base, kind='mismatch', way='none', m=0, **compare(a0, s0, af0, sf0),
                     control_line=pct(db(ctl0, diag(g)))))
    kept[name, method] = (c, g, h, side, sv0, a0, s0)
    for m in (3.0, 6.0):
        for way, g1 in ways(g, axis[c], m, np.random.default_rng(seed)).items():
            if method != 'pseudo_inverse' and not way.startswith(('uniform', 'axis', 'unequal', 'levels only')):
                continue
            sv = estimate_drives(h, g1, method); a1, s1 = side.responses(f, sv)
            r = dict(base, kind='way', way=way, m=m, **compare(a1, s1, a0, s0),
                     control=pct(db(rms(diag(through(h, sv))), rms(ctl0))))
            if method == 'pseudo_inverse':
                lo, hi = interval(sv0, sv); x = db(s1, s0); y = db(a1, a0)
                r['bound_low'], r['bound_high'] = pct(lo), pct(hi)
                r['outside_bound'] = float(max((lo[:, None] - np.c_[x, y]).max(), (np.c_[x, y] - hi[:, None]).max()))
            rows.append(r)
print('ways', f'{time.time() - t0:.0f} s', flush=True)

# --- control error that differs between the two tests: smooth channel errors, 1 dB sd
c, g, h, side, sv0, a0, s0 = kept['over', 'pseudo_inverse']
for m in (3.0, 6.0):
    e0, e1 = (10 ** (smooth(rng, f, len(c), 1.0) / 20) for _ in range(2))
    b = side.responses(f, estimate_drives(h, cong(g, e0), 'pseudo_inverse'))
    t = side.responses(f, estimate_drives(h, cong(g, e1) * 10 ** (m / 10), 'pseudo_inverse'))
    rows.append(dict(kind='control error', test='over', method='pseudo_inverse', way='uniform', m=m, **compare(*t, *b)))

# --- a structure that changes with level: benchmark tier sizes, every mode alike
for tier, d, gain in (('realistic', 0.01, 1.5), ('strong', 0.03, 3.0)):
    for name, meth in (('own', 'pseudo_inverse'), ('over', 'pseudo_inverse')):
        c, g, h, side, sv0, a0, s0 = kept[name, meth]
        for m in (3.0, 6.0):
            r = 10 ** (m / 20); ff = (1 - d * r) / (1 - d); zf = (1 + (gain - 1) * r) / gain
            up = side.changed(ff, zf); a = 10 ** (m / 10)
            for how, sv in (('reference held', estimate_drives(up.frf(f, c), a * g, meth)), ('drives raised', a * sv0)):
                rows.append(dict(kind='changes with level', tier=tier, how=how, test=name, method=meth, way='uniform',
                                 m=m, **compare(*up.responses(f, sv), a0, s0)))

# --- the annex and its cap: five records whose drives' levels differ by 2 dB sd
for name in ('own', 'over'):
    c, g, h, side, *_ = kept[name, 'pseudo_inverse']
    src, src_sf = (own, own_sf) if name == 'own' else (field, case['sf'])
    recs = [cong(src_sf, 10 ** (smooth(rng, f, src_sf.shape[1], 2.0) / 20)) for _ in range(5)]
    r_f = np.array([rms(src.responses(f, s)[1]) for s in recs]).max(0)
    gk = [through(src.frf(f, c), s) for s in recs]
    rm = [RecordMatrix(f, x, tuple(f'c{i}' for i in range(len(c))), 400, 1.0) for x in gk]
    ref = {}
    for ratio in (1.0, 10.0, 60.0):
        for m in (0.0, 3.0, 6.0):
            for cap in (True, False):
                out = derive_annex(rm, exponent=7.0, service_seconds=3600.0, test_seconds=3600.0 / ratio, margin_db=m,
                                   accept_above_cap='' if cap else 'to compare', coherence_confidence=None)
                sv = estimate_drives(h, out.matrix, 'pseudo_inverse'); ref[ratio, m, cap] = (sv, side.responses(f, sv))
                if (ratio, m) == (1.0, 0.0):
                    base_lev = diag(out.matrix)                     # the average's own levels
                    continue
                asked = m + 10 * np.log10(ratio ** (2 / 7)); lev = diag(out.matrix); lev0 = base_lev
                got = db(lev, lev0)
                row = dict(kind='annex cap', test=name, method='pseudo_inverse', way='cap' if cap else 'no cap', ratio=ratio,
                           m=m, asked=asked, **compare(*ref[ratio, m, cap][1], *ref[1.0, 0.0, True][1]),
                           lines_held=float((got < asked - 1e-6).mean()), control_gain=pct(got),
                           stress_over_highest_record=pct(db(rms(ref[ratio, m, cap][1][1]), r_f)))
                rows.append(row)
json.dump(dict(info=info, rows=rows), open(f'{work}/{model}_{seed:02d}.json', 'w'))
