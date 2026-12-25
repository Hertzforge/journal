"""Model A: the box-and-component demonstration model (`hertzforge.demo.barc`, bricks).

Field: the whole assembly, free-free, forces at the box's bottom corners.
Lab: the removable component alone, each foot's bolt patch on its own rigid head that moves in
three translations with rotation held (two heads, six control channels). Holding the rotation is
the field-to-lab boundary mismatch.

Lab equations (derived; the standard fixed-interface form): u = Psi x + Phi q, with Psi the static
shapes of unit head motion and Phi the modes with the feet held;
    q'' + 2 zeta w q' + w^2 q = -Gamma x'',   Gamma = Phi' M Psi.
Stress: plane stress at the outer face of a brick from its four face nodes' in-plane motion (a
strain gauge on that face), so bending of a one-brick wall is read, which a centroid would miss.

Writes modelA.npz to the local work folder. Units SI.
"""
import os, sys, time
import numpy as np
import scipy.sparse.linalg as sla
from hertzforge.core import fem
from hertzforge.demo import barc, rc_plate

WORK = os.environ.get('Q5_WORK', 'work')
FIELD_TO, LAB_TO = 6000.0, 10000.0
ZETA = barc.DAMPING
N_GAUGE = 240
GAUGE_SEED = 5
HEX_FACES = ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))


def dofs(model, nodes):
    at = {n: i for i, n in enumerate(model.node_ids)}
    return np.array([[6 * at[n] + k for k in range(3)] for n in nodes])


def feet(geometry):
    out = []
    for right in (False, True):
        out.append(sorted({n for (bx, bz), k in barc.SOLID_BOLTS if k == 'foot' and (bx > 0) == right
                           for n in barc.bolt_places(geometry, (bx, bz), 'foot')}))
    return out


def outer_faces(geometry):
    """(centre in inches, the four face corners' coordinates) of every outer face of the component."""
    xyz = geometry.node_xyz
    out = []
    for part in ('right channel', 'left channel', 'beam'):
        seen = {}
        for e in geometry.elements_in(part):
            conn = geometry.elem_conn[int(np.flatnonzero(geometry.elem_id == e)[0])]
            rows = geometry.node_index(conn)
            for f in HEX_FACES:
                four = tuple(int(rows[i]) for i in f)
                key = tuple(sorted(four))
                seen[key] = None if key in seen else four
        out += [(part, xyz[list(four)]) for four in seen.values() if four is not None]
    return out


