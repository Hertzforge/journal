"""Cross-term choices, drive estimates and shared pieces of the main study (simulated only).

Started from the first stage's `common.py`. Inside this file a spectral matrix is
S = E[X X^H] = H D H^H. The package stores the conjugate; it is conjugated where the package is
called. Published pieces: the buzz test's cross terms (the coherency of H H^H) and the
Tikhonov and truncated inverses. The package's: `independent_drive_coherency`. This project's own:
`min_drive` and the one gain per line called 'held'.
"""
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from hertzforge.core.reference_matrix import independent_drive_coherency

FILLS = ('zero', 'buzz', 'indep', 'min_drive', 'field')
ESTIMATES = ('plain', 'tik_0.001', 'tik_0.01', 'cut_100', 'cut_1000')
SETUPS = ((6, 6), (12, 6))          # controls, shakers; nested
TIKHONOV = 1e-3                     # inside minimum drive only
GAUGES = (1, 2, 4)
LEVELS = ('L0', 'L1', 'L2', 'L5', 'L10', 'L20')      # targets of the primary measure, percent
EXTRA_BOX = ('E3', 'E10', 'E30')                      # box modulus ratios of the first stage
EXTRA_FRAME = ('H10', 'H1000')                        # host modulus ratios, no cradle
# third-octave edges; the first band starts and the last ends at the band's own limits
THIRDS = np.r_[20.0, 1000 * 2 ** ((np.arange(-15, 4) - 0.5) / 3), 2000.0]
HELD_BACK = 3
MAX_WORKERS = 2                     # processes at one time


@dataclass
class Case:
    fn: np.ndarray          # Hz
    zeta: np.ndarray
    ctrl: np.ndarray        # candidate control channels x modes
    judge: np.ndarray       # judged channels x modes
    shk: np.ndarray         # candidate shakers x modes
    stress: np.ndarray      # elements x rows x modes, rows summed or the worst taken
    reduce: str             # 'sum' (von Mises) or 'max' (worst fibre)
    force: np.ndarray = None   # field forces x modes

    def receptance(self, f):
        w, wn = 2 * np.pi * f[:, None], 2 * np.pi * self.fn[None]
        return 1 / (wn ** 2 - w ** 2 + 2j * self.zeta * wn * w)

    def modal(self, f, drives):
        """Modal displacement per unit force, lines x modes x drives."""
        return self.receptance(f)[:, :, None] * drives.T[None]


def acc(rows, q, f):
    return -(2 * np.pi * f[:, None, None]) ** 2 * (rows @ q)


def auto(X):
    return np.sum(np.abs(X) ** 2, axis=2)


def herm(a):
    return np.conj(np.swapaxes(a, -1, -2))


def coh(S):
    d = np.sqrt(np.maximum(np.real(np.einsum('lii->li', S)), 1e-300))
    return S / d[:, :, None] / d[:, None, :]


def factor(S):
    """L with L L^H = S, negative rounding clipped."""
    lam, V = np.linalg.eigh((S + herm(S)) / 2)
    return V * np.sqrt(np.maximum(lam, 0))[:, None, :]


def drive_estimate(svd, kind):
    """The inverse per line from its singular values: 'plain'; 'tik_w', gain s / (s^2 + w s1^2);
    'cut_c', the plain gain on the values with s1 / s at or under c, zero on the rest."""
    u, s, vh = svd
    top = s[:, :1]
    name, _, value = kind.partition('_')
    if name == 'plain':
        g = 1 / s
    elif name == 'tik':
        g = s / (s ** 2 + float(value) * top ** 2)
    else:
        g = np.where(top <= float(value) * s, 1 / s, 0)
    return (herm(vh) * g[:, None, :]) @ herm(u)


