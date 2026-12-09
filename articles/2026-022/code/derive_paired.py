"""`paired`: its inverse, its fixed point and coupling.

paired.rs:120-132: D+_j = D_j + g (R_i - Y_i) G_ij, G_ij = conj(H_ij) / (|H_ij|^2 + eps_j),
i = pairing[j]. Checks: G is the one-by-one Tikhonov inverse; the iteration is the general walk
with L = g S^T G (S the pairing selection); at its fixed point the paired controls are exact and
the unpaired ones are left where the drives put them; strong coupling diverges; the shipped
pairing j n / m.
"""
import numpy as np

from derive_common import check, crandn, done

rng = np.random.default_rng(6)
print('paired')

# one-by-one Tikhonov
h = 0.7 * np.exp(0.4j)
eps = (0.05 * 1.3) ** 2
G = np.conj(h) / (abs(h) ** 2 + eps)
check('G_ij = (h^H h + eps)^-1 h^H, the 1 x 1 Tikhonov inverse', abs(G - (np.conj(h) / (np.conj(h) * h + eps))) < 1e-15)
check('eps_j = (floor x in-band max |H_ij|)^2: largest |G| is 1/(2 floor max|H_ij|)',
      abs(max(abs(np.conj(x) / (abs(x) ** 2 + eps)) for x in np.linspace(1e-4, 2, 200001)) - 1 / (2 * 0.05 * 1.3)) < 1e-3)


def paired_L(Hm, pairing, eps_v, g):
    n, m = Hm.shape
    L = np.zeros((m, n), complex)
    for j, i in enumerate(pairing):
        L[j, i] = g * np.conj(Hm[i, j]) / (abs(Hm[i, j]) ** 2 + eps_v[j])
    return L


# tall, 6 controls, 3 drives, shipped pairing j n / m (builtin.rs:551-557)
n, m = 6, 3
pairing = [j * n // m for j in range(m)]
print(f'      shipped pairing for 6 x 3: {pairing}')
check('pairing j n / m pairs drive j with control 2 j here', pairing == [0, 2, 4])
H = crandn(rng, n, m) * 0.15
for j, i in enumerate(pairing):
    H[i, j] = 1.0 + 0.2 * crandn(rng)
eps_v = [(0.05 * abs(H[i, j])) ** 2 for j, i in enumerate(pairing)]
L = paired_L(H, pairing, eps_v, 0.5)
R = crandn(rng, n)
rad = max(abs(np.linalg.eigvals(np.eye(m) - L @ H)))
D = np.zeros(m, complex)
for _ in range(400):
    D = D + L @ (R - H @ D)
E = R - H @ D
check('weak coupling: converges', rad < 1, f'spectral radius {rad:.4f}')
check('fixed point: paired controls exact', np.max(np.abs(E[pairing])) < 1e-10, f'{np.max(np.abs(E[pairing])):.1e}')
unp = [i for i in range(n) if i not in pairing]
els = (np.eye(n) - H @ np.linalg.pinv(H)) @ R
print(f'      unpaired controls: |error| {np.linalg.norm(E[unp]):.4f}; whole error {np.linalg.norm(E):.4f} '
      f'against least squares {np.linalg.norm(els):.4f}')
check('whole error at least the least-squares residual', np.linalg.norm(E) >= np.linalg.norm(els) - 1e-12)

# square 2 x 2, H = [[1, c], [c, 1]]: the paired iteration's eigenvalues are 1 - g (1 +- c) / (1 + eps)
for c in (0.5, 0.9, 1.1, 0.8j, 1.2j):
    H2 = np.array([[1, c], [c, 1]], complex)
    L2 = paired_L(H2, [0, 1], [0.05 ** 2, 0.05 ** 2], 0.5)
    rad = max(abs(np.linalg.eigvals(np.eye(2) - L2 @ H2)))
    pred = max(abs(1 - 0.5 * (1 + s * c) / (1 + 0.05 ** 2)) for s in (1, -1))
    check(f'2 x 2, coupling {c}: radius = max |1 - g (1 +- c)/(1 + eps)|', abs(rad - pred) < 1e-12,
          f'{rad:.4f} ({"converges" if rad < 1 else "diverges"})')
# Any negative real part of 1 - c diverges, at every gain (the gain interval of derive_convergence.py)
worst = np.inf
for re_c in (1.0005, 1.001, 1.01, 1.2):
    for im_c in (0.0, 0.3, 2.0):
        c = re_c + 1j * im_c
        H2 = np.array([[1, c], [c, 1]], complex)
        for g in (0.05, 0.25, 0.5, 1.0):
            L2 = paired_L(H2, [0, 1], [0.05 ** 2, 0.05 ** 2], g)
            worst = min(worst, max(abs(np.linalg.eigvals(np.eye(2) - L2 @ H2))))
check('Re(1 - c) < 0: spectral radius above 1 at every gain tried', worst > 1, f'smallest {worst:.6f}')
done()
