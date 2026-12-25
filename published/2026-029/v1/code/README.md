# Code

Every result is simulated. The code is under the MIT license.

## Runs From `data/` Alone

These two need only Python 3 with the packages named. Neither imports the Hertzforge package.

| Script | What it does | Needs |
|---|---|---|
| `draw_figures.py` | Draws the nine figures into `figures/` from the tables in `data/` | numpy, matplotlib |
| `check_numbers.py` | Finds the article's simulated numbers in its text, section by section, and compares them with the tables in `data/` | numpy, scipy |

```
python3 code/draw_figures.py
python3 code/check_numbers.py
```

`check_numbers.py` reads `article.md` in the folder above `code/`, or the file named after the command. The downloaded bundle does
not hold the article's source; without it the script compares its own list of numbers with the tables and says that the text
was not read.

The article's one table (the hypotheses, Section 3.5) holds words and verdicts and is not computed.

## Needs the Specify Package

The scripts in `study/` and `separate_check/` made the numbers in `data/`. All of them import Hertzforge's
Specify package, directly or through `core.py`, so they run only once that package is public. It was not yet public
when this version of the article was published; a later version of the article will name the release to use. They show how the numbers were made. They are not needed to redraw or check
anything in the article.

They also need inputs that are not in this bundle: the generator of the Open Benchmark Set (`frame_model.py`) for the
three frames, and the package's own model of the box, from which `models.py` builds the box's modal data on first use.
That model and its modal data are not included here. Three environment variables say where things are:

| Variable | Meaning | If unset |
|---|---|---|
| `GAUGE_WORK` | Folder for the modal data and the scores of each flight | `work` |
| `GAUGE_BENCH` | The benchmark generator's folder | `benchmarks/generator` |
| `GAUGE_OUT` | Folder the summary tables are written to | `results` |

The scripts of `separate_check/` that import `core`, `models` or `analyze` need `study/` on the Python path.

### `study/`

| Script | What it does | Writes to `data/` |
|---|---|---|
| `models.py` | The box, the frames, and units that differ from their models | |
| `core.py` | Layouts, fits, flights and scores: a closed-form rewrite of the package's expansion and check | |
| `check_core.py` | Compares `core.py` with the package's own `expand` and leave-one-out check | |
| `run.py` | The main experiment, one structure at a time | scores a case, not included |
| `analyze.py` | The tables by count, ratio and band, and hypotheses H1 to H3 | `band_modes`, `error_by_count`, `error_by_ratio`, `channels_needed`, `h1_*`, `h2_*`, `h3_*` |
| `indicators.py` | How well each check predicts the error, and limits set on the box | `indicator_rank`, `threshold_3db`, `threshold_set` |
| `extra.py` | Model error, mode counts as predictors, the counting rule, the prior-weighted fit | `model_error`, `predictors`, `count_rule`, `prior_check` |
| `extra_tables.py` | The three designed fits against their own modes, and the checks by structure | `channels_needed_by_fit`, `rates_by_structure` |
| `lab.py`, `lab_summary.py` | The laboratory experiment of Section 7 | `laboratory_match` |
| `choose_points_refusal.py` | At which counts the package's placement refuses | `choose_points_refusal` |

`analyze.py` writes its H1 to H3 results as one JSON file. The three `h*` tables hold the same values as CSV.

### `separate_check/`

| Script | What it does | Printed results kept in `data/` |
|---|---|---|
| `sampled_signals.py` | Its own simulation, placement and scoring with sampled signals (Section 5.1) | `separate_simulation` |
| `other_errors.py` | Units with kinds of error the rehearsal had not drawn (Section 5.2) | `other_error_kinds` |
| `placement.py` | Placement refusals, places on the host, places of uniaxial layouts (Sections 4.4 and 5.5) | `placement_checks`, `uniaxial_places` |
| `constructed_case.py` | The case the leave-one-out check misses (Section 5.4) | `constructed_case` |
| `one_fit_formula.py` | The one-fit leave-one-out formula against refits (Section 2.2) | |
| `saved_scores.py` | Further readings of the study's saved scores | |

## What Was Run Where

The study and the separate check were run on one desktop computer, before this bundle was made, against the
pre-release working state of the package that the studies used. For the bundle, file paths were replaced by the
environment variables above and some comments were reworded. No flight was run again in this form. In it, `analyze.py`,
`indicators.py`, `extra.py` (its `predictors` and `rule` parts), `extra_tables.py` and `lab_summary.py` were run on the saved
scores, and `choose_points_refusal.py` on the saved modal data; the 13 tables they wrote are identical to those in
`data/`. `constructed_case.py` gave the values in `data/constructed_case.csv` again. The other scripts here were not run in
this form.
