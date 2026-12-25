# Data

Result tables of two simulation studies and of the independent checks. Every value is simulated, on linear models with exact responses, or arithmetic. Nothing was measured. License: CC BY 4.0, copyright 2026 Kevin Cross. The tables are written by `../code/make_tables.py`.

The solved models, the stress spectra and the run logs are not included. One early form of the annex average, withdrawn on review, is left out of the damage tables.

## Words Used in Several Tables

- `model`, `structure`, `structures`: `box` is the box model; `frames` the frames together; `frame0` to `frame4` the single frames of the damage study.
- `trial`: number of the trial, which is also the seed of its random draw. For the frames it is the number of the structure.
- `setup`: `field_structure` (the field structure itself, where the reference can be met), `lab_12_controls`, `lab_24_controls` (the laboratory, 12 drives).
- `drive_estimate`: `plain_inverse`; `regularized` (Tikhonov, weight 0.001); `levels_only` (a method that reads only the levels).
- `way`: how the margin was added. `uniform`: one factor on the whole matrix. `levels only, cross terms left`: autospectra raised, cross terms kept as numbers. `coherence held`: levels scaled with coherence and phase kept. `unequal 3,1.5,0`: dB asked on x, y and z.
- `rule`, `candidate`: how the events were combined.
  - `damage_weighted_sum`: the damage-weighted sum. `sum_lowered_to_touch`: the same, lowered at each line until it touches the level wanted in one direction.
  - `per_axis`: damage axis by axis, with the averaged coherence and phase. `per_axis_no_cross`: the same without cross terms. `per_axis_q10`: the same through oscillators of amplification 10.
  - `directional`: damage over all directions. `directional_fit_complex`, `directional_covering`: the same fitted over complex directions, or made to cover every direction. `directional_q10`: through oscillators of amplification 10.
  - `principal`: damage along the principal directions of the averaged matrix.
  - `stress_fit_5`, `stress_fit_20`: fitted to the damage at 5 or 20 stress points of an exact model. `stress_fit_20_wrong_model`: at 20 points of a model with wrong frequencies and damping.
  - `one_axis_at_a_time`: each axis tested alone. `events_in_turn`: the events run one after another.
  - `boundary_only`: the events' own base motion, scored against the stress in the field structure. The other rules are scored against the stress under that base motion.
- `family`: `mixed` (each event is six forces from three sources) or `coherent` (each event is one source at one place).
- `axes`: number of base axes driven. `exponent`: the fatigue exponent b. `mission`: number of the mission and its seed.
- Statistics over stress points: `min` or `least`, `p5`, `med` or `median`, `p95`, `max` or `most`. `width90` is `p95` less `p5`.
- `_db` marks dB. A change in rms stress is a change in level. In the damage tables the value is the error in equivalent level; a negative value is an under-test.

## Tables of the Margin Study

`margin_changes.csv`: medians over trials for every experiment (Sections 4 and 5, Figures 1 and 3).

