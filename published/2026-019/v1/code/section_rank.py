"""The section survey rescored: every closed section that passes the 300,000 lbf/in stiffness
requirement, by its mid-span driving-point inertance over 10 to 4,000 Hz (the peak, and the band
average), bare, full of dry sand and full of steel shot. 60 in, clamped at both ends; the worse bending
axis of each section. Sorted by the peak full of steel shot. From data/section_rank.csv, written by
frame_members.py. Copyright 2026 Kevin Cross. MIT license.
"""
import csv

import plotly.graph_objects as go
from plotly.subplots import make_subplots

CASES = [('bare', 'Bare', '#566372', 'circle-open'), ('sand', 'Full of dry sand', '#eda100', 'diamond'),
         ('shot', 'Full of steel shot', '#2a78d6', 'circle')]
CHOSEN = 'HSS 6x6x1/4'


def figure() -> go.Figure:
    with open('data/section_rank.csv', newline='') as file:
        rows = list(csv.DictReader(file))
    rows.sort(key=lambda r: float(r['peak_shot_g_lbf']))
    names = [f"<b>{r['section']}</b>" if r['section'] == CHOSEN else r['section'] for r in rows]
    drawn = make_subplots(rows=1, cols=2, shared_yaxes=True, horizontal_spacing=0.04,
                          subplot_titles=('Peak inertance', 'Band-average inertance'))
    for col, metric in ((1, 'peak'), (2, 'band')):
        for case, label, color, symbol in CASES:
            drawn.add_scatter(
                x=[float(r[f'{metric}_{case}_g_lbf']) for r in rows], y=names, mode='markers', name=label,
                legendgroup=case, showlegend=(col == 1),
                marker={'color': color, 'symbol': symbol, 'size': 8, 'line': {'width': 1.2, 'color': color}},
                customdata=[[r['steel_lb'], r[f'{case}_lb'] if case != 'bare' else '0'] for r in rows],
                hovertemplate='%{y}: %{x:.3g} g/lbf<br>steel %{customdata[0]} lb, fill %{customdata[1]} lb'
                              f'<extra>{label}</extra>', row=1, col=col)
        drawn.update_xaxes(type='log', title={'text': 'g/lbf, log scale (lower is better)'}, row=1, col=col)
    drawn.update_yaxes(autorange='reversed', row=1, col=1)
    drawn.update_layout(legend={'orientation': 'h', 'yanchor': 'bottom', 'y': 1.04, 'x': 0},
                        margin={'l': 130, 'r': 20, 't': 80, 'b': 60}, height=820)
    return drawn


if __name__ == '__main__':
    figure().show()
