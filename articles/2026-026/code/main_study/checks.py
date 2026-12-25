"""Checks before scoring.  python checks.py FIRST_STAGE_DIR MODELS GENERATOR FRAMES"""
import copy
import sys

import numpy as np
import pandas as pd

import boundary as bd
import common as c
import run as r
import score

old, new, gen, frames = sys.argv[1:5]
worst = dict(level=0.0, negative=0.0, trials=0)


def check(refs, y, H):
    for name, S in refs.items():
        d = np.real(np.einsum('lii->li', S))
        ev = np.linalg.eigvalsh((S + c.herm(S)) / 2)
        worst['level'] = max(worst['level'], np.abs(10 * np.log10(d / y)).max())
        worst['negative'] = max(worst['negative'], (-ev[:, 0] / ev[:, -1]).max())
        worst['trials'] += 1


# 1 and 3: valid fills with the stated levels; truncation is the plain inverse under the cap
field, extra = r.load_box(old + '/models', 1.0)
fs = bd.FrameSolver(gen, bd.FIRST_FRAME)
for d in (900, 901):                                      # draws that are never scored
    lay = c.pick_layout(field, np.random.default_rng([109, d]), r.F40)
    for lev in ('L0', 'L5', 'E30'):
        fc, Lf = r.field_input('distributed', field, extra, np.random.default_rng([108, d, 0]))
        score.trial(fc, r.box_lab(old + '/models', new, lev), Lf, lay, r.F, r.DF, check=check,
                    estimates=('tik_0.001',), both=False)
lay = c.pick_layout(fs.field, np.random.default_rng([109, 900]), r.F40)
for lev in ('L0', 'L20'):
    lab = c.load_case(f'{frames}/frame_{bd.FIRST_FRAME}_{lev}.npz')
    score.trial(fs.field, lab, fs.Lf, lay, fs.f, fs.df, check=check, estimates=('tik_0.001',), both=False)
print('fills checked', worst)
assert worst['level'] < 1e-6 and worst['negative'] < 1e-9

rng = np.random.default_rng(5)
H = rng.standard_normal((300, 12, 6)) + 1j * rng.standard_normal((300, 12, 6))
H = H * np.geomspace(1, 1 / rng.uniform(1, 3000, 300), 6).T[:, None, :]
svd = np.linalg.svd(H, full_matrices=False)
cond = svd[1][:, 0] / svd[1][:, -1]
P = np.linalg.pinv(H, rcond=1e-15)
for cap in (100, 1000):
    under = cond <= cap
    gap = np.abs(c.drive_estimate(svd, f'cut_{cap}') - P).max((1, 2)) / np.abs(P).max((1, 2))
    print(f'cap {cap}: {under.sum()} lines under it, largest relative gap to the plain inverse',
          gap[under].max(), '; least gap over it', gap[~under].min())
    assert gap[under].max() < 1e-9

# 2: first-stage numbers at Tikhonov 0.001, held, its four bands, seeds and layout rule
E4 = np.array([20., 150, 350, 800, 2000])
name = {'zero': 'zero', 'buzz': 'lab_id', 'indep': 'indep_drives', 'min_drive': 'min_drive', 'field': 'field'}


def compare(rows, saved, tag):
    big = 0
    for a in rows:
        s = saved[(saved.nc == a['nc']) & (saved.ns == a['ns']) & (saved.fill == name[a['fill']])
                  & (saved.control == 'held')].set_index('band').stress
        got = [a[f'b{i:02d}'] for i in range(4)]
        want = [s[b] for b in ('20-150', '150-350', '350-800', '800-2000')]
        big = max(big, np.abs(np.subtract(got, want)).max())
        if a['nc'] == 6 and a['fill'] in ('zero', 'buzz'):
            print(tag, a['fill'], 'here', np.round(got, 4), 'first stage', np.round(want, 4))
    print(tag, 'largest difference over 5 fills, 2 layouts, 4 bands:', big, 'dB')
    assert big < 1e-3


saved = pd.read_csv(old + '/box.csv')
for e in (1.0, 10.0):
    lab = r.load_box(old + '/models', e)[0]
    lay = c.pick_layout(lab, np.random.default_rng([9, 0]), r.F40)
    fc, Lf = r.field_input('distributed', field, extra, np.random.default_rng([8, 0, 0]))
    rows = score.trial(fc, lab, Lf, lay, r.F, r.DF, edges=E4, estimates=('tik_0.001',), both=False)
    compare(rows, saved[(saved.lab == f'box_{e:g}') & (saved.draw == 0) & (saved.field == 'distributed')], f'box x {e:g}')
saved = pd.read_csv(old + '/frame.csv')
s0 = bd.FrameSolver(gen, 0)
for h in (1.0, 10.0):
    lab = s0.solve(host=h)
    lay = c.pick_layout(lab, np.random.default_rng([9, 0]), r.F40)
    rows = score.trial(s0.field, lab, s0.Lf, lay, s0.f, s0.df, edges=E4, estimates=('tik_0.001',), both=False)
    compare(rows, saved[(saved.lab == f'host_{h:g}') & (saved.draw == 0) & (saved.field == 'service')], f'frame 0, host x {h:g}')

# 4: when the field is equal uncorrelated drives at the laboratory's shakers, the buzz test is exact
same = copy.copy(field)
lay = c.pick_layout(field, np.random.default_rng([109, 900]), r.F40)
same.force = field.shk[lay[1][:6]]
for a in score.trial(same, field, np.eye(6), lay, r.F, r.DF, estimates=('plain',)):
    print('equal drives field,', a['nc'], 'on 6,', a['fill'], round(a['to'], 6), 'dB, gauges', round(a['g4_to'], 6))
    assert a['fill'] not in ('buzz', 'field') or a['to'] < 1e-3
print('checks pass')
