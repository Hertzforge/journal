"""Repeat check: solve and score two box draws and two frame structures again from their seeds.

    python repeat.py FIRST_STAGE_MODELS GENERATOR RUN_DIR SCRATCH
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import box_models
import boundary as bd
import common as c
import run as r

old, gen, done, scratch = sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
KEY = ['family', 'level', 'field', 'unit', 'nc', 'ns', 'fill', 'est', 'held']
if __name__ == '__main__':
    box_models.main(scratch, [1.035, 1.07, 1.18, 1.4, 1.78])
    for s in (103, 117):
        bd.frame((gen, s, scratch))
    tasks = {f'b{u}_{v}': ('box', old, scratch, u, v, False) for u in (5, 20) for v in (*c.LEVELS, *c.EXTRA_BOX)}
    tasks |= {f'f{u}_{v}': ('frame', gen, scratch, u, v, False) for u in (103, 117) for v in (*c.LEVELS, *c.EXTRA_FRAME)}
    c.run_all(r.any_work, tasks, scratch / 'repeat.csv', c.MAX_WORKERS)
    new = pd.read_csv(scratch / 'repeat.csv').set_index(KEY).sort_index()
    was = pd.concat([pd.read_csv(done / f'{f}.csv') for f in ('box', 'frame')]).set_index(KEY).sort_index()
    was = was.loc[new.index]
    gap = (new - was).abs()
    print(len(new), 'rows,', len(gap.columns), 'columns; largest differences:')
    print(gap.groupby('family').max().T.max(axis=1).sort_values(ascending=False).head(12))
    held = gap[(gap.index.get_level_values('held') == 1)][['to', 'wb', 'g2_to', 'power']]
    print('held estimates only:', held.groupby('family').max(), sep='\n')
