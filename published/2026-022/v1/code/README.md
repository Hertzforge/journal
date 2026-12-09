# Code

Python 3 with NumPy and Matplotlib only. Run every script under `nice -n 10`, one or two at a time,
from the article's folder. The scripts read the code at Hertzforge main with `git show`, the
derivation checks released here and `../data/facts.csv`; none runs a law, the controller, the
testbed, a batch, a runner or a build.

## Inputs

| Placeholder or file | What it is and where it comes from |
|---|---|
| `HERTZFORGE_REPO` | A clone of the public Hertzforge repository with `origin/main` at `5f78e193`. It is read with `git show`, `git rev-parse`, `git merge-base` and `git diff --numstat` only. The study's commit `6eea7186` must be an ancestor of main |
| `derive_*.py` | The derivation checks, released here. Each restates a step of the article's derivations in NumPy, from the equations and from the law mathematics at commit `cf9ed5e5` of the same repository (each names the file and lines it follows), and prints one line per check, ending "checks failed: 0". Their random draws are seeded |
| `../data/facts.csv` | The facts the article quotes that neither the code at main nor a released check computes: `key`, `value`, `label`. Today one: the number of faults the independent check of the derivations found |

## Scripts

| Script | What it does |
|---|---|
| `primer_numbers.py HERTZFORGE_REPO` | Reads each law's declaration in `builtin.rs` (ranges, shipped defaults, the stated limit), the law mathematics' defaults (`matrix.rs`, `clamp.rs`, `gradient.rs`, `paired.rs`, `followed.rs`, `tempered.rs`) and the controller's limits (`limits.rs`), all at `origin/main`, which it requires to be `5f78e193`; runs `git diff --numstat 6eea7186 origin/main` over the law paths (which must be empty) and the controller crate; runs each `derive_*.py` (each must end "checks failed: 0") and reads its printed output; computes from the equations, with constants read at main, the noise test's pass point of `followed` (`noise_multiple / sqrt(m)`), the rate of its blend (`1 - w c`) and `gradient`'s plays at $s = s_{line}$ (`1 - g`, after checking the same formula against the points `derive_gradient.py` prints); reads `../data/facts.csv`. Writes `../data/numbers.csv` (every number the article states, with its source: a file at main, a git command, a check's printed output, a formula or a row of `facts.csv`), `fig1_run.csv`, `fig2_rate.csv`, `fig3_tempered.csv` and `stated_limits.csv`. Each reading is taken by a pattern that must match, so the script stops if the code or a check's output changes |
| `derive_common.py` | The checks' shared helpers: the weighted regularized inverse (`inverse.rs`), the line and peak clamps (`clamp.rs`), the check line |
| `derive_walk.py` | The walk between plays: the error and drive recursions, the fixed point, the settled error against the least-squares residual, where the walk settles under Tikhonov, wide setups |
| `derive_inverse.py` | The regularized inverse (Schultz's Eq. 13 with weights, the largest inverse gain) and the model between grid lines (interpolation loss) |
| `derive_matrix.py` | `matrix` on an exact model: its rate and the plays a weak direction needs at the shipped and the law mathematics' defaults (Figure 2a) |
| `derive_convergence.py` | The gain interval, the best gain and its plays, tall setups, transient growth; re-runs the Survey's tall example |
| `derive_moved_resonance.py` | The phase error a moved resonance makes; re-runs the Survey's numbers |
| `derive_gradient.py` | `gradient`'s rate and its comparison with `matrix` (Figure 2b) |
| `derive_paired.py` | `paired`: its inverse, its fixed point and the coupling radii |
| `derive_followed.py` | `followed`: the H1 estimate, the blend, the secant update, the noise tests |
| `derive_tempered.py` | `tempered`: the margin, the run of rises, 90 degrees and beyond, where the fixed gain diverges, the bands. Its `walk` draws Figure 3 |
| `derive_tempered_bound.py` | `tempered`'s halving rule checked over random draws, and the non-normal two-drive line (no counterexample in 2000 draws) |
| `figures.py` | Draws Figures 1 to 3 into `../figures/` (PNG and PDF) from `../data/`. Figure 2 has two panels, `matrix` against $s/s_{band}$ and `gradient` against $s/s_{line}$, because the two laws normalize differently |
| `check_numbers.py` | Checks every number in `../article.md` (abstract, body, equations and alt text) against `../data/numbers.csv` and its short list of constants; checks that each law's stated limit is quoted as its declaration has it; fails if a research-record identifier (a derivation step, a ledger id, a numbered disagreement or finding, a ruling of the record's owner, the decisions log, the candidate catalog, a did-not-work id) appears in the article; fails if a private record identifier (those, an experiment id, a record file's name or a local path) appears in `../data/README.md`, this README, a text cell of a released CSV or any `*.py` here, where it also fails on a step id written as a key or heading; its own pattern lists are exempt; exits 1 on any failure |
| `style.py` | The figures' colors, each always paired with a marker, line style or hatch (copied from the sibling drafts) |

## Figure 3

Figure 3's traces are not new computations. `primer_numbers.py` imports `derive_tempered.py` (with
bytecode writing off) and calls its `walk`. Importing the module runs its checks, which print; the
script stops unless that output equals the script's own run line for line, and unless the traces
reproduce the numbers it printed (the fixed gain's 60.7 after 59 steps, `tempered`'s largest 1.1239
with the step back). Panel (a) uses the walk's 100-degree case; panel (b) the case of 8 at 70 degrees.

## To Rebuild

```
nice -n 10 python3 -B code/primer_numbers.py HERTZFORGE_REPO
nice -n 10 python3 -B code/figures.py
nice -n 10 python3 -B code/check_numbers.py
```

Any one check can be run alone, for example `nice -n 10 python3 -B code/derive_tempered.py`.

## What check_numbers.py Does Not Check

It matches a number's text, not its meaning. A number passes if the same text is anywhere in
`numbers.csv` or in its list of constants, so a number in the wrong sentence, or a value that happens
to equal another key's, passes. Small numbers such as 0 to 12 are settings, plays or drive counts and
appear under many keys, so they pass almost anywhere. It checks the sign: -12 does not pass on 12.
Inside equations it allows the formulas' own small integers (0, 1, 2, +1, -1, 10, 20) without a key.
It strips record ids, pull request numbers, file names with line numbers, equation,
theorem and page numbers of the sources, and "n by m" shapes before it looks. In the alt text it skips
a number after "about", which is read off a figure by eye. It does not read numbers written as words
("twelve", "tenfold"). A reader should still check each number against its key's source column.

Copyright 2026 Kevin Cross. MIT license.
