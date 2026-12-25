"""Checks the article's simulated numbers: that the text prints them, and that the tables in ../data give them.

    python3 code/check_numbers.py [article.md]

SAID holds, for each check, the words of the article that carry its numbers. A check passes only if those words stand
in the section named, the numbers compared are printed in them, and each number is the table's value rounded as
printed. A sentence reworded in the article therefore fails until it is read again. Without the article's source (the
downloaded bundle does not hold it) only the tables are compared, and the last line says so. Needs numpy and scipy.
"""
import csv
import re
import sys
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

DATA = Path(__file__).resolve().parent.parent / 'data'
FRAMES = ('frame0', 'frame1', 'frame2')
ALL = ('barc', *FRAMES)
ARTICLE = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA.parent / 'article.md'
WORDS = {'none': '0.0', 'one': '1', 'two': '2', 'three': '3', 'five': '5', 'nine': '9', 'twelve': '12'}
bad = n_checked = 0
SAID = {
    ('3.2', 'medium, frequency error, median, box'): 'median frequency error 4.1 percent on the box',
    ('3.2', 'medium, frequency error, median, frames, least and most'): '2.1 to 2.9 percent on the frames',
    ('3.2', 'medium, frequency error, 90th percentile, least and most'): 'with 9.6 to 10.3 percent at the 90th percentile',
    ('3.2', 'medium, median MAC, box, frames least and most'): 'median MAC 0.95 and 0.82 to 0.87',
    ('3.2', 'large, frequency error, median'): 'median frequency error 8.6 percent and 6.3 to 6.6 percent',
    ('3.2', 'large, median MAC'): 'median MAC 0.86 and 0.69 to 0.73',
    ('4.1', 'largest rise of a designed median'): 'with a few rises, the largest about 1 dB',
    ('4.1', 'Figure 2, median at 2 points, least and most'): 'from about 8 to 16 dB at 2 points',
    ('4.2', 'rank correlation: inside, cumulative, fitted'): "with the modes inside the band was 0.80; with all modes up to the band's top it was 0.92, and with the fitted modes 0.91",
    ('4.2', 'channels a fitted mode, median and 90th percentile'): '1.3 times the count in the median and 1.6 times at the 90th percentile',
    ('4.2', 'bands never within 3 dB'): 'Nine frame bands never reached 3 dB',
    ('4.2', 'box, 230 to 350 Hz: inside, fitted, channels'): 'It has one mode inside it. The fit uses 11, and 12 channels were needed.',
    ('4.2', 'need over the modes within 1.5, three fits'): 'the median need was 0.83, 1.30 and 1.71 times',
    ('4.2', "rank correlation with the fit's own modes, factors 1.5, 2.0, 1.0"): 'the rank correlation was 0.91 and 0.87 for the two wider fits and only 0.39',
    ('4.2', 'narrowest fit, frames and box'): '0.71 on the frames and 0.07 on the box',
    ('4.2', 'narrowest fit, 90th percentile of need over own modes'): 'the need at the 90th percentile was 3.1 times',
    ('4.2', 'narrowest fit, box bands not met'): 'five of 16 bands',
    ('4.2', 'narrowest fit, least and most dB in them'): 'stayed at 3.4 to 5.7 dB with 90 channels',
    ('4.2', 'their modes'): 'used only 8 to 10 modes in them',
    ('4.2', 'correlation of the two counts'): 'The two counts correlate at 0.97',
    ('4.3', 'fall from two to four times'): 'fell by 0.18 dB on the box and by 0.16, 0.41 and 0.29 dB on frames 0, 1 and 2',
    ('4.3', 'left at four times, medium'): '0.74 dB on the box with medium model error and 0.94 dB with large, and 0.28 to 0.47 dB',
    ('4.3', 'left at four times, large'): '0.94 dB with large, and 0.28 to 0.47 dB and 0.35 to 0.59 dB on the frames',
    ('4.4', 'share within 3 dB, medium'): 'tie at 98 percent on the box, and uniaxial is higher on the three frames: 73 against 58, 89 against 72 and 79 against 57 percent',
    ('4.4', 'share within 3 dB, uni_channels'): 'tie at 98 percent on the box, and uniaxial is higher on the three frames: 73 against 58, 89 against 72 and 79 against 57 percent',
    ('4.4', 'uniaxial places'): 'used 38 places on the box and 26 or 27 on the frames',
    ('4.4', 'random, box: uniaxial ahead at every count'): 'With random layouts the uniaxial gauges did better on the box at every count tried',
    ('4.4', 'random, box: under 1 percent ahead at 72 channels'): 'by little at 72 channels',
    ('4.4', 'random, frames: none ahead at every count'): 'there was no consistent gain on the frames',
    ('4.4', 'designed, frames: uniaxial ahead at 24, 36 and 48 channels'): 'In designed layouts the gain was seen on all three frames at 24 to 48 channels',
    ('4.4', 'designed, frames: within 2 percent at 72 channels'): 'was gone at 72',
    ('4.4', 'designed, 18 channels: uniaxial ahead on frames 1 and 2 only'): 'with 18 channels the uniaxial layout did better on frames 1 and 2 and the triaxial one on frame 0',
    ('4.5', 'good level, stress over 3 dB, medium'): '3 percent on the box and 13 to 15 percent on the frames',
    ('4.5', 'good level, stress over 3 dB, large'): '49 percent on the box and 33 to 37 percent on the frames',
    ('4.5', 'stress-aware layout, change'): 'changed the median stress error by 0.01 to 0.14 dB',
    ('4.5', 'the same under the fitted modes'): 'It helped by 0.5 to 1.1 dB only with fewer channels than fitted modes',
    ('4.5', 'box, large error, stress at 6 and 30 points'): 'was 3.0 dB with 6 points and still 3.0 dB with 30',
    ('4.5', 'frames, large error, stress at 30 points'): 'On the frames it fell to 2.2 to 2.5 dB at 30 points',
    ('5.1', 'rule, false passes'): '3 percent of its passes on the box and 2 percent on the frames were false',
    ('5.1', 'rule, false fails'): 'It rejected 16 and 47 percent of the good cases',
    ('5.1', 'rule in stress, large error'): 'its false passes in stress were 48 percent on the box and 25 percent on the frames',
    ('5.1', 'at the smallest count: box, frames least and most'): '17 percent of the cases on the box and 2 to 15 percent on the frames were over 3 dB',
    ('5.1', 'separate simulation, false_pass_percent'): 'False passes were 5.3 percent on the box and none on frame 1',
    ('5.1', 'separate simulation, false_fail_percent'): 'false fails 13.9 and 40.7 percent',
    ('5.2', 'rehearsal, false passes'): 'its false passes were 3 percent on both families',
    ('5.2', 'rehearsal, false fails'): 'its false fails 9 percent on the box and 12 percent on the frames',
    ('5.2', 'rehearsal, wrong size, level'): 'acceleration level were 3 percent on the box and 4 percent on the frames pooled',
    ('5.2', 'rehearsal, wrong size, stress'): 'In stress they were 48 percent on the box and 27 percent on the frames',
    ('5.2', 'rehearsal, wrong size, frame 2'): 'but 7 percent on frame 2',
    ('5.2', 'other kinds, frames, level'): "Errors in the frames' mass, host and damping left false passes in acceleration level at 1 to 5 percent",
    ('5.2', 'other kinds, box, level'): 'soft spots, one soft part and damping on the box left them at 5 percent',
    ('5.2', 'other kinds, box, stress, most'): 'with up to 6 percent in stress',
    ('5.2', 'joints, stress'): 'false passes in stress rose to about 36 percent on each frame',
    ('5.2', 'joints, level'): 'to 33 percent on frame 2 (3 and 4 percent on the others)',
    ('5.2', 'joints, median MAC'): 'with a median MAC of 0.53 to 0.57',
    ('5.3', 'every gauge, false fails'): 'it rejected 94 percent of the good cases on the box and 99 percent on the frames',
    ('5.3', 'every gauge, false passes'): '3 percent on the box and 12 percent on the frames were false passes',
    ('5.3', 'its interval on the frames'): 'its interval is 7 to 17 percent',
    ('5.3', 'cases passed, false passes, those on frame 1'): '130 in all, and its interval is 7 to 17 percent; 13 of the 15 false passes were on frame 1',
    ('5.3', 'exact model, false fails'): 'the check still rejected 80 and 75 percent of the good cases',
    ('5.3', 'large designed layouts, false fails, box'): 'the reviewer found 95 percent false fails on the box',
    ('5.3', 'by rms, false fails'): 'gave 26 and 54 percent false fails',
    ('5.3', 'by rms, false passes, box'): 'On the box the rate was 4.9 percent',
    ('5.3', 'by rms, false passes, frames'): 'It also gave false passes of 17 percent on the frames',
    ('5.3', 'its interval on the box'): 'with an interval of 4.1 to 5.8',
    ('5.3', 'limit set on the box'): 'on 20 flights of the box came to 3.3 dB',
    ('5.3', 'false passes at that limit'): "It gave 6 percent on the box's other 20 flights and 20 percent on the frames",
    ('5.4', 'constructed case: least and most dB'): 'The targets were wrong by 69 to 85 dB',
    ('5.4', 'constructed case: worst gauge'): 'with a worst gauge of 0.66 dB',
    ('5.5', 'condition with host places, 60 points, least and most'): 'with condition numbers of 151 to 408',
    ('6', 'frame 0, wrong loads and package, 6 and 12 points'): '8 against 28 percent with 6 points, 18 against 38 with 12',
    ('7', 'plain, 12 channels, level_db_p50: box, frames least and most'): 'the median error was 6.4 dB on the box and 12.1 to 15.6 dB on the frames in acceleration',
    ('7', 'plain, 12 channels, stress_db_p50: box, frames least and most'): '7.8 dB and 12.8 to 13.5 dB in stress',
    ('7', 'tikhonov, 12 channels, level_db_p50: box, frames least and most'): 'gave 0.8 dB on the box and 3.9 to 6.2 dB on the frames in acceleration',
    ('7', 'tikhonov, 12 channels, stress_db_p50: box, frames least and most'): '0.2 dB and 3.1 to 3.2 dB in stress',
    ('7', 'tikhonov, 12 channels, gauge_db_p50: box, frames least and most'): 'The controls were then missed by 0.4 dB and 2.0 to 2.7 dB',
    ('7', 'plain, 9 channels, level_db_p50: box, frames least and most'): 'was 6.7 to 8.0 dB in acceleration and 3.9 to 4.5 dB in stress. On the box, with 9 channels, it was 2.0 and 0.6 dB',
    ('7', 'plain, 9 channels, stress_db_p50: box, frames least and most'): 'was 6.7 to 8.0 dB in acceleration and 3.9 to 4.5 dB in stress. On the box, with 9 channels, it was 2.0 and 0.6 dB',
}
used = set()


