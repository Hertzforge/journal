---
# Filled in by the editors at publication.
id: "2026-029"
version: 1
date: "2026-12-24"
doi: "10.5281/zenodo.25618638"
doi_latest: "10.5281/zenodo.25618637"
note: First published.

# Filled in by the authors.
title: "When the Field Gauges Are Not the Laboratory's Control Points: How Many Gauges Are Enough, and Which Checks Can Be Trusted, in Simulation"
type: Research Article
evidence: simulator
evidence_note: "Simulations only, on linear finite element models: one box-and-component structure and three frames from one generator, so two model families. 160 simulated flights in the main study and 160 in a second experiment. Open loop; mode shapes from models, none measured; no hardware test. Errors are scored in the study's own bands, not in third octaves or over the whole test range. A separate AI-run check inside the project (the reviewer below), not an outside peer review, reran 20 of the 160 main flights and rebuilt every result table from the saved scores; the levels claimed are that check's. Its own small trials, of 6 or 20 units, have not been repeated."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: ["Conceptualization", "Methodology", "Software", "Validation", "Formal analysis", "Investigation", "Data curation", "Visualization", "Writing: original draft", "Writing: review and editing"]
implemented_in: "Hertzforge's Specify package, in development and not yet public when this version was published (https://github.com/Hertzforge/Hertzforge). A later version of this article will name the release that carries it."
benchmarks: "Three frames (0, 1 and 2) from the Hertzforge Open Benchmark Set's structure generator; the benchmark's own test problems and scorer were not used"
contents: true
abstract: >
  A field record is often taken at gauges that are not where the laboratory will control its test.
  Response expansion fills the gap: the motion at the gauges is fitted with the structure's mode
  shapes and the fit is read at the control points. This article asks how many gauges that needs and
  what check tells the user it can be trusted. Everything is simulated, open loop, on linear models:
  a box with a bolted component and three frames of one generator, with units that differ from their
  models. With the fit studied, which uses modes within a factor of 1.5 of the band, the channels needed
  for a median error of 3 dB in acceleration level followed the number of fitted modes better than the
  number inside the band: a median of 1.3 channels per fitted mode, 1.6 at the 90th percentile, leaving
  out nine of 64 bands that never got there. The count of all modes up to the band's top served as well,
  and with the narrowest fit the need did not follow the fitted modes on the box. Beyond twice the fitted
  modes, more channels gained little.
  No check could be trusted alone. Requiring 1.5 channels per fitted mode, a multiple chosen
  after the results were seen, let through 2 to 3 percent false passes when large layouts were
  pooled in, but at the smallest count that meets it up to 17 percent of cases were over 3 dB.
  Leaving each gauge out in turn and predicting it from the others, with every gauge held to 3 dB,
  rejected 94 to 99 percent of good cases, and a looser form passed too many bad ones on the frames.
  Rehearsing the flight on perturbed models did best, but on the same kind of error it was scored
  against. In small trials with other kinds it held against several; with loosened joints it failed in
  stress on all three frames and in acceleration on one. Neither
  check made before the flight protected stress when the model was far from the unit. A first result,
  that a test can meet every gauge and miss by 6 to 16 dB elsewhere, was mainly an unregularized
  inverse of a badly conditioned square control set; with regularization 0.8 dB remained on the box and
  3.9 to 6.2 dB on the frames.
---

## Summary

A laboratory vibration test with several shakers is controlled at chosen points on the test article.
The field record it should reproduce was often taken at other points. Response expansion estimates
the motion at the points without gauges from the points with them, by way of the structure's mode
shapes. This article reports a simulated study of two questions: how many field gauges are enough,
and what tells the user that the expanded result can be trusted. "Good" here means an error of
3 dB or less in the rms level of a frequency band, taken as an rms over many points that had no
gauge. That limit is this project's own.

Every result is simulated, open loop, on linear models. No hardware was used.

**What held:**

- **For the fit studied, the count follows the fitted modes.** The channels needed for a median
  acceleration error of 3 dB were 1.3 times the fitted modes in the median band and 1.6 times at the 90th
  percentile. Nine of the 48 frame bands never got there with 90 channels and are left out of those
  figures. All modes up to the band's top were as good a guide, and the study cannot separate the two.
  With the narrowest fit tried, the need did not follow the fitted modes on the box, where five of 16 bands
  never reached 3 dB.
- **Past about twice the fitted modes, more channels gain little.** From two to four times, the median
  error fell by less than 0.5 dB. On the frames this was seen only below 120 Hz.
- **Channels count, not gauges.** In designed layouts, single-axis gauges at more places did about as
  well as triaxial gauges with the same number of channels, or better.

**What did not hold:**

- **Counting the modes inside the band.** It was the poorer guide.
- **Placing gauges with stress in mind.** It lowered the median stress error by 0.01 to 0.14 dB, where
  0.5 dB had been expected.
- **The check after the flight, as a pass or fail at 3 dB.** Holding every gauge to 3 dB rejected
  94 percent (box) and 99 percent (frames) of the good cases. Holding only the rms over the gauges
  to 3 dB let through 17 percent false passes on the frames. A limit set on the box did not carry over
  to the frames.
- **The checks before the flight as a guard on stress.** With a large model error, the counting rule gave
  false passes in stress of 48 percent (box) and 25 percent (frames), and the rehearsal did no better.

**What is only exploratory:**

- **A counting rule of 1.5 channels per fitted mode.** The multiple was chosen after the results were
  seen, and a program that buys the smallest count allowed by the rule gets a worse rate than the rule's
  pooled figure.
- **A rehearsal against errors it had not drawn.** On 20 units a kind, its false passes in acceleration level
  were 5 percent or less for errors in mass, damping, the host and local stiffness. With loosened joints they
  reached 33 percent on one frame, and about 36 percent in stress on all three.
- **A fit that weights every mode by how much it is expected to respond.** It needed fewer channels when
  the places of the loads were known and could do worse than the ordinary fit when they were assumed wrongly.

One large number needs its cause beside it. Solving twelve shakers for twelve control channels with a plain
inverse met every control exactly and missed elsewhere by 6 to 16 dB in the median. A lightly
regularized inverse brought that down to 0.8 dB on the box and 3.9 to 6.2 dB on the frames.

## 1. The Problem

Gauges for a flight or a road test are chosen early and usually stay the same through a program, and
there are rarely many of them. The laboratory later needs targets where its control accelerometers can sit, which may
not be where the field gauges were. The missing targets can be estimated, or the program can fall back
on a zone level, one spectrum applied to a whole region of the structure with no relation stated
between points.

