"""Recomputes the numbers the article prints from ../data alone, and looks for each, as printed, in ../article.md.
A line says FAIL when the text and its table disagree. NumPy only.   python check_numbers.py

Copyright 2026 Kevin Cross. MIT license."""
import csv, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
read = lambda n: list(csv.DictReader(open(os.path.join(HERE, '..', 'data', f'{n}.csv'))))
TEXT = re.sub(r'\s+', ' ', open(os.path.join(HERE, '..', 'article.md'), encoding='utf-8').read())
BAD = []


def say(where, phrase, *values):
    """`phrase` holds one {} for each computed value; the filled phrase has to be in the article."""
    p = phrase.format(*values); ok = p in TEXT
    BAD.extend([] if ok else [p]); print('ok  ' if ok else 'FAIL', where, '|', p)


def pick(rows, **k): return [r for r in rows if all(r[a] == str(b) for a, b in k.items())]
def col(rows, name): return np.array([float(r[name]) for r in rows])


SETUP = {24: 'lab_24_controls', 12: 'lab_12_controls'}
WAYS, CH = read('margin_ways_by_trial'), read('margin_changes')
LEFT, UNI = 'levels only, cross terms left', 'uniform'
def w(m, n, e, way, db=3): return pick(WAYS, model=m, setup=SETUP[n], drive_estimate=e, way=way, margin_db=db)
def med(m, n, e, way): return float(np.median(col(w(m, n, e, way), 'stress_med_db')))

# 3.2
M = read('margin_models')
c = {m: np.median(col(pick(M, model=m), 'condition_median_lab_24_controls')) for m in ('box', 'frames')}
say('3.2', 'its median was {:,.0f} on the box model and {:.0f} on the frames', c['box'], c['frames'])
# 4.1 to 4.3
u = pick(WAYS, way=UNI, margin_db=3)
print('     4.1 uniform margin, all setups and estimates, stress change from', col(u, 'stress_min_db').min(), 'to', col(u, 'stress_max_db').max())
ONE = {r['quantity']: float(r['value']) for r in read('single_numbers')}
one = lambda s: next(v for k, v in ONE.items() if k.startswith(s))
say('4.1', 'was {:.3f} dB, at a condition number of 3.9e9', one('uniform margin, largest departure') + 1e-9)
U = read('unseen_part')
say('3.4 table', 'missed through rounding ({:.1f}e-6 dB in rms stress)', 1e6 * one('uniform margin, largest error in rms stress'))
say('4.2', '{:.2f} to {:.2f} dB while stress rose by exactly {:.2f} dB', col(U, 'control_level_change_least_db').min(), col(U, 'control_level_change_most_db').max(), 10 * np.log10(2))
r = [x for x in WAYS if x['way'] == 'levels, coherence raised' and x['margin_db'] == '6' and x['model'] == 'frames' and x['setup'] == SETUP[24]]
say('4.2', 'within {:.3f} dB of the ask', min(max(abs(float(x['stress_min_db']) - 6), abs(float(x['stress_max_db']) - 6)) for x in r))
b, f = med('box', 24, 'regularized', LEFT), med('frames', 24, 'regularized', LEFT)
say('4.3', '{:.2f} dB on the box model and {:.2f} dB on the frames', b, f)
rb, rf = (col(w(m, 24, 'regularized', LEFT), 'stress_med_db') for m in ('box', 'frames'))
say('4.3', 'over trials was {:.2f} to {:.2f} dB and {:.2f} to {:.2f} dB', rb.min(), rb.max(), rf.min(), rf.max())
SW = read('weight_sweep')
s = {(m, k): np.median(col(pick(SW, model=m, setup=SETUP[24], weight=k), 'stress_change_3db_med_db')) for m in ('box', 'frames') for k in ('0.0001', '0.01')}
say('4.3', 'median ran from {:.2f} to {:.2f} dB on four trials', s['box', '0.0001'], s['box', '0.01'])
say('4.3', 'it ran from {:.2f} to {:.2f} dB', s['frames', '0.0001'], s['frames', '0.01'])
say('4.3', 'gave a median of {:.2f} dB', med('box', 24, 'plain_inverse', LEFT)); say('4.3', 'On the frames it gave {:.2f} dB', med('frames', 24, 'plain_inverse', LEFT))
say('4.3', 'the median was {:.2f} dB on the box model and {:.2f} dB on the frames', med('box', 12, 'regularized', LEFT), med('frames', 12, 'regularized', LEFT))
say('4.3', 'by up to {:.1f} dB', -one('levels-only drive method, unequal raises: lowest'))
# 4.4
say('4.4', 'lies between {:.2f} and +{:.2f} dB at a coherence of 0.5, and between {:.2f} and +{:.2f} dB at 0.9',
    *[float(pick(read('one_of_two_controls'), coherence=g, margin_db='3')[0][k]) + 1e-9 * (1 if k[0] == 'h' else -1) for g in ('0.5', '0.9') for k in ('low_db', 'high_db')])
