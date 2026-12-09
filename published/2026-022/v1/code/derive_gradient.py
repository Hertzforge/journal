"""`gradient`: its rate, its published condition and its comparison with `matrix`.

gradient.rs:70-94: step = g a H^H W x, a = 1 / s_max(W^(1/2) H)^2. Checks: on an exact model the
error rate in direction i is 1 - g s_i^2 / s_max^2, and the published monotone condition
(Rogers et al. 2024 Theorem 5, 0 < beta ||G||^2 < 2) is 0 < g < 2 with beta = g a; the
eigenvalues under model error are those of g a Hm^H W H, equal to g c s_i^2 / s_max^2 only when
H = c Hm; the first drive at gain 1; the step's size is never amplified; gradient against matrix
in a weak direction.
"""
import math

import numpy as np

from derive_common import check, crandn, done, inverse_of

rng = np.random.default_rng(5)
print('gradient')


def grad_step(Hm, sw, x, g):
    s = np.linalg.svd(sw[:, None] * Hm, compute_uv=False)
    a = g / s[0] ** 2
    return a * Hm.conj().T @ (x * sw ** 2)


n, m = 6, 3
U, _ = np.linalg.qr(crandn(rng, n, n))
V, _ = np.linalg.qr(crandn(rng, m, m))
sv = np.array([2.0, 0.5, 0.05])
H = U[:, :m] @ np.diag(sv) @ V.conj().T
sw = np.ones(n)
g = 0.5
# error-side operator on the reachable part: I - g a H H^H; its eigenvalues on range(H)
Le = np.eye(n) - g / sv[0] ** 2 * H @ H.conj().T
ev = np.sort(np.linalg.eigvalsh(Le))
pred = np.sort(np.concatenate([1 - g * sv ** 2 / sv[0] ** 2, np.ones(n - m)]))
check('exact model: error eigenvalues 1 - g s_i^2/s_max^2 (and 1 off the range)', np.allclose(ev, pred, atol=1e-12),
      f'{np.round(1 - g * sv ** 2 / sv[0] ** 2, 6)}')
for gg in (0.5, 1.0, 1.9, 2.1):
    nrm = np.linalg.norm(np.eye(n) - gg / sv[0] ** 2 * H @ H.conj().T, 2)
    print(f'      g {gg}: beta ||G||^2 = {gg:.2f}, ||L_e|| = {nrm:.4f}')
check('Theorem 5 form: ||L_e|| <= 1 for g < 2, > 1 for g > 2',
      np.linalg.norm(np.eye(n) - 1.9 / sv[0] ** 2 * H @ H.conj().T, 2) <= 1 + 1e-12 and
      np.linalg.norm(np.eye(n) - 2.1 / sv[0] ** 2 * H @ H.conj().T, 2) > 1)

# under model error: the eigenvalues of the drive iteration are 1 - eig(g a Hm^H W H)
Hm = H @ (np.eye(m) + 0.3 * crandn(rng, m, m))
s_m = np.linalg.svd(Hm, compute_uv=False)
M = g / s_m[0] ** 2 * Hm.conj().T @ H
T = np.eye(m) - M
D = crandn(rng, m)
step = grad_step(Hm, sw, np.zeros(n) - H @ D, g)
check('drive iteration matrix = I - g a Hm^H W H', np.linalg.norm((D + step) - T @ D) < 1e-12)
c = 0.8 * np.exp(1j * math.radians(40))
Hc = c * Hm
ev_c = np.sort_complex(np.linalg.eigvals(g / s_m[0] ** 2 * Hm.conj().T @ Hc))
pred_c = np.sort_complex(g * c * s_m ** 2 / s_m[0] ** 2)
check('H = c Hm: eigenvalues g c s_i^2/s_max^2', np.allclose(ev_c, pred_c, atol=1e-12))
# a general error: not of that form
ev_g = np.linalg.eigvals(M)
pred_try = g * s_m ** 2 / s_m[0] ** 2
check('general model error: eigenvalues differ from that form',
      not np.allclose(np.sort_complex(ev_g), np.sort_complex(pred_try.astype(complex)), atol=1e-3),
      f'eig {np.round(ev_g, 3)}')

# first drive at gain 1 (gradient.rs:114): D_first = a H^H R; on an exact model the error left in
# direction i is 1 - s_i^2/s_max^2 of the reference there
R = crandn(rng, n)
D_first = grad_step(H, sw, R, 1.0)
E_first = R - H @ D_first
cR = U[:, :m].conj().T @ R
cE = U[:, :m].conj().T @ E_first
check('first drive: strongest direction reached, others left 1 - s_i^2/s_max^2',
      np.allclose(cE / cR, 1 - sv ** 2 / sv[0] ** 2, atol=1e-12), f'{np.round(1 - sv ** 2 / sv[0] ** 2, 6)}')

# never amplified: |a H^H W x| <= |W^(1/2) x| / s_max
worst = 0.0
for _ in range(1000):
    Hr = crandn(rng, n, m) * np.array([1.0, 0.1, 1e-4])
    swr = rng.uniform(0.2, 2.0, n)
    x = crandn(rng, n)
    st = grad_step(Hr, swr, x, 1.0)
    smax = np.linalg.svd(swr[:, None] * Hr, compute_uv=False)[0]
    worst = max(worst, np.linalg.norm(st) * smax / np.linalg.norm(swr * x))
check('1000 draws: |step| <= |W^(1/2) x| / s_max at gain 1', worst <= 1 + 1e-12, f'largest ratio {worst:.4f}')

# weak direction: plays for a tenfold fall, gradient at its default (0.5) against matrix as shipped
print('      plays for a tenfold fall: gradient g 0.5 / matrix shipped g 0.25 floor 0.01')
for r in (0.5, 0.1, 0.01):
    qg = 1 - 0.5 * r ** 2
    qm = 1 - 0.25 * r ** 2 / (r ** 2 + 0.01 ** 2)
    print(f'      s/s_max {r}: gradient {math.log(0.1) / math.log(qg):.1f}, matrix {math.log(0.1) / math.log(qm):.1f}')
# Where gradient (g 0.5) beats matrix as shipped (g 0.25, floor 0.01):
# 0.5 r^2 > 0.25 r^2 / (r^2 + 1e-4)  <=>  r^2 > 0.5 - 1e-4
r_x = math.sqrt(0.5 - 1e-4)
rr = np.linspace(0.01, 1, 99001)
faster = 0.5 * rr ** 2 > 0.25 * rr ** 2 / (rr ** 2 + 1e-4)
check('gradient faster exactly above s/s_max = sqrt(0.4999)', abs(rr[np.argmax(faster)] - r_x) < 2e-5,
      f'crossover {r_x:.5f}; at 0.8: gradient {math.log(0.1) / math.log(1 - 0.5 * 0.64):.2f}, '
      f'matrix {math.log(0.1) / math.log(1 - 0.25 * 0.64 / (0.64 + 1e-4)):.2f} plays')
done()