def sections():
    """the article's text by section number, a section ending at the next heading; white space made single"""
    out, now = {}, None
    for line in ARTICLE.read_text(encoding='utf-8').splitlines():
        head = re.match(r'#{2,3} (\d+(?:\.\d+)?)?', line)
        if head:
            now = head[1]
        out[now] = out.get(now, '') + ' ' + line
    return {k: ' '.join(v.split()) for k, v in out.items()}


TEXT = sections() if ARTICLE.is_file() else None


def said(where, what, printed=None, places=0):
    """'' if the article's words for this check stand in its section and print the number; else what is wrong"""
    used.add((where, what))
    words = SAID.get((where, what))
    if words is None:
        return 'no words given for this check'
    if printed is not None:
        numbers = [WORDS.get(w.lower(), w) for w in re.findall(r'\d+(?:\.\d+)?|[A-Za-z]+', words)]
        if f'{printed:.{places}f}' not in numbers:
            return f'{printed:.{places}f} is not in the words given'
    if TEXT is not None and words not in TEXT.get(where, ''):
        return 'the article does not print: ' + words
    return ''


def table(name, **want):
    rows = list(csv.DictReader(open(DATA / f'{name}.csv')))
    return [r for r in rows if all(r[k] in (v if isinstance(v, tuple) else (v,)) for k, v in want.items())]


