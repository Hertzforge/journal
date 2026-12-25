"""Follow-up made AFTER the first E2 event of model A was read: where the stress error of the pair
specification comes from. Splits the lab stress into the part of the modes and the static part of the two
feet moving apart, and reads the peak displacement between the feet."""
import sys
from cand import *
m = model('A'); g = m.g; d = m.d; low = srs.octave_frequencies(10, 71, 6)


def split(x):
    X = np.fft.rfft(pad(x, g.n)); q = np.fft.irfft(-(d['lab_gamma'] @ X) * m.hl, g.n)[:, :LOOK]; u = np.fft.irfft(X * m.inv, g.n)[:, :LOOK]
    f = lambda S, s: von_mises((S.reshape(-1, S.shape[-1]) @ s).reshape(-1, 3, LOOK))
    return f(d['lab_sig_q'], q), f(d['lab_sig_x'], u), np.abs(u[:3] - u[3:]).max(1), np.abs(q).max(1)


for e in map(int, sys.argv[1:] or ['0']):
    x, _ = m.event(np.random.default_rng([21, e])); a = split(x)
    print('event', e, 'static over modal part, median dB', np.median(db(a[1] / a[0])).round(1), 'peak apart X Y Z, um', (1e6 * a[2]).round(1))
    for kind in ('C0', 'C0q', 'C2', 'C3'):
        for k in range(2):
            made = make(kind, m, x, rng=np.random.default_rng([22, e, k])); b = split(made.x)
            lo = lambda y: np.stack([srs.maximax(y[i] - y[i + 3], low, g.fs) for i in range(3)])
            print(f' {kind} modal stress rms {np.sqrt(np.mean(db(b[0] / a[0]) ** 2)):.2f} bias {np.mean(db(b[0] / a[0])):.2f} | static rms {np.sqrt(np.mean(db(b[1] / a[1]) ** 2)):.2f} bias {np.mean(db(b[1] / a[1])):.2f} | apart X Y Z dB {db(b[2] / a[2]).round(1)}'
                  f' | modes 1-5 dB {db(b[3] / a[3])[:5].round(1)} | difference SRS at 10, 40 Hz dB {db(lo(made.x) / lo(x))[:, [0, 12]].round(1).tolist()}', flush=True)
