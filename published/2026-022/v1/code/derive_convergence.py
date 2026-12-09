"""Convergence of the walk: the gain interval, the best gain, tall setups and transient growth.

Checks: |1 - g lambda| < 1 exactly when 0 < g < 2 cos(phi) / rho; the best gain and the plays a
tenfold fall takes; the testbed's predictions; on a tall setup H L has
n - m zero eigenvalues and the nonzero ones are those of L H; the error-side norm condition
(Balasubramanya Eq. 2.47, De Cuyper Eq. 4) can never hold on a tall setup with an unreachable
part while the drive-side one (Johansson Eq. 3.13) can; a spectral radius below 1 with a norm
above 1 grows before it falls; the Survey's tall example (Hertzforge Journal 2026-020), re-run
from its own seed.
"""
import math

import numpy as np

from derive_common import check, crandn, done

rng = np.random.default_rng(4)
print('convergence')

# The gain interval, on a grid of (rho, phi, g)
bad = 0
for rho in (0.3, 0.7, 1.0, 1.5, 3.0):
    for phi in np.radians(np.arange(-179, 180, 7)):
        lam = rho * np.exp(1j * phi)
        for g in np.linspace(0.001, 3.0, 600):
            a = abs(1 - g * lam) < 1
            b = 0 < g < 2 * math.cos(phi) / rho
            if a != b and abs(g - 2 * math.cos(phi) / rho) > 1e-9:
                bad += 1
check('|1 - g lambda| < 1 iff 0 < g < 2 cos(phi)/rho (grid of 5 x 52 x 600)', bad == 0, f'{bad} mismatches')
lam = 0.9 * np.exp(1j * math.radians(95))
check('phase 95 deg: no gain contracts', all(abs(1 - g * lam) >= 1 for g in np.linspace(1e-4, 5, 5000)))

# Best gain g rho = cos(phi), factor |sin(phi)|, plays for a tenfold fall
for deg in (30, 60, 80):
    phi = math.radians(deg)
    gs = np.linspace(1e-4, 2, 200001)
    lam = np.exp(1j * phi)
    q = np.abs(1 - gs * lam)
    check(f'phi {deg}: best g rho = cos(phi), factor |sin(phi)|',
          abs(gs[q.argmin()] - math.cos(phi)) < 1e-4 and abs(q.min() - abs(math.sin(phi))) < 1e-8,
          f'best g {gs[q.argmin()]:.4f}, factor {q.min():.4f}, plays for tenfold '
          f'{math.log(0.1) / math.log(abs(math.sin(phi))):.1f}')

# The testbed convention: "the model is 1.5 e^{j45} times the truth" -> lambda = (1/1.5) e^{-j45}
pred = {}
for (size, deg) in ((1.5, 45), (1.0, 100)):
    lam = (1 / size) * np.exp(-1j * math.radians(deg))
    for g in (1.0, 0.5, 0.25):
        pred[(size, deg, g)] = abs(1 - g * lam)
print('      testbed predictions |1 - g lambda|:')
for k, v in pred.items():
    print(f'        model {k[0]} at {k[1]} deg, gain {k[2]}: {v:.4f}')
check('testbed predictions: 0.7083, 0.7998, 0.8900 at 1.5 and 45 deg',
      [round(pred[(1.5, 45, g)], 4) for g in (1.0, 0.5, 0.25)] == [0.7083, 0.7998, 0.8900])
check('testbed predictions: 1.532 at gain 1, size 1, 100 deg', round(pred[(1.0, 100, 1.0)], 3) == 1.532,
      f'gain 0.5: {pred[(1.0, 100, 0.5)]:.4f}, gain 0.25: {pred[(1.0, 100, 0.25)]:.4f}')
lam_wrong = 1.5 * np.exp(1j * math.radians(45))       # rho read as model over true
check('reading rho the other way would predict a different factor at gain 1',
      abs(abs(1 - lam_wrong) - pred[(1.5, 45, 1.0)]) > 0.05, f'{abs(1 - lam_wrong):.4f}')

# Tall: spectrum of H L is that of L H plus n - m zeros
n, m = 9, 4
H = crandn(rng, n, m)
Hm = (np.eye(n) + 0.2 * crandn(rng, n, n)) @ H
L = 0.5 * np.linalg.pinv(Hm)
ehl = np.linalg.eigvals(H @ L)
elh = np.linalg.eigvals(L @ H)
nz = np.sort_complex(ehl[np.abs(ehl) > 1e-10])
check('tall: H L has n - m zero eigenvalues', np.sum(np.abs(ehl) < 1e-10) == n - m)
check('tall: nonzero eigenvalues of H L = eigenvalues of L H', np.allclose(nz, np.sort_complex(elh), atol=1e-10))
check('tall: I - H L has eigenvalue 1 (n - m times), so its spectral radius is at least 1',
      np.sum(np.abs(np.linalg.eigvals(np.eye(n) - H @ L) - 1) < 1e-10) == n - m)

# Norm conditions. Error side ||I - H L|| >= 1 always on a tall setup (a vector with L v = 0
# is left alone); drive side ||I - L H|| can be below 1.
worst_err_side = np.inf
drive_side_below = 0
for _ in range(500):
    H = crandn(rng, n, m)
    Hm = (np.eye(n) + 0.1 * crandn(rng, n, n)) @ H
    L = 0.5 * np.linalg.pinv(Hm)
    worst_err_side = min(worst_err_side, np.linalg.norm(np.eye(n) - H @ L, 2))
    drive_side_below += np.linalg.norm(np.eye(m) - L @ H, 2) < 1
