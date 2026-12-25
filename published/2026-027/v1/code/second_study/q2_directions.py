"""Where the limit rebuild stops covering, with the population known (exploratory: designed after a short check run).

For each fleet, the population's own per-channel 95th percentiles are put on its average coherence and phase, and the share of
new flights under the result is read along each eigenvector of the average (channels scaled to one level): from the strongest
motion to the weakest. A sweep on the synthetic fleet then changes how much of the variation is a flight's pattern and how much
its overall level. Seed 1, or the seed given (structures only). Writes results/directions.json."""
import json, os, sys
from pathlib import Path
import numpy as np
import q2_core as c, q2_models as m
from q2_run import transmission

HERE = Path(__file__).parent
db = lambda x: 10 * np.log10(x)
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 1


def read(X, n, T=None):
    """X (flights, lines, n, r). Shares and margins of the population's rebuild."""
    X = X[:, :, :n].astype(complex)
    level = np.sum(np.abs(X) ** 2, -1)
    S0 = sum(c.gram(x) for x in X) / len(X)
    d = np.sqrt(level.mean(0)); s = np.sqrt(np.percentile(level, 95, axis=0))
    C = S0 / (d[:, :, None] * d[:, None, :])
    E = C * s[:, :, None] * s[:, None, :]
    w, V = np.linalg.eigh(C)
    t = (np.conj(np.swapaxes(V, 1, 2)) / d[:, None, :])[:, ::-1]              # strongest first
    q = c.response(E, t)
    pop = np.array([np.sum(np.abs(t @ x) ** 2, -1) for x in X])
    L = np.linalg.cholesky(c.loaded(E, 1e-9))
    lam = np.array([np.linalg.svd(np.linalg.solve(L, x), compute_uv=False)[:, 0] ** 2 for x in X])
    out = {'strength_db': db(np.maximum(np.median(w[:, ::-1], 0), 1e-12)).round(1).tolist(),
           'content_median': np.median((pop <= q).mean(0), 0).round(3).tolist(),
           'content_p5': np.percentile((pop <= q).mean(0), 5, axis=0).round(3).tolist(),
           'margin_db_median': np.median(db(q / np.percentile(pop, 95, axis=0)), 0).round(2).tolist(),
           'margin_db_p5': np.percentile(db(q / np.percentile(pop, 95, axis=0)), 5, axis=0).round(2).tolist(),
           'under_in_every_direction': float((lam <= 1).mean().round(3)),
           'under_at_every_control': float((level <= s ** 2 * (1 + 1e-9)).all(-1).mean().round(3))}
    if T is not None:
        y = np.array([np.sum(np.abs(T @ x) ** 2, -1) for x in X])
        under = y <= c.response(E, T)
        out |= {'held_out_each': float(under.mean().round(3)), 'held_out_all_at_a_line': float(under.all(-1).mean().round(3))}
    return out


def main():
    out = {}
    for kind in ('box', 'frame'):
        model, _, ev, _ = m.fleet(kind, SEED)
        X = ev.reshape(-1, *ev.shape[2:])
        for n in (2, 3, 4, 6, 8, 12):
            out[f'{kind}{m.TAG} n={n}' + (f' seed {SEED}' if SEED > 1 else '')] = read(X, n, transmission(model.Hc, model.Hy, n)[:, m.NDESIGN:])
    if not m.TAG and SEED == 1:
        n = 6
        for common, pattern in ((3, 0.0), (3, 0.1), (3, 0.3), (3, 1.0), (1, 0.3), (0, 0.3), (0, 1.0)):
            rng = np.random.default_rng([1, 55])
            base = m.cnormal(rng, 40, n, n) * 0.6 ** np.arange(n)
            x = base + pattern * np.abs(base).mean() * m.cnormal(rng, 4000, 40, n, n)
            x = x * 10 ** (common * rng.standard_normal((4000, 40)) / 20)[:, :, None, None]
            out[f'sweep level {common} dB pattern {pattern}'] = read(x, n)
    path = HERE / 'results' / 'directions.json'
    held = json.loads(path.read_text()) if path.exists() else {}
    path.write_text(json.dumps(held | out, indent=1))
    for k, v in out.items():
        print(k, v)


if __name__ == '__main__':
    main()
