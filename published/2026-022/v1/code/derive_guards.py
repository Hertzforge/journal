"""The guards' rules: the growth caps, the reach split and the rung rule.

Checks: the line clamp (clamp.rs:62-74) keeps the line's direction and allows a quiet line only
base x 10^(max/20); the peak clamp (clamp.rs:81-108): the peak of old + s (new - old) is convex in
s, so the feasible s form an interval from 0 and bisection finds its end; the core and law bases
differ when the largest line is outside the band; the reach split (predict.rs) by Parseval, so
hypot(unreachable, not judged) is the share of the union, and the untrusted part is at most twice
the not-judged share; rung_step (run.rs:3035-3081) re-implemented: trip counts for geometric
growth and the two-sided plateau.
"""
import math

import numpy as np

from derive_common import check, clamp_line, clamp_peak, crandn, done

rng = np.random.default_rng(10)
print('guards')

# line clamp
old = crandn(rng, 3)
new = 5 * crandn(rng, 3)
out, c = clamp_line(old, new, 6.0, 0.0)
check('line clamp: norm capped at |old| x 10^(6/20)', c and abs(np.linalg.norm(out) - np.linalg.norm(old) * 10 ** 0.3) < 1e-12)
check('line clamp: direction kept (a positive multiple of the new line)', abs(np.vdot(out, new) / (np.linalg.norm(out) * np.linalg.norm(new)) - 1) < 1e-12)
out, c = clamp_line(np.zeros(3), new, 6.0, 0.01)
check('quiet line: may grow to base x 10^(6/20) = 0.02 of the largest line at floor 40 dB',
      abs(np.linalg.norm(out) - 0.01 * 10 ** 0.3) < 1e-12, f'{np.linalg.norm(out):.5f}')
out, c = clamp_line(old, 0.1 * old, 6.0, 0.0)
check('line clamp: a line may always shrink', not c)
print(f'      factor a play: 6 dB = x{10 ** (6 / 20):.4f}; 120 dB = x{10 ** 6:.0e}')

# peak clamp: convexity, interval, bisection
bad = 0
for _ in range(300):
    o = rng.standard_normal(64)
    nw = o + 3 * rng.standard_normal(64)
    ss = np.linspace(0, 1, 401)
    pk = np.array([np.max(np.abs(o + s * (nw - o))) for s in ss])
    second = pk[:-2] - 2 * pk[1:-1] + pk[2:]
    bad += np.any(second < -1e-9)
check('peak of old + s (new - old) is convex in s (300 draws, second differences >= 0)', bad == 0)
o = rng.standard_normal(256)
nw = o + 4 * rng.standard_normal(256)
res, s = clamp_peak(o, nw, 6.0)
cap = np.max(np.abs(o)) * 10 ** 0.3
ss = np.linspace(0, 1, 100001)
feas = np.array([np.max(np.abs(o + x * (nw - o))) <= cap for x in ss])
first_bad = ss[np.argmin(feas)] if not feas.all() else 1.0
check('peak clamp: feasible s an interval [0, s*]; bisection finds s*', np.all(feas[ss < first_bad]) and abs(s - first_bad) < 2e-5,
      f's = {s:.5f}, grid {first_bad:.5f}; peak after {np.max(np.abs(res)):.5f} against cap {cap:.5f}')

# core against law base: the core's base is over every line, the law's over the band's lines
lines = np.zeros(100)
lines[5] = 1.0            # a large line outside the band (say below it)
lines[40:60] = 0.02       # the band's lines
band = slice(40, 60)
core_base = lines.max() * 10 ** (-40 / 20)
law_base = lines[band].max() * 10 ** (-40 / 20)
print(f'      largest line outside the band 1.0, in band 0.02: core base {core_base:.4g}, law base {law_base:.4g}')
check('the two bases differ by the ratio of the largest line to the largest in-band line', abs(core_base / law_base - 50) < 1e-9)

# reach split: by Parseval the rms shares on disjoint line sets add in square
N = 512
r = rng.standard_normal(N)
rf = np.fft.rfft(r)
k = np.arange(rf.size)
untrusted = (k > 30) & (k < 60)
trusted = (k >= 60) & (k < 200)
y = np.zeros_like(rf)
y[trusted] = rf[trusted] * (0.9 + 0.1 * crandn(rng, trusted.sum()))       # reach on trusted lines
y_u = rf[untrusted] * 1.7 * np.exp(1j * rng.uniform(0, 2 * np.pi, untrusted.sum()))
y_u = np.where(np.abs(y_u) > np.abs(rf[untrusted]), y_u * np.abs(rf[untrusted]) / np.abs(y_u), y_u)   # cap |y| <= |r|
y[untrusted] = y_u
unj = np.zeros_like(rf)
unj[untrusted] = rf[untrusted] - y[untrusted]


