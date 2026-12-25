"""The two structures of Figure 1 as tables: the outer faces of the box model and its marked points,
and the nodes and elements of benchmark frame structure 0. Mesh only; nothing is solved.
    python export_geometry.py GEOMETRY_JSON        (geometry.json of frame-12x6-realistic, structure 0)"""
import csv, json, os, sys
import numpy as np
from hertzforge.demo import barc
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data')
FEET = [(-2.5, 3.0, 1.0), (-1.5, 3.0, 2.0), (1.5, 3.0, 1.0), (2.4375, 3.0, 2.0)]


def write(name, head, rows):
    with open(os.path.join(DATA, name), 'w', newline='') as h:
        w = csv.writer(h); w.writerow(head); w.writerows(rows)


g = barc.solid_geometry('BARC'); X = np.asarray(g.node_xyz) / barc.INCH
row = {int(n): i for i, n in enumerate(np.asarray(g.node_id))}; faces = {}
for c, grp in zip(g.elem_conn, g.elem_group):
    if len(c) != 8: continue
    n = [row[int(k)] for k in c]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        q = [n[i] for i in f]; faces.setdefault(tuple(sorted(q)), []).append((q, int(grp)))
outer = [('box' if v[0][1] == 1 else 'component', v[0][0]) for v in faces.values() if len(v) == 1 and v[0][1] in (1, 2, 3, 4)]
used = sorted({k for _, q in outer for k in q}); new = {k: i for i, k in enumerate(used)}
write('box_model_nodes.csv', ['node', 'x_in', 'y_in', 'z_in'], [[new[k], *(f'{v:.4f}' for v in X[k])] for k in used])
write('box_model_faces.csv', ['part', 'node_1', 'node_2', 'node_3', 'node_4'], [[p, *(new[k] for k in q)] for p, q in outer])
write('box_model_points.csv', ['point', 'x_in', 'y_in', 'z_in'],
      [['field force', *map(float, p)] for p in barc.DRIVES.values()] + [['control point', *p] for p in FEET])
j = json.load(open(sys.argv[1])); mass = {m['node']: m['kg'] for m in j['lumped_masses']}
write('frame_nodes.csv', ['node', 'x_m', 'y_m', 'z_m', 'mount', 'lumped_mass_kg'],
      [[i, *(f'{v:.5f}' for v in p), int(i in j['mounts']), f'{mass[i]:.4f}' if i in mass else ''] for i, p in enumerate(j['nodes'])])
write('frame_elements.csv', ['node_1', 'node_2'], [[e['i'], e['j']] for e in j['elements']])
