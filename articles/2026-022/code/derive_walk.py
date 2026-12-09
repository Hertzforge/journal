"""The walk between plays on one frequency line.

D+ = D + L (R - Y), Y = H D. Checks: the error and drive recursions; the fixed point
D* = (L H)^-1 L R and its independence of the gain; the settled error as an oblique projection,
never below the least-squares residual; the wide case's drive staying in the row space.
"""
import numpy as np

from derive_common import check, crandn, done, inverse_of

rng = np.random.default_rng(1)
print('the walk between plays')

# Recursions, for each shape
for n, m in ((4, 4), (8, 3), (3, 6)):
    H = crandn(rng, n, m)
    L = crandn(rng, m, n)
    R = crandn(rng, n)
    D = crandn(rng, m)
    E = R - H @ D
    D_next = D + L @ (R - H @ D)
    E_next = R - H @ D_next
    err_e = np.linalg.norm(E_next - (np.eye(n) - H @ L) @ E)
    err_d = np.linalg.norm(D_next - ((np.eye(m) - L @ H) @ D + L @ R))
    check(f'{n}x{m}: E+ = (I - H L) E', err_e < 1e-12, f'residual {err_e:.1e}')
    check(f'{n}x{m}: D+ = (I - L H) D + L R', err_d < 1e-12, f'residual {err_d:.1e}')

# Fixed point on a tall setup with a model error, L = g Z, Z = pinv(model)
n, m = 10, 4
H = crandn(rng, n, m)
Hm = H @ (np.eye(m) + 0.15 * crandn(rng, m, m))
Z = np.linalg.pinv(Hm)
R = crandn(rng, n)
for g in (0.25, 0.5, 1.0):
    L = g * Z
    rad = max(abs(np.linalg.eigvals(np.eye(m) - L @ H)))
    D = np.zeros(m, complex)
    for _ in range(3000):
        D = D + L @ (R - H @ D)
    Dstar = np.linalg.solve(L @ H, L @ R)
    Dstar_g1 = np.linalg.solve(Z @ H, Z @ R)
    check(f'g = {g}: spectral radius of I - L H below 1', rad < 1, f'{rad:.4f}')
    check(f'g = {g}: iterate reaches (L H)^-1 L R', np.linalg.norm(D - Dstar) < 1e-10,
          f'{np.linalg.norm(D - Dstar):.1e}')
    check(f'g = {g}: fixed point the same as at g = 1', np.linalg.norm(Dstar - Dstar_g1) < 1e-12,
          f'{np.linalg.norm(Dstar - Dstar_g1):.1e}')

# Settled error P R, P = I - H (Z H)^-1 Z is a projection (P^2 = P), oblique in general,
# and |P R| >= |(I - H H+) R| because P R = R - H x for x = (Z H)^-1 Z R.
P = np.eye(n) - H @ np.linalg.solve(Z @ H, Z)
Pls = np.eye(n) - H @ np.linalg.pinv(H)
check('P^2 = P', np.linalg.norm(P @ P - P) < 1e-12, f'{np.linalg.norm(P @ P - P):.1e}')
check('P H = 0 (the reachable part is removed)', np.linalg.norm(P @ H) < 1e-12)
# a drive-side model error (model = H M, M invertible) keeps the column space: P is orthogonal and
# the settled error is the least-squares residual exactly
check('drive-side error H M: P = I - H H+ (orthogonal)', np.linalg.norm(P - Pls) < 1e-12,
      f'|P - (I - H H+)| = {np.linalg.norm(P - Pls):.1e}')
# a control-side model error (model = (I + E) H) turns the column space: P is oblique
Hm = (np.eye(n) + 0.2 * crandn(rng, n, n)) @ H
Z = np.linalg.pinv(Hm)
P = np.eye(n) - H @ np.linalg.solve(Z @ H, Z)
check('control-side error (I + E) H: P^2 = P', np.linalg.norm(P @ P - P) < 1e-12)
check('control-side error (I + E) H: P not Hermitian (oblique)', np.linalg.norm(P - P.conj().T) > 1e-3,
      f'|P - P^H| = {np.linalg.norm(P - P.conj().T):.3f}')
worst = np.inf
for _ in range(2000):
    H = crandn(rng, n, m)
    Hm = H @ (np.eye(m) + 0.3 * crandn(rng, m, m)) + 0.1 * crandn(rng, n, m)
    Z = np.linalg.pinv(Hm)
    R = crandn(rng, n)
    es = np.linalg.norm((np.eye(n) - H @ np.linalg.solve(Z @ H, Z)) @ R)
    el = np.linalg.norm((np.eye(n) - H @ np.linalg.pinv(H)) @ R)
    worst = min(worst, es / el)
check('2000 draws: settled / least-squares residual never below 1', worst >= 1 - 1e-12,
      f'smallest ratio {worst:.6f}')
# exact model: P is the orthogonal projection
H = crandn(rng, n, m)
Z = np.linalg.pinv(H)
P = np.eye(n) - H @ np.linalg.solve(Z @ H, Z)
check('exact model: P = I - H H+', np.linalg.norm(P - (np.eye(n) - H @ np.linalg.pinv(H))) < 1e-12)

