"""Draws the article's seven figures from ../data alone, into ../figures. Plotting only; no study is run.
NumPy and Matplotlib only.   python figures.py

Copyright 2026 Kevin Cross. MIT license."""
import csv, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'figures')
os.makedirs(OUT, exist_ok=True)
read = lambda n: list(csv.DictReader(open(os.path.join(HERE, '..', 'data', f'{n}.csv'))))
plt.rcParams.update({'font.size': 10, 'savefig.dpi': 200})
BLUE, RED, GREY = '#0072B2', '#D55E00', '0.55'                 # told apart by marker and dash as well
MODEL = (('box', 'box model, 20 trials'), ('frames', 'frames, 10 structures'))
REG = ('regularized', 's', '-', BLUE, BLUE, 'regularized estimate')
PLAIN = ('plain_inverse', 'o', (0, (2, 1.5)), RED, 'w', 'plain inverse')
CHANGES = read('margin_changes')


def save(fig, name):
    fig.tight_layout(); fig.savefig(f'{OUT}/{name}.png'); plt.close(fig); print(name)


# ---- 1. twelve ways of adding 3 dB, 24 controls and 12 drives
W = [('uniform', 'whole matrix scaled'), ('levels only, cross terms left', 'levels raised, cross terms left'),
     ('levels, cross terms zeroed', 'levels raised, cross terms zeroed'), ('levels, coherence x0.81', 'levels raised, coherence cut'),
     ('levels, coherence raised', 'levels raised, coherence raised'), ('levels, phases moved 10 deg', 'levels raised, phases moved'),
     ('half the gauges', 'half the gauges raised'), ('axis x only', 'x axis only'), ('axis y only', 'y axis only'), ('axis z only', 'z axis only'),
     ('unequal 3,1.5,0, coherence held', '3, 1.5, 0 dB by axis, coherence held'),
     ('unequal 3,1.5,0, cross terms left', '3, 1.5, 0 dB by axis, cross terms left')]
fig, ax = plt.subplots(1, 2, figsize=(11, 6.2), sharey=True)
for a, (m, name) in zip(ax, MODEL):
    T = {(r['drive_estimate'], r['way'], r['statistic']): float(r['median']) for r in CHANGES if r['model'] == m and r['kind'] == 'way'
         and r['setup'] == 'lab_24_controls' and float(r['margin_db']) == 3 and r['quantity'] == 'stress'}
    for (est, mk, ls, col, face, lab), off in ((REG, -.18), (PLAIN, .18)):
        for i, (w, _) in enumerate(W):
            if (est, w, 'med') not in T:
                a.text(-1.2, i + off, 'not run', fontsize=8, va='center', ha='right', color='0.35'); continue
            lo, md, hi = (T[est, w, s] for s in ('p5', 'med', 'p95'))
            a.plot([lo, hi], [i + off] * 2, ls=ls, color=col, lw=2.2)
            a.plot(md, i + off, mk, color=col, mfc=face, mew=1.6, ms=7, label=lab if i == 0 else None)
    a.axvline(3, color='k', ls=':', label='asked, 3 dB'); a.axvline(0, color=GREY, lw=.8); a.set_xlim(-5, 21)
    a.set_title(f'SIMULATED: {name}'); a.set_xlabel('change in rms stress, whole band, dB'); a.legend(loc='lower right', bbox_to_anchor=(1, .16), fontsize=8.5)
ax[0].set_yticks(range(len(W)), [n for _, n in W]); ax[0].invert_yaxis()
save(fig, 'fig_ways')

# ---- 2. one of two controls raised: the closed form and the computed range
D = [{k: float(v) for k, v in r.items()} for r in read('one_of_two_controls')]
fig, a = plt.subplots(figsize=(7.4, 4.8)); g = np.linspace(0, .99, 300)
for m, ls, up, col in ((3.0, '-', 'o', BLUE), (6.0, '--', 's', RED)):
    d = 10 ** (m / 20); t = (d * d + 1 - 2 * d * g) / (1 - g); q = np.sqrt(np.maximum(t * t / 4 - d * d, 0)); r = [x for x in D if x['margin_db'] == m]
    a.plot(g, 10 * np.log10(t / 2 + q), color=col, ls=ls); a.plot(g, 10 * np.log10(t / 2 - q), color=col, ls=ls)
    c = [x['coherence'] for x in r]
    a.plot(c, [x['high_db'] for x in r], up, color=col, ls=ls, lw=0, label=f'{m:g} dB on one of two, largest')
    a.plot(c, [x['low_db'] for x in r], '^' if m == 3 else 'v', color=col, mfc='w', ls=ls, lw=0, label=f'{m:g} dB on one of two, smallest')
