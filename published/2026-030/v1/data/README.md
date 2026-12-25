# Data

SIMULATED results: linear finite element models, open loop, no hardware. CC BY 4.0.

## Codes Used in Several Files

- `model`: `A` box model, `B0` frame 0, `B1` frame 1.
- `output`: `stress` (peak stress inside the article) or `acc` (peak acceleration away from the controls).
- `damping`: `own` the article's own, `matched` that of the SRS (Q 10).
- `candidate`, `against`, `specification`: `C0` SRS at each control; `C0q` the same with richer
  wavelets; `C5` with the energy centroid; `C1` with one delay and sign a control; `C1b` the same by
  frequency band; `C6` shared timing with a sign a control; `C2r` rigid-body motions; `C2s` pair sums;
  `C2` pair sums and differences; `C3` pairs and 64 further directions; `C3o` the article's own mode
  directions; `P0` SRS at each control with aligned pulses; `floor` one waveform on all controls.
  An added `d` means spectra carried two octaves lower, `q` (after `C2` or `floor`) a second set at
  Q 50, `dq` both (`C0d`, `C0dq` and so on).
- `events`, `sets`, `tried`: events used, pulse sets made and pulse sets tried.
- `rms_db`: root mean square stress or acceleration error, dB. `lowest_event`, `highest_event`: the
  lowest and highest value over single events.
- `bias_db`, `mean_db`: mean error, dB. `p5_db`, `p95_db`: 5th and 95th percentile of the error, dB.
- `spread_sd_db`: standard deviation between pulse sets, dB.
- `own_spec_rms_db`, `own_spec_worst_db`: how far a set is from its own specification, dB rms and at
  its worst point.
- `made`: 1 if the set met its specification and counts, 0 if not.

## Files

**`e1_size.csv`** (Figure 3). `model`; `pulses`, the kind of pulse replayed. In `package, compact` the
study's solver supplied the channels the package refused, 16 of 24 on the box model and 17 of 24 on frame 0.
The other columns: `change`, what was changed;
`output`; `events`; `range_5_95_median_output_db`, 5 to 95 percent range at the median output;
`lowest_event`, `highest_event` of that range; `range_5_95_p95_output_db`, the range at the 95th
percentile output; `largest_full_range_db`, the largest range from minimum to maximum.

**`e1_delay_error.csv`** (Figure 4). `model`; `delay_error_ms`, largest delay error either way;
`one_sample_ms`, one sample of the model's record; `stress_rms_db`; `stress_p95_abs_db`, 95th percentile
of the absolute error.

**`e2_prediction.csv`** (Section 3). `model`; `events`; `predicted_rms_db`, `predicted_p95_abs_db`,
`mean_db`, error of the SRS in other directions predicted from pairs (rms, 95th percentile of the absolute
value, mean); `ignoring_pairs_rms_db`, `ignoring_pairs_p95_abs_db`, the same with pairs ignored;
`square_sum_p5`, `square_sum_p50`, `square_sum_p95`, percentiles of a quarter of the squared sum spectrum plus the squared difference spectrum
of a pair, each control first scaled by its own SRS (1 for a single narrow-band ring); `index_abs_median`,
`index_abs_p95`, median and 95th percentile of the absolute value of a quarter of the squared sum spectrum
less the squared difference spectrum, scaled the same way.

**`e2_narrowing.csv`** (Figure 5, Table 1). `model`, `damping`, `output`, `candidate`, `events`, `sets`,
`tried`, `rms_db`, `lowest_event`, `highest_event`, `bias_db`, `p5_db`, `p95_db`, `spread_sd_db`;
`within_3db`, share of outputs within 3 dB; `own_spec_rms_db`; `other_directions_rms_db`, difference
from the event's SRS in directions that were not specified.

**`e2b_extended.csv`** (Figure 7). `model`, `output`, `candidate`, `events`, `sets`, `tried`, `rms_db`,
`lowest_event`, `highest_event`, `bias_db`, `p5_db`, `p95_db`, `spread_sd_db`, `own_spec_rms_db`,
`own_spec_worst_db`.

