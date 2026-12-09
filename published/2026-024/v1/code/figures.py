"""Draws Figures 1 to 4 of the MIMO TWR Negative Result article from ../data into ../figures (PNG and PDF).
Every series is told apart by marker, line style or hatch as well as color. Copyright 2026 Kevin Cross. MIT
license."""
import collections

import numpy as np

from style import BLUE, GREEN, MUTED, ORANGE, PURPLE, TEXT, num, plt, rows, save

ARMS = ['matrix', 'least_effort', 'band_transition', 'gradient', 'paired', 'published']
LABEL = {'matrix': '`matrix`\n(yardstick)', 'least_effort': '`least_effort`', 'band_transition': 'band\ntransition',
         'gradient': '`gradient`\n(built-in)', 'paired': '`paired`\n(built-in)', 'published': 'fixed-gain,\npublished form'}
TIERS = ['linear', 'realistic', 'strong']


def plain(s):
    return s.replace('`', '')


def fig1_outcomes():
    out = {(r['arm'], r['tier']): r for r in rows('outcomes.csv')}
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    kinds = [('ends_in_tolerance', 'ends in tolerance', BLUE, ''),
             ('rung_not_passed', 'rung not passed', '#c9d3df', '///'),
             ('diverged', 'diverged', ORANGE, 'xx')]
    x, ticks, labels = 0.0, [], []
    for a in ARMS:
        start = x
        for t in TIERS:
            r = out[(a, t)]
            bottom = 0
            for k, _, c, h in kinds:
                v = int(r[k])
                ax.bar(x, v, 0.8, bottom=bottom, color=c, hatch=h, edgecolor=TEXT, linewidth=0.5)
                bottom += v
            ax.text(x, -1.5, t[0].upper(), ha='center', va='top', fontsize=7, color=MUTED)
            x += 1
        ticks.append((start + x - 1) / 2)
        labels.append(plain(LABEL[a]))
        x += 0.8
    for k, lab, c, h in kinds:
        ax.bar(0, 0, color=c, hatch=h, edgecolor=TEXT, linewidth=0.5, label=lab)
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels, fontsize=8)
    ax.tick_params(axis='x', pad=12)
    ax.set_ylabel('runs of 36')
    ax.set_ylim(0, 37)
    ax.grid(axis='x', visible=False)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, 1.13), ncol=3, fontsize=8)
    save(fig, 'fig1_outcomes')
    plt.close(fig)


def fig2_test1():
    p = rows('test1_pairs.csv')
    arms = ARMS[1:]
    fig, ax = plt.subplots(figsize=(7.0, 3.6))
    rng = np.random.default_rng(0)
    style = {('frame-6x6', 'own'): ('o', BLUE, BLUE), ('frame-6x6', 'field'): ('o', BLUE, 'none'),
             ('frame-12x6', 'own'): ('s', PURPLE, PURPLE), ('frame-12x6', 'field'): ('s', PURPLE, 'none')}
    name = {('frame-6x6', 'own'): '6 x 6, Own', ('frame-6x6', 'field'): '6 x 6, Field',
            ('frame-12x6', 'own'): '6 x 12, Own', ('frame-12x6', 'field'): '6 x 12, Field'}
    for i, a in enumerate(arms):
        d = [r for r in p if r['arm'] == a]
        for key, (m, ec, fc) in style.items():
            y = [num(r['db']) for r in d if (r['frame'], r['ref_kind']) == key]
            xs = i + (0.12 if key[0] == 'frame-12x6' else -0.12) + rng.uniform(-0.07, 0.07, len(y))
            ax.scatter(xs, y, marker=m, s=16, edgecolors=ec, facecolors=fc, linewidths=0.8,
                       label=name[key] if i == 0 else None)
        med = np.median([num(r['db']) for r in d])
        ax.plot([i - 0.32, i + 0.32], [med, med], color=TEXT, lw=1.6, label='median' if i == 0 else None)
    ax.axhline(0.5, color=ORANGE, ls='--', lw=1.2, label='test 1 line, +0.5 dB')
    ax.set_xticks(range(len(arms)))
    ax.set_xticklabels([plain(LABEL[a]) for a in arms], fontsize=8)
    ax.set_ylabel('20 log10(e / e of matrix), dB')
    ax.grid(axis='x', visible=False)
    ax.legend(fontsize=7, ncol=3, loc='upper left')
    save(fig, 'fig2_test1')
    plt.close(fig)


