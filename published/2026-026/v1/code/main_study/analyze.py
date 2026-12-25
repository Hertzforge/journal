"""Tables and verdicts from the run files.  python analyze.py RUN_DIR BOUNDARY_RESULTS_DIR

The unit is the draw (box) or the structure (frames): its value is the mean over field inputs and
layouts. Intervals are 90 percent, 10,000 bootstrap resamples of the units, seed 20261223.
"""
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

import common as c

run, res = Path(sys.argv[1]), Path(sys.argv[2])
CAND = ['zero', 'buzz', 'indep', 'min_drive']
HELD = [e for e in c.ESTIMATES if e != 'plain']
PATH = list(c.LEVELS)
TRIAL = ['family', 'level', 'field', 'unit', 'nc', 'ns', 'est', 'held']
SCORE = {'third octaves': 'to', 'whole band': 'wb'}
GAUGE = {'to': '_to', 'wb': '_wb'}
bnd = pd.concat([pd.read_csv(res / 'boundary_box.csv'), pd.read_csv(res / 'boundary_frames.csv')])
SHIFT = bnd.groupby(['family', 'level'])['shift'].mean()
pd.set_option('display.width', 250)


def show(name, t, index=False, digits=5):
    t.to_csv(res / f'{name}.csv', index=index, float_format=f'%.{digits}g')
    print(f'\n== {name}\n' + t.round(3).to_string(index=index))


def boot(x):
    x = np.asarray(x, float)
    m = np.random.default_rng(20261223).choice(x, (10000, x.size)).mean(1)
    return x.mean(), np.quantile(m, .05), np.quantile(m, .95)


def main_rows(d):
    """The primary set: held for the four estimates, the plain inverse as it is."""
    return d[(d.held == 1) | (d.est == 'plain')]


def paired(d, a, b, value):
    """Mean over units of value(a) - value(b), with its interval, per family, level and estimate."""
    w = d[d.fill.isin([a, b])].groupby(['family', 'level', 'est', 'unit', 'fill'])[value].mean().unstack('fill')
    out = []
    for (fam, lev, est), x in (w[a] - w[b]).groupby(['family', 'level', 'est']):
        m, lo, hi = boot(x)
        out.append(dict(family=fam, level=lev, shift=SHIFT[fam, lev], est=est, units=len(x), mean=m, low=lo,
                        high=hi, units_a_lower=int((x < 0).sum())))
    return pd.DataFrame(out).sort_values(['family', 'est', 'level'], key=lambda s: s.map(order) if s.name == 'level' else s)


order = {l: i for i, l in enumerate([*PATH, *c.EXTRA_BOX, *c.EXTRA_FRAME])}


def crossing(t):
    """Last upward crossing of zero by the upper end of the interval of buzz minus zero, along the path."""
    t = t[t.level.isin(PATH)].sort_values('shift')
    x, up = t['shift'].to_numpy(), t.high.to_numpy()
    if up[-1] < 0:
        return np.inf
    k = len(up) - 1
    while k > 0 and up[k - 1] >= 0:
        k -= 1
    return 0.0 if k == 0 else x[k - 1] + (x[k] - x[k - 1]) * -up[k - 1] / (up[k] - up[k - 1])


def spearman_signed(dx, dy):
    x, y = np.r_[dx, -dx], np.r_[dy, -dy]
    return np.corrcoef(rankdata(x), rankdata(y))[0, 1]


def picks(w_err, w_gauge, tol=0.5):
    best = w_err.min(axis=1).to_numpy()
    got = w_err.to_numpy()[np.arange(len(w_err)), w_gauge.to_numpy().argmin(1)]
    return pd.DataFrame(dict(ok=got <= best + tol, loss=got - best), index=w_err.index)


