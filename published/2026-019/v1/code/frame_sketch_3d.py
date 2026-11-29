"""Renders panel (a) of Figure 1 (figures/member.png, put together by member_drawing.py): a sketch of a twelve-shaker test frame of
the kind the members belong to. Four shakers stand under the fixture table and drive it vertically;
eight lie on the upper ring, two opposed pairs along each horizontal axis, and drive it sideways.
Each shaker is joined to the table by a rod. The orange member is one member of the upper ring, the
part the article studies; the two shakers on it push at its middle.

A drawing, not a design: the proportions are plausible, nothing is computed and nothing here is a
claim about any product. The member lengths in the sketch are not the 60 in of the study.

    python3 code/member_drawing.py          (draws the whole figure; needs pyvista and matplotlib)

Copyright 2026 Kevin Cross. MIT license.
"""
import json
import os

import numpy as np
import pyvista as pv
import vtk

# colors (the journal's figure palette)
BLUE, ORANGE, GREEN = '#2a78d6', '#eb6834', '#1baf7a'
STEEL, STEEL_DARK, ROD, LIGHT = '#aab4c0', '#7d8896', '#3a4350', '#d9dee4'
GHOST = 'ghost'                            # a near member drawn see-through

# geometry, inches (z up, the table at the center)
S = 20.5            # upper and lower ring member centerlines, from the center
W = 6.0             # member size, square tube
RING_BOT, RING_TOP = 19.0, 25.0
BASE_TOP = 6.0
PLATE_HALF, PLATE_BOT, PLATE_TOP = 6.0, 30.0, 34.0
AXIS_Z = 0.5 * (PLATE_BOT + PLATE_TOP)      # horizontal drive line, through the table's middle
R_BODY, L_BODY = 3.25, 9.7                  # shaker body
R_FLANGE, T_FLANGE = 3.7, 0.6
R_ARM = 1.6                                 # armature table
ROD_R = 0.25
LINK = 9.0                                  # rod, armature to table
PAIR = 4.0                                  # offset of each shaker of a pair from the axis
Z_PEDESTAL_TOP = PLATE_BOT - LINK - L_BODY  # the vertical shakers stand on pedestals


def box(x0, x1, y0, y1, z0, z1):
    return pv.Box(bounds=(x0, x1, y0, y1, z0, z1))


def cyl(p0, p1, r, res=64):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    c = pv.Cylinder(center=(p0 + p1) / 2, direction=d, radius=r, height=np.linalg.norm(d),
                    resolution=res, capping=True).triangulate()
    return c.compute_normals(split_vertices=True, feature_angle=30, auto_orient_normals=True)


def frame_parts():
    """(mesh, color) for the steel: upper ring, legs, base ring and the cross members under the
    vertical shakers. The left upper member (x = -S) is the one studied; the near leg and the
    two near members (y = -S) are drawn see-through so the vertical shakers show."""
    h = W / 2
    parts = []
    # legs at the corners, floor to the upper ring
    for sx in (-1, 1):
        for sy in (-1, 1):
            near = sx < 0 and sy < 0
            parts.append((box(sx * S - h, sx * S + h, sy * S - h, sy * S + h, 0, RING_BOT),
                          GHOST if near else STEEL))
    # upper ring: front and back run the full width, sides between them
    parts.append((box(-S - h, S + h, -S - h, -S + h, RING_BOT, RING_TOP), GHOST))
    parts.append((box(-S - h, S + h, S - h, S + h, RING_BOT, RING_TOP), STEEL))
    parts.append((box(-S - h, -S + h, -S + h, S - h, RING_BOT, RING_TOP), ORANGE))
    parts.append((box(S - h, S + h, -S + h, S - h, RING_BOT, RING_TOP), STEEL))
    # base ring between the legs, and two cross members under the vertical shakers
    parts.append((box(-S + h, S - h, -S - h, -S + h, 0, BASE_TOP), GHOST))
    parts.append((box(-S + h, S - h, S - h, S + h, 0, BASE_TOP), STEEL))
    for sx in (-1, 1):
        parts.append((box(sx * S - h, sx * S + h, -S + h, S - h, 0, BASE_TOP), STEEL))
    for sy in (-1, 1):
        parts.append((box(-S + h, S - h, sy * PAIR - h, sy * PAIR + h, 0, BASE_TOP), STEEL))
    return parts


def shaker(base_end, axis):
    """(mesh, color) for one shaker: body, mounting flange at the base end, a lighter ring and the
    armature table at the driving end, and the rod to the table. base_end is the center of the base
    end; axis is the unit drive direction (toward the table)."""
    a = np.asarray(axis, float)
    b = np.asarray(base_end, float)
    front = b + a * L_BODY
    arm = front + a * 0.35
    out = [(cyl(b + a * 0.02, front - a * 0.02, R_BODY), BLUE),
           (cyl(b, b + a * T_FLANGE, R_FLANGE), BLUE),
           (cyl(front - a * 0.5, front, R_BODY + 0.08), '#5d9ae0'),
           (cyl(front, arm, R_ARM), LIGHT),
           (cyl(arm, arm + a * LINK, ROD_R, res=24), ROD)]
    return out, arm + a * LINK


