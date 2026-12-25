---
# Filled in by the editors at publication.
id: "2026-027"
version: 1
date: "2026-12-24"
doi: "10.5281/zenodo.25618634"
doi_latest: "10.5281/zenodo.25618633"
note: First published.

# Filled in by the authors.
title: "Limits and Envelopes on a Multi-Shaker Reference Matrix: What Averaging, Rebuilding and Dominating Each Cover. A Simulation Study"
type: Research Article
evidence: simulator
evidence_note: "Everything reported is simulated. Open-loop simulation on linear models: a box-and-component model and a benchmark frame, with fleets whose spread was assumed. No control loop was closed and no hardware test was made."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: ["Conceptualization", "Methodology", "Software", "Validation", "Formal analysis", "Investigation", "Data curation", "Visualization", "Writing: original draft", "Writing: review and editing"]
implemented_in: "Hertzforge's Specify package, in development and not yet public when this version was published (https://github.com/Hertzforge/Hertzforge). A later version of this article will name the release that carries it."
benchmarks: "Hertzforge Open Benchmark Set: MIMO Random Suite, version 0.2 (DOI 10.5281/zenodo.24310742), structures frame-6x6 and frame-12x6-realistic, linear."
abstract: >
  The reference for a multi-shaker random vibration test is a matrix at every frequency: a level for
  each control channel, and a coherence and a phase for each pair. When it is built from several
  flights or several units, a statistical limit is well defined for a level but not for a coherence
  or a phase, and "95/50" on the matrix can mean several things. This article tests, in open-loop
  simulation on two families of linear models with assumed fleets and no hardware, what a limit on
  coherence and phase can mean and what several ways of building the matrix cover. A one-sided limit
  on one coherence has no safe side. A two-sided interval on the log-odds of coherence reached its
  nominal mean coverage from 2 to 30 flights, pair by pair and line by line, but intervals on the
  pairs do not make a valid matrix. For the matrix, coverage of each channel, of each linear
  response and of whole flights are different claims. The records' average plus 3 dB was not a 95/50
  limit. A limit rebuild, which puts each channel at its own limit and keeps the averaged coherence
  and phase, held close to 95/50 line by line at responses it was not given, in fleets that varied mostly in overall level.
  Over the whole band it stood 0.2 to 4.2 dB high at the median (exploratory). In an exploratory check with
  12 controls and the fleet known exactly, it covered every linear response at once, at a given
  frequency line, in only 10 to 19 percent of flights. A matrix sized to dominate a flight's matrix line by line was built at a price that grew
  with the number of controls, to 10.4 to 11.3 dB at 12 controls from ten records.
---

## Summary

A random vibration test with several shakers is controlled to a **reference matrix**. At every
frequency line it holds the level at each control channel and, for each pair of channels, how
strongly the two motions are related (coherence) and how far one lags the other (phase). This
article asks what may be claimed for such a matrix when it is built from several flights, or from
several units of a fleet. Everything reported is simulated, open loop, on models. Nothing was tested
on hardware, and the spread between units and flights was assumed.

What held in simulation:

- **A coherence can be given a two-sided interval.** Computed on the log-odds of coherence from each
  pair's own flights, a 90/50 interval reached its nominal mean coverage from 2 to 30 flights on two
  model families. It applies to one pair at one frequency line.
- **The limit rebuild held close to its claim at single responses.** It puts each channel at its
  95/50 limit and keeps the averaged coherence and phase. At 50 responses it was not given, the 95th
  percentile was reached with a mean confidence of 47 to 58 percent line by line, against a claim of
  50 percent. Over the whole band the figure was 57 to 99 percent (exploratory), because the rebuild
  stood 0.2 to 4.2 dB high there at the median. These fleets varied mostly in overall level, the
  case the rebuild handles exactly.
- **A matrix can be sized to cover whole flights, one frequency line at a time.** With each record
  from a different unit, it covered 95 percent of flights at a line in 44 to 88 percent of cases (one trial at one line), against a claim of 50; it was below 50 in 7 of 96 combinations, all with 30 records. At six controls and ten records it stood 3.7 to 6.3 dB high at a typical
  single response. The price grows with the number of controls. With eight records from two units
  the claim failed.

What did not hold:

- **A one-sided limit on coherence.** Raising one pair's coherence raises the response at some
  places and lowers it at others.
- **The inverse hyperbolic tangent scale.** The usual transform for the error of one coherence
  estimate does not make the scatter between flights normal.
- **Removing estimation error first.** It did not improve the intervals at 20 to 300 averages.
- **The average plus 3 dB as a 95/50 limit.** Its confidence was 8 to 36 percent line by line and 5 to 47 percent over the whole band (exploratory; 3 to 43 percent on the stresses alone). The
  standard's procedure, which also raises the levels before it adds 3 dB, was not scored and states
  no coverage.
- **The rebuild as a cover for whole flights.** With the fleet known exactly and 12 controls, it
  covered every linear response at once in 10 to 19 percent of flights, counted one frequency line
  at a time (exploratory). Covering a flight at every line at once was not scored.
- **A response-set envelope as a better buy.** The rebuild raised to the same price did better in
  all 28 comparisons.
- **Few units standing in for many, and an envelope standing in for the right boundary.** Neither
  was supported.

## 1. The Question

### 1.1 What a Reference Matrix Holds

The reference for a random test on several shakers is the **spectral density matrix**. Its diagonal
entries are the **autospectra**, the acceleration spectral density at each control channel. Each
entry off the diagonal, a **cross term**, is a complex number belonging to one pair of channels. Two
quantities describe it. **Coherence**, here always the squared or ordinary coherence, is the squared
magnitude of the cross term divided by the product of the two autospectra. It runs from 0, no linear
relation, to 1. **Phase** is the angle of the cross term.

A set of levels, coherences and phases is possible only if the matrix is **positive semi-definite**:
no combination of the control channels may have negative power. A matrix that meets the condition is
called valid below.

Cross terms matter because the motion away from the controls depends on them. If two mounts of a
test article move together, the article translates. If they move against each other at the same
levels, it rocks. The levels are identical in the two cases and the stresses inside the article are
not.

A single-axis specification is often a **tolerance limit**. A P95/50 limit is a level that stands
above 95 percent of the population with 50 percent confidence, computed as the mean of the levels in
decibels plus a factor times their standard deviation. The factor is 1.94 for three records, 1.70
for ten and 1.64 for an unlimited number [NASA7005, Table 6.1]. Such a limit does not promise that
few flights will exceed it when the records are few: a P95/50 limit from three samples is exceeded
by 11.8 percent of single future flights [Edwards2014]. The words **coverage** (the 95 percent) and
**confidence** (the 50 percent) are used in this sense throughout. When the same words are applied
to a matrix, it is not obvious what they refer to.

### 1.2 The Standard's Procedure

