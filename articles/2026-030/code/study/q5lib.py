"""Shared mathematics of the study: oscillators, combination SRS, synthesis to a combination
specification, and the two linear models. This project's own derivations; the oscillator, the
wavelet, the duration and the rigid fit are the package's (`hertzforge.core`)."""
import json, os
from functools import lru_cache
from itertools import combinations
import numpy as np
from scipy.signal import lfilter
from hertzforge.core import srs
from hertzforge.core.shock_synthesis import wavelet
from hertzforge.core.shock_environment import effective_duration

WORK = os.environ.get('Q5_WORK', 'work')
OBS = os.environ.get('Q5_OBS', 'problems')
db = lambda x: 20 * np.log10(np.maximum(x, 1e-300))
COUNTS = (5, 7, 9, 11)


class Grid:
    """fs, record length, SRS points, and the tables of every wavelet's oscillator responses."""

    def __init__(self, fs, n, low, high, per_octave=6, q=10.0, table=6144):
        self.fs, self.n, self.q, self.nt = fs, n, q, table
        self.f = srs.octave_frequencies(low, high, per_octave)
        self.b, self.a = srs.ramp_invariant(self.f, fs, srs.damping_for(q))
        self.lines = np.fft.rfftfreq(n, 1 / fs)
        self.w, self.R = {}, {}
        for c in COUNTS:
            self.w[c] = [wavelet(int(round(c / (2 * f) * fs)), c) for f in self.f]
            t = np.zeros((len(self.f), table))
            for j, w in enumerate(self.w[c]):
                t[j, :w.size] = w
            self.R[c] = self.osc(t).astype(np.float32)          # (F, J, table)

    def osc(self, x):
        """Oscillator responses (F, ..., samples): linear in x, which is what everything rests on."""
        return np.stack([lfilter(b, a, x, axis=-1) for b, a in zip(self.b, self.a)])

    def srs(self, x):
        """(F, channels) maximax SRS."""
        return np.abs(self.osc(x)).max(-1)


def combo(r, U):
    """S(f, u) = max over t of |u . r(f, t)|. r (F, n, t); U (C, n) or (F, C, n). Returns (F, C)."""
    U = np.broadcast_to(U, (len(r), *U.shape[-2:]))
    return np.stack([np.abs(u @ x).max(-1) for u, x in zip(U, r)])


def pair_rows(n):
    """Sum and difference of every pair, and which pair each row is."""
    rows, tag = [], []
    for i, j in combinations(range(n), 2):
        for s in (1, -1):
            u = np.zeros(n); u[i], u[j] = 1, s
            rows.append(u); tag.append((i, j, s))
    return np.array(rows), tag


def scaled(U, level):
    """Rows over channels each divided by its own SRS at that frequency: (F, C, n)."""
    return U[None] / level[:, None, :]


LOOK = 12288        # samples of the response read for its peaks (0.375 s in A, 0.75 s in B); the pulses are over by 0.2 s


class Made:
    pass


