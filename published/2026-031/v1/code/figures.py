"""The article's figures, from the tables in ../data. SIMULATED results. Runs no simulation.

    python figures.py [NAME ...]

NumPy and Matplotlib only. Series are told apart by marker, dash or hatch as well as by shade.
Copyright 2026 Kevin Cross. MIT license."""
import csv
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA, FIGURES = os.path.join(HERE, '..', 'data'), os.path.join(HERE, '..', 'figures')
plt.rcParams.update({'font.size': 10, 'axes.grid': True, 'grid.alpha': 0.35, 'axes.axisbelow': True})
MODELS = (('box', 'box model', 'o', 'k'), ('frame0', 'frame 0', 's', 'w'), ('frame3', 'frame 3', 'D', '0.6'))


def read(name):
    with open(os.path.join(DATA, name + '.csv'), newline='') as h:
        return list(csv.DictReader(h))


def save(fig, name):
    os.makedirs(FIGURES, exist_ok=True)
    fig.savefig(os.path.join(FIGURES, name + '.png'), dpi=200, bbox_inches='tight')
    plt.close(fig)


def structures():
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(11, 4.8))
    ax = fig.add_subplot(1, 2, 1, projection='3d', computed_zorder=False)
    xyz = lambda rows: np.array([[float(r[c]) for c in ('x_in', 'z_in', 'y_in')] for r in rows])   # the model's Y is up
    P, faces, points = xyz(read('box_model_nodes')), read('box_model_faces'), read('box_model_points')
    for part, color in (('box', '0.85'), ('component', '0.45')):
        polys = [P[[int(r[f'node_{k}']) for k in (1, 2, 3, 4)]] for r in faces if r['part'] == part]
        ax.add_collection3d(Poly3DCollection(polys, facecolor=color, edgecolor='0.3', linewidth=0.05))
    for kind, marker, fc, size, label in (('field force', '^', 'k', 55, 'field forces (box corners)'), ('control point', 'o', 'w', 45, 'control points (component feet)')):
        ax.scatter(*xyz([r for r in points if r['point'] == kind]).T, marker=marker, facecolor=fc, edgecolor='k', s=size, zorder=9, depthshade=False, label=label)
    ax.set(xlim=(-3.5, 3.5), ylim=(-0.3, 3.3), zlim=(-3.2, 5.4), xlabel='X, in', ylabel='Z, in', zlabel='Y, in')
    ax.set_box_aspect((7, 3.6, 8.6)); ax.view_init(18, -62); ax.set_yticks([0, 1.5, 3])
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.04), fontsize=8.5, frameon=False); ax.set_title('Box model: box (light), component (dark)')

    ax = fig.add_subplot(1, 2, 2, projection='3d')
    nodes = read('frame_nodes'); N = np.array([[float(r[c]) for c in ('x_m', 'y_m', 'z_m')] for r in nodes])
    for e in read('frame_elements'):
        ax.plot(*N[[int(e['node_1']), int(e['node_2'])]].T, color='0.4', lw=2)
    for pick, marker, fc, label in (([r['mount'] == '1' for r in nodes], 's', 'w', 'mount points'), ([r['lumped_mass_kg'] != '' for r in nodes], 'o', 'k', 'lumped masses')):
        ax.scatter(*N[np.array(pick)].T, marker=marker, facecolor=fc, edgecolor='k', s=45, depthshade=False, label=label)
    ax.set(xlabel='x, m', ylabel='y, m', zlabel='z, m'); ax.set_box_aspect(np.ptp(N, axis=0)); ax.view_init(20, -60)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.04), fontsize=8.5, frameon=False); ax.set_title('Benchmark frame, structure 0')
    fig.suptitle('SIMULATED structures: the two families of finite element model'); save(fig, 'fig1_structures')


