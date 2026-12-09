"""Every number of the MIMO TWR suite article, read from the deposited records, two public repositories
and the facts file ../data/facts.csv.

    python suite_results.py --claims CLAIMS_JSON --verdicts VERDICTS_CSV \
        --audit-readings AUDIT_READINGS_CSV --study-readings STUDY_READINGS_CSV \
        --study STUDY_RUNS --a1 A1_RUNS --audit AUDIT_RUNS --agree2 AGREE2_PROOF_RUNS \
        --sets-audit SETS_AUDIT --sets-runs SETS_RUNS --suite-repo SUITE_REPO \
        --hertzforge-repo HERTZFORGE_REPO

It runs nothing and generates nothing. It reads the claims file, the independent auditor's verdicts
and its readings of the held-back runs, the study's readings file, the run folders of the study, of
Amendment 1 and of the audit (card.json, timing.json, batch.json, batch.log and, once a structure,
run.json), the second agreement's proof runs, the auditor's tables of the default-guard and repeat
sets and those sets' run files; the suite's format document from SUITE_REPO and the runner's crates
from HERTZFORGE_REPO, both with read-only git; and ../data/facts.csv for what no deposit holds as data.
code/README.md says where each comes from. It writes every file in ../data but the two copied for
Figure 1, facts.csv and fig_record_kinds.csv, and data/numbers.csv, which holds every number the
article states with a plain label of its source (with the argument each came from in
../RECORD_MAP_numbers.csv, outside the released bundle). No law is named in anything it writes: rows
are pooled over the laws or carry a claim identifier. NumPy only. Copyright 2026 Kevin Cross. MIT
license.
"""
import argparse
import collections
import csv
import math
import glob
import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timedelta

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
FRAMES = ['12x3', '12x6', '24x12', '6x6', '12x12']
KINDS = ['linear', 'realistic', 'strong', 'realistic_soft', 'realistic_hard', 'strong_soft',
         'strong_hard']
RECORDS = ['stationary', 'level', 'transient']
REFS = ['own', 'field']
COMPARISONS = [('realistic', 'linear'), ('strong', 'realistic'), ('strong', 'linear')]
READINGS = ['error_db', 'exposure_db', 'ends', 'plays']
SID = re.compile(r'^frame-(?P<frame>\d+x\d+)(?:-(?P<tier>realistic|strong))?(?:_(?P<effect>soft|hard))?'
                 r'_s(?P<seed>\d+)$')
NUMBERS = []
# The cells of the three exposure effect claims (claims file): id, frame, kind, against, record, ref.
EXPOSURE_CELLS = [('T05125', '24x12', 'strong', 'linear', 'level', 'own'),
                  ('T05136', '24x12', 'strong', 'realistic', 'transient', 'own'),
                  ('T05138', '24x12', 'strong', 'linear', 'transient', 'own')]


# The released numbers.csv names each source by a plain label; ../RECORD_MAP_numbers.csv, outside the
# released bundle, keeps the argument or file each was read from. Matched in order.
PLAIN_SOURCE = [
    (r'^data/', None),
    (r'^twr/FORMAT_TWR\.md', None),
    (r'^CLAIMS_JSON$', 'claims.json'),
    (r'^STUDY_READINGS_CSV$', "the study's readings file"),
    (r'^VERDICTS_CSV$', "the auditor's verdicts"),
    (r'^AUDIT_READINGS_CSV$', "the auditor's readings of the audit runs"),
    (r'^A1_RUNS run folders$', "Amendment 1's run folders"),
    (r'^STUDY_RUNS batch\.log$', "the study batch's log"),
    (r'^A1_RUNS batch\.log$', "the Amendment 1 batch's log"),
    (r'^AUDIT_RUNS batch\.log$', "the audit batch's log"),
    (r'^run\.json engine_config$', "the run files' engine settings"),
    (r'^HERTZFORGE_REPO git diff', 'git diff --stat 6eea7186 5f78e193, the runner and its local crates'),
]


def plain_source(source):
    """The released label of a source: unchanged for a released file, else a plain description."""
    for pattern, label in PLAIN_SOURCE:
        if re.search(pattern, source):
            return source if label is None else label
    raise SystemExit(f'no plain label for source {source!r}')


FACTS = {}


def read_facts():
    """../data/facts.csv: key, value, label. Values are as the record prints them."""
    with open(os.path.join(DATA, 'facts.csv'), newline='') as f:
        for r in csv.DictReader(f):
            FACTS[r['key']] = r['value']
    assert FACTS, 'facts.csv is empty'


def fact(key):
    return FACTS[key]


def put_fact(key, kind=str, key_out=None):
    """Put one fact into numbers.csv: its value as kind; its text with thousands commas if a count, else as
    the facts file has it."""
    v = fact(key)
    value = kind(v) if kind in (int, float) else v
    put(key_out or key, value, comma(value) if kind is int else v, 'data/facts.csv')


def git(repo, *args):
    """Read-only git in a public repository."""
    return subprocess.run(['git', '-C', repo, *args], check=True, capture_output=True, text=True).stdout


def put(key, value, text, source):
    """Record one number the article states: its key, value, text as printed and source."""
    NUMBERS.append(dict(key=key, value=value, text=text, source=source))


def comma(n):
    return f'{int(n):,}'


def pct(part, whole, places=1):
    return f'{100.0 * part / whole:.{places}f}'


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def kind_of(problem):
    m = SID.match(problem)
    tier = m['tier'] or 'linear'
    kind = tier + ('_' + m['effect'] if m['effect'] else '')
    return m['frame'], kind, int(m['seed'])


def write(name, header, rows):
    path = os.path.join(DATA, name)
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=header, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print('wrote', name, len(rows), 'rows')


def load(path):
    with open(path) as f:
        return json.load(f)


# ---------------------------------------------------------------- claims and verdicts

