# Data

Every file here but `facts.csv` is written by `../code/negative_results.py` from the deposited records, the
published 2026-018 article and `facts.csv`. CC BY 4.0.

| File | What it holds | From |
|---|---|---|
| `numbers.csv` | Every number the article states: key (a plain name), value, the text as written, and a plain label of its source (a file of this folder, the published 2026-018 article, or the record's file it was read from, by description) | all below |
| `facts.csv` | The readings that exist only as text in the research record: key (a plain name), value as the text states it, and a plain label of its source | the research record's text, read once |
| `verdicts.csv` | Each arm's test 1 to 5 readings and verdict as the screen's scripts wrote them | the screen's verdict file |
| `outcomes.csv` | Runs ended in tolerance, at a rung not passed and diverged, by arm and tier (Figure 1) | the screen's outcomes table |
| `test1_pairs.csv` | The 36 linear pairs per arm: e, `matrix`'s e and the dB ratio (Figure 2) | the screen's table of runs |
| `least_effort_offline.csv` | Worst-control error, percent: the closed form's by play (settings "screen" and "mu 1.0") and fixed point, and the recorded e at its plays (settings "recorded ..."), linear tier (Figure 3a) | the diagnosis of `least_effort`: its fixed point |
| `least_effort_test1_by_setting.csv` | The test 1 reading at each setting of the closed form (Figure 3b) | the diagnosis of `least_effort`: each term alone |
| `band_transition_runs.csv` | Per 6 x 12 run, the median dB over kept and given-up controls (Figure 4a) | the diagnosis of the band transition: its run files |
| `band_transition_offline_plays.csv` | Closed-form error by play for the band transition and `matrix`, linear Field, seeds 0 and 1, with the recorded plays (Figure 4b) | the diagnosis of the band transition: its closed form |

The screen's run files themselves are not copied here. The research record `facts.csv` is read from
is not released; the folders the other files are read from are listed in `../code/README.md`.
