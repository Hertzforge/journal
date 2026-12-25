"""layouts, fits, errors and checks, in closed form on expected spectra. SIMULATED.

Fits. `f1.0`, `f1.5`, `f2.0`: the package's expansion (modes within that factor of the band, and rigid ones;
pseudo-inverse, or Tikhonov 0.001 where the gauges do not resolve them). `prior`: a = Phi q + e with q of
covariance P (the model under evenly spread forces) and e of 10 percent of the gauges' mean prior variance as
rms, plus the noise floor; q_hat = P Phi' (Phi P Phi' + R)^-1 a (Gaussian conditioning, derived).
"""
import numpy as np

from hertzforge.core import field_to_lab as ftl

FITS = ('f1.0', 'f1.5', 'f2.0', 'prior')
WEIGHT = 0.001
FLOOR = 1e-4                    # the noise floor over the mean ASD of the candidates
TWO_PI = 2 * np.pi


def _quad(x, c):
    """x c x' on the diagonal, a row of x at a time"""
    return ((x @ c) * x).sum(1)


def bands_of(st):
    return [(k, lo, hi) for k, e in st.bands.items() for lo, hi in zip(e[:-1], e[1:])]


def lines(st):
    return np.arange(st.span[0], st.span[1], st.df)


class Flight:
    """One unit under one set of loads. q: (modes, lines, 2 x forces), real and imaginary parts side by side, so a
    real row x of the modes has the autospectrum sum (x q)^2 on each line."""

    def __init__(self, st, unit, rng):
        f = lines(st)
        w = TWO_PI * f[None]
        k, u, g = st.loads(rng)
        b = np.einsum('kim,ki->mk', unit.force[k], u) * np.sqrt(g)
        wn = TWO_PI * unit.f[:, None]
        h = -w ** 2 / (wn ** 2 - w ** 2 + 2j * unit.z[:, None] * wn * w)
        q = h[:, :, None] * b[:, None, :]
        self.q = np.concatenate([q.real, q.imag], axis=2)
        self.q32 = self.q.astype(np.float32)
        self.unit, self.f, self.st = unit, f, st
        self.w4 = 1 / (TWO_PI * f) ** 4
        self.where = [np.flatnonzero((f >= lo) & (f < hi)) for _k, lo, hi in bands_of(st)]
        m = len(unit.f)
        self.cov, self.dcov = [], []
        for at in self.where:
            x = self.q[:, at].reshape(m, -1)
            y = (self.q[:, at] * np.sqrt(self.w4[at])[None, :, None]).reshape(m, -1)
            self.cov.append(x @ x.T)
            self.dcov.append(y @ y.T)
        c = unit.c.reshape(-1, m)
        total = (c @ self.q.reshape(m, -1)) ** 2
        self.mean = total.sum() / len(c) / len(f)


class Prior:
    """the model under evenly spread forces, by band: P of modal acceleration, X of displacement with it"""

    def __init__(self, st, model):
        f = lines(st)
        w = TWO_PI * f[None]
        wn = TWO_PI * model.f[:, None]
        h = -w ** 2 / (wn ** 2 - w ** 2 + 2j * model.z[:, None] * wn * w)
        phi = model.force.reshape(-1, len(model.f))
        load = phi.T @ phi
        c = model.c.reshape(-1, len(model.f))
        self.mean = _quad(c, np.real(h @ h.conj().T) * load).mean() / len(f)
        self.p, self.x, self.d = [], [], []
        for _k, lo, hi in bands_of(st):
            at = (f >= lo) & (f < hi)
            hh, i2 = h[:, at], 1 / w[0, at] ** 2
            self.p.append(np.real(hh @ hh.conj().T) * load)
            self.x.append(-np.real((hh * i2) @ hh.conj().T) * load)
            self.d.append(np.real((hh * i2 ** 2) @ hh.conj().T) * load)


