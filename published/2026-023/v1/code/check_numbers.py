"""Check article.md against data/numbers.csv and the series' rules for what the text may hold.

    python check_numbers.py

1. Every number in the text, the tables, the captions, the figures' alt text and the abstract is
   written by laws_results.py into data/numbers.csv, or is one of the structural constants below. A
   number in alt text after "about" is read off a figure by eye and is not checked.
2. Every claim id the text cites (T followed by five digits) is in data/claims.csv, which releases it.
3. The research record's private identifiers, and references to its unpublished rulings, are not in
   the article, data/README.md, code/README.md or any line of code/*.py (with, in the code, the
   record's file names and folders, local paths and amendment names); RECORD_MAP.md, which is not
   released, maps the article's statements to them. The patterns are built from fragments, so this
   file passes its own scan.
4. The style rules: no em dash, never "plant", none of the brand's banned words.

It prints what fails and exits 1 if anything does. What it cannot do: it matches a number's text, not
its meaning, so a number written against the wrong key passes as long as the same text is in
numbers.csv. A sign is checked: -12 does not match 12. Numbers written as words are not checked.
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
    '2026',   # the year
    '4.0',    # the data license, CC BY 4.0
}
# Each pattern below is written as fragments joined at run time (J), so that these lists do not match
# themselves when code/*.py is scanned.
J = ''.join
PRIVATE = (J([r'\bD\d+', r'\.\d+\b']), J([r'\bD\d+', r'b?\b(?= |,|\))']), J(['MT', 'WR-C']), J(['MT', 'WR-E']),
           J([r'\bC-', r'\d+\b']), J([r'\bE-', r'\d+\b']), J([r'\bdisagree', r'ments? \d']),
           J([r'\bfind', r'ings? \d']), J(['deriva', 'tion record']), J(['second-', 'party']),
           J(["owner's ", 'ruling']), J(['deci', 'sions log']), J([r'(?i)\bDECI', r'SIONS\b']),
           J(['(?i)candidate ', 'catalog']), J([r'\bDN', r'W\b']), J([r'Aud', r'it\.md']), J([r'Free', r'ze\.md']),
           J(['Claims_', 'Ledger']), J([r'(?i)\bcall ', r'\d+\b']), J([r"(?i)Kevin\'s ", 'call']))
# Local paths and the private record's amendment names, in the released READMEs and code.
README_PRIVATE = (J(['~', '/']), J(['/Us', 'ers/']), J(['Amend', 'ment']))
# The record's file names, folders and ids, and the machine's name, in the released code as well.
CODE_PRIVATE = (J([r'\bMT', r'WR-']), J([r'\bDN', r'W-']), J(['Did_Not', '_Work']), J(['Experiment', '_Log']),
                J([r'Deriva', r'tions\.md']), J([r'(?i)\bfree', r'ze\b']), J([r'(?i)\bsession', r'[ _-]?log']),
                J([r'\b0[0-9]', r'_[A-Z][A-Za-z_]+']), J(['experi', 'ments/']), J([r'(?<![\w.$/-])o', r'ut/']),
                J(['KC', 'SC']), J(['rung_', 'share']), J(['super', 'seded']), J([r'\bstudy_', r'a\d']))
BANNED = ('delve', 'tapestry', 'landscape', 'leverage', 'showcasing', 'navigate', 'multifaceted', 'intricate',
          'pivotal', 'crucial', 'testament', 'vibrant', 'foster', 'underscore', 'garner', 'bolster',
          'meticulous', 'elucidate', 'paradigm', 'ecosystem', 'serves as', 'stands as', 'robust',
          'comprehensive', 'plant')


def strip(text):
    """Remove what is not a stated number: code, links, citation keys, claim ids, names, heading numbers."""
    text = re.sub(r'`[^`]*`', ' ', text)
    text = re.sub(r'\(figures/[^)]*\)', ' ', text)
    text = re.sub(r'data="[^"]*"', ' ', text)
    text = re.sub(r'https?://\S+', ' ', text)
    text = re.sub(r'10\.5281/zenodo\.\d+', ' ', text)  # DOIs
    text = re.sub(r'\[@[^\]]*\]', ' ', text)
    text = re.sub(r'\{#(?:eq|tbl|fig)-[a-z-]+\}', ' ', text)
    text = re.sub(r'\bT\d{5}\b', ' ', text)  # claim ids, checked against claims.csv
    text = re.sub(r'MIL-STD-810H|Method \d+\.\d+|SHA-256', ' ', text)  # the standard's name and method
    text = re.sub(r'\b(?:Sections?|Figures?|Tables?) \d+(?:\.\d+)?', ' ', text)
    text = re.sub(r'^#+ \d+(?:\.\d+)?\.? ', '# ', text, flags=re.M)
    text = re.sub(r'\b\d+ x \d+\b', ' ', text)  # systems, shakers x controls
    text = re.sub(r'\bClaude Opus [\d.]+|claude-[a-z]+-[\d-]+', ' ', text)
    text = re.sub(r'\b[0-9a-f]{7,}\b', ' ', text)  # commits and hashes outside code spans
    text = re.sub(r'\[(?:DEPOSIT|RELEASE|SETS)[^\]]*\]', ' ', text)  # placeholders
    text = re.sub(r'#\d+', ' ', text)  # pull requests and issues

    def alt(m):
        return re.sub(r'\babout [-\d.,]+', ' ', m[0])
    return re.sub(r'fig-alt="[^"]*"', alt, text)


def main():
    full = open(os.path.join(ROOT, 'article.md')).read()
    head, body = full.split('\n---\n', 1) if full.startswith('---') else ('', full)
    abstract = head.split('abstract: >', 1)[1] if 'abstract: >' in head else ''
    text = strip(abstract + '\n' + body)
    known = set(CONSTANTS)
    with open(os.path.join(ROOT, 'data', 'numbers.csv'), newline='') as f:
        for r in csv.DictReader(f):
            known.add(r['text'].strip())
    bad = []
    tokens = [t.rstrip(',') for t in re.findall(r'[-+]?\d[\d,]*(?:\.\d+)?', text)]
    for t in tokens:
        if t in known or t.lstrip('+') in known:
            continue
        bad.append(f'number {t}')
    with open(os.path.join(ROOT, 'data', 'claims.csv'), newline='') as f:
        ids = {r['id'] for r in csv.DictReader(f)}
    cited = sorted(set(re.findall(r'\bT\d{5}\b', full)))
    for c in cited:
        if c not in ids:
            bad.append(f'claim id {c} not in data/claims.csv')
    # The released bundle's READMEs are scanned for private identifiers too; RECORD_MAP.md is not released.
    for name in ('article.md', os.path.join('data', 'README.md'), os.path.join('code', 'README.md')):
        with open(os.path.join(ROOT, name)) as f:
            body_ = f.read()
        for pat in PRIVATE:
            for m in re.finditer(pat, body_):
                bad.append(f'record identifier {m[0]!r} in {name}')
        if name != 'article.md':
            for pat in README_PRIVATE:
                for m in re.finditer(pat, body_):
                    bad.append(f'local path or amendment name {m[0]!r} in {name}')
    # The released code: every line of code/*.py, this file included.
    for path in sorted(glob.glob(os.path.join(HERE, '*.py'))):
        name = os.path.join('code', os.path.basename(path))
        with open(path) as f:
            for i, line in enumerate(f, 1):
                for pat in PRIVATE + README_PRIVATE + CODE_PRIVATE:
                    for m in re.finditer(pat, line):
                        bad.append(f'record identifier, path or file name {m[0]!r} in {name}:{i}')
    if '—' in full:
        bad.append('em dash')
    low = full.lower()
    for w in BANNED:
        if re.search(r'\b' + re.escape(w) + r's?\b', low):
            bad.append(f'banned word {w!r}')
    print(f'{len(tokens)} numbers in the article, {len(tokens) - sum(b.startswith("number") for b in bad)} found '
          f'in numbers.csv or the constants; {len(cited)} claim ids cited')
    for b in sorted(set(bad)):
        print('  fails:', b)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
