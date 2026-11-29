"""Mid-span driving-point inertance of the member, clamped at both ends, by the finite-element
model with structural damping, the bolted ends' loss factor included in each: HSS 6x6x1/4 bare, full of dry sand and full of steel shot (each fill
by the mass-weighted rule), and the aluminum extrusion. From
data/frf.csv, written by frame_members.py. Copyright 2026 Kevin Cross. MIT license.
"""
import csv

import plotly.graph_objects as go

SERIES = [('bare_hss', 'HSS 6x6x1/4, bare (Q 95)', '#566372', 'solid'),
          ('sand100', 'HSS, full of dry sand (Q 20)', '#eda100', 'dash'),
          ('shot100', 'HSS, full of steel shot (Q 10)', '#2a78d6', 'longdash'),
          ('al_3030', 'Aluminum T-slot 3x3 extrusion (Q 91)', '#eb6834', 'dashdot')]


def figure() -> go.Figure:
    with open('data/frf.csv', newline='') as file:
        rows = list(csv.DictReader(file))
    freq = [float(r['freq_hz']) for r in rows]
    drawn = go.Figure()
    for column, name, color, dash in SERIES:
        drawn.add_scatter(x=freq, y=[float(r[column]) for r in rows], name=name, mode='lines',
                          line={'color': color, 'dash': dash, 'width': 2},
                          hovertemplate='%{x:.0f} Hz, %{y:.3g} g/lbf<extra></extra>')
    drawn.update_layout(
        xaxis={'title': {'text': 'Frequency (Hz)'}, 'type': 'log', 'range': [1, 3.61]},
        yaxis={'title': {'text': 'Inertance at mid-span (g/lbf)'}, 'type': 'log', 'range': [-5, 1.5]},
        legend={'orientation': 'v', 'yanchor': 'top', 'y': 0.99, 'x': 0.01, 'bgcolor': 'rgba(255,255,255,0.7)'},
        hovermode='x unified',
        margin={'l': 76, 'r': 20, 't': 20, 'b': 60}, height=500)
    return drawn


if __name__ == '__main__':
    figure().show()
