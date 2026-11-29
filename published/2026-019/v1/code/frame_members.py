"""The models behind every number and figure in the article, and the script that writes data/.

A 60 in (5 ft) frame member, clamped at both ends, loaded or driven at mid-span. Steel tube
sections are built from their nominal sizes with the design wall thickness (0.93 of nominal) and
rounded corners (outside radius twice the design wall), the convention of published HSS property
tables. Bending is computed two ways: the Euler-Bernoulli closed forms, and a Timoshenko
finite-element model that adds shear deformation and rotary inertia. Torsion is St. Venant's,
clamped at both ends. Fills are added as mass (and, where bonded, as stiffness). Damping is
computed by the mass-weighted composite rule for fills that move with the wall (the loss factor of
dry sand, 0.06 to 0.12, is from Cremer and Heckl's table of building materials), by the
stiffness-weighted rule for bonded grout, and by the strain-energy method for linings on the inner
wall (the bituminous sheet's modulus is solved from a maker's Oberst test). Every section and every
fill is scored by one measure: the mid-span driving-point inertance of the finite-element model over
10 to 4,000 Hz, its peak and its band average (function response), with the 300,000 lbf/in mid-span
stiffness as a pass or fail gate. The chosen member is HSS 6x6x1/4 (CHOSEN). The torsion constant of
the aluminum extrusion is read from data/al_3030_torsion.csv, written by torsion_3030.py.

Every value marked ASSUMED below rests on no measurement and no cited source.

    python3 code/torsion_3030.py           (run from the article folder; writes data/al_3030_torsion.csv)
    python3 code/frame_members.py          (then this; writes the other data/*.csv)

Needs Python 3.9+ and NumPy. Copyright 2026 Kevin Cross. MIT license.
"""
import csv
import math
import os

import numpy as np

# --------------------------------------------------------------------------------------------
# Units: inch, pound-force, second. Mass is weight / g (lbf s^2 / in).
# --------------------------------------------------------------------------------------------
L = 60.0                      # member length, in (5 ft)
G_ACC = 386.1                 # in/s^2
LOAD = 300.0                  # lbf, the stiffness requirement's load
K_GATE = 300_000.0            # lbf/in: deflection no more than 0.001 in under 300 lbf

E_STEEL = 29.0e6              # psi
NU_STEEL = 0.30
G_STEEL = 11.2e6              # psi
RHO_STEEL = 0.2833            # lbf/in^3 (490 lb/ft^3)
ETA_STEEL = 0.0005            # loss factor of the steel itself (Q = 2000), joints excluded. Cremer and
                              # Heckl tabulate 0.2e-4 to 3e-4 for steel; 0.0005 is at the damped end of that range
ETA_JOINT = 0.01              # loss factor added by the bolted joints at the member's two ends, in every
                              # case, bare or filled (damping ratio 0.5 percent). A representative value
                              # inside the range measured on a bolted steel beam: damping ratio 0.11 to
                              # 0.26 percent with the bolts torqued, up to 1.2 percent loose, 2.5 to 10
                              # times the same beam without joints (Deaner, Allen, Starr and Segalman 2013,
                              # Table 3). A design table for whole metal structures with joints gives 3 to
                              # 7 percent (Adams and Askenazi 1999, via Irvine 2010, Table 3). Welded box
                              # beams with no bolts measured 0.0007 to 0.001 (Sattinger 1991).
T_DESIGN = 0.93               # design wall / nominal wall, ASTM A500 tube

# 80/20 Part 3030, maker's product page: Ix = Iy = 3.4133 in^4, area 3.212 in^2,
# 0.3132 lb/in, E = 10,000,000 psi, alloy 6063-T6. No torsion constant is published; it is computed
# from the maker's profile drawing by torsion_3030.py, which writes data/al_3030_torsion.csv.
AL_E = 10.0e6
AL_G = AL_E / (2 * (1 + 0.33))
AL_I = 3.4133
AL_A = 3.212
AL_W = 0.3132                 # lbf/in
AL_J_RATIO = 128.4 / 187.7    # It / Ix of another maker's closed-core T-slot profile (80 mm square),
                              # for comparison only
ETA_AL = 0.001                # ASSUMED (Q = 1000) for the extrusion; Cremer and Heckl give about 1e-4 for
                              # aluminum's flexural loss factor

# The bituminous sheet. Kinetics Noise Control publishes an Oberst test of its KDD-3642 bitumen sound
# deadener, 0.060 in thick on a 0.032 in steel bar: a combined loss factor of 0.194 at 200 Hz and
# 68 F. One measured value cannot separate the sheet's modulus from its own loss factor, so the sheet
# modulus is solved for each of three sheet loss factors (the Oberst bar is scored by the same
# strain-energy rule as the tube, which for a free layer is Oberst's equation).
OBERST_STEEL_IN = 0.032
OBERST_SHEET_IN = 0.060
OBERST_ETA = 0.194
BITUMEN_ETAS = (0.4, 0.6, 1.0)  # the sheet's own loss factor; 0.4 is the case carried into the
                                # tables and the inertance (the most damped of the three)
BITUMEN_ETA_SCREEN = 0.25       # the sheet loss factor of the original screening, with its 0.5 rule
# Asphalt in Cremer and Heckl's table of building materials (via Irvine 2010, Table 7):
# modulus 7.7e10, 12e10 and 21e10 dyn/cm^2 (1 dyn/cm^2 = 1.4504e-5 psi) with loss factors 0.38, 0.21
# and 0.055.
ASPHALT_CH = ((7.7e10 * 1.4504e-5, 0.38), (12e10 * 1.4504e-5, 0.21), (21e10 * 1.4504e-5, 0.055))

# Measured sand-layer beams (Kurtze 1964, as reproduced in Lazan 1968, p. 250): aluminum beams with
# loose sand at 50 and 100 percent of the beam's weight, 1,000 to 4,000 Hz. Bare beam 0.002; with sand
# 0.08 to 0.2 at 50 percent and 0.2 to 0.9 at 100 percent.
KURTZE_ETA_BEAM = 0.002
KURTZE = ((0.5, 0.08, 0.2), (1.0, 0.2, 0.9))

SAND_RHO_PCF = 100.0          # bulk density of dry sand, lb/ft^3 (Cremer and Heckl: 1.5 g/cm^3 = 94 lb/ft^3;
                              # a 50 lb bag of washed, dried play sand is sold as about 1/2 ft^3, 100 lb/ft^3)
ETA_SAND = 0.075              # loss factor of dry sand; Cremer and Heckl tabulate 0.06 to 0.12
ETA_SAND_RANGE = (0.06, 0.12)

# Steel shot. Loss factor: "Iron particles. Grain size 3 to 15 mm. eta = 0.09 to 0.14" (Kurtze 1964, in
# Lee 1966, AFML-TR-66-169, and Lazan 1968, p. 250, the same list that gives dry sand 0.06 to 0.12);
# the middle of the range is used. Bulk density: cast steel shot as poured 274.2 lb/ft^3 and shaken
# 288.5 lb/ft^3 (Waelchli, The Shot Peener, 2023); the as-poured value is used.
ETA_SHOT = 0.115
ETA_SHOT_RANGE = (0.09, 0.14)
SHOT_RHO_PCF = 274.2

