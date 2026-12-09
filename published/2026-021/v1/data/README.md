# Data

Written by `../code/suite_results.py` unless said otherwise. No column names a law.

| File | Rows | What |
|---|---|---|
| `facts.csv` | 90 | What the text states that no deposit holds as data: key, value as the project's records print it, and a plain label; not written by `suite_results.py`, which reads it |
| `numbers.csv` | 1,417 | Every number the text states: key, value, the text as written, and its source |
| `verdict_counts.csv` | 6 | The auditor's verdicts by kind of claim and by paper |
| `effects.csv` | 83 | Each effect claim: cell, reading, side, the study's and the audit's medians and quartiles, verdict |
| `effect_cells.csv` | 360 | Every effect cell the rule could claim, with the claim's id where it made one |
| `ends_pooled.csv` | 34 | Runs of record ending inside 10 and 5 percent on the card, by kind, system and reference kind |
| `ends_like_for_like.csv` | 14 | Runs of record ending inside 10 percent, by kind and reference kind, on the 6 x 12 and 6 x 6 systems and structures 0 to 9 only (the variants' systems and seeds), 300 runs a row; Figure 5 |
| `engine_vs_card.csv` | 7 | The engine's own outcome classes against the card's `ends` (the engine's labels) |
| `runs.csv` | 21,300 | One row a run: study (8,400 jointed), Amendment 1 (3,000 linear), the superseded first linear runs (3,000, not of record) and the audit (6,900); `ends`, the engine's class, the top rung, run time and law-call times |
| `exposure_rungs.csv` | 6 | In the cells of the three exposure effect claims, the runs of each kind that reached 0 dB |
| `exposure_groups.csv` | 30 | Kept with the claim ids, which the article does not print for the nine levels. For the three exposure effect claims (each kind compared, all laws) and the nine 12 x 12 linear Field exposure levels that do not hold (that claim's law), in the study and the audit: the runs, those that reached 0 dB, ended below it or made no play, the share that reached 0 dB, and the median exposure of the 0 dB group and of the below-0 dB group. Rows are named by claim id, not by law |
| `unreachable.csv` | 846 | The unreachable part of each Field problem-record whose card carries it (a run reached full level): median and largest over the controls, and the spread over the laws |
| `structures.csv` | 380 | The study's structures and their mode counts |
| `law_calls.csv` | 18 | Law calls by batch and system: count, longest, calls over the budget |
| `run_times.csv` | 15 | Run time by batch and system |
| `batches.csv` | 3 | Each batch's start, end, workers, failures and CPU-guard waits, from its log |
| `proof_pair_24x12.csv` | 4 | The 12 x 24 proof case, all at noise 0: the engine given the exact model in the proof batch and run again, the Python version, and the engine with its own identification (ended as a law fault); the identification source, noise, the engine's law-miss limit, the outcome detail, plays, class, first and longest call, the calls over the budget |
| `sets_pairs.csv` | 720 | The default-guard set (Section 7.4): every job of the 6 x 12 and 6 x 6 systems, every tier, at structures 0, 1, 110 and 111, run at the engine's default guards, one row a run beside its run of record (the same case at the widened guards). For each side (`widened_`, `default_`): the outcome class and the sets audit's label of what ended the run: `envelope` and `alignment` from the card's guard field and `divergence` from the run file's reason; `first_drive_bound` (a law fault) and `out_of_reach` (a `held` run, whose run file records no guard and no reason) are the audit's labels, made from the outcome's detail text; the plays made, the card's `ends` at 10 percent and its note, the error at the top rung and the exposure in dB (empty where the card has none), the top rung (empty when no rung was completed) and the plays scored; `diff_` is default minus widened, given only where both runs carry the value. The law is left out, so the five rows of a structure, record and reference are not told apart |
| `sets_repeats.csv` | 120 | The repeat set (Section 7.4): one row a job of four structures (6 x 6 realistic and 6 x 12 strong; seeds 0 and 1, and 110 and 111), at the widened guards; the four runs' noise seeds (the run of record's first, 11), outcome classes, `ends`, error at the top rung, exposure, plays scored and top rung, space-separated in that order; whether all four end alike (the same class and `ends`); and each reading's span (largest minus smallest), empty when a run lacks the reading. The law is left out |
| `fig_record_kinds.csv` | 8,192 | Figure 2's curves, written by `../code/figures.py` from the format's constants |
| `fig_article_parts.csv`, `fig_article_rig.csv` | | Figure 1's data, copied from the Sine suite draft (reproduced from 2026-008) |

Sources, all read by `../code/suite_results.py`: the study's claims file `claims.json` (SHA-256
`b5281990...4209909`); the auditor's verdicts and its readings of the audit runs (the exposure of each
audit run); the study's readings file (the exposure of each run of record); every run folder's
`card.json`, `timing.json` and `batch.json`, and each batch's log; the second agreement's proof runs;
the independent auditor's tables of the default-guard and repeat sets (its pairs, repeats and per-run
readings), from which `sets_pairs.csv` and `sets_repeats.csv` are copied with their columns trimmed
and no law named, and those sets' run files; the suite's format document `twr/FORMAT_TWR.md`, read from
the benchmarks repository's `origin/main` with `git show`; the runner's local crates in the Hertzforge
repository from `6eea7186` to `5f78e193`, with `git show` and `git diff`; and `facts.csv`. Every number
of Section 7.4 is computed from `sets_pairs.csv` and `sets_repeats.csv`. The claims file, readings,
verdicts, run folders and the sets' run folders and audit tables are released in the results
record (DOI 10.5281/zenodo.25003872). `facts.csv` holds the values no deposit holds as data (the machine, the frozen copies' commits
and hashes, the batches' sizes, Amendment 1's response differences, the agreements' first readings,
the follow-up split analysis's counts, the audit's count of effect claims not made, the suite record's
remade structures and the size of the bulk it leaves out), each with a plain
label; it was written once from the project's records, which are not released.

The `source` column of `numbers.csv` names each number's source by a plain label: a file of this
folder (`data/...`, `data/facts.csv` included), `claims.json`, the format document, a `git` command, or one of the records
above by description.

Under CC BY 4.0.
