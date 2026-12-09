---
# Filled in by the editors at publication.
id: "2026-022"
version: 1
date: "2026-12-09"
doi: "10.5281/zenodo.25003920"
doi_latest: "10.5281/zenodo.25003919"
note: First published.

# Filled in by the authors.
title: "Five Control Laws for Multi-Shaker Time Waveform Replication: What Each Does and How It Is Built"
type: System Description
evidence: simulator
evidence_note: "Hertzforge's code at main commit 5f78e193, read for every law, the shared walk between plays, the inverse, the prediction before a run and the guards; this effort's derivations of the laws, with a NumPy check of each derived step, and their independent check by a second agent, which redid them by hand; and the published sources, each read to the extent stated in its reference. Every number is from the code or from the saved outputs of those checks. No hardware, and no result about how any law scores."
authors:
  - name: "Kevin Cross"
    orcid: "https://orcid.org/0009-0002-6608-9426"
    roles: ["Conceptualization", "Methodology", "Software", "Validation", "Writing: original draft", "Writing: review and editing"]
implemented_in: ""
benchmarks: ""
contents: true
abstract: >
  A multi-shaker time waveform replication test plays a recorded or synthesized time history on
  several shakers at once so that several accelerometers on one structure reproduce it. Between
  plays a control law corrects every drive from the error of the play before. Hertzforge, an
  open-source structural dynamics suite, ships five such laws: `matrix`, the default, which
  corrects through a regularized inverse of the identified response; `gradient`, which steps
  along the model's adjoint and forms no inverse; `paired`, which corrects each drive from one
  control alone; `followed`, which is `matrix` with a model that moves toward what the plays
  measure; and `tempered`, which is `matrix` with a gain set line by line and a step back to the
  best drive of a band. `gradient` and `paired` ship as baselines. For each law this article states
  its update and the source it comes from, what is published and what is this effort's own, its
  parameters with the defaults it ships with beside the law mathematics' own, the crate, file and
  commit on main that build it, and its stated limit. It describes what the laws share: the walk
  between plays and where it settles, the inverse and its regularization, the convergence
  condition and the 90-degree limit on the model's phase, the model and its update, the reachable
  reference computed before a run, and the guards. Each statement is labelled as cited; derived
  and checked; derived, not redone; checked algebraically only; measured on one line; or read from
  the code. The article reports
  no score and no ranking; a companion article reports how each law scores on the MIMO TWR suite
  of the Open Benchmark Set.
---

## Summary

A time waveform replication (TWR) test plays a time history so that the accelerometers on a test
article reproduce it. With one shaker and one control accelerometer the controller corrects one
drive. With several shakers on one structure, each shaker moves every control accelerometer, and
the controller corrects every drive at once from the errors at every control. It does this between
plays: it plays the whole record, reads every control, computes the next drive for the whole record,
and plays again. The rule that computes the next drive is the control law. How the iteration
between plays is published, and where the published work stops, is mapped in the Survey of this
series [@twrsurvey2026].

Hertzforge's MIMO TWR module ships five laws. `matrix` is the default and the only one that arms on
hardware as a built-in; `gradient`, `paired`, `followed` and `tempered` run on the simulator only.
`gradient` and `paired` ship as baselines: `gradient` forms no inverse, so, as its declaration says,
nothing is amplified where the setup is ill-conditioned; `paired` is the plainest law, written out as the template a contributor starts from.

This article describes each law as it is built at Hertzforge main `5f78e193`, in the pattern of the
primer on the MIMO Random laws [@randomprimer2026]. Section 1 sets out the control problem and a run
from start to finish. Section 2 describes what every law shares: the walk between plays, the inverse
and its regularization, convergence, the model and its update, the reachable reference and the
prediction before a run, and the guards. Section 3 describes each law: its update and its source,
what is published and what is this effort's own, its parameters with the defaults it ships with and
the law mathematics' own defaults beside them, its build, and its stated limit. Section 4 gives the
build in Hertzforge: the crates, the files and the commits on main, and the difference between main
and the commit the benchmark study ran on. Section 5 says how the descriptions were checked and what
each label means. Section 6 states the limits.

Nothing here says how well a law does. That is the subject of the companion article
[@twrlaws2026], which cites this one for the laws. The benchmark's problems are described in the
suite article [@twrsuite2026], and the candidates that failed the screen before the build are
reported in the series' Negative Result [@twrdnw2026].

## 1. The Control Problem

### 1.1 The Test

A TWR reference is a set of time histories, one per control accelerometer, at full level. The
controller plays a drive on each shaker, records every control, and compares each control's record
with its reference. With $n$ controls and $m$ drives a setup is **square** when $n = m$, **tall**
when there are more controls than drives, and **wide** when there are fewer.

The laws work in the frequency domain, one **line** of the record's spectrum at a time. On one line
the response of the controls to the drives is a complex $n$ by $m$ matrix $H$. The controller does
not know $H$; it measures an estimate of it before the run, the **model** $H_m$, on an
identification grid that is coarser than the record's lines. A law reads the model at each record
line by interpolating magnitude and unwrapped phase between grid lines. With $R$ the reference, $Y_k$
the response of play $k$ and $D_k$ its drive, all referred to full level, the error is
$E_k = R - Y_k$.

### 1.2 A Run From Start to Finish

@fig-run shows the order in which a run does things, as the controller's code orders them and its
guide describes them.