def min_drive(H, y, sweeps=150):
    """The coherency that minimizes tr[S (H H^H + e I)^-1] with the levels held: the drive power
    of a square layout, plus a charge for what the drives cannot reach. Row by row descent on
    S = V V^H with rows of fixed length (own construction)."""
    n = H.shape[1]
    G = H @ herm(H)
    top = np.linalg.eigvalsh(G)[:, -1]
    W = np.linalg.inv(G + TIKHONOV * top[:, None, None] * np.eye(n))
    r = np.sqrt(y)
    W = W * r[:, :, None] * r[:, None, :]
    V = factor(0.98 * coh(G) + 0.02 * np.eye(n))
    for _ in range(sweeps):
        for i in range(n):
            g = (W[:, i:i + 1] @ V)[:, 0] - W[:, i, i, None] * V[:, i]
            V[:, i] = -g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-300)
    return V @ herm(V)


def fills(H, y, S_field):
    """{fill: reference matrix} at the controls, and the drives' miss in dB for independent drives."""
    r = np.sqrt(y)
    up = lambda C: C * r[:, :, None] * r[:, None, :]
    n = y.shape[1]
    C, _d, miss = independent_drive_coherency(y, H)
    return {'field': S_field,
            'zero': up(np.broadcast_to(np.eye(n, dtype=complex), S_field.shape)),
            'buzz': up(coh(H @ herm(H))),
            'indep': up(np.conj(C)),
            'min_drive': up(min_drive(H, y))}, miss


def pick_layout(case, rng, f40, held_back=HELD_BACK):
    """Nested controls (24) and shakers (12): the best mean log condition of ten random draws for
    the first 6 and 6, controls added at random, shakers 7 to 12 the best of ten for 12 and 12."""
    nc, ns = len(case.ctrl), len(case.shk)
    def cost(c, s):
        H = acc(case.ctrl[c], case.modal(f40, case.shk[s]), f40)
        sv = np.linalg.svd(H, compute_uv=False)
        return np.log10(sv[:, 0] / np.maximum(sv[:, -1], 1e-300)).mean()
    draws = [(rng.permutation(nc)[:6], rng.permutation(ns)[:6]) for _ in range(10)]
    c, s = min(draws, key=lambda d: cost(*d))
    rest = rng.permutation(np.setdiff1d(np.arange(nc), c))
    c = np.r_[c, rest[:18]]
    left = np.setdiff1d(np.arange(ns), s)
    more = [rng.permutation(left)[:6] for _ in range(10)]
    s = np.r_[s, min(more, key=lambda m: cost(c[:12], np.r_[s, m]))]
    return c, s, rest[18:18 + held_back]


def db(a, b):
    return 20 * np.log10(np.maximum(a, 1e-300) / np.maximum(b, 1e-300))


def _saved(task):
    work, args, path = task
    if not path.exists():
        part = path.with_suffix(f'.tmp{os.getpid()}')
        pd.DataFrame(work(args)).to_csv(part, index=False, float_format='%.6g')
        os.replace(part, path)
    return path


def run_all(work, tasks, out, jobs):
    """Run {name: args}, each task saved as it ends in OUT.parts, so a stopped run resumes.
    Never more than MAX_WORKERS workers."""
    parts = Path(str(out) + '.parts')
    parts.mkdir(exist_ok=True)
    todo = [(work, a, parts / f'{n}.csv') for n, a in tasks.items()]
    with ProcessPoolExecutor(min(jobs, MAX_WORKERS)) as pool:
        done = list(pool.map(_saved, todo))
    d = pd.concat([pd.read_csv(p) for p in done], ignore_index=True)
    d.to_csv(out, index=False, float_format='%.6g')
    print(len(done), 'tasks', len(d), 'rows')


def save_case(path, case, **more):
    np.savez(path, fn=case.fn, zeta=case.zeta, ctrl=case.ctrl, judge=case.judge, shk=case.shk,
             stress=case.stress, reduce=case.reduce,
             **({} if case.force is None else {'force': case.force}), **more)


def load_case(path):
    z = np.load(path)
    return Case(z['fn'], z['zeta'], z['ctrl'], z['judge'], z['shk'], z['stress'], str(z['reduce']),
                z['force'] if 'force' in z else None)
