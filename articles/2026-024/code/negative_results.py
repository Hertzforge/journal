"""Every number of the MIMO TWR Negative Result article, read from the deposited records, a published
article and ../data/facts.csv.

    python negative_results.py SCREEN DIAGNOSIS FITTED_TEST1 FITTED_TESTS_2_TO_5 SINE_ARTICLE

SCREEN is the pre-build screen's folder of tables (its verdicts, outcomes, runs, ends by cell, scoring of
its expectations and unreachable references; file names in SCREEN_FILES). DIAGNOSIS is the folder of the
diagnosis outputs of least_effort and of the band transition (DIAGNOSIS_FILES). FITTED_TEST1 is the
fitted step's folder holding its reading of test 1, and FITTED_TESTS_2_TO_5 the folder of its rerun of
tests 2 to 5 (FITTED_FILES). SINE_ARTICLE is the folder of the published MIMO Sine Negative
Result (2026-018) in the journal's repository. ../data/facts.csv holds the readings that exist only as
text (the record of tuning runs, the derivations, the screen's batch, the fitted step's plan and run
time, the diagnosis's scoring of its expectations and the screen's independent review), each with a
plain label. ../code/README.md says which deposit each folder comes from.

It runs nothing and generates nothing. It writes the figure data in ../data and ../data/numbers.csv,
which holds every number the article states, with a plain label of its source.
NumPy only. Copyright 2026 Kevin Cross. MIT license.
"""
import argparse
import csv
import json
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
NUMBERS = []
FACTS = {}
# The arms this article reports, in order, and matrix, the arm each is compared with.
ARMS = ['least_effort', 'band_transition', 'gradient', 'paired', 'published']
TIERS = ['linear', 'realistic', 'strong']

# The files read in each deposited folder, by the names the deposit gives them.
SCREEN_FILES = dict(verdicts='verdict.json', outcomes='outcomes.csv', runs='screen_runs.csv',
                    ends='ends_by_cell.csv', scores='screen_scores.csv',
                    unreachable='references_unreachable.csv')
DIAGNOSIS_FILES = dict(le_runs='least_effort_runs.json', le_fixed='least_effort_fixed_point.json',
                       le_terms='least_effort_each_term_alone.json',
                       bt_runs='band_transition_runs.json', bt_closed='band_transition_offline.json')
FITTED_FILES = dict(test1='test1.json', tests_2_to_5='t45.json')

# The plain label of each source, as numbers.csv gives it.
SCORES = "the screen's scoring of its expectations"
LE_RUNS = "the diagnosis: least_effort's run files"
LE_FIXED = "the diagnosis: least_effort's fixed point"
LE_TERMS = "the diagnosis: least_effort's terms alone"
BT_RUNS = "the diagnosis: the band transition's run files"
BT_CLOSED = "the diagnosis: the band transition's closed form"

# A key is a plain name: it must not start with a short code of letters and digits (such as x12_).
CODED_KEY = re.compile(r'(?<![A-Za-z0-9])(?:[bcdepr]\d+[a-z]?|e\d+e\d+)_')


def put(key, value, text, source):
    """Record one number the article states: its key, value, text as printed and source."""
    if CODED_KEY.search(key):
        raise SystemExit(f'not a plain key: {key!r}')
    NUMBERS.append(dict(key=key, value=value, text=text, source=source))


def read_facts():
    """../data/facts.csv: key, value and plain label of each reading that exists only as text."""
    with open(os.path.join(DATA, 'facts.csv'), newline='') as fh:
        for r in csv.DictReader(fh):
            FACTS[r['key']] = r


# How a fact is printed when it is not printed as its value.
SIGNED = {'review_least_effort_t1_dom', 'review_least_effort_drive_dom', 'review_least_effort_err_dom',
          'review_least_effort_t2_dom'}
WORDS = {'review_reruns': 'three'}


def put_facts(keys):
    """Record facts as numbers: the text is the value, with thousands written with a comma."""
    for k in keys:
        v = FACTS[k]['value']
        if k in SIGNED:
            t = f(float(v), 2, True)
        elif k in WORDS:
            t = WORDS[k]
        elif k == 'le_closed_form_check_diff':
            t = f'{float(v):.1e}'
        elif re.fullmatch(r'\d{1,3}( \d{3})+', v) or (v.isdigit() and int(v) >= 1000):
            t = comma(int(v.replace(' ', '')))
        else:
            t = v
        put(k, v, t, FACTS[k]['label'])


def fact_span(first, last):
    """The keys of facts.csv from first to last, in its order."""
    keys = list(FACTS)
    return keys[keys.index(first):keys.index(last) + 1]


