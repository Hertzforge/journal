---
# Filled in by the editors at publication.
id: "2026-026"
version: 1
date: "2026-12-24"
doi: "10.5281/zenodo.25618632"
doi_latest: "10.5281/zenodo.25618631"
note: First published.

# Filled in by the authors.
title: "Cross Terms for a Multi-Shaker Random Test When the Specification Gives Levels Only: Zero, the Laboratory's Own, and Minimum Drive Compared by Stress. A Simulation Study"
type: Research Article
evidence: simulator
evidence_note: "Simulated only: linear finite element models, solved open loop at each frequency line, on one box-and-component model and 24 frame structures of the Open Benchmark Set generator (and, in a first stage, the same box model and 20 other frame structures). No control loop was run and no hardware test was made."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: ["Conceptualization", "Methodology", "Software", "Validation", "Formal analysis", "Investigation", "Data curation", "Visualization", "Writing: original draft", "Writing: review and editing"]
implemented_in: "Hertzforge's Specify package, in development and not yet public when this version was published (https://github.com/Hertzforge/Hertzforge). A later version of this article will name the release that carries it."
benchmarks: "Structures from the generator of the Hertzforge Open Benchmark Set: MIMO Random Suite, version 0.2 (DOI 10.5281/zenodo.24310742). The set's own problems and scores were not used."
contents: true
abstract: >
  A specification for a random vibration test with several shakers often gives a level at each
  control point and nothing about the coherence and phase between them. The controller still needs
  those cross terms. This article compares, in simulation, five ways to supply them: zero, the
  cross terms of the laboratory's own low-level identification run (the "buzz test"), those of
  independent drives, those that need the least drive, and the field's own as a reference. Each is
  judged by the stress it produces in the test article, against the stress in the field, as the
  laboratory mounting is made less like the field's. Everything is simulated and open loop, on
  linear models; no hardware was tested. With the mounting unchanged, the buzz test gave less
  stress error than zero cross terms on both model families at all four regularized or truncated
  drive estimates, by 0.3 to 8.7 dB over the whole band. The drive estimate set most of that
  range. Up to a 20 percent shift in mode frequency the buzz test stayed ahead or tied. In
  exploratory cases with the box model's mounting 3 to 30 times stiffer, zero cross terms gave
  less stress error at some settings with Tikhonov regularization and at none with truncation. All
  but one of those reversals needed the mean control level set on target at each line. No general
  point of reversal was established. The buzz test was not shown to be the best choice: in an
  exploratory comparison up to the same 20 percent shift, minimum drive did better wherever the
  drive estimate was truncated. Two gauges held back from control did not choose reliably between
  the options. Four of the six hypotheses written before the main study failed or were not
  supported on the whole-band score, and a fifth missed its mark in one case.
---

## Summary

A random vibration test with several shakers is controlled to a table of numbers at each frequency:
a level for every control point, and a coherence and a phase for every pair of control points.
Specifications often give the levels alone. Somebody, or some default in the software, then
chooses the rest. This article asks which choice leaves the stress in the test article closest to
what the field produced. All of it is simulated, on linear models, without a control loop.

What held:

- **The buzz test beat zero cross terms when the mounting was unchanged.** This was so on both
  model families, at all four regularized or truncated ways of computing the drives. Over the whole
  band the gain was 0.3 to 8.7 dB on the box model and 0.8 to 4.9 dB on the frames.
- **The way the drives are computed set the size of the gain.** On the box model, over the
  whole band, it moved the gain by more than 8 dB. A 20 percent shift of the modes moved it by less
  than 1 dB. Those figures are with the mean control level set on target at each line; without that they
  are about 6 and 2 dB. On the frames the shift mattered more: up to 3.1 dB with that setting and 3.7 dB
  without.
- **Zero cross terms needed more drive.** On the box model this was true in every trial
  with the mean control level set on target at each line, and without that in all but 15 of 4,608 trials up
  to a 20 percent shift.

What did not hold, or was not shown:

- **No general point of reversal was established.** The buzz test was expected to stop beating zero at
  some change of mounting that belongs to the structure. Out to a 20 percent shift it stayed ahead or
  tied, and where it tied depended on how the drives were computed. In exploratory cases with the box 3 to
  30 times stiffer, zero was ahead at some settings where large drives were penalized (Tikhonov
  regularization), by up to 0.7 dB over the whole band and 2.1 dB in third octaves, and at none where weak
  drive patterns were cut off (truncation). Those figures are with the mean control level set on target at
  each line. Without that, zero was ahead in no case over the whole band and in one in third octaves, by
  0.7 dB.
- **The buzz test is not shown to be the best choice.** Up to a 20 percent shift, minimum drive did better
  wherever weak drive patterns were cut off. That comparison was added after the results were read, so it
  is exploratory.
- **The gain did not shrink everywhere as the mounting changed.** Over the whole band it was smaller at a 20
  percent shift than with no change in 5 of the 8 combinations of family and drive estimate with the mean
  control level set on target, and in 7 of the 8 without. In third octaves it was smaller in all 8 either
  way. These counts were read after the runs and are exploratory.
- **Two held-back gauges did not choose reliably.** They picked a choice within 0.5 dB of the best in
  as few as 59 percent of cases on the frames.
- **A fixed 3 dB line marked nothing useful.** On the frames every choice was over it before the
  mounting changed at all.

## 1. The Missing Half of a Reference

### 1.1 Levels and Cross Terms

At one frequency line, the reference for a test with several control points is a square matrix. Its
diagonal holds the levels, the power spectral densities at the control points. Its other entries are
the cross spectral densities, called *cross terms* here. Each cross term carries a coherence, which
says how closely two points move together, and a phase, which says how one lags the other. With 6
control points there are 6 levels and 15 pairs. With 12 there are 12 levels and 66 pairs.

It is convenient to divide the levels out. The *coherency* of points $a$ and $b$ is

$$
\gamma_{ab} = \frac{S_{ab}}{\sqrt{S_{aa} S_{bb}}},
$$

a complex number whose squared size is the coherence and whose angle is the phase. A levels-only
specification gives every $S_{aa}$ and leaves every $\gamma_{ab}$ open. The entries cannot be chosen
one pair at a time without care, because the whole matrix has to describe a motion that can exist.
In a related simulated study on the same two kinds of model, coherences each set at their own upper
limit, with averaged phases, failed that condition at every line. Nor is there a safe direction to
err in: with levels and phase held, raising the coherence of one pair raises the response at some
places on the structure and lowers it at others (derived there, and simulated on both kinds of
model) [Cross-Limits].

Specifications do arrive in this form. One 2026 application paper reports that "Unfortunately, and
is often the case, Cross-Spectral Density (CSD) profiles were not provided" [Hale2026]. Another
calls the choice of a target matrix "an active area of research, with no established standards"
[Coletti2026]. In the author's test experience, a specification that did give cross terms was
seldom met on them, because the cross terms that arise in the laboratory setup differ from those
measured in the field or predicted; the usual substitute was the coherence of the laboratory's own
low-level run, the buzz test.

### 1.2 What Is Published

The companion survey covers the published choices in more detail [Cross-Survey]. They come down to
these.

**Zero, or nearly zero.** Method 527.2 of MIL-STD-810H lists reasons for setting coherence near zero, among
them missing phase data and different boundary conditions, and calls the choice typically conservative, and
possibly overly so near a frequency dominated by one mode [MIL810H]. A 2014 paper objects that "single-axis
tests are not truly single-axis, so the cross terms would not truly be zero" [JacobsOMalley2014].

