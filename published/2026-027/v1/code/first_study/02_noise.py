"""The scatter of one coherence estimate: bias and variance of atanh of the magnitude, and of the phase,
against first-order theory, and the normality of each transformation. 200,000 draws per case, seed 200."""
from q1lib import *
rng = np.random.default_rng(200)
rows = []
for g in (0.0, 0.05, 0.1, 0.3, 0.5, 0.8, 0.95):
    for nd in (20, 75, 300):
        L = np.linalg.cholesky(np.array([[1, np.sqrt(g)], [np.sqrt(g), 1]]))
        W = wishart(np.broadcast_to(L, (200000, 2, 2)), nd, rng)
        c = W[:, 0, 1] / np.sqrt((W[:, 0, 0] * W[:, 1, 1]).real)
        z, z0 = np.arctanh(abs(c)), np.arctanh(np.sqrt(g))
        row = dict(coherence=g, averages=nd, mean_squared=np.mean(abs(c) ** 2), bias_z=z.mean() - z0,
                   bias_z_debiased=debiased_z(z, nd).mean() - z0, var_z_over_theory=z.var() * 2 * (nd - 1),
                   phase_sd_deg=np.degrees(np.angle(c).std()),
                   phase_sd_theory_deg=np.degrees(1 / np.sinh(z0) / np.sqrt(2 * nd)) if g else None)
        for t, (fwd, _) in TRANSFORMS.items():
            y = fwd(c)
            row['ks_' + t] = stats.kstest((y - y.mean()) / y.std(), 'norm').statistic
        rows.append({k: (None if v is None else round(float(v), 4)) for k, v in row.items()})
        print(rows[-1])
save('noise', dict(seed=200, draws=200000, rows=rows))
