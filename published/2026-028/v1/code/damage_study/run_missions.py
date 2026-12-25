"""The main experiment: every candidate rule on every mission of one structure. SIMULATED.
Run: python run_missions.py STRUCTURE FAMILY AXES FIRST LAST [B]     families: mixed, coherent
Writes $DAMAGE_WORK/main/<structure>_<family>_<axes>_b<b>_<mission>.npz and .json

Copyright 2026 Kevin Cross. MIT license."""
import json, sys, time
import damage_lib as q
from damage_lib import np

name, family, axes, first, last = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
b = float(sys.argv[6]) if len(sys.argv) > 6 else q.B
LIFE_OVER_TEST = 10.0
OUT = f'{q.WORK}/main'
q.os.makedirs(OUT, exist_ok=True)
st = q.Structure(name, df=1.0 if name == 'barc' else 0.5, axes=axes)
FN = 20 * 2 ** (np.arange(0, 80) / 12)
RES = 1 / (1 - (st.f[None] / FN[:, None]) ** 2 + 1j * st.f[None] / FN[:, None] / 10.0)      # Q = 10
HH = np.abs(RES) ** 2


def resonators(S, d):
    """Rms and crossing rate of a Q = 10 resonator on axis d at each FN: (dirs, FN)."""
    g = np.maximum(q.along(S, d), 0)
    m0 = g @ HH.T * st.df; m2 = (g * st.f ** 2) @ HH.T * st.df
    return np.sqrt(m0), np.sqrt(m2 / m0)


def fds_targets(Se, Te, T):
    """t(n) at every line from the damage of Q = 10 resonators on axis n (closed form in, closed form back)."""
    def make(d):
        D = 0
        for S, Ti in zip(Se, Te):
            s, nu = resonators(S, d); D = D + Ti * nu * s ** b
        G = (D / (FN * T)) ** (2 / b) * 2 / (np.pi * FN * 10.0)
        return np.array([np.exp(np.interp(np.log(st.f), np.log(FN), np.log(g))) for g in G])
    return make


def peak(s, nu, T):
    return s * np.sqrt(2 * np.log(np.maximum(nu * T, 3.0)))


