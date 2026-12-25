"""Added after the main scores were read. SIMULATED. `extra.py errors | predictors | prior | rule`

errors: how far the units are from their models (frequency, MAC). predictors: how tightly each count of modes gives the
channels needed. prior: the prior-weighted fit when its prior is built from forces in the wrong place (the candidate
points, all over the article, where the loads act only on the box or on the host), and from no load at all (equal, independent
modal forces); medium model error, effective independence, the same flights as the main run. rule: a counting rule
(planned channels at least so many times the fitted modes) as a pass or fail, designed and random layouts apart.
"""
import copy
import csv
import sys

import numpy as np
from scipy.stats import rankdata

import core
import models
from analyze import NAMES, OUT, Table, write
from indicators import FRAMES, rates, spread


def errors():
    rows = []
    for name in NAMES:
        st = models.structure(name)
        cases = [(lv, [st.unit(lv, s) for s in range(1000, 1040)]) for lv in ('small', 'medium', 'large')]
        if name == 'barc':
            cases.append(('plate', [st.plate()]))
        for lv, units in cases:
            df, mac = [], []
            m = st.model
            at = np.flatnonzero((m.f >= st.span[0]) & (m.f < st.span[1]))
            for u in units:
                a = models.compare(m, u)[at]
                best = a.argmax(1)
                mac.append(a.max(1))
                df.append(100 * (u.f[best] / m.f[at] - 1))
            df, mac = np.array(df), np.array(mac)
            rows.append([name, lv, len(units), len(at), np.median(np.abs(df)), np.percentile(np.abs(df), 90), np.median(mac),
                         np.percentile(mac, 10), float((mac < 0.9).mean())])
    write('model_error.csv', ['structure', 'model_error', 'units', 'modes', 'frequency_error_p50_percent', 'frequency_error_p90_percent',
                              'best_mac_p50', 'best_mac_p10', 'share_mac_under_0.9'], rows)


def predictors():
    data = list(csv.DictReader(open(OUT / 'channels_needed.csv')))
    preds = ('inside', 'fit1.5', 'rank99', 'cumulative')
    rows = []
    for cond in ('exact', 'medium', 'large'):
        for fit in ('f1.5', 'prior'):
            r = [x for x in data if x['condition'] == cond and x['fit'] == fit and x['layout'] == 'ei' and x['error'] == 'level']
            need = np.array([float(x['channels']) for x in r])
            fin = np.isfinite(need)
            for p in preds:
                x = np.array([float(q[p]) for q in r])
                ratio = need[fin] / np.maximum(x[fin], 1)
                other = 'cumulative' if p != 'cumulative' else 'fit1.5'
                z = np.array([float(q[other]) for q in r])
                y = np.where(fin, need, 1e9)
                rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
                left = [a - np.polyval(np.polyfit(rz, a, 1), rz) for a in (rx, ry)]
                rows.append([cond, fit, p, int(fin.sum()), *np.percentile(ratio, [10, 50, 90, 100]), np.std(np.log2(ratio)), other,
                             np.corrcoef(*left)[0, 1]])
    write('predictors.csv', ['condition', 'fit', 'predictor', 'bands_met', 'channels_over_predictor_p10', 'p50', 'p90', 'max',
                             'scatter_octaves', 'held_constant', 'partial_rank_correlation'], rows)


def prior():
    rows = []
    for name in NAMES:
        st = models.structure(name)
        md = st.model
        wrong, flat = copy.copy(md), copy.copy(md)
        wrong.force = md.c
        m = len(md.f)
        flat.force = np.concatenate([np.sqrt((md.force ** 2).sum((0, 1)).mean()) * np.eye(m), np.zeros(((-m) % 3, m))]).reshape(-1, 3, m)
        priors = {'loads where they act': core.Prior(st, md), 'loads all over the article': core.Prior(st, wrong),
                  'equal independent modal forces': core.Prior(st, flat)}
        lay = {n: core.by_ei(st, md, n) for n in (3, 4, 6, 8, 12, 16, 24)}
        fits = {(k, n): core.Fitted(st, md, p, lay[n], 'prior') for k, p in priors.items() for n in lay}
        got = {k: [] for k in fits}
        for seed in range(1000, 1040):
            u = st.unit('medium', seed)
            fl = core.Flight(st, u, np.random.default_rng([seed, 2]))
            tr = core.Truth(st, fl)
            for (k, n), f in fits.items():
                seen = core.reading(u, lay[n], np.random.default_rng([seed, 3]))
                got[k, n].append(core.score(st, md, fl, tr, f, lay[n], seen, core.FLOOR * fl.mean, by_lines=False)[:, [0, 3]])
        narrow = [i for i, b in enumerate(core.bands_of(st)) if b[0] == 'narrow']
        for (k, n), g in got.items():
            g = np.array(g)[:, narrow]
            rows.append([name, k, n, g[..., 0].size, *np.percentile(g[..., 0], [50, 90]), float((g[..., 0] <= 3).mean()),
                         *np.percentile(g[..., 1], [50, 90]), float((g[..., 1] <= 3).mean())])
        print(name, flush=True)
    write('prior_check.csv', ['structure', 'prior', 'places', 'flight_bands', 'level_p50', 'level_p90', 'share_level_3db',
                              'stress_p50', 'stress_p90', 'share_stress_3db'], rows)


def rule():
    t = Table()
    t.c['over'] = -t.c['channels'] / t.c['fit1.5']
    rng = np.random.default_rng(7)
    rows = []
    for fit in ('f1.5', 'prior'):
        for group, lays in (('designed', ('ei', 'stress')), ('random', 'random')):
            for sname, who in (('demonstration', 'barc'), ('frames', FRAMES)):
                for cond in ('exact', 'noise', 'medium', 'large', 'lost', 'half'):
                    at = np.flatnonzero(t.where(who, cond, lays, fit=fit, partition=('narrow', 'octave')) & (t.k[:, 3] >= 3))
                    for truth in ('level', 'stress'):
                        e = t.c[truth][at]
                        if not len(at):
                            continue
                        seed = t.k[at, 1] + 10000 * t.s[at]
                        for k, x in [(k, t.c['over'][at] + k) for k in (0.5, 1.0, 1.5, 2.0, 3.0)] + [('virtual flights', t.c[f'virtual_{truth}'][at] - 3)]:
                            if np.isnan(x).any():
                                continue
                            ok = x <= 0
                            rows.append([fit, group, sname, cond, truth, k, len(at), *rates(x, e, 0.0), *spread(x, e, seed, 0.0, 'pass', rng),
                                         *(np.percentile(e[ok], [50, 95]) if ok.any() else (np.nan, np.nan))])
    write('count_rule.csv', ['fit', 'layouts', 'structures', 'condition', 'truth', 'channels_over_fitted_at_least', 'flight_layout_bands',
                             'passes_share', 'false_pass_of_passes', 'false_pass_of_bad', 'false_fail_of_good', 'false_pass_p5', 'false_pass_p95',
                             'passed_error_p50_db', 'passed_error_p95_db'], rows)


if __name__ == '__main__':
    {'errors': errors, 'predictors': predictors, 'prior': prior, 'rule': rule}[sys.argv[1]]()
