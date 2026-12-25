"""Draws the article's figures from the tables in ../data into ../figures. Runs no simulation and does not
need the Hertzforge package: NumPy and Matplotlib only.

    python3 figures.py                          # all of them
    python3 figures.py fig4_shock_candidates    # one or more by name

Series are told apart by marker and fill, or by dash, and never by color alone."""
import csv, os, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data'); FIG = os.path.join(HERE, '..', 'figures')
plt.rcParams.update({'font.size': 10, 'axes.grid': True, 'grid.alpha': 0.35, 'axes.axisbelow': True})
MODELS = (('A', 'box model', 'o', 'k'), ('B0', 'frame 0', 's', 'w'), ('B1', 'frame 1', 'D', '0.6'))


def read(name):
    with open(os.path.join(DATA, name + '.csv'), newline='') as h:
        return list(csv.DictReader(h))


def save(fig, name):
    os.makedirs(FIG, exist_ok=True)
    fig.savefig(os.path.join(FIG, name + '.png'), dpi=160, bbox_inches='tight', metadata={'Software': None}); plt.close(fig)


def structures():
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(11, 4.8)); ax = fig.add_subplot(1, 2, 1, projection='3d', computed_zorder=False)
    faces = read('box_faces')
    for part, color in (('box', '0.85'), ('component', '0.45')):       # the model's Y is up
        polys = [[[float(f[f'{a}{k}_in']) for a in 'xzy'] for k in range(1, 5)] for f in faces if f['part'] == part]
        ax.add_collection3d(Poly3DCollection(polys, facecolor=color, edgecolor='0.3', linewidth=0.05))
    s = np.array([(-3, 0, -3), (3, 0, -3), (-3, 3, -3), (3, 3, -3)])                        # x, z, y in inches
    ax.scatter(*s.T, marker='^', color='k', s=55, zorder=9, depthshade=False, label='field forces (box corners)')
    c = np.array([(-2, 1.5, 3), (2, 1.5, 3)])
    ax.scatter(*c.T, marker='o', facecolor='w', edgecolor='k', s=60, zorder=9, depthshade=False, label='controls (three translations at each foot)')
    ax.set(xlim=(-3.5, 3.5), ylim=(-0.3, 3.3), zlim=(-3.2, 5.4), xlabel='X, in', ylabel='Z, in', zlabel='Y, in'); ax.set_box_aspect((7, 3.6, 8.6)); ax.view_init(18, -62); ax.set_yticks([0, 1.5, 3])
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.04), fontsize=8.5, frameon=False); ax.set_title('Box model: box (light), component (dark)')
    ax = fig.add_subplot(1, 2, 2, projection='3d', computed_zorder=False); nodes = read('frame_nodes'); N = np.array([[float(n[k]) for k in ('x_m', 'y_m', 'z_m')] for n in nodes])
    for e in read('frame_elements'):
        ax.plot(*N[[int(e['node_i']), int(e['node_j'])]].T, color='0.4', lw=2, zorder=1)
    for key, mk, fc, size, name in (('mount', 's', 'w', 45, 'mount points'), ('lumped_mass_kg', 'o', 'k', 30, 'lumped masses'), ('control_directions', 'o', 'w', 60, 'controls (six channels at five points)')):
        at = [i for i, n in enumerate(nodes) if n[key] not in ('', '0')]
        ax.scatter(*N[at].T, marker=mk, facecolor=fc, edgecolor='k', s=size, depthshade=False, zorder=9, label=name)
    ax.set(xlabel='x, m', ylabel='y, m', zlabel='z, m'); ax.set_box_aspect(np.ptp(N, axis=0)); ax.view_init(20, -60)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.04), fontsize=8.5, frameon=False); ax.set_title('Benchmark frame, structure 0')
    fig.suptitle('SIMULATED structures: the two families of finite element model'); save(fig, 'fig1_structures')


