# Code

Python 3 with NumPy and Matplotlib only. Run every script under `nice -n 10`, one or two at a time.
The scripts read deposited records, a published article and the files of `../data/`; none runs a law,
the testbed, a batch or a runner.

| Script | What it does |
|---|---|
| `negative_results.py` | Reads the screen's tables (its verdicts, outcomes, runs, ends by cell, scoring of its expectations and unreachable references), the diagnosis outputs of `least_effort` and of the band transition, the fitted step's reading of test 1 and its rerun of tests 2 to 5, the published MIMO Sine Negative Result (2026-018, for its `paired` sentence) and `../data/facts.csv`; writes every other file in `../data/`, and `numbers.csv` with every number the text states, under a plain key, and a plain label of its source. Each reading of a text is taken by a pattern that must match, so the script stops if its input changes |
| `figures.py` | Draws Figures 1 to 4 into `../figures/` (PNG and PDF) from `../data/` |
| `check_numbers.py` | Checks every number in `../article.md`, its alt text included, against `../data/numbers.csv` and the constants it lists with their sources; also fails on any private record identifier (a ledger, experiment or did-not-work id, a derivation step, a numbered disagreement, a ruling of the record's owner, a record file's name or a local path) in `../data/README.md`, this README, a text cell of a released CSV or any line of `code/*.py` (its own list of identifiers is built from fragments, so it does not match itself), and on a deposit file name in `negative_results.py`'s file tables that starts with a record id; exits 1 on any number found in neither or any such identifier |
| `style.py` | The figures' colors, each always paired with a marker, line style or hatch (copied from the suite draft) |

`../data/facts.csv` holds the readings that exist only as text and are in no deposit: the record of
tuning runs that did not work, two derivation steps, the screen's batch and its expectations as
written before it ran, the fitted step's plan and run time, the diagnosis's scoring of its own
expectations, its closed-form check and horizon, and the screen's independent review. Each row is a
key, the value as the text states it, and a plain label; the label is the source `numbers.csv`
gives. It is written once from the research record, which is not released, and is released here as
data.

## Inputs

| Argument | What it is | Where it comes from |
|---|---|---|
| `SCREEN` | The pre-build screen's folder of tables: `verdict.json`, `outcomes.csv`, `screen_runs.csv`, `ends_by_cell.csv`, `screen_scores.csv`, `references_unreachable.csv` | the results record (DOI 10.5281/zenodo.25003872) |
| `DIAGNOSIS` | The diagnosis outputs: `least_effort_runs.json`, `least_effort_fixed_point.json`, `least_effort_each_term_alone.json`, `band_transition_runs.json`, `band_transition_offline.json` | the results record (DOI 10.5281/zenodo.25003872) |
| `FITTED_TEST1` | The fitted step's folder holding its reading of test 1, `test1.json` | the results record (DOI 10.5281/zenodo.25003872) |
| `FITTED_TESTS_2_TO_5` | The fitted step's folder holding its rerun of tests 2 to 5, `t45.json` | the results record (DOI 10.5281/zenodo.25003872) |
| `SINE_ARTICLE` | The published MIMO Sine Negative Result, `articles/2026-018/` | the Hertzforge Journal repository (public) |

## To Rebuild

```
nice -n 10 python -B code/negative_results.py SCREEN DIAGNOSIS FITTED_TEST1 FITTED_TESTS_2_TO_5 SINE_ARTICLE
nice -n 10 python -B code/figures.py
nice -n 10 python -B code/check_numbers.py
```

## What check_numbers.py Does Not Check

It matches a number's text, not its meaning. A number passes if the same text is anywhere in
`numbers.csv` or in its list of constants, so a number in the wrong sentence, or a value that happens
to equal another key's, passes. Small numbers such as 0 to 12 are seeds, test lines or settings and
pass anywhere. It checks the sign: -1.56 does not pass on 1.56. In the alt text it skips what is read
off a figure by eye: a number after "about" (and the number after its "and" or "to"). It does not read
numbers written as words. A reader should still check each number against its key's source column.

Copyright 2026 Kevin Cross. MIT license.
