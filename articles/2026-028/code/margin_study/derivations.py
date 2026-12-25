"""Numeric checks of the article's derivations in Sections 4.1 to 4.4 on random matrices (seed 3). Prints JSON.

Copyright 2026 Kevin Cross. MIT license."""
import json
import numpy as np
from margin_lib import *
rng = np.random.default_rng(3); out = {}
n = 6; k = 200
x = rng.normal(size=(k, n, 9)) + 1j * rng.normal(size=(k, n, 9)); g = np.conj(x) @ np.swapaxes(x, 1, 2)
c = cong(g, 1 / np.sqrt(diag(g))); mu = np.linalg.eigvalsh(c)
a = 2.0; eye = np.eye(n)
lo, hi = interval(g, a * g); out['uniform_width_db'] = float((hi - lo).max())
g1 = g + np.einsum('li,ij->lij', diag(g) * (a - 1), eye)
lo, hi = interval(g, g1)
out['levels_only_low_formula_error_db'] = float(np.abs(lo - 10 * np.log10(1 + (a - 1) / mu[:, -1])).max())
out['levels_only_high_formula_error_db'] = float(np.abs(hi - 10 * np.log10(1 + (a - 1) / mu[:, 0])).max())
lo, hi = interval(g, np.einsum('li,ij->lij', a * diag(g), eye).astype(complex))
out['zeroed_low_formula_error_db'] = float(np.abs(lo - 10 * np.log10(a / mu[:, -1])).max())
# two controls, one raised by d: product of the two ratios d^2, sum (d^2 + 1 - 2 d g2)/(1 - g2)
tab = []
for g2 in (0.0, 0.3, 0.5, 0.8, 0.9, 0.95, 0.99):
    for m in (3.0, 6.0):
        d = 10 ** (m / 20); r = np.sqrt(g2); s0 = np.array([[[1, r], [r, 1]]], complex)
        lo, hi = interval(s0, cong(s0, np.array([d, 1.0])))
        t = (d * d + 1 - 2 * d * g2) / (1 - g2); q = np.sqrt(t * t / 4 - d * d)
        tab.append(dict(coherence=g2, margin_db=m, low_db=float(lo[0]), high_db=float(hi[0]),
                        formula_low_db=float(10 * np.log10(t / 2 - q)), formula_high_db=float(10 * np.log10(t / 2 + q))))
out['one_of_two_controls_raised'] = tab
# n^2 independent forms determine the matrix: a set of m = n^2 random points leaves only a G
v = rng.normal(size=(n * n, n)) + 1j * rng.normal(size=(n * n, n))
A = np.einsum('pi,pj->pij', np.conj(v), v).reshape(n * n, -1)
out['rank_of_n2_random_points'] = int(np.linalg.matrix_rank(A)); out['n_squared'] = n * n
print(json.dumps(out, indent=1))