def synthesize(g, U, target, start, counts, first, passes=60, stop=0.15, fixed_sign=False):
    """Wavelet amplitudes A (n, J, S) whose combination SRS meets `target` (F, C) for rows U (F, C, n).

    The response in direction u at the instant of its peak is linear in A, so each pass is a damped
    least-squares step on the dB error with the peak instants held (Danskin's rule), from the random
    start `first`: the least change that serves, so the start's own timing survives."""
    n, J, S = first.shape
    A = first.copy(); C = U.shape[1]; F = len(g.f)
    len_x = int(start.max()) + g.nt
    best = None; lam = 1e-2
    R = np.stack([g.R[c][:, j] for j, c in enumerate(counts)], 1)            # (F, J, table)
    shared = np.all(start == start[:1]); Us = U.astype(np.float32); every = np.maximum(1, (g.fs / (32 * g.f)).astype(int))

    def play(A):
        x = np.zeros((n, len_x))
        for j, c in enumerate(counts):
            w = g.w[c][j]
            for k in range(n):
                for s in range(S):
                    a0 = start[k, j, s]; x[k, a0:a0 + w.size] += A[k, j, s] * w
        r = g.osc(x); val, at, sg = np.empty((F, C)), np.empty((F, C), int), np.empty((F, C))
        for i in range(F):
            y = Us[i] @ r[i][:, ::every[i]].astype(np.float32)          # 32 samples a cycle or more: 0.04 dB at most
            p = np.abs(y).argmax(-1); v = y[np.arange(C), p]
            val[i], at[i], sg[i] = np.abs(v), p * every[i], np.sign(v)
        return x, val, at, sg

    x, val, at, sg = play(A); e = db(val / target); cost = np.sum(e ** 2)
    for it in range(passes):
        if best is None or cost < best[0]:
            best = (cost, x, val, e, A.copy(), it)
        if np.sqrt(np.mean(e ** 2)) < stop:
            break
        scale = np.maximum(np.abs(A), 0.05 * np.abs(A).max(axis=(1, 2), keepdims=True) if not fixed_sign else 1e-12)
        jac = np.empty((F, C, n, J, S), np.float32); w = (sg / val)[:, :, None] * 8.685889638 * U
        for i in range(F):                                                   # relative steps
            for k in range(1 if shared else n):
                lag = at[i][:, None, None] - start[k][None]; ok = (lag >= 0) & (lag < g.nt)
                look = R[i][np.arange(J)[None, :, None], np.where(ok, lag, 0)] * ok
                if shared:
                    jac[i] = look[:, None] * w[i][:, :, None, None] * scale[None]
                else:
                    jac[i, :, k] = look * w[i][:, k][:, None, None] * scale[k][None]
        jac = jac.reshape(F * C, -1)
        JJ = jac @ jac.T if jac.shape[0] <= jac.shape[1] else None
        JtJ = None if JJ is not None else jac.T @ jac
        moved = False
        for _ in range(5):
            if JJ is not None:
                step = -jac.T @ np.linalg.solve(JJ + lam * np.trace(JJ) / len(JJ) * np.eye(len(JJ)), e.ravel())
            else:
                step = -np.linalg.solve(JtJ + lam * np.trace(JtJ) / len(JtJ) * np.eye(len(JtJ)), jac.T @ e.ravel())
            step = np.clip(step, -0.5, 0.5).reshape(A.shape) * scale
            trial = play(A + step); et = db(trial[1] / target); ct = np.sum(et ** 2)
            if ct < cost:
                A = A + step; (x, val, at, sg), e, cost = trial, et, ct; lam = max(lam / 3, 1e-6); moved = True
                break
            lam *= 4
        if not moved:
            break
    if cost < best[0]:
        best = (cost, x, val, e, A, passes)
    m = Made(); m.x, m.val, m.err, m.A, m.passes = best[1:]; m.err = db(combo(g.osc(m.x), U) / target)     # at every sample
    m.rms = float(np.sqrt(np.mean(m.err ** 2))); m.worst = float(np.abs(m.err).max())
    return m


def pad(x, n):
    out = np.zeros((*x.shape[:-1], n)); k = min(n, x.shape[-1]); out[..., :k] = x[..., :k]
    return out


def high_pass(lines, low):
    """Zero below 0.5 low, one above low, raised cosine between."""
    return 0.5 - 0.5 * np.cos(np.pi * np.clip((lines - 0.5 * low) / (0.5 * low), 0, 1))


def low_pass(lines, high):
    return 0.5 + 0.5 * np.cos(np.pi * np.clip((lines - high) / (0.25 * high), 0, 1))


def von_mises(s):
    return np.sqrt(np.max(s[:, 0] ** 2 + s[:, 1] ** 2 - s[:, 0] * s[:, 1] + 3 * s[:, 2] ** 2, -1))


def burst(rng, fs, n):
    """Zero-net force history: a half-sine 0.15 to 0.8 ms or a decaying burst 300 to 2000 Hz, followed 2
    to 6 ms later by its opposite."""
    t = np.arange(n) / fs; t0 = 0.005 + rng.uniform(0, 0.003)
    if rng.random() < 0.5:
        T = np.exp(rng.uniform(np.log(1.5e-4), np.log(8e-4)))
        p = lambda t: np.where((t > 0) & (t < T), np.sin(np.pi * np.clip(t, 0, T) / T), 0)
    else:
        f, d = np.exp(rng.uniform(np.log(300), np.log(2000))), rng.uniform(0.05, 0.15)
        p = lambda t: np.where(t > 0, np.exp(-d * 2 * np.pi * f * np.maximum(t, 0)) * np.sin(2 * np.pi * f * t), 0)
    return p(t - t0) - p(t - t0 - rng.uniform(0.002, 0.006))