def laboratories():
    from matplotlib.patches import Rectangle
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.6))
    for k, (ax, n) in enumerate(zip(axs, ('Field', 'Shock laboratory'))):
        ax.set(xlim=(0, 10), ylim=(-1.6, 10)); ax.axis('off'); ax.set_title(n, fontsize=10)
        box = lambda x, y, w, h, fc, t, tc='k': (ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec='k')), ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', color=tc, fontsize=9))
        push = lambda x, y0, y1: ax.annotate('', (x, y1), (x, y0), arrowprops=dict(arrowstyle='-|>', lw=1.8, color='k'))
        box(2, 6, 6, 2.6, '0.45', 'test article', 'w')
        for x in (2.6, 7.4): ax.plot([x, x], [5, 6], 'k', lw=3, zorder=1); ax.plot(x, 5.6, 'o', color='k', mfc='w', ms=8, zorder=5)
        if k == 0:
            box(1, 2.6, 8, 2.4, '0.85', 'box')
            for x in (1.8, 4, 6, 8.2): push(x, 0.5, 2.6)
            ax.text(5, -0.6, 'forces at the box corners', ha='center', fontsize=9)
        else:
            for x in (2.6, 7.4): box(x - 1.4, 3.6, 2.8, 1.4, 'w', 'head'); push(x, 1, 3.6)
            ax.text(5, -0.6, 'control motions imposed', ha='center', fontsize=9)
    fig.legend(handles=[plt.Line2D([], [], marker='o', color='k', mfc='w', ls='', label='control point')], loc='lower center', frameon=False, bbox_to_anchor=(0.5, -0.06))
    fig.suptitle('SIMULATED setups of the box model, not to scale', y=1.03); save(fig, 'fig1b_laboratories')


def timing_size():
    r = [x for x in read('e1_size') if x['pulses'] == 'field waveforms' and x['output'] == 'stress']
    kinds = ('delay and sign', 'delay only', 'sign only'); fig, ax = plt.subplots(figsize=(7.2, 3.6))
    for i, (m, name, mk, fc) in enumerate(MODELS[:2]):
        for part, col, lo, hi, dx, size in (('typical', 'range_5_95_median_output_db', 'lowest_event', 'highest_event', 0, 8), ('p95', 'range_5_95_p95_output_db', None, None, 0, 8)):
            v = [next(x for x in r if x['model'] == m and x['change'] == k) for k in kinds]; y = np.array([float(x[col]) for x in v]); at = np.arange(3) + 0.2 * (i - 0.5)
            if lo:
                err = [y - [float(x[lo]) for x in v], [float(x[hi]) for x in v] - y]
                ax.errorbar(at, y, yerr=err, fmt=mk, color='k', mfc=fc, ms=size, capsize=3, label=f'{name}, median stress output')
            else:
                ax.plot(at, y, mk, color='k', mfc=fc, ms=size - 3, label=f'{name}, 95th percentile output')
    ax.axhline(6, color='k', ls=(0, (6, 3)), lw=1); ax.text(2.45, 6.08, 'written mark: over 6 dB', ha='right', va='bottom', fontsize=8.5)
    ax.axhline(3, color='k', ls=':', lw=1); ax.text(2.45, 2.92, 'refuted under 3 dB', ha='right', va='top', fontsize=8.5)
    ax.set_xticks(range(3), ['delay and sign', 'delay alone', 'sign alone']); ax.set(ylim=(0, 9), xlim=(-0.5, 2.5), ylabel='5 to 95 % range of peak stress, dB', title='SIMULATED: every control SRS exact, timing changed')
    ax.legend(fontsize=8, ncol=2, loc='lower left'); save(fig, 'fig2_timing_size')


def delay_error():
    r = read('e1_delay_error'); fig, ax = plt.subplots(figsize=(6.6, 3.6))
    for (m, name, mk, fc), ls in zip(MODELS[:2], ('-', '--')):
        t = [x for x in r if x['model'] == m and float(x['delay_error_ms']) > float(x['one_sample_ms'])]
        ax.semilogx([float(x['delay_error_ms']) for x in t], [float(x['stress_rms_db']) for x in t], ls=ls, marker=mk, color='k', mfc=fc, label=name)
    ax.set_xticks([0.05, 0.1, 0.2, 0.5, 1, 2], ['0.05', '0.1', '0.2', '0.5', '1', '2']); ax.minorticks_off()
    ax.set(ylim=(0, 3), xlabel='Largest delay error on each control, ms (either way)', ylabel='Peak stress error, dB rms\n(lower is better)', title='SIMULATED: every control SRS exact, delays in error'); ax.legend(); save(fig, 'fig3_delay_error')


