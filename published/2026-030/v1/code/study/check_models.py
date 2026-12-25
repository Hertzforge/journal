"""Checks before any scored run: SRS against the package, exactness of the delay-and-sign family,
the modal identity, model B's inverse and conditioning, the synthesis's speed and residual."""
import sys, time
import numpy as np
from q5lib import *
for name in sys.argv[1:] or ['A', 'B0']:
    m = model(name); g = m.g; rng = np.random.default_rng(1)
    t = time.time(); x, inside = m.event(rng); lab = m.lab(x); print(name, 'event+lab', round(time.time() - t, 2), 's', m.channels)
    S = g.srs(x); P = np.stack([srs.maximax(c, g.f, g.fs, q=g.q) for c in x], 1); print(' SRS against core.srs, dB', np.abs(db(S / P)).max())
    print(' channel SRS peak g', np.round(S.max(0) / 9.81, 1), 'TE ms', [round(1e3 * effective_duration(c, g.fs).concentrated, 1) for c in x])
    print(' lab over field: stress dB', np.percentile(db(lab['stress'] / inside['stress']), [5, 50, 95]).round(1), 'acc', np.percentile(db(lab['acc'] / inside['acc']), [5, 50, 95]).round(1))
    if name[0] == 'B':
        print(' condition number 5/50/95 pct', np.percentile(m.cond, [5, 50, 95]).round(1), 'max', m.cond.max().round(0),
              'played SRS dB error', np.abs(db(g.srs(m.played) / S)).max())
    y = shift(x, rng.integers(0, 60, 6), rng.choice((-1, 1), 6)); print(' delay and sign change the channel SRS by dB', np.abs(db(g.srs(y) / S)).max())
    if name == 'A':
        q = np.fft.irfft(-(m.modes_u @ np.fft.rfft(pad(x, g.n))) * m.hl, g.n)
        rel = np.abs(q).max(-1) * (2 * np.pi * m.modes_f) ** 2
        own = [srs.maximax(u @ x, [f], g.fs, damping=m.zeta)[0] for u, f in zip(m.modes_u, m.modes_f)]
        print(' modal peak against combination SRS at the mode, dB', db(rel / own)[m.modes_f < 6000].round(2))
        X = np.fft.rfft(pad(x, g.n)); st = np.abs(m.d['lab_sig_x'][:, 0] @ np.fft.irfft(X * m.inv, g.n)).max(-1)
        print(' static share of stress (xx) median', np.median(st / lab['stress']).round(2))
    n = 6; J = len(g.f); U, _ = pair_rows(n); full = np.concatenate([np.eye(n), U]); Uf = scaled(full, S)
    T = combo(g.osc(x), Uf); t = time.time()
    counts = rng.choice(COUNTS, J); quarter = np.round(g.fs / (4 * g.f)).astype(int)
    st = rng.integers(0, int(0.015 * g.fs), (2, J)); start = np.stack([st[0], st[0] + quarter, st[1], st[1] + quarter], -1); start = np.broadcast_to(start, (n, J, 4))
    first = rng.normal(size=(n, J, 4)) * S.T[:, :, None] * 0.1
    made = synthesize(g, Uf, T, start, counts, first); print(' synthesis C2 rms, worst dB, passes', round(made.rms, 2), round(made.worst, 2), made.passes, round(time.time() - t, 1), 's')
