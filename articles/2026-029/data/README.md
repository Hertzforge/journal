# Data

The result tables behind the article's figures and simulated numbers. Every value is simulated: no hardware was used.
The data are under CC BY 4.0.

## Words Used in Every Table

- `structure`: `barc` is the box with its bolted component (the Box Assembly with Removable Component); `frame0`,
  `frame1` and `frame2` are the three frames. In `structures` and `set`, `demonstration` is the box and `frames` is the
  three frames pooled.
- `condition` (or `model_error`): `exact`, the model is right and there are no gauge errors; `noise`, exact model with
  gauge errors; `small`, `medium`, `large`, model error of that size with gauge errors; `lost`, medium with one point
  lost; `half`, medium with one channel reading half; `plate`, the box expanded with a plate model of itself;
  `uni_channels`, medium, uniaxial gauges with as many channels as the triaxial layout; `uni_places`, medium,
  uniaxial gauges at that many places. The last six are not all used in the article.
- `layout`: `ei`, Effective Independence; `stress`, stress-aware; `random`; `ei_band`, Effective Independence for one
  band only (not used in the article). `designed` is `ei` and `stress` together.
- `fit`: `f1.0`, `f1.5`, `f2.0`, all modes within that factor of the band, `f1.5` being the article's fit; `prior`, the
  prior-weighted fit.
- `partition`: `narrow`, `octave` or `wide`, the three ways the range was divided. `low_hz`, `high_hz` (`low`, `high`):
  the band's edges in Hz.
- Counts of modes: `inside`, inside the band; `fit1.0`, `fit1.5`, `fit2.0`, those each fit uses, rigid-body modes
  included; `cumulative`, all up to the band's top; `rank99`, independent shapes holding 99 percent of the response.
- Errors in dB, one value a case (one flight, one layout, one band): `level`, rms over the held-out directions of the
  band's acceleration level error; `level_loud`, the same over the louder half of them; `line`, rms over directions and
  frequency lines; `stress`, rms over the more heavily loaded half of the stress locations.
- `_p10`, `_p50`, `_p90`: 10th, 50th and 90th percentile over cases. `nan`: not computed for that row. `inf`: not
  reached, or no finite value.
- Shares run from 0 to 1 unless the name says `percent`. A pass is false when the true error is over 3 dB, and a fail is
  false when it is 3 dB or less.

## Files

| File | Used for | Made by (`code/`) |
|---|---|---|
| `box_points.csv` | Figure 1 | `study/models.py` |
| `error_by_count.csv` | Figures 2, 5 and 8, Section 4.5 | `study/analyze.py` |
| `channels_needed.csv` | Figure 3, Section 4.2 | `study/analyze.py` |
| `h1_rank_correlations.csv` | Figure 3, H1 | `study/analyze.py` |
| `error_by_ratio.csv` | Figure 4 | `study/analyze.py` |
| `rates_by_structure.csv` | Figure 7, Sections 5.1 to 5.3 | `study/extra_tables.py` |
| `count_rule.csv` | Figure 6, Sections 5.1 and 5.2 | `study/extra.py` |
| `threshold_3db.csv` | Figure 6, Section 5.3 | `study/indicators.py` |
| `laboratory_match.csv` | Figure 9, Section 7 | `study/lab_summary.py` |
| `prior_check.csv` | Figure 8, Section 6 | `study/extra.py` |
| `model_error.csv` | Section 3.2 | `study/extra.py` |
| `band_modes.csv` | Section 4.2 | `study/analyze.py` |
| `predictors.csv` | Section 4.2 | `study/extra.py` |
| `channels_needed_by_fit.csv` | Section 4.2 | `study/extra_tables.py` |
| `h2_two_to_four_times.csv` | Section 4.3, H2 | `study/analyze.py` |
| `uniaxial_places.csv` | Section 4.4 | `separate_check/placement.py` |
| `h3_level_and_stress.csv` | Section 4.5, H3 | `study/analyze.py` |
| `separate_simulation.csv` | Section 5.1 | `separate_check/sampled_signals.py` |
| `other_error_kinds.csv` | Section 5.2 | `separate_check/other_errors.py` |
| `threshold_set.csv` | Section 5.3, H4 | `study/indicators.py` |
| `constructed_case.csv` | Section 5.4 | `separate_check/constructed_case.py` |
| `choose_points_refusal.csv` | Sections 3.3 and 5.5 | `study/choose_points_refusal.py` |
| `placement_checks.csv` | Section 5.5 | `separate_check/placement.py` |
| `indicator_rank.csv` | Not quoted; released with the study | `study/indicators.py` |

## Columns

Columns explained above are not repeated.

- `box_points.csv`: `role`, `candidate` (a gauge may go there) or `held out`; `x_in`, `y_in`, `z_in`, coordinates in inches.
- `error_by_count.csv` (nine narrow bands): `places`, gauge places; `channels`; `flight_bands`, cases in the row;
  `share_level_3db`, `share_stress_3db`, share of cases with that error at 3 dB or less.
- `channels_needed.csv`: `error`, `level` or `stress`; `channels`, the fewest tried from which the median error stays at 3 dB or
  less, `inf` if none did.
- `channels_needed_by_fit.csv` (medium model error, `ei`): `channels`, as above for the level error;
  `level_p50_at_90_channels`, the median level error in dB at the largest layout.
- `h1_rank_correlations.csv`: `bands`; `bands_met`, bands where 3 dB was reached; `inside`, `fit1.5`, `rank99`, `cumulative`, here
  the rank correlation of the channels needed with that count of modes; `ratio_to_fitted_p50`, `ratio_to_fitted_p90`,
  channels needed over fitted modes, bands met only.
