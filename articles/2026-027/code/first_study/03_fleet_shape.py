"""The shape of the TRUE across-flight scatter, no estimation noise: which transformation makes it near
normal; what drives it; how wide coherence and phase spread; the averaged matrix against the fleet's middle.
8,000 flights per case, seeds 301-310."""
from q1lib import *
CASES = {'base': {}, 'half spread': dict(stiff=.02, damp=.125, common_db=1, each_db=.75, kappa=(5, 7.5), jitter=2.5e-5),
         'inputs only': dict(stiff=0, damp=0), 'structure only': dict(common_db=0, each_db=0, jitter=0, kappa_fixed=.4)}
BINS = [0, .1, .3, .5, .8, 1.0]
out = {}
for name in ('barc', 'frame6', 'frame12'):
    model = load_model(name)
    for k, (case, s) in enumerate(CASES.items()):
        if name != 'barc' and case != 'base':
            continue
        G = fleet(model, 8000, 301 + k, s)
        c = coherency(G); n = len(c); c = c.reshape(n, -1)
        g = np.abs(c) ** 2
        med = np.median(g, 0)
        r = dict(flights=n, cells=c.shape[1], median_coherence_quartiles=np.quantile(med, [.25, .5, .75]).round(3))
        content, ks = {}, {}
        for t, (fwd, inv) in TRANSFORMS.items():
            y = fwd(c); m, d = y.mean(0), y.std(0)
            u = (np.sort(y, 0) - m) / np.maximum(d, 1e-12)
            D = np.abs(stats.norm.cdf(u) - (np.arange(n)[:, None] + .5) / n).max(0)
            held = (np.abs(y - m) <= 1.6449 * d).mean(0)
            content[t] = dict(mean=held.mean(), share_outside_88_92=np.mean((held < .88) | (held > .92)),
                              share_outside_85_95=np.mean((held < .85) | (held > .95)),
                              above=np.mean(y > m + 1.6449 * d), below=np.mean(y < m - 1.6449 * d))
            ks[t] = dict(median=np.median(D), p90=np.quantile(D, .9), share_best=None)
            ks[t]['_'] = D
        best = np.argmin([ks[t]['_'] for t in TRANSFORMS], 0)
        for i, t in enumerate(TRANSFORMS):
            ks[t]['share_best'] = np.mean(best == i); del ks[t]['_']
        r['normal_interval_content'], r['ks_distance'] = content, ks
        # widths and centers, by the fleet's median coherence
        lo, hi = np.quantile(g, [.05, .95], axis=0)
        A = coherency(G.mean(0)).ravel(); u = (c / np.abs(c)).mean(0)
        ref = np.angle(c.mean(0))
        dev = np.abs(wrap(np.angle(c) - ref))
        arc = np.quantile(dev, .9, axis=0)
        zmean = np.tanh(np.arctanh(np.abs(c)).mean(0)) ** 2
        rows = []
        for a, b in zip(BINS[:-1], BINS[1:]):
            q = (med >= a) & (med < b + (b == 1))
            if q.sum() < 20: continue
            rows.append(dict(bin=[a, b], cells=int(q.sum()), coherence_width_90=np.median((hi - lo)[q]),
                outside_tenth=np.median((np.abs(g - med) > .1).mean(0)[q]),
                phase_half_arc_90_deg=np.degrees(np.quantile(arc[q], [.25, .5, .75])).round(1),
                share_arc_under_40=np.mean(np.degrees(arc[q]) <= 40), share_arc_over_90=np.mean(np.degrees(arc[q]) > 90),
                averaged_matrix_minus_median=np.median((np.abs(A) ** 2 - med)[q]),
                z_mean_minus_median=np.median((zmean - med)[q]),
                averaged_coherency_minus_median=np.median((np.abs(c.mean(0)) ** 2 - med)[q]),
                resultant=np.median(np.abs(u)[q])))
        r['by_coherence'] = rows
        r['sd_atanh_quartiles'] = np.quantile(np.arctanh(np.abs(c)).std(0), [.1, .25, .5, .75, .9]).round(3)
        out[f'{name}, {case}'] = r
        print(name, case, json.dumps(r, default=lambda v: v.tolist() if hasattr(v, 'tolist') else v))
save('fleet_shape', out)