**The laboratory's own.** Before a test, the controller drives every shaker at once at low level with
unrelated noise and measures how the structure responds. This run is often called a *buzz test*.
The coherence and phase seen between the control points in that run belong to the test article as it
is mounted in the laboratory. Schultz credits their use in a reference to Daborn
[Schultz2019, Daborn2014]. Schultz and Nelson write that cross terms "can be taken from the
coherence and phase of the system ID or buzz test" [SchultzNelson2022]. Hale and co-authors built
the matrix for a store on five shakers in this way [Hale2026]. NATO's AECTP-400 says, in the edition
read, that cross correlation coefficients "must be derived from the laboratory structure under test if
in-service data is not available" [AECTP400-421].

**Independent drives.** The drives, and not the control points, are made unrelated, with powers
chosen to reach the levels, and the structure sets the cross terms. Method 527.2 describes one form
[MIL810H]. Hunter and co-authors describe another, with drives coupled only as far as the levels
require [Hunter2018].

**Minimum drive.** The cross terms are those that reach the levels with the least drive power.
Smallwood derived the phases for least and most input [Smallwood2007], and Musella and co-authors
gave a form that keeps the matrix valid [Musella2018].

**A trade of error against drive.** Coletti and co-authors treat the cross terms as free and weigh
control error against input energy [Coletti2026]. That method was not tested here.

Comparisons are fewer. Schultz compared three targets on a simulated plate in an acoustic field: the
field's full matrix, independent drives and the buzz test [Schultz2019]. The buzz test "had the best
balance of response accuracy and low input forces in this case". He judged by gauges and force.

Coletti and co-authors compared their method with minimum drive and with the buzz test on hardware, four
shakers with up to 48 control channels [Coletti2026]. They call the buzz test the independent drives method
and define it by the coherence and phase of $\mathbf{H}\mathbf{H}^{H}$, as Section 3.4 does. Their method
gave "moderate improvements in control accuracy" over it, and at one level of input power both did better
than minimum drive in most frequency bins. They judged by error at the controls and drive energy.

They also cite an earlier paper by D'Elia and co-authors that compared cross terms near zero, a method of
independent drives and two forms of minimum drive. Only that paper's abstract was read for this work
[DElia2020]. Its first author's doctoral thesis, which says it is part of that paper, was read in part in
its place [DEliaThesis]. There the independent drives method solves for the powers of unrelated drives from
the specified levels. It is the independent drives of Section 3.4 and not the buzz test, although Coletti and
co-authors use one name for both. On a three-axis shaker with three drives, coherence set near zero needed
the most drive in two of three cases. In those two, independent drives needed 25 and 34 percent less and
minimum drive 29 and 31 percent less, in rms volts. In the third there was no significant difference.

A later chapter of the thesis is the nearest published work found to the comparison made here. A notched
beam on the same shaker was driven to the same flat level on each axis with several sets of cross terms. At a
point that was not a control, coherence near zero gave more acceleration than minimum drive or independent
drives. The thesis reports that "the two techniques which aim to minimize the total drives power (MDM and
IDM) tend to less stress also the specimen dynamic" (MDM is minimum drive and IDM independent drives). Stress
at the notch was reported for coherence near zero but not for those two. It ranked coherence near zero and
in-phase, coherent control in the opposite order to the acceleration. There was no field response to match,
the mounting was not varied, and the buzz test was not among the choices.

Rohe and co-authors did vary the mounting. They drove one component toward a measured field on a plate and on
three flexible fixtures, and compared strain estimated from a model [Rohe2019]. They did not compare choices
of cross terms.

No published comparison of the buzz test with zero cross terms by the stress in the article, and no
comparison of any of these choices by that stress over a range of mountings, was found in the searches
recorded for this work. Beale and Ennis list as an open question whether cross terms from the ground test
unit can be used in place of the field unit's [BealeEnnis2025].

Whether the field's own cross terms are worth reproducing is disputed. Hunter and co-authors argue
that "forcing identical field and lab cross spectra in detail has questionable merit", because the
laboratory article and its mounting are not the field's [Hunter2018slides]. Schultz and Carter
simulated one structure controlled to the responses of a different one and found "very high errors"
[SchultzCarter2024]. Against that stands a measured result. Jacobs-O'Malley and co-authors ran a
six-axis table with inputs derived from a field test in eight ways, on a laboratory unit that was not
the field unit. For five of the eight, including both coherence and phase gave the closest match to
the field at seven locations; for two others the closest match came with neither
[JacobsOMalley2017]. That was one table shaking the article through its base, with the field's cross
terms known. It did not test the laboratory's own.

### 1.3 Why Stress Is the Measure

Every choice compared here asks for the same levels at the control points, so the requested levels
cannot say which choice was right. The difference lies in the rest of the structure. D'Elia and
co-authors shook specimens at the same levels with cross terms chosen to raise the response, and life
fell by "between 39% and 45%" [DElia2022]. This article therefore scores the stress in the test
article against the stress it had in the field.

## 2. Why the Laboratory's Cross Terms Might Serve

Close to a resonance, one mode may carry nearly all the motion at every control point. If its shape
has the value $\phi_a$ at point $a$ and $\phi_b$ at point $b$, and the shapes are real, the coherency
of the two points is

$$
\gamma_{ab} = \frac{\phi_a \phi_b}{|\phi_a \phi_b|} = \pm 1 .
$$

The two points move fully together, in step or in opposition according to the signs of the shape. The
input does not appear. A laboratory whose mode has the same signs at the same points gives the same
answer. This holds if no control point is near a node of the mode.

Where several modes share a line, the result is different. The response matrix is
$\mathbf{S} = \boldsymbol{\Phi} \mathbf{Q} \boldsymbol{\Phi}^{H}$, with $\mathbf{Q}$ holding the
levels and cross terms of the modes themselves. $\mathbf{Q}$ depends on the input and on the
mounting. The levels fix only the diagonal of $\mathbf{S}$, so nothing in the levels alone gives the
cross terms.

In the models used here fewer than 3 percent of lines are of the first kind. The argument is
correct where it applies, and it does not explain the results below.

## 3. The Simulated Tests

### 3.1 One Trial

