"""Main study: pattern scatter (H1), candidate specifications by stress (H2, H3), sweep or dwell.
    python study.py barc|barc_parts|barc_s1|barc_s4|frame|frame3 [--quick]
SIMULATED. Seeds: derivation flights [101, k], held-out flights [202, k], lab units [303, k]."""
import sys, time, json, csv
from models import *
from hertzforge.core.field_limit import tolerance_factor
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, '../../data/results')
NF, WIN, OFF, B = 300, 0.01, 0.005, 6.4           # flights a pool, half window, flight-to-flight sd, exponent
LABS = ('table', 'shakers', 'matched')
db = lambda x: 20 * np.log10(x)


def make(name):
    return {'barc': lambda: Barc(), 'barc_parts': lambda: Barc(0.02, 'parts'), 'barc_s1': lambda: Barc(0.01),
            'barc_s4': lambda: Barc(0.04), 'frame': lambda: FrameSet(0), 'frame3': lambda: FrameSet(3)}[name]()


def principal(G):
    w, v = np.linalg.eigh(G); return v[:, -1] / np.linalg.norm(v[:, -1]), w[-1] / w.sum()


def limit(levels):
    x = db(np.asarray(levels)); return 10 ** ((x.mean(0) + K[len(x)] * x.std(0, ddof=1)) / 20)
K = {n: tolerance_factor(n, .95, .5) for n in (3, 6, 12)}


def cluster(P, k):
    """k patterns for flights' normalized matrices P (n, c, c): k lines, started at the farthest."""
    vec = [principal(p)[0] for p in P]; pat = [principal(P.mean(0))[0]]
    fit = lambda pat: np.array([[np.real(q.conj() @ p @ q) for q in pat] for p in P])
    while len(pat) < min(k, len(P)):
        pat.append(vec[int(np.argmin(fit(pat).max(1)))])
    for _ in range(20):
        own = fit(pat).argmax(1); pat = [principal(P[own == j].mean(0))[0] if (own == j).any() else pat[j] for j in range(len(pat))]
    return pat


def worst_phase(amp, G, ref):
    """Phases on amplitudes amp that raise the summed squared stress over ref^2 in model G most
    (coordinate ascent of a quadratic form, five starts). Derived here."""
    Q = np.einsum('frki,frkj,r->ij', G.conj(), G, 1 / ref ** 2, optimize=True); Q = amp[:, None] * Q * amp
    best, rng = (-1, None), np.random.default_rng(1)
    for s in range(5):
        u = np.exp(2j * np.pi * rng.random(len(amp))) if s else np.ones(len(amp), complex)
        for _ in range(60):
            for i in range(len(u)):
                t = Q[i] @ u - Q[i, i] * u[i]; u[i] = t / abs(t) if abs(t) > 0 else 1
        v = np.real(u.conj() @ Q @ u)
        if v > best[0]: best = (v, amp * u)
    return best[1]


def scatter(m, f, p, src, seed=404, n=200):
    """Dispersion of the pattern, phase to the tachometer and per-channel spread at each line."""
    Y = np.array([m.field(seed, k, f, p, src=src)[0] for k in range(n)])
    U = Y / np.linalg.norm(Y, axis=2, keepdims=True); share, ratio, phase, tach = [], [], [], []
    for i in range(len(f)):
        v, s = principal(np.einsum('kc,kd->cd', U[:, i], U[:, i].conj()) / n); share.append(s)
        big = np.argsort(-np.abs(v))[:6]; r = big[0]           # reference channel: the strongest
        z = Y[:, i, big[1:]] / Y[:, i, r][:, None]; ratio.append(np.median(db(np.abs(z)).std(0)))
        R = lambda x: np.degrees(np.sqrt(-2 * np.log(np.clip(np.abs(np.exp(1j * np.angle(x)).mean(0)), 1e-12, 1))))
        phase.append(np.median(R(z))); tach.append(R(Y[:, i, r]))
    return map(np.array, (share, ratio, phase, tach))


