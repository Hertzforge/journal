"""Writes the tables of ../data from the two studies' outputs and the independent checks' printed results.
Reads and reshapes only: no model is solved and no trial is run. The results are SIMULATED or arithmetic.

python make_tables.py MARGIN_WORK MARGIN_RESULTS DAMAGE_WORK DAMAGE_RESULTS CHECKS
MARGIN_WORK, DAMAGE_WORK: the folders the study scripts wrote their trials and missions in.
MARGIN_RESULTS, DAMAGE_RESULTS: the folders the two gather.py scripts wrote in.
CHECKS: a folder with the printed output of each script of checks/, as <script>.txt, and weight_sweep.json.

Copyright 2026 Kevin Cross. MIT license."""
import csv, glob, json, math, os, re, sys

MW, MR, DW, DR, CK = sys.argv[1:6]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
MODEL = {'barc': 'box', 'frame': 'frames', 'frames': 'frames'}
SETUP = {'own': 'field_structure', 'square': 'lab_12_controls', 'over': 'lab_24_controls', '': ''}
METHOD = {'pseudo_inverse': 'plain_inverse', 'tikhonov': 'regularized', 'iterative_tikhonov': 'levels_only', '': ''}
WAY = lambda w: w.replace(' as DGD', ', coherence held').replace(' independent', ', cross terms left')
STRUCTURE = lambda s: 'box' if s == 'barc' else s
RULE = {'exposure_weighted_sum': 'damage_weighted_sum', 'fds_per_axis': 'per_axis_q10', 'fds_directional': 'directional_q10',
        'per_axis_avg_coherence': 'per_axis', 'directional_fit': 'directional'}
rule = lambda k: RULE.get(k, k)
LEFT_OUT = 'annex_average'             # an early form of the annex's average, withdrawn on review
num = lambda v: f'{v:.6g}' if isinstance(v, float) else v
read = lambda p: list(csv.DictReader(open(p)))
text = lambda n: open(f'{CK}/{n}.txt').read()


def write(name, rows):
    with open(f'{OUT}/{name}.csv', 'w', newline='') as h:
        w = csv.DictWriter(h, rows[0], lineterminator='\n'); w.writeheader()
        w.writerows({k: num(v) for k, v in r.items()} for r in rows)
    print(name, len(rows))


# ---- margin study
rows = []
for m in ('barc', 'frame'):
    for r in read(f'{MR}/{m}_changes.csv'):
        way = WAY(r['way'])
        rows.append(dict(model=MODEL[m], kind=r['kind'], setup=SETUP[r['test']], drive_estimate=METHOD[r['method']], tier=r['tier'], how=r['how'],
                         way=way, time_ratio=r['time_ratio'], margin_db=r['margin_db'], asked_db=r['asked_db'], trials=r['trials'],
                         quantity=r['quantity'], statistic=r['statistic'], median=r['median'], lowest=r['lowest'], highest=r['highest']))
write('margin_changes', rows)

trials, info = [], []
for m in ('barc', 'frame'):
    for p in sorted(glob.glob(f'{MW}/{m}_[0-9][0-9].json')):
        d = json.load(open(p)); i = d['info']
        info.append(dict(model=MODEL[m], trial=i['seed'], lines=i['lines'], stress_points=i['points'], interior_channels=i['interior'],
                         **{f'condition_median_{SETUP[t]}': float(i[f'condition_median_{t}']) for t in ('own', 'square', 'over')}))
        for r in d['rows']:
            if r['kind'] == 'way':
                trials.append(dict(model=MODEL[m], trial=i['seed'], setup=SETUP[r['test']], drive_estimate=METHOD[r['method']], way=WAY(r['way']),
                                   margin_db=r['m'], **{f'stress_{k}_db': r['stress'][k] for k in ('min', 'p5', 'med', 'p95', 'max')},
                                   points_fall_share=r['stress']['below0'], third_octaves_fall_share=r['stress_band']['below0'],
                                   line_min_db=r['stress_line']['min'], line_max_db=r['stress_line']['max'],
                                   bound_low_median_db=r['bound_low']['med'] if 'bound_low' in r else '',
                                   bound_high_median_db=r['bound_high']['med'] if 'bound_high' in r else ''))
write('margin_models', info); write('margin_ways_by_trial', trials)

rows = []
for m in ('barc', 'frame'):
    for r in json.load(open(f'{MW}/state_{m}.json')):
        rows.append(dict(model=MODEL[m], trial=r['seed'], setup=SETUP[r['test']], drive_estimate=METHOD[r['method']], stated_on=r['rule'],
                         scale_db=r['scale_db'], stress_p5_db=r['p5'], stress_mean_db=r['mean'], stress_p95_db=r['p95'],
                         share_under_field=r['under_field'], share_under_margin=r['under_margin']))