def setups():
    from matplotlib.patches import Rectangle
    fig, axs = plt.subplots(1, 4, figsize=(11, 3.7))
    names = ('Field', 'Laboratory:\nrigid table', 'Laboratory:\nfree article', "Laboratory: matched\n(field mounting)")
    for k, (ax, name) in enumerate(zip(axs, names)):
        ax.set(xlim=(0, 10), ylim=(-1.6, 10)); ax.axis('off'); ax.set_title(name, fontsize=10.5)

        def box(x, y, w, h, fc, text, color='k'):
            ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec='k')); ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', color=color, fontsize=9.5)

        def push(x, y0, y1):
            ax.annotate('', (x, y1), (x, y0), arrowprops=dict(arrowstyle='-|>', lw=1.8, color='k'))

        box(2, 6, 6, 2.6, '0.45', 'test article', 'w'); posts = (2.6, 7.4)
        for x in posts + ((5,) if k == 2 else ()):
            ax.plot(x, 6 if k == 2 else 5.6, 'o', color='k', mfc='w', ms=8, zorder=5)
        if k != 2:
            for x in posts: ax.plot([x, x], [5, 6], 'k', lw=3, zorder=1)
        if k in (0, 3):
            box(1, 2.6, 8, 2.4, '0.85', 'box or host frame')
            for x in ((1.8, 4, 6, 8.2) if k == 0 else (1.8, 8.2)): push(x, 0.5, 2.6)
        elif k == 1:
            box(1, 3.8, 8, 1.2, 'w', 'rigid table')
            for x in (2, 5, 8): push(x, 1, 3.8)
        else:
            for x in (3.4, 5.8, 6.7): push(x, 2.4, 5.7)
        ax.text(5, -0.9, ('forces at four\nsource points', 'six rigid motions', 'six shaker forces\non the article', "six shaker forces at two\nof the field's source points")[k], ha='center', va='center', fontsize=9.5)
    fig.legend(handles=[plt.Line2D([], [], marker='o', color='k', mfc='w', ls='', label='control point')], loc='lower center', frameon=False, bbox_to_anchor=(0.5, -0.08))
    fig.suptitle('SIMULATED setups, not to scale', y=1.06); save(fig, 'fig2_setups')


def phase_by_laboratory():
    methods = (('A', 'one level,\nin phase'), ('B', 'own levels,\nin phase'), ('C', 'own levels,\nmeasured\nphases'), ('D', 'one\nmeasured\npattern'), ('E3', 'three\npatterns\nin turn'), ('F', 'own levels,\nworst phases'))
    labs = (('table', 'rigid table', 'o', 'k'), ('shakers', 'free article, six shakers', 's', 'w'), ('matched', 'field mounting, field source points', '^', '0.6'))
    fig, axs = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, file, title in zip(axs, ('specs_barc', 'specs_frame'), ('Box model', 'Frame 0')):
        rows = [r for r in read('results/' + file) if r['flights'] == '6']
        for i, (lab, label, marker, fc) in enumerate(labs):
            v = [next(r for r in rows if r['lab'] == lab and r['method'] == m) for m, _ in methods]
            y, lo, hi = (np.array([float(r[c]) for r in v]) for c in ('over-test at 90 pct covered dB', 'lo', 'hi'))
            ax.errorbar(np.arange(6) + 0.2 * (i - 1), y, yerr=[y - lo, hi - y], fmt=marker, color='k', mfc=fc, capsize=2.5, lw=1, ms=7, label=label)
        ax.set_xticks(range(6), [n for _, n in methods], fontsize=8); ax.set(title=title, ylim=(0, 17), xlim=(-0.5, 5.5))
    axs[0].set_ylabel('Over-test at equal coverage, dB\n(lower is better)')
    fig.legend(*axs[0].get_legend_handles_labels(), fontsize=9, loc='upper center', bbox_to_anchor=(0.5, 0.02), ncol=3)
    fig.suptitle('SIMULATED: six ways to write the sine reference, three laboratories'); fig.tight_layout(); save(fig, 'fig3_phase_by_laboratory')


def shaker_places():
    rows = read('review_shaker_places'); places = list(dict.fromkeys(r['place'] for r in rows))
    show = ["two of the field's\nsource points", 'the other two\nsource points', 'box or host, away\nfrom source points', 'the article itself,\nstill mounted']
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.9))
    for i, (m, label, marker, fc) in enumerate(MODELS):
        v = [next(r for r in rows if r['place'] == p and r['model'] == m) for p in places]
        gain, lo, hi, left = (np.array([float(r[c]) for r in v]) for c in ('gain', 'lo', 'hi', 'overtest')); at = np.arange(4) + 0.2 * (i - 1)
        axs[0].errorbar(at, gain, yerr=[gain - lo, hi - gain], fmt=marker, color='k', mfc=fc, capsize=3, ms=7, label=label)
        axs[1].plot(at, left, marker, color='k', mfc=fc, ms=7, label=label)
    for ax, title, ylabel in zip(axs, ('What the measured phases gain over "in phase"', 'Over-test left with the measured phases'), ('Gain, dB (higher is better)', 'Over-test at equal coverage, dB\n(lower is better)')):
        ax.set_xticks(range(4), show, fontsize=8.5); ax.set_title(title, fontsize=10); ax.set_ylabel(ylabel); ax.set_ylim(0); ax.set_xlabel('Where the shakers act')
    axs[0].legend(fontsize=9); fig.suptitle('SIMULATED: field mounting kept, shakers moved'); fig.tight_layout(); save(fig, 'fig4_shaker_places')


