---
# Filled in by the editors at publication.
id: "2026-021"
version: 1
date: "2026-12-09"
doi: "10.5281/zenodo.25003916"
doi_latest: "10.5281/zenodo.25003915"
note: First published.

# Filled in by the authors.
title: "The MIMO TWR Suite of the Open Benchmark Set: Waveform Replication Problems on the Random Suite's Structures"
type: Research Article
evidence: simulator
evidence_note: "A specification of a suite of simulated multi-shaker time waveform replication problems, with what its 380 study structures show before any law runs, and properties of the problems pooled over the five control laws built into the shipped Hertzforge MIMO TWR engine: 11,400 closed-loop runs of record on the study's structures and 6,900 on 230 held-back structures, judged by an independent audit; one sequence of measurement noise a problem and the engine's widened guards for those runs, with 720 runs at the engine's default guards on 24 of the structures and 360 with other noise sequences on 4 of them. No hardware tests."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: ["Conceptualization", "Methodology", "Software", "Validation", "Formal analysis", "Investigation", "Data curation", "Visualization", "Writing: original draft", "Writing: review and editing"]
implemented_in: ""
benchmarks: "Hertzforge Open Benchmark Set: MIMO TWR Suite, draft 0.1 (DOI 10.5281/zenodo.25003868), built on the MIMO Random Suite, version 0.2 (DOI 10.5281/zenodo.24310742): problems frame-12x3, frame-12x6, frame-24x12, frame-6x6 and frame-12x12, linear, realistic and strong, structures 0 to 9, 12 to 15, 17, 19 and 32 to 35; softening only and hardening only on frame-12x6 and frame-6x6, structures 0 to 9; record kinds stationary, level and transient; reference kinds Own and Field; held back: structures 110 to 117, 119 and 120 on every problem"
abstract: >
  The Open Benchmark Set gives control laws for multi-shaker vibration tests shared simulated
  problems, a fair run and a fixed scorecard. This article proposes its fourth suite, MIMO time
  waveform replication (TWR): 16 s records played on the MIMO Random suite's structures, 380 in
  all, each with three kinds of record (stationary, a changing level, transients on a background)
  and two kinds of reference, one the shakers can reach exactly and one forced from points the
  shakers do not drive, whose unreachable part is stored with the problem. Full level is sized so
  that a record moves each structure's modes as far as Random's full level does. Runs are scored
  under several readings against stated lines. Only the 5 percent line comes from the standard
  (MIL-STD-810H Method 525.2, paragraph 4.5.3); the 10 percent line is the engine's gate and the
  exposure and drive lines are the benchmark's own, since Method 527.2 Annex C applies 525.2's
  metrics to several exciters but leaves the tolerance not well quantified. Before any audit run, a
  fixed rule turned the study's 11,400 runs of record into claims, and an independent audit tested
  each on 230 held-back structures.
  This article's own claims are the 83 effects of the structure: every one says the
  level-dependent structures are harder, 82 hold on the held-back structures and 1 holds weaker.
  On the largest system the engine's result can depend on the machine's speed, because its law-call
  budget is wall-clock time: on one proof case, a run with the engine's own identification ended as
  a fault after three missed calls in a row. Everything here is simulation.
---

## Summary

A time waveform replication (TWR) test plays a recorded or synthesized time history so that the
accelerometers on a test article reproduce it, peak for peak and in time. With several shakers on
one article, each shaker moves every accelerometer, and a control law corrects every drive at once,
play after play, until the response matches. The Open Benchmark Set [@obs2026] lets such laws be
compared on shared simulated problems. Its MIMO Random suite is published [@obsdata2026], and its
Shock and Sine suites are proposed [@shocksuite2026; @sinesuite2026]. This article proposes the
fourth suite, MIMO TWR, at draft 0.1.

- **The same structures as Random.** Each waveform problem holds the Random problem's structure
  file byte for byte. A structure number means the same structure in all four suites (Section 2.1).
- **Three records, two references.** A stationary record, a record whose level changes in steps,
  and transients on a quiet background, each 16 s; each played as a reference the shakers can reach
  exactly (Own) and as one forced from the points the law cannot see (Field), whose unreachable
  part is stored (Sections 2.2 and 2.3).
- **Full level means the same thing.** At full level a record moves the structure's modes as far,
  on the median, as the Random problem's full level does (Section 2.4).
- **Stated lines, each with its source.** The scorer reads the error at the end against the
  engine's own 10 percent gate, with a 5 percent line beside it read from Method 525.2; how far the
  article was driven past its full-level reference against a 3 dB line; and the drive against a 6 dB
  headroom line. The 3 dB and 6 dB lines are the benchmark's own. No reading is the verdict (Section 3).
- **The study, the audit and the claims.** 11,400 runs of record on the shipped engine; a rule
  fixed in code made 5,155 claims; an independent audit on 230 held-back structures found 4,300
  hold, 732 hold weaker and 123 do not hold (Section 6).
- **What the problems show.** Each of the 83 claims about the structure says the level-dependent
  structures are harder; 82 hold and 1 holds weaker (Section 7.1). Pooled over the laws, 17.7
  percent of the runs end inside the 10 percent line, 29.9 percent on Own references and 5.5
  percent on Field (Section 7.2).
- **The machine matters on big structures.** The engine gives each law call 4 s of wall-clock
  time and ends a run as a law fault after 3 missed calls in a row. On one 12 x 24 proof case, the
  run with the engine's own identification ended that way after 3 plays; two runs given the exact
  small-signal model and no noise missed 3 calls each, not in a row, and ended after 30 and 32 plays
  (Section 7.3). No run of record missed a call.

## 1. Why a Waveform Suite

MIL-STD-810H Method 525.2 specifies time waveform replication for one exciter, and says so: "This
test Method discusses TWR from a single-exciter/single-axis (SESA) perspective. Multiple-exciter TWR
applications are addressed in Method 527.2" (525.2, paragraph 1.2.1) [@mil810h2022]. Method 527.2
Annex C, paragraph 3, says that "test tolerance specification is not well quantified" and that
"each of the metrics addressed in Method 525.2-Annex A for SESA TWR is also applicable to the MDOF
case, only the MDOF case will consist of an 'array' of reference channels and an 'array' of control
channels". The same paragraph adds that, for tolerance development, the tolerances "should not
exceed the tolerances provided in Methods 514.8, 516.8, and 519.8" for stationary random vibration
and mechanical shock, and that those for non-stationary data depend on the kind of non-stationarity. A survey in this journal
collects what is published on waveform replication with several shakers. In the sources it found
in open indexes, nothing treats many responses on one flexible structure with hard bounds on the
drives, and nothing tests the iteration between plays on a structure that changes with level
[@twrsurvey2026].

A waveform test asks something of a control law that random, shock and sine do not. The law must
reproduce a whole time history, not a spectrum or a tone, and it learns only between plays: each
play is the whole record, and the law corrects the next drive from what the last play missed. A
structure whose joints soften or stiffen with level responds differently at each level a test
climbs through, so a correction learned at a low level may be wrong at full level. And in service
the forcing often comes from where no shaker sits, so part of the measured response can never be
reached by any drive.

The suite is built on the Random suite's structures so that a law's results on one structure
differ only by the test. It adds no simulator, level rule or structure generator. Sections 2 and 3
say what it adds; Section 4 says how its two versions are checked against each other; Sections 5 to
7 say what the problems show.