def one(name, column, **want):
    r = table(name, **want)
    assert len(r) == 1, (name, want, len(r))
    return float(r[0][column])


def report(where, what, wrong, detail):
    global bad, n_checked
    n_checked += 1
    bad += bool(wrong)
    print(f"{'BAD' if wrong else 'ok '} {where:4s} {what}: {detail}{'; ' + wrong if wrong else ''}")


def check(where, what, printed, value, places):
    near = abs(float(value) - printed) <= 0.5 * 10 ** -places + 1e-6
    report(where, what, said(where, what, printed, places) or ('' if near else 'the table differs'), f'article {printed:.{places}f}, data {float(value):.4g}')


def holds(where, what, true):
    """a statement in words that the tables bear out or do not"""
    report(where, what, said(where, what) or ('' if true else 'the tables do not bear it out'), 'a statement')


def several(where, what, printed, values, places):
    for p, v in zip(printed, values, strict=True):
        check(where, what, p, v, places)


# 3.2 model error
m = lambda size, column, names=ALL: [one('model_error', column, structure=n, model_error=size) for n in names]
several('3.2', 'medium, frequency error, median, box', [4.1], m('medium', 'frequency_error_p50_percent', ('barc',)), 1)
v = m('medium', 'frequency_error_p50_percent', FRAMES)
several('3.2', 'medium, frequency error, median, frames, least and most', [2.1, 2.9], [min(v), max(v)], 1)
v = m('medium', 'frequency_error_p90_percent')
several('3.2', 'medium, frequency error, 90th percentile, least and most', [9.6, 10.3], [min(v), max(v)], 1)
v = m('medium', 'best_mac_p50')
several('3.2', 'medium, median MAC, box, frames least and most', [0.95, 0.82, 0.87], [v[0], min(v[1:]), max(v[1:])], 2)
v = m('large', 'frequency_error_p50_percent')
several('3.2', 'large, frequency error, median', [8.6, 6.3, 6.6], [v[0], min(v[1:]), max(v[1:])], 1)
v = m('large', 'best_mac_p50')
several('3.2', 'large, median MAC', [0.86, 0.69, 0.73], [v[0], min(v[1:]), max(v[1:])], 2)