def counts(st, model, prior):
    """per band: modes inside; fitted by each factor; eigenvalues holding 99 percent of the held-out points' band
    covariance; modes from 0 Hz to the band's top"""
    out = []
    t = model.t.reshape(-1, len(model.f))
    for (k, lo, hi), p in zip(bands_of(st), prior.p):
        ev = np.sort(np.linalg.eigvalsh(t @ p @ t.T))[::-1]
        out.append(dict(partition=k, low=lo, high=hi, inside=int(((model.f >= lo) & (model.f < hi)).sum()),
                        **{f'fit{x}': len(ftl.ModeRule(factor=x).pick(model.f, lo, hi)) for x in (1.0, 1.5, 2.0)},
                        rank99=int(np.searchsorted(np.cumsum(ev) / ev.sum(), 0.99) + 1),
                        cumulative=int((model.f < hi).sum())))
    return out


# ---- layouts: arrays of candidate DOFs (3 k + axis), whole points unless uniaxial ------------------

def triax(points):
    return (3 * np.asarray(sorted(points))[:, None] + np.arange(3)).reshape(-1)


def by_ei(st, model, n, band=None, factor=1.5, uniaxial=False):
    if band is None:
        bands, rule = [st.span], ftl.ModeRule(factor=1.0)
    else:
        bands, rule = [band], ftl.ModeRule(factor=factor)
    shapes = model.c.reshape(-1, len(model.f)) if uniaxial else model.c
    try:
        got = ftl.choose_points(shapes, n, model.f, bands, rule).points
    except ValueError:
        # the package refuses when the modes are not independent at the candidates (host modes that move the article
        # alike) or at so few gauges: plan for the leading independent shapes instead, those over 1 percent of the first
        use = np.unique(np.concatenate([rule.pick(model.f, *x) for x in bands]))
        _u, s, vt = np.linalg.svd(model.c.reshape(-1, len(model.f))[:, use], full_matrices=False)
        r = min(int((s > 0.01 * s[0]).sum()), (n if uniaxial else 3 * n) - (n <= 2))
        got = ftl.choose_points(shapes[..., use] @ vt[:r].T, n, np.arange(r) + 1.0, [(0.5, r + 1.0)],
                                ftl.ModeRule(factor=1.0)).points
    return np.array(got) if uniaxial else triax(got)


def by_stress(st, model, prior, most):
    """Greedy: each point added is the one that leaves the least stress variance unexplained, as a share of the prior
    one, summed over the loaded locations and the narrow bands. Returns the order of the points chosen."""
    use = [b for b, (k, _l, _h) in enumerate(bands_of(st)) if k == 'narrow']
    m = len(model.f)
    psi = model.s.reshape(-1, m)
    state = []
    for b in use:
        rows = _quad(psi, prior.d[b]).reshape(len(model.s), -1).sum(1)
        keep = np.repeat(rows >= np.median(rows), model.s.shape[1])
        scale = np.repeat(rows, model.s.shape[1])[keep]
        w = (psi[keep] / scale[:, None]).T @ psi[keep] / (keep.sum() / model.s.shape[1])
        c = model.c.reshape(-1, m)
        r = 0.01 * _quad(c, prior.p[b]).sum() / len(c)
        state.append([prior.p[b].copy(), prior.x[b].copy(), w, r])
    chosen = []
    while len(chosen) < most:
        gain = np.zeros(len(model.c))
        for p, x, w, r in state:
            cp = model.c @ p                                       # (nc,3,m)
            k = np.einsum('aim,ajm->aij', cp, model.c) + r * np.eye(3)
            cx = model.c @ x.T                                     # cov(gauge, displacement)
            g = np.einsum('aim,mn,ajn->aij', cx, w, cx)
            gain += np.einsum('aij,aji->a', np.linalg.inv(k), g)
        gain[chosen] = -np.inf
        best = int(np.argmax(gain))
        chosen.append(best)
        for s in state:
            p, x, _w, r = s
            c = model.c[best]
            k = np.linalg.inv(c @ p @ c.T + r * np.eye(3))
            cp, cx = c @ p, c @ x.T
            s[0], s[1] = p - cp.T @ k @ cp, x - cx.T @ k @ cp
    return chosen


# ---- fits ------------------------------------------------------------------------------------------

