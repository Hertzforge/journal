"""Write data/numbers.csv, every number the article states, and the data behind Figures 1 to 3.

    python3 -B primer_numbers.py HERTZFORGE_REPO

Every number is read, by a pattern that must match, or computed from numbers so read, from one of
three places:
- Hertzforge's code at main, with `git show origin/main:<path>` in HERTZFORGE_REPO, a clone of the
  public Hertzforge repository whose origin/main is 5f78e193: each law's declaration in builtin.rs
  (ranges and shipped defaults), the law mathematics' defaults, the controller's limits, and
  `git diff --numstat` of the study's commit against main;
- the printed output of the derivation checks released beside this script (derive_*.py), each run
  here with `python3 -B` and required to end "checks failed: 0"; Figure 3's traces call the `walk`
  of derive_tempered.py itself;
- ../data/facts.csv, the facts that are neither in the code nor computed by a released check.

A few numbers are computed here from the equations, with constants read from the code at main: the
noise test's pass point, the blend's rate and `gradient`'s plays at s = s_line. No law, runner or
build is run. A pattern that does not match stops the run. Copyright 2026 Kevin Cross. MIT license.
"""
import argparse
import contextlib
import csv
import io
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
MAIN = '5f78e193'
STUDY = '6eea7186'
LAWMATH = 'crates/hertzforge-mimo-twr-law-math/src'
BUILTIN = 'crates/hertzforge-law-sdk/src/twr_mimo/builtin.rs'
LIMITS = 'crates/hertzforge-mimo-twr/src/limits.rs'
LAW_PATHS = ['crates/hertzforge-mimo-twr-law-math', 'crates/hertzforge-mimo-twr-laws',
             'crates/hertzforge-law-sdk/src/twr_mimo']
CONTROLLER = 'crates/hertzforge-mimo-twr'
# The released derivation checks whose printed output is read.
CHECKS = ['derive_walk', 'derive_inverse', 'derive_matrix', 'derive_convergence',
          'derive_moved_resonance', 'derive_gradient', 'derive_paired', 'derive_followed',
          'derive_tempered', 'derive_tempered_bound', 'derive_guards']

ROWS = []
VALUES = {}


def fmt(v):
    """A number as the article writes it: integers bare, 10,000 with a comma, others shortest."""
    if float(v).is_integer():
        i = int(float(v))
        return f'{i:,}' if abs(i) >= 10000 else str(i)
    return repr(float(v))


def add(key, value, text, source):
    ROWS.append({'key': key, 'value': value, 'text': text, 'source': source})
    VALUES[key] = value


def need(pattern, text, where, flags=0):
    m = re.search(pattern, text, flags)
    if not m:
        sys.exit(f'pattern not found in {where}: {pattern}')
    return m


def git(repo, *args):
    return subprocess.run(['git', '-C', repo, *args], check=True, capture_output=True,
                          text=True).stdout


# ---------------------------------------------------------------------------------------------
# The code at main
# ---------------------------------------------------------------------------------------------

def knob_args(body, consts):
    """The four numbers of a `number(min, max, step, default, unit)` knob, constants resolved."""
    m = re.search(r'knob:\s*number\(\s*(.*?)\s*,\s*"[^"]*"\s*,?\s*\)', body, re.S)
    if not m:
        return None
    out = []
    for a in re.split(r'\s*,\s*', m[1].strip()):
        a = a.replace('_', '') if re.fullmatch(r'[\d_.\-]+', a) else a
        out.append(float(a) if re.fullmatch(r'-?[\d.]+', a) else consts[a])
    return dict(zip(['min', 'max', 'step', 'default'], out))


def param_body(body, decls):
    """Resolve a ParamDecl body: its key and knob, inheriting from `..BASE`."""
    base = re.search(r'\.\.([A-Z_]+)', body)
    out = dict(decls[base[1]]) if base else {}
    key = re.search(r'key:\s*(?:"([^"]+)"|([A-Z_]+))', body)
    if key:
        out['key'] = key[1] or decls['__keys__'][key[2]]
    return out, body


