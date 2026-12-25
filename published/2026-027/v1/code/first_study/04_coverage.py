"""Content and score of candidate intervals, missions of n flights against a held-out fleet.
usage: 04_coverage.py [case ...]; 200 missions per case."""
import sys, time
from q1lib import *
NS, NDS, TRIALS = (2, 3, 5, 10, 20, 30), (20, 75, 300), 200
CASES = {  # model, fleet settings, seeds (pool, held out, missions), averages
    'barc': ('barc', {}, (401, 402, 403), NDS),
    'barc second seed': ('barc', {}, (411, 412, 413), (75,)),
    'barc half spread': ('barc', dict(stiff=.02, damp=.125, common_db=1, each_db=.75, kappa=(5, 7.5), jitter=2.5e-5), (421, 422, 423), (75,)),
    'barc double spread': ('barc', dict(stiff=.08, damp=.5, common_db=4, each_db=3, kappa=(1, 1.5), jitter=1e-4), (431, 432, 433), (75,)),
    'frame6': ('frame6', {}, (441, 442, 443), (20, 75)),
    'frame12': ('frame12', {}, (451, 452, 453), (20, 75)),
}
BINS = np.array([0, .1, .3, .5, .8, 1.0])


def magnitude_intervals(c, Gm, nd):
    """name -> (lo, hi) in squared coherence, from estimates c (missions x n x cells)."""
    n = c.shape[1]; k, k9 = k_two(n, n - 1), k_two(n, n - 1, P, .9); out = {}
    for t, (fwd, inv) in TRANSFORMS.items():
        y = fwd(c); m, d = y.mean(1), y.std(1, ddof=1)
        out[f'{t}, as measured'] = inv(m - k * d), inv(m + k * d)
        if t == 'atanh':
            out['atanh, as measured, 90% confidence'] = inv(m - k9 * d), inv(m + k9 * d)
    inv = TRANSFORMS['atanh'][1]
    zc = debiased_z(np.arctanh(np.minimum(np.abs(c), 1 - 1e-12)), nd)
    m, s2, v = zc.mean(1), zc.var(1, ddof=1), 1 / (2 * (nd - 1))
    d = np.sqrt(np.maximum(s2 - v, 0))
    out['atanh, noise removed'] = inv(m - k * d), inv(m + k * d)
    sm, df = shrink(s2, n - 1)
    d = np.sqrt(np.maximum(sm - v, 0))
    for g, tag in ((.5, ''), (.9, ', 90% confidence')):
        ks = np.array([k_two(n, x, P, g) for x in df])[:, None]
        out['atanh, noise removed, spread shared' + tag] = inv(m - ks * d), inv(m + ks * d)
    d = np.sqrt(np.maximum(s2.mean(1, keepdims=True) - v, 0)); ks = k_two(n, 1000)
    out['atanh, one pooled spread'] = inv(m - ks * d), inv(m + ks * d)
    # added after 03_fleet_shape.py showed the logit nearer normal; bias 1/nd, noise variance 2/(nd g)
    fwd, inv = TRANSFORMS['logit']
    y = fwd(c) - 1 / (nd - 1)
    v = np.minimum(2 / ((nd - 1) * np.maximum(np.abs(c) ** 2, 1e-12)), np.pi ** 2 / 6).mean(1)
    m, s2 = y.mean(1), y.var(1, ddof=1)
    d = np.sqrt(np.maximum(s2 - v, 0))
    out['logit, noise removed'] = inv(m - k * d), inv(m + k * d)
    sm, dl = shrink(s2, n - 1)
    d = np.sqrt(np.maximum(sm - v, 0))
    for g, tag in ((.5, ''), (.9, ', 90% confidence')):
        ks = np.array([k_two(n, x, P, g) for x in dl])[:, None]
        out['logit, noise removed, spread shared' + tag] = inv(m - ks * d), inv(m + ks * d)
    g2 = np.abs(c) ** 2
    out['least and largest'] = g2.min(1), g2.max(1)
    a = np.abs(Gm) ** 2
    out['averaged matrix +/-0.1'] = np.maximum(a - .1, 0), np.minimum(a + .1, 1)
    out['averaged matrix, no spread'] = a, a
    return out, df


