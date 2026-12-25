"""The scored runs, resumable.

    python run.py box FIRST_STAGE_MODELS MODELS OUT.csv [--n 32] [--noise]
    python run.py frame GENERATOR FRAMES OUT.csv [--n 24] [--noise]

Seeds. Box draw d: field input [108, d, j] with j the input kind, layout [109, d], noise
[110, d, j], random gauges [111, d, j]. Frame structure s (100 and up): layout [109, s], the one
coherent source [108, s], noise [110, s, j], random gauges [111, s, j]. The layout is chosen on the
field's own boundary and kept at every laboratory boundary.
"""
import argparse
import copy
import json
from pathlib import Path

import numpy as np

import boundary as bd
import common as c
import score

F = np.r_[np.arange(20, 400, 2.0), np.arange(400, 2000, 4.0)]
DF = np.where(F < 400, 2.0, 4.0)
F40 = np.geomspace(20, 2000, 40)
LENGTH = 2.0                                              # inches, coherence length
BOX_FIELDS = ('distributed', 'three', 'one')
FRAME_FIELDS = ('service', 'one')


def load_box(folder, modulus):
    z = np.load(Path(folder) / f'box_{modulus:g}.npz')
    fn = np.asarray(z['fn'], float)
    stress = z['stress'] * (fn > 1)[None, None, :]        # rigid modes carry no stress
    return (c.Case(fn, np.full(fn.size, 0.01), z['ctrl'], z['judge'], z['shk'], stress, 'sum', z['force']),
            dict(xyz=z['force_xyz'], force3=z['force3']))


def field_input(kind, field, extra, rng):
    """(field case with its force rows, factor forces x sources). First stage's three inputs."""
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


def box_lab(old, new, level):
    e = json.loads((Path(__file__).parent / 'box_levels.json').read_text())[level]
    return load_box(new if (Path(new) / f'box_{e:g}.npz').exists() else old, e)[0]


def box_work(args):
    old, new, draw, level, noisy = args
    field, extra = load_box(old, 1.0)
    lab = box_lab(old, new, level)
    layout = c.pick_layout(field, np.random.default_rng([109, draw]), F40)
    rows = []
    for j, kind in enumerate(BOX_FIELDS):
        fc, Lf = field_input(kind, field, extra, np.random.default_rng([108, draw, j]))
        noise = np.random.default_rng([110, draw, j]) if noisy else None
        for r in score.trial(fc, lab, Lf, layout, F, DF, noise=noise, both=not noisy,
                             gauge_rng=np.random.default_rng([111, draw, j])):
            rows.append(dict(family='box', level=level, field=kind, unit=draw, **r))
    return rows


def frame_work(args):
    generator, folder, seed, level, noisy = args
    s = bd.FrameSolver(generator, seed)
    layout = c.pick_layout(s.field, np.random.default_rng([109, seed]), F40)
    lab = c.load_case(Path(folder) / f'frame_{seed}_{level}.npz')
    signs = np.random.default_rng([108, seed]).choice([-1.0, 1.0], s.Lf.shape[2])
    rows = []
    for j, kind in enumerate(FRAME_FIELDS):
        Lf = s.Lf if kind == 'service' else np.einsum('frs,s->fr', s.Lf, signs)[:, :, None]
        noise = np.random.default_rng([110, seed, j]) if noisy else None
        for r in score.trial(s.field, lab, Lf, layout, s.f, s.df, noise=noise, both=not noisy,
                             gauge_rng=np.random.default_rng([111, seed, j])):
            rows.append(dict(family='frame', level=level, field=kind, unit=seed, **r))
    return rows


def any_work(args):
    return (box_work if args[0] == 'box' else frame_work)(args[1:])


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('family')
    p.add_argument('a')
    p.add_argument('b')
    p.add_argument('out')
    p.add_argument('--n', type=int)
    p.add_argument('--first', type=int, default=0)
    p.add_argument('--noise', action='store_true')
    p.add_argument('--levels')
    p.add_argument('--jobs', type=int, default=2)
    a = p.parse_args()
    box = a.family == 'box'
    levels = a.levels.split(',') if a.levels else [*c.LEVELS, *(c.EXTRA_BOX if box else c.EXTRA_FRAME)]
    start = a.first if box else bd.FIRST_FRAME + a.first
    tasks = {f'{u:03d}_{v}': (a.a, a.b, u, v, a.noise)
             for u in range(start, start + (a.n or (32 if box else 24))) for v in levels}
    c.run_all(box_work if box else frame_work, tasks, a.out, a.jobs)
