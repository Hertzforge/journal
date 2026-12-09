"""`followed`: the H1 estimate, the blend, the secant update and the noise tests.

Checks: the H1 estimate G_yd G_dd^-1 from summed Welch products (followed.rs:408-468, 758-765)
recovers a linear response with no noise; the multiple coherence of followed.rs:766-774 is
gyd Gdd^-1 gyd^H / gyy and equals 1 - residual / gyy; the noise of a windowed transform; the
one-play blend's contraction; the secant update's minimizer and SVD form (followed.rs:850-891);
its Broyden limit; delta against the noise's expected Gram; the model error is reduced only in
the span of dD; the noise thresholds against the noise of m drives; Wang 2019 Eq. 19 as the inverse
of the plain forward secant on a square setup.
"""
import math

import numpy as np

from derive_common import check, crandn, done

rng = np.random.default_rng(7)
print('followed')

n, m, nfft, segs = 4, 2, 64, 40
Htrue = crandn(rng, n, m)
# frequency-domain stand-in for the windowed segments: x_s (m), y_s = H x_s (+ noise)
X = crandn(rng, segs, m)
Y = X @ Htrue.T
gdd = sum(np.outer(x, x.conj()) for x in X)
gyd = sum(np.outer(y, x.conj()) for x, y in zip(X, Y))
gyy = np.sum(np.abs(Y) ** 2, axis=0)
H1 = gyd @ np.linalg.inv(gdd)
check('no noise: H1 = G_yd G_dd^-1 recovers the response', np.linalg.norm(H1 - Htrue) < 1e-12)
coh = np.array([np.real(H1[c] @ gyd[c].conj()) / gyy[c] for c in range(n)])
check('no noise: multiple coherence 1 on every control', np.allclose(coh, 1, atol=1e-12))
Yn = Y + 0.3 * crandn(rng, segs, n)
gyd = sum(np.outer(y, x.conj()) for x, y in zip(X, Yn))
gyy = np.sum(np.abs(Yn) ** 2, axis=0)
H1 = gyd @ np.linalg.inv(gdd)
coh = np.array([np.real(H1[c] @ gyd[c].conj()) / gyy[c] for c in range(n)])
coh2 = np.array([np.real(gyd[c] @ np.linalg.inv(gdd) @ gyd[c].conj()) / gyy[c] for c in range(n)])
resid = np.array([np.sum(np.abs(Yn[:, c] - X @ H1[c]) ** 2) for c in range(n)])
check('code form Re(h . gyd^H)/gyy = gyd Gdd^-1 gyd^H / gyy', np.allclose(coh, coh2, atol=1e-12))
check('multiple coherence = 1 - (least-squares residual power) / gyy', np.allclose(coh, 1 - resid / gyy, atol=1e-12),
      f'{np.round(coh, 4)}')

# noise of one transform: E|FFT|^2 = N sigma^2 (rectangular), sigma^2 sum w^2 (windowed);
# summed over segs segments, noise_gain = segs sum w^2 (followed.rs:427)
N = 256
win = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N) / N)
trials = 20000
x = rng.standard_normal((trials, N))
P_rect = np.mean(np.abs(np.fft.rfft(x, axis=1)[:, 10]) ** 2)
P_win = np.mean(np.abs(np.fft.rfft(x * win, axis=1)[:, 10]) ** 2)
check('rectangular: E|X_k|^2 = N sigma^2', abs(P_rect / N - 1) < 0.03, f'{P_rect / N:.4f}')
check('Hann: E|X_k|^2 = sigma^2 sum w^2 (= 3N/8)', abs(P_win / np.sum(win ** 2) - 1) < 0.03,
      f'{P_win / np.sum(win ** 2):.4f}; sum w^2 / N = {np.sum(win ** 2) / N:.4f}')
vd = np.var(rng.standard_normal(200000) - rng.standard_normal(200000))
check('difference of two plays doubles the variance (the 2 in 2 N sigma^2)', abs(vd / 2 - 1) < 0.02, f'{vd:.4f}')

