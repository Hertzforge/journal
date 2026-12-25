"""Fills, control, judging and pre-test checks for the first stage (simulated only).

Inside this file a spectral matrix is S = E[X X^H] = H D H^H. The package stores the
conjugate; it is conjugated where the package is called.

A `Case` is one structure in one boundary: modes, shapes at named rows, stress rows.
Published pieces: the coherency of H H^H as the low-level identification's cross terms, the
Tikhonov inverse. The package's: `independent_drive_coherency`. This study's own: `min_drive`,
the 'floor', the 'held' control, and the checks.
"""
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from hertzforge.core.reference_matrix import independent_drive_coherency

FILLS = ('field', 'zero', 'lab_id', 'indep_drives', 'min_drive', 'floor')
CONTROL = ('ideal', 'limited', 'held')
SETUPS = ((6, 6), (12, 6), (24, 6), (12, 12))          # controls, shakers; nested
TIKHONOV = 1e-3
HELD_BACK = 3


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

    def perturbed(self, rng, df=0.02, dz=0.2):
        fn = self.fn * (1 + df * rng.standard_normal(self.fn.size))
        z = self.zeta * np.exp(dz * rng.standard_normal(self.fn.size))
        return Case(fn, z, self.ctrl, self.judge, self.shk, self.stress, self.reduce, self.force)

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


def tikhonov(H):
    u, s, vh = np.linalg.svd(H, full_matrices=False)
    g = s / (s ** 2 + TIKHONOV * s[:, :1] ** 2)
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
            'lab_id': up(coh(H @ herm(H))),
            'indep_drives': up(np.conj(C)),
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


def stress_rms(case, Q):
    """Band rms stress per element from the band's modal displacement covariance (real part)."""
    A = case.stress.reshape(-1, len(Q))
    part = np.sum((A @ Q) * A, axis=1).reshape(case.stress.shape[:2])
    ms = part.sum(1) if case.reduce == 'sum' else part.max(1)
    return np.sqrt(np.maximum(ms, 0))


def covariance(q, df):
    """Sum over lines of q q^H df, real part. q is lines x modes x sources."""
    a = (q * np.sqrt(df)[:, None, None]).transpose(1, 0, 2).reshape(q.shape[1], -1)
    a = np.concatenate([a.real, a.imag], axis=1)
    return a @ a.T


def db(a, b):
    return 20 * np.log10(np.maximum(a, 1e-300) / np.maximum(b, 1e-300))


def band_scores(case, q, a_judge, f, df, bands, truth):
    out = []
    for b, (lo, hi) in enumerate(bands):
        k = (f >= lo) & (f < hi)
        s = stress_rms(case, covariance(q[k], df[k]))
        g = np.sqrt((a_judge[k] * df[k, None]).sum(0))
        ts, tg = truth[b]
        top = ts >= np.median(ts)
        hot = ts >= np.quantile(ts, 0.95)
        es, eg = db(s, ts), db(g, tg)
        out.append(dict(stress=np.sqrt(np.mean(es[top] ** 2)), stress_bias=es[top].mean(),
                        hot_bias=es[hot].mean(), within3=np.mean(np.abs(es[top]) <= 3),
                        acc=np.sqrt(np.mean(eg ** 2)), acc_bias=eg.mean()))
    return out


def truth_of(case, Lf, f, df, bands):
    """Field response for a force factor Lf (forces x sources): (modal q, band truths)."""
    q = case.modal(f, case.force) @ Lf
    g = auto(acc(case.judge, q, f))
    truth = []
    for lo, hi in bands:
        k = (f >= lo) & (f < hi)
        truth.append((stress_rms(case, covariance(q[k], df[k])),
                      np.sqrt((g[k] * df[k, None]).sum(0))))
    return q, truth