# 4.1 error against count
v = {lay: [[float(r['level_p50']) for r in table('error_by_count', structure=n, condition='medium', layout=lay, fit='f1.5')] for n in ALL] for lay in ('ei', 'stress')}
check('4.1', 'largest rise of a designed median', 1, max(np.diff(x).max() for y in v.values() for x in y), 0)
several('4.1', 'Figure 2, median at 2 points, least and most', [8, 16], [min(x[0] for x in v['ei']), max(x[0] for x in v['ei'])], 0)

# 4.2 how many gauges
h1 = dict(condition='medium', layout='ei', fit='f1.5', error='level')
several('4.2', 'rank correlation: inside, cumulative, fitted', [0.80, 0.92, 0.91], [one('h1_rank_correlations', k, **h1) for k in ('inside', 'cumulative', 'fit1.5')], 2)
several('4.2', 'channels a fitted mode, median and 90th percentile', [1.3, 1.6], [one('predictors', k, condition='medium', fit='f1.5', predictor='fit1.5') for k in ('p50', 'p90')], 1)
check('4.2', 'bands never within 3 dB', 9, 64 - one('h1_rank_correlations', 'bands_met', **h1), 0)
r = table('channels_needed', structure='barc', low_hz='230', high_hz='350', **h1)[0]
several('4.2', 'box, 230 to 350 Hz: inside, fitted, channels', [1, 11, 12], [r['inside'], r['fit1.5'], r['channels']], 0)
own, ratio = {}, {}
for fit in ('f1.0', 'f1.5', 'f2.0'):
    r = table('channels_needed_by_fit', fit=fit)
    ch = np.array([float(x['channels']) for x in r])
    k, k15 = (np.array([float(x[c]) for x in r]) for c in (fit.replace('f', 'fit'), 'fit1.5'))
    y = np.where(np.isfinite(ch), ch, 1e9)
    box = np.array([x['structure'] == 'barc' for x in r])
    own[fit] = [spearmanr(k, y)[0], spearmanr(k[~box], y[~box])[0], spearmanr(k[box], y[box])[0]]
    ok = np.isfinite(ch)
    ratio[fit] = [np.median(ch[ok] / k15[ok]), np.percentile(ch[ok] / k[ok], 90)]
    if fit == 'f1.0':
        far = [(float(x['level_p50_at_90_channels']), int(x['fit1.0'])) for x, b, o in zip(r, box, ok) if b and not o]
