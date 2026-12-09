# Data

Written by `../code/laws_results.py`, except `not_holding_follow_up.csv`, written once from the
follow-up's table of classes. Each table is computed from the claims file, the auditor's
verdicts, the readings files, and every run's `card.json` and `run.json`; the exceptions are named.

| File | Rows | What |
|---|---|---|
| `numbers.csv` | 4,845 | Every number the text states: key, value, the text as written, and its source |
| `claims.csv` | 5,072 | Every claim of the rule about the laws (the 83 effect claims are the suite article's): id, kind, cell, law, the law against, reading or line, side, threshold, the study's n, median and quartiles, the audit's n and median, the auditor's verdict, and the claim's text. This file releases the claim ids the article cites |
| `verdict_counts.csv` | 23 | The verdicts by law pair (pair claims), by law (level claims) and by reading or line; the first two are checked against the auditor's report |
| `level_counts.csv` | 40 | Level claims by law, line and side, with the verdicts |
| `level_inside10_by_kind.csv` | 42 | For `matrix`, `followed` and `tempered`: the 10 percent ends cells by structure kind and reference, those inside, and the verdicts of the inside claims |
| `pair_counts.csv` | 42 | Pair claims by law pair, reading and side, with the verdicts and the range of the held claims' study and audit medians |
| `pair_error_by_kind.csv` | 84 | Error pair claims among `matrix`, `followed` and `tempered` by structure kind, reference and side |
| `runs.csv` | 18,300 | One row a run: 11,400 runs of record (the study's jointed runs and the linear tier's rerun, whose runs replace the first linear runs) and 6,900 held-back runs. Card's ends at 10 and 5 percent, the engine's class, the top rung, error and exposure at the rung reached, plays |
| `ends_by_law.csv` | 240 | Runs ending inside 10 and 5 percent, by set, law, reference and structure kind |
| `engine_classes.csv` | 12 | The engine's classes by set and law, and the runs where the engine's class and the card's ends disagree |
| `engine_by_tier.csv` | 30 | The engine's classes by set, law and tier (the variants with their tier) |
| `rungs_by_law.csv` | 10 | Runs by the highest rung reached; the share that reached 0 dB; median exposure and error of all runs, of the 0 dB group and of the below-0 dB group |
| `exposure_groups.csv` | 138 | For each set of exposure claims (pair: law pair and side; level: law and side; each for all claims and for the held claims), each law's runs in those claims' cells, in the study and the audit: runs, reached 0 dB, below, no play, the share at 0 dB, and the medians of all runs and of each group |
| `not_holding_follow_up.csv` | 95 | Each exposure and ends claim that does not hold, with the follow-up's class: (a) the share reaching 0 dB moved, (b) another cause, (c) a difference within the groups. Written once from the follow-up's table of classes, which is not deposited; `../code/laws_results.py` reads it |
| `screen.csv` | 4 | The screen's tests 1 to 4 and its main-set ends and divergences by tier, for the arms that became `followed` and `tempered` and for `gradient` and `paired`. Read from the screen's `verdict.json` and `outcomes.csv` |
| `sets_pairs.csv` | 720 | One row a default-guard pair: side, problem, tier, system (as in `runs.csv`), record kind, reference, law; for the widened run of record (`w_`) and the default run (`d_`): outcome, what ended it (the sets audit's labels, such as `envelope`, `first_drive_bound` and `hold:out_of_reach`, not fields of the run files), ends inside 10 percent, no ends play, error and exposure at the top rung in dB, top rung, plays scored; and the default-minus-widened differences, empty where either run lacks the value |
| `sets_repeats.csv` | 120 | One row a repeat job (the widened run of record, noise seed 11, and three repeats with other seeds): side, problem, record kind, reference, law; the four seeds, outcomes, ends inside, errors, exposures, plays scored and top rungs, space-separated; whether the ending is the same in all four; and the span (largest minus smallest) of each reading |
| `sets_defaults_by_group.csv` | 26 | The default-guard pairs counted in all, by side, tier, law and law by tier: same ending, ends inside (widened, default, widened only, default only), completed, held, law fault and envelope endings, 0 dB reached and no top rung for each guard, the default's top rung lower, the same or higher, and the pairs with error and with exposure on both sides, with the better, worse and within 0.2 dB counts and the median difference |
| `sets_repeats_by_group.csv` | 17 | The repeat jobs counted by side, by side and law, and by law: same ending in all four, and for error, exposure (threshold 0.2 dB), plays scored (2) and top rung (0) the jobs counted, the median and largest span, the jobs over the threshold, and the jobs over any of the error, exposure and top-rung thresholds |

## Sources

- The claims file, SHA-256 `b5281990dfd74c620dcf89ddfaf000ff7bae3be2609bdb7bf4153abbf4209909`, and the
  auditor's verdicts, SHA-256 `aa80f164f35d3b964410888474d0d2ac3f15634b72e1c733b2c5a4fb51680eca`,
  with the auditor's readings of the held-back runs; released in the results record (DOI 10.5281/zenodo.25003872).
- The study's readings file, SHA-256
  `f759a6a2a7ed491356ad5241de10c5d1bc2f874f753f5b8ebdfdb9be4a996e80`; released in the results
  record (DOI 10.5281/zenodo.25003872). `../code/laws_results.py` checks all three hashes.
- Every run's `card.json` and `run.json`, for the study, the linear tier's rerun (whose runs replace
  the first linear runs) and the audit; released in the results record (DOI 10.5281/zenodo.25003872). The script checks that
  every card's outcome and ends agree with the readings files.
- The screen's verdict and outcome tables; released in the results record (DOI 10.5281/zenodo.25003872) (their rows used
  here are also in `screen.csv`).
- The laws primer article's `data/numbers.csv`, released with that article, for the shipped
  defaults, `followed`'s noise test thresholds and the diff over the laws' paths, each as the primer
  read them from the code at main.
- Not deposited: the follow-up's table of classes. The column of it used here is released in
  `not_holding_follow_up.csv`.

- The repeat and default-guard sets' pairs and jobs, as the sets' independent audit wrote them; released in the results record (DOI 10.5281/zenodo.25003872)
  (its `pairs.csv`, SHA-256 `3142035a6b67b614cb01689fadc86842f02cd4d311d0bc9738df491b56df0f62`, and
  `repeats.csv`, SHA-256 `367fa395851e7aa68e57781564572360c42c9d476454a97602bcb4b73aed3e65`).
  `../code/laws_results.py` checks both hashes and every pooled count of Section 5.7 against the
  audit's report, then writes the two files below without their case ids (each is the problem,
  record kind, reference and law) and without paths.
