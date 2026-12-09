"""`matrix` on an exact model.

Checks: with the Tikhonov inverse and an exact model the fixed point is the weighted
least-squares drive whatever mu is; the rate in direction i is 1 - g s_i^2 / (s_i^2 + mu^2); the
first drive s Z R; the plays a weak direction needs at the shipped and the law-math defaults.
"""
import math

import numpy as np

from derive_common import check, crandn, done, inverse_of

rng = np.random.default_rng(3)
print('matrix on an exact model')

n, m = 7, 3
U, _ = np.linalg.qr(crandn(rng, n, n))
V, _ = np.linalg.qr(crandn(rng, m, m))
sv = np.array([1.0, 0.05, 0.004])
H = U[:, :m] @ np.diag(sv) @ V.conj().T
w = np.ones(n)
R = crandn(rng, n)
Dls = np.linalg.pinv(H) @ R
for floor in (0.01, 0.05, 0.3):
    mu = floor * sv[0]
    Z = inverse_of(H, np.sqrt(w), 'tikhonov', mu)
    for g in (0.25, 0.5):
        T = np.eye(m) - g * Z @ H
        ev = np.sort(np.abs(np.linalg.eigvals(T)))
        pred = np.sort(np.abs(1 - g * sv ** 2 / (sv ** 2 + mu ** 2)))
        check(f'floor {floor}, g {g}: eigenvalues of I - g Z H = 1 - g s^2/(s^2 + mu^2)',
              np.allclose(ev, pred, atol=1e-12), f'{np.round(pred, 5)}')
    Z = inverse_of(H, np.sqrt(w), 'tikhonov', mu)
    D = Z @ R                                       # the first drive at start 0 dB
    for _ in range(200000 if floor == 0.3 else 60000):
        D = D + 0.5 * Z @ (R - H @ D)
    check(f'floor {floor}: fixed point = least-squares drive H+ R', np.linalg.norm(D - Dls) < 1e-6 * np.linalg.norm(Dls),
          f'relative {np.linalg.norm(D - Dls) / np.linalg.norm(Dls):.1e}')

# with weights: the fixed point is the weighted least squares
w = rng.uniform(0.3, 3.0, n)
sw = np.sqrt(w)
Z = inverse_of(H, sw, 'tikhonov', 0.01)
D = np.zeros(m, complex)
for _ in range(400000):
    D = D + 1.0 * Z @ (R - H @ D)
Dwls = np.linalg.solve(H.conj().T @ np.diag(w) @ H, H.conj().T @ np.diag(w) @ R)
check('weighted: fixed point = (H^H W H)^-1 H^H W R', np.linalg.norm(D - Dwls) < 1e-6 * np.linalg.norm(Dwls),
      f'relative {np.linalg.norm(D - Dwls) / np.linalg.norm(Dwls):.1e}')

# the first drive: Z R, the error left in direction i is mu^2/(s_i^2 + mu^2) of the reference there
mu = 0.01
Z = inverse_of(H, np.ones(n), 'tikhonov', mu)
E0 = R - H @ (Z @ R)
c = U[:, :m].conj().T @ R
c0 = U[:, :m].conj().T @ E0
check('first drive leaves mu^2/(s^2 + mu^2) in each direction', np.allclose(c0 / c, mu ** 2 / (sv ** 2 + mu ** 2), atol=1e-12),
      f'{np.round(mu ** 2 / (sv ** 2 + mu ** 2), 4)}')

# plays to cut the error in a direction tenfold, by s / s_max, at the shipped (0.25, 0.01) and the
# law math's (0.5, 0.05) defaults
print('      plays for a tenfold fall in a direction, exact model:')
print('      s/s_max   shipped g 0.25 floor 0.01   law math g 0.5 floor 0.05')
for r in (1.0, 0.1, 0.05, 0.01, 0.005, 0.001):
    out = []
    for g, fl in ((0.25, 0.01), (0.5, 0.05)):
        q = 1 - g * r ** 2 / (r ** 2 + fl ** 2)
        out.append(math.log(0.1) / math.log(q))
    print(f'      {r:7.3f}   {out[0]:12.1f}                 {out[1]:12.1f}')
r = 0.01
q8 = (1 - 0.25 * r ** 2 / (r ** 2 + 0.01 ** 2)) ** 8
check('s = floor x s_max at g 0.25: eight plays leave (7/8)^8 of that direction', abs(q8 - (0.875) ** 8) < 1e-15,
      f'{q8:.4f}')
# The gain of the law mathematics' defaults (gain 0.5, floor 0.05) against the shipped 0.25. A direction at s = mu keeps (1 - g/2)^8 after eight plays.
for g in (0.5, 0.25):
    print(f'      gain {g}: a direction at s = mu keeps {100 * (1 - g / 2) ** 8:.2f} % after 8 plays')
check('gain 0.5: 0.75^8 = 10.01 %', round(100 * 0.75 ** 8, 2) == 10.01)
done()
