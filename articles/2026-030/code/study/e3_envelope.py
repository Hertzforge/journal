"""E3: P95/50 limits over 12 events for the channels alone and with pair sums and differences; pulse sets made
to each; interior peaks against the 95th percentile of 200 other events. Usage: e3_envelope.py MODEL draw ..."""
import sys, time
from cand import *
from hertzforge.core.field_limit import tolerance_factor
EVENTS, HELD, MEMBERS = 12, 200, 6
name = sys.argv[1]; m = model(name); g = m.g
flat = lambda r: np.concatenate([db(r['stress']), db(r['acc'])])
held = f'{WORK}/e3_held_{name}.npy'
if not os.path.exists(held):
    np.save(held, np.array([flat(m.lab(m.event(np.random.default_rng([31, i]))[0])) for i in range(HELD)]))
H = np.load(held); p95 = np.percentile(H, 95, 0); k = tolerance_factor(EVENTS, 0.95, 0.50); P, tag = pair_rows(6)
for draw in map(int, sys.argv[2:]):
    xs = [m.event(np.random.default_rng([32, draw, i]))[0] for i in range(EVENTS)]; own = np.array([flat(m.lab(x)) for x in xs]); out, meta = {}, []
    L = np.array([db(g.srs(x)) for x in xs]); lim = 10 ** ((L.mean(0) + k * L.std(0, ddof=1)) / 20)
    U = np.concatenate([scaled(np.eye(6), lim), scaled(P, lim)], 1); T = np.array([db(combo(g.osc(x), U)) for x in xs])
    tol = 10 ** ((T.mean(0) + k * T.std(0, ddof=1)) / 20); env = 10 ** (T.max(0) / 20)
    plus, minus = tol[:, 6::2], tol[:, 7::2]
    out.update(tol=tol, env=env, p95=p95, own=own, over_sum=np.maximum(plus, minus) > 2, under=(plus + minus) < 2)
    for kind, Q, tg in (('C0', U[:, :6], tol[:, :6]), ('C2', U, tol), ('C2env', U, env), ('C0env', U[:, :6], env[:, :6])):
        for j in range(MEMBERS):
            made = make(kind[:2], m, None, rng=np.random.default_rng([33, draw, j]), tries=2, U=Q, target=tg, S=lim)
            if made is None: meta.append((kind, j, np.nan, np.nan, np.nan)); continue
            a = flat(m.lab(made.x))
            out[f'{kind}_{j}'] = a - p95; out[f'{kind}_{j}_err'] = made.err; meta.append((kind, j, made.rms, made.worst, np.abs(made.x).max()))
        print(name, draw, kind, np.round(meta[-1][2:], 2), flush=True)
    out['P0_0'] = flat(m.lab(package_pulse(g, lim))) - p95
    np.savez_compressed(f'{WORK}/e3_{name}_{draw}.npz', meta=np.array(meta, dtype=object).astype(str), n_stress=240 if name == 'A' else 96, **out)
