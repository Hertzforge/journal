"""Draw the article's three figures from data/ (written by primer_numbers.py). Every series is told
apart by line style and marker as well as color, and every box kind by its outline and hatch.
Copyright 2026 Kevin Cross. MIT license."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from style import BLUE, MUTED, ORANGE, PURPLE, TEXT, num, rows, save


def fig1():
    """The run as the controller orders it: a top row before test level, a bottom row that loops."""
    steps = rows('fig1_run.csv')
    top, loop = steps[:5], steps[5:]
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.15, 4.4)
    ax.axis('off')
    w, h = 1.78, 1.05

    def box(x, y, s):
        style = {'controller': dict(ls='-', hatch=None, fc='white', ec=TEXT),
                 'law': dict(ls='--', hatch=None, fc='white', ec=BLUE),
                 'guard': dict(ls='-', hatch='////', fc='white', ec=ORANGE)}[s['kind']]
        p = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.02,rounding_size=0.08',
                           lw=1.4, ls=style['ls'], fc=style['fc'], ec=style['ec'], hatch=style['hatch'])
        ax.add_patch(p)
        label = s['label'].replace(': ', ':\n').replace(', then', ',\nthen')
        words, lines, cur = label.split(' '), [], ''
        for wd in words:
            if '\n' in wd:
                a, b = wd.split('\n')
                lines.append((cur + ' ' + a).strip())
                cur = b
            elif len(cur) + len(wd) > 13:
                lines.append(cur)
                cur = wd
            else:
                cur = (cur + ' ' + wd).strip()
        lines.append(cur)
        ax.text(x, y, '\n'.join(lines), ha='center', va='center', fontsize=6.3, color=TEXT,
                bbox=dict(boxstyle='round,pad=0.35', fc='white', ec='none'))

    def arrow(a, b, **kw):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=9, lw=1.0, color=MUTED,
                                     **kw))

    xs = [1.0 + 2.0 * i for i in range(5)]
    for x, s in zip(xs, top):
        box(x, 3.4, s)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        arrow((x0 + w / 2, 3.4), (x1 - w / 2, 3.4))
    for x, s in zip(xs, loop):
        box(x, 1.25, s)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        arrow((x0 + w / 2, 1.25), (x1 - w / 2, 1.25))
    arrow((xs[-1], 3.4 - h / 2), (xs[0] + 0.2, 1.25 + h / 2), connectionstyle='arc3,rad=0.0')
    # The loop back: down from the last box, left along y_loop, up into the first box. The label sits
    # directly under the horizontal run, so it reads as that arrow's label.
    y_loop = 0.3
    ax.plot([xs[-1], xs[-1], xs[0]], [1.25 - h / 2, y_loop, y_loop], color=MUTED, lw=1.0)
    arrow((xs[0], y_loop), (xs[0], 1.25 - h / 2))
    ax.text(5.0, y_loop - 0.08, 'play again; or leave the rung for the next, up to full level and its '
            'repeats; or end (diverged, held, stopped)', ha='center', va='top', fontsize=6.6,
            color=MUTED)
    ax.text(0.1, 4.25, 'Before test level (once)', fontsize=7.5, color=TEXT, weight='bold')
    ax.text(0.1, 2.12, 'Each play of each rung of the ladder', fontsize=7.5, color=TEXT, weight='bold')
    handles = [FancyBboxPatch((0, 0), 1, 1, fc='white', ec=TEXT, lw=1.4, label="the controller's step"),
               FancyBboxPatch((0, 0), 1, 1, fc='white', ec=BLUE, ls='--', lw=1.4, label="the law's step"),
               FancyBboxPatch((0, 0), 1, 1, fc='white', ec=ORANGE, hatch='////', lw=1.4, label='a guard')]
    ax.legend(handles=handles, loc='lower right', bbox_to_anchor=(1.0, 0.97), ncol=3, fontsize=7,
              handlelength=1.6)
    save(fig, 'fig1_run')
    plt.close(fig)


def fig2():
    """Plays for a tenfold fall, each law on its own axis: (a) matrix against s over the band's largest
    weighted singular value; (b) gradient against s over its own line's largest. The axes are not the
    same quantity, so the panels share no x axis."""
    d = rows('fig2_rate.csv')
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4))
    panels = [(axes[0], 's_over_s_band', '(a) `matrix`',
               'singular value over the band\'s largest, $s/s_{band}$',
               [('matrix_shipped', '`matrix`, shipped: gain 0.25, floor 0.01', BLUE, '-', 'o'),
                ('matrix_lawmath', '`matrix`, law mathematics: gain 0.5, floor 0.05', ORANGE, '--',
                 's')]),
              (axes[1], 's_over_s_line', '(b) `gradient`',
               'singular value over its line\'s largest, $s/s_{line}$',
               [('gradient', '`gradient`, gain 0.5', PURPLE, ':', '^')])]
    for ax, axis, title, xlabel, series in panels:
        for key, label, color, ls, mk in series:
            pts = sorted((num(r['s_ratio']), num(r['plays'])) for r in d
                         if r['law'] == key and r['axis'] == axis)
            ax.plot([p[0] for p in pts], [p[1] for p in pts], ls=ls, marker=mk, color=color, lw=1.5,
                    ms=5, label=label.replace('`', ''))
        ax.set_xscale('log')
        ax.set_yscale('log')
        ax.set_xlabel(xlabel, fontsize=8)
        ax.set_title(title.replace('`', ''), fontsize=8.5, loc='left')
        ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=1, fontsize=7)
    for ax in axes:  # each panel stands alone: its own scale, its own label
        ax.set_ylabel('plays for a tenfold fall')
    save(fig, 'fig2_rate')
    plt.close(fig)


def fig3():
    d = rows('fig3_tempered.csv')
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2), sharey=False)
    panels = [(axes[0], 'a', '(a) phase error of 100 degrees'),
              (axes[1], 'b', '(b) size 8 at 70 degrees')]
    for ax, p, title in panels:
        for key, label, color, ls, mk in (
                ('fixed', 'fixed gain 0.25', ORANGE, '-', 'o'),
                ('tempered_no_step_back', '`tempered`, no step back', PURPLE, '--', 's'),
                ('tempered', '`tempered`', BLUE, ':', '^')):
            if f'{p}_{key}' not in d[0]:
                continue
            pts = [(int(r['step']), num(r[f'{p}_{key}'])) for r in d if r[f'{p}_{key}'] != '']
            ax.plot([q[0] for q in pts], [q[1] for q in pts], ls=ls, marker=mk, markevery=10, ms=4,
                    color=color, lw=1.4, label=label.replace('`', ''))
        ax.set_yscale('log')
        ax.set_xlabel('step of the walk')
        ax.set_title(title, fontsize=8.5, loc='left')
        ax.set_xlim(0, 120)
    axes[0].set_ylabel('error, relative to the start')
    axes[1].set_ylim(1e-1, 1e4)
    axes[0].legend(loc='upper left', fontsize=7)
    save(fig, 'fig3_tempered')
    plt.close(fig)


if __name__ == '__main__':
    fig1()
    fig2()
    fig3()
