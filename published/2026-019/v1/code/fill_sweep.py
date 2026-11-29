"""Mid-span driving-point inertance of HSS 6x6x1/4 (60 in, clamped at both ends) against how full its
cavity is, for dry sand and steel shot: the peak and the band average over 10 to 4,000 Hz. The shaded
bands span each fill's peak across the ends of its published loss-factor range (sand 0.06 to 0.12,
shot 0.09 to 0.14).
The 25 percent checkpoint is marked. From data/fill_sweep.csv, written by frame_members.py.
Copyright 2026 Kevin Cross. MIT license.
"""
import csv

import plotly.graph_objects as go

FILLS = [('sand', 'Dry sand', '#eda100', 'rgba(237,161,0,0.18)', 'diamond', 'dot'),
         ('shot', 'Steel shot', '#2a78d6', 'rgba(42,120,214,0.18)', 'circle', 'dashdot')]


def figure() -> go.Figure:
    with open('data/fill_sweep.csv', newline='') as file:
        rows = list(csv.DictReader(file))
    fill = [float(r['fill_pct']) for r in rows]
    drawn = go.Figure()
    for key, label, color, shade, symbol, range_dash in FILLS:
        lo = [float(r[f'{key}_peak_high_eta']) for r in rows]
        hi = [float(r[f'{key}_peak_low_eta']) for r in rows]
        drawn.add_scatter(x=fill + fill[::-1], y=hi + lo[::-1], fill='toself', fillcolor=shade, mode='lines',
                          name=f'{label}, peak across its loss-factor range',
                          line={'width': 0.8, 'color': color, 'dash': range_dash}, hoverinfo='skip')
        for metric, dash, word in (('peak', 'solid', 'peak'), ('band', 'dash', 'band average')):
            drawn.add_scatter(x=fill, y=[float(r[f'{key}_{metric}_g_lbf']) for r in rows], mode='lines+markers',
                              name=f'{label}, {word}', line={'color': color, 'dash': dash, 'width': 2},
                              marker={'symbol': symbol, 'size': 6, 'color': color},
                              customdata=[[float(r[f'{key}_lb']), float(r[f'{key}_f_bend_hz'])] for r in rows],
                              hovertemplate='%{x:.0f} % fill: %{y:.3g} g/lbf<br>fill %{customdata[0]:.0f} lb, '
                                            'first bending %{customdata[1]:.0f} Hz<extra>' + f'{label}, {word}</extra>')
    drawn.add_vline(x=25, line={'color': '#566372', 'dash': 'dot', 'width': 1.5})
    drawn.add_annotation(x=25, y=0.45, text='25 % checkpoint', showarrow=False, xanchor='left', xshift=4,
                         font={'size': 12})
    drawn.update_layout(
        xaxis={'title': {'text': 'Fill (% of cavity height)'}, 'range': [0, 101]},
        yaxis={'title': {'text': 'Mid-span inertance (g/lbf, log scale; lower is better)'}, 'type': 'log',
               'range': [-1.9, 0.6]},
        legend={'orientation': 'h', 'yanchor': 'bottom', 'y': 1.02, 'x': 0},
        margin={'l': 76, 'r': 20, 't': 80, 'b': 60}, height=520)
    return drawn


if __name__ == '__main__':
    figure().show()
