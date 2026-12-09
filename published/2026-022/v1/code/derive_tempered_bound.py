"""`tempered`'s halving rule: the bound on a run of rises, the halvings a size error needs, 90 degrees.

Restated from tempered.rs:458-619 at cf9ed5e5 for one grid line holding one record line and
one band: after each play, factor *= 0.5 if the error power rose since the play before, else
factor = min(1.5 factor, 1); the band steps back to its best drive when its power exceeds the
best by more than step_back_db, and the drive in force becomes the best when its power is below
the best. The first drive is Z R at gain 1. Margin 1.

Claim: a run of rises starting from f <= 1 multiplies the error by at most
prod_k (1 + g rho 2^-k) <= exp(2 g rho).
Claim: contraction after ceil(log2(g rho / (2 cos phi))) halvings.
"""
import numpy as np
from derive_common import check, crandn, done as finish

G = 0.25


def run(lam, plays, step_back=True, step_back_db=1.0, g=G, rng=None):
    """Scalar line: model 1, truth lam (true over model), reference 1."""
    r = 1.0 + 0j
    d = r  # seed Z R, Z = 1
    f = 1.0
    last = None
    best = np.inf
    best_d = None
    errs, factors = [], []
    for _ in range(plays):
        e = r - lam * d
        p = abs(e) ** 2
        errs.append(abs(e))
        if last is not None:
            f = 0.5 * f if p > last else min(1.5 * f, 1.0)
        last = p
        back = False
        if step_back:
            if p > best * 10 ** (step_back_db / 10):
                back = True
            elif p < best:
                best, best_d = p, d
        factors.append(f)
        d = best_d if back else d + g * f * e
    return np.array(errs), np.array(factors)


def runs_of_rises(errs):
    """Largest growth over a run of consecutive rises, and its length."""
    worst, k, start = 1.0, 0, 0
    out = []
    for i in range(1, len(errs)):
        if errs[i] > errs[i - 1] and errs[i - 1] > 1e-9 * errs[0]:
            # rises at the round-off floor (error under 1e-9 of the first) are not the walk's
            if k == 0:
                start = i - 1
            k += 1
            out.append((errs[i] / errs[start], k))
        else:
            k = 0
    return out


rng = np.random.default_rng(808)
viol_prod = viol_exp = 0
tight = 0.0
cases = 0
for trial in range(3000):
    rho = np.exp(rng.uniform(np.log(0.5), np.log(40)))
    phi = rng.uniform(-np.pi, np.pi)
    lam = rho * np.exp(1j * phi)
    for sb in (False, True):
        errs, _ = run(lam, 200, step_back=sb)
        for growth, k in runs_of_rises(errs):
            cases += 1
            prod = np.prod([1 + G * rho * 2.0 ** -i for i in range(k)])
            viol_prod += growth > prod * (1 + 1e-12)
            viol_exp += growth > np.exp(2 * G * rho) * (1 + 1e-12)
            tight = max(tight, growth / prod)
check("scalar line: every run of rises within prod(1 + g rho 2^-k)", viol_prod == 0,
      f"{cases} runs, {viol_prod} over; largest growth/product {tight:.4f}")
check("scalar line: within exp(2 g rho)", viol_exp == 0, f"{viol_exp} over")

# The three cases of derive_tempered.py.
for rho, deg, halv in ((12, 0, 1), (8, 70, 2), (20, 50, 2)):
    lam = rho * np.exp(1j * np.radians(deg))
    errs, fac = run(lam, 40, step_back=False)
    rr = runs_of_rises(errs)
    first = [x for x in rr if x[1] >= 1]
    # first run's total growth
    g1 = 1.0
    i = 1
    while i < len(errs) and errs[i] > errs[i - 1]:
        i += 1
    g1 = errs[i - 1] / errs[0]
    k_pred = int(np.ceil(np.log2(G * rho / (2 * np.cos(np.radians(deg))))))
    k_need = next(k for k in range(60) if G * 2.0 ** -k * rho < 2 * np.cos(np.radians(deg)))
    print(f"rho {rho} phi {deg}: first run grew {g1:.3f}; halvings needed {k_need}, "
          f"ceil formula {k_pred}, stated {halv}")
    check(f"halvings at rho {rho}, {deg} deg", k_need == halv == k_pred)

# The boundary: when g rho/(2 cos phi) is an exact power of 2 the ceil formula is one short.
rho, deg = 16.0, 0.0  # g rho / 2 = 2 exactly
k_pred = int(np.ceil(np.log2(G * rho / 2)))
k_need = next(k for k in range(60) if G * 2.0 ** -k * rho < 2)
check("at an exact power of two the formula should be floor(log2)+1, not ceil",
      k_need == k_pred + 1, f"needed {k_need}, ceil gives {k_pred} (boundary, factor exactly 1)")

# 100 degrees, rho 1: fixed gain grows; tempered stalls.
lam = np.exp(1j * np.radians(100))
fixed = abs(1 - G * lam) ** 60
e_nb, f_nb = run(lam, 61, step_back=False)
e_sb, f_sb = run(lam, 61, step_back=True)
print(f"fixed gain 60 plays x{fixed:.1f}; no step back max {e_nb.max() / e_nb[0]:.4f}; "
      f"with step back max {e_sb.max() / e_sb[0]:.4f}, end {e_sb[-1] / e_sb[0]:.4f}, "
      f"min {e_sb.min() / e_sb[0]:.4f}")
check("at 100 deg the error never falls below its start (scalar line)",
      e_nb.min() >= e_nb[0] * (1 - 1e-12) and e_sb.min() >= e_sb[0] * (1 - 1e-12))
e200, f200 = run(lam, 201, step_back=False)
print(f"factor after 200 plays without step back {f200[-1]:.3e}; with step back "
      f"{run(lam, 201)[1][-1]:.3e}")

# After a step back the factor is multiplied by 1.5 at once (0.5 x 1.5 = 0.75).
lam = 8 * np.exp(1j * np.radians(70))
e, f = run(lam, 30, step_back=True)
seq = " ".join(f"{x:.4g}" for x in f[:12])
print(f"factor sequence (rho 8, 70 deg, step back): {seq}")

# Several drives, non-normal Z H: the per-eigenvector bound does not bound the norm.
m = 2
worst_ratio = 0.0
for trial in range(2000):
    p = np.array([[1, rng.uniform(2, 20)], [0, 1]], complex)  # eigenvector matrix
    lams = np.array([rng.uniform(4, 12) * np.exp(1j * rng.uniform(-0.5, 0.5)),
                     rng.uniform(0.2, 1.0)])
    zh = p @ np.diag(lams) @ np.linalg.inv(p)
    rho = abs(lams).max()
    r = crandn(rng, m)
    d = np.linalg.solve(zh, r) * 0 + r  # seed Z R with Z = I, truth zh
    f, last = 1.0, None
    errs = []
    for _ in range(60):
        e = r - zh @ d
        pw = np.linalg.norm(e) ** 2
        errs.append(np.linalg.norm(e))
        if last is not None:
            f = 0.5 * f if pw > last else min(1.5 * f, 1.0)
        last = pw
        d = d + G * f * e
    for growth, k in runs_of_rises(np.array(errs)):
        worst_ratio = max(worst_ratio, growth / np.exp(2 * G * rho))
print(f"INFO non-normal 2-drive line (eigenvector-matrix off-diagonal 2 to 20): largest run "
      f"growth / exp(2 g rho_max) = {worst_ratio:.3f} over 2000 draws (no counterexample found; "
      f"the bound is proved only per eigen-direction)")
finish()
