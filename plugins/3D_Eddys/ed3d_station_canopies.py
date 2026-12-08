# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Canopies for IngeTrazo
# Copyright (C) 2026 Phillip Edwards (Eddy)
# Written with the help of AI (Claude).
#
# This program is free software: you can redistribute it and/or modify it under the
# terms of the GNU General Public License as published by the Free Software Foundation,
# either version 3 of the License, or (at your option) any later version.
# It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY;
# without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
# PURPOSE. See the LICENSE file or <https://www.gnu.org/licenses/> for details.

"""
3D Canopies - canopies, verandas, shelters and kiosk roofs with fancy valancing for IngeTrazo
(railway platforms, shop fronts, porches, bus shelters, market stalls, arcades)
Lean-to: select the station building's wall face and the canopy runs the length of it,
sloping down to the front, on a row of columns, with valancing along the front and ends.
Island / umbrella: select the platform's top face; one row of columns down the middle,
the roof falling both ways (or a butterfly roof falling to the middle), valancing both sides.
Ridge and furrow: select a wall face; glazed ridges running out from the wall, with a
boarded gable over the front of each.

Columns: cast iron (plinth, moulded base, shaft, necking, flared capital, abacus) with
pierced spandrel brackets, or square timber posts with knee braces.
Roof: plain (boarded / slated / felted) or glazed, with glazing bars and glass.
Valancing: dagger, rounded, fleur, saw-tooth or plain boards, with pierced holes - one
flat strip per side, so it prints lying down.

Every part is a closed solid, in its own group (columns, brackets, beams, roof, glass,
valance), so they can be printed separately. Sizes are real-world mm. Ctrl+Alt+C.
"""

import math
import os
import json
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QComboBox, QCheckBox,
                               QDoubleSpinBox, QPushButton, QLabel, QMessageBox, QTabWidget, QWidget)

PLUGIN_NAME = "3D Canopies"
VERSION = "2.3"  # 2.3: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; 2.2: renamed 3D Canopies (it makes verandas, porches, shelters, kiosks and arcades as well as station canopies); built groups are called "Canopy - ..."; 2.1: version number in the standard x.y style (was 2)


def _ed3d_organise(scene, group):
    """Hands a new group to 3D Layers & Colours, if it's there, to put on its layer and colour
    its parts. Never stops a build: if anything goes wrong the group is simply left as it is."""
    import sys as _sys
    try:
        for _nm, _mod in list(_sys.modules.items()):
            if _nm.endswith("ed3d_layers_colours") and hasattr(_mod, "organise"):
                _mod.organise(scene, group, PLUGIN_NAME)
                return
    except Exception as _e:
        print("%s: layers & colours skipped: %s" % (PLUGIN_NAME, _e))

SCALE = 0.001
Z = (0.0, 0.0, 1.0)

# ---------------------------------------------------------------------------
# Geometry helpers (shared with Wood Planking and Chimneys)
# ---------------------------------------------------------------------------
def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def v_mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def v_len(a): return math.sqrt(v_dot(a, a))


def v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def v_norm(a):
    L = v_len(a)
    return (a[0] / L, a[1] / L, a[2] / L) if L > 1e-15 else (0.0, 0.0, 0.0)


def area2(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                     for i in range(len(poly)))


def bbox(poly):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return min(xs), max(xs), min(ys), max(ys)


def clean(poly, eps=1e-6):
    out = []
    for p in poly:
        if not out or abs(p[0] - out[-1][0]) > eps or abs(p[1] - out[-1][1]) > eps:
            out.append((float(p[0]), float(p[1])))
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) <= eps and abs(out[0][1] - out[-1][1]) <= eps:
        out.pop()
    k = 0
    while len(out) > 3 and k < len(out):
        a, b, c = out[k - 1], out[k], out[(k + 1) % len(out)]
        cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(cr) < 1e-9 and (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]) >= 0:
            del out[k]
        else:
            k += 1
    if len(out) < 3 or abs(area2(out)) < 1e-6:
        return None
    return out if area2(out) > 0 else out[::-1]


def clip_half(poly, a, b, c):
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def clip_convex(poly, conv):
    n = len(conv)
    for i in range(n):
        p, q = conv[i], conv[(i + 1) % n]
        dx, dy = q[0] - p[0], q[1] - p[1]
        poly = clip_half(poly, -dy, dx, dy * p[0] - dx * p[1])
        if len(poly) < 3:
            return None
    return clean(poly)



def _items(x):
    if x is None:
        return []
    if isinstance(x, dict):
        return list(x.values())
    try:
        return list(x)
    except Exception:
        return []


def _pos(v):
    for get in (lambda: (v.x(), v.y(), v.z()), lambda: (v.x, v.y, v.z), lambda: (v[0], v[1], v[2])):
        try:
            x, y, z = get()
            return (float(x), float(y), float(z))
        except Exception:
            pass
    return None


def _newell(pts):
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return v_norm((nx, ny, nz))


def selected_faces(scene):
    out = []
    for e in _items(getattr(scene, 'selection', None)):
        if getattr(e, 'mesh', None) is not None:
            continue
        vs = getattr(e, 'vertices', None)
        if vs is not None and not callable(vs) and len(_items(vs)) >= 3:
            out.append(e)
    return out




# ---------------------------------------------------------------------------
# Solids: a list of faces, each (outer loop, [hole loops])
# ---------------------------------------------------------------------------
def solid_volume(faces):
    v = 0.0
    for outer, holes in faces:
        for loop in [outer] + list(holes):
            for j in range(1, len(loop) - 1):
                v += v_dot(loop[0], v_cross(loop[j], loop[j + 1]))
    return v / 6.0


def fixed(faces):
    """Turned outward if it came out inside out."""
    if solid_volume(faces) < 0:
        return [(list(reversed(o)), [list(reversed(h)) for h in hs]) for o, hs in faces]
    return faces


def box_solid(foot, z0, z1):
    """An upright prism: a convex plan outline (counter-clockwise) from z0 to z1."""
    foot = clean(foot)
    if not foot or z1 - z0 < 1e-9:
        return None
    n = len(foot)
    faces = [([(x, y, z1) for x, y in foot], []), ([(x, y, z0) for x, y in reversed(foot)], [])]
    for i in range(n):
        (ax, ay), (bx, by) = foot[i], foot[(i + 1) % n]
        faces.append(([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], []))
    return fixed(faces)


def lathe(profile, cx, cy, z0, nseg=24, rot=0.0):
    """Turn a closed profile [(r, z)] (r >= 0) round an upright axis. Flat rings come out as
    one face with a hole, flat discs as one face, so there are no stray edges."""
    angs = [rot + 2 * math.pi * k / nseg for k in range(nseg)]

    def P(r, z, a):
        return (cx + r * math.cos(a), cy + r * math.sin(a), z0 + z)
    faces = []
    m = len(profile)
    for i in range(m):
        (ra, za), (rb, zb) = profile[i], profile[(i + 1) % m]
        if abs(ra - rb) < 1e-12 and abs(za - zb) < 1e-12:
            continue
        if ra < 1e-12 and rb < 1e-12:
            continue                                   # along the axis: nothing
        if abs(za - zb) < 1e-12:
            # flat: wound as the strip of quads [a(t1), b(t1), b(t2), a(t2)] would be
            if rb > ra:
                outer = [P(rb, za, a) for a in angs]
                hole = [P(ra, za, a) for a in reversed(angs)] if ra > 1e-12 else None
            else:
                outer = [P(ra, za, a) for a in reversed(angs)]
                hole = [P(rb, za, a) for a in angs] if rb > 1e-12 else None
            faces.append((outer, [hole] if hole else []))
            continue
        for k in range(nseg):
            a1, a2 = angs[k], angs[(k + 1) % nseg]
            if ra < 1e-12:
                faces.append(([P(0, za, 0), P(rb, zb, a1), P(rb, zb, a2)], []))
            elif rb < 1e-12:
                faces.append(([P(ra, za, a1), P(0, zb, 0), P(ra, za, a2)], []))
            else:
                faces.append(([P(ra, za, a1), P(rb, zb, a1), P(rb, zb, a2), P(ra, za, a2)], []))
    return fixed(faces)





# ---------------------------------------------------------------------------
# Building blocks (local frame: x along the canopy, y out from the wall / across, z up; mm)
# ---------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    if x1 - x0 < 1e-6 or y1 - y0 < 1e-6 or z1 - z0 < 1e-6:
        return None
    return box_solid([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def plate(outline, holes, O, U, V, W, t0, t1):
    """A flat piece: a 2D outline (counter-clockwise, with holes) drawn in the plane through O
    spanned by U and V, standing from t0 to t1 along W. Any outline - it needn't be convex."""
    def P(u, v, w):
        return (O[0] + U[0] * u + V[0] * v + W[0] * w,
                O[1] + U[1] * u + V[1] * v + W[1] * w,
                O[2] + U[2] * u + V[2] * v + W[2] * w)
    if area2(outline) < 0:
        outline = outline[::-1]
    holes = [h if area2(h) < 0 else h[::-1] for h in holes]
    faces = [([P(u, v, t1) for u, v in outline], [[P(u, v, t1) for u, v in h] for h in holes]),
             ([P(u, v, t0) for u, v in reversed(outline)], [[P(u, v, t0) for u, v in reversed(h)] for h in holes])]
    for loop in [outline] + holes:
        n = len(loop)
        for i in range(n):
            (a, b), (c, d) = loop[i], loop[(i + 1) % n]
            faces.append(([P(a, b, t0), P(c, d, t0), P(c, d, t1), P(a, b, t1)], []))
    return fixed(faces)


def sloped_slab(x0, x1, y0, y1, zf, t):
    """A slab over the rectangle x0..x1, y0..y1 whose underside is the plane zf(x, y), t thick."""
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    bot = [(x, y, zf(x, y)) for x, y in pts]
    top = [(x, y, zf(x, y) + t) for x, y in pts]
    faces = [(top, []), (bot[::-1], [])]
    for i in range(4):
        j = (i + 1) % 4
        faces.append(([bot[i], bot[j], top[j], top[i]], []))
    return fixed(faces)


def hole_sides(v):
    """How many sides a pierced hole has: half the round-segments setting (at least 8)."""
    return max(8, int(round(v.get('segments', 24) / 2.0)))


def circle(cx, cy, r, n=14):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ---------------------------------------------------------------------------
# Valancing: the cut boards along the canopy's edge
# ---------------------------------------------------------------------------
VALANCES = [("dagger", "Dagger (pointed)"), ("round", "Rounded (scalloped)"), ("fleur", "Fleur (fancy)"),
            ("saw", "Saw-tooth"), ("plain", "Plain (square)")]


def board_bottom(pattern, b, h):
    """The bottom edge of one board, from its left edge to its right: [(u, v)] with v down
    from the top (negative). Plus where its hole goes, if it has one: (u, v, r) or None."""
    if pattern == 'dagger':
        return [(0.0, -0.72 * h), (b / 2, -h), (b, -0.72 * h)], (b / 2, -0.42 * h, b * 0.14)
    if pattern == 'round':
        r = b / 2
        c = -h + r
        pts = [(b / 2 - r * math.cos(math.pi * k / 10), c - r * math.sin(math.pi * k / 10)) for k in range(11)]
        return pts, (b / 2, -0.42 * h, b * 0.18)
    if pattern == 'fleur':
        return [(0.0, -0.58 * h), (0.14 * b, -0.6 * h), (0.2 * b, -0.72 * h), (0.36 * b, -0.7 * h),
                (0.5 * b, -h), (0.64 * b, -0.7 * h), (0.8 * b, -0.72 * h), (0.86 * b, -0.6 * h),
                (b, -0.58 * h)], (b / 2, -0.38 * h, b * 0.16)
    if pattern == 'saw':
        return [(0.0, -h), (b / 2, -0.8 * h), (b, -h)], None
    return [(0.0, -h), (b, -h)], None


def valance_outline(length, v):
    """The whole valance as one outline (top edge along v = 0) and its pierced holes."""
    bw = max(20.0, v['board_w'])
    h = max(50.0, v['val_h'])
    n = max(1, int(round(length / bw)))
    b = length / n
    bottom = []
    holes = []
    for k in range(n):
        pts, hole = board_bottom(v['valance'], b, h)
        for u, w in pts:
            q = (k * b + u, w)
            if not bottom or abs(bottom[-1][0] - q[0]) > 1e-6 or abs(bottom[-1][1] - q[1]) > 1e-6:
                bottom.append(q)
        if hole and v.get('val_holes', True):
            holes.append(circle(k * b + hole[0], hole[1], hole[2], hole_sides(v)))
    outline = bottom + [(length, 0.0), (0.0, 0.0)]
    return outline, holes, n


def valance_outline_raked(length, v, sl, zfun=None):
    """A valance whose top follows a slope (v = sl * u along it), for the open end of a lean-to.
    Each board hangs straight and keeps its true shape and round hole: it is just set up or down
    to the slope as a whole, so there's a small step between one board and the next."""
    bw = max(20.0, v['board_w'])
    h = max(50.0, v['val_h'])
    n = max(1, int(round(length / bw)))
    b = length / n
    bottom, holes = [], []
    for k in range(n):
        lift = sl * (k + 0.5) * b if zfun is None else zfun((k + 0.5) * b)
        pts, hole = board_bottom(v['valance'], b, h)
        for u, w in pts:
            q = (k * b + u, w + lift)
            if not bottom or abs(bottom[-1][0] - q[0]) > 1e-6 or abs(bottom[-1][1] - q[1]) > 1e-6:
                bottom.append(q)
        if hole and v.get('val_holes', True):
            holes.append(circle(k * b + hole[0], hole[1] + lift, hole[2], hole_sides(v)))
    if zfun is None:
        top = [(length, sl * length), (0.0, 0.0)]
    else:
        top = [(u, zfun(u)) for u in reversed(profile_ys(0.0, length, zfun, 2 * n))]
    outline = bottom + top
    return outline, holes, n


# ---------------------------------------------------------------------------
# Columns, posts and brackets
# ---------------------------------------------------------------------------
COL_STYLES = [("castiron", "Cast iron - plain"), ("fluted", "Cast iron - fluted"), ("octagon", "Cast iron - octagonal"),
              ("doric", "Classical (Doric)"), ("timber", "Timber post - square"),
              ("chamfer", "Timber post - chamfered"), ("brick", "Brick pier")]
BRACKET_STYLES = [("auto", "To suit the column"), ("spandrel", "Spandrel with a roundel"),
                  ("pierced", "Spandrel, three roundels"), ("solid", "Solid spandrel"),
                  ("arc", "Open arc (curved brace)"), ("knee", "Straight knee brace")]
TIMBER_STYLES = ('timber', 'chamfer')


def col_half(v):
    """Half the width of the column's shaft (where the brackets start)."""
    st = v.get('col_style', 'castiron')
    if st in TIMBER_STYLES:
        return v['post_w'] / 2.0
    if st == 'brick':
        return v.get('pier_w', 340.0) / 2.0
    return v['col_d'] / 2.0


def col_cap_half(v):
    """Half the width of the column's cap (what the beam sits on)."""
    st = v.get('col_style', 'castiron')
    if st in TIMBER_STYLES:
        return v['post_w'] / 2.0
    if st == 'brick':
        return 0.575 * v.get('pier_w', 340.0)
    if st == 'doric':
        return 0.75 * v['col_d']
    return 0.85 * v['col_d']


def _rad_from(side, lo, hi, below, above, z):
    """How far from the centre a turned outline [(r, z)] is at height z."""
    if z <= lo:
        return below
    if z >= hi:
        return above
    for (ra, za), (rb, zb) in zip(side, side[1:]):
        if za - 1e-9 <= z <= zb + 1e-9:
            return ra if zb - za < 1e-9 else ra + (rb - ra) * (z - za) / (zb - za)
    return side[-1][0]


def column_shape(z0, z1, d, style='castiron'):
    """A turned column's outline from z0 (platform) to z1 (under the beam): its turned profile
    [(radius, z above the turning's foot)], the plinth and abacus, and rad(z) - how far the
    column's surface is from its centre at height z (the square plinth and abacus measured
    across their flats). breaks: heights where the outline bends; steps: where it jumps."""
    r = d / 2.0
    H = z1 - z0
    if style == 'doric':
        pl, ab, pl_half, ab_half = 0.04 * H, 0.07 * H, 1.4 * r, 1.5 * r
    else:
        pl, ab, pl_half, ab_half = 0.07 * H, 0.035 * H, 1.25 * r, 1.7 * r
    top_turn = z1 - ab
    span = top_turn - (z0 + pl)
    if style == 'doric':
        f = lambda k: k * H                                       # noqa: E731
        prof = [(0.0, 0.0), (1.25 * r, 0.0), (1.3 * r, f(0.012)), (1.25 * r, f(0.025)), (1.05 * r, f(0.035)),
                (r, f(0.04)), (1.02 * r, f(0.3)), (0.95 * r, f(0.6)), (0.82 * r, f(0.8)), (0.9 * r, f(0.805)),
                (0.9 * r, f(0.82)), (0.82 * r, f(0.825)), (1.1 * r, f(0.85)), (1.4 * r, span - 0.002),
                (0.0, span - 0.002)]
    else:
        prof = [(0.0, 0.0), (1.12 * r, 0.0), (1.12 * r, 0.02 * H), (r, 0.05 * H), (0.88 * r, H * 0.8),
                (1.05 * r, H * 0.81), (1.05 * r, H * 0.83), (0.85 * r, H * 0.84), (1.0 * r, H * 0.88),
                (1.55 * r, span - 0.002), (0.0, span - 0.002)]
    # keep the turned part strictly between the plinth and the abacus (sunk a hair into each)
    prof = [(rr, min(zz, span)) for rr, zz in prof]
    base = z0 + pl - 0.5
    side = [(rr, base + zz) for rr, zz in prof[1:-1]]          # the outside, bottom to top
    flat = 0.924 if style == 'octagon' else 1.0                # an octagon, measured across its flats

    def rad(z):
        if z >= top_turn - 0.5:
            return ab_half
        if z <= z0 + pl:
            return pl_half
        rr = _rad_from(side, side[0][1], side[-1][1], side[0][0], side[-1][0], z)
        if style == 'fluted' and base + 0.05 * H <= z <= base + 0.8 * H:
            rr = max(rr, 0.94 * r)
        return rr * flat
    return dict(r=r, H=H, pl=pl, ab=ab, top_turn=top_turn, prof=prof, base=base, side=side, rad=rad,
                pl_half=pl_half, ab_half=ab_half, breaks=[z for _r, z in side], steps=[top_turn - 0.5, z0 + pl])


def cast_column(x, y, z0, z1, d, nseg=24, style='castiron'):
    """A turned column from z0 (platform) to z1 (under the beam): plinth, moulded base, shaft,
    necking, capital and its square abacus. Plain, fluted or octagonal cast iron, or Doric."""
    c = column_shape(z0, z1, d, style)
    r = c['r']
    H = c['H']
    out = []
    b = box(x - c['pl_half'], x + c['pl_half'], y - c['pl_half'], y + c['pl_half'], z0, z0 + c['pl'])
    if b:
        out.append(b)
    prof = c['prof']
    if style == 'fluted':
        # the turned parts round a slim core; the fluted shaft is a separate prism over it
        new = []
        for rr, zz in prof:
            new.append((rr, zz))
            if abs(zz - 0.05 * H) < 1e-9 and rr > 0:
                new.append((0.7 * r, zz + 2.0))             # step in to the core at the shaft's foot
                new.append((0.7 * r, 0.8 * H - 2.0))        # and out again under the necking
        prof = new
    if style == 'octagon':
        out.append(lathe(prof, x, y, c['base'], 8, math.pi / 8.0))
    else:
        out.append(lathe(prof, x, y, c['base'], max(8, int(nseg))))
    if style == 'fluted':
        nfl = 12
        m = 4
        rs = 0.94 * r
        pts = []
        for k in range(nfl * m):
            a = 2 * math.pi * k / (nfl * m)
            fpos = (k % m) / float(m)
            rr = rs * (1.0 - 0.09 * math.sin(math.pi * fpos))   # a shallow scoop in each flute
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        zb, ztp = c['base'] + 0.05 * H, c['base'] + 0.8 * H
        out.append(plate(pts, [], (0.0, 0.0, 0.0), (1, 0, 0), (0, 1, 0), (0, 0, 1), zb, ztp))
    a = box(x - c['ab_half'], x + c['ab_half'], y - c['ab_half'], y + c['ab_half'], c['top_turn'] - 0.5, z1)
    if a:
        out.append(a)
    return out, c


def square_column(x, y, z0, z1, v, style):
    """A square timber post (plain or with chamfered corners and stops), or a brick pier with its
    plinth and oversailing cap. Returns (solids, shape)."""
    H = z1 - z0
    out = []
    if style == 'brick':
        pw = max(100.0, v.get('pier_w', 340.0))
        h = pw / 2.0
        bands = [(z0, z0 + 0.08 * H, 1.12 * h), (z0 + 0.08 * H - 0.5, z1 - 0.07 * H + 0.5, h),
                 (z1 - 0.07 * H, z1 - 0.03 * H + 0.5, 1.08 * h), (z1 - 0.03 * H, z1, 1.15 * h)]
        for za, zb, hh in bands:
            bx = box(x - hh, x + hh, y - hh, y + hh, za, zb)
            if bx:
                out.append(bx)

        def rad(z):
            for za, zb, hh in reversed(bands):
                if za - 1e-9 <= z <= zb + 1e-9:
                    return hh
            return h
        return out, dict(r=h, rad=rad, breaks=[], steps=[z1 - 0.07 * H, z1 - 0.03 * H, z0 + 0.08 * H])
    w = v['post_w']
    h = w / 2.0
    if style == 'chamfer':
        # square at the foot and head, the corners chamfered off between
        c = 0.2 * w
        za, zb = z0 + 0.12 * H, z1 - 0.1 * H
        for lo, hi in ((z0, za + 0.5), (zb - 0.5, z1)):
            bx = box(x - h, x + h, y - h, y + h, lo, hi)
            if bx:
                out.append(bx)
        oct_ = [(x - h + c, y - h), (x + h - c, y - h), (x + h, y - h + c), (x + h, y + h - c), (x + h - c, y + h),
                (x - h + c, y + h), (x - h, y + h - c), (x - h, y - h + c)]
        out.append(box_solid(oct_, za, zb))
    else:
        bx = box(x - h, x + h, y - h, y + h, z0, z1)
        if bx:
            out.append(bx)
    return out, dict(r=h, rad=lambda z: h, breaks=[], steps=[])


def spandrel(cx, cy, col, zt, S, dirx, diry, t, nseg=24, sl=0.0, kind='spandrel'):
    """A bracket growing out of a column (col: its shape) into the corner under the beam
    (underside zt): its inner edge follows the column's outline - shaft, necking, capital and cap -
    its top runs along the beam, and a concave curve sweeps from the beam down to the shaft.
    kind: 'spandrel' (a pierced roundel), 'pierced' (three roundels), 'solid', or 'arc' (just a
    curved band, open in the middle - a curved brace). S is how far it reaches out from the
    shaft, t how thick it is; it reaches out along (dirx, diry)."""
    n = max(6, int(round(nseg / 2.0)))
    r = col['r']
    w = 0.05 * S                                   # the tips are left this wide (no knife edges)
    R = S - w
    # (u out from the column's centre, v down from the beam) - the curve, beam end to shaft end
    arc = [(r + S - R * math.sin(math.pi / 2 * k / n), -S + R * math.cos(math.pi / 2 * k / n)) for k in range(n + 1)]
    lo_z, hi_z = zt - S, zt
    zs = sorted({lo_z, hi_z} | {z for z in col['breaks'] if lo_z < z < hi_z} |
                {lo_z + (hi_z - lo_z) * k / 10.0 for k in range(1, 10)} |
                {z for z in col['steps'] if lo_z < z < hi_z})
    steps = set(z for z in col['steps'] if lo_z < z < hi_z)
    rad = col['rad']
    if kind == 'arc':
        band = max(0.12 * S, min(0.2 * S, t * 2.5))
        outer = [(r + S - (R + band) * math.sin(math.pi / 2 * k / n), -S + (R + band) * math.cos(math.pi / 2 * k / n))
                 for k in range(n + 1)]
        poly = arc + list(reversed(outer))
        poly = clip_half(poly, 0, -1, 0.0)                          # nothing above the beam
        umin = max(rad(z) for z in zs if z <= lo_z + band + w + 1e-6)
        poly = clip_half(poly, 1, 0, -umin) if len(poly) >= 3 else poly
        outline = clean(poly) if poly and len(poly) >= 3 else None
        if not outline:
            return None
        holes, hc = [], (r, 0.0)
    else:
        inner = []
        for z in zs:
            if z in steps:
                inner.append((rad(z - 1e-3), z - zt))
                inner.append((rad(z + 1e-3), z - zt))
            else:
                inner.append((rad(z), z - zt))
        outline = [(inner[-1][0], 0.0), (r + S, 0.0)] + arc + list(inner[:-1])
        outline = clean(outline) or []
        # every point of the curve must stay outside the column
        if not outline or any(u <= rad(zt + v) for u, v in arc[1:-1]):
            return None

        # roundels: in the roomiest spots of the bracket (found by trying a grid of spots), a
        # little under half as big as the room there, so a solid ring is left round each
        def seg_d(p, a_, b_):
            dx, dy = b_[0] - a_[0], b_[1] - a_[1]
            L2 = dx * dx + dy * dy
            t_ = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - a_[0]) * dx + (p[1] - a_[1]) * dy) / L2))
            return math.hypot(p[0] - a_[0] - dx * t_, p[1] - a_[1] - dy * t_)

        def inside(p):
            c = False
            for k in range(len(outline)):
                (x1, y1), (x2, y2) = outline[k], outline[(k + 1) % len(outline)]
                if (y1 > p[1]) != (y2 > p[1]) and p[0] < x1 + (p[1] - y1) * (x2 - x1) / (y2 - y1):
                    c = not c
            return c
        spots = []
        us = [q[0] for q in outline]
        for gi in range(1, 28):
            for gj in range(1, 28):
                p = (min(us) + (max(us) - min(us)) * gi / 28.0, -S * gj / 28.0)
                if inside(p):
                    spots.append((min(seg_d(p, outline[k], outline[(k + 1) % len(outline)])
                                       for k in range(len(outline))), p))
        spots.sort(key=lambda e: -e[0])
        holes, hc, chosen = [], (r, 0.0), []
        want = {'spandrel': 1, 'pierced': 3}.get(kind, 0)
        for dmin, p in spots:
            if len(chosen) >= want:
                break
            hr = dmin * 0.45
            if hr < 0.03 * S:
                break
            if any(math.hypot(p[0] - q[0], p[1] - q[1]) < hr + qr + 0.04 * S for q, qr in chosen):
                continue
            chosen.append((p, hr))
        for p, hr in chosen:
            holes.append(circle(p[0], p[1], hr, max(8, int(round(nseg / 2.0)))))
        if chosen:
            hc = chosen[0][0]
        centres = [p for p, _hr in chosen]
    # a sloping beam: every point goes up (or down) with the beam above it (the holes as a whole)
    outline = [(u, v + sl * (u - r)) for u, v in outline]
    if kind != 'arc':
        holes = [[(u, v + sl * (c_[0] - r)) for u, v in h] for h, c_ in zip(holes, centres)]
    O = (cx, cy, zt)
    U = (dirx, diry, 0.0)
    V = (0.0, 0.0, 1.0)
    W = (-diry, dirx, 0.0)
    return plate(outline, holes, O, U, V, W, -t / 2, t / 2)


