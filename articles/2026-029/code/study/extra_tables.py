"""Three small tables from the saved scores of run.py, added after the study: the channels needed and the least error
reached for the three designed fits, the rates by structure behind the checks, and the counting rule at its smallest
count. SIMULATED; no flight is made here."""
import numpy as np
from scipy.stats import spearmanr

import core
from analyze import NAMES, Table, needed, write

FRAMES = NAMES[1:]


def fits(t):
    rows = []
    for fit in ('f1.0', 'f1.5', 'f2.0'):
        for i, name in enumerate(NAMES):
            need = needed(t, name, 'medium', 'ei', fit)
            base = t.where(name, 'medium', 'ei', fit=fit)
            for b, m in enumerate(t.meta[i]):
                at = base & (t.k[:, 6] == b)
                last = at & (t.k[:, 3] == t.k[at, 3].max())
                rows.append([name, fit, m['partition'], m['low'], m['high'], m['inside'], m['fit1.0'], m['fit1.5'], m['fit2.0'],
                             m['cumulative'], need[b], float(np.median(t.c['level'][last]))])
    write('channels_needed_by_fit.csv', ['structure', 'fit', 'partition', 'low_hz', 'high_hz', 'inside', 'fit1.0', 'fit1.5', 'fit2.0',
                                         'cumulative', 'channels', 'level_p50_at_90_channels'], rows)
    for fit in ('f1.0', 'f1.5', 'f2.0'):
        own = 'f1.0 f1.5 f2.0'.split().index(fit) + 6
        r = [x for x in rows if x[1] == fit]
        for who in (NAMES, ('barc',), FRAMES):
            q = [x for x in r if x[0] in who]
            y = np.array([x[10] for x in q])
            print(fit, who, 'own-mode rank correlation %.3f' % spearmanr([x[own] for x in q], np.where(np.isfinite(y), y, 1e9))[0],
                  'unmet', [(x[own], round(x[11], 2)) for x in q if not np.isfinite(x[10])])


def rates(t):
    rows = []
    c, k = t.c, t.k
    ratio = c['channels'] / c['fit1.5']
    for cond in ('medium', 'large'):
        for who in NAMES:
            at = t.where(who, cond, ('ei', 'stress'), fit='f1.5', partition=('narrow', 'octave')) & (k[:, 3] >= 3)
            for truth in ('level', 'stress'):
                good = c[truth][at] <= 3
                for check, ok in [(f'channels at least {m:g} times the fitted modes', ratio[at] >= m) for m in (1.0, 1.25, 1.5, 2.0)] + [
                        ('rehearsal', c[f'virtual_{truth}'][at] <= 3)]:
                    rows.append([who, cond, 'designed', truth, check, len(ok), int(ok.sum()), int((ok & ~good).sum()),
                                 100 * float((ok & ~good).sum() / ok.sum()), 100 * float((~ok & good).sum() / good.sum())])
    for cond in ('exact', 'medium'):
        for lays, word in ((('ei', 'stress', 'random'), 'designed and random'), (('ei', 'stress'), 'designed, 1.5 or more')):
            for who in NAMES:
                at = t.where(who, cond, lays, fit='f1.5', partition='narrow' ) & (k[:, 3] >= 3) & ~np.isnan(c['loo_line_worst'])
                if '1.5' in word:
                    at &= ratio >= 1.5
                good, ok = c['level'][at] <= 3, c['loo_line_worst'][at] <= 3
                rows.append([who, cond, word, 'level', 'leave-one-out, every gauge', len(ok), int(ok.sum()), int((ok & ~good).sum()),
                             100 * float((ok & ~good).sum() / max(ok.sum(), 1)), 100 * float((~ok & good).sum() / good.sum())])
    # the smallest count that meets 1.5 times the fitted modes, band by band
    for who in NAMES:
        base = t.where(who, 'medium', ('ei', 'stress'), fit='f1.5', partition=('narrow', 'octave')) & (k[:, 3] >= 3) & (ratio >= 1.5)
        pick = np.zeros(len(ratio), bool)
        for b in np.unique(k[base, 6]):
            a = base & (k[:, 6] == b)
            pick |= a & (k[:, 3] == k[a, 3].min())
        bad = c['level'][pick] > 3
        rows.append([who, 'medium', 'designed', 'level', 'only the smallest count at or over 1.5 times', len(bad), len(bad), int(bad.sum()),
                     100 * float(bad.mean()), float('nan')])
    write('rates_by_structure.csv', ['structure', 'condition', 'layouts', 'truth', 'check', 'cases', 'passes', 'false_passes',
                                     'false_pass_percent', 'false_fail_percent'], rows)
    for r in rows:
        print(*r)


if __name__ == '__main__':
    t = Table()
    fits(t)
    rates(t)
