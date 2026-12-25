"""Tables from the main runs. SIMULATED. Writes candidates.csv, caps.csv, extreme_response.csv and summary.json in
$DAMAGE_RESULTS.

Copyright 2026 Kevin Cross. MIT license."""
import csv, glob, json, os
import damage_lib as q
from damage_lib import np

runs = [json.load(open(p)) for p in sorted(glob.glob(f'{q.WORK}/main/*.json'))]
group = lambda d: 'barc' if d['structure'] == 'barc' else 'frames'
med = lambda v: float(np.median(v))


def sel(g=None, fam=None, axes=3, b=7.5, structure=None):
    return [d for d in runs if (g is None or group(d) == g) and (fam is None or d['family'] == fam)
            and d['axes'] == axes and d['b'] == b and (structure is None or d['structure'] == structure)]


def table(ds, k):
    """Statistics of one candidate over missions."""
    v = [d['methods'][k] for d in ds]; a = [x['all'] for x in v]
    return dict(missions=len(ds), median=med([x['median'] for x in a]), sd=med([x['sd'] for x in a]),
                width90=med([x['p95'] - x['p5'] for x in a]), width90_p90=float(np.percentile([x['p95'] - x['p5'] for x in a], 90)),
                least_median=med([x['least'] for x in a]), least=float(min(x['least'] for x in a)), most=float(max(x['most'] for x in a)),
                points_under_1db=float(np.mean([x['under1'] for x in a])), missions_with_under_1db=float(np.mean([x['least'] < -1 for x in a])),
                worst_point_median=med([x['worst_point'] for x in v]), worst_point_least=float(min(x['worst_point'] for x in v)),
                damage_ratio_median=float(10 ** (ds[0]['b'] / 20 * med([x['median'] for x in a]))),
                damage_ratio_least=float(10 ** (ds[0]['b'] / 20 * min(x['least'] for x in a))))


rows = []
for g in ('barc', 'frames'):
    for fam in ('mixed', 'coherent'):
        for axes in (3, 6):
            for b in (4.0, 6.4, 7.5, 9.0):
                ds = sel(g, fam, axes, b)
                if ds:
                    rows += [dict(structures=g, family=fam, axes=axes, b=b, candidate=k, **table(ds, k)) for k in ds[0]['methods']]
with open(f'{q.RES}/candidates.csv', 'w', newline='') as h:
    w = csv.DictWriter(h, rows[0]); w.writeheader()
    w.writerows({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()} for r in rows)

# caps: what each rule says against what the stress does, at several time ratios
CAPM = ('per_axis_avg_coherence', 'per_axis_no_cross', 'directional_fit', 'exposure_weighted_sum')
caps = []
for g in ('barc', 'frames'):
    for k in CAPM:
        for ratio in (1, 3, 10, 30, 100, 300, 1000):
            c = (ratio / 10) ** (1 / 7.5); v = [d['methods'][k] for d in sel(g)]
            stress = np.array([x['stress_ratio_max'] for x in v]) * c > 2
            for rule, says in (('axis ASD over 4', np.array([x['asd_ratio_axis'] for x in v]) * c ** 2 > 4),
                               ('axis rms over 2', np.array([x['rms_ratio_axis'] for x in v]) * c > 2),
                               ('direction ASD over 4', np.array([x['asd_ratio_direction'] for x in v]) * c ** 2 > 4)):
                caps.append(dict(structures=g, candidate=k, time_ratio=ratio, rule=rule, missions=len(v), stress_over_2=int(stress.sum()),
                                 rule_fires=int(says.sum()), missed=int((stress & ~says).sum()), false=int((says & ~stress).sum())))
with open(f'{q.RES}/caps.csv', 'w', newline='') as h:
    w = csv.DictWriter(h, caps[0]); w.writeheader(); w.writerows(caps)

# extreme response: largest exceedance at any point against what the axis and direction checks say (time ratio 10)
ers = []
for g in ('barc', 'frames'):
    for k in CAPM:
        v = [d['methods'][k] for d in sel(g)]
        s, a, n = (np.array([x[y] for x in v]) for y in ('ers_db_max', 'ers_axis_db', 'ers_direction_db'))
        ers.append(dict(structures=g, candidate=k, missions=len(v), stress_db_median=med(s), axis_db_median=med(a), direction_db_median=med(n),
                        axis_says_less=int((a < s).sum()), axis_worst_miss_db=float((s - a).max()), direction_says_less=int((n < s).sum()),
                        direction_worst_miss_db=float((s - n).max()), corr_axis=float(np.corrcoef(a, s)[0, 1]), corr_direction=float(np.corrcoef(n, s)[0, 1])))
with open(f'{q.RES}/extreme_response.csv', 'w', newline='') as h:
    w = csv.DictWriter(h, ers[0]); w.writeheader()
    w.writerows({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()} for r in ers)

# paired: the spread of each candidate against the per-axis form, mission by mission
pairs = {}
for g in ('barc', 'frames'):
    for fam in ('mixed', 'coherent'):
        ds = sel(g, fam)
        width = lambda d, k: d['methods'][k]['all']['p95'] - d['methods'][k]['all']['p5']
        pairs[f'{g} {fam}'] = {k: dict(narrower_than_per_axis=int(sum(width(d, k) < width(d, 'per_axis_avg_coherence') for d in ds)), of=len(ds),
                                       median_difference_db=med([width(d, k) - width(d, 'per_axis_avg_coherence') for d in ds]))
                               for k in ('per_axis_no_cross', 'principal', 'directional_fit', 'directional_fit_complex', 'exposure_weighted_sum', 'fds_per_axis', 'stress_fit_20')}
        pairs[f'{g} {fam}']['fds_directional against fds_per_axis'] = dict(narrower=int(sum(width(d, 'fds_directional') < width(d, 'fds_per_axis') for d in ds)), of=len(ds),
                                       median_difference_db=med([width(d, 'fds_directional') - width(d, 'fds_per_axis') for d in ds]))
guard = {k: dict(least_dirlik=float(min(d['methods'][k]['all']['least'] for d in runs)), least_narrowband=float(min(d['methods'][k]['least_narrowband'] for d in runs)), runs=len(runs))
         for k in ('exposure_weighted_sum', 'sum_lowered_to_touch', 'directional_covering')}
by_frame = {f'frame{s} {fam}': {k: table(sel(structure=f'frame{s}', fam=fam), k) for k in ('per_axis_avg_coherence', 'directional_fit', 'exposure_weighted_sum', 'one_axis_at_a_time')}
            for s in range(5) for fam in ('mixed', 'coherent')}
nb = {g: med([d['narrowband_over_dirlik_db'] for d in sel(g)]) for g in ('barc', 'frames')}
json.dump(dict(runs=len(runs), paired_width90=pairs, never_under=guard, by_frame=by_frame, narrowband_over_dirlik_service_db=nb), open(f'{q.RES}/summary.json', 'w'), indent=1)

if __name__ == '__main__':
    print(len(runs), 'runs')
    for r in rows:
        if r['b'] == 7.5 and r['axes'] == 3:
            print(f"{r['structures']:7s}{r['family']:9s}{r['candidate']:26s}", *(f"{r[k]:6.2f}" for k in ('median', 'width90', 'width90_p90', 'least_median', 'least', 'most', 'points_under_1db', 'missions_with_under_1db', 'worst_point_median', 'worst_point_least')))
