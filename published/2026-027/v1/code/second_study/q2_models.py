"""The simulated fleets of the second study: the box and component, the benchmark frame, and a synthetic one.

Each model gives, on the same LINES:
  pool(), evaluation(): factors X (records, lines, 12 controls, r) with S = X X^H, and the
      factors Y of the true field responses at the judged points (None for the synthetic fleet)
  Hc, Hy: the lab setup's frequency responses to its shakers at the controls and judged points
Matrices here are E[x x^H]; every method used is unchanged by a conjugation of all of them.
"""
import os, sys
from pathlib import Path
import numpy as np

WORK = Path(os.environ.get('Q2_WORK', Path(__file__).parent / 'work'))
BENCH = Path(os.environ.get('Q2_BENCH', '.')) / 'generator'       # the benchmark repository
F = np.geomspace(100.0, 1900.0, 80)
W = 2 * np.pi * F
NCTRL, NDESIGN, NACC, NSTRESS = 12, 8, 20, 30
#: a flight's overall level and each source's own, dB; Q2_FLEET=pattern takes the overall part away
VARIANT = os.environ.get('Q2_FLEET', '')
LEVEL_DB, SOURCE_DB = {'': (2.0, 2.0), 'pattern': (0.0, 4.0)}[VARIANT]
TAG = f'_{VARIANT}' if VARIANT else ''
FREQ_SD, DAMP_SD, MIX_SD = 0.02, 0.30, 0.03


