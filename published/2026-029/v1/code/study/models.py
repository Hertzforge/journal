"""the structures, and units that differ from their models. SIMULATED.

Builds and caches (local disk) the modal data every experiment uses. A structure gives `model` (what the
program has) and `unit(level, seed)` (what flies): mode frequencies, damping, shapes at the candidate and the
held-out points, at the places forces act, and stress rows.

Demonstration model: units are made by modal reduction. The stiffness of about a hundred regions, Kp, is
formed in the basis of the 49 modes to 8 kHz from the elements' own strain and stress at the integration points,
and (diag(w^2) + sum dp Kp) solved again. The unit is thus exact in that basis, not in the full mesh.
Benchmark frames: each element's stiffness is changed and the full frame solved again.
"""
import os
import sys
from pathlib import Path

import numpy as np

WORK = Path(os.environ.get('GAUGE_WORK', 'work'))
BENCH = Path(os.environ.get('GAUGE_BENCH', 'benchmarks/generator'))
SIGMA = {'none': 0.0, 'small': 0.05, 'medium': 0.15, 'large': 0.30}
MISES = np.zeros((6, 6))
MISES[:3, :3] = 1.5 * np.eye(3) - 0.5
MISES[3:, 3:] = 3.0 * np.eye(3)
_w, _v = np.linalg.eigh(MISES)
ROOT = (np.sqrt(np.clip(_w, 0, None)) * _v).T[1:]          # von Mises^2 = |ROOT s|^2 (one zero root dropped)
TWO_PI = 2 * np.pi


class Modes:
    """f (Hz, 0 for rigid), z, c (nc,3,m), t (nt,3,m), force (nf,3,m), s (locations, rows, m) or None"""

    def __init__(self, f, z, c, t, force, s):
        self.f, self.z = np.where(np.asarray(f) < 1.0, 0.0, f), np.asarray(z)
        self.c, self.t, self.force, self.s = c, t, force, s


def _barc_cache():
    path = WORK / 'barc_modes.npz'
    if path.exists():
        return dict(np.load(path, allow_pickle=False))
    from hertzforge import fem
    from hertzforge.core.element_shapes import element_shapes
    from hertzforge.core.instrumentation import candidates
    from hertzforge.core.transform import matrix_at
    from hertzforge.demo import barc
    g = barc.solid_geometry('BARC', barc.SIZE)
    sh = fem.Model.from_geometry(g).eigensolution(maximum_frequency=8000.0)
    f = np.asarray(sh.frequency, float)
    rng = np.random.default_rng(0)
    outside = np.unique(candidates(g).source)
    picked = rng.choice(outside, 180, replace=False)
    inch = np.asarray(g.node_xyz) / 0.0254
    ids = np.asarray(g.node_id)
    row = {int(n): k for k, n in enumerate(ids)}
    at = np.array([row[int(n)] for n in outside])
    box = outside[inch[at, 1] <= 3.0 + 1e-6]
    fnodes = rng.choice(box, 200, replace=False)

    def phi(nodes):
        return np.stack([matrix_at(sh, [f'{int(k)}{a}+' for a in 'XYZ']).values for k in nodes])

    es = element_shapes(g, sh)
    group = dict(zip(np.asarray(g.elem_id).tolist(), np.asarray(g.elem_group).tolist()))
    part = np.array([group[int(e)] for e in es.element])
    centroid = np.flatnonzero(es.point == 0)
    cell = {int(es.element[r]): tuple(np.floor(es.xyz[r] / 0.0254 / 1.5 + 1e-9).astype(int)) + (int(part[r]),)
            for r in centroid}
    keys = sorted(set(cell.values()))
    index = {k: i for i, k in enumerate(keys)}
    region = np.array([index[cell[int(e)]] for e in es.element])
    m = len(f)
    kp = np.zeros((len(keys), m, m))
    inner = es.point > 0
    for p in range(len(keys)):
        rows = np.flatnonzero(inner & (region == p))
        e, s, w = es.tensors('strain', rows), es.tensors('stress', rows), es.weight[rows]
        kp[p] = np.einsum('ark,brk,r->ab', e, s, w, optimize=True)
    kp = 0.5 * (kp + kp.transpose(0, 2, 1))
    loc = rng.choice(centroid, 300, replace=False)
    st = np.einsum('cd,mld->lcm', ROOT, es.tensors('stress', loc))
    # the plate model at the same places (nearest node of its mid-surfaces)
    pg = barc.geometry()
    ps = barc.build().eigensolution(maximum_frequency=8000.0)
    pin = np.asarray(pg.node_xyz) / 0.0254
    near = [int(pg.node_id[np.argmin(((pin - inch[row[int(n)]]) ** 2).sum(1))]) for n in
            np.concatenate([picked, fnodes])]
    pphi = np.stack([matrix_at(ps, [f'{k}{a}+' for a in 'XYZ']).values for k in near])
    out = dict(f=f, c=phi(picked[:120]), t=phi(picked[120:]), force=phi(fnodes), s=st, kp=kp,
               kpart=np.array([k[3] for k in keys]), sregion=region[loc], xyz_c=inch[[row[int(n)] for n in picked[:120]]],
               xyz_t=inch[[row[int(n)] for n in picked[120:]]], pf=np.asarray(ps.frequency, float), pphi=pphi)
    np.savez(path, **out)
    return out