def knee_brace(cx, cy, cw, zt, S, dirx, diry, bw, t, sl=0.0):
    """A straight knee brace from the post (its face cw out from the centre) up to the beam
    (underside zt, sloping sl per mm along the brace's reach)."""
    a = S
    # a parallelogram strut: foot on the post, head under the beam
    pts = [(0.0, -a), (0.0, -a + bw * 1.414), (a - bw * 1.414, 0.0), (a, 0.0)]
    pts = [(u, v + sl * u) for u, v in pts]
    O = (cx + dirx * cw, cy + diry * cw, zt)
    U = (dirx, diry, 0.0)
    V = (0.0, 0.0, 1.0)
    W = (-diry, dirx, 0.0)
    return plate(pts, [], O, U, V, W, -t / 2, t / 2)


def column_set(v, x, y, z0, zt, along_dirs, out):
    """A column (or post, or pier) at (x, y) from the platform z0 up to the beam underside zt,
    with its brackets reaching out along each (dx, dy, slope) in along_dirs - the slope being how
    much the beam over that bracket rises per mm. Everything comes right up to the beam."""
    style = v.get('col_style', 'castiron')
    nseg = v.get('segments', 24)
    if style in TIMBER_STYLES or style == 'brick':
        sols, col = square_column(x, y, z0, zt, v, style)
    else:
        sols, col = cast_column(x, y, z0, zt, v['col_d'], nseg, style)
    out['Columns'].append(sols)
    if not v.get('brackets', True):
        return
    kind = v.get('bracket_style', 'auto')
    if kind == 'auto':
        kind = 'knee' if style in TIMBER_STYLES else 'spandrel'
    t = max(5.0, v.get('bracket_t', 40.0))
    for dx, dy, sl in along_dirs:
        if kind == 'knee':
            bw = max(30.0, 0.6 * (v['post_w'] if style in TIMBER_STYLES else 2 * col['r']))
            b = knee_brace(x, y, col['r'], zt, v['bracket'], dx, dy, bw, max(t, bw if style in TIMBER_STYLES else t), sl)
        else:
            b = spandrel(x, y, col, zt, v['bracket'], dx, dy, t, nseg, sl, kind)
        if b:
            out['Brackets'].append(b)


CURVE_GRID = [0.0]                 # set while a curved (bell-cast) lean-to is built


def profile_ys(y0, y1, zfun, n=12):
    """y positions along y0..y1 to follow zfun(y) by: just the ends where it's straight, more
    where it curves (a bell-cast roof), and the ridge at y = 0 if there is one between."""
    mid = zfun((y0 + y1) / 2.0)
    lin = (zfun(y0) + zfun(y1)) / 2.0
    if abs(mid - lin) > 0.05:
        if CURVE_GRID[0]:
            # the same points everywhere along the curve, so a beam's top and the roof's underside
            # are made of the same straight bits and meet exactly
            st = CURVE_GRID[0]
            k0, k1 = int(math.floor(y0 / st)) + 1, int(math.ceil(y1 / st)) - 1
            ys = [y0] + [k * st for k in range(k0, k1 + 1) if y0 + 1e-6 < k * st < y1 - 1e-6] + [y1]
        else:
            ys = [y0 + (y1 - y0) * k / float(n) for k in range(n + 1)]
    else:
        ys = [y0, y1]
    if y0 < 0.0 < y1 and 0.0 not in ys:
        ys = sorted(ys + [0.0])
    return ys