- `h2_two_to_four_times.csv`: `bands`, bands that could reach four times the fitted modes; `pairs`, compared cases;
  `error_at_4x_p50_db`, median level error at four times; `drop_2x_to_4x_p50_db`, `drop_p10_db`, `drop_p90_db`, fall in level
  error from two to four times, median, 10th and 90th percentile.
- `h3_level_and_stress.csv`: `level_good`, cases with a level error of 3 dB or less; `stress_bad_share`, share of those with a stress
  error over 3 dB; `level_bad_stress_good`, share of the cases with a level error over 3 dB whose stress error is not;
  `ei_minus_stress_layout_stress_db_p50`, median fall in stress error from the `ei` to the `stress` layout, in dB;
  `same_level_db_p50`, the same for the level error; `same_stress_db_p50_channels_under_fitted` and
  `same_stress_db_p50_channels_over_2x`, the stress fall where the channels number fewer than the fitted modes, and over twice them.
- `error_by_ratio.csv` (all bands): `ratio_from`, `ratio_to`, the range of channels over fitted modes; `flight_bands`, cases.
- `rates_by_structure.csv`: `layouts`, the layouts pooled (`1.5 or more`: at least 1.5 channels a fitted mode); `truth`, the error judged;
  `check`; `cases`; `passes`, cases the check passes; `false_passes`; `false_pass_percent`, of the passes;
  `false_fail_percent`, of the good cases. Narrow and octave bands; the leave-one-out rows, narrow only.
- `count_rule.csv`: `channels_over_fitted_at_least`, the multiple required, or `virtual flights` for the rehearsal;
  `flight_layout_bands`, cases; `passes_share`; `false_pass_of_passes`; `false_pass_of_bad`; `false_fail_of_good`;
  `false_pass_p5`, `false_pass_p95`, interval of `false_pass_of_passes` over 400 redraws of the flights; `passed_error_p50_db`,
  `passed_error_p95_db`, true error of the cases passed.
- `threshold_3db.csv`, `threshold_set.csv`: `truth`, the error judged; `indicator`, the check: `virtual_level` and `virtual_stress`, the
  rehearsal; `loo_line_worst`, leave-one-out by line, worst gauge; `loo_line`, the same as an rms over gauges; `loo_level` and
  `loo_level_worst`, by band level, rms over gauges and worst gauge; `loo_level_loud`, over the louder half; `loo_misfit`, share of the
  gauges' mean square left unexplained; `modes_over_channels`, `inside_over_channels`, fitted and inside modes over channels;
  `cond`, condition number; `... <= 3 and ...`, two checks together. `threshold`, the limit applied: 3 dB in the first file, and in
  the second the limit that gave 5 percent false passes on 20 flights of the box. `set`: `set on`, those 20 flights;
  `demonstration, other flights`, the box's other 20; the rest say what they are. Other columns as in `count_rule.csv`.
- `indicator_rank.csv`: `share_good`, share of cases at 3 dB or less; `rank_correlation`, of the indicator with the true error.
- `predictors.csv` (`ei`, level error): `predictor`, the count of modes; `bands_met`; `channels_over_predictor_p10`, `p50`, `p90`, `max`,
  channels needed over that count; `scatter_octaves`, standard deviation of its base-2 logarithm;
  `held_constant`, `partial_rank_correlation`, the rank correlation with that other count held constant.
- `model_error.csv`: `units`; `modes` compared; `frequency_error_p50_percent`, `frequency_error_p90_percent`; `best_mac_p50`,
  `best_mac_p10`, best modal assurance criterion with any mode of the unit; `share_mac_under_0.9`.
- `other_error_kinds.csv`: `error_kind`, `medium` being the rehearsed kind; `units`; frequency error and MAC as above;
  `rehearsal_*` and `rule_*`, false passes and false fails of the rehearsal and of the 1.5 rule, by level and by stress;
  `level_p50_db_where_rule_met`, `stress_p50_db_where_rule_met`, median true errors where the rule is met.
- `separate_simulation.csv`: `units`; `averages`; `channels_over_fitted_at_least`; `cases_passed`; `false_pass_percent`;
  `false_fail_percent`.
- `laboratory_match.csv` (octave bands): `inverse`, `plain` or `tikhonov` (weight 0.001); `points`, triaxial control points;
  `gauge_db`, error at the controls; `level_db`, acceleration away from them; `stress_db`; `stress_median_signed_db`, the signed median over
  the stress locations; `stress_highest_db`, the largest signed error; `share_gauges_within_1db`, share of cases that met the
  controls within 1 dB; `of_those_share_stress_over_3db`.
- `prior_check.csv` (nine narrow bands, medium model error, `ei`): `prior`, the loads assumed: `loads where they act`; `loads all over the
  article`, the wrong place; `equal independent modal forces`, no knowledge of the loads.
- `choose_points_refusal.csv`: `triaxial_points` asked for; `channels`; `modes` in the range; `shapes_over_1_percent`, singular values
  of the shapes at all candidate places over 1 percent of the largest; `condition_all_candidates`, condition number with a gauge at
  every candidate; `result`, `accepted` or the message.
- `placement_checks.csv`: `places_offered`, on the article only or also on the host; `modes_planned` of `modes_total`;
  `condition`, the layout's condition number; empty where refused.
- `uniaxial_places.csv`: `uniaxial_places` the layout uses; `x_channels`, `y_channels`, `z_channels`; `triaxial_places`, for the same
  number of channels.
- `constructed_case.csv`: `target`, target direction; `error_db`, expanded over true there; `worst_gauge_left_out_db`,
  `condition` and `check`, the same for all rows.
