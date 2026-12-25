---
# Filled in by the editors at publication.
id: "2026-031"
version: 1
date: "2026-12-24"
doi: "10.5281/zenodo.25618644"
doi_latest: "10.5281/zenodo.25618643"
note: First published.

# Filled in by the authors.
title: "Sine Specifications for Several Shakers: What an Amplitude at Each Control Leaves Open, Studied in Simulation"
type: Research Article
evidence: simulator
evidence_note: "Simulations only: open loop, linear, on finite element models, with no hardware, no shaker model and no control loop. One box-and-component model and two frames of the Open Benchmark Set, twelve control channels each. Hypotheses were written before the runs they judge; results that were not are called exploratory where they are given. Results are scored by stress inside the article over its whole response, except where a fatigue-equivalent stress is named; the study recorded no score by third octave."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: ["Conceptualization", "Methodology", "Software", "Validation", "Formal analysis", "Investigation", "Data curation", "Visualization", "Writing: original draft", "Writing: review and editing"]
implemented_in: "Hertzforge's Specify package, in development and not yet public when this version was published (https://github.com/Hertzforge/Hertzforge). A later version of this article will name the release that carries it."
benchmarks: "Structures of the Hertzforge Open Benchmark Set, frame-12x6-realistic: 0 and 3. The set's own problems and scores were not run."
contents: true
abstract: >
  A sine test with several shakers needs a level at each control point and some statement of how the
  controls move relative to each other. The usual level is an amplitude, and no published way to
  choose the phases from field data was found in the searches recorded. The gap was studied
  in simulation, open loop, on linear finite element models of two families, one box-and-component
  model and two frames, with twelve control channels each; nothing here was measured on hardware.
  Measured phases lowered over-test at equal coverage by 7.9 and 3.9 dB against "all in phase" when
  the simulated test kept the field's mounting and drove at the field's own source points, an
  exploratory result. Where the mounting differed, the two families disagreed: the gain was 0.1 and
  0.3 dB on the box model and 0.9 to 3.8 dB on two frames. The pattern between controls was less steady near a resonance, the reverse of the
  hypothesis.
---

## Summary

Every result below is simulated.

- Measured phases were worth 7.9 dB (box model) and 3.9 dB (frame) of over-test when mounting and
  source points were the field's. This is exploratory, and "all in phase" is a weak baseline on the box model.
- Where the mounting differed, the gain was 0.1 and 0.3 dB on the box model and 0.9 to 3.8 dB on two
  frames. No general statement is supported.
- Channel limits with one nominal phase did as well as one scaled pattern. Three patterns in turn
  did not earn their extra running time by the mark set.
- The pattern was less steady near a resonance. The hypothesis said the opposite.
- On the box model, the pattern could be read without a tachometer when the tone stood 15 dB or more
  above the floor, and could not at 5 dB.

## 1. The Gap

### 1.1 What a Level at Each Control Leaves Out

With one shaker and one control, a level is nearly the whole specification. With several controls
the same levels can be met by motions that push the article's feet together or pull them apart. The
stress inside the article differs between the two.

A random vibration specification carries this as coherence and phase between controls. A sine test at
one frequency has no coherence to choose, because the motions are fully related, but it needs a phase
at every control.

This article asks one question: where should the phases of a several-shaker sine reference come from?

A companion article takes up the timing between controls in a shock test [@shockspec2026].
There, changing the signs alone spread the stress as much as changing delay and sign together.
The two studies share the box model, one frame and the same underlying question. They differ in
laboratory, reference and score, and can be read separately.

### 1.2 Published Work on Sine

Smallwood gave the phases for the least and greatest total input when the amplitudes are fixed
[@smallwood2007]. Those are limits on the drive and do not say which phases represent the field. In
2013 he wrote, of sine and transient tests, that the response away from the controls "can vary greatly
with the changing phase relationships between the control variables", and that "It is not clear how to
pick the phases" [@smallwood2013]. A survey of multi-shaker sine control found that controllers can use
amplitude-only references, with no published law that chooses the free phases [@sinesurvey2026]. A
French tailoring guide notes that replaying time signals at several points keeps their phases
[@normdef0101]. A method for deriving them from field records was not found in the searches recorded [@specsurvey2026].

