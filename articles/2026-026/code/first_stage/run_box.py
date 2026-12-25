"""The box-model experiment.

    python run_box.py MODELS_DIR OUT.csv [--draws 24] [--sens] [--only box_1,...] [--jobs 2]

Draw d uses seed [8, d] for the field input, seed [9, d] for the layout, [10, d] for the unit
difference and the noise (--sens). Field inputs are the same for every laboratory boundary.
"""
import argparse
import copy
from pathlib import Path

import numpy as np

import common as c

BANDS = ((20, 150), (150, 350), (350, 800), (800, 2000))
F = np.r_[np.arange(20, 400, 2.0), np.arange(400, 2000, 4.0)]
DF = np.where(F < 400, 2.0, 4.0)
F40 = np.geomspace(20, 2000, 40)
FIELDS = ('distributed', 'three', 'one')
LABS = ('box_0.1', 'box_0.3', 'box_1', 'box_3', 'box_10', 'box_30', 'plate_1', 'plate_0.25')
LENGTH = 2.0                                              # inches, coherence length


def load(folder, name):
    z = np.load(Path(folder) / f'{name}.npz')
    # rigid modes at exactly 0 Hz carry no stress
    fn = np.asarray(z['fn'], float)
    stress = z['stress'] * (fn > 1)[None, None, :]
    return (c.Case(fn, np.full(fn.size, 0.01), z['ctrl'], z['judge'], z['shk'], stress, 'sum',
                   z['force'] if 'force' in z else None),
            dict(xyz=z['force_xyz'], force3=z['force3']) if 'force3' in z else None)


def field_input(kind, field, extra, rng):
    """(field case with its force rows, factor forces x sources)."""
    out = copy.copy(field)
    n = len(extra['xyz'])
    far = np.linalg.norm(extra['xyz'][:, None] - extra['xyz'][None], axis=2)
    L = np.linalg.cholesky(np.exp(-far / LENGTH) + 1e-9 * np.eye(n))
    if kind == 'distributed':
        return out, np.exp(0.5 * rng.standard_normal(n))[:, None] * L
    if kind == 'one':
        return out, L @ rng.standard_normal((n, 1))
    out.force = extra['force3']
    B = np.zeros((3 * n, 3))
    for k, p in enumerate(rng.choice(n, 3, replace=False)):
        v = rng.standard_normal(3)
        B[3 * p:3 * p + 3, k] = v / np.linalg.norm(v)
    return out, B


def work(args):
    folder, lab_name, draw, sens = args
    field, extra = load(folder, 'box_1')
    lab, _ = load(folder, lab_name)
    layout = c.pick_layout(lab, np.random.default_rng([9, draw]), F40)
    noise = np.random.default_rng([10, draw]) if sens else None
    if sens:
        lab = lab.perturbed(noise)
    rows = []
    for j, kind in enumerate(FIELDS):
        fc, Lf = field_input(kind, field, extra, np.random.default_rng([8, draw, j]))
        for r in c.run_draw(fc, lab, Lf, layout, F, DF, BANDS, noise):
            rows.append(dict(model='box', lab=lab_name, field=kind, draw=draw, **r))
    return rows


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('models')
    p.add_argument('out')
    p.add_argument('--draws', type=int, default=24)
    p.add_argument('--first', type=int, default=0)
    p.add_argument('--sens', action='store_true')
    p.add_argument('--only', default=','.join(LABS))
    p.add_argument('--jobs', type=int, default=2)
    a = p.parse_args()
    c.run_all(work, {f'{n}_{d:03d}': (a.models, n, d, a.sens) for n in a.only.split(',')
                     for d in range(a.first, a.first + a.draws)}, a.out, a.jobs)