def beam_x(x0, x1, y0, y1, zbot, ztop):
    """A beam running along x from x0 to x1, between y0 and y1: flat underneath at zbot, its top
    cut to fit what's on it - ztop(x, y), the roof's underside - so they meet with no gap. A roof
    with a ridge (or a butterfly valley) at y = 0 over the beam gives its top the same ridge."""
    ys = profile_ys(y0, y1, lambda y: ztop(0.0, y), 6)
    sec = [(y0, zbot), (y1, zbot)] + [(y, ztop(0.0, y)) for y in reversed(ys)]
    sec = clean(sec)
    if not sec:
        return None
    return plate(sec, [], (x0, 0.0, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.0, x1 - x0)


def x_runs(x0, x1, cuts):
    """The pieces of a run from x0 to x1 between the cross members at cuts [(a, b)]: so a beam
    along the canopy stops at each one and butts up to it, rather than running through it."""
    out, x = [], x0
    for a, b in sorted((max(x0, a), min(x1, b)) for a, b in cuts if b > x0 and a < x1):
        if a - x > 1.0:
            out.append((x, a))
        x = max(x, b)
    if x1 - x > 1.0:
        out.append((x, x1))
    return out


def beams_x(runs, y0, y1, zbot, ztop):
    return [beam_x(a, b, y0, y1, zbot, ztop) for a, b in runs]


def ridge_cap(c, w, roof_top, length, along='x', h=None):
    """A capping piece sitting on a ridge at c (y = c running along x, or x = c running along y),
    its underside shaped to the two roof slopes so it sits on them with no gap, w each side."""
    zr = roof_top(c)
    top = zr + (h if h is not None else 0.6 * w)
    sec = [(c - w, roof_top(c - w)), (c, zr), (c + w, roof_top(c + w)), (c + w, top), (c - w, top)]
    sec = clean(sec)
    if not sec:
        return None
    if along == 'x':
        return plate(sec, [], (0.0, 0.0, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.0, length)
    return plate(sec, [], (0.0, 0.0, 0.0), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.0, length)


def cross_beam(x, bw, y0, y1, zf, depth):
    """A beam across the canopy (along y) at x, bw wide, depth deep, its top following the roof's
    underside, so they meet with no gap."""
    y0, y1 = min(y0, y1), max(y0, y1)
    ys = profile_ys(y0, y1, lambda y: zf(x, y))
    sec = [(y, zf(x, y) - depth) for y in ys] + [(y, zf(x, y)) for y in reversed(ys)]
    sec = clean(sec)
    if not sec:
        return None
    return plate(sec, [], (x - bw / 2, 0.0, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.0, bw)


def flashing_section(zr, v):
    """The cross-section of a wall flashing, as (y, z): an L of lead, its upstand against the wall
    (at y = 0) and its apron lying down the roof, whose top is zr(y). Lying right on the roof."""
    ft = max(1.0, v.get('flash_t', 32.0))
    up = max(ft * 2, v.get('flash_up', 150.0))
    cw = max(ft * 2, v.get('flash_cover', 150.0))
    g = 0.0

    def a(y):
        return zr(y) + g
    top = a(0.0) + up
    return [(0.0, a(0.0)), (cw, a(cw)), (cw, a(cw) + ft), (ft, a(ft) + ft), (ft, top), (0.0, top)]


def wall_flashing(L, zf, t, v):
    """The lead flashing where a lean-to roof meets the wall, L long."""
    sec = flashing_section(lambda y: zf(0.0, y) + t, v)
    return plate(sec, [], (0.0, 0.0, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.0, L)


# ---------------------------------------------------------------------------
# Roofs
# ---------------------------------------------------------------------------
def roof_mono(x0, x1, y0, y1, zf, v, out, bars_along='y'):
    """A roof slab over x0..x1, y0..y1 with underside zf(x, y): plain, or glazed (glazing bars
    running down the slope, with glass between)."""
    t = max(5.0, v['roof_t'])
    if v['roof'] == 'glazed':
        bw = max(10.0, v['bar_w'])
        sp = max(bw * 3, v['bar_sp'])
        gt = max(2.0, min(t * 0.3, 12.0))
        if bars_along == 'y':
            L = x1 - x0
            n = max(1, int(round(L / sp)))
            step = L / n
            xs = [x0 + step * k for k in range(n + 1)]
            for k, xb in enumerate(xs):
                a, b = max(x0, xb - bw / 2), min(x1, xb + bw / 2)
                s = sloped_slab(a, b, y0, y1, zf, t)
                if s:
                    out['Roof'].append(s)
                if k < n:
                    ga, gb = xb + bw / 2, xs[k + 1] - bw / 2
                    if gb > ga:
                        out['Glass'].append(sloped_slab(ga, gb, y0, y1, lambda x, y: zf(x, y) + t * 0.5, gt))
        else:
            L = y1 - y0
            n = max(1, int(round(L / sp)))
            step = L / n
            ys = [y0 + step * k for k in range(n + 1)]
            for k, yb in enumerate(ys):
                a, b = max(y0, yb - bw / 2), min(y1, yb + bw / 2)
                s = sloped_slab(x0, x1, a, b, zf, t)
                if s:
                    out['Roof'].append(s)
                if k < n:
                    ga, gb = yb + bw / 2, ys[k + 1] - bw / 2
                    if gb > ga:
                        out['Glass'].append(sloped_slab(x0, x1, ga, gb, lambda x, y: zf(x, y) + t * 0.5, gt))
    else:
        s = sloped_slab(x0, x1, y0, y1, zf, t)
        if s:
            out['Roof'].append(s)
        if v['roof'] == 'lead':
            # lead sheet with wood-cored rolls running down the slope, a bay apart
            rr = max(5.0, v.get('roll_d', 50.0)) / 2.0
            sp = max(4 * rr, v.get('roll_sp', 600.0))
            a0, a1 = (x0, x1) if bars_along == 'y' else (y0, y1)
            n = int(round((a1 - a0) / sp))
            for k in range(1, max(1, n)):
                c = a0 + (a1 - a0) * k / n
                s0, s1 = (y0, y1) if bars_along == 'y' else (x0, x1)
                # the rolls stop short of a flashing's apron or a ridge capping
                s0 += v.get('_roll_from', 0.0) + v.get('_trim0', 0.0)
                s1 -= v.get('_trim1', 0.0)
                if s1 - s0 < 4 * rr:
                    continue
                r_ = lead_roll(c, (s0, s1), bars_along, zf, t, rr,
                               v.get('segments', 24))
                if r_:
                    out['Roof'].append(r_)


def roof_swept(x0, x1, D, zf, v, out):
    """A lean-to roof that sweeps (bell-cast) from the wall (y = 0) to the front (y = D): the
    roof (or each glazing bar and pane) is one piece whose section follows the curve."""
    t = max(5.0, v['roof_t'])
    ys = profile_ys(0.0, D, lambda y: zf(0.0, y), max(12, int(v.get('segments', 24))))

    def piece(a, b, z0, th):
        sec = [(y, zf(0.0, y) + z0) for y in ys] + [(y, zf(0.0, y) + z0 + th) for y in reversed(ys)]
        return plate(clean(sec), [], (a, 0.0, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0), 0.0, b - a)
    if v['roof'] == 'glazed':
        bw = max(10.0, v['bar_w'])
        sp = max(bw * 3, v['bar_sp'])
        gt = max(2.0, min(t * 0.3, 12.0))
        n = max(1, int(round((x1 - x0) / sp)))
        xs_ = [x0 + (x1 - x0) * k / n for k in range(n + 1)]
        for k, xb in enumerate(xs_):
            out['Roof'].append(piece(max(x0, xb - bw / 2), min(x1, xb + bw / 2), 0.0, t))
            if k < n and xs_[k + 1] - bw / 2 > xb + bw / 2:
                out['Glass'].append(piece(xb + bw / 2, xs_[k + 1] - bw / 2, t * 0.5, gt))
        return
    out['Roof'].append(piece(x0, x1, 0.0, t))
    if v['roof'] == 'lead':
        rr = max(5.0, v.get('roll_d', 50.0)) / 2.0
        sp = max(4 * rr, v.get('roll_sp', 600.0))
        n = int(round((x1 - x0) / sp))
        y_from = v.get('_roll_from', 0.0)
        path_ys = [y for y in ys if y >= y_from - 1e-9]
        if y_from > 0 and (not path_ys or path_ys[0] > y_from):
            path_ys = [y_from] + path_ys
        if len(path_ys) < 2:
            return
        for k in range(1, max(1, n)):
            c = x0 + (x1 - x0) * k / n
            path = [(c, y, zf(0.0, y) + t) for y in path_ys]

            def outward(i, path_ys=path_ys):
                a, b = path_ys[max(0, i - 1)], path_ys[min(len(path_ys) - 1, i + 1)]
                dz = (zf(0.0, b) - zf(0.0, a)) / ((b - a) or 1.0)
                return v_norm((0.0, -dz, 1.0))
            out['Roof'].append(swept_roll(path, outward, rr, v.get('segments', 24)))


def lead_roll(c, span, along, zf, t, rr, nseg=24):
    """A lead roll running down the slope (along y at x = c, or along x at y = c) over the
    span: a round-topped roll rr across its half-width, standing on the lead (sunk 0.5 mm into
    it, so they join), following the roof's slope."""
    n = max(4, int(round(nseg / 4.0)))
    sec = [(-rr, 0.0)] + [(-rr * math.cos(math.pi * k / n), 0.6 * rr + rr * math.sin(math.pi * k / n))
                           for k in range(n + 1)] + [(rr, 0.0)]
    sec = [(u, w) for i_, (u, w) in enumerate(sec) if i_ == 0 or (u, w) != sec[i_ - 1]]

    def P(u, w, s_):
        if along == 'y':
            x, y = c + u, s_
        else:
            x, y = s_, c + u
        return (x, y, zf(x, y) + t + w)
    a, b = span
    m = len(sec)
    faces = [([P(u, w, a) for u, w in sec], []), ([P(u, w, b) for u, w in reversed(sec)], [])]
    for i_ in range(m):
        (u1, w1), (u2, w2) = sec[i_], sec[(i_ + 1) % m]
        faces.append(([P(u2, w2, a), P(u1, w1, a), P(u1, w1, b), P(u2, w2, b)], []))
    return fixed(faces)


# ---------------------------------------------------------------------------
# The canopies
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# A bell-cast roof: a hipped roof whose four faces sweep out flat at the eaves and rise steep
# to a flat top (a kiosk, bay window, porch or cupola roof), lead-covered with rolls
# ---------------------------------------------------------------------------
def bell_rings(W, D, Wt, Dt, H, sweep, n):
    """The roof as a stack of level rectangles: [(half width, half depth, height)] from the eaves
    (t = 0) to the top (t = 1). sweep 0 = straight hips; more sweeps the eaves out flatter."""
    k = 1.0 + 2.5 * max(0.0, min(1.0, sweep))
    out = []
    for i in range(n + 1):
        t = i / float(n)
        # the height rises slowly at the eaves and fast at the top; the inset goes evenly
        out.append((W / 2.0 - (W - Wt) / 2.0 * t, D / 2.0 - (D - Dt) / 2.0 * t, H * (t ** k)))
    return out


def ring_solid(rings, cx, cy, z0):
    """A closed solid through a stack of level rectangles [(hx, hy, z)], bottom to top."""
    def R(hx, hy, z):
        return [(cx - hx, cy - hy, z0 + z), (cx + hx, cy - hy, z0 + z), (cx + hx, cy + hy, z0 + z),
                (cx - hx, cy + hy, z0 + z)]
    faces = [(list(reversed(R(*rings[0]))), []), (R(*rings[-1]), [])]
    for a, b in zip(rings, rings[1:]):
        ra, rb = R(*a), R(*b)
        for i in range(4):
            j = (i + 1) % 4
            faces.append(([ra[i], ra[j], rb[j], rb[i]], []))
    return fixed(faces)


def swept_roll(path, outward, rr, nseg=24):
    """A round-topped roll (rr across its half-width) swept along path, a list of points on
    the roof, standing out along outward(i) (the roof's outward direction there). Sunk 0.5 mm
    into the roof so they join. Made of triangles (the path curves)."""
    n = max(4, int(round(nseg / 4.0)))
    prof = [(-rr, 0.0)] + [(-rr * math.cos(math.pi * k / n), 0.6 * rr + rr * math.sin(math.pi * k / n))
                            for k in range(n + 1)] + [(rr, 0.0)]
    prof = [q for i, q in enumerate(prof) if i == 0 or q != prof[i - 1]]
    secs = []
    m = len(path)
    for i, P in enumerate(path):
        T = v_norm(v_sub(path[min(m - 1, i + 1)], path[max(0, i - 1)]))
        O = outward(i)
        E = v_norm(v_cross(T, O))
        N = v_norm(v_cross(E, T))
        if v_dot(N, O) < 0:
            N = v_mul(N, -1.0)
        secs.append([v_add(P, v_add(v_mul(E, u), v_mul(N, w))) for u, w in prof])
    faces = [(list(secs[0]), []), (list(reversed(secs[-1])), [])]
    q = len(prof)
    for a, b in zip(secs, secs[1:]):
        for j in range(q):
            k = (j + 1) % q
            faces.append(([a[k], a[j], b[j]], []))
            faces.append(([a[k], b[j], b[k]], []))
    return fixed(faces)


def build_bell(v, cx, cy, out):
    """A bell-cast roof centred on (cx, cy), its eaves W x D. On the platform (z = 0): either
    standing on four columns at the corners (eaves at the centre height), or sitting straight on
    what's under it. Returns info."""
    W = max(500.0, v['bell_w'])
    D = max(500.0, v['bell_d'])
    H = max(100.0, v['bell_h'])
    Wt = max(50.0, min(W * 0.9, v['bell_tw']))
    Dt = max(50.0, min(D * 0.9, v['bell_td']))
    t = max(5.0, v['roof_t'])
    nseg = int(v.get('segments', 24))
    n = max(8, nseg)
    fh = max(0.0, v['bell_fascia'])
    on_cols = bool(v.get('bell_cols'))
    # where the eaves are: on columns, at the centre height; otherwise straight on the face
    z_e = (v['h_centre'] if on_cols else 0.0) + fh + t
    rings = [(W / 2.0, D / 2.0, -t)] + bell_rings(W, D, Wt, Dt, H, v['bell_sweep'] / 100.0, n)
    out['Roof'].append(ring_solid(rings, cx, cy, z_e))
    # the cap on the flat top
    ch = max(0.0, v['bell_cap'])
    if ch > 0:
        lip = min(Wt, Dt) * 0.08
        out['Roof'].append(box(cx - Wt / 2 - lip, cx + Wt / 2 + lip, cy - Dt / 2 - lip, cy + Dt / 2 + lip,
                               z_e + H, z_e + H + ch))
    rolls = 0
    if v['roof'] == 'lead':
        rr = max(5.0, v.get('roll_d', 50.0)) / 2.0
        sp = max(4 * rr, v.get('roll_sp', 600.0))
        rg = rings[1:]

        def pt(side, f, r_):
            hx, hy, z = r_
            if side == 0:
                return (cx + f * hx, cy - hy, z_e + z)
            if side == 1:
                return (cx + hx, cy + f * hy, z_e + z)
            if side == 2:
                return (cx - f * hx, cy + hy, z_e + z)
            return (cx - hx, cy - f * hy, z_e + z)
        normals = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        for side in range(4):
            length = W if side % 2 == 0 else D
            nr = int(round(length / sp))
            nx_, ny_ = normals[side]

            def face_out(i, side=side, nx_=nx_, ny_=ny_):
                # square to the roof face there: outward and up by the slope
                a, b = rg[max(0, i - 1)], rg[min(len(rg) - 1, i + 1)]
                dh = (abs(a[0] - b[0]) if side % 2 else abs(a[1] - b[1])) or 1e-9
                dz = abs(b[2] - a[2])
                return v_norm((nx_ * dz, ny_ * dz, dh))
            for j in range(1, max(1, nr)):
                f = -1.0 + 2.0 * j / nr
                path = [pt(side, f, r_) for r_ in rg]
                out['Roof'].append(swept_roll(path, face_out, rr, nseg))
                rolls += 1
        # and one up each hip
        for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
            path = [(cx + sx * r_[0], cy + sy * r_[1], z_e + r_[2]) for r_ in rg]

            def hip_out(i, sx=sx, sy=sy):
                a, b = rg[max(0, i - 1)], rg[min(len(rg) - 1, i + 1)]
                dh = math.hypot(a[0] - b[0], a[1] - b[1]) or 1e-9
                dz = abs(b[2] - a[2])
                return v_norm((sx * 0.7071 * dz, sy * 0.7071 * dz, dh))
            out['Roof'].append(swept_roll(path, hip_out, rr * 1.15, nseg))
            rolls += 1
    # the fascia (and a moulded step below it) round the eaves
    over = max(0.0, v['bell_over'])
    fo_w, fo_d = W - 2 * over, D - 2 * over
    ft_ = max(30.0, v.get('beam_w', 120.0))
    if fh > 0 and fo_w > 2 * ft_ and fo_d > 2 * ft_:
        def ring(hw, hd, th, z0_, z1_):
            outl = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx + hw, cy + hd), (cx - hw, cy + hd)]
            hole = [(cx - hw + th, cy - hd + th), (cx - hw + th, cy + hd - th), (cx + hw - th, cy + hd - th),
                    (cx + hw - th, cy - hd + th)]
            return plate(outl, [hole], (0.0, 0.0, z0_), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.0, z1_ - z0_)
        zf0 = z_e - t - fh
        out['Beams'].append(ring(fo_w / 2, fo_d / 2, ft_, zf0 + fh * 0.35, z_e - t))
        out['Beams'].append(ring(fo_w / 2 - ft_ * 0.25, fo_d / 2 - ft_ * 0.25, ft_ * 0.75, zf0, zf0 + fh * 0.35))
    # valancing round the eaves, if wanted
    boards = 0
    if v.get('bell_val'):
        vt = max(5.0, v['val_t'])
        ztop = z_e - t
        for (x0, y0, U, Wd, L_) in (((cx - W / 2 - vt), cy - D / 2, (1, 0, 0), (0, -1, 0), W + 2 * vt),
                                    ((cx + W / 2 + vt), cy + D / 2, (-1, 0, 0), (0, 1, 0), W + 2 * vt),
                                    (cx + W / 2, cy - D / 2, (0, 1, 0), (1, 0, 0), D),
                                    (cx - W / 2, cy + D / 2, (0, -1, 0), (-1, 0, 0), D)):
            o2, h2, nb = valance_outline(L_, v)
            out['Valance'].append(plate(o2, h2, (x0, y0, ztop), U, (0, 0, 1), Wd, 0.0, vt))
            boards += nb
    # on columns: one at each corner, under the fascia, with brackets along its sides
    ncol = 0
    if on_cols:
        zt = z_e - t - fh                              # the fascia's underside
        c_in = ft_ / 2.0
        hx, hy = fo_w / 2 - c_in, fo_d / 2 - c_in
        per = max(2, int(v.get('bell_ncol', 2)))       # columns along each side, corners included
        spots = set()
        for k in range(per):
            f = -1.0 + 2.0 * k / (per - 1)
            for p_ in ((f * hx, -hy), (f * hx, hy), (-hx, f * hy), (hx, f * hy)):
                spots.add((round(p_[0], 6), round(p_[1], 6)))
        reach_ = max(0.0, v['bracket']) + col_half(v)
        for px, py in sorted(spots):
            dirs = []
            corner = abs(abs(px) - hx) < 1e-6 and abs(abs(py) - hy) < 1e-6
            on_x = abs(abs(py) - hy) < 1e-6           # on a front or back side: brackets along x
            on_y = abs(abs(px) - hx) < 1e-6
            if corner:
                dirs = [(-1 if px > 0 else 1, 0, 0.0), (0, -1 if py > 0 else 1, 0.0)]
            elif on_x:
                dirs = [(1, 0, 0.0), (-1, 0, 0.0)]
            elif on_y:
                dirs = [(0, 1, 0.0), (0, -1, 0.0)]
            step_x = (2 * hx / (per - 1)) if per > 1 else 2 * hx
            step_y = (2 * hy / (per - 1)) if per > 1 else 2 * hy
            # no bracket reaching past the next column
            dirs = [d for d in dirs if (abs(d[0]) and step_x >= 2 * reach_) or (abs(d[1]) and step_y >= 2 * reach_)
                    or corner]
            column_set(v, cx + px, cy + py, 0.0, zt, dirs, out)
            ncol += 1
    return dict(columns=ncol, boards=boards, depth=D, rolls=rolls, width=W)


KINDS = [("lean", "Lean-to (off a wall)"), ("island", "Island / umbrella"), ("ridge", "Ridge and furrow"),
         ("bell", "Bell-cast roof (kiosk, bay, porch)")]


def build_canopy(L, v):
    """Every part of a canopy L long (local mm). Returns ({group: [item]}, info), an item being a list of solids."""
    out = {'Columns': [], 'Brackets': [], 'Beams': [], 'Roof': [], 'Glass': [], 'Valance': [], 'Flashing': []}
    slopes = []                     # where each roof slope starts in Roof/Glass (a piece per slope)

    def slope():
        slopes.append((len(out['Roof']), len(out['Glass'])))
    kind = v['kind']
    t = max(5.0, v['roof_t'])
    bd = max(50.0, v['beam_d'])
    bwid = max(30.0, v['beam_w'])
    vt = max(5.0, v['val_t'])
    vh = max(50.0, v['val_h'])
    bay = max(500.0, v['bay'])
    end_in = max(0.0, v['end_in'])
    n_b = max(1, int(math.ceil((L - 2 * end_in) / bay - 1e-9)))
    xs = [end_in + (L - 2 * end_in) * k / n_b for k in range(n_b + 1)]
    boards = 0
    # a bracket isn't put where it would stick out past the end of the canopy
    reach = max(0.0, v['bracket']) + col_half(v)
    if kind in ('lean', 'ridge'):
        D = max(500.0, v['depth'])
        Hf, Hb = v['h_front'], max(v['h_front'], v['h_back'])
        if kind == 'ridge':
            Hb = Hf

        sweep = max(0.0, min(1.0, v.get('lean_sweep', 0.0) / 100.0)) if kind == 'lean' else 0.0
        kq = 1.0 + 2.5 * sweep
        CURVE_GRID[0] = D / max(12, int(v.get('segments', 24))) if sweep > 0 else 0.0

        def zf(x, y):                                  # the roof's underside
            if sweep <= 0.0:
                return Hb + (Hf - Hb) * y / D
            # bell-cast: steep off the wall, sweeping out flat at the front
            u = max(0.0, min(1.0, y / D))
            return Hb + (Hf - Hb) * (1.0 - (1.0 - u) ** kq)
        yc = D - max(0.0, v['col_set'])
        zt = zf(0, yc) - bd                            # the beam's underside over the columns
        level = abs(Hf - Hb) < 1e-6                    # a flat roof (ridge and furrow)
        # where the members across the canopy are (the rafters or cross beams at the columns, and
        # the valley beams of a ridge and furrow roof): the beams along it butt up to them
        cuts = [(x - bwid / 2, x + bwid / 2) for x in xs]
        if kind == 'ridge':
            rw_ = L / max(1, int(round(L / max(500.0, v['rf_w']))))
            valleys = [rw_ * k for k in range(int(round(L / rw_)) + 1)]
            cuts += [(x - bwid / 2, x + bwid / 2) for x in valleys]
        runs = x_runs(0.0, L, cuts)
        # the beam along the columns, a fascia along the front, a plate on the wall - in lengths
        # between the cross members, their tops cut to the roof
        out['Beams'] += beams_x(runs, yc - bwid / 2, yc + bwid / 2, zt, zf)
        out['Beams'] += beams_x(runs, D - bwid, D, zf(0, D) - bd * 0.6, zf)
        out['Beams'] += beams_x(runs, 0.0, bwid * 0.8, zf(0, 0) - bd * 0.6, zf)
        for x in xs:
            dirs = [(1, 0, 0.0), (-1, 0, 0.0)]
            if level:
                # a cross beam at each column, from the wall to the front (unless a valley beam
                # is already there)
                if kind != 'ridge' or min(abs(x - x_) for x_ in valleys) >= bwid:
                    out['Beams'].append(cross_beam(x, bwid, 0.0, D, zf, bd))
                if D - yc >= reach:
                    dirs.append((0, 1, 0.0))
                if yc >= reach + 0.5:
                    dirs.append((0, -1, 0.0))
            else:
                # a sloping roof is framed: a rafter under it from the wall to the front, and a
                # level tie beam from the top of the column straight back to the wall, at right
                # angles to it. The brackets go only under the level beams.
                rd = 0.45 * bd
                out['Beams'].append(cross_beam(x, bwid, 0.0, D, zf, rd))
                tie_top = zf(0, yc + bwid / 2) - rd     # meets the rafter's underside at the column
                out['Beams'].append(box(x - bwid / 2, x + bwid / 2, 0.0, yc + bwid / 2, zt, tie_top))
                # an upright against the wall, from the tie up to the rafter, closing the triangle
                # (the frame stands like an A against the wall)
                y0_, y1_ = 0.0, bwid
                if min(zf(0, y0_), zf(0, y1_)) - rd - tie_top > 0.3 * bwid:
                    # standing on the tie, its top cut to the rafter's slope
                    out['Beams'].append(beam_x(x - bwid / 2, x + bwid / 2, y0_, y1_, tie_top,
                                               lambda x_, y_: zf(x_, y_) - rd))
                if yc >= reach + 0.5:
                    dirs.append((0, -1, 0.0))          # back to the wall, under the tie
            dirs = [d for d in dirs if not (d[0] == -1 and x - reach < -1.0) and not (d[0] == 1 and x + reach > L + 1.0)]
            column_set(v, x, yc, 0.0, zt, dirs, out)
        if kind == 'lean':
            # with a flashing, the lead rolls stop where its apron starts
            v = dict(v, _roll_from=(max(1.0, v.get('flash_cover', 150.0)) if v.get('flash') else 0.0))
            if sweep > 0.0:
                roof_swept(0.0, L, D, zf, v, out)
            else:
                roof_mono(0.0, L, 0.0, D, zf, v, out, 'y')
            z_front_top = zf(0, D) + t
            if v.get('flash'):
                out['Flashing'].append(wall_flashing(L, zf, t, v))
        else:
            # ridge and furrow: glazed ridges running out from the wall, gable ends at the front
            rw = max(500.0, v['rf_w'])
            n_r = max(1, int(round(L / rw)))
            rw = L / n_r
            rise = rw / 2 * math.tan(math.radians(max(5.0, min(60.0, v['rf_pitch']))))
            for k in range(n_r):
                xa, xm, xb = rw * k, rw * (k + 0.5), rw * (k + 1)

                def zl(x, y, xa=xa, xm=xm):
                    return Hf + rise * (x - xa) / (xm - xa)

                def zr(x, y, xm=xm, xb=xb):
                    return Hf + rise * (xb - x) / (xb - xm)
                # each slope's glazing bars run down it (across x), spaced along y
                cw_ = bwid * 0.4                        # the ridge capping's half-width
                slope()
                roof_mono(xa, xm, 0.0, D, zl, dict(v, _trim1=cw_), out, 'x')
                slope()
                roof_mono(xm, xb, 0.0, D, zr, dict(v, _trim0=cw_), out, 'x')
                # the ridge capping, sitting on the two slopes
                out['Beams'].append(ridge_cap(xm, bwid * 0.4, lambda x_, zl=zl, zr=zr, xm=xm:
                                              (zl(x_, 0) if x_ <= xm else zr(x_, 0)) + t, D, 'y', t * 1.2))
                # the gable end over the front: a boarded triangle, standing on the valance's top
                # line in front of the slope ends
                tri = [(xa, 0.0), (xb, 0.0), (xm, rise)]
                out['Beams'].append(plate(tri, [], (0.0, D, Hf), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.0, vt))
            # the valley beams under the furrows (their tops meeting the slopes at the valley line)
            for x in valleys:
                out['Beams'].append(box(max(0.0, x - bwid / 2), min(L, x + bwid / 2), 0.0, D, Hf - bd * 0.4, Hf))
            z_front_top = Hf
        # valancing along the front, hanging from the fascia. With end valances it runs on past
        # each end to cover their ends.
        ends = v.get('val_ends', True) and kind == 'lean'
        ext = vt if ends else 0.0
        outline, holes, nb = valance_outline(L + 2 * ext, v)
        out['Valance'].append(plate(outline, holes, (-ext, D, z_front_top), (1, 0, 0), (0, 0, 1),
                                    (0, 1, 0), 0.0, vt))
        boards += nb
        # and down the open ends, under the roof's edge, from the wall to the front
        if ends:
            sl = (Hf - Hb) / D
            for xe, sgn in ((0.0, -1.0), (L, 1.0)):
                o2, h2, nb2 = valance_outline_raked(D, v, sl, (lambda u: zf(0.0, u) - Hb) if sweep > 0 else None)
                out['Valance'].append(plate(o2, h2, (xe, 0.0, Hb + t), (0, 1, 0), (0, 0, 1),
                                            (sgn, 0, 0), 0.0, vt))
                boards += nb2
        CURVE_GRID[0] = 0.0
        info = dict(columns=len(xs), boards=boards, depth=D)
    elif kind == 'bell':
        info = build_bell(v, L / 2.0, 0.0, out)
    else:
        # island: one row of columns down the middle, the roof both ways, valancing both sides
        Wd = max(1000.0, v['width'])
        Hc = v['h_centre']
        pitch = math.radians(v['island_pitch'])
        half = Wd / 2
        butterfly = v.get('island_roof', 'ridge') == 'butterfly'

        def zf(x, y):
            d = abs(y)
            return Hc - d * math.tan(pitch) if not butterfly else Hc - (half - d) * math.tan(pitch)
        z_mid = zf(0, 0)
        zt = z_mid - bd if not butterfly else Hc - half * math.tan(pitch) - bd
        if not butterfly:
            # the cross beams fall away from the ridge: the column's cap is set down so its edges
            # just meet them, rather than poking up into them
            cap_half = col_cap_half(v)
            zt -= cap_half * math.tan(pitch)
        # the beams along it in lengths between the cross beams at the columns
        runs = x_runs(0.0, L, [(x - bwid / 2, x + bwid / 2) for x in xs])
        out['Beams'] += beams_x(runs, -bwid / 2, bwid / 2, zt, zf)
        for sgn in (-1.0, 1.0):
            yy = sgn * half
            y0_, y1_ = min(yy, yy - sgn * bwid), max(yy, yy - sgn * bwid)
            out['Beams'] += beams_x(runs, y0_, y1_, zf(0, yy) - bd * 0.6, zf)
        sl = (-1.0 if not butterfly else 1.0) * math.tan(pitch)     # the roof's rise per mm outwards
        for x in xs:
            # a cross beam each way from the column out to the eaves, under the roof
            out['Beams'].append(cross_beam(x, bwid, -half, 0.0, zf, bd))
            out['Beams'].append(cross_beam(x, bwid, 0.0, half, zf, bd))
            dirs = [(1, 0, 0.0), (-1, 0, 0.0)]
            if half >= reach and abs(sl) < 1e-9:
                dirs += [(0, 1, 0.0), (0, -1, 0.0)]    # only under level beams
            dirs = [d for d in dirs if not (d[0] == -1 and x - reach < -1.0) and not (d[0] == 1 and x + reach > L + 1.0)]
            column_set(v, x, 0.0, 0.0, zt, dirs, out)
        if butterfly:
            slope()
            roof_mono(0.0, L, -half, 0.0, zf, v, out, 'y')
            slope()
            roof_mono(0.0, L, 0.0, half, zf, v, out, 'y')
        else:
            cw_ = bwid * 0.4                            # the ridge capping's half-width
            slope()
            roof_mono(0.0, L, -half, 0.0, zf, dict(v, _trim1=cw_), out, 'y')
            slope()
            roof_mono(0.0, L, 0.0, half, zf, dict(v, _trim0=cw_), out, 'y')
            out['Beams'].append(ridge_cap(0.0, bwid * 0.4, lambda y_: zf(0, y_) + t, L, 'x', t * 1.2))
        for sgn in (-1.0, 1.0):
            outline, holes, nb = valance_outline(L, v)
            yy = sgn * half
            out['Valance'].append(plate(outline, holes, (0.0, yy, zf(0, half) + t), (1, 0, 0), (0, 0, 1),
                                        (0, sgn, 0), 0.0, vt))
            boards += nb
        info = dict(columns=len(xs), boards=boards, depth=Wd)
    # items: each column (with its base and cap), bracket, beam and valance strip is one item,
    # to be its own group; the roof (with any glazing bars) and the glass are one item each, or
    # one per slope on a two-slope roof, so each slope can be printed flat on its own
    items = {}
    for k, lst in out.items():
        if k == 'Columns':
            its = [[s_ for s_ in it if s_] for it in lst]
        elif k in ('Roof', 'Glass') and len(slopes) > 1:
            j = 0 if k == 'Roof' else 1
            ix = [c[j] for c in slopes] + [len(lst)]
            ix[0] = 0
            its = [[s_ for s_ in lst[a:b] if s_] for a, b in zip(ix, ix[1:])]
        elif k in ('Roof', 'Glass', 'Flashing'):
            its = [[s_ for s_ in lst if s_]]
        else:
            its = [[s_] for s_ in lst if s_]
        items[k] = [it for it in its if it]
    return items, info


# ---------------------------------------------------------------------------
# Settings and presets
# ---------------------------------------------------------------------------
ROOFS = [("plain", "Plain (slate / boards)"), ("glazed", "Glazed (bars and glass)"), ("lead", "Lead (with rolls)")]
ISLAND_ROOFS = [("ridge", "Ridged (falls both ways)"), ("butterfly", "Butterfly (falls to the middle)")]

DEFAULTS = dict(kind='lean', length=0.0, depth=3000.0, width=6000.0, h_back=4300.0, h_front=3400.0,
                h_centre=4500.0, island_pitch=8.0, island_roof='ridge', fit_width=False, edge_back=600.0,
                bay=3000.0, end_in=300.0, bracket_t=40.0, segments=24.0, col_set=450.0, z_off=0.0, wall_gap=1.0, flip=False, fit_wall=True,
                col_style='castiron', col_d=150.0, post_w=150.0, pier_w=340.0, bracket_style='auto', brackets=True,
                bracket=600.0,
                beam_d=250.0, beam_w=120.0,
                roof='plain', roof_t=60.0, bar_w=50.0, bar_sp=600.0, rf_w=3000.0, rf_pitch=26.0,
                valance='dagger', board_w=150.0, val_h=450.0, val_t=25.0, val_holes=True, val_ends=True,
                flash=True, roll_sp=600.0, roll_d=50.0,
                lean_sweep=0.0, bell_w=3000.0, bell_d=3000.0, bell_over=300.0, bell_h=1500.0, bell_tw=500.0, bell_td=500.0,
                bell_sweep=60.0, bell_cap=120.0, bell_fascia=300.0, bell_fit=True, bell_cols=False, bell_val=False, bell_ncol=2.0, flash_t=32.0, flash_up=150.0, flash_cover=150.0)

PRESETS = [
    ("GWR lean-to, dagger boards", dict(kind='lean', depth=3000.0, h_back=4300.0, h_front=3400.0, bay=3000.0,
                                       col_style='castiron', roof='plain', valance='dagger', board_w=150.0,
                                       val_h=450.0)),
    ("Big lean-to, glazed, fleur boards", dict(kind='lean', depth=5000.0, h_back=5200.0, h_front=3800.0,
                                               bay=3600.0, col_set=900.0, col_d=180.0, bracket=750.0,
                                               roof='glazed', valance='fleur', board_w=180.0, val_h=550.0)),
    ("Island umbrella, rounded boards", dict(kind='island', width=6000.0, h_centre=4600.0, island_pitch=8.0,
                                             island_roof='ridge', bay=3600.0, valance='round', board_w=180.0,
                                             val_h=450.0)),
    ("Island butterfly, glazed", dict(kind='island', width=7000.0, h_centre=4200.0, island_pitch=6.0,
                                      island_roof='butterfly', roof='glazed', valance='dagger')),
    ("Ridge and furrow, glazed", dict(kind='ridge', depth=4500.0, h_front=3800.0, rf_w=3000.0, rf_pitch=26.0,
                                      roof='glazed', valance='dagger', bay=3000.0, col_set=600.0)),
    ("Country halt, timber, saw-tooth", dict(kind='lean', depth=2400.0, h_back=3600.0, h_front=3000.0,
                                             bay=2400.0, col_style='timber', post_w=150.0, bracket=450.0,
                                             roof='plain', valance='saw', board_w=150.0, val_h=300.0)),
    ("1:80 print - GWR lean-to", dict(kind='lean', depth=3000.0, h_back=4300.0, h_front=3400.0, bay=3000.0,
                                      col_style='castiron', col_d=160.0, bracket=600.0, roof='plain',
                                      roof_t=80.0, valance='dagger', board_w=160.0, val_h=480.0, val_t=40.0)),
    ("1:80 print - island umbrella", dict(kind='island', width=6000.0, h_centre=4600.0, island_pitch=8.0,
                                          col_d=160.0, roof_t=80.0, valance='round', board_w=180.0,
                                          val_h=480.0, val_t=40.0)),
]

PRESETS_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Station Canopies")


def load_presets():
    out = list(PRESETS)
    try:
        for fn in sorted(os.listdir(PRESETS_DIR)):
            if fn.lower().endswith(".json"):
                with open(os.path.join(PRESETS_DIR, fn), "r", encoding="utf-8") as f:
                    out.append((fn[:-5], json.load(f)))
    except Exception:
        pass
    return out


def save_preset(name, values):
    os.makedirs(PRESETS_DIR, exist_ok=True)
    safe = "".join(ch for ch in name if ch not in '\\/:*?"<>|').strip() or "My canopy"
    with open(os.path.join(PRESETS_DIR, safe + ".json"), "w", encoding="utf-8") as f:
        json.dump(values, f, indent=1)
    return safe


def _narrow(cb, n):
    try:
        cb.setMinimumContentsLength(n)
        enum = getattr(QComboBox, 'AdjustToMinimumContentsLengthWithIcon', None)
        if enum is None:
            enum = QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        cb.setSizeAdjustPolicy(enum)
    except Exception:
        pass


def _form(page):
    fl = QFormLayout(page)
    for name, pol, grp in (('setRowWrapPolicy', 'WrapLongRows', 'RowWrapPolicy'),
                           ('setFieldGrowthPolicy', 'AllNonFixedFieldsGrow', 'FieldGrowthPolicy')):
        try:
            enum = getattr(QFormLayout, pol, None)
            if enum is None:
                enum = getattr(getattr(QFormLayout, grp), pol)
            getattr(fl, name)(enum)
        except Exception:
            pass
    return fl


# (tab, key, label, low, high, decimals, suffix, tip) - the letters match the Sizes drawing
FIELDS = [
    ("Canopy", 'length', "A   Length (0 = the face)", 0.0, 500000.0, 0, " mm",
     "How long the canopy is. 0 = the whole length of the face you selected (or 6 m with nothing "
     "selected). A set length is centred on the face."),
    ("Canopy", 'depth', "B   Depth out from wall", 500.0, 20000.0, 0, " mm",
     "Lean-to and ridge and furrow: how far the canopy reaches out from the wall to its front edge."),
    ("Canopy", 'width', "C   Width (island)", 1000.0, 30000.0, 0, " mm",
     "Island: the canopy's whole width across, edge to edge."),
    ("Canopy", 'edge_back', "D   Set back from platform edge", 0.0, 5000.0, 0, " mm",
     "Island, with 'Width from the platform' ticked: how far each edge of the canopy stops short of the "
     "platform edge."),
    ("Canopy", 'h_back', "E   Height at the wall", 1500.0, 20000.0, 0, " mm",
     "Lean-to: the underside of the roof where it meets the wall, above the platform."),
    ("Canopy", 'h_front', "F   Height at the front", 1500.0, 20000.0, 0, " mm",
     "Lean-to and ridge and furrow: the underside of the roof at the front edge, above the platform."),
    ("Canopy", 'h_centre', "G   Height at centre (island)", 1500.0, 20000.0, 0, " mm",
     "Island: the underside of the roof over the middle (the ridge, or the edges of a butterfly roof)."),
    ("Canopy", 'island_pitch', "H   Roof pitch (island)", 0.0, 30.0, 1, " deg",
     "Island: how steeply the roof falls each way. Canopies are low: 5 to 10 degrees."),
    ("Canopy", 'lean_sweep', "Bell-cast sweep (lean-to)", 0.0, 100.0, 0, " %",
     "Lean-to: 0 = a straight roof. More sweeps it like a bell - steep off the wall, curving out flat at "
     "the front. Lead, plain or glazed all follow the curve."),
    ("Canopy", 'bay', "J   Column spacing", 500.0, 20000.0, 0, " mm",
     "About how far apart the columns are (they're spaced evenly along the length). 3 m is typical."),
    ("Canopy", 'end_in', "K   First column in from end", 0.0, 10000.0, 0, " mm",
     "How far the end columns stand in from the ends of the canopy."),
    ("Canopy", 'col_set', "L   Columns back from front", 0.0, 10000.0, 0, " mm",
     "Lean-to and ridge and furrow: how far the column row stands back from the front edge."),
    ("Canopy", 'z_off', "M   Platform above face bottom", -5000.0, 20000.0, 0, " mm",
     "Lean-to and ridge and furrow: where the platform is, measured up from the bottom of the wall face. "
     "0 = the platform is at the foot of the wall."),
    ("Canopy", 'wall_gap', "N   Gap off the wall", 0.0, 50.0, 2, " mm",
     "A hair's gap between the canopy and the wall, so no faces lie on top of each other."),
    ("Columns", 'col_d', "O   Column diameter", 50.0, 1000.0, 0, " mm",
     "Cast iron: across the shaft. 150 mm is typical (1.9 mm at 1:80)."),
    ("Columns", 'post_w', "P   Post size", 50.0, 1000.0, 0, " mm", "Timber: the square post's size."),
    ("Columns", 'pier_w', "Q   Pier size", 100.0, 2000.0, 0, " mm",
     "Brick pier: its size across (340 mm is a brick and a half)."),
    ("Columns", 'bracket', "R   Bracket size", 100.0, 3000.0, 0, " mm",
     "How far the spandrels or knee braces reach along the beam (and down the column)."),
    ("Columns", 'bracket_t', "S   Bracket thickness", 5.0, 500.0, 0, " mm",
     "How thick the spandrels (and knee braces) are. For printing keep it 32 mm or more at 1:80 "
     "(0.4 mm); 40 is safer."),
    ("Columns", 'segments', "Round segments", 8.0, 96.0, 0, "",
     "How many sides round things have: the columns all the way round, the curve of the spandrels and the "
     "pierced holes (half as many). More is smoother but makes the model bigger. 24 is good; 48 for close-ups "
     "or resin."),
    ("Columns", 'beam_d', "T   Beam depth", 50.0, 2000.0, 0, " mm",
     "The beam along the top of the columns, and the front fascia."),
    ("Columns", 'beam_w', "U   Beam width", 30.0, 1000.0, 0, " mm", "How thick the beams are."),
    ("Roof", 'roof_t', "V   Roof thickness", 5.0, 1000.0, 0, " mm",
     "The roof covering. For 1:80 printing keep it 60 mm or more (0.75 mm)."),
    ("Roof", 'roll_sp', "W   Lead rolls every", 200.0, 3000.0, 0, " mm",
     "Lead roofs: how far apart the rolls are - the width of one lead sheet (about 600 mm)."),
    ("Roof", 'roll_d', "X   Lead roll size", 10.0, 300.0, 0, " mm",
     "Lead roofs: how big round the rolls are (about 50 mm; 0.6 mm at 1:80)."),
    ("Roof", 'bar_w', "Y   Glazing bar width", 10.0, 500.0, 0, " mm", "Glazed roofs: the bars between the panes."),
    ("Roof", 'bar_sp', "Z   Glazing bars every", 100.0, 5000.0, 0, " mm",
     "Glazed roofs: how far apart the bars are (about 600 mm)."),
    ("Roof", 'rf_w', "AA  Ridge spacing", 500.0, 20000.0, 0, " mm",
     "Ridge and furrow: from one valley gutter to the next (each ridge's width)."),
    ("Roof", 'rf_pitch', "AB  Ridge pitch", 5.0, 60.0, 1, " deg", "Ridge and furrow: how steep each ridge is."),
    ("Roof", 'flash_t', "AC  Flashing thickness", 1.0, 200.0, 1, " mm",
     "Lean-to: how thick the lead flashing against the wall is. For 1:80 printing 32 mm (0.4 mm) or more."),
    ("Roof", 'flash_up', "AD  Flashing up the wall", 20.0, 2000.0, 0, " mm",
     "Lean-to: how far the flashing's upstand runs up the wall above the roof."),
    ("Roof", 'flash_cover', "AE  Flashing onto the roof", 20.0, 2000.0, 0, " mm",
     "Lean-to: how far the flashing's apron lies down over the roof from the wall."),
    ("Bell roof", 'bell_w', "AF  Width at the eaves", 500.0, 30000.0, 0, " mm",
     "How wide the roof is at the eaves (not used when 'Size from the face' is ticked)."),
    ("Bell roof", 'bell_d', "AG  Depth at the eaves", 500.0, 30000.0, 0, " mm",
     "How deep the roof is at the eaves, front to back (not used when 'Size from the face' is ticked)."),
    ("Bell roof", 'bell_over', "AH  Overhang", 0.0, 3000.0, 0, " mm",
     "How far the eaves stand out past the face it's built on (and past the fascia)."),
    ("Bell roof", 'bell_h', "AI  Rise", 100.0, 20000.0, 0, " mm", "How tall the roof is, eaves to the flat top."),
    ("Bell roof", 'bell_tw', "AJ  Top width", 50.0, 20000.0, 0, " mm", "The flat top's width."),
    ("Bell roof", 'bell_td', "AK  Top depth", 50.0, 20000.0, 0, " mm", "The flat top's depth."),
    ("Bell roof", 'bell_sweep', "Sweep (bell-cast)", 0.0, 100.0, 0, " %",
     "How much the faces sweep: 0 = straight hips, more = flat at the eaves and steep at the top, like a bell."),
    ("Bell roof", 'bell_cap', "AL  Cap on top", 0.0, 2000.0, 0, " mm", "The cap on the flat top. 0 = none."),
    ("Bell roof", 'bell_fascia', "AM  Fascia depth", 0.0, 2000.0, 0, " mm",
     "The fascia (with a moulded step) round under the eaves. 0 = none."),
    ("Bell roof", 'bell_ncol', "Columns along each side", 2.0, 12.0, 0, "",
     "On columns: how many along each side, the corners included (2 = just the corners)."),
    ("Valance", 'board_w', "AN  Board width", 20.0, 2000.0, 0, " mm",
     "One valance board. They're fitted a whole number to the length, so it may change a little."),
    ("Valance", 'val_h', "AO  Valance depth", 50.0, 3000.0, 0, " mm",
     "How far the valance hangs down, to the tips of the boards."),
    ("Valance", 'val_t', "AP  Board thickness", 5.0, 200.0, 0, " mm",
     "How thick the boards are. For 1:80 printing 32 mm or more (0.4 mm); 40 is safer."),
]


# ---------------------------------------------------------------------------
# Preview: a short length in 3D, and a Sizes drawing with the letters
# ---------------------------------------------------------------------------
COLOURS = {'Columns': (60, 84, 72), 'Brackets': (60, 84, 72), 'Beams': (196, 180, 150),
           'Roof': (110, 112, 124), 'Glass': (170, 205, 225), 'Valance': (214, 200, 160),
           'Flashing': (120, 124, 130)}


def preview_items(v):
    """Painter's list for one bay and a bit, seen from the front, a little from above."""
    pv = dict(v)
    bay = max(500.0, pv['bay'])
    end_in = min(max(0.0, pv['end_in']), bay * 0.4)
    pv['end_in'] = end_in
    L = bay * 2 + 2 * end_in
    if pv['kind'] == 'ridge':
        L = max(L, 2 * max(500.0, pv['rf_w']))
    parts, _ = build_canopy(L, pv)
    if pv['kind'] == 'island':
        D = v_norm((0.55, 0.75, -0.38))
    else:
        D = v_norm((0.5, -0.8, -0.32))
    R = v_norm(v_cross(D, Z))
    U = v_cross(R, D)
    light = v_norm((-0.35, -0.55, 0.75))
    items = []
    piece = bay / 4.0

    def split(outer, holes):
        # long plain quads (roof slabs, beams) are cut into short pieces, so they sort properly
        if holes or len(outer) != 4:
            return [outer]
        a, b, c, d = outer
        if v_len(v_sub(b, a)) < v_len(v_sub(c, b)):
            a, b, c, d = b, c, d, a
        k = int(min(40, max(1, math.ceil(v_len(v_sub(b, a)) / piece))))
        if k == 1:
            return [outer]

        def lerp(p, q, t):
            return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)
        return [[lerp(a, b, i / k), lerp(a, b, (i + 1) / k), lerp(d, c, (i + 1) / k), lerp(d, c, i / k)]
                for i in range(k)]
    for k, sols in parts.items():
        col = COLOURS.get(k, (150, 150, 150))
        for so in [so_ for it in sols for so_ in it]:
            for outer0, holes in so:
                bits = split(outer0, holes)
                for outer in bits:
                    n = _newell(outer)
                    if v_dot(n, D) >= 0:
                        continue
                    sh = 0.42 + 0.58 * max(0.0, v_dot(n, light))
                    d = max(v_dot(p, D) for p in outer) * 0.3 + sum(v_dot(p, D) for p in outer) / len(outer) * 0.7
                    items.append((d, [(v_dot(p, R), -v_dot(p, U)) for p in outer],
                                  tuple(int(c * sh) for c in col),
                                  [[(v_dot(p, R), -v_dot(p, U)) for p in h] for h in holes], len(bits) == 1))
    items.sort(key=lambda it: -it[0])
    return items


def sizes_drawing(v):
    """The key (2): an end view, a front view of a few bays and three valance boards, every size
    marked with its letter. Returns (lines, labels): lines [(x0, y0, x1, y1, kind)],
    labels [(x, y, text)], y up, mm."""
    lines, labels = [], []
    kind = v['kind']
    bd = v['beam_d']
    vh = v['val_h']
    rt = max(5.0, v['roof_t'])
    cs = v['col_d'] if v['col_style'] not in TIMBER_STYLES + ('brick',) else \
        v['post_w'] if v['col_style'] in TIMBER_STYLES else v['pier_w']
    cl = 'O' if v['col_style'] not in TIMBER_STYLES + ('brick',) else 'P' if v['col_style'] in TIMBER_STYLES else 'Q'

    def dim(x0, y0, x1, y1, txt, off=(0, 0)):
        lines.append((x0, y0, x1, y1, 'dim'))
        labels.append(((x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1], txt))

    def rect(x0, y0, x1, y1, k):
        lines.extend([(x0, y0, x1, y0, k), (x1, y0, x1, y1, k), (x1, y1, x0, y1, k), (x0, y1, x0, y0, k)])

    def column(xc, ztop, side_letters=True, br_dir=(1,)):
        rect(xc - cs / 2, 0, xc + cs / 2, ztop, 'col')
        if v.get('brackets'):
            br = v['bracket']
            for sg in br_dir:
                lines.append((xc + sg * cs / 2, ztop - br * 0.6, xc + sg * (cs / 2 + br), ztop, 'col'))
            if side_letters:
                sg = br_dir[0]
                dim(xc + sg * cs / 2, ztop + 120, xc + sg * (cs / 2 + v['bracket']), ztop + 120, "R", (0, 130))
        if side_letters:
            dim(xc - cs / 2, -250, xc + cs / 2, -250, cl, (0, -160))
    top_y = 0.0
    if kind in ('lean', 'ridge'):
        D = v['depth']
        Hf = v['h_front']
        Hb = Hf if kind == 'ridge' else max(Hf, v['h_back'])
        yc = D - v['col_set']
        zm = v['z_off']
        lines += [(0, min(-200, -zm - 100), 0, Hb + 900, 'wall'), (-600, 0, D + 900, 0, 'ground')]
        if abs(zm) > 1:
            lines.append((-500, -zm, 0, -zm, 'ground'))
            dim(-450, -zm, -450, 0, "M", (-160, 0))
        sw_ = max(0.0, min(1.0, v.get('lean_sweep', 0.0) / 100.0)) if kind == 'lean' else 0.0

        def zr_(y):
            u_ = y / D
            return Hb + (Hf - Hb) * ((1.0 - (1.0 - u_) ** (1.0 + 2.5 * sw_)) if sw_ > 0 else u_)
        for k_ in range(24):
            a_, b_ = D * k_ / 24, D * (k_ + 1) / 24
            lines.append((a_, zr_(a_), b_, zr_(b_), 'roof'))
            lines.append((a_, zr_(a_) + rt, b_, zr_(b_) + rt, 'roof'))
        lines.append((D, Hf, D, Hf + rt, 'roof'))
        zr = zr_(yc)
        lines.append((yc - 300, zr - bd, D, Hf - bd, 'col'))          # the beam, seen end on as its depth
        column(yc, zr - bd, br_dir=(-1, 1))
        lines.append((D, Hf, D, Hf - vh, 'val'))
        dim(0, -650, D, -650, "B", (0, -160))
        if kind == 'lean':
            dim(-250, 0, -250, Hb, "E", (-160, 0))
        dim(D + 350, 0, D + 350, Hf, "F", (160, 0))
        dim(yc, Hf - vh - 250, D, Hf - vh - 250, "L", (0, -160))
        dim(D + 150, Hf, D + 150, Hf - vh, "AO", (150, 0))
        dim(yc - cs / 2 - 120, zr - bd, yc - cs / 2 - 120, zr, "T", (-130, 0))
        dim(D + 150, Hf, D + 150, Hf + rt, "V", (150, 60))
        labels.append((-140, Hb + 650, "N"))
        if kind == 'lean' and v.get('flash'):
            sec = flashing_section(lambda y: Hb + (Hf - Hb) * y / D + rt, v)
            for p_, q_ in zip(sec, sec[1:] + sec[:1]):
                lines.append((p_[0], p_[1], q_[0], q_[1], 'flash'))
            dim(sec[0][0] + 120 + v['flash_cover'], sec[1][1], sec[0][0] + 120 + v['flash_cover'], sec[-1][1],
                "AD", (150, 0))
            dim(0, sec[-1][1] + 120, v['flash_cover'], sec[-1][1] + 120, "AE", (0, 130))
            labels.append((v['flash_cover'] * 0.5, sec[1][1] - 220, "AC"))
        x_end = D + 900
        top_y = Hb + 900
        Hcol = Hf
    elif kind == 'bell':
        W, H = v['bell_w'], v['bell_h']
        cols = v.get('bell_cols')
        ze = (v['h_centre'] if cols else 0.0) + v['bell_fascia'] + v['roof_t']
        rg = bell_rings(W, v['bell_d'], min(W * 0.9, v['bell_tw']), v['bell_td'], H, v['bell_sweep'] / 100.0, 24)
        lines.append((-W / 2 - 600, 0, W / 2 + 600, 0, 'ground'))
        for a_, b_ in zip(rg, rg[1:]):
            for sg in (-1, 1):
                lines.append((sg * a_[0], ze + a_[2], sg * b_[0], ze + b_[2], 'roof'))
        lines.append((-rg[-1][0], ze + H, rg[-1][0], ze + H, 'roof'))
        lines.append((-W / 2, ze, W / 2, ze, 'roof'))
        if v['bell_cap'] > 0:
            rect(-rg[-1][0] * 0.8, ze + H, rg[-1][0] * 0.8, ze + H + v['bell_cap'], 'roof')
            dim(rg[-1][0] * 0.8 + 150, ze + H, rg[-1][0] * 0.8 + 150, ze + H + v['bell_cap'], "AL", (150, 0))
        fw = W / 2 - v['bell_over']
        if v['bell_fascia'] > 0:
            rect(-fw, ze - v['roof_t'] - v['bell_fascia'], fw, ze - v['roof_t'], 'val')
            dim(-fw - 150, ze - v['roof_t'] - v['bell_fascia'], -fw - 150, ze - v['roof_t'], "AM", (-170, 0))
        dim(fw, ze - 200, W / 2, ze - 200, "AH", (0, -150))
        if cols:
            zc = ze - v['roof_t'] - v['bell_fascia']
            column(-fw + cs / 2 + 60, zc, side_letters=False)
            column(fw - cs / 2 - 60, zc, br_dir=(-1,))
            dim(-W / 2 - 300, 0, -W / 2 - 300, zc, "G", (-160, 0))
        dim(-W / 2, -650, W / 2, -650, "AF", (0, -170))
        dim(W / 2 + 300, ze, W / 2 + 300, ze + H, "AI", (170, 0))
        dim(-rg[-1][0], ze + H + 250 + v['bell_cap'], rg[-1][0], ze + H + 250 + v['bell_cap'], "AJ", (0, 160))
        labels.append((0, -1050, "AG = the same, front to back;  AK = top depth"))
        x_end = W / 2 + 900
        top_y = ze + H + 600 + v['bell_cap']
        Hcol = None
    else:
        Wd = v['width']
        Hc = v['h_centre']
        drop = Wd / 2 * math.tan(math.radians(v['island_pitch']))
        bf = v.get('island_roof') == 'butterfly'
        He = Hc + drop if bf else Hc - drop
        lines += [(-Wd / 2 - 600, 0, Wd / 2 + 600, 0, 'ground'),
                  (-Wd / 2, He, 0, Hc, 'roof'), (0, Hc, Wd / 2, He, 'roof'),
                  (-Wd / 2, He + rt, 0, Hc + rt, 'roof'), (0, Hc + rt, Wd / 2, He + rt, 'roof'),
                  (-Wd / 2, He, -Wd / 2, He + rt, 'roof'), (Wd / 2, He, Wd / 2, He + rt, 'roof'),
                  (-Wd / 2, He, -Wd / 2, He - vh, 'val'), (Wd / 2, He, Wd / 2, He - vh, 'val'),
                  (-Wd / 4, (He + Hc) / 2 - bd, Wd / 4, (He + Hc) / 2 - bd, 'col')]
        column(0, Hc - bd, br_dir=(-1, 1))
        dim(-Wd / 2, -650, Wd / 2, -650, "C", (0, -160))
        dim(-Wd / 2 - 250, 0, -Wd / 2 - 250, Hc, "G", (-160, 0))
        dim(Wd / 2 + 150, He, Wd / 2 + 150, He - vh, "AO", (150, 0))
        dim(Wd / 2 + 150, He, Wd / 2 + 150, He + rt, "V", (150, 60))
        dim(cs / 2 + 120, Hc - bd, cs / 2 + 120, Hc, "T", (130, 0))
        labels.append((Wd / 4, (He + Hc) / 2 + rt + 260, "H"))
        if v.get('fit_width'):
            labels.append((-Wd / 2, -1000, "D = set back from the platform edge"))
        x_end = Wd / 2 + 900
        top_y = max(Hc, He) + 900
        Hcol = He
    # three valance boards to one side, at the same scale
    b = v['board_w']
    pts, hole = board_bottom(v['valance'], b, vh)
    x0 = x_end + 300
    top = (v['h_front'] if kind not in ('island', 'bell') else max(v['h_centre'], 1500.0)) * 0.5 + vh / 2
    prev = None
    for k in range(3):
        q = [(x0 + k * b + u, top + w) for u, w in pts]
        if prev is not None:
            lines.append((prev[0], prev[1], q[0][0], q[0][1], 'val'))
        for a, c in zip(q, q[1:]):
            lines.append((a[0], a[1], c[0], c[1], 'val'))
        prev = q[-1]
        lines.append((x0 + k * b, top, x0 + k * b, top - 0.2 * vh, 'joint'))
        if hole and v.get('val_holes', True):
            cx, cy, r = hole
            c = circle(x0 + k * b + cx, top + cy, r, 12)
            for a, e in zip(c, c[1:] + c[:1]):
                lines.append((a[0], a[1], e[0], e[1], 'val'))
    lines += [(x0, top, x0 + 3 * b, top, 'val'), (x0, top, x0, top + pts[0][1], 'val'),
              (x0 + 3 * b, top, x0 + 3 * b, top + pts[-1][1], 'val')]
    dim(x0, top + 150, x0 + b, top + 150, "AN", (0, 150))
    dim(x0 + 3 * b + 150, top, x0 + 3 * b + 150, top - vh, "AO", (150, 0))
    # ---- the front view, below: a few bays along the length (2)
    if Hcol is not None:
        J_, K_ = max(500.0, v['bay']), max(0.0, v['end_in'])
        Ls = K_ + 2.0 * J_ + 0.6 * J_
        if v['length'] > 0:
            Ls = min(Ls, v['length'])
        oy = -(top_y + 1600.0)                       # this view's ground line
        Ht = Hcol
        lines.append((-400, oy, Ls + 300, oy, 'ground'))
        rect(0, oy + Ht, Ls, oy + Ht + rt, 'roof')                 # the roof edge
        lines.append((0, oy + Ht - bd, Ls, oy + Ht - bd, 'col'))   # the beam
        lines.append((0, oy + Ht - vh, Ls, oy + Ht - vh, 'val'))   # the valance's bottom
        nb_ = max(1, int(round(v['board_w'])) and int(Ls / max(20.0, v['board_w'])))
        for k_ in range(1, min(nb_, 400)):
            xb_ = k_ * max(20.0, v['board_w'])
            lines.append((xb_, oy + Ht, xb_, oy + Ht - vh * 0.25, 'joint'))
        xs_ = []
        x_ = K_
        while x_ <= Ls - 1:
            xs_.append(x_)
            rect(x_ - cs / 2, oy, x_ + cs / 2, oy + Ht - vh, 'col')
            x_ += J_
        # a break line where the drawing stops short (the canopy goes on)
        if v['length'] <= 0 or Ls < v['length'] - 1:
            for k_ in range(4):
                y_a, y_b = oy + (Ht + rt + 300) * k_ / 4.0, oy + (Ht + rt + 300) * (k_ + 1) / 4.0
                lines.append((Ls + (120 if k_ % 2 else -120), y_a, Ls + (-120 if k_ % 2 else 120), y_b, 'joint'))
        dim(0, oy - 650, Ls, oy - 650, "A", (0, -170))
        if xs_:
            dim(0, oy - 250, xs_[0], oy - 250, "K", (0, -150))
        if len(xs_) > 1:
            dim(xs_[0], oy - 250, xs_[1], oy - 250, "J", (0, -150))
        if kind == 'ridge':
            rw = max(500.0, v['rf_w'])
            rh = rw / 2.0 * math.tan(math.radians(max(5.0, v['rf_pitch'])))
            x_ = 0.0
            while x_ + rw <= Ls + 1:
                lines.append((x_, oy + Ht + rt, x_ + rw / 2, oy + Ht + rt + rh, 'roof'))
                lines.append((x_ + rw / 2, oy + Ht + rt + rh, x_ + rw, oy + Ht + rt, 'roof'))
                x_ += rw
            dim(0, oy + Ht + rt + rh + 250, min(rw, Ls), oy + Ht + rt + rh + 250, "AA", (0, 160))
            labels.append((rw * 0.25 - 150, oy + Ht + rt + rh * 0.5 + 120, "AB"))
        elif v['roof'] in ('lead', 'glazed'):
            sp_ = max(100.0, v['roll_sp'] if v['roof'] == 'lead' else v['bar_sp'])
            wd_ = max(10.0, v['roll_d'] if v['roof'] == 'lead' else v['bar_w'])
            x_ = sp_
            first = None
            while x_ < Ls - 1:
                rect(x_ - wd_ / 2, oy + Ht + rt, x_ + wd_ / 2, oy + Ht + rt + wd_, 'roof')
                first = x_ if first is None else first
                x_ += sp_
            if first is not None:
                a_, b_ = ("W", "X") if v['roof'] == 'lead' else ("Z", "Y")
                dim(first, oy + Ht + rt + wd_ + 250, first + sp_, oy + Ht + rt + wd_ + 250, a_, (0, 160))
                dim(first - wd_ / 2, oy + Ht + rt + wd_ + 700, first + wd_ / 2, oy + Ht + rt + wd_ + 700, b_,
                    (0, 160))
    return lines, labels


KEY_LETTERS = [
    ('A', "length (0 = the face)"), ('B', "depth out from the wall"), ('C', "width (island)"),
    ('D', "set back from the platform edge"), ('E', "height at the wall"), ('F', "height at the front"),
    ('G', "height at the centre / column height"), ('H', "roof pitch (island)"), ('J', "column spacing"),
    ('K', "first column in from the end"), ('L', "columns back from the front"),
    ('M', "platform above the face bottom"), ('N', "gap off the wall"), ('O', "column diameter"),
    ('P', "post size (timber)"), ('Q', "pier size (brick)"), ('R', "bracket size"), ('S', "bracket thickness"),
    ('T', "beam depth"), ('U', "beam width"), ('V', "roof thickness"), ('W', "lead rolls every"),
    ('X', "lead roll size"), ('Y', "glazing bar width"), ('Z', "glazing bars every"), ('AA', "ridge spacing"),
    ('AB', "ridge pitch"), ('AC', "flashing thickness"), ('AD', "flashing up the wall"),
    ('AE', "flashing onto the roof"), ('AF', "bell: width at the eaves"), ('AG', "bell: depth at the eaves"),
    ('AH', "bell: overhang"), ('AI', "bell: rise"), ('AJ', "bell: top width"), ('AK', "bell: top depth"),
    ('AL', "bell: cap on top"), ('AM', "bell: fascia depth"), ('AN', "valance board width"),
    ('AO', "valance depth"), ('AP', "valance board thickness"),
]
KEY_FIELD = {'A': 'length', 'B': 'depth', 'C': 'width', 'D': 'edge_back', 'E': 'h_back', 'F': 'h_front',
             'G': 'h_centre', 'H': 'island_pitch', 'J': 'bay', 'K': 'end_in', 'L': 'col_set', 'M': 'z_off',
             'N': 'wall_gap', 'O': 'col_d', 'P': 'post_w', 'Q': 'pier_w', 'R': 'bracket', 'S': 'bracket_t',
             'T': 'beam_d', 'U': 'beam_w', 'V': 'roof_t', 'W': 'roll_sp', 'X': 'roll_d', 'Y': 'bar_w',
             'Z': 'bar_sp', 'AA': 'rf_w', 'AB': 'rf_pitch', 'AC': 'flash_t', 'AD': 'flash_up',
             'AE': 'flash_cover', 'AF': 'bell_w', 'AG': 'bell_d', 'AH': 'bell_over', 'AI': 'bell_h',
             'AJ': 'bell_tw', 'AK': 'bell_td', 'AL': 'bell_cap', 'AM': 'bell_fascia', 'AN': 'board_w',
             'AO': 'val_h', 'AP': 'val_t'}


def key_legend_html(used):
    """The letters under the key drawing; the ones the canopy you've picked doesn't use, in grey.
    used: {setting: True/False} - the same as which boxes are switched on."""
    rows = []
    for letter, words in KEY_LETTERS:
        on = used.get(KEY_FIELD.get(letter), True)
        rows.append("<span style='color:%s'><b>%s</b>&nbsp;&nbsp;%s</span>" % (
            "#202020" if on else "#a8a8a8", letter, words))
    half = (len(rows) + 1) // 2
    return ("<table width='100%%'><tr><td valign='top'>%s</td><td valign='top'>%s</td></tr></table>"
            "<span style='color:gray'>Greyed letters aren't used by this canopy. N, S, U and AP are too thin "
            "to draw.</span>" % ("<br>".join(rows[:half]), "<br>".join(rows[half:])))


# --- Eddy's 3D plugins: hover help and remembered window places (begin) ---
import os
# The same in each of the plugins. Every box, tick and button gets a pop-up note when
# you hover over it, and each window opens where (and at the size) you last left it.
EDDY_PLACES_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_eddy_windows.json")
EDDY_COMMON_TIPS = {
    "preset": "Ready-made settings. Pick one and the whole window is filled in. Your own "
              "presets are in the list too.",
    "save": "Updates the preset you have open (no typing). For a new preset, use Save as.",
    "save as...": "Saves everything in this window as a new preset, under a name you type.",
    "delete": "Deletes the preset you have open (your own presets only).",
    "folder": "Opens the folder your presets are saved in.",
    "open folder": "Opens the folder your presets are saved in.",
    "close": "Closes this window. Next time it opens in the same place, at the same size.",
    "random seed": "Change this for a different random pattern.",
    "seed": "Change this for a different random pattern.",
}


def _eddy_key(text):
    import re
    t = (text or "").replace("&", " ")                # "Step && head" = "Step & head"
    t = t.split("\t")[0].strip()
    t = re.sub(r"^[A-Z]{1,2}\s{2,}", "", t)          # "A   Height" -> "Height"
    t = t.strip().rstrip(":").strip()
    return " ".join(t.split()).lower()


def eddy_tips(root, tips=None):
    """Gives every label, box, tick, button and tab in the window its pop-up note:
    from the plugin's own list, matched by the words on it (or '@name' for a box with
    no words of its own). Anything that already has a note keeps it."""
    from PySide6.QtWidgets import (QLabel, QAbstractButton, QGroupBox, QTabWidget,
                                   QFormLayout, QBoxLayout, QLayout)
    table = dict(EDDY_COMMON_TIPS)
    table.update({_eddy_key(k): v for k, v in (tips or {}).items() if not k.startswith("@")})

    def tip_for(text):
        return table.get(_eddy_key(text))

    def give(w, t):
        try:
            if w is not None and t and not w.toolTip():
                w.setToolTip(t)
        except Exception:
            pass
    for k, v in (tips or {}).items():
        if k.startswith("@"):
            w = getattr(root, k[1:], None)
            for one in (w if isinstance(w, (list, tuple)) else [w]):
                give(one, v)
    for lab in root.findChildren(QLabel):
        t = tip_for(lab.text()) or lab.toolTip()
        if t:
            give(lab, t)
            try:
                give(lab.buddy(), t)
            except Exception:
                pass
    for b in root.findChildren(QAbstractButton):
        give(b, tip_for(b.text()))
    for g in root.findChildren(QGroupBox):
        give(g, tip_for(g.title()))
    for tw in root.findChildren(QTabWidget):
        for i in range(tw.count()):
            t = tip_for(tw.tabText(i))
            if t and not tw.tabToolTip(i):
                tw.setTabToolTip(i, t)
    # a label and the box it names share one note (form rows, and 'Label: [box]' rows)
    try:
        lrole, frole = QFormLayout.ItemRole.LabelRole, QFormLayout.ItemRole.FieldRole
    except AttributeError:
        lrole, frole = QFormLayout.LabelRole, QFormLayout.FieldRole
    for lay in root.findChildren(QLayout):
        try:
            if isinstance(lay, QFormLayout):
                for r in range(lay.rowCount()):
                    li, fi = lay.itemAt(r, lrole), lay.itemAt(r, frole)
                    lw = li.widget() if li is not None else None
                    fw = fi.widget() if fi is not None else None
                    if isinstance(lw, QLabel) and fw is not None:
                        give(fw, lw.toolTip())
                        give(lw, fw.toolTip())
            elif isinstance(lay, QBoxLayout):
                ws = [lay.itemAt(i).widget() for i in range(lay.count())]
                for a, b in zip(ws, ws[1:]):
                    if isinstance(a, QLabel) and b is not None and not isinstance(b, QLabel):
                        give(b, a.toolTip())
                        give(a, b.toolTip())
        except Exception:
            pass


def _eddy_places():
    import json
    try:
        with open(EDDY_PLACES_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def eddy_place(dlg, key):
    """Opens the window where it was last left (if that's still on a screen), and
    keeps note of where it's moved to, so you can stack the windows as you like."""
    from PySide6.QtCore import QObject, QEvent, QTimer, QPoint
    from PySide6.QtGui import QGuiApplication
    if getattr(dlg, "_eddy_place", None) is not None:
        return
    g = _eddy_places().get(key)
    if g:
        try:
            x, y, w, h = [int(v) for v in g[:4]]
            if QGuiApplication.screenAt(QPoint(x + 60, y + 15)) is not None:
                if w > 50 and h > 50:
                    dlg.resize(w, h)
                dlg.move(x, y)
        except Exception:
            pass

    class _Keeper(QObject):
        shown = False

        def eventFilter(self, obj, ev):
            try:
                t = ev.type()
                if t == QEvent.Type.Show:
                    self.shown = True
                elif t in (QEvent.Type.Move, QEvent.Type.Resize):
                    if self.shown:
                        self.timer.start(500)
                elif t in (QEvent.Type.Hide, QEvent.Type.Close):
                    self.save()
            except Exception:
                pass
            return False

        def save(self):
            import json
            if not self.shown:
                return
            try:
                p = dlg.pos()
                d = _eddy_places()
                d[key] = [p.x(), p.y(), dlg.width(), dlg.height()]
                with open(EDDY_PLACES_FILE, "w", encoding="utf-8") as f:
                    json.dump(d, f, indent=1)
            except Exception:
                pass
    k = _Keeper(dlg)
    k.timer = QTimer(k)
    k.timer.setSingleShot(True)
    k.timer.timeout.connect(k.save)
    dlg.installEventFilter(k)
    dlg._eddy_place = k


def eddy_window(dlg, key, tips=None, place=True):
    """Pop-up notes on everything in the window, and the window back where you left it."""
    try:
        eddy_tips(dlg, tips)
    except Exception:
        pass
    if place:
        try:
            eddy_place(dlg, key)
        except Exception:
            pass
# --- Eddy's 3D plugins: hover help and remembered window places (end) ---

EDDY_TIPS = {}
EDDY_TIPS_END = None


class CanopyPreview(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(340, 300)
        self.v = None
        self.mode = '3d'
        self.items = []
        self.msg = ""

    def set_values(self, v):
        self.v = dict(v)
        try:
            self.items = preview_items(self.v) if self.mode == '3d' else []
            self.msg = ""
        except Exception as e:
            self.items, self.msg = [], "No preview: %s" % e
        self.update()

    def set_mode(self, mode):
        self.mode = mode
        if self.v:
            self.set_values(self.v)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPolygonF, QPen, QPainterPath, QFont
        from PySide6.QtCore import QPointF, Qt
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(238, 238, 234))
        w, h = self.width() - 16, self.height() - 16
        if self.mode == '3d':
            if not self.items:
                p.drawText(self.rect(), Qt.AlignCenter, self.msg or "No preview")
                p.end()
                return
            xs = [x for it in self.items for x, _ in it[1]]
            ys = [y for it in self.items for _, y in it[1]]
            sc = min(w / ((max(xs) - min(xs)) or 1), h / ((max(ys) - min(ys)) or 1))
            ox = 8 + (w - (max(xs) - min(xs)) * sc) / 2 - min(xs) * sc
            oy = 8 + (h - (max(ys) - min(ys)) * sc) / 2 - min(ys) * sc
            for _, pts, rgb, holes, edge in self.items:
                col = QColor(*rgb)
                p.setBrush(col)
                p.setPen(QPen(col.darker(160), 0.6) if edge else QPen(col, 0.8))
                poly = QPolygonF([QPointF(ox + x * sc, oy + y * sc) for x, y in pts])
                if holes:
                    path = QPainterPath()
                    path.setFillRule(Qt.OddEvenFill)
                    path.addPolygon(poly)
                    path.closeSubpath()
                    for hh in holes:
                        path.addPolygon(QPolygonF([QPointF(ox + x * sc, oy + y * sc) for x, y in hh]))
                        path.closeSubpath()
                    p.drawPath(path)
                else:
                    p.drawPolygon(poly)
            p.end()
            return
        try:
            lines, labels = sizes_drawing(self.v)
        except Exception as e:
            p.drawText(self.rect(), Qt.AlignCenter, "No drawing: %s" % e)
            p.end()
            return
        xs = [c for ln in lines for c in (ln[0], ln[2])] + [l[0] for l in labels]
        ys = [c for ln in lines for c in (ln[1], ln[3])] + [l[1] for l in labels]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        sc = min(w / ((x1 - x0) or 1), h / ((y1 - y0) or 1))
        ox = 8 + (w - (x1 - x0) * sc) / 2
        oy = 8 + (h - (y1 - y0) * sc) / 2

        def P(x, y):
            return QPointF(ox + (x - x0) * sc, oy + (y1 - y) * sc)
        pens = {'wall': QPen(QColor(150, 90, 70), 3), 'ground': QPen(QColor(120, 120, 120), 1.5),
                'roof': QPen(QColor(80, 80, 95), 3), 'col': QPen(QColor(50, 80, 65), 2.5),
                'val': QPen(QColor(150, 120, 60), 1.4), 'joint': QPen(QColor(170, 150, 110), 0.8),
                'dim': QPen(QColor(30, 90, 180), 1.0), 'flash': QPen(QColor(90, 95, 105), 1.6)}
        for x_a, y_a, x_b, y_b, k in lines:
            p.setPen(pens.get(k, pens['dim']))
            p.drawLine(P(x_a, y_a), P(x_b, y_b))
        f = QFont()
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor(30, 90, 180))
        for x, y, t in labels:
            q = P(x, y)
            p.drawText(int(q.x()) - 10, int(q.y()) - 9, 20, 18, Qt.AlignCenter, t)
        p.end()


# ---------------------------------------------------------------------------
# Dialog
# ---------------------------------------------------------------------------
UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_station_canopies.json")


def _ui_settings():
    try:
        with open(UI_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _ui_settings_save(**kw):
    d = _ui_settings()
    d.update(kw)
    try:
        with open(UI_FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
    except Exception:
        pass


INFO_TEXT = ("<b>Building a canopy</b><br>"
             "Lean-to or ridge and furrow: select the wall face the canopy runs along. Island: select the "
             "platform's top face. Bell-cast roof: select the face it sits on (a bay, kiosk or porch). Then "
             "click Build. Sizes are real-world mm.<br><br>"
             "<b>Pages</b><br>Canopy: the shape, heights and where the columns go. Columns: cast iron, Doric, "
             "timber or brick, their brackets and the beams. Roof: plain, glazed or lead, the ridges and the "
             "flashing. Valance: the boards along the edges. Bell roof: the bell-cast roof's own sizes. Every "
             "size has a letter: the Key page shows what each one measures, drawn for the canopy you've "
             "picked.<br><br>"
             "<b>Presets</b><br>Pick one to fill everything in. Save updates the one you have open; Save as "
             "makes a new one; the arrows move it up or down the list; Folder opens where they're kept.")


class CanopyDialog(QDialog):
    def __init__(self, viewport, tool, cur):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        lay = QVBoxLayout(self)
        intro = QLabel("Lean-to or ridge and furrow: select the wall face. Island: select the platform's top "
                       "face. Then Build. Sizes in real mm.")
        intro.setWordWrap(True)
        lay.addWidget(intro)
        # how to use it - only shows when Info is pressed
        self.info_box = QLabel(INFO_TEXT)
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        lay.insertWidget(0, self.info_box)
        top = QFormLayout()
        self.cb_kind = QComboBox()
        for k, t in KINDS:
            self.cb_kind.addItem(t, k)
        self.cb_kind.setToolTip("Lean-to: off a building's wall, sloping to the front. Island: over an island "
                                "platform, on one row of columns. Ridge and furrow: glazed ridges running out "
                                "from the wall.")
        _narrow(self.cb_kind, 14)
        top.addRow("Make", self.cb_kind)
        lay.addLayout(top)

        self.preview = CanopyPreview()
        self.preview.setToolTip("A short length of the canopy as it will be built. It changes as you change "
                                "the settings.")
        self.views = QTabWidget()
        self.views.addTab(self.preview, "Preview")
        self.sizes = CanopyPreview()
        self.sizes.mode = 'sizes'
        self.sizes.setMinimumSize(320, 560)
        self.sizes.setToolTip("An end view and a front view with the sizes lettered, and three valance boards.")
        from PySide6.QtWidgets import QScrollArea
        kw = QWidget()
        kl = QVBoxLayout(kw)
        kl.setContentsMargins(2, 2, 2, 2)
        kl.addWidget(self.sizes, 1)
        self.lbl_legend = QLabel()
        self.lbl_legend.setWordWrap(True)
        self.lbl_legend.setStyleSheet("font-size: 8pt;")
        kl.addWidget(self.lbl_legend)
        ks = QScrollArea()
        ks.setWidgetResizable(True)
        ks.setWidget(kw)
        self.views.addTab(ks, "Key (A, B, C...)")
        self.views.setTabToolTip(0, "A short length of the canopy in 3D.")
        self.views.setTabToolTip(1, "What each lettered size is, drawn for the canopy you've picked.")
        side = QHBoxLayout()                # the picture on the left, the settings beside it
        lay.addLayout(side)
        side.addWidget(self.views, 1)

        self.tabs = QTabWidget()
        pages = {}
        for title in ("Canopy", "Columns", "Roof", "Valance", "Bell roof"):
            pg = QWidget()
            pages[title] = _form(pg)
            self.tabs.addTab(pg, title)
        self.tabs.setTabToolTip(0, "The canopy's shape, size and where the columns go.")
        self.tabs.setTabToolTip(1, "Cast-iron columns or timber posts, their brackets and the beams.")
        self.tabs.setTabToolTip(2, "Plain or glazed roof, and the ridges of a ridge and furrow canopy.")
        self.tabs.setTabToolTip(3, "The valance boards along the edges.")
        self.tabs.setTabToolTip(4, "A bell-cast roof: hipped, sweeping out at the eaves, flat on top - for a kiosk, "
                                   "bay window, porch or cupola. Lead with rolls, or plain.")
        side.addWidget(self.tabs, 1)
        self.w, self.labs = {}, {}
        for tab, key, label, lo, hi, dec, suf, tip in FIELDS:
            s = QDoubleSpinBox()
            s.setDecimals(dec)
            s.setRange(lo, hi)
            s.setSuffix(suf)
            s.setKeyboardTracking(False)
            s.setToolTip(tip)
            lab = QLabel(label)
            lab.setToolTip(tip)
            pages[tab].addRow(lab, s)
            self.w[key] = s
            self.labs[key] = lab

        def combo(page, row, label, items, tip):
            cb = QComboBox()
            for k, t in items:
                cb.addItem(t, k)
            cb.setToolTip(tip)
            _narrow(cb, 12)
            lab = QLabel(label)
            lab.setToolTip(tip)
            page.insertRow(row, lab, cb)
            return cb, lab
        self.cb_iroof, self.lab_iroof = combo(pages["Canopy"], 8, "Island roof", ISLAND_ROOFS,
                                              "Island: a ridged roof falling to both edges, or a butterfly roof "
                                              "falling to a gutter over the columns.")
        self.cb_fit = QCheckBox("Width from the platform (island)")
        self.cb_fit.setToolTip("Island: the canopy is as wide as the selected platform face, less the set back "
                               "at each edge, instead of the width C.")
        pages["Canopy"].insertRow(3, self.cb_fit)
        self.cb_flip = QCheckBox("Build on the other side of the wall face")
        self.cb_flip.setToolTip("Lean-to and ridge and furrow: if the canopy comes out inside the building, tick "
                                "this and build again (undo the first one).")
        pages["Canopy"].addRow(self.cb_flip)
        self.cb_fitwall = QCheckBox("Keep it under the top of the wall")
        self.cb_fitwall.setToolTip("Lean-to and ridge and furrow: if the canopy's roof would stand above the top of "
                                   "the wall face, it's lowered (E and F) so its top meets the wall 25 mm below "
                                   "the top. Untick to build it at the heights you set.")
        pages["Canopy"].addRow(self.cb_fitwall)
        self.cb_col, _ = combo(pages["Columns"], 0, "Columns", COL_STYLES,
                               "Cast iron: turned columns - plain, fluted (12 flutes) or octagonal - with a flared "
                               "capital. Classical: a Doric column with entasis and a square abacus. Timber: square "
                               "posts, plain or with chamfered corners. Brick: piers with a plinth and an "
                               "oversailing cap. All of them for the canopies and the bell-cast roof.")
        self.cb_bstyle, _ = combo(pages["Columns"], 1, "Brackets", BRACKET_STYLES,
                                  "To suit the column: spandrels on iron, Doric and brick, knee braces on timber. Or "
                                  "choose: a spandrel with a roundel, with three roundels, a solid one, an open arc "
                                  "(a curved brace, open in the middle), or a straight knee brace.")
        self.cb_brk = QCheckBox("Brackets under the beams")
        self.cb_brk.setToolTip("The brackets between the tops of the columns and the beams.")
        pages["Columns"].insertRow(3, self.cb_brk)
        self.cb_roof, _ = combo(pages["Roof"], 0, "Roof", ROOFS,
                                "Plain: a solid roof (slate, boards or felt). Glazed: glazing bars running down "
                                "the slope with glass between (a separate 'Glass' group, for clear resin). Lead: lead sheet "
                                "with rolls running down the slope, a sheet's width apart.")
        self.cb_val, _ = combo(pages["Valance"], 0, "Pattern", VALANCES, "The shape cut on the bottom of each board.")
        self.cb_holes = QCheckBox("Pierced holes in the boards")
        self.cb_holes.setToolTip("A round hole cut through each board (dagger, rounded and fleur boards). For "
                                 "1:80 they're about 0.5 mm - fine for resin, may close up on FDM.")
        pages["Valance"].addRow(self.cb_holes)
        self.cb_ends = QCheckBox("Valance down the open ends (lean-to)")
        self.cb_ends.setToolTip("Lean-to: valancing down each open end too, following the roof's slope.")
        pages["Valance"].addRow(self.cb_ends)
        self.cb_bfit = QCheckBox("Size from the selected face (+ overhang)")
        self.cb_bfit.setToolTip("Bell roof: the eaves are the size of the face you selected, plus the overhang all "
                                "round - so it fits the bay or kiosk it sits on.")
        pages["Bell roof"].insertRow(0, self.cb_bfit)
        self.cb_bcols = QCheckBox("On four columns (a kiosk or porch)")
        self.cb_bcols.setToolTip("Bell roof: stands on a column at each corner (the Columns tab's style, with "
                                 "brackets), its height set by \"G  Column height\" on the Canopy tab. Off: it sits straight on "
                                 "the face.")
        pages["Bell roof"].insertRow(1, self.cb_bcols)
        self.cb_bval = QCheckBox("Valance round the eaves")
        self.cb_bval.setToolTip("Bell roof: the Valance tab's boards hang all round the eaves.")
        pages["Bell roof"].insertRow(2, self.cb_bval)
        self.cb_flash = QCheckBox("Lead flashing against the wall (lean-to)")
        self.cb_flash.setToolTip("Lean-to: an L of lead where the roof meets the wall - up the wall and down over "
                                 "the roof - its own group, its thickness (AC) set so it will print.")
        pages["Roof"].insertRow(1, self.cb_flash)

        self.lbl_report = QLabel()
        self.lbl_report.setWordWrap(True)
        lay.addWidget(self.lbl_report)
        # ---- presets (2: the same row as the other plugins)
        prow = QHBoxLayout()
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        _narrow(self.cb_preset, 14)
        prow.addWidget(self.cb_preset, 1)
        b_up = QPushButton("\u25b2")
        b_up.setToolTip("Moves the preset you have open up the list, so you can put your presets in your own order.")
        b_dn = QPushButton("\u25bc")
        b_dn.setToolTip("Moves the preset you have open down the list.")
        for b_ in (b_up, b_dn):
            b_.setFixedWidth(28)
            prow.addWidget(b_)
        b_up.clicked.connect(lambda: self.move_preset(-1))
        b_dn.clicked.connect(lambda: self.move_preset(1))
        b_psave, b_save = QPushButton("Save"), QPushButton("Save as...")
        b_pdel, b_pdir = QPushButton("Delete"), QPushButton("Folder")
        self.btn_preset_save = b_psave
        for b_ in (b_psave, b_save, b_pdel, b_pdir):
            prow.addWidget(b_)
        b_psave.clicked.connect(self.save_preset)
        b_pdel.clicked.connect(self.delete_preset)
        b_pdir.clicked.connect(self.open_folder)
        lay.addLayout(prow)
        brow = QHBoxLayout()
        b_go = QPushButton("Build")
        b_go.setDefault(True)
        b_go.setToolTip("Builds the canopy on the selected face, as one group with a group for each part.")
        b_close = QPushButton("Close")
        brow.addWidget(b_go)
        brow.addStretch(1)
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.setToolTip("Shows how to use it.")
        self.b_info.toggled.connect(self.toggle_info)
        brow.addWidget(self.b_info)
        self.cb_lasttab = QCheckBox("Open at the last page used")
        self.cb_lasttab.setToolTip("Ticked, the window opens at the page you had open last time.")
        st = _ui_settings()
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        if self.cb_lasttab.isChecked():
            try:
                self.tabs.setCurrentIndex(int(st.get('tab', 0)))
                self.views.setCurrentIndex(int(st.get('left_tab', 0)))
            except Exception:
                pass
        self.tabs.currentChanged.connect(lambda i: _ui_settings_save(tab=int(i)))
        self.views.currentChanged.connect(lambda i: _ui_settings_save(left_tab=int(i)))
        self.cb_lasttab.toggled.connect(lambda on: _ui_settings_save(remember_tab=bool(on)))
        brow.addWidget(self.cb_lasttab)
        brow.addWidget(b_close)
        lay.addLayout(brow)
        try:
            self.setMaximumWidth(900)
        except Exception:
            pass
        self.set_values(cur)
        self.fill_presets(select=st.get('last_preset'))
        self.cb_kind.currentIndexChanged.connect(self.changed)
        for s_ in self.w.values():
            s_.valueChanged.connect(self.redraw)
        for cb in (self.cb_iroof, self.cb_col, self.cb_roof, self.cb_val):
            cb.currentIndexChanged.connect(self.changed)
        for ck in (self.cb_fit, self.cb_brk, self.cb_holes, self.cb_ends, self.cb_flip, self.cb_fitwall, self.cb_flash,
                   self.cb_bfit, self.cb_bcols, self.cb_bval):
            ck.toggled.connect(self.changed)
        try:
            self.cb_preset.activated.connect(self.preset_picked)
        except Exception:
            self.cb_preset.currentIndexChanged.connect(self.preset_picked)
        b_save.clicked.connect(self.save_as)
        b_go.clicked.connect(lambda: self.tool.build(self))
        b_close.clicked.connect(self.close)
        self.changed()

    def toggle_info(self, on):
        self.info_box.setVisible(bool(on))
        try:
            self.adjustSize()
        except Exception:
            pass

    def builtin_names(self):
        return [n for n, _v in PRESETS]

    def preset_order(self):
        names = [n for n, _v in load_presets()]
        seen = []
        for n in names:
            if n not in seen:
                seen.append(n)
        order = [n for n in _ui_settings().get('preset_order', []) if n in seen]
        return order + [n for n in seen if n not in order]

    def move_preset(self, step):
        name = self.cb_preset.currentData()
        if not name:
            return
        order = self.preset_order()
        i = order.index(name)
        j = i + step
        if 0 <= j < len(order):
            order[i], order[j] = order[j], order[i]
            _ui_settings_save(preset_order=order)
            self.fill_presets(select=name)

    def fill_presets(self, select=None):
        self.cb_preset.blockSignals(True)
        self.cb_preset.clear()
        self.cb_preset.addItem("-- Custom --", None)
        built = self.builtin_names()
        for name in self.preset_order():
            self.cb_preset.addItem(name + ("  (built-in)" if name in built else ""), name)
        self._presets = dict(load_presets())
        for i in range(self.cb_preset.count()):
            if select and self.cb_preset.itemData(i) == select:
                self.cb_preset.setCurrentIndex(i)
        self.cb_preset.blockSignals(False)

    def preset_picked(self, *_):
        name = self.cb_preset.currentData()
        _ui_settings_save(last_preset=name or None)      # opens on this one next time
        if not name:
            return
        vals = dict(DEFAULTS)
        vals.update(self._presets.get(name, {}))
        self.set_values(vals)
        self.changed()

    def save_preset(self, *_):
        """Save: updates the preset you have open, with no typing. A built-in one (or none picked)
        asks for a name instead."""
        name = self.cb_preset.currentData()
        if name and name not in self.builtin_names():
            save_preset(str(name), self.values())
            self.fill_presets(select=name)
            b = self.btn_preset_save
            try:
                from PySide6.QtCore import QTimer
                b.setText("Saved")
                QTimer.singleShot(1500, lambda: b.setText("Save"))
            except Exception:
                pass
        else:
            self.save_as(prefill=(name + " (my copy)") if name else "")

    def save_as(self, *_, prefill=""):
        try:
            from PySide6.QtWidgets import QInputDialog, QLineEdit
            name, ok = QInputDialog.getText(self, PLUGIN_NAME, "Name for this preset:", QLineEdit.Normal,
                                            prefill or "")
        except Exception:
            return
        if not ok or not str(name).strip():
            return
        if str(name).strip() in self.builtin_names():
            QMessageBox.warning(self, PLUGIN_NAME, "That name is used by a built-in preset.")
            return
        safe = save_preset(str(name), self.values())
        self.fill_presets(select=safe)
        _ui_settings_save(last_preset=safe)

    def delete_preset(self, *_):
        name = self.cb_preset.currentData()
        if not name or name in self.builtin_names():
            QMessageBox.information(self, PLUGIN_NAME, "Pick one of your own presets to delete "
                                    "(built-in presets can't be deleted).")
            return
        if QMessageBox.question(self, PLUGIN_NAME, "Delete preset '%s'?" % name) != QMessageBox.Yes:
            return
        try:
            os.remove(os.path.join(PRESETS_DIR, name + ".json"))
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not delete it:\n%s" % e)
            return
        self.fill_presets()

    def open_folder(self, *_):
        try:
            os.makedirs(PRESETS_DIR, exist_ok=True)
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(PRESETS_DIR))
        except Exception as e:
            QMessageBox.information(self, PLUGIN_NAME, "Presets folder:\n%s\n\n(%s)" % (PRESETS_DIR, e))

    def set_values(self, cur):
        for k, s in self.w.items():
            if k in cur:
                s.setValue(float(cur[k]))
        for cb, key in ((self.cb_kind, 'kind'), (self.cb_iroof, 'island_roof'), (self.cb_col, 'col_style'),
                        (self.cb_bstyle, 'bracket_style'),
                        (self.cb_roof, 'roof'), (self.cb_val, 'valance')):
            for i in range(cb.count()):
                if cb.itemData(i) == cur.get(key):
                    cb.setCurrentIndex(i)
        for ck, key in ((self.cb_fit, 'fit_width'), (self.cb_brk, 'brackets'), (self.cb_holes, 'val_holes'),
                        (self.cb_ends, 'val_ends'), (self.cb_flip, 'flip'), (self.cb_fitwall, 'fit_wall'),
                        (self.cb_flash, 'flash'), (self.cb_bfit, 'bell_fit'), (self.cb_bcols, 'bell_cols'),
                        (self.cb_bval, 'bell_val')):
            ck.setChecked(bool(cur.get(key, DEFAULTS[key])))

    def redraw(self, *_):
        try:
            v = self.values()
            self.preview.set_values(v)
            self.sizes.set_values(v)
        except Exception:
            pass

    def changed(self, *_):
        v = self.values()
        kind = v['kind']
        isl = kind == 'island'
        bell = kind == 'bell'
        glazed = v['roof'] == 'glazed'
        on = {'depth': not isl, 'width': isl and not v['fit_width'], 'edge_back': isl and v['fit_width'],
              'h_back': kind == 'lean', 'h_front': not isl, 'h_centre': isl, 'island_pitch': isl,
              'col_set': not isl, 'z_off': not isl, 'wall_gap': not isl,
              'col_d': v['col_style'] not in TIMBER_STYLES + ('brick',), 'post_w': v['col_style'] in TIMBER_STYLES,
              'pier_w': v['col_style'] == 'brick', 'bracket': v['brackets'],
              'bracket_t': v['brackets'],
              'bar_w': glazed, 'bar_sp': glazed,
              'roll_sp': v['roof'] == 'lead', 'roll_d': v['roof'] == 'lead', 'rf_w': kind == 'ridge', 'rf_pitch': kind == 'ridge',
              'flash_t': kind == 'lean' and v['flash'], 'flash_up': kind == 'lean' and v['flash'],
              'flash_cover': kind == 'lean' and v['flash']}
        on['lean_sweep'] = kind == 'lean'
        if bell:
            # the bell roof uses its own tab, the columns (if on columns) and the lead or plain roof
            on = {k: False for k in on}
            for k in ('col_d', 'post_w', 'pier_w', 'bracket', 'bracket_t'):
                on[k] = v['bell_cols'] and {'col_d': v['col_style'] not in TIMBER_STYLES + ('brick',),
                                            'post_w': v['col_style'] in TIMBER_STYLES, 'pier_w': v['col_style'] == 'brick',
                                            'bracket': v['brackets'], 'bracket_t': v['brackets']}[k]
            on.update(h_centre=v['bell_cols'], roll_sp=v['roof'] == 'lead', roll_d=v['roof'] == 'lead')
        for k_ in ('bell_w', 'bell_d'):
            on[k_] = bell and not v['bell_fit']
        for k_ in ('bell_over', 'bell_h', 'bell_tw', 'bell_td', 'bell_sweep', 'bell_cap', 'bell_fascia'):
            on[k_] = bell
        on['bell_ncol'] = bell and v['bell_cols']
        # the same box sets the columns' height on a bell roof: say so
        try:
            if bell:
                self.labs['h_centre'].setText("G   Column height (bell)")
                tip = ("Bell roof on columns: how tall the columns are, platform to the underside of the "
                       "fascia. Tick 'On columns' on the Bell roof tab to use it.")
            else:
                self.labs['h_centre'].setText("G   Height at centre (island)")
                tip = "Island: the underside of the roof over the middle (the ridge, or the edges of a butterfly roof)."
            self.labs['h_centre'].setToolTip(tip)
            self.w['h_centre'].setToolTip(tip)
        except Exception:
            pass
        for k, ok in on.items():
            self.w[k].setEnabled(ok)
            self.labs[k].setEnabled(ok)
        try:
            used = {k: self.w[k].isEnabled() for k in self.w}
            used.update({k: ok for k, ok in on.items()})
            self.lbl_legend.setText(key_legend_html(used))
        except Exception:
            pass
        for wdg in (self.cb_bfit, self.cb_bcols, self.cb_bval):
            wdg.setEnabled(bell)
        self.tabs.setTabEnabled(4, bell)
        for wdg in (self.cb_iroof, self.lab_iroof, self.cb_fit):
            wdg.setEnabled(isl)
        self.cb_ends.setEnabled(kind == 'lean')
        self.cb_flash.setEnabled(kind == 'lean')
        self.cb_flip.setEnabled(not isl and not bell)
        self.cb_fitwall.setEnabled(not isl and not bell)
        self.redraw()

    def values(self):
        v = {k: float(s.value()) for k, s in self.w.items()}
        v.update(kind=self.cb_kind.currentData() or 'lean', island_roof=self.cb_iroof.currentData() or 'ridge',
                 col_style=self.cb_col.currentData() or 'castiron', roof=self.cb_roof.currentData() or 'plain',
                 bracket_style=self.cb_bstyle.currentData() or 'auto',
                 valance=self.cb_val.currentData() or 'dagger', fit_width=self.cb_fit.isChecked(),
                 brackets=self.cb_brk.isChecked(), val_holes=self.cb_holes.isChecked(),
                 val_ends=self.cb_ends.isChecked(), flip=self.cb_flip.isChecked(), flash=self.cb_flash.isChecked(),
                 fit_wall=self.cb_fitwall.isChecked(), bell_fit=self.cb_bfit.isChecked(),
                 bell_cols=self.cb_bcols.isChecked(), bell_val=self.cb_bval.isChecked())
        return v


# ---------------------------------------------------------------------------
# Placing it: the canopy's frame from the selected face
# ---------------------------------------------------------------------------
def canopy_frame(pts, v):
    """From a face's corners (world metres): (origin, X, Y, length mm, info). The canopy is
    built with x along X, y along Y, z up, in mm from the origin."""
    kind = v['kind']
    n = _newell(pts)
    upright = abs(n[2]) < 0.5
    if kind in ('lean', 'ridge'):
        if not upright:
            raise ValueError("A lean-to or ridge and furrow canopy goes on a wall: select the wall face it "
                             "runs along (an upright face).")
        nh = v_norm((n[0], n[1], 0.0))
        if v.get('flip'):
            nh = v_mul(nh, -1.0)
        X = v_cross(nh, Z)
        Y = nh
        xs = [v_dot(p, X) for p in pts]
        zb = min(p[2] for p in pts)
        x0, x1 = min(xs), max(xs)
        plane = v_dot(pts[0], Y)
        L = (x1 - x0) / SCALE
        start = x0
        if v['length'] > 0:
            start = (x0 + x1) / 2 - v['length'] * SCALE / 2
            L = v['length']
        O = v_add(v_add(v_mul(X, start), v_mul(Y, plane + v['wall_gap'] * SCALE)), (0.0, 0.0, 0.0))
        O = (O[0], O[1], zb + v['z_off'] * SCALE)
        # how much wall there is above the platform (to keep the canopy under its top)
        return O, X, Y, L, (max(p[2] for p in pts) - zb) / SCALE - v['z_off']
    # island: on top of the platform
    if upright or n[2] < 0:
        raise ValueError("An island canopy stands on the platform: select the platform's top face (a flat, "
                         "upward face).")
    k = max(range(len(pts)), key=lambda i: v_len(v_sub(pts[(i + 1) % len(pts)], pts[i])))
    e = v_sub(pts[(k + 1) % len(pts)], pts[k])
    X = v_norm((e[0], e[1], 0.0))
    Y = v_cross(Z, X)
    xs = [v_dot(p, X) for p in pts]
    ys = [v_dot(p, Y) for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    zt = max(p[2] for p in pts)
    L = (x1 - x0) / SCALE
    start = x0
    if v['length'] > 0:
        start = (x0 + x1) / 2 - v['length'] * SCALE / 2
        L = v['length']
    yc = (y0 + y1) / 2
    O = v_add(v_mul(X, start), v_mul(Y, yc))
    O = (O[0], O[1], zt)
    return O, X, Y, L, (y1 - y0) / SCALE


def map_solid(so, O, X, Y):
    def P(p):
        return (O[0] + (X[0] * p[0] + Y[0] * p[1]) * SCALE,
                O[1] + (X[1] * p[0] + Y[1] * p[1]) * SCALE,
                O[2] + p[2] * SCALE)
    return [([P(q) for q in outer], [[P(q) for q in h] for h in holes]) for outer, holes in so]


def fit_under_wall(v, avail):
    """Lowers a lean-to (or ridge and furrow) whose roof would stand above the top of the wall
    face it's on, so the roof's top meets the wall 25 mm below its top. Returns a note, or ""."""
    t = max(5.0, v['roof_t'])
    if v['kind'] == 'lean':
        top = max(v['h_front'], v['h_back']) + t
        if v.get('flash'):
            top += 0.5 + max(1.0, v.get('flash_up', 150.0))       # the flashing's upstand too
    else:
        rw = max(500.0, v['rf_w'])
        top = v['h_front'] + rw / 2 * math.tan(math.radians(max(5.0, min(60.0, v['rf_pitch'])))) + t * 1.2
    over = top - (avail - 25.0)
    if over <= 0:
        return ""
    if avail < 2300.0:
        raise ValueError("The wall face is only %.0f mm tall above the platform - too low for this canopy. "
                         "Select a taller wall, or untick 'Keep it under the top of the wall'." % avail)
    if v['kind'] == 'lean':
        # lowered as a whole, keeping its slope while the front stays at least 2 m up
        hb = max(v['h_front'], v['h_back']) - over
        v['h_front'] = min(hb, max(2000.0, v['h_front'] - over))
        v['h_back'] = hb
        return (" Lowered to fit under the top of the wall: B is now %.0f mm and C %.0f mm."
                % (v['h_back'], v['h_front']))
    v['h_front'] -= over
    return " Lowered to fit under the top of the wall: C is now %.0f mm." % v['h_front']


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))


# ---------------------------------------------------------------------------
# Tool
# ---------------------------------------------------------------------------
class StationCanopiesTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+C"
    description = ("Railway platform canopies - lean-to, island and ridge and furrow - on cast-iron columns "
                   "or timber posts, with dagger, rounded or fleur valancing.")
    _dialog = None
    _saved = None
    _errors = (0, None)
    _timber = False
    _val_names = None

    def on_activate(self, viewport):
        dlg = StationCanopiesTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.viewport = viewport
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        dlg = CanopyDialog(viewport, self, dict(DEFAULTS, **(StationCanopiesTool._saved or {})))
        StationCanopiesTool._dialog = dlg

        def closed(*_):
            StationCanopiesTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)  # eddy-window
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    def _picked(self, viewport):
        scene = getattr(viewport, 'scene', None)
        polys = []
        for f in selected_faces(scene) if scene is not None else []:
            pts = [_pos(p) for p in _items(getattr(f, 'vertices', None))]
            pts = [p for p in pts if p is not None]
            if len(pts) >= 3:
                polys.append(pts)
        return polys

    def build(self, dlg):
        v = dlg.values()
        StationCanopiesTool._saved = dict(v)
        polys = self._picked(dlg.viewport)
        kind = v['kind']
        note = ""
        try:
            if polys:
                O, X, Y, L, plat_w = canopy_frame(polys[0], v)
                if len(polys) > 1:
                    note = " (More than one face was selected: it's on the first.)"
            else:
                O, X, Y = (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)
                L = v['length'] if v['length'] > 0 else 6000.0
                plat_w = None
                note = " (Nothing was selected, so it's at the origin, %s.)" % (
                    "the wall along the x axis" if kind != 'island' else "along the x axis")
            if kind == 'bell':
                if v.get('bell_fit') and plat_w:
                    v['bell_w'] = L + 2 * v['bell_over']
                    v['bell_d'] = plat_w + 2 * v['bell_over']
                if not polys:
                    L = 0.0                           # centred on the origin
            elif L < 1000.0:
                raise ValueError("That face is only %.0f mm long - a canopy needs at least 1000 mm." % L)
            if kind == 'island' and v['fit_width'] and plat_w:
                v['width'] = max(1000.0, plat_w - 2 * v['edge_back'])
            if kind in ('lean', 'ridge') and v.get('fit_wall', True) and plat_w is not None:
                note = fit_under_wall(v, plat_w) + note
            parts, info = build_canopy(L, v)
        except ValueError as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, str(e))
            return
        parts = {k: [[map_solid(s, O, X, Y) for s in it] for it in its] for k, its in parts.items() if its}
        name = "Canopy - %s %.1f m" % (dict(KINDS)[kind].split(" (")[0].split(" /")[0].lower(),
                                                L / 1000.0)
        if kind == 'bell':
            name = "Bell-cast roof - %.1f x %.1f m" % (v['bell_w'] / 1000.0, v['bell_d'] / 1000.0)
        self._timber = {'timber': "Post", 'chamfer': "Post", 'brick': "Pier"}.get(v['col_style'], "")
        nv = len(parts.get('Valance', []))
        if kind == 'island':
            self._val_names = ["Valance - side 1", "Valance - side 2"]
        elif nv == 3:
            self._val_names = ["Valance - front", "Valance - end 1", "Valance - end 2"]
        else:
            self._val_names = ["Valance - front"]
        nf = self.add_to_scene(dlg.viewport, name, parts)
        if nf is None:
            return
        msg = ("Built a %.1f m %s canopy, %.1f m %s: %d %s, %d valance boards, %d faces." % (
            L / 1000.0, dict(KINDS)[kind].split(" (")[0].lower(), info['depth'] / 1000.0,
            "wide" if kind == 'island' else "deep", info['columns'],
            {'timber': "posts", 'chamfer': "posts", 'brick': "piers"}.get(v['col_style'], "columns"),
            info['boards'], nf)) + note
        if kind == 'bell':
            msg = ("Built a %.1f x %.1f m bell-cast roof, %.1f m rise%s%s, %d faces." % (
                v['bell_w'] / 1000.0, v['bell_d'] / 1000.0, v['bell_h'] / 1000.0,
                (", %d lead rolls" % info['rolls']) if info.get('rolls') else "",
                (" on %d columns" % info['columns']) if info['columns'] else "", nf)) + note
        msg += ("\nOne group '%s', with a group for each part, and inside each a group for every "
                "piece, so you can explode any piece out to print it." % name)
        if self._errors[0]:
            msg += "\n%d faces could not be made: %s" % self._errors
        dlg.lbl_report.setStyleSheet("color: %s;" % ("#b35900" if self._errors[0] else "#2e7d32"))
        dlg.lbl_report.setText(msg)

    def add_to_scene(self, viewport, name, parts):
        """One group for the canopy, holding a group for each kind of part (Columns, Brackets...),
        each holding one group per piece (Column 1, Column 2...), so any piece can be split
        off to print on its own."""
        stats = {'faces': 0, 'errors': 0, 'err': None}
        tol = 1e-4 * 0.001
        single = {'Columns': self._timber or "Column", 'Brackets': "Bracket", 'Beams': "Beam",
                  'Roof': "Roof", 'Glass': "Glass", 'Valance': "Valance", 'Flashing': "Flashing"}

        def mesh_of(solids):
            from core.mesh import Mesh
            mesh = Mesh()
            verts = {}

            def vx(p):
                k = (round(p[0] / tol), round(p[1] / tol), round(p[2] / tol))
                if k not in verts:
                    verts[k] = VertexWrapper(*p)
                return verts[k]
            for so in solids:
                if not so:
                    continue
                for outer, holes in so:
                    try:
                        if holes:
                            hs = [[vx(p) for p in h] for h in holes]
                            try:
                                mesh.add_face([vx(p) for p in outer], hs)
                            except TypeError:          # an older IngeTrazo: holes one by one
                                f_ = mesh.add_face([vx(p) for p in outer])
                                for h in hs:
                                    mesh.add_hole(f_, h)
                        else:
                            mesh.add_face([vx(p) for p in outer])
                        stats['faces'] += 1
                    except Exception as e:
                        stats['errors'] += 1
                        stats['err'] = e
            return mesh

        def leaf(Group, mesh, nm):
            try:
                g = Group(mesh, name=nm)
            except TypeError:
                g = Group(nm)
                g.mesh = mesh
            try:
                g.name = nm
            except Exception:
                pass
            g.component = False
            return g

        def holder(Group, nm, kids):
            g = Group(name=nm)
            if hasattr(g, 'adopt'):
                g.adopt(kids)
            else:
                g.children = kids
            g.component = False
            return g

        def mutate(scene):
            from core.group import Group
            cats = []
            for cat, items in parts.items():
                kids = []
                for i, it in enumerate(items):
                    nm = single.get(cat, cat) if len(items) == 1 else "%s %d" % (single.get(cat, cat), i + 1)
                    if cat == 'Valance' and self._val_names and len(self._val_names) == len(items):
                        nm = self._val_names[i]
                    elif cat in ('Roof', 'Glass') and len(items) > 1:
                        nm = "%s - %s %d" % (single.get(cat, cat), "side" if len(items) == 2 else "slope", i + 1)
                    kids.append(leaf(Group, mesh_of(it), nm))
                if len(kids) == 1 and cat in ('Roof', 'Glass', 'Flashing'):
                    cats.append(kids[0])
                else:
                    cats.append(holder(Group, "%s (%d)" % (cat, len(kids)), kids))
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be made (%s)." % stats['err'])
            top = holder(Group, name, cats)
            _ed3d_organise(scene, top)
            scene.groups.append(top)
        try:
            viewport.history.execute(SnapshotImport(mutate))
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add it:\n%s" % e)
            return None
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        self._errors = (stats['errors'], stats['err'])
        return stats['faces']

