"""The matched lab, fed the exact motion that its own six forces make in the field model, must
return the field model's stress. SIMULATED."""
import json; from models import *
out = {}
for M in (Barc, FrameSet):
    m = M(); f = np.geomspace(m.fmin, m.fmax, 7); p = np.zeros(12, complex); p[PAIR] = source(0)[:6]
    y, s = m.field(0, 0, f, p, src=0, unit=False); g = m.lab(0, 0, f, 'matched', unit=False)
    out[m.name] = float(np.abs(mises_rms(np.einsum('frki,fi->frk', g, y)) / s - 1).max())
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/results/verify_matched.json'), 'w'), indent=1); print(out)