def _fit(phi):
    """as the package: (inverse, condition)"""
    s = np.linalg.svd(phi, compute_uv=False)
    if (s > s[0] * max(phi.shape) * np.finfo(float).eps).sum() == phi.shape[1]:
        return np.linalg.pinv(phi), s[0] / s[-1]
    lam = WEIGHT * s[0] ** 2
    return phi.T @ np.linalg.inv(phi @ phi.T + lam * np.eye(len(phi))), np.inf


class Fitted:
    """per band, for one fit at one layout: modes used, g (modes, channels), condition, and the rows that predict
    each channel from the other points"""

    def __init__(self, st, model, prior, dofs, fit, check=True, only=None):
        m = len(model.f)
        phi = model.c.reshape(-1, m)[dofs]
        point = dofs // 3
        groups = [np.flatnonzero(point == p) for p in np.unique(point)]
        self.fit, self.bands = fit, []
        nl = [int(((lines(st) >= lo) & (lines(st) < hi)).sum()) for _k, lo, hi in bands_of(st)]
        for b, (_k, lo, hi) in enumerate(bands_of(st)):
            if only is not None and b != only:
                self.bands.append(None)
                continue
            left = np.full((len(dofs), len(dofs)), np.nan)
            if fit == 'prior':
                p = prior.p[b]
                a = phi @ p @ phi.T
                all_c = _quad(model.c.reshape(-1, m), p).mean()
                inv = np.linalg.inv(a + (0.01 * all_c + FLOOR * prior.mean * nl[b]) * np.eye(len(a)))
                use, g, gd, cond = np.arange(m), p @ phi.T @ inv, prior.x[b] @ phi.T @ inv, np.nan
                if check and len(groups) > 1:
                    for at in groups:                       # a - K_ii^-1 (K a), exact leaving out
                        left[at] = -np.linalg.solve(inv[np.ix_(at, at)], inv[at])
                        left[np.ix_(at, at)] = 0.0
            else:
                use = ftl.ModeRule(factor=float(fit[1:])).pick(model.f, lo, hi)
                sub = phi[:, use]
                g, cond = _fit(sub)
                gd = None
                off = np.eye(len(dofs)) - sub @ g
                if check and len(groups) > 1 and np.isfinite(cond) and min(
                        np.linalg.eigvalsh(off[np.ix_(at, at)])[0] for at in groups) > 1e-6:
                    for at in groups:                       # the rest resolve the modes: exact, from the one fit
                        left[at] = -np.linalg.solve(off[np.ix_(at, at)], off[at])
                        left[np.ix_(at, at)] = 0.0
                elif check and len(groups) > 1:
                    for at in groups:
                        rest = np.setdiff1d(np.arange(len(dofs)), at)
                        left[at] = 0.0
                        left[np.ix_(at, rest)] = sub[at] @ _fit(sub[rest])[0]
            self.bands.append((use, g, gd, cond, left))


def db(a, b):
    with np.errstate(divide='ignore', invalid='ignore'):
        return 10 * np.log10(a / b)


def rms(x):
    x = np.abs(x)
    return float(np.sqrt(np.mean(x ** 2)))


COLUMNS = ('level', 'level95', 'line', 'stress', 'stress95', 'peak', 'loo_line', 'loo_line_worst', 'loo_level',
           'loo_level_worst', 'cond', 'level_loud', 'loo_level_loud', 'loo_misfit')


class Truth:
    """what one flight does at the held-out points and the stress locations, by band (computed once a flight)"""

    def __init__(self, st, fl):
        u = fl.unit
        m = len(u.f)
        self.t = u.t.reshape(-1, m)
        self.level = [_quad(self.t, c) for c in fl.cov]
        self.line = [((self.t @ fl.q[:, at].reshape(m, -1)).reshape(len(self.t), len(at), -1) ** 2).sum(2)
                     if k == 'narrow' else None for at, (k, _l, _h) in zip(fl.where, bands_of(st))]
        self.stress = []
        for d in fl.dcov:
            v = _quad(u.s.reshape(-1, m), d).reshape(len(u.s), -1)
            self.stress.append(v.sum(1) if st.stress == 'sum' else v.max(1))


