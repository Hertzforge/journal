# Code

Two kinds of script are here.

## Run From `data/` Alone

| Script | What it does |
|---|---|
| `figures.py` | Draws the article's eight figures from the tables in `../data` into `../figures`, or into a folder named on the command line. The setup figure is a schematic and reads nothing |
| `tables.py` | Rebuilds six small tables of the main study from `../data/main_study/trials.csv.gz`, then computes 31 sets of values of the study's own tables again from the same trials, and five statements of the article's text, and stops if any differs by more than rounding. `--check` writes nothing |

They need Python 3 with NumPy, pandas and Matplotlib, and no other file. They were run for this article
with Python 3.13, NumPy 2.5.5, pandas 3.1.2 and Matplotlib 3.11.2, one thread:

    python tables.py --check
    python figures.py

## Need the Hertzforge Specify Package

These are the studies' own scripts, unchanged but for comments. They solve the models, make the trials and
score them. They import the Hertzforge package, which was in development when they were run, and the frames
also need the generator of the Hertzforge Open Benchmark Set: MIMO Random Suite, version 0.2 (DOI
10.5281/zenodo.24310742). They run only once the package is public. It was
not yet public when this version of the article was published; a later version will name the release to use.
Its behavior may differ there from the pre-release working state the studies used.

`main_study/`:

| Script | What it does | Imports the package |
|---|---|---|
| `common.py` | The five choices of cross terms, the drive estimates and shared pieces. `min_drive` and the truncated estimate are the study's own | Yes |
| `box_models.py` | Solves the box model at each stiffness | Yes |
| `box_levels.json` | The box moduli chosen for the steps | Data |
| `boundary.py` | Measures the mode shift; finds the cradle stiffness for each step on the frames | Through `common.py` |
| `score.py` | One trial: every layout, choice and drive estimate against the field | Through `common.py` |
| `run.py` | The scored runs; can be stopped and resumed | Through `common.py` |
| `checks.py` | Checks made before scoring, the first stage's numbers among them | Through `common.py` |
| `repeat.py` | Solves and scores four units again from their seeds | Yes |
| `analyze.py` | Writes the tables `T1` to `T8` and `verdicts.json` from the run files | Through `common.py` |

`first_stage/`:

| Script | What it does | Imports the package |
|---|---|---|
| `common.py` | The first stage's choices of cross terms, control settings and scores | Yes |
| `box_models.py` | Solves the box model on each mounting and on two fixture plates | Yes |
| `run_box.py`, `run_frame.py` | The scored runs | Through `common.py` |
| `checks.py` | Checks of the study's code | Through `common.py` |
| `analyze.py` | Writes the tables `T1` to `T15` and `H2_spread.csv` from the run files | No |
| `by_draw.py` | Writes `T16_by_draw_field_mounting.csv` from the run files | No |

`analyze.py` of both stages and `by_draw.py` read the full run files, about 120 MB, which are too large to
release here and are made again by the commands below. What the article uses of the main study's run files is
in `../data/main_study/trials.csv.gz`, and `tables.py` works from that.

The studies were run with Python 3.13, NumPy 2.5.5, SciPy 1.18.1 and pandas 3.1.2 on one computer, one thread
to a process and at most four processes. The names in capitals are folders of the reader's choice; GENERATOR
is the benchmark set's `generator` folder. RUN_1, RESULTS_1, RUN and RESULTS have to exist before the first
command that writes in them; the scripts make the others.

First stage, from `first_stage/`:

    python box_models.py MODELS_1
    python checks.py MODELS_1
    python run_box.py MODELS_1 RUN_1/box.csv --only box_0.1,box_0.3,box_1,box_3,box_10,box_30
    python run_box.py MODELS_1 RUN_1/plate.csv --only plate_1,plate_0.25
    python run_frame.py GENERATOR RUN_1/frame.csv
    python run_box.py MODELS_1 RUN_1/sens.csv --sens --only box_1,box_10,plate_1
    python analyze.py RUN_1 RESULTS_1
    python by_draw.py RUN_1 RESULTS_1

Main study, from `main_study/`:

    python box_models.py MODELS 1.035,1.07,1.18,1.4,1.78
    python boundary.py box-measure MODELS_1 MODELS
    python boundary.py frames GENERATOR FRAMES
    python run.py frame GENERATOR FRAMES RUN/frame.csv --n 24
    python run.py box MODELS_1 MODELS RUN/box.csv --n 32
    python run.py frame GENERATOR FRAMES RUN/frame_noise.csv --n 5 --noise
    python run.py box MODELS_1 MODELS RUN/box_noise.csv --n 32 --noise

`boundary.py` writes `boundary_box.csv` in MODELS and `boundary_frames.csv` in FRAMES. Both go into RESULTS
before `analyze.py` is run; the frames' file is copied as it is. The box file is first cut to the moduli of the
main study and given a `level` column that names the step, as in `../data/main_study/boundary_box.csv`. In the
study this was done by hand and no script here does it. These lines of Python, run from `main_study/`, do the
same:

    import json, pandas as pd
    steps = {v: k for k, v in json.load(open('box_levels.json')).items()}
    t = pd.read_csv('MODELS/boundary_box.csv')
    t.insert(1, 'level', t.modulus.map(steps))
    t.dropna(subset='level').to_csv('RESULTS/boundary_box.csv', index=False)

Then:

    python analyze.py RUN RESULTS

`checks.py` takes four folders: one that holds the first stage's `box.csv`, `frame.csv` and its models in
`models/`; MODELS; GENERATOR; FRAMES.
