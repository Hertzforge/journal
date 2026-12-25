"""the study's closed forms against the package's `expand` and `leave_one_out`, on one flight of each structure."""
import sys
import numpy as np
from hertzforge.core import field_to_lab as ftl
import core, models
for name in ('barc', 'frame0'):
    st = models.structure(name); md = st.model; pr = core.Prior(st, md)
    u = st.unit('medium', 5); fl = core.Flight(st, u, np.random.default_rng(5)); tr = core.Truth(st, fl)
    print(name, 'modes', len(md.f), 'bands', len(fl.where))
    for n in (4, 12):
        dofs = core.triax(np.random.default_rng(n).choice(len(md.c), n, replace=False))
        seen = core.reading(u, dofs, np.random.default_rng(1)); noise = 1e-4 * fl.mean
        fit = core.Fitted(st, md, pr, dofs, 'f1.5')
        mine = core.score(st, md, fl, tr, fit, dofs, seen, noise)
        q = fl.q; r = q.shape[2] // 2; z = q[:, :, :r] + 1j * q[:, :, r:]
        a = np.einsum('cm,mlr->lcr', seen, z)
        s = np.einsum('lar,lbr->lab', a.conj(), a) + noise * np.eye(len(dofs))
        nb = [(lo, hi) for k, lo, hi in core.bands_of(st) if k == 'narrow']
        nb[-1] = (nb[-1][0], nb[-1][1] + 1)
        t = md.t.reshape(-1, len(md.f))
        ex = ftl.expand(fl.f, s, md.c.reshape(-1, len(md.f))[dofs], t, md.f, nb, ftl.ModeRule(factor=1.5), allowed_db=3.0,
                        regularize=0.001, points=dofs // 3)
        for b in range(len(nb)):
            at = fl.where[b]; asd = np.real(np.einsum('lii->li', ex.density[at])).T
            got = (core.rms(core.db(asd.sum(1), tr.level[b])), core.rms(core.db(asd, tr.line[b])), ex.check.judged_db[b], np.nanmax(ex.check.band_db[b]))
            want = mine[b, [0, 2, 6, 7]]
            d = np.nanmax(np.abs(np.array(got) - want))
            print(n, b, np.round(want, 3), 'largest difference %.1e' % d); assert d < 1e-3 or b == len(nb) - 1 and d < 0.05