def builtin(repo):
    src = git(repo, 'show', f'origin/main:{BUILTIN}')
    where = f'{BUILTIN} at main'
    consts = {'DEFAULT_CONDITION_LIMIT': float(need(
        r'pub const DEFAULT_CONDITION_LIMIT: f64 = ([\d.]+);', src, where)[1])}
    mgl = need(r'MATRIX_GROWTH_LIMITS: GrowthLimits = GrowthLimits \{\s*max_db_per_play: ([\d.]+),'
               r'\s*max_peak_db_per_play: ([\d.]+),\s*floor_db: ([\d.]+),', src, where)
    for name, g in (('max_db_per_play', 1), ('max_peak_db_per_play', 2), ('floor_db', 3)):
        consts[f'MATRIX_GROWTH_LIMITS.{name}'] = float(mgl[g])
    keys = {k: v for k, v in re.findall(r'pub const ([A-Z_]+_KEY): &str = "([^"]+)";', src)}
    decls = {'__keys__': keys}
    for name, body in re.findall(r'\nconst ([A-Z_]+): ParamDecl = ParamDecl \{(.*?)\n\};', src, re.S):
        d, _ = param_body(body, decls)
        k = knob_args(body, consts)
        if k:
            d.update(k)
        decls[name] = d
    laws = {}
    for name, body in re.findall(r'\npub const ([A-Z]+): LawDecl = LawDecl \{(.*?)\n\};', src, re.S):
        law = need(r'id: "([a-z_]+)"', body, where)[1]
        plist = need(r'params: &\[(.*?)\n    \],', body, where + ' ' + law, re.S)[1]
        params, depth, cur = [], 0, ''
        for ch in plist:
            if ch in '{[(':
                depth += 1
            if ch in '}])':
                depth -= 1
            if ch == ',' and depth == 0:
                params.append(cur.strip())
                cur = ''
            else:
                cur += ch
        if cur.strip():
            params.append(cur.strip())
        out = {}
        for p in params:
            if p.startswith('ParamDecl'):
                d, b = param_body(p, decls)
                k = knob_args(b, consts)
                if k:
                    d.update(k)
            else:
                d = decls[p]
            if 'default' in d:
                out[d['key']] = d
        flat = re.sub(r'\\\s*\n\s*', '', body)  # Rust's line continuations
        out['__limit__'] = need(r'Its limit: (.*?)",', flat, where + ' ' + law, re.S)[1]
        laws[law] = out
    for law, ps in laws.items():
        for key, d in ps.items():
            if key.startswith('__'):
                continue
            for part in ('default', 'min', 'max'):
                add(f'shipped.{law}.{key}.{part}', d[part], fmt(d[part]),
                    f'{BUILTIN} at main, {law} declaration, {key} knob ({part})')
    add('shipped.condition_limit_default', consts['DEFAULT_CONDITION_LIMIT'],
        fmt(consts['DEFAULT_CONDITION_LIMIT']), f'{BUILTIN} at main, DEFAULT_CONDITION_LIMIT')
    # The header at 5f78e193 says every default is the law math's own; Hertzforge pull request #624,
    # merged on 2026-12-06 as 96e34ff9, corrected it, so this reading holds at the pinned commit only.
    if 'Every default here is the law math' not in src:
        sys.exit('the stale header of builtin.rs was not found at origin/main (the comment that says '
                 'every default is the law math, corrected later in Hertzforge #624)')
    return laws