def f(x, places=2, sign=False):
    s = f'{x:+.{places}f}' if sign else f'{x:.{places}f}'
    return s


def comma(n):
    return f'{int(n):,}'


def grab(text, pattern, where):
    """The groups of a pattern that must be in a text; stops if the text has changed."""
    m = re.search(pattern, re.sub(r'\s+', ' ', text), re.S)
    if not m:
        raise SystemExit(f'not found in {where}: {pattern}')
    return m.groups()


def rows(path):
    with open(path, newline='') as fh:
        return list(csv.DictReader(fh))


def write(name, header, data):
    with open(os.path.join(DATA, name), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=header, extrasaction='ignore')
        w.writeheader()
        for r in data:
            w.writerow(r)
    print('wrote data/' + name)


def screen(S):
    """The screen's tables: its verdicts, outcomes, runs, ends by cell, scoring and unreachable parts."""
    v = json.load(open(os.path.join(S, SCREEN_FILES['verdicts'])))
    src = "the screen's verdicts,"
    for a in ARMS:
        t = v[a]
        put(f'{a}_t1_db', t['t1']['median_db'], f(t['t1']['median_db'], 2, True), f'{src} {a}.t1.median_db')
        put(f'{a}_t2_db', t['t2']['median_db'], f(t['t2']['median_db'], 2, True), f'{src} {a}.t2.median_db')
        put(f'{a}_t3_med', t['t3']['median_candidate'], f"{t['t3']['median_candidate']:.0f}",
            f'{src} {a}.t3.median_candidate')
        put(f'{a}_t3_played', t['proposed_t3']['median_candidate'],
            f"{t['proposed_t3']['median_candidate']:.0f}", f'{src} {a}.proposed_t3.median_candidate')
        put(f'{a}_overall', t['overall'], t['overall'], f'{src} {a}.overall')
        for c in t['t4']['cells']:
            put(f"{a}_t4_{c['cell']}_ends", c['ends_candidate'], str(c['ends_candidate']),
                f'{src} {a}.t4.cells')
    put('matrix_t3_played', v['least_effort']['proposed_t3']['median_matrix'],
        f"{v['least_effort']['proposed_t3']['median_matrix']:.0f}", f'{src} proposed_t3.median_matrix')
    t5 = v['least_effort']['t5']
    put('le_t5_drive_db', t5['median_drive_db'], f(t5['median_drive_db'], 2, True), f'{src} least_effort.t5')
    put('le_t5_err_db', t5['median_err_db'], f(t5['median_err_db'], 2, True), f'{src} least_effort.t5')
    put('le_t5_n', t5['n'], str(t5['n']), f'{src} least_effort.t5.n')
    put('le_t5_drive_cut_db', -t5['median_drive_db'], f(-t5['median_drive_db'], 2),
        f'{src} least_effort.t5 (drive under matrix, as a cut)')
    for a in ['gradient', 'paired', 'published', 'band_transition']:
        t = v[a]['t5']
        put(f'{a}_t5_drive_db', t['median_drive_db'], f(t['median_drive_db'], 2, True),
            f'{src} {a}.t5 (not judged)')
        put(f'{a}_t5_err_db', t['median_err_db'], f(t['median_err_db'], 2, True), f'{src} {a}.t5 (not judged)')
    vrows = []
    for a in ARMS:
        t = v[a]
        vrows.append(dict(arm=a, test1_db=f(t['t1']['median_db'], 2, True),
                          test2_db=f(t['t2']['median_db'], 2, True), test3=t['t3']['result'],
                          test4=t['t4']['result'], test5=t['t5']['result'] if a == 'least_effort' else '',
                          worse_in=';'.join(t['t4']['worse_in']), judged_by=';'.join(t['judged_by']),
                          overall=t['overall']))
    write('verdicts.csv', list(vrows[0]), vrows)

    # How the runs ended (main set), per arm and tier, and the two smaller sets.
    out = rows(os.path.join(S, SCREEN_FILES['outcomes']))
    keep = []
    for r in out:
        if r['set'] == 'main' and r['arm'] in ARMS + ['matrix']:
            keep.append(r)
            for k in ('ends_in_tolerance', 'diverged', 'rung_not_passed'):
                put(f"{r['arm']}_{r['tier']}_{k}", int(r[k]), r[k], "the screen's outcomes")
        if r['set'] != 'main':
            for k in ('runs', 'ends_in_tolerance', 'diverged', 'envelope_abort'):
                put(f"{r['set']}_{r['arm']}_{r['tier']}_{k}", int(r[k]), r[k], "the screen's outcomes")
    write('outcomes.csv', list(out[0]), keep)
    main = [r for r in out if r['set'] == 'main']
    for k in ('ends_in_tolerance', 'rung_not_passed', 'diverged'):
        n = sum(int(r[k]) for r in main)
        put(f'main_{k}', n, str(n), "the screen's outcomes")
    for a in ARMS:
        n = sum(int(r['diverged']) for r in main if r['arm'] == a)
        put(f'{a}_diverged_total', n, str(n), "the screen's outcomes")
        n = sum(int(r['rung_not_passed']) for r in main if r['arm'] == a)
        put(f'{a}_rnp_total', n, str(n), "the screen's outcomes")

    # Run counts, from the runs table.
    sr = rows(os.path.join(S, SCREEN_FILES['runs']))
    put('rows_total', len(sr), comma(len(sr)), "the screen's runs")
    for s in ('main', 'ident_ss', 'product_guards'):
        n = sum(1 for r in sr if r['set'] == s)
        put(f'runs_{s}', n, comma(n), "the screen's runs")
    arms = sorted({r['arm'] for r in sr if r['set'] == 'main'})
    put('arms_main', len(arms), str(len(arms)), "the screen's runs")
    per = sum(1 for r in sr if r['set'] == 'main' and r['arm'] == 'least_effort')
    put('runs_per_arm', per, str(per), "the screen's runs")
    structs = sorted({r['structure'] for r in sr if r['set'] == 'main'})
    put('structures', len(structs), str(len(structs)), "the screen's runs")
    commits = sorted({r['commit'] for r in sr})
    put('commit', commits[0], commits[0], "the screen's runs") if len(commits) == 1 else None

    # Test 1's pairs on the linear tier, for Figure 2.
    by = {}
    for r in sr:
        if r['set'] == 'main' and r['tier'] == 'linear':
            by[(r['arm'], r['structure'], r['kind'], r['ref_kind'])] = r
    pairs = []
    for (a, s, k, ref), r in sorted(by.items()):
        if a not in ARMS:
            continue
        m = by[(('matrix'), s, k, ref)]
        db = 20 * np.log10(float(r['e']) / float(m['e']))
        pairs.append(dict(arm=a, structure=s, frame=r['frame'], kind=k, ref_kind=ref, e=r['e'],
                          e_matrix=m['e'], db=f'{db:.4f}', end=r['end'], end_matrix=m['end']))
    write('test1_pairs.csv', list(pairs[0]), pairs)
    for a in ARMS:
        d = np.array([float(p['db']) for p in pairs if p['arm'] == a])
        assert len(d) == 36
        put(f'{a}_t1_over_line', int((d > 0.5).sum()), str(int((d > 0.5).sum())), 'data/test1_pairs.csv')
    mx = np.array([float(by[k]['e']) for k in by if k[0] == 'matrix'])
    put('matrix_linear_e_median', float(np.median(mx)), f(float(np.median(mx)), 1), "the screen's runs")

    # Ends by cell for the realistic Own cells (test 4).
    ec = {r['cell']: r for r in rows(os.path.join(S, SCREEN_FILES['ends']))}
    for cell in ('realistic/level/own', 'realistic/stationary/own', 'realistic/transient/own'):
        put(f'matrix_{cell}_ends', int(ec[cell]['matrix']), ec[cell]['matrix'], "the screen's ends by cell")
    nl = [c for c in ec if not c.startswith('linear')]
    n = sum(int(ec[c]['matrix']) for c in nl)
    put('matrix_nonlinear_ends', n, str(n), "the screen's ends by cell")
    put('nonlinear_runs', 6 * len(nl), str(6 * len(nl)), "the screen's ends by cell")

    # The expectations written before the runs, scored.
    sc = rows(os.path.join(S, SCREEN_FILES['scores']))
    met = sum(1 for r in sc if r['result'] == 'met')
    put('screen_expect_clauses', len(sc), str(len(sc)), SCORES)
    put('screen_expect_met', met, str(met), SCORES)
    put('screen_expect_missed', len(sc) - met, str(len(sc) - met), SCORES)
    scd = {r['n']: r for r in sc}
    a, = grab(scd['10b']['value'], r'(\d+) of 54', 'the scoring, clause 10b')
    put('screen_expect_band_transition_tall_worse', int(a), a, SCORES)
    a, = grab(scd['10a']['value'], r'(\d+) of 54', 'the scoring, clause 10a')
    put('screen_expect_band_transition_square_same', int(a), a, SCORES)
    a, b = grab(scd['4b']['value'], r'paired (\d+), matrix (\d+) of 54', 'the scoring, clause 4b')
    put('matrix_square_ends', int(b), b, SCORES)
    a, = grab(scd['2b']['value'], r'difference ([+-][\d.]+) dB', 'the scoring, clause 2b')
    put('published_exposure_db', float(a), a, SCORES)
    a, b = grab(scd['11c']['value'], r'paired (\d+), published (\d+)', 'the scoring, clause 11c')
    put('div_paired', int(a), a, SCORES)
    put('div_published', int(b), b, SCORES)
    put('screen_expect_gradient', scd['3a']['result'], scd['3a']['result'], SCORES)
    a, = grab(scd['2a']['value'], r'(\d+) of 36', 'the scoring, clause 2a')
    put('published_strong_div', int(a), a, SCORES)

    # The Field references' unreachable part (6 x 12 frame), rms over the controls.
    ur = rows(os.path.join(S, SCREEN_FILES['unreachable']))
    fld = [float(r['unreachable_pct_rms']) for r in ur if r['frame'] == 'frame-12x6' and r['ref_kind'] == 'field']
    put('tall_field_unreach_lo', min(fld), f(min(fld), 1), "the screen's unreachable references")
    put('tall_field_unreach_hi', max(fld), f(max(fld), 1), "the screen's unreachable references")
    sq = [float(r['unreachable_pct_rms']) for r in ur if r['frame'] == 'frame-6x6' and r['ref_kind'] == 'field']
    put('square_field_unreach_hi', max(sq), f(max(sq), 1), "the screen's unreachable references")
    return v


