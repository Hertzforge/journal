"""Solve the demonstration structure in its field and laboratory boundaries; save modal data.

    python box_models.py OUT_DIR

The installed package is not changed: the box modulus and the plate thickness are set on
objects and module values of this process only.
"""
import dataclasses
import sys
from pathlib import Path

import numpy as np
from hertzforge.core import fem
from hertzforge.core.element_shapes import element_shapes
from hertzforge.core.instrumentation import surface_frame
from hertzforge.core.transform import matrix_at
from hertzforge.demo import barc, rc_plate

TOP = 4000.0
PARTS = ('right channel', 'left channel', 'beam')
ROOT = {'von_mises': np.array([[1, -1, 0, 0, 0, 0], [0, 1, -1, 0, 0, 0], [-1, 0, 1, 0, 0, 0]]) / 2 ** .5}
VM = np.vstack([ROOT['von_mises'], np.sqrt(3) * np.eye(6)[3:]])   # sum of squares is von Mises squared


def table(shapes, nodes):
    """nodes x 3 x modes, translations in global axes."""
    dofs = [f'{n}{a}+' for n in nodes for a in 'XYZ']
    return np.asarray(matrix_at(shapes, dofs).values).reshape(len(nodes), 3, -1)


def near(g, points, group=None):
    xyz = g.node_xyz / barc.INCH
    ids = np.arange(len(xyz))
    if group is not None:
        own = np.unique(np.concatenate([g.elem_conn[r] for r in
                        np.flatnonzero(np.isin(g.elem_group, group))]))
        ids = g.node_index(own)
    return [int(g.node_id[ids[np.argmin(((xyz[ids] - p) ** 2).sum(1))]]) for p in np.atleast_2d(points)]


def solve(g):
    s = fem.Model.from_geometry(g, name='m').eigensolution(maximum_frequency=TOP)
    return s


def component(g, shapes, points):
    ids = dict(zip(g.group_name, g.group_id.tolist()))
    groups = [ids[p] for p in PARTS]
    ctrl = []
    for point, normal in rc_plate.CONTROLS.values():
        ctrl.append(surface_frame(normal) @ table(shapes, [rc_plate.node_at(g, point)])[0])
    judge = table(shapes, near(g, points, groups)).reshape(3 * len(points), -1)
    es = element_shapes(g, shapes, groups)
    rows = np.flatnonzero(es.point == 0)
    order = np.lexsort(np.round(es.xyz[rows] / barc.INCH, 4).T)      # same elements in every model
    rows = rows[order]
    keep = np.sort(np.random.default_rng(8).choice(len(rows), 400, replace=False))
    t = es.tensors('stress', rows[keep])                             # modes x elements x 6
    return dict(ctrl=np.concatenate(ctrl), judge=judge, xyz=es.xyz[rows[keep]],
                stress=np.einsum('rc,mec->erm', VM, t))


def outer_box(rng, count):
    """Points on the box's outer faces (not its top, where the component sits) and inward normals."""
    p, n = [], []
    for _ in range(count):
        side = rng.integers(3)
        u, z = rng.uniform(-2.9, 2.9), rng.uniform(0.05, 2.95)
        p.append([(u, -3, z), (-3, u, z), (3, u, z)][side])
        n.append([(0, 1, 0), (1, 0, 0), (-1, 0, 0)][side])
    return np.array(p, float), np.array(n, float)


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(80)
    comp = np.vstack([rng.uniform([-2.5, 5.0, 1], [2.5, 5.125, 2], (14, 3)),
                      rng.uniform([1.5, 3.2, 1], [2.5, 4.9, 2], (8, 3)),
                      rng.uniform([-2.5, 3.2, 1], [-1.5, 4.9, 2], (8, 3))])
    patches, normals = outer_box(np.random.default_rng(81), 40)
    shakers, sh_n = outer_box(np.random.default_rng(82), 40)
    jobs = [('box', e) for e in (1.0, 0.1, 0.3, 3.0, 10.0, 30.0)] + [('plate', t) for t in (1.0, 0.25)]
    for kind, value in jobs:
        name = f'{kind}_{value:g}'
        if kind == 'box':
            g = barc.solid_geometry('BARC')
            box = dict(zip(g.group_name, g.group_id.tolist()))['box']
            m = dataclasses.replace(barc.MATERIAL, youngs_modulus=barc.MATERIAL.youngs_modulus * value) \
                if dataclasses.is_dataclass(barc.MATERIAL) else None
            g.group_properties[box] = fem.GroupProperties(m)
            s = solve(g)
            dat = component(g, s, comp)
            fn, sn = near(g, patches), near(g, shakers)
            dat['force'] = np.einsum('na,nam->nm', normals, table(s, fn))
            dat['shk'] = np.einsum('na,nam->nm', sh_n, table(s, sn))
            dat['force_xyz'] = patches
            # three-axis motion at the patches, for point sources in any direction
            dat['force3'] = table(s, fn).reshape(3 * len(fn), -1)
        else:
            rc_plate.PLATE = ((0.0, 3 - value / 2, 1.5), (10.0, value, 10.0))
            g = rc_plate.solid_geometry()
            s = solve(g)
            dat = component(g, s, comp)
            xyz = g.node_xyz / barc.INCH
            axis = {'X+': (1, 0, 0), 'X-': (-1, 0, 0), 'Y+': (0, 1, 0), 'Z+': (0, 0, 1), 'Z-': (0, 0, -1)}
            pts = [p for p, _d in rc_plate.drives().values()]
            dirs = np.array([axis[d] for _p, d in rc_plate.drives().values()], float)
            dat['shk'] = np.einsum('na,nam->nm', dirs, table(s, near(g, pts)))
            assert len(xyz)
        np.savez(out / f'{name}.npz', fn=np.asarray(s.frequency), **dat)
        f = np.asarray(s.frequency)
        print(name, len(g.node_id), 'nodes', len(f), 'modes; elastic below 2000 Hz:',
              np.round(f[(f > 1) & (f < 2000)], 0).tolist(), flush=True)


if __name__ == '__main__':
    main(sys.argv[1])