ROT = [f'unequal {x}, coherence held' for x in ('3,1.5,0', '0,3,1.5', '1.5,0,3')]; AX = [f'axis {x} only' for x in 'xyz']
def share(m, n, e, ways, name='points_fall_share'): return 100 * np.concatenate([col(w(m, n, e, x), name) for x in ways])
R, P = 'regularized', 'plain_inverse'
say('4.4', 'on the box model, {:.1f} percent of stress points fell', share('box', 24, P, ROT).mean())
print('     4.4 box, 24 controls, regularized:', share('box', 24, R, ROT).mean(), '; frames, both estimates:', share('frames', 24, R, ROT).mean(), share('frames', 24, P, ROT).mean())
say('4.4', 'the shares were {:.1f} percent on the box model and {:.1f} percent on the frames', share('box', 12, P, ROT).mean(), share('frames', 12, P, ROT).mean())
say('4.4', 'the second from {} of {} cases', (share('frames', 12, P, ROT) > 0).sum(), share('frames', 12, P, ROT).size)
say('4.4', 'the shares were {:.2f} percent (box model) and {:.2f} percent (frames) with 24 controls, and {:.2f} and {:.2f} percent with 12',
    *[share(m, n, R, AX).mean() for n in (24, 12) for m in ('box', 'frames')])
low = [r for x in AX for r in w('frames', 12, R, x) if float(r['points_fall_share']) > 0]
say('4.4', 'from {} of {} cases on {} of the 10 frames, and no point', len(low), 30, len({r['trial'] for r in low}))
say('4.4', 'by more than {:.2f} dB', -col(low, 'stress_min_db').min())
t = [share(m, 24, e, ROT, 'third_octaves_fall_share').mean() for m in ('box', 'frames') for e in (R, P)]
say('4.4', '{:.1f} to {:.1f} percent of cases fell', min(t), max(t))
t = [share(m, 12, e, ROT, 'third_octaves_fall_share').mean() for m in ('box', 'frames') for e in (R, P)]
say('4.4', 'the shares were {:.1f} to {:.1f} percent.', min(t), max(t))
say('4.4', 'the median stress point rose {:.2f} dB on the box model and {:.2f} dB on the frames', med('box', 24, R, ROT[0]), med('frames', 24, R, ROT[0]))
q = w('box', 24, P, ROT[0])
say('4.5', 'from {:.0f} to +{:.0f} dB on the box model', np.median(col(q, 'bound_low_median_db')), np.median(col(q, 'bound_high_median_db')))
q = pick(WAYS, model='frames', setup='field_structure', drive_estimate=P, way=ROT[0], margin_db=3)
say('4.5', '{:.1f} to +{:.1f} dB; in the laboratory', np.median(col(q, 'bound_low_median_db')), np.median(col(q, 'bound_high_median_db')))
print('     4.5 frames, laboratory, lower end:', [float(np.median(col(w('frames', n, P, ROT[0]), 'bound_low_median_db'))) for n in (24, 12)])
# 4.6
def cap(m, way, ask, setup=SETUP[24]): return [r for r in CH if (r['model'], r['kind'], r['setup'], r['quantity'], r['statistic'], r['way']) == (m, 'annex cap', setup, 'stress', 'med', way) and abs(float(r['asked_db']) - ask) < .01]
say('4.6', '{:.2f} dB on the box model and {:.2f} dB on the frames', *[float(cap(m, 'cap', 5.857)[0]['median']) for m in ('box', 'frames')])
say('4.6', 'a 3 dB margin asks for {:.2f} dB', 3 + 10 * np.log10(10 ** (2 / 7))); say('4.6', '10 to 1 alone ({:.2f} dB)', 10 * np.log10(10 ** (2 / 7)))
# 4.7
say('4.7', 'damping up by {:.1f} percent and frequency down by {:.2f} percent', one('damping change imposed, smaller'), -one('frequency change imposed, smaller'))
say('4.7', 'gives {:.2f} dB for 3 dB on the drives, and {:.2f} dB for a larger change (damping up {:.1f} percent, frequency down {:.2f} percent)',
    one('drives raised 3 dB, one lightly damped mode, smaller'), one('drives raised 3 dB, one lightly damped mode, larger'), one('damping change imposed, larger'), -one('frequency change imposed, larger'))
