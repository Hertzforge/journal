"""A complex channel pattern as a table motion, against the package's own transformation; what the
package wrote; and stress error against how rigidly the interface moved. SIMULATED.
    python table_map.py            (after study.py barc and study.py frame)"""
import json
from study import *
from score import over
from hertzforge.core.reference_matrix import RecordMatrix
from hertzforge.core.table_coordinates import RigidGeometry, Sensor, fit_rigid, to_motions, point_change
from hertzforge.core.tones import MatchedTone, tone_specification
out = {}; m = Barc(); xyz = m.ctrl_xyz; names = [f'{i}{a}' for i in range(4) for a in 'XYZ']; rng = np.random.default_rng(0)
geo = lambda o: RigidGeometry(tuple(Sensor(n, tuple(xyz[i // 3]), tuple(np.eye(3)[i % 3])) for i, n in enumerate(names)), tuple(o), 'm/s**2', 'm')
fit = fit_rigid(geo(xyz.mean(0))); y = rng.standard_normal(12) + 1j * rng.standard_normal(12); T = np.asarray(fit.rows(fit.resolved, 'sensor'))
rec = RecordMatrix(np.array([99.0, 100.0]), np.stack([np.outer(y.conj(), y)] * 2), tuple(names), 100, 1, 'm/s**2')
G = to_motions(rec, fit).matrix[0]; v = T @ y; w, V = np.linalg.eigh(G); e = V[:, -1]
fix = lambda a: a / a[0] * abs(v[0]) * np.exp(1j * np.angle(v[0]))
out['matrix_route_equals_vector_route'] = float(np.abs(G - np.outer(v.conj(), v)).max() / np.abs(G).max())
out['eigenvector_read_as_is_phase_error_deg'] = float(np.degrees(np.abs(np.angle(fix(e / np.linalg.norm(e)) / v)).max()))
out['eigenvector_conjugated_phase_error_deg'] = float(np.degrees(np.abs(np.angle(fix(e.conj()) / v)).max()))
new = xyz.mean(0) + [.03, -.02, .05]; T2 = np.asarray(fit_rigid(geo(new)).rows(fit.resolved, 'sensor')); rigid = geo(xyz.mean(0)).kinematic_matrix()
out['point_change_error'] = float(np.abs(point_change(xyz.mean(0), new) @ v - T2 @ (rigid @ v)).max() / np.abs(v).max())
t = MatchedTone(100., 98., 102., 'sine', .5, .5, 0., 3, 3, (.5, .5, .5), 'mean'); s = tone_specification([t], 60, names)
out['product_writes'] = dict(amplitudes_differ_between_channels=bool(np.ptp(s.tones[0].amplitude) > 0), any_phase=bool(np.any(s.tones[0].phase)), amplitude=float(s.tones[0].amplitude.flat[0]))
print(json.dumps(out, indent=1)); rows = []
for name, M in (('barc', Barc), ('frame', FrameSet)):
    m = M(); f = grid(m); T = np.linalg.pinv(m.A); d = np.load(f'{LOCAL}/{name}.npz', allow_pickle=True)['rows']
    for case in range(3):
        y, _ = m.field(0, 0, f, source(case), src=0, unit=False); r = y - y @ T.T @ m.A.T; share = 1 - (np.abs(r) ** 2).sum(1) / (np.abs(y) ** 2).sum(1)
        for t in range(30):
            k = (d[:, 1] == 'table') & (d[:, 2] == case) & (d[:, 3] == t) & (d[:, 6] == 6) & (d[:, 7] == 'D'); fc = float(d[k][0, 4]); R = d[k][:, 9:].astype(float)
            rows.append((name, case, fc, share[np.abs(np.log(f / fc)) < .02].mean(), np.median(R), over(R), np.quantile(R, .9) - np.quantile(R, .1)))
tab = []
for name in ('barc', 'frame'):
    x = np.array([r[2:] for r in rows if r[0] == name], float); q = x[:, 1]
    for lo, hi in ((0, .6), (.6, .8), (.8, .9), (.9, 1.01)):
        k = (q >= lo) & (q < hi)
        if k.any(): tab.append([name, f'{lo} to {min(hi, 1)}', int(k.sum()), *map(float, np.median(x[k, 2:], axis=0))])
    out[f'{name}_rank_correlation_share_with_overtest'] = [float(v) for v in spearmanr(q, x[:, 3])]
with open(f'{RES}/rigid_share.csv', 'w', newline='') as h:
    w = csv.writer(h); w.writerow(['model', 'share of interface motion that is rigid', 'tones', 'median dB', 'over-test at 90 pct covered dB', 'q90-q10 dB']); w.writerows([[f'{v:.3g}' if isinstance(v, float) else v for v in r] for r in tab])
json.dump(out, open(f'{RES}/table_map.json', 'w'), indent=1); [print(*r) for r in tab]; print(out)
