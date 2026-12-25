"""One pair of control channels of the box over 2,000 flights, seed 701: ../../data/one_pair_of_channels.csv."""
import csv
from q1lib import *

G = fleet(load_model('barc'), 2000, 701)
c, A, p = coherency(G), coherency(G.mean(0)), 3                       # channels 1 and 5
lo, md, hi = np.quantile(np.abs(c[:, :, p]) ** 2, [.05, .5, .95], axis=0)
center = np.angle(c[:, :, p].mean(0))
arc = np.degrees(np.quantile(np.abs(wrap(np.angle(c[:, :, p]) - center)), .9, axis=0))
with open(HERE.parents[1] / 'data' / 'one_pair_of_channels.csv', 'w', newline='') as f:
    out = csv.writer(f, lineterminator='\n')
    out.writerow(['frequency_hz', 'coherence_p5', 'coherence_median', 'coherence_p95',
                  'coherence_of_averaged_matrix', 'phase_half_arc_90_deg'])
    for r in zip(LINES, lo, md, hi, np.abs(A[:, p]) ** 2, arc):
        out.writerow([f'{r[0]:g}'] + [f'{x:.4f}' for x in r[1:5]] + [f'{r[5]:.2f}'])
