---
# Filled in by the editors at publication.
id: "2026-023"
version: 1
date: "2026-12-09"
doi: "10.5281/zenodo.25003922"
doi_latest: "10.5281/zenodo.25003921"
note: First published.

# Filled in by the authors.
title: "Five Control Laws for Multi-Shaker Time Waveform Replication: How Each Scores on the MIMO TWR Suite"
type: Research Article
evidence: simulator
evidence_note: "The scorecards of the 11,400 runs of record and the 6,900 held-back runs of the MIMO TWR suite, draft 0.1, all made by the shipped Hertzforge MIMO TWR engine's runner built from commit 6eea7186, each law at its shipped defaults, on the engine's widened guards and one sequence of measurement noise a problem, and, as counts, the independently audited sets of 1,080 runs on the engine's default guards and with other noise sequences; the 5,072 claims the suite's claims rule made about the laws, and the independent audit's verdict on each; the pre-build screen's tables, from the Python research testbed. No hardware tests."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: ["Conceptualization", "Methodology", "Software", "Validation", "Formal analysis", "Investigation", "Data curation", "Visualization", "Writing: original draft", "Writing: review and editing"]
implemented_in: ""
benchmarks: "Hertzforge Open Benchmark Set: MIMO TWR Suite, draft 0.1 (DOI 10.5281/zenodo.25003868), all problems, the study's structures and the held-back structures"
abstract: >
  Hertzforge's MIMO time waveform replication engine ships five control laws: `matrix`, the default;
  `gradient` and `paired`, two baselines; and `followed` and `tempered`, two variants of `matrix` that
  passed a pre-build screen in simulation. This article reports how each scored on the MIMO TWR suite
  of the Open Benchmark Set: 11,400 runs of record on 380 structures, and 6,900 runs on 230 held-back
  structures that no run of the study had seen. A rule fixed in code before any result was read made
  5,072 claims about the laws, and an independent audit on the held-back structures found that 4,218
  hold, 731 hold weaker and 123 do not hold. On structures whose stiffness changes with level,
  `followed` has the lower error against `tempered` in 46 held claims and the higher in 2, and
  `matrix` has the higher error against `followed` in 45 held claims and the lower in 5; on linear
  structures, mostly with Field references, `matrix` has the lower error against `followed` in 10
  held claims and against `tempered` in 10. Most of `gradient`’s runs never leave the first rung of
  the ladder (1,957 of 2,280), and none completed; its exposure, read at the rung reached, is the
  lowest. `paired` never left the first rung. No law is graded as a whole. Everything here is simulation.
---

## Summary

A time waveform replication (TWR) test plays a recorded or synthesized time history on a test
article so that its accelerometers reproduce it. With several shakers, every drive moves every
control, and a control law corrects all the drives at once between plays. Hertzforge ships five such
laws, described in a companion primer [@twrprimer2026]. This article reports how each scored on the
MIMO TWR suite of the Open Benchmark Set, draft 0.1, proposed in a second companion article
[@twrsuite2026]. Statements that place a law inside or outside a line, or one law against another,
are claims of the suite's claims rule, cited by their ids in `data/claims.csv`, and each is given with
the audit's verdict. Counts of runs are not claims and are marked as counts. No law is graded as a
whole: Section 6 says where each is good and where it falls short.

