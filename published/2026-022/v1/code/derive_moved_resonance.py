"""The phase error a moved resonance makes.

Near resonance h = 1/(1 - r^2 + j r/Q) ~ Q/(x + j), x = 2 Q (1 - r). Moving the resonance by delta
half-power bandwidths shifts x by 2 delta, so the phase of true over model is
arg(x + j) - arg(x + 2 delta + j), largest at x = -delta, where it is 2 arctan(delta). Checks the
near-resonance form against the exact single mode (as in part 2 of code/derivation_checks.py of the
Survey, Hertzforge Journal 2026-020) and re-runs the Survey's numbers.
"""
import math

import numpy as np

from derive_common import check, done

print('moved resonance')


def approx_max(delta):
    x = np.linspace(-20, 20, 400001)
    ph = np.angle((x + 1j) / (x + 2 * delta + 1j))
    i = int(np.argmax(np.abs(ph)))
    return float(np.degrees(abs(ph[i]))), float(x[i])


for delta in (0.25, 0.5, 1.0, 2.0):
    p, x = approx_max(delta)
    check(f'near-resonance form, delta {delta}: max phase = 2 arctan(delta) at x = -delta',
          abs(p - math.degrees(2 * math.atan(delta))) < 1e-4 and abs(x + delta) < 1e-3,
          f'{p:.3f} deg against {math.degrees(2 * math.atan(delta)):.3f}')


def max_phase_error(Q, delta, npts=200001):        # as the Survey's code
    r = np.linspace(0.5, 1.5, npts)
    r1 = 1 + delta / Q
    h0 = 1 / (1 - r ** 2 + 1j * r / Q)
    h1 = 1 / (1 - (r / r1) ** 2 + 1j * (r / r1) / Q)
    ph = np.degrees(np.angle(h1 / h0))
    return float(np.max(np.abs(ph)))


def delta_for(Q, target=90.0):
    lo, hi = 0.5, 2.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if max_phase_error(Q, mid, 40001) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


got = {Q: round(delta_for(Q), 4) for Q in (10, 20, 50)}
print(f'      move for a 90 deg error, bandwidths: {got}')
check('Survey: 1.0512 (Q 10), 1.0253 (Q 20), 1.01 (Q 50)', got == {10: 1.0512, 20: 1.0253, 50: 1.01})
p25, p50 = round(max_phase_error(50, 0.25), 2), round(max_phase_error(50, 0.5), 2)
check('Survey: Q 50 gives 28.01 and 52.9 deg at 0.25 and 0.5 bandwidth', (p25, p50) == (28.01, 52.9),
      f'{p25}, {p50}; 2 arctan gives {math.degrees(2 * math.atan(0.25)):.2f}, {math.degrees(2 * math.atan(0.5)):.2f}')
# the move as a share of the frequency: delta / Q
for Q in (10, 20, 50):
    print(f'      Q {Q}: 90 deg at a move of {100 * got[Q] / Q:.2f} % of the resonance frequency')
done()