Method 527.2 of MIL-STD-810H gives a worked route from field records to a multi-shaker specification
in its Annex E [MIL810H, Method 527.2]. The companion survey describes its steps [Cross-Survey,
Section 11]. The annex prints two methods. Method II averages the Cholesky factors of the matrices,
triangular matrices that act as their square roots, and is not studied here. In outline, Method I
averages the matrices of the runs, complex cross terms included, and shrinks the cross terms where
the average is not valid (Step 7); the levels are raised to the largest root-mean-square level any
run showed, with the test time shortened to match (Step 8); the channels are brought to one common
test time (Step 9); and 3 dB is added by default for what the records do not cover (Step 10). The
annex warns that taking the envelope of matrices "is highly likely to yield a non-positive definite
result" (Step 6) [MIL810H, Method 527.2]. The survey found no other worked procedure of this kind in
a standard, and this article takes it as its starting point.

It is thin in places, and the annex itself calls its versions "candidate" methodologies. Three of
the gaps bear on this article. First, it states no statistical coverage: the example is one vehicle
with eight runs and the reference is a mean. Second, it gives no limit on coherence or phase from
one record to the next. Third, Steps 8 and 10 say different things about cross terms. Step 8 raises
the autospectra "while not modifying the cross-spectral density terms". Step 10 raises them "while
keeping the phase and ordinary coherence the same" [MIL810H, Method 527.2]. Raising two autospectra
by 3 dB with the cross term untouched cuts their coherence to a quarter, by this article's
arithmetic.

The standard also offers tolerances, as "a reasonable starting point": plus or minus 0.1 on
coherence where the reference is at least 0.5, and, over the same range of coherence, plus or minus
10 degrees on phase, widened to 40 degrees where the reference phase changes quickly with frequency
[MIL810H, Method 527.2]. Below a reference coherence of 0.5 any phase is accepted. The tolerances
say how closely a test should follow its reference. They are not statements about how much flights
differ.

### 1.3 The Practice Adopted

Two choices are fixed in what follows.

**When a level is raised, the whole matrix is scaled.** If S is the matrix and D is a diagonal
matrix of amplitude factors, one per channel, the new matrix is

$$S_{\text{new}} = D\,S\,D.$$

Each autospectrum is multiplied by the square of its factor, and each cross term by the product of
the two factors of its pair. Coherence and phase do not change, and a valid matrix stays valid. This
is the operation of Step 10, applied here to every change of level, Step 8 included.

**Annex E is the starting point.** It is followed where it is clear and filled in where it is not,
and what is added is labeled as an addition. In the pre-release
working state of the package that the studies used, the annex procedure was the default way of
deriving a reference matrix from records, and every change of level was made with the scaling above.

The addition examined here is the **limit rebuild**. Let C be the averaged matrix divided through by
its own levels, so that it holds only the averaged coherence and phase, and let D hold the square
root of each channel's tolerance limit. The rebuilt matrix is

$$G = D\,C\,D.$$

It has the diagonal of a set of ordinary tolerance limits and the cross terms of the average. It is
valid whenever C is. The pre-release working state of the package offered it as the
project's own proposal and not as standard practice, and stated that it said nothing about the
spread of coherence and phase between records. Its defaults were a normal tolerance limit on the
levels in decibels, at 95 percent coverage and 50 percent confidence, and the handling of low
coherence described in Section 6.

### 1.4 What Is Published

No tolerance limit on coherence or phase across flights or units, and no envelope of a spectral
density matrix with a stated coverage in vibration practice, was found in the searches recorded. The
nearest work found is this.

- Krafty and co-authors model how spectral matrices vary among the members of a group, on medical
  records [Krafty2017].
- Watts, Thompson and Harvey put confidence intervals on limits for the levels of several axes and
  do not treat coherence or phase [Watts2024]. Hargreaves and Underwood give confidence limits for a
  measured coherence in acoustic testing [Hargreaves2024].
- The error of a single coherence estimate has been worked out for decades [EnochsonGoodman1965,
  Nuttall1980].
- Smallwood found the phases that need the least or the most drive for given levels [Smallwood2007],
  later noted that the result "was not always positive definite", and asked "How do you envelope
  phase?" [Smallwood2013]. Schultz and Nelson studied how to set the cross terms again after only
  the levels of a specification were changed [SchultzNelson2022].
- Cap, Tipton and Smallwood enveloped a six-axis matrix by judgment and gave the scaling that keeps
  coherence and phase [Cap2010]. Behling and co-authors scale a laboratory matrix to be conservative
  over an ensemble of flights, with no coverage stated [Behling2027].
- In mathematics, a general inequality says what multiple of a mean matrix dominates a new random
  matrix with a stated probability [AhlswedeWinter2002, as given in Malekian2024]. An algorithm
  exists for minimal upper bounds of a set of matrices [Humeniuk2026]. Campi and Garatti give the
  number of random samples that is enough for a convex problem to hold, at a stated confidence, for
  a stated share of new samples [CampiGaratti2008].

## 2. Models, Fleets and Scores

Two studies are reported. The first concerns the coherence and phase of one pair (Section 3), the
second the whole matrix (Section 4). Hypotheses and the conditions that would refute them were
written before the scored runs. Parts of both studies were afterwards checked with separately written code: the coverage of the log-odds interval, the derivations, and the shares of whole flights covered by the rebuild. The second study's scored runs at six controls were repeated with the original code. All models are linear and all flights are stationary and Gaussian.

### 2.1 Two Model Families

**The box.** A plate model of the Box and Removable Component (BARC), a published test structure for
studies of boundary conditions [BARC, Rohe2019]. In the first study it has 29 modes to 4,000 Hz, 1
percent damping, twelve corner forces and six response channels. In the second, the field structure
is the component bolted to its box with twelve forces at the box's corners, and the laboratory
structure is the component alone, free, on up to six shakers.

**The frame.** Two structures from the frame family of the Open Benchmark Set [obs2026,
obsdata2026], with 125 modes and six drives. The first study uses one structure with six controls
and one with twelve, of which six channels were used. They are labeled 6 controls and 12 controls
below. The second study uses the twelve-control structure: the field is the article on its host with
eight sources, the laboratory the article alone, suspended, on up to six shakers.

The two frame structures belong to one family, so results are described as holding on two model
families and not on three models.

### 2.2 Assumed Fleets

A **unit** is one built article. A **flight** is one exposure of one unit. @tbl-fleets gives what was
varied. All of it was assumed. No public set of repeated multi-channel records was used to set these
numbers. In the author's experience, how far coherence and phase move depends on the flight. Flying every profile in
testing is prohibitively expensive, so a subset is usually chosen to span the possible flight profiles in terms
of how much the structural excitation varies, and the remaining profiles are simulated. Two flights of the same profile are mostly the same, with slight differences from the conditions of the day,
such as air density, temperature and humidity, and from unit-to-unit variability. Flights of the same
profile usually agree within a few dB. For a whole system each profile is usually treated on its own;
for components, the profiles are often combined, enveloped, and a margin added.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Item | First study | Second study |
|:-----|:---------|:-----------|
| Unit to unit | natural frequency 2 %, damping 25 % | box: frequency 2 %, damping 0.3 on the natural log, mode shapes mixed by 0.03; frame: the benchmark's own spread |
| Flight to flight | overall level 2 dB, each force 1.5 dB, share of force from a common source, its arrival times | overall level 2 dB, each source 2 dB, coherence and timing between sources |
| Averages per record | 20, 75 and 300 | 100 |
| Flights or records used | 2 to 30 | 3, 5, 10 and 30, each from a different unit |
| Judged on | 4,000 other flights | 2,400 (box) and 1,600 (frame) other flights |
| Frequency lines | 181, from 100 to 1,900 Hz | 80, from 100 to 1,900 Hz |

