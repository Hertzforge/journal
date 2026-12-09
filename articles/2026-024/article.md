---
# Filled in by the editors at publication.
id: "2026-024"
version: 1
date: "2026-12-09"
doi: "10.5281/zenodo.25003924"
doi_latest: "10.5281/zenodo.25003923"
note: First published.

# Filled in by the authors.
title: "Multi-Shaker Time Waveform Replication: Control Laws That Failed a Pre-Build Screen in Simulation, and Why"
type: Negative Result
evidence: simulator
evidence_note: "Simulations only. One pre-build screen in the Python research testbed, not in the shipped Hertzforge engine: 18 simulated structures (seeds 0, 1 and 2 of two frame systems, 6 shakers with 6 controls and 6 shakers with 12, linear, realistic and strong), three record kinds and two reference kinds, one run of each law on each case, one sequence of measurement noise, every law at one untuned setting. Only the verdict on least_effort was recomputed by the independent review of the screen; the other verdicts here are the screen's scripts', with the clauses the review checked named. The diagnoses rest on an offline closed form on the exact small-signal response of the linear structures. Nothing here was run on shakers."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: ["Conceptualization", "Methodology", "Software", "Validation", "Formal analysis", "Investigation", "Data curation", "Visualization", "Writing: original draft", "Writing: review and editing"]
implemented_in: ""
benchmarks: "None of the Open Benchmark Set's published suites. The screen ran on problems made by the research testbed's own problem maker from the MIMO Random suite's structures, version 0.2 (DOI 10.5281/zenodo.24310742): frame-6x6 and frame-12x6, linear, realistic and strong, structures 0 to 2"
contents: true
abstract: >
  Multi-shaker time waveform replication corrects every drive between plays of a record until the
  controls reproduce it. Before Hertzforge's MIMO TWR module was built, candidate control laws were
  run against its default law, `matrix`, in a screen with a pass rule set in its plan: 1,080
  runs on 18 simulated structures. This article reports what failed that rule and why, as far as the
  record shows. `least_effort`, a norm-optimal step with a penalty on the drive, was the one candidate
  eligible for the build that the screen rejected: its error on the linear structures was 15.55 dB
  over `matrix`’s in the median against a line of 0.5 dB, and on the nonlinear Field references it
  cut the drive but raised the error past its line. An offline closed form shows that its step size
  sets what the screen read, and that its drive penalty alone would fail the same test even fully
  converged. The band transition, which gives up half the controls above a chosen frequency, was
  slow on references the shakers can reach, losing on the controls it gave up; on references they
  cannot fully reach it lost on every control and moves toward a wrong fixed point. Two built-in laws
  run as baselines, `gradient` and `paired`, and the fixed-gain iteration in its published form, at
  a gain and threshold this effort chose, also failed the rule; for the built-ins this is a testbed
  result that does not stand for the shipped laws. Every law ran at one untuned setting with one noise sequence: what
  is claimed is that each did not work as built, not that it cannot work.
---

## Summary

A time waveform replication (TWR) test plays a recorded or synthesized time history so that the
accelerometers on a test article reproduce it. With several shakers on one article, each shaker moves
every accelerometer, so a control law corrects every drive at once, play after play, until the
response matches. The published method and its limits are mapped in the Survey of this series
[@twrsurvey2026]; the benchmark problems are proposed in its suite article [@twrsuite2026]; the laws
that ship in Hertzforge are described in the primer on the laws [@twrprimer2026].

Before the module was built, the candidate laws were screened against `matrix`, the default law,
under a rule set in the screening plan. This article reports, in the pattern of the MIMO Sine Negative
Result [@sinednw2026], what failed that rule, what was diagnosed and what was not tried.

**What failed, and how far the evidence goes:**

- **`least_effort`** (Section 4), a norm-optimal step with a penalty on the drive and on its change.
  It was eligible for the build, and it is the only eligible candidate the screen rejected. It ended
  in tolerance on 0 of 36 runs on each tier. Its linear error was +15.55 dB against `matrix`’s in the
  median, where the line was +0.5 dB; on the nonlinear Field references it cut the drive by 11.67 dB
  but raised the error by 4.01 dB, where the line was 3 dB. The independent review recomputed this
  verdict from the run files. A closed form on the linear structures, checked against the recorded
  runs, finds both of its terms at work: at the screen's step the runs were still falling when the
  ladder ended, and the drive penalty alone sets a floor that fails the same test at convergence
  (+8.28 dB).
- **The band transition** (Section 5), tall control over the low band and square control over a
  chosen half of the controls above it. On the 6 x 6 frame it is `matrix` exactly; on the 6 x 12
  frame it was worse by more than 1 dB on 48 of 54 runs. It failed by test 4: two fewer ends in one
  realistic cell. On references the shakers can reach, the loss is on the controls it gives up and,
  in the closed form, it is speed; on references they cannot fully reach, the kept controls lose too,
  its fixed point is wrong and each play moves the drive toward it.
- **Two built-in laws run as baselines, `gradient` and `paired`** (Section 6). Both failed tests 1
  and 4: `gradient` ended no run in tolerance, `paired` diverged on all 108. They are baselines in the
  laws' results article and stay in the product; this is a result in the research testbed, which by
  the series' agreement rule does not stand for the shipped laws.
- **The fixed-gain iteration in its published form** (Section 7), at a gain and truncation this
  effort chose, since its sources print neither. The best arm on the linear tier, ending all 36
  linear runs in tolerance; on the nonlinear tiers 51 of its runs ended as diverged by the screen's
  stop rule, and it failed test 4.

**What they have in common** (Section 11). The failures of `least_effort`, `gradient` and `paired`
show on the linear structures, where the model is close to exact, and the band transition's loss is
already there on the linear 6 x 12 runs; only the published form's failure needed the nonlinear
tiers. Two of the laws gave up something on purpose (error for drive, controls for conditioning),
and the screen measured the price before any benefit could show.

