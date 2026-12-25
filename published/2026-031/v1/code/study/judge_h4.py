"""H4 against its written thresholds, from ../../data/results/estimate.csv. SIMULATED."""
import csv, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/results/'); R = list(csv.reader(open(P + 'estimate.csv')))[1:]
get = {(r[0], r[1], r[2], r[3], r[4]): r for r in R}; out = []
for t, w, s, k in dict.fromkeys(tuple(r[:4]) for r in R):
    a, b, c, d = (get[t, w, s, k, e] for e in ('tachometer', 'followed on strongest', 'peak line', 'lines summed, eigenvector'))
    x = lambda r, j: float(r[j]) if r[j] else float('nan')
    out.append([t, w, s, k, a[5], b[6], *(f'{x(r, j):.2f}' for r in (a, b, c, d) for j in (7, 9)), abs(x(b, 7) - x(a, 7)) <= .5 and abs(x(b, 9) - x(a, 9)) <= 5, f'{x(c, 9) / x(a, 9):.2f}', x(c, 9) / x(a, 9) > 2])
head = ['tone Hz', 'wander sd', 'tone over floor dB in 1 Hz', 'tones', 'records', 'records followed'] + [f'{e} {q}' for e in ('tachometer', 'followed', 'peak line', 'lines summed') for q in ('ratio error dB', 'phase error deg')] + ['followed within 0.5 dB and 5 deg', 'peak line over tachometer, phase error', 'over twice']
with open(P + 'h4.csv', 'w', newline='') as h: w = csv.writer(h); w.writerow(head); w.writerows(out)
print(*head, sep=' | '); [print(*r) for r in out]
