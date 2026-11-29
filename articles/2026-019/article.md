---
# Filled in by the editors at publication.
id: "2026-019"
version: 1
date: "2026-11-28"
doi: "10.5281/zenodo.24641280"
doi_latest: "10.5281/zenodo.24641279"
note: First published.

# Filled in by the authors.
title: "Frame Member Selection and Cavity-Fill Damping for Multi-Shaker Vibration Test Frames"
type: Research Article
evidence: simulator
evidence_note: "Closed-form and finite-element beam models run in Python on published section properties, with material loss factors from published tables where they exist and assumed values where they do not. Nothing was built or measured."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: []
implemented_in: ""
benchmarks: ""
contents: true
abstract: >
  A frame that holds several shakers around one fixture table pushes back on every shaker, so each
  of its members is shaken across the whole test band. A member has three jobs: to be stiff, to be
  heavy, because the frame is the reaction mass the shakers push against, and to be well damped. This
  article studies one member, a 60 in beam bolted at both ends, modeled as clamped and driven at
  mid-span, and scores every option by one measure: how much the member's middle accelerates per
  pound of force, its driving-point inertance, as a peak and as an average over 10 to 4,000 Hz, from
  a finite-element model. A stiffness requirement of 300,000 lbf/in at mid-span is a pass or fail
  gate. The member's resonances are in the band whatever is done, so frequencies are reported but not
  scored. The bolted ends are taken to add a loss factor of 0.01 in every case, a value inside the
  range measured on a bolted steel beam. Among the 31 closed steel tubes up to 6 in that pass the
  gate, the 6x6 in square tubes respond least once filled, and HSS 6x6x1/4 is within 2 percent of the
  best by the peak full of either recommended fill. Bare, it peaks at 2.5 g/lbf. Nine fills and
  linings are compared on it: steel shot ranks first (0.068 g/lbf), an EPDM rubber fill second and
  dry sand third (0.24 g/lbf); grout, water, foams and linings do far less. The loss factors of sand,
  steel shot and EPDM come from published tables and tests, and the response keeps falling as the
  cavity is filled, so a full fill is better than a partial one. The recommendation is HSS 6x6x1/4
  full of dry sand, about 195 lb per 5 ft member and $19 of sand, which cuts the peak to about a
  tenth of the bare member's; where cost is not a concern, a full fill of steel shot (about 380 lb
  and $367) moves a little over a quarter as much as sand.
  Everything here is analysis; a staged fill impact test is proposed to confirm it.
---

## Summary

A multi-shaker test frame is a ring of beams that holds the shakers. Each shaker pushes on the
fixture table and pushes back on the frame, so every beam in the frame is shaken across the whole
test band. What matters is how much a beam moves for each pound of shaker force. A stiff beam moves
less under slow forces, a heavy beam moves less under fast ones, and a well damped beam moves less at
its resonances. This article measures all three together, as the acceleration of the middle of the
beam per pound of force pushing there.

- **The member.** Among the 31 closed steel tubes up to 6 in that meet the stiffness requirement,
  the 6x6 in square tubes move least once filled. HSS 6x6x1/4 is second by the peak full of dry sand
  and second full of steel shot, each within 2 percent of the first, and the only tube in the top
  two on both. Clamped at both ends over 60 in, it is about 538,000 lbf/in stiff at mid-span. Heavier walls move less when
  bare and on average across the band; they are the author's trade against weight and cost.
- **The member resonates in the band whatever is done.** Its first bending resonance is near 388 Hz
  bare and near 189 Hz full of shot. Both are inside the 10 to 4,000 Hz test band, so the frequency is
  reported but not used to rank anything.
- **The bolted ends set the bare member's damping.** Steel alone would give the member a Q near
  2,000. Bolted joints measured on a steel beam raised its damping 2.5 to 10 times. A loss factor of
  0.01 for the two bolted ends, a Q near 95 for the bare member, is used throughout; bare, the member
  then peaks at 2.5 g/lbf.
- **Filling the cavity is the biggest gain.** Steel shot, dry sand and a rubber fill add mass, which
  is reaction mass for the shakers, and they absorb energy as the member flexes. Full of shot, the
  worst-case response falls from 2.5 to 0.068 g/lbf. Full of dry sand it falls to 0.24 g/lbf, about
  a tenth of the bare member's.
- **More fill is better.** The response keeps falling as the cavity is filled, for sand and for
  shot. A quarter of a cavity of shot does about as well as a full cavity of sand.
- **Grout, water, foams and linings do far less.** Grout comes nearest, at 0.54 g/lbf; the others
  leave the member at 1.4 to 2.4 g/lbf, against 2.5 bare.
- **The recommendation.** Fill HSS 6x6x1/4 members full of dry sand: about 195 lb per 5 ft member
  and $19 of sand. Where cost is not a concern, fill them with steel shot instead: about 380 lb and
  $367 of shot, for a little over a quarter of the response. A staged fill test, in Section 10, would confirm
  either.

## 1. Introduction

A multi-input multi-output (MIMO) vibration test drives one fixture table with several shakers at
once, so that the table can be moved in more than one direction. The shakers are held by a frame,
usually a ring of beams on legs around the table, with more shakers below it (@fig-member a).
Each shaker's force on the table is matched by an equal force on the frame. The frame members are
therefore excited across the test band, which in this study runs from 10 to 4,000 Hz.

A frame member does three jobs. **Stiffness:** a shaker's reaction force should not move the shaker
body much, which sets a minimum stiffness. **Reaction mass:** the frame is the mass the shakers push
against, and a heavier frame accelerates less under the same reaction force, so mass added to a frame
member is a benefit. Mass on the moving side of a test, the fixture table and what is bolted to it,
is a cost; mass on the frame is not. **Damping:** a member resonates at frequencies inside the band,
and at each resonance it should not ring. Ringing is measured by the quality factor Q: driven at a
resonance, a lightly damped structure moves Q times as far as it would under the same force applied
slowly. Q is the inverse of the loss factor $\eta$, the fraction of a cycle's peak stored energy that
is lost per radian of motion [@nashif1985]. Bare steel with no joints has a Q in the thousands; a
member bolted into a frame is damped more by its joints than by its steel (Section 2.5).

A member that moves passes motion to the shakers mounted on it and from one shaker to its
neighbors, which the vibration controller then has to work against. All three jobs reduce that
motion, so all three are scored here by one measure of it (Section 2.4).

