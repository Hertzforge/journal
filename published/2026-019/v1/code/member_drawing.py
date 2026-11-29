"""Draws figures/member.png: (a) a sketch of a twelve-shaker test frame of the kind the members
belong to, rendered in 3-D by frame_sketch_3d.py, (b) the member as modeled, clamped at both ends and driven at mid-span, and (c) its
cross-section full of dry sand. A drawing, not data: nothing here is computed.

    python3 code/member_drawing.py          (run from the article folder; needs matplotlib and pyvista)

Copyright 2026 Kevin Cross. MIT license.
"""
import os

import numpy as np

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch  # noqa: E402

BLUE, ORANGE, GREEN, YELLOW = '#2a78d6', '#eb6834', '#1baf7a', '#eda100'
STEEL, STEEL_DARK, TEXT, MUTED = '#a9b6c6', '#56657a', '#10161d', '#566372'
SAND = '#e3c27a'
SHOT = '#7d8796'


def frame_sketch(ax):
    """Panel (a): the rendered twelve-shaker frame (frame_sketch_3d.py), cropped, with labels."""
    import tempfile
    import frame_sketch_3d
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'frame.png')
        marks = frame_sketch_3d.render(path)
        img = plt.imread(path)[:, :, :3]
    h, w = img.shape[:2]
    ink = np.where(img.min(axis=2) < 0.97)
    pad = 20
    r0, r1 = max(ink[0].min() - pad, 0), min(ink[0].max() + pad, h)
    c0, c1 = max(ink[1].min() - pad, 0), min(ink[1].max() + pad, w)
    img = img[r0:r1, c0:c1]
    ax.imshow(img, extent=(0, c1 - c0, 0, r1 - r0), interpolation='lanczos')

    def at(key):                    # a model point, in the cropped image's pixel coordinates
        fx, fy = marks[key]
        return fx * w - c0, fy * h - (h - r1)

    W, H = c1 - c0, r1 - r0
    arrow = dict(arrowstyle='-', color=TEXT, lw=0.7, shrinkA=1, shrinkB=1)
    # (model point, text, text position as fractions of the cropped image, alignment)
    labels = [('table', 'fixture table', (0.50, 1.09), 'center'),
              ('rod', 'drive rods', (0.84, 1.09), 'center'),
              ('xy_shaker', 'eight horizontal shakers on the upper\nring, opposed pairs in X and Y',
               (0.06, 1.09), 'center'),
              ('member', 'one frame member,\nthe part studied', (-0.02, 0.58), 'right'),
              ('z_shaker', 'four vertical (Z) shakers,\nunder the table', (1.02, 0.56), 'left'),
              ('ghost', 'near members drawn\nsee-through', (1.02, 0.30), 'left')]
    for key, text, (fx, fy), ha in labels:
        ax.annotate(text, xy=at(key), xytext=(fx * W, fy * H), fontsize=10, color=TEXT, ha=ha,
                    va='center', arrowprops=arrow, annotation_clip=False)
    for k in 'xyz':
        x, y = at('triad_' + k)
        ax.text(x, y, k.upper(), fontsize=10, color=MUTED, ha='center', va='center')
    ax.set_xlim(-0.36 * W, 1.40 * W)
    ax.set_ylim(-0.02 * H, 1.15 * H)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.figure.text(0.005, 0.925, '(a) A twelve-shaker frame (sketch)', fontsize=11.5, color=TEXT)


def member_model(ax):
    ax.add_patch(Rectangle((0, -3), 60, 6, fc=STEEL, ec='#2b2b2b', lw=0.8))
    ax.add_patch(Rectangle((0, -3 + 0.23), 60, 6 - 0.46, fc=SAND, ec='none', hatch='....'))
    for x0 in (-3, 60):
        ax.add_patch(Rectangle((x0, -8), 3, 16, fc='white', ec='#2b2b2b', lw=0.8, hatch='////'))
    ax.add_patch(FancyArrowPatch((30, 12), (30, 3.3), arrowstyle='-|>', mutation_scale=12, color=ORANGE, lw=1.6))
    ax.text(31.2, 9.5, 'force or drive\nat mid-span', fontsize=10.5, color=TEXT, va='center')
    ax.annotate('', xy=(0, -11), xytext=(60, -11), arrowprops=dict(arrowstyle='<->', color=MUTED, lw=0.8))
    ax.text(30, -13.2, 'L = 60 in, clamped at both ends', fontsize=10.5, color=TEXT, ha='center', va='top')
    ax.text(30, 0.0, 'dry sand or steel shot, when filled', fontsize=10, color=TEXT, ha='center',
            va='center')
    ax.set_aspect('equal')
    ax.set_xlim(-5, 65)
    ax.set_ylim(-18, 15)
    ax.axis('off')
    ax.set_title('(b) The member as modeled', loc='left', fontsize=11.5, color=TEXT)


def cross_section(ax):
    t = 0.2325
    ax.add_patch(FancyBboxPatch((-3 + 2 * t, -3 + 2 * t), 6 - 4 * t, 6 - 4 * t,
                                boxstyle=f'round,pad={2 * t}', fc=STEEL, ec='#2b2b2b', lw=0.8))
    ax.add_patch(FancyBboxPatch((-3 + 2 * t, -3 + 2 * t), 6 - 4 * t, 6 - 4 * t,
                                boxstyle=f'round,pad={t}', fc='white', ec='#2b2b2b', lw=0.6))
    ax.add_patch(FancyBboxPatch((-3 + 2 * t, -3 + 2 * t), 6 - 4 * t, 6 - 4 * t,
                                boxstyle=f'round,pad={t - 0.02}', fc=SAND, ec='none', hatch='....'))
    ax.text(0, -0.2, 'dry sand,\nfull', fontsize=10.5, ha='center', va='center', color=TEXT)
    ax.annotate('', xy=(-3, 3.7), xytext=(3, 3.7), arrowprops=dict(arrowstyle='<->', color=MUTED, lw=0.8))
    ax.text(0, 3.95, '6 in', fontsize=10.5, ha='center', color=TEXT)
    ax.annotate('wall 1/4 in nominal\n(0.233 in design)', xy=(3 - t / 2, 1.5), xytext=(3.4, 2.6), fontsize=9.5,
                color=TEXT, arrowprops=dict(arrowstyle='->', color=TEXT, lw=0.7))
    ax.set_aspect('equal')
    ax.set_xlim(-3.6, 8.6)
    ax.set_ylim(-3.6, 4.8)
    ax.axis('off')
    ax.set_title('(c) Cross-section, HSS 6x6x1/4', loc='left', fontsize=11.5, color=TEXT)


def main():
    plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans']})
    fig = plt.figure(figsize=(10.5, 4.8))
    frame_sketch(fig.add_axes([0.015, 0.0, 0.60, 0.95]))
    member_model(fig.add_axes([0.61, 0.50, 0.38, 0.40]))
    cross_section(fig.add_axes([0.64, 0.02, 0.32, 0.42]))
    os.makedirs('figures', exist_ok=True)
    fig.savefig('figures/member.png', dpi=200, facecolor='white')
    print('wrote figures/member.png')


if __name__ == '__main__':
    main()
