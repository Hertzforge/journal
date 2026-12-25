"""Tables from the run files.  python analyze.py RUN_DIR RESULTS_DIR

A trial is one draw (box) or one structure (frame) in one laboratory, field input, layout and
band. Differences are paired. "Better" and "worse" are paired differences past 0.5 dB.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

run, res = Path(sys.argv[1]), Path(sys.argv[2])
KEY = ['model', 'lab', 'field', 'draw', 'nc', 'ns', 'band']
CHECKS = ['pattern', 'unmet', 'unmet_share', 'cond', 'spread', 'drive_id', 'drive_zero', 'back_id',
          'back_zero', 'back_gain', 'field_coh2']
box = pd.concat([pd.read_csv(run / 'box.csv'), pd.read_csv(run / 'plate.csv')])
d = pd.concat([box, pd.read_csv(run / 'frame.csv')], ignore_index=True)
d['back_gain'] = d.back_zero - d.back_id
sens = pd.read_csv(run / 'sens.csv')
out = {}


def auc(score, good):
    good = np.asarray(good, bool)
    n = good.sum()
    if n in (0, good.size):
        return np.nan
    return (rankdata(score)[good].sum() - n * (n + 1) / 2) / (n * (good.size - n))


def show(name, t, index=True):
    t.to_csv(res / f'{name}.csv', float_format='%.4g', index=index)
    print(f'\n== {name}\n' + t.round(2).to_string())


def wide(frame, value='stress', control='held'):
    return frame[frame.control == control].pivot_table(index=KEY, columns='fill', values=value)


def summary(x):
    return pd.Series(dict(n=len(x), median=x.median(), p10=x.quantile(.1), p90=x.quantile(.9),
                          within3=(x <= 3).mean()))


# every cell, every fill and control
g = d.groupby(['model', 'lab', 'field', 'nc', 'ns', 'band', 'control', 'fill'])
cells = g.agg(n=('stress', 'size'), stress=('stress', 'median'),
              stress_p10=('stress', lambda x: x.quantile(.1)),
              stress_p90=('stress', lambda x: x.quantile(.9)),
              stress_bias=('stress_bias', 'median'), hot_bias=('hot_bias', 'median'),
              share_within_3dB=('stress', lambda x: (x <= 3).mean()),
              acc=('acc', 'median'), ctrl=('ctrl', 'median'),
              modes_field=('modes_field', 'median'), modes_lab=('modes_lab', 'median')).reset_index()
cells.to_csv(res / 'all_cells.csv', float_format='%.4g', index=False)

held = d[d.control == 'held']
t = held[held.fill != 'floor'].groupby(['model', 'lab', 'fill']).stress.agg(
    ['median', lambda x: x.quantile(.9), lambda x: (x <= 3).mean()])
t.columns = ['median', 'p90', 'within3']
show('T1_by_lab', t.unstack('fill'))
f = d[(d.fill == 'floor')].groupby(['model', 'lab']).stress.describe()[['count', '50%', '75%']]
show('T1b_fit_everywhere', f)   # a fit to every element; not a lower bound
t = held[held.fill != 'floor'].groupby(['model', 'lab', 'band', 'fill']).stress.median().unstack('fill')
show('T2_by_lab_band', t)
t = held[held.fill != 'floor'].groupby(['model', 'lab', 'fill'])[['stress_bias', 'hot_bias', 'acc']].median()
show('T3_bias', t.unstack('fill'))
t = d[d.fill != 'floor'].groupby(['model', 'control', 'nc', 'ns', 'fill'])[['stress', 'stress_bias']].median()
show('T4_control_layout', t.unstack('fill'))

W = wide(d)
P = pd.DataFrame({k: W[k] - W['zero'] for k in ('lab_id', 'indep_drives', 'min_drive', 'field')})
P['id_minus_field'] = W['lab_id'] - W['field']


def paired(x):
    return pd.Series(dict(n=len(x), median=x.median(), better=(x < -.5).mean(), worse=(x > .5).mean()))


show('T5_lab_id_minus_zero', P.lab_id.groupby(['model', 'lab', 'field']).apply(paired).unstack())
show('T5b_by_layout', P.lab_id.groupby(['model', 'lab', 'nc', 'ns']).apply(paired).unstack())
show('T5c_by_band', P.lab_id.groupby(['model', 'lab', 'band']).apply(paired).unstack())
show('T6_other_fills_minus_zero', pd.concat({k: P[k].groupby(['model', 'lab']).apply(paired).unstack()
                                             for k in ('indep_drives', 'min_drive', 'field')}))
show('T7_lab_id_minus_field', P.id_minus_field.groupby(['model', 'lab', 'field']).apply(paired).unstack())

# H2: spread between the fills a laboratory without field cross terms can choose from
S = W[['zero', 'lab_id', 'indep_drives', 'min_drive']]
show('H2_spread', (S.max(axis=1) - S.min(axis=1)).groupby(['model', 'nc', 'ns']).describe()[['count', '25%', '50%', '75%']])

# coherency distance to the field's own
C = held[held.fill == 'zero'].groupby(['model', 'lab', 'field'])[
    ['field_coh2', 'gap_zero', 'gap_lab_id', 'gap_indep_drives', 'gap_min_drive']].median()
show('T8_coherency_gap', C)

# checks before the test
base = held[held.fill == 'zero'].set_index(KEY)
rows = []
for model in ('box', 'frame'):
    k = P.index.get_level_values('model') == model
    e, z, gain = W.lab_id[k], W.zero[k], P.lab_id[k]
    clear = gain.abs() > .5
    for c in CHECKS + ['modes_lab', 'modes_field', 'gap_lab_id']:
        x = base.loc[W.index[k], c]
        rows.append(dict(model=model, check=c, n=int(k.sum()),
                         rho_error=spearmanr(x, e)[0], rho_zero_error=spearmanr(x, z)[0],
                         auc_within3=auc(-x, e <= 3), auc_beats_zero=auc(-x, (gain < -.5))
                         if c not in ('back_gain',) else auc(x, gain < -.5),
                         n_clear=int(clear.sum())))
show('T9_checks', pd.DataFrame(rows), index=False)

# a threshold on the level pattern set on even box draws, judged on odd draws and on the frames
x = base.pattern
even = (P.index.get_level_values('model') == 'box') & (P.index.get_level_values('draw') % 2 == 0)
odd = (P.index.get_level_values('model') == 'box') & ~even
fr = P.index.get_level_values('model') == 'frame'
ok = (W.lab_id <= 3)
x = x.loc[W.index]
grid = np.quantile(x[even], np.linspace(.02, .98, 97))
prec = [(ok[even & (x <= t)].mean(), t) for t in grid]
good = [t for p, t in prec if p >= .9]
limit = max(good) if good else None
rule = {'pattern_limit_dB': limit}
if limit is not None:
    for name, s in (('box even (set here)', even), ('box odd', odd), ('frame', fr)):
        s = np.asarray(s)
        under = s & (x <= limit).to_numpy()
        over = s & ~(x <= limit).to_numpy()
        rule[name] = dict(trials=int(s.sum()), under=int(under.sum()),
                          within3_under=float(ok[under].mean()), within3_over=float(ok[over].mean()),
                          worse_than_zero_under=float((P.lab_id[under] > .5).mean()),
                          worse_than_zero_over=float((P.lab_id[over] > .5).mean()))
out['pattern_rule'] = rule
bins = [0, 1, 2, 3, 4, 6, 8, 12, 60]
cut = pd.cut(x, bins)
t = pd.DataFrame({'lab_id': W.lab_id, 'zero': W.zero, 'field': W.field, 'gain': P.lab_id, 'bin': cut.to_numpy()}, index=W.index)
t = t.groupby(['model', 'bin'], observed=True).agg(
    n=('gain', 'size'), lab_id=('lab_id', 'median'), zero=('zero', 'median'), field=('field', 'median'),
    id_within3=('lab_id', lambda v: (v <= 3).mean()), better=('gain', lambda v: (v < -.5).mean()),
    worse=('gain', lambda v: (v > .5).mean()))
show('T10_by_pattern', t)

# sensitivity against the same draws of the main run
Ws, Wm = wide(sens), wide(box)
Wm = Wm.loc[Wm.index.isin(Ws.index)]
t = pd.concat({'as modeled': Wm.groupby('lab').median(), 'unit and noise': Ws.groupby('lab').median()})
show('T11_sensitivity', t)
q = pd.concat({'as modeled': (Wm.lab_id - Wm.zero).groupby('lab').apply(paired).unstack(),
               'unit and noise': (Ws.lab_id - Ws.zero).groupby('lab').apply(paired).unstack()})
show('T11b_sensitivity_paired', q)
# trials share their draw, so the draw (or structure) is the unit here: its mean over inputs,
# layouts and bands, and a bootstrap over draws (seed 88)
rng = np.random.default_rng(88)
rows = []
for name, x in (('lab_id_minus_zero', P.lab_id), ('lab_id_minus_field', P.id_minus_field),
                ('field_minus_zero', P.field), ('lab_id_error', W.lab_id), ('field_error', W.field),
                ('zero_error', W.zero)):
    for (m, lab), v in x.groupby(['model', 'lab', 'draw']).mean().groupby(['model', 'lab']):
        v = v.to_numpy()
        boot = np.median(rng.choice(v, (4000, v.size)), axis=1)
        rows.append(dict(what=name, model=m, lab=lab, units=v.size, median=np.median(v), low=np.quantile(boot, .025),
                         high=np.quantile(boot, .975), least=v.min(), most=v.max(), negative=int((v < 0).sum())))
show('T12_by_draw', pd.DataFrame(rows), index=False)

# exploratory, chosen after the results were read: the same without the band below the first mode
E = P[P.index.get_level_values('band') != '20-150']
show('T13_exploratory_above_first_mode', E.lab_id.groupby(['model', 'lab']).apply(paired).unstack())
We = W[W.index.get_level_values('band') != '20-150']
show('T13b_exploratory_within3', (We <= 3).groupby(['model', 'lab']).mean())
# exploratory: the checks inside each band
rows = []
for (m, band), ix in W.groupby(['model', 'band']).groups.items():
    for c in ('pattern', 'unmet', 'cond', 'spread', 'back_id', 'back_gain'):
        x, e, gain = base.loc[ix, c], W.lab_id[ix], P.lab_id[ix]
        rows.append(dict(model=m, band=band, check=c, rho_error=spearmanr(x, e)[0], auc_within3=auc(-x, e <= 3),
                         auc_beats_zero=auc(x if c == 'back_gain' else -x, gain < -.5)))
show('T14_exploratory_checks_by_band', pd.DataFrame(rows), index=False)
show('T15_out_of_reach_share', base.unmet_share.groupby(['model', 'lab', 'nc', 'ns']).median().unstack(['nc', 'ns']))
(res / 'summary.json').write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
