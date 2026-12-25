"""Shared code of the first study. SIMULATED data only. Own derivations are marked."""
from __future__ import annotations
import json, os, sys
from pathlib import Path
import numpy as np
from scipy import integrate, optimize, special, stats

HERE = Path(__file__).resolve().parent
RESULTS = HERE / 'results'
LOCAL = Path(os.environ.get('Q1_LOCAL', HERE / 'models'))
LOCAL.mkdir(parents=True, exist_ok=True)
LINES = np.arange(100.0, 1900.1, 10.0)
IU = np.triu_indices(6, 1)
P = 0.90
BASE = dict(stiff=0.04, damp=0.25, common_db=2.0, each_db=1.5, kappa=(2.0, 3.0), jitter=5e-5)


def load_model(name):
    d = np.load(LOCAL / f'model_{name}.npz')
    return {k: d[k] for k in d.files}


# ---- the fleet
def draw_units(model, count, rng, s):
    """Each unit's modes: frequency (rad/s), damping, output and drive shapes."""
    w = 2 * np.pi * model['f']
    m = w.size
    e = rng.normal(size=(count, m, m)) * s['stiff'] / np.sqrt(2)
    e = (e + np.swapaxes(e, 1, 2)) / np.sqrt(2)          # off-diagonal sd stiff/root2, diagonal sd stiff
    lam, v = np.linalg.eigh(np.eye(m) * w ** 2 + e * w[:, None] * w[None, :])
    wn = np.sqrt(np.maximum(lam, 0))
    zeta = model['zeta'][None] * np.exp(s['damp'] * rng.normal(size=(count, m)))
    return wn, zeta, model['out'][None] @ v, model['drv'][None] @ v


def frf(unit, f):
    """Acceleration per force, units x lines x outputs x drives."""
    wn, zeta, out, drv = unit
    w = 2 * np.pi * np.asarray(f)[None, :, None]
    q = -w ** 2 / (wn[:, None] ** 2 - w ** 2 + 2j * zeta[:, None] * wn[:, None] * w)
    return np.einsum('uom,ulm,udm->ulod', out, q, drv, optimize=True)


def draw_inputs(nd, count, rng, s):
    level = 10 ** ((s['common_db'] * rng.normal(size=(count, 1))
                    + s['each_db'] * rng.normal(size=(count, nd))) / 20)
    a, b = s['kappa']
    kappa = rng.beta(a, b, size=count) if s.get('kappa_fixed') is None else np.full(count, s['kappa_fixed'])
    nominal = np.random.default_rng(77).uniform(0, 1e-3, nd)
    return level, kappa, nominal + s['jitter'] * rng.normal(size=(count, nd))


def roots(H, inputs, f):
    """R with G = R R^H, where cross term ab is X_a conj(X_b)."""
    level, kappa, tau = inputs
    shared = np.exp(-2j * np.pi * np.asarray(f)[None, :, None] * tau[:, None]) * level[:, None]
    own = H * level[:, None, None] * np.sqrt(1 - kappa)[:, None, None, None]
    one = np.einsum('ulod,uld->ulo', H, shared) * np.sqrt(kappa)[:, None, None]
    return np.concatenate([own, one[..., None]], axis=-1)