## 2. The Problems

### 2.1 The Structures

The structures are the MIMO Random suite's, version 0.2, byte for byte [@obsdata2026]. Five
systems are used, written here as shakers x control gauges: 3 x 12, 6 x 12, 12 x 24, 6 x 6 and
12 x 12 (the problem names, such as frame-12x3, put the gauges first). Each system is a flexible
frame article (@fig-article) with 103 to 136 modes in the structures used. Each comes in three
tiers: linear, realistic (joints that soften and stiffen with level) and strong (the same, more so).
On the 6 x 12 and 6 x 6 systems, the realistic and strong tiers also come with softening only and
with hardening only, as in Random.

![The frame article of the Open Benchmark Set, reproduced from @obs2026: a flexible frame on shakers, with control gauges and held-out gauges.](figures/fig1_article.png){#fig-article fig-alt="A drawing of a flexible frame article standing on several shakers, with control accelerometers and held-out accelerometers marked at points on the frame." data="data/fig_article_parts.csv data/fig_article_rig.csv"}

The study uses the Random study's twenty seeds (0 to 9, 12 to 15, 17, 19 and 32 to 35) on all
five systems and three tiers, 300 structures, and the first ten seeds on the four single-effect
variants of the two six-shaker systems, 80 structures: 380 in all. The tuning seeds (30, 31, 40
and 41) are never scored.

### 2.2 The Records

Every record is 131,072 frames at 8,192 Hz, 16 s: 512 frames of rest, a section of 129,024 frames
(15.75 s) and 1,536 frames after it for the response to ring down. The band is 20 to 2,000 Hz. The
forcing on each channel is band-limited to the band, its mean removed, and shaped by 0.1 s cosine
ramps at both ends of the section (@fig-records). There are three kinds:

- **Stationary:** Gaussian random noise, independent per channel, flat in the band, at a steady
  level.
- **Changing level:** the same kind of noise under one slowly changing level common to every
  channel: eight equal stretches at 0, -3, -6, -9, -12, -3, -6 and -9 dB in a seeded order, joined
  in dB by 0.25 s raised cosines.
- **Transients:** a stationary background at -12 dB with eight transients on it at seeded times,
  at least 1 s apart. Each is a 40 ms Hann burst of Gaussian noise at four times the unit rms.

The forcing's seed is made from the structure's seed, the system, the record kind and the
reference kind, and not the tier, so the tiers of one system at one seed share one forcing.

![The level of the forcing over the record for the three kinds. A schematic, not a generated record: the level stretches are drawn in their listed order and the transients evenly spaced, while in a problem both are seeded. Shaded: the rest before the section and the ring-down after it.](figures/fig2_record_kinds.png){#fig-records fig-alt="Three stacked panels against time from 0 to 16 s. Stationary: a solid line rising from 0 to 1 at the start and falling to 0 at about 15.8 s. Changing level: a dashed staircase with eight steps labelled 0, -3, -6, -9, -12, -3, -6 and -9 dB, joined by smooth ramps. Transients: a dash-dot line at a low background with eight narrow spikes to 4, about 1.8 s apart." data="data/fig_record_kinds.csv"}

### 2.3 The References and What the Shakers Can Reach

A reference is the structure's response, as it is in service, to a stated forcing played from rest.
Each structure carries six: the three record kinds, each with two reference kinds.

- **Own:** the forcing is played on the structure's own shakers. The response at the controls is
  the reference, and at full level the forcing is the ideal drive. Every control can be reached
  exactly by some drive: that one.
- **Field:** the forcing is applied at the held-out gauges, the points the law never sees, by way
  of a derived structure with the same modes whose drive shapes are the output shapes there. The
  forcing comes from where the law cannot reach, so part of the reference is unreachable, as it
  often is in service.

For each reference the problem stores the part the shakers can reach: on each line of the band,
the reference projected onto what the shakers can produce at the controls, H H+ R, with H the
structure's exact small-signal response and H+ its Moore-Penrose inverse. The unreachable part is
the reference minus that, given per control in percent of the control's rms. A Field run is judged
against the reachable reference, so that a law is not scored on what no drive can reach; its error
against the full reference is reported beside it.

The engine refuses a reference that does not start and end at rest, and a response still rings at
the record's end. So every reference is brought to rest with the engine's own drive taper: a raised
cosine over the first 256 frames and over the last 768 frames.

### 2.4 Full Level

Full level is sized as in the Shock and Sine suites [@shocksuite2026; @sinesuite2026]. A play small
enough that the level rule does not act gives each mode's peak envelope per unit scale. The scale is
found by bisection so that, at full level, the median over the article's modes of the level rule's
change of frequency equals the median frequency change of the Random suite's full level on that
structure. A linear structure, which has no level rule, takes its realistic member's scale, and a
single-effect variant takes its two-effect member's. Structures that are compared are then
compared at one level.

### 2.5 The Ladder and the Guards

A run climbs the engine's MIMO TWR default ladder: rungs at -12, -9, -6, -3 and 0 dB, at most 8 plays
a rung, each play from rest.

- A lower rung is left when the worst control's error has settled (within 5 percent of the rung's
  best after at least two plays) or is still improving at the rung's eighth play, and only when the
  rung's best is at most 5 times the 10 percent gate, 50 percent. Otherwise the run ends at that
  rung, not passed.
- Full level is passed when every control's rms error about the mean is at most the gate.
- Two rises in a row of more than 5 percent, or an error over 1.5 times the rung's best, end the run
  as diverged.

The engine has two guard settings. Its defaults hold the drive under 10 V, its growth to 10 dB a
play and the first drive's predicted peak to twice the reference's, abort a play when one sample leaves
a band of half the target's peak, and have a divergence guard of 3 plays. The widened setting holds the
drive under 1000 V and its growth to 120 dB a play, allows a first-drive ratio of 10, aborts only after
64 samples in a row outside a band of the full peak, and has no divergence guard (the run file
records 1000 plays, more than a run can make). The drive ceilings are the suite format's; the run file
does not record them. The run files' engine settings record the other guards and five more settings
that differ, the same on every one of the 1,440 runs of the 720 pairs of Section 7.4: the
identification's largest drive (`max_drive_vrms`), 1.0 V rms at default and 0.01 V rms widened, and
four limits the run file names `unseen_share_alarm_pct`, `unseen_share_stop_pct`,
`unseen_peak_alarm_pct` and `unseen_peak_stop_pct`, at 5, 20, 10 and 25 percent at default and not
set widened. The runs of record use the widened
setting, so that the laws, not the guards, decide where a run ends. Runs at the default setting, made
after the audit on 24 of the structures, are described in Section 7.4.

Measurement noise of 1e-3 times the reference's rms over all controls is added, from one seed; runs
with three more seeds on 4 structures are described in Section 7.4.

### 2.6 The Drive Gain and the Ceiling

The scorer measures a run's voltages against a yardstick drive: the ideal drive for Own, and for
Field the small-signal least-squares drive H+ R, the smallest that reaches the reachable part. Each
problem's drive gain is set so that the yardstick drive peaks at 1 engine volt at full level. The
headroom line is 6 dB over that. It is a reading's line, not a guard: nothing stops a run on it.

### 2.7 What a Law Is Given

A law is given what the engine measures: the controls' responses with the measurement noise, its
own drives, the reference at the controls and the ladder. The held-out gauges, the reachable
reference and the yardstick drive are kept for scoring. A case file names every file by its
SHA-256 hash.

### 2.8 Checks at Generation

A problem is refused if its structure does not match its Random record, if any mode's highest
reachable frequency is over the Nyquist frequency, if the full-level forcing or the same forcing
6 dB higher plays to a response that is not finite, or if any reference does not start and end at
rest. A held-back structure is refused unless it is asked for as one.

## 3. Scoring

### 3.1 The Run and the Card

The engine writes a run file with every play: its rung, whether it was at full level, each
control's rms error, the drives' rms and peak, and the exposure. The scorer reads only the keys the
format marks as common to every producer, so it reads the engine's runs and the Python version's
alike, and writes one scorecard a run. No reading is the verdict, and no law is graded as a whole.

### 3.2 The Lines and the Clauses

The lines are the benchmark's choice. Method 525.2 gives figures for one exciter, and Method 527.2
Annex C applies its metrics to arrays of channels while saying the tolerance is "not well
quantified" [@mil810h2022]. The suite states where each line comes from:

- **Ends, 10 percent, with 5 percent beside it.** Each control's rms error about the mean, on the
  last full-level play; inside when every control is at most the line. The 10 percent line is the
  engine's own gate, not a figure of the standard. Only the 5 percent line is drawn from the
  standard: 525.2 paragraph 4.5.3 says additional analysis may be unnecessary when the error
  assessment "consistently displays less than, e.g., 5 percent time average rms error over blocks of
  reference/control data".
- **Exposure, 3 dB.** Section 3.3. The line is the benchmark's own; no clause gives it.
- **Drive, 6 dB headroom.** The largest drive peak over the yardstick's (Section 2.6). The line is
  the benchmark's own; no clause gives it.

Four readings need the full time history of the last play, which the engine's runner writes only
for a diagnostic subset; no run of the study wrote it, so these readings were not taken. Their
lines are read from 525.2 paragraph 4.2.2 c: the short-time rms within plus or minus 1 dB for a
non-stationary record (c(3)(a)), the normalized spectrum within plus or minus 3 dB (c(3)(b)), the
shock response spectrum within -6 and +3 dB at twelfth-octave resolution for a transient
(c(2)(a)), and the largest peaks within plus or minus 20 percent (c(2)(b)).

### 3.3 The Readings

From every run the scorer reads:

- **Ends:** inside or outside each line, as above.
- **Error:** the worst control's error on the last full-level play, in dB; for Field, against the
  reachable reference, with the error against the full reference beside it. A run that never played
  at full level has no such reading, so the card also carries the error at the top rung: the worst
  control's error on the last play at the highest rung the run reached. The `ends` reading uses the
  first; the claims rule's error, and every effect of the structure in Section 7.1, use the second.
- **Plays and completion:** the plays to the first full-level pass (40 when full level never
  passes), the top rung the run reached, and how and why it ended.
- **Exposure:** the largest short-time rms (1,024-frame windows, hop 512, only windows over 0.1 of
  the reference's rms) or peak, at any control or
  held-out gauge and on any play of the run, of the response as played at that play's rung, in dB over
  the full-level reference. A reading over 3 dB counts as over-test. It measures how far the article
  was driven past its full-level reference during the run. It does not measure how far a law
  over-tests at the level it plays, because a run that never leaves a lower rung is read at that rung:
  a run held at -12 dB reads about 12 dB below a run that reached full level with the same over-test
  relative to its own level. So the rung a run reached (the card's `completion.top_rung_db`) is part of
  what the reading reflects. Where a cell holds runs that ended on different rungs, its readings fall
  in groups set apart by about the rungs' spacing, and the cell's median lies in whichever group
  holds the middle structure. In the 12 x 12 cells of Section 6.4 the runs ended only at 0 or
  -12 dB, so there were two groups; across the runs of record, 423 ended at -9, -6 or -3 dB, so a
  cell can hold more than two. That median, and any statement drawn from it against the 3 dB line, depends on
  the share of structures that left the lower rungs as much as on the law, and a sample of ten
  structures can move it from one group to the other. So every exposure result in this article is
  given with the share of runs that reached 0 dB beside it, and the median exposure of each group:
  the runs that reached 0 dB, and those that ended below it on any rung. Runs that made no play carry
  no exposure and are counted apart. The groups are in `data/exposure_groups.csv`.
- **Drive:** the largest drive peak over the yardstick's, against the 6 dB line.
- **Reachable (Field):** the unreachable part per control, beside the judged error.

## 4. Two Versions

### 4.1 The Hertzforge Version

The Hertzforge version runs each case through the shipped Hertzforge MIMO TWR engine, its five
built-in laws, its identification, its guards and its simulated station, by a runner that reads the
case file and writes the run file. The laws are described, with their build, in the primer on
the laws [@twrprimer2026]. The engine identifies its own model of the structure with random noise, and gives each call to a law a budget of wall-clock time: 16 s for the call
that makes the first drive and 4 s for each one after it. A call that misses its budget is dropped
and the last drive is played again; after 3 missed calls in a row the engine ends the run as a law
fault. Before the first play the engine predicts from its model the response the first drive will
give, checks its peak against the first-drive limit (Section 2.5), and predicts which controls are
out of reach.

### 4.2 The Python Version

The Python version restates the engine's loop: the same step of each structure, the same rung rule,
the same envelope watch and first-drive check, and the five built-in laws, whose mathematics is held
to the engine's by its test vectors to 1e-12. It differs where the engine gives no setting to match:
the engine's own identification, its law-call time budget, its taper at the record's ends and two of
its station checks. Its purpose is to let a law that exists only in Python be run on the same cases.

### 4.3 How Far They Agree

The agreement's lines were fixed before any run: the same outcome class on at least 95 percent of
the cases, and a median absolute error difference of at most 0.5 dB. The set began with 60 cases,
which gave 57 of 60 (95.0 percent, exactly on the line) with a median of 0.261 dB. After that
result was read, the set was grown to 120 cases, every combination of law, record kind and
reference kind four times, each time on a different check structure.

On the 120 cases the first agreement failed on outcome: 94.17 percent (113 of 120), with the error inside its line at
0.318 dB. Its seven differences each fell on either side of a rule both versions apply. Two causes
lay under them: each version built its model from its own identification, and the Python version
stepped the linear tier with the reference model's own step while the engine's simulator plays the
structure's fitted modal filters. On the linear tier the error differed by 1.953 dB over 24 cases,
against 0.246 dB over the other 96. The second cause led to Amendment 1 (Section 6.1).

A second agreement, fixed before any run, used fresh structures at study seed 3 and gave the Python
version the engine's own model. It was read twice, and both readings pass its lines. The first
reading gave 119 of 120 cases (99.2 percent) with the same outcome class and a median error
difference of 0.001 dB; 110 pairs agreed on every reading and 109 on both the outcome and every
reading. Once that sample had been read, two more fixes were made to the Python version's loop
(when it counts a play as held by a guard, and its envelope watch; commits `ab7dfca` and `2b89db1`
of the benchmark repository), and its runs, not the engine's, were made again: 120 of 120 with the same outcome class, a
median error difference of 0.0005 dB, and 117 of the 120 agreeing on every reading. With each version's own
identification, as screened, 111 of 120 (92.5 percent) have the same class, a comparison that carries
no line. Its ten proof runs found two engine rules the Python version did not restate (how the engine
leaves a rung, and when it holds a control out of reach), and it now restates both. On the 12 x 24
proof structure the engine missed law calls over their budget, and one of its runs ended as a law
fault (Section 7.3).

The results of the five built-in laws are the engine's only. A Python result may back a claim only
about a law that exists only in Python.

## 5. What the Problems Show Before Any Law Runs

### 5.1 What the Shakers Cannot Reach

On the Field references, the unreachable part is a property of the problem: on every problem where
it was read, the five laws' cards give the same value. The card carries it only from a run that
reached full level, so it is read on 846 of the 1,140 Field problem-records (each problem with
each record kind), the ones on which at least one law reached 0 dB; the other 294 are not shown.

On the tall systems most of a Field reference is out of reach (@fig-unreachable): the median over
problems of each problem's median control is 62.40 percent of the control's rms on the 3 x 12 system,
37.84 percent on 6 x 12 and 32.47 percent on 12 x 24, and as much as 232.0 percent on one 3 x 12
control. On the square systems almost all of it can be reached: 0.16 percent on 6 x 6 and 0.11
percent on 12 x 12. Within a system, the realistic, strong and softening-only structures carry more unreachable part
than the linear tier, and the hardening-only structures about as much. The reachable part is computed
from the small-signal response, so any part of the full-level response that the small-signal response
cannot produce counts as out of reach.

These comparisons rest on a subset chosen by outcome: only the problem-records on which a law
reached full level carry the reading, and fewer of them do on the jointed tiers. On the strong tier
160 of 300 carry it. On 12 x 12, 58 of 180 do (37 linear, 18 realistic and 3 strong), so the 12 x 12
median is mostly the linear tier's.

![The unreachable part of each Field problem-record: the median over its controls, in percent of the control's rms, on a log scale; the black bar is the median for the tier. Only the 846 problem-records on which a run reached full level carry the reading.](figures/fig3_unreachable.png){#fig-unreachable fig-alt="A strip chart on a log scale from 0.01 to 500 percent, grouped by system. On 3 x 12 the three tiers sit between about 50 and 90 percent; on 6 x 12 and 12 x 24 the tiers and variants sit between about 20 and 60 percent. On 6 x 6 and 12 x 12 the linear tier and the hardening-only variants sit near 0.1 percent and the realistic and strong tiers and softening-only variants between about 0.3 and 2 percent." data="data/unreachable.csv"}

Over all systems, 261 of 300 linear Field problem-records, 228 of 300 realistic and 160 of 300
strong carry the reading. The square systems are nearly fully reachable, yet few of
their Field runs end inside the line (Section 7.2): what the shakers can reach and what a law
reaches are different questions.

## 6. The Study, the Held-Back Structures and the Claims

### 6.1 The Screen and the Study

The laws were tuned on the tuning structures and screened on a few study problems before the study,
as the laws' results article describes [@twrlaws2026]. The study runs the five built-in laws on every
problem: 380 structures, three record kinds, two reference kinds and five laws, 30 runs a
structure, 11,400 runs of record, all at the widened guards.

The batch ran 9 processes, half the machine's cores, from code frozen by its hash before the start.
During the study it was found that the linear tier's references had
been made with the reference model's step, while the engine's simulator plays a linear structure's
fitted modal filters; the two differ by a median of 4.2 to 5.0 percent over the band and by up to 16
to 19 percent near 2,000 Hz. Under Amendment 1, recorded before any audit run, the linear tier's
problems were made again with the simulator's own step and its 3,000 runs were run again. The runs of
record are the 8,400 jointed-tier runs of the study's batch and the 3,000 linear-tier runs of
Amendment 1; the first 3,000 linear runs are superseded and not used.

### 6.2 The Held-Back Structures

The audit runs the same problems on ten structures no study run has seen: seeds 110 to 117, 119 and
120. Seed 118 was dropped at generation, and seed 120 took its place. All 230
held-back structures were made and none was refused. The audit's 6,900 runs used the frozen runner and
Amendment 1's code, and no one read a card before the auditor. The auditor wrote its own code from
the rule's words, without reading or running the study's scripts or reading its tables, rebuilt the
claims from the study's cards and judged each on the held-back runs.

### 6.3 The Claims Rule

Before the audit ran, a rule fixed in code turned the study's readings into claims, following the
claims rule of the earlier suites [@sinesuite2026]. A claim is about one system, kind of structure,
record kind and reference kind. There are three kinds:

- **Law differences:** for two laws, the difference of a reading structure by structure; a claim is
  made where the median difference is beyond the reading's threshold (0.2 dB of error or exposure,
  5 percentage points of the share ending inside, 2 plays) and at least 12 of 20 structures differ
  beyond it on the median's side and at most 4 on the other (6 and 2 of 10 on the single-effect
  variants). These belong to the laws' results article.
- **Levels:** each law against each line, inside or outside on the median. Every level is a claim.
  These also belong to the laws' results article.
- **Effects of the structure:** realistic against linear, strong against realistic and strong
  against linear, on the same system, record kind and reference kind, pooled over the five laws.
  The units are the 100 (law, structure) pairs, and the test is that of the law differences.

The rule made 5,155 claims: 2,312 law differences, 2,760 levels and 83 effects. The 5,072 law
differences and levels belong to the laws' results article; the 83 effects are this article's. The
claims file is fixed by its SHA-256 hash (Data Availability). The rule compares the named kinds
only. Read variant against variant, it would give 13 more effect claims; they were not made, since
adding claims after the study and the audit were read would change the rule after the fact.

### 6.4 The Audit's Test

For each claim the auditor computes the same statistic on the held-back structures (50 pairs for an
effect). A claim holds if the audit's median has the claim's sign, is beyond the threshold and lies
inside the study's quartiles; it is weaker if it has the sign and is beyond the threshold but lies
outside the quartiles; it does not hold otherwise. A level holds if the audit's median is on the
claim's side of the line and inside the study's quartiles, is weaker if on its side but outside them,
and does not hold if on the other side.

On the held-back structures, 4,300 claims hold, 732 hold weaker and 123 do not hold (@fig-claims a).
Of the 83 effects, 82 hold (98.8 percent), 1 holds weaker and none fails to hold. Of the 2,760 levels,
2,300 hold, 381 hold weaker and 79 do not hold; of the 2,312 law differences, 1,918 hold, 350 hold
weaker and 44 do not hold.

Nine of the levels that do not hold are exposure levels on the 12 x 12 linear Field problems, three on
each record kind. An analysis of them, which checked their runs' scoring, found that they turned on
the share of structures whose runs left the first rung (11 to 13 of 20 reached 0 dB in the study, 4
of 10 in the audit), as Section 3.3 says the exposure reading can, and that none of these 9 was
scored wrongly (@tbl-exposure-levels). In each, the runs that reached 0 dB read above the 3 dB line
in both the study (medians 5.32 to 7.22 dB) and the audit (3.91 to 4.99 dB), and the runs held at
-12 dB read below it in both (-8.49 to -6.01 dB in the study, -8.53 to -6.93 dB in the audit); only
the share between the groups moved the median across the line.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Record | Law | Study: reached 0 dB | Study: median, 0 dB group | Study: median, below 0 dB | Held back: reached 0 dB | Held back: median, 0 dB group | Held back: median, below 0 dB |
|---|---|---|---|---|---|---|---|
| changing level | first | 12 of 20 | 5.54 | -8.49 | 4 of 10 | 4.54 | -8.51 |
| changing level | second | 12 of 20 | 5.32 | -8.49 | 4 of 10 | 4.44 | -8.53 |
| changing level | third | 12 of 20 | 5.43 | -8.49 | 4 of 10 | 4.54 | -8.51 |
| stationary | first | 13 of 20 | 5.46 | -8.43 | 4 of 10 | 4.01 | -8.46 |
| stationary | second | 13 of 20 | 5.47 | -8.43 | 4 of 10 | 3.91 | -8.47 |
| stationary | third | 13 of 20 | 5.46 | -8.43 | 4 of 10 | 4.01 | -8.46 |
| transient | first | 12 of 20 | 7.19 | -6.01 | 4 of 10 | 4.99 | -6.93 |
| transient | second | 12 of 20 | 6.73 | -6.01 | 4 of 10 | 4.85 | -6.95 |
| transient | third | 11 of 20 | 7.22 | -6.03 | 4 of 10 | 4.99 | -6.94 |

: The nine exposure levels on the 12 x 12 linear Field problems that do not hold, each about one of three laws, which this article does not name; the laws are in the same order for each record kind: the structures whose run reached 0 dB, and the median exposure, in dB over the full-level reference, of the runs that reached 0 dB and of those held at -12 dB. The line is 3 dB. {#tbl-exposure-levels}

```{=typst}
]
```

A follow-up classed every exposure and ends claim that does not hold, 95 in all,
with each run put in one of three groups: reached 0 dB, ended below 0 dB, or made no play. The
share of structures in each group accounts for 34 (33 on exposure, 1 on ends). In 58 the readings
differ between the study and the audit within a group: 56 within the runs that reached 0 dB, and 2
within the runs that ended below it, a group that pools several rungs. Three have another cause. The
follow-up did not check the scoring of the other 86, and no claim or verdict changes.

![(a) The audit's verdict on every claim, by kind: the share that hold (solid), hold weaker (hatched) and do not hold (cross-hatched) on the held-back structures; the text at right gives the number of claims and the weaker and does-not-hold shares, since the last segments are thin. (b) Each of the 83 effects of the structure: its median on the held-back structures against the study's median, with the study's quartiles as a bar; marker shape by comparison; filled markers are claims on the error at the top rung, hollow ones the 3 claims on exposure, whose shares of runs that reached 0 dB and group medians are in @tbl-exposure-effects; the dotted line is equality. The circled point is the one effect that holds weaker.](figures/fig4_claims.png){#fig-claims fig-alt="(a) Three horizontal bars of 100 percent each, with text at right. Effects of the structure: 83 claims, 98.8 percent hold, weaker 1.2 percent, does not hold 0.0 percent. Levels: 2,760 claims, 83.3 percent hold, weaker 13.8 percent, does not hold 2.9 percent. Law differences: 2,312 claims, 83.0 percent hold, weaker 15.1 percent, does not hold 1.9 percent. (b) A scatter from 0 to 16 dB on both axes, every point above zero. Filled realistic-against-linear squares sit between about 1 and 5 dB, filled strong-against-realistic diamonds between about 1 and 7 dB, filled strong-against-linear triangles between about 1 and 11 dB. Three hollow markers, the exposure claims, sit near 1 to 2.4 dB on both axes. Most points lie at or below the equality line. One filled triangle at 7.58 dB study and 2.86 dB held-back is circled." data="data/verdict_counts.csv data/effects.csv"}

## 7. What the Problems Show, Pooled Over the Laws

### 7.1 How Much Harder the Level-Dependent Structures Are

Every one of the 83 effect claims says the jointed kind is harder: 80 on the worst control's error
at the top rung the run reached (Section 3.3) and 3 on exposure. On the error, the claims cover every
system and both reference kinds:

- **Strong against linear:** 30 claims, study medians 3.75 to 10.78 dB higher (median of the claims
  7.42 dB); held-back medians 2.52 to 10.33 dB.
- **Strong against realistic:** 30 claims, 1.36 to 7.69 dB higher (median 4.03 dB); held-back 0.80
  to 7.05 dB.
- **Realistic against linear:** 20 claims, 1.29 to 4.90 dB higher (median 2.45 dB); held-back 0.72 to
  4.57 dB. The rule made none on 10 of the 30 cells, 9 of them on Own references, where the
  realistic tier's error did not separate from the linear tier's by its test.

On the held-back structures the effects are smaller, and systematically so: 68 of the 83 held-back
medians are under the study's (@fig-claims b), a split with a one-sided sign-test p of 1.6e-09 if
each were equally likely to fall either side, and the median ratio of the held-back median to the
study's is 0.80. This is a consistent shrinkage, not scatter; a likely cause is that a claim is made
only where the study's median is beyond the threshold, which favours cells whose study medians came
out high. The verdicts stand, since the audit's test asks for the sign, the threshold and the
study's quartiles, not the study's size.

The claim numbers used here are those of the claims file, released with each effect claim's cell,
reading and medians in `data/effects.csv`. The one weaker claim, T05077, is strong against linear on the 12 x 12 system, changing-level record,
Own reference. Its study median is 7.58 dB with quartiles 3.04 to 13.81 dB; its held-back median is
2.86 dB, the same sign and beyond the threshold, but under the study's lower quartile. It is reported
as weaker and is not a finding of this article.

The three exposure claims are all on the 12 x 24 system with Own references: strong against linear on
the changing-level record (T05125, study median 1.00 dB, held-back 0.96 dB), and strong against
realistic and against linear on the transient record (T05136, 1.42 and 1.46 dB; T05138, 1.64 and 2.40
dB). As Section 3.3 says, this reading measures how far the article was driven past its full-level
reference, and the rung each run reached is part of it, so @tbl-exposure-effects gives each kind's
share of runs that reached 0 dB and the median of each group. In the study, fewer runs on the strong
structures reached 0 dB (52 of 100) than on the kind they are compared with (60 of 100), so the share
that reached full level would pull the strong kind's reading down, not up. Within each group the strong
kind reads higher, in the study and on the held-back structures, with one exception: on the held-back
structures of T05136, the runs that ended below 0 dB read 1.51 dB on the strong kind against 2.85 dB on
the realistic. This is a description of the cells, not a claim of the rule.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Claim | Kind | Study: reached 0 dB | Study: median, 0 dB group | Study: median, below 0 dB | Held back: reached 0 dB | Held back: median, 0 dB group | Held back: median, below 0 dB |
|---|---|---|---|---|---|---|---|
| T05125 | strong | 52 of 100 | 2.54 | -6.89 | 27 of 50 | 2.78 | -2.99 |
| T05125 | linear | 60 of 100 | 1.33 | -8.68 | 30 of 50 | 1.28 | -8.48 |
| T05136 | strong | 52 of 100 | 5.43 | -2.41 | 25 of 50 | 5.15 | 1.51 |
| T05136 | realistic | 60 of 100 | 2.73 | -6.08 | 27 of 50 | 2.60 | 2.85 |
| T05138 | strong | 52 of 100 | 5.43 | -2.41 | 25 of 50 | 5.15 | 1.51 |
| T05138 | linear | 60 of 100 | 2.46 | -5.13 | 30 of 50 | 1.66 | -6.26 |

: The three exposure effect claims: for each kind of structure compared, the runs (law and structure pairs, all five laws) that reached 0 dB, and the median exposure, in dB over the full-level reference, of the runs that reached 0 dB and of those that ended below it on any rung. The rest made no play. T05136 and T05138 share their strong structures. {#tbl-exposure-effects}

```{=typst}
]
```

The rule made no effect claim on the share of runs ending inside the line or on the plays. On the
share ending inside, many pairs differ by nothing (Section 7.2).

### 7.2 How the Runs End

Pooled over the five laws, 2,016 of the 11,400 runs of record, 17.7 percent, end inside the 10 percent
line on the scorecard; 3.1 percent end inside 5 percent. This is the benchmark's judgment, and it is
a description, not a claim of the rule. Two of the five laws end no run inside the 10 percent line,
so these pooled shares describe the problems as these five laws meet them, not the problems alone.

- **By reference:** 29.9 percent of the Own runs (1,705 of 5,700) and 5.5 percent of the Field runs
  (311 of 5,700).
- **By tier, Own references:** 42.4 percent of the linear runs, 35.1 percent of the realistic and 7.2
  percent of the strong.
- **By tier, Field references:** 14.6 percent linear, 0.5 percent realistic and 0.3 percent strong.
- **The variants, like for like:** the variants exist only on the 6 x 12 and 6 x 6 systems at
  structures 0 to 9, so they are compared with the tiers on those systems and structures alone, 300
  runs a kind and reference (@fig-ends). There the hardening-only structures end inside about as
  often as the linear tier: 46.7 and 49.0 percent on Own against 46.3, and 10.3 and 15.3 percent on
  Field against 10.0. The softening-only structures end inside about as often as the two-effect tier
  of the same strength: 37.3 percent on Own against realistic's 37.0, and 11.7 against strong's 11.7;
  0.0 and 1.0 percent on Field against 0.0 and 0.7. The tier shares above pool all five systems and
  twenty structures, so they are not to be set beside the variants'.

On the 12 x 12 system no Field run ends inside the line (0.0 percent), although almost all of each
Field reference can be reached there (Section 5.1). Half the runs of record, 5,762 of 11,400 (50.5
percent), reached 0 dB at all.

![The share of the runs whose last full-level play ends inside the 10 percent line, by kind of structure, compared like for like: the 6 x 12 and 6 x 6 systems and structures 0 to 9 only, the systems and structures on which the variants exist, 300 runs a bar; solid bars on Own references, hatched bars on Field references, pooled over the five laws. A description, not a claim of the rule.](figures/fig5_ends.png){#fig-ends fig-alt="Bars in pairs for seven kinds of structure, Own solid and Field hatched, each bar 300 runs on the 6 x 12 and 6 x 6 systems, structures 0 to 9. Own: linear 46.3, realistic 37.0, strong 11.7, realistic soft only 37.3, realistic hard only 46.7, strong soft only 11.7, strong hard only 49.0 percent. Field: 10.0, 0.0, 0.7, 0.0, 10.3, 1.0 and 15.3 percent." data="data/ends_like_for_like.csv"}

The engine also classes each run by its own rules. Those classes are the engine's, not the
benchmark's, and they do not match the card's `ends` on 797 runs: 425 runs the engine classes as
completed are outside the card's 10 percent line, and 372 it classes as not passed are inside it.
This is by design. The card judges the last full-level play against the problem's reference (Own) or
the problem's reachable reference (Field). The engine judges a control it predicts is out of reach
against its own reachable reference, computed from its own identified model, with untrusted lines
left out. The engine classed 60 study runs as station faults, all on the three 12 x 24 structures of
seed 13, where one control had under 50 percent of its band lines trusted at identification and the
engine held the run. In the audit it classed 23 runs so: 20 such holds on the three 3 x 12 structures of
seed 120, and 3 plays on 6 x 12 hardening-only structures that the engine's watch cut short as late.
Those 3 are timing faults, and the cards do not say whether the machine's load caused them. These runs count as outside
on every level claim and on neither side of a law difference or effect.

### 7.3 The Machine and the Wall Clock

Every run of record ran on one 18-core arm64 desktop with 64 GiB of memory; the processor's model is
not recorded. Each batch ran 9 processes, half the cores, at
nice 10, with every numerical library held to one thread. Other sessions shared the machine. Before each
process started, the batch read the machine's total CPU use and waited while it was over 9 cores: 652
times in the study, 81 in Amendment 1 and 681 in the audit, with readings up to 15.30 cores in the study
and 15.42 in the audit. The study's batch ran 14 h 51 min over two starts, Amendment 1 2 h 10 min and
the audit 7 h 42 min, with no run failed.

The engine's law-call budget is wall-clock time: 4 s a call, 16 s for the first. In the runs of record
no call missed it (@fig-lawcalls). The study's 102,632 calls took at most 1.51 s, Amendment 1's 25,356
at most 1.47 s, and the audit's 78,470 at most 3.75 s, all on the 12 x 24 system, which is the largest.

The second agreement's proof case on a strong 12 x 24 structure (one law, stationary record, Own
reference) shows what happens when the budget is missed. Every run of the proof case was made with
no measurement noise, unlike the runs of record, and the engine ends a run as a law fault after 3 missed calls in a row, as in
the runs of record.

- **With the engine's own identification,** as in the runs of record, the engine ran the case once,
  in the proof batch. Its first call, which makes the first drive, took 4.30 s, inside its 16 s
  budget; the next two calls took 4.51 and 4.16 s and the one after them 4220.9 ms, each over its
  4 s budget. After 3 missed calls in a row the engine ended the run as a law fault, after 3 plays. The
  third missed call is in the engine's message on the card, not in the run's timing record.
- **With the exact small-signal model** given to it in place of its own identification, a setting
  no run of record used, the engine ran the case twice. In the proof batch it missed the budget on 3
  calls (4.34, 4.84 and 4.13 s), never 3 in a row, and ended after 30 plays, not passed. Run again on
  its own it missed it on 3 calls (4.47, 9.09 and 4.07 s) and ended after 32 plays, not passed.
- **The Python version,** given the same exact model and no budget, ended after 29 plays, its
  longest call 14.81 s.

A missed call replays the last drive, so the play count, and with it the run's result, depended on
how busy the machine was; and enough missed calls in a row end the run. This is a finding: on big
structures the engine's result can depend on the machine's speed. No run of record missed a call,
but a user who runs the 12 x 24 problems on a slower or busier machine may see different ends, or
runs that end as law faults.

![Each run's longest law call, by system, for the study's jointed tiers, Amendment 1's linear tier and the audit, on a log scale; the bar is the longest of each batch; the dashed line is the engine's 4 s budget. Beside 12 x 24, the proof case, run with no noise: the crosses are the calls over the budget in the two engine runs given the exact small-signal model (3 each, ended after 30 and 32 plays); the hollow circles are the 3 calls over the budget, in a row, of the engine run with its own identification, which ended as a law fault after 3 plays.](figures/fig6_law_calls.png){#fig-lawcalls fig-alt="A strip chart on a log scale from 0.03 to 15 s, grouped by system, with a dashed line at 4 s. Every run's longest call is under the line. On 3 x 12, 6 x 12, 6 x 6 and 12 x 12 the calls sit between about 0.05 and 1 s in the study and up to about 2.3 s in the audit. On 12 x 24 they sit between about 0.15 and 1.5 s in the study and up to 3.75 s in the audit. Beside 12 x 24, six crosses lie above the line, between about 4.1 and 9.1 s, and beside them three hollow circles lie just above the line, between about 4.2 and 4.5 s." data="data/runs.csv data/law_calls.csv data/proof_pair_24x12.csv"}

### 7.4 At the Engine's Defaults, and With Another Noise Sequence

Two more sets were run after the audit, with the runner of the runs of record. The default set is on
24 structures: the 6 x 12 and 6 x 6 systems, every tier, at the first two study structures (seeds 0
and 1) and the first two held-back structures (seeds 110 and 111). The repeat set is on 4 of them. The claims rule does not apply to them, so what follows
describes runs and is not a claim. An independent audit, writing its own code, read every card of
both sets and set each run beside its run of record. The 14 default runs whose only full-level play
was cut short by the envelope abort got their card after a fix to the scorer, and every other card's
readings were unchanged.

**The default guards.** The default set runs every job of those structures at the engine's default
guards (Section 2.5): 720 runs, 360 a side. Each case differs from its run of record only in the
guard setting, so each default run is paired with that run. Of the 720 pairs, 227 end in the same
outcome class (@tbl-defaults). Of the default runs, 243 end on the envelope abort, 211 of them at
-12 dB; 109 end as law faults, each with its first drive refused over the first-drive bound (42 runs
of record in these pairs end so); 7 end on the divergence stop; and 186
end on the ladder.

The other 175 end with the class `held` and 0 plays. Their run files record no engine outcome and no
guard, and the detail says that a control's reference is out of reach over its 10 percent gate. The
suite's format does not list this ending among the guards. All 175 are on Own references: 35
combinations of structure and record kind, each held on all 5 laws. Of their runs of record, 31
completed.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Ending | Linear: widened | Linear: default | Realistic: widened | Realistic: default | Strong: widened | Strong: default | All: widened | All: default |
|---|---|---|---|---|---|---|---|---|
| completed | 123 | 93 | 29 | 22 | 10 | 1 | 162 | 116 |
| not passed | 30 | 21 | 101 | 42 | 85 | 6 | 216 | 69 |
| rung not left | 40 | 0 | 51 | 1 | 83 | 0 | 174 | 1 |
| diverged | 33 | 0 | 41 | 7 | 43 | 0 | 117 | 7 |
| law fault, first-drive bound | 12 | 38 | 13 | 35 | 17 | 36 | 42 | 109 |
| tripped, envelope | 2 | 38 | 4 | 68 | 2 | 137 | 8 | 243 |
| tripped, alignment | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 |
| held | 0 | 50 | 0 | 65 | 0 | 60 | 0 | 175 |
| ends inside 10 percent | 79 | 67 | 44 | 22 | 16 | 1 | 139 | 90 |

: How the 720 pairs end, at the widened guards (the runs of record) and at the default guards, by tier, on the 6 x 12 and 6 x 6 systems, the study's and the held-back structures together, 240 pairs a tier, pooled over the five laws. The last row counts the runs whose card ends inside the 10 percent line. A description, not a claim of the rule. {#tbl-defaults}

```{=typst}
]
```

**Where the default runs end.** On the card, 90 of the 720 default runs end inside the 10 percent
line, against 139 of their runs of record: 54 against 83 on the study's structures and 36 against 56
on the held-back ones. By tier, 67 against 79 on the linear tier, 22 against 44 on the realistic and
1 against 16 on the strong. In 49 pairs only the run of record ends inside; at default, 35 of these
are held and 14 end on the envelope abort. In no pair does only the default run end inside. The
default run's top rung is lower than its run of record's in 340 pairs, the same in 380 and higher in
none. 206 default runs reached 0 dB, against 396 runs of record, and 284 completed no rung, against
42.

**Error and exposure, where both runs have them.** The error at the top rung and the exposure can be
compared only on the pairs with a reading on both sides: 194 of the 720 pairs for the error and 225
for the exposure. A default run that is held, faults on the first drive or trips before a play with
readings has neither, so these comparisons cover only the pairs with readings on both sides and say
nothing of the others. The exposure pairs outnumber the error pairs by 31: in each, the default run
ended on the envelope abort with an exposure but no error at the top rung. Of the 194, 189 differ by at most 0.2 dB. The 5 beyond it are all on the
study's realistic structures, 2 lower at default and 3 higher, and 192 of the 194 pairs reached the
same top rung. Of the 225 exposure pairs, 189 are within 0.2 dB, 34 lower at default and 2 higher.
On the strong tier, 24 pairs carry the exposure, and the default run reads a median 4.97 dB lower
(quartiles of the difference -7.02 and 0.00 dB). The 17 lower by more than 0.2 dB are all 6 x 12
Field runs that ended on the envelope abort at default, 12 of them on a lower top rung; the exposure
is read at the rung played (Section 3.3).

**Another noise sequence.** The repeat set runs every job of two structures a side three more times
at the widened guards, each run with a noise seed of its own: 6 x 6 realistic at seed 0 and 6 x 12
strong at seed 1 for the study, and the same at seeds 110 and 111 held back. With the run of record,
each of the 60 jobs a side has four runs. The set is 360 runs, and the two sets 1,080. The four runs
end in the same outcome class and on the same side of the 10 percent line in 57 of 60 study jobs and
59 of 60 held-back jobs. In the 4 that differ, the class changes, between diverged and tripped on
the envelope or between diverged and not passed; the ends and the plays scored do not, and every run
is outside the line with 40 plays scored.

A reading's span is its largest minus its smallest value over the four runs. It is counted on the 54
jobs a side whose runs all carry the reading; the other 6 a side end as law faults in all four runs.
The median span of the error at the top rung is 0.006 dB on the study's structures and 0.009 dB on
the held-back ones, and of the exposure 0.011 and 0.023 dB. The error spans more than 0.2 dB in 5
jobs a side, at most 6.00 and 6.66 dB, and the exposure in 7 and 6 jobs, at most 5.98 and 5.01 dB.
Of the 15 jobs over 0.2 dB on either reading, 14 are on the 6 x 6 realistic structures. The plays
scored span at most 1 play. The top rung moves in one job only, a 6 x 6 realistic Field job on the
stationary record in which two runs ended at -6 dB and two reached 0 dB, so its error span of 2.74 dB
compares two different rungs.

## 8. Limits

**Simulation only.** Every run is on a simulated structure through a level rule that a real joint only
approximates. The suite says how laws compare on these problems; it does not say how a law does on
hardware.

**One noise sequence and the widened guards for the runs of record.** Each problem's runs of record
have one sequence of measurement noise, the same for every law, and are at the widened guards. The
default and repeat sets (Section 7.4) cover only the 6 x 12 and 6 x 6 systems, 24 structures at the
default guards and 4 with three more noise sequences, and no claim rests on them. On those 4, the
outcome class changed with the noise sequence in 4 of 120 jobs, and a reading spanned more than 0.2
dB in 15. The claims are medians over 10 or 20 structures and 5 laws; a claim resting on runs that
end by a narrow margin could move.

**The engine's identification.** The Hertzforge version's results include the engine's own
identification, its coherence hold and its own judgment of what is out of reach. The 60 study runs it
held count against every law alike.

**The wall clock.** On the 12 x 24 system the result can depend on the machine, and missed law calls
can end a run as a law fault (Section 7.3). The runs of record missed no law call, on one machine
shared with other sessions; the proof case that missed them was run with no noise.

**The exposure reading.** It measures how far the article was driven past its full-level reference,
and so reflects the rung a run reached as well as any over-test at the level played (Section 3.3). A
cell's median exposure can move between the group of runs that reached full level and the group held
at a lower rung when the share between them changes; of the 95 exposure and ends claims that do not
hold, that share accounts for 34 (Section 6.4).

**The unreachable part, partly read.** It is read on 846 of the 1,140 Field problem-records, those on
which a law reached full level; the problem folders were removed after their runs, and the others were
not read.

**Readings not taken.** The short-time rms, spectrum, shock response and peak readings, and the readings
of the drive's shape and of the state as tested, need the record of the last play, which no study run
wrote. How far each structure's modes move as tested is therefore not reported.

**What the rule does not claim.** It makes no effect claim on the share ending inside or on the plays
(Section 7.1), and none comparing variant with variant (Section 6.3).

**Amendment 1.** The linear tier's first runs were made against references stepped differently from the
engine's simulator. They were superseded before any audit run, and the linear tier's runs of record are
those of Amendment 1, from a later suite commit (Implemented In).

## Data Availability

The suite, draft 0.1, is published as a data set, DOI 10.5281/zenodo.25003868, with the problem
maker, the case writer, the scorer, the claims rule, the Python version and the format document. The
data set holds each problem's small files, a SHA-256 list of every problem file and the steps to
remake the problems' bulk files, which a full remake of all 610 structures matched; the bulk files
themselves, about 213 GB, are not in it, since a Zenodo record holds at most 50 GB. The study's,
Amendment 1's and the audit's run records and scorecards with each batch's log (the study's with the
3,000 first linear runs that Amendment 1 superseded), the readings file, the claims file, the auditor's verdicts and its
readings of the audit runs, the second agreement's proof runs, and the run records, scorecards and
audit tables of the default-guard and repeat sets are published as a separate results record, DOI 10.5281/zenodo.25003872. The claims file's SHA-256 is
`b5281990dfd74c620dcf89ddfaf000ff7bae3be2609bdb7bf4153abbf4209909`, the readings file's
`f759a6a2a7ed491356ad5241de10c5d1bc2f874f753f5b8ebdfdb9be4a996e80` and the verdicts file's
`aa80f164f35d3b964410888474d0d2ac3f15634b72e1c733b2c5a4fb51680eca`. The structures are those of the
MIMO Random suite, version 0.2 [@obsdata2026]. The suite's scorecards are listed on the benchmark's
scorecards page, https://hertzforge.com/benchmarks/results/.

The data behind every figure and the code that draws it are with this article, in `data/` and `code/`.
Every number in the text is in `data/numbers.csv`, with its key and the file it is read from, and
`code/suite_results.py` writes it. Most are computed from what the results record releases: the
scorecards and run records, the batches' logs (their waits and times), the readings files, the claims
file, the auditor's verdicts, the proof runs and the sets' run records and audit tables, whose pairs
and repeats are also in `data/sets_pairs.csv` and `data/sets_repeats.csv`. The format document and
the runner's code are read from the public repositories. The rest (the machine, the frozen copies'
commits and hashes, the agreements' first readings and the follow-up's counts) are in
`data/facts.csv`, taken once from the project's working records; `data/README.md` lists them. The
code is under the MIT license; the data under CC BY 4.0.

## Contribution Statement

Kevin Cross is the sole author. He directed the design of the suite, its records, references and
readings, the choice of its lines, the two versions and their agreement,
the study, the claims rule and the audit, and their analysis.

## How This Was Made

The text, the figures, the code that draws them, and the suite's code, the engine's runner, the Python
version and the analysis scripts were written with Claude Code, an AI coding assistant running
Anthropic's Claude models, under Kevin Cross's direction: a lead session configured as
`claude-fable-5-2`, the serving model not checked, with building, review and audit agents on the
Opus tier; this draft was written by
an agent running Claude Opus 5.5. The independent audit was a separate agent given only its brief,
writing its own code, kept from the lead's scripts and the study's tables. The default-guard and repeat sets were
prepared by a building agent (`builder`, Opus tier as configured), and the lead checked and launched
them. The scorer fix and the sets' rescore were made by a building agent (`builder`, Opus tier as
configured; the serving model not checked). The independent audit of the sets was made by an auditing
agent (`reviewer`, Opus tier as configured; the serving model not checked), its own code, not the
lead's. The author is responsible
for every word, number and line of code.

## Acknowledgments

The 5 percent line and the readings not taken are drawn from MIL-STD-810H with Change 1, a standard
of the U.S. Department of Defense. The structures, the level rule and the way a benchmark problem is
made, run, scored and audited come from the Open Benchmark Set's program [@obs2026] and its MIMO
Random suite [@obsdata2026], and the full-level sizing and the claims rule from its Shock and Sine
suites [@shocksuite2026; @sinesuite2026]. The idea of a prediction before the run (Section 4.1) is
credited to the test prediction described in the user guide of Sandia National Laboratories'
Rattlesnake vibration controller [@rattlesnake], read from its documentation only.
The computations use NumPy [@harris2020] and the figures Matplotlib [@hunter2007].

## References

## Implemented In

The suite's code is in the Hertzforge Open Benchmark Set's repository, https://github.com/Hertzforge/benchmarks,
folder `twr/`, merged to its main branch at `a0d2f80`, with the claims rule's commits `700312e` and `97d7a4b`
merged at `b4f7914`, and released as the tag `twr-v0.1-draft` at commit `b4f7914`. The study's
jointed-tier runs ran from that repository's commit `72b887a3cc19a79a61aed3e5340b29f13641fe17`, whose
batch code SHA-256, recorded in every run's batch file, is
`73465c0926117b7cca8e3c41178971cdd32601bcd1ffd0723bdcf720df304278`; Amendment 1 ran from
commit `bb199c00eac40693d51e11b41908c16eee2202e2`, whose batch code SHA-256,
`ff31b211dc8c1f8f81ab52be46c15667b285423bfd715a72eb9fc153586607a9`, every audit run also records. The claims rule is
`twr/make_claims.py` at commit `700312e`, SHA-256
`8c7aa6f91ff40627a578af4f89eb94b8bfb39025b94f3000912001254903e06b`. The Hertzforge version's runner was
built from the Hertzforge repository's commit `6eea718640db86ab35b098a33c97518d41a16cf8`, an ancestor of
its main branch, as the program whose SHA-256, recorded in every run file, is
`bd9bc7feed5aae8ff289642e787f1a9a2309c07969fe188944c91190f45e747c`. Main is not shown to reproduce the
runs of record. From `6eea7186` to main at `5f78e193`, over the runner and every local crate it is built
from, 56 files changed. The MIMO TWR law crates, which hold the five laws and their mathematics, did
not change. The runner itself, the MIMO TWR controller crate and crates it builds on did change. Among
these are the single-output waveform engine, where commit `f31cc3b7` changed the inverse (exact down
to the gain floor in place of a regularized one) and commit `8e94196f` changed the identification (the
gain by the H1 estimate), and the sine and shock crates. Whether those changes reach a MIMO TWR run
was not traced. To reproduce the runs, build the runner from `6eea7186`. The structures, the reference model and the level rule are those of the MIMO
Random suite, version 0.2 [@obsdata2026]. The control laws are described, with their implementation in
Hertzforge, in the primer on the laws [@twrprimer2026].