def phase_rules():
    rows = read('review_phase_rules'); fig, ax = plt.subplots(figsize=(7.4, 3.6)); w = 0.26
    for i, (m, label, hatch, fc) in enumerate((('box', 'box model', '', '0.25'), ('frame0', 'frame 0', '', 'w'), ('frame3', 'frame 3', '///', '0.85'))):
        bars = ax.bar(np.arange(4) + w * (i - 1), [float(r[m]) for r in rows], w, color=fc, edgecolor='k', hatch=hatch, label=label); ax.bar_label(bars, fmt='%.1f', fontsize=8.5)
    ax.set_xticks(range(4), ['all in phase', 'random phases', 'measured signs\nonly', 'measured phases'])
    ax.set(ylim=(0, 14), ylabel='Over-test at equal coverage, dB\n(lower is better)', title="SIMULATED: field mounting, shakers at the field's source points")
    ax.grid(axis='x', visible=False); ax.legend(fontsize=9); save(fig, 'fig5_phase_rules')


def pattern_scatter():
    rows, resonances = read('pattern_scatter'), read('pattern_resonances'); fig, axs = plt.subplots(2, 1, figsize=(7.5, 6.2))
    for ax, m, name in zip(axs, ('box', 'frame0'), ('Box model', 'Frame 0')):
        v = [r for r in rows if r['model'] == m]; f = [float(r['frequency_hz']) for r in v]
        ax.semilogy(f, [float(r['dispersion_percent']) for r in v], 'k-', lw=1.5, label='pattern between controls')
        ax.semilogy(f, [max(float(r['tachometer_phase_dispersion_percent']), 1e-4) for r in v], color='0.45', ls='--', lw=1.1, label='phase of the strongest control to the tachometer')
        for r in resonances:
            if r['model'] == m: ax.axvline(float(r['frequency_hz']), color='0.6', ls=':', lw=0.8)
        ax.set(xlabel='Frequency, Hz', ylabel='Dispersion, percent', title=f'SIMULATED: {name}, 200 units, source held fixed', ylim=(1e-3, 150))
        ax.set_yticks([0.001, 0.01, 0.1, 1, 10, 100], ['0.001', '0.01', '0.1', '1', '10', '100']); ax.minorticks_off(); ax.legend(loc='lower right', fontsize=8.5, framealpha=1)
    fig.tight_layout(); save(fig, 'fig6_pattern_scatter')


def reading_the_pattern():
    rows = read('results/estimate'); fig, ax = plt.subplots(figsize=(9, 4.4))
    key = lambda r: (r['wander sd'], r['tone over floor dB in 1 Hz'], r['tones']); conditions = list(dict.fromkeys(key(r) for r in rows))
    for name, label, style, fc, color in (('tachometer', 'tachometer', 'o-', 'k', 'k'), ('followed on strongest', 'followed on the strongest channel', 's--', 'w', 'k'),
                                          ('peak line', 'peak line of the cross spectrum', '^:', '0.6', '0.4'), ('lines summed, eigenvector', 'lines around the tone, summed', 'D-.', 'w', '0.4')):
        y = [np.median([float(r['phase error deg median']) if int(r['read']) >= 10 else np.nan for r in rows if r['estimator'] == name and key(r) == k]) for k in conditions]
        ax.semilogy(range(len(conditions)), y, style, color=color, mfc=fc, mec='k', label=label)
    ax.set_xticks(range(len(conditions)), [f'{100 * float(w):g} %\n{s} dB\n{t} tone{"s" if t != "1" else ""}' for w, s, t in conditions])
    ax.set_yticks([0.2, 0.5, 1, 2, 5, 10, 20, 30], ['0.2', '0.5', '1', '2', '5', '10', '20', '30']); ax.minorticks_off()
    ax.set(xlabel='Frequency wander (standard deviation), tone over floor in 1 Hz, tones present', ylabel='Relative phase error, degrees\n(lower is better)', title='SIMULATED: box model, reading the phase between controls')
    ax.legend(fontsize=8.5, loc='upper center', bbox_to_anchor=(0.5, -0.24), ncol=2, frameon=False); save(fig, 'fig7_reading_the_pattern')


ALL = {'fig1_structures': structures, 'fig2_setups': setups, 'fig3_phase_by_laboratory': phase_by_laboratory, 'fig4_shaker_places': shaker_places,
       'fig5_phase_rules': phase_rules, 'fig6_pattern_scatter': pattern_scatter, 'fig7_reading_the_pattern': reading_the_pattern}
if __name__ == '__main__':
    for name in sys.argv[1:] or ALL:
        ALL[name]()
