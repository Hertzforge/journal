---
# Filled in by the editors at publication.
id: "2026-030"
version: 1
date: "2026-12-24"
doi: "10.5281/zenodo.25618640"
doi_latest: "10.5281/zenodo.25618639"
note: First published.

# Filled in by the authors.
title: "Shock Specifications for Several Shakers: What a Shock Response Spectrum at Each Control Leaves Open, Studied in Simulation"
type: Research Article
evidence: simulator
evidence_note: "Simulations only: open loop, linear, on finite element models, with no hardware, no shaker model and no control loop. One box-and-component model and two frames of the Open Benchmark Set, six control channels each. Hypotheses were written before the runs they judge; results that were not are called exploratory where they are given. Results are scored by stress inside the article over its whole response, except where acceleration is named; the study recorded no score by third octave."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: ["Conceptualization", "Methodology", "Software", "Validation", "Formal analysis", "Investigation", "Data curation", "Visualization", "Writing: original draft", "Writing: review and editing"]
implemented_in: "Hertzforge's Specify package, in development and not yet public when this version was published (https://github.com/Hertzforge/Hertzforge). A later version of this article will name the release that carries it."
benchmarks: "Structures of the Hertzforge Open Benchmark Set, frame-12x6-realistic: 0 and 1. The set's own problems and scores were not run."
contents: true
abstract: >
  A shock test with several shakers needs a level at each control point and some statement of how the
  controls move relative to each other. The usual level is a shock response spectrum (SRS), which
  carries no timing. The gap was studied in simulation, open loop, on linear finite element models
  of two families, one box-and-component model and two frames, with six control channels each; nothing
  here was measured on hardware.
  With every control SRS exact, random delays of up to 2 ms either way and random signs
  spread the median stress output over 4.6 and 4.8 dB on two model families, short of the 6 dB
  written beforehand. One delay and one sign per control did not repair it, and SRS limits on sums
  and differences of control pairs did not do so on both families. The rule used to synthesize the
  pulses changed the stress error by 1.0 to 1.7 dB rms, the same order as the additions to the
  specification. It raised the error on one family and lowered it on the other, and no direction is
  supported.
---

## Summary

Every result below is simulated.

- An SRS at each control leaves the relation between controls open. With every SRS exact, changing
  only delay and sign gave the median stress output a 5 to 95 percent range of 4.6 dB on the box
  model and 4.8 dB on a frame. The hypothesis of more than 6 dB was not supported.
- Delay errors up to 0.1 ms cost 0.55 and 1.07 dB rms in stress; up to 2 ms, 1.90 and 2.70 dB.
- One delay and one sign per control, read by correlation, were refuted as a sufficient addition.
  Energy centroids and pair spectra inside the SRS band were not supported.
- The synthesis rule changed the error by an amount of the same order as the additions, with opposite
  signs on the two families. Pulses all centered on one instant with one polarity gave 3.45, 2.68 and
  3.76 dB rms on the box model and two frames, against 2.48, 4.38 and 4.93 dB for a solver with
  scattered starts aimed at the same spectra. With the article's damping set to that of the SRS, the
  centered pulses had the larger error on all three, but not decisively on either frame.

## 1. The Gap

### 1.1 What a Level at Each Control Leaves Out

With one shaker and one control, a level is nearly the whole specification. With several controls
the same levels can be met by motions that push the article's feet together or pull them apart. The
stress inside the article differs between the two.

A random vibration specification carries this as coherence and phase between controls. A shock
specified by SRS does not. The **shock response spectrum** is the peak response of a set of
single-degree-of-freedom oscillators, one per frequency, to the pulse. It keeps the peak and drops
the time at which it occurred and its sign.

This article asks one question: is an SRS at each control enough, or must something about timing
between controls be specified?

A companion article takes up the phases of a several-shaker sine reference [@crosssine2026].
There, on the box model, measured signs alone kept most of the gain of the measured phases.
The two studies share the box model, one frame and the same underlying question. They differ in
laboratory, reference and score, and can be read separately.

### 1.2 Published Work on Shock

The companion survey sets out the published methods [@crosssurvey2026]. Four points matter here.

**Events and axes.** The first step is to decide whether several shocks came from one event
[@sisemore2020, p. 39]. In that report's example, three axes peaked at 68, 49 and 24 g and moved in
step, for a true peak of about 87 g along a slanted line; 68 g on every axis at once could give 118 g
[@sisemore2020, pp. 37-38].

