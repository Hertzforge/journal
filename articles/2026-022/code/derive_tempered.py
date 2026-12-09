"""`tempered`: the margin, the halving rule, the step back and the bands.

tempered.rs:458-619 on one record line that is its own grid line and its own band, restated as a
scalar walk with H = 1, Z = lambda (so Z H = lambda), R = 1. Checks: the gain and margin
arithmetic; matrix's step exactly where the error falls every play; the halving bound on a run of
rises; how many halvings cure a size error; a phase of 90 degrees or more is never cured but the
step back holds the error near its best; the long-run behaviour of the halve-and-recover rule
(a limit cycle, measured, not derived); the third-octave bands.
"""
import math

import numpy as np

from derive_common import check, done

print('tempered')

GAIN, MFULL, TFLOOR, OVER_DB = 0.25, 0.95, 0.8, 1.0


def margin(gamma2):
    return max((gamma2 - TFLOOR) / (MFULL - TFLOOR), 0.0)


for g2, want in ((0.8, 0.0), (0.7, 0.0), (0.9, 2 / 3), (0.95, 1.0), (0.99, 1.0)):
    got = min(1.0, margin(g2))
    check(f'margin at coherence {g2}: min(1, margin) = {want:.4f}', abs(got - want) < 1e-12)
check('step back at 1 dB: power ratio 10^(0.1)', abs(10 ** (OVER_DB / 10) - 1.2589) < 1e-4,
      f'{10 ** (OVER_DB / 10):.4f} in power, {10 ** (OVER_DB / 20):.4f} in amplitude')


def walk(lam, plays, gain=GAIN, step_back=True, adapt=True):
    """Return the error magnitudes and the factors used, play by play."""
    D = 0j
    last = None
    f = 1.0
    best_p, best_d = math.inf, None
    over = 10 ** (OVER_DB / 10)
    errs, facs = [], []
    for _ in range(plays):
        e = 1 - D
        p = abs(e) ** 2
        errs.append(abs(e))
        if adapt and last is not None:
            f = 0.5 * f if p > last else min(1.5 * f, 1.0)
        last = p
        back = keep = False
        if step_back:
            if p > best_p * over:
                back = True
            elif p < best_p:
                best_p, keep = p, True
        facs.append(f)
        dv = D + gain * f * lam * e
        if back:
            dv = best_d
        elif keep:
            best_d = D
        D = dv
    return np.array(errs), np.array(facs)


# where every play's error falls, tempered is matrix at the same gain, exactly
lam = 0.9 * np.exp(1j * math.radians(30))
e_t, f_t = walk(lam, 30)
e_m, _ = walk(lam, 30, adapt=False, step_back=False)
check('error falls every play: same errors as matrix at gain 0.25', np.allclose(e_t, e_m, atol=0) and np.all(f_t == 1.0))

# bound on a run of rises from factor 1: prod (1 + g rho 2^-k) <= exp(2 g rho)
for rho, phi in ((12.0, 0.0), (8.0, 70.0), (20.0, 50.0)):
    lam = rho * np.exp(1j * math.radians(phi))
    e, f = walk(lam, 40, step_back=False)
    grow = 1.0
    k = 0
    while k + 1 < len(e) and e[k + 1] > e[k]:
        grow *= e[k + 1] / e[k]
        k += 1
    bound = np.prod([1 + GAIN * rho * 2.0 ** -i for i in range(60)])
    check(f'rho {rho}, phi {phi}: first run of rises within prod(1 + g rho 2^-k) <= exp(2 g rho)',
          grow <= bound <= math.exp(2 * GAIN * rho) + 1e-9,
          f'grew x{grow:.3g} over {k} plays; product {bound:.3g}; exp {math.exp(2 * GAIN * rho):.3g}')
    x = GAIN * rho / (2 * math.cos(math.radians(phi)))
    need = max(0, math.floor(math.log2(x)) + 1) if x >= 1 else 0
    print(f'      halvings to reach g f rho < 2 cos(phi): {need}')