# Wide setup: L H singular, the drive's null-space part never moves; started from a drive
# in the row space the iterate reaches the least-norm solution H+ R
n, m = 3, 6
H = crandn(rng, n, m)
Z = np.linalg.pinv(H)
R = crandn(rng, n)
D = 0.3 * Z @ R
for _ in range(200):
    D = D + 0.5 * Z @ (R - H @ D)
check('wide, exact model: reaches H+ R', np.linalg.norm(D - Z @ R) < 1e-12)
D_first = crandn(rng, m)
N = np.eye(m) - Z @ H
D = D_first.copy()
for _ in range(200):
    D = D + 0.5 * Z @ (R - H @ D)
check('wide: null-space part of the drive is never changed', np.linalg.norm(N @ (D - D_first)) < 1e-12)
check('wide: error still reaches zero', np.linalg.norm(R - H @ D) < 1e-12)
# The shipped inverse is the weighted Tikhonov Z, for which Z H != M^-1. The
# general fixed point (Z H)^-1 Z R = (Hm^H W H)^-1 Hm^H W R does not depend on mu.
n, m = 10, 4
worst_mu, worst_ls, worst_wls, gap_zh = 0.0, 0.0, 0.0, 0.0
ratios_w = []
for _ in range(300):
    H = crandn(rng, n, m)
    M = np.eye(m) + 0.4 * crandn(rng, m, m)
    w = rng.uniform(0.2, 3.0, n)
    R = crandn(rng, n)
    for Hm, tag in ((H @ M, 'drive'), ((np.eye(n) + 0.2 * crandn(rng, n, n)) @ H, 'control')):
        W = np.diag(w)
        gen = np.linalg.solve(Hm.conj().T @ W @ H, Hm.conj().T @ W @ R)
        smax = np.linalg.svd(np.sqrt(w)[:, None] * Hm, compute_uv=False)[0]
        for floor in (0.0, 0.01, 0.05, 0.3):
            Z = inverse_of(Hm, np.sqrt(w), 'tikhonov', floor * smax)
            Ds = np.linalg.solve(Z @ H, Z @ R)
            worst_mu = max(worst_mu, np.linalg.norm(Ds - gen) / np.linalg.norm(gen))
            if tag == 'drive' and floor > 0:
                gap_zh = max(gap_zh, np.linalg.norm(Z @ H - np.linalg.inv(M)))
        if tag == 'drive':
            wls = np.linalg.solve(H.conj().T @ W @ H, H.conj().T @ W @ R)
            worst_wls = max(worst_wls, np.linalg.norm(gen - wls) / np.linalg.norm(wls))
            ratios_w.append(np.linalg.norm(R - H @ gen) / np.linalg.norm((np.eye(n) - H @ np.linalg.pinv(H)) @ R))
            Z1 = inverse_of(Hm, np.ones(n), 'tikhonov', 0.05 * np.linalg.svd(Hm, compute_uv=False)[0])
            e1 = np.linalg.norm(R - H @ np.linalg.solve(Z1 @ H, Z1 @ R))
            worst_ls = max(worst_ls, abs(e1 / np.linalg.norm((np.eye(n) - H @ np.linalg.pinv(H)) @ R) - 1))
check('300 draws, both error sides, floors 0 to 0.3: D* = (Hm^H W H)^-1 Hm^H W R, free of mu', worst_mu < 1e-10,
      f'largest relative difference {worst_mu:.1e}')
check('Tikhonov Z: Z H is not M^-1 (the first proof step does not apply)', gap_zh > 1e-2, f'largest |Z H - M^-1| {gap_zh:.3f}')
check('drive-side error, weights: D* is the weighted least-squares drive', worst_wls < 1e-10, f'{worst_wls:.1e}')
check('drive-side error, unit weights, Tikhonov: settled error = least-squares residual', worst_ls < 1e-10, f'{worst_ls:.1e}')
ratios_w = np.array(ratios_w)
check('drive-side error, unequal weights: settled error above the unweighted residual', ratios_w.min() >= 1 - 1e-12,
      f'ratio {ratios_w.min():.6f} to {ratios_w.max():.6f}, median {np.median(ratios_w):.6f}')

# Under model error the fixed part of the drive is in null(Hm), not null(H)
n, m = 3, 6
H = crandn(rng, n, m)
Hm = H + 0.3 * crandn(rng, n, m)
Z = np.linalg.pinv(Hm)
R = crandn(rng, n)
D_first = crandn(rng, m)
D = D_first.copy()
for _ in range(400):
    D = D + 0.5 * Z @ (R - H @ D)
Nm = np.eye(m) - np.linalg.pinv(Hm) @ Hm
Nt = np.eye(m) - np.linalg.pinv(H) @ H
check('wide, model error: part in null(Hm) never changes', np.linalg.norm(Nm @ (D - D_first)) < 1e-12,
      f'{np.linalg.norm(Nm @ (D - D_first)):.1e}')
check('wide, model error: part in null(H) does change', np.linalg.norm(Nt @ (D - D_first)) > 1e-3,
      f'{np.linalg.norm(Nt @ (D - D_first)):.3f}')
done()