class Barc:
    name = 'barc'
    span = (150.0, 3600.0)
    df = 2.0
    bands = {'narrow': np.array([150, 230, 350, 530, 760, 1250, 1750, 2200, 2800, 3600.]),
             'octave': np.array([150, 300, 600, 1200, 2400, 3600.]),
             'wide': np.array([150, 1200, 3600.])}
    stress = 'sum'

    def __init__(self):
        self.d = d = _barc_cache()
        self.model = Modes(d['f'], np.full(len(d['f']), 0.01), d['c'], d['t'], d['force'], d['s'])

    def plate(self):
        d = self.d
        p = d['pphi']
        return Modes(d['pf'], np.full(len(d['pf']), 0.01), p[:120], p[120:180], p[180:], None)

    def unit(self, level, seed):
        rng = np.random.default_rng([seed, 1])
        d, s = self.d, SIGMA[level]
        parts = np.unique(d['kpart'])
        by_part = dict(zip(parts, np.exp(s * rng.standard_normal(len(parts)))))
        factor = np.exp(s * rng.standard_normal(len(d['kp']))) * np.array([by_part[p] for p in d['kpart']])
        w2 = (TWO_PI * self.model.f) ** 2
        lam, v = np.linalg.eigh(np.diag(w2) + np.einsum('p,pab->ab', factor - 1, d['kp']))
        z = 0.01 * np.exp((0.2 if s else 0.0) * rng.standard_normal(len(w2)))
        return Modes(np.sqrt(np.clip(lam, 0, None)) / TWO_PI, z, d['c'] @ v, d['t'] @ v, d['force'] @ v,
                     (d['s'] @ v) * factor[d['sregion']][:, None, None])

    def loads(self, rng):
        """8 independent forces on the box: (index, direction, relative ASD)"""
        k = rng.choice(200, 8, replace=False)
        u = rng.standard_normal((8, 3))
        return k, u / np.linalg.norm(u, axis=1)[:, None], 10 ** (rng.normal(0, 3, 8) / 10)


class Frame:
    span = (50.0, 1200.0)
    df = 2.0
    bands = {'narrow': np.array([50, 80, 120, 180, 260, 380, 520, 700, 900, 1200.]),
             'octave': np.array([50, 100, 200, 400, 800, 1200.]),
             'wide': np.array([50, 400, 1200.])}
    stress = 'max'

    def __init__(self, seed):
        if str(BENCH) not in sys.path:
            sys.path.insert(0, str(BENCH))
        import frame_model as fm
        self.fm, self.seed, self.name = fm, seed, f'frame{seed}'
        self.host = fm.make_host(seed, fm.make_article(seed).meta['dims'])
        art = fm.make_article(seed)
        nodes = np.random.default_rng([seed, 77]).permutation(art.nn)
        self.cn, self.tn = np.sort(nodes[:44]), np.sort(nodes[44:])
        self.fn_ = np.array(self.host.meta['nodes'])
        self.model = self._solve(None, 0.0)

    def _solve(self, rng, s):
        fm = self.fm
        art = fm.make_article(self.seed)
        z = fm.DampingField(self.seed)
        if s:
            groups = {}
            for e in art.el:                       # chassis one part; each component's stalk one
                key = e['group'] if e['group'] == 'chassis' else id(e['sec'])
                groups.setdefault(key, np.exp(s * rng.standard_normal()))
                e['Efac'] = groups[key] * np.exp(s * rng.standard_normal())
            z = z.unit(rng, 0.2)
        k, m, na = fm.couple(art, self.host)
        md = fm.Modal(k, m, z, fmax=2000.0)
        at = lambda nodes, off=0: np.stack([md.Phi[off + 6 * n:off + 6 * n + 3] for n in nodes])
        st = (art.stress_matrix() @ md.Phi[:na]).reshape(len(art.el), 8, -1)
        return Modes(md.fn, md.zeta, at(self.cn), at(self.tn), at(self.fn_, na), st)

    def unit(self, level, seed):
        s = SIGMA[level]
        return self.model if not s else self._solve(np.random.default_rng([seed, 1]), s)

    def loads(self, rng):
        k = rng.choice(len(self.fn_), 8, replace=False)
        u = rng.standard_normal((8, 3))
        return k, u / np.linalg.norm(u, axis=1)[:, None], 10 ** (rng.normal(0, 3, 8) / 10)


def structure(name):
    return Barc() if name == 'barc' else Frame(int(name[5:]))


def compare(model, unit):
    """(rms frequency error percent, median and least MAC) of each model mode in reach against its best unit mode"""
    a = np.concatenate([model.c, model.t]).reshape(-1, model.c.shape[2])
    b = np.concatenate([unit.c, unit.t]).reshape(-1, unit.c.shape[2])
    mac = (a.T @ b) ** 2 / np.outer((a ** 2).sum(0), (b ** 2).sum(0))
    return mac
