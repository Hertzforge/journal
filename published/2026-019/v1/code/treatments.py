"""The nine cavity fills and linings in HSS 6x6x1/4 (60 in, clamped at both ends), each filling the
whole cavity or lining the whole inner wall, scored by the mid-span driving-point inertance over 10 to
4,000 Hz: the peak and the band average, with the bare tube for reference. From data/treatments.csv
and data/member_summary.csv, written by frame_members.py. Copyright 2026 Kevin Cross. MIT license.
"""
import csv

import plotly.graph_objects as go


def figure() -> go.Figure:
    with open('data/treatments.csv', newline='') as file:
        rows = list(csv.DictReader(file))
    with open('data/member_summary.csv', newline='') as file:
        summary = {r['quantity']: r['value'] for r in csv.DictReader(file)}
    rows.sort(key=lambda r: float(r['peak_g_lbf']))
    names = [f"{r['treatment']} (+{float(r['added_mass_lb']):.0f} lb)" for r in rows] + ['Bare tube']
    peak = [float(r['peak_g_lbf']) for r in rows] + [float(summary['bare_peak'])]
    band = [float(r['band_g_lbf']) for r in rows] + [float(summary['bare_band'])]
    drawn = go.Figure()
    drawn.add_bar(y=names, x=peak, orientation='h', name='Peak', marker={'color': '#2a78d6'},
                  text=[f'{v:.2g}' for v in peak], textposition='outside',
                  hovertemplate='%{y}: peak %{x:.3g} g/lbf<extra></extra>')
    drawn.add_bar(y=names, x=band, orientation='h', name='Band average', marker={'color': '#eb6834'},
                  text=[f'{v:.2g}' for v in band], textposition='outside',
                  hovertemplate='%{y}: band average %{x:.3g} g/lbf<extra></extra>')
    drawn.update_layout(
        barmode='group',
        xaxis={'title': {'text': 'Mid-span inertance, 10 to 4,000 Hz (g/lbf, log scale; lower is better)'},
               'type': 'log', 'range': [-2.0, 0.9]},
        yaxis={'autorange': 'reversed'},
        legend={'orientation': 'h', 'yanchor': 'bottom', 'y': 1.02, 'x': 0},
        margin={'l': 250, 'r': 30, 't': 50, 'b': 60}, height=600)
    return drawn


if __name__ == '__main__':
    figure().show()
