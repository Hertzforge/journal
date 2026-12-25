"""The one-mode-on-a-background derivation, checked by drawing it. Derived here, after the quick
runs contradicted H1. SIMULATED (a formula and its Monte Carlo).

With x the distance from the mode in half-power half-widths, y(x) = C phi / (x - i) + b, for a
background b with no part along phi. With rho = |C| |phi| / |b| the pattern is z = (x - i) / rho in
the plane (phi, b), and the angle it turns through per unit x is
    d(theta)/dx = (1/rho) / (1 + |z|^2) = rho / (rho^2 + 1 + x^2),
largest at the mode, against 1 / (1 + x^2) for the phase to the source. If b has a part along phi,
the largest rate can be off the mode; that case is not drawn here. Dispersion for a frequency
scatter of s half-widths is about (s rho / (rho^2 + 1 + x^2))^2 while that is small."""
import csv, os
import numpy as np
rng = np.random.default_rng(12); rows = []
for rho in (1, 3, 10):
    for s in (0.1, 0.5, 2.0):
        for x in (0, 1, 3, 10):
            u = x + s * rng.standard_normal(20000); y = np.stack([1 / (u - 1j), np.full(u.size, 1 / rho)]); y = y / np.linalg.norm(y, axis=0)
            d = 1 - np.linalg.eigvalsh(y @ y.conj().T / u.size)[-1]
            t = np.degrees(np.sqrt(-2 * np.log(abs(np.exp(1j * np.angle(y[0])).mean()))))
            rows.append([rho, s, x, d, (s * rho / (rho ** 2 + 1 + x ** 2)) ** 2, t])
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/results/single_mode.csv'), 'w', newline='') as h:
    w = csv.writer(h); w.writerow(['mode over background rho', 'scatter s, half-widths', 'distance x, half-widths', 'dispersion drawn', 'dispersion formula', 'mode phase to source sd deg']); w.writerows([[f'{v:.3g}' for v in r] for r in rows])
for r in rows: print(*[f'{v:.3g}' for v in r])