def rms_about_mean(x):
    return np.sqrt(np.mean((x - x.mean()) ** 2))


reach = np.fft.irfft(y, N)
base = rms_about_mean(r)
u = 100 * rms_about_mean(r - reach - np.fft.irfft(unj, N)) / base
tot = 100 * rms_about_mean(r - reach) / base
share = np.zeros_like(rf)
share[untrusted] = rf[untrusted]
nj = 100 * rms_about_mean(np.fft.irfft(share, N)) / base
part_u = 100 * rms_about_mean(np.fft.irfft(unj, N)) / base
check('total^2 = unreachable^2 + (untrusted part)^2 (Parseval, disjoint lines)', abs(tot ** 2 - (u ** 2 + part_u ** 2)) < 1e-9,
      f'total {tot:.3f} %, unreachable {u:.3f} %, untrusted part {part_u:.3f} %')
check('hypot(unreachable, not judged) is the share of the union of the two line sets', abs(math.hypot(u, nj) - 100 * rms_about_mean(np.fft.irfft(np.where(untrusted, rf, rf - y) * (k > 0), N)) / base) < 1e-9,
      f'hypot {math.hypot(u, nj):.3f} %')
check('untrusted part <= 2 x not-judged share (|r - y| <= 2 |r| when |y| <= |r|)', part_u <= 2 * nj + 1e-12,
      f'{part_u:.3f} % against 2 x {nj:.3f} %')


# rung_step, run.rs:3035-3081
F, RISES, FACTOR, MINP = 0.05, 2, 1.5, 2


def rung_step(worst, passed=False, guarded=False, last_allowed=False, when_settled=True):
    e = worst[-1]
    best = min(worst)
    k = len(worst)
    grew = lambda a, b: b > a * (1 + F)
    if k > RISES and all(grew(worst[i], worst[i + 1]) for i in range(k - RISES - 1, k - 1)):
        return 'diverged'
    if e > FACTOR * best:
        return 'diverged'
    if passed:
        return 'leave'
    if when_settled and not guarded:
        prior = min(worst[:-1]) if k > 1 else math.inf
        plateau = k >= MINP and (1 - F) * prior < e <= (1 + F) * prior
        if plateau or (last_allowed and e <= best):
            return 'leave'
    return 'spent' if last_allowed else 'stay'


def trip_play(q, plays=8):
    worst = []
    for p in range(1, plays + 1):
        worst.append(q ** (p - 1))
        st = rung_step(worst, last_allowed=(p == plays))
        if st != 'stay':
            return p, st
    return None, None


print('      error growing by q a play from the rung\'s first play (MAX_PLAYS_PER_RUNG 8):')
for q in (1.02, 1.04, 1.05, 1.06, 1.1, 1.3, 1.6, 2.0):
    p, st = trip_play(q)
    print(f'        q {q}: rung_step answers "{st}" at play {p}')
check('q 1.06: two rises over 5 % in a row: diverged at play 3', trip_play(1.06) == (3, 'diverged'))
check('q 1.6: over 1.5 x the best at play 2: diverged at play 2', trip_play(1.6) == (2, 'diverged'))
check('q 1.04: a rise under 5 % is a plateau: the rung is left at play 2', trip_play(1.04) == (2, 'leave'))
check('q 1.05 exactly: e <= 1.05 prior is a plateau: left at play 2', trip_play(1.05) == (2, 'leave'))
# divergence_plays k of the setup (run.rs:2244-2247): k rises in a row each over 5 %
for kk in (2, 3, 4):
    print(f'      setup divergence_plays {kk}: geometric growth over 5 % trips at play {kk + 1}')
# falling slowly: within 5 % of the prior best counts as settled
check('a fall of 4 % on play 2 is a plateau: left', rung_step([1.0, 0.96]) == 'leave')
check('a fall of 6 % on play 2 is not: stay', rung_step([1.0, 0.94]) == 'stay')
check('first play alone: stay (k >= 2 needed)', rung_step([1.0]) == 'stay')
done()
