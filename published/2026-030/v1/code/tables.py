"""Remakes, from the tables in ../data alone, the article's table and the ratios, intervals and counts its text
gives. Runs no simulation and does not need the Hertzforge package: NumPy only.

    python3 tables.py

Prints everything; writes nothing. Ratios are of root mean square stress errors, over the pulse sets both
candidates made (for the aligned pulses, over every set). Intervals resample events, 4000 draws with seed 9, as the study's paired.py did; the last digit
of a limit moves with the seed: for frame 0 at Q 10 the upper end moves between 1.94 and 2.00 with the seed.
Counting every possible resample gives 0.771 to 1.973 there, and 0.774 to 1.028 for the pairs with low band
over SRS alone on the box model."""
import csv, os
import numpy as np
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
NAMES = {'A': 'box model', 'B0': 'frame 0', 'B1': 'frame 1'}


def read(name):
    with open(os.path.join(DATA, name + '.csv'), newline='') as h:
        return list(csv.DictReader(h))


def ratio(rows, model, a, b, damping='own'):
    paired = a != 'P0'                       # the aligned pulses have fewer sets an event, so every set counts there
    got = {}
    for r in rows:
        if r['model'] == model and r['output'] == 'stress' and r['damping'] == damping and r['made'] == '1' and r['candidate'] in (a, b):
            got.setdefault(r['event'], {}).setdefault(r['candidate'], {})[r['set']] = float(r['mean_square_db2'])
    ms = []
    for event in sorted(got):
        sets = [got[event].get(c, {}) for c in (a, b)]; both = sets[0].keys() & sets[1].keys()
        if all(sets) and (both or not paired): ms.append([np.mean([v for k, v in sorted(q.items()) if k in both or not paired]) for q in sets])
    ms = np.array(ms); pick = np.random.default_rng(9).integers(0, len(ms), (4000, len(ms)))
    low, high = np.percentile(np.sqrt(ms[pick, 0].mean(1) / ms[pick, 1].mean(1)), (2.5, 97.5))
    return np.sqrt(ms[:, 0].mean() / ms[:, 1].mean()), low, high


def main():
    table = {(r['candidate'], r['model']): float(r['rms_db']) for r in read('e2_narrowing') if r['damping'] == 'own' and r['output'] == 'stress'}
    print('Article table. SIMULATED stress error, dB rms, the article with its own damping\n')
    for kind, text in (('C0', 'SRS at each control, scattered solver'), ('P0', 'SRS at each control, aligned pulses'),
                       ('C0q', 'SRS at each control, scattered solver, richer wavelets'), ('C2', 'Pair limits added, scattered solver, richer wavelets')):
        print(f'  {text:56s}', *(f'{table[kind, m]:6.2f}' for m in NAMES))
    e2, e2b = read('sets_e2'), read('sets_e2b')
    print('\nRatios of stress error, with 95 percent intervals')
    for rows, a, b, damping, text in (
            (e2, 'C1', 'C0', 'own', 'one delay and sign a control, over SRS alone'), (e2, 'C5', 'C0', 'own', 'energy centroid, over SRS alone'),
            (e2, 'C2', 'C0q', 'own', 'pairs, over SRS alone with richer wavelets'), (e2, 'C2', 'floor', 'own', 'pairs, over the floor'),
            (e2, 'P0', 'C0', 'own', 'aligned pulses, over the scattered solver'), (e2, 'P0', 'C0', 'matched', 'the same, damping of the SRS (Q 10)'),
            (e2b, 'C2d', 'C2', 'own', 'pairs with low band, over pairs'), (e2b, 'C2d', 'C0', 'own', 'pairs with low band, over SRS alone'),
            (e2b, 'C2dq', 'C0dq', 'own', 'both extensions, pairs over controls'), (e2b, 'C2dq', 'C0', 'own', 'pairs with both, over SRS alone'),
            (e2b, 'C2dq', 'floordq', 'own', 'pairs with both, over the floor'), (e2b, 'C0', 'floordq', 'own', 'SRS alone, over the same floor')):
        print(f'  {text:46s}', ' | '.join('{}: {:.2f} ({:.2f} to {:.2f})'.format(NAMES[m], *ratio(rows, m, a, b, damping)) for m in NAMES))
    screened = [r for r in e2 if r['damping'] == 'own' and r['output'] == 'stress' and r['candidate'] != 'P0']
    aligned = [float(r['own_spec_rms_db']) for r in e2 if r['damping'] == 'own' and r['output'] == 'stress' and r['candidate'] == 'P0']
    print(f'\nPulse sets tried {len(screened)}, made {sum(r["made"] == "1" for r in screened)}; aligned sets {len(aligned)}, farthest from its SRS {max(aligned):.2f} dB rms')
    for m in NAMES:
        r = [q for q in read('aligned_channels') if q['model'] == m]
        print(f'  aligned channels supplied by the study\'s solver, {NAMES[m]}: {sum(int(q["made_by_study_solver"]) for q in r)} of {sum(int(q["channels"]) for q in r)}')
    for m in ('A', 'B0'):
        r = [q for q in read('sets_e3') if (q['experiment'], q['model'], q['specification'], q['output']) == ('E3', m, 'C2', 'stress')]
        print(f'  limits from several events, {NAMES[m]}: {sum(q["made"] == "1" for q in r)} of {len(r)} sets, worst point averages {np.mean([float(q["own_spec_worst_db"]) for q in r]):.1f} dB')


if __name__ == '__main__':
    main()