def claims_and_verdicts(claims_path, verdicts_path):
    claims = load(claims_path)
    src = 'CLAIMS_JSON'
    sha = sha256(claims_path)
    put('claims_sha256', sha, sha, src)
    put('readings_sha256', claims['readings']['sha256'], claims['readings']['sha256'], src)
    put('rule_sha256', claims['rule']['sha256'], claims['rule']['sha256'], src)
    by_kind = claims['counts']['by_kind']
    total = sum(by_kind.values())
    put('claims_total', total, comma(total), src)
    for k, v in by_kind.items():
        put(f'claims_{k}', v, comma(v), src)
    put('claims_runs', claims['readings']['runs'], comma(claims['readings']['runs']), src)
    for k, v in claims['rule']['thresholds'].items():
        put(f'threshold_{k}', v, f'{v:g}', src)
    for k, v in claims['rule']['lines'].items():
        put(f'line_{k}', v, f'{v:g}', src)

    with open(verdicts_path, newline='') as f:
        verdicts = list(csv.DictReader(f))
    vsrc = 'VERDICTS_CSV'
    ids = {c['id'] for c in claims['claims']}
    assert {v['id'] for v in verdicts} == ids, 'verdicts and claims differ in their identifiers'
    put('verdicts_sha256', sha256(verdicts_path), sha256(verdicts_path), vsrc)
    count = collections.Counter((v['kind'], v['verdict']) for v in verdicts)
    rows = []
    for kind in ('effect', 'level', 'pair', 'all'):
        sel = [v for v in verdicts if kind == 'all' or v['kind'] == kind]
        c = collections.Counter(v['verdict'] for v in sel)
        row = dict(group=kind, holds=c['holds'], weaker=c['weaker'],
                   does_not_hold=c['does not hold'], total=len(sel))
        rows.append(row)
        for key, name in (('holds', 'holds'), ('weaker', 'weaker'), ('does_not_hold', 'does not hold')):
            put(f'verdict_{kind}_{key}', row[key], comma(row[key]), vsrc)
            put(f'verdict_{kind}_{key}_pct', row[key] / row['total'], pct(row[key], row['total']), vsrc)
        put(f'verdict_{kind}_total', row['total'], comma(row['total']), vsrc)
    for paper in ('suite', 'laws'):
        sel = [v for v in verdicts if v['paper'] == paper]
        c = collections.Counter(v['verdict'] for v in sel)
        rows.append(dict(group='paper ' + paper, holds=c['holds'], weaker=c['weaker'],
                         does_not_hold=c['does not hold'], total=len(sel)))
        put(f'verdict_paper_{paper}_total', len(sel), comma(len(sel)), vsrc)
    write('verdict_counts.csv', ['group', 'holds', 'weaker', 'does_not_hold', 'total'], rows)

    # The suite paper's claims: the effects of the structure, pooled over the laws.
    vmap = {v['id']: v for v in verdicts}
    effects = []
    for c in claims['claims']:
        if c['kind'] != 'effect':
            continue
        v = vmap[c['id']]
        assert v['paper'] == 'suite' and not v['law']
        s = c['study']
        effects.append(dict(
            id=c['id'], verdict=v['verdict'], frame=c['frame'], kind=c['structure_kind'],
            against=c['against'], record=c['record'], ref=c['ref'], reading=c['reading'],
            side=c['side'], threshold=c['threshold'], laws=s['laws'], study_n=s['n'],
            study_n_valid=s['n_valid'], study_lower=s['lower'], study_higher=s['higher'],
            study_median=s['median'], study_q1=s['q1'], study_q3=s['q3'],
            audit_n=v['audit_n'], audit_n_valid=v['audit_n_valid'],
            audit_lower=v['audit_lower'], audit_higher=v['audit_higher'],
            audit_median=float(v['audit_median']), audit_q1=float(v['audit_q1']),
            audit_q3=float(v['audit_q3'])))
    head = list(effects[0].keys())
    write('effects.csv', head, effects)
    by_reading = collections.Counter(e['reading'] for e in effects)
    for r, n in by_reading.items():
        put(f'effects_{r}', n, comma(n), 'data/effects.csv')
    sides = collections.Counter(e['side'] for e in effects)
    put('effects_side_higher', sides['higher'], comma(sides['higher']), 'data/effects.csv')
    put('effects_side_lower', sides['lower'], comma(sides['lower']), 'data/effects.csv')
    laws = {e['laws'] for e in effects}
    assert laws == {5}, laws
    put('effect_laws', 5, '5', 'data/effects.csv')
    units = {e['study_n'] for e in effects}
    for u in sorted(units):
        put(f'effect_units_{u}', u, comma(u), 'data/effects.csv')
    aunits = {int(e['audit_n']) for e in effects}
    for u in sorted(aunits):
        put(f'effect_audit_units_{u}', u, comma(u), 'data/effects.csv')
    for cmp in COMPARISONS:
        n = sum(1 for e in effects if (e['kind'], e['against']) == cmp)
        put(f'effects_{cmp[0]}_{cmp[1]}', n, comma(n), 'data/effects.csv')
    for fr in FRAMES:
        n = sum(1 for e in effects if e['frame'] == fr)
        put(f'effects_frame_{fr}', n, comma(n), 'data/effects.csv')
    for ref in REFS:
        n = sum(1 for e in effects if e['ref'] == ref)
        put(f'effects_ref_{ref}', n, comma(n), 'data/effects.csv')
    # Error effects: the size of the median difference, study and audit, per comparison.
    for cmp in COMPARISONS:
        sel = [e for e in effects if (e['kind'], e['against']) == cmp and e['reading'] == 'error_db']
        sm = np.array([e['study_median'] for e in sel])
        am = np.array([e['audit_median'] for e in sel])
        tag = f'{cmp[0]}_{cmp[1]}'
        put(f'err_{tag}_n', len(sel), comma(len(sel)), 'data/effects.csv')
        put(f'err_{tag}_study_min', sm.min(), f'{sm.min():.2f}', 'data/effects.csv')
        put(f'err_{tag}_study_max', sm.max(), f'{sm.max():.2f}', 'data/effects.csv')
        put(f'err_{tag}_study_med', np.median(sm), f'{np.median(sm):.2f}', 'data/effects.csv')
        put(f'err_{tag}_audit_min', am.min(), f'{am.min():.2f}', 'data/effects.csv')
        put(f'err_{tag}_audit_max', am.max(), f'{am.max():.2f}', 'data/effects.csv')
        put(f'err_{tag}_audit_med', np.median(am), f'{np.median(am):.2f}', 'data/effects.csv')
    for e in effects:
        for f in ('study_median', 'study_q1', 'study_q3', 'audit_median'):
            put(f'{e["id"]}_{f}', e[f], f'{float(e[f]):.2f}', 'data/effects.csv')
        put(f'{e["id"]}_study_higher', e['study_higher'], comma(e['study_higher']), 'data/effects.csv')
        put(f'{e["id"]}_study_lower', e['study_lower'], comma(e['study_lower']), 'data/effects.csv')
    exp = sorted((e['id'], e['frame'], e['kind'], e['against'], e['record'], e['ref'])
                 for e in effects if e['reading'] == 'exposure_db')
    assert exp == sorted(EXPOSURE_CELLS), exp
    weaker = [e for e in effects if e['verdict'] != 'holds']
    for e in weaker:
        put('weaker_id', e['id'], e['id'], 'data/effects.csv')
    audit_below = sum(1 for e in effects if e['audit_median'] < e['study_median'])
    put('effects_audit_below_study', audit_below, comma(audit_below), 'data/effects.csv')
    # One-sided sign test of the held-back medians falling below the study's, under a fair coin.
    n = len(effects)
    p_sign = sum(math.comb(n, k) for k in range(audit_below, n + 1)) / 2 ** n
    put('effects_below_sign_p', p_sign, f'{p_sign:.1e}', 'data/effects.csv')
    ratio = float(np.median([e['audit_median'] / e['study_median'] for e in effects]))
    put('effects_audit_over_study_median', ratio, f'{ratio:.2f}', 'data/effects.csv')

    # Every combination the rule tested for an effect, and whether it made a claim there.
    have = {(e['frame'], e['kind'], e['against'], e['record'], e['ref'], e['reading']): e['id']
            for e in effects}
    cells = []
    for fr in FRAMES:
        for cmp in COMPARISONS:
            for rec in RECORDS:
                for ref in REFS:
                    for rd in READINGS:
                        cells.append(dict(frame=fr, kind=cmp[0], against=cmp[1], record=rec, ref=ref,
                                          reading=rd, claim=have.get((fr, *cmp, rec, ref, rd), '')))
    write('effect_cells.csv', ['frame', 'kind', 'against', 'record', 'ref', 'reading', 'claim'], cells)
    for rd in READINGS:
        n = sum(1 for c in cells if c['reading'] == rd)
        k = sum(1 for c in cells if c['reading'] == rd and c['claim'])
        put(f'cells_{rd}', n, comma(n), 'data/effect_cells.csv')
        put(f'cells_{rd}_claimed', k, comma(k), 'data/effect_cells.csv')
    put('cells_total', len(cells), comma(len(cells)), 'data/effect_cells.csv')
    for kind, against in (('realistic', 'linear'), ('strong', 'realistic'), ('strong', 'linear')):
        sel = [c for c in cells if c['kind'] == kind and c['against'] == against and c['reading'] == 'error_db']
        none = [c for c in sel if not c['claim']]
        tag = f'{kind}_{against}'
        put(f'cells_err_{tag}', len(sel), comma(len(sel)), 'data/effect_cells.csv')
        put(f'cells_err_{tag}_unclaimed', len(none), comma(len(none)), 'data/effect_cells.csv')
        n_own = sum(1 for c in none if c['ref'] == 'own')
        put(f'cells_err_{tag}_unclaimed_own', n_own, comma(n_own), 'data/effect_cells.csv')
    return claims, verdicts, effects


# ---------------------------------------------------------------- the study's readings