write('level_over_field', rows)
write('one_of_two_controls', json.load(open(f'{MR}/derivation_checks.json'))['one_of_two_controls_raised'])

rows = []
for r in json.load(open(f'{CK}/weight_sweep.json')):
    q = lambda k: dict(zip(('p5', 'med', 'p95'), r[k]))
    rows.append(dict(model=MODEL[r['model']], trial=r['seed'], setup=SETUP[r['test']], weight='none' if r['weight'] is None else r['weight'],
                     **{f'stress_change_3db_{s}_db': v for s, v in q('step8_3').items()}, stress_change_3db_min_db=r['step8_3_min'],
                     **{f'stress_over_field_{s}_db': v for s, v in q('field').items()}))
write('weight_sweep', rows)
rows = [dict(model=MODEL[a], trial=b, drive_estimate=METHOD[c], stress_change_less_factor_2_db=d, control_level_change_least_db=e, control_level_change_most_db=f)
        for a, b, c, d, e, f in re.findall(r'(barc|frame) (\d) (\w+) .*max (\S+) channel rms levels changed by (\S+) to (\S+) dB', text('unseen_part'))]
write('unseen_part', rows)

# ---- damage study
rows, keep = [], ('least_narrowband', 'stress_ratio_max', 'ers_db_max', 'ers_axis_db', 'ers_direction_db', 'asd_ratio_axis', 'asd_ratio_direction', 'rms_ratio_axis')
NAME = dict(zip(keep, ('least_narrowband_db', 'stress_ratio_max', 'extreme_stress_db', 'extreme_response_axes_db', 'extreme_response_directions_db',
                       'density_ratio_axis', 'density_ratio_direction', 'rms_ratio_axis')))
for p in sorted(glob.glob(f'{DW}/main/*.json')):
    d = json.load(open(p))
    for k, v in d['methods'].items():
        if k == LEFT_OUT:
            continue
        a = v['all']
        rows.append(dict(structure=STRUCTURE(d['structure']), family=d['family'], axes=d['axes'], exponent=d['b'], mission=d['seed'], rule=rule(k),
                         **{f'{s}_db': a[s] for s in ('median', 'p5', 'p95', 'least', 'most')}, share_under_1db=a['under1'],
                         **{NAME[s]: v.get(s, '') for s in keep}))
write('missions', rows)
rows = []
for r in read(f'{DR}/candidates.csv'):
    if r['candidate'] != LEFT_OUT:
        rows.append(dict(structures=MODEL[r['structures']], family=r['family'], axes=r['axes'], exponent=r['b'], rule=rule(r['candidate']), missions=r['missions'],
                         median_db=r['median'], width90_db=r['width90'], least_db=r['least'], most_db=r['most'],
                         share_of_points_under_1db=r['points_under_1db'], share_of_missions_with_under_1db=r['missions_with_under_1db']))
write('combination_rules', rows)
for name, src in (('caps', 'caps'), ('extreme_response', 'extreme_response')):
    write(name, [dict(r, structures=MODEL[r['structures']], candidate=rule(r['candidate'])) for r in read(f'{DR}/{src}.csv') if r['candidate'] != LEFT_OUT])
write('rainflow_points', [dict(structure=STRUCTURE(r['structure']), family=r['family'], mission=r['seed'], point=r['point'], rule=rule(r['method']),
                               **{k: r[k] for k in r if k.endswith('_db')}) for r in json.load(open(f'{DR}/rainflow.json'))])

# ---- independent checks
write('annex_average', [dict(structures=MODEL[a], family=b, missions=int(c), median_db=float(d), width90_db=float(e), least_db=float(f), most_db=float(g), missions_with_a_point_under_1db=int(h))
      for a, b, c, d, e, f, g, h in re.findall(r'(barc|frame) (\w+) (?:package derive_annex|annex average) missions (\d+) median (\S+) width90 (\S+) least (\S+) most (\S+) with a point under -1 dB (\d+)', text('annex_average'))])
rows = []
for line in text('mission_rules').splitlines():
    g = re.match(r'(barc|frame\d)\s+(.*?)\s+(per_axis|sum|average)\s+median\s+(\S+) width90\s+(\S+) least\s+(\S+) most\s+(\S+) \| .*: (\d+)/(\d+)', line)
    if g:
        rows.append(dict(structure=STRUCTURE(g[1]), missions_made=re.sub(r' \(as .*\)', '', g[2]), rule={'sum': 'damage_weighted_sum'}.get(g[3], g[3]),
                         missions=int(g[9]), median_db=float(g[4]), width90_db=float(g[5]), least_db=float(g[6]), most_db=float(g[7]), missions_with_a_point_under_1db=int(g[8])))