# EPDM rubber. Loss factor: tan delta 0.114 to 0.210 at 200 Hz, 60 and 120 C, across fourteen EPDM
# damper compounds (US 2016/0177076 A1, Table 3); rubber in general, viscous damping ratio about 0.05,
# a loss factor of about 0.10 (Adams and Askenazi 1999, in Irvine 2010, Table 3). The middle of the
# range is used. Density 70 lb/ft^3 is ASSUMED.
ETA_EPDM = 0.15
ETA_EPDM_RANGE = (0.10, 0.21)

# Prices, 2026, $ per lb of fill. Read 27 November 2026 (the article's references sand2026, runyon2026, rubbercal2026):
# sand $8.99 per 50 lb bag of play sand (retail listings); steel shot $63.00 per 50 lb bag of Ervin cast
# steel shot, S-330 offered (Runyon Surface Prep); EPDM $9.69 for a 1/4 x 12 x 12 in 60A sheet
# (Rubber-Cal, retail listing), 1.46 lb at 70 lb/ft^3. Every other price is ASSUMED.
PRICE_SAND = 8.99 / 50
PRICE_SHOT = 63.00 / 50
PRICE_EPDM = 9.69 / (0.25 * 12 * 12 * 70.0 / 1728)

# The response metric: mid-span driving-point inertance (acceleration per unit force at the point
# driven) over the test band, computed exactly by modal superposition of the finite-element model.
BAND = (10.0, 4000.0)
BAND_POINTS = 50001           # log-spaced points for the band average (checked against 800,001: same to 5 digits)

# --------------------------------------------------------------------------------------------
# Section catalog: the sizes of the original survey (144 sections).
# --------------------------------------------------------------------------------------------
HSS_SQ = [(2.0, [0.125, 0.1875, 0.25]), (2.5, [0.125, 0.1875, 0.25]),
          (3.0, [0.125, 0.1875, 0.25, 0.3125, 0.375]), (3.5, [0.125, 0.1875, 0.25, 0.3125, 0.375]),
          (4.0, [0.125, 0.1875, 0.25, 0.3125, 0.375, 0.5]), (4.5, [0.1875, 0.25, 0.3125, 0.375, 0.5]),
          (5.0, [0.1875, 0.25, 0.3125, 0.375, 0.5, 0.625]), (5.5, [0.1875, 0.25, 0.3125, 0.375, 0.5]),
          (6.0, [0.1875, 0.25, 0.3125, 0.375, 0.5, 0.625])]
HSS_RECT = [((6, 4), [0.125, 0.1875, 0.25, 0.3125, 0.375, 0.5, 0.625]),
            ((6, 3), [0.1875, 0.25, 0.3125, 0.375, 0.5]), ((6, 2), [0.1875, 0.25, 0.3125, 0.375]),
            ((5, 4), [0.125, 0.1875, 0.25, 0.3125, 0.375, 0.5]),
            ((5, 3), [0.125, 0.1875, 0.25, 0.3125, 0.375, 0.5]), ((5, 2), [0.1875, 0.25, 0.3125, 0.375]),
            ((4, 3), [0.125, 0.1875, 0.25, 0.3125, 0.375]), ((4, 2), [0.125, 0.1875, 0.25, 0.3125]),
            ((3, 2), [0.125, 0.1875, 0.25, 0.3125])]
HSS_RND = [(2.375, [0.125, 0.1875, 0.25]), (2.875, [0.125, 0.1875, 0.25, 0.3125]),
           (3.5, [0.125, 0.1875, 0.25, 0.3125, 0.375]), (4.0, [0.125, 0.1875, 0.25, 0.3125, 0.375]),
           (4.5, [0.1875, 0.25, 0.3125, 0.375, 0.5]), (5.0, [0.1875, 0.25, 0.3125, 0.375, 0.5]),
           (5.563, [0.1875, 0.25, 0.3125, 0.375, 0.5]), (6.0, [0.1875, 0.25, 0.3125, 0.375, 0.5])]
# Open sections, tabulated values (A in^2, Ix, Iy, J in^4, weight lb/ft)
OPEN = [('W4x13', 3.83, 11.3, 3.86, 0.307, 13.0), ('W5x16', 4.68, 21.3, 7.51, 0.301, 16.0),
        ('W5x19', 5.54, 26.2, 9.13, 0.514, 19.0), ('W6x8.5', 2.52, 14.9, 1.99, 0.0391, 8.5),
        ('W6x9', 2.68, 16.4, 2.19, 0.0513, 9.0), ('W6x12', 3.55, 22.1, 2.99, 0.0903, 12.0),
        ('W6x15', 4.43, 29.1, 9.32, 0.103, 15.0), ('W6x16', 4.74, 32.1, 4.43, 0.223, 16.0),
        ('W6x20', 5.87, 41.4, 13.3, 0.228, 20.0), ('W6x25', 7.34, 53.4, 17.1, 0.461, 25.0),
        ('S3x5.7', 1.67, 2.52, 0.455, 0.0390, 5.7), ('S3x7.5', 2.21, 2.93, 0.586, 0.0871, 7.5),
        ('S4x7.7', 2.26, 6.08, 0.764, 0.0581, 7.7), ('S4x9.5', 2.79, 6.79, 0.903, 0.107, 9.5),
        ('S5x10', 2.94, 12.3, 1.22, 0.0825, 10.0), ('S5x14.75', 4.34, 15.2, 1.67, 0.248, 14.75),
        ('S6x12.5', 3.67, 22.1, 1.82, 0.108, 12.5), ('S6x17.25', 5.07, 26.3, 2.31, 0.255, 17.25)]

# The chosen member: depth, width, nominal wall (in). Ranked first on the peak response full of steel
# shot, the recommended fill, among the closed sections that pass the stiffness requirement.
CHOSEN = (6.0, 6.0, 0.25)
CHOSEN_NAME = 'HSS 6x6x1/4'

FRACTION = {0.125: '1/8', 0.1875: '3/16', 0.25: '1/4', 0.3125: '5/16', 0.375: '3/8', 0.5: '1/2',
            0.625: '5/8'}


