# Data

CC BY 4.0. Every number is simulated. "Over-test" is over-test at equal coverage, in dB, as Section
2.2 of the article defines it. Intervals (`lo`, `hi`) are 90 percent, from resampling tones.

## Tables Behind the Figures

| File | Figure | Columns |
|---|---|---|
| `box_model_nodes.csv` | 1 | `node`; `x_in`, `y_in`, `z_in`: position, inches |
| `box_model_faces.csv` | 1 | `part`: box or component; `node_1` to `node_4`: the corners of one outer face |
| `box_model_points.csv` | 1 | `point`: field force or control point; `x_in`, `y_in`, `z_in`: position, inches |
| `frame_nodes.csv` | 1 | `node`; `x_m`, `y_m`, `z_m`: position, m; `mount`: 1 at a mount point; `lumped_mass_kg`: empty where there is none |
| `frame_elements.csv` | 1 | `node_1`, `node_2`: the ends of one beam element |
| `results/specs_barc.csv`, `results/specs_frame.csv` | 3 | See below |
| `review_shaker_places.csv` | 4 | `place`: where the shakers act; `model`; `gain`, `lo`, `hi`: over-test saved by the measured phases against in phase, dB; `overtest`: over-test left with the measured phases, dB |
| `review_phase_rules.csv` | 5 | `rule`: the phase rule; `box`, `frame0`, `frame3`: over-test, dB |
| `pattern_scatter.csv` | 6 | `model`; `frequency_hz`; `dispersion_percent`: of the pattern between controls; `tachometer_phase_dispersion_percent`: the matching measure for the strongest control's phase to the tachometer |
| `pattern_resonances.csv` | 6 | `model`; `frequency_hz`: a nominal resonance |
| `results/estimate.csv` | 7 | See below |

Figure 2 is a drawing and has no data.

`review_other_numbers.csv` holds the other numbers that the text takes from the review: `quantity`;
`model`; `value`, `lo`, `hi` (empty where no interval was recorded); `unit`; `trials`; `script`, in
`code/study/`. The three `review_*.csv` tables are as recorded, to the digits shown; a difference
taken between rounded entries can be 0.1 dB from the recorded one.

## Result Tables of the Study, in `results/`

The ending of a file's name is the model: `barc` is the box model; `barc_s1` and `barc_s4` have
its frequency scatter halved (1 percent) and doubled (4 percent); `barc_parts` scatters the
stiffness of its parts instead; `frame` and `frame3` are benchmark structures 0 and 3. In `lab`,
`table` is the rigid table, `shakers` the free article and `matched` the field mounting with the
field's source points.

The letters in `method`, `methods` and the column names of `share_*` are the forms of reference: `A` one level, in phase;
`B` own levels, in phase; `C` own levels, measured phases; `D` one measured pattern, scaled; `E2` and
`E3` two and three patterns in turn; `EN` every flight's own pattern in turn; `F` own levels, worst
phases; `G` the table's six motions one at a time.

| File | Columns |
|---|---|
| `specs_*.csv` | `model`; `lab`; `flights`: flights behind the specification; `method`; `trials`; `covered`: share of points at or above the truth before any shift; `q10 dB`, `median dB`, `q90 dB`: laboratory stress over truth, percentiles; `over-test at 90 pct covered dB`, `lo`, `hi`; `q90-q10 dB` |
| `paired.csv` | `model`; `lab`; `pattern share`: all trials, or those with the share under or over 0.9; `methods`: the two compared; `trials`; `tones`; `difference dB`, `lo`, `hi`: the first's over-test less the second's |
| `share_*.csv` | `model`; `lab`; `pattern share`: range; `trials`; `B` to `EN`: over-test, dB; `D less E3`, `C less D`: differences, dB |
| `sweep_*.csv` | `model`; `lab`; `run as`: `sweep` over the flights' range, `wide` a wider sweep, `dwell_mean` a dwell at the mean frequency, `dwell_response` a dwell at the laboratory unit's highest response; then as in `specs_*.csv`, for fatigue-equivalent stress |
| `h1_*.csv` | `model`; `source scatter`: 0 or 0.15; `distance, half-power bandwidths`: from the nearest resonance (one row holds rank correlations with that distance instead); `lines`: frequency lines; `dispersion median`, `dispersion p90`: as fractions; `ratio sd dB`, `relative phase sd deg`: scatter between controls; `phase to tach sd deg`: scatter of the strongest control's phase to the tachometer |
| `estimate.csv` | `tone Hz`; `wander sd`: standard deviation of the frequency, as a fraction; `tone over floor dB in 1 Hz`; `tones`: tones present; `estimator`; `records`; `read`: records that could be read; `ratio error dB median`, `phase error deg median`, `pattern error median`, each followed by its 90th percentile, `p90` |
| `h4.csv` | One row a condition: `tone Hz`, `wander sd`, `tone over floor dB in 1 Hz`, `tones`, `records`; `records followed`: read by following the strongest channel; the median ratio error (dB) and phase error (degrees) of each of the four estimators; `followed within 0.5 dB and 5 deg` of the tachometer's result; `peak line over tachometer, phase error`: their ratio; `over twice` |
| `rigid_share.csv` | `model`; `share of interface motion that is rigid`: range; `tones`; `median dB`, `over-test at 90 pct covered dB`, `q90-q10 dB`: medians over those tones, on the rigid table |
| `single_mode.csv` | `mode over background rho`; `scatter s, half-widths`; `distance x, half-widths`; `dispersion drawn`: from random draws; `dispersion formula`; `mode phase to source sd deg` |
| `table_map.json` | Checks of Section 3: the table motions by matrix and by vector; the phase error of the principal eigenvector read as it is and conjugated, degrees; a change of reference point; what the package wrote for one tone and several controls; and, for each model, the rank correlation of the rigid share with over-test and its p value |
| `verify_models.json`, `verify_matched.json` | Checks of the models: relative errors against direct solutions, masses in kg, and the effect of leaving out high modes, dB |
