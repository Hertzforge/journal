"""how well each indicator predicts the true error, and what thresholds do. After `run.py`. SIMULATED.

Pool: triaxial layouts by effective independence, stress-aware and random; 3 to 30 points; narrow and octave bands. A
threshold is the largest at which at most 5 percent of the passes are truly over 3 dB, on the demonstration model at
medium model error, flights 1000 to 1019. It is then frozen. Intervals: 5th to 95th percentile of 400 redraws of
whole flights (bands and layouts of one flight are not independent).
"""
import json

import numpy as np
from scipy.stats import spearmanr

from analyze import LIMIT, OUT, Table, write

BEFORE = ('modes_over_channels', 'inside_over_channels', 'cond', 'virtual_level', 'virtual_stress')
AFTER = ('loo_line', 'loo_line_worst', 'loo_level', 'loo_level_worst', 'loo_level_loud', 'loo_misfit')
FRAMES = ('frame0', 'frame1', 'frame2')
SETS = {  # name: (structures, condition, seeds)
    'set on': ('barc', 'medium', (1000, 1020)), 'demonstration, other flights': ('barc', 'medium', (1020, 1040)),
    'frames': (FRAMES, 'medium', (1000, 1040)), 'demonstration, small model error': ('barc', 'small', (1000, 1040)),
    'demonstration, large model error': ('barc', 'large', (1000, 1040)), 'frames, large model error': (FRAMES, 'large', (1000, 1040)),
    'demonstration, one channel reading half': ('barc', 'half', (1000, 1040)), 'frames, one channel reading half': (FRAMES, 'half', (1000, 1040)),
    'demonstration, plate model': ('barc', 'plate', (1000, 1040))}


def rates(x, e, thr):
    ok, good = x <= thr, e <= LIMIT
    div = lambda a, b: float(a / b) if b else np.nan
    return div(ok.sum(), len(x)), div((ok & ~good).sum(), ok.sum()), div((ok & ~good).sum(), (~good).sum()), div((~ok & good).sum(), good.sum())


def spread(x, e, seed, thr, which, rng):
    u = np.unique(seed)
    n = {s: ((x <= thr) & (seed == s)).sum() for s in u}
    if which == 'pass':
        a = np.array([((x <= thr) & (e > LIMIT) & (seed == s)).sum() for s in u])
        b = np.array([n[s] for s in u])
    pick = rng.integers(len(u), size=(400, len(u)))
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.nanpercentile(a[pick].sum(1) / b[pick].sum(1), [5, 95])


def threshold(x, e, share=0.05, least=20):
    """the largest value of x with at most `share` of the passes bad (at least `least` passes), or nan"""
    order = np.argsort(x, kind='stable')
    bad = np.cumsum(e[order] > LIMIT) / np.arange(1, len(x) + 1)
    last = np.r_[x[order][1:] != x[order][:-1], True]
    ok = np.flatnonzero((bad <= share) & last & (np.arange(1, len(x) + 1) >= least))
    return float(x[order][ok[-1]]) if len(ok) else np.nan


def main():
    t = Table()
    t.c['modes_over_channels'] = t.c['fit1.5'] / t.c['channels']
    t.c['inside_over_channels'] = t.c['inside'] / t.c['channels']
    rng = np.random.default_rng(7)
    pool = t.where(layout=('ei', 'stress', 'random'), partition=('narrow', 'octave')) & (t.k[:, 3] >= 3)
    rank, rows, fixed, S = [], [], [], {}
    for fit in ('f1.5', 'prior'):
        sets = {k: np.flatnonzero(pool & t.where(s, c, fit=fit, seeds=sd)) for k, (s, c, sd) in SETS.items()}
        for truth in ('level', 'line', 'stress'):
            for x in (*BEFORE, *AFTER):
                v = {}
                for k, at in sets.items():
                    a, e = t.c[x][at].astype(float), t.c[truth][at].astype(float)
                    keep = ~np.isnan(a) & ~np.isnan(e)
                    v[k] = (a[keep], e[keep], t.k[at, 1][keep] + 10000 * t.s[at][keep])
                for k, (a, e, _s) in v.items():
                    if len(a) > 50 and np.ptp(np.where(np.isfinite(a), a, 1e9)):
                        rank.append([fit, truth, x, k, len(a), float((e <= LIMIT).mean()), float(spearmanr(a, e)[0])])
                if x.startswith(('loo_l', 'virtual')):
                    for k, (a, e, sd) in v.items():
                        if len(a):
                            fixed.append([fit, truth, x, 3.0, k, len(a), *rates(a, e, 3.0), *spread(a, e, sd, 3.0, 'pass', rng)])
                a, e, _ = v['set on']
                if not len(a):
                    continue
                thr = threshold(a, e)
                S[f'{fit}/{truth}/{x}'] = thr
                if np.isnan(thr):
                    rows.append([fit, truth, x, thr, 'set on', len(a)] + [np.nan] * 6)
                    continue
                for k, (a, e, sd) in v.items():
                    if len(a):
                        rows.append([fit, truth, x, thr, k, len(a), *rates(a, e, thr), *spread(a, e, sd, thr, 'pass', rng)])
            # the two together: predicted within 3 dB before the flight, and a check after it
            pre = 'virtual_stress' if truth == 'stress' else 'virtual_level'
            for x in AFTER:
                v = {}
                for k, at in sets.items():
                    a = np.where(t.c[pre][at] <= LIMIT, t.c[x][at], np.inf).astype(float)
                    e = t.c[truth][at].astype(float)
                    keep = ~np.isnan(t.c[x][at]) & ~np.isnan(t.c[pre][at]) & ~np.isnan(e)
                    v[k] = (a[keep], e[keep], t.k[at, 1][keep] + 10000 * t.s[at][keep])
                a, e, _ = v['set on']
                thr = threshold(a, e)
                if np.isinf(thr):
                    thr = float(a[np.isfinite(a)].max())
                for k, (a, e, sd) in v.items():
                    if len(a) and not np.isnan(thr):
                        rows.append([fit, truth, f'{pre} <= 3 and {x}', thr, k, len(a), *rates(a, e, thr), *spread(a, e, sd, thr, 'pass', rng)])
    head = ['passes_share', 'false_pass_of_passes', 'false_pass_of_bad', 'false_fail_of_good', 'false_pass_p5', 'false_pass_p95']
    write('indicator_rank.csv', ['fit', 'truth', 'indicator', 'set', 'flight_layout_bands', 'share_good', 'rank_correlation'], rank)
    write('threshold_3db.csv', ['fit', 'truth', 'indicator', 'threshold', 'set', 'flight_layout_bands', *head], fixed)
    write('threshold_set.csv', ['fit', 'truth', 'indicator', 'threshold', 'set', 'flight_layout_bands', *head], rows)
    json.dump(S, open(OUT / 'thresholds.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