# phase of 100 degrees: no factor contracts; with the step back the error stays near the best
lam = np.exp(1j * math.radians(100))
e_sb, f_sb = walk(lam, 200)
e_ns, f_ns = walk(lam, 200, step_back=False)
e_fx, _ = walk(lam, 61, adapt=False, step_back=False)
print(f'      100 deg, fixed gain 0.25: error x{e_fx[59]:.3g} after 59 steps, x{e_fx[60]:.3g} after 60')
print(f'      100 deg, tempered without step back: largest x{e_ns.max():.4f}, last x{e_ns[-1]:.4f}, '
      f'factor at the end {f_ns[-1]:.2e}')
print(f'      100 deg, tempered with step back: largest x{e_sb.max():.4f}, last x{e_sb[-1]:.4f}')
check('100 deg: |1 - g f lambda| > 1 for every f > 0', all(abs(1 - GAIN * x * lam) > 1 for x in np.logspace(-12, 0, 1000)))
check('100 deg, tempered: error bounded (largest under exp(2 g rho) = 1.65)', e_ns.max() < math.exp(2 * GAIN) and e_sb.max() < math.exp(2 * GAIN),
      f'{e_ns.max():.4f}, {e_sb.max():.4f}')
check('100 deg, tempered: error never falls below its start', e_sb.min() >= 1 - 1e-12)

# long run on a size error the fixed gain cannot take: measure, do not claim
for rho, phi in ((12.0, 0.0), (8.0, 70.0), (6.0, 60.0)):
    lam = rho * np.exp(1j * math.radians(phi))
    e, f = walk(lam, 120)
    tail = e[20:120]
    rate = (tail[-1] / tail[0]) ** (1 / (len(tail) - 1))
    gmax = 2 * math.cos(math.radians(phi)) / rho
    fixed = abs(1 - GAIN * lam)
    print(f'      rho {rho}, phi {phi}: gain limit {gmax:.4f} (fixed gain 0.25 grows x{fixed:.3f} a play); tempered over '
          f'plays 20-120 falls x{rate:.4f} a play (mean factor {f[20:].mean():.3f}); error at play 120: {e[-1]:.2e}')
    check(f'rho {rho}, phi {phi}: tempered converges in the long run where the fixed gain diverges', fixed > 1 and rate < 1)

# third-octave bands: centres 1000 x 2^((i - 17)/3), edges x 2^(-+1/6), contiguous
c = 1000 * 2.0 ** ((np.arange(21) - 17) / 3)
lo, hi = c * 2 ** (-1 / 6), c * 2 ** (1 / 6)
check('21 bands, centres 19.69 Hz to 2 kHz', len(c) == 21 and abs(c[0] - 19.686) < 1e-3 and abs(c[-1] - 2000) < 1e-9,
      f'{c[0]:.3f} to {c[-1]:.1f} Hz')
check('edges contiguous: upper edge of one = lower edge of the next (to rounding)', np.max(np.abs(hi[:-1] - lo[1:])) < 1e-9,
      f'covered {lo[0]:.2f} to {hi[-1]:.1f} Hz')
# Halvings = least k with g 2^-k rho < 2 cos(phi) = floor(log2 x) + 1 for x >= 1;
# ceil(log2 x) is one short at an exact power of two (rho 16, phi 0: x = 2)
ok = True
for rho in (4.0, 8.0, 12.0, 16.0, 32.0, 20.0):
    x = GAIN * rho / 2
    least = next(k for k in range(60) if GAIN * 2.0 ** -k * rho < 2)
    ok &= least == (math.floor(math.log2(x)) + 1 if x >= 1 else 0)
    if rho == 16.0:
        print(f'      rho 16, phi 0: least k {least}; floor + 1 gives {math.floor(math.log2(x)) + 1}; ceil gives {math.ceil(math.log2(x))}')
check('halvings = floor(log2(g rho / 2 cos phi)) + 1', ok)
done()