def lawmath(repo):
    get = {f: git(repo, 'show', f'origin/main:{LAWMATH}/{f}.rs')
           for f in ('matrix', 'clamp', 'gradient', 'paired', 'followed', 'tempered')}
    m = need(r'gain: ([\d.]+),\s*regularization: Regularization::Tikhonov \{ floor: ([\d.]+) \},\s*'
             r'start_scale_db: (-?[\d.]+),', get['matrix'], 'matrix.rs')
    add('lawmath.matrix.gain', float(m[1]), fmt(m[1]), f'{LAWMATH}/matrix.rs, MatrixParams::default')
    add('lawmath.matrix.floor', float(m[2]), fmt(m[2]), f'{LAWMATH}/matrix.rs, MatrixParams::default')
    add('lawmath.start_scale_db', float(m[3]), fmt(m[3]), f'{LAWMATH}/matrix.rs, MatrixParams::default')
    m = need(r'max_db_per_play: ([\d.]+),\s*max_peak_db_per_play: ([\d.]+),\s*floor_db: ([\d.]+),',
             get['clamp'], 'clamp.rs')
    for g, k in ((1, 'max_db_per_play'), (2, 'max_peak_db_per_play'), (3, 'floor_db')):
        add(f'lawmath.growth.{k}', float(m[g]), fmt(m[g]), f'{LAWMATH}/clamp.rs, GrowthLimits::default')
    m = need(r'for _ in 0\.\.(\d+) \{', get['clamp'], 'clamp.rs')
    add('lawmath.peak_clamp.bisection_steps', int(m[1]), m[1], f'{LAWMATH}/clamp.rs, peak clamp loop')
    m = need(r'fn default\(\) -> Self \{\s*\w+ \{\s*gain: ([\d.]+),', get['gradient'], 'gradient.rs')
    add('lawmath.gradient.gain', float(m[1]), fmt(m[1]), f'{LAWMATH}/gradient.rs, default')
    m = need(r'with_pairing.*?gain: ([\d.]+),\s*floor: ([\d.]+),', get['paired'], 'paired.rs', re.S)
    add('lawmath.paired.gain', float(m[1]), fmt(m[1]), f'{LAWMATH}/paired.rs, with_pairing')
    add('lawmath.paired.floor', float(m[2]), fmt(m[2]), f'{LAWMATH}/paired.rs, with_pairing')
    m = need(r'gain: ([\d.]+),\s*floor: ([\d.]+),\s*update_ratio: ([\d.]+),\s*condition_limit: '
             r'([\d.]+),\s*noise_multiple: ([\d.]+),\s*noise_db: (-?[\d.]+),', get['followed'],
             'followed.rs')
    for g, k in enumerate(('gain', 'floor', 'update_ratio', 'condition_limit', 'noise_multiple',
                           'noise_db'), 1):
        add(f'lawmath.followed.{k}', float(m[g]), fmt(m[g]), f'{LAWMATH}/followed.rs, default')
    m = need(r'gain: ([\d.]+),\s*floor: ([\d.]+),\s*margin_full: ([\d.]+),\s*step_back_db: ([\d.]+),',
             get['tempered'], 'tempered.rs')
    for g, k in enumerate(('gain', 'floor', 'margin_full', 'step_back_db'), 1):
        add(f'lawmath.tempered.{k}', float(m[g]), fmt(m[g]), f'{LAWMATH}/tempered.rs, default')
    for f in ('followed', 'tempered'):
        m = need(r'pub const DEFAULT_TRUST_FLOOR: f64 = ([\d.]+);', get[f], f + '.rs')
        add(f'lawmath.{f}.trust_floor', float(m[1]), fmt(m[1]), f'{LAWMATH}/{f}.rs, DEFAULT_TRUST_FLOOR')
    for c in ('STEP_DOWN', 'STEP_UP'):
        m = need(rf'pub const {c}: f64 = ([\d.]+);', get['tempered'], 'tempered.rs')
        add(f'lawmath.tempered.{c}', float(m[1]), fmt(m[1]), f'{LAWMATH}/tempered.rs, {c}')
    m = need(r'k = (-\d+) to (\d+)\.', get['tempered'], 'tempered.rs')
    add('lawmath.tempered.bands', int(m[2]) - int(m[1]) + 1, str(int(m[2]) - int(m[1]) + 1),
        f'{LAWMATH}/tempered.rs, band centres 1000 x 2^(k/3), k = {m[1]} to {m[2]}')


def limits(repo):
    src = git(repo, 'show', f'origin/main:{LIMITS}')
    m = need(r'DEFAULT_LADDER_DB: \[f64; 5\] = \[([^\]]+)\];', src, 'limits.rs')
    for i, v in enumerate(m[1].split(',')):
        add(f'limits.ladder_db.{i}', float(v), fmt(v), f'{LIMITS}, DEFAULT_LADDER_DB')
    vals = {}
    for c in ('MAX_PLAYS_PER_RUNG', 'DEFAULT_GATE_PCT', 'DEFAULT_COHERENCE_FLOOR',
              'DEFAULT_IDENTIFICATION_LEVEL_DB', 'SETTLED_IMPROVEMENT_FRACTION', 'PLATEAU_MIN_PLAYS',
              'DIVERGED_RISES', 'DIVERGED_FACTOR', 'RUNG_LEAVE_MAX_TOLERANCES', 'MAX_RISE_DB',
              'MIN_TRUSTED_SHARE', 'LINE_RISE_FLOOR_DB'):
        m = need(rf'pub const {c}: \w+ = (-?[\d.]+);', src, 'limits.rs')
        vals[c] = float(m[1])
        add(f'limits.{c}', vals[c], fmt(m[1]), f'{LIMITS}, {c}')
    s = vals['SETTLED_IMPROVEMENT_FRACTION']
    add('limits.settled_percent', 100 * s, fmt(round(100 * s, 9)),
        f'{LIMITS}, SETTLED_IMPROVEMENT_FRACTION as a percentage')
    add('limits.plateau_window_upper', 1 + s, fmt(round(1 + s, 9)),
        f'{LIMITS}, 1 + SETTLED_IMPROVEMENT_FRACTION, the window (1 - s, 1 + s]')
    add('limits.diverged_errors', vals['DIVERGED_RISES'] + 1, fmt(vals['DIVERGED_RISES'] + 1),
        f'{LIMITS}, DIVERGED_RISES + 1 errors')
    add('limits.diverged_play', vals['DIVERGED_RISES'] + 1, fmt(vals['DIVERGED_RISES'] + 1),
        f'{LIMITS}, DIVERGED_RISES + 1, the play at which a steady rise trips the divergence rule')


