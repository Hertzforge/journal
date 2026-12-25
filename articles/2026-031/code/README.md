# Code

MIT license. Every result is simulated.

## Runs From `data/` Alone

NumPy and Matplotlib only, from any folder: `python figures.py`.

| Script | What it does |
|---|---|
| `figures.py` | Draws the seven figures from `../data` into `../figures`. It runs no simulation |
| `check_numbers.py` | Compares 32 statements of the article's results with `../data`; give it the article's text as an argument to check the words too. Standard library only |
| `study/judge_h4.py` | Makes `results/h4.csv` from `results/estimate.csv` |
| `study/single_mode.py` | Draws the one-mode formula of Section 3 at random and makes `results/single_mode.csv` |

## Needs the Hertzforge Package, or Files Made With It

These are the study's own scripts, here to show how the numbers were made. All but two
import the package's Specify and finite element modules, some through `models.py` or `study.py`, so
they run only once the package is public. It was not yet public when this version was published; a
later version of the article will name the release to use. The two are `review_saved.py` and `review_own_box.py`: they do not import the package, but
they read raw scores or mode shapes that the other scripts make and that are not released here. They were run on the pre-release working state of the package
that the study used; a later state may give other numbers.

They also need SciPy, and, for the frames, `frame_model.py` from the public Open Benchmark Set
(https://github.com/Hertzforge/benchmarks, folder `generator/`, tag `v0.2`).

| Setting | What it is |
|---|---|
| `SINE_RAW` | Folder for the raw scores (about 8 MB a model) and saved mode shapes. Default `study/raw` |
| `FRAME_GENERATOR` | Folder that holds `frame_model.py`. Default `study/generator` |

| Script, in `study/` | What it does |
|---|---|
| `models.py` | The box model and the frames, each as a set of flights in the field and in three laboratories |
| `verify_models.py`, `verify_matched.py` | Checks of the models before use: `results/verify_*.json` |
| `study.py NAME` | The main study, for each of `barc`, `barc_parts`, `barc_s1`, `barc_s4`, `frame`, `frame3`. Writes the raw scores, which are not released here |
| `score.py`, `paired.py` | From the raw scores: `results/h1_*`, `specs_*`, `share_*`, `sweep_*` and `paired.csv` |
| `estimate.py 20` | The 800 simulated records of Section 5.2: `results/estimate.csv` |
| `table_map.py` | The table motions, the conjugate, what the package wrote for a tone, and the rigid share against over-test: `results/table_map.json`, `rigid_share.csv` |
| `export_geometry.py` | The meshes of Figure 1 as tables. Solves nothing |
| `review_off_source_nodes.py` | Two more pairs of shaker points on the box model, used by the next two |
| `review_variants.py NAME 4` | The review's 360 trials a point: shakers moved, and other phase rules (Sections 4.2 and 4.3) |
| `review_own_box.py 0.02 400 11` | The review's second implementation on the box model, with the case of twelve forces (Section 4.1). The arguments are frequency scatter, trials and seed |
| `review_saved.py` | The review's shift set for each trial, from the raw scores (Section 4.1) |
| `review_rigid_share.py` | The median rigid share (Section 4.4) |

The scripts call the laboratories `table` (rigid table), `shakers` (free article) and `matched`,
the box model `barc`, and the hypotheses H1 (steadier near a resonance), H2 (channel limits
against one pattern), H3 (three patterns in turn) and H4 (reading without a tachometer).

## What Was Run for This Release

The file paths, some comments and the names of two settings were changed for release, and no
calculation. After that change `score.py`, `paired.py`, `judge_h4.py`, `single_mode.py`,
`table_map.py`, `verify_models.py` and `verify_matched.py` were run again from the saved raw scores
and gave the tables in `../data/results` byte for byte; `review_saved.py` and
`review_rigid_share.py` gave the numbers in `../data/review_other_numbers.csv`. `study.py`,
`estimate.py` and the other three review scripts were not run again.