def main():
    d = pd.concat([pd.read_csv(run / 'box.csv'), pd.read_csv(run / 'frame.csv')], ignore_index=True)
    m = main_rows(d)
    V = {}
    print(d.groupby('family').agg(units=('unit', 'nunique'), rows=('unit', 'size')))

    # every fill, every estimate, every level
    u = m.groupby(['family', 'level', 'est', 'fill', 'unit'])[
        ['to', 'to_all', 'to_worst', 'to_bias', 'wb', 'wb_all', 'wb_worst', 'wb_bias', 'acc_to', 'acc_wb', 'ctrl',
         'ctrl_worst']].mean()
    med = u.groupby(['family', 'level', 'est', 'fill']).median().reset_index()
    med.insert(2, 'shift', [SHIFT[a, b] for a, b in zip(med.family, med.level)])
    med = med.sort_values(['family', 'level', 'est'], key=lambda s: s.map(order) if s.name == 'level' else s)
    show('T1_errors', med)
    a = d[(d.held == 0) & (d.est != 'plain')].groupby(['family', 'level', 'est', 'fill', 'unit'])[['to', 'wb', 'ctrl', 'ctrl_mean']]
    show('T1b_errors_without_gain', a.mean().groupby(['family', 'level', 'est', 'fill']).median().reset_index())
    k = m[(m.fill == 'zero') & (m.est == 'plain')].groupby(['family', 'level', 'nc'])[
        ['cond', 'cond90', 'cut100', 'cut1000', 'unmet001', 'unmet1']].median().reset_index()
    show('T2_condition', k)
    p = m.pivot_table(index=TRIAL, columns='fill', values='power')
    p = p.sub(p.min_drive, axis=0).groupby(['family', 'level', 'est']).median().reset_index()
    show('T3_power_over_minimum', p)

    # H1 and H2 material: buzz minus zero, and the other fills against zero
    P = {n: paired(m, 'buzz', 'zero', v) for n, v in SCORE.items()}
    for n, v in SCORE.items():
        show(f'T4_buzz_minus_zero_{v}', P[n])
    show('T4b_other_fills_minus_zero', pd.concat([paired(m, a, 'zero', v).assign(fill=a, score=n) for n, v in SCORE.items()
                                                  for a in ('indep', 'min_drive', 'field')]))
    show('T4c_buzz_minus_field', pd.concat([paired(m, 'buzz', 'field', v).assign(score=n) for n, v in SCORE.items()]))
    show('T4h_exploratory_among_fills', pd.concat([paired(m, a, b, v).assign(a=a, b=b, score=n) for n, v in SCORE.items()
                                                   for a, b in (('min_drive', 'buzz'), ('indep', 'buzz'))]))
    show('T4d_by_layout', pd.concat([paired(m[m.nc == nc], 'buzz', 'zero', v).assign(nc=nc, score=n)
                                     for nc in (6, 12) for n, v in SCORE.items()]))
    show('T4e_by_input', pd.concat([paired(m[m.field == k], 'buzz', 'zero', v).assign(field=k, score=n)
                                    for k in m.field.unique() for n, v in SCORE.items()]))
    show('T4f_other_measures', pd.concat([paired(m, 'buzz', 'zero', v).assign(measure=v) for v in
                                          ('to_all', 'to_worst', 'wb_all', 'wb_worst', 'acc_to', 'acc_wb')]))
    show('T4g_without_gain', pd.concat([paired(d[(d.held == 0) & (d.est != 'plain')], 'buzz', 'zero', v).assign(score=n)
                                        for n, v in SCORE.items()]))
    V['H1'], V['H2'], cross = {}, {}, {}
    for n, t in P.items():
        z = t[(t.level == 'L0') & t.est.isin(HELD)]
        ok = (-z['mean'] >= 0.3) & (z.high < 0)
        V['H1'][n] = dict(verdict='holds' if ok.all() else 'refuted',
                          cells={f'{r.family} {r.est}': [round(-r['mean'], 3), round(-r.high, 3), round(-r.low, 3)]
                                 for _, r in z.iterrows()})
        cross[n] = {f: {e: float(crossing(t[(t.family == f) & (t.est == e)])) for e in HELD} for f in ('box', 'frame')}
        fam = {}
        for f, x in cross[n].items():
            v = np.array(list(x.values()))
            seen = np.isfinite(v)
            if not seen.any():
                fam[f] = 'no crossing to 20 percent'
            else:
                lo, hi = v.min(), min(v.max(), 20.0)
                fam[f] = dict(least=lo, most=v.max(), ratio_at_least=(hi / lo if lo > 0 else np.inf))
        bad = [f for f, x in fam.items() if isinstance(x, dict) and x['ratio_at_least'] >= 2]
        none = all(isinstance(x, str) for x in fam.values())
        # a crossing at some estimates only: the ratio is known no better than 'at least', so neither is shown
        open_ended = [f for f, x in cross[n].items() if len({np.isfinite(v) for v in x.values()}) == 2]
        V['H2'][n] = dict(crossing=cross[n], families=fam,
                          verdict='refuted' if bad or none else 'not supported' if open_ended else 'holds')
        both = {e: (cross[n]['box'][e], cross[n]['frame'][e]) for e in HELD}
        r = {e: max(x) / min(x) if min(x) > 0 else np.inf for e, x in both.items() if np.isfinite(x).all()}
        V.setdefault('H3', {})[n] = dict(ratios=r, verdict='not supported' if not r else
                                         ('holds' if len(r) == len(HELD) and max(r.values()) < 2 else 'refuted'))
        # H4
        q = med[med.est.isin(HELD) & med.level.isin(PATH)]
        low = q.groupby('level')[SCORE[n]].min().reindex(PATH)
        past = [l for i, l in enumerate(PATH) if (low.iloc[i:] >= 3).all()]
        fe = q[(q.fill == 'field') & (q.level == 'L20')].groupby('family')[SCORE[n]].agg(['min', 'max'])
        lf = q.groupby(['family', 'level'])[SCORE[n]].min().unstack().reindex(columns=PATH)
        V['H4'] = V.get('H4', {})
        V['H4'][n] = dict(least_median_by_level=lf.round(3).to_dict('index'), field_at_L20=fe.round(3).to_dict('index'),
                          smallest_level=past[0] if past else None,
                          verdict='holds' if past else 'refuted' if (fe['max'] < 3).all() else 'not supported')

    # H5
    rows = []
    h = m[m.est.isin(HELD)]
    for n, v in SCORE.items():
        for who, fills in (('four candidates', CAND), ('with the field', [*CAND, 'field'])):
            e = h[h.fill.isin(fills)].pivot_table(index=TRIAL, columns='fill', values=v)[fills]
            choose = {f'{g} gauges': f'g{g}{GAUGE[v]}' for g in c.GAUGES}
            choose |= {f'{g} random gauges': f'r{g}{GAUGE[v]}' for g in c.GAUGES}
            for name, col in choose.items():
                got = picks(e, h[h.fill.isin(fills)].pivot_table(index=TRIAL, columns='fill', values=col)[fills])
                rows.append(got.assign(rule=name, score=n, among=who))
            for f in fills:                     # always the same fill, for comparison
                x = pd.DataFrame(dict(ok=e[f] <= e.min(axis=1) + .5, loss=e[f] - e.min(axis=1)))
                rows.append(x.assign(rule=f'always {f}', score=n, among=who))
    q = pd.concat(rows)
    by = ['score', 'among', 'rule', 'family', 'level']
    uu = q.groupby([*by, 'unit'])[['ok', 'loss']].mean()
    t = pd.DataFrame([dict(zip(by, key), **dict(zip(('share', 'low', 'high'), boot(x.ok))), loss=x.loss.mean())
                      for key, x in uu.groupby(by)])
    cell = q.groupby([*by, 'est', 'nc']).ok.mean().groupby(by).min().rename('least_cell').reset_index()
    t = t.merge(cell, on=by)
    t = t.sort_values(by, key=lambda s: s.map(order) if s.name == 'level' else s)
    show('T5_gauge_choice', t)
    V['H5'] = {}
    for n in SCORE:
        z = t[(t.score == n) & (t.among == 'four candidates') & t.level.isin(PATH)]
        g = {r: x.set_index(['family', 'level']).share for r, x in z.groupby('rule')}
        V['H5'][n] = dict(verdict='holds' if (g['2 gauges'] >= .8).all() else 'refuted',
                          least_share={r: [round(x.min(), 3), ' '.join(x.idxmin())] for r, x in g.items()})

    # H6
    pw, rows, rk = h.pivot_table(index=TRIAL, columns='fill', values='power'), [], []
    share = (pw.buzz < pw.zero).groupby(['family', 'level']).mean()
    gapdb = (pw.buzz - pw.zero).groupby(['family', 'level']).median()
    V['H6'] = {}
    for n, v in SCORE.items():
        e = h.pivot_table(index=TRIAL, columns='fill', values=v)
        for fam in ('box', 'frame'):
            for est in (*HELD, 'all'):
                for lev in (*PATH, 'path'):
                    s = (pw.index.get_level_values('family') == fam)
                    s &= True if est == 'all' else pw.index.get_level_values('est') == est
                    s &= pw.index.get_level_values('level').isin(PATH if lev == 'path' else [lev])
                    dx = {k: (pw[k[0]] - pw[k[1]])[s].to_numpy() for k in combinations(CAND, 2)}
                    dy = {k: (e[k[0]] - e[k[1]])[s].to_numpy() for k in combinations(CAND, 2)}
                    X, Y = np.concatenate(list(dx.values())), np.concatenate(list(dy.values()))
                    rk.append(dict(score=n, family=fam, est=est, level=lev, rho=spearman_signed(X, Y),
                                   sign_agrees=np.mean(np.sign(X) == np.sign(Y)),
                                   rho_buzz_zero=np.corrcoef(rankdata(dx['zero', 'buzz']), rankdata(dy['zero', 'buzz']))[0, 1]))
        z = pd.DataFrame(rk)
        r = z[(z.score == n) & (z.est == 'all') & (z.level == 'path')].set_index('family').rho
        V['H6'][n] = dict(least_share_buzz_less=float(share.unstack()[PATH].min().min()), rho=r.round(3).to_dict(),
                          verdict='holds' if (share.unstack()[PATH] >= .9).all().all() and (r >= .5).all() else 'refuted')
    show('T6_power_rank', pd.DataFrame(rk))
    show('T6b_buzz_less_power', pd.DataFrame(dict(share=share, median_dB=gapdb)).reset_index())

    # identification error
    if (run / 'box_noise.csv').exists() and (run / 'frame_noise.csv').exists():
        z = pd.concat([pd.read_csv(run / 'box_noise.csv'), pd.read_csv(run / 'frame_noise.csv')])
        same = m[(m.family == 'box') | m.unit.isin(z[z.family == 'frame'].unit.unique())]
        t = pd.concat([paired(x, 'buzz', 'zero', v).assign(H=k, score=n) for k, x in (('exact', same), ('3 percent', z))
                       for n, v in SCORE.items()])
        show('T7_identification_error', t)
        x = pd.concat([x.groupby(['family', 'level', 'est', 'fill', 'unit'])[['to', 'wb']].mean()
                       .groupby(['family', 'level', 'est', 'fill']).median().assign(H=k)
                       for k, x in (('exact', same), ('3 percent', z))])
        show('T7b_identification_errors', x.reset_index())

    # stress error by third-octave band (reported; no hypothesis rests on it)
    b = [f'b{i:02d}' for i in range(20)]
    w = m.groupby(['family', 'level', 'est', 'fill', 'unit'])[b].mean()
    w = (w.xs('buzz', level='fill') - w.xs('zero', level='fill')).groupby(['family', 'level', 'est']).mean()
    w.columns = [f'{lo:.0f}-{hi:.0f}' for lo, hi in zip(c.THIRDS[:-1], c.THIRDS[1:])]
    show('T8_exploratory_buzz_minus_zero_by_band', w.reset_index(), digits=4)
    (res / 'verdicts.json').write_text(json.dumps(V, indent=1, default=float))
    print(json.dumps(V, indent=1, default=float))


if __name__ == '__main__':
    main()