def study_readings(path):
    with open(path, newline='') as f:
        rows = list(csv.DictReader(f))
    src = 'STUDY_READINGS_CSV'
    put('runs_of_record', len(rows), comma(len(rows)), src)
    structures = {r['structure'] for r in rows}
    put('structures', len(structures), comma(len(structures)), src)
    seeds = sorted({int(r['seed']) for r in rows})
    put('seeds_n', len(seeds), comma(len(seeds)), src)
    by_frame = collections.Counter(kind_of(s)[0] for s in structures)
    for fr, n in sorted(by_frame.items()):
        put(f'structures_{fr}', n, comma(n), src)
    by_kind = collections.Counter(kind_of(s)[1] for s in structures)
    for k, n in sorted(by_kind.items()):
        put(f'structures_{k}', n, comma(n), src)
    blocka = sum(n for k, n in by_kind.items() if k in ('linear', 'realistic', 'strong'))
    put('structures_block_a', blocka, comma(blocka), src)
    put('structures_block_d', len(structures) - blocka, comma(len(structures) - blocka), src)
    laws = {r['law'] for r in rows}
    put('laws_n', len(laws), comma(len(laws)), src)
    put('runs_per_structure', len(rows) // len(structures), comma(len(rows) // len(structures)), src)

    def inside5(r):
        x = r['excursion_ends_5pct']
        return x not in ('', 'unscored') and float(x) <= 0

    # Pooled over the laws: the share of runs whose card ends inside each line (a description of
    # the study's runs, not a claim of the rule).
    pooled = []
    for kind in KINDS + ['all']:
        for ref in REFS + ['both']:
            sel = [r for r in rows if (kind == 'all' or kind_of(r['structure'])[1] == kind)
                   and (ref == 'both' or r['ref'] == ref)]
            n = len(sel)
            e10 = sum(1 for r in sel if r['ends'] == '1.0' or r['ends'] == '1')
            e5 = sum(1 for r in sel if inside5(r))
            pooled.append(dict(group='kind', kind=kind, frame='all', ref=ref, runs=n, ends10=e10,
                               ends5=e5, ends10_pct=round(100 * e10 / n, 2), ends5_pct=round(100 * e5 / n, 2)))
            put(f'ends10_{kind}_{ref}', e10, comma(e10), src)
            put(f'ends10_{kind}_{ref}_pct', e10 / n, pct(e10, n), src)
            put(f'ends5_{kind}_{ref}_pct', e5 / n, pct(e5, n), src)
            put(f'runs_{kind}_{ref}', n, comma(n), src)
    for fr in FRAMES:
        for ref in REFS:
            sel = [r for r in rows if r['frame'] == fr and r['ref'] == ref]
            n = len(sel)
            e10 = sum(1 for r in sel if float(r['ends']) == 1)
            e5 = sum(1 for r in sel if inside5(r))
            pooled.append(dict(group='frame', kind='all', frame=fr, ref=ref, runs=n, ends10=e10, ends5=e5,
                               ends10_pct=round(100 * e10 / n, 2), ends5_pct=round(100 * e5 / n, 2)))
            put(f'ends10_frame_{fr}_{ref}_pct', e10 / n, pct(e10, n), src)
    # Laws that end no run inside the line on any structure (counted, not named).
    by_law = collections.Counter(r['law'] for r in rows if float(r['ends']) == 1)
    none = sum(1 for law in laws if by_law[law] == 0)
    put('laws_never_inside', none, comma(none), src)
    write('ends_pooled.csv', ['group', 'kind', 'frame', 'ref', 'runs', 'ends10', 'ends5', 'ends10_pct',
                              'ends5_pct'], pooled)

    # The engine's own outcome classes against the card's ends (reported as the engine's).
    cross = collections.Counter((r['outcome'], float(r['ends']) == 1) for r in rows)
    out = []
    for cls in sorted({r['outcome'] for r in rows}):
        out.append(dict(engine_class=cls, card_inside=cross[(cls, True)], card_outside=cross[(cls, False)]))
        put(f'engine_{cls}', cross[(cls, True)] + cross[(cls, False)],
            comma(cross[(cls, True)] + cross[(cls, False)]), src)
    write('engine_vs_card.csv', ['engine_class', 'card_inside', 'card_outside'], out)
    completed_out = cross[('completed', False)]
    other_in = sum(v for (cls, ins), v in cross.items() if ins and cls != 'completed')
    np_in = cross[('not_passed', True)]
    put('completed_outside', completed_out, comma(completed_out), src)
    put('not_completed_inside', other_in, comma(other_in), src)
    put('not_passed_inside', np_in, comma(np_in), src)
    put('engine_card_disagree', completed_out + other_in, comma(completed_out + other_in), src)
    put('card_inside_total', sum(v for (c, i), v in cross.items() if i),
        comma(sum(v for (c, i), v in cross.items() if i)), src)
    sf = [r for r in rows if r['outcome'] == 'station_fault']
    put('station_fault', len(sf), comma(len(sf)), src)
    sfs = sorted({r['structure'] for r in sf})
    put('station_fault_structures', len(sfs), comma(len(sfs)), src)
    print('station faults on', sfs)
    return rows


# ---------------------------------------------------------------- the run folders

def runs_of_record(study, a1):
    """The folders of the 11,400 runs of record: the study's, with the linear tier from Amendment 1. An
    Amendment 1 run replaces the study's run of the same case, which has the same folder name."""
    replaced = {os.path.basename(os.path.dirname(c)) for c in glob.glob(os.path.join(a1, '*', '*', 'card.json'))}
    study_names = {os.path.basename(os.path.dirname(c))
                   for c in glob.glob(os.path.join(study, '*', '*', 'card.json'))}
    assert replaced <= study_names, 'an Amendment 1 run with no study run of the same case'
    folders = []
    for card in sorted(glob.glob(os.path.join(study, '*', '*', 'card.json'))):
        d = os.path.dirname(card)
        folders.append(('study', d) if os.path.basename(d) not in replaced else ('study_a1', None))
    folders = [x for x in folders if x[1]]
    folders += [('study_a1', d) for d in sorted(os.path.dirname(c) for c in
                                                glob.glob(os.path.join(a1, '*', '*', 'card.json')))]
    put('superseded', len(replaced), comma(len(replaced)), 'A1_RUNS run folders')
    return folders


def walk(batch, folder, of_record, record_rows, unreach, modes):
    card = load(os.path.join(folder, 'card.json'))
    timing = load(os.path.join(folder, 'timing.json'))
    job = load(os.path.join(folder, 'batch.json'))
    frame, kind, seed = kind_of(card['problem'])
    calls = [c for c in (timing.get('law_call_s') or []) if c is not None]
    budget = timing.get('law_budget_s') or []
    over = sum(1 for c, b in zip(timing.get('law_call_s') or [], budget)
               if c is not None and b is not None and c > b)
    budgets = sorted({b for b in budget if b is not None})
    record_rows.append(dict(
        batch=batch, of_record=int(of_record), problem=card['problem'], frame=frame, kind=kind, seed=seed,
        record=card['record_kind'], ref=card['reference_kind'],
        ends10=int(bool(card['ends']['inside'])), ends5=int(bool(card['ends']['inside_strict'])),
        engine_class=card['completion']['outcome'], top_rung_db=card['completion'].get('top_rung_db'),
        run_s=job.get('run_s'),
        law_calls=len(calls), max_law_call_s=max(calls) if calls else '',
        calls_over_budget=over, budgets=' '.join(f'{b:g}' for b in budgets),
        started=job.get('started'), _law=card['law']))
    if of_record:
        u = (card.get('reachable') or {}).get('unreachable_pct')
        key = (card['problem'], card['record_kind'], card['reference_kind'])
        if u:
            u = np.array(u, dtype=float)
            if key in unreach:
                unreach[key]['spread'] = max(unreach[key]['spread'],
                                             float(np.max(np.abs(unreach[key]['raw'] - u))))
            else:
                unreach[key] = dict(raw=u, spread=0.0)
        if card['problem'] not in modes:
            run = load(os.path.join(folder, 'run.json'))
            modes[card['problem']] = run['structure']['n_modes']


def runs(args):
    record_rows, unreach, modes = [], {}, {}
    folders = runs_of_record(args.study, args.a1)
    of_record = {d for _, d in folders}
    for batch, d in folders:
        walk(batch, d, True, record_rows, unreach, modes)
    # The superseded first linear runs: timing only, never a reading of record.
    for card in sorted(glob.glob(os.path.join(args.study, '*', '*', 'card.json'))):
        d = os.path.dirname(card)
        if d not in of_record:
            walk('study_first_linear', d, False, record_rows, unreach, modes)
    for card in sorted(glob.glob(os.path.join(args.audit, '*', '*', 'card.json'))):
        walk('audit', os.path.dirname(card), False, record_rows, unreach, modes)
    head = [k for k in record_rows[0].keys() if not k.startswith('_')]  # no column names a law
    write('runs.csv', head, record_rows)
    rec = [r for r in record_rows if r['of_record']]
    assert len(rec) == 11400, len(rec)
    put('runs_record_check', len(rec), comma(len(rec)), 'data/runs.csv')
    jointed = sum(1 for r in rec if r['batch'] == 'study')
    put('runs_study_jointed', jointed, comma(jointed), 'data/runs.csv')

    # Like for like: every kind on the systems and seeds the variants have (6x12 and 6x6, seeds 0 to 9).
    lrows = []
    for kind in KINDS:
        for ref in REFS:
            sel = [r for r in rec if r['frame'] in ('12x6', '6x6') and int(r['seed']) <= 9
                   and r['kind'] == kind and r['ref'] == ref]
            k = sum(r['ends10'] for r in sel)
            lrows.append(dict(kind=kind, ref=ref, runs=len(sel), ends10=k, ends10_pct=round(100 * k / len(sel), 1)))
            put(f'lfl_{kind}_{ref}_pct', k / len(sel), pct(k, len(sel)), 'data/ends_like_for_like.csv')
            put(f'lfl_{kind}_{ref}_runs', len(sel), comma(len(sel)), 'data/ends_like_for_like.csv')
    write('ends_like_for_like.csv', list(lrows[0].keys()), lrows)
    # Where the runs of record ended on the ladder.
    for name, lo, hi in (('mid', -9.5, -2.5), ('first', -12.5, -11.5), ('full', -0.5, 0.5)):
        k = sum(1 for r in rec if r['top_rung_db'] not in (None, '') and lo <= float(r['top_rung_db']) <= hi)
        put(f'top_rung_{name}', k, comma(k), 'data/runs.csv')
    k = sum(1 for r in rec if r['top_rung_db'] in (None, ''))
    put('top_rung_none', k, comma(k), 'data/runs.csv')

    # How much of each reference the shakers cannot reach (a property of the problem, before any law).
    urows = []
    for (problem, record, ref), v in sorted(unreach.items()):
        frame, kind, seed = kind_of(problem)
        urows.append(dict(problem=problem, frame=frame, kind=kind, seed=seed, record=record, ref=ref,
                          controls=len(v['raw']), median_pct=float(np.median(v['raw'])),
                          max_pct=float(np.max(v['raw'])), spread_over_laws=v['spread']))
    write('unreachable.csv', list(urows[0].keys()), urows)
    nfield = sum(1 for r in record_rows if r['of_record'] and r['ref'] == 'field') // 5
    put('field_problem_records', nfield, comma(nfield), 'data/runs.csv')
    put('unreach_covered', len(urows), comma(len(urows)), 'data/unreachable.csv')
    put('unreach_missing', nfield - len(urows), comma(nfield - len(urows)), 'data/unreachable.csv')
    for kind in ('linear', 'realistic', 'strong'):
        tot = sum(1 for r in record_rows if r['of_record'] and r['ref'] == 'field' and r['kind'] == kind) // 5
        cov = sum(1 for r in urows if r['kind'] == kind)
        put(f'unreach_cov_{kind}', cov, comma(cov), 'data/unreachable.csv')
        put(f'unreach_tot_{kind}', tot, comma(tot), 'data/unreachable.csv')
    for fr in FRAMES:
        tot = sum(1 for r in rec if r['ref'] == 'field' and r['frame'] == fr) // 5
        put(f'unreach_tot_{fr}', tot, comma(tot), 'data/runs.csv')
        put(f'unreach_cov_{fr}', sum(1 for r in urows if r['frame'] == fr),
            comma(sum(1 for r in urows if r['frame'] == fr)), 'data/unreachable.csv')
        for kind in ('linear', 'realistic', 'strong'):
            c = sum(1 for r in urows if r['frame'] == fr and r['kind'] == kind)
            put(f'unreach_cov_{fr}_{kind}', c, comma(c), 'data/unreachable.csv')
    spread = max(r['spread_over_laws'] for r in urows)
    put('unreach_spread_max', spread, f'{spread:.1e}', 'data/unreachable.csv')
    for ref in REFS:
        sel = [r for r in urows if r['ref'] == ref]
        put(f'unreach_{ref}_problems', len(sel), comma(len(sel)), 'data/unreachable.csv')
        if not sel:
            continue
        allmax = max(r['max_pct'] for r in sel)
        put(f'unreach_{ref}_max', allmax, f'{allmax:.2f}', 'data/unreachable.csv')
        for fr in FRAMES:
            s = [r for r in sel if r['frame'] == fr]
            med = np.median([r['median_pct'] for r in s])
            mx = np.median([r['max_pct'] for r in s])
            put(f'unreach_{ref}_{fr}_med', med, f'{med:.2f}', 'data/unreachable.csv')
            put(f'unreach_{ref}_{fr}_medmax', mx, f'{mx:.1f}', 'data/unreachable.csv')
            put(f'unreach_{ref}_{fr}_top', max(r['max_pct'] for r in s),
                f'{max(r["max_pct"] for r in s):.1f}', 'data/unreachable.csv')
        for kind in ('linear', 'realistic', 'strong'):
            s = [r for r in sel if r['kind'] == kind]
            med = np.median([r['median_pct'] for r in s])
            put(f'unreach_{ref}_{kind}_med', med, f'{med:.2f}', 'data/unreachable.csv')

    # Modes per structure.
    mrows = []
    for problem, n in sorted(modes.items()):
        frame, kind, seed = kind_of(problem)
        if seed >= 110:
            continue
        mrows.append(dict(problem=problem, frame=frame, kind=kind, seed=seed, n_modes=n))
    write('structures.csv', ['problem', 'frame', 'kind', 'seed', 'n_modes'], mrows)
    nm = [r['n_modes'] for r in mrows]
    put('modes_min', min(nm), comma(min(nm)), 'data/structures.csv')
    put('modes_max', max(nm), comma(max(nm)), 'data/structures.csv')

    # The law-call budget: every law call's time against its budget, by batch and frame.
    lrows = []
    for batch in ('study', 'study_a1', 'audit'):
        for fr in FRAMES + ['all']:
            sel = [r for r in record_rows if r['batch'] == batch and (fr == 'all' or r['frame'] == fr)
                   and r['law_calls']]
            calls = sum(r['law_calls'] for r in sel)
            maxes = np.array([r['max_law_call_s'] for r in sel], dtype=float)
            over = sum(r['calls_over_budget'] for r in sel)
            runs_over = sum(1 for r in sel if r['calls_over_budget'])
            lrows.append(dict(batch=batch, frame=fr, runs=len(sel), law_calls=calls,
                              longest_s=round(float(maxes.max()), 3), median_longest_s=round(float(np.median(maxes)), 3),
                              calls_over_budget=over, runs_with_a_call_over=runs_over))
            put(f'calls_{batch}_{fr}', calls, comma(calls), 'data/law_calls.csv')
            put(f'longest_{batch}_{fr}', float(maxes.max()), f'{maxes.max():.2f}', 'data/law_calls.csv')
            put(f'over_{batch}_{fr}', over, comma(over), 'data/law_calls.csv')
    write('law_calls.csv', list(lrows[0].keys()), lrows)
    budgets = sorted({b for r in record_rows for b in r['budgets'].split()})
    print('budgets seen', budgets)
    allcalls = sum(r['law_calls'] for r in lrows if r['frame'] == 'all')
    put('calls_all_batches', allcalls, comma(allcalls), 'data/law_calls.csv')
    a24 = [r for r in record_rows if r['batch'] == 'audit' and r['frame'] == '24x12' and r['law_calls']]
    near = sum(1 for r in a24 if r['max_law_call_s'] > 3.0)
    put('audit_24x12_runs_over_3s', near, comma(near), 'data/runs.csv')

    # The exposure reading is taken at the rung played: in the cells of the exposure effect claims,
    # the share of runs of each kind whose top rung was full level (0 dB). A description, not a claim.
    erows = []
    for cid, fr, kind, against, rec, ref in EXPOSURE_CELLS:
        for k in (kind, against):
            sel = [r for r in record_rows if r['of_record'] and r['frame'] == fr and r['kind'] == k
                   and r['record'] == rec and r['ref'] == ref]
            full = sum(1 for r in sel if r['top_rung_db'] is not None and float(r['top_rung_db']) == 0.0)
            erows.append(dict(claim=cid, frame=fr, record=rec, ref=ref, kind=k, runs=len(sel),
                              reached_full_level=full, pct=round(100 * full / len(sel), 1)))
            put(f'full_{cid}_{k}', full, comma(full), 'data/exposure_rungs.csv')
            put(f'full_{cid}_{k}_pct', full / len(sel), pct(full, len(sel)), 'data/exposure_rungs.csv')
            put(f'runs_{cid}_{k}', len(sel), comma(len(sel)), 'data/exposure_rungs.csv')
    write('exposure_rungs.csv', list(erows[0].keys()), erows)
    allrec = [r for r in record_rows if r['of_record']]
    full = sum(1 for r in allrec if r['top_rung_db'] is not None and float(r['top_rung_db']) == 0.0)
    put('runs_full_level', full, comma(full), 'data/runs.csv')
    put('runs_full_level_pct', full / len(allrec), pct(full, len(allrec)), 'data/runs.csv')

    # Run time by frame, runs of record.
    trows = []
    for batch in ('study', 'study_a1', 'audit'):
        for fr in FRAMES:
            s = np.array([r['run_s'] for r in record_rows if r['batch'] == batch and r['frame'] == fr],
                         dtype=float)
            trows.append(dict(batch=batch, frame=fr, runs=len(s), mean_run_s=round(float(s.mean()), 1),
                              median_run_s=round(float(np.median(s)), 1), longest_run_s=round(float(s.max()), 1)))
            put(f'runtime_{batch}_{fr}', float(s.mean()), f'{s.mean():.1f}', 'data/run_times.csv')
    write('run_times.csv', list(trows[0].keys()), trows)
    return record_rows


def exposure_groups(record_rows, claims, readings_path, audit_path):
    """Every exposure result is given with the share of structures whose run reached 0 dB and the
    median exposure of each group (reached 0 dB; ended below 0 dB, any rung).
    Runs with no play carry no exposure and are counted apart. For the three exposure effect claims
    (each kind of structure, all five laws pooled) and the nine 12x12 linear Field exposure levels that
    do not hold (that claim's law only), in the study and on the held-back structures."""
    top = {}
    for r in record_rows:
        phase = 'study' if r['of_record'] else ('audit' if r['batch'] == 'audit' else None)
        if phase:
            top[(phase, r['problem'], r['record'], r['ref'], r['_law'])] = r['top_rung_db']
    runs = []
    for phase, path, kind_col in (('study', readings_path, 'kind'), ('audit', audit_path, 'structure_kind')):
        with open(path, newline='') as f:
            for x in csv.DictReader(f):
                t = top[(phase, x['structure'], x['record'], x['ref'], x['law'])]
                e = x['exposure_db']
                runs.append(dict(phase=phase, frame=x['frame'], kind=x[kind_col], record=x['record'],
                                 ref=x['ref'], law=x['law'], top=None if t in (None, '') else float(t),
                                 exp=float(e) if e not in ('', 'None', 'nan') else None))
    assert sum(1 for r in runs if r['phase'] == 'study') == 11400 and len(runs) == 18300

    def groups(sel):
        full = [r for r in sel if r['top'] == 0.0]
        below = [r for r in sel if r['top'] is not None and r['top'] < 0.0]
        none = [r for r in sel if r['top'] is None]
        m0 = [r['exp'] for r in full if r['exp'] is not None]
        mb = [r['exp'] for r in below if r['exp'] is not None]
        return dict(runs=len(sel), reached_0db=len(full), below_0db=len(below), no_play=len(none),
                    share_0db_pct=round(100.0 * len(full) / len(sel), 1),
                    median_0db=round(float(np.median(m0)), 2) if m0 else '',
                    median_below=round(float(np.median(mb)), 2) if mb else '')

    rows = []

    def add(cid, ckind, kind, phase, sel):
        g = groups(sel)
        rows.append(dict(claim=cid, claim_kind=ckind, structure_kind=kind, phase=phase, **g))
        k = f'eg_{cid}_{kind}_{phase}'
        put(k + '_runs', g['runs'], comma(g['runs']), 'data/exposure_groups.csv')
        put(k + '_full', g['reached_0db'], comma(g['reached_0db']), 'data/exposure_groups.csv')
        put(k + '_share', g['share_0db_pct'], f"{g['share_0db_pct']:.1f}", 'data/exposure_groups.csv')
        for m in ('median_0db', 'median_below'):
            if g[m] != '':
                put(f'{k}_{m}', g[m], f'{g[m]:.2f}', 'data/exposure_groups.csv')

    for cid, fr, kind, against, rec, ref in EXPOSURE_CELLS:
        for k in (kind, against):
            for phase in ('study', 'audit'):
                add(cid, 'effect', k, phase, [r for r in runs if r['phase'] == phase and r['frame'] == fr
                                             and r['kind'] == k and r['record'] == rec and r['ref'] == ref])
    # The nine claims are named in the facts file; their record kind and law are read from the claims file.
    by_id = {c['id']: c for c in claims['claims']}
    nine = [by_id[cid] for cid in fact('rs_nine_claims').split()]
    assert len(nine) == 9 and all((c['kind'], c['line'], c['frame'], c['structure_kind'], c['ref'])
                                  == ('level', 'exposure_3db', '12x12', 'linear', 'field') for c in nine), nine
    for cid, rec, law in ((c['id'], c['record'], c['law']) for c in nine):
        for phase in ('study', 'audit'):
            add(cid, 'level', 'linear', phase, [r for r in runs if r['phase'] == phase and r['frame'] == '12x12'
                                                and r['kind'] == 'linear' and r['record'] == rec
                                                and r['ref'] == 'field' and r['law'] == law])
    write('exposure_groups.csv', list(rows[0].keys()), rows)
    lv = [r for r in rows if r['claim_kind'] == 'level']
    for phase in ('study', 'audit'):
        for m in ('median_0db', 'median_below'):
            v = [r[m] for r in lv if r['phase'] == phase and r[m] != '']
            put(f'eg_nine_{phase}_{m}_lo', min(v), f'{min(v):.2f}', 'data/exposure_groups.csv')
            put(f'eg_nine_{phase}_{m}_hi', max(v), f'{max(v):.2f}', 'data/exposure_groups.csv')


# ---------------------------------------------------------------- batches and the machine

def batches(args):
    rows = []
    for name, arg, log in (('study', 'STUDY_RUNS', os.path.join(args.study, 'batch.log')),
                           ('study_a1', 'A1_RUNS', os.path.join(args.a1, 'batch.log')),
                           ('audit', 'AUDIT_RUNS', os.path.join(args.audit, 'batch.log'))):
        lines = open(log).read().splitlines()
        starts = [l for l in lines if ' BATCH START ' in l]
        end = [l for l in lines if ' BATCH END ' in l][-1]
        waits = [l for l in lines if 'waiting: machine CPU use' in l]
        cpu = [float(re.search(r'CPU use ([\d.]+) cores', l)[1]) for l in waits]
        workers = int(re.search(r'(\d+) workers', starts[0])[1])
        t0 = datetime.strptime(starts[0][:8], '%H:%M:%S')
        t1 = datetime.strptime(end[:8], '%H:%M:%S')
        wall = t1 - t0
        if wall.total_seconds() <= 0:
            wall += timedelta(days=1)
        done = re.search(r'(\d+) done, (\d+) failed, (\d+) skipped', end)
        rows.append(dict(batch=name, starts=len(starts), start=starts[0][:8], end=end[:8],
                         wall_h=round(wall.total_seconds() / 3600, 2), workers=workers,
                         done=int(done[1]), failed=int(done[2]), skipped=int(done[3]), cpu_waits=len(waits),
                         highest_cpu_in_a_wait=max(cpu) if cpu else ''))
        h, rem = divmod(int(wall.total_seconds()), 3600)
        put(f'wall_{name}', wall.total_seconds(), f'{h} h {rem // 60} min', f'{arg} batch.log')
        put(f'waits_{name}', len(waits), comma(len(waits)), f'{arg} batch.log')
        put(f'workers_{name}', workers, comma(workers), f'{arg} batch.log')
        put(f'failed_{name}', int(done[2]), comma(int(done[2])), f'{arg} batch.log')
        if cpu:
            put(f'cpu_max_{name}', max(cpu), f'{max(cpu):.2f}', f'{arg} batch.log')
    write('batches.csv', list(rows[0].keys()), rows)

    # The machine (only its architecture, cores and memory; the operating system is not named), the
    # commits, hashes and sizes of the batches: from the facts file.
    put_fact('arch')
    put_fact('cores', int)
    put_fact('memory_gib', int)
    put('half_cores', int(fact('cores')) // 2, str(int(fact('cores')) // 2), 'data/facts.csv')
    for key in ('seed_dropped', 'seed_replacement', 'audit_structures', 'audit_runs', 'jobs', 'a1_runs'):
        put_fact(key, int)
    # The suite record: the structures its remake matched, and the size of the bulk it leaves out.
    for key in ('suite_remade_structures', 'suite_bulk_gb'):
        put_fact(key, int)
    for key in ('a1_median_lo_a', 'a1_median_lo_b', 'a1_max_a', 'a1_max_b'):
        put_fact(key, float)
    for key in ('a1_sha_twr_scorer.py', 'a1_sha_twr_model.py', 'a1_code_hash', 'runner_sha256',
                'suite_commit_first', 'runner_commit', 'suite_commit_a1', 'audit_jobs_sha256', 'rule_commit'):
        put_fact(key)
    return rows


# ---------------------------------------------------------------- the agreement and its proof pair

def agreement(args):
    fmt = git(args.suite_repo, 'show', 'origin/main:twr/FORMAT_TWR.md')
    src = 'twr/FORMAT_TWR.md section 8 (benchmarks main)'
    m = re.search(r'\| Same outcome class \| at least (\d+) percent \| ([\d.]+) percent \((\d+) of (\d+)\): outside',
                  fmt)
    put('agree1_line_pct', int(m[1]), m[1], src)
    put('agree1_same_pct', float(m[2]), m[2], src)
    put('agree1_same', int(m[3]), m[3], src)
    put('agree1_cases', int(m[4]), m[4], src)
    m = re.search(r'\| Median absolute error difference \| at most ([\d.]+) dB \| ([\d.]+) dB \((\d+) cases\): inside',
                  fmt)
    put('agree1_db_line', float(m[1]), m[1], src)
    put('agree1_db', float(m[2]), m[2], src)
    m = re.search(r'linear tier, the median absolute\s+error difference was ([\d.]+) dB over (\d+) cases, '
                  r'against ([\d.]+) dB over the other (\d+)', fmt)
    put('agree1_linear_db', float(m[1]), m[1], src)
    put('agree1_linear_cases', int(m[2]), m[2], src)
    put('agree1_other_db', float(m[3]), m[3], src)
    put('agree1_other_cases', int(m[4]), m[4], src)
    m = re.search(r'\| \(b\) `hf_own` / `py_given` \| (\d+) of (\d+) \((\d+) percent\): inside \| ([\d.]+) dB: inside'
                  r' \| (\d+) \| (\d+) \|', fmt)
    put('agree2_b_same', int(m[1]), m[1], src)
    put('agree2_b_db', float(m[4]), m[4], src)
    put('agree2_b_readings', int(m[6]), m[6], src)
    m = re.search(r'\| As screened `hf_own` / `py_own` \| (\d+) of (\d+) \(([\d.]+) percent\) \| ([\d.]+) dB', fmt)
    put('agree2_screened_same', int(m[1]), m[1], src)
    put('agree2_screened_pct', float(m[3]), m[3], src)
    m = re.search(r'All (\d+) runs ended', fmt)
    put('agree2_runs', int(m[1]), m[1], src)

    # The 24x12 proof pair: the same case, no noise, run by the engine and by the loop.
    case = 'frame-24x12-strong_s03__stationary_own__matrix__widened__noise0'
    rows = []
    for arm, label in (('hf_ideal', 'engine, exact model, in the proof batch'),
                       ('hf_ideal_alone', 'engine, exact model, run again on its own'),
                       ('py_mguard', 'Python loop, exact model (no budget)'),
                       ('hf_own', 'engine, its own identification, in the proof batch')):
        d = os.path.join(args.agree2, arm, 'frame-24x12-strong_s03', case)
        run = load(os.path.join(d, 'run.json'))
        timing = load(os.path.join(d, 'timing.json'))
        calls = timing.get('law_call_s') or []
        budget = timing.get('law_budget_s') or []
        over = [c for c, b in zip(calls, budget) if c is not None and b is not None and c > b]
        rows.append(dict(arm=label, ident=(run.get('identification') or {}).get('source', ''),
                         noise_rms=run['settings']['noise_rms'], law_misses=((run['settings'].get('engine_config') or {}).get('limits') or {})
                         .get('law_misses', ''),
                         detail=run['outcome'].get('detail') or '',
                         plays=run['outcome']['plays'], engine_class=run['outcome']['class'],
                         law_calls=sum(1 for c in calls if c is not None),
                         first_call_s=round(calls[0], 2) if calls and calls[0] is not None else '',
                         longest_call_s=round(max(c for c in calls if c is not None), 2),
                         calls_over_budget=len(over),
                         over_budget_s=' '.join(f'{c:.2f}' for c in over),
                         budget_s=' '.join(sorted({f'{b:g}' for b in budget if b is not None}))))
    write('proof_pair_24x12.csv', list(rows[0].keys()), rows)
    put('proof_plays_engine', rows[0]['plays'], comma(rows[0]['plays']), 'data/proof_pair_24x12.csv')
    put('proof_plays_alone', rows[1]['plays'], comma(rows[1]['plays']), 'data/proof_pair_24x12.csv')
    put('proof_plays_loop', rows[2]['plays'], comma(rows[2]['plays']), 'data/proof_pair_24x12.csv')
    put('proof_over_engine', rows[0]['calls_over_budget'], comma(rows[0]['calls_over_budget']), 'data/proof_pair_24x12.csv')
    put('proof_over_alone', rows[1]['calls_over_budget'], comma(rows[1]['calls_over_budget']), 'data/proof_pair_24x12.csv')
    put('proof_longest_engine', rows[0]['longest_call_s'], f'{rows[0]["longest_call_s"]:.2f}', 'data/proof_pair_24x12.csv')
    put('proof_longest_alone', rows[1]['longest_call_s'], f'{rows[1]["longest_call_s"]:.2f}', 'data/proof_pair_24x12.csv')
    put('proof_longest_loop', rows[2]['longest_call_s'], f'{rows[2]["longest_call_s"]:.2f}', 'data/proof_pair_24x12.csv')
    put('proof_plays_own', rows[3]['plays'], comma(rows[3]['plays']), 'data/proof_pair_24x12.csv')
    put('proof_over_own', rows[3]['calls_over_budget'], comma(rows[3]['calls_over_budget']), 'data/proof_pair_24x12.csv')
    put('proof_law_misses', rows[3]['law_misses'], str(rows[3]['law_misses']), 'data/proof_pair_24x12.csv')
    m = re.search(r'took ([\d.]+) ms, over its ([\d.]+) ms budget', rows[3]['detail'])
    put('proof_own_last_ms', float(m[1]), m[1], 'data/proof_pair_24x12.csv')
    put('proof_own_budget_ms', float(m[2]), m[2], 'data/proof_pair_24x12.csv')
    put('proof_own_first_s', rows[3]['first_call_s'], f'{rows[3]["first_call_s"]:.2f}', 'data/proof_pair_24x12.csv')
    assert all(r['noise_rms'] == 0.0 for r in rows), 'the proof case has no noise'
    for i, arm in ((0, 'engine'), (1, 'alone'), (3, 'own')):
        for j, v in enumerate(rows[i]['over_budget_s'].split()):
            put(f'proof_over_{arm}_{j + 1}_s', float(v), v, 'data/proof_pair_24x12.csv')
    put('budget_s', 4.0, '4', 'data/proof_pair_24x12.csv')
    put('budget_first_s', 16.0, '16', 'data/proof_pair_24x12.csv')
    return rows


# ---------------------------------------------------------------- the audit's runs

def audit(args):
    with open(args.audit_readings, newline='') as f:
        rows = list(csv.DictReader(f))
    src = 'AUDIT_READINGS_CSV'
    put('audit_runs_read', len(rows), comma(len(rows)), src)
    seeds = sorted({int(r['seed']) for r in rows})
    put('audit_seeds_n', len(seeds), comma(len(seeds)), src)
    cls = collections.Counter(r['outcome'] for r in rows)
    for k, v in cls.items():
        put(f'audit_engine_{k}', v, comma(v), src)
    e10 = sum(1 for r in rows if r['ends'] in ('1', '1.0'))
    put('audit_ends10', e10, comma(e10), src)
    put('audit_ends10_pct', e10 / len(rows), pct(e10, len(rows)), src)
    sf = [r for r in rows if r['outcome'] == 'station_fault']
    late = [r for r in sf if r['end_guard'] == 'station']
    put('audit_station_fault', len(sf), comma(len(sf)), src)
    put('audit_late', len(late), comma(len(late)), src)
    put('audit_hold', len(sf) - len(late), comma(len(sf) - len(late)), src)
    print('audit seeds', seeds)


def agreement_history():
    """The agreements' first readings, from the facts file: the first agreement's first 60 cases, and the
    second agreement's first reading of comparison (b) before the two loop fixes."""
    put_fact('agree1_first60_same', int)
    put_fact('agree1_first60_cases', int)
    put_fact('agree1_first60_pct', float)
    put_fact('agree1_first60_db', float)
    for key, kind in (('agree2_first_same', int), ('agree2_first_pct', float), ('agree2_first_db', float),
                      ('agree2_first_readings', int), ('agree2_first_both', int), ('agree2_fixes', int),
                      ('agree2_fix_commits', str)):
        put_fact(key, kind)


def rung_share():
    """The follow-up split analysis's classes of the exposure and ends claims that do not hold, by the
    rung each run reached, and the nine 12x12 linear Field exposure levels, from the facts file."""
    src = 'data/facts.csv'
    put_fact('rs_claims', int)
    for c in 'abc':
        put_fact(f'rs_class_{c}', int)
    for reading in ('exposure_3db', 'exposure_db', 'ends_10pct', 'ends_5pct'):
        for c in 'abc':
            put_fact(f'rs_{reading}_{c}', int)
    a = int(fact('rs_exposure_3db_a')) + int(fact('rs_exposure_db_a'))
    put('rs_a_exposure', a, str(a), src)
    a = int(fact('rs_ends_10pct_a')) + int(fact('rs_ends_5pct_a'))
    put('rs_a_ends', a, str(a), src)
    nine = fact('rs_nine_claims').split()
    put('rs_nine', len(nine), str(len(nine)), src)
    zero = int(fact('rs_c_zero_db'))
    put('rs_c_zero_db', zero, str(zero), src)
    put('rs_c_below', int(fact('rs_class_c')) - zero, str(int(fact('rs_class_c')) - zero), src)
    st = sorted(int(fact(f'rs_nine_{cid}_study_full')) for cid in nine)
    au = sorted({int(fact(f'rs_nine_{cid}_audit_full')) for cid in nine})
    put('rs_nine_study_lo', st[0], str(st[0]), src)
    put('rs_nine_study_hi', st[-1], str(st[-1]), src)
    of = fact(f'rs_nine_{nine[0]}_study_of')
    put('rs_nine_study_of', int(of), of, src)
    assert len(au) == 1, au
    put('rs_nine_audit', au[0], str(au[0]), src)
    of = fact(f'rs_nine_{nine[0]}_audit_of')
    put('rs_nine_audit_of', int(of), of, src)


# The runner's folder in the Hertzforge repository, and the commit of main the article compares it with.
RUNNER = 'crates/sds-control/examples/mtwr_run'
MAIN_COMMIT = '5f78e193'


def runner_crates(repo, commit):
    """The local crates of the runner at the commit it was built from: every Hertzforge crate its source
    names, and their path dependencies (normal and build, not dev), read from each Cargo.toml with git
    show. The runner's host crate, sds-control, is not among them; only the runner's own folder of it is
    compared."""
    main = git(repo, 'show', f'{commit}:{RUNNER}/main.rs')
    todo = sorted({'hertzforge-' + m.replace('_', '-') for m in re.findall(r'\bhertzforge_(\w+?)::', main)}
                  | {'hertzforge-' + m.replace('_', '-') for m in re.findall(r'\buse hertzforge_(\w+)', main)})
    seen = set()
    while todo:
        crate = todo.pop()
        if crate in seen:
            continue
        seen.add(crate)
        section = None
        for line in git(repo, 'show', f'{commit}:crates/{crate}/Cargo.toml').splitlines():
            m = re.match(r'^\[(.*)\]', line)
            if m:
                section = m[1]
                continue
            if section and section.endswith('dependencies') and 'dev-dependencies' not in section:
                p = re.search(r'path\s*=\s*"\.\./([^"]+)"', line)
                if p:
                    todo.append(p[1])
    return sorted(seen)


def closure_diff(repo):
    """The files changed in the runner's folder and its local crates from the commit the runs were built
    from (the facts file's runner_commit) to main at 5f78e193, by read-only git: how many, and that no
    MIMO TWR law crate is among them."""
    src = f'HERTZFORGE_REPO git diff {fact("runner_commit")[:8]} {MAIN_COMMIT}'
    run = fact('runner_commit')
    crates = runner_crates(repo, run)
    assert {'hertzforge-mimo-twr-laws', 'hertzforge-mimo-twr-law-math'} <= set(crates), crates
    listed = git(repo, 'diff', '--name-only', run, MAIN_COMMIT, '--', RUNNER,
                 *[f'crates/{c}' for c in crates]).splitlines()
    assert not any('mimo-twr-law' in l for l in listed), 'a MIMO TWR law crate changed'
    assert any('hertzforge-mimo-twr/' in l for l in listed) and any('mtwr_run' in l for l in listed)
    put('closure_files_changed', len(listed), str(len(listed)), src)


# ---------------------------------------------------------------- the default-guard and repeat sets

OUTCOMES = ['completed', 'not_passed', 'rung_not_left', 'diverged', 'law_fault', 'tripped_envelope',
            'tripped_alignment', 'held']
ENDED_BY = {'hold:out_of_reach': 'out_of_reach', '': ''}


def fmt(x, places):
    """A value as printed, with -0.00 written 0.00."""
    s = f'{x:.{places}f}'
    return s[1:] if re.fullmatch(r'-0\.0*', s) else s


def outcome_of(cls, ended_by):
    return f'{cls}_{ended_by}' if cls == 'tripped' else cls


def sets(path):
    """The default-guard set (every job of the 6 x 12 and 6 x 6 systems at seeds 0, 1, 110 and 111, at
    the engine's default guards, each paired with its run of record) and the repeat set (every job of
    four structures, three more noise seeds each), read from the independent auditor's tables of them
    (pairs.csv, repeats.csv and readings.csv, read only). Writes data/sets_pairs.csv and
    data/sets_repeats.csv with no column that names a law, and every number Section 7.4 states, computed
    from those two files."""
    with open(os.path.join(path, 'pairs.csv'), newline='') as f:
        pairs = list(csv.DictReader(f))
    with open(os.path.join(path, 'readings.csv'), newline='') as f:
        readings = {r['case_id']: r for r in csv.DictReader(f)}
    with open(os.path.join(path, 'repeats.csv'), newline='') as f:
        repeats = list(csv.DictReader(f))
    side_name = {'study': 'study', 'audit': 'held_back'}
    rows = []
    for p in pairs:
        d = readings[p['default_case_id']]
        w = readings[p['default_case_id'][:-len('__default')] + '__widened']
        assert d['guard_setting'] == 'default' and w['guard_setting'] == 'widened'
        assert d['outcome'] == p['d_outcome'] and w['outcome'] == p['w_outcome']
        frame, kind, seed = kind_of(p['problem'])
        assert frame == p['frame'] and kind == p['tier']
        rows.append(dict(
            side=side_name[p['side']], structure=p['problem'], frame=frame, tier=kind, seed=seed,
            record=p['kind'], ref=p['ref'],
            widened_outcome=p['w_outcome'], widened_ended_by=ENDED_BY.get(p['w_ended_by'], p['w_ended_by']),
            default_outcome=p['d_outcome'], default_ended_by=ENDED_BY.get(p['d_ended_by'], p['d_ended_by']),
            widened_plays=w['plays_total'], default_plays=d['plays_total'],
            widened_ends10=p['w_ends_inside'], default_ends10=p['d_ends_inside'],
            widened_note=w['ends_note'], default_note=d['ends_note'],
            widened_err_db=p['w_err_db'], default_err_db=p['d_err_db'], diff_err_db=p['diff_err_db'],
            widened_exp_db=p['w_exp_db'], default_exp_db=p['d_exp_db'], diff_exp_db=p['diff_exp_db'],
            widened_top_rung_db=p['w_top_rung_db'], default_top_rung_db=p['d_top_rung_db'],
            widened_plays_scored=p['w_plays_scored'], default_plays_scored=p['d_plays_scored']))
    write('sets_pairs.csv', list(rows[0].keys()), rows)
    reps = []
    for r in repeats:
        problem, kind_ref, _law, guard = r['job'].split('__')
        record, ref = kind_ref.rsplit('_', 1)
        frame, kind, seed = kind_of(problem)
        assert guard == 'widened'
        reps.append(dict(side=side_name[r['side']], structure=problem, frame=frame, tier=kind, seed=seed,
                         record=record, ref=ref, noise_seeds=r['seeds'], outcomes=r['outcomes'],
                         ends10=r['ends_inside'], err_db=r['err_db'], exp_db=r['exp_db'],
                         plays_scored=r['plays_scored'], top_rung_db=r['top_rung_db'],
                         same_ending=r['same_ending'], span_err_db=r['span_err_db'],
                         span_exp_db=r['span_exp_db'], span_plays=r['span_plays'],
                         span_top_rung_db=r['span_top_rung_db']))
    write('sets_repeats.csv', list(reps[0].keys()), reps)

    # From here on, only the two released files' rows.
    src = 'data/sets_pairs.csv'
    n = len(rows)
    put('sets_pairs', n, comma(n), src)
    put('sets_default_runs_side', n // 2, comma(n // 2), src)
    for s in ('study', 'held_back'):
        assert sum(r['side'] == s for r in rows) == n // 2
    structs = {r['structure'] for r in rows}
    put('sets_default_structures', len(structs), comma(len(structs)), src)
    put('sets_default_frames', len({r['frame'] for r in rows}), str(len({r['frame'] for r in rows})), src)
    assert {r['frame'] for r in rows} == {'12x6', '6x6'}
    assert {r['seed'] for r in rows} == {0, 1, 110, 111}
    # Each default case differs from its run of record only in the guard (checked by the auditor);
    # here: the same structure, record and reference on both sides of every row, by construction.
    same = sum(r['widened_outcome'] == r['default_outcome'] for r in rows)
    put('sets_same_class', same, comma(same), src)
    oc = collections.Counter(outcome_of(r['default_outcome'], r['default_ended_by']) for r in rows)
    for k in OUTCOMES:
        put(f'sets_default_{k}', oc[k], comma(oc[k]), src)
    ladder = oc['completed'] + oc['not_passed'] + oc['rung_not_left']
    put('sets_default_on_ladder', ladder, comma(ladder), src)
    assert sum(oc.values()) == n
    wc = collections.Counter(r['widened_outcome'] for r in rows)
    put('sets_widened_law_fault', wc['law_fault'], comma(wc['law_fault']), src)
    lf = [r for r in rows if r['default_outcome'] == 'law_fault']
    assert all(r['default_ended_by'] == 'first_drive_bound' for r in lf)
    assert all(r['widened_ended_by'] == 'first_drive_bound' for r in rows if r['widened_outcome'] == 'law_fault')
    env = collections.Counter(r['default_top_rung_db'] for r in rows if r['default_outcome'] == 'tripped'
                              and r['default_ended_by'] == 'envelope')
    put('sets_envelope_at_12', env['-12.0'], comma(env['-12.0']), src)
    # The held runs: what the run file records, and where they fall.
    held = [r for r in rows if r['default_outcome'] == 'held']
    assert all(r['default_plays'] == '0' for r in held)
    assert all(r['ref'] == 'own' for r in held)
    put('sets_held_plays', 0, '0', src)
    groups = collections.Counter((r['structure'], r['record'], r['ref']) for r in held)
    jobs_per = collections.Counter((r['structure'], r['record'], r['ref']) for r in rows)
    assert all(v == jobs_per[k] for k, v in groups.items())  # every law of the group holds
    put('sets_held_groups', len(groups), comma(len(groups)), src)
    per = set(groups.values())
    assert len(per) == 1
    put('sets_held_runs_per_group', per.pop(), str(next(iter(set(groups.values())))), src)
    hw = collections.Counter(r['widened_outcome'] for r in held)
    put('sets_held_widened_completed', hw['completed'], comma(hw['completed']), src)
    # The card's ends.
    ends = lambda sel, who: sum(r[f'{who}_ends10'] == '1' for r in sel)
    put('sets_ends_widened', ends(rows, 'widened'), comma(ends(rows, 'widened')), src)
    put('sets_ends_default', ends(rows, 'default'), comma(ends(rows, 'default')), src)
    for s in ('study', 'held_back'):
        sel = [r for r in rows if r['side'] == s]
        put(f'sets_ends_widened_{s}', ends(sel, 'widened'), comma(ends(sel, 'widened')), src)
        put(f'sets_ends_default_{s}', ends(sel, 'default'), comma(ends(sel, 'default')), src)
    for t in ('linear', 'realistic', 'strong'):
        sel = [r for r in rows if r['tier'] == t]
        put(f'sets_ends_widened_{t}', ends(sel, 'widened'), comma(ends(sel, 'widened')), src)
        put(f'sets_ends_default_{t}', ends(sel, 'default'), comma(ends(sel, 'default')), src)
    lost = [r for r in rows if r['widened_ends10'] == '1' and r['default_ends10'] == '0']
    gained = [r for r in rows if r['widened_ends10'] == '0' and r['default_ends10'] == '1']
    put('sets_ends_lost', len(lost), comma(len(lost)), src)
    put('sets_ends_gained', len(gained), comma(len(gained)), src)
    lc = collections.Counter(r['default_outcome'] for r in lost)
    assert set(lc) <= {'held', 'tripped'}
    put('sets_ends_lost_held', lc['held'], comma(lc['held']), src)
    put('sets_ends_lost_tripped', lc['tripped'], comma(lc['tripped']), src)
    # The top rung; a run that completed no rung counts as below every rung.
    def rung(x):
        return -math.inf if x == '' else float(x)
    cmp = collections.Counter(np.sign(rung(r['default_top_rung_db']) - rung(r['widened_top_rung_db']))
                              if rung(r['default_top_rung_db']) != rung(r['widened_top_rung_db']) else 0
                              for r in rows)
    put('sets_rung_lower', cmp[-1], comma(cmp[-1]), src)
    put('sets_rung_same', cmp[0], comma(cmp[0]), src)
    put('sets_rung_higher', cmp[1], comma(cmp[1]), src)
    for who in ('widened', 'default'):
        z = sum(r[f'{who}_top_rung_db'] == '0.0' for r in rows)
        none = sum(r[f'{who}_top_rung_db'] == '' for r in rows)
        put(f'sets_full_level_{who}', z, comma(z), src)
        put(f'sets_no_rung_{who}', none, comma(none), src)
    cut = [r for r in rows if r['default_note'] == 'no full-level play with readings']
    assert all(r['default_outcome'] == 'tripped' and r['default_ended_by'] == 'envelope' for r in cut)
    put('sets_cut_short', len(cut), comma(len(cut)), src)
    # Error and exposure, only where both runs carry the value.
    for reading, key in (('err', 'error'), ('exp', 'exposure')):
        sel = [r for r in rows if r[f'diff_{reading}_db'] != '']
        assert all(r[f'widened_{reading}_db'] != '' and r[f'default_{reading}_db'] != '' for r in sel)
        assert len(sel) == sum(r[f'widened_{reading}_db'] != '' and r[f'default_{reading}_db'] != ''
                               for r in rows)
        d = [float(r[f'diff_{reading}_db']) for r in sel]
        put(f'sets_{key}_pairs', len(sel), comma(len(sel)), src)
        within = sum(abs(x) <= 0.2 for x in d)
        lower = sum(x < -0.2 for x in d)
        higher = sum(x > 0.2 for x in d)
        put(f'sets_{key}_within', within, comma(within), src)
        put(f'sets_{key}_lower', lower, comma(lower), src)
        put(f'sets_{key}_higher', higher, comma(higher), src)
        put(f'sets_{key}_beyond', lower + higher, comma(lower + higher), src)
        if key == 'exposure':
            extra = [r for r in sel if r['diff_err_db'] == '']
            assert not [r for r in rows if r['diff_err_db'] != '' and r['diff_exp_db'] == '']
            assert all(r['default_outcome'] == 'tripped' and r['default_ended_by'] == 'envelope'
                       and r['default_err_db'] == '' and r['widened_err_db'] != '' for r in extra)
            put('sets_exposure_no_error', len(extra), comma(len(extra)), src)
        samerung = sum(r['widened_top_rung_db'] == r['default_top_rung_db'] for r in sel)
        put(f'sets_{key}_same_rung', samerung, comma(samerung), src)
        if key == 'error':
            beyond = [r for r in sel if abs(float(r['diff_err_db'])) > 0.2]
            assert {(r['side'], r['tier']) for r in beyond} == {('study', 'realistic')}
        for t in ('linear', 'realistic', 'strong'):
            st = [float(r[f'diff_{reading}_db']) for r in sel if r['tier'] == t]
            put(f'sets_{key}_pairs_{t}', len(st), comma(len(st)), src)
            if key == 'exposure' and t == 'strong':
                med = float(np.median(st))
                q25, q75 = np.percentile(st, [25, 75])
                put('sets_exposure_strong_median_lower', -med, fmt(-med, 2), src)
                put('sets_exposure_strong_q25', q25, fmt(q25, 2), src)
                put('sets_exposure_strong_q75', q75, fmt(q75, 2), src)
                lo = [r for r in sel if r['tier'] == 'strong' and float(r['diff_exp_db']) < -0.2]
                put('sets_exposure_strong_lower', len(lo), comma(len(lo)), src)
                put('sets_exposure_strong_within', sum(abs(x) <= 0.2 for x in st),
                    comma(sum(abs(x) <= 0.2 for x in st)), src)
                assert all(r['default_outcome'] == 'tripped' and r['default_ended_by'] == 'envelope' for r in lo)
                assert all(r['ref'] == 'field' and r['frame'] == '12x6' for r in lo)
                rl = sum(rung(r['default_top_rung_db']) < rung(r['widened_top_rung_db']) for r in lo)
                put('sets_exposure_strong_lower_rung', rl, comma(rl), src)
    # How the runs end, widened against default, by tier (the table).
    for t in ('linear', 'realistic', 'strong', 'all'):
        sel = [r for r in rows if t == 'all' or r['tier'] == t]
        put(f'sets_table_runs_{t}', len(sel), comma(len(sel)), src)
        for who in ('widened', 'default'):
            c = collections.Counter(outcome_of(r[f'{who}_outcome'], r[f'{who}_ended_by']) for r in sel)
            assert set(c) <= set(OUTCOMES), set(c)
            for k in OUTCOMES:
                put(f'sets_table_{t}_{who}_{k}', c[k], comma(c[k]), src)
            ins = ends(sel, who)
            put(f'sets_table_{t}_{who}_inside', ins, comma(ins), src)

    # The repeats.
    src = 'data/sets_repeats.csv'
    put('sets_repeat_jobs_side', len(reps) // 2, comma(len(reps) // 2), src)
    put('sets_repeat_jobs', len(reps), comma(len(reps)), src)
    put('sets_repeat_runs', 3 * len(reps), comma(3 * len(reps)), src)
    put('sets_runs_all', n + 3 * len(reps), comma(n + 3 * len(reps)), src)
    put('sets_repeat_structures', len({r['structure'] for r in reps}),
        comma(len({r['structure'] for r in reps})), src)
    assert all(len(r['noise_seeds'].split()) == 4 and r['noise_seeds'].split()[0] == '11' for r in reps)
    for s in ('study', 'held_back'):
        sel = [r for r in reps if r['side'] == s]
        same = sum(r['same_ending'] == '1' for r in sel)
        put(f'sets_repeat_same_{s}', same, comma(same), src)
        counted = [r for r in sel if r['span_err_db'] != '']
        assert len(counted) == sum(r['span_exp_db'] != '' for r in sel)
        put(f'sets_repeat_counted_{s}', len(counted), comma(len(counted)), src)
        for col, key, thr, places in (('span_err_db', 'error', 0.2, 3), ('span_exp_db', 'exposure', 0.2, 3)):
            v = [float(r[col]) for r in sel if r[col] != '']
            put(f'sets_repeat_{key}_median_{s}', float(np.median(v)), fmt(float(np.median(v)), places), src)
            put(f'sets_repeat_{key}_largest_{s}', max(v), fmt(max(v), 2), src)
            put(f'sets_repeat_{key}_over_{s}', sum(x > thr for x in v), comma(sum(x > thr for x in v)), src)
        empty = [r for r in sel if r['span_err_db'] == '']
        assert all(set(r['outcomes'].split()) == {'law_fault/first_drive_bound'} for r in empty)
        put(f'sets_repeat_law_fault_jobs_{s}', len(empty), comma(len(empty)), src)
        sp = max(float(r['span_plays']) for r in sel)
        put(f'sets_repeat_plays_span_{s}', sp, fmt(sp, 0), src)
    changed = [r for r in reps if r['same_ending'] == '0']
    assert all(set(r['ends10'].split()) == {'0'} and set(r['plays_scored'].split()) == {'40'} for r in changed)
    put('sets_repeat_changed', len(changed), comma(len(changed)), src)
    assert all(len(set(r['ends10'].split())) == 1 for r in reps)
    rung_moved = [r for r in reps if r['span_top_rung_db'] not in ('', '0.0')]
    assert len(rung_moved) == 1
    r = rung_moved[0]
    put('sets_repeat_rung_moved', 1, '1', src)
    put('sets_repeat_rung_moved_error_span', float(r['span_err_db']), fmt(float(r['span_err_db']), 2), src)
    tops = collections.Counter(r['top_rung_db'].split())
    assert tops == {'-6.0': 2, '0.0': 2}, tops
    over = [r for r in reps if (r['span_err_db'] != '' and float(r['span_err_db']) > 0.2)
            or (r['span_exp_db'] != '' and float(r['span_exp_db']) > 0.2)]
    put('sets_repeat_over_any', len(over), comma(len(over)), src)
    on66 = sum(r['frame'] == '6x6' and r['tier'] == 'realistic' for r in over)
    put('sets_repeat_over_6x6_realistic', on66, comma(on66), src)


# The engine settings that differ between the two guard settings, as the run files record them.
GUARD_SETTINGS = ['limits.max_peak_rise_db', 'limits.max_line_rise_db', 'limits.first_drive_ratio',
                  'tolerances.envelope_abort_frac', 'tolerances.envelope_points_out', 'limits.divergence_plays',
                  'identification.max_drive_vrms', 'limits.unseen_share_alarm_pct',
                  'limits.unseen_share_stop_pct', 'limits.unseen_peak_alarm_pct', 'limits.unseen_peak_stop_pct']


def flat_settings(engine_config):
    out = {}
    # The prediction block is left out: its judge_reachable follows the reference kind, not the guard.
    for block in ('identification', 'limits', 'tolerances', 'ladder', 'conditioning'):
        for k, v in engine_config[block].items():
            out[f'{block}.{k}'] = json.dumps(v, sort_keys=True)
    return out


def guard_settings(args):
    """Every default-guard run of the sets and its run of record at the widened guards (the study's, the
    linear tier from Amendment 1, and the audit's): read each run file's engine settings (run.json,
    settings.engine_config; read only), check that each guard setting has one set of values, and record
    the settings that differ. The drive ceilings are not in the run file; they are the format's."""
    src = 'run.json engine_config'
    with open(os.path.join(args.sets_audit, 'pairs.csv'), newline='') as f:
        pairs = list(csv.DictReader(f))
    sets_runs = args.sets_runs
    seen = {'default': set(), 'widened': set()}
    values = {'default': None, 'widened': None}
    n = 0
    for p in pairs:
        case = p['default_case_id']
        wcase = case[:-len('__default')] + '__widened'
        dset = 'study_defaults' if p['side'] == 'study' else 'audit_defaults'
        if p['side'] == 'audit':
            wroot = args.audit
        else:
            wroot = args.a1 if p['tier'] == 'linear' else args.study
        for guard, path in (('default', os.path.join(sets_runs, dset, p['problem'], case, 'run.json')),
                            ('widened', os.path.join(wroot, p['problem'], wcase, 'run.json'))):
            run = load(path)
            assert run['settings']['guard'] == guard, path
            flat = flat_settings(run['settings']['engine_config'])
            seen[guard].add(json.dumps(flat, sort_keys=True))
            values[guard] = flat
            n += 1
    assert len(seen['default']) == 1 and len(seen['widened']) == 1, {k: len(v) for k, v in seen.items()}
    d, w = values['default'], values['widened']
    differ = sorted(k for k in set(d) | set(w) if d.get(k) != w.get(k))
    assert differ == sorted(GUARD_SETTINGS), differ
    put('guard_runs_checked', n, comma(n), src)
    put('guard_settings_differ', len(differ), str(len(differ)), src)
    unlisted = GUARD_SETTINGS[6:]
    put('guard_settings_unlisted', len(unlisted), str(len(unlisted)), src)
    for k in GUARD_SETTINGS:
        for guard, v in (('default', d), ('widened', w)):
            x = json.loads(v[k])
            text = 'none' if x is None else (f'{x:g}' if isinstance(x, (int, float)) else str(x))
            put(f'guard_{guard}_{k.split(".")[1]}', x, text, src)
    # As printed: the identification's largest drive with one decimal at default.
    NUMBERS[[m['key'] for m in NUMBERS].index('guard_default_max_drive_vrms')]['text'] = \
        f"{json.loads(d['identification.max_drive_vrms']):.1f}"


ARGS = [('claims', 'CLAIMS_JSON', "the study's claims file"),
        ('verdicts', 'VERDICTS_CSV', "the independent auditor's verdicts"),
        ('audit-readings', 'AUDIT_READINGS_CSV', "the auditor's readings of the audit runs"),
        ('study-readings', 'STUDY_READINGS_CSV', "the study's readings file"),
        ('study', 'STUDY_RUNS', "the study's run folders"),
        ('a1', 'A1_RUNS', "Amendment 1's run folders (the linear tier)"),
        ('audit', 'AUDIT_RUNS', "the audit's run folders"),
        ('agree2', 'AGREE2_PROOF_RUNS', "the second agreement's proof runs"),
        ('sets-audit', 'SETS_AUDIT', "the auditor's tables of the sets (pairs, readings, repeats)"),
        ('sets-runs', 'SETS_RUNS', "the sets' run folders"),
        ('suite-repo', 'SUITE_REPO', 'a clone of the benchmarks repository, origin/main fetched'),
        ('hertzforge-repo', 'HERTZFORGE_REPO', 'a clone of the Hertzforge repository')]


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    for a, metavar, what in ARGS:
        p.add_argument('--' + a, metavar=metavar, help=what, required=True)
    args = p.parse_args()
    for path in (args.study, args.a1, args.audit, args.agree2, args.sets_audit, args.sets_runs,
                 args.suite_repo, args.hertzforge_repo):
        assert os.path.isdir(path), path
    os.makedirs(DATA, exist_ok=True)
    read_facts()
    claims, _, _ = claims_and_verdicts(args.claims, args.verdicts)
    study_readings(args.study_readings)
    record_rows = runs(args)
    exposure_groups(record_rows, claims, args.study_readings, args.audit_readings)
    batches(args)
    agreement(args)
    audit(args)
    rung_share()
    agreement_history()
    closure_diff(args.hertzforge_repo)
    sets(args.sets_audit)
    guard_settings(args)
    path = os.path.join(DATA, 'numbers.csv')
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['key', 'value', 'text', 'source'])
        w.writeheader()
        for n in NUMBERS:
            w.writerow(dict(n, source=plain_source(n['source'])))
    with open(os.path.join(HERE, '..', 'RECORD_MAP_numbers.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['key', 'released_source', 'record_source'])
        w.writeheader()
        for n in NUMBERS:
            w.writerow(dict(key=n['key'], released_source=plain_source(n['source']),
                            record_source=n['source']))
    keys = [n['key'] for n in NUMBERS]
    dup = [k for k, c in collections.Counter(keys).items() if c > 1]
    print('wrote numbers.csv', len(NUMBERS), 'rows; repeated keys:', dup or 'none')


if __name__ == '__main__':
    main()
