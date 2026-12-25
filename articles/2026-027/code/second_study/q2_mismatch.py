"""How the lab setup's response compares with the field's at the judged points when each flight's own control matrix is
reproduced as it is (no envelope at all). Seed 1. Writes results/mismatch.json."""
import json
from pathlib import Path
import numpy as np
import q2_models as m
from q2_run import transmission, WIDTH

out = {}
db = lambda x: 10 * np.log10(x)
for kind in ('box', 'frame'):
    model, _, ev, ye = m.fleet(kind, 1)
    X = ev.reshape(-1, *ev.shape[2:])[::8].astype(complex)
    Y = ye.reshape(-1, *ye.shape[2:])[::8]
    for n in (2, 3, 4, 6, 8, 12):
        T = transmission(model.Hc, model.Hy, n)
        made = np.array([np.sum(np.abs(T @ x[:, :n]) ** 2, -1) for x in X])
        e = db(made / Y)
        band = db(np.einsum('l,flk->fk', WIDTH, made) / np.einsum('l,flk->fk', WIDTH, Y))
        row = {}
        for name, at in (('accelerations', slice(0, 28)), ('stresses', slice(28, 58))):
            row[name] = {'line_db_p5_p50_p95': [round(float(v), 2) for v in np.percentile(e[..., at], [5, 50, 95])],
                         'band_db_p5_p50_p95': [round(float(v), 2) for v in np.percentile(band[..., at], [5, 50, 95])]}
        out[f'{kind} n={n}'] = row
        print(kind, n, row, flush=True)
(Path(__file__).parent / 'results' / 'mismatch.json').write_text(json.dumps(out, indent=1))