class ModelA:
    name = 'A'
    channels = ['left X', 'left Y', 'left Z', 'right X', 'right Y', 'right Z']
    xyz = np.array([[-2.0, 3.0, 1.5]] * 3 + [[2.0, 3.0, 1.5]] * 3) * 0.0254
    axes = np.tile(np.eye(3), (2, 1))

    def __init__(self, zeta=None):
        d = np.load(os.path.join(WORK, 'modelA.npz')); self.d = d
        self.zeta = float(d['zeta']) if zeta is None else zeta
        self.g = grid('A'); g = self.g; w = 2 * np.pi * g.lines
        h = lambda f, z: 1 / ((2 * np.pi * f[:, None]) ** 2 - w ** 2 + 2j * z * 2 * np.pi * f[:, None] * w)
        self.hl, self.hf = h(d['lab_f'], self.zeta), None
        zf = np.full((len(d['field_f']), 1), float(d['zeta'])); self.hf = h(np.maximum(d['field_f'], 1e-3), zf)
        self.w2 = w ** 2; self.inv = np.where(g.lines > 5, -1 / np.maximum(w ** 2, 1), 0)
        self.modes_f, self.modes_u = d['lab_f'], d['lab_gamma']

    def lab(self, x):
        """Interior peaks for prescribed control accelerations x (6, n)."""
        g, d = self.g, self.d; X = np.fft.rfft(pad(x, g.n)); q = -(d['lab_gamma'] @ X) * self.hl
        s = np.concatenate([np.fft.irfft(q, g.n), np.fft.irfft(X * self.inv, g.n)])[:, :LOOK]
        sig = np.concatenate([d['lab_sig_q'], d['lab_sig_x']], -1)
        acc = d['lab_acc_q'] @ np.fft.irfft(-self.w2 * q, g.n)[:, :LOOK] + d['lab_acc_x'] @ pad(x, LOOK)
        return dict(stress=von_mises((sig.reshape(-1, sig.shape[-1]).astype(np.float32) @ s.astype(np.float32)).reshape(-1, 3, LOOK)), acc=np.abs(acc).max(-1))

    def event(self, rng):
        """One field event: two or three of the twelve corner forces, random sizes and delays."""
        g, d = self.g, self.d; F = np.zeros((12, g.n))
        for k in rng.choice(12, int(rng.integers(2, 4)), replace=False):
            F[k] = 1000 * rng.choice((-1, 1)) * np.exp(rng.normal(0, 0.35)) * burst(rng, g.fs, g.n)
        q = (d['field_drive'].T @ np.fft.rfft(F)) * self.hf * high_pass(g.lines, 0.75 * g.f[0])
        a = np.fft.irfft(-self.w2 * q, g.n); el = np.fft.irfft(q, g.n)[6:]
        sig = d['field_sig'][:, :, 6:]
        return (d['field_head'] @ a, dict(stress=von_mises((sig.reshape(-1, sig.shape[-1]) @ el).reshape(-1, 3, g.n)),
                                          acc=np.abs(d['field_acc'] @ a).max(-1)))