def fig3_least_effort():
    off = rows('least_effort_offline.csv')
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(8.6, 3.6), gridspec_kw=dict(width_ratios=[1.35, 1]))
    cases = sorted({(r['structure'], r['ref_kind']) for r in off})
    for s, ref in cases:
        c = [r for r in off if (r['structure'], r['ref_kind']) == (s, ref)]
        pred = sorted(((int(r['plays']), num(r['worst_pct'])) for r in c
                       if r['setting'].startswith('screen')))
        # Only the sampled plays were computed, so they are drawn as markers, not joined.
        m, col, fc = ('o', BLUE, BLUE) if ref == 'own' else ('s', PURPLE, 'none')
        ax.scatter([q for q, _ in pred], [v for _, v in pred], marker=m, s=14, edgecolors=col, facecolors=fc,
                   linewidths=0.8)
        fp = [num(r['worst_pct']) for r in c if r['setting'] == 'fixed point'][0]
        ax.scatter([320], [fp], marker='D' if ref == 'own' else '^', s=18, color=col, zorder=3)
        rec = [(int(r['plays']), num(r['worst_pct'])) for r in c if r['setting'].startswith('recorded')]
        ax.scatter([q for q, _ in rec], [v for _, v in rec], marker='x', s=16, color=TEXT, zorder=4, lw=0.8)
    ax.scatter([], [], marker='o', s=14, edgecolors=BLUE, facecolors=BLUE, label='closed form, Own (sampled plays)')
    ax.scatter([], [], marker='s', s=14, edgecolors=PURPLE, facecolors='none', label='closed form, Field (sampled plays)')
    ax.scatter([], [], marker='x', color=TEXT, label='recorded e at its plays')
    ax.scatter([], [], marker='D', color=BLUE, s=18, label='fixed point, Own')
    ax.scatter([], [], marker='^', color=PURPLE, s=18, label='fixed point, Field')
    ax.axvline(40, color=MUTED, ls=':', lw=1)
    ax.text(41, 92, 'ladder cap, 40 plays', fontsize=7, color=MUTED)
    ax.set_xscale('log')
    ax.set_xticks([1, 8, 16, 24, 40, 100, 200, 320])
    ax.set_xticklabels(['1', '8', '16', '24', '40', '100', '200', 'fixed\npoint'], fontsize=7)
    ax.set_xlabel('plays')
    ax.set_ylabel('worst control rms error, percent')
    ax.set_ylim(0, 100)
    ax.set_title('(a) linear tier, screen settings', fontsize=9, loc='left')
    ax.legend(fontsize=6.5, loc='lower left')
    s = rows('least_effort_test1_by_setting.csv')
    lab = {'fixed_rho0.001': 'penalty\n0.001,\nconverged', 'fixed_rho0.003': 'penalty\n0.003,\nconverged',
           'fixed_rho0.01': 'penalty\n0.01,\nconverged', 'rho0_mu3_at_plays': 'no penalty,\nstep 3.0,\nas played',
           'screen_at_plays': 'screen\nsettings,\nas played'}
    hatch = ['', '', '', '///', 'xx']
    for i, r in enumerate(s):
        v = num(r['test1_median_db'])
        bx.bar(i, v, 0.7, color=GREEN if i < 3 else ORANGE, hatch=hatch[i], edgecolor=TEXT, lw=0.5)
        bx.text(i, max(v, 0.5) + 0.3, f'{v:+.2f}', ha='center', fontsize=7)
    bx.axhline(0.5, color=TEXT, ls='--', lw=1)
    bx.text(-0.35, 2.2, 'dashed: test 1 line,\n+0.5 dB', fontsize=7, ha='left')
    bx.set_xticks(range(len(s)))
    bx.set_xticklabels([lab[r['key']] for r in s], fontsize=6.5)
    bx.set_ylabel('test 1 reading, dB (closed form)')
    bx.set_title('(b) each term alone', fontsize=9, loc='left')
    bx.grid(axis='x', visible=False)
    save(fig, 'fig3_least_effort')
    plt.close(fig)


