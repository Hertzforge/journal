"""Checks the numbers of the article's text against the tables in ../data. SIMULATED results.

    python check_numbers.py [ARTICLE.md]

Each line gives the words of the article, the value from the tables and whether they agree at the
digits printed. With the article's text as an argument, it also checks that the words are in it.
Standard library only. Copyright 2026 Kevin Cross. MIT license."""
import csv
import json
import os
import re
import sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
MODELS = ('barc', 'barc_parts', 'barc_s1', 'barc_s4', 'frame', 'frame3')
LABS = ('table', 'shakers', 'matched')


def read(name):
    with open(os.path.join(DATA, name + '.csv'), newline='') as h:
        return list(csv.DictReader(h))


PAIRED, H4, OTHER = read('results/paired'), read('results/h4'), read('review_other_numbers')
PLACES, RULES = read('review_shaker_places'), read('review_phase_rules')


def pair(model, lab, methods, column='difference dB', share='all'):
    return next(float(r[column]) for r in PAIRED if (r['model'], r['lab'], r['methods'], r['pattern share']) == (model, lab, methods, share))


def three(model, lab):
    return [pair(model, lab, 'B less C', c) for c in ('difference dB', 'lo', 'hi')]


def over(model, method, lab='table'):
    return next(float(r['over-test at 90 pct covered dB']) for r in read('results/specs_' + model) if (r['lab'], r['flights'], r['method']) == (lab, '6', method))


def scatter(model, where, source='0'):
    return next(r for r in read('results/h1_' + model) if r['source scatter'] == source and r['distance, half-power bandwidths'] == where)


def factor(model, source='0'):
    return float(scatter(model, 'within 0.5', source)['dispersion median']) / float(scatter(model, 'beyond 2', source)['dispersion median'])


def dwell(model, lab):
    q = {r['run as']: float(r['q10 dB']) for r in read('results/sweep_' + model) if r['lab'] == lab}
    return q['sweep'] - q['dwell_mean']


def other(start, model):
    return next(float(r['value']) for r in OTHER if r['quantity'].startswith(start) and r['model'] == model)


def place(start, model, column='gain'):
    return next(float(r[column]) for r in PLACES if r['place'].startswith(start) and r['model'] == model)


TABLE = json.load(open(os.path.join(DATA, 'results', 'table_map.json')))
quiet = [r for r in H4 if r['tone over floor dB in 1 Hz'] == '5']
clear = [r for r in H4 if r['tone over floor dB in 1 Hz'] != '5']
wander = [r for r in H4 if r['wander sd'] == '0.005']
good = lambda rows: sum(r['followed within 0.5 dB and 5 deg'] == 'True' for r in rows)
tach = [float(r['tachometer phase error deg']) for r in quiet]
held = sum(pair(m, l, 'D less E3', share='share under 0.9') >= 1 and pair(m, l, 'D less E3', share='share 0.9 and over') < 0.5 for m in MODELS for l in LABS)
far = scatter('frame', 'beyond 2')
lines = sum(int(r['lines']) for r in read('results/h1_frame') if r['source scatter'] == '0' and r['distance, half-power bandwidths'] in ('within 0.5', '0.5 to 2', 'beyond 2'))