def run_draw(field, lab, Lf, layout, f, df, bands, sens=None, setups=SETUPS):
    """One draw: every setup, fill and control. Returns a list of row dicts. `sens` is a random
    generator: the controller and the fills then see a response with 3 percent noise."""
    c_all, s_all, back = layout
    qf, truth = truth_of(field, Lf, f, df, bands)
    Xc_all, Xb = acc(field.ctrl[c_all], qf, f), acc(field.ctrl[back], qf, f)
    Xj = acc(field.judge, qf, f)
    rows = []
    for nc, ns in setups:
        c, s = c_all[:nc], s_all[:ns]
        Xc = Xc_all[:, :nc]
        q_unit = lab.modal(f, lab.shk[s])
        H, Hj = acc(lab.ctrl[c], q_unit, f), acc(lab.judge, q_unit, f)
        Hb = acc(lab.ctrl[back], q_unit, f)
        Hm = H
        if sens is not None:
            n = sens.standard_normal((2, *H.shape))
            Hm = H * (1 + 0.03 / np.sqrt(2) * (n[0] + 1j * n[1]))
        y = auto(Xc)
        refs, miss = fills(Hm, y, Xc @ herm(Xc))
        inv = {'ideal': np.linalg.pinv(Hm), 'limited': tikhonov(Hm)}
        sv = np.linalg.svd(Hm, compute_uv=False)
        # what the laboratory can know beforehand, per line then per band
        buzz = 10 * np.log10(auto(Hm) / y)
        buzz = buzz - buzz.mean(1, keepdims=True)
        offd = ~np.eye(nc, dtype=bool)
        c_true = coh(refs['field'])
        gap = {k: np.sqrt(np.mean(np.abs(coh(refs[k]) - c_true)[:, offd] ** 2, axis=1))
               for k in ('zero', 'lab_id', 'indep_drives', 'min_drive')}
        coh2 = np.mean(np.abs(c_true)[:, offd] ** 2, axis=1)
        lab_j, back_err, drive = {}, {}, {}
        got = {}
        for fill in FILLS:
            for mode in CONTROL:
                if fill == 'floor':
                    if mode != 'ideal':
                        continue
                    all_h = np.concatenate([H, Hj], axis=1)
                    w = 1 / np.sqrt(np.concatenate([y, auto(Xj)], axis=1))[:, :, None]
                    D = np.linalg.pinv(w * all_h) @ (w * np.concatenate([Xc, Xj], axis=1))
                else:
                    Z = inv['ideal' if mode == 'ideal' else 'limited']
                    D = Z @ factor(refs[fill])
                    if mode == 'held':
                        err = 10 * np.log10(np.maximum(auto(Hm @ D), 1e-300) / y).mean(1)
                        D = D * 10 ** (-err / 20)[:, None, None]
                aj = auto(Hj @ D)
                got[fill, mode] = (band_scores(lab, q_unit @ D, aj, f, df, bands, truth),
                                   10 * np.log10(np.maximum(auto(H @ D), 1e-300) / y))
                if mode == 'held':
                    lab_j[fill], drive[fill] = aj, np.sum(np.abs(D) ** 2, axis=(1, 2))
                    back_err[fill] = 10 * np.log10(np.maximum(auto(Hb @ D), 1e-300) / auto(Xb))
        for b, (lo, hi) in enumerate(bands):
            k = (f >= lo) & (f < hi)
            r = lambda x: float(np.sqrt(np.mean(np.square(x[k]))))
            check = dict(
                pattern=r(buzz), unmet=r(np.maximum(miss, -60)),
                unmet_share=float(np.mean(np.abs(miss[k]).max(1) > 1.0)),
                cond=float(np.log10(sv[k, 0] / sv[k, -1]).mean()),
                spread=r(10 * np.log10(lab_j['lab_id'] / lab_j['zero'])),
                drive_id=float(10 * np.log10(drive['lab_id'][k] / drive['indep_drives'][k]).mean()),
                drive_zero=float(10 * np.log10(drive['zero'][k] / drive['indep_drives'][k]).mean()),
                back_id=r(back_err['lab_id']), back_zero=r(back_err['zero']),
                field_coh2=float(coh2[k].mean()),
                **{f'gap_{n}': float(v[k].mean()) for n, v in gap.items()},
                modes_field=int(np.sum((field.fn >= lo) & (field.fn < hi))),
                modes_lab=int(np.sum((lab.fn >= lo) & (lab.fn < hi))))
            for (fill, mode), (scores, ctrl_err) in got.items():
                rows.append(dict(nc=nc, ns=ns, band=f'{lo:g}-{hi:g}', fill=fill, control=mode,
                                 **scores[b], ctrl=r(ctrl_err), **check))
    return rows


def _saved(task):
    work, args, path = task
    if not path.exists():
        part = path.with_suffix(f'.tmp{os.getpid()}')
        pd.DataFrame(work(args)).to_csv(part, index=False, float_format='%.5g')
        os.replace(part, path)
    return path


def run_all(work, tasks, out, jobs):
    """Run {name: args}, each task saved as it ends in OUT.parts, so a stopped run resumes.
    Never more than two workers."""
    parts = Path(str(out) + '.parts')
    parts.mkdir(exist_ok=True)
    todo = [(work, a, parts / f'{n}.csv') for n, a in tasks.items()]
    with ProcessPoolExecutor(min(jobs, 2)) as pool:
        done = list(pool.map(_saved, todo))
    d = pd.concat([pd.read_csv(p) for p in done], ignore_index=True)
    d.to_csv(out, index=False, float_format='%.5g')
    print(len(done), 'tasks', len(d), 'rows')
