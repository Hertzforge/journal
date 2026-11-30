"""Figure 3: what controller makers' public documents state about waveform replication with several
drives, feature by feature.

Reads ../data/fig3_vendor_statements.csv only. Writes ../figures/fig3_vendors.png. Each cell's
source is in the data file. Copyright 2026 Kevin Cross. MIT license.
"""
import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
BLUE, ORANGE, GRAY = '#0072B2', '#D55E00', '#6b6b6b'

with open(os.path.join(DATA, 'fig3_vendor_statements.csv'), newline='') as f:
    rows = list(csv.DictReader(f))
makers = list(dict.fromkeys(r['maker'] for r in rows))
feats = list(dict.fromkeys(r['feature'] for r in rows))

STYLE = {
    'stated': dict(marker='o', ms=11, mfc=BLUE, mec=BLUE, mew=1.2),
    'not stated': dict(marker='_', ms=11, mfc=GRAY, mec=GRAY, mew=1.4),
    'not read as text': dict(marker='x', ms=8, mfc=ORANGE, mec=ORANGE, mew=1.6),
}
LABEL = {
    'stated': 'stated in a document read as text',
    'not stated': 'not stated in the documents read as text',
    'not read as text': 'pages refused, missing, or seen only through a summary',
}

fig, ax = plt.subplots(figsize=(10.5, 4.8))
for r in rows:
    x = feats.index(r['feature'])
    y = makers.index(r['maker'])
    ax.plot(x, y, ls='none', **STYLE[r['state']])
for k, st in STYLE.items():
    ax.plot([], [], ls='none', label=LABEL[k], **st)
ax.set_xticks(range(len(feats)))
ax.set_xticklabels(feats, rotation=30, ha='right', fontsize=8)
ax.set_yticks(range(len(makers)))
ax.set_yticklabels(makers, fontsize=8)
ax.invert_yaxis()
ax.set_xlim(-0.6, len(feats) - 0.4)
ax.set_ylim(len(makers) - 0.4, -0.6)
ax.grid(color='#e5e5e5', lw=0.6)
ax.set_axisbelow(True)
ax.legend(fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.32), ncol=3, frameon=False)
ax.tick_params(length=0)

out = os.path.join(HERE, '..', 'figures', 'fig3_vendors.png')
fig.savefig(out, dpi=150, bbox_inches='tight')
print('wrote', out)
