"""What a limit would mean. Seeds 601-640. (a, first design, superseded by 09_direction.py) response at other gauges when one pair's coherence goes from its
fleet 5 to 95 percent, levels and phases held; (b) all pairs at their upper limits: is it a matrix?
(c) flights inside at every line at once; (d) several flights of few units; (e) a joint region."""
from q1lib import *
import importlib, sys
cov = importlib.import_module('04_coverage')
out = {}
for name in sys.argv[1:] or ('barc', 'frame6', 'frame12'):
    model = load_model(name); r = {}
    G = fleet(model, 4000, 601); c = coherency(G); g = np.abs(c) ** 2
    lo, hi = np.quantile(g, [.05, .95], axis=0)
    # (a) six drives, six controls: the gauges follow from the controls exactly
    nominal = (2 * np.pi * model['f'][None], model['zeta'][None], model['out'][None], model['drv'][None])
    pick = np.linspace(0, model['drv'].shape[0] - 1, 6).round().astype(int)
    Hc = frf(nominal, LINES)[0][:, :, pick]
    Hg = frf((nominal[0], nominal[1], model['gauge'][None], nominal[3]), LINES)[0][:, :, pick]
    T = Hg @ np.linalg.inv(Hc)
    A = G.mean(0).astype(complex); C = coherency(A)
    d = np.sqrt(np.real(np.einsum('lii->li', A)))
    full = lambda v: (lambda M: M + np.conj(np.swapaxes(M, 1, 2)) + np.eye(6))(_fill(v))
    def _fill(v):
        M = np.zeros((LINES.size, 6, 6), complex); M[:, IU[0], IU[1]] = v; return M
    up, size, valid = [], [], []
    for p in range(15):
        level = {}
        for tag, q in (('lo', lo), ('hi', hi)):
            v = C.copy(); v[:, p] = np.sqrt(q[:, p]) * np.exp(1j * np.angle(C[:, p]))
            M = full(v); good = np.linalg.eigvalsh(M)[:, 0] >= -1e-9
            S = M * d[:, :, None] * d[:, None, :]
            level[tag] = (good, np.real(np.einsum('lga,lab,lgb->lg', T, S, np.conj(T))))
        good = level['lo'][0] & level['hi'][0]; valid.append(good.mean())
        dB = 10 * np.log10(level['hi'][1][good] / level['lo'][1][good])
        up.append((dB > 0).ravel()); size.append(np.abs(dB).ravel())
    up, size = np.concatenate(up), np.concatenate(size)
    r['one_pair_low_to_high'] = dict(gauges=int(T.shape[1]), cases=int(up.size), share_rising=up.mean(),
        median_abs_db=np.median(size), p90_abs_db=np.quantile(size, .9), share_of_lines_valid=np.mean(valid))
    # (b)
    phase = np.exp(1j * np.angle(C))
    r['assembled_not_a_matrix'] = {t: np.mean(np.linalg.eigvalsh(full(np.sqrt(q) * phase))[:, 0] < -1e-9)
                                   for t, q in (('all pairs at the upper limit', hi), ('all pairs at the lower limit', lo),
                                                ('all pairs at the median', np.median(g, 0)))}
    # (c)
    new = np.abs(coherency(fleet(model, 4000, 602))) ** 2
    inside = ((new >= lo) & (new <= hi)).reshape(4000, -1)
    share = inside.mean(1)
    r['whole_flight'] = dict(pointwise=inside.mean(), inside_everywhere=np.mean(share == 1), share_of_cells_p05=np.quantile(share, .05),
                             share_of_cells_p50=np.median(share), one_pair_all_lines=np.mean(((new >= lo) & (new <= hi)).all(1)))
    # (d) ten flights, U units; 200 missions; 75 averages
    pool = factor(fleet(model, 4000, 603, per_unit=10)); held = cov.Held(coherency(fleet(model, 4000, 604)))
    rng = np.random.default_rng(605); r['ten_flights_of_U_units'] = {}
    for U in (1, 2, 5, 10):
        got = {}
        for _ in range(20):
            idx = np.stack([np.concatenate([u * 10 + rng.choice(10, 10 // U, replace=False) for u in rng.choice(400, U, replace=False)]) for _ in range(10)])
            E = wishart(pool[idx], 75, rng); c10 = coherency(E).reshape(10, 10, -1); Gm = coherency(E.mean(1)).reshape(10, -1)
            m, _d = cov.magnitude_intervals(c10, Gm, 75); f = cov.phase_intervals(c10, Gm, 75)
            for k, (q, _s) in {'coherence': held.magnitude(*m['logit, noise removed, spread shared']), 'phase': held.phase(*f['averaged coherency, noise removed, spread shared'])}.items():
                got.setdefault(k, []).extend(q.mean(1))
        r['ten_flights_of_U_units'][U] = {k: dict(content=np.mean(v), p10=np.quantile(v, .1), p90=np.quantile(v, .9)) for k, v in got.items()}
    # (e) joint region, every sixth line; 100 missions; held out 1000
    rng = np.random.default_rng(606); keep = np.arange(0, LINES.size, 6)
    L = factor(fleet(model, 4000, 607, f=LINES[keep]))
    hc = coherency(fleet(model, 1000, 608, f=LINES[keep])).reshape(1000, -1); hp = to_disk(hc); hm = np.median(np.abs(hc) ** 2, 0)
    r['joint'] = []
    for nd in (20, 75):
        for n in (5, 10, 20, 30):
            res = {'region': [], 'region, as measured': [], 'both intervals': []}
            for _ in range(100):
                E = wishart(L[rng.choice(4000, n, replace=False)], nd, rng); e = coherency(E).reshape(n, -1)
                p = to_disk(e, debiased_z(np.arctanh(np.abs(e)), nd)); m = disk_mean(p); y = log_at(p, m)
                Y = np.stack([y.real, y.imag], -1); Y = Y - Y.mean(0); S = np.einsum('nci,ncj->cij', Y, Y) / (n - 1)
                h = log_at(hp, m); h = np.stack([h.real, h.imag], -1)
                for tag, v in (('region', 1 / (2 * (nd - 1))), ('region, as measured', 0)):
                    w, V = np.linalg.eigh(S); w = np.maximum(w - v, 1e-6)
                    res[tag].append((((np.einsum('hci,cij->hcj', h, V) ** 2 / w).sum(-1)) <= k_joint(n)).mean(0))
                gm = coherency(E.mean(0)).reshape(1, -1)
                lo_, hi_ = cov.magnitude_intervals(e[None], gm, nd)[0]['logit, noise removed']
                pc, ph = cov.phase_intervals(e[None], gm, nd)['averaged coherency, noise removed']
                g2 = np.abs(hc) ** 2
                res['both intervals'].append(((g2 >= lo_) & (g2 <= hi_) & (np.abs(wrap(np.angle(hc) - pc)) <= ph)).mean(0))
            r['joint'].append(dict(averages=nd, n=n, **{k: dict(content=np.mean(v), p10=np.quantile(np.mean(v, 1), .1), p90=np.quantile(np.mean(v, 1), .9),
                              low_coherence=np.mean(np.stack(v)[:, hm < .3]), high_coherence=np.mean(np.stack(v)[:, hm >= .3])) for k, v in res.items()}))
    out[name] = r; save(f'meaning_{name}', r); print(name, json.dumps(r, default=lambda v: v.tolist() if hasattr(v, 'tolist') else str(v)), flush=True)
