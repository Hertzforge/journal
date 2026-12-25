# Code

The scripts of the two studies, of the independent checks, and those that make the tables and figures. All results are simulated or arithmetic. License: MIT, copyright 2026 Kevin Cross.

## What Runs From `../data` Alone

These need no package and no study run. They use NumPy, and `figures.py` Matplotlib as well.

| Script | What it does |
|---|---|
| `figures.py` | Draws the seven figures from the tables in `../data` into `../figures` |
| `check_numbers.py` | Recomputes the numbers the article prints, its table of levels over the field among them, from `../data`, and looks for each in `../article.md`. It ends with a count of disagreements and exits 1 if there is one |

    python figures.py
    python check_numbers.py

## What Needs the Specify Package

The studies used a pre-release working state of Hertzforge's Specify package. The package was not yet public when this version of the article was published, and the scripts below, which import `hertzforge`, run only once it is. A later version of the article will name the release to use. The release may behave differently.

| Folder | Scripts that import the package, directly or through the folder's shared module |
|---|---|
| `margin_study/` | `margin_lib.py` (shared), `solve_box.py`, `run_trials.py`, `where_to_state.py`, `derivations.py` |
| `damage_study/` | `build_box.py`, `check_forms.py`, `run_rainflow.py` |
| `checks/` | `annex_average.py`, `annex_identity.py`, `derivation_checks.py`, `drives_raised_and_cap.py`, `foot_motion.py`, `low_points_rainflow.py`, `rounding.py`, `unseen_part.py`, `weight_sweep.py` |

## What Needs No Package, but a Study's Output

| Script | What it does |
|---|---|
| `make_tables.py` | Reads the outputs of both studies and the printed results of the checks and writes every table in `../data`. It solves nothing |
| `margin_study/gather.py`, `margin_study/hypotheses.py` | Medians over trials, and the counts the hypotheses are judged on |
| `damage_study/damage_lib.py` | Shared mathematics: damage, the combination rules, the random missions |
| `damage_study/build_frames.py` | Makes the five frames of the damage study with the benchmark's generator |
| `damage_study/derive_examples.py` | Closed-form cases of Section 6. Needs no output of the study |
| `damage_study/run_missions.py`, `damage_study/gather.py` | Every rule on every mission, and the summary tables |
| `checks/mission_rules.py` | Three rules on missions of its own, with code of its own |
| `checks/events_apart.py` | The largest excess for events far apart in frequency. Needs no output of the study |

## Running the Studies

Beside the package, the studies need NumPy, SciPy and the public benchmark repository, https://github.com/Hertzforge/benchmarks, at commit `045907c`, for its `generator/` folder. `WORK` and `RESULTS` are folders of your choice.

    sh margin_study/run_all.sh WORK RESULTS PYTHON BENCHMARK_REPOSITORY
    sh damage_study/run_all.sh WORK RESULTS PYTHON BENCHMARK_REPOSITORY

Each check states its own command in its first lines. `make_tables.py` expects the printed output of each check in one folder, as `<script>.txt`, and `weight_sweep.json` beside them.

## Names

In the study scripts and their outputs, the box model is called `barc`, after the public structure it models. `make_tables.py` gives the names used in `../data`: `barc` becomes `box`; the setups `own`, `square` and `over` become `field_structure`, `lab_12_controls` and `lab_24_controls`; the rules `exposure_weighted_sum`, `per_axis_avg_coherence` and `directional_fit` become `damage_weighted_sum`, `per_axis` and `directional`.

## What Was Rerun After Editing

For publication, comments, names and paths in the study scripts were edited, and one rule withdrawn on review was taken out. The following were then rerun and gave the saved results again: `gather.py` of both studies, `hypotheses.py`, `derivations.py`, `derive_examples.py`, `derivation_checks.py`, `unseen_part.py`, `events_apart.py`, `make_tables.py` and `figures.py`. The other scripts were not rerun in their edited form; their tables come from the original runs.