def commits(repo):
    head = git(repo, 'rev-parse', '--short=8', 'origin/main').strip()
    if head != MAIN:
        sys.exit(f'origin/main is {head}, not {MAIN}')
    add('main.commit', 0, MAIN, 'git rev-parse origin/main')
    git(repo, 'merge-base', '--is-ancestor', STUDY, 'origin/main')  # raises if not an ancestor
    law = git(repo, 'diff', '--numstat', STUDY, 'origin/main', '--', *LAW_PATHS).strip()
    if law:
        sys.exit('the law paths changed between the study commit and main:\n' + law)
    add('diff.law_paths_lines', 0, '0', f'git diff --numstat {STUDY} origin/main over the law paths: empty')
    ctl = git(repo, 'diff', '--numstat', STUDY, 'origin/main', '--', CONTROLLER).strip().splitlines()
    add('diff.controller_files', len(ctl), str(len(ctl)), f'git diff --numstat {STUDY} origin/main -- {CONTROLLER}')
    for line in ctl:
        a, d, path = line.split('\t')
        name = os.path.basename(path)
        add(f'diff.{name}.added', int(a), a, f'git diff --numstat {STUDY} origin/main, {path}')
        add(f'diff.{name}.removed', int(d), d, f'git diff --numstat {STUDY} origin/main, {path}')


# ---------------------------------------------------------------------------------------------
# The released derivation checks
# ---------------------------------------------------------------------------------------------

FIG2_EXTRA = []
OUT_TEXT = {}


def run_checks():
    """Run each released derivation check; each must end with no failure."""
    for name in CHECKS:
        out = subprocess.run([sys.executable, '-B', os.path.join(HERE, name + '.py')], check=True,
                             capture_output=True, text=True, cwd=HERE).stdout
        need(r'checks failed: 0\s*$', out, name + '.py')
        OUT_TEXT[name] = out
        print(f'ran {name}.py: checks failed: 0')