def fitted(F):
    """The fitted step's reading of test 1."""
    d = json.load(open(os.path.join(F, FITTED_FILES['test1'])))
    for a in ARMS:
        put(f'{a}_fitted_t1', d[a]['new']['median_db'], f(d[a]['new']['median_db'], 3, True),
            f"the fitted step's test 1, {a}.new.median_db")
        put(f'{a}_fitted_verdict', d[a]['new']['result'], d[a]['new']['result'], "the fitted step's test 1")


def diagnosis(X):
    """The diagnosis outputs of least_effort and of the band transition."""
    put_facts(['le_closed_form_check_diff'])
    # least_effort's plays in the screen.
    le_run = json.load(open(os.path.join(X, DIAGNOSIS_FILES['le_runs'])))
    for tier in TIERS:
        r = le_run[tier]
        put(f'le_first_min_{tier}', r['first_play_le_min'], f(r['first_play_le_min'], 1), LE_RUNS)
        put(f'le_first_med_{tier}', r['first_play_le_median'], f(r['first_play_le_median'], 1), LE_RUNS)
        put(f'mx_first_med_{tier}', r['first_play_mx_median'], f(r['first_play_mx_median'], 1), LE_RUNS)
        put(f'le_falling_{tier}', r['still_falling_at_last_play'], str(r['still_falling_at_last_play']), LE_RUNS)
        put(f'le_last3_{tier}', r['last3_ratio_median'], f(r['last3_ratio_median'], 3), LE_RUNS)
        put(f'le_first_above_mx_{tier}', r['first_play_le_above_mx'], str(r['first_play_le_above_mx']), LE_RUNS)
    lin = le_run['linear']
    put('le_plateau_exits', lin['plateau_exits'], str(lin['plateau_exits']), LE_RUNS)
    put('le_plateau_then_lower', lin['plateau_exits_then_lower'], str(lin['plateau_exits_then_lower']), LE_RUNS)
    put('le_fall_pairs', lin['fall_pairs'], str(lin['fall_pairs']), LE_RUNS)
    put('le_total_pairs', lin['total_pairs'], str(lin['total_pairs']), LE_RUNS)
    put('le_drive_up', lin['drive_up_pairs'], str(lin['drive_up_pairs']), LE_RUNS)
    put('le_plays_played_lin', lin['plays_played_le_median'], f(lin['plays_played_le_median'], 1), LE_RUNS)
    put('mx_plays_played_lin', lin['plays_played_mx_median'], f(lin['plays_played_mx_median'], 1), LE_RUNS)
    reach = [r for r in le_run['tuning_all_pass_widened'] if '__reachable__' in r['run']]
    dbs = np.array([r['db'] for r in reach])
    pos = dbs[dbs > 0]
    put('le_tuning_runs', len(reach), str(len(reach)), LE_RUNS)
    put('le_tuning_higher', len(pos), str(len(pos)), LE_RUNS)
    put('le_tuning_lo', pos.min(), f(pos.min(), 2, True), LE_RUNS)
    put('le_tuning_hi', pos.max(), f(pos.max(), 2, True), LE_RUNS)
    put('le_tuning_neg', dbs[dbs <= 0][0], f(dbs[dbs <= 0][0], 2), LE_RUNS)

    # The closed form on the six linear structures.
    le_fp = json.load(open(os.path.join(X, DIAGNOSIS_FILES['le_fixed'])))
    cases = [k for k in le_fp if '|' in k]
    pmr, smf, r0, m1, fp, ptw, off = [], [], [], [], [], [], []
    for k in cases:
        e = le_fp[k]
        fp.append(e['fixed_point_worst_pct'])
        ptw.append(e['plays_to_within_1db_of_fixed'])
        for r in e['runs']:
            pmr.append(r['pred_minus_rec_db'])
            smf.append(r['screen_minus_fixed_db'])
            r0.append(r['rho0_minus_screen_db'])
            m1.append(r['mu1_minus_screen_db'])
        s, ref = k.split('|')
        for p, val in e['screen_pred_worst_at_plays'].items():
            off.append(dict(structure=s, ref_kind=ref, setting='screen (rho 0.01, mu 3.0)', plays=p,
                            worst_pct=f'{val:.4f}'))
        for p, val in e['mu1_pred_worst_at_plays'].items():
            off.append(dict(structure=s, ref_kind=ref, setting='mu 1.0', plays=p, worst_pct=f'{val:.4f}'))
        off.append(dict(structure=s, ref_kind=ref, setting='fixed point', plays='inf',
                        worst_pct=f"{e['fixed_point_worst_pct']:.4f}"))
        for r in e['runs']:
            off.append(dict(structure=s, ref_kind=ref, setting=f"recorded {r['kind']}", plays=r['plays'],
                            worst_pct=f"{r['e_recorded']:.4f}"))
    write('least_effort_offline.csv', list(off[0]), off)
    put('le_fixed_point_cases', len(cases), str(len(cases)), LE_FIXED)
    put('le_fixed_point_runs', len(pmr), str(len(pmr)), LE_FIXED)
    put('le_fixed_point_pmr_lo', min(pmr), f(min(pmr), 1, True), LE_FIXED)
    put('le_fixed_point_pmr_hi', max(pmr), f(max(pmr), 1, True), LE_FIXED)
    put('le_fixed_point_pmr_abs', max(abs(x) for x in pmr), f(max(abs(x) for x in pmr), 1), LE_FIXED)
    put('le_fixed_point_smf_lo', min(smf), f(min(smf), 1), LE_FIXED)
    put('le_fixed_point_smf_hi', max(smf), f(max(smf), 1), LE_FIXED)
    put('le_fixed_point_rho0_lo', min(r0), f(min(r0), 2, True), LE_FIXED)
    put('le_fixed_point_rho0_hi', max(r0), f(max(r0), 2, True), LE_FIXED)
    put('le_fixed_point_mu1_lo', max(m1), f(max(m1), 1, True), LE_FIXED)
    put('le_fixed_point_mu1_hi', min(m1), f(min(m1), 1, True), LE_FIXED)
    put('le_fixed_point_fp_lo', min(fp), f(min(fp), 1), LE_FIXED)
    put('le_fixed_point_fp_hi', max(fp), f(max(fp), 1), LE_FIXED)
    known = [p for p in ptw if p is not None]
    put('le_fixed_point_ptw_lo', min(known), str(min(known)), LE_FIXED)
    put('le_fixed_point_ptw_hi', max(known), str(max(known)), LE_FIXED)
    put('le_fixed_point_ptw_never', len(ptw) - len(known), str(len(ptw) - len(known)),
        LE_FIXED)

    # Each term alone.
    terms = json.load(open(os.path.join(X, DIAGNOSIS_FILES['le_terms'])))['summary']
    t1 = terms['test1_statistic_median_db']
    settings = [('drive penalty 0.001, converged', 'fixed_rho0.001'),
                ('drive penalty 0.003, converged', 'fixed_rho0.003'),
                ('drive penalty 0.01, converged', 'fixed_rho0.01'),
                ('no drive penalty, step 3.0, at the recorded plays', 'rho0_mu3_at_plays'),
                ('screen settings, at the recorded plays (closed form)', 'screen_at_plays')]
    write('least_effort_test1_by_setting.csv', ['setting', 'key', 'test1_median_db'],
          [dict(setting=s, key=k, test1_median_db=f'{t1[k]:.4f}') for s, k in settings])
    for _, k in settings:
        put('le_terms_' + k, t1[k], f(t1[k], 2, True), LE_TERMS)
    rng = terms['first_play_under_matrix_range']['rho0_mu1']
    put('le_terms_mu1_lo', rng[0], str(rng[0]), LE_TERMS)
    put('le_terms_mu1_hi', rng[1], str(rng[1]), LE_TERMS)
    put('le_terms_mu1_count', terms['runs'] - rng[2], str(terms['runs'] - rng[2]), LE_TERMS)
    put('le_terms_mu3_under40', terms['under_matrix_within_40_plays']['rho0_mu3'],
        str(terms['under_matrix_within_40_plays']['rho0_mu3']), LE_TERMS)
    # The closed form ran le_terms_horizon plays (200, a fact); count the runs that came under matrix in them.
    full = json.load(open(os.path.join(X, DIAGNOSIS_FILES['le_terms'])))
    runs = [r for k, c in full.items() if k != 'summary' for r in c['runs']]
    mu3 = sum(r['rho0_mu3_first_play_under_matrix'] is not None for r in runs)
    mu1 = sum(r['rho0_mu1_first_play_under_matrix'] is not None for r in runs)
    if mu1 != terms['runs'] - rng[2]:
        raise SystemExit('the counts of the terms alone disagree')
    put('le_terms_mu3_under200', mu3, str(mu3), LE_TERMS)
    put_facts(['le_terms_horizon'])

    # The band transition's per-control readings on the 6 x 12 frame.
    bt_run = json.load(open(os.path.join(X, DIAGNOSIS_FILES['bt_runs'])))
    s = bt_run['summary']
    put('bt_runs_runs', s['runs'], str(s['runs']), BT_RUNS)
    put('bt_runs_worst_outside', s['B1_worst_control_outside_subset'], str(s['B1_worst_control_outside_subset']), BT_RUNS)
    put('bt_runs_sub_db', s['B2_median_db_subset_controls'], f(s['B2_median_db_subset_controls'], 2, True), BT_RUNS)
    put('bt_runs_non_db', s['B2_median_db_nonsubset_controls'], f(s['B2_median_db_nonsubset_controls'], 2, True), BT_RUNS)
    put('bt_runs_first_worse', s['B4_first_play_worse_by_more_than_1db'], str(s['B4_first_play_worse_by_more_than_1db']), BT_RUNS)
    put('bt_runs_first_db', s['first_play_db_median'], f(s['first_play_db_median'], 2, True), BT_RUNS)
    for ref in ('own', 'field'):
        put(f'bt_runs_db_{ref}', s['e_db_median_by_ref'][ref], f(s['e_db_median_by_ref'][ref], 2, True), BT_RUNS)
        put(f'bt_runs_over1_{ref}', s['over1_by_ref'][ref], str(s['over1_by_ref'][ref]), BT_RUNS)
    nref = {ref: sum(1 for r in bt_run['runs'] if r['ref'] == ref) for ref in ('own', 'field')}
    put('bt_runs_n_ref', nref['own'], str(nref['own']), BT_RUNS) if nref['own'] == nref['field'] else None
    subsets = {}
    for st, ss in s['B3_subsets_by_structure'].items():
        seed = st.split('_s')[1]
        assert len(ss) == 1
        subsets.setdefault(seed, set()).add(tuple(ss[0]))
    for seed, ss in sorted(subsets.items()):
        assert len(ss) == 1
        put(f'bt_runs_subset_s{seed}', list(ss)[0], ', '.join(str(c) for c in list(ss)[0]), BT_RUNS)
    bt = []
    for r in bt_run['runs']:
        bt.append(dict(structure=r['structure'], tier=r['tier'], kind=r['kind'], ref_kind=r['ref'],
                       e_band_transition=f"{r['e_bt']:.4f}", e_matrix=f"{r['e_mx']:.4f}", e_db=f"{r['e_db']:.4f}",
                       first_play_db=f"{r['first_play_db']:.4f}",
                       median_db_subset=f"{r['median_db_subset']:.4f}",
                       median_db_outside=f"{r['median_db_nonsubset']:.4f}",
                       worst_in_subset=r['worst_in_subset'], end=r['end_bt'], end_matrix=r['end_mx']))
    write('band_transition_runs.csv', list(bt[0]), bt)
    div = s['B5_linear_diverged']
    put('bt_runs_lin_div', len(div), str(len(div)), BT_RUNS)
    trace = []
    for r in div:
        trace.append(r)
    lv = {r['structure']: r for r in div if r['kind'] == 'level'}
    for st in ('frame-12x6_s00', 'frame-12x6_s01'):
        p = lv[st]['plays_at_top']
        put(f'bt_runs_rec_{st}_1', p[0], f(p[0], 1), BT_RUNS)
        put(f'bt_runs_rec_{st}_3', p[-1], f(p[-1], 1), BT_RUNS)
    # Offline, the band transition's closed form, on the three linear tall structures.
    bt_cf = json.load(open(os.path.join(X, DIAGNOSIS_FILES['bt_closed'])))
    cases = [k for k in bt_cf if '|' in k]
    a707, blend, wsh, fsh, ffp, pmr, ofp = [], [], [], [], [], [], []
    plays = []
    for k in cases:
        e = bt_cf[k]
        st, ref = k.split('|')
        wsh.append(e['share_lines_ge707_smin_under_mu_weighted'])
        fsh.append(e['share_lines_ge707_smin_under_mu_full'])
        (ffp if ref == 'field' else ofp).append(e['fixed_worst_bt'])
        for r in e['runs']:
            a707.append(r['excess_share_above_707'])
            blend.append(r['excess_share_blend'])
            pmr.append(abs(r['pred_minus_rec_db']))
        for i, (b, m) in enumerate(zip(e['pred_bt_plays_1_to_8'], e['pred_mx_plays_1_to_8'])):
            plays.append(dict(structure=st, ref_kind=ref, play=i + 1, predicted_band_transition=f'{b:.4f}',
                              predicted_matrix=f'{m:.4f}'))
        if ref == 'field' and st in ('frame-12x6_s00', 'frame-12x6_s01'):
            put(f'bt_closed_form_pred_{st}_1', e['pred_bt_plays_1_to_8'][0], f(e['pred_bt_plays_1_to_8'][0], 1), BT_CLOSED)
            put(f'bt_closed_form_pred_{st}_3', e['pred_bt_plays_1_to_8'][2], f(e['pred_bt_plays_1_to_8'][2], 1), BT_CLOSED)
    for r in div:
        if r['kind'] == 'level':
            for i, x in enumerate(r['plays_at_top']):
                plays.append(dict(structure=r['structure'], ref_kind='field recorded', play=i + 1,
                                  predicted_band_transition=f'{x:.4f}', predicted_matrix=''))
    write('band_transition_offline_plays.csv', list(plays[0]), plays)
    put('bt_closed_form_runs', len(pmr), str(len(pmr)), BT_CLOSED)
    within = sum(1 for x in pmr if x <= 3)
    put('bt_closed_form_within3', within, str(within), BT_CLOSED)
    put('bt_closed_form_a707_lo', 100 * min(a707), f(100 * min(a707), 0), BT_CLOSED)
    put('bt_closed_form_a707_hi', 100 * max(a707), f(100 * max(a707), 0), BT_CLOSED)
    put('bt_closed_form_blend_lo', 100 * min(blend), f(100 * min(blend), 1, True).replace('+', ''), BT_CLOSED)
    put('bt_closed_form_blend_hi', 100 * max(blend), f(100 * max(blend), 1, True), BT_CLOSED)
    put('bt_closed_form_wsh_lo', 100 * min(wsh), f(100 * min(wsh), 0), BT_CLOSED)
    put('bt_closed_form_wsh_hi', 100 * max(wsh), f(100 * max(wsh), 0), BT_CLOSED)
    put('bt_closed_form_fsh_lo', 100 * min(fsh), f(100 * min(fsh), 0), BT_CLOSED)
    put('bt_closed_form_fsh_hi', 100 * max(fsh), f(100 * max(fsh), 0), BT_CLOSED)
    put('bt_closed_form_ffp_lo', min(ffp), f(min(ffp), 0), BT_CLOSED)
    put('bt_closed_form_ffp_hi', max(ffp), f(max(ffp), 0), BT_CLOSED)
    put('bt_closed_form_ofp_hi', max(ofp), f(max(ofp), 2), BT_CLOSED)


