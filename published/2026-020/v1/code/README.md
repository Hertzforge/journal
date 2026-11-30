The code that makes the data files and draws each figure. It is published under the MIT license.

Every figure can be drawn again from this bundle alone. `make_data.py` writes every file in
`../data` from arithmetic only (the one-direction convergence factor of Section 4.2) or from the
article's own reading of controller makers' documents (Figure 3, one row per maker and feature with
its source), and writes `../data/numbers.csv` with every number the text quotes from them. Each
figure script reads only its own files in `../data` and writes a static PNG to `../figures`:

- `fig1_setup.py`: Figure 1, the schematic of a test and the iteration between plays.
- `fig2_convergence.py`: Figure 2, how the model's phase error limits the iteration.
- `fig3_vendors.py`: Figure 3, what controller makers' public documents state.

`derivation_checks.py` is separate from the figures. It checks two statements of Section 4.2 by
arithmetic: the error a tall system settles on when the model is wrong (one worked example and 1000
random draws), and the phase error left by a resonance that has moved. It writes
`../data/derivation_checks.csv`.

Requirements: Python 3 with numpy and matplotlib. Tested with Python 3.12, numpy 2.5.4 and matplotlib 3.11.2.

    python make_data.py
    mkdir -p ../figures
    for f in fig*.py; do python "$f"; done
    python derivation_checks.py
