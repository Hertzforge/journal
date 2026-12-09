"""Every number of the MIMO TWR laws results article, read from the study's and the audit's existing files.

    python laws_results.py --claims CLAIMS_JSON --verdicts VERDICTS_CSV --readings READINGS_CSV \
        --audit-readings AUDIT_READINGS_CSV --study-runs STUDY_RUNS \
        --linear-rerun-runs LINEAR_RERUN_RUNS --audit-runs AUDIT_RUNS \
        --screen-verdicts SCREEN_VERDICT_JSON --screen-outcomes SCREEN_OUTCOMES_CSV \
        --primer-numbers PRIMER_NUMBERS_CSV --sets-pairs SETS_PAIRS_CSV --sets-repeats SETS_REPEATS_CSV

It runs nothing and generates nothing. It reads the claims file (the rule's claims on the study), the
independent auditor's verdicts and its readings of the held-back runs, the study's readings file, the
scorecard of every run of record and of every held-back run (card.json, for the rung each run reached
and the engine's own outcome class) and each run's law block (run.json, for the parameters the law was
given), the screen's verdict and outcome tables, the laws primer article's released data/numbers.csv
(the shipped defaults, read there from the code at main), the sets audit's pairs and repeat jobs (the
default-guard and repeat sets), and ../data/not_holding_follow_up.csv (the follow-up's class of each
exposure and ends claim that does not hold, released with this article). A run of the linear tier's
rerun replaces the study's run in the folder of the same name. It checks the three hashes the suite article publishes and every count the auditor's summary
gives, and stops on any difference. It writes the files in ../data and ../data/numbers.csv, which holds
every number the article states, with its source. Only the laws paper's 5,072 claims are used; the 83
effects of the structure belong to the suite article. NumPy only.
Copyright 2026 Kevin Cross. MIT license.
"""
import argparse
import collections
import csv
import glob
import hashlib
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
LAWS = ['matrix', 'gradient', 'paired', 'followed', 'tempered']
FRAMES = ['12x3', '12x6', '24x12', '6x6', '12x12']
KINDS = ['linear', 'realistic', 'strong', 'realistic_soft', 'realistic_hard', 'strong_soft', 'strong_hard']
TIERS = ['linear', 'realistic', 'strong']
LINES = ['ends_10pct', 'ends_5pct', 'exposure_3db', 'drive_headroom_6db']
READINGS = ['error_db', 'exposure_db', 'ends', 'plays']
VERDICTS = ['holds', 'weaker', 'does not hold']
VKEY = {'holds': 'holds', 'weaker': 'weaker', 'does not hold': 'not'}
PAIRS = [('matrix', 'gradient'), ('matrix', 'paired'), ('matrix', 'followed'), ('matrix', 'tempered'),
         ('gradient', 'paired'), ('gradient', 'followed'), ('gradient', 'tempered'),
         ('paired', 'followed'), ('paired', 'tempered'), ('followed', 'tempered')]
# Hashes published in the suite article's Data Availability; the files must be those.
SHA = {'claims': 'b5281990dfd74c620dcf89ddfaf000ff7bae3be2609bdb7bf4153abbf4209909',
       'readings': 'f759a6a2a7ed491356ad5241de10c5d1bc2f874f753f5b8ebdfdb9be4a996e80',
       'verdicts': 'aa80f164f35d3b964410888474d0d2ac3f15634b72e1c733b2c5a4fb51680eca'}
# The auditor's summary (its report's section 3), checked against what this script counts.
AUDIT_BY_PAIR = {'followed-tempered': (114, 14, 11), 'gradient-followed': (306, 53, 1),
                 'gradient-paired': (155, 45, 0), 'gradient-tempered': (268, 53, 2),
                 'matrix-followed': (98, 19, 10), 'matrix-gradient': (273, 51, 5),
                 'matrix-paired': (213, 35, 4), 'matrix-tempered': (31, 3, 8),
                 'paired-followed': (244, 43, 1), 'paired-tempered': (216, 34, 2)}
AUDIT_BY_LAW = {'followed': (416, 107, 29), 'gradient': (509, 41, 2), 'matrix': (455, 77, 20),
                'paired': (477, 69, 6), 'tempered': (443, 87, 22)}
NUMBERS = []
CITED = ['T00387', 'T00464', 'T00845', 'T00919', 'T00986', 'T01038', 'T01139', 'T01205', 'T01782', 'T01861', 'T03287']


def put(key, value, text, source):
    """One number the article may state: its key, value, the text as printed, and its source."""
    NUMBERS.append(dict(key=key, value=value, text=text, source=source))


def comma(n):
    return f'{int(n):,}'


def pct(part, whole, places=1):
    return f'{100.0 * part / whole:.{places}f}'


