"""Shared mathematics of the damage study. SIMULATED, linear, exact matrices (no estimation noise).

Convention: S[f] = E[x x^H] for axis accelerations x, one-sided per Hz; a response r = t.x has the
density t S t^H. Matrices are arrays (lines, axes, axes); stress rows t are (rows, axes, lines).

The combination rule, for exponent b, p = b/2, event exposures T_e and test time T, w_e = T_e/T:
a response y = n^H x of the axes needs the density  t(n) = (sum_e w_e (n^H S_e n)^p)^(1/p)
for equal narrowband damage line by line. `target` is that; the candidates are matrices that try to
give n^H S n = t(n) for every n at once, which no one matrix does unless b = 2 or the events are alike.

Copyright 2026 Kevin Cross. MIT license."""
import os
for _v in ('OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np
from math import gamma as G_

WORK = os.environ.get('DAMAGE_WORK', 'work')
RES = os.environ.get('DAMAGE_RESULTS', 'results')
TWO_PI = 2 * np.pi
B = 7.5


# ------------------------------------------------------------------ structures
class Structure:
    """Field: modes with base motion `base` (6, modes), driven rows `drive` (nodes, 3, modes), stress.
    Lab: rigid-base modes with participation `gamma` (6, modes) and stress per modal displacement."""

    def __init__(self, name, df=1.0, axes=3):
        d = np.load(f'{WORK}/model_{name}.npz')
        self.name, self.f, self.axes = name, np.arange(20.0, 2000.0 + df / 2, df), axes
        self.df = df
        for k in d.files:
            setattr(self, k, d[k])
        scale = np.r_[1, 1, 1, [1 / float(self.radius)] * 3]     # rotations as motion at the feet's radius
        self.gamma_s = (self.gamma * scale[:, None])[:axes]
        self.base_s = (self.base / scale[:, None])[:axes]
        self.points, self.comps = self.lab_stress.shape[:2]
        self.t = self.rows()
        self.forms = forms(self.t)
        self.powers = np.stack([self.f ** k for k in (0, 1, 2, 4)], 1)

    def rows(self, fn=None, zeta=None):
        """Stress per unit base acceleration: (points*comps, axes, lines)."""
        fn = self.lab_fn if fn is None else fn
        zeta = self.lab_zeta if zeta is None else zeta
        w, wn = TWO_PI * self.f, TWO_PI * fn[:, None]
        h = -1.0 / (wn ** 2 - w ** 2 + 2j * zeta[:, None] * wn * w)
        s = self.lab_stress.reshape(-1, len(fn))
        return np.einsum('sm,am,mf->saf', s, self.gamma_s, h, optimize=True)

    def field(self, drive_rows, force):
        """force (inputs, sources, lines) at modal rows drive_rows (inputs, modes): base motion factor
        (axes, sources, lines) and stress factor (points*comps, sources, lines)."""
        w, wn = TWO_PI * self.f, TWO_PI * self.field_fn[:, None]
        h = 1.0 / (wn ** 2 - w ** 2 + 2j * self.field_zeta[:, None] * wn * w)
        q = np.einsum('im,isf->msf', drive_rows, force, optimize=True) * h[:, None]
        X = np.einsum('am,msf->asf', self.base_s, -w ** 2 * q, optimize=True)
        flex = self.field_fn > 1.0
        s = self.field_stress.reshape(-1, len(self.field_fn))[:, flex]
        return X, np.einsum('xm,msf->xsf', s, q[flex], optimize=True)


# ------------------------------------------------------------------ missions
def spectra(rng, f, n):
    lf, out = np.log10(f), np.zeros((n, f.size))
    for k in range(n):
        s = rng.uniform(-1, 1) * (lf - 2.3)
        for _ in range(3):
            s = s + rng.uniform(-.6, .6) * np.exp(-.5 * ((lf - rng.uniform(1.3, 3.3)) / rng.uniform(.1, .4)) ** 2)
        out[k] = 10 ** s / np.mean(10 ** s)
    return out


def event(st, rng, forces=6, sources=3, own_share=0.1):
    at = rng.choice(st.drive.shape[0], forces, replace=False)
    d = rng.standard_normal((forces, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
    rows = np.einsum('ik,ikm->im', d, st.drive[at])
    mix = rng.standard_normal((forces, sources)); tau = rng.uniform(0, 1e-3, (forces, sources))
    force = np.zeros((forces, sources + forces, st.f.size), complex)
    force[:, :sources] = (mix[:, :, None] * np.exp(-1j * TWO_PI * st.f * tau[:, :, None])
                          * np.sqrt(spectra(rng, st.f, sources))[None])
    own = np.sqrt(own_share * (mix ** 2).sum(1))[:, None] * np.sqrt(spectra(rng, st.f, forces))
    force[np.arange(forces), sources + np.arange(forces)] = own
    return st.field(rows, force)


def mission_coherent(st, seed):
    """Each event one source at one place (its motion one direction per line, coherence near one); the
    direction changes from event to event."""
    return mission(st, seed, make=lambda s, r: event(s, r, forces=1, sources=1, own_share=0.01), stream=5)


def mission(st, seed, events=4, spread_db=3.0, make=event, stream=4):
    rng = np.random.default_rng([stream, seed])
    S, Z, T = [], [], np.exp(rng.uniform(np.log(1.0), np.log(100.0), events)) * 3600
    for e in range(events):
        X, Y = make(st, rng)
        g = np.sqrt((T[e] / T.sum()) ** (-2 / B) / ((np.abs(X[:3]) ** 2).sum() * st.df)
                    * 10 ** (spread_db * rng.standard_normal() / 10))
        S.append(np.einsum('asf,bsf->fab', g * X, np.conj(g * X)))
        Z.append(g * Y)
    return dict(S=np.array(S), T=T, field=Z, seed=seed)


# ------------------------------------------------------------------ damage
def forms(t):
    """The quadratic form of each row as real coefficients on `parts(S)`: (rows, axes^2, lines), so a
    response's spectral moments are one matrix product."""
    n = t.shape[1]
    out = np.empty((t.shape[0], n * n, t.shape[2]), np.float32 if n > 3 else float); k = 0
    for i in range(n):
        for j in range(i, n):
            c = t[:, i] * np.conj(t[:, j])
            out[:, k] = c.real * (1 if i == j else 2); k += 1
            if j > i:
                out[:, k] = -2 * c.imag; k += 1
    return out


def parts(S):
    """(axes^2, lines): the real numbers of a Hermitian matrix, in the order of `forms`."""
    n, out = S.shape[-1], []
    for i in range(n):
        for j in range(i, n):
            out.append(S[:, i, j].real)
            if j > i:
                out.append(S[:, i, j].imag)
    return np.array(out)


def st_moments(st, S, t=None):
    F = st.forms if t is None else forms(t)
    s = parts(S)
    M = F.reshape(F.shape[0], -1) @ (s[:, :, None] * st.powers[None]).reshape(-1, 4).astype(F.dtype)
    return tuple(np.maximum(M[:, k].astype(float) * st.df, 1e-300) for k in range(4))


def quad(t, S):
    """Real density of each stress row: (rows, lines)."""
    return np.maximum(np.einsum('xaf,fab,xbf->xf', t, S, np.conj(t), optimize=True).real, 0)


def moments(g, f, df):
    return tuple(np.maximum((g * f ** k).sum(1) * df, 1e-300) for k in (0, 1, 2, 4))


def rate_narrow(m, b=B):
    m0, _, m2, _ = m
    return np.sqrt(m2 / m0) * (2 * m0) ** (b / 2) * G_(1 + b / 2)


def rate_dirlik(m, b=B):
    m0, m1, m2, m4 = m
    g = m2 / np.sqrt(m0 * m4); xm = m1 / m0 * np.sqrt(m2 / m4)
    D1 = 2 * (xm - g ** 2) / (1 + g ** 2)
    R = (g - xm - D1 ** 2) / (1 - g - D1 + D1 ** 2)
    D2 = (1 - g - D1 + D1 ** 2) / (1 - R); D3 = 1 - D1 - D2
    Q = 1.25 * (g - D3 - D2 * R) / D1
    return np.sqrt(m4 / m2) * m0 ** (b / 2) * (D1 * Q ** b * G_(1 + b) + np.sqrt(2) ** b * G_(1 + b / 2)
                                              * (D2 * np.abs(R) ** b + D3))


RATES = {'dirlik': rate_dirlik, 'narrowband': rate_narrow}


def damage(st, S, T, t=None, b=B, rate='dirlik'):
    """(points, comps): damage of a matrix held for T seconds."""
    return T * RATES[rate](st_moments(st, S, t), b).reshape(-1, st.comps)


def sigma_nu(st, S, t=None):
    m = st_moments(st, S, t)
    return np.sqrt(m[0]).reshape(-1, st.comps), np.sqrt(m[2] / m[0]).reshape(-1, st.comps)


def level_db(ratio, b=B):
    return 20 / b * np.log10(ratio)


# ------------------------------------------------------------------ candidates: (S_e, w, b) -> S
def directions(n, count, seed, complex_=False):
    r = np.random.default_rng([44, n, seed])
    d = r.standard_normal((count, n)) + (1j * r.standard_normal((count, n)) if complex_ else 0)
    d = np.concatenate([np.eye(n), d])
    return d / np.linalg.norm(d, axis=1, keepdims=True)


def along(S, d):
    """d^H-form density: (directions, lines) of response row d."""
    return forms(d.astype(complex)[:, :, None])[:, :, 0].astype(float) @ parts(S)


def target(Se, w, d, b=B):
    p = b / 2
    return (sum(wi * np.maximum(along(S, d), 0) ** p for wi, S in zip(w, Se))) ** (1 / p)


def average(Se, w):
    return np.einsum('e,efab->fab', w / w.sum(), Se)


def shape(S):
    """Normalized matrix: unit diagonal, coherence and phase kept."""
    d = np.sqrt(np.einsum('faa->fa', S).real)
    return S / (d[:, :, None] * d[:, None, :])


def scaled(C, g):
    r = np.sqrt(g)
    return C * r[:, :, None] * r[:, None, :]


def per_axis_levels(Se, w, b=B):
    return target(Se, w, np.eye(Se.shape[-1]), b).T                              # (lines, axes)


def c_per_axis(Se, w, b=B):
    return scaled(shape(average(Se, w)), per_axis_levels(Se, w, b))


def c_no_cross(Se, w, b=B):
    return scaled(np.broadcast_to(np.eye(Se.shape[-1]), Se.shape[1:]).astype(complex), per_axis_levels(Se, w, b))


def c_principal(Se, w, b=B):
    _, U = np.linalg.eigh(average(Se, w))
    lam = np.einsum('fak,efab,fbk->efk', np.conj(U), Se, U, optimize=True).real
    p = b / 2
    g = np.einsum('e,efk->fk', w, np.maximum(lam, 0) ** p) ** (1 / p)
    return np.einsum('fak,fk,fbk->fab', U, g, np.conj(U))


def c_sum(Se, w, b=B):
    return np.einsum('e,efab->fab', w ** (2 / b), Se)


def _basis(n, complex_):
    out = []
    for i in range(n):
        for j in range(i, n):
            m = np.zeros((n, n), complex); m[i, j] = m[j, i] = 1; out.append(m)
            if complex_ and j > i:
                m = np.zeros((n, n), complex); m[i, j] = 1j; m[j, i] = -1j; out.append(m)
    return np.array(out)


def fit_directional(Se, w, b=B, count=None, complex_=False, seed=0, targets=None):
    """Least squares on n^H S n / t(n) = 1 over directions, line by line. With real directions only the real
    part is seen; the quadrature part is then the average's, carried by congruence so S stays realizable."""
    n = Se.shape[-1]
    d = directions(n, count or (60 if n == 3 else 400), seed, complex_)
    t = target(Se, w, d, b) if targets is None else targets(d)
    Bk = _basis(n, complex_)
    A = np.einsum('na,kab,nb->nk', d, Bk, np.conj(d)).real                        # (dirs, unknowns)
    Aw = A[:, :, None] / t[:, None, :]
    N = np.einsum('nkf,nlf->fkl', Aw, Aw); y = np.einsum('nkf->fk', Aw)
    c = np.linalg.solve(N, y[..., None])[..., 0]
    S = np.einsum('fk,kab->fab', c, Bk)
    lam, U = np.linalg.eigh(S); clipped = float((lam[:, 0] < 0).mean())
    lam = np.maximum(lam, 1e-9 * lam[:, -1:])
    S = np.einsum('fak,fk,fbk->fab', U, lam, np.conj(U))
    if not complex_:
        L, V = np.linalg.eigh(average(Se, w).real)
        inv = np.einsum('fak,fk,fbk->fab', V, 1 / np.sqrt(np.maximum(L, 1e-12 * L[:, -1:])), V)
        root = np.einsum('fak,fk,fbk->fab', U.real, np.sqrt(lam), U.real)
        K = inv @ average(Se, w).imag @ inv
        S = S.real + 1j * (root @ K @ root)
        S = (S + np.conj(np.swapaxes(S, 1, 2))) / 2
    fit_directional.clipped = clipped
    return S


def cover(S, Se, w, b=B, complex_=True, count=None, seed=99):
    """Each line scaled by one factor until n^H S n = t(n) at the direction where it falls furthest short."""
    n = Se.shape[-1]
    d = directions(n, count or (400 if n == 3 else 3000), seed, complex_)
    k = (target(Se, w, d, b) / np.maximum(along(S, d), 1e-300)).max(0)
    return S * k[:, None, None]


CANDIDATES = {
    'per_axis_avg_coherence': c_per_axis,
    'per_axis_no_cross': c_no_cross,
    'principal': c_principal,
    'directional_fit': lambda Se, w, b=B: fit_directional(Se, w, b),
    'directional_fit_complex': lambda Se, w, b=B: fit_directional(Se, w, b, complex_=True),
    'directional_covering': lambda Se, w, b=B: cover(fit_directional(Se, w, b, complex_=True), Se, w, b),
    'exposure_weighted_sum': c_sum,
    'sum_lowered_to_touch': lambda Se, w, b=B: cover(c_sum(Se, w, b), Se, w, b),
}


def one_axis_at_a_time(st, Se, w, T, b=B, rate='dirlik', t=None):
    g = per_axis_levels(Se, w, b); out = 0
    for a in range(Se.shape[-1]):
        S = np.zeros_like(Se[0]); S[:, a, a] = g[:, a]
        out = out + damage(st, S, T, t=t, b=b, rate=rate)
    return out


# ------------------------------------------------------------------ equivalence on stress through a model
def third_octaves(f):
    k = np.floor(3 * np.log2(f / f[0])).astype(int)
    return k


def fit_on_stress(st, Se, Te, T, t, train, b=B, ridge=0.01):
    """The mixture sum_e a_e(band) S_e that gives the service damage at the training points through the model
    whose stress rows are `t`. Narrowband damage while fitting, each point's own worst component; starts at
    the exposure-weighted sum, with a light pull toward it (dB^2)."""
    from scipy.optimize import least_squares
    band = third_octaves(st.f); nb = band.max() + 1; E = len(Se)
    want = sum(damage(st, S, Ti, t=t, b=b, rate='narrowband') for S, Ti in zip(Se, Te))[train]
    comp = want.argmax(1); want = want.max(1)
    tt = t.reshape(st.points, st.comps, st.axes, -1)[train, comp]
    a0 = (Te / T) ** (2 / b)
    g = np.array([np.maximum(np.einsum('xkf,kf->xf', forms(tt), parts(S)), 0) * a for S, a in zip(Se, a0)])                       # (E, train, lines)
    M0 = np.zeros((len(train), E, nb)); M2 = np.zeros_like(M0)
    for k in range(nb):
        s = band == k
        M0[:, :, k] = g[:, :, s].sum(2).T * st.df; M2[:, :, k] = (g[:, :, s] * st.f[s] ** 2).sum(2).T * st.df
    M0, M2 = M0.reshape(len(train), -1), M2.reshape(len(train), -1)
    c, goal = 10 / np.log(10), np.log(want / T / (2 ** (b / 2) * G_(1 + b / 2)))

    def fun(x):
        a = 10 ** (x / 10); m0, m2 = M0 @ a, M2 @ a
        lev = (.5 * np.log(m2) + (b / 2 - .5) * np.log(m0) - goal) * 2 / b * c    # dB of level
        J = ((.5 * M2 / m2[:, None] + (b / 2 - .5) * M0 / m0[:, None]) * a) * 2 / b
        return np.r_[lev, np.sqrt(ridge) * x], np.r_[J, np.sqrt(ridge) * np.eye(x.size)]
    r = least_squares(lambda x: fun(x)[0], np.zeros(E * nb), jac=lambda x: fun(x)[1], max_nfev=60)
    a = (10 ** (r.x / 10)).reshape(E, nb) * a0[:, None]
    return np.einsum('ef,efab->fab', a[:, band], Se)


def summary(e, dmg):
    """Error statistics in dB over points: all, and the tenth of the points with the most service damage."""
    top = np.argsort(dmg)[::-1][:max(1, len(dmg) // 10)]
    q = lambda v: dict(median=float(np.median(v)), p5=float(np.percentile(v, 5)), p95=float(np.percentile(v, 95)),
                       least=float(v.min()), most=float(v.max()), sd=float(v.std()), under1=float((v < -1).mean()))
    return dict(all=q(e), top=q(e[top]), worst_point=float(e[top[0]]))