**Standards.** MIL-STD-810H's multi-exciter method has no procedure for an SRS at several points.
Shock enters through replication of measured waveforms [@mil810h2022, Method 527.2]. None of the
standards read for an earlier survey gives a tolerance on timing between control points in a shock
test [@cross2026shock]. NATO's superseded AECTP-400 says of the SRS that "Phase information and
response mode recombination are lost" [@aectp400, Method 417, Annex C, 4.6].

**Neighboring fields.** Seismic qualification pairs a response spectrum per axis with ceilings on
likeness between axes, about 0.5 on coherence and 0.3 on correlation, according to a presentation on
IEEE 344 [@ibanez2008]; the standard itself was not read. Those ceilings keep axes independent and do
not set timing. In earthquake engineering, a response spectrum method for structures with several
supports also needs the coherence and travel delay between supports [@derkiureghian1991].

**Several shakers.** One published method controls an SRS at several points and builds its references
with random time delays drawn from a normal distribution, or from measured records [@zheng2023, read as an abstract]. One vendor describes finding shocks that meet a maximum cross-correlation, which is the
vendor's own claim [@musella2023]. A 2026 review calls for "inter directional peak time offsets to
define synchronization rules and tolerance boundaries" [@dong2026, p. 33].

Apart from replicating a recorded waveform, no shock specification for several shakers that sets the
timing or phase between control points alongside an SRS was found in the searches recorded
[@crosssurvey2026]. Replication avoids the question where a good record exists [@cross2026twr].

For shock tests with several shakers, what a test sheet states for polarity and timing between controls is not
settled practice.

## 2. Models, Setups and Scores

### 2.1 The Structures and the Setups

Two families of structure were used (@fig-structures).

The **box model** is a finite element model, built from solid elements, of the public box-and-component
structure known as BARC, the Box Assembly with Removable Component [@rohe2019]. A bracket-shaped
component stands on a slotted box. The component is the test article; the box is what it is mounted
on in the field.

The **frames** are tube frames of beam elements from the Open Benchmark Set [@cross2026obs]. Structure
0 is the first frame and structure 1 the second; "the frame", without a number, is structure 0.
Frames of one generator count as one family.

