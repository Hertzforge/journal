"""The section survey: every section's weaker-axis mid-span stiffness (shear deflection included)
against its weaker-axis first bending frequency (Timoshenko model), clamped at both ends over
60 in. From data/survey.csv, written by frame_members.py. Copyright 2026 Kevin Cross. MIT license.
"""
import csv

import plotly.graph_objects as go

FAMILIES = [('Square HSS', '#2a78d6', 'square'), ('Round HSS', '#eb6834', 'circle'),
            ('Rectangular HSS', '#1baf7a', 'diamond'), ('W-shape', '#eda100', 'triangle-up'),
            ('S-shape', '#e87ba4', 'x')]


def figure() -> go.Figure:
    with open('data/survey.csv', newline='') as file:
        rows = list(csv.DictReader(file))
    drawn = go.Figure()
    for family, color, symbol in FAMILIES:
        sel = [r for r in rows if r['family'] == family]
        drawn.add_scatter(
            x=[float(r['k_weak_with_shear_lb_in']) for r in sel],
            y=[float(r['f_bend_weak_timoshenko_hz']) for r in sel],
            text=[r['section'] for r in sel], name=family, mode='markers',
            marker={'color': color, 'symbol': symbol, 'size': 8, 'line': {'width': 0.5, 'color': '#10161d'}},
            hovertemplate='%{text}<br>%{x:,.0f} lbf/in<br>%{y:.0f} Hz<extra></extra>')
    pick = next(r for r in rows if r['section'] == 'HSS 6x6x1/4')
    drawn.add_scatter(x=[float(pick['k_weak_with_shear_lb_in'])], y=[float(pick['f_bend_weak_timoshenko_hz'])],
                      name='HSS 6x6x1/4', mode='markers',
                      marker={'color': '#6250d6', 'symbol': 'circle-open', 'size': 22,
                              'line': {'width': 3, 'color': '#6250d6'}},
                      hovertemplate='HSS 6x6x1/4<extra></extra>')
    drawn.add_vline(x=300000, line={'color': '#566372', 'dash': 'dash', 'width': 1.5})
    drawn.add_annotation(x=5.52, xref='x', y=470, text='stiffness requirement,<br>300,000 lbf/in',
                         showarrow=False, xanchor='left', font={'size': 12})
    drawn.update_layout(
        xaxis={'title': {'text': 'Mid-span stiffness, weaker axis, with shear (lbf/in)'}, 'type': 'log'},
        yaxis={'title': {'text': 'First bending frequency, weaker axis (Hz)'}, 'range': [0, 500]},
        legend={'orientation': 'h', 'yanchor': 'bottom', 'y': 1.02, 'x': 0},
        margin={'l': 76, 'r': 20, 't': 60, 'b': 60}, height=500)
    return drawn


if __name__ == '__main__':
    figure().show()
