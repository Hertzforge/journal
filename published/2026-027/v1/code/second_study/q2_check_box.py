"""Does the box model's lab half agree with its field half? Two checks on one nominal unit, seed 0, undamped.

Motion: the component is loaded only at its feet, so the component alone, given the assembly's motion at every node of its
foot flanges, must move inside as it does in the assembly. Both sides are solved directly from the models' mass and stiffness.
Stress: an element's stress is one linear function of its eight nodes' motion, whichever model it sits in. The function is
fitted on the component's modes and must give the assembly's modal stress from the assembly's shapes.
Writes results/check_box.json."""
import json
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from hertzforge import fem
from hertzforge.core.element_shapes import element_shapes
from hertzforge.core.transform import matrix_at
from hertzforge.demo import barc

rng = np.random.default_rng(0)


def system(model):
    """K, M over the free translations, and the map from them to every node's translations."""
    M, K = model.sparse_matrices()
    nodes = list(model.node_ids)
    at = {k: i for i, k in enumerate(nodes)}
    keep = (6 * np.arange(len(nodes))[:, None] + np.arange(3)).ravel()
    M, K = M.tocsr()[keep][:, keep], K.tocsr()[keep][:, keep]
    ties = {t.node_a: t for t in model.ties}
    assert all(set(t.modes) == {'rigid'} for t in ties.values())
    assert not any(b in ties for t in ties.values() for b in t.nodes_b)
    free = [k for k in nodes if k not in ties]
    col = {k: i for i, k in enumerate(free)}
    r, c, v = [], [], []
    for k in nodes:
        for b, w in (zip(ties[k].nodes_b, ties[k].weights) if k in ties else ((k, 1.0),)):
            for a in range(3):
                r.append(3 * at[k] + a); c.append(3 * col[b] + a); v.append(w)
    C = sparse.csr_matrix((v, (r, c)), shape=(3 * len(nodes), 3 * len(free)))
    return (C.T @ K @ C).tocsc(), (C.T @ M @ C).tocsc(), C, nodes


gb, gl = barc.solid_geometry('BARC'), barc.solid_geometry('removable component')
mb, ml = fem.Model.from_geometry(gb), fem.Model.from_geometry(gl)
Kb, Mb, Cb, nb = system(mb)
Kl, Ml, Cl, nl = system(ml)
xl = np.array([ml.position(k) for k in nl])
xb = np.array([mb.position(k) for k in nb])
groups = dict(zip(gb.group_name, gb.group_id.tolist()))
mine = [groups[k] for k in ('right channel', 'left channel', 'beam')]
used = {int(k) for c, e in zip(gb.elem_conn, gb.elem_group) if e in mine for k in c}
# the parts' own nodes coincide where they touch, so match by place AND by order among those at the place
key = lambda x: tuple(np.round(x, 6))
places = {}
for i, k in enumerate(nb):
    if k in used:
        places.setdefault(key(xb[i]), []).append(i)
seen, match = {}, []
for i in range(len(nl)):
    p = key(xl[i]); j = seen.get(p, 0); seen[p] = j + 1
    match.append(places[p][j])
match = np.array(match)
foot = xl[:, 1] < 0.0794                                # both faces of the foot flanges, with the bolts' heads
out = {'component nodes': len(nl), 'foot nodes': int(foot.sum())}
corners = [int(np.argmin(((xb / 0.0254 - np.array(p)) ** 2).sum(1))) for p in barc.DRIVES.values()]
load = np.zeros(3 * len(nb))
load[np.array([[3 * c + a for a in range(3)] for c in corners]).ravel()] = rng.standard_normal(12)
bound = np.repeat(foot, 3)
Bf = np.flatnonzero(Cl.T @ bound.astype(float) > 0)     # the free coordinates that move a foot node
In = np.setdiff1d(np.arange(Kl.shape[0]), Bf)
Cs = Cl.tocsc()
for f in (120.0, 180.0, 240.0, 350.0, 500.0, 800.0):
    w2 = (2 * np.pi * f) ** 2
    ub = Cb @ splu((Kb - w2 * Mb).tocsc()).solve(Cb.T @ load)
    want = ub.reshape(-1, 3)[match].ravel()
    # a free coordinate is its own node's motion
    own = np.array([Cs.indices[Cs.indptr[c]:Cs.indptr[c + 1]][np.argmax(Cs.data[Cs.indptr[c]:Cs.indptr[c + 1]])] for c in range(Cl.shape[1])]) \
        if 'own' not in globals() else own
    D = (Kl - w2 * Ml).tocsr()
    u = np.zeros(Kl.shape[0]); u[Bf] = want[own[Bf]]
    u[In] = splu(D[In][:, In].tocsc()).solve(-D[In][:, Bf] @ u[Bf])
    got = Cl @ u
    inside = ~bound
    out[f'motion inside, {f:g} Hz, relative error'] = float(np.linalg.norm((got - want)[inside]) / np.linalg.norm(want[inside]))

sb, sl = mb.eigensolution(maximum_frequency=8000.0), ml.eigensolution(maximum_frequency=60000.0)
eb, el = element_shapes(gb, sb, groups=mine), element_shapes(gl, sl)
pb, pl = np.flatnonzero(eb.point == 0), np.flatnonzero(el.point == 0)
errors = []
for r in rng.choice(pl, 30, replace=False):
    other = pb[np.argmin(((eb.xyz[pb] - el.xyz[r]) ** 2).sum(1))]
    row = lambda g, e: [int(k) for k in g.elem_conn[list(g.elem_id).index(e)]]
    cl, cb = row(gl, el.element[r]), row(gb, eb.element[other])
    pos = lambda g, c: np.array([np.asarray(g.node_xyz)[list(g.node_id).index(k)] for k in c])
    cb = [cb[int(np.argmin(((pos(gb, cb) - p) ** 2).sum(1)))] for p in pos(gl, cl)]
    U = lambda s, c: np.asarray(matrix_at(s, [f'{k}{a}+' for k in c for a in 'XYZ']).values)
    A = np.linalg.lstsq(U(sl, cl).T, el.tensors('stress', [r])[:, 0], rcond=1e-12)[0]
    want = eb.tensors('stress', [other])[:, 0]
    errors.append(float(np.linalg.norm(U(sb, cb).T @ A - want) / np.linalg.norm(want)))
out['stress from motion, 30 elements, relative error, median and worst'] = [float(np.median(errors)), max(errors)]
print(json.dumps(out, indent=1))
(Path(__file__).parent / 'results' / 'check_box.json').write_text(json.dumps(out, indent=1))
