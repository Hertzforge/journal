"""Check that every number in article.md is either written by suite_results.py into data/numbers.csv or
is one of the format's stated constants listed below with where it is stated. Prints every number that
is neither, and exits 1 if there is any.

The figures' alt text is checked too, except for what it reads off a figure by eye: a number after
"about" (with the number after its "and" or "to"), and an axis span "from X to Y". What this check
cannot do: it matches a number's text, not its meaning, so a number written in the wrong place, or
against the wrong key, passes as long as the same text appears anywhere in numbers.csv or the
constants. It does not check numbers written as words, other than those listed. It also fails if a
private record identifier appears in data/README.md, code/README.md, a text cell of a released CSV or
any line of code/*.py (this file's own pattern block, between its two marker lines, excepted).
See code/README.md.
Copyright 2026 Kevin Cross. MIT license."""
import csv
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')

# Constants of the suite, stated in twr/FORMAT_TWR.md (section in brackets), of the standards quoted, of
# the Random suite, or structural (section and figure numbers, system names). Not results.
CONSTANTS = {
    # The record grid and kinds [1]
    '131,072', '8,192', '16', '512', '129,024', '15.75', '1,536', '20', '2,000', '0.1', '0.25', '-3',
    '-6', '-9', '-12', '0', '40', '4', '1', 'eight',
    # The references and the rest taper [3]
    '256', '768', '1e-3',
    # The ladder and the guards [5]
    '8', '5', '50', '1.5', '10', '1000', '120', '64', '3', '2', '0.5', '6',
    # The readings [6]
    '1,024',
    # The agreement's lines [8]
    '95', '1e-12',
    # The engine's law-call budget [8, second agreement]
    # The standards: method and paragraph numbers, clause figures
    '525.2', '527.2', '514.8', '516.8', '519.8', '1.2.1', '4.5.3', '4.2.2', '810', '20', '-6', '+3',
    # The Random suite's systems and seeds (structure names) [8]
    '12', '24', '9', '13', '14', '15', '17', '19', '30', '31', '32', '33', '34', '35', '41', '110',
    '111', '112', '113', '114', '115', '116', '117', '118', '119', '7', '6x6',
    # Documents, versions, dates
    '0.2', '2026', '0.1', '4.0', '2026-020',
    # Seed 13 is a structure's name (Section 7.2). The 13 variant-with-variant effect claims not made
    # (Section 6.3) are the audit's count, data/facts.csv audit_variant_effects_not_made, not in numbers.csv.
    '13',
    # Sections and figures of this article
    '2.1', '2.2', '2.3', '2.4', '2.5', '2.6', '2.7', '2.8', '3.1', '3.2', '3.3', '4.1', '4.2', '4.3',
    '5.1', '6.1', '6.2', '6.3', '6.4', '7.1', '7.2', '7.3', '7.4',
}


# PRIVATE PATTERNS BEGIN (this block is exempt from the scan of code/*.py)
# Private record identifiers that must not appear in the released bundle's READMEs or in any text cell
# of its CSVs: ledger, experiment and did-not-work ids, derivation steps, numbered disagreements, the
# owner's calls, the record's internal file names and folders, and local paths. The map from the
# article to these identifiers is ../RECORD_MAP.md, outside the released bundle.
PRIVATE = re.compile('|'.join([
    r'\bMTWR-\w', r'\bDNW-', r'\bE-\d', r'\bD\d+\.\d+\b', r'\bdisagreements? \d',
    r"\bowner'?s (?:call|ruling|decision)", r'\b(?:R_)?Audit\.md\b', r'\bFreeze\.md\b', r'\bFreeze\b', r'\bAmendment [2-9]',
    r'Did_Not_Work', r'Claims_Ledger', r'Derivations(?:_Check\w*)?\.md', r'Experiment_Log',
    r'Candidate_Laws', r'How_This_Was_Made', r'Agreement_2_Plan', r'Audit_Sets', r'\bsession[ _-]?log',
    r'Session_Log', r'\b0[0-9]_[A-Z][A-Za-z_]+', r'\bRegister S\d', r'\bsource notes? S\d',
    r'\bexperiments/', r'(?<![\w.$/-])out/', r'/Users/', r'~/', r'KC' r'SC',  # split, so the name is not written whole
]), re.IGNORECASE)
# The same ids in lower case at the head of a key or a key's part (e19_, c7_, d2b_, r14_, e16e17_), as
# a released CSV would carry them in a key column. Case-sensitive, and CSV cells only.
RECORD_KEY = re.compile(r'(?<![A-Za-z0-9])(?:[bcdepr]\d+[a-z]?|e\d+e\d+)_')
# PRIVATE PATTERNS END


def private_ids():
    """Every private identifier in data/README.md, code/README.md, the released CSVs' text cells and the
    lines of code/*.py, this file's pattern block left out."""
    found = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'code', '*.py'))):
        name = 'code/' + os.path.basename(path)
        own = os.path.abspath(path) == os.path.abspath(__file__)
        skip = False
        with open(path) as f:
            for i, line in enumerate(f, 1):
                if own and line.startswith('# PRIVATE PATTERNS BEGIN'):
                    skip = True
                if not skip:
                    found += [f'{name}:{i}: {m[0]}' for m in PRIVATE.finditer(line)]
                if own and line.startswith('# PRIVATE PATTERNS END'):
                    skip = False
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
    return found

def main():
    text = open(os.path.join(ROOT, 'article.md')).read()
    # Leave out code spans (hashes, commits, keys), links, figure file names, citation keys and claim ids.
    text = re.sub(r'`[^`]*`', ' ', text)
    text = re.sub(r'\(figures/[^)]*\)', ' ', text)
    text = re.sub(r'data="[^"]*"', ' ', text)
    text = re.sub(r'https?://\S+', ' ', text)
    text = re.sub(r'\[@[^\]]*\]', ' ', text)
    text = re.sub(r'\bT0\d{4}\b', ' ', text)
    text = re.sub(r'frame-\d+x\d+', ' ', text)
    text = re.sub(r'orcid\.org/\S+', ' ', text)
    text = re.sub(r'10\.5281/zenodo\.\d+', ' ', text)
    text = re.sub(r'^(?:id|date): .*$', ' ', text, flags=re.M)  # the editors' id and date
    # In the alt text, leave out only what is read off a figure by eye.
    def alt(m):
        a = re.sub(r'\babout [-\d.,]+(?: (?:and|to) [-\d.,]+)?', ' ', m[0])
        return re.sub(r'\bfrom [-\d.,]+ to [-\d.,]+', ' ', a)
    text = re.sub(r'fig-alt="[^"]*"', alt, text)
    text = re.sub(r'c\(\d\)\(\w\)', ' ', text)
    text = re.sub(r'\b\d+\.\d+\.\d+\b', ' ', text)  # paragraph numbers of the standard
    known = set(CONSTANTS)
    with open(os.path.join(ROOT, 'data', 'numbers.csv'), newline='') as f:
        for r in csv.DictReader(f):
            for part in re.split(r'[ ,;]+(?=\d)|\s+', r['text']):
                known.add(part.strip())
            known.add(r['text'].strip())
    tokens = re.findall(r'[-+]?\d[\d,]*(?:\.\d+)?(?:e-?\d+)?', text)
    bad = []
    for t in tokens:
        t = t.rstrip(',')
        u = t.lstrip('+')
        if t in known or u in known or u.lstrip('-') in known:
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