def revision(X, sine):
    """Numbers added for the revision to the draft's independent review (2026-12-06)."""
    # The diagnosis scripts' own expectations, as the diagnosis scores them (facts).
    put_facts([k for k in FACTS if k.startswith('diag_expect_')])
    # The band transition's per-control loss, by reference kind (the data file of Figure 4a).
    b = rows(os.path.join(DATA, 'band_transition_runs.csv'))
    for ref in ['own', 'field']:
        for col, name in [('median_db_subset', 'kept'), ('median_db_outside', 'given_up')]:
            x = [float(r[col]) for r in b if r['ref_kind'] == ref]
            put(f'bt_{ref}_{name}_db', float(np.median(x)), f(float(np.median(x)), 2, True),
                f'data/band_transition_runs.csv {col}, median over the 27 {ref} runs')
            put(f'bt_{ref}_{name}_over1', sum(z > 1 for z in x), str(sum(z > 1 for z in x)),
                f'data/band_transition_runs.csv {col} over 1 dB')
    # The closed form's matrix against matrix's recorded error, on the 18 runs of the band transition's closed form.
    bt_cf = json.load(open(os.path.join(X, DIAGNOSIS_FILES['bt_closed'])))
    for ref in ['own', 'field']:
        gap = [20 * np.log10(r['e_mx_rec'] / r['e_mx_pred']) for k, c in bt_cf.items() if k.endswith('|' + ref)
               for r in c['runs']]
        put(f'bt_closed_form_mx_gap_{ref}_lo', min(gap), f(min(gap), 2), BT_CLOSED)
        put(f'bt_closed_form_mx_gap_{ref}_hi', max(gap), f(max(gap), 2), BT_CLOSED)
    # The fitted step: matrix's linear ends, and the size of the rerun of tests 2 to 5 (facts).
    put_facts(['fit_mx_ends', 'fit_mx_ends_screen', 'fitted_rerun_prep', 'fitted_rerun_runs'])
    # The MIMO Sine Negative Result, as published (2026-018, lines 76 to 77).
    t = open(os.path.join(sine, 'article.md')).read()
    a, c = grab(t, r'`paired` completed (\d+) of (\d+) stepped sines', '2026-018 article.md')
    put('sine_paired_completed', a, a, 'Hertzforge Journal 2026-018 article.md line 76')
    put('sine_stepped', c, c, 'Hertzforge Journal 2026-018 article.md line 76')



