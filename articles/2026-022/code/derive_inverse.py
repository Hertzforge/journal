"""The regularized inverse and the model between grid lines.

Checks: the SVD filter form of inverse.rs equals the closed Tikhonov form of Schultz 2019 Eq. 13
with the weights; a control of weight zero takes no part; the largest inverse gain is 1/(2 mu);
truncation equals the pseudo-inverse at an infinite limit; magnitude and unwrapped-phase
interpolation (model.rs:180-190) reproduce a pure delay; linear complex interpolation would lose
1 - cos(pi df tau) at the midpoint.
"""
import math

import numpy as np

from derive_common import check, crandn, done, inverse_of

rng = np.random.default_rng(2)
print('the regularized inverse')

n, m = 6, 3
H = crandn(rng, n, m)
w = rng.uniform(0.5, 2.0, n)
sw = np.sqrt(w)
W = np.diag(w)
s_line = np.linalg.svd(sw[:, None] * H, compute_uv=False)
mu = 0.05 * s_line[0]
Z = inverse_of(H, sw, 'tikhonov', mu)
Zc = np.linalg.solve(H.conj().T @ W @ H + mu ** 2 * np.eye(m), H.conj().T @ W)
check('SVD filter form = (H^H W H + mu^2 I)^-1 H^H W', np.linalg.norm(Z - Zc) < 1e-12,
      f'{np.linalg.norm(Z - Zc):.1e}')
Z1 = inverse_of(H, np.ones(n), 'tikhonov', mu)
Zs = np.linalg.solve(H.conj().T @ H + mu ** 2 * np.eye(m), H.conj().T)
check('unit weights: = Schultz 2019 Eq. 13 with lambda = mu', np.linalg.norm(Z1 - Zs) < 1e-12)

# weight zero: that control's column of Z is zero, and it takes no part in the others
sw0 = sw.copy()
sw0[2] = 0.0
Z0 = inverse_of(H, sw0, 'tikhonov', mu)
keep = [i for i in range(n) if i != 2]
Zk = inverse_of(H[keep], sw[keep], 'tikhonov', mu)
check('untrusted control: its column of Z is zero', np.linalg.norm(Z0[:, 2]) == 0.0)
check('untrusted control: Z equals the inverse without that row', np.linalg.norm(Z0[:, keep] - Zk) < 1e-12)

# largest gain of the filter s/(s^2 + mu^2) over s > 0 is 1/(2 mu), at s = mu
s = np.logspace(-4, 1, 200001)
f = s / (s ** 2 + 1e-4)
check('max of s/(s^2 + mu^2) is 1/(2 mu) at s = mu', abs(f.max() - 1 / (2 * 1e-2)) < 1e-6 and
      abs(s[f.argmax()] - 1e-2) < 1e-4, f'max {f.max():.6f}, at s = {s[f.argmax()]:.5f}')
for floor in (0.05, 0.01):
    print(f'      floor {floor}: largest inverse gain = {1 / (2 * floor):.0f} / s_max')
# the weighted inverse's norm never exceeds 1/(2 mu) (on the weighted response)
A = sw[:, None] * H
check('|V diag(f) U^H| <= 1/(2 mu)', np.linalg.norm(Z / sw[None, :], 2) <= 1 / (2 * mu) + 1e-12,
      f'{np.linalg.norm(Z / sw[None, :], 2):.4f} against {1 / (2 * mu):.4f}')

# truncation at an infinite condition limit is the weighted pseudo-inverse (predict.rs:110-112)
Zt = inverse_of(H, sw, 'truncate', condition_limit=math.inf)
Zp = np.linalg.pinv(sw[:, None] * H) * sw[None, :]
check('truncate, infinite limit = weighted pseudo-inverse', np.linalg.norm(Zt - Zp) < 1e-12)
# truncation at 1000 drops the directions under s_max / 1000 (Schultz 2019 Eq. 10)
U, sv, Vh = np.linalg.svd(crandn(rng, 4, 4))
sv = np.array([1.0, 0.1, 2e-3, 5e-4])
Hb = U @ np.diag(sv) @ Vh
Zt = inverse_of(Hb, np.ones(4), 'truncate', condition_limit=1000.0)
kept = np.linalg.svd(Zt, compute_uv=False)
check('truncate at 1000 keeps 3 of 4 directions here', np.sum(kept > 1e-9) == 3,
      f'inverse singular values {np.round(kept, 3)}')

# A pure delay, sampled on a 1 Hz grid and read at a record line between two grid lines
tau = 0.0123          # s, so the phase step between grid lines is 2 pi * 1 * tau = 4.4 degrees
df = 1.0
fg = np.arange(0, 50.0 + df, df)
hg = np.exp(-2j * np.pi * fg * tau)
mag, ph = np.abs(hg), np.unwrap(np.angle(hg))
fr = 10.5
k = int(fr // df)
t = (fr - fg[k]) / df
h_mp = ((1 - t) * mag[k] + t * mag[k + 1]) * np.exp(1j * ((1 - t) * ph[k] + t * ph[k + 1]))
h_true = np.exp(-2j * np.pi * fr * tau)
check('magnitude and unwrapped phase: delay reproduced', abs(h_mp - h_true) < 1e-12,
      f'{abs(h_mp - h_true):.1e}')
h_lin = (1 - t) * hg[k] + t * hg[k + 1]
loss = 1 - abs(h_lin)
check('linear complex: loss at the midpoint = 1 - cos(pi df tau)', abs(loss - (1 - math.cos(math.pi * df * tau))) < 1e-12,
      f'loss {loss:.3e}')
for tau_ in (0.01, 0.05, 0.1, 0.25):
    print(f'      delay {tau_ * 1000:.0f} ms on a 1 Hz grid: linear complex midpoint loss '
          f'{100 * (1 - math.cos(math.pi * tau_)):.2f} %')
done()