check('tall, 500 draws: ||I - H L||_2 never below 1 (error side, Balasubramanya Eq. 2.47, De Cuyper Eq. 4)',
      worst_err_side >= 1 - 1e-12, f'smallest {worst_err_side:.6f}')
check('tall, 500 draws: ||I - L H||_2 below 1 on some (drive side, Johansson Eq. 3.13)', drive_side_below > 0,
      f'{100 * drive_side_below / 500:.1f} % of draws')
# the error-side recursion on the reachable part: with P = H (L H)^-1 L (projection onto range H
# along null L), E_k - E_inf = (I - H L)^k (E_0 - E_inf), and (I - H L) restricted there has the
# eigenvalues 1 - eig(L H)
H = crandn(rng, n, m)
Hm = (np.eye(n) + 0.1 * crandn(rng, n, n)) @ H
L = 0.5 * np.linalg.pinv(Hm)
R = crandn(rng, n)
Einf = (np.eye(n) - H @ np.linalg.solve(L @ H, L)) @ R
E = R.copy()
for _ in range(60):
    E = (np.eye(n) - H @ L) @ E
check('tall: E_k -> (I - H (L H)^-1 L) R', np.linalg.norm(E - Einf) < 1e-10, f'{np.linalg.norm(E - Einf):.1e}')

# Asymptotic is not monotone: spectral radius 0.5, norm about 5
T = np.array([[0.5, -5.0], [0.0, 0.5]])
x = np.array([0.0, 1.0])
norms = [1.0]
for _ in range(12):
    x = T @ x
    norms.append(np.linalg.norm(x))
check('non-normal I - L H: radius 0.5, the error grows before it falls',
      max(norms) > 4 and norms[-1] < 0.05, ' '.join(f'{v:.2f}' for v in norms[:8]))
# a gain inside 2 cos(phi)/rho per eigenvalue that still rises on the first play, with a real H
H2 = np.array([[1.0, 0.0], [0.0, 1.0]])
L2 = 0.5 * np.array([[1.0, 8.0], [0.0, 1.0]])
T2 = np.eye(2) - L2 @ H2
check('eigenvalues of L H all 0.5 (inside the gain limit), first-play drive-error growth',
      np.allclose(np.linalg.eigvals(L2 @ H2), 0.5) and np.linalg.norm(T2, 2) > 1, f'||I - L H|| = {np.linalg.norm(T2, 2):.3f}')

# A drive-side norm below 1 gives monotone decay of the drive's distance to D*
H = crandn(rng, 5, 5)
L = 0.5 * np.linalg.inv(H @ (np.eye(5) + 0.05 * crandn(rng, 5, 5)))
R = crandn(rng, 5)
Ds = np.linalg.solve(L @ H, L @ R)
D = np.zeros(5, complex)
dist = []
for _ in range(20):
    dist.append(np.linalg.norm(D - Ds))
    D = D + L @ (R - H @ D)
c = np.linalg.norm(np.eye(5) - L @ H, 2)
check('||I - L H|| = c < 1: distance falls every play by at least c (Johansson Eq. 3.13 and 3.14)',
      c < 1 and all(dist[i + 1] <= c * dist[i] + 1e-14 for i in range(19)), f'c = {c:.4f}')

# The Survey's tall example re-run (same seed and order as code/derivation_checks.py)
n, m, err, g = 12, 4, 0.2, 0.5
rng2 = np.random.default_rng(20261129)
H = crandn(rng2, n, m)


def model_error(rng_, H_):
    E_ = crandn(rng_, n, n)
    return err * E_ * np.linalg.norm(H_, 2) / np.linalg.norm(E_ @ H_, 2)


Hm = (np.eye(n) + model_error(rng2, H)) @ H
Z = np.linalg.pinv(Hm)
R = crandn(rng2, n)
ZH = Z @ H
es = np.linalg.norm((np.eye(n) - H @ np.linalg.solve(ZH, Z)) @ R)
el = np.linalg.norm((np.eye(n) - H @ np.linalg.pinv(H)) @ R)
print(f'      Survey tall example: |R| {np.linalg.norm(R):.4f}, settled {es:.4f}, least squares {el:.4f}, '
      f'largest |eig(I - g Z H)| {max(abs(np.linalg.eigvals(np.eye(m) - g * ZH))):.4f}')
check('Survey tall example reproduced (3.177, 3.1661, 3.5727)',
      (round(es, 4), round(el, 4), round(float(np.linalg.norm(R)), 4)) == (3.177, 3.1661, 3.5727))
ratios, larger = [], 0
for _ in range(1000):
    H = crandn(rng2, n, m)
    Hm = (np.eye(n) + model_error(rng2, H)) @ H
    Z = np.linalg.pinv(Hm)
    R = crandn(rng2, n)
    ZH = Z @ H
    es = np.linalg.norm((np.eye(n) - H @ np.linalg.solve(ZH, Z)) @ R)
    el = np.linalg.norm((np.eye(n) - H @ np.linalg.pinv(H)) @ R)
    larger += es > el * (1 + 1e-12)
    ratios.append(es / el)
    np.linalg.eigvals(np.eye(m) - g * ZH)
ratios = np.array(ratios)
check('Survey 1000 draws reproduced (100 %, median 1.0052, largest 1.0201)',
      (larger, round(float(np.median(ratios)), 4), round(float(ratios.max()), 4)) == (1000, 1.0052, 1.0201),
      f'{larger / 10:.1f} %, median {np.median(ratios):.4f}, largest {ratios.max():.4f}')
done()
