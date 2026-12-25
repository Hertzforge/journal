"""Draw the article's eight figures from the tables in ../data. Nothing is solved or scored here.

    python figures.py [OUT_DIR]        OUT_DIR is ../figures unless given
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, Rectangle

HERE = Path(__file__).resolve().parent.parent
R, FIRST = HERE / 'data' / 'main_study', HERE / 'data' / 'first_stage'
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'figures'
OUT.mkdir(parents=True, exist_ok=True)
PATH = ['L0', 'L1', 'L2', 'L5', 'L10', 'L20']
FAM = {'box': 'Box model', 'frame': 'Frames'}
EST = {'tik_0.01': ('Tikhonov, weight 0.01', '#0072B2', 'o', '-'),
       'tik_0.001': ('Tikhonov, weight 0.001', '#D55E00', 's', '--'),
       'cut_100': ('Truncated at condition 100', '#009E73', '^', '-.'),
       'cut_1000': ('Truncated at condition 1,000', '#555555', 'D', ':')}
FILL = {'zero': ('Zero cross terms', '#000000', 'o', '-'),
        'buzz': ('Buzz test', '#D55E00', 's', '--'),
        'indep': ('Independent drives', '#009E73', '^', '-.'),
        'min_drive': ('Minimum drive', '#0072B2', 'D', ':'),
        'field': ("Field's own (reference)", '#888888', 'x', (0, (5, 1, 1, 1, 1, 1)))}
plt.rcParams.update({'font.size': 9, 'axes.grid': True, 'grid.alpha': .3})


def lines(ax, d, flip=1):
    for e, (lab, col, mk, ls) in EST.items():
        s = d[(d.est == e) & d.level.isin(PATH)].sort_values('shift')
        assert len(s) == 6, (e, len(s))
        y, a, b = flip * s['mean'], flip * s.low, flip * s.high
        ax.errorbar(s['shift'], y, yerr=[y - pd.concat([a, b], axis=1).min(axis=1),
                    pd.concat([a, b], axis=1).max(axis=1) - y], label=lab, color=col, marker=mk, ls=ls, capsize=2, ms=5)
    ax.axhline(0, color='k', lw=.8)


def gain(score, held, name):
    g = pd.read_csv(R / 'T4g_without_gain.csv')
    g = g[g.score == score]
    h = pd.read_csv(R / held)
    fig, ax = plt.subplots(2, 2, figsize=(8.6, 6.6), sharex=True, sharey='row')
    for j, f in enumerate(FAM):
        for i, (d, t) in enumerate(((h, 'mean control level set on target at each line'),
                                    (g, 'no level setting'))):
            lines(ax[i, j], d[d.family == f], -1)
            ax[i, j].set_title(f'{FAM[f]}: {t}', fontsize=8.5)
            ax[i, 0].set_ylabel('Buzz test better by, dB')
    for a in ax[1]:
        a.set_xlabel('Median mode shift, percent')
    fig.legend(*ax[0, 0].get_legend_handles_labels(), loc='lower center', ncol=2, frameon=False)
    fig.suptitle(f'SIMULATED. Stress error, {score}: zero cross terms minus buzz test')
    fig.tight_layout(rect=(0, .08, 1, 1))
    fig.savefig(OUT / name, dpi=180)


def errors():
    d = pd.read_csv(R / 'T1_errors.csv')
    fig, ax = plt.subplots(2, 4, figsize=(11, 6.2), sharex=True, sharey='row')
    for i, f in enumerate(FAM):
        for j, e in enumerate(EST):
            for k, (lab, col, mk, ls) in FILL.items():
                s = d[(d.family == f) & (d.est == e) & (d.fill == k) & d.level.isin(PATH)].sort_values('shift')
                assert len(s) == 6, (f, e, k, len(s))
                ax[i, j].plot(s['shift'], s.wb, label=lab, color=col, marker=mk, ls=ls, ms=5)
            ax[i, j].set_title(f'{FAM[f]}: {EST[e][0]}', fontsize=8.5)
        ax[i, 0].set_ylabel('Median stress error, dB')
    for a in ax[1]:
        a.set_xlabel('Median mode shift, percent')
    fig.legend(*ax[0, 0].get_legend_handles_labels(), loc='lower center', ncol=5, frameon=False)
    fig.suptitle('SIMULATED. Stress error over the whole band, 20 to 2,000 Hz')
    fig.tight_layout(rect=(0, .05, 1, 1))
    fig.savefig(OUT / 'stress_error_whole_band.png', dpi=180)


def nonzero():
    d = pd.read_csv(R / 'T4h_exploratory_among_fills.csv')
    d = d[(d.a == 'min_drive') & (d.b == 'buzz')]
    fig, ax = plt.subplots(2, 2, figsize=(8.6, 6.6), sharex=True, sharey=True)
    for i, s in enumerate(('whole band', 'third octaves')):
        for j, f in enumerate(FAM):
            lines(ax[i, j], d[(d.family == f) & (d.score == s)], -1)
            ax[i, j].set_title(f'{FAM[f]}: {s}', fontsize=9)
        ax[i, 0].set_ylabel('Minimum drive better by, dB')
    for a in ax[1]:
        a.set_xlabel('Median mode shift, percent')
    fig.legend(*ax[0, 0].get_legend_handles_labels(), loc='lower center', ncol=2, frameon=False)
    fig.suptitle('SIMULATED, exploratory. Stress error: buzz test minus minimum drive')
    fig.tight_layout(rect=(0, .08, 1, 1))
    fig.savefig(OUT / 'minimum_drive_against_buzz.png', dpi=180)


def setup():
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 4.3))
    def box(a, x, y, w, h, t, hatch=None):
        a.add_patch(Rectangle((x, y), w, h, fc='white', ec='k', hatch=hatch, lw=1.3))
        a.text(x + w / 2, y + h / 2, t, ha='center', va='center', fontsize=9, bbox=dict(fc='white', ec='none', pad=1.5))
    def arrow(a, p, q, ls='-'):
        a.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=13, lw=1.5, ls=ls, color='k'))
    a = ax[0]
    a.set_title('1. Field')
    box(a, 2, 3, 6, 2.2, 'Field mounting', '//')
    box(a, 3, 5.2, 4, 2, 'Component\n(stress judged)')
    for x in (2.8, 5, 7.2):
        arrow(a, (x, 1), (x, 3), '--')
    a.text(5, .3, 'field input: spread, several\npoints, or one source', ha='center', va='center', fontsize=8.5)
    a.text(5, 8.6, 'Recorded at the controls:\nlevels only', ha='center', fontsize=9)
    a = ax[1]
    a.set_title('2. Reference')
    box(a, .6, 6.8, 8.8, 1.8, 'Levels at the control points\n(from the field, the same for every choice)')
    box(a, .6, 1, 8.8, 4.2, 'Cross terms, one of:\nzero\nbuzz test\nindependent drives\nminimum drive\nfield\'s own (reference)')
    a.text(5, 6, '+', ha='center', va='center', fontsize=16)
    a = ax[2]
    a.set_title('3. Laboratory')
    box(a, 2, 3, 6, 2.2, 'Laboratory mounting\n(stiffness changed)', '..')
    box(a, 3, 5.2, 4, 2, 'Component\n(stress compared)')
    for x in (2.8, 5, 7.2):
        arrow(a, (x, 1), (x, 3))
    a.text(5, .3, '6 shakers, drives solved\nfrom the reference', ha='center', va='center', fontsize=8.5)
    a.text(5, 8.6, 'No loop: one solve at each line', ha='center', fontsize=9)
    for a in ax:
        a.set(xlim=(0, 10), ylim=(-.4, 9.8), xticks=[], yticks=[])
        a.grid(False)
    fig.suptitle('SIMULATED. How one trial is made (schematic, box model)')
    fig.tight_layout()
    fig.savefig(OUT / 'setup.png', dpi=180)


def truth_gauges():
    t = pd.read_csv(R / 'T5_gauge_choice.csv')
    t = t[(t.among == 'four candidates') & t.level.isin(PATH)]
    b = pd.concat([pd.read_csv(R / 'boundary_box.csv'), pd.read_csv(R / 'boundary_frames.csv')])
    shift = b.groupby(['family', 'level'])['shift'].mean()
    rules = {'1 gauges': ('1 gauge', '#0072B2', '--', 's'), '2 gauges': ('2 gauges', '#000000', '-', 'o'),
             '4 gauges': ('4 gauges', '#D55E00', ':', '^'), 'always buzz': ('always buzz test', '#009E73', '-.', 'D'),
             'always min_drive': ('always minimum drive', '#777777', (0, (1, 3)), 'x'),
             'always zero': ('always zero', '#CC79A7', (0, (5, 1, 1, 1, 1, 1)), 'v')}
    fig, ax = plt.subplots(2, 2, figsize=(9.6, 7.2), sharex=True, sharey=True)
    for i, score in enumerate(('third octaves', 'whole band')):
        for j, f in enumerate(FAM):
            for rule, (lab, col, ls, mk) in rules.items():
                q = t[(t.family == f) & (t.score == score) & (t.rule == rule)].set_index('level').loc[PATH]
                x = [shift[f, k] for k in PATH]
                ax[i, j].plot(x, 100 * q.share, color=col, ls=ls, marker=mk, ms=5, label=lab)
                if rule == '2 gauges':
                    ax[i, j].fill_between(x, 100 * q.low, 100 * q.high, color=col, alpha=.12)
            a = ax[i, j]
            a.set_xscale('symlog', linthresh=1, linscale=0.6)
            a.set_xticks([0, 1, 2, 5, 10, 20], ['0', '1', '2', '5', '10', '20'])
            a.set_xlim(-0.1, 24)
            a.minorticks_off()
            a.axhline(80, color='0.6', lw=.8)
            a.set_ylim(0, 102)
            a.set_title(f'{FAM[f]}: {score}', fontsize=9)
        ax[i, 0].set_ylabel('Within 0.5 dB of the best, percent')
    for a in ax[1]:
        a.set_xlabel('Median mode shift, percent')
    fig.legend(*ax[0, 0].get_legend_handles_labels(), loc='lower center', ncol=3, frameon=False)
    fig.suptitle('SIMULATED. Choosing the cross terms by truth gauge or by a fixed rule')
    fig.tight_layout(rect=(0, .07, 1, 1))
    fig.savefig(OUT / 'truth_gauge_choice.png', dpi=180)


def drive_power():
    d = pd.read_csv(R / 'power_pairs.csv')
    fig, ax = plt.subplots(1, 2, figsize=(9.6, 4.6), sharey=True)
    for a, f in zip(ax, FAM):
        for p, q, lab, col, mk in (('zero', 'buzz', 'Zero minus buzz test', '#000000', 'o'),
                                   ('zero', 'min_drive', 'Zero minus minimum drive', '#D55E00', '^'),
                                   ('indep', 'min_drive', 'Independent minus minimum drive', '#0072B2', 's')):
            s = d[(d.family == f) & (d.a == p) & (d.b == q)]
            assert len(s) == 6 * {'box': 32, 'frame': 24}[f]
            a.plot(s.power_dB, s.error_dB, ls='', marker=mk, ms=4, mfc='none', color=col, alpha=.7, label=lab)
        a.axhline(0, color='0.3', lw=.8)
        a.axvline(0, color='0.3', lw=.8)
        a.set_title(FAM[f], fontsize=9)
        a.set_xlabel('Difference in drive power, dB')
    ax[0].set_ylabel('Difference in stress error, dB')
    fig.legend(*ax[0].get_legend_handles_labels(), loc='lower center', ncol=3, frameon=False)
    fig.suptitle('SIMULATED. Drive power against stress error, third octaves')
    fig.tight_layout(rect=(0, .06, 1, 1))
    fig.savefig(OUT / 'drive_power.png', dpi=180)


def first_stage():
    d = pd.read_csv(FIRST / 'T2_by_lab_band.csv')
    d = d[d.model == 'box'].set_index(['band', 'lab'])
    labs = ['box_0.1', 'box_0.3', 'box_1', 'box_3', 'box_10', 'box_30', 'plate_1', 'plate_0.25']
    ticks = ['0.1', '0.3', '1', '3', '10', '30', '1 in\nplate', '1/4 in\nplate']
    styles = {'zero': FILL['zero'], 'lab_id': ('Lab identified (buzz test)', *FILL['buzz'][1:]),
              'indep_drives': FILL['indep'], 'min_drive': FILL['min_drive'], 'field': FILL['field']}
    fig, ax = plt.subplots(2, 2, figsize=(9.6, 7), sharey=True)
    for a, band in zip(ax.flat, ('20-150', '150-350', '350-800', '800-2000')):
        for k, (lab, col, mk, ls) in styles.items():
            y = d.loc[band].loc[labs, k]
            a.plot(np.arange(len(labs)), y, label=lab, color=col, marker=mk, ls=ls, ms=5)
        a.axhline(3, color='0.6', lw=.8)
        a.set_xticks(range(len(labs)), ticks, fontsize=8)
        a.set_ylim(0, 18)
        a.set_title(band.replace('-', ' to ').replace('2000', '2,000') + ' Hz', fontsize=9)
    for a in ax[1]:
        a.set_xlabel('Laboratory box modulus over the field\'s, or fixture plate')
    for a in ax[:, 0]:
        a.set_ylabel('Median stress error, dB')
    fig.legend(*ax[0, 0].get_legend_handles_labels(), loc='lower center', ncol=3, frameon=False)
    fig.suptitle('SIMULATED. First stage, box model: stress error against the laboratory mounting')
    fig.tight_layout(rect=(0, .07, 1, 1))
    fig.savefig(OUT / 'first_stage_box.png', dpi=180)


gain('whole band', 'T4_buzz_minus_zero_wb.csv', 'gain_whole_band.png')
gain('third octaves', 'T4_buzz_minus_zero_to.csv', 'gain_third_octaves.png')
errors()
nonzero()
setup()
truth_gauges()
drive_power()
first_stage()
