---
# Filled in by the editors at publication.
id: "2026-028"
version: 1
date: "2026-12-24"
doi: "10.5281/zenodo.25618636"
doi_latest: "10.5281/zenodo.25618635"
note: First published.

# Filled in by the authors.
title: "What a 3 dB Margin Does to Stress, and How Several Events Combine by Damage, in a Multi-Shaker Random Specification: A Simulation Study"
type: Research Article
evidence: simulator
evidence_note: "Derivations and open-loop calculations on linear models of a box-and-component structure and of benchmark frames, with exact frequency responses and no measurement noise. No controller was run and no hardware test was made."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: ["Conceptualization", "Methodology", "Software", "Validation", "Formal analysis", "Investigation", "Data curation", "Visualization", "Writing: original draft", "Writing: review and editing"]
implemented_in: "Hertzforge's Specify package, in development and not yet public when this version was published (https://github.com/Hertzforge/Hertzforge). A later version of this article will name the release that carries it."
benchmarks: "Frames made by the generator of the Hertzforge Open Benchmark Set: MIMO Random Suite, version 0.2 (DOI 10.5281/zenodo.24310742). The set's scored runs were not made."
abstract: >
  A random vibration specification for several shakers is a matrix: a level at each control, and a
  coherence and phase between each pair. Two operations on that matrix are examined here by
  derivation and by simulation on linear models, open loop, with no hardware: adding a margin, and
  combining the events of a service life into one shorter test. Multiplying the whole matrix by one
  factor changes every mean-square stress by that factor, whatever the mismatch between field and
  laboratory. Raising the levels by 3 dB and leaving the cross terms as numbers, which is the literal
  wording of the time-compression step of MIL-STD-810H Method 527.2 Annex E, raised the median stress point by
  1.46 dB on one model and 2.76 dB on the other, with a regularized drive estimate and more controls
  than drives. An exact 3 dB in the change is not 3 dB over the field: with that margin
  and more controls than drives, the level that 95 percent of stress points reached was, in the mean
  over trials, between 10.5 dB below the field and 3.8 dB above it.
  For events that differ in level, averaging the matrices by time and then compressing, as the annex
  does, gave less damage than the events run one after another in the same setup: a median of 2.2 to
  2.9 dB low in equivalent level over 40 simulated missions. A damage-weighted sum of the event
  matrices is never low for narrowband damage in a linear structure, compared with running each
  event's own matrix in the same setup. It is high instead, by an amount that grows with the
  number of like events: 2.2 dB for two and 7.3 dB for ten at a fatigue exponent of 7.5. Several
  expectations failed: one factor on the whole matrix was not the only change that gives the stated
  margin, damage taken over all directions was no better than damage taken axis by axis, and a margin
  stated on predicted stress did not spread less. As expected, a cap on each axis did not limit stress.
---

## Summary

A specification for a random vibration test with several shakers is a table of numbers at each
frequency, the **spectral density matrix**. Its diagonal holds the level at each control. The other
entries, the **cross terms**, hold the coherence and phase between each pair of controls. This
article asks two questions about it. If a margin is put on the control levels, does the stress in
the test article rise by the same margin? And if a service life is made of several events, how
should their matrices be combined into one shorter test that uses the same fatigue life?

Everything here is derived or simulated, on linear models, open loop. No hardware was tested.

What held:

- **One factor on the whole matrix is exact.** Every mean-square stress changes by that factor,
  even when the laboratory setup does not match the field.
- **Raising the levels and leaving the cross terms alone is not the same margin.** For 3 dB asked,
  the median stress point rose 1.46 dB on the box model and 2.76 dB on the frames, with a
  regularized drive estimate and more controls than drives. The size depends on the regularization
  weight and on the setup.
- **A margin adds to whatever is already there.** With 3 dB on the controls, 95 percent of stress
  points reached 3.76, -10.52, -0.11 and -1.42 dB relative to the field in four cases with 24 controls and
  12 drives (means over trials). With no margin they
  reached 0.76, -13.52, -3.11 and -4.42 dB.
- **Averaging by time reads low in damage.** The annex's average gave medians of -2.2 to -2.9 dB of
  equivalent level over 40 simulated missions, and 39 of the 40 had a point more than 1 dB low.
- **A damage-weighted sum is never low,** for narrowband damage in a linear structure, compared with
  running each event's own matrix in the same setup. It does not make up for a laboratory mounting
  that differs from the field. Its cost is an excess that grows with the number of like events.
- **A cap on the spectral density of each axis is not a limit on stress** for a combined matrix, as
  expected.

What did not hold:

- One factor on the whole matrix is not the only change that gives the stated margin.
- A margin stated on predicted stress did not spread less from trial to trial.
- Damage taken over all directions was no better than damage taken axis by axis.
- An exact bound on what a margin can do was too wide to use in the laboratory setups.

## 1. Two Operations on a Reference Matrix

The **reference** is the matrix that the controller is asked to reproduce at the control gauges. It
is usually built from field records, and two operations come near the end of that work.

**Margin** is added so that the test is more severe than the expected environment. Published margins
for random vibration are 3 dB for qualification in NASA-STD-7001C and GSFC-STD-7000B
[@nasa7001c; @gsfc7000b], and 6 dB above acceptance in SMC-S-016 [@smcs016]. Those documents state
the margin as a change in level on a spectrum.

**Combination and compression** turn a service life into one test. The events of a mission differ in
level, in shape, in duration, and in how the axes move together. Compression replaces a long exposure
by a shorter one at a higher level.

Method 527.2 of MIL-STD-810H, Annex E, has the one worked procedure in a standard for several shakers
that was found in the searches behind the companion survey [@specsurvey2026]. Four of its ten steps
matter here [@mil810h2022, Method 527.2, Annex E]:

- **Step 6** averages the matrices of the runs, weighted by the time each condition takes in the
  mission.
