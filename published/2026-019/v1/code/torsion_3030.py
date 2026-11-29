"""The torsion constant of 80/20 Part 3030, computed from its maker's dimensioned profile drawing.

80/20 publishes the profile's area (3.212 in^2) and bending second moments (3.4133 in^4) but no
torsion constant. Its product page carries a dimensioned drawing of the profile, 1100 x 1100 px,
read here as archived on 14 November 2025. This script traces the metal in that drawing and solves
the Saint-Venant torsion problem on the traced section.

1. The outline drawing is read as dark line pixels on a white ground. The section has the symmetry
   of a square, so only its upper-right quadrant is traced, the one whose metal no dimension text
   crosses. The quadrant runs from the section's center lines (column 581, row 573) to past its
   outer edges; the outer edges' line centers lie at columns 217 and 945.5 and rows 210.5 and 937.5,
   so the 3.000 in profile spans 727.75 px.
2. White regions are classified: those that reach the quadrant's top or right edge are outside the
   section (the open T-slots among them); the closed center cavity and the node hole are named by
   seed points (a dimension line crosses each, so each is seeded on both sides of it); every other
   white region larger than 200 px is metal; smaller ones (the insides of dimension lettering) are
   left open. Line pixels and open pixels then take the class of the nearest classified pixel, so
   each outline is split between the regions on its two sides.
3. The Prandtl stress function phi solves div((1/G) grad phi) = -2 on the quadrant, with phi = 0 on
   the outer edges and zero flux across the two center lines, by finite volumes on the pixel grid.
   The metal has G = 1 and the cavity, hole and outside G = 1e-4, so a closed cavity takes a constant
   phi of its own, as a multiply connected section requires. The torsion constant is J = 2 * the
   integral of phi over the whole section, cavities included, times four quadrants.
4. The same solver is checked on a solid 3 in square (exact J = 0.1406 a^4 = 11.39 in^4).
5. The trace is repeated with every metal surface moved in, and out, by one pixel (0.004 in), to show
   how much J depends on it.

    python3 code/torsion_3030.py [drawing.png]     (run from the article folder; writes
                                                    data/al_3030_torsion.csv)

Without an argument the drawing is fetched from the Internet Archive; it is not distributed with the
article. Needs Python 3.9+, NumPy, SciPy and Pillow. Copyright 2026 Kevin Cross. MIT license.
"""
import csv
import io
import os
import sys
import urllib.request

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

DRAWING = ('https://web.archive.org/web/20251114153122im_/'
           'https://8020.net/media/catalog/product/3/0/3030_dimensional.png')
PX_PER_IN = (945.5 - 217.0 + 937.5 - 210.5) / 2 / 3.000     # 242.58 px per inch
COL0, ROW1 = 581, 573           # first column and last row of the upper-right quadrant
TOP, RIGHT = 195, 960           # the quadrant's outer edges, outside the section
# Seed points (column, row) of the closed voids, on each side of the dimension line that crosses each.
VOID_SEEDS = [(600, 520), (650, 560),        # center cavity, either side of the 1.475 dimension line
              (745, 388), (785, 388)]        # node hole, either side of the 1.500 extension line
SMALL = 200                     # px: white regions smaller than this are not classified
G_VOID = 1e-4
PUBLISHED = dict(A=3.212, Ix=3.4133)


def load(path=None):
    if path:
        raw = open(path, 'rb').read()
    else:
        req = urllib.request.Request(DRAWING, headers={'User-Agent': 'python-urllib'})
        raw = urllib.request.urlopen(req, timeout=120).read()
    rgba = np.asarray(Image.open(io.BytesIO(raw)).convert('RGBA')).astype(float)
    alpha = rgba[..., 3] / 255
    grey = rgba[..., :3].mean(axis=-1) * alpha + 255 * (1 - alpha)
    return grey < 128                                  # True on line pixels