several('4.2', 'need over the modes within 1.5, three fits', [0.83, 1.30, 1.71], [ratio[f][0] for f in ratio], 2)
several('4.2', "rank correlation with the fit's own modes, factors 1.5, 2.0, 1.0", [0.91, 0.87, 0.39], [own[f][0] for f in ('f1.5', 'f2.0', 'f1.0')], 2)
several('4.2', 'narrowest fit, frames and box', [0.71, 0.07], own['f1.0'][1:], 2)
check('4.2', 'narrowest fit, 90th percentile of need over own modes', 3.1, ratio['f1.0'][1], 1)
check('4.2', 'narrowest fit, box bands not met', 5, len(far), 0)
several('4.2', 'narrowest fit, least and most dB in them', [3.4, 5.7], [min(far)[0], max(far)[0]], 1)
several('4.2', 'their modes', [8, 10], [min(x[1] for x in far), max(x[1] for x in far)], 0)
b = table('band_modes')
check('4.2', 'correlation of the two counts', 0.97, spearmanr([float(x['fit1.5']) for x in b], [float(x['cumulative']) for x in b])[0], 2)

# 4.3 more channels
several('4.3', 'fall from two to four times', [0.18, 0.16, 0.41, 0.29], [one('h2_two_to_four_times', 'drop_2x_to_4x_p50_db', structure=n, condition='medium', fit='f1.5') for n in ALL], 2)
for size, a in (('medium', [0.74, 0.28, 0.47]), ('large', [0.94, 0.35, 0.59])):
    v = [one('h2_two_to_four_times', 'error_at_4x_p50_db', structure=n, condition=size, fit='f1.5') for n in ALL]
    several('4.3', f'left at four times, {size}', a, [v[0], min(v[1:]), max(v[1:])], 2)

# 4.4 uniaxial, 48 channels
for lay, cond, a in (('ei', 'medium', [98, 58, 72, 57]), ('ei', 'uni_channels', [98, 73, 89, 79])):
    several('4.4', f'share within 3 dB, {cond}', a, [100 * one('error_by_count', 'share_level_3db', structure=n, condition=cond, layout=lay, fit='f1.5', channels='48') for n in ALL], 0)
several('4.4', 'uniaxial places', [38, 27, 26, 26], [one('uniaxial_places', 'uniaxial_places', structure=n, channels='48') for n in ALL], 0)

# the seven channel counts both kinds of gauge were run at: share within 3 dB (percent) and median error, uniaxial and triaxial
SEVEN = ('9', '12', '18', '24', '36', '48', '72')


def lead(n, lay, ch, column='share_level_3db'):
    uni, tri = (one('error_by_count', column, structure=n, condition=q, layout=lay, fit='f1.5', channels=ch) for q in ('uni_channels', 'medium'))
    return 100 * (uni - tri) if column == 'share_level_3db' else tri - uni


holds('4.4', 'random, box: uniaxial ahead at every count', all(lead('barc', 'random', q, c) > 0 for q in SEVEN for c in ('share_level_3db', 'level_p50')))
holds('4.4', 'random, box: under 1 percent ahead at 72 channels', 0 < lead('barc', 'random', '72') < 1)
holds('4.4', 'random, frames: none ahead at every count', not any(all(lead(n, 'random', q, c) > 0 for q in SEVEN) for n in FRAMES for c in ('share_level_3db', 'level_p50')))
holds('4.4', 'designed, frames: uniaxial ahead at 24, 36 and 48 channels', all(lead(n, 'ei', q) > 0 for n in FRAMES for q in ('24', '36', '48')))
holds('4.4', 'designed, frames: within 2 percent at 72 channels', all(abs(lead(n, 'ei', '72')) < 2 for n in FRAMES))
holds('4.4', 'designed, 18 channels: uniaxial ahead on frames 1 and 2 only', [lead(n, 'ei', '18') > 0 for n in FRAMES] == [False, True, True])

# 4.5 stress
for size, a in (('medium', [3, 13, 15]), ('large', [49, 33, 37])):
    v = [100 * one('h3_level_and_stress', 'stress_bad_share', structure=n, condition=size, fit='f1.5') for n in ALL]
    several('4.5', f'good level, stress over 3 dB, {size}', a, [v[0], min(v[1:]), max(v[1:])], 0)