The usual way to estimate them is to assume that the motion is a sum of known shapes. The amount of each
shape is fitted at the gauges, and the fitted sum is read at the points without gauges. The shapes
are usually mode shapes from a finite element model. They can also be shapes measured in a laboratory.

Adding gauges after the flight is not possible. So there are two questions: before the flight, how many
gauges, and where; and after it, whether what they recorded supports a target at points they did not
record. "How many are enough" has no answer until four things are fixed: the error allowed, the frequency
band, the kind of response (acceleration or stress), and how good the model is. The study fixes each of
them and says how.

### 1.1 What Is Published

**Expansion between points.** Mayes, Ankers and Daborn used 30 field gauges to predict 14 others on a
structure in a reverberant acoustic field [MayesAnkersDaborn2020]. A fit of mode shapes over the whole
band was good up to about 900 Hz. Fitting the same model's shapes in four separate bands extended the range,
with errors in single spectra above 1,000 Hz of "roughly one order of magnitude or less". An earlier paper by
the same authors used shapes measured in a laboratory test before the
field test, 15 shapes in each band, on a structure with at least 70 modes to 2,000 Hz. It reports that
working band by band makes the number of gauges needed much smaller than the number of modes in the whole
range [MayesAnkersDaborn2019].

**How many gauges.** Ercan and Papadimitriou state that there must be at least as many sensors as modes,
unless prior information is supplied, and advise stopping when further sensors add little information. They
give no numerical threshold [Ercan2021]. Coletti, Davis and Schultz tie the count to the effective rank of the system,
which is at most the number of inputs and is "often much lower than the number of response locations of
interest". In their experiment with three shakers, prior information about the measurement noise lowered the
number of gauges needed further [Coletti2025]. Beale and Ennis list the number of field channels a several-shaker
test needs as an open question [BealeEnnis2025]. A counting rule in decibels for the gauges that define
a several-shaker specification was not found in the searches recorded.

**Where to put them.** Effective Independence, due to Kammer, removes candidate places one at a
time, each time the one whose loss hurts the fit of the modes least [Kammer1991]. Schoenherr
compared it with two other methods and found "very little benefit of using one selection method over
another", with random selection seriously worse [Schoenherr2025]. Khan and Schoenherr compared several
selection methods for vibration tests with several shakers [KhanSchoenherr2024], and Khan, Wilbanks and
co-authors found nearly equal conditioning for 80 channels laid out as uniaxial, triaxial or mixed
gauges [Wilbanks2022].

**How far to trust it.** Lopp and Schultz published an expansion that uses all the model's modes
with a Bayesian prior and returns an interval with each estimate. The intervals were too narrow: in
an experiment with 36 channels and 50 modes, the nominal 95 percent intervals held the truth 39 percent of
the time on average [LoppSchultz2022]. For stress, Hower, Joshua and Schoenherr warn, of the method they
tried, that "accurate expansion of acceleration does not guarantee accurate estimation of strain" [Hower2022].

The companion survey places these sources among the other ways of deriving a specification
[Cross-Survey].

## 2. The Expansion and Its Check

### 2.1 The Fit

Let $\Phi_g$ hold the mode shapes at the gauge channels, one row a channel and one column a mode, and
$\Phi_t$ the same modes at the target points. The least-squares fit of the modes to the measured motion,
read at the targets, is one matrix:

$$ T = \Phi_t \, \Phi_g^{+} $$

where $\Phi_g^{+}$ is the pseudo-inverse, the least-squares inverse of a matrix that is not square. If
$G_g$ is the field's spectral density matrix at one frequency line, with real mode shapes the expanded
matrix is $G_t = T G_g T^{\mathsf T}$. Autospectra, coherence and phase all come from the same fit.

The fit is made band by band. Each band uses only some of the modes. In this study a band is fitted with
every mode whose frequency lies between the band's lower edge divided by a factor of 1.5 and its upper
edge multiplied by 1.5, and with the rigid-body modes. These are called the **fitted modes**. The modes
whose frequencies lie within the band's own edges are the modes **inside the band**. The first number is
larger, often several times larger, because modes just outside a band still move the structure within it.

Two properties of $\Phi_g$ decide how well the fit behaves. With fewer channels than fitted modes there
is no single answer. With enough channels but modes that look alike at the gauges, the answer exists and
is sensitive: small gauge errors become large errors at the targets. The condition number, the ratio of
the largest to the smallest singular value of $\Phi_g$, measures that sensitivity.

### 2.2 The Leave-One-Out Check

After the flight there is no truth at the target points, but there is at the gauges. The check leaves out
one measurement point, with all its channels, fits the modes to the others, predicts the point left out
and compares. Repeating this for every point gives an error at every gauge.

It seems to need as many fits as there are points. It needs one, wherever the remaining gauges still
resolve the modes. Let $H = \Phi_g \Phi_g^{+}$, the matrix that turns the measured motion $y$ into the
fitted motion at the gauges. Suppose channel $i$ is left out and predicted as $\hat y_{(i)}$. If the
measured $y_i$ is replaced by that prediction, the fit to all the channels is unchanged from the fit
without channel $i$, because the replaced channel already lies on it. So

$$ \hat y_{(i)} = H_{ii}\, \hat y_{(i)} + \sum_{j \neq i} H_{ij}\, y_j , $$

and subtracting $y_i$ from both sides and collecting terms,

$$ \hat y_{(i)} - y_i = - \frac{\left[(I - H)\, y\right]_i}{1 - H_{ii}} . $$

For a triaxial point, $i$ stands for its three channels, the row becomes three rows and the division
becomes the inverse of the 3 by 3 block of $I - H$. The scalar form is the leave-one-out residual known
from least-squares regression [McWilliamsMontana2013]. Where the remaining gauges no longer resolve the
modes, $I - H$ has a block that cannot be inverted and the fit has to be made again. In the study's checks
the formula agreed with the package's own refits to better than 1e-6 dB in the 13 comparisons that used it,
and on one 12-point layout of the box its prediction coefficients agreed with the reviewer's separate refits to
about 1e-11.

### 2.3 What the Package Does

The expansion studied is that of Hertzforge's Specify package, in the pre-release working state that the
study used. The package was in development and not yet public when this version was published. The behavior
described in this article is that of the pre-release state and may differ in the release, which a later version
of this article will name. In the pre-release state:

