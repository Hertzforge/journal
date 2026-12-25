"""The two simulated articles, each as a fleet in the field and three laboratories. SIMULATED.

Standard modal superposition and base-driven modal response, derived here; the
finite element models are the package's (`hertzforge.demo.barc`) and the Open Benchmark
Set's public generator (`frame_model.py`). Convention: x(t) = Re(X exp(i w t)), accelerations at
controls, stress as a complex amplitude whose von Mises rms is taken over a cycle.
"""
import os, sys, pickle
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
    os.environ.setdefault(v, '1')
import numpy as np

LOCAL = os.environ.get('SINE_RAW', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw'))
BENCH = os.environ.get('FRAME_GENERATOR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'generator'))
os.makedirs(LOCAL, exist_ok=True)
MISES = np.zeros((6, 6)); MISES[:3, :3] = 1.5 * np.eye(3) - 0.5; MISES[3:, 3:] = 3 * np.eye(3)
_w, _v = np.linalg.eigh(MISES); ROOT = (_v * np.sqrt(np.clip(_w, 0, None))).T[1:]   # 5 x 6
SRC, LEVEL_DB, ZSIG = 0.15, 1.5, 0.25
PAIR = [0, 1, 2, 9, 10, 11]      # the matched lab's six shakers: X, Y, Z at two of the source points


def recept(fn, z, f):
    """(modes, lines) modal displacement per modal force."""
    w, wn = 2 * np.pi * f[None], 2 * np.pi * fn[:, None]
    return 1 / (wn ** 2 - w ** 2 + 2j * z[:, None] * wn * w)


def mises_rms(s):
    """rms over a cycle, from whitened complex stress (..., comps)."""
    return np.sqrt((np.abs(s) ** 2).sum(-1) / 2)


def kinematic(xyz, about):
    """A for triaxes at xyz, rows by point then X, Y, Z; rotations scaled by the rms radius."""
    r = np.asarray(xyz) - about; rad = np.sqrt((r ** 2).sum(1).mean()); rows = []
    for p in r:
        for n in np.eye(3):
            rows.append(np.r_[n, np.cross(p, n) / rad])
    return np.array(rows), rad


class Barc:
    name, fmin, fmax = 'BARC', 150.0, 1300.0

    def __init__(self, scatter=0.02, mode='modal'):
        self.scatter, self.mode = scatter, mode
        path = f'{LOCAL}/barc_modes.pkl'
        if not os.path.exists(path):
            pickle.dump(self._solve(), open(path, 'wb'))
        self.__dict__.update(pickle.load(open(path, 'rb')))
        self.z0 = 0.01; self.A, self.rad = kinematic(self.ctrl_xyz, self.ctrl_xyz.mean(0))
        self.nsrc = self.src.shape[0]

    @staticmethod
    def _solve():
        from hertzforge.core import fem
        from hertzforge.core.element_shapes import element_shapes
        from hertzforge.core.fem import GroupProperties
        from hertzforge.core.transform import matrix_at
        from hertzforge.demo import barc
        import copy, dataclasses
        out = {}
        feet = [(-2.5, 3.0, 1.0), (-1.5, 3.0, 2.0), (1.5, 3.0, 1.0), (2.4375, 3.0, 2.0)]
        def xyz(g): return np.asarray(g.node_xyz) / barc.INCH
        g = barc.solid_geometry('BARC'); m = fem.Model.from_geometry(g)
        s = m.eigensolution(maximum_frequency=5000.0)
        comp = [k for k, l in enumerate(g.elem_group) if l in (2, 3, 4)] if hasattr(g, 'elem_group') else None
        ids, P = np.asarray(g.node_id), xyz(g)
        c = barc.solid_geometry('removable component'); mc = fem.Model.from_geometry(c)
        sc = mc.eigensolution(maximum_frequency=12000.0); idc, Pc = np.asarray(c.node_id), xyz(c)
        # component nodes carry the measurement: match them to the assembly's component nodes
        def near(p, I, X, pool): return int(I[pool][np.argmin(((X[pool] - p) ** 2).sum(1))])
        used = lambda geo, groups: np.isin(np.asarray(geo.node_id), np.unique(np.concatenate(
            [np.ravel(geo.elem_conn[r]) for r in range(len(geo.elem_conn))
             if geo.elem_group[r] in groups])))
        pb, pc = used(g, (2, 3, 4)), used(c, (1, 2, 3))
        cb = [near(np.array(p), ids, P, pb) for p in feet]; cc = [near(np.array(p), idc, Pc, pc) for p in feet]
        dof = lambda nodes: [f'{n}{a}+' for n in nodes for a in 'XYZ']
        out['ctrl_xyz'] = np.array([Pc[idc == n][0] for n in cc]) * barc.INCH
        assert np.allclose(out['ctrl_xyz'], np.array([P[ids == n][0] for n in cb]) * barc.INCH, atol=1e-6)
        out['f_field'] = np.asarray(s.frequency); out['phi_c'] = matrix_at(s, dof(cb)).values.T
        drives = [near(np.array(p), ids, P, ~pb) for p in barc.DRIVES.values()]
        out['src'] = matrix_at(s, dof(drives)).values.T
        # stress points: element centroids of the component, away from the bolts
        eb, ec = element_shapes(g, s, groups=(2, 3, 4)), element_shapes(c, sc, groups=(1, 2, 3))
        def cent(e, geo, X):
            I = {int(n): k for k, n in enumerate(np.asarray(geo.node_id))}
            row = {int(e_id): k for k, e_id in enumerate(np.asarray(geo.elem_id))}
            keep = np.flatnonzero(np.asarray(e.point) == np.asarray(e.point).min())
            return keep, np.array([X[[I[int(n)] for n in geo.elem_conn[row[int(e.element[k])]]]].mean(0) for k in keep])
        kb, Cb = cent(eb, g, P); kc, Cc = cent(ec, c, Pc)
        axes = np.array(barc.BOLT_AXES); off = np.sqrt(((Cc[:, None, [0, 2]] - axes[None]) ** 2).sum(-1)).min(1)
        el = (np.asarray(sc.frequency) > 1) & (np.asarray(sc.frequency) < 3000)
        size = np.sqrt((np.einsum('mrc,kc->mrk', ec.stress[el][:, kc], ROOT) ** 2).sum(-1))
        rank = (size / size.max(1, keepdims=True)).max(0); pool = np.flatnonzero((off > 0.3) & (rank > np.quantile(rank, .6)))
        pick = np.random.default_rng(66).choice(pool, 40, replace=False)
        match = np.array([np.argmin(((Cb - Cc[k]) ** 2).sum(1)) for k in pick])
        assert np.abs(Cb[match] - Cc[pick]).max() < 1e-6
        W = lambda e, rows: np.einsum('mrc,kc->rkm', e.stress[:, rows], ROOT)
        out['sig_field'], out['sig_free'] = W(eb, kb[match]), W(ec, kc[pick])
        out['f_free'] = np.asarray(sc.frequency); out['phi_free'] = matrix_at(sc, dof(cc)).values.T
        # shakers on the free component: X, Y, Z at one corner of each foot
        out['shk_free'] = matrix_at(sc, dof([near(np.array(p), idc, Pc, pc) for p in ((-2.5, 3.0, 2.0), (2.4375, 3.0, 1.0))])).values.T
        # table: every foot node on the interface plane held, driven as one rigid body
        foot = idc[pc & (np.abs(Pc[:, 1] - 3.0) < 1e-6)]
        fx = mc.eigensolution(maximum_frequency=12000.0, fixed=[f'{n}' for n in foot])
        ef = element_shapes(c, fx, groups=(1, 2, 3)); out['sig_fix'] = W(ef, kc[pick]); out['f_fix'] = np.asarray(fx.frequency)
        M, _K = mc.sparse_matrices(); names = mc.dof_strings
        names = names() if callable(names) else names
        R = np.zeros((len(names), 6)); pos = {int(n): p * barc.INCH - out['ctrl_xyz'].mean(0) for n, p in zip(idc, Pc)}
        rad = kinematic(out['ctrl_xyz'], out['ctrl_xyz'].mean(0))[1]
        code = {'X+': 0, 'Y+': 1, 'Z+': 2, 'RX+': 3, 'RY+': 4, 'RZ+': 5}
        import re
        for i, nm in enumerate(names):
            node, d = re.match(r'(\d+)(R?[XYZ]\+)', nm).groups(); k = code[d]
            if k < 3: R[i] = np.r_[np.eye(3)[k], np.cross(pos[int(node)], np.eye(3)[k]) / rad]
            else: R[i, k] = 1 / rad
        full = matrix_at(fx, list(names)).values
        out['gam_fix'] = np.asarray(full.T @ (M @ R))
        out['info'] = dict(controls=feet, points=40, foot_nodes=len(foot))
        # each component part's and the box's stiffness in the assembly's own modes, for the
        # physical-scatter check
        full = matrix_at(s, list(m.dof_strings() if callable(m.dof_strings) else m.dof_strings)).values
        _M, K0 = m.sparse_matrices(); parts = []
        for grp in (1, 2, 3, 4):
            g2 = copy.deepcopy(g); gp = g2.group_properties[grp]
            stiff = dataclasses.replace(gp.material, youngs_modulus=2 * gp.material.youngs_modulus)
            g2.group_properties[grp] = dataclasses.replace(gp, material=stiff)
            _m, K2 = fem.Model.from_geometry(g2).sparse_matrices()
            parts.append(np.asarray(full.T @ ((K2 - K0) @ full)))
        out['k_parts'] = np.array(parts)
        return out

    def _unit(self, rng, fn):
        z = self.z0 * np.exp(ZSIG * rng.standard_normal(len(fn)))
        return fn * np.exp(self.scatter * rng.standard_normal(len(fn))), z

    def field(self, seed, k, f, p, src=SRC, unit=True):
        """One flight's unit: control acceleration (lines, 12), stress rms (lines, points)."""
        rng = np.random.default_rng([seed, k]); fn, z = self.f_field, np.full(len(self.f_field), self.z0)
        phi, shp, sig = self.phi_c.T, self.src.T, self.sig_field
        if unit and self.mode == 'modal':
            fn, z = self._unit(rng, fn)
        elif unit:
            e = 2 * self.scatter * rng.standard_normal(4)
            lam, V = np.linalg.eigh(np.diag((2 * np.pi * fn) ** 2) + np.tensordot(e, self.k_parts, 1))
            fn, z = np.sqrt(np.clip(lam, 0, None)) / 2 / np.pi, self.z0 * np.exp(ZSIG * rng.standard_normal(len(fn)))
            phi, shp, sig = phi @ V, shp @ V, sig @ V
        q0 = p + src * np.sqrt(np.mean(np.abs(p) ** 2) / 2) * (rng.standard_normal(len(p)) + 1j * rng.standard_normal(len(p)))
        a = 10 ** (LEVEL_DB * rng.standard_normal() / 20) if src else 1.0
        q = recept(fn, z, f) * (a * (shp.T @ q0))[:, None]
        return (-(2 * np.pi * f) ** 2 * (phi @ q)).T, mises_rms(np.einsum('rkm,mf->frk', sig, q))

    def lab(self, seed, k, f, which, unit=True):
        """Stress per unit specification vector, (lines, points, comps, inputs)."""
        rng = np.random.default_rng([seed, k, 77])
        fn = {'table': self.f_fix, 'shakers': self.f_free, 'matched': self.f_field}[which]
        fn, z = self._unit(rng, fn) if unit else (fn, np.full(len(fn), self.z0))
        h = recept(fn, z, f)
        if which == 'table':
            return -np.einsum('rkm,mf,mi->frki', self.sig_fix, h, self.gam_fix, optimize=True)
        phi, shk, sig = ((self.phi_free, self.shk_free, self.sig_free) if which == 'shakers' else
                         (self.phi_c, self.src[:, PAIR], self.sig_field))
        H = np.einsum('mc,mf,ms->fcs', phi, h * -(2 * np.pi * f) ** 2, shk, optimize=True)
        S = np.einsum('rkm,mf,ms->frks', sig, h, shk, optimize=True)
        return np.einsum('frks,fsc->frkc', S, np.linalg.pinv(H))


class FrameSet:
    name, fmin, fmax = 'Benchmark frame', 60.0, 800.0

    def __init__(self, seed=0, pert=2.0):
        sys.path.insert(0, BENCH); import frame_model as fm
        self.fm, self.seed, self.pert = fm, seed, pert
        self.nom = fm.make_article(seed); self.host = fm.make_host(seed, self.nom.meta['dims'])
        self.zb = fm.DampingField(seed); X = np.array(self.nom.xyz); m = self.nom.meta
        self.cd = np.array([6 * n + d for n in m['mounts'] for d in range(3)])
        self.ctrl_xyz = X[m['mounts']]; self.A, self.rad = kinematic(self.ctrl_xyz, self.ctrl_xyz.mean(0))
        rng = np.random.default_rng([seed, 5]); na = self.nom.ndof
        nodes = rng.choice(self.host.meta['nodes'], 4, replace=False)
        self.sd = np.array([na + 6 * n + d for n in nodes for d in range(3)]); self.nsrc = 12
        free = fm.Modal(*fm.suspend(self.nom), self.zb); S = self.nom.stress_matrix() @ free.Phi
        el = (free.fn > 20) & (free.fn < 1500); size = np.abs(S[:, el]); rank = (size / size.max(0)).max(1)
        top = np.array([8 * e + np.argmax(rank[8 * e:8 * e + 8]) for e in range(len(self.nom.el))])
        good = top[rank[top] > np.quantile(rank[top], .4)]
        self.pts = rng.choice(good, min(40, len(good)), replace=False)
        # six shakers on chassis points, greedy on the log condition number (the generator's own rule)
        cand = np.array([6 * n + d for n in m['chassis'] if n not in m['mounts'] for d in range(3)])
        fq = np.geomspace(self.fmin, self.fmax, 40); hq = free.h(fq)
        H = np.einsum('cm,mf,sm->fcs', free.Phi[self.cd], hq, free.Phi[cand], optimize=True)
        sel = [int(np.argmax(np.log(np.linalg.norm(H, axis=1)).mean(0)))]
        while len(sel) < 6:
            rest = [j for j in range(len(cand)) if j not in sel]
            c = [np.log10(np.linalg.cond(H[:, :, sel + [j]])).mean() for j in rest]; sel.append(rest[int(np.argmin(c))])
        self.shk = cand[sel]
        self.f_field = fm.Modal(*fm.couple(self.nom, self.host)[:2], self.zb, fmax=3000).fn
        self.z_field = self.zb(self.f_field); self._cache = {}

    def _article(self, rng, unit):
        a = self.fm.make_article(self.seed, rng if unit else None, self.pert if unit else 0.0)
        return a, (self.zb.unit(rng, 0.3 * self.pert / 2) if unit else self.zb)

    def field(self, seed, k, f, p, src=SRC, unit=True):
        rng = np.random.default_rng([seed, k])
        if (seed, k, unit) not in self._cache:      # modes once per unit, whatever the source case
            a, z = self._article(np.random.default_rng([seed, k, 1]), unit); K, M, na = self.fm.couple(a, self.host)
            md = self.fm.Modal(K, M, z, fmax=3000)
            self._cache[seed, k, unit] = (md.fn, md.zeta, md.Phi[self.cd], md.Phi[self.sd], a.stress_matrix()[self.pts] @ md.Phi[:na])
        fn, z, phi, shp, S = self._cache[seed, k, unit]
        q0 = p + src * np.sqrt(np.mean(np.abs(p) ** 2) / 2) * (rng.standard_normal(12) + 1j * rng.standard_normal(12))
        g = 10 ** (LEVEL_DB * rng.standard_normal() / 20) if src else 1.0
        q = recept(fn, z, f) * (g * (shp.T @ q0))[:, None]
        return (-(2 * np.pi * f) ** 2 * (phi @ q)).T, (np.abs(S @ q) / np.sqrt(2)).T

    def lab(self, seed, k, f, which, unit=True):
        a, zf = self._article(np.random.default_rng([seed, k, 77]), unit); Smat = a.stress_matrix()[self.pts]; w2 = (2 * np.pi * f) ** 2
        if which == 'table':
            K, M = a.assemble(); md = self.fm.Modal(K, M, zf, fmax=4000, fixed=self.fm.fixed_base_dofs(a))
            X = np.array(a.xyz) - self.ctrl_xyz.mean(0); R = np.zeros((a.ndof, 6))
            for n in range(a.nn):
                for d in range(3):
                    R[6 * n + d] = np.r_[np.eye(3)[d], np.cross(X[n], np.eye(3)[d]) / self.rad]; R[6 * n + 3 + d, 3 + d] = 1 / self.rad
            return -np.einsum('rm,mf,mi->fri', Smat @ md.Phi, md.h(f), md.Phi.T @ M @ R, optimize=True)[:, :, None]
        if which == 'matched':
            md = self.fm.Modal(*self.fm.couple(a, self.host)[:2], zf, fmax=3000); shk = self.sd[PAIR]
        else:
            md = self.fm.Modal(*self.fm.suspend(a), zf, fmax=4000); shk = self.shk
        h = md.h(f)
        H = np.einsum('cm,mf,sm->fcs', md.Phi[self.cd], -w2 * h, md.Phi[shk], optimize=True)
        S = np.einsum('rm,mf,sm->frs', Smat @ md.Phi[:a.ndof], h, md.Phi[shk], optimize=True)
        return np.einsum('frs,fsc->frc', S, np.linalg.pinv(H))[:, :, None]


def grid(model, step=0.002):
    return np.exp(np.arange(np.log(model.fmin), np.log(model.fmax), step))


def source(case, n=12):
    r = np.random.default_rng([606, case]); v = r.standard_normal(n) + 1j * r.standard_normal(n)
    return v / np.sqrt(np.mean(np.abs(v) ** 2))