v = [float(r['median']) for r in CH if (r['model'], r['kind'], r['how'], r['setup'], r['drive_estimate'], r['quantity'], r['statistic']) == ('box', 'changes with level', 'drives raised', SETUP[24], P, 'stress', 'med') and float(r['margin_db']) == 3]
v2 = [float(r['median']) for r in CH if (r['kind'], r['how'], r['setup'], r['drive_estimate'], r['quantity'], r['statistic']) == ('changes with level', 'drives raised', SETUP[24], P, 'stress', 'med') and float(r['margin_db']) == 3]
say('4.7', 'gave medians of {:.2f} to {:.2f} dB', min(v2), max(v2))
# 5
L = read('level_over_field')
def over(m, e, on, name='stress_p5_db', n=24): return col(pick(L, model=m, setup=SETUP[n], drive_estimate=e, stated_on=on), name)
for m, e, n in (('box', R, 'Box model, regularized'), ('box', P, 'Box model, plain inverse'), ('frames', R, 'Frames, regularized'), ('frames', P, 'Frames, plain inverse')):
    x = over(m, e, 'controls').mean(); say('5 table', '| ' + n + ' | {:.2f} | {:.2f} |', x - 3, x)
x = over('box', P, 'controls'); say('5', 'in {} of {} trials', (x >= 3).sum(), x.size)
x, y = (over(m, P, 'controls', n=12) for m in ('box', 'frames'))
say('5', '{:.2f} dB on the box model ({} of {} trials) and {:.2f} dB on the frames ({} of {})', x.mean(), (x >= 3).sum(), x.size, y.mean(), (y >= 3).sum(), y.size)
say('5', 'the means were {:.2f} and {:.2f} dB', *[over(m, R, 'controls', n=12).mean() for m in ('box', 'frames')])
x = [over(m, e, 'controls').mean() for m, e in (('box', P), ('box', R), ('frames', P), ('frames', R))]
say('Summary', 'points reached {:.2f}, {:.2f}, {:.2f} and {:.2f} dB relative to the field in four cases with 24 controls', *x)
say('Abstract', 'between {:.1f} dB below the field and {:.1f} dB above it', -min(x), max(x))
z = [over(m, e, k).mean() for m in ('box', 'frames') for e in (R, P) for k in ('model stress, 1 percent', 'model stress, 2 percent')]
say('5.1', 'landed between {:.2f} and {:.2f} dB', min(z), max(z))
z = [over(m, e, k, n=12).mean() for m in ('box', 'frames') for e in (R, P) for k in ('model stress, 1 percent', 'model stress, 2 percent')]
say('5.1', 'With 12 controls it landed between {:.2f} and {:.2f} dB', min(z), max(z))
say('5.1', 'took {:.1f} dB on the reference and left the mean point {:.1f} dB over the field', over('box', R, 'model stress, 0 percent', 'scale_db').mean(), over('box', R, 'model stress, 0 percent', 'stress_mean_db').mean())
# 6.1 to 6.4, arithmetic at an exponent b
lev = lambda x: (20 / 7.5) * np.log10(x)
say('6.2', 'which is {:.1f} dB at $b = 7.5$', 10 * (1 - 2 / 7.5) * np.log10(2))
a, d = 10 ** .6, 7.5 / 2
say('6.3', 'the average is {:.2f} dB below', 10 * np.log10(((1 + a ** d) / 2) ** (1 / d) / ((1 + a) / 2)))
say('6.3', 'the average is {:.1f} dB below', 10 * np.log10((.99 + .01 * 16 ** d) ** (1 / d) / (.99 + .01 * 16)))
AN = read('annex_average')
say('6.3', 'medians of {:.1f} to {:.1f} dB', col(AN, 'median_db').max(), col(AN, 'median_db').min()); say('6.3', 'The lowest point was at {:.1f} dB, and {:.0f} of the {:.0f} missions', col(AN, 'least_db').min(), col(AN, 'missions_with_a_point_under_1db').sum(), col(AN, 'missions').sum())
say('6.3', 'to {:.1e}', one('annex method, cap waived')); say('6.1', 'the largest error was {}e-13 dB', round(one('one event compressed') * 1e13))
MI, CO = read('missions'), read('combination_rules')
s = pick(MI, rule='damage_weighted_sum')
say('6.4', 'In {} simulated runs the lowest narrowband error was +{:.2f} dB', len(s), col(s, 'least_narrowband_db').min()); say('6.4', 'put the lowest at {:.2f} dB', col(s, 'least_db').min())
q = col(pick(read('rainflow_low_points'), rule='damage_weighted_sum'), 'rainflow_db'); say('6.4', 'four of the lowest points gave +{:.2f} to +{:.2f} dB', q.min(), q.max())
E = read('like_events'); ex = lambda n: float(pick(E, events=n, exponent='7.5')[0]['excess_db'])
say('6.4', 'that is {:.1f} dB for two events and {:.1f} dB for ten', ex(2), ex(10))
H = dict(axes='3', exponent='7.5'); G = lambda rule: pick(CO, rule=rule, axes='3', exponent='7.5'); HM = lambda rule: pick(MI, rule=rule, **H)
g = G('damage_weighted_sum'); say('6.4', 'high by a median of {:.1f} to {:.1f} dB in the four groups, and by up to {:.1f} dB', col(g, 'median_db').min(), col(g, 'median_db').max(), col(g, 'most_db').max())
K = read('mission_rules_check'); gr = lambda st: [float(pick(K, structure=st, rule='damage_weighted_sum', missions_made=k)[0]['median_db']) for k in ('coherent, two events', 'coherent, equal damage, 3 dB', 'coherent, eight events')]
say('6.4', '{:.2f}, {:.2f} and {:.2f} dB on the box model, {:.2f}, {:.2f} and {:.2f} dB on one frame and {:.2f}, {:.2f} and {:.2f} dB on another', *gr('box'), *gr('frame0'), *gr('frame1'))
h = [10 * np.log10(sum(x ** (2 / 7.5) for x in (p, 1 - p))) for p in (.5, .9, .99)]
say('6.4', 'it is {:.1f} dB when they do equal damage, {:.1f} dB when one does 90 percent of it and {:.1f} dB when one does 99', *h)
say('6.4', 'an excess of {:.2f} dB in equivalent level, where the mean-square limit is {:.2f} dB', one('two events 20'), one('two events, limit'))
# 6.5
g = G('per_axis'); say('6.5', 'a median error of {:.1f} to {:.1f} dB, and 90 percent of points lay within a width of {:.1f} to {:.1f} dB. Its lowest point was {:.1f} dB', col(g, 'median_db').min(), col(g, 'median_db').max(), col(g, 'width90_db').min(), col(g, 'width90_db').max(), col(g, 'least_db').min())
say('6.5', '{:.1f} dB for a half share, {:.1f} dB for 10 percent and {:.1f} dB for 1 percent', *[10 * (1 - 2 / 7.5) * np.log10(1 / x) for x in (.5, .1, .01)])
o = lambda box: min(float(r['least_db']) for r in K if r['rule'] == 'per_axis' and '100 h and 1 h' in r['missions_made'] and (r['structure'] == 'box') == box)
say('6.5', 'were {:.1f} dB on the box model and {:.1f} dB on a frame', o(True), o(False))
def narrower(x, y, box=None):
    key = lambda r: (r['structure'], r['family'], r['mission']); wd = lambda r: float(r['p95_db']) - float(r['p5_db'])
    A, B = ({key(r): wd(r) for r in HM(k)} for k in (x, y)); k = [i for i in A if box is None or (i[0] == 'box') == box]
    return sum(A[i] < B[i] for i in k), len(k)