| Column | Meaning |
|---|---|
| `model`, `setup`, `drive_estimate`, `way` | As above |
| `kind` | The experiment: `way` (a way of adding a margin), `mismatch` (the test without margin against the field), `annex cap` (the package's annex method with and without its cap), `changes with level` (imposed changes of damping and frequency), `control error` (a control error of 1 dB standard deviation that differs between the two tests) |
| `tier` | Size of the imposed change: `realistic` or `strong` |
| `how` | `drives raised` without controlling again, or `reference held` |
| `time_ratio` | Service time over test time, for the annex method |
| `margin_db` | Margin asked, dB |
| `asked_db` | Compression and margin asked together, dB |
| `trials` | Number of trials |
| `quantity` | What is summarized: `stress` (rms stress over the whole band), `stress_hot` (the tenth of points most stressed in the field), `stress_line` (each frequency line), `stress_band` (each third octave), `acc` and `acc_line` (acceleration at interior points), `control` and `control_line` (levels at the controls), `control_gain` (what the annex method raised the levels by), `bound_low` and `bound_high` (the bound of Section 4.5, by line), `outside_bound` (largest amount by which any response passed the bound), `lines_held` (share of control levels held by the cap), `stress_over_highest_record` (rms stress over the highest of the records) |
| `statistic` | The statistic over points in one trial: `min`, `p5`, `med`, `p95`, `max`, `mean`, `below0` (share of values below zero), `value` (a single number) |
| `median`, `lowest`, `highest` | Median, lowest and highest trial of that statistic; dB, or a share from 0 to 1 for `below0` and `lines_held` |

-3000 is a numerical floor: the smallest eigenvalue was zero or negative through rounding, so there is no lower bound at that line.

`margin_ways_by_trial.csv`: one row for each trial, setup, drive estimate and way (Sections 4.1 to 4.5).

| Column | Meaning |
|---|---|
| `model`, `trial`, `setup`, `drive_estimate`, `way`, `margin_db` | As above |
| `stress_min_db`, `stress_p5_db`, `stress_med_db`, `stress_p95_db`, `stress_max_db` | Change in rms stress, whole band, over stress points |
| `points_fall_share` | Share of stress points whose rms stress fell, 0 to 1 |
| `third_octaves_fall_share` | The same, counting each third octave at each point |
| `line_min_db`, `line_max_db` | Smallest and largest change at one frequency line |
| `bound_low_median_db`, `bound_high_median_db` | Median over lines of the bound of Section 4.5; empty where it was not computed |

-3000 is a numerical floor: the smallest eigenvalue was zero or negative through rounding, so there is no lower bound at that line.

`margin_models.csv`: the models, by trial.

| Column | Meaning |
|---|---|
| `model`, `trial` | As above |
| `lines`, `stress_points`, `interior_channels` | Number of frequency lines, stress points and interior acceleration channels |
| `condition_median_field_structure`, `condition_median_lab_12_controls`, `condition_median_lab_24_controls` | Median over lines of the condition number of the frequency response to the controls |

`level_over_field.csv`: where the margin is stated (Section 5, Figures 4 and 5).

| Column | Meaning |
|---|---|
| `model`, `trial`, `setup`, `drive_estimate` | As above |
| `stated_on` | `controls`, `interior gauges`, or `model stress` with the error of the model's frequencies in percent |
| `scale_db` | dB put on the whole matrix |
| `stress_p5_db` | Level of rms stress over the field that 95 percent of points reach |
| `stress_mean_db`, `stress_p95_db` | Mean and 95th percentile over points |
| `share_under_field`, `share_under_margin` | Share of points under the field, and under the field plus 3 dB |

`one_of_two_controls.csv`: one of two controls raised (Section 4.4, Figure 2).

| Column | Meaning |
|---|---|
| `coherence` | Coherence between the two controls |
| `margin_db` | Margin on one of them |
| `low_db`, `high_db` | Smallest and largest computed change in a linear response |
| `formula_low_db`, `formula_high_db` | The same from the closed form |

`weight_sweep.csv`: the effect of the regularization weight (Section 4.3; an independent check).

| Column | Meaning |
|---|---|
| `model`, `trial`, `setup` | As above |
| `weight` | Regularization weight; `none` is the plain inverse |
| `stress_change_3db_p5_db`, `stress_change_3db_med_db`, `stress_change_3db_p95_db`, `stress_change_3db_min_db` | Change in rms stress when levels are raised 3 dB and cross terms are left |
| `stress_over_field_p5_db`, `stress_over_field_med_db`, `stress_over_field_p95_db` | Rms stress over the field, without margin |

`unseen_part.csv`: references that differ in the part the drive estimate discards (Section 4.2; an independent check).

| Column | Meaning |
|---|---|
| `model`, `trial`, `drive_estimate` | As above |
| `stress_change_less_factor_2_db` | Largest difference between the change in stress and 3.01 dB, a factor of 2 |
| `control_level_change_least_db`, `control_level_change_most_db` | Smallest and largest change of a control's rms level |

## Tables of the Damage Study

`missions.csv`: one row for each mission and rule, life ten times the test (Section 6, Figure 7).

| Column | Meaning |
|---|---|
| `structure`, `family`, `axes`, `exponent`, `mission`, `rule` | As above |
| `median_db`, `p5_db`, `p95_db`, `least_db`, `most_db` | Error in equivalent level over stress points, by Dirlik's formula |
| `share_under_1db` | Share of points more than 1 dB low |
| `least_narrowband_db` | Lowest error by the narrowband damage formula |
| `stress_ratio_max` | Largest ratio, over points, of rms stress in the test to the highest in any event |
| `extreme_stress_db` | Largest exceedance of the expected peak stress of the service life by that of the test |
| `extreme_response_axes_db`, `extreme_response_directions_db` | The same from oscillators, on the axes alone and over all directions |
| `density_ratio_axis`, `density_ratio_direction` | Largest ratio of the test's spectral density to the highest event's, on an axis and in any direction |
| `rms_ratio_axis` | The same for rms level on an axis |

The last eight columns are empty for rules they were not computed for.

`combination_rules.csv`: the same by group of missions (Section 6.5).

| Column | Meaning |
|---|---|
| `structures`, `family`, `axes`, `exponent`, `rule` | As above |
| `missions` | Number of missions |
| `median_db`, `width90_db` | Median over missions of the median point and of the width |
| `least_db`, `most_db` | Lowest and highest point in any mission |
| `share_of_points_under_1db`, `share_of_missions_with_under_1db` | Mean share of points more than 1 dB low, and share of missions with such a point |

`caps.csv`: caps on exaggeration against the stress (Section 6.6).

| Column | Meaning |
|---|---|
| `structures`, `candidate`, `missions` | As above |
| `time_ratio` | Service time over test time |
| `rule` | The cap: spectral density over 4 on an axis or in any direction, or rms over 2 on an axis. ASD is the spectral density of acceleration |
| `stress_over_2` | Missions in which stress somewhere passed twice its service value |
| `rule_fires` | Missions in which the cap acted |
| `missed` | Missions in which stress passed twice its service value and the cap did not act |
| `false` | Missions in which the cap acted and stress did not |

`extreme_response.csv`: the extreme response check at 10 to 1 (Section 6.6).

| Column | Meaning |
|---|---|
| `structures`, `candidate`, `missions` | As above |
| `stress_db_median`, `axis_db_median`, `direction_db_median` | Median over missions of the largest exceedance: in stress, from oscillators on the axes, and from oscillators over all directions |
| `axis_says_less`, `direction_says_less` | Missions in which the oscillators read below the stress |
| `axis_worst_miss_db`, `direction_worst_miss_db` | The most they read below it; negative when they never did |
| `corr_axis`, `corr_direction` | Correlation with the exceedance in stress, over missions |

`rainflow_points.csv`: the damage formulas against rainflow counts of simulated histories (Section 8).

| Column | Meaning |
|---|---|
| `structure`, `family`, `mission`, `rule` | As above |
| `point` | Number of the stress point |
| `rainflow_db`, `dirlik_db`, `narrowband_db` | Error in equivalent level, by rainflow counts and by the two formulas |
| `se_db` | Standard error of the rainflow value |
| `service_dirlik_over_rainflow_db`, `service_narrowband_over_rainflow_db` | Service damage by each formula over that by rainflow counts, as equivalent level |

`like_events.csv`: arithmetic (Section 6.4, Figure 6). `events`: number of like events with equal shares of the time. `exponent`: b. `excess_db`: excess of the damage-weighted sum.

## Tables of the Independent Checks

`annex_average.csv`: the package's annex method on 40 missions (Section 6.3, Figure 7), and `mission_rules_check.csv`: three rules on the check's own missions (Sections 6.4 and 6.5).

| Column | Meaning |
|---|---|
| `structures` or `structure`, `family`, `rule` | As above; the rule `average` is the average by time |
| `missions_made` | How the check's missions were drawn: family, number of events, how levels were set and their scatter. `opposed pair` is two events in opposed directions in the named plane |
| `missions` | Number of missions |
| `median_db`, `width90_db`, `least_db`, `most_db` | As in `combination_rules.csv` |
| `missions_with_a_point_under_1db` | Missions with a point more than 1 dB low |

`rainflow_low_points.csv`: rainflow counts where Dirlik's formula reads lowest (Section 6.4).

| Column | Meaning |
|---|---|
| `structure`, `family`, `mission`, `exponent`, `rule`, `point` | As above |
| `dirlik_db`, `rainflow_db`, `standard_error_db` | Error in equivalent level by the formula and by counts, and the standard error of the counts |

`foot_motion.csv`: the loss of the rigid base motion on the box model, six missions of each family (Section 6.7).

| Column | Meaning |
|---|---|
| `family` | As above |
| `motion_applied` | What drove the component's feet: the full motion, its rigid fit in six axes, or the three translations of that fit |
| `median_db`, `width90_db`, `least_db`, `most_db` | As in `combination_rules.csv`, against the stress in the box structure |

`single_numbers.csv`: numbers printed once. `quantity`, `value`, `unit`; `section` of the article; `source`, the script under `../code` that gives it.