def from_checks():
    t = OUT_TEXT['derive_walk']
    m = need(r'(\d+) draws: settled / least-squares residual never below 1  \[smallest ratio ([\d.]+)\]', t, 'derive_walk.py')
    add('walk_residual.draws', int(m[1]), m[1], 'derive_walk.py printed output')
    add('walk_residual.smallest_ratio', float(m[2]), m[2], 'derive_walk.py printed output')
    m = need(r'(\d+) draws, both error sides', t, 'derive_walk.py')
    add('walk_settles.draws', int(m[1]), m[1], 'derive_walk.py printed output')
    m = need(r'unweighted residual  \[ratio ([\d.]+) to ([\d.]+),', t, 'derive_walk.py')
    add('walk_settles.weighted_ratio_low', float(m[1]), m[1], 'derive_walk.py printed output')
    add('walk_settles.weighted_ratio_high', float(m[2]), m[2], 'derive_walk.py printed output')

    t = OUT_TEXT['derive_inverse']
    for fl in ('0.05', '0.01'):
        m = need(rf'floor {fl}: largest inverse gain = (\d+) / s_max', t, 'derive_inverse.py')
        add(f'inverse_largest_gain.gain_at_floor_{fl}', int(m[1]), m[1], 'derive_inverse.py printed output')
    for ms in ('10', '100', '250'):
        m = need(rf'delay {ms} ms on a (\d+) Hz grid: linear complex midpoint loss ([\d.]+) %', t, 'derive_inverse.py')
        add(f'interpolation_loss.delay_ms_{ms}', int(ms), ms, 'derive_inverse.py printed output')
        add(f'interpolation_loss.loss_percent_{ms}', float(m[2]), m[2], 'derive_inverse.py printed output')
        add('interpolation_loss.grid_hz', int(m[1]), m[1], 'derive_inverse.py printed output')

    t = OUT_TEXT['derive_matrix']
    table = re.findall(r'^\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*$', t, re.M)
    if len(table) != 6:
        sys.exit('derive_matrix.py: the plays table has not 6 rows')
    fig2 = []
    for s, a, b in table:
        add(f'matrix_rate.s_{s}', float(s), fmt(s), 'derive_matrix.py printed output, plays table')
        add(f'matrix_rate.shipped_{s}', float(a), a, 'derive_matrix.py printed output, shipped g 0.25 floor 0.01')
        add(f'matrix_rate.lawmath_{s}', float(b), b, 'derive_matrix.py printed output, law math g 0.5 floor 0.05')
        fig2.append({'law': 'matrix_shipped', 'axis': 's_over_s_band', 's_ratio': float(s),
                     'plays': float(a)})
        fig2.append({'law': 'matrix_lawmath', 'axis': 's_over_s_band', 's_ratio': float(s),
                     'plays': float(b)})

    t = OUT_TEXT['derive_convergence']
    for phi, g in re.findall(r'phi (\d+): best g rho = cos\(phi\).*?plays for tenfold ([\d.]+)\]', t):
        add(f'best_gain.phi_{phi}', int(phi), phi, 'derive_convergence.py printed output')
        add(f'best_gain.plays_{phi}', float(g), g, 'derive_convergence.py printed output')
    m = need(r'radius ([\d.]+), the error grows before it falls  \[([\d. ]+)\]', t, 'derive_convergence.py')
    add('transient_growth.radius', float(m[1]), m[1], 'derive_convergence.py printed output')
    add('transient_growth.sequence', 0, m[2], 'derive_convergence.py printed output, error over plays')
    t = OUT_TEXT['derive_moved_resonance']
    m = need(r'delta 1\.0: max phase = 2 arctan\(delta\) at x = -delta  \[([\d.]+) deg', t, 'derive_moved_resonance.py')
    add('moved_resonance.phase_at_one_bandwidth', float(m[1]), fmt(round(float(m[1]))), 'derive_moved_resonance.py printed output')
    m = need(r'bandwidths: \{10: ([\d.]+), 20: ([\d.]+), 50: ([\d.]+)\}', t, 'derive_moved_resonance.py')
    for q, g in ((10, 1), (20, 2), (50, 3)):
        add(f'moved_resonance.Q', q, str(q), 'derive_moved_resonance.py printed output')
        add(f'moved_resonance.move_Q{q}', float(m[g]), m[g], 'derive_moved_resonance.py printed output')

    t = OUT_TEXT['derive_gradient']
    for s, g, mm in re.findall(r's/s_max ([\d.]+): gradient ([\d.]+), matrix ([\d.]+)', t):
        add(f'gradient_rate.gradient_{s}', float(g), g, 'derive_gradient.py printed output')
        add(f'gradient_rate.matrix_{s}', float(mm), mm, 'derive_gradient.py printed output')
        fig2.append({'law': 'gradient', 'axis': 's_over_s_line', 's_ratio': float(s),
                     'plays': float(g)})
    m = need(r'crossover ([\d.]+); at ([\d.]+): gradient ([\d.]+), matrix ([\d.]+) plays', t, 'derive_gradient.py')
    for k, g in (('crossover', 1), ('at', 2), ('gradient_at', 3), ('matrix_at', 4)):
        add(f'gradient_rate.{k}', float(m[g]), m[g], 'derive_gradient.py printed output')
    fig2.append({'law': 'gradient', 'axis': 's_over_s_line', 's_ratio': float(m[2]),
                 'plays': float(m[3])})

    t = OUT_TEXT['derive_paired']
    for c, r in re.findall(r'2 x 2, coupling ([\d.j]+): radius = .*?\[([\d.]+) ', t):
        add(f'paired_coupling.coupling_{c}', 0, c.rstrip('j'), 'derive_paired.py printed output')
        add(f'paired_coupling.radius_{c}', float(r), r, 'derive_paired.py printed output')

    t = OUT_TEXT['derive_followed']
    for mdr, r in re.findall(r'm = (\d+): sqrt\(trace\) of pure noise per segment = ([\d.]+) x', t):
        add(f'followed_noise_test.m_{mdr}', int(mdr), mdr, 'derive_followed.py printed output')
        add(f'followed_noise_test.sqrt_trace_{mdr}', float(r), r, 'derive_followed.py printed output')
    for mdr, x in re.findall(r'm = (\d+): .*?a 10x test is then ([\d.]+)x the total noise', t):
        add(f'followed_noise_test.threshold_over_total_{mdr}', float(x), x, 'derive_followed.py printed output')

    t = OUT_TEXT['derive_tempered']
    for c, v in re.findall(r'margin at coherence ([\d.]+): min\(1, margin\) = ([\d.]+)', t):
        add(f'tempered_margin.coherence_{c}', float(c), c, 'derive_tempered.py printed output')
        add(f'tempered_margin.margin_{c}', float(v), fmt(round(float(v), 4)) if float(v) in (0, 1) else v,
            'derive_tempered.py printed output')
    m = need(r'\[([\d.]+) in power', t, 'derive_tempered.py')
    add('tempered_margin.step_back_power', float(m[1]), m[1], 'derive_tempered.py printed output')
    for rho, phi, grew, prod in re.findall(r'rho ([\d.]+), phi ([\d.]+): first run of rises.*?'
                                           r'\[grew x([\d.]+) over \d+ plays; product ([\d.]+);', t):
        add(f'tempered_rises.rho_{rho}', float(rho), fmt(rho), 'derive_tempered.py printed output')
        add(f'tempered_rises.phi_{phi}', float(phi), fmt(phi), 'derive_tempered.py printed output')
        add(f'tempered_rises.grew_{rho}', float(grew), grew, 'derive_tempered.py printed output')
        add(f'tempered_rises.product_{rho}', float(prod), prod, 'derive_tempered.py printed output')
    m = need(r'100 deg, fixed gain 0\.25: error x([\d.]+) after (\d+) steps', t, 'derive_tempered.py')
    add('tempered_90_degrees.phase', 100, '100', 'derive_tempered.py printed output')
    add('tempered_90_degrees.fixed_growth', float(m[1]), m[1], 'derive_tempered.py printed output')
    add('tempered_90_degrees.steps', int(m[2]), m[2], 'derive_tempered.py printed output')
    m = need(r'without step back: largest x([\d.]+)', t, 'derive_tempered.py')
    add('tempered_90_degrees.no_step_back_largest', float(m[1]), m[1], 'derive_tempered.py printed output')
    m = need(r'with step back: largest x([\d.]+), last x([\d.]+)', t, 'derive_tempered.py')
    add('tempered_90_degrees.step_back_largest', float(m[1]), m[1], 'derive_tempered.py printed output')
    add('tempered_90_degrees.step_back_last', float(m[2]), m[2], 'derive_tempered.py printed output')
    for rho, phi, fx, a, b, rate in re.findall(
            r'rho ([\d.]+), phi ([\d.]+): gain limit [\d.]+ \(fixed gain 0\.25 grows x([\d.]+) a play\); '
            r'tempered over plays (\d+)-(\d+) falls x([\d.]+) a play', t):
        add(f'tempered_where_fixed_diverges.rho_{rho}', float(rho), fmt(rho), 'derive_tempered.py printed output')
        add(f'tempered_where_fixed_diverges.phi_{phi}', float(phi), fmt(phi), 'derive_tempered.py printed output')
        add(f'tempered_where_fixed_diverges.fixed_{rho}', float(fx), fx, 'derive_tempered.py printed output')
        add(f'tempered_where_fixed_diverges.rate_{rho}', float(rate), rate, 'derive_tempered.py printed output')
        add('tempered_where_fixed_diverges.plays_from', int(a), a, 'derive_tempered.py printed output')
        add('tempered_where_fixed_diverges.plays_to', int(b), b, 'derive_tempered.py printed output')
    m = need(r'(\d+) bands, centres .*?\[([\d.]+) to ([\d.]+) Hz\]', t, 'derive_tempered.py')
    add('tempered_bands.bands', int(m[1]), m[1], 'derive_tempered.py printed output')
    add('tempered_bands.centre_low', float(m[2]), m[2], 'derive_tempered.py printed output')
    add('tempered_bands.centre_high', float(m[3]), m[3], 'derive_tempered.py printed output')
    m = need(r'covered ([\d.]+) to ([\d.]+) Hz', t, 'derive_tempered.py')
    add('tempered_bands.edge_low', float(m[1]), m[1], 'derive_tempered.py printed output')
    add('tempered_bands.edge_high', float(m[2]), m[2], 'derive_tempered.py printed output')

    t = OUT_TEXT['derive_guards']
    m = need(r'= 0\.02 of the largest line at floor 40 dB  \[([\d.]+)\]', t, 'derive_guards.py')
    add('guard_growth_cap.quiet_line', float(m[1]), m[1], 'derive_guards.py printed output')
    m = need(r'6 dB = x([\d.]+); 120 dB = x1e\+06', t, 'derive_guards.py')
    add('guard_growth_cap.factor_6db', float(m[1]), m[1], 'derive_guards.py printed output')
    for pct in re.findall(r'a fall of (\d+) % on play 2', t):
        add(f'rung_rule.fall_{pct}', int(pct), pct, 'derive_guards.py printed output')
    return fig2