def phase_intervals(c, Gm, nd):
    n = c.shape[1]; k = k_two(n, n - 1); out = {}
    unit = c / np.abs(c)
    centers = {'mean direction': np.angle(unit.mean(1)), 'averaged coherency': np.angle(c.mean(1))}
    z = debiased_z(np.arctanh(np.minimum(np.abs(c), 1 - 1e-12)), nd)
    v = np.mean(np.minimum(1 / np.maximum(np.sinh(z), 1e-6) ** 2 / (2 * nd), np.pi ** 2 / 3), axis=1)
    for name, m in centers.items():
        s2 = (wrap(np.angle(c) - m[:, None]) ** 2).sum(1) / (n - 1)
        out[f'{name}, as measured'] = m, k * np.sqrt(s2)
        out[f'{name}, noise removed'] = m, k * np.sqrt(np.maximum(s2 - v, 0))
        sm, df = shrink(s2, n - 1)
        out[f'{name}, noise removed, spread shared'] = m, np.array([k_two(n, x) for x in df])[:, None] * np.sqrt(np.maximum(sm - v, 0))
    a = np.angle(Gm)
    for deg in (10, 40):
        out[f'averaged matrix +/-{deg} deg'] = a, np.full_like(a, np.radians(deg))
    return out


def main(name):
    model_name, s, seeds, nds = CASES[name]; t0 = time.time()
    model = load_model(model_name)
    pool = factor(fleet(model, 4000, seeds[0], s))
    hc = coherency(fleet(model, 4000, seeds[1], s)); held = Held(hc)
    hc = hc.reshape(4000, -1); med = np.median(np.abs(hc) ** 2, 0)
    which = np.digitize(med, BINS[1:-1]); count = np.bincount(which, minlength=5)
    rng = np.random.default_rng(seeds[2]); acc = {}
    for t in range(0, TRIALS, 10):
        pick = np.stack([rng.choice(4000, NS[-1], replace=False) for _ in range(10)])
        for nd in nds:
            G = wishart(pool[pick], nd, rng)
            c = coherency(G).reshape(10, NS[-1], -1)
            for n in NS:
                Gm = coherency(G[:, :n].mean(1)).reshape(10, -1)
                mags, df = magnitude_intervals(c[:, :n], Gm, nd)
                acc.setdefault(('df', '', n, nd), []).append(np.stack([df] * 3))
                for kind, sets, f in (('coherence', mags, held.magnitude), ('phase', phase_intervals(c[:, :n], Gm, nd), held.phase)):
                    for m, (a, b) in sets.items():
                        q, score = f(a, b)
                        w = np.minimum(b, np.pi) * 2 if kind == 'phase' else b - a
                        acc.setdefault((kind, m, n, nd), []).append(np.stack([
                            np.stack([np.stack([np.bincount(which, x, 5) for x in arr]) for arr in (q, score, w, (q >= P) * 1.0)])]))
        if t == 0: print(name, 'first block', round(time.time() - t0), 's', flush=True)
    rows = []
    for (kind, m, n, nd), v in acc.items():
        if kind == 'df':
            rows.append(dict(kind='prior', n=n, averages=nd, df_median=float(np.median(np.concatenate([x[0] for x in v]))))); continue
        x = np.concatenate([y[0] for y in v], axis=1)               # 4 x missions x bins
        tot = x.sum(-1) / count.sum()
        with np.errstate(invalid='ignore'):
            by = x.mean(1) / count
        rows.append(dict(kind=kind, method=m, n=n, averages=nd, content=tot[0].mean(), content_p10=np.quantile(tot[0], .1),
            content_p90=np.quantile(tot[0], .9), score=tot[1].mean(), score_se=tot[1].std() / np.sqrt(TRIALS), width=tot[2].mean(),
            share_reaching_90=tot[3].mean(), content_by_bin=by[0].round(4), score_by_bin=by[1].round(4), width_by_bin=by[2].round(4)))
    save('coverage_' + name.replace(' ', '_'), dict(case=name, seeds=seeds, missions=TRIALS, held_out=4000, bins=BINS,
        cells_in_bins=count, settings={**BASE, **s}, rows=[{k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in r.items()} for r in rows]))
    print(name, 'done', round(time.time() - t0), 's', flush=True)


if __name__ == '__main__':
    for case in sys.argv[1:] or CASES:
        main(case)