def fig4_band_transition():
    b = rows('band_transition_runs.csv')
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(8.6, 3.6))
    rng = np.random.default_rng(1)
    mk = {'own': ('o', BLUE, BLUE), 'field': ('^', PURPLE, 'none')}
    for i, t in enumerate(TIERS):
        for ref, (m, ec, fc) in mk.items():
            for j, col in enumerate(['median_db_subset', 'median_db_outside']):
                y = [num(r[col]) for r in b if r['tier'] == t and r['ref_kind'] == ref]
                x = i * 3 + j + (0.15 if ref == 'field' else -0.15) + rng.uniform(-0.06, 0.06, len(y))
                ax.scatter(x, y, marker=m, s=14, edgecolors=ec, facecolors=fc, lw=0.8,
                           label=(f"{'Own' if ref == 'own' else 'Field'}") if i == 0 and j == 0 else None)
    ax.axhline(0, color=TEXT, lw=0.8)
    ax.set_xticks([0, 1, 3, 4, 6, 7])
    ax.set_xticklabels(['kept', 'given up'] * 3, fontsize=7)
    for i, t in enumerate(TIERS):
        ax.text(i * 3 + 0.5, -0.2, t, transform=ax.get_xaxis_transform(), ha='center', fontsize=8)
    ax.set_ylabel('median over controls, dB against matrix')
    ax.set_title('(a) 6 x 12 frame, kept and given-up controls', fontsize=9, loc='left')
    ax.grid(axis='x', visible=False)
    ax.legend(fontsize=7, loc='upper left')
    p = rows('band_transition_offline_plays.csv')
    sty = {'frame-12x6_s00': ('o', BLUE), 'frame-12x6_s01': ('s', PURPLE)}
    for s, (m, c) in sty.items():
        pr = [r for r in p if r['structure'] == s and r['ref_kind'] == 'field']
        bx.plot([int(r['play']) for r in pr], [num(r['predicted_band_transition']) for r in pr], '-', marker=m,
                color=c, ms=4, lw=1, label=f"{s.split('_')[1]}: band transition, closed form")
        bx.plot([int(r['play']) for r in pr], [num(r['predicted_matrix']) for r in pr], ':', marker=m,
                color=c, ms=4, lw=1, mfc='none', label=f"{s.split('_')[1]}: matrix, closed form")
        rc = [r for r in p if r['structure'] == s and r['ref_kind'] == 'field recorded']
        bx.scatter([int(r['play']) for r in rc], [num(r['predicted_band_transition']) for r in rc], marker='x',
                   color=TEXT, s=22, zorder=4, label='recorded, level record' if s.endswith('00') else None)
    bx.set_xlabel('play at -12 dB')
    bx.set_ylabel('worst control rms error, percent')
    bx.set_title('(b) Field, linear 6 x 12, by play', fontsize=9, loc='left')
    bx.legend(fontsize=6.5, loc='upper center', bbox_to_anchor=(0.5, -0.16), ncol=2)
    save(fig, 'fig4_band_transition')
    plt.close(fig)


if __name__ == '__main__':
    fig1_outcomes()
    fig2_test1()
    fig3_least_effort()
    fig4_band_transition()