def dB(x, places=2):
    return f'{x:+.{places}f}'.replace('+', '') if x < 0 else f'{x:.{places}f}'


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def write(name, header, rows):
    with open(os.path.join(DATA, name), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=header, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow(r)
    print('wrote', name, len(rows), 'rows')


def fnum(x):
    if x in (None, '', 'None', 'nan'):
        return None
    return float(x)


# ---------------------------------------------------------------- the claims and the verdicts

def claims_and_verdicts(args):
    for name, path in (('claims', args.claims), ('readings', args.readings), ('verdicts', args.verdicts)):
        got = sha256(path)
        assert got == SHA[name], (name, got)
    claims = json.load(open(args.claims))['claims']
    verdicts = {r['id']: r for r in csv.DictReader(open(args.verdicts))}
    assert len(claims) == 5155 and len(verdicts) == 5155
    rows = []
    for c in claims:
        if c['paper'] != 'laws':
            continue
        v = verdicts[c['id']]
        assert v['kind'] == c['kind'] and v['law'] == c['law'] and v['side'] == c['side']
        s = c['study']
        rows.append(dict(
            id=c['id'], kind=c['kind'], frame=c['frame'], structure_kind=c['structure_kind'], record=c['record'],
            ref=c['ref'], law=c['law'], against=c.get('against', ''),
            reading_or_line=c['reading'] if c['kind'] == 'pair' else c['line'], side=c['side'],
            threshold=c.get('threshold', ''), study_n=s['n'], study_median=s['median'], study_q1=s['q1'],
            study_q3=s['q3'], audit_n=v['audit_n'], audit_median=v['audit_median'], verdict=v['verdict'],
            text=c['text']))
    head = list(rows[0].keys())
    write('claims.csv', head, rows)
    n = len(rows)
    assert n == 5072
    vc = collections.Counter(r['verdict'] for r in rows)
    put('claims.all', 5155, comma(5155), 'the claims file, counts')
    put('claims.effects', 5155 - n, comma(5155 - n), 'the claims file, counts.by_paper.suite')
    put('claims.laws', n, comma(n), 'data/claims.csv')
    for v in VERDICTS:
        put(f'claims.laws.{VKEY[v]}', vc[v], comma(vc[v]), 'data/claims.csv, verdict')
        put(f'claims.laws.{VKEY[v]}_pct', round(100 * vc[v] / n, 1), pct(vc[v], n), 'data/claims.csv, verdict')
    assert (vc['holds'], vc['weaker'], vc['does not hold']) == (4218, 731, 123)
    for kind in ('level', 'pair'):
        sel = [r for r in rows if r['kind'] == kind]
        put(f'claims.{kind}', len(sel), comma(len(sel)), 'data/claims.csv, kind')
        c = collections.Counter(r['verdict'] for r in sel)
        for v in VERDICTS:
            put(f'claims.{kind}.{VKEY[v]}', c[v], comma(c[v]), 'data/claims.csv, kind and verdict')
            put(f'claims.{kind}.{VKEY[v]}_pct', round(100 * c[v] / len(sel), 1), pct(c[v], len(sel)),
                'data/claims.csv, kind and verdict')
    # By law pair (pair claims) and by law (level claims), as the auditor's summary gives them.
    out = []
    for a, b in PAIRS:
        sel = [r for r in rows if r['kind'] == 'pair' and r['law'] == a and r['against'] == b]
        c = collections.Counter(r['verdict'] for r in sel)
        got = (c['holds'], c['weaker'], c['does not hold'])
        assert got == AUDIT_BY_PAIR[f'{a}-{b}'], (a, b, got)
        out.append(dict(group=f'{a}-{b}', kind='pair', holds=got[0], weaker=got[1], does_not_hold=got[2],
                        total=len(sel)))
        for v, k in zip(got + (len(sel),), ('holds', 'weaker', 'not', 'total')):
            put(f'bypair.{a}.{b}.{k}', v, comma(v), 'data/verdict_counts.csv')
    for law in LAWS:
        sel = [r for r in rows if r['kind'] == 'level' and r['law'] == law]
        c = collections.Counter(r['verdict'] for r in sel)
        got = (c['holds'], c['weaker'], c['does not hold'])
        assert got == AUDIT_BY_LAW[law], (law, got)
        out.append(dict(group=law, kind='level', holds=got[0], weaker=got[1], does_not_hold=got[2],
                        total=len(sel)))
        for v, k in zip(got + (len(sel),), ('holds', 'weaker', 'not', 'total')):
            put(f'bylaw.{law}.{k}', v, comma(v), 'data/verdict_counts.csv')
    for kind, key in (('pair', 'reading'), ('level', 'line')):
        for name in (READINGS if kind == 'pair' else LINES):
            sel = [r for r in rows if r['kind'] == kind and r['reading_or_line'] == name]
            c = collections.Counter(r['verdict'] for r in sel)
            out.append(dict(group=f'{kind}:{name}', kind=kind, holds=c['holds'], weaker=c['weaker'],
                            does_not_hold=c['does not hold'], total=len(sel)))
            for v in VERDICTS:
                put(f'byreading.{kind}.{name}.{VKEY[v]}', c[v], comma(c[v]), 'data/verdict_counts.csv')
            put(f'byreading.{kind}.{name}.total', len(sel), comma(len(sel)), 'data/verdict_counts.csv')
    write('verdict_counts.csv', ['group', 'kind', 'holds', 'weaker', 'does_not_hold', 'total'], out)
    # The claims the article names one by one: their study and audit medians.
    by_id = {r['id']: r for r in rows}
    for cid in CITED:
        r = by_id[cid]
        for k in ('study_median', 'study_q1', 'study_q3', 'audit_median'):
            if r[k] not in (None, ''):
                put(f'claim.{cid}.{k}', float(r[k]), f'{float(r[k]):+.3f}', 'data/claims.csv')
        put(f'claim.{cid}.study_n', int(r['study_n']), str(r['study_n']), 'data/claims.csv')
    put('cells', 138, '138', 'the claims file: 138 cells, each a level claim per law and line')
    return rows


def level_counts(rows):
    """Level claims by law, line and side, with the verdicts."""
    out = []
    for law in LAWS:
        for line in LINES:
            for side in ('inside', 'outside'):
                sel = [r for r in rows if r['kind'] == 'level' and r['law'] == law and
                       r['reading_or_line'] == line and r['side'] == side]
                c = collections.Counter(r['verdict'] for r in sel)
                out.append(dict(law=law, line=line, side=side, claims=len(sel), holds=c['holds'],
                                weaker=c['weaker'], does_not_hold=c['does not hold']))
                k = f'level.{law}.{line}.{side}'
                put(k, len(sel), comma(len(sel)), 'data/level_counts.csv')
                for v in VERDICTS:
                    put(f'{k}.{VKEY[v]}', c[v], comma(c[v]), 'data/level_counts.csv')
    write('level_counts.csv', list(out[0].keys()), out)
    # Where the held inside-10-percent cells are: by structure kind and reference.
    out = []
    for law in ('matrix', 'followed', 'tempered'):
        for kind in KINDS:
            for ref in ('own', 'field'):
                sel = [r for r in rows if r['kind'] == 'level' and r['law'] == law and r['structure_kind'] == kind
                       and r['ref'] == ref and r['reading_or_line'] == 'ends_10pct']
                ins = [r for r in sel if r['side'] == 'inside']
                c = collections.Counter(r['verdict'] for r in ins)
                out.append(dict(law=law, structure_kind=kind, ref=ref, cells=len(sel), inside=len(ins),
                                inside_holds=c['holds'], inside_weaker=c['weaker'],
                                inside_not=c['does not hold']))
                k = f'inside10.{law}.{kind}.{ref}'
                put(k + '.cells', len(sel), comma(len(sel)), 'data/level_inside10_by_kind.csv')
                put(k + '.inside', len(ins), comma(len(ins)), 'data/level_inside10_by_kind.csv')
                put(k + '.holds', c['holds'], comma(c['holds']), 'data/level_inside10_by_kind.csv')
        for ref in ('own', 'field'):
            ins = [r for r in rows if r['kind'] == 'level' and r['law'] == law and r['ref'] == ref and
                   r['reading_or_line'] == 'ends_10pct' and r['side'] == 'inside']
            c = collections.Counter(r['verdict'] for r in ins)
            put(f'inside10.{law}.{ref}', len(ins), comma(len(ins)), 'data/level_inside10_by_kind.csv')
            put(f'inside10.{law}.{ref}.holds', c['holds'], comma(c['holds']), 'data/level_inside10_by_kind.csv')
        for tier in ('strong',):
            ins = [r for r in rows if r['kind'] == 'level' and r['law'] == law and r['structure_kind'] == tier
                   and r['reading_or_line'] == 'ends_10pct' and r['side'] == 'inside']
            c = collections.Counter(r['verdict'] for r in ins)
            put(f'inside10.{law}.{tier}.all', len(ins), comma(len(ins)), 'data/level_inside10_by_kind.csv')
            put(f'inside10.{law}.{tier}.all.holds', c['holds'], comma(c['holds']),
                'data/level_inside10_by_kind.csv')
            put(f'inside10.{law}.{tier}.all.weaker', c['weaker'], comma(c['weaker']),
                'data/level_inside10_by_kind.csv')
    write('level_inside10_by_kind.csv', list(out[0].keys()), out)
    for law in ('matrix', 'followed', 'tempered'):
        sel = [r for r in rows if r['kind'] == 'level' and r['law'] == law and r['reading_or_line'] == 'ends_10pct'
               and r['side'] == 'inside' and r['verdict'] == 'holds']
        fr = collections.Counter(r['frame'] for r in sel)
        for f in FRAMES:
            put(f'inside10.{law}.frame.{f}.holds', fr[f], comma(fr[f]), 'data/claims.csv')
    # The cells on the 12 x 12 system with linear structures and Field references, which no run passes.
    for line in ('ends_10pct',):
        sel = [r for r in rows if r['kind'] == 'level' and r['frame'] == '12x12' and r['structure_kind'] == 'linear'
               and r['ref'] == 'field' and r['reading_or_line'] == line]
        put('f1212.ends10.cells', len(sel), comma(len(sel)), 'data/claims.csv')
        put('f1212.ends10.outside', sum(r['side'] == 'outside' for r in sel),
            comma(sum(r['side'] == 'outside' for r in sel)), 'data/claims.csv')


def pair_counts(rows):
    """Pair claims by law pair, reading and side, with the verdicts and the range of the held medians."""
    out = []
    for a, b in PAIRS:
        for reading in READINGS:
            for side in ('lower', 'higher'):
                sel = [r for r in rows if r['kind'] == 'pair' and r['law'] == a and r['against'] == b and
                       r['reading_or_line'] == reading and r['side'] == side]
                if not sel:
                    continue
                c = collections.Counter(r['verdict'] for r in sel)
                held = sorted(float(r['study_median']) for r in sel if r['verdict'] == 'holds')
                aud = sorted(float(r['audit_median']) for r in sel if r['verdict'] == 'holds')
                out.append(dict(law=a, against=b, reading=reading, side=side, claims=len(sel), holds=c['holds'],
                                weaker=c['weaker'], does_not_hold=c['does not hold'],
                                held_study_median_lo=round(held[0], 3) if held else '',
                                held_study_median_hi=round(held[-1], 3) if held else '',
                                held_audit_median_lo=round(aud[0], 3) if aud else '',
                                held_audit_median_hi=round(aud[-1], 3) if aud else ''))
                k = f'pair.{a}.{b}.{reading}.{side}'
                put(k, len(sel), comma(len(sel)), 'data/pair_counts.csv')
                for v in VERDICTS:
                    put(f'{k}.{VKEY[v]}', c[v], comma(c[v]), 'data/pair_counts.csv')
                if held and reading in ('error_db', 'exposure_db'):
                    put(f'{k}.held_lo', held[0], f'{held[0]:+.2f}', 'data/pair_counts.csv')
                    put(f'{k}.held_hi', held[-1], f'{held[-1]:+.2f}', 'data/pair_counts.csv')
                    put(f'{k}.held_med', float(np.median(held)), f'{float(np.median(held)):+.2f}',
                        'data/pair_counts.csv')
                    put(f'{k}.audit_lo', aud[0], f'{aud[0]:+.2f}', 'data/pair_counts.csv')
                    put(f'{k}.audit_hi', aud[-1], f'{aud[-1]:+.2f}', 'data/pair_counts.csv')
                if held and reading == 'plays':
                    put(f'{k}.held_med', float(np.median(held)), f'{float(np.median(held)):+.1f}',
                        'data/pair_counts.csv')
    write('pair_counts.csv', list(out[0].keys()), out)
    # Where the held error claims among matrix, followed and tempered fall: by structure kind and side.
    out = []
    for a, b in (('matrix', 'followed'), ('matrix', 'tempered'), ('followed', 'tempered')):
        for kind in KINDS:
            for ref in ('own', 'field'):
                for side in ('lower', 'higher'):
                    sel = [r for r in rows if r['kind'] == 'pair' and r['law'] == a and r['against'] == b and
                           r['reading_or_line'] == 'error_db' and r['structure_kind'] == kind and r['ref'] == ref
                           and r['side'] == side]
                    c = collections.Counter(r['verdict'] for r in sel)
                    out.append(dict(law=a, against=b, structure_kind=kind, ref=ref, side=side, claims=len(sel),
                                    holds=c['holds'], weaker=c['weaker'], does_not_hold=c['does not hold']))
        for side in ('lower', 'higher'):
            for group, kinds in (('linear', ['linear']), ('jointed', KINDS[1:])):
                sel = [r for r in rows if r['kind'] == 'pair' and r['law'] == a and r['against'] == b and
                       r['reading_or_line'] == 'error_db' and r['structure_kind'] in kinds and r['side'] == side]
                c = collections.Counter(r['verdict'] for r in sel)
                k = f'errorby.{a}.{b}.{side}.{group}'
                put(k, len(sel), comma(len(sel)), 'data/pair_error_by_kind.csv')
                put(k + '.holds', c['holds'], comma(c['holds']), 'data/pair_error_by_kind.csv')
                for ref in ('own', 'field'):
                    s2 = [r for r in sel if r['ref'] == ref and r['verdict'] == 'holds']
                    put(f'{k}.{ref}.holds', len(s2), comma(len(s2)), 'data/pair_error_by_kind.csv')
    write('pair_error_by_kind.csv', list(out[0].keys()), out)


# ---------------------------------------------------------------- the runs

def card_path(folder):
    """The card the auditor read. If a rescore has kept the first card beside a new one, read the first."""
    first = os.path.join(folder, 'card_b0.json')
    return first if os.path.exists(first) else os.path.join(folder, 'card.json')


def runs_of_record(args):
    """The runs of record: the study's runs, each replaced by the linear tier's rerun of the same folder
    name where there is one, then the held-back runs."""
    rerun = [os.path.dirname(c) for c in sorted(glob.glob(os.path.join(args.linear_rerun_runs, '*', '*', 'card.json')))]
    replaced = {os.path.basename(d) for d in rerun}
    assert len(replaced) == len(rerun) == 3000, len(rerun)
    folders = []
    n_replaced = 0
    for card in sorted(glob.glob(os.path.join(args.study_runs, '*', '*', 'card.json'))):
        d = os.path.dirname(card)
        if os.path.basename(d) in replaced:
            n_replaced += 1
        else:
            folders.append(('study', d))
    assert n_replaced == len(rerun), n_replaced  # every rerun replaces exactly one study run
    folders += [('study', d) for d in rerun]
    assert len(folders) == 11400, len(folders)
    folders += [('audit', os.path.dirname(c)) for c in sorted(glob.glob(os.path.join(args.audit_runs, '*', '*', 'card.json')))]
    assert len(folders) == 18300, len(folders)
    return folders


def runs(args):
    """Each run of record and each held-back run: its readings (from the readings files the claims and the
    audit used) and, from its card, the rung it reached and the engine's class; from its run file, the
    parameters its law was given."""
    readings = {}
    for phase, path, kind_col in (('study', args.readings, 'kind'), ('audit', args.audit_readings, 'structure_kind')):
        for x in csv.DictReader(open(path, newline='')):
            key = (phase, x['structure'], x['record'], x['ref'], x['law'])
            assert key not in readings
            readings[key] = dict(kind=x[kind_col], frame=x['frame'], outcome=x['outcome'],
                                 error_db=fnum(x['error_db']), exposure_db=fnum(x['exposure_db']),
                                 ends=float(x['ends']), plays=float(x['plays']))
    out = []
    params = collections.Counter()
    setup = collections.Counter()
    for phase, d in runs_of_record(args):
        card = json.load(open(card_path(d)))
        key = (phase, card['problem'], card['record_kind'], card['reference_kind'], card['law'])
        r = readings[key]
        assert card['completion']['outcome'] == r['outcome'], key
        assert float(bool(card['ends']['inside'])) == r['ends'], key
        with open(os.path.join(d, 'run.json')) as f:
            run = json.load(f)
        law, st = run['law'], run['settings']
        params[(law['id'] == card['law'], json.dumps(law.get('params'), sort_keys=True))] += 1
        setup[(phase, run['code_commit'], run['runner_sha256'], st['guard'], st['gate_pct'],
               tuple(st['ladder_db']), st['max_plays_per_rung'], st['noise_seed'], card['plays']['cap'],
               run['grid']['record_len'] / run['grid']['fs_hz'])] += 1
        top = card['completion'].get('top_rung_db')
        out.append(dict(phase=phase, problem=card['problem'], frame=r['frame'], structure_kind=r['kind'],
                        record=card['record_kind'], ref=card['reference_kind'], law=card['law'],
                        engine_class=r['outcome'], ends10=int(bool(card['ends']['inside'])),
                        ends5=int(bool(card['ends']['inside_strict'])),
                        top_rung_db='' if top is None else float(top),
                        error_db='' if r['error_db'] is None else round(r['error_db'], 4),
                        exposure_db='' if r['exposure_db'] is None else round(r['exposure_db'], 4),
                        plays_scored=int(r['plays']), plays_total=card['plays']['total']))
    assert params == collections.Counter({(True, '{}'): 18300}), params
    assert len(setup) == 2, setup  # one setup for the study, one for the audit, the same but for the phase
    (a, sa), (b, sb) = sorted(setup.items())
    assert a[1:] == b[1:] and sa + sb == 18300, setup
    commit, runner, guard, gate, ladder, per_rung, seed, cap, seconds = a[1:]
    per_structure = len(out) // len({(r['phase'], r['problem']) for r in out})
    put('setup.cases_per_structure', per_structure, str(per_structure), 'data/runs.csv: runs a structure')
    src = 'run.json and card.json of every run of record and held-back run'
    put('setup.record_s', seconds, f'{seconds:g}', src + ': grid.record_len / grid.fs_hz')
    put('setup.commit', commit, commit, src + ': code_commit')
    put('setup.runner_sha256', runner, runner, src + ': runner_sha256')
    put('setup.gate_pct', gate, f'{gate:g}', src + ': settings.gate_pct')
    for i, rung in enumerate(ladder):
        put(f'setup.rung{i}', rung, f'{rung:g}', src + ': settings.ladder_db')
    put('setup.per_rung', per_rung, str(per_rung), src + ': settings.max_plays_per_rung')
    put('setup.noise_seed', seed, str(seed), src + ': settings.noise_seed')
    put('setup.cap', cap, str(cap), src + ': card plays.cap')
    assert guard == 'widened'
    put('runs.params_empty', 18300, comma(18300), 'run.json of every run of record and held-back run: law.params is {}')
    write('runs.csv', list(out[0].keys()), out)
    return out


def median(v):
    return float(np.median(v)) if v else None


def groups(sel):
    """The ruling for every exposure result: the share of runs that reached 0 dB and each group's median."""
    full = [r for r in sel if r['top_rung_db'] == 0.0]
    below = [r for r in sel if r['top_rung_db'] != '' and r['top_rung_db'] < 0.0]
    none = [r for r in sel if r['top_rung_db'] == '']
    m0 = median([r['exposure_db'] for r in full if r['exposure_db'] != ''])
    mb = median([r['exposure_db'] for r in below if r['exposure_db'] != ''])
    allx = median([r['exposure_db'] for r in sel if r['exposure_db'] != ''])
    return dict(runs=len(sel), reached_0db=len(full), below_0db=len(below), no_play=len(none),
                share_0db_pct=round(100.0 * len(full) / len(sel), 1) if sel else '',
                median_all=round(allx, 2) if allx is not None else '',
                median_0db=round(m0, 2) if m0 is not None else '',
                median_below=round(mb, 2) if mb is not None else '')


def put_groups(k, g, source):
    put(k + '.runs', g['runs'], comma(g['runs']), source)
    put(k + '.full', g['reached_0db'], comma(g['reached_0db']), source)
    put(k + '.share', g['share_0db_pct'], f"{g['share_0db_pct']:.1f}", source)
    for m in ('median_all', 'median_0db', 'median_below'):
        if g[m] != '':
            put(f'{k}.{m}', g[m], f'{g[m]:.2f}', source)


def run_tables(out):
    study = [r for r in out if r['phase'] == 'study']
    audit = [r for r in out if r['phase'] == 'audit']
    put('runs.study', len(study), comma(len(study)), 'data/runs.csv')
    put('runs.audit', len(audit), comma(len(audit)), 'data/runs.csv')
    put('runs.study.per_law', len(study) // 5, comma(len(study) // 5), 'data/runs.csv')
    put('runs.audit.per_law', len(audit) // 5, comma(len(audit) // 5), 'data/runs.csv')
    put('structures.study', len({r['problem'] for r in study}), comma(len({r['problem'] for r in study})), 'data/runs.csv')
    put('structures.audit', len({r['problem'] for r in audit}), comma(len({r['problem'] for r in audit})), 'data/runs.csv')
    for phase, sel0 in (('study', study), ('audit', audit)):
        per = collections.Counter()
        for r in sel0:
            per[(r['frame'], r['structure_kind'])] += 1
        put(f'problems.{phase}', len(per), comma(len(per)), 'data/runs.csv')
        for tag, kinds in (('base', TIERS), ('variant', KINDS[3:])):
            sizes = {n // 30 for (f, k), n in per.items() if k in kinds}  # 30 runs a structure: 3 x 2 x 5
            assert len(sizes) == 1, (phase, tag, sizes)
            put(f'cell.{phase}.{tag}', sizes.pop(), str(next(iter({n // 30 for (f, k), n in per.items() if k in kinds}))),
                'data/runs.csv: structures a problem')
    # Ends: the card's reading, the benchmark's judgment.
    ends = []
    for phase, sel0 in (('study', study), ('audit', audit)):
        for law in LAWS:
            for ref in ('all', 'own', 'field'):
                for kind in ['all'] + KINDS:
                    sel = [r for r in sel0 if r['law'] == law and (ref == 'all' or r['ref'] == ref) and
                           (kind == 'all' or r['structure_kind'] == kind)]
                    n10, n5 = sum(r['ends10'] for r in sel), sum(r['ends5'] for r in sel)
                    ends.append(dict(phase=phase, law=law, ref=ref, structure_kind=kind, runs=len(sel),
                                     inside_10pct=n10, inside_5pct=n5, share_10pct=round(100 * n10 / len(sel), 1)))
                    k = f'ends.{phase}.{law}.{ref}.{kind}'
                    put(k + '.runs', len(sel), comma(len(sel)), 'data/ends_by_law.csv')
                    put(k + '.in10', n10, comma(n10), 'data/ends_by_law.csv')
                    put(k + '.in10_pct', round(100 * n10 / len(sel), 1), pct(n10, len(sel)), 'data/ends_by_law.csv')
                    put(k + '.in5', n5, comma(n5), 'data/ends_by_law.csv')
                    put(k + '.in5_pct', round(100 * n5 / len(sel), 1), pct(n5, len(sel)), 'data/ends_by_law.csv')
    write('ends_by_law.csv', list(ends[0].keys()), ends)
    # The engine's own classes, kept apart from the card, and where the two disagree.
    classes = ['completed', 'not_passed', 'rung_not_left', 'diverged', 'law_fault', 'tripped', 'station_fault']
    eng = []
    for phase, sel0 in (('study', study), ('audit', audit)):
        for law in LAWS + ['all']:
            sel = [r for r in sel0 if law == 'all' or r['law'] == law]
            c = collections.Counter(r['engine_class'] for r in sel)
            assert set(c) <= set(classes), c
            row = dict(phase=phase, law=law, runs=len(sel), **{k: c[k] for k in classes})
            row['completed_outside_10pct'] = sum(1 for r in sel if r['engine_class'] == 'completed' and not r['ends10'])
            row['not_passed_inside_10pct'] = sum(1 for r in sel if r['engine_class'] == 'not_passed' and r['ends10'])
            eng.append(row)
            for k in classes + ['completed_outside_10pct', 'not_passed_inside_10pct']:
                put(f'engine.{phase}.{law}.{k}', row[k], comma(row[k]), 'data/engine_classes.csv')
                put(f'engine.{phase}.{law}.{k}_pct', round(100 * row[k] / len(sel), 1), pct(row[k], len(sel)),
                    'data/engine_classes.csv')
            dis = row['completed_outside_10pct'] + row['not_passed_inside_10pct']
            put(f'engine.{phase}.{law}.disagree', dis, comma(dis), 'data/engine_classes.csv')
    write('engine_classes.csv', list(eng[0].keys()), eng)
    # The engine's classes by tier (the soft-only and hard-only variants with their tier).
    tiered = []
    for phase, sel0 in (('study', study), ('audit', audit)):
        for law in LAWS:
            for tier in TIERS:
                sel = [r for r in sel0 if r['law'] == law and r['structure_kind'].split('_')[0] == tier]
                c = collections.Counter(r['engine_class'] for r in sel)
                row = dict(phase=phase, law=law, tier=tier, runs=len(sel), **{k: c[k] for k in classes})
                tiered.append(row)
                for k in ('runs', 'completed', 'diverged', 'tripped', 'law_fault'):
                    put(f'enginetier.{phase}.{law}.{tier}.{k}', row[k], comma(row[k]), 'data/engine_by_tier.csv')
    write('engine_by_tier.csv', list(tiered[0].keys()), tiered)
    # The 12 x 12 system with linear structures and Field references: runs inside the 10 percent line.
    for phase, sel0 in (('study', study), ('audit', audit)):
        sel = [r for r in sel0 if r['frame'] == '12x12' and r['structure_kind'] == 'linear' and r['ref'] == 'field']
        put(f'f1212.{phase}.runs', len(sel), comma(len(sel)), 'data/runs.csv')
        put(f'f1212.{phase}.in10', sum(r['ends10'] for r in sel), comma(sum(r['ends10'] for r in sel)), 'data/runs.csv')
        put(f'f1212.{phase}.completed', sum(r['engine_class'] == 'completed' for r in sel),
            comma(sum(r['engine_class'] == 'completed' for r in sel)), 'data/runs.csv')
    s = [e for e in eng if e['phase'] == 'study' and e['law'] == 'all'][0]
    assert (s['completed_outside_10pct'], s['not_passed_inside_10pct']) == (425, 372)
    # The rung each run reached, and the exposure by group (reached 0 dB; ended below; no play).
    rungs = []
    for phase, sel0 in (('study', study), ('audit', audit)):
        for law in LAWS:
            sel = [r for r in sel0 if r['law'] == law]
            c = collections.Counter('none' if r['top_rung_db'] == '' else f"{r['top_rung_db']:g}" for r in sel)
            g = groups(sel)
            err0 = median([r['error_db'] for r in sel if r['top_rung_db'] == 0.0 and r['error_db'] != ''])
            errb = median([r['error_db'] for r in sel if r['top_rung_db'] != '' and r['top_rung_db'] < 0
                           and r['error_db'] != ''])
            errall = median([r['error_db'] for r in sel if r['error_db'] != ''])
            row = dict(phase=phase, law=law, runs=len(sel), **{f'top_{k}': c[k] for k in
                                                              ('0', '-3', '-6', '-9', '-12', 'none')},
                       share_0db_pct=g['share_0db_pct'], exposure_median_all=g['median_all'],
                       exposure_median_0db=g['median_0db'], exposure_median_below=g['median_below'],
                       error_median_all_db=round(errall, 2), error_median_0db_db=round(err0, 2) if err0 else '',
                       error_median_below_db=round(errb, 2) if errb else '')
            rungs.append(row)
            k = f'rung.{phase}.{law}'
            for t in ('0', '-3', '-6', '-9', '-12', 'none'):
                put(f'{k}.top_{t}', c[t], comma(c[t]), 'data/rungs_by_law.csv')
            below = sum(c[t] for t in ('-3', '-6', '-9', '-12'))
            put(f'{k}.below', below, comma(below), 'data/rungs_by_law.csv')
            put(f'{k}.top_-12_pct', round(100 * c['-12'] / len(sel), 1), pct(c['-12'], len(sel)), 'data/rungs_by_law.csv')
            put_groups(f'{k}.exposure', g, 'data/rungs_by_law.csv')
            for name, v in (('all', errall), ('0db', err0), ('below', errb)):
                if v is not None:
                    put(f'{k}.error_{name}', v, f'{v:.2f}', 'data/rungs_by_law.csv')
                    p = 10 ** (v / 20)
                    put(f'{k}.error_{name}_pct', p, f'{p:,.0f}' if p >= 100 else f'{p:.1f}',
                        'data/rungs_by_law.csv, the reading is 20 log10 of the error in percent')
    write('rungs_by_law.csv', list(rungs[0].keys()), rungs)
    put('gradient.never_full.study', sum(1 for r in study if r['law'] == 'gradient' and r['engine_class'] == 'completed'),
        '0', 'data/runs.csv')
    return study, audit


def exposure_for_claims(rows, out):
    """For each group of exposure claims (pair: law pair and side; level: law and side), the runs of the
    claims' cells, law by law, split by the rung reached, in the study and on the held-back structures."""
    by_cell = collections.defaultdict(list)
    for r in out:
        by_cell[(r['phase'], r['frame'], r['structure_kind'], r['record'], r['ref'], r['law'])].append(r)
    tab = []

    def add(group, law, phase, cells, n_claims):
        sel = [x for c in cells for x in by_cell[(phase,) + c + (law,)]]
        g = groups(sel)
        tab.append(dict(group=group, claims=n_claims, law=law, phase=phase, **g))
        put_groups(f'expclaims.{group}.{law}.{phase}', g, 'data/exposure_groups.csv')

    for a, b in PAIRS:
        for side in ('lower', 'higher'):
            for verdict_set, tag in ((VERDICTS, 'all'), (['holds'], 'held')):
                sel = [r for r in rows if r['kind'] == 'pair' and r['law'] == a and r['against'] == b and
                       r['reading_or_line'] == 'exposure_db' and r['side'] == side and r['verdict'] in verdict_set]
                if not sel:
                    continue
                cells = [(r['frame'], r['structure_kind'], r['record'], r['ref']) for r in sel]
                for law in (a, b):
                    for phase in ('study', 'audit'):
                        add(f'pair.{a}.{b}.{side}.{tag}', law, phase, cells, len(sel))
    for law in LAWS:
        for side in ('inside', 'outside'):
            for verdict_set, tag in ((VERDICTS, ''), (['holds'], '.held')):
                sel = [r for r in rows if r['kind'] == 'level' and r['law'] == law and
                       r['reading_or_line'] == 'exposure_3db' and r['side'] == side and r['verdict'] in verdict_set]
                if not sel:
                    continue
                cells = [(r['frame'], r['structure_kind'], r['record'], r['ref']) for r in sel]
                for phase in ('study', 'audit'):
                    add(f'level.{law}.{side}{tag}', law, phase, cells, len(sel))
    write('exposure_groups.csv', list(tab[0].keys()), tab)


def follow_up(rows):
    """The follow-up's classes of the exposure and ends claims that do not hold (each claim's class), from
    ../data/not_holding_follow_up.csv, released with this article."""
    laws_ids = {r['id'] for r in rows}
    fu = [dict(r, **{'class': r['follow_up_class']})
          for r in csv.DictReader(open(os.path.join(DATA, 'not_holding_follow_up.csv'), newline=''))]
    assert len(fu) == 95 and all(r['id'] in laws_ids for r in fu)
    c = collections.Counter(r['class'] for r in fu)
    put('followup.claims', len(fu), comma(len(fu)), 'data/not_holding_follow_up.csv')
    for k in 'abc':
        put(f'followup.{k}', c[k], comma(c[k]), 'data/not_holding_follow_up.csv, follow_up_class')
    exp = [r for r in fu if r['reading'] in ('exposure_3db', 'exposure_db')]
    put('followup.exposure', len(exp), comma(len(exp)), 'data/not_holding_follow_up.csv')
    put('followup.exposure.a', sum(r['class'] == 'a' for r in exp), comma(sum(r['class'] == 'a' for r in exp)),
        'data/not_holding_follow_up.csv')
    endsc = [r for r in fu if r['reading'] in ('ends_10pct', 'ends_5pct')]
    put('followup.ends', len(endsc), comma(len(endsc)), 'data/not_holding_follow_up.csv')
    put('followup.ends.c', sum(r['class'] == 'c' for r in endsc), comma(sum(r['class'] == 'c' for r in endsc)),
        'data/not_holding_follow_up.csv')
    # The claims that do not hold, by law (a pair claim counts for both laws).
    nh = [r for r in rows if r['verdict'] == 'does not hold']
    cnt = collections.Counter()
    for r in nh:
        cnt[r['law']] += 1
        if r['against']:
            cnt[r['against']] += 1
    for law in LAWS:
        put(f'nothold.touching.{law}', cnt[law], comma(cnt[law]), 'data/claims.csv')
    nine = [r for r in nh if r['frame'] == '12x12' and r['structure_kind'] == 'linear' and r['ref'] == 'field'
            and r['reading_or_line'] == 'exposure_3db']
    put('nothold.f1212.exposure', len(nine), comma(len(nine)), 'data/claims.csv')
    ee = [r for r in nh if r['reading_or_line'] in ('exposure_db', 'exposure_3db', 'ends', 'ends_10pct', 'ends_5pct')]
    put('nothold.exposure_or_ends', len(ee), comma(len(ee)), 'data/claims.csv')
    pe = [r for r in nh if r['kind'] == 'pair' and r['reading_or_line'] == 'ends']
    put('nothold.pair_ends', len(pe), comma(len(pe)), 'data/claims.csv')
    le = [r for r in nh if r['kind'] == 'level' and r['reading_or_line'] in ('ends_10pct', 'ends_5pct')]
    put('nothold.level_ends', len(le), comma(len(le)), 'data/claims.csv')
    f12 = [r for r in rows if r['kind'] == 'level' and r['frame'] == '12x12' and r['structure_kind'] == 'linear'
           and r['ref'] == 'field' and r['reading_or_line'] in ('ends_10pct', 'ends_5pct')]
    put('f1212.ends.all', len(f12), comma(len(f12)), 'data/claims.csv')
    put('f1212.ends.all.outside_holds', sum(r['side'] == 'outside' and r['verdict'] == 'holds' for r in f12),
        comma(sum(r['side'] == 'outside' and r['verdict'] == 'holds' for r in f12)), 'data/claims.csv')
    # Held error claims that go against the article's main direction, by structure kind.
    for a, b, side in (('followed', 'tempered', 'higher'), ('matrix', 'followed', 'lower'), ('matrix', 'tempered', 'lower')):
        sel = [r for r in rows if r['kind'] == 'pair' and r['law'] == a and r['against'] == b and
               r['reading_or_line'] == 'error_db' and r['side'] == side and r['verdict'] == 'holds']
        kinds = collections.Counter(r['structure_kind'] for r in sel)
        for k in KINDS:
            put(f'opposite.{a}.{b}.{side}.{k}', kinds[k], comma(kinds[k]), 'data/claims.csv')
        put(f'opposite.{a}.{b}.{side}.jointed_field', sum(r['structure_kind'] != 'linear' and r['ref'] == 'field' for r in sel),
            comma(sum(r['structure_kind'] != 'linear' and r['ref'] == 'field' for r in sel)), 'data/claims.csv')


def screen(args):
    v = json.load(open(args.screen_verdicts))
    oc = {(r['set'], r['arm'], r['tier']): r for r in csv.DictReader(open(args.screen_outcomes))}
    arms = {'matrix_updating': 'followed', 'gain_rule': 'tempered', 'gradient': 'gradient', 'paired': 'paired'}
    tab = []
    for arm, law in arms.items():
        a = v[arm]
        row = dict(arm=arm, shipped_as=law, test1_db=round(a['t1']['median_db'], 2),
                   test2_db=round(a['t2']['median_db'], 2), test3=a['t3']['result'],
                   test4=a['t4']['result'], overall=a['overall'])
        for tier in TIERS:
            o = oc[('main', arm, tier)]
            row[f'ends_{tier}'] = int(o['ends_in_tolerance'])
            row[f'diverged_{tier}'] = int(o['diverged'])
            put(f'screen.{law}.ends.{tier}', int(o['ends_in_tolerance']), o['ends_in_tolerance'],
                "the screen's outcomes")
            put(f'screen.{law}.diverged.{tier}', int(o['diverged']), o['diverged'], "the screen's outcomes")
        tab.append(row)
        put(f'screen.{law}.t1', a['t1']['median_db'], f"{a['t1']['median_db']:+.2f}", "the screen's verdicts, t1")
        put(f'screen.{law}.t2', a['t2']['median_db'], f"{a['t2']['median_db']:+.2f}", "the screen's verdicts, t2")
        better = [c for c in a['t4']['cells'] if c.get('better')]
        put(f'screen.{law}.t4_better', len(better), comma(len(better)), "the screen's verdicts, t4 better_in")
        put(f'screen.{law}.t4_worse', len(a['t4']['worse_in']), comma(len(a['t4']['worse_in'])),
            "the screen's verdicts, t4 worse_in")
        if law == 'tempered':
            c = better[0]
            put('screen.tempered.t4_db', c['median_db'], f"{c['median_db']:+.2f}", "the screen's verdicts, t4")
            put('screen.tempered.t4_below', c['below_zero'], str(c['below_zero']), "the screen's verdicts, t4")
            put('screen.tempered.t4_n', c['n'], str(c['n']), "the screen's verdicts, t4")
    for tier in TIERS:
        o = oc[('main', 'matrix', tier)]
        put(f'screen.matrix.ends.{tier}', int(o['ends_in_tolerance']), o['ends_in_tolerance'], "the screen's outcomes")
        put(f'screen.matrix.diverged.{tier}', int(o['diverged']), o['diverged'], "the screen's outcomes")
    put('screen.runs_per_tier', 36, '36', "the screen's outcomes")
    main = [r for r in oc.values() if r['set'] == 'main']
    put('screen.main_runs', sum(int(r['runs']) for r in main), comma(sum(int(r['runs']) for r in main)),
        "the screen's outcomes")
    n_struct = sum(int(oc[('main', 'matrix', t)]['runs']) for t in TIERS) // 6  # 3 record kinds x 2 references
    put('screen.structures', n_struct, str(n_struct), "the screen's outcomes: matrix runs / (3 records x 2 references)")
    put('screen.matrix_runs', n_struct * 6, comma(n_struct * 6), "the screen's outcomes")
    put('screen.line.t1', 0.5, '0.5', "the screen's verdicts, t1 line_db")
    write('screen.csv', list(tab[0].keys()), tab)


def primer_numbers(path):
    """The shipped defaults, as the laws primer article read them from the law declarations at main (its
    released data/numbers.csv)."""
    p = {r['key']: r for r in csv.DictReader(open(path))}
    for key in ('shipped.matrix.gain.default', 'shipped.matrix.floor.default', 'shipped.matrix.max_db_per_play.default',
                'shipped.gradient.gain.default', 'shipped.gradient.max_db_per_play.default',
                'shipped.paired.gain.default', 'shipped.paired.floor.default', 'shipped.paired.max_db_per_play.default',
                'shipped.followed.noise_multiple.default', 'followed_noise_test.pass_one', 'followed_noise_test.pass_four',
                'followed_noise_test.pass_twelve', 'diff.law_paths_lines', 'diff.controller_files', 'main.commit'):
        r = p[key]
        put('primer.' + key, r['value'], r['text'], f"the laws primer's data/numbers.csv, key {key}")


# ---------------------------------------------------------------- the default-guard and repeat sets

# The independent sets audit publishes these hashes; the files must be those.
SETS_SHA = {'pairs': '3142035a6b67b614cb01689fadc86842f02cd4d311d0bc9738df491b56df0f62',
            'repeats': '367fa395851e7aa68e57781564572360c42c9d476454a97602bcb4b73aed3e65'}


def split_case(case_id):
    """problem__<kind>_<ref>__law__guard into its parts."""
    problem, kr, law, guard = case_id.split('__')
    kind, ref = kr.rsplit('_', 1)
    return problem, kind, ref, law, guard


def ending(outcome, ended_by):
    return outcome + (' / ' + ended_by if ended_by else '')


def sets(args):
    """The default-guard pairs and the repeat jobs, from the sets auditor's pairs.csv and repeats.csv.
    Released as data/sets_pairs.csv and data/sets_repeats.csv without the case ids (each is the problem,
    record kind, reference and law) and without any path. Every pooled count is checked against the
    sets audit's report before the per-law counts are written."""
    for name, path in (('pairs', args.sets_pairs), ('repeats', args.sets_repeats)):
        got = sha256(path)
        assert got == SETS_SHA[name], (name, got)
    src_p = 'the sets audit, pairs.csv (SHA-256 3142035a...0f62)'
    src_r = 'the sets audit, repeats.csv (SHA-256 367fa395...3e65)'
    with open(args.sets_pairs) as f:
        P = list(csv.DictReader(f))
    with open(args.sets_repeats) as f:
        R = list(csv.DictReader(f))
    for r in P:
        problem, kind, ref, law, guard = split_case(r['default_case_id'])
        assert (problem, kind, ref, law, guard) == (r['problem'], r['kind'], r['ref'], r['law'], 'default'), r
    head = [k for k in P[0] if k != 'default_case_id']
    write('sets_pairs.csv', head, P)
    for r in R:
        r['problem'], r['kind'], r['ref'], r['law'], guard = split_case(r['job'])
        assert guard == 'widened', r['job']
    head = ['side', 'problem', 'kind', 'ref', 'law'] + [k for k in R[0] if k not in
                                                       ('side', 'job', 'problem', 'kind', 'ref', 'law')]
    write('sets_repeats.csv', head, R)

    # ---- the default-guard pairs
    def counts(sel, k):
        same = sum(ending(r['w_outcome'], r['w_ended_by']) == ending(r['d_outcome'], r['d_ended_by']) for r in sel)
        wi = sum(r['w_ends_inside'] == '1' for r in sel)
        di = sum(r['d_ends_inside'] == '1' for r in sel)
        w_only = sum(r['w_ends_inside'] == '1' and r['d_ends_inside'] != '1' for r in sel)
        d_only = sum(r['d_ends_inside'] == '1' and r['w_ends_inside'] != '1' for r in sel)
        out = dict(pairs=len(sel), same=same, w_inside=wi, d_inside=di, w_only=w_only, d_only=d_only)
        for side in ('w', 'd'):
            out[side + '_completed'] = sum(r[side + '_outcome'] == 'completed' for r in sel)
            out[side + '_held'] = sum(r[side + '_outcome'] == 'held' for r in sel)
            out[side + '_law_fault'] = sum(r[side + '_outcome'] == 'law_fault' for r in sel)
            out[side + '_envelope'] = sum(r[side + '_ended_by'] == 'envelope' for r in sel)
            out[side + '_diverged'] = sum(r[side + '_outcome'] == 'diverged' for r in sel)
            out[side + '_ladder'] = sum(r[side + '_outcome'] in ('completed', 'not_passed', 'rung_not_left') for r in sel)
            out[side + '_full'] = sum(r[side + '_top_rung_db'] not in ('', None) and float(r[side + '_top_rung_db']) == 0.0
                                      for r in sel)
            out[side + '_norung'] = sum(r[side + '_top_rung_db'] in ('', None) for r in sel)
        lower = same_r = higher = 0
        for r in sel:
            w = fnum(r['w_top_rung_db'])
            d = fnum(r['d_top_rung_db'])
            w = -99.0 if w is None else w
            d = -99.0 if d is None else d
            lower += d < w
            same_r += d == w
            higher += d > w
        out.update(rung_lower=lower, rung_same=same_r, rung_higher=higher)
        for rd in ('err', 'exp'):
            v = [float(r[f'diff_{rd}_db']) for r in sel if r[f'diff_{rd}_db'] != '']
            out[rd + '_n'] = len(v)
            out[rd + '_better'] = sum(x < -0.2 for x in v)
            out[rd + '_worse'] = sum(x > 0.2 for x in v)
            out[rd + '_within'] = sum(abs(x) <= 0.2 for x in v)
            out[rd + '_median'] = round(median(v), 3) if v else ''
        return out

    table = []
    groups_ = [('all', 'all', P)] + [('side', s, [r for r in P if r['side'] == s]) for s in ('study', 'audit')] \
        + [('tier', t, [r for r in P if r['tier'] == t]) for t in TIERS] \
        + [('law', l, [r for r in P if r['law'] == l]) for l in LAWS] \
        + [('law_tier', f'{l}_{t}', [r for r in P if r['law'] == l and r['tier'] == t]) for l in LAWS for t in TIERS]
    for by, name, sel in groups_:
        c = counts(sel, name)
        table.append(dict(group=by, value=name, **c))
        k = 'sets.d.' + name
        for key, v in c.items():
            if v == '':
                continue
            text = f'{v:.2f}' if isinstance(v, float) else comma(v)
            put(f'{k}.{key}', v, text, src_p + f', the pairs of group {by}={name}')
    write('sets_defaults_by_group.csv', list(table[0].keys()), table)
    a = table[0]
    # The sets audit's report, sections 2.1 and 2.2.
    assert (a['pairs'], a['same'], a['w_inside'], a['d_inside'], a['w_only'], a['d_only']) == (720, 227, 139, 90, 49, 0), a
    assert (a['d_held'], a['d_law_fault'], a['d_envelope'], a['d_completed'], a['w_completed'], a['w_law_fault']) == \
        (175, 109, 243, 116, 162, 42), a
    assert (a['d_diverged'], a['d_ladder']) == (7, 186), a
    assert (a['err_n'], a['err_better'], a['err_worse'], a['err_within']) == (194, 2, 3, 189), a
    assert (a['exp_n'], a['exp_better'], a['exp_worse'], a['exp_within']) == (225, 34, 2, 189), a
    assert (a['rung_lower'], a['rung_same'], a['rung_higher'], a['w_full'], a['d_full'], a['w_norung'], a['d_norung']) == \
        (340, 380, 0, 396, 206, 42, 284), a
    st = [r for r in table if r['value'] == 'strong'][0]
    assert (st['exp_n'], st['exp_better'], st['exp_within'], st['exp_median']) == (24, 17, 7, -4.973), st
    put('sets.d.strong.exp_median_text', -4.973, '4.97', src_p + ', strong tier, median exposure difference')
    put('sets.d.side_pairs', 360, '360', src_p + ', pairs a side')
    problems = {r['problem'] for r in P}
    put('sets.d.problems', len(problems), str(len(problems)), src_p + ', distinct problems')
    put('sets.d.problems_side', len(problems) // 2, str(len(problems) // 2), src_p + ', distinct problems a side')
    lo = sum(float(r['diff_exp_db']) < -0.2 for r in P if r['diff_exp_db'] != '' and r['tier'] == 'strong'
             and r['d_top_rung_db'] != '' and float(r['d_top_rung_db']) < float(r['w_top_rung_db']))
    put('sets.d.strong.exp_better_lower_rung', lo, str(lo), src_p + ', strong-tier pairs with exposure better by more '
        'than 0.2 dB whose default run reached a lower rung')
    held = collections.defaultdict(set)
    for r in P:
        if r['d_outcome'] == 'held':
            held[r['law']].add((r['side'], r['problem'], r['kind'], r['ref']))
    common = set.intersection(*held.values())
    assert all(v == common for v in held.values()) and len(common) == 35
    put('sets.d.held_cases', len(common), str(len(common)), src_p + ', default runs held: the same problem, record '
        'and reference for every law')
    n_own = sum(c[3] == 'own' for c in common)
    put('sets.d.held_cases_own', n_own, str(n_own), src_p + ', of those, with Own references')
    own_l = sum(r['ref'] == 'own' and r['law'] == 'matrix' for r in P)
    put('sets.d.own_cases_per_law', own_l, str(own_l), src_p + ', pairs with Own references for each law')
    better = [r for r in P if r['diff_exp_db'] != '' and float(r['diff_exp_db']) < -0.2]
    lower = [r for r in better if float(r['d_top_rung_db']) < float(r['w_top_rung_db'])]
    put('sets.d.exp_better_lower_rung', len(lower), str(len(lower)), src_p + ', pairs with exposure better by more '
        'than 0.2 dB whose default run reached a lower rung')
    for t in TIERS:
        n = sum(r['tier'] == t for r in lower)
        put(f'sets.d.exp_better_lower_rung.{t}', n, str(n), src_p + f', of those, in the {t} tier')
    gtop = collections.Counter(r['d_top_rung_db'] for r in P if r['law'] == 'gradient')
    put('sets.d.gradient.d_first_rung', gtop['-12.0'], comma(gtop['-12.0']), src_p + ', gradient default runs whose '
        'top rung is -12 dB')
    nst = len({r['problem'] for r in R})
    put('sets.r.structures', nst, str(nst), src_r + ', structures of the repeat jobs, both sides')
    put('sets.r.structures_side', len({r['problem'] for r in R if r['side'] == 'study'}), 'two',
        src_r + ', structures a side')
    put('sets.r.cross.rung_span', 6, '6', src_r + ', the crossing job: top rung span in dB')
    # The exposure ruling: the share of runs that reached 0 dB and each group's median, for each guard.
    for side, name in (('w', 'widened'), ('d', 'default')):
        g = groups([dict(top_rung_db=fnum(r[side + '_top_rung_db']) if r[side + '_top_rung_db'] != '' else '',
                         exposure_db=fnum(r[side + '_exp_db']) if r[side + '_exp_db'] != '' else '') for r in P])
        print('  exposure groups', name, g)
        put_groups('sets.g.' + name, g, src_p + f', the {name} runs of the 720 pairs')
        for grp, test in (('full', lambda t: t == 0.0), ('below', lambda t: t < 0.0)):
            n = sum(r[side + '_top_rung_db'] != '' and test(float(r[side + '_top_rung_db'])) and r[side + '_exp_db'] != ''
                    for r in P)
            put(f'sets.g.{name}.{grp}_with_exp', n, comma(n), src_p + f', {name} runs in the {grp} group with an exposure')
        n = sum(r[side + '_exp_db'] == '' for r in P)
        put(f'sets.g.{name}.no_exp', n, comma(n), src_p + f', {name} runs with no exposure')
    trip = [r for r in P if r['d_ended_by'] == 'envelope']
    for rd in ('exp', 'err'):
        n = sum(r[f'd_{rd}_db'] != '' for r in trip)
        put(f'sets.d.tripped_with_{rd}', n, str(n), src_p + f', default runs tripped on the envelope with a {rd} reading')
    wf = [r for r in P if r['w_outcome'] == 'law_fault']
    assert all(r['law'] == 'paired' for r in wf)
    for o in ('law_fault', 'held'):
        n = sum(r['d_outcome'] == o for r in wf)
        put(f'sets.d.wfault_partner.{o}', n, str(n), src_p + f', widened law faults whose default partner is {o}')
    beyond = [r for r in P if r['diff_err_db'] != '' and abs(float(r['diff_err_db'])) > 0.2]
    assert all(r['side'] == 'study' and r['tier'] == 'realistic' for r in beyond) and len(beyond) == 5
    for l in LAWS:
        n = sum(r['law'] == l for r in beyond)
        put(f'sets.d.err_beyond.{l}', n, str(n), src_p + f', pairs of {l} with error difference beyond 0.2 dB')

    # ---- the repeat jobs
    rt = []
    for name, sel in [('study', [r for r in R if r['side'] == 'study']), ('audit', [r for r in R if r['side'] == 'audit'])] \
            + [(f'{s}_{l}', [r for r in R if r['side'] == s and r['law'] == l]) for s in ('study', 'audit') for l in LAWS] \
            + [(l, [r for r in R if r['law'] == l]) for l in LAWS]:
        c = dict(jobs=len(sel), same=sum(r['same_ending'] == '1' for r in sel))
        for rd, thr in (('err', 0.2), ('exp', 0.2), ('plays', 2), ('top_rung', 0.0)):
            col = 'span_plays' if rd == 'plays' else f'span_{rd}_db'
            v = [float(r[col]) for r in sel if r[col] != '']
            c[rd + '_n'] = len(v)
            c[rd + '_median'] = round(median(v), 3) if v else ''
            c[rd + '_max'] = round(max(v), 3) if v else ''
            c[rd + '_over'] = sum(x > thr for x in v)
        over_any = sum(any(r[col] != '' and float(r[col]) > thr for col, thr in
                           (('span_err_db', 0.2), ('span_exp_db', 0.2), ('span_top_rung_db', 0.0))) for r in sel)
        c['over_any'] = over_any
        rt.append(dict(group=name, **c))
        for key, v in c.items():
            if v == '':
                continue
            text = f'{v:.3f}' if isinstance(v, float) else comma(v)
            put(f'sets.r.{name}.{key}', v, text, src_r + f', the repeat jobs of {name}')
    write('sets_repeats_by_group.csv', list(rt[0].keys()), rt)
    s_, a_ = rt[0], rt[1]
    # The sets audit's report, section 3.
    assert (s_['same'], a_['same'], s_['err_n'], a_['err_n']) == (57, 59, 54, 54)
    assert (s_['err_median'], s_['err_max'], s_['err_over'], a_['err_median'], a_['err_max'], a_['err_over']) == \
        (0.006, 5.997, 5, 0.009, 6.66, 5), (s_, a_)
    assert (s_['exp_median'], s_['exp_max'], s_['exp_over'], a_['exp_median'], a_['exp_max'], a_['exp_over']) == \
        (0.011, 5.98, 7, 0.023, 5.013, 6), (s_, a_)
    assert (s_['plays_over'], a_['plays_over'], s_['top_rung_over'], a_['top_rung_over'], s_['top_rung_max']) == \
        (0, 0, 1, 0, 6.0)
    put('sets.r.jobs_side', 60, '60', src_r + ', jobs a side')
    put('sets.r.jobs', len(R), str(len(R)), src_r + ', jobs on both sides')
    put('sets.r.over_any_total', s_['over_any'] + a_['over_any'], str(s_['over_any'] + a_['over_any']),
        src_r + ', jobs over a threshold on both sides (error or exposure over 0.2 dB, or top rung over 0)')
    put('sets.runs', len(P) + 3 * len(R), comma(len(P) + 3 * len(R)), src_p + ' and ' + src_r +
        ': the default runs and the repeat runs')
    put('sets.r.runs_job', 4, 'four', src_r + ', runs a job (seed 11 and three more)')
    put('sets.r.repeats', 3, 'three', src_r + ', repeats a job')
    put('sets.r.seed', 11, '11', src_r + ', the run of record\'s noise seed')
    put('sets.r.null_jobs_side', 6, '6', src_r + ', jobs a side with error, exposure and top rung null in all four')
    cross = [r for r in R if r['span_top_rung_db'] != '' and float(r['span_top_rung_db']) > 0]
    assert len(cross) == 1 and cross[0]['law'] == 'followed' and cross[0]['ref'] == 'field'
    tops = cross[0]['top_rung_db'].split()
    put('sets.r.cross.at_minus6', tops.count('-6.0'), 'two', src_r + ', the crossing job: runs whose top rung is -6 dB')
    put('sets.r.cross.at_0', tops.count('0.0'), 'two', src_r + ', the crossing job: runs whose top rung is 0 dB')
    put('sets.r.cross.err_span', float(cross[0]['span_err_db']), f"{float(cross[0]['span_err_db']):.2f}",
        src_r + ', the crossing job: error span')
    changed = [r for r in R if r['same_ending'] != '1']
    for l in LAWS:
        n = sum(r['law'] == l for r in changed)
        put(f'sets.r.changed.{l}', n, str(n), src_r + f', jobs of {l} whose ending changes across the four')
    for r in changed:
        assert set(r['ends_inside'].split()) == {'0'} and set(r['plays_scored'].split()) == {'40'}, r
    put('sets.r.changed.plays', 40, '40', src_r + ', plays scored in every run of the jobs whose ending changes')
    put('sets.r.cross.rung_low', -6.0, '-6', src_r + ', the crossing job: the lower top rung in dB')
    put('sets.r.cross.rung_high', 0.0, '0', src_r + ', the crossing job: the higher top rung in dB')
    print('sets: pairs', len(P), 'repeat jobs', len(R))
    for r in table:
        if r['group'] in ('all', 'side', 'law'):
            print(' ', r)
    for r in rt:
        print(' ', r)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    for a, what in (('claims', "the claims file, claims.json"), ('verdicts', "the auditor's verdicts.csv"),
                    ('readings', "the study's readings.csv"), ('audit-readings', "the auditor's audit_readings.csv"),
                    ('study-runs', "the study's run folders"), ('linear-rerun-runs', "the linear tier's rerun's run folders"),
                    ('audit-runs', "the held-back runs' folders"), ('screen-verdicts', "the screen's verdict.json"),
                    ('screen-outcomes', "the screen's outcomes.csv"),
                    ('primer-numbers', "the laws primer article's data/numbers.csv"),
                    ('sets-pairs', "the sets audit's pairs.csv"), ('sets-repeats', "the sets audit's repeats.csv")):
        ap.add_argument('--' + a, required=True, help=what)
    args = ap.parse_args()
    os.makedirs(DATA, exist_ok=True)
    rows = claims_and_verdicts(args)
    level_counts(rows)
    pair_counts(rows)
    out = runs(args)
    run_tables(out)
    exposure_for_claims(rows, out)
    follow_up(rows)
    screen(args)
    primer_numbers(args.primer_numbers)
    sets(args)
    put('lines.ends', 10, '10', 'the claims file, rule.lines.ends_10pct')
    put('lines.strict', 5, '5', 'the claims file, rule.lines.ends_5pct')
    put('lines.exposure', 3, '3', 'the claims file, rule.lines.exposure_3db')
    put('lines.drive', 6, '6', 'the claims file, rule.lines.drive_headroom_6db')
    put('threshold.db', 0.2, '0.2', 'the claims file, rule.thresholds')
    put('threshold.ends', 0.05, '0.05', 'the claims file, rule.thresholds')
    put('threshold.plays', 2, '2', 'the claims file, rule.thresholds')
    keys = [n['key'] for n in NUMBERS]
    assert len(keys) == len(set(keys)), [k for k, c in collections.Counter(keys).items() if c > 1]
    write('numbers.csv', ['key', 'value', 'text', 'source'], NUMBERS)


if __name__ == '__main__':
    main()
