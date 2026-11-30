"""Figure 2: how a model's phase error limits the iteration between plays (this article's arithmetic).

Reads ../data/fig2a_error_factor.csv and ../data/fig2b_best_gain.csv. Writes
../figures/fig2_convergence.png. Copyright 2026 Kevin Cross. MIT license.
"""
import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
BLUE, ORANGE, GREEN, PURPLE, GRAY = '#0072B2', '#D55E00', '#009E73', '#CC79A7', '#6b6b6b'


def read(name):
    with open(os.path.join(DATA, name), newline='') as f:
        return list(csv.DictReader(f))


a = read('fig2a_error_factor.csv')
b = read('fig2b_best_gain.csv')

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
styles = {0.25: (BLUE, '-', 'o'), 0.5: (GREEN, '--', 's'), 1.0: (ORANGE, '-.', '^'),
          1.5: (PURPLE, ':', 'D')}
for gr, (c, ls, mk) in styles.items():
    rr = [r for r in a if float(r['g_times_rho']) == gr]
    ax1.plot([float(r['phase_error_deg']) for r in rr],
             [float(r['error_factor_per_play']) for r in rr], color=c, ls=ls, lw=1.8, marker=mk,
             markevery=20, ms=5, label=r'$g\rho$ = %g' % gr)
ax1.axhline(1, color='black', lw=1)
ax1.axvline(90, color=GRAY, lw=1, ls='--')
ax1.axhspan(1, 2.6, color='#fbe3d3', lw=0)
ax1.text(3, 2.45, 'above 1: the error grows from play to play', fontsize=7.5, va='top')
ax1.text(94, 0.55, '90 degrees: every gain\nmakes the error grow', fontsize=7.5, color=GRAY)
ax1.set_xlim(0, 180)
ax1.set_ylim(0, 2.6)
ax1.set_xlabel(r'phase error of the model in one direction, $\varphi$ (deg)', fontsize=8.5)
ax1.set_ylabel(r'error after a play / error before it, $|1 - g\rho e^{j\varphi}|$', fontsize=8.5)
ax1.set_title('(a) Error factor per play, by gain', fontsize=9.5, loc='left')
ax1.legend(fontsize=7.5, loc='upper left', bbox_to_anchor=(0.0, 0.9), frameon=False)
ax1.tick_params(labelsize=7.5)

xs = [float(r['phase_error_deg']) for r in b if r['plays_for_tenfold_cut'] != '']
ys = [float(r['plays_for_tenfold_cut']) for r in b if r['plays_for_tenfold_cut'] != '']
ax2.semilogy(xs, ys, color=BLUE, lw=1.8, marker='o', markevery=10, ms=5,
             label='at the best gain, $g\\rho = \\cos\\varphi$')
ax2.axvline(90, color=GRAY, lw=1, ls='--')
ax2.set_xlim(0, 95)
ax2.set_ylim(1, 1e4)
ax2.set_xlabel(r'phase error of the model in one direction, $\varphi$ (deg)', fontsize=8.5)
ax2.set_ylabel('plays to cut the error tenfold (fewer is better)', fontsize=8.5)
ax2.set_title('(b) The fewest plays any gain allows', fontsize=9.5, loc='left')
for d in (30, 60, 80):
    r = next(r for r in b if int(r['phase_error_deg']) == d)
    v = float(r['plays_for_tenfold_cut'])
    ax2.plot(d, v, marker='s', color=ORANGE, ms=6, ls='none')
    ax2.text(d - 2, v * 1.5, '%.0f deg: %.1f plays' % (d, v) if v < 10 else '%.0f deg: %.0f plays' % (d, v),
             fontsize=7.5, ha='right', color=ORANGE)
ax2.legend(fontsize=7.5, loc='upper left', frameon=False)
ax2.tick_params(labelsize=7.5)

out = os.path.join(HERE, '..', 'figures', 'fig2_convergence.png')
fig.savefig(out, dpi=150, bbox_inches='tight')
print('wrote', out)
