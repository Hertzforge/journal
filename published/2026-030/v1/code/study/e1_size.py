"""E1: how much the interior moves when every channel's SRS is held exactly and only delays and signs change."""
import sys
from cand import *
MS, EVENTS, MEMBERS = 2.0, 4, 120


def spread(E):
    """Over outputs: the median and 95th percentile output's 5 to 95 percent range, and the largest full range."""
    r = np.percentile(E, 95, 0) - np.percentile(E, 5, 0)
    return dict(range_median=np.median(r), range_p95=np.percentile(r, 95), full_max=np.max(E.max(0) - E.min(0)))


def main(name):
    m = model(name); g = m.g; rows = []; tol = []
    for e in range(EVENTS):
        x, _ = m.event(np.random.default_rng([11, e])); S = g.srs(x); field = x
        kinds = {'field waveforms': field, 'package, compact': package_pulse(g, S), 'package, duration held': package_pulse(g, S, 0.030)}
        for label, x in kinds.items():
            for what in ('delay and sign', 'delay only', 'sign only'):
                rng = np.random.default_rng([12, e]); res = {'stress': [], 'acc': []}
                for _ in range(MEMBERS if what == 'delay and sign' else MEMBERS // 2):
                    d = rng.integers(0, int(2 * MS * 1e-3 * g.fs) + 1, 6) if 'delay' in what else np.zeros(6, int)
                    s = rng.choice((-1, 1), 6) if 'sign' in what else np.ones(6)
                    r = m.lab(shift(x, d, s))
                    for k in res: res[k].append(db(r[k]))
                for k in res: rows.append(dict(model=name, event=e, pulses=label, change=what, output=k, **spread(np.array(res[k]))))
        ref = m.lab(field)
        for ms in (0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0):
            rng = np.random.default_rng([13, e]); E = []
            for _ in range(30):
                r = m.lab(shift(field, np.round(rng.uniform(-ms, ms, 6) * 1e-3 * g.fs).astype(int), np.ones(6))); E.append(db(r['stress'] / ref['stress']))
            tol.append(dict(model=name, event=e, delay_ms=ms, rms_db=np.sqrt(np.mean(np.square(E))), p95_abs_db=np.percentile(np.abs(E), 95)))
        print(name, e, flush=True)
    json.dump(dict(size=rows, delay=tol), open(f'{WORK}/e1_{name}.json', 'w'), default=float)


for n in sys.argv[1:]: main(n)
