The script behind the few numbers this survey works out for itself. It is published under the MIT
license.

The survey has no experiments and no figures. Where the text says "this article's arithmetic", or
combines two numbers that a source prints, `arithmetic_checks.py` repeats the calculation, confirms
that it rounds to the number printed in the article, and writes `../data/arithmetic_checks.csv`,
with one row per number. It stops with an error if any value disagrees. One set of rows (Section
11.2) also tries random pairs of test conditions, with a fixed seed, to confirm which of two
averages is the larger.

Requirements: Python 3 and its standard library only. It runs in a few seconds on a laptop computer.

    python arithmetic_checks.py