# (the article's words, the numbers in them that are results, the values from the tables)
CHECKS = [
    ('lowered over-test at equal coverage by 7.9 dB on the box model (6.9 to 8.9) and 3.9 dB on the frame (3.2 to 4.5)', '7.9 6.9 8.9 3.9 3.2 4.5', three('barc', 'matched') + three('frame', 'matched')),
    ('cost 7.1 and 3.7 dB against the measured ones', '7.1 3.7', [pair('barc', 'matched', 'F less C'), pair('frame', 'matched', 'F less C')]),
    ('the measured phases gained 0.1 and 0.3 dB on the box model', '0.1 0.3', [three('barc', 'table')[0], three('barc', 'shakers')[0]]),
    ('and 2.9 (2.5 to 3.3) and 0.9 dB (0.3 to 1.5) on the frame', '2.9 2.5 3.3 0.9 0.3 1.5', three('frame', 'table') + three('frame', 'shakers')),
    ('gained 3.8 (3.2 to 4.5) and 3.5 dB (2.6 to 4.4) in the same two laboratories, nearly the 4.0 dB', '3.8 3.2 4.5 3.5 2.6 4.4 4.0', three('frame3', 'table') + three('frame3', 'shakers') + three('frame3', 'matched')[:1]),
    ('The largest difference that way was 0.1 dB in 18', '0.1', [max(pair(m, l, 'C less D') for m in MODELS for l in LABS)]),
    ('channel limits over-tested 10.7 dB more', '10.7', [other('own levels with', 'box')]),
    ('It held in 1 of 18 pairs', '1', [held]),
    ('gave 13.4 dB on the box model and 6.8 dB on the frame', '13.4 6.8', [over('barc', 'G'), over('frame', 'G')]),
    ('own levels and measured phases on the frame (6.9 dB)', '6.9', [over('frame', 'C')]),
    ('the gain was 4.6 dB on the box model and 3.8 dB on the frame', '4.6 3.8', [other('gain of measured phases over in phase', m) for m in ('box', 'frame0')]),
    ('points gave 7.8 and 4.1 dB', '7.8 4.1', [place('two of', 'box'), place('two of', 'frame0')]),
    ('the gain was 2.4 dB on the box model and 4.8 dB on the frame', '2.4 4.8', [place('box or', 'box'), place('box or', 'frame0')]),
    ('it was 1.9 dB, and the test with measured phases then over-tested by 12 dB', '1.9 12', [place('the article', 'frame0'), place('the article', 'frame0', 'overtest')]),
    ('was worse than 90 percent of the patterns', '90', [100 - other('fixed sign', 'box')]),
    ('83 percent were worse on frame 0 and 57 percent on frame 3', '83 57', [other('fixed sign', 'frame0'), other('fixed sign', 'frame3')]),
    ('gained 4.9 dB on the box model and 2.9 dB on the frame', '4.9 2.9', [other('gain of measured phases over random', m) for m in ('box', 'frame0')]),
    ('came within 1.0 and 2.0 dB of the full phases', '1.0 2.0', [other('loss', 'box'), other('loss', 'frame0')]),
    ('and 1.1 and 1.2 dB on the frame', '1.1 1.2', [dwell('frame', 'table'), dwell('frame', 'shakers')]),
    ('it was under 0.1 dB and 1.7 dB', '1.7', [dwell('frame', 'matched')]),
    ('over-test was -0.47 on the frame and 0.02 on the box model', '-0.47 0.02', [TABLE['frame_rank_correlation_share_with_overtest'][0], TABLE['barc_rank_correlation_share_with_overtest'][0]]),
    ('The median rigid share was 61 percent on the box model over its three source cases and 75 percent', '61 75', [other('median share', 'box'), other('median share', 'frame0')]),
    ('its median was 9.0 percent within half a half-power bandwidth of a resonance and 0.6 percent beyond two bandwidths, a factor of 14', '9.0 0.6 14',
     [100 * float(scatter('barc', 'within 0.5')['dispersion median']), 100 * float(scatter('barc', 'beyond 2')['dispersion median']), factor('barc')]),
    ('the medians were 1.7 and 0.12 percent, though only 87 of 3,888 lines', '1.7 0.12 87 3888',
     [100 * float(scatter('frame', 'within 0.5')['dispersion median']), 100 * float(far['dispersion median']), int(far['lines']), lines]),
    ('24 and 6.3 on the box model', '24 6.3', [factor('barc_s1'), factor('barc_s4')]),
    ('and 5.1 (box model) and 2.4 (frame)', '5.1 2.4', [factor('barc', '0.15'), factor('frame', '0.15')]),
    ('in all 28 conditions', '28', [good(clear) if good(clear) == len(clear) else -1]),
    ('At 5 dB it did so in 2 of 12', '2 12', [good(quiet), len(quiet)]),
    ('in 6 of the 12 it read nothing', '6', [sum(r['records followed'] == '0' for r in quiet)]),
    ("own phase was then 6 to 15 degrees out", '6 15', [min(tach), max(tach)]),
    ('That held in 12 of the 16 conditions', '12 16', [sum(r['over twice'] == 'True' for r in wander), len(wander)]),
]


def agrees(shown, value):
    places = len(shown.split('.')[1]) if '.' in shown else 0
    return abs(float(shown) - value) <= 0.5 * 10 ** -places + 1e-9


if __name__ == '__main__':
    text = re.sub(r'\s+', ' ', open(sys.argv[1], encoding='utf-8').read()) if len(sys.argv) > 1 else None
    bad = 0
    for words, shown, values in CHECKS:
        shown = shown.split(); assert len(shown) == len(values), words
        ok = all(agrees(s, v) for s, v in zip(shown, values)) and (text is None or words in text); bad += not ok
        print('ok ' if ok else 'BAD', words, '| tables:', ', '.join(f'{v:.4g}' for v in values))
    small = [dwell('barc', l) for l in LABS]
    ok = max(map(abs, small)) < 0.1; bad += not ok
    print('ok ' if ok else 'BAD', 'dwell differences under 0.1 dB on the box model | tables:', ', '.join(f'{v:.3g}' for v in small))
    print(f'{len(CHECKS) + 1 - bad} of {len(CHECKS) + 1} agree'); sys.exit(bad > 0)
