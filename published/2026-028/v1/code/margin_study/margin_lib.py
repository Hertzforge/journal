"""Shared pieces of the margin study: the two models as modal models, the random field forces, the ways of
adding a margin, and the statistics. SIMULATED, linear, exact matrices. Cross terms are conj(X_a) X_b.

Copyright 2026 Kevin Cross. MIT license."""
import sys, os
import numpy as np
from hertzforge.core.drive_prediction import through
from hertzforge.core.field_to_lab import estimate_drives, _MISES

H_ = lambda a: np.conj(np.swapaxes(a, -1, -2))
db = lambda a, b: 10 * np.log10(np.maximum(a, 1e-300) / np.maximum(b, 1e-300))
diag = lambda g: np.real(np.einsum('lii->li', g))


class Side:
    """A modal model: natural frequencies, damping, drive shapes (modes x drives), acceleration
    shapes (channels x modes) and one stress form per point (points x modes x modes)."""

    def __init__(self, fn, zeta, drive, acc, form):
        self.fn, self.zeta = np.asarray(fn, float), np.broadcast_to(zeta, np.shape(fn)).astype(float)
        self.drive, self.acc, self.form = drive, acc, form
        self.elastic = self.fn > 1.0; self.packed = None
        self.cache = self.rows = None      # rows: points x modes, for one component a point

    def changed(self, ff=1.0, zf=1.0):
        out = Side(self.fn * ff, self.zeta * zf, self.drive, self.acc, self.form)
        out.elastic, out.packed, out.rows = self.elastic, self.packed, self.rows
        return out

    def modal(self, f):
        w, wn = 2 * np.pi * f[:, None], 2 * np.pi * self.fn[None]
        return 1.0 / (wn ** 2 - w ** 2 + 2j * self.zeta * wn * w)      # lines x modes, displacement

    def frf(self, f, rows=None):
        phi = self.acc if rows is None else self.acc[rows]
        return ((phi[None] * (-(2 * np.pi * f) ** 2)[:, None, None] * self.modal(f)[:, None, :])
                @ self.drive[None])

    def responses(self, f, sv):
        """Interior autospectra (lines x channels) and stress density (lines x points)."""
        if self.cache is None:
            self.cache = (self.frf(f), None if self.rows is None else
                          (self.rows[None] * self.modal(f)[:, None, :]) @ self.drive[None])
        t, ts = self.cache
        ends = lambda t: np.real((np.conj(t) @ sv * t).sum(-1))          # diagonal of conj(T) S T^T
        a = ends(t)
        if ts is not None:                                              # one stress component a point
            return np.maximum(a, 0), np.maximum(ends(ts), 0)
        q = through(self.modal(f)[:, :, None] * self.drive[None], sv)   # lines x modes x modes
        e = np.flatnonzero(self.elastic)
        if self.packed is None:                                         # the form's upper triangle, off-diagonals doubled
            i, j = np.triu_indices(len(e)); w = np.where(i == j, 1.0, 2.0)
            self.packed = (e[i], e[j], (self.form[:, e[i], e[j]] * w).T.copy())
        i, j, form = self.packed
        s = np.real(q[:, i, j]) @ form
        return np.maximum(a, 0), np.maximum(s, 0)


def mises_form(stress):
    """stress: modes x points x 6 -> points x modes x modes."""
    return np.einsum('mpc,cd,npd->pmn', stress, _MISES, stress, optimize=True)


def smooth(rng, f, n, sd):
    """n smooth random curves in dB over log frequency, standard deviation sd (seven knots)."""
    x = np.linspace(0, 1, 7); g = np.log(f / f[0]) / np.log(f[-1] / f[0])
    return np.array([np.interp(g, x, rng.normal(0, sd, 7)) for _ in range(n)]).T


def forces(rng, f, n):
    """A field force matrix: own spectra (smooth, 3 dB), a share from four common sources with
    delays, the rest independent."""
    share = rng.uniform(0.2, 0.8)
    b = rng.normal(size=(n, 4)) * np.exp(-2j * np.pi * f[:, None, None] * rng.uniform(0, 2e-3, (n, 4)))
    b /= np.sqrt((np.abs(b) ** 2).sum(-1, keepdims=True))
    s = share * np.conj(b) @ np.swapaxes(b, 1, 2) + (1 - share) * np.eye(n)
    level = 10 ** (smooth(rng, f, n, 3.0) / 20)
    return s * level[:, :, None] * level[:, None, :]


def cong(g, d):
    d = np.broadcast_to(d, g.shape[:2]); return g * d[:, :, None] * d[:, None, :]


def with_levels(c, lev):
    r = np.sqrt(lev); out = c * r[:, :, None] * r[:, None, :]
    i = np.arange(c.shape[1]); out[:, i, i] = lev
    return out


