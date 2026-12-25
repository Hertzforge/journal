"""E2: pulse sets made to each candidate specification of one event, judged inside against the event's own
waveforms in the same lab. Usage: e2_narrow.py MODEL event ..."""
import sys, time
from cand import *
MEMBERS = 6
name = sys.argv[1]; m = model(name); g = m.g
stiff = {'own': m, 'matched': ModelA(zeta=srs.damping_for(g.q)) if name == 'A' else ModelB(int(name[1:]), zeta=srs.damping_for(g.q))}
for e in map(int, sys.argv[2:]):
    x, field = m.event(np.random.default_rng([21, e])); S = g.srs(x); r = g.osc(x); t = time.time()
    ref = {z: k.lab(x) for z, k in stiff.items()}; out, meta = {}, []
    probe = np.random.default_rng(78).normal(size=(200, 6)); probe = scaled(probe / np.linalg.norm(probe, axis=1, keepdims=True), S); at = combo(r, probe)
    P, tag = pair_rows(6); pm = combo(r, scaled(P, S))
    coh = np.stack([(pm[:, i] ** 2 - pm[:, i + 1] ** 2) / 4 for i in range(0, len(P), 2)], 1)
    M = np.zeros((len(g.f), 6, 6)); M[:] = np.eye(6)
    for i in range(0, len(P), 2):
        a, b, _ = tag[i]; M[:, a, b] = M[:, b, a] = coh[:, i // 2]
    u = probe * S[:, None, :]; guess = np.sqrt(np.maximum(np.einsum('fci,fij,fcj->fc', u, M, u), 1e-6))
    out['predict'] = db(guess / at); out['alone'] = db(np.linalg.norm(u, axis=2) / at); out['coh'] = coh; out['par'] = (pm[:, ::2] ** 2 + pm[:, 1::2] ** 2) / 4
    for z in stiff: out[f'field_{z}'] = np.concatenate([db(ref[z][k] / field[k]) for k in ('stress', 'acc')])
    kinds = [c for c in CANDS if c != 'C3o' or name == 'A'] + ['floor', 'P0']
    for kind in kinds:
        for k in range(1 if kind == 'P0' else MEMBERS):
            rng = np.random.default_rng([22, e, k]); base = ref
            if kind == 'P0':
                said = []; y = package_pulse(g, S, said=said); rms, worst = np.sqrt(np.mean([s[1] ** 2 for s in said])), float(sum(s[0] == 'package' for s in said))
            elif kind == 'floor':       # one waveform in fixed proportion on every channel
                c = np.random.default_rng([23, e]).choice((-1, 1), 6) * np.sqrt(np.mean(S ** 2, 0)) / np.sqrt(np.mean(S[:, 0] ** 2))
                one = x[:1]; s1 = g.srs(one); made = make('C0', m, one, rng=rng); y = c[:, None] * made.x; rms, worst = made.rms, made.worst
                base = {z: q.lab(c[:, None] * one) for z, q in stiff.items()}
            else:
                made = make(kind, m, x, rng=rng)
                if made is None: meta.append((kind, k, np.nan, np.nan, np.nan)); continue
                y, rms, worst = made.x, made.rms, made.worst
            for z, q in stiff.items():
                a = q.lab(y); out[f'{kind}_{k}_{z}'] = np.concatenate([db(a[i] / base[z][i]) for i in ('stress', 'acc')])
            if kind not in ('floor',): out[f'{kind}_{k}_dirs'] = db(combo(g.osc(y), probe) / at)
            meta.append((kind, k, rms, worst, float(np.abs(y).max() / np.abs(x).max())))
        print(name, e, kind, round(time.time() - t), 's', np.round(meta[-1][2:], 2), flush=True)
    np.savez_compressed(f'{WORK}/e2_{name}_{e}.npz', meta=np.array(meta, dtype=object).astype(str), n_stress=len(field['stress']), **out)