For sine tests with several shakers, what a test sheet states for phase between controls is not settled
practice.

## 2. Models, Setups and Scores

### 2.1 The Structures and the Setups

Two families of structure were used (@fig-structures).

The **box model** is a finite element model, built from solid elements, of the public box-and-component
structure known as BARC, the Box Assembly with Removable Component [@rohe2019]. A bracket-shaped
component stands on a slotted box. The component is the test article; the box is what it is mounted
on in the field.

The **frames** are tube frames of beam elements from the Open Benchmark Set [@obs2026]. Structure
0 is the first frame and structure 3 the second; "the frame", without a number, is structure 0.
Frames of one generator count as one family.

![Simulated structures. Left, the box model, with the box in light gray and the component, which is the test article, in dark gray; triangles mark the four box corners where forces act in the field, and open circles mark the four points on the component's feet that carry the control accelerometers. Right, benchmark frame structure 0, drawn from its beam elements, with its mount points and lumped masses.](figures/fig1_structures.png){#fig-structures fig-alt="Two three-dimensional views. Left: a light gray box, open at the front and slotted along its top, carrying a dark gray bracket with two feet; black triangles at four bottom corners and white circles at the feet. Right: a rectangular frame of tubes with cross members, white squares at four lower corners and seven black dots for lumped masses." data="data/box_model_nodes.csv data/box_model_faces.csv data/box_model_points.csv data/frame_nodes.csv data/frame_elements.csv"}

@fig-labs shows the setups. In each, the "field" and the "laboratory" are different simulations, and
the laboratory is assumed to reach its reference as closely as its shakers allow. There is no control
loop, noise in the drive, shaker limit or nonlinearity.

![Simulated setups, not to scale. The first drawing is the field; the other three are the laboratories of Section 2.2. The box or host frame is the structure the test article is mounted on in the field.](figures/fig2_setups.png){#fig-labs fig-alt="Four schematic drawings side by side, each with a dark block labeled test article and white circles for the control points. Field: on a box or host frame pushed by four sources. Rigid table: on one slab with six rigid motions. Free article: shakers push the article directly. Matched: on the box or host frame, pushed at two points."}

### 2.2 Sine: Setup and Score

**Setup.** The band is 150 to 1300 Hz on the box model and 60 to 800 Hz on the frames, with twelve
controls: three axes at each of four points on the interface. Each simulated **flight** is a new unit,
with natural frequencies scattered by 2 percent and damping by 25 percent on the box model, and member
stiffness and tip masses by 6 percent and damping by 30 percent on the frames, a new source pattern (15 percent
scatter), a new level (1.5 dB) and a new tone frequency (0.5 percent) that wanders by 1 percent either
way. Specifications come from six flights unless stated, with levels at the P95/50 normal
tolerance limit, which is meant to cover 95 percent of flights with 50 percent confidence. The limit is set on levels in dB, and a
flight's level at a control is its highest within its own wander. The measured phases are those of the one pattern that
carries most of the flights' averaged motion, each flight's motion first scaled to the same size. Where one pattern is scaled as a
whole, the limit is on the length of the whole control vector. Three laboratories were simulated:

- **Rigid table:** the interface moves as a rigid body with six motions.
- **Free article:** the article is unmounted and six shaker forces act on it, chosen by least squares
  over the twelve controls.
- **Matched:** another unit in the field's mounting, driven by six forces at two of the field's own
  source points. It was added after quick runs of the other two had been read, so results from it
  are exploratory.

**Score.** The output is rms stress over a cycle at 40 interior points for one tone, von Mises on the
box model and fiber stress on the frames.

- **Truth.** Each flight's value at a point is the highest within its own wander of 1 percent either way.
  The truth at that point is the 95th percentile of this value over 300 held-out flights.
- **Laboratory value.** The reference is held constant over the range of frequency its six flights
  covered. The laboratory value at a point is the highest over that range, and over the patterns where
  several are run in turn.
- **Over-test at equal coverage.** Two specifications that differ in level cannot be compared directly, so
  each is first shifted by one constant, in dB, until 90 percent of all points in all trials reach the
  truth. Over-test is then the median, over the same points and trials, of the laboratory value over the
  truth in dB. Lower is better.

A trial is one tone, one source pattern, one draw of six flights and one laboratory unit; there are 900 to
a point unless stated. Intervals are 90 percent, from resampling tones.

### 2.3 Which Score Governs

The project's rule is that a stress score over the whole band governs and scores by third octave
stand beside it. That rule was set after this study ran. Every stress
result here is a whole-response score, except the fatigue-equivalent stress of Section 4.4. No
third-octave score was recorded, and nothing was rescored. For a
single tone the distinction does not arise.

### 2.4 The Software, the Scripts and the Data

The study used a pre-release working state of Hertzforge's Specify package, which was in development and not yet
public when this version was published. The behavior described in this article is that of the pre-release state and
may differ in the release, which a later version of this article will name.

The scripts of the study and of its review, the result tables and the code that draws the figures are in this
article's `code/` and `data/` folders.

## 3. Sine: What the Mathematics Fixes

At one frequency the motion of the controls is a complex vector $\mathbf y$, an amplitude and a phase
each. Its direction, apart from overall size and phase, is called the **pattern** here. Four derived
results bear on how to measure and carry it.

**A ratio of two controls does not peak at a resonance.** For one unit and one source, all controls share
the same resonant denominator, and it cancels in a ratio. The ratio still becomes large where the reference control has a
near-zero, so the strongest control is the safer reference. This says nothing about change from
flight to flight, or about two sources.

**The pattern turns fastest at the resonance.** Take one mode on a constant background, with the
background having no part along the mode's shape. Let $x$ be the distance from the resonance in half-bandwidths and
$\rho$ the ratio of the mode's peak to the background. The pattern turns, per half-bandwidth, at

$$ \frac{\rho}{\rho^2 + 1 + x^2}. $$

If the background does have a part along the mode shape, the fastest turning can move off the
resonance. This was derived after the quick runs.

**A table's motions keep the phase.** For a rigid table, the six motions follow from the
control vector by the pseudoinverse of the matrix that maps rigid motions to controls,
$\mathbf v = K^{+}\mathbf y$, with $K^+$ real. Only the rigid part of the pattern survives.

**The conjugate must be watched.** The spectral matrices of Hertzforge, the software
package used for the study, held $\overline{X_a}\,X_b$ in element
$[a, b]$. A positive phase there meant that channel $b$ leads. The principal eigenvector of such a matrix
is the conjugate of the pattern, so using it directly as a reference reverses every phase. In the
pre-release working state of the package that the study used, this was the convention of its measured
cross spectra and of its record and reference matrices alike.

## 4. Sine: Where the Phases Come From

### 4.1 Six Ways to Write the Reference

Six forms of reference, built from the same flights, are compared here (@fig-labsine): one level at every control, all in phase; each
control's own level, all in phase; own levels with the measured (nominal) phases; one measured pattern
scaled as a whole; three patterns, one for each of three groups the flights were sorted into, run in turn; and own levels with the phases that are
worst for stress. "One level" is the largest of the twelve controls' limits. On the rigid table, the
limits, phases and patterns are those of the table's six motions and not of the twelve controls, except
for "one level", which is set at the controls and then converted. "All in phase" with own levels
therefore means six table motions in phase there.

The first form is what the package wrote for a several-shaker tone: one level at every
control, with the phase left at zero. In the pre-release working state that the study used, the function that
writes a sine specification from tones gave every control the same level and set no phase, so every phase took
its default of zero, and no warning was given. The tone it wrote could hold a level and a phase for each
control, but the function did not fill them in from the flights. The next
paragraph is a recommendation for the package and not a description of what that state did.

**What this project recommends.** Where the flights agree on a phase, the package fills in the measured
phases. Where no phase is available, it still writes the tone in phase, with a warning that the phases are
assumed and that the stress depends on them. It does not refuse to write the tone, because many specifications
arrive as levels only. This is a reading of the simulated results below and not a tested procedure.

![Simulated sine: over-test at equal coverage for six ways of writing the reference, in three laboratories. Specifications from six flights; 900 trials a point, with 90 percent intervals from resampling tones. The laboratory with field mounting and field source points was added after quick runs were read. Rms stress of a single tone, whole response.](figures/fig3_phase_by_laboratory.png){#fig-labsine fig-alt="Two marker charts. Box model: the rigid table stays between 13.0 and 14.1 dB and the free article between 9.3 and 10.7 dB for all references; with field mounting the in-phase references give 11.2 and 11.8 dB, the measured ones 3.7 to 4.0, the worst phases 11.0. Frame 0: rigid table 11.4, 9.7, 6.9, 7.1, 6.5, 10.1; free article 13.7 to 10.9; field mounting 10.6, 9.0, 5.1, 5.3, 4.8, 8.8 dB." data="data/results/specs_barc.csv data/results/specs_frame.csv"}

**Matched laboratory (exploratory).** Writing the measured phases instead of "all in phase", at the
same levels, lowered over-test at equal coverage by 7.9 dB on the box model (6.9 to 8.9) and 3.9 dB on
the frame (3.2 to 4.5). Phases chosen worst for stress cost 7.1 and 3.7 dB against the measured ones.

**Different mounting: not supported as a general gain.** On the rigid table and the free article
the measured phases gained 0.1 and 0.3 dB on the box model, where both intervals include zero, and 2.9
(2.5 to 3.3) and 0.9 dB (0.3 to 1.5) on the frame. The families disagree. A second frame, structure 3,
gained 3.8 (3.2 to 4.5) and 3.5 dB (2.6 to 4.4) in the same two laboratories, nearly the 4.0 dB it
gained in the matched one, so the frames differ between themselves as well. A phase measured in the field describes a motion that a different mounting may not
be able to make.

**Channel limits against one scaled pattern: refuted.** The hypothesis was that limits set channel by
channel, with the nominal phase, over-test at least 1 dB more. The largest difference that way was 0.1 dB in 18
pairs of model and laboratory: the box model, three variants of it (frequency scatter halved, doubled, or replaced by
scatter in the stiffness of its parts) and the two frames, each in three laboratories. This holds for six shakers on twelve controls. With twelve forces and no
regularization, an ill-conditioned case tried in review on the box model, channel limits over-tested
10.7 dB more.

**Three patterns in turn: refuted.** The **pattern share** is the part of the flights' averaged
motion that one pattern carries. The hypothesis was a gain of at least 1 dB where that share is under
90 percent, and under 0.5 dB above it. It held in 1 of 18 pairs.

**Three further forms** were scored: two patterns in turn, every flight's own pattern in turn, and, on the
table, its six motions one at a time. None gained 1 dB over the one scaled pattern on the box model or
either frame. The six motions one at a time gave 13.4 dB on the box model and 6.8 dB on the frame, level
with own levels and measured phases on the frame (6.9 dB).

The size of the gain depends on the measure. The shift that equalizes coverage was found over all
trials together. When an independent review of the study set it for each trial instead, the gain was 4.6 dB on the box model
and 3.8 dB on the frame.

### 4.2 Where the Shakers Act

The matched laboratory copies two things from the field: the mounting and the places where the load
enters. The review separated them, with 360 trials per point (@fig-places). Its trials at the source
points gave 7.8 and 4.1 dB.

![Simulated sine: the field mounting is kept in every case and the shakers are moved. Left, over-test saved by the measured phases against "all in phase", with 90 percent intervals. Right, over-test that remains with the measured phases. One layout away from the source points per model. Rms stress of a single tone, whole response.](figures/fig4_shaker_places.png){#fig-places fig-alt="Two marker charts with four shaker placements. Gain: box model 7.8, 5.3, 2.4, 4.7 dB; frame 0 4.1, 5.5, 4.8, 1.9; frame 3 4.1, 4.6, 4.2, 1.8. Remaining over-test: box model 4.0, 4.2, 6.1, 5.2; frame 0 5.0, 4.1, 5.5, 12.2; frame 3 5.8, 5.5, 5.5, 11.7 dB." data="data/review_shaker_places.csv"}

With the shakers on the box or host frame but away from the source points, the gain was 2.4 dB on the
box model and 4.8 dB on the frame. With the shakers on the frame article itself, still
mounted, it was 1.9 dB, and the test with measured phases then over-tested by 12 dB. Only one such layout was
tried per model.

### 4.3 On the Box Model, "All in Phase" Is a Weak Baseline

On the box model, "all in phase" was worse than 90 percent of the patterns made by giving each control
a sign at random and holding it for every trial. On the frames it was not a poor pattern of that kind: 83 percent were worse
on frame 0 and 57 percent on frame 3. @fig-rules sets "all in phase" beside measured signs and beside random phases
drawn anew for each trial, which over-tested less than "all in phase" on all three models.

![Simulated sine: over-test at equal coverage for four phase rules at the same levels, in the field mounting with shakers at the field's source points. From the review's 360 trials. Rms stress of a single tone, whole response.](figures/fig5_phase_rules.png){#fig-rules fig-alt="Bar chart. In phase 11.7, 9.2 and 9.9 dB; random phases 8.9, 7.9 and 8.2; measured signs only 4.9, 7.0 and 7.7; measured phases 4.0, 5.0 and 5.8 dB for the box model, frame 0 and frame 3." data="data/review_phase_rules.csv"}

Against random phases, the measured phases gained 4.9 dB on the box model and 2.9 dB on the frame.
Rounding each measured phase to 0 or 180 degrees, so that only a sign is specified, came within 1.0 and
2.0 dB of the full phases.

### 4.4 Sweep, Dwell and Rigid Motion

**Dwell at the mean frequency.** The expectation was that dwelling at the mean tone frequency, instead
of sweeping its range, would leave the least-tested tenth of points over 3 dB lower. This was scored on a different
measure, the steady stress that does equal fatigue damage in equal time (exponent 6.4), for one scaled
pattern, with the truth computed the same way from the held-out flights and no shift to equal coverage. It was not
supported in any laboratory. On the rigid table and the free article the difference was under 0.1 dB on the box model
and 1.1 and 1.2 dB on the frame. In the matched laboratory, a late addition (Section 2.2), it was under 0.1 dB and 1.7 dB.

**Predicting the table's over-test.** The share of the interface motion that is rigid was a
natural candidate for telling when a table will do. It was not supported. Its rank correlation with
over-test was -0.47 on the frame and 0.02 on the box model. The median rigid share was 61 percent
on the box model over its three source cases and 75 percent on the frame.

## 5. Sine: How Steady the Pattern Is, and Reading It

### 5.1 Near a Resonance

The hypothesis was that the pattern between controls is steadier near a resonance, where one mode
dominates. It was refuted, and the direction was the reverse (@fig-scatter). **Dispersion** is 100 percent less the pattern
share: zero when every flight has the same pattern. On the box model its median was 9.0 percent within
half a half-power bandwidth of a resonance and 0.6 percent beyond two bandwidths, a factor of 14. On the
frame the medians were 1.7 and 0.12 percent, though only 87 of 3,888 lines lie beyond two bandwidths
there.

![Simulated sine: dispersion over 200 units, in percent, against frequency, for the first of three source patterns, held fixed. Dotted vertical lines are nominal resonances. The solid line is the pattern between controls. The dashed line is a matching measure for one phase, that of the strongest control to the source's tachometer: 100 percent less the squared length of the average unit vector at that phase. Not a stress score.](figures/fig6_pattern_scatter.png){#fig-scatter fig-alt="Two charts of dispersion in percent on a logarithmic axis against frequency, 150 to 1300 Hz for the box model and 60 to 800 Hz for frame 0. On the box model the solid line peaks near most resonances, up to about 30 percent, and falls below 0.1 percent between them. The frame has many close resonances and more, smaller peaks." data="data/pattern_scatter.csv data/pattern_resonances.csv"}

The factor is set by the scatter assumed (Section 2.2): 24 and 6.3 on the box model when the
2 percent scatter of natural frequencies was halved and doubled, and 5.1 (box model) and 2.4 (frame)
once the source pattern also varied. Only the direction is a finding. It agrees with Section 3: units whose
resonances differ slightly are at different points of a pattern that is turning fastest there.

### 5.2 Without a Tachometer

A phase between controls can be read from records with a tachometer signal, using a tracking filter
such as Vold and Leuridan's [@voldleuridan1993]. When there is none, the tone can be followed on the
strongest channel. This was tried on 800 simulated 30 s records of the box model (@fig-reading).

![Simulated sine, box model: error in the phase read between controls by four ways of reading a tone. Groups along the axis differ in frequency wander, in tone level over the floor in 1 Hz, and in the number of tones. No point is drawn where following the strongest channel read too few records. Not a stress score.](figures/fig7_reading_the_pattern.png){#fig-reading fig-alt="Relative phase error in degrees on a logarithmic axis for ten conditions and four estimators, told apart by marker and dash. At 30 dB errors are mostly under 1 degree, at 15 dB from 1.4 to 9, at 5 dB from 8 to 28. The follower on the strongest channel has no point at 5 dB." data="data/results/estimate.csv"}

With the tone 15 dB or more over the floor in a 1 Hz band, following it gave the pattern within
0.5 dB and 5 degrees of the tachometer's result in all 28 conditions. At 5 dB it did so in 2 of 12,
and in 6 of the 12 it read nothing. The tachometer's own phase was then 6 to 15 degrees out. The
hypothesis covered all levels and also asked that the peak line of the cross spectrum have over twice
the error once the tone wanders over more than a line of the spectrum. That held in 12 of the 16 conditions with 0.5 percent
wander. As written the hypothesis was refuted.

## 6. What These Results Suggest Writing Down

These are readings of simulated results, offered for trial and not as test requirements.

1. Say where the phases came from. "All in phase" is a choice, and was a poor one on the box model.
2. Use measured phases where the test's mounting and load path resemble the field's. Report both with the specification.
3. If only a sign per control can be supported by the data, the measured signs carried most of the gain
   on the box model and about half on the frames.
4. Near a resonance, expect the pattern to vary between units, and give the records it was read from.

## 7. Limits

### 7.1 The Models

- **Simulation only.** Linear models, no control loop, no shaker or amplifier limits, no measured data. No
  result here is a statement about a real test.
- **Two families.** Frames of one generator are one family, and the two families disagree on the gain where the mounting differs, so no general statement on that gain is supported (Section 4.1).
- **One control layout** per structure, twelve channels.

### 7.2 The Sine Study

- **Assumed scatter.** The results depend on the unit and source scatter chosen, and the matched
  laboratory assumes a mounting identical to the field's apart from unit scatter.
- **Order of work.** The matched laboratory was added after quick runs of the other two had been read.
- **Next.** A follow-up study is planned with signs only, and with a mounting that departs from the
  field's by steps.

### 7.3 Use

Methods are published for research and use at the reader's own risk; whoever applies one to a test is
responsible for protecting the equipment.

## How This Was Made

The text, the figures, the code that draws them and the simulation scripts were written with Claude
Code, an AI coding assistant running Anthropic's Claude Fable and Claude Opus models, under Kevin Cross's direction. The independent review of the study
that the text names was also made with AI assistance, in a separate session within the project, and not by an outside reviewer. The author is responsible for
every word, number and line of code. The study used the pre-release working state of the Hertzforge package.

## Acknowledgments

This work rests on the published work of others, credited by name, in particular D. O. Smallwood's
writing on multiple-input testing, and the authors of the box-and-component challenge structure.

## References

Vold and Leuridan (1993) was read as an abstract only; the other sources were read in part.

::: {#refs}
:::