def fitted_t45(F):
    """The fitted step's tests 2 to 5, rerun on the fitted-step testbed."""
    src = "the fitted step's tests 2 to 5"
    t = json.load(open(os.path.join(F, FITTED_FILES['tests_2_to_5'])))
    put('t45_runs', t['runs'], str(t['runs']), src)
    put('t45_bit_equal', t['runs_bit_equal'], str(t['runs_bit_equal']), src)
    put('t45_run_diffs', len(t['run_diffs']), str(len(t['run_diffs'])), src)
    put('t45_hash_diffs', len(t['structure_hash_diffs']), str(len(t['structure_hash_diffs'])),
        src)
    same = [a for a, v in t['arms'].items()
            if all(v[k]['equal_to_verdict_json'] for k in ['t2', 't3', 't4', 't5'])]
    put('t45_arms_same', len(same), str(len(same)), src)
    if len(same) != len(t['arms']):
        raise SystemExit("the fitted step's tests 2 to 5: a test differs from the screen's verdicts")
    le = t['arms']['least_effort']
    put('t45_le_t5_drive', le['t5']['fitted']['median_drive_db'], f(le['t5']['fitted']['median_drive_db'], 3, True),
        src)
    put('t45_le_t5_err', le['t5']['fitted']['median_err_db'], f(le['t5']['fitted']['median_err_db'], 3, True),
        src)
    put('t45_le_t2', le['t2']['fitted']['median_db'], f(le['t2']['fitted']['median_db'], 3, True),
        src)
    for a in ['gain_rule', 'matrix_updating', 'least_effort']:
        put(f't45_{a}_overall', t['arms'][a]['screen_overall'], t['arms'][a]['screen_overall'], src)
    put_facts(['t45_min', 't45_s'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('screen', help="the screen's folder of tables (results record)")
    ap.add_argument('diagnosis', help='the folder of the diagnosis outputs (results record)')
    ap.add_argument('fitted_test1', help="the fitted step's folder with test1.json (results record)")
    ap.add_argument('fitted_tests_2_to_5', help="the fitted step's folder with t45.json (results record)")
    ap.add_argument('sine_article', help='the published 2026-018 article folder (journal repository)')
    a = ap.parse_args()
    os.makedirs(DATA, exist_ok=True)
    read_facts()
    screen(a.screen)
    # The screen's independent review (facts).
    put_facts(fact_span('review_rows', 'review_reruns'))
    fitted(a.fitted_test1)
    diagnosis(a.diagnosis)
    # The derivations, the record of tuning runs, the screen's batch and the fitted step's plan (facts).
    put_facts(fact_span('gradient_rate_gradient_plays', 'fit_bt_ends_screen'))
    revision(a.diagnosis, a.sine_article)
    fitted_t45(a.fitted_tests_2_to_5)
    keys = [n['key'] for n in NUMBERS]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        raise SystemExit(f'duplicate keys: {sorted(dup)}')
    unused = set(FACTS) - set(keys)
    if unused:
        raise SystemExit(f'facts not used: {sorted(unused)}')
    write('numbers.csv', ['key', 'value', 'text', 'source'], NUMBERS)
    print(len(NUMBERS), 'numbers')


if __name__ == '__main__':
    main()
