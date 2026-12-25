"""Boundary levels: the two measures, and the stiffness changes that reach the targets. Modes only;
no fill and no score is computed here.

    python boundary.py box-measure FIRST_STAGE_MODELS MODELS        measures of the solved box models
    python boundary.py frames GENERATOR FRAMES_DIR [--n 24]         tune, solve and save the frames

A field mode "carries the field response" when it is an elastic mode under 2,000 Hz with a tenth or
more of its third-octave band's mean square stress, modes taken one at a time, summed over elements.
Its laboratory match is the elastic mode with the highest MAC over all candidate control channels.
"""
import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import common as c

SHARE = 0.10
FIRST_FRAME = 100


def carrying(field, Lf, f, df, share=SHARE):
    q = field.modal(f, field.force) @ Lf
    e = np.einsum('lmr,l->m', np.abs(q) ** 2, df) * np.sum(field.stress ** 2, axis=(0, 1))
    k = np.flatnonzero((field.fn > 1) & (field.fn < 2000))
    band = np.floor(3 * np.log2(field.fn[k] / 1000) + 0.5)
    tot = np.array([e[k][band == b].sum() for b in band])
    return k[e[k] >= share * tot]


def measures(field, lab, k, rows=None):
    """Median, quartiles of the best match's frequency shift in percent; share of MAC 0.8 or more."""
    rows = slice(None) if rows is None else rows
    up = lab.fn > 1
    P, Q, fl = field.ctrl[rows][:, k], lab.ctrl[rows][:, up], lab.fn[up]
    mac = (P.T @ Q) ** 2 / ((P ** 2).sum(0)[:, None] * (Q ** 2).sum(0)[None])
    d = 100 * np.abs(fl[mac.argmax(1)] / field.fn[k] - 1)
    return dict(shift=np.median(d), shift_q1=np.quantile(d, .25), shift_q3=np.quantile(d, .75),
                mac_share=np.mean(mac.max(1) >= 0.8), modes_carrying=len(k),
                modes_lab=int(np.sum((lab.fn > 1) & (lab.fn < 2000))),
                modes_field=int(np.sum((field.fn > 1) & (field.fn < 2000))))


def all_measures(field, lab, Lf, f, df):
    out = measures(field, lab, carrying(field, Lf, f, df))
    for s in (0.0, 0.01):
        m = measures(field, lab, carrying(field, Lf, f, df, s))
        out[f'shift_share{s:g}'], out[f'mac_share{s:g}'] = m['shift'], m['mac_share']
    return out


def lines(F):
    """Which of the set's 0.5 Hz lines are used, and each one's width (first stage's choice)."""
    keep, width = [], []
    for lo, hi, step in ((20, 150, 1), (150, 350, 2), (350, 800, 4), (800, 2000, 8)):
        k = np.flatnonzero((F >= lo) & (F < hi))[::step]
        keep.append(k)
        width.append(np.full(k.size, 0.5 * step))
    return np.concatenate(keep), np.concatenate(width)


