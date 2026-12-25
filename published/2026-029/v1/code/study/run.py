"""Main experiment: `run.py STRUCTURE [WORKERS] [FLIGHTS]`. One npz of scores a structure, on local disk. SIMULATED.

A flight is a seed: its unit, loads, gauge reading and random layout. Every condition of a flight shares its loads.
"""
import sys
import time
from multiprocessing import get_context

import numpy as np

import core
import models

COUNTS = (2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 30)
SOME = (2, 3, 4, 6, 8, 12, 16, 24, 30)
FEW = (3, 4, 6, 8, 12, 16, 24)
BY_LINE = ('exact', 'medium', 'large', 'half', 'plate')       # conditions also scored line by line
FLOOR = core.FLOOR
FIRST, VIRTUAL, NV = 1000, 5000, 12
# condition: (unit level, noise and reading errors, counts, layouts, fits, predicted by virtual flights)
ALL = ('ei', 'stress', 'random')
CONDITIONS = {
    'exact': ('none', False, COUNTS, (*ALL, 'ei_band'), core.FITS, False),
    'noise': ('none', True, SOME, ALL, ('f1.5', 'prior'), False),
    'small': ('small', True, SOME, ALL, ('f1.5', 'prior'), True),
    'medium': ('medium', True, COUNTS, (*ALL, 'ei_band'), core.FITS, True),
    'large': ('large', True, SOME, ALL, ('f1.5', 'prior'), True),
    'lost': ('medium', True, FEW, ALL, ('f1.5', 'prior'), False),
    'half': ('medium', True, FEW, ALL, ('f1.5', 'prior'), False),
    'uni_channels': ('medium', True, FEW, ('ei', 'random'), ('f1.5', 'prior'), False),
    'uni_places': ('medium', True, SOME, ('ei', 'random'), ('f1.5', 'prior'), False),
    'plate': ('none', True, SOME, ('ei', 'random'), ('f1.5', 'prior'), False),
}
KEYS = ('condition', 'seed', 'layout', 'count', 'channels', 'fit', 'band')
G = {}


def setup(name):
    st = models.structure(name)
    G.update(st=st, md=st.model, pr=core.Prior(st, st.model), lay={}, virt=[], cache={})
    bands = core.bands_of(st)
    order = core.by_stress(st, st.model, G['pr'], max(COUNTS))
    for n in COUNTS:
        G['lay'][('stress', n)] = core.triax(order[:n])
        G['lay'][('ei', n)] = core.by_ei(st, st.model, n)
        for b, (_k, lo, hi) in enumerate(bands):
            G['lay'][('ei_band', n, b)] = core.by_ei(st, st.model, n, band=(lo, hi))
        G['lay'][('uni', n)] = core.by_ei(st, st.model, n, uniaxial=True)
    for n in FEW:
        G['lay'][('uni', 3 * n)] = core.by_ei(st, st.model, 3 * n, uniaxial=True)
    if name == 'barc':
        G['plate'] = st.plate()
        G['plate_pr'] = core.Prior(st, G['plate'])
        for n in COUNTS:
            G['lay'][('plate', n)] = core.by_ei(st, G['plate'], n)
    for v in range(NV):
        u = st.unit('medium', VIRTUAL + v)
        fl = core.Flight(st, u, np.random.default_rng([VIRTUAL + v, 2]))
        tr = core.Truth(st, fl)
        G['virt'].append((v, u, fl, tr))


def fitted(md, pr, dofs, fit, only, key):
    if key not in G['cache']:
        G['cache'][key] = core.Fitted(G['st'], md, pr, dofs, fit, only=only)
    return G['cache'][key]


def predict(fitted, dofs, key):
    """80th percentile over the virtual flights of the level and the stress error"""
    if key in G['cache']:
        return G['cache'][key]
    got = np.stack([core.score(G['st'], G['md'], fl, tr, fitted, dofs, core.reading(
        u, dofs, np.random.default_rng([VIRTUAL + v, 3])), FLOOR * fl.mean, full=False)[:, [0, 3]]
        for v, u, fl, tr in G['virt']])
    out = np.percentile(got, 80, axis=0)
    G['cache'][key] = out
    return out


def kept(name, seed):
    return models.WORK / 'flights' / f'{name}_{seed}.npz'