- **The audit.** Of the 5,072 claims about the laws, 4,218 hold on the held-back structures, 731
  hold weaker (the direction held and the size fell outside the study's quartiles) and 123 do not
  hold (Section 5.8).
- **Ends inside the 10 percent line.** `followed`’s median run is inside the line on 54 cells, and
  45 of those claims hold; `matrix`’s on 44, with 38 holding; `tempered`’s on 38, with 35 holding.
  Nearly all are on Own references. `gradient` and `paired` are outside on every cell; no run of
  either ends inside (Sections 5.1 and 5.3).
- **Error, law against law.** On the structures whose stiffness changes with level, `followed` has
  the lower error against `tempered` in 46 held claims and `tempered` against `matrix` in 15. Going
  the other way there, `followed` has the higher error against `tempered` in 2 held claims and
  `matrix` the lower error against `followed` in 5, all with Field references. On linear
  structures, mostly with Field references, `matrix` has the lower error against `followed` in 10
  held claims and against `tempered` in 10 (Section 5.4).
- **Exposure is read at the rung reached.** `gradient` has the lower exposure against `followed` in
  103 held claims and against `tempered` in 101, and it is inside the 3 dB line on 114 held cells.
  This comes with never completing: in the claims' cells only 6.1 percent of `gradient`’s runs
  reached 0 dB, against 82.0 percent of `followed`’s (Section 5.5).
- **The engine and the card disagree by design.** The card's ends are the benchmark's judgment; the
  engine's own pass is a different test, and the two disagree on 797 runs of record (Section 5.2).
- **One limit.** On the 12 x 12 system with linear structures and Field references, no run of any
  law completed or ended inside the line, in the study or the audit (Section 7).

## 1. The Laws and the Test

The primer describes the five laws, what they share and how each is built [@twrprimer2026]; this
section names only what the results need.

- `matrix`, the default, corrects every drive through a regularized inverse of the model identified
  before the run, and keeps that model.
- `gradient` steps along the model's adjoint and forms no inverse. It is a baseline.
- `paired` corrects each drive from one control alone. It is a baseline.
- `followed` is `matrix` with a model that moves toward what each play measures.
- `tempered` is `matrix` with a gain set line by line from the model's margin and a step back when
  the error grows.

The suite's problems play 16 s records on the MIMO Random suite's structures [@twrsuite2026;
@obsdata2026]. Each structure is played with three kinds of record (stationary, a level that changes
in steps, transients on a quiet background) and two kinds of reference: Own, which the shakers can
reach exactly, and Field, forced from points the shakers do not drive, whose unreachable part the
scorer sets aside. The five systems are written shakers by controls: 3 x 12, 6 x 12, 12 x 24, 6 x 6
and 12 x 12. Each has linear, realistic and strong structures (the strong ones stiffen or soften most
with level), and the 6 x 12 and 6 x 6 systems also have soft-only and hard-only variants of the
realistic and strong tiers.

A run climbs a ladder of rungs at -12, -9, -6, -3 and 0 dB below full level, with at most 8 plays a
rung; the law corrects the drives between plays. The scorer reads every run against stated lines
[@twrsuite2026]:

- **Ends:** the worst control's error on the last full-level play, inside or outside the 10 percent
  line, with a 5 percent line beside it taken from MIL-STD-810H Method 525.2 [@mil810h2022]. A run
  that never played at full level is outside. This reading is the benchmark's judgment of a run.
- **Error:** the worst control's error on the last play at the highest rung the run reached, in dB
  (20 times the logarithm to base ten of the error in percent).
- **Exposure:** how far the article was driven past its full-level reference during the run, in dB,
  against a 3 dB line.
- **Plays:** the plays to the first full-level pass, 40 when full level never passed.
- **Drive:** the largest drive peak over a small-signal yardstick, against a 6 dB headroom line.

The 10 percent line is the engine's own gate; the 3 dB and 6 dB lines are the benchmark's.

## 2. The Screen

Before anything was built in the engine, candidate laws were screened on the Python research
testbed, on 18 structures, against the testbed's `matrix` [@twrdnw2026]. The screen's rule judged
each candidate on four tests; the first asks that, on linear structures, its median error at the
highest rung reached be no more than 0.5 dB over `matrix`’s, and the fourth that it be better than
`matrix` in at least one cell of the jointed structures and worse in none.

- **`followed`** entered as the updating-model candidate. It passed: its median on the first test
  was +0.06 dB, and it was better than `matrix` in 7 cells and worse in none. On the screen's strong
  structures it ended 8 of 36 runs inside the 10 percent line, where `matrix` ended 0.
- **`tempered`** entered as the gain-rule candidate. It passed narrowly: +0.07 dB on the first
  test, and better in one cell only, strong structures with level records and Own references, at
  -2.57 dB, with 5 of 6 runs below zero. On the strong structures its diverged runs were 2, against
  14 for `matrix`. The screen supports it as a guard against divergence, not as a law that holds the
  error closer.
- **`gradient` and `paired`** are shipped baselines. Screened by the same rule, both failed the first
  and fourth tests: +14.76 dB and +28.05 dB on the first, and worse than `matrix` in 3 cells each.
  These are the screen's original medians, which this article uses throughout; the did-not-work
  article also gives a rerun on the testbed's fitted step, which changed no verdict.
  They stay in the engine as baselines, and the did-not-work article gives the screen's account of
  them with the candidates that were not built [@twrdnw2026].

The screen ran on the testbed, not on the shipped engine, and its results do not stand for the
shipped laws; the rest of this article is about the shipped laws only.

## 3. The Build and How the Study Ran It

Every run of record and every held-back run was made by the engine's study runner built from the
Hertzforge repository's commit `6eea7186`; each run's file records that commit and the runner's
SHA-256, `bd9bc7feed5aae8ff289642e787f1a9a2309c07969fe188944c91190f45e747c`. The laws' source is
unchanged on main at `5f78e193`: the diff over the laws' paths between the two commits is 0 lines
[@twrprimer2026]. Main's engine crate has changed since `6eea7186` (the primer counts 2 files changed
in the controller crate), and so have the runner and crates in its build closure, among them other
modules' crates; whether those changes reach a MIMO TWR run was not traced, so main is not shown to
reproduce the runs of record. To reproduce them, build the runner from `6eea7186`.

**Defaults.** Every run gave its law no parameters (the `params` block of all 18,300 run files is
empty), so each law ran at the defaults it ships with, as the primer reads them from the code
[@twrprimer2026]:

- `matrix`, `followed` and `tempered` ship a gain of 0.25, a regularization floor of 0.01 and a
  step limit of 120 dB a play, which does not bind;
- `gradient` ships a gain of 0.5 and a step limit of 6 dB a play;
- `paired` ships a gain of 0.5, a floor of 0.05 and a step limit of 6 dB a play.

The defaults of the three `matrix`-family laws are not those of the law mathematics they are built
on; the primer gives both, and Hertzforge PR #624, merged on main, corrected the code's comments to say which is which. This
article reports the laws as they ship.

**`followed`’s noise test.** Before `followed` updates its model on a frequency line, it checks that
the play's drive is above the noise. The check compares the root of the drives' summed power with
`noise_multiple` (10 by default) times one drive's noise, so on noise alone it passes at 10, 5 and
2.9 times the total for one, four and twelve drives [@twrprimer2026]. Whether it should compare total
with total is open as Hertzforge issue #625. The study ran the test as it is, and the
results here are for it as studied.

**Guards and noise.** All runs used the engine's widened guards, and measurement noise was one
sequence a problem, seed 11.

## 4. The Study, the Claims and the Audit

The study ran each of the five laws on every problem: 380 structures, each with three records and
two references, 11,400 runs of record in all, 2,280 a law. Each system's linear, realistic and strong
tiers have 20 structures each, and its soft-only and hard-only variants 10. The audit ran the
same 30 cases a structure on 230 held-back structures, 10 for each tier or variant of each system, 6,900 runs in all, 1,380 a law
[@twrsuite2026].

The claims rule, `twr/make_claims.py`, was committed before any study result was read and then run
on the study's readings [@twrsuite2026]. It makes two kinds of claim about the laws, one per cell (a
system, a tier, a record kind and a reference kind):

- **Level claims** place a law's median run inside or outside one line: ends at 10 percent, ends at
  5 percent, exposure at 3 dB, drive at 6 dB. There are 138 cells, so a law has 552 level claims and
  there are 2,760 in all.
- **Pair claims** say that one law reads lower or higher than another on error, exposure, ends or
  plays, structure by structure. The rule makes one only when the median difference passes a
  threshold (0.2 dB for error and exposure, 0.05 for the ends share, 2 plays) and a clear majority
  of the structures lie on its side and few on the other, as the suite article sets out. There are
  2,312.

