"""Solve the two brick models of the box model and keep only what the study reads.

field: the whole assembly, free-free, forces at the box's bottom corners.
lab:   its removable component bolted to a fixture plate, free-free, forces on the plate.
Out: <work>/barc_field.npz, <work>/barc_lab.npz. No random numbers.
Run: python solve_box.py WORK_FOLDER

Copyright 2026 Kevin Cross. MIT license."""
import sys, time
import numpy as np
from hertzforge.demo import barc, rc_plate
from hertzforge.core import fem
from hertzforge.core.element_shapes import element_shapes

work = sys.argv[1]
TOP = 4500.0
PARTS = ('right channel', 'left channel', 'beam')


def unit(d):
    v = np.zeros(3); v['XYZ'.index(d[0])] = 1.0 if d[1] == '+' else -1.0
    return v


def one(name, geometry, drives):
    t = time.time()
    shapes = fem.Model.from_geometry(geometry, name=name).eigensolution(maximum_frequency=TOP)
    print(name, geometry.node_xyz.shape[0], 'nodes', shapes.num_shapes, 'modes',
          np.round(shapes.frequency, 1), f'{time.time() - t:.0f} s', flush=True)
    index = {}
    for k in range(len(shapes.node)) if hasattr(shapes, 'node') else ():
        index[int(shapes.node[k])] = k
    ids = dict(zip(geometry.group_name, geometry.group_id.tolist()))
    es = element_shapes(geometry, shapes, groups=[ids[p] for p in PARTS])
    stress = np.asarray(es.stress)
    from hertzforge.core import transform
    xyz_in = geometry.node_xyz / barc.INCH
    # nodes on the component's bricks
    rows = [k for k, g in enumerate(geometry.elem_group) if int(g) in [ids[p] for p in PARTS]]
    nodes = np.unique(np.concatenate([np.asarray(geometry.elem_conn[r]) for r in rows]))
    at = {int(n): k for k, n in enumerate(geometry.node_id)}
    nxyz = np.array([xyz_in[at[int(n)]] for n in nodes])

    def phi(node_list):
        dofs = [f'{int(n)}{a}+' for n in node_list for a in 'XYZ']
        return np.real(transform.matrix_at(shapes, dofs).values).reshape(len(node_list), 3, -1)

    dnodes = [rc_plate.node_at(geometry, p) for p, _ in drives]
    pd = phi(dnodes)
    drive_shape = np.array([unit(d) @ pd[k] for k, (_, d) in enumerate(drives)])
    np.savez(f'{work}/barc_{name}.npz', fn=shapes.frequency, node_xyz=nxyz, node_phi=phi(nodes),
             drive=drive_shape, stress=stress, s_xyz=np.asarray(es.xyz) / barc.INCH,
             s_elem=np.asarray(es.element), s_point=np.asarray(es.point),
             modal_mass=np.asarray(shapes.modal_mass) if shapes.modal_mass is not None else np.nan)
    print(name, 'component nodes', len(nodes), 'stress points', stress.shape, flush=True)


one('field', barc.solid_geometry('BARC'),
    [(p, d) for p in barc.DRIVES.values() for d in barc.inward(p)])
one('lab', rc_plate.solid_geometry(), list(rc_plate.drives().values()))
