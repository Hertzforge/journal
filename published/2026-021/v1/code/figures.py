"""Draw Figures 2 to 6 of the MIMO TWR suite article from the files in data/, which suite_results.py
writes. Figure 1 is the frame article, reproduced from the Open Benchmark Set's article (2026-008).
Figure 2 is drawn from the format's constants and writes its own data file.
Copyright 2026 Kevin Cross. MIT license."""
import csv
import re
import os

import numpy as np

from style import (BLUE, MUTED, ORANGE, PURPLE, GREEN, TEXT, COMPARISON, COMPARISON_STYLE, DATA, REF,
                   SYSTEM, SYSTEM_ORDER, TIER, TIER_ORDER, TIER_STYLE, num, plt, rows, save)


def fig2_record_kinds():
    """The level of the forcing over the record, from the format's constants (FORMAT_TWR section 1).
    The order of the level stretches and the times of the transients are seeded per problem; the
    ones drawn here are one example and are said to be so."""
    fs, frames, rest, section = 8192, 131072, 512, 129024
    t = np.arange(frames) / fs
    sec0, sec1 = rest / fs, (rest + section) / fs
    ramp = 0.1
    inside = (t >= sec0) & (t < sec1)
    # The 0.1 s cosine ramps at both ends of the section.
    env = np.zeros_like(t)
    env[inside] = 1.0
    up = inside & (t < sec0 + ramp)
    env[up] = 0.5 * (1 - np.cos(np.pi * (t[up] - sec0) / ramp))
    dn = inside & (t > sec1 - ramp)
    env[dn] = 0.5 * (1 - np.cos(np.pi * (sec1 - t[dn]) / ramp))
    # Level kind: eight equal stretches, levels in the listed order, joined in dB by 0.25 s raised cosines.
    levels = [0, -3, -6, -9, -12, -3, -6, -9]
    edges = sec0 + np.arange(9) * (sec1 - sec0) / 8
    db = np.full_like(t, np.nan)
    for i in range(8):
        db[(t >= edges[i]) & (t < edges[i + 1])] = levels[i]
    for i in range(1, 8):
        j = (t >= edges[i] - 0.125) & (t < edges[i] + 0.125)
        w = 0.5 * (1 - np.cos(np.pi * (t[j] - (edges[i] - 0.125)) / 0.25))
        db[j] = levels[i - 1] + (levels[i] - levels[i - 1]) * w
    level = np.where(inside, 10 ** (np.nan_to_num(db) / 20) * env, 0.0)
    # Transient kind: a -12 dB background and eight 40 ms Hann bursts at 4 times the unit rms, at least
    # 1 s apart; the times drawn are evenly spaced as an example.
    bg = 10 ** (-12 / 20) * env
    trans = bg.copy()
    burst_t = sec0 + 1.0 + np.arange(8) * 1.8
    for b in burst_t:
        j = (t >= b) & (t < b + 0.040)
        trans[j] = np.maximum(trans[j], 4.0 * np.sin(np.pi * (t[j] - b) / 0.040) ** 2)
    step = 16
    with open(os.path.join(DATA, 'fig_record_kinds.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['time_s', 'stationary', 'level', 'transient'])
        for k in range(0, frames, step):
            w.writerow([f'{t[k]:.5f}', f'{env[k]:.4f}', f'{level[k]:.4f}', f'{trans[k]:.4f}'])
    fig, axes = plt.subplots(3, 1, figsize=(7.0, 4.6), sharex=True)
    for ax, y, name, color, ls in ((axes[0], env, 'Stationary', BLUE, '-'),
                                   (axes[1], level, 'Changing level', ORANGE, '--'),
                                   (axes[2], trans, 'Transients', PURPLE, '-.')):
        ax.plot(t[::step], y[::step], color=color, ls=ls, lw=1.4)
        ax.set_ylabel('rms level,\nunit = 1', fontsize=8)
        ax.set_title(name, loc='left', fontsize=9, color=TEXT)
        ax.axvspan(0, sec0, color='#eef2f6', lw=0)
        ax.axvspan(sec1, t[-1], color='#eef2f6', lw=0)
    axes[1].set_ylim(0, 1.15)
    for i, lv in enumerate(levels):
        axes[1].text((edges[i] + edges[i + 1]) / 2, 1.03, f'{lv} dB', ha='center', fontsize=7, color=MUTED)
    axes[2].set_ylim(0, 5.2)
    axes[2].text(4.9, 0.45, '-12 dB', fontsize=7, color=MUTED)
    axes[2].text(burst_t[0] + 0.15, 4.4, '40 ms bursts, 4 x unit rms', fontsize=7, color=MUTED)
    axes[0].text(0.01, 0.5, 'rest', fontsize=7, color=MUTED)
    axes[0].text(15.85, 0.5, 'ring-\ndown', fontsize=7, color=MUTED)
    axes[2].set_xlabel('Time, s (131,072 frames at 8,192 Hz)')
    fig.tight_layout()
    save(fig, 'fig2_record_kinds')
    plt.close(fig)


def fig3_unreachable():
    """The unreachable part of the Field references, per problem and record kind: the median over the
    controls, in percent of the control's rms. Only the problems on which a run reached full level carry
    it on the card (846 of 1,140)."""
    data = rows('unreachable.csv')
    tiers = ['linear', 'realistic', 'strong', 'realistic_soft', 'realistic_hard', 'strong_soft', 'strong_hard']
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    rng = np.random.default_rng(0)
    x0 = 0
    ticks, labels = [], []
    for fi, fr in enumerate(SYSTEM_ORDER):
        present = [k for k in tiers if any(r['frame'] == fr and r['kind'] == k for r in data)]
        for k in present:
            y = np.array([num(r['median_pct']) for r in data if r['frame'] == fr and r['kind'] == k])
            color, marker = TIER_STYLE[k]
            ax.scatter(x0 + rng.uniform(-0.28, 0.28, y.size), np.maximum(y, 0.01), s=9, color=color,
                       marker=marker, alpha=0.75, lw=0, label=TIER[k].replace('\n', ' ') if fi in (0, 1) else None)
            ax.plot([x0 - 0.35, x0 + 0.35], [np.median(y)] * 2, color=TEXT, lw=1.6)
            x0 += 1
        ticks.append(x0 - (len(present) + 1) / 2)
        labels.append(SYSTEM[fr] + f'\n({len([r for r in data if r["frame"] == fr])} problem-records)')
        x0 += 0.8
    ax.set_yscale('log')
    ax.set_ylim(0.01, 500)
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel('Unreachable part, median over controls,\npercent of the control rms')
    handles, labs = ax.get_legend_handles_labels()
    seen = {}
    for h, l in zip(handles, labs):
        seen.setdefault(l, h)
    ax.legend(seen.values(), seen.keys(), fontsize=7, ncol=4, loc='upper right', markerscale=1.6)
    ax.grid(axis='x', visible=False)
    fig.tight_layout()
    save(fig, 'fig3_unreachable')
    plt.close(fig)


def fig4_verdicts():
    vc = {r['group']: r for r in rows('verdict_counts.csv')}
    eff = rows('effects.csv')
    fig, (a, b) = plt.subplots(1, 2, figsize=(8.2, 3.6), gridspec_kw=dict(width_ratios=[1.15, 1.25]))
    groups = [('effect', 'Effects of the\nstructure (this article)'), ('level', 'Levels'), ('pair', 'Law differences')]
    parts = [('holds', 'holds', BLUE, ''), ('weaker', 'weaker', ORANGE, '///'),
             ('does_not_hold', 'does not hold', PURPLE, 'xx')]
    for i, (g, label) in enumerate(groups):
        total = int(vc[g]['total'])
        left = 0.0
        for key, name, color, hatch in parts:
            share = 100 * int(vc[g][key]) / total
            a.barh(i, share, left=left, color=color, hatch=hatch, edgecolor='white', lw=0.5,
                   label=name if i == 0 else None)
            if share >= 6:
                a.text(left + share / 2, i, f'{share:.1f}%', ha='center', va='center', fontsize=7,
                       color='white' if key == 'holds' else TEXT)
            left += share
        # Every share written out beside the bar, so the thin segments need neither hue nor hatch.
        a.text(102, i, f'{total:,} claims\nweaker {100 * int(vc[g]["weaker"]) / total:.1f}%\n'
               f'does not hold {100 * int(vc[g]["does_not_hold"]) / total:.1f}%', va='center', fontsize=6.5,
               color=TEXT)
    a.set_yticks(range(3))
    a.set_yticklabels([g[1] for g in groups], fontsize=8)
    a.invert_yaxis()
    a.set_xlim(0, 100)
    a.set_xticks([0, 20, 40, 60, 80, 100])
    a.set_xlabel('Share of the claims, percent')
    a.set_title('(a) The audit, by kind of claim', loc='left', fontsize=9)
    a.legend(fontsize=7, loc='lower center', bbox_to_anchor=(0.6, -0.5), ncol=3)
    a.grid(axis='y', visible=False)
    for key, (color, marker) in COMPARISON_STYLE.items():
        sel = [e for e in eff if (e['kind'], e['against']) == key]
        xs = np.array([num(e['study_median']) for e in sel])
        ys = np.array([num(e['audit_median']) for e in sel])
        q1 = np.array([num(e['study_q1']) for e in sel])
        q3 = np.array([num(e['study_q3']) for e in sel])
        b.errorbar(xs, ys, xerr=[xs - q1, q3 - xs], fmt='none', ecolor=color, alpha=0.25, lw=0.8)
        err = np.array([e['reading'] == 'error_db' for e in sel])
        b.scatter(xs[err], ys[err], color=color, marker=marker, s=22, edgecolor='white', lw=0.4,
                  label=COMPARISON[key], zorder=3)
        # Exposure claims: the same marker, hollow and larger, so the reading never rests on hue.
        b.scatter(xs[~err], ys[~err], facecolor='white', edgecolor=color, marker=marker, s=46, lw=1.6,
                  zorder=3)
    b.scatter([], [], marker='o', color=MUTED, s=22, label='filled: error at the top rung')
    b.scatter([], [], marker='o', facecolor='white', edgecolor=MUTED, lw=1.6, s=46, label='hollow: exposure')
    weak = [e for e in eff if e['verdict'] != 'holds']
    for e in weak:
        b.scatter(num(e['study_median']), num(e['audit_median']), s=110, facecolor='none', edgecolor=TEXT,
                  lw=1.2, zorder=4)
        b.annotate('weaker: audit median\noutside the study quartiles', (num(e['study_median']),
                   num(e['audit_median'])), xytext=(9.8, 3.4), fontsize=7, color=TEXT,
                   arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.8))
    ex = [e for e in eff if e['reading'] == 'exposure_db']
    xe = max(num(e['study_median']) for e in ex)
    ye = max(num(e['audit_median']) for e in ex)
    b.annotate('the 3 exposure claims (hollow)', (xe, ye), xytext=(5.0, 0.5), fontsize=7, color=TEXT,
               arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.8))
    lim = 16
    b.plot([0, lim], [0, lim], color=MUTED, ls=':', lw=1)
    b.text(13.2, 13.8, 'equal', fontsize=7, color=MUTED, rotation=40)
    b.set_xlim(0, lim)
    b.set_ylim(0, 16)
    b.set_xlabel('Study median, dB (bar: study quartiles)')
    b.set_ylabel('Held-back median, dB')
    b.set_title('(b) The 83 effects of the structure', loc='left', fontsize=9)
    b.legend(fontsize=6.5, loc='upper left')
    fig.tight_layout()
    save(fig, 'fig4_claims')
    plt.close(fig)


