"""Reads the study's run files (Q5_WORK) and writes one row a pulse set to ../../data: sets_e2.csv,
sets_e2b.csv, sets_e3.csv and aligned_channels.csv. Runs no simulation. SIMULATED results.

mean_square_db2 and mean_db are over the interior outputs of one pulse set. For the aligned pulses (P0) the
run file holds, in place of the worst point, the number of the six channels the package made itself."""
import csv, glob, os
import numpy as np
WORK = os.environ.get('Q5_WORK', 'work')
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data')


def files(run, model):
    for path in sorted(glob.glob(f'{WORK}/{run}_{model}_*.npz')):
        yield int(path.rsplit('_', 1)[1][:-4]), np.load(path, allow_pickle=True)


def write(name, rows):
    with open(os.path.join(DATA, name + '.csv'), 'w', newline='') as h:
        w = csv.DictWriter(h, rows[0].keys()); w.writeheader(); w.writerows(rows)


def value(text):
    return '' if text == 'nan' else round(float(text), 4)


def parts(f, key):
    n = int(f['n_stress'])
    return (('stress', f[key][:n]), ('acc', f[key][n:])) if key in f.files else (('stress', None), ('acc', None))


def sets(run, tails):
    rows = []
    for model in ('A', 'B0', 'B1'):
        for event, f in files(run, model):
            for m in f['meta']:
                for tail, damping in tails:
                    for output, e in parts(f, f'{m[0]}_{m[1]}{tail}'):
                        rows.append(dict(model=model, event=event, candidate=m[0], set=m[1], damping=damping, output=output, made=int(e is not None),
                                         mean_square_db2='' if e is None else round(float(np.mean(e ** 2)), 6), mean_db='' if e is None else round(float(np.mean(e)), 6),
                                         own_spec_rms_db=value(m[2]), own_spec_worst_db='' if m[0] == 'P0' else value(m[3])))
    return rows


if __name__ == '__main__':
    write('sets_e2', sets('e2', (('_own', 'own'), ('_matched', 'matched'))))
    write('sets_e2b', sets('x2', (('', 'own'),)))
    rows = []
    for experiment, run in (('E3', 'e3'), ('E3b', 'x3')):
        for model in ('A', 'B0'):
            for draw, f in files(run, model):
                for m in f['meta']:
                    for output, e in parts(f, f'{m[0]}_{m[1]}'):
                        rows.append(dict(experiment=experiment, model=model, draw=draw, specification=m[0], set=m[1], output=output, made=int(e is not None),
                                         coverage='' if e is None else round(float(np.mean(e >= 0)), 6), own_spec_rms_db=value(m[2]), own_spec_worst_db=value(m[3])))
    write('sets_e3', rows)
    write('aligned_channels', [dict(model=model, event=event, channels=6, made_by_package=int(float(m[3])), made_by_study_solver=6 - int(float(m[3])))
                               for model in ('A', 'B0', 'B1') for event, f in files('e2', model) for m in f['meta'] if m[0] == 'P0'])