v = [one('h3_level_and_stress', 'ei_minus_stress_layout_stress_db_p50', structure=n, condition='medium', fit='f1.5') for n in ALL]
several('4.5', 'stress-aware layout, change', [0.01, 0.14], [min(v), max(v)], 2)
v = [one('h3_level_and_stress', 'same_stress_db_p50_channels_under_fitted', structure=n, condition='medium', fit='f1.5') for n in ALL]
several('4.5', 'the same under the fitted modes', [0.5, 1.1], [min(v), max(v)], 1)
s = lambda n, p: one('error_by_count', 'stress_p50', structure=n, condition='large', layout='ei', fit='f1.5', places=p)
several('4.5', 'box, large error, stress at 6 and 30 points', [3.0, 3.0], [s('barc', '6'), s('barc', '30')], 1)
v = [s(n, '30') for n in FRAMES]
several('4.5', 'frames, large error, stress at 30 points', [2.2, 2.5], [min(v), max(v)], 1)

# 5.1, 5.2 before the flight
c = lambda who, cond, truth, k, column: 100 * one('count_rule', column, fit='f1.5', layouts='designed', structures=who, condition=cond, truth=truth, channels_over_fitted_at_least=k)
two = ('demonstration', 'frames')
FP, FF = 'false_pass_of_passes', 'false_fail_of_good'
several('5.1', 'rule, false passes', [3, 2], [c(w, 'medium', 'level', '1.5', FP) for w in two], 0)
several('5.1', 'rule, false fails', [16, 47], [c(w, 'medium', 'level', '1.5', FF) for w in two], 0)
several('5.1', 'rule in stress, large error', [48, 25], [c(w, 'large', 'stress', '1.5', FP) for w in two], 0)
v = [one('rates_by_structure', 'false_pass_percent', structure=n, check='only the smallest count at or over 1.5 times') for n in ALL]
several('5.1', 'at the smallest count: box, frames least and most', [17, 2, 15], [v[0], min(v[1:]), max(v[1:])], 0)
for col, a in (('false_pass_percent', [5.3, 0]), ('false_fail_percent', [13.9, 40.7])):
    several('5.1', f'separate simulation, {col}', a, [one('separate_simulation', col, structure=n, channels_over_fitted_at_least='1.5') for n in ('barc', 'frame1')], 1)
several('5.2', 'rehearsal, false passes', [3, 3], [c(w, 'medium', 'level', 'virtual flights', FP) for w in two], 0)
several('5.2', 'rehearsal, false fails', [9, 12], [c(w, 'medium', 'level', 'virtual flights', FF) for w in two], 0)
several('5.2', 'rehearsal, wrong size, level', [3, 4], [c(w, 'large', 'level', 'virtual flights', FP) for w in two], 0)
several('5.2', 'rehearsal, wrong size, stress', [48, 27], [c(w, 'large', 'stress', 'virtual flights', FP) for w in two], 0)
check('5.2', 'rehearsal, wrong size, frame 2', 7, one('rates_by_structure', 'false_pass_percent', structure='frame2', condition='large', truth='level', check='rehearsal'), 0)
k = lambda n, kind, col: one('other_error_kinds', col, structure=n, error_kind=kind)
L, S = 'rehearsal_level_false_pass_percent', 'rehearsal_stress_false_pass_percent'
v = [k(n, q, L) for n in FRAMES for q in ('mass', 'host', 'damping')]
several('5.2', 'other kinds, frames, level', [1, 5], [min(v), max(v)], 0)
several('5.2', 'other kinds, box, level', [5, 5, 5], [k('barc', q, L) for q in ('local soft', 'one part soft', 'damping')], 0)
check('5.2', 'other kinds, box, stress, most', 6, max(k('barc', q, S) for q in ('local soft', 'one part soft', 'damping')), 0)
several('5.2', 'joints, stress', [36, 36, 36], [k(n, 'joint', S) for n in FRAMES], 0)
several('5.2', 'joints, level', [4, 3, 33], [k(n, 'joint', L) for n in FRAMES], 0)
v = [k(n, 'joint', 'best_mac_p50') for n in FRAMES]
several('5.2', 'joints, median MAC', [0.53, 0.57], [min(v), max(v)], 2)

# 5.3 leaving gauges out
t = lambda ind, who, col, name='threshold_3db': one(name, col, fit='f1.5', truth='level', indicator=ind, set=who)
two = ('demonstration, other flights', 'frames')
several('5.3', 'every gauge, false fails', [94, 99], [100 * t('loo_line_worst', w, FF) for w in two], 0)
several('5.3', 'every gauge, false passes', [3, 12], [100 * t('loo_line_worst', w, FP) for w in two], 0)
several('5.3', 'its interval on the frames', [7, 17], [100 * t('loo_line_worst', 'frames', q) for q in ('false_pass_p5', 'false_pass_p95')], 0)
r = [table('rates_by_structure', structure=n, condition='medium', layouts='designed and random', check='leave-one-out, every gauge')[0] for n in FRAMES]
several('5.3', 'cases passed, false passes, those on frame 1', [130, 15, 13], [sum(int(x['passes']) for x in r), sum(int(x['false_passes']) for x in r), r[1]['false_passes']], 0)


