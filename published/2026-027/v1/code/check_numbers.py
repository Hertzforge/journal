"""Recomputes numbers of the article from ../data and checks that the article states them.

python check_numbers.py [article.md]     (default ../article.md)

Each check pairs a passage of the article, with # where a number stands, with the values worked out
from the tables. It prints OK where the value rounds to the printed number, ROUNDING where it is within
one unit of the last printed digit but rounds to its neighbor, and DIFFERS otherwise. It exits with 1
if any differs.
"""
import csv
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
ARTICLE = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'article.md'
TEXT = ' '.join(ARTICLE.read_text().split())
FAILED, ROUNDED = [], []


def table(name, **where):
    with open(HERE / 'data' / f'{name}.csv', newline='') as f:
        return [r for r in csv.DictReader(f) if all(r[k] in ([str(x) for x in v] if isinstance(v, (list, tuple)) else [str(v)])
                                                    for k, v in where.items())]


def col(rows, key, scale=1.0):
    assert rows, 'no rows'
    return np.array([scale * float(r[key]) for r in rows])


def check(passage, *values):
    """The numbers in the article where passage has #, against values to the digits printed."""
    pattern = re.escape(' '.join(passage.split())).replace(r'\#', '#').replace('#', r'([+-]?\d[\d,]*(?:\.\d+)?)')
    found = re.search(pattern, TEXT)
    if not found:
        ok, printed = False, 'passage not found'
    else:
        printed = [g.replace(',', '') for g in found.groups()]
        off = [abs(float(p) - v) * 10.0 ** len(p.partition('.')[2]) for p, v in zip(printed, values)]
        ok = len(printed) == len(values) and max(off) <= 0.5 + 1e-4
        if not ok and len(printed) == len(values) and max(off) < 1:
            ROUNDED.append(passage)
    if not ok and passage not in ROUNDED:
        FAILED.append(passage)
    print('OK      ' if ok else 'ROUNDING' if passage in ROUNDED else 'DIFFERS ', passage, '|', printed, '|', [round(float(v), 4) for v in values])


def hold(what, true):
    """A statement without a number of its own."""
    if not true:
        FAILED.append(what)
    print('OK      ' if true else 'DIFFERS ', what)


def trials(method, **where):
    return table('matrix_trials', **{**dict(method=method, flights_per_unit=1, records=[3, 5, 10, 30]), **where})


def span(x):
    return min(x), max(x)


BASE = dict(variation='base')
MAIN = dict(controls=6, records=10)
FLEETS = [(s, f) for s in ('box', 'frame') for f in (1, 2)]

# ---- the first study
own = dict(structure='box', spread='base', quantity='coherence', averages=75)
check('on the box was #, #, #, #, # and # percent at 2, 3, 5, 10, 20 and 30 flights',
      *col(table('interval_trials', method='logit, as measured', **own), 'content', 100))
check('Normal theory gives #, #, #, #, # and #', *col(table('normal_theory_content'), 'mean_content', 100))
check('held # percent of later flights from two flights, # percent from ten and # percent from twenty on the box',
      *col(table('interval_trials', method='least and largest', flights=[2, 10, 20], **own), 'content', 100))
fixed = [col(table('interval_trials', structure=s, spread='base', quantity='coherence', averages=75, flights=10,
                   method='averaged matrix +/-0.1'), 'content', 100)[0] for s in ('box', 'frame, 6 controls', 'frame, 12 controls')]
check('held # percent of later flights on the box and # and # percent on the frames, from ten flights', *fixed)
missed = col(table('scale_for_coherence', scale='inverse hyperbolic tangent of the root', structure=['box', 'frame, 6 controls', 'frame, 12 controls'],
                   spread=['base', 'half', 'forces vary only', 'structure varies only']), 'share_outside_88_to_92', 100)
check('missing at # to # percent of entries in five of six cases', *span(missed[missed > 25]))
direction = table('coherence_direction')
check('raised the response in # percent of cases on the box and in # and # percent on the two frames', *col(direction, 'one_pair_share_rising', 100))
check('In #, # and # percent of line-and-pair cases some', *col(direction, 'share_of_lines_and_pairs_going_both_ways', 100))
check('by a median of # dB on the box and # and # dB on the frames', *col(direction, 'all_halved_p50_db'))
check('invalid at # percent of lines on the box and at # and # percent on the frames',
      *col(table('assembled_intervals'), 'share_of_lines_invalid_all_median', 100))

# ---- the second study: the limit rebuild
every = trials('rebuild', **BASE)
cells = [np.mean(col(trials('rebuild', structure=s, fleet=f, **BASE), 'held_out_confidence', 100)) for s, f in FLEETS]
check('it averaged # percent on both box fleets and # and # percent on the two frame fleets', np.mean(cells[:2]), *cells[2:])
check('Seven of the # combinations of fleet, controls and records', len(every))
if sum(col(every, 'held_out_confidence') < 0.45) != 7:
    FAILED.append('Seven below 45 percent')
check('worst single response was at # percent. H1', min(col(every, 'held_out_worst_response', 100)))
check('its confidence ran from # percent to # percent over every', *span(col(every, 'held_out_band_confidence', 100)))
check('stood # to # dB above the true 95th percentile in every one of the 96 combinations, against # to # dB line by line',
      *span(col(every, 'held_out_band_margin_p50_db')), *span(col(every, 'held_out_margin_p50_db')))
check('On the stresses alone the whole-band confidence was # to # percent, and # to # percent for the average plus 3 dB',
      *span(col(every, 'stresses_band_confidence', 100)), *span(col(trials('annex_3db', **BASE), 'stresses_band_confidence', 100)))
