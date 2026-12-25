"""a laboratory test that matches every field gauge: what it does elsewhere. `lab.py`. SIMULATED.

No model error, noise or limits: the unit is its model, and twelve shakers at random places (new each flight) are
solved line by line for the field matrix at the gauges. Up to four triaxial points (12 channels) every gauge is met
exactly by the plain inverse, where the inverse can be made. Demonstration model: the laboratory differs from the
field in where the forces act. Frames: also in the boundary (field on the host, laboratory on a soft suspension).
"""
import csv
import sys

import numpy as np

import core
import models

COUNTS = (2, 3, 4, 6, 8, 12, 16)
SHAKERS = 12


def laboratory(st):
    if st.name == 'barc':
        return st.model
    fm = st.fm
    art = fm.make_article(st.seed)
    md = fm.Modal(*fm.suspend(art), fm.DampingField(st.seed), fmax=2000.0)
    at = lambda nodes: np.stack([md.Phi[6 * n:6 * n + 3] for n in nodes])
    s = (art.stress_matrix() @ md.Phi).reshape(len(art.el), 8, -1)
    return models.Modes(md.fn, md.zeta, at(st.cn), at(st.tn), at(np.array(art.meta['chassis'])), s)


def main():
    rows = []
    for name in sys.argv[1:] or ('barc', 'frame0', 'frame1', 'frame2'):
        st = models.structure(name)
        lab, md = laboratory(st), st.model
        pr = core.Prior(st, md)
        order = core.by_stress(st, md, pr, max(COUNTS))
        w = core.TWO_PI * core.lines(st)
        wn = core.TWO_PI * lab.f[:, None]
        h = -w ** 2 / (wn ** 2 - w ** 2 + 2j * lab.z[:, None] * wn * w)
        ml, r = len(lab.f), 8
        for seed in range(2000, 2040):
            rng = np.random.default_rng([seed, 2])
            fl = core.Flight(st, md, rng)
            tr = core.Truth(st, fl)
            q = fl.q[:, :, :r] + 1j * fl.q[:, :, r:]
            k = rng.choice(len(lab.force), SHAKERS, replace=False)
            u = rng.standard_normal((SHAKERS, 3))
            b = np.einsum('kim,ki->mk', lab.force[k], u / np.linalg.norm(u, axis=1)[:, None])
            for layout in ('ei', 'stress', 'random'):
                for n in COUNTS:
                    dofs = (core.by_ei(st, md, n) if layout == 'ei' else core.triax(order[:n]) if layout == 'stress'
                            else core.triax(np.random.default_rng([seed, 4, n]).choice(len(md.c), n, replace=False)))
                    wanted = np.einsum('cm,mlr->lcr', md.c.reshape(-1, len(md.f))[dofs], q)
                    frf = np.einsum('cm,ml,mk->lck', lab.c.reshape(-1, ml)[dofs], h, b, optimize=True)
                    for way in ('plain', 'tikhonov'):
                        if way == 'plain':
                            inv = np.linalg.pinv(frf)
                        else:
                            hh = frf.conj().transpose(0, 2, 1)
                            g = frf @ hh
                            lam = core.WEIGHT * np.linalg.norm(frf, 2, axis=(1, 2)) ** 2
                            inv = hh @ np.linalg.inv(g + lam[:, None, None] * np.eye(len(dofs)))
                        d = inv @ wanted
                        ql = h[:, :, None] * np.einsum('mk,lkr->mlr', b, d, optimize=True)
                        ql = np.concatenate([ql.real, ql.imag], axis=2)
                        got = (np.abs(frf @ d) ** 2).sum(2)
                        want = (np.abs(wanted) ** 2).sum(2)
                        t, s = lab.t.reshape(-1, ml), lab.s.reshape(-1, ml)
                        for i, (part, lo, hi) in enumerate(core.bands_of(st)):
                            if part != 'octave':
                                continue
                            at = fl.where[i]
                            x = ql[:, at].reshape(ml, -1)
                            y = (ql[:, at] * np.sqrt(fl.w4[at])[None, :, None]).reshape(ml, -1)
                            e = core.db(((t @ x) ** 2).sum(1), tr.level[i])
                            v = ((s @ y) ** 2).sum(1).reshape(len(lab.s), -1)
                            v = v.sum(1) if st.stress == 'sum' else v.max(1)
                            sel = tr.stress[i] >= np.median(tr.stress[i])
                            es = core.db(v, tr.stress[i])[sel]
                            rows.append((name, seed, layout, n, way, lo, hi,
                                         *(f'{z:.4g}' for z in (core.rms(core.db(got[at].sum(0), want[at].sum(0))),
                                                                core.rms(e), core.rms(es), np.median(es), es.max()))))
        print(name, 'done', flush=True)
    with open(models.WORK / 'lab.csv', 'w', newline='') as f:
        csv.writer(f).writerows([('structure', 'seed', 'layout', 'points', 'inverse', 'low_hz', 'high_hz', 'gauge_db',
                                  'level_db', 'stress_db', 'stress_median_signed_db', 'stress_highest_db'), *rows])


if __name__ == '__main__':
    main()
