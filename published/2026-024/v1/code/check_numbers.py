"""Check that every number in article.md is either written by negative_results.py into data/numbers.csv or is
one of the stated constants listed below with where it is stated. Prints every number that is neither,
and exits 1 if there is any.

The figures' alt text is checked too, except for what it reads off a figure by eye: a number after
"about" (with the number after its "and" or "to"). What this check cannot do: it matches a number's
text, not its meaning, so a number written in the wrong place, or against the wrong key, passes as long
as the same text appears in numbers.csv or the constants. A sign is checked: -1.56 does not match 1.56.
It does not check numbers written as words. It also fails if a private record identifier appears in
data/README.md, code/README.md, a text cell of a released CSV or any line of code/*.py, or if a
deposit file name that negative_results.py lists starts with a record id. Its own list of identifiers
is built from fragments, so this file passes its own scan. See code/README.md. Copyright 2026 Kevin Cross. MIT license."""
import ast
import csv
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')

# Settings and rules of the screen, stated in the screening plan (section 6) and in the record of the
# screen's design and batch; structural numbers (sections, seeds, system sizes, dates). Not results.
CONSTANTS = {
    # Seeds: screen structures 0 to 2, noise seed 11
    '0', '1', '2', '11',
    # The record grid: 16 s at 8,192 Hz, forcing 20 to 2,000 Hz; the 131,072-frame play
    '16', '8,192', '20', '2,000', '131,072',
    # The ladder: rungs -12 to 0 dB in 3 dB steps, 5 rungs, at most 8 plays a rung, 40 in all;
    # tolerance 10 percent; divergence after two rises or 1.5 times the rung's best
    '-12', '-9', '-6', '-3', '5', '8', '40', '10', '1.5',
    # The pass rule [plan 6]: test lines +0.5, +1, 2x, +2 ends, -1 dB, 5 of 6, 3 dB; 36 linear pairs,
    # 72 nonlinear runs, 6 structures a cell, 108 runs an arm, 1,080 main runs, 10 arms, 18 structures
    '+0.5', '0.5', '+1', '-1', '3', '6', '36', '72', '108', '1,080', '18', '4',
    # Law settings: matrix floor 0.01 and gain 0.25; gradient and paired gain 0.5, paired floor 0.05;
    # published truncation 1,000; least_effort drive penalty 0.01, step 3.0 (raised from 1.0); the
    # closed form's penalties 0.001 and 0.003; band transition at 500 Hz, blend 354 to 707 Hz
    '0.01', '0.25', '0.05', '1,000', '3.0', '1.0', '0.001', '0.003', '500', '354', '707', '100',
    # Systems: 6 shakers, 6 or 12 controls; the kept control numbers of the band transition (0 to 11)
    '12', '7', '9',
    # The data license, CC BY 4.0
    '4.0',
    # Dates, documents and versions
    '2026', '0.2', '2026-018',
    # Sections and subsections of this article
    '2.1', '2.2', '2.3', '4.1', '4.2', '4.3', '4.4', '4.5', '4.6', '4.7', '4.8', '5.1', '5.2', '5.3',
    '5.4', '5.5', '5.6', '5.7', '6.1', '6.2',
}


# Private record identifiers that must not appear in the released bundle's READMEs, in any text cell
# of its CSVs or in its code: ledger, experiment and did-not-work ids, derivation steps, numbered
# disagreements, rulings of the record's owner, its internal file names and folders, and local
# paths. The map from the article to these identifiers is kept outside the released bundle. Each
# pattern is written as fragments joined at run time (J), so that this list does not match itself
# when code/*.py is scanned.
J = ''.join
PRIVATE = re.compile('|'.join([
    J([r'\bMT', r'WR-[A-Z]']), J([r'\bDN', r'W-']), J([r'\bE', r'-\d']), J([r'\bD\d+', r'\.\d+\b']),
    J([r'\bdisagree', r'ments? \d']), J([r"\bowner'?s (?:call", r"|ruling|decision)"]),
    J([r'\b(?:R_)?Aud', r'it\.md\b']), J([r'\bFree', r'ze\b']),
    J(['Did_Not', '_Work']), J(['Claims', '_Ledger']), J([r'Deriva', r'tions(?:_Check\w*)?\.md']),
    J(['Experiment', '_Log']), J(['Candidate', '_Laws']), J(['How_This', '_Was_Made']),
    J(['Agreement', '_2_Plan']), J([r'\bsession', r'[ _-]?log']), J(['Session', '_Log']),
    J([r'\b0[0-9]', r'_[A-Z][A-Za-z_]+']), J([r'\bRegister', r' S\d']), J([r'\bsource notes', r'? S\d']),
    J([r'\bexperi', r'ments/']), J([r'(?<![\w.$/-])o', r'ut/']), J(['/Us', 'ers/']), J(['~', '/']),
    J(['KC', 'SC']),
]), re.IGNORECASE)
# The same ids in lower case at the head of a key or a key's part (a letter or two and digits, then _), as
# a released CSV would carry them in a key column, or a deposit file would in its name. Case-sensitive;
# CSV cells and the deposit file names that negative_results.py lists (its *_FILES tables) only.
RECORD_KEY = re.compile(r'(?<![A-Za-z0-9])(?:[bcdepr]\d+[a-z]?|e\d+e\d+)_')


