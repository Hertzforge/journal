"""The laws results article's figures, from the tables laws_results.py writes in ../data.

    python figures.py

Every series is told apart by a hatch or a marker as well as by its color. Matplotlib and the
standard library only. Copyright 2026 Kevin Cross. MIT license.
"""
import numpy as np

from style import (BLUE, GREEN, MUTED, ORANGE, PURPLE, RED, TEXT, YELLOW, num, plt, rows, save)

LAWS = ['matrix', 'gradient', 'paired', 'followed', 'tempered']
LAW_STYLE = {'matrix': (BLUE, '', 'o'), 'gradient': (YELLOW, '..', 'v'), 'paired': (RED, 'xx', 'x'),
             'followed': (GREEN, '//', 's'), 'tempered': (PURPLE, '\\\\', '^')}
VERDICT_STYLE = [('holds', 'holds', '#4d6f8f', ''), ('weaker', 'holds weaker', '#c9d7e6', '///'),
                 ('does_not_hold', 'does not hold', '#ffffff', 'xxx')]


def ends():
    """Share of runs ending inside the 10 percent line, by law, tier and reference; study bars, audit markers."""
    tab = rows('ends_by_law.csv')
    get = {(r['phase'], r['law'], r['ref'], r['structure_kind']): num(r['share_10pct']) for r in tab}
    groups = [(t, f) for f in ('own', 'field') for t in ('linear', 'realistic', 'strong')]
    laws = ['matrix', 'followed', 'tempered']
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    w = 0.26
    for i, law in enumerate(laws):
        color, hatch, marker = LAW_STYLE[law]
        x = np.arange(len(groups)) + (i - 1) * w
        ax.bar(x, [get[('study', law, f, t)] for t, f in groups], w, color=color, alpha=0.55, hatch=hatch,
               edgecolor=TEXT, linewidth=0.6, label=f'{law}, study')
        ax.plot(x, [get[('audit', law, f, t)] for t, f in groups], linestyle='none', marker=marker,
                markerfacecolor='white', markeredgecolor=TEXT, markersize=6, label=f'{law}, held back')
    ax.set_xticks(np.arange(len(groups)))
    ax.set_xticklabels([f'{t}\n{"Own" if f == "own" else "Field"}' for t, f in groups])
    ax.set_ylabel('runs ending inside the 10 percent line (%)')
    ax.set_ylim(0, 100)
    ax.text(0.99, 0.97, '`gradient` and `paired`: no run inside, in either set'.replace('`', ''),
            transform=ax.transAxes, ha='right', va='top', color=MUTED, fontsize=8)
    ax.legend(ncol=3, fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.2))
    ax.grid(axis='x', visible=False)
    save(fig, 'fig1_ends')
    plt.close(fig)


def stacked(ax, labels, counts, totals_right=True):
    y = np.arange(len(labels))[::-1]
    left = np.zeros(len(labels))
    for key, label, color, hatch in VERDICT_STYLE:
        v = np.array([c[key] for c in counts], float)
        ax.barh(y, v, left=left, color=color, hatch=hatch, edgecolor=TEXT, linewidth=0.5, label=label)
        left += v
    if totals_right:
        for yy, c, tot in zip(y, counts, left):
            ax.text(tot + left.max() * 0.01, yy, f"{c['holds']} / {c['weaker']} / {c['does_not_hold']}",
                    va='center', fontsize=7, color=TEXT)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.grid(axis='y', visible=False)


def level_claims():
    tab = rows('level_counts.csv')
    lines = [('ends_10pct', 'ends, 10 percent'), ('ends_5pct', 'ends, 5 percent'),
             ('exposure_3db', 'exposure, 3 dB'), ('drive_headroom_6db', 'drive, 6 dB')]
    fig, axes = plt.subplots(1, 5, figsize=(7.6, 3.4), sharey=True)
    for ax, law in zip(axes, LAWS):
        labels, counts = [], []
        for line, name in lines:
            for side in ('inside', 'outside'):
                r = [x for x in tab if x['law'] == law and x['line'] == line and x['side'] == side][0]
                labels.append(f'{name}, {side}')
                counts.append({k: int(r[k]) for k in ('holds', 'weaker', 'does_not_hold')})
        stacked(ax, labels, counts, totals_right=False)
        ax.set_xlim(0, 138)
        ax.set_xticks([0, 50, 100])
        ax.set_title(law, fontsize=9)
        ax.set_xlabel('claims')
    axes[0].legend(ncol=3, fontsize=7.5, loc='upper center', bbox_to_anchor=(2.9, -0.2))
    fig.subplots_adjust(wspace=0.12)
    save(fig, 'fig2_level_claims')
    plt.close(fig)