def run(name, quick=False):
    t0 = time.time(); m = make(name); f = grid(m); nf = 40 if quick else NF
    z = m.z_field if hasattr(m, 'z_field') else np.full(len(m.f_field), m.z0)
    el = m.f_field > 5; dist = (np.abs(f[:, None] - m.f_field[el]) / (2 * z[el] * m.f_field[el])).min(1)
    cases, tones, draws = (1, 6, 2) if quick else (3, 30, 10)
    T = np.linalg.pinv(m.A); h1, rows, sweep = [], [], []
    labs = {w: [m.lab(303, k, f, w).astype(np.complex64) for k in range(draws)] for w in LABS}
    nom = {w: m.lab(303, 0, f, w, unit=False) for w in LABS}
    print(name, 'labs', round(time.time() - t0), 's', flush=True)
    for case in range(cases):
        p = source(case)
        for src in (0.0, SRC):
            for i, v in enumerate(zip(*scatter(m, f, p, src, n=40 if quick else 200))):
                h1.append((name, case, src, f[i], dist[i], *v))
        pool = [m.field(101, k, f, p) for k in range(nf)]; held = [m.field(202, k, f, p) for k in range(nf)]
        Yd = np.array([a for a, _ in pool]); Sh = np.array([s for _, s in held])
        offs = {s: np.random.default_rng([s, case, 9]).standard_normal((tones, nf)) * OFF for s in (101, 202)}
        centers = np.exp(np.random.default_rng([55, case]).uniform(np.log(m.fmin * 1.05), np.log(m.fmax / 1.05), tones))
        for t, fc in enumerate(centers):
            win = lambda x: np.flatnonzero(np.abs(np.log(f / (fc * np.exp(x)))) <= WIN)
            truth = np.quantile([Sh[k][win(offs[202][t, k])].max(0) for k in range(nf)], .95, axis=0)
            eqv = np.quantile([(Sh[k][win(offs[202][t, k])] ** B).mean(0) ** (1 / B) for k in range(nf)], .95, axis=0)
            for d in range(draws):
                pick = np.random.default_rng([7, case, t, d]).choice(nf, 12, replace=False)
                for n in (3, 6, 12):
                    w = [win(offs[101][t, k]) for k in pick[:n]]; Y12 = [Yd[k][i] for k, i in zip(pick[:n], w)]
                    lo, hi = min(i[0] for i in w), max(i[-1] for i in w); band = slice(lo, hi + 1)
                    for lab in LABS:
                        Y = [y @ T.T for y in Y12] if lab == 'table' else Y12
                        P = np.array([y.T @ y.conj() / (np.abs(y) ** 2).sum() for y in Y])
                        v, share = principal(P.mean(0)); amp = limit([np.abs(y).max(0) for y in Y]); size = limit([np.linalg.norm(y, axis=1).max() for y in Y])
                        gauge = limit([np.abs(y).max(0) for y in Y12]).max() * np.ones(12)
                        ref = mises_rms(np.einsum('frki,i->frk', nom[lab][band], v * size)).max(0)
                        spec = {'A': [T @ gauge if lab == 'table' else gauge], 'B': [amp + 0j], 'C': [amp * np.exp(1j * np.angle(v))], 'D': [v * size],
                                'E2': [q * size for q in cluster(P, 2)], 'E3': [q * size for q in cluster(P, 3)], 'EN': [principal(q)[0] * size for q in P],
                                'F': [worst_phase(amp, nom[lab][band], ref)]}
                        if lab == 'table': spec['G'] = list(np.diag(amp) + 0j)
                        G = labs[lab][d][band]
                        for k, vs in spec.items():
                            if n != 6 and k not in 'CD' and k != 'E3': continue
                            s = np.max([mises_rms(np.einsum('frki,i->frk', G, x)).max(0) for x in vs], axis=0)
                            rows.append((name, lab, case, t, fc, d, n, k, share, *np.round(db(s / truth), 3)))
                        if n == 6:              # sweep or dwell, one pattern, damage-equivalent stress for equal time
                            wide = slice(max(int(lo - 10 * m.__dict__.get('scatter', .02) / .02), 0), min(int(hi + 1 + 10 * m.__dict__.get('scatter', .02) / .02), len(f)))
                            s = mises_rms(np.einsum('frki,i->frk', labs[lab][d][wide], v * size)); o = lo - wide.start; e = hi + 1 - wide.start
                            mean = o + int(round(np.mean([(i[0] + i[-1]) / 2 for i in w]) - lo)); top = int(np.argmax((s / ref).max(1)))
                            q = {'sweep': (s[o:e] ** B).mean(0) ** (1 / B), 'wide': (s ** B).mean(0) ** (1 / B), 'dwell_mean': s[mean], 'dwell_response': s[top]}
                            for k, x in q.items(): sweep.append((name, lab, case, t, fc, d, k, share, *np.round(db(x / eqv), 3)))
        print(name, 'case', case, round(time.time() - t0), 's', flush=True)
    np.savez_compressed(f'{LOCAL}/{name}{"_quick" if quick else ""}.npz', h1=np.array(h1, object), rows=np.array(rows, object), sweep=np.array(sweep, object))


if __name__ == '__main__':
    run(sys.argv[1], '--quick' in sys.argv)
