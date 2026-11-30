"""Checks of two statements of Section 4.2, by arithmetic only.

1. Tall system (more control gauges than shakers) with a model error. The iteration
   D_{k+1} = D_k + g Z (R - H D_k), with Z the pseudo-inverse of a model Hm that differs from the
   true response H, settles (when it converges) where Z (R - H D) = 0. The error left there,
   (I - H (Z H)^-1 Z) R, is an oblique projection of the reference; it is never smaller than the
   least-squares residual (I - H H^+) R, and is larger whenever the model's column space differs
   from the true one. One worked example (12 control gauges, 4 shakers) and a count over many
   random draws. The model is Hm = (I + E) H, with E a random complex 12 by 12 matrix scaled so
   that the relative model error |Hm - H| / |H| = |E H| / |H| (2-norms) is exactly 20 percent.

2. A moved resonance. For one mode, the phase of a model measured with the resonance at fn0,
   compared with the true response with the resonance at fn1 = fn0 (1 + delta / Q), Q the quality
   factor (fn0 / Q the half-power bandwidth), is wrong by an amount that depends on frequency.
   The largest phase error over frequency is compared with 2 arctan(delta), and the move that
   makes it reach 90 degrees is found for Q = 10, 20 and 50.

Writes ../data/derivation_checks.csv. Copyright 2026 Kevin Cross. MIT license.
"""
import csv
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'data', 'derivation_checks.csv')
rows = []


def crandn(rng, *shape):
    return (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / math.sqrt(2)


# ---- 1. tall system with a model error ----
n, m = 12, 4              # control gauges, shakers
err = 0.2                 # relative model error |Hm - H| / |H| in the 2-norm
g = 0.5                   # gain
rng = np.random.default_rng(20261129)
H = crandn(rng, n, m)


def model_error(rng, H):
    E = crandn(rng, n, n)
    return err * E * np.linalg.norm(H, 2) / np.linalg.norm(E @ H, 2)


Hm = (np.eye(n) + model_error(rng, H)) @ H      # model: true response times an output-side error
rel = np.linalg.norm(Hm - H, 2) / np.linalg.norm(H, 2)
Z = np.linalg.pinv(Hm)
R = crandn(rng, n)
ZH = Z @ H
lam = np.linalg.eigvals(np.eye(m) - g * ZH)
D = np.zeros(m, complex)
for _ in range(5000):
    D = D + g * Z @ (R - H @ D)
E_iter = R - H @ D
E_settled = (np.eye(n) - H @ np.linalg.solve(ZH, Z)) @ R
E_ls = (np.eye(n) - H @ np.linalg.pinv(H)) @ R
rows += [
    ('tall example: control gauges', n, '', 'size of H'),
    ('tall example: shakers', m, '', 'size of H'),
    ('tall example: model', '', '', 'Hm = (I + E) H, E random complex, scaled so the relative model error is as below'),
    ('tall example: relative model error |Hm - H| / |H|', round(100.0 * float(rel), 1), '%', '2-norms'),
    ('tall example: gain', g, '', ''),
    ('tall example: largest |eigenvalue| of I - g Z H', round(float(max(abs(lam))), 4), '', 'below 1, so it converges'),
    ('tall example: |E| after 5000 plays', round(float(np.linalg.norm(E_iter)), 4), '', 'R - H D'),
    ('tall example: |E| at the settled point', round(float(np.linalg.norm(E_settled)), 4), '', '(I - H (Z H)^-1 Z) R'),
    ('tall example: least-squares residual', round(float(np.linalg.norm(E_ls)), 4), '', '(I - H H^+) R'),
    ('tall example: |Z (R - H D)| at the end', float(f'{np.linalg.norm(Z @ E_iter):.1e}'), '', 'what the model sees of the error'),
    ('tall example: |R|', round(float(np.linalg.norm(R)), 4), '', ''),
]
# many draws
count = larger = conv = 0
ratios = []
rels = []
for _ in range(1000):
    H = crandn(rng, n, m)
    Hm = (np.eye(n) + model_error(rng, H)) @ H
    rels.append(np.linalg.norm(Hm - H, 2) / np.linalg.norm(H, 2))
    Z = np.linalg.pinv(Hm)
    R = crandn(rng, n)
    ZH = Z @ H
    es = np.linalg.norm((np.eye(n) - H @ np.linalg.solve(ZH, Z)) @ R)
    el = np.linalg.norm((np.eye(n) - H @ np.linalg.pinv(H)) @ R)
    count += 1
    larger += es > el * (1 + 1e-12)
    ratios.append(es / el)
    conv += max(abs(np.linalg.eigvals(np.eye(m) - g * ZH))) < 1
ratios = np.array(ratios)
rows += [
    ('tall draws: number', count, '', '12 by 4, relative model error 20 percent'),
    ('tall draws: median relative model error', round(100.0 * float(np.median(rels)), 1), '%', '2-norms'),
    ('tall draws: converging at gain 0.5', round(100.0 * int(conv) / count, 1), '%', 'largest |eigenvalue| of I - g Z H below 1'),
    ('tall draws: settled error larger than least squares', round(100.0 * int(larger) / count, 1), '%', ''),
    ('tall draws: median ratio settled / least squares', round(float(np.median(ratios)), 4), '', ''),
    ('tall draws: median settled error above least squares', round(100.0 * (float(np.median(ratios)) - 1), 2), '%', ''),
    ('tall draws: largest ratio settled / least squares', round(float(ratios.max()), 4), '', ''),
]


# ---- 2. a moved resonance ----
def max_phase_error(Q, delta, npts=200001):
    r = np.linspace(0.5, 1.5, npts)                 # frequency over the old resonance frequency
    r1 = 1 + delta / Q                              # new resonance over old
    h0 = 1 / (1 - r ** 2 + 1j * r / Q)
    h1 = 1 / (1 - (r / r1) ** 2 + 1j * (r / r1) / Q)
    ph = np.degrees(np.angle(h1 / h0))
    i = int(np.argmax(np.abs(ph)))
    return float(abs(ph[i])), float(r[i])


def delta_for(Q, target=90.0):
    lo, hi = 0.5, 2.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if max_phase_error(Q, mid, 40001)[0] < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


for Q in (10, 20, 50):
    p1, _ = max_phase_error(Q, 1.0)
    d90 = delta_for(Q)
    rows += [
        (f'moved resonance, Q = {Q}: largest phase error after a move of one bandwidth', round(p1, 2), 'deg',
         'one mode, receptance form; 2 arctan(1) = 90'),
        (f'moved resonance, Q = {Q}: move that makes the largest phase error 90 deg', round(d90, 4), 'bandwidths',
         'bandwidth = fn0 / Q'),
        (f'moved resonance, Q = {Q}: that move as a share of the frequency', round(100 * d90 / Q, 3), '%', ''),
    ]
for delta in (0.25, 0.5):
    p, _ = max_phase_error(50, delta)
    rows.append((f'moved resonance, Q = 50: largest phase error after a move of {delta} bandwidth', round(p, 2), 'deg',
                 f'2 arctan({delta}) = {math.degrees(2 * math.atan(delta)):.2f}'))

with open(OUT, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['quantity', 'value', 'unit', 'how'])
    w.writerows(rows)
for r in rows:
    print(r)
print('wrote', OUT)
