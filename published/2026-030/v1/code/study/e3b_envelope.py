"""E3b: E3 with the extended specifications (two octaves below the band, and Q 50 beside Q 10), on new draws of
12 events (seed 52), against the same 200 held-out events. Usage: e3b_envelope.py MODEL draw ..."""
import sys
from cand import *
from e2b_extended import Wide, set_to, VARIANTS
from hertzforge.core.field_limit import tolerance_factor
name = sys.argv[1]; m = model(name); g = m.g; w = Wide(g, *VARIANTS['dq']); narrow = Wide(g, False, ())
flat = lambda r: np.concatenate([db(r['stress']), db(r['acc'])])
p95 = np.percentile(np.load(f'{WORK}/e3_held_{name}.npy'), 95, 0); k = tolerance_factor(12, 0.95, 0.50); P, _ = pair_rows(6)
limit = lambda T: 10 ** ((T.mean(0) + k * T.std(0, ddof=1)) / 20)
for draw in map(int, sys.argv[2:]):
    xs = [m.event(np.random.default_rng([52, draw, i]))[0] for i in range(12)]; out, meta = {}, []
    for label, grid_ in (('', narrow), ('dq', w)):
        r = [grid_.osc(x) for x in xs]; lim = limit(np.array([db(np.abs(a).max(-1)) for a in r])); one = np.ones((len(grid_.f), 6))
        T = limit(np.array([db(combo(a, scaled(P, lim))) for a in r]))
        out['over' + label], out['under' + label] = np.maximum(T[:, ::2], T[:, 1::2]) > 2, (T[:, ::2] + T[:, 1::2]) < 2
        for kind, target in (('C0', one), ('C2', np.concatenate([one, T], 1))):
            for j in range(6):
                made = set_to(grid_, kind, None, np.random.default_rng([53, draw, j]), target=target, S=lim)
                if made is None: meta.append((kind + label, j, np.nan, np.nan)); continue
                out[f'{kind}{label}_{j}'] = flat(m.lab(made.x)) - p95; meta.append((kind + label, j, made.rms, made.worst))
            print(name, draw, kind + label, np.round(meta[-1][2:], 2), flush=True)
    np.savez_compressed(f'{WORK}/x3_{name}_{draw}.npz', meta=np.array(meta, dtype=object).astype(str), n_stress=240 if name == 'A' else 96, **out)
