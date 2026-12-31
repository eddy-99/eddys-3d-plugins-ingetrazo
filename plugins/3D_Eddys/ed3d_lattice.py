# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Lattice & Framework for IngeTrazo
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
3D Lattice & Framework - open steelwork (and timber) of every sort, ready to print, for any scale.

  From my model   Join two faces you've drawn (big square to small square, square to round, any two), fill a face with
                  lattice or mesh, or follow a line you draw, corners and all.
  Frames          Square, triangle and round, in angle iron, square tube, round tube or timber.
  Tapered         Big end to small end, to a point, or with one edge kept straight.
  Crane jibs      Thin at the ends and full in the middle, tower crane masts and jibs, derrick masts.
  Towers          Spread legs, water tower legs, wind pumps, floodlights, lattice posts.
  Girders         Zigzag, N, X, K, close criss-cross, arched, box girders and brackets.

Built three ways: real steelwork with every bar made, one clean piece with no overlaps, or flat sides to print and glue.
Everything is built full size (real mm) - Scale Studio takes it down to your scale. Ctrl+Shift+F.
"""

import os
import json
import math
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QDoubleSpinBox, QComboBox, QCheckBox,
    QPushButton, QLabel, QMessageBox, QWidget, QInputDialog, QTabWidget, QLineEdit
)

PLUGIN_NAME = "3D Lattice & Framework"
VERSION = "2.1"           # 2.1: Z scale (1:220) added to the scale lists; 2.0: electricity pylons, and a power line with pylons and wires along a line you draw; 1.9: Thicken to print: you say how many lines wide and how many layers high thin parts are; 1.8: pieces laid out are marked so 3D Scale Studio leaves them that way up; 1.7: no more gaps filled in: three buttons on Start here for putting lattice on something you've drawn, and the one for what you've picked in the model lights up; K is now K bracing; IngeTrazo can miss some of the gaps in a face with a lot of them, so those faces go in already cut up (the cuts are hidden); 1.6: Lay out the pieces picks them in your model, so 3D Scale Studio gets them straight away; the button that matches the Preview is green; Build it up carries its flat pieces with it, so 3D Scale Studio (1.52 on) lays them out for you; 1.4: Start here asks resin or filament, and real or scale sizes, first; Build it up or Lay out the pieces; click a line or a face to pick it, and it says when it's got it; the Preview shows it on your line; formers worked out for jibs and towers, and from a line you've drawn; 1.3: starts off as flat pieces for filament printers; round frames unroll into a flat strip, with a former to bend it round if you want one; long sides (jibs, spread towers, arches) in one piece; formers for any curve or angle; 1.2: "Type sizes in" - real-world mm or model mm at your scale; 1.1: the Sizes page only shows the few that matter, with More choices for the rest; a square one stays square when you change its width; 1.0: first version - frames, tapers, crane jibs, towers and girders; join two faces, fill a face, follow a line
SCALE = 0.001             # IngeTrazo stores metres; everything is worked out in real-world mm
PRESET_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Lattice and Framework")
UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_lattice.json")
NOT_WALL_KEY = "ed3d_not_wall"      # read by 3D Brick & Block Studio: pieces that get no walling
MM = " mm"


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


# The paint for each kind of piece: key -> (material name, colour). Set from the Colours page.
PAINT = {'steel': ("Uprights", (128, 132, 138)), 'bars': ("Bars", (150, 154, 159)), 'timber': ("Timber", (165, 125, 80)), 'insul': ("Insulators", (112, 62, 40)), 'wire': ("Wires", (70, 72, 76))}
STEELS = [("Mid grey (shows the detail)", 'grey', (128, 132, 138)), ("Black", 'black', (45, 45, 48)), ("Dark green", 'green', (35, 80, 55)),
          ("Maroon", 'maroon', (110, 35, 40)), ("Red oxide", 'oxide', (150, 65, 50)), ("Crane yellow", 'yellow', (235, 185, 40)), ("Orange", 'orange', (215, 110, 40)),
          ("Red", 'red', (180, 40, 38)), ("White", 'white', (238, 238, 234)), ("Silver / galvanised", 'silver', (188, 192, 196)), ("Blue", 'blue', (50, 85, 140)),
          ("Light stone", 'stone', (205, 190, 150)), ("Rusty", 'rust', (125, 75, 50))]
BARC_ = [("Same as the uprights", 'same', None)] + STEELS
TIMBERS = [("New pine", 'pine', (205, 165, 105)), ("Brown", 'brown', (165, 125, 80)), ("Creosoted", 'creosote', (95, 68, 48)), ("Weathered grey", 'grey', (160, 152, 140)),
           ("Painted white", 'white', (240, 240, 236)), ("Oak", 'oak', (150, 110, 65))]


# ---------------------------------------------------------------------------
# Vectors (plain tuples)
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


def v_lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def rotate(v, axis, ang):
    c, s = math.cos(ang), math.sin(ang)
    return v_add(v_add(v_mul(v, c), v_mul(v_cross(axis, v), s)), v_mul(axis, v_dot(axis, v) * (1 - c)))


def rot_between(a, b):
    ax = v_cross(a, b)
    s = v_len(ax)
    c = max(-1.0, min(1.0, v_dot(a, b)))
    if s < 1e-12:
        if c > 0:
            return None
        p = (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 1.0, 0.0)
        return v_norm(v_cross(a, p)), math.pi
    return v_mul(ax, 1.0 / s), math.atan2(s, c)


X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def perp_up(T, want=Z):
    """A unit vector square to T, as near to `want` as it can be."""
    u = v_sub(want, v_mul(T, v_dot(want, T)))
    if v_len(u) < 1e-6:
        for alt in (X, Y, Z):
            u = v_sub(alt, v_mul(T, v_dot(alt, T)))
            if v_len(u) > 1e-3:
                break
    return v_norm(u)


def _newell(pts):
    nx = ny = nz = 0.0
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return (nx, ny, nz)


class Solid:
    """The faces of one closed solid; each face carries the paint it gets."""

    def __init__(self, paint='pipe'):
        self.faces = []            # (points, paint key)
        self.plates = []           # flat faces with gaps in: (outline, gaps, the same cut into triangles for the preview, paint key)
        self.paint = paint

    def add(self, pts, paint=None):
        out = []
        for p in pts:
            if not out or v_len(v_sub(p, out[-1])) > 1e-7:
                out.append(tuple(p))
        while len(out) > 1 and v_len(v_sub(out[0], out[-1])) <= 1e-7:
            out.pop()
        if len(out) >= 3 and v_len(_newell(out)) > 1e-12:
            self.faces.append((out, paint or self.paint))

    def volume(self):
        v = 0.0
        loops = [(p, 0) for p, _ in self.faces] + [(q, 0) for o, hs, _t, _c in self.plates for q in [o] + hs]
        for pts, _ in loops:
            for j in range(1, len(pts) - 1):
                v += v_dot(pts[0], v_cross(pts[j], pts[j + 1]))
        return v / 6.0

    def fix(self):
        if self.volume() < 0:
            self.faces = [(list(reversed(p)), c) for p, c in self.faces]
            self.plates = [(list(reversed(o)), [list(reversed(h)) for h in hs], [list(reversed(q)) for q in ts], c) for o, hs, ts, c in self.plates]
        return self

    def mapped(self, fn):
        s = Solid(self.paint)
        s.faces = [([fn(p) for p in pts], c) for pts, c in self.faces]
        if self.plates:
            s.plates = [([fn(p) for p in o], [[fn(p) for p in h] for h in hs], [[fn(p) for p in q] for q in ts], c) for o, hs, ts, c in self.plates]
        return s.fix()

    def painted(self, paint):
        self.paint = paint
        self.faces = [(p, paint) for p, _c in self.faces]
        return self


def drawn(so):
    """Every face as the preview needs it: [(points, paint key)]."""
    return so.faces + [(q, c) for _o, _h, ts, c in so.plates for q in ts] if so.plates else so.faces


def frame_fn(origin, ex, ey, ez):
    """Local (x, y, z) -> the model, on the axes given."""
    def fn(p):
        return (origin[0] + ex[0] * p[0] + ey[0] * p[1] + ez[0] * p[2],
                origin[1] + ex[1] * p[0] + ey[1] * p[1] + ez[1] * p[2],
                origin[2] + ex[2] * p[0] + ey[2] * p[1] + ez[2] * p[2])
    return fn


# ---------------------------------------------------------------------------
# Sweeping a round (or n-sided) section along a path, its size changing point by point
# ---------------------------------------------------------------------------
def _frames(path, up0, closed=False):
    N = len(path)
    if closed:
        T = [v_norm(v_sub(path[(k + 1) % N], path[k])) for k in range(N)]
    else:
        T = [v_norm(v_sub(path[k + 1], path[k])) for k in range(N - 1)]
    up = perp_up(T[0], up0 or Z)
    ups = [up]
    for k in range(1, len(T)):
        r = rot_between(T[k - 1], T[k])
        up = rotate(up, r[0], r[1]) if r else up
        up = v_norm(v_sub(up, v_mul(T[k], v_dot(up, T[k]))))
        ups.append(up)
    lefts = [v_cross(ups[k], T[k]) for k in range(len(T))]
    return T, ups, lefts


SMOOTH = [1.0]          # 1.6: 'Smoother round parts' - more sides on everything round (not nuts or 8-sided things)


def _sm(n):
    n = int(n)
    return n if n < 10 or SMOOTH[0] <= 1.0 else min(96, int(round(n * SMOOTH[0])))


def sweep(path, radii, paints=None, up0=None, n=24, bore=None, closed=False, paint='pipe', phase=None,
          end_paints=None):
    """A solid swept along path: at each point a ring of n sides, radius radii[j] (0 = a point).
    paints: the paint of each stretch between points. bore: a round hole right through (hollow pipe).
    closed: the path is a loop (a ring)."""
    n = _sm(n)
    N = len(path)
    if N < 2:
        return Solid(paint)
    paints = paints or [paint] * (N if closed else N - 1)
    T, ups, lefts = _frames(path, up0, closed)
    ph = (math.pi / n) if phase is None else phase
    circ = [(math.cos(ph + 2 * math.pi * i / n), math.sin(ph + 2 * math.pi * i / n)) for i in range(n)]

    def rings_for(rad):
        rings = []
        for j in range(N):
            if closed:
                kp, k = (j - 1) % N, j
                mitre = True
            else:
                kp = j - 1 if j > 0 else 0
                k = min(j, N - 2)
                mitre = 0 < j < N - 1
            r = rad[j]
            ring = []
            for a, b in circ:
                if mitre:
                    o = v_add(v_mul(lefts[kp], a * r), v_mul(ups[kp], b * r))
                    m = v_norm(v_add(T[kp], T[k]))
                    lam = -v_dot(o, m) / (v_dot(T[kp], m) or 1e-12)
                    ring.append(v_add(v_add(path[j], o), v_mul(T[kp], lam)))
                else:
                    ring.append(v_add(path[j], v_add(v_mul(lefts[k], a * r), v_mul(ups[k], b * r))))
            rings.append(ring)
        return rings
    sol = Solid(paint)
    outer = rings_for(radii)
    inner = None
    if bore:
        inner = rings_for([min(bore, r * 0.95) if r > 1e-6 else bore for r in radii])
    spans = range(N) if closed else range(N - 1)
    for k in spans:
        k2 = (k + 1) % N
        r0, r1 = outer[k], outer[k2]
        for i in range(n):
            j = (i + 1) % n
            sol.add([r0[i], r0[j], r1[j], r1[i]], paints[k])
        if inner:
            q0, q1 = inner[k], inner[k2]
            for i in range(n):
                j = (i + 1) % n
                sol.add([q1[i], q1[j], q0[j], q0[i]], paints[k])
    if not closed:
        ep = end_paints or (paints[0], paints[-1])
        if inner:
            for i in range(n):
                j = (i + 1) % n
                sol.add([outer[0][j], outer[0][i], inner[0][i], inner[0][j]], ep[0])
                sol.add([outer[-1][i], outer[-1][j], inner[-1][j], inner[-1][i]], ep[1])
        else:
            sol.add(list(reversed(outer[0])), ep[0])
            sol.add(list(outer[-1]), ep[1])
    return sol.fix()


def revolve(stations, axis_from=(0, 0, 0), axis=X, n=24, paint='pipe', up0=None, phase=None):
    """A solid of revolution: stations = [(distance along the axis, radius), ...] (radius 0 = a point).
    Two stations at the same distance make a step."""
    n = _sm(n)
    pts, rad = [], []
    last = None
    way = 1.0 if stations[-1][0] >= stations[0][0] else -1.0
    for x, r in stations:
        if last is not None and abs(x - last) < 1e-6:
            x = last + 0.02 * way
        pts.append(v_add(axis_from, v_mul(axis, x)))
        rad.append(max(0.0, r))
        last = x
    return sweep(pts, rad, up0=up0, n=n, paint=paint, phase=phase)


THICK = [0.0]       # the thinnest a rod may be (radius, mm): set from 'Thicken thin parts' at each build


def thk(r):
    return max(r, THICK[0])


def cyl(a, b, r, n=16, paint='pipe', up0=None, phase=None):
    n = _sm(n)
    r = thk(r)
    return sweep([a, b], [r, r], n=n, paint=paint, up0=up0, phase=phase)


def box(x0, x1, y0, y1, z0, z1, paint='wood'):
    sol = Solid(paint)
    p = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        sol.add([p[i] for i in f])
    return sol.fix()


def box_c(c, sx, sy, sz, paint='wood'):
    return box(c[0] - sx / 2, c[0] + sx / 2, c[1] - sy / 2, c[1] + sy / 2, c[2] - sz / 2, c[2] + sz / 2, paint)


def extrude(poly, d0, d1, axes='xzy', paint='wood'):
    """A flat outline poly [(p, q)] pushed out from d0 to d1. axes: which model axes p, q and the
    depth run along ('xzy' = p along x, q up z, depth along y)."""
    ix = {'x': 0, 'y': 1, 'z': 2}

    def pt(p, q, d):
        out = [0.0, 0.0, 0.0]
        out[ix[axes[0]]] = p
        out[ix[axes[1]]] = q
        out[ix[axes[2]]] = d
        return tuple(out)
    sol = Solid(paint)
    n = len(poly)
    sol.add([pt(p, q, d0) for p, q in poly])
    sol.add([pt(p, q, d1) for p, q in reversed(poly)])
    for i in range(n):
        (p0, q0), (p1, q1) = poly[i], poly[(i + 1) % n]
        sol.add([pt(p1, q1, d0), pt(p0, q0, d0), pt(p0, q0, d1), pt(p1, q1, d1)])
    return sol.fix()


SIDES = [16]          # how round round things are: set from 'Roundness' at each build
HIGH = [0.0]          # how high the thinnest part of a flat piece prints (mm): 0 = the same as it's wide
WALL = [0.0]          # the thinnest a plate, board or string may be (mm): set from 'Thicken plates and boards'


def nr():
    return SIDES[0]


def sq(a, b, w, h=None, paint='wood'):
    """A square (or w x h) bar from a to b, its h side kept upright."""
    h = h or w
    d = v_norm(v_sub(b, a))
    up = perp_up(d)
    side = v_cross(up, d)
    w2, h2 = max(w, 2 * THICK[0]) / 2.0, max(h, 2 * THICK[0]) / 2.0
    pts0 = [v_add(a, v_add(v_mul(side, sx * w2), v_mul(up, sy * h2))) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    pts1 = [v_add(p, v_sub(b, a)) for p in pts0]
    sol = Solid(paint)
    sol.add(list(reversed(pts0)))
    sol.add(pts1)
    for i in range(4):
        j = (i + 1) % 4
        sol.add([pts0[i], pts0[j], pts1[j], pts1[i]])
    return sol.fix()


def slab(poly, z0, z1, paint='wood'):
    """A flat outline (in plan) from z0 up to z1."""
    return extrude(poly, z0, z1, axes='xyz', paint=paint)


def moved(sols, d):
    return [so.mapped(lambda p: (p[0] + d[0], p[1] + d[1], p[2] + d[2])) for so in sols]


def scaled(sols, s):
    return [so.mapped(lambda p: (p[0] * s, p[1] * s, p[2] * s)) for so in sols]


# ---------------------------------------------------------------------------
# Lattice: a frame is a set of corner lines (the uprights) with a pattern of bars down each side
# ---------------------------------------------------------------------------
NOTES = []               # what the last item built came to, shown under the Preview


def note_(t):
    if t not in NOTES:
        NOTES.append(t)


def skin(profiles, paint='steel', caps=True):
    """A solid through a run of outlines, each with the same number of points. Twisted faces are cut in two."""
    so = Solid(paint)
    n = len(profiles[0])
    for A, B in zip(profiles, profiles[1:]):
        for i in range(n):
            j = (i + 1) % n
            q = [A[i], A[j], B[j], B[i]]
            nn = v_norm(v_cross(v_sub(q[1], q[0]), v_sub(q[2], q[0])))
            if abs(v_dot(nn, v_sub(q[3], q[0]))) < 1e-3 or v_len(nn) < 0.5:
                so.add(q)
            else:
                so.add([q[0], q[1], q[2]])
                so.add([q[0], q[2], q[3]])
    if caps:
        so.add(list(reversed(profiles[0])))
        so.add(profiles[-1])
    return so.fix()


def bar(a, b, n, kind, w, t, off, paint='steel'):
    """One bar from a to b lying in a side whose outward direction is n. w: its width in the side. t: its thickness.
    off: how far its middle is from the line (a to b), outwards."""
    d = v_norm(v_sub(b, a))
    if v_len(v_sub(b, a)) < 1.0:
        return None
    n = v_norm(v_sub(n, v_mul(d, v_dot(n, d))))
    s = v_cross(n, d)
    a, b = v_add(a, v_mul(n, off)), v_add(b, v_mul(n, off))
    if kind == 'round':
        r = max(w / 2.0, THICK[0])
        return sweep([a, b], [r, r], n=max(8, SIDES[0] // 2), paint=paint, up0=n)
    if kind in ('sq', 'timber'):
        t = w
    w2, t2 = w / 2.0, t / 2.0
    if kind == 'angle':
        th = max(min(t, w * 0.45), WALL[0])                         # one leg flat on the side, the other standing in
        P = [(-w2, t2), (w2, t2), (w2, t2 - th), (-w2 + th, t2 - th), (-w2 + th, t2 - w), (-w2, t2 - w)]
    else:
        P = [(-w2, -t2), (w2, -t2), (w2, t2), (-w2, t2)]
    at = lambda c: [v_add(c, v_add(v_mul(s, x), v_mul(n, y))) for x, y in P]
    return skin([at(a), at(b)], paint)


def corner_dirs(ring, k, T):
    """The two ways the legs of a corner point: along the side after it, and along the side before it."""
    K = len(ring)
    a = v_norm(v_sub(ring[(k + 1) % K], ring[k]))
    if K == 2:
        return a, v_norm(v_cross(T, ring_dir(ring)))
    return a, v_norm(v_sub(ring[k - 1], ring[k]))


def inward(ring, k, T, a, b):
    """The way in from a corner, half way between its two sides. A point part way along a straight side counts as a corner
    too (a square joined to a circle has those), and there it's straight in from the side."""
    if v_dot(a, b) > -0.97:
        return v_norm(v_add(a, b))
    m = v_norm(v_cross(T, a))
    mid = v_mul((sum(p[0] for p in ring), sum(p[1] for p in ring), sum(p[2] for p in ring)), 1.0 / len(ring))
    return m if v_dot(m, v_sub(mid, ring[k])) >= 0 else v_mul(m, -1.0)


def ring_dir(ring):
    return v_norm(v_sub(ring[1], ring[0]))


