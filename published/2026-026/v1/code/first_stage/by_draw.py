"""Drive saving and gain with the field's mounting, one row for each draw (box) or structure (frame).

    python by_draw.py RUN_DIR RESULTS_DIR

Reads the first stage's run files; keeps the 'held' control and the laboratory on the field's own
mounting. Writes T16_by_draw_field_mounting.csv.
"""
import sys
from pathlib import Path

import pandas as pd

run, res = Path(sys.argv[1]), Path(sys.argv[2])
KEY = ['model', 'draw', 'field', 'nc', 'ns', 'band']
d = pd.concat([pd.read_csv(run / 'box.csv'), pd.read_csv(run / 'frame.csv')])
d = d[(d.control == 'held') & d.lab.isin(['box_1', 'host_1'])]
w = d.pivot_table(index=KEY, columns='fill', values='stress')
z = d[d.fill == 'zero'].set_index(KEY)
gain, saving = w.zero - w.lab_id, z.drive_zero - z.drive_id
unit = ['model', 'draw']
t = pd.DataFrame(dict(trials=saving.groupby(unit).size(), zero_needs_more=(saving > 0).groupby(unit).sum(),
                      saving_dB=saving.groupby(unit).median(), gain_dB=gain.groupby(unit).mean(),
                      gain_one_source_dB=gain.xs('one', level='field').groupby(unit).mean()))
t.reset_index().to_csv(res / 'T16_by_draw_field_mounting.csv', index=False, float_format='%.4g')
