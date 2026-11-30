---
# Filled in by the editors at publication.
id: "2026-020"
version: 1
date: "2026-11-29"
doi: "10.5281/zenodo.24666983"
doi_latest: "10.5281/zenodo.24666982"
note: First published.

# Filled in by the authors.
title: "Multi-Shaker Time Waveform Replication: What Is Published, and Where It Stops"
type: Survey
evidence: published sources
evidence_note: "Published papers, theses, reports, a standard, patents and controller makers' public documents, each read to the extent stated in its reference. The few numbers of its own are a short derivation, which restates for this test a condition known in iterative learning control and works out its form with several shakers, and its arithmetic, written out in full; no new experiments or test simulations."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: []
implemented_in: ""
benchmarks: ""
contents: true
abstract: >
  This survey maps what is published on time waveform replication with several shakers: playing
  recorded or synthesized time histories so that several accelerometers on one structure reproduce
  them at once. It covers how MIL-STD-810H Methods 525.2 and 527.2 specify and judge the test, the
  iteration between whole plays used in road simulation and how the sources attribute it, the
  convergence conditions they state, how the inverse is regularized and how setups with more
  responses than drives are handled, what iterative learning control theory adds, methods that
  correct during the play, multi-axis tables outside automotive testing, and what controller
  makers say they offer. Each source is described as far as it was read. The iteration is printed
  and tested on a two-actuator hydraulic test machine, and described with tests on a six-actuator
  hydraulic table; an update during the play is printed and tested on four electrodynamic shakers. In the
  sources found in open indexes (no subscription index was searched), nothing treats many
  responses on one flexible structure with hard bounds on the drives, regularizes the
  frequency-domain iteration between plays with several shakers, tests that iteration on a
  structure that changes with level, or compares band and regularization choices for it.
  Iterative learning control states, for one input, that a model whose phase is wrong by 90
  degrees or more cannot be corrected by any smaller gain; the article restates the limit for this
  test and works out its form with several shakers. Nothing here was run on a shaker.
---

## Summary

A time waveform replication test plays a recorded or synthesized time history into a test so that
an accelerometer on the test article reproduces it, peak for peak and in time. With several shakers,
one structure is driven from several points at once so that several accelerometers each reproduce
their own record. This article maps what is published on how such a test is specified, how the
drives are worked out and corrected, and where the published work stops, describing each source
only as far as it was read.

**What the survey found:**

- **One method, described alike.** The sources measure the system with random drives, invert the
  measurement on each frequency line, play the whole record, and correct the drive by a gain times
  the inverse times the error. It is printed and tested on a two-actuator hydraulic test machine
  and described with tests on a six-actuator hydraulic table.
- **An origin told in the attributing authors' words.** Later authors credit Dodds with the first
  frequency-domain approach and Cryer, Nawrocki and Lund (1976) with an early use of the iteration.
  The parts of the Dodds thesis read describe no iteration, and the 1976 paper was not obtained.
- **Convergence conditions.** The waveform sources state sufficient conditions on a norm;
  iterative learning control adds the long-run condition and, for one input, a limit on the
  model's phase.
- **Regularization in the single solve.** Truncated singular values and Tikhonov regularization
  are printed and tested for solves through the inverse; inside an update they appear in iterative
  learning control, on one-input or numerical examples.
- **Correction during the play.** An adaptive filter that corrects four electrodynamic shakers while
  the record plays is printed and tested.
- **A standard that leaves the tolerance to the test plan.** Method 527.2 says tolerances "will
  often need to be addressed on a test by test basis".
- **Makers that state the shape of their method but not the method.** Several say they correct the
  drive from the error and update the model during the test; two state a gain range.

**Where it stops.** In the open sources found (Section 13), nothing treats many responses on one
flexible structure with hard bounds on the drives, regularizes the iteration between plays with
several shakers, tests that iteration on a structure measured to change with level, or compares
band and regularization choices for it (Section 12).

**The phase limit.** On any frequency line, if the structure responds in some direction of the
drives with a phase 90 degrees or more away from what the model says, the error in that direction
grows from play to play for every positive gain: a smaller gain cures an error of size, not of
phase. Iterative learning control states this for one input; Section 4.2 restates it for this test
and works out the form with several shakers. Nothing here was run on a shaker.

## 1. What a Waveform Replication Test With Several Shakers Is

### 1.1 Why Replicate a Waveform

Most vibration tests are specified by statistics: a random test by a spectrum, a sine test by an
amplitude at each frequency, a shock test by a shock response spectrum. A waveform replication test
is specified by the time history itself. MIL-STD-810H puts its purpose as giving "a degree of
confidence that the materiel can structurally and functionally withstand the measured or analytically
specified test time trace(s)" it is likely to meet in service (Method 525.2, 1.1 a). Method 525.2
"discusses TWR from a single-exciter/single-axis (SESA) perspective. Multiple-exciter TWR applications
are addressed in Method 527.2" (1.2.1). Method 527.2, "Multi-Exciter Test", has two procedures:
Procedure I, "Time Domain Reference Criteria", "is an extension to the SESA Time Waveform Replication
(TWR) techniques addressed in Method 525.2", and Procedure II is the random test (527.2, 2.2). Its
Annex A records that, when the method entered MIL-STD-810G, "the primary vibration control system
vendors offer MET options for time waveform replication (TWR), sine, shock, and random" (527.2,
Annex A 1).

The companion survey on shock
testing with several shakers covers the short-pulse end of the same problem (Cross 2026a).

### 1.2 Terms

The **reference** is the set of time histories to be reproduced, one per **control gauge**: the
accelerometers the controller reads and brings to their records. A **drive** is the voltage record
sent to one shaker's amplifier. One **play** is one run of the whole record, every drive played
together from start to end, with every control gauge recorded. The test article on its supports or
fixture, with its shakers and gauges, is called here the **system**.

The controller's picture of the system is its **measured frequency response**: on each frequency
line, a matrix $H$ with one row per control gauge and one column per shaker, giving the acceleration
at each gauge per volt of drive at each shaker. It is measured before the test in a step called
**identification**. If $D$ is the drive and $Y$ the control response, both transformed to frequency,
then on each line