The rule made 5,155 claims; the 83 effects of the structure belong to the suite article, and the
5,072 here are the laws'. The audit was a separate agent, given only its brief, writing its own code,
kept from the study's tables. For each claim it computed the same statistic on the held-back
structures. A claim **holds** if the audit's median has the claim's sign or side and lies inside the
study's quartiles; it **holds weaker** if it has the sign or side but lies outside them; it **does
not hold** otherwise. The claims and their verdicts are in `data/claims.csv`.

## 5. Results

### 5.1 Ends Inside the 10 Percent Line

@fig-ends gives the share of runs that end inside the 10 percent line, law by law, by tier and
reference. These are counts of runs, not claims.

![The share of runs ending inside the 10 percent line, by tier and reference, for `matrix` (plain bars, circles), `followed` (bars hatched with forward slashes, squares) and `tempered` (bars hatched with back slashes, triangles). Bars are the study's runs of record; the open markers are the held-back runs. The soft-only and hard-only variants are left out. `gradient` and `paired` end no run inside, in either set.](figures/fig1_ends.png){#fig-ends fig-alt="Grouped bars for six groups: linear, realistic and strong structures with Own references, then the same with Field references. On linear Own all three laws are near 70 percent. On realistic Own followed is highest at about 80 percent, matrix about 50 and tempered about 40. On strong Own followed is about 34 percent and the others about 1. With Field references every law is under about 30 percent on linear structures and under about 5 on realistic and strong. The held-back markers sit near the bars." data="data/ends_by_law.csv"}

Over all its runs of record, `followed` ends 835 of 2,280 inside (36.6 percent), `matrix` 623 (27.3
percent) and `tempered` 558 (24.5 percent). On the held-back structures the shares are 42.5, 29.9
and 27.6 percent. With Own references the three end 64.8, 44.8 and 39.9 percent of their runs
inside; with Field references 8.4, 9.8 and 9.0 percent. The difference among the three is largest on
the strong tier with Own references: `followed` ends 102 of 300 runs inside (34.0 percent), `matrix`
and `tempered` 3 each. Inside the 5 percent line, `followed` ends 163 runs, `matrix` 108 and
`tempered` 83. `gradient` and `paired` end none of their runs inside either line, in the study or
the audit.

### 5.2 The Engine's Own Classes

The engine also classes each run by how it ended. Its pass is a different test from the card's ends:
it judges against the reachable reference on the lines it trusts, from the low-level model, while
the card judges every control against the stored reachable reference on the last full-level play.
The two disagree by design, as issue #610 on Hertzforge's public repository records. This article takes the card's
ends as the benchmark's judgment and gives the engine's classes separately (@tbl-engine).

```{=typst}
#block(breakable: false, width: 100%)[
```

| Law | Completed | Not passed | Rung not left | Diverged | Law fault | Tripped | Completed, outside 10 percent | Not passed, inside 10 percent |
|---|---|---|---|---|---|---|---|---|
| `matrix` | 689 | 951 | 445 | 179 | 0 | 4 | 158 | 92 |
| `gradient` | 0 | 288 | 1,944 | 31 | 0 | 5 | 0 | 0 |
| `paired` | 0 | 0 | 67 | 1,323 | 690 | 188 | 0 | 0 |
| `followed` | 747 | 1,146 | 344 | 31 | 0 | 0 | 139 | 227 |
| `tempered` | 633 | 1,142 | 474 | 19 | 0 | 0 | 128 | 53 |

: The engine's classes of the 2,280 runs of record of each law. Each law also has 12 station faults, all on one structure number of the 12 x 24 system, in each of its three tiers. The last two columns count the runs where the engine's class and the card's ends disagree. {#tbl-engine}

```{=typst}
]
```

Over the five laws, 425 runs the engine completed end outside the card's line and 372 it did not
pass end inside it; on the held-back runs the counts are 231 and 187. For `followed` the second kind
outnumbers the first (227 against 139). On the strong tier and its variants, `matrix` diverged in
145 of 840 runs, `followed` in 19 and `tempered` in 18; on the held-back runs, 94 of 540, 10 and 5.
These are counts, not claims; the rule makes none about divergence.

### 5.3 Cell by Cell: The Level Claims

@fig-level gives every law's level claims by line and side, with the audit's verdicts.

![Each law's 552 level claims, by line and side, split by the audit's verdict: holds (solid), holds weaker (light, hatched with slashes) and does not hold (white, cross-hatched). Each line has 138 cells, so the two sides of a line sum to 138.](figures/fig2_level_claims.png){#fig-level fig-alt="Five panels of stacked horizontal bars, one per law, eight bars each (four lines, inside and outside). gradient and paired are outside both ends lines on every cell. gradient is inside the exposure line on nearly every cell and paired outside it on every cell. matrix, followed and tempered are inside the drive line on every cell, outside the 5 percent ends line on nearly every cell, and split between inside and outside on the 10 percent ends and the exposure lines, where most of the claims that do not hold are." data="data/level_counts.csv"}

**Ends at 10 percent.** `followed`’s median run is inside the line on 54 cells: 45 claims hold, 7
hold weaker and 2 do not hold. `matrix`’s is inside on 44 (38 hold, 6 do not hold) and `tempered`’s
on 38 (35 hold, 1 holds weaker, 2 do not hold). Almost all are on Own references: 53 of
`followed`’s, 38 of `matrix`’s and 33 of `tempered`’s. With Field references, 3 of `matrix`’s 6
inside claims hold, 3 of `tempered`’s 5, and `followed`’s one does not hold. On strong structures,
`followed` is inside on 5 cells and 4 of those claims hold, for example T01139 (3 x 12, stationary,
Own); one holds weaker, T00464 (12 x 12, stationary, Own). Neither `matrix` nor `tempered` is inside
on a cell of the strong tier itself. On the hard-only strong variant with Own references, all three
laws are inside on all 6 cells and every one of those claims holds. `gradient` is outside on all 138 cells (137 hold, 1 holds weaker) and `paired` on
all 138 (all hold).

**Ends at 5 percent.** No law's median run is inside the 5 percent line on any cell in a claim that
holds. `followed` has the only two inside claims, T00845 and T00919, both on the 3 x 12 system with
realistic structures and Own references, and neither holds: the study's median excursions were
-1.165 and -0.513 dB, the audit's +0.943 and +2.777 dB.

**Exposure at 3 dB.** `gradient` is inside the line on 136 cells (114 hold, 22 hold weaker); its 2
outside claims, T00986 and T01205, do not hold. `paired` is outside on all 138 (108 hold, 30 hold
weaker). The three `matrix`-family laws are split: `matrix` inside on 63 cells and outside on 75,
`followed` 70 and 68, `tempered` 61 and 77. Their exposure claims fail more often than those on any
other line (12 of `matrix`’s, 17 of `followed`’s and 18 of `tempered`’s do not hold), and Section 5.5
gives why.

**Drive at 6 dB.** `matrix`, `gradient`, `followed` and `tempered` are inside the headroom line on
all 138 cells: 96, 121, 83 and 94 claims hold, and the rest hold weaker. `paired` is inside on 59
(40 hold) and outside on 79 (53 hold).

### 5.4 Error, Law Against Law

The error claims compare the worst control's error at the highest rung each run reached. @fig-pairs
gives the claims among the three `matrix`-family laws; the rest are in `data/pair_counts.csv`.

![The pair claims among `matrix`, `followed` and `tempered`, by reading and side ("lower" means the first law named reads lower), split by the audit's verdict: holds (solid), holds weaker (light, hatched with slashes) and does not hold (white, cross-hatched). The numbers beside each bar are holds, holds weaker and does not hold.](figures/fig3_pair_claims.png){#fig-pairs fig-alt="Three panels of stacked horizontal bars. matrix against followed: error lower 21 claims, error higher 53, exposure higher 34, ends lower 8, plays higher 11. matrix against tempered: error lower 15, error higher 18, exposure lower 3, exposure higher 6. followed against tempered: error lower 55, error higher 4, exposure lower 47, ends higher 15, plays lower 18. Most bars are mostly solid; the exposure bars have the most cross-hatching." data="data/pair_counts.csv"}

**`followed` against `tempered`.** `followed` has the lower error in 55 claims: 46 hold, 7 hold
weaker and 2 do not hold. All 46 that hold are on the realistic and strong tiers and their variants,
35 with Own references and 11 with Field. The study's median differences of the held claims run from
-13.10 to -0.36 dB. `followed` has the higher error in 4 claims, all holding, from +0.21 to +0.35 dB: 2 on linear
structures and 2, T01782 and T01861, on hard-only realistic structures with Field references.

**`matrix` against `followed`.** `matrix` has the higher error in 53 claims (45 hold, 8 hold weaker,
none fails), all on the jointed tiers; the held ones run from +0.78 to +15.09 dB. It has the lower
error in 21 (15 hold, 5 hold weaker, 1 does not hold): 10 of the held ones are on linear structures,
8 of them with Field references, and the other 5 are on jointed structures with Field references (2 realistic, and 1 each soft-only
realistic, hard-only realistic and hard-only strong).
They run from -1.86 to -0.29 dB.

**`matrix` against `tempered`.** `matrix` has the higher error in 18 claims, all on the jointed
tiers: 15 hold and 3 do not hold. Two that hold are T00387 (12 x 12, strong, level records, Own),
whose study median was +0.490 dB with quartiles +0.000 to +1.536 and audit median +0.645, and T03287
(12 x 24, strong, level, Own). `matrix` has the lower error in 15 claims (10 hold, 3 hold weaker, 2
do not hold), and all 10 that hold are on linear structures, 7 with Field references. The held
differences (`matrix` minus `tempered`) are small either way: +0.47 to +2.29 dB and -1.23 to -0.25 dB.

**The baselines.** `gradient` has the higher error against `followed` in 135 claims and against
`tempered` in 135, with 103 holding in each and none failing; `matrix` has the lower error against
`gradient` in 134 (104 hold, none fails). `paired` has the higher error against `followed` in 100
claims (87 hold) and against `tempered` in 100 (88 hold), and the lower error goes to `matrix` in 100
(89 hold) and to `gradient` in 100 (80 hold). No error claim against either baseline fails. At the
rung each run reached, the median error of `gradient`’s runs of record is 70.9 percent and of
`paired`’s 1,013 percent, against 23.3 for `matrix`, 15.3 for `followed` and 24.2 for `tempered`;
these medians are counts over runs, not claims.

### 5.5 Exposure, Read at the Rung Reached

Exposure is read on every play at the rung it was played. A run that never leaves -12 dB reads about
12 dB below a run that reached full level with the same over-test relative to its own level, so the
rung a run reached is part of what the reading reflects [@twrsuite2026]. Where a cell holds runs
that ended on different rungs, its readings fall in groups, and the cell's median lies in whichever
group holds the middle structure. Each exposure result below is therefore given with the share of
runs that reached 0 dB and the median of each group: the runs that reached 0 dB, and those that
ended below it on any rung. Runs that made no play carry no exposure and are counted apart. The
groups for every set of exposure claims are in `data/exposure_groups.csv`. @fig-rungs gives the rungs each law's runs reached and its group medians.

![Left: each law's 2,280 runs of record by the highest rung reached: 0 dB (solid), -3, -6 or -9 dB (dotted), -12 dB (hatched with slashes) and no play (cross-hatched). Right: each law's median exposure over the runs that reached 0 dB (filled circles), over those that ended below 0 dB (open squares), both on the law's row, and over all its runs (grey diamonds, just below the row), with the 3 dB line dotted.](figures/fig4_rungs_exposure.png){#fig-rungs fig-alt="Left, stacked bars: matrix, followed and tempered reach 0 dB in most runs, gradient in about one run in eight and paired in none; most of gradient's runs and all of paired's played runs end at -12 dB. Right, markers: for matrix, followed and tempered the runs that reached 0 dB have medians a little over the 3 dB line and the runs below a few dB under 0 dB, and the all-runs median sits with the 0 dB group. For gradient the all-runs median sits with the runs below, about -9 dB. For paired, which never reached 0 dB, the median is about 13 dB." data="data/rungs_by_law.csv"}

**`gradient`’s low exposure comes with never completing.** `gradient` has the lower exposure against
`followed` in 120 claims (103 hold, 17 hold weaker) and against `tempered` in 122 (101 hold, 21 hold
weaker), and `matrix` has the higher exposure against `gradient` in 122 (104 hold). In the cells of
the held claims against `followed`, 6.1 percent of `gradient`’s runs of record reached 0 dB, against
82.0 percent of `followed`’s; `gradient`’s runs below 0 dB had a median exposure of -9.34 dB and its
runs at 0 dB +2.84 dB, against -3.59 and +3.74 dB for `followed`. On the held-back structures the
shares were 3.6 and 86.1 percent, with 0 dB medians of +2.75 and +3.47 dB and medians below of
-9.67 and -5.44 dB. Against `tempered` the picture is the same: in the held claims' cells 6.5
percent of `gradient`’s runs and 77.1 percent of `tempered`’s reached 0 dB, with 0 dB medians of
+2.69 and +4.30 dB and medians below of -9.26 and -1.85 dB (held back: 4.2 and 82.4 percent;
+2.71 and +3.73 dB; -9.52 and -4.77 dB). Of `matrix`’s 122 higher-exposure claims against
`gradient`, 104 hold, 17 hold weaker and 1, T01038, does not hold (study median +6.024 dB, audit
-0.459 dB). In the held claims' cells 75.7 percent of `matrix`’s runs and 6.1 percent of
`gradient`’s reached 0 dB, with 0 dB medians of +4.65 and +2.84 dB and medians below of -1.40 and
-9.22 dB (held back: 81.2 and 3.8 percent; +4.08 and +2.79 dB; -2.98 and -9.51 dB). Over all its runs, `gradient` reached 0 dB in 301 of 2,280 (13.2
percent) and completed none; 1,957 ended at -12 dB. Its low exposure is a reading taken at the first
rung, not evidence that it over-tests less at full level. The same holds for its 114 held level
claims inside the 3 dB line: in those cells 9.7 percent of its runs reached 0 dB, with medians of
+2.20 dB at 0 dB and -9.13 dB below (held back: 7.2 percent; +2.62 and -9.51 dB).

**`paired`.** `paired` never reached 0 dB: 1,578 of its runs ended at -12 dB and 702 made no play.
Its runs that played have a median exposure of 12.93 dB, all read at -12 dB, so it is outside the 3
dB line on every cell (108 claims hold, 30 hold weaker) while playing 12 dB below full level.

**`followed` against `tempered`.** `followed` has the lower exposure in 47 claims: 35 hold, 3 hold
weaker and 9 do not hold. In the cells of the held claims, 93.8 percent of `followed`’s runs and 86.2
percent of `tempered`’s reached 0 dB, and the medians of those groups were 1.90 and 3.08 dB; the
runs below 0 dB had -0.64 and 0.46 dB. On the held-back structures the shares were 96.3 and 90.3
percent and the 0 dB medians 1.84 and 2.73 dB. Here the shares are close and the 0 dB groups differ,
so the difference is not the rung.

**`matrix` against `followed`.** `matrix` has the higher exposure in 34 claims: 20 hold, 5 hold
weaker and 9 do not hold. In the held claims' cells 75.0 percent of `matrix`’s runs and 86.8 percent
of `followed`’s reached 0 dB, with 0 dB medians of 5.34 and 3.05 dB and medians below of 0.91 and
-0.90 dB; on the held-back structures 83.5 and 87.0 percent, with 0 dB medians of 4.76 and 2.58 dB.
`matrix` against `tempered` has 9 exposure claims, 6 of which hold. In 3 `matrix` has the lower
exposure (2 hold); in the held ones' cells every run of both laws reached 0 dB, in the study and the
audit, with 0 dB medians of 0.98 and 2.06 dB (held back 0.80 and 1.51 dB). In 6 it has the higher
(4 hold); in those cells 67.1 percent of `matrix`’s runs and 70.0 percent of `tempered`’s reached
0 dB, with 0 dB medians of 4.19 and 3.57 dB and medians below of 1.09 and -0.28 dB (held back: 70.0
percent each; 0 dB medians 4.87 and 3.57 dB).

**The `matrix` family against the 3 dB line.** Over all runs of record, 77.4 percent of `matrix`’s,
83.9 percent of `followed`’s and 78.3 percent of `tempered`’s reached 0 dB. Their runs that reached
0 dB had median exposures of 3.90, 3.21 and 3.74 dB, over the 3 dB line, and their runs below 0 dB
-1.11, -3.57 and -1.51 dB. In the cells of their held level claims inside the line, 80.6, 84.2
and 78.3 percent of the runs reached 0 dB, with 0 dB medians of 1.63, 1.51 and 1.81 dB and medians
below of -3.91, -4.77 and -3.91 dB; in the cells of their held claims outside it, 76.6, 86.1 and
79.1 percent, with 0 dB medians of 6.03, 5.78 and 5.85 dB and medians below of 0.20, -1.01 and
0.36 dB. On the held-back structures the shares were 81.7, 87.8 and 80.9 percent inside and 83.4,
93.4 and 85.7 percent outside. The shares are close on both sides of the line; what sets a cell
inside or outside is the 0 dB group's own exposure. Their level claims on the 3 dB line fail more often than those on any other
line (Section 5.3), and Section 5.8 gives how many of those that fail are explained by a shift in the
share of runs that reached 0 dB.

### 5.6 Plays and Ends, Law Against Law

`followed` reaches its first full-level pass in fewer plays than `tempered` in 18 claims (14 hold, 4
hold weaker), and `matrix` takes more plays than `followed` in 11 (10 hold, 1 holds weaker). On the
ends share, `followed` ends more runs inside the line than `tempered` in 15 claims and than `matrix`
in 8, all holding. `matrix`, `followed` and `tempered` end more runs inside than `gradient` in 35,
51 and 33 claims, and the same numbers against `paired`; of those, 33, 51 and 32 hold against each.

### 5.7 Repeats and the Engine's Default Guards

A later fix to the scorer, for a full-level play cut short, changes no card of record: a scan of
all 18,300 run files of record found none on which it changes the scorer's path.

Two further sets were run after the study and judged by an independent audit of their own; the
suite article gives the full account [@twrsuite2026]. What follows are counts, not claims: every claim
and verdict above is on the widened guards and noise seed 11. The default-guard set covers 24
structures of the 6 x 12 and 6 x 6 systems, 12 of the study's and 12 held back; the noise set covers
4 of them.

**The engine's default guards.** Each of those 720 runs of record was run again with the engine's
default guard setting in place of the widened one; the case changes in nothing else. The guard
setting sets more than the guards: it also sets the identification drive and the alarms and stops on
the unseen part of the response. The suite article gives the full list of what each setting sets
(Section 2.5 of [@twrsuite2026]). Each default run is compared with its widened partner.

- **Ends.** 139 widened runs and 90 default runs end inside the 10 percent line; 49 pairs are inside
  on the widened run only and none on the default run only. Widened against default: `followed` 61
  and 30, `matrix` 41 and 31, `tempered` 37 and 29, `gradient` and `paired` 0 and 0.
- **Top rung.** 396 widened runs and 206 default runs reached 0 dB; the default run's top rung is
  lower on 340 pairs, the same on 380 and higher on none. Widened against default: `followed` 137
  and 72, `tempered` 125 and 67, `matrix` 122 and 67, `gradient` 12 and 0, `paired` 0 and 0.
  `followed` completed 60 and 38 runs, `matrix` 51 and 39, `tempered` 51 and 39.
- **How the default runs ended.** 175 are `held`, 109 are law faults, 243 tripped on the envelope,
  7 diverged and 186 ended on the ladder. All 109 law faults are `paired`’s, so each of `paired`’s
  144 default runs either held or faulted; of its 42 widened runs that faulted, the default partners
  of 35 faulted too and 7 held. The 109 default runs of
  `gradient` that did not hold tripped on the envelope at -12 dB; `matrix`’s 46, `followed`’s 42 and
  `tempered`’s 46 default runs tripped on the envelope as well.
- **The `held` ending.** The run file of each `held` run records the class `held`, with no outcome
  from the engine, no reason and no guard named, 0 plays, and a detail saying that a control's
  reference is out of reach over its 10 percent gate; the sets audit labels these runs
  `hold:out_of_reach`. They are the same 35 combinations of
  structure, record and reference for every law, all with Own references: 35 of each law's 72 Own
  pairs. The guard table of the suite's format document (its Section 5) does not list this ending.
- **Error and exposure.** Held and faulted runs carry no reading, and most tripped runs carry none (of
  the 243 default runs that tripped, 32 carry an exposure and 1 an error), so only 194 of the 720 pairs have the error at the top rung on both sides, and only 225 the exposure. Of the 194, 189
  differ by 0.2 dB or less; the 5 beyond are on the study side in the realistic tier, 4 of
  `followed`’s and 1 of `matrix`’s. Of the 225, 189 are within 0.2 dB, 2 are higher on the default
  run (both `followed`’s) and 34 lower (`matrix` 12, `tempered` 12, `followed` 10). On 17 of those
  34 the default run stopped on a lower rung, 12 of them in the strong tier, where the median
  difference is 4.97 dB lower over 24 pairs; exposure is read at the rung reached, so that lower
  exposure comes with less of the test played. Of the widened runs, 55.0 percent reached 0 dB,
  with a median exposure of 4.86 dB over those 396, and -0.54 dB over the 282 that stopped below
  0 dB. Of the default runs, 28.6 percent reached 0 dB, with 5.90 dB over those 206, and 2.43 dB over
  only 19 below 0 dB: 495 default runs carry no exposure. 42 widened and 284 default runs have no top rung: they held or faulted before
  any play.

**Another noise sequence.** On two of those structures a side, one of the 6 x 12 system's strong
tier and one of the 6 x 6 system's realistic tier, each of the 60 widened jobs a side was run three
more times with a new noise sequence, four runs a job. A span is the largest minus the smallest of
the four.

- **Endings.** The outcome and the ends are the same in all four runs on 57 of 60 study jobs and 59
  of 60 held-back jobs. The four that change are 2 of `paired`’s and 2 of `followed`’s, and neither
  the ends nor the plays change: in each, the ends are outside and 40 plays are scored in every run.
- **Spans.** Over the 54 jobs a side with readings in all four (the other 6 are law-fault jobs with
  none), the median error span is 0.006 dB in the study and 0.009 dB held back, the largest 5.997
  and 6.660 dB, and 5 and 5 jobs span more than 0.2 dB. The median exposure span is 0.011 and 0.023
  dB, the largest 5.980 and 5.013 dB, and 7 and 6 jobs span more than 0.2 dB. No job's plays scored
  span more than 2. The largest error and exposure spans on each side are `paired`’s; of the 15 jobs
  over a threshold, 8 are `followed`’s, 3 `matrix`’s, 3 `paired`’s, 1 `tempered`’s and none
  `gradient`’s.
- **One job crosses rungs.** `followed` on the study's 6 x 6 realistic structure with a stationary
  record and a Field reference has its top rung at -6 dB in two runs and at 0 dB in the other two, so
  its error span of 2.74 dB compares readings taken on different rungs.

### 5.8 The Audit

The audit ran every law on the 230 held-back structures, 6,900 runs. Of the 5,072 claims about the
laws, 4,218 hold (83.2 percent), 731 hold weaker (14.4 percent) and 123 do not hold (2.4 percent). Of
the 2,760 level claims, 2,300 hold, 381 hold weaker and 79 do not hold; of the 2,312 pair claims,
1,918, 350 and 44. @tbl-pairs gives the pair claims by law pair and the level claims by law, as the
auditor's report gives them.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Claims | Holds | Holds weaker | Does not hold | All |
|---|---|---|---|---|
| `matrix` against `gradient` | 273 | 51 | 5 | 329 |
| `matrix` against `paired` | 213 | 35 | 4 | 252 |
| `matrix` against `followed` | 98 | 19 | 10 | 127 |
| `matrix` against `tempered` | 31 | 3 | 8 | 42 |
| `gradient` against `paired` | 155 | 45 | 0 | 200 |
| `gradient` against `followed` | 306 | 53 | 1 | 360 |
| `gradient` against `tempered` | 268 | 53 | 2 | 323 |
| `paired` against `followed` | 244 | 43 | 1 | 288 |
| `paired` against `tempered` | 216 | 34 | 2 | 252 |
| `followed` against `tempered` | 114 | 14 | 11 | 139 |
| `matrix`, level | 455 | 77 | 20 | 552 |
| `gradient`, level | 509 | 41 | 2 | 552 |
| `paired`, level | 477 | 69 | 6 | 552 |
| `followed`, level | 416 | 107 | 29 | 552 |
| `tempered`, level | 443 | 87 | 22 | 552 |

: The laws' claims by the audit's verdict: pair claims by law pair, level claims by law. {#tbl-pairs}

```{=typst}
]
```

By reading, the claims that fail most are on exposure: 49 level claims on the 3 dB line and 22 pair
claims. Then come the ends at 10 percent, with 20 level claims, and the error and the plays, with 8 pair
claims each.
Counting a pair claim for both its laws, the claims that do not hold touch `followed` 52 times,
`matrix` 47, `tempered` 45, `paired` 13 and `gradient` 10. The baselines' claims fail least because
most of them place a law far outside a line or far from another law.

A follow-up read the existing cards of the 71 exposure claims and the 24 level ends claims that do
not hold (95 of the 101 laws claims on exposure or ends that do not hold; the 6 pair ends claims
were not in it), to ask
whether a claim's median moved because a different share of structures reached 0 dB. It changed no
verdict. It put each claim in one of three classes:

- **The share of structures reaching 0 dB moved** against the claim: 34 claims, 33 of them on
  exposure. Among them are the 9 exposure claims on the 12 x 12 system with linear structures and
  Field references (Section 7).
- **The groups agree and the share did not move**; the claim turned on the spread within the
  groups: 3 claims.
- **A real difference within the groups**, where a group's median itself changed side between the
  study and the audit: 58 claims, among them 23 of the 24 level ends claims.

So about a third of these claims fail for the rung share, and the rest are differences between the
structures that remain when runs that reached the same rung are compared.

## 6. Where Each Law Is Good and Where It Falls Short

**`matrix`.** It is good on linear structures: there it holds the lower error against both
`followed` and `tempered` in the claims that hold, most with Field references, and it is inside the
10 percent line on 38 held cells, all but 3 with Own references. It falls short on the strong tier itself,
where its median run is inside the line on no cell, it has the higher error against `followed` in 45
held claims and against `tempered` in 15, and it diverged in 145 of 840 strong-family runs of
record. On jointed structures with Field references it holds the lower error against `followed`
in 5 claims. It reads the higher exposure against `followed` in 20 held claims.

**`gradient`.** It falls short on every reading that needs full level: it is outside both ends lines
on every cell, has the higher error against each `matrix`-family law in more than 100 held claims, and
completed no run of record. Its low exposure comes with staying on the first rung, not with
control at full level (Section 5.5). Its drive is inside the headroom line on every cell; this
article does not show how that reading splits by rung.

**`paired`.** It never left the first rung, is outside both ends lines and the 3 dB line on every
cell, and ended 1,323 runs as diverged and 690 as law faults. Its drive is inside the 6 dB headroom
line on 59 cells, 40 of those claims holding, and outside on 79, 53 holding. It
corrects each drive from one control, and on these structures every drive moves every control.

**`followed`.** It is good where the structure changes with level: on the jointed tiers it holds
the lower error against `tempered` in 46 claims (the higher in 2, on hard-only realistic structures
with Field references) and against `matrix` in 45 (the higher in 5, all with Field references), it is the only law whose
median run is inside the 10 percent line on cells of the strong tier itself (4 held claims), and it ends the most runs
inside the line, 36.6 percent of the study's and 42.5 percent of the held-back runs. It falls short
with Field references, where it is inside the line on one cell and that claim does not hold, and on
linear structures, where `matrix` holds the lower error in 10 claims. Its level claims include the
most that do not hold, 29, mostly on the exposure line, and its only 5 percent claims, T00845 and
T00919, do not hold.

**`tempered`.** It is good as a guard against divergence: 18 of its 840 strong-family runs of record
diverged, against 145 for `matrix`, and it holds the lower error against `matrix` on the jointed
tiers in 15 claims, with `matrix`’s error over `tempered`’s from +0.47 to +2.29 dB. It falls short of `followed` on the jointed tiers (46 held
claims against it on error, 15 on ends), is inside the 10 percent line on no cell of the strong tier itself, and on
linear structures `matrix` holds the lower error against it in 10 claims.

## 7. Limits

- **The 12 x 12 system with linear structures and Field references.** No run of any law completed
  there or ended inside the 10 percent line: 0 of 300 runs of record and 0 of 150 held-back runs.
  All 30 of its ends claims, 15 on each line, place the median run outside and hold, and 9 of its
  exposure claims do not hold
  because the share of structures reaching 0 dB differed between the sets. This is a limit of what
  the study can say about those cells, not a result about any law.
- **One noise sequence, one guard setting.** Every claim rests on one sequence of measurement noise a
  problem and on the widened guards. The sets of Section 5.7 test the guards on 24 structures of
  two systems and the noise on 4 of them, as counts only: on the engine's default guards fewer runs reach 0 dB or end inside the
  line, and most pairs have no error or exposure reading on both sides to compare; with another noise
  sequence the median spans are 0.023 dB or less, and 15 of 120 jobs move by more than a threshold.
- **Defaults only.** Every law ran at its shipped defaults; no tuning of any law was tried.
- **The ends are the card's.** The engine's own pass disagrees with the card on 797 runs of record by
  design; a reader who takes the engine's classes as the judgment would count completions
  differently (Section 5.2).
- **Medians of cells, not runs.** A claim is about a cell's median structure. A law can hold a claim
  inside a line while a third of its runs in the cell end outside it.
- **Simulation only.** The structures, the shakers and the noise are simulated; no claim here has
  been tested on hardware.

## Data Availability

The suite, draft 0.1, is published as a data set, DOI 10.5281/zenodo.25003868, and the run records
and scorecards of the study, of the linear tier's rerun (whose runs replace the study's first linear
runs, which are released too) and of the audit, the readings file, the claims file and the auditor's verdicts as a
separate results record, DOI 10.5281/zenodo.25003872. The claims file's SHA-256 is
`b5281990dfd74c620dcf89ddfaf000ff7bae3be2609bdb7bf4153abbf4209909`, the readings file's
`f759a6a2a7ed491356ad5241de10c5d1bc2f874f753f5b8ebdfdb9be4a996e80` and the verdicts file's
`aa80f164f35d3b964410888474d0d2ac3f15634b72e1c733b2c5a4fb51680eca`; `code/laws_results.py` checks
all three before it reads them.

The data behind every figure and every number, and the code that computes and draws them, are with
this article in `data/` and `code/`. `data/claims.csv` holds the 5,072 claims about the laws with
their verdicts. Every number in the text is in `data/numbers.csv` with its key and its source, and
`code/check_numbers.py` checks the text against it. The default-guard pairs and the repeat jobs of Section 5.7 are in `data/sets_pairs.csv` and
`data/sets_repeats.csv`, from the sets audit's files without their case ids and paths. Most numbers are read from what the results
record releases: the claims file, the verdicts, the readings files, the run folders with their
scorecards and run files, the screen's tables and the sets audit's files. The follow-up's classes are
in `data/not_holding_follow_up.csv`, released here, and the shipped defaults come from the laws
primer article's released `data/numbers.csv`; `data/README.md` lists every source. The code is under the MIT license; the data under CC
BY 4.0.

## Contribution Statement

Kevin Cross is the sole author. He directed the laws' design and build, the screen, the study, the
claims rule, the audit and the follow-up, and their analysis.

## How This Was Made

The text, the figures and the code that computes and draws them were written with Claude Code, an AI
coding assistant running Anthropic's Claude models, under Kevin Cross's direction: a lead session
configured as `claude-fable-5-2`, the serving model not checked, with building, review and audit
agents. The project's log of who did each step records: the study runner, built by a building agent
(Opus tier) while the lead reviewed and ran the checks; the study batch, run by the batch under the
operating system's scheduler while the lead watched counts only; the claims rule, written by a
building agent (Opus tier) kept from the results until the rule was committed; the held-back audit
batch, run by the batch under the scheduler, with nobody reading a card before the auditor; the
independent audit, by a separate agent (Opus tier) given only its brief, writing its own code, kept
from the lead's scripts and the study's tables; the default-guard and repeat sets, prepared by a
building agent (Opus tier as configured) and checked and launched by the lead; the rerun of the
screen's tests 4 and 5 on the fitted step, by a building agent (Opus tier as configured); the scorer
fix, the sets' rescore and the scan of the run files, by a building agent (Opus tier as configured;
the serving model not checked); the Field 12 x 12 analysis and its follow-up on every exposure and
ends claim that does not hold, by a building agent (Opus tier as configured; the serving model not
checked); this article's first draft, by a drafting agent (Opus tier as configured; the serving
model not checked); the independent audit of the sets, by an auditing agent (Opus tier as
configured; the serving model not checked) with its own code, not the lead's; this article's review,
by a reviewing agent (Opus tier as configured; the serving model not checked); the revision for the
review's 14 findings, by the drafting agent (Opus tier as configured; the serving model not
checked); and the sets section (5.7) filled from the sets audit, by the drafting agent (Opus tier as
configured; the serving model not checked). The log has no row for the original screen, and none for
the building of the five laws, so how they were done is not stated here. The author is responsible
for every word, number and line of code.

## Acknowledgments

The 5 percent line is drawn from MIL-STD-810H with Change 1, a standard of the U.S. Department of
Defense [@mil810h2022]. The structures and the way a benchmark problem is made, run, scored and
audited come from the Open Benchmark Set's program [@obs2026] and its MIMO Random suite
[@obsdata2026], and the claims rule and the shape of this article from the series' earlier laws
articles [@randomlaws2026; @sinelaws2026]. The published sources of each law's ideas are credited in
the primer [@twrprimer2026]. The computations use NumPy [@harris2020] and the figures Matplotlib
[@hunter2007].

## References

## Implemented In

The five laws are in Hertzforge, https://github.com/Hertzforge/Hertzforge, main branch at commit
`5f78e193f20682f42f1ede43cdd46df9bb97cc81`: `crates/hertzforge-mimo-twr-law-math`, `crates/hertzforge-mimo-twr-laws` and the engine,
`crates/hertzforge-mimo-twr`. The runs of record were made by the study runner built from commit
`6eea718640db86ab35b098a33c97518d41a16cf8`, whose program SHA-256 is recorded in every run file; to
reproduce them, build from that commit. The suite, the claims rule (`twr/make_claims.py` at commit
`700312e`) and the scorer are in the Hertzforge Open Benchmark Set's repository,
https://github.com/Hertzforge/benchmarks, folder `twr/` [RELEASE: the release tag; none exists yet].
This article's code is in its `code/`.