for seed in range(first, last):
    t0 = time.time()
    tag = f'{OUT}/{name}_{family}_{axes}_b{b:g}_{seed:03d}'
    if q.os.path.exists(tag + '.json'):                       # resume: the .json is written last
        continue
    m = q.mission(st, seed) if family == 'mixed' else q.mission_coherent(st, seed)
    Se, Te = m['S'], m['T']; T = Te.sum() / LIFE_OVER_TEST; w = Te / T
    own = {r: sum(q.damage(st, S, Ti, b=b, rate=r) for S, Ti in zip(Se, Te)) for r in ('dirlik', 'narrowband')}
    service = own['dirlik'].max(1); comp = own['dirlik'].argmax(1); pick = (np.arange(st.points), comp)
    ev = [q.sigma_nu(st, S) for S in Se]
    ers_service = np.max([peak(s, nu, Ti)[pick] for (s, nu), Ti in zip(ev, Te)], 0)
    sig_service = np.max([s[pick] for s, _ in ev], 0)
    made = {k: c(Se, w, b) for k, c in q.CANDIDATES.items()}
    ft = fds_targets(Se, Te, T)
    made['fds_per_axis'] = q.scaled(q.shape(q.average(Se, w)), ft(np.eye(axes)).T)
    made['fds_directional'] = q.fit_directional(Se, w, b, targets=ft)
    r = np.random.default_rng([5, seed]); order = r.permutation(st.points)
    for K in (5, 20):
        made[f'stress_fit_{K}'] = q.fit_on_stress(st, Se, Te, T, st.t, order[:K], b)
    wrong = st.rows(st.lab_fn * (1 + 0.05 * r.standard_normal(st.lab_fn.size)),
                    st.lab_zeta * np.exp(0.3 * r.standard_normal(st.lab_fn.size)))
    made['stress_fit_20_wrong_model'] = q.fit_on_stress(st, Se, Te, T, wrong, order[:20], b)
    held = np.ones(st.points, bool); held[order[:20]] = False
    d = q.directions(axes, 100, 3)
    res_ev = [resonators(S, d) for S in Se]
    res_service = np.max([peak(s, nu, Ti) for (s, nu), Ti in zip(res_ev, Te)], 0)
    high = np.max([np.einsum('faa->fa', S).real for S in Se], 0)
    rms_high = np.max([np.einsum('faa->a', S).real for S in Se], 0)
    alongs = np.max([q.along(S, d) for S in Se], 0)
    out, arrays = {}, dict(service=service, held=held)
    for k, S in made.items():
        dm = q.damage(st, S, T, b=b); e = q.level_db(dm.max(1) / service, b)
        nb = q.level_db(q.damage(st, S, T, b=b, rate='narrowband').max(1) / own['narrowband'].max(1), b)
        s, nu = q.sigma_nu(st, S); s, nu = s[pick], nu[pick]
        ps, pnu = resonators(S, d); rr = 20 * np.log10(peak(ps, pnu, T) / res_service)
        use = held if k.startswith('stress') else np.ones(st.points, bool)
        lam = np.linalg.eigvalsh(S)
        out[k] = dict(q.summary(e[use], service[use]), least_narrowband=float(nb.min()),
                      stress_ratio_max=float((s / sig_service).max()), stress_ratio_median=float(np.median(s / sig_service)),
                      ers_db_max=float(20 * np.log10(peak(s, nu, T) / ers_service).max()),
                      ers_db_median=float(np.median(20 * np.log10(peak(s, nu, T) / ers_service))),
                      ers_axis_db=float(rr[:axes].max()), ers_direction_db=float(rr.max()),
                      ers_axis_least_db=float(rr[:axes].min()), ers_direction_least_db=float(rr.min()),
                      asd_ratio_axis=float((np.einsum('faa->fa', S).real / high).max()),
                      asd_ratio_direction=float((q.along(S, d) / alongs).max()),
                      rms_ratio_axis=float(np.sqrt(np.einsum('faa->a', S).real / rms_high).max()),
                      least_eigen_share=float((lam[:, 0] / lam[:, -1]).min()))
        arrays[k] = e.astype(np.float32)
    e = q.level_db(q.one_axis_at_a_time(st, Se, w, T, b).max(1) / service, b)
    out['one_axis_at_a_time'] = q.summary(e, service); arrays['one_axis_at_a_time'] = e.astype(np.float32)
    # the events one after another, each compressed by the same time ratio
    c = LIFE_OVER_TEST ** (1 / b)
    seg = sum(q.damage(st, S * c ** 2, Ti / LIFE_OVER_TEST, b=b) for S, Ti in zip(Se, Te)).max(1)
    e = q.level_db(seg / service, b)
    out['events_in_turn'] = dict(q.summary(e, service), stress_ratio_max=c, stress_ratio_median=c, ers_db_max=float(20 * np.log10(np.max(
        [peak(s, nu, Ti / LIFE_OVER_TEST)[pick] * c for (s, nu), Ti in zip(ev, Te)], 0) / ers_service).max()))
    # the lab base-driven service against the field's own stress: what the boundary does, no equivalence in it
    fd = sum(Ti * q.rate_dirlik(q.moments(np.einsum('xsf->xf', np.abs(z) ** 2), st.f, st.df), b).reshape(-1, st.comps)
             for z, Ti in zip(m['field'], Te)).max(1)
    e = q.level_db(service / fd, b)
    out['boundary_only'] = q.summary(e, fd); arrays['boundary_only'] = e.astype(np.float32)
    coh = np.abs(q.shape(q.average(Se, w)))[:, 0, 1]
    np.savez_compressed(tag + '.npz', **arrays)
    json.dump(dict(structure=name, family=family, axes=axes, b=b, seed=seed, hours=(Te / 3600).tolist(), test_h=T / 3600,
                   narrowband_over_dirlik_db=float(np.median(q.level_db(own['narrowband'].max(1) / service, b))),
                   seconds=time.time() - t0, methods=out), open(tag + '.tmp', 'w'))
    q.os.replace(tag + '.tmp', tag + '.json')
    print(tag.split('/')[-1], f'{time.time() - t0:.0f} s', flush=True)