plus = trials('annex_3db', **BASE)
check('Its confidence was # to # percent line by line over all combinations, and below 50 percent over the whole band in every one, # to # percent',
      *span(col(plus, 'held_out_confidence', 100)), *span(col(plus, 'held_out_band_confidence', 100)))
low, high = span(-col(trials('average', **MAIN), 'held_out_margin_p50_db'))
check("the records' average sat # to # dB under", low, high)

# ---- the dominating matrix and the response set
both = ['scaled', 'scaled_loaded']
check('was met in # to # percent of cases at six controls and ten records', *span(col(trials(both, **MAIN, **BASE), 'dominated_claim_met', 100)))
check('the range was # to # percent. It passes', *span(col(trials(both, **BASE), 'dominated_claim_met', 100)))
check('a typical response stood # to # dB above its true', *span(col(trials(both, **MAIN, **BASE), 'held_out_margin_p50_db')))
check('At six controls and ten records it stood # to # dB high', *span(col(trials(both, **MAIN, **BASE), 'held_out_margin_p50_db')))
check('worst single response over all combinations was at # percent', min(col(trials(both, **BASE), 'held_out_worst_response', 100)))
check('than the rebuild, # to # percent against', *span(col(trials('response_set', **MAIN, **BASE), 'held_out_confidence', 100)))
check('and cost # to # dB at a typical response. H4', *span(col(trials('response_set', **MAIN, **BASE), 'held_out_margin_p50_db')))
twelve = dict(controls=12, **BASE)
check('at twelve controls the price was # to # dB, and from three records # to # dB',
      *span(col(trials('scaled', records=10, **twelve), 'held_out_margin_p50_db')), *span(col(trials('scaled', records=3, **twelve), 'held_out_margin_p50_db')))
check('cut the ten-record figure to # to # dB', *span(col(trials('scaled_loaded', records=10, **twelve), 'held_out_margin_p50_db')))
known = lambda n: span(col(table('matrix_known_fleet', method='scaled', controls=n, **BASE), 'held_out_margin_p50_db'))
check('a typical response # to # dB over its 95th percentile at two controls and # to # dB at twelve', *known(2), *known(12))
check('it dominated # to # percent of later flights at a line',
      *span(col(trials('least_trace', records=30, **twelve), 'flights_dominated_mean', 100)))

# ---- whole flights, and Table 4
whole = lambda n: span(col(table('rebuild_whole_flights', controls=n, **BASE), 'every_linear_response_at_once', 100))
check('it covers # to # percent of flights at six controls and # to # percent at twelve', *whole(6), *whole(12))
check('it covers # to # percent, at six or twelve controls',
      *span(col(table('rebuild_whole_flights', controls=[6, 12], **BASE), 'all_held_out_responses_at_once', 100)))
for share, label in (('0.0', 'None'), ('0.01', '1 % (20 dB down)'), ('0.1', '10 %')):
    cells = [v for s in ('box', 'frame') for n in (6, 12)
             for v in col(table('diagonal_loading', structure=s, controls=n, added_share_of_level=share, **BASE), 'every_linear_response_at_once', 100)]
    check(f'| {label} | #, # | #, # | #, # | #, # |', *cells)

# ---- counts and scopes
price = table('equal_price_rebuild')
cells = {tuple(r[k] for k in ('structure', 'fleet', 'variation', 'controls', 'records')) for r in price}
check('The rebuild raised to the same price did better in all # comparisons', len(cells))
check('it did better in all # combinations tried', len(cells))
hold('the raised rebuild is ahead in every combination',
     all(float(r['raised_rebuild_confidence']) > float(r['response_set_confidence']) for r in price))
draws = [r for r in table('separate_checks', section='4.4') if r['quantity'].startswith('largest change')]
key = lambda r: tuple(r[k] for k in ('structure', 'fleet', 'variation', 'controls', 'records', 'flights_per_unit'))
right = {key(r): float(r['held_out_confidence']) for r in table('matrix_trials', method='response_set')}
moved = {key(r): 100 * abs(float(r['held_out_confidence']) - right[key(r)]) for r in table('matrix_trials', method='response_set_wrong_model')}
check('moved its confidence by # points or less over five draws of the error; over all # settings, with one draw, the largest change was # points',
      max(col(draws, 'value')), len(moved), max(moved.values()))
low = [r for r in trials(both, **BASE) if float(r['dominated_claim_met']) < 0.5]
check('it was below 50 in # of # combinations, all with # records',
      len({key(r) for r in low}), len({key(r) for r in trials(both, **BASE)}), int(low[0]['records']))   # either form of the matrix
hold('every one of those has 30 records', all(r['records'] == '30' for r in low))
arc = col(table('one_pair_of_channels'), 'phase_half_arc_90_deg')
hold(f'half arc below 10 degrees at 32 of 181 lines, about one in six; above 40 at {sum(arc > 40)}, more than half',
     sum(arc < 10) == 32 and arc.size == 181 and sum(arc > 40) > arc.size / 2
     and 'above 40 degrees over more than half of the lines and below 10 at about one line in six' in TEXT)
lower = -col([r for r in table('spread_by_coherence', spread=['base', 'base, second draw', 'half']) if float(r['coherence_from']) >= 0.1],
             'averaged_matrix_minus_median')
check('The difference was # to # at the base and half spreads', *span(lower))

print(f'\n{len(FAILED)} differ, {len(ROUNDED)} are at the edge of rounding')
sys.exit(bool(FAILED))