def private_ids():
    """Every private identifier in data/README.md, code/README.md, the released CSVs' text cells and
    code/*.py."""
    found = []
    code = sorted('code/' + os.path.basename(p) for p in glob.glob(os.path.join(HERE, '*.py')))
    for name in ['data/README.md', 'code/README.md'] + code:
        with open(os.path.join(ROOT, name)) as f:
            for i, line in enumerate(f, 1):
                found += [f'{name}:{i}: {m[0]}' for m in PRIVATE.finditer(line)]
    for path in sorted(glob.glob(os.path.join(ROOT, 'data', '*.csv'))):
        name = 'data/' + os.path.basename(path)
        with open(path, newline='') as f:
            for i, row in enumerate(csv.reader(f), 1):
                for cell in row:
                    try:
                        float(cell.replace(',', ''))
                        continue
                    except ValueError:
                        pass
                    found += [f'{name}:{i}: {m[0]}' for m in PRIVATE.finditer(cell)]
                    found += [f'{name}:{i}: key prefix {m[0]}' for m in RECORD_KEY.finditer(cell)]
    for name, i, file in deposit_names():
        found += [f'{name}:{i}: deposit file name {file!r}, prefix {m[0]}' for m in RECORD_KEY.finditer(file)]
    return found


def deposit_names():
    """Each deposit file name in the *_FILES tables of code/negative_results.py, with its line."""
    path = os.path.join(HERE, 'negative_results.py')
    names = []
    for node in ast.walk(ast.parse(open(path).read())):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id.endswith('_FILES')
                                                for t in node.targets):
            for v in ast.walk(node.value):
                if isinstance(v, ast.Constant) and isinstance(v.value, str):
                    names.append(('code/negative_results.py', v.lineno, v.value))
    if not names:
        raise SystemExit('no *_FILES table found in code/negative_results.py')
    return names

def main():
    text = open(os.path.join(ROOT, 'article.md')).read()
    # Leave out code spans (commits, keys), links, figure file names, citation keys, record ids
    # (derivation steps, experiment, ledger and did-not-work ids, source notes) and system names.
    text = re.sub(r'`[^`]*`', ' ', text)
    text = re.sub(r'\(figures/[^)]*\)', ' ', text)
    text = re.sub(r'data="[^"]*"', ' ', text)
    text = re.sub(r'https?://\S+', ' ', text)
    text = re.sub(r'\[@[^\]]*\]', ' ', text)
    text = re.sub(r'orcid\.org/\S+', ' ', text)
    text = re.sub(r'10\.5281/zenodo\.\d+', ' ', text)
    text = re.sub(r'^(?:id|date): .*$', ' ', text, flags=re.M)  # the editors' id and date
    text = re.sub(r'frame-\d+x\d+', ' ', text)
    text = re.sub(r'\b20\d\d-\d\d-\d\d\b', ' ', text)  # dates
    text = re.sub(J([r'\b(?:D\d+(?:\.\d+)?|E', r'-\d+|MT', r'WR-C-\d+|DN', r'W-[RS]\d+|S\d+|C\d+|R\d+)\b']),
                  ' ', text)
    text = re.sub(r'\bD\d+\.\d+ to D\d+\.\d+\b', ' ', text)
    text = re.sub(r'\b(?:Sections?|Figure) \d+(?:\.\d+)?', ' ', text)
    text = re.sub(r'^#+ \d+(?:\.\d+)?\.? ', '# ', text, flags=re.M)
    text = re.sub(r'\b\d+ x \d+\b', ' ', text)  # system sizes, shakers x controls
    text = re.sub(r'\(a\)|\(b\)', ' ', text)

    def alt(m):
        return re.sub(r'\babout [-\d.,]+(?: (?:and|to) [-\d.,]+)?', ' ', m[0])
    text = re.sub(r'fig-alt="[^"]*"', alt, text)
    known = set(CONSTANTS)
    with open(os.path.join(ROOT, 'data', 'numbers.csv'), newline='') as f:
        for r in csv.DictReader(f):
            for part in re.split(r'[ ;]+|,(?=\s)', r['text']):
                known.add(part.strip().rstrip(','))
            known.add(r['text'].strip())
    tokens = re.findall(r'[-+]?\d[\d,]*(?:\.\d+)?(?:e-?\d+)?', text)
    bad = []
    for t in tokens:
        t = t.rstrip(',')
        u = t.lstrip('+')
        if t in known or u in known or ('+' + u) in known:
            continue
        bad.append(t)
    print(f'{len(tokens)} numbers in the article; {len(tokens) - len(bad)} found in numbers.csv or the constants')
    for t in sorted(set(bad), key=lambda x: (len(x), x)):
        print('  not found:', t)
    leaks = private_ids()
    print(f'private record identifiers in the released READMEs, CSVs and code: {len(leaks)}')
    for x in leaks:
        print('  private:', x)
    return 1 if bad or leaks else 0


if __name__ == '__main__':
    sys.exit(main())