![Simulated: schematic of one trial. The field gives levels only; each choice of cross terms completes the same levels; the laboratory's drives are solved from the result on a mounting whose stiffness may differ. The box model is drawn; on the frames the mounting is a host structure in the field and a cradle of springs is added in the laboratory.](figures/setup.png){#fig-setup fig-alt="Three panels. Left, the field: a component on a field mounting, with a field input from below, and levels only recorded at the control points. Middle, the reference: the levels plus one of five sets of cross terms. Right, the laboratory: the same component on a mounting of changed stiffness, driven by six shakers, solved once at each frequency line without a control loop."}

@fig-setup shows how a trial is made. A field input shakes the article on its field mounting. The
levels at the control points are kept and the cross terms are set aside. Each choice of cross terms
then completes the same levels into a full reference. The drives that would produce that reference on
the laboratory mounting are computed from the laboratory's response, applied, and the stress in the
article is compared with the stress in the field.

The calculation is *open loop*: the drives are computed once at each line and no controller corrects
them. The laboratory's response is known exactly unless stated.

### 3.2 Two Families of Structures

**The box model.** This is Hertzforge's demonstration model of a public test structure, a box beam
with a removable component bolted to its top. The component, two channels and a bar across them, is
the test article. The model is made of solid elements, with modes to 4,000 Hz and 1 percent damping.
Its first elastic mode is at 191 Hz. There is one structure, and 32 draws of the field input and of
the shaker and control positions. Three field inputs were used in each draw: forces spread over 40
patches of the box, three unrelated point sources, and one coherent source. Stress is the von Mises
stress in 400 elements of the component.

**The frames.** These are 24 different structures from the generator of Hertzforge's Open Benchmark
Set [Cross-Benchmark], with the parts whose behavior changes with level left out. In the field each
article sits on a host structure. Two field inputs were used: the generator's service forces, and one
coherent source. The field forces act mostly on the host, while the laboratory's shakers act on the
article. Stress is that of the most stressed fiber of each beam.

The box model asks what happens to one structure under many inputs, and the frames ask what happens
across structures.

Each trial used 6 shakers, with either 6 or 12 control points. Positions were chosen on the field
mounting as the best conditioned of ten random draws, and kept as the mounting changed.

### 3.3 Changing the Mounting

The laboratory mounting was changed in six steps, from no change to a large one. The size of a change
is stated as a *median mode shift*. Each field mode that carries a real share of the stress is paired
with the laboratory mode whose shape at the control points is most like it, and the median change of
frequency over those pairs is taken. The steps were set near 0, 1, 2, 5, 10 and 20 percent on both
families.

On the box model the box was made stiffer. On the frames, stiffening the host could not move the
modes past about 3 percent, so equal springs to ground were added at the article's chassis points,
called a *cradle* here. The design had not foreseen this. Stiffnesses were set from the modes alone,
before any stress was compared.

The two families share this scale and little else. At the 20 percent step, 69 percent of the box
model's field modes still had a laboratory mode of closely similar shape, against 29 percent on the
frames. (The test is a modal assurance criterion, a 0 to 1 measure of shape similarity, of 0.8 or
more.) Counting every mode and not only those that carry stress, the shift at that step is 20.1
percent on the box model and 6.4 percent on the frames. The cradle also adds six low modes, which
carry 9 percent of the laboratory stress response at the largest step.

The scale also fails for very large changes. Multiplying the stiffness of the box's material by 3,
10 and 30 gives median shifts of 25.5, 21.2 and 18.7 percent, because the best-matching mode is no
longer the same mode. Those three cases, and two with a stiffer host on the frames, are reported as
side cases outside the hypotheses.

### 3.4 The Five Choices

All five keep the field's levels.

- **Zero.** Every cross term is zero.
- **Buzz test.** The cross terms are the coherency of $\mathbf{H}\mathbf{H}^{H}$, where $\mathbf{H}$
  is the laboratory's response from drives to controls. That is what equal, unrelated drives would
  produce.
- **Independent drives.** Unrelated drives with powers chosen to come nearest to the levels, using
  the function in Hertzforge's Specify package. The nearest drives' cross terms are kept where the
  levels cannot be reached.
- **Minimum drive.** The cross terms that minimize
  $\mathrm{tr}\,[\mathbf{S}(\mathbf{H}\mathbf{H}^{H} + \varepsilon\mathbf{I})^{-1}]$ with the levels
  held, which is the drive power with a small constant added for stability. This is the study's own
  numerical version. All drives were in one unit.
- **The field's own.** The true cross terms. A laboratory with a levels-only specification does not
  have them; they are here as a reference.

### 3.5 Computing the Drives

Near some frequencies several shakers do nearly the same thing to the structure, and a small error or
mismatch then asks for very large drives. The *condition number* of $\mathbf{H}$ measures how near a
line is to that state. With no change of mounting its median over lines was 227 on the box model and
200 on the frames with 6 control points, and 89 and 54 with 12.

Two usual remedies were each tried at two settings. *Tikhonov regularization* penalizes large drives;
its weight here is a fraction of the largest squared singular value at the line, 0.01 (heavy) or
0.001 (light). *Truncation* drops the drive patterns whose effect is weakest, beyond a condition
number of 100 or 1,000. These four are called the drive estimates below. A plain inverse was also
run for reference, and no result here rests on it.

After the drives were computed, one gain per line set the mean level over the control points, in dB,
on target. The study's log records this step but its design did not ask for it, and it matters to
some results. Every trial was therefore also scored without it, and both are given wherever they
differ.

### 3.6 The Score

For each element the rms stress in the laboratory is divided by the rms stress in the field and
expressed in dB. The *stress error* is the rms of those values over the more highly stressed half of
the elements, as ranked in the field. A smaller number is better, and over-test and under-test count
alike. It was computed in two ways:

- **Whole band:** rms stress from 20 to 2,000 Hz taken together.
- **Third octaves:** the error in each of the 20 third-octave bands, averaged with equal weight.

The hypotheses were judged on third octaves, chosen before the runs. The whole band was made the
governing score for studies of this kind on 23 December 2026, after the runs and after the results
had been read. This article leads with the whole band and gives third octaves beside it. No
verdict was changed by relabeling: each hypothesis is reported on both.

The two can differ strongly on the box model. Its bands below the first elastic mode hold about 1
percent of the stress but count in full in the third-octave average. On the frames the same bands
hold a median of 61 percent of the stress.

Results are averaged first within a draw of the box model or a frame structure, over field inputs and
the two layouts. Intervals are 90 percent intervals over draws or structures. A *tie* is a
difference whose interval includes zero.

### 3.7 The First Stage

An earlier simulated study led to this one. It used the same box model with 24 draws, and 20 other
frame structures, with one drive estimate (Tikhonov, weight 0.001, with the gain per line) and up to
24 control points and 12 shakers. It scored stress in four broad bands, pooled. No whole-band score
exists for it, so its numbers are not directly comparable with those of the main study. It is
reported in Section 8.

### 3.8 What Was Expected

```{=typst}
#block(sticky: true)[
```

Six hypotheses were written before the main runs, each with what would refute it. In short:

```{=typst}
]
```

1. With the mounting unchanged, the buzz test beats zero by 0.3 dB or more on both families at every
   regularized or truncated estimate.
2. At some change of mounting the buzz test stops beating zero, and that point moves by less than a
   factor of two between the four estimates.
3. The two families reach that point at the same mode shift, within a factor of two.
4. Past some change no choice, the field's own included, has a median error under 3 dB on either
   family at any of the four estimates.
5. Two held-back gauges pick a choice within 0.5 dB of the best in 80 percent of cases or more, at
   every step, on both families.
6. The buzz test needs less drive power than zero in 90 percent of trials or more at every step, and
   the difference in drive power between two choices ranks their difference in stress error (rank
   correlation 0.5 or more).

Some results below answer none of the six. They were read from the saved tables after the runs and are
exploratory: the median errors of each choice (Section 4.2), how the gain differs between the two ends of the
path (4.3), the control levels reached (4.5), the buzz test against the field's own cross terms on the box
model (5.3), the size of the over-test (5.4) and the worst single element (Section 10).

## 4. The Buzz Test Against Zero Cross Terms

### 4.1 With the Mounting Unchanged

@fig-gain-wb gives the main result. At its left edge, with the laboratory mounted exactly as the
field, the buzz test had less whole-band stress error than zero at all four drive estimates on both
families. With the gain per line, the mean differences on the box model were 0.29, 1.08, 2.94 and
8.74 dB, for Tikhonov weights of 0.01 and 0.001 and truncation at 100 and 1,000. On the frames they
were 0.79, 2.14, 3.38 and 4.87 dB. No interval included zero. Without the gain per line the range was
2.2 to 8.0 dB on the box model and 0.8 to 4.8 dB on the frames.

![Simulated: how much less stress error the buzz test gives than zero cross terms, whole band, against the change of mounting. Above zero the buzz test is better. Top row, with the gain per line that sets the mean control level on target; bottom row, without it. Bars are 90 percent intervals over 32 draws (box model) or 24 structures (frames).](figures/gain_whole_band.png){#fig-gain-wb data="data/main_study/T4_buzz_minus_zero_wb.csv" fig-alt="Four panels of gain in dB against median mode shift from 0 to 20 percent. With the gain per line, the box model's four curves stay near 0.3, 1, 3 to 4 and 8 to 9 dB, the lowest reaching zero at 20 percent; the frames' curves start between 0.8 and 4.9 dB and gather between 0.9 and 1.7 dB. Without the gain per line all box curves stay above 1 dB, and the lowest frames curve reaches zero at 10 percent."}

In third octaves the same comparison gave 0.9 to 9.7 dB on the box model and 0.7 to 3.7 dB on the
frames (@fig-gain-to).

The first hypothesis therefore holds in third octaves, the score it was written on, where the least
gain was 0.71 dB. On the whole band it misses in one case of eight: 0.29 dB (interval 0.24 to 0.34)
against a mark of 0.3 dB, on the box model at the heavier Tikhonov weight. Without the gain per line
it holds on both scores.

The large third-octave gains on the box model come mostly from low bands. In an exploratory split at
the lighter Tikhonov weight, the gain was 4.5 to 8.9 dB in the bands up to 177 Hz, the band edge
under the first elastic mode, and 0.9 to 2.5 dB in those above. Averaged over the bands above 177 Hz
the gain was 1.38 dB at the lighter weight and 0.41 dB at the heavier.

![Simulated: the same comparison as the previous figure, scored in third octaves.](figures/gain_third_octaves.png){#fig-gain-to data="data/main_study/T4_buzz_minus_zero_to.csv" fig-alt="Four panels laid out as in the whole-band figure. All curves are above zero with the mounting unchanged. With the gain per line the lowest box curve falls from 0.9 dB to a tie at 20 percent; without it that curve stays above 1 dB."}

### 4.2 The Drive Estimate Sets the Size

The step from the heavier Tikhonov weight to truncation at 1,000 multiplied the whole-band gain by
about 30 on the box model and 6 on the frames, with the gain per line. In third octaves the factors
were about 10 and 5. The order of the four estimates also depends on the gain per line. Without it,
the heavier Tikhonov weight gave the box model a whole-band gain of 3.5 dB, more than the lighter
weight or truncation at 100.

A statement such as "the buzz test is better than zero by 3 dB" therefore has no meaning in these
models without the drive estimate beside it.

@fig-errors shows the errors behind the differences. Zero cross terms are the line that moves with
the drive estimate. On the box model with no change of mounting, the median whole-band error for zero
rises from 0.7 dB at the heavier Tikhonov weight to 9.6 dB with truncation at 1,000. For the buzz
test it goes from 0.4 to 1.2 dB. On the frames zero goes from 3.9 to 13.9 dB and the buzz test from
3.1 to 8.1 dB.

![Simulated: median stress error, whole band, for the five choices of cross terms, with the gain per line. Top row, box model; bottom row, frames; the vertical scales of the rows differ. One column for each drive estimate.](figures/stress_error_whole_band.png){#fig-errors data="data/main_study/T1_errors.csv" fig-alt="Eight panels of median stress error in dB against median mode shift. On the box model zero cross terms lie well above the other four choices except at the heavier Tikhonov weight, where all five lie close together below 2 dB. On the frames all errors rise with the shift, from between 3 and 14 dB to between 9 and 22 dB; zero is highest at small shifts and the field's own cross terms join or pass it at larger ones, except with truncation at 1,000, while minimum drive is lowest where the estimate is truncated."}

### 4.3 As the Mounting Changes

The buzz test measures the structure in its laboratory mounting. If that mounting is unlike the
field's, its cross terms are unlike the field's too, and its advantage was expected to run out.

Over the whole band the gain was smaller at 20 percent than with no change in 5 of the 8 combinations of
family and drive estimate with the gain per line, and in 7 of the 8 without. In third octaves it was smaller
in all 8, with the gain per line or without. These counts are exploratory. They compare the two ends of the
path; no interval was computed for the change.

On the frames the whole-band gain fell at three of the four estimates with the gain per line. With
truncation at 1,000 it went from 4.87 dB to 1.75 dB. At the heavier Tikhonov weight it did not shrink with
the gain per line (0.79 dB unchanged, 0.90 dB at 20 percent) and did shrink without it. On the box model,
with the gain per line, it went from 8.74 to 7.94 dB with truncation at 1,000 and was no smaller at 20
percent than with no change with truncation at 100 (2.94 and 3.44 dB) and at the lighter Tikhonov weight
(1.08 and 1.10 dB). Without the gain per line it fell at both Tikhonov weights, from 3.52 to 1.59 dB and
from 2.20 to 1.27 dB, and again did not fall with truncation at 100.

The gain ran out in the whole band at the heavier Tikhonov weight only:

- on the box model at the 20 percent step, with the gain per line. The difference was 0.04 dB in
  favor of zero, with an interval from 0.10 dB in favor of the buzz test to 0.18 dB in favor of zero;
- on the frames at the 10 and 20 percent steps, without the gain per line.

All three are ties. Zero was not ahead at any step of the path, at any of the four estimates.

In third octaves the only tie on the path was on the box model, at the same weight, with the gain per
line. Interpolated, the interval reached zero at a shift of 16 percent. Without the gain per line,
which the design had not asked for, the buzz test was still 1.04 dB ahead at 20 percent (0.92 to 1.17)
and there was no such point.

**The second hypothesis is not supported.** The point where the buzz test stops beating zero was meant
to belong to the structure and to stay put as the drive estimate changed. On the box model it appeared
at one estimate in four and only with an added gain. The frames had none in third octaves; over the whole
band they tied at the same estimate, and only without that gain. The test could not have
settled the matter on the box model in any case, since twice 16 percent lies outside the range run.
What evidence there is points to the control setting: expressed as stiffness, the point moved from
about 1.6 times the field's box modulus at the heavier Tikhonov weight to more than 10 times at the
lighter.

**The third hypothesis is not supported** either. In third octaves only the box model reached such a
point, so there were not two to compare.

### 4.4 Very Large Changes

The side cases are exploratory. The box's modulus was multiplied by 3, 10 and 30. With the gain per line,
over the whole band, the two tied at 3 times at the heavier Tikhonov weight, and zero was ahead by 0.66 and
0.44 dB at 10 and 30 times. At the lighter weight the buzz test was ahead at 3 times, the two tied at 10
times, and zero was ahead by 0.46 dB (0.25 to 0.66) at 30 times. With truncation the buzz test was ahead in
every one of these cases, by 0.7 to 7.5 dB.

In third octaves, with the gain per line, zero was ahead at the heavier weight by 0.45, 1.58 and 2.11 dB. At
the lighter weight the buzz test was ahead at 3 and 10 times and zero at 30 times, by 1.40 dB (1.07 to 1.73).
Neither truncation reversed by 30 times.

Without the gain per line, the buzz test was ahead over the whole band in all of these cases, by 0.2 to
6.7 dB. In third octaves at the heavier weight it was ahead at 3 times and tied at 10 and 30. At the
lighter weight zero was ahead at 30 times by 0.72 dB (0.47 to 0.97), so one reversal does not depend on
the gain. The gain puts the mean control level on target. A closed-loop test also works toward the target
levels, but at each control and not only in the mean, so neither way of scoring is plainly the realistic one.

In the frames' two side cases, with a stiffer host, the buzz test was ahead at every estimate, on both
scores, with the gain per line or without.

The place where zero pulls ahead thus depends on the drive estimate, on the gain and on the score. No
mode shift can be given as a limit for using the buzz test. The worst single element behaves differently
from the stress error (Section 10).

### 4.5 Two Checks

**Error in the identification.** The buzz test relies on a measured response. With 3 percent random error
added to it, the buzz test still beat zero with the mounting unchanged at all four estimates (box model, 32
draws; frames, 5 structures). Over the path, the gain changed by at most 0.45 dB at the Tikhonov weights and
by up to 1.9 dB with truncation. With no change of mounting the largest change was on the box model over the
whole band with truncation at 1,000, from 8.7 to 6.9 dB. The error was proportional to each entry of the
response, which is kinder than a real measurement at frequencies where the response is small.

**Levels at the controls.** The choices ask for the same levels but do not reach them equally well.
On the box model with no change of mounting, the rms miss over control points and lines was 1.2 to 2.9
dB for the buzz test and 2.8 to 3.3 dB for zero, by estimate. On the frames it was 2.9 to 6.5 dB
and 3.4 to 6.5 dB. On the frames the two differed by 0.5 dB or less at each
estimate. How much of the difference in stress comes from the levels reached was not separated.

## 5. Is the Buzz Test the Best Choice?

### 5.1 Minimum Drive

The hypotheses compared the buzz test with zero. The comparison among the other choices was tabulated
after the results had been read. This section is exploratory for that reason.

![Simulated, exploratory: how much less stress error minimum drive gives than the buzz test, with the gain per line. Above zero minimum drive is better. Top row, whole band; bottom row, third octaves. Bars are 90 percent intervals.](figures/minimum_drive_against_buzz.png){#fig-mindrive data="data/main_study/T4h_exploratory_among_fills.csv" fig-alt="Four panels. With truncation minimum drive is ahead on both families and both scores, by up to 2.3 dB. At the heavier Tikhonov weight the buzz test is ahead on the frames on both scores and on the box model in third octaves, while minimum drive is slightly ahead on the box model over the whole band."}

@fig-mindrive shows no choice that is best throughout. Over the whole band:

- **With truncation, minimum drive was ahead** on both families at every step: by 0.2 to 2.2 dB on the
  box model and 0.6 to 2.0 dB on the frames.
- **On the box model with Tikhonov regularization** it was ahead as well, by 0.05 to 0.3 dB.
- **On the frames at the heavier Tikhonov weight the buzz test was ahead**, by 0.1 to 0.6 dB. At the
  lighter weight the two tied from the 2 percent step on.

In third octaves, minimum drive was again ahead with truncation, by 0.2 to 2.3 dB on the box model and
0.5 to 1.5 dB on the frames. The buzz test was ahead at the heavier Tikhonov weight on both families, by
about 0.4 dB on the box model and 0.1 to 0.3 dB on the frames. It was also ahead on the box model at the
lighter weight, by 0.3 to 0.5 dB.

These leads are for the path. In the side cases with the box 10 and 30 times stiffer, the buzz test was
ahead of minimum drive in third octaves with truncation at 100, by 0.71 dB (0.50 to 0.92) and 1.00 dB (0.74
to 1.27). The two tied at 3 times with that truncation, and at 30 times with truncation at 1,000. Over the
whole band minimum drive stayed ahead in every side case with truncation.

Among the buzz test, independent drives and minimum drive, with truncation, the one that used the least
drive power had the least mean error in all 24 combinations of family, cap and step on the path, on each
score. With the field's own cross terms counted as well, that was so in all 24 over the whole band and in
22 of 24 in third octaves. At the Tikhonov weights it was not so. On the path, when the estimate is
truncated, "least drive power" describes the better choice more closely than "the buzz test".

### 5.2 Independent Drives

Independent drives gave errors close to the buzz test's (@fig-errors). With no change of mounting they
beat zero at every estimate, on both families and both scores. The gain was 0.6 to 9.9 dB in third
octaves and 0.3 to 8.8 dB over the whole band. On the box model at the heavier Tikhonov weight they only
tied zero at the 10 and 20 percent steps in third octaves; over the whole band they were 0.3 dB ahead at
10 percent and tied at 20.

Their weakness is that unrelated drives usually cannot reach levels set by a different input. They
missed the specified levels by more than 0.01 dB on 99.8 to 100 percent of lines (medians). The
results here therefore belong to a version that accepts the miss and keeps the cross terms of the
nearest drives.

### 5.3 The Field's Own Cross Terms

On the frames the buzz test had less stress error than the field's own cross terms at every step and
every estimate: by 0.3 to 1.3 dB in third octaves and 0.5 to 1.8 dB over the whole band. The result was
outside the hypotheses and belongs to one family. In two side cases with a stiffer host, truncation
at 1,000 and the whole band, the interval included zero. The study did not establish the reason.

On the box model the first stage had found the two equally good with no change of mounting (Section 8).
That was at its one drive estimate. In the main study, over the whole band, the field's own were ahead over
most of the path: by up to 0.4 dB at the Tikhonov weights, up to 0.6 dB with truncation at 100, and 0.41 to
1.25 dB with truncation at 1,000. In third octaves the two were within 0.2 dB at the Tikhonov weights, and
the field's own were ahead by 0.2 to 0.4 dB with truncation at 100 and 1.7 to 2.1 dB with truncation at
1,000.

This does not contradict the measurement of Jacobs-O'Malley and co-authors, in which the field's
coherence and phase helped on most of the ways tried [JacobsOMalley2017]. Their table moved the article
through its base, and they did not try the laboratory's own cross terms.

### 5.4 How Large the Errors Are

The least median error over all choices and estimates was 0.2 dB on the box model with no change of
mounting and 1.1 dB at the 20 percent step, over the whole band. On the frames it was 3.1 and 9.2 dB. With
the buzz test and the lighter Tikhonov weight, the frames were over-tested over the whole band: the mean
error over the more stressed half of the elements had a median over structures of 2.8 dB with no change and
10.6 dB at 20 percent. Choosing cross terms well removed part of the error on the
frames and left most of it.

**The fourth hypothesis** asked whether, past some change, everything is worse than 3 dB. By its wording
it holds in third octaves from the 10 percent step, where the least median was 3.23 dB (2.92 to 3.42).
It is not supported over the whole band, where the box model stayed near 1 dB. The third-octave
verdict is not a finding about stress. On the box model it comes from the bands that hold about 1
percent of the stress; averaged over the bands above 177 Hz the least median was at most 2.03 dB at any
step. On the frames the least median was
over 3 dB with no change at all, 4.9 dB in third octaves and 3.1 dB over the whole band. A 3 dB line
separated nothing.

## 6. Can Held-Back Gauges Choose?

A *truth gauge* is an accelerometer on the test article that is recorded in the field and in the
laboratory and is not used for control. If each choice of cross terms could be tried at low level, the
one that best matches the truth gauges might be the one with the best stress. In the author's test
experience truth gauges were often kept on development tests, and how well they served depended
strongly on the setup.

The study tried this with 1, 2 and 4 gauges, placed by a rule fixed before the runs. The candidates were
zero, the buzz test, independent drives and minimum drive. A pick counted as a success if its stress
error was within 0.5 dB of the best candidate's.

![Simulated: percentage of trials in which each way of choosing lands within 0.5 dB of the best of four candidates in stress error. Top row, third octaves; bottom row, whole band. The band around the two-gauge line is its 90 percent interval; the thin line is the 80 percent mark of the fifth hypothesis. The horizontal axis is compressed toward large shifts.](figures/truth_gauge_choice.png){#fig-gauges data="data/main_study/T5_gauge_choice.csv" fig-alt="Four panels of success percentage against median mode shift. Over the whole band on the box model two gauges fall from 96 to 79 percent and always using minimum drive stays at 94 percent or more. Over the whole band on the frames two gauges stay between 59 and 73 percent. Always using zero stays below 30 percent throughout."}

**The fifth hypothesis is refuted on both scores.** The lowest share for two gauges over the steps was 79
percent on the box model and 59 percent on the frames over the whole band, and 70 and 76 percent in third
octaves (@fig-gauges). The mark was 80 percent.

The share depended on the setup. By step and drive estimate, two gauges succeeded in 84 to 99 percent of
trials on the box model over the whole band up to a 10 percent shift, and in 51 to 79 percent on the
frames. Four gauges helped the frames most, reaching 83 to 99 percent in third octaves. A larger change of
mounting did most harm on the box model over the whole band.

Fixed rules were compared after the results were read, so this is exploratory. Two of them did about as well
as two gauges or better in most cases. Always using the buzz test did not: it was below two gauges at every
step on the box model on both scores, and on the frames at every step in third octaves and at four of six over
the whole band. Always using minimum drive was within 0.5 dB of the best in at least 94 percent of trials at every
step on the box model and 62 percent on the frames, over the whole band. In third octaves it did no worse
than two gauges on the frames and worse on the box model at every step (62 to 70 percent against 70 to 76).
A second rule was to use the buzz test with a Tikhonov estimate and minimum
drive with a truncated one. In third octaves it was within 0.5 dB in 75 to 83 percent of trials on the
box model and 84 to 95 percent on the frames. That rule was found from these same trials and has not been
tried on others.

## 7. Drive Power

![Simulated: difference in drive power against difference in stress error in third octaves, for three pairs of choices, with the gain per line. One mark for each draw or structure and step, averaged over inputs, layouts and the four drive estimates.](figures/drive_power.png){#fig-power data="data/main_study/power_pairs.csv" fig-alt="Two scatter panels. On both families the pairs that include zero lie up and to the right: zero needs more drive and has more error. The pair of independent and minimum drive lies near the origin, with much less of a trend."}

The first part of the sixth hypothesis concerns drive. With the gain per line, the buzz test needed less
drive power than zero in every trial on the box model, and in at least 97.9 percent of trials at every step
and estimate on the frames. With no change of mounting the median saving was 9.9 dB on the box model and
4.3 dB on the frames. Without the gain the box model's result was nearly the same: the buzz test needed
less in all but 15 of the 4,608 trials up to a 20 percent shift. All 15 were at the heavier Tikhonov weight,
3 of 192 trials at the 10 percent step and 12 of 192 at the 20 percent step. On the frames the share fell
from 98 percent with no change to 76 percent at the 20 percent step, because zero then falls short of its
levels and spends less.

The second part asks whether drive power ranks stress error. Taken over the four estimates together and
with zero among the choices, it does: the rank correlation was 0.81 on the box model and 0.85 on the
frames in third octaves, and 0.87 and 0.89 over the whole band (@fig-power shows third octaves).

Most of that is zero against the rest. Among the other choices alone the correlation was 0.35 on the box
model and 0.54 on the frames in third octaves. On the box model at the heavier Tikhonov weight it was
0.22 even with zero included. There zero over-tests while the others under-test, so less drive means more
under-test. **The sixth hypothesis holds as pooled, with the gain per line.** Judged estimate by estimate, a
reading the design did not rule out, its second part fails on the box model. Without the gain its first
part fails on the frames.

Drive power therefore separated zero cross terms from the others in these models. It was a poor guide among
the others, except on the path where the estimate was truncated.

## 8. What the First Stage Found

The first stage (Section 3.7) used one drive estimate and pooled four broad bands. Its errors were
measured on a different score from either of those above.

![Simulated, first stage: median stress error on the box model by band against the stiffness of the laboratory mounting, as a multiple of the field's box modulus, and on two fixture plates. "Lab identified" is the buzz test. Tikhonov weight 0.001 with the gain per line. The gray line at 3 dB is the first stage's mark and carries no meaning of its own.](figures/first_stage_box.png){#fig-first data="data/first_stage/T2_by_lab_band.csv" fig-alt="Four panels, one for each frequency band from 20 to 2,000 Hz. With the field's own mounting every choice but zero has its lowest or near-lowest error in each band, and zero is the highest. In the lowest band zero is far above the others until the mounting is 30 times stiffer. On the two plates all choices are high in the two lower bands."}

**With the field's mounting.** The buzz test beat zero in 24 of 24 draws on the box model (median 2.9 dB)
and on 20 of 20 frames (1.5 dB). At a Tikhonov weight of 0.01 the gains were 0.9 and 0.4 dB. On the box
model it was as good as the field's own cross terms, with a median difference of 0.02 dB over draws. On the
frames it was better than the field's by 0.5 dB in 18 of 20. Making the drives of the buzz test unequal, or
partly related, cost about 0.1 dB.

**With other mountings.** On the box model the gain over zero fell to 1.6, 0.4 and -1.1 dB at 3, 10 and 30
times the field's box modulus (@fig-first). This apparent reversal is what led to the main study. On the two
fixture plates zero was also ahead, by about 0.5 dB. These reversals were seen in stress only: acceleration
at uncontrolled points showed none. At 30 times the reversal was
confined to bands below 350 Hz. At a Tikhonov weight of 0.01 it came by 10 times, and the frames on a soft
suspension reversed by 0.3 dB. That it
is general is not supported, and the first stage could not have tested it, since ten times the stiffness
moved the best-matching mode by 17 percent on the box model and 1.5 percent on the frames.

**Resemblance to the field does not explain the gain.** With the box three times stiffer, the buzz test's
coherency was no closer to the field's than zero was (rms gap 0.65 against 0.64), and it still beat zero.
The plainest reading the data support is the one about drive: zero needed more drive in every trial, by a
median of 9.3 dB on the box model and 4.4 dB on the frames with the field's mounting.

**One coherent source.** It was expected that a field with a single coherent source would remove the
advantage. This was refuted: the mean gain stayed above 0.5 dB in 23 of 24 draws and on 18 of 20 frames.

**A check before the test.** It was hoped that comparing the pattern of levels in the buzz test with the
field's would tell how good its cross terms are. This was refuted. The rank correlation with the error was
0.11 on the box model and 0.36 on the frames, against a mark of 0.6.

**More control points than shakers.** The penalty for zero was smaller with 12 control points on 6 shakers
than with 6 on 6. The spread among the other choices hardly changed.

**A plain inverse.** With as many control points as shakers and no regularization, every choice over-tested
and zero most: 16.7 dB on the box model and 21.2 dB on the frames. A Tikhonov weight of 0.001 brought zero to
4.9 and 5.6 dB.

**When the mounting is far off,** no choice was good. With the box ten times stiffer, the field's own cross
terms were within 3 dB in 16 percent of trials and the buzz test in 4 percent. On the frames, with the host
ten times stiffer, the figures were 7 and 17 percent. These are for one control setting, and the 3 dB mark
has the weakness described in Section 5.4.

## 9. What This Suggests for a Levels-Only Reference

The six hypotheses of the main study are collected in @tbl-hypotheses. All are simulated results.

```{=typst}
#block(breakable: false)[
```

| Hypothesis | Third Octaves | Whole Band |
|:------------------------|:------------------------|:------------------------|
| 1. Buzz test beats zero by 0.3 dB, mounting unchanged | Holds | Misses in one case of eight (0.29 dB) |
| 2. The point where it stops belongs to the structure | Not supported | Not supported |
| 3. Both families reach it at the same shift | Not supported | Not supported |
| 4. Past some change nothing is under 3 dB | Holds by its wording, from 10 percent; not a finding about stress | Not supported |
| 5. Two truth gauges choose in 80 percent of cases | Refuted | Refuted |
| 6. Buzz test needs less drive, and drive ranks error | Holds pooled, with zero included | Holds with the same limits |

: Simulated: the six hypotheses of the main study on both scores. Third octaves is the score they were
designed on; the whole band became the governing score after the results were read. {#tbl-hypotheses}

```{=typst}
]
```

```{=typst}
#block(sticky: true)[
```

For models like these, four things follow.

```{=typst}
]
```

- **Zero is a choice with a cost, and not a neutral default.** It gave the most stress error of the
  choices tried whenever the mounting was unchanged, and it used the most drive.
- **The drive estimate should be reported with the cross terms.** On the box model, up to a 20 percent
  shift, it changed the comparison far more than the mounting did.
- **The buzz test and minimum drive are both reasonable candidates.** In exploratory results up to a 20
  percent shift, minimum drive led where weak drive patterns were cut off. The lead at Tikhonov weights
  depended on the family and the score.
- **Neither the level pattern nor a pair of truth gauges was a reliable judge.** A truth gauge still
  measures what the reference does not show, but the choice made from two of them was often no better than
  a fixed rule.

**The software.** These studies used a pre-release working state of Hertzforge's Specify package, which was in
development and not yet public when this version was published. The behavior described here is that of the
pre-release state and may differ in the release. A later version of this article will name the release. In the
pre-release state, the function that builds a reference from levels, `reference_matrix.from_levels`, offered two sets of cross
terms: `none` and `independent_drives`. The user had to name one. With independent drives, its default
set the cross terms to zero at any line whose levels were missed by more than 0.01 dB. On four draws of the
box model at two mountings that was 97 to 100 percent of lines, so the default returned nearly the zero
reference. The option `unmet='approximate'` kept the nearest drives' cross terms, the version tested here.
The buzz test and minimum drive were not offered. The results here are from the study's own versions of the
buzz test and minimum drive and not from the package's. The least-drive cross terms also depend on the units
of the drives when those are not alike. What follows is advice on method and does not describe what the package
does.

**What this project recommends.** For a reference given as levels only, the cross terms are best taken from
the laboratory's own low-level run, the buzz test, where one is available. Where it is not, the cross terms that
need the least drive are the fallback. The matrix is not completed with zero by default. The recommendation
depends on the drive estimate, so the estimate used is reported with the cross terms. This is a reading of the
simulated results above and not a tested procedure.

## 10. Limits

- **Simulation only.** Linear models, no hardware, no measurement noise except in the check of Section 4.5.
  Behavior that changes with level is absent.
- **No control loop.** The drives were computed once. A controller that corrects them during the test would
  change the levels reached, and perhaps the comparison.
- **One box structure.** The intervals on the box model describe other inputs and layouts and not other
  structures.
- **Two kinds of change in mounting.** The box was stiffened and the frames were held in a cradle. They
  match in the median shift of the modes that carry stress because they were tuned to. A mounting that adds
  mass, changes damping or is softer than the field's was not part of the main study.
- **Exact field levels.** The levels were those of one field input on the same article, narrowband, without
  noise, enveloping or margin. A specification that has been smoothed or enveloped was not tried.
- **The same article.** Field and laboratory shared one article. Unit-to-unit differences were not
  modeled.
- **Six shakers** in the main study, with 6 or 12 control points.
- **The score was settled late.** The whole band became the governing score after the results were read. The
  stress error counts over-test and under-test alike and does not measure fatigue damage.
- **Other measures differ in places.** At the worst single element on the box model, over the whole band and
  at the heavier Tikhonov weight, the buzz test's advantage was gone by the 5 percent step and zero was ahead
  by 0.6 and 0.8 dB at 10 and 20 percent, with the gain per line. No other estimate reversed on the path, and
  none did on the frames. In the exploratory cases with the box 10 and 30 times stiffer, zero was ahead on
  this measure at both Tikhonov weights and with truncation at 100, by 1.4 to 4.1 dB. At 3 times it was ahead
  at the heavier weight only, by 1.1 dB.
- **Not tried.** The method that weighs control error against drive energy [Coletti2026]; other smoothing or
  weighting of the drive estimate.

The experiment that would test the main result is a hardware one: a test article shaken on one mounting,
its levels carried to another, and strain recorded with zero, buzz-test and minimum-drive cross terms at the
same levels and the same drive estimate.

## Data Availability

The result tables behind every figure and table are in this article's `data/` folder, with the scored
trials of the main study. The scripts of both stages, the code that draws the figures from the tables, and
the code that computes the main study's leading tables again from the scored trials are in `code/`. The
figure code and the table code need nothing but `data/`. The scripts that solve the models import the Hertzforge Specify package
and the generator of the Open Benchmark Set, and can be run once the package is public. A few numbers come
from side runs whose tables were not saved; `data/README.md` lists them. The code is under the MIT license;
the data under CC BY 4.0.

## How This Was Made

The study's code, the figures and the text were written with Claude Code, an AI coding assistant running Anthropic's Claude Fable and Claude Opus models,
under Kevin Cross's direction. The author is responsible for every word, number and line of code.

The study's scripts, its result tables and the figure code are in this article's `code/` and `data/` folders.

## Acknowledgments

The use of a laboratory's own cross terms in a reference is not new here; Schultz credits it to Daborn
[Schultz2019]. The box model follows a test structure shared publicly by the structural dynamics community.
The frames come from the generator of the Hertzforge Open Benchmark Set.

## References

Each entry ends with how the source was read for this work.

- **[AECTP400-421]** NATO, AECTP-400 Edition 3, "Mechanical Environmental Tests," January 2006, Method 421,
  "Multi-Exciter Vibration and Shock Testing" (superseded edition). Read in part.
- **[BealeEnnis2025]** C. H. Beale, B. L. Ennis, "Understanding MIMO Specification and Test Parameter Effects,"
  IMAC XLIV, January 2026, SAND2025-11881C, OSTI 3943119. <https://www.osti.gov/biblio/3943119>. Read in part
  (results and conclusions).
- **[Coletti2026]** K. Coletti, R. B. Davis, R. Schultz, "Pareto-optimal target definition for multi-axis random
  vibration testing," Mechanical Systems and Signal Processing 249, 114075, 2026,
  [doi:10.1016/j.ymssp.2026.114075](https://doi.org/10.1016/j.ymssp.2026.114075), OSTI 3023856. <https://www.osti.gov/biblio/3023856>. Read in part (abstract,
  introduction, comparison methods, results, experiment).
- **[Cross-Benchmark]** Hertzforge Open Benchmark Set: MIMO Random Suite, version 0.2,
  [doi:10.5281/zenodo.24310742](https://doi.org/10.5281/zenodo.24310742), described in Hertzforge Journal 1, 2026-008, [doi:10.5281/zenodo.24311105](https://doi.org/10.5281/zenodo.24311105).
- **[Cross-Limits]** K. Cross, "Limits and Envelopes on a Multi-Shaker Reference Matrix: What Averaging,
  Rebuilding and Dominating Each Cover. A Simulation Study," Hertzforge Journal 1, 2026-027, version 1, 2026, [doi:10.5281/zenodo.25618634](https://doi.org/10.5281/zenodo.25618634).
- **[Cross-Survey]** K. Cross, "Deriving a Vibration or Shock Test Specification From Data: What Is Published, and
  Where It Stops," Hertzforge Journal 1, 2026-025, version 1, 2026, [doi:10.5281/zenodo.25618630](https://doi.org/10.5281/zenodo.25618630).
- **[Daborn2014]** P. M. Daborn, "Smarter Dynamic Testing of Critical Structures," PhD thesis, University of
  Bristol, 2014, EThOS 683391. Not read; known through [Schultz2019].
- **[DElia2020]** G. D'Elia, U. Musella, E. Mucchi, P. Guillaume, B. Peeters, "Analyses of drives power
  reduction techniques for multi-axis random vibration control tests," Mechanical Systems and Signal
  Processing 135, 106395, 2020, [doi:10.1016/j.ymssp.2019.106395](https://doi.org/10.1016/j.ymssp.2019.106395). Abstract only; its comparison is known
  through [Coletti2026] and [DEliaThesis].
- **[DEliaThesis]** G. D'Elia, "Target Generation Techniques for Multi-Axis Random Vibration Control:
  Development, Implementation and Experimental Validation", doctoral thesis, University of Ferrara, 2021.
  <https://sfera.unife.it/retrieve/e309ade5-1d4f-3969-e053-3a05fe0a2c94/PhD_Thesis_DELIA.pdf>. Read in part
  (Chapters 4 and 5).
- **[DElia2022]** G. D'Elia, E. Proner, E. Mucchi, "Accelerated random fatigue testing by means of a tri-axial
  electrodynamic shaker: solutions for combing the multiple test specifications" (title as printed), ISMA 2022,
  pp. 1224-1232.
  [https://past.isma-isaac.be/downloads/isma2022/proceedings/`<wbr>`{=html}Contribution\_436\_proceeding\_3.pdf](https://past.isma-isaac.be/downloads/isma2022/proceedings/Contribution_436_proceeding_3.pdf). Read in full.
- **[Hale2026]** M. T. Hale, W. A. Barber, J. A. Davis, "Application of the Impedance Matched Multi-Axis Testing
  Theme of Smart Dynamic Testing," Dynamic Environments and Durability Testing, 2026, Vol. 7, pp. 1-12,
  [doi:10.13052/rp-9788743814184a01](https://doi.org/10.13052/rp-9788743814184a01).
  [https://www.riverpublishers.com/`<wbr>`{=html}pdf/ebook/chapter/`<wbr>`{=html}RP\_9788743814184C1.pdf](https://www.riverpublishers.com/pdf/ebook/chapter/RP_9788743814184C1.pdf). Read in part.
- **[Hunter2018]** N. F. Hunter, K. R. Cross, G. Nelson, "The Cross Spectrum in Multiple Input Multiple Response
  Vibration Testing," Topics in Modal Analysis and Testing, Volume 9, IMAC XXXVI, pp. 91-102, 2018,
  [doi:10.1007/978-3-319-74700-2_10](https://doi.org/10.1007/978-3-319-74700-2_10), SAND2017-11431C, OSTI 1479219. <https://www.osti.gov/biblio/1479219>. Read in
  full (free manuscript).
- **[Hunter2018slides]** N. F. Hunter, K. R. Cross, G. Nelson, "The Cross Spectrum in Multiple Input Multiple
  Response Vibration Testing," slides, SAND2018-1341C, 2018. <https://www.osti.gov/biblio/1513757>. Read in part.
- **[JacobsOMalley2014]** L. D. Jacobs-O'Malley, "Methodology for Defining Multi-Axis Vibration Specifications,"
  85th Shock and Vibration Symposium, October 2014, SAND2014-20620C, OSTI 1315359.
  <https://www.osti.gov/biblio/1315359>. Read in part.
- **[JacobsOMalley2017]** L. D. Jacobs-O'Malley, G. D. Nelson, M. Ross, J. M. Harvie, K. R. Cross, N. Hunter,
  "Experimental Execution of 6DOF Tests Derived from Field Tests," IMAC XXXV, 2017, SAND2016-11089C,
  OSTI 1420144. <https://www.osti.gov/biblio/1420144>. Read in part (pp. 1, 2, 6, 7).
- **[MIL810H]** U.S. Department of Defense, MIL-STD-810H with Change 1, "Environmental Engineering Considerations
  and Laboratory Tests," 18 May 2022, Method 527.2, Annex E (4.5.5 and 4.6).
  <https://quicksearch.dla.mil/qsDocDetails.aspx?ident_number=35978>. Read in part.
- **[Musella2018]** U. Musella, G. D'Elia, A. Carrella, B. Peeters, E. Mucchi, F. Marulo, P. Guillaume, "A minimum
  drives automatic target definition procedure for multi-axis random control testing," Mechanical Systems and
  Signal Processing 107, 452-468, 2018, [doi:10.1016/j.ymssp.2018.01.039](https://doi.org/10.1016/j.ymssp.2018.01.039). Free preprint:
  <https://sfera.unife.it/handle/11392/2386518>. Read in part (preprint).
- **[Rohe2019]** D. P. Rohe, R. A. Schultz, T. F. Schoenherr, T. J. Skousen, R. J. Jones, "Comparison of
  Multi-Axis Testing of the BARC Structure with Varying Boundary Conditions," IMAC XXXVII, pp. 179-193, 2019,
  [doi:10.1007/978-3-030-12676-6_17](https://doi.org/10.1007/978-3-030-12676-6_17), SAND2018-11867C, OSTI 1593065. <https://www.osti.gov/biblio/1593065>. Read
  in part (abstract, test strategy, strain comparison, conclusions).
- **[Schultz2019]** R. Schultz, "A demonstration of force estimation and regularization methods for multi-shaker
  testing," IMAC XXXVII, pp. 229-243, 2019, [doi:10.1007/978-3-030-12676-6_21](https://doi.org/10.1007/978-3-030-12676-6_21), SAND2018-10773C, OSTI 1568956.
  <https://www.osti.gov/biblio/1568956>. Read in part (Section 6 and conclusions).
- **[SchultzCarter2024]** R. Schultz, S. P. Carter, "Possible Advantages to Using a Force-Controlled MIMO Test
  Method for Free-Flight Environments," ISMA 2024, SAND2024-06605C, OSTI 2585194.
  <https://www.osti.gov/biblio/2585194>. Read in full.
- **[SchultzNelson2022]** R. Schultz, G. Nelson, "Techniques for Modifying MIMO Random Vibration Specifications,"
  IMAC XL, pp. 71-83, 2022, [doi:10.1007/978-3-031-05415-0_7](https://doi.org/10.1007/978-3-031-05415-0_7), SAND2021-12857C, OSTI 1892146.
  <https://www.osti.gov/biblio/1892146>. Read in part.
- **[Smallwood2007]** D. O. Smallwood, "Multiple-Input Multiple-Output (MIMO) Linear Systems Extreme
  Inputs/Outputs," Shock and Vibration 14(2), 107-131, 2007, [doi:10.1155/2007/701837](https://doi.org/10.1155/2007/701837). Read in part.
