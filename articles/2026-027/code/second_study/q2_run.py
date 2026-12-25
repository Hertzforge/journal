"""The second study's scored runs. python q2_run.py <model> <seed> [quick]; writes results/run_<model>_<seed>.json."""
import json, sys, time
from pathlib import Path
import numpy as np
import q2_core as c
import q2_models as m

NS, RECORDS = (2, 3, 4, 6, 8, 12), (3, 5, 10, 30)
RESULTS = Path(__file__).parent / 'results'
db = lambda x: 10 * np.log10(x)
WIDTH = np.gradient(m.F)


def transmission(Hc, Hy, n):
    """The lab rows t for n controls and the first min(n, available) shakers, by the package's Tikhonov
    weight (0.001 of the largest squared singular value)."""
    s = min(n, 6, Hc.shape[2])
    h = Hc[:, :n, :s]
    hh = np.conj(np.swapaxes(h, 1, 2))
    top = np.linalg.svd(h, compute_uv=False)[:, 0]
    return Hy[:, :, :s] @ np.linalg.solve(hh @ h + 1e-3 * top[:, None, None] ** 2 * np.eye(s), hh)


def score(q, q95, families, field=None):
    """Achieved confidence and margin of responses q (trials, lines, rows) against the population's
    95th percentile, by family."""
    out = {}
    ok, margin = q >= q95, db(q / q95)
    band = np.einsum('l,tlk->tk', WIDTH, q) if field else None
    for name, at in families.items():
        o, g = ok[..., at], margin[..., at]
        cell = o.mean(0)
        out[name] = {
            'confidence': float(o.mean()), 'worst_quantity': float(o.mean((0, 1)).min()),
            'best_quantity': float(o.mean((0, 1)).max()),
            'cells_under_half': float((cell < 0.5).mean()), 'cells_under_tenth': float((cell < 0.1).mean()),
            'margin_db': [float(v) for v in np.percentile(g, [5, 50, 95])],
            'band_confidence': float((band[:, at] >= field['band'][at]).mean()) if field else None,
            'band_margin_db': [float(v) for v in np.percentile(db(band[:, at] / field['band'][at]), [5, 50, 95])]
            if field else None}
    return out


def content(E, evaluation, lines):
    """The share of new flights each envelope dominates: (trials, lines)."""
    out = np.empty((len(E), len(lines)))
    for a, l in enumerate(lines):
        L = np.linalg.cholesky(c.loaded(E[:, l], 1e-9))
        G = np.linalg.solve(L[:, None], evaluation[None, :, l])
        lam = np.linalg.svd(G, compute_uv=False)[..., 0] ** 2
        out[:, a] = (lam <= 1 + 1e-6).mean(1)
    return out


