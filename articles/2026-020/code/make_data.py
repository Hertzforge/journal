"""Writes every data file in ../data from arithmetic only, and ../data/numbers.csv.

No measured or simulated test data. Figure 1 is a schematic (its layout file is written here too);
Figure 2 is the one-direction convergence arithmetic of Section 4 (derived in the article);
Figure 3 is the table of what each controller maker's public documents state, typed from the
reading record and written here so the figure and the article read one file.
Copyright 2026 Kevin Cross. MIT license.
"""
import csv
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
os.makedirs(DATA, exist_ok=True)


def write(name, header, rows):
    with open(os.path.join(DATA, name), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ---- Figure 1: schematic layout (panel a: structure, shakers, gauges; panel b: the steps) ----
fig1 = [
    ('a', 'structure', 0.6, 2.2, 'flexible structure'),
    ('a', 'structure_end', 7.4, 2.75, ''),
    ('a', 'shaker_v', 1.4, 0.0, 'shaker 1'),
    ('a', 'shaker_v', 4.0, 0.0, 'shaker 2'),
    ('a', 'shaker_v', 6.6, 0.0, 'shaker 3'),
    ('a', 'control', 0.9, 2.75, 'c1'),
    ('a', 'control', 2.2, 2.75, 'c2'),
    ('a', 'control', 3.4, 2.75, 'c3'),
    ('a', 'control', 4.6, 2.75, 'c4'),
    ('a', 'control', 5.8, 2.75, 'c5'),
    ('a', 'control', 7.1, 2.75, 'c6'),
    ('b', 'step', 1, 0, 'Identify: play independent random drives at low level; fit the measured '
     'frequency response H on each line'),
    ('b', 'step', 2, 0, 'Invert: Z = a regularized inverse of H on each line'),
    ('b', 'step', 3, 0, 'First drive: D0 = Z R (R the reference records, transformed to lines)'),
    ('b', 'step', 4, 0, 'Play the whole record; record the control responses Y_k'),
    ('b', 'step', 5, 0, 'Correct: D(k+1) = D_k + g Z (R - Y_k); play again'),
]
write('fig1_setup.csv', ['panel', 'item', 'x', 'y', 'label'], fig1)

# ---- Figure 2: one direction of one line ----
# The error on the line is multiplied, at each play, by c = 1 - g rho exp(j phi), where the
# structure responds rho exp(j phi) times what the model predicts in that direction.
gains = (0.25, 0.5, 1.0, 1.5)
rows = []
for gr in gains:
    for i in range(0, 181):
        phi = math.radians(i)
        c = math.sqrt(1 - 2 * gr * math.cos(phi) + gr * gr)
        rows.append((gr, i, round(c, 6)))
write('fig2a_error_factor.csv', ['g_times_rho', 'phase_error_deg', 'error_factor_per_play'], rows)

rows = []
for i in range(0, 90):
    phi = math.radians(i)
    best = math.sin(phi)  # |1 - x e^{j phi}| is smallest at x = cos(phi), where it is |sin(phi)|
    plays = math.inf if best == 0 else math.log(0.1) / math.log(best)
    rows.append((i, round(2 * math.cos(phi), 6), round(math.cos(phi), 6), round(best, 6),
                 '' if math.isinf(plays) else round(plays, 3)))
write('fig2b_best_gain.csv', ['phase_error_deg', 'largest_g_times_rho', 'best_g_times_rho',
                              'best_error_factor', 'plays_for_tenfold_cut'], rows)

# ---- Figure 3: what each maker's public documents state ----
# One row per maker and feature. state: stated (in a document read as text) | not stated (in the
# documents read as text) | not read as text (the maker's pages were refused, missing, or could be
# read only through a fetch tool's summary, which is not counted). src: the document, as titled in
# the article's reference list.
CI = 'Crystal Instruments, MIMO Vibration Control System brochure (2021)'
SD = 'Spectral Dynamics, Multiple-Exciter Waveform Replication data sheet (2007a)'
SDA = 'Spectral Dynamics, Multiple-Exciter Advanced Features data sheet (2007b)'
SI = 'Siemens, Advantages of MIMO control strategies white paper (2019)'
MTS = 'MTS, RPC Pro Software brochure (undated)'
VR = 'Vibration Research, Field Data Replication webinar slides (2018)'
MP = 'm+p international, VibControl Time Domain Replication / Road Load Simulation brochure (2025), single-axis'
F = ['Several drives', 'Random identification', 'Drive corrected from error',
     'Model updated in test', 'Update gain stated', 'Inverse threshold stated',
     'More controls than drives', 'Transformations']
NR = 'not read as text'
M = {
    'Crystal Instruments': [
        ('stated', CI), ('stated', CI),
        ('stated', CI + ': FRF matrix kept, drive corrected from one block to the next'),
        ('stated', CI + ': FRF matrix updated online as the test goes'),
        ('stated', CI + ': transfer function update ratio 0 to 0.5'),
        ('not stated', CI), ('not stated', CI + ': not stated for waveform replication'),
        ('not stated', CI)],
    'Spectral Dynamics': [
        ('stated', SD), ('stated', SD + ': reference waveform or random waveform'),
        ('stated', SD + ': drive update after every replication test iteration'),
        ('stated', SD + ': impedance update after every iteration'),
        ('stated', SD + ': 0.05 to 1.0, or chosen by a frequency-dependent rule'),
        ('stated', SD + ': singularity threshold, pseudo-inversion above it'),
        ('not stated', SD + ' asks one control channel per drive; ' + SDA +
         ' lists rectangular control for sine and random, not for waveform replication'),
        ('stated', SDA + ': input and output transformation matrices for waveform replication')],
    'Siemens': [
        ('stated', SI + ': three drives'), ('not stated', SI),
        ('stated', SI + ': drive tuned iteratively until the target responses are replicated'),
        ('not stated', SI), ('not stated', SI), ('not stated', SI),
        ('stated', SI + ': rectangular strategy example'),
        ('not stated', SI)],
    'MTS': [
        ('stated', MTS + ': simultaneous and sequential random drive files'),
        ('stated', MTS + ': random drive files'),
        ('stated', MTS + ': automatic iterations with convergence targets and divergence limits'),
        ('stated', MTS + ': adaptive inverse model (Turbo RPC) adapts the system model during iterations'),
        ('not stated', MTS),
        ('not stated', MTS + ': lists singular value decomposition and an engineering rank inverse as diagnostics'),
        ('not stated', MTS), ('stated', MTS + ': channel transformation')],
    'Vibration Research': [
        ('not stated', VR + ': in FDR mode only one channel can be used for control'),
        ('not stated', VR), ('not stated', VR), ('not stated', VR), ('not stated', VR),
        ('not stated', VR), ('not stated', VR), ('not stated', VR)],
    'm+p international': [
        (NR, 'multi-axis page refused automated reading'), (NR, 'multi-axis page refused automated reading'),
        ('stated', MP + ': continuous closed-loop control'),
        (NR, 'multi-axis page refused automated reading'), (NR, 'multi-axis page refused automated reading'),
        (NR, 'multi-axis page refused automated reading'), (NR, 'multi-axis page refused automated reading'),
        (NR, 'multi-axis page refused automated reading')],
    'Data Physics': [(NR, 'pages read only through a fetch tool summary, not counted')] * 8,
    'HBK': [(NR, 'page refused automated reading')] * 8,
    'Instron': [(NR, 'page and brochure refused or missing')] * 8,
}
rows = []
for maker, cells in M.items():
    for feat, (state, src) in zip(F, cells):
        rows.append((maker, feat, state, src))
write('fig3_vendor_statements.csv', ['maker', 'feature', 'state', 'source'], rows)

# ---- numbers quoted in the text ----
num = []
for gr in gains:
    num.append(('phase error where the per-play factor reaches 1, g rho = %g' % gr,
                round(math.degrees(math.acos(gr / 2)), 1), 'deg', 'cos(phi) = g rho / 2'))
for d in (30, 60, 80):
    s = math.sin(math.radians(d))
    num.append(('plays for a tenfold error cut at the best gain, phase error %d deg' % d,
                round(math.log(0.1) / math.log(s), 1), 'plays', 'ln(0.1)/ln(sin phi)'))
for d in (30, 60, 80):
    num.append(('largest g rho that still contracts, phase error %d deg' % d,
                round(2 * math.cos(math.radians(d)), 3), '', '2 cos(phi)'))
num.append(('per-play factor at 90 deg for g rho = 0.25', round(math.sqrt(1 + 0.25 ** 2), 4), '',
            'sqrt(1 + (g rho)^2)'))
write('numbers.csv', ['quantity', 'value', 'unit', 'how'], num)
print('wrote', DATA)
