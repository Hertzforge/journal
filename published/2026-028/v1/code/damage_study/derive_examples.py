"""Closed-form cases behind the derivations of Section 6, checked by arithmetic. No structure, no random draw
except the last check (seed 7). Writes $DAMAGE_RESULTS/derived_examples.json

Copyright 2026 Kevin Cross. MIT license."""
import json
import damage_lib as q
from damage_lib import np
out = {}
db = lambda r: float(10 * np.log10(r))
for b in (4.0, 6.4, 7.5, 9.0):
    p = b / 2; w = np.array([.5, .5])
    two = [np.array([[[1, s], [s, 1]]], complex) for s in (1, -1)]
    d = np.array([[1, 0], [0, 1], [1, 1], [1, -1]]) / np.array([[1], [1], [2 ** .5], [2 ** .5]])
    t = q.target(two, w, d, b)[:, 0]
    pa = q.along(q.c_per_axis(np.array(two), w, b), d)[:, 0]
    F = np.exp(2j * np.pi * np.outer(range(3), range(3)) / 3)
    three = np.array([np.einsum('a,b->ab', F[k], np.conj(F[k]))[None] for k in range(3)]); w3 = np.ones(3) / 3
    d3 = np.conj(F) / 3 ** .5
    r3 = q.along(q.c_per_axis(three, w3, b), d3)[:, 0] / q.target(three, w3, d3, b)[:, 0]
    out[f'b={b:g}'] = dict(
        two_axes_per_axis_error_on_diagonals_db=db((pa / t)[2]), formula_db=db(2 ** (2 / b - 1)),
        two_axes_least_spread_any_matrix_db=db((t[2] + t[3]) / (t[0] + t[1])),
        three_axes_per_axis_error_db=db(r3.min()), three_formula_db=db(3 ** (2 / b - 1)),
        six_axes_formula_db=db(6 ** (2 / b - 1)),
        sum_rule_most_over_4_events_db=db(4 ** (1 - 2 / b)))
# a wrong exponent on a plain compression: test level set with 7.5, material truly b'
out['wrong_exponent_level_error_db'] = {f'time ratio {r}': {f'true b {bt:g}': float(20 * np.log10(r) * (1 / 7.5 - 1 / bt)) for bt in (4, 6.4, 9, 12)} for r in (10, 100, 1000)}
# covering: narrowband damage of random linear responses never under when n^H S n >= t(n) for all complex n
rng = np.random.default_rng(7); least = 1e9; most = -1e9; f = np.linspace(20, 2000, 60); bound = db(4 ** (1 - 2 / 7.5))
for _ in range(2000):
    L = rng.standard_normal((4, 60, 3, 2)) + 1j * rng.standard_normal((4, 60, 3, 2)); L *= rng.lognormal(0, 1.5, (4, 60, 1, 1))
    Se = np.einsum('efas,efbs->efab', L, np.conj(L)); w = rng.lognormal(0, 1, 4)
    t = (rng.standard_normal((1, 3, 60)) + 1j * rng.standard_normal((1, 3, 60))) * rng.lognormal(0, 2, (1, 1, 60))
    D = lambda S: q.rate_narrow(q.moments(q.quad(t, S), f, 1.0))[0]
    e = q.level_db(D(q.c_sum(Se, w)) / sum(wi * D(S) for wi, S in zip(w, Se))); least, most = min(least, e), max(most, e)
out['sum_rule_2000_random_responses_db'] = dict(least=float(least), most=float(most), upper_limit=bound)
json.dump(out, open(f'{q.RES}/derived_examples.json', 'w'), indent=1); print(json.dumps(out, indent=1))