def draw(rng, shape, N, per_unit=1):
    """N records' indices: one flight from each of N units, or `per_unit` from each of fewer."""
    units = rng.choice(shape[0], N // per_unit, replace=False)
    return [(u, k) for u in units for k in rng.choice(shape[1], per_unit, replace=False)]


def short(v):
    """Six figures are enough for a score, and keep the files small."""
    if isinstance(v, dict):
        return {k: short(x) for k, x in v.items()}
    return [short(x) for x in v] if isinstance(v, list) else float(f'{v:.6g}') if isinstance(v, float) else v


def main(kind, seed, quick=False):
    model, pool, ev, true_y = m.fleet(kind, seed)
    records = c.estimates(pool, seed)
    E12 = ev.reshape(-1, *ev.shape[2:])
    trials = 20 if quick else 200
    wide = np.random.default_rng([7, 7])
    unit = (wide.standard_normal((40, 12)) + 1j * wide.standard_normal((40, 12)))
    result = {'model': model.name, 'seed': seed, 'trials': trials, 'lines': len(m.F),
              'evaluation_flights': len(E12), 'rows': [], 'population': []}
    saved = RESULTS / f'run_{kind}{m.TAG}_{seed}.json'
    if saved.exists() and not quick:                        # every cell has its own random stream, so a stopped run resumes
        held = json.loads(saved.read_text())
        result = held if held['trials'] == trials else result
    done = {(r['n'], r['N'], r['per_unit']) for r in result['rows']}
    started = time.time()
    for n in ((3, 6) if quick else (NS if not m.TAG else (6,))):
        cells = [(N, 1) for N in ((10,) if quick or m.TAG else RECORDS)] + ([(8, 1), (8, 4)] if n == 6 and kind != 'synthetic' else [])
        cells = [x for x in cells if (n, *x) not in done]
        if not cells:
            continue
        result['population'] = [r for r in result['population'] if r['n'] != n]
        X = E12[:, :, :n]
        level = np.sum(np.abs(X) ** 2, -1)
        mean, lim = level.mean(0), np.percentile(level, 95, axis=0)
        eye = np.broadcast_to(np.eye(n), (len(m.F), n, n))
        rand = unit[:, :n] / np.linalg.norm(unit[:, :n], axis=1, keepdims=True) / np.sqrt(mean)[:, None]
        parts, fam, at = [eye, rand], {'controls': range(0, n), 'random': range(n, n + 40)}, n + 40
        pairs = [(i, j) for i in range(n) for j in range(i)]
        base = n + 40 + len(pairs)
        parts.append(np.array([eye[:, i] - eye[:, j] for i, j in pairs]).transpose(1, 0, 2))
        fam['differences'] = range(at, base); at = base
        if model.Hc is not None:
            parts.append(transmission(model.Hc, model.Hy, n))
            for name, size in (('design', m.NDESIGN), ('accelerations', m.NACC), ('stresses', m.NSTRESS)):
                fam[name] = range(at, at + size); at += size
            fam['held_out'] = [*fam['accelerations'], *fam['stresses']]
            T_set = np.concatenate([eye, parts[-1][:, :m.NDESIGN]], 1)
            bad = transmission(*model.wrong, n)
            T_bad = np.concatenate([eye, bad[:, :m.NDESIGN]], 1)
        else:
            fam['held_out'] = fam['random']                 # nothing was built on them
            T_set = T_bad = np.concatenate([eye, rand[:, :0]], 1)
        fam = {k: np.array(v) for k, v in fam.items()}
        T = np.concatenate(parts, 1).astype(complex)
        # the population of each judged quantity, over the evaluation flights
        pop = np.concatenate([np.sum(np.abs(T @ x) ** 2, -1)[None] for x in X])       # flights, lines, rows
        q95, band = np.percentile(pop, 95, axis=0), np.percentile(np.einsum('l,flk->fk', WIDTH, pop), 95, axis=0)
        truth = {'band': band}
        if model.Hc is not None:                                       # judged by the field's own response
            y = true_y.reshape(-1, len(m.F), true_y.shape[-1])
            f95 = q95.copy(); f95[:, base:] = np.percentile(y, 95, axis=0)
            fband = band.copy(); fband[base:] = np.percentile(np.einsum('l,flk->fk', WIDTH, y), 95, axis=0)

        # ---- the population known: what each definition covers with no sampling error
        S0 = sum(c.gram(x.astype(complex)) for x in X) / len(X)
        unitdiag = lambda s: s / np.sqrt(mean[:, :, None] * mean[:, None, :])
        scale = np.sqrt(lim)
        ideal = {'rebuild': unitdiag(S0) * scale[:, :, None] * scale[:, None, :],
                 'annex_3db': 10 ** 0.3 * S0, 'average': S0,
                 'levels_bound': n * eye * np.percentile(level, 100 * (1 - 0.05 / n), axis=0)[:, :, None]}
        for name, load in (('scaled', 0.0), ('scaled_loaded', 0.1)):
            M = c.loaded(S0, load + (c.FLOOR if not load else 0))
            L = np.linalg.cholesky(M)
            lam = np.array([np.linalg.svd(np.linalg.solve(L, x), compute_uv=False)[:, 0] ** 2 for x in X])
            ideal[name] = np.percentile(lam, 95, axis=0)[:, None, None] * M
        if kind != 'synthetic':
            rows = np.r_[fam['controls'], fam['design']]
            ideal['response_set'], _ = c.response_set(None, T_set, limits=q95[:, rows], average=c.loaded(S0, c.FLOOR))
        ref = np.linalg.eigvalsh(ideal['rebuild'] / scale[:, :, None] / scale[:, None, :])[:, -1]

        def cost(E):
            d = E / scale[:, :, None] / scale[:, None, :]
            return {'trace_db': float(np.median(db(c.diag(d).mean(-1)))),
                    'largest_eigenvalue_db': float(np.median(db(np.linalg.eigvalsh(d)[..., -1] / ref)))}

        for name, E in ideal.items():
            q = c.response(E, T)
            share = (pop <= q).mean(0)
            row = {'n': n, 'method': name, **cost(E)}
            for key, at_ in fam.items():
                s, g = share[:, at_], db(q / q95)[:, at_]
                row[key] = {'content_p5_p50_p95': [float(v) for v in np.percentile(s, [5, 50, 95])],
                            'content_mean': float(s.mean()), 'cells_under_90': float((s < 0.90).mean()),
                            'margin_db': [float(v) for v in np.percentile(g, [5, 50, 95])]}
            result['population'].append(row)

        # ---- the trials
        for N, per in cells:
            rng = np.random.default_rng([seed, n, N, per])
            idx = [draw(rng, pool.shape, N, per) for _ in range(trials)]
            S = np.array([[c.matrices(records[i], n) for i in one] for one in idx])
            made, notes = {}, {}
            made['rebuild'], notes['rebuild'] = c.package(S, m.F, 'limit_rebuild')
            made['rebuild_kept'], notes['rebuild_kept'] = c.package(S, m.F, 'limit_rebuild', coherence_confidence=None)
            made['annex_3db'], notes['annex_3db'] = c.package(
                S, m.F, 'annex', exponent=7.0, service_seconds=1.0, test_seconds=1.0, margin_db=3.0)
            made['average'] = S.mean(1)
            made['scaled'] = c.scaled(S)
            made['scaled_loaded'] = c.scaled(S, 0.1)
            made['levels_bound'] = c.levels_bound(S)
            if kind != 'synthetic':
                made['response_set'], w = c.response_set(S, T_set); notes['response_set'] = {'shortfall_db': w}
                made['response_set_wrong_model'], w = c.response_set(S, T_bad)
                notes['response_set_wrong_model'] = {'shortfall_db': w}
            part = slice(0, None, 4)
            some = 10 if quick else 100
            lt, gap = c.least_trace(S[:some, :, part])
            notes['least_trace'] = {'gap_db_median_worst': [float(np.nanmedian(gap)), float(np.nanmax(gap))],
                                    'uncertified_share': float(np.isnan(gap).mean())}
            at10 = np.arange(4, len(m.F), 8)
            flights = np.random.default_rng([seed, 5]).choice(len(X), 200, replace=False)
            for name, E in {**made, 'least_trace': lt}.items():
                sub = part if name == 'least_trace' else slice(None)
                q = c.response(E, T[sub])
                full = name != 'least_trace'
                row = {'n': n, 'N': N, 'per_unit': per, 'method': name, **notes.get(name, {})}
                d = E / scale[sub][:, :, None] / scale[sub][:, None, :]
                row['trace_db'] = float(np.median(db(c.diag(d).mean(-1))))
                row['largest_eigenvalue_db'] = float(np.median(db(np.linalg.eigvalsh(d)[..., -1] / ref[sub])))
                row['least_eigenvalue_relative'] = float((np.linalg.eigvalsh(d)[..., 0] / np.linalg.eigvalsh(d)[..., -1]).min())
                row['same_path'] = score(q, q95[sub], fam, truth if full else None)
                if model.Hc is not None and full:
                    row['field'] = score(q, f95, fam, {'band': fband})
                e10 = lt[:, 1::2] if not full else E[:some][:, at10]
                x10 = X[flights][:, part][:, 1::2] if not full else X[flights][:, at10]
                cover = content(e10, x10.astype(complex), range(10))
                row['dominated'] = {'content_median': float(np.median(cover)), 'content_mean': float(cover.mean()),
                                    'confidence_95': float((cover >= 0.95).mean())}
                result['rows'].append(row)
            print(kind, seed, 'n', n, 'N', N, per, round(time.time() - started), 's', flush=True)
            path = m.WORK / f'quick_{kind}.json' if quick else saved
            part_file = m.WORK / f'{path.name}.part'
            part_file.write_text(json.dumps(short(result))); path.write_text(part_file.read_text()); part_file.unlink()


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), 'quick' in sys.argv)