- `expand` fitted each band by the stated mode rule. A band with fewer channels than modes, or whose modes
  were dependent at the gauges to rounding error, was refused, unless the user accepted a regularized fit
  and stated its weight. A band whose modes were only nearly alike was fitted with the plain
  pseudo-inverse. The condition number was part of the result.
- `leave_one_out` ran with every expansion. For each gauge it took the error in dB on each line and
  combined it as an rms over the lines of the band. A band passed only if every gauge's rms was
  within the error the user allowed, which had no default. It did not require every line to pass. Bands were
  read upward, and the model was used up to the first that did not pass.
- Above that frequency a zone level the user supplied took over, and every line was labeled with its
  source.
- `choose_points` placed gauges by Effective Independence.
- Mode shapes from a model and from a test were the same kind of input. **This study used only shapes from
  models.** What it says about shape error carries over to measured shapes only as far as measured shapes
  err in the same way, which was not tested.

The package also attached two cautions to every result: good expansion of acceleration does not vouch for
strain, and a mounting that differs between service and the laboratory is not corrected.

## 3. The Study

### 3.1 The Structures

**The box.** The first structure is the Box Assembly with Removable Component, a small bolted aluminum
structure that the structural dynamics community shares as a common test article and whose tests are
published, for example in [Rohe2019]. It is modeled in solid elements, free in space, with 1 percent
damping, and judged from 150 to 3,600 Hz. @fig-points shows the 120 places where a gauge could go and the
60 points held out to judge the result.

**The frames.** The other three are frames 0, 1 and 2 from the structure generator of the Open Benchmark Set
[OBS2026]. Each is an article with cantilevered parts on its own flexible supporting structure, called
the host here, judged from 50 to 1,200 Hz. There are 44 places for a gauge on each article, and the
remaining points of the model are held out. The frames have many more modes, closer together. Because one
generator made all three, they count as one model family. "Two model families" below means the box
and the frames.

![Simulated. The box model's points: open circles, the 120 places a gauge could go; filled triangles, the 60 held-out points at which the expansion is judged and which are never offered as gauge places. Coordinates in inches.](figures/fig1_box_points.png){#fig-points fig-alt="A three-dimensional scatter of points on the walls of a box and the component on top of it, 120 open circles and 60 filled triangles, spread over all surfaces." data="data/box_points.csv"}

The held-out points stand in for the laboratory's control points. They are points where the expansion
gives a target and no gauge can confirm it.

### 3.2 A Simulated Flight

One flight is one **unit**, a structure that differs from its model, under eight independent random forces at
random places and levels, with one set of gauge errors. Forty flights were run on each of the four
structures, 160 in all. The expansion always used the model's shapes, and the truth always came from the
unit.

The unit's stiffness was changed by random factors, by part and by region, and its damping was scattered
by 20 percent. Three sizes were run, and the resulting differences measured. The modal assurance criterion
(MAC) compares two mode shapes and is 1 when they are alike.

- **Medium**, the size the hypotheses were judged at: median frequency error 4.1 percent on the
  box and 2.1 to 2.9 percent on the frames, with 9.6 to 10.3 percent at the 90th percentile; median MAC
  0.95 and 0.82 to 0.87.
- **Large**: median frequency error 8.6 percent and 6.3 to 6.6 percent; median MAC 0.86 and 0.69 to
  0.73.
- **Small**, and an exact model, for comparison.

For scale, the NASA standard on load analyses requires that a correlated model's frequencies for the target
modes be within 5 percent of the test's, after correlation [NASA5002B].

Gauge errors were a noise floor 40 dB below the mean level, 3 percent gain error and 3 degrees of
misalignment. Expected spectra were used in closed form, so there was no averaging error. The reviewer
repeated part of the study on sampled random signals with 64 averages (Section 5.1).

### 3.3 Layouts, Bands and Fits

Layouts had 2 to 30 triaxial points, placed in one of three ways: by Effective Independence; by a
stress-aware choice, this project's own, in which each added point is the one that most reduces the
unexplained stress; and at random. The first two are called **designed** layouts. Of the counts used, the
package's function refused 2 points on every structure and, on the frames, 16 points or more (10 or more on
frame 1), for reasons given in Section 5.5. There the study placed gauges for the leading independent shapes
instead, so those layouts are not ones the package would return.

Each range was divided into bands in three ways, narrow, about an octave, and wide, giving 16 overlapping
bands a structure and 64 in all. Where the gauges could not resolve a band's modes, the study accepted the
package's regularized fit with a weight of 0.001. The package refused such bands unless asked, so the pools
below include cases a user would normally be refused.

The scores were computed by a closed-form rewrite of the package's expansion and check. In 36 comparisons
on two structures the rewrite and the package agreed to better than 1e-6 dB.

### 3.4 The Scores

- **Level error.** The rms acceleration level in the band, expanded over true, in dB, at each held-out
  direction; then the rms of those dB values over all held-out directions.
- **Stress error.** The same for rms stress, over the more heavily loaded half of the stress
  locations.
- **Good.** An error of 3 dB or less. As the score is an rms over points, single points can be worse.
- **False pass.** The share of the cases a check passes that are not good.
- **False fail.** The share of the good cases that the check rejects.

An interval given with a rate is the 5th to 95th percentile over 400 redraws of the flights. A case is one
flight, one layout and one band. These rates depend on the mix of layouts, counts and bands in the
pool. They are not the probability that a program's own test is wrong.

**Which score governs.** After this study was run, the project decided that the stress score over the
whole test range governs studies of this kind, with third octaves beside it. This study recorded
neither. Every number and figure here, in acceleration and in stress, is on the study's own bands: narrow,
octave or wide, as stated.

### 3.5 The Hypotheses

```{=typst}
#block(sticky: true)[
```

Four hypotheses, each with the result that would refute it, were written before any scored run.

```{=typst}
]
```

| Hypothesis, as written | Verdict |
|--------------------------------------------------------------|--------------------------------------|
| **H1.** The channels needed for a median level error of 3 dB follow the modes in the band better than all modes up to the band's top. | Refuted |
| **H2.** With a model that differs from the unit, going from two to four times as many channels as fitted modes lowers the median level error by under 0.5 dB, and what remains rises with the model error. | Supported, with a limit on the frames |
| **H3.** (a) Of cases with a good level error, over 20 percent have a stress error over 3 dB. (b) A stress-aware layout lowers the median stress error by 0.5 dB or more. | Both refuted at medium model error; (a) holds at large |
| **H4.** (a) Leave-one-out at 3 dB gives over 5 percent false passes. (b) A limit set on half the flights holds 5 percent on the other half and on the second model. | (a) held on the frames, borderline on the box; (b) refuted |

