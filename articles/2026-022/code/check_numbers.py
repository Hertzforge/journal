"""Check that every number in article.md is either written by primer_numbers.py into data/numbers.csv
or is one of the structural constants listed below. Prints every number that is neither, and exits 1
if there is any.

The equations are checked too: a numeral inside $...$ must be in numbers.csv or in MATH_CONSTANTS,
the small integers of the formulas themselves (a square, a half, the 20 of a decibel). The figures' alt
text is checked except for what it reads off a figure by eye: a number after "about". What this check
cannot do: it matches a number's text, not its meaning, so a number written in the wrong place, or
against the wrong key, passes as long as the same text appears in numbers.csv or the constants. A sign
is checked: -12 does not match 12. It does not check numbers written as words. It also fails if a
private record identifier appears in data/README.md, code/README.md, a text cell of a released CSV,
or anywhere in code/*.py (docstrings, comments, messages, source labels and key names; the pattern
lists of this file, between its scan-off and scan-on markers, are exempt). See code/README.md.
Copyright 2026 Kevin Cross. MIT license."""
import csv
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')

# Structural numbers, not results or settings: the year and the data license.
CONSTANTS = {
    '2026',          # the year of the record and the DECISIONS rows
    '4.0',           # the data license, CC BY 4.0
}
# Numerals inside the equations: exponents and indices (k+1, the -1 of an inverse), the 2 of a bound
# and of a square, and the 10 and 20 of a decibel.
MATH_CONSTANTS = {'0', '1', '2', '+1', '-1', '10', '20'}


def strip(text):
    """Remove what is not a stated number: code, links, keys, record ids, dates, heading numbers."""
    text = re.sub(r'`[^`]*`', ' ', text)
    text = re.sub(r'\(figures/[^)]*\)', ' ', text)
    text = re.sub(r'data="[^"]*"', ' ', text)
    text = re.sub(r'https?://\S+', ' ', text)
    text = re.sub(r'github\.com/\S+', ' ', text)
    text = re.sub(r'\[@[^\]]*\]', ' ', text)
    text = re.sub(r'orcid\.org/\S+', ' ', text)
    text = re.sub(r'\b20\d\d-\d\d-\d\d\b', ' ', text)  # dates
    # private-scan: off
    text = re.sub(r'\bD\d+\.\d+ to D\d+\.\d+\b', ' ', text)
    text = re.sub(r'\b(?:D\d+(?:\.\d+)?|E-\d+|MTWR-C-\d+|C-\d+|S\d+|C\d+)\b', ' ', text)
    # private-scan: on
    text = re.sub(r'\bSAND\d{4}-\d+C\b', ' ', text)  # a report number, not a quantity
    text = re.sub(r'\b(?:Sections?|Figures?|Tables?) \d+(?:\.\d+)?', ' ', text)
    text = re.sub(r'\bdisagreements? \d+(?: (?:to|and) \d+)?', ' ', text)
    text = re.sub(r'\bfindings? \d+', ' ', text)
    text = re.sub(r'^#+ \d+(?:\.\d+)?\.? ', '# ', text, flags=re.M)
    text = re.sub(r'#\d+', ' ', text)  # pull requests and issues
    text = re.sub(r'\b[a-z_]+\.rs(?::\d+(?:-\d+)?)?', ' ', text)  # file names and line refs
    text = re.sub(r'\b[a-z_]+\d+\b', ' ', text)  # keys such as d08, c05
    text = re.sub(r'\bClaude Opus [\d.]+|claude-opus-[\d-]+', ' ', text)
    text = re.sub(r'\b\d+ by \d+\b', ' ', text)  # setup shapes, n by m
    text = re.sub(r'\(a\)|\(b\)', ' ', text)
    text = re.sub(r'\bEqs?\. \d+(?:\.\d+)?(?: (?:to|and) \d+(?:\.\d+)?)?', ' ', text)
    text = re.sub(r'\b(?:Theorem|Remark|Algorithm|Section) \d+(?:\.\d+)*', ' ', text)
    text = re.sub(r'\bp\. \d+', ' ', text)

    def alt(m):
        return re.sub(r'\babout [-\d.,]+', ' ', m[0])
    return re.sub(r'fig-alt="[^"]*"', alt, text)