write('mission_rules_check', rows)
write('rainflow_low_points', [dict(structure=STRUCTURE(a), family=b, mission=int(c), exponent=float(d), rule=rule(e), point=int(f), dirlik_db=float(g), rainflow_db=float(h), standard_error_db=float(i))
      for a, b, c, d, e, f, g, h, i in re.findall(r'(\w+) (\w+) seed (\d+) b (\S+) (\w+) point (\d+) .*Dirlik (\S+) dB, rainflow (\S+) dB, standard error (\S+)', text('low_points_rainflow'))])
rows, fam = [], ''
for line in text('foot_motion').splitlines():
    g = re.match(r"(mixed|coherent) .*row", line); fam = g[1] if g else fam
    h = re.match(r'\s+(full foot motion|rigid, six axes|rigid, three translations) median of medians (\S+), median 90% width (\S+), least (\S+), most (\S+)', line)
    if h:
        rows.append(dict(family=fam, motion_applied=h[1], median_db=float(h[2]), width90_db=float(h[3]), least_db=float(h[4]), most_db=float(h[5])))
write('foot_motion', rows)

# ---- arithmetic
write('like_events', [dict(events=n, exponent=b, excess_db=10 * (1 - 2 / b) * math.log10(n)) for b in (4.0, 7.5, 9.0) for n in range(1, 21)])
one = lambda pattern, n: re.search(pattern, text(n))
g, r = one(r'a=1\.995\S+ largest line error (\S+) dB at (\S+) Hz, condition there (\S+);', 'rounding'), one(r'lowest response change dB (\S+) cases with a fall (\d+) of (\d+)', 'derivation_checks')
apart = one(r'events 2 mean-square bound (\S+) highest narrowband damage level (\S+) dB', 'events_apart')
turn = re.search(r'one event compressed 100 to 1, largest error dB (\S+)', open(f'{DR}/checks.txt').read())
ident = max(float(x) for x in re.findall(r'(?:waived\)|difference):? (\S+)', text('annex_identity')))
raised = {}
for tier, d, gain in (('realistic', .01, 1.5), ('strong', .03, 3.0)):
    a = 10 ** .15; f, z = (1 - d * a) / (1 - d), (1 + (gain - 1) * a) / gain
    raised[tier] = (100 * (z - 1), 100 * (f - 1), 3 - 10 * math.log10(z) - 30 * math.log10(f))
hyp = json.load(open(f'{MR}/hypotheses.json'))
write('single_numbers', [dict(quantity=k, value=v, unit=u, section=s, source=c) for k, v, u, s, c in (
    ('uniform margin, largest error in rms stress', max(hyp[m]['H1 uniform, largest error in rms stress, dB'] for m in ('barc', 'frame')), 'dB', '3.4', 'margin_study/hypotheses.py'),
    ('uniform margin, largest departure at one line', float(g[1]), 'dB', '4.1', 'checks/rounding.py'),
    ('condition number at that line', float(g[3]), '', '4.1', 'checks/rounding.py'),
    ('levels-only drive method, unequal raises: lowest response change', float(r[1]), 'dB', '4.3', 'checks/derivation_checks.py'),
    ('levels-only drive method, unequal raises: cases with a fall', int(r[2]), f'of {r[3]}', '4.3', 'checks/derivation_checks.py'),
    ('damping change imposed, smaller', raised['realistic'][0], 'percent', '4.7', 'make_tables.py'),
    ('frequency change imposed, smaller', raised['realistic'][1], 'percent', '4.7', 'make_tables.py'),
    ('drives raised 3 dB, one lightly damped mode, smaller change', raised['realistic'][2], 'dB', '4.7', 'make_tables.py'),
    ('damping change imposed, larger', raised['strong'][0], 'percent', '4.7', 'make_tables.py'),
    ('frequency change imposed, larger', raised['strong'][1], 'percent', '4.7', 'make_tables.py'),
    ('drives raised 3 dB, one lightly damped mode, larger change', raised['strong'][2], 'dB', '4.7', 'make_tables.py'),
    ('one event compressed 100 to 1, largest error', float(turn[1]), 'dB', '6.1', 'damage_study/check_forms.py'),
    ('annex method, cap waived, against the average by time, largest relative difference', ident, '', '6.3', 'checks/annex_identity.py'),
    ('two events 20 and 2,000 Hz, largest excess of the damage-weighted sum in narrowband damage', float(apart[2]), 'dB', '6.4', 'checks/events_apart.py'),
    ('two events, limit on the excess in mean square', float(apart[1]), 'dB', '6.4', 'checks/events_apart.py'))])
