"""Is high coherence conservative? Second design (the first, in 06 (a), left a valid matrix at few lines).
Six drives, six controls, so gauge motion follows exactly from the control matrix, y = T x. Levels and phases held.
(i) the sign of each gauge's change when one pair's coherence rises: the response is linear in that term, so the sign
does not depend on the step; (ii) every coherence halved, which is always a valid matrix. Fleet seed 601.
Also the normal-theory mean content of a 90/50 interval, 200,000 draws, seed 900."""
from q1lib import *
out = {}
for name in ('barc', 'frame6', 'frame12'):
    model = load_model(name)
    A = fleet(model, 4000, 601).mean(0).astype(complex)
    pick = np.linspace(0, model['drv'].shape[0] - 1, 6).round().astype(int)
    unit = lambda o: (2 * np.pi * model['f'][None], model['zeta'][None], o[None], model['drv'][None])
    Hc, Hg = (frf(unit(model[k]), LINES)[0][:, :, pick] for k in ('out', 'gauge'))
    T = Hg @ np.linalg.inv(Hc)
    rise = np.real(T[:, :, IU[0]] * np.conj(T[:, :, IU[1]]) * A[:, IU[0], IU[1]][:, None]) > 0
    power = lambda M: np.real(np.einsum('lga,lab,lgb->lg', T, M, np.conj(T)))
    D = A * np.eye(6)
    change = 10 * np.log10(power(D + (A - D) * np.sqrt(.5)) / power(A))
    cond = np.linalg.cond(Hc)
    r = dict(gauges=T.shape[1], one_pair_share_rising=rise.mean(), one_pair_share_rising_by_pair=[rise.mean((0, 1)).min(), rise.mean((0, 1)).max()],
             lines_and_pairs_with_gauges_both_ways=np.mean(rise.any(1) & ~rise.all(1)),
             halved_db_quantiles_05_50_95=np.quantile(change, [.05, .5, .95]), halved_share_up=np.mean(change > 0),
             halved_share_up_1db=np.mean(change > 1), halved_share_down_1db=np.mean(change < -1),
             condition_quantiles_05_50_95=np.quantile(cond, [.05, .5, .95]),
             halved_quantiles_better_conditioned_half=np.quantile(change[cond <= np.median(cond)], [.05, .5, .95]))
    out[name] = r; print(name, r)
rng = np.random.default_rng(900); out['normal_theory_mean_content'] = {}
for n in (2, 3, 5, 10, 20, 30):
    m, s = rng.normal(size=200000) / np.sqrt(n), np.sqrt(rng.chisquare(n - 1, 200000) / (n - 1)); k = k_two(n, n - 1)
    q = stats.norm.cdf(m + k * s) - stats.norm.cdf(m - k * s)
    out['normal_theory_mean_content'][n] = [q.mean(), np.mean(q >= .9)]
print(out['normal_theory_mean_content']); save('direction', out)