def score(st, model, fl, truth, fitted, dofs, seen, noise, full=True, by_lines=True):
    """One row of COLUMNS a band. `seen` (channels, unit's modes): the unit's shapes as the gauges read them, with
    their gain and alignment. `noise` the floor a line."""
    m = len(model.f)
    mu = len(fl.unit.f)
    t = model.t.reshape(-1, m)
    out = np.full((len(fitted.bands), len(COLUMNS)), np.nan)
    narrow = [k == 'narrow' for k, _l, _h in bands_of(st)]
    for b, band in enumerate(fitted.bands):
        if band is None:
            continue
        use, g, gd, cond, left = band
        at, c = fl.where[b], fl.cov[b]
        tg = t[:, use] @ g
        x = tg @ seen
        own = noise * (tg ** 2).sum(1)
        e = db(_quad(x, c) + own * len(at), truth.level[b])
        out[b, 0], out[b, 1] = rms(e), np.percentile(np.abs(e), 95)
        out[b, 11] = rms(e[truth.level[b] >= np.median(truth.level[b])])
        if model.s is not None:
            if gd is None:
                sg = model.s[:, :, use].reshape(-1, len(use)) @ g
                y, cc, n = sg @ seen, fl.dcov[b], noise * fl.w4[at].sum()
            else:
                sg = model.s.reshape(-1, m) @ gd
                y, cc, n = sg @ seen, c, noise * len(at)
            v = (_quad(y, cc) + n * (sg ** 2).sum(1)).reshape(len(model.s), -1)
            v = v.sum(1) if st.stress == 'sum' else v.max(1)
            w = truth.stress[b]
            es = db(v, w)[w >= np.median(w)]
            out[b, 3], out[b, 4], out[b, 5] = rms(es), np.percentile(np.abs(es), 95), db(v.max(), w.max())
        out[b, 10] = cond
        if not full:
            continue
        by_line = by_lines and narrow[b]                         # line by line for the narrow bands only: it is most of the cost
        if by_line:
            q = fl.q32[:, at].reshape(mu, -1)
            line = ((x.astype(np.float32) @ q).reshape(len(x), len(at), -1) ** 2).sum(2) + own[:, None]
            out[b, 2] = rms(db(line, truth.line[b]))
        if np.isnan(left).any():
            continue
        pred = left @ seen
        power = _quad(seen, c) + noise * len(at)
        e = db(_quad(pred, c) + noise * len(at) * (left ** 2).sum(1), power)
        out[b, 8], out[b, 9], out[b, 12] = rms(e), np.abs(e).max(), rms(e[power >= np.median(power)])
        # the share of the gauges' mean square the rest do not explain, phase and all
        off = left - np.eye(len(left))
        out[b, 13] = (_quad(off @ seen, c).sum() + noise * len(at) * (off ** 2).sum()) / power.sum()
        if by_line:
            got = ((pred.astype(np.float32) @ q).reshape(len(left), len(at), -1) ** 2).sum(2) + noise * (left ** 2).sum(1)[:, None]
            had = ((seen.astype(np.float32) @ q).reshape(len(left), len(at), -1) ** 2).sum(2) + noise
            e = np.sqrt((db(got, had) ** 2).mean(1))
            out[b, 6], out[b, 7] = rms(e), e.max()
    return out


def reading(unit, dofs, rng, gain=0.03, tilt=3.0):
    """the unit's shapes at the gauges as read: each point's axes turned by small angles, each channel's gain off"""
    m = len(unit.f)
    a = np.radians(tilt) * rng.standard_normal((len(unit.c), 3))
    g = 1 + gain * rng.standard_normal((len(unit.c), 3))
    turn = np.zeros((len(unit.c), 3, 3)) + np.eye(3)
    for (i, j, k, s) in ((0, 1, 2, -1), (0, 2, 1, 1), (1, 2, 0, -1)):
        turn[:, i, j] += s * a[:, k]
        turn[:, j, i] -= s * a[:, k]
    c = np.einsum('kij,kjm->kim', turn, unit.c) * g[:, :, None]
    return c.reshape(-1, m)[dofs]
