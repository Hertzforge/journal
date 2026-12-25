"""E2b, designed after E2's first event was read, run on events nobody had looked at (seeds 41, 42).
Every specification is extended two ways:
  d   the same directions two octaves below the band, where the SRS reads the displacement of the combination;
  q   the same directions at Q 50 as well as Q 10, the article's own damping (A) or near it (B).
Usage: e2b_extended.py MODEL event ..."""
import sys, time
from cand import *
import cand

MEMBERS = 6


class Wide(Grid):
    """The model's grid with more oscillators judged than wavelets made. Wavelets stay at the band's points."""

    def __init__(self, base, low, qs):
        self.__dict__.update(base.__dict__); self.base = base
        ext = base.f[0] * 2.0 ** (np.arange(-12, 0) / 6.0) if low else np.zeros(0)
        parts = [(np.concatenate([ext, base.f]), base.q)] + [(base.f, q) for q in qs]
        self.f = np.concatenate([f for f, _ in parts])
        ba = [srs.ramp_invariant(f, base.fs, srs.damping_for(q)) for f, q in parts]
        self.b, self.a = np.concatenate([b for b, _ in ba]), np.concatenate([a for _, a in ba]); self.R = {}
        for c in COUNTS:
            t = np.zeros((len(base.f), base.nt))
            for j, w in enumerate(base.w[c]): t[j, :w.size] = w
            self.R[c] = self.osc(t).astype(np.float32)


def set_to(wide, kind, x, rng, target=None, S=None):
    """A pulse set for `kind` (C0 or C2) judged on the wide grid; always the four-wavelet form."""
    g = wide.base; n = 6; J = len(g.f); base_S = wide.srs(x) if S is None else S
    U = scaled(np.eye(n), base_S)
    if kind == 'C2': U = np.concatenate([U, scaled(pair_rows(n)[0], base_S)], 1)
    T = combo(wide.osc(x), U) if target is None else target
    lo = int(np.argmin(np.abs(wide.f - g.f[0])))                 # where the band's own points start
    amp = base_S[lo:lo + J]
    for _ in range(4):
        st = starts(rng, g, n, 4, kind != 'C0'); A = rng.normal(size=(n, J, 4)) * amp.T[:, :, None] * 0.1
        made = synthesize(wide, U, T, st, rng.choice(COUNTS, J), A, passes=30, stop=0.5)
        if made.rms <= cand.LIMIT: return made
    return None


VARIANTS = {'': (False, ()), 'd': (True, ()), 'q': (False, (50.0,)), 'dq': (True, (50.0,))}


def main():
    name = sys.argv[1]; m = model(name); g = m.g; wides = {v: Wide(g, *a) for v, a in VARIANTS.items()}
    for e in map(int, sys.argv[2:]):
        x, _ = m.event(np.random.default_rng([41, e])); ref = m.lab(x); out, meta = {}, []; t = time.time()
        for kind in ('C0', 'C2'):
            for v, w in wides.items():
                for k in range(MEMBERS):
                    made = set_to(w, kind, x, np.random.default_rng([42, e, k]))
                    if made is None: meta.append((kind + v, k, np.nan, np.nan)); continue
                    y = m.lab(made.x); out[f'{kind}{v}_{k}'] = np.concatenate([db(y[i] / ref[i]) for i in ('stress', 'acc')]); meta.append((kind + v, k, made.rms, made.worst))
                print(name, e, kind + v, round(time.time() - t), 's', np.round(meta[-1][2:], 2), flush=True)
        for k in range(MEMBERS):                                   # the one-waveform floor, extended the same way
            c = np.random.default_rng([43, e]).choice((-1, 1), 6) * np.sqrt(np.mean(g.srs(x) ** 2, 0)); c = c / abs(c[0]); one = x[:1]; base = m.lab(c[:, None] * one)
            for v in ('', 'dq'):
                w = wides[v]; S1 = w.srs(one); rng = np.random.default_rng([44, e, k])
                for _ in range(4):
                    st = starts(rng, g, 1, 4, True); lo = int(np.argmin(np.abs(w.f - g.f[0]))); A = rng.normal(size=(1, len(g.f), 4)) * S1[lo:lo + len(g.f)].T[:, :, None] * 0.1
                    made = synthesize(w, scaled(np.eye(1), S1), np.ones((len(w.f), 1)), st, rng.choice(COUNTS, len(g.f)), A, passes=30, stop=0.5)
                    if made.rms <= cand.LIMIT: break
                else: meta.append(('floor' + v, k, np.nan, np.nan)); continue
                y = m.lab(c[:, None] * made.x); out[f'floor{v}_{k}'] = np.concatenate([db(y[i] / base[i]) for i in ('stress', 'acc')]); meta.append(('floor' + v, k, made.rms, made.worst))
        np.savez_compressed(f'{WORK}/x2_{name}_{e}.npz', meta=np.array(meta, dtype=object).astype(str), n_stress=len(ref['stress']), **out)


if __name__ == '__main__': main()
