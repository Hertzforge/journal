# Data

Every value here is simulated. No hardware was tested and no control loop was run. The tables are the
studies' own results, as their scripts wrote them, except the seven named as derived below. All files are
CSV with a heading row unless stated. Levels, errors and gains are in dB; frequencies in Hz.

## Codes Used in Every File

| Code | Meaning |
|---|---|
| `family`, `model` | `box`, the box model; `frame`, the frames |
| `unit`, `draw` | The draw of input and layout (box) or the structure (frame; 100 and up in the main study) |
| `level` | The laboratory mounting, main study. `L0`, `L1`, `L2`, `L5`, `L10`, `L20`: the steps, named for their target mode shift in percent. `E3`, `E10`, `E30`: box modulus 3, 10, 30 times the field's. `H10`, `H1000`: frames with a host 10 or 1,000 times stiffer |
| `lab` | The laboratory mounting, first stage. `box_x`: box modulus x times the field's. `plate_1`, `plate_0.25`: fixture plates 1 and 1/4 inch thick. `host_x`: host modulus x times the field's. `suspended`: a soft suspension |
| `shift` | Median mode shift, percent |
| `fill`, `a`, `b` | The choice of cross terms: `zero`; `buzz` (main study) or `lab_id` (first stage), the buzz test; `indep` or `indep_drives`, independent drives; `min_drive`, minimum drive; `field`, the field's own; `floor` (first stage), a fit to every measured point, which no laboratory could make |
| `est` | The drive estimate: `plain` inverse; `tik_0.01`, `tik_0.001`, Tikhonov weights; `cut_100`, `cut_1000`, truncation at that condition number |
| `held` | 1, with the gain per line that sets the mean control level on target; 0, without |
| `control` | First stage: `ideal`, plain inverse; `limited`, Tikhonov weight 0.001; `held`, the same with the gain per line |
| `field` (as a key) | The field input. Box: `distributed`, `three`, `one`. Frames: `service`, `one` |
| `nc`, `ns` | Number of control points; number of shakers |
| `score` | `third octaves` or `whole band` |
| `band` | Frequency band, first stage |

A paired difference is the first choice's stress error less the second's, so a negative "buzz minus zero" is
a gain of the buzz test in the article. In those tables `units` is the number of draws or structures, `mean`
the mean over them, `low` and `high` the ends of the 90 percent interval, and `units_a_lower` the number in
which the first choice had the smaller error. Where `held` is not a column, the four regularized or truncated
estimates are with the gain per line and the plain inverse without it.

## `main_study/`

