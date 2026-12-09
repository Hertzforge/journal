# Code

Python 3 with NumPy and Matplotlib only. Run every script under `nice -n 10`, one or two at a time.
The scripts read the existing cards and records; none runs a law, a batch or a runner, and none makes
a problem.

| Script | What it does |
|---|---|
| `suite_results.py` | Reads the claims file, the auditor's verdicts and its readings of the audit runs, the study's readings file, the study's, Amendment 1's and the audit's run folders (card, timing, batch and run files, and each batch's `batch.log`), the second agreement's proof runs, the auditor's tables of the default-guard and repeat sets and those sets' run files (Sections 2.5 and 7.4); the format document `twr/FORMAT_TWR.md` from the benchmarks repository and the runner's local crates from the Hertzforge repository, both with read-only `git`; and `../data/facts.csv` for the values no deposit holds as data (below). Writes every file in `../data/` but `fig_article_*.csv`, `fig_record_kinds.csv` and `facts.csv`, and `numbers.csv` with every number the text states and a plain label of its source. It copies the sets' pairs and repeats to `sets_pairs.csv` and `sets_repeats.csv` with their columns trimmed and no law named |
| `figures.py` | Draws Figures 2 to 6 into `../figures/` (PNG and PDF) from `../data/`; Figure 2 is drawn from the format's constants and writes `../data/fig_record_kinds.csv` |
| `check_numbers.py` | Checks every number in `../article.md`, its alt text included, against `../data/numbers.csv` and the constants it lists with their sources; also fails on any private record identifier (a ledger, experiment or did-not-work id, a derivation step, a numbered disagreement, a ruling of the record's owner, a record file's name or a local path) in `../data/README.md`, this README, a text cell of a released CSV or any line of `code/*.py` (its own block of patterns, between two marker lines, excepted); exits 1 on any number found in neither or any such identifier |
| `style.py` | The figures' colors, each always paired with a marker, line style or hatch |

Figure 1 is not drawn here. It is the frame article of the Open Benchmark Set, reproduced from
Hertzforge Journal 2026-008; its PNG and two data files were copied from the Sine suite draft.

## To Rebuild

Each argument is a folder or file of a deposited record or a clone of a public repository. The results
record is DOI 10.5281/zenodo.25003872.

| Argument | What it is | Where it comes from |
|---|---|---|
| `CLAIMS_JSON` | The study's claims file, `claims.json` | The results record (DOI 10.5281/zenodo.25003872) |
| `VERDICTS_CSV` | The independent auditor's verdicts, `verdicts.csv` | The results record (DOI 10.5281/zenodo.25003872) |
| `AUDIT_READINGS_CSV` | The auditor's readings of the audit runs, `audit_readings.csv` | The results record (DOI 10.5281/zenodo.25003872) |
| `STUDY_READINGS_CSV` | The study's readings file, `readings.csv` | The results record (DOI 10.5281/zenodo.25003872) |
| `STUDY_RUNS` | The study's run folders, one per structure, with the batch's `batch.log`; the 3,000 first linear runs that Amendment 1 superseded are among them, read for their timing only | The results record (DOI 10.5281/zenodo.25003872) |
| `A1_RUNS` | Amendment 1's run folders (the linear tier), with its `batch.log`; each replaces the study's run of the same folder name | The results record (DOI 10.5281/zenodo.25003872) |
| `AUDIT_RUNS` | The audit's run folders (the held-back structures), with its `batch.log` | The results record (DOI 10.5281/zenodo.25003872) |
| `AGREE2_PROOF_RUNS` | The second agreement's proof runs, one folder per arm (`hf_own`, `hf_ideal`, `hf_ideal_alone`, `py_mguard`) | The results record (DOI 10.5281/zenodo.25003872) |
| `SETS_AUDIT` | The auditor's tables of the default-guard and repeat sets: `pairs.csv`, `readings.csv`, `repeats.csv` | The results record (DOI 10.5281/zenodo.25003872) |
| `SETS_RUNS` | The sets' run folders, `study_defaults/` and `audit_defaults/` | The results record (DOI 10.5281/zenodo.25003872) |
| `SUITE_REPO` | A clone of the benchmarks repository with `origin/main` fetched; `twr/FORMAT_TWR.md` is read with `git show origin/main:` | Public: github.com/Hertzforge/benchmarks |
| `HERTZFORGE_REPO` | A clone of the Hertzforge repository holding commits `6eea7186` and `5f78e193`; read with `git show` and `git diff --name-only` | Public: github.com/Hertzforge/hertzforge |

```
nice -n 10 python -B code/suite_results.py --claims CLAIMS_JSON --verdicts VERDICTS_CSV \
  --audit-readings AUDIT_READINGS_CSV --study-readings STUDY_READINGS_CSV \
  --study STUDY_RUNS --a1 A1_RUNS --audit AUDIT_RUNS --agree2 AGREE2_PROOF_RUNS \
  --sets-audit SETS_AUDIT --sets-runs SETS_RUNS --suite-repo SUITE_REPO --hertzforge-repo HERTZFORGE_REPO
nice -n 10 python -B code/figures.py
nice -n 10 python -B code/check_numbers.py
```

The data script takes about a minute; it reads 21,300 cards. Figures 2 to 6 do not read the sets'
files, so Section 7.4 changes no figure.

`../data/facts.csv` (key, value, label) holds what the article states that no deposit holds as data,
each value as the project's records print it: the study machine's architecture, cores and memory;
the commits and SHA-256 hashes of the frozen copies, the runner and the job lists; the batches' sizes
and the dropped held-back seed; Amendment 1's response differences; the first readings of the two
agreements and the two loop fixes; the follow-up split analysis's counts of the claims that do not
hold, with the nine 12 x 12 linear Field exposure levels it names; and the audit's count of the
variant-against-variant effect claims not made; and the suite record's remade structures and the
size of the problems' bulk files it leaves out. It is written once from those records and is not
rebuilt from a deposit; `suite_results.py` copies its values into `numbers.csv` with the source
`data/facts.csv`.

## What check_numbers.py Does Not Check

It matches a number's text, not its meaning. A number passes if the same text is anywhere in
`numbers.csv` or in its list of constants, so a number in the wrong sentence, or a value that
happens to equal another key's, passes. Small numbers such as 3, 5 or 10 are constants of the format
and pass anywhere. In the alt text it skips what is read off a figure by eye: a number after "about"
(and the number after its "and" or "to") and an axis span "from X to Y". It does not read numbers
written as words. A reader should still check each number against its key's source column.

Copyright 2026 Kevin Cross. MIT license.