**`paired.csv`** (Sections 5.2, 5.4). Two candidates on the same events and pulse sets. `run`: `e2_own`,
`e2_matched` or `x2` (the extended runs, own damping); `model`, `output`, `candidate`, `against`,
`events`, `sets`, `rms_db`; `against_rms_db`, the error of the second; `ratio`; `low95`, `high95`, its 95
percent interval; `events_lower`, events on which the first had the lower error.

**`start_spread.csv`** (Figure 6). `spread_ms`, width of the solver's starting scatter; ratios of stress
error, pairs over controls alone: `pairs_box`, `pairs_frame` inside the band, `both_box`, `both_frame` with
low band and Q 50 added to both. Entered by hand from the printed results of the two `start_spread` scripts.

**`e3_envelope.csv`, `e3b_extended_envelope.csv`** (Section 5.5). `model`, `output`, `specification` (`C0`,
`C2`, with `dq` for both extensions; `C0env`, `C2env` with limits at the highest of the twelve events in place
of the tolerance limit; `P0` aligned pulses to the `C0` limits), `sets`, `tried`; `coverage`, share of outputs at or over the 95th percentile of
200 other events; `coverage_lowest_set`, `coverage_highest_set`; `median_over_p95_db`, median output over
that percentile; `p5_db`, `p95_db`, percentiles of the same level; `spread_sd_db`, `own_spec_rms_db`.

**`e3_consistency.csv`** (Section 5.5). `model`; `draws`, draws of twelve events;
`sum_over_triangle_share`, share of frequency-pair points at which the limits break the triangle rule;
`pair_under_channel_share`, share at which the pair limits are too low for a control's own.

**`e3b_consistency.csv`**. The same for the new draws: `model`, `draws`, `over_triangle`, `under_channel`,
and with both extensions `over_triangle_dq`, `under_channel_dq`.

**`sets_e2.csv`, `sets_e2b.csv`**. One row a pulse set, damping and output. `model`, `event`, `candidate`,
`set`, `damping`, `output`, `made`; `mean_square_db2`, mean over outputs of the squared error, dB squared;
`mean_db`, `own_spec_rms_db`, `own_spec_worst_db` (empty for `P0`).

**`sets_e3.csv`**. One row a pulse set and output. `experiment` (`E3` first draws, `E3b` new draws),
`model`; `draw`, the draw of twelve events; `specification`, `set`, `output`, `made`, `coverage`,
`own_spec_rms_db`, `own_spec_worst_db`.

**`aligned_channels.csv`** (Section 5.3). `model`, `event`; `channels`, control channels;
`made_by_package`, `made_by_study_solver`, how many each supplied.

**`second_program_range.csv`** (Section 4.1). The second program on the box model. `change`;
`largest_delay_ms`; `events`; `versions_per_event`; `range_5_95_median_output_db`, `lowest_event`,
`highest_event`, `range_5_95_p95_output_db` as in `e1_size.csv`. Entered by hand from its printed results.

**`mode_check.csv`** (Section 3). `model`; `mode`; `peak_against_combination_srs_db`, a mode's peak against
the SRS of its combination of controls; `kind`, whether the row is one mode or an rms. Entered by hand from printed results.

**`static_stress.csv`** (Section 5.2). One event, box model. `event`, `candidate`, `set`;
`modal_stress_rms_db`, `modal_stress_mean_db`, error of the stress carried by the modes;
`static_stress_rms_db`, `static_stress_mean_db`, error of the static stress from the feet moving apart.
Entered by hand from printed results.

**`box_faces.csv`** (Figure 1). Outer faces of the box model's elements. `part`, `box` or `component`;
`x1_in` to `z4_in`, the four corners, inches (`y` is up).

**`frame_nodes.csv`, `frame_elements.csv`** (Figure 1). Frame 0. `node`; `x_m`, `y_m`, `z_m`, meters;
`mount`, 1 at a mount point; `lumped_mass_kg`, empty where there is none; `control_directions`, the control
channels at that node; `node_i`, `node_j`, the two ends of an element.
