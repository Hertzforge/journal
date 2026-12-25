"""the summary tables, from the saved scores to small CSV files. SIMULATED."""
import csv
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import core
import models

OUT = Path(os.environ.get('GAUGE_OUT', 'results'))
NAMES = ('barc', 'frame0', 'frame1', 'frame2')
LAYOUTS = ('ei', 'stress', 'random', 'ei_band')
LIMIT = 3.0


def write(name, head, rows):
    with open(OUT / name, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([[f'{x:.4g}' if isinstance(x, (float, np.floating)) else x for x in r] for r in rows])


class Table:
    def __init__(self, names=NAMES):
        k, r, s, meta = [], [], [], {}
        for i, n in enumerate(names):
            z = np.load(models.WORK / f'run_{n}.npz')
            self.conditions = [str(c) for c in z['conditions']]
            k.append(z['keys'])
            r.append(z['rows'])
            s.append(np.full(len(z['keys']), i))
            st = models.structure(n)
            meta[i] = core.counts(st, st.model, core.Prior(st, st.model))
        self.names, self.meta = names, meta
        self.k, self.r, self.s = np.concatenate(k), np.concatenate(r), np.concatenate(s)
        cols = (*core.COLUMNS, 'virtual_level', 'virtual_stress')
        self.c = {n: self.r[:, i] for i, n in enumerate(cols)}
        b = self.k[:, 6]
        for q in ('inside', 'fit1.0', 'fit1.5', 'fit2.0', 'rank99', 'cumulative', 'partition', 'low', 'high'):
            per = [[m[q] for m in meta[i]] for i in range(len(names))]
            self.c[q] = np.array(per)[self.s, b]
        self.c['channels'] = self.k[:, 4].astype(float)
        # 'half' flies the layouts of 'medium' (same seeds): what was predicted before the flight is the same
        code = self.s.astype(np.int64)
        for col, size in ((1, 10000), (2, 10), (3, 100), (5, 10), (6, 100)):
            code = code * size + self.k[:, col]
        a, h = (np.flatnonzero(self.k[:, 0] == self.conditions.index(x)) for x in ('medium', 'half'))
        a = a[np.argsort(code[a])]
        at = a[np.searchsorted(code[a], code[h])]
        assert (code[at] == code[h]).all()
        for v in ('virtual_level', 'virtual_stress'):
            self.c[v] = self.c[v].copy()
            self.c[v][h] = self.c[v][at]

    def where(self, structure=None, condition=None, layout=None, count=None, fit=None, partition=None, seeds=None):
        ok = np.ones(len(self.s), bool)
        if structure is not None:
            ok &= np.isin(self.s, [self.names.index(x) for x in np.atleast_1d(structure)])
        if condition is not None:
            ok &= np.isin(self.k[:, 0], [self.conditions.index(x) for x in np.atleast_1d(condition)])
        if layout is not None:
            ok &= np.isin(self.k[:, 2], [LAYOUTS.index(x) for x in np.atleast_1d(layout)])
        if count is not None:
            ok &= np.isin(self.k[:, 3], count)
        if fit is not None:
            ok &= np.isin(self.k[:, 5], [core.FITS.index(x) for x in np.atleast_1d(fit)])
        if partition is not None:
            ok &= np.isin(self.c['partition'], partition)
        if seeds is not None:
            ok &= (self.k[:, 1] >= seeds[0]) & (self.k[:, 1] < seeds[1])
        return ok


def needed(t, structure, condition, layout, fit, col='level', q=50):
    """by band: the fewest channels from which the q-th percentile of the error stays within 3 dB (inf when none)"""
    out = []
    base = t.where(structure, condition, layout, fit=fit)
    for b in range(len(t.meta[0])):
        at = base & (t.k[:, 6] == b)
        ns = np.unique(t.k[at, 3])
        e = np.array([np.nanpercentile(t.c[col][at & (t.k[:, 3] == n)], q) for n in ns])
        ch = [int(t.k[at & (t.k[:, 3] == n), 4][0]) for n in ns]
        bad = np.flatnonzero(~(e <= LIMIT))
        first = bad[-1] + 1 if len(bad) else 0
        out.append(float(ch[first]) if first < len(ns) else np.inf)
    return np.array(out)


def main():
    t = Table()
    OUT.mkdir(exist_ok=True)
    S = {}
    write('band_modes.csv', ['structure', *t.meta[0][0]], [[t.names[i], *m.values()] for i in t.meta for m in t.meta[i]])
    # 1. error against count
    rows = []
    for name in t.names:
        for ci, cond in enumerate(t.conditions):
            for lay in LAYOUTS:
                for fit in core.FITS:
                    base = t.where(name, cond, lay, fit=fit, partition='narrow')
                    for n in np.unique(t.k[base, 3]):
                        at = base & (t.k[:, 3] == n)
                        q = lambda c, p: np.nanpercentile(t.c[c][at], p) if np.isfinite(t.c[c][at]).any() else np.nan
                        rows.append([name, cond, lay, fit, int(n), int(t.k[at, 4][0]), int(at.sum()),
                                     *(q(c, p) for c in ('level', 'level_loud', 'line', 'stress') for p in (10, 50, 90)),
                                     float((t.c['level'][at] <= 3).mean()), float((t.c['stress'][at] <= 3).mean())])
    write('error_by_count.csv', ['structure', 'condition', 'layout', 'fit', 'places', 'channels', 'flight_bands',
          *(f'{c}_p{p}' for c in ('level', 'level_loud', 'line', 'stress') for p in (10, 50, 90)), 'share_level_3db', 'share_stress_3db'], rows)
    # 2. H1: the count needed against the count of modes
    rows, H1 = [], {}
    preds = ('inside', 'fit1.5', 'rank99', 'cumulative')
    for cond in ('exact', 'noise', 'small', 'medium', 'large'):
        for lay in ('ei', 'stress', 'random'):
            for fit in ('f1.5', 'prior'):
                for col in ('level', 'stress'):
                    need, x = [], {p: [] for p in preds}
                    for i, name in enumerate(t.names):
                        nd = needed(t, name, cond, lay, fit, col)
                        need += list(nd)
                        for p in preds:
                            x[p] += [m[p] for m in t.meta[i]]
                        for m, v in zip(t.meta[i], nd):
                            rows.append([name, cond, lay, fit, col, m['partition'], m['low'], m['high'], *(m[p] for p in preds), v])
                    need = np.array(need)
                    fin = np.isfinite(need)
                    rank = np.where(fin, need, 1e9)
                    H1['/'.join((cond, lay, fit, col))] = dict(
                        bands=len(need), met=int(fin.sum()), **{p: round(float(spearmanr(x[p], rank)[0]), 3) for p in preds},
                        ratio_to_fitted_p50_p90=[round(float(v), 2) for v in np.percentile((need / np.array(x['fit1.5']))[fin], [50, 90])] if fin.any() else None)
    write('channels_needed.csv', ['structure', 'condition', 'layout', 'fit', 'error', 'partition', 'low_hz', 'high_hz', *preds, 'channels'], rows)
    S['H1'] = H1
    # 3. H2: error against channels over fitted modes
    edges = (0, 0.5, 1, 1.5, 2, 3, 4, 6, 10, 100)
    rows = []
    ratio = t.c['channels'] / t.c['fit1.5']
    for name in t.names:
        for cond in ('exact', 'noise', 'small', 'medium', 'large'):
            for lay in ('ei', 'stress', 'random'):
                for fit in ('f1.5', 'prior'):
                    base = t.where(name, cond, lay, fit=fit)
                    for lo, hi in zip(edges[:-1], edges[1:]):
                        at = base & (ratio >= lo) & (ratio < hi)
                        if at.sum() >= 40:
                            rows.append([name, cond, lay, fit, lo, hi, int(at.sum()), *np.nanpercentile(t.c['level'][at], [10, 50, 90]),
                                         *np.nanpercentile(t.c['stress'][at], [10, 50, 90])])
    write('error_by_ratio.csv', ['structure', 'condition', 'layout', 'fit', 'ratio_from', 'ratio_to', 'flight_bands',
          'level_p10', 'level_p50', 'level_p90', 'stress_p10', 'stress_p50', 'stress_p90'], rows)
    # paired: the same flight and band at the first count at or past 2 x and 4 x the fitted modes
    H2 = {}
    for cond in ('exact', 'noise', 'small', 'medium', 'large'):
        for fit in ('f1.5', 'prior'):
            for name in t.names:
                a, d = [], []
                base = t.where(name, cond, ('ei', 'stress'), fit=fit)
                for b, m in enumerate(t.meta[t.names.index(name)]):
                    at = base & (t.k[:, 6] == b)
                    ns = np.unique(t.k[at, 3])
                    two, four = [n for n in ns if 3 * n >= 2 * m['fit1.5']], [n for n in ns if 3 * n >= 4 * m['fit1.5']]
                    if two and four and four[0] > two[0]:
                        x, y = t.c['level'][at & (t.k[:, 3] == two[0])], t.c['level'][at & (t.k[:, 3] == four[0])]
                        a.append(y), d.append(x - y)
                if a:
                    H2[f'{name}/{cond}/{fit}'] = dict(bands=len(a), pairs=int(sum(map(len, a))), error_at_4x_p50=round(float(np.median(np.concatenate(a))), 2),
                                                      drop_2x_to_4x_p50=round(float(np.median(np.concatenate(d))), 2),
                                                      drop_p10_p90=[round(float(v), 2) for v in np.percentile(np.concatenate(d), [10, 90])])
    S['H2'] = H2
    # 4. H3: acceleration good, stress bad; the stress-aware layout against effective independence, paired
    H3 = {}
    for name in t.names:
        for cond in ('exact', 'medium', 'large'):
            for fit in ('f1.5', 'prior'):
                at = t.where(name, cond, ('ei', 'stress', 'random'), fit=fit)
                good = at & (t.c['level'] <= 3)
                d = {}
                for c in ('level', 'stress'):
                    x, y = t.where(name, cond, 'ei', fit=fit), t.where(name, cond, 'stress', fit=fit)
                    d[c] = t.c[c][x] - t.c[c][y]
                near = lambda z: ratio[t.where(name, cond, 'ei', fit=fit)] >= z
                H3[f'{name}/{cond}/{fit}'] = dict(level_good=int(good.sum()), stress_bad_share=round(float((t.c['stress'][good] > 3).mean()), 3),
                    level_bad_stress_good=round(float((t.c['stress'][at & (t.c['level'] > 3)] <= 3).mean()), 3),
                    ei_minus_stress_layout_stress_db_p50=round(float(np.nanmedian(d['stress'])), 2),
                    same_level_db_p50=round(float(np.nanmedian(d['level'])), 2),
                    same_stress_db_p50_channels_under_fitted=round(float(np.nanmedian(d['stress'][~near(1)])), 2),
                    same_stress_db_p50_channels_over_2x=round(float(np.nanmedian(d['stress'][near(2)])), 2) if near(2).any() else None)
    S['H3'] = H3
    json.dump(S, open(OUT / 'summary_h1_h2_h3.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
