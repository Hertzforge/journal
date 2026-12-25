"""Tables from study.py's raw scores, written to ../../data/results. SIMULATED.
    python score.py NAME [NAME ...]"""
import sys, csv
from study import *


def boot(values, tones, stat, n=400):
    """90 percent interval of a statistic, resampling whole tones (their trials share a frequency)."""
    u = np.unique(tones); groups = [values[tones == k] for k in u]; r = np.random.default_rng(3)
    x = [stat(np.concatenate([groups[i] for i in r.integers(0, len(u), len(u))])) for _ in range(n)]
    return np.quantile(x, [.05, .95])


over = lambda x: np.quantile(x, .5) - np.quantile(x, .1)     # median over-test once 90 percent are covered


def write(name, head, rows):
    with open(f'{RES}/{name}.csv', 'w', newline='') as h:
        w = csv.writer(h); w.writerow(head); w.writerows([[f'{v:.3g}' if isinstance(v, float) else v for v in r] for r in rows])
    print(name); [print('  ', *[f'{v:.3g}' if isinstance(v, float) else v for v in r]) for r in [head, *rows]]


def score(name, tag=''):
    d = np.load(f'{LOCAL}/{name}{tag}.npz', allow_pickle=True); h1, rows, sw = d['h1'], d['rows'], d['sweep']
    out = []
    for src in (0.0, SRC):
        a = h1[h1[:, 2] == src]; x = a[:, 4:].astype(float); dist, disp = x[:, 0], 1 - x[:, 1]
        for lab, k in (('within 0.5', dist <= .5), ('0.5 to 2', (dist > .5) & (dist <= 2)), ('beyond 2', dist > 2)):
            if k.any(): out.append([name, src, lab, int(k.sum()), *map(float, (np.median(disp[k]), np.quantile(disp[k], .9), np.median(x[k, 2]), np.median(x[k, 3]), np.median(x[k, 4])))])
        out.append([name, src, 'rank correlation with distance', len(dist), float(spearmanr(dist, disp)[0]), '', *[float(spearmanr(dist, x[:, j])[0]) for j in (2, 3, 4)]])
    write(f'h1_{name}{tag}', ['model', 'source scatter', 'distance, half-power bandwidths', 'lines', 'dispersion median', 'dispersion p90', 'ratio sd dB', 'relative phase sd deg', 'phase to tach sd deg'], out)
    out = []; R = rows[:, 9:].astype(float); tone = rows[:, 2] * 1000 + rows[:, 3]
    for lab in LABS:
        for n in (6, 3, 12):
            for k in ('A', 'B', 'C', 'D', 'E2', 'E3', 'EN', 'F', 'G'):
                s = (rows[:, 1] == lab) & (rows[:, 6] == n) & (rows[:, 7] == k)
                if s.any():
                    r = R[s]; q = np.quantile(r, [.1, .5, .9]); ci = boot(r, tone[s], over)
                    out.append([name, lab, n, k, int(s.sum()), float((r >= 0).mean()), *map(float, q), float(over(r)), *map(float, ci), float(q[2] - q[0])])
    write(f'specs_{name}{tag}', ['model', 'lab', 'flights', 'method', 'trials', 'covered', 'q10 dB', 'median dB', 'q90 dB', 'over-test at 90 pct covered dB', 'lo', 'hi', 'q90-q10 dB'], out)
    out = []
    for lab in LABS:
        for lo, hi in ((0, .7), (.7, .9), (.9, 1.01)):
            s = (rows[:, 1] == lab) & (rows[:, 6] == 6); sh = rows[:, 8].astype(float); s &= (sh >= lo) & (sh < hi)
            if s.sum() < 9: continue
            v = {k: over(R[s & (rows[:, 7] == k)]) for k in 'BCDF'} | {k: over(R[s & (rows[:, 7] == k)]) for k in ('E2', 'E3', 'EN')}
            out.append([name, lab, f'{lo} to {min(hi, 1)}', int((s & (rows[:, 7] == 'D')).sum()), *map(float, v.values()), float(v['D'] - v['E3']), float(v['C'] - v['D'])])
    write(f'share_{name}{tag}', ['model', 'lab', 'pattern share', 'trials', 'B', 'C', 'D', 'F', 'E2', 'E3', 'EN', 'D less E3', 'C less D'], out)
    out = []; R = sw[:, 8:].astype(float)
    for lab in LABS:
        for k in ('sweep', 'wide', 'dwell_mean', 'dwell_response'):
            r = R[(sw[:, 1] == lab) & (sw[:, 6] == k)]; q = np.quantile(r, [.1, .5, .9]); out.append([name, lab, k, len(r), float((r >= 0).mean()), *map(float, q), float(over(r))])
    write(f'sweep_{name}{tag}', ['model', 'lab', 'run as', 'trials', 'covered', 'q10 dB', 'median dB', 'q90 dB', 'over-test at 90 pct covered dB'], out)


if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a != '--quick']; [score(n, '_quick' if '--quick' in sys.argv else '') for n in names]
