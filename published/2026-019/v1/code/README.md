The code behind every number and figure in the article. MIT license.

- `frame_members.py` holds the models (section properties, mid-span stiffness, the bending and
  torsion frequencies, the Timoshenko finite-element beam, the fills, the damping estimates and the
  response measure: the mid-span driving-point inertance over 10 to 4,000 Hz, its peak and its band
  average, by modal superposition of the finite-element model) and writes every file in `../data`.
  Run it from the article folder: `python3 code/frame_members.py` (Python 3.9 or later and NumPy).
- `torsion_3030.py` computes the torsion constant of the aluminum T-slot extrusion (80/20 Part 3030)
  from its maker's dimensioned profile drawing, fetched from the Internet Archive (the drawing is not
  distributed with the article), and writes `../data/al_3030_torsion.csv`. Run it first:
  `python3 code/torsion_3030.py` (NumPy, SciPy and Pillow). `frame_members.py` reads its output.
- `survey.py`, `section_rank.py`, `treatments.py`, `fill_sweep.py` and `frf.py` each define
  `figure()`, returning the Plotly figure of the same name from its data file.
- `member_drawing.py` draws `../figures/member.png`: (a) a sketch of a twelve-shaker frame, rendered
  in 3-D by `frame_sketch_3d.py`, and (b, c) the member model and its cross-section. Run it from the
  article folder: `python3 code/member_drawing.py` (matplotlib, NumPy and PyVista). It is a drawing;
  nothing in it is computed.
- The damping of the bolted ends, `ETA_JOINT` in `frame_members.py`, is added to every case, bare or
  filled; its sources are given beside it.

Every value marked ASSUMED in `frame_members.py` rests on no measurement and no cited source.