def read_facts():
    """../data/facts.csv: key, value, label."""
    with open(os.path.join(DATA, 'facts.csv'), newline='') as f:
        return {r['key']: r for r in csv.DictReader(f)}


def plays_for_tenfold(factor):
    """Plays for a tenfold fall of an error multiplied by `factor` each play."""
    return math.log(10) / -math.log(factor)


def from_equations(facts):
    """The numbers computed here from the equations, with constants read from the code at main."""
    # followed's noise test: on noise alone sqrt(trace G_dd) is sqrt(m) times one drive's noise, so a
    # test at noise_multiple times one drive's noise passes at noise_multiple / sqrt(m) times the
    # total noise. Stated to two significant figures.
    nm = VALUES['lawmath.followed.noise_multiple']
    src = f'{LAWMATH}/followed.rs, noise_multiple / sqrt(m) for m drives'
    for m, k in ((1, 'one'), (4, 'four'), (12, 'twelve')):
        text = f'{nm / math.sqrt(m):.2g}'
        add(f'followed_noise_test.pass_{k}', float(text), text, src + f', m = {m}')
    add('followed_noise_test.m_twelve', 12, '12', src + ', twelve drives')
    # followed's blend: with an exact one-play estimate and coherence c the row's model error is
    # multiplied by 1 - w c each play, w the update ratio; at c = 1.
    w = VALUES['lawmath.followed.update_ratio']
    factor = 1 - w * 1.0
    src = f'{LAWMATH}/followed.rs, update_ratio w: 1 - w c at coherence c = 1'
    add('followed_blend_rate.factor', factor, fmt(factor), src)
    text = f'{plays_for_tenfold(factor):.1f}'
    add('followed_blend_rate.plays', float(text), text, src + ', plays for a tenfold fall')
    # gradient on an exact model multiplies direction i by 1 - g (s_i / s_line)^2 each play; the
    # point at s = s_line, checked first against the points derive_gradient.py prints.
    g = VALUES['lawmath.gradient.gain']
    for key, value in VALUES.items():
        if key.startswith('gradient_rate.gradient_') and key[23:].replace('.', '').isdigit():
            r = float(key[23:])
            if abs(plays_for_tenfold(1 - g * r * r) - value) > 0.051:
                sys.exit(f'the rate of gradient does not reproduce derive_gradient.py at {r}')
    src = f'{LAWMATH}/gradient.rs, gain g: 1 - g (s/s_line)^2 at s = s_line'
    text = f'{plays_for_tenfold(1 - g):.1f}'
    add('gradient_rate.gradient_1', float(text), text, src + ', plays for a tenfold fall')
    add('gradient_rate.s_1', 1, '1', src)
    FIG2_EXTRA.append({'law': 'gradient', 'axis': 's_over_s_line', 's_ratio': 1.0,
                       'plays': float(text)})
    f = facts['independent_check_faults']
    add('check.faults', int(f['value']), f['value'], 'data/facts.csv, independent_check_faults')
    n = VALUES['lawmath.peak_clamp.bisection_steps']
    add('guard_cap_bisection.bisection', n, str(n), f'{LAWMATH}/clamp.rs, peak clamp loop')
    m = need(r'over (\d+) draws \(no counterexample found', OUT_TEXT['derive_tempered_bound'],
             'derive_tempered_bound.py')
    add('tempered_rises.draws', int(m[1]), m[1],
        'derive_tempered_bound.py printed output, non-normal two-drive line')