def run(viewport=None):
    StationCanopiesTool().on_activate(viewport)


# ---- Fit the window on small screens (laptops) -------------------------------------------
# If one of this plugin's windows is taller (or wider) than the screen, everything in it goes
# into a scrolling area and the window is made to fit the screen, so the buttons at the bottom
# can always be reached. On a big enough screen nothing changes.
# (For testing: a file called ed3d_small_screen_test.txt beside the plugins, holding a height
# such as 700, makes the plugins act as if the screen were only that tall.)
def _ed3d_fit_install(_ns):
    try:
        from PySide6.QtCore import QTimer
        from PySide6.QtWidgets import QWidget, QMainWindow, QScrollArea, QFrame, QVBoxLayout
        from PySide6.QtGui import QGuiApplication
    except Exception:
        return
    import os as _os
    _test = _os.path.join(_os.path.dirname(_os.path.abspath(_ns.get("__file__", "") or ".")),
                          "ed3d_small_screen_test.txt")

    def _room(w):
        scr = None
        try:
            scr = w.screen()
        except Exception:
            scr = None
        if scr is None:
            scr = QGuiApplication.primaryScreen()
        if scr is None:
            return None
        g = scr.availableGeometry()
        if _os.path.exists(_test):
            try:
                with open(_test) as f:
                    h = int((f.read().strip() or "700").split()[0])
            except Exception:
                h = 700
            g.setHeight(min(g.height(), max(300, h)))
        return g

    def _fit(w):
        try:
            if w is None or not w.isWindow() or not w.isVisible() or isinstance(w, QMainWindow):
                return
            if w.property("_ed3d_fitting"):
                return
            g = _room(w)
            if g is None:
                return
            fr = w.frameGeometry()
            deco_h = max(0, fr.height() - w.height())
            deco_w = max(0, fr.width() - w.width())
            maxh = g.height() - deco_h - 6
            maxw = g.width() - deco_w - 6
            too_big = w.height() > maxh or w.width() > maxw
            off = fr.top() < g.top() or fr.bottom() > g.bottom() or fr.left() < g.left() or fr.right() > g.right()
            if not too_big and not off:
                return
            w.setProperty("_ed3d_fitting", True)
            try:
                if too_big and not w.property("_ed3d_scrolled") and w.layout() is not None:
                    old_w = w.width()
                    inner = QWidget()
                    inner.setLayout(w.layout())          # moves everything into the scrolling part
                    sa = QScrollArea()
                    sa.setWidgetResizable(True)
                    sa.setFrameShape(QFrame.NoFrame)
                    sa.setWidget(inner)
                    outer = QVBoxLayout(w)
                    outer.setContentsMargins(0, 0, 0, 0)
                    outer.addWidget(sa)
                    w.setProperty("_ed3d_scrolled", True)
                    w.setMinimumSize(200, 150)
                    w.setMaximumSize(16777215, 16777215)
                    inner.adjustSize()
                    want = inner.sizeHint()
                    least = inner.minimumSizeHint()
                    bar = sa.verticalScrollBar().sizeHint().width() + 6
                    need_w = max(old_w, want.width() + bar, least.width() + bar)
                    w.resize(min(need_w, maxw), min(max(want.height(), 150), maxh))
                    QTimer.singleShot(0, lambda: sa.horizontalScrollBar().setValue(0))
                elif too_big:
                    w.setMinimumSize(min(w.minimumWidth(), maxw), min(w.minimumHeight(), maxh))
                    w.resize(min(w.width(), maxw), min(w.height(), maxh))
                fr = w.frameGeometry()
                x = max(g.left(), min(fr.left(), g.right() + 1 - fr.width()))
                y = max(g.top(), min(fr.top(), g.bottom() + 1 - fr.height()))
                if (x, y) != (fr.left(), fr.top()):
                    w.move(x, y)
            finally:
                w.setProperty("_ed3d_fitting", False)
        except Exception:
            pass

    def _later(w):
        try:
            QTimer.singleShot(0, lambda: _fit(w))
        except Exception:
            pass

    mod = _ns.get("__name__")
    for _cls in list(_ns.values()):
        try:
            if not (isinstance(_cls, type) and issubclass(_cls, QWidget)) or issubclass(_cls, QMainWindow):
                continue
            if getattr(_cls, "__module__", None) != mod or _cls.__dict__.get("_ed3d_fit_done"):
                continue
            _old_show = _cls.showEvent
            _old_resize = _cls.resizeEvent

            def showEvent(self, ev, _o=_old_show):
                _o(self, ev)
                _later(self)

            def resizeEvent(self, ev, _o=_old_resize):
                _o(self, ev)
                if self.isWindow() and not self.property("_ed3d_fitting"):
                    _later(self)

            _cls.showEvent = showEvent
            _cls.resizeEvent = resizeEvent
            _cls._ed3d_fit_done = True
        except Exception:
            pass


_ed3d_fit_install(globals())