![A MIMO TWR run as the controller orders it. The model is identified once, at the drive level of the first rung; the prediction is made from it before anything plays at test level; then each rung of the ladder is played, judged and corrected between plays until the run leaves the rung, ends, or reaches full level. Solid outlines are the controller's steps, the dashed outline is the law's step, and hatched boxes are guards that can hold or end a run whatever the law asks. Schematic, drawn from the code at main.](figures/fig1_run.png){#fig-run fig-alt="A flow chart in two rows. Top row, before test level, once: arm the run; identify once, at the first rung's drive level; the prediction (first drive, reachable reference, unreachable part); the reach hold (hatched), per control, unreachable and untrusted share against the gate; review, then test level. An arrow leads down to the bottom row, each play of each rung: play the record at the rung; judge every control; the law, next drive from this play (dashed outline); guards on the new drive, clamps, caps, ceilings and envelope (hatched); the rung rule, play again, leave, or end (hatched). An arrow runs under the bottom row from the rung rule back to the play box, labelled beneath: play again; or leave the rung for the next, up to full level and its repeats; or end (diverged, held, stopped)." data="data/fig1_run.csv"}

1. **Identification.** Independent random drive on every shaker at once, at a level under the
   references. The controller estimates every control's response to every drive on its grid, each
   control's multiple coherence, the lines it trusts (coherence at or over the floor, 0.8 by
   default), and the condition number by line. By default the model is taken once, at the drive level
   of the first rung of the ladder, and is not retaken at later rungs (`DEFAULT_LEVEL_RULE` in
   `limits.rs`; the design's rule of a control 20 dB under its reference stays selectable).
2. **The prediction.** From the model alone, before anything plays at test level: the first drive,
   the **reachable reference** (the part of each control's reference the drives can produce through
   the model), the part out of reach per control, the predicted peak and rms of each drive, and the
   condition number by line (Section 2.5).
3. **The ladder.** The record is played at rungs of -12, -9, -6, -3 and 0 dB against full level by
   default. At each play the controller judges every control, calls the law once for the next drive,
   checks the answer against its guards, and plays again. A rung allows at most 8 plays.
4. **The end.** The run ends at full level and its repeats, or it stops, aborts or is held, and
   says why.

The law is called only between plays, never while one plays (`law.rs` in the controller crate).
Everything else in @fig-run belongs to the controller and applies to every law.

### 1.3 What the Drives Can Reach

On a tall setup the drives cannot in general produce every reference: $m$ drives span at most $m$
directions at $n$ controls. The part of the reference outside the span of $H$ stays whatever the
law does, and on the model it is $(I - H_m H_m^{+}) R$, which can be computed before the first play.
The Survey describes how the sources state this [@twrsurvey2026, Section 5.3]; Section 2.1 gives where
each law settles, and Section 2.5 how the controller uses the reachable part.

## 2. What Every Law Shares

All five laws correct the drive between plays, line by line, inside the setup's band, on lines where
at least one control is trusted. Outside the band, and on a line where no control is trusted, the
drive in force is held (`law.rs:240-327` in the law mathematics crate). Each step below is labelled
as Section 5 defines: cited; derived and checked; derived, not redone; checked algebraically only;
measured; or code reading.

### 2.1 The Walk Between Plays

Every law has the form

$$
D_{k+1} = D_k + L\,(R - Y_k),
$$ {#eq-walk}

with $L$ an $m$ by $n$ learning matrix on each line. `matrix`, `followed` and `tempered` take
$L = g Z$, a gain $g$ times a regularized inverse $Z$ of the model; `gradient` and `paired` change
$L$. This is the classical iteration between plays, printed with a gain and the inverse of the
identified response by De Cuyper and co-authors [@decuyper2002, Eq. 2] and Smolders
[@smolders2007, Eq. 4.14], and with a gain and its pseudo-inverse by Johansson [@johansson2012,
Eq. 3.1], Balasubramanya [@balasubramanya2024, Eqs. 2.39 to 2.42] and Wang and co-authors
[@wang2019, Eq. 3] (cited). The weighted, regularized inverse every law here uses in place of it
(Section 2.2) is this effort's.

On a linear structure, $Y = H D$, the drive and the error obey $D_{k+1} = (I - LH) D_k + L R$ and
$E_{k+1} = (I - HL) E_k$; Johansson prints the drive form [@johansson2012, Eq. 3.7] (cited). If
the walk converges and $LH$ is invertible, its limit is

$$
D^{*} = (LH)^{-1} L R, \qquad E^{*} = \bigl(I - H (LH)^{-1} L\bigr) R .
$$ {#eq-fixed}

With $L = gZ$ the gain cancels: **the gain sets the rate, not the point** (derived and
checked). The error at the limit is never below the least-squares residual $(I - HH^{+})R$, the
smallest error any drive can give (derived and checked; in 2000 random 10 by 4 draws with model
error the smallest ratio of the two was 1.000180).

For the inverse the laws ship with (Section 2.2) a stronger statement holds: the walk settles at
$D^{*} = (H_m^{H} W H)^{-1} H_m^{H} W R$ for any model, whatever the regularization constant, provided
$H_m^{H} W H$ is invertible, every filter factor $f_i$ of @eq-tikhonov is nonzero (a singular value at
the numerical floor gets $f_i = 0$ and its direction is never corrected; code reading,
`inverse.rs:295`), and the walk converges
(derived and checked). When the model's error is on the drive side ($H_m = H M$ with $M$ invertible:
each drive's force wrong in size, phase or mixing), this is the weighted least-squares drive. With
equal weights and every control trusted on the line, the settled error then equals the least-squares
residual exactly; an untrusted control has weight zero, so the drive is then least squares over the
trusted controls only. With unequal weights it is the weighted residual, which is above the unweighted
one (in 300 draws the ratio was 1.006152 to 1.298499). An error that turns the model's range away from
the structure's, as on a tall setup with an error at the controls, gives a larger error; that it
always does is not proved, and it held in every draw.

On a wide setup every step lies in the row space of the weighted model, so the part of the drive in
the model's null space never changes: it stays where the first drive put it. With an exact model
that is the part the controls cannot see; under model error the structure's null-space part does
move (derived and checked; the first version of this statement was corrected by the independent
check).

### 2.2 The Inverse and Its Regularization

Schultz prints the Tikhonov pseudo-inverse $(H^{H} H + \lambda^2 I)^{-1} H^{H}$ and truncation at a
condition number of 1000 for multi-shaker force estimation [@schultz2019, Eqs. 10 and 13];
Balasubramanya prints the left inverse and its singular-value form with the small singular values
left out [@balasubramanya2024, Eqs. 2.31 to 2.33] (cited). The code
(`inverse.rs:285-332`) forms, with $W$ the diagonal of control weights and
$W^{1/2} H_m = U S V^{H}$,

$$
Z = V \operatorname{diag}(f_i)\, U^{H} W^{1/2}, \qquad f_i = \frac{s_i}{s_i^2 + \mu^2},
$$ {#eq-tikhonov}

which equals $(H_m^{H} W H_m + \mu^2 I)^{-1} H_m^{H} W$, Schultz's Eq. 13 with weights (derived
and checked). Under truncation $f_i = 1/s_i$ for singular values over the largest divided by the
condition limit and zero below; under either, a singular value at the numerical-rank floor gets
$f_i = 0$. The same form serves every shape: the inverse on a square line, weighted least squares on
a tall one, least norm on a wide one.

**The regularization constant.** By default $\mu$ is the floor times the largest weighted singular
value over the band's grid lines, one $\mu$ for the whole band (`tikhonov_mu`, `inverse.rs:337-366`).
Schultz sets $\lambda$ per line from the Frobenius norm of $H^{H} H$ [@schultz2019, Eq. 14], a different rule;
the per-line form is in the code as the setting `floor_relative_to = line` but is not the shipped
choice. The weights in $\mu$ are the setup's weights with no trust mask, while the inverse on each
line uses the masked weights, so $\mu$ can be larger than the masked weights would give (code
reading).

**Its largest gain.** $f(s) = s/(s^2 + \mu^2)$ is largest, $1/(2\mu)$, at $s = \mu$. With
$\mu =$ floor $\times\, s_{band}$, $s_{band}$ the band's largest weighted singular value, the
inverse's largest gain is 10 over $s_{band}$ at the law mathematics' floor of 0.05, and 50 over
$s_{band}$ at the shipped floor of 0.01 (derived and
checked). The list of candidate laws written before the build gives the first figure for its default
floor; at the shipped floor it is the second.

**An untrusted control.** A control whose coherence is under the floor on a line has weight zero
there. Its column of $Z$ is then zero and $Z$ equals the inverse formed without it: the law neither
corrects that control nor lets its error steer the others (derived and checked).

**The model between grid lines.** The model's phase is unwrapped along the grid and magnitude and
phase are interpolated linearly (`model.rs:123-134`, `180-190`). A pure delay is then reproduced
exactly between grid lines, as long as the phase step between grid lines is under half a turn;
interpolating the complex values instead would lose 0.05 percent of the magnitude at the midpoint
for a 10 ms delay on a 1 Hz grid, 4.89 percent at 100 ms and 29.29 percent at 250 ms (derived
and checked). A record line is trusted for a control only when both grid lines around it are (a rule
of the code).

### 2.3 Convergence and the 90-Degree Limit

Let $\lambda = \rho e^{j\varphi}$ be an eigenvalue of $ZH$, the structure seen through the model's
regularized inverse: $\rho$ combines how much larger the structure's response is than the model's in
that direction with the shrink of the regularization, which on an exact model is $s^2/(s^2 + \mu^2)$
and well under 1 in a weak direction; $\varphi$ says how far the structure's phase is from the
model's. Along its eigenvector the walk multiplies the error by $1 - g\lambda$, and

$$
|1 - g\lambda|^2 = 1 - 2 g \rho \cos\varphi + g^2 \rho^2 ,
$$ {#eq-factor}

which is under 1 exactly when $0 < g < 2\cos\varphi / \rho$. **Where the structure's phase differs
from the model's by 90 degrees or more, no positive gain contracts** (derived and
checked). The best gain is $g\rho = \cos\varphi$, at which a tenfold fall
takes 3.3 plays at 30 degrees, 16.0 at 60 and 150.4 at 80 (derived and checked). The Survey draws this
[@twrsurvey2026, Figure 2].

For one input the 90-degree limit is prior art: Owens, Hätönen and Daley state that robust monotone
convergence needs the phase of the uncertainty to lie strictly within 90 degrees either way [@owens2006, p. 2];
Harte [@harte2007, Remark 5.3], Longman [@longman2003, p. 107] and Eksteen [@eksteen2014, Theorem
3.3] state it or its contraction form (cited). What this effort adds is the statement for several
drives and for the tall case, below; it claims nothing new for one input.

**Tall setups.** With more controls than drives, $HL$ has $n - m$ zero eigenvalues, so $I - HL$
always has eigenvalue 1 there: the unreachable part of the error does not decay, and a condition on
the eigenvalues of $HL$ can never hold. The condition belongs on $LH$, $m$ by $m$ (derived and
checked). For the same reason a norm condition on the error side, the form Balasubramanya prints
[@balasubramanya2024, Eq. 2.47], cannot hold on a tall setup, while the drive-side condition
Johansson prints [@johansson2012, Eq. 3.13] can (derived and checked). De Cuyper and co-authors give
the error recursion on the error side [@decuyper2002, Eq. 4] and state no condition with it.

**Asymptotic is not monotone.** A spectral radius under 1 gives convergence in the long run; a norm
under 1 gives a fall at every play. Where $I - LH$ is far from normal the error can grow for some
plays first: in a two-by-two example with spectral radius 0.5 the error over plays reads 1.00,
5.02, 5.01, 3.75, 2.50, 1.56, 0.94, 0.55 (derived and checked).

**A moved resonance.** Near a resonance of quality factor $Q$, moving it by $\delta$ half-power
bandwidths gives a largest phase difference between structure and model of $2\arctan\delta$: 90
degrees at one bandwidth in that near-resonance form (derived and checked). In the exact mode 90
degrees is reached at 1.0512, 1.0253 and 1.01 bandwidths for $Q$ of 10, 20 and 50 (checked
algebraically only). A resonance that moves by about a bandwidth or more between the identification
and full level can therefore put a direction at or past 90 degrees, where no gain of a law that holds
its model contracts. `followed` moves its model (Section 3.4); whether that cures such a move is not
derived here.

### 2.4 The Model and Its Update

Four of the laws hold the model as identified for the whole run: `matrix`, `gradient`, `paired` and
`tempered`. Only `followed` moves it (Section 3.4). By default the model is identified once, at
the first rung's drive level, and is not retaken at each rung; identifying a control 20 dB under its
reference stays selectable (`DEFAULT_LEVEL_RULE`, `limits.rs:54-60`). On a structure that changes with level, the four laws that hold the model
therefore correct toward the structure as it was at the first rung. That is the limit `matrix`
states for itself (Section 3.1), and the reason `followed` exists.

### 2.5 The Reachable Reference and the Prediction Before a Run

Before anything plays at test level, the controller computes the prediction from the model
(`predict.rs`). On each band line where some control is trusted, the **reachable reference** is the
model's response to $H_m^{+} R$, with $H_m^{+}$ the weighted Moore-Penrose inverse: truncation at an
infinite condition limit, which keeps every singular value above the numerical floor (derived
and checked), with the untrusted controls' weights zero. An untrusted control's predicted response
on such a line is held to at most its reference's magnitude there.

On an exact model this is where `matrix` settles, because under Tikhonov every $f_i$ is positive and
the fixed point is the weighted least-squares drive whatever $\mu$ is (derived and checked; that
this is the reachable reference is derived, not redone). Under truncation at a finite limit a dropped direction is
never corrected, so the settled point then depends on the limit.

**The reach hold.** For each control the prediction gives the unreachable part on its trusted lines
and the share of its reference on lines the identification does not trust. The run holds before
test level when $\sqrt{u^2 + t^2}$, $u$ the unreachable part and $t$ the untrusted share, exceeds the
control's gate (10 percent of the reference's rms by default), unless the setup says to judge such a
control against the reachable reference (`run.rs:1457`, `1468-1474`). The two parts live on disjoint
lines, so their rms shares add in square and the root is the share of the union (derived and
checked).

**Judging against the reachable reference.** A control so judged is compared, at every play, with
the reachable reference instead of its own reference (`run.rs:2128`), and only on the lines the
identification trusts. The reachable reference is the low-level model's projection of the
reference. Issue #610 on Hertzforge's public repository, open at main, states that the engine's pass
can therefore disagree with the control's error against the reference the test was given, in either
direction, and asks how the fix should count untrusted lines and which model a reachable judgment
should use. This article describes the code as it is; the issue is not resolved at main.

The prediction before a run, showing the peak drive needed and comparing the predicted responses
with the specification before the test, is offered for multi-shaker transient control by the
user guide of the open-source controller Rattlesnake, from Sandia National Laboratories
[@rattlesnakeguide]. Hertzforge's prediction was written from that idea as described in the guide's
prose only, with the reachable part computed as the published pseudo-inverse statement gives it
[@johansson2012; @balasubramanya2024]; no Rattlesnake code was read.

### 2.6 The Guards

The guards are the controller's and the law mathematics' rules, not results. What each implies is
derived as labelled.

**The line clamp** (`clamp.rs:62-74`, applied in the law mathematics). A line's new drive may not
exceed the larger of its old size and a base, times $10^{x/20}$ with $x$ the line growth limit; the
base is the largest in-band line times $10^{-f/20}$ with $f$ the growth floor. A line over the cap is
scaled down along its own direction, so it keeps its direction and may always shrink. At 6 dB and a
40 dB floor a line at rest may grow in one play to 0.01995 of the largest line. At the 120 dB that
`matrix`, `followed` and `tempered` ship with, the cap is a factor of $10^6$ a play and does not
bind; on `gradient` and `paired`, at 6 dB, it is a factor of 1.9953 (derived and checked).

**The peak clamp** (`clamp.rs:81-108`). Where a drive's peak would grow by more than its limit, the
drive is moved only part of the way, $D_{old} + s(D_{new} - D_{old})$, with the largest $s$ in
$(0, 1]$ that meets the cap, found by 40 bisection steps. The peak is convex in $s$, so the feasible
values form an interval and bisection finds its end (derived and checked).

**The controller's line cap** (`run.rs:1862-1880`). The controller applies its own cap, at most 120
dB a play (`MAX_RISE_DB`), from a base 40 dB under the largest line over all lines of the old drive
(`LINE_RISE_FLOOR_DB`). The law's base is the largest line inside the band, so where the largest line lies
outside the band the two bases differ by the ratio of the two (derived, not redone). The taper of the controller's cap at the record's ends was not checked.

**The coherence floor and the trusted share.** A control is trusted on a grid line when its multiple
coherence is at least the floor, 0.8 by default. The run holds when any control has fewer than 0.5 of
its band lines trusted (`MIN_TRUSTED_SHARE`, `limits.rs:208`). Code reading.

**The divergence rules** (`run.rs:3035-3081`). A rung ends as diverged when the last 3 errors rise
twice in a row by more than 5 percent each, or when the error exceeds 1.5 times the rung's best. For
an error growing by a factor $q$ each play from the rung's first play, $q$ over 1.5 trips at play 2,
and $q$ between 1.05 and 1.5 at play 3 (derived and checked).

**The plateau rule** (`run.rs:3067-3075`). Under the default rung rule a rung is left after at least
2 plays when the last error is within 5 percent either way of the best before it, or at the last
allowed play when the last is the best. The window is two-sided, so an error growing by up to 5
percent a play is read as settled; one that falls by 4 percent leaves, by 6 percent stays. Leaving a
lower rung also needs every control's best error at most 5 times its gate (derived and
checked).

The controller has further guards that this article does not derive: the law's time budget and
misses, the check of each answer, the drive ceilings, the bound on the first drive, the envelope
alarm and abort per control and the limit channels (`law.rs` in the controller crate lists these),
and the guard on drive the controls cannot see on a wide setup (`judge.rs` measures it and `run.rs`
holds or stops the run on it). Each applies to every law.

## 3. The Five Laws

@tbl-overview lists the five. All are declared in one file, `builtin.rs` of the law SDK, which also
holds the one constructor that both the controller's built-in laws and the laws' WebAssembly files
call, so a parameter means the same mathematics on either side.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Law | Step | Shapes | Model | On hardware |
|:-----------|:------------------------------------------------|:---------------|:-----------|:-----------|
| `matrix` | $g Z E$, through the regularized inverse | square, tall, wide | as identified | yes (default) |
| `gradient` | $g a H_m^{H} W E$, no inverse | square, tall, wide | as identified | simulator only |
| `paired` | per drive, from its paired control alone | square, tall | as identified | simulator only |
| `followed` | `matrix`’s step through a moving model | square, tall, wide | moves each play | simulator only |
| `tempered` | `matrix`’s step at a gain set line by line, with a step back | square, tall, wide | as identified | simulator only |

: The five shipped laws. "On hardware" is the arm gate of `SIMULATOR_ONLY` in `facts.rs`: a hardware
station refuses the four laws so marked. $E = R - Y$. {#tbl-overview}

```{=typst}
]
```

For each law the defaults are stated as they ship, from the law's declaration in `builtin.rs`. The
law mathematics crate has its own defaults, the ones a caller gets from `MatrixParams::default` and
the like; where they differ they are given beside the shipped value.

### 3.1 `matrix`: The Fixed-Model Regularized Inverse (The Default)

**What it does.** It corrects every drive between plays through the regularized inverse of the
model, line by line:

$$
D_0 = s\, Z R, \qquad D_{k+1} = D_k + g\, Z (R - Y_k),
$$ {#eq-matrix}

with $s$ the first drive's scale and $Z$ the inverse of @eq-tikhonov, then the line clamp and the peak
clamp (`matrix.rs:98-117`, `143-164`). A line whose matrix gives no inverse keeps the drive in force
and is counted as dropped.

**Source, and what is this effort's own.** Published: the iteration [@johansson2012, Eq. 3.1;
@balasubramanya2024; @wang2019] and the Tikhonov and truncated inverses [@schultz2019, Eqs. 10 and 13]
(cited). This effort's own: the control weights and the zero weight of an untrusted
control on a line; one $\mu$ for the whole band from the largest weighted singular value in it; the
interpolation of the model in magnitude and phase; the growth clamps.

**Its rate on an exact model.** With $H_m = H$, the drive iteration's eigenvalues are
$1 - g s_i^2/(s_i^2 + \mu^2)$ along the $i$-th right singular vector (derived and checked), and
the first drive at 0 dB leaves $\mu^2/(s_i^2 + \mu^2)$ of the reference in each direction (derived and checked).
Regularization changes the rate, not the point: under Tikhonov the fixed point is the weighted
least-squares drive whatever $\mu$ is. Because $\mu$ is set over the band, each direction's rate
depends on its singular value over the band's largest weighted singular value, on whichever line of
the band it lies. @tbl-matrix-rate and @fig-rate (a) give the plays a tenfold fall needs in a
direction, as the shipped defaults and the law mathematics' defaults give them.

```{=typst}
#block(breakable: false, width: 100%)[
```

| $s/s_{band}$ | Shipped (gain 0.25, floor 0.01) | Law mathematics (gain 0.5, floor 0.05) |
|---:|---:|---:|
| 1 | 8.0 | 3.3 |
| 0.1 | 8.1 | 4.5 |
| 0.05 | 8.4 | 8.0 |
| 0.01 | 17.2 | 118.6 |
| 0.005 | 44.9 | 464.0 |
| 0.001 | 929.1 | 11516.4 |

: Plays for a tenfold fall in one direction of `matrix` on an exact model, by the direction's singular
value over the band's largest weighted singular value, $s_{band}$ (derived and checked). Arithmetic on
an exact model, with no clamp, guard, model error or noise; not a score. {#tbl-matrix-rate}

```{=typst}
]
```

The shipped floor makes the strong directions slower (8.0 plays against 3.3) and the weak ones much
faster (17.2 against 118.6 at a hundredth of the band's largest singular value).

![Plays for a tenfold fall in one direction on an exact model, each law on its own axis. (a) `matrix`, by the direction's singular value over the band's largest weighted singular value, the axis that holds on every line of the band because $\mu$ is set over the band: at its shipped defaults (solid, circles) and at the law mathematics' defaults (dashed, squares). (b) `gradient` at its default gain of 0.5 (dotted, triangles), by the direction's singular value over the largest of its own line, because its scaling is set line by line. The two horizontal axes are not the same quantity, so the panels are not a comparison of the laws. Arithmetic on an exact model, with no clamp, guard, model error or noise; not a score and not a ranking. Points as derived and checked, joined by straight segments. Data: `data/fig2_rate.csv`.](figures/fig2_rate.png){#fig-rate fig-alt="Two log-log panels of plays for a tenfold fall. Panel a, matrix, against s over the band's largest singular value from 0.001 to 1: shipped matrix (solid, circles) stays near 8 plays from 1 down to 0.05, then rises to about 930 at 0.001; matrix at the law mathematics' defaults (dashed, squares) is lower at the strong end, about 3, and far higher at the weak end, about 11,500 at 0.001. Panel b, gradient, against s over its own line's largest singular value from 0.01 to 1: about 3 plays at 1, rising to about 17 at 0.5, about 460 at 0.1 and about 46,000 at 0.01." data="data/fig2_rate.csv"}

**Parameters.** @tbl-matrix-params.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Parameter | Shipped default | Range | Law mathematics | Written before the build |
|:----------------------|:----------|:----------------|:----------|:----------|
| `gain` | 0.25 | 0.05 to 1 | 0.5 | 0.5 |
| `regularization` | `tikhonov` | `tikhonov`, `truncate` | Tikhonov | Tikhonov |
| `floor` | 0.01 | 0.01 to 0.3 | 0.05 | 0.05 |
| `floor_relative_to` | `band` | `band`, `line` | band | band (implied by its floor's definition) |
| `condition_limit` | 1000 | 10 to 10,000 | none | 1000 |
| `start_scale_db` | 0 dB | -12 to 0 dB | 0 dB | 0 dB |
| `max_db_per_play` | 120 dB | 1 to 120 dB | 6 dB | 6 dB (1 to 9) |
| `max_peak_db_per_play` | 120 dB | 1 to 120 dB | 6 dB | not stated |
| `growth_floor_db` | 40 dB | 10 to 120 dB | 40 dB | not stated |

: `matrix`’s parameters: shipped (`builtin.rs`, `MATRIX`), the law mathematics' (`matrix.rs`,
`MatrixParams::default`; `clamp.rs`, `GrowthLimits::default`), and the list of candidate laws
written before the build. The condition limit is used by truncation only. {#tbl-matrix-params}

```{=typst}
]
```

`matrix` ships with Tikhonov regularization at a floor of 0.01 set over the band and a gain of 0.25,
where the law mathematics has 0.05 and 0.5. Its shipped growth limits, 120, 120 and 40 dB, are wider
than the law mathematics' 6, 6 and 40 dB, so the engine's drive guards, not the law's growth
limits, bound every play (Section 2.6).

**Its build.** `crates/hertzforge-mimo-twr-law-math/src/matrix.rs`, through `law.rs` (the walk over
lines), `inverse.rs`, `model.rs` and `clamp.rs`; declared in
`crates/hertzforge-law-sdk/src/twr_mimo/builtin.rs`. On main since pull request #523 (merge
`c8ecd60b`).

**Its stated limit**, from its declaration: "it inverts the model taken at the identification level,
so on a structure that changes with level it corrects toward that level's structure." To that the
derivations add the 90-degree limit of Section 2.3, the unreachable part of a tall setup, and,
under truncation, directions dropped for good.

### 3.2 `gradient`: The Step Along the Model's Adjoint (A Baseline)

**What it does.** It moves the drive along the model's conjugate transpose times the weighted
error, scaled per line by the largest singular value squared, and forms no inverse:

$$
D_{k+1} = D_k + g\, a\, H_m^{H} W (R - Y_k), \qquad a = \frac{1}{s_{max}(W^{1/2} H_m)^{2}} ,
$$ {#eq-gradient}

with the first drive the same step from zero at gain 1 (`gradient.rs:70-94`, `114-133`).

**Source, and what is this effort's own.** Published: the robust gradient-based iteration of Owens,
Hätönen and Daley [@owens2006], and its error evolution $e_{k+1} = (I - \beta G G^{T}) e_k$ with the
monotone condition $0 < \beta \|G\|^2 < 2$ as printed in the survey of Rogers and co-authors
[@rogers2024, Eq. 29 and Theorem 5] (cited). The update form is derived here from that error
evolution, since only the error form was copied from the source. This effort's own: the per-line normalization $a$, which makes the gain the step
in the strongest direction; the weights; the first drive at gain 1.

**What follows.** With $\beta = g a$, $\beta\|G\|^2 = g$, so the whole shipped gain range lies inside
the source's condition on an exact model; on a tall setup the error map's norm is exactly 1, since the
unreachable part is not reduced (derived and checked). On an exact model a direction falls by
$1 - g s_i^2/s_{max}^2$ a play, with $s_{max}$ the largest weighted singular value of that direction's
own line: it is never amplified, and it is slow. At the default gain a tenfold fall takes 3.3 plays at
$s/s_{max} = 1$, 5.97 at 0.8, 17.2 at 0.5, 459.4 at 0.1 and 46050.6 at 0.01 (derived and checked;
@fig-rate (b)). Because this scaling is set line by line while `matrix`’s $\mu$ is set over the band,
the two laws' rates are not on one axis, and this article does not compare them. The step is never
larger than the weighted error over $s_{max}$ (derived and checked). Under model error its eigenvalues
take the simple form $g\, c\, s_i^2/s_{max}^2$ only when the structure is a scalar $c$ times the
model, as the list of candidate laws written before the build states (derived and checked).

**Parameters.** Gain 0.5 (0.05 to 1); first drive scale 0 dB (-12 to 0); line growth limit 6 dB (1
to 9); peak growth limit 6 dB (1 to 12); growth floor 40 dB (10 to 120). The shipped defaults are the
law mathematics' own (`gradient.rs:39-47`; `builtin.rs`, `GRADIENT`).

**Its build.** `crates/hertzforge-mimo-twr-law-math/src/gradient.rs`; declared in `builtin.rs`. On
main since #523 (`c8ecd60b`). It runs on the simulator only.

**Its stated limit**, from its declaration: "it is slow in the model's weak directions and may need
many plays to reach a reference whose content lies there." It ships as a baseline. Its declaration
says that, since no inverse is formed, "nothing is amplified where the setup is ill-conditioned".

### 3.3 `paired`: One Control per Drive (A Baseline)

**What it does.** Each drive $j$ is paired with one control $i$ and corrected from that control's
error through that pair's own response, with no cross terms:

$$
D_{k+1,j} = D_{k,j} + g\, G_{ij} (R_i - Y_{k,i}), \qquad
G_{ij} = \frac{\overline{H_{m,ij}}}{|H_{m,ij}|^2 + \epsilon_j}, \qquad
\epsilon_j = \bigl(\beta \max_{\text{band}} |H_{m,ij}|\bigr)^2 ,
$$ {#eq-paired}

with $\beta$ the pair floor (`paired.rs:94-132`). A drive whose paired control is untrusted on a line
is held there. It takes square and tall setups, each with a stated pairing, and refuses a wide setup,
where two drives would share one control and work against each other. The shipped pairing, `spread`,
pairs drive $j$ with control $\lfloor j n/m \rfloor$, which on a square setup is drive $j$ with control
$j$; the alternative `in_order` pairs drive $j$ with control $j$.

**Source, and what is this effort's own.** The per-pair step is the single-input iteration applied
to each pair, and $G_{ij}$ is the one-by-one case of Schultz's Tikhonov inverse [@schultz2019, Eq.
13] (cited). The pairing rule and $\epsilon_j$ taken from the band's largest $|H_{m,ij}|$ are this
effort's.

**What follows.** Where it converges, every paired control is met exactly; on a tall setup the
unpaired controls are left where the drives put them, so the whole error is at least the
least-squares residual (derived and checked). Coupling sets whether it converges. On the square
two-by-two structure $H = [[1, c], [c, 1]]$ with exact diagonals, the walk diverges at every gain
whenever $1 - c$ has a negative real part; no smaller gain cures it. At gain 0.5 and floor 0.05 the
spectral radius is 0.7506 at $c = 0.5$, 0.9501 at 0.9 and 1.0499 at 1.1, which diverges; a coupling
in quadrature is milder, 0.6407 at $0.8j$ (derived and checked; the first version's "large
enough" was corrected by the independent check).

**Parameters.** Gain 0.5 (0.05 to 1); pair floor 0.05 (0.01 to 0.3); pairing `spread` (`spread`,
`in_order`); first drive scale 0 dB; growth limits 6 dB a line, 6 dB a peak, floor 40 dB, as
`gradient`. The shipped defaults are the law mathematics' (`paired.rs:43-51`); the pairing has no
default in the law mathematics and is set in `builtin.rs`.

**Its build.** `crates/hertzforge-mimo-twr-law-math/src/paired.rs`; declared in `builtin.rs`. On
main since #523 (`c8ecd60b`). It runs on the simulator only. It is written out in full as the
contributor's template.

**Its stated limit**, from its declaration: "on a structure whose drives couple strongly into each
other's controls the pairs work against each other and it does not converge." On a tall setup a
control no drive is paired with is not corrected directly.

### 3.4 `followed`: `matrix` With a Model That Follows the Plays

**What it does.** After each play, before the step, the model on each band grid line moves toward
what the play measured; then `matrix`’s step is taken through the moved model's Tikhonov inverse,
with $\mu$ recomputed from it (`followed.rs:638-900`). Two estimates are used, each where it is sound,
both from plays at the rung being played.

1. **One play.** Over Hann-windowed, half-overlapped segments of the grid's own length, the drive and
   response spectral matrices $G_{dd}$ and $G_{yd}$ are summed. On a grid line where the drive stands
   above the noise and the condition number of $G_{dd}$ is at most the condition limit, the play's
   response is $H_{play} = G_{yd} G_{dd}^{-1}$, and each control's row of the model moves toward it:

   $$
   H_{m,c} \leftarrow (1 - w\gamma_c^2)\, H_{m,c} + w\gamma_c^2\, H_{play,c},
   $$ {#eq-blend}

   with $w$ the update ratio and $\gamma_c^2$ that control's multiple coherence in the play, set to
   zero under the trust floor (the setup's coherence floor, or 0.8 where the setup states none).
2. **Two plays at one rung**, on grid lines the first estimate refused for conditioning or for the
   drive's level. With $dD$ and $dY$ the changes of drive and response over the $q$ record lines
   nearest the grid line, where the drive change stands above the noise,

   $$
   H_m \leftarrow H_m + w\,(dY - H_m\, dD)\, dD^{H} \bigl(dD\, dD^{H} + \delta I\bigr)^{-1},
   $$ {#eq-secant}

   with $\delta$ set from the drive noise, which comes from the parameter `noise_db`, accepted from
   -120 to -20 dB, so $\delta$ is never zero (`followed.rs:170`, `801-900`). The number $q$ of record
   lines is set by the record and the grid, not chosen.

The model carries across rungs; the two-play pair is cleared at a new rung. The trust mask stays the
identification's, so the update never changes which lines are corrected. Under a segmented call the
model moves once per play, after the last segment, one play late.

**Source, and what is this effort's own.** Published: the H1 estimate $G = S_{yu} S_{uu}^{-1}$
[@decuyper2002, Eq. 1] (cited); a Broyden update of the inverse in a multi-axis iteration
[@wang2019, Eqs. 15 to 19] (cited). The idea of moving the model between plays comes from
controllers' published descriptions and from two-step iterative learning control,
which corrects the model and then inverts it [@volckaert2011]; that paper's equations were not checked
for this article. This effort's own: the blend weighted by each control's coherence, the
noise and conditioning tests, the regularized two-play secant of @eq-secant, and the order (update,
then step). The multiple coherence and the windowed noise level are textbook results; no textbook
was read for them, so they are derived here.

**What follows.** With no noise and $G_{dd}$ invertible the one-play estimate is the structure
exactly, and the coherence the code computes is the multiple coherence of the control on the
drives (both derived and checked). If the estimate is exact and the coherence is $c$, the row's model
error is multiplied by $1 - wc$ each play: 0.75 at the shipped ratio of 0.25 and $c = 1$, a tenfold
fall in 8.0 plays (derived and checked). With $w = 1$, a value outside the accepted range of
0 to 0.5 (`followed.rs:167`), the two-play formula would give the model that minimizes $\|dY - H' dD\|_F^2 + \delta \|H' - H_m\|_F^2$, and the model error would move only along the drive change (derived and checked). As $\delta$ goes to zero with $q = 1$ it tends to
the update that carries Broyden's name, whose gain $1/\|dD\|$ grows without bound as the walk converges and
the drive change shrinks; the regularized gain is at most $1/(2\sqrt{\delta})$ whatever the change is
(derived and checked).

**`followed` is not Wang's update.** Wang and co-authors update the inverse by Broyden's rule and step
with an optimal complex learning gain found from an auxiliary step [@wang2019, Eqs. 15 to 19 and 20 to
26]. On a square setup with $Z = H_m^{-1}$, the model's inverse after the plain forward secant update
is given by Wang's Eq. 19, when its inner product is read as $\langle Z\,dy, s\rangle = s^{H} Z\, dy$:
this follows from the matrix-inverse identity that carries Sherman and Morrison's name (derived and
checked; the source's equations as copied do not fix the convention). Against that formula, the
two-play update differs in four ways: it updates the forward model, not the inverse; it regularizes
by $\delta$; it pools $q$ record lines; and it moves by $w$ (derived and checked). Its formula
reaches the plain secant only at $q = 1$, $w = 1$ and $\delta$ going to zero, none of which is a
setting of the shipped law: $w$ is accepted only from 0 to 0.5, $\delta$ is never zero and $q$ is not
chosen. Three more differences are code reading, the last two against the source's notes: the
two-play update runs only on grid lines where the one-play estimate was refused, and elsewhere the
model moves by the coherence-weighted blend of @eq-blend, which is not a secant
(`followed.rs:822-826`); the step goes through the Tikhonov inverse with a floor of at least 0.01, so
never through the model's exact inverse; and the gain is fixed, not Wang's optimal gain. No allowed
setting of the shipped law gives Wang's update (code reading).

**The noise test, as studied.** Before the one-play estimate on a grid line the code requires the
square root of the trace of $G_{dd}$ to exceed the noise multiple times one drive's noise
(`followed.rs:733-741`). For pure noise in each of $m$ drives, the square root of the trace is
$\sqrt{m}$ times one drive's noise, so the test compares the total over the drives with one drive's
noise. The threshold is therefore the noise multiple over $\sqrt{m}$ times the total noise of the $m$
drives: at the shipped multiple of 10, on pure noise the check script's threshold came to 10.09 times
the total noise for 1 drive, 4.99 times for 4 and 2.89 times for 12 (derived; the noise statistics
checked algebraically only; measured on pure noise, the square root of the trace was 0.991, 2.005 and
3.455 times one drive's noise). The two-play test does the same (derived and checked). The law's documentation says "more than noise_multiple times the
drive noise in amplitude", which does not say which. The drive noise is the response
noise referred to the drive through the model's largest singular value, the least strict of the
choices; this is the code's choice, not an error (derived). And the noise is not measured:
it is the parameter `noise_db`, -60 dB under the reference's rms by default, because the setup does
not state it.

**Parameters.** @tbl-followed-params.

```{=typst}
#block(breakable: false, width: 100%)[
```

| Parameter | Shipped default | Range | Law mathematics |
|:-------------------|:----------|:----------------|:----------|
| `gain` | 0.25 | 0.05 to 1 | 0.25 |
| `floor` | 0.01 | 0.01 to 0.3 | 0.01 |
| `update_ratio` | 0.25 | 0 to 0.5 | 0.25 |
| `condition_limit` | 1000 | 10 to 10,000 | 1000 |
| `noise_multiple` | 10 | 1 to 100 | 10 |
| `noise_db` | -60 dB | -120 to -20 dB | -60 dB |
| `start_scale_db` | 0 dB | -12 to 0 dB | 0 dB |
| `max_db_per_play` | 120 dB | 1 to 120 dB | 6 dB |
| `max_peak_db_per_play` | 120 dB | 1 to 120 dB | 6 dB |
| `growth_floor_db` | 40 dB | 10 to 120 dB | 40 dB |

: `followed`’s parameters: shipped (`builtin.rs`, `FOLLOWED`) and the law mathematics'
(`followed.rs`, `FollowedParams::default`). The trust floor is not a parameter: it is the setup's
coherence floor, or 0.8 where the setup states none (`DEFAULT_TRUST_FLOOR`, `followed.rs:89`). At an update ratio of 0 the law is `matrix`. {#tbl-followed-params}

```{=typst}
]
```

**Its build.** `crates/hertzforge-mimo-twr-law-math/src/followed.rs`, which builds on `matrix.rs`;
declared in `builtin.rs`. On main since #537 (merge `e182be54`); `followed.rs` was last changed, by one
line, in #548 (`21c3002a`), and the segmented join every law uses was last changed in #549
(`c106a93e`). It runs on the simulator only.

**Its stated limit**, from its declaration: "it learns only on lines the plays excite, it needs the
measurement noise stated (it is a parameter), and a model moved by noise or distortion corrects toward
the wrong structure."

### 3.5 `tempered`: `matrix` With a Gain Set Line by Line

**What it does.** The step is `matrix`’s, through the identification's Tikhonov inverse, but the
gain is set on each record line and each play:

$$
g_{line} = g \cdot \min(1, \mathit{margin}) \cdot f, \qquad
\mathit{margin} = \max\!\left(0, \frac{\gamma^2_{low} - \gamma^2_{floor}}{\gamma^2_{full} - \gamma^2_{floor}}\right),
$$ {#eq-tempered}

(`tempered.rs:363-377`, `561-563`), where:

- **The margin** is the identification's quality: $\gamma^2_{low}$ is the lowest multiple coherence
  of the weighted controls on the grid line nearest the record line, $\gamma^2_{floor}$ the setup's
  coherence floor (0.8 where it states none), and $\gamma^2_{full}$ the full-gain coherence. At the
  shipped values the margin's factor is 0 at a coherence of 0.8 and below, 0.6667 at 0.9, and 1 at 0.95
  and above (derived and checked).
- **The step factor** $f$ belongs to the grid line nearest the record line, judged on the weighted
  error power summed over that grid line's record lines. After a play whose error power grew there
  it is halved; otherwise it is multiplied by 1.5, to at most 1. It has no lower bound, and a tie
  counts as a fall.
- **The step back.** For each of 21 base-two third-octave bands, from 19.686 Hz to 2000.0 Hz with
  edges covering 17.54 Hz to 2244.9 Hz (derived and checked), the law keeps the lowest weighted error power of the
  rung and the drive that gave it. When a band's power is more than the step back over that best, 1 dB
  by default (a power ratio of 1.2589), the band's lines are given the best drive back instead of a
  step. Lines outside every band never step back. At a new rung the factors return to 1 and the bests
  are cleared.

**Source, and what is this effort's own.** Published: halving the learning gain when the error does
not decrease. Smolders describes the industrial iteration's gain as a diagonal matrix whose elements
are "adapted during each iteration, for example divided by two, until the performance cost function
... decreases" [@smolders2007, Section 4.2.2 and Algorithm 1], that is, a gain per channel adapted
over the whole record, not per frequency line (cited, as the notes give it). This effort's own: the
factor per grid line, its recovery by 1.5, the coherence margin, the step back per band, and the
clearing at a rung. The list of candidate laws written before the build stated the rule a little differently (a step
back when a band's error grew by more than 1 dB over the last play); the code steps back against the
rung's best, as its documentation states.

**What follows.**

- *Where every error falls, it is `matrix`.* The factor starts at 1 and stays there, the step back
  never fires, and at full margin every play is `matrix`’s step at gain 0.25 (derived and
  checked).
- *A run of rises is bounded.* Along an eigenvector the error grows by at most $1 + g f \rho$ a play,
  so a run of rises from $f = 1$, halving after each, multiplies the error by at most

  $$
  \prod_{k \ge 0} \bigl(1 + g\rho\, 2^{-k}\bigr) \le e^{2 g \rho} ,
  $$ {#eq-bound}

  and a divergence of the fixed-gain walk becomes a bounded rise. This is proved per eigen-direction
  only: for a line with several drives and a non-normal iteration matrix the argument does not cover
  the error's norm, though the independent check found no counterexample in 2000 non-normal
  two-drive draws (derived and checked per direction). On one line the first run of rises
  at $\rho$ of 12, 8 and 20 (phases 0, 70 and 50 degrees) grew 2, 2.19 and 8.89 times against bounds
  of 34.3, 14.3 and 136. A size error is cured after $\lfloor \log_2(g\rho/(2\cos\varphi)) \rfloor + 1$
  halvings when the ratio inside is at least 1 (derived and checked).
- *A phase of 90 degrees or more is never cured* (derived and checked: no factor contracts,
  Section 2.3). What the rule does instead was **measured on one line, not derived**: at 100 degrees, a fixed gain of 0.25
  grew the error 60.7 times over 59 steps of the walk, while `tempered` stayed within 1.1302 of the start without
  the step back and within 1.1239 with it, ending at 1.0085; the error never fell below its start
  (@fig-tempered a). That is what the list of candidate laws written before the build expected: a divergence turned
  into a stall.
- *After a step back the factor recovers at once*, so a rise and a step back net a factor of 0.75,
  not 0.5: code reading, under the assumptions of a linear, noise-free line wholly inside one band
  whose restored drive the line clamp does not cut.
- *Where the fixed gain diverges on a size error, the rule settled into a cycle whose mean gain is
  under the limit*, **measured on one line in three cases, with no proof**: at $\rho = 12$ and
  0 degrees, where the fixed gain grows 2.000 times a play, `tempered` fell 0.7478 times a play over
  plays 20 to 120; at $\rho = 8$ and 70 degrees (fixed 1.906) it fell 0.9891 times a play; at $\rho = 6$
  and 60 degrees (fixed 1.323), 0.9689 (@fig-tempered b).

![`tempered`’s rule on one record line, restated as a scalar walk by this effort's check script, with the structure over the model $\lambda$ and the reference 1. (a) A phase error of 100 degrees: the fixed gain of 0.25 (solid, circles) grows the error without bound; `tempered` without the step back (dashed, squares) and with it (dotted, triangles) holds it near its start. (b) A size and phase error of 8 at 70 degrees, outside the fixed gain's limit: the fixed gain grows the error, and `tempered`’s cycle of halving and recovery brings it down slowly. One line, no noise, no other drive; measured, not derived. Data: `data/fig3_tempered.csv`.](figures/fig3_tempered.png){#fig-tempered fig-alt="Two panels of error against step of the walk, on a log scale. Panel a, 100 degrees: the fixed-gain line (solid, circles) climbs steadily to about 60 times the start by step 60; the tempered lines without the step back (dashed, squares) and with it (dotted, triangles) stay just above 1 throughout. Panel b, size 8 at 70 degrees: the fixed-gain line (solid, circles) climbs off the top of the axes within about 15 steps; the tempered line (dotted, triangles) rises a little over the first few steps, then falls in a saw-tooth to about 0.3 by step 120." data="data/fig3_tempered.csv"}

**Parameters.** Gain 0.25 (0.05 to 1); floor 0.01 (0.01 to 0.3); full-gain coherence 0.95 (0.85
to 1); step back 1 dB (0.1 to 6 dB); first drive scale 0 dB; growth limits 120 dB a line, 120 dB a
peak, floor 40 dB (`builtin.rs`, `TEMPERED`). The law mathematics' defaults are the same except the
growth limits, 6, 6 and 40 dB (`tempered.rs:128-139`). The halving (0.5) and the recovery (1.5) are
constants, not parameters (`STEP_DOWN`, `STEP_UP`). The trust floor is the setup's coherence floor,
or 0.8 where it states none (`DEFAULT_TRUST_FLOOR`, `tempered.rs:69`).

**Its build.** `crates/hertzforge-mimo-twr-law-math/src/tempered.rs`; declared in `builtin.rs`. On
main since #548 (merge `21c3002a`). It runs on
the simulator only.

**Its stated limit**, from its declaration: "it guards against the error growing on a structure
unlike its identification; it does not correct toward that structure, and where every line's error
falls it is matrix." A poor identification gives it a small gain.

## 4. The Build in Hertzforge

**Where each part lives** (Hertzforge, github.com/Hertzforge/Hertzforge, main at `5f78e193`):

- `crates/hertzforge-mimo-twr-law-math/src/`: the laws' mathematics with nothing around it. `law.rs`
  the walk over record lines, the shape and the mask; `inverse.rs` the inverse and $\mu$; `model.rs`
  the model on its grid, its interpolation and the trust mask; `clamp.rs` the growth clamps;
  `predict.rs` the prediction before a run; `matrix.rs`, `gradient.rs`, `paired.rs`, `followed.rs`,
  `tempered.rs` the laws; `segment.rs` the split of a long record into segments and the join.
- `crates/hertzforge-law-sdk/src/twr_mimo/builtin.rs`: each law's declaration (name, parameters with
  ranges and shipped defaults, shapes, values it reports, its summary and stated limit) and the one
  constructor both the built-in laws and the law files call.
- `crates/hertzforge-mimo-twr-laws/src/`: the choice of a law by name or file; the built-in laws as
  the controller's (`native.rs`); a law file as the controller's (`wasm.rs`); what the law picker
  shows and the simulator-only list (`facts.rs`).
- `crates/hertzforge-mimo-twr/src/`: the controller: the law seam (`law.rs`), the run, its ladder, the
  reach hold, the judge and the guards (`run.rs`), and the defaults and limits (`limits.rs`).

**The commits on main.** `matrix`, `gradient`, `paired`, the controller and the prediction came to
main with pull request #523 (merge `c8ecd60b`); `followed` with #537 (`e182be54`); `tempered` with
#548 (`21c3002a`). The last change to the law mathematics and laws crates on main is #549
(`c106a93e`), the join of a segmented call; the law SDK's MIMO TWR module was last changed by #548.

**The study's commit against main.** The benchmark study ran on a runner built from `6eea7186`,
which is an ancestor of main. Over the law mathematics crate, the laws crate and the law SDK's MIMO
TWR module, `git diff 6eea7186 5f78e193` is empty: the laws are byte for byte those the study ran. In
the controller crate the diff touches 2 files: `run.rs`, 9 lines added and 6 removed, which reword the
messages of a stop and an abort as commands and add the cause to the error a station end returns; and
a test file, 35 lines added. No line of a law's arithmetic, a default or a guard's rule changes. The
derivations were made against `cf9ed5e5`; between it and main the same three law paths are unchanged
and `run.rs` changes only in message text with no line moved, so the line references here hold at
main.

**One build, two forms.** Each built-in law runs inside the controller and as a WebAssembly law file
from the same mathematics; the law file is held to the built-in law by the law crates' parity tests.
This article did not run them.

## 5. How the Descriptions Were Checked

No law, controller or build was run for this article. Its own scripts read the code and the saved
outputs of this effort's check scripts, and rerun one of those scripts to draw Figure 3. Each law's
update, origin and parameters were read from the code at main with `git show`. Each derived statement
comes from this effort's derivations: one agent derived each step and tested it with a NumPy check
script, and a second agent that did not write them redid them by hand, wrote its own numerical checks
for several steps, and found 14 faults in the first version, all corrected before this article was
written. Where a correction bears on a statement here it is said. The labels mean:

- **Cited**: printed in the source named, as the source's reading notes copy it. The independent
  check judged every citation against the notes, not against the source itself.
- **Derived and checked**: derived here, tested by a NumPy check script, and redone by hand by the
  independent check.
- **Derived, not redone**: derived here and tested by its script, but not redone by the independent
  check. Examples: the two bases of the line caps (Section 2.6) and that `matrix` settles at the
  reachable reference (Section 2.5).
- **Checked algebraically only**: the algebra was checked, the numbers were not recomputed
  independently. Examples: the exact-mode numbers for a moved resonance (Section 2.3) and the noise
  statistics of `followed`’s tests (Section 3.4).
- **Measured**: a result of a check script on one scalar line, not a derivation. Example: what
  `tempered` does where the fixed gain diverges (Section 3.5).
- **Code reading**: a rule read from the code, under stated assumptions where it has them. Examples:
  how `tempered` recovers its factor after a step back (Section 3.5), the trusted-share rule
  (Section 2.6), and the weights in $\mu$ (Section 2.2).

Every check script ends "checks failed: 0" after the revision. The scripts restate the code's
arithmetic in NumPy; they were not compared with the Rust code's output. Figures 2 and 3 are drawn
from the check outputs and from one check script's own walk, whose printed output, rerun for this
article, equals its saved output line for line (`code/README.md`).

## 6. Limits

**What this article does not claim.** It reports no score and no ranking, and says nothing about how
well any law does on any test. Every number is from this effort's check scripts on small made-up
cases, or from the code. Nothing here has run on hardware. Where a law's purpose is stated it is
intent, not a result.

**Steps not fully proved.** `tempered`’s bound on a run of rises is proved per eigen-direction only,
and its long-run behaviour where the fixed gain diverges is measured on one line in three cases
(Section 3.5). That an error turning the model's range always leaves a settled error strictly above
the least-squares residual is not proved (Section 2.1). `followed`’s
segmented path, `tempered`’s segmented path, the controller's tapered line cap and the full-level
branch of the rung rule were read, not checked. The equations of the two-step iterative learning
control paper credited for the idea of moving the model were not checked for these derivations.

**`followed`’s tests and noise.** The noise tests compare the total over the drives with one drive's
noise and refer the noise through the largest singular value (Section 3.4); the noise level is a
parameter the law is told. How these choices matter on a real test is not known.

**Comments that said otherwise.** At `5f78e193` the header of `builtin.rs` says every default there
is the law mathematics' own, and comments in `clamp.rs` and `limits.rs` give 120 dB as `matrix`’s
default growth limit without saying it is the declaration's, not the law mathematics'. The
declarations are what ships, and this article follows them. Hertzforge pull request #624, merged
on 2026-12-06 (`96e34ff9`), corrected those comments and changed no code.

**Issue #610.** A control judged against the reachable reference is judged on the trusted lines,
against the low-level model's projection of its reference (Section 2.5). The issue is open at main.

**Sources read in part.** Each reference says how much of it was read. Broyden's and Sherman and
Morrison's names are used for the forms that carry them; their papers were not read and are not
cited for any content. The identity that links Wang's update to the forward secant was derived here
and checked numerically. The multiple coherence and the windowed noise level were derived here, not
taken from a textbook.

**One build.** The descriptions are of main at `5f78e193`. A later change to a law changes what is
described here.

## Data Availability

Released with the article: `data/numbers.csv`, every number the article states with the file and the
key or line it was read from; the data behind each figure; and `data/stated_limits.csv`, the stated
limits the article quotes, under CC BY 4.0. The code that computes the numbers, draws the figures and
checks the text against the numbers is in `code/`, under the MIT license. The keys of `numbers.csv` are plain names. `code/primer_numbers.py` reads Hertzforge's public code and
the printed output of this article's own derivation checks, released in `code/`, with one fact from
`data/facts.csv`, so it can be rerun with a clone of the public Hertzforge repository whose `origin/main`
is set to `5f78e193` (`code/README.md`); so can the figures and the number check.

## Contribution Statement

Kevin Cross is the sole author. He chose the candidate laws and the defaults the shipped laws carry,
directed their implementation in Hertzforge, and directed this description of them.

## How This Was Made

This article was drafted with Claude Code, an AI coding assistant running Anthropic's Claude models,
under Kevin Cross's direction. The project's log of who did each step records: the derivations and
their revision, by a building agent (Opus tier as configured); their independent check, by a
separate reviewing agent that wrote its own NumPy checks (Opus tier as configured); and this
article's first draft, by a drafting agent (Opus tier as configured; the serving model not checked).
It also records this article's first independent review, by a separate agent that did not write the
draft (Opus tier as configured; the serving model not checked); the revision for that review's
findings, by the drafting agent (Opus tier as configured); and a second, focused review, by a
separate agent that wrote neither the draft nor the first review (Opus tier as configured).
The log has no rows for the building of the five laws or the controller, so how they were written is
not stated here. The author is responsible for every word, number and line of code.

## Acknowledgments

The iteration between plays, its gain and its convergence condition are the published work of A. T.
Johansson (Chalmers University of Technology); B. Balasubramanya (Virginia Polytechnic Institute and
State University); J. De Cuyper, D. Vaes, W. Dehandschutter, J. Swevers, M. Verhaegen and P. Sas;
K. Smolders (KU Leuven); and X. Wang, D. Cong, Z. Yang, S. Xu and J. Han, whose paper also gives the
Broyden update of the inverse and the optimal complex gain. The Tikhonov and truncated inverses used
by every law are R. A. Schultz's, from his paper at IMAC XXXVII (Sandia National Laboratories report
SAND2018-10773C), credited to Sandia National Laboratories. The gradient iteration is that of D. H.
Owens, J. J. Hätönen and S. Daley, with its error evolution and condition as printed in the survey of
E. Rogers, B. Chu, K. Moore, T. Oomen and Y. Tan. The one-input form of the 90-degree limit is that
of Owens, Hätönen and Daley, of T. J. Harte (University of Sheffield), of R. W. Longman and of J. J. A.
Eksteen (University of Pretoria). Halving the gain when the error does not fall is described by K. Smolders. The
idea of correcting the model and then inverting it is that of M. Volckaert, M. Diehl and J. Swevers.
The prediction before a run follows the idea as the user guide of Rattlesnake, the open-source
controller of Sandia National Laboratories, describes it, from its documentation only. The
structures and the process of the benchmark this primer serves come from the Open Benchmark Set
[@obs2026]. The computations use NumPy [@harris2020] and the figures Matplotlib [@hunter2007].

## References

## Implemented In

The five laws, the controller and the prediction are in Hertzforge,
https://github.com/Hertzforge/Hertzforge, main branch at commit `5f78e193`:
`crates/hertzforge-mimo-twr-law-math`, `crates/hertzforge-law-sdk/src/twr_mimo`,
`crates/hertzforge-mimo-twr-laws` and `crates/hertzforge-mimo-twr`. The figures' code is in this
article's `code/`.
