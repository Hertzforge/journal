"""Checks of damage_lib against direct arithmetic and against the package. SIMULATED. Prints; asserts.

Copyright 2026 Kevin Cross. MIT license."""
import damage_lib as q
from damage_lib import np
from hertzforge.core import fatigue, mission as pk
from hertzforge.core.data import Psd
st = q.Structure('barc'); m = q.mission(st, 0); S = m['S'][0]
g = q.quad(st.t, S); a = q.moments(g, st.f, st.df); c = q.st_moments(st, S)
print('moments, largest relative difference', max(np.abs(x / y - 1).max() for x, y in zip(a, c)))
assert max(np.abs(x / y - 1).max() for x, y in zip(a, c)) < 1e-9
d = q.directions(3, 50, 1, True)
direct = np.einsum('na,fab,nb->nf', d, S, np.conj(d)).real
assert np.abs(q.along(S, d) / direct - 1).max() < 1e-6
# damage formulas against the package's
for name, mine, theirs in (('narrowband', q.rate_narrow(a, 7.5), fatigue.narrowband_damage(a[0], a[2], 7.5, 1.0)),
                           ('dirlik', q.rate_dirlik(a, 7.5), fatigue.dirlik_damage(*a, 7.5, 1.0))):
    print(name, 'against the package, largest relative difference', np.abs(mine / theirs - 1).max())
    assert np.abs(mine / theirs - 1).max() < 1e-6
# one event alone, compressed by its scalar: no change anywhere
e = q.level_db(q.damage(st, S * 100 ** (2 / 7.5), 36.0) / q.damage(st, S, 3600.0))
print('one event compressed 100 to 1, largest error dB', np.abs(e).max()); assert np.abs(e).max() < 1e-9
# the candidates' errors do not depend on the test time
Te = m['T']
for k in ('per_axis_avg_coherence', 'directional_fit', 'principal', 'exposure_weighted_sum'):
    r = []
    for T in (Te.sum(), Te.sum() / 10, Te.sum() / 1000):
        own = sum(q.damage(st, s, t) for s, t in zip(m['S'], Te))
        r.append(q.level_db(q.damage(st, q.CANDIDATES[k](m['S'], Te / T), T) / own))
    print(k, 'change with test time, dB', np.abs(r[0] - r[2]).max()); assert np.abs(r[0] - r[2]).max() < 1e-6
# the per-axis levels of the study's Q = 10 form against the package's own synthesis, axis 1
fn = 20 * 2 ** (np.arange(0, 80) / 12)
HH = np.abs(1 / (1 - (st.f[None] / fn[:, None]) ** 2 + 1j * st.f[None] / fn[:, None] / 10.0)) ** 2
T = Te.sum() / 10; D = 0; events = []
for i, (s, t) in enumerate(zip(m['S'], Te)):
    g = s[:, 0, 0].real; m0 = HH @ g; m2 = HH @ (g * st.f ** 2); D = D + t * np.sqrt(m2 / m0) * m0 ** 3.75
    psd = Psd(st.f, g[None], response_dof=['1X+'], reference_dof=['1X+'], ordinate_dim='acceleration**2/frequency', ordinate_unit='m/s^2')
    events.append(pk.Event(f'e{i}', psd, duration=float(t), steady_gaussian=True))
mine = (D / (fn * T)) ** (2 / 7.5) * 2 / (np.pi * fn * 10)
made = pk.synthesize(pk.mission_spectra(pk.Series('life', tuple(events)) , b=7.5, q=10.0, frequencies=fn), T, acceptance=pk.Acceptance('check', 'comparison'))
theirs = next(getattr(made, n) for n in ('asd', 'specification', 'test', 'psd') if hasattr(made, n))
v = np.interp(np.log(fn), np.log(np.asarray(theirs.abscissa)), np.log(np.real(np.atleast_2d(theirs.ordinate)[0])))
gap = 10 * np.log10(mine) - 10 / np.log(10) * v
print('per-axis Q = 10 form against the package synthesis, dB: median', np.median(gap), 'largest', np.abs(gap).max(), 'inside 40 to 1000 Hz', np.abs(gap[(fn > 40) & (fn < 1000)]).max())