![Simulated structures. Left, the box model, with the box in light gray and the component, which is the test article, in dark gray; triangles mark the four box corners where forces act in the field, and open circles mark the two feet whose three translations each are the six controls. Right, benchmark frame structure 0, drawn from its beam elements, with its mount points, its lumped masses and the five points that carry its six control channels.](figures/fig1_structures.png){#fig-structures fig-alt="Two three-dimensional views. Left: a light gray box, open at the front and slotted along its top, carrying a dark gray bracket with two feet; black triangles at four bottom corners and one white circle at each foot. Right: a rectangular frame of tubes with cross members, white squares at four lower corners, seven black dots for lumped masses and five white circles for controls." data="data/frame_nodes.csv"}

@fig-labs shows the setups. In each, the "field" and the "laboratory" are different simulations, and
the laboratory is assumed to reach its reference as closely as its shakers allow. There is no control
loop, noise in the drive, shaker limit or nonlinearity.

![Simulated setups of the box model, not to scale. The box is the structure the test article is mounted on in the field. For the frames, the field forces act on the frame itself and the laboratory uses six shakers on it.](figures/fig1b_laboratories.png){#fig-labs fig-alt="Two schematic drawings side by side, each with a dark block labeled test article standing on two feet, with a control point at each foot. Field: the feet are on a box pushed by four forces at its corners. Shock laboratory: the feet are on two separate heads, and the control motions are imposed on the heads."}

### 2.2 Shock: Setup and Score

**Setup.** Field events come from two or three forces, each a half sine of 0.15 to 0.8 ms or a
decaying burst between 300 and 2000 Hz, followed 2 to 6 ms later by its opposite. On the box model
the forces act at corners of the free assembly, and the laboratory holds the component on two rigid
heads with three translations each: six controls. On the frames the forces act at gauge points away
from the controls, and the laboratory imposes six control motions through the inverse of the frame's
response to six shakers. The SRS uses the **maximax** convention (the largest response of either sign,
during or after the pulse) at Q 10 and sixth-octave spacing, from 80 to 3225 Hz on the box model and
40 to 2032 Hz on the frames.

**Score.** The outputs are peak stress over time inside the article: von Mises stress at 240 gauges
on the box model, and fiber stress in 96 elements on the frames. The reference is the event's own
control waveforms played in the same laboratory model, and not the stress in the field, so the
difference between field and laboratory mounting is not in the score.

- **Stress error** is the root mean square, over outputs, pulse sets and events, of 20 log10 of the peak
  with the test pulses over the peak with the event's own waveforms. It includes any average
  over-test or under-test. The **mean error** is the plain average of the same dB values.
- For the floor (Section 5.1), the reference is one control's waveform played on all controls in the same fixed
  proportion as the synthesized one.
- **Stress range** (Section 4.1) is found at each output as the 95th less the 5th percentile of its peak
  in dB over the altered versions of one event: 120 versions, or 60 where only delay or only sign is changed. The median output is the median of those ranges and the
  95th percentile output their 95th percentile, each averaged over four events.
- **Coverage** (Section 5.5) is the share of outputs at or over the 95th percentile of 200 other events
  played in the same laboratory model.

Peak acceleration away from the controls was scored the same way. An interval given with a ratio of
stress errors is a 95 percent interval from resampling events.

### 2.3 Which Score Governs

The project's rule is that a stress score over the whole band governs and scores by third octave
stand beside it. That rule was set after this study ran. Every stress
result here is a whole-response score. No third-octave score was recorded, and nothing was rescored.

### 2.4 The Software

The study used a pre-release working state of Hertzforge's Specify package, which holds the shock
synthesis and shock control laws described here. The package was in development and not yet public when
this version was published. The behavior described is that of the pre-release state and may differ in the
release; a later version of this article will name the release. The study's scripts and result tables are in this article's `code/` and `data/` folders.

## 3. Shock: What the Mathematics Fixes

Let $a_i(t)$ be the acceleration at control $i$ and $S_{\mathbf c}(f)$ the maximax SRS of the combined
signal $\sum_i c_i a_i(t)$. Three derived results follow; none is a simulation.

**Per-control spectra fix the axes only.** The oscillator is linear and the maximax SRS is the
largest absolute value of its output, so

$$ S_{\mathbf u+\mathbf v}(f) \le S_{\mathbf u}(f) + S_{\mathbf v}(f), \qquad S_{\lambda\mathbf c}(f) = |\lambda|\, S_{\mathbf c}(f). $$

In mathematical terms $S_{\mathbf c}$ is a **seminorm** in $\mathbf c$: a size that obeys the triangle
rule and may be zero for a combination that is not zero, as when two controls move identically and are
subtracted. Specifying each control's SRS fixes this size along the axes only. Any limits set on combinations must
obey the triangle rule, or no pulse can reach them all.

**Each mode sees one combination.** If the control motions are imposed and hold the article at its
base, the peak of each mode equals the SRS of one combination of the controls, taken at that mode's
frequency and damping. The combination comes from the mode's participation in each control motion. On
the box model this held to between 0.01 and 0.22 dB. It is a result for a held-base laboratory only.
It does not hold for the frames as modeled, where it missed by 9 to 11 dB rms.

**Pairs are enough for one ring.** For a single, slowly changing narrow-band ring, the spectra of the
sum and difference of every pair fix the SRS in every direction:

$$ S_{\mathbf c}^2 = \sum_i c_i^2 S_i^2 + \sum_{i<j} \frac{c_i c_j}{2}\left(S_{i+j}^2 - S_{i-j}^2\right). $$

Directions in which the motion nearly cancels are excepted. Real shocks are broadband, so the
relation was tried on the simulated events. Pair spectra predicted the SRS in other directions to
1.2 to 1.6 dB rms over the three models; ignoring the pairs gave 2.1 to 3.0 dB. The hypothesis asked for
1 dB rms and would have been refuted over 2 dB, so it was neither met nor refuted. Its second part, 3 dB
at the 95th percentile, was met at 2.3 to 2.4 dB.

## 4. Shock: How Much Timing Matters

### 4.1 Every SRS Exact, Timing Random

Four events on each of two models were replayed with each control's waveform shifted by a random
delay of up to 2 ms either way, given a random sign, or both. Neither change alters a control's
SRS, so every version meets a per-control specification exactly.

The median stress output had a 5 to 95 percent range of 4.6 dB on the box model and 4.8 dB on the frame
(@fig-size). A second program, written for an independent review of the study, gave 4.1 dB on the box model, from 3.0 to
5.6 dB over events. The hypothesis was a range over 6 dB at the median output, to be refuted under 3
dB. It was not supported. With the field waveforms, delay and sign together passed 6 dB only at the
95th percentile output, at 6.8 and 7.2 dB.

Synthesized pulses in place of the field waveforms gave 3.8 to 4.9 dB for delay and sign together. They
were made by the synthesis rule of Hertzforge, the software package used for the study, in a compact form
and with the duration held. The package refused many of the event spectra for the compact form. There the
study's solver supplied the closest pulse of the same kind (Section 5.3): 16 of 24 channels on the box
model and 17 of 24 on frame 0. Of the 18 cases run (two models, three kinds of pulse, three kinds of
change), one passed 6 dB at the median output: the compact pulses on the box model with signs alone
changed, at 6.5 dB (4.1 to 8.3 dB over four events).

With the field waveforms, delay alone gave 3.9 dB on the box model (3.8 dB by the review's program) and
4.5 dB on the frame. Sign alone gave 4.7 dB (4.1 dB by the review's program) and 5.1 dB, as much as
delay and sign together. For peak acceleration away from the controls, delay and sign together
gave 3.0 and 4.7 dB.

![Simulated shock: 5 to 95 percent range of peak stress inside the article when every control SRS is exact and only delay (up to 2 ms either way), sign, or both are changed. Markers are means over four events. Large markers are the median stress output, with bars from the lowest to the highest event; small markers are the 95th percentile output. Whole-response stress.](figures/fig2_timing_size.png){#fig-size fig-alt="Marker chart with three groups. Median output: box model 4.6, 3.9 and 4.7 dB, frame 4.8, 4.5 and 5.1 dB for delay and sign, delay alone and sign alone. Small markers for the 95th percentile output lie between 5.6 and 8.3 dB. A dashed line marks 6 dB and a dotted line 3 dB." data="data/e1_size.csv"}

This is a stress case. A controller does not normally scatter its delays at random. In the
pre-release state of the package, the shock control laws that corrected timing by default kept each
control's delay within 2 ms either way of the first control's. The delays started from zero and
moved toward measured ones.

### 4.2 How Close the Delays Must Be

@fig-delay shows the stress error, against the same event with its delays unchanged, when only the delays are wrong. Errors of up to 0.1 ms cost 0.55
dB rms on the box model and 1.07 dB on the frame. Errors of up to 2 ms cost 1.90 and 2.70 dB. The
frame's 0.1 ms is 1.6 samples of its record, so that point is coarse.

![Simulated shock: peak stress error against the largest delay error on each control, with every control SRS exact and signs correct. Whole-response stress, 30 draws a point. The frame's curve starts at 0.1 ms, since 0.05 ms is less than one of its samples.](figures/fig3_delay_error.png){#fig-delay fig-alt="Line chart on a logarithmic delay axis from 0.05 to 2 ms. The box model, a solid line with filled circles, rises from 0.29 to 1.9 dB rms. The frame, a dashed line with open squares, rises from 1.07 at 0.1 ms to 2.7 dB rms." data="data/e1_delay_error.csv"}

## 5. Shock: What Could Be Added to the Specification

### 5.1 The Candidates

Pulses were synthesized from wavelets to meet each candidate specification taken from an event, and
played on the laboratory model. Eight events were used on the box model and frame 0, four on frame
1, with six pulse sets per event. A set counted only if it met its own specification within 1.5
dB rms, with up to four random starts. Of 1,368 sets, 1,367 did. The 20 aligned sets of Section 5.3
were not screened this way; one of them missed by 1.51 dB.

The candidates start from an SRS at each control and add one of the following:

- the **energy centroid**, the mean time of each control's energy, a quantity used in published shock
  synthesis with temporal moments [@cap1997];
- one delay and one sign per control, read by correlation with the first control, or the same by
  frequency band;
- timing shared by all controls with one sign each;
- SRS limits on the rigid-body motions, on pair sums, on pair sums and differences, or on 64 further
  directions;
- SRS limits in the article's own mode directions, which needs a model and was run on the box model only.

A specification cannot be expected to reach zero error, since many waveforms share one SRS. The **floor** is the error
when a single synthesized waveform drives all controls in fixed proportion, which is the freedom a
one-axis SRS already leaves. @fig-candidates shows the results.

![Simulated shock: peak stress error for each candidate specification. Bars run from the lowest to the highest event. The shaded row aims at the first row's specification with a different synthesis rule (Section 5.3). The article has its own damping, not that of the SRS. Whole-response stress.](figures/fig4_shock_candidates.png){#fig-candidates fig-alt="Horizontal marker chart with 13 rows and three markers per row. SRS at each control: box model 2.5, frame 0 4.4, frame 1 4.9 dB rms. Pair sums and differences: 3.3, 4.3, 3.2. Aligned pulses: 3.5, 2.7, 3.8. Floor: 2.2, 2.7, 2.1. Bars overlap across most rows." data="data/e2_narrowing.csv"}

### 5.2 What Each Addition Did

**One delay and one sign per control: refuted.** The hypothesis was that these halve the stress
error, to be refuted if the ratio to the SRS alone stayed over 0.8. The ratio was 0.97, 1.00 and 0.84
on the three models.

**Energy centroid: not supported.** The ratio was 1.02, 0.98 and 0.98.

**Pairs inside the SRS band: not supported.** Against per-control spectra met with the same
enlarged set of wavelets, pair limits gave a ratio of 1.34 on the box model (interval 0.96 to 1.76),
0.87 on frame 0 (0.70 to 0.99) and 0.61 on frame 1 (0.47 to 0.78). The two families disagree in sign.
The written hypothesis, that pairs come within 1.5 times the floor, fell between its marks at 1.53,
1.62 and 1.54.

One event on the box model shows a mechanism for the harm. The stress carried by the modes was
within 1.5 to 2.4 dB rms of the event's, but the static stress from the two feet moving apart was 7
to 11 dB high. An acceleration SRS that starts at 80 Hz does not bound the slow displacement between
the feet.

The result also moved with the solver (@fig-start). The solver scatters the start times of its
wavelets. When the review changed only the width of that scatter, on four events, the box model's
ratio went from 1.49 to 0.98.

![Simulated shock: stress error with pair limits over stress error without them, for three widths of the solver's starting scatter. Four events, three pulse sets each. Below 1, pairs help. Whole-response stress.](figures/fig5_start_spread.png){#fig-start fig-alt="Two line charts against a starting spread of 10, 30 and 60 ms. Left, pairs inside the band: box model, solid with circles, 1.49, 1.40, 0.98; frame 0, dashed with squares, 0.84, 0.77, 0.79. Right, with low band and Q 50 added to both: box model 0.72, 0.83, 0.74; frame 0 1.16, 0.88, 0.83. A dotted line marks 1." data="data/start_spread.csv"}

### 5.3 The Synthesis Rule

A specification says which pulses are allowed, and a synthesis rule picks one. The study's solver
scatters wavelets in time. The pre-release package's own rule for a several-shaker shock did the opposite: at
each control, one wavelet per specified frequency, all centered on one instant with one polarity,
unless a duration was also asked for.

Both rules were aimed at the same SRS at each control (@tbl-synthesis). Their stress errors differed by an amount of
the same order as the additions made. On frame 0 the difference was larger than any addition gave. On
the box model and frame 1, pairs with 64 further directions changed the error more, by +1.80 and -1.81
dB (@fig-candidates).

```{=typst}
#block(breakable: false, width: 100%)[
```

| Synthesis | Box model | Frame 0 | Frame 1 |
|:---|---:|---:|---:|
| SRS at each control, scattered solver | 2.48 | 4.38 | 4.93 |
| SRS at each control, aligned pulses | 3.45 | 2.68 | 3.76 |
| SRS at each control, scattered solver, richer wavelets | 2.47 | 4.98 | 5.24 |
| Pair limits added, scattered solver, richer wavelets | 3.30 | 4.34 | 3.18 |

: Simulated stress error, dB rms. The choice of synthesis against the choice of specification, whole-response stress, with the article's own damping. The pairs were made with the richer wavelets of the third row. {#tbl-synthesis tbl-colwidths="[52,16,16,16]"}

```{=typst}
]
```

The aligned rule raised the error by 0.97 dB on the box model and lowered it by 1.70 and 1.17 dB on
the frames; on frame 0 it equaled the floor. The ratio of the two errors was 1.39 (1.08 to 1.82) on
the box model, 0.61 (0.48 to 0.85) on frame 0 and 0.76 (0.54 to 0.92) on frame 1. Against the same
first row of the table, adding pairs changed the error by +0.82, -0.04 and -1.75 dB. The comparison of
specifications in this article is therefore partly a comparison of solvers.

Aligned pulses gave lower stress on average on all three models: the mean error moved from -0.2 to
-2.4 dB on the box model, from +3.2 to -0.4 dB on frame 0 and from +4.3 to +2.6 dB on frame 1. The
scattered solver over-tested the frames, so lower stress came closer to the event there, and on the box
model it became an under-test.

The better result on the frames is not general. When the article's damping was set equal to that of the
SRS (Q 10), the aligned pulses had the larger error on all three models: 3.20 against 2.60 dB rms on the
box model, 3.54 against 2.65 on frame 0 and 3.15 against 2.40 on frame 1. The ratios were 1.23 (1.00 to
1.51), 1.34 (0.77 to 1.96) and 1.31 (0.89 to 1.55), so the reversal is not decisive on either frame. The
aligned pulses again gave lower stress on average, and here that was an under-test: the mean error was -1.5, -1.4
and -2.0 dB, against -0.2, +0.5 and -0.5 dB for the scattered solver.

The aligned result is thinner than the rest. It has one pulse set per event and followed its SRS less
closely (about 1.3 dB rms against 0.8). The pulses were made and scored in the study's own runs, but the
study's write-up left the comparison out; it was drawn during review from the saved results.
The package refused many of the raw event spectra. Where it did, the study's solver supplied the
closest pulse of the same aligned kind: 32 of 48 channels on the box model, 27 of 48 on frame 0 and 10 of
24 on frame 1, or 57.5 percent in all. The result is mostly for the study's imitation of the package's
rule. In that pre-release state, when no duration was asked for, a spectrum was
refused, with its worst point named, if no wavelet length tried, from 5 to 15 half cycles, brought every
point inside the required band within 40 passes.

### 5.4 Lower Frequencies and a Second Damping

The displacement mechanism in Section 5.2 suggested two extensions, tried on new events: carry
the spectra two octaves below the band, and add a second set at Q 50, closer to the article's own
damping. They were designed after results had been read, so gains found with them are exploratory (@fig-extended).

![Simulated shock: peak stress error with spectra extended two octaves below the band, given at a second damping (Q 50), or both. Bars run from the lowest to the highest event. On frame 0 some pulse sets could not be made: 39, 46 and 43 of 48 exist for the second row, the pairs with Q 50, and the floor. Whole-response stress.](figures/fig6_shock_extended.png){#fig-extended fig-alt="Horizontal marker chart with seven rows. Box model: SRS at each control 2.6, extended 3.4, pairs 3.5, pairs with low band 2.3, pairs with Q 50 4.2, pairs with both 2.4, floor 2.5 dB rms. Frame 0 runs from 4.5 to 5.7 except the floor at 3.0. Frame 1 runs from 5.5 down to 2.8, floor 2.2." data="data/e2b_extended.csv"}

- **Low band, box model (exploratory).** It lowered the pairs' error to 0.67 of its value without the
  extension. It undid harm the pairs had done there: against SRS at each control alone the ratio was
  0.89 (0.77 to 1.03). It had no effect on the frames.
- **At least 2 dB from the low band: refuted.** The gain was 1.16 dB.
- **Both extensions, box model (exploratory).** Pairs gave less error than single controls extended
  the same way, at a ratio of 0.73. Part of that is a rise in the denominator: against plain
  spectra at each control the ratio was 0.94 (0.79 to 1.09). On frame 0 the ratio ran from 0.83 to
  1.16 with the solver's starting scatter (@fig-start, right). On frame 1 it was 0.55 (0.45 to 0.67, four
  events), but the starting scatter was not varied there. Against plain spectra at each control the ratio
  was 0.81 (0.69 to 0.96) on frame 0 and 0.51 (0.43 to 0.60) on frame 1.
- **At least a third on both main models: refuted.** The rule written beforehand called a ratio
  within 10 percent of 1 on either model a refutation, and frame 0 gave 0.91 over all sets made (0.82 on the sets that both could make).
- **Reaching the floor.** On the box model the extended pairs did, at 0.99 of it; on frames 0 and 1
  they stayed at 1.57 and 1.29 times the floor. The box result says little, since on the same
  events spectra at each control alone were already at 1.05 of
  that floor (0.93 to 1.22).

### 5.5 Limits From Several Events

A specification normally envelopes several events. Limits were set from twelve events at the P95/50
normal tolerance limit, which is meant to cover 95 percent of events with 50 percent confidence, on 36 combinations of the six controls: each control and every pair sum and difference. Such statistical limits
on directions relate to published work on multivariate tolerance limits for multi-axis tests [@watts2024].

**They can be met on average.** Synthesized pulses met them to 0.59 dB rms on the box model and 0.71 dB on
the frame, for all 36 sets tried. The worst single point of a set averaged 2.8 and 3.3 dB.

**They can contradict each other.** Enveloping each combination separately can break the triangle
rule of Section 3. It did at 3.8 percent of frequency-pair points on the box model and 0.4 percent on
the frame, over three draws of events. Those limits cannot all be reached.

**Better coverage: not supported.** Against 200 held-out events played in the same laboratory model, limits with pairs brought 74.2
percent of stress outputs on the box model to the 95th percentile or over, where limits on
controls alone brought 45.1 percent, but with more scatter between pulse sets (1.9 against 1.6 dB). On
the frame the order reversed, at 93.7 and 97.0 percent. New draws of twelve events, judged against the
same held-out events, gave 94.3 and 81.5 percent on the box model and nearly full coverage either way on
the frame. With both extensions the box model gave 86.5 and 85.7 percent. Coverage on the frame came from
over-test: with the study's solver the median output was 4.1 to 7.3 dB over the 95th percentile in every
form.

## 6. What These Results Suggest Writing Down

These are readings of simulated results, offered for trial and not as test requirements.

1. State whether the spectra come from one event. If one simultaneous record is usable, replicating it
   avoids the open question.
2. State polarity between controls, and say how the pulses are to be synthesized. In these simulations
   the synthesis rule moved the stress error by 1.0 to 1.7 dB with the target spectra unchanged, up on
   the box model and down on the frames. No one rule is supported as the better.
3. Do not count on one delay and one sign per control to stand in for the event.
4. If spectra of pair sums and differences are given, look at the slow displacement between controls as
   well, and check the limits against the triangle rule. No limit on that displacement is proposed here,
   because none was tested (Section 7.2).

The statement that the pre-release package attached to a set of shock specifications said that timing and
coherence between control points were not carried and that simultaneous records should be replicated where that
matters.

## 7. Limits

### 7.1 The Models

- **Simulation only.** Linear models, no control loop, no shaker or amplifier limits, no measured data. No
  result here is a statement about a real test.
- **Two families.** Frames of one generator are one family, and several results differ in sign between it and the box model.
- **One control layout** per structure, six channels.

### 7.2 The Shock Study

- **Mounting not scored.** The shock score compares pulses within one laboratory model. It does not say how
  far that laboratory's stress is from the field's.
- **Few events.** Shock intervals resample 4 to 8 events, and intervals from so few run narrow. For aligned against
  scattered pulses, a t interval on the log of the ratio stays clear of 1 on frame 0 only. The limits of Section 5.5 were judged
  against one group of 200 held-out events.
- **Solver dependence.** The comparisons of specifications depend on how pulses are found.
- **The frames' inverse.** Imposing motions through an inverse can excite sharp responses that belong to
  the laboratory. This is a plausible reason that one frame stayed above the floor, and was not tested. One pointer: with
  the damping set to Q 10, the error of the SRS at each control alone fell from 4.38 to 2.65 dB rms on
  frame 0 and from 4.93 to 2.40 on frame 1.
- **Order of work.** The extensions of Section 5.4 were designed after earlier results existed. Results
  from the first draw of the several-event study had also been computed by then.
- **Next.** A follow-up study is planned with the synthesis rule as the variable, on more events of both
  families.
- **Further work: relative displacement between controls.** Whether a specification for several shakers
  should limit the slow displacement between controls, and at what value, was not studied. It is a topic
  for further work.

### 7.3 Use

Methods are published for research and use at the reader's own risk; whoever applies one to a test is
responsible for protecting the equipment.

## How This Was Made

The text, the figures, the code that draws them and the simulation scripts were written with Claude
Code, an AI coding assistant running Anthropic's Claude Fable and Claude Opus models, under Kevin Cross's direction. The independent review of the study
that the text names was also made with AI assistance, in a separate session within the project, and not by an outside reviewer. The author is responsible for
every word, number and line of code. The study used the pre-release working state of the Hertzforge package.

## Acknowledgments

This work rests on the published work of others, credited by name, in particular the shock
specification work of C. Sisemore, V. Babuska and R. X.
Flores, and the authors of the box-and-component challenge structure.

## References
