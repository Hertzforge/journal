# Data

The data are under CC BY 4.0. **Every value is simulated**, open loop, on linear models with assumed
fleets. No measured record is included.

Shares, contents and confidences are fractions from 0 to 1, except in `separate_checks.csv`, which gives
its own unit. Columns ending in `_db` are decibels, `_deg` degrees, `_hz` hertz. `p5`, `p50`, `p95` and
similar are percentiles; `q25` and `q75` are quartiles. An empty cell was not computed.

## Columns Used in Several Tables

- `structure`: `box` (box and component), `frame` (benchmark frame; "frame, 6 controls" and "frame, 12
  controls" are the two frames of the first study).
- `spread` (first study): `base`; `base, second draw`; `half`; `double`; `forces vary only`; `structure
  varies only`.
- `fleet` (second study): number of the separately drawn fleet. `variation`: `base`, or `no overall
  level` for the exploratory fleet with no overall flight level.
- `controls`, `records`, `flights`, `averages`, `units`: counts.
- `method`: the interval or matrix scored.

## First Study

**`scale_for_coherence.csv`** (figure of scales). `scale`; `flights`; `entries`, pair-and-line entries;
`mean_content` of a normal 90 percent interval; `share_outside_88_to_92` and `share_outside_85_to_95`,
share of entries whose content is outside those percentages; `share_above`, `share_below`, mean share of
flights over and under the interval; `distance_from_normal_median` and `_p90`, distance of the
distribution from a normal one; `share_nearest_normal`, share of entries for which this scale is nearest.

**`spread_by_coherence.csv`** (figure of phase). `coherence_from`, `coherence_to`, bin of the fleet's
median coherence; `entries`; `phase_half_arc_q25_deg`, `_median_deg`, `_q75_deg`, half arc holding 90
percent of flights; `share_half_arc_40_deg_or_less`; `share_half_arc_over_90_deg`; `coherence_width_90`,
width of the middle 90 percent; `share_of_flights_over_0.1_from_median`; `averaged_matrix_minus_median`,
coherence of the averaged matrix less the median flight's.

**`interval_trials.csv`** (figure of intervals). `quantity`, coherence or phase; `content`, mean share of
later flights inside, with `content_p10` and `content_p90` over repeated sets;
`share_of_entries_reaching_90`; `interval_score` (lower is better) and `interval_score_error`, its
standard error; `width` (coherence without unit, phase in radians). `content_`, `score_` and `width_`
followed by a range give the same for entries whose median coherence is in that range.

**`normal_theory_content.csv`**. `mean_content` of a normal 90/50 interval from `flights` flights;
`share_of_intervals_holding_90`.

**`coherence_direction.csv`**. `gauges`; `one_pair_share_rising`, share of cases in which raising one
coherence raised the response; `share_of_lines_and_pairs_going_both_ways`; `all_halved_p5_db`, `_p50_db`,
`_p95_db`, change of response when every coherence is halved; `all_halved_share_rising`;
`condition_number_p5`, `_p50`, `_p95` of the control set.

**`assembled_intervals.csv`**. `share_of_lines_invalid_all_upper`, `_all_lower`, `_all_median`, share of
lines at which a matrix put together from those values is not valid; `mean_content_of_one_interval`;
`share_of_flights_inside_everywhere`; `share_of_flights_inside_one_pair_all_lines`.

**`ten_flights_of_few_units.csv`**. `quantity`; `content`, `content_p10`, `content_p90`.

**`estimation_error.csv`**. `coherence`, the true one; `variance_over_theory` on the inverse hyperbolic
tangent scale; `bias` and `bias_after_correction`; `phase_deviation_deg`, `phase_deviation_theory_deg`.

**`one_pair_of_channels.csv`** (figure of one pair). `frequency_hz`; `coherence_p5`, `coherence_median`,
`coherence_p95` over 2,000 flights; `coherence_of_averaged_matrix`; `phase_half_arc_90_deg`.

## Second Study

Methods: `average`; `annex_3db`, average plus 3 dB; `rebuild`, limit rebuild; `rebuild_kept`, the same
with low coherence kept; `scaled`, dominating matrix; `scaled_loaded`, the same with 10 percent loading;
`least_trace`; `levels_bound`; `response_set`; `response_set_wrong_model`, with 3 percent frequency error.

**`matrix_trials.csv`** (figures of coverage and of price). `flights_per_unit`; `trials`;
`level_over_p95_db`, level over each channel's true 95th percentile, mean over channels;
`largest_eigenvalue_db`, the same for the largest eigenvalue; `zeroed_share`, share of cross terms set to
zero; `repaired_share`, share of lines repaired; `flights_dominated_mean`, share of later flights
dominated at a line; `dominated_claim_met`, share of trials and lines in which at least 95 percent were.
Then, for each of `controls_`, `held_out_`, `accelerations_` and `stresses_`: `confidence`, line by line;
`worst_response`, the lowest confidence of one response; `margin_p5_db`, `margin_p50_db`,
`margin_p95_db`, response over its true 95th percentile; and `band_confidence`, `band_margin_p5_db`,
`band_margin_p50_db`, `band_margin_p95_db`, the same over the whole band. `field_confidence` and
`field_margin_p50_db` compare with the field's responses.

**`matrix_known_fleet.csv`** (figure of price). As above with the whole fleet known.
`held_out_content_p5`, `_p50`, `_p95`, share of flights under the matrix at a held-out response.

**`rebuild_whole_flights.csv`** (figure of meanings). Share of flights covered at a line by the limit
rebuild, fleet known: `one_held_out_response`, `every_control_at_once`, `all_held_out_responses_at_once`,
`every_linear_response_at_once`.

## Separate Checks

**`diagonal_loading.csv`** (the table of whole-flight shares). `added_share_of_level`, amount added to
each level; `every_linear_response_at_once`.

**`rebuild_repeated.csv`**. The limit rebuild repeated: `held_out_confidence` with `confidence_low_95`
and `confidence_high_95`; `worst_response`; `share_of_entries_under_45`, share of response-and-line
entries under 45 percent; `lowest_entry`; `true_p95_standard_error_db`.

**`equal_price_rebuild.csv`**. `response_set_margin_p50_db`, `response_set_confidence`,
`response_set_worst_response`; `raised_rebuild_confidence` and `raised_rebuild_worst_response` for the
rebuild raised to the same median; `rebuild_95_75_confidence`, `rebuild_95_75_margin_p50_db`. Two of the 28 combinations appear
twice, because the main settings are also part of the grid.

**`separate_checks.csv`**. Single values copied from the printed output of the checks: `section` of the
article, `quantity`, `case`, `value`, `unit`.
