"""Where the package's placement refuses, and its message. SIMULATED.

`choose_points` accepts a plan at few points and refuses it at more, saying to add sensors. For each structure and
count: accepted or refused, the message, and the rank of the modes' shapes at ALL the candidates (over 1e-2 and over
machine precision): where the shapes are not independent at the candidates, no count of sensors can tell them apart.
"""
import numpy as np

import models
from analyze import NAMES, write
from hertzforge.core import field_to_lab as ftl


def main():
    rows = []
    for name in NAMES:
        st = models.structure(name)
        use = ftl.ModeRule(factor=1.0).pick(st.model.f, *st.span)
        s = np.linalg.svd(st.model.c.reshape(-1, len(st.model.f))[:, use], compute_uv=False)
        for n in (2, 3, 4, 6, 8, 10, 12, 16, 20, 24, 30):
            try:
                ftl.choose_points(st.model.c, n, st.model.f, [st.span], ftl.ModeRule(factor=1.0))
                got = 'accepted'
            except ValueError as e:
                got = f'refused: {e}'
            rows.append([name, n, 3 * n, len(use), int((s > 0.01 * s[0]).sum()), float(s[0] / s[-1]), got])
            print(*rows[-1])
    write('choose_points_refusal.csv', ['structure', 'triaxial_points', 'channels', 'modes', 'shapes_over_1_percent', 'condition_all_candidates', 'result'], rows)


if __name__ == '__main__':
    main()