- **Step 8** raises each level to the highest root-mean-square (rms) level any run showed on that
  axis and shortens the time to match, "while not modifying the cross-spectral density terms". The
  time follows an inverse power law with a default power of 7 on rms level.
- **Step 9** brings the axes to one test time, with advice to stay within 3 dB of the largest field
  level.
- **Step 10** adds 3 dB by default "while keeping the phase and ordinary coherence the same", without
  exceeding the envelope of the measured levels by more than 3 dB.

Steps 8 and 10 describe different operations on the cross terms. **Coherence** runs from 0 to 1 and
says how much of the motion at one control is linearly related to the motion at another; it is the
squared size of the cross term divided by the product of the two levels. Raising both levels by 3 dB
with the cross term untouched therefore cuts the coherence to a quarter.

Statistical limits and envelopes on the matrix are the subject of a companion article
[@speclimits2026], and choosing cross terms when only levels are known is outside this one.

## 2. What Is Already Published

**Scaling a matrix.** Cap, Tipton and Smallwood gave the scaling that raises levels while keeping
coherence and phase [@cap2010]. Behling and co-authors raise a whole laboratory matrix by one factor
until predicted peak stress, rms stress and fatigue damage cover the worst flight event. In their
simulated case that led to "a 59 times over-test in fatigue and about a 2 times over-test in peak and
RMS stress" [@behling2026]. Jacobs-O'Malley notes that unknown cross terms can be chosen to maximize
the response as a form of margin [@jacobsomalley2014]. Beale and Ennis found the rms stress within
3 dB of the field value at 85.5 percent of locations for one model with the same boundary in field
and laboratory [@bealeennis2025]. Whether a margin on the matrix is the same margin in stress was not
found in the searches recorded.

**Damage for one axis.** Miner's rule adds the damage of successive cycles, and Basquin's law makes
the damage of a cycle proportional to its stress amplitude raised to a **fatigue exponent**, written $b$ here. The fatigue damage spectrum applies both to a row of simple oscillators [@halfpenny; @lalanneweb]. MIL-STD-810H reports 7.5 as the exponent used historically for random vibration, and
says that the increase used to shorten a test should generally not exceed 2 on stress or 4 on
spectral density [@mil810h2022, Method 514.8, Annex A]. NATO's AECTP-200 and the French NORMDEF 0101 also
give 2 on stress or response, and the French document calls the rule very arbitrary
[@aectp200; @normdef0101].

**Damage for several axes.** Three published lines of work bear directly on Section 6:

- Aimé and co-authors sum a multi-axis damage spectrum over several loads and find one shorter test
  matrix that matches it. They scale a density in time by $(T/T^*)^{2/b}$, with $T$ the service time and
  $T^*$ the test time [@aime2024]. Two journal papers by the same group were read only as abstracts
  [@aime2024b; @aime2025].
- Proner and Mucchi drive one oscillator with every axis together, coherence and phase included
  [@pronermucchi2025; @pronermucchi2025b].
- The same authors tested a rule for several events [@pronermucchi2026]. The damage spectra of the
  events are added, coherence and phase are set to averages weighted by the damage of each event, and
  the levels are adjusted until the test reaches the total. On notched beams under four three-axis
  road loads the median life was 1228 seconds against a target of 1232. It was 844 seconds with a
  separate damage spectrum for each axis and uncorrelated axes, and 769 seconds with the spectrum of Aimé and
  co-authors. The comparison was made by the authors of the rule, on one type of specimen on a moving base.

Both damage spectra match oscillators on one moving base, and not the stresses in an article driven
at several points [@specsurvey2026]. The rule of Proner and Mucchi [@pronermucchi2026] was not run in the studies below. It
is the baseline that the planned follow-up has to include (Section 9).

## 3. Models, Setups and Scores

### 3.1 Two Kinds of Structure

**The box model** is a brick finite element model of the Box Assembly with Removable Component, a
small bolted aluminum structure shared by the structural dynamics community as a common test article
[@rohe2019]. In the field, the component sits on its box, which is free in space and driven by forces.
All modes have 1 percent damping.

**The frames** are beam structures made by the generator of the Hertzforge Open Benchmark Set
[@obs2026; @obsdata2026]. In the field, each frame is mounted on a flexible host.

The models are linear, their responses are exact, and no loop was closed. The two studies used the
models differently, as @tbl-setups shows.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Item | Margin study | Damage study |
|---|---|---|
| Box model, field | 12 forces at the box corners | forces at random places on the box |
| Box model, laboratory | component on a fixture plate, 12 drives | component on a rigid base, three translations |
| Box model, stress | von Mises, 400 elements | six components, 300 points |
| Frames | 10 structures, suspended in the laboratory | 5 structures, mounts on a rigid base |
| Frames, stress | 69 to 75 points | beam stress in 93 to 99 elements |
| Band | 100 to 2,000 Hz (box), 20 to 2,000 Hz (frames) | 20 to 2,000 Hz |
| Cases | 20 trials (box), 10 structures (frames) | 330 runs, 180 of them the headline missions |