def _rounded_rect(b, h, r, n=24):
    """Vertices of a b x h rectangle (centered) with corner radius r, counterclockwise."""
    pts = []
    for cx, cy, a0 in ((b / 2 - r, h / 2 - r, 0.0), (-b / 2 + r, h / 2 - r, 90.0),
                       (-b / 2 + r, -h / 2 + r, 180.0), (b / 2 - r, -h / 2 + r, 270.0)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _poly_props(pts):
    """Area and second moments (about the centroid axes, x horizontal) of a closed polygon."""
    a = ix = iy = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        c = x0 * y1 - x1 * y0
        a += c
        ix += c * (y0 * y0 + y0 * y1 + y1 * y1)
        iy += c * (x0 * x0 + x0 * x1 + x1 * x1)
    return a / 2, ix / 12, iy / 12


def rect_tube(depth, width, t_nom):
    """Rectangular or square tube, depth vertical. Design wall, rounded corners."""
    t = T_DESIGN * t_nom
    ro, ri = 2 * t, t
    a_o, ix_o, iy_o = _poly_props(_rounded_rect(width, depth, ro))
    a_i, ix_i, iy_i = _poly_props(_rounded_rect(width - 2 * t, depth - 2 * t, ri))
    rm = ro - t / 2
    am = (width - t) * (depth - t) - (4 - math.pi) * rm ** 2
    perim = 2 * (width - t) + 2 * (depth - t) - (8 - 2 * math.pi) * rm
    return {'t': t, 'A': a_o - a_i, 'Ix': ix_o - ix_i, 'Iy': iy_o - iy_i,
            'J': 4 * am ** 2 * t / perim,
            'As_x': 2 * t * (depth - t), 'As_y': 2 * t * (width - t),   # web shear areas
            'cavity_A': a_i, 'cavity_Ix': ix_i, 'cavity_Iy': iy_i,
            'inner_b': width - 2 * t, 'inner_h': depth - 2 * t}


def round_tube(od, t_nom):
    t = T_DESIGN * t_nom
    di = od - 2 * t
    i = math.pi / 64 * (od ** 4 - di ** 4)
    area = math.pi / 4 * (od ** 2 - di ** 2)
    kappa = 2 * (1 + NU_STEEL) / (4 + 3 * NU_STEEL)         # thin-walled tube
    return {'t': t, 'A': area, 'Ix': i, 'Iy': i, 'J': 2 * i, 'As_x': kappa * area,
            'As_y': kappa * area, 'cavity_A': math.pi / 4 * di ** 2}


def catalog():
    out = []
    for a, walls in HSS_SQ:
        for tn in walls:
            out.append(dict(family='Square HSS', name=f'HSS {a:g}x{a:g}x{FRACTION[tn]}', open=False,
                            **rect_tube(a, a, tn)))
    for (h, w), walls in HSS_RECT:
        for tn in walls:
            if w - 2 * tn < 0.25:
                continue
            out.append(dict(family='Rectangular HSS', name=f'HSS {h:g}x{w:g}x{FRACTION[tn]}', open=False,
                            **rect_tube(h, w, tn)))
    for od, walls in HSS_RND:
        for tn in walls:
            out.append(dict(family='Round HSS', name=f'HSS {od:.3f}x{FRACTION[tn]}', open=False,
                            **round_tube(od, tn)))
    for name, area, ix, iy, j, wt in OPEN:
        out.append(dict(family='W-shape' if name[0] == 'W' else 'S-shape', name=name, open=True,
                        t=float('nan'), A=wt / 12 / RHO_STEEL, Ix=ix, Iy=iy, J=j, As_x=None, As_y=None))
    return out


# --------------------------------------------------------------------------------------------
# Beam models
# --------------------------------------------------------------------------------------------
LAMBDA1 = 4.730041            # first clamped-clamped eigenvalue


def k_midspan(ei, gas=None):
    """Mid-span stiffness of a clamped-clamped beam, with shear deflection when gas = G*As."""
    flex = L ** 3 / (192 * ei)
    if gas:
        flex += L / (4 * gas)
    return 1 / flex


def f_bend_eb(ei, mu):
    """First bending frequency, Euler-Bernoulli, clamped-clamped. mu in lbf s^2/in^2."""
    return LAMBDA1 ** 2 / (2 * math.pi * L ** 2) * math.sqrt(ei / mu)


def f_torsion(gj, rho_ip):
    """First torsion frequency, clamped-clamped, St. Venant. rho_ip = polar mass inertia per length."""
    return 1 / (2 * L) * math.sqrt(gj / rho_ip)


def fe_matrices(ei, gas, mu, rho_i, n=60, added_mu=0.0):
    """Timoshenko beam (shear deformation and rotary inertia), clamped at both ends.

    gas = G*As (None for Euler-Bernoulli). Returns K, M for the free degrees of freedom, and the
    index of the mid-span translation.
    """
    le = L / n
    phi = 0.0 if not gas else 12 * ei / (gas * le ** 2)
    k = ei / (le ** 3 * (1 + phi)) * np.array([
        [12, 6 * le, -12, 6 * le],
        [6 * le, (4 + phi) * le ** 2, -6 * le, (2 - phi) * le ** 2],
        [-12, -6 * le, 12, -6 * le],
        [6 * le, (2 - phi) * le ** 2, -6 * le, (4 + phi) * le ** 2]])
    m_t = (mu + added_mu) * le / 420 * np.array([
        [156, 22 * le, 54, -13 * le], [22 * le, 4 * le ** 2, 13 * le, -3 * le ** 2],
        [54, 13 * le, 156, -22 * le], [-13 * le, -3 * le ** 2, -22 * le, 4 * le ** 2]])
    m_r = rho_i / (30 * le) * np.array([
        [36, 3 * le, -36, 3 * le], [3 * le, 4 * le ** 2, -3 * le, -le ** 2],
        [-36, -3 * le, 36, -3 * le], [3 * le, -le ** 2, -3 * le, 4 * le ** 2]])
    ndof = 2 * (n + 1)
    kk = np.zeros((ndof, ndof))
    mm = np.zeros((ndof, ndof))
    for e in range(n):
        s = slice(2 * e, 2 * e + 4)
        kk[s, s] += k
        mm[s, s] += m_t + m_r
    free = list(range(2, ndof - 2))
    mid = free.index(2 * (n // 2))
    return kk[np.ix_(free, free)], mm[np.ix_(free, free)], mid


def fe_frequencies(ei, gas, mu, rho_i, added_mu=0.0, count=3):
    kk, mm, _ = fe_matrices(ei, gas, mu, rho_i, added_mu=added_mu)
    w2 = np.linalg.eigvals(np.linalg.solve(mm, kk)).real
    return np.sort(np.sqrt(np.abs(w2)))[:count] / (2 * math.pi)


def fe_inertance(freqs, ei, gas, mu, rho_i, eta, added_mu=0.0):
    """Mid-span driving-point inertance, g per lbf, structural damping (stiffness times 1 + i eta)."""
    kk, mm, mid = fe_matrices(ei, gas, mu, rho_i, added_mu=added_mu)
    out = []
    for f in freqs:
        w = 2 * math.pi * f
        force = np.zeros(kk.shape[0])
        force[mid] = 1.0
        x = np.linalg.solve(kk * (1 + 1j * eta) - w ** 2 * mm, force)
        out.append(abs(-w ** 2 * x[mid]) / G_ACC)
    return np.array(out)


def fe_modes(ei, gas, mu, rho_i, added_mu=0.0):
    """Mass-normalized modes of the clamped beam: the squared natural frequencies (rad/s)^2 and each
    mode's squared amplitude at mid-span. With the same loss factor on all of the stiffness, the
    driving-point response is exactly the sum of these modes."""
    kk, mm, mid = fe_matrices(ei, gas, mu, rho_i, added_mu=added_mu)
    with np.errstate(all='ignore'):
        chol_inv = np.linalg.inv(np.linalg.cholesky(mm))
        w2, vec = np.linalg.eigh(chol_inv @ kk @ chol_inv.T)
        phi = chol_inv.T @ vec
    return w2, phi[mid, :] ** 2


def modal_inertance(freqs, w2, part, eta):
    """Mid-span driving-point inertance, g per lbf, from fe_modes."""
    w = 2 * math.pi * np.asarray(freqs, dtype=float)[:, None]
    return np.abs((w ** 2 * part / (w2 * (1 + 1j * eta) - w ** 2)).sum(axis=1)) / G_ACC


def response(ei, gas, mu, rho_i, eta, added_mu=0.0):
    """The metric. Peak: the largest mid-span driving-point inertance over 10 to 4000 Hz, found on a
    fine log grid refined around every mode in the band. Band average: the root-mean-square of the
    inertance over the band on a logarithmic frequency scale (every octave weighted equally),
    sqrt( integral |H|^2 d(ln f) / ln(4000/10) ), by the trapezoid rule on BAND_POINTS log-spaced
    points. Both in g/lbf; lower is better."""
    w2, part = fe_modes(ei, gas, mu, rho_i, added_mu)
    grid = np.geomspace(BAND[0], BAND[1], BAND_POINTS)
    h = modal_inertance(grid, w2, part, eta)
    lnf = np.log(grid)
    band = math.sqrt(float(np.sum(0.5 * (h[1:] ** 2 + h[:-1] ** 2) * np.diff(lnf))) / math.log(BAND[1] / BAND[0]))
    peak, f_peak = float(h.max()), float(grid[h.argmax()])
    for f0 in np.sqrt(np.abs(w2)) / (2 * math.pi):
        if BAND[0] <= f0 <= BAND[1]:
            local = np.clip(f0 * (1 + np.linspace(-5, 5, 2001) * max(eta, 1e-4)), *BAND)
            hl = modal_inertance(local, w2, part, eta)
            if hl.max() > peak:
                peak, f_peak = float(hl.max()), float(local[hl.argmax()])
    return dict(peak=peak, f_peak=f_peak, band=band)


def filled(props, msteel, rho_pcf, eta_fill, fill=1.0):
    """A loose fill (mass, no stiffness) in a tube: added mass per length and the mass-weighted loss
    factor, the end joints' loss factor added. props carries cavity_A; msteel is the steel's weight, lb."""
    m_fill = rho_pcf / 1728.0 * props['cavity_A'] * fill * L
    eta = (ETA_STEEL * msteel + eta_fill * m_fill) / (msteel + m_fill) + ETA_JOINT
    return m_fill, m_fill / L / G_ACC, eta


def section_response(sec, rho_pcf=None, eta_fill=None, fill=1.0):
    """The metric for a catalog section, bare (rho_pcf None) or filled, about each bending axis; the
    worse axis is kept. Also the weaker-axis first bending frequency, reported, not scored."""
    msteel = RHO_STEEL * sec['A'] * L
    mu = RHO_STEEL * sec['A'] / G_ACC
    if rho_pcf is None:
        m_fill, add, eta = 0.0, 0.0, ETA_STEEL + ETA_JOINT
    else:
        m_fill, add, eta = filled(sec, msteel, rho_pcf, eta_fill, fill)
    worst = dict(peak=0.0, band=0.0, fb=float('inf'))
    for ax in ('x', 'y'):
        ei, ri = E_STEEL * sec['I' + ax], RHO_STEEL / G_ACC * sec['I' + ax]
        gas = None if sec['As_' + ax] is None else G_STEEL * sec['As_' + ax]   # open shapes: no shear
        r = response(ei, gas, mu, ri, eta, add)
        worst['peak'] = max(worst['peak'], r['peak'])
        worst['band'] = max(worst['band'], r['band'])
        worst['fb'] = min(worst['fb'], float(fe_frequencies(ei, gas, mu, ri, added_mu=add)[0]))
    worst.update(m_fill=m_fill, eta=eta, total_lb=msteel + m_fill)
    return worst


def evaluate(sec):
    """Stiffness and frequencies about both axes, and torsion."""
    mu = RHO_STEEL * sec['A'] / G_ACC
    res = dict(sec)
    res['wt_lb_ft'] = RHO_STEEL * sec['A'] * 12
    res['mass_lb'] = RHO_STEEL * sec['A'] * L
    for ax in ('x', 'y'):
        ei = E_STEEL * sec['I' + ax]
        gas = None if sec['open'] else G_STEEL * sec['As_' + ax]
        res['k_eb_' + ax] = k_midspan(ei)
        res['k_sh_' + ax] = k_midspan(ei, gas)
        res['fb_eb_' + ax] = f_bend_eb(ei, mu)
        res['fb_ti_' + ax] = (res['fb_eb_' + ax] if sec['open'] else
                              float(fe_frequencies(ei, gas, mu, RHO_STEEL / G_ACC * sec['I' + ax])[0]))
    res['ft'] = f_torsion(G_STEEL * sec['J'], RHO_STEEL / G_ACC * (sec['Ix'] + sec['Iy']))
    # The original rule: strong axis, Euler-Bernoulli, ranked by bending + torsion.
    res['pass_original'] = res['k_eb_x'] >= K_GATE
    res['f_combined'] = res['fb_eb_x'] + res['ft']
    # The corrected rule: weaker axis, shear deflection included, Timoshenko bending.
    res['k_weak'] = min(res['k_sh_x'], res['k_sh_y'])
    res['fb_weak'] = min(res['fb_ti_x'], res['fb_ti_y'])
    res['pass_corrected'] = res['k_weak'] >= K_GATE
    return res


# --------------------------------------------------------------------------------------------
# Fills and treatments in HSS 6x6x3/16
# --------------------------------------------------------------------------------------------
# name, how it works, density lb/ft^3, modulus psi (bonded only), loss factor, layer thickness in
# (None = fills the cavity), material price $/lb (2026). Dry sand's loss factor and density follow
# Cremer and Heckl; steel shot's and EPDM's loss factors, shot's density and the prices of sand, shot
# and EPDM are sourced above; the bituminous sheet's modulus and loss factor follow Kinetics' Oberst
# test (above); every other density, modulus, loss factor and price is ASSUMED, as in the screening
# study. 'mass' fills use the mass-weighted rule, 'bonded' the stiffness-weighted rule, 'layer' the
# strain-energy method.
TREATMENTS = [
    ('Dry sand', 'mass', SAND_RHO_PCF, 0.0, ETA_SAND, None, PRICE_SAND),
    ('Steel shot', 'mass', SHOT_RHO_PCF, 0.0, ETA_SHOT, None, PRICE_SHOT),
    ('EPDM rubber rod', 'mass', 70.0, 0.0, ETA_EPDM, None, PRICE_EPDM),
    ('Water', 'mass', 62.4, 0.0, 0.001, None, 0.0),
    ('Closed-cell PE foam rod', 'mass', 2.4, 0.0, 0.035, None, 1.50),
    ('Expanding PU foam', 'mass', 2.5, 0.0, 0.125, None, 20.0),
    ('Non-shrink grout', 'bonded', 147.0, 3_400_000.0, 0.03, None, 0.50),
    ('Bituminous sheet, 1/8 in', 'layer', 100.0, None, BITUMEN_ETAS[0], 0.125, 3.00),   # modulus below
    ('Viscoelastic tape, 1/16 in', 'layer', 60.0, 50_000.0, 0.45, 0.0625, 20.0),
]


def two_layer_share(e1, h1, e2, h2):
    """Share of a two-layer bar's bending strain energy held by layer 2 (a free layer on layer 1)."""
    z = (e1 * h1 * h1 / 2 + e2 * h2 * (h1 + h2 / 2)) / (e1 * h1 + e2 * h2)   # neutral axis
    u1 = e1 * (h1 ** 3 / 12 + h1 * (z - h1 / 2) ** 2)
    u2 = e2 * (h2 ** 3 / 12 + h2 * (h1 + h2 / 2 - z) ** 2)
    return u2 / (u1 + u2)


def oberst_modulus(eta_sheet):
    """Sheet modulus, psi, that gives the measured Oberst-bar loss factor for a sheet loss factor."""
    lo, hi = 1e3, 1e8
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if two_layer_share(E_STEEL, OBERST_STEEL_IN, mid, OBERST_SHEET_IN) * eta_sheet < OBERST_ETA:
            lo = mid
        else:
            hi = mid
    return mid


BITUMEN_E = {eta: oberst_modulus(eta) for eta in BITUMEN_ETAS}
TREATMENTS[7] = TREATMENTS[7][:3] + (BITUMEN_E[BITUMEN_ETAS[0]],) + TREATMENTS[7][4:]


def al_3030_torsion():
    """J of Part 3030 from data/al_3030_torsion.csv: the traced value and the range of the checks."""
    with open(os.path.join('data', 'al_3030_torsion.csv'), newline='') as f:
        rows = {r['case']: r for r in csv.DictReader(f)}
    traced = rows['traced']
    j = float(traced['J_in4'])
    scaled = j * AL_I / float(traced['Ix_in4'])        # traced J scaled to the published Ix
    cases = [float(rows[k]['J_in4']) for k in ('surfaces 1 px in', 'surfaces 1 px out')] + [scaled]
    return dict(J=j, J_lo=min(cases), J_hi=max(cases), J_scaled=scaled, A=float(traced['area_in2']),
                Ix=float(traced['Ix_in4']))


def member():
    """The chosen member, HSS 6x6x1/4, with its bare properties."""
    sec = rect_tube(*CHOSEN)
    sec['mu'] = RHO_STEEL * sec['A'] / G_ACC
    sec['rho_i'] = RHO_STEEL / G_ACC * sec['Ix']
    sec['EI'] = E_STEEL * sec['Ix']
    sec['GAs'] = G_STEEL * sec['As_x']
    sec['mass_lb'] = RHO_STEEL * sec['A'] * L
    sec['rho_ip'] = RHO_STEEL / G_ACC * (sec['Ix'] + sec['Iy'])
    return sec


def partial_fill_polar(b, h, fill):
    """Polar second moment, about the tube axis, of a b x h cavity filled from the bottom to fill * h."""
    y1, y2 = -h / 2, -h / 2 + fill * h
    return b * (y2 ** 3 - y1 ** 3) / 3 + (fill * h) * b ** 3 / 12


def treatment(sec, name, kind, rho_pcf, e_fill, eta_fill, layer, price=0.0, fill=1.0):
    rho = rho_pcf / 1728.0
    b, h = sec['inner_b'], sec['inner_h']
    if layer is None:
        a_fill = sec['cavity_A'] * fill
        polar_fill = rho * partial_fill_polar(b, h, fill)
        i_fill = sec['cavity_Ix']                      # bonded fills fill the cavity
    else:
        inner = rect_tube(*CHOSEN)
        a2, ix2, _ = _poly_props(_rounded_rect(b - 2 * layer, h - 2 * layer, max(inner['t'] - layer, 0.01)))
        a_fill = sec['cavity_A'] - a2
        i_fill = sec['cavity_Ix'] - ix2
        polar_fill = rho * 2 * i_fill
    m_fill = rho * a_fill * L
    added_mu = rho * a_fill / G_ACC
    ei = sec['EI'] + (e_fill * i_fill if kind != 'mass' else 0.0)
    fb = fe_frequencies(ei, sec['GAs'], sec['mu'], sec['rho_i'], added_mu=added_mu)[0]
    ft = f_torsion(G_STEEL * sec['J'], sec['rho_ip'] + polar_fill / G_ACC)
    if kind == 'mass':
        # Mass-weighted composite: the fill moves with the wall, so each part's share of the
        # vibration energy is taken in proportion to its mass.
        eta = (ETA_STEEL * sec['mass_lb'] + eta_fill * m_fill) / (sec['mass_lb'] + m_fill)
        basis = 'mass-weighted'
    else:
        # Stiffness (strain-energy) weighted: each bonded part's loss factor weighted by its share of
        # the bending strain energy, in proportion to E I.
        u_s, u_f = sec['EI'], e_fill * i_fill
        eta = (ETA_STEEL * u_s + eta_fill * u_f) / (u_s + u_f)
        basis = 'stiffness-weighted' if kind == 'bonded' else 'strain-energy method'
    eta += ETA_JOINT                                   # the bolted ends damp the member in every case
    resp = response(ei, sec['GAs'], sec['mu'], sec['rho_i'], eta, added_mu)
    return dict(name=name, kind=kind, fill=fill, m_fill=m_fill, fb=fb, ft=ft, eta=eta, Q=1 / eta,
                basis=basis, cost=m_fill * price, peak=resp['peak'], f_peak=resp['f_peak'],
                band=resp['band'], ei=ei, added_mu=added_mu,
                energy_share=(0.0 if kind == 'mass' else e_fill * i_fill / (sec['EI'] + e_fill * i_fill)))


# --------------------------------------------------------------------------------------------
# Write the data files
# --------------------------------------------------------------------------------------------
def write(name, header, rows):
    os.makedirs('data', exist_ok=True)
    with open(os.path.join('data', name), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)
    print('wrote data/' + name, len(rows), 'rows')


def main():
    res = [evaluate(s) for s in catalog()]
    write('survey.csv',
          ['family', 'section', 'wt_lb_ft', 'Ix_in4', 'Iy_in4', 'J_in4', 'k_strong_simple_lb_in',
           'k_weak_with_shear_lb_in', 'f_bend_strong_simple_hz', 'f_bend_weak_timoshenko_hz',
           'f_torsion_hz', 'passes_strong_simple', 'passes_weak_with_shear'],
          [[r['family'], r['name'], f"{r['wt_lb_ft']:.2f}", f"{r['Ix']:.3f}", f"{r['Iy']:.3f}",
            f"{r['J']:.4g}", f"{r['k_eb_x']:.0f}", f"{r['k_weak']:.0f}", f"{r['fb_eb_x']:.1f}",
            f"{r['fb_weak']:.1f}", f"{r['ft']:.1f}", int(r['pass_original']), int(r['pass_corrected'])]
           for r in res])

    sec = member()
    fb_eb = f_bend_eb(sec['EI'], sec['mu'])
    fb_ti = fe_frequencies(sec['EI'], sec['GAs'], sec['mu'], sec['rho_i'])
    ft = f_torsion(G_STEEL * sec['J'], sec['rho_ip'])
    bare = response(sec['EI'], sec['GAs'], sec['mu'], sec['rho_i'], ETA_STEEL + ETA_JOINT)

    # ---- Section survey rescored: every closed section that passes the stiffness gate, by the metric,
    # bare, full of dry sand and full of steel shot (the worse bending axis of each).
    ranked = []
    for s, r in zip(catalog(), res):
        if s['open'] or not r['pass_corrected']:
            continue
        b = section_response(s)
        sd = section_response(s, SAND_RHO_PCF, ETA_SAND)
        sh = section_response(s, SHOT_RHO_PCF, ETA_SHOT)
        ranked.append((s, r, b, sd, sh))
    order = {key: {id(x[0]): i + 1 for i, x in enumerate(sorted(ranked, key=fn))} for key, fn in (
        ('bare_peak', lambda x: x[2]['peak']), ('bare_band', lambda x: x[2]['band']),
        ('sand_peak', lambda x: x[3]['peak']), ('sand_band', lambda x: x[3]['band']),
        ('shot_peak', lambda x: x[4]['peak']), ('shot_band', lambda x: x[4]['band']))}
    ranked.sort(key=lambda x: x[3]['peak'])
    write('section_rank.csv',
          ['family', 'section', 'steel_lb', 'k_weak_with_shear_lb_in', 'f_bend_bare_hz', 'peak_bare_g_lbf',
           'band_bare_g_lbf', 'sand_lb', 'f_bend_sand_hz', 'peak_sand_g_lbf', 'band_sand_g_lbf', 'shot_lb',
           'f_bend_shot_hz', 'peak_shot_g_lbf', 'band_shot_g_lbf'] + ['rank_' + k for k in order],
          [[s['family'], s['name'], f"{r['mass_lb']:.1f}", f"{r['k_weak']:.0f}", f"{b['fb']:.1f}",
            f"{b['peak']:.4g}", f"{b['band']:.4g}", f"{sd['m_fill']:.1f}", f"{sd['fb']:.1f}", f"{sd['peak']:.4g}",
            f"{sd['band']:.4g}", f"{sh['m_fill']:.1f}", f"{sh['fb']:.1f}", f"{sh['peak']:.4g}", f"{sh['band']:.4g}"]
           + [order[k][id(s)] for k in order] for s, r, b, sd, sh in ranked])
    best = {k: next(x for x in ranked if order[k][id(x[0])] == 1) for k in order}
    pick = next(x for x in ranked if x[0]['name'] == CHOSEN_NAME)
    old_pick = next(x for x in ranked if x[0]['name'] == 'HSS 6x6x3/16')
    # The open sections that pass the gate, bare (they hold no fill), for the record.
    open_pass = [(s, section_response(s)) for s, r in zip(catalog(), res) if s['open'] and r['pass_corrected']]
    # Beyond the 6 in limit, the same thin wall: does a larger cavity help?
    beyond = []
    for a in (7.0, 8.0):
        s = dict(family='Square HSS', name=f'HSS {a:g}x{a:g}x3/16', open=False, **rect_tube(a, a, 0.1875))
        ev = evaluate(s)
        beyond.append((s, ev, section_response(s), section_response(s, SAND_RHO_PCF, ETA_SAND),
                       section_response(s, SHOT_RHO_PCF, ETA_SHOT)))

    # ---- The nine treatments, each filling the cavity or lining the wall, on the chosen section.
    rows = []
    treated = {}
    for t in TREATMENTS:
        r = treatment(sec, *t, fill=1.0)
        treated[t[0]] = r
        rows.append([r['name'], r['kind'], f"{r['m_fill']:.1f}", f"{sec['mass_lb'] + r['m_fill']:.1f}",
                     f"{r['fb']:.1f}", f"{100 * (r['fb'] / fb_ti[0] - 1):.1f}", f"{r['ft']:.1f}",
                     f"{100 * (r['ft'] / ft - 1):.1f}", f"{r['energy_share']:.2e}", f"{r['Q']:.1f}", r['basis'],
                     f"{r['peak']:.4g}", f"{r['f_peak']:.1f}", f"{r['band']:.4g}", f"{r['cost']:.2f}"])
    rows.sort(key=lambda x: float(x[11]))
    write('treatments.csv', ['treatment', 'kind', 'added_mass_lb', 'member_lb', 'f_bend_hz', 'bending_change_pct',
                             'f_torsion_hz', 'torsion_change_pct', 'bending_energy_share', 'Q', 'damping_basis',
                             'peak_g_lbf', 'f_peak_hz', 'band_g_lbf', 'material_cost_usd_2026'], rows)
    # The leading fills at the ends of their loss-factor ranges.
    ends = {}
    for name, rng in (('Dry sand', ETA_SAND_RANGE), ('Steel shot', ETA_SHOT_RANGE), ('EPDM rubber rod', ETA_EPDM_RANGE)):
        t = next(x for x in TREATMENTS if x[0] == name)
        ends[name] = [treatment(sec, t[0], t[1], t[2], t[3], eta, None, fill=1.0) for eta in rng]

    # ---- Fill fraction, 0 to 100 percent of the cavity height, for sand and steel shot.
    rows = []
    sweep = {}
    for pct in range(0, 101, 5):
        fill = max(pct / 100, 1e-9)
        line = [pct]
        for name, rho, eta0, rng in (('sand', SAND_RHO_PCF, ETA_SAND, ETA_SAND_RANGE),
                                     ('shot', SHOT_RHO_PCF, ETA_SHOT, ETA_SHOT_RANGE)):
            r = treatment(sec, name, 'mass', rho, 0.0, eta0, None, fill=fill)
            lo = treatment(sec, name, 'mass', rho, 0.0, rng[0], None, fill=fill)
            hi = treatment(sec, name, 'mass', rho, 0.0, rng[1], None, fill=fill)
            sweep[(name, pct)] = r
            line += [f"{r['m_fill']:.1f}", f"{r['Q']:.1f}", f"{r['peak']:.4g}", f"{r['band']:.4g}",
                     f"{lo['peak']:.4g}", f"{hi['peak']:.4g}", f"{lo['band']:.4g}", f"{hi['band']:.4g}",
                     f"{r['fb']:.1f}"]
        rows.append(line)
    cols = ['lb', 'Q', 'peak_g_lbf', 'band_g_lbf', 'peak_low_eta', 'peak_high_eta', 'band_low_eta', 'band_high_eta',
            'f_bend_hz']
    write('fill_sweep.csv', ['fill_pct'] + [f'sand_{c}' for c in cols] + [f'shot_{c}' for c in cols], rows)

    # ---- Driving-point inertance at mid-span.
    al_mu = AL_W / G_ACC
    sand_r, shot_r = treated['Dry sand'], treated['Steel shot']
    cases = [
        ('bare_hss', sec['EI'], sec['GAs'], sec['mu'], sec['rho_i'], ETA_STEEL + ETA_JOINT, 0.0),
        ('sand100', sec['EI'], sec['GAs'], sec['mu'], sec['rho_i'], sand_r['eta'], sand_r['added_mu']),
        ('shot100', sec['EI'], sec['GAs'], sec['mu'], sec['rho_i'], shot_r['eta'], shot_r['added_mu']),
        ('al_3030', AL_E * AL_I, None, al_mu, al_mu / AL_A * AL_I, ETA_AL + ETA_JOINT, 0.0),
    ]
    al_resp = response(AL_E * AL_I, None, al_mu, al_mu / AL_A * AL_I, ETA_AL + ETA_JOINT)
    grid = set(np.round(np.geomspace(10, 4000, 700), 3))
    for c in cases:                                   # put points on and beside each resonance
        for f0 in fe_frequencies(c[1], c[2], c[3], c[4], added_mu=c[6], count=4):
            if 10 <= f0 <= 4000:
                for d in np.linspace(-0.01, 0.01, 41):
                    grid.add(round(float(f0 * (1 + d)), 3))
    freqs = np.array(sorted(grid))
    curves = [modal_inertance(freqs, *fe_modes(c[1], c[2], c[3], c[4], c[6]), c[5]) for c in cases]
    write('frf.csv', ['freq_hz'] + [c[0] for c in cases],
          [[f"{f:.3f}"] + [f"{cv[i]:.5g}" for cv in curves] for i, f in enumerate(freqs)])

    # The member summary (Table 1 and the text).
    sand = TREATMENTS[0]
    al_mu_l = AL_W / G_ACC
    al_rho_ip = AL_W / AL_A / G_ACC * 2 * AL_I         # polar mass inertia per length, published Ix
    tj = al_3030_torsion()
    al = dict(mass=AL_W * L, k=k_midspan(AL_E * AL_I), fb=f_bend_eb(AL_E * AL_I, al_mu_l),
              ft=f_torsion(AL_G * tj['J'], al_rho_ip), ft_lo=f_torsion(AL_G * tj['J_lo'], al_rho_ip),
              ft_hi=f_torsion(AL_G * tj['J_hi'], al_rho_ip))
    bits = {eta: treatment(sec, 'b', 'layer', TREATMENTS[7][2], BITUMEN_E[eta], eta, 0.125)
            for eta in BITUMEN_ETAS}
    asphalt = [treatment(sec, 'a', 'layer', TREATMENTS[7][2], e, eta, 0.125) for e, eta in ASPHALT_CH]
    kurtze = [(KURTZE_ETA_BEAM + ETA_SAND * r) / (1 + r) for r, _, _ in KURTZE]
    kurtze_hi = [(KURTZE_ETA_BEAM + 0.12 * r) / (1 + r) for r, _, _ in KURTZE]
    s50 = treatment(sec, *sand[:4], ETA_SAND, None, sand[6], fill=0.5)
    s25 = treatment(sec, *sand[:4], ETA_SAND, None, fill=0.25)
    s100 = treatment(sec, *sand[:4], ETA_SAND, None, sand[6], fill=1.0)
    s50lo = treatment(sec, *sand[:4], 0.06, None, fill=0.5)
    s50hi = treatment(sec, *sand[:4], 0.12, None, fill=0.5)
    db = lambda q: 20 * math.log10(1 / (ETA_STEEL + ETA_JOINT) / q)
    grout = treatment(sec, *TREATMENTS[6])
    bit = treatment(sec, *TREATMENTS[7])
    summary = [
        ('hss_A_in2', sec['A']), ('hss_Ix_in4', sec['Ix']), ('hss_J_in4', sec['J']), ('hss_t_in', sec['t']),
        ('hss_mass_lb', sec['mass_lb']), ('hss_k_simple', k_midspan(sec['EI'])),
        ('hss_k_shear', k_midspan(sec['EI'], sec['GAs'])), ('hss_fb_eb', fb_eb),
        ('hss_fb_timoshenko', fb_ti[0]), ('hss_fb2_timoshenko', fb_ti[1]), ('hss_ft', ft),
        ('cavity_A_in2', sec['cavity_A']), ('cavity_Ix_in4', sec['cavity_Ix']),
        ('al_mass_lb', al['mass']), ('al_k', al['k']), ('al_fb', al['fb']),
        ('al_J_traced_in4', tj['J']), ('al_J_low_in4', tj['J_lo']), ('al_J_high_in4', tj['J_hi']),
        ('al_J_scaled_to_published_Ix_in4', tj['J_scaled']), ('al_J_over_Ix', tj['J'] / AL_I),
        ('al_A_traced_in2', tj['A']), ('al_A_traced_over_published', tj['A'] / AL_A),
        ('al_Ix_traced_in4', tj['Ix']), ('al_Ix_traced_over_published', tj['Ix'] / AL_I),
        ('al_ft', al['ft']), ('al_ft_low', al['ft_lo']), ('al_ft_high', al['ft_hi']),
        ('other_profile_J_over_Ix', AL_J_RATIO),
        ('sand50_lb', s50['m_fill']), ('sand50_fb', s50['fb']), ('sand50_ft', s50['ft']),
        ('sand50_Q', s50['Q']), ('sand50_db', db(s50['Q'])),
        ('sand50_Q_eta060', s50lo['Q']), ('sand50_Q_eta120', s50hi['Q']),
        ('sand25_lb', s25['m_fill']), ('sand25_Q', s25['Q']), ('sand25_db', db(s25['Q'])),
        ('sand100_lb', s100['m_fill']), ('sand100_fb', s100['fb']), ('sand100_ft', s100['ft']),
        ('sand100_Q', s100['Q']), ('sand100_db', db(s100['Q'])),
        ('sand50_share_of_full_db', db(s50['Q']) / db(s100['Q'])),
        ('sand50_cost', s50['cost']), ('sand100_cost', s100['cost']),
        ('grout_lb', grout['m_fill']), ('grout_fb', grout['fb']), ('grout_Q', grout['Q']),
        ('grout_E_needed_psi', E_STEEL * sec['Ix'] / sec['cavity_Ix'] * grout['m_fill'] / sec['mass_lb']),
        ('bitumen_lb', bit['m_fill']), ('bitumen_fb', bit['fb']), ('bitumen_Q', bit['Q']),
        ('bitumen_energy_share', bit['energy_share']), ('bitumen_ft', bit['ft']),
        ('bitumen_Q_half_rule', 1 / (0.5 * BITUMEN_ETA_SCREEN)),
        ('sand_kurtze50_rule_eta', kurtze[0]), ('sand_kurtze100_rule_eta', kurtze[1]),
        ('sand_kurtze50_rule_eta_at_0.12', kurtze_hi[0]), ('sand_kurtze100_rule_eta_at_0.12', kurtze_hi[1]),
    ]
    old = rect_tube(6.0, 6.0, 0.1875)
    summary += [('old_hss_A_in2', old['A']), ('old_hss_Ix_in4', old['Ix']), ('old_hss_J_in4', old['J'])]
    # Shear area sensitivity of the chosen member's first bending mode: shear coefficients 0.44 to 0.60
    # of the area, against the two side walls used.
    summary += [('hss_As_over_A', sec['As_x'] / sec['A'])]
    for kap in (0.44, 0.60):
        summary += [(f'hss_fb_shear_coef_{kap:g}',
                     float(fe_frequencies(sec['EI'], G_STEEL * kap * sec['A'], sec['mu'], sec['rho_i'])[0]))]
    summary += [('hss_k_margin', k_midspan(sec['EI'], sec['GAs']) / K_GATE - 1),
                ('hss_shear_extra_deflection', k_midspan(sec['EI']) / k_midspan(sec['EI'], sec['GAs']) - 1)]
    # The metric.
    summary += [('bare_peak', bare['peak']), ('bare_f_peak', bare['f_peak']), ('bare_band', bare['band']),
                ('al_peak', al_resp['peak']), ('al_f_peak', al_resp['f_peak']), ('al_band', al_resp['band']),
                ('closed_passing', len(ranked)), ('open_passing', len(open_pass))]
    for k, x in best.items():
        summary += [(f'best_{k}_section', x[0]['name'])]
    summary += [('pick_rank_' + k, order[k][id(pick[0])]) for k in order]
    summary += [('old_pick_rank_' + k, order[k][id(old_pick[0])]) for k in order]
    for s_, r_, b_, sd_, sh_ in ranked[:8] + [best['bare_peak'], best['bare_band'], best['sand_band']]:
        tag = s_['name'].replace(' ', '_')
        summary += [(f'{tag}_steel_lb', r_['mass_lb']), (f'{tag}_bare_peak', b_['peak']), (f'{tag}_bare_band', b_['band']),
                    (f'{tag}_sand_lb', sd_['m_fill']), (f'{tag}_sand_peak', sd_['peak']), (f'{tag}_sand_band', sd_['band']),
                    (f'{tag}_shot_lb', sh_['m_fill']), (f'{tag}_shot_peak', sh_['peak']), (f'{tag}_shot_band', sh_['band']),
                    (f'{tag}_k_weak', r_['k_weak'])]
    for s_, b_ in open_pass:
        tag = s_['name']
        summary += [(f'{tag}_bare_peak', b_['peak']), (f'{tag}_bare_band', b_['band']),
                    (f'{tag}_lb', RHO_STEEL * s_['A'] * L)]
    for s_, ev_, b_, sd_, sh_ in beyond:
        tag = s_['name'].replace(' ', '_')
        summary += [(f'{tag}_steel_lb', ev_['mass_lb']), (f'{tag}_k_weak', ev_['k_weak']),
                    (f'{tag}_sand_lb', sd_['m_fill']), (f'{tag}_sand_peak', sd_['peak']), (f'{tag}_sand_band', sd_['band']),
                    (f'{tag}_shot_lb', sh_['m_fill']), (f'{tag}_shot_peak', sh_['peak']), (f'{tag}_shot_band', sh_['band'])]
    for name, r_ in treated.items():
        tag = name.split(',')[0].replace(' ', '_').lower()
        summary += [(f't_{tag}_lb', r_['m_fill']), (f't_{tag}_peak', r_['peak']), (f't_{tag}_f_peak', r_['f_peak']),
                    (f't_{tag}_band', r_['band']), (f't_{tag}_Q', r_['Q']), (f't_{tag}_fb', r_['fb']),
                    (f't_{tag}_ft', r_['ft']), (f't_{tag}_cost', r_['cost'])]
    for name, (lo, hi) in ends.items():
        tag = name.replace(' ', '_').lower()
        summary += [(f'end_{tag}_peak_lo_eta', lo['peak']), (f'end_{tag}_peak_hi_eta', hi['peak']),
                    (f'end_{tag}_band_lo_eta', lo['band']), (f'end_{tag}_band_hi_eta', hi['band'])]
    for name in ('sand', 'shot'):
        for pct in (25, 50, 75, 100):
            r_ = sweep[(name, pct)]
            summary += [(f'sweep_{name}{pct}_lb', r_['m_fill']), (f'sweep_{name}{pct}_peak', r_['peak']),
                        (f'sweep_{name}{pct}_band', r_['band']), (f'sweep_{name}{pct}_Q', r_['Q']),
                        (f'sweep_{name}{pct}_fb', r_['fb'])]
    # Panossian (1991): steel shot under 5 percent of an aluminum beam's weight. The mass-weighted rule at
    # a fill of 5 percent of the beam's weight with the shot loss factor:
    summary += [('panossian_rule_eta_5pct', (ETA_STEEL + ETA_SHOT * 0.05) / 1.05)]
    summary += [('sand100_over_steel', treated['Dry sand']['m_fill'] / sec['mass_lb']),
                ('shot100_over_steel', treated['Steel shot']['m_fill'] / sec['mass_lb']),
                ('price_sand_per_lb', PRICE_SAND), ('price_shot_per_lb', PRICE_SHOT), ('price_epdm_per_lb', PRICE_EPDM)]
    for eta in BITUMEN_ETAS:
        summary += [(f'bitumen_eta{eta:g}_E_psi', BITUMEN_E[eta]),
                    (f'bitumen_eta{eta:g}_energy_share', bits[eta]['energy_share']),
                    (f'bitumen_eta{eta:g}_Q', bits[eta]['Q']), (f'bitumen_eta{eta:g}_fb', bits[eta]['fb'])]
    for (e, eta), a in zip(ASPHALT_CH, asphalt):
        summary += [(f'asphalt_CH_eta{eta:g}_E_psi', e), (f'asphalt_CH_eta{eta:g}_Q', a['Q'])]
    write('member_summary.csv', ['quantity', 'value'],
          [[k, v if isinstance(v, str) else f'{v:.6g}'] for k, v in summary])


if __name__ == '__main__':
    main()
