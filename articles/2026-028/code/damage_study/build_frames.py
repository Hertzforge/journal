"""Build the five frames for the damage study: frames of the Open Benchmark Set 0.2 generator (its article with
the hardening member, unit B, study seeds 0 to 4), taken LINEAR: the set's level rule is not used. SIMULATED.

Field: the article on its flexible host, forces on the host. Lab: the article's four mounts moved as a rigid base.
The member's place and tuned frequency are the set's own.
Needs the benchmark repository in $BENCHMARK_REPO. Writes $DAMAGE_WORK/model_frame0.npz to model_frame4.npz

Copyright 2026 Kevin Cross. MIT license."""
import os, sys
WORK = os.environ.get('DAMAGE_WORK', 'work')
REPO = os.environ['BENCHMARK_REPO']
os.environ['OBS_GEN_BULK'] = os.path.join(WORK, 'obs_gen')
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(REPO, 'generator'))
import numpy as np
import frame_model as fm
import obs_gen2 as o

MEMBER = {0: (1, 110.), 1: (2, 115.), 2: (4, 160.), 3: (0, 110.), 4: (0, 160.)}
UNIT = 2


def rigid_rows(xyz, origin):
    out = np.zeros((len(xyz), 6, 6))                      # translations then rotations of each node
    for k in range(3):
        out[:, k, k] = 1; out[:, 3 + k, 3 + k] = 1
        out[:, :3, 3 + k] = np.cross(np.eye(3)[k], xyz - origin)
    return out.reshape(-1, 6)


for seed, (slot, tuned) in MEMBER.items():
    design = dict(o.member_design(o.REAL, tuned, 'realistic'), slot=slot)
    art = o.make_article_m(seed, np.random.default_rng([seed, UNIT, o.PERT]), o.PERT, design)
    host = fm.make_host(seed, o.make_article_m(seed, None, 0, design).meta['dims'])
    zeta = fm.DampingField(seed).unit(np.random.default_rng([seed, UNIT, o.PERT, 9]), 0.3 * o.PERT)
    K, M = art.assemble(); mounts = art.meta['mounts']; X = np.array(art.xyz)
    origin = X[mounts].mean(0); R = rigid_rows(X, origin)
    lab = fm.Modal(K, M, zeta, fmax=4000.0, fixed=fm.fixed_base_dofs(art))
    gamma = R.T @ M @ lab.Phi
    S = art.stress_matrix()
    Kc, Mc, na = fm.couple(art, host); field = fm.Modal(Kc, Mc, zeta, fmax=4000.0)
    md = np.array([6 * n + d for n in mounts for d in range(3)])
    A = R[md]; foot = field.Phi[md]
    base, *_ = np.linalg.lstsq(A, foot, rcond=None)
    left = np.sqrt(((foot - A @ base) ** 2).sum(0) / (foot ** 2).sum(0))
    nodes = host.meta['nodes']
    drive = np.array([[field.Phi[na + 6 * n + d] for d in range(3)] for n in nodes])
    np.savez(f'{WORK}/model_frame{seed}.npz', lab_fn=lab.fn, lab_zeta=lab.zeta, gamma=gamma,
             lab_stress=(S @ lab.Phi).reshape(len(art.el), 8, -1), field_fn=field.fn, field_zeta=field.zeta,
             base=base, drive=drive, field_stress=(S @ field.Phi[:na]).reshape(len(art.el), 8, -1),
             radius=float(np.sqrt(((X[mounts] - origin) ** 2).sum(1).mean())), not_rigid=left,
             xyz=np.array([(X[e['i']] + X[e['j']]) / 2 for e in art.el]))
    total = np.diag(R.T @ M @ R)
    print(f'frame{seed}: {len(art.el)} elements, lab modes under 2 kHz {(lab.fn < 2000).sum()}, first', np.round(lab.fn[:5], 1),
          'effective mass share', np.round((gamma[:3] ** 2).sum(1) / total[:3], 2),
          'field modes under 2 kHz', (field.fn < 2000).sum(), 'median non-rigid share', np.round(np.median(left[6:]), 2))