def classify(lines):
    """Metal mask of the upper-right quadrant (rows from the outer edge down to the center line)."""
    q = lines[TOP:ROW1 + 1, COL0:RIGHT + 1]
    white = ~q
    lab, n = ndimage.label(white)
    cls = np.full(q.shape, -1)                         # -1 open, 0 outside or void, 1 metal
    outside = set(np.unique(lab[0, :])) | set(np.unique(lab[:, -1]))
    voids = set()
    for c, r in VOID_SEEDS:
        k = lab[r - TOP, c - COL0]
        if k == 0:
            raise ValueError(f'void seed {(c, r)} is on a line pixel')
        voids.add(k)
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(n + 1))
    for k in range(1, n + 1):
        if k in outside or k in voids:
            cls[lab == k] = 0
        elif sizes[k] >= SMALL:
            cls[lab == k] = 1
    _, (ri, ci) = ndimage.distance_transform_edt(cls < 0, return_indices=True)
    return cls[ri, ci] == 1


def solve(metal, h):
    """Saint-Venant torsion of a quadrant: J of the whole section, in^4, for pixel size h in."""
    ny, nx = metal.shape
    k = np.where(metal, 1.0, 1.0 / G_VOID)             # 1/G
    idx = np.arange(ny * nx).reshape(ny, nx)
    rows, cols, vals = [], [], []
    diag = np.zeros((ny, nx))

    def link(a, b, ka, kb):
        kf = 2 * ka * kb / (ka + kb)
        rows.extend([a.ravel(), b.ravel(), a.ravel(), b.ravel()])
        cols.extend([b.ravel(), a.ravel(), a.ravel(), b.ravel()])
        vals.extend([-kf.ravel(), -kf.ravel(), kf.ravel(), kf.ravel()])

    link(idx[:, :-1], idx[:, 1:], k[:, :-1], k[:, 1:])            # interior faces
    link(idx[:-1, :], idx[1:, :], k[:-1, :], k[1:, :])
    diag[0, :] += 2 * k[0, :]                                    # phi = 0 on the top edge
    diag[:, -1] += 2 * k[:, -1]                                  # and on the right edge
    rows.append(idx.ravel()); cols.append(idx.ravel()); vals.append(diag.ravel())
    a = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                   shape=(ny * nx, ny * nx)).tocsr()
    phi = spsolve(a, np.full(ny * nx, 2.0 * h * h))
    return 4 * 2 * phi.sum() * h * h


def props(metal, h):
    """Area and Ix of the whole section from its quadrant (x from the left edge, y from the bottom)."""
    ny, nx = metal.shape
    y = (ny - np.arange(ny) - 0.5)[:, None] * h
    area = 4 * metal.sum() * h * h
    ix = 4 * (metal * y ** 2).sum() * h * h
    return area, ix


def check_square():
    """The solver on a solid 3 in square at the same pixel size: J against 0.1406 a^4."""
    h = 1 / PX_PER_IN
    n = int(round(1.5 / h))
    metal = np.zeros((n + 10, n + 10), bool)
    metal[10:, :n] = True
    return solve(metal, h), 0.140577 * 3.0 ** 4


def main():
    lines = load(sys.argv[1] if len(sys.argv) > 1 else None)
    h = 1 / PX_PER_IN
    traced = classify(lines)
    cross = ndimage.generate_binary_structure(2, 1)
    masks = [('traced', traced),
             ('surfaces 1 px in', ndimage.binary_erosion(traced, cross, border_value=1)),
             ('surfaces 1 px out', ndimage.binary_dilation(traced, cross))]
    rows = []
    for name, m in masks:
        area, ix = props(m, h)
        j = solve(m, h)
        rows.append([name, f'{area:.4f}', f'{ix:.4f}', f'{j:.4f}'])
        print(f'{name:18s} A {area:.3f} in^2  Ix {ix:.3f} in^4  J {j:.3f} in^4')
    js, jx = check_square()
    rows.append(['check: solid 3 in square', f'{9.0:.4f}', f'{3.0 ** 4 / 12:.4f}', f'{js:.4f}'])
    rows.append(['check: exact for the square', '', '', f'{jx:.4f}'])
    rows.append(['published (80/20)', f"{PUBLISHED['A']:.4f}", f"{PUBLISHED['Ix']:.4f}", ''])
    print(f'check: solid square J {js:.3f} against exact {jx:.3f}')
    os.makedirs('data', exist_ok=True)
    with open(os.path.join('data', 'al_3030_torsion.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['case', 'area_in2', 'Ix_in4', 'J_in4'])
        w.writerows(rows)
    print('wrote data/al_3030_torsion.csv', len(rows), 'rows')
    return traced


if __name__ == '__main__':
    main()