a.axhline(0, color=GREY, lw=.8); a.set_ylim(-16, 26); a.set_xlabel('coherence between the two controls'); a.set_ylabel('change in a response, dB')
a.legend(fontsize=8.5, loc='upper left'); a.set_title('SIMULATED: range over every linear response\n(lines: closed form; markers: computed)', fontsize=10)
save(fig, 'fig_one_of_two')

# ---- 3. the annex method's cap, plain inverse
fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.4), sharey=True)
for a, (m, name) in zip(ax, MODEL):
    C = [r for r in CHANGES if r['model'] == m and r['kind'] == 'annex cap' and r['way'] == 'cap' and r['quantity'] == 'stress']
    asked = sorted({float(r['asked_db']) for r in C})
    for setup, mk, ls, col, face, off, lab in (('field_structure', 'o', '-', BLUE, BLUE, -.06, 'reference can be met'),
                                               ('lab_24_controls', 's', '--', RED, 'w', .06, 'laboratory, 24 controls, 12 drives')):
        P = np.array([[next(float(r['median']) for r in C if r['setup'] == setup and float(r['asked_db']) == v and r['statistic'] == s) for s in ('p5', 'med', 'p95')] for v in asked])
        e = a.errorbar(np.array(asked) + off, P[:, 1], yerr=[P[:, 1] - P[:, 0], P[:, 2] - P[:, 1]], marker=mk, ls=ls, color=col, mfc=face, capsize=3, label=lab)
    a.plot([2, 12], [2, 12], 'k:', label='as asked (no cap)'); a.set_xlabel('compression and margin asked, dB')
    a.set_title(f'SIMULATED: {name}', fontsize=10); a.legend(fontsize=8.5, loc='upper left')
ax[0].set_ylabel('change in rms stress, whole band, dB\n(5th, 50th, 95th percentile of points)')
save(fig, 'fig_cap')

# ---- 4. level over the field, without and with 3 dB. Scaling the whole matrix adds exactly 3 dB, so "without" is the row less 3.
F = read('level_over_field'); f5 = lambda m, est, rule: [float(r['stress_p5_db']) for r in F if (r['model'], r['setup'], r['drive_estimate'], r['stated_on']) == (m, 'lab_24_controls', est, rule)]
fig, a = plt.subplots(figsize=(8.2, 4.2)); y = 0; ticks = []
for m, name in (('box', 'box model'), ('frames', 'frames')):
    for est, lab in (('regularized', 'regularized'), ('plain_inverse', 'plain inverse')):
        v = np.array(f5(m, est, 'controls'))
        for d, off, mk, ls, col, face, L in ((3, -.16, 'o', '--', RED, 'w', 'no margin'), (0, .16, 's', '-', BLUE, BLUE, '3 dB on the controls')):
            a.plot([v.min() - d, v.max() - d], [y + off] * 2, ls=ls, color=col, lw=2)
            a.plot(v.mean() - d, y + off, mk, color=col, mfc=face, mew=1.6, ms=8, label=L if y == 0 else None)
        ticks.append(f'{name}, {lab}'); y += 1
a.axvline(3, color='k', ls=':', label='3 dB over the field'); a.axvline(0, color=GREY, lw=.8, label='the field')
a.set_yticks(range(4), ticks); a.invert_yaxis(); a.legend(fontsize=8.5, loc='lower left')
a.set_title('SIMULATED: 24 controls and 12 drives'); a.set_xlabel('rms stress over the field that 95 percent of points reach, whole band, dB')
save(fig, 'fig_over_field')