# the one-play threshold: sqrt(trace Gdd) against noise_multiple sqrt(noise_gain sigma_d^2)
# (followed.rs:733-741). With pure drive noise in m drives, trace = m noise_gain sigma_d^2.
ratio_ok = True
for mm in (1, 4, 12):
    sig_d = 1.0
    Xn = (rng.standard_normal((4000, mm)) + 1j * rng.standard_normal((4000, mm))) / math.sqrt(2) * sig_d
    tr = np.sum(np.abs(Xn) ** 2) / 4000
    print(f'      m = {mm}: sqrt(trace) of pure noise per segment = {math.sqrt(tr):.3f} x one drive noise '
          f'(sqrt m = {math.sqrt(mm):.3f}); a 10x test is then {10 / math.sqrt(tr):.2f}x the total noise')
    ratio_ok &= abs(math.sqrt(tr) / math.sqrt(mm) - 1) < 0.03
check('pure noise in m drives: sqrt(trace G_dd) = sqrt(m) x one drive noise', ratio_ok)

# one-play blend with an exact estimate: model error shrinks by (1 - w c) per play
w_up, c = 0.25, 0.97
Hm = Htrue + 0.5 * crandn(rng, n, m)
errs = []
for _ in range(10):
    errs.append(np.linalg.norm(Hm - Htrue))
    Hm = (1 - w_up * c) * Hm + w_up * c * Htrue
ratios = [errs[i + 1] / errs[i] for i in range(9)]
check('blend toward an exact estimate: model error x (1 - w c) a play', np.allclose(ratios, 1 - w_up * c, atol=1e-12),
      f'{1 - w_up * c:.4f}; plays for tenfold at c = 1: {math.log(0.1) / math.log(1 - w_up):.1f}')

# secant: H' = H + w (dY - H dD) K, K = dD^H (dD dD^H + delta I)^-1 = V diag(s/(s^2 + delta)) U^H
q = 5
dD = crandn(rng, m, q)
Hm = Htrue + 0.4 * crandn(rng, n, m)
dY = Htrue @ dD + 0.01 * crandn(rng, n, q)
delta = 0.3
K = dD.conj().T @ np.linalg.inv(dD @ dD.conj().T + delta * np.eye(m))
Uu, s, Vh = np.linalg.svd(dD, full_matrices=False)
Ks = (Vh.conj().T * (s / (s ** 2 + delta))) @ Uu.conj().T
check('K = dD^H (dD dD^H + delta I)^-1 = V diag(s/(s^2 + delta)) U^H', np.linalg.norm(K - Ks) < 1e-12)
Hp = Hm + (dY - Hm @ dD) @ K           # w = 1
# minimizer of ||dY - H' dD||_F^2 + delta ||H' - H||_F^2: the normal equations
grad = -(dY - Hp @ dD) @ dD.conj().T + delta * (Hp - Hm)
check('w = 1: minimizes |dY - H dD|^2 + delta |H - H_old|^2 (gradient zero)', np.linalg.norm(grad) < 1e-12)
# Broyden limit: q = 1, delta -> 0
d1 = crandn(rng, m, 1)
y1 = Htrue @ d1
Kb = d1.conj().T / (np.linalg.norm(d1) ** 2)
# formed as the code forms it (SVD of dD, followed.rs:861-871), so no near-singular solve
u1, s1, vh1 = np.linalg.svd(d1, full_matrices=False)
for dl in (1e-3, 1e-6, 1e-9):
    K0 = (vh1.conj().T * (s1 / (s1 ** 2 + dl))) @ u1.conj().T
    print(f'      delta {dl:g}: |K - Broyden| / |Broyden| = {np.linalg.norm(Kb - K0) / np.linalg.norm(Kb):.1e}')
check('q = 1, delta -> 0: K -> Broyden dD^H / |dD|^2', np.linalg.norm(Kb - K0) < 1e-6 * np.linalg.norm(Kb))
check('push-through: K = (dD^H dD + delta)^-1 dD^H for q = 1',
      np.linalg.norm(K0 - d1.conj().T / (np.linalg.norm(d1) ** 2 + 1e-9)) < 1e-12)
