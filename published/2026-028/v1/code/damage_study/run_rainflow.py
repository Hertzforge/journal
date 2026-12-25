"""Rainflow counts of simulated stress histories against the spectral truth. SIMULATED.
Three missions of each family on barc and frame0; twelve points each (four of the most damaged, eight drawn);
each event and three candidate tests as 240 s of Gaussian base motion at 32768 Hz (six 40 s pieces).
Run: python run_rainflow.py     Writes $DAMAGE_RESULTS/rainflow.json

Copyright 2026 Kevin Cross. MIT license."""
import json, sys
import damage_lib as q
from damage_lib import np
from hertzforge.core.fatigue import rainflow_damage

FS, SECONDS, PIECES, B = 32768, 40, 6, q.B
KEEP = ('per_axis_avg_coherence', 'directional_fit', 'exposure_weighted_sum')
rows = []


def rates(st, S, t, rng):
    """Rainflow damage rate per row of t: (rows, pieces)."""
    N = FS * SECONDS; fr = np.fft.rfftfreq(N, 1 / FS); on = (fr >= 20) & (fr <= 2000)
    dens = np.array([np.interp(fr[on], st.f, d) for d in q.quad(t, S)])      # a stress row is Gaussian with its own density
    out = np.zeros((len(t), PIECES))
    for p in range(PIECES):
        for x in range(len(t)):
            z = (rng.standard_normal(on.sum()) + 1j * rng.standard_normal(on.sum())) / np.sqrt(2)
            X = np.zeros(fr.size, complex); X[on] = z * np.sqrt(dens[x] / 2 / SECONDS) * N
            out[x, p] = rainflow_damage(np.fft.irfft(X, N), B) / SECONDS
    return out


for name in ('barc', 'frame0'):
    st = q.Structure(name, df=1.0 if name == 'barc' else 0.5)
    for fam in ('mixed', 'coherent'):
        for seed in range(3):
            m = (q.mission if fam == 'mixed' else q.mission_coherent)(st, seed)
            Se, Te = m['S'], m['T']; T = Te.sum() / 10; w = Te / T
            own = sum(q.damage(st, S, Ti) for S, Ti in zip(Se, Te)); comp = own.argmax(1); top = np.argsort(own.max(1))[::-1]
            rng = np.random.default_rng([66, seed]); pts = np.r_[top[:4], rng.choice(top[4:], 8, replace=False)]
            t = st.t.reshape(st.points, st.comps, 3, -1)[pts, comp[pts]]
            service = 0; spec = {r: 0 for r in q.RATES}
            for S, Ti in zip(Se, Te):
                service = service + Ti * rates(st, S, t, rng)
                mo = q.moments(q.quad(t, S), st.f, st.df)
                for r in spec: spec[r] = spec[r] + Ti * q.RATES[r](mo, B)
            for k in KEEP:
                S = q.CANDIDATES[k](Se, w); got = T * rates(st, S, t, rng); mo = q.moments(q.quad(t, S), st.f, st.df)
                for i, p in enumerate(pts):
                    rows.append(dict(structure=name, family=fam, seed=seed, point=int(p), method=k,
                                     rainflow_db=float(q.level_db(got[i].mean() / service[i].mean())),
                                     se_db=float(20 / B / np.log(10) * np.hypot(got[i].std(ddof=1) / got[i].mean(), service[i].std(ddof=1) / service[i].mean()) / PIECES ** .5),
                                     dirlik_db=float(q.level_db(T * q.rate_dirlik(mo, B)[i] / spec['dirlik'][i])),
                                     narrowband_db=float(q.level_db(T * q.rate_narrow(mo, B)[i] / spec['narrowband'][i])),
                                     service_dirlik_over_rainflow_db=float(q.level_db(spec['dirlik'][i] / service[i].mean())),
                                     service_narrowband_over_rainflow_db=float(q.level_db(spec['narrowband'][i] / service[i].mean()))))
            print(name, fam, seed, flush=True)
            json.dump(rows, open(f'{q.RES}/rainflow.json', 'w'), indent=0)
