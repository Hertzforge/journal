"""The envelopes of the second study and the arithmetic they share. Matrices are (..., n, n), Hermitian.

From the package (unchanged): `derive_limit_rebuild`, `derive_annex`, `tolerance_factor`.
This project's own derivation, for this study: `scaled`, `levels_bound`, `response_set`.
`least_trace` uses the known fixed-point iteration for the dual problem (minimum-error
discrimination of quantum states: least trace K with K >= every p_j rho_j), then makes the answer
dominate exactly by adding what is missing.
"""
import numpy as np
from hertzforge.core import reference_matrix as rm
from hertzforge.core.field_limit import tolerance_factor

AVERAGES, FLOOR = 100, 1e-4
COVER, CONF = 0.95, 0.50


def herm(a):
    return 0.5 * (a + np.conj(np.swapaxes(a, -1, -2)))


def gram(x):
    return x @ np.conj(np.swapaxes(x, -1, -2))


def diag(a):
    return np.real(np.einsum('...ii->...i', a))


def estimates(X, seed):
    """What a record of each flight reads: a complex Wishart estimate from AVERAGES averages
    (Bartlett's factor), as a factor, the noise floor left to `matrices`."""
    rng = np.random.default_rng([seed, 99])
    r = X.shape[-1]
    out = np.empty_like(X)
    low = np.tril(np.ones((r, r)), -1)
    for k in range(len(X)):
        shape = X.shape[1:-2] + (r, r)
        t = (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / np.sqrt(2) * low
        t[..., np.arange(r), np.arange(r)] = np.sqrt(rng.gamma(AVERAGES - np.arange(r), size=shape[:-1]))
        out[k] = X[k] @ t / np.sqrt(AVERAGES)
    return out


def matrices(factor, n):
    s = gram(factor[..., :n, :].astype(np.complex128))
    at = np.arange(n)
    s[..., at, at] = np.real(s[..., at, at]) * (1 + FLOOR)
    return s


def response(E, T):
    """t E t^H for each row of T: (..., lines, rows)."""
    return np.real(np.einsum('...ki,...ij,...kj->...k', T, E, np.conj(T), optimize=True))


def normal_limit(db, axis, count=None, cover=COVER):
    n = db.shape[axis] if count is None else count
    return db.mean(axis) + tolerance_factor(n, cover, CONF) * db.std(axis, ddof=1)


def dominance(M, S):
    """The least c with c M >= S: the largest generalized eigenvalue."""
    L = np.linalg.cholesky(M)
    a = np.linalg.solve(L, S)
    b = np.linalg.solve(L, np.conj(np.swapaxes(a, -1, -2)))
    return np.linalg.eigvalsh(herm(b))[..., -1]


def loaded(S, load):
    at = np.arange(S.shape[-1])
    out = S.copy()
    out[..., at, at] *= 1 + load
    return out


def package(S, f, method, **settings):
    """The package's own derivation for every trial: S is (trials, records, lines, n, n)."""
    names = tuple(f'c{i}' for i in range(S.shape[-1]))
    out, zeroed, repaired = np.empty(S[:, 0].shape, complex), 0, 0
    for k, trial in enumerate(S):
        records = [rm.RecordMatrix(f, herm(s), names, AVERAGES, 1.0, 'g', source='SIM') for s in trial]
        made = rm.derive(records, method, **settings)
        out[k] = made.matrix
        zeroed += sum(z.low_coherence for z in made.zeroed)
        repaired += sum(len(r.frequencies) for r in made.repairs)
    pairs = max(S.shape[-1] * (S.shape[-1] - 1) / 2, 1)
    lines = S.shape[0] * S.shape[2]
    return out, {'zeroed_share': zeroed / pairs / lines, 'repaired_share': repaired / lines}


def scaled(S, load=0.0):
    """c times the (loaded) average, c the 95/50 normal limit on the decibels of each record's
    dominance over the average of the others."""
    N, total, db = S.shape[1], S.sum(1), []
    for j in range(N):
        db.append(10 * np.log10(dominance(loaded((total - S[:, j]) / (N - 1), load), S[:, j])))
    c = 10 ** (normal_limit(np.array(db), 0) / 10)
    return c[..., None, None] * loaded(total / N, load)


def levels_bound(S):
    """n diag(L), L each channel's limit at coverage 1 - (1 - cover) / n: dominates every matrix whose
    levels are all under L, whatever its cross terms."""
    n = S.shape[-1]
    L = 10 ** (normal_limit(10 * np.log10(diag(S)), 1, cover=1 - (1 - COVER) / n) / 10)
    return n * L[..., None] * np.eye(n)


def response_set(S, T, sweeps=300, tol_db=0.02, limits=None, average=None):
    """The matrix nearest the average in relative entropy whose response at each row of T is at
    least that quantity's 95/50 limit. Its inverse is the average's less a sum of mu_k t_k^H t_k,
    mu_k >= 0; each pass moves one mu_k to meet its own limit. Returns E and the worst shortfall, dB."""
    E = (S.mean(1) if average is None else average).copy()
    if limits is None:
        limits = 10 ** (normal_limit(10 * np.log10(response(S, T)), 1) / 10)
    mu = np.zeros(limits.shape)
    for _ in range(sweeps):
        worst = 0.0
        for k in range(T.shape[-2]):
            t = np.broadcast_to(T[..., k, :], E.shape[:-1])
            v = np.einsum('...ij,...j->...i', E, np.conj(t))
            q = np.real(np.einsum('...i,...i->...', t, v))
            step = np.maximum(1 / q - 1 / limits[..., k], -mu[..., k])
            mu[..., k] += step
            E = E + (step / (1 - step * q))[..., None, None] * (v[..., :, None] * np.conj(v[..., None, :]))
        short = 10 * np.log10(limits / response(E, T))
        worst = float(short.max())
        if worst < tol_db:
            break
    return herm(E), worst


def plus_part(A):
    w, v = np.linalg.eigh(herm(A))
    return (v * np.maximum(w, 0)[..., None, :]) @ np.conj(np.swapaxes(v, -1, -2))


def least_trace(S, passes=150):
    """The least-trace matrix over every record, in coordinates where the average has a unit diagonal.
    Returns it and the gap of its trace over the dual's lower bound, dB."""
    d = np.sqrt(diag(S.mean(1)))[:, None]
    S = S / (d[..., :, None] * d[..., None, :])
    N, n = S.shape[1], S.shape[-1]
    P = np.broadcast_to(np.eye(n) / N, S.shape).astype(complex)
    for _ in range(passes):
        R = S @ P @ S
        w, v = np.linalg.eigh(herm(R.sum(1)))
        inv = (v * (1 / np.sqrt(np.maximum(w, 1e-14 * w[..., -1:])))[..., None, :]) @ np.conj(np.swapaxes(v, -1, -2))
        P = inv[:, None] @ R @ inv[:, None]
    # any P with a sum under the identity bounds the trace from below
    top = np.linalg.eigvalsh(herm(P.sum(1)))[..., -1]
    low = np.real(np.einsum('tjlab,tjlba->tl', S, P)) / np.maximum(top, 1)
    E = herm((S @ P).sum(1))
    for j in range(N):
        E = E + plus_part(S[:, j] - E)
    gap = 10 * np.log10(np.real(np.einsum('tlaa->tl', E)) / low)
    return herm(E) * (d[:, 0, :, :, None] * d[:, 0, :, None, :]), gap
