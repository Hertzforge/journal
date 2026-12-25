"""The candidate specifications: what each reads from a reference event, and how a pulse set is made to it."""
import numpy as np
from q5lib import *
from hertzforge.core import shock_synthesis
from hertzforge.core.data import ShockSpecification
from hertzforge.core.table_coordinates import RigidGeometry, Sensor, fit_rigid

WINDOW = 0.030      # s, the time the wavelets are spread over: about the events' own TE


def quarter(g):
    return np.round(g.fs / (4 * g.f)).astype(int)


def starts(rng, g, n, S, shared):
    """Random wavelet starts (n, J, S). S = 1: one wavelet a channel and point. S = 4: two trains, each with
    a second wavelet a quarter period later, so any phase between channels can be made in either train."""
    J = len(g.f); top = int(WINDOW * g.fs); q = quarter(g)
    if S == 1:
        a = rng.integers(0, top, (1 if shared else n, J, 1))
    else:
        two = rng.integers(0, top, (1 if shared else n, J, 2)); a = np.stack([two[..., 0], two[..., 0] + q, two[..., 1], two[..., 1] + q], -1)
    return np.broadcast_to(a, (n, J, S)).copy()


def lag_and_sign(a, b, most):
    """The delay of b after a (samples, within `most`) and the sign, where the size of their correlation is largest."""
    L = 1 << int(np.ceil(np.log2(2 * a.shape[-1])))
    c = np.fft.irfft(np.conj(np.fft.rfft(a, L)) * np.fft.rfft(b, L), L)
    c = np.concatenate([c[-most:], c[:most + 1]]); k = int(np.abs(c).argmax())
    return k - most, 1 if c[k] >= 0 else -1


def centroid(x):
    e = x ** 2
    return (e @ np.arange(x.shape[1])) / e.sum(1)


def rigid_rows(m):
    n = len(m.xyz); fit = fit_rigid(RigidGeometry(tuple(Sensor(str(k), tuple(m.xyz[k]), tuple(m.axes[k])) for k in range(n)),
                                                  tuple(m.xyz.mean(0)), 'm/s**2', 'm'))
    return fit.rows(fit.resolved), fit.resolved


def package_pulse(g, S, duration=None, said=None):
    """The package's own synthesis, one channel at a time. Without a duration every wavelet is centred on one
    instant with one polarity; the package refuses an SRS with valleys that cannot be met that way (it is written
    for a shaped requirement, not one event's raw SRS), and the closest set of the same kind is made here instead.
    `said` collects 'package' or 'closest' and the residual per channel."""
    out, said = [], [] if said is None else said
    for k in range(S.shape[1]):
        spec = ShockSpecification(g.f, S[None, :, k], response_dof=[f'{k + 1}Z+'], ordinate_dim=['acceleration'])
        try:
            y = np.asarray(shock_synthesis.synthesize(spec, sample_rate=g.fs, duration=duration).history.ordinate[0], float)
            how = 'package'
        except ValueError:
            size = np.array([w.size for w in g.w[9]]); st = ((size.max() - size) // 2)[None, :, None]; how = 'closest'
            y = synthesize(g, 1 / S[:, k][:, None, None], np.ones((len(g.f), 1)), st, [9] * len(g.f), 0.15 * S[:, k][None, :, None], passes=30, fixed_sign=True).x[0]
            y = y[:np.flatnonzero(y)[-1] + 1]
        out.append(y); said.append((how, float(np.sqrt(np.mean(db(srs.maximax(y, g.f, g.fs, q=g.q) / S[:, k]) ** 2)))))
    n = max(map(len, out)); x = np.zeros((len(out), n))
    for k, o in enumerate(out):                                # centred on one instant across the channels too
        a = (n - len(o)) // 2 if duration is None else 0; x[k, a:a + len(o)] = o
    return x


CANDS = ('C0', 'C0q', 'C5', 'C1', 'C1b', 'C6', 'C2r', 'C2s', 'C2', 'C3', 'C3o')


def rows_for(kind, m, S):
    """(F, C, n): the directions the specification states an SRS in, always with the channels themselves."""
    g, n = m.g, S.shape[1]; own = scaled(np.eye(n), S); pairs, tag = pair_rows(n)
    add = {'C2': pairs, 'C2s': pairs[[t[2] > 0 for t in tag]], 'C3': pairs}.get(kind)
    out = [own] + ([scaled(add, S)] if add is not None else [])
    if kind == 'C3':
        u = np.random.default_rng(77).normal(size=(64, n)); out.append(scaled(u / np.linalg.norm(u, axis=1, keepdims=True), S))
    if kind == 'C2r':
        T, _ = rigid_rows(m); out.append(np.broadcast_to(T, (len(g.f), *T.shape)))
    if kind == 'C3o':
        u = m.modes_u[m.modes_f < 6000]; out.append(np.broadcast_to(u, (len(g.f), *u.shape)))
    return np.concatenate(out, 1)


def _make(kind, m, x, rng, U=None, target=None, S=None):
    """One pulse set that meets specification `kind` of event x (or the U and target given)."""
    g = m.g; n = S.shape[1] if x is None else len(x)
    if U is None:
        S = g.srs(x); U = rows_for(kind, m, S); target = combo(g.osc(x), U)
    counts = rng.choice(COUNTS, len(g.f)); J = len(g.f)
    if kind in ('C0', 'C5'):
        st = starts(rng, g, n, 1, False); A = rng.choice((-1, 1), (n, J, 1)) * S.T[:, :, None] * 0.15
    elif kind == 'C0q' or kind.startswith('C2') or kind.startswith('C3'):
        st = starts(rng, g, n, 4, kind != 'C0q'); A = rng.normal(size=(n, J, 4)) * S.T[:, :, None] * 0.1
    else:
        st = starts(rng, g, n, 1, True); sign = np.ones((n, J)); lag = np.zeros((n, J), int)
        if kind == 'C6':
            sign[:] = np.array([1 if x[0] @ c >= 0 else -1 for c in x])[:, None]
        if kind == 'C1':
            for k in range(1, n):
                d, s = lag_and_sign(x[0], x[k], int(0.005 * g.fs)); lag[k], sign[k] = d, s
        if kind == 'C1b':
            r = g.osc(x)
            for j in range(J):
                for k in range(1, n):
                    lag[k, j], sign[k, j] = lag_and_sign(r[j, 0], r[j, k], int(round(g.fs / (4 * g.f[j]))))
        st = st + lag[:, :, None]; st -= st.min()
        A = (rng.choice((-1, 1), J)[None] * sign)[:, :, None] * S.T[:, :, None] * 0.15
    made = synthesize(g, U, target, st, counts, A, passes=22, stop=0.5)
    if kind == 'C5':
        want = centroid(x); have = centroid(made.x); made.x = shift(made.x, np.round((want - want[0]) - (have - have[0])).astype(int), np.ones(n))
    return made


LIMIT = 1.5         # dB rms: a pulse set further than this from its own specification is not a pulse set that meets it


def make(kind, *a, rng, tries=4, **kw):
    """The first of up to `tries` random starts that lands within LIMIT of its specification, or None."""
    for _ in range(tries):
        made = _make(kind, *a, rng, **kw)
        if made.rms <= LIMIT:
            return made
    return made if tries < 0 else None