class ModelB:
    name = 'B'

    def __init__(self, seed=0, zeta=None):
        folder = os.path.join(OBS, f'frame-12x6-realistic_s{seed:02d}')
        raw = json.load(open(os.path.join(folder, 'structure.json'))); p = json.load(open(os.path.join(folder, 'problem.json')))
        m = raw['modes']; f = np.array([a['f_hz'] for a in m]); z = np.array([a['zeta'] for a in m])
        self.zeta = z if zeta is None else np.full_like(z, zeta)
        D = np.array([a['drive_shape'] for a in m]); O = np.array([a['output_shape'] for a in m]).T
        e = p['scoring']['stress_modal']; self.sig = np.fromfile(os.path.join(folder, e['file']), e['dtype']).reshape(e['shape'])
        out = raw['outputs']; role = np.array([o['role'] for o in out]); grp = np.array([o.get('group') for o in out])
        self.g = grid('B'); g = self.g; w = 2 * np.pi * g.lines; self.w2 = w ** 2
        self.h = 1 / ((2 * np.pi * f[:, None]) ** 2 - w ** 2 + 2j * self.zeta[:, None] * 2 * np.pi * f[:, None] * w)
        c = np.flatnonzero(role == 'control'); band = np.flatnonzero((g.lines >= g.f[0]) & (g.lines <= g.f[-1]))[::16]
        H = np.einsum('om,mf,md->fod', O[c], -self.w2[band] * self.h[:, band], D, optimize=True)
        H /= np.linalg.norm(H, axis=2, keepdims=True)
        score = {s: np.mean(np.log(np.linalg.svd(H[:, list(s)], compute_uv=False)[:, -1])) for s in combinations(range(12), 6)}
        pick = c[list(max(score, key=score.get))]
        self.channels = [f"{out[i]['name']} node {out[i]['node']} {out[i]['direction']}" for i in pick]
        self.xyz = np.array([out[i]['xyz'] for i in pick]); self.axes = np.array([np.eye(3)['xyz'.index(out[i]['direction'][0])] for i in pick])
        Hc = np.einsum('om,mf,md->fod', O[pick], -self.w2 * self.h, D, optimize=True); Hc[g.lines < 0.4 * g.f[0]] = np.eye(6)
        self.cond = np.linalg.cond(Hc[band]); self.G = np.linalg.inv(Hc)
        self.G[g.lines < 0.4 * g.f[0]] = 0; self.G *= low_pass(g.lines, 1.5 * g.f[-1])[:, None, None]
        self.D, self.Oc, self.Oi = D, O[pick], O[(role == 'held_out')]
        self.gauge = O[grp == 'gauge']; self.modes_f = None
        self.el = f > 20                     # the suspension's rigid modes strain nothing

    def _inside(self, q):
        g = self.g; s = np.abs(self.sig[:, self.el].astype(np.float32) @ np.fft.irfft(q[self.el], g.n)[:, :LOOK].astype(np.float32)).max(-1).reshape(-1, 8).max(-1)
        return dict(stress=s, acc=np.abs(self.Oi @ np.fft.irfft(-self.w2 * q, g.n)[:, :LOOK]).max(-1))

    def lab(self, x):
        # 1024 samples of quiet first: the inverse of a structure's response can ask for drive before the pulse
        X = np.fft.rfft(pad(np.concatenate([np.zeros((len(x), 1024)), x], 1), self.g.n)); V = np.einsum('fdc,cf->df', self.G, X)
        q = (self.D @ V) * self.h; self.played = self.Oc @ np.fft.irfft(-self.w2 * q, self.g.n)
        return self._inside(q)

    def event(self, rng):
        """Forces at two or three held-out gauge points, none of them a shaker's."""
        g = self.g; F = np.zeros((len(self.gauge), g.n))
        for k in rng.choice(len(F), int(rng.integers(2, 4)), replace=False):
            F[k] = 1000 * rng.choice((-1, 1)) * np.exp(rng.normal(0, 0.35)) * burst(rng, g.fs, g.n)
        q = (self.gauge.T @ np.fft.rfft(F)) * self.h * high_pass(g.lines, 0.75 * g.f[0]) * low_pass(g.lines, 1.2 * g.f[-1])
        return self.Oc @ np.fft.irfft(-self.w2 * q, g.n), self._inside(q)


@lru_cache
def grid(name):
    return Grid(32768, 32768, 80.0, 3225.0) if name == 'A' else Grid(16384, 32768, 40.0, 2032.0, table=6144)


def model(name, **kw):
    return ModelA(**kw) if name == 'A' else ModelB(int(name[1:] or 0), **kw)


def shift(x, samples, sign):
    """Each channel delayed by whole samples and signed; the record grows, nothing wraps."""
    s = np.asarray(samples) - np.min(samples); out = np.zeros((len(x), x.shape[1] + int(s.max())))
    for k in range(len(x)):
        out[k, s[k]:s[k] + x.shape[1]] = sign[k] * x[k]
    return out
