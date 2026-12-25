"""Checks of the study's own code. python checks.py MODELS_DIR"""
import copy
import sys

import numpy as np

import common as c
import run_box as rb

field, _ = rb.load(sys.argv[1], 'box_1')
layout = c.pick_layout(field, np.random.default_rng(1), rb.F40)
s = layout[1][:6]
# 1. When the field IS equal uncorrelated drives at the laboratory's shakers on the same boundary,
#    the lab-identified, independent-drive and field fills are exact, and zero is not.
same = copy.copy(field)
same.force = field.shk[s]
rows = c.run_draw(same, field, np.eye(6), layout, rb.F, rb.DF, rb.BANDS, setups=((6, 6), (12, 6)))
for fill in c.FILLS:
    e = [r['stress'] for r in rows if r['fill'] == fill and r['control'] == 'ideal']
    print(f'{fill:14s} ideal stress error, dB:', np.round(e, 3))
    if fill in ('field', 'lab_id', 'floor'):
        assert max(e) < 0.05, fill
# 2. Minimum drive needs no more drive power than any other fill on a square layout.
q = field.modal(rb.F, field.shk[s])
H = c.acc(field.ctrl[layout[0][:6]], q, rb.F)
rng = np.random.default_rng(3)
X = rng.standard_normal((len(rb.F), 6, 3)) + 1j * rng.standard_normal((len(rb.F), 6, 3))
y = c.auto(X)
refs, _ = c.fills(H, y, X @ c.herm(X))
G = H @ c.herm(H)
W = np.linalg.inv(G + c.TIKHONOV * np.linalg.eigvalsh(G)[:, -1][:, None, None] * np.eye(6))
cost = {k: np.real(np.einsum('lij,lji->l', S, W)) for k, S in refs.items()}
for k in cost:
    print(f'{k:14s} drive power over minimum, dB, median and least:',
          np.round(10 * np.log10(np.median(cost[k] / cost["min_drive"])), 2),
          np.round(10 * np.log10(np.min(cost[k] / cost["min_drive"])), 4))
    assert np.min(cost[k] / cost['min_drive']) > 0.999
    d = np.real(np.einsum('lii->li', refs[k]))
    assert np.allclose(d, y, rtol=1e-6) and np.linalg.eigvalsh(refs[k])[:, 0].min() > -1e-6 * y.max()
print('checks pass')