def cnormal(rng, *shape):
    return (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / np.sqrt(2)


def receptance(fn, zeta):
    """Modal displacement per modal force, (lines, modes)."""
    wn = 2 * np.pi * np.asarray(fn)[None]
    return 1.0 / (wn ** 2 - W[:, None] ** 2 + 2j * zeta[None] * wn * W[:, None])


def wrong_model(modes):
    """The analyst's model of the lab setup: each natural frequency off by 3 percent (1 sigma)."""
    return np.exp(0.03 * np.random.default_rng(303).standard_normal(modes))


def split(phi, fn, zeta, drive):
    """(lines, rows, inputs) displacement response."""
    return np.einsum('rm,fm,dm->frd', phi, receptance(fn, zeta), drive, optimize=True)


# ---- the box and component --------------------------------------------------------------

def box_shapes():
    path = WORK / 'box_shapes.npz'
    if path.exists():
        return dict(np.load(path))
    from hertzforge import fem
    from hertzforge.core.element_shapes import element_shapes
    from hertzforge.core.transform import matrix_at
    from hertzforge.demo import barc
    out = {}
    rng = np.random.default_rng(20261223)
    inch = 0.0254
    foot = 3.0 + 0.0
    controls = [(2.0, foot, 1.1), (-2.0, foot, 1.9), (2.0, foot, 1.9), (-2.0, foot, 1.1)]
    shakers = [(1.6, foot, 1.5), (-1.6, foot, 1.5), (2.4, foot, 1.5), (-2.4, foot, 1.5)]
    spots = rng.uniform([-2.4, 3.3, 1.0], [2.4, 5.1, 2.0], (60, 3))
    centre = None
    for part, tag in (('removable component', 'lab'), ('BARC', 'field')):
        g = barc.solid_geometry(part)
        s = fem.Model.from_geometry(g).eigensolution(maximum_frequency=8000.0)
        xyz = np.asarray(g.node_xyz) / inch
        comp = xyz[:, 1] > foot - 1e-6
        if part == 'BARC':        # the box's own top face shares the plane of the feet
            ids = dict(zip(g.group_name, g.group_id.tolist()))
            used = set()
            for conn, group in zip(g.elem_conn, g.elem_group):
                if group in (ids['right channel'], ids['left channel'], ids['beam']):
                    used.update(int(k) for k in conn)
            comp = np.isin(g.node_id, sorted(used))

        def near(p, mask=comp):
            d = np.where(mask, ((xyz - np.array(p)) ** 2).sum(1), np.inf)
            return int(g.node_id[np.argmin(d)])

        def phi(labels):
            return np.asarray(matrix_at(s, labels).values)

        if tag == 'lab':
            nodes = list(dict.fromkeys(near(p) for p in spots))
            at = [xyz[list(g.node_id).index(k)] for k in nodes][:NDESIGN + NACC]
            axes = rng.integers(0, 3, len(at))
        c = [near(p) for p in controls]
        order = [(0, 'Y'), (1, 'Y'), (0, 'X'), (1, 'Z'), (0, 'Z'), (1, 'X'),
                 (2, 'Y'), (3, 'Y'), (2, 'X'), (3, 'Z'), (2, 'Z'), (3, 'X')]
        out[tag + '_c'] = phi([f'{c[k]}{a}+' for k, a in order])
        out[tag + '_a'] = phi([f'{near(p)}{"XYZ"[a]}+' for p, a in zip(at, axes)])
        if tag == 'lab':
            d = [near(p) for p in shakers]
            out['lab_d'] = phi([f'{d[k]}{a}+' for k, a in order])
        else:
            box = ~comp
            d = [near(p, box) for p in barc.DRIVES.values()]
            out['field_d'] = phi([f'{k}{a}+' for k in d for a in 'XYZ'])
            out['field_dx'] = np.repeat([list(p) for p in barc.DRIVES.values()], 3, axis=0) * inch
        groups = [int(i) for n, i in dict(zip(g.group_name, g.group_id.tolist())).items()
                  if n in ('right channel', 'left channel', 'beam')]
        e = element_shapes(g, s, groups=groups)
        rows = np.flatnonzero(e.point == 0)
        where = e.xyz[rows]
        if tag == 'lab':
            pick = rng.choice(len(rows), NSTRESS, replace=False)
            centre = where[pick]
            chosen = rows[pick]
        else:
            chosen = rows[[np.argmin(((where - p) ** 2).sum(1)) for p in centre]]
            assert max(np.linalg.norm(e.xyz[chosen] - centre, axis=1)) < 1e-6
        t = e.tensors('stress', chosen)                      # modes, rows, 6
        t[np.asarray(s.frequency) < 1.0] = 0.0
        if tag == 'lab':
            keep = np.argmax((t ** 2 / np.maximum(s.frequency, 1)[:, None, None] ** 4).sum(0), 1)
        out[tag + '_s'] = t[:, np.arange(NSTRESS), keep].T
        out[tag + '_f'] = np.asarray(s.frequency)
    np.savez(path, **out)
    return out


class Box:
    name = 'box and component'
    units, flights = (600, 600), 4        # pool, evaluation

    def __init__(self, seed):
        self.seed, s = seed, box_shapes()
        self.s = s
        zeta = np.full(len(s['lab_f']), 0.01)
        a = -W[:, None, None] ** 2
        d = s['lab_d']

        def lab(fn):
            return (a * split(s['lab_c'], fn, zeta, d),
                    np.concatenate([a * split(s['lab_a'], fn, zeta, d),
                                    split(s['lab_s'], fn, zeta, d)], axis=1))
        self.Hc, self.Hy = lab(s['lab_f'])
        self.wrong = lab(s['lab_f'] * wrong_model(len(s['lab_f'])))

    def _source(self, rng):
        """The root of one flight's force matrix, (lines, 12, 12): coherence falling with distance,
        a travel time across the box, levels per drive."""
        x = self.s['field_dx']
        far = np.linalg.norm(x[:, None] - x[None], axis=2)
        length = 0.15 * np.exp(0.5 * rng.standard_normal())
        speed = 1.0 / (rng.normal(0.004, 0.002))            # delay per metre, s/m, inverted
        way = rng.normal(0.0, 0.4)
        delay = (x[:, 0] * np.cos(way) + x[:, 2] * np.sin(way)) / speed
        axis = np.tile(np.arange(3), 4)
        across = np.where(axis[:, None] == axis[None], 1.0, 0.3)
        k = np.exp(-far / length) * across
        root = np.linalg.cholesky(k + 1e-9 * np.eye(12))
        level = 10 ** ((LEVEL_DB * rng.standard_normal() + SOURCE_DB * rng.standard_normal(12)) / 20)
        return (level * np.exp(-1j * W[:, None] * delay))[:, :, None] * root

    def _draw(self, which):
        rng = np.random.default_rng([self.seed, 10 + which])
        s = self.s
        fn, m = s['field_f'], len(s['field_f'])
        elastic = fn > 1.0
        n = self.units[which]
        X = np.empty((n, self.flights, len(F), 12, 12), np.complex64)
        Y = np.empty((n, self.flights, len(F), NDESIGN + NACC + NSTRESS, 12), np.complex64)
        rows = np.concatenate([s['field_c'], s['field_a']])
        a = -W[:, None, None] ** 2
        for u in range(n):
            f = fn * np.where(elastic, np.exp(FREQ_SD * rng.standard_normal(m)), 1.0)
            z = 0.01 * np.exp(DAMP_SD * rng.standard_normal(m))
            r = np.triu(rng.standard_normal((m, m)) * MIX_SD, 1) * np.outer(elastic, elastic)
            mix = np.eye(m) + r - r.T
            d = s['field_d'] @ mix
            q = receptance(f, z)[:, :, None] * d.T[None]              # lines, modes, inputs
            acc = a * np.einsum('rm,fmd->frd', rows @ mix, q)
            sts = np.einsum('rm,fmd->frd', s['field_s'] @ mix, q)
            for k in range(self.flights):
                L = self._source(rng)
                y = np.concatenate([acc, sts], axis=1) @ L
                X[u, k], Y[u, k] = y[:, :12], y[:, 12:]
        return X, Y


# ---- the benchmark frame ----------------------------------------------------------------

class Frame:
    """Structure frame-12x6, seed 0, of the Open Benchmark Set (stage 1, linear): its own generator
    makes the units, the host structure, the service forces, the 12 controls and the shakers."""
    name = 'benchmark frame'
    units, flights = (150, 200), 8
    structure = 0

    def __init__(self, seed):
        self.seed = seed
        sys.path.insert(0, str(BENCH))
        import frame_model as fm, x1_random_study as x1
        x1.F, x1.W, x1.NF = F, W, len(F)
        self.fm, self.x1 = fm, x1
        k = self.structure
        nom = fm.make_article(k)
        self.host = fm.make_host(k, nom.meta['dims'])
        self.damp = fm.DampingField(k)
        lab = fm.Modal(*fm.suspend(nom), self.damp)
        held, ctrls, shakers = x1.choose_rig(k, nom, lab)
        pair = max(p for p in shakers if p[1] == 12)
        drives = shakers[pair]
        rng = np.random.default_rng([k, 77])
        # nested controls in a stated random order; judged accelerations are the generator's
        # held-out gauges and component tips first, then random chassis points
        self.c = np.asarray(ctrls[12])[rng.permutation(12)]
        tips = [6 * n + d for n in nom.meta['tips'] for d in range(3)]
        more = [6 * n + d for n in nom.meta['chassis'] for d in range(3)
                if 6 * n + d not in set(self.c) | set(held)]
        rest = [*rng.permutation(np.r_[held, tips]), *rng.choice(more, 28, replace=False)]
        self.a = np.array(rest[:NDESIGN + NACC])
        S = nom.stress_matrix()
        self.pick = rng.choice(len(S), NSTRESS, replace=False)
        self.shaker_count = len(drives)
        a = -W[:, None, None] ** 2

        def model(fn):
            q = (fn, lab.zeta, lab.Phi[drives])
            return (a * split(lab.Phi[self.c], *q),
                    np.concatenate([a * split(lab.Phi[self.a], *q),
                                    split(S[self.pick] @ lab.Phi, *q)], axis=1))
        self.Hc, self.Hy = model(lab.fn)
        self.wrong = model(lab.fn * wrong_model(len(lab.fn)))

    def _draw(self, which):
        fm, x1, k = self.fm, self.x1, self.structure
        rng = np.random.default_rng([self.seed, 20 + which])
        n = self.units[which]
        X = np.empty((n, self.flights, len(F), 12, 8), np.complex64)
        Y = np.empty((n, self.flights, len(F), NDESIGN + NACC + NSTRESS, 8), np.complex64)
        for u in range(n):
            art = fm.make_article(k, rng, 1.0)
            K, M, na = fm.couple(art, self.host)
            md = fm.Modal(K, M, self.damp.unit(rng, 0.3))
            dofs, Fin = x1.service_forces(k, art, self.host, na)
            q = np.moveaxis(x1.modal_q(md, dofs, Fin), 2, 0)       # lines, modes, sources
            own = md.Phi[:na]
            acc = -W[:, None, None] ** 2 * np.einsum('rm,fms->frs', own[np.r_[self.c, self.a]], q)
            sts = np.einsum('rm,fms->frs', art.stress_matrix()[self.pick] @ own, q)
            both = np.concatenate([acc, sts], axis=1)
            for j in range(self.flights):
                # sources: levels, a common part that varies, and a timing of their own
                share = rng.uniform(0.0, 0.5)
                root = np.linalg.cholesky((1 - share) * np.eye(8) + share)
                level = 10 ** ((LEVEL_DB * rng.standard_normal()
                                + SOURCE_DB * rng.standard_normal(8)) / 20)
                delay = rng.normal(0.0, 2e-4, 8)
                y = both @ ((level * np.exp(-1j * W[:, None] * delay))[:, :, None] * root)
                X[u, j], Y[u, j] = y[:, :12], y[:, 12:]
        return X, Y


# ---- a synthetic fleet, levels exactly lognormal ------------------------------------------

class Synthetic:
    """Each line is a population of its own: a fixed factor plus a flight's change of it, scaled so that
    every channel's level is exactly lognormal (3 dB, correlation 0.5 between channels)."""
    name = 'synthetic'
    units, flights = (2400, 2400), 1

    def __init__(self, seed):
        rng = np.random.default_rng(4242)
        self.seed = seed
        decay = 0.6 ** np.arange(12)                        # a few strong directions
        self.base = cnormal(rng, len(F), 12, 12) * decay
        self.Hc = self.Hy = None

    def _draw(self, which):
        rng = np.random.default_rng([self.seed, 30 + which])
        n = self.units[which]
        X = np.empty((n, 1, len(F), 12, 12), np.complex64)
        for u in range(n):
            x = self.base + 0.3 * np.abs(self.base).mean() * cnormal(rng, len(F), 12, 12)
            x = x / np.linalg.norm(x, axis=2, keepdims=True)
            z = np.sqrt(0.5) * (rng.standard_normal((len(F), 1)) + rng.standard_normal((len(F), 12)))
            X[u, 0] = x * 10 ** (3.0 * z / 20)[:, :, None]
        return X, None


MODELS = {'synthetic': Synthetic, 'box': Box, 'frame': Frame}


def fleet(kind, seed):
    """(model, pool X, evaluation X, evaluation Y), cached on the local disk."""
    model = MODELS[kind](seed)
    path = WORK / f'fleet_{kind}{TAG}_{seed}.npz'
    if not path.exists():
        X, _ = model._draw(0)
        Xe, Ye = model._draw(1)
        np.savez(path, X=X, Xe=Xe, Ye=np.zeros(0) if Ye is None else np.sum(np.abs(Ye) ** 2, axis=-1))
    z = np.load(path)
    return model, z['X'], z['Xe'], z['Ye']


if __name__ == '__main__':
    import time
    for kind in sys.argv[1:] or MODELS:
        t = time.time()
        m, X, Xe, Ye = fleet(kind, 1)
        db = 10 * np.log10(np.sum(np.abs(X) ** 2, -1)).reshape(-1, len(F), 12)
        print(kind, X.shape, Xe.shape, 'level spread dB', np.round(np.median(db.std(0)), 2),
              'skew', round(float(np.median(((db - db.mean(0)) ** 3).mean(0) / db.std(0) ** 3)), 2),
              round(time.time() - t, 1), 's', flush=True)
