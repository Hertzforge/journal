"""Figure 1: a waveform replication test with several shakers (a) and the iteration between plays (b).

Reads ../data/fig1_setup.csv only. Writes ../figures/fig1_setup.png. A schematic, not a model of
any particular test. Copyright 2026 Kevin Cross. MIT license.
"""
import csv
import os
import textwrap

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
BLUE, ORANGE, GREEN, GRAY = '#0072B2', '#D55E00', '#009E73', '#6b6b6b'

with open(os.path.join(DATA, 'fig1_setup.csv'), newline='') as f:
    rows = list(csv.DictReader(f))
A = [r for r in rows if r['panel'] == 'a']
B = [r for r in rows if r['panel'] == 'b']


def arrow(ax, p, q, color, ls='-', lw=1.5, ms=12):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=ms, color=color, lw=lw,
                                 ls=ls))


fig = plt.figure(figsize=(12, 5.4))
gs = fig.add_gridspec(1, 2, width_ratios=[1.1, 1], wspace=0.06)

# (a) the test
ax = fig.add_subplot(gs[0, 0])
ax.set_title('(a) Three shakers and six control gauges (schematic)',
             fontsize=9.5, loc='left')
ax.set_xlim(-0.3, 8.9)
ax.set_ylim(-0.6, 7.6)
ax.axis('off')
s0 = next(r for r in A if r['item'] == 'structure')
s1 = next(r for r in A if r['item'] == 'structure_end')
x0, y0, x1, y1 = float(s0['x']), float(s0['y']), float(s1['x']), float(s1['y'])
ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor='#d9d9d9', edgecolor='black', lw=1,
                       zorder=5))
ax.text((x0 + x1) / 2, (y0 + y1) / 2, s0['label'], fontsize=8, ha='center', va='center', zorder=7)
for r in A:
    if r['item'] == 'shaker_v':
        x = float(r['x'])
        ax.add_patch(Rectangle((x - 0.42, 0.45), 0.84, 1.1, facecolor='none', edgecolor=BLUE,
                               lw=1.4, hatch='////'))
        ax.plot([x, x], [1.55, y0], color='black', lw=2.2)
        ax.text(x + 0.5, 1.0, r['label'], ha='left', va='center', fontsize=8, color=BLUE)
pts = []
for r in A:
    if r['item'] == 'control':
        x, y = float(r['x']), float(r['y'])
        ax.plot(x, y + 0.12, marker='^', color=ORANGE, mfc='white', mew=1.6, ms=9, zorder=6)
        ax.text(x, y + 0.42, r['label'], ha='center', fontsize=7.5, color=ORANGE)
        pts.append((x, y + 0.62))
ax.add_patch(FancyBboxPatch((0.2, 4.4), 8.4, 2.9, boxstyle='round,pad=0.05', facecolor='#f4f4f4',
                            edgecolor='black', lw=1))
ax.text(0.4, 7.0, 'Controller, between plays', fontsize=8.5, fontweight='bold')
ax.text(0.4, 6.62, '(the same step on every frequency line of the record)', fontsize=8)
ax.text(0.4, 6.15, 'in:   the reference records R (one per control gauge)', fontsize=8)
ax.text(0.4, 5.8, '       the control records Y of the last play', fontsize=8)
ax.text(0.4, 5.45, '       the measured frequency response H (6 gauges by 3 shakers)', fontsize=8)
ax.text(0.4, 5.0, 'the law:  next drive D from the last drive, the error R - Y\n               and an inverse Z of H', fontsize=8, va='center')
ax.text(0.4, 4.52, 'out:  three drive records, played together from start to end', fontsize=8)
for (x, y) in pts:
    arrow(ax, (x, y), (x, 4.35), ORANGE, ls='--', lw=1.1, ms=9)
for r in A:
    if r['item'] == 'shaker_v':
        x = float(r['x'])
        ax.plot([x + 0.3, x + 0.3], [4.35, 2.0], color=BLUE, lw=1.3, zorder=1)
        arrow(ax, (x + 0.3, 2.0), (x + 0.3, 1.6), BLUE, lw=1.3, ms=9)
ax.plot([], [], color=BLUE, lw=1.5, label='drive records to the shakers (solid)')
ax.plot([], [], color=ORANGE, lw=1.1, ls='--', label='control gauge records to the controller (dashed)')
ax.plot([], [], marker='^', color=ORANGE, mfc='white', ls='none', label='control gauge')
ax.legend(fontsize=7.5, loc='lower center', bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)

# (b) the steps
ax = fig.add_subplot(gs[0, 1])
ax.set_title('(b) The iteration between plays (Section 3)',
             fontsize=9.5, loc='left')
ax.set_xlim(0, 11.6)
ax.set_ylim(0, 10)
ax.axis('off')
ys = [9.0, 7.3, 5.6, 3.9, 2.2]
for r, y in zip(B, ys):
    k = int(float(r['x']))
    fc = '#eaf2fb' if k <= 3 else '#fdeee4'
    ax.add_patch(FancyBboxPatch((0.4, y - 0.6), 9.0, 1.2, boxstyle='round,pad=0.05', facecolor=fc,
                                edgecolor='black', lw=0.9))
    text = r['label']
    text = textwrap.fill(text, 48, subsequent_indent='     ')
    ax.text(0.7, y, '%d.  %s' % (k, text), fontsize=8, va='center')
for y0_, y1_ in zip(ys[:-1], ys[1:]):
    arrow(ax, (4.9, y0_ - 0.62), (4.9, y1_ + 0.62), 'black', lw=1.0, ms=9)
arrow(ax, (9.75, ys[4]), (9.75, ys[3]), ORANGE, ls='--', lw=1.4, ms=10)
ax.text(9.95, (ys[3] + ys[4]) / 2, 'repeat\nuntil the\nerror stops\nfalling', fontsize=7.5,
        color=ORANGE, va='center')
ax.text(0.5, 0.8, 'Steps 1 to 3 are done once, before the test (blue). Steps 4 and 5 repeat (orange).\n'
        'g is a gain, usually below 1; Z is fixed in the classical form.', fontsize=7.5, color=GRAY)

out = os.path.join(HERE, '..', 'figures', 'fig1_setup.png')
fig.savefig(out, dpi=150, bbox_inches='tight')
print('wrote', out)