def fig5_ends():
    # Like for like: every kind on the systems and seeds the variants have (6 x 12 and 6 x 6, seeds 0 to 9).
    data = rows('ends_like_for_like.csv')
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    width = 0.38
    for j, (ref, hatch, edge) in enumerate((('own', '', 'white'), ('field', '///', 'white'))):
        for i, k in enumerate(TIER_ORDER):
            r = next(x for x in data if x['kind'] == k and x['ref'] == ref)
            color, _ = TIER_STYLE[k]
            v = num(r['ends10_pct'])
            ax.bar(i + (j - 0.5) * width, v, width, color=color, hatch=hatch, edgecolor=edge, lw=0.5,
                   alpha=1.0 if ref == 'own' else 0.55)
            ax.text(i + (j - 0.5) * width, v + 0.8, f'{v:.1f}', ha='center', fontsize=6.5, color=TEXT)
    ax.bar(0, 0, color='#9aa6b2', label='Own reference (solid)')
    ax.bar(0, 0, color='#9aa6b2', alpha=0.55, hatch='///', edgecolor='white', label='Field reference (hatched)')
    ax.set_xticks(range(len(TIER_ORDER)))
    ax.set_xticklabels([TIER[k] for k in TIER_ORDER], fontsize=8)
    ax.set_ylabel('Runs whose last full-level play ends\ninside the 10 percent line, percent')
    ax.set_title('6 x 12 and 6 x 6 systems, structures 0 to 9, 300 runs a bar', loc='left', fontsize=8,
                 color=MUTED)
    ax.set_ylim(0, 55)
    ax.legend(fontsize=7, loc='upper center', ncol=2)
    ax.grid(axis='x', visible=False)
    fig.tight_layout()
    save(fig, 'fig5_ends')
    plt.close(fig)