: The models as each study used them. The margin study is in Sections 4 and 5, the damage study in Section 6. Simulated, linear, open loop. {#tbl-setups}

```{=typst}
]
```

### 3.2 From the Reference to the Drives

A laboratory does not apply the reference. It estimates drives that should produce it. With $Z$ the
matrix that turns control motion into drives, the drive matrix is $Z S Z^{\mathrm{H}}$, where $S$ is the reference
and $^{\mathrm{H}}$ is the conjugate transpose. Two estimates are used here:

- The **plain inverse** is the least-squares inverse of the frequency response, with nothing to
  restrain it.
- The **regularized** estimate is Tikhonov's, which penalizes large drives. Its weight is 0.001
  of the largest squared gain at each frequency line.

The difference matters most where the frequency response is nearly singular, which the **condition
number** measures. With 24 controls and 12 drives its median was 46,549 on the box model and 22 on
the frames. Schultz found large errors in estimated forces above 1000 [@schultz2019]. Plain-inverse numbers on the box
model are therefore given as the limit of an unrestrained calculation, and the regularized numbers
lead.

Three setups were run in the margin study: the field structure itself, where the reference can be met;
the laboratory with 12 controls and 12 drives; and the laboratory with 24 controls and 12 drives, where
it cannot be met exactly. The third is the headline case, and results are for it unless the text says
otherwise.

### 3.3 Scores

- **Margin study.** The score is the change in rms stress, or the rms stress relative to the field, over the
  whole band, in dB. Percentiles are taken over stress points in each trial, and the number
  given is the median over trials. One result uses third-octave bands and says so.
- **Damage study.** The score is the error in **equivalent level**, $(20/b)\log_{10}$ of test damage over
  service damage, in dB. Zero is equal damage and a negative number is an under-test. Damage comes from
  the stress over the whole band. It is computed with Dirlik's formula, which estimates the
  damage of rainflow-counted cycles from four moments of the stress spectrum, as described in a later review
  he co-wrote [@dirlikbenasciutti2021]. The formula was first given in his thesis, which was not read for this article [@dirlik1985]. Service damage is summed over events by Miner's rule. The worst of the
  stress components stands for the point. Except in Section 6.7, service damage means the events run one after
  another, each with its own matrix, in the same setup as the test. A difference in mounting between field
  and laboratory is not in these numbers.

The ruling that whole-band stress governs studies of this kind, with third octaves beside it, was made
on 2026-12-23, after both studies had run.

### 3.4 What Was Expected

The margin study wrote its hypotheses and their limits before the runs. @tbl-hyp gives them with
their verdicts.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Hypothesis | Refuted if | Verdict |
|---|---|---|
| One factor on the whole matrix gives the stated change everywhere, and is the only way that does | off by 1e-6 dB, or another way comes within 0.1 dB at every point | First part: derived; the 1e-6 dB limit was missed through rounding (9.0e-6 dB in rms stress). Second part: refuted |
| A margin unequal by axis lowers rms stress somewhere | under 1 percent of points fall | Mixed: with 24 controls, met on the box model with the plain inverse only; with 12, met on both models with the plain inverse only. These are for margins of 3, 1.5 and 0 dB. For 3 dB on one axis alone, 12 controls, it was also met on the frames with the regularized estimate (1.1 percent) |
| The 3 dB cap makes stress rise by less than asked | 5th percentile within 0.5 dB of the ask | Held once compression and margin together pass the cap |
| A margin set on predicted stress lands more evenly from trial to trial, with a model 2 percent off in frequency | the spread is not smaller | Not supported |

: Hypotheses of the margin study, written before the runs. Simulated. {#tbl-hyp}

```{=typst}
]
```

The damage study wrote down five expectations before the runs, without stating what would refute them.
@tbl-exp gives them.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Expectation | Verdict |
|---|---|
| One event compressed by one factor has no error anywhere | Held (largest error 3e-13 dB) |
| Damage axis by axis, with averaged coherence, is within 1 dB in the median and spreads by several dB, low at some points | Median held; the spread was smaller, 0.9 to 1.7 dB |
| Damage over all directions spreads less | Not supported |
| The damage-weighted sum is never low | Held for narrowband damage, against the events run in the same setup |
| Caps set axis by axis miss cases where stress is exaggerated | Held, and at 100 to 1 it follows from arithmetic |

: Expectations of the damage study, written before the runs. Simulated. {#tbl-exp}

```{=typst}
]
```

### 3.5 Software

For the annex method, the drive estimates and the finite element solution, the studies used a pre-release
working state of Hertzforge's Specify package. The package was in development and not yet public when this
version was published. The behavior described here is that of the pre-release state and may differ in the
release, which a later version of this article will name.

## 4. A Margin on the Matrix and the Change in Stress

### 4.1 One Factor on Everything

Let $a = 10^{m/10}$ for a margin of $m$ dB. If the reference goes from $S$ to $aS$, the drive matrix goes from
$Z S Z^{\mathrm{H}}$ to $a$ times itself. The mean square of any linear response, and the mean-square von Mises stress
[@segalman1998], is a fixed linear function of the drive matrix. Every one of them changes by
$a$. $Z$ may come from another mounting, be regularized, or be wrong; it cancels.

The conditions are that the structure is linear and that the drive estimate does not depend on the
reference or scales with it. A fixed drive limit, a fixed noise floor or a cap breaks them.

On both kinds of structure the change was 3.00 dB at every point. The largest departure at a single
frequency line was 0.029 dB, at a condition number of 3.9e9. It is rounding: a factor of exactly 2,
which a computer applies without rounding, gave no error.

### 4.2 It Is Not the Only Way

The study expected this to be the only change that gives the stated margin everywhere. That is true of
the drive matrix. It is true of the reference only when there are no more controls than drives.

With 24 controls and 12 drives, part of the reference is discarded by the drive estimate. An
independent review of the study, made by a separate AI session and called the reviewer below, built references
that differ in that part. Their control levels rose by
3.15 to 15.85 dB while stress rose by exactly 3.01 dB, a factor of 2, at every point. A control display can therefore
show a change that no response shares.

On a finite set of points the expectation also failed. On one frame, raising the levels 6 dB while
raising the coherence came within 0.051 dB of the ask at every stress point, with the plain inverse.

### 4.3 Raising the Levels and Leaving the Cross Terms

Raising each autospectrum and leaving the cross terms as numbers is the literal wording of Step 8, applied here
with the same raise on every control. It equals adding independent noise at each control, so for a fixed linear drive estimate, Tikhonov's
included, it never lowers a response.

It does not give the stated margin when controls are correlated. The matrix of coherences and phases
has eigenvalues, each belonging to a pattern of motion across the controls. For a pattern with
eigenvalue $u$, the change is $1 + (a - 1)/u$. Patterns in which the controls move together have $u$ above 1
and gain less than the ask. Patterns that nearly cancel at the controls have $u$ far below 1 and gain far
more. Which of them reach the stress depends on the drive estimate.

![Simulated. Change in rms stress over the whole band when 3 dB is added in twelve ways, with 24 controls and 12 drives. Markers are the median stress point; bars run from the 5th to the 95th percentile of points; each is the median over trials. Filled squares with solid bars: regularized estimate. Open circles with dashed bars: plain inverse. Ways not run with the regularized estimate are marked.](figures/fig_ways.png){#fig-ways fig-alt="Two panels, box model and frames, with twelve ways of adding 3 dB on the vertical axis and change in rms stress on the horizontal axis. Only scaling the whole matrix sits exactly at 3 dB for both drive estimates on both models."}

@fig-ways shows the result. For 3 dB asked with the regularized estimate, the median stress point rose
**1.46 dB on the box model and 2.76 dB on the frames**. The range over trials was 0.97 to 2.12 dB and
1.94 to 3.06 dB. The size depends on the regularization weight. From a weight of 0.0001 to one of 0.01 the
median ran from 1.66 to 0.99 dB on four trials of the box model, under the 3 dB asked in every trial. On three
frames it ran from 3.15 to 2.39 dB, from just over the ask to under it.

Two qualifications belong with those numbers:

- **The plain inverse gives a different answer.** On the box model it gave a median of 11.50 dB. That
  is a product of an unrestrained inverse at a condition number in the tens of thousands, and not a size to
  carry to a test. On the frames it gave 3.25 dB.
- **Whether the change is over or under the ask depends on the setup,** as well as on the weight. With 12 controls and 12 drives, regularized, the median was
  2.46 dB on the box model and 3.50 dB on the frames.

A drive method that reads only the levels and ignores the cross terms gives exactly 3 dB when all
levels rise equally, because it sees a uniform margin. The derivation above does not cover such a method. When the reviewer raised
levels unequally by 0 to 6 dB, some response fell in all 200 random cases, by up to 7.7 dB.

### 4.4 A Margin on Some Controls Only

A program may ask for more margin on one axis than on another. The usual way keeps the coherence and
phase and scales the levels, so the matrix becomes $D S D$ with $D$ diagonal.

For two controls the range over all possible responses has a closed form. With $d = 10^{m/20}$ on one
control and coherence $g$ between the two, the largest and smallest ratios have product $d^2$ and sum
$(d^2 + 1 - 2dg)/(1 - g)$. For 3 dB on one control the change in a response lies between -0.61 and
+3.61 dB at a coherence of 0.5, and between -3.06 and +6.06 dB at 0.9 (@fig-two).

![Simulated check of a formula. Range of the change in any linear response when one of two controls is raised by 3 dB (solid lines) or 6 dB (dashed lines), against the coherence between them. Filled circles and squares are the largest computed change; open triangles are the smallest. Lines are the closed form.](figures/fig_one_of_two.png){#fig-two fig-alt="Four curves against coherence. The two upper curves rise and the two lower curves fall below zero as coherence approaches one."}

In the simulations the margins were 3, 1.5 and 0 dB on the three axes, in three rotations. Two scores
give two answers:

- **Whole band.** With the plain inverse on the box model, 4.1 percent of stress points fell. With the
  regularized estimate none did, and on the frames the share was 0.05 percent with either estimate.
  With 24 controls, the hypothesis that more than 1 percent of points fall therefore held on one model,
  with the plain inverse only. With 12 controls and 12 drives and the plain inverse it held on both: the
  shares were 11.1 percent on the box model and 2.3 percent on the frames, the second from 2 of 30 cases.
  With 3 dB on one axis and nothing on the others, regularized, the shares were 0.07 percent (box model) and
  0.83 percent (frames) with 24 controls, and 0.80 and 1.10 percent with 12. The last passes the limit, from 7
  of 30 cases on 6 of the 10 frames, and no point of those frames fell by more than 0.40 dB.
- **Third octaves.** Counting each band at each point, 1.2 to 9.5 percent of cases fell with 24 controls and
  12 drives, on both kinds of structure and with both estimates. With 12 controls and 12 drives the shares
  were 1.8 to 11.4 percent.

The usual outcome was a rise between the smallest and the largest margin asked. For 3, 1.5 and 0 dB on
x, y and z, regularized, the median stress point rose 1.19 dB on the box model and 1.26 dB on the
frames.

In the author's experience a request for a different margin by axis can mean either of two things: a margin
wanted on that axis's response, or field data for that axis that are less certain. The two call for different
treatment. Unequal margins on the control levels do not deliver the first, as the results above show, and the
second belongs in the limit for that axis and not in a margin.

### 4.5 A Bound That Is Exact and Too Wide

At one frequency line, the change at every point lies between the smallest and the largest generalized
eigenvalue of the two drive matrices, the one before the margin and the one after. The bound held
wherever it could be computed. For margins of 3, 1.5 and 0 dB, with the plain inverse and 24 controls, it ran in the
median from -69 to +61 dB on the box model. On the frames it was narrow only where the reference can be met,
-2.0 to +4.8 dB; in the laboratory it had no useful lower end. As a general check on a margin it is not
supported.

### 4.6 When the 3 dB Cap Acts

The behavior described here is that of the pre-release working state of the package that the studies used
(Section 3.5). There, the annex method of Specify, the Hertzforge package for deriving test specifications,
held each channel to 3 dB above its highest measured level, in overall rms and at each frequency line, unless
the user recorded a reason for going past it. Its report named each channel that was held, said that the
channel carried less than the compression and margin asked for, and gave the number of lines held.

@fig-cap shows what this does to stress. Five simulated records with levels scattered by 2 dB
(standard deviation) were averaged, compressed with an exponent of 7, and given a margin, using the
package's code.

![Simulated. Change in rms stress over the whole band against the compression and margin asked, with the 3 dB cap acting. Filled circles with solid lines: the reference can be met. Open squares with dashed lines: laboratory, 24 controls and 12 drives, plain inverse. Bars run from the 5th to the 95th percentile of points. Dotted line: as asked.](figures/fig_cap.png){#fig-cap fig-alt="Two panels. Stress rises as asked up to about 3 dB and then stays near 3.6 to 3.7 dB however much more is asked."}

- A margin of 3 dB alone, or a compression of 10 to 1 alone (2.86 dB), passes in full.
- Compression of 10 to 1 with a 3 dB margin asks for 5.86 dB. The median stress point rose
  **3.60 dB on the box model and 3.65 dB on the frames**, with the plain inverse. The cap was not run with the
  regularized estimate.
- Once every line is cut, any larger request returns the identical reference.

The 3.6 dB depends on the 2 dB scatter chosen for the records. The cap also works channel by channel,
so the margin becomes unequal between channels and the change in stress spreads.

### 4.7 Raising the Drives Without Controlling Again

Some tests reach full level by scaling the drives. If the structure's damping rises with level, the
stress then rises by less than the drives. This was not simulated as a level-dependent structure. A
change was imposed by hand on every mode: damping up by 13.8 percent and frequency down by 0.42
percent. Arithmetic for one lightly damped mode then gives 2.49 dB for 3 dB on the drives, and
2.11 dB for a larger change (damping up 27.5 percent, frequency down 1.28 percent).

It is not a general result. The same imposed changes in the laboratory setup with 24 controls and the
plain inverse gave medians of 3.06 to 3.35 dB, more than the margin.

## 5. A Margin Is Not a Level Over the Field

Section 4 is about change: the same test, with and without the margin. A qualification needs something
else, a level relative to what the structure saw in service.

@fig-field puts the two side by side. The score is the level over the field that 95 percent of stress
points reach, averaged over trials.

![Simulated. Level of rms stress over the field, whole band, that 95 percent of points reach, with 24 controls and 12 drives. Open circles with dashed bars: no margin. Filled squares with solid bars: 3 dB on the controls. Markers are means over trials; bars run from the lowest to the highest trial.](figures/fig_over_field.png){#fig-field fig-alt="Four pairs of markers. In each pair the filled square lies 3 dB to the right of the open circle. Only the box model with the plain inverse passes 3 dB over the field in the mean."}

```{=typst}
#block(breakable: false, width: 100%)[
```

| Case | No margin | Margin of 3 dB |
|---|---|---|
| Box model, regularized | -13.52 | -10.52 |
| Box model, plain inverse | 0.76 | 3.76 |
| Frames, regularized | -4.42 | -1.42 |
| Frames, plain inverse | -3.11 | -0.11 |

: Level over the field, in dB, reached by 95 percent of stress points, without a margin and with 3 dB on the controls; mean over trials. Simulated, whole band. {#tbl-field}

```{=typst}
]
```

The margin added its 3 dB every time. What is left is the mismatch between field and laboratory: the
structure is mounted differently and driven at different places. In one case of the four the 3 dB was
reached, in the mean and in 11 of 20 trials. With 12 controls and 12 drives the 3 dB was reached in the mean in
two cases of four, both with the plain inverse: 8.69 dB on the box model (16 of 20 trials) and 8.37 dB on the
frames (10 of 10). With the regularized estimate the means were -10.18 and -0.29 dB. The sizes belong to these mountings.

### 5.1 Stating the Margin on Predicted Stress

An alternative is to raise the whole matrix until a model predicts 3 dB over the field at 95 percent of
stress points. @fig-where compares three places to state the margin.

![Simulated. Level of rms stress over the field, whole band, that 95 percent of points reach when 3 dB is stated in different places. Each marker is one trial. Circles: plain inverse. Crosses: regularized estimate. The exact-model row is 3 dB by construction.](figures/fig_where_to_state.png){#fig-where fig-alt="Two panels of dots. Stated on the controls the results sit well below 3 dB in most cases; stated on predicted stress they center near 3 dB."}

With a model 1 or 2 percent off in frequency and 24 controls, the mean landed between 2.82 and 3.49 dB for the
3 dB asked, on both models and with both estimates. With 12 controls it landed between 2.99 and 4.23 dB. That holds under a condition no laboratory meets: the
model was given the true field forces and exact mode shapes. The result measures how fast the method degrades as frequency and
damping go wrong, and it is a best case.

**The spread did not improve.** The hypothesis was that the result would vary less from trial to trial
than with a margin on the controls. Of eight cases (two models, two drive estimates, 12 or 24 controls),
one could be told apart from no difference. The hypothesis is not supported.

The method can also be costly. With an exact model and the regularized estimate on the box model, lifting the lowest 5
percent of points to 3 dB took 16.5 dB on the reference and left the mean point 10.5 dB over the field.

## 6. Combining the Events of a Mission by Damage

### 6.1 One Event

Let an event have matrix $S$ and service time $T_e$, and let the test last $T$. Multiplying the whole matrix
by $(T_e/T)^{2/b}$ gives equal damage at every point of a linear structure and leaves coherence and phase
as they were. This is the published time scaling of Aimé and co-authors [@aime2024, equation 7]. In the
simulations the largest error was 3e-13 dB.

Compression alone is therefore no difficulty. The question is what to do with events whose matrices
differ.

### 6.2 No Single Matrix Matches Different Events Everywhere

Take two events of equal level and duration on two axes, one moving along +45 degrees and the other
along -45 degrees. For any single matrix, the levels in two perpendicular directions add to the same
total, whichever pair is chosen. The damage-equivalent levels wanted along the two diagonals and along the
two axes do not: they differ by a factor of $2^{1 - 2/b}$, which is 2.2 dB at $b = 7.5$. One matrix set
midway is wrong by 1.1 dB at best.

So for exponents above 2 no single stationary matrix can, in general, match the damage of several
different events in every direction. Running the events one after another, each with its own matrix,
does match it in the same setup, by Miner's rule and linearity, with one time ratio for all of them. That needs a controller that can change its
reference during a run.

The author would accept a schedule of several matrices in one run in place of one combined specification.
Whether laboratories in general would is not settled practice. It is an open matter for tests with several
shakers.

### 6.3 The Average by Time

The average of Step 6 weights each event's matrix by its share of the time. Damage goes as a power $b/2$ of the
spectral density, above 1 for any exponent over 2. The average of a set of levels is never above
their average taken in that power, so averaging first and compressing afterwards under-counts events
that are short and loud.

Two examples, by arithmetic at $b = 7.5$:

- Two records of equal length, 6 dB apart: the average is 1.24 dB below the damage-equivalent level.
- A record at four times the rms level for 1 percent of the time: the average is 6.1 dB below it.

The package's annex method, in the pre-release working state that the studies used, averaged the records by time and
applied the time ratio to the average. The independent review ran it on 40 of the simulated missions of Section 6.5, at 10 to 1 with
no margin. It read low in all four groups, with
**medians of -2.2 to -2.9 dB**. The lowest point was at -11.2 dB, and 39 of the 40 missions had a point
more than 1 dB low (@fig-rules, last column). Those runs were made by the reviewer and have not been
repeated by a second party.

This is a property of the averaging and not a coding error. With the cap waived, the result equals the
average times $(T_\mathrm{life}/T)^{2/b}$, $T_\mathrm{life}$ being the whole service time, to 1.1e-13. The annex does not discuss
what the average by time does to damage. Its remark that working with mean levels "is intended to avoid excessive
conservatism" concerns a different choice: the mean spectrum in place of the mean plus one standard
deviation [@mil810h2022, Method 527.2, Annex E].
Its default 3 dB is assigned to other causes, such as differences across a fleet.

```{=typst}
#block(breakable: false, width: 100%)[
```

### 6.4 The Damage-Weighted Sum

The alternative is to scale each event's matrix to the test time first and then add:

$$ S = \sum_e \left(\frac{T_e}{T}\right)^{2/b} S_e $$

```{=typst}
]
```

It keeps every cross term, needs no model, and is always a valid matrix, because it is a sum of valid
matrices with positive weights.

**It is never low, for narrowband damage in a linear structure.** The comparison is with the events run
one after another, each with its own matrix, in the same setup. The proof assumes stationary Gaussian
vibration, a fatigue exponent of 2 or more, Miner's rule with no endurance limit and with the material's exponent used in the weights, and one fixed
linear path from the reference to the stress, the same for every event and for the test. A cap, a drive limit or a
change to the cross terms made after the sum breaks that path. The result is for one stress component at a time, and
so for each of them. The events may
differ in spectral shape, and any number of controls and any cross terms are allowed.

For a stress with mean square $x$ and mean-square rate $y$,
narrowband damage per unit time is proportional to $y^{1/2} x^{(b-1)/2}$. Let $x_e$ and $y_e$ be those
quantities for event $e$ after scaling by $(T_e/T)^{2/b}$. The service damage is then proportional to the
sum over events of $y_e^{1/2} x_e^{(b-1)/2}$, and the test damage to the same expression in the sums of
$x_e$ and $y_e$. By the Cauchy-Schwarz inequality the first is at most $(\sum_e y_e)^{1/2}$ times
$(\sum_e x_e^{b-1})^{1/2}$. For $b$ of 2 or more, the second factor is at most $(\sum_e x_e)^{(b-1)/2}$. The time
factor is the published one [@aime2024]. The covering property was not found in the searches recorded.

The proof covers the narrowband damage formula. That formula is the damage of a narrowband stress; for a
wideband stress the property is not proven and rests on the checks below. Nor does the proof cover a
laboratory mounting that differs from the field (Section 6.7).

In 330 simulated runs the lowest narrowband error was +0.01 dB. Dirlik's formula put the lowest at
-0.25 dB. Rainflow counts of simulated stress histories at four of the lowest points gave +0.04 to +0.53 dB, two of them
within about 1.5 standard errors of zero, so no under-test was shown there.

**Its cost is excess, and the excess grows with the number of events.** Take N events with the same
matrix that share the service time equally. The right answer is that matrix, scaled for the time ratio.
The sum is $N^{1 - 2/b}$ times as large. At $b = 7.5$ that is 2.2 dB for two events and 7.3 dB for ten
(@fig-growth).

![Arithmetic, not a simulation run; no simulated or measured data. Excess of the damage-weighted sum over the damage-equivalent level when N events have the same matrix and equal shares of the time, for three fatigue exponents. Triangles, dotted: 4. Circles, solid: 7.5. Squares, dashed: 9.](figures/fig_growth.png){#fig-growth fig-alt="Three rising curves against the number of like events from 1 to 20. At exponent 7.5 the curve passes 2.2 dB at two events and 7.3 dB at ten."}

In the simulated missions of the next section the sum was high by a median of 1.6 to 2.6 dB in the four
groups, and by up to 4.4 dB. **Every one of those missions had four events,** with levels scattered by
3 dB, so the study did not show the growth. In exploratory runs by the reviewer with two, four and eight events, coherent
family, the median excess was 1.16, 2.23 and 3.35 dB on the box model, 1.31, 1.87 and 2.94 dB on one frame and
0.74, 1.76 and 3.35 dB on another. Those runs have not been repeated by a second party. For events of similar level and direction the excess should be expected to grow
with their number, as in @fig-growth. It falls slowly as one event comes to do most of the damage. By
arithmetic for two events with the same matrix but for level, it is 2.2 dB when they do equal damage, 1.8 dB when one
does 90 percent of it and 1.1 dB when one does 99 percent.

The factor $N^{1 - 2/b}$ also limits the excess in mean-square stress for events that are not alike. It
does not limit the excess in damage. With two events far apart in frequency, at 20 and 2,000 Hz, the
reviewer found an excess of 4.87 dB in equivalent level, where the mean-square limit is 2.21 dB.
The excess in damage is therefore bounded only for a given number of events in a given frequency band, and the
bound widens with both.

Two rules of use follow:

- **Add over events, not over records.** Several records of one event are averaged first. Otherwise the
  result depends on how many records were taken.
- **State the excess.** At each control, the damage-equivalent level is the sum over events of
  $(T_e/T)\, G_e^{b/2}$, raised to the power $2/b$, where $G_e$ is the event's level there. The distance of the
  combined level above it can be reported in dB for each control.

### 6.5 The Rules Compared on Simulated Missions

Each mission had four events lasting 1 to 100 hours. Levels were set so that the events do about equal
damage and then scattered by a normal 3 dB. A mission with one dominant event would hide the question.
There were two families:

- **Mixed:** each event is six forces drawn from three sources.
- **Coherent:** each event is one source at one place, so the base moves in one direction at each
  frequency. This family was added after one trial mission and before the main runs.

The headline set is 180 missions in three axes, 40 of each family on the box model and 50 of each on five frames,
with $b = 7.5$ and a life ten times the test. The field stress in these comparisons is the
stress of the component driven by the event's rigid base motion. The other 150 runs vary the exponent
and the number of axes.

Besides the sum, four rules are compared:

- **Damage axis by axis.** At each frequency line, each axis gets its damage-equivalent level, and coherence
  and phase come from the average by time.
- **Damage over all directions.** At each frequency line, the damage-equivalent level is found along each of
  many directions in space, and one matrix is fitted to them. With an oscillator on each direction this has the form of the
  published multi-input damage spectrum [@pronermucchi2025].
- **One axis at a time.** Each axis is tested alone at its damage-equivalent level.
- **Fit to stress.** A matrix is fitted to the damage at 20 stress points of an exact model and scored
  at the others.

The study also ran variants that are in `data/` and not discussed here. One, the sum lowered at each frequency
line until it touches the level wanted in some direction, had medians of 1.4 to 1.8 dB and a lowest narrowband
error of +0.01 dB. Its cover was checked on these missions and is not proven.

![Simulated. Error in equivalent level for rules that combine four events into one test, three axes, exponent 7.5, stress over the whole band. Markers are the median over missions of the median point; lines run from the lowest to the highest point in any mission. Filled circles, solid: box model, mixed. Open circles, dashed: box model, coherent. Filled squares, dash-dot: frames, mixed. Open squares, dotted: frames, coherent. The annex average was run on 40 of the 180 missions.](figures/fig_rules.png){#fig-rules fig-alt="Six groups of four vertical ranges. The damage-weighted sum lies above zero but for a lowest point of -0.14 dB, damage axis by axis and over directions lie near zero, one axis at a time lies slightly below, and the annex average lies below zero with ranges reaching minus 11 dB."}

**Damage axis by axis** had a median error of 0.4 to 0.6 dB, and 90 percent of points lay within a
width of 0.9 to 1.7 dB. Its lowest point was -1.1 dB. That low is a feature of the
random directions drawn and not a floor. For two events of equal level in opposed directions, where the
second has a share $w$ of the time, the rule is low along the second direction by $10\,(1 - 2/b)\log_{10}(1/w)$
dB: 2.2 dB for a half share, 7.3 dB for 10 percent and 14.7 dB for 1 percent. A three-axis example with phase-shifted
events of equal share gives 3.5 dB; no single lightly damped mode sees that case, which needs modes
that overlap in frequency. When the reviewer simulated opposed events of 100 hours and 1 hour,
the lowest points were -5.3 dB on the box model and -4.9 dB on a frame.

**Damage over all directions was no better.** The spread was narrower than axis by axis in 101 of 180
missions. The median difference was under 0.1 dB in every group, and in one group it went the other way. The expectation that it would narrow the
spread is not supported, on either kind of structure.

Those two rules were read line by line, with no oscillator. A fatigue damage spectrum passes the motion through
oscillators. With oscillators of amplification 10 the axis-by-axis rule had medians of 1.4 to 2.9 dB,
widths of 2.6 to 4.2 dB and a lowest point of -5.8 dB, and taking all directions was narrower in 95 of 180 missions.

**One axis at a time was low,** with medians of -0.2 to -0.7 dB and a lowest point of -4.9 dB.

**The fit to stress** narrowed the spread in 59 of 80 missions on the box model. On the frames, which
have many more modes, it did so in 36 of 100, and there it is not supported.

### 6.6 Caps and the Extreme Response

Shortening a test raises its level, so a check on exaggeration is needed. The caps in print are 2 on
stress and 4 on spectral density [@mil810h2022, Method 514.8, Annex A].

**A cap of 4 on each axis is not a limit on stress for a combined matrix.** At 100 to 1 and $b = 7.5$, the ratio of the test's
density on an axis to the highest event's cannot exceed $100^{2/7.5} = 3.41$ under the axis-by-axis rule.
The cap cannot act, whatever the mission. In the simulations stress passed twice its service value
somewhere in 68 of the 180 missions at that ratio.

**A cap over all directions missed none of them.** It also acted on nearly every mission, 179 of 180 at
30 to 1 and all of them at 100 to 1, so this is weak evidence that it is useful.

**An extreme response check has to look between the axes.** The extreme response spectrum gives the
largest response of an oscillator over the test. Taken on the three axes alone, it read below the largest
exceedance in stress in 65 of 180 missions (36 percent), by up to 1.6 dB. Taken over 103 directions, it did so in 3 of 180.

### 6.7 The Base Motion Left Out

The comparisons above take the event's rigid base motion as the truth. Against the stress in the box
structure itself, driving the component with three rigid translations gave a median error of -6.4 to
-6.7 dB, larger than the difference between most of the rules. The reviewer found the cause on 6 missions of
each family, whose medians were -6.83 and -5.90 dB. With the full motion of the feet applied, the stress
returned to within 0.32 dB. The loss is the part of the motion that three rigid translations cannot carry:
about 4.4 to 5.3 dB from the bending of the feet relative to one another, and about 1.5 dB from the rotations.
The size belongs to the structure. On the five frames together the medians were -2.6 and -1.8 dB, and on one of
them the stress was too high, by 1.6 and 1.2 dB. On another, where the median loss was 3.5 and 2.5 dB, adding
the rotations left 0.1 dB in both families.

The damage-weighted sum was not scored against the stress in the box structure. Its median excess on this
model, 2.3 to 2.6 dB, is smaller than the loss.

## 7. What This Means for Writing a Specification

These points follow from the results above, for linear structures.

- **State a margin as one value on the whole matrix.** Any other form should come with the predicted
  change in stress, because the control levels do not show it.
- **Report the margin and the level over the field as two separate lines.** The first is exact. The
  second depends on the mismatch between field and laboratory.
- **When compression and margin meet the cap, report what was asked and what was delivered.**
- **When events differ in level, do not rely on the average by time for damage.** A damage-weighted
  combination can be worked out beside the annex's average and the two compared. The pre-release working state of the package that the studies used had the average only.
- **Choose between the rules by which error matters more.** In the same setup the sum does not under-test narrowband damage, and it can be several dB
  high. Damage axis by axis is closer in the median and can be low without limit when
  events move in opposed directions. Events in turn have neither error in a linear structure in the same setup, if the
  controller can run them. None of these comparisons includes the loss from a different mounting (Section 6.7).
  **What this project recommends.** Where the controller and the schedule allow it, run the events in turn.
  Otherwise use the damage-weighted sum as the single specification and state its excess, because its error
  is toward over-testing and is bounded. Damage axis by axis is not recommended as a default, because it can
  under-test without a bound. This is a reading of the simulated results above and not a tested procedure.

In the pre-release working state of the package that the studies used, the annex method scaled levels with
coherence and phase held at every step, which departs from the literal wording of Step 8. Before the scaling, by
default, it set pairs of low coherence to zero, and it reduced the cross terms where the averaged matrix was not
positive definite. Its documentation described the scaling and these two changes; it did not say that the scaling
departs from the wording of Step 8.

## 8. Limits

- **Simulated only.** Linear models with exact responses, no measurement noise, no drive limit, no
  controller and no hardware. The field forces, spectra and coherences were drawn at random.
- **Two kinds of structure.** The derivations hold for any linear structure. The sizes in dB belong to these
  models, mountings and drive estimates.
- **Few independent structures.** Three rotations of one margin on one trial are not independent, and neither
  are cases that share a frame. The 180 missions reuse 40 sets of event durations in each family.
- **Fatigue model.** Miner's rule and one exponent, stationary Gaussian vibration, and the worst single stress component. No mean stress, no order effects and no
  multi-axial fatigue criterion. Dirlik's formula agreed with rainflow counts at 144 points, on the box
  model and one frame and for three of the rules, to 0.06 to 0.12 dB (standard deviation) and 0.39 dB at most.
- **The exponent has to be assumed.** At 100 to 1, designing with 7.5 when the material has 4 leaves the
  test 4.7 dB low in equivalent level; with 12 it is 2.0 dB high.
- **Checking.** The independent review of each study, made by a separate AI session and not by a second person,
  reran 7 of the 30 margin trials and 19 of the 330 damage runs and matched the saved results. The rest were checked against the saved files only.

## 9. Planned Work

A follow-up experiment is planned on combining records. It would compare the average, the
damage-weighted sum and the published method of Proner and Mucchi [@pronermucchi2026] on the same
missions, with the number of like events varied. It has not been run.

## Data Availability

The result tables behind every figure and table, and the code, are in this article's `code/` and `data/` folders.
`code/` holds the scripts of both studies, those of the independent checks, and the one that draws the seven
figures from `data/` alone; its README says which scripts need the Specify package. `data/` holds a row for each
trial of the margin study and for each mission and rule of the damage study, with every column described in its
README. The solved models, the stress spectra and the run logs are not included. The frames come from the
generator of the Open Benchmark Set [@obs2026; @obsdata2026]. The code is under the MIT license; the data under
CC BY 4.0.

## Contribution Statement

Kevin Cross is the sole author. He directed the two studies, their analysis and the independent checks.

## How This Was Made

AI tools were used in this work. The derivations, the studies' code and runs, the reading of sources, the
figures and the drafting of the text were done with Claude Code, an AI coding assistant running Anthropic's Claude Fable and Claude Opus models, under Kevin
Cross's direction. The independent reviewer was also an AI session. The author is responsible for every
word, number and line of code.

## Acknowledgments

The work rests on published methods credited where they are used: the matrix scaling of J. S. Cap, D. G.
Tipton and D. O. Smallwood, the multi-axis damage spectra of M. Aimé and co-authors and of E. Proner and
E. Mucchi, the von Mises formula of D. J. Segalman and co-authors, and the rainflow formula of T.
Dirlik. The computations use NumPy [@harris2020] and the figures Matplotlib [@hunter2007].

## References

Three of these sources were read as an abstract only [@aime2024b; @aime2025; @pronermucchi2025b], and one, the
thesis that first gave the rainflow formula, was not read [@dirlik1985]. The other published sources were read
in part or in full, apart from the two papers cited for software [@harris2020; @hunter2007].

::: {#refs}
:::