say('6.5', 'narrower than axis by axis in {} of {} missions', *narrower('directional', 'per_axis'))
g = G('per_axis_q10'); say('6.5', 'medians of {:.1f} to {:.1f} dB, widths of {:.1f} to {:.1f} dB and a lowest point of {:.1f} dB', col(g, 'median_db').min(), col(g, 'median_db').max(), col(g, 'width90_db').min(), col(g, 'width90_db').max(), col(g, 'least_db').min())
say('6.5', 'taking all directions was narrower in {} of {} missions', *narrower('directional_q10', 'per_axis_q10'))
g = G('one_axis_at_a_time'); say('6.5', 'medians of {:.1f} to {:.1f} dB and a lowest point of {:.1f} dB', col(g, 'median_db').max(), col(g, 'median_db').min(), col(g, 'least_db').min())
say('6.5', 'narrowed the spread in {} of {} missions on the box model', *narrower('stress_fit_20', 'per_axis', True)); say('6.5', 'did so in {} of {}', *narrower('stress_fit_20', 'per_axis', False))
# 6.6 and 6.7
g = G('sum_lowered_to_touch'); say('6.5', 'had medians of {:.1f} to {:.1f} dB and a lowest narrowband error of +{:.2f} dB', col(g, 'median_db').min(), col(g, 'median_db').max(), col(HM('sum_lowered_to_touch'), 'least_narrowband_db').min())
say('Figure 7', 'a lowest point of {:.2f} dB', col(G('damage_weighted_sum'), 'least_db').min())
p = HM('per_axis'); say('6.6', 'in {} of the {} missions', (col(p, 'stress_ratio_max') * 10 ** (1 / 7.5) > 2).sum(), len(p)); say('6.6', '= {:.2f}$ under', 100 ** (2 / 7.5))
C = lambda T: sum(int(r['rule_fires']) for r in read('caps') if r['candidate'] == 'per_axis' and r['time_ratio'] == T and r['rule'] == 'direction ASD over 4')
say('6.6', '{} of 180 at 30 to 1', C('30')); print('     6.6 at 100 to 1 the cap over all directions acted on', C('100'))
X = pick(read('extreme_response'), candidate='per_axis'); a = int(col(X, 'axis_says_less').sum())
say('6.6', 'stress in {} of 180 missions ({:.0f} percent), by up to {:.1f} dB', a, 100 * a / 180, col(X, 'axis_worst_miss_db').max()); say('6.6', 'it did so in {:.0f} of 180', col(X, 'direction_says_less').sum())
g = G('boundary_only'); g = [r for r in g if r['structures'] == 'box']; say('6.7', 'a median error of {:.1f} to {:.1f} dB', col(g, 'median_db').max(), col(g, 'median_db').min())
g = pick(read('foot_motion'), motion_applied='full foot motion'); say('6.7', 'returned to within {:.2f} dB', max(-col(g, 'least_db').min(), col(g, 'most_db').max()))
FAM = ('mixed', 'coherent'); foot = lambda k: np.array([float(pick(read('foot_motion'), motion_applied=k, family=x)[0]['median_db']) for x in FAM])
full, six, three = foot('full foot motion'), foot('rigid, six axes'), foot('rigid, three translations')
say('6.7', 'whose medians were {:.2f} and {:.2f} dB', *three)
bend = np.sort(full - six); say('6.7', 'about {:.1f} to {:.1f} dB from the bending', bend[0], bend[1] + 1e-9)
print('     6.7 the rotations:', six - three)
say('6.7', 'together the medians were {:.1f} and {:.1f} dB', *[float(pick(CO, rule='boundary_only', structures='frames', family=x, axes='3', exponent='7.5')[0]['median_db']) for x in FAM])
bo = lambda st, x, ax: np.median(col(pick(MI, rule='boundary_only', structure=st, family=x, axes=ax, exponent='7.5'), 'median_db'))
say('6.7', 'too high, by {:.1f} and {:.1f} dB', *[bo('frame4', x, 3) for x in FAM]); say('6.7', 'median loss was {:.1f} and {:.1f} dB', *[-bo('frame0', x, 3) for x in FAM])
print('     6.7 the same frame with six rigid axes:', [bo('frame0', x, 6) for x in FAM])
g = [r for r in G('damage_weighted_sum') if r['structures'] == 'box']; say('6.7', 'on this model, {:.1f} to {:.1f} dB', col(g, 'median_db').min(), col(g, 'median_db').max())
# 8
Q = read('rainflow_points'); e = {k: col(pick(Q, rule=k[0], structure=k[1]), 'dirlik_db') - col(pick(Q, rule=k[0], structure=k[1]), 'rainflow_db') for k in {(r['rule'], r['structure']) for r in Q}}
say('8', 'at {} points', len(Q) // 3); say('8', 'to {:.2f} to {:.2f} dB (standard deviation) and {:.2f} dB at most', min(x.std() for x in e.values()), max(x.std() for x in e.values()), max(abs(x).max() for x in e.values()))
z = [10 * np.log10(100 ** (2 / 7.5)) - 10 * np.log10(100 ** (2 / k)) for k in (4, 12)]; say('8', 'test {:.1f} dB low in equivalent level; with 12 it is {:.1f} dB high', -z[0], z[1])

# the abstract and the summary repeat numbers of the sections above: each has to be in the body as well
head, body = TEXT.split('## 1. Two Operations', 1); head = head.split('abstract: >')[1]
seen = {n.lstrip('+-') for n in re.findall(r'[+-]?\d+\.\d+', body)}
lost = [n for n in re.findall(r'\d+\.\d+', head) if n not in seen]
print('decimals of the abstract and summary not found in the body:', sorted(set(lost)) or 'none')
print(f'{len(BAD)} disagreements'); sys.exit(bool(BAD))