def fleet(model, count, seed, s=None, per_unit=1, f=LINES):
    """True matrices, flights x lines x 6 x 6. per_unit flights share a unit, in order."""
    s = {**BASE, **(s or {})}
    rng = np.random.default_rng(seed)
    out = []
    for start in range(0, count, 200):
        c = min(200, count - start)
        unit = draw_units(model, -(-c // per_unit), rng, s)
        H = np.repeat(frf(unit, f), per_unit, axis=0)[:c]
        R = roots(H, draw_inputs(model['drv'].shape[0], c, rng, s), f)
        out.append(R @ np.conj(np.swapaxes(R, -1, -2)))
    return np.concatenate(out).astype(np.complex64 if count > 500 else np.complex128)


def factor(G):
    """Cholesky factors; matrices the single-precision store left indefinite get 1e-5 of their diagonal added."""
    G = G.astype(complex)
    try:
        return np.linalg.cholesky(G)
    except np.linalg.LinAlgError:
        d = np.sqrt(np.real(np.einsum('...ii->...i', G)))
        C = G / d[..., :, None] / d[..., None, :]
        bad = np.linalg.eigvalsh(C)[..., 0] < 1e-6
        print('factor: raised', int(bad.sum()), 'of', bad.size, 'matrices', flush=True)
        C[bad] += 1e-5 * np.eye(6)
        return np.linalg.cholesky(C) * d[..., :, None]


def coherency(G):
    d = np.sqrt(np.real(np.einsum('...ii->...i', G)))
    return (G / d[..., :, None] / d[..., None, :])[..., IU[0], IU[1]]


def wishart(L, nd, rng):
    """Estimates from nd independent averages, by Bartlett's decomposition; L the Cholesky factors."""
    p = L.shape[-1]
    A = np.zeros(L.shape, complex)
    for i in range(p):
        A[..., i, i] = np.sqrt(rng.gamma(nd - i, size=L.shape[:-2]))
        for j in range(i):
            A[..., i, j] = (rng.normal(size=L.shape[:-2]) + 1j * rng.normal(size=L.shape[:-2])) / np.sqrt(2)
    X = L @ A
    return X @ np.conj(np.swapaxes(X, -1, -2)) / nd


# ---- tolerance factors
_K = {}


def k_two(n, nu, p=P, g=0.5):
    """Exact two-sided normal tolerance factor: mean of n, deviation with nu degrees of freedom."""
    key = (n, round(float(nu), 1), p, g)
    if key not in _K:
        nu_ = max(key[1], 1.0)
        z, wt = np.polynomial.hermite_e.hermegauss(60)
        wt = wt / wt.sum()
        r2 = stats.ncx2.ppf(p, 1, z ** 2 / n)            # the half width squared that holds p
        _K[key] = float(np.sqrt(optimize.brentq(
            lambda k2: np.sum(wt * stats.chi2.sf(nu_ * r2 / k2, nu_)) - g, 1e-3, 1e8)))
    return _K[key]


def k_joint(n, p=P, g=0.5, trials=4000):
    """Bivariate normal region factor squared, median content p; by simulation (own)."""
    key = ('j', n, p, g)
    if key not in _K:
        rng = np.random.default_rng(5)
        x = rng.normal(size=(trials, n, 2))
        m = x.mean(1)
        S = np.einsum('tni,tnj->tij', x - m[:, None], x - m[:, None]) / (n - 1)
        y = rng.normal(size=(3000, 2))
        d = y[None] - m[:, None]
        q = np.quantile(np.einsum('tyi,tij,tyj->ty', d, np.linalg.inv(S), d), p, axis=1)
        _K[key] = float(np.quantile(q, g))
    return _K[key]


# ---- transformations and noise (to first order)
def debiased_z(z, nd):
    """atanh magnitude less its first-order bias, coth(2z) / (2 (nd - 1)), not below zero."""
    z = np.maximum(z, 1e-9)
    return np.maximum(z - 1 / np.tanh(2 * z) / (2 * (nd - 1)), 0.0)


TRANSFORMS = {
    'squared': (lambda c: np.abs(c) ** 2, lambda y: np.clip(y, 0, 1)),
    'magnitude': (np.abs, lambda y: np.clip(y, 0, 1) ** 2),
    'atanh': (lambda c: np.arctanh(np.minimum(np.abs(c), 1 - 1e-12)), lambda y: np.tanh(np.maximum(y, 0)) ** 2),
    'logit': (lambda c: special.logit(np.clip(np.abs(c) ** 2, 1e-12, 1 - 1e-12)), special.expit),
}


def shrink(s2, nu):
    """Variances moderated toward their pool: moment fit of a scaled inverse chi-square prior."""
    shape = s2.shape
    s2 = np.maximum(s2.reshape(shape[0], -1), 1e-12)
    e = np.log(s2) - special.digamma(nu / 2) + np.log(nu / 2)
    extra = e.var(axis=1, ddof=1) - special.polygamma(1, nu / 2)
    out, dfs = np.empty_like(s2), np.empty(shape[0])
    for t in range(shape[0]):
        if extra[t] <= 1e-3:
            d0, s0 = 1e3, np.exp(e[t].mean())
        else:
            d0 = 2 * optimize.brentq(lambda a: special.polygamma(1, a) - extra[t], 1e-3, 1e6)
            d0 = min(d0, 1e3)
            s0 = np.exp(e[t].mean() + special.digamma(d0 / 2) - np.log(d0 / 2))
        out[t] = (d0 * s0 + nu * s2[t]) / (d0 + nu)
        dfs[t] = nu + d0
    return out.reshape(shape), dfs


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


# ---- the held-out fleet, cell by cell
class Held:
    """Content and interval score of intervals, exactly, from sorted held-out values."""

    def __init__(self, c):
        c = c.reshape(c.shape[0], -1)
        self.n, self.cells = c.shape
        x = np.sort(np.abs(c) ** 2, axis=0).T.astype(float)
        self.gx, self.gcum = (x + 2 * np.arange(self.cells)[:, None]).ravel(), self._cum(x)
        a = np.sort(np.angle(c), axis=0).T.astype(float)
        a = np.concatenate([a - 2 * np.pi, a, a + 2 * np.pi], axis=1)
        self.off = 40.0
        self.px, self.pcum = (a + self.off * np.arange(self.cells)[:, None]).ravel(), self._cum(a)

    @staticmethod
    def _cum(x):
        return np.concatenate([np.zeros((x.shape[0], 1)), np.cumsum(x, axis=1)], axis=1)

    def _find(self, xs, v, off, side):
        n = xs.size // self.cells
        at = np.arange(self.cells)
        return np.clip(np.searchsorted(xs, v + off * at, side) - n * at, 0, n)

    def magnitude(self, lo, hi):
        """lo, hi: ... x cells of squared coherence. Content and score."""
        at = np.arange(self.cells)
        i, j = self._find(self.gx, lo, 2.0, 'left'), self._find(self.gx, hi, 2.0, 'right')
        under = lo * i - self.gcum[at, i]
        over = (self.gcum[at, -1] - self.gcum[at, j]) - hi * (self.n - j)
        return (j - i) / self.n, hi - lo + 2 / (1 - P) * (under + over) / self.n

    def phase(self, c, h):
        at = np.arange(self.cells)
        h = np.minimum(h, np.pi)
        a, i = (self._find(self.px, v, self.off, 'left') for v in (c - np.pi, c - h))
        j, b = (self._find(self.px, v, self.off, 'right') for v in (c + h, c + np.pi))
        i, j = np.maximum(i, a), np.minimum(j, b)
        under = (c - h) * (i - a) - (self.pcum[at, i] - self.pcum[at, a])
        over = (self.pcum[at, b] - self.pcum[at, j]) - (c + h) * (b - j)
        return np.minimum((j - i) / self.n, 1.0), 2 * h + 2 / (1 - P) * (under + over) / self.n


# ---- joint region in the disk (own derivation: metric dz^2 + sinh(z)^2 dphi^2)
def to_disk(c, z=None):
    z = np.arctanh(np.minimum(np.abs(c), 1 - 1e-9)) if z is None else z
    return np.tanh(z / 2) * np.exp(1j * np.angle(c))


def log_at(p, m):
    u = (p - m) / (1 - np.conj(m) * p)
    r = np.minimum(np.abs(u), 1 - 1e-12)
    return 2 * np.arctanh(r) * np.exp(1j * np.angle(u))


def disk_mean(p, steps=15):
    m = p.mean(0)
    for _ in range(steps):
        v = log_at(p, m).mean(0)
        u = np.tanh(np.abs(v) / 2) * np.exp(1j * np.angle(v))
        m = (u + m) / (1 + np.conj(m) * u)
    return m


def save(name, obj):
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f'{name}.json').write_text(json.dumps(
        obj, indent=1, default=lambda v: v.tolist() if hasattr(v, 'tolist') else str(v)))