def pick_gauges(faces):
    """N_GAUGE outer faces, a third to each part, at random; none within 0.3 in of a bolt axis (the
    rigid ties make the stress there a mesh number), and none narrower than half its length."""
    rng = np.random.default_rng(GAUGE_SEED)
    ok = {}
    for i, (part, p) in enumerate(faces):
        c = p.mean(0) / barc.INCH
        side = [np.linalg.norm(p[(k + 1) % 4] - p[k]) for k in range(4)]
        near = min(np.hypot(c[0] - x, c[2] - z) for x, z in barc.BOLT_AXES)
        if near < 0.3 or min(side) < 0.5 * max(side):
            continue
        ok.setdefault(part, []).append(i)
    return sorted(int(i) for part in ok for i in rng.choice(ok[part], N_GAUGE // 3, replace=False))


def gauge_rows(p):
    """(3, 12): plane stress sxx, syy, sxy at the face centre per unit motion of its four nodes."""
    e1 = p[1] - p[0]; e1 = e1 / np.linalg.norm(e1)
    n = np.cross(p[1] - p[0], p[3] - p[0]); n = n / np.linalg.norm(n); e2 = np.cross(n, e1)
    xy = np.stack([(p - p[0]) @ e1, (p - p[0]) @ e2], 1)
    dN = 0.25 * np.array([[-1, 1, 1, -1], [-1, -1, 1, 1]])
    g = np.linalg.solve(dN @ xy, dN)
    B = np.zeros((3, 12))
    for k in range(4):
        B[0, 3 * k:3 * k + 3] = g[0, k] * e1
        B[1, 3 * k:3 * k + 3] = g[1, k] * e2
        B[2, 3 * k:3 * k + 3] = g[1, k] * e1 + g[0, k] * e2
    E, nu = barc.MATERIAL.youngs_modulus, barc.MATERIAL.poissons_ratio
    D = E / (1 - nu ** 2) * np.array([[1, nu, 0], [nu, 1, 0], [0, 0, (1 - nu) / 2]])
    return D @ B


def node_ids_at(geometry, part, points):
    """The nodes of `part` at the points (metres): coincident nodes of two parts are told apart."""
    rows = np.unique(np.concatenate([geometry.node_index(geometry.elem_conn[int(np.flatnonzero(geometry.elem_id == e)[0])])
                                     for e in geometry.elements_in(part)]))
    from scipy.spatial import cKDTree
    d, k = cKDTree(geometry.node_xyz[rows]).query(points)
    assert np.max(d) < 1e-9
    return [int(geometry.node_id[rows[i]]) for i in np.atleast_1d(k)]


def readers(geometry, model, faces, chosen):
    """Index and weights that read the interior points: gauges (G, 12 dofs), (G, 3, 12); points (48 dofs)."""
    gd = np.array([dofs(model, node_ids_at(geometry, faces[i][0], faces[i][1])).ravel() for i in chosen])
    gw = np.array([gauge_rows(faces[i][1]) for i in chosen])
    ad = dofs(model, [rc_plate.node_at(geometry, p) for p, _n in rc_plate.CONTROLS.values()]).ravel()
    return gd, gw, ad


def main():
    t0 = time.time(); os.makedirs(WORK, exist_ok=True)
    out = {}
    # ---- the lab: the component on two heads
    g = barc.solid_geometry('removable component'); m = fem.Model.from_geometry(g, name='component')
    faces = outer_faces(g); chosen = pick_gauges(faces); foot = feet(g)
    M, K = m.sparse_matrices(); T = m.constraint_transform(sparse=True).tocsr()
    Mr, Kr = (T.T @ M @ T).tocsc(), (T.T @ K @ T).tocsc()
    held, R = [], []
    for h, nodes in enumerate(foot):
        for row in dofs(m, nodes):
            for k, d in enumerate(row):
                r = T[d]; assert r.nnz == 1 and abs(r.data[0] - 1) < 1e-12, 'a foot node follows another'
                held.append(int(r.indices[0])); R.append(3 * h + k)
    held = np.array(held); n = Mr.shape[0]; inner = np.setdiff1d(np.arange(n), held)
    Psi = np.zeros((n, 6)); Psi[held, R] = 1.0
    lu = sla.splu(Kr[inner][:, inner].tocsc())
    Psi[inner] = -lu.solve(np.asarray(Kr[inner][:, held] @ Psi[held]))
    Kii, Mii = Kr[inner][:, inner].tocsc(), Mr[inner][:, inner].tocsc()
    lam, V = sla.eigsh(Kii, k=60, M=Mii, sigma=0.0, OPinv=sla.LinearOperator(Kii.shape, lu.solve))
    f = np.sqrt(lam) / 2 / np.pi; keep = f < LAB_TO
    print('lab', n, 'free dofs;', keep.sum(), 'modes to', LAB_TO, 'Hz:', np.round(f[keep][:14], 1), f'highest found {f.max():.0f}')
    Phi = np.zeros((n, keep.sum())); Phi[inner] = V[:, keep]
    Gam = Phi.T @ (Mr @ Psi)
    fullPhi, fullPsi = T @ Phi, T @ Psi
    gd, gw, ad = readers(g, m, faces, chosen)
    out.update(lab_f=f[keep], lab_gamma=Gam,
               lab_sig_q=np.einsum('gcd,gdm->gcm', gw, fullPhi[gd]), lab_sig_x=np.einsum('gcd,gdm->gcm', gw, fullPsi[gd]),
               lab_acc_q=fullPhi[ad], lab_acc_x=fullPsi[ad])
    # rigid motion of both heads together strains nothing: a check on Psi and the gauges
    both = np.abs(np.einsum('gcm->gcm', out['lab_sig_x'])[:, :, :3] + out['lab_sig_x'][:, :, 3:]).max()
    print('largest stress from both heads moving together, share of one head alone:', both / np.abs(out['lab_sig_x']).max())
    rigid = np.stack([Psi[:, k] + Psi[:, k + 3] for k in range(3)], 1)
    out['lab_mass'] = np.diag(rigid.T @ (Mr @ rigid)); out['lab_eff'] = (Gam[:, :3] + Gam[:, 3:]) ** 2
    print('mass', out['lab_mass'], 'effective in the kept modes', out['lab_eff'].sum(0))
    # ---- the field: the whole assembly
    gb = barc.solid_geometry('BARC'); mb = fem.Model.from_geometry(gb, name='assembly')
    s = mb.eigensolution(maximum_frequency=FIELD_TO)
    print('field', mb.num_nodes, 'nodes;', len(s.frequency), 'modes; first elastic', np.round(s.frequency[6:14], 1))
    at = {str(d): i for i, d in enumerate(s.coordinate)}
    full = np.zeros((mb.num_dof, len(s.frequency)))
    for i, name in enumerate(mb.dof_strings()):
        if name in at:
            full[i] = np.real(s.shape_matrix[:, at[name]])
    assert np.abs(s.modal_mass - 1).max() < 1e-6
    gd, gw, ad = readers(gb, mb, faces, chosen)
    foot_b = [[int(x) for x in node_ids_at(gb, side, g.node_xyz[g.node_index(nodes)])]
              for side, nodes in zip(('left channel', 'right channel'), foot)]
    head = np.concatenate([full[dofs(mb, nodes)].mean(0) for nodes in foot_b])
    dr = []
    for p in barc.DRIVES.values():
        node = rc_plate.node_at(gb, p)
        for d in barc.inward(p):
            dr.append((1 if d[1] == '+' else -1) * full[dofs(mb, [node])[0]['XYZ'.index(d[0])]])
    out.update(field_f=s.frequency, field_drive=np.array(dr), field_head=head,
               field_sig=np.einsum('gcd,gdm->gcm', gw, full[gd]), field_acc=full[ad],
               zeta=ZETA, gauge_xyz=np.array([faces[i][1].mean(0) for i in chosen]) / barc.INCH,
               gauge_part=np.array([faces[i][0] for i in chosen]))
    np.savez_compressed(os.path.join(WORK, 'modelA.npz'), **out)
    print(f'{time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