**How far the evidence goes.** One screen in the Python research testbed, 18 structures, one run of
each law on each case, one noise sequence, one setting a law, screen seeds 0 to 2 only. Only
`least_effort`’s verdict was recomputed independently. The diagnoses are offline, on the exact linear
response; this article's independent review re-derived their main numbers with its own code, and
several of the diagnosis scripts' own expectations missed (Sections 4.5 and 5.5). On a testbed that
steps linear structures as the engine does, test 1 gave every verdict again, and tests 2 to 5 gave
the eligible candidates' verdicts again, bit for bit; the other arms' tests 2 to 5 were not run again
(Section 8).

## 1. The Problem

A multi-shaker TWR controller plays the whole record, reads every control, computes the next drive
for the whole record, and plays again. Per frequency line, the update is the drive plus a learning
matrix times the error. The published form takes that matrix from the regularized inverse of the
measured frequency response, times a fixed gain [@twrsurvey2026]. Its limits are known in outline:
where the structure's phase differs from the model's by 90 degrees or more no gain converges; with
more controls than shakers, part of the reference cannot be reached by any drive; and where the
measured response is badly conditioned, the inverse amplifies noise in weak directions.

The candidates were chosen to address those limits: a law that keeps the drive small where the
shakers would work against each other (`least_effort`), a law that drops controls at high frequency
where the tall setup is worst conditioned (the band transition), and others that passed and are
described in the primer on the laws [@twrprimer2026]. Three baselines ran beside them: `gradient` and
`paired`, built into the module's first version as a safe fallback and the contributor's template,
and the fixed-gain iteration in its published form, at settings this effort chose (Section 7).

## 2. The Screen

### 2.1 What Ran

The screen ran in the research testbed, a Python restatement of the loop and the laws, from a frozen
copy of its code. It did not run in the shipped engine. Its problems were made by
the testbed's own problem maker, written to the screening plan, from the MIMO Random suite's
structures [@obsdata2026]: seeds 0, 1 and 2 of the 6 x 6 frame (6 shakers, 6 controls) and the 6 x 12
frame (6 shakers, 12 controls), each linear, realistic and strong, 18 structures. Each structure was
played with three record kinds (stationary random, random under a slowly changing level, and bursts
on a background), 16 s at 8,192 Hz with forcing flat from 20 to 2,000 Hz, and two reference kinds:
Own, the response to a drive on the structure's own shakers, which the shakers can reach; and Field,
forced from points the shakers do not drive. On the 6 x 12 frame the Field references carry 23.1 to
37.5 percent of their rms that the small-signal model says no drive can reach; on the 6 x 6 frame at
most 1.8 percent. A Field run is judged against its reachable part.

Each run climbed a ladder of rungs at -12, -9, -6, -3 and 0 dB, at most 8 plays a rung, 40 in all,
with the model identified once at the first rung's drive level, measurement noise from seed 11, and
widened guards, so that the laws, not the guards, decided where a run ended. A run ended in tolerance
when the last full-level play had every control inside 10 percent; it ended at a rung not passed, or
as diverged after two rises in a row or an error over 1.5 times the rung's best.

The main set was 1,080 runs: 18 structures, three record kinds, two reference kinds and 10 arms, 108
runs an arm. Two smaller sets ran beside it: 90 runs with the exact small-signal model on the strong
tier, and 12 runs at the product's default guards. The batch ran 1,162 runs with 0 failures, and 20
pilot runs were already on disk; it took about 2.0 h on four processes.

### 2.2 The Pass Rule, Set in the Screening Plan

Each arm was compared with `matrix` (Tikhonov floor 0.01 of the band's largest singular value, gain
0.25) on the same structures, references and noise. The readings: whether a run *ends* in tolerance;
its error *e*, the worst control's rms error on the last play at the highest rung reached; its
*exposure*, the worst short-time rms or peak against the full-level reference at controls and
held-out gauges; and its *plays*, capped at 40, a run that never passes full level scored 40.

1. **No harm on a linear structure:** over the 36 linear pairs, the median of 20 log10(e / e of
   `matrix`) is at most +0.5 dB.
2. **No more over-test:** over the 72 nonlinear runs, the median of the exposure minus `matrix`’s is
   at most +1 dB.
3. **Not too costly:** the median of plays over the nonlinear runs is at most twice `matrix`’s.
4. **Better somewhere:** in some nonlinear cell (a tier, a record kind and a reference kind, six
   structures) it ends in tolerance on at least two more structures than `matrix`, or, where neither
   ends, its median error ratio is at most -1 dB with five of six below zero; and in no nonlinear
   cell does it end on two or more fewer structures than `matrix`.
5. **For `least_effort` only, in place of test 4:** on the nonlinear Field cells, its drive norm is at
   least 3 dB under `matrix`’s in the median, with its error no more than 3 dB above.

An arm passes on tests 1 to 4 (1, 2, 3 and 5 for `least_effort`). Only three candidates could enter
the build by passing; the band transition and two others were to be recorded whatever they did; the
baselines were judged by the same rule. The experiment log records an expectation for every arm,
written, by the log's own account, before the first run; the screen's independent review did not
check that order against file evidence. Of 36 clauses, 30 were met and 6 missed.

**Test 3 could not fail.** `matrix` ended in tolerance on 17 of the 72 nonlinear runs, fewer than
half, so its scored median was the 40-play cap and twice it was out of reach. This was foreseen
before the runs and reported. Beside it, not as a verdict, the median of plays actually played: 24
for `matrix`, and every arm under twice that.

### 2.3 What Was Checked Independently

A reviewer who did not build the testbed or run the screen wrote its own code from the rule's words,
read all 1,080 main-set run files directly and applied tests 1 to 5. It compared every one of the
1,182 rows of the runs table with its run file and found 0 differences; it reran three runs bit for
bit and ran the rule's unit tests (12 passed). Its claim covered the verdicts of the three eligible
candidates: two passes, and `least_effort`’s fail, which it recomputed with no number changed. It did
not recompute the verdicts of the band transition or of the baselines. For those, the verdicts here
are the screen's scripts', and the row-by-row check covers their readings; each section names the
expectation clauses the review rechecked.