This article studies one member in isolation: a straight beam 60 in long, bolted at both ends and
modeled as clamped there, driven at its middle (@fig-member b). It asks which standard cross-section does the three jobs best,
what filling the hollow of a tube does to its response, and which fill or lining to use.

![The member studied. (a) A sketch of a twelve-shaker frame, not to scale. Four shakers stand under the fixture table and drive it vertically; eight lie on the upper ring of square tubes, in opposed pairs along X and along Y. Each is joined to the table by a rod. The orange member is one member of the ring, and the two shakers on it push near its middle. The near leg and the two near members are drawn see-through so that the vertical shakers show. (b) The model: a 60 in beam clamped at both ends, driven at mid-span, empty or filled. (c) The cross-section of HSS 6x6x1/4, shown full of dry sand.](figures/member.png){#fig-member fig-alt="Three drawings. Left: a shaded three-dimensional sketch of a steel frame of square tubes: a base ring on the floor, four corner legs and an upper ring. A green block, the fixture table, sits in the middle at the height of the upper ring. Eight blue cylindrical shakers lie on cradles on the upper ring, two on each side, pointing at the table, each joined to it by a dark rod. Four more blue shakers stand upright on pedestals under the table, each joined to its underside by a vertical rod. The left member of the upper ring is orange and labeled one frame member, the part studied. The near corner leg and the two near members are drawn see-through. A small set of arrows marks the X, Y and Z axes. Middle: a side view of a long beam between two hatched walls, its hollow filled with tan fill labeled dry sand or steel shot, when filled, an orange arrow pushing down at mid-span, and the label L equals 60 in, clamped at both ends. Right: a square tube cross-section with rounded corners, 6 in wide, its wall labeled 1/4 in nominal and 0.233 in design, the hollow filled tan and labeled dry sand, full."}

## 2. Requirement, Models and the Response Measure

### 2.1 The Stiffness Requirement

The requirement used throughout is a mid-span stiffness of at least 300,000 lbf/in: a 300 lbf force
at mid-span may move the member no more than 0.001 in. It is a design choice, not a standard. It is
applied about the member's weaker bending axis, because a ring member is pushed both up and down and
sideways by the shakers on it. It is a pass or fail gate: every section that passes is then ranked by
its response (Section 2.4), not by how far it exceeds the gate.

### 2.2 Sections

Square, rectangular and round steel tubes (hollow structural sections, HSS) are ASTM A500
cold-formed tubes. Their walls are made close to the low end of the thickness tolerance, so design
calculations take the wall as 0.93 of its nominal thickness [@manor2022]. The tube properties here
are computed from the nominal outside size, that design wall and rounded corners with an outside
radius of twice the design wall. For HSS 6x6x1/4 this gives an area of 5.22 in², a bending second
moment $I$ of 28.6 in⁴ and a torsion constant $J$ of 45.5 in⁴; the published property table gives
5.24 in², 28.6 in⁴ and 45.6 in⁴ [@atlas500sq]. The wide-flange (W) and standard I-beam (S) shapes use
their tabulated values. Steel has a modulus $E$ of 29,000,000 psi, a shear modulus $G$ of
11,200,000 psi and a weight density of 0.2833 lb/in³. Masses in the formulas are weights divided by
$g$ = 386.1 in/s². A 60 in length of HSS 6x6x1/4 weighs 88.8 lb on the design wall.

### 2.3 Stiffness, Bending and Torsion

A beam clamped at both ends and loaded at mid-span bends, and its cross-section also shears. Its
mid-span stiffness is

$$
k = \left( \frac{L^3}{192\,E I} + \frac{L}{4\,G A_s} \right)^{-1}
$$ {#eq-k}

where $L$ is the length and $A_s$ the shear area: the two side walls of a square or rectangular
tube, $2t(h - t)$ for a wall $t$ and depth $h$, and 0.53 of the area for a thin round tube, from
Cowper's shear coefficient with Poisson's ratio 0.3 [@cowper1966]. The first term alone is the
simple beam result. For HSS 6x6x1/4 the simple result is 736,000 lbf/in and @eq-k gives
538,000 lbf/in: at a length of ten depths, shear adds 37 percent to the deflection.

The simple (Euler-Bernoulli) first bending frequency of a clamped beam is

$$
f_b = \frac{\lambda_1^2}{2 \pi L^2} \sqrt{\frac{E I}{\mu}}, \qquad \lambda_1 = 4.730
$$ {#eq-fb}

with $\mu$ the mass per unit length [@blevins1979]. Shear deformation and the inertia of the
section's rotation lower it. Both are included by a finite-element model of the clamped beam made
of 60 Timoshenko beam elements, with the same shear area as @eq-k. For HSS 6x6x1/4 @eq-fb gives
460 Hz and the finite-element model 388 Hz. The shear area is the least certain input: shear
coefficients from 0.44 to 0.60 of the area move the result from 379 to 396 Hz.

The first torsion (twisting) frequency of a shaft clamped at both ends is

$$
f_t = \frac{1}{2L} \sqrt{\frac{G J}{\rho I_p}}
$$ {#eq-ft}

where $\rho$ is the mass density and $I_p$ the polar second moment of the cross-section
[@blevins1979]. For a closed tube the warping of the section is small and is neglected. For a
round tube $J$ equals $I_p$ exactly, so @eq-ft becomes $f_t = \sqrt{G/\rho}/(2L)$: every steel round
tube 60 in long, of any diameter or wall, has its first torsion mode at 1,030 Hz. A square tube
comes close to the same property: its torsion frequency changes only from 912 to 966 Hz across all
44 square sections in the survey, and is 919 Hz for HSS 6x6x1/4. For open sections (W and S shapes)
@eq-ft uses St. Venant torsion only; clamped ends that stop the flanges from warping would raise
those frequencies, so the values given for them are lower bounds.

### 2.4 The Response Measure

Every member and every fill is scored the same way. The finite-element model of Section 2.3 is
driven by a steady sinusoidal force at mid-span, and the acceleration of the same point is computed
at each frequency. The ratio, acceleration per unit force at the point driven, is the mid-span
driving-point inertance $A(f)$, given here in g per lbf. It is lower for a stiffer member at low
frequency, for a heavier member at high frequency, and for a better damped member at its resonances,
so it scores the three jobs of Section 1 together. Damping enters as a loss factor on the stiffness,
the same for the whole member; with that, the response is exactly the sum of the member's modes.

Two numbers are taken from $A(f)$ over the band from $f_1$ = 10 Hz to $f_2$ = 4,000 Hz:

- **The peak:** the largest value of $A(f)$ in the band, found on a fine logarithmic grid refined
  around every mode. It is the most the member's middle moves per pound of force at any frequency.
- **The band average:** the root-mean-square of $A(f)$ with every octave weighted equally,

$$
\bar{A} = \left( \frac{1}{\ln (f_2 / f_1)} \int_{f_1}^{f_2} A(f)^2 \, d(\ln f) \right)^{1/2}
$$ {#eq-band}

  computed by the trapezoid rule on 50,001 points spaced evenly in $\ln f$ (800,001 points give the
  same value to five digits).

Lower is better for both. The peak is the ranking measure, and the band average is reported beside
it. Frequencies are reported, not scored. The member's first bending mode is inside the band for
every section and every fill studied here (Section 6.1), so moving it does not take it out of the
band; what matters is how far the member moves when that mode is excited. Mass added to the member
lowers its frequencies and, at the same time, lowers its acceleration per pound of force; the
measure counts both. It covers bending at mid-span only: torsion is reported as a frequency but not
scored (Section 9).

### 2.5 Damping of a Bolted Member

Steel itself is lightly damped. Cremer and Heckl tabulate loss factors of 0.00002 to 0.0003 for steel
in bending [@cremer1988, pp. 241-242], and welded box beams of 6x4 in steel tubing, with no bolts,
measured 0.0007 to 0.001 [@sattinger1991]. A member bolted into a frame at both ends is damped more
by its joints, where the clamped surfaces slip against each other by tiny amounts under load.
Deaner, Allen, Starr and Segalman measured two 20 in stainless steel beams joined at several bolted
interfaces, with modes from about 120 to 480 Hz, at forces below gross slip. Their first three modes
had damping ratios of 0.11 to 0.26 percent with the bolts at the highest torque tested, about two
thirds of the bolts' general torque specification, and up to 1.2 percent at the lowest, against
0.010 to 0.025 percent for one beam with no joints. Even at the highest torque the joints raised
the damping 2.5 to 10 times [@deaner2013, Tables 2 and 3]. For whole metal structures with joints, a
design table from Adams and Askenazi gives damping ratios of 3 to 7 percent, loss factors of 0.06 to
0.14 [@irvine2010, Table 3]; it describes whole structures and their lowest modes, not one member's
bending.

This article assumes the member's ends are bolted and adds a loss factor $\eta_j$ = 0.01 for the two
end joints, a damping ratio of 0.5 percent, to every case, bare or filled: the joints damp the member
whatever is in it. It is a representative value inside the measured range, above the fully torqued
joints and below the loosest. With it the steel's own 0.0005 matters little: the bare member has a
loss factor of 0.0105, a Q near 95. Section 9 gives the response across the range.

## 3. The Section Survey

### 3.1 The Stiffness Gate

The survey covers 144 sections of 6 in or less: 44 square tubes, 45 rectangular tubes, 37 round
tubes, 10 W shapes and 8 S shapes. Each is computed about both bending axes and judged on its weaker
axis. @fig-survey shows every section's weaker-axis stiffness and first bending frequency.

![The 144 sections of the survey: mid-span stiffness about the weaker axis with shear deflection included, against the first bending frequency about the weaker axis from the finite-element model, for a 60 in member clamped at both ends. The dashed line is the 300,000 lbf/in requirement; sections to its right pass. The open ring marks HSS 6x6x1/4.](figures/survey.png){#fig-survey fig-alt="A scatter plot with stiffness on a logarithmic horizontal axis from about 5,000 to 1.5 million lbf/in and first bending frequency on the vertical axis from 0 to 500 Hz. Blue squares for square tubes rise toward the upper right and reach about 390 Hz. Orange circles for round tubes lie a little lower, up to about 350 Hz. Green diamonds for rectangular tubes lie mostly at the left and lower, below about 280 Hz once they pass the requirement. Yellow triangles for W shapes and pink crosses for S shapes sit between about 90 and 300 Hz. A dashed vertical line at 300,000 lbf/in marks the requirement. A purple ring marks HSS 6x6x1/4, a blue square to the right of the line near 538,000 lbf/in and 388 Hz." data="data/survey.csv"}

Thirty-three sections pass: 18 square tubes, 9 round tubes, 4 rectangular tubes and 2 W shapes.
Rectangular tubes lose on their weak axis: a ring member is pushed both ways, and on the weak axis
only 4 of the 45 pass. The two W shapes that pass are open sections: they have no cavity to fill,
and their St. Venant torsion frequencies are low, 50 to 162 Hz across the W and S shapes. Bare, they
do well on the response measure because they are heavy (W6x25, 125 lb, has a peak of 1.9 g/lbf
against 2.5 g/lbf for bare HSS 6x6x1/4), but every closed tube that passes does better than either once it is
filled (Section 3.2). They are not carried forward. The 31 closed sections that pass are ranked
next.

### 3.2 Ranked by Response

Each of the 31 closed sections was scored bare, full of dry sand and full of steel shot, on the worse
of its two bending axes (@fig-rank). The fills are scored as Section 6 describes. The ranking measure
is the peak full of each of the two fills recommended in Section 8, dry sand and steel shot.

![The 31 closed sections that pass the stiffness requirement, scored by the mid-span driving-point inertance over 10 to 4,000 Hz: the peak (left) and the band average (right), bare (open circles), full of dry sand (diamonds) and full of steel shot (filled circles). 60 in, clamped at both ends; the worse bending axis of each section. Sorted by the peak full of steel shot; HSS 6x6x1/4 is in bold. Log scales; lower is better.](figures/section_rank.png){#fig-rank fig-alt="Two dot charts side by side sharing one list of 31 section names, from HSS 6x6x5/16 at the top to HSS 5x4x1/2 at the bottom. Left panel, peak inertance on a log scale: open gray circles for the bare sections lie between about 1.1 and 3.7 g per lbf; yellow diamonds for full sand lie between about 0.23 and 0.50; blue filled circles for full steel shot lie lowest, between about 0.067 at the top and 0.15 at the bottom. Right panel, band-average inertance: bare sections between about 0.084 and 0.27, sand between about 0.036 and 0.074, shot between about 0.017 and 0.034. The 6 by 6 in square tubes are at or near the top of both panels, HSS 6x6x1/4 second." data="data/section_rank.csv"}

```{=typst}
#block(breakable: false)[
```

**Table 1.** The six 6x6 in square tubes, 60 in, clamped at both ends: the steel's weight and the
inertance (g/lbf): the peak bare, full of dry sand and full of steel shot, and the band average full
of shot. Sorted by the peak full of shot.

| Section | Steel (lb) | Bare peak | Sand peak | Shot peak | Shot band |
|--------------|-----:|-----:|------:|------:|------:|
| HSS 6x6x5/16 | 109.1 | 2.1 | 0.243 | 0.0666 | 0.0194 |
| HSS 6x6x1/4 | 88.8 | 2.5 | 0.239 | 0.0676 | 0.0207 |
| HSS 6x6x3/8 | 128.7 | 1.7 | 0.248 | 0.0691 | 0.0185 |
| HSS 6x6x1/2 | 165.5 | 1.4 | 0.257 | 0.0747 | 0.0177 |
| HSS 6x6x5/8 | 199.3 | 1.1 | 0.268 | 0.0812 | 0.0175 |
| HSS 6x6x3/16 | 67.7 | 3.3 | 0.235 | 0.0819 | 0.0228 |

```{=typst}
]
```

The 6x6 in square tubes lead on every measure, and the wall thickness decides which of them wins,
by small margins once the tube is filled:

- **Full of dry sand, by the peak,** HSS 6x6x3/16 is first (0.235 g/lbf) and HSS 6x6x1/4 second
  (0.239 g/lbf). A thinner wall leaves a larger cavity, and the fill's mass is what damps.
- **Full of steel shot, by the peak,** HSS 6x6x5/16 is first (0.0666 g/lbf) and HSS 6x6x1/4 second
  (0.0676 g/lbf), with the 3/8 in wall within 3 percent of it. Full of shot, the 1/4 in wall's largest
  response is at the top of the band, 4,000 Hz, just above its first-mode peak of 0.064 g/lbf near
  189 Hz.
- **By the band average, and bare,** the heavier walls win. HSS 6x6x5/8 has the lowest band average
  full of either fill (0.0175 g/lbf full of shot, against 0.0207 for the 1/4 in wall) and is first
  bare on both measures (1.1 g/lbf peak, against 2.5). More steel is more reaction mass and more
  stiffness.

HSS 6x6x1/4 is chosen and carried through the rest of the article. It is second on the peak full of
sand and second on the peak full of shot, within 2 percent of the first on each, and the only
section in the top two on both; it is fifth of 31 by the band average with either fill. Those margins
are smaller than the spread from the fills' loss-factor ranges (Section 6.3), so the 3/16, 1/4 and
5/16 in walls are close to equal once filled. HSS 6x6x1/4 beats HSS 6x6x3/16, the thinner wall, on
five of the six measures; the exception is the peak full of sand, where it is 2 percent higher. It
passes the stiffness gate with 79 percent margin.

The heavier walls are a trade the author may prefer. In numbers from the model:

- **Weight per 5 ft member.** Steel alone: 67.7 lb (3/16), 88.8 lb (1/4), 165.5 lb (1/2), 199.3 lb
  (5/8). Full of shot: 371.5, 380.0, 408.5 and 419.3 lb, because a thicker wall leaves less room for
  shot. Full of sand: 178.5, 195.0, 254.1 and 279.5 lb.
- **Response.** Full of shot, the 1/2 and 5/8 in walls have peaks 10 and 20 percent higher than
  the 1/4 in wall's and band averages about 15 percent lower.
- **Cost and availability.** All are standard A500 sizes in the published property table
  [@atlas500sq]. One November 2026 listing prices HSS 6x6x1/4 at $22.82 per foot in a 30 ft length,
  about $1.20 per pound of its nominal 19.02 lb/ft [@steelandpipes2026]; steel tube is priced roughly
  by weight, so the 1/2 and 5/8 in walls cost about 1.9 and 2.2 times as much per foot. Which sizes a
  local supplier stocks in short lengths was not checked.

**The 6 in limit.** The limit is kept, but the measure gives a reason to look past it when the fill
is sand. A larger tube holds more fill: HSS 7x7x3/16 full of sand (154 lb) has a peak of 0.17 g/lbf,
against 0.24 g/lbf for HSS 6x6x1/4 full of sand. Full of shot it gives no gain on the peak (0.091
against 0.068 g/lbf) and a small one on the band average (0.0195 against 0.0207 g/lbf).

## 4. The Aluminum T-Slot Extrusion for Comparison

Aluminum T-slot extrusion is a common material for small test frames. The 3x3 in profile 80/20
Part 3030 is published with a bending second moment of 3.4133 in⁴ about each axis, an area of
3.212 in², a weight of 0.3132 lb per inch and a modulus of 10,000,000 psi [@part3030]. Over the same
60 in, clamped at both ends, @eq-k without shear gives 30,340 lbf/in and @eq-fb gives a first bending
mode at 203 Hz. The extrusion is about 18 times less stiff than HSS 6x6x1/4, fails the stiffness
requirement by a factor of ten, and weighs 18.8 lb. With an assumed loss factor of 0.001 for the
aluminum itself and the same 0.01 for bolted ends, a Q near 91, its mid-span peak is 12 g/lbf at
203 Hz and its band average 0.95 g/lbf, against 2.5 and 0.19 g/lbf for bare HSS 6x6x1/4. Its maker publishes no shear area, so these are
the simple-beam values; including shear would lower the stiffness and frequency.

Its maker publishes no torsion constant. The profile has a closed center cavity, which its maker
rates for pressure up to 150 psi [@part3030], so it twists as a closed cell with open slots around
it, not as an open section. Its torsion constant was computed here from the maker's dimensioned
drawing of the profile on the same archived product page [@part3030]. The drawing's metal was traced
at the drawing's own scale, about 243 pixels to the inch, and the Saint-Venant torsion problem was
solved on the traced section by finite differences, with the center cavity and the four bolt holes
as closed cavities. The traced section's area is 3.234 in², within 1 percent of the published
3.212 in², and its bending second moment is 3.249 in⁴, 5 percent below the published value; the
same solver gives 11.40 in⁴ for a solid 3 in square, whose exact value is 11.39 in⁴. The result is
$J$ = 2.05 in⁴. Moving every traced surface in or out by one pixel (0.004 in), or scaling $J$ up by
the shortfall in the second moment, gives 1.95 to 2.15 in⁴. That is 0.60 of the bending second
moment; an 80 mm square T-slot profile of another maker is published with a torsion constant 0.68 of
its bending second moment [@profile80]. With @eq-ft, the published second moments and the published
weight and area, the first torsion mode of the 60 in member clamped at both ends is near 560 Hz (544
to 570 Hz). This is St. Venant torsion; clamped ends that stop the slots' open lips from warping
would raise it slightly. The extrusion's weakness, on published data, is its bending stiffness and
its light weight, not its torsion.

## 5. Filling the Cavity

A tube's cavity can be filled: with loose sand, steel shot or water, with a rubber or foam fill, with
foam or grout that bonds to the wall, or lined with a damping sheet. Every one of these adds mass, and
mass added to a frame member is reaction mass (Section 1). A fill also lowers the member's
resonances, unless it adds stiffness in a larger proportion than it adds mass:

$$
\frac{E_f I_f}{E_s I_s} > \frac{m_f}{m_s}
$$ {#eq-fill}

where $E_f I_f$ and $m_f$ are the fill's bending stiffness and mass, and $E_s I_s$ and $m_s$ the
steel's, assuming the fill is bonded to the wall and bends with it. Loose fills add no bending
stiffness at all. For HSS 6x6x1/4 filled with a non-shrink grout of an assumed 147 lb/ft³, the
grout weighs 156 lb against 89 lb of steel, and @eq-fill needs a grout modulus above about
18,700,000 psi to raise the frequency. Grouts and concretes are several times softer than that. With
an assumed 3,400,000 psi, full grout lowers the first bending frequency by 33 percent, from 388 to
259 Hz.

The lower frequencies are reported in Table 2 but do not count against a fill: the first mode stays
in the band either way (Section 6.1), and the response measure already counts what the added mass
does at every frequency. Full of dry sand at a bulk density of 100 lb/ft³, the member gains 106 lb
and its first bending mode moves from 388 to 263 Hz; full of steel shot (274 lb/ft³, as poured
[@waelchli2023]) it gains 291 lb and the mode moves to 189 Hz. The torsion frequency falls less than
the bending frequency, because fill near the middle of the section adds little to its rotary
inertia. A 50 lb bag of washed, dried play sand is sold as about half a cubic foot, which is the
100 lb/ft³ used; Cremer and Heckl give 1.5 g/cm³ (94 lb/ft³) for dry sand [@cremer1988].

```{=typst}
#block(breakable: false)[
```

**Table 2.** The members compared, 60 in, clamped at both ends: the 3x3 in aluminum T-slot extrusion
and HSS 6x6x1/4, bare and full. Stiffness at mid-span includes shear deflection for the steel tube.
The extrusion's torsion frequency rests on a torsion constant computed from its maker's drawing
(Section 4). Mass is steel plus fill.

| Member | Mass (lb) | Stiffness (lbf/in) | Bending (Hz) | Torsion (Hz) |
|------------------|----------:|-------------:|----------:|----------:|
| Aluminum 3x3 | 18.8 | 30,340 | 203 | 556 |
| HSS, bare | 88.8 | 538,000 | 388 | 919 |
| HSS, full sand | 195.0 | 538,000 | 263 | 736 |
| HSS, full shot | 380.0 | 538,000 | 189 | 577 |
| HSS, full grout | 244.9 | over 538,000 | 259 | 681 |

```{=typst}
]
```

A fill does not change the stiffness under a slowly applied force unless it is bonded and stiff.
Grout adds some static stiffness; loose sand and shot add none.

## 6. Damping Treatments

### 6.1 In-Band Modes Cannot Be Designed Away

The first bending mode of HSS 6x6x1/4, near 388 Hz, and its first torsion mode, near 919 Hz, both
lie inside the 10 to 4,000 Hz test band, and no tube within the 6 in limit moves them above
4,000 Hz. Every fill lowers them further. A frame of steel tubes at this span cannot be free of modes
in the band, so the member is judged by how far it moves when they are excited, which its mass and
its damping both reduce.

### 6.2 How Each Treatment Is Scored

Three rules give the loss factor of a treated member, by how the treatment carries load. The loss
factor and the added mass then go into the finite-element model, and the response measure of
Section 2.4 is computed.

For fills that do not bond to the wall and move with it (sand, steel shot, rubber and foam fills,
water), the loss factor is a mass-weighted composite of the steel's and the fill's:

$$
\eta = \frac{\eta_s m_s + \eta_f m_f}{m_s + m_f}
$$ {#eq-mass}

where $m_s$ and $m_f$ are the masses of the steel wall and the fill. It is the energy-weighted form
of Ungar and Kerwin [@ungar1962] with each part's share of the vibration energy taken in proportion
to its mass, as it is for a fill that moves with the wall. Varanasi and Nayfeh's analysis of a beam
damped by a layer of low-density, low-wave-speed material finds the same scaling: the loss factor
grows in proportion to the ratio of the layer's mass to the beam's, times a factor that depends on
frequency [@varanasi2006, Eq. 39]. @eq-mass takes that factor as the fill's own loss factor.

For a fill bonded to the wall that adds bending stiffness (grout), the weights are the parts'
shares of the bending strain energy, in proportion to their $E I$ [@ungar1962]:

$$
\eta = \frac{\eta_s E_s I_s + \eta_f E_f I_f}{E_s I_s + E_f I_f}
$$ {#eq-stiff}

For a sheet bonded to the inner wall, the same strain-energy weighting applies, with $E_f I_f$ the
sheet's bending stiffness about the tube's axis. A sheet stuck to the wall with nothing over it
works as a free layer: it is stretched and compressed with the wall as the tube bends, because in a
beam mode the walls of a thin tube are stressed nearly uniformly through their thickness
[@sattinger1991]. Its share of the energy is set by its modulus.

In each rule $\eta_s$ is the steel's own 0.0005. The bolted ends' $\eta_j$ = 0.01 (Section 2.5) is
then added to the result, for every treatment.

The fills' loss factors come from published measurements:

- **Dry sand: 0.075,** inside the range of 0.06 to 0.12 that Cremer and Heckl give for dry sand in
  their table of the mechanical properties of building materials, Table III.4, where dry sand has a
  density of 1.5 g/cm³ [@cremer1988, pp. 241-242; @irvine2010]. The range comes from measurements by
  G. Kurtze (1964) on sand of grain size 0.3 to 1 mm, as reproduced by Lazan [@lazan1968, p. 250]
  and by Lee [@lee1966].
- **Steel shot: 0.115,** the middle of the range of 0.09 to 0.14 that Kurtze measured for iron
  particles of grain size 3 to 15 mm, in the same list as the dry sand [@lee1966; @lazan1968,
  p. 250]. Shot of size S-330 is finer, about 0.8 mm.
- **EPDM rubber: 0.15,** the middle of a range of 0.10 to 0.21. Fourteen EPDM compounds for torsional
  dampers, measured at 200 Hz, at 60 and 120 °C, had loss factors (tan δ) of 0.114 to 0.210 [@negami2016,
  Table 3], and rubber in general has a damping ratio of about 0.05, a loss factor of about 0.10
  [@irvine2010, Table 3].

The other fills' values are assumed (Section 9).

Measured beams carrying sand or shot damp more than @eq-mass gives. Kurtze's aluminum beams, with
loose sand at 50 percent of the beam's weight, measured loss factors of 0.08 to 0.2 between 1,000
and 4,000 Hz, and with sand at 100 percent of the beam's weight 0.2 to 0.9, against 0.002 for the bare
beam [@lazan1968, p. 250]. For those two cases @eq-mass gives 0.026 and 0.039, and 0.041 and 0.061
with the sand's loss factor at the top of Cremer and Heckl's range. Panossian partly filled seven
2 mm holes along a 5.4 lb aluminum beam with 0.011 in steel shot, a fill of under 5 percent of the
beam's weight; the loss factors of its first three modes, from the measured decay rates, rose from
about 0.001 to 0.002 empty to 0.005 to 0.019 [@panossian1991, Table 1]. At 5 percent of the beam's
weight @eq-mass gives about 0.006. The rule is conservative in both cases.

### 6.3 Nine Treatments

Nine fills and linings were scored on HSS 6x6x1/4, each filling the whole cavity or lining the whole
inner wall: dry sand, steel shot, an EPDM rubber fill, water, a closed-cell polyethylene foam rod,
expanding polyurethane foam, non-shrink grout, a bituminous damping sheet 1/8 in thick and a
viscoelastic damping tape 1/16 in thick. @fig-treatments shows each one's peak and band-average
response; Table 3 gives what each adds, its Q, its first bending frequency and its cost.

![Mid-span driving-point inertance of HSS 6x6x1/4, 60 in, clamped at both ends, over 10 to 4,000 Hz, when each treatment fills the whole cavity or lines the whole inner wall: the peak (blue) and the band average (orange), with the mass each adds and the bare tube for reference. Log scale; lower is better.](figures/treatments.png){#fig-treatments fig-alt="A horizontal bar chart on a logarithmic scale from 0.01 to about 8 g per lbf, with a blue peak bar and an orange band-average bar for each of ten rows, best at the top. Steel shot, adding 291 lb: peak 0.068, band average 0.021. EPDM rubber rod, 74 lb: 0.19 and 0.041. Dry sand, 106 lb: 0.24 and 0.044. Non-shrink grout, 156 lb: 0.54 and 0.064. Water, 66 lb: 1.4 and 0.12. Bituminous sheet, 9 lb: 1.7 and 0.15. Expanding PU foam, 3 lb: 1.8 and 0.16. Closed-cell PE foam rod, 2 lb: 2.3 and 0.18. Viscoelastic tape, 3 lb: 2.4 and 0.18. Bare tube: 2.5 and 0.19." data="data/treatments.csv"}

```{=typst}
#block(breakable: false)[
```

**Table 3.** The nine treatments in HSS 6x6x1/4, 60 in, clamped at both ends, at full fill or full
lining, in the order of @fig-treatments, and the bare tube. Q includes the bolted ends' loss factor.
Costs are for the fill of one member; those for sand, shot and EPDM are November 2026 prices
(Section 6.3), the rest assumed.

| Treatment | Added (lb) | Q | Bending (Hz) | Cost ($) |
|------------------------|------:|-----:|-----:|-----:|
| Steel shot | 291 | 10 | 189 | 367 |
| EPDM rubber | 74 | 13 | 287 | 494 |
| Dry sand | 106 | 20 | 263 | 19 |
| Non-shrink grout | 156 | 57 | 259 | 78 |
| Water | 66 | 93 | 295 | 0 |
| Bituminous sheet | 9 | 71 to 79 | 371 | 28 |
| Expanding PU foam | 3 | 71 | 382 | 53 |
| Closed-cell PE foam | 3 | 87 | 383 | 4 |
| Viscoelastic tape | 3 | 94 | 382 | 56 |
| Bare tube | 0 | 95 | 388 | 0 |

```{=typst}
]
```

Three fills stand apart from the rest:

- **Steel shot** has the lowest peak, 0.068 g/lbf, and the lowest band average, 0.021 g/lbf. Across
  its loss-factor range of 0.09 to 0.14 the peak runs from 0.080 to 0.067 g/lbf. Its 291 lb costs
  about $367 at $63.00 per 50 lb bag [@runyon2026].
- **An EPDM rubber fill** is second: 0.19 g/lbf peak, 0.14 to 0.26 g/lbf across its range of 0.10 to
  0.21. A solid rubber section filling a 5.5 in square cavity is not a stock item; at the price of
  1/4 in EPDM sheet, $9.69 per square foot [@rubbercal2026], the 74 lb would cost about $494.
- **Dry sand** is third: 0.24 g/lbf peak, 0.16 to 0.28 g/lbf across Cremer and Heckl's range. Its
  106 lb costs about $19 at $8.99 per 50 lb bag [@sand2026].

Steel shot stays first at the low end of its range against sand at the high end (0.080 against
0.16 g/lbf). Grout is fourth, at 0.54 g/lbf: it bonds to the wall and takes some of the bending
energy, but its own loss factor is assumed and low. Water, at 1.4 g/lbf, adds mass but almost no
damping, and needs sealing against leaks and freezing. The foams add little mass and little damping;
with them, and with either lining, the member keeps a Q near that of the bare tube.

Q alone does not rank the fills: shot and sand differ in Q by a factor of 2 (10 against 20) and in
peak by about 3.5, because the shot also adds nearly three times the mass.

### 6.4 Linings and Constrained Layers

The bituminous sheet and the viscoelastic tape, scored by their share of the bending strain energy,
barely damp the member's bending modes. They are too soft, compared with steel, to take a real share
of the energy when the tube bends. The bituminous sheet's properties come from a maker's
measurement: a bitumen sound deadener 0.060 in thick, Kinetics KDD-3642, on a 0.032 in steel test
bar (an Oberst test) gives the bar a combined loss factor of 0.194 at 200 Hz and 68 °F
[@kinetics2024]. One measured value does not separate the sheet's modulus from its own loss factor.
Scored by the same strain-energy rule, the bar needs a sheet modulus of 564,000, 271,000 or
134,000 psi for a sheet loss factor of 0.4, 0.6 or 1.0. A 1/8 in lining of such a sheet on the
inner wall of HSS 6x6x1/4 stores 0.9, 0.4 or 0.2 percent of the bending energy, for a Q of 251, 331
or 387 from the steel and the lining alone, and 71 to 79 with the bolted ends added; Table 3 gives
this range. The asphalts in Cremer and Heckl's table of building materials give 143 to 336 alone
[@cremer1988, pp. 241-242; @irvine2010]. An earlier screening of these treatments took the lined
member's loss factor as half the sheet's own, which gives a Q near 8; no published source gives that
factor of one half. Lined, the member's peak is 1.7 g/lbf, against 2.5 g/lbf bare and 0.24 g/lbf full
of sand, and the lining is not carried forward.

A damping layer works on a bending structure when a stiff sheet is bonded over it, so that bending
makes the soft layer shear between two stiff ones [@kerwin1959]. Sattinger measured such a treatment
on a welded, mass-loaded assembly of box beams cut from 6x4 in steel rectangular tubing with 3/16 in
walls: segments of a constraining layer over 3M ISD 112 damping polymer, on all four sides, raised
the loss factors of the beam's bending and torsion modes between 218 and 1,052 Hz from 0.0007 to
0.001 to between 0.036 and 0.052, a Q of about 19 to 28 [@sattinger1991]. That is a measured
treatment that adds little mass; with the frame's mass counted as a benefit, a fill does more. A
constrained layer inside or on the tube was not designed here.

### 6.5 Fill Fraction

Dry sand and steel shot were swept from 0 to 100 percent of the cavity height in 5 percent steps
(@fig-fill). The response falls steeply over the first 10 to 20 percent and keeps falling all the way
to a full cavity; no fill fraction short of full does better on either measure. For sand the peak is
0.74 g/lbf at 25 percent (27 lb), 0.44 at 50 percent, 0.31 at 75 percent and 0.24 at full. For shot
it is 0.24 g/lbf at 25 percent (73 lb), 0.12 at 50 percent, 0.085 at 75 percent and 0.068 at full. A
quarter of a cavity of shot does about as well as a full cavity of sand.

![Mid-span driving-point inertance of HSS 6x6x1/4, 60 in, clamped at both ends, against how full the cavity is: the peak (solid) and the band average over 10 to 4,000 Hz (dashed), for dry sand (yellow diamonds) and steel shot (blue circles). The shaded bands span each fill's peak across its published loss-factor range: sand 0.06 to 0.12, shot 0.09 to 0.14. The dotted line marks the 25 percent checkpoint. Log scale; lower is better. Hover for the fill's weight and the first bending frequency.](figures/fill_sweep.png){#fig-fill fig-alt="A line chart of inertance on a logarithmic vertical axis from about 0.013 to 4 g per lbf against fill from 0 to 100 percent of the cavity height. Four curves start together at zero fill, the two peak curves near 2.5 and the two band-average curves near 0.19. All fall steeply over the first 10 to 20 percent and keep falling more slowly to 100 percent. The sand peak curve, yellow and solid, ends near 0.24; the shot peak curve, blue and solid, ends near 0.07. The sand band-average curve, yellow and dashed, ends near 0.044; the shot band-average curve, blue and dashed, ends near 0.021. A shaded band around each peak curve shows the loss-factor range. A dotted vertical line at 25 percent is labeled 25 percent checkpoint." data="data/fill_sweep.csv"}

Full fill is therefore the operating point. The 25 percent fill is kept as a checkpoint: fill to
25 percent, measure the member's response with an impact hammer, and compare it with the model
before going on to 50, 75 and 100 percent. Either fill pours in and out, so the member can be
inspected or re-treated, and the fill fraction can be checked by weight.

## 7. Response at Mid-Span

@fig-frf shows the mid-span driving-point inertance of four members from the finite-element model:
HSS 6x6x1/4 bare (Q 95), full of dry sand (Q 20), full of steel shot (Q 10), and the aluminum
extrusion (Q 91, with an assumed loss factor for the aluminum and no shear in its model). Each Q
includes the bolted ends' loss factor.

![Mid-span driving-point inertance of the 60 in member clamped at both ends, 10 to 4,000 Hz: HSS 6x6x1/4 bare (gray, Q 95); full of dry sand (yellow dashed, Q 20); full of steel shot (blue long dashes, Q 10); and the 3x3 in aluminum T-slot extrusion (orange dash-dot, Q 91). Each Q includes the bolted ends' loss factor. Only modes symmetric about mid-span appear, because the others do not move the middle.](figures/frf.png){#fig-frf fig-alt="A log-log line chart of inertance in g per lbf from 0.00001 to about 30 against frequency from 10 to 4,000 Hz. All curves rise with frequency at low frequency, the three steel curves together and the aluminum curve about 18 times higher. The gray bare-tube curve has peaks of about 2.5 g per lbf at 388 Hz and 1.1 to 1.6 near 1,500, 2,600 and 3,400 Hz. The yellow dashed sand curve peaks near 0.24 at about 263 Hz with a rounded top, and its later peaks are low and broad. The blue long-dashed shot curve peaks earliest, near 0.064 at about 189 Hz, stays lowest above that, and rises to about 0.068 at 4,000 Hz. The orange dash-dot aluminum curve peaks at about 12 at 203 Hz and has further peaks near 1,100 and 2,600 Hz." data="data/frf.csv"}

The bare tube's first peak reaches 2.5 g/lbf at 388 Hz, and its higher symmetric modes 1.1 to
1.6 g/lbf. Full of sand, the first peak moves to 263 Hz and falls to 0.24 g/lbf; full of shot, to
189 Hz and 0.064 g/lbf, and the shot-filled member's largest value, 0.068 g/lbf, is at the top of the
band. Both fills also flatten the higher modes. Below about 100 Hz the three steel curves lie together: there the member is moving as a
spring, and a loose fill adds no stiffness. The aluminum extrusion peaks at 12 g/lbf at 203 Hz and
sits about 18 times higher than the steel tube at low frequency, because it is about 18 times less
stiff.

## 8. Recommendation

**Fill each HSS 6x6x1/4 member full of dry sand.** It takes the member's worst-case response from
2.5 to 0.24 g/lbf, about a tenth, and its band average from 0.19 to 0.044 g/lbf, for about $19 of
sand per 5 ft member. The member then weighs about 195 lb, 89 lb of steel and 106 lb of sand; the weight is
reaction mass for the shakers.

**Where cost is not a concern, fill the members with steel shot instead.** Shot ranks first of the
nine treatments on both measures and stays first across its published loss-factor range: a peak of
0.068 g/lbf, a little over a quarter of sand's, and a band average of 0.021 g/lbf. A 5 ft member then weighs
about 380 lb, 291 lb of it shot, and the shot costs about $367. An EPDM rubber fill ranks between the two on paper
but costs the most and is not a stock form.

## 9. Limits

- **Analysis only.** No member was built or tested. The frequencies rest on beam theory and published
  section properties; the response rests on the loss factors below.
- **The fills' loss factors.** Sand (Cremer and Heckl, 0.06 to 0.12), steel shot (Kurtze, iron
  particles, 0.09 to 0.14) and EPDM (0.10 to 0.21) are published values; the middle of each range is
  used for shot and EPDM, and 0.075 for sand. Section 6.3 and @fig-fill give the response across each
  range. Kurtze's iron particles were 3 to 15 mm; S-330 shot is about 0.8 mm, and its loss factor as
  a fill has not been measured.
- **The bolted ends' loss factor.** The 0.01 of Section 2.5 is a representative value, not a
  measurement of this member. Across the measured bolted-beam range, damping ratios of 0.11 to
  1.2 percent (loss factors 0.0022 to 0.024), the bare member's peak runs from 9.8 to 1.1 g/lbf; at the
  design table's 3 to 7 percent it would be 0.44 to 0.19 g/lbf. The filled members change much less:
  full of sand from 0.28 to 0.088 g/lbf, full of shot from 0.070 to 0.065 g/lbf, over the whole span.
  Shot stays below sand, and sand below the bare member, everywhere in it; what changes is how much a
  fill gains.
- **Assumed values.** Steel 0.0005 and aluminum 0.001 (Cremer and Heckl tabulate 0.00002 to 0.0003
  for steel and about 0.0001 for aluminum in bending, so both are at the damped end); grout 0.03 at
  3,400,000 psi and 147 lb/ft³; the viscoelastic tape 0.45 at 50,000 psi; the PU foam 0.125, the PE
  foam 0.035 and water 0.001; the densities of EPDM (70 lb/ft³) and the bituminous sheet
  (100 lb/ft³); and the prices of the six fills other than sand, shot and EPDM. The bituminous sheet
  rests on one Oberst measurement at 68 °F and 200 Hz.
- **Full fills are beyond the measured range.** Kurtze's sand beams were measured with sand up to
  100 percent of the beam's weight. In HSS 6x6x1/4 a full fill of sand is 120 percent of the steel's
  weight and a full fill of shot 328 percent. @eq-mass was conservative wherever it can be checked
  (Section 6.2), but at these ratios it is an extrapolation.
- **Loose fill that moves.** Every fill is assumed to move with the wall. In a partly filled tube the
  fill has a free surface and can slide or lift off under strong vertical motion, adding less mass and
  damping differently than modeled; a full, settled fill is the case closest to the model. Damping by
  granular fills is known to change with amplitude and frequency, which @eq-mass does not capture;
  its prediction and measurement have been studied for sand-filled structures [@sun1986;
  @jackson2008].
- **Bending at mid-span only.** The response measure scores bending of the member driven at its
  middle. Torsion is reported as a frequency and is not scored, and forces applied away from mid-span,
  which excite the modes that do not move the middle, are not scored either.
- **Clamped ends and shear area.** Real welded or bolted joints are less than fully clamped, which
  lowers every frequency here and raises the low-frequency response. Their damping is represented by
  one loss factor, the same at every frequency and amplitude, while measured joint damping changes
  with both [@deaner2013]. The bending frequencies also depend on the shear area assumed
  (Section 2.3).
- **The aluminum extrusion.** Its shear area is not published, so its stiffness and bending
  frequency are simple-beam values. Its torsion constant is not published either; the value used,
  2.05 in⁴ (1.95 to 2.15), is computed from a trace of its maker's drawing (Section 4).
- **One member, one length.** The member is studied alone, at 60 in. A frame's modes, the motion its
  members pass between shakers, and its joints beyond their loss factor are not modeled. Bending frequencies scale with the
  inverse square of length and torsion frequencies with the inverse of length.
- **Weights.** Steel weights use the design wall; the mill's nominal weight of HSS 6x6x1/4 is
  19.02 lb/ft [@atlas500sq], 95 lb for 5 ft against the 88.8 lb used. Shot weighs about 5 percent
  more settled than as poured [@waelchli2023].

## 10. A Plan for Verification

The plan below has not been carried out.

1. **Test articles.** Three 60 in lengths of HSS 6x6x1/4, ends capped: one bare, one to be filled
   with steel shot, one to be filled with dry sand.
2. **Staged fill impact test.** With both ends clamped, measure the mid-span driving-point inertance
   with an impact hammer and an accelerometer at mid-span: bare, then at 25, 50, 75 and 100 percent
   fill, weighing the fill at each stage. Compute the peak and band average as in Section 2.4, compare
   each with the model, and extract Q at the first bending and torsion modes. With the ends bolted as
   they would be in the frame, the bare member's Q checks the bolted ends' loss factor of
   Section 2.5. Sand (the recommendation) and shot (the choice where cost is not a concern) are both
   tested at every stage.
3. **Beyond one member.** Measure the response at representative welded or bolted joints, which often
   dominate a frame's damping, and model the whole frame with its joints and shaker mounts to find the
   motion passed between shakers.

## How This Was Made

The models were run in Python, and the code that writes every data file and draws every figure is
published with the article. An AI assistant, Claude by Anthropic, helped write the code and the
text; the author is responsible for every word and number.

## Acknowledgments

The models rest on published work: the clamped-beam formulas collected by R. D. Blevins, the
shear coefficient of G. R. Cowper, the energy treatment of loss factors of E. E. Ungar and
E. M. Kerwin, the material loss factors tabulated by L. Cremer and M. Heckl, the granular-media and
sand-layer measurements of G. Kurtze compiled by B. J. Lazan and by L. T. Lee, H. V. Panossian's
particle-damping tests, S. S. Sattinger's measurements of a damped box beam, and the bolted-beam
damping measurements of B. J. Deaner, M. S. Allen, M. J. Starr and D. J. Segalman. The section
properties are those their makers publish.

## References

::: {#refs}
:::
