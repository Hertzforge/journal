"""Six small tables of the main study, and a check of its leading ones, from ../data alone. Nothing is solved here.

    python tables.py            write the six small tables, then check the study's own tables
    python tables.py --check    check only; write nothing

Reads ../data/main_study/trials.csv.gz (one row for each trial, choice of cross terms, drive estimate
and setting of the gain per line). Writes the tables that the study's own analysis printed but did not
save, and the points of the drive power figure. Then computes again, from the same trials, the study's
tables that the article leans on most, and five statements of the article's text, and stops if any value
differs by more than rounding.
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / 'data' / 'main_study'
PATH = ['L0', 'L1', 'L2', 'L5', 'L10', 'L20']
CAND = ['zero', 'buzz', 'indep', 'min_drive']
TRIAL = ['family', 'level', 'field', 'unit', 'nc', 'ns', 'est', 'held']
SCORE = {'third octaves': 'to', 'whole band': 'wb'}

d = pd.read_csv(DATA / 'trials.csv.gz')
bnd = pd.concat([pd.read_csv(DATA / f'boundary_{k}.csv') for k in ('box', 'frames')])
SHIFT = bnd.groupby(['family', 'level'])['shift'].mean()
held = d[d.held == 1]
path = held[held.level.isin(PATH)]


def wide(t, value):
    return t.pivot_table(index=TRIAL, columns='fill', values=value)


def level(index, name):
    return index.get_level_values(name)


def rank(a):
    return pd.Series(a).rank().to_numpy()


def rho(dx, dy):
    """Rank correlation of signed differences; each pair counts in both directions."""
    x, y = np.r_[dx, -dx], np.r_[dy, -dy]
    return np.corrcoef(rank(x), rank(y))[0, 1]


def pair_rho(power, error, fills):
    pairs = list(combinations(fills, 2))
    return rho(np.concatenate([power[a] - power[b] for a, b in pairs]),
               np.concatenate([error[a] - error[b] for a, b in pairs]))


def by_step(ok, keys, name='share'):
    t = ok.groupby(keys).mean().rename(name).reset_index()
    return t.sort_values(keys, key=lambda s: s.map({v: i for i, v in enumerate([*PATH, 'E3', 'E10', 'E30', 'H10', 'H1000'])})
                         if s.name == 'level' else s, kind='stable')


def pick(error, gauge):
    """True where the choice with the least gauge error is within 0.5 dB of the least stress error."""
    got = error.to_numpy()[np.arange(len(error)), gauge.to_numpy().argmin(1)]
    return pd.Series(got <= error.min(axis=1).to_numpy() + 0.5, index=error.index)


def small_tables():
    out, power = {}, wide(path, 'power')

    # the points of the drive power figure: means over inputs, layouts and the four estimates
    error, rows = wide(path, 'to'), []
    for a, b in (('zero', 'buzz'), ('zero', 'min_drive'), ('indep', 'min_drive')):
        t = pd.DataFrame(dict(power_dB=power[a] - power[b], error_dB=error[a] - error[b]))
        rows.append(t.groupby(['family', 'level', 'unit']).mean().reset_index().assign(a=a, b=b))
    out['power_pairs'] = pd.concat(rows)

    # how often the buzz test needs less drive than zero, and by how much
    rows = []
    for gain, t in d.groupby('held'):
        p = wide(t, 'power')
        x = p.buzz - p.zero
        g = x.groupby(['family', 'level', 'est'])
        rows.append(pd.DataFrame(dict(trials=g.size(), less=g.apply(lambda v: int((v < 0).sum())),
                                      share=g.apply(lambda v: (v < 0).mean()), median_dB=g.median())).reset_index().assign(gain_per_line=gain))
    out['buzz_less_power_by_estimate'] = pd.concat(rows)

    # rank correlation of drive power with stress error, all four choices and without zero
    rows = []
    for name, v in SCORE.items():
        error = wide(path, v)
        for fam in ('box', 'frame'):
            k = level(power.index, 'family') == fam
            for who, fills in (('four choices', CAND), ('without zero', CAND[1:])):
                rows.append(dict(score=name, family=fam, among=who, rho=pair_rho(power[k], error[k], fills)))
    out['power_rank_without_zero'] = pd.DataFrame(rows)

    # truth gauges by step and drive estimate; the fixed rule
    four, rows, fixed = path[path.fill.isin(CAND)], [], []
    for name, v in SCORE.items():
        error = wide(four, v)[CAND]
        for n in (1, 2, 4):
            ok = pick(error, wide(four, f'g{n}_{v}')[CAND])
            rows.append(by_step(ok, ['family', 'est', 'level']).assign(score=name, gauges=n))
        rule = np.where(level(error.index, 'est').str.startswith('tik'), error.buzz, error.min_drive)
        ok = pd.Series(rule <= error.min(axis=1).to_numpy() + 0.5, index=error.index)
        fixed.append(by_step(ok, ['family', 'level']).assign(score=name))
    out['gauge_choice_by_estimate'] = pd.concat(rows)
    out['fixed_rule'] = pd.concat(fixed)

    # least median error in the third-octave bands above 177 Hz
    t = path.groupby(['family', 'level', 'est', 'fill', 'unit']).above_177.mean()
    t = t.groupby(['family', 'level', 'est', 'fill']).median()
    t = t.loc[t.groupby(['family', 'level']).idxmin()].rename('least_median_dB').reset_index()
    out['least_error_above_177'] = by_step(t.set_index(['family', 'level', 'est', 'fill']).least_median_dB,
                                           ['family', 'level', 'est', 'fill'], 'least_median_dB')
    for name, t in out.items():
        t.to_csv(DATA / f'{name}.csv', index=False, float_format='%.5g')
        print('wrote', f'{name}.csv', len(t))


def boot(x):
    m = np.random.default_rng(20261223).choice(x, (10000, x.size)).mean(1)
    return x.mean(), np.quantile(m, .05), np.quantile(m, .95)


def paired(t, a, b, v):
    w = t[t.fill.isin([a, b])].groupby(['family', 'level', 'est', 'unit', 'fill'])[v].mean().unstack('fill')
    rows = {k: boot(x.to_numpy()) for k, x in (w[a] - w[b]).groupby(['family', 'level', 'est'])}
    return pd.DataFrame(rows, index=['mean', 'low', 'high']).T.rename_axis(['family', 'level', 'est'])


def compare(name, new, old, columns):
    old = old.set_index(list(new.index.names))[columns]
    old = old.loc[new.index]
    gap = (new[columns] - old).abs()
    allowed = 1e-4 + 1e-4 * old.abs()          # the saved tables hold five figures
    assert not new.empty and (gap <= allowed).all().all(), (name, gap.max().to_dict())
    print(f'agrees: {name}, {new.shape[0]} rows, largest difference {gap.max().max():.2g}')


def check():
    read = lambda name: pd.read_csv(DATA / f'{name}.csv')
    ends = ['mean', 'low', 'high']
    for v in SCORE.values():
        t = read(f'T4_buzz_minus_zero_{v}')
        compare(f'T4_buzz_minus_zero_{v}', paired(held, 'buzz', 'zero', v), t, ends)
    for name, v in SCORE.items():
        t = read('T4g_without_gain')
        compare(f'T4g_without_gain, {name}', paired(d[d.held == 0], 'buzz', 'zero', v), t[t.score == name], ends)
        t = read('T4c_buzz_minus_field')
        compare(f'T4c_buzz_minus_field, {name}', paired(held, 'buzz', 'field', v), t[t.score == name], ends)
        t = read('T4h_exploratory_among_fills')
        t = t[(t.score == name) & (t.a == 'min_drive')]
        compare(f'T4h_exploratory_among_fills, {name}', paired(held, 'min_drive', 'buzz', v), t, ends)
        for a in ('indep', 'min_drive', 'field'):
            t = read('T4b_other_fills_minus_zero')
            compare(f'T4b_other_fills_minus_zero, {a}, {name}', paired(held, a, 'zero', v), t[(t.score == name) & (t.fill == a)], ends)
    u = held.groupby(['family', 'level', 'est', 'fill', 'unit'])[['to', 'wb', 'ctrl']].mean()
    compare('T1_errors', u.groupby(['family', 'level', 'est', 'fill']).median(), read('T1_errors'), ['to', 'wb', 'ctrl'])
    t5, four = read('T5_gauge_choice'), held[held.fill.isin(CAND)]
    t5 = t5[t5.among == 'four candidates']
    for name, v in SCORE.items():
        error = wide(four, v)[CAND]
        rules = {f'{n} gauges': pick(error, wide(four, f'g{n}_{v}')[CAND]) for n in (1, 2, 4)}
        rules |= {f'always {f}': error[f] <= error.min(axis=1) + 0.5 for f in CAND}
        for rule, ok in rules.items():
            x = ok.groupby(['family', 'level', 'unit']).mean()
            new = pd.DataFrame({k: boot(g.to_numpy()) for k, g in x.groupby(['family', 'level'])},
                               index=['share', 'low', 'high']).T.rename_axis(['family', 'level'])
            compare(f'T5_gauge_choice, {rule}, {name}', new, t5[(t5.score == name) & (t5.rule == rule)], ['share', 'low', 'high'])
    p = wide(held, 'power')
    x = pd.DataFrame(dict(share=(p.buzz < p.zero).groupby(['family', 'level']).mean(),
                          median_dB=(p.buzz - p.zero).groupby(['family', 'level']).median()))
    compare('T6b_buzz_less_power', x, read('T6b_buzz_less_power'), ['share', 'median_dB'])
    t6, power, rows = read('T6_power_rank'), wide(path, 'power'), {}
    for name, v in SCORE.items():
        error = wide(path, v)
        for fam in ('box', 'frame'):
            for est in ('all', *sorted(path.est.unique())):
                k = (level(power.index, 'family') == fam) & ((est == 'all') | (level(power.index, 'est') == est))
                rows[name, fam, est] = [pair_rho(power[k], error[k], CAND)]
    new = pd.DataFrame(rows, index=['rho']).T.rename_axis(['score', 'family', 'est'])
    compare('T6_power_rank, whole path', new, t6[t6.level == 'path'], ['rho'])

    statements()


def says(what, got, text):
    assert got == text, (what, got, text)
    print(f'agrees: article, {what}: {text}')


def statements():
    """Statements of the article's text that no saved table of the study gives directly."""
    p = wide(d[(d.held == 0) & (d.family == 'box') & d.level.isin(PATH)], 'power')
    not_less = (p.buzz >= p.zero).groupby(['level', 'est']).agg(['sum', 'size'])
    says('Section 7, box, no gain, trials where the buzz test does not need less drive than zero',
         f"{not_less['sum'].sum()} of {not_less['size'].sum()}", '15 of 4608')
    says('Section 7, the same by step and estimate',
         {k: f"{r['sum']} of {r['size']}" for k, r in not_less[not_less['sum'] > 0].iterrows()},
         {('L10', 'tik_0.01'): '3 of 192', ('L20', 'tik_0.01'): '12 of 192'})
    four = path[path.fill.isin(CAND)]
    share = 100 * pick(wide(four, 'wb')[CAND], wide(four, 'g2_wb')[CAND]).groupby(['family', 'level', 'est']).mean()
    x = share['box'].drop('L20', level='level')
    says('Section 6, two gauges, whole band, box up to 10 percent, percent', f'{x.min():.0f} to {x.max():.0f}', '84 to 99')
    x = share['frame']
    says('Section 6, two gauges, whole band, frames, percent', f'{x.min():.0f} to {x.max():.0f}', '51 to 79')
    x = -paired(path[path.est.str.startswith('cut') & (path.family == 'frame')], 'min_drive', 'buzz', 'to')['mean']
    says('Section 5.1, minimum drive ahead with truncation, frames, third octaves, dB', f'{x.min():.1f} to {x.max():.1f}', '0.5 to 1.5')


if __name__ == '__main__':
    if '--check' not in sys.argv:
        small_tables()
    check()
