"""Shared look of the figures: the journal's series colors, always paired with a marker, a line style
or a hatch, so no meaning rests on color alone; and paths. Copyright 2026 Kevin Cross. MIT license."""
import csv
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
FIGURES = os.path.join(HERE, '..', 'figures')
BLUE, ORANGE, GREEN, YELLOW, PINK, DKGREEN, PURPLE, RED = (
    '#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4', '#008300', '#6250d6', '#e34948')
TEXT, MUTED, GRID = '#10161d', '#566372', '#e2e8ef'

plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 9, 'axes.edgecolor': '#c9d3df', 'axes.labelcolor': TEXT, 'xtick.color': TEXT,
    'ytick.color': TEXT, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
    'legend.frameon': False, 'savefig.dpi': 200, 'figure.dpi': 100, 'hatch.linewidth': 0.8,
})


def rows(name):
    with open(os.path.join(DATA, name), newline='') as file:
        return list(csv.DictReader(file))


def num(value):
    return float(value) if value not in ('', None) else float('nan')


def save(fig, name):
    """Write the figure as PNG and PDF."""
    os.makedirs(FIGURES, exist_ok=True)
    for ext in ('png', 'pdf'):
        out = os.path.join(FIGURES, f'{name}.{ext}')
        fig.savefig(out, bbox_inches='tight', facecolor='white')
        print('wrote', os.path.relpath(out, os.path.join(HERE, '..')))
