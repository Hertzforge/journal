"""The Open Benchmark Set's linear frame structures.

    python run_frame.py GENERATOR_DIR OUT.csv [--seeds 20] [--jobs 2]

GENERATOR_DIR holds the set's frame_model.py and x1_random_study.py. Field: the article (unit B,
the set's unit difference, 1) on the generator's host, under the generator's own service forces
('service'), and under one coherent source, its sources summed with random signs ('one').
Laboratory: the same unit on the host with modulus times 0.1, 1 (the field boundary) and 10, and on
the soft suspension, the set's own laboratory. Shakers act on the article's chassis. Layout seed
[9, seed]; 'one' uses [8, seed].
"""
import argparse
import sys

import numpy as np

import common as c

BANDS = ((20, 150), (150, 350), (350, 800), (800, 2000))
LABS = ('host_0.1', 'host_1', 'host_10', 'suspended')


def lines(F):
    """Which of the set's 0.5 Hz lines are used, and each one's width: 0.5 Hz to 150, 1 to 350,
    2 to 800, 4 above (the lightest damping is 0.3 percent, the median 1.5)."""
    keep, width = [], []
    for lo, hi, step in ((20, 150, 1), (150, 350, 2), (350, 800, 4), (800, 2000, 8)):
        k = np.flatnonzero((F >= lo) & (F < hi))[::step]
        keep.append(k)
        width.append(np.full(k.size, 0.5 * step))
    return np.concatenate(keep), np.concatenate(width)



def build(seed):
    import frame_model as fm
    import x1_random_study as x1
    base = fm.make_article(seed)
    art = fm.make_article(seed, np.random.default_rng([seed, 2, 1]), 1)
    zeta = fm.DampingField(seed).unit(np.random.default_rng([seed, 2, 1, 9]), 0.3)
    rng = np.random.default_rng(seed + 31337)
    m = base.meta
    held = rng.choice([n for n in m['chassis'] if n not in m['bases']], 4, replace=False)
    judge = np.array([6 * n + d for n in [*held, *m['tips']] for d in range(3)])
    cand = np.array([6 * n + d for n in m['chassis'] if n not in held for d in range(3)])
    S = art.stress_matrix()
    S = S[:len(art.el) * 8]
    dims = m['dims']
    cases, extra = {}, None
    for lab in LABS:
        if lab == 'suspended':
            K, M = fm.suspend(art)
        else:
            host = fm.make_host(seed, dims)
            for e in host.el:
                e['Efac'] *= float(lab.split('_')[1])
            K, M, na = fm.couple(art, host)
        md = fm.Modal(K, M, zeta)
        n_art = art.ndof
        phi = md.Phi[:n_art]
        stress = (S @ phi).reshape(len(art.el), 8, -1)
        cases[lab] = c.Case(md.fn, md.zeta, phi[cand], phi[judge], phi[cand], stress, 'max')
        if lab == 'host_1':
            dofs, Fin = x1.service_forces(seed, art, host, na)
            cases[lab].force = md.Phi[dofs]
            extra = Fin
    return cases, extra, x1.F


def work(args):
    generator, seed = args
    if generator not in sys.path:
        sys.path.insert(0, generator)
    cases, Fin, F = build(seed)
    keep, DF = lines(F)
    F, Fin = F[keep], Fin[:, :, keep]
    f40 = np.geomspace(20, 2000, 40)
    signs = np.random.default_rng([8, seed]).choice([-1.0, 1.0], Fin.shape[1])
    rows = []
    for lab in LABS:
        layout = c.pick_layout(cases[lab], np.random.default_rng([9, seed]), f40)
        for kind in ('service', 'one'):
            Lf = Fin.transpose(2, 0, 1)
            if kind == 'one':
                Lf = np.einsum('frs,s->fr', Lf, signs)[:, :, None]
            for r in c.run_draw(cases['host_1'], cases[lab], Lf, layout, F, DF, BANDS):
                rows.append(dict(model='frame', lab=lab, field=kind, draw=seed, **r))
    return rows


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('generator')
    p.add_argument('out')
    p.add_argument('--seeds', type=int, default=20)
    p.add_argument('--jobs', type=int, default=2)
    a = p.parse_args()
    c.run_all(work, {f'seed_{s:03d}': (a.generator, s) for s in range(a.seeds)}, a.out, a.jobs)