: What was varied in the simulated fleets. The box was also run at half and at double these spreads in the first study. {#tbl-fleets}

```{=typst}
]
```

The first study drew 200 sets of flights for each count. The second made 200 trials for each
combination of controls and records, on two separately drawn fleets for each structure. One of its
candidates, the least-trace matrix, had 100 trials on 20 lines. In the trials, the share of flights
that a matrix dominates was counted for every candidate on 10 lines, 200 later flights and 100
trials. The shares with the whole fleet known (Section 4.5) use all 80 lines and all the later
flights. In the second study the trials were cut to 100 after a short check run and restored to 200
after the 100-trial answers had been read; the hypotheses and their limits did not change.

### 2.3 What Was Scored

The project ruled on 23 December 2026 that studies of this kind are judged by a whole-band stress
score, with third octaves beside it. Both studies ran before that ruling, and neither recorded
third-octave results.

- The first study scores an interval, pair by pair and line by line. Its **content** is the share of
  later flights that fall inside. Its **interval score** adds the interval's width to a penalty for
  each miss, 20 times the distance missed; lower is better. Neither a whole-band nor a third-octave
  score applies to it. Neighboring lines and pairs move together, so a percentage of entries rests
  on far fewer independent entries than were counted.
- The second study scores the response at 50 places the methods were not given, 20 accelerations and
  30 stresses. They are called **held-out responses**. **Confidence** is the share of trials in
  which the test's response reached the fleet's own 95th percentile, averaged over responses. The
  claim under test is 50 percent. It was recorded **line by line** and **over the whole band**,
  where the mean square summed over the lines is compared with its own 95th percentile. The
  hypotheses were written on, and are judged on, the line-by-line score.

Every figure and number for the second study says which of the two it uses. The whole-band
confidences are exploratory: the study recorded them and judged no hypothesis on them. They pool
accelerations and stresses, while the ruling names stress, so Section 4.4 also gives the stresses
alone. They are to be read with the margin in decibels given there.

## 3. A Limit on Coherence or Phase

### 3.1 Four Hypotheses

```{=typst}
#block(breakable: false, width: 100%)[
```

| No. | Hypothesis | Verdict |
|:--|:----------------|:---------|
| H1 | The inverse hyperbolic tangent of the square root of coherence makes the scatter between flights near normal | Refuted |
| H2 | An interval that ignores estimation error holds too many flights, and removing that error brings mean content within 2 points of 90 percent from ten flights | Not supported |
| H3 | A phase interval of 40 degrees or less each way exists only where coherence is high | Not refuted; on the line at half the assumed spread |
| H4 | With five flights or fewer, borrowing spread from other pairs and lines scores better, and intervals from a pair's own flights are no better than the average with fixed tolerances | First half held at two and three flights; second half refuted |

: Hypotheses of the first study with their verdicts as designed, simulated. {#tbl-one}

```{=typst}
]
```

The limit in H2 was badly set. An exact 90/50 interval from ten flights has a mean content of 87.7
percent and not 90, because half of such intervals fall short of 90. Judged against the correct
figure, removing the error passes at 75 averages on the three base cases and fails at 20 averages on
two of them and at half spread.

### 3.2 A Coherence Limit Has No Safe Side

For a level, more is more severe, so an upper limit is the safe one. For a coherence the direction
is missing. A response at some place is a weighted sum of the control motions. Its power is the sum
of one contribution from each level and one from each pair, and the pair's contribution is positive
at some places and negative at others. Raising that pair's coherence, with levels and phase held,
therefore raises the response at the first set of places and lowers it at the second.

The simulation shows how evenly this divides. With six drives on six controls, raising one pair's
coherence raised the response in 42 percent of cases on the box and in 50 and 42 percent on the two
frames. A case is one gauge, one line and one pair. (This test replaced a first version, whose
altered matrices were valid at too few lines.) In 98, 100 and 91 percent of line-and-pair cases some
gauges rose while others fell.

An upper tolerance limit on a single coherence is thus not a conservative choice. The question that
can be answered is two-sided: between which values do most flights lie? The interval used here is
the counterpart of P95/50, meant to hold 90 percent of flights with 50 percent confidence, and is
written 90/50.

One could still ask whether moving all pairs together leans one way. Halving every coherence with
the levels held changed the unmeasured responses by a median of +5.1 dB on the box and +0.1 and +1.1
dB on the frames. This is not a general direction of risk. It appeared for an exact inverse of a
square control set, with as many drives as controls, and the box's set was poorly conditioned. With
better conditioned controls the +5.1 dB became +0.14 dB, and with 18 controls, met by least squares,
it became -0.44 dB.

### 3.3 The Scale on Which Flights Scatter

![Simulated, with no estimation error: the share of pair-and-line entries where a normal 90 percent interval, built from the fleet's own mean and deviation on each scale, holds less than 88 or more than 92 percent of flights. Lower is better. Open loop, assumed fleets, 8,000 flights per case; scored line by line.](figures/scale_for_coherence.png){#fig-scale fig-alt="Six simulated cases along the horizontal axis with four markers each. The log-odds marker is lowest in every case, between 0 and 15 percent. The inverse hyperbolic tangent is above the 25 percent refutation line in five of the six." data="data/scale_for_coherence.csv"}

A coherence lies between 0 and 1, so its scatter is lopsided near either end, and a normal interval
needs a change of scale. The published choice for the error of one estimate is the inverse
hyperbolic tangent of the square root of coherence. On that scale the error of an estimate has
nearly the same variance at any coherence, about 1/(2N) for N averages. This is a published
first-order result, with N - 1 in place of N in the printed form, and it fails at a true coherence
of zero [Nuttall1980]. The study confirmed it by simulation at 20 to 300 averages for coherence of
0.3 and up.

That scale is right for the error of one record and wrong for the difference between flights.
@fig-scale shows it missing at 43 to 86 percent of entries in five of six cases, against a
refutation line of 25 percent set beforehand. The **log-odds** of coherence, the natural logarithm
of g/(1 - g) where g is the coherence, missed at 0 to 15 percent. It was added to the study after
the first result was seen, and its coverage was then tested on separately drawn flights.

The log-odds was nearer normal than the inverse hyperbolic tangent in two further kinds of fleet
built for that check. "Near normal" is not general, however. With a source that is on in some
flights and off in others, 46 percent of entries missed on one frame, although the interval's
coverage still held.

### 3.4 Intervals From a Few Flights

![Simulated: mean share of later flights inside a coherence interval built from the flights measured, at 75 averages a flight. Bars run from the 10th to the 90th percentile of 200 repeated sets of flights. The grey line marks 90 percent; an exact 90/50 interval has a mean content below it, 74 percent at two flights and 88 percent at ten. Open loop, assumed fleets, scored pair by pair and line by line.](figures/coherence_intervals.png){#fig-intervals fig-alt="Three panels, box and two frames. The log-odds interval rises from about 74 percent at two flights to about 90 at thirty. The pooled interval stays between 85 and 91. The least-and-largest interval rises from about 33 to 93. The averaged matrix with a band of 0.1 each way stays between 27 and 41." data="data/interval_trials.csv"}

The interval is an ordinary normal tolerance interval on the log-odds: the mean of the measured
flights, plus or minus a factor times their standard deviation, turned back into coherence. The
averages in each record need not be known. Its mean content on the box was 73.9, 80.1, 84.6, 87.5,
89.0 and 89.5 percent at 2, 3, 5, 10, 20 and 30 flights. Normal theory gives 74.3, 80.7, 84.9, 87.7,
88.9 and 89.3 (@fig-intervals). The frames agree to within a point. Separately written code gave
74.1 percent at two flights and 87.8 at ten, against 74.3 and 87.7 by theory.

Three cautions belong to that result.

- It is a statement about the mean content. The promise "90 percent of flights with 50 percent
  confidence" is a different one, and was checked separately: at the base spread 48 to 54 percent of entries reached 90 percent on the box and 47 to 52 percent on the frames. At half the spread on the box it was 51 to 70 percent.
- It is not exact everywhere. At half the assumed spread it held 91.8 percent at 30 flights against
  89.3 by theory. Where the median coherence was below 0.1 and the records had only 20 averages, it held 82 percent at ten flights on the box.
- It holds for one pair at one frequency line.

**Borrowed spread.** At two or three flights a standard deviation is poorly known. Using one spread
pooled over all pairs and lines scored better there in every case. On both frames, and on the box at
double spread, it also scored better at five. The pooled interval used the inverse hyperbolic
tangent scale, so the comparison changes scale and spread together. Its coverage is uneven: at three flights and 75 averages on the box it held 99 percent of flights where the median coherence was below 0.1 and 71 percent where it was above 0.8. On the frames the figures were 96 and 62 percent with 6 controls and 98 and 70 with 12.

**Removing the estimation error.** Part of the scatter between measured coherences is the error of
each estimate, and subtracting it should leave the true scatter. In these fleets that did not pay.
At two flights and 75 averages it lowered the content of the interval on the inverse hyperbolic
tangent scale from 74.0 to 64.5 percent. The scatter between flights was far larger than the
estimation error at 20 to 300 averages, so there was little to remove.

**The largest and smallest seen.** Taking the range of the measured flights held 33 percent of later
flights from two flights, 82 percent from ten and 90 percent from twenty on the box.

### 3.5 The Averaged Matrix Is Not a Typical Flight

![Simulated: one pair of control channels on the box (BARC in the figure) over 2,000 flights, with no estimation error. Top: the middle 90 percent of flights, the median flight, and the coherence of the averaged matrix. Bottom: the half arc about the average's phase that holds 90 percent of flights, with lines at 10 and 40 degrees. Open loop, assumed fleet; line by line.](figures/one_pair_of_channels.png){#fig-pair fig-alt="Top panel: coherence against frequency with a wide grey band and a dashed line for the averaged matrix that runs mostly below the solid median. Bottom panel: the phase half arc is above 40 degrees over more than half of the lines and below 10 at about one line in six." data="data/one_pair_of_channels.csv"}

Method I of Annex E averages the complex cross terms, and so does the limit rebuild. Cross terms
whose phases differ from flight to flight partly cancel in the sum. The averaged matrix is the
correct average of power, but its coherence is below that of the median flight (@fig-pair). The
difference was 0.02 to 0.29 at the base and half spreads where the median coherence was 0.1 or more,
by model and by coherence, and its size rests on the assumed spread.

It follows that a fixed band about the average is not a statement of what the fleet does. In these
fleets the average with plus or minus 0.1 on coherence held 41 percent of later flights on the box
and 38 and 28 percent on the frames, from ten flights. At double and half the assumed spread the box
figure was 27 and 61 percent. The interval from the flights themselves scored better than the fixed
band from two flights up, which refutes the second half of H4.

The comparison should not be read as a criticism of the standard's tolerances. They apply from a
reference coherence of 0.5 up and say how well a test is controlled. Over that range alone the box
figures from ten flights were 33 percent for 0.1 on coherence and 60 percent for 10 degrees on
phase. These are properties of the assumed fleets and not a finding about real flights.

### 3.6 Phase

![Simulated, with no estimation error: the half arc about the average's phase that holds 90 percent of flights, against the fleet's median coherence. Markers are the median over pairs and lines; bars are the quartiles, not errors. Open loop, assumed fleets, scored line by line.](figures/phase_spread.png){#fig-phase fig-alt="Four series against median coherence. At coherence below 0.5 the half arc is above 100 degrees on the frames; above 0.8 all four series are between about 7 and 24 degrees at the median." data="data/spread_by_coherence.csv"}

Phase spreads widely where coherence is low (@fig-phase). H3 was judged on whether pairs and lines
with a median coherence under 0.3 could have an interval of 40 degrees or less. Most could not, so
H3 stands at the base spread. At half the spread, 49.6 percent had one, against a refutation line of
50.

The rule cannot be turned round. An interval of 40 degrees or less "in most places only above a
coherence of 0.8" is not supported: on the box, 51 percent of entries between 0.5 and 0.8 already
had one. What holds is that the share rises with coherence and is 85 to 91 percent above 0.8 at the
base spread. Coherence is a guide and not a guarantee, because a resonance that lies on one side of
a line in one unit and on the other side in the next swings the phase. The wide spread comes from
the assumed difference between units: with the structure fixed and only the forces varying, every
entry above a coherence of 0.5 on the box stayed within 40 degrees.

A phase interval can be given the same kind of coverage as a coherence interval. From ten flights,
the interval about the average's phase held 89 percent on the box and 88 percent on the six-control
frame. It is often too wide to use. On the box its half width was 62 degrees at a coherence of 0.5
to 0.8 and 28 degrees above 0.8. A joint region for coherence and phase was also tried. Its geometry
was asserted and not proved, and it is not offered as a method.

### 3.7 Intervals on Pairs Do Not Make a Matrix

A tempting way to build an envelope is to put every pair at the upper end of its interval. With the
averaged phases, that was not a valid matrix at any frequency line, on any of the three structures.
Putting every pair at its median coherence was invalid at 92 percent of lines on the box and at 84
and 89 percent on the frames.

The intervals also do not describe a flight. With intervals that each held exactly 90 percent, none
of 4,000 flights was inside at every pair and every line. The intervals can be used to say how far a
pair varied. A reference has to be built as a whole.

### 3.8 Ten Flights of One Unit

Ten flights of one unit gave intervals that held 48 to 61 percent of the fleet's flights, against 85
to 88 percent for ten flights of ten units. This comparison used a form of the log-odds interval
with the estimation error removed and the spread shared between entries, which runs slightly low.
The difference between the two cases is the result. The direction follows from the assumption that
units differ, and the size follows from how much they were assumed to. In the author's experience the
number of units with instrumented records varies widely with the age of a system and with how many
variants of it exist, and the general trend is toward few flights, fewer field tests, and more
reliance on modeling, simulation and laboratory tests. The instrumentation for field and flight is
usually set early and stays the same through a program.

## 4. An Envelope of the Whole Matrix

### 4.1 Three Claims Under One Name

For one level, an envelope at 95/50 has one meaning. For a matrix there are at least three.

1. **Each channel.** At each control, taken alone, the level reaches the fleet's 95th percentile.
2. **Each linear response.** At each place whose motion is a weighted sum of the control motions,
   taken alone, the response reaches its own 95th percentile.
3. **Whole flights.** For 95 percent of flights, every such response is covered at the same time.

The third can be tested without listing responses. A matrix E is said to **dominate** a flight's
matrix S when E - S is positive semi-definite, and this is the same as E giving at least as much
response as S for every weighted sum of the controls. In the results below, whole flights are
counted at one frequency line at a time: a flight counts as covered at a line if every linear
response is covered at that line. Covering every line at once is a stronger claim still, and was not
scored. For tests with several shakers, which of the three a specification means is not settled in practice. That is
part of the reason for this work.

The equivalence has two conditions. The controls must determine the response completely, and the
test must turn control motion into response as the field did. A laboratory setup usually does not,
and dominance then promises nothing. In an example with four controls, a thin margin and a
laboratory transmission 10 percent off, 44 percent of responses were under, the worst by 3.3 dB.

### 4.2 What Can Be Shown on Paper

**The rebuild is exact in one case.** If flights differ only by an overall level, each flight's
matrix is a number times one fixed matrix. The rebuilt matrix with the true limits is then the 95th
percentile of that number times the fixed matrix, and every linear response is covered at 95
percent.

**Outside that case its shortfall has no bound.** Suppose 4 percent of flights are loud and coherent
and the rest quiet and incoherent. The loud ones dominate the average, so it is coherent, while the
95th percentile is set by the quiet ones. At the difference of two controls, the rebuilt matrix is
under the 95th percentile by 7.1 dB if the loud flights are 20 dB up, 26.2 dB if 40 dB up and 46.2
dB if 60 dB up. The first of these could occur in service records, when one rare loud event is in
the average. A single flight can also be missed by a wide margin without any loss of the stated
coverage. With two controls whose average coherence is 0.9, 0.99 or 0.999, an incoherent flight at
the same levels stands 12.9, 23.0 or 33.0 dB above the rebuild at their difference; at the last two,
more than 99 percent of flights are still covered.

**Levels alone can guarantee whole flights, at a price.** If nothing is known of the cross terms, a
matrix with no cross terms and n times each level dominates every flight whose n levels it was built
on. That is 10 log10(n) decibels: 3 dB for two controls and 10.8 dB for twelve. A fully coherent
flight reaches the bound, so the mean factor cannot be less. At a stated coverage the price is
higher, because all n levels must be under their limits together: 3.8 to 4.0 dB at two controls and
13.6 to 14.2 dB at twelve, in the simulated fleets.

**One number restores an order.** Given a fixed shape M, there is a least number c for which cM
dominates a flight, and it is an ordinary scalar, computed as an eigenvalue. At one frequency line,
a tolerance limit on that number is a tolerance limit on whole flights. A multiple of the mean that
dominates a random matrix with a stated probability is published [AhlswedeWinter2002, as given in
Malekian2024]. For a known mean and 95 percent, by this article's arithmetic, that inequality asks
for 16.0, 20.8 and 23.8 dB over the mean at 2, 6 and 12 controls. What is tested here is a version
sized from the records.

### 4.3 Six Candidates

- **Average plus 3 dB.** The records' average scaled up by 3 dB. This is what the package's annex
  method gave when the test time was not shortened. The raise to the largest run's level in Step 8
  is then absent, so the results below are for the average plus 3 dB and not for the annex procedure
  with its Step 8.
- **Limit rebuild.** Each channel at its 95/50 limit, the averaged coherence and phase kept (Section
  1.3), with the package's default settings.
- **Dominating matrix.** The average times a number c. Each record is compared with the average of
  the others, which gives one value of c per record, and the 95/50 limit of those values in decibels
  is used. Leaving the record out matters, since a record cannot exceed N times an average it is
  part of. A second form first adds 10 percent to the average's diagonal, called loading, which
  keeps c from being set by directions with almost no motion.
- **Levels-only bound.** No cross terms, n times each channel's limit, with the coverage shared out
  over the channels.
- **Least-trace matrix.** The matrix with the smallest sum of levels that dominates every record.
- **Response set.** The matrix nearest the average that meets a 95/50 limit at each control and at
  eight chosen points inside the article, predicted through a model.

The last four are the study's own scripts. The pre-release working state of the package did not
contain them: its two ways of deriving a matrix from records were the annex method and the limit
rebuild.

```{=typst}
#block(breakable: false, width: 100%)[
```

| No. | Hypothesis | Verdict |
|:--|:----------------|:---------|
| H1 | The limit rebuild meets 95/50 at its controls and fails at held-out responses | Refuted, for these fleets |
| H2 | A dominating matrix sized by a scalar limit meets the claim at every held-out response | Not refuted |
| H3 | The price of dominance grows with the number of controls | Not refuted |
| H4 | A response set covers held-out responses more often than the rebuild and costs less than dominance | Not refuted as worded; not supported as a benefit |

: Hypotheses of the second study with their verdicts, simulated and judged line by line at six controls and ten records; H3 with the fleet known, from 2 to 12 controls. {#tbl-two}

```{=typst}
]
```

### 4.4 Single Responses the Methods Were Not Given

![Simulated: six matrices built from ten records of ten units, judged at 50 held-out responses. Top, exploratory: confidence of reaching the 95th percentile of the whole-band mean square, accelerations and stresses together; the limit rebuild's median stood 0.2 to 2.0 dB high on this score at ten records. Middle: the same line by line, the score the hypotheses were written on. The horizontal line is the 50 percent claimed. Bottom: median response over the true 95th percentile, line by line. Mean of two fleets per structure; open loop, assumed fleets.](figures/coverage_and_cost.png){#fig-cost fig-alt="Six panels, box at left and frame at right, against 2 to 12 control channels. The average plus 3 dB is below the 50 percent line in all four confidence panels. The limit rebuild is near 50 percent line by line and between 62 and 95 over the whole band. The dominating matrices and the levels-only bound approach 100 percent and rise in cost with the number of controls." data="data/matrix_trials.csv"}

@fig-cost shows every candidate that was scored both ways: all but the least-trace matrix, with both
forms of the dominating matrix. The test response and the later flights go through the same
laboratory transmission, so the figure judges the envelope and not the laboratory boundary.

**The limit rebuild.** Over the whole band, its confidence ran from 57 percent to 99 percent over
every combination of controls and record count, against a claim of 50. Line by line, where it was
expected to fail, it averaged 51 percent on both box fleets and 47 and 58 percent on the two frame
fleets. Seven of the 96 combinations of fleet, controls and records were below 45 percent, and the
worst single response was at 39 percent. H1 is refuted for these fleets. The two frame fleets lie on
opposite sides of 50 because of the draw: differences below about 7 points mean nothing here.

The higher figure is overtest, a response above the level claimed, and not better accuracy. Over the
whole band the rebuild's median response stood 0.2 to 4.2 dB above the true 95th percentile in every
one of the 96 combinations, against -0.3 to +0.7 dB line by line. From three records to thirty this excess fell in all 24 pairs of fleet and control count, from 2.3 to 0.9 dB at the middle pair. The confidence rose in 23 of them, from 83 to 93 percent at the middle pair, because the scatter between trials shrank faster than the excess. A likely reason is that limits set at each line's
own 95th percentile add up to more than the 95th percentile of the band, because few flights are
loud at every line at once. Limits estimated from few records may add to it. Neither was tested
separately. These figures pool 20 accelerations and 30 stresses. On the stresses alone the
whole-band confidence was 56 to 99 percent, and 3 to 43 percent for the average plus 3 dB. All the
whole-band confidences are exploratory.

This result has a condition attached. In these fleets 70 to 81 percent of the variance of the levels
was common to all controls at a line, which is close to the case the rebuild covers exactly. An
exploratory fleet with no overall flight level and larger changes of each source gave 54 percent on
the box and 47 on the frame, but still had 51 and 63 percent of its level variance in common. How
the rebuild behaves where the pattern changes more than the level remains untested on these
structures. In practice the answer depends on which flight profiles were flown (Section 2.2).

**The average plus 3 dB.** It was not a 95/50 limit. Its confidence was 8 to 36 percent line by line
over all combinations, and below 50 percent over the whole band in every one, 5 to 47 percent. With
these spreads the records' average sat 3.5 to 4.1 dB under the true 95th percentile at six controls
and ten records, so 3 dB does not close the gap. The annex does not call its result a 95/50 limit.

**The dominating matrix.** It met the claim at every held-out response. The worst single response
over all combinations was at 80 percent, line by line. Its own claim, 95 percent of flights covered
at a line, was met in 55 to 71 percent of cases at six controls and ten records, against 50. A case
is one trial at one line. Over every combination with one record per unit the range was 44 to 88
percent. It passes at single responses by overshooting: at six controls and ten records a typical
response stood 3.7 to 6.3 dB above its true 95th percentile, by fleet and by loading.

**The response set.** It covered held-out responses more often than the rebuild, 73 to 81 percent
against 50 to 57 line by line at six controls and ten records, and cost 1.3 to 1.6 dB at a typical
response. H4 therefore stands as it was written. The comparison was unfair to the rebuild, which was
cheaper. When the rebuild was raised by one number to the same typical price, it did better in all
28 combinations tried, at 79 to 89 percent against 73 to 81 at the main settings. At the main settings, a rebuild simply asked for 95/75 in place of 95/50 reached 77 to 82 percent at a cost of 1.1 to 1.4 dB.

At six controls and ten records, a 3 percent error in the natural frequencies of the response set's
model moved its confidence by 0.8 points or less over five draws of the error; over all 110 settings,
with one draw, the largest change was 1.7 points. That says little about models, since limits at the
controls alone already gave 64 to 77 percent.

### 4.5 Whole Flights, One Line at a Time

![Simulated, exploratory: share of flights covered by the limit rebuild when the whole fleet is known, so that no sampling error remains. Four meanings of "covered" for the same matrix. The grey line marks 95 percent. Open loop, assumed fleets, one fleet per structure, counted line by line.](figures/three_meanings.png){#fig-meanings fig-alt="Two panels against 2 to 12 control channels. Coverage of one held-out response stays at 95 percent. Coverage of every control at once and of all 50 responses at once falls to between 82 and 85. Coverage of every linear response at once falls from about 89 percent at two controls to 19 on the box and 11 on the frame at twelve." data="data/rebuild_whole_flights.csv"}

@fig-meanings takes sampling error away by giving the rebuild the fleet's true limits and true
average. What is left is the difference between the claims. This part was added after a short check
run had been read and is exploratory.

At one held-out response the rebuilt matrix covers 95 percent of flights at any number of controls.
At all 50 held-out responses at once it covers 82 to 86 percent, at six or twelve controls. At every
linear response at once it covers 52 to 57 percent of flights at six controls and 10 to 19 percent
at twelve. All four numbers are coverages of the same matrix at the same frequency lines.

Part of the last figure comes from combinations of controls that hardly move. @tbl-loading adds a small
amount to the diagonal, which forgives a shortfall in them. The share at twelve controls rises, and
stays well short of 95 percent.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Added share | Box, 6 controls | Box, 12 | Frame, 6 | Frame, 12 |
|---|---|---|---|---|
| None | 57, 57 | 19, 19 | 55, 52 | 11, 10 |
| 1 % (20 dB down) | 62, 62 | 42, 43 | 63, 61 | 40, 37 |
| 10 % | 75, 75 | 63, 64 | 77, 75 | 64, 61 |

: Simulated, exploratory: percent of flights for which the limit rebuild covers every linear response at a line, whole fleet known; two fleets per structure, line by line. {#tbl-loading}

```{=typst}
]
```

### 4.6 The Price of Covering Whole Flights, One Line at a Time

![Simulated: the level of the dominating matrix over each channel's true 95th percentile, averaged over the channels, in decibels, against the number of controls; the median over lines, and over trials for ten records. Left: the average times a number. Right: with 10 percent added to the average's diagonal first. Filled markers: whole fleet known. Open markers: from ten records. The plain line is 10 log10 of the number of controls. Open loop, assumed fleets, one fleet per structure, line by line.](figures/price_of_dominance.png){#fig-price fig-alt="Two panels. In each, the curves of the box and the frame rise with the number of controls, the open markers above the filled ones of the same structure. The curves in the right panel are lower." data="data/matrix_known_fleet.csv data/matrix_trials.csv"}

Covering whole flights has a price, and it grows with the number of controls (@fig-price). The
figure shows it on the levels at the controls; the numbers below are at a typical held-out response.
With the fleet known, the dominating matrix put a typical response 1.1 to 1.4 dB over its 95th
percentile at two controls and 7.4 to 8.0 dB at twelve. Estimating from records costs more. From ten
records at twelve controls the price was 10.4 to 11.3 dB, and from three records 20.8 to 22.0 dB.

Loading the diagonal by 10 percent cut the ten-record figure to 4.8 to 6.1 dB. Much of the price is
therefore paid in directions with almost no motion. The 10 percent was fixed beforehand and not
varied.

The least-trace matrix is the nearest thing to "the largest of the records" that is still a valid
matrix. It does not cover whole flights at these record counts: at twelve controls and 30 records it
dominated 62 to 66 percent of later flights at a line. For one level, 14 records are enough for the
largest to be a 95/50 limit with no assumption about the distribution ($1 - 0.95^{14} = 0.51$). For the
least-trace matrix the count that is sure to be enough is much larger. That matrix is the solution
of a convex problem with $n^2$ real unknowns, so the bound of Campi and Garatti applies
[CampiGaratti2008]. For independent records, each from a different unit, it gives 74 records at two
controls, 714 at six and 2,874 at twelve, at one frequency line (this article's arithmetic). These
counts are sufficient and not shown to be necessary. They concern new records as measured,
estimation error included, and do not size the average times a number.

### 4.7 Records Are Not Units

Eight records from two units, four flights each, were compared with eight records from eight units,
at six controls. On the box the rebuild's whole-band confidence fell from 88 and 89 percent to 64
and 70 on the two fleets. On the frame it fell from 61 and 74 to 59 and 68. On the stresses alone it fell from 85 and 87 to 59 and 66 percent on the box, and from 60 and 72 to 58 and 66 on the frame. These whole-band figures are exploratory, and the rebuild's median stood 0.3 to 1.8 dB high in the pooled ones. The dominating matrix
lost its own claim: with two units, it covered 95 percent of flights at a line in only 8 to 49
percent of cases, against the 50 claimed. Records from a few units cannot be counted as independent
records. The effect was large on the box and small on the frame.

### 4.8 The Envelope Does Not Replace the Boundary

All results so far judge a matrix by later flights passed through the laboratory's own transmission.
The study also compared the test with what the field did at the same places, at six controls and ten
records. On the box, with the free component on up to six point shakers, every candidate judged fell
short of the field's 95th percentile, by 7.8 to 20 dB at the median. On the frame every one exceeded
it, by 1.5 to 13 dB.

An envelope at the controls did not make up for a change of boundary, in either direction. The sizes
belong to these two laboratory setups and to one smoothing weight in the calculation of the drives.
With that weight near zero, the rebuild's figure moved from -18.6 to -13.1 dB on the box and from
+2.4 to +12.6 dB on the frame.

## 5. What a Specification Can State

The points below follow from the results, within their limits. They are this project's proposals and
are not standard practice.

1. **Keep the average as the shape and scale it whole.** Raise levels with D S D, so that coherence
   and phase are held and the matrix stays valid.
2. **Say what the number covers.** If the levels are 95/50 limits, write "95/50 at each control
   channel". Do not write "95/50" of the matrix. A limit rebuild may be described as having held
   close to 95/50 at single responses in simulated fleets that varied mostly in level.
3. **Do not call the average plus 3 dB a 95/50 level.** It is a mean with a margin.
4. **Flag where the flights disagree on coherence, and state no range.** The software and this
   project's guidance mark the pairs and lines where the measured flights disagree, and offer no
   coherence interval. An interval such as the one on the log-odds studied here remains an analysis
   aid. It is not a limit, and its ends are not to be assembled into a reference.
5. **Require a phase only where the flights agree on one.** Judge this from the flights' own phases
   and not from a coherence floor alone.
6. **Count units beside records.** State both when they differ.
7. **Use a dominating matrix only when whole flights must be covered**, state its price in decibels
   beside it, and say that the coverage is counted one frequency line at a time.

How much margin to add is a separate question, as is how records of different severity and duration
are combined. Both are the subject of a companion article, "What a 3 dB Margin
Does to Stress, and How Several Events Combine by Damage, in a Multi-Shaker Random Specification: A
Simulation Study" (Hertzforge Journal 1, 2026-028) [Cross-Margin].

In the pre-release working state of the package that the studies used, the limit rebuild stated its
limit for each channel, as "normal tolerance limit P95/50" with its factor and the number of
records. It counted records and gave no warning when the units were fewer. On coherence and phase its
documentation said only that it was silent on their spread between records. It offered no coherence
interval, and it did not mark where the flights disagreed: the marking in point 4 was decided after
the studies and was not part of that state.

## 6. Open Questions

- **How real fleets vary.** The spread of coherence and phase between flights and units, and the
  share of it that is overall level, decide most of the numbers above. A public set of repeated
  records with four or more control channels would settle it.
- **A fleet whose pattern changes.** A joint that is loose on some units, or a second operating
  condition, is where the rebuild may fail.
- **Loading.** The 10 percent used here cut the price of dominance by several decibels. Its effect
  should be mapped before it is recommended.
- **Low coherence set to zero.** The pre-release working state of the package set coherences that
  could be noise to zero by default. A pair was set to zero at a line where its averaged coherence was under the level that
  noise alone exceeds 5 percent of the time for the number of averages behind it. Where the matrix was
  then not valid, every cross term at that line was reduced by one factor until it was. The repair acted on up to 76 percent of lines. Confidence at held-out responses moved by less than one point, but the share of flights the rebuild covered at a line fell in all 16 combinations at 12 controls, in the largest case there from 14.0 to 10.0 percent and with ten records on one box fleet from 6.4 to 2.5 percent.

## 7. Limits

- Every result is simulated and open loop. No controller, no hardware and no measured record is
  involved.
- Two families of linear models were used, with one box, two frames in the first study and one in
  the second. Nonlinear structures, non-Gaussian vibration and correlated instrument noise were not
  tested.
- The spreads between units and flights were assumed. The shares in Section 3.5 and the sizes in
  Sections 3.8, 4.7 and 4.8 depend directly on them or on the setup.
- The first study speaks of one pair at one line. The second speaks of averages over responses and
  lines: a mean confidence of 50 percent includes lines below it. At six controls and ten records, 8
  to 26 percent of single response-and-line entries were below 45 percent.
- The fleet's "true" 95th percentile has a standard error of about 0.16 dB. It is the same for every
  method, so comparisons between methods are not affected.
- Response density was judged. Fatigue damage, peak response and clearance between parts were not.
  No third-octave score exists for either study.
- The whole-flight results of Section 4.5 and all whole-band confidences are exploratory. The
  whole-band confidences include the overtest described in Section 4.4.

Methods are published for research and use at the reader's own risk. Whoever applies one to a test
is responsible for protecting the equipment.

## Data and Code

The figures and tables rest on the result tables in this article's `data/` folder. The scripts that
draw the figures and check the numbers from those tables are in its `code/` folder, with the scripts
of both studies and of the separate checks. The hypotheses and the conditions that would refute them
were written before the scored runs (Section 2). The design logs and the reviews of the studies are
not released.

The studies used a pre-release working state of Hertzforge's Specify package, which was in
development and not yet public when this version was published. The behavior described in this
article is that of the pre-release state and may differ in the release, which a later version of this
article will name.

The code is under the MIT license; the data under CC BY 4.0.

## How This Was Made

The searches, the reading of the sources, the design of the two studies, the simulation code, the analysis, the figures and the text were done with Claude Code, an AI coding assistant running Anthropic's Claude Fable and Claude Opus models, under Kevin Cross's direction. The checks of the calculations and of this text were also made with it. The author is responsible
for every word, number and line of code.

## Acknowledgments

The frame structures are those of the Hertzforge Open Benchmark Set. The box model follows the Box
and Removable Component, whose designers made it public.

## References

The key in brackets is the one used in the text. Each entry says how far the source was read.

```{=typst}
#[
#set text(size: 0.9em)
```

- [AhlswedeWinter2002] R. Ahlswede, A. Winter, "Strong converse for identification via quantum channels," IEEE Transactions on Information Theory 48(3), 569-579, 2002, [doi:10.1109/18.985947](https://doi.org/10.1109/18.985947). Not read; cited as given by Malekian and Ramdas.
- [BARC] Society for Experimental Mechanics, Dynamic Substructuring Focus Group, "BARC" (wiki page). <https://wiki.sem.org/wiki/BARC>. Not read for this article; the address is the one recorded with the box model.
- [Behling2027] M. Behling, B. Bahr, M. S. Allen, R. Mayes, W. DeLima, "Damage Metric-Based Vibration Testing of a Rocket Component," KCNSC-614-8417, for IMAC-XLV, February 2027. OSTI 17428868. <https://www.osti.gov/servlets/purl/17428868>. Read in part.
- [CampiGaratti2008] M. C. Campi, S. Garatti, "The Exact Feasibility of Randomized Solutions of Uncertain Convex Programs," SIAM Journal on Optimization 19(3), 1211-1230, 2008, [doi:10.1137/07069821X](https://doi.org/10.1137/07069821X). [https://garatti.faculty.polimi.it/`<wbr>`{=html}Publications/`<wbr>`{=html}Journals/`<wbr>`{=html}2008\_campi-garatti.pdf](https://garatti.faculty.polimi.it/Publications/Journals/2008_campi-garatti.pdf). Read in part (Sections 1 and 2, author's copy).
- [Cap2010] J. S. Cap, D. G. Tipton, D. O. Smallwood, "The Derivation of Random Vibration Specifications from Field Test Data for Use with a Six Degree-of-Freedom Shaker Test," 80th Shock and Vibration Symposium, October 2009, SAND2010-0918C, OSTI 1121914. <https://www.osti.gov/biblio/1121914>. Read in full.
- [Cross-Margin] K. Cross, "What a 3 dB Margin Does to Stress, and How Several Events Combine by Damage, in a Multi-Shaker Random Specification: A Simulation Study," Hertzforge Journal 1, 2026-028, version 1, 2026, [doi:10.5281/zenodo.25618636](https://doi.org/10.5281/zenodo.25618636).
- [Cross-Survey] K. Cross, "Deriving a Vibration or Shock Test Specification From Data: What Is Published, and Where It Stops," Hertzforge Journal 1, 2026-025, version 1, 2026, [doi:10.5281/zenodo.25618630](https://doi.org/10.5281/zenodo.25618630).
- [Edwards2014] T. S. Edwards, "Probability of Future Observations Exceeding One-Sided, Normal, Upper Tolerance Limits," Journal of Spacecraft and Rockets 52(2), 622-625, 2015, [doi:10.2514/1.A33029](https://doi.org/10.2514/1.A33029); read as the manuscript SAND2014-3537J, 2014. <https://www.osti.gov/servlets/purl/1143180>. Manuscript read in full.
- [EnochsonGoodman1965] L. D. Enochson, N. R. Goodman, "Gaussian Approximations to the Distribution of Sample Coherence," AFFDL-TR-65-57, June 1965, AD0620987. <https://archive.org/details/DTIC_AD0620987>. Read in full.
- [Hargreaves2024] Hargreaves, Underwood, "Confidence limits for coherence: toward a better understanding of its use as a diffuse field metric for quantifying the quality of Direct Field Acoustic Noise (DFAN) Testing systems," 2024. [https://salford-repository.worktribe.com/`<wbr>`{=html}output/`<wbr>`{=html}3243565](https://salford-repository.worktribe.com/output/3243565). Abstract only; the repository's record could not be checked.
- [Humeniuk2026] A. Humeniuk, G. Jarry-Bolduc, P. Pascua, N. Williams, "An algorithm to exactly compute minimal upper bounds in the Loewner order," arXiv:2606.18173, 2026. <https://arxiv.org/abs/2606.18173>. Read in part.
- [Krafty2017] R. T. Krafty, O. Rosen, D. S. Stoffer, D. J. Buysse, M. H. Hall, "Conditional Spectral Analysis of Replicated Multiple Time Series With Application to Nocturnal Physiology," Journal of the American Statistical Association 112(520), 1405-1416, 2017, [doi:10.1080/01621459.2017.1281811](https://doi.org/10.1080/01621459.2017.1281811). <https://arxiv.org/abs/1502.03153>. Read in part (arXiv version).
- [Malekian2024] R. Malekian, A. Ramdas, "Matrix Concentration: Order versus Anti-order," arXiv:2408.05998, 2024. <https://arxiv.org/abs/2408.05998>. Read in part (Sections 1 and 2).
- [MIL810H] U.S. Department of Defense, MIL-STD-810H with Change 1, "Environmental Engineering Considerations and Laboratory Tests," 18 May 2022 (base issue 31 January 2019), Method 527.2. [https://quicksearch.dla.mil/`<wbr>`{=html}qsDocDetails.aspx?ident\_number=35978](https://quicksearch.dla.mil/qsDocDetails.aspx?ident_number=35978). Read in part (Method 527.2, the paragraphs cited, Change 1 text).
- [NASA7005] NASA, NASA-HDBK-7005, "Dynamic Environmental Criteria," 13 March 2001. [https://www.vibrationdata.com/`<wbr>`{=html}tutorials2/`<wbr>`{=html}NASA7005.pdf](https://www.vibrationdata.com/tutorials2/NASA7005.pdf). Read in part.
- [Nuttall1980] A. H. Nuttall, "Approximations to the Cumulative Distribution Function of the Magnitude-Squared Coherence Estimate," NUSC Technical Report 6327, 25 August 1980, ADA091539. <https://archive.org/details/DTIC_ADA091539>. Read in part.
- [obs2026] K. Cross, "The Open Benchmark Set: Public Test Problems, a Fair Run and a Scorecard for Multi-Shaker Control Laws," Hertzforge Journal 1, 2026-008, 2026, [doi:10.5281/zenodo.24311105](https://doi.org/10.5281/zenodo.24311105).
- [obsdata2026] K. Cross, "Hertzforge Open Benchmark Set: MIMO Random Suite," version 0.2, Zenodo, 2026, [doi:10.5281/zenodo.24310742](https://doi.org/10.5281/zenodo.24310742).
- [Rohe2019] D. P. Rohe, R. A. Schultz, T. F. Schoenherr, T. J. Skousen, R. J. Jones, "Comparison of Multi-Axis Testing of the BARC Structure with Varying Boundary Conditions," IMAC XXXVII, pp. 179-193, 2019, [doi:10.1007/978-3-030-12676-6_17](https://doi.org/10.1007/978-3-030-12676-6_17), SAND2018-11867C, OSTI 1593065. <https://www.osti.gov/biblio/1593065>. Read in part.
- [SchultzNelson2022] R. Schultz, G. Nelson, "Techniques for Modifying MIMO Random Vibration Specifications," IMAC XL, pp. 71-83, 2022, [doi:10.1007/978-3-031-05415-0_7](https://doi.org/10.1007/978-3-031-05415-0_7), SAND2021-12857C, OSTI 1892146. <https://www.osti.gov/biblio/1892146>. Read in part.
- [Smallwood2007] D. O. Smallwood, "Multiple-Input Multiple-Output (MIMO) Linear Systems Extreme Inputs/Outputs," Shock and Vibration 14(2), 107-131, 2007, [doi:10.1155/2007/701837](https://doi.org/10.1155/2007/701837). Read in part.
- [Smallwood2013] D. O. Smallwood, "The challenges of multiple input vibration testing and analysis," slides, SAND2013-4419C, May 2013, OSTI 1095931. <https://www.osti.gov/biblio/1095931>. Read in part.
- [Watts2024] A. Watts, T. Thompson, D. Harvey, "Confidence Intervals on Multivariate Normal Quantiles for Environmental Specification Development in Multi-axis Shock and Vibration Testing," arXiv:2404.06565, 2024. <https://arxiv.org/abs/2404.06565>. Read in part.

```{=typst}
]
```