def upright(rings, Ts, k, kind, c, t, paint):
    """One corner of the frame, all the way along."""
    K = len(rings[0])
    if kind == 'round':
        r = max(c / 2.0, THICK[0])
        pts = [work_point(R, k, T, kind, c) for R, T in zip(rings, Ts)]
        return sweep(pts, [r] * len(pts), n=max(8, SIDES[0]), paint=paint, up0=perp_up(v_norm(v_sub(pts[1], pts[0]))))
    prof = []
    for R, T in zip(rings, Ts):
        p = R[k]
        a, b = corner_dirs(R, k, T)
        if K == 2:
            if kind == 'flat':
                L = [(-t / 2, 0), (t / 2, 0), (t / 2, c), (-t / 2, c)]
            elif kind == 'angle':                                   # two angles back to back
                L = [(-c / 2, 0), (c / 2, 0), (c / 2, t), (t / 2, t), (t / 2, c), (-t / 2, c), (-t / 2, t), (-c / 2, t)]
            else:
                L = [(-c / 2, 0), (c / 2, 0), (c / 2, c), (-c / 2, c)]
            prof.append([v_add(p, v_add(v_mul(b, x), v_mul(a, y))) for x, y in L])
            continue
        cs = max(-0.999, min(0.999, v_dot(a, b)))
        sn = math.sqrt(1.0 - cs * cs)
        if kind in ('sq', 'timber'):
            if abs(cs) < 0.3:
                prof.append([p, v_add(p, v_mul(a, c)), v_add(p, v_mul(v_add(a, b), c)), v_add(p, v_mul(b, c))])
            else:
                m = inward(R, k, T, a, b)
                q = v_cross(T, m)
                o = work_point(R, k, T, kind, c)
                h = c / 2.0
                prof.append([v_add(o, v_add(v_mul(m, x * h), v_mul(q, y * h))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        else:                                                       # angle iron, heel outwards
            ap = v_norm(v_sub(b, v_mul(a, cs)))
            bp = v_norm(v_sub(a, v_mul(b, cs)))
            inn = v_add(p, v_mul(v_add(a, b), t / sn))
            if cs < -0.97:                                          # part way along a straight side: a flat strip
                ap = bp = inward(R, k, T, a, b)
                inn = v_add(p, v_mul(ap, t))
            prof.append([p, v_add(p, v_mul(a, c)), v_add(p, v_add(v_mul(a, c), v_mul(ap, t))), inn,
                         v_add(p, v_add(v_mul(b, c), v_mul(bp, t))), v_add(p, v_mul(b, c))])
    return skin(prof, paint)


def work_point(R, k, T, kind, c, way=None):
    """Where the bars meet a corner. way: +1 for the side after it, -1 for the side before (angle iron: down the middle of
    that leg). For tubes and square bars it's the middle of the upright."""
    K = len(R)
    p = R[k]
    if K == 2:
        return v_add(p, v_mul(v_norm(v_sub(R[1 - k], p)), c / 2.0 if kind != 'angle' else c * 0.55))
    a, b = corner_dirs(R, k, T)
    if kind in ('angle', 'flat'):
        return v_add(p, v_mul(a if way == 1 else b, c / 2.0))
    m = inward(R, k, T, a, b)
    half = math.sqrt(max(1e-6, (1.0 - v_dot(a, b)) / 2.0))           # sine of half the corner
    return v_add(p, v_mul(m, c / 2.0 / half))


PATTERNS = [("Zigzag", 'zig'), ("Zigzag with cross bars", 'zigv'), ("X in every bay", 'x'), ("X with no cross bars", 'xo'),
            ("N (all leaning one way)", 'n'), ("N, mirrored in the middle", 'nn'), ("K bracing (two bars make a K)", 'k'),
            ("Close criss-cross lattice", 'close'), ("Cross bars only (ladder)", 'rungs')]


def stations(L, w0, w1, pitch, even):
    """Where the bays start and finish along a stretch. even: they get shorter as it tapers, so the bars keep their angle."""
    n = max(1, int(round(L / pitch)))
    if even and abs(w0 - w1) > 0.05 * max(w0, w1) and min(w0, w1) > 1.0:
        big, small = max(w0, w1), min(w0, w1)
        first = big - (big - small) * min(0.9, pitch / L)
        n = max(1, min(400, int(round(math.log(small / big) / math.log(first / big)))))
        s = [(big - big * (small / big) ** (i / n)) / (big - small) * L for i in range(n + 1)]
        if w0 < w1:
            s = [L - x for x in reversed(s)]
        s[0], s[-1] = 0.0, L
        return s
    return [L * i / n for i in range(n + 1)]


def pattern_lines(st, pat, k, span, spans, across=1):
    """The bars down one side of a stretch: [(u0, s0, u1, s1, family, bay or None)] - u is 0 at one upright and 1 at the next,
    s how far along - and where the cross bars go. Next-door sides are staggered so the bars meet at the corners."""
    n = len(st) - 1
    out, cross = [], []
    if pat in ('zigv', 'x', 'n', 'nn', 'k', 'rungs'):
        cross = list(range(1, n))
    for i in range(n):
        s0, s1 = st[i], st[i + 1]
        odd = (i + k) % 2
        if pat in ('zig', 'zigv'):
            out.append((odd, s0, 1 - odd, s1, 0, None))
        elif pat in ('x', 'xo'):
            out.append((0, s0, 1, s1, 0, None))
            out.append((1, s0, 0, s1, 1, None))
        elif pat == 'n':
            out.append((k % 2, s0, 1 - k % 2, s1, 0, None))
        elif pat == 'nn':
            back = i >= n / 2.0 if spans == 1 else (span * n + i) >= spans * n / 2.0
            a = (k + (1 if back else 0)) % 2
            out.append((a, s0, 1 - a, s1, 0, None))
        elif pat == 'k':
            out.append((0, s0, 0.5, s1, 0, i))
            out.append((1, s0, 0.5, s1, 0, i))
    if pat == 'close':
        L, m = st[-1], max(1, across)
        p = L / n
        for i in range(1 - m, n):
            out.append((0, i * p, 1, (i + m) * p, 0, None))
            out.append((1, i * p, 0, (i + m) * p, 1, None))
    return out, cross


class Frame:
    """The shape of a frame: corner points at each end of each straight stretch."""

    def __init__(self, rings, axes, closed=True, pitch=1000.0, even=True):
        self.rings = rings                                          # [[corner points]]
        self.K = len(rings[0])
        self.closed = closed and self.K > 2
        self.sides = self.K if self.closed else 1
        self.T = axes                                               # the way each stretch runs
        self.pitch, self.even = pitch, even

    def ring_T(self, i):
        if i == 0:
            return self.T[0]
        if i == len(self.rings) - 1:
            return self.T[-1]
        return v_norm(v_add(self.T[i - 1], self.T[i]))

    def centre(self, i):
        R = self.rings[i]
        return v_mul(tuple(sum(p[q] for p in R) for q in range(3)), 1.0 / len(R))

    def stretch(self, i):
        A, B = self.rings[i], self.rings[i + 1]
        L = v_len(v_sub(self.centre(i + 1), self.centre(i)))
        wide = lambda R: max(v_len(v_sub(R[(k + 1) % self.K], R[k])) for k in range(self.sides))
        return L, wide(A), wide(B)


def outward(fr, i, k):
    """Out from side k of stretch i."""
    A, B = fr.rings[i], fr.rings[i + 1]
    k2 = (k + 1) % fr.K
    m0, m1 = v_lerp(A[k], A[k2], 0.5), v_lerp(B[k], B[k2], 0.5)
    ac = v_add(v_sub(A[k2], A[k]), v_sub(B[k2], B[k]))
    n = v_norm(v_cross(ac, v_sub(m1, m0)))
    if fr.K > 2:
        c = v_lerp(fr.centre(i), fr.centre(i + 1), 0.5)
        if v_dot(n, v_sub(v_lerp(m0, m1, 0.5), c)) < 0:
            n = v_mul(n, -1.0)
    return n


def clip_ends(p, q, c0, T0, c1, T1):
    """Cuts a line off at the ends of its stretch."""
    for c, T, way in ((c0, T0, 1.0), (c1, T1, -1.0)):
        dp, dq = v_dot(v_sub(p, c), T) * way, v_dot(v_sub(q, c), T) * way
        if dp < -1e-6 and dq < -1e-6:
            return None
        if dp < -1e-6:
            p = v_lerp(p, q, dp / (dp - dq))
        elif dq < -1e-6:
            q = v_lerp(q, p, dq / (dq - dp))
    return (p, q) if v_len(v_sub(q, p)) > 1.0 else None


def sizes_of(v):
    c = max(v['chord'], 2 * THICK[0])
    b = max(v['barw'], 2 * THICK[0])
    t = max(v['ct'], WALL[0])
    tb = max(v['bt'], WALL[0])
    return c, b, min(t, c * 0.45), tb


def build_real(fr, v):
    """Every bar a shape of its own, as it was really made."""
    c, b, t, tb = sizes_of(v)
    ck, bk = v['chordkind'], v['barkind']
    if ck == 'flat' and fr.K > 2:
        ck = 'angle'
    pc, pb = v['_paint']
    nR = len(fr.rings)
    Ts = [fr.ring_T(i) for i in range(nR)]
    ups = [upright(fr.rings, Ts, k, ck, c, t, pc) for k in range(fr.K)]
    bars, plates = [], []
    thin = ck in ('angle', 'flat')
    two_faced = fr.K == 2 and thin
    for i in range(nR - 1):
        L, w0, w1 = fr.stretch(i)
        st = stations(L, w0, w1, fr.pitch, fr.even)
        A, B, T = fr.rings[i], fr.rings[i + 1], fr.T[i]
        across = max(1, int(round(max(w0, w1) / max(1.0, L / (len(st) - 1)))))
        for k in range(fr.sides):
            k2 = (k + 1) % fr.K
            n = outward(fr, i, k)
            a0, a1 = work_point(A, k, Ts[i], ck, c, 1), work_point(A, k2, Ts[i], ck, c, -1)
            b0, b1 = work_point(B, k, Ts[i + 1], ck, c, 1), work_point(B, k2, Ts[i + 1], ck, c, -1)
            at = lambda u, s: v_lerp(v_lerp(a0, b0, s / L), v_lerp(a1, b1, s / L), u)
            if two_faced:
                o0 = (t / 2.0) * 0.6 + tb / 2.0
                off = (o0, -o0)
            elif thin:
                o0 = -(t * 0.6 + tb / 2.0)
                off = (o0, o0 - tb * 0.85)
            else:
                off = (0.0, b * 0.07)
            lines, cross = pattern_lines(st, v['pattern'], k, i, nR - 1, across)
            for u0, s0, u1, s1, fam, _bay in lines:
                p0, p1 = at(u0, s0), at(u1, s1)
                over = 0.0
                if v.get('endbars', True):                          # so the corners of a bar don't poke out past the end bar
                    over = b / 2.0 * abs(v_dot(v_cross(n, v_norm(v_sub(p1, p0))), T))
                q = clip_ends(p0, p1, v_add(fr.centre(i), v_mul(T, over if i == 0 else 0.0)), T,
                              v_sub(fr.centre(i + 1), v_mul(T, over if i == nR - 2 else 0.0)), T)
                if q:
                    bars.append(bar(q[0], q[1], n, bk, b, tb, off[fam], pb))
            js = list(cross)
            if v.get('endbars', True):
                js += [0] if i == 0 else []
                js += [len(st) - 1] if i == nR - 2 else []
            if i > 0 and v['pattern'] != 'none':
                js.append(0)                                        # a bar where the shape changes
            for j in js:
                s = st[j]
                if j in (0, len(st) - 1) and not (i > 0 and j == 0):
                    s = min(max(s, b / 2.0), L - b / 2.0)
                bars.append(bar(at(0, s), at(1, s), n, bk, b, tb, off[0] - (0.0 if two_faced else tb * 0.12 if thin else b * 0.05), pb))
            if v.get('gussets') or v.get('rivets'):
                hit = sorted(set([(u, round(s, 3)) for u0, s0, u1, s1, _f, _b in lines for u, s in ((u0, s0), (u1, s1)) if u in (0, 1) and -1e-6 <= s <= L + 1e-6]
                                 + [(u, round(st[j], 3)) for j in js for u in (0, 1)]))
                plates += fixings(hit, at, L, n, c, b, t, tb, v, ck, two_faced, pc)
        if v.get('inside') and fr.K == 4:
            for j in range(0, len(st), 2):
                s = min(max(st[j], b), L - b)
                P = [v_lerp(work_point(A, k, Ts[i], 'sq', c), work_point(B, k, Ts[i + 1], 'sq', c), s / L) for k in range(4)]
                bars.append(bar(P[0], P[2], T, bk, b, tb, 0.0, pb))
                bars.append(bar(P[1], P[3], T, bk, b, tb, (tb if bk not in ('sq', 'round', 'timber') else b) * 0.8, pb))
    return [so for so in ups + bars + plates if so is not None]


def fixings(hit, at, L, n, c, b, t, tb, v, ck, two_faced, paint):
    """Corner plates and rivets where the bars meet the uprights."""
    out = []
    g_len, g_t = max(2.6 * b, 1.6 * c), max(tb, WALL[0])
    face = t / 2.0 if two_faced else 0.0 if ck in ('angle', 'flat') else c / 2.0
    for u, s in hit:
        lo, hi = max(0.0, s - g_len / 2), min(L, s + g_len / 2)
        if hi - lo < g_len * 0.3:
            continue
        p0, p1 = at(u, lo), at(u, hi)
        side = v_sub(at(1 - u, s), at(u, s))
        d = v_norm(v_sub(p1, p0))
        side = v_norm(v_sub(side, v_mul(d, v_dot(side, d))))
        deep = min(c * 0.5 + 1.1 * b, 0.45 * v_len(v_sub(at(1 - u, s), at(u, s))))
        top = face
        if v.get('gussets'):
            sk = c * 0.42
            q = [v_sub(p0, v_mul(side, sk)), v_sub(p1, v_mul(side, sk)),
                 v_add(v_lerp(p0, p1, 0.78), v_mul(side, deep)), v_add(v_lerp(p0, p1, 0.22), v_mul(side, deep))]
            z0, z1 = face - g_t * 0.45, face + g_t * 0.55
            out.append(skin([[v_add(p, v_mul(n, z)) for p in q] for z in (z0, z1)], paint))
            top = z1
        if v.get('rivets'):
            r = max(c * 0.09, THICK[0] * 0.6)
            for f in (0.2, 0.5, 0.8):
                p = v_lerp(p0, p1, f)
                e0, e1, e2 = v_add(p, v_mul(n, top - r * 0.5)), v_add(p, v_mul(n, top + r * 0.35)), v_add(p, v_mul(n, top + r * 0.75))
                out.append(sweep([e0, e1, e2], [r, r, r * 0.55], n=6, paint=paint, up0=d))
    return out


# ---------------------------------------------------------------------------
# Sides cut from one plate: the gaps between the bars worked out exactly, so each side is one clean watertight shape
# ---------------------------------------------------------------------------
def cut_poly(poly, offs, p, d, hw):
    """Cuts an outline in two along a line. offs: how much bar there is inside each of its edges; the new edge gets hw."""
    n = (-d[1], d[0])
    side = [(q[0] - p[0]) * n[0] + (q[1] - p[1]) * n[1] for q in poly]
    if max(side) < 1e-6 or min(side) > -1e-6:
        return [(poly, offs)]
    out = []
    for way in (1.0, -1.0):
        P, O = [], []
        N = len(poly)
        for i in range(N):
            a, b, da, db = poly[i], poly[(i + 1) % N], side[i] * way, side[(i + 1) % N] * way
            if da >= -1e-9:
                P.append(a)
                O.append(offs[i])
                if da < 1e-9 and db < -1e-9:
                    O[-1] = hw
                    continue
            if (da > 1e-9 and db < -1e-9) or (da < -1e-9 and db > 1e-9):
                f = da / (da - db)
                P.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
                O.append(hw if da > 0 else offs[i])
        if len(P) >= 3:
            out.append((P, O))
    return out


def shrink(poly, offs):
    """The outline with each edge moved in by its own amount (outline anti-clockwise). None if nothing's left."""
    out = list(poly)
    N = len(poly)
    for i in range(N):
        a, b = poly[i], poly[(i + 1) % N]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-9:
            continue
        n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
        c = a[0] * n[0] + a[1] * n[1] + offs[i]
        new = []
        M = len(out)
        for j in range(M):
            p, q = out[j], out[(j + 1) % M]
            dp, dq = p[0] * n[0] + p[1] * n[1] - c, q[0] * n[0] + q[1] * n[1] - c
            if dp >= 0:
                new.append(p)
            if (dp > 0 > dq) or (dp < 0 < dq):
                f = dp / (dp - dq)
                new.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
        out = new
        if len(out) < 3:
            return None
    tidy = []
    for p in out:
        if not tidy or math.hypot(p[0] - tidy[-1][0], p[1] - tidy[-1][1]) > 0.05:
            tidy.append(p)
    while len(tidy) > 2 and math.hypot(tidy[0][0] - tidy[-1][0], tidy[0][1] - tidy[-1][1]) <= 0.05:
        tidy.pop()
    return tidy if len(tidy) >= 3 else None


def area2(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))


def ring_tris(cell, gap):
    """The strip between an outline and the gap inside it (neither has dents), as flat pieces."""
    if area2(cell) < 0:
        cell = list(reversed(cell))
    if area2(gap) < 0:
        gap = list(reversed(gap))
    left, out = list(cell), []
    for i in range(len(gap)):
        a, b = gap[i], gap[(i + 1) % len(gap)]
        m = math.hypot(b[0] - a[0], b[1] - a[1])
        if m < 1e-6:
            continue
        sd = [((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / m for p in left]
        ins, off = [], []
        for j in range(len(left)):
            p, q, dp, dq = left[j], left[(j + 1) % len(left)], sd[j], sd[(j + 1) % len(left)]
            if dp >= -1e-6:
                ins.append(p)
            if dp <= 1e-6:
                off.append(p)
            if (dp > 1e-6 and dq < -1e-6) or (dp < -1e-6 and dq > 1e-6):
                f = dp / (dp - dq)
                x = (p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f)
                ins.append(x)
                off.append(x)
        if len(off) >= 3 and area2(off) > 1e-4:
            out.append(off)
        left = ins
        if len(left) < 3:
            break
    return out


def side_cells(quad, st, L, pat, k, i, spans, across, c, hb, e0, e1):
    """One side as cells: [(outline, how much bar inside each edge)]. quad: its corners, anti-clockwise: start of one upright,
    start of the next, end of the next, end of the first."""
    q0, q1, q2, q3 = quad
    lerp2 = lambda a, b, f: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    at = lambda u, s: lerp2(lerp2(q0, q3, s / L), lerp2(q1, q2, s / L), u)
    cells = [(list(quad), [e0, c, e1, c])]
    lines, cross = pattern_lines(st, pat, k, i, spans, across)

    def cut(p, q, only=None):
        nonlocal cells
        d = (q[0] - p[0], q[1] - p[1])
        m = math.hypot(*d) or 1.0
        d = (d[0] / m, d[1] / m)
        new = []
        for po, of in cells:
            if only is not None:
                g = (sum(x for x, _y in po) / len(po), sum(y for _x, y in po) / len(po))
                a, b = only
                da = (at(1, a)[0] - at(0, a)[0], at(1, a)[1] - at(0, a)[1])
                za = da[0] * (g[1] - at(0, a)[1]) - da[1] * (g[0] - at(0, a)[0])
                db = (at(1, b)[0] - at(0, b)[0], at(1, b)[1] - at(0, b)[1])
                zb = db[0] * (g[1] - at(0, b)[1]) - db[1] * (g[0] - at(0, b)[0])
                if not (za > 0 > zb):
                    new.append((po, of))
                    continue
            new += cut_poly(po, of, p, d, hb)
        cells = new
    for j in cross:
        cut(at(0, st[j]), at(1, st[j]))
    for u0, s0, u1, s1, _f, bay in lines:
        cut(at(u0, s0), at(u1, s1), None if bay is None else (st[bay], st[bay + 1]))
    return cells, lines, cross


def flat_frame(v2):
    """Axes for a flat side: from its four corners to 2D and back."""
    p0, p1, p2, p3 = v2
    e1 = v_norm(v_sub(p1, p0))
    up = v_sub(v_lerp(p3, p2, 0.5), v_lerp(p0, p1, 0.5))
    e2 = v_norm(v_sub(up, v_mul(e1, v_dot(up, e1))))
    to2 = lambda p: (v_dot(v_sub(p, p0), e1), v_dot(v_sub(p, p0), e2))
    to3 = lambda q: v_add(p0, v_add(v_mul(e1, q[0]), v_mul(e2, q[1])))
    return e1, e2, to2, to3


def is_flat(fr):
    """True if every side of every stretch is flat, with its two ends going the same way."""
    for i in range(len(fr.rings) - 1):
        A, B = fr.rings[i], fr.rings[i + 1]
        for k in range(fr.sides):
            k2 = (k + 1) % fr.K
            n = v_norm(v_cross(v_sub(A[k2], A[k]), v_sub(B[k], A[k])))
            if abs(v_dot(n, v_sub(B[k2], A[k]))) > 0.02 * max(1.0, v_len(v_sub(A[k2], A[k])) * 0.05):
                return False
            if len(fr.rings) == 2 and v_dot(v_norm(v_sub(A[k2], A[k])), v_norm(v_sub(B[k2], B[k]))) < 0.9995:
                return False
    return True


def square_on(R, T):
    """A ring of corners as it looks from straight down the stretch (T)."""
    c = R[0]
    return [v_sub(p, v_mul(T, v_dot(v_sub(p, c), T))) for p in R]


def inset_ring(R, T, t, N=None):
    """The corner points moved in by t from every side, measured square across the stretch T. N: which way the ring itself
    faces, when it's a mitre at a bend."""
    K = len(R)
    S = square_on(R, T)
    out = []
    for k in range(K):
        a, b = v_norm(v_sub(S[(k + 1) % K], S[k])), v_norm(v_sub(S[k - 1], S[k]))
        sn = v_len(v_cross(a, b)) or 1e-6
        d = v_mul(v_add(a, b), t / sn)
        if N is not None and abs(v_dot(N, T)) > 0.05:
            d = v_sub(d, v_mul(T, v_dot(d, N) / v_dot(N, T)))
        out.append(v_add(R[k], d))
    return out


def plate_solid(paint):
    so = Solid(paint)
    so.plates = []
    return so


def gaps_of(cells, least, rim=None, offs=None):
    """rim, offs: the whole side and how much solid there is along each of its edges. No gap goes into that (1.7: the points
    of the gaps cut into the uprights where two bars met)."""
    out = []
    if rim is not None and area2(rim) < 0:
        rim, offs = list(reversed(rim)), list(reversed(offs[:-1])) + [offs[-1]]
    keep = shrink(rim, offs) if rim is not None else None
    for po, of in cells:
        if area2(po) < 0:
            po = list(reversed(po))
            of = list(reversed(of[:-1])) + [of[-1]]
        g = shrink(po, of)
        if g is not None and rim is not None:
            g = tidy_gap(trim_to([g], keep)) if keep else None
        if g is not None and area2(g) > least * least * 0.5:
            out.append((po, g))
        else:
            out.append((po, None))
    return out


def tidy_gap(got):
    g = []
    for p in got[0] if got else ():
        if not g or math.hypot(p[0] - g[-1][0], p[1] - g[-1][1]) > 0.05:
            g.append(p)
    while len(g) > 2 and math.hypot(g[0][0] - g[-1][0], g[0][1] - g[-1][1]) <= 0.05:
        g.pop()
    return g if len(g) >= 3 else None


def trim_to(polys, edge):
    """Pieces of a flat face cut back to an outline that only bulges outwards."""
    if area2(edge) < 0:
        edge = list(reversed(edge))
    out = []
    for q in polys:
        for i in range(len(edge)):
            a, b = edge[i], edge[(i + 1) % len(edge)]
            m = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
            sd = [((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / m for p in q]
            new = []
            for j in range(len(q)):
                p, r_, dp, dr = q[j], q[(j + 1) % len(q)], sd[j], sd[(j + 1) % len(q)]
                if dp >= -1e-6:
                    new.append(p)
                if (dp > 1e-6 and dr < -1e-6) or (dp < -1e-6 and dr > 1e-6):
                    f = dp / (dp - dr)
                    new.append((p[0] + (r_[0] - p[0]) * f, p[1] + (r_[1] - p[1]) * f))
            q = new
            if len(q) < 3:
                break
        if len(q) >= 3 and abs(area2(q)) > 1e-4:
            out.append(q)
    return out


def on_rim(flat, real, to3):
    """2D to 3D for a face that might be very slightly twisted: what's on its edge goes exactly on its real edge."""
    N = len(flat)

    def put(p):
        for i in range(N):
            a, b = flat[i], flat[(i + 1) % N]
            dx, dy = b[0] - a[0], b[1] - a[1]
            m = math.hypot(dx, dy)
            if m < 1e-6:
                continue
            t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (m * m)
            if abs((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / m < 0.005 and -1e-6 <= t <= 1.0 + 1e-6:
                return v_lerp(real[i], real[(i + 1) % N], min(1.0, max(0.0, t)))
        return to3(p)
    return put


def build_plate(fr, v, apart):
    """The sides as clean pierced plates. apart: each side its own flat piece to glue up; otherwise one watertight shape.
    Returns [(name, [solids])]."""
    c, b, _t, _tb = sizes_of(v)
    t = max(v['ct'], HIGH[0] or WALL[0], 1.0)
    pc, _pb = v['_paint']
    nR = len(fr.rings)
    hb = b / 2.0
    e_end = max(b, 0.0) if v.get('endbars', True) else 0.0
    if not e_end:
        e_end = b
    small = min(v_len(v_sub(R[(k + 1) % fr.K], R[k])) for R in fr.rings for k in range(fr.sides))
    c = min(max(c, t * 1.3 if fr.K > 2 else c), small * 0.42)
    t = min(t, c / 1.2) if fr.K > 2 else t
    if fr.K > 2:                                            # 1.7: sharp corners (a three-legged mast) need wider uprights, or the gaps
        far = 0.0                                           # run off the edge of the back face, which comes further in than the front
        for j, R in enumerate(fr.rings):
            Q = inset_ring(R, fr.T[min(j, nR - 2)], t, fr.ring_T(j))
            for k in range(fr.K):
                d = v_sub(Q[k], R[k])
                far = max(far, v_dot(d, v_norm(v_sub(R[(k + 1) % fr.K], R[k]))), v_dot(d, v_norm(v_sub(R[k - 1], R[k]))))
        if far * 1.15 > c:
            c2 = min(far * 1.15, small * 0.42)
            t, c = t * min(1.0, c2 / (far * 1.15)), c2
    Ts = [fr.ring_T(i) for i in range(nR)]
    ins = [inset_ring(R, fr.T[min(j, nR - 2)], t, Ts[j]) if fr.K > 2 else R for j, R in enumerate(fr.rings)]
    whole = plate_solid(pc)
    out = []
    extra_all = []
    for i in range(nR - 1):
        L, w0, w1 = fr.stretch(i)
        st = stations(L, w0, w1, fr.pitch, fr.even)
        across = max(1, int(round(max(w0, w1) / max(1.0, L / (len(st) - 1)))))
        A, B = fr.rings[i], fr.rings[i + 1]
        for k in range(fr.sides):
            k2 = (k + 1) % fr.K
            quad3 = [A[k], A[k2], B[k2], B[k]]
            n = outward(fr, i, k)
            e1, _e2, to2, to3 = flat_frame(quad3)
            if fr.K > 2:
                S = square_on(A, fr.T[i])
                a_, b_ = v_norm(v_sub(S[k2], S[k])), v_norm(v_sub(S[k - 1], S[k]))
                shift = v_mul(v_norm(v_sub(b_, v_mul(a_, v_dot(b_, a_)))), t)      # straight in, square across the stretch
            else:
                shift = v_mul(n, -t)
                quad3 = [v_add(p, v_mul(n, t / 2.0)) for p in quad3]
                e1, _e2, to2, to3 = flat_frame(quad3)
            quad = [to2(p) for p in quad3]
            e0 = e_end if i == 0 else hb
            e9 = e_end if i == nR - 2 else hb
            cells, lines, cross = side_cells(quad, st, L, v['pattern'], k, i, nR - 1, across, c, hb, e0, e9)
            cg = gaps_of(cells, max(3.0, b * 0.35), quad, [e0, c, e9, c])
            holes2 = [g for _p, g in cg if g]
            quad0 = quad3                                           # (inside a bend the back face is the longer one)
            butt = apart and fr.K == 4 and v.get('joint', 'butt') == 'butt'
            if butt and k % 2 == 1:                                 # this side goes between the other two
                move = lambda p, q: v_add(p, v_mul(v_norm(v_sub(q, p)), t))
                quad3 = [move(A[k], A[k2]), move(A[k2], A[k]), move(B[k2], B[k]), move(B[k], B[k2])]
            if butt or fr.K == 2:
                inner = [v_add(p, shift) for p in quad3]
            else:
                inner = [ins[i][k], ins[i][k2], ins[i + 1][k2], ins[i + 1][k]]
            h3 = [[to3(p) for p in g] for g in holes2]
            hin = [[v_add(p, shift) for p in h] for h in h3]
            tess = []
            for po, g in cg:
                tess += [[to3(p) for p in tri] for tri in (ring_tris(po, g) if g else [po])]
            so = plate_solid(pc) if (apart or fr.K == 2) else whole
            back = v_mul(shift, -1.0)
            in2 = [to2(v_add(p, back)) for p in inner]
            put = on_rim(in2, inner, lambda p: v_add(to3(p), shift))
            tin = [[put(p) for p in q] for q in meet2(trim_to([[to2(p) for p in tri] for tri in tess], in2) + ring_tris(in2, [to2(p) for p in quad0]))]
            if butt and k % 2 == 1:
                tess = trim_to([[to2(p) for p in tri] for tri in tess], [to2(p) for p in quad3])
            else:
                tess = [[to2(p) for p in tri] for tri in tess]
            put = on_rim([to2(p) for p in quad3], quad3, to3)
            tess = [[put(p) for p in q] for q in meet2(tess)]
            add_plate(so, quad3, h3, tess, n)
            add_plate(so, inner, hin, tin, v_mul(n, -1.0))
            for h, q in zip(h3, hin):                               # round the inside of each gap
                N = len(h)
                for j in range(N):
                    jj = (j + 1) % N
                    f = [h[j], h[jj], q[jj], q[j]]
                    mid = v_lerp(h[j], h[jj], 0.5)
                    cc = v_mul(tuple(sum(p[x] for p in h) for x in range(3)), 1.0 / N)
                    add_facing(so, f, v_sub(cc, mid))
            if so is not whole:
                cen = v_mul(tuple(sum(p[x] for p in quad3) for x in range(3)), 0.25)
                for j in range(4):
                    jj = (j + 1) % 4
                    add_facing(so, [quad3[j], quad3[jj], inner[jj], inner[j]], v_sub(v_lerp(quad3[j], quad3[jj], 0.5), cen))
            extra = []
            if v.get('gussets') or v.get('rivets'):
                wa = lambda u, s: to3(_quad_at(quad, L, c, u, s))
                hit = sorted(set((u, round(s, 3)) for u0, s0, u1, s1, _f, _b in lines for u, s in ((u0, s0), (u1, s1)) if u in (0, 1) and -1e-6 <= s <= L + 1e-6)
                             | set((u, round(st[j], 3)) for j in cross for u in (0, 1)))
                extra = fixings(hit, wa, L, n, c, b, t, max(t * 0.35, WALL[0] * 0.6), v, 'angle', False, pc)
            if so is not whole:
                nm = side_names(fr)[k]
                if nR > 2:
                    nm += ", part %d" % (i + 1)
                out.append((nm + (" (separate)" if fr.K > 2 or nR > 2 else ""), [so] + extra))
            else:
                extra_all += extra
    if not apart and fr.K > 2:
        for R, Q, way in ((fr.rings[0], ins[0], v_mul(Ts[0], -1.0)), (fr.rings[-1], ins[-1], Ts[-1])):
            for k in range(fr.K):
                k2 = (k + 1) % fr.K
                add_facing(whole, [R[k], R[k2], Q[k2], Q[k]], way)
        out = [("Frame", [whole] + extra_all)]
    elif not apart and len(out) > 1:
        out = [("Girder", [so for _n, ss in out for so in ss])]
    return out


def _quad_at(quad, L, c, u, s):
    q0, q1, q2, q3 = quad
    lp = lambda a, b, f: (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    a, b = lp(q0, q3, s / L), lp(q1, q2, s / L)
    w = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    k = min(0.45, c / 2.0 / w)
    return lp(a, b, k + (1 - 2 * k) * u)


def clip_ears(q):
    """A flat outline that only bulges outwards, but may have points part way along its sides, as proper triangles."""
    q, out = list(q), []
    N = v_norm(_newell(q))
    while len(q) > 3:
        best = None
        for i in range(len(q)):
            a, b, c = q[i - 1], q[i], q[(i + 1) % len(q)]
            ar = v_dot(v_cross(v_sub(b, a), v_sub(c, b)), N)
            m = max(v_len(v_sub(b, a)), v_len(v_sub(c, b)), v_len(v_sub(c, a))) or 1.0
            if ar <= 1e-6 * m * m:
                continue
            rest = q[:i] + q[i + 1:]                        # what's left mustn't be squashed to a line
            if v_dot(_newell(rest), N) <= 1e-9 * m * m:
                continue
            if best is None or ar / (m * m) > best[0]:
                best = (ar / (m * m), i, [a, b, c])
        if best is None:
            break
        out.append(best[2])
        q.pop(best[1])
    return out + [q]


def drawn_whole(so):
    """1.7: the faces for the model: those with gaps cut up, and every face meeting its neighbours corner to corner."""
    return meet(drawn(so)) if so.plates else so.faces


def meet2(tess):
    """The same for flat pieces still in 2D, so a face that's very slightly twisted has no hairline gaps in it."""
    return [[(p[0], p[1]) for p in q] for q, _c in meet([([(p[0], p[1], 0.0) for p in q], None) for q in tess])]


def meet(polys):
    """Faces [(corners, paint)] with every one of them meeting its neighbours corner to corner."""
    import numpy as np
    pts, cells, home = {}, {}, {}                           # corners that all but touch are one corner
    for q, _c in polys:
        for p in q:
            p = tuple(p)
            if p in home:
                continue
            c0 = tuple(int(math.floor(x / 0.15)) for x in p)
            hit = None
            for dx in (0, -1, 1):
                for dy in (0, -1, 1):
                    for dz in (0, -1, 1):
                        for o in cells.get((c0[0] + dx, c0[1] + dy, c0[2] + dz), ()):
                            if (o[0] - p[0]) ** 2 + (o[1] - p[1]) ** 2 + (o[2] - p[2]) ** 2 < 0.0169:
                                hit = o
                                break
                        if hit:
                            break
                    if hit:
                        break
                if hit:
                    break
            if hit is None:
                hit = p
                cells.setdefault(c0, []).append(p)
                pts[p] = p
            home[p] = hit
    P = np.array(list(pts.values()), dtype=float)
    ax = int(np.argmax(P.max(axis=0) - P.min(axis=0)))
    P = P[np.argsort(P[:, ax])]
    along = P[:, ax]
    near = [tuple(p) for p in P.tolist()]
    snap = lambda p: home[tuple(p)]
    known = {}

    def between(a, b):
        """The corners of other faces that sit part way along this edge, in order from a to b."""
        if (b, a) in known:
            return known[(b, a)][::-1]
        if (a, b) in known:
            return known[(a, b)]
        got = []
        lo, hi = min(a[ax], b[ax]) - 0.2, max(a[ax], b[ax]) + 0.2
        i0, i1 = int(np.searchsorted(along, lo)), int(np.searchsorted(along, hi, side='right'))
        d = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        L = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2])
        if L >= 0.05 and i1 - i0 > 2:
            d = np.array(d) / L
            w = P[i0:i1] - a
            t = w @ d
            off = w - t[:, None] * d
            on = np.nonzero((np.einsum('ij,ij->i', off, off) < 0.0225) & (t > 0.01) & (t < L - 0.01))[0]
            got = [near[i0 + j] for j in on[np.argsort(t[on])]]
        known[(a, b)] = got
        return got
    out = []
    for q, c in polys:
        q = [snap(p) for p in q]
        q = [p for i, p in enumerate(q) if p != q[i - 1]]
        if len(q) < 3:
            continue
        new = []
        for i, a in enumerate(q):
            new.append(a)
            new += between(a, q[(i + 1) % len(q)])
        if len(new) == len(q):
            out.append((new, c))
            continue
        way = v_norm(_newell(q))
        loop, at = [], {}                                   # a sliver folds up on itself: take out the folded bits
        for p in new + [new[0]]:
            if p in at:
                k = at[p]
                bit = loop[k:]
                if len(bit) >= 3 and v_dot(_newell(bit), way) > 0.0:
                    out += [(t_, c) for t_ in clip_ears(bit)]
                elif len(bit) >= 3:
                    out.append((bit, c))
                for w in loop[k + 1:]:
                    at.pop(w, None)
                loop = loop[:k + 1]
            else:
                at[p] = len(loop)
                loop.append(p)
    return out


def add_plate(so, outer, holes, tess, n):
    """A flat face with gaps in it, facing n. IngeTrazo gets it as one face; the preview draws it from tess."""
    turn = lambda q, up: q if (v_dot(_newell(q), n) > 0) == up else list(reversed(q))
    so.plates.append((turn(list(outer), True), [turn(list(h), False) for h in holes],
                      [turn(q, True) for q in tess if v_len(_newell(q)) > 1e-9], so.paint))


def add_facing(so, pts, way):
    so.add(pts if v_dot(_newell(pts), way) > 0 else list(reversed(pts)))


# ---------------------------------------------------------------------------
# 1.3: laid out flat for filament printers. Round frames unroll into a strip to bend round a former, and a long side that
# bends a little on its way (a jib, a spread-legged tower, an arch) is one piece
# ---------------------------------------------------------------------------
SHARP = math.radians(58.0)                                          # more of a corner than this and it's cut there, not bent


def flat_piece(outline, cg, to3, shift, n, paint):
    """One flat piece with gaps in it. outline and cg (cells and the gaps in them) in 2D, to3 puts them in the model."""
    so = plate_solid(paint)
    if area2(outline) < 0:
        outline = list(reversed(outline))
    top = [to3(p) for p in outline]
    holes = [[to3(p) for p in g] for _c, g in cg if g]
    tess = []
    for po, g in cg:
        tess += [[to3(p) for p in tri] for tri in (ring_tris(po, g) if g else [po])]
    dn = lambda q: [v_add(p, shift) for p in q]
    add_plate(so, top, holes, tess, n)
    add_plate(so, dn(top), [dn(h) for h in holes], [dn(q) for q in tess], v_mul(n, -1.0))
    for loop, sign in [(top, 1.0)] + [(h, -1.0) for h in holes]:
        if v_dot(_newell(loop), n) < 0:
            loop = list(reversed(loop))
        N = len(loop)
        for i in range(N):
            a, b = loop[i], loop[(i + 1) % N]
            add_facing(so, [a, b, v_add(b, shift), v_add(a, shift)], v_mul(v_cross(v_sub(b, a), n), sign))
    return so


LAID = [False]                                                      # the pieces already lie on the ground
PIECES = [True]                                                     # it can come as flat pieces


def lay_out(pieces, t):
    """Puts flat pieces on the ground in rows. pieces: [(name, outline, cells and gaps, turn it a quarter?, paint)]."""
    LAID[0] = True
    out, y = [], 0.0
    for nm, ol, cg, turn, paint in pieces:
        tw = (lambda p: (p[1], -p[0])) if turn else (lambda p: p)
        q = [tw(p) for p in ol]
        x0, y0, y1 = min(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)
        put = lambda p, x0=x0, y0=y0, y=y, tw=tw: (tw(p)[0] - x0, tw(p)[1] - y0 + y, t)
        out.append((nm, [flat_piece(ol, cg, put, (0.0, 0.0, -t), Z, paint)]))
        y += (y1 - y0) + max(200.0, (y1 - y0) * 0.15)
    return out, y


def side_names(fr):
    """What each side is called: Top, Bottom, Outside and Inside where that means something, or just a number."""
    if fr.K == 2:
        return ["Girder"]
    nums = ["Side %d" % (k + 1) for k in range(fr.sides)]
    if fr.K != 4:
        return nums
    nR = len(fr.rings)
    if any(abs(T[2]) > 0.7 for T in fr.T):
        return nums
    long_ = [sum(v_len(v_sub(v_lerp(fr.rings[i + 1][k], fr.rings[i + 1][(k + 1) % 4], 0.5), v_lerp(fr.rings[i][k], fr.rings[i][(k + 1) % 4], 0.5))) for i in range(nR - 1)) for k in range(4)]
    up = [min(outward(fr, i, k)[2] for i in range(nR - 1)) for k in range(4)]
    dn = [max(outward(fr, i, k)[2] for i in range(nR - 1)) for k in range(4)]
    out = []
    for k in range(4):
        o = (k + 2) % 4
        if up[k] > 0.6:
            out.append("Top")
        elif dn[k] < -0.6:
            out.append("Bottom")
        elif abs(long_[k] - long_[o]) > 1.0:
            out.append("Outside" if long_[k] > long_[o] else "Inside")
        else:
            out.append(nums[k])
    left = [k for k in range(4) if out[k].startswith("Side")]
    if len(left) == 2:
        for i, k in enumerate(left):
            out[k] = "Side %d" % (i + 1)
    return out if len(set(out)) == 4 else nums


def bend_formers(runs, wide, t, names):
    """Blocks to bend long sides over, one for each different bend. runs: [[middles of the edges across one side], outward]."""
    done, out = {}, []
    for (C, n), w, nm in zip(runs, wide, names):
        u = v_norm(v_sub(C[-1], C[0]))
        n = v_norm(v_sub(n, v_mul(u, v_dot(n, u))))
        side = v_cross(u, n)
        q = [(v_dot(v_sub(p, C[0]), u), v_dot(v_sub(p, C[0]), n)) for p in C]
        if any(abs(v_dot(v_sub(p, C[0]), side)) > 0.02 * q[-1][0] + 5.0 for p in C) or any(b[0] - a[0] < 1.0 for a, b in zip(q, q[1:])):
            continue
        ys = [y for _x, y in q]
        if max(ys) - min(ys) < 1.0:
            continue
        if sum(ys) < 0:                                             # it dips: turn it over and bend it the other way
            q = [(x, -y) for x, y in q]
        key = tuple((round(x / 5.0), round(y / 5.0)) for x, y in q)
        back = tuple((round((q[-1][0] - x) / 5.0), round(y / 5.0)) for x, y in reversed(q))
        k = key if key in done else back if back in done else key
        d = done.setdefault(k, [q, 0.0, []])
        d[1] = max(d[1], w)
        d[2].append(nm)
    for q, w, nms in done.values():
        lo = min(y for _x, y in q)
        h = max(100.0, 0.02 * q[-1][0])
        P = [(q[0][0], 0.0)] + [(x, y - lo + h) for x, y in q] + [(q[-1][0], 0.0)]
        out.append(("Former for %s (separate)" % (nms[0] if len(nms) == 1 else ", ".join(nms[:-1]) + " and " + nms[-1]).lower().replace("side ", "side "),
                    [skin([[(x, y, z) for x, z in P] for y in (0.0, w + 100.0)], 'bars')]))
    return out


def long_sides(fr, v):
    """Flat sides, each in one length where it only bends a little. Used when there's more than one stretch."""
    c, b, _t, _tb = sizes_of(v)
    t = max(v['ct'], HIGH[0] or WALL[0], 1.0)
    pc, _pb = v['_paint']
    nR = len(fr.rings)
    small = min(v_len(v_sub(R[(k + 1) % fr.K], R[k])) for R in fr.rings for k in range(fr.sides))
    c = min(max(c, t * 1.3 if fr.K > 2 else c), small * 0.42)
    t = min(t, c / 1.2) if fr.K > 2 else t
    hb = b / 2.0
    most = v.get('maxlen', 0.0) if v.get('maxlen', 0.0) > 300.0 else 0.0
    move = lambda p, q: v_add(p, v_mul(v_norm(v_sub(q, p)), t))
    pieces, bent, flats, runs3 = [], False, 0, []
    names = side_names(fr)
    for k in range(fr.sides):
        k2 = (k + 1) % fr.K
        run, runs, long_ = [], [], 0.0
        for i in range(nR - 1):
            A, B = fr.rings[i], fr.rings[i + 1]
            q = [A[k], A[k2], B[k2], B[k]]
            if fr.K > 2 and k % 2:
                q = [move(A[k], A[k2]), move(A[k2], A[k]), move(B[k2], B[k]), move(B[k], B[k2])]
            n, L = outward(fr, i, k), fr.stretch(i)[0]
            if run and (v_dot(n, run[-1][2]) < math.cos(math.radians(35.0)) or v_dot(fr.T[i], fr.T[i - 1]) < math.cos(math.radians(35.0))
                        or (most and long_ + L > most * 1.001)):
                runs.append(run)
                run, long_ = [], 0.0
            run.append((i, q, n))
            long_ += L
        runs.append(run)
        for j, run in enumerate(runs):
            left, right, cg, ed = [], [], [], None
            for i, q, n in run:
                _e1, _e2, to2, _to3 = flat_frame(q)
                q2 = [to2(p) for p in q]
                if ed is None:
                    left, right = [q2[0]], [q2[1]]
                    pl = lambda p: p
                else:                                               # carry on from the end of the last one
                    a0 = math.atan2(ed[1][1] - ed[0][1], ed[1][0] - ed[0][0]) - math.atan2(q2[1][1] - q2[0][1], q2[1][0] - q2[0][0])
                    ca, sa, o, h = math.cos(a0), math.sin(a0), ed[0], q2[0]
                    pl = lambda p, ca=ca, sa=sa, o=o, h=h: (o[0] + (p[0] - h[0]) * ca - (p[1] - h[1]) * sa, o[1] + (p[0] - h[0]) * sa + (p[1] - h[1]) * ca)
                w2 = [pl(p) for p in q2]
                ed = (w2[3], w2[2])
                left.append(w2[3])
                right.append(w2[2])
                L, w0, w1 = fr.stretch(i)
                st = stations(L, w0, w1, fr.pitch, fr.even)
                across = max(1, int(round(max(w0, w1) / max(1.0, L / (len(st) - 1)))))
                e0 = b if i == run[0][0] else hb
                e9 = b if i == run[-1][0] else hb
                cells, _l, _c = side_cells(w2, st, L, v['pattern'], k, i, nR - 1, across, c, hb, e0, e9)
                cg += gaps_of(cells, max(3.0, b * 0.35), w2, [e0, c, e9, c])
            flat = all(v_dot(run[0][2], q[2]) > 0.99999 for q in run)
            bent = bent or not flat
            flats += flat and len(run) > 1
            if not flat:
                mids = [v_lerp(run[0][1][0], run[0][1][1], 0.5)] + [v_lerp(q[1][3], q[1][2], 0.5) for q in run]
                av = v_norm(tuple(sum(q[2][x] for q in run) for x in range(3)))
                wd = max(v_len(v_sub(q[1][a_], q[1][b_])) for q in run for a_, b_ in ((0, 1), (3, 2)))
                runs3.append(((mids, av), wd, names[k]))
            nm = names[k] + (", part %d" % (j + 1) if len(runs) > 1 else "")
            pieces.append((nm, right[:0] + left[:1] + right + left[:0:-1], cg, run))
    apart = " (separate)" if len(pieces) > 1 else ""
    if bent and not v.get('_lay'):
        return None                                                 # built up, it's made in one
    if bent:
        curved = flats and fr.K == 4                                # two sides are cut to the curve, so they do the job
        note_("glue the straight strips round the curved pieces" if curved else "bend each one a little where the shape changes")
        got = lay_out([(nm + apart, ol, cg, True, pc) for nm, ol, cg, _r in pieces], t)[0]
        if v.get('former') and not curved and runs3:
            fo = bend_formers([q[0] for q in runs3], [q[1] for q in runs3], t, [q[2] for q in runs3])
            if fo and not apart:
                got = [(nm + " (separate)", ss) for nm, ss in got]
            got += fo
        return got
    out = []
    for nm, ol, cg, run in pieces:                                  # nothing to bend, so they stay where they go
        n, q = run[0][2], run[0][1]
        if fr.K == 2:
            q = [v_add(p, v_mul(n, t / 2.0)) for p in q]
        _e1, _e2, _to2, to3 = flat_frame(q)
        out.append((nm + apart, [flat_piece(ol, cg, to3, v_mul(n, -t), n, pc)]))
    return out


def turns_of(R):
    """How sharply an outline turns at each of its corners."""
    N = len(R)
    return [math.acos(max(-1.0, min(1.0, v_dot(v_norm(v_sub(R[i], R[i - 1])), v_norm(v_sub(R[(i + 1) % N], R[i])))))) for i in range(N)]


def arcs_of(R):
    """How far round each edge of an outline bends, if it's really part of a curve (0 for a straight one)."""
    tu = turns_of(R)
    soft = [a if a < SHARP else 0.0 for a in tu]
    N = len(R)
    out = []
    for i in range(N):
        a, b = soft[i], soft[(i + 1) % N]
        out.append((a + b) / 2.0 if a > 0.02 and b > 0.02 else 0.0)
    return out


def pulled_in(R, t):
    """An outline moved in by t."""
    N = len(R)
    c = v_mul(tuple(sum(p[q] for p in R) for q in range(3)), 1.0 / N)
    T = v_norm(_newell(R))
    out = []
    for i in range(N):
        a, b = v_norm(v_sub(R[(i + 1) % N], R[i])), v_norm(v_sub(R[i - 1], R[i]))
        half = math.sqrt(max(0.02, (1.0 - v_dot(a, b)) / 2.0))
        turn = math.pi - 2.0 * math.asin(min(1.0, half))
        m = v_norm(v_cross(T, v_norm(v_sub(a, b))))
        if v_dot(m, v_sub(c, R[i])) < 0:
            m = v_mul(m, -1.0)
        out.append(v_add(R[i], v_mul(m, t / (half if turn > SHARP else 1.0))))
    return out


def rounded(R, m):
    """An outline with its curves put back in: each edge that's part of a curve becomes an arc of m pieces."""
    N = len(R)
    c = v_mul(tuple(sum(p[q] for p in R) for q in range(3)), 1.0 / N)
    ar = arcs_of(R)
    out = []
    for i in range(N):
        a, b, th = R[i], R[(i + 1) % N], ar[i]
        mid, d = v_lerp(a, b, 0.5), v_sub(b, a)
        w = v_len(d)
        up = v_sub(mid, c)
        up = v_norm(v_sub(up, v_mul(v_norm(d), v_dot(up, v_norm(d)))))
        for j in range(m):
            f = j / float(m)
            if th < 0.02:
                out.append(v_lerp(a, b, f))
                continue
            r = w / 2.0 / math.sin(th / 2.0)
            q = (f - 0.5) * th
            out.append(v_add(v_add(mid, v_mul(v_norm(d), r * math.sin(q))), v_mul(up, r * (math.cos(q) - math.cos(th / 2.0)))))
    return out


def unroll(fr, v):
    """A round frame as flat strips to bend round, and the former to bend them on if it's wanted."""
    c, b, _t, _tb = sizes_of(v)
    t = max(v['ct'], HIGH[0] or WALL[0], 1.0)
    pc, _pb = v['_paint']
    nR, K = len(fr.rings), fr.K
    hb = b / 2.0
    small = min(v_len(v_sub(R[(k + 1) % K], R[k])) for R in fr.rings for k in range(K))
    c = min(c, small * 0.6)
    seam = min(max(c * 0.6, 2 * THICK[0]), small * 0.3)
    most = v.get('maxlen', 0.0) if v.get('maxlen', 0.0) > 300.0 else 0.0
    pieces, formers = [], []
    for i in range(nR - 1):
        A0, B0 = fr.rings[i], fr.rings[i + 1]
        A, B = pulled_in(A0, t / 2.0), pulled_in(B0, t / 2.0)
        fA, fB = [(x / 2.0 / math.sin(x / 2.0) if x > 0.02 else 1.0) for x in arcs_of(A0)], [(x / 2.0 / math.sin(x / 2.0) if x > 0.02 else 1.0) for x in arcs_of(B0)]
        cut = [k for k in range(K) if max(turns_of(A0)[k], turns_of(B0)[k]) >= SHARP]
        first = cut[0] if cut else 0
        L, w0, w1 = fr.stretch(i)
        st = stations(L, w0, w1, fr.pitch, fr.even)
        across = max(1, int(round(max(w0, w1) / max(1.0, L / (len(st) - 1)))))
        order = [(first + j) % K for j in range(K)]
        wide = [max(v_len(v_sub(A[(k + 1) % K], A[k])) * fA[k], v_len(v_sub(B[(k + 1) % K], B[k])) * fB[k]) for k in range(K)]
        sets, now, run = [], [], 0.0
        for k in order:
            if now and (k in cut or (most and run + wide[k] > most)):
                sets.append(now)
                now, run = [], 0.0
            now.append(k)
            run += wide[k]
        sets.append(now)
        for si, ks in enumerate(sets):
            lo, hi = [(0.0, 0.0)], [(0.0, v_len(v_sub(B[ks[0]], A[ks[0]])))]
            cg = []
            for j, k in enumerate(ks):
                k2 = (k + 1) % K
                a, bb = v_len(v_sub(A[k2], A[k])) * fA[k], v_len(v_sub(B[k2], B[k])) * fB[k]
                e0, e1 = v_len(v_sub(B[k], A[k])), v_len(v_sub(B[k2], A[k2]))
                dg = math.sqrt(e0 * e1 + a * bb) if abs(e0 - e1) < 1e-3 * e0 else v_len(v_sub(A[k2], B[k]))
                p, q = lo[-1], hi[-1]
                x = _meet(q, p, dg, a, 1.0)
                y = _meet(q, x, bb, e1, 1.0)
                lo.append(x)
                hi.append(y)
                cells, _l, _c = side_cells([p, x, y, q], st, L, v['pattern'], k, i, nR - 1, across, c / 2.0, hb, b if i == 0 else b * 0.7, b if i == nR - 2 else b * 0.7)
                if j == 0:
                    cells = _edge_to(cells, p, q, seam)
                if j == len(ks) - 1:
                    cells = _edge_to(cells, x, y, seam)
                cg += gaps_of(cells, max(3.0, b * 0.35), [p, x, y, q], [b if i == 0 else b * 0.7, c / 2.0, b if i == nR - 2 else b * 0.7, c / 2.0])
            nm = "Strip" + (" %d" % (len(pieces) + 1) if nR > 2 or len(sets) > 1 else "")
            # the middle straight up, so a tapered one lies tidily
            m0, m1 = v_lerp2(lo[0], lo[-1], 0.5), v_lerp2(hi[0], hi[-1], 0.5)
            g = math.pi / 2.0 - math.atan2(m1[1] - m0[1], m1[0] - m0[0])
            ro = lambda p, cg_=math.cos(g), sg_=math.sin(g): (p[0] * cg_ - p[1] * sg_, p[0] * sg_ + p[1] * cg_)
            ol = [ro(p) for p in lo + hi[::-1]]
            pieces.append((nm, ol, [([ro(p) for p in po], [ro(p) for p in gg] if gg else None) for po, gg in cg], False, pc))
        if v.get('former'):
            m = max(3, int(math.ceil(48.0 / K)))
            fA3, fB3 = rounded(pulled_in(A0, t), m), rounded(pulled_in(B0, t), m)
            up_ = fr.T[i]
            wideA, wideB = v_len(_newell(fA3)), v_len(_newell(fB3))
            if wideB > wideA:                                       # stands on its big end
                fA3, fB3, up_ = fB3, fA3, v_mul(up_, -1.0)
            ex = perp_up(up_, Y)
            ey = v_cross(up_, ex)
            o = v_mul(tuple(sum(p[q] for p in fA3) for q in range(3)), 1.0 / len(fA3))
            fl = lambda R: [(v_dot(v_sub(p, o), ex), v_dot(v_sub(p, o), ey), v_dot(v_sub(p, o), up_)) for p in R]
            formers.append(("Former to bend it round%s (separate)" % (" %d" % (i + 1) if nR > 2 else ""), skin([fl(fA3), fl(fB3)], 'bars')))
    note_("unrolled: %s to bend round" % ("1 flat strip" if len(pieces) == 1 else "%d flat strips" % len(pieces)))
    apart = len(pieces) + len(formers) > 1
    out, _y = lay_out([(nm + (" (separate)" if apart else ""), ol, cg, tn, p) for nm, ol, cg, tn, p in pieces], t)
    x = 0.0
    for nm, so in formers:
        lo_, hi_ = _bbox([(nm, [so])])
        gap = max(200.0, 0.15 * (hi_[1] - lo_[1]))
        out.append((nm, moved([so], (x - lo_[0], -gap - hi_[1], -lo_[2]))))
        x += hi_[0] - lo_[0] + gap
    return out


# ---------------------------------------------------------------------------
# Laying things out: every piece turned on to its best flat side, on the ground, in rows
# ---------------------------------------------------------------------------
def _best_down(sols):
    """The way a piece should face the bed: the direction (out of it) that goes down, and how high it then stands."""
    got, pts = {}, []
    for so in sols:
        for q, _c in drawn(so):
            n = _newell(q)
            a = v_len(n)
            pts += q
            if a > 1e-9:
                k = tuple(round(x / a, 2) for x in n)
                w = got.setdefault(k, [0.0, (0.0, 0.0, 0.0)])
                w[0] += a
                w[1] = v_add(w[1], n)
    best = None
    for _a, n in sorted(((w[0], v_norm(w[1])) for w in got.values()), key=lambda q: -q[0])[:24]:
        ds = [v_dot(p, n) for p in pts]
        hi = max(ds)
        h = hi - min(ds)
        on = 0.0
        for so in sols:
            for q, _c in drawn(so):
                m = _newell(q)
                if v_dot(m, n) > 0.999 * v_len(m) and v_dot(q[0], n) > hi - 0.02 * max(h, 1.0) - 0.01:
                    on += v_len(m)
        if best is None or h < best[0] * 0.98 or (h < best[0] * 1.02 and on > best[1] * 1.02):
            best = (h, on, n)
    return best[2] if best else (0.0, 0.0, -1.0)


def laid_flat(sols):
    """A piece turned on to its best flat side, its length along x, its corner at 0, 0, 0."""
    n = _best_down(sols)
    ez = v_mul(n, -1.0)
    ex = perp_up(ez, X if abs(ez[0]) < 0.9 else Y)
    ey = v_cross(ez, ex)
    pts = [(v_dot(p, ex), v_dot(p, ey)) for so in sols for q, _c in drawn(so) for p in q]
    ways = {}
    for so in sols:
        for q, _c in drawn(so):
            for i in range(len(q)):
                d = v_sub(q[i], q[i - 1])
                dx, dy = v_dot(d, ex), v_dot(d, ey)
                L = math.hypot(dx, dy)
                if L > 1e-6:
                    k = round(math.degrees(math.atan2(dy, dx)) % 90.0, 1)
                    ways[k] = ways.get(k, 0.0) + L
    best = None
    for a in [k for k, _w in sorted(ways.items(), key=lambda q: -q[1])[:12]] or [0.0]:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        us, vs = [x * c + y * s for x, y in pts], [y * c - x * s for x, y in pts]
        w, d = max(us) - min(us), max(vs) - min(vs)
        if best is None or w * d < best[0] * 0.999:
            best = (w * d, a if w >= d else a + 90.0)
    c, s = math.cos(math.radians(best[1])), math.sin(math.radians(best[1]))
    e1, e2 = v_add(v_mul(ex, c), v_mul(ey, s)), v_sub(v_mul(ey, c), v_mul(ex, s))
    out = [so.mapped(lambda p: (v_dot(p, e1), v_dot(p, e2), v_dot(p, ez))) for so in sols]
    lo, _hi = _bbox([("", out)])
    return moved(out, (-lo[0], -lo[1], -lo[2]))


def in_rows(groups):
    """Pieces that already lie flat, put in rows with a gap between them."""
    size = []
    for nm, ss in groups:
        lo, hi = _bbox([(nm, ss)])
        size.append((lo, hi[0] - lo[0], hi[1] - lo[1]))
    if not size:
        return groups
    gap = max(100.0, 0.12 * min(max(w, d) for _l, w, d in size), 0.25 * max(min(w, d) for _l, w, d in size))
    wide = max(max(w for _l, w, _d in size), math.sqrt(sum((w + gap) * (d + gap) for _l, w, d in size)) * 1.3)
    out, x, y, row = [], 0.0, 0.0, 0.0
    for (nm, ss), (lo, w, d) in zip(groups, size):
        if x > 0.0 and x + w > wide * 1.001:
            x, y, row = 0.0, y + row + gap, 0.0
        out.append((nm, moved(ss, (x - lo[0], y - lo[1], -lo[2]))))
        x += w + gap
        row = max(row, d)
    return out


def beside_model(scene, groups):
    """Moves laid out pieces clear of everything in the model: to the right of it, on the ground."""
    m0 = _r_ctx_world(scene)
    x1, y0 = None, None

    def seen(mesh, m):
        nonlocal x1, y0
        for v in _items(getattr(mesh, 'vertices', None)):
            p = _pos(v) if _pos(v) is not None else _r_vpos(v)
            if p is None:
                continue
            q = _r_m_apply(m, p)
            x1 = q[0] if x1 is None else max(x1, q[0])
            y0 = q[1] if y0 is None else min(y0, q[1])
    for g in _items(getattr(scene, 'groups', None)):
        try:
            for pg, q in _r_iter_placements(g):
                seen(getattr(pg, 'mesh', None), _r_m_from_q(q))
        except Exception:
            pass
    for nm, m in (('mesh', m0), ('_loose_mesh', None)):
        try:
            seen(getattr(scene, nm, None), m)
        except Exception:
            pass
    if x1 is None:
        return groups
    lo, hi = _bbox(groups)
    d = (x1 / SCALE + max(300.0, 0.1 * (hi[0] - lo[0])) - lo[0], y0 / SCALE - lo[1], -lo[2])
    return [(n, moved(ss, d)) for n, ss in groups]


def v_lerp2(a, b, f):
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


def _meet(p, q, rp, rq, side):
    """The point rp from p and rq from q, on the left going from p to q (side 1)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy) or 1e-9
    a = (rp * rp - rq * rq + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, rp * rp - a * a))
    return (p[0] + dx / d * a - dy / d * h * side, p[1] + dy / d * a + dx / d * h * side)


def _edge_to(cells, p, q, w):
    """Makes the upright along p to q as wide as w, where a strip's two ends meet."""
    d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0
    on = lambda a: abs((a[0] - p[0]) * (q[1] - p[1]) - (a[1] - p[1]) * (q[0] - p[0])) / d < 0.01
    return [(po, [w if on(po[i]) and on(po[(i + 1) % len(po)]) else o for i, o in enumerate(of)]) for po, of in cells]


def straight_on(fr):
    return all(v_dot(a, b) > 0.9999 for a, b in zip(fr.T, fr.T[1:]))


def former_item(v):
    """A block to bend a flat piece over: from a bent or curved line in the model, or to a radius and an angle."""
    PIECES[0] = False
    wide, pts = v['fwide'], v.get('_path')
    if pts and len(pts) >= 3:
        u = v_norm(v_sub(pts[-1], pts[0]))
        far = max(pts, key=lambda p: v_len(v_sub(v_sub(p, pts[0]), v_mul(u, v_dot(v_sub(p, pts[0]), u)))))
        o = v_sub(v_sub(far, pts[0]), v_mul(u, v_dot(v_sub(far, pts[0]), u)))
        if v_len(o) < 1.0:
            raise ValueError("that line is straight, so there's nothing to bend")
        n = v_norm(o)
        side = v_cross(u, n)
        q = [(v_dot(v_sub(p, pts[0]), u), v_dot(v_sub(p, pts[0]), n)) for p in pts]
        if any(abs(v_dot(v_sub(p, pts[0]), side)) > 0.01 * v_len(v_sub(pts[-1], pts[0])) + 5.0 for p in pts):
            raise ValueError("that line twists in two directions. A former can only follow a line that lies flat")
        lo, hi = min(y for _x, y in q), max(y for _x, y in q)
        along = all(b[0] - a[0] > 0.0 for a, b in zip(q, q[1:]))
        if along:                                                   # on a base, so its ends aren't knife edges
            h = max(60.0, 0.12 * q[-1][0])
            P = [(q[0][0], lo - h)] + q + [(q[-1][0], lo - h)]
        elif lo > -1.0:
            P = q                                                   # more than half way round: just the line and straight across
        else:
            raise ValueError("that line doubles back on itself, so there's no block that fits it")
        P = [(x, y) for x, y in P]
        base = min(y for _x, y in P)
        note_("made to fit your line")
        return [("Former", [skin([[(x, y, z - base) for x, z in P] for y in (0.0, wide)], 'bars')])]
    r, ang, lead = v['frad'], math.radians(v['fturn']), v['flead']
    h = ang / 2.0
    n = max(1, int(math.ceil(v['fturn'] / 4.0))) if r > 0.5 else 0
    top = [(r * math.sin(-h + ang * i / n), r * math.cos(-h + ang * i / n)) for i in range(n + 1)] if n else [(0.0, 0.0)]
    a, b = top[0], top[-1]
    P = [(a[0] - lead * math.cos(h), a[1] - lead * math.sin(h))] + top + [(b[0] + lead * math.cos(h), b[1] - lead * math.sin(h))]
    P = P if lead > 0.5 else top
    y0 = min(y for _x, y in P) - max(0.12 * (max(x for x, _y in P) - min(x for x, _y in P)), 60.0)
    P = [(P[0][0], y0)] + P + [(P[-1][0], y0)]
    note_("bends a piece through %.0f degrees round a radius of %.0f mm" % (v['fturn'], r) if n else "bends a piece to a sharp %.0f degrees" % v['fturn'])
    return [("Former", [skin([[(x, y, z - y0) for x, z in P] for y in (0.0, wide)], 'bars')])]


# ---------------------------------------------------------------------------
# The shapes a frame can have, and how it runs
# ---------------------------------------------------------------------------
SHAPES = [("Square or oblong", 'square'), ("Triangle, point up", 'tri'), ("Triangle, point down", 'trid'), ("Round (many sided)", 'round'), ("Flat, one side only", 'flat')]
SHAPES2 = [("The same shape", 'same')] + SHAPES[:4]
RUNS = [("Straight from one end to the other", 'taper'), ("Crane jib: thin at both ends, full in the middle", 'jib'),
        ("Tower: legs spread at the foot, slim above", 'tower')]
KEEPS = [("Both sides the same", 'mid'), ("Bottom edge stays straight", 'bottom'), ("Top edge stays straight", 'top')]
CHORDS = [("Angle iron", 'angle'), ("Square tube", 'sq'), ("Round tube", 'round'), ("Flat bar", 'flat'), ("Timber, square", 'timber')]
BARS = [("Flat bar", 'flat'), ("Angle iron", 'angle'), ("Square tube", 'sq'), ("Round tube or rod", 'round'), ("Timber, square", 'timber')]
BUILDS = [("Real steelwork, every bar made", 'real'), ("One clean piece", 'plate')]
JOINTS = [("Butt: two sides go between the others", 'butt'), ("Mitred: edges sloped to meet", 'mitre')]
FILLS = [("Criss-cross, slanting", 'diamond'), ("Square mesh", 'grid'), ("Slanting one way", 'slant'), ("Upright bars", 'up'), ("Level bars", 'level')]


def outline_2d(shape, W, D, n, turned=False):
    """Corner points across the run: (to the left, up)."""
    w, d = W / 2.0, D / 2.0
    if shape == 'flat':
        return [(0.0, -d), (0.0, d)]
    if shape == 'tri':
        return [(-w, -d), (w, -d), (0.0, d)]
    if shape == 'trid':
        return [(-w, d), (0.0, -d), (w, d)]
    if shape == 'round':
        ph = 0.0 if turned else math.pi / n - math.pi / 2.0
        return [(w * math.cos(ph + 2 * math.pi * i / n), d * math.sin(ph + 2 * math.pi * i / n)) for i in range(n)]
    return [(-w, -d), (w, -d), (w, d), (-w, d)]


def match_2d(shape, W, D, n):
    """An outline of n points for any shape, its corners kept, so it can be joined to another with the same number."""
    if shape == 'round':
        return outline_2d('round', W, D, n, True)
    P = outline_2d(shape, W, D, n)
    angs = [2 * math.pi * i / n for i in range(n)]
    out = [ray_hit(P, a) for a in angs]
    used = set()
    for q in P:                                                     # every corner takes the nearest point
        a = math.atan2(q[1], q[0]) % (2 * math.pi)
        j = min((i for i in range(n) if i not in used), key=lambda i: abs((angs[i] - a + math.pi) % (2 * math.pi) - math.pi))
        used.add(j)
        out[j] = q
    return out


def ray_hit(P, ang):
    """Where a line from the middle at this angle leaves an outline."""
    d = (math.cos(ang), math.sin(ang))
    best = None
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        e = (b[0] - a[0], b[1] - a[1])
        den = d[0] * e[1] - d[1] * e[0]
        if abs(den) < 1e-12:
            continue
        r = (a[0] * e[1] - a[1] * e[0]) / den
        f = (a[0] * d[1] - a[1] * d[0]) / den
        if r > 1e-9 and -1e-9 <= f <= 1 + 1e-9 and (best is None or r > best):
            best = r
    best = best if best is not None else max(math.hypot(*q) for q in P)
    return (d[0] * best, d[1] * best)


def path_frames(path, up=None):
    """The way along, to the left and up at each stretch of a path."""
    if len(path) == 2:
        T = v_norm(v_sub(path[1], path[0]))
        u = perp_up(T, up or Z)
        return [T], [u], [v_cross(u, T)]
    return _frames(path, up or Z)


def make_rings(path, outs, up=None):
    """Corner points in the model for an outline (left, up) at each point of a path, mitred at the bends."""
    T, U, Lf = path_frames(path, up)
    N = len(path)
    rings = []
    for j in range(N):
        k = min(j, N - 2)
        kp = max(0, j - 1)
        m = v_norm(v_add(T[kp], T[k])) if 0 < j < N - 1 else T[k]
        ring = []
        for x, y in outs[j]:
            o = v_add(v_mul(Lf[kp if 0 < j < N - 1 else k], x), v_mul(U[kp if 0 < j < N - 1 else k], y))
            if 0 < j < N - 1:
                o = v_sub(o, v_mul(T[kp], v_dot(o, m) / (v_dot(T[kp], m) or 1e-9)))
            ring.append(v_add(path[j], o))
        rings.append(ring)
    return rings, T


def frame_of(v):
    """The frame for an item, from its sizes: along x from the start (or up from the ground), or along your line."""
    sh, sh2 = v['shape'], v.get('shape2', 'same')
    n = int(v.get('nsides', 8))
    c = max(v['chord'], 2 * THICK[0])
    least = c * 2.4
    W, D = max(v['W'], least), max(v['D'], least)
    run = v.get('run', 'taper')
    pts = v.get('_path')
    if pts and len(pts) >= 2:
        path = [tuple(p) for p in pts]
    elif v.get('stand'):
        path = [(0.0, 0.0, 0.0), (0.0, 0.0, v['L'])]
    elif v.get('rise', 0.0) > 1.0:                                  # curved upwards
        L, r = v['L'], v['rise']
        R = (L * L / 4.0 + r * r) / (2.0 * r)
        half = math.asin(min(1.0, L / 2.0 / R)) if r <= L / 2.0 else math.pi / 2.0
        k = max(2, int(round(2 * half * R / v['bay'])))
        path = [(L / 2.0 + R * math.sin(-half + 2 * half * i / k), 0.0, r - R + R * math.cos(-half + 2 * half * i / k)) for i in range(k + 1)]
    else:
        path = [(0.0, 0.0, 0.0), (v['L'], 0.0, 0.0)]
    up = Y if v.get('stand') and not pts else None
    seg = [v_len(v_sub(b, a)) for a, b in zip(path, path[1:])]
    total = sum(seg)
    tapered = v.get('tapers')
    def at_least(w, d):                                     # both by the same amount, so the sides stay flat
        f = max(1.0, least / max(1.0, w), least / max(1.0, d))
        return w * f, d * f
    W2, D2 = at_least(v['W2'], v['D2']) if tapered else (W, D)
    # how wide it is, part way along
    if run == 'jib' and tapered:
        e1, e2 = min(v['end1'], total * 0.48), min(v['end2'], total * 0.48)
        keys = [(0.0, W2, D2), (e1, W, D), (total - e2, W, D), (total, W2, D2)]
    elif run == 'tower' and tapered:
        w = min(max(v['waist'], total * 0.05), total * 0.95)
        Wm, Dm = at_least(v['Wm'], v['Dm'])
        keys = [(0.0, W, D), (w, Wm, Dm), (total, W2, D2)]
    else:
        keys = [(0.0, W, D), (total, W2, D2)]
    keys = [q for i, q in enumerate(keys) if i == 0 or q[0] - keys[i - 1][0] > 1.0]

    def size_at(s):
        for (s0, w0, d0), (s1, w1, d1) in zip(keys, keys[1:]):
            if s <= s1 + 1e-6:
                f = max(0.0, min(1.0, (s - s0) / (s1 - s0)))
                return w0 + (w1 - w0) * f, d0 + (d1 - d0) * f
        return keys[-1][1], keys[-1][2]
    # points where it bends, and points where its width changes
    marks, s = [0.0], 0.0
    for q in seg:
        s += q
        marks.append(s)
    most = v.get('maxlen', 0.0) if v.get('build') == 'kit' else 0.0
    want = sorted(set(round(x, 3) for x in marks + [q[0] for q in keys]))
    if most > 300.0:
        full = []
        for a, b in zip(want, want[1:]):
            m = max(1, int(math.ceil((b - a) / most - 1e-6)))
            full += [a + (b - a) * i / m for i in range(m)]
        want = full + [want[-1]]
    p2, outs = [], []
    changes = sh2 not in ('same', sh) and tapered and run == 'taper' and sh != 'flat'
    if changes:
        k1 = {'square': 4, 'tri': 3, 'trid': 3}.get(sh, n)
        k2 = {'square': 4, 'tri': 3, 'trid': 3}.get(sh2, n)
        K = max(k1, k2) if 'round' in (sh, sh2) else 4 if {sh, sh2} & {'square'} else 3
        K = max(4, K) if K != 3 else 3
        first, last = match_2d(sh, 1.0, 1.0, K), match_2d(sh2, 1.0, 1.0, K)
        first, last = [(x * W, y * D) for x, y in first], [(x * W2, y * D2) for x, y in last]
    for s in want:
        at = path[-1]
        for i, q in enumerate(seg):
            if s <= marks[i + 1] + 1e-6:
                at = v_lerp(path[i], path[i + 1], (s - marks[i]) / q)
                break
        w, d = size_at(s)
        if changes:
            f = s / total
            o = [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for a, b in zip(first, last)]
        else:
            o = outline_2d(sh, w, d, n)
        big = max(q[2] for q in keys)
        keep = v.get('keep', 'mid')
        if keep != 'mid' and tapered:
            dy = (big - d) / 2.0 * (-1.0 if keep == 'bottom' else 1.0)
            o = [(x, y + dy) for x, y in o]
        p2.append(at)
        outs.append(o)
    rings, T = make_rings(p2, outs, up)
    return Frame(rings, T, sh != 'flat', v['bay'], bool(v.get('even', True))), total


def finish(fr, v, total):
    """Builds a frame the way that's picked."""
    how = v.get('build', 'kit')
    if how != 'real':
        v = dict(v, ct=v['pt'], ct_=v['ct'])                                    # cut from sheet: it has a thickness of its own
    lay = bool(v.get('_lay'))
    if how == 'kit' and fr.K > 6 and not straight_on(fr):
        PIECES[0] = False
    if how == 'kit' and fr.K > 6 and not lay:
        note_("this is how it looks built up" if PIECES[0] else "a round one that goes round bends can't be made flat, so it's all in one")
        how = 'real'
        v = dict(v, ct=v['ct_'])
    if how == 'kit' and fr.K > 6 and straight_on(fr):
        out = unroll(fr, v)
        note_("%.2f m long" % (total / 1000.0))
        return out
    if how != 'real' and not is_flat(fr):
        note_("its sides are twisted, so it can't be made flat: it's real steelwork" if how == 'kit' else "its sides are twisted, so it's made as real steelwork")
        PIECES[0] = PIECES[0] and how != 'kit'
        how = 'real'
        v = dict(v, ct=v['ct_'])
    if how == 'kit' and fr.K > 6:
        note_("it goes round bends, so it can't be unrolled: it's one piece")
        how = 'plate'
    if how == 'real':
        out = [("Frame", build_real(fr, v))]
    else:
        long_ = how == 'kit' and len(fr.rings) > 2 and (fr.K == 2 or (fr.K == 4 and v.get('joint', 'butt') == 'butt'))
        out = long_sides(fr, v) if long_ else build_plate(fr, v, how == 'kit')
        if out is None:
            out = build_plate(fr, v, False)
        elif how == 'kit' and len(out) > 1:
            note_("%d flat pieces to glue" % sum(1 for n_, _s in out if not n_.startswith("Former")))
    n = 0
    for i in range(len(fr.rings) - 1):
        L, w0, w1 = fr.stretch(i)
        n += len(stations(L, w0, w1, fr.pitch, fr.even)) - 1
    note_("%.2f m long, %d bays" % (total / 1000.0, n))
    return out


def frame_item(v):
    fr, total = frame_of(v)
    return finish(fr, v, total)


# ---------------------------------------------------------------------------
# 2.0: electricity pylons: a tapering body in two lengths, arms, insulators, and a row of them with wires

PY_ARMS = {'three': 3, 'two': 2, 'one': 1}


def flat_bar(a, b, n, w, t, paint='steel'):
    """A bar from a to b, w wide in the plane that faces n, t thick going back from it, its ends run on by half its width."""
    d = v_norm(v_sub(b, a))
    e = v_mul(d, w * 0.5)
    a, b = v_sub(a, e), v_add(b, e)
    sd, back = v_mul(v_norm(v_cross(n, d)), w * 0.5), v_mul(v_norm(n), -t)
    top = [v_sub(a, sd), v_sub(b, sd), v_add(b, sd), v_add(a, sd)]
    low = [v_add(p, back) for p in top]
    so = Solid(paint)
    so.add(top)
    so.add(low[::-1])
    for i in range(4):
        j = (i + 1) % 4
        so.add([top[j], top[i], low[i], low[j]])
    return so.fix()


def insulator(top, L, w, t, flat, turn=0.0):
    """A string of discs hanging down from top. flat: a flat one, to print lying down."""
    x, y, z = top
    r = 140.0
    pitch = max(170.0, 2.0 * w + 25.0)
    n = max(3, int((L - 2.2 * pitch) / pitch))
    z0 = z - 1.1 * pitch
    ex, ey = (math.cos(turn), math.sin(turn), 0.0), (-math.sin(turn), math.cos(turn), 0.0)
    if flat:
        at = lambda zz, u: (x + ex[0] * u + ey[0] * t * 0.5, y + ex[1] * u + ey[1] * t * 0.5, zz)
        out = [flat_bar(at(z - w * 0.5, 0.0), at(z - L + w * 0.5, 0.0), ey, max(60.0, w), t, 'insul')]
        out += [flat_bar(at(z0 - i * pitch, -r + w * 0.5), at(z0 - i * pitch, r - w * 0.5), ey, max(70.0, w), t, 'insul') for i in range(n)]
        out.append(flat_bar(at(z - L + w * 0.5, -230.0), at(z - L + w * 0.5, 230.0), ey, max(60.0, w), t, 'insul'))
        return out
    st = [(0.0, thk(30.0))]
    h = max(35.0, w * 0.5)
    for i in range(n):
        q = 1.1 * pitch + i * pitch
        st += [(q - h, thk(35.0)), (q - h * 0.6, r * 0.75), (q + h * 0.4, r), (q + h, thk(35.0))]
    st.append((L - 60.0, thk(30.0)))
    out = [revolve([(-a, q) for a, q in st], top, Z, n=12, paint='insul')]
    out.append(cyl(v_add((x, y, z - L + 60.0), v_mul(ex, -230.0)), v_add((x, y, z - L + 60.0), v_mul(ex, 230.0)), 30.0, 8, 'insul'))
    return out


def pylon_plan(v):
    """Heights, reaches and widths, made to fit together."""
    H = v['L']
    n = PY_ARMS.get(v.get('pystyle'), 3)
    z0 = min(max(v['armz'], H * 0.3), H * 0.85)
    gap = min(v['armgap'], (H * 0.94 - z0) / max(1, n - 1)) if n > 1 else 0.0
    W, Wm, Wt = v['W'], v['Wm'], v['W2']

    def half(z):                                            # how far out the body's sides are at this height
        if z <= z0:
            return (W + (Wm - W) * z / z0) / 2.0
        return (Wm + (Wt - Wm) * (z - z0) / (H - z0)) / 2.0
    arms = []
    for i in range(n):
        z = z0 + i * gap
        A = max(v['arm%d' % (i + 1)], half(z) + 800.0)
        d = min(v['armd'], (H - z) * 0.8, gap * 0.6 if n > 1 else 1e9)
        at = [A] if n == 3 or (n == 2 and i == 1) else [A, half(z) + (A - half(z)) * 0.5]
        arms.append((z, A, d, at))
    return H, z0, half, arms


def one_pylon(v, kit):
    """[(name, solids)] for a pylon standing at 0, 0 with its arms along x."""
    c = max(v['chord'], 2 * THICK[0])
    b = max(v['barw'], 2 * THICK[0])
    t = max(v['pt'], HIGH[0] or WALL[0], 1.0) if kit else 0.0
    H, z0, half, arms = pylon_plan(v)
    out = []
    lay = bool(v.get('_lay'))
    base = dict(v, shape='square', tapers=True, run='taper', keep='mid', shape2='same', stand=True, gussets=False, rivets=False, endbars=True, inside=False,
                former=False, along=False, _path=None, build='kit' if kit else 'real')
    for nm, za, zb in (("Lower", 0.0, z0), ("Upper", z0, H)):
        wa, wb = 2 * half(za), 2 * half(zb)
        got, _n = frame_of(dict(base, L=zb - za, W=wa, D=wa, W2=wb, D2=wb)), None
        for n_, ss in finish(got[0], dict(base, L=zb - za), got[1]):
            out.append((("%s %s" % (nm, n_[0].lower() + n_[1:])) if kit else "Body", moved(ss, (0.0, 0.0, za))))
    if not kit:
        out = [("Body", [so for _n, ss in out for so in ss])]
    most = v.get('maxlen', 0.0)
    ba = max(b * 0.85, 2 * THICK[0])
    ta = t if kit else b
    for i, (z, A, d, at) in enumerate(arms):
        nm = "Arm %d" % (i + 1) if len(arms) > 1 else "Arm"
        h0, h1 = half(z), half(z + d)
        q = h0 + b / 2.0                                    # the floor of the arms is a frame that drops over the top of the body
        parts = {1: [], -1: []}
        for s in (1, -1):
            f = parts[s]
            tip = (s * A, 0.0, z)
            for y in (1, -1):
                f.append(flat_bar((s * q, y * q, z), tip, Z, b, ta))
                f.append(flat_bar((0.0, y * q, z), (s * q, y * q, z), Z, b, ta))
            f.append(flat_bar((s * q, -q, z), (s * q, q, z), Z, b, ta))
            m = max(2, int(round((A - q) / max(600.0, 1.7 * q))))
            P = lambda k, y: (s * (q + (A - q) * k / m), y * q * (1.0 - k / float(m)), z)
            for k in range(1, m):
                f.append(flat_bar(P(k, 1), P(k, -1), Z, ba, ta))
            for k in range(m - 1):
                y = 1 if k % 2 else -1
                f.append(flat_bar(P(k, y), P(k + 1, -y), Z, ba, ta))
        cut = kit and most > 300.0 and 2 * A > most
        if cut:
            out += [("%s floor, %s (separate)" % (nm, w_), parts[s]) for s, w_ in ((-1, "left"), (1, "right"))]
        elif kit:
            out.append((nm + " floor (separate)", parts[1] + parts[-1]))
        else:
            out.append(("Arms", parts[1] + parts[-1]))
        for s in (1, -1):                                   # and its two sloping sides, on top of the floor
            for y in (1, -1):
                lo, hi, tip = (s * h0, y * h0, z), (s * h1, y * h1, z + d), (s * (A - b * 0.5), y * ta * 0.5, z)
                n = v_norm(v_cross(v_sub(tip, lo), v_sub(hi, lo)))
                if n[1] * y < 0:
                    n = v_mul(n, -1.0)
                up = v_norm(v_sub(hi, lo))
                rise = b * 0.5 if kit else 0.0
                lo, tip = v_add(lo, v_mul(up, rise)), v_add(tip, v_mul(up, rise))
                f = [flat_bar(lo, tip, n, b, ta), flat_bar(hi, tip, n, b, ta), flat_bar(lo, hi, n, b, ta)]
                m = max(2, int(round((A - h0) / max(700.0, 1.2 * d))))
                last = hi
                for k in range(1, m):
                    e0, e1 = v_lerp(lo, tip, k / float(m)), v_lerp(hi, tip, k / float(m))
                    f += [flat_bar(e0, e1, n, ba, ta), flat_bar(last, e0, n, ba, ta)]
                    last = e1
                out.append(("%s side, %s %s (separate)" % (nm, "right" if s > 0 else "left", "front" if y < 0 else "back"), f) if kit else ("Arms", f))
        if v['ins'] > 100.0:
            for s in (1, -1):
                for j, a in enumerate(at):
                    ss = insulator((s * (a - (b * 0.5 if j == 0 else 0.0)), 0.0, z - ta), v['ins'], 2 * THICK[0] or 20.0, max(t, 1.0), kit)
                    out.append(("%s insulator, %s%s (separate)" % (nm, "right" if s > 0 else "left", " inner" if j else ""), ss) if kit else ("Insulators", ss))
    if not kit:
        got = {}
        for n_, ss in out:
            got.setdefault(n_, []).extend(ss)
        out = [("Pylon", got.pop("Body") + got.pop("Arms", []) + got.pop("Insulators", []))]
    return out


def wire_points(v):
    """Where the wires hang from, on one pylon: (across, height)."""
    H, _z0, _half, arms = pylon_plan(v)
    got = [(s * (a - v['barw'] * 0.5), z - max(0.0, v['ins'])) for z, _A, _d, at in arms for s in (1, -1) for a in at]
    return got, H


def pylon_places(path, span):
    """[(point, which way the line goes there)]: at each end and corner of the line, and evenly in between."""
    P = [tuple(p) for p in path]
    keep = [P[0]]                                           # a curve is lots of short bits: it's followed in longer steps
    for p in P[1:-1]:
        if v_len(v_sub(p, keep[-1])) >= 0.4 * span:
            keep.append(p)
    while len(keep) > 1 and v_len(v_sub(P[-1], keep[-1])) < 0.4 * span:
        keep.pop()
    P = keep + [P[-1]]
    marks = []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        n = max(1, int(round(v_len(v_sub(b, a)) / span)))
        marks += [(v_lerp(a, b, j / float(n)), i, j == 0) for j in range(n)]
    marks.append((P[-1], len(P) - 2, False))
    ways = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(P, P[1:])]
    out = []
    for p, i, corner in marks:
        w = ways[i]
        if corner and i > 0:
            e = (math.cos(ways[i - 1]) + math.cos(w), math.sin(ways[i - 1]) + math.sin(w))
            if math.hypot(*e) > 1e-3:
                w = math.atan2(e[1], e[0])
        out.append((p, w))
    return out


def pylon_item(v):
    kit = v.get('build') == 'kit'
    one = one_pylon(v, kit)
    n_kit = len(one)
    del NOTES[:]
    row = bool(v.get('along'))
    if not row:
        note_("%.1f m high, %.1f m across the arms" % (v['L'] / 1000.0, 2 * max(a[1] for a in pylon_plan(v)[3]) / 1000.0))
        if kit:
            note_("%d flat pieces to glue" % n_kit)
        return one
    span = max(5000.0, v['span'])
    path = v.get('_path')
    if not path or len(path) < 2:
        path = [(0.0, 0.0, 0.0), (span * 2.0, 0.0, 0.0)]
    spots = pylon_places(path, span)
    note_("%d pylons, %.0f m apart at most" % (len(spots), max([v_len(v_sub(b[0], a[0])) for a, b in zip(spots, spots[1:])] or [0.0]) / 1000.0))
    if v.get('_lay'):
        note_("these are the %d pieces for one pylon, so print them %d times. Use thread for the wires" % (n_kit, len(spots)))
        return one
    out = []
    for i, (p, w) in enumerate(spots):
        c, s_ = math.cos(w - math.pi / 2.0), math.sin(w - math.pi / 2.0)
        put = lambda q, c=c, s_=s_, p=p: (p[0] + q[0] * c - q[1] * s_, p[1] + q[0] * s_ + q[1] * c, p[2] + q[2])
        out.append(("Pylon %d" % (i + 1), [so.mapped(put) for _n, ss in one for so in ss]))
    if v.get('wires'):
        pts, H = wire_points(v)
        W_ = []
        r_ = max(16.0, THICK[0] * 0.6)
        for (p, w), (q, w2) in zip(spots, spots[1:]):
            for a, z in pts + [(0.0, H - 20.0)]:
                ca, sa, cb, sb = math.cos(w - math.pi / 2.0), math.sin(w - math.pi / 2.0), math.cos(w2 - math.pi / 2.0), math.sin(w2 - math.pi / 2.0)
                A = (p[0] + a * ca, p[1] + a * sa, p[2] + z)
                B = (q[0] + a * cb, q[1] + a * sb, q[2] + z)
                L = v_len(v_sub(B, A))
                sag = L * v['sag'] / 100.0 * (0.7 if a == 0.0 else 1.0)
                m = 14
                run = [v_add(v_lerp(A, B, k / float(m)), (0.0, 0.0, -4.0 * sag * (k / float(m)) * (1 - k / float(m)))) for k in range(m + 1)]
                W_.append(sweep(run, [r_] * (m + 1), n=6, paint='wire'))
        out.append(("Wires", W_))
        note_("the wires are for show: use thread on the model")
    return out


# ---------------------------------------------------------------------------
# Between two faces, and filling a face
# ---------------------------------------------------------------------------
def tidy_loop(P, tol=0.002):
    """An outline without the points that lie along a straight edge."""
    out = []
    N = len(P)
    for i in range(N):
        a, b, c = P[i - 1], P[i], P[(i + 1) % N]
        if v_len(v_cross(v_norm(v_sub(b, a)), v_norm(v_sub(c, b)))) > tol:
            out.append(b)
    return out if len(out) >= 3 else P


def middle(P):
    """The middle of an outline (by area)."""
    n = v_norm(_newell(P))
    tot, c = 0.0, (0.0, 0.0, 0.0)
    for j in range(1, len(P) - 1):
        a = v_dot(n, v_cross(v_sub(P[j], P[0]), v_sub(P[j + 1], P[0])))
        tot += a
        c = v_add(c, v_mul(v_add(v_add(P[0], P[j]), P[j + 1]), a / 3.0))
    return v_mul(c, 1.0 / tot) if abs(tot) > 1e-9 else P[0]


def two_faces(v):
    fs = v.get('faces2')
    if fs and len(fs) == 2:
        return [tuple(p) for p in fs[0]], [tuple(p) for p in fs[1]]
    note_("just an example: click two shapes in your model")
    a, b, L = 1500.0, 500.0, 4500.0
    return ([(-a, -a, 0.0), (a, -a, 0.0), (a, a, 0.0), (-a, a, 0.0)], [(-b, -b, L), (b, -b, L), (b, b, L), (-b, b, L)])


def join_item(v):
    """A frame from one face to another, whatever their shapes and sizes."""
    P, Q = [tidy_loop(p) for p in two_faces(v)]
    cp, cq = middle(P), middle(Q)
    if v_len(v_sub(cq, cp)) < 10.0:
        raise ValueError("those two faces are in the same place")
    T = v_norm(v_sub(cq, cp))
    # both going round the same way, looking along the frame
    for face in (P, Q):
        d = v_dot(_newell(face), T)
        if abs(d) < 0.05 * v_len(_newell(face)):
            raise ValueError("one of those faces is edge on to the other. They need to face each other, more or less")
        if d < 0:
            face.reverse()
    many = int(v.get('nsides', 8))
    kp, kq = (len(P) if len(P) <= 12 else many), (len(Q) if len(Q) <= 12 else many)
    K = max(kp, kq)
    ex = perp_up(T, Z)
    ey = v_cross(T, ex)

    def flat2(face, c):
        return [(v_dot(v_sub(p, c), ex), v_dot(v_sub(p, c), ey)) for p in face]

    def back(face, c, q):                                          # from the view down the frame on to the face itself
        n = v_norm(_newell(face))
        o = v_add(v_mul(ex, q[0]), v_mul(ey, q[1]))
        return v_add(v_add(c, o), v_mul(T, -v_dot(o, n) / v_dot(T, n)))
    A2, B2 = flat2(P, cp), flat2(Q, cq)
    if len(P) == K and len(Q) == K:
        a, b = P, Q
    else:
        lead, lc, l2, other, oc, o2 = (P, cp, A2, Q, cq, B2) if len(P) == K else (Q, cq, B2, P, cp, A2) if len(Q) == K else (None, None, None, None, None, None)
        if lead is None:                                            # two round ones
            angs = [2 * math.pi * i / K for i in range(K)]
            a = [back(P, cp, ray_hit(A2, t)) for t in angs]
            b = [back(Q, cq, ray_hit(B2, t)) for t in angs]
        else:
            angs = [math.atan2(y, x) for x, y in l2]
            got = [ray_hit(o2, t) for t in angs]
            if len(other) < K:                                      # keep its corners sharp
                used = set()
                for q in o2:
                    t0 = math.atan2(q[1], q[0])
                    j = min((i for i in range(K) if i not in used), key=lambda i: abs((angs[i] - t0 + math.pi) % (2 * math.pi) - math.pi))
                    used.add(j)
                    got[j] = q
            made = [back(other, oc, q) for q in got]
            a, b = (lead, made) if lead is P else (made, lead)
    # turn one round until the corners line up best
    pa, pb = flat2(a, cp), flat2(b, cq)
    ra, rb = max(math.hypot(*q) for q in pa) or 1.0, max(math.hypot(*q) for q in pb) or 1.0
    best = min(range(K), key=lambda s: sum((pa[i][0] / ra - pb[(i + s) % K][0] / rb) ** 2 + (pa[i][1] / ra - pb[(i + s) % K][1] / rb) ** 2 for i in range(K)))
    b = [b[(i + best) % K] for i in range(K)]
    fr = Frame([list(a), list(b)], [T], True, v['bay'], bool(v.get('even', True)))
    return finish(fr, v, v_len(v_sub(cq, cp)))


def one_face(v):
    f = v.get('face1')
    if f:
        return [tuple(p) for p in f['loop']], [[tuple(p) for p in h] for h in f.get('holes') or []], (tuple(f['n']) if f.get('n') else None)
    note_("just an example: click a shape in your model")
    return [(0.0, 0.0, 0.0), (3000.0, 0.0, 0.0), (3000.0, 0.0, 1400.0), (1500.0, 0.0, 2200.0), (0.0, 0.0, 1400.0)], [], None


def fill_item(v):
    """Lattice filling a face, with a frame round its edge."""
    loop, holes, n = one_face(v)
    c, b, t, tb = sizes_of(v)
    pc, pb = v['_paint']
    N0 = v_norm(_newell(loop))
    n = N0 if n is None or v_dot(n, N0) == 0 else v_norm(n)
    if v_dot(N0, n) < 0:
        loop = list(reversed(loop))
    loop = tidy_loop(loop, 1e-5)
    u = perp_up(n, Z)                                               # up the face (or away from you, if it's level)
    if abs(v_dot(n, Z)) > 0.98:
        e = max(((v_len(v_sub(loop[i], loop[i - 1])), v_sub(loop[i], loop[i - 1])) for i in range(len(loop))), key=lambda q: q[0])[1]
        u = v_norm(v_cross(n, v_norm(e)))
    r = v_cross(u, n)
    o = loop[0]
    to2 = lambda p: (v_dot(v_sub(p, o), r), v_dot(v_sub(p, o), u))
    to3 = lambda q, z=0.0: v_add(o, v_add(v_add(v_mul(r, q[0]), v_mul(u, q[1])), v_mul(n, z)))
    P = [to2(p) for p in loop]
    if area2(P) < 0:
        P.reverse()
    H = [[to2(p) for p in h] for h in holes]
    H = [h if area2(h) > 0 else list(reversed(h)) for h in H]
    convex = all((P[(i + 1) % len(P)][0] - P[i][0]) * (P[(i + 2) % len(P)][1] - P[(i + 1) % len(P)][1])
                 - (P[(i + 1) % len(P)][1] - P[i][1]) * (P[(i + 2) % len(P)][0] - P[(i + 1) % len(P)][0]) > -1e-6 for i in range(len(P)))
    x0, x1 = min(p[0] for p in P), max(p[0] for p in P)
    y0, y1 = min(p[1] for p in P), max(p[1] for p in P)
    gap = max(v['mesh'], b * 1.6)
    ang = math.radians(max(10.0, min(80.0, v.get('fang', 45.0))))
    fams = {'diamond': [ang, math.pi - ang], 'grid': [0.0, math.pi / 2], 'slant': [ang], 'up': [math.pi / 2], 'level': [0.0]}[v.get('fill', 'diamond')]
    cen = ((x0 + x1) / 2.0, (y0 + y1) / 2.0)
    lines = []
    for q, a in enumerate(fams):
        d = (math.cos(a), math.sin(a))
        nn = (-d[1], d[0])
        ks = [(p[0] - cen[0]) * nn[0] + (p[1] - cen[1]) * nn[1] for p in P]
        i0, i1 = int(math.ceil((min(ks)) / gap - 0.5)), int(math.floor((max(ks)) / gap - 0.5))
        lines += [(q, (cen[0] + nn[0] * gap * (i + 0.5), cen[1] + nn[1] * gap * (i + 0.5)), d) for i in range(i0, i1 + 1)]
    if len(lines) > 600:
        raise ValueError("that's %d bars: make the gap between them bigger" % len(lines))
    note_("%.2f x %.2f m, %d bars" % ((x1 - x0) / 1000.0, (y1 - y0) / 1000.0, len(lines)))
    if v.get('build', 'kit') != 'real' and convex and not H:
        cells = [(P, [c] * len(P))]
        for _q, p, d in lines:
            cells = [w for po, of in cells for w in cut_poly(po, of, p, d, b / 2.0)]
        cg = gaps_of(cells, max(3.0, b * 0.35), P, [c] * len(P))
        T_ = max(v['pt'], HIGH[0] or WALL[0], 1.0)
        so = plate_solid(pc)
        gs = [g for _p, g in cg if g]
        for z, way in ((0.0, n), (-T_, v_mul(n, -1.0))):
            tess = []
            for po, g in cg:
                tess += [[to3(p, z) for p in tri] for tri in (ring_tris(po, g) if g else [po])]
            add_plate(so, [to3(p, z) for p in P], [[to3(p, z) for p in g] for g in gs], tess, way)
        for g in gs + [P]:
            m = (sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g))
            for i in range(len(g)):
                p, q = g[i], g[(i + 1) % len(g)]
                nn = (q[1] - p[1], p[0] - q[0])
                way = v_add(v_mul(r, nn[0]), v_mul(u, nn[1]))
                add_facing(so, [to3(p), to3(q), to3(q, -T_), to3(p, -T_)], way if g is P else v_mul(way, -1.0))
        return [("Lattice", [so])]
    if v.get('build', 'kit') != 'real':
        note_("this face has a corner that goes inwards or a hole in it, so every bar is made on its own")
    out = []
    deep = max(t, WALL[0]) if v['chordkind'] in ('angle', 'flat') else c
    out += [border(q, c, deep, to3, pc, hole) for q, hole in [(P, False)] + [(h, True) for h in H]]
    rings = [P] + H
    for q, p, d in lines:
        hits = []
        for R in rings:
            for i in range(len(R)):
                a, e = R[i], R[(i + 1) % len(R)]
                da = (a[0] - p[0]) * -d[1] + (a[1] - p[1]) * d[0]
                de = (e[0] - p[0]) * -d[1] + (e[1] - p[1]) * d[0]
                if (da > 0) != (de > 0):
                    f = da / (da - de)
                    z = (a[0] + (e[0] - a[0]) * f, a[1] + (e[1] - a[1]) * f)
                    along_ = math.hypot(e[0] - a[0], e[1] - a[1]) or 1.0
                    sn = abs(d[0] * (e[1] - a[1]) - d[1] * (e[0] - a[0])) / along_
                    hits.append(((z[0] - p[0]) * d[0] + (z[1] - p[1]) * d[1], min(c * 0.6 / max(sn, 0.25), c * 2.0)))
        hits.sort()
        for (s0, k0), (s1, k1) in zip(hits[::2], hits[1::2]):
            s0, s1 = s0 + k0, s1 - k1
            if s1 - s0 > b * 0.5:
                A, B = (p[0] + d[0] * s0, p[1] + d[1] * s0), (p[0] + d[0] * s1, p[1] + d[1] * s1)
                th = tb if v['barkind'] in ('flat', 'angle') else b
                out.append(bar(to3(A), to3(B), n, v['barkind'], b, tb, -deep / 2.0 + (th * 0.42 if q else -th * 0.42) * (1 if len(fams) > 1 else 0), pb))
    return [("Lattice", [so for so in out if so is not None])]


def border(P, c, t, to3, paint, hole):
    """The frame round an outline: one closed shape, its corners mitred."""
    offs = [c] * len(P)
    N = len(P)
    inn = []
    for i in range(N):
        a, b, d = P[i - 1], P[i], P[(i + 1) % N]
        d0, d1 = _unit2(a, b), _unit2(b, d)
        n0, n1 = (-d0[1], d0[0]), (-d1[1], d1[0])
        k = 1.0 + n0[0] * n1[0] + n0[1] * n1[1]
        w = c * (-1.0 if hole else 1.0) / max(k, 0.12)
        inn.append((b[0] + (n0[0] + n1[0]) * w, b[1] + (n0[1] + n1[1]) * w))
    so = Solid(paint)
    for i in range(N):
        j = (i + 1) % N
        A, B, C, D = P[i], P[j], inn[j], inn[i]
        so.add([to3(A), to3(B), to3(C), to3(D)])
        so.add([to3(D, -t), to3(C, -t), to3(B, -t), to3(A, -t)])
        so.add([to3(B), to3(A), to3(A, -t), to3(B, -t)])
        so.add([to3(D), to3(C), to3(C, -t), to3(D, -t)])
    return so.fix()


def _unit2(a, b):
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)


# ---------------------------------------------------------------------------
# The catalogue
# ---------------------------------------------------------------------------
SIZES = {
    'L': ("Length or height", 200.0, 200000.0, MM, 250.0, "How long it is, end to end (or how high, for a tower). With a line selected in your model it's as long as the line."),
    'W': ("Width, big end", 60.0, 40000.0, MM, 50.0, "How wide it is at its biggest."),
    'D': ("Depth, big end", 60.0, 40000.0, MM, 50.0, "How deep (top to bottom) it is at its biggest."),
    'W2': ("Width, small end", 40.0, 40000.0, MM, 50.0, "How wide it is at the other end."),
    'D2': ("Depth, small end", 40.0, 40000.0, MM, 50.0, "How deep it is at the other end."),
    'end1': ("Taper at the first end", 0.0, 60000.0, MM, 250.0, "How long the thin part is at the end it starts from."),
    'end2': ("Taper at the far end", 0.0, 60000.0, MM, 250.0, "How long the thin part is at the other end."),
    'waist': ("Height the legs spread to", 200.0, 100000.0, MM, 250.0, "Below this the legs spread out. Above it the tower is slim."),
    'Wm': ("Width where they meet", 60.0, 40000.0, MM, 50.0, "How wide the tower is where the spread legs finish."),
    'Dm': ("Depth where they meet", 60.0, 40000.0, MM, 50.0, "How deep the tower is where the spread legs finish."),
    'rise': ("Curve up by", 0.0, 60000.0, MM, 100.0, "0 is straight. Any more and it's arched up by this much in the middle."),
    'bay': ("Length of each bay", 40.0, 20000.0, MM, 50.0, "How far apart the bars meet along the uprights. Smaller gives more bars."),
    'mesh': ("Gap between the bars", 20.0, 5000.0, MM, 25.0, "From the middle of one bar to the middle of the next."),
    'fang': ("Slant of the bars", 10.0, 80.0, " degrees", 5.0, "45 is square on. Higher is steeper."),
    'nsides': ("Sides (round shapes)", 5.0, 24.0, "", 1.0, "How many uprights a round frame has."),
    'chord': ("Uprights: size", 5.0, 1000.0, MM, 5.0, "How wide the corner pieces (the main long ones) are."),
    'ct': ("Uprights: thickness", 1.0, 200.0, MM, 1.0, "How thick the metal is."),
    'pt': ("Thickness of the sides", 1.0, 1000.0, MM, 5.0, "How thick the flat pieces are. Thin ones bend round a former easily: about half a millimetre when printed is right."),
    'barw': ("Bars: width", 3.0, 800.0, MM, 5.0, "How wide the bars between the uprights are."),
    'bt': ("Bars: thickness", 1.0, 200.0, MM, 1.0, "How thick the bars are."),
    'frad': ("Radius of the bend", 0.0, 50000.0, MM, 50.0, "To the inside of the piece you're bending. 0 for a sharp fold."),
    'fturn': ("Angle to bend it", 5.0, 180.0, " degrees", 5.0, "How far round it bends. 90 is a square corner."),
    'fwide': ("Width of the former", 100.0, 60000.0, MM, 100.0, "A bit wider than the piece you're bending."),
    'flead': ("Flat part each side", 0.0, 30000.0, MM, 50.0, "How far it goes on straight after the bend."),
    'armz': ("Height of the lowest arm", 1000.0, 100000.0, MM, 500.0, "The body tapers quickly up to here and slowly above it."),
    'armgap': ("Arms apart", 500.0, 30000.0, MM, 250.0, "From one pair of arms up to the next."),
    'arm1': ("Lowest arm reaches out", 500.0, 40000.0, MM, 250.0, "From the middle of the pylon to the tip of the arm."),
    'arm2': ("Second arm reaches out", 500.0, 40000.0, MM, 250.0, "From the middle of the pylon to the tip of the arm."),
    'arm3': ("Top arm reaches out", 500.0, 40000.0, MM, 250.0, "From the middle of the pylon to the tip of the arm."),
    'armd': ("Depth of the arms", 200.0, 10000.0, MM, 100.0, "How deep they are where they meet the body."),
    'ins': ("Insulators: length", 0.0, 8000.0, MM, 100.0, "The strings of discs that the wires hang from. 0 for none."),
    'span': ("Pylons apart", 5000.0, 500000.0, MM, 5000.0, "Real ones are often 300 m or more apart, which is nearly 4 m at 1:80, so most layouts squeeze them up."),
    'sag': ("Wires droop by", 0.0, 15.0, " %", 0.5, "How far they hang down in the middle, for each length of wire."),
    'maxlen': ("Longest piece to print", 0.0, 60000.0, MM, 500.0, "Full size. Longer sides are cut at a cross bar. 0 = don't cut. A 200 mm bed at 1:80 is 16000 full size."),
}
CHOICES = {
    'pystyle': ("Arms", [("Three pairs (UK)", 'three'), ("Two pairs, lower one wider (Europe)", 'two'), ("One wide pair (Europe)", 'one')], "How the arms are set out."),
    'shape': ("Shape", SHAPES, "What it looks like end on."),
    'shape2': ("Shape at the small end", SHAPES2, "It can change shape on the way, such as square to round."),
    'run': ("How it tapers", RUNS, "Straight, like a crane jib, or like a tower with spread legs."),
    'keep': ("When it tapers", KEEPS, "Keep one edge straight, as on many crane jibs and brackets."),
    'pattern': ("Pattern", PATTERNS, "How the bars go between the uprights."),
    'fill': ("Pattern", FILLS, "How the bars fill the face."),
    'chordkind': ("Uprights made of", CHORDS, "The main corner pieces."),
    'barkind': ("Bars made of", BARS, "The lighter pieces between them."),
    'build': ("Build it as", BUILDS, "Real steelwork looks best. One clean piece has no loose ends and is easier to slice."),
    'joint': ("Corners to glue", JOINTS, "Butt is easiest. Mitred looks neatest."),
}
TICKS = {
    'along': ("Follow a line I've drawn", "Click a line in your model and it's built along it, corners and all, instead of to the length typed."),
    'former': ("Make a former to bend it on", "Worked out for you, so there's nothing to type in. A solid block the right shape to bend the flat pieces on. Warm the strip in hot water or with a hair dryer first, and hold it till it's cool."),
    'tapers': ("Tapers from a big end to a small end", "Ticked, the two ends can be different sizes."),
    'even': ("Bays get shorter as it tapers", "Keeps the bars at the same slant all the way, as on a real jib or tower."),
    'endbars': ("Bars across the ends", "A frame round each end."),
    'inside': ("Cross braces inside", "An X across the inside at every other bay, to keep it square."),
    'gussets': ("Corner plates", "A plate where the bars meet the uprights, for the old riveted look."),
    'rivets': ("Rivets", "Rivet heads where the bars are fixed. Lovely in resin, but it makes the model heavier."),
    'stand': ("Stand it up", "Ticked it goes up from the ground. Unticked it lies along."),
    'wires': ("Put the wires on", "For show in your model. On the layout, thin thread looks best."),
    'takeface': ("Take the face away afterwards", "The lattice goes in place of the face you picked."),
}
OPT_DEF = dict(L=6000.0, W=600.0, D=600.0, W2=200.0, D2=200.0, end1=2000.0, end2=2000.0, waist=6000.0, Wm=1200.0, Dm=1200.0, rise=0.0, bay=600.0, mesh=300.0, fang=45.0,
               nsides=8.0, chord=75.0, ct=10.0, barw=50.0, bt=8.0, pt=0.0, former=False, frad=500.0, fturn=90.0, fwide=2000.0, flead=800.0, maxlen=0.0, shape='square', shape2='same', run='taper', keep='mid', pattern='zig', fill='diamond',
               chordkind='angle', barkind='flat', build='real', along=False, joint='butt', tapers=False, even=True, endbars=True, inside=False, gussets=False, rivets=False,
               stand=False, takeface=False, pystyle='three', armz=24000.0, armgap=8000.0, arm1=8000.0, arm2=10000.0, arm3=7000.0, armd=2200.0, ins=4000.0, span=80000.0, sag=3.0, wires=True)
STEEL_ = ['chordkind', 'chord', 'ct', 'pt', 'barkind', 'barw', 'bt', 'gussets', 'rivets']
FR_ = ['build', 'joint', 'maxlen', 'shape', 'nsides', 'tapers', 'shape2', 'run', 'keep', 'L', 'W', 'D', 'W2', 'D2', 'end1', 'end2', 'waist', 'Wm', 'Dm', 'rise', 'pattern', 'bay',
       'even', 'endbars', 'inside', 'stand', 'former', 'along'] + STEEL_
JN_ = ['build', 'joint', 'pattern', 'bay', 'even', 'nsides', 'endbars', 'inside', 'former', 'maxlen'] + STEEL_
FL_ = ['build', 'fill', 'mesh', 'fang', 'chordkind', 'chord', 'ct', 'pt', 'barkind', 'barw', 'bt', 'takeface']
PY_ = ['build', 'pystyle', 'L', 'W', 'Wm', 'W2', 'armz', 'armgap', 'arm1', 'arm2', 'arm3', 'armd', 'ins', 'pattern', 'bay', 'even', 'joint', 'maxlen', 'chordkind', 'chord', 'ct', 'pt', 'barkind',
       'barw', 'bt', 'along', 'span', 'sag', 'wires']
P132 = dict(L=26000.0, W=4600.0, Wm=1500.0, W2=450.0, armz=15000.0, armgap=3700.0, arm1=3500.0, arm2=4100.0, arm3=3200.0, armd=1300.0, ins=1700.0, pattern='x', bay=2600.0, chord=130.0, barw=65.0, bt=8.0,
            tapers=True, stand=True, maxlen=16000.0)
P400 = dict(P132, L=46000.0, W=7600.0, Wm=2400.0, W2=650.0, armz=24500.0, armgap=8000.0, arm1=8200.0, arm2=10200.0, arm3=7000.0, armd=2300.0, ins=4000.0, bay=4300.0, chord=200.0, ct=16.0, barw=100.0, bt=10.0)
CATALOGUE_X = [
    ("From my model", [
        ("Join two faces I've drawn", 'join', join_item, JN_, dict(pattern='x', bay=900.0)),
        ("Fill a face with lattice", 'fill', fill_item, FL_, dict(chord=60.0, barw=40.0)),
        ("Close mesh in a face", 'meshfill', fill_item, FL_, dict(fill='grid', mesh=100.0, chord=40.0, barw=12.0, bt=6.0, ct=8.0)),
        ("Follow my line", 'follow', frame_item, FR_, dict(L=8000.0, W=500.0, D=500.0, rise=0.0, along=True)),
    ]),
    ("Straight frames", [
        ("Square lattice frame", 'square', frame_item, FR_, dict()),
        ("Square frame, X braced", 'squarex', frame_item, FR_, dict(pattern='x', W=900.0, D=900.0, bay=900.0, chord=90.0)),
        ("Triangle frame, round tube", 'trirod', frame_item, FR_, dict(shape='tri', chordkind='round', barkind='round', chord=50.0, barw=25.0, W=500.0, D=430.0, bay=450.0, pattern='zig')),
        ("Square frame, round tube", 'sqtube', frame_item, FR_, dict(chordkind='round', barkind='round', chord=50.0, barw=25.0, W=400.0, D=400.0, bay=400.0)),
        ("Square frame, square tube", 'boxtube', frame_item, FR_, dict(chordkind='sq', barkind='sq', chord=80.0, barw=50.0, W=800.0, D=800.0, bay=900.0, pattern='n')),
        ("Round frame", 'round', frame_item, FR_, dict(shape='round', chordkind='round', barkind='round', chord=60.0, barw=40.0, W=1500.0, D=1500.0, bay=900.0, pattern='x', L=5000.0, stand=True)),
        ("Timber braced frame", 'timber', frame_item, FR_, dict(chordkind='timber', barkind='timber', chord=200.0, barw=120.0, W=2000.0, D=2000.0, bay=2200.0, pattern='x', L=6600.0, stand=True)),
    ]),
    ("Tapered: big end to small end", [
        ("Big square to small square", 'taper', frame_item, FR_, dict(tapers=True, W=1500.0, D=1500.0, W2=400.0, D2=400.0, bay=1100.0, pattern='x')),
        ("Tapered to a point (mast)", 'mast', frame_item, FR_, dict(tapers=True, W=1000.0, D=1000.0, W2=180.0, D2=180.0, L=12000.0, bay=900.0, pattern='zig', stand=True)),
        ("One edge straight, one sloping", 'wedge', frame_item, FR_, dict(tapers=True, keep='top', W=600.0, D=1200.0, W2=600.0, D2=300.0, L=5000.0, bay=800.0, pattern='zigv')),
        ("Three-legged mast, tube", 'mast3', frame_item, FR_, dict(tapers=True, shape='tri', chordkind='round', barkind='round', chord=70.0, barw=35.0, W=1200.0, D=1040.0, W2=300.0, D2=260.0, L=12000.0, bay=1000.0,
                                                                   pattern='x', stand=True)),
        ("Square to round", 'sqround', frame_item, FR_, dict(tapers=True, shape2='round', W=2000.0, D=2000.0, W2=1000.0, D2=1000.0, L=4000.0, bay=1000.0, pattern='zigv', chordkind='round', barkind='round', chord=60.0, barw=35.0, stand=True)),
        ("Round to round", 'rdround', frame_item, FR_, dict(tapers=True, shape='round', W=2400.0, D=2400.0, W2=1200.0, D2=1200.0, L=4500.0, bay=1000.0, pattern='x', chordkind='round', barkind='round', chord=60.0, barw=35.0, stand=True)),
    ]),
    ("Crane jibs and masts", [
        ("Crane jib, riveted", 'jib', frame_item, FR_, dict(tapers=True, run='jib', W=1100.0, D=1100.0, W2=350.0, D2=300.0, L=14000.0, end1=4500.0, end2=4500.0, bay=900.0, pattern='zigv', gussets=True)),
        ("Crane jib, modern tube", 'jibtube', frame_item, FR_, dict(tapers=True, run='jib', W=1200.0, D=1200.0, W2=500.0, D2=300.0, L=18000.0, end1=4000.0, end2=4000.0, bay=1100.0, pattern='zig', chordkind='round', barkind='round',
                                                                    chord=90.0, barw=45.0)),
        ("Tower crane mast", 'tcmast', frame_item, FR_, dict(chordkind='sq', barkind='angle', chord=150.0, barw=80.0, bt=80.0, W=1800.0, D=1800.0, L=15000.0, bay=1500.0, pattern='zigv', stand=True)),
        ("Tower crane jib, triangle", 'tcjib', frame_item, FR_, dict(shape='tri', chordkind='round', barkind='round', chord=100.0, barw=50.0, W=1200.0, D=1300.0, L=20000.0, bay=1200.0, pattern='zigv')),
        ("Derrick mast, square", 'derrick', frame_item, FR_, dict(W=700.0, D=700.0, L=9000.0, bay=700.0, pattern='zig', gussets=True, stand=True)),
    ]),
    ("Towers", [
        ("Tower with spread legs", 'tower', frame_item, FR_, dict(tapers=True, run='tower', W=4000.0, D=4000.0, Wm=1300.0, Dm=1300.0, W2=700.0, D2=700.0, L=16000.0, waist=8000.0, bay=2200.0, pattern='x', chord=110.0, barw=65.0, stand=True)),
        ("Water tower legs", 'watertower', frame_item, FR_, dict(tapers=True, W=3600.0, D=3600.0, W2=2800.0, D2=2800.0, L=6000.0, bay=2000.0, pattern='x', chord=150.0, ct=14.0, barw=60.0, even=False, stand=True)),
        ("Wind pump tower", 'windpump', frame_item, FR_, dict(tapers=True, W=2600.0, D=2600.0, W2=350.0, D2=350.0, L=11000.0, bay=2000.0, pattern='x', chord=60.0, ct=8.0, barw=35.0, bt=6.0, stand=True)),
        ("Floodlight tower", 'flood', frame_item, FR_, dict(tapers=True, W=2200.0, D=2200.0, W2=600.0, D2=600.0, L=18000.0, bay=1800.0, pattern='k', chord=90.0, barw=50.0, stand=True)),
        ("Lattice signal or lamp post", 'post', frame_item, FR_, dict(tapers=True, W=380.0, D=380.0, W2=200.0, D2=200.0, L=7000.0, bay=330.0, pattern='close', chord=45.0, ct=6.0, barw=22.0, bt=5.0, even=False, stand=True)),
    ]),
    ("Electricity pylons", [
        ("Electricity pylon, 132 kV", 'pyl132', pylon_item, PY_, dict(P132)),
        ("Electricity pylon, large 400 kV", 'pyl400', pylon_item, PY_, dict(P400)),
        ("Pylon, two pairs of arms", 'pyltwo', pylon_item, PY_, dict(P400, pystyle='two', L=44000.0, armz=27000.0, armgap=9500.0, arm1=13000.0, arm2=8500.0, armd=2600.0)),
        ("Pylon, one wide pair", 'pylone', pylon_item, PY_, dict(P400, pystyle='one', L=32000.0, armz=25000.0, arm1=13000.0, W=6000.0, armd=2600.0)),
        ("Power line along my line", 'pyline', pylon_item, PY_, dict(P132, along=True)),
    ]),
    ("Girders", [
        ("Zigzag girder (Warren)", 'warren', frame_item, FR_, dict(shape='flat', D=1200.0, L=12000.0, bay=1200.0, pattern='zig', chord=120.0, barw=80.0)),
        ("N girder (Pratt)", 'pratt', frame_item, FR_, dict(shape='flat', D=1500.0, L=12000.0, bay=1200.0, pattern='nn', chord=120.0, barw=80.0, gussets=True)),
        ("X girder", 'xgird', frame_item, FR_, dict(shape='flat', D=1400.0, L=11200.0, bay=1400.0, pattern='x', chord=120.0, barw=70.0)),
        ("Close lattice girder", 'close', frame_item, FR_, dict(shape='flat', D=1300.0, L=9000.0, bay=430.0, pattern='close', chord=100.0, barw=50.0)),
        ("K girder", 'kgird', frame_item, FR_, dict(shape='flat', D=1800.0, L=12000.0, bay=1200.0, pattern='k', chord=120.0, barw=70.0)),
        ("Arched girder", 'arch', frame_item, FR_, dict(shape='flat', D=700.0, L=9000.0, rise=1500.0, bay=650.0, pattern='zigv', chord=90.0, barw=50.0)),
        ("Box girder, close lattice", 'boxclose', frame_item, FR_, dict(W=900.0, D=1200.0, L=9000.0, bay=400.0, pattern='close', chord=100.0, barw=45.0)),
        ("Tapered bracket", 'bracket', frame_item, FR_, dict(shape='flat', tapers=True, keep='top', D=900.0, D2=200.0, L=2400.0, bay=450.0, pattern='zigv', chord=70.0, barw=45.0)),
    ]),
    ("Formers to bend over", [
        ("Former for any curve or angle", 'bendformer', former_item, ['fwide', 'frad', 'fturn', 'flead'], dict(along=True)),
    ]),
]
CATALOGUE = [(c, [(n, k, f) for n, k, f, _p, _d in items]) for c, items in CATALOGUE_X]
ITEM_KEYS = {k: list(p) for _c, items in CATALOGUE_X for _n, k, _f, p, _d in items}
ITEM_DEF = {k: dict(OPT_DEF, **d) for _c, items in CATALOGUE_X for _n, k, _f, _p, d in items}
for _d in ITEM_DEF.values():                                       # flat pieces: half as thick as the uprights are wide
    _d['pt'] = _d['pt'] or float(max(1, round(_d['chord'] * 0.5)))
FACE_KINDS = {'join': 2, 'fill': 1, 'meshfill': 1}
PYLONS = ('pyl132', 'pyl400', 'pyltwo', 'pylone', 'pyline')


# 1.1: the few that matter are always on the Sizes page. The rest are behind its More choices button, in groups.
MAIN_ROWS = ['build', 'pystyle', 'span', 'pattern', 'fill', 'L', 'W', 'D', 'W2', 'D2', 'bay', 'mesh', 'former', 'fwide', 'along', 'wires']
MORE_ROWS = [("The arms", ['armz', 'armgap', 'arm1', 'arm2', 'arm3', 'armd', 'ins', 'sag']),
             ("The shape", ['shape', 'nsides', 'tapers', 'shape2', 'run', 'keep', 'waist', 'Wm', 'Dm', 'end1', 'end2', 'rise', 'fang', 'even', 'stand']),
             ("What it's made of", ['chordkind', 'chord', 'ct', 'pt', 'barkind', 'barw', 'bt']),
             ("Extras", ['gussets', 'rivets', 'inside', 'endbars', 'takeface']),
             ("The bend, if you haven't drawn a line", ['frad', 'fturn', 'flead']),
             ("Flat pieces", ['joint', 'maxlen'])]
PAIRS = {'W': 'D', 'W2': 'D2', 'Wm': 'Dm'}                   # square things: the depth follows the width


def even_depth(v, w):
    """The depth that goes with width w: the same for a square or a circle, and for a triangle with three equal sides."""
    return w * (math.sqrt(3.0) / 2.0 if v.get('shape') in ('tri', 'trid') else 1.0)


def page_rows(keys, v, more):
    """The Sizes page's rows, top to bottom: names of sizes, '+' for the button and ('h', words) for a heading. Second: the
    depths left off because they're the same as the width (they follow it)."""
    same = set(d for w, d in PAIRS.items() if w in keys and d in keys and abs(even_depth(v, float(v[w])) - float(v[d])) < 0.5 + 0.01 * float(v[w]) * (v.get('shape') in ('tri', 'trid'))) if not more else set()
    rows = [k for k in MAIN_ROWS if k in keys and k not in same]
    if 'rise' in keys and v.get('rise') and not more:
        rows.append('rise')
    if any(k not in rows for k in keys):
        rows.append('+')
    if more:
        for head, ks in MORE_ROWS:
            ks = [k for k in ks if k in keys]
            if ks:
                rows += [('h', head)] + ks
    return rows, same


def wraps(kind, v):
    """True if it comes out as a strip to bend round, made flat."""
    if kind == 'join':
        ns = [len(f) for f in v.get('faces2') or []]
        return bool(ns) and max(n if n <= 12 else int(v.get('nsides', 8)) for n in ns) > 6
    if kind in FACE_KINDS or 'shape' not in ITEM_KEYS.get(kind, []):
        return False
    return int(v.get('nsides', 8)) > 6 and (v.get('shape') == 'round' or (v.get('shape2') == 'round' and bool(v.get('tapers')) and v.get('run') == 'taper' and v.get('shape') != 'flat'))


def bends(kind, v):
    """True if its flat pieces need bending to go together."""
    return wraps(kind, v) or (kind not in FACE_KINDS and kind not in PYLONS and v.get('shape') in ('square', 'flat') and bool(v.get('tapers')) and v.get('run') in ('jib', 'tower')
                              and v.get('shape') == 'square' and v.get('joint', 'butt') == 'butt' and kind != 'bendformer')


def shown_keys(kind, v):
    """The sizes and choices that change this item as it's set now."""
    ks = list(ITEM_KEYS.get(kind, []))
    off = set()
    if kind in PYLONS:
        off |= {'arm3'} if v.get('pystyle') == 'two' else {'arm2', 'arm3', 'armgap'} if v.get('pystyle') == 'one' else set()
        off |= {'build', 'ct', 'chordkind', 'barkind', 'bt'} if v.get('build') == 'kit' else {'pt', 'joint', 'maxlen'}
        if kind == 'pyline':
            off.add('along')
        if not v.get('along'):
            off |= {'span', 'sag', 'wires'}
        elif not v.get('wires'):
            off.add('sag')
        return [k for k in ks if k not in off]
    how = v.get('build', 'kit')
    if how != 'kit' or (kind not in FACE_KINDS and v.get('shape') != 'square'):
        off.add('joint')
    if how != 'kit':
        off.add('maxlen')
    if how == 'real':
        off.add('pt')
    if how == 'kit':
        off.add('build')
    if how == 'kit' and wraps(kind, v):
        off |= {'gussets', 'rivets'}
    if how != 'kit' or not bends(kind, v):
        off.add('former')
    if v.get('along') and kind != 'bendformer':
        off |= {'L', 'stand', 'rise'}
    if kind == 'follow':
        off.add('along')
    if kind == 'bendformer' and v.get('_path'):
        off |= {'frad', 'fturn', 'flead'}
    if how != 'real':
        off.add('ct')
    if how != 'real':
        off |= {'chordkind', 'barkind', 'bt', 'inside', 'endbars'}
    if kind not in FACE_KINDS:
        sh, sh2, tp, run = v.get('shape'), v.get('shape2'), v.get('tapers'), v.get('run')
        if sh == 'flat':
            off |= {'W', 'W2', 'Wm', 'inside', 'shape2'}
        if sh != 'round' and not (tp and run == 'taper' and sh2 == 'round'):
            off.add('nsides')
        if not tp:
            off |= {'shape2', 'run', 'keep', 'W2', 'D2', 'even'}
        if not tp or run != 'jib':
            off |= {'end1', 'end2'}
        if not tp or run != 'tower':
            off |= {'waist', 'Wm', 'Dm'}
        if run != 'taper':
            off.add('shape2')
        if v.get('stand'):
            off.add('rise')
        if sh in ('tri', 'trid', 'round'):
            off.add('inside')
    if v.get('chordkind') in ('round', 'sq', 'timber') and how == 'real' and kind not in ('fill', 'meshfill'):
        off.add('ct')
    if v.get('barkind') in ('round', 'sq', 'timber'):
        off.add('bt')
    if 'fill' in ks and v.get('fill') not in ('diamond', 'slant'):
        off.add('fang')
    return [k for k in ks if k not in off]


def _mp(m):
    if m is None:
        return lambda p: p

    def f(p):
        q = m.map(QVector3D(*p))
        return (q.x(), q.y(), q.z())
    return f


def world_faces(ents):
    """Every face of what's selected, as points in the model's metres."""
    out = []

    def take(f, mp):
        ps = [_pos(p) for p in _items(getattr(f, 'vertices', None))]
        if len(ps) >= 3 and all(p is not None for p in ps):
            out.append([mp(p) for p in ps])
    for e in ents:
        if _r_is_group(e):
            for g, m in _r_iter_placements(e):
                mp = _mp(m)
                for f in _items(getattr(getattr(g, 'mesh', None), 'faces', None)):
                    take(f, mp)
        elif _r_is_face(e):
            take(e, lambda p: p)
    return out


def _bbox(groups):
    lo, hi = [1e18] * 3, [-1e18] * 3
    for _n, sols in groups:
        for so in sols:
            for pts, _pk in drawn(so):
                for p in pts:
                    for i in range(3):
                        lo[i] = min(lo[i], p[i])
                        hi[i] = max(hi[i], p[i])
    return lo, hi


VIEW = v_norm((-0.9, -1.35, 0.85))
LIGHT = v_norm((-0.6, -0.4, 1.0))


def _split_big(pts, max_len, out):
    """Big faces cut into small triangles, so the painter's sort draws small raised details in front of them."""
    tris = [(pts[0], pts[j], pts[j + 1]) for j in range(1, len(pts) - 1)]
    while tris:
        a, b, c = tris.pop()
        la, lb, lc = v_len(v_sub(b, a)), v_len(v_sub(c, b)), v_len(v_sub(a, c))
        m = max(la, lb, lc)
        if m <= max_len or len(out) > 400:
            out.append([a, b, c])
        elif m == la:
            d = v_lerp(a, b, 0.5)
            tris += [(a, d, c), (d, b, c)]
        elif m == lb:
            d = v_lerp(b, c, 0.5)
            tris += [(a, b, d), (a, d, c)]
        else:
            d = v_lerp(c, a, 0.5)
            tris += [(a, b, d), (d, b, c)]


def shade_items(groups, paints, fine=True):
    """Faces turned to the view, shaded and sorted back to front: [(depth, 2D points, rgb)]."""
    right = v_norm(v_cross(Z, VIEW))
    up = v_cross(VIEW, right)
    items = []
    lo, hi = [1e18] * 3, [-1e18] * 3
    for _n, sols in groups:
        for so in sols:
            for pts, _pk in drawn(so):
                for p in pts:
                    for i in range(3):
                        lo[i] = min(lo[i], p[i])
                        hi[i] = max(hi[i], p[i])
    max_len = max(1.0, max(hi[i] - lo[i] for i in range(3)) / (45.0 if fine else 16.0))
    budget = [45000 if fine else 5000]                               # small triangles we may cut big faces into (keeps it quick)
    for _n, sols in groups:
        for so in sols:
            for pts, pk in drawn(so):
                nrm = v_norm(_newell(pts))
                if v_dot(nrm, VIEW) <= 0:
                    continue
                rgb = paints.get(pk, (None, (150, 152, 155)))[1] if paints else (150, 152, 155)
                k = 0.45 + 0.55 * max(0.0, v_dot(nrm, LIGHT))
                col = (int(rgb[0] * k), int(rgb[1] * k), int(rgb[2] * k))
                big = max(v_len(v_sub(pts[i], pts[i - 1])) for i in range(len(pts))) > max_len
                pieces = []
                if big and budget[0] > 0:
                    _split_big(pts, max_len, pieces)
                    budget[0] -= len(pieces)
                else:
                    pieces = [pts]
                for q in pieces:
                    d = sum(v_dot(p, VIEW) for p in q) / len(q)
                    items.append((d, [(v_dot(p, right), -v_dot(p, up)) for p in q], col))
    items.sort(key=lambda t: t[0])
    return items


def scene_tris(groups, paints):
    """Every face as triangles in view space: (N,3,3) points (right, down, depth) and (N,3) shaded colours.
    None if numpy isn't there (then the preview falls back to drawing faces back to front)."""
    try:
        import numpy as np
    except Exception:
        return None
    right = v_norm(v_cross(Z, VIEW))
    up = v_cross(VIEW, right)
    P, C = [], []
    for _n, sols in groups:
        for so in sols:
            for pts, pk in drawn(so):
                nrm = v_norm(_newell(pts))
                if v_dot(nrm, VIEW) <= 0:
                    continue
                rgb = paints.get(pk, (None, (150, 152, 155)))[1] if paints else (150, 152, 155)
                k = 0.45 + 0.55 * max(0.0, v_dot(nrm, LIGHT))
                col = (rgb[0] * k, rgb[1] * k, rgb[2] * k)
                q = [(v_dot(p, right), -v_dot(p, up), v_dot(p, VIEW)) for p in pts]
                for j in range(1, len(q) - 1):
                    P.append((q[0], q[j], q[j + 1]))
                    C.append(col)
    if not P:
        return None
    return np.array(P, dtype=np.float64), np.array(C, dtype=np.float32)


def zbuffer_image(tris, W, H, bg=(246, 246, 242), ss=2):
    """Draws the triangles with a depth buffer (so things that pass through each other look right),
    fitted into W x H, smoothed by drawing ss times bigger. Returns a QImage, or None.
    1.1: works out just the dots each triangle covers, row by row, all the triangles together (it went
    over the whole box round each one, so long thin tubes lying across the picture took ages)."""
    try:
        import numpy as np
        from PySide6.QtGui import QImage
    except Exception:
        return None
    P, C = tris
    w, h = W * ss, H * ss
    xy = P[:, :, :2]
    mn = xy.reshape(-1, 2).min(axis=0)
    mx = xy.reshape(-1, 2).max(axis=0)
    span = np.maximum(mx - mn, 1e-9)
    sc = min((w - 4 * ss) / span[0], (h - 4 * ss) / span[1])
    off = np.array([(w - span[0] * sc) / 2.0, (h - span[1] * sc) / 2.0]) - mn * sc
    S = xy * sc + off                                   # (N,3,2) pixels
    D = P[:, :, 2].astype(float)                        # bigger = nearer
    C = np.asarray(C, dtype=np.float32)
    img = np.empty((h * w, 3), dtype=np.float32)
    img[:] = bg
    zb = np.full(h * w, -np.inf)
    x0 = np.clip(np.floor(S[:, :, 0].min(axis=1)).astype(int), 0, w - 1)
    x1 = np.clip(np.ceil(S[:, :, 0].max(axis=1)).astype(int), 0, w - 1)
    y0 = np.clip(np.floor(S[:, :, 1].min(axis=1)).astype(int), 0, h - 1)
    y1 = np.clip(np.ceil(S[:, :, 1].max(axis=1)).astype(int), 0, h - 1)
    small = ((x1 - x0) <= 1) & ((y1 - y0) <= 1)
    # tiny triangles: one pixel each, nearest wins
    idx = np.nonzero(small)[0]
    if len(idx):
        cx = np.clip(S[idx, :, 0].mean(axis=1).astype(int), 0, w - 1)
        cy = np.clip(S[idx, :, 1].mean(axis=1).astype(int), 0, h - 1)
        cd = D[idx].max(axis=1)
        order = np.argsort(cd)
        k = cy[order] * w + cx[order]
        img[k] = C[idx[order]]
        zb[k] = cd[order]
    ax, ay, bx, by, cx_, cy_ = (S[:, 0, 0], S[:, 0, 1], S[:, 1, 0], S[:, 1, 1], S[:, 2, 0], S[:, 2, 1])
    den = (by - cy_) * (ax - cx_) + (cx_ - bx) * (ay - cy_)
    big = np.nonzero(~small & (np.abs(den) >= 1e-12))[0]
    if len(big):
        n_rows = y1[big] - y0[big] + 1
        t = np.repeat(big, n_rows)                      # one line for each row of each triangle
        first = np.repeat(np.cumsum(n_rows) - n_rows, n_rows)
        yy = y0[t] + (np.arange(len(t)) - first)
        gy = yy + 0.5
        # along a row each of the three weights is a * x + b, and has to be at least e
        a1 = (by - cy_)[t] / den[t]
        b1 = ((cx_ - bx)[t] * (gy - cy_[t])) / den[t] - a1 * cx_[t]
        a2 = (cy_ - ay)[t] / den[t]
        b2 = ((ax - cx_)[t] * (gy - cy_[t])) / den[t] - a2 * cx_[t]
        a3, b3 = -a1 - a2, 1.0 - b1 - b2
        e = -1e-3
        lo, hi = x0[t] + 0.5, x1[t] + 0.5
        for a, b in ((a1, b1), (a2, b2), (a3, b3)):
            flat = np.abs(a) < 1e-12
            with np.errstate(divide='ignore', invalid='ignore'):
                x = (e - b) / a
            lo = np.where(~flat & (a > 0), np.maximum(lo, x), lo)
            hi = np.where(~flat & (a < 0), np.minimum(hi, x), hi)
            hi = np.where(flat & (b < e), -1.0, hi)
        i0 = np.ceil(lo - 0.5).astype(int)
        i1 = np.floor(hi - 0.5).astype(int)
        n = np.maximum(0, i1 - i0 + 1)
        ok = np.nonzero(n)[0]
        t, yy, i0, n = t[ok], yy[ok], i0[ok], n[ok]
        za = (a1 * D[:, 0][np.repeat(big, n_rows)] + a2 * D[:, 1][np.repeat(big, n_rows)]
              + a3 * D[:, 2][np.repeat(big, n_rows)])[ok]
        zc = (b1 * D[:, 0][np.repeat(big, n_rows)] + b2 * D[:, 1][np.repeat(big, n_rows)]
              + b3 * D[:, 2][np.repeat(big, n_rows)])[ok]
        # a couple of million dots at a time, so it never needs much memory
        ends = np.cumsum(n)
        s = 0
        while s < len(n):
            base = ends[s] - n[s]
            f = max(s + 1, int(np.searchsorted(ends, base + 2000000, side='right')))
            m_ = n[s:f]
            r = np.repeat(np.arange(s, f), m_)
            x = i0[r] + (np.arange(len(r)) - np.repeat(ends[s:f] - m_ - base, m_))
            z = za[r] * (x + 0.5) + zc[r]
            k = yy[r] * w + x
            keep = np.nonzero(z > zb[k])[0]
            if len(keep):
                k, z, r = k[keep], z[keep], r[keep]
                order = np.argsort(z, kind='stable')
                k, z, r = k[order], z[order], r[order]
                zb[k] = z                               # the nearest is written last
                img[k] = C[t[r]]
            s = f
    img = img.reshape(h, w, 3)
    if ss > 1:
        img = img.reshape(H, ss, W, ss, 3).mean(axis=(1, 3))
    a = np.ascontiguousarray(np.clip(img, 0, 255).astype(np.uint8))
    qi = QImage(a.data, W, H, 3 * W, QImage.Format_RGB888)
    return qi.copy()


def draw_items(p, items, x, y, W, H):
    """Draws shaded faces fitted into the box x, y, W, H."""
    from PySide6.QtGui import QColor, QPolygonF, QPen
    from PySide6.QtCore import QPointF
    if not items:
        return
    xs = [a for _d, P, _c in items for a, _b in P]
    ys = [b for _d, P, _c in items for _a, b in P]
    sc = min(W / ((max(xs) - min(xs)) or 1.0), H / ((max(ys) - min(ys)) or 1.0))
    ox = x + (W - (max(xs) - min(xs)) * sc) / 2 - min(xs) * sc
    oy = y + (H - (max(ys) - min(ys)) * sc) / 2 - min(ys) * sc
    for _d, P, c in items:
        col = QColor(*c)
        p.setBrush(col)
        p.setPen(QPen(col, 0.8))            # hides the hairline gaps between faces
        p.drawPolygon(QPolygonF([QPointF(ox + a * sc, oy + b * sc) for a, b in P]))


# ---------------------------------------------------------------------------
# Reading lines from the model
# ---------------------------------------------------------------------------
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


def _r_is_group(e):
    return getattr(e, 'mesh', None) is not None and not hasattr(e, 'loop')


def _r_vpos(v):
    p = _pos(v)
    if p is None and v is not None:
        p = _pos(getattr(v, 'position', None)) if getattr(v, 'position', None) is not None else None
    return p


def _r_edge_ends(e):
    """A line's two ends as (x, y, z), or None if it isn't a line."""
    for a, b in (('a', 'b'), ('v0', 'v1'), ('v1', 'v2'), ('start', 'end')):
        pa, pb = getattr(e, a, None), getattr(e, b, None)
        if pa is None or pb is None:
            continue
        p, q = _r_vpos(pa), _r_vpos(pb)
        if p is not None and q is not None:
            return p, q
    return None


def _r_is_face(e):
    if _r_is_group(e):
        return False
    if hasattr(e, 'loop') or 'face' in type(e).__name__.lower():
        return True
    return hasattr(e, 'vertices') and _r_edge_ends(e) is None


def _r_m_from_q(q):
    if q is None:
        return None
    try:
        d = list(q.data())                     # column by column
    except Exception:
        return None
    return [[float(d[c * 4 + r]) for c in range(4)] for r in range(4)]


def _r_m_mul(a, b):
    return [[sum(a[r][k] * b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]


def _r_m_apply(m, p):
    if m is None:
        return p
    return tuple(m[r][0] * p[0] + m[r][1] * p[1] + m[r][2] * p[2] + m[r][3] for r in range(3))


def _r_iter_placements(group, base=None):
    try:
        from core.group import iter_placements
        yield from iter_placements(group, base)
        return
    except ImportError:
        pass
    m = getattr(group, 'xform', None)
    if base is not None:
        m = base if m is None else base * m
    yield group, m
    for ch in getattr(group, 'children', None) or ():
        yield from _r_iter_placements(ch, m)


def _r_ctx_world(scene):
    """Where an open group's own space sits in the model, or None at the top."""
    ctx = getattr(scene, 'edit_group', None)
    if ctx is None:
        return None
    for top in _items(getattr(scene, 'groups', None)):
        for g, m in _r_iter_placements(top):
            if g is ctx:
                return _r_m_from_q(m)
    return _r_m_from_q(getattr(ctx, 'xform', None))


def _r_chain(segs, tol=1e-7):
    """Joins line segments [(a, b)] end to end: [(points, closed)]. Where three or more
    lines meet, a chain stops there."""
    def key(p):
        return (int(round(p[0] / tol)), int(round(p[1] / tol)), int(round(p[2] / tol)))
    segs = [(a, b) for a, b in segs if key(a) != key(b)]
    ends = {}
    for k, (a, b) in enumerate(segs):
        ends.setdefault(key(a), []).append(k)
        ends.setdefault(key(b), []).append(k)
    used = [False] * len(segs)

    def walk(k, kp):
        out = []
        while True:
            used[k] = True
            a, b = segs[k]
            p, kp = (b, key(b)) if key(a) == kp else (a, key(a))
            out.append(p)
            cand = [j for j in ends.get(kp, []) if not used[j]]
            if len(ends.get(kp, [])) != 2 or not cand:
                return out, kp
            k = cand[0]
    chains = []
    order = sorted(range(len(segs)), key=lambda k: -max(len(ends[key(segs[k][0])]) != 2,
                                                          len(ends[key(segs[k][1])]) != 2))
    for k0 in order:
        if used[k0]:
            continue
        a, b = segs[k0]
        if len(ends[key(a)]) == 2 and len(ends[key(b)]) != 2:
            a, b = b, a
        used[k0] = True
        fwd, kend = [], key(b)
        cand = [j for j in ends.get(key(b), []) if not used[j]]
        if len(ends.get(key(b), [])) == 2 and cand:
            fwd, kend = walk(cand[0], key(b))
        if kend == key(a) and len(fwd) >= 2:
            chains.append(([a, b] + fwd[:-1], True))
            continue
        back = []
        cand = [j for j in ends.get(key(a), []) if not used[j]]
        if len(ends.get(key(a), [])) == 2 and cand:
            back, _k = walk(cand[0], key(a))
        chains.append((list(reversed(back)) + [a, b] + fwd, False))
    return chains


def route_lines(scene, selection):
    """The lines you've selected, joined end to end: [(points, closed)] in the model. With a
    group selected instead, the loose lines in it (lines not round any face)."""
    sel = list(selection or [])
    m0 = _r_ctx_world(scene)
    segs = []
    for e in sel:
        if _r_is_group(e) or _r_is_face(e):
            continue
        ends = _r_edge_ends(e)
        if ends:
            segs.append((_r_m_apply(m0, ends[0]), _r_m_apply(m0, ends[1])))
    if not segs:
        for g in sel:
            if not _r_is_group(g):
                continue
            for pg, q in _r_iter_placements(g):
                m = _r_m_from_q(q)
                if m0 is not None:
                    m = m0 if m is None else _r_m_mul(m0, m)
                for e in _items(getattr(getattr(pg, 'mesh', None), 'edges', None)):
                    if _items(getattr(e, 'faces', None)):
                        continue
                    ends = _r_edge_ends(e)
                    if ends:
                        segs.append((_r_m_apply(m, ends[0]), _r_m_apply(m, ends[1])))
    if not segs:
        return []
    span = max(v_len(v_sub(b, a)) for a, b in segs)
    return _r_chain(segs, tol=max(1e-9, span * 1e-7))


def _soften_pipe_edges(mesh, made_faces, max_angle=30.0):
    """Softens (hides and smooths) the edges between faces that meet at less than max_angle
    degrees - round the pipes and along the bends - so a pipe looks smooth and shows its
    real colour from a distance (all its lines made it look black). Sharp edges stay.
    made_faces: [(face, normal)] as they were added. (As 3D Blend does it.)"""
    def items(x):
        if x is None:
            return []
        if isinstance(x, dict):
            return list(x.values())
        try:
            return list(x)
        except Exception:
            return []

    def val(o, name):
        x = getattr(o, name, None)
        if callable(x):
            try:
                x = x()
            except Exception:
                return None
        return x

    def xyz(p):
        if p is None:
            return None
        try:
            if callable(getattr(p, 'x', None)):
                return (float(p.x()), float(p.y()), float(p.z()))
            if hasattr(p, 'x'):
                return (float(p.x), float(p.y), float(p.z))
            return (float(p[0]), float(p[1]), float(p[2]))
        except Exception:
            return None

    normals = {}

    def normal_of(f):
        k = id(f)
        if k not in normals:
            nrm = None
            pts = [xyz(v) for v in items(val(f, 'vertices'))]
            pts = [q for q in pts if q is not None]
            if len(pts) >= 3:
                nrm = v_norm(_newell(pts))
            if nrm is None or v_len(nrm) < 0.5:
                nrm = xyz(val(f, 'normal'))
                nrm = v_norm(nrm) if nrm else None
            normals[k] = nrm
        return normals[k]

    # IngeTrazo's edges know their faces and have a 'soft' setting
    cos_lim = math.cos(math.radians(max_angle))
    soft = 0
    for e in items(val(mesh, 'edges')):
        fs = items(val(e, 'faces'))
        if len(fs) != 2:
            continue
        n1, n2 = normal_of(fs[0]), normal_of(fs[1])
        if n1 is None or n2 is None:
            continue
        if v_dot(n1, n2) >= cos_lim:
            try:
                e.soft = True
                soft += 1
            except Exception:
                pass
    return soft


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))


def _paint_attrs(scene, name, rgb):
    """The face paint for a kind of piece: a material of its own in the document, set to rgb. If the document
    already has that material in another colour (an earlier build with other colours), a second one is made
    with the colour in its name, so every build keeps the colours it was built with."""
    colour = (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
    base = "Eddy - Lattice " + name
    mats = getattr(scene, 'materials', None)
    if mats is not None:
        try:
            mname = base
            mat = mats.get(mname)
            if mat is not None and not _mat_is(mat, colour):
                mname = "%s (%d, %d, %d)" % (base, rgb[0], rgb[1], rgb[2])
                mat = mats.get(mname)
            if mat is None:
                from core.materials import Material
                mat = mats[mname] = Material(mname, color=colour, opacity=1.0)
            return dict(mat.face_attrs())
        except Exception as e:
            print("%s: colour: %s" % (PLUGIN_NAME, e))
    return {"color": colour}


def _mat_is(mat, colour):
    """True if the material is (near enough) this colour - or if its colour can't be read."""
    c = getattr(mat, 'color', None)
    if c is None:
        try:
            c = dict(mat.face_attrs()).get('color')
        except Exception:
            c = None
    try:
        c = tuple(float(x) for x in c)[:3]
        if max(c) > 1.5:
            c = tuple(x / 255.0 for x in c)
        return all(abs(a - b) < 0.01 for a, b in zip(c, colour))
    except Exception:
        return True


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


def _safe_name(name):
    return "".join(c if c.isalnum() or c in " -_" else "_" for c in name).strip() or "preset"


def load_presets():
    out = {}
    try:
        for fn in sorted(os.listdir(PRESET_DIR)):
            if fn.lower().endswith(".json"):
                try:
                    with open(os.path.join(PRESET_DIR, fn), "r", encoding="utf-8") as f:
                        d = json.load(f)
                    if isinstance(d, dict):
                        out[d.get('name') or fn[:-5]] = d
                except Exception:
                    pass
    except Exception:
        pass
    return out


def save_preset(name, values):
    os.makedirs(PRESET_DIR, exist_ok=True)
    d = {'name': name}
    d.update({k: values[k] for k in DEFAULTS if k in values})
    with open(os.path.join(PRESET_DIR, _safe_name(name) + ".json"), "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)


KEY_SCALES = [("1:12  doll's house", 12.0), ("1:24  doll's house (half)", 24.0), ("1:32  gauge 1", 32.0),
              ("1:43.5  O gauge (UK)", 43.5), ("1:48  O gauge (USA)", 48.0), ("1:76  OO", 76.0), ("1:80  1:80", 80.0),
              ("1:87  HO", 87.0), ("1:120  TT", 120.0), ("1:148  N (UK)", 148.0), ("1:160  N", 160.0)]
PARTS = [(n, k) for _cat, items in CATALOGUE for n, k, _f in items]
PART_CAT = {k: cat for cat, items in CATALOGUE for _n, k, _f in items}
PART_NAMES = {k: n for n, k in PARTS}
BUILDERS = {k: f for _cat, items in CATALOGUE for _n, k, f in items}
FIRST = 'taper'

DEFAULTS = {'part': FIRST, 'items': {}, 'c_steel': 'grey', 'c_bars': 'same', 'c_timber': 'brown',
            'paint': True, 'how': 'fdm', 'show': 'built', 'tunit': 1.0, 'pscale': 0.0, 'tlines': 1.0, 'tlayers': 2.0, 'rmm': 0.5, 'nozzle': 0.4, 'layerh': 0.2, 'min_high': 0.0, 'min_rod': 0.0, 'min_wall': 0.0, 'sides': 16, 'smooth': 1.0, 'size_pct': 100.0, 'one_group': True, 'separate': True}

# Thicken to print: the scale it's for, and how thick the thinnest part prints
PRINT_SCALES = [("No - as thin as real", 0.0), ("1:80", 80.0), ("OO 1:76", 76.2), ("HO 1:87", 87.0), ("TT 1:120", 120.0), ("N 1:148", 148.0),
                ("N 1:160", 160.0), ("Z 1:220", 220.0), ("O 1:43.5", 43.5), ("O 1:48", 48.0), ("S 1:64", 64.0), ("Gauge 1 1:32", 32.0), ("G 1:22.5", 22.5),
                ("My own thickness", -1.0)]
BUILTIN_PRESETS = {
    "Old dockside crane jib, riveted": dict(part='jib', items={'jib': dict(rivets=True)}, c_steel='grey'),
    "Tower crane mast, yellow": dict(part='tcmast', items={'tcmast': {}}, c_steel='yellow'),
    "Victorian lattice post": dict(part='post', items={'post': {}}, c_steel='green'),
    "Footbridge side, close lattice": dict(part='close', items={'close': dict(D=1400.0, L=9000.0, rivets=True)}, c_steel='green'),
    "Pit head or water tower legs, timber": dict(part='timber', items={'timber': dict(tapers=True, W2=1400.0, D2=1400.0)}, c_timber='creosote'),
    "Square frame, chunky flat sides": dict(part='squarex', how='fdm', items={'squarex': dict(pt=60.0, chord=110.0, barw=70.0)}),
}

INFO_TEXT = (
    "<b>Pick</b> something from the pictures on the left, then type its sizes on the <b>Sizes</b> page. <b>Build it up</b> puts it in the model: "
    "along the line you've picked, or else in the middle. <b>Lay out the pieces</b> puts the flat pieces beside it, ready to print.<br>"
    "<b>Join two faces</b>: draw a big square and a small square (or a square and a circle, or any two shapes), one above or beyond the other. Click one, "
    "then the other.<br>"
    "<b>Fill a face</b>: any shape, sloping sides and all. The bars are cut to fit and a frame goes round the edge.<br>"
    "<b>Uprights</b> are the main corner pieces. <b>Bars</b> are the lighter pieces between them.<br>"
    "Everything is built <b>full size</b> (real mm). Scale Studio takes it down to your scale.<br>"
)

EDDY_TIPS = {
    "Uprights": "The colour of the main corner pieces.",
    "Bars": "The colour of the lighter pieces between them.",
    "Timber": "The colour of anything made of timber.",
    "Size (all over)": "Makes the whole item bigger or smaller than the sizes typed (100% = as typed).",
    "Paint the parts": "Gives the faces their colours (a material for each).",
    "Roundness": "How many flat sides round tubes have. More is rounder but heavier for IngeTrazo.",
    "Take the size from my line": "Select a line you've drawn first. The length is taken from it.",
    "Back to usual sizes": "Puts this item back to the sizes it started with.",
    "Info": "How to use it, and what the last build came out like.",
    "Open at the last page used": "Ticked, the window opens at the page you had open last time.",
}


def _pick(lst, key, default):
    for _lab, k, rgb in lst:
        if k == key:
            return rgb
    return default


def run_paints(v):
    out = dict(PAINT)
    st = _pick(STEELS, v.get('c_steel'), PAINT['steel'][1])
    out['steel'] = ("Uprights", st)
    lift = lambda c: tuple(int(x + (255 - x) * 0.14) for x in c)
    out['bars'] = ("Bars", _pick(BARC_, v.get('c_bars'), None) or lift(st))
    out['timber'] = ("Timber", _pick(TIMBERS, v.get('c_timber'), PAINT['timber'][1]))
    return out


def no_faces(v):
    """The values without the shapes taken from the model (they're only right for that model)."""
    d = dict(v)
    d['items'] = {k: {q: x for q, x in it.items() if q not in ('faces2', 'face1')} for k, it in (v.get('items') or {}).items()}
    return d


def item_values(kind, v):
    """This item's own sizes and choices, as typed, over the ones it starts with."""
    d = dict(ITEM_DEF.get(kind, OPT_DEF))
    mine = (v.get('items') or {}).get(kind) or {}
    d.update({k: mine[k] for k in mine if k in OPT_DEF or k in ('faces2', 'face1')})
    if v.get('_path') and d.get('along'):
        d['_path'] = v['_path']
    if v.get('how') == 'fdm':
        d['build'] = 'kit'                                          # laid flat in pieces
    elif v.get('how') and d.get('build') == 'kit':
        d['build'] = 'real'
    return d


def build_part(kind, v):
    """One item: [(group name, [solids in mm])]. Pieces to print apart have '(separate)' in their names."""
    s = max(0.05, float(v.get('size_pct', 100.0)) / 100.0)
    iv = item_values(kind, v)
    fixed = bool(iv.get('_path')) or bool(iv.get('faces2')) or bool(iv.get('face1'))
    if fixed:
        s = 1.0                                                     # it has to fit your line or your faces
    THICK[0] = max(0.0, float(v.get('min_rod', 0.0))) / 2.0 / s
    WALL[0] = max(0.0, float(v.get('min_wall', 0.0))) / s
    HIGH[0] = max(0.0, float(v.get('min_high', 0.0))) / s if v.get('how') != 'resin' else 0.0
    SIDES[0] = max(8, int(v.get('sides', 16)))
    SMOOTH[0] = float(v.get('smooth', 1.0))
    del NOTES[:]
    lay = bool(v.get('lay')) and iv.get('build') == 'kit'
    iv['_lay'] = lay
    LAID[0], PIECES[0] = False, iv.get('build') == 'kit'
    iv['_paint'] = tuple('timber' if iv[q] == 'timber' else p for q, p in (('chordkind', 'steel'), ('barkind', 'bars')))
    if iv.get('build', 'kit') != 'real':
        iv['_paint'] = ('timber', 'timber') if iv.get('chordkind') == 'timber' else ('steel', 'steel')
    groups = [(n, [so for so in ss if so is not None and (so.faces or so.plates)]) for n, ss in (BUILDERS.get(kind) or BUILDERS[FIRST])(iv)]
    groups = [(n, ss) for n, ss in groups if ss]
    if not fixed:
        lo, _hi = _bbox(groups)
        if abs(lo[2]) > 1e-6:
            groups = [(n, moved(ss, (0.0, 0.0, -lo[2]))) for n, ss in groups]
    if lay and PIECES[0]:
        if not LAID[0]:
            groups = [(n, laid_flat(ss)) for n, ss in groups]
        groups = in_rows(groups)
    elif len(groups) > 1 and not v.get('separate', True):
        groups = [(PART_NAMES.get(kind, kind), [so for _n, ss in groups for so in ss])]
    if abs(s - 1.0) > 1e-6:
        groups = [(n, scaled(ss, s)) for n, ss in groups]
    return groups


def part_thumbnail(kind, v, size=96):
    """A little shaded picture of an item, for the catalogue."""
    from PySide6.QtGui import QPixmap, QPainter, QColor
    vv = dict(v)
    vv.update(sides=8, size_pct=100.0, min_rod=0.0, min_wall=0.0, min_high=0.0, smooth=1.0)
    vv.pop('_path', None)
    vv.update(how='resin', lay=False)
    vv['items'] = {kind: dict({'build': 'real'}, **THUMB.get(kind, {}))}
    pm = QPixmap(size, size)
    pm.fill(QColor(246, 246, 242))
    try:
        groups = build_part(kind, vv)
        tris = scene_tris(groups, run_paints(vv))
        items = shade_items(groups, run_paints(vv), fine=False) if tris is None else None
    except Exception as e:
        print("%s: thumbnail %s: %s" % (PLUGIN_NAME, kind, e))
        return pm
    p = QPainter(pm)
    try:
        p.setRenderHint(QPainter.Antialiasing)
        img = zbuffer_image(tris, size - 8, size - 8, ss=3) if tris is not None else None
        if img is not None:
            p.drawImage(4, 4, img)
        else:
            draw_items(p, items or [], 4, 4, size - 8, size - 8)
    finally:
        p.end()
    return pm


# shorter and chunkier ones for the catalogue's pictures, so they can be made out
THUMB = {
    'square': dict(L=3000.0, chord=90.0), 'squarex': dict(L=3600.0, chord=120.0, barw=80.0), 'trirod': dict(L=2250.0, chord=60.0, barw=35.0), 'sqtube': dict(L=2000.0, chord=60.0, barw=35.0),
    'boxtube': dict(L=3600.0, chord=110.0, barw=80.0), 'round': dict(L=3600.0, chord=90.0, barw=60.0), 'timber': dict(L=4400.0), 'taper': dict(L=4500.0, chord=110.0, barw=80.0),
    'mast': dict(L=6000.0, chord=100.0, barw=65.0), 'wedge': dict(L=4000.0, chord=100.0, barw=70.0), 'mast3': dict(L=6500.0, chord=90.0, barw=50.0), 'jib': dict(L=8000.0, end1=2700.0, end2=2700.0, chord=120.0, barw=80.0),
    'jibtube': dict(L=8800.0, end1=2600.0, end2=2600.0, chord=130.0, barw=75.0), 'tcmast': dict(L=6000.0, chord=190.0, barw=110.0), 'tcjib': dict(L=6000.0, chord=130.0, barw=75.0),
    'derrick': dict(L=3500.0, chord=90.0), 'tower': dict(L=13000.0, waist=7000.0, chord=200.0, barw=120.0), 'watertower': dict(chord=220.0, barw=110.0), 'windpump': dict(L=8000.0, chord=130.0, barw=75.0),
    'flood': dict(L=9000.0, chord=130.0, barw=80.0), 'post': dict(L=2400.0, W=380.0, W2=300.0, D2=300.0), 'warren': dict(L=6000.0), 'pratt': dict(L=7200.0), 'xgird': dict(L=5600.0),
    'close': dict(L=3900.0), 'kgird': dict(L=6000.0), 'arch': dict(L=7000.0, chord=120.0, barw=75.0), 'boxclose': dict(L=3600.0), 'follow': dict(L=3000.0, W=500.0, rise=700.0, chord=90.0),
    'join': dict(chord=150.0, barw=100.0), 'fill': dict(chord=90.0, barw=60.0), 'meshfill': dict(mesh=220.0, chord=80.0, barw=30.0),
}


def picked_faces(scene, raw=False):
    """The faces selected in the model, in mm: [{'loop', 'holes', 'n'}]. A selected group counts if it's just a flat shape
    (all its faces one way). raw: the faces themselves too."""
    sel = list(getattr(scene, 'selection', None) or [])
    m0 = _r_ctx_world(scene)
    out = []

    def take(f, m):
        g = lambda q: tuple(c / SCALE for c in _r_m_apply(m, q))
        loop = [_pos(p) for p in _items(getattr(f, 'vertices', None))]
        if len(loop) < 3 or any(p is None for p in loop):
            return None
        hs = []
        for h in _items(getattr(f, 'holes', None)):
            q = [_pos(p) for p in _items(h)]
            if len(q) >= 3 and all(p is not None for p in q):
                hs.append([g(p) for p in q])
        P = [g(p) for p in loop]
        d = {'loop': P, 'holes': hs, 'n': v_norm(_newell(P))}
        if raw:
            d['face'] = f
        return d
    for e in sel:
        if _r_is_group(e):
            fs = []
            for pg, q in _r_iter_placements(e):
                m = _r_m_from_q(q)
                if m0 is not None:
                    m = m0 if m is None else _r_m_mul(m0, m)
                fs += [d for d in (take(f, m) for f in _items(getattr(getattr(pg, 'mesh', None), 'faces', None))) if d]
            if len(fs) == 1:
                out += fs
        elif _r_is_face(e):
            d = take(e, m0)
            if d:
                out.append(d)
    return out


class LatticePreview(QWidget):
    """The item picked, drawn shaded. Drag to turn it round."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(340, 300)
        self.items = []
        self.tris = None
        self.groups = None
        self.paints = {}
        self._img = None
        self.caption = ""
        self.msg = ""
        self.note = ""
        self.named, self.tags = [], []
        self.yaw, self.pitch = -123.7, 27.6
        self._drag = None
        self._quick = False
        self.setToolTip("Drag to turn it round. Double-click to put it back.")

    def show_it(self, v):
        try:
            k = v.get('part', FIRST)
            self.groups = build_part(k, v)
            self.note = "; ".join(NOTES)
            self.paints = run_paints(v) if v.get('paint', True) else {}
            lo, hi = _bbox(self.groups)
            self.shown = self.groups
            self.named = [(n.replace(' (separate)', ''), ss) for n, ss in self.groups] if v.get('lay') and PIECES[0] and len(self.groups) > 1 else []
            if self.named:                                  # the same first words on all of them needn't be said
                import os.path
                pre = os.path.commonprefix([n for n, _s in self.named])
                pre = pre[:pre.rfind(' ') + 1]
                if pre.strip() not in ('', 'Side', 'Strip'):
                    self.named = [(n[len(pre):].lstrip('- ').capitalize(), ss) for n, ss in self.named]
            self.caption = PART_NAMES.get(k, k)
            self.msg = "%.0f long x %.0f wide x %.0f high (mm, full size)" % (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
            u_ = float(v.get('tunit') or 1.0)
            if u_ > 1.0:
                self.msg = "On your layout: %.1f long x %.1f wide x %.1f high (mm)" % tuple((b_ - a_) / u_ for a_, b_ in zip(lo, hi))
            self._look()
        except Exception as e:
            self.groups = None
            self.items = []
            self.tris = None
            self.note = ""
            self.msg = "Can't draw it: %s" % e
        self.update()

    def _look(self):
        global VIEW, LIGHT
        if self.groups is None:
            return
        was = VIEW, LIGHT
        a, b = math.radians(self.yaw), math.radians(self.pitch)
        try:
            VIEW = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
            LIGHT = v_norm(v_add(v_mul((math.cos(a - 0.3), math.sin(a - 0.3), 0.0), 0.72), (0.0, 0.0, 1.0)))
            self.tris = scene_tris(self.shown, self.paints)
            self._img = None
            right = v_norm(v_cross(Z, VIEW))
            up_ = v_cross(VIEW, right)
            self.tags = []
            for nm, ss in self.named:
                lo, hi = _bbox([(nm, ss)])
                c = v_lerp(lo, hi, 0.5)
                self.tags.append((nm, v_dot(c, right), -v_dot(c, up_)))
            self.items = [(0.0, [(0.0, 0.0)], (0, 0, 0))] if self.tris is not None else shade_items(self.shown, self.paints)
        finally:
            VIEW, LIGHT = was

    def mousePressEvent(self, ev):
        self._drag = ev.position()

    def mouseMoveEvent(self, ev):
        if self._drag is None:
            return
        d = ev.position() - self._drag
        self._drag = ev.position()
        self.yaw -= d.x() * 0.6
        self.pitch = max(-20.0, min(89.0, self.pitch + d.y() * 0.5))
        self._quick = True
        self._look()
        self.update()

    def mouseReleaseEvent(self, _ev):
        self._drag = None
        if self._quick:
            self._quick = False
            self._img = None
            self.update()

    def mouseDoubleClickEvent(self, _ev):
        self.yaw, self.pitch = -123.7, 27.6
        self._quick = False
        self._look()
        self.update()

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QFont
        from PySide6.QtCore import Qt
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing)
            p.fillRect(self.rect(), QColor(246, 246, 242))
            if not self.items:
                p.drawText(self.rect(), Qt.AlignCenter | Qt.TextWordWrap, self.msg or "No preview")
                return
            top, bot = 26, 58
            W_, H_ = max(10, self.width() - 16), max(10, self.height() - top - bot)
            if self.tris is not None:
                q = 2 if self._quick else 1                 # coarser while it's being turned
                if self._img is None or self._img.width() != W_ // q or self._img.height() != H_ // q:
                    self._img = zbuffer_image(self.tris, W_ // q, H_ // q, ss=1 if self._quick else 2)
                if self._img is not None:
                    from PySide6.QtCore import QRect
                    p.drawImage(QRect(8, top, W_, H_), self._img)
                    if self.tags and not self._quick:       # which piece is which
                        xy = self.tris[0][:, :, :2].reshape(-1, 2)
                        a_, b_ = xy.min(axis=0), xy.max(axis=0)
                        sw, sh = max(1e-9, float(b_[0] - a_[0])), max(1e-9, float(b_[1] - a_[1]))
                        k_ = min((W_ - 4) / sw, (H_ - 4) / sh)
                        ft = QFont()
                        ft.setPointSizeF(max(6.5, ft.pointSizeF() - 1.0))
                        p.setFont(ft)
                        fm = p.fontMetrics()
                        for nm, x_, y_ in self.tags:
                            tx = 8 + (W_ - sw * k_) / 2.0 + (x_ - float(a_[0])) * k_
                            ty = top + (H_ - sh * k_) / 2.0 + (y_ - float(a_[1])) * k_
                            w_ = fm.horizontalAdvance(nm) + 8
                            tx = max(4 + w_ / 2.0, min(self.width() - 4 - w_ / 2.0, tx))
                            from PySide6.QtCore import QRectF
                            box_ = QRectF(tx - w_ / 2.0, ty - fm.height() / 2.0, w_, fm.height())
                            p.setPen(Qt.NoPen)
                            p.setBrush(QColor(255, 255, 255, 215))
                            p.drawRoundedRect(box_, 3, 3)
                            p.setPen(QColor(142, 29, 51))
                            p.drawText(box_, Qt.AlignCenter, nm)
                        p.setBrush(Qt.NoBrush)
            else:
                draw_items(p, self.items, 8, top, W_, H_)
            f = QFont()
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor(50, 50, 50))
            p.drawText(8, 4, self.width() - 16, 20, Qt.AlignLeft | Qt.AlignVCenter, self.caption)
            p.setFont(QFont())
            p.setPen(QColor(40, 95, 60))
            p.drawText(8, self.height() - 55, self.width() - 16, 34, Qt.AlignLeft | Qt.AlignBottom | Qt.TextWordWrap, self.note)
            p.setPen(QColor(90, 90, 90))
            p.drawText(8, self.height() - 20, self.width() - 16, 18, Qt.AlignLeft | Qt.AlignVCenter, self.msg)
        finally:
            p.end()


class LatticeKey(QWidget):
    """How big the item comes out at the usual scales."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(340, 390)
        self.size_mm = None
        self.name = ""

    def show_it(self, name, groups):
        self.name = name
        self.size_mm = None
        if groups:
            lo, hi = _bbox(groups)
            self.size_mm = (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
        self.update()

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QFont
        p = QPainter(self)
        try:
            p.fillRect(self.rect(), QColor(250, 250, 247))
            f = QFont()
            f.setPointSize(9)
            fb = QFont(f)
            fb.setBold(True)
            p.setFont(fb)
            p.setPen(QColor(40, 40, 40))
            p.drawText(10, 20, "How big it comes out (long x wide x high)")
            if not self.size_mm:
                return
            w, d, h = self.size_mm
            p.setFont(f)
            p.drawText(10, 42, "%s" % self.name)
            p.drawText(10, 60, "Full size:  %.0f x %.0f x %.0f mm" % (w, d, h))
            y = 90
            p.setFont(fb)
            p.drawText(10, y, "Scale")
            p.drawText(190, y, "Printed size (mm)")
            p.setFont(f)
            for lab, sc in KEY_SCALES:
                y += 20
                p.drawText(10, y, lab)
                p.drawText(190, y, "%.1f x %.1f x %.1f" % (w / sc, d / sc, h / sc))
            y += 34
            p.setPen(QColor(110, 110, 110))
            for t in ("Scale Studio does the scaling - this is just to see.", "At small scales use Thicken to print (Sizes page), so",
                      "thin bars don't vanish."):
                p.drawText(10, y, t)
                y += 18
        finally:
            p.end()

    def sizeHint(self):
        from PySide6.QtCore import QSize
        return QSize(340, 440)


# ---------------------------------------------------------------------------
# Start here, picking from the model, and the two buttons that build it
# ---------------------------------------------------------------------------
BIG_CSS = ("QPushButton{border:2px solid #9aa0a6;border-radius:8px;padding:9px 4px;font-weight:bold;background:#f4f4f1;color:#303030}"
           "QPushButton:hover{background:#fff6dc}"
           "QPushButton:checked{border:2px solid #1f6b26;background:#2e7d32;color:white}")
SEG_CSS = ("QPushButton{border:1px solid #9aa0a6;padding:4px 12px;background:#f4f4f1;color:#303030}"
           "QPushButton:checked{background:#2e7d32;color:white;font-weight:bold}QPushButton:disabled{color:#a8a8a8}")


def joined_edges(scene, picked):
    """Every line joined end to end with the ones picked, stopping where three or more meet."""
    picked = [e for e in picked if _r_edge_ends(e)]
    if not picked or any(_items(getattr(e, 'faces', None)) for e in picked):
        return picked
    meshes = [getattr(scene, 'mesh', None), getattr(scene, '_loose_mesh', None)]
    ids = set(id(e) for e in picked)
    for m in meshes:
        es = _items(getattr(m, 'edges', None))
        if not ids & set(id(e) for e in es):
            continue
        at = {}
        ends = lambda e: (getattr(e, 'v0', None), getattr(e, 'v1', None))
        for e in es:
            if not _items(getattr(e, 'faces', None)):
                for q in ends(e):
                    at.setdefault(id(q), []).append(e)
        got, todo = dict((id(e), e) for e in picked), list(picked)
        while todo:
            e = todo.pop()
            for q in ends(e):
                near = at.get(id(q), [])
                if len(near) == 2:
                    for f in near:
                        if id(f) not in got:
                            got[id(f)] = f
                            todo.append(f)
        return list(got.values())
    return picked


class StartAndPlace(object):
    """What the window needs for picking how it's printed, picking lines and shapes in the model, and building it."""

    def _setup_start(self, cur):
        self.how = cur.get('how') if cur.get('how') in ('fdm', 'resin') else 'fdm'
        self.view_ = 'laid' if cur.get('show') == 'laid' else 'built'
        done = bool(_ui_settings().get('start_picked'))
        self._to_pick = set() if done else {'how', 'size'}
        self.path = None                                    # the line picked: its points in mm
        self._first_face = None
        self._sel_key = None
        self._can_lay = True

    # ---- the buttons at the top of Start here
    def _start_box(self, scales):
        box = QWidget()
        v = QVBoxLayout(box)
        v.setContentsMargins(0, 0, 0, 0)

        def pair(head, defs, fn):
            lb = QLabel("<b>%s</b>" % head)
            v.addWidget(lb)
            r = QHBoxLayout()
            out = {}
            for k, text, tip in defs:
                b = QPushButton(text)
                b.setCheckable(True)
                b.setAutoDefault(False)
                b.setStyleSheet(BIG_CSS)
                b.setToolTip(tip)
                b.clicked.connect(lambda _c=False, k=k: fn(k))
                r.addWidget(b, 1)
                out[k] = b
            v.addLayout(r)
            return out
        self.b_how = pair("How are you printing it?", [
            ('fdm', "FDM (filament)\nflat pieces to glue", "It's made as flat pieces that print with no supports. You can still see it built up."),
            ('resin', "Resin\nall in one object", "It's made in one, with every bar as it really was.")], self.pick_how)
        v.addSpacing(6)
        self.b_size = pair("What sizes will you type?", [
            ('real', "Real world\nmm, full size", "How big the real thing is."),
            ('scale', "Scale world\nmm on your layout", "How big you want it on your layout. It's still built full size, for Scale Studio to scale down.")], self.pick_size)
        self.cb_scale = QComboBox()
        for n_, s_ in scales:
            self.cb_scale.addItem(n_, s_)
        self.cb_scale.setToolTip("The scale of your layout.")
        self.cb_scale.currentIndexChanged.connect(lambda _i: None if self._busy else self.pick_size('scale'))
        self.scale_row = QWidget()
        sr = QHBoxLayout(self.scale_row)
        sr.setContentsMargins(0, 0, 0, 0)
        sr.addWidget(QLabel("Your scale"))
        sr.addWidget(self.cb_scale, 1)
        v.addWidget(self.scale_row)
        self.lbl_pick2 = QLabel()
        self.lbl_pick2.setWordWrap(True)
        v.addWidget(self.lbl_pick2)
        v.addSpacing(6)
        return box

    def _unit_box(self):
        return self.cbx['tunit']

    def _picked_one(self, what):
        self._to_pick.discard(what)
        if not self._to_pick:
            _ui_settings_save(start_picked=True)

    def pick_how(self, k):
        self.how = k
        self._picked_one('how')
        if k == 'resin':
            self.view_ = 'built'
        self._start_show()
        self.show_item()
        self.changed()

    def pick_size(self, k):
        self._picked_one('size')
        c = self._unit_box()
        u = 1.0 if k == 'real' else float(self.cb_scale.currentData())
        c.setCurrentIndex(max(0, c.findData(u)))
        if k == 'scale':                                    # the same scale for making thin parts thick enough to print
            t = self._thick[0]['pscale']
            if float(t.currentData() or 0.0) >= 0.0 and t.findData(u) >= 0:
                t.setCurrentIndex(t.findData(u))
        self._start_show()
        self.show_item()
        self.changed()

    def _start_show(self):
        """The Start here buttons, as things are now."""
        if not hasattr(self, 'b_how'):
            return
        if getattr(self, '_thick', None):
            self._thick_show()
        u = float(self._unit_box().currentData() or 1.0)
        for k, b in self.b_how.items():
            b.setChecked('how' not in self._to_pick and k == self.how)
        for k, b in self.b_size.items():
            b.setChecked('size' not in self._to_pick and k == ('real' if u == 1.0 else 'scale'))
        was, self._busy = self._busy, True
        try:
            if u != 1.0 and self.cb_scale.findData(u) >= 0:
                self.cb_scale.setCurrentIndex(self.cb_scale.findData(u))
        finally:
            self._busy = was
        self.scale_row.setVisible(u != 1.0 and 'size' not in self._to_pick)
        n = len(self._to_pick)
        self.lbl_pick2.setVisible(bool(n))
        self.lbl_pick2.setStyleSheet("color:white;background:#c0560c;font-weight:bold;padding:6px;border-radius:5px")
        self.lbl_pick2.setText("Pick one of each to start" if n == 2 else "Now pick %s" % ("how you're printing it" if 'how' in self._to_pick else "your sizes"))
        for i in range(1, self.tabs.count()):
            self.tabs.setTabEnabled(i, not n)
        if n:
            self.tabs.setCurrentIndex(0)
        self._buttons_show()

    # ---- the preview's two ways of looking, and the two build buttons
    def _view_row(self):
        from PySide6.QtGui import QFontMetrics
        r = QHBoxLayout()
        r.setContentsMargins(0, 0, 0, 0)
        r.setSpacing(0)
        r.addWidget(QLabel("Show it  "))
        self.b_view = {}
        for k, t, tip in (('built', "Built up", "How it looks when it's finished."), ('laid', "Laid out flat", "The pieces as they print.")):
            b = QPushButton(t)
            b.setCheckable(True)
            b.setAutoDefault(False)
            b.setStyleSheet(SEG_CSS)
            fo = b.font()                                   # room for it in bold, which is how it's written when it's the one picked
            fo.setBold(True)
            b.setMinimumWidth(QFontMetrics(fo).horizontalAdvance(t) + 44)
            b.setToolTip(tip)
            b.clicked.connect(lambda _c=False, k=k: self.set_view(k))
            r.addWidget(b)
            self.b_view[k] = b
        r.addStretch(1)
        return r

    def set_view(self, k):
        self.view_ = k
        self._buttons_show()
        self._pv_timer.start(10)

    def _build_buttons(self, row):
        self.b_build = QPushButton("Build it up")
        self.b_build.setToolTip("Puts the finished thing in your model.")
        self.b_lay = QPushButton("Lay out the pieces")
        for b, k in ((self.b_build, 'built'), (self.b_lay, 'laid')):
            b.setAutoDefault(False)
            b.clicked.connect(lambda _c=False, k=k: self.put_it(k))
            row.addWidget(b)

    def put_it(self, k):
        if self.view_ != k:
            self.set_view(k)
        self.tool.build(self)

    def need(self):
        """What has to be picked in the model for this item: (what, True if it can't be made without it), or None."""
        return self.needs_()

    def _ready(self):
        w = self.need()
        return not self._to_pick and (w is None or not w[1] or self._have(w[0]))

    def _buttons_show(self):
        if not hasattr(self, 'b_lay'):
            return
        ok = self._ready()
        lay = self.how == 'fdm' and self._can_lay
        self.b_build.setEnabled(ok)
        self.b_lay.setEnabled(ok and lay)
        self.b_lay.setToolTip("Puts the flat pieces on the ground beside your model, ready to print." if lay else
                              "This one is made in one piece, so there's nothing to lay out." if self.how == 'fdm' else
                              "Pick FDM on the Start here page for flat pieces.")
        for k, b in self.b_view.items():
            b.setChecked(k == self.view_ if lay else k == 'built')
        for k, b in (('built', self.b_build), ('laid', self.b_lay)):   # the one that puts in what the Preview is showing
            on = b.isEnabled() and lay and k == self.view_
            b.setStyleSheet("QPushButton{font-weight:bold;padding:6px 16px%s}" % (";background:#2e7d32;color:white;border:1px solid #1b5e20;border-radius:3px" if on else ""))
        self.b_view['laid'].setEnabled(lay)

    # ---- picking lines and shapes in the model
    def _pick_box(self):
        self.pickbox = QLabel()
        self.pickbox.setWordWrap(True)
        self.b_forget = QPushButton("Don't use the line")
        self.b_forget.setAutoDefault(False)
        self.b_forget.clicked.connect(self.forget_line)
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 0, 0, 0)
        v.addWidget(self.pickbox)
        v.addWidget(self.b_forget)
        return w

    def forget_line(self):
        self.path = None
        scene = getattr(self.viewport, 'scene', None)
        self._sel_key = (self.part, frozenset(id(e) for e in list(getattr(scene, 'selection', None) or [])))
        self.show_item()
        self.changed()

    def _have(self, what):
        if what == 'line':
            return self.path is not None
        d = self.item_vals.get(self.part) or {}
        return bool(d.get('faces2' if what == 'faces2' else 'face1'))

    def _pick_show(self):
        w = self.need()
        self.pickbox.setVisible(w is not None)
        self.b_forget.setVisible(w is not None and w[0] == 'line' and not w[1] and self.path is not None)
        if w is not None:
            what, must = w
            have = self._have(what)
            if what == 'line':
                if have:
                    L = sum(v_len(v_sub(b, a)) for a, b in zip(self.path, self.path[1:]))
                    u = self._per_mm()
                    n = len(self.path) - 2
                    t = "Using your line: %s, %s.<br>Click another line to change it." % (
                        "%.2f m long" % (L / 1000.0) if u == 1.0 else "%.0f mm long on your layout" % (L / u), "straight" if n < 1 else "1 bend" if n == 1 else "%d bends" % n)
                else:
                    t = "No line picked yet. <b>Click your line in the model.</b>" + ("" if must else "<br>Or leave it and " + self.no_line_)
            elif what == 'faces2':
                t = ("First shape picked. <b>Now click the second one.</b>" if self._first_face is not None else
                     "Using your two shapes.<br>Click another two to change them." if have else "<b>Click the first shape in the model</b> (its flat face).")
                have = have and self._first_face is None
            else:
                t = "Filling your shape.<br>Click another one to change it." if have else "<b>Click the shape to fill in the model</b> (its flat face)."
            self.pickbox.setText(t)
            self.pickbox.setStyleSheet("color:white;background:%s;padding:8px;border-radius:6px" % ("#2e7d32" if have else "#c0560c" if must or what != 'line' else "#5b6b7a"))
        self._buttons_show()

    def _per_mm(self):
        return float(self._unit_box().currentData() or 1.0)

    def _watch_start(self):
        from PySide6.QtCore import QTimer
        self._sel_timer = QTimer(self)
        self._sel_timer.setInterval(250)
        self._sel_timer.timeout.connect(self._watch)
        self._sel_timer.start()

    def _watch(self, again=False):
        """Looks at what's been clicked in the model."""
        if not self.isVisible() and not again:
            return
        scene = getattr(self.viewport, 'scene', None)
        sel = list(getattr(scene, 'selection', None) or [])
        key = (self.part, frozenset(id(e) for e in sel))
        if key == self._sel_key and not again:
            return
        self._sel_key = key
        w = self.need()
        if w is None or not sel:
            return
        try:
            if w[0] == 'line':
                es = [e for e in sel if not _r_is_face(e) and not _r_is_group(e)]
                if es and not any(_r_is_face(e) for e in sel):
                    full = joined_edges(scene, es)
                    if len(full) > len(es):
                        self._light_up(scene, full)
                p = self._sel_line()
                if p is not None and p != self.path:
                    self.path = p
                    self._pick_show()
                    self.show_item()
                    self.changed()
            else:
                self._watch_faces(scene, w[0])
        except Exception as e:
            print("%s: picking: %s" % (PLUGIN_NAME, e))

    def _light_up(self, scene, things):
        """Selects things in the model, so you can see what's been picked."""
        try:
            scene.select(things)
            self._sel_key = (self.part, frozenset(id(e) for e in things))
            self.viewport.update()
        except Exception as e:
            print("%s: %s" % (PLUGIN_NAME, e))


class LatticeDialog(StartAndPlace, QDialog):
    def __init__(self, cur, viewport, tool):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self.user_presets = load_presets()
        self._busy = False
        self.part = cur.get('part', FIRST) if cur.get('part') in BUILDERS else FIRST
        self._setup_start(cur)
        self.item_vals = {k: dict(d) for k, d in (cur.get('items') or {}).items() if k in BUILDERS and isinstance(d, dict)}
        lay = QVBoxLayout(self)
        self.info_box = QWidget()
        ib = QVBoxLayout(self.info_box)
        ib.setContentsMargins(0, 0, 0, 0)
        self.lbl_info = QLabel(INFO_TEXT)
        self.lbl_info.setWordWrap(True)
        ib.addWidget(self.lbl_info)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)
        self.lbl_report = QLabel()
        self.lbl_report.setWordWrap(True)
        self.lbl_report.setVisible(False)
        lay.addWidget(self.lbl_report)
        row = QHBoxLayout()
        lay.addLayout(row, 1)
        # ---- the catalogue, on the far left
        from PySide6.QtWidgets import QListWidget, QListView, QScrollArea
        from PySide6.QtCore import QSize
        cat_panel = QWidget()
        cpl = QVBoxLayout(cat_panel)
        cpl.setContentsMargins(0, 0, 0, 0)
        cpl.addWidget(QLabel("<b>Catalogue</b>"))
        self.cb_cat = QComboBox()
        self.cb_cat.addItem("Everything", None)
        for cat, _items in CATALOGUE:
            self.cb_cat.addItem(cat, cat)
        self.cb_cat.setToolTip("Show just one kind of thing in the catalogue.")
        cpl.addWidget(self.cb_cat)
        self.lst_cat = QListWidget()
        self.lst_cat.setViewMode(QListView.IconMode)
        self.lst_cat.setIconSize(QSize(96, 96))
        self.lst_cat.setGridSize(QSize(118, 140))
        self.lst_cat.setResizeMode(QListView.Adjust)
        self.lst_cat.setMovement(QListView.Static)
        self.lst_cat.setWordWrap(True)
        from PySide6.QtCore import Qt
        self.lst_cat.setTextElideMode(Qt.ElideNone)         # long names go on to a second line
        self.lst_cat.setUniformItemSizes(False)
        self.lst_cat.setMinimumHeight(300)
        self.lst_cat.setSpacing(2)
        self.lst_cat.setToolTip("Click a picture to see it in the Preview - then build it with the buttons at the bottom.")
        cpl.addWidget(self.lst_cat, 1)
        lrow = QHBoxLayout()
        b_lib = QPushButton("Save to my components")
        b_lib.setToolTip("Saves the item picked, as set up here, into IngeTrazo's components library, in a folder "
                         "'Eddy's Lattice & Framework', so it's there to drag in again.")
        b_lib.clicked.connect(self.save_component)
        lrow.addWidget(b_lib, 1)
        cpl.addLayout(lrow)
        cat_panel.setFixedWidth(270)
        row.addWidget(cat_panel)
        # ---- Preview and Key
        self.preview = LatticePreview()
        self.key = LatticeKey()
        self.left = QTabWidget()
        pvw = QWidget()
        pvl = QVBoxLayout(pvw)
        pvl.setContentsMargins(4, 4, 4, 0)
        pvl.addLayout(self._view_row())
        pvl.addWidget(self.preview, 1)
        self.left.addTab(pvw, "Preview")
        sc_ = QScrollArea()
        sc_.setWidgetResizable(True)
        sc_.setWidget(self.key)
        self.left.addTab(sc_, "Key (sizes)")
        self.left.setTabToolTip(1, "How big the item comes out at the usual scales.")
        row.addWidget(self.left, 3)
        # ---- the pages
        self.tabs = QTabWidget()
        self.tabs.setMinimumWidth(330)
        row.addWidget(self.tabs, 2)
        self.sp, self.ck, self.cbx = {}, {}, {}
        self._thick = []                                    # the Thicken to print box on the Sizes page

        def page(title):
            w = QWidget()
            fl = QFormLayout(w)
            self.tabs.addTab(w, title)
            return fl

        def spin(fl, key, label, lo, hi, dec, unit, step=None):
            s = QDoubleSpinBox()
            s.setDecimals(dec)
            s.setRange(lo, hi)
            s.setSuffix(unit)
            s.setSingleStep(step or 1.0)
            s.setKeyboardTracking(False)
            lab = QLabel(label)
            fl.addRow(lab, s)
            self.sp[key] = (s, lab)
            s.valueChanged.connect(self.changed)
            return s

        def combo(fl, key, label, items):
            c = QComboBox()
            for it in items:
                c.addItem(it[0], it[1])
            fl.addRow(QLabel(label), c)
            c.currentIndexChanged.connect(self.changed)
            self.cbx[key] = c
            return c

        def check(fl, key, text):
            c = QCheckBox(text)
            fl.addRow(c)
            c.toggled.connect(self.changed)
            self.ck[key] = c
            return c

        def note(fl, text):
            n_ = QLabel(text)
            n_.setWordWrap(True)
            n_.setStyleSheet("color: gray;")
            fl.addRow(n_)
            return n_
        # ---- Start here
        fs = page("Start here")
        fs.addRow(self._start_box([(n_, s_) for n_, s_ in PRINT_SCALES if s_ > 0]))
        fs.addRow(self._drawn_box())
        st_ = QLabel("<b>Or start from a picture</b><br><b>1</b> Click a picture on the left.<br><b>2</b> Type your sizes on the <b>Sizes</b> page.<br>"
                     "<b>3</b> Click <b>Build it up</b> to see it in your model, or <b>Lay out the pieces</b> to print them.")
        st_.setWordWrap(True)
        fs.addRow(st_)
        self.lbl_picked = QLabel()
        self.lbl_picked.setWordWrap(True)
        fs.addRow(self.lbl_picked)
        self.lbl_tip = QLabel()
        self.lbl_tip.setWordWrap(True)
        self.lbl_tip.setStyleSheet('color:#40505c')
        fs.addRow(self.lbl_tip)
        # ---- Sizes: only the ones that change the item picked
        w = QWidget()
        wl = QVBoxLayout(w)
        self.lbl_item = QLabel()
        self.lbl_item.setWordWrap(True)
        wl.addWidget(self.lbl_item)
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QScrollArea.NoFrame)
        inner = QWidget()
        self.fl_item = QFormLayout(inner)
        self.fl_item.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sa.setWidget(inner)
        sa.viewport().setAutoFillBackground(False)
        inner.setAutoFillBackground(False)
        wl.addWidget(self._pick_box())
        wl.addWidget(sa, 1)
        r2 = QHBoxLayout()
        b_line = QPushButton("Take the size from my line")
        b_line.clicked.connect(self.from_line)
        b_usual = QPushButton("Back to usual sizes")
        b_usual.clicked.connect(self.usual)
        r2.addWidget(b_line)
        r2.addWidget(b_usual)
        self.cb_unit = QComboBox()
        for t_, u_ in [("Real-world mm", 1.0)] + [("Model mm at " + n_, s_) for n_, s_ in PRINT_SCALES if s_ > 0]:
            self.cb_unit.addItem(t_, u_)
        self.cb_unit.setToolTip("Real-world: type how big the real thing is. Model: type how big you want it on your layout, handy when you've "
                                "measured a gap. Either way it's the same frame and it's built full size, for Scale Studio to scale down.")
        self.cb_unit.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.cb_unit.setMinimumContentsLength(12)
        self.cb_unit.currentIndexChanged.connect(self._unit_changed)
        self.cbx['tunit'] = self.cb_unit
        self._unit = 1.0
        ur = QHBoxLayout()
        ul = QLabel("Type sizes in")
        ul.setToolTip(self.cb_unit.toolTip())
        ur.addWidget(ul)
        ur.addWidget(self.cb_unit, 1)
        wl.insertLayout(1, ur)
        self.b_line = b_line
        wl.addWidget(self._thick_box())
        wl.addLayout(r2)
        self.tabs.addTab(w, "Sizes")
        self.iw = {}                                        # key -> (label or None, widget)
        for k, (lab, lo, hi, unit, step, tip) in SIZES.items():
            s = QDoubleSpinBox()
            s.setDecimals(0)
            s.setRange(lo, hi)
            s.setSuffix(unit)
            s.setSingleStep(step)
            s.setKeyboardTracking(False)
            s.setToolTip(tip)
            lb = QLabel(lab)
            lb.setToolTip(tip)
            s.valueChanged.connect(lambda _x, k=k: self.item_changed(k))
            self.iw[k] = (lb, s)
        for k, (lab, items, tip) in CHOICES.items():
            c = QComboBox()
            for it in items:
                c.addItem(it[0], it[1])
            c.setToolTip(tip)
            c.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            c.setMinimumContentsLength(12)
            lb = QLabel(lab)
            lb.setToolTip(tip)
            c.currentIndexChanged.connect(lambda _x, k=k: self.item_changed(k))
            self.iw[k] = (lb, c)
        for k, (lab, tip) in TICKS.items():
            c = QCheckBox(lab)
            c.setToolTip(tip)
            c.toggled.connect(lambda _x, k=k: self.item_changed(k))
            self.iw[k] = (None, c)
        for lb, wd in self.iw.values():
            for q in (lb, wd):
                if q is not None:
                    q.setParent(inner)
                    q.hide()
        self._rows = None
        self._more, self._same, self._heads = False, set(), {}
        self.b_more = QPushButton()
        self.b_more.setAutoDefault(False)
        self.b_more.setStyleSheet('padding: 5px;')
        self.b_more.setToolTip("The shape, what it's made of, corner plates, rivets and so on. You don't need these to get going.")
        self.b_more.clicked.connect(self.more_rows)
        # ---- Colours
        fc = page("Colours")
        combo(fc, 'c_steel', "Uprights", STEELS)
        combo(fc, 'c_bars', "Bars", BARC_)
        combo(fc, 'c_timber', "Timber", TIMBERS)
        check(fc, 'paint', "Paint the parts")
        note(fc, "Each colour is a material of its own (Eddy - Lattice ...), so you can change it later in "
                 "IngeTrazo's materials, or with 3D Layers & Colours.")
        # ---- Print
        fp = page("Print")
        combo(fp, 'sides', "Roundness", [("8 sides (very light)", 8), ("12 sides (light)", 12), ("16 sides", 16),
                                         ("24 sides", 24), ("32 sides (very round)", 32)])
        combo(fp, 'smooth', "Smoother round parts", [("Normal", 1.0), ("Smoother (twice the sides)", 2.0), ("Smoothest (three times)", 3.0)])
        spin(fp, 'size_pct', "Size (all over)", 10.0, 400.0, 0, " %", 5.0)
        spin(fp, 'nozzle', "Your nozzle", 0.1, 1.2, 2, MM, 0.05)
        spin(fp, 'layerh', "Your layer height", 0.04, 0.6, 2, MM, 0.02)
        for k in ('nozzle', 'layerh'):
            self.sp[k][0].valueChanged.connect(lambda _x: None if self._busy else self._thick_show())
        check(fp, 'one_group', "Each piece in one group (prints as one piece)")
        check(fp, 'separate', "Built up, keep the sides as separate pieces")
        note(fp, "Thicken to print is on the Sizes page. Resin or FDM is on the Start here page.")
        # ---- presets
        prow = QHBoxLayout()
        prow.setContentsMargins(0, 0, 0, 0)
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        prow.addWidget(self.cb_preset, 1)
        b_up = QPushButton("\u25b2")
        b_up.setToolTip("Moves the preset you have open up the list.")
        b_dn = QPushButton("\u25bc")
        b_dn.setToolTip("Moves the preset you have open down the list.")
        for b_ in (b_up, b_dn):
            b_.setFixedWidth(28)
            prow.addWidget(b_)
        b_up.clicked.connect(lambda: self.move_preset(-1))
        b_dn.clicked.connect(lambda: self.move_preset(1))
        b_save = QPushButton("Save")
        b_saveas = QPushButton("Save as...")
        b_del = QPushButton("Delete")
        b_dir = QPushButton("Folder")
        for b in (b_save, b_saveas, b_del, b_dir):
            prow.addWidget(b)
        self.preset_bar = QWidget()
        self.preset_bar.setLayout(prow)
        lay.addWidget(self.preset_bar)
        brow = QHBoxLayout()
        b_close = QPushButton("Close")
        for b in (b_close, b_save, b_saveas, b_del, b_dir, b_up, b_dn, b_line, b_usual, b_lib):
            b.setAutoDefault(False)
        self.cb_lasttab = QCheckBox("Open at the last page used")
        st = _ui_settings()
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        self._build_buttons(brow)
        brow.addStretch(1)
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.setAutoDefault(False)
        self.b_info.toggled.connect(lambda on: self.info_box.setVisible(bool(on)))
        brow.addWidget(self.b_info)
        brow.addWidget(self.cb_lasttab)
        brow.addWidget(b_close)
        lay.addLayout(brow)
        self.cb_preset.currentIndexChanged.connect(self.apply_preset)
        b_save.clicked.connect(self.save_preset)
        b_saveas.clicked.connect(lambda: self.save_preset_as())
        b_del.clicked.connect(self.delete_preset)
        b_dir.clicked.connect(self.open_folder)
        b_close.clicked.connect(self.close)
        from PySide6.QtCore import QTimer
        self._pv_timer = QTimer(self)
        self._pv_timer.setSingleShot(True)
        self._pv_timer.timeout.connect(self.redraw)
        self._fill_catalogue()
        self.cb_cat.currentIndexChanged.connect(self._filter_catalogue)
        self.lst_cat.currentItemChanged.connect(self._catalogue_picked)
        self.refresh_presets()
        self.set_values(cur)
        self._start_show()
        self._watch_start()
        if self.cb_lasttab.isChecked() and not self._to_pick:
            try:
                self.tabs.setCurrentIndex(int(st.get('tab', 0)))
            except Exception:
                pass
        self.tabs.currentChanged.connect(lambda i: _ui_settings_save(tab=int(i)))
        self.cb_lasttab.toggled.connect(lambda on: _ui_settings_save(remember_tab=bool(on)))

    # ------------------------------------------------------------ Thicken to print (1.3)
    def _thick_box(self):
        """The box on the Sizes page that picks your scale and how thick thin parts print."""
        from PySide6.QtWidgets import QFrame
        fr = QFrame()
        fr.setObjectName("thickbox")
        fl = QFormLayout(fr)
        fl.setContentsMargins(8, 6, 8, 6)
        b = {'frame': fr}
        for k, lab, items, tip in (
                ('pscale', "<b>Thicken to print</b>", PRINT_SCALES, "The scale you're printing at. Thin bars, rods and plates are made just thick enough "
                                                                    "to print. Anything thicker is left alone."),):
            c = QComboBox()
            for t_, v_ in items:
                c.addItem(t_, v_)
            c.setToolTip(tip)
            lb = QLabel(lab)
            lb.setToolTip(tip)
            fl.addRow(lb, c)
            b[k], b[k + '_l'] = c, lb
        for k, lab, lo, hi, dec, step, tip in (
                ('tlines', "How wide?", 1, 10, 0, 1.0, "How many lines of filament wide the thinnest parts are, side by side. One is finest, two is stronger."),
                ('tlayers', "How high?", 1, 30, 0, 1.0, "How many layers high the thinnest parts are, on the pieces laid out flat."),
                ('rmm', "Thinnest part", 0.1, 3.0, 2, 0.05, "The thinnest anything prints, on the finished model.")):
            q = QDoubleSpinBox()
            q.setDecimals(dec)
            q.setRange(lo, hi)
            q.setSingleStep(step)
            q.setKeyboardTracking(False)
            q.setToolTip(tip)
            lb = QLabel(lab)
            lb.setToolTip(tip)
            fl.addRow(lb, q)
            b[k], b[k + '_l'] = q, lb
        for k, lab in (('min_rod', "Bars and rods at least"), ('min_wall', "Plates and flats at least")):
            q = QDoubleSpinBox()
            q.setDecimals(0)
            q.setRange(0.0, 300.0)
            q.setSuffix(MM)
            q.setSingleStep(5.0)
            q.setKeyboardTracking(False)
            q.setToolTip("Full size, before scaling.")
            lb = QLabel(lab)
            fl.addRow(lb, q)
            b[k], b[k + '_l'] = q, lb
        b['say'] = QLabel()
        b['say'].setWordWrap(True)
        fl.addRow(b['say'])
        self._thick.append(b)
        if len(self._thick) == 1:
            self.cbx['pscale'] = b['pscale']
            for k in ('tlines', 'tlayers', 'rmm', 'min_rod', 'min_wall'):
                self.sp[k] = (b[k], b[k + '_l'])
        b['pscale'].currentIndexChanged.connect(lambda _i, b=b: self._thick_changed(b))
        for k in ('tlines', 'tlayers', 'rmm', 'min_rod', 'min_wall'):
            b[k].valueChanged.connect(lambda _x, b=b: self._thick_changed(b))
        return fr

    def _thick_changed(self, b):
        if self._busy:
            return
        self._busy = True
        try:
            m0 = self._thick[0]
            if b is not m0:
                m0['pscale'].setCurrentIndex(b['pscale'].currentIndex())
                for k in ('tlines', 'tlayers', 'rmm', 'min_rod', 'min_wall'):
                    m0[k].setValue(b[k].value())
        finally:
            self._busy = False
        self._thick_show()
        self.changed()

    def _nozzle(self):
        """(how wide a line is, how high a layer is) in mm, from the Print page."""
        q, h = self.sp.get('nozzle'), self.sp.get('layerh')
        return (q[0].value() if q else 0.4), (h[0].value() if h else 0.2)

    def _thick_show(self):
        """Both boxes say the same, and say what will come off the printer."""
        was, self._busy = self._busy, True
        try:
            m0 = self._thick[0]
            sc = m0['pscale'].currentData()
            wide, high = self._nozzle()
            resin = self.how == 'resin'
            if sc > 0:
                th = m0['rmm'].value() if resin else m0['tlines'].value() * wide
                for k in ('min_rod', 'min_wall'):
                    m0[k].setValue(min(75.0, float(math.ceil(sc * th - 1e-6))))
            fmt = lambda x: ("%.2f" % x).rstrip('0').rstrip('.')
            m0['tlines'].setSuffix(" line%s  (%s mm)" % ("" if m0['tlines'].value() < 1.5 else "s", fmt(m0['tlines'].value() * wide)))
            m0['tlayers'].setSuffix(" layer%s  (%s mm)" % ("" if m0['tlayers'].value() < 1.5 else "s", fmt(m0['tlayers'].value() * high)))
            m0['rmm'].setSuffix(MM)
            if sc == 0:
                say = "Not thickened. A 50 mm bar is only 0.6 mm wide at 1:80, so choose your scale before you print."
            elif sc < 0:
                say = "0 = as thin as real."
            else:
                got = m0['min_rod'].value() / sc
                say = "Nothing prints thinner than %s mm." % fmt(got) if resin else \
                    "Nothing prints thinner than %s mm wide and %s mm high." % (fmt(got), fmt(m0['tlayers'].value() * high))
                if got < th - 0.02:
                    say += " That's as wide as it can go at this scale: any wider and the parts would run into each other."
            for b in self._thick:
                if b is not m0:
                    b['pscale'].setCurrentIndex(m0['pscale'].currentIndex())
                    for k in ('tlines', 'tlayers', 'rmm', 'min_rod', 'min_wall'):
                        b[k].setSuffix(m0[k].suffix())
                        b[k].setValue(m0[k].value())
                for k in ('min_rod', 'min_wall'):
                    for q in (b[k], b[k + '_l']):
                        q.setVisible(sc < 0)
                for k, on in (('tlines', not resin), ('tlayers', not resin), ('rmm', resin)):
                    for q in (b[k], b[k + '_l']):
                        q.setVisible(sc > 0 and on)
                b['say'].setText(say)
                b['frame'].setStyleSheet("#thickbox{border:2px solid %s;border-radius:6px}" % ("#c0560c" if sc == 0 else "#2e7d32"))
        finally:
            self._busy = was

    # ------------------------------------------------------------ picking lines and shapes
    # 1.7: lattice on something you've drawn, one click from the first page
    def _drawn_box(self):
        w = QWidget()
        v = QVBoxLayout(w)
        v.setContentsMargins(0, 4, 0, 4)
        self.lbl_drawn = QLabel()
        self.lbl_drawn.setWordWrap(True)
        v.addWidget(self.lbl_drawn)
        self.b_drawn = {}
        for k, t, tip in (('fill', "Fill a shape with lattice", "Any flat shape: click it in the model and the bars are cut to fit it."),
                          ('join', "Join two shapes", "A square on the ground and another square or a circle above it, say. The lattice goes up from one to the other."),
                          ('follow', "Run it along a line", "A straight line, or one with corners or a curve in it.")):
            b = QPushButton(t)
            b.setAutoDefault(False)
            b.setToolTip(tip)
            b.clicked.connect(lambda _c=False, k=k: self.use_drawn(k))
            v.addWidget(b)
            self.b_drawn[k] = b
        self._drawn_key = None
        self._drawn_show(None)
        return w

    def _drawn_show(self, what):
        """what: the button that suits what's picked in the model."""
        if what == self._drawn_key and self.lbl_drawn.text():
            return
        self._drawn_key = what
        self.lbl_drawn.setText({'fill': "<b>You've got a shape picked in the model:</b>", 'join': "<b>You've got two shapes picked in the model:</b>",
                                'follow': "<b>You've got a line picked in the model:</b>"}.get(what, "<b>Put it on something you've drawn?</b>"))
        for k, b in self.b_drawn.items():
            b.setStyleSheet("QPushButton{font-weight:bold;padding:7px 10px;%s}" % (
                "background:#c0560c;color:white;border:1px solid #8a3d08;border-radius:4px" if k == what else ""))

    def use_drawn(self, k):
        if self.part in FACE_KINDS or self.part == k:
            self._first_face = None
        it = self._cat_items.get(k)
        if it is None:
            return
        self.cb_cat.setCurrentIndex(0)
        self.lst_cat.setCurrentItem(it)
        self.lst_cat.scrollToItem(it)
        self._watch(True)                                   # what's picked already is used straight away
        self.tabs.setCurrentIndex(1)

    def _watch(self, again=False):
        if self.isVisible():
            try:
                scene = getattr(self.viewport, 'scene', None)
                sel = list(getattr(scene, 'selection', None) or [])
                key = tuple(id(e) for e in sel)
                if key != getattr(self, '_drawn_sel', None):
                    self._drawn_sel = key
                    n = len(picked_faces(scene, True) or []) if any(_r_is_face(e) for e in sel) else 0
                    lines = any(not _r_is_face(e) and not _r_is_group(e) for e in sel)
                    self._drawn_show('join' if n == 2 else 'fill' if n == 1 else 'follow' if lines and not n else None)
            except Exception as e:
                print("%s: picking: %s" % (PLUGIN_NAME, e))
        StartAndPlace._watch(self, again)

    no_line_ = "type the bend under <b>More choices</b>."

    def follows_(self):
        return self.part not in FACE_KINDS and bool(dict(ITEM_DEF.get(self.part, OPT_DEF), **(self.item_vals.get(self.part) or {})).get('along'))

    def needs_(self):
        n = FACE_KINDS.get(self.part)
        if n:
            return ('faces2' if n == 2 else 'face1', True)
        return ('line', self.part != 'bendformer') if self.follows_() else None

    def tip_(self):
        w = self.needs_()
        if w and w[0] == 'faces2':
            return "Draw two shapes, say a big square and a small one above it. Click one, then the other, and it joins them."
        if w and w[0] == 'face1':
            return "Draw any flat shape and click it. The bars are cut to fit."
        if self.part == 'bendformer':
            return "Click a curved or bent line in your model and it makes a block to bend a piece on. Jibs, towers and round frames can make their own: tick the box on their Sizes page."
        if w:
            return "Draw a line in your model and click it. The frame goes along it, corners and all."
        return ""

    def _watch_faces(self, scene, what):
        got = picked_faces(scene, True)
        if not got:
            return
        if what == 'face1':
            if len(got) == 1 and got[0]['loop'] != ((self.item_vals.get(self.part) or {}).get('face1') or {}).get('loop'):
                self.use_faces(got)
            return
        have = (self.item_vals.get(self.part) or {}).get('faces2') or []
        if len(got) >= 2:
            if [f['loop'] for f in got[:2]] != have and [f['loop'] for f in reversed(got[:2])] != have:
                self.use_faces(got[:2])
            return
        f = got[0]
        if self._first_face is None:
            self._first_face = f
            self._pick_show()
        elif f['loop'] != self._first_face['loop']:
            self.use_faces([self._first_face, f])

    def use_faces(self, got):
        """Takes the shapes clicked in the model."""
        many = FACE_KINDS.get(self.part)
        scene = getattr(self.viewport, 'scene', None)
        self._first_face = None
        clean = [{q: x for q, x in f.items() if q != 'face'} for f in got]
        d = self.item_vals.setdefault(self.part, {})
        if many == 2:
            d['faces2'] = [f['loop'] for f in clean]
            a, b = [middle([tuple(p) for p in f['loop']]) for f in clean]
            L = v_len(v_sub(b, a))
            wide = max(v_len(v_sub(tuple(f['loop'][i]), tuple(f['loop'][i - 1]))) for f in clean for i in range(len(f['loop'])))
            self._suit(d, min(wide, L), L)
        else:
            d['face1'] = clean[0]
            P = [tuple(p) for p in clean[0]['loop']]
            big = max(v_len(v_sub(p, q)) for p in P for q in P)
            if self.part == 'fill':
                d['mesh'] = float(max(20, round(big / 11.0)))
                d['chord'] = float(max(5, round(big / 55.0)))
                d['barw'] = float(max(3, round(big / 85.0)))
                d['ct'], d['bt'] = float(max(1, round(big / 260.0))), float(max(1, round(big / 340.0)))
                d['pt'] = float(max(1, round(big / 110.0)))
        self._faces_from = getattr(self, '_faces_from', {})
        self._faces_from[self.part] = [f['face'] for f in got]
        if many == 2:
            self._light_up(scene, [f['face'] for f in got])
        self.show_item()
        self.changed()

    def _suit(self, d, wide, L):
        """Sizes to suit the faces: bays about as long as they're wide, and bars in proportion."""
        d['bay'] = float(max(40, round(min(wide * 0.75, L / 3.0))))
        d['chord'] = float(max(5, round(wide * 0.06)))
        d['barw'] = float(max(3, round(wide * 0.036)))
        d['ct'], d['bt'] = float(max(1, round(wide * 0.009))), float(max(1, round(wide * 0.007)))
        d['pt'] = float(max(1, round(wide * 0.03)))

    # ------------------------------------------------------------ the catalogue
    def _fill_catalogue(self):
        from PySide6.QtWidgets import QListWidgetItem
        from PySide6.QtGui import QIcon, QPixmap, QColor
        from PySide6.QtCore import Qt, QTimer
        self.lst_cat.clear()
        self._cat_items = {}
        blank = QPixmap(96, 96)
        blank.fill(QColor(246, 246, 242))
        for cat, items in CATALOGUE:
            for name, k, _f in items:
                it = QListWidgetItem(QIcon(blank), name)
                it.setData(Qt.UserRole, k)
                it.setTextAlignment(Qt.AlignHCenter | Qt.AlignTop)
                it.setToolTip("%s - %s" % (cat, name))
                self.lst_cat.addItem(it)
                self._cat_items[k] = it
        self._thumb_todo = [k for _n, k in PARTS]
        self._thumb_colours = None
        self._thumb_timer = QTimer(self)
        self._thumb_timer.timeout.connect(self._thumb_tick)
        self._thumb_timer.start(15)

    def _thumb_tick(self):
        # one picture at a time, so the window stays quick
        if not self._thumb_todo:
            self._thumb_timer.stop()
            return
        k = self._thumb_todo.pop(0)
        try:
            from PySide6.QtGui import QIcon
            self._cat_items[k].setIcon(QIcon(part_thumbnail(k, self.values())))
        except Exception as e:
            print("%s: catalogue picture %s: %s" % (PLUGIN_NAME, k, e))

    def _thumbs_follow_colours(self, v):
        key = tuple(v.get(k) for k in ('c_steel', 'c_bars', 'c_timber'))
        if key == self._thumb_colours:
            return
        first = self._thumb_colours is None
        self._thumb_colours = key
        if first:
            return
        self._thumb_todo = [k for _n, k in PARTS]
        self._thumb_timer.start(15)

    def _filter_catalogue(self, *_):
        cat = self.cb_cat.currentData()
        for k, it in self._cat_items.items():
            it.setHidden(cat is not None and PART_CAT.get(k) != cat)

    def _catalogue_picked(self, cur, _prev=None):
        if cur is None or self._busy:
            return
        from PySide6.QtCore import Qt
        self.part = cur.data(Qt.UserRole)
        self._first_face, self._sel_key = None, None
        self.left.setCurrentIndex(0)
        if self.tabs.currentIndex() == 0 and not self._to_pick:
            self.tabs.setCurrentIndex(1)                    # its sizes are what you want next
        self.show_item()
        self.changed()

    def _show_in_catalogue(self):
        it = self._cat_items.get(self.part)
        if it is not None and self.lst_cat.currentItem() is not it:
            self.lst_cat.blockSignals(True)
            self.lst_cat.setCurrentItem(it)
            self.lst_cat.blockSignals(False)
            self.lst_cat.scrollToItem(it)

    # ------------------------------------------------------------ this item's sizes and choices
    def iv_(self):
        """This item's sizes and choices as they stand."""
        return item_values(self.part, {'items': self.item_vals, 'how': self.how, '_path': self.path if self.follows_() else None})

    def show_item(self):
        """Fills the Sizes page for the item picked, with only what changes it."""
        self._set_units()
        v = self.iv_()
        keys = shown_keys(self.part, v)
        was = self._busy
        self._busy = True
        try:
            for k in keys:
                w = self.iw[k][1]
                if isinstance(w, QDoubleSpinBox):
                    w.setValue(float(v[k]) / (self._unit if SIZES[k][3] == MM else 1.0))
                elif isinstance(w, QCheckBox):
                    w.setChecked(bool(v[k]))
                else:
                    i = w.findData(v[k])
                    w.setCurrentIndex(max(0, i))
        finally:
            self._busy = was
        order, same = page_rows(keys, v, self._more)
        self._same = set(w for w, d in PAIRS.items() if d in same)
        if order != self._rows:
            foc = self.focusWidget()
            while self.fl_item.rowCount():
                r = self.fl_item.takeRow(0)
                for q in (r.labelItem, r.fieldItem):
                    if q is not None and q.widget() is not None:
                        q.widget().hide()
            for k in order:
                if k == '+':
                    self.b_more.setText("Fewer choices" if self._more else "More choices...")
                    self.fl_item.addRow(self.b_more)
                    self.b_more.show()
                    continue
                if isinstance(k, tuple):
                    h = self._heads.get(k[1])
                    if h is None:
                        h = self._heads[k[1]] = QLabel("<b>%s</b>" % k[1])
                        h.setStyleSheet("color: #8e1d33; padding-top: 8px;")
                    self.fl_item.addRow(h)
                    h.show()
                    continue
                lb, w = self.iw[k]
                if lb is None:
                    self.fl_item.addRow(w)
                else:
                    self.fl_item.addRow(lb, w)
                    lb.show()
                w.show()
            self._rows = order
            if foc is not None and foc.isVisible():
                foc.setFocus()
        for k in ('W', 'D'):
            lb = self.iw[k][0]
            if lb is not None:
                t_ = SIZES[k][0] if v.get('tapers') else SIZES[k][0].replace(", big end", "")
                lb.setText(t_)
        self.lbl_item.setText("<b>%s</b>" % PART_NAMES.get(self.part, self.part))
        self.b_line.setVisible('L' in keys)
        self._pick_show()

    def item_changed(self, k):
        if self._busy:
            return
        w = self.iw[k][1]
        val = float(w.value()) * (self._unit if k in SIZES and SIZES[k][3] == MM else 1.0) if isinstance(w, QDoubleSpinBox) else bool(w.isChecked()) if isinstance(w, QCheckBox) else w.currentData()
        self.item_vals.setdefault(self.part, {})[k] = val
        if k in self._same:                                 # square: the depth goes with the width
            self.item_vals[self.part][PAIRS[k]] = even_depth(self.iv_(), val)
        if k not in SIZES:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self.show_item)            # a choice can bring other rows with it
        self.changed()

    def _unit_changed(self, *_):
        if not self._busy:
            self.show_item()
            self.changed()

    def _set_units(self):
        """Real-world or model mm in the size boxes. The sizes kept are always real ones, so it's the same frame either way."""
        u = float(self.cb_unit.currentData() or 1.0)
        if u == self._unit:
            return
        self._unit = u
        was, self._busy = self._busy, True
        try:
            for k, (_l, lo, hi, unit, step, _t) in SIZES.items():
                if unit == MM:
                    s = self.iw[k][1]
                    s.setDecimals(0 if u == 1.0 else 2)
                    s.setRange(lo / u if u == 1.0 else 0.0 if lo == 0 else max(0.01, lo / u), hi / u)
                    s.setSingleStep(step if u == 1.0 else 0.1 if step / u < 0.3 else 0.5 if step / u < 1.0 else 1.0)
        finally:
            self._busy = was

    def more_rows(self):
        """Shows or hides the rest of the sizes and choices."""
        self._more = not self._more
        self.show_item()

    def usual(self):
        self.item_vals.pop(self.part, None)
        self.show_item()
        self.changed()

    def _line(self):
        """The line to follow, if this item is following one."""
        return self.path if self.follows_() else None

    def _sel_line(self):
        """The line selected in the model: its points in mm, the low end first. None if there isn't one."""
        scene = getattr(self.viewport, 'scene', None)
        try:
            ch = route_lines(scene, list(getattr(scene, 'selection', None) or []))
        except Exception:
            ch = []
        if not ch:
            return None
        pts = [tuple(c / SCALE for c in p) for p in ch[0][0]]
        out = []
        for p in pts:                                       # points along a straight bit aren't needed
            if len(out) >= 2 and v_len(v_cross(v_norm(v_sub(out[-1], out[-2])), v_norm(v_sub(p, out[-1])))) < 1e-4:
                out.pop()
            out.append(p)
        if len(out) < 2:
            return None
        if out[-1][2] < out[0][2] - 50.0:
            out.reverse()
        return out

    def from_line(self):
        pts = self._sel_line()
        if pts is None:
            self.show_report("Select a line in your model first, then this button.", bad=True)
            return
        L = sum(v_len(v_sub(b, a)) for a, b in zip(pts, pts[1:]))
        lo, hi = SIZES['L'][1], SIZES['L'][2]
        self.item_vals.setdefault(self.part, {})['L'] = float(round(max(lo, min(hi, L))))
        self.show_item()
        self.changed()
        self.show_report("Your line is %.0f mm long, so that's how long it is now. To run it along the line, tick Follow a line I've drawn." % L)

    # ------------------------------------------------------------ the components library
    def save_component(self):
        scene = getattr(self.viewport, 'scene', None)
        if scene is None:
            return
        try:
            path = save_to_library(scene, self.part, self.values())
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.warning(self, PLUGIN_NAME, "Couldn't save it to the components library:\n%s" % e)
            return
        self.show_report("Saved %s to your components library:\n%s" % (PART_NAMES.get(self.part, self.part), path))

    # ------------------------------------------------------------ values
    def values(self):
        d = {'part': self.part, 'how': self.how, 'show': self.view_, 'items': {k: dict(x) for k, x in self.item_vals.items()}}
        for k, (s, _l) in self.sp.items():
            d[k] = float(s.value())
        for k, c in self.ck.items():
            d[k] = bool(c.isChecked())
        for k, c in self.cbx.items():
            d[k] = c.currentData()
        sc = float(d.get('pscale') or 0.0)                  # how high the thinnest parts of a flat piece are, full size
        d['min_high'] = sc * d['tlayers'] * d['layerh'] if sc > 0 and self.how == 'fdm' else 0.0
        return d

    def set_values(self, d):
        if 'min_rod' in d and 'pscale' not in d:            # saved before 1.3
            d = dict(d, pscale=-1.0 if (d['min_rod'] or d.get('min_wall')) else 0.0)
        if 'pthick' in d and 'tlines' not in d:             # saved when it was one choice
            d = dict(d, tlines=2.0 if float(d['pthick'] or 0.5) > 0.6 else 1.0, tlayers=4.0 if float(d['pthick'] or 0.5) > 0.6 else 2.0)
        if d.get('how') in ('fdm', 'resin'):
            self.how = d['how']
        self._busy = True
        try:
            for k, (s, _l) in self.sp.items():
                if k in d:
                    s.setValue(float(d[k]))
            for k, c in self.ck.items():
                if k in d:
                    c.setChecked(bool(d[k]))
            for k, c in self.cbx.items():
                if k in d:
                    i = c.findData(d[k])
                    if i >= 0:
                        c.setCurrentIndex(i)
            for k, x in (d.get('items') or {}).items():
                if k in BUILDERS and isinstance(x, dict):
                    self.item_vals[k] = dict(x)
            if d.get('part') in BUILDERS:
                self.part = d['part']
            self._first_face, self._sel_key = None, None
            self._show_in_catalogue()
        finally:
            self._busy = False
        self._thick_show()
        self._start_show()
        self.show_item()
        self.changed()

    def changed(self, *_):
        if self._busy:
            return
        self.lbl_picked.setText("Picked: <b>%s</b> (%s)" % (PART_NAMES.get(self.part, self.part), PART_CAT.get(self.part, "")))
        self._thumbs_follow_colours(self.values())
        self.lbl_tip.setText(self.tip_())
        self._pick_show()
        self._pv_timer.start(120)

    def build_values(self):
        """Everything as it's set, with the line picked in the model and which way it's wanted."""
        v = self.values()
        v['lay'] = self.view_ == 'laid' and self.how == 'fdm'
        p = self._line()
        if p is not None and self.follows_():
            v['_path'] = [v_sub(q, p[0]) for q in p]
        return v

    def redraw(self):
        self.preview.show_it(self.build_values())
        self._can_lay = PIECES[0]
        self.key.show_it(PART_NAMES.get(self.part, ""), self.preview.groups)
        self._buttons_show()

    def show_report(self, text, bad=False):
        self.lbl_report.setText(text)
        self.lbl_report.setStyleSheet("color: #a05000;" if bad else "color: #206020;")
        self.lbl_report.setVisible(True)
        try:
            self.viewport.flash_status(text, 4000)
        except Exception:
            pass

    # ------------------------------------------------------------ presets
    def preset_order(self):
        names = list(BUILTIN_PRESETS) + [n for n in self.user_presets if n not in BUILTIN_PRESETS]
        order = _ui_settings().get('preset_order')
        if isinstance(order, list):
            names = [n for n in order if n in names] + [n for n in names if n not in order]
        return names

    def refresh_presets(self, select=None):
        self.cb_preset.blockSignals(True)
        self.cb_preset.clear()
        self.cb_preset.addItem("(pick a preset)", None)
        for n in self.preset_order():
            self.cb_preset.addItem(n, n)
        if select:
            i = self.cb_preset.findData(select)
            if i >= 0:
                self.cb_preset.setCurrentIndex(i)
        self.cb_preset.blockSignals(False)

    def move_preset(self, step):
        n = self.cb_preset.currentData()
        if not n:
            return
        order = self.preset_order()
        i = order.index(n)
        j = max(0, min(len(order) - 1, i + step))
        order[i], order[j] = order[j], order[i]
        _ui_settings_save(preset_order=order)
        self.refresh_presets(select=n)

    def apply_preset(self, *_):
        n = self.cb_preset.currentData()
        if not n:
            return
        d = dict(self.user_presets.get(n) or BUILTIN_PRESETS.get(n, {}))
        d.pop('name', None)
        self.set_values(d)

    def save_preset(self):
        n = self.cb_preset.currentData()
        if not n or n in BUILTIN_PRESETS:
            self.save_preset_as(prefill=(n + " (mine)") if n else PART_NAMES.get(self.part, ""))
            return
        self._keep(n)
        self.show_report("Saved the preset '%s'." % n)

    def _keep(self, name):
        v = self.values()
        v['items'] = {self.part: {q: x for q, x in item_values(self.part, v).items() if not q.startswith('_')}}    # the item picked and all its sizes
        save_preset(name, v)
        self.user_presets = load_presets()

    def save_preset_as(self, prefill=""):
        name, ok = QInputDialog.getText(self, PLUGIN_NAME, "Name for the preset:", QLineEdit.Normal, prefill or PART_NAMES.get(self.part, ""))
        name = (name or "").strip()
        if not ok or not name:
            return
        self._keep(name)
        self.refresh_presets(select=name)
        self.show_report("Saved the preset '%s'." % name)

    def delete_preset(self):
        n = self.cb_preset.currentData()
        if not n:
            return
        if n in BUILTIN_PRESETS and n not in self.user_presets:
            QMessageBox.information(self, PLUGIN_NAME, "That's a ready-made preset - it can't be deleted.")
            return
        if QMessageBox.question(self, PLUGIN_NAME, "Delete the preset '%s'?" % n) != QMessageBox.Yes:
            return
        try:
            os.remove(os.path.join(PRESET_DIR, _safe_name(n) + ".json"))
        except Exception:
            pass
        self.user_presets = load_presets()
        self.refresh_presets()

    def open_folder(self):
        os.makedirs(PRESET_DIR, exist_ok=True)
        try:
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(PRESET_DIR))
        except Exception as e:
            QMessageBox.information(self, PLUGIN_NAME, "Your presets are in:\n%s\n(%s)" % (PRESET_DIR, e))


# ---------------------------------------------------------------------------
# The tool
# ---------------------------------------------------------------------------
class LatticeTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Shift+F"
    description = "Lattice frames, tapered masts, crane jibs, towers and girders. Join two faces, fill a face or follow a line - ready to print, in any scale."

    _dialog = None

    def on_activate(self, viewport):
        dlg = LatticeTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.viewport = viewport
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        cur = dict(DEFAULTS)
        last = _ui_settings().get('last_values')
        if isinstance(last, dict):
            cur.update({k: last[k] for k in DEFAULTS if k in last})
        dlg = LatticeDialog(cur, viewport, self)
        LatticeTool._dialog = dlg

        def closed(*_):
            LatticeTool._dialog = None
            try:
                _ui_settings_save(last_values=dlg.values())
            except Exception:
                pass
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    def build(self, dlg):
        v = dlg.build_values()
        _ui_settings_save(last_values=no_faces(dlg.values()))
        scene = getattr(dlg.viewport, 'scene', None)
        if scene is None or not dlg._ready():
            return
        k = v['part']
        pts = dlg.path if v.get('_path') else None
        need = {1: 'face1', 2: 'faces2'}.get(FACE_KINDS.get(k))
        try:
            groups = build_part(k, v)
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't make it:\n%s" % e)
            return
        take = None
        if v['lay'] and PIECES[0] or k == 'bendformer':
            groups = beside_model(scene, groups)
            where = "laid out beside your model" if k != 'bendformer' else "beside your model"
        else:
            where = "between your two shapes" if need == 'faces2' else "in your shape" if need else "along your line" if pts is not None else "at the middle of the model"
            if pts is not None:
                groups = [(n, moved(sols, pts[0])) for n, sols in groups]
            if k in ('fill', 'meshfill') and item_values(k, v).get('takeface'):
                take = getattr(dlg, '_faces_from', {}).get(k)
        groups, holder, name = named_groups(k, v, groups)
        had = len(scene.groups)
        if self.add_to_scene(dlg.viewport, groups, v, holder, take):
            more = ""
            if v['lay'] and PIECES[0]:
                new = list(scene.groups)[had:]
                if new:
                    dlg._light_up(scene, new)
                    more = " They're picked, ready for 3D Scale Studio."
            elif dlg.how == 'fdm' and PIECES[0]:
                new = list(scene.groups)[had:]
                if new:
                    dlg._light_up(scene, new)
                    more = " It's picked. 3D Scale Studio lays its pieces out flat for you."
            dlg.show_report("Added: %s, %s.%s%s" % (name, where, more, (" (" + "; ".join(NOTES) + ")") if NOTES else ""))

    def add_to_scene(self, viewport, groups, v, holder, take=None):
        """groups: [(name, [solids in mm])]. One undo step for all of it."""
        stats = {'faces': 0, 'errors': 0, 'err': None}

        def mutate(scene):
            for face in take or ():
                m_ = mesh_of_face(scene, face)
                if m_ is not None:
                    remove_face(scene, m_, face)
            tops, meshes = build_groups(scene, groups, v, holder, stats)
            for g in tops:
                _ed3d_organise(scene, g)
                if hasattr(scene, 'add_group'):
                    scene.add_group(g)
                else:
                    scene.groups.append(g)
            finish_meshes(meshes)
        try:
            viewport.history.execute(SnapshotImport(mutate))
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add it:\n%s" % e)
            return False
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        print("%s: %d groups, %d faces" % (PLUGIN_NAME, len(groups), stats['faces']))
        if stats['errors']:
            print("%s: %d faces couldn't be made (%s)" % (PLUGIN_NAME, stats['errors'], stats['err']))
        return True


def _make_group(Group, mesh, name):
    try:
        g = Group(mesh, name=name)
    except TypeError:
        g = Group(name)
        g.mesh = mesh
    try:
        g.name = name
    except Exception:
        pass
    return g


def _make_holder(Group, name, kids):
    try:
        try:
            h = Group(name=name)
        except TypeError:
            h = Group(name)
        try:
            h.name = name
        except Exception:
            pass
        if hasattr(h, 'adopt'):
            h.adopt(kids)
        else:
            h.children = kids
        try:
            h.component = False
        except Exception:
            pass
        return h
    except Exception as e:
        print("%s: couldn't make the one group, so the parts go in loose: %s" % (PLUGIN_NAME, e))
        return None


def build_groups(scene, groups, v, holder, stats=None):
    """IngeTrazo groups for groups = [(name, [solids in mm])] (painted with materials in scene), not yet put in
    the model. Returns (the top groups, their meshes)."""
    from core.mesh import Mesh
    from core.group import Group
    stats = stats if stats is not None else {'faces': 0, 'errors': 0, 'err': None}
    tol = 1e-7
    paint = bool(v.get('paint', True))
    paints = run_paints(v)
    attrs = {}
    made = []
    meshes = []
    for name, sols in groups:
        mesh = Mesh()
        n_made = 0
        for so in sols:
            verts = {}

            def vx(q):
                k = (round(q[0] / tol), round(q[1] / tol), round(q[2] / tol))
                if k not in verts:
                    verts[k] = VertexWrapper(*q)
                return verts[k]
            for pts, pk in drawn_whole(so):             # 1.7: a face with gaps goes in cut up, its cuts hidden: IngeTrazo can fill gaps in
                try:
                    f = mesh.add_face([vx((p[0] * SCALE, p[1] * SCALE, p[2] * SCALE)) for p in pts])
                    n_made += 1
                except Exception as e:
                    stats['errors'] += 1
                    stats['err'] = e
                    continue
                if paint and f is not None:
                    if pk not in attrs:
                        nm, rgb = paints.get(pk, paints['steel'])
                        attrs[pk] = _paint_attrs(scene, nm, rgb)
                    try:
                        a_ = dict(getattr(f, 'attrs', None) or {})
                        a_.update(attrs[pk])
                        f.attrs = a_
                    except Exception:
                        pass
        if not n_made:
            continue
        stats['faces'] += n_made
        g = _make_group(Group, mesh, name)
        try:
            g.component = False
        except Exception:
            pass
        try:
            if not isinstance(getattr(g, 'ext', None), dict):
                g.ext = {}
            g.ext[NOT_WALL_KEY] = True
            if v.get('lay') and PIECES[0]:
                g.ext['ed3d_laid'] = True           # 3D Scale Studio leaves it this way up
        except Exception:
            pass
        made.append(g)
        meshes.append(mesh)
    if stats['faces'] == 0:
        raise RuntimeError("No faces could be created (%s)." % stats['err'])
    top = _make_holder(Group, holder, made) if holder and len(made) > 1 else None
    tops = [top] if top is not None else made
    mark_flat_kit(v, tops)
    return tops, meshes


FLAT_KEY = "ed3d_flat_kit"          # read by 3D Scale Studio: how to make this thing's flat pieces


def flat_measure(tops):
    """(faces, how spread out its corners are, the furthest one from the middle), the same whichever way it's turned."""
    from core.group import iter_placements
    pts, n = set(), 0
    for g in tops:
        for h, m in iter_placements(g):
            if h.mesh is None:
                continue
            n += len(h.mesh.faces)
            for w in h.mesh.vertices:
                p = w.position if m is None else m.map(w.position)
                pts.add((round(p.x(), 4), round(p.y(), 4), round(p.z(), 4)))
    if not pts:
        return 0, 0.0, 0.0
    c = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
    d = [math.sqrt(sum((p[i] - c[i]) ** 2 for i in range(3))) for p in pts]
    return n, math.sqrt(sum(q * q for q in d) / len(d)), max(d)


def mark_flat_kit(v, tops):
    """Built up to print in filament: it carries the recipe for its flat pieces, so 3D Scale Studio can lay them out."""
    if v.get('how') == 'resin' or v.get('lay') or not PIECES[0] or len(tops) != 1 or v.get('part') is None:
        return
    try:
        k = v['part']
        w = {q: x for q, x in v.items() if q != 'items'}
        w.update(items={k: (v.get('items') or {}).get(k) or {}}, lay=True, paint=False, one_group=True, separate=True)
        n, rms, far = flat_measure(tops)
        ext = dict(tops[0].ext) if isinstance(getattr(tops[0], 'ext', None), dict) else {}
        ext[FLAT_KEY] = {'maker': os.path.splitext(os.path.basename(__file__))[0], 'v': json.dumps(w), 'faces': n, 'rms': rms, 'far': far}
        tops[0].ext = ext
    except Exception as e:
        print("%s: its flat pieces won't be known to 3D Scale Studio: %s" % (PLUGIN_NAME, e))


def flat_kit(spec):
    """The flat pieces of something built up, as one group that isn't in the model. For 3D Scale Studio."""
    v = json.loads(spec['v'])
    k = v['part']
    groups, holder, _name = named_groups(k, v, build_part(k, v))
    tops, meshes = build_groups(None, groups, v, holder)
    finish_meshes(meshes)
    return tops[0] if len(tops) == 1 else None


def finish_meshes(meshes):
    for mesh in meshes:
        for fn_ in ('recompute_normals', 'update_normals', 'rebuild', 'invalidate'):
            m_ = getattr(mesh, fn_, None)
            if callable(m_):
                try:
                    m_()
                except Exception:
                    pass
        try:
            _soften_pipe_edges(mesh, [])
        except Exception as e:
            print("%s: softening: %s" % (PLUGIN_NAME, e))


def _walk_groups(groups, out, depth=0):
    for g in _items(groups):
        if depth > 50:
            return
        out.append(g)
        _walk_groups(getattr(g, 'children', None), out, depth + 1)
        _walk_groups(getattr(g, 'groups', None), out, depth + 1)


def mesh_of_face(scene, face):
    """The mesh a face belongs to: the loose geometry, or a group's mesh."""
    meshes = [getattr(scene, 'mesh', None)]
    gs = []
    _walk_groups(getattr(scene, 'groups', None), gs)
    meshes += [getattr(g, 'mesh', None) for g in gs]
    for m in meshes:
        if m is None:
            continue
        try:
            if face in m.faces:
                return m
        except Exception:
            pass
    return None


def remove_face(scene, mesh, face):
    """Takes the face away, and any of its edges no other face uses."""
    loop = list(getattr(face, 'loop', None) or [])
    try:
        scene.selection.discard(face)
    except Exception:
        pass
    mesh.remove_face(face)
    for i in range(len(loop)):
        try:
            e = mesh.find_edge(loop[i], loop[(i + 1) % len(loop)])
            if e is not None and not e.faces:
                try:
                    scene.selection.discard(e)
                except Exception:
                    pass
                mesh.remove_edge(e)
        except Exception:
            pass
    try:
        mesh.prune_orphan_vertices()
    except Exception:
        pass


WALL_MAX = 2.0         # metres: the back of the wall must be nearer than this


# ---------------------------------------------------------------------------
# IngeTrazo's components library: items saved as component files (.igz) in a folder of their own in it
# ---------------------------------------------------------------------------
LIBRARY_FOLDER = "Eddy's Lattice & Framework"


def named_groups(kind, v, groups):
    """The names the groups get in the model: (groups, holder name or None, the item's name)."""
    name = PART_NAMES.get(kind, kind)
    one = bool(v.get('one_group', True))
    if len(groups) == 1:
        return [(("%s (one piece)" % name) if one else name, groups[0][1])], None, name
    gs = [(("%s (one piece)" % n.replace(" (separate)", "")) if one else n.replace(" (separate)", ""), sols)
          for n, sols in groups]
    holder = name
    return gs, holder, name


def _user_library():
    import sys as _s
    for n, m in list(_s.modules.items()):
        if m is not None and n.endswith('core.user_library'):
            return m
    try:
        import core.user_library as m
        return m
    except Exception:
        return None


def library_root():
    ul = _user_library()
    if ul is None:
        return None
    try:
        roots = ul.folders()
    except Exception:
        roots = []
    return roots[0] if roots else ul.default_folder()


def _png_bytes(kind, v, size=128):
    try:
        from PySide6.QtCore import QBuffer, QByteArray, QIODevice
        pm = part_thumbnail(kind, v, size)
        ba = QByteArray()
        buf = QBuffer(ba)
        buf.open(QIODevice.WriteOnly)
        pm.save(buf, "PNG")
        return bytes(ba)
    except Exception:
        return None


def save_to_library(scene, kind, v):
    """Saves one item, as set up in the window, into the components library under its kind
    (Eddy's Lattice & Framework / Towers / Wind pump tower.igz). Returns the file written."""
    ul = _user_library()
    if ul is None:
        raise RuntimeError("This IngeTrazo has no components library to save to.")
    root = library_root()
    groups, holder, name = named_groups(kind, v, build_part(kind, v))
    tops, meshes = build_groups(scene, groups, v, holder)
    finish_meshes(meshes)
    from pathlib import Path
    folder = Path(root) / ul.safe_name(LIBRARY_FOLDER) / ul.safe_name(PART_CAT.get(kind, "Other"))
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (ul.safe_name(name) + ".igz")
    out = ul.save_selection(tops, scene, path, thumbnail=_png_bytes(kind, v))
    try:
        if not ul.is_inside(out):
            ul.add_folder(root)
    except Exception:
        pass
    refresh_library()
    return out


def refresh_library():
    """Shows newly saved items in the tray's My Library straight away."""
    try:
        from PySide6.QtWidgets import QApplication
        for w in QApplication.allWidgets():
            if type(w).__name__ == 'UserLibraryWidget' and hasattr(w, 'refresh'):
                w.refresh()
    except Exception:
        pass


def _find_viewport():
    from PySide6.QtWidgets import QApplication
    for w in QApplication.allWidgets():
        if hasattr(w, 'scene') and hasattr(w, 'history') and hasattr(w, 'notify_scene_changed'):
            return w
    return None


def run(viewport=None):
    viewport = viewport or _find_viewport()
    if viewport is None:
        print("%s: could not find the viewport." % PLUGIN_NAME)
        return
    LatticeTool().on_activate(viewport)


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


# Other plugins look for this one as "ed3d_lattice". IngeTrazo loads a plugin installed from its
# Extensions window under its catalogue name instead, so it's also put under that name here.
try:
    import sys as _ed3d_sys
    if __name__ != "ed3d_lattice" and _ed3d_sys.modules.get(__name__) is not None:
        _ed3d_sys.modules.setdefault("ed3d_lattice", _ed3d_sys.modules[__name__])
except Exception:
    pass