| File | What it holds, and its own columns | Used in |
|---|---|---|
| `T1_errors.csv` | Median over units of each score for every choice. `to`, stress error in third octaves over the more stressed half of the elements; `to_all`, over all elements; `to_worst`, the worst element, averaged over bands; `to_bias`, the mean signed error; `wb`, `wb_all`, `wb_worst`, `wb_bias`, the same over the whole band; `acc_to`, `acc_wb`, the acceleration error at the judged channels; `ctrl`, the rms miss of the control levels; `ctrl_worst`, the largest miss | Figure 4; Sections 4.2, 4.5, 5.4 |
| `T1b_errors_without_gain.csv` | The same without the gain per line: `to`, `wb`, `ctrl`; `ctrl_mean`, the mean signed miss | |
| `T2_condition.csv` | Condition of the response matrix, plain inverse: `cond`, median; `cond90`, 90th percentile; `cut100`, `cut1000`, share of lines over that condition number; `unmet001`, `unmet1`, share of lines on which independent drives miss a level by more than 0.01 and 1 dB. Medians over trials | Sections 3.5, 5.2 |
| `T3_power_over_minimum.csv` | Median drive power over that of minimum drive, dB, one column for each choice | Section 5.1 |
| `T4_buzz_minus_zero_to.csv`, `T4_buzz_minus_zero_wb.csv` | Paired difference, buzz test minus zero, third octaves and whole band | Figures 2 and 3; Sections 4.1 to 4.4 |
| `T4b_other_fills_minus_zero.csv` | Paired difference, the choice in `fill` minus zero | Sections 5.1, 5.2 |
| `T4c_buzz_minus_field.csv` | Paired difference, buzz test minus the field's own | Section 5.3 |
| `T4d_by_layout.csv`, `T4e_by_input.csv` | Buzz test minus zero, split by `nc` and by `field` | |
| `T4f_other_measures.csv` | Buzz test minus zero on the other scores of `T1_errors.csv`; `measure` says which | Section 10 |
| `T4g_without_gain.csv` | Buzz test minus zero without the gain per line | Figures 2 and 3; Sections 4.1 to 4.4 |
| `T4h_exploratory_among_fills.csv` | Paired difference, `a` minus `b`, among choices other than zero | Figure 5; Section 5.1 |
| `T5_gauge_choice.csv` | Choosing by truth gauge or by a fixed rule. `among`, the candidates; `rule`, the way of choosing; `share`, share of trials within 0.5 dB of the best; `low`, `high`, its 90 percent interval; `loss`, mean excess error; `least_cell`, the least share over drive estimates and layouts | Figure 6; Section 6 |
| `T6_power_rank.csv` | `rho`, rank correlation of differences in drive power with differences in stress error over the six pairs of four choices; `sign_agrees`, share with the same sign; `rho_buzz_zero`, for the one pair. `est` can be `all`, `level` can be `path` | Section 7 |
| `T6b_buzz_less_power.csv` | `share` of trials in which the buzz test needs less drive power than zero; `median_dB`, the median difference | Section 7 |
| `T7_identification_error.csv`, `T7b_identification_errors.csv` | Buzz test minus zero, and median errors, with an `H` that is exact or has 3 percent random error; the frames are 5 structures | Section 4.5 |
| `T8_exploratory_buzz_minus_zero_by_band.csv` | Mean difference in each third-octave band; the headings are the band edges, Hz | Section 4.1 |
| `boundary_box.csv`, `boundary_frames.csv` | The mountings, from the modes alone. `modulus`, box modulus over the field's; `cradle`, spring stiffness of the cradle in the generator's units; `host`, host modulus over the field's; `shift`, `shift_q1`, `shift_q3`, median and quartiles of the mode shift over modes that carry stress; `mac_share`, share of those modes matched with a modal assurance criterion of 0.8 or more; `modes_carrying`, `modes_lab`, `modes_field`, mode counts; `shift_share0`, `mac_share0` and `shift_share0.01`, `mac_share0.01`, the same counting every mode, and modes with 1 percent of their band's stress | Section 3.3; the axes of Figures 2 to 6 |
| `verdicts.json` | The hypotheses' verdicts and the values they rest on, as the analysis printed them. `H1` cells: gain, then its interval. `H2` crossing: the shift at which the interval reaches zero, `Infinity` where it does not | Table 1; Section 4.3 |
| `trials.csv.gz` | Derived: the scored trials, 99,840 rows, compressed. Keys, then `to`, `wb`, `ctrl` as above; `power`, total drive power in dB; `above_177`, mean stress error of the third-octave bands above 177 Hz; `g1_to` to `g4_wb`, the acceleration error at the first 1, 2 and 4 truth gauges on each score. A selection of columns from the full run files, without the plain inverse | `../code/tables.py` |

Derived from `trials.csv.gz` by `../code/tables.py`:

| File | What it holds, and its own columns | Used in |
|---|---|---|
| `power_pairs.csv` | For each step and unit, the mean over inputs, layouts and drive estimates of `a` minus `b`: `power_dB` and `error_dB` (third octaves) | Figure 7 |
| `buzz_less_power_by_estimate.csv` | `trials`; `less`, those in which the buzz test needs less drive than zero; `share`; `median_dB`; `gain_per_line`, 1 or 0 | Section 7 |
| `power_rank_without_zero.csv` | `rho` over the six steps and four estimates, among four choices and `without zero` | Section 7 |
| `gauge_choice_by_estimate.csv` | `share` within 0.5 dB of the best, by number of `gauges`, step and drive estimate | Section 6 |
| `fixed_rule.csv` | The same `share` for the rule "buzz test with Tikhonov, minimum drive with truncation" | Section 6 |
| `least_error_above_177.csv` | `least_median_dB`, the least median error above 177 Hz at each step, and the estimate and choice that gave it | Section 5.4 |

## `first_stage/`

One drive estimate, four broad bands. `stress` is the rms stress error over the more stressed half of the
elements in one band. `better` and `worse` are the shares of trials with a paired difference beyond 0.5 dB
in favor of the first choice and against it; `within3` is the share of trials within 3 dB. Tables with one
column for each choice name it in the heading. `T1`, `T3`, `T4` and `T15` have two or three heading rows.

