"""`lab.py`'s trials, summarized to laboratory_match.csv. SIMULATED."""
import csv
from collections import defaultdict

import numpy as np

import models
from analyze import write

KEYS = ('structure', 'layout', 'inverse', 'points')
VALUES = ('gauge_db', 'level_db', 'stress_db', 'stress_median_signed_db', 'stress_highest_db')


def main():
    got = defaultdict(list)
    for r in csv.DictReader(open(models.WORK / 'lab.csv')):
        got[tuple(r[k] for k in KEYS)].append([float(r[v]) for v in VALUES])
    rows = []
    for k, v in got.items():
        v = np.array(v)
        met = v[:, 0] <= 1.0                                     # the gauges met within 1 dB
        rows.append([*k, len(v), *np.percentile(v, [10, 50, 90], axis=0).T.reshape(-1), float(met.mean()),
                     float((v[met, 2] > 3).mean()) if met.any() else np.nan])
    write('laboratory_match.csv', [*KEYS, 'flight_bands', *(f'{c}_p{p}' for c in VALUES for p in (10, 50, 90)),
                                   'share_gauges_within_1db', 'of_those_share_stress_over_3db'], rows)


if __name__ == '__main__':
    main()
