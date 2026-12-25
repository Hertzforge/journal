# Code

Every result here is simulated. MIT license.

## From `../data` Alone

These need NumPy and Matplotlib, run no simulation and do not need the Hertzforge package. They were
run in a clean folder holding only `code/` and `data/`.

| Script | What it does |
|---|---|
| `figures.py` | Draws the article's seven figures into `../figures`: `python3 figures.py`, or with one or more figure names |
| `tables.py` | Prints the article's Table 1 and the ratios, intervals and counts its text gives: `python3 tables.py` |

The intervals come from resampling events at random, so the last digit of a limit depends on the
seed. The script uses seed 9. For two intervals it prints a last digit that differs from the article's:

- Aligned pulses on frame 0 at Q 10: the script prints an upper limit of 1.94 and the article gives 0.77 to
  1.96; other seeds give 1.94 to 2.00. Counting every possible resample, which needs no seed, gives 0.771 to 1.973.
- Pairs with low band against plain spectra on the box model: the script prints a lower limit of 0.78 and the
  article gives 0.77 to 1.03; other seeds give 0.77 or 0.78. Counting every possible resample gives 0.774 to 1.028.

## The Study's Scripts, in `study/`

These show how the numbers were made. They import the `hertzforge` package, which was in development
when the study was run and not yet public when this version of the article was published. They run only
once the package is public; a later version of the article will name the release to use. They were run
with the package's pre-release working state; the release may behave differently and has not been tried. `second_program.py`, `export_sets.py`, `analyze.py` and `paired.py` compute
without the package, but they read run files that are not in this bundle (the last two also
import `q5lib.py`, which imports the package).

| Script | What it does |
|---|---|
| `q5lib.py` | Oscillators, spectra of combinations, the study's wavelet solver, the box model and the frames |
| `cand.py` | The candidate specifications: what each reads from an event, and how a pulse set is made to it |
| `build_barc.py` | Builds the box model's mode data |
| `check_models.py` | Checks before any scored run, the modal result of Section 3 among them |
| `e1_size.py` | Delay and sign changed with every spectrum exact (Section 4) |
| `e2_narrow.py` | The candidates (Section 5.2) |
| `e2b_extended.py` | Lower frequencies and a second damping (Section 5.4) |
| `e3_envelope.py`, `e3b_envelope.py` | Limits from several events (Section 5.5) |
| `diag_stress.py` | Modal and static stress of one event (Section 5.2) |
| `analyze.py`, `paired.py` | The result tables, from the run files |
| `run_q5.sh` | Runs the study's own scripts, listed above, in order (zsh) |
| `start_spread.py`, `start_spread_extended.py` | The solver's starting scatter varied (Figure 6), from the independent review |
| `second_program.py` | The second program of Section 4.1, from the independent review |
| `mode_check_frames.py` | The modal result tried on the frames (Section 3), from the independent review |
| `export_sets.py` | Writes one row a pulse set to `../data`, from the run files |
| `export_geometry.py` | Writes the geometry behind Figure 1 to `../data` |

The aligned pulses of Section 5.3 are candidate `P0`, made in `e2_narrow.py` by `package_pulse` in
`cand.py`; their scores are in `../data/sets_e2.csv`, and `tables.py` makes the comparison.

Settings: `Q5_WORK` is the folder of run files (default `work`), `Q5_OBS` the folder of the Open
Benchmark Set's problems (default `problems`), `Q5_OUT` the folder for tables (default `out`).
The scripts were edited for release: default folders were made relative and descriptions were reworded.
The edited study scripts were checked for syntax only and were not rerun, except the two export scripts.
