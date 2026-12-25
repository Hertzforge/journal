---
# Filled in by the editors at publication.
id: "2026-025"
version: 1
date: "2026-12-24"
doi: "10.5281/zenodo.25618630"
doi_latest: "10.5281/zenodo.25618629"
note: First published.

# Filled in by the authors.
title: "Deriving a Vibration or Shock Test Specification From Data: What Is Published, and Where It Stops"
type: Survey
evidence: published sources
evidence_note: "Published papers, reports, theses, standards, handbooks and vendors' public pages, each read to the extent stated in its reference. The few numbers of its own are arithmetic, marked as the article's own; no new experiments or test simulations."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: []
implemented_in: ""
benchmarks: ""
contents: true
abstract: >
  A test engineer is often handed field records, a prediction or an old level and asked for a
  vibration or shock specification. This survey covers the published ways of getting from one to the
  other, for one shaker and for several: what the main families of standards ask for, how a field
  record is checked, how several records become one level, how a level is smoothed and given margin
  and duration, how fatigue damage is used to combine events and shorten a test, and how shock,
  tones, recorded waveforms and tests with several shakers are handled. It also describes what the
  public documents of commercial and free software offer. The ground is well covered for one axis of
  random vibration. It is thin where coherence and phase between control points have to be combined
  over several records, where a shock specification for several shakers has to state timing, and
  where a damaged record has to be judged fit for use. Each source is described only as far as it
  was read.
---

## Summary

This survey covers how a vibration or shock test specification is derived from data: field and
flight records, predictions, laboratory tests and levels inherited from standards. It follows the
work in order, from checking a record, through statistics, margins and fatigue damage, to shock,
tones, recorded waveforms and tests with several shakers. It then looks at what software offers and
lists the questions for which no published answer was found. A source is described only as far as it
was read.

**What a test engineer can take from it:**

- **A specification is a chain of choices.** The grouping of records, the spectrum, the bound, the
  smoothing and the margin each change the answer. Two experienced engineers smoothing the same data
  can end in different places (Section 4.3).
- **Check the record first.** The fullest free guide is a 1994 handbook. A clipped signal cannot be
  repaired, and corrected shock data are described by the authors of the repair as credible and not
  necessarily correct (Section 3).
- **Few records make confidence expensive.** With three samples and a spread of 3 dB, the common
  P95/50 limit is 5.8 dB above the mean, and P99/90 is 22.0 dB above it. A P95/50 limit from three
  samples is exceeded by 11.8 percent of single future flights on average, not 5 percent (Section
  4.4).
- **Check which edition and which margin.** NASA's acceptance level moved by 3 dB between editions,
  and margin should not be added to a level that already contains it (Sections 4.4 and 6.2).
- **Damage methods allow events to be added and tests to be shortened.** The answer depends on an
  assumed fatigue exponent, and the documents give different values. Several cap the increase in
  stress at about 2 (Sections 7.4 and 7.5).
- **A shock response spectrum does not fix the shock.** Three pulses that matched one spectrum had
  energies from 45 to 353 g²s. The effective duration has to travel with the spectrum (Sections 8.4
  and 8.5).
- **With several shakers, the relation between controls is part of the specification.** MIL-STD-810H
  Method 527.2, Annex E, is the one worked procedure found in a standard. Published evidence on
  whether to reproduce the field's coherence and phase points both ways (Sections 11.2 and 11.5).

**Where the published work stops:**

- No statistical limit on coherence or phase across flights or units was found, and no envelope of a
  whole spectral density matrix with a stated coverage (Section 13.1).
- No method was found that adds up damage over events for several shakers driving a flexible test
  article (Section 7.8).
- Apart from replaying a record, no shock specification for several shakers was found that sets
  timing between control points from field data. The same holds for the phases of a several-shaker
  sine test (Sections 8.7 and 11.9).
- Apart from one thesis on shock records cut short, no published limit was found on how much of a
  record may be missing, and no rule was found for choosing the part of a long record to replay
  (Sections 3.4 and 10.2).

"Not found" means not found in the searches recorded, which Section 14 lists. The few numbers of
this article's own are arithmetic, marked where they appear.

## 1. What a Test Specification Is, and Where It Comes From

A vibration or shock test specification is an instruction to a laboratory. It says what motion to
apply to a test article, in which directions, for how long, where the motion is measured, and how
closely the machine must follow it. It is not a record of the field. MIL-STD-810H says that its
methods "replicate the effects of environments on materiel, rather than trying to reproduce the
environments themselves" [MIL810H, Foreword 1].

### 1.1 What a Specification Contains

Annex F of Method 514.8 in MIL-STD-810H lists the contents of what it calls a laboratory vibration
test schedule: "a broadband spectra (or profile), sine or narrowband information (if used), test run
time, control accelerometer locations, control methods and tolerances, and any test specific
information required" [MIL810H, Method 514.8, Annex F, p. 514.8F-2]. The broadband part is usually
an **acceleration spectral density (ASD)**, also called a power spectral density (PSD), which states
how the mean-square acceleration is spread over frequency. The sine and narrowband parts carry
tones, such as those from a rotor or a gear mesh.

A shock test is stated differently because the event is short. Method 516.8 covers shocks with
content up to 10,000 Hz and a duration of not more than 1.0 s [MIL810H, Method 516.8, 1.2]. Its
default inputs are drops, simple pulses and shock response spectra [MIL810H, Method 516.8,
2.3.1.2.1]. A **shock response spectrum (SRS)** gives the peak response of a set of simple
oscillators, each tuned to a different frequency, to the same shock. Section 7.1 describes the
oscillators and Section 8 covers its use.

A third form is the recorded waveform itself. Method 525.2 covers the replication of "measured or
analytically specified time trace(s)" on a single exciter in a single axis [MIL810H, Method 525.2,
1.1]. When several exciters run together, the specification becomes a set of waveforms or a spectral
density matrix, which holds the spectrum at each control point and the relation between each pair of
points [MIL810H, Method 527.2].

### 1.2 The Kinds of Source

The French defense standard NORMDEF 0101 offers a useful sorting. It asks, for each situation in the
life of the equipment, whether the real environment is accessible, can be estimated, or is unknown.
It is accessible when measurements from the same or close conditions exist or can be made. It can be
estimated when real data and models can be combined. When it is unknown, default severities are
used, taken from similar situations or from standards [NORMDEF0101, p. 12]. This survey uses four
kinds of source, splitting out laboratory measurements because they lose different things.

**Field and flight records** are measurements made on the equipment, or on similar equipment, in
service. MIL-STD-810H prefers them. Test levels and durations should come "from data that occur on
identical or appropriately similar materiel that is situated on platforms under similar natural
environmental conditions" [MIL810H, Part One, p. One-20].

**Predictions** come from analysis, or from scaling the data of an earlier vehicle to a new one.
NASA-HDBK-7005 reviews both for launch vehicles and spacecraft [NASA7005, sec. 5.2]. Annex F of
Method 514.8 allows predicted data in a schedule "provided the model fidelity is understood and has
been properly verified and validated" [MIL810H, Method 514.8, Annex F].

**Laboratory tests** can be a source as well as a destination. In an acoustic test, a vehicle or a
section of it is exposed to a sound field, and the vibration measured at the equipment mounts is
used to set the equipment level [NASA7005, 5.2.5.2, p. 110].

**Inherited or default levels** are taken from a standard or from an earlier program. NORMDEF 0101
separates the two. A default severity comes from a standard, a collection of norms, or a company's
own experience with a type of equipment. A "refuge" severity comes from tests run in an earlier
program that has finished its development, and it is not tied to the life it is supposed to
represent [NORMDEF0101, p. 15, translated and paraphrased].

@tbl-sources compares the four.

| Source | What It Gives | What It Loses |
|---|---|---|
| Field or flight records | The real motion, at the points and in the conditions measured | Conditions and points not measured; often arrives too late for design |
| Predictions | A level before hardware exists | Unit-to-unit and flight-to-flight spread; accuracy at high frequency |
| Laboratory tests | Response of real hardware under a known input | Errors in the applied field; also arrives late |
| Inherited or default levels | A level at once, with no data | The link to the life of this equipment; often the record of how it was made |

: Four kinds of source, summarized from the documents cited in this section. {#tbl-sources}

### 1.3 What Field and Flight Records Lose

A record holds only what was measured. Method 514.8 lists the reasons that measured data fall short:
"Due to limitations in numbers of transducers, accessibility of measurement points, linearity of
data at extreme conditions, and other causes, measurements do not include all extreme conditions."
It adds two test limitations, "single axis versus multi-axis, and practical fixtures versus platform
support", and asks for margin to cover them [MIL810H, Method 514.8, 2.1 b, p. 514.8-5].

Records also tend to arrive late. NASA-HDBK-7005 says that flight measurements are useful for
checking and updating predictions "but obviously come too late for the formulation of the original
design and test criteria for the vehicle" [NASA7005, 5.2.5.1, p. 110]. The NATO validation procedure
in AECTP-200 says that measured data "are only usually available at a later stage in the materiel
development programme where they are used primarily to confirm the adequacy of test specifications"
[AECTP200, Leaflet 2410, 4.1, p. 531]. MIL-STD-810H likewise says that data from the same equipment
on the same platform are "often unattainable early in the development of new materiel" [MIL810H,
Part One, Annex A, Task 403.2.1].

The next loss is in the reduction. A long life is too long to replay, so records are combined and
shortened. Annex F of Method 514.8 says that the most accurate test would apply every measured event
uncompressed, which is "generally not feasible" [MIL810H, Method 514.8, Annex F]. Combining spectra
has a cost that the same method states: it "can result in the inability to relate a failure
mechanism to a discrete vibration environment", and it "could result in the loss of vehicle
anti-resonances which may be necessary for laboratory replication" [MIL810H, Method 514.8, 2.2.1, p.
514.8-6]. An anti-resonance is a frequency at which the structure moves very little. An envelope
drawn over many records fills it in, because the test level then lies far above the valleys of the
field spectra [Scharton1997, pp. 3-2 to 3-3].

### 1.4 What Predictions Lose

A prediction is available early, which is its main advantage. NASA-HDBK-7005 gives its limits by
method. Scaling from an earlier vehicle is accurate only when the structures are similar and the
flight event is the same [NASA7005, p. 109]. Finite element models become less accurate above
roughly the 50th mode [NASA7005, sec. 5.2].

Predictions also describe a typical case. The handbook says that they "do not reflect the potential
flight-to-flight variations", and that it is "necessary to add a factor to the predicted vibration
levels to arrive at a 'maximum expected environment'" [NASA7005, sec. 6, p. 129]. The maximum
expected environment is the level that service is not expected to exceed, at a stated probability.
Section 4 covers how that factor is chosen.

### 1.5 What Laboratory Measurements Lose

A laboratory measurement on real hardware includes an effect that many predictions miss: the
equipment's own mass changes the motion of the structure that carries it. NASA-HDBK-7005 credits
acoustic tests with capturing this mass loading. It limits the result by "errors in the spectrum and
spatial correlation characteristics of the acoustic test levels", meaning that the sound field in
the chamber differs from the one in flight. It also notes that these tests generally come too late
for the first design criteria [NASA7005, 5.2.5.2, p. 110].

### 1.6 What Inherited and Default Levels Lose

A default level gives an answer with no measurement. What it loses is its connection to the
equipment, and in some cases its own history. MIL-STD-810H is open about this in several places.

- The default curves of Method 514.8 are "generally developed as a composite of multiple locations
  acquired from multiple vehicles of a similar construct" [MIL810H, Method 514.8, opening note].
  They are "based on envelopes of wide ranges of cases and are conservative for any one case", and
  the method recommends no further margin on them [MIL810H, Method 514.8, 2.1 c].
- The common carrier truck schedule records its test load, its exaggeration factor and its method of
  combining spectra as "Unknown" [MIL810H, Method 514.8, Annex C, p. 514.8C-3]. An **exaggeration
  factor** is the increase in level used to shorten a test.
- The shock defaults of Method 516.8 "may have originated from field measurement data on some
  generic materiel in a particular configuration that were summarized and documented at one time,
  but this documentation no longer exists" [MIL810H, Method 516.8, 2.3.1.2.1, pp. 516.8-7 to
  516.8-8].
- The minimum integrity levels are "not based on application environments", and "much of the
  original documentation leading to the MIT levels was not carefully preserved" [MIL810H, Method
  514.8, Annex E, 2.1.1]. (MIT is minimum integrity test.)

NORMDEF 0101 accepts default values at the start of a project and asks that they be replaced with
tailored values as soon as possible [NORMDEF0101, p. 9]. It strongly discourages overuse of default
or refuge severities, because they can lead to equipment that is under-designed or over-designed
[NORMDEF0101, p. 15, paraphrased]. MIL-STD-810H takes the same position on its own values, which
"should be supplanted by more up-to-date field/fleet or program-specific information when available"
[MIL810H, Foreword 3].

Claiming that new equipment is similar to equipment already qualified is another form of
inheritance. Section 5.1 covers it.

### 1.7 What Every Source Loses on the Way

Some losses come from the test and apply whatever the source. A tutorial by Cap states the main one:
"Shaker tests (especially single axis setups) rarely can replicate the true field environment owing
to differences in boundary conditions and in how the inputs are applied" [Cap2019, PDF p. 13].
Boundary conditions are the way the test article is held. A shaker fixture is usually much stiffer
than the structure that carries the equipment in service [Scharton1997, pp. 2-1 and 3-1]. Method
527.2 says that field boundary and impedance conditions are "very difficult and often cost
prohibitive to replicate" [MIL810H, Method 527.2, 1.3].

The shape of the specification is a second loss. Test laboratories prefer spectra made of a few
straight-line segments [Cap2019, PDF p. 15]. Cap warns that a generic straight-line specification
"tends to produce overly conservative responses because straight line specifications tend to over
excite the fixed base resonant frequencies in the system" [Cap2019, PDF p. 13].

These losses do not all act in one direction. Enveloping and straight-line smoothing usually raise
the test level [Scharton1997, p. 3-2; AECTP200, Annex B, B4, p. 549], while missed conditions and
unmeasured points can leave it low [MIL810H, Method 514.8, 2.1 b]. MIL-STD-810H cautions that users
"should not assume that a system or component that passes laboratory tests of this Standard also
would pass field/fleet verification trials" [MIL810H, Foreword 3].

## 2. The Bodies of Practice

An engineer who looks for guidance on deriving a test level will meet several families of documents.
They overlap, cite one another in places, and use different words for similar steps. They differ
most in three things: where they start, how they set margin, and what they offer when there is no
data. This section describes each family in general terms. The statistics, the damage methods,
shock, and tests with several shakers have their own sections.

### 2.1 MIL-STD-810H

MIL-STD-810H is the United States military standard for environmental testing. Its first principle
is tailoring: fitting the design and test limits "to the conditions that the specific materiel will
experience throughout its service life" [MIL810H, Foreword 1]. The methods "are not to be called out
in blanket fashion, nor applied as unalterable routines" [MIL810H, Foreword 3]. Part One sets out
the management tasks that support this. One is the life cycle environmental profile, a description
of what the equipment meets from release to the end of its life. The profile describes the
environments and "does not specify design or test requirements" [MIL810H, Part One, 4.2.2.3.1]. The
standard does not cover space beyond the Earth's atmosphere [MIL810H, Part One, 1.3].

Four of its laboratory methods matter most here.

**Method 514.8, Vibration,** sorts the life of the equipment into 25 categories, from manufacture to
operation on many kinds of platform [MIL810H, Method 514.8, Table 514.8-I, p. 514.8-3]. Annexes B
through E give default curves for them. Annex F describes how to build a schedule from measured
data. It says that there is no single "best method" for the task, and that its guidance is
"currently limited to single mechanical degree-of-freedom scenarios", which means motion in one
direction at a time [MIL810H, Method 514.8, Annex F]. The defaults were not all made in the same
way: one schedule rests on a statistical limit and another on an envelope (Sections 4.3 and 4.4).

**Method 516.8, Shock,** has eight procedures. It states that tailoring from field measurement "is
superior to any of the test procedures within this Method, and should be the first laboratory test
option" [MIL810H, Method 516.8, 2.3.1.2.1, p. 516.8-8]. Without such data, it allows a spectrum from
scaled measurements of a similar environment, from structural analysis, or from both [MIL810H,
Method 516.8, 2.3.2.2, p. 516.8-11]. Pyroshock, ballistic shock and gunfire have their own methods
[MIL810H, Method 516.8, 1.2].

**Method 525.2, Time Waveform Replication,** reproduces a measured or calculated time history on one
exciter in one axis. It says that the approach "strongly reflects the concept of 'test tailoring'"
[MIL810H, Method 525.2, 1.2, p. 525.2-1]. It leaves the choice and scaling of the waveform to
others: the method "becomes merely a tool for replicating what is generated without regard for the
assumptions behind the specification" [MIL810H, Method 525.2, sec. 1].

**Method 527.2, Multi-Exciter Testing,** covers tests with more than one exciter, controlled either
to waveforms or to a spectral density matrix. It describes itself as an "early version" meant "to
introduce the basic definitions and structure" [MIL810H, Method 527.2, introduction]. Its Annex E
sets out steps for developing a schedule for several exciters, and it is the one worked procedure of
this kind found in a standard in the searches recorded for this survey. That it exists is useful,
because it gives the field a common starting point. It is also thin. It offers two ways of averaging
the matrices and does not settle all the questions that follow, such as what happens to the relation
between points when a level is raised [MIL810H, Method 527.2, Annex E]. Section 11 takes these up.

### 2.2 Space and Launch Vehicle Documents

The space documents start from a different problem. A level often has to be set from "as little as
1, 2, or 3 flights of data" [Yunis2005, p. 1], "most NASA spacecraft are one of a kind" [NASA7008,
4.1.3, p. 22], and fixing a major fault after launch is impossible or limited in scope [Mehta2022].
They usually express a test as a stated margin above a statistical estimate of the worst flight.

**NASA-HDBK-7005** (2001) is a handbook. It does not set requirements. Its purpose is to "summarize
and assess" the dynamic environments, the ways of predicting them, the criteria with their margins,
and the test equipment [NASA7005, 1.1]. It was written for spacecraft, and it remains a broad public
review of how a predicted or measured level becomes a criterion. It is candid about engineering
judgment, for example in smoothing a spectrum by hand (Section 4.3).

**NASA-STD-7001** is the matching standard for payload vibroacoustic testing, which covers vibration
caused by sound and by the vehicle at launch. The 1996 edition was written to resolve "the long
standing divergence of practices within the Agency" [NASA7001-1996, Foreword]. It ties test levels
to the maximum expected flight level, the level expected not to be exceeded on 95 percent of
flights, estimated with 50 percent confidence. Its acceptance level changed between editions
(Section 4.4). Revision A, in 2011, also allows a lower random vibration level where repeated testing risks
fatigue damage [NASA7001A, 4.2.2.2]. Revision B followed in 2017 [NASA7001B], and Revision C, dated
14 July 2026, is the active one [NASA7001C]. All apply to payload hardware, and Revision C excludes
launch vehicles and payload programs approved before its date [NASA7001C].

**MIL-STD-1540 and SMC-S-016** come from United States military space programs. MIL-STD-1540C (1994)
set ground test requirements for launch vehicles, upper stages and space vehicles, and for their
subsystems and units [MIL1540C]. SMC-S-016 superseded it [SMC-S-016]. The 2014 edition is a
"compliance document for the establishment of baseline test requirements" [SMC-S-016, 1.2]. It
expects tailoring but sets the opposite default from MIL-STD-810H: "If the baseline requirements in
this standard are not tailored by the contract, they stand as written" [SMC-S-016, 1.4]. Its
baseline puts qualification 6 dB above acceptance, and Section 6.2 gives the reasons it states for
that figure.

NASA centers and disciplines add their own documents. GSFC-STD-7000B gives guidelines built around
"a single protoflight payload for both qualification testing and space flight", where one unit
serves both purposes, and it provides generalized levels for use when the mission is not yet known
[GSFC7000B]. NASA-STD-7003A covers pyroshock, the shock from explosive devices
[NASA7003A]. NASA-HDBK-7008 remarks that "a diversity
of testing cultures and approaches exists in NASA and industry" [NASA7008, 1.3].

### 2.3 The Mission Synthesis Tradition

The third family began in France and spread through NATO. Its basic idea is to compare environments
by their effect on a simple model of the equipment and not by the shape of their spectra. The model
is a set of single oscillators, one at each frequency. For each environment, two quantities are
calculated: the largest response, and the fatigue damage. A test is then chosen that produces at
least the same response and damage as the whole life, in less time. Section 7 covers the calculation
and its assumptions.

NORMDEF 0101 gives an account of the origin. It dates the damage method to work at a French nuclear
research center in the 1970s [NORMDEF0101, p. 22]. Until the early 1980s, it says, specifications
were taken from standards whose default tests strongly enveloped real values. When measured data
were used, the common method was to envelope the power spectra. NORMDEF 0101 criticizes this as very
sensitive to how the spectra are simplified and as blind to differences in duration. It credits GAM
EG-13 in France and MIL-STD-810D in the United States with changing the philosophy, in the years
1980 to 1986, toward required use of measurements [NORMDEF0101, pp. 111-112]. GAM EG-13 itself was
not obtained, and it is described here only through later documents.

NORMDEF 0101 organizes the work in four steps [NORMDEF0101, p. 11, translated]:

1. List the situations in the life of the equipment.
2. Find the real environment data for each situation.
3. Derive a retained environment, by multiplying the mean by a guarantee coefficient that covers
   scatter in both the environment and the strength of the equipment.
4. Write the test program, multiplying the retained environment by a test factor that covers the
   small number of units tested.

It also contrasts its aim with that of civil standards such as those of the IEC, which seek
standardized severities [NORMDEF0101, p. 10]. An earlier guide, CIN-EG01 (1999), describes the same
tailoring approach and contains no requirements [CINEG01].

The NATO documents carry the approach into allied use. Leaflet 2410 of AECTP-200 Edition 3 (2006) is
a procedure for deriving test severities from measured data. It aims for severities that "will not
generate an undertest or a significant overtest" [AECTP200, Leaflet 2410, 1.2, p. 529]. It accepts
two ways of combining environments, the envelope and equivalent damage [AECTP200, Leaflet 2410,
4.4.2, p. 533]. It also states a limit of the damage spectra, which "only address potential failure
modes associated with 'limit' loads ... and 'classic' fatigue failure modes" [AECTP200, Leaflet
2410, 3.5, p. 531]. This material later moved to AECTP-240, whose current edition was not obtained.
Annex E of Method 527.2 cites the 2009 edition of AECTP-240, Leaflet 2410 [MIL810H, Method 527.2,
Annex E], so the NATO and United States documents meet at that point.

AECTP-600 addresses a neighboring problem: equipment already qualified whose life is to be extended
or whose role is to change [AECTP600]. It observes that most such equipment "was qualified to
standardised test criteria in earlier issues of national standards" [AECTP600, 3.1, p. 2]. Leaflet
601 covers working back from an old test to the life it could represent. Leaflet 606 defines the
guarantee coefficient and the test factor [AECTP600, Leaflet 606, pp. D-49 to D-56].

The usual textbook reference is Lalanne, whose series of five volumes one paper calls the "most
extensive book on vibration fatigue" [Jang2020]. It ends with *Specification Development*
[Lalanne2009]. The volumes were not read for this survey. Lalanne's public web page gives the same
four-step method and describes the values in older standards as generally very severe [LalanneWeb].
A short paper by Halfpenny, from a software vendor, presents the method in English and says that it
is "based on the French military standard GAM EG-13 [1] and NATO AECTP 200 [2]" [Halfpenny].

### 2.4 Commercial and Transport Standards

Commercial standards mostly specify how to run a test and leave the level to someone else, or give
levels by class of use. Most are sold, and for several only previews or catalog pages were read
here.

IEC 60068-2-64 covers broadband random vibration. In the preview of edition 2.1 that was read, "The
writer of the relevant specification is expected to select the testing procedure and the values of
severity appropriate to the specimen and its use" [IEC60068-2-64]. ISO 16750-3 covers electrical and
electronic equipment on road vehicles. The 2012 edition says that it gives tests "recommended for the
specific mounting location on/in the vehicle", and says of its values that "they do not replace a car
measurement!" [ISO16750-3-2012]. The 2023 edition lists an informative annex on developing test
profiles, which was not read [ISO16750-3].

In civil aviation, the FAA's circular AC 21-16G "strongly encourages the use of RTCA/DO-160G for new
articles", although an applicant may choose another standard [AC21-16G]. DO-160G is sold and was not
read.

For packaged goods, ASTM D4728 says that "Random vibration tests should be based on representative
field data" [ASTM-D4728]. ASTM D4169 provides a uniform sequence of the hazards met in distribution,
with recommended levels based on "available information on the shipping and handling environment,
and current industry/government practice and experience" [ASTM-D4169].

Some requirements are fixed. MIL-STD-167-1A, for equipment on naval ships, sets sine tests from 4 to
33 Hz with tabled amplitudes. It warns that magnitudes measured in ship trials "should not be
compared with the magnitudes shown in Table I because ship vibration trials are conducted in quiet
water" [MIL167-1A, 6.4]. The United States rule for hazardous materials packaging prescribes a
one-hour bounce test at one inch double amplitude [CFR178.608].

### 2.5 How the Approaches Compare

@tbl-practice summarizes the four families.

| Body of Practice | Where It Starts | Margin | Without Data |
|---|---|---|---|
| MIL-STD-810H | Life cycle profile and measured data | Margin on measured data; none added to defaults | Default curves by category |
| Space and launch documents | Predicted or measured flight level at a stated probability | Fixed steps in decibels above that level | Prediction, plus minimum workmanship levels |
| Mission synthesis (French and NATO) | Life situations and measured data for each | Guarantee coefficient and test factor | Default severities, to be replaced |
| Commercial and transport standards | Class of use, mounting place or shipping route | Left to the user, or built into the level | Tabled levels, or none |

: The bodies of practice compared: where each starts, how it sets margin, and what it offers without data. Summarized from the documents cited in this section. {#tbl-practice}

The first three families agree that measured data are preferred and that default levels are a
stopgap. They differ in how they turn data into a level. MIL-STD-810H allows several methods and
says that there is no best one. The space documents work from a probability and a fixed margin.
Mission synthesis works from equal damage. The choice affects the result (Section 4.6 gives an
example).

## 3. Reading a Field Record Before Trusting It

### 3.1 Who Sets Out the Checks

**Data validation** is the set of checks made on a measured record before anything is calculated
from it for use. The fullest free account is a 1994 handbook written for aerospace flight and ground
tests, IES Recommended Practice 012.1 [Himelblau1994]. Its publisher lists a 2006 edition that
supersedes it and is sold, not free [IEST-RD012.2]; what follows describes the 1994 text. NASA's
handbook on dynamic environmental criteria has no chapter on validation or editing and lists the
1994 handbook among its references [NASA7005]. The abstract of a 2010 journal paper, writing about
pyrotechnic shock testing, says that "methods for effective data validation are not in general use"
[Wright2010].

The handbook's order of work (handbook section 4.1 and Figure 4.1) is to match the events in the
record to the test log, look at the time histories, look at the probability density and a narrowband
spectrum, correct what can be corrected, and then test for trends [Himelblau1994]. The **probability
density** shows how often each signal value occurs, and several faults leave a mark on it (handbook
section 4.5.1). Clipping puts peaks on the tails, spikes stretch the tails, and a loss of signal
puts a sharp peak at the mean: "Even a single, short duration drop-out will usually cause a
discernible peak in the probability density at the zero value" [Himelblau1994].

The starting position is strict. The handbook gives the conventional view that measurements with
anomalies that cannot be confidently corrected "should be rejected and not used for any engineering
purpose", then allows that cost often demands "a more tolerant approach" (p. 165). It also warns
that "it is important that the editing operations not add subjective information to the raw data"
(p. 189) [Himelblau1994].

MIL-STD-810H gives shorter guidance in several places. The annex on developing vibration schedules
for ground vehicles asks for visual inspection and for amplitude distributions, and names outliers
and shifts in a transducer's bias level as anomalies to look for (Method 514.8, Annex F, Appendix A,
pp. 514.8F-A2 and A3) [MIL810H, Method 514.8].

### 3.2 Noise, Spikes and Clipping

**Noise floor.** The handbook's best check is a quiet record taken before or after the event with
"exactly the same instrumentation gain settings" (p. 172). A random measurement is rejected if no
part of its spectrum exceeds the background by at least 10 dB, unless it is corrected. The
correction subtracts the noise spectrum from the measured one, and only at frequencies where the
measurement is at least 3 dB above the noise (handbook section 4.6.1) [Himelblau1994].

