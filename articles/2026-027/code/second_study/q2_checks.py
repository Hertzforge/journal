"""Checks of the derivations and of q2_core, on small random cases. Seed 0. Prints; nothing is fitted."""
import json
from pathlib import Path
import numpy as np
import q2_core as c

rng = np.random.default_rng(0)
cn = lambda *s: rng.standard_normal(s) + 1j * rng.standard_normal(s)
out = {}
S = c.gram(cn(6, 5, 7, 4, 6))                                  # trials, records, lines, n, n
eye = np.eye(4)
# 1. S <= n diag(S), with equality for a fully coherent matrix
low = np.linalg.eigvalsh(4 * c.diag(S)[..., None] * eye - S)[..., 0]
one = np.ones((4, 4), complex)
out['levels bound, least eigenvalue of n diag(S) - S'] = float(low.min())
out['levels bound, coherent case touches'] = float(np.linalg.eigvalsh(4 * eye - one)[0])
# 2. dominance() is the least c, and a dominated matrix is under at every direction
M, A = S[:, 0], S[:, 1]
lam = c.dominance(M, A)
gap = np.linalg.eigvalsh(lam[..., None, None] * M - A)[..., 0]
out['dominance touches zero'] = [float(gap.min()), float(gap.max())]
t = cn(7, 500, 4)
out['directions over the dominating matrix'] = int((c.response(lam[..., None, None] * M - A, t) < -1e-9).sum())
# 3. the least trace over two records is A + (B - A)+, known exactly
E, g = c.least_trace(S[:, :2])
d = np.sqrt(c.diag(S[:, :2].mean(1)))
n2 = lambda x: x / (d[..., :, None] * d[..., None, :])
exact = n2(S[:, 0]) + c.plus_part(n2(S[:, 1]) - n2(S[:, 0]))
out['least trace, two records, worst over exact dB'] = float(np.max(10 * np.log10(
    c.diag(n2(E)).sum(-1) / c.diag(exact).sum(-1))))
E, g = c.least_trace(S)
out['least trace, five records, gap dB'] = [float(np.median(g)), float(g.max())]
out['least trace, dominates, least eigenvalue'] = float(np.linalg.eigvalsh(E[:, None] - S)[..., 0].min())
# 4. the response-set envelope meets its limits, stays over the average, and is stationary
T = np.concatenate([np.broadcast_to(eye, (7, 4, 4)), cn(7, 5, 4)], axis=1)
E, worst = c.response_set(S, T)
out['response set, worst shortfall dB'] = worst
out['response set, least eigenvalue over the average'] = float(np.linalg.eigvalsh(E - S.mean(1))[..., 0].min())
# 5. a rebuild has no finite dominance: two channels, average coherence g2, a flight with coherence 0
for g2 in (0.9, 0.99, 0.999):
    r = np.sqrt(g2)
    out[f'rebuild shortfall at x1 - x2, average coherence {g2}, flight incoherent, dB'] = \
        float(-10 * np.log10(1 - r))
# 6. unchanged by a conjugation, so the convention does not matter
out['conjugation'] = float(np.abs(np.conj(c.scaled(S)) - c.scaled(np.conj(S))).max())
f = np.arange(1.0, 8.0)
a, _ = c.package(S, f, 'limit_rebuild'); b, _ = c.package(np.conj(S), f, 'limit_rebuild')
out['conjugation, package'] = float(np.abs(np.conj(a) - b).max())
print(json.dumps(out, indent=1))
(Path(__file__).parent / 'results' / 'checks.json').write_text(json.dumps(out, indent=1))