def pair_claims():
    tab = rows('pair_counts.csv')
    names = {'error_db': 'error', 'exposure_db': 'exposure', 'ends': 'ends', 'plays': 'plays'}
    fig, axes = plt.subplots(1, 3, figsize=(8.2, 3.2), sharey=False)
    for ax, (a, b) in zip(axes, (('matrix', 'followed'), ('matrix', 'tempered'), ('followed', 'tempered'))):
        labels, counts = [], []
        for r in tab:
            if r['law'] == a and r['against'] == b:
                labels.append(f"{names[r['reading']]}, {r['side']}")
                counts.append({k: int(r[k]) for k in ('holds', 'weaker', 'does_not_hold')})
        stacked(ax, labels, counts)
        ax.set_xlim(0, 75)
        ax.set_title(f'{a} against {b}', fontsize=9)
        ax.set_xlabel('claims')
    axes[0].legend(ncol=3, fontsize=7.5, loc='upper center', bbox_to_anchor=(1.8, -0.2))
    fig.subplots_adjust(wspace=0.75)
    save(fig, 'fig3_pair_claims')
    plt.close(fig)


def rungs():
    """The rung each run reached, by law, with each group's median exposure."""
    tab = [r for r in rows('rungs_by_law.csv') if r['phase'] == 'study']
    parts = [('top_0', '0 dB', '#4d6f8f', ''), ('mid', '-3, -6 or -9 dB', '#9fb6cc', '...'),
             ('top_-12', '-12 dB', '#e4ebf2', '///'), ('top_none', 'no play', '#ffffff', 'xxx')]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.6, 3.0), gridspec_kw=dict(width_ratios=[1.3, 1]))
    y = np.arange(len(LAWS))[::-1]
    left = np.zeros(len(LAWS))
    for key, label, color, hatch in parts:
        if key == 'mid':
            v = np.array([sum(int(r[f'top_{k}']) for k in ('-3', '-6', '-9')) for r in tab], float)
        else:
            v = np.array([int(r[key]) for r in tab], float)
        ax.barh(y, v, left=left, color=color, hatch=hatch, edgecolor=TEXT, linewidth=0.5, label=label)
        left += v
    ax.set_yticks(y)
    ax.set_yticklabels([r['law'] for r in tab])
    ax.set_xlabel('runs of record, by the highest rung reached')
    ax.set_xlim(0, 2280)
    ax.grid(axis='y', visible=False)
    ax.legend(ncol=2, fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.22))
    for law_i, r in enumerate(tab):
        yy = y[law_i]
        # The all-runs median is drawn a row lower, as a diamond, so it stays clear of the 3 dB line.
        for key, marker, dy, label in (('exposure_median_0db', 'o', 0.12, 'median, runs that reached 0 dB'),
                                       ('exposure_median_below', 's', 0.12, 'median, runs that ended below 0 dB'),
                                       ('exposure_median_all', 'D', -0.22, 'median, all runs')):
            v = num(r[key])
            if not np.isnan(v):
                bx.plot(v, yy + dy, marker=marker, linestyle='none', markersize=7 if marker != 'D' else 6,
                        markerfacecolor={'o': TEXT, 's': 'white', 'D': '#c9d7e6'}[marker], markeredgecolor=TEXT,
                        markeredgewidth=1.2, label=label if law_i == 0 else None, zorder=3)
    bx.axvline(3, color=MUTED, linestyle=':', linewidth=1, zorder=1)
    bx.text(3.3, y[0] + 0.45, '3 dB line', color=MUTED, fontsize=7.5)
    bx.set_yticks(y)
    bx.set_yticklabels([])
    bx.set_ylim(-0.6, len(LAWS) - 0.3)
    bx.set_xlabel('exposure over the full-level reference (dB)')
    bx.grid(axis='y', visible=False)
    bx.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.22))
    fig.subplots_adjust(wspace=0.08)
    save(fig, 'fig4_rungs_exposure')
    plt.close(fig)


if __name__ == '__main__':
    ends()
    level_claims()
    pair_claims()
    rungs()
