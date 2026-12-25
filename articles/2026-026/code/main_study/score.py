"""One trial: every layout, fill and drive estimate against the field."""
import numpy as np

import common as c


def reducer(f, df, edges):
    """Band starts for np.add.reduceat over lines, checked for empty bands."""
    at = np.searchsorted(f, edges[:-1])
    assert np.all(np.diff(np.r_[at, len(f)]) > 0) and f[-1] < edges[-1]
    return at


def pick_gauges(field, controls, count=4):
    """Truth gauges among the judged channels, in order: each is the channel whose field mode shapes
    (elastic modes under 2,000 Hz, each scaled to unit rms over the judged channels) lie farthest
    outside the span of the controls' and the gauges' already taken. Shapes only; no response."""
    k = (field.fn > 1) & (field.fn < 2000)
    size = np.sqrt(np.mean(field.judge[:, k] ** 2, axis=0))
    J, A = field.judge[:, k] / size, field.ctrl[controls][:, k] / size
    out = []
    for _ in range(count):
        Q = np.linalg.svd(A, full_matrices=False)[2]
        left = np.linalg.norm(J - (J @ Q.T) @ Q, axis=1)
        left[out] = -1
        out.append(int(np.argmax(left)))
        A = np.vstack([A, J[out[-1]]])
    return np.array(out)


def ms_stress(T, D, case, w, at):
    """Mean square stress, bands x elements. T is lines x stress rows x drives per unit drive."""
    G = D @ c.herm(D)
    line = np.einsum('lri,lri->lr', T @ G, T.conj()).real * w
    band = np.add.reduceat(line, at, axis=0).reshape(len(at), *case.stress.shape[:2])
    return band


def elements(case, band):
    return band.sum(2) if case.reduce == 'sum' else band.max(2)


def stress_scores(case, band, field_band):
    """(per band: upper-half rms error; dict of the summary measures)."""
    s, t = elements(case, band), elements(case, field_band)
    e = 10 * np.log10(np.maximum(s, 1e-300) / t)
    top = t >= np.median(t, axis=1, keepdims=True)
    per = np.sqrt(np.sum(np.where(top, e ** 2, 0), axis=1) / top.sum(1))
    S, T = elements(case, band.sum(0)[None])[0], elements(case, field_band.sum(0)[None])[0]
    E = 10 * np.log10(np.maximum(S, 1e-300) / T)
    up = T >= np.median(T)
    return per, dict(
        to=per.mean(), to_all=np.sqrt(np.mean(e ** 2, axis=1)).mean(), to_worst=np.abs(e).max(1).mean(),
        to_bias=(np.sum(np.where(top, e, 0), axis=1) / top.sum(1)).mean(),
        wb=np.sqrt(np.mean(E[up] ** 2)), wb_all=np.sqrt(np.mean(E ** 2)), wb_worst=np.abs(E).max(),
        wb_bias=E[up].mean())


def trial(field, lab, Lf, layout, f, df, edges=c.THIRDS, noise=None, fills=c.FILLS,
          estimates=c.ESTIMATES, both=True, check=None, gauge_rng=None):
    c_all, s_all, _ = layout
    at, w = reducer(f, df, edges), df[:, None]
    qf = field.modal(f, field.force) @ Lf
    A = field.stress.reshape(-1, len(field.fn))
    field_band = np.add.reduceat(np.sum(np.abs(A @ qf) ** 2, axis=2) * w, at, axis=0
                                 ).reshape(len(at), *field.stress.shape[:2])
    Xc_all, yj = c.acc(field.ctrl[c_all], qf, f), c.auto(c.acc(field.judge, qf, f)) * w
    gj = np.add.reduceat(yj, at, axis=0)
    rows = []
    q1 = lab.modal(f, lab.shk[s_all[:6]])
    T = lab.stress.reshape(-1, len(lab.fn)) @ q1
    Hj = c.acc(lab.judge, q1, f)
    for nc, ns in c.SETUPS:
        Xc = Xc_all[:, :nc]
        H = c.acc(lab.ctrl[c_all[:nc]], q1, f)
        Hm = H
        if noise is not None:
            n = noise.standard_normal((2, *H.shape))
            Hm = H * (1 + 0.03 / np.sqrt(2) * (n[0] + 1j * n[1]))
        y = c.auto(Xc)
        refs, miss = c.fills(Hm, y, Xc @ c.herm(Xc))
        if check is not None:
            check(refs, y, Hm)
        svd = np.linalg.svd(Hm, full_matrices=False)
        cond = svd[1][:, 0] / svd[1][:, -1]
        gauges = pick_gauges(field, c_all[:nc])
        other = gauge_rng.permutation(len(field.judge))[:4] if gauge_rng is not None else gauges
        unmet = np.abs(miss).max(1)
        common = dict(nc=nc, ns=ns, cond=np.median(cond), cond90=np.quantile(cond, .9),
                      cut100=np.mean(cond > 100), cut1000=np.mean(cond > 1000),
                      unmet001=np.mean(unmet > 0.01), unmet1=np.mean(unmet > 1.0))
        off = ~np.eye(nc, dtype=bool)
        ct = c.coh(refs['field'])
        for fill in fills:
            L = c.factor(refs[fill])
            gap = np.sqrt(np.mean(np.abs(c.coh(refs[fill]) - ct)[:, off] ** 2))
            for est in estimates:
                D0 = c.drive_estimate(svd, est) @ L
                miss_db = 10 * np.log10(np.maximum(c.auto(Hm @ D0), 1e-300) / y).mean(1)
                for held in ((True, False) if both and est != 'plain' else (est != 'plain',)):
                    D = D0 * 10 ** (-miss_db / 20)[:, None, None] if held else D0
                    per, sc = stress_scores(lab, ms_stress(T, D, lab, w, at), field_band)
                    aj = c.auto(Hj @ D) * w
                    bj = np.add.reduceat(aj, at, axis=0)
                    ej = 10 * np.log10(np.maximum(bj, 1e-300) / gj)
                    ew = 10 * np.log10(aj.sum(0) / yj.sum(0))
                    rms = lambda x: float(np.sqrt(np.mean(np.square(x))))
                    e_ctrl = 10 * np.log10(np.maximum(c.auto(H @ D), 1e-300) / y)
                    p = np.sum(np.abs(D) ** 2, axis=(1, 2)) * df
                    row = dict(**common, fill=fill, est=est, held=int(held), **sc,
                               acc_to=rms(ej), acc_wb=rms(ew), ctrl=rms(e_ctrl), ctrl_mean=e_ctrl.mean(),
                               ctrl_worst=np.abs(e_ctrl).max(), power=10 * np.log10(p.sum()), gap=gap)
                    for g in c.GAUGES:
                        row[f'g{g}_to'], row[f'g{g}_wb'] = rms(ej[:, gauges[:g]]), rms(ew[gauges[:g]])
                        row[f'r{g}_to'], row[f'r{g}_wb'] = rms(ej[:, other[:g]]), rms(ew[other[:g]])
                    row.update({f'b{i:02d}': v for i, v in enumerate(per)})
                    rows.append(row)
    return rows