$$
Y = H \, D
$$ {#eq-forward}

for a system that behaves linearly. A system with as many control gauges as shakers is **square**;
one with more control gauges than shakers is **tall**, and its shakers cannot in general make every
gauge follow its own record; one with fewer control gauges than shakers has many drives that meet the
reference, and one of them has to be chosen. Method 527.2 calls several exciters in one axis MESA and
several in more than one axis MEMA.

The **rule that works out the next drive** is the control law. Unlike random control, waveform
replication matches the record itself, so the phase of every frequency line matters. @fig-setup shows
the test and the iteration that the published sources describe.

![A waveform replication test with three shakers and six control gauges (a), and the iteration between plays that the sources of Section 3 print (b). Schematic only, not a particular test.](figures/fig1_setup.png){#fig-setup fig-alt="Panel a: a long flexible structure on three shakers, with six control gauges c1 to c6 on top. Dashed orange arrows carry each gauge's record to a controller box, which takes the reference records, the control records of the last play and the measured frequency response H (six gauges by three shakers), and sends three drive records down solid blue lines to the shakers. Panel b: five boxes. 1, identify H with independent random drives at low level; 2, invert, Z a regularized inverse of H; 3, first drive D0 equals Z times R; 4, play the whole record and record the control responses; 5, correct, the next drive equals the last plus g times Z times the error. Boxes 1 to 3 are blue and done once; 4 and 5 are orange, with an arrow from 5 back to 4: repeat until the error stops falling. A note says g is a gain, usually below 1, and Z is fixed in the classical form." data="data/fig1_setup.csv"}

## 2. How the Test Is Specified and Judged

### 2.1 What Method 525.2 Asks of One Exciter

Method 525.2 opens its discussion of tolerances with a warning: "At this point in TWR test
methodology, test tolerance specification is not well quantified" (4.2.2 a). It does not ask that the
control trace match the reference point by point: hardware and software "to accomplish this to a
bandwidth of 2000 Hz are currently not available", and it is "not recommended that TPP comparison be
the major determiner for test tolerance satisfaction", TPP being the time-point-by-time-point
difference. It recommends instead "time and frequency average estimates made over the same time frame
on the reference and control time traces" (4.2.2 a).

The reference is cut into segments that are stationary, short transients and long transients, each
held to the tolerances of the matching single-axis method (4.2.2 b and c), collected in
@tbl-standards. In "no case should vendor supplied software be relied upon for the specification of
TWR test tolerances", but the vendor's "rms error" should be tied to the specified tolerances closely
enough to stop a test: "If testing occurring in real time at levels exceeding the maximum test
tolerance rms error limit by 10 percent, the test needs to be interrupted" (4.2.2 c). Paragraph 4.3.4
words the threshold differently, as "a test tolerance limit of 10 percent" rather than a margin of 10
percent over a limit.

### 2.2 What Method 527.2 Adds for Several Exciters

Method 527.2 "does not address aspects of vendor-supplied software control strategy for a MET", and
"generally does not provide specific test tolerance information" (1.3 a and e). "The question of
reasonable tolerances in a MET is not simple for either MET procedure", and "test metrics will often
need to be addressed on a test by test basis" (4.2.2).

Its Annex C carries the waveform procedure. "Each of the metrics addressed in Method 525.2-Annex A
for SESA TWR is also applicable to the MDOF case, only the MDOF case will consist of an 'array' of
reference channels and an 'array' of control channels"; the tolerances "should not exceed" those of
the random, shock and gunfire methods for the matching kind of segment; and "This Method provides no
guidance for tolerance development under frequency segmentation" (Annex C 3). It adds three global
measures across all control channels: a root-mean-square error over time, an autospectral error and
a shock response spectrum error (Annex C 3.1 to 3.4). It warns that "in MEMA tests in which a
specific mechanical degree-of-freedom consists of a very small percentage of the composite energy
across all mechanical degrees-of-freedom, the associated error for that DOF will often be higher than
the desired test tolerances" (Annex C 3.1).

On procedure, Step 3 of Procedure I asks for identification in which "the initial signals sent to the
exciters for compensation must be statistically independent, and form vectors that are linearly
independent with respect to the DOFs to be tested", and Step 4 notes that "It is often desirable to
make an initial run at less than full level" (527.2, 4.5.2 a).

```{=typst}
#block(breakable: false)[
```

| Segment | Measure | Tolerance | Clause |
|:--------------|:-------------|:----------------------------|:-------------|
| Stationary | spectrum | as Method 514.8 | 525.2, 4.2.2 c (1)(a) |
| Non-Gaussian | variance | ±10 % of the reference | 525.2, 4.2.2 c (1)(b) |
| Shock | SRS, 5 % damping | -6 dB to +3 dB, 1/12 octave or finer | 525.2, 4.2.2 c (2)(a) |
| Shock | major peaks | ±20 % of the matching peaks | 525.2, 4.2.2 c (2)(b) |
| Nonstationary | short-time rms | ±1 dB, averaging time at most 1 % of the record | 525.2, 4.2.2 c (3)(a) |
| Nonstationary | normalized spectrum | ±3.0 dB over much of the band | 525.2, 4.2.2 c (3)(b) |
| Whole record | rms error | interrupt at 10 % over the tolerance limit (4.2.2 c), or above a limit of 10 % (4.3.4) | 525.2, 4.2.2 c; 4.3.4 |
| Several exciters | each of the above | per channel, plus global errors | 527.2, Annex C 3 |

: What MIL-STD-810H with Change 1 (2022) gives for a waveform replication test. The single-axis
tolerances of Method 525.2 apply to each segment of each control channel under Method 527.2.
Non-Gaussian and nonstationary segments are the method's stationary non-Gaussian and Product Model
cases. In 4.2.2 c (1)(b), (2)(b) and (3)(a) the ± sign is printed as an underlined plus; in (3)(b) it
is printed as ±. {#tbl-standards}

```{=typst}
]
```

None of these is a tolerance for a point that is not a control, and none says how close the iteration
must come before the test is played at full level. Method 525.2 leaves the subject open: "Significant
evolution needs to take place in understanding the extent of signal compensation, how it is
performed, what its limitations are, and just general overall TWR control strategy understanding"
(525.2, Annex A, closing paragraph).

### 2.3 Other Measures in Use

Schultz and Carter (2023) judge their simulated replication by TRAC, a correlation between the
measured and specified records, and by spectrograms of the error, and warn that TRAC "will be
sensitive to any phase shift or frequency errors so this metric should be used with caution" and that
"there is likely no one metric that is best". Coletti, Carter and Schultz (2025a) use the sum of
squared errors over the record, normalized by the energy of the specification. One maker's 2007 data
sheet states an equalization accuracy "within +/- 10% of the maximum reference" for the system
"Closed-loop on itself" (Spectral Dynamics 2007a), and a road-simulation brochure says its
convergence criteria may be evaluated "in all domains" (MTS, RPC Pro brochure). The first article in
this journal proposes a practice for judging multi-shaker tests that includes gauges the controller
does not see (Cross and Zwink 2026).

## 3. The Iteration Between Plays

### 3.1 One Pass Through the Inverse

The plainest drive is the reference passed once through the inverse of @eq-forward. The earliest
transient test with several electrodynamic shakers read for this survey did this: Rader and Berry
(1979) drove a truss with two shakers, and a rapid sine sweep measured the 2 by 2 matrix of
transfer functions, the matrix was inverted on each of "128 lines over the 50-Hz band", and the
inverse times the Fourier transform of the specified responses gave the drives (their Eqs. 2 to 4);
one transient was "a decaying 15-Hz sinusoid with a damping ratio of 0.2". They wrote the correction
the iteration uses, the new input as the old plus the inverse of the transfer matrix times the error
(their Eqs. 11 and 12), and judged that "this technique can be applied iteratively to achieve a high
degree of accuracy", but "the limited core storage prohibited its implementation." They concluded
that "the technique of controlling multiple shakers to specified transients is feasible", though "The
accuracy of control, particularly with respect to amplitude, was not as good as desired".

Apart from the adaptive filter of Section 7, the open papers found that replicate a waveform with
several electrodynamic shakers solve once through the inverse. Schultz and Carter (2023) cut the
reference into overlapping frames, zero-pad each, solve $X(\omega) = H^{+}(\omega) Y(\omega)$ on each
line with the pseudo-inverse from a singular value decomposition, and add the frames back with windows
chosen so that "the summation of overlapped windows is equal to one over the entire record". "In this
case, no regularization was utilized though that is typically necessary to minimize the effects of
noise on the estimated inputs." Their test is a simulated chain of six masses with three controlled
points and two drives; TRAC was 1.0 at each output with the exact model, and fell to 0.96, 0.89 and
0.97 when two modes moved from 113 to 106 Hz and from 298 to 281 Hz. Schultz (2019b) reports the same
solve on a plate with two shakers and twelve accelerometers, and in simulation with two, four and six
inputs: more shakers improved the match, but "even with six inputs, the response is not matched
perfectly early in time", and "simply adding more inputs will not guarantee perfect replication"; the
two worst gauge locations "are both on the centerline, which means they have no ability to affect
certain modes, limiting the controllability."

Reichel and Meywerk (2023) replicate accelerations from single obstacle crossings at the seat rails,
foot rests and seat back of a vehicle body, driven by inertial electrodynamic shakers, by "the direct
calculation of the inverse transfer function using block-oriented nonlinear system identification",
one pass and no iteration. They found that "The implementation of an electrodynamic shaker for each
controlled measurement point turns out to be mandatory", and that "Due to the mutual influence, the
separate drive signals cannot simply be combined." Coletti, Carter and Schultz (2025a) take the
open-loop solve over the whole record and study what noise in the measured frequency response does
to it: the computed drive becomes non-causal, a "pre-echo". On a simulated chain with three inputs
and eight outputs, "A minimum-energy multilinear FRF smoother reduces error significantly at most
SNRs", and the results "may change if there are systematic FRF errors (such as those from leakage) or
if the system is slightly nonlinear."

### 3.2 The Iteration and Its Printed Forms

The method the sources describe as practice plays the drive, measures the error, and corrects. In the
notation of @fig-setup, with a fixed inverse $Z$ of the measured response and a gain $g$, it is

$$
D_{k+1} = D_k + g \, Z \, (R - Y_k)
$$ {#eq-iteration}

on every frequency line of the record, the first drive being $D_0 = Z R$ or zero. The sources print
it with the gain as a matrix or a filter. Johansson (2012, Eq. 3.1) writes $U_{n+1} = U_n + Q
\bar{G}^{+}(R - Y_n)$ on each line, with $Q$ "a safety factor matrix to prevent overcompensation and
ensure convergence" and $\bar{G}^{+}$, which "is the pseudoinverse of the estimated transfer function,
acquired by structural dynamic identification testing". Balasubramanya (2024, Eqs. 2.39 to 2.42) uses
a diagonal matrix of "iteration constants" between 0 and 1 that "can also be iteration-dependent".
Smolders (2007), who calls the procedure "an industrial LILC procedure, called time waveform
replication (TWR)", a linear iterative learning control, starts from the inverse model and adapts a
diagonal gain that "is adapted during each iteration, for example divided by two, until the
performance cost function, for example the relative RMS tracking error [...] decreases" (his Eq. 4.14
and Algorithm 1). Eksteen (2014) writes the iterative learning control form $u(i+1) = Q(u(i) +
L(e(i)))$, with $Q$ a filter and $L$ a gain times an approximate inverse (his Eqs. 3.31 and 3.46),
and says that this "is also the form of the ILC
algorithm in response reconstruction for purposes of automotive fatigue testing". Wang and co-authors
(2019) write the "classical offline" iteration for a system $G \in \mathbb{C}^{M \times N}$ with the
Moore-Penrose pseudo-inverse and a gain between 0 and 1 (their Eq. 3), and state of commercial
road-simulation software that "All these systems use the same fundamental mathematical approach". A
2001 patent describes the same loop as prior art, with an M by N pseudo-inverse for a non-square
system and a relaxation gain that "trades off rate-of-convergence against iteration overshoot" and
"minimizes the possibility that the test vehicle will be overloaded during the iteration process due
to nonlinearities" (US 6,285,972, description).

Among the papers read, one prints the iteration together with a test of it with more than one
actuator, and one describes it in words with a test. De Cuyper and co-authors (2002) print it as their
Eq. 2, $u^{j} = u^{j-1} + \hat{G}^{-1} Q^{j} (r - y^{j-1})$, with $Q^{j}$ "a diagonal matrix,
containing the iteration gains for iteration $j$" whose elements lie between 0 and 1, and test it on a
suspension test machine with two hydraulic actuators, where "The 2 outputs of the system are the
vertical and lateral forces, measured close to the actuators" and the targets are synthetic signals
over 0 to 20 Hz. Their gains were set by hand: "4 iterations are performed with a gain of 30% for both
channels, followed by 2 iterations with 50% gain. Then, a final 7th iteration with 100% correction
gain has been performed" (p. 65). Lachenmayr (1992) describes, in words and a figure, the iteration of
IABG's software on a six-actuator hydraulic table for space qualification: the Fourier transform of
the error is multiplied by the inverse of the measured transfer function matrix, "the so called
impedance function matrix", and added, times a factor greater than 0 and at most 1, to the last
drive, with 2 to 10 iterations needed depending on the accuracy and the test object (pp. 65 and 66;
Section 8).

On the gain, Balasubramanya writes that "in practice, the iteration step-size is
usually chosen by trial and error" since the multiplicative model error $\Delta G$ "is never
explicitly known", and Wang and co-authors that "In practice, the gain is generally chosen manually
with the iterations."

### 3.3 Where It Came From

The sources read attribute the method in different ways, given here in their authors' words. De
Cuyper and co-authors (2002): "Dodds [4] was the first to suggest a frequency domain approach to solve
this multivariable tracking problem", their reference 4 being Dodds's 1972 Glasgow thesis.
Balasubramanya (2024): "The first iterative frequency domain based road replication method was
developed by Dodds", citing the same thesis; he credits Cryer and co-authors as the first to present
an iterative learning control scheme "to accurately replicate road vibrations on test vehicles for
service environment replication". Johansson (2012): "One of the first examples of the Time Waveform
Replication (TWR) algorithm applied to structural dynamics testing was presented by Cryer et. al.",
whose direct inversion "proved unsuccessful", while "by approaching the solution iteratively
(compensating for modeling errors and nonlinearities), good agreement between measured output and
desired response could be achieved." Lachenmayr (1992) writes that the off-line iteration packages
then on the market "all are based more or less on theoretical work done in USA", citing two Shock and
Vibration Bulletin papers by Fisher, of 1973 and 1977, which were not obtained.

What was read of the earliest works does not settle the matter. The parts of Dodds's thesis read
(abstract, contents, conclusions and the opening of its chapter on laboratory simulation) describe a
laboratory simulation built on the statistical properties of the road surface, and no iteration on
measured responses. A 1977 Dodds publication for MTS Systems, "A computer system for multi-channel
remote parameter control of a test specimen", is in the reference lists of Balasubramanya (2024) and
Plummer (2007) and was not obtained, nor were the other Dodds items in Lachenmayr's list. Cryer,
Nawrocki and Lund's 1976 paper, "A Road Simulation System for Heavy Duty Vehicles", was not obtained;
its abstract describes a multiple-input, multiple-output systems analysis of a heavy-vehicle road
simulator with vertical inputs at the tires and laboratory results, and does not mention iteration.
An earlier SAE paper, Kao and Chang (1972), describes in its abstract "on-line transient waveform
control of nonlinear electrohydraulic test systems", in which "digital iteration techniques, which
compensate the frequency coupling and the effects of nonlinearities [...] were used to define the test
system transfer function"; the abstract does not say how many exciters were controlled, and the paper
was not obtained. This survey does not say which published use of the iteration came first.

### 3.4 What the Sources Say About Practice

Lachenmayr (1992) writes that "Several software systems for off-line iteration are today available on
the market", citing three makers' documents and his own company's program; De Cuyper and co-authors
(2002) that "Current industry practice to solve this control problem is to use an off-line iterative
control process"; and Wang and co-authors (2019) name two commercial road-simulation packages as
using it.

What is controlled varies: forces, spindle forces in simulation, the six motions of a table, and, as
Johansson describes Cryer's work, an acceleration at each wheel spindle. On how many responses are matched per actuator, the
theses disagree. Balasubramanya (2024) writes that "most test rig setups are over-determined systems
with more sensors (or targets) than actuators"; Eksteen (2014) treats "the general deterministic
square, MIMO case, which is applicable to many laboratory situations" and adds "In practice, however,
square systems are common." Johansson (2012) puts the change in time: "While initially being used on
systems with (next to) collocated sensors and actuators, developments to account for more sensors
than actuators [12, 50] have enticed study of which sensor outputs to replicate in order to achieve
the best correlation with an end goal [96]" (his references, none obtained here). Smolders (2007)
writes: "The number of shakers used in the automotive industrie [sic] varies from one up to as many as
twelve".

Where the tested iterations and in-play updates read say where the matched responses are, they are
next to the inputs:
forces "measured close to the actuators" (De Cuyper and co-authors 2002), each shaker "as close as
possible to the corresponding accelerometer" (Gao and co-authors 2023, Section 7), and, in
Johansson's account of early practice, "(next to) collocated sensors and actuators". Johansson says
why it matters: "If the input of the TWR algorithm is not collocated with the output to be tracked,
the set of controllable and that of observable modes of the test specimen may differ." Gauges spread
over a structure appear in the one-pass tests of Section 3.1, such as twelve accelerometers on a
plate. None of the sources read says how far apart the matched sensors may be on a flexible body
when they are not next to the inputs.

## 4. When the Iteration Converges

### 4.1 What the Sources State

Johansson (2012) writes the iteration for "i inputs, j outputs and k frequency points" as a
fixed-point iteration on the drive, $u_{n+1} = Q \bar{G}^{+} r + (I - Q \bar{G}^{+} G) u_n$ (his Eq.
3.7), and states that it converges, for a linear system, when that map is a contraction:

$$
\lVert I - Q \, \bar{G}^{+} G \rVert < 1
$$ {#eq-contraction}

(his Eq. 3.13, p. 10). The pseudo-inverse covers a system with more control gauges than shakers.
"Furthermore, it shows that a poor inverse model can be compensated to some extent by a small Q." He
also shows that wherever the iteration settles, $Q \bar{G}^{+} (r - y_\infty) = 0$ (his Eq. 3.16), a
result that "holds as long as $u_\infty$ is a fixed point" without assuming a contraction, in a
noise-free setting.

De Cuyper and co-authors (2002, Eq. 4) and Balasubramanya (2024), who attributes the analysis to De
Cuyper, write the error recursion with the true response $G = (I + \Delta G)\hat{G}$ and $\Delta G$
"a multiplicative output uncertainty": $E_i = (I - (I + \Delta G) M_i) E_{i-1}$, which falls from play
to play when $\lVert I - (I + \Delta G) M_i \rVert_{2} < 1$ (Balasubramanya's Eqs. 2.44 and 2.47). For
one channel and a constant gain $\mu$, the model error must lie in a circle in the complex plane
centred at $(1/\mu - 1, 0)$ with radius $1/\mu$ (his Eqs. 2.48 and 2.49). Smolders (2007, Eq. 4.15)
gives the norm condition for a square system, and Eksteen (2014, Theorem 3.3) a version for
nonlinear systems. Wang and co-authors (2019) choose the gain at
each play, update the inverse model by Broyden's method, and prove that the error then does not rise
from play to play (their Eq. 27); on a simulated three-channel suspension test machine the modified
update reached their 1 percent threshold in five iterations against nine for the classical update at
a gain of 0.5.

These are sufficient conditions on a norm, or a proof for a modified update. Iterative learning
control states more (Section 6): the long-run condition for the lifted system, a spectral radius of
$Q(I - LG)$ below one (Rogers and co-authors 2024, Eq. 14), and, for one input, a condition at each
frequency and a limit on the model's phase (Section 4.2). None of the waveform replication sources
read states the long-run condition direction by direction for several shakers, or says which model
errors a smaller gain cannot repair.

That the iteration converges was not always taken as settled. Lachenmayr (1992) writes: "Up to now a
thorough theroretical [sic] investigation of the procedure and a proof of its convergence are not
available". Balasubramanya and Southward (2024) write that the frequency-domain iterative methods
"necessarily assume linearity in the dynamic system, which is frequently a poor assumption that can
either lead to the divergence of the iterative process or exceptionally large amounts of iteration
time". Two abstracts, all that was read of their papers, say that the iteration in common use can
fail: "The industry standard approach, the so-called inverse algorithm, does not always converge to a
suitable solution" (Daley, Owens and Hätönen 2007), and Hay and Roberts (2007) propose "a new
iterative algorithm with better convergence than the commonly used iterative algorithm which does not
always converge".

### 4.2 The Phase Condition With Several Shakers

For one input the condition is known in iterative learning control. With an update through the
inverse of the model, a learning gain $\beta$, and the true response equal to the model times a
multiplicative error $U(z)$, the error falls monotonically for every model error that keeps $|1/\beta
- U(z)| < 1/\beta$ at every frequency (Harte, Hätönen and Owens 2005, as Owens, Hätönen and Daley
2006 and Harte 2007 set it out). "In addition, the phase of the uncertainty must lie in the open
range" from $-\pi/2$ to $\pi/2$ (Owens, Hätönen and Daley 2006, p. 2). Harte (2007, p. 64) writes that the
inverse algorithm tolerates a model error of up to 90 degrees of phase "for all frequencies but that
the gain tolerance is phase dependent", and names the analysis for several inputs and outputs as
further work (p. 114). Longman (2003, p. 107) gives the limit from experience: "an error of 90
degrees will normally violate the frequency based monotonic decay condition for good transients".
Balasubramanya's circle (Section 4.1) is the same condition for one channel. What follows restates
the limit for this test and works out its form with several shakers, where it holds direction by
direction on each frequency line. It uses only @eq-forward and @eq-iteration, on one frequency line,
for a system that responds linearly at the level being played.

Let the structure at the level played respond as $Y = H D$, and let the law hold the fixed inverse
$Z$ of a measured response $\hat{H}$. Let $D^{*}$ be a drive the iteration can settle at, one with
$Z(R - H D^{*}) = 0$. Subtracting this from @eq-iteration,

$$
D_{k+1} - D^{*} = (I - g \, Z H)(D_k - D^{*}).
$$ {#eq-drive-error}

The drive settles from every starting drive exactly when every eigenvalue of $I - gZH$ lies inside
the unit circle: the long-run condition of iterative learning control (Section 6), here on one
frequency line. When $Z$ is the exact pseudo-inverse of $H$ and $H$ has full column rank, $Z H = I$
and the distance to $D^{*}$ shrinks by $1 - g$ at every play. When it is not, let $v$ be a direction of
the drive in which $Z H$ acts as a single complex number, an eigenvector with $Z H v = \rho
e^{j\varphi} v$. Then $\rho e^{j\varphi}$, an eigenvalue of the true response times the model's
inverse, is how the structure responds in that direction compared with what the model expects: $\rho$
how much larger the response is than the model says, and $\varphi$ the phase error of the model. It
is an eigenvalue, not a singular value: with several drives the direction is one the product $Z H$
leaves unchanged, which a singular direction is only in special cases. With $m$ shakers and $n$
control gauges, $Z H$ is $m$ by $m$ on a square or tall system; on a system with fewer control gauges
than shakers the same reasoning applies to the error and the $n$ by $n$ product $H Z$. Along $v$,
@eq-drive-error multiplies the distance at each play by $1 - g\rho e^{j\varphi}$, and

$$
\left| 1 - g\rho e^{j\varphi} \right|^{2} = 1 - 2 g\rho \cos\varphi + g^{2}\rho^{2}.
$$ {#eq-factor}

This is below one exactly when $g\rho\,(g\rho - 2\cos\varphi) < 0$, which for a positive gain is

$$
0 < g < \frac{2 \cos\varphi}{\rho}.
$$ {#eq-phase-limit}

The right side is positive only when $\cos\varphi > 0$, that is, when $|\varphi| < 90$ degrees. If
the model's phase is wrong by 90 degrees or more in any direction the law corrects, @eq-factor is at
least one for every positive gain, and the drive in that direction does not settle however small the
gain. A smaller gain repairs an error of size, $\rho$ far from 1; it does not repair an error of
phase. For one channel, with $\rho e^{j\varphi}$ in place of $1 + \Delta G$ or $U$ and $g$ in place of
$\mu$ or $\beta$, @eq-phase-limit is Balasubramanya's circle and the condition of Harte, Hätönen and
Owens.

Two more consequences follow from @eq-factor. Over all gains, the factor is smallest at $g\rho =
\cos\varphi$, where it equals $|\sin\varphi|$; so even the best gain needs $\ln 0.1 / \ln|\sin\varphi|$
plays to cut the error in that direction tenfold, about 3.3 plays at a phase error of 30 degrees, 16
at 60 degrees and 150 at 80 degrees (@fig-convergence b).

And a tall system never reaches the whole reference. With an exact model, $Z H = H^{+} H = I$ on the
drives, and at the settled drive the error is $(I - H H^{+}) R$, the part of the reference outside
what the drives can make: the least-squares residual, which is the fixed point Johansson states as
$Q \bar{G}^{+} (r - y_\infty) = 0$ (his Eq. 3.16). No gain changes it. With a model error the
iteration still converges when @eq-phase-limit holds in every direction, but it settles where the
model's pseudo-inverse sees no error, $Z (R - H D^{*}) = 0$. The error left there is $(I - H (Z
H)^{-1} Z) R$, an oblique projection of the reference rather than the orthogonal one, and it is
larger than the least-squares residual whenever the model's picture of what the drives can make
differs from the true one. In a worked example with 12 control gauges and 4 shakers, the model was
the true response multiplied by the identity plus a random complex matrix, scaled so that the model
was wrong by 20 percent in the 2-norm. At a gain of 0.5 the iteration converged, the model saw an
error of about $3 \times 10^{-17}$ at the end, and the error left at the gauges was 3.177 against a
least-squares residual of 3.166, about 0.3 percent more, for a reference of size 3.57. Over 1000 such
cases the settled error was larger than the least-squares residual in every case, by a median of 0.5
percent and at most 2 percent (this article's arithmetic; the script is in the article's code
bundle). With fewer control gauges than shakers and a full-rank system, the same argument applied to
the error leaves none at the gauges once the iteration converges.

![How the phase error of the model in one direction limits the iteration between plays: (a) the factor by which the error in that direction changes at each play, for four values of the gain times the size ratio; (b) the number of plays the best gain needs to cut that error tenfold. This article's arithmetic from @eq-factor.](figures/fig2_convergence.png){#fig-convergence fig-alt="Panel a plots, against the model's phase error from 0 to 180 degrees, the factor by which the error changes at each play, with the region above 1 shaded: the error grows. Four rising curves for g rho 0.25, 0.5, 1 and 1.5 (blue solid circles, green dashed squares, orange dash-dot triangles, pink dotted diamonds) start at 0.75, 0.5, 0 and 0.5 and cross 1 near 83, 76, 60 and 41 degrees. At the dashed line at 90 degrees every curve is above 1. Panel b plots, on a log scale from 1 to 10,000, the plays the best gain needs to cut the error tenfold, rising without bound toward 90 degrees; orange squares mark 3.3 plays at 30 degrees, 16 at 60 and 150 at 80." data="data/fig2a_error_factor.csv"}

Where a phase error of 90 degrees comes from in practice is the subject of the sine survey in this
journal, which works out that a low-level model's phase at a resonance that has moved with level is
wrong by about $2\arctan(\delta)$ for a move of $\delta$ half-power bandwidths (Cross 2026b). For one
mode the largest phase error over frequency reaches 90 degrees after a move of 1.01 bandwidths for a
quality factor of 50, about 2.0 percent of the frequency, and after 1.05 bandwidths for a quality
factor of 10, about 10.5 percent (this
article's arithmetic; the script is in the article's code bundle). That arithmetic is for one mode and
one channel; with several shakers the eigenvalues of $Z H$ decide.

The derivation is a statement about one line and one direction. It assumes the system is linear at
the level played and does not change between plays, and it describes where the iteration ends up as
the number of plays grows, not each play. The norm conditions of Section 4.1 also make the error fall
at every play; the eigenvalue condition here does not, and where $I - gZH$ is far from a normal matrix
the error can grow for some plays before it falls.

## 5. Regularization, Band Limits, More Responses Than Drives, and Drive Limits

### 5.1 The Inverse

At a resonance of the system, or where one shaker barely moves a gauge, $H$ is close to losing rank:
some pattern of drives barely moves the control gauges, and inverting it asks for large drives. The
ratio of the largest to the smallest singular value of $H$ on a line, its condition number, measures
this. In a simulated study of nine shakers estimating the forces of an acoustic field on a plate,
Schultz (2019a) found that "The condition number typically peaks at modes of the system" and that the
errors "seem to correspond to condition numbers above around 1000"; truncating the small singular
values and Tikhonov regularization, $(H^{H} H + \lambda^{2} I)^{-1} H^{H}$, both "proved effective at
reducing errors. The amount of regularization is important; too little and the errors will not be
reduced while too much will change the form of the FRF matrix". Maji (2020) puts the trade in one
sentence: "obtaining realistic input loads and maintaining accuracy of output are often pitted against
each other." Schultz and Avitabile (2020) restrict the drive to the few patterns the system responds
to most strongly, "an extreme form of regularization", which in a simulated beam cut the
root-mean-square force "by at least 1.3 times [...] and as much as 7.7 times". For
six-degree-of-freedom random control, Schultz and Rohe (2025) recommend "regularization of some kind".

These are random or force-estimation studies. Coletti, Davis and Schultz (2025b) bring the same tools
to the waveform problem: "a simple pseudoinverse often generates very large inputs", and "Because the
loads that actuators can provide are limited, the required input energies are often infeasible or
risk over-exciting unmeasured locations." They choose shaker locations and a Tikhonov-regularized input
together, with one weight on the input over all frequencies, because "unequal values generally yield
a non-Pareto-optimal solution", in simulations with fewer, as many and more control points than
shakers. The input is penalized, not bounded, and the solve is open-loop.

In the theses that print the iteration, the inverse is a pseudo-inverse with small singular values
left out (Balasubramanya 2024, Eqs. 2.32 and 2.33; Johansson 2012); in the 2002 test it is the plain
inverse of a 2 by 2 matrix (De Cuyper and co-authors 2002); and the one-pass multi-shaker papers of
Section 3.1 do not regularize. Inside an update, the sources read regularize in iterative learning
control: norm-optimal iterative learning control penalizes the change of input from one trial to the
next, and Volckaert and co-authors penalize the input and its change from one sample to the next
(Section 6), on one-input or numerical examples. In the sources found, nothing regularizes the
frequency-domain iteration between plays with several shakers; the nearest is the quasi-Newton update
of Wang and co-authors (2019), which changes the model and the gain from play to play but does not
regularize. Eksteen (2014) gives the reason it matters more for an iteration than for a single solve:
"The model uncertainty at high frequencies in combination with the high gain of the inverse
compensator at high frequencies can limit the bandwidth over which convergence can be achieved."

### 5.2 Band Limits and Weights

The record is replicated over a band and the drive is set to zero outside it; Method 525.2 asks that
the reference and control traces be "band-limited to the exact SESA frequency band of interest" for
comparison (4.2.2 c). Johansson's account of practice has weights on bands and on channels "varied
during the test". Reichel and Meywerk (2023) raised the lower limit of their band from 10 to 13 Hz
"because in some replications the displacement limit of the electrodynamic shakers was reached". For
the single solve, Coletti, Davis and Schultz (2025b) set the regularization weight without an
analyst's choice, one weight for all frequencies (Section 5.1). For the iteration between plays, no
comparison of band limits, weightings or regularization choices, and no rule for choosing them, was
found.

### 5.3 More Control Gauges Than Shakers

The iteration is printed for systems with more control gauges than shakers: with a pseudo-inverse and
a general number of inputs and outputs by Johansson (2012) and Wang and co-authors (2019), and as an M
by N pseudo-inverse in the 2001 patent (Section 3.2). On what a tall system can reach, the sources
agree with Section 4.2. Johansson shows that the iteration settles where the error, passed through the
inverse, is zero, so that "the projection of the output error by" $Q\bar{G}^{+}$ "will be minimized"
(Eq. 3.16), and gives the physical cause: "if there are eigenmodes of the test specimen in the desired
frequency range of the test which are uncontrollable, it can be shown that the required input force
and/or the error between test output and desired reference will be large" (abstract; the proof is in
an appended paper not read here).

One maker's white paper shows what the choice of gauges does: with three drives tuned to replicate
the responses at the base of an assembly, "the responses at the control sensors are perfectly matched
after five tuning iterations" but the drives "lead to significant over-testing" at a beam of the
assembly, while in its rectangular strategy "the control responses do not perfectly match the targets
anymore; however, the monitoring responses are much closer to the operational data" (Siemens 2019).
The random survey in this journal reports a similar finding for random control (Cross 2026c). Schultz
(2019a) ends with the question this raises: "should the focus be only on response levels at a small
number of points, or should specifications and test objectives move toward a more full-field
perspective".

The reverse case, more actuators than motions to control, is treated for tables. Fitz-Coy,
Nagabhushan and Hale (2010) write the drive transform of an over-actuated table as a Moore-Penrose
pseudo-inverse and note that "combinations of motion defined by the null space still have the
potential to excite flexible body modes" (p. 295); their paper has no iteration.

### 5.4 Limits on the Drive

The drives a waveform iteration asks for are bounded in practice by amplifier voltage, shaker stroke
and force, and the safety of the test article. What the sources read do about it:

- **Bounds inside an iterative update.** Volckaert, Diehl and Swevers (2011) write limits on the
  input into an iterative learning control update, on a one-input robot arm in simulation, and
  Volckaert, Swevers and Diehl (2010) give a two-step update with inequality constraints on the input
  that "allow the algorithm to prevent saturation", with a numerical example. The constrained
  norm-optimal algorithm of Rogers and co-authors (2024, Theorem 7) keeps the input in a set and still
  converges monotonically (Section 6).
- **A penalty, not a bound.** The regularized solves of Section 5.1 lower the drive by a penalty on
  its size; none of them bounds it.
- **A smaller gain.** The 2001 patent chooses the gain partly so that the test vehicle is not
  overloaded during the iteration (Section 3.2), and Lachenmayr (1992) prefers iteration off-line
  because between steps "the operator can have a look at intermediate results, judge about the
  convergence and the loading of the test object".
- **Limits reached in tests.** In Reichel and Meywerk's comfort simulator the shakers' displacement
  limit forced a change of band (Section 5.2). In a twelve-shaker vibration test combined with shock,
  not described as waveform replication, "Two shakers eventually aborted at full level – high
  voltage", and "Full-level vibration and shock was not achieved" (Soine and co-authors 2025).

None of these bounds the drives of several shakers in a waveform iteration on a flexible structure,
and none is shown on hardware for that test.

## 6. What Iterative Learning Control Theory Adds

Iterative learning control is the control-theory name for an update that learns from one trial to
the next, and @eq-iteration is one. The theory adds four things to the practice of Section 3.

**A robustness filter.** Rogers and co-authors (2024) write the general update as $u_{k+1}(p) =
Q(q)[u_k(p) + L(q)e_k(p+1)]$, with $Q(q)$ and $L(q)$ "the Q-filter and learning function". Eksteen notes that a $Q$ other
than one leaves a bias in the limit (his Eq. 3.40): the iteration trades the size of the remaining
error for robustness to model error.

**Conditions in the long run and at each frequency.** Rogers and co-authors state the long-run
condition for the lifted system, in which a whole trial is one vector: "Then the controlled system is
asymptotically stable if and only if r(Q(I − LG) [sic] < 1", with r the spectral radius (their Eq.
14). For one input they give a condition that can be checked frequency by frequency, the largest
value over frequency of $|Q(1 - GSL)|$ below one, with $GS$ the system under its feedback controller
(their Eq. 47). For an update through the inverse of the model, Owens, Hätönen and Daley and Harte
show that the phase of the model error must stay within 90 degrees (Section 4.2). They refer the design of multivariable learning filters to other
work, not read here.

**Updates with proven monotone convergence.** For gradient iterative learning control, when the
learning gain satisfies $0 < \beta \lVert G \rVert^{2} < 2$, "the tracking error norm converges
monotonically" (Rogers and co-authors, Theorem 5). Norm-optimal iterative learning control chooses
each new input by minimizing $J(u) = \lVert e \rVert^{2} + \lVert u - u_k \rVert^{2}$, a tracking term
and a penalty on how far the input moves in one trial, and the cost does not rise from trial to trial;
its constrained form keeps the input in a set and still converges monotonically (Theorem 7). Both work
through the adjoint of the system model rather than its inverse. The quasi-Newton update of Wang and
co-authors (2019) is a further example, written for a multi-axis road simulator.

**Bounds and nonlinearity inside the update.** Volckaert, Diehl and Swevers (2011) split each trial
into two optimization problems, a correction of the model from the last trial's error and an inversion
of the corrected model, and write limits on the input, $u_{min}$ and $u_{max}$, into the inversion,
with penalties on the size of the input and on its change from one sample to the next; "Regularization
with" $R_u \neq 0_{N \times N}$ "can be necessary to apply the algorithm to non-minimum phase systems".
Their example is a one-input robot arm with a torque limit, in simulation; their 2010 paper sets out
the same two steps with a numerical example (Volckaert, Swevers and Diehl 2010).

None of these iterative learning control sources shows a multi-shaker vibration test. Rogers and
co-authors' 2024 survey of the field contains no shaker or vibration example; Eksteen applies his work
to a quarter-vehicle road simulator; Volckaert and co-authors mention automotive durability testing as
an example of "such a large ILC problem"; Harte and Owens, Hätönen and Daley treat one input.

## 7. Correcting During the Play

Everything above corrects between whole plays. A drive can also be corrected while the record plays,
sample by sample or block by block, or the model updated as the test runs.

**An adaptive filter on four electrodynamic shakers.** Gao, Ziegler, Hartlieb, Heinemann and Eberhard
(2023) reproduce the vibration measured on the strainer of a painting during a road transport. Four
electrodynamic shakers drive the painting's hanging system, each next to one accelerometer measuring
perpendicular to the painting, so the system is square; the strainer "is thus assumed to be a rigid
body". The controller is a multi-channel filtered-x least-mean-squares adaptive filter running in real
time: each shaker's drive is a finite impulse response filter of its own reference, and its weights
are updated at every sample from the errors at all four accelerometers filtered through a model of all
sixteen paths,

$$
\boldsymbol{w}_j(k+1) = \boldsymbol{w}_j(k) + 2\mu \sum_{i=1}^{N} \boldsymbol{f}_{ij}(k)\, e_i(k), \quad N = 4,
$$

with $\mu$ "the convergence coefficient" (their Eq. 12, p. 5376), the path models identified off-line
beforehand with narrowband noise. They report that "Even though some overshoot in the reproduced
acceleration can be observed in some cases, the overall reproduction is very good", with poorer
results on "the components with smaller amplitudes, especially high frequency components", and give
no convergence proof. It is the one update read that is printed and tested on several
electrodynamic shakers during the play.

**A model corrected frame by frame on a shaking table.** Xun and co-authors (2025) cut an earthquake
record into frames of 1024 points; after each frame is played, the system matrix is identified from
that frame, corrected frequency line by frequency line when coherence or power measures say the new
estimate is better, and inverted to compute the drive of the next frame (their Eqs. 14 and 15). On a
unidirectional shaking table carrying a nonlinear tuned-mass damper, they report better
reproduction after one run than the off-line iteration, while noting that for "more robust specimens"
the off-line iteration "with multiple iterations may achieve higher accuracy". The matrix form is
written for several inputs and outputs, but the test is on one axis. Zhang, Feng, Hao, Hu and Liang
(2023), known here from the abstract only, describe an adaptive iterative learning control for
electro-hydraulic shaking tables that can "update the system impedance in real time during the control
process", with experimental tests; the abstract does not say how many axes the table has.

**Adaptive and real-time control of tables, and others known from summaries.** Gizatullin and Edge
(2007) give each axis of a six-actuator hydraulic table its own adaptive controller tracking position
commands, not a recorded waveform, and report that "During testing, adaptive gain drift was observed".
Plummer (2016) controls a six-degree-of-freedom shaking table in real time by modal control because
"many tests involve the failure or partial failure of the specimen, and thus iteration cannot be used
in these cases". Johansson (2012) summarizes others, each known here only from his description: online
feedback added to the iteration by a group in Belgium, for one input and for several; Shen and
co-authors' combination of "adaptive MCS and AIC" for a shaker table; and a "decentralized FIR filter
AIC approach" commercialized for multi-input testing, citing US 5,623,402. Of the Belgian work, De
Cuyper and co-authors (2002) report that a real-time feedback loop added to the off-line iteration
reached the same accuracy on their two-actuator machine "in only 3 iterations" instead of 7.

**Updates computed off-line from a sample-by-sample filter.** Balasubramanya (2024) and
Balasubramanya and Southward (2024) replace the frequency-domain iteration with a pulse-train
filtered-x least-mean-squares filter whose drive is worked out off-line and played as a batch; the
multi-channel cases are a simulated quarter-car with two inputs and three outputs and an experiment
with two loudspeakers and microphones in an anechoic chamber (the thesis's Section 7.3.4). Of on-line
methods in general they write that "these often carry the risk of parameter drift, control
saturation, and damage to actuators".

**What the standard and the makers say.** Method 527.2, in its annex on system identification for
multi-exciter control, describes two drive update methods: one "based simply on continuous updates of
the system transfer function", performed "throughout the duration of the test", and one in which
"Typically, some fraction of the error is applied to a correction of the coupling matrix", a matrix it
defines for random control (527.2, Annex B 3.5). One maker's brochure: "The MIMO TWR control is
carried out based on block by block of data", with one algorithm that keeps the measured response and
corrects the drive "from one block to the next" and another that updates "the system FRF Matrix
online, as test goes", with a "Transfer Function Update Ratio" between 0 and 0.5 (Crystal Instruments
2021). A road-simulation brochure describes an inverse model that "adapts the system model" during
iterations (MTS, RPC Pro brochure). None prints the update.

## 8. Multi-Axis Tables Outside Automotive Testing

Fisher (1977) described a four-actuator hydraulic table whose control computer removed the coupling
between actuators by "a compensation matrix, which is simply the product of the desired
system-transfer matrix and the inverse of the measured transfer matrix", the transfer matrix being
measured "at the full test level to minimize nonlinear effects"; its software included a program for
"Transient response testing", and the report gives no equations. Lachenmayr (1992) describes IABG's
hydraulic table, first built in 1975 and used in its two versions for more than 650 qualification
tests: six actuators moving a table of 4.1 by 3.2 m in six degrees of freedom, each actuator under its
own controller, a table controller that transforms the six table motions to the actuators, and the
off-line iteration of Section 3.2 as the outermost layer, "dedicated only to deal with the
interaction of test table and test object or non-linear effects". With it he reproduced a
six-degree-of-freedom transient derived from launcher flight data on a satellite structural model and
judged the ninth iteration's result "quite good".

Smallwood and Gregory (2008) report a twelve-shaker electrodynamic table in six degrees of freedom
where "Input/output transformation matrices were used to convert 12 accelerometers and 12 shakers to a
6x6 rigid body control matrix", for random control to 5000 Hz. Soine and co-authors (2025) describe
twelve shakers on a frame driving a resonant plate, with eight triaxial control accelerometers, for
vibration combined with a projectile shock, not described as waveform replication. Plummer (2016)
controls a table with seven actuators for six degrees of freedom; of such over-constrained tables he
writes that "internal force control is used to prevent actuators 'fighting' one another". He also
writes that "Experimental research into multi-axis control of vibration tables is fairly sparse". Civil shake tables iterate through an inverse in one
axis: Nakata (2012) writes that the "transfer function iteration method" of Spencer and Yang (1998, as
he cites them) is "employed in many commercial shake tables". Phillips and Spencer (2012) control
several hydraulic actuators coupled through a specimen, in a real-time hybrid simulation with a
three-actuator numerical example, not waveform replication.

## 9. What Controller Makers State

Makers' public pages and data sheets describe features, not methods, and their figures are their own
claims under their stated conditions. Method 525.2 itself says that understanding how the vendor
software determines the test tolerances "will require direct contact with the vendor of the TWR
system" in most cases (4.5.3 a). @fig-vendors summarizes what each maker's documents state about
waveform replication with several drives, counting only documents read as text.

![What controller makers' public documents state about waveform replication with several drives, counting only documents read as text. A filled circle is a statement in such a document; a dash, not stated in the documents read as text; a cross, pages that were refused, missing, or seen only through a summary, which is not counted. The m+p international row rests on a single-axis brochure (m+p international 2025). The document behind each cell is in the data file.](figures/fig3_vendors.png){#fig-vendors fig-alt="A grid with nine makers as rows and eight features as columns. The features are: several drives, random identification, drive corrected from error, model updated in test, update gain stated, inverse threshold stated, more controls than drives, and transformations. Crystal Instruments has filled circles for the first five and dashes for the last three. Spectral Dynamics has filled circles in seven and a dash for more controls than drives. Siemens has filled circles for several drives, drive corrected from error and more controls than drives, and dashes elsewhere. MTS has filled circles for several drives, random identification, drive corrected from error, model updated in test and transformations, and dashes elsewhere. Vibration Research has dashes in every column. m plus p international has a filled circle for drive corrected from error and crosses elsewhere. Data Physics, HBK and Instron have crosses in every column." data="data/fig3_vendor_statements.csv"}

The fullest statement of a method in the makers' documents read is a 2007 data sheet: a "Patented
adaptive deconvolution control method with cross-coupling compensation", a "Drive update gain"
"Optimally selected by the system using a patented frequency dependent algorithm or user specified
from 0.05 to 1.0", an "Impedance update" after every iteration, and a "Singularity threshold" above
which the matrix "is considered to be singular and pseudo-inversion is used". It identifies with
"Reference waveform or random waveform" and asks for "one Control channel for each desired Drive
channel"; its companion sheet lists rectangular control for sine and random but not for waveform
replication (Spectral Dynamics 2007a, 2007b). A 2019 white paper describes "the TWR drive-tuning
process, which iteratively modifies the time waveform of the voltage signals until the target
responses are replicated at the control sensors" (Siemens 2019). A road-simulation brochure lists an
"Engineering rank inverse" among its model diagnostics (MTS, RPC Pro brochure). A 2018 set of webinar slides states that "In FDR mode only one channel can be used for
control" (Vibration Research 2018).

In the documents read as text, two makers state a gain range and one a threshold for its inverse, and none
states the update formula. The pages of Data Physics, HBK, Instron and m+p international's
multi-axis product could be read only through a summary or not at all. The open-source controller
described in the random survey (Cross 2026c) was read for its transient mode only: its manual
describes a control law supplied by the user, with a worked example that pre-multiplies the desired
spectra by the pseudo-inverse of the transfer function matrix on each frequency line, and lists the
last drive and response signals among a law's inputs "which can be used for error-based control"
(Rattlesnake user guide, chapter 13).

## 10. Structures That Change With Level

Every method above holds a model measured before the test, usually at a low level. A structure with
bolted joints or other nonlinear parts responds differently at full level, and @eq-phase-limit says
what that does to an iteration whose model's phase is wrong by 90 degrees or more. Cryer and
co-authors' iteration was, as Johansson describes it, the remedy for "modeling errors and
nonlinearities"; Lachenmayr (1992) and Wang and co-authors (2019) describe it as a Newton step with a
Jacobian measured once. Smolders (2007) writes that "It has been observed however that for highly
nonlinear systems convergence of this linear iterative procedure can be slow"; on a
quarter-car test setup his nonlinear, model-based alternative "only needs 4 iterations and a total of
5 experiments to obtain a relative RMS tracking error of 1.76%", where "The LILC procedure requires 11
iterations and a total of 24 experiments to obtain a relative tracking error of 5.60%". Eksteen's
remark that a small gain restores convergence "at the expense of a slower rate" is, on Section 4.2, a
remedy for size and not for phase.

The tests read on systems with a known nonlinearity are on hydraulic test machines and a shaking
table: Smolders's hydraulic quarter car, De Cuyper and co-authors' suspension with a nonlinear damper, iterated with a hand-chosen
schedule of gains (Section 3.2), and Xun and co-authors' single-axis table carrying a nonlinear
damper (Section 7). Xun and co-authors also give the one criterion found for keeping a re-identified
model: they identify again on each frame and keep the new estimate when coherence and power indices
say it is better, on one axis. Reichel and Meywerk (2023) found that the noise-based identification
signal "turns out to be a significant parameter" for their one-pass replication, and Fisher identified
at full test level (Section 8). Method 527.2 says of the two assumptions under its transfer-function
analysis, a linear and time-invariant excitation system and references from a kinematically
consistent body: "Clearly, neither assumption holds for the majority of laboratory vibration tests,
even in the SESA case" (Annex B 3.3.2).

In the sources found, no test of the iteration with several shakers on a structure measured to change
with level was reported.

## 11. Patents

Nine patents found in the searches were read on their public pages, claim 1 included, and the
description of US 6,285,972 for its account of the iteration (Section 3.2); they are listed in the
references. This survey says nothing about their scope, validity or status. The 2007 data sheet of
Section 9 calls its control method and its gain rule patented; the searches did not establish which
patents it means.

## 12. Where the Published Work Stops

Each statement is worded to the searches and reading behind this survey (Section 13). "Not found"
means not found in those searches; it does not mean the work does not exist.

What is published, and how far it goes:

1. **The iteration with a test.** Printed with a test on a two-actuator hydraulic suspension test
   machine (De Cuyper and co-authors 2002), and described with tests on a six-actuator hydraulic table
   (Lachenmayr 1992); apart from item 2, the open multi-shaker papers solve once through the inverse.
2. **Correction during the play.** Printed and tested on four electrodynamic shakers, square, each
   beside its gauge on a part treated as rigid (Gao and co-authors 2023), and frame by frame on a
   single-axis table (Xun and co-authors 2025).
3. **Convergence.** Norm conditions in the waveform sources, one with the pseudo-inverse for any
   numbers of inputs and outputs (Johansson 2012); the long-run condition for the lifted system and,
   for one input, the 90-degree phase limit in iterative learning control (Rogers and co-authors 2024;
   Owens, Hätönen and Daley 2006; Harte 2007). Section 4.2 restates the limit direction by direction
   for several shakers and compares what a model error leaves on a tall system with the least-squares
   residual; no waveform replication source read does either.
4. **Tolerances.** Method 527.2 applies the single-axis measures per channel, adds global errors and
   leaves the tolerance to the test plan.

What was not found:

5. **Many responses on one flexible structure with bounded drives.** No treatment of waveform
   replication with hard bounds on the drives of many control responses on a flexible structure, of
   drives that work against each other, or of the part of a reference the drives cannot reach. The
   nearest are the input bounds of three iterative learning control sources, on one-input or
   numerical examples (Section 5.4).
6. **Regularizing the iteration between plays.** No source regularizes the frequency-domain iteration
   between plays with several shakers; the regularized solves found are single solves, and the regularized
   updates of iterative learning control are shown on one-input or numerical examples (Section 5.1).
7. **Structures that change with level.** No test of the iteration with several shakers on a structure
   measured to change with level. The nearest tests are on hydraulic test machines and a shaking table
   with a nonlinear damper, and the one criterion found for keeping a re-identified model is for one axis
   (Section 10).
8. **Band, weighting and regularization choices for the iteration.** Practice sets them, by
   Johansson's account; for the single solve one paper gives a rule for the regularization weight,
   but no comparison of these choices, or rule for them, was found for the iteration between plays
   (Section 5.2).

## 13. Limits of This Survey

The searches were made in November 2026 over open sources: general web search, Crossref, OpenAlex,
Unpaywall, Semantic Scholar (partly, where it did not refuse), Zenodo, figshare, OSTI, NASA's technical
reports server, Google Patents, university repositories (among them Virginia Tech, Pretoria, Chalmers,
TU Delft, KU Leuven, Glasgow, Bath and White Rose, which holds Sheffield's theses and reports),
earthquake engineering conference archives, an open-access journal's archive, and the Internet
Archive for one openly licensed paper. No subscription index (such as Scopus, Web of Science,
Compendex, or the full-text search of SAE, IEEE or the Institution of Mechanical Engineers) was
searched, and no paper was bought. Some publisher and repository pages refused automated reading and
were not read by any other route. Sources named in the text but not read are marked as such where
they are named.

The sources whose content would matter most and could not be had are Cryer, Nawrocki and Lund's 1976
paper, Kao and Chang's 1972 paper, Dodds's 1977 publications, Fisher's 1973 and 1977 Shock and
Vibration Bulletin papers, De Cuyper's thesis and his group's later papers, Plummer's 2007 review of
control for structural testing, Hay and Roberts on iterative control in automotive testing, the
road-simulation papers with more sensors than actuators that Johansson cites, the appended papers of
Johansson's thesis, and the papers by controller makers' authors on multi-shaker waveform replication.
Several open-access papers could not be fetched by the automated reading used here. Several
controller makers' pages could not be read. MIL-STD-810H was read in Methods 525.2 and 527.2 only.

The reading record behind this survey lists 78 published works other than patents and makers' documents
(an entry that names several works is counted once, at the level of its most-read work). Of these, 10
(13 percent) were read in full, 38 (49 percent) in part, 11 (14 percent) at abstract only and 17 (22
percent) at record only, and 2 (3 percent) were not found. Nine patents were read at claim 1, and the
makers' documents of Section 9 were read as the text each maker publishes.

This survey describes published work. It does not present, rank or score any control law of its own;
the laws developed for Hertzforge are the subject of separate articles.

## How This Was Made

AI tools were used in this work, under Kevin Cross's direction. The searches, the reading of the
sources, the search for free copies and the checking of each record were done with Claude Code, an AI
coding assistant, running Anthropic's Claude Sonnet models. The drafting, the first independent
review, the revisions, the reading of the sources added in revision, the derivation and its
arithmetic and the figure code were done with Claude Code running Anthropic's Claude Opus models, and
a second independent check of the revision was also made with Claude Code. The author is responsible
for every word, number and line of code.

## Acknowledgments

This survey rests on the published work of others, credited by name: the theses of Anders Johansson
(Chalmers University of Technology), Bharath Balasubramanya (Virginia Polytechnic Institute and State
University), Johannes Eksteen (University of Pretoria), K. Smolders (KU Leuven), Colin Dodds
(University of Glasgow) and Thomas Harte (University of Sheffield); the road-simulation and suspension
work of Cryer, Nawrocki and Lund and of De Cuyper and co-authors; the table and transient work of
Lachenmayr at IABG, Fisher at Lawrence Livermore Laboratory, Rader and Berry at Martin Marietta for
NASA, Plummer, Gizatullin and Edge, Fitz-Coy and co-authors, Nakata, and Phillips and Spencer; the
replication, regularization and table studies of Schultz, Carter, Coletti, Davis, Avitabile, Maji,
Rohe, Smallwood, Gregory, Soine and their co-authors, published as Sandia National Laboratories reports
and credited to Sandia National Laboratories, and Sandia's open-source controller Rattlesnake,
described from its user guide only; the iterative learning control work of Rogers, Chu, Moore, Oomen
and Tan, of Owens, Hätönen and Daley, of Longman, of Volckaert, Diehl and Swevers, and of Wang and
co-authors; and the in-play and replication work of Gao and co-authors, Xun and co-authors, and
Reichel and Meywerk. MIL-STD-810H Methods 525.2 and 527.2 are the work of their committees.

## References

Access is noted for each source: "read in full", "read in part" (with what was read), "abstract
only", "record only" (the bibliographic record, with any reference list it carries), or "not
obtained" (cited as another source describes it).

- Balasubramanya, B. (2024). A novel Adaptive Filtering approach to Drive File Identification for
  Service Environment Replication. PhD dissertation, Virginia Polytechnic Institute and State
  University. Read in part (Chapter 1, Sections 2.2 to 2.4, the multi-channel case of Chapter 6 and
  Section 7.3.4).
- Balasubramanya, Southward (2024). Pulse Train Fx-LMS Algorithm for Drive File Identification.
  Machines 12(5), 286. DOI 10.3390/machines12050286. Read in full, from the Virginia Tech repository
  copy.
- Coletti, Carter, Schultz (2025a). FRF Error Mitigation Methods for time Waveform Replication.
  Proceedings of the 43rd IMAC, Topics in Modal Analysis & Parameter Identification II, Volume 10,
  River Publishers, 71-80. DOI 10.13052/97887-438-0155-9_9. SAND2025-00265C, OSTI 3019027. Read in
  full.
- Coletti, Davis, Schultz (2025b). Automated shaker placement and regularized input estimation for
  MIMO testing. Journal of Structural Dynamics 3. DOI 10.25518/2684-6500.273. SAND2025-15461J, OSTI
  3019016. Read in part, as the manuscript for review.
- Cross (2026a). Shock Testing With Several Shakers: A Survey of Published Methods and Measurements.
  Hertzforge Journal 1, 2026-002, version 1. DOI 10.5281/zenodo.24252817.
- Cross (2026b). Multi-Shaker Sine Control: What Is Published, and Where It Stops. Hertzforge Journal
  1, 2026-003, version 2. DOI 10.5281/zenodo.24254728.
- Cross (2026c). Multi-Shaker Random Vibration Control: What Is Published, and Where It Stops.
  Hertzforge Journal 1, 2026-005, version 1. DOI 10.5281/zenodo.24254415.
- Cross, Zwink (2026). What Is a Good Multi-Shaker Test? A Proposed Practice for Judging MIMO
  Vibration and Shock Tests on Flexible Articles. Hertzforge Journal 1, 2026-001, version 2.
  DOI 10.5281/zenodo.24252422.
- Crystal Instruments (2021). MIMO Vibration Control System brochure, dated 03/2021. Maker's public
  document, read November 2026 (MIMO time waveform replication section).
- Cryer, Nawrocki, Lund (1976). A Road Simulation System for Heavy Duty Vehicles. SAE Technical Paper
  760361. DOI 10.4271/760361. Abstract only; its content is described as Johansson (2012) and
  Balasubramanya (2024) describe it.
- Daley, Owens, Hätönen (2007). Application of optimal iterative learning control to the dynamic
  testing of mechanical structures. Proceedings of the Institution of Mechanical Engineers, Part I,
  221(2), 211-222. DOI 10.1243/09596518JSCE325. Abstract only.
- De Cuyper, Vaes, Dehandschutter, Swevers, Verhaegen, Sas (2002). Experimental H-infinity control to
  improve an industrial off-line tracking control scheme on an automotive suspension test rig. IEEE
  International Symposium on Computer Aided Control System Design, Glasgow, 63-68. DOI
  10.1109/cacsd.2002.1036930. Read in full, from the copy in Zenodo record 1265377; equations and
  counts read on the page images.
- Dodds, C. J. (1972). The response of vehicle components to random road surface undulations. PhD
  thesis, University of Glasgow. Read in part (abstract, contents, conclusions and the opening of
  Chapter 5), from the Glasgow theses repository.
- Eksteen, J. J. A. (2014). Advances in Iterative Learning Control with Application to Structural
  Dynamic Response Reconstruction. PhD thesis, University of Pretoria. Read in part (Section 3.3 and
  the overview).
- Fisher, D. K. (1977). Computer-controlled multiple-actuator shaker offers versatile test
  capabilities. Lawrence Livermore Laboratory report UCID-17347. DOI 10.2172/7328357. Read in part
  (pages 1 to 9).
- Fitz-Coy, Nagabhushan, Hale (2010). Benefits and Challenges of Over-Actuated Excitation Systems.
  Shock and Vibration 17(3), 285-303. DOI 10.1155/2010/435740. Read in part (Sections 1, 3, 5 and 7),
  from an Internet Archive copy of the openly licensed publisher file.
- Gao, Ziegler, Hartlieb, Heinemann, Eberhard (2023). Reproduction of transport-induced vibration of
  paintings based on a multi-channel FxLMS controller. Acta Mechanica 234(11), 5369-5384. DOI
  10.1007/s00707-023-03655-7. Read in part (Sections 1 to 5).
- Gizatullin, Edge (2007). Adaptive control for a multi-axis hydraulic test rig. Proceedings of the
  Institution of Mechanical Engineers, Part I, 221(2), 183-198. DOI 10.1243/09596518JSCE314. Read in
  part (Sections 1 to 5), from the University of Bath repository copy.
- Harte, T. J. (2007). Discrete-time model-based Iterative Learning Control: stability, monotonicity
  and robustness. PhD thesis, University of Sheffield. White Rose eTheses Online 3624. Read in part
  (Chapter 5, Remarks 5.1 to 5.5, and Section 8.7).
- Harte, Hätönen, Owens (2005). Discrete-time inverse model-based iterative learning control:
  stability, monotonicity and robustness. International Journal of Control 78(8), 577-586. DOI
  10.1080/00207170500111606. Record only; its result is described as Owens, Hätönen and Daley (2006)
  and Harte (2007) set it out.
- Hay, Roberts (2007). Iterative control in automotive testing. Proceedings of the Institution of
  Mechanical Engineers, Part I, 221(2), 223-233. DOI 10.1243/09596518JSCE306. Abstract only; also
  cited by Johansson (2012).
- Johansson, A. T. (2012). Dynamic response reconstruction using passive components. PhD thesis,
  Chalmers University of Technology. ISBN 978-91-7385-681-2. Read in part (Section 3 in full; the
  appended papers were not obtained).
- Kao, Chang (1972). Control of Electro-Hydraulic Shaker by Digital Iteration Techniques. SAE
  Technical Paper 720823. DOI 10.4271/720823. Abstract only.
- Lachenmayr, G. (1992). Multi-axis transient vibration testing of space objects: Test philosophy,
  test facility, and control strategy. In The Seventeenth Space Simulation Conference, NASA Goddard
  Space Flight Center. NASA Technical Reports Server 19930006409. Read in part (abstract,
  introduction, Sections 3 and 4, references).
- Longman, R. W. (2003). On the interaction between theory, experiments, and simulation in developing
  practical learning control algorithms. International Journal of Applied Mathematics and Computer
  Science 13(1), 101-111. Read in part (the sections on learning transients and robustness, pages 106
  and 107).
- m+p international (2025). VibControl Time Domain Replication / Road Load Simulation brochure,
  80959/02-25. Maker's public document, read November 2026.
- Maji, A. (2020). MIMO Input Derivations, Optimizing Input Force Against Output Accuracy. In Residual
  Stress, Thermomechanics & Infrared Imaging and Inverse Problems, Volume 6, Society for Experimental
  Mechanics, 147-151. DOI 10.1007/978-3-030-30098-2_22. SAND2019-2053C, OSTI 1602629. Read in full.
- MTS (undated). RPC Pro Software brochure 100-053-990c. Maker's public document, read November 2026.
- Nakata, N. (2012). High-Fidelity Model-Based Acceleration Control of Shake Tables. World Conference
  on Earthquake Engineering, paper 1564 (the edition is taken from the archive's address). Read in
  part (introduction).
- Owens, Hätönen, Daley (2006). Robust Gradient-based Discrete-time Iterative Learning Control
  Algorithms. ACSE Research Report 916, University of Sheffield. White Rose Research Online 74687.
  Read in part (abstract and introduction).
- Phillips, B. M., Spencer, B. F. (2012). Real-Time Hybrid Simulation of Complex Structures using
  Multi-Actuator Control. World Conference on Earthquake Engineering, paper 4216 (the edition is taken
  from the archive's address). Read in part.
- Plummer, A. R. (2007). Control techniques for structural testing: a review. Proceedings of the
  Institution of Mechanical Engineers, Part I, 221(2), 139-169. DOI 10.1243/09596518JSCE295. Abstract
  only, with its reference list, from Crossref.
- Plummer, A. R. (2016). Model-based motion control for multi-axis servohydraulic shaking tables.
  Control Engineering Practice 53, 109-122. DOI 10.1016/j.conengprac.2016.05.004. Read in part
  (abstract and introduction), from the University of Bath repository copy of the peer-reviewed
  version.
- Rader, Berry (1979). Experimental Investigation of Launch Vehicle Transient Input Simulation in
  Payload Tests. NASA Contractor Report CR-145349 (Martin Marietta MCR-78-555). NASA Technical Reports
  Server 19790004899. Read in full.
- Reichel, Meywerk (2023). A MIMO system for the replication of accelerations excited in a vehicle by
  single obstacle crossings at comfort-relevant excitation points in a comfort simulator. Journal of
  Vibroengineering 25(3), 548-566. DOI 10.21595/jve.2022.22930. Read in part (abstract and Sections
  2, 4, 7 and 8).
- Rogers, Chu, Moore, Oomen, Tan (2024). Iterative Learning Control: Algorithms, Applications and
  Future Research Directions. 2024 IEEE 63rd Conference on Decision and Control, 2252-2268.
  DOI 10.1109/CDC56724.2024.10886288. Read in part.
- Rattlesnake user guide. Rattlesnake Vibration Controller user guide, chapter 13, "Multiple
  Input/Multiple Output Transient Control". Sandia National Laboratories, published online
  documentation at sandialabs.github.io/rattlesnake-vibration-controller, read November 2026, prose
  only (authors not recorded).
- Schultz (2019a). A Demonstration of Force Estimation and Regularization Methods for Multi-Shaker
  Testing. IMAC XXXVII, 229-243. DOI 10.1007/978-3-030-12676-6_21. SAND2018-10773C, OSTI 1568956.
  Read in full.
- Schultz (2019b). Explorations in Multiple-Input Shaker Shock Testing. SAND2019-13075C, proposed for
  the Shock and Vibration Symposium, 2019. OSTI 1643016. Read in full.
- Schultz, Avitabile (2020). Shape-constrained Input Estimation for Efficient Multi-shaker Vibration
  Testing. Experimental Techniques 44(4), 409-423. DOI 10.1007/s40799-020-00361-0. Read in part, as
  the accepted manuscript, OSTI 1617298.
- Schultz, Carter (2023). A MIMO Time Waveform Replication Control Implementation. Conference
  Proceedings of the Society for Experimental Mechanics Series (IMAC), 131-140. DOI
  10.1007/978-3-031-34930-0_13. Read in full as the report SAND2022-13874C, OSTI 2005419.
- Schultz, Rohe (2025). Understanding 6-DOF Test Methods and Their Impacts on Results.
  SAND2025-12387C, OSTI 17086461. Read in part.
- Shen, Lv, Ye, Cong, Han (2011). Implementation of electrohydraulic shaking table controllers with a
  combined adaptive inverse control and minimal control synthesis algorithm. IET Control Theory and
  Applications 5(13), 1471-1483. DOI 10.1049/iet-cta.2010.0198. Not obtained; described as Johansson
  (2012) describes it (he prints the year as 2010).
- Siemens (2019). Advantages of MIMO control strategies. White paper 76740-C5. Maker's public
  document, read November 2026 (the time waveform replication pages).
- Smallwood, Gregory (2008). Evaluation of a Six-DOF Electrodynamic Shaker System. Slides,
  SAND2008-6946C, 79th Shock and Vibration Symposium. OSTI 1272172. Read in full.
- Smolders, K. (2007). Tracking control of continuous-time nonlinear systems: a model-based iterative
  learning approach. PhD thesis, KU Leuven. Read in part (Section 4.2.2, the introduction and the
  results of Section 6).
- Soine, Stevens, Schultz, Arnold, Carter, Cross, Melendez, Settecerri, Sanchez, Saavedra (2025).
  Development of Combined Vibration and Shock Testing for Component Flight Environments. Slides,
  SAND2025-11399C, OSTI 3740879, DOI 10.2172/3740879. Read in part.
- Spectral Dynamics (2007a). Multiple-Exciter Waveform Replication, Technical Specifications
  2580-9423 (MRep0507). Maker's public data sheet, read November 2026.
- Spectral Dynamics (2007b). Multiple-Exciter Advanced Features (MAdvanced0507). Maker's public data
  sheet, read in part November 2026.
- US 5,299,459 (1994). Adaptive control method for multiexciter sine tests. Marcos A. Underwood.
  Claim 1 read on the public patent page.
- US 5,517,426 (1996). Apparatus and method for adaptive closed loop control of shock testing system.
  Marcos A. Underwood. Claim 1 read on the public patent page.
- US 5,610,330 (1997). Effective road profile control method for a spindle-coupled road simulator.
  Ford Motor Co. Claim 1 read on the public patent page.
- US 5,623,402 (1997). Multi-channel inverse control using adaptive finite impulse response filters.
  Schenck Pegasus Corp. Claim 1 read on the public patent page.
- US 6,285,972 B1 (2001). Generating a nonlinear model and generating drive signals for simulation
  testing using the same. MTS Systems Corp. Description and claim 1 read on the public patent page.
- US 7,031,949 (2006). Method and apparatus for generating input signals in a physical system. MTS
  Systems Corp. Claim 1 read on the public patent page.
- US 8,281,659 (2012). Methods and apparatus for vibration testing using multiple sine sweep
  excitation. ATA Engineering Inc. Claim 1 read on the public patent page.
- US 11,644,387 (2023). Method for dynamic load simulation by means of parallel kinematics.
  University of Paderborn and ZF Friedrichshafen AG. Claim 1 read on the public patent page.
- US 11,703,415 (2023). High intensity vibration testing using an empirically modified reference
  specification and method thereof. Marcos Underwood. Claim 1 read on the public patent page.
- US Department of Defense (2022). MIL-STD-810H with Change 1, Environmental Engineering
  Considerations and Laboratory Tests. Method 525.2, Time Waveform Replication; Method 527.2,
  Multi-Exciter Test. Read in part.
- Vibration Research (2018). Field Data Replication webinar slides. Maker's public document, read
  November 2026.
- Volckaert, Diehl, Swevers (2011). Iterative learning control for nonlinear systems with input
  constraints and discontinuously changing dynamics. Proceedings of the 2011 American Control
  Conference, 3035-3040. DOI 10.1109/ACC.2011.5991346. Read in part (Sections I to III).
- Volckaert, Swevers, Diehl (2010). A Two Step Optimization Based Iterative Learning Control
  Algorithm. ASME Dynamic Systems and Control Conference, 579-581. DOI 10.1115/dscc2010-4063. Read in
  full, from the KU Leuven repository copy.
- Wang, Cong, Yang, Xu, Han (2019). Modified Quasi-Newton Optimization Algorithm-Based Iterative
  Learning Control for Multi-Axial Road Durability Test Rig. IEEE Access 7, 31286-31296. DOI
  10.1109/ACCESS.2019.2897711. Read in part (Sections I to V).
- Xun, Zhou, Wang, Zhang, Wang, Song, Wagg, Zou (2025). Shaking Table Real-Time Iterative Control
  Using Online System Matrix Correction. Structural Control and Health Monitoring 2025, 1174744. DOI
  10.1155/stc/1174744. Read in part (Sections 1, 2, 4 and 6), from the White Rose repository copy.
- Zhang, Feng, Hao, Hu, Liang (2023). Experiment Research on Complex Optimization Algorithm-Based
  Adaptive Iterative Learning Control for Electro-Hydraulic Shaking Tables. Electronics 12(8), 1797.
  DOI 10.3390/electronics12081797. Abstract only.
