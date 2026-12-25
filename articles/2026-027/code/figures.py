"""Draws the article's seven figures from the tables in ../data, as PNG and PDF.

python figures.py [output folder]     (default ../figures)

Runs no model. Every series differs by marker and dash pattern as well as by color, and every
figure says SIMULATED.
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'figures'
BLUE, RED, GREEN, PINK, GREY, BLACK = '#0072B2', '#D55E00', '#009E73', '#CC79A7', '#666666', 'black'
NS = (2, 3, 4, 6, 8, 12)


def table(name, **where):
    """The rows of data/name.csv whose columns hold the values given."""
    with open(HERE / 'data' / f'{name}.csv', newline='') as f:
        return [r for r in csv.DictReader(f) if all(r[k] == str(v) for k, v in where.items())]


def column(rows, key, scale=1.0):
    return np.array([scale * float(r[key]) for r in rows])


def finish(fig, name, title):
    fig.suptitle(title + ' (SIMULATED)', fontsize=11)
    fig.savefig(OUT / f'{name}.png', dpi=200)
    fig.savefig(OUT / f'{name}.pdf', metadata={'CreationDate': None})
    plt.close(fig)


def scales():
    cases = {('box', 'base'): 'Box,\nbase spread', ('box', 'half'): 'Box,\nhalf spread',
             ('box', 'forces vary only'): 'Box, only\nforces vary',
             ('box', 'structure varies only'): 'Box, only\nstructure varies',
             ('frame, 6 controls', 'base'): 'Frame,\n6 controls', ('frame, 12 controls', 'base'): 'Frame,\n12 controls'}
    marks = {'coherence': ('o', BLUE, 'coherence'), 'root of coherence': ('s', RED, 'its square root'),
             'inverse hyperbolic tangent of the root': ('^', BLACK, 'inverse hyperbolic tangent of the root'),
             'log-odds of coherence': ('D', GREEN, 'log-odds of coherence')}
    fig, ax = plt.subplots(figsize=(9, 4.6), layout='constrained')
    for i, (scale, (mark, color, label)) in enumerate(marks.items()):
        rows = [table('scale_for_coherence', scale=scale, structure=s, spread=p)[0] for s, p in cases]
        ax.plot(np.arange(6) + (i - 1.5) * 0.08, column(rows, 'share_outside_88_to_92', 100), mark, color=color, ms=9, label=label)
    ax.axhline(25, ls=':', color='0.4', label='refutation line set before the runs')
    ax.set_xticks(range(6), list(cases.values()))
    ax.set(ylabel='Pair-and-line entries where a normal 90 %\ninterval holds outside 88 to 92 % (percent)', ylim=(-3, 100))
    ax.legend(fontsize=8, ncols=2)
    finish(fig, 'scale_for_coherence', 'On which scale the flight-to-flight scatter of coherence is normal')


def intervals():
    sets = {'logit, as measured': ('o', '-', BLUE, 'log-odds, own spread'),
            'atanh, one pooled spread': ('s', '--', RED, 'pooled spread'),
            'least and largest': ('D', '-.', GREEN, 'least and largest'),
            'averaged matrix +/-0.1': ('x', ':', BLACK, 'averaged matrix, band of 0.1 each way')}
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True, layout='constrained')
    for ax, structure in zip(axes, ('box', 'frame, 6 controls', 'frame, 12 controls')):
        for method, (mark, dash, color, label) in sets.items():
            rows = table('interval_trials', structure=structure, spread='base', quantity='coherence', method=method, averages=75)
            y, low, high = (column(rows, k, 100) for k in ('content', 'content_p10', 'content_p90'))
            ax.errorbar(column(rows, 'flights'), y, [y - low, high - y], marker=mark, ls=dash, color=color, label=label, capsize=2, ms=5)
        ax.axhline(90, color='0.6', lw=1)
        ax.set(title=structure.capitalize(), xlabel='Flights measured (count)', xscale='log', ylim=(0, 100))
        ax.set_xticks([2, 3, 5, 10, 20, 30], ['2', '3', '5', '10', '20', '30'])
        ax.minorticks_off()
    axes[0].set_ylabel('Mean share of later flights inside\nthe interval (percent)')
    axes[0].legend(fontsize=8, loc='lower right')
    finish(fig, 'coherence_intervals', 'Coherence intervals from a few flights, 75 averages each')


def one_pair():
    rows = table('one_pair_of_channels')
    f = column(rows, 'frequency_hz')
    fig, ax = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True, layout='constrained')
    ax[0].fill_between(f, column(rows, 'coherence_p5'), column(rows, 'coherence_p95'), color='0.85', label='middle 90 percent of flights')
    ax[0].plot(f, column(rows, 'coherence_median'), color=BLUE, label='median flight')
    ax[0].plot(f, column(rows, 'coherence_of_averaged_matrix'), '--', color=RED, label='coherence of the averaged matrix')
    ax[0].set(ylabel='Coherence (no unit)', ylim=(0, 1))
    ax[0].legend(fontsize=8, loc='lower center', bbox_to_anchor=(.5, 1.0), ncols=3)
    ax[1].plot(f, column(rows, 'phase_half_arc_90_deg'), color=BLACK, label='half arc holding 90 percent of flights')
    ax[1].axhline(10, ls=':', color=RED, label='10 degrees')
    ax[1].axhline(40, ls='-.', color=GREEN, label='40 degrees')
    ax[1].set(xlabel='Frequency (Hz)', ylabel='Phase half arc (degrees)', ylim=(0, 240), yticks=range(0, 181, 40))
    ax[1].legend(fontsize=8, loc='upper center', ncols=3)
    finish(fig, 'one_pair_of_channels', 'One pair of control channels over 2,000 flights, BARC')


def phases():
    cases = {('box', 'base'): ('o', '-', BLUE, 'Box'), ('box', 'half'): ('s', '--', RED, 'Box, half spread'),
             ('frame, 6 controls', 'base'): ('^', ':', BLACK, 'Frame, 6 controls'),
             ('frame, 12 controls', 'base'): ('D', '-.', GREEN, 'Frame, 12 controls')}
    fig, ax = plt.subplots(figsize=(8, 4.5), layout='constrained')
    for (structure, spread), (mark, dash, color, label) in cases.items():
        rows = table('spread_by_coherence', structure=structure, spread=spread)
        low, mid, high = (column(rows, f'phase_half_arc_{q}_deg') for q in ('q25', 'median', 'q75'))
        x = (column(rows, 'coherence_from') + column(rows, 'coherence_to')) / 2
        ax.errorbar(x, mid, [mid - low, high - mid], marker=mark, ls=dash, color=color, label=label, capsize=3)
    ax.axhline(40, color='0.6', lw=1)
    ax.set(xlabel="Fleet's median coherence (no unit)", ylabel='Half arc holding 90 percent\nof flights (degrees)', ylim=(0, 180))
    ax.legend(fontsize=8)
    finish(fig, 'phase_spread', 'How far phase spreads between flights')


def coverage_and_cost():
    sets = {'rebuild': ('o', '-', BLUE, 'limit rebuild'), 'annex_3db': ('s', '--', RED, 'average plus 3 dB'),
            'scaled': ('^', '-.', GREEN, 'dominating, average'),
            'scaled_loaded': ('v', ':', GREEN, 'dominating, average plus 10 % of its diagonal'),
            'levels_bound': ('D', '--', GREY, 'levels-only bound'), 'response_set': ('P', '-', PINK, 'response set')}
    panels = (('held_out_band_confidence', 100, 'Confidence reached,\nwhole band (percent)'),
              ('held_out_confidence', 100, 'Confidence reached,\nline by line (percent)'),
              ('held_out_margin_p50_db', 1, 'Median response over the\ntrue 95th percentile (dB)'))
    fig, axes = plt.subplots(3, 2, figsize=(10.5, 8.2), sharex=True, sharey='row', layout='constrained')
    for col, structure in enumerate(('box', 'frame')):
        for row, (field, scale, label) in enumerate(panels):
            ax = axes[row, col]
            for method, (mark, dash, color, name) in sets.items():
                y = [np.mean(column(table('matrix_trials', structure=structure, variation='base', controls=n, records=10,
                                          method=method), field, scale)) for n in NS]
                ax.plot(NS, y, marker=mark, ls=dash, color=color, label=name)
            ax.axhline(50 if row < 2 else 0, color='black', lw=0.8)
            if row < 2:
                ax.set_ylim(0, 104)
            if not col:
                ax.set_ylabel(label)
        axes[0, col].set_title(('Box and component', 'Benchmark frame')[col])
        axes[2, col].set_xlabel('Control channels (count)')
    handles, names = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, names, loc='outside lower center', ncols=3, fontsize=9)
    finish(fig, 'coverage_and_cost', 'Six matrices from ten records at held-out responses, mean of two fleets')


def meanings():
    lines = {'one_held_out_response': ('o', '-', BLUE, 'one held-out response'),
             'every_control_at_once': ('s', '--', RED, 'every control channel at once'),
             'all_held_out_responses_at_once': ('D', '-.', GREEN, 'all 50 held-out responses at once'),
             'every_linear_response_at_once': ('^', ':', BLACK, 'every linear response at once')}
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True, layout='constrained')
    for ax, structure, title in zip(axes, ('box', 'frame'), ('Box and component', 'Benchmark frame')):
        rows = table('rebuild_whole_flights', structure=structure, fleet=1, variation='base')
        for key, (mark, dash, color, label) in lines.items():
            ax.plot(column(rows, 'controls'), column(rows, key, 100), marker=mark, ls=dash, color=color, label=label)
        ax.axhline(95, color='0.6', lw=1)
        ax.set(title=title, xlabel='Control channels (count)', ylim=(0, 100))
    axes[0].set_ylabel('Share of flights covered at a\nfrequency line (percent)')
    axes[0].legend(fontsize=8, loc='lower left')
    finish(fig, 'three_meanings', 'What a rebuilt matrix covers when the whole fleet is known')


def price():
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), sharey=True, layout='constrained')
    styles = {('box', 'known'): ('o', '-', BLUE), ('box', 'ten'): ('^', '-.', BLUE),
              ('frame', 'known'): ('s', '--', RED), ('frame', 'ten'): ('D', ':', RED)}
    titles = {'scaled': 'Average times a number', 'scaled_loaded': 'Average plus 10 % of its diagonal, times a number'}
    for ax, (method, title) in zip(axes, titles.items()):
        for structure, name in (('box', 'Box and component'), ('frame', 'Benchmark frame')):
            where = dict(structure=structure, fleet=1, variation='base', method=method)
            for case, rows, label in (('known', table('matrix_known_fleet', **where), 'whole fleet known'),
                                      ('ten', table('matrix_trials', records=10, **where), 'from ten records')):
                mark, dash, color = styles[structure, case]
                ax.plot(column(rows, 'controls'), column(rows, 'level_over_p95_db'), marker=mark, ls=dash, color=color,
                        mfc=color if case == 'known' else 'white', label=f'{name}, {label}')
        ax.plot(NS, 10 * np.log10(NS), color=BLACK, lw=1, label='10 log10 of the number of controls')
        ax.set(title=title, xlabel='Control channels (count)', ylim=(0, 12))
    axes[0].set_ylabel('Level over the 95th percentile,\naveraged over the channels (dB)')
    fig.legend(*axes[0].get_legend_handles_labels(), loc='outside lower center', ncols=3, fontsize=9)
    finish(fig, 'price_of_dominance', 'What a dominating matrix adds to the levels')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for draw in (scales, intervals, one_pair, phases, coverage_and_cost, meanings, price):
        draw()