def fig6_law_calls():
    data = [r for r in rows('runs.csv') if r['batch'] in ('study', 'study_a1', 'audit') and r['max_law_call_s']]
    proof = rows('proof_pair_24x12.csv')
    fig, ax = plt.subplots(figsize=(7.2, 4.3))
    batches = [('study', 'Study (jointed tiers)', BLUE, 'o'), ('study_a1', 'Study, Amendment 1 (linear tier)', GREEN, 'D'),
               ('audit', 'Audit (held-back structures)', ORANGE, 's')]
    rng = np.random.default_rng(1)
    for fi, fr in enumerate(SYSTEM_ORDER):
        for bi, (b, label, color, marker) in enumerate(batches):
            y = np.array([float(r['max_law_call_s']) for r in data if r['batch'] == b and r['frame'] == fr])
            x = fi + (bi - 1) * 0.25 + rng.uniform(-0.09, 0.09, y.size)
            ax.scatter(x, y, s=4, color=color, marker=marker, alpha=0.35, lw=0, label=label if fi == 0 else None)
            ax.plot([fi + (bi - 1) * 0.25 - 0.11, fi + (bi - 1) * 0.25 + 0.11], [y.max()] * 2, color=color, lw=1.6)
    over, own = [], []
    for r in proof:
        if r['ident'] == 'ideal_frf' and r['over_budget_s']:
            over += [float(v) for v in r['over_budget_s'].split()]
        if r['ident'] == 'engine':
            own = [float(v) for v in r['over_budget_s'].split()]
            m = re.search(r'took ([\d.]+) ms', r['detail'])
            own.append(float(m[1]) / 1000)  # the third missed call, which ended the run; not in the timing file
    fx = SYSTEM_ORDER.index('24x12') + 0.42
    ax.scatter([fx] * len(over), over, marker='X', s=30, color=PURPLE, edgecolor='white', lw=0.5, zorder=4,
               label='Proof case, 12 x 24, exact model: calls over the budget (two runs)')
    ax.scatter([fx + 0.13] * len(own), own, marker='o', s=26, facecolor='white', edgecolor=TEXT, lw=1.3, zorder=4,
               label="Proof case, engine's own identification: 3 missed in a row, ended as a law fault")
    ax.axhline(4.0, color=TEXT, ls='--', lw=1.1)
    ax.text(4.45, 4.2, '4 s budget a call', fontsize=7, color=TEXT, ha='right')
    ax.set_yscale('log')
    ax.set_ylim(0.03, 15)
    ax.set_xticks(range(len(SYSTEM_ORDER)))
    ax.set_xticklabels([SYSTEM[f] for f in SYSTEM_ORDER])
    ax.set_xlabel('System, shakers x control gauges')
    ax.set_ylabel("Each run's longest law call, s\n(bar: the longest of the batch)")
    leg = ax.legend(fontsize=7, loc='upper center', bbox_to_anchor=(0.5, -0.17), ncol=2)
    for h in leg.legend_handles:
        h.set_alpha(1)
        if hasattr(h, 'set_sizes') and h.get_sizes()[0] < 10:
            h.set_sizes([24])
    ax.grid(axis='x', visible=False)
    fig.tight_layout()
    save(fig, 'fig6_law_calls')
    plt.close(fig)


if __name__ == '__main__':
    fig2_record_kinds()
    fig3_unreachable()
    fig4_verdicts()
    fig5_ends()
    fig6_law_calls()