def pooled(names, condition, layouts):
    """false fails of several structures together: rejected good cases over all good cases"""
    passed = good = 0
    for n in names:
        x = table('rates_by_structure', structure=n, condition=condition, layouts=layouts, check='leave-one-out, every gauge')[0]
        ok = int(x['passes']) - int(x['false_passes'])
        passed += ok
        good += round(ok / (1 - float(x['false_fail_percent']) / 100)) if ok else 0
    return 100 * (1 - passed / good)


several('5.3', 'exact model, false fails', [80, 75], [pooled(w, 'exact', 'designed and random') for w in (('barc',), FRAMES)], 0)
check('5.3', 'large designed layouts, false fails, box', 95, pooled(('barc',), 'medium', 'designed, 1.5 or more'), 0)
several('5.3', 'by rms, false fails', [26, 54], [100 * t('loo_level', w, FF) for w in two], 0)
check('5.3', 'by rms, false passes, box', 4.9, 100 * t('loo_level', two[0], FP), 1)
check('5.3', 'by rms, false passes, frames', 17, 100 * t('loo_level', 'frames', FP), 0)
several('5.3', 'its interval on the box', [4.1, 5.8], [100 * t('loo_level', two[0], q) for q in ('false_pass_p5', 'false_pass_p95')], 1)
check('5.3', 'limit set on the box', 3.3, t('loo_level', 'frames', 'threshold', 'threshold_set'), 1)
several('5.3', 'false passes at that limit', [6, 20], [100 * t('loo_level', w, FP, 'threshold_set') for w in two], 0)

# 5.4, 5.5
r = table('constructed_case')
several('5.4', 'constructed case: least and most dB', [69, 85], [min(float(x['error_db']) for x in r), max(float(x['error_db']) for x in r)], 0)
check('5.4', 'constructed case: worst gauge', 0.66, r[0]['worst_gauge_left_out_db'], 2)
v = [one('placement_checks', 'condition', structure=n, places_offered='article and host', triaxial_points='60') for n in FRAMES]
several('5.5', 'condition with host places, 60 points, least and most', [151, 408], [min(v), max(v)], 0)

# 6, 7
pr = lambda n, p: 100 * one('prior_check', 'share_level_3db', structure=n, places=p, prior='loads all over the article')
pk = lambda n, p: 100 * one('error_by_count', 'share_level_3db', structure=n, condition='medium', layout='ei', fit='f1.5', places=p)
several('6', 'frame 0, wrong loads and package, 6 and 12 points', [8, 28, 18, 38], [pr('frame0', '6'), pk('frame0', '6'), pr('frame0', '12'), pk('frame0', '12')], 0)
lab = lambda way, p, col: [one('laboratory_match', col, structure=n, layout='ei', inverse=way, points=p) for n in ALL]
for way, p, col, a in (('plain', '4', 'level_db_p50', [6.4, 12.1, 15.6]), ('plain', '4', 'stress_db_p50', [7.8, 12.8, 13.5]), ('tikhonov', '4', 'level_db_p50', [0.8, 3.9, 6.2]),
                       ('tikhonov', '4', 'stress_db_p50', [0.2, 3.1, 3.2]), ('tikhonov', '4', 'gauge_db_p50', [0.4, 2.0, 2.7]), ('plain', '3', 'level_db_p50', [2.0, 6.7, 8.0]), ('plain', '3', 'stress_db_p50', [0.6, 3.9, 4.5])):
    v = lab(way, p, col)
    several('7', f'{way}, {3 * int(p)} channels, {col}: box, frames least and most', a, [v[0], min(v[1:]), max(v[1:])], 1)

for key in SAID.keys() - used:
    report(*key, 'words given but no check made', '')
print(f'{n_checked} checks, ' + (f'{bad} wrong' if bad else 'all agree') + ('' if TEXT is not None else '; the article\'s text was not found, so only the tables were compared'))
sys.exit(bool(bad))
