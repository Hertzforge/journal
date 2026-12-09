"""Shared helpers of the derivation checks (derive_*.py) of the MIMO TWR laws primer.

Arithmetic only: no law, batch or runner is run. The functions below restate the shipped law
math (hertzforge-mimo-twr-law-math at commit cf9ed5e5) in NumPy so that each derived step can be
checked against the code's own arithmetic; each names the file and lines it follows.
"""
import math

import numpy as np

FAILS = []


def crandn(rng, *shape):
    """Complex normal entries of unit variance."""
    return (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / math.sqrt(2)


def check(name, ok, detail=''):
    """Print one check line and remember a failure."""
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ''))
    if not ok:
        FAILS.append(name)


def done():
    print()
    print(f"checks failed: {len(FAILS)}" + (f" ({', '.join(FAILS)})" if FAILS else ''))


def inverse_of(h, sqrt_w, reg='tikhonov', mu=0.0, condition_limit=1000.0, line_floor=0.05):
    """inverse.rs:285-332. A = diag(sqrt_w) H = U S V^H; Z = V diag(f) U^H diag(sqrt_w).

    reg: 'tikhonov' (f = s / (s^2 + mu^2), mu given), 'tikhonov_line' (mu = floor * s_max of the
    line), 'truncate' (f = 1/s where s > s_max / condition_limit, else 0). Singular values at or
    under max(n, m) * eps * s_max take no part (inverse.rs:295).
    """
    n, m = h.shape
    a = sqrt_w[:, None] * h                       # inverse.rs:157-165
    u, s, vh = np.linalg.svd(a, full_matrices=False)
    smax = s[0] if s.size else 0.0
    floor = max(n, m) * np.finfo(float).eps * smax
    f = np.zeros_like(s)
    for j, sj in enumerate(s):
        if sj <= floor:
            continue
        if reg == 'truncate':
            f[j] = 1.0 / sj if sj > smax / condition_limit else 0.0
        elif reg == 'tikhonov':
            f[j] = sj / (sj * sj + mu * mu)
        elif reg == 'tikhonov_line':
            mu_l = line_floor * smax
            f[j] = sj / (sj * sj + mu_l * mu_l)
    z = (vh.conj().T * f) @ u.conj().T            # m x n
    return z * sqrt_w[None, :]


def clamp_line(old, new, max_db, base):
    """clamp.rs:62-74."""
    cap = max(np.linalg.norm(old), base) * 10 ** (max_db / 20)
    nn = np.linalg.norm(new)
    if nn > cap and nn > 0:
        return new * (cap / nn), True
    return new, False


def clamp_peak(old, new, max_db):
    """clamp.rs:81-108 (bisection, 40 steps)."""
    p_old = np.max(np.abs(old))
    if p_old <= 0:
        return new, 1.0
    cap = p_old * 10 ** (max_db / 20)
    if np.max(np.abs(new)) <= cap:
        return new, 1.0
    at = lambda s: np.max(np.abs(old + s * (new - old)))
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if at(mid) <= cap:
            lo = mid
        else:
            hi = mid
    return old + lo * (new - old), lo
