"""The pattern across 12 channels read from time records, with and without a tachometer (H4).
    python estimate.py [records per case]      SIMULATED, BARC in the field, nominal unit.
A record is 30 s at 4,096 samples a second: one tone (or two, 4 percent apart) whose frequency wanders,
on a floor of independent white forces at the same 12 source points, so the floor is colored and
correlated between channels by the structure. Floor strength is the tone's power at its strongest
channel over the floor's density there times 1 Hz, in dB. Truth: the steady response at every
instant's frequency, its matrix averaged over the record, the principal pattern of that."""
import sys, csv, time, json
from models import *
from hertzforge.core.sine import vold_kalman
from hertzforge.core.tones import track_tone
from hertzforge.core.data import TimeHistory
from scipy.signal import csd
from scipy.ndimage import gaussian_filter1d
from concurrent.futures import ProcessPoolExecutor
FS, SEC, EDGE = 4096, 30, 1.0
TONES = {'350 (between)': 350.0, '486 (on a mode)': 485.8, '492 (flank)': 492.0, '800 (between)': 800.0}
CASES = [(w, s, False) for w in (0.0, 0.001, 0.005) for s in (30, 15, 5)] + [(0.005, 15, True)]


def response(m, F):
    """Accelerations at the controls under forces F (12, N), circular in time."""
    N = F.shape[1]; f = np.fft.rfftfreq(N, 1 / FS); f[0] = f[1]
    q = recept(m.f_field, np.full(len(m.f_field), m.z0), f) * np.fft.rfft(m.src @ F, axis=1)
    return np.fft.irfft(-(2 * np.pi * f) ** 2 * (m.phi_c.T @ q), N, axis=1)


def steady(m, f, p):
    q = recept(m.f_field, np.full(len(m.f_field), m.z0), f) * (m.src @ p)[:, None]
    return -(2 * np.pi * f) ** 2 * (m.phi_c.T @ q)


def lead(G):
    return np.linalg.eigh(G)[1][:, -1]


def errors(v, truth, use, r):
    a, b = v[use] / v[r], truth[use] / truth[r]
    return (float(np.median(np.abs(20 * np.log10(np.abs(a / b))))), float(np.median(np.abs(np.degrees(np.angle(a / b))))),
            float(1 - np.abs(np.vdot(v, truth)) ** 2 / (np.vdot(v, v) * np.vdot(truth, truth)).real))


def one(job):
    label, (w, snr, two), k = job; m = Barc(); fc = TONES[label]; N = FS * SEC; t = np.arange(N) / FS
    rng = np.random.default_rng([808, int(fc), int(w * 1e4), snr, two, k]); y = 0; tach = []
    for j in range(1 + two):
        x = gaussian_filter1d(rng.standard_normal(N), 2 * FS, mode='wrap'); path = fc * (1.04 if j else 1) * (1 + w * (x - x.mean()) / x.std())
        th = 2 * np.pi * np.cumsum(path) / FS; p = source(j); y = y + response(m, np.real(p[:, None] * np.exp(1j * th))); tach.append((path, th))
    Y = steady(m, tach[0][0][::64], source(0)); G = Y @ Y.conj().T / Y.shape[1]; truth = lead(G)
    r = int(np.argmax(np.diag(G).real)); use = np.flatnonzero((np.sqrt(np.diag(G).real) > .1 * np.sqrt(G[r, r].real)) & (np.arange(12) != r))
    n = response(m, rng.standard_normal((12, N))); wide = steady_floor(m, fc, r)
    y = y + n * np.sqrt(G[r, r].real / 2 / wide / 10 ** (snr / 10)); keep = slice(int(EDGE * FS), N - int(EDGE * FS)); y = y[:, keep]; out = []
    vk = lambda paths, c0=0: np.array([vold_kalman(ch, [a for _, a in paths], [q for q, _ in paths], [0] * len(paths), 1 / FS, cycles=.5 * fc)[c0] for ch in y])
    e = vk([(q[keep], a[keep]) for q, a in tach]); out.append(('tachometer', *errors(lead(e @ e.conj().T), truth, use, r)))
    try:
        span = fc * max(4 * w, .004); h = TimeHistory(np.arange(y.shape[1]) / FS, y[r:r + 1], response_dof=['1X+'])
        tr = track_tone(h, low=fc - span, high=fc + span, frame_length=FS // 2)
        q = np.interp(np.arange(y.shape[1]) / FS, tr.seconds, tr.frequency); e = vk([(q, 2 * np.pi * np.cumsum(q) / FS)])
        out.append(('followed on strongest', *errors(lead(e @ e.conj().T), truth, use, r)))
    except ValueError as x:
        out.append(('followed on strongest', np.nan, np.nan, np.nan))
    f, C = csd(y[:, None], y[None], FS, nperseg=FS)               # conj(Y_a) Y_b, 1 Hz lines
    near = np.abs(f - fc) <= max(fc * w * 4, 2); i = np.flatnonzero(near)[np.argmax(C[r, r, near].real)]
    out.append(('peak line', *errors(C[r, :, i], truth, use, r)))
    out.append(('lines summed, eigenvector', *errors(lead(C[:, :, near].sum(2).conj()), truth, use, r)))
    return [(label, w, snr, 1 + two, k, *o) for o in out]


def steady_floor(m, fc, r):
    """One-sided density at channel r for unit-variance white forces: averaged over 10 Hz about fc."""
    f = np.linspace(fc - 5, fc + 5, 21); q = recept(m.f_field, np.full(len(m.f_field), m.z0), f)
    H = np.einsum('m,mf,ms->fs', m.phi_c[:, r], -(2 * np.pi * f) ** 2 * q, m.src); return float((np.abs(H) ** 2).sum(1).mean() * 2 / FS)


if __name__ == '__main__':
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 20; t0 = time.time()
    jobs = [(l, c, k) for l in TONES for c in CASES for k in range(K)]
    done, path = {}, f'{LOCAL}/estimate.jsonl'                    # finished records are kept, so a stopped run resumes
    if os.path.exists(path): done = {json.dumps(j): r for j, r in map(json.loads, open(path))}
    with ProcessPoolExecutor(2) as ex, open(path, 'a') as h:
        todo = [j for j in jobs if json.dumps(j) not in done]
        for j, r in zip(todo, ex.map(one, todo)):
            done[json.dumps(j)] = r; h.write(json.dumps([j, r]) + '\n'); h.flush()
    rows = [r for j in jobs for r in done[json.dumps(j)]]
    R = np.array(rows, object); out = []
    for l in TONES:
        for w, s, two in CASES:
            for e in dict.fromkeys(R[:, 5]):
                x = R[(R[:, 0] == l) & (R[:, 1] == w) & (R[:, 2] == s) & (R[:, 3] == 1 + two) & (R[:, 5] == e)][:, 6:].astype(float)
                ok = np.isfinite(x[:, 0]); q = lambda j, p: round(float(np.quantile(x[ok, j], p)), 4) if ok.any() else ''
                out.append([l, w, s, 1 + two, e, len(x), int(ok.sum()), q(0, .5), q(0, .9), q(1, .5), q(1, .9), q(2, .5), q(2, .9)])
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/results/estimate.csv'), 'w', newline='') as h:
        c = csv.writer(h); c.writerow(['tone Hz', 'wander sd', 'tone over floor dB in 1 Hz', 'tones', 'estimator', 'records', 'read', 'ratio error dB median', 'p90', 'phase error deg median', 'p90', 'pattern error median', 'p90']); c.writerows(out)
    for r in out: print(*r)
    print(round(time.time() - t0), 's')
