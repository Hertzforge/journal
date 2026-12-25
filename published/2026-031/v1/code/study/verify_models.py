"""Checks of models before any study: the base-driven modal response against a direct
solve on the frame, and the effective masses and the free-component route on the BARC. SIMULATED."""
import json, os
from models import *
out = {}
m = FrameSet(); a = m.nom; K, M = a.assemble(); S = a.stress_matrix()[m.pts]; f = np.array([70.0, 233.0, 611.0])
fix = m.fm.fixed_base_dofs(a); free = np.setdiff1d(np.arange(a.ndof), fix)
X = np.array(a.xyz) - m.ctrl_xyz.mean(0); R = np.zeros((a.ndof, 6))
for n in range(a.nn):
    for d in range(3):
        R[6 * n + d] = np.r_[np.eye(3)[d], np.cross(X[n], np.eye(3)[d]) / m.rad]; R[6 * n + 3 + d, 3 + d] = 1 / m.rad
assert np.abs(K @ R).max() < 1e-4 * np.abs(K).max()          # the six motions strain nothing
undamped = m.zb.unit(np.random.default_rng(0), 0); undamped.logz = undamped.logz * 0 - 50
save, m.zb = m.zb, type('Z', (), {'__call__': lambda s, x: 0 * x + 1e-9, 'unit': None})()
G = m.lab(0, 0, f, 'table', unit=False)[:, :, 0]; err = []
for i, w in enumerate(2 * np.pi * f):
    D = K - w ** 2 * M; ub = R / -w ** 2; u = np.zeros((a.ndof, 6)); u[fix] = ub[fix]
    u[free] = np.linalg.solve(D[np.ix_(free, free)], -D[np.ix_(free, fix)] @ ub[fix])
    err.append(np.abs(S @ u - G[i]).max() / np.abs(S @ u).max())
out['frame_table_vs_direct_solve_rel_error'] = err; m.zb = save
b = Barc(); g = b.gam_fix; tot = (g ** 2).sum(0)
out['barc_effective_mass_kg_XYZ'] = tot[:3].tolist(); out['barc_effective_cross'] = float(np.abs((g.T @ g)[:3, :3] - np.diag(tot[:3])).max())
from hertzforge.demo import barc; from hertzforge.core import fem
out['barc_component_mass_kg'] = float(fem.Model.from_geometry(barc.solid_geometry('removable component')).total_mass)
k = b.k_parts.sum(0); w2 = (2 * np.pi * b.f_field) ** 2
out['barc_part_stiffness_sum_vs_modal'] = float(np.abs(k - np.diag(w2)).max() / w2.max())
print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(os.path.dirname(__file__), '../../data/results/verify_models.json'), 'w'), indent=1)
f = np.geomspace(150, 1300, 60); G = b.lab(0, 0, f, 'table', unit=False); keep = b.f_fix < 6000
full = (b.f_fix, b.sig_fix, b.gam_fix); b.f_fix, b.sig_fix, b.gam_fix = b.f_fix[keep], b.sig_fix[..., keep], b.gam_fix[keep]
H = b.lab(0, 0, f, 'table', unit=False); d = 20 * np.log10(mises_rms(np.moveaxis(H, 2, 3)) / mises_rms(np.moveaxis(G, 2, 3)))
out['barc_table_modes_to_6_vs_12_kHz_dB_q01_q50_q99'] = np.quantile(d, [.01, .5, .99]).tolist(); print(out['barc_table_modes_to_6_vs_12_kHz_dB_q01_q50_q99'])
json.dump(out, open(os.path.join(os.path.dirname(__file__), '../../data/results/verify_models.json'), 'w'), indent=1)