def cradle(x, y, along_x):
    """A cradle on the upper ring for a horizontal shaker: a base plate and two cheeks."""
    parts = [(box(x - 4, x + 4, y - 4, y + 4, RING_TOP, RING_TOP + 0.5), STEEL_DARK)]
    for s in (-1, 1):
        if along_x:
            parts.append((box(x - 1.5, x + 1.5, y + s * (R_BODY + 0.1), y + s * (R_BODY + 0.6),
                              RING_TOP + 0.5, AXIS_Z + 0.4), STEEL_DARK))
        else:
            parts.append((box(x + s * (R_BODY + 0.1), x + s * (R_BODY + 0.6), y - 1.5, y + 1.5,
                              RING_TOP + 0.5, AXIS_Z + 0.4), STEEL_DARK))
    return parts


def shaker_parts():
    parts = []
    reach = PLATE_HALF + LINK + 0.35 + L_BODY       # table center to a horizontal shaker's base end
    for side in (-1, 1):
        for off in (-PAIR, PAIR):
            # X pair on the side members (x = +-S), Y pair on the front and back members (y = +-S)
            sx, _ = shaker((side * reach, off, AXIS_Z), (-side, 0, 0))
            sy, _ = shaker((off, side * reach, AXIS_Z), (0, -side, 0))
            parts += sx + sy
            parts += cradle(side * S, off, True) + cradle(off, side * S, False)
    for x in (-PAIR, PAIR):
        for y in (-PAIR, PAIR):
            parts.append((box(x - 3.2, x + 3.2, y - 3.2, y + 3.2, BASE_TOP, Z_PEDESTAL_TOP),
                          STEEL_DARK))
            sz, _ = shaker((x, y, Z_PEDESTAL_TOP), (0, 0, 1))
            parts += sz
    return parts


def table():
    return [(box(-PLATE_HALF, PLATE_HALF, -PLATE_HALF, PLATE_HALF, PLATE_BOT, PLATE_TOP), GREEN)]


# points labeled in the figure, in model coordinates
ANCHORS = {
    'table': (PLATE_HALF * 0.2, -PLATE_HALF * 0.4, PLATE_TOP),
    'member': (-S - W / 2, S * 0.55, RING_BOT + 1.5),
    'z_shaker': (PAIR + R_BODY * 0.7, -PAIR - R_BODY * 0.7, Z_PEDESTAL_TOP + 4.0),
    'xy_shaker': (-PLATE_HALF - LINK - 4.0, -PAIR - R_BODY + 0.2, AXIS_Z - 1.0),
    'rod': (PAIR - 0.9, -PLATE_HALF - LINK * 0.45, AXIS_Z),
    'ghost': (S * 0.55, -S - W / 2, RING_BOT + 1.0),
}
TRIAD_O, TRIAD_LEN = (-S - 26, -S + 14, 0.0), 8.0
for _k, _d in (('x', (1, 0, 0)), ('y', (0, 1, 0)), ('z', (0, 0, 1))):
    ANCHORS['triad_' + _k] = tuple(o + (TRIAD_LEN + 2.5) * d for o, d in zip(TRIAD_O, _d))


def triad():
    """Three small arrows for the axes, beside the frame."""
    out = []
    for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        out.append((pv.Arrow(start=TRIAD_O, direction=d, scale=TRIAD_LEN, tip_length=0.3,
                             tip_radius=0.09, shaft_radius=0.03), '#566372'))
    return out


CAMERA = (-105, -175, 62)


def render(path, size=(2400, 2100)):
    pv.global_theme.font.family = 'arial'
    p = pv.Plotter(off_screen=True, window_size=size, lighting='none')
    p.set_background('white')
    for mesh, color in frame_parts() + table() + shaker_parts() + triad():
        ghost = color == GHOST
        p.add_mesh(mesh, color=STEEL if ghost else color, opacity=0.12 if ghost else 1.0,
                   smooth_shading='Normals' in mesh.point_data, ambient=0.28, diffuse=0.72,
                   specular=0.10)
        edges = mesh.extract_feature_edges(boundary_edges=True, feature_edges=True,
                                           manifold_edges=False, non_manifold_edges=False,
                                           feature_angle=40)
        if edges.n_points:
            p.add_mesh(edges, color='#8a939e' if ghost else '#2b2f36',
                       line_width=1.3 if ghost else 1.6)
    # lights: key from the upper left front, fill from the right, a little from below
    for pos, inten in (((-60, -90, 140), 0.85), ((90, -30, 60), 0.35), ((0, 0, -80), 0.12)):
        p.add_light(pv.Light(position=pos, focal_point=(0, 0, 15), intensity=inten,
                             light_type='scene light'))
    p.enable_depth_peeling(number_of_peels=8)
    p.enable_parallel_projection()
    p.camera.focal_point = (0, 0, 15)
    p.camera.position = CAMERA
    p.camera.up = (0, 0, 1)
    p.reset_camera(bounds=(-S - 28, S + 4, -S - 6, S + 4, 0, PLATE_TOP + 1))
    p.camera.zoom(1.12)
    p.enable_anti_aliasing('ssaa')
    p.render()
    coord = vtk.vtkCoordinate()
    coord.SetCoordinateSystemToWorld()
    w, h = p.window_size
    marks = {}
    for k, xyz in ANCHORS.items():
        coord.SetValue(*xyz)
        dx, dy = coord.GetComputedDoubleDisplayValue(p.renderer)
        marks[k] = (dx / w, dy / h)          # fractions of the image, origin at the bottom left
    p.screenshot(path)
    p.close()
    return marks


if __name__ == '__main__':
    import tempfile
    out = os.path.join(tempfile.gettempdir(), 'frame_sketch.png')
    print(json.dumps(render(out), indent=1))
    print('wrote', out)