def bars(ax, rows, kinds, names):
    for i, (m, name, mk, fc) in enumerate(MODELS):
        for j, k in enumerate(kinds):
            x = [q for q in rows if q['model'] == m and q['candidate'] == k and q['output'] == 'stress' and q.get('damping', 'own') == 'own']
            if not x: continue
            v, lo, hi = (float(x[0][c]) for c in ('rms_db', 'lowest_event', 'highest_event'))
            ax.errorbar(v, j + 0.22 * (i - 1), xerr=[[v - lo], [hi - v]], fmt=mk, color='k', mfc=fc, capsize=2.5, lw=1, ms=6, label=name if j == 0 else None)
    ax.set_yticks(range(len(kinds)), names); ax.invert_yaxis(); ax.set_xlim(0); ax.set_xlabel('Peak stress error, dB rms (lower is better); bars: lowest and highest event')


def candidates():
    k = ['C0', 'C0q', 'C5', 'C1', 'C1b', 'C6', 'C2r', 'C2s', 'C2', 'C3', 'C3o', 'P0', 'floor']
    n = ['SRS at each control, nothing added', 'same, richer wavelets', '+ energy centroid', '+ one delay and sign a control', '+ delay and sign by band', '+ shared timing, sign a control', '+ rigid-body motions', '+ pair sums', '+ pair sums and differences', '+ pairs and 64 directions', "+ article's mode directions", 'SRS at each control, aligned pulses', 'one waveform on all controls (floor)']
    fig, ax = plt.subplots(figsize=(8.4, 6)); bars(ax, read('e2_narrowing'), k, n); ax.axhspan(10.5, 11.5, color='0.9', zorder=0)
    ax.set_title('SIMULATED: what each shock specification leaves free inside'); ax.legend(loc='upper center', bbox_to_anchor=(0.4, -0.1), ncol=3, fontsize=9); save(fig, 'fig4_shock_candidates')


def start_spread():
    r = read('start_spread'); x = [float(q['spread_ms']) for q in r]; fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.3), sharey=True)
    for ax, key, t in zip(axs, ('pairs', 'both'), ('Pairs inside the band', 'Pairs, low band and Q 50 added to both')):
        for m, name, ls, mk, fc in (('box', 'box model', '-', 'o', 'k'), ('frame', 'frame 0', '--', 's', 'w')):
            ax.plot(x, [float(q[f'{key}_{m}']) for q in r], ls=ls, marker=mk, color='k', mfc=fc, label=name)
        ax.axhline(1, color='k', ls=':', lw=1); ax.set(xticks=x, xlabel='Spread of the starting wavelets, ms', title=t, ylim=(0.5, 1.7)); ax.title.set_fontsize(10)
    axs[0].set_ylabel('Stress error, pairs over\ncontrols alone (below 1: pairs help)'); axs[0].legend(fontsize=9); fig.suptitle('SIMULATED: the same comparison from three solver starts', y=1.04); save(fig, 'fig5_start_spread')


def extended():
    k = ['C0', 'C0dq', 'C2', 'C2d', 'C2q', 'C2dq', 'floordq']
    n = ['SRS at each control', 'same, low band and Q 50', 'with pairs', 'with pairs, low band', 'with pairs, Q 50', 'with pairs, low band and Q 50', 'one waveform (floor), both']
    fig, ax = plt.subplots(figsize=(8, 4)); bars(ax, read('e2b_extended'), k, n); ax.set_title('SIMULATED: spectra extended down two octaves and to a second damping'); ax.legend(loc='lower right', fontsize=9); save(fig, 'fig6_shock_extended')


ALL = dict(fig1_structures=structures, fig1b_laboratories=laboratories, fig2_timing_size=timing_size, fig3_delay_error=delay_error,
           fig4_shock_candidates=candidates, fig5_start_spread=start_spread, fig6_shock_extended=extended)
if __name__ == '__main__':
    for name in sys.argv[1:] or ALL: ALL[name]()