def tempered_traces():
    """Figure 3's traces from derive_tempered.py's own walk; importing it prints its checks."""
    sys.dont_write_bytecode = True
    sys.path.insert(0, HERE)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        import derive_tempered as tw  # noqa: E402  (prints its checks)
    sys.path.pop(0)
    if buf.getvalue().strip() != OUT_TEXT['derive_tempered'].strip():
        sys.exit('derive_tempered.py printed something else when imported than when run')
    out = []
    lam_a = complex(math.cos(math.radians(100)), math.sin(math.radians(100)))
    fixed_a, _ = tw.walk(lam_a, 61, adapt=False, step_back=False)
    nosb_a, _ = tw.walk(lam_a, 121, step_back=False)
    sb_a, _ = tw.walk(lam_a, 121)
    lam_b = 8.0 * complex(math.cos(math.radians(70)), math.sin(math.radians(70)))
    fixed_b, _ = tw.walk(lam_b, 31, adapt=False, step_back=False)
    sb_b, _ = tw.walk(lam_b, 121)
    for k in range(121):
        out.append({
            'step': k,
            'a_fixed': f'{fixed_a[k]:.6g}' if k < len(fixed_a) else '',
            'a_tempered_no_step_back': f'{nosb_a[k]:.6g}',
            'a_tempered': f'{sb_a[k]:.6g}',
            'b_fixed': f'{fixed_b[k]:.6g}' if k < len(fixed_b) else '',
            'b_tempered': f'{sb_b[k]:.6g}',
        })
    # The traces restate the printed numbers they are drawn beside.
    if (abs(fixed_a[59] - VALUES['tempered_90_degrees.fixed_growth']) > 0.05
            or abs(max(sb_a) - VALUES['tempered_90_degrees.step_back_largest']) > 5e-5):
        sys.exit("figure 3 traces do not reproduce derive_tempered.py's 100-degree case")
    return out, tw.GAIN


