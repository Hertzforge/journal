# Code

NumPy and Matplotlib only. Run from this folder; each script writes into `../data` or `../figures`.

| Script | What it does |
|---|---|
| `laws_results.py` | Reads the claims file, the verdicts, the readings files, every run's card and run file, the screen's tables, the laws primer's released numbers, the sets audit's pairs and repeat jobs, and `../data/not_holding_follow_up.csv` (the follow-up's classes); checks the three published hashes, the sets audit's two hashes, the auditor's counts by law pair and by law and the sets audit's pooled counts, and stops on any difference; writes every other table in `../data` and `../data/numbers.csv`. A run of the linear tier's rerun replaces the study's run in the folder of the same name (3,000 of 3,000; the script checks that each rerun replaces exactly one). It runs nothing |
| `figures.py` | Draws the four figures from the tables, as PNG and PDF. Every series is told apart by a hatch or a marker as well as by color |
| `style.py` | The figures' shared look, copied from the suite draft |
| `check_numbers.py` | Checks `../article.md`: every number is in `numbers.csv` (or is the year or the license); every cited claim id is in `claims.csv`; no private record identifier, and no local path or amendment name in the READMEs; no private record identifier, local path or record file name in any line of `code/*.py` (its own patterns are built from fragments, so it does not match itself); no em dash, no "plant", none of the brand's banned words. Exits 1 on any failure |

## Inputs

| Argument | What it is | Where it comes from |
|---|---|---|
| `--claims` | The claims file, `claims.json` | the results record (DOI 10.5281/zenodo.25003872) |
| `--verdicts` | The auditor's verdicts, `verdicts.csv` | the results record (DOI 10.5281/zenodo.25003872) |
| `--readings` | The study's readings file, `readings.csv` | the results record (DOI 10.5281/zenodo.25003872) |
| `--audit-readings` | The auditor's readings of the held-back runs, `audit_readings.csv` | the results record (DOI 10.5281/zenodo.25003872) |
| `--study-runs` | The study's run folders (`card.json`, `run.json`), the first linear runs that the linear tier's rerun replaces among them | the results record (DOI 10.5281/zenodo.25003872) |
| `--linear-rerun-runs` | The linear tier's rerun's run folders | the results record (DOI 10.5281/zenodo.25003872) |
| `--audit-runs` | The held-back runs' folders | the results record (DOI 10.5281/zenodo.25003872) |
| `--screen-verdicts` | The screen's `verdict.json` | the results record (DOI 10.5281/zenodo.25003872) |
| `--screen-outcomes` | The screen's `outcomes.csv` | the results record (DOI 10.5281/zenodo.25003872) |
| `--primer-numbers` | The laws primer article's `data/numbers.csv` | the laws primer article, Hertzforge Journal 2026-022 (DOI 10.5281/zenodo.25003920), released with it in the journal repository |
| `--sets-pairs` | The sets audit's `pairs.csv` | the results record (DOI 10.5281/zenodo.25003872) |
| `--sets-repeats` | The sets audit's `repeats.csv` | the results record (DOI 10.5281/zenodo.25003872) |

`../data/not_holding_follow_up.csv` is released with this article. It is written once from the
follow-up's table of classes, which is not deposited.

To rebuild:

    nice -n 10 python3 laws_results.py --claims CLAIMS_JSON --verdicts VERDICTS_CSV \
        --readings READINGS_CSV --audit-readings AUDIT_READINGS_CSV --study-runs STUDY_RUNS \
        --linear-rerun-runs LINEAR_RERUN_RUNS --audit-runs AUDIT_RUNS \
        --screen-verdicts SCREEN_VERDICT_JSON --screen-outcomes SCREEN_OUTCOMES_CSV \
        --primer-numbers PRIMER_NUMBERS_CSV --sets-pairs SETS_PAIRS_CSV --sets-repeats SETS_REPEATS_CSV
    nice -n 10 python3 figures.py
    python3 check_numbers.py

What `check_numbers.py` cannot do: it matches a number's text, not its meaning, so a number written
against the wrong key passes if the same text is in `numbers.csv`; and it does not check numbers
written as words.
