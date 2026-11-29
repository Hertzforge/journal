The data behind each figure and table, written by `../code/frame_members.py` (and one file by
`../code/torsion_3030.py`). CC BY 4.0.
Units: inch, pound-force, pound (weight), hertz; inertance in g per lbf.

The response measure throughout is the mid-span driving-point inertance of the 60 in member clamped
at both ends, over 10 to 4,000 Hz: the peak, and the band average (root-mean-square with every octave
weighted equally). Lower is better.

- `survey.csv`: the 144 sections, their properties with the design wall thickness, the mid-span
  stiffness (simple, strong axis; and with shear, weaker axis), the first bending frequency (simple,
  strong axis; and Timoshenko, weaker axis), the first torsion frequency, and whether each passes the
  300,000 lbf/in requirement on the strong-axis simple rule and on the weaker-axis rule with shear.
- `section_rank.csv`: the 31 closed sections that pass the requirement, bare, full of dry sand and
  full of steel shot: the steel's and the fill's weight, the weaker-axis first bending frequency, the
  peak and band-average inertance (worse axis), and each section's rank on each of the six measures.
- `treatments.csv`: each of the nine fills and linings in HSS 6x6x1/4, full: its added mass, the
  member's weight, the first bending and torsion frequencies and their change from the bare tube, its
  share of the bending strain energy, Q with how it was estimated (the bolted ends' loss factor
  included), the peak inertance and its frequency, the band average, and the material cost (2026).
- `fill_sweep.csv`: dry sand and steel shot from 0 to 100 percent of the cavity height: each fill's
  weight, Q, peak and band-average inertance at the loss factor used and at the ends of its published
  range, and the first bending frequency.
- `frf.csv`: mid-span driving-point inertance, g/lbf, for four cases: `bare_hss` (HSS 6x6x1/4),
  `sand100` and `shot100` (full of dry sand and of steel shot) and `al_3030` (aluminum T-slot
  extrusion).
- `al_3030_torsion.csv`: written by `../code/torsion_3030.py`. The area, bending second moment and
  torsion constant of 80/20 Part 3030 traced from its maker's profile drawing, with every metal surface
  as traced and moved in and out by one pixel (0.004 in); the solver's check on a solid 3 in square
  against the exact value; and the maker's published area and second moment.
- `member_summary.csv`: the single values quoted in the text and in Tables 1 to 3.