# noise gain of K: largest is 1/(2 sqrt(delta)) whatever dD; Broyden's is 1/|dD|
for size in (1.0, 1e-2, 1e-4):
    d1s = size * d1 / np.linalg.norm(d1)
    Kd = d1s.conj().T @ np.linalg.inv(d1s @ d1s.conj().T + delta * np.eye(m))
    print(f'      |dD| = {size:g}: |K| regularized {np.linalg.norm(Kd, 2):.4g} (bound {1 / (2 * math.sqrt(delta)):.4g}), '
          f'Broyden {1 / size:.4g}')
# delta = q sigma^2 is the expected Gram of an m x q noise matrix: E[N N^H] = q sigma^2 I
sig2 = 0.7
acc = np.zeros((m, m), complex)
T_ = 20000
for _ in range(T_):
    Nn = math.sqrt(sig2) * crandn(rng, m, q)
    acc += Nn @ Nn.conj().T
acc /= T_
check('E[N N^H] = q sigma^2 I for m x q noise of variance sigma^2', np.allclose(acc, q * sig2 * np.eye(m), atol=0.05 * q * sig2),
      f'diag {np.round(np.real(np.diag(acc)) / (q * sig2), 3)}')
# model error after the update, noise-free dY: E' = E (I - w dD K); reduced only in span(dD)
dD = crandn(rng, m, 1)
dY = Htrue @ dD
Hm = Htrue + 0.4 * crandn(rng, n, m)
K = dD.conj().T @ np.linalg.inv(dD @ dD.conj().T + delta * np.eye(m))
Hp = Hm + 0.25 * (dY - Hm @ dD) @ K
E0, E1 = Hm - Htrue, Hp - Htrue
check('noise-free: E\' = E (I - w dD K)', np.linalg.norm(E1 - E0 @ (np.eye(m) - 0.25 * dD @ K)) < 1e-12)
u = dD[:, 0] / np.linalg.norm(dD)
Pp = np.eye(m) - np.outer(u, u.conj())
s2 = np.linalg.norm(dD) ** 2
check('error off span(dD) unchanged; along it x (1 - w s^2/(s^2 + delta))',
      np.linalg.norm((E1 - E0) @ Pp) < 1e-12 and abs(np.linalg.norm(E1 @ u) / np.linalg.norm(E0 @ u) - (1 - 0.25 * s2 / (s2 + delta))) < 1e-12,
      f'factor {1 - 0.25 * s2 / (s2 + delta):.4f}')

# Wang 2019 Eq. 19 against the plain forward secant: square, Z = H^-1
mm = 3
Hs = crandn(rng, mm, mm)
Zs = np.linalg.inv(Hs)
sd = crandn(rng, mm)                  # the drive change, s_k
dy = crandn(rng, mm)                  # the response change
Hb = Hs + np.outer(dy - Hs @ sd, sd.conj()) / np.vdot(sd, sd)
Zw = (np.eye(mm) + np.outer(sd - Zs @ dy, sd.conj()) / np.vdot(sd, Zs @ dy)) @ Zs
check('square: Wang Eq. 19 inverse update = inverse of the plain forward secant (Sherman-Morrison)',
      np.linalg.norm(Zw - np.linalg.inv(Hb)) < 1e-10, f'{np.linalg.norm(Zw - np.linalg.inv(Hb)):.1e}')
# The identity needs <Z dy, s> = s^H Z dy; the other order fails on complex data
Zw2 = (np.eye(mm) + np.outer(sd - Zs @ dy, sd.conj()) / np.vdot(Zs @ dy, sd)) @ Zs
rel = np.linalg.norm(Zw2 - np.linalg.inv(Hb)) / np.linalg.norm(np.linalg.inv(Hb))
check('with <a, b> = a^H b (that is (Z dy)^H s) the identity does not hold', rel > 1e-3, f'relative difference {rel:.3f}')
done()