## 3. The Law Every Arm Was Compared With

`matrix` corrects the drive through a Tikhonov-regularized inverse of the identified response, at a
gain of 0.25 a play. In the screen it ended in tolerance on 25, 17 and 0 of 36 runs on the linear,
realistic and strong tiers. Its median error on the linear tier was 9.3 percent of the reference's rms.
It is the yardstick, not a target: an arm that loses to it on the linear tier, where the model is
nearly exact, has a cost the nonlinear tiers cannot hide.

![How the runs ended, by arm and tier (L linear, R realistic, S strong), 36 runs each. Solid: ended in tolerance. Single hatch: a rung not passed. Cross hatch: diverged. Data: `data/outcomes.csv`, from the screen's outcome table.](figures/fig1_outcomes.png){#fig-outcomes fig-alt="Stacked bars, three per arm for the linear, realistic and strong tiers, each out of 36 runs. matrix: 25, 17 and 0 in tolerance. least_effort: every run a rung not passed. Band transition: 13, 13 and 0 in tolerance, with diverged runs on every tier. gradient: no run in tolerance, nearly all a rung not passed. paired: every run diverged. Fixed-gain, published form: 36 in tolerance on the linear tier, 8 on the realistic tier, and most strong runs diverged." data="data/outcomes.csv"}

## 4. `least_effort`, a Norm-Optimal Step With a Penalty on the Drive

### 4.1 The Idea and Its Source

Each next drive minimizes, per frequency line, the weighted error the model predicts, plus a penalty
on the drive and a penalty on its change from the last play. Setting the gradient to zero gives the
update and its fixed point; with no drive penalty and unit weights it is `matrix`’s Tikhonov step at
gain 1, so the change penalty is both the regularization and the step size (derived in this
effort's derivations and checked by hand by a second party). The norm-optimal form is published in iterative learning
control [@rogers2024]; the penalty on the drive itself, and its use against shakers that work
against each other on a tall setup, is this effort's proposal.

### 4.2 Why It Was Reasonable

Among the sources found and read for the Survey of this series [@twrsurvey2026], none gives a law for
many responses on one flexible structure with shakers that can oppose each other. A law that gives up error in the directions that cost the most drive is a direct
answer, and it was judged on that trade: test 5 asked for 3 dB less drive at no more than 3 dB more
error. Both penalties were set as fractions of each line's largest singular value squared: drive
penalty 0.01 and step 3.0. The step was raised from 1.0 to 3.0 before the screen, on tuning structures,
so that its strongest direction moves about as far a play as `matrix`’s at gain 0.25.

### 4.3 The Expectation

Recorded in the experiment log before the runs, by the log's own account: test 1 fails (on the tuning structures it was 9.3 to 17.6 dB worse than
`matrix` on the realistic reachable runs); on the nonlinear Field cells its drive is at least 3 dB
under `matrix`’s but its error more than 3 dB over, so test 5 fails, and it does not pass. All five
clauses were met.

### 4.4 What Happened

It failed tests 1 and 5. Test 1 read +15.55 dB, with all 36 linear pairs over the line (@fig-test1).
Test 5 read a drive of -11.67 dB, which meets its line, and an error of +4.01 dB, which does not.
Test 2 passed at -3.78 dB, and test 3 could not fail; it played a median of 17 plays against
`matrix`’s 24. All 108 runs ended at a rung not passed, none in tolerance and none diverged. The
independent review read tests 1 and 5 also as differences of medians (+16.02 dB; drive -13.96 dB,
error +4.33 dB), and the verdict is the same.

![Test 1, pair by pair: each arm's error over `matrix`’s on the 36 linear runs, in dB. Circles the 6 x 6 frame, squares the 6 x 12; filled Own references, open Field. The bar is the median, the dashed line the test's +0.5 dB. Data: `data/test1_pairs.csv`, from the screen's runs table.](figures/fig2_test1.png){#fig-test1 fig-alt="Points for five arms. least_effort sits between about 12 and 18 dB, all above the line. The band transition sits at zero on the 6 x 6 frame and from about 0 to 20 dB on the 6 x 12, its median near zero. gradient sits between about 11 and 18 dB. paired sits between about 19 and 36 dB. The fixed-gain iteration in its published form sits between about -8 and -1 dB, all below the line." data="data/test1_pairs.csv"}

### 4.5 Why It Did Not Work

On 2026-12-06 the cause was diagnosed from the existing run files and offline NumPy. Nothing was run
again and no verdict was changed. Both terms are at work, and either alone fails test 1 at the
screen's settings. Each diagnosis script states expectations in its docstring. They are reported here
as part of the record, not as support for the findings, because their order is not clean: the author of the script that reads the run files had seen one
run's first play before writing its expectations, and that script was edited (a docstring correction)
after its output was written; the expectations for the drive penalty's floor were written after the
output of the fixed-point script, which already gave the fixed point, had been read; and file times
cannot confirm the order of any other script. Several missed. The drive rose on
487 of 631 play pairs (77 percent; 90 was expected). The runs sit 1.2 to 9.8 dB above the fixed point,
where 10 dB or more was expected. A step of 1.0 in place of 3.0 lowers the predicted error by 3 dB or
more in only 2 of 12 cases. And the fixed point was expected to sit under `matrix`’s 9.35 percent, so
that the drive penalty alone would not fail test 1; it sits at 12.4 to 66.0 percent, and the penalty
alone does fail, as below.

**The step sets what the screen read.** The first drive is the step from zero, and with the step at
3.0 the first play's worst control was at least 83.4 percent on every linear run, with medians of
88.2, 91.1 and 92.4 percent on the linear, realistic and strong tiers against `matrix`’s 20.6, 25.4 and
41.5. The error then fell slowly: on 591 of 631 linear play pairs, still falling at the last play on
36, 34 and 32 of 36 runs, by a median ratio over the last three plays of 0.988, 0.987 and 0.992. The
ladder's plateau rule moved it on regardless: 104 of its 144 plateau exits on the linear tier were
followed by a lower error.

A closed form of the law on the exact response of the six linear structures reproduces the recorded
error within 0.9 dB on all 36 linear runs, each at its own number of plays (@fig-least-effort a). In
that form, removing the drive penalty moves the predicted error by -0.19 to +0.01 dB: at the plays the
screen allowed, the penalty did not matter. The runs stopped 1.2 to 9.8 dB above the law's fixed point,
and on these structures it takes 126 to 178 plays, or more than 200, to come within 1 dB of it.

**The drive penalty sets a floor that fails on its own.** At a drive penalty of 0.01 the fixed point
is 12.4 to 66.0 percent worst control. Read against `matrix`’s recorded error, that gives a test 1
reading of +8.28 dB: the law would fail test 1 fully converged. At 0.003 the reading is +4.29 dB and
at 0.001, +0.06 dB (@fig-least-effort b). With no drive penalty the fixed point is exact, but at a step
of 3.0 no linear run comes under `matrix`’s error within 200 plays, and at 1.0, 3 of 36 do, after 105
to 109 plays; the ladder allows 40.

The tuning runs point the same way. Between the two tuning readings the step went from 1.0 to 3.0
with the drive penalty at 0.01 in both; the last play at -12 dB was higher at 3.0 on 7 of 8 reachable
tuning runs, by +0.88 to +2.55 dB, and -1.56 dB on the eighth. The identification level
changed between the two readings as well, so this is not a clean comparison.

![`least_effort` on the six linear structures, from the closed form. (a) Worst-control error at the screen's settings, at the plays the diagnosis sampled (1, 8, 16, 24, 40, 100 and 200; markers only, not joined, since the plays between were not computed): filled circles Own, open squares Field, with each structure's fixed point at the right (diamonds Own, triangles Field) and the recorded error of each run at its plays (crosses). (b) The test 1 reading at convergence for three drive penalties, and at the recorded plays with no penalty and at the screen's settings; the dashed line is +0.5 dB. Data: `data/least_effort_offline.csv` and `data/least_effort_test1_by_setting.csv`, from the diagnosis outputs.](figures/fig3_least_effort.png){#fig-least-effort fig-alt="Panel a: for each of twelve structure and reference pairs, markers at seven sampled plays falling from about 84 to 94 percent at play 1 down to about 15 to 72 percent at 200 plays on a log axis of plays, with a dotted line at 40 plays. The recorded errors cluster between about 41 and 78 percent at about 16 to 21 plays, in line with the sampled markers. Fixed points sit between about 12 and 66 percent. Panel b: five bars of the test 1 reading, +0.06, +4.29 and +8.28 dB for drive penalties 0.001, 0.003 and 0.01 at convergence, +15.02 dB with no penalty at the recorded plays and +15.11 dB at the screen's settings, against a dashed line at +0.5 dB." data="data/least_effort_offline.csv data/least_effort_test1_by_setting.csv"}

### 4.6 What This Rests On

The closed form uses the structure's exact small-signal response, with no identification error and
no trust mask; the continuous modal response in place of the testbed's triangle hold; and flat,
independent forcing as the testbed's problem maker documents its references. It was checked against
direct iteration of the update to 5.9e-16. It covers the linear tier only. The realistic and strong
tiers and test 5 were not computed offline; their run files show the same high start and slow fall.
How much the identification error adds is not separated. None of the other settings named here was
run in the loop: they are predictions of the closed form, which only new runs would confirm.

### 4.7 What Was Not Tried

Only the settings of the tuning round's second reading ran in the screen: drive penalty 0.01, step 3.0.
One noise sequence; screen seeds 0, 1 and 2 only; no held-back structure. The law was never built in
the engine.

### 4.8 What Survives

The trade it was built for is real: on the nonlinear Field cells it used 11.67 dB less drive than
`matrix` in the median. What failed is the price at these settings. The closed form says a much
smaller drive penalty (0.001) would about meet test 1's line at convergence (+0.06 dB against +0.5 dB),
and that convergence at the screen's step takes more plays than the ladder allows. A run at a smaller penalty and a step near
`matrix`’s, with more plays at the first rung, is the next experiment; it was not run.

## 5. The Band Transition

### 5.1 The Idea and Its Source

Below a chosen frequency every control is used, tall, by least squares; above it, a subset of
controls equal in number to the shakers is controlled, square, with a blend between. The version
screened is this effort's. It was screened as a parameter of `matrix`, at gain 0.25 and floor 0.01, with the transition at 500 Hz and
a one-octave blend (354 to 707 Hz). The six kept controls are chosen by `paired`’s rule, the largest
mean log magnitude of the response, not for conditioning. Each seed kept the same set on every tier:
controls 0, 3, 4, 5, 7, 11 at seed 0; 2, 4, 8, 9, 10, 11 at seed 1; 0, 2, 3, 4, 7, 8 at seed 2.

### 5.2 Why It Was Reasonable

A tall setup is worst conditioned at high frequency, where a few modes dominate and twelve controls
ask six shakers for more than they can give. Controlling six of them there trades coverage for a
square, invertible problem. It was recorded whatever it did and was never eligible for the build.

### 5.3 The Expectation

Recorded in the experiment log before the runs, by the log's own account: equal to `matrix` play for play on all 54 runs of the 6 x 6 frame, and worse
by more than 1 dB in error on at least two thirds of the 54 runs of the 6 x 12 frame (on the tuning
structures it was 5.2 to 13.7 dB worse on all 8 tall runs). Both were met: 54 of 54, and 48 of 54. The
review rechecked the second clause.

### 5.4 What Happened

It failed by test 4. In the realistic, transient, Own cell it ended on 4 of 6 structures against
`matrix`’s 6, and it was better in no cell. Test 1 read +0.03 dB, a pass, because half its pairs are
the square frame's, where it is `matrix` exactly (@fig-test1); test 2 read +0.00 dB. It ended in
tolerance on 13, 13 and 0 of 36 runs on the three tiers against `matrix`’s 25, 17 and 0, and diverged
on 6, 9 and 19 (@fig-outcomes).

### 5.5 Why It Did Not Work

Diagnosed on 2026-12-06 in the same way as Section 4.5, with nothing run again and no verdict
changed, and with the same caveat on the scripts' expectations: file times cannot confirm their
order (the script that reads the band transition's run files and its output carry the same time to
the second). Of those expectations, these
missed: the kept controls were expected within 1 dB of `matrix`’s and read +2.20 dB; the diverged
linear runs were expected to show a flat error with noise and instead grew steadily, by 7 to 10
percent a play (their last play stood 1.13 to 1.20 times the best, inside the stop rule's 1.5);
the extra error was expected to lie outside the kept set, which held in 5 of 6 cases (85.1 to 109.4
percent) but not on the seed 0 Field case (70.2 percent); and the kept response's weak lines were expected under the floor 5 times or more
as often as the full response's, which held in 1 of 3 structures.

**Where the loss is.** It is there from the first play: worse than `matrix` by more than 1 dB on 53 of
54 tall runs, median +6.76 dB. Its worst control lies outside the kept set on 53 of 54 runs. Where the
rest of the loss sits depends on the reference (@fig-band a). On Own references it is on the given-up
controls: per run, the median over those controls is +3.73 dB against `matrix` (over 1 dB on 18 of 27
runs), and over the kept controls -2.94 dB (8 of 27). On Field references every control loses: +12.83
dB on the given-up controls and +7.52 dB on the kept ones (over 1 dB on 27 and 23 of 27). The whole
run's worst-control error is +11.08 dB on Field (27 of 27 worse by more than 1 dB) and +2.27 dB on Own
(21 of 27).

A closed form on the three linear tall structures reproduces the band transition's recorded error
within 3 dB on 17 of 18 runs. It puts `matrix` below its own recorded error, by 3.14 to 6.34 dB on Own
references and 0.54 to 3.93 dB on Field; the cause of that gap (identification error, noise, or
`matrix` runs that stop just inside 10 percent) is not separated. In the closed form, the extra error
power is the band transition's predicted error power less `matrix`’s predicted error power, summed over
controls; 91 to 111 percent of it is on lines above 707 Hz, and the blend, where the two parts meet,
carries -1.3 to +6.5 percent, with no peak at the join. (A share over 100 percent means the band
transition is lower than `matrix` below the transition.) Both terms of that difference come from the
same model, but the `matrix` term is known to be low, so the share is a share of the closed form's
excess, not of the recorded one.

**Two mechanisms.** On Own references, which the shakers can reach, its fixed point meets the
reference exactly (0.00 percent), so in the closed form the loss is speed. The response weighted to the
kept controls has its smallest singular value under `matrix`’s band-wide Tikhonov floor on 47 to 58
percent of the lines above 707 Hz, against 0 to 16 percent for the full 12 controls, and those
directions close slowly. This article's independent review, with its own code, found the same: cutting
the floor tenfold in the closed form removes most of the band transition's Own error at the recorded
plays. On Field references the fixed point itself is wrong: 220 to 397 percent worst control, against
the reachable reference. The square solve drives the kept controls to the full reference, so each keeps
its own unreachable part as error, and the solve passes that part through their inverse onto every
control. The regularized first drive holds this off, and each play
moves the drive toward that point, so the error grows. On the linear structures at seeds 0 and 1 the
closed form predicts 51.7 to 58.1 and 79.7 to 95.5 percent over three plays; the recorded runs went from
53.7 to 61.4 and from 76.0 to 91.4 (@fig-band b). These are all 6 of its diverged ends on the linear
tier, each ended by the stall rule at -12 dB on its third play.

![The band transition on the 6 x 12 frame. (a) Per run, the median over controls of its error against `matrix`’s, for the kept and the given-up controls, by tier; filled circles Own, open triangles Field. On Own references the loss is on the given-up controls; on Field references the kept controls lose too. (b) The linear Field references at seeds 0 (circles) and 1 (squares): the closed form's error by play for the band transition (solid) and `matrix` (dotted, open markers), and the recorded runs on the level record (crosses), which ended at play 3. Data: `data/band_transition_runs.csv` and `data/band_transition_offline_plays.csv`, from the diagnosis outputs.](figures/fig4_band_transition.png){#fig-band fig-alt="Panel a: points for kept and given-up controls on three tiers. Field points sit above zero but for a few on the strong tier's kept controls, highest on the linear tier at up to about 23 dB. Own points on the kept controls sit below zero on the linear tier, down to about -14 dB, and near or below zero on the realistic tier; on the given-up controls they sit near or above zero. Panel b: for seed 1 the band transition's predicted error rises from about 80 to 126 percent over eight plays and for seed 0 from about 52 to 74; matrix's predicted error falls over the same plays, from about 19 to 8 percent for seed 1 and from about 31 to 16 for seed 0. The recorded crosses sit near the rising curves for the first three plays." data="data/band_transition_runs.csv data/band_transition_offline_plays.csv"}

### 5.6 What This Rests On and What Was Not Tried

The exact small-signal response, flat independent forcing, and the linear tier only for the offline
part; the realistic and strong tiers were not computed offline. The closed form's `matrix` sits 0.54 to
6.34 dB under `matrix`’s recorded error, for reasons not separated. Not separated, and not run: how much
a kept set chosen for conditioning, another transition frequency or a per-line floor would recover.
Only the screen's defaults ran; one noise sequence; seeds 0 to 2 only; it was never built in the
engine.

### 5.7 What Survives

On a square setup it is harmless (54 of 54 runs identical to `matrix`). On a tall setup the record
shows one specific defect: a square solve over controls chosen by magnitude cannot
handle a reference the shakers cannot fully reach. Whether a kept set chosen for conditioning, with
the reachable part removed before the square solve, would do better is open.

## 6. Two Built-In Baselines That Failed the Rule: `gradient` and `paired`

`gradient` and `paired` are built into Hertzforge's MIMO TWR module and are described there as
baselines [@twrprimer2026]: `gradient` the safe choice on a badly conditioned setup, `paired` the
template a contributor starts from. They were run in the screen as baselines and judged by the same
rule, and the record holds no decision that withdraws either from the product. Two cautions bound
everything in this section. The screen ran the testbed's restatement of each law at its defaults of
the time (gain 0.5 for both, `paired`’s floor 0.05), not the engine's build; by the series' first
agreement rule, a result in the testbed does not stand for a shipped law, whose results are taken
from the engine only. And these verdicts are the screen's scripts'; the review did not recompute them.

### 6.1 `gradient`

The drive moves along the conjugate transpose of the model times the error, scaled per line by the
largest singular value squared, and no inverse is formed. The update follows from the gradient
iteration of iterative learning control [@rogers2024], whose error evolution the source gives; the
update form was derived from it in this effort's derivations, and the per-line scaling is this
effort's own. The expectation: slow in weak
directions, ending on fewer runs than `matrix` in each tier (missed: on the strong tier both ended on
0, so not fewer; the review rechecked this clause), and over +3 dB in the linear median (met).

It failed tests 1 and 4. Test 1 read +14.76 dB, all 36 pairs over the line. In the three realistic Own
cells it ended on 0 runs against `matrix`’s 5, 4 and 6. It ended no run in tolerance on any tier; 101
of its 108 runs ended at a rung not passed and 7 diverged. Test 2 passed at -2.06 dB.

The reason given before the run, from the law's form, is its rate: on an exact model a direction
whose singular value is a tenth of the largest takes 459.4 plays to fall tenfold at gain 0.5, against
8.1 for `matrix` at its defaults, by this effort's derivations. That was not checked direction by direction in
the screen's runs. Not tried: any gain but 0.5, or the choices of the tuning round for this law, which
were not used because only `matrix`’s default was ruled on. One noise sequence; seeds 0 to 2. Its
engine version was not screened.

### 6.2 `paired`

Each drive is corrected from one control through that pair's own response only, with no cross
terms. The per-pair step is the one-by-one case of a regularized inverse published for multi-shaker
force estimation [@schultz2019]. The expectation: it fails where cross-coupling is strong and on the 6 x
12 frame; it ends on none of that frame's 54 runs (met, 0) and on no more 6 x 6 runs than `matrix`
(met, 0 against 20).

It failed tests 1 and 4. Test 1 read +28.05 dB. It diverged on all 108 runs, on every tier, the linear
included, so a structure that changes with level is not needed for it to fail. The default-guard set
had 2 envelope aborts, which the review rechecked; that both were `paired`’s runs is read from the
screen's outcomes table. Test 2 passed at +0.76 dB.

The law ignores coupling between drives by design. For a square two-by-two case with exact diagonals,
this effort's derivations show that it diverges at every gain whenever one minus the cross term has
a negative real part; at gain 0.5 and floor 0.05 the spectral radius is 1.0499 when the cross term
is 1.1. Whether the screen's structures sit in that case was not checked run by run. Not tried: any gain
but 0.5, any other pairing, or the tuning round's choices. One noise sequence; seeds 0 to 2. Its
engine version was not screened.

## 7. The Fixed-Gain Iteration in Its Published Form

The published form [@twrsurvey2026]: a first drive and each correction through a pseudo-inverse of the
identified response, scaled by a gain. Its sources do not print the settings the screen needed. As
this series' source notes record them, one waveform replication source gives the gain only as a
diagonal matrix of constants between 0 and 1, chosen in practice by trial and error, and another as a
safety factor matrix with no value; the pseudo-inverse leaves out singular values "close to zero" with
no threshold given. The screen ran the form at settings this effort chose: gain 0.5, inside the stated
range, and truncation of singular values under 1/1,000 of the largest, a threshold taken from a
multi-shaker force-estimation paper [@schultz2019]; no growth caps. Between the identified model's
grid lines the testbed interpolates; the sources state no interpolation, so that part is the testbed's
addition too. What follows is a result for the published form at these settings, not for the method
as its sources print it.

The expectation: it ends as diverged on at least 18 of 36 strong runs (met, 32; the review rechecked it), with exposure above `matrix`’s in the median (met,
+0.39 dB); and the diverged ends of the whole screen concentrate in it (missed: `paired` had 108,
this iteration 51).

It is the best arm in the screen on the linear tier: it ended all 36 linear runs in tolerance and read
-3.04 dB on test 1, every pair below the line. It failed by test 4: in the three realistic Own cells
it ended on 2, 2 and 3 runs against `matrix`’s 5, 4 and 6, and it was better in no cell. It ended 8
realistic runs and 0 strong in tolerance, and ended as diverged, by the screen's stop rule (two rises
in a row, or an error over 1.5 times the rung's best), on 19 and 32. With the exact small-signal model
on the strong tier it ended as diverged on 18 of 18.

It was not diagnosed run by run. The tuning round had found rising error on the strong tuning
structures too (Section 9). Only the settings above were screened: no lower gain, growth cap or other
truncation. One noise sequence; seeds 0 to 2. At these settings and with no protection, the form ended
most runs on structures that change with level as diverged, and was fast on structures that do not. A
possible cause is the form's known limit, a model whose phase is off by 90 degrees or more
[@twrsurvey2026]; this was not checked in these runs.

## 8. The Verdicts on the Fitted Step

The screen stepped its linear structures with the reference model's triangle hold; the engine plays a
linear structure's fitted modal filters. The screen's tests were therefore run again on a testbed that
steps linear structures the engine's way, in two parts.

**Test 1, the linear tier.** The screen's 360 linear runs were run again on the fitted step (36
preparation jobs and 360 runs, 0 failed), and test 1 was read again with the screen's own rule. Every
verdict was unchanged: `least_effort` +15.778 dB, `gradient` +15.170 dB, `paired` +28.131 dB, all fail;
the band transition +0.092 dB and the published form -2.748 dB, both pass. The band transition's linear
ends went from 13 to 15, and `matrix`’s from 25 to 24.

**Tests 2 to 5, the nonlinear tiers.** The fitted step changes only how the linear tier is stepped, so
the nonlinear runs that tests 2 to 5 read were expected to reproduce the screen's. That was checked
for the three candidates eligible for the build and `matrix`, on the same fitted-step testbed: their
nonlinear runs, 72 preparation jobs and 288 runs. All 288 gave the screen's readings to the last bit,
with 0 runs and 0 structure hashes different, and tests 2 to 5 came out identical to the screen's,
number for number, for all 3 candidates. For `least_effort`, test 5 read a drive of -11.666 dB and an
error of +4.013 dB, and test 2 -3.779 dB, as in the screen: it fails, and the other two eligible
candidates' passes stand. The verdict for the eligible candidates now rests on the fitted-step testbed.

**What was not run again.** The recorded arms (the band transition and the others), the baselines
(`gradient`, `paired` and the published form), the set with the exact small-signal model and the set
at the product's default guards were not run on the fitted step's nonlinear tiers. Their fails by test
4 in this article remain the screen's readings. By the reasoning above they would be expected to
reproduce too, but that was not checked.

## 9. Readings From Tuning That Missed an Expectation

Before the screen, the tuning round read each law on four strong and four realistic tuning
structures, seeds the screen never used, with one noise sequence. These readings are not law
rejections; they set defaults or warned of what the screen then found. Each is from the record's
table of readings that missed an expectation; "recorded before the run" is the record's own account.

| Reading | What was expected | What happened |
|---|---|---|
| The compiled restatement of the reference stepper | About 100 times its speed | 2 to 3 times; 1.0 to 1.4 s per 131,072-frame play |
| `matrix` at the product's first floor (0.05 of the band's largest singular value), linear, exact model | Converges | 53 to 33 percent in eight plays: the floor exceeded the smallest singular value on every line. The default was later set in tuning |
| The fixed-gain iteration in its published form (gain 0.5, truncation 1/1,000), strong tuning structures, small-signal model | Recorded before the run | Error rising at the -12 dB rung on all four (the record reads it as growth without bound) |
| Truncation at 100 or 1,000 for `matrix`, strong tuning structures | Recorded before the sweep | Ran away on one 6 x 6 structure; the only setting that ever completed the ladder on another |
| The small-signal model on the strong tier; retaking the model at each rung | A model at the rung's level would let the rung pass | The small-signal model was 109 to 238 percent off; a model at the rung still failed, and cost 8.4 plays a run |
| `paired` at gain 1; growth clamps as a lever | Recorded before the sweep | `paired` at gain 1 diverged (479 percent on the linear tier); the clamps changed a run by at most 0.5 points |
| A rung left when the error has stopped falling, as first defined | Lower rungs become a safe approach | A law whose error was growing also stopped falling: one run climbed to full level at 2,977 percent. The rule was corrected to tell a plateau from growth |
| The band transition as built, tall frames | Recorded before the run | Worse than `matrix` by 1.2 to 8.6 dB on all 8 tall runs |
| `least_effort` at its first defaults | Recorded before the run | Worse than `matrix` by 5.6 to 8.2 dB on 3 of 4 realistic reachable runs; drive 3.5 to 6.4 dB lower on tall shaped runs |
| A per-line Tikhonov floor as `matrix`’s default | Recorded before the runs | Worse on 10 of 12 nonlinear runs of the square frame, by 11.9 to 186.4 points; 12 runs diverged against 8; one run's drive 30.49 times the yardstick. The band-wide floor stayed the default |
| The product law check's first run of the built-ins | Requirements written before the run | `matrix` met 7 of 12 rows, `gradient` 1 of 12, `paired` 0 of 11. Most failures were the check's own (a first-drive bound, untrusted lines, two requirements written wrongly); `gradient`’s small first step and `paired`’s neglect of coupling were the laws' own |

Two of these anticipated the screen. The band transition and `least_effort` were already worse than
`matrix` on the tuning structures, and the screen confirmed both on new structures. The rule that
moves a run off a rung that has stopped falling, corrected here, is the rule that later moved
`least_effort` off rungs where its error was still falling slowly (Section 4.5).

## 10. Set Aside Without a Run

Not run, and not failures:

- **Correction during the play,** block by block within a play. It needs a loop during the play that
  the testbed did not have; it was not run.
- **Adaptive filters** (filtered-x and adaptive inverse control). First set aside on 2026-11-29 because
  no multi-shaker waveform evidence was found. That statement was withdrawn the same day: a real-time
  multi-channel filtered-x scheme on four electrodynamic shakers is published [@gao2023]. It stays
  out of the first screen for another reason: it also runs during the play.

## 11. What the Failures Have in Common

**They show on the linear structures.** `least_effort`, `gradient` and `paired` failed test 1 by 14 dB
or more, on structures that do not change with level and with a model close to exact. Only the
published form's and the band transition's failures needed the nonlinear tiers, and the band
transition's loss was already there on the linear 6 x 12 runs. For these three laws, then, the
nonlinear tiers were not needed to show the failure.

**A deliberate trade was priced before its benefit could show.** `least_effort` gives up error for
drive; the band transition gives up controls for conditioning. At the settings screened, both paid
more than the rule allowed: in error on every linear structure for the first; for the second, on the
tall frame's given-up controls on references the shakers can reach, and on every control on references
they cannot fully reach.

**A law that ignores coupling fails on a coupled structure.** `paired` ended every run as diverged
here, and in the MIMO Sine study it "completed 0 of 380 stepped sines" [@sinednw2026].

**The ladder's length matters as much as the law.** Forty plays bound every run. `least_effort` was
still converging when they ran out; the published form, at the settings screened, ended every linear
run in tolerance within them and ended most strong runs as diverged.

## 12. Limits

- **One screen, untuned.** 18 structures, 6 behind each cell, one run each, one noise sequence (seed
  11), screen seeds 0 to 2 only, no held-back structure. Every law ran at one setting fixed before the
  screen. A difference of one or two ends in a cell is within what another noise sequence could change.
- **The testbed, not the engine.** The screen ran the testbed's restatements. By the series' first
  agreement rule, a testbed result can back this article on laws that failed the screen, and does not
  stand for a shipped law; `gradient` and `paired` are shipped, and their engine versions were not
  screened.
- **Independent check of the verdicts.** Only `least_effort`’s verdict was recomputed by the
  independent review. The others are the screen's scripts', with the readings checked row by row and
  the named expectation clauses rechecked.
- **Diagnoses offline.** They rest on the exact small-signal response, the continuous modal
  response, flat independent forcing and the linear tier. This article's independent review
  re-derived their main numbers with its own code on the same exact model, which is a check of the
  arithmetic, not of the assumptions. The closed form's `matrix` sits 0.54 to 6.34 dB under `matrix`’s
  recorded error on the band transition's structures. The settings they predict for were not run.
- **Expectations.** The screen's expectations rest on the experiment log's own account of when they
  were written. Several of the diagnosis scripts' expectations missed, and the order of some was not
  clean (Sections 4.5 and 5.5).
- **The published form's settings.** Gain and truncation were this effort's choices, so Section 7
  bears on the published form at those settings only.
- **Test 3 could not fail.** The screen had no working cost test.
- **The fitted step.** Tests 2 to 5 were run again on it for the eligible candidates and `matrix`
  only, with identical results; the recorded arms', the baselines' and the two smaller sets' were not
  (Section 8).
- **Simulation only.** Nothing here was run on shakers.

**What would change these conclusions.** For `least_effort`, a run at a smaller drive penalty and a
step near `matrix`’s with more plays at the first rung. For the band transition, a kept set chosen for
conditioning and a reachable reference removed before the square solve. For the baselines, the
engine's own versions on the benchmark's study, which the laws' results article reports [@twrlaws2026].
For all, more noise sequences and held-back structures.

## Data Availability

The structures are those of the MIMO Random suite, version 0.2 [@obsdata2026]. Released with the
article, in `data/`, under CC BY 4.0: every number the text states, with where it was read from
(`numbers.csv`); each arm's test readings and verdict; how each arm's runs ended, by tier; the 36
linear pairs of every arm; the closed form's errors by play and its test 1 readings for
`least_effort`; and the band transition's per-control readings and closed-form errors by play. In
`code/`, under the MIT license: the scripts that wrote those files, draw the figures and check every
number in the text against them. The screen's tables, the diagnosis outputs of `least_effort` and of the band transition, and the
fitted step's reading of test 1 and its rerun of tests 2 to 5, which that code reads, are in the
benchmark's results record, DOI 10.5281/zenodo.25003872. The screen's run files, the testbed and the diagnosis
scripts are not released.

## Contribution Statement

Kevin Cross is the sole author. He set the goal of the screen and approved its plan, ruled on the
defaults it used, and decided that this article be written.

## How This Was Made

The research testbed, the screen's scripts, the diagnosis scripts, the text, the figures and the
code that draws them were written with Claude Code, an AI coding assistant running Anthropic's Claude
models, under Kevin Cross's direction: a lead session configured as `claude-fable-5-2`, the serving
model not checked, with building and review agents. The project keeps a log of who did each step,
written as each step happens. Its rows name the diagnosis of `least_effort` and the band transition,
and the rerun of the screen's tests 4 and 5 on the fitted step, as done by building agents; this
article's first draft and its revision as done by a drafting agent; and this article's independent
review, with its re-derivation of the diagnoses, as done by a separate reviewing agent that did not
write the draft; each at the Opus tier as configured. The log has no rows for the testbed's tuning
rounds, the screen or the independent review of the screen's verdicts. For the screen and its review, the experiment log says only that a building
session ran the screen and a separate reviewing session, which did not build the testbed or run the
screen, checked its verdicts; it does not name their models, so they are not named here. Rows added
now would be reconstructions, and the series' plan says the log cannot be rebuilt afterward, so none
is claimed. The
author is responsible for every word, number and line of code.

## Acknowledgments

The norm-optimal and gradient updates are those of iterative learning control, as reviewed by E.
Rogers, B. Chu, K. Moore, T. Oomen and Y. Tan [@rogers2024]. The one-by-one regularized inverse of
`paired` is the one-input case of R. A. Schultz's regularized inverse, and the truncation threshold of
the published form as screened is from the same paper [@schultz2019]. The filtered-x scheme on four
shakers is that of Gao, Ziegler, Hartlieb, Heinemann and Eberhard [@gao2023]. The structures, and the way a benchmark problem is made, run and
scored, come from the Open Benchmark Set [@obs2026] and its MIMO Random suite [@obsdata2026]. The
computations use NumPy [@harris2020] and the figures Matplotlib [@hunter2007].

## References

## Implemented In

None of the failed candidates was built in Hertzforge. `least_effort` and the band transition exist
only in the research testbed, in the frozen copy the screen ran; so do the testbed's
restatements of `gradient`, `paired` and the fixed-gain iteration. The shipped `gradient` and `paired`
are in Hertzforge, https://github.com/Hertzforge/Hertzforge, and are described with their
implementation in the primer on the laws [@twrprimer2026].