class FrameSolver:
    """One Open Benchmark Set structure. Field: article on the generator's host. Laboratory: the same,
    with equal springs to ground in three directions at every chassis node of the article (a cradle),
    or with the host's modulus scaled and no cradle."""

    def __init__(self, generator, seed):
        if generator not in sys.path:
            sys.path.insert(0, generator)
        import frame_model as fm
        import x1_random_study as x1
        self.fm, self.seed = fm, seed
        self.art = fm.make_article(seed, np.random.default_rng([seed, 2, 1]), 1)
        self.zeta = fm.DampingField(seed).unit(np.random.default_rng([seed, 2, 1, 9]), 0.3)
        m = self.m = fm.make_article(seed).meta
        held = np.random.default_rng(seed + 31337).choice(
            [n for n in m['chassis'] if n not in m['bases']], 4, replace=False)
        self.judge = np.array([6 * n + d for n in [*held, *m['tips']] for d in range(3)])
        self.cand = np.array([6 * n + d for n in m['chassis'] if n not in held for d in range(3)])
        self.S = self.art.stress_matrix()[:len(self.art.el) * 8]
        self.host = fm.make_host(seed, m['dims'])
        self.K, self.M, na = fm.couple(self.art, self.host)
        self.field = self.solve()
        dofs, Fin = x1.service_forces(seed, self.art, self.host, na)
        self.field.force = self.Phi[dofs]
        keep, self.df = lines(x1.F)
        self.f, self.Lf = x1.F[keep], Fin[:, :, keep].transpose(2, 0, 1)

    def solve(self, cradle=0.0, host=1.0):
        K = self.K
        if host != 1:
            h = self.fm.make_host(self.seed, self.m['dims'])
            for e in h.el:
                e['Efac'] *= host
            K = self.fm.couple(self.art, h)[0]
        K = K.copy()
        i = (6 * np.array(self.m['chassis'])[:, None] + np.arange(3)).ravel()
        K[i, i] += cradle
        md = self.fm.Modal(K, self.M, self.zeta)
        self.Phi = md.Phi
        p = md.Phi[:self.art.ndof]
        return c.Case(md.fn, md.zeta, p[self.cand], p[self.judge], p[self.cand],
                      (self.S @ p).reshape(len(self.art.el), 8, -1), 'max')


def frame(args):
    generator, seed, out = args
    s = FrameSolver(generator, seed)
    k = carrying(s.field, s.Lf, s.f, s.df)
    shift = lambda x: measures(s.field, s.solve(10 ** x), k)['shift']
    grid = np.arange(3.8, 5.81, 0.1)
    on = np.array([shift(x) for x in grid])
    rows = []
    def add(level, case, **how):
        c.save_case(Path(out) / f'frame_{seed}_{level}.npz', case)
        rows.append(dict(family='frame', unit=seed, level=level, **how,
                         **all_measures(s.field, case, s.Lf, s.f, s.df)))
    add('L0', s.field, cradle=0.0, host=1.0)
    for t in c.LEVELS[1:]:
        want = float(t[1:])
        j = int(np.argmax(on >= want))         # first grid stiffness at or over the target
        lo, hi = grid[max(j - 1, 0)], grid[j]
        tried = [(abs(np.log(on[i] / want)), grid[i]) for i in (max(j - 1, 0), j)]
        for _ in range(8):
            mid = (lo + hi) / 2
            v = shift(mid)
            tried.append((abs(np.log(v / want)), mid))
            lo, hi = (mid, hi) if v < want else (lo, mid)
        x = min(tried)[1]
        add(t, s.solve(10 ** x), cradle=10 ** x, host=1.0)
    for h in (10.0, 1000.0):
        add(f'H{h:g}', s.solve(host=h), cradle=0.0, host=h)
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument('what')
    p.add_argument('a')
    p.add_argument('b')
    p.add_argument('--n', type=int, default=24)
    a = p.parse_args()
    if a.what == 'frames':
        Path(a.b).mkdir(parents=True, exist_ok=True)
        with ProcessPoolExecutor(c.MAX_WORKERS) as pool:
            rows = [r for x in pool.map(frame, [(a.a, FIRST_FRAME + i, a.b) for i in range(a.n)]) for r in x]
        pd.DataFrame(rows).to_csv(Path(a.b) / 'boundary_frames.csv', index=False, float_format='%.6g')
        return
    import run as r
    field, extra = r.load_box(a.a, 1.0)
    far = np.linalg.norm(extra['xyz'][:, None] - extra['xyz'][None], axis=2)
    L = np.linalg.cholesky(np.exp(-far / r.LENGTH) + 1e-9 * np.eye(len(far)))
    rows = []
    names = sorted({float(q.stem[4:]) for d in (a.a, a.b) for q in Path(d).glob('box_*.npz')})
    for e in names:
        d = a.b if (Path(a.b) / f'box_{e:g}.npz').exists() else a.a
        rows.append(dict(family='box', modulus=e, **all_measures(field, r.load_box(d, e)[0], L, r.F, r.DF)))
    t = pd.DataFrame(rows)
    t.to_csv(Path(a.b) / 'boundary_box.csv', index=False, float_format='%.6g')
    print(t.round(3).to_string())


if __name__ == '__main__':
    main()