# Figure 1 is a schematic of the run as the controller orders it; each box names where the code does it.
RUN = [
    ('arm', 'controller', 'Arm the run', 'run.rs'),
    ('identify', 'controller', 'Identify once, at the first rung\'s drive level', 'limits.rs DEFAULT_LEVEL_RULE'),
    ('predict', 'controller', 'Prediction: first drive, reachable reference, unreachable part', 'predict.rs'),
    ('hold', 'guard', 'Reach hold: per control, unreachable and untrusted share against the gate', 'run.rs:1457-1474'),
    ('review', 'controller', 'Review, then test level', 'run.rs'),
    ('play', 'controller', 'Play the record at the rung', 'run.rs'),
    ('judge', 'controller', 'Judge every control', 'run.rs:2128'),
    ('law', 'law', 'The law: next drive from this play', 'law.rs (controller crate)'),
    ('guards', 'guard', 'Guards on the new drive: clamps, caps, ceilings, envelope', 'clamp.rs; run.rs:1862-1880'),
    ('rung', 'guard', 'Rung rule: play again, leave, or end (plateau, divergence)', 'run.rs:3035-3081'),
]


def write(name, rows, fields):
    with open(os.path.join(DATA, name), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print('wrote data/' + name, len(rows), 'rows')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('hertzforge_repo', metavar='HERTZFORGE_REPO',
                    help='a clone of the public Hertzforge repository whose origin/main is ' + MAIN)
    a = ap.parse_args()
    laws = builtin(a.hertzforge_repo)
    lawmath(a.hertzforge_repo)
    limits(a.hertzforge_repo)
    commits(a.hertzforge_repo)
    run_checks()
    fig2 = from_checks()
    from_equations(read_facts())
    traces, gain = tempered_traces()
    add('fig3.gain', gain, fmt(gain), 'derive_tempered.py, GAIN')
    os.makedirs(DATA, exist_ok=True)
    write('numbers.csv', ROWS, ['key', 'value', 'text', 'source'])
    fig2 += FIG2_EXTRA
    write('fig2_rate.csv', sorted(fig2, key=lambda r: (r['law'], r['s_ratio'])),
          ['law', 'axis', 's_ratio', 'plays'])
    write('fig3_tempered.csv', traces, list(traces[0]))
    write('fig1_run.csv', [dict(zip(['step', 'kind', 'label', 'where'], r)) for r in RUN],
          ['step', 'kind', 'label', 'where'])
    write('stated_limits.csv', [{'law': k, 'limit': v['__limit__']} for k, v in laws.items()],
          ['law', 'limit'])


if __name__ == '__main__':
    main()