def ways(g, axis, m, rng):
    """Each way of adding m dB to the matrix g; axis is 0, 1, 2 per control."""
    a = 10 ** (m / 10); lev = diag(g); n = g.shape[1]; eye = np.eye(n)
    c = cong(g, 1 / np.sqrt(lev)); i = np.arange(n); c[:, i, i] = 1
    phase = np.exp(1j * np.radians(rng.normal(0, 10, n)))
    vec = np.linalg.eigh(c)[1][:, :, -1]; u = vec / np.maximum(np.abs(vec), 1e-300)
    full = u[:, :, None] * np.conj(u[:, None, :])
    half = np.zeros(n); half[rng.permutation(n // 3)[:n // 6]] = 1
    half = np.repeat(half[:n // 3], 3) if n % 3 == 0 and all(axis[:3] == [0, 1, 2]) else \
        np.isin(i, rng.permutation(n)[:n // 2]).astype(float)
    add = lambda x: g + np.einsum('li,ij->lij', lev * (10 ** (x / 10) - 1), eye)
    out = {'uniform': a * g,
           'levels only, cross terms left': add(np.full(n, m)),
           'levels, cross terms zeroed': np.einsum('li,ij->lij', a * lev, eye).astype(complex),
           'levels, coherence x0.81': with_levels(0.9 * c + 0.1 * eye, a * lev),
           'levels, coherence raised': with_levels(0.8 * c + 0.2 * full, a * lev),
           'levels, phases moved 10 deg': a * g * phase[None, :, None] * np.conj(phase)[None, None, :],
           'half the gauges': cong(g, 10 ** (m * half / 20))}
    for k, name in enumerate('xyz'):
        out[f'axis {name} only'] = cong(g, 10 ** (m * (axis == k) / 20))
    for r in range(3):
        x = np.array([m, m / 2, 0.0])[(axis + r) % 3]
        tag = ','.join(f'{np.array([m, m / 2, 0.0])[(k + r) % 3]:g}' for k in range(3))
        out[f'unequal {tag} as DGD'] = cong(g, 10 ** (x / 20))
        out[f'unequal {tag} independent'] = add(x)
    return out


def interval(s0, s1):
    """Smallest and largest generalized eigenvalue of (s1, s0) per line: the range of the ratio of
    any response quadratic form, in dB."""
    w, v = np.linalg.eigh(s0); w = np.maximum(w, w[:, -1:] * 1e-13)
    t = v / np.sqrt(w)[:, None, :]
    e = np.linalg.eigvalsh(H_(t) @ s1 @ t)
    return 10 * np.log10(np.maximum(e[:, 0], 1e-300)), 10 * np.log10(np.maximum(e[:, -1], 1e-300))


def pct(x):
    x = np.asarray(x).ravel()
    q = np.percentile(x, [0, 5, 50, 95, 100])
    return dict(min=q[0], p5=q[1], med=q[2], p95=q[3], max=q[4], mean=float(x.mean()),
                below0=float((x < -1e-6).mean()))


# ---- the two models -------------------------------------------------------------------------
F_BARC = np.arange(100.0, 2000.5, 1.0)


def barc_case(work, seed, points=400):
    """One trial of the box model. Returns a dict of tests."""
    fld, lab = np.load(f'{work}/barc_field.npz'), np.load(f'{work}/barc_lab.npz')
    from hertzforge.demo import rc_plate
    f = F_BARC; rng = np.random.default_rng(1000 + seed)
    key = lambda x: tuple(np.round(x, 4))
    il = {key(x): k for k, x in enumerate(lab['node_xyz'])}
    gauges = np.array([p for p, _ in rc_plate.CONTROLS.values()])
    fnode = {key(x): k for k, x in enumerate(fld['node_xyz'])}
    gf = [fnode[key(p)] for p in gauges]
    fixed = np.random.default_rng(7)                                    # the same points every trial
    rest = fixed.permutation([k for k, x in enumerate(fld['node_xyz']) if k not in gf])[:60]
    nf = np.r_[gf, rest].astype(int); nl = [il[key(fld['node_xyz'][k])] for k in nf]
    acc = lambda z, n: z['node_phi'][n].reshape(3 * len(n), -1)
    # stress rows, matched by position (inches)
    from scipy.spatial import cKDTree
    gap, sl = cKDTree(lab['s_xyz']).query(fld['s_xyz'])
    assert gap.max() < 1e-6 and len(np.unique(sl)) == len(sl), gap.max()
    field = Side(fld['fn'], 0.01, fld['drive'].T, acc(fld, nf), None)
    sf = forces(rng, f, len(fld['drive']))
    # one integration point per element: the highest in a white, independent field
    q = field.modal(f); el = fld['s_elem']; pick_el = fixed.permutation(np.unique(el))[:points]
    e = np.flatnonzero(field.elastic)
    cov = np.real(np.einsum('lm,ln,mn->mn', np.conj(q), q, fld['drive'].T @ fld['drive']))[np.ix_(e, e)]
    st = np.moveaxis(fld['stress'], 0, 0)[e]
    ms = np.einsum('mpc,cd,npd,mn->p', st, _MISES, st, cov, optimize=True)
    rows = np.array([(lambda r: r[np.argmax(ms[r])])(np.flatnonzero(el == k)) for k in pick_el])
    field.form = mises_form(fld['stress'][:, rows])
    labside = Side(lab['fn'], 0.01, lab['drive'].T, acc(lab, nl), mises_form(lab['stress'][:, sl[rows]]))
    lay = rng.permutation(16); chan = lambda g: (3 * np.sort(g)[:, None] + np.arange(3)).ravel()
    interior = np.arange(48, 3 * len(nf)); held = chan(lay[8:12])
    return dict(f=f, field=field, lab=labside, sf=sf, rng=rng, interior=interior, held=held,
                axis=np.arange(3 * len(nf)) % 3, controls={'square': chan(lay[:4]), 'over': chan(lay[:8])},
                lab_drives={'square': np.arange(12), 'over': np.arange(12)}, xyz=fld['s_xyz'][rows])


def frame_case(code, seed):
    """One structure of the benchmark generator: unit 2 on its host (field) and suspended (lab)."""
    sys.path.insert(0, f'{code}/generator'); os.environ.setdefault('OBS_DATA', '/tmp/none')
    import x1_random_study as x1, x1b_followup_study as x1b, frame_model as fm
    art_nom = fm.make_article(seed); u = 2; pert = 1
    art = fm.make_article(seed, np.random.default_rng([seed, u, pert]), pert)
    host = fm.make_host(seed, art_nom.meta['dims'])
    zeta = fm.DampingField(seed).unit(np.random.default_rng([seed, u, pert, 9]), 0.3 * pert)
    held, ctrls, shakers = x1.choose_rig(seed, art_nom, fm.Modal(*fm.suspend(art_nom), fm.DampingField(seed)))
    K, M, na = fm.couple(art, host); mf = fm.Modal(K, M, zeta); ml = fm.Modal(*fm.suspend(art), zeta)
    dofs, fin = x1.service_forces(seed, art, host, na)
    f, fin = x1.F[::4], fin[:, :, ::4]                                   # 20 to 2,000 Hz in 2 Hz lines
    sf = np.einsum('irl,jrl->lij', np.conj(fin), fin)
    allc = np.concatenate([[6 * n + d for d in range(3)] for n in art.meta['chassis'] + art.meta['tips']])
    pos = {int(d): k for k, d in enumerate(allc)}; S = art.stress_matrix()
    def side(md, drv):
        fib = S @ md.Phi[:na]
        return Side(md.fn, md.zeta, md.Phi[drv].T, md.Phi[allc], None), fib
    field, fibf = side(mf, dofs); lab, fibl = side(ml, shakers[(12, 24)])
    q = field.modal(f); e = field.fn > 1
    hq = q[:, :, None] * field.drive[None]; cov = np.real(through(hq, sf).sum(0))
    ms = np.einsum('pm,mn,pn->p', fibf, cov, fibf).reshape(-1, 8); r = 8 * np.arange(len(ms)) + ms.argmax(1)
    field.rows, lab.rows = fibf[r], fibl[r]
    sets = {'square': (12, 12), 'over': (12, 24)}
    ctl = {k: np.array([pos[int(d)] for d in ctrls[v[1]]]) for k, v in sets.items()}
    used = set(ctl['square']) | set(ctl['over']); h = np.array([pos[int(d)] for d in held])
    interior = np.array([k for k in range(len(allc)) if k not in used])
    return dict(f=f, field=field, lab=lab, sf=sf, rng=np.random.default_rng(1000 + seed),
                interior=interior, held=h, axis=np.arange(len(allc)) % 3, controls=ctl,
                lab_shapes={k: ml.Phi[shakers[v]].T for k, v in sets.items()}, xyz=None)


def lab_of(case, name):
    if 'lab_shapes' not in case:
        return case['lab']
    s = case['lab'].changed(); s.drive = case['lab_shapes'][name]; s.cache = None; return s


def own_of(case):
    """A test on the structure that made the reference, with the drives that made it: the whole box
    in its field state (box model), or the suspended frame with its 12 shakers (frames)."""
    if 'lab_shapes' not in case:
        return case['field'], case['sf']
    return lab_of(case, 'over'), forces(case['rng'], case['f'], 12)
