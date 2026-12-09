# Data

Written by `../code/primer_numbers.py`, except `facts.csv`; do not edit by hand. CC BY 4.0.

| File | What it holds |
|---|---|
| `numbers.csv` | Every number the article states: `key`, `value`, `text` (as the article writes it), `source` (the file at main and the declaration, constant or line it was read from; the git command; the released check in `../code/` whose printed output it was read from; the formula and the constants at main it was computed from; or the row of `facts.csv`) |
| `facts.csv` | The facts the article quotes that neither the code at main nor a released check computes, taken from the research record: `key`, `value`, `label` |
| `fig1_run.csv` | Figure 1's boxes: the step, its kind (the controller's, the law's, a guard), its label, and where the code does it |
| `fig2_rate.csv` | Figure 2, one row per point: `law`, `axis` (`s_over_s_band` for both `matrix` series, from `derive_matrix.py`; `s_over_s_line` for `gradient`, from `derive_gradient.py` and, for the point at 1, its rate `1 - g` computed by `primer_numbers.py`), `s_ratio`, `plays`. The two axes are different quantities and are drawn in separate panels |
| `fig3_tempered.csv` | Figure 3: the error at each step of the scalar walk of `derive_tempered.py`; panel a at 100 degrees (fixed gain to step 60, `tempered` without and with the step back), panel b at 8 and 70 degrees (fixed gain to step 30, `tempered`) |
| `stated_limits.csv` | Each law's stated limit, as its declaration in `builtin.rs` at main words it |

The keys of `numbers.csv` are plain names. The derivation checks are released in `../code/`; the research
record behind `facts.csv` is not released.
