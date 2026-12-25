"""Modal models saved to the local folder. The box (BARC) from the package; two frames from the
Open Benchmark Set 0.2 (set Q1_BENCH to its repository and Q1_PROBLEMS to its problems folder)."""
import os, sys
import numpy as np
from q1lib import LOCAL
from hertzforge.core.transform import matrix_at
from hertzforge.demo import barc

shapes = barc.build().eigensolution(maximum_frequency=4000.0)
geometry = barc.geometry()
inch = np.asarray(geometry.node_xyz) / 0.0254
near = lambda p: int(geometry.node_id[np.argmin(((inch - np.array(p)) ** 2).sum(1))])
drives = [f'{near(p)}{d}' for p in barc.DRIVES.values() for d in barc.inward(p)]
# channels: beam middle Y and Z, beam end Y, right web X, box top Y, left web Z
outs = [f'{near(p)}{d}+' for p, d in [((0, 5.0625, 1.5), 'Y'), ((0, 5.0625, 1.5), 'Z'),
        ((2.0, 5.0625, 1.25), 'Y'), ((2.4375, 4.0, 1.5), 'X'), ((-1.0, 2.875, 0.75), 'Y'),
        ((-2.0, 4.0, 1.0625), 'Z')]]
pts = np.random.default_rng(3).uniform([-3, -3, 0], [3, 5, 3], (20, 3))
gauges = [f'{near(p)}{a}+' for p in pts for a in 'XYZ']
at = lambda d: np.asarray(matrix_at(shapes, d).values)
f = np.asarray(shapes.frequency, float)
np.savez(LOCAL / 'model_barc.npz', f=np.where(f < 1, 0, f), zeta=np.full(f.size, barc.DAMPING),
         out=at(outs), drv=at(drives), gauge=at(gauges))
print('barc', f.size, 'modes', outs, drives)

sys.path.insert(0, os.environ['Q1_BENCH'])
sys.dont_write_bytecode = True
import reference_model as rm
root = os.environ['Q1_PROBLEMS']
for key, name in (('frame6', 'frame-6x6_s00'), ('frame12', 'frame-12x6-realistic_s00')):
    st = rm.load_structure(os.path.join(root, name))
    c, g = st.rows(role='control'), st.rows(role='held_out')
    print(name, st.n_modes, 'modes', st.n_drives, 'drives', c.size, 'controls', g.size, 'gauges',
          st.f_hz.min().round(1), st.f_hz.max().round(1), 'zeta', st.zeta.min(), st.zeta.max())
    c = c[np.linspace(0, c.size - 1, 6).round().astype(int)]
    np.savez(LOCAL / f'model_{key}.npz', f=st.f_hz, zeta=st.zeta, out=st.output_shape[:, c].T,
             drv=st.drive_shape.T, gauge=st.output_shape[:, g].T)