# Private record identifiers that must not appear in the released bundle's READMEs, in any text cell
# of its CSVs or in its code: ledger, experiment and did-not-work ids, derivation steps, numbered
# disagreements, rulings of the record's owner, the record's internal file names and folders, and local paths.
# private-scan: off
PRIVATE = re.compile('|'.join([
    r'\bMTWR-[A-Z]', r'\bDNW-', r'\bE-\d', r'\bD\d+\.\d+\b', r'\bdisagreements? \d',
    r"\bowner'?s (?:call|ruling|decision)", r'\b(?:R_)?Audit\.md\b', r'\bFreeze\.md\b',
    r'Did_Not_Work', r'Claims_Ledger', r'Derivations(?:_Check\w*)?\.md', r'Experiment_Log',
    r'Candidate_Laws', r'How_This_Was_Made', r'Agreement_2_Plan', r'\bsession[ _-]?log',
    r'Session_Log', r'\b0[0-9]_[A-Z][A-Za-z_]+', r'\bRegister S\d', r'\bsource notes? S\d',
    r'\bexperiments/', r'(?<![\w.$/-])out/', r'/Users/', r'~/', r'KC' r'SC',  # split, so the name is not written whole
]), re.IGNORECASE)
# The same ids in lower case at the head of a key or a key's part (e19_, c7_, d2b_, r14_, e16e17_), as
# a released CSV would carry them in a key column. Case-sensitive, and CSV cells only.
RECORD_KEY = re.compile(r'(?<![A-Za-z0-9])(?:[bcdepr]\d+[a-z]?|e\d+e\d+)_')
# In code/*.py, also: a derivation step or ledger id written as a key or heading (D7.5.pass_one,
# C45.draws, D8, D4b), the record's check scripts and outputs by name (d08_tempered.py,
# c05_tempered_bound.txt), and the private files of the draft folder.
CODE_PRIVATE = re.compile('|'.join([
    r'\b[CD]\d+[a-z]?(?:\.\d+)?\.[A-Za-z_]', r'\bD\d+b?\b', r'\b[cd]\d+b?_\w+\.(?:py|txt)\b',
    r'RECORD_MAP', r'_record/', r'\bREVIEW_\d', r'\bREVISION_\d',
]))
# private-scan: on
SCAN_OFF, SCAN_ON = '# private-scan: ' + 'off', '# private-scan: ' + 'on'


def private_ids():
    """Every private identifier in data/README.md, code/README.md and the released CSVs' text cells."""
    found = []
    for name in ('data/README.md', 'code/README.md'):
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
    for path in sorted(glob.glob(os.path.join(ROOT, 'code', '*.py'))):
        name = 'code/' + os.path.basename(path)
        scan = True
        with open(path) as f:
            for i, line in enumerate(f, 1):
                if name == 'code/check_numbers.py' and line.strip() in (SCAN_OFF, SCAN_ON):
                    scan = line.strip() == SCAN_ON
                    continue
                if not scan:
                    continue
                found += [f'{name}:{i}: {m[0]}' for m in PRIVATE.finditer(line)]
                found += [f'{name}:{i}: {m[0]}' for m in CODE_PRIVATE.finditer(line)]
    return found


def main():
    raw = open(os.path.join(ROOT, 'article.md')).read()
    raw = raw.split('\n---\n', 1)[1] if raw.startswith('---') else raw  # front matter: abstract only
    head = open(os.path.join(ROOT, 'article.md')).read().split('\n---\n', 1)[0]
    abstract = head.split('abstract: >', 1)[1] if 'abstract: >' in head else ''
    raw = abstract + '\n' + raw
    math = re.findall(r'\$\$.*?\$\$|\$[^$\n]+\$', raw, flags=re.S)
    prose = re.sub(r'\$\$.*?\$\$|\$[^$\n]+\$', ' ', raw, flags=re.S)
    prose = re.sub(r'\{#(?:eq|tbl|fig)-[a-z-]+\}', ' ', prose)
    prose = strip(prose)
    known = set(CONSTANTS)
    with open(os.path.join(ROOT, 'data', 'numbers.csv'), newline='') as f:
        for r in csv.DictReader(f):
            for part in re.split(r'[ ;]+', r['text']):
                known.add(part.strip().rstrip(','))
            known.add(r['text'].strip())
    pattern = r'[-+]?\d[\d,]*(?:\.\d+)?(?:e-?\d+)?'
    bad = []
    tokens = [t.rstrip(',') for t in re.findall(pattern, prose)]
    for t in tokens:
        if t in known or t.lstrip('+') in known:
            continue
        bad.append(t)
    mtokens = []
    for m in math:
        m = re.sub(r'\\[A-Za-z]+', ' ', m)  # commands such as \log, \cdot
        mtokens += [t.rstrip(',') for t in re.findall(pattern, m)]
    for t in mtokens:
        if t in MATH_CONSTANTS or t in known:
            continue
        bad.append('math ' + t)
    # Each law's stated limit is quoted as its declaration at main has it (data/stated_limits.csv).
    flat = ' '.join(raw.split())
    with open(os.path.join(ROOT, 'data', 'stated_limits.csv'), newline='') as f:
        for r in csv.DictReader(f):
            if '"' + r['limit'] + '"' not in flat:
                bad.append(f"quote of {r['law']}'s stated limit")
    # The research record's private identifiers, and references to its unpublished rulings and
    # catalog, stay out of the article.
    full = open(os.path.join(ROOT, 'article.md')).read()
    # private-scan: off
    for pat in (r'\bD\d+\.\d+\b', r'\bD\d+b?\b(?= |,|\))', r'MTWR-C', r'\bC-\d+\b',
                r'\bdisagreements? \d', r'\bfindings? \d', r'derivation record', r'second-party',
                r"owner's ruling", r'decisions log', r'(?i)candidate catalog', r'\bDNW\b'):
        for m in re.finditer(pat, full):
            bad.append(f'record identifier {m[0]!r}')
    # private-scan: on
    n = len(tokens) + len(mtokens)
    print(f'{n} numbers in the article ({len(mtokens)} in equations); '
          f'{n - len(bad)} found in numbers.csv or the constants')
    for t in sorted(set(bad), key=lambda x: (len(x), x)):
        print('  not found:', t)
    leaks = private_ids()
    print(f'private record identifiers in the released READMEs, CSVs and code: {len(leaks)}')
    for x in leaks:
        print('  private:', x)
    return 1 if bad or leaks else 0


if __name__ == '__main__':
    sys.exit(main())