| File | What it holds, and its own columns | Used in |
|---|---|---|
| `T1_by_lab.csv` | `median`, `p90`, `within3` of the stress error for each choice | Section 8 |
| `T1b_fit_everywhere.csv` | The `floor` fit: `count`, median, upper quartile | |
| `T2_by_lab_band.csv` | Median stress error by mounting and band | Figure 8 |
| `T3_bias.csv` | Medians of `stress_bias`, the mean signed error; `hot_bias`, the same over the 5 percent most stressed elements; `acc`, the acceleration error at uncontrolled points | Section 8 |
| `T4_control_layout.csv` | Median `stress` and `stress_bias` by control setting and layout | Section 8 |
| `T5_lab_id_minus_zero.csv`, `T5b_by_layout.csv`, `T5c_by_band.csv` | Paired difference, buzz test minus zero, by input, layout and band: `n`, `median`, `better`, `worse` | Section 8 |
| `T6_other_fills_minus_zero.csv`, `T7_lab_id_minus_field.csv` | Paired differences of the other choices minus zero (the first column names the choice) and of the buzz test minus the field's own | Section 8 |
| `T8_coherency_gap.csv` | `gap_...`, rms distance of a choice's coherency from the field's; `field_coh2`, mean coherence in the field | Section 8 |
| `T9_checks.csv`, `T14_exploratory_checks_by_band.csv` | Checks known before a test against the error after it. `check`: `pattern`, mismatch of the buzz test's level pattern with the field's; `unmet`, `unmet_share`, miss of independent drives and share of lines over 1 dB; `cond`, log condition number; `spread`, difference between two choices at the judged points; `drive_id`, `drive_zero`, drive power over independent drives; `back_id`, `back_zero`, `back_gain`, errors at held-back points; `field_coh2`; `modes_lab`, `modes_field`; `gap_lab_id`. `rho_error`, `rho_zero_error`, rank correlation with the buzz test's and zero's error; `auc_within3`, `auc_beats_zero`, area under the curve for telling those outcomes; `n_clear`, trials with a difference over 0.5 dB | Section 8 |
| `T10_by_pattern.csv` | Errors by the level pattern mismatch, in the bins of `bin`; `id_within3`, share of the buzz test's trials within 3 dB; `gain` split as `better`, `worse` | |
| `T11_sensitivity.csv`, `T11b_sensitivity_paired.csv` | As modeled, and with a unit difference and 3 percent noise added (first column) | |
| `T12_by_draw.csv` | `what`, a difference or an error, by draw or structure: `median`, its 95 percent interval `low`, `high`; `least`, `most`; `negative`, the number below zero | Section 8 |
| `T13_exploratory_above_first_mode.csv`, `T13b_exploratory_within3.csv` | Without the band from 20 to 150 Hz | |
| `T15_out_of_reach_share.csv` | Median share of lines on which independent drives miss a level by more than 1 dB, by layout | |
| `T16_by_draw_field_mounting.csv` | Derived by `../code/first_stage/by_draw.py`, field's mounting: `trials`; `zero_needs_more`, those in which zero needs more drive; `saving_dB`, median extra drive of zero; `gain_dB`, mean gain of the buzz test; `gain_one_source_dB`, the same for one coherent source | Section 8 |
| `H2_spread.csv` | Quartiles of the spread between the choices other than the field's own, by layout | Section 8 |
| `all_cells.csv` | Every combination: `n`; median `stress`, its 10th and 90th percentiles; `stress_bias`; `hot_bias`; `share_within_3dB`; `acc`; `ctrl`; `modes_field`, `modes_lab` | |

## Numbers in the Article That Are Not in These Tables

These were read from the models or from short side runs whose tables were not saved:

- Section 2: fewer than 3 percent of lines are carried by one mode.
- Section 3.3: the cradle's six low modes and their 9 percent of the stress response.
- Section 3.6: the share of stress below the first elastic mode, about 1 percent (box) and 61 percent (frames).
- Section 8: the gains of 0.9 and 0.4 dB and the earlier reversal at a Tikhonov weight of 0.01; the 0.1 dB cost
  of unequal or partly related drives in the buzz test; the 1.5 percent mode shift on the frames; the 0.3 dB
  reversal at that weight for the frames on a soft suspension; that the spread among the choices other than
  zero hardly changed from 6 to 12 control points on 6 shakers (0.64 to 0.61 dB on the box model, 0.51 to 0.54
  dB on the frames; `H2_spread.csv` counts zero among the choices).
- Section 9: independent drives missed the levels on 97 to 100 percent of lines in four draws.