**Spikes** are false values lasting a sample or a few samples, from a loose connector, a telemetry
fault or the digitizer. They appear in a spectrum as added broadband noise. The handbook suggests
comparing all channels for simultaneous spikes, and treating values beyond four standard deviations
in wideband random data as suspect, with a wider limit for long records and for structures that
stiffen under load (handbook section 4.3.3) [Himelblau1994]. The allowance for long records matters.
In Gaussian data the chance of a value beyond four standard deviations is 0.00633 percent, so a
record of 100 s at 10,000 samples/s, which is 1,000,000 values, holds about 63 of them with nothing
wrong (this article's arithmetic). The repair is to replace the bad samples by interpolation. It is
"imperative that all removed data values are replaced by interpolated values", so that the time base
is kept (handbook section 4.6.2) [Himelblau1994].

**Clipping** is the flattening of peaks when a signal passes the range of the instruments. The
handbook suspects it in a transient whose peak reaches 95 percent of the instrument range. It
recommends rejecting periodic and transient signals on any evidence of clipping, and random signals
if the clipping falls within 1.5 standard deviations of the mean (handbook section 4.3.1). It rules
out repair: "No effort should ever be made to introduce nonlinear corrections to signals that have
been clipped". Low-pass filtering after the clipping hides the flat tops [Himelblau1994].
MIL-STD-810H says of pyroshock that "In general, there is no data
recovery from a clipped signal" (p. 517.3-26) [MIL810H, Method 517.3].

**Overload without flat tops.** An overloaded amplifier or sensor may instead jump to an offset and
recover slowly, so a record can be saturated and show no clipping [Himelblau1994]. Section 3.5
returns to this fault, which matters most in shock.

### 3.3 Drift and Offsets

**Drift** is a slow false change in the signal. Where nothing below 10/T Hz is of interest, T being
the record length in seconds, the handbook removes it with a high-pass filter whose cut-off is no
lower than 10/T. Down to 1/T it fits and subtracts a polynomial of order three or less. With slow
signals from sensors that read down to 0 Hz, true motion and drift may be impossible to separate
(handbook sections 4.3.5 and 4.6.3) [Himelblau1994].

Shock is the exception. The handbook says trend removal "should never be applied to pyroshock data
in an effort to remove a zero-shift from the signal", because the shift is evidence of a fault
[Himelblau1994]. MIL-STD-810H warns that a high-pass filter or other correction "increases the risk
of distorting the measured shock environment" (p. 516.8-21) [MIL810H, Method 516.8].

### 3.4 Lost Samples and Gaps

**Finding the gaps.** A **drop-out** is an interval in which the signal is lost. The handbook names
sensors coming loose, saturation, and telemetry lost to antenna shielding, range or reentry plasma
as causes (handbook section 4.3.6) [Himelblau1994]. Digital recording formats carry an aid. Chapter
11 of the IRIG 106 telemetry standard gives each channel a packet sequence number and has flags for
data overflow and clock error [IRIG106-11]. The space packet protocol requires a packet count that
"shall be continuous (modulo-16384)" [CCSDS133]. A break in either count shows loss that the
waveform may not.

**What the guidance says to do.** For periodic and stationary random data, the handbook deletes the
lost intervals and then avoids any Fourier transform "over any time segment of the edited signal
that includes a discontinuity due to the editing" (handbook section 4.6.4) [Himelblau1994].
MIL-STD-810H reaches the same result without cutting the record: bad blocks "should not be deleted
from the time data, but simply excluded during ASD calculation". It recommends at least 32 valid
blocks (p. 514.8F-D3) [MIL810H, Method 514.8].

The two differ on what overlapping blocks buys back. MIL-STD-810H says that below 32 blocks, 50
percent overlap "can be used to effectively double the number of blocks available" [MIL810H, Method
514.8]. The handbook counts independent averages as (1 - P) times the number of blocks, P being the
overlap (equation 5.17), so 32 blocks at 50 percent overlap count as 16. It gives the random error
as one over the square root of that count, and credits overlap mainly with recovering what tapering
the blocks loses (pp. 222-224) [Himelblau1994]. By that rule the error is 1/√32 = 18 percent for 32
separate blocks and 1/√16 = 25 percent for 32 overlapped ones (this article's arithmetic).

**Effect on spectra.** If lost samples are set to zero, the expected spectrum is the true one
smeared by the spectrum of the loss pattern. Independent losses add a flat floor, and block losses
add side lobes [Sujbert2015]. Keeping only complete blocks avoids this but uses up data quickly when
losses are scattered. With 0.1 percent of samples lost at random, the share of complete blocks is
0.999^1024 = 36 percent for 1,024 samples and 0.999^4096 = 1.7 percent for 4,096 (this article's
arithmetic, in line with the paper's figures) [Sujbert2015].

Filling is not neutral either. Holding the last good value "yields biased estimates for both cases,
individual outliers as well as longer data gaps", though interpolation may suffice where gaps are
rare and short [Damaschke2024]. The Lomb-Scargle method, often suggested for uneven data, is also
biased when samples are missing [Chavanne2026]. Averaging only the products of valid sample pairs
removes the bias, but it can return negative spectral values, and it assumes a stationary signal and
losses that do not depend on the signal [Damaschke2024]. A field record that drops out when the
vibration is most severe breaks that last assumption.

The share missing does not settle the matter by itself. In a simulated satellite accelerometer
record with 2 percent missing, periodic gaps gave false peaks in the Lomb-Scargle spectrum, and
short random gaps raised its noise level "by almost two orders of magnitude" [Baghi2016].

**Effect on coherence.** **Coherence** measures, from 0 to 1, how far two channels are linearly
related at each frequency. In a simulated truss with wireless sensors, random loss of 0.5 percent of
samples lowered coherence everywhere except at the resonances, about as much as 5 to 10 percent
measurement noise did. The effect on the spectra was of a similar size: the peaks were hardly
touched and the small values between them were blurred. Of the spectra, the authors say that
"further investigation is necessary for quantitative judgment" [Nagayama2006]. A method that
estimates coherence directly from gapped series followed the gap-free answer with 25 percent of
samples missing and began to break down at 45 percent. Where two channels lose different samples,
"coherence may be underestimated" [Haley2021].

**Effect on shock spectra.** A 2023 study put drop-outs into three shock signals. The error was
largest for long drop-outs and for those near the peak, joining the ends together had no clear
benefit over zeros, and linear interpolation helped only for a smooth signal and a gap shorter than
half a period of the dominant frequency. Its advice is to reject the data and repeat the test, and
it states that "There are no guidelines for what qualifies a dropout to be 'short enough' or 'far
enough' from the time of the peak acceleration" [Patterson2023]. A 2016 master's thesis covers
shock records cut short by telemetry loss and gives two limits. Its abstract calls a record that
drops out before 20 percent of its action time "practically unusable". Its conclusion says that a
record that drops out before 40 percent "should be discarded", and that at least 6 dB should be added
to the spectrum to account for the error (Chapter 5) [Stebbins2016]. The action time runs from the
start of the shock until it has decayed to one third of its peak.

**What was not found.** Apart from the limits in that thesis, which concern shock records cut short,
the searches recorded for this survey found no published limit on gap length or missing share for
data that will become a test specification. They found no study of how gap
treatment changes kurtosis or a fatigue damage spectrum (both are defined in Section 7), and none
comparing all the treatments above on random vibration. The nearest work follows missing data
through to the spread of the spectral moments (sums of the spectrum weighted by powers of
frequency) used in reliability estimates [Zhang2017], or shows
that counting fatigue cycles in separate pieces of an unbroken strain record can lose damage
[Marsh2016].

### 3.5 Shock Records: Validity and Salvage

**The velocity check.** Shock guidance agrees on one test: integrate the acceleration and see
whether the velocity is physically possible. MIL-STD-810H calls the velocity history "The best
indicator of pyroshock accelerometer data quality" (p. 517.3A-1) [MIL810H, Method 517.3]. The
handbook calls a record invalid if the mean of the velocity exceeds the peak-to-peak range of its
fluctuating part, or if the final velocity differs from the structure's true velocity change by more
than 2:1 (section A.3.5) [Himelblau1994].

**The spectrum check.** A second test computes the SRS from positive and negative peaks separately
and expects them to be similar. The handbook and NASA-STD-7003A both use it [Himelblau1994;
NASA7003A]. No tolerance in dB for "similar" was found in the searches recorded. MIL-STD-810H shows
flawed data that pass it, and says such problems "cannot be detected by examination of the
acceleration time history and the SRS alone" (Method 517.3, Annex A) [MIL810H, Method 517.3].

**Salvage.** A **zero shift** is a false step in the baseline after a severe shock. Two papers by
the same authors describe repairs. The first uses high-pass filtering or subtracts an exponential
shape [SmallwoodCap1997], and the second subtracts a slow correction built from wavelets (short
wave-like shapes) [SmallwoodCap1998]. Both put rejection first. The results are "credible, not
necessarily correct", and "None of the methods will recover information lost due to overloads or
non-linearities of the data system" [SmallwoodCap1997]. The size of the correction relative to the
original is one sign of whether to believe it. In one example it reached about half the peak, and
the second paper includes corrections "which should probably not be used" [SmallwoodCap1998].

MIL-STD-810H tells the user to "discard the invalid measured response time history" (Method 516.8,
pp. 516.8-22 and 23) [MIL810H, Method 516.8], yet its pyroshock annex shows a wavelet correction of
about 4 percent of the amplitude and expresses confidence in the result (Method 517.3, Annex A)
[MIL810H, Method 517.3]. The papers also set a rule for records: "The original data set must always
be preserved", and corrected data are never banked without a reference to the original and an
explanation of the method [SmallwoodCap1997].

### 3.6 Steady Level Against Transient Content

**Stationary** means that the statistics of a signal, such as its overall level, do not change with
time. An averaged spectrum describes such a signal well and describes others poorly. NATO's guidance
on helicopter data gives the reason: the 4 s block needed for 0.25 Hz resolution is "sufficiently
long for the maximum levels to be averaged down", so maneuvers are kept as acceleration histories
(Annex B 247/1) [AECTP200].

**The reverse arrangements test** is the handbook's check for a trend (handbook section 4.8)
[Himelblau1994]. The record is cut into q equal segments and a value such as the rms is found for
each. A reverse arrangement is a pair in which the earlier value is the larger. With no trend, about
q(q - 1)/4 are expected; far fewer means a rising level, and far more a falling one. The handbook's
settings are:

- **Segments.** Never fewer than 10, and preferably 20 or more. It uses 1 s segments for records of
  20 s to 100 s, and 100 segments for longer ones.
- **Significance level**, the chance of a false alarm. 10 percent below 20 segments, 5 percent from
  20 to 40, and 2 percent above 40.
- **Example.** With 20 segments at 5 percent, a count above 64 and up to 125 is accepted. A count of
  62 was rejected for a record whose rms rose about 15 percent in 20 s.

The level is tightened with more segments because the test then "will detect minor time variations
in the parameter value that may not be of physical significance" (p. 197). It is strongest on a
steady trend and "may be ineffective in detecting certain types of cyclical trends". A shift in
frequency at constant rms is missed unless the test is run band by band [Himelblau1994].

**Transient or merely varying.** A transient has a clear beginning and end; a nonstationary signal
goes on while its level changes. For test requirements, the handbook ties the choice to the test
article's response. If the level changes slowly enough for the response to develop fully at each
instant, the signal can be treated as slowly varying random vibration; if not, it is a transient.
For a 50 Hz resonance with a damping ratio of 0.025, the dividing time is about 0.2 s (handbook
section 5.3.1.4) [Himelblau1994]. MIL-STD-810H asks that a record be "segmented into portions that
might be considered stationary, short transient (or shock) and long transient" (p. 525.2-13)
[MIL810H, Method 525.2], and suggests time waveform replication, a test that replays the record
itself, for data that are strongly nonstationary or non-Gaussian (p. 514.8F-D3) [MIL810H, Method
514.8].

### 3.7 Timing Between Channels

Timing matters once channels are used together, as in the cross-spectra behind a test with several
shakers. A fixed offset between channels, such as one from a multiplexed digitizer, gives a phase
error proportional to frequency and can be corrected. Two digitizers on separate clocks cannot be
treated so. The handbook says "no type of dual channel analysis should ever be attempted on two
digital time histories produced by two independent ADCs" (analog-to-digital converters), since even
a shared input shows "a coherence that diminishes with increasing frequency" (handbook section
3.7.5) [Himelblau1994]. MIL-STD-810H recommends a synchronous sample-and-hold converter for tests
with several exciters (p. 527.2-10) [MIL810H, Method 527.2].

The phase error in degrees is 360 times the frequency times the time offset. A published example
gives 0.36° at 100 Hz for 10 µs, and clock drift of about 50 µs per second between wireless sensors
[Nagayama2009]. At 2,000 Hz, an offset of one sample at 10,000 samples/s gives 360 × 2,000 × 0.0001
= 72° (this article's arithmetic).

### 3.8 What Must Be Recorded With the Data

MIL-STD-810H sets minimum standards "before considering field data suitable for use as criterion
values in laboratory test procedures" (Part One, Annex A, Task 403, p. A-15). They are a description
of the equipment and its platform, the measurement locations, the ambient and operating conditions,
and the type and calibration status of the recording and analysis equipment [MIL810H].

The ground-vehicle annex adds sensor axes, mounting, courses and speeds, serial numbers, software,
sampling rates and filter settings. It singles out one item: "The analysis filter bandwidth is
particularly important and must be recorded" (pp. 514.8F-A2 and A3) [MIL810H, Method 514.8]. NATO's
guidance likewise ties a quoted severity to its resolution bandwidth [AECTP200]. None of the
passages read asks for the missing share, the positions of gaps or the fill method to be recorded.
The nearest is the rule in the salvage papers that a corrected record travel with its original and
an account of the correction [SmallwoodCap1997].

### 3.9 Where the Guidance Stops

@tbl-validation lists, for each problem, what is published and what is left open.

| Problem | Published Treatment | Where It Stops |
|---|---|---|
| Noise, spikes, clipping | Numerical limits in the 1994 handbook | Newer edition is not free |
| Lost samples | Leave out affected blocks; bias studied for several fills | No limit on gap length or share for a specification, except in one thesis on shock records cut short |
| Damaged shock records | Reject first; published corrections | Acceptance is left to judgment |
| Changing level | Reverse arrangements test | Weak on cyclical change |
| Channel timing | One clock; correct fixed offsets | No timing tolerance in the passages read; not searched for |

: Problems in field records and where the published guidance stops. {#tbl-validation}

## 4. From Records to a Level

A set of records becomes a level in three choices: which records are grouped, how each record is
turned into a spectrum, and what upper bound is drawn over the group. This section takes them in
that order. The spectra are acceleration spectral densities (ASD) for vibration and shock response
spectra (SRS) for shock, both introduced in Section 1. The bounds are computed one frequency band at
a time and in the same way for both. Methods that work from fatigue damage are in Section 7, and
shock detail is in Section 8.

### 4.1 Events and Zones

An **event** is one part of the service life with its own source of excitation, such as liftoff, a
road segment or a flight condition. A **zone** is a region of the structure whose responses are
similar enough to share one specification. NASA-HDBK-7005 [NASA7005] asks that the responses within
a zone be reasonably homogeneous, that one zone include all the attachment points of at least one
item of equipment and preferably of several, and that the number of zones be kept small (section 6
of the handbook, pp. 129-130). A zone need not be one continuous region: similar frames in different
places can form one [NASA7005]. Frames and skin panels should be separate zones, because light skin
panels generally respond more strongly than the much heavier frames [NASA7005].

Statistical tests for whether two groups of spectra are equivalent exist, but "the zoning operation
is usually accomplished based upon engineering judgment, experience, and/or a cursory evaluation of
predicted spectra" [NASA7005, p. 130]. The statistics that follow assume that the measured points
were chosen at random from the zone, which the handbook says is usually not feasible; its fallback
is to check that the available points are typical of the zone [NASA7005].

Records from different conditions can sometimes be brought to a common condition before they are
grouped. Cap, C'de Baca and Skousen [Cap2014] had 6 to 10 test conditions from each of 4 to 8
flights of externally carried stores, fitted overall rms acceleration against dynamic pressure, and
scaled every record to the maximum dynamic pressure. The example ensemble has 26 spectra. The
authors removed spectra, or narrow bands of spectra, that did not fit the group, and most of what
they removed was low. They consider the process plausible when there are at least 10 to 15 test
points for the same phase of flight [Cap2014].

### 4.2 Maximax Spectra and Analysis Resolution

A flight or road record is seldom stationary (Section 3.6). The usual answer is the **maximax
spectrum**: compute spectra over successive short segments, then keep the largest value in each
frequency band, whatever the time at which it occurred [NASA7005, section 2.2.7, p. 12]. The result
need not be the spectrum of any instant of the record.

The segment length and the frequency resolution both change the answer, and the documents fix them
differently:

- MIL-STD-1540C [MIL1540C] uses 1-second segments overlapped by at least 50 percent, allows longer
  segments only where they cause no significant smoothing, and calls for a resolution no wider than
  1/6 octave that need not be narrower than 5 Hz (3.3.5, p. 9).
- SMC-S-016 [SMC-S-016] keeps the 1-second segments, the 50 percent overlap and the 1/6-octave
  limit, over at least 20 to 2000 Hz (3.26 and 3.27, p. 10).
- NASA-STD-7001C [NASA7001C] sets the widest band for the enveloped level at 1/6 octave for random
  vibration and 1/3 octave for acoustics (4.5.3, p. 30).
- MIL-STD-810H [MIL810H, Method 514.8] states its resolution for the control and analysis of the
  test: a bandwidth of no more than 2.5 Hz at 25 Hz and below, and no more than 5 Hz above (4.2.2.1,
  p. 514.8-13).

A maximax spectrum is widely treated as conservative. Cap [Cap2008] tested that on one channel of
one flight, comparing the fatigue damage of the raw record with that of spectra built from 1-second
and 5-second segments. The 1-second spectrum was the more severe, at 1.20 against 0.93 g rms, but
"neither ASD was conservative for all frequencies" (summary slide). A deep notch between 300 and 400
Hz was left for further study. NASA-HDBK-7005 [NASA7005] gives a different caution: the maximax
process "does not address the nonstationarity of the data in terms that directly relate to
structural response" (5.1.6.3, p. 90). It offers an equivalent stationary spectrum derived from the
response of simple oscillators, a route taken up in Section 7.

Where only 1/3-octave levels are available, narrower peaks are hidden inside each band. On 413
measurements from externally carried stores, NASA-HDBK-7005 [NASA7005] reports that adding 3 dB to
the 1/3-octave level covers about 90 percent of the narrowband peaks, 4 dB about 95 percent, and 5
dB about 98 percent (6.2.1, p. 143).

### 4.3 The Envelope

The most common bound is the **envelope**, the largest value among the group's spectra in each band
[NASA7005, 6.1.1, p. 131]. It assumes nothing about how the data are distributed. The handbook lists
what it lacks: it gives no probability that another point or another flight will stay below it, it
depends on the frequency resolution, and once it is smoothed, "two experienced engineers using the
same data might arrive at substantially different smoothed limits" [NASA7005]. MIL-STD-810H agrees
that enveloping "does not provide consistent results among analysts" [MIL810H, Method 514.8, Annex
F, Appendix B, p. 514.8F-B4].

The envelope is still used in published schedules. The composite two-wheeled trailer schedule in
MIL-STD-810H [MIL810H, Method 514.8] was enveloped "because the number of samples was so low" (Annex
C). The common carrier schedule in the same annex records its method as unknown (Section 1.6).

### 4.4 Statistical Tolerance Limits

A **tolerance limit** replaces the largest observed value with a level tied to two stated numbers.
The **coverage** is the share of all values, seen and unseen, that should fall below the level. The
**confidence** is the probability that a limit computed from a sample of this size really reaches
that coverage. P95/50 means 95 percent coverage with 50 percent confidence, and P99/90 means 99
percent with 90 percent. The confidence figure describes the calculation repeated over many samples.
It is not the chance of getting through a flight without exceeding the level [Edwards2014].

**The normal tolerance limit.** The logarithm of the spectral value is taken in each band, the mean
and standard deviation of the logarithms are computed, and the limit is the mean plus k standard
deviations, converted back from the logarithm [NASA7005, 6.1.2, pp. 132-133]. The factor k depends
on the number of samples, the coverage and the confidence. For P95/50 it is 1.94 with 3 samples,
1.78 with 5, 1.70 with 10 and 1.64 with an unlimited number. For P99/90 it is 7.34, 4.67, 3.53 and
2.33 [NASA7005, Table 6.1, p. 133]. MIL-STD-810H [MIL810H, Method 514.8] prints the same values for
these cases (Table 514.8F-B.I, p. 514.8F-B6).

The cost of confidence shows most clearly in decibels. For a standard deviation of 3 dB estimated
from three samples, P95/50 is 1.94 × 3 = 5.8 dB above the mean and P99/90 is 7.34 × 3 = 22.0 dB
above it. With ten samples the same two limits are 5.1 and 10.6 dB above. (This article's
arithmetic, from the factors in NASA-HDBK-7005 [NASA7005].)

**Where each limit is called for.** P95/50 is the usual definition of the maximum expected
environment, the level from which test margins are measured:

- NASA-STD-7001C [NASA7001C] makes P95/50 the minimum statistical basis for the maximum expected
  flight level (4.5.2, p. 29), and NASA-STD-7003A [NASA7003A] uses it for pyroshock when a
  statistical analysis is made (4.2.2, p. 20).
- GSFC-STD-7000B [GSFC7000B] requires 95/50 for acoustics, random vibration and mechanical shock,
  but 97.72/50 for structural loads and sine vibration (Table 2.4-2, p. 2.4-3).
- NASA-HDBK-7005 [NASA7005] recommends 50 percent confidence for consistency with MIL-STD-1540C and
  NASA-STD-7001, unless there is a reason to be more conservative (p. 135). Its own 12-sample
  example shows what the choice is worth: at 95 percent coverage, a confidence of 95 percent gives a
  limit up to 7.8 dB above the limit at 50 percent.
- MIL-STD-810H [MIL810H, Method 514.8] built its composite wheeled vehicle schedules on 90 percent
  coverage with 50 percent confidence (Annex C, p. 514.8C-12).
- P99/90 is the extreme expected environment, the basis for qualification in MIL-STD-1540C
  [MIL1540C] (3.3.2, p. 8) and SMC-S-016 [SMC-S-016] (3.51, p. 14).

**Acceptance and the editions.** Section 6.2 defines the acceptance and qualification tests.
MIL-STD-1540C already paired the two limits in 1994: P99/90 for qualification and P95/50 for
acceptance [MIL1540C, 3.3.2, p. 8]. NASA's documents set acceptance differently, and the setting
changed between editions. Table 8.8 of NASA-HDBK-7005 [NASA7005] (p. 195) shows flight acceptance 3
dB below the maximum expected environment. That entry follows the 1996 edition of NASA-STD-7001,
which reads "Flight acceptance MEFL - 3 dB" [NASA7001-1996, 1.4, p. 2]. (MEFL is maximum expected
flight level.) The 2011 revision moved
acceptance to the maximum expected flight level itself [NASA7001A, 1.4], where Revisions B and C
keep it [NASA7001B; NASA7001C].

**What the limit does not say.** Edwards [Edwards2014] worked out how often a future flight exceeds
such a limit. A P95/50 limit computed from three samples is exceeded in 11.8 percent of single
future flights on average, not 5 percent, and is exceeded at least once in 20 flights with a
probability of 56.7 percent. The paper names an aerospace report and a NASA standard among the
documents it examines and shows that the report's statements about the chance of exceedance are
incorrect. Its proposed alternative for rare extreme loads is the **normal prediction limit**, which
bounds the next single observation. NASA-HDBK-7005 [NASA7005] describes that limit too, and notes
that it grows without bound as the number of future observations to be covered increases (6.1.5, pp.
139-140).

### 4.5 The Log-Normal Assumption and Its Tests

The normal tolerance limit rests on the logarithms of the spectral values being normally
distributed. NASA-HDBK-7005 [NASA7005] cites considerable empirical evidence for this where the
variation is from point to point in a structure (p. 132). NASA-STD-7003A [NASA7003A] says the same
of pyroshock as well as random vibration (Appendix B, p. 37). The assumption matters most in the
tail. The handbook warns that it may come into question at high coverage and confidence [NASA7005],
and both MIL-STD-810H appendices say the limit "should not be used for small N with values of β and
γ close to 1", where β is the coverage and γ the confidence [MIL810H, Method 514.8, p. 514.8F-B5;
MIL810H, Method 516.8, Annex C].

The documents ask for a check and leave the method open. GSFC-STD-7000B [GSFC7000B] says data used
with parametric methods "should be tested to show a satisfactory fit to the assumed underlying
distribution" (Table 2.4-2, note 1). MIL-STD-810H [MIL810H, Method 516.8] favors the normal
tolerance limit "if it can be established that the logarithm transform of the data set is
approximately normally distributed" (Annex C, 3.4). NASA-STD-7001C [NASA7001C] allows another
distribution if it can be shown to fit the data satisfactorily (C.1.1, p. 40). None of the three
passages names a test or a pass criterion. Cap, C'de Baca and Skousen [Cap2014] plotted the
cumulative distribution of the scaled rms values against a normal curve and accepted "some agreement
between the two" as a sign that the process was plausible.

### 4.6 Distribution-Free and Empirical Limits

**The distribution-free limit** is the unsmoothed envelope with a probability attached. For n
independent samples, the confidence that the largest covers a share β of the population is 1 - β^n
[NASA7005, 6.1.3, pp. 135-136]. With 12 spectra the envelope is a 95/46 limit. Once n is given,
coverage and confidence cannot be chosen separately. At least 14 samples are needed before an
envelope is a P95/50 limit (1 - 0.95^14 = 51 percent), and 230 before it is a P99/90 limit
(1 - 0.99^230 = 90 percent; this article's arithmetic). MIL-STD-810H cautions that the limit may
not be meaningful for small samples with coverage above 95 percent [MIL810H, Method 514.8, p.
514.8F-B7; Method 516.8, p. 516.8C-5].

**The empirical limit** divides each spectrum by the group mean in its band, pools the results from
all bands, finds the value that the chosen share falls below, and multiplies it back by the mean of
each band [NASA7005, 6.1.4, pp. 136-139]. It needs no assumed distribution, but it assumes that the
spread is the same in every band, applies only at 50 percent confidence, and suits samples larger
than 10 [NASA7005]. MIL-STD-810H [MIL810H, Method 514.8] sets the same floor of 10 (p. 514.8F-B8).

On its 12-spectrum example, NASA-HDBK-7005 [NASA7005] finds the normal limit somewhat above the
other two and attributes the difference to a slight inaccuracy in the log-normal assumption (6.1.6,
pp. 141-142). It recommends the normal limit at 50 percent confidence, with the empirical limit as a
substitute for more than 10 samples. MIL-STD-810H [MIL810H, Method 516.8] orders the choice
differently: a distribution-free limit when there are more than 7 samples, for coverage above 90
percent and confidence above 50 percent; otherwise the normal limit; and the empirical limit as
acceptable for more than 10 samples at 50 percent confidence (Annex C, 4.1, p. 516.8C-8).

### 4.7 When There Are Few Records

Most programs have few records, and the documents do not agree on what to do with them.

- **Compute the limit anyway.** NASA-HDBK-7005 [NASA7005] says a small sample gives a large limit,
  "Nevertheless, this is a statistically correct result, assuming a lognormal distribution applies"
  (6.1.6).
- **Assume the spread.** MIL-STD-1540C [MIL1540C] and SMC-S-016 [SMC-S-016] assume a log-normal
  flight-to-flight variation with a standard deviation of 3 dB unless another value can be
  justified. P95/50 is then 5 dB above the mean in the first and 4.9 dB in the second, and P99/90 is
  2.0 + 3.9/√N dB above P95/50 for N flights. A single flight is taken as the mean. NASA-STD-7001C
  [NASA7001C] permits the same assumption for fewer than three samples and adds 5 dB to the mean
  (4.5.2, pp. 29-30). The 1996 edition instead barred a statistical approach below three data points
  [NASA7001-1996, 4.4, p. 13].
- **Add a flat margin to the envelope.** For one or two shock records, MIL-STD-810H adds 3 or 6 dB
  to the enveloped SRS (Section 8.2). NATO's validation leaflet uses a multiplying factor instead:
  at least 1.2 on data expressed against time and at least 1.4 on an ASD for a single measurement,
  and between 1 and that factor for the envelope of two or more [AECTP200, Leaflet 2410/1, Annex D,
  p. 552].
- **Pool and scale.** Cap, C'de Baca and Skousen [Cap2014] took this route because a P99/90 limit
  from only 4 to 8 data points would be driven "to unacceptably high levels" (p. 2).

The assumed 3 dB comes from launch vehicles. NASA-HDBK-7005 [NASA7005] traces it to one point
measured on 24 static firings (motor firings with the vehicle held down) and over 40 flights of the Trident I missile, with a standard
deviation bounded by 3 dB (6.3, p. 145). Yunis [Yunis2005] compared five launch vehicles and found 3
dB a good choice when fewer than about 10 flights of a common configuration exist, while warning
that it is "not guaranteed to be accurate or conservative". For other environments it can fail.
Heitman [Heitman2020] drew small samples from 255 truck shocks whose spread was larger than 3 dB;
the assumed value gave the least scatter from sample to sample, but its P99/90 levels were biased
low and did not converge on the true value as samples were added. The normal limit at P99/90 was
biased high, as 90 percent confidence intends, with much more scatter at small samples
[Heitman2020].

### 4.8 Spatial Against Flight-to-Flight Variation

Two kinds of variation meet in one group of records. **Spatial variation** is the difference between
points in a zone on the same flight. **Flight-to-flight variation** is the difference at one point
from flight to flight. NASA-HDBK-7005 [NASA7005] gives a spatial standard deviation of 5.5 dB in its
own example, 5 to 6 dB in published data, and 6 dB as a reasonable upper bound (6.2.2, p. 144).
Flight-to-flight variation is bounded by the 3 dB above.

The two are combined before the limit is taken, not after. The standard deviations add as the root
of the sum of squares, √(6² + 3²) = 6.7 dB, and "In no case should a tolerance limit for
point-to-point variations within a zone be added directly to a tolerance limit for flight-to-flight
variations" [NASA7005, 6.3, p. 146]. MIL-STD-810H [MIL810H, Method 516.8] cites 5.8 dB for captive
carriage, from 3 dB flight to flight and 5 dB point to point, and says its uncertainty factors are
not to be placed on estimates that already account for uncertainty (Annex C, 4.2).

The count of spectra does not show which variation was sampled. Twelve points on one flight say
nothing about the next flight, and one point on twelve flights says nothing about the rest of the
zone. The handbook's 12 example spectra came from three flights, so they already hold some of both
[NASA7005, p. 146]. The 4.9 dB rule in SMC-S-016 [SMC-S-016] is defined on flight-to-flight
variation alone (3.51, p. 14).

NASA-HDBK-7005 [NASA7005] also shows that the choice of coverage could be made on cost, by weighing
the cost of a flight failure against that of a test failure. On its formula, 95 percent coverage
corresponds to a flight failure 19 times as costly as a test failure, and the handbook says the
method is rarely used (6.4, pp. 146-148).

## 5. Levels From Predictions and From Laboratory Tests

A specification is often needed before the structure exists or has flown. NASA-HDBK-7005 [NASA7005]
puts the difficulty plainly: vibration measured in flight, or in an acoustic test of the assembled
vehicle, usefully updates a prediction but generally comes too late for the original design and test
criteria (5.2.5, p. 110). NASA-STD-7001C [NASA7001C] accepts four sources for the maximum expected
environment: flight data scaled for differences in structure and acoustic environment, ground test
data scaled if necessary, analytical predictions, and a combination of analytical and empirical
methods (4.5.1, p. 29).

### 5.1 Scaling From a Similar Vehicle

**Extrapolation** starts from spectra measured on a reference vehicle and adjusts them for known
differences. NASA-HDBK-7005 [NASA7005] gives three rules for high-frequency vibration driven by
external pressure (5.2.4, pp. 107-108):

- the spectrum is multiplied by the ratio of the new to the reference pressure spectrum;
- it is multiplied by the square of the ratio of the reference to the new surface weight density,
  which is the weight per unit area including mounted equipment;
- on cylindrical vehicles, the frequency axis is multiplied by the ratio of the reference to the new
  diameter.

In the handbook's worked example, a level of 0.04 g²/Hz at 100 Hz on the reference vehicle becomes
0.051 g²/Hz at 125 Hz on the new one (p. 108).

The handbook calls the results "at least crude estimates" and limits them to locations where the two
designs are similar and to the same flight event on both vehicles [NASA7005]. A general curve, made
by collapsing data from many vehicles with the same rules, is easier to use and usually less
accurate than a well-chosen reference vehicle; the one it reproduces is drawn as a band 6 dB wide
(p. 109). Appendix C of NASA-STD-7001C [NASA7001C] adds a practical limit: a database of similar
structure is not always available (C.2).

**Barrett's method** is an early and fully worked form of the same idea. Barrett [Barrett1963]
divided rocket vehicle structure into eight categories and gave a reference spectrum for each from
Saturn I static firings: 2,708 vibration measurements at 200 locations, of which about 1,075 were
used for the references. Structure driven by acoustic pressure is scaled by pressure, skin thickness
and skin density. Structure driven by engine vibration is scaled by the number of engines, their
thrust, their exhaust velocity and the structural weight. A further factor, W/(W + Wc), lowers the
response for a component of weight Wc on structure of weight W; when the weights are unknown it is
set to one, which tends to be conservative [Barrett1963]. The report states 97.5 percent confidence
that the prediction will not be exceeded. It excludes whole structures and combined excitation, and
its references describe one family of liquid-fueled vehicles.

**Similarity as a reason not to test** is a separate question. For materiel already tested to
another vibration exposure, MIL-STD-810H offers criteria while noting that similarity "has never had
a generally accepted definition. In practice it sometimes devolves to a paper exercise that provides
traceability but has no engineering content" [MIL810H, Method 514.8, Annex A, 2.7, p. 514.8A-10].
The earlier exposure may be no more than 3.0 dB below the new one at any frequency, must be at or
above it over at least 80 percent of the bandwidth, and must also satisfy a fatigue condition
[MIL810H, Method 514.8].

Scaling rules for pyroshock, which use source energy and distance, are in Appendix A of
NASA-STD-7003A, of which only the headings were read for this survey [NASA7003A].

### 5.2 Analytical Prediction

**Finite element models** divide the structure into small elements and compute its modes and
responses. NASA-HDBK-7005 [NASA7005] finds that they give reasonably accurate results by frequency
and location when the pressure field and the structure are well known, but that they become
increasingly inaccurate above about the 50th normal mode, which on a large spacecraft may lie below
100 Hz (5.2.3, pp. 106-107). They also need the spatial cross-spectrum of the pressure field, a
description of how the pressures at different points are related, which often can be only crudely
approximated [NASA7005].

**Statistical energy analysis (SEA)** divides the structure into subsystems and balances the average
vibration energy flowing between them. It suits the frequencies where a finite element model fails.
NASA-STD-7001C [NASA7001C] gives its useful range as typically several hundred hertz and higher, and
says it cannot be used below the first mode of a subsystem (C.2). It returns an average over an area
and a band, not the level at an equipment mount. NASA-HDBK-7005 [NASA7005] observes that at low
frequency, or in narrow bands, the uncertainty of an SEA prediction is large, so that an estimate of
its variance must be made (5.2.2, p. 106). It also records that SEA predicts acceleration well but
stress poorly (8.1.2.2, p. 183).

NASA-STD-7001C [NASA7001C] describes using more than one method across the frequency range as a best
practice (C.2). NASA-HDBK-7005 [NASA7005] recommends extrapolation and SEA for preliminary design,
and expects the other methods to be more accurate below the 50th mode (5.2.6, p. 110).

### 5.3 Margins Attached to a Prediction

A predicted level is usually an average. The documents turn it into a maximum expected level in
different ways, and the additions cover different things:

- **Peak and spatial variation, by recommendation.** NASA-STD-7001C [NASA7001C] requires results
  from SEA and boundary element analysis to be scaled to account for the peak response of the
  hardware, and recommends adding 6 dB to SEA results when deriving the P95/50 level, because they
  are typically 1/3-octave data averaged over space (4.5.4, p. 30).
- **Spatial variation, by calculation.** NASA-HDBK-7005 [NASA7005] takes the area average as the
  mean and a spatial standard deviation of 6 dB as an upper bound, which puts the 95/50 limit 1.645
  × 6 = 9.9 dB above the prediction. The separate allowance for narrowband peaks is not to be added
  as well (6.2.2, p. 144).
- **Model uncertainty in low-frequency loads.** For the preliminary loads analysis, NASA-HDBK-7005
  [NASA7005] reports a recommended "additional minimum uncertainty factor of 1.5, to be gradually
  reduced in later cycles" (8.1.2.2, p. 183, from NASA-STD-5002). This is a factor on load, not on a
  vibration spectrum.
- **Uncertainty in shock levels.** MIL-STD-810H [MIL810H, Method 516.8] gives uncertainty factors of
  3 to 6 dB, to be used only where the estimate does not already account for uncertainty (Annex C,
  4.2).

The 6 dB and the 9.9 dB start from the same kind of average, and neither document reconciles them.
That is this article's own reading of the two documents; a web search on 23 December 2026 for a
document that reconciles them found none. The searches recorded for this survey found no
open handbook procedure that converts the random response computed by a finite element model
directly into a specification, beyond the general steps of predicting, allowing for peaks, applying
statistics or an uncertainty factor, and smoothing.

### 5.4 Levels From Laboratory and Ground Tests

A ground test can supply levels in three ways.

**As a stand-in for flight.** NASA-STD-7001C [NASA7001C] accepts ground test data, scaled if
necessary (4.5.1). NASA-STD-7003A [NASA7003A] lists an envelope or a statistical analysis of
measured flight or ground test data among its sources for pyroshock, and prefers the statistical
analysis when there are three or more measurements (4.2.1, p. 20). MIL-STD-1540C [MIL1540C] and
SMC-S-016 [SMC-S-016] allow ground tests that produce the realistic environment to supply the
statistical distribution, provided that data from a sufficient number of tests are available (3.3.2,
p. 8; 3.51, p. 14).

**As the source for a lower level of assembly.** Responses measured inside a system test can become
the input for a component. GSFC-STD-7000B [GSFC7000B] says that when possible a component's random
vibration spectrum should be based on levels measured at its mounting locations during earlier
subsystem or payload tests. Failing that, it should come from statistical estimates for similar
components on similar structures, or from analysis, to be replaced by measurements when they become
available (2.4.2.5, pp. 2.4-16 to 2.4-17). Only when nothing is known does it offer a generalized
spectrum, whose plateau is 0.16 g²/Hz for qualification of components up to 22.7 kg (Table 2.4-3, p.
2.4-19). The searches recorded for this survey did not find a dedicated open procedure for this step
beyond applying the statistics of Section 4 to the measured responses.

**As a check on a prediction.** An acoustic test of the assembled vehicle includes the loading
effect of the mounted equipment. NASA-HDBK-7005 [NASA7005] lists what limits its accuracy: mockups
that match the mass of a component but not its stiffness or damping, and a test sound field whose
spectrum and spatial correlation differ from those in flight (5.2.5.2, p. 110).

Loading matters because a zone limit describes the structure without the new equipment. A heavy item
lowers the motion at its own mount. NASA-HDBK-7005 [NASA7005] gives a correction that divides the
spectrum by the squared magnitude of one plus the ratio of the item's apparent weight to that of the
structure, where apparent weight is the force needed per unit of acceleration at each frequency
(6.5, pp. 148-149). The correction needs both quantities to be measured or computed.

## 6. Shaping the Specification

The computed limit is a jagged curve with no margin, duration or tolerance attached. This section
covers how the documents turn it into something a controller can run and a contract can state.

### 6.1 Straight Lines and Breakpoints

A specification is normally drawn as straight lines on logarithmic axes. A **breakpoint** is the
frequency and level where two lines meet. NASA-HDBK-7005 [NASA7005] describes the usual result: "a
series of straight line segments (usually not more than seven with slopes of 0, ± 3 dB/octave, or ±
6 dB/octave)" (6.1.1, p. 131). NASA-HDBK-7008 [NASA7008] asks only that test specifications be
relatively smooth functions of frequency (p. 54).

**Narrow peaks** are the main question, because a line drawn over a sharp peak puts the peak's level
across a wide band. NASA-HDBK-7005 [NASA7005] reports three approaches (p. 131):

- clip every narrowband peak by 3 dB, "a commonly used rule";
- clip each peak narrower than 5 percent of its center frequency down to the level where it is 5
  percent wide, which the handbook calls more rigorous;
- compute the spectra in bands proportional to frequency, such as 1/6 octave, and envelope them
  without clipping, which it calls perhaps the best.

**MIL-STD-810H** defines a breakpoint by its purpose, to represent a profile by fewer points
"without overly compromising the spectral information" [MIL810H, Method 514.8, Annex F, 3]. Its
advice then varies by appendix. Appendix B, on statistical limits, gives no guidance on smoothing
"except that such smoothing should be performed only by an experienced analyst" (p. 514.8F-B4).
Appendix C ends by reducing the number of breakpoints "while maintaining the overall G-rms level"
(p. 514.8F-C10). Appendix D asks for the fewest breakpoints that preserve the shape and rms level,
matched as closely as possible near a system resonance. It allows the profile to be scaled to
recover the rms, with care for the levels at frequencies of concern, and ends by laying the final
profile over the field spectra as a check [MIL810H, Method 514.8]. Method 516.8 states that its
annex on statistics "provides no guidance on 'enveloping procedures'" [MIL810H, Method 516.8, Annex
C, p. 516.8C-1].

These rules can pull against each other. A line that covers every peak raises the rms level, and a
profile that keeps the rms level must pass below some peaks. NATO's guidance on powered flight
states the first half: enveloping spectrum peaks "will inevitably result in excessive rms g values",
and "careful consideration should be given to balancing g2/Hz levels with rms g values" [AECTP200,
4.3.1, p. 509]. The documents read leave that choice to the analyst. The step also loosens the
statistics: a computed tolerance limit is smoothed by the same subjective process as an envelope
[NASA7005, p. 133], and none of these documents says how to restate the coverage of the smoothed
line. That is this article's own reading: NASA-HDBK-7005, NASA-STD-7001C, NASA-HDBK-7008 and
MIL-STD-810H were searched, and a web search on 23 December 2026 found nothing.

### 6.2 Margins for Qualification, Protoflight and Acceptance

A **qualification** test proves the design on a unit that will not be delivered. An **acceptance**
test screens each delivered unit. A **protoflight** test (protoqualification in the Air Force
documents) does both on hardware that will fly. The **margin** is the distance between the test
level and the maximum expected environment. It covers hardware that differs in strength from the
unit tested [NASA7003A, 4.3, p. 20], which is a different purpose from the coverage and confidence
inside the expected level. @tbl-margins gives the published margins.

| Document | Qualification | Protoflight | Acceptance |
|---|---|---|---|
| NASA-STD-7001, 1996 [NASA7001-1996] | Expected level plus 3 dB | Expected level plus 3 dB | Expected level minus 3 dB |
| NASA-STD-7001A, B and C [NASA7001A, NASA7001B, NASA7001C] | Expected level plus 3 dB | Expected level plus 3 dB | Expected level |
| GSFC-STD-7000B [GSFC7000B] | Expected level plus 3 dB | Expected level plus 3 dB | Expected level |
| MIL-STD-1540C and SMC-S-016 [MIL1540C, SMC-S-016] | Acceptance plus 6 dB | Acceptance plus 3 dB | Expected level |

: Margins for random vibration. The expected level is P95/50 in every row. All of the documents also apply a minimum workmanship level. {#tbl-margins}

**The 6 dB** in the Air Force documents has a statistical reading. SMC-S-016 [SMC-S-016] places
P99/90 from one flight 10.8 dB above the mean and P95/50 4.9 dB above it, and calls 6 dB a rounding
of the difference (B.1.1, pp. 122-123). The same appendix says the 6 dB in MIL-STD-1540A and B "was
based on experience and not on a statistical model". With more flights the calculated margin falls,
to 4.3 dB for three and 3.4 dB for eight, and it may not go below 3 dB [SMC-S-016].

**MIL-STD-810H** gives no fixed margin for vibration. It says to apply margin to measured data and
to use statistical methods where the data are sufficient (Method 514.8, 2.1.b, p. 514.8-5). Its
default schedules are already envelopes of many cases, so "Additional margin is not recommended" for
them [MIL810H, Method 514.8, 2.1.c]. Adding a margin to a level that already contains one is the
error that the handbook's rule on combining tolerance limits and the uncertainty factor in Method
516.8 both guard against (Section 4).

**Exceptions by material.** GSFC-STD-7000B [GSFC7000B] tests hardware with beryllium, composite,
ceramic or bonded joints in the load path to protoflight levels even at acceptance, where
vibroacoustic loading drives its strength margins (2.4.2.6, p. 2.4-18).

**Limits on margin.** NASA-HDBK-7005 [NASA7005] recommends the NASA margins as the minimum for
programs outside NASA and advises against margins above those of MIL-STD-1540C (8.2.3, p. 194). It
also says that if the test criteria, tolerances included, exceed the design criteria, the design
criteria should be raised. Otherwise hardware could meet its design requirement and fail its test
[NASA7005].

### 6.3 Minimum Workmanship Levels

A **minimum workmanship level** is a floor meant to expose bad solder joints, loose fasteners and
similar faults. It does not represent service. GSFC-STD-7000B [GSFC7000B] says such inputs "do not
represent expected environments, but are intended to induce failure in weak parts and to expose
workmanship errors" (2.4.2.5, p. 2.4-17). Where the expected level falls below the floor, the test
specification is the envelope of the two [NASA7001C].

- **NASA.** The component spectrum rises at 3 dB per octave from 0.01 g²/Hz at 20 Hz, is flat at
  0.04 g²/Hz from 80 to 500 Hz, and falls at 3 dB per octave to 0.01 g²/Hz at 2000 Hz, for 6.8 g rms
  overall [NASA7001C, Table 2, p. 18]. The 1996 edition has the same spectrum [NASA7001-1996, Table
  I]. The plateau is lowered for heavier components, from 50 kg in NASA-STD-7001C [NASA7001C] and
  from 45.4 kg in GSFC-STD-7000B [GSFC7000B].
- **Air Force.** SMC-S-016 [SMC-S-016] is also flat at 0.04 g²/Hz, but from 150 to 800 Hz, and
  applies to units up to 50 lb (Figure 6.3.5-1, p. 47, and 6.3.5.3).
- **MIL-STD-810H.** The minimum integrity test is flat at 0.04 g²/Hz from 20 to 1000 Hz and then
  falls at 6 dB per octave to 2000 Hz. The standard says that the levels are not based on
  application environments, that much of the documentation behind them "was not carefully
  preserved", and that the test "cannot be used for qualification" [MIL810H, Method 514.8, Annex E,
  2.1.1].

A floor can itself damage hardware. NASA-STD-7001C [NASA7001C] and GSFC-STD-7000B [GSFC7000B] both
let the input be notched, meaning reduced over a narrow band, below the workmanship level where it
would exceed design safety margins or cause unrealistic failures, if responses at a higher level of
assembly or force limits (caps on the force passed into the test article) are known (4.3.3.1, p. 19, and 2.4.2.5, p. 2.4-17). NASA-HDBK-7008
[NASA7008] calls the right workmanship level "somewhat controversial" when flight levels are very
low (4.1.3, p. 22).

### 6.4 Durations

**Fixed minimums.** For random vibration, NASA-STD-7001C [NASA7001C] requires at least 2 minutes per
axis for qualification, plus half a minute for each reflight, and 1 minute per axis for protoflight
and acceptance (4.4.3, p. 26). SMC-S-016 [SMC-S-016] requires 3 minutes per axis for unit
qualification, 2 for protoqualification and 1 for acceptance (Table 6.3-3, p. 42).

**Durations from the service life.** MIL-STD-810H [MIL810H, Method 514.8] takes duration from the
life cycle environment profile, the program's list of what the materiel will meet and for how long.
Where that is missing, some categories have a default. For cargo in a C-130, the default is one hour
per axis to represent a 20-hour flight (p. 514.8C-23).

**Shortening the test.** A long, mild exposure can be replaced by a shorter, more severe one through
a fatigue power law. The equations and exponents are in Section 7. MIL-STD-810H [MIL810H, Method
514.8] allows it "within strict limits", because excessive amplitudes "may lead to wholly
unrepresentative failures" (Annex F, 9.2.1, p. 514.8F-12). The composite wheeled vehicle schedules
use an exaggeration factor of 1.85 on the ASD to reach 40 minutes per axis (Annex C, p. 514.8C-12).

**Changing environments.** When a maximax spectrum stands for an event whose level rises and falls,
NASA-HDBK-7005 shortens the test duration to match. Section 7.7 gives its rule.

### 6.5 Test Tolerances

A **tolerance** is how far the controlled motion may depart from the specification. The published
values differ by document and by frequency:

- NASA-STD-7001C [NASA7001C]: ±3 dB on the ASD at a resolution of 25 Hz or finer, ±10 percent on
  rms, and +10/-0 percent on duration (4.4.4, pp. 26-27). GSFC-STD-7000B [GSFC7000B] gives the same
  three figures without the resolution (1.13, p. 1-13).
- MIL-STD-1540C [MIL1540C] and SMC-S-016 [SMC-S-016]: ±1.5 dB from 20 to 1000 Hz, ±3.0 dB from 1000
  to 2000 Hz, and ±1.0 dB overall (Table III, p. 18, and Table 4.7-1, p. 28).
- MIL-STD-810H [MIL810H, Method 514.8]: ±3 dB below 500 Hz and ±6 dB above for the composite control
  signal, with ±10 percent on overall rms (Table 514.8-II, p. 514.8-14). It says tolerances "are not
  to be used to overtest or undertest the test item".
- Shock spectra have their own tolerances, given in Section 8.3.

**Tolerance interacts with margin.** With ±3 dB on both tests and a 3 dB margin, an acceptance test
at the top of its band can exceed a qualification test at the bottom of its band: +3 dB against 3 -
3 = 0 dB, relative to the expected level (this article's arithmetic). NASA-STD-7001C [NASA7001C]
recognizes this and offers tighter limits where it is a risk, +3/-1.5 dB for qualification and
protoflight and +1.5/-3 dB for acceptance (4.4.4, p. 27). At those limits the two bands just meet,
at 1.5 dB above the expected level.

## 7. Damage Methods

The methods of Section 4 compare environments by the height of their spectra. Damage methods compare
them by what they would do to a simple structure: the largest response they cause, and the fatigue
they accumulate. That makes it possible to add up events of different lengths and to trade a long
exposure at a low level for a short one at a higher level. The trade rests on assumed values for how
a material fails and how a structure is damped.

### 7.1 The Two Spectra

Both spectra use the model behind the shock response spectrum: a row of simple oscillators, each a
mass on a spring and damper with one natural frequency, all shaken at the base by the measured
acceleration. The stress in the real part is taken to be proportional to the relative displacement
between mass and base.

- The **extreme response spectrum (ERS)**, also called the maximum response spectrum (MRS), plots
  the largest response of each oscillator over the duration of the environment against its natural
  frequency.
- The **fatigue damage spectrum (FDS)** plots the fatigue damage each oscillator accumulates over
  the same time.

The damage calculation needs two more assumptions. **Basquin's law** says that the number of cycles
to failure N at stress amplitude s follows $N s^b = C$, where b is the **fatigue exponent**: a large b
means that a small rise in stress shortens life a great deal. **Miner's rule** says that the damage
of successive cycles, each worth 1/N, adds up in any order.

The FDS can be computed from a time record by running each oscillator and counting its stress
cycles, usually by the rainflow method [Halfpenny]. For stationary vibration whose values follow the
normal distribution, called Gaussian, it can be computed directly from the acceleration spectral
density G. With natural frequency f, duration T, amplification Q (one over twice the damping ratio)
and stiffness constant K, the closed forms printed in Halfpenny [Halfpenny] (equations 3 and 5) are:

$$ \mathrm{ERS}(f) = \sqrt{\pi\, f\, Q\, G(f)\, \ln(f T)} $$

$$ \mathrm{FDS}(f) = f\,T\,\frac{K^b}{C}\left[\frac{Q\,G(f)}{2(2\pi f)^3}\right]^{b/2}\Gamma\left(1+\frac{b}{2}\right) $$

Here Γ is the gamma function, which extends the factorial to numbers that are not whole. Both forms assume that each oscillator responds in a narrow band
around its natural frequency, so that its peaks follow the Rayleigh distribution, the one that
describes the peaks of a narrowband Gaussian signal. NATO's AECTP-200
prints the same damage result for that case [AECTP200, Leaflet 2410/1, A2.4, p. 543], and the French
NORMDEF 0101 prints the ERS [NORMDEF0101, equation 8.17, p. 106]. The ERS formula is an average
largest peak: the chance that it is exceeded during the time T is 63 percent [NORMDEF0101, p. 106].
For sizing a structure, as opposed to comparing environments, NORMDEF 0101 prefers a spectrum
computed for a small chosen risk of being exceeded, which it calls the SRX (5.4.3, p. 33).

Section 2.3 gives NORMDEF 0101's account of where the method began. Its reference list includes a
1977 paper by Bonnet and Lalanne and a two-part 1984 paper by Lalanne; neither was obtained for this
survey. Halfpenny [Halfpenny] credits both
spectra to Lalanne and dates the ERS to 1978. MIL-STD-810H gives a different account: "In 1995,
Henderson and Piersol introduced the concept of the fatigue damage spectrum" [MIL810H, Method 514.8,
Annex F, Appendix C, p. 514.8F-C1]. The form it prints, with damping ratio ζ, leaves out the
material constants:

$$ \mathrm{DP}(f) = f\,T\left[\frac{G(f)}{f\,\zeta}\right]^{b/2} $$

The standard says this version "provides a relative fatigue damage estimate" (same page). All of the
published forms are relative in practice. K and C are usually set to 1 because they cancel when two
environments are compared [NORMDEF0101, 7.3]. The leaflet states what the pair of spectra does not
cover: "They do not address, for example, buckling conditions, strain rate effects and fretting
fatigue" [AECTP200, 3.5, p. 531]. It also calls Miner's rule "totally invalid" where the equipment
is not fully secured (Annex B, B2.2).

### 7.2 From a Damage Spectrum Back to a Test Spectrum

The inversion asks which stationary spectral density, played for a chosen test time, gives a
required damage spectrum. Because the closed form ties the damage at each frequency to the density
at that frequency alone, it can be solved for G. Halfpenny [Halfpenny] prints the result
(equation 10) for a summed damage and a test time $T_t$, with a safety multiplier k:

$$ G(f) = \frac{2(2\pi f)^3}{Q}\left[\frac{k\,C\sum \mathrm{FDS}(f)}{K^b f\,T_t\,\Gamma(1+b/2)}\right]^{2/b} $$

Equivalent inversions are printed in MIL-STD-810H [MIL810H, Method 514.8, equation C.3, p.
514.8F-C5] and in the thesis of Angeli [Angeli2016] (equation 4.2, p. 45), which notes that K, C and
Q cancel between the forward and inverse steps and that b does not. A vendor paper reports that the
test spectrum comes out the same whether the damage is computed on acceleration, velocity or
displacement [AchatzVanBaren2014].

NORMDEF 0101 gives an iterative route that does not depend on the narrowband formula. Start from a
flat density, compute its FDS, take the ratio R of the required FDS to the computed one at each
frequency, multiply the density by $R^{2/b}$, and repeat. The document says that the process converges
very quickly (5.11, pp. 55-56). To match an ERS instead, the multiplier is R squared (5.12).

### 7.3 Mission Synthesis as a Procedure

**Mission synthesis**, also called test tailoring, uses these spectra to turn a service life into
one test. The French, NATO and commercial descriptions agree on the main steps [NORMDEF0101,
sections 5 to 6; AECTP200, Leaflet 2410/1; Halfpenny; LalanneWeb]:

1. List the situations in the service life, the events in each, and how long or how often each
   occurs.
2. Compute an ERS and an FDS for each vibration event, and a shock response spectrum (SRS) for each
   shock.
3. Where an event was measured several times, take the mean and the scatter at each frequency and
   apply an uncertainty factor.
4. Combine. For events that follow one another, add the FDS and envelope the ERS and SRS. For
   alternatives, where the equipment sees one or the other, envelope all three.
5. Apply a test factor for the number of units to be tested.
6. Choose a test time and invert the FDS to a spectral density.
7. Compute the ERS of that test and compare it with the ERS and SRS of the service life.

Step 7 decides whether the chosen time is acceptable. In the ideal case the test's ERS lies above
the ERS of the service vibration, so that the largest vibration stresses are covered, and below the
SRS of the service shocks, so that the test applies no stress the equipment would never see. If it
rises above the SRS, the test is too short and should be lengthened, or the risk accepted. If it
falls below the service ERS, the test is too long and should be shortened [NORMDEF0101, 5.10, pp.
53-55]. The NATO leaflet lists the same checks [AECTP200, Annex F, p. 561]. Halfpenny [Halfpenny]
reports a looser rule from the French GAM EG-13, which compares only the means of the curves; GAM
EG-13 itself was not obtained.

Two standards limit what may be combined. NATO advises against combining environments that are too
different (B2.3). MIL-STD-810H allows random spectra to be combined by FDS or by statistics "if the
reference spectra and bandwidths are similar", and says that combining a wheeled vehicle with a
helicopter should be avoided [MIL810H, Method 514.8, 2.2.1]. It adds that its own FDS example "is
quite liberal in combining spectral shapes".

Simpler damage equivalents also exist. Irvine [Irvine2007] combines several spectra line by line
with a fixed exponent of 4 on rms amplitude, taken from MIL-STD-1540C, and no oscillator model. Cap
[Cap2019] distinguishes the same two cases as step 4: alternatives are brought to a common duration
and enveloped, and events in sequence are combined to the sum of their damage.

### 7.4 Time Compression and Its Limits

If the shape of the spectrum does not change, all of the forms above reduce to one inverse power
law. MIL-STD-810H writes it for random vibration as

$$ \frac{t_2}{t_1} = \left[\frac{W_1(f)}{W_2(f)}\right]^{m/2} $$

where W is the spectral density and m plays the part of b [MIL810H, Method 514.8, Annex A, 2.2].
With m = 7.5, doubling the density cuts the time by a factor of 13; with m = 5, by a factor of 5.7
(this article's arithmetic).

The sources cap the increase at similar values, on different grounds:

- MIL-STD-810H says that the exaggeration "should generally not exceed values of 2" on stress or 4
  on spectral density (Annex A, 2.2). A worked procedure in the same method cites 2.0 as a limit on
  the density (Annex F, Appendix D, 3.12), which is a tighter limit than Annex A's.
- NATO gives as a general rule "that stresses should not be multiplied by a factor greater than 2
  (ratio of the ultimate stress to the endurance limit stress)" [AECTP200, B2.4, p. 546]. Its
  reasons are stresses above the ultimate strength, impacts in loose assemblies, and nonlinear
  behavior.
- NORMDEF 0101 defines the exaggeration as the ratio of the test's ERS to the service ERS, and
  reports that it is generally limited to 2. It calls the rule very arbitrary, and lets it be
  exceeded when the hardware is well known (7.4, p. 78).

The largest risk is that a compressed test breaks the test article in a different way. A doctoral
thesis on the subject warns that the failure may turn into a "yield-type of failure", and says that
how far the test's maximum response may exceed the reference is "not clearly outlined"
[Pesaresi2021, pp. 31-32]. MIL-STD-810H adds that the factor "cannot be calculated" where the
fatigue characteristics are unknown or the failure is not fatigue, as when threaded connections
loosen; such cases call for real-time testing (Annex A, 2.2). For any combined test it says that
"Extreme caution should be used if test schedule compression is used" (2.2.1), and it suggests
holding the compressed shape to the envelope of the original data as a conservative approach (Annex
F, Appendix C, p. 514.8F-C9).

### 7.5 The Exponent and the Damping

The fatigue exponent controls the answer whenever time is compressed. NATO's leaflet says that b is
"of small importance if the real duration is used" and "of great importance" if the duration is
reduced [AECTP200, B2.2]. Lalanne's own summary agrees: with no reduction in time the result is very
insensitive to b [LalanneWeb]. The values given differ from document to document.

@tbl-exponents lists them.

| Document | Metals and Structures | Electronics and Others |
|---|---|---|
| AECTP-200, Leaflet 2410/1 (B2.2) | 8, steels and aluminum alloys | 5, also elastomers, composites, plastics, explosives |
| NASA-HDBK-7005 (7.1.5, p. 170) | 8, load-carrying structure | 4, electrical and electronic equipment |
| NORMDEF 0101 (7.1, pp. 75-76) | aluminum 6 to 10, steels 10 to 15, magnesium 20 to 25 | electrical contacts, bearings and solder 3 to 4; surface-mount solder 4 to 6 |
| MIL-STD-810H, Annex A (2.2) | 7.5 used historically for random, 5 to 8 common; 6 for sine | no separate value |
| MIL-STD-810H, Annex F (Table 514.8F-III) | steels 7 random, 5.75 sine; aluminum 9 random, 8.5 sine | unknown composition: use the steel values |

: Fatigue exponents given in the documents read, for metals and structures and for electronics and other materials. {#tbl-exponents}

MIL-STD-810H relates its m to the slope of the material's stress-life curve and takes 80 percent of
the slope value for random vibration. For sine it takes 60 percent in Annex A and 70 percent in
Annex F (p. 514.8F-16) [MIL810H, Method 514.8]. NASA-HDBK-7005 allows its values to be replaced
where data justify another [NASA7005, p. 170].

A low b is the cautious choice when time is reduced, because it asks for the larger increase in
level. Lalanne recommends the smallest b among the materials present, accepting that parts with a
higher b will be overtested [LalanneWeb]. NORMDEF 0101 makes the same choice for the start of a
program, with b = 5, and says what a single value costs: with b = 5, aluminum and steel are
overtested, and with b = 8, electronics are undertested (7.1, pp. 75-76). It suggests that an
enclosure could be qualified with b = 8 and its circuit boards with b = 4. A worked example in
MIL-STD-810H compares test spectra from m = 5 and m = 7.5 for the same data: 40 percent of the
spectral values agree within 1 dB, 80 percent within 2 dB and all within 2.4 dB [MIL810H, Method
514.8, p. 514.8F-C9].

Damping matters much less. The usual value is Q = 10, or 5 percent damping, taken over from shock
practice [AECTP200, B2.2; NORMDEF0101, 7.2]. NORMDEF 0101 finds its effect small, and none for white
noise (7.2, pp. 76-78). Lalanne states that the choice has no effect on the specification even when
time is reduced [LalanneWeb]. This holds because the same Q is used to compute the damage and to
invert it, so it cancels [Angeli2016, p. 45]. The level of the ERS does depend on Q.

### 7.6 Uncertainty Factors and Test Factors

Two factors appear in the French family of methods, and they answer different questions.

The **uncertainty factor**, also called the guarantee coefficient, covers scatter in both the
environment and the strength of the equipment. NORMDEF 0101 defines it as the ratio of mean strength
to mean environment that gives an accepted probability of failure, computed from the coefficients of
variation (standard deviation over mean) of the two (5.7, pp. 40-41). The **test factor** covers the
small number of units tested. It raises the level so that a pass by n units shows, with stated
confidence, that the mean strength is high enough (6.3, pp. 64-66).

The formulations differ in ways that change the number:

- **What the factor multiplies.** NORMDEF 0101, NATO's AECTP-600 (Leaflet 606) and Halfpenny
  [Halfpenny] apply it to the mean environment. The figure in NATO's AECTP-200 applies it to a
  specified value, such as the mean plus three standard deviations (Annex D, p. 552). The same
  factor therefore stands for different margins in different documents.
- **Whether it acts on level or on damage.** Halfpenny [Halfpenny] multiplies the damage sum, so a
  factor of 2 with b = 8 raises the rms level by 9 percent (this article's arithmetic). NORMDEF 0101
  computes separate factors for the ERS and the FDS. In its worked example, with one unit tested at
  90 percent confidence, they are 1.14 on the ERS and 3.93 on the FDS, and it states the second as
  an increase of 19 percent in stress (p. 190).
- **The test-factor formula.** With V the coefficient of variation of strength, n the number of
  units and a the normal quantile for the chosen confidence, Halfpenny [Halfpenny] uses 1 + aV/√n.
  For normally distributed strength, NORMDEF 0101 divides by √(n(1 + 2V²)) in place of √n (equation
  6.3). AECTP-600 prints a minus sign in its formula, while its worked example adds the margin, and
  its quantile is two-sided [AECTP600, pp. D-53 to D-55].
- **Fallback values.** With only one measurement, NATO assumes a factor of at least 1.2 on a time
  history and 1.4 on a spectral density [AECTP200, Annex D, p. 552]. NORMDEF 0101 mentions the same
  1.2 and warns that a flat value may prove too optimistic (p. 67).

MIL-STD-810H uses neither factor by name. Its worked procedure adds one standard deviation to the
average density, capped by default at twice the average and never above the measured peak. It then
applies a conservatism factor of "generally 1.4" to narrowband levels and "generally 1.2" to sine
levels [MIL810H, Method 514.8, Annex F, Appendix D].

### 7.7 Records That Are Not Stationary or Not Gaussian

The closed forms assume stationary Gaussian vibration, and field records often are neither.
**Kurtosis** measures how often a signal makes large excursions: it is 3 for a Gaussian signal, 1.5
for a pure sine, and higher for a signal with bursts or shocks.

The most direct answer is to compute the FDS from the time record, which needs neither assumption.
Lalanne's method uses the time signal for any record that is not stationary or not Gaussian, and
states that a stationary random test of the same severity can then be found [LalanneWeb]. The test
so derived matches the damage. It is still Gaussian, and does not reproduce the bursts.

For short events whose level rises and falls, NASA-HDBK-7005 keeps the maximum level and shortens
the time. The equivalent duration is the time during which the rms stays within 2 dB of its maximum
for electrical and electronic equipment (b = 4), or within 1 dB for structure (b = 8). If several
records exist, the longest result is used (Table 7.2, p. 172). In a Space Shuttle liftoff example,
full integration gave 2.6 and 1.9 seconds and the rule gave 2.4 and 2.0 [NASA7005, 7.2, pp.
170-173]. Where kurtosis is high, Irvine [Irvine2010] searches for the lowest stationary spectrum
whose response spectrum covers the SRS of the flight record. The example has a kurtosis of 4.5.

Whether non-Gaussian input matters depends on the structure. Experiments by Palmieri and co-authors
[Palmieri2017] on a Y-shaped specimen compared inputs with the same spectrum and different kurtosis.
Stationary non-Gaussian input produced a Gaussian response, while bursts produced a non-Gaussian
response and a significantly shorter life. The paper gives the reason, after Rizzi and co-authors: a
linear structure adds up many past cycles, so by the central limit theorem its response to a
stationary input is Gaussian, unless the bursts last about as long as the structure's own ringing
(postprint p. 18).

The controller has an effect too. Shaker controllers often clip the drive at three standard
deviations. Kihm and Rizzi [KihmRizzi2014] advise against clipping below that level in endurance
tests, and find that even three may be insufficient for materials with a high fatigue exponent, such
as steels. MIL-STD-810H says that clearly non-Gaussian data should be handled by playing the time
record or by a controller that matches the measured distribution. It then rules out its own time
compression: the techniques "are not applicable" [MIL810H, Method 514.8, 4.2.2.1]. A vendor paper
describes combining the FDS with control of kurtosis [AchatzVanBaren2014].

### 7.8 Several Axes at Once

The FDS treats one axis at a time. A set of three FDS, one per axis, says nothing about how the axes
move together, which is described by the coherence between them (Section 3.4) and their relative
phase. Tests show that this matters. In tests by Proner and Mucchi [PronerMucchi2025], specimens
were shaken with the same spectra in three ways. The mean life was 1692 seconds under the reference
cross terms, 1227 seconds under the phases chosen for the greatest response, and 5608 seconds when
the axes were run one at a time. The authors conclude that "the FDS could not distinguish" the three
cases (three specimens per case).

**French guidance.** NORMDEF 0101 takes up triaxial excitation at one point (6.7.1, p. 70). If the
equipment is assumed to respond alike in every direction, the three measured signals can be
projected onto any direction in space and the damage computed for each. If the damage is
concentrated on the main axes, single-axis tests can serve, with a factor if needed to cover the
other directions. If it is spread over all directions, the document calls for a multi-axis test
specified in the time domain, so that the phase is kept. It states that techniques exist for
accelerated three-axis tests that respect the FDS in every axis, and cites a 2006 note that was not
obtained. For excitation at several points it offers either a matching multi-point test or a split
into subsystems with one input each (6.7.2, p. 71), and no derivation.

**The multi-axis damage spectrum with compression.** Aimé and co-authors [Aime2024] extend the
French standard NF X50-144 to simultaneous axes. Their fatigue damage multi-spectrum (FDmS) models a
structure with one natural frequency per axis, each varied independently, and combines the axis
stresses into one equivalent stress. Damage is summed over events and scaled to a shorter time. A
test matrix of spectra, coherences and phases is then found by iteration, for up to six axes. The
method sees only the real part of each cross term, so coherence and phase cannot both be recovered;
the authors set each phase to 0 or 180 degrees and adjust the coherence. The example compresses
three road loads in two axes from 300 hours to 40. It is numerical: the damage error averages about
5 percent below 1000 Hz and rises locally to about 70 percent. The journal papers were available
only as abstracts. One introduces the spectra [Aime2024b]. The other reports "experimental trials,
showing the accuracy of the generated multiaxial test-tailored specifications" [Aime2025].

**The multi-input damage spectrum.** Proner and Mucchi [PronerMucchi2025] keep a single oscillator
and let every axis drive it together, with the coherence and phase between axes in the formula. The
full version is in a journal paper read only as an abstract [PronerMucchi2025b]. The result depends
on the phase that the structure itself adds between the axes, and the authors state that the model's
value must match that of the real test article [PronerMucchi2026]. In the 2025 tests, a
specification matched this way gave a mean life of 1646 seconds, 2.7 percent from the reference.

**A tested rule for several events.** Proner and Mucchi [PronerMucchi2026] turn that spectrum into a
mission synthesis:

1. Compute the multi-input damage spectrum of each event and add them.
2. Set the coherence and the cosine of the relative phase to averages over the events, weighted by
   the damage each does.
3. Adjust the spectra of the axes until the test reaches the summed damage in the chosen time.

They tested it on notched aluminum beams with four three-axis road loads, compressed to one fifth of
the time, with ten specimens per case. The median life under the rule was 1228 seconds against a
target of 1232. It was 844 seconds with three separate FDS and uncorrelated axes, and 769 seconds
with the FDmS. Only the new rule gave crack surfaces like those of the reference. The comparison was
made by the authors of the winning method, on one type of specimen.

**When the cross terms are unknown.** D'Elia, Proner and Mucchi [DElia2022] study how to join the
separate axis specifications of one event when no cross terms were recorded, which is a different
question from joining events. Their approach sets full coherence and the phases that give the
largest response. On 48 specimens, with one mode excited, the results fell on the same stress-life
line as other choices. With two modes, life was shorter by "between 39% and 45%" and the fracture
surfaces differed. They warn that without the operational cross terms the laboratory test may
underestimate the damage (p. 1231).

**Scaling from predicted stress.** Behling and co-authors [Behling2027] work from the article and
not from an oscillator. A finite element model predicts peak stress, rms stress and fatigue damage,
together with modal accelerations, and the whole laboratory matrix is raised by one factor until
every quantity covers the worst flight event. In their simulated case, covering all four led to "a
59 times over-test in fatigue and about a 2 times over-test in peak and RMS stress". That test was
five times shorter than the flight. The authors add that an approximation in the method was
over-conservative by "a factor of 13 for stress and 2600 for fatigue damage in the worst case" in an
earlier study of an article with nine modes. The result is an envelope over events and not a sum of
their damage.

**What the methods cover.** As their papers describe them, the two multi-axis damage spectra treat
one base input that moves in several axes. Neither covers a flexible test article driven at several
points by several shakers and controlled at several places. Both assume stationary Gaussian
vibration, and both match the damage of oscillators, not of the stresses in the article. For a known
structure, frequency-domain criteria for combined stresses exist, with limits of their own: the
common equivalent von Mises stress, one number that stands for a combined state of stress, can "lead to large errors in damage estimation" when the
material's stress-life curves in bending and torsion do not fit its assumptions [Benasciutti2016].
MIL-STD-810H sends the development of multi-axis schedules to Method 527.2, whose Annex E combines
events for several shakers by averaging and scaling matrices; that procedure is covered in
Section 11. No published method that adds up damage over events for several shakers driving a
flexible article was found in the searches recorded.

## 8. Shock

A shock is short, so it has no steady level to average. Most shock specifications are built instead
on the shock response spectrum (SRS). It plots the largest response of each oscillator in the row
described in Section 7.1 against its natural frequency.

This section covers how an SRS becomes a test level, what else a shock specification has to carry,
how a pulse is built from it, and what is published for more than one shaker or axis. Checking the
records themselves belongs to Section 3. The hardware and control side of shock with several shakers
is covered by an earlier survey in this journal [Cross2026-002].

### 8.1 Conventions

Five choices fix what an SRS means. Two spectra can be compared only if all five match.

- **Which peak.** The primary SRS takes the peak while the shock acts, and the residual SRS takes
  the peak after it ends. The **maximax** SRS takes the largest response of either sign, at either
  time [Himelblau1994, 5.5.3, p. 232]. MIL-STD-810H defines it as "the maximum response (positive,
  negative, primary, and residual)" [MIL810H, Method 516.8, Annex A, 1.4.1]. NASA-STD-7003A calls it
  the one most commonly used for pyroshock [NASA7003A, 3.2.4].
- **Which response.** The usual quantity is the absolute acceleration of the mass. The other is
  **pseudo-velocity**, which is the peak relative displacement multiplied by the natural frequency
  in radians per second.
- **How much damping.** Damping is stated as a quality factor Q. All the standards read here use Q =
  10, which is 5 percent of critical damping.
- **What spacing.** MIL-STD-810H asks for natural frequencies one-twelfth of an octave apart or
  closer [MIL810H, Method 516.8, 2.3.2.1]. NASA-STD-7003A and SMC-S-016 accept one-sixth of an
  octave [NASA7003A, 4.8.1.1; SMC-S-016, Table 4.7-1].
- **What frequency range.** Method 516.8 starts at least one octave below the first natural
  frequency of the mounted equipment. It ends at least 10 percent above the highest frequency in the
  data, far enough to reach the flat part of the spectrum [MIL810H, Method 516.8, Annex A, 1.4.1].

Method 516.8 says "the absolute acceleration maximax SRS has become the primary analysis
descriptor". The same paragraph calls the pseudo-velocity form "a more complete description of the
shock (potentially more useful for shock damage assessment)" [MIL810H, Method 516.8, Annex A,
1.4.1]. The reason is that stress at a point in a structure is proportional to the velocity there
[MIL810H, Method 516.8, 2.3.1.1]. NASA-HDBK-7005 gives the relation between pseudo-velocity and
stress as an equation [NASA7005, Eqs. 8.10 and 8.11].

One use of velocity has become a screening rule. SMC-S-016 says a response velocity to shock below
50 in/s "is judged to be non-damaging" [SMC-S-016, B.1.6]. GSFC-STD-7000B draws a similar line,
capped in acceleration, for standard aerospace electronics. Below the line a component shock test
may be left to a later level of assembly, and the figure is offered as a guideline [GSFC7000B, 2.4,
Figure 2.4-1].

### 8.2 From Several Shocks to One Spectrum

Method 516.8 lets the number of records decide the method [MIL810H, Method 516.8, 2.3.2.1].

With enough spectra, a statistical limit is used. Annex C takes the logarithm of the spectra at each
frequency and computes the normal tolerance limit of Section 4.4. The usual choice is P95/50. A
plain envelope is also allowed, with the warning that "no probability of exceedance
of this value is specified" [MIL810H, Method 516.8, Annex C, 2.4.1]. For more than seven spectra the
annex prefers a limit that assumes no distribution, subject to conditions on coverage and
confidence. For fewer it returns to the normal limit [MIL810H, Method 516.8, Annex C, 4.1].

With only one or two spectra, the level is raised above the maximum. The method says "it is often
convenient to add either a 3 dB or 6 dB margin to the enveloped SRS" [MIL810H, Method 516.8,
2.3.2.1]. The pyroshock method adds 6 dB when data are too few for statistics [MIL810H, Method
517.3, 2.3].

The space documents also use P95/50. NASA-STD-7003A applies it, assuming a log-normal distribution,
when a statistical analysis is chosen [NASA7003A, 4.2.2]. SMC-S-016 adds a floor: the level is the
P95/50 spectrum "but no less than 4.9 dB above the log mean" [SMC-S-016, 3.28].

**How well the limits work.** In Heitman's test on samples from 255 truck shocks (Section 4.7),
three methods were compared. For the P99/90 level, the method in SMC-S-016 and a second method were
biased low, and the normal tolerance limit was biased high. The report warns that with very little
data the estimate "may be very misleading" [Heitman2020, pp. 11-12]. Section 4.4 gives the chance
that a future event exceeds such a limit.

**Several axes.** A limit computed separately for each axis does not cover the three axes together.
Watts, Thompson and Harvey worked an example from nine repeats of one shock on one triaxial
accelerometer, at one frequency. Limits meant to cover 90 percent on each axis covered only about 76
percent jointly. They state that the literature "neglects to mention about statistical conservatism
and how it applies to multi-axis shock and vibration testing" [Watts2024, pp. 30, 36]. Their method
concerns levels. It says nothing about timing between axes.

### 8.3 Margin, Repeats and Tolerance

The documents differ on margin, on the number of shocks and on tolerance.

- **NASA-STD-7003A:** 3 dB above the maximum expected level, with two shocks per axis for
  qualification and one for protoflight hardware. Acceptance is at the expected level, once per
  axis. These counts apply to shocks that come from outside the unit [NASA7003A, 1.6.6 and 4.3].
- **SMC-S-016:** 6 dB and three times in each axis for qualification, 3 dB and twice for
  protoqualification, and the expected level once for acceptance [SMC-S-016, Table 6.3-3].
- **GSFC-STD-7000B:** 1.4 times the limit level (the highest level expected in flight), twice per axis for qualification and once for
  protoflight [GSFC7000B, Table 2.2-2].

On tolerance, NASA-STD-7003A and SMC-S-016 allow ±6 dB up to 3,000 Hz and +9/-6 dB above, with at
least half the spectrum values above nominal [NASA7003A, 4.8.1; SMC-S-016, Table 4.7-1]. Method
516.8 is much tighter: at one-twelfth octave spacing, -1.5/+3 dB over at least 90 percent of the
values from 10 to 2,000 Hz, and -3/+6 dB on the rest [MIL810H, Method 516.8, 4.2.2.2, pp. 516.8-19
to 516.8-20].

The number of hits can also be derived from the field. Cap and C'de Baca treated low-level transport
shocks as one more part of a fatigue environment. In their example, 66 field shocks became 4 at the
P99/90 spectrum [CapCdeBaca2015]. For a few severe shocks, Cap's tutorial says failure is likely on
first exceedance. One hit in each direction is then "theoretically sufficient", though it is prudent
to apply as many as the environment dictates [Cap2019].

French and NATO guidance describes repeated shocks with two spectra: the SRS for the peak stress and
the fatigue damage spectrum of Section 7 for the accumulated damage [NORMDEF0101, 5.13.1; AECTP200,
Leaflet 2410/1, Annex E]. The French draft standard sets the number of test shocks from the ratio
between the damage spectrum of the field shocks and that of the synthesized shock.

### 8.4 What Must Travel With the Spectrum

Many different time histories have the same SRS, so the spectrum cannot stand alone. Method 516.8 is
explicit: "the SRS reference must come with recommended effective durations established by the
analyst review of the data ensemble used to develop the SRS reference" [MIL810H, Method 516.8, Annex
A, 1.3]. It asks for two.

- **Te**, the shock duration, runs from the first zero crossing above the noise floor to the
  "perceived 'termination' of the shock". If it is not given, it is taken as 2.5 divided by the
  lowest frequency in the spectrum.
- **TE**, the duration of concentrated energy, is the shortest time that contains every peak larger
  than the highest peak divided by a crest factor (the ratio of peak to root-mean-square). If TE is
  not given, the crest factor is taken as 3. The test must hold TE within ±20 percent.

The definitions leave room for judgment. The standard recommends trying several crest factors and
comparing the results. Sisemore points out that two engineers can agree on the perceived end of a
shock, but "a computer algorithm has no such ability" [Sisemore2019, p. 7].

Two further items are asked of anyone who synthesizes a pulse: "a general amplitude correspondence
with field measured or a predicted pulse", and an estimate of the pulse duration [MIL810H, Method
516.8, 2.3.1.2.3]. NASA-STD-7003A requires the time history from the laboratory shock to
be kept for comparison with flight [NASA7003A, 4.8.1.3].

### 8.5 Building a Pulse From a Spectrum

A shaker plays a waveform, so a pulse has to be **synthesized**: built from simple parts whose sizes
are adjusted until its SRS matches the target. Method 516.8 names "amplitude modulated sine waves or
damped sinusoids" [MIL810H, Method 516.8, 2.3.1.2.2]. Three families appear in the published work
[Cap2019].

- **Sums of decaying sinusoids.** Smallwood and Nord published the method in 1974. A plain decaying
  sinusoid leaves a shaker table with a leftover velocity and displacement. Their remedy adds a
  short, delayed, rapidly decaying pulse that brings both to zero [SmallwoodNord1974].
- **Wavelets.** Here a wavelet is a sine wave under a half-sine window, with an odd number of half
  cycles [CapSmallwood1997, Eq. 3].
- **Windowed or transient random.** A burst of random vibration is shaped in time [Cap2019;
  CapSmallwood1997].

The amplitudes are usually found one frequency at a time from low to high, and the sweep is repeated
[Heitman2016]. Cap's tutorial gives working values, such as at least four tones per octave for an
SRS at 5 percent damping [Cap2019].

The limits were stated at the start. Smallwood and Nord wrote that waveforms matching one spectrum
"can be quite different in appearance and it is not clear that they will all produce equivalent test
item damage in the laboratory" [SmallwoodNord1974, p. 44]. Later work measured the differences.

- **Energy.** Cap and Smallwood built three inputs for one missile launch shock. All matched the
  required SRS. Their energies were 45, 290 and 353 g²s, against 275 g²s for the field environment
  [CapSmallwood1997, Table III].
- **Hidden frequency content.** At high frequency an SRS can be flat only because of the peak of
  low-frequency motion. Such a plateau can be matched "with little or no energy in that region".
  Four candidate pulses, tried on a three-mass model, gave response errors from 0.6 to 4.8 dB above
  200 Hz [HeitmanCap2019, Table 1].
- **Duration.** The French draft standard warns that, without precautions, a controller's pulse can
  have a much lower amplitude than the original shock and a duration often about ten times longer
  [NORMDEF0101, 6.4, p. 67].
- **Decay.** Maji changed the decay rate of some components while keeping the same SRS. A calculated
  fatigue damage index rose by up to 38 percent [Maji2020].

Method 516.8 accordingly limits synthesis to simple shocks. It warns that it is possible "to
inappropriately extend the duration of a time history that matches a given SRS to an indefinitely
long time". Complex shocks are left to replication of the measured waveform, the subject of Section
10 [MIL810H, Method 516.8, 2.3.1.2.3]. The method ranks replication first, then an SRS from measured
data, then an SRS without data, and a classical pulse last [MIL810H, Method 516.8, 2.3.2].

### 8.6 Where the Spectrum Alone Falls Short

**An envelope may not be conservative.** Segalman and Starr, crediting Smallwood, state that "a test
with an SRS that envelopes one that causes failure might itself not cause failure"
[SegalmanStarr2019, slide 8]. They propose using a structural model to search for the most damaging
test that the spectrum allows.

**Repeated cycles are not counted.** Sisemore compared two resonant plate tests of the same
component at two laboratories. Both met the specification. One pulse lasted 89.2 ms and the other
20.4 ms, and the longer one had about 1,600 more cycles at the 50 g level [Sisemore2019, Tables 1
and 2].

**Velocity change is not visible.** An acceleration SRS computed over a limited band does not show
directly whether the shock left the structure moving. Sisemore's primer says that a low-frequency
point has to be converted to velocity, while the velocity change can be read directly from a
velocity spectrum if damping is low [Sisemore2018, slides 15 and 47]. The other companion is the
integrated velocity history (Section 3.5).

Several additions have been proposed.

- **Temporal moments.** These are single numbers for the energy of the pulse, its root-mean-square
  duration and an equivalent amplitude, set out by Smallwood [Smallwood1994]. Cap and Smallwood
  suggested possible tolerances for a shaker shock: ±3 dB on the SRS, ±1 dB on energy and amplitude
  in each frequency band, and ±10 percent on duration [CapSmallwood1997, p. 7].
- **Peaks and duration alone.** For resonant plates, Sisemore would replace the SRS with the plate
  frequency, the positive and negative peaks, and the duration. He also shows that root-mean-square
  duration depends on how much noise is left in the record: 1.73 ms for a full record and 0.78 ms
  for the same shock cropped to 20 ms [Sisemore2019, pp. 6-8].
- **Decay rate.** Maji proposes recording the decay rate along with the SRS [Maji2020].
- **Energy spectra.** Sisemore, Babuska and Booher shook small beams to failure in six directions at
  once. The spectrum for each single axis lay well below the level that predicted failure, and the
  beams failed. They found absorbed energy the better predictor [Sisemore2017].

None of these additions appears as a requirement in the standards read here, apart from duration.

### 8.7 More Than One Axis or Shaker

**One event or several.** Sisemore, Babuska and Flores give the clearest published advice. The first
step is to decide "whether or not the shocks being tested are from a single event or are potentially
three separate and orthogonal events" [Sisemore2020, p. 39]. Three axes measured in one event may be
run together. Three specifications written because the mounting direction was unknown should not be.
In their example the axes peaked at 68, 49 and 24 g and moved in step, so the true peak was about 87
g along a slanted line. Running 68 g on all three axes at once could give a 118 g test
[Sisemore2020, p. 38].

**What MIL-STD-810H gives.** Method 527.2 has no procedure for a shock specified as an SRS at
several points. Shock enters through replication of measured waveforms, where Annex C defines an SRS
error summed over all control channels [MIL810H, Method 527.2, Annex C, 3.4].

**Seismic qualification.** Earthquake testing of equipment has long set a response spectrum for each
axis together with a limit on how alike the axes may be. According to a 2008 presentation by a test
company to the U.S. Nuclear Regulatory Commission, IEEE 344 carries limits of about 0.5 on coherence
(likeness at each frequency) and about 0.3 on the absolute **correlation coefficient** (likeness of
the time histories over a range of time shifts). It says the values came from studies of real
earthquakes and were used as criteria "in thousands of seismic tests" (capitals in the original)
[Ibanez2008]. IEEE 344 is sold and was not read, so these figures are second hand. They are ceilings
that keep the axes independent. They do not set the timing between axes.

Earthquake engineering offers two related results. Boore defines a spectrum that covers every
horizontal direction, and shows that the worst direction changes with frequency [Boore2010]. Der
Kiureghian and Neuenhofer analyze structures with several supports. Their method needs, besides a
spectrum at each support, a description of the coherence and travel delay between supports
[DerKiureghian1991].

**Several shakers.** One journal paper controls an SRS at several points with several shakers. Its
abstract describes synthesizing the references with "a random time delay vector satisfying a normal
distribution", or using measured records when they exist [Zheng2023]. One vendor says its
multi-shaker shock product finds "an optimal set of shocks that fulfills a specific max
cross-correlation"; this is the vendor's own claim [Musella2023]. A 2026 review calls for "inter
directional peak time offsets to define synchronization rules and tolerance boundaries for
multidirectional shock inputs" [Dong2026, p. 33].

**What was not found.** Apart from replicating a recorded waveform, no shock specification for
several shakers that sets the timing or phase between control points alongside an SRS was found in
the searches recorded. Limits on correlation between axes do exist, in seismic practice and in one
vendor's product.

## 9. Sine and Tonal Content

Rotating machines put energy at fixed multiples of their speed. In a spectrum it appears as narrow
spikes over a broad background. A spike can be a **sine**, a steady tone with one amplitude, or
**narrowband random**, which wanders in amplitude within a narrow band. The two are specified and
tested differently, and a spectral density alone does not tell them apart.

MIL-STD-810H names the combined tests **sine-on-random** (SOR) and **narrowband random-on-random**
(NBROR). In both, the tones or narrow bands can stay at one frequency (a dwell) or move (a sweep)
[MIL810H, Method 514.8, Annex F, 4, p. 514.8F-3].

### 9.1 Sine or Narrowband Random

The two differ in their peaks. A steady sine always reaches the same peak. The peaks of narrowband
random vibration follow the Rayleigh distribution, so occasional ones are far larger than the
typical one. Irvine [IrvineSineRandom] states the consequence: "There is no true equivalence between
sine and random vibration."

Field data often sit between the two. MIL-STD-810H says so: "In the field, narrowband energy is
rarely pure sinusoidal or pure narrow-band random, but is more commonly a combination of the two"
[MIL810H, Method 514.8, p. 514.8F-3]. Most controllers can produce one or the other at a given
frequency but not both, so the analyst has to decide which the spike more nearly is. The standard
warns that leakage, the spreading of a tone over neighboring lines when a spectrum is computed,
often makes a sine look like narrowband random (same page). A small drift in speed has a similar
effect. On a multi-engine turboprop, slight differences in shaft speed can turn a nearly sinusoidal
waveform into one that looks like narrowband random [Cap2019].

Four published checks help with the decision:

- **Width of the harmonics.** If the spikes are sines, their width comes from leakage and stays
  nearly constant from one harmonic to the next. If they are narrowband random, the widths grow in
  proportion to the harmonic [MIL810H, Method 514.8, p. 514.8F-3].
- **Histogram of the peaks.** Filter the record to a narrow band around the spike and plot its
  peaks. A constant value indicates a sine, and a Rayleigh shape indicates narrowband random
  [Cap2019].
- **Coefficient of variation of the peaks.** This puts a number on the histogram: the standard
  deviation of the peaks divided by their mean. It is 0 for a steady sine and 0.5227 for narrowband
  random, and mixtures fall between [JohnsonCap2018].
- **Kurtosis of the filtered record.** Kurtosis is 1.5 for a sine and 3 for Gaussian random
  vibration. Work on finding machine tones in structural measurements flags a frequency when its
  value differs "significantly" from 3 [Andersen2008], or from the median over all frequencies
  [Jacobsen2007]. Neither paper gives a number for "significantly".

**No threshold was found.** No source read gives a value of the peak metric, or of any other
measure, above or below which a spike must be treated as a sine. Johnson and Cap [JohnsonCap2018]
report how far their metric can be trusted. It was effective when the ratio of sine to random was
above 0.1, and "At SRR < 0.05, the COV values became unpredictable" (p. 45). (SRR is the
sine-to-random ratio, and COV is the coefficient of variation, their metric.) On field data with a 60
Hz tone the metric was 0.33 before the tone was removed and 0.51 after. An earlier program from the
same laboratory sorted spikes automatically and could tell sine-on-random from random-on-random
peaks "in most cases" [CapHensley2004]; only its abstract was available.

### 9.2 Extracting Tones From a Record

**Editing the spectrum.** The worked procedure in MIL-STD-810H has the analyst mark the start and
end of each spike and replace what lies between with a straight line on logarithmic axes. The rms
value removed is carried forward as the tone or narrow band. It uses the rms because the height of a
spike changes with the frequency resolution and its rms does not. For sines the removed value comes
from the average spectrum, and for narrow bands from the average plus one standard deviation
[MIL810H, Method 514.8, Annex F, Appendix D, 2.5, pp. 514.8F-D4 and D5].

**Estimating from a spectrum alone.** Where no time record survives, Irvine [Irvine2012] divides the
peak response of an oscillator tuned to the spike by its amplification Q to get an equivalent sine.
He notes that the result "may be very conservative in terms of fatigue".

**Subtracting the tone from the time record.** Johnson and Cap [JohnsonCap2018] estimate the
amplitude, phase and frequency of a steady tone, by matrix inversion or by a zoomed Fourier
transform, and subtract it. On synthetic data both methods work when the ratio of sine to random is
at least 0.25, and the matrix method continues to work down to 0.02 (abstract). The authors advise
using the methods only at 0.1 or above (p. 45). Both were less effective on harmonics in real data.

**Following a changing speed.** Order tracking extracts the part of a signal that follows a
multiple, or **order**, of a shaft speed. The **Vold-Kalman filter** does this in the time domain
and returns each order as a waveform with its amplitude and phase. Its original paper, read here
only as an abstract, says that an accurate instantaneous speed is essential [VoldLeuridan1993].
NORMDEF 0101 makes the same point about specifications: conventional Fourier analysis cannot
separate the periodic and random parts accurately in amplitude and phase even when conditions are
very steady, so Kalman filtering or synchronous analysis is needed, and those require a measurement
of shaft speed [NORMDEF0101, pp. 166-167]. In its propeller aircraft example the speed had not been
recorded, and the separation could not be made.

On accuracy, less is published in the sources read. A test on synthetic signals with noise, with
orders that vary in frequency and amplitude, found that "the amplitudes and phases estimated with
the VKF closely match the theoretical ones" [Hoelzl2022, p. 12], shown in plots with no error
figure. Bandwidth sets a limit. The filter's 3 dB bandwidth multiplied by its decay time is about
0.2, so "the narrow pass band reduces the permissible rate of change in rotational speed"
[WangHeyns2011]. No figure for phase error against noise level was found in the searches recorded.

### 9.3 How the Standards Treat Tones

**Propeller aircraft.** MIL-STD-810H calls the spikes "more nearly sinusoidal than narrowband" and
best represented by sine-on-random (Annex D, 2.2, p. 514.8D-5). Where no measurement exists it
converts a tabled level L0, in g²/Hz, at the blade passing frequency f0 to a sine of peak amplitude

$$ S_0 = 1.414\,\sqrt{0.1\, f_0\, L_0} $$

This is the peak of a sine with the same rms as a band of density L0 and width one tenth of f0 (this
article's arithmetic). A propeller whose speed varies is represented by a swept sine.

**Helicopters.** The dominant tones come from the rotors, engines, shafts and gears, and are
specified as sines over a random background. The smaller tones are folded into the background, which
the standard describes as a "matter of expediency" (Annex D, 2.3, p. 514.8D-7). Shaft speeds
normally vary by less than 5 percent. For variable-speed machines the recommended range is 0.975
times the lowest speed to 1.025 times the highest.

**Ground vehicles.** Track patter in tracked vehicles is represented by narrow bands of random
vibration swept over a random floor (Annex D, p. 514.8D-22). Washboard courses, used to test wheeled
vehicles, are usually represented by swept sine-on-random (Annex F, 5.1).

**Gunfire.** Earlier issues of the standard predicted a sine-on-random spectrum for gunfire. Method
519.8 now says that the information behind it "is thought to be too limited to be reliable", and
that "A SOR model is inadequate for modeling a repetitive pulse environment" [MIL810H, Method 519.8,
p. 519.8-4]. It favors measured time records.

**Sweeps.** A sweep has to give each speed its share of time. MIL-STD-810H points out that
controllers restrict sweeps to linear or logarithmic rates, which generally do not match how a
vehicle spends its time at each speed. The levels must then be adjusted along the sweep to make up
the difference (Annex F, Appendix D, 3.10 to 3.13 and 4.14).

**Several shakers.** Method 527.2 limits its schedule-development annex to random vibration. It
states that at the time of publication no commercial system offered swept narrowband or
sine-on-random control for several shakers, other than by playing time records [MIL810H, Method
527.2, Annex E, 3, p. 527.2E-1]. A multi-shaker sine test needs a phase between control points as
well as an amplitude at each. Section 11.9 takes up how those phases are chosen.

### 9.4 Tones in a Damage-Based Specification

The damage methods of Section 7 can handle tones in three ways.

**Scale the tones separately.** MIL-STD-810H removes the tones, compresses the random background
with one exponent and the tones with another, and recombines them. For sines its procedure converts
the average rms to a peak, scales it to the test time with an exponent of generally 6.29, and
multiplies by a factor of generally 1.2 to cover differences in roads, drivers and weather. It then
checks displacement, velocity and the degree of exaggeration (Annex F, Appendix D, 4.6 to 4.15)
[MIL810H, Method 514.8]. Because the average is used, a steady tone is not inflated by a standard
deviation that, for a true sine, "should be nearly zero" (4.6). On a ground vehicle a change of
speed moves the spike and can upset that calculation (4.6).

**Convert the tone to a narrow random band.** Cho [Cho2010] adds the tone to the random density at
its own frequency, as U²/(2Δf) for amplitude U and resolution Δf, and then uses the ordinary random
formulas. The author judged this acceptable from one 100 Hz example. Maji [Maji2022] converts a sine
sweep to a random spectrum over the half-power bandwidth of a resonance, with an exponent of 6.67,
and says that because of the assumptions involved it is always preferable to test to the original
specification.

**Keep the tone and use a sine-on-random damage formula.** Angeli [Angeli2016] gives a closed form
for the damage of one oscillator under a sine plus random vibration, and inverts it to find both the
random density and the sine amplitude for a new duration (equations 3.16 and 4.3 to 4.7). The ratio
of sine to random in the response is held constant, so the test keeps the character of the field
vibration. Several tones are handled one at a time, and the lowest of the resulting random
backgrounds is kept. If tones are close together, that shortcut makes the random background too
severe between them. The journal version was read only as an abstract [Angeli2018].

Troncossi and Rivola [TroncossiRivola2017] tested the third way against an all-random specification.
The reference was a helicopter record, and small aluminum beams were tuned close to its main tone.
Both specifications had the same calculated damage spectrum as the reference. Three specimens were
run per case.

@tbl-sor gives the results.

| Specification | Same Duration | Half the Duration |
|---|---|---|
| Sine-on-random | 3.5 percent longer | 17.4 percent longer |
| Random only | 101.7 percent longer | 79.3 percent longer |

: Error in median life against the target for two specifications with the same calculated damage, run for the same duration as the reference and for half of it [TroncossiRivola2017]. {#tbl-sor}

In this test the random-only specification did less damage than its calculated spectrum promised.
The authors note that it could not reproduce the very narrow peak and spread its damage over
neighboring frequencies. The specimens were tuned to the tone on purpose, individual results
scattered widely, and the method tested was the authors' own.

The multi-axis damage spectra of Section 7
assume random vibration, and none of the papers read applies them to tones.

## 10. Time Waveform Replication References

**Time waveform replication (TWR)** makes a shaker reproduce a recorded time history. The
specification is then not a spectrum but a waveform, called the **reference time trace**. Nothing is
averaged away: peaks, bursts, changing levels and frequency sweeps all stay in the test. The
derivation questions change as a result. Which record should be used, which part of it, how many
times, and what may be done to it first?

How a controller makes the shaker follow the reference is covered by an earlier survey in this
journal [Cross2026-020]. This section covers only where the reference comes from.

### 10.1 When a Waveform Is the Specification

MIL-STD-810H Method 525.2 covers one shaker. Several shakers are covered by Method 527.2, whose
Procedure I extends 525.2 [MIL810H, Method 525.2, 1.2.1; MIL810H, Method 527.2, 2.2]. The varying
records it has in mind run "from three seconds to several hundred seconds" [MIL810H, Method 525.2,
1.2.5].

Two passages in other methods point to a waveform. Method 527.2 calls for its waveform procedure
when the reference signals are not stationary and Gaussian. The spectral procedure is for steady
data, for Gaussian data, "and/or when time compression techniques are to be employed" [MIL810H,
Method 527.2, 2.2.1]. Method 516.8 sends complex shocks, such as catapult launches and landings, to
waveform replication [MIL810H, Method 516.8, 2.3.1.2.3].

Method 525.2 lists what it does not address. It does not cover steady records several hours long.
Nor does it weigh replication against Method 516.8 for very short shocks, or cover events that recur
at an irregular rate [MIL810H, Method 525.2, 1.3].

### 10.2 Choosing the Record

**One record or several.** Method 525.2 recommends the simplest case, one measured record replicated
as it is. A single record has a known weakness. The method treats it as an estimate of the average
event, with a confidence of only 50 percent [MIL810H, Method 525.2, 1.2.2]. Where several records of
one event exist, it describes building a statistical set from them and simulating new records. With
only a few, it finds "a more optimum test scenario" in replicating "each of the individual measured
time traces in a pre-defined sequence" [MIL810H, Method 525.2, 1.2.6].

**Joining records.** The usual form is one file "consisting of several 'events' appropriately spaced
in time" [MIL810H, Method 525.2, 2.3]. The gaps must be long enough for the test article to return
to its condition before the test, unless service use says otherwise [MIL810H, Method 525.2, 3.1].
For a long steady record that is not Gaussian, the method notes another option: cut it at zero
crossings and shuffle the pieces into new sequences [MIL810H, Method 525.2, 1.3].

**How many times.** The number of runs comes from the life cycle profile. Without that information,
the test article sees "no fewer than three time trace events" [MIL810H, Method 525.2, 2.3.1].

**What is left open.** The method does not say how to pick the representative or the worst part of a
long recording. It gives no measure for ranking segments and no rule for how much of a journey a
file must represent. Method 527.2 Annex C, which covers replication with several shakers, holds no
such rule either.

### 10.3 Preparing the Record

The preparation steps in Method 525.2 mostly make the record something the shaker can play [MIL810H,
Method 525.2, 4.5.1 and Annex A].

- **Check it.** "Carefully examine the reference time trace for validity." Section 3 describes the
  checks.
- **Limit the band.** The reference must lie inside the frequency range of the shaker and
  controller. The field measurement should cover a wider band than the test.
- **Remove what the shaker cannot do.** Low-frequency content that would exceed the stroke or
  velocity limit is filtered out. The method cautions that integrating acceleration to find velocity
  and displacement "may provide unreliable answers". It recommends removing slow drift "without
  imposing a phase lag".
- **Document it.** The file travels with the transducer locations and the test configuration, so
  that another laboratory can repeat the test [MIL810H, Method 525.2, 2.3.1].

Some of this must be settled before the field measurement. Method 519.8, on gunfire, says in-service
data should preferably be recorded down to zero frequency, or high-pass filtered only below the
lowest frequency the laboratory can reproduce [MIL810H, Method 519.8, Annex A, p. 519.8A-1].

For several shakers, Method 527.2 adds the relations between channels. The phase and coherence
between measurement points are not written down as numbers, because they are "preserved within the
individual time histories" [MIL810H, Method 527.2, 2.3.1.1]. That makes measurement practice part of
the specification. Annex C asks for detailed measurements and photographs of the field setup. It
also asks for channels with matching frequency response, or data corrected to preserve the phase
between them [MIL810H, Method 527.2, Annex C, 1.1]. In the laboratory, the placement and polarity of
the sensors must match the reference [MIL810H, Method 527.2, 4.5.2].

A filter or a cut applied to one channel and not to the others would change those relations. The
reference therefore has to be edited as a set. The standard does not state this as a rule. Fatigue
software written for loads on several channels works that way: when small cycles are cut from one
channel, one vendor's manual says that points in another are kept "in order to keep the phase
relationship between channels" [Altair-HyperLife].

If the reference must be changed to suit the shakers, Method 527.2 says "care must be exercised to
ensure the intent of the test is not compromised; and the modifications must be documented and
approved by the responsible test officer" [MIL810H, Method 527.2, 4.5.1]. It gives no limit on how
large a change is acceptable.

### 10.4 Scaling

Spectral specifications usually carry a margin. Waveform references usually do not. For a measured
record, Method 525.2 says it is "not recommended that any factor, constant or otherwise, be applied
to 'enhance' the measured time trace". It gives the same advice against turning a record down to fit
the shaker, "e.g., run at -3 dB" [MIL810H, Method 525.2, 2.3].

The reason is statistical. A record of a varying event is an average trend plus random variation.
One factor multiplies both alike, and the method says the two need separate scaling [MIL810H, Method
525.2, 1.2.4]. The method calls a factor chosen without a measured set of records "ad hoc".

It leaves two openings. A factor derived from a set of records may be used, but its rationale lies
"outside this Method". Conservatism can also be added through time, with test durations "exceeding
the basic mission scenario" [MIL810H, Method 525.2, 1.2.4]. How much longer is not stated.

### 10.5 Tolerance and Interruption

A waveform specification needs its own definition of a passing test, and the standard is candid that
this is unsettled: "At this point in TWR test methodology, test tolerance specification is not well
quantified" [MIL810H, Method 525.2, 4.2.2]. Its suggested approach cuts the reference into steady,
short transient and long transient segments. It then judges each by a rule borrowed from the
matching test method. The numbers are set out in [Cross2026-020, 2.1].

Two points matter to whoever writes the specification.

- **The shock tolerance differs between methods.** Method 525.2 allows a replicated shock's response
  spectrum (SRS) to fall 6 dB low. Method 516.8 allows 1.5 dB over most of the band [MIL810H, Method
  525.2, 4.2.2; MIL810H, Method 516.8, 4.2.2.2]. The specification should say which applies.
- **The interruption rule is worded in two ways.** One paragraph stops the test when the level
  exceeds "the maximum test tolerance rms error limit by 10 percent". Another stops it when the
  averaged error between reference and control is "above a test tolerance limit of 10 percent"
  [MIL810H, Method 525.2, 4.2.2 and 4.3.4]. The first is a margin beyond some limit, and the second
  is the limit itself.

For several shakers, tolerances are set "on a test by test basis", and the interruption paragraph
gives no number [MIL810H, Method 527.2, 4.2.2 and 4.3.4].

### 10.6 Shortening a Record

A test that plays a full service life in real time is often too long. The standard offers little
here. Method 525.2 mentions records reduced for fatigue purposes to their peaks and valleys. It
notes that this distorts the record in time, and that the result can be interpolated to fit the
shaker's band [MIL810H, Method 525.2, 1.2.4]. It gives no procedure.

The published methods come mainly from vehicle durability testing, where the practice is called
**fatigue editing**: keep the parts of a load record that do the damage and discard the rest.

- **Removing time segments.** The record is divided into segments, damage is calculated for each,
  and those with little damage are dropped. The rest are joined. Abdullah's review calls this method
  time correlated fatigue damage and says it "maintains the phase and amplitude of the original time
  history" [Abdullah2008]. Jung and Suh apply it to vehicle road load data [JungSuh2022].
- **Keeping only peaks and valleys.** This cuts the number of points, but the same review notes that
  the time information is lost. It suits only cases where the frequency content does not matter
  [Abdullah2008].
- **Extracting bumps with wavelets.** The record is split into frequency bands and short damaging
  events are found in each. The matching sections of the original are then joined. In one paper, two
  strain records were cut to 31 and 41 percent of their length and kept 100 percent and about 92
  percent of the calculated damage [Abdullah2004a].
- **Rebuilding a shorter record.** A synthetic random background is made from the spectrum, and
  measured bumps are inserted into it. Steinwolf, Giacomin and Staszewski showed that background
  alone misses the peaks. They also accept that "some degradation" is the price of a much shorter
  profile [Steinwolf2002]. In a later study with compression up to ten times, the best results came
  from reinserting whole sections of the original, which kept the phase relations across all
  frequencies [Abdullah2004b].

These results have limits for shaker testing.

- **The damage is calculated.** It comes from strain at one point on one part, with a fatigue model
  for one material. An acceleration record controls a shaker, and the parts inside the test article
  may respond at other frequencies. This is the article's own reasoning; the sources read for this
  survey were searched for a paper that tests it, and none was found.
- **Most of the work treats one channel.** A segment that does no damage in one channel may do
  damage in another. A 2005 paper chose its time windows with a multi-axial damage model and cut a
  test of an automotive component from 34 days to 11; it was read only as an abstract [ElRatal2005].
- **Joins and cuts have effects.** Marsh and co-authors point out that counting cycles in pieces of
  a record can miss large, slow cycles that span the pieces [Marsh2016].
- **Other failures are ignored.** Loose connectors, rubbing and electrical faults do not follow a
  fatigue rule. AECTP-200 names fretting among the failures that damage spectra do not address
  [AECTP200, Leaflet 2410, 3.5, p. 531], and MIL-STD-810H names the loosening of threaded
  connections as one for which no exaggeration factor can be calculated [MIL810H, Method 514.8,
  Annex A, 2.2].

**What was not found.** No published rule for selecting or compressing field segments into a
reference for several shakers was found. The searches recorded were one in the U.S. Department of
Energy's report database and five on the open web. The web searches covered fatigue editing, editing
with several channels, shortened references under MIL-STD-810, and segment selection for waveform
replication. The nearest work is the vehicle editing literature above. For steady vibration,
compressing time through the spectrum is better covered, as Sections 7 and 9 describe.

## 11. Several Shakers

A test with several shakers drives a structure through more than one connection at once, along
several axes or at several places. Its specification has to state more than the level at each
control gauge. It also has to say how the motions at the gauges relate to one another.

### 11.1 What the Specification Contains

**The spectral density matrix.** For a random test, the specification is a table of numbers at each
frequency, called the **spectral density matrix**. Its diagonal holds the **autospectra**, the
acceleration spectral density of each control. The entries off the diagonal are the cross spectra,
one for each pair of controls, and are called **cross terms** here.

**Coherence and phase.** A cross term is easier to read as two quantities. Coherence, introduced in
Section 3.4, runs from 0 to 1 and says how much of the motion at one control is linearly related to
the motion at another at that frequency. Phase says how far one lags the other. At a coherence near
zero the phase has no practical meaning.

**A valid matrix.** Not every set of levels, coherences and phases can happen. If controls A and B
move together, and B and C move together, then A and C cannot be unrelated. The mathematical form of
this condition is that the matrix is positive semi-definite, which means that no combination of the
controls has negative power. A Cholesky factor, a triangular matrix that acts as a square root of
the spectral density matrix, exists when the matrix is positive definite, and attempting to compute
it is the usual check. Taking the largest value of each entry over several records can break the
condition. Method 527.2 of MIL-STD-810H warns that enveloping "is highly likely to yield a
non-positive definite result" (Annex E, Step 6) [MIL810H, Method 527.2].

**Rigid-body form.** The controls may be single gauges or the rigid-body motions of a table, up to
three translations and three rotations. Method 527.2 advises specifying the test in terms of
rigid-body motion where possible, and specifying the entire matrix where possible (Annex E, 4.7)
[MIL810H, Method 527.2].

### 11.2 The One Worked Procedure in a Standard

Annex E of Method 527.2 works from field records to a laboratory specification for several shakers,
with a numerical example [MIL810H, Method 527.2]. It is the one worked procedure in a standard found
in the searches behind this survey. AECTP-400 Method 421, in the superseded edition read, sets no
specific multi-axis severities and gives advice on the cross terms rather than steps [AECTP400-421].
Annex E calls its two versions "candidate" methodologies.

**Method I** has ten steps [MIL810H, Method 527.2].

1. Record the gauge positions, the mission scenario, the frequency range and the sampling settings.
2. Convert each run to the rigid-body motions.
3. Compute the spectral density matrix of each run and check that it is positive definite, which the
   annex calls an "excellent data quality check".
4. Optionally, normalize the cross terms so that coherence and phase can be viewed.
5. Gather the matrices of all the runs.
6. Take a weighted average of the matrices, on the complex cross terms themselves. The weights
   follow the time each condition occupies in the mission scenario.
7. If the average is not a valid matrix, shrink every cross term by the same proportion until the
   Cholesky factor can be computed at each frequency.
8. Raise each autospectrum to the largest root-mean-square (rms) level any run showed on that axis,
   and shorten the test time to match. The time ratio is the Miner-Palmgren rule: the ratio of the
   two times equals the inverse ratio of the two levels raised to a power, with a default power of 7
   on rms level (Annex E, 4.5.3). Each axis then has its own test time.
9. Choose one common test time and rescale each axis to it. The annex advises that the final levels
   stay within 3 dB of the largest field level.
10. Raise the result by 3 dB by default, for effects the records do not cover, such as differences
    across a fleet. The factor may be reduced where there is documented evidence that the mission
    scenario is accurate enough, and the result may not exceed the envelope of the measured levels on
    any axis by more than 3 dB. The matrix is multiplied before and after by a diagonal scaling
    matrix, which changes the levels and keeps coherence and phase.

**Method II** differs in the averaging. It takes the Cholesky factor of each run, averages the
factors, and multiplies the average back into a matrix, which is then valid without repair. The
levels change slightly in the process and are rescaled to match the rms levels of Method I. The
remaining steps are the same. The annex gives its reason: the uniform reduction in Step 7 of Method
I "actually reduces the cross term magnitudes of some CSDs more than what is required" [MIL810H,
Method 527.2]. (CSD is cross spectral density.)

The procedure is thin in several places.

**What happens to the cross terms.** Steps 8 and 10 read differently. Step 8 speaks of "the
magnitude of the autospectra" being increased "while not modifying the cross-spectral density
terms". Step 10 scales "the SDM ASD terms by 3 dB while keeping the phase and ordinary coherence the
same" [MIL810H, Method 527.2]. (SDM is spectral density matrix.) These are different operations.
Coherence is the squared magnitude of the cross term divided by the product of the two autospectra.
Raising two autospectra by 3 dB with the cross term untouched cuts their coherence to a quarter
(this article's arithmetic). Scaling as in Step 10 leaves it alone. The annex's example says of its
final matrix that phase and coherence are "essentially unchanged" from the average, which agrees
with Step 10 and not with the wording of Step 8 [MIL810H, Method 527.2]. Step 8 also relies on the
literal wording, since it argues from it that the scaled matrix "should still be positive definite".

**Averaging before the time ratio.** Step 6 averages power in proportion to time, and Step 8 then
applies the seventh-power rule to that average. A short, loud condition is therefore diluted before
the exponent acts on it. As this article's arithmetic, take two conditions with the same spectral
shape, one at twice the rms of the other and lasting 10 percent of the time. Their average power has
an rms 1.14 times that of the quiet condition. Applying the seventh-power rule to each condition
first gives an equivalent of 1.45 times, about 2.1 dB higher. If the test is run at the louder
level, the average leads to a test time of about 2 percent of the original duration, and summing the
conditions first leads to about 11 percent. The averaged level is the lower of the two whenever the
conditions differ in level and the exponent on rms is above 2. The annex does not discuss this
effect. Its remark that working with mean levels "is intended to avoid excessive conservatism in the
VSD process" (VSD is vibration schedule development) concerns a different choice: the mean spectrum
in place of the mean plus one standard deviation that the single-axis procedure uses. The default 3
dB of Step 10 would cover the difference in this example, but the annex assigns it to other causes
[MIL810H, Method 527.2].

**Scatter.** The example is one vehicle with eight runs used, its reference is a mean and not a
statistical limit, and its margin is a single number for the whole matrix. The steps give no
statistical limit on coherence or phase across records [MIL810H, Method 527.2].

### 11.3 Tolerances

Method 527.2 offers tolerances as "a reasonable starting point", for use where none have been set
from field data (Annex E, 5.2) [MIL810H, Method 527.2].

@tbl-tolerances gives them.

| Quantity | Tolerance |
|---|---|
| Autospectrum | ±3 dB up to 500 Hz, ±6 dB above |
| Overall rms of each controlled motion | ±15 percent |
| Coherence, where the reference is at least 0.5 and below 1.0 | ±0.1 |
| Phase, where the reference coherence is below 0.5 | Any |
| Phase, elsewhere | ±10°, widened to ±40° near frequencies where the reference phase changes faster than 10° per hertz |

: Starting tolerances for a several-shaker random test in Method 527.2, Annex E, 5.2. {#tbl-tolerances}

The annex does not expect the cross terms to be met everywhere. The impedance of the laboratory
setup is "highly unlikely to match that of the field data", so control "will generally place
emphasis on the ASD terms" (Annex E, 6.3) [MIL810H, Method 527.2].

### 11.4 Choosing the Cross Terms When Only Levels Are Known

Many specifications arrive with levels alone. A 2026 application paper reports: "Unfortunately, and
is often the case, Cross-Spectral Density (CSD) profiles were not provided" [Hale2026]. Another 2026
paper says that the choice of target matrix "remains an active area of research, with no established
standards" [Coletti2026]. The published choices fall into five groups.

**Zero coherence.** All cross terms are set to zero or near zero. Method 527.2 lists reasons for
doing so: no phase data, records from several environments, cross spectra too complicated to put in a specification,
a different vehicle, or different boundary conditions. It calls the choice typically conservative,
and possibly overly so near a frequency dominated by one mode (Annex E, 4.6) [MIL810H, Method
527.2]. A 2014 paper on multi-axis specifications objects that "single-axis tests are not truly
single-axis, so the cross terms would not truly be zero" [JacobsOMalley2014].

**The buzz test.** A buzz test is the low-level identification run in which every shaker is driven
at once with unrelated noise. The coherence and phase measured between the controls during that run
belong to the structure as it is mounted in the laboratory. The method keeps the field levels and
takes these laboratory cross terms in place of the field's. Schultz credits it to Daborn, who used
it "in recent years in a variety of multi-shaker tests" [Schultz2019]. The work of Daborn and
co-authors on this method was not available to read and is described here through Schultz and
through Schultz and Avitabile [Daborn2014, Schultz2019, SchultzAvitabile2020].

Schultz compared three targets on a simulated plate with nine inputs, ten target gauges and two
gauges held back: the full field matrix, independent drives, and the buzz test [Schultz2019]. The
buzz test "had the best balance of response accuracy and low input forces in this case". The full
matrix required "much more force than the other two methods". At one held-back gauge the true
response was 9.0 g rms, and the three methods gave 17.2 g (full matrix), 14.9 g (independent drives)
and 11.4 g (buzz test). At the other the three gave 10.3, 11.9 and 8.5 g against 9.2 g. None of the
three reproduced the phase well. The field in that study was
acoustic and simulated.

Schultz and Avitabile state the trade directly: "While this technique inherently changes the target
response cross-terms, it does generally improve the accuracy of the response auto-power spectral
densities" [SchultzAvitabile2020]. Schultz and Nelson later proposed the buzz test as a source of
cross terms when only the levels of a specification have been modified [SchultzNelson2022]. Hale,
Barber and Davis built a matrix the same way for a missile-like store on five shakers, and note the
assumption behind it: that the field and laboratory impedances are close and that the field forces
were unrelated to one another [Hale2026]. AECTP-400 gives similar advice, that cross correlation coefficients "must be
derived from the laboratory structure under test if in-service data is not available" (Method 421,
5.2.5) [AECTP400-421].

**Independent or nearly independent drives.** Here the drive signals, not the controls, are made
unrelated, and the structure sets the cross terms at the controls. Method 527.2 describes one form
of this, due to Smallwood (Annex E, 4.5.5) [MIL810H, Method 527.2]. Hunter, Cross and Nelson
describe an algorithm that couples the drives "just enough" to reach the wanted autospectra, and
report that "In practice, minimum drive and nearly independent drives achieve similar results"
[Hunter2018].

**Minimum drive.** The phases and coherences are chosen so that the shakers need the least total
drive power. Smallwood derived the phases that minimize or maximize the total input when only the
autospectra are known, and wrote in 2007 that "Experimental verification of this work still needs to
be performed" [Smallwood2007]. He later noted that the 2007 result "was not always positive
definite" [Smallwood2013]. Musella and co-authors gave a form that keeps the matrix valid by
choosing some phases for least drive and computing the rest, with full coherence between controls.
They tested it on a simulator with two drives, a three-axis shaker, and a hydraulic table with six
drives [Musella2018]. Method 527.2 says that general techniques for minimum drive "have not been
formally established at the time of this publication" (Annex E, 4.5.5.1) [MIL810H, Method 527.2].

**A balance of error and drive energy.** Coletti, Davis and Schultz treat the cross terms as free
and trade control error against input energy [Coletti2026]. Their simulation cut control error by 50
to 75 percent with four actuators and by up to 90 percent with eight. Their experiment, with four
shakers and up to 48 controls, showed "moderate improvements in control accuracy" over what that
paper calls the independent drives method, "also called the 'buzz' method": the coherence and phase
of the response to uncorrelated inputs. That is the buzz test of this section. Schultz's 2019
comparison above uses the two names for two different targets, so the names are not used alike
across these papers.

These papers mostly judge a choice by accuracy at the controls and by drive force. That leaves out
the inside of the structure. D'Elia and co-authors found that cross terms chosen to maximize the
response shortened the life of specimens with two modes excited (Section 7.8), and warn that without
field cross terms "there may be the risk of underestimating the fatigue damage" [DElia2022].

### 11.5 Whether to Reproduce the Field's Cross Terms

When field cross terms were measured, the plain course is to ask the laboratory to reproduce them.
The published evidence points both ways.

**The argument against.** Hunter, Cross and Nelson observe that the structure's own dynamics
strongly shape the cross spectra, that the field article and the laboratory article differ, and that
therefore "forcing identical field and lab cross spectra in detail has questionable merit"
[Hunter2018slides]. The slides give this as a conclusion from the dynamics and report no test of it.
Method 527.2 says that field and laboratory phase and coherence would ideally match, but that "in
practice this is rarely the case" (Annex D, 2.2.1) [MIL810H, Method 527.2]. It adds that it is
undesirable to force the structure into "what could potentially be an unnatural state as fixtured in
the laboratory" (Annex E, 4.5.5) [MIL810H, Method 527.2].

**Evidence in favor.** Jacobs-O'Malley and co-authors ran a table with six controlled motions using
inputs derived from a field test, with no cross terms, with coherence alone, and with coherence and
phase [JacobsOMalley2017]. The laboratory unit was not the field unit. For five of eight ways of
deriving the inputs, including both coherence and phase gave the closest match to field responses at
seven key locations. For two of the others the closest match came with neither, and for the
eighth with coherence alone. The ranking combines several equally weighted measures, and some of the
differences are small. The authors recommend including both.

**Controlling one system to another's response.** Schultz and Carter simulated a structure, System
B, tested to the responses measured on a different one, System A [SchultzCarter2024]. Doing so
"results in very high errors across System B", because it makes B move as A did, which is not how B
would move in service. Controlling instead to a set of equivalent forces gave a test that "almost
perfectly matches the true response of System B". The authors call the differences between their
systems "rather extreme". They compared averaged levels and did not examine cross terms separately.

Beale and Ennis simulated the opposite extreme, one model with identical boundaries in field and
laboratory, and call it the "best case scenario" [BealeEnnis2025]. With 16 inputs and 51 controls,
the rms stress was within 3 dB of the field value at 85.5 percent of the locations examined. Tests
with fewer inputs did worse. They list as open whether cross terms from the ground unit can replace
those of the field unit.

### 11.6 Estimating Inputs From Field Responses

Often the field gauges recorded responses while the test needs inputs: forces at the shakers or
motion of the table. Input estimation works backward through the measured frequency response
functions, which give the response at each gauge per unit of input. The usual tool is the
pseudo-inverse, a least-squares inverse for a matrix that is not square.

**Regularization.** Near some frequencies several inputs produce nearly the same responses. The
inverse then turns small measurement errors into large forces. The condition number measures this
sensitivity. Regularization limits it, either by discarding the weakest components (truncated
singular values) or by penalizing large inputs (Tikhonov regularization). Schultz found large errors
where the condition number exceeded 1000, and found both forms effective, with more regularization
giving lower force [Schultz2019]. Schultz and Avitabile limited the inputs to a few fixed patterns
of shakers working together, which they call "an extreme form of regularization". In simulation this
cut the mean rms force by 46 percent with four shakers and 80 percent with eight
[SchultzAvitabile2020].

**Comparisons.** Nelson compared a plain pseudo-inverse, a scaled one, Tikhonov regularization, and
an iterative Tikhonov method that also matches coherence and phase, on a six-axis table
[Nelson2018]. All performed well with clean data, and the iterative one "produces the least amount
of error in the predicted response". When an acoustic load that did not pass through the base was
added, "none of the current methods appears to handle this problem better than the other". Ross and
co-authors derived inputs for the tests of Jacobs-O'Malley by four such methods [Ross2017]. The
report of those tests recommends an inverse method over the base motion measured in the field, because the inverse
uses the response of the structure on the shaker and so removes part of the effect of the boundary
and of the different unit [JacobsOMalley2017].

### 11.7 Field Gauges That Are Not the Laboratory's Controls

The field gauges are often few and not where the laboratory can control. Response expansion
estimates motion at places without gauges from places with them. It assumes that the motion is a sum
of known shapes, from a model or a laboratory test, and fits the amount of each shape.

Mayes, Ankers and Daborn used 30 field gauges to predict 14 others on a structure in a reverberant
acoustic field [MayesAnkersDaborn2020]. A fit of mode shapes was good up to about 900 Hz. Methods
that work one frequency band at a time extended the range, with errors above 1000 Hz of "roughly one
order of magnitude or less". The authors do not say what error a specification can accept. An
earlier paper found that the gauges needed are far fewer than the modes in the whole frequency
range, if each band is treated separately [MayesAnkersDaborn2019].

**Stated uncertainty.** Lopp and Schultz used a Bayesian method, which returns an interval as well
as an estimate [LoppSchultz2022]. The intervals were too narrow. On a simulated beam, the nominal 95
percent intervals contained the truth between 27 and 95 percent of the time depending on location,
52 percent on average. In an experiment with 36 channels the range was 1.5 to 79 percent, and the
average was 39 percent.

**Changing the levels of a matrix.** Cap, Tipton and Smallwood derived a six-axis specification from
flight data by judgment, enveloping the autospectra with straight lines and smoothing the coherence,
and gave the scaling that raises levels while keeping coherence and phase [Cap2010]. They report
that phase "tended to vary even more wildly than the coherence", and that interpolating the matrix
between two frequency lines was enough to spoil its validity. They wrote that the process "was based
on engineering judgment rather than on a rigorous procedure".

### 11.8 Fixture and Boundary

The cross terms depend on what the structure is attached to. If the fixture responds as the field
structure did, the laboratory's own cross terms move toward the field's.

**Flexible fixtures against a plain plate.** Rohe and co-authors compared three fixtures shaped by
topology optimization, a computed search for the best layout of material, with a plain plate, on a
small component driven by three shakers [Rohe2019]. "All three topology-optimized fixtures ended up
providing a worse strain estimate than the simple plate fixture." The fixtures had been optimized to
match static stiffness. The authors do not conclude that such fixtures are unsuitable. They conclude
that a fixture should be optimized for dynamic response, since optimizing for stiffness adds modes
that the control system struggles with. Their control was open loop: the drive was not corrected from the measured response. A related study optimized
directly for frequency response functions, obtained results it calls "quantifiably better" than a
stiff fixture's, and found that the search had many local minima [Schoenherr2018].

**Removing the fixture by calculation.** Skousen and co-authors choose shaker inputs that cancel the
effect of the fixture at the attachment points. This needs at least as many inputs as active
connection motions [Skousen2022]. The published demonstrations are numerical [Skousen2026].

**What the controls show.** Schultz and Rohe simulated six-axis table tests and found that good
agreement at the control gauges can hide a poor match inside. They call control gauges at the
corners "generally not advisable" [SchultzRohe2026].

### 11.9 Several-Shaker Sine

A sine test at several controls needs an amplitude and a phase at each. There is no coherence to
choose, because at one frequency the motions are fully related. Smallwood's 2007 results give the
phases for the least or greatest total input when the amplitudes are fixed, and apply to sine as
well as random [Smallwood2007]. They give limits on the drive and do not say which phases represent
the field.

Smallwood wrote in 2013, of sine and transient tests, that the response away from the controls "can
vary greatly with the changing phase relationships between the control variables", and that "It is
not clear how to pick the phases" [Smallwood2013]. A method for deriving them from field records was
not found in the searches recorded.

### 11.10 Damage With Several Axes at Once

Section 7.8 covers damage methods for several axes. Two published methods combine several
environments and shorten the test with the cross terms included [Aime2024, PronerMucchi2026]. A
third raises one laboratory matrix by a single factor until chosen stress and damage measures cover
a set of flights [Behling2027].

## 12. What the Software Offers

This section groups commercial and free software by what it does on the way from data to a test
specification. Each statement is the vendor's or author's own, taken from public pages, brochures,
data sheets or documentation read on 23 December 2026. No program was run. "Not found" means not
found in the documents listed for that product. A public page can leave out a feature the product
has, so it does not mean the feature is absent.

Two vendors' websites refused automated reading. HBK's product pages did, and its nCode products are
described here from two brochures that could be downloaded [HBK-VPD; HBK-GlyphWorks]. m+p
international's pages did, and one brochure hosted by a trade show was read instead [mpi-RoadLoad].

@tbl-software compares the tools that were found to turn records or spectra into a level or a test.

| Tool | Damage Test | Events Combined | Statistical Limit | Fitted Lines | SRS |
|------------------|----------|----------|----------|----------|----------|
| Siemens Simcenter Testlab | yes | yes | not found | not found; drawn by hand | yes |
| HBK nCode GlyphWorks | yes | yes | not found | not found | not found |
| Airbus DynaWorks | yes | yes | in part (Section 12.1) | not found | yes |
| Vibration Research VibrationVIEW and ObserVIEW | yes | yes | not found | not found | yes |
| Crystal Instruments EDM | yes | yes | not found | not found | yes |
| Vibrationdata (free) | yes | yes, by envelope | yes | yes | yes |
| pyYeti (free) | yes | not found | yes | not found | yes |
| FatigueDS (free) | not found; calculates the spectra | not found | not found | not found | not found |
| Visual Dynamics (free) | not found | yes, by envelope or limit | yes | yes | not checked; accepts one as input |

: Steps from data to a specification, as described in public documentation. The columns are a damage-equivalent test, several events combined, a statistical limit over a set, straight lines fitted automatically, and a shock response spectrum (SRS) from a record. {#tbl-software}

### 12.1 Statistical Limits, Envelopes and Breakpoints

A tolerance limit or an envelope (Section 4) is a ragged curve, and it becomes a specification when
a few straight lines are laid over it (Section 6.1).

**Commercial software.** A P95/50 or P99/90 limit was not found by name in the public documents of
the commercial products read. The nearest entry is in the Airbus DynaWorks product specification,
which lists tests for a normal or log-normal distribution and "Value or signal m+ns assuming a (log)
normal distribution and confidence level" [Airbus-DynaWorks-Spec, p. 5]. The same page lists "Maximum
/ mean envelope, standard deviation between curves". The document does not say
how the multiplier is chosen or whether the function is meant for a set of flight spectra. Vibration
Research's ObserVIEW has formula-based traces that take the maximum or the mean of several spectra,
and a standard deviation function that its page illustrates on a waveform [VR-MathTraces].

For breakpoints, Siemens describes a Breakpoint Table Generator in which the user places each point
with a cursor, "tracing on-top of measured data", and can then rescale the profile to a target
overall level [Siemens-Breakpoint]. Vibration Research lists "Create a breakpoint table" among the
features of its fatigue damage software and does not say how the points are chosen [VR-FDS].
Automatic fitting was not found in the commercial documents read.

**Free software.** Three free packages offer statistical limits.

- **Vibrationdata**, by Tom Irvine, is a collection of MATLAB, Python and C++ programs. One of them,
  `psd_9550`, "calculates the P95/50 level of a number of PSD functions" [Irvine-Random]. A function
  in the MATLAB package is named for the maximum predicted environment of SMC-S-016 [Irvine-MPE].
  The author states that the packages are "freely placed in the public domain and may be used for
  both academic and commercial purposes" [Irvine-Package]. No separate license file was found.
- **pyYeti** is a Python package under a three-clause BSD license [pyYeti-License]. Its statistics
  module computes one-sided and two-sided tolerance factors and limits from order statistics
  [pyYeti-Stats]. A tutorial computes a P95/50 maximum predicted level and a P99/90 qualification
  level from simulated flight data in two ways: with an assumed standard deviation of 3 dB, and with
  the normal tolerance limit [pyYeti-Tutorial].
- **Visual Dynamics**, a Python package under the MIT license, was written by maintainers of the
  project that publishes this journal and is listed for completeness, not as independent work. Its
  guide describes four limits over a set of power spectral densities or shock response spectra: the
  envelope, a distribution-free limit, the mean plus a chosen number of standard deviations, and the
  normal tolerance limit [VisualDynamics-FieldLimit].

Automatic straight lines were found in two of the three. Irvine lists programs for the "Optimum
envelope of a power spectral density function using the vibration response spectrum method"
[Irvine-Random]. The method seeks a simple input that covers the response of
single-degree-of-freedom systems to the data, without covering every narrow peak of the data itself
[Irvine1999]. A later program works on fatigue damage. It draws candidate spectra from random
coordinates, scales each until its damage covers that of the record, and keeps the one with the
least overall level. The worked example uses four points and 800 candidates and took about 75
minutes on a desktop computer [Irvine2014, pp. 3, 4]. The paper leaves statistical factors and
margins to "a separate, post-processing step" [Irvine2014, p. 2]. Visual Dynamics adds breakpoints
until the lines are within a stated overshoot or a maximum count is reached, reports the overshoot
and the area added, and adds a margin when the specification is written [VisualDynamics-FieldLimit].

**Government programs.** Statistical limits in software are not new. A NASA Marshall Space Flight
Center program of 1982 stored a "97.5 percent confidence level" spectrum for each vibration
measurement from past vehicles, scaled the stored data to a new design, and left the user to "Draw
criteria lines over predicted spectrum" [Ferebee1982, PDF pp. 5, 11]. The European Space Agency's
VibroSpec predicts a preliminary random vibration environment for panel-mounted satellite equipment
from "real spacecraft test measurements which are being processed statistically in the software".
Its page does not say which statistic is used. It is released as object code under an ESA community
license [ESA-VibroSpec].

### 12.2 Mission Synthesis and Damage Spectra

Section 7 describes mission synthesis and its two spectra, the fatigue damage spectrum (FDS) and the
extreme response spectrum (ERS). Several products offer them.

**Siemens Simcenter Testlab** has a Mission Synthesis add-in that produces random or swept sine
profiles [Siemens-Mission]. Events experienced as alternatives are combined by keeping "the maximum
damage at any frequency". Events that follow one another are added. The article works one axis at a
time and states that the point measured in the field "is where the control accelerometer would
ideally be placed" in the laboratory. It treats shocks separately. On shortening the test, it says
increases in load of 1.5 or 2 times "should be generally avoided" and increases of 10 to 25 percent
"are typically acceptable but should be verified against the actual load levels and materials of the
test article". A company blog adds an "uncertainty factor" for environmental and material variety
and a "test factor" for a limited number of specimens, without formulas [Siemens-Blog].

**HBK nCode GlyphWorks** has an option called Vibration Profile Design, formerly Accelerated
Testing. Its brochure says it creates a random or swept sine test from measured data, that several
time or frequency data sets "can be combined into representative test spectra", and that a
specification can be compared with service data. It includes a database of more than 100 profiles
from standards [HBK-VPD]. The brochures read do not describe a safety factor.

**Airbus DynaWorks** has a Test Tailoring module for a random test specification "taking into
account all shocks and vibrations situations that a system is expected to undergo during its life".
The listed functions include fatigue damage and extreme response spectra, a reduced-duration
spectrum equivalent in either one, versions of both spectra called "Randomized", and a guarantee
coefficient, which is not defined there. A graphic wizard lays out the life cycle profile. The
document names GAM EG-13, AFNOR X50-144 and MIL-STD-810 D to F, and says the functions were
developed "in cooperation with CEA CESTA" [Airbus-DynaWorks-Spec, p. 15].

**Vibration Research** offers the calculation in its VibrationVIEW control software and its
ObserVIEW analysis software. Files are weighted "by time or cycles" and combined by "sum, envelope,
or per-file envelope". The damage is calculated from the time record and converted to a test
spectrum "using Henderson-Piersol's potential damage spectrum" [VR-FDS]. ObserVIEW draws a reference
trace for judging whether the test has been shortened too far: "the default is 3x the test ERS/SRS"
[VR-FDSTest]. The page gives no basis for the factor.

**Crystal Instruments** describes an FDS function in its EDM Post Analyzer. An application note
prints the equations and tells the user to sum damage over events one axis at a time [Crystal-FDS,
pp. 4, 5]. The EDM 12.0 release notes add automatic summing over several recordings for the X, Y and
Z axes [Crystal-EDM12, p. 18].

Vibration Research and Crystal Instruments also describe a route for records with dominant tones
from rotating parts. Both take the tones out of the record with a speed signal, shorten the tones
and the remaining random vibration by damage, and combine them into a sine-on-random profile for the
controller [VR-STAG; Crystal-Catalog, p. 70]. Vibration Research says there are work-arounds when
the speed signal is missing.

**Free software.** pyYeti computes a fatigue damage equivalent spectrum from a signal for a chosen
test duration [pyYeti-FDE]. Vibrationdata has a fatigue damage spectrum with a function for deriving
a spectrum that covers a record whose level changes with time [Irvine-Standalone]. FatigueDS, from
the University of Ljubljana, computes extreme response and fatigue damage spectra for sine, swept
sine and random signals, under the MIT license [FatigueDS]. Its page does not describe turning them
into a test.

### 12.3 Shock Response Spectrum Statistics and Synthesis

For several shocks, the commercial documents read describe an envelope. Siemens shows the spectra of
three road surfaces enveloped into one [Siemens-SRS]. Vibration Research says to "envelope the SRS
traces from multiple recorded waveforms" [VR-SRS]. A tolerance limit over a set of shock spectra was
not found in the commercial documents. Among the free tools, the pyYeti tutorial says its simulated
flight data "could be for a shock response spectrum (SRS) level at some frequency"
[pyYeti-Tutorial], and the Visual Dynamics guide applies its limits to shock spectra
[VisualDynamics-FieldLimit]. Irvine's `max_envelope` program takes the envelope of a PSD or an SRS
[Irvine-Random]. The enDAQ Python library, under the MIT license, computes shock spectra and finds a
half-sine pulse whose pseudo-velocity shock spectrum envelops the input [enDAQ-Calc].

Synthesis of a pulse from a spectrum (Section 8.5) is described as a controller function:

- **Siemens** builds the pulse from wavelets, damped sines or chirps and adjusts it to the shaker's
  limits [Siemens-SRS].
- **Vibration Research** synthesizes a pulse from a specified curve, or modifies a recorded waveform
  until it meets the curve [VR-SRSControl].
- **Crystal Instruments** uses damped sines or sine beats [Crystal-Catalog, p. 31].
- **Data Physics** assigns a target SRS to each control channel of a test with several shakers and
  generates each pulse from wavelets [DataPhysics-MIMO].
- **Dewesoft** computes the spectrum during the measurement and compares it with a reference curve.
  Its page states that the software "does not perform SRS synthesis" and does not control a shaker
  [Dewesoft-SRS].

Vibrationdata includes synthesis of a time history for an SRS [Irvine-Package].

### 12.4 Tools for Several Shakers

The target of a random test with several shakers is a spectral density matrix (Section 11.1). The
makers' documents describe how a matrix is entered or imported. A tool that derives a matrix from
several field events, with a stated rule for the cross terms, was not found in the searches
recorded.

- **Siemens** takes the spectra on the diagonal from the requirement. The cross terms are "the
  Crosspowers as measured during the System ID phase", which is a run on the laboratory setup before
  the test and not a field measurement. For a three-axis shaker, the same article says how the
  specification is determined "is still a current hot topic of debate" and calls the use of the
  three single-axis spectra "the easy solution" [Siemens-MIMO].
- **Spectral Dynamics**' 2007 data sheet for its Jaguar controller defines the target by up to 100
  breakpoints, each with a spectrum value and a coherence and phase relative to other control
  channels. It also accepts a matrix from a file [SpectralDynamics-Random].
- **Data Physics** lists "SDM Matrix import from Matlab or Data Physics SignalCalc Analyzer", where
  SDM is the spectral density matrix, so a matrix measured on the company's analyzer can be carried
  to its controller [DataPhysics-MIMO]. The page does not describe combining events or adding a
  margin.
- **Crystal Instruments** sets a profile for each control channel and offers control of magnitude
  only, or of magnitude and phase [Crystal-Catalog, p. 39].

Another route is to play the recorded waveforms back. Data Physics and Crystal Instruments describe
importing recorded field data as the reference for several control channels [DataPhysics-MIMO]
[Crystal-MIMO, p. 10]. Vibration Research's replication software runs "2, 3, or 4 output drive
loops" [VR-FDR].

Three free packages from Sandia National Laboratories cover parts of the work. All are under the GNU
General Public License, version 3, and are described here only from published documents. SDynPy's
documentation lists functions that compute a matrix from time records, set its coherence and phase
while keeping the spectra, estimate the inputs needed to produce it, and write it as a specification
for the Rattlesnake controller [SDynPy]. The page states no rule for combining events and no
statistical limit. ForceFinder is for "inverse source estimation", which works back from measured
responses to the forces that would cause them, and its documentation names vibration control with
several shakers as one use [ForceFinder]. Rattlesnake is an open-source controller that takes such a
matrix as its target [Rohe2021].

### 12.5 Tools That Read and Screen Field Data

Section 3 describes the faults these tools look for.

- **Siemens** Tecware TimeEdit can "automatically detect and remove spikes from a time data trace"
  by comparing the mean and variance of small blocks. The article offers the tool for drop-outs as
  well [Siemens-Tecware].
- **HBK nCode GlyphWorks** lists drift, spike and flat-line detection in its signal option, which is
  separate from Vibration Profile Design [HBK-GlyphWorks, p. 4].
- **MTS RPC Pro**, made for road simulation, checks for spikes, saturation and limits and gives the
  user a "concise defect list" to accept or reject. It also shortens a time record to "a desired
  damage retention percentage" [MTS-RPC].
- **Airbus DynaWorks** lists a "Stationary test of vibration signal", which checks whether a record
  holds a steady level, and a marker for gaps in a measurement [Airbus-DynaWorks-Spec, pp. 4, 12].
- **Vibration Research, Data Physics and m+p international** describe cutting, joining and filtering
  records before use [VR-ObserVIEW; DataPhysics-Replication; mpi-RoadLoad].
- **IMV**'s K2+ controller can capture a signal and use it as the reference for a shock, waveform or
  random test [IMV-K2].
- **pyYeti** has functions to delete outliers, rebuild an even time base and align the clocks of
  several channels [pyYeti-DSP].

None of the documents read states how a repaired spike or a lost stretch of data changes the
spectrum calculated from it.

VISPERS, a tool suite presented by The Aerospace Corporation in 2005, joined several of these steps.
Its slides name test specification development among its uses, describe a "neural-net based anomaly
detection and identification tool" for telemetry faults and a tool for aligning records with
different clocks, and show a database of flight and test history [Bradford2005, slides 5, 7, 9, 21,
22]. NASA-STD-7001B describes it as an effort "to integrate all test databases, analytical tools
(including SEA, FEM, BEM), and scaling tools into one package" [NASA7001B, p. 4]. The three
abbreviations are methods of predicting vibration. Its present status and availability were not
found.

A tool in which a language model or other software agent derives a vibration specification from data
was not found in the searches recorded. One 2026 preprint has language models read test records and
fill in the settings of a calculation for satellite acceptance tests, with fixed checks before the
settings are used [Wu2026]. That sets up a response prediction and does not derive a specification.

## 13. Where the Published Work Stops

This section lists questions that a person writing a specification meets and that the searches
behind this survey did not find answered. The questions on several shakers were searched twice.
Section 14.4 describes the searches. Some sources were seen only as abstracts, and the reference
list says which.

### 13.1 Several Shakers

1. **What limits should coherence and phase have across flights or units?** Levels from several
   flights can be covered by a tolerance limit, as Section 4.4 describes. The same is wanted for the
   cross terms. Interval methods for coherence from repeated records exist in medical statistics,
   where Krafty and co-authors modeled heart-rate records from 108 people [Krafty2017]. Their
   intervals describe an average and not a limit for future records. Hargreaves and Underwood treat
   the error in a single coherence estimate in acoustic testing [Hargreaves2024]. Watts, Thompson
   and Harvey treat limits on the levels of several axes [Watts2024]. Smallwood's 2013 slides ask
   "How do you envelope phase?" [Smallwood2013]. A tolerance limit on coherence or phase across
   flights or units was not found in the searches recorded.

2. **Can several records be enveloped as a whole matrix, with a stated coverage?** The envelope
   would have to stay a valid matrix (Section 11) and hold for a stated share of future records.
   Each half has been published apart. An exact algorithm finds a smallest matrix that lies above a
   finite set of matrices, though the answer is not unique and has no coverage attached
   [Humeniuk2026]. A probability inequality for random matrices gives coverage, but it needs the
   true mean matrix and is loose [Malekian2024]. In vibration work, Cap, Tipton and Smallwood
   enveloped a six-axis matrix by judgment [Cap2010], Method 527.2 averages and scales [MIL810H,
   Method 527.2], and Behling and co-authors scale a laboratory matrix to be conservative over a set
   of flights, with no coverage stated [Behling2027]. An envelope of a full spectral density matrix
   with stated coverage was not found in the searches recorded.

3. **What does a margin on the matrix do to stress inside the structure?** In a linear
   structure "the response is linearly proportional to the excitation" [Smith2017, p. 1]. If every
   control is raised by the same factor, every response therefore rises by that factor (this
   article's own step from one input to several). The open case is a different factor on each control.
   The scaling that keeps coherence and phase is published, but its effect on response was not
   examined [Cap2010]. Mean-square von Mises stress is known to follow from the input matrix by a
   linear formula, which supplies the means to calculate the effect [Segalman1998]. Behling and
   co-authors work the other way, from stress and damage to one uniform factor [Behling2027]. A
   study of unequal margins and their effect on stress was not found in the searches recorded.

4. **How should a test be shortened when several axes act at once?** This question is answered in
   part. Two methods combine several environments and shorten the test with the cross terms
   included, and both have been tried on specimens [Aime2024, Aime2025, PronerMucchi2026]; the
   trials of the first are known here only from an abstract. Both treat one base moving in several
   axes and measure damage on one-mode systems. Aimé and co-authors note that "coherence and
   phase-shift cannot be both assessed" from damage, and so fix the phase [Aime2024]. An equivalent
   for many control points on a flexible structure was not found in the searches recorded, nor was
   either method found in a standard.

5. **How should a shock specification for several shakers state timing?** A shock response spectrum
   discards time: NATO's AECTP-400 lists among its limits that "Phase information and response mode
   recombination are lost" (Method 417, Annex C, 4.6, p. 373) [AECTP400-421]. A spectrum at each
   control therefore does not say whether the peaks arrive together. Seismic testing has long paired a spectrum on each axis
   with ceilings on the coherence and correlation between axes (Section 8.7) [Ibanez2008]. One
   vendor describes a control option that limits the correlation between axes [Musella2023], and one
   paper synthesizes shocks for several shakers with random delays [Zheng2023]. A 2026 review still
   asks for such rules [Dong2026]. Apart from replaying a recorded waveform, a shock specification
   that sets timing or phase between control points from field data was not found in the searches
   recorded.

6. **Where do the amplitudes and phases of a several-shaker sine test come from?** Smallwood gives
   the phases that need the least or the most drive [Smallwood2007], and later writes that the
   choice of phases is not clear [Smallwood2013] (Section 11.9). A French tailoring guide notes that
   replaying time signals at several points keeps their phases [NORMDEF0101]. A method that derives
   a sine reference for several controls from field records, or combines the phases of several
   flights, was not found in the searches recorded.

7. **How many field gauges are enough?** This question is answered in part, for a neighboring
   purpose. For estimating motion at places without gauges, Ercan and Papadimitriou require at least
   as many sensors as modes, unless prior information is supplied, and advise stopping when another
   sensor adds little information. They set no numerical threshold [Ercan2021]. Coletti, Davis and
   Schultz tie the count to the effective rank of the system, "the number of variables required to
   resolve the system's state", which they say is often much lower than the number of response
   locations of interest [Coletti2025]. In their base-motion case that rank is set by 6 inputs against
   60 modes; in their acoustic case the independent loads outnumber the modes. Beale and Ennis list the question for several-shaker tests as open
   [BealeEnnis2025]. A count, or a rule in decibels, for the gauges that define a several-shaker
   specification was not found in the searches recorded.

8. **Can the laboratory's cross terms stand in for the field's?** The substitution is proposed and
   used [Schultz2019, SchultzNelson2022, Hale2026]. The support for it is a simulated plate
   [Schultz2019]. One set of table tests points the other way: for five of eight ways of deriving
   the input, including the coherence and phase from the field gave the closest match to field
   responses [JacobsOMalley2017]. Beale and Ennis list the question as open [BealeEnnis2025]. A
   measured comparison of laboratory cross terms with field cross terms, and statistics of cross
   terms between units, were not found in the searches recorded.

### 13.2 One Shaker

**Gap length.** Field records lose samples, and the engineer must decide whether a record is still
usable. For shock, Patterson and co-authors state that no guideline says when a drop-out is short
enough or far enough from the peak [Patterson2023] (Section 3.4). For shock records cut short by
telemetry loss, one thesis calls a record lost before 20 percent of its action time practically
unusable, and its conclusion says to discard one lost before 40 percent [Stebbins2016]. For random
vibration, a simulated
truss study found that losing 0.5 percent of samples at random affected the spectrum about as much
as 5 to 10 percent added noise, and its authors call for further work before a quantitative judgment
[Nagayama2006]. Beyond that thesis, a tolerable gap length or missing share for specification work was
not found in the searches recorded.

**What filling a gap does to damage.** The effect of lost samples on the spectrum is published
[Sujbert2015, Damaschke2024], as is an estimator of coherence with missing data [Haley2021]. The
effect of each way of handling gaps on kurtosis or on a fatigue damage spectrum was not found in the
searches recorded.

**Gaps that favor loud moments.** Telemetry may fail when vibration is highest. The published
unbiased estimates assume the reverse, "that the validity of the samples is independent of the
values of the observed process" [Damaschke2024]. A treatment of vibration records whose loss depends
on level was not found in the searches recorded.

**Agreement of positive and negative shock spectra.** Comparing the two is a standard check on a
shock record. Method 516.8 says that the two "should be very similar in nature" [MIL810H, Method
516.8, Annex A, 1.4], and Method 517.3 looks for agreement between them in pyroshock data [MIL810H,
Method 517.3, Annex A]. Neither gives a figure. A published tolerance in decibels was not found in
the searches recorded.

**Sine or narrowband random.** The two need different specifications and can look alike in a
spectrum. Section 9.1 gives the published checks. One of them puts a number on the scatter of the
peaks, which is 0 for a pure sine and 0.5227 for narrowband random, and becomes unreliable when the
tone is small against the random part [JohnsonCap2018]. A value between the two at which to decide
was not found in the searches recorded.

## 14. Limits of This Survey

### 14.1 What Was Read

The reference list holds 195 entries. Of these, 35 were read in full, 139 in part, 18 as an
abstract, a catalog entry or a store page only, 2 at second hand, and 1 by title only. Most entries
read in part are standards and long reports, of which the passages cited were read. The reference
list gives the extent for each one.

These are known here only through another document, a reading note or a search extract, and the text
should be read with that in mind:

- Daborn's thesis and papers on the buzz test, through Schultz and through Schultz and Avitabile.
- IEEE 344, through a 2008 presentation. The figures of about 0.5 and 0.3 are that presentation's.
- Boore's paper on spectra for every horizontal direction, through reading notes made from a free
  copy.
- GAM EG-13, the French papers of 1977 and 1984 on the damage method, and a 2006 note on three-axis
  tests, through NORMDEF 0101, Halfpenny and other later documents.

Several journal papers were available only as abstracts, among them the 2025 experiments on the
multi-axis damage spectrum of Aimé and co-authors, the full version of Proner and Mucchi's
multi-input spectrum, the paper by Zheng and co-authors on shock control with several shakers, the
paper by Hargreaves and Underwood on confidence limits for coherence, and the original paper on the
Vold-Kalman filter. A closed 2026 journal paper by Behling and co-authors (doi:10.2514/1.A36745) was
not read and bears on questions 2 and 3 of Section 13.1.

### 14.2 What Was Not Obtained

- The current edition of the NATO guidance, AECTP-240.
- Lalanne's five volumes, of which only the existence and title were checked.
- The 2006 edition of the handbook on data acquisition and analysis, IEST-RD-DTE012.2, which is
  sold.
- RTCA/DO-160G, IEEE 344, and the full text of IEC 60068-2-64, ISO 16750-3, ASTM D4728 and ASTM
  D4169.
- GAM EG-13 itself. DEF STAN 00-35, MIL-STD-1540D and MIL-HDBK-340A were not read.

Some sites refused automated reading: HBK's product pages and those of m+p international, so "not
found" for those two vendors in Section 12 rests on brochures; the publisher of the 2025 paper by
Aimé and co-authors, which is listed as open access; the repository of the University of Salford; and the publisher of Smallwood's 1994 paper.
Records for documents on some NASA, ISO and U.S. Nuclear Regulatory Commission pages could not be
checked for the same reason.

### 14.3 Editions and Copies Used

- **MIL-STD-810H** is cited throughout from the text with Change 1, 18 May 2022, by method,
  paragraph and page.
- **AECTP-200** is Edition 3 (2006), **AECTP-400** is Edition 3 and **AECTP-600** is Edition 2
  (2007). The first two are superseded.
- **NORMDEF 0101** is the draft, marked "PR", of July 2009, in French. Statements from it are
  translated.
- **The 1994 handbook** [Himelblau1994], MIL-STD-1540C, the 1974 paper by Smallwood and Nord and
  some older reports were read from scans turned into text by machine, which can misread digits.
- **IEC 60068-2-64** was read as a preview of edition 2.1, and **ISO 16750-3** as the catalog entry
  of the 2023 edition and a free sample of the 2012 edition. The IEC list shows a newer 2026 edition
  of the first, which was not read.
- Several papers were read as free manuscripts and not in their published form; the reference list
  links the copy read.
- Vendors' and authors' pages in Section 12 were read on 23 December 2026 and can change.

### 14.4 The Searches Behind "Not Found"

The searches were made in two rounds over open sources, the second on 23 December 2026 in general
web search, OpenAlex, OSTI, NASA's technical reports server and arXiv. The Defense Technical
Information Center was not searched directly, and no subscription database was used. A few further
web searches were made for single points while the sections were written. @tbl-searches says what
lies behind each "not found".

| Statement | Section | Basis |
|--------------------------|------|---------------------|
| No limit on gap length or missing share, apart from one thesis on shock records cut short; no study of gap treatment and kurtosis or damage; no decibel tolerance between positive and negative shock spectra | 3, 13 | Second round, and one more web search on gaps with kurtosis or damage |
| No timing tolerance for a specification; no request to record gaps with the data | 3 | The passages read, with no search of its own |
| No open procedure from finite element random response, or from system-test responses, to a specification | 5 | First round |
| No document that restates coverage after smoothing, or reconciles the 6 dB and 9.9 dB additions | 5, 6 | The documents named there, and one web search for each |
| No damage method for several shakers on a flexible article | 7, 13 | Second round |
| No shock specification for several shakers with timing | 8, 13 | Second round |
| No threshold for calling a tone a sine; no phase error figure for order tracking | 9, 13 | Both rounds |
| No rule for choosing or shortening segments for several shakers | 10 | One search of the U.S. Department of Energy's report database and five on the open web |
| No other worked procedure in a standard; no several-shaker sine reference from field records | 11, 13 | Both rounds; MIL-STD-810H and a superseded AECTP-400 were read |
| Features not found in software; no software agent that derives a specification | 12 | The public documents listed for each product; second round |
| No limit on coherence or phase; no matrix envelope with coverage; no study of unequal margins; no count of gauges | 13 | Second round, partly from abstracts |

: The searches behind each "not found". {#tbl-searches}

### 14.5 Statements Without a Source

Three statements are this article's own reasoning, and no source was found for them. Each is marked
in the text with what was searched. Numbers marked as this article's arithmetic can be repeated from
the figures given beside them. Comparisons between documents, such as those in @tbl-sources and
@tbl-practice, are drawn from the documents cited in the same section.

## How This Was Made

AI tools were used in this work. The literature search, the reading of the sources and the checking
of the records, the arithmetic and the drafting of the text were done with Claude Code, an AI coding
assistant running Anthropic's Claude Opus and Claude Fable models, under Kevin Cross's direction. The author is
responsible for every word and number.

## Acknowledgments

This survey rests on work that others made public. Much of the published work on deriving levels
from field records, on shock synthesis and on tests with several shakers comes from Sandia National
Laboratories, and is credited to its authors: Smallwood, Cap, Edwards, Heitman, Sisemore, Hunter,
Nelson, Jacobs-O'Malley, Schultz, Rohe, Mayes and their co-authors. NASA, the U.S. Department of
Defense and the NATO and French standards bodies publish their standards and handbooks without
charge. The damage methods owe most to Lalanne and the French tradition, and their extension to
several axes to Aimé and co-authors and to Proner, Mucchi and D'Elia. Tom Irvine's Vibrationdata
site hosts several of the free copies read here.

## References

The key in brackets is the one used in the text. Each entry says how far the source was read.
"Record not checked" means that the entry was matched only to the document itself or to another
list, and not to a separate catalog record.

::: {style="overflow-wrap: anywhere"}

- [Abdullah2004a] S. Abdullah, J. R. Yates, J. A. Giacomin, "A Mission Synthesis Algorithm for
  Editing Variable Amplitude Fatigue Signals," 2004 (publisher mark on the paper: EMAS).
  <https://bura.brunel.ac.uk/handle/2438/1463>. Read in part.
- [Abdullah2004b] S. Abdullah, J. A. Giacomin, J. R. Yates, "A Mission Synthesis Algorithm for
  Fatigue Damage Analysis," Proceedings of the Institution of Mechanical Engineers, Part D: Journal
  of Automobile Engineering 218(3), 243-258, 2004, doi:10.1243/095440704322955786. Free manuscript:
  <https://bura.brunel.ac.uk/handle/2438/1436>. Read in part.
- [Abdullah2008] S. Abdullah, "Extraction of Fatigue Damaging Events from Road Spectrum Loadings
  Using the Wavelet-Based Fatigue Data Editing Algorithm," Structural Durability & Health Monitoring
  4(4), 181-197, 2008. <https://file.techscience.com/files/sdhm/2008/v4n4/sdhm.2008.004.181.pdf>. Read
  in part.
- [AC21-16G] U.S. Federal Aviation Administration, AC 21-16G, 22 June 2011.
  <https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_21-16G.pdf>. Read in full. Record
  not checked.
- [AchatzVanBaren2014] T. Achatz, J. VanBaren, "Using Fatigue Damage Spectrum for Accelerated
  Testing with Correlation to End-Use Environment," ASTR 2014.
  <https://vibrationresearch.com/wp-content/uploads/2018/04/ASTR-2014-FDS-Paper.pdf>. Read in full.
  Record not checked.
- [AECTP200] NATO, AECTP-200 Edition 3, "Environmental Conditions," January 2006 (Leaflets 2410 and
  2410/1, and the Category 240 leaflets on data).
  <https://everyspec.com/NATO/NATO-AECTP/AECTP-200-3_3976/>. Read in part.
- [AECTP400-421] NATO, AECTP-400 Edition 3, Method 417, Annex C (shock response spectrum), and Method
  421, multi-exciter testing (superseded edition). Read in part. Record not checked.
- [AECTP600] NATO, AECTP-600 Edition 2, "The Ten Step Method for Evaluating the Ability of Materiel
  to Meet Extended Life Requirements and Role and Deployment Changes," April 2007, Annex D,
  Leaflet 606. <https://everyspec.com/NATO/NATO-AECTP/AECTP-600-2_3974/>. Read in part.
- [Aime2024] M. Aimé, A. Banvillet, L. Khalij, E. Pagnacco, E. Chatelet, R. Dufour, "Multiaxial
  test-tailored vibration specifications: process overview," ISMA 2024, pp. 747-758.
  <https://past.isma-isaac.be/downloads/isma2024/proceedings/Contribution_118_proceeding_3.pdf>. Read
  in full. Record not checked.
- [Aime2024b] M. Aimé, A. Banvillet, L. Khalij, E. Pagnacco, E. Chatelet, R. Dufour, "A framework
  proposal for new multiaxial fatigue damage and extreme response spectra in random vibrations
  frequency analysis," Mechanical Systems and Signal Processing 213, 111338, 2024.
  doi:10.1016/j.ymssp.2024.111338. Abstract only.
- [Aime2025] M. Aimé, A. Banvillet, L. Khalij, E. Pagnacco, E. Chatelet, R. Dufour, "Experimental
  evaluation of multiaxial test-tailored specifications based on Fatigue Damage multi-Spectra,"
  International Journal of Fatigue 191, 108702, 2025, doi:10.1016/j.ijfatigue.2024.108702. Abstract
  only.
- [Airbus-DynaWorks-Spec] Airbus Defence and Space (2023). DynaWorks product specifications, Ed
  7.9.4.0, August 2023. <https://mediaassets.airbus.com/pm_38_687_687332-be83xyi13a.pdf>. Read in
  part.
- [Altair-HyperLife] Altair (2026). HyperLife 2026 documentation: Load History Overview.
  <https://help.altair.com/hwdesktop/hlife/topics/fatigue/load_histories_r.htm>. Read in part.
- [Andersen2008] P. Andersen, R. Brincker, C. Ventura, R. Cantieni, "Modal Estimation of Civil
  Structures Subject to Ambient and Harmonic Excitation," IMAC-XXVI, 2008.
  <https://vbn.aau.dk/ws/files/16545033/Modal_Estimation_of_Civil_Structures_Subject_to_Ambient_and_Harmonic_Excitation>.
  Read in part. Record not checked.
- [Angeli2016] A. Angeli, "Mission synthesis of sine-on-random excitations for accelerated vibration
  qualification testing," master's thesis, University of Bologna, academic year 2014/2015,
  deposited 2016. <https://amslaurea.unibo.it/id/eprint/9759/>. Read in part.
- [Angeli2018] A. Angeli, B. Cornelis, M. Troncossi, "Synthesis of Sine-on-Random vibration profiles
  for accelerated life tests based on fatigue damage spectrum equivalence," Mechanical Systems and
  Signal Processing 103, 340-351, 2018. doi:10.1016/j.ymssp.2017.10.022. Abstract:
  <https://cris.unibo.it/handle/11585/611728>. Abstract only.
- [ASTM-D4169] ASTM International, D4169-23e1, "Standard Practice for Performance Testing of
  Shipping Containers and Systems." <https://store.astm.org/d4169-23e01.html>. Store page only.
- [ASTM-D4728] ASTM International, D4728-17(2026), "Standard Test Method for Random Vibration
  Testing of Shipping Containers." <https://store.astm.org/d4728-17r26.html>. Store page only.
- [Baghi2016] Q. Baghi, G. Métris, J. Bergé, B. Christophe, P. Touboul, M. Rodrigues, "Gaussian
  regression and power spectral density estimation with missing data: The MICROSCOPE space mission
  as a case study," Physical Review D 93, 122007, 2016, doi:10.1103/PhysRevD.93.122007.
  <https://arxiv.org/abs/1608.08530>. Read in part.
- [Barrett1963] R. E. Barrett, "Techniques for Predicting Localized Vibratory Environments of Rocket
  Vehicles," NASA TN D-1836, October 1963.
  <https://ntrs.nasa.gov/api/citations/19630012009/downloads/19630012009.pdf>. Read in part.
- [BealeEnnis2025] C. H. Beale, B. L. Ennis, "Understanding MIMO Specification and Test Parameter
  Effects," IMAC XLIV, January 2026, SAND2025-11881C, OSTI 3943119.
  <https://www.osti.gov/biblio/3943119>. Read in part.
- [Behling2027] M. Behling, B. Bahr, M. S. Allen, R. Mayes, W. DeLima, "Damage Metric-Based
  Vibration Testing of a Rocket Component," KCNSC-614-8417, for IMAC-XLV, February 2027.
  OSTI 17428868. <https://www.osti.gov/servlets/purl/17428868>. Read in part.
- [Benasciutti2016] D. Benasciutti, F. Sherratt, A. Cristofori, "Recent developments in frequency
  domain multi-axial fatigue analysis," International Journal of Fatigue 91, 397-413, 2016.
  doi:10.1016/j.ijfatigue.2016.04.012. Preprint: <https://sfera.unife.it/handle/11392/2359138>. Read
  in part.
- [Boore2010] D. M. Boore, "Orientation-Independent, Nongeometric-Mean Measures of Seismic Intensity
  from Two Horizontal Components of Motion," Bulletin of the Seismological Society of America
  100(4), 1830-1835, 2010, doi:10.1785/0120090400. Known at second hand.
- [Bradford2005] K. Bradford, J. Seidel, J. Jensen, M. Boeck. Vibroacoustic Launch Analysis using
  VISPERS: Overview and Demonstration. 2005 Thermal and Fluids Analysis Workshop.
  <https://tfaws.nasa.gov/TFAWS05/Website/files/AppliedFluidDynamicsPaperSession/TFAWS2005_KBradford_AFD.pdf>.
  Read in full.
- [Cap2008] J. S. Cap, "A Study of the Conservatism of Maxi-Max ASDs in the Analysis of Transient
  Random Environments Using Rainflow Fatigue Analysis," SAND2008-3482C, 2008 (slides).
  <https://www.osti.gov/servlets/purl/1143335>. Read in full.
- [Cap2010] J. S. Cap, D. G. Tipton, D. O. Smallwood, "The Derivation of Random Vibration
  Specifications from Field Test Data for Use with a Six Degree-of-Freedom Shaker Test," 80th Shock
  and Vibration Symposium, October 2009, SAND2010-0918C, OSTI 1121914.
  <https://www.osti.gov/biblio/1121914>. Read in full.
- [Cap2014] J. S. Cap, M. C'de Baca, T. J. Skousen, "The Derivation of Maximum Predicted
  Environments for Externally Carried Stores using a Small Number of Flight Tests," SAND2014-1505C,
  84th Shock and Vibration Symposium, 2013. <https://www.osti.gov/servlets/purl/1140892>. Read in
  part.
- [Cap2019] J. S. Cap, "A Tutorial on Analysis Techniques for Deriving Mechanical Shock and
  Vibration Environmental Specifications from Field Data," SAND2019-12595C, Sandia National
  Laboratories, 2019 (IMAC-XXXVIII). <https://www.osti.gov/servlets/purl/1642883>. Read in part.
- [CapCdeBaca2015] J. S. Cap, M. K. C'de Baca, "The Derivation of Appropriate Laboratory Vibration
  Test Durations and Number of Shock Hits from Non-Stationary Field Test Data," SAND2015-8484C
  (slides), 86th Shock and Vibration Symposium, 2015. <https://www.osti.gov/servlets/purl/1328141>.
  Read in part.
- [CapHensley2004] J. S. Cap, D. P. Hensley, "An automated approach to identifying sine-on-random
  content from short duration aircraft flight operating data," SAND2004-2865C, 75th Shock and
  Vibration Symposium, 2004. OSTI 952823. <https://www.osti.gov/biblio/952823>. Abstract only.
- [CapSmallwood1997] J. S. Cap, D. O. Smallwood, "A Methodology for Defining Shock Tests Based on
  Shock Response Spectra and Temporal Moments," SAND97-1480C, 68th Shock and Vibration
  Symposium, 1997. <https://www.osti.gov/servlets/purl/548713>. Read in full.
- [CCSDS133] CCSDS, Space Packet Protocol, CCSDS 133.0-B-2. <https://ccsds.org/Pubs/133x0b2e2.pdf>.
  Read in part.
- [CFR178.608] 49 CFR 178.608, "Vibration Standard."
  <https://www.law.cornell.edu/cfr/text/49/178.608>. Read in full.
- [Chavanne2026] C. Chavanne, "Asymptotically-unbiased nonparametric estimation of the power
  spectral density from uniformly-spaced data with missing samples," Advances in Statistical
  Climatology, Meteorology and Oceanography 12(1), 59-72, 2026, doi:10.5194/ascmo-12-59-2026. Read
  in part.
- [Cho2010] D. H. Cho, "Evaluation of Vibration Test Severity by FDS and ERS," ISMA 2010, pp.
  1725-1736. <https://past.isma-isaac.be/downloads/isma2010/papers/isma2010_0128.pdf>. Read in part.
  Record not checked.
- [CINEG01] CIN-EG01, Edition 1, 1999, in French (tailoring guide).
  <http://www.aste.asso.fr/wp-content/uploads/cineg01.pdf>. Read in part. Record not checked.
- [Coletti2025] K. Coletti, R. B. Davis, R. Schultz, "Structural response reconstruction using a
  system-equivalent singular vector basis," Mechanical Systems and Signal Processing 227, 112374,
  2025, doi:10.1016/j.ymssp.2025.112374, OSTI 2512451. <https://www.osti.gov/biblio/2512451>. Read in
  part.
- [Coletti2026] K. Coletti, R. B. Davis, R. Schultz, "Pareto-optimal target definition for
  multi-axis random vibration testing," Mechanical Systems and Signal Processing 249, 114075, 2026,
  doi:10.1016/j.ymssp.2026.114075, OSTI 3023856. <https://www.osti.gov/biblio/3023856>. Read in part.
- [Cross2026-002] K. Cross, "Shock Testing With Several Shakers: A Survey of Published Methods and
  Measurements," Hertzforge Journal 1, 2026-002, version 1, 2026, doi:10.5281/zenodo.24252817. Read in part.
- [Cross2026-020] K. Cross, "Multi-Shaker Time Waveform Replication: What Is Published, and Where It
  Stops," Hertzforge Journal 1, 2026-020, version 1, 2026, doi:10.5281/zenodo.24666983. Read in part.
- [Crystal-Catalog] Crystal Instruments (2021). Catalog 2021.
  <https://static1.squarespace.com/static/5230e9f8e4b06ab69d1d8068/t/60b2bbb763c4315e5ecd17e1/1622326212770/Catalog+2021.pdf>.
  Read in part.
- [Crystal-EDM12] Crystal Instruments (2024). EDM 12.0 Release Notes.
  <https://static1.squarespace.com/static/5230e9f8e4b06ab69d1d8068/t/66fefe79a939a42e43c68917/1727987326127/EDM+12.0+Release+Notes+(all).pdf>.
  Read in part.
- [Crystal-FDS] P. Kanugovi (2024). Fatigue Damage Spectrum. Crystal Instruments Application Note
  089, May 15, 2024.
  <https://static1.squarespace.com/static/5230e9f8e4b06ab69d1d8068/t/66465e8670f9ba62eef4e263/1715887750484/Fatigue+Damage+Spectrum+2024.pdf>.
  Read in full.
- [Crystal-MIMO] Crystal Instruments (2021). Multiple-Input Multiple-Output (MIMO) Vibration Control
  System, brochure. <https://crystalinstruments.squarespace.com/s/MIMO-Brochure-91.pdf>. Read in part.
- [Daborn2014] P. M. Daborn, "Smarter Dynamic Testing of Critical Structures," PhD thesis,
  University of Bristol, 2014, EThOS 683391. Known at second hand.
- [Damaschke2024] N. Damaschke, V. Kühn, H. Nobach, "Bias-free estimation of the covariance function
  and the power spectral density from data with missing samples including extended data gaps,"
  EURASIP Journal on Advances in Signal Processing 2024:17, doi:10.1186/s13634-024-01108-4. Read in
  part.
- [DataPhysics-MIMO] Data Physics (2026). Multi-Shaker Vibration Controllers, 900 Series.
  <https://dataphysics.com/products/vibration-controllers/multi-shaker-vibration-control/>. Read in
  part.
- [DataPhysics-Replication] Data Physics (2026). Time History Replication Control.
  <https://dataphysics.com/products/vibration-controllers/time-history-replication-control/>. Read in
  part.
- [DElia2022] G. D'Elia, E. Proner, E. Mucchi, "Accelerated random fatigue testing by means of a
  tri-axial electrodynamic shaker: solutions for combing the multiple test specifications," ISMA
  2022, pp. 1224-1232 ("combing" as printed).
  <https://past.isma-isaac.be/downloads/isma2022/proceedings/Contribution_436_proceeding_3.pdf>. Read
  in full. Record not checked.
- [DerKiureghian1991] A. Der Kiureghian, A. Neuenhofer, "A Response Spectrum Method for
  Multiple-Support Seismic Excitations," UCB/EERC-91/08, 1991.
  <https://nehrpsearch.nist.gov/static/files/NSF/PB93114536.pdf>. Abstract only.
- [Dewesoft-SRS] Dewesoft (2026). Shock Response Spectrum.
  <https://dewesoft.com/applications/shock-response-spectrum>. Read in part.
- [Dong2026] H. Dong, Y. Zhang, B. Yan, Y. Ma, "Recent Advances in Multiaxial Shock/Vibration
  Environment Simulation and Damage Evaluation for Aircraft," Aerospace 13(8), 722, 2026,
  doi:10.3390/aerospace13080722 (p. 33). Read in part.
- [Edwards2014] T. S. Edwards, "Probability of Future Observations Exceeding One-Sided, Normal,
  Upper Tolerance Limits," Journal of Spacecraft and Rockets 52(2), 622-625, 2015,
  doi:10.2514/1.A33029; read as the manuscript SAND2014-3537J, 2014.
  <https://www.osti.gov/servlets/purl/1143180>. Read in full.
- [ElRatal2005] W. El-Ratal, M. Bennebach, X. Lin, R. Plaskitt, "Fatigue Life Modelling and
  Accelerated Tests for Components under Variable Amplitude Loads," in Fatigue Testing and Analysis
  Under Variable Amplitude Loading Conditions, ASTM International, pp. 349-366, 2005,
  doi:10.1520/STP11315S. Abstract only.
- [enDAQ-Calc] Mide Technology (2026). endaq.calc documentation.
  <https://docs.endaq.com/projects/endaq/en/latest/endaq/calc.html>; license
  <https://github.com/MideTechnology/endaq-python/blob/main/LICENSE>. Read in part.
- [Ercan2021] T. Ercan, C. Papadimitriou, "Optimal Sensor Placement for Reliable Virtual Sensing
  Using Modal Expansion and Information Theory," Sensors 21(10), 3400, 2021, doi:10.3390/s21103400.
  Read in part.
- [ESA-VibroSpec] European Space Agency (2025, updated 2026-01-15). VibroSpec v.2.1. European Space
  Software Repository. <https://essr.esa.int/project/vibrospec-v-2-1>. Read in full.
- [FatigueDS] Ladisk, University of Ljubljana (2026). FatigueDS project page.
  <https://github.com/ladisk/FatigueDS>. Read in part.
- [Ferebee1982] R. C. Ferebee. Application of a Computerized Vibroacoustic Data Bank for Random
  Vibration Criteria Development. NASA TP-1998, March 1982. NTRS 19820012364.
  <https://ntrs.nasa.gov/citations/19820012364>. Read in part.
- [ForceFinder] National Technology & Engineering Solutions of Sandia (2025). ForceFinder Theory and
  Programming Interface Documentation.
  <https://sandialabs.github.io/forcefinder/theory_api_documentation_intro.html>; license
  <https://github.com/sandialabs/forcefinder/blob/main/LICENSE>. Read in part.
- [GSFC7000B] NASA Goddard Space Flight Center, GSFC-STD-7000B, "General Environmental Verification
  Standard (GEVS) for GSFC Flight Programs and Projects," 28 April 2021.
  <https://standards.nasa.gov/system/files/tmp/GSFC-STD-7000B_Approved_Admn%20Ext.pdf>. Read in part.
- [Hale2026] M. T. Hale, W. A. Barber, J. A. Davis, "Application of the Impedance Matched Multi-Axis
  Testing Theme of Smart Dynamic Testing," Dynamic Environments and Durability Testing, 2026, Vol.
  7, pp. 1-12, doi:10.13052/rp-9788743814184a01.
  <https://www.riverpublishers.com/pdf/ebook/chapter/RP_9788743814184C1.pdf>. Read in part.
- [Haley2021] C. Haley, "Missing-Data Nonparametric Coherency Estimation," IEEE Signal Processing
  Letters 28, 1704-1708, 2021, doi:10.1109/LSP.2021.3105926.
  <https://www.osti.gov/pages/servlets/purl/1864146>. Read in full.
- [Halfpenny] A. Halfpenny, "Accelerated Vibration Testing Based on Fatigue Damage Spectra," nCode
  International, 10 pp., no venue or date printed.
  <https://www.vibrationdata.com/tutorials_alt/fatigue_damage_spectra.pdf>. Read in full. Record not
  checked.
- [Hargreaves2024] J. A. Hargreaves, M. Underwood, "Confidence limits for coherence: toward a better
  understanding of its use as a diffuse field metric for quantifying the quality of Direct Field
  Acoustic Noise (DFAN) Testing systems," 2024.
  <https://salford-repository.worktribe.com/output/3243565>. Abstract only.
- [HBK-GlyphWorks] Hottinger Brüel & Kjær (2024). nCode GlyphWorks brochure.
  <https://print.hbkworld.com/wp-content/uploads/sites/49/2024/05/nCode20Glyphworks20brochure20A4.pdf>.
  Read in full.
- [HBK-VPD] Hottinger Brüel & Kjær (2024). nCode GlyphWorks Vibration Profile Design. Link:
  <https://assets.hbkworld.com/adobe/assets/deliver/urn:aaid:aem:b360a51f-47e1-4499-8197-6c810620e278/nCode-GlyphWorks-vibration-profile-design.pdf>.
  Read in full.
- [Heitman2016] C. Heitman, V. Babuska, J. S. Cap, J. Reid, "Development of a Single Input Multiple
  Output (SIMO) Input Derivation Algorithm for Oscillatory Decaying Shocks," SAND2016-3995C, 2016.
  <https://www.osti.gov/servlets/purl/1365337>. Read in part.
- [Heitman2020] C. Heitman, "Computing the Maximum Expected Environment of a Small Data Set,"
  SAND2020-4662C, 90th Shock and Vibration Symposium. <https://www.osti.gov/servlets/purl/1781769>.
  Read in part.
- [HeitmanCap2019] C. Heitman, J. S. Cap, "Derivation of Shaker Shock Input of an Oscillatory
  Decaying Shock to Optimize High Frequency SRS," SAND2019-1566C, 2019.
  <https://www.osti.gov/servlets/purl/1639221>. Read in part.
- [Himelblau1994] H. Himelblau, J. H. Wise, A. G. Piersol, M. R. Grundvig, Handbook for Dynamic Data Acquisition and Analysis, IES Recommended Practice 012.1 (IES-RP-DTE012.1), Institute of Environmental Sciences, 1994. <https://ntrs.nasa.gov/citations/20060042277>. Read in part.
- [Hoelzl2022] C. A. Hoelzl, V. Dertimanis, L. Ancu, A. Kollros, E. Chatzi, "Vold-Kalman Filter
  Order tracking of Axle Box Accelerations for Railway Stiffness Assessment,"
  arXiv:2209.12899, 2022. <https://arxiv.org/abs/2209.12899>. Read in part.
- [Humeniuk2026] A. Humeniuk, G. Jarry-Bolduc, P. Pascua, N. Williams, "An algorithm to exactly
  compute minimal upper bounds in the Loewner order," arXiv:2606.18173, 2026.
  <https://arxiv.org/abs/2606.18173>. Read in part.
- [Hunter2018] N. F. Hunter, K. R. Cross, G. Nelson, "The Cross Spectrum in Multiple Input Multiple
  Response Vibration Testing," Topics in Modal Analysis and Testing, Volume 9, IMAC XXXVI, pp.
  91-102, 2018, doi:10.1007/978-3-319-74700-2_10, SAND2017-11431C, OSTI 1479219.
  <https://www.osti.gov/biblio/1479219>. Read in full.
- [Hunter2018slides] N. F. Hunter, K. R. Cross, G. Nelson, "The Cross Spectrum in Multiple Input
  Multiple Response Vibration Testing," slides, SAND2018-1341C, 2018.
  <https://www.osti.gov/biblio/1513757>. Read in part.
- [Ibanez2008] P. Ibanez (ANCO Engineers), "IEEE-344 Shake Table Coherence and Correlation Limits,"
  presentation at a U.S. Nuclear Regulatory Commission public hearing, 9 December 2008, ML083500034.
  <https://www.nrc.gov/docs/ML0835/ML083500034.pdf>. Read in full. Record not checked.
- [IEC60068-2-64] IEC, IEC 60068-2-64, "Environmental Testing, Part 2-64: Tests, Test Fh: Vibration,
  Broadband Random and Guidance," edition 2.1. Free preview:
  <https://www.vde-verlag.de/iec-normen/preview-pdf/info_iec60068-2-64%7Bed2.1%7Db.pdf>. Read in part.
  Record not checked.
- [IEST-RD012.2] IEST, IEST-RD-DTE012.2, Handbook for Dynamic Data Acquisition and Analysis,
  August 2006. Catalog page only.
- [IMV-K2] IMV (2026). K2+ product page.
  <https://we-are-imv.com/en/business/products/item/vibrationtest-k2plus/>. Read in part.
- [IRIG106-11] Range Commanders Council, IRIG Standard 106-17, Chapter 11, July 2017.
  <https://irig106.org/docs/106-17/chapter11.pdf>. Read in part.
- [Irvine-MPE] T. Irvine (2012). Vibration Testing & Analysis Standard References. Vibrationdata
  blog, June 22, 2012. <https://blog.vibrationdata.com/2012/06/22/vibration-test-standards/>. Read in
  part.
- [Irvine-Package] T. Irvine (2026). Vibrationdata Matlab Signal Analysis & Structural Dynamics
  Package, November 21, 2026. <https://tom306.substack.com/p/vibrationdata-matlab-signal-analysis>.
  Read in full.
- [Irvine-Random] T. Irvine (2026). Random Vibration & Power Spectral Density Page.
  <http://www.vibrationdata.com/random.htm>. Read in full.
- [Irvine-Standalone] T. Irvine (2026). Vibrationdata Matlab Stand-alone Executable GUI Package,
  updated December 18, 2026.
  <https://blog.vibrationdata.com/2022/09/28/vibrationdata-matlab-stand-alone-executable-gui-package/>.
  Read in part.
- [Irvine1999] T. Irvine. Enveloping Data via the Vibration Response Spectrum. October 11, 1999.
  <https://www.vibrationdata.com/tutorials_alt/envelope.pdf>. Read in part.
- [Irvine2007] T. Irvine, "A Fatigue Equivalence Method for Enveloping Nonstationary Random
  Vibration," 12 December 2007.
  <http://www.vibrationdata.com/tutorials_alt/enveloping_nonstationary.pdf>. Read in full. Record not
  checked.
- [Irvine2010] T. Irvine, "Deriving a Random Vibration Maximum Expected Level with Consideration for
  Kurtosis," Revision C, 14 October 2010.
  <http://www.vibrationdata.com/tutorials_alt/envelope_kurtosis.pdf>. Read in part. Record not
  checked.
- [Irvine2012] T. Irvine, "Extracting Sine Tones from a Power Spectral Density," 16 October 2012.
  <http://www.vibrationdata.com/tutorials_alt/extract_sine_tones.pdf>. Read in full. Record not
  checked.
- [Irvine2014] T. Irvine. Optimized PSD Envelope for Nonstationary Vibration, Revision A. July
  2, 2014. <https://www.vibrationdata.com/tutorials2/optimize_psd_fds.pdf>. Read in part.
- [IrvineSineRandom] T. Irvine, "Sine and Random Vibration Equivalent Damage," Revision B, 17
  June 2017. <http://www.vibrationdata.com/tutorials_alt/sr_damage.pdf>. Read in part. Record not
  checked.
- [ISO16750-3] ISO, ISO 16750-3:2023, "Road Vehicles: Environmental Conditions and Testing for
  Electrical and Electronic Equipment, Part 3: Mechanical Loads."
  <https://www.iso.org/standard/77579.html>. Catalog entry only.
- [ISO16750-3-2012] ISO, ISO 16750-3:2012, "Road Vehicles: Environmental Conditions and Testing for
  Electrical and Electronic Equipment, Part 3: Mechanical Loads." Free sample:
  <https://cdn.standards.iteh.ai/samples/58049/7b18ead72b7f4b4e97f72f4b8fd8d185/ISO-16750-3-2012.pdf>.
  Read in part. Record not checked.
- [Jacobsen2007] N.-J. Jacobsen, P. Andersen, R. Brincker, "Eliminating the Influence of Harmonic
  Components in Operational Modal Analysis," IMAC-XXIV as cited by the repository, 2007.
  <https://vbn.aau.dk/ws/files/12782252/Eliminating_the_Influence_of_Harmonic_Components_in_Operational_Modal_Analysis>.
  Read in part. Record not checked.
- [JacobsOMalley2014] L. D. Jacobs-O'Malley, "Methodology for Defining Multi-Axis Vibration
  Specifications," 85th Shock and Vibration Symposium, October 2014, SAND2014-20620C, OSTI 1315359.
  <https://www.osti.gov/biblio/1315359>. Read in part.
- [JacobsOMalley2017] L. D. Jacobs-O'Malley, G. D. Nelson, M. Ross, J. M. Harvie, K. R. Cross, N.
  Hunter, "Experimental Execution of 6DOF Tests Derived from Field Tests," IMAC XXXV, 2017,
  SAND2016-11089C, OSTI 1420144. <https://www.osti.gov/biblio/1420144>. Read in part.
- [Jang2020] J. Jang, J.-W. Park, "Simplified Vibration PSD Synthesis Method for MIL-STD-810,"
  Applied Sciences 10(2), 458, 2020, doi:10.3390/app10020458. Read in part.
- [JohnsonCap2018] B. Johnson, J. S. Cap, "Removal of Stationary Sinusoidal Noise from Random
  Vibration Signals," SAND2018-1900, 2018. OSTI 1423933. doi:10.2172/1423933.
  <https://www.osti.gov/servlets/purl/1423933>. Read in part.
- [JungSuh2022] H. Jung, K. Suh, "Equivalent Load Generation from Vehicle RLDA Data Using
  Time-Correlated Damage Editing and Representative Frequency Band Components Methods,"
  International Journal of Automotive Technology 23(4), 1109-1115, 2022,
  doi:10.1007/s12239-022-0097-8. Abstract only.
- [KihmRizzi2014] F. Kihm, S. A. Rizzi, "The Effect of Drive Signal Limiting on High Cycle Fatigue
  Life Analysis," 2014. NTRS 20140007300. <https://ntrs.nasa.gov/citations/20140007300>. Read in part.
- [Krafty2017] R. T. Krafty, O. Rosen, D. S. Stoffer, D. J. Buysse, M. H. Hall, "Conditional
  Spectral Analysis of Replicated Multiple Time Series With Application to Nocturnal Physiology,"
  Journal of the American Statistical Association 112(520), 1405-1416, 2017,
  doi:10.1080/01621459.2017.1281811. <https://arxiv.org/abs/1502.03153>. Read in part.
- [Lalanne2009] C. Lalanne, *Mechanical Vibration and Shock Analysis*, vol. 5, *Specification
  Development*, Wiley, 2009, doi:10.1002/9780470611975. Title only.
- [LalanneWeb] C. Lalanne, web pages "Méthode" and "Résumé" (the second dated 23 December 2009), in
  French. <http://christian.lalanne.free.fr/>. Read in full. Record not checked.
- [LoppSchultz2022] G. K. Lopp, R. Schultz, "Bayesian-based response expansion and uncertainty
  quantification using sparse measurement sets," Mechanical Systems and Signal Processing 169,
  107566, 2022, doi:10.1016/j.ymssp.2020.107566, OSTI 1883175. <https://www.osti.gov/biblio/1883175>.
  Read in part.
- [Maji2020] A. Maji, "Probabilistic Assessment of Damage from Same Shock Response Spectra due to
  Variations in Damping," SAND2020-4095J, <https://www.osti.gov/servlets/purl/1765738>; published in
  Shock and Vibration, 2020, article 8832815, doi:10.1155/2020/8832815. Read in part.
- [Maji2022] A. Maji, "Equivalencing of Sine-Sweep and Random Vibration Specification with
  Considerations of Nonlinear Statistics," SAND2022-13906C, 2022. OSTI 2005441.
  <https://www.osti.gov/biblio/2005441>. Read in part.
- [Malekian2024] R. Malekian, A. Ramdas, "Matrix Concentration: Order versus Anti-order,"
  arXiv:2408.05998, 2024. <https://arxiv.org/abs/2408.05998>. Read in part.
- [Marsh2016] G. Marsh, C. Wignall, P. R. Thies, N. Barltrop, A. Incecik, V. Venugopal, L.
  Johanning, "Review and Application of Rainflow Residue Processing Techniques for Accurate Fatigue
  Damage Estimation," International Journal of Fatigue 82, 757-765, 2016,
  doi:10.1016/j.ijfatigue.2015.10.007. <https://strathprints.strath.ac.uk/54828/>. Read in part.
- [MayesAnkersDaborn2019] R. L. Mayes, L. Ankers, P. Daborn, "Predicting System Response at
  Unmeasured Locations using a Laboratory Pre-Test," for IMAC XXXVIII, 2020, SAND2019-12566C,
  OSTI 1642932. <https://www.osti.gov/biblio/1642932>. Read in part.
- [MayesAnkersDaborn2020] R. Mayes, L. Ankers, P. Daborn, "Predicting System Response at Unmeasured
  Locations," Experimental Techniques 44(4), 457-474, 2020, doi:10.1007/s40799-020-00366-9,
  OSTI 1619227. <https://www.osti.gov/biblio/1619227>. Read in part.
- [Mehta2022] J. Mehta, "How we test spacecraft before launch," The Planetary Society, 9 March 2022.
  <https://www.planetary.org/articles/how-we-test-spacecraft-before-launch>. Read in part.
- [MIL1540C] U.S. Department of Defense, MIL-STD-1540C, "Test Requirements for Launch, Upper-Stage,
  and Space Vehicles," 15 September 1994.
  <https://everyspec.com/MIL-STD/MIL-STD-1500-1599/MIL-STD-1540C_11337/>. Read in part.
- [MIL167-1A] U.S. Department of Defense, MIL-STD-167-1A, "Mechanical Vibrations of Shipboard
  Equipment," 2 November 2005. <https://everyspec.com>. Read in part.
- [MIL810H] U.S. Department of Defense, MIL-STD-810H with Change 1, "Environmental Engineering
  Considerations and Laboratory Tests," 18 May 2022 (base issue 31 January 2019). Foreword, Part
  One, and Methods 514.8, 516.8, 517.3, 519.8, 525.2 and 527.2.
  <https://quicksearch.dla.mil/qsDocDetails.aspx?ident_number=35978>. Read in part.
- [mpi-RoadLoad] m+p international (2025). m+p VibControl Time Domain Replication / Road Load
  Simulation.
  <https://cdn.asp.events/CLIENT_CloserSt_D86EA381_5056_B739_5482D50A1A831DDD/sites/ATENA-2025/media/libraries/exhibitors-brochures/794888-data-mp-vc-roadload-en.pdf>.
  Read in full.
- [MTS-RPC] MTS Systems (2023). RPC Pro brochure, 100-053-990c.
  <https://www.mts.com/-/media/ground_vehicles/pdfs/brochures/100-053-990c_RPCPro.pdf>. Read in part.
- [Musella2018] U. Musella, G. D'Elia, A. Carrella, B. Peeters, E. Mucchi, F. Marulo, P. Guillaume,
  "A minimum drives automatic target definition procedure for multi-axis random control testing,"
  Mechanical Systems and Signal Processing 107, 452-468, 2018, doi:10.1016/j.ymssp.2018.01.039. Free
  preprint: <https://sfera.unife.it/handle/11392/2386518>. Read in part.
- [Musella2023] U. Musella, "Realistic shock replication: Simcenter Testlab 2306 Shock & MIMO Shock
  Control," Siemens blog, 23 October 2023.
  <https://blogs.sw.siemens.com/simcenter/testlab-2306-mimo-shock-control/>. Read in part.
- [Nagayama2006] T. Nagayama, B. F. Spencer, G. A. Agha, K. A. Mechitov, "Model-based Data
  Aggregation for Structural Monitoring Employing Smart Sensors," 3rd International Conference on
  Networked Sensing Systems, 2006.
  <http://osl.cs.illinois.edu/media/papers/nagayama-2006-model_based_data_aggregation_for_structural_monitoring_employing_smart_sensors.pdf>.
  Read in part.
- [Nagayama2009] T. Nagayama, B. F. Spencer, K. A. Mechitov, G. A. Agha, "Middleware services for
  structural health monitoring using smart sensors," Smart Structures and Systems 5(2), 119-137,
  2009, doi:10.12989/sss.2009.5.2.119.
  <http://osl.cs.illinois.edu/media/papers/nagayama-2008-middleware_services_for_structural_health_monitoring_using_smart_sensors.pdf>.
  Read in part.
- [NASA7001-1996] NASA, NASA-STD-7001, "Payload Vibroacoustic Test Criteria," 21 June 1996.
  <https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/Historical/nasa-std-7001.pdf>.
  Read in part. Record not checked.
- [NASA7001A] NASA, NASA-STD-7001A, "Payload Vibroacoustic Test Criteria," 20 January 2011.
  <https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/Historical/nasa-std-7001a.pdf>.
  Read in part. Record not checked.
- [NASA7001B] NASA, NASA-STD-7001B, "Payload Vibroacoustic Test Criteria," 7 November 2017.
  <https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/nasa-std-7001b.pdf>. Read in
  part. Record not checked.
- [NASA7001C] NASA, NASA-STD-7001C, "Payload Vibroacoustic Test Criteria," 14 July 2026.
  <https://standards.nasa.gov/standard/NASA/NASA-STD-7001>. Read in part.
- [NASA7003A] NASA, NASA-STD-7003A, Pyroshock Test Criteria, 20 December 2011.
  <https://everyspec.com/NASA/NASA-NASA-STD/download.php?spec=NASA-STD-7003A.041402.pdf>. Read in
  part.
- [NASA7005] NASA, NASA-HDBK-7005, "Dynamic Environmental Criteria," 13 March 2001. Free copy:
  <https://www.vibrationdata.com/tutorials2/NASA7005.pdf>; record:
  <https://everyspec.com/NASA/NASA-NASA-HDBK/NASA_HDBK_7005_95/>. Read in part.
- [NASA7008] NASA, NASA-HDBK-7008, "Spacecraft Dynamic Environments Testing," 12 June 2014.
  <https://everyspec.com/NASA/NASA-NASA-HDBK/NASA-HDBK-7008_52000/>. Read in part.
- [Nelson2018] G. Nelson, "A Systematic Evaluation of Test Specification Derivation Methods for
  Multi-axis Vibration Testing," Topics in Modal Analysis and Testing, Volume 9, pp. 103-118, 2018,
  doi:10.1007/978-3-319-74700-2_11, SAND2017-11538C, OSTI 1480216.
  <https://www.osti.gov/biblio/1480216>. Read in part.
- [NORMDEF0101] Ministère de la Défense, DGA (France), PR NORMDEF 0101, Édition 01, July 2009, 259
  pp., in French; "PR" marks a draft. <http://www.aste.asso.fr/file/normdef11.pdf> and
  <https://aste.asso.fr/wp-content/uploads/prnormdef0101pcemv12versionaste.pdf>. Read in part. Record
  not checked.
- [Palmieri2017] M. Palmieri, M. Česnik, J. Slavič, F. Cianetti, M. Boltežar, "Non-Gaussianity and
  non-stationarity in vibration fatigue," International Journal of Fatigue 97, 9-19, 2017.
  doi:10.1016/j.ijfatigue.2016.12.017. Postprint:
  <https://research.unipg.it/bitstream/11391/1395976/7/2017_Non-Gaussianity_POSTPRINT.pdf>. Read in
  part.
- [Patterson2023] A. N. Patterson, V. Babuska, D. E. Soine, D. Lee, "The Effect of Dropout in
  Telemetered Data on Shock Response Spectra," 93rd Shock and Vibration Symposium, September 2023,
  SAND2024-03221C, OSTI 2540433. <https://www.osti.gov/biblio/2540433>. Read in full.
- [Pesaresi2021] E. Pesaresi, "Advanced Mission Synthesis Algorithms for Vibration-based Accelerated
  Life-testing," doctoral thesis, University of Bologna, 2021.
  <https://amsdottorato.unibo.it/id/eprint/9647/>. Read in part.
- [PronerMucchi2025] E. Proner, E. Mucchi, "An Improved Fatigue Damage Spectrum for MIMO Random
  Testing," Dynamic Environments Testing, Vol. 7, pp. 9-16, 2025. doi:10.13052/97887-438-0152-8_2.
  <https://www.riverpublishers.com/pdf/ebook/chapter/RP_9788743801641C2.pdf>. Read in full.
- [PronerMucchi2025b] E. Proner, E. Mucchi, "A multi-axial Fatigue Damage Spectrum for the
  evaluation of the fatigue damage potential of multi-axis random vibration environments,"
  Mechanical Systems and Signal Processing 226, 112362, 2025. doi:10.1016/j.ymssp.2025.112362.
  Abstract only.
- [PronerMucchi2026] E. Proner, E. Mucchi, "On the fatigue damage spectrum method: Effectiveness of
  mission synthesis methods for multi axis random vibration," Next Research 9, 101773, 2026.
  doi:10.1016/j.nexres.2026.101773. Open access: <https://sfera.unife.it/handle/11392/2643997>. Read
  in full.
- [pyYeti-DSP] T. Widrick (2026). pyYeti 1.4.7 documentation: Digital signal processing.
  <https://pyyeti.readthedocs.io/en/latest/modules/dsp.html>. Read in part.
- [pyYeti-FDE] T. Widrick (2026). pyYeti 1.4.7 documentation: Fatigue damage equivalent PSD.
  <https://pyyeti.readthedocs.io/en/latest/modules/fdepsd.html>. Read in part.
- [pyYeti-License] pyYeti Developers (2015-2024). LICENSE.txt.
  <https://github.com/twmacro/pyyeti/blob/master/LICENSE.txt>. Read in part.
- [pyYeti-Stats] T. Widrick (2026). pyYeti 1.4.7 documentation: Statistical tools.
  <https://pyyeti.readthedocs.io/en/latest/modules/stats.html>. Read in part.
- [pyYeti-Tutorial] pyYeti (2026). Calculating MPE and Qual statistical levels from flight data.
  <https://pyyeti.readthedocs.io/en/stable/tutorials/flight_data_statistics.html>. Read in part.
- [Rohe2019] D. P. Rohe, R. A. Schultz, T. F. Schoenherr, T. J. Skousen, R. J. Jones, "Comparison of
  Multi-Axis Testing of the BARC Structure with Varying Boundary Conditions," IMAC XXXVII, pp.
  179-193, 2019, doi:10.1007/978-3-030-12676-6_17, SAND2018-11867C, OSTI 1593065.
  <https://www.osti.gov/biblio/1593065>. Read in part.
- [Rohe2021] D. Rohe, R. Schultz, N. Hunter. Rattlesnake: An Open-Source Multi-Axis and Combined
  Environments Vibration Controller. SAND2021-13012C, October 2021. OSTI 1893280.
  <https://www.osti.gov/servlets/purl/1893280>. Read in part.
- [Ross2017] M. Ross, L. D. Jacobs, G. Tipton, G. Nelson, K. Cross, N. Hunter, J. Harvie, "6-DOF
  Shaker Test Input Derivation from Field Test," IMAC XXXV, pp. 11-22, 2017,
  doi:10.1007/978-3-319-54735-0_2, SAND2016-11498C, OSTI 1420802.
  <https://www.osti.gov/biblio/1420802>. Read in part.
- [Scharton1997] T. D. Scharton, "Force Limited Vibration Testing Monograph," NASA RP-1403, Jet
  Propulsion Laboratory, May 1997. <https://ntrs.nasa.gov/citations/19970023193>. Read in part.
- [Schoenherr2018] T. F. Schoenherr, B. W. Clark, P. Coffin, "Improve Replication of In-service
  Mechanical Environments," SAND2018-10187, 2018, doi:10.2172/1493833.
  <https://www.osti.gov/biblio/1493833>. Read in part.
- [Schultz2019] R. Schultz, "A demonstration of force estimation and regularization methods for
  multi-shaker testing," IMAC XXXVII, pp. 229-243, 2019, doi:10.1007/978-3-030-12676-6_21,
  SAND2018-10773C, OSTI 1568956. <https://www.osti.gov/biblio/1568956>. Read in part.
- [SchultzAvitabile2020] R. Schultz, P. Avitabile, "Shape-constrained Input Estimation for Efficient
  Multi-shaker Vibration Testing," Experimental Techniques 44(4), 409-423, 2020,
  doi:10.1007/s40799-020-00361-0, OSTI 1617298. <https://www.osti.gov/biblio/1617298>. Read in part.
- [SchultzCarter2024] R. Schultz, S. P. Carter, "Possible Advantages to Using a Force-Controlled
  MIMO Test Method for Free-Flight Environments," ISMA 2024, SAND2024-06605C, OSTI 2585194.
  <https://www.osti.gov/biblio/2585194>. Read in full.
- [SchultzNelson2022] R. Schultz, G. Nelson, "Techniques for Modifying MIMO Random Vibration
  Specifications," IMAC XL, pp. 71-83, 2022, doi:10.1007/978-3-031-05415-0_7, SAND2021-12857C,
  OSTI 1892146. <https://www.osti.gov/biblio/1892146>. Read in part.
- [SchultzRohe2026] R. Schultz, D. P. Rohe, "Understanding 6DOF Test Methods and Their Impacts on
  Results," IMAC XLIV, January 2026, SAND2025-12387C, OSTI 17086461.
  <https://www.osti.gov/biblio/17086461>. Read in part.
- [SDynPy] National Technology & Engineering Solutions of Sandia (2022). SDynPy documentation:
  PowerSpectralDensityArray. <https://sandialabs.github.io/sdynpy/sdynpy-powerspectraldensityarray>;
  license <https://github.com/sandialabs/sdynpy/blob/main/LICENSE>. Read in part.
- [Segalman1998] D. J. Segalman, C. W. G. Fulcher, G. M. Reese, R. V. Field Jr., "An efficient
  method for calculating RMS von Mises stress in a random vibration environment," SAND98-0260, 1998,
  doi:10.2172/573295. <https://www.osti.gov/biblio/573295>. Read in part.
- [SegalmanStarr2019] D. J. Segalman, M. J. Starr, "Defining Component Environments and Margin
  Through Zemblanic Consideration of Function Spaces," SAND2019-0952C (slides), IMAC XXXVII, 2019;
  proceedings paper, listed as M. J. Starr, D. J. Segalman, pp. 271-273, doi:10.1007/978-3-030-12676-6_24. <https://www.osti.gov/servlets/purl/1597181>. Read in
  part.
- [Siemens-Blog] S. Has (2025). SimRod experience: Synthesize vibration profiles and create
  accelerated shaker tests. Siemens blog, February 19, 2025.
  <https://blogs.sw.siemens.com/en-US/simcenter/synthesize-vibration-profiles-and-create-accelerated-shaker-tests>.
  Read in full.
- [Siemens-Breakpoint] Siemens (2026). Simcenter Testlab: Breakpoint Table Generator.
  <https://community.sw.siemens.com/articles/en_US/Knowledge/simcenter-testlab-breakpoint-table-generator>.
  Read in full.
- [Siemens-MIMO] Siemens (2026). Multi Input Multi Output MIMO Testing.
  <https://community.sw.siemens.com/articles/en_US/Knowledge/multi-input-multi-output-mimo-testing>.
  Read in part.
- [Siemens-Mission] Siemens (2026). Simcenter Testlab Neo: Mission Synthesis.
  <https://community.sw.siemens.com/articles/en_US/Knowledge/Simcenter-Testlab-Neo-Mission-Synthesis>.
  Read in part.
- [Siemens-SRS] Siemens (2026). Shock Response Analysis and Shock Response Synthesis.
  <https://community.sw.siemens.com/articles/en_US/Knowledge/shock-response-analysis-and-shock-response-synthesis>.
  Read in part.
- [Siemens-Tecware] Siemens (2026). Simcenter Tecware: Spike Filter.
  <https://community.sw.siemens.com/articles/en_US/Knowledge/simcenter-tecware-spike-filter>. Read in
  full.
- [Sisemore2017] C. Sisemore, V. Babuska, J. Booher, "6-DOF Mechanical Shock Failure Predictions of
  a Cantilever Structure Using Energy Response Spectra Methods," SAND2017-1908C, 87th Shock and
  Vibration Symposium. <https://www.osti.gov/servlets/purl/1458250>. Read in part.
- [Sisemore2018] C. Sisemore, "Shock Response Spectrum Primer," SAND2018-12486C (slides), 89th Shock
  and Vibration Symposium, 2018. <https://www.osti.gov/servlets/purl/1592377>. Read in part.
- [Sisemore2019] C. Sisemore, "Defining Resonant Plate Shock Test Specifications in the Time
  Domain," SAND2019-14839C, 90th Shock and Vibration Symposium, 2019. <https://www.osti.gov/servlets/purl/1643485>. Read in part.
- [Sisemore2020] C. Sisemore, V. Babuska, R. X. Flores, "Multi-Axis Resonant Plate Shock Testing
  Evaluation and Test Specification Development," SAND2020-10224, 2020, doi:10.2172/1670873.
  <https://www.osti.gov/servlets/purl/1670873>. Read in part.
- [Skousen2022] T. Skousen, B. Zwink, P. Avitabile, "Actual Field Response Simulation Using Modified
  Laboratory Loading Conditions," for IMAC XLI, 2023, SAND2022-13851C, OSTI 2005420.
  <https://www.osti.gov/biblio/2005420>. Read in part.
- [Skousen2026] T. J. Skousen, J. Reyes-Blanco, P. Avitabile, "Impedance Based Fixture
  Neutralization (FINE) Method to Replicate Field Environments in Laboratory Settings," Experimental
  Techniques 50(1), 59-91, 2026, doi:10.1007/s40799-025-00830-4, OSTI 3022195.
  <https://www.osti.gov/biblio/3022195>. Read in part.
- [Smallwood1994] D. O. Smallwood, "Characterization and Simulation of Transient Vibrations Using
  Band Limited Temporal Moments," Shock and Vibration 1(6), 507-527, 1994, doi:10.1155/1994/940635.
  Abstract only.
- [Smallwood2007] D. O. Smallwood, "Multiple-Input Multiple-Output (MIMO) Linear Systems Extreme
  Inputs/Outputs," Shock and Vibration 14(2), 107-131, 2007, doi:10.1155/2007/701837. Read in part.
- [Smallwood2013] D. O. Smallwood, "The challenges of multiple input vibration testing and
  analysis," slides, SAND2013-4419C, May 2013, OSTI 1095931 (slides 32 and 34).
  <https://www.osti.gov/biblio/1095931>. Read in part.
- [SmallwoodCap1997] D. O. Smallwood, J. S. Cap, "Salvaging transient data with overloads and zero offsets,"
  SAND97-1482C, 1997. <https://www.osti.gov/servlets/purl/548714>. Read in part.
- [SmallwoodCap1998] D. O. Smallwood, J. S. Cap, "Salvaging pyrotechnic data with minor overloads and offsets,"
  SAND97-2283C, 1998; journal version J. IEST 42(3), 27-35, 1999,
  doi:10.17764/jiet.42.3.743716462116g175. <https://www.osti.gov/servlets/purl/663172>. Read in part.
- [SmallwoodNord1974] D. O. Smallwood, A. R. Nord, "Matching Shock Spectra With Sums of Decaying
  Sinusoids Compensated for Shaker Velocity and Displacement Limitations," The Shock and Vibration
  Bulletin 44, Part 3, August 1974, pp. 43-56, DTIC ADA003304.
  <https://archive.org/details/DTIC_ADA003304>. Read in part.
- [SMC-S-016] U.S. Air Force Space and Missile Systems Center, SMC-S-016, "Test Requirements for
  Launch, Upper-Stage, and Space Vehicles," 5 September 2014.
  <https://everyspec.com/USAF/USAF-SMC/SMC-S-016_05SEP2014_51608/>. Read in part.
- [Smith2017] S. A. Smith, S. Catalfamo, M. R. W. Brake, C. W. Schwingshackl, P. Reuß, "The
  Recommendations for Linear Measurement Techniques on the Measurements of Nonlinear System
  Parameters of a Joint," SAND2017-0777J, 2017. <https://www.osti.gov/biblio/1429623>. Read in part.
- [SpectralDynamics-Random] Spectral Dynamics (2007). JAGUAR Multiple-Exciter Random, Technical
  Specifications, MRan0507. <https://www.spectraldynamics.com/pdf/Jaguar/Brochures/MRan0507.pdf>. Read
  in part.
- [Stebbins2016] S. L. Stebbins, "Calculation of Response Spectra from Incomplete Shock Time
  Histories," M.S. thesis, University of Utah, 2016.
  <https://collections.lib.utah.edu/ark:/87278/s6x39bh6>. Read in part.
- [Steinwolf2002] A. Steinwolf, J. A. Giacomin, W. J. Staszewski, "On the Need for Bump Event
  Correction in Vibration Test Profiles Representing Road Excitations in Automobiles," Proceedings
  of the Institution of Mechanical Engineers, Part D: Journal of Automobile Engineering 216(4),
  279-295, 2002, doi:10.1243/0954407021529110. Free manuscript:
  <https://bura.brunel.ac.uk/handle/2438/1443>. Read in part.
- [Sujbert2015] L. Sujbert, G. Orosz, "FFT-based spectrum analysis in the case of data loss," IEEE
  I2MTC 2015, pp. 800-805, doi:10.1109/I2MTC.2015.7151371.
  <https://dsp.mit.bme.hu/eng/userfiles/publikaciok/sujbert_imtc15.pdf>. Read in part.
- [TroncossiRivola2017] M. Troncossi, A. Rivola, "Experimental HALTs with sine-on-random synthesized
  profiles," Vibroengineering Procedia 11, 34-39, 2017. doi:10.21595/vp.2017.18595.
  <https://extrica.com/article/18595/pdf>. Read in part.
- [VisualDynamics-FieldLimit] Visual Dynamics (2026). Deriving a specification from field data, user
  guide. <https://github.com/visualdynamics/visualdynamics/blob/main/docs/guide/field-limit.md>;
  license <https://github.com/visualdynamics/visualdynamics/blob/main/LICENSE>. Read in part.
- [VoldLeuridan1993] H. Vold, J. Leuridan, "High Resolution Order Tracking at Extreme Slew Rates,
  Using Kalman Tracking Filters," SAE Technical Paper 931288, 1993. doi:10.4271/931288. Reprinted in
  Shock and Vibration 2(6), 507-515, 1995, doi:10.1155/1995/919402. Abstract only.
- [VR-FDR] Vibration Research (2026). Field Data Replication.
  <https://vibrationresearch.com/vibrationview/field-data-replication/>. Read in part.
- [VR-FDS] Vibration Research (2026). Fatigue Damage Spectrum.
  <https://vibrationresearch.com/vibrationview/fatigue-damage-spectrum/>. Read in full.
- [VR-FDSTest] Vibration Research (2026). Create a fatigue damage spectrum random test in ObserVIEW.
  <https://vibrationresearch.com/resources/create-fatigue-damage-spectrum-fds-random-test-obserview/>.
  Read in part.
- [VR-MathTraces] Vibration Research (2026). Uses for math traces in ObserVIEW.
  <https://vibrationresearch.com/resources/uses-math-traces-obserview/>. Read in part.
- [VR-ObserVIEW] Vibration Research (2026). ObserVIEW.
  <https://vibrationresearch.com/products/obserview/>. Read in part.
- [VR-SRS] Vibration Research (2026). Shock Response Spectrum, analysis software.
  <https://vibrationresearch.com/obserview/shock-response-spectrum-srs/>. Read in full.
- [VR-SRSControl] Vibration Research (2026). Shock Response Spectrum (SRS), control software.
  <https://vibrationresearch.com/vibrationview/shock-response-spectrum-srs/>. Read in part.
- [VR-STAG] Vibration Research (2026). STAG, Accelerated Sine-on-Random Test Generation.
  <https://vibrationresearch.com/obserview/stag/>. Read in full.
- [WangHeyns2011] K. S. Wang, P. S. Heyns, "The combined use of order tracking techniques for
  enhanced Fourier analysis of order components," Mechanical Systems and Signal Processing 25,
  803-811, 2011. doi:10.1016/j.ymssp.2010.10.005. Author copy: University of Pretoria repository.
  Read in part.
- [Watts2024] A. Watts, T. Thompson, D. Harvey, "Confidence Intervals on Multivariate Normal
  Quantiles for Environmental Specification Development in Multi-axis Shock and Vibration Testing,"
  arXiv:2404.06565, 2024. <https://arxiv.org/abs/2404.06565>. Read in part.
- [Wright2010] C. Wright, "Effective Data Validation Methodology for Pyrotechnic Shock Testing,"
  Journal of the IEST 53(1), 9-30, 2010, doi:10.17764/jiet.53.1.1469p84588023508. Abstract only.
- [Wu2026] J. Wu, D. Li, Z. Zheng, H. Yue, F. Yang, H. Sun. Language Models Meet Vibration Testing
  for LEO Constellation Satellites with Calibrated Response Prediction from Few-show Sweeps.
  arXiv:2611.20579, 2026-11-16 ("show" is the record's spelling). <https://arxiv.org/abs/2611.20579>.
  Abstract only.
- [Yunis2005] I. Yunis, "The Standard Deviation of Launch Vehicle Environments," NASA Kennedy Space
  Center, KSC-2005-055, 2005. <https://ntrs.nasa.gov/citations/20120001364>. Read in full.
- [Zhang2017] Y. Zhang, L. Comerford, I. A. Kougioumtzoglou, E. Patelli, M. Beer, "Uncertainty
  Quantification of Power Spectrum and Spectral Moments Estimates Subject to Missing Data,"
  ASCE-ASME Journal of Risk and Uncertainty in Engineering Systems, Part A 3(4), 04017020, 2017,
  doi:10.1061/AJRUA6.0000925. <https://strathprints.strath.ac.uk/70387/>. Read in part.
- [Zheng2023] R. Zheng, Y. Ma, X. Wei, H. Chen, "Multi-shaker shock response spectra replication
  control," Journal of Vibration and Control 29(15-16), 3744-3755, 2023 (online 2022),
  doi:10.1177/10775463221104577. Abstract only.

:::
