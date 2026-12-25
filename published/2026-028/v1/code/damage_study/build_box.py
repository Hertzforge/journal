"""Build the box model for the damage study and save only what the study needs. SIMULATED, linear.

Field: the box-and-component model in bricks, free-free, forces on the box.
Lab: its removable component alone, held at the feet, its base moved as a rigid body.
Run: python build_box.py        Writes $DAMAGE_WORK/model_barc.npz

Copyright 2026 Kevin Cross. MIT license."""
import os
for v in ('OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(v, '1')
import numpy as np
from scipy.spatial import cKDTree
from hertzforge import fem
from hertzforge.core import transform
from hertzforge.core.element_shapes import element_shapes
from hertzforge.demo import barc

OUT = os.environ.get('DAMAGE_WORK', 'work')
FMAX, ZETA, POINTS, SEED = 6000.0, barc.DAMPING, 300, 4


def rigid(xyz, origin):
    """(3n, 6): translation of each node for unit base translation and rotation about `origin`."""
    out = np.zeros((len(xyz), 3, 6))
    for k in range(3):
        out[:, k, k] = 1.0
        out[:, :, 3 + k] = np.cross(np.eye(3)[k], xyz - origin)
    return out.reshape(-1, 6)


def at_nodes(shapes, nodes):
    v = np.nan_to_num(np.asarray(transform.matrix_at(shapes, [f'{n}{a}+' for n in nodes for a in 'XYZ']).values))
    return v                                                    # (3 nodes, modes)


def solve(part):
    g = barc.solid_geometry(part)
    model = fem.Model.from_geometry(g, name=part)
    feet = np.array(sorted(set().union(*(barc.bolt_places(g, ax, k)
                                         for ax, k in barc.SOLID_BOLTS if k == 'foot'))))
    fixed = [f'{n}{a}+' for n in feet for a in 'XYZ'] if part != 'BARC' else []
    shapes = model.eigensolution(maximum_frequency=FMAX, fixed=fixed)
    shapes.damping[:] = ZETA
    solids = [r for r in np.unique(g.elem_group) if len(g.elem_conn[np.flatnonzero(g.elem_group == r)[0]]) == 8]
    es = element_shapes(g, shapes, groups=[int(r) for r in solids])
    return g, model, shapes, feet, g.node_xyz[g.node_index(feet)], es


if __name__ == '__main__':
    g, model, sh, feet, fx, es = solve('removable component')
    origin = fx.mean(0)
    rod = model.dof_strings()
    nodes = [int(d[:-2]) for d in rod[::6]]
    R = rigid(g.node_xyz[g.node_index(np.array(nodes))], origin).reshape(-1, 3, 6)
    phi = at_nodes(sh, nodes).reshape(len(nodes), 3, -1)
    M, _ = model.sparse_matrices()
    pick = np.concatenate([6 * np.arange(len(nodes))[:, None] + k for k in range(3)], 1).ravel()
    M3 = M.tocsr()[pick][:, pick]
    gamma = (M3 @ R.reshape(-1, 6)).T @ phi.reshape(-1, phi.shape[2])          # (6, modes)
    total = R.reshape(-1, 6).T @ (M3 @ R.reshape(-1, 6))
    unit = np.einsum('im,im->m', phi.reshape(-1, phi.shape[2]), M3 @ phi.reshape(-1, phi.shape[2]))
    print('lab modes', np.round(sh.frequency, 1))
    print('modal masses', np.round(unit, 6))
    print('effective mass share x y z', np.round((gamma[:3] ** 2).sum(1) / np.diag(total)[:3], 3))
    # points: volume-rule points of the component, away from the foot patches
    xyz = es.xyz
    clear = (es.point > 0) & (cKDTree(fx).query(xyz)[0] > 0.0032)
    rows = np.sort(np.random.default_rng(SEED).choice(np.flatnonzero(clear), POINTS, replace=False))
    lab_stress = es.stress[:, rows]
    G, fmodel, fs, ffeet, ffx, fes = solve('BARC')
    gap, near = cKDTree(fes.xyz).query(xyz[rows])
    print('largest gap between matched points, m', gap.max())
    field_stress = fes.stress[:, near]
    foot = at_nodes(fs, ffeet)                                                  # (3 feet, modes)
    A = rigid(ffx, origin)
    base, *_ = np.linalg.lstsq(A, foot, rcond=None)                             # (6, modes)
    left = np.sqrt(((foot - A @ base) ** 2).sum(0) / (foot ** 2).sum(0))
    print('field modes', np.round(fs.frequency[:20], 1))
    print('share of foot motion not rigid, by mode', np.round(left[:20], 2))
    boxrow = np.flatnonzero(G.elem_group == G.elem_group[0])
    boxnodes = np.unique(np.concatenate([G.elem_conn[r] for r in boxrow]))
    bx = G.node_xyz[G.node_index(boxnodes)]
    print('driven part spans, in', bx.min(0) / .0254, bx.max(0) / .0254, 'feet', fx.min(0) / .0254)
    take = np.sort(np.random.default_rng(SEED + 1).choice(len(boxnodes), 400, replace=False))
    drive = at_nodes(fs, boxnodes[take]).reshape(400, 3, -1)
    radius = float(np.sqrt(((fx - origin) ** 2).sum(1).mean()))
    np.savez(f'{OUT}/model_barc.npz', lab_fn=sh.frequency, lab_zeta=sh.damping, gamma=gamma,
             lab_stress=lab_stress.transpose(1, 2, 0), xyz=xyz[rows], field_fn=fs.frequency,
             field_zeta=fs.damping, base=base, drive=drive, field_stress=field_stress.transpose(1, 2, 0),
             radius=radius, not_rigid=left)
    print('radius of the feet about their center, m', radius)
