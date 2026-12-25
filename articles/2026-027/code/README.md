# Code

The code is under the MIT license. Everything it computes is simulated.

## Runs From `data/` Alone

These need Python 3 with numpy and matplotlib, and no other file. They were run for this article with
Python 3.13, numpy 2.5 and matplotlib 3.11.

| Script | What it does |
|---|---|
| `figures.py` | Draws the seven figures from `../data` into `../figures`, as PNG and PDF. An output folder can be named. |
| `check_numbers.py` | Works out numbers of the article, and all of its table of whole-flight shares, from `../data` and compares them with the text of `../article.md`. |

`make_tables.py FIRST_RESULTS SECOND_RESULTS` made most of the tables in `../data` from the result
files that the two studies below write. Those files are not in this folder.

## Study Scripts

These are the scripts of the two studies, with folder names and comments tidied for release. The tidied
copies were checked for syntax and were not run again; the numbers in `../data` come from the originals.

The studies used Hertzforge's Specify package while it was in development. The scripts marked "package"
import it, and run only once the package is public. It was not yet public when this version was
published; a later version of the article will name the release to use.
Its behavior there may differ from what the studies used.

### `first_study/`: Limits on Coherence and Phase (Section 3)

Needs numpy and scipy. All but the first need the model files that `01_models.py` writes to
`first_study/models` (or the folder in `Q1_LOCAL`).

| Script | What it does | Needs |
|---|---|---|
| `01_models.py` | Writes the transmission of the box and the two frames | package; the benchmark repository (`Q1_BENCH`) and the problems of the Open Benchmark Set 0.2 (`Q1_PROBLEMS`) |
| `q1lib.py` | Shared code: fleets, coherence, tolerance factors | models |
| `02_noise.py` | Error of one estimate | models |
| `03_fleet_shape.py` | Scales for coherence, spread by coherence | models |
| `04_coverage.py` | Intervals from 2 to 30 flights | models |
| `05_records.py` | Ten flights of few units | models |
| `06_meaning.py` | Matrices assembled from intervals | models |
| `09_direction.py` | Whether a higher coherence raises or lowers a response | models |
| `one_pair.py` | One pair of channels of the box, seed 701; rewrites its table in `../data` | models |

### `second_study/`: Envelopes of the Whole Matrix (Section 4)

Every script but `q2_judge.py` needs the package. The box is built with the package, and the frame
needs the benchmark repository (`Q2_BENCH`); working files go to `Q2_WORK`, which must exist.

| Script | What it does | Needs |
|---|---|---|
| `q2_core.py` | The candidate matrices | package |
| `q2_models.py` | The simulated fleets | package |
| `q2_run.py` | The scored runs: `q2_run.py <model> <seed>` | package |
| `q2_judge.py` | Scores the hypotheses from the saved results | results of `q2_run.py` |
| `q2_directions.py` | Where the limit rebuild stops covering, fleet known | package |
| `q2_mismatch.py` | A laboratory transmission that is off | package |
| `q2_checks.py`, `q2_check_box.py` | Checks of the candidates and of the box model | package |

### `separate_checks/`: The Same Questions With Separately Written Code

| Script | What it does | Needs |
|---|---|---|
| `own_fleet.py` | The first study's fleet written again | models |
| `interval_coverage.py` | Coverage of the log-odds interval | models |
| `halved_coherence.py` | Halving every coherence, for several control sets | models |
| `switching_source.py` | Fleets with a source that is on or off | models |
| `estimation_error.py` | Error of one estimate by direct simulation | numpy only |
| `derivations.py` | The derivations of Sections 4.1 and 4.2 | package, for one tolerance factor |
| `rebuild_repeated.py` | The limit rebuild at every combination | package, through `second_study/` |
| `loading_and_price.py` | Whole flights with loading, shares of level variance, equal price | package, through `second_study/` |
| `equal_price.py` | The response set against a rebuild raised to its price | package, through `second_study/` |

These scripts print their results. Their tables in `../data` were taken from that output.
The benchmark repository is https://github.com/Hertzforge/benchmarks.
