"""Writes the two structures' geometry to ../../data for figure 1: box_faces.csv (the outer faces of the
box model's bricks, inches), frame_nodes.csv and frame_elements.csv (benchmark frame, structure 0, meters).
Q5_OBS is the folder of the Open Benchmark Set's problems. Runs no simulation."""
import csv, json, os
import numpy as np
from hertzforge.demo import barc
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data')
PROBLEM = os.path.join(os.environ.get('Q5_OBS', 'problems'), 'frame-12x6-realistic_s00')
CHOSEN = ('c04', 'c05', 'c06', 'c07', 'c09', 'c12')      # the six controls the study's ModelB chose on this frame


def write(name, head, rows):
    with open(os.path.join(DATA, name + '.csv'), 'w', newline='') as h:
        w = csv.writer(h); w.writerow(head); w.writerows(rows)


g = barc.solid_geometry('BARC'); X = np.asarray(g.node_xyz) / barc.INCH
row = {int(n): i for i, n in enumerate(np.asarray(g.node_id))}; faces = {}
for c, group in zip(g.elem_conn, g.elem_group):
    if len(c) != 8: continue
    n = [row[int(k)] for k in c]
    for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        q = [n[i] for i in f]; faces.setdefault(tuple(sorted(q)), []).append((q, int(group)))
write('box_faces', ['part'] + [f'{a}{k}_in' for k in range(1, 5) for a in 'xyz'],
      [['box' if v[0][1] == 1 else 'component'] + [round(float(a), 4) for i in v[0][0] for a in X[i]] for v in faces.values() if len(v) == 1 and v[0][1] in (1, 2, 3, 4)])
j = json.load(open(os.path.join(PROBLEM, 'geometry.json'))); s = json.load(open(os.path.join(PROBLEM, 'structure.json')))
mass = {m['node']: m['kg'] for m in j['lumped_masses']}; at = {}
for o in s['outputs']:
    if o['name'] in CHOSEN: at.setdefault(o['node'], []).append(o['direction'][0])
write('frame_nodes', ['node', 'x_m', 'y_m', 'z_m', 'mount', 'lumped_mass_kg', 'control_directions'],
      [[k, *(round(a, 6) for a in p), int(k in j['mounts']), round(mass[k], 4) if k in mass else '', ' '.join(sorted(at.get(k, [])))] for k, p in enumerate(j['nodes'])])
write('frame_elements', ['node_i', 'node_j'], [[e['i'], e['j']] for e in j['elements']])