def flight(seed):
    """one flight, saved when done; read back if an earlier run saved it"""
    path = kept(G['st'].name, seed)
    if path.exists():
        z = np.load(path)
        return z['keys'], z['rows']
    got = score_flight(seed)
    part = path.with_suffix('.part.npz')
    np.savez_compressed(part, keys=got[0], rows=got[1])
    part.rename(path)
    return got


def score_flight(seed):
    st = G['st']
    flights = {}
    keys, rows = [], []
    for ci, (name, (level, dirty, counts, layouts, fits, virtual)) in enumerate(CONDITIONS.items()):
        if name == 'plate' and 'plate' not in G:
            continue
        md, pr = (G['plate'], G['plate_pr']) if name == 'plate' else (G['md'], G['pr'])
        if level not in flights:
            fl = core.Flight(st, st.unit(level, seed), np.random.default_rng([seed, 2]))
            flights[level] = (fl, core.Truth(st, fl))
        fl, tr = flights[level]
        noise = FLOOR * fl.mean if dirty else 0.0
        for li, layout in enumerate((*ALL, 'ei_band')):
            if layout not in layouts:
                continue
            for n in counts:
                rng = np.random.default_rng([seed, 4, n])
                if layout == 'random':
                    if name.startswith('uni'):
                        dofs = np.sort(rng.choice(3 * len(md.c), n if name == 'uni_places' else 3 * n, replace=False))
                    else:
                        dofs = core.triax(rng.choice(len(md.c), n, replace=False))
                    places = [(None, dofs)]
                elif layout == 'ei_band':
                    places = [(b, G['lay'][('ei_band', n, b)]) for b in range(len(fl.where))]
                elif name.startswith('uni'):
                    places = [(None, G['lay'][('uni', n if name == 'uni_places' else 3 * n)])]
                else:
                    places = [(None, G['lay'][('plate' if name == 'plate' else layout, n)])]
                for only, dofs in places:
                    planned = dofs
                    if name == 'lost':
                        gone = rng.choice(np.unique(dofs // 3))
                        dofs = dofs[dofs // 3 != gone]
                    seen = core.reading(fl.unit, dofs, np.random.default_rng([seed, 3]),
                                        *((0.03, 3.0) if dirty else (0.0, 0.0)))
                    if name == 'half':
                        seen = seen.copy()
                        seen[rng.integers(len(dofs))] *= 0.5
                    for fit in (('f1.5',) if only is not None else fits if layout == 'ei' else ('f1.5', 'prior')):
                        key = (layout, seed if layout == 'random' or name == 'lost' else 0, n, fit, only,
                               name if name in ('lost', 'uni_channels', 'uni_places', 'plate') else '')
                        f = fitted(md, pr, dofs, fit, only, key)
                        r = core.score(st, md, fl, tr, f, dofs, seen, noise,
                                       by_lines=name in BY_LINE and fit in ('f1.5', 'prior'))
                        p = np.full((len(r), 2), np.nan)
                        if virtual and only is None and fit in ('f1.5', 'prior'):
                            p = predict(f, dofs, ('virtual', *key))
                        for b in range(len(r)) if only is None else (only,):
                            keys.append((ci, seed, li, n, len(planned), core.FITS.index(fit), b))
                            rows.append((*r[b], *p[b]))
    G['cache'] = {k: v for k, v in G['cache'].items() if seed not in k}
    return np.array(keys, np.int32), np.array(rows, np.float32)


def main():
    name = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    flights = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    t = time.time()
    (models.WORK / 'flights').mkdir(parents=True, exist_ok=True)
    setup(name)                          # fails here, once, and not in every worker
    print(name, 'set up', f'{time.time() - t:.0f} s', flush=True)
    with get_context('fork').Pool(workers) as pool:
        done = []
        for k, got in enumerate(pool.imap(flight, range(FIRST, FIRST + flights))):
            done.append(got)
            print(name, k + 1, 'of', flights, f'{time.time() - t:.0f} s', flush=True)
    np.savez_compressed(models.WORK / f'run_{name}.npz', keys=np.concatenate([d[0] for d in done]),
                        rows=np.concatenate([d[1] for d in done]), conditions=np.array(list(CONDITIONS)))


if __name__ == '__main__':
    main()
