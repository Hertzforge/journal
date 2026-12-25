"""Draws the nine figures of the article from ../data and nothing else, into ../figures. SIMULATED data; no run is made here.

Needs numpy and matplotlib. One thread.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import NullFormatter

HERE = Path(__file__).resolve().parent.parent
FIG, RES = HERE / 'figures', HERE / 'data'
FIG.mkdir(exist_ok=True)
NAMES = ('barc', 'frame0', 'frame1', 'frame2')
TITLE = dict(zip(NAMES, ('Box', 'Frame 0', 'Frame 1', 'Frame 2')))
COL = ('#0072B2', '#D55E00', '#555555', '#CC79A7')
HATCH = ('', '///', '...', 'xx')
plt.rcParams.update({'font.size': 10, 'axes.grid': True, 'grid.alpha': 0.3, 'axes.axisbelow': True, 'savefig.dpi': 160})


def read(path):
    return list(csv.DictReader(open(path)))


def save(fig, name, **more):
    fig.suptitle('SIMULATED', x=0.995, ha='right', fontsize=9, weight='bold')
    fig.savefig(FIG / name, **more)
    plt.close(fig)


def bars(ax, groups, series, labels=True, fmt='{:.0f}'):
    """series: (name, values), told apart by hatch as well as color"""
    w = 0.8 / len(series)
    for i, (name, v) in enumerate(series):
        at = np.arange(len(groups)) + (i - (len(series) - 1) / 2) * w
        ax.bar(at, v, w * 0.94, color=COL[i], alpha=0.75, hatch=HATCH[i], edgecolor='black', lw=0.6, label=name)
        if labels:
            for x, y in zip(at, v):
                ax.annotate(fmt.format(y + 1e-6), (x, y), xytext=(0, 2), textcoords='offset points', ha='center', va='bottom', fontsize=8)
    ax.set_xticks(range(len(groups)), groups)


def points():
    rows = read(RES / 'box_points.csv')
    fig = plt.figure(figsize=(6.4, 5.2), constrained_layout=True)
    ax = fig.add_subplot(projection='3d')
    for role, m, c, face, word in (('candidate', 'o', COL[0], 'none', 'places a gauge may go (120)'),
                                   ('held out', '^', COL[1], COL[1], 'held-out points, never offered (60)')):
        p = np.array([[float(r[k]) for k in ('x_in', 'z_in', 'y_in')] for r in rows if r['role'] == role])
        ax.scatter(*p.T, marker=m, s=26, edgecolors=c, facecolors=face, label=word, depthshade=False)
    ax.set_xlabel('x, in'), ax.set_ylabel('z, in'), ax.set_zlabel('y, in')
    ax.set_box_aspect((6, 3, 8.2))
    ax.set_yticks([0, 1, 2, 3])
    ax.view_init(18, -62)
    ax.legend(loc='upper left', fontsize=8)
    save(fig, 'fig1_box_points.png', bbox_inches='tight', pad_inches=0.15)    # a 3-D axis label falls outside the plain canvas


def needed():
    rows = [r for r in read(RES / 'channels_needed.csv') if r['layout'] == 'ei' and r['fit'] == 'f1.5'
            and r['error'] == 'level' and r['condition'] == 'medium']
    rho = next(r for r in read(RES / 'h1_rank_correlations.csv') if (r['condition'], r['layout'], r['fit'], r['error']) == ('medium', 'ei', 'f1.5', 'level'))
    fig, ax = plt.subplots(1, 3, figsize=(12, 4.3), sharey=True, constrained_layout=True)
    for a, k, word in zip(ax, ('inside', 'fit1.5', 'cumulative'), ('modes inside the band', 'modes the fit uses',
                                                                     'all modes up to the band\'s top')):
        for name, m, c in zip(NAMES, 'os^D', COL):
            r = [x for x in rows if x['structure'] == name]
            x, y = np.array([float(q[k]) for q in r]), np.array([float(q['channels']) for q in r])
            ok = np.isfinite(y)
            a.scatter(x[ok], y[ok], marker=m, color=c, s=34, label=TITLE[name])
            a.scatter(x[~ok], np.full((~ok).sum(), 100), marker=m, facecolors='none', edgecolors=c, s=34)
        top = a.get_xlim()[1]
        t = np.array([0, top])
        a.plot(t, t, 'k-', lw=0.9)
        a.plot(t, 1.5 * t, 'k--', lw=0.9)
        a.set_xlim(0, top), a.set_ylim(0, 106)
        a.set_xlabel(word)
        a.set_title(f'rank correlation {float(rho[k]) + 1e-6:.2f}')
    ax[0].set_ylabel('channels for a median error of 3 dB\n(open marks: not reached within 90)')
    ax[0].legend(loc='lower right', fontsize=8)
    save(fig, 'fig3_channels_needed.png')


def by_count():
    rows = [r for r in read(RES / 'error_by_count.csv') if r['condition'] == 'medium' and r['fit'] == 'f1.5']
    style = {'ei': ('-', 'o', '#0072B2', 'Effective Independence'), 'stress': ('--', 's', '#D55E00', 'stress-aware'), 'random': (':', '^', '#555555', 'random')}
    fig, ax = plt.subplots(2, 4, figsize=(12, 6), sharex=True, sharey=True, constrained_layout=True)
    for j, name in enumerate(NAMES):
        for i, e in enumerate(('level', 'stress')):
            for lay, (d, m, c, word) in style.items():
                r = [x for x in rows if x['structure'] == name and x['layout'] == lay]
                n = [int(x['places']) for x in r]
                ax[i, j].plot(n, [float(x[f'{e}_p50']) for x in r], d, marker=m, color=c, ms=4, label=word)
                if lay == 'ei':
                    ax[i, j].fill_between(n, [float(x[f'{e}_p10']) for x in r], [float(x[f'{e}_p90']) for x in r], color=c, alpha=0.12)
            ax[i, j].axhline(3, color='k', lw=0.8)
            ax[i, j].set_yscale('log')
            ax[i, j].set_title(f"{TITLE[name]}: {'acceleration' if e == 'level' else 'stress'}")
        ax[1, j].set_xlabel('triaxial points')
        ax[0, j].set_xscale('log', base=2)
        ax[0, j].set_xticks([2, 4, 8, 16, 30], [2, 4, 8, 16, 30])
    for a in ax[:, 0]:
        a.set_ylabel('error, band rms level, dB')
    ax[0, 0].legend(fontsize=8)
    save(fig, 'fig2_error_by_count.png')


def by_ratio():
    rows = [r for r in read(RES / 'error_by_ratio.csv') if r['layout'] == 'ei' and r['fit'] == 'f1.5']
    style = {'exact': ('-', 'o', '#555555'), 'small': ('--', 's', '#009E73'), 'medium': ('-.', '^', '#0072B2'), 'large': (':', 'D', '#D55E00')}
    fig, ax = plt.subplots(1, 4, figsize=(12, 3.8), sharey=True, constrained_layout=True)
    for a, name in zip(ax, NAMES):
        for cond, (d, m, c) in style.items():
            r = [x for x in rows if x['structure'] == name and x['condition'] == cond]
            a.plot([np.sqrt(max(float(x['ratio_from']), 0.3) * min(float(x['ratio_to']), 16)) for x in r], [float(x['level_p50']) for x in r],
                   d, marker=m, color=c, ms=4, label='exact model' if cond == 'exact' else f'{cond} model error')
        a.axhline(3, color='k', lw=0.8)
        a.axvline(1, color='k', lw=0.8, ls=':')
        a.set(xscale='log', yscale='log', title=TITLE[name], xlabel='channels over fitted modes')
        a.set_xticks([0.5, 1, 2, 4, 8], [0.5, 1, 2, 4, 8])
        a.xaxis.set_minor_formatter(NullFormatter())
    ax[0].set_ylabel('median acceleration level error, dB')
    ax[0].legend(fontsize=8, loc='lower left')
    save(fig, 'fig4_error_by_channel_ratio.png')


def rule():
    d = read(RES / 'rates_by_structure.csv')
    pool, least = ([float(next(r for r in d if r['structure'] == n and r['condition'] == 'medium' and r['truth'] == 'level' and r['check'] == c)['false_pass_percent'])
                    for n in NAMES] for c in ('channels at least 1.5 times the fitted modes', 'only the smallest count at or over 1.5 times'))
    fig, ax = plt.subplots(figsize=(8, 4.2), constrained_layout=True)
    bars(ax, [TITLE[n] for n in NAMES], [('every count that meets the rule, pooled', pool),
                                         ('only the smallest count that meets it', least)], fmt='{:.1f}')
    ax.set_ylim(0, 22)
    ax.set_ylabel('cases over 3 dB, percent (lower is better)')
    ax.legend(fontsize=9)
    save(fig, 'fig7_count_rule_at_its_limit.png')


def checks():
    rule_ = [r for r in read(RES / 'count_rule.csv') if r['fit'] == 'f1.5' and r['layouts'] == 'designed' and r['condition'] == 'medium' and r['truth'] == 'level']
    loo = [r for r in read(RES / 'threshold_3db.csv') if r['fit'] == 'f1.5' and r['truth'] == 'level']
    out = {}
    for s, other in (('demonstration', 'demonstration, other flights'), ('frames', 'frames')):
        a = next(r for r in rule_ if r['structures'] == s and r['channels_over_fitted_at_least'] == '1.5')
        b = next(r for r in rule_ if r['structures'] == s and r['channels_over_fitted_at_least'] == 'virtual flights')
        c = next(r for r in loo if r['set'] == other and r['indicator'] == 'loo_level')
        e = next(r for r in loo if r['set'] == other and r['indicator'] == 'loo_line_worst')
        out[s] = [a, b, c, e]
    words = ['channels 1.5 times\nthe fitted modes', 'rehearsal on\nperturbed models', 'leave-one-out,\nrms of gauges,\nband level',
             'leave-one-out,\nevery gauge\n(the package)']
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True)
    for a, col, title in zip(ax, ('false_pass_of_passes', 'false_fail_of_good'),
                             ('False passes: share of the passes over 3 dB', 'False fails: share of the good cases rejected')):
        bars(a, words, [(w, [100 * float(r[col]) for r in out[s]]) for s, w in (('demonstration', 'box'), ('frames', 'three frames'))])
        a.set_title(title), a.set_ylabel('percent (lower is better)')
        a.tick_params(axis='x', labelsize=8.5)
    ax[0].axhline(5, color='k', ls='--', lw=1)
    ax[0].set_ylim(0, 24), ax[1].set_ylim(0, 112)
    ax[0].legend(loc='upper left')
    save(fig, 'fig6_checks.png')


def laboratory():
    rows = [r for r in read(RES / 'laboratory_match.csv') if r['layout'] == 'ei']
    fig, ax = plt.subplots(2, 4, figsize=(12, 6), sharex=True, sharey=True, constrained_layout=True)
    for j, name in enumerate(NAMES):
        for i, (k, word) in enumerate((('level_db_p50', 'acceleration'), ('stress_db_p50', 'stress'))):
            for way, d, m, c, lab in (('plain', '-', 'o', COL[1], 'plain inverse'), ('tikhonov', '--', 's', COL[0], 'Tikhonov, weight 0.001')):
                r = [x for x in rows if x['structure'] == name and x['inverse'] == way]
                ax[i, j].plot([3 * int(x['points']) for x in r], [float(x[k]) for x in r], d, marker=m, color=c, ms=5, label=lab)
            ax[i, j].axvline(12, color='k', ls=':', lw=1)
            ax[i, j].set_title(f'{TITLE[name]}: {word}')
        ax[1, j].set_xlabel('control channels (12 shakers)')
        ax[1, j].set_xticks([6, 12, 18, 24, 36, 48])
    for a in ax[:, 0]:
        a.set_ylabel('median error away\nfrom the controls, dB')
    ax[0, 0].legend(fontsize=8)
    save(fig, 'fig9_square_inverse.png')


def fits():
    prior = read(RES / 'prior_check.csv')
    main = [r for r in read(RES / 'error_by_count.csv') if r['condition'] == 'medium' and r['layout'] == 'ei' and r['fit'] == 'f1.5']
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True, constrained_layout=True)
    for a, n in zip(ax, ('6', '12')):
        s = [('package fit', [100 * float(next(r for r in main if r['structure'] == x and r['places'] == n)['share_level_3db']) for x in NAMES])]
        for key, word in (('loads where they act', 'prior-weighted, loads where they act'),
                          ('equal independent modal forces', 'prior-weighted, no load knowledge'),
                          ('loads all over the article', 'prior-weighted, loads in the wrong place')):
            s.append((word, [100 * float(next(r for r in prior if r['structure'] == x and r['places'] == n and r['prior'] == key)['share_level_3db'])
                             for x in NAMES]))
        bars(a, [TITLE[x] for x in NAMES], s)
        a.set_title(f'{n} triaxial points')
    ax[0].set_ylim(0, 128)
    ax[0].set_yticks(range(0, 101, 20))
    ax[0].set_ylabel('cases within 3 dB, percent (higher is better)')
    ax[0].legend(fontsize=8, ncol=2, loc='upper left')
    save(fig, 'fig8_prior_weighted_fit.png')


def uniaxial():
    r = {(x['structure'], x['condition'], x['layout']): 100 * float(x['share_level_3db']) for x in read(RES / 'error_by_count.csv')
         if x['fit'] == 'f1.5' and x['channels'] == '48'}
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2), sharey=True, constrained_layout=True)
    for a, lay, t in zip(ax, ('ei', 'random'), ('Designed layouts', 'Random layouts')):
        bars(a, [TITLE[x] for x in NAMES], [('16 triaxial gauges', [r[x, 'medium', lay] for x in NAMES]),
                                            ('48 uniaxial gauges', [r[x, 'uni_channels', lay] for x in NAMES])])
        a.set_title(t)
    ax[0].set_ylim(0, 112)
    ax[0].set_ylabel('cases within 3 dB, percent\n(higher is better)')
    ax[1].legend()
    save(fig, 'fig5_uniaxial.png')


if __name__ == '__main__':
    points(), by_count(), needed(), by_ratio(), rule(), checks(), laboratory(), uniaxial(), fits()