The counting rule (Section 5.1), the prior-weighted fit (Section 6) and the laboratory experiment (Section
7) were added after the results for H1 to H3 were read. They are exploratory.

## 4. How Many Gauges

### 4.1 Error Against Count

@fig-count shows the error against the number of triaxial points. The median falls with the
count, with a few rises, the largest about 1 dB. The upper edge of the shaded band, the 90th percentile, does not: on the frames it jumps at
some counts. The study's reading is that this happens where the channels are close to the number of
fitted modes in some band, so that the fit is barely determined and magnifies gauge error.

![Simulated, scored in the study's nine narrow bands. Error at held-out points in acceleration (top) and in stress (bottom) against the number of triaxial gauges, with medium model error and gauge errors, on 40 flights a structure. Solid line with circles, Effective Independence; dashed with squares, stress-aware; dotted with triangles, random. Lines are medians; the shaded band is the 10th to 90th percentile for Effective Independence. The horizontal line is 3 dB. Both axes are logarithmic.](figures/fig2_error_by_count.png){#fig-count fig-alt="Eight panels, acceleration above and stress below, for the box and frames 0 to 2. With Effective Independence, the median acceleration error falls from about 8 to 16 dB at 2 points to about 1 dB at 30. The upper edge of the shaded band has spikes above 10 dB on the frames. Random layouts lie above designed ones at most counts." data="data/error_by_count.csv"}

### 4.2 The Count Follows the Fitted Modes in Two of Three Fits

H1 expected the count to follow the modes inside the band. It was refuted on both families. Over the 64
bands, the rank correlation of the channels needed with the modes inside the band was 0.80; with all modes
up to the band's top it was 0.92, and with the fitted modes 0.91 (@fig-needed). A rank correlation of 1
would mean that the two always rise together.

The box's band from 230 to 350 Hz shows why. It has one mode inside it. The fit uses 11, and 12
channels were needed.

![Simulated, all 64 narrow, octave and wide bands, scored on acceleration level. The channels needed for a median error of 3 dB against three counts of modes, with medium model error, Effective Independence and the package's fit. Circles, box; squares, frame 0; triangles, frame 1; diamonds, frame 2. Open marks at the top: not reached within 90 channels. Solid line, one channel a mode; dashed line, 1.5.](figures/fig3_channels_needed.png){#fig-needed fig-alt="Three scatter plots sharing a vertical axis from 0 to 100 channels. Against modes inside the band the points scatter widely and lie far above the one-to-one line. Against fitted modes and against all modes up to the band's top they gather around lines of slope 1 to 1.5." data="data/channels_needed.csv data/h1_rank_correlations.csv"}

Against the fitted modes, the channels needed were 1.3 times the count in the median and 1.6 times at the
90th percentile. Three limits apply.

- Nine frame bands never reached 3 dB within 90 channels and are not in those ratios, so the ratios
  are low.
- The need depends on the fit chosen. Measured against the same count, the modes within a factor of 1.5,
  the median need was 0.83, 1.30 and 1.71 times for fits that use modes within factors of 1.0, 1.5 and 2.0.
  Against each fit's own modes the rank correlation was 0.91 and 0.87 for the two wider fits and only 0.39
  for the narrowest, where the need at the 90th percentile was 3.1 times the modes fitted. The two families
  differ there: 0.71 on the frames and 0.07 on the box, where five of 16 bands stayed at 3.4 to 5.7 dB with
  90 channels, though the fit used only 8 to 10 modes in them. The result is therefore for fits that take in
  the neighbors of the band.
- The study cannot separate the fitted modes from all modes up to the band's top. The two counts
  correlate at 0.97 with each other over these bands.

Layouts in print range from about one to two channels a shape, by this article's arithmetic: 1.03 to 1.8 in
Schoenherr's comparison [Schoenherr2025], and two for Mayes and co-authors' 30 gauges and 15 shapes a band
[MayesAnkersDaborn2019]. In the parts read, neither is offered as a rule for a 3 dB error.

### 4.3 More Channels Stop Helping

H2 was supported. From the first count at or above twice the fitted modes to the first at or above
four times, the median level error fell by 0.18 dB on the box and by 0.16, 0.41 and 0.29 dB on frames 0, 1
and 2. At four times, what remained was 0.74 dB on the box with medium model error and 0.94 dB with large,
and 0.28 to 0.47 dB and 0.35 to 0.59 dB on the frames. These figures pool both designed layouts; @fig-ratio
shows the same trend for Effective Independence alone.

On the frames only two or three of the 16 bands could reach four times the fitted modes with 90
channels, and all of them lie below 120 Hz. For the frames above 120 Hz the study says nothing on this
point. Nor does it show a floor that no count removes: on the box the median error was still falling
beyond four times.

![Simulated, all bands, scored on acceleration level. Median error against the ratio of channels to fitted modes, Effective Independence and the package's fit. Solid with circles, exact model; dashed with squares, small model error; dash-dot with triangles, medium; dotted with diamonds, large. The horizontal line is 3 dB; the vertical dotted line is one channel a fitted mode. On the frames, points past a ratio of 4 come only from bands below 120 Hz. Both axes are logarithmic.](figures/fig4_error_by_channel_ratio.png){#fig-ratio fig-alt="Four panels. With model error, the median error stays near 3 dB up to a ratio of about 1.2, drops to between about 0.5 and 1.5 dB by a ratio of 2, and falls slowly after that. With an exact model it falls much further on the frames." data="data/error_by_ratio.csv"}

### 4.4 Single-Axis Gauges Do About as Well, Channel for Channel

With the same number of channels, uniaxial gauges at more places did about as well as triaxial ones, or
better, in designed layouts on both families (@fig-uni). At 48 channels the uniaxial layouts used 38
places on the box and 26 or 27 on the frames, against 16 triaxial places. With random layouts the
uniaxial gauges did better on the box at every count tried, by little at 72 channels, and there was no consistent
gain on the frames. In designed layouts the gain was seen on all three frames at 24 to 48 channels and was gone at 72; with 18
channels the uniaxial layout did better on frames 1 and 2 and the triaxial one on frame 0. The result compares equal channels, not equal gauges, and
each count is one designed layout a structure.

![Simulated, nine narrow bands, scored on acceleration level. Share of cases within 3 dB with 48 channels, as 16 triaxial gauges (plain bars) or 48 uniaxial ones (hatched bars), with medium model error and the package's fit. Left, layouts by Effective Independence; right, random layouts.](figures/fig5_uniaxial.png){#fig-uni fig-alt="Two bar charts. In designed layouts uniaxial and triaxial tie at 98 percent on the box, and uniaxial is higher on the three frames: 73 against 58, 89 against 72 and 79 against 57 percent. In random layouts neither is consistently higher." data="data/error_by_count.csv"}

### 4.5 Stress

**A good acceleration level and stress.** H3(a) expected that in over 20 percent of the cases with a good
level error, stress would not be good. At medium model error it was refuted: 3 percent on the box and
13 to 15 percent on the frames. At large model error it held: 49 percent on the box and 33 to 37
percent on the frames.

**Gauge places chosen for stress.** H3(b) was refuted on both families. Over all counts, the
stress-aware layout changed the median stress error by 0.01 to 0.14 dB. It helped by 0.5 to 1.1 dB only
with fewer channels than fitted modes, where the expansion should not be used.

**More gauges and stress.** With large model error on the box, the median stress error was 3.0 dB with 6
points and still 3.0 dB with 30. The likely reason is that the gauges fix the motion and the model alone
turns motion into stress. This is a result on one model. On the frames it fell to 2.2 to 2.5 dB at 30
points. These figures are for Effective Independence layouts in the nine narrow bands.

## 5. What Tells the User It Can Be Trusted

Two checks can be made before the flight, from the model alone: a counting rule and a rehearsal. One
can be made after it: leaving gauges out. @fig-checks sets them side by side at medium model error, on
acceleration level.

![Simulated, narrow and octave bands (the last pair, narrow only), scored on acceleration level at medium model error. Left, false passes, with the 5 percent the study aimed for dashed; right, false fails. Plain bars, box; hatched bars, the three frames pooled. The first two checks are scored on designed layouts and all 40 flights a structure; the two leave-one-out checks on designed and random layouts together, and for the box on the 20 flights not used to set a limit. The rates of the two halves are therefore not on the same pool. The counting rule was chosen after the results were read, and the rehearsal is a best case by construction.](figures/fig6_checks.png){#fig-checks fig-alt="Two bar charts of four checks. False passes: counting rule 3 and 2 percent, rehearsal 3 and 3, leave-one-out by rms of gauges 5 and 17, leave-one-out for every gauge 3 and 12. False fails: 16 and 47, 9 and 12, 26 and 54, 94 and 99 percent." data="data/count_rule.csv data/threshold_3db.csv"}

### 5.1 A Counting Rule (Exploratory)

The rule tried is that the planned channels number at least 1.5 times the fitted modes, in a designed
layout. On acceleration level at medium model error, 3 percent of its passes on the box and 2 percent on
the frames were false. It rejected 16 and 47 percent of the good cases.

The 1.5 was picked after the results were read. The pooled rate also flatters the rule, because
it includes every layout far above the limit. A program that pays for each channel is likely to
buy the smallest count the rule allows. At that count, 17 percent of the cases on the box and 2 to 15
percent on the frames were over 3 dB (@fig-rule).

![Simulated, narrow and octave bands, scored on acceleration level. The rule of 1.5 channels per fitted mode at medium model error, designed layouts. Plain bars: share of all passing cases that are over 3 dB, every count that meets the rule pooled. Hatched bars: the same share at only the smallest count that meets it. Exploratory: the multiple was chosen after the results were read.](figures/fig7_count_rule_at_its_limit.png){#fig-rule fig-alt="Bar pairs for the box and frames 0, 1 and 2. Pooled: 3.4, 1.8, 0.6 and 4.8 percent. At the smallest count: 16.9, 6.4, 1.6 and 14.6 percent." data="data/rates_by_structure.csv"}

The reviewer tested the rule with a separately written simulation, gauge placement and scoring, sampled signals
with 64 averages and six new units on each of two structures. The expansion was the package's own, and the two
models were the study's. False passes were 5.3 percent on the box and none on frame 1, and false
fails 13.9 and 40.7 percent. Six units are few, so this checks the size of the rates and no more.

**The rule does not protect stress.** With large model error its false passes in stress were 48
percent on the box and 25 percent on the frames. The idea that it would was refuted on both families, in a
test that was itself exploratory.

### 5.2 A Rehearsal on Perturbed Models

The second check flies the planned layout in simulation before the real flight. The model is perturbed 12
times at the medium size, each copy is flown under loads of its own, the expansion error is computed, and
the 80th percentile is compared with 3 dB. On acceleration level its false passes were 3 percent on both
families and its false fails 9 percent on the box and 12 percent on the frames, the best balance of the
checks tried.

It is a best case by construction. The rehearsal drew its model errors from the same recipe that made the
units it was judged on, with the same kinds of loads and gauge errors. Two departures show what that is
worth:

- **The wrong size.** Rehearsed at medium and flown at large model error, its false passes in
  acceleration level were 3 percent on the box and 4 percent on the frames pooled, but 7 percent on frame 2,
  past the 5 percent aimed for. In stress they were 48 percent on the box and 27 percent on the frames.
- **The wrong kind (exploratory).** The reviewer flew 20 units of each of several kinds of error the rehearsal
  had not drawn, with Effective Independence layouts only. Errors in the frames' mass, host and damping left
  false passes in acceleration level at 1 to 5 percent; soft spots, one soft part and damping on the box left
  them at 5 percent, with up to 6 percent in stress. The rehearsed kind gave 1 to 2 percent on the frames and 3
  percent on the box in the same trial, and no interval was computed. Many of these errors were mild for an
  expansion: damping left the mode shapes as they were, and the host errors nearly so (median MAC 0.95 to
  0.98). The mass errors on frames 0 and 2 and the two local errors on the box changed the shapes more than the
  rehearsed error did. Loosened mounts and component joints on the frames broke the rehearsal: false passes
  in stress rose to about 36 percent on each frame, and in acceleration level to 33 percent on frame 2 (3 and 4
  percent on the others). That case is also a larger error, with a median MAC of 0.53 to 0.57, so kind and size
  are not fully separated.

### 5.3 Leaving Gauges Out

**The package's form.** Each point is predicted from the others, and every gauge must be within the allowed
error, taken as an rms over the band's lines. With the 3 dB allowance the study chose, it rejected
94 percent of the good cases on the box and 99 percent on the frames. "Good" is judged on band level at the
held-out points. The few cases it did pass were not all good: 3 percent on the box and 12 percent on the
frames were false passes. The frames' figure rests on the 0.4 percent of cases that passed, 130 in all, and its
interval is 7 to 17 percent; 13 of the 15 false passes were on frame 1.

Gauge noise is not the cause. With an exact model and no noise the check still rejected 80 and 75 percent
of the good cases. One gauge decides: the worst one, at frequency lines where that gauge barely moves. A
small error in absolute terms is there a large one in dB. Nor is it the undersized layouts in the pool: the
reviewer found 95 percent false fails on the box, and nearly 100 on the frames, in designed layouts with at
least 1.5 channels a fitted mode.
In the pre-release state studied, the check named the deciding gauge: for the first band that did not pass, its
stated reason gave the number of gauges over the allowance, the worst gauge and that gauge's error. Its
description said that the model is used up to the first band where any gauge fails. It did not say that the
check rejects most good cases.

**A looser form.** Taking band levels in place of lines, and one rms over all the gauges in place of the worst,
gave 26 and 54 percent false fails. It also gave false passes of 17 percent on the frames, against the 5
percent aimed for. On the box the rate was 4.9 percent, with an interval of 4.1 to 5.8, so the box does not
settle it. Simply loosening the package's check is therefore not a remedy.

**A limit that has been tuned.** A limit set for 5 percent false passes on 20 flights of the box came to 3.3
dB. It gave 6 percent on the box's other 20 flights and 20 percent on the frames. The second half of H4 was
refuted in that direction. Setting a limit on the frames and trying it on the box was not done.

### 5.4 What the Check Cannot See

The review found a case that the leave-one-out check misses altogether. It was constructed for
the purpose: ten triaxial gauges and four modes, two of them alike at the gauges to one part in a million but
different at the targets, with 3 percent gain error. The condition number was 2 million.

The package fitted the band. The check passed, with a worst gauge of 0.66 dB. No note mentioned the
condition. The targets were wrong by 69 to 85 dB.

Two modes that look alike at every gauge can be exchanged without changing the motion at any gauge, so
leaving a gauge out reveals nothing. The case is extreme and made up. One reviewer built it; its
script has since been rerun with the same values, but nobody has rebuilt the case separately. It shows a missing safeguard more than an arithmetic error, and
the condition number was in the result for a user who looks. In the pre-release
state studied, `expand` gave no warning when the condition number or the gain of the expansion was large, and it
did not take a stated gauge error to compare them with.

### 5.5 When No Gauge on the Article Can Help (Exploratory)

On the frames, `choose_points` refused to place triaxial points from 16 up on frame 0, 9 up on frame 1 and
14 up on frame 2, at every count tried, with the message that the chosen directions "cannot tell the modes
apart: add sensors or allow more places". From 3 points up to those counts it accepted a layout, but one planned
for only as many of the lowest modes as there were channels, with an infinite condition number in the result.
The refusal is correct. Some modes belong mostly to the host and move the article in the same way, and
even all 44 candidate places on the article could not separate them. The message is incomplete, because
more sensors at those places would not help. Places on the host did, with enough points: with them offered, 60
points were accepted on all three frames, with condition numbers of 151 to 408. With 16 points two of the three
frames were still refused, and with 30 points two. Of the two layouts accepted at those counts, one covered only
48 of the frame's 105 modes and the other had a condition number of 316,000. With only two triaxial points the
message is right, since a third point resolves the rotation about the line between them. In
full, the message of the pre-release state studied was "the chosen directions cannot tell the modes apart: add
sensors or allow more places". It did not say how many of the modes the layout was planned for.

## 6. A Fit That Uses All the Modes (Exploratory)

The number of gauges needed is partly a property of the fit. A **prior-weighted** fit uses every mode and
weights each by how much it is expected to respond, computed from the model under assumed loads. A
Bayesian expansion of this kind is already in print [LoppSchultz2022]. The version here is the study's own
script and is not in the package.

@fig-prior shows the share of cases within 3 dB. With the loads assumed where they in fact acted, the
prior-weighted fit beat the package's on every structure, and so did the version with equal modal forces and
no knowledge of the loads. With the loads assumed in the wrong place the result was mixed. It did much worse
than the package's on frame 0 (8 against 28 percent with 6 points, 18 against 38 with 12) and slightly worse
on frame 2, about the same on frame 1 with 12 points, and better on frame 1 with 6 points and on the box.

![Simulated, nine narrow bands, scored on acceleration level. Share of cases within 3 dB for four fits, with 6 triaxial points (left) and 12 (right), medium model error, Effective Independence. Plain bars, the package's fit; diagonal hatching, prior-weighted with the loads where they act; dots, prior-weighted with equal modal forces and no knowledge of the loads; cross hatching, prior-weighted with the loads in the wrong place. Exploratory.](figures/fig8_prior_weighted_fit.png){#fig-prior fig-alt="Grouped bars for the box and three frames. The prior-weighted fit with correctly placed loads is highest everywhere, 62 to 97 percent at 6 points and 94 to 99 at 12. With wrongly placed loads it falls to 8 and 6 percent on frames 0 and 2 at 6 points." data="data/prior_check.csv data/error_by_count.csv"}

The published intervals that were too narrow (Section 1.1) are a warning here too: a fit's own statement of its
uncertainty is not a check until it has been compared with truth.

## 7. Meeting Every Control and Missing Elsewhere (Exploratory)

A further experiment left expansion out and asked what happens when the laboratory controls at the
field gauges themselves. Twelve shakers at random places were solved, line by line, for the field's motion
at the gauges. The model was exact, with no noise and no drive limit. For the frames the field had the
flexible host and the laboratory a soft suspension; for the box only the places of the forces
differed. The experiment has no hypothesis on record, and its bands are about an octave wide.

With four triaxial gauges, 12 channels for 12 shakers, a plain inverse met every gauge exactly. Away from
the gauges the median error was 6.4 dB on the box and 12.1 to 15.6 dB on the frames in acceleration, and
7.8 dB and 12.8 to 13.5 dB in stress.

**That number is mainly the conditioning of a square matrix inverted without regularization.**
@fig-lab shows it. The error peaks where the control channels equal the shakers, and is lower on either
side. With Tikhonov regularization, which penalizes large drives, at a weight of 0.001, the same 12 by 12
case gave 0.8 dB on the box and 3.9 to 6.2 dB on the frames in acceleration, and 0.2 dB and 3.1 to 3.2 dB in
stress. The controls were then missed by 0.4 dB and 2.0 to 2.7 dB. That inverses of this kind need
regularizing is established: Schultz found large errors where the condition number exceeded 1,000, and
found regularization effective [Schultz2019].

![Simulated, octave bands. Median error away from the controls in acceleration (top) and stress (bottom) when 12 shakers are solved for the field's motion at the control channels, on 40 flights a structure, exact model and no noise. Solid with circles, plain inverse; dashed with squares, Tikhonov regularization with a weight of 0.001. The dotted vertical line marks as many channels as shakers. Exploratory.](figures/fig9_square_inverse.png){#fig-lab fig-alt="Eight panels. The plain inverse has a sharp peak at 12 channels in every panel, 6 to 16 dB. The regularized inverse has no peak: about 1 dB or less on the box, and on the frames about 3 to 6 dB in acceleration and 2 to 4 dB in stress." data="data/laboratory_match.csv"}

A smaller effect remains on the frames, where the mounting changes between field and laboratory. With 9
channels, a plain inverse met every control exactly and the median error elsewhere was 6.7 to 8.0 dB in
acceleration and 3.9 to 4.5 dB in stress. On the box, with 9 channels, it was 2.0 and 0.6 dB. So an
exact match at the controls did not show a match elsewhere where the boundary differed, and by itself
says little about how large the miss is.

## 8. Using This

These steps follow from the simulated results above. They are this project's own reading, not a tested
procedure. Whether a program would accept about a dozen rehearsals before a flight, and whether a false fail, meaning
more gauges or a zone level, is cheap enough at these rates, is not settled practice. It is for the program to
judge.

1. **Count the modes the fit will use, band by band.** Include the rigid-body modes and the neighbors
   outside the band. The modes inside the band are too few. The count was a guide for fits that take in modes
   within a factor of 1.5 or 2.0 of the band. On the box, a fit without the neighbors missed 3 dB in some bands at
   every count tried.
2. **Treat 1.5 channels per fitted mode as a starting point.** At exactly that count, up to 17 percent of the
   simulated cases were over 3 dB. Past about twice the fitted modes the gain was small.
3. **Read the condition number of every band.** The leave-one-out check cannot see modes that look alike at
   all the gauges. No limit on the condition number has been established here.
4. **Rehearse on perturbed models, with more than one kind of error.** A rehearsal is only as honest as the
   errors it draws.
5. **After the flight, use leave-one-out to find trouble, not to certify.** Look at which gauge fails and
   whether it barely moves in that band.
6. **Do not let a good acceleration result vouch for stress.** That needs its own evidence that the model's
   stress is right.
7. **When solving for drives, regularize, and state the weight.** Be most careful with as many control
   channels as shakers.

The methods here are published for research and are used at the reader's own risk. Whoever applies one to a
test is responsible for protecting the equipment and the test article.

## 9. Limits

- **Simulation only.** Nothing here was compared with a measured field record or a laboratory test.
- **Two model families.** Four linear structures, three of them from one generator. The designed layouts are
  the same in all 40 flights, so the spread covers units, loads and gauge errors, not structures or layouts.
- **Shapes from models only.** Shapes measured in a laboratory, which the title question includes in practice,
  were not tried.
- **One main kind of model error.** Stiffness error with scattered damping. The reviewer tried mass, host,
  damping and joint errors on 20 units a kind, for the checks of Section 5 only. Nonlinearity was not tried.
- **Score.** Band by band, on an rms over points. The worst point was not judged, and neither the
  whole-range score nor third octaves were recorded. A stress score over the whole test range was not computed
  for this study: its results are in the study's own narrow, octave and wide bands, and the whole-range score is
  left for a later version.
- **No zone levels.** Expanded targets were not compared with a zone level, the choice a program would fall
  back on.
- **Pooled frames.** Frame 2 had about twice the frames' average false-pass rate under the counting rule.
- **The review.** It was made with AI tools inside the project and is not an outside peer review. It reran 20 of
  the 160 main flights, none on frames 1 and 2, and rebuilt all tables from the saved scores. The trials it added
  (Sections 5.1, 5.2, 5.4 and 5.5) have not been repeated by a second party.

**Planned, not done.** Beyond the whole-range score, one follow-up is planned: a limit on how much the expansion magnifies the
stated gauge error, and a rehearsal scored, beyond the 20-unit trials of Section 5.2, against model errors of a
kind it did not draw.

## 10. Conclusions

In these simulations, with a fit that takes in the neighbors of the band, the number of field channels needed
followed the fitted modes, about 1.3 to 1.6 for each where 3 dB was reached, better than the modes inside the
band. All modes up to the band's top were as good a guide. More than about twice as many channels brought
little, where that could be tested. The checks were weaker than the count. Leaving gauges out was either too strict to use as a
gate or, loosened, not safe on the frames, and its limit did not carry from one structure to another.
Rehearsal on perturbed models did best against the errors it had rehearsed. Neither check made before the flight protected
stress from a model that was far from the unit. In small trials, rehearsal held up against several kinds of error
it had not drawn, most of which changed the mode shapes no more than the rehearsed one, and failed against loosened
joints, in stress on all three frames and in acceleration on one. Which kinds it can be trusted with is open.

## Data Availability

The result tables behind every figure and most of the simulated numbers, the script that draws the figures and the
study's own scripts are in this article's `code/` and `data/` folders. The figures and the number checks run
from `data/` alone. The finite element model of the box is not included. The frames come from the generator in
the Open Benchmark Set [OBS2026]. The code is under the MIT license; the data under CC BY 4.0.

## How This Was Made

AI tools were used in this work. The simulations, their analysis, the separate review, the figures
and the drafting of the text were done with Claude Code, an AI coding assistant running Anthropic's Claude Fable and Claude Opus models, under Kevin Cross's direction. The author is responsible for every word, number and line of code.

## Acknowledgments

The expansion band by band follows the work of R. L. Mayes, L. Ankers and P. Daborn, and the gauge placement
that of D. C. Kammer. The prior-weighted fit is a form of what G. K. Lopp and R. Schultz published. The
box-and-component structure is shared by the structural dynamics community through the Society for
Experimental Mechanics.

## References

The key in brackets is the one used in the text. Each entry says how far the source was read.

- [BealeEnnis2025] C. H. Beale, B. L. Ennis, "Understanding MIMO Specification and Test Parameter Effects,"
  IMAC XLIV, January 2026, SAND2025-11881C, OSTI 3943119. https://www.osti.gov/biblio/3943119. Read in part.
- [Coletti2025] K. Coletti, R. B. Davis, R. Schultz, "Structural response reconstruction using a
  system-equivalent singular vector basis," Mechanical Systems and Signal Processing 227, 112374, 2025,
  doi:10.1016/j.ymssp.2025.112374, OSTI 2512451. https://www.osti.gov/biblio/2512451. Read in part.
- [Cross-Survey] K. Cross, "Deriving a Vibration or Shock Test Specification From Data: What Is Published,
  and Where It Stops," Hertzforge Journal 1, 2026-025, version 1, 2026, doi:10.5281/zenodo.25618630.
- [Ercan2021] T. Ercan, C. Papadimitriou, "Optimal Sensor Placement for Reliable Virtual Sensing Using Modal
  Expansion and Information Theory," Sensors 21(10), 3400, 2021, doi:10.3390/s21103400. Read in part.
- [Hower2022] J. Hower, R. Joshua, T. Schoenherr, "A Method to Expand Sparse Set Acceleration Data to Full
  Set Strain Data," for IMAC XLI, SAND2022-14109C, 2022, OSTI 2005687.
  https://www.osti.gov/biblio/2005687; in the proceedings, doi:10.1007/978-3-031-34930-0_3. Record checked (OSTI
  and Crossref). Read in part (abstract and the passage with the sentence quoted). The OSTI record lists
  Schoenherr and Hower only; the authors here are those on the paper and in Crossref.
- [Kammer1991] D. C. Kammer, "Sensor placement for on-orbit modal identification and correlation of large
  space structures," Journal of Guidance, Control, and Dynamics 14(2), 251-259, 1991, doi:10.2514/3.20635.
  Record checked (Crossref). Only the abstract was read; no free copy of the paper was found. Cited for the
  origin of the method.
- [KhanSchoenherr2024] M. Y. Khan, T. F. Schoenherr, "Evaluating Degree of Freedom Selection Methods for MIMO
  Vibration Modeling," IMAC XLII, January 2024, pp. 47-54, SAND2024-13263C, doi:10.1007/978-3-031-68184-4_6,
  OSTI 2999484. https://www.osti.gov/biblio/2999484. Record checked (OSTI and Crossref). Read for the project's
  notes, in full except the last pages.
- [LoppSchultz2022] G. K. Lopp, R. Schultz, "Bayesian-based response expansion and uncertainty
  quantification using sparse measurement sets," Mechanical Systems and Signal Processing 169, 107566, 2022,
  doi:10.1016/j.ymssp.2020.107566, OSTI 1883175. https://www.osti.gov/biblio/1883175. Read in part (method,
  results).
- [MayesAnkersDaborn2019] R. L. Mayes, L. Ankers, P. Daborn, "Predicting System Response at Unmeasured
  Locations using a Laboratory Pre-Test," for IMAC XXXVIII, 2020, SAND2019-12566C, OSTI 1642932.
  https://www.osti.gov/biblio/1642932. Read in part.
- [MayesAnkersDaborn2020] R. Mayes, L. Ankers, P. Daborn, "Predicting System Response at Unmeasured
  Locations," Experimental Techniques 44(4), 457-474, 2020, doi:10.1007/s40799-020-00366-9, OSTI 1619227.
  https://www.osti.gov/biblio/1619227. Read in part.
- [McWilliamsMontana2013] B. McWilliams, G. Montana, "A PRESS statistic for two-block partial least squares
  regression," arXiv:1302.5856, 2013. https://arxiv.org/abs/1302.5856. First published at the 2010 UK Workshop
  on Computational Intelligence, pp. 1-6, doi:10.1109/UKCI.2010.5625583. Record checked (arXiv and Crossref).
  Read in part (abstract and Section 3.1, in the arXiv version).
- [NASA5002B] NASA, "Load Analyses of Spacecraft and Payloads," NASA-STD-5002B, approved March 10, 2026.
  [standards.nasa.gov](https://standards.nasa.gov/standard/NASA/NASA-STD-5002). Record checked (NASA standards page). Read in part:
  the 5 percent clause (4.9.2.8, p. 25) was checked in the standard itself; the rest of Section 4.9 was read
  for the project's notes.
- [OBS2026] K. Cross, "The Open Benchmark Set: Public Test Problems, a Fair Run and a Scorecard for
  Multi-Shaker Control Laws," Hertzforge Journal 1, 2026-008, version 1, 2026, doi:10.5281/zenodo.24311105. Record checked
  (DataCite and the journal's published record). Not read again for this article; cited for the origin of the
  generator.
- [Rohe2019] D. P. Rohe, R. A. Schultz, T. F. Schoenherr, T. J. Skousen, R. J. Jones, "Comparison of
  Multi-Axis Testing of the BARC Structure with Varying Boundary Conditions," IMAC XXXVII, pp. 179-193, 2019,
  doi:10.1007/978-3-030-12676-6_17, SAND2018-11867C, OSTI 1593065. https://www.osti.gov/biblio/1593065. Read
  in part (method, results, conclusions).
- [Schoenherr2025] T. F. Schoenherr, "Comparison of Accelerometer Selection Algorithms for a Modal Filter
  Application," International Modal Analysis Conference, February 2025, SAND2024-14675C, OSTI 3000669.
  https://www.osti.gov/biblio/3000669; in the proceedings, doi:10.13052/97887-438-0152-8_1. Record checked (OSTI
  and Crossref). Read in full for the project's notes; the sentence quoted was checked in the paper.
- [Schultz2019] R. Schultz, "A demonstration of force estimation and regularization methods for multi-shaker
  testing," IMAC XXXVII, pp. 229-243, 2019, doi:10.1007/978-3-030-12676-6_21, SAND2018-10773C, OSTI 1568956.
  https://www.osti.gov/biblio/1568956. Read in part.
- [Wilbanks2022] M. Khan, J. Wilbanks, C. Smith, T. Walsh, B. Owens, "Comparing Instrumentation Selection
  Techniques for Vibration Testing," for the ASME International Mechanical Engineering Congress and
  Exposition, IMECE2022-95018, 2022, SAND2022-5269C, OSTI 2002487. https://www.osti.gov/biblio/2002487. Record
  checked (OSTI). Read in part (the condition numbers cited are in Table 3). The OSTI record lists Wilbanks
  first; the order here is the paper's.