# ---- 5. where to state the margin
RULES = ['controls', 'interior gauges'] + [f'model stress, {p} percent' for p in (0, 1, 2, 5)]
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6), sharex=True, sharey=True)
for a, (m, name) in zip(ax, MODEL):
    for est, mk, col, face, lab, off in (('plain_inverse', 'o', RED, 'none', 'plain inverse', -.16), ('regularized', 'x', BLUE, BLUE, 'regularized estimate', .16)):
        for i, rule in enumerate(RULES):
            v = f5(m, est, rule); a.plot(v, i + off + np.linspace(-.08, .08, len(v)), mk, color=col, mfc=face, ms=5, ls='none', label=lab if i == 0 else None)
    a.axvline(3, color='k', ls=':', label='asked'); a.set_title(f'SIMULATED: {name}', fontsize=10); a.legend(fontsize=8.5, loc='lower left')
    a.set_xlabel('rms stress over the field that 95 percent of points reach,\nwhole band, dB')
ax[0].set_yticks(range(len(RULES)), ['on the controls', 'on 12 interior gauges', 'on stress, exact model'] + [f'on stress, model {p} percent off' for p in (1, 2, 5)]); ax[0].invert_yaxis()
save(fig, 'fig_where_to_state')

# ---- 6. excess of the damage-weighted sum for N like events (arithmetic)
L = read('like_events'); fig, a = plt.subplots(figsize=(7.4, 4.4))
for b, ls, mk, col in (('4', ':', '^', 'k'), ('7.5', '-', 'o', BLUE), ('9', '--', 's', RED)):
    n, v = np.array([(int(r['events']), float(r['excess_db'])) for r in L if r['exponent'] == b]).T
    a.plot(n, v, ls=ls, marker=mk, color=col, ms=5, label=f'exponent {b}')
    if b == '7.5':
        for k in (2, 10):
            a.annotate(f'{v[k - 1]:.1f} dB', (k, v[k - 1]), (k + .4, v[k - 1] - 1.3), arrowprops=dict(arrowstyle='-', lw=.8))
a.set_xticks([1, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20]); a.set_xlabel('number of like events'); a.grid(alpha=.3); a.legend()
a.set_ylabel('sum over the damage-equivalent level, dB'); a.set_title('ARITHMETIC, not a simulation run: like events, equal time shares', fontsize=10)
save(fig, 'fig_growth')

# ---- 7. the rules compared
R = [('damage_weighted_sum', 'damage-weighted\nsum'), ('per_axis', 'damage\naxis by axis'), ('directional', 'damage over\nall directions'),
     ('one_axis_at_a_time', 'one axis\nat a time'), ('stress_fit_20', 'fit to stress,\n20 points'), ('annex', 'annex average\n(40 missions)')]
C = {(r['structures'], r['family'], r['rule']): [float(r[k]) for k in ('median_db', 'least_db', 'most_db')] for r in read('combination_rules') if r['axes'] == '3' and r['exponent'] == '7.5'}
C.update({(r['structures'], r['family'], 'annex'): [float(r[k]) for k in ('median_db', 'least_db', 'most_db')] for r in read('annex_average')})
fig, a = plt.subplots(figsize=(10.5, 5.4))
for g, (s, f, mk, ls, col, face, lab) in enumerate((('box', 'mixed', 'o', '-', BLUE, BLUE, 'box model, mixed events'), ('box', 'coherent', 'o', '--', BLUE, 'w', 'box model, coherent events'),
        ('frames', 'mixed', 's', '-.', RED, RED, 'frames, mixed events'), ('frames', 'coherent', 's', ':', RED, 'w', 'frames, coherent events'))):
    for i, (c, _) in enumerate(R):
        md, lo, hi = C[s, f, c]; x = i + (g - 1.5) * .18
        a.plot([x, x], [lo, hi], ls=ls, color=col, lw=1.8); a.plot(x, md, mk, color=col, mfc=face, mew=1.6, ms=8, label=lab if i == 0 else None)
a.axhline(0, color='k', lw=1); a.set_xticks(range(len(R)), [n for _, n in R]); a.grid(axis='y', alpha=.3)
a.set_ylabel('error in the stress, dB of equivalent level\n(below zero: under-test)'); a.legend(fontsize=8.5, loc='lower left')
a.set_title('SIMULATED: four events, three axes, exponent 7.5, whole band')
save(fig, 'fig_rules')
