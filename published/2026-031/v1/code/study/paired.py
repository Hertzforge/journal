"""Differences in over-test at 90 percent covered, method against method on the same trials, with 90
percent intervals from resampling whole tones; and what does and does not spread with the flight count.
    python paired.py NAME ...   SIMULATED."""
from score import *
rows_ = []
for name in sys.argv[1:]:
    d = np.load(f'{LOCAL}/{name}.npz', allow_pickle=True)['rows']; R = d[:, 9:].astype(float); tone = (d[:, 2] * 1000 + d[:, 3]).astype(int); sh = d[:, 8].astype(float)
    for lab in LABS:
        for band, lo, hi in (('all', 0, 2), ('share under 0.9', 0, .9), ('share 0.9 and over', .9, 2)):
            for a, b in (('B', 'C'), ('C', 'D'), ('D', 'E3'), ('D', 'EN'), ('F', 'C')):
                s = (d[:, 1] == lab) & (d[:, 6] == 6) & (sh >= lo) & (sh < hi); x, y = R[s & (d[:, 7] == a)], R[s & (d[:, 7] == b)]; t = tone[s & (d[:, 7] == a)]
                if len(x) < 9: continue
                u = np.unique(t); g = [np.flatnonzero(t == k) for k in u]; r = np.random.default_rng(3)
                bs = [over(x[i]) - over(y[i]) for i in (np.concatenate([g[j] for j in r.integers(0, len(u), len(u))]) for _ in range(300))]
                rows_.append([name, lab, band, f'{a} less {b}', len(x), len(u), float(over(x) - over(y)), *map(float, np.quantile(bs, [.05, .95]))])
write('paired', ['model', 'lab', 'pattern share', 'methods', 'trials', 'tones', 'difference dB', 'lo', 'hi'], rows_)
