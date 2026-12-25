"""Turns the two studies' saved results into the tables in ../data. Runs no model.

python make_tables.py FIRST_RESULTS SECOND_RESULTS

FIRST_RESULTS and SECOND_RESULTS are the `results` folders the scripts in first_study/ and
second_study/ write. The two tables typed from separate check calculations
(diagonal_loading.csv, equal_price_rebuild.csv) and separate_checks.csv are not made here.
"""
import csv
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
STRUCTURE = {'barc': 'box', 'frame6': 'frame, 6 controls', 'frame12': 'frame, 12 controls'}
SPREAD = {'base': 'base', 'half spread': 'half', 'inputs only': 'forces vary only',
          'structure only': 'structure varies only'}
SCALE = {'squared': 'coherence', 'magnitude': 'root of coherence',
         'atanh': 'inverse hyperbolic tangent of the root', 'logit': 'log-odds of coherence'}
BINS = ('0_to_0.1', '0.1_to_0.3', '0.3_to_0.5', '0.5_to_0.8', '0.8_to_1')


def write(name, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with open(DATA / name, 'w', newline='') as f:
        out = csv.DictWriter(f, fields, restval='', lineterminator='\n')
        out.writeheader()
        out.writerows({k: f'{v:.6g}' if isinstance(v, float) else v for k, v in row.items()} for row in rows)
    print(f'{name}: {len(rows)} rows')


def load(folder, name):
    return json.loads((folder / f'{name}.json').read_text())


def first_study(folder):
    scales, bins = [], []
    for case, got in load(folder, 'fleet_shape').items():
        structure, spread = case.split(', ')
        where = {'structure': STRUCTURE[structure], 'spread': SPREAD[spread]}
        for key, label in SCALE.items():
            held, ks = got['normal_interval_content'][key], got['ks_distance'][key]
            scales.append({**where, 'scale': label, 'flights': got['flights'], 'entries': got['cells'],
                           'mean_content': held['mean'], 'share_outside_88_to_92': held['share_outside_88_92'],
                           'share_outside_85_to_95': held['share_outside_85_95'], 'share_above': held['above'],
                           'share_below': held['below'], 'distance_from_normal_median': ks['median'],
                           'distance_from_normal_p90': ks['p90'], 'share_nearest_normal': ks['share_best']})
        for r in got['by_coherence']:
            q25, q50, q75 = r['phase_half_arc_90_deg']
            bins.append({**where, 'coherence_from': r['bin'][0], 'coherence_to': r['bin'][1], 'entries': r['cells'],
                         'phase_half_arc_q25_deg': q25, 'phase_half_arc_median_deg': q50,
                         'phase_half_arc_q75_deg': q75, 'share_half_arc_40_deg_or_less': r['share_arc_under_40'],
                         'share_half_arc_over_90_deg': r['share_arc_over_90'],
                         'coherence_width_90': r['coherence_width_90'],
                         'share_of_flights_over_0.1_from_median': r['outside_tenth'],
                         'averaged_matrix_minus_median': r['averaged_matrix_minus_median']})
    write('scale_for_coherence.csv', scales)
    write('spread_by_coherence.csv', bins)

    trials = []
    for name, structure, spread in (('barc', 'barc', 'base'), ('barc_second_seed', 'barc', 'base, second draw'),
                                    ('barc_half_spread', 'barc', 'half'), ('barc_double_spread', 'barc', 'double'),
                                    ('frame6', 'frame6', 'base'), ('frame12', 'frame12', 'base')):
        for r in load(folder, f'coverage_{name}')['rows']:
            if r['kind'] == 'prior':
                continue
            row = {'structure': STRUCTURE[structure], 'spread': spread, 'quantity': r['kind'], 'method': r['method'],
                   'flights': r['n'], 'averages': r['averages'], 'content': r['content'],
                   'content_p10': r['content_p10'], 'content_p90': r['content_p90'],
                   'share_of_entries_reaching_90': r['share_reaching_90'], 'interval_score': r['score'],
                   'interval_score_error': r['score_se'], 'width': r['width']}
            for key in ('content', 'score', 'width'):
                row |= {f'{key}_{b}': v for b, v in zip(BINS, r[f'{key}_by_bin'])}
            trials.append(row)
    write('interval_trials.csv', trials)

    direction = load(folder, 'direction')
    write('normal_theory_content.csv', [{'flights': int(n), 'mean_content': v[0], 'share_of_intervals_holding_90': v[1]}
                                        for n, v in direction.pop('normal_theory_mean_content').items()])
    write('coherence_direction.csv', [
        {'structure': STRUCTURE[k], 'gauges': r['gauges'], 'one_pair_share_rising': r['one_pair_share_rising'],
         'share_of_lines_and_pairs_going_both_ways': r['lines_and_pairs_with_gauges_both_ways'],
         **{f'all_halved_p{p}_db': v for p, v in zip((5, 50, 95), r['halved_db_quantiles_05_50_95'])},
         'all_halved_share_rising': r['halved_share_up'],
         **{f'condition_number_p{p}': v for p, v in zip((5, 50, 95), r['condition_quantiles_05_50_95'])}}
        for k, r in direction.items()])

    assembled, units = [], []
    for key, label in STRUCTURE.items():
        r = load(folder, f'meaning_{key}')
        a, w = r['assembled_not_a_matrix'], r['whole_flight']
        assembled.append({'structure': label, 'share_of_lines_invalid_all_upper': a['all pairs at the upper limit'],
                          'share_of_lines_invalid_all_lower': a['all pairs at the lower limit'],
                          'share_of_lines_invalid_all_median': a['all pairs at the median'],
                          'mean_content_of_one_interval': w['pointwise'],
                          'share_of_flights_inside_everywhere': w['inside_everywhere'],
                          'share_of_flights_inside_one_pair_all_lines': w['one_pair_all_lines']})
        for count, got in r['ten_flights_of_U_units'].items():
            units += [{'structure': label, 'units': int(count), 'flights': 10, 'averages': 75, 'quantity': quantity,
                       'content': v['content'], 'content_p10': v['p10'], 'content_p90': v['p90']}
                      for quantity, v in got.items()]
    write('assembled_intervals.csv', assembled)
    write('ten_flights_of_few_units.csv', units)
    write('estimation_error.csv', [{
        'coherence': r['coherence'], 'averages': int(r['averages']), 'variance_over_theory': r['var_z_over_theory'],
        'bias': r['bias_z'], 'bias_after_correction': r['bias_z_debiased'], 'phase_deviation_deg': r['phase_sd_deg'],
        'phase_deviation_theory_deg': '' if r['phase_sd_theory_deg'] is None else r['phase_sd_theory_deg']}
        for r in load(folder, 'noise')['rows']])


def second_study(folder):
    trials, known = [], []
    for name, structure, variation, seed in (
            ('box_1', 'box', 'base', 1), ('box_2', 'box', 'base', 2), ('frame_1', 'frame', 'base', 1),
            ('frame_2', 'frame', 'base', 2), ('box_pattern_1', 'box', 'no overall level', 1),
            ('frame_pattern_1', 'frame', 'no overall level', 1)):
        run = load(folder, f'run_{name}')
        where = {'structure': structure, 'fleet': seed, 'variation': variation}
        for r in run['rows']:
            row = {**where, 'controls': r['n'], 'records': r['N'], 'flights_per_unit': r['per_unit'],
                   'method': r['method'],
                   'trials': 100 if r['method'] == 'least_trace' else run['trials'],
                   'level_over_p95_db': r['trace_db'], 'largest_eigenvalue_db': r['largest_eigenvalue_db'],
                   'zeroed_share': r.get('zeroed_share', ''), 'repaired_share': r.get('repaired_share', ''),
                   'flights_dominated_mean': r['dominated']['content_mean'],
                   'dominated_claim_met': r['dominated']['confidence_95']}
            for family in ('controls', 'held_out', 'accelerations', 'stresses'):
                g = r['same_path'][family]
                row |= {f'{family}_confidence': g['confidence'], f'{family}_worst_response': g['worst_quantity'],
                        **{f'{family}_margin_p{p}_db': v for p, v in zip((5, 50, 95), g['margin_db'])},
                        f'{family}_band_confidence': '' if g['band_confidence'] is None else g['band_confidence']}
                if g['band_margin_db']:
                    row |= {f'{family}_band_margin_p{p}_db': v for p, v in zip((5, 50, 95), g['band_margin_db'])}
            if 'field' in r:
                g = r['field']['held_out']
                row |= {'field_confidence': g['confidence'], 'field_margin_p50_db': g['margin_db'][1]}
            trials.append(row)
        for r in run['population']:
            g = r['held_out']
            known.append({**where, 'controls': r['n'], 'method': r['method'], 'level_over_p95_db': r['trace_db'],
                          'largest_eigenvalue_db': r['largest_eigenvalue_db'],
                          **{f'held_out_content_p{p}': v for p, v in zip((5, 50, 95), g['content_p5_p50_p95'])},
                          **{f'held_out_margin_p{p}_db': v for p, v in zip((5, 50, 95), g['margin_db'])}})
    write('matrix_trials.csv', trials)
    write('matrix_known_fleet.csv', known)

    whole = []
    for key, r in load(folder, 'directions').items():
        if key.startswith('sweep'):
            continue
        name, rest = key.split(' n=')
        controls, _, seed = rest.partition(' seed ')
        whole.append({'structure': name.split('_')[0], 'fleet': int(seed or 1),
                      'variation': 'no overall level' if 'pattern' in name else 'base', 'controls': int(controls),
                      'one_held_out_response': r['held_out_each'], 'every_control_at_once': r['under_at_every_control'],
                      'all_held_out_responses_at_once': r['held_out_all_at_a_line'],
                      'every_linear_response_at_once': r['under_in_every_direction']})
    write('rebuild_whole_flights.csv', whole)


if __name__ == '__main__':
    first_study(Path(sys.argv[1]))
    second_study(Path(sys.argv[2]))
