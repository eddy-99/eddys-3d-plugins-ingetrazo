# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Ladders & Stairs for IngeTrazo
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
3D Ladders & Stairs - anything you climb, ready to print, for model railways, dioramas and doll's houses.

  Ladders        Pole, aluminium, extension, step, orchard, library and roof ladders.
  Fixed ladders  On a wall or tank, with safety hoops, curving over on to a roof, up and over a wall, up to a
                 platform, step irons, a walkway or a stair round a tank.
  Engines        Loco cab steps, wagon ladders, carriage steps, wheeled steps, cleaning platforms.
  Stairs         Steel, timber, concrete, stone and brick: straight, turning or doubling back, spiral, ship's
                 ladders, paddle stairs, an escalator.
  Outside        Fire escapes, outside staircases, entrance steps, sleeper steps up a bank, ramps.
  Over the tracks  Footbridges in lattice, plate, concrete, timber and modern steel, and step-overs.
  Scaffolding    Along a wall, round the building you select, old wooden poles, towers, trestles, boards and tubes.
  Walkways       On legs or on a wall, and handrails that follow a line you draw.

Pick from the picture catalogue on the left, type its sizes and Build it up puts it in the model. Everything is
built full size (real mm) - Scale Studio takes it down to your scale. Ctrl+Shift+L.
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

PLUGIN_NAME = "3D Ladders & Stairs"
VERSION = "2.4"           # 2.4: Save to my components asks for a name, so you can keep as many sizes as you like; the paper template for a stair round a tank has a sheet showing how to put it together; 2.3: a stair that winds up the outside of a round tank, with a paper template to wrap round the tank and show you where it goes; 2.2: Z scale (1:220) added to the scale lists; 2.1: Thicken to print: you say how many lines wide and how many layers high thin parts are; 2.0: every flat piece has everything that lies along it right down on the bed, so nothing prints in mid-air (footbridge sides, supports, scaffold ladders and more); 1.9: Lay out the pieces picks them in your model, so 3D Scale Studio gets them straight away; the button that matches the Preview is green; Build it up carries its flat pieces with it, so 3D Scale Studio (1.52 on) lays them out for you; 1.7: everything can be laid out in flat pieces - escalators, turning stairs, spirals, fire escapes, cages, tank walkways, towers and all; hoops and spiral rails open out flat, with a former to bend them on; 1.6: Start here asks filament or resin, and real or scale sizes, first; Build it up or Lay out the pieces; click a line for a handrail to follow and it says when it's got it; 1.5: "Type sizes in" - real-world mm or model mm at your scale, on the Sizes and Scaffolding pages; 1.4: Thicken to print says one line or two lines wide, and starts at one. 1.3: Thicken to print is on the Sizes and Scaffolding pages: pick your scale and how thick (it was hidden in the presets). 1.2: a Scaffolding page (how many lifts, which have boards), scaffolding that fits round the building or bridge you select, and flat pieces to print and glue - scaffolding, stairs, wheeled steps, step-overs and walkways; 1.1: the preview draws much quicker - long thin things (Rack of scaffold tubes most of all) took many seconds in a big window and looked as if IngeTrazo had hung; 1.0: first version - ladders, stairs, footbridges, scaffolding, walkways and handrails
SCALE = 0.001             # IngeTrazo stores metres; everything is worked out in real-world mm
PRESET_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Ladders and Stairs")
UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_ladders_stairs.json")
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

# The paint for each kind of face: key -> (material name, colour). Some are set from the Colours page.
PAINT = {
    'steel': ("Steelwork", (128, 132, 138)),
    'rail': ("Handrails", (128, 132, 138)),
    'tread': ("Treads", (150, 153, 157)),
    'timber': ("Timber", (165, 125, 80)),
    'alu': ("Aluminium", (196, 200, 204)),
    'ladder': ("Scaffold ladders", (205, 170, 105)),
    'board': ("Scaffold boards", (214, 180, 120)),
    'tube': ("Scaffold tube", (168, 172, 176)),
    'fitting': ("Fittings", (120, 122, 126)),
    'rope': ("Rope", (190, 165, 120)),
    'barrel': ("Barrels", (120, 85, 55)),
    'concrete': ("Concrete", (184, 181, 172)),
    'stone': ("Stone", (200, 190, 165)),
    'brick': ("Brick", (165, 80, 60)),
    'nosing': ("Step edges", (235, 200, 60)),
    'yellow': ("Safety yellow", (235, 190, 40)),
    'rubber': ("Rubber", (92, 92, 95)),
    'glass': ("Glass", (170, 210, 225)),
    'brass': ("Brass", (200, 165, 70)),
    'tank': ("Tank", (150, 155, 160)),
    'sleeper': ("Sleepers", (105, 80, 60)),
    'ballast': ("Ballast", (160, 155, 148)),
}
STEELS = [("Mid grey (shows the detail)", 'grey', (128, 132, 138)), ("Black", 'black', (45, 45, 48)), ("Dark green", 'green', (35, 80, 55)),
          ("Maroon", 'maroon', (110, 35, 40)), ("Cream", 'cream', (228, 216, 180)), ("Brown", 'brown', (95, 65, 45)), ("Light stone", 'stone', (205, 190, 150)),
          ("Silver", 'silver', (188, 192, 196)), ("Red oxide", 'oxide', (150, 65, 50)), ("Blue", 'blue', (50, 85, 140))]
RAILS_ = [("Same as the steelwork", 'same', None), ("Safety yellow", 'yellow', (235, 190, 40)), ("White", 'white', (240, 240, 236))] + STEELS[1:]
TIMBERS = [("New pine", 'pine', (205, 165, 105)), ("Brown", 'brown', (165, 125, 80)), ("Creosoted", 'creosote', (95, 68, 48)), ("Weathered grey", 'grey', (160, 152, 140)),
           ("Painted cream", 'cream', (228, 216, 180)), ("Painted green", 'green', (60, 100, 70)), ("Painted white", 'white', (240, 240, 236)), ("Oak", 'oak', (150, 110, 65))]
STONES = [("Sandstone", 'sand', (200, 190, 165)), ("Granite", 'granite', (165, 165, 168)), ("Slate", 'slate', (105, 112, 122)), ("Portland (pale)", 'portland', (224, 220, 208))]
BRICKS_ = [("Red", 'red', (165, 80, 60)), ("Yellow stock", 'stock', (195, 165, 105)), ("Blue engineering", 'blue', (85, 88, 105)), ("Brown", 'brown', (125, 80, 60))]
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
        self.paint = paint
        self.tag = None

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
        for pts, _ in self.faces:
            for j in range(1, len(pts) - 1):
                v += v_dot(pts[0], v_cross(pts[j], pts[j + 1]))
        return v / 6.0

    def fix(self):
        if self.volume() < 0:
            self.faces = [(list(reversed(p)), c) for p, c in self.faces]
        return self

    def mapped(self, fn):
        s = Solid(self.paint)
        s.faces = [([fn(p) for p in pts], c) for pts, c in self.faces]
        if self.tag is not None:
            s.tag = self.tag.mapped(fn)
        return s.fix()

    def painted(self, paint):
        self.paint = paint
        self.faces = [(p, paint) for p, _c in self.faces]
        return self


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
# Building blocks: flat bars, sheets that follow a slope, handrails and flights of steps
# ---------------------------------------------------------------------------
NOTES = []               # what the last item built came to (steps, rise...), shown under the Preview


def note_(t):
    NOTES.append(t)


def tube(a, b, r, paint='steel', n=None):
    """A round bar or tube from a to b."""
    return cyl(a, b, r, n=n or max(8, nr() // 2), paint=paint, up0=perp_up(v_norm(v_sub(b, a))))


def tube_path(pts, r, paint='steel', bend=None, n=None):
    """A tube along points, its corners bent. Points on top of each other or in line are tidied away first."""
    r = max(r, THICK[0])
    out = []
    for p in pts:
        if out and v_len(v_sub(p, out[-1])) < 1.0:
            continue
        if len(out) >= 2 and v_len(v_cross(v_norm(v_sub(out[-1], out[-2])), v_norm(v_sub(p, out[-1])))) < 1e-4:
            out.pop()
        out.append(tuple(p))
    if len(out) < 2:
        return None
    if len(out) == 2:
        return tube(out[0], out[1], r, paint, n)
    shortest = min(v_len(v_sub(b, a)) for a, b in zip(out, out[1:]))
    br = min(bend if bend is not None else 3.0 * r, shortest * 0.45)
    pts2 = [out[0]]
    for a, b, c in zip(out, out[1:], out[2:]):
        d0, d1 = v_norm(v_sub(b, a)), v_norm(v_sub(c, b))
        p0, p1 = v_sub(b, v_mul(d0, br)), v_add(b, v_mul(d1, br))
        turn = math.acos(max(-1.0, min(1.0, v_dot(d0, d1))))
        k = max(2, int(math.ceil(turn / math.radians(22.5))))
        pts2 += [v_add(v_add(v_mul(p0, (1 - t) ** 2), v_mul(b, 2 * t * (1 - t))), v_mul(p1, t * t)) for t in [i / k for i in range(k + 1)]]
    pts2.append(out[-1])
    return sweep(pts2, [r] * len(pts2), n=n or max(8, nr() // 2), paint=paint, up0=perp_up(v_norm(v_sub(pts2[1], pts2[0]))))


def ball(c, r, paint='steel'):
    r = max(r, THICK[0])
    k = 6
    n = max(8, nr() // 2)
    st = [(-r * math.cos(math.pi * i / k), max(r * math.sin(math.pi * i / k), 0.0 if i in (0, k) else r * 0.05)) for i in range(k + 1)]
    return revolve(st, axis_from=c, axis=Z, n=n, paint=paint)


def flat_path(pts, wdir, w, t, paint='steel', closed=False):
    """A flat bar bent along pts: w wide along wdir (square to the plane it's bent in), t thick."""
    w, t = max(w, 2 * THICK[0]), max(t, WALL[0], 0.1)
    N = len(pts)
    rings = []
    for i, p in enumerate(pts):
        a = pts[i - 1] if (i > 0 or closed) else None
        b = pts[(i + 1) % N] if (i < N - 1 or closed) else None
        d0 = v_norm(v_sub(p, a)) if a is not None else None
        d1 = v_norm(v_sub(b, p)) if b is not None else None
        d0, d1 = d0 or d1, d1 or d0
        tg = v_norm(v_add(d0, d1))
        nn = v_norm(v_cross(wdir, tg))
        k = 1.0 / max(0.3, v_dot(nn, v_norm(v_cross(wdir, d0))))
        rings.append([v_add(p, v_add(v_mul(wdir, sw * w / 2.0), v_mul(nn, st * t / 2.0 * k))) for sw, st in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    so = Solid(paint)
    for i in range(N if closed else N - 1):
        A, B = rings[i], rings[(i + 1) % N]
        for j in range(4):
            so.add([A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j]])
    if not closed:
        so.add(list(reversed(rings[0])))
        so.add(rings[-1])
    return so.fix()


def hexa(p, paint):
    """A solid from eight corners: four round the bottom, then the four over them."""
    so = Solid(paint)
    so.add([p[3], p[2], p[1], p[0]])
    so.add(p[4:8])
    for i in range(4):
        j = (i + 1) % 4
        so.add([p[i], p[j], p[4 + j], p[4 + i]])
    return so.fix()


def sheet(a, b, lo, hi, t, paint='steel', side=0.0, lo2=None, hi2=None):
    """An upright sheet from a to b, its bottom lo and its top hi above them (so it follows a slope), t thick. side: moved
    over to the left. lo2, hi2: different at b."""
    t = max(t, WALL[0])
    lo2, hi2 = lo if lo2 is None else lo2, hi if hi2 is None else hi2
    d = v_norm((b[0] - a[0], b[1] - a[1], 0.0))
    s = v_cross(Z, d)
    P = lambda p, o, z: (p[0] + s[0] * o, p[1] + s[1] * o, p[2] + z)
    o0, o1 = side - t / 2.0, side + t / 2.0
    return hexa([P(a, o0, lo), P(b, o0, lo2), P(b, o1, lo2), P(a, o1, lo), P(a, o0, hi), P(b, o0, hi2), P(b, o1, hi2), P(a, o1, hi)], paint)


def lattice(a, b, lo, hi, pitch, w, t, paint='steel'):
    """Crossed flat bars filling the space over a line, following its slope."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(1, int(round(L / pitch)))
    out = []
    at = lambda s: v_lerp(a, b, s / n)
    k = (w / 2.0) * 1.3
    for i in range(n):
        out.append(sheet(at(i), at(i + 1), lo - k, lo + k, t, paint, t * 0.45, hi - k, hi + k))
        out.append(sheet(at(i), at(i + 1), hi - k, hi + k, t, paint, -t * 0.45, lo - k, lo + k))
    return out


def along(path, gap):
    """Points down a path no more than gap apart (level distance), the corners always in: [(point, is it a corner)]."""
    out = [(path[0], True)]
    for a, b in zip(path, path[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(math.ceil(L / gap - 1e-6))) if L > 1.0 else 1
        out += [(v_lerp(a, b, k / n), k == n) for k in range(1, n + 1)]
    return out


RAIL_KINDS = [("Steel tube, one middle rail", 'tube'), ("Steel tube, two middle rails", 'tube2'), ("Ball stanchions", 'ball'),
              ("Upright bars (steel)", 'bars'), ("Iron railings, square bars", 'iron'), ("Timber, middle rail", 'timber'),
              ("Timber, upright spindles", 'spindle'), ("Glass panels", 'glass'), ("None", 'none')]


def rail_(path, kind, h=1000.0, gap=1500.0, drop=120.0, toe=False, paint='rail', skip=()):
    """A handrail along path (points at foot level, where the nosings or the deck's edge are). drop: how far the posts
    go down past that into whatever holds them."""
    pts = []
    for p in path:
        if not pts or v_len(v_sub(p, pts[-1])) > 1.0:
            pts.append(tuple(p))
    if kind == 'none' or len(pts) < 2:
        return []
    up = lambda p, z: (p[0], p[1], p[2] + z)
    segs = [(a, b) for a, b in zip(pts, pts[1:]) if math.hypot(b[0] - a[0], b[1] - a[1]) > 5.0]
    out = []
    posts, last = [], None
    for p, corner in along(pts, gap):
        if any(v_len(v_sub(p, q)) < 0.5 for q in skip):
            continue
        if last is not None and math.hypot(p[0] - last[0], p[1] - last[1]) < 60.0:
            continue                                        # one post where the rail steps up at a landing
        posts.append((p, corner))
        last = p
    wood = kind in ('timber', 'spindle')
    if wood and paint == 'rail':
        paint = 'timber'
    if kind in ('tube', 'tube2', 'bars', 'glass'):
        r = 21.2
        out.append(tube_path([up(p, h) for p in pts], r, paint, 60.0))
        if kind != 'glass':
            for z in ((h * 0.5,) if kind == 'tube' else (h * 0.36, h * 0.68) if kind == 'tube2' else (110.0,)):
                out.append(tube_path([up(p, z) for p in pts], r * 0.8, paint, 60.0))
        for p, _c in posts:
            out.append(tube(up(p, -drop), up(p, h), r, paint))
        if kind == 'bars':
            for a, b in segs:
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                n = max(1, int(round(L / 115.0)))
                out += [tube(up(v_lerp(a, b, k / n), 108.0), up(v_lerp(a, b, k / n), h - 2.0), 7.0, paint, 6) for k in range(1, n)]
        if kind == 'glass':
            for (p, _c), (q, _d) in zip(posts, posts[1:]):
                if math.hypot(p[0] - q[0], p[1] - q[1]) > 200.0:
                    out.append(sheet(p, q, 80.0, h - 15.0, 12.0, 'glass'))
    elif kind == 'ball':
        for z in (h, h * 0.5):
            for a, b in zip(pts, pts[1:]):
                out.append(tube(up(a, z), up(b, z), 17.0, paint))
        for p, _c in posts:
            out.append(tube(up(p, -drop), up(p, h), 19.0, paint))
            out += [ball(up(p, z), 36.0, paint) for z in (h, h * 0.5)]
            out.append(revolve([(-drop, 30.0), (8.0, 45.0), (25.0, 45.0), (60.0, 26.0), (62.0, 15.0)], axis_from=p, axis=Z, n=max(8, nr() // 2), paint=paint))
    elif kind == 'iron':
        for a, b in segs:
            out.append(sheet(a, b, h - 14.0, h, 48.0, paint))
            out.append(sheet(a, b, 90.0, 104.0, 34.0, paint))
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, int(round(L / 118.0)))
            for k in range(1, n):
                out.append(sq(up(v_lerp(a, b, k / n), 92.0), up(v_lerp(a, b, k / n), h - 4.0), 15.0, 15.0, paint))
        for p, c in posts:
            out.append(sq(up(p, -drop), up(p, h + (60.0 if c else 0.0) - 2.0), 36.0 if c else 26.0, None, paint))
            if c:
                out.append(ball(up(p, h + 85.0), 34.0, paint))
    elif wood:
        for a, b in segs:
            out.append(sheet(a, b, h - 45.0, h, 72.0, paint))
            if kind == 'timber':
                out.append(sheet(a, b, h * 0.47, h * 0.47 + 90.0, 36.0, paint))
            else:
                out.append(sheet(a, b, 75.0, 120.0, 60.0, paint))
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                n = max(1, int(round(L / 130.0)))
                for k in range(1, n):
                    out.append(sq(up(v_lerp(a, b, k / n), 80.0), up(v_lerp(a, b, k / n), h - 6.0), 34.0, 34.0, paint))
        for p, c in posts:
            hh = h + (70.0 if c else -4.0)
            out.append(sq(up(p, -drop), up(p, hh), 92.0 if c else 70.0, None, paint))
            if c:
                out.append(sq(up(p, hh - 1.0), up(p, hh + 22.0), 112.0, None, paint))
    if toe:
        for a, b in segs:
            if abs(b[2] - a[2]) < 5.0:
                out.append(sheet(a, b, -4.0, 145.0, 6.0, paint))
    return [q for q in out if q is not None]


# ---------------------------------------------------------------------------
# 1.7: everything in flat pieces. While the pieces are being made (KIT), each part says which piece it belongs to and which
# way that piece lies on the bed, and rails, flights and decks come out as separate panels
# ---------------------------------------------------------------------------
KIT = [False]
SPLIT = [False]                                                     # rails part at the foot and head of each flight (turning stairs)
_UID = [0]


class Tag(object):
    __slots__ = ('name', 'key', 'n', 'gap', 'mode', 'pts')

    def __init__(self, name, key, n, gap, mode, pts=()):
        self.name, self.key, self.n, self.gap, self.mode, self.pts = name, key, n, gap, mode, tuple(pts)

    def mapped(self, fn):
        n = None
        if self.n is not None:
            n = v_norm(v_sub(fn(self.n), fn((0.0, 0.0, 0.0))))
        return Tag(self.name, self.key, n, self.gap, self.mode, [fn(p) for p in self.pts])


def PCE(name, sols, n=None, gap=60.0, key=None, mode=None, pts=()):
    """Marks solids as one piece. n: the way up from the bed when it's printed (None: work it out). gap: anything starting this
    near the bed is let down on to it."""
    if not KIT[0]:
        return sols
    if key is None:
        _UID[0] += 1
        key = _UID[0]
    one = isinstance(sols, Solid)
    for so in [sols] if one else sols:
        if so is not None:
            so.tag = Tag(name, key, n, gap, mode or ('flat' if n is not None else 'free'), pts)
    return sols


def _floor_z(so):
    out = Solid(so.paint)
    for f, c in so.faces:
        q = []
        for p in f:
            p = (p[0], p[1], max(0.0, p[2]))
            if not q or v_len(v_sub(p, q[-1])) > 1e-6:
                q.append(p)
        while len(q) > 1 and v_len(v_sub(q[0], q[-1])) < 1e-6:
            q.pop()
        if len(q) >= 3 and v_len(_newell(q)) > 1e-6:
            out.add(q, c)
    return out


def panel(sols, n, gap=60.0):
    """A piece laid on the bed, n pointing up from it. Whatever starts within gap of the bed comes down on to it, and round
    bars get a flat along the bottom."""
    n = v_norm(n)
    e1 = perp_up(n, X if abs(n[0]) < 0.9 else Y)
    e2 = v_cross(n, e1)
    got = [so.mapped(lambda p: (v_dot(p, e1), v_dot(p, e2), v_dot(p, n))) for so in sols]
    lows = [_span_of(so, 2) for so in got]
    base = min(a for a, _b in lows)
    out = []
    for so, (a, b) in zip(got, lows):
        d = a - base
        down = a if d <= gap else base
        so = moved([so], (0.0, 0.0, -down))[0]
        if d <= gap:
            flat = any(all(abs(p[2]) < 0.5 for p in f) for f, _c in so.faces)
            if not flat:
                so = _floor_z(moved([so], (0.0, 0.0, -min(0.14 * (b - a), 12.0)))[0])
        if so.faces:
            out.append(so)
    return out


def _mostly(so):
    """How high up the underside of a bar is for most of its length."""
    P = [p for f, _c in so.faces for p in f]
    c = [sum(p[i] for p in P) / len(P) for i in (0, 1)]
    far = max(P, key=lambda p: (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2)
    d = math.hypot(far[0] - c[0], far[1] - c[1]) or 1.0
    ux, uy = (far[0] - c[0]) / d, (far[1] - c[1]) / d
    low = {}
    for p in P:
        t = round((p[0] * ux + p[1] * uy) / 3.0)
        low[t] = min(low.get(t, 1e9), p[2])
    ks = sorted(low)
    run = sorted((max(low[a], low[b]), b - a) for a, b in zip(ks, ks[1:]))
    if not run:
        return min(p[2] for p in P)
    half, got = sum(w for _z, w in run) * 0.5, 0.0
    for z, w in run:
        got += w
        if got >= half:
            return z
    return run[-1][0]


def settle(sols, gap=170.0):
    """2.0: a piece lying on the bed: whatever lies along it a little way up is made deep enough to reach the bed, so none of
    it prints in mid-air. Its top stays where it was. If it's better the other way up, it's turned over first."""
    def look(ss):
        z = [_span_of(so, 2) for so in ss]
        lies = [b - a <= 0.6 * max(_span_of(so, k)[1] - _span_of(so, k)[0] for k in (0, 1)) for so, (a, b) in zip(ss, z)]
        return z, lies, sum(abs(so.volume()) for so, (a, _b), li in zip(ss, z, lies) if li and a > 0.5)
    if not sols:
        return sols
    base = min(_span_of(so, 2)[0] for so in sols)
    sols = moved(sols, (0.0, 0.0, -base))
    z, lies, up = look(sols)
    top = max(b for _a, b in z)
    if up > 0.0 and all(lies) and top < 420.0:
        over = [so.mapped(lambda p: (p[0], -p[1], top - p[2])) for so in sols]
        z2, lies2, up2 = look(over)
        if up2 < 0.4 * up:
            sols, z, lies = over, z2, lies2
    out = []
    for so, (a, b), li in zip(sols, z, lies):
        if not li or a > gap or b - a < 1e-3:
            out.append(so)
            continue
        low = [p for f, _c in so.faces for p in f if p[2] < a + 0.5]
        flat = any(all(p[2] < a + 0.5 for p in f) for f, _c in so.faces)
        m = _mostly(so)                                     # a turned bar with knobs on: let the bar down, not just the knobs
        if 2.0 < m - a < 0.4 * (b - a) and len(so.faces) > 12:
            a, flat = m, False
        if a <= 0.5 and flat:
            out.append(so)
            continue
        to = 0.0 if flat else -min(0.14 * b, 12.0)          # a round one gets a flat along the bottom
        k = (b - to) / (b - a)
        so = so.mapped(lambda p: (p[0], p[1], b - (b - p[2]) * k))
        out.append(so if flat else _floor_z(so))
    return to_height([so for so in out if so.faces])


def to_height(sols):
    """2.1: a flat piece as high as you asked for. Its thin parts are as high as they're wide until now, so everything lying
    in it goes up or down together, which keeps what stands proud standing proud."""
    w = max(2.0 * THICK[0], WALL[0])
    H = HIGH[0]
    if H <= 0.0 or w <= 0.0 or not sols:
        return sols
    span = [_span_of(so, 2) for so in sols]
    flat = [b <= 2.6 * w and b - a <= 0.6 * max(_span_of(so, k)[1] - _span_of(so, k)[0] for k in (0, 1)) for so, (a, b) in zip(sols, span)]
    thin = [b - a for (a, b), f in zip(span, flat) if f]
    if not thin:
        return sols
    k = max(1.0, H / min(thin)) if H >= w else H / w
    out = []
    for so, (a, b), f in zip(sols, span, flat):
        if f:
            q = max(k, H / b) if a < 0.5 and b > 1e-3 else k    # on the bed and still too low: up to the height
            out.append(so if abs(q - 1.0) < 1e-3 else so.mapped(lambda p: (p[0], p[1], p[2] * q)))
        elif a <= 1.5 * w and a > 0.5 and k < 1.0:          # what stands on it still reaches down to it
            out.append(so.mapped(lambda p: (p[0], p[1], 0.0 if p[2] < a + 0.5 else p[2])))
        else:
            out.append(so)
    return out


def _frame_of(pts):
    o = pts[0]
    ax = [v_norm(v_sub(p, o)) for p in pts[1:4]]
    return (lambda p: tuple(v_dot(v_sub(p, o), a) for a in ax)), v_dot(v_cross(ax[0], ax[1]), ax[2]) < 0


def sides_down(groups):
    """The pieces flat_sides makes, each laid on its own flat side."""
    out = []
    for nm, ss in groups:
        if 'other side' in nm:
            ss = square_up(panel(ss, (0.0, -1.0, 0.0), 2.0))
        elif 'side with the steps' in nm or 'one side' in nm:
            ss = square_up(panel(ss, Y, 2.0))
        else:
            ss = laid_flat(ss)
        out.append((nm, ss))
    return out


def kit_pieces(sols):
    """[(name, solids lying on the bed)] for everything that's been marked."""
    sols = [so for so in sols if so is not None and so.faces]
    by, order = {}, []
    for so in sols:
        t = so.tag
        k = t.key if t is not None else 'rest'
        if k not in by:
            by[k] = []
            order.append(k)
        by[k].append(so)
    taken, out = set(), []
    rails = [k for k in order if by[k][0].tag is not None and by[k][0].tag.mode == 'slope']
    for k in order:
        t = by[k][0].tag
        if t is None or t.mode != 'flight':
            continue
        loc, flip = _frame_of(t.pts)
        L, W = v_len(v_sub(t.pts[4], t.pts[0])), v_len(v_sub(t.pts[5], t.pts[0]))
        mine = list(by[k])
        for q in rails:
            if q in taken:
                continue
            e = [loc(p) for p in by[q][0].tag.pts]
            rise = v_len(v_sub(t.pts[6], t.pts[0]))
            if all(-450.0 < p[0] < L + 450.0 and abs(abs(p[1]) - W / 2.0) < 160.0 and abs(p[2] - 170.0 - (rise - 170.0) * p[0] / max(1.0, L)) < 420.0 for p in e):
                mine += by[q]
                taken.add(q)
        got = flat_sides("Stairs", [so.mapped(loc) for so in mine])
        for nm, ss in sides_down(got):
            if flip:
                ss = [so.mapped(lambda p: (p[0], -p[1], p[2])) for so in ss]
            out.append((k, nm.replace("Stairs - ", "Stair ").replace(" (separate)", ""), ss))
    for k in order:
        t = by[k][0].tag
        if k in taken or (t is not None and t.mode == 'flight'):
            continue
        if t is None or t.mode == 'free':
            out.append((k, t.name if t else "Rest", laid_flat(by[k])))
        elif t.mode in ('stand', 'done'):
            out.append((k, t.name, by[k]))
        else:
            out.append((k, t.name, panel(by[k], t.n, t.gap)))
    pos = {k: i for i, k in enumerate(order)}
    out.sort(key=lambda q: pos[q[0]])
    count, seen, named = {}, {}, []
    for _k, nm, _s in out:
        count[nm] = count.get(nm, 0) + 1
    for _k, nm, ss in out:
        seen[nm] = seen.get(nm, 0) + 1
        named.append(("%s%s (separate)" % (nm, " %d" % seen[nm] if count[nm] > 1 else ""), square_up(ss)))
    return named


def rail(path, kind, h=1000.0, gap=1500.0, drop=120.0, toe=False, paint='rail', skip=()):
    if not KIT[0] or kind == 'none':
        return rail_(path, kind, h, gap, drop, toe, paint, skip)
    pts = []
    for p in path:
        if not pts or v_len(v_sub(p, pts[-1])) > 1.0:
            pts.append(tuple(p))
    segs = [(a, b) for a, b in zip(pts, pts[1:]) if math.hypot(b[0] - a[0], b[1] - a[1]) > 5.0]
    runs = []
    for a, b in segs:
        d = v_norm((b[0] - a[0], b[1] - a[1], 0.0))
        sl = abs(b[2] - a[2]) > 0.08 * math.hypot(b[0] - a[0], b[1] - a[1])
        if runs and v_dot(d, runs[-1][0]) > 0.999 and (not SPLIT[0] or sl == runs[-1][1]):
            runs[-1][2] += [a, b]
        else:
            runs.append([d, sl, [a, b]])
    out = []
    for i, (d, sl, P) in enumerate(runs):
        P = list(P)
        if not (sl and SPLIT[0]):                           # a gap at the corner, so two panels don't want the same place
            c = 50.0 if kind not in ('timber', 'spindle') else 100.0
            if i > 0 and v_len(v_sub(P[1], P[0])) > 3 * c:
                P[0] = v_add(P[0], v_mul(v_norm(v_sub(P[1], P[0])), c))
            if i < len(runs) - 1 and runs[i + 1][1] and SPLIT[0] and v_len(v_sub(P[-1], P[-2])) > 3 * c:
                P[-1] = v_sub(P[-1], v_mul(v_norm(v_sub(P[-1], P[-2])), c))
        if sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:])) < 90.0:
            continue
        ss = rail_(P, kind, h, gap, drop, toe, paint, skip)
        out += PCE("Rail", ss, n=(-d[1], d[0], 0.0), gap=45.0, mode='slope' if sl and SPLIT[0] else None, pts=(P[0], P[-1]))
        if sl and SPLIT[0]:                                 # if there's no flight for it, it's just a panel
            pass
    return out


def bent_rail(path, kind, h, gap, drop=0.0, toe=False, feet=False):
    """A rail along a line, straightened out: one flat length for each run with no sharp corner in it, to bend to the line."""
    cuts, now = [], [path[0]]
    for i in range(1, len(path)):
        now.append(path[i])
        if i < len(path) - 1:
            a, b = v_sub(path[i], path[i - 1]), v_sub(path[i + 1], path[i])
            a, b = v_norm((a[0], a[1], 0.0)), v_norm((b[0], b[1], 0.0))
            if v_dot(a, b) < math.cos(math.radians(35.0)):
                cuts.append(now)
                now = [path[i]]
    cuts.append(now)
    out, bent = [], False
    for j, P in enumerate(cuts):
        x, Q = 0.0, [(0.0, 0.0, P[0][2])]
        for a, b in zip(P, P[1:]):
            x += math.hypot(b[0] - a[0], b[1] - a[1])
            Q.append((x, 0.0, b[2]))
        bent = bent or len(P) > 2
        ss = rail_(Q, kind, h, gap, drop, toe)
        if feet:
            seen = []
            for p, _c in along(Q, gap):
                if all(abs(p[0] - q) > 60.0 for q in seen):
                    seen.append(p[0])
                    ss.append(box(p[0] - 65.0, p[0] + 65.0, -65.0, 65.0, p[2], p[2] + 14.0, 'timber' if kind in ('timber', 'spindle') else 'rail'))
        out += PCE("Rail", ss, n=Y, gap=70.0)
    if bent:
        note_("bend the rail to your line")
    return out


def flat_cage(arcs, straps, zs, z0, z1, x_, name="Hoops"):
    """A ladder's hoops opened out flat: the hoops across and the straps up. arcs: [points of each hoop]. straps: [(x, y)]."""
    t = max(8.0, WALL[0], 2 * THICK[0])
    w = max(50.0, 2 * THICK[0])
    ws = max(40.0, 2 * THICK[0])
    out = []

    def along_(arc, p):
        best, s = (1e18, 0.0), 0.0
        for a, b in zip(arc, arc[1:]):
            d = v_sub(b, a)
            L = v_len(d)
            f = max(0.0, min(1.0, v_dot((p[0] - a[0], p[1] - a[1], 0.0), (d[0], d[1], 0.0)) / max(1e-9, L * L)))
            q = v_lerp(a, b, f)
            e = math.hypot(q[0] - p[0], q[1] - p[1])
            if e < best[0]:
                best = (e, s + f * L)
            s += L
        return best[1], s
    base = arcs[0]
    half = along_(base, base[0])[1] / 2.0
    for arc, z in zip(arcs, zs):
        L = along_(arc, arc[0])[1]
        out.append(box(-L / 2.0, L / 2.0, z - w / 2, z + w / 2, 0.0, t, 'steel'))
    for p in straps:
        s = along_(base, p)[0] - half
        out.append(box(s - ws / 2, s + ws / 2, z0, z1, 0.0, t, 'steel'))
    note_("the hoops are flat: bend them round")
    PCE(name, out, mode='done')
    return out


def cage_former(arc, z0, z1):
    """A block to bend the hoops on, to go inside them."""
    t = max(8.0, WALL[0], 2 * THICK[0])
    P = [(p[0], p[1]) for p in arc]
    c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))
    Q = []
    for p in P:
        d = math.hypot(p[0] - c[0], p[1] - c[1]) or 1.0
        Q.append((p[0] - (p[0] - c[0]) / d * t, p[1] - (p[1] - c[1]) / d * t))
    return PCE("Former for the hoops", [slab(Q, 0.0, max(300.0, min(z1 - z0, 2400.0)), 'steel')], mode='stand')


def clip_z(poly, lo=None, hi=None):
    """A flat outline [(x, z)] cut off below lo and above hi."""
    for lim, keep in ((lo, 1.0), (hi, -1.0)):
        if lim is None:
            continue
        out = []
        for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
            a, b = (z0 - lim) * keep, (z1 - lim) * keep
            if a >= 0:
                out.append((x0, z0))
            if (a > 1e-9 and b < -1e-9) or (a < -1e-9 and b > 1e-9):
                t = a / (a - b)
                out.append((x0 + (x1 - x0) * t, lim))
        poly = out
        if len(poly) < 3:
            return []
    return poly


def xz(poly, y0, y1, paint):
    return extrude(poly, y0, y1, axes='xzy', paint=paint) if len(poly) >= 3 else None


STYLES = [("Steel, open treads", 'steel'), ("Timber, open treads", 'openwood'), ("Timber, closed (risers)", 'wood'),
          ("Concrete", 'concrete'), ("Stone, solid to the ground", 'stone'), ("Brick with stone treads", 'brick')]
TREADS = [("Plate", 'plate'), ("Open grating", 'grating'), ("Planks", 'plank')]


def tread(style, kind, x0, g, z, W, inset):
    """One tread, its front edge at x0 and its top at z."""
    y0, y1 = -W / 2.0 + inset, W / 2.0 - inset
    if style == 'steel':
        if kind == 'grating':
            out = [box(x0 - 18.0, x0 - 10.0, y0, y1, z - 40.0, z, 'tread'), box(x0 + g, x0 + g + 8.0, y0, y1, z - 40.0, z, 'tread')]
            n = max(3, int(round(g / 42.0)))
            out += [box(x0 - 10.0 + (g + 10.0) * k / n - 3.0, x0 - 10.0 + (g + 10.0) * k / n + 3.0, y0, y1, z - 30.0, z - 1.0, 'tread') for k in range(1, n)]
            m = max(1, int(round((y1 - y0) / 300.0)))
            out += [box(x0 - 14.0, x0 + g + 4.0, y0 + (y1 - y0) * k / m - 4.0, y0 + (y1 - y0) * k / m + 4.0, z - 20.0, z - 3.0, 'tread') for k in range(1, m)]
            return out
        t = max(6.0, WALL[0])
        if kind == 'plank':
            return [box(x0 - 20.0, x0 + g / 2.0 - 8.0, y0, y1, z - 40.0, z, 'timber'), box(x0 + g / 2.0 + 2.0, x0 + g + 5.0, y0, y1, z - 40.0, z, 'timber'),
                    box(x0, x0 + g - 5.0, y0, y0 + 40.0, z - 46.0, z - 38.0, 'steel'), box(x0, x0 + g - 5.0, y1 - 40.0, y1, z - 46.0, z - 38.0, 'steel')]
        return [box(x0 - 18.0, x0 + g + 5.0, y0, y1, z - t, z, 'tread'), box(x0 - 18.0, x0 - 18.0 + t, y0, y1, z - 45.0, z - 1.0, 'tread'),
                box(x0 + g + 5.0 - t, x0 + g + 5.0, y0, y1, z - 45.0, z - 1.0, 'tread')]
    t = max(38.0, WALL[0])
    return [box(x0 - 25.0, x0 + g + (12.0 if style == 'wood' else 0.0), y0, y1, z - t, z, 'timber')]


def flight(n, r, g, W, style='steel', kind='plate', base=0.0, top=None):
    """n steps of r up and g along, W wide over all, from x = 0 at z = 0 up to the landing it meets at x = (n - 1) g.
    base: how far below its foot the ground is (stone and brick go right down to it)."""
    X1, H = (n - 1) * g, n * r
    out = []
    pitch = lambda x: r + x * r / g
    foot = -4.0 if base > 0.0 else 0.0                      # let into the landing it stands on
    if style in ('stone', 'brick'):
        for k in range(1, n):
            x0, x1 = (k - 1) * g, X1 + 2.0
            zt = k * r
            cap = min(r * 0.6, 75.0) if style == 'brick' else 0.0
            zb = -base if k == 1 else (k - 1) * r - 3.0
            if style == 'brick':
                out.append(box(x0, x1 if k == n - 1 else x0 + g + 1.0, -W / 2, W / 2, -base, zt - cap + 2.0, 'brick'))
                out.append(box(x0 - 25.0, x0 + g + 30.0, -W / 2 - 20.0, W / 2 + 20.0, zt - cap, zt, 'stone'))
            else:
                out.append(box(x0, x1, -W / 2, W / 2, zb, zt, 'stone'))
                out.append(box(x0 - 22.0, x0 + 40.0, -W / 2 + 0.5, W / 2 - 0.5, zt - 45.0, zt - 1.0, 'stone'))
        return PCE("Steps", [q for q in out if q], n=Y, gap=30.0, key=None if SPLIT[0] else 'body')
    if style == 'concrete':
        w_ = 150.0 * math.hypot(r, g) / g                   # the slab under the steps, 150 thick
        poly = clip_z([(0.0, pitch(0.0) - r - w_), (X1 + 1.0, H - r - w_), (X1 + 1.0, H - r + 2.0), (0.0, 2.0)], foot)
        out.append(xz(poly, -W / 2, W / 2, 'concrete'))
        for k in range(1, n):
            x0, x1 = (k - 1) * g, k * g
            out.append(xz([(x0, (k - 1) * r - 2.0), (x1 + 2.0, (k - 1) * r - 2.0 + (0.0 if k == n - 1 else 0.0)), (x1 + 2.0, k * r), (x0, k * r)], -W / 2 + 0.5, W / 2 - 0.5, 'concrete'))
            out.append(box(x0 - 0.5, x0 + 55.0, -W / 2 + 60.0, W / 2 - 60.0, k * r - 20.0, k * r + 3.0, 'nosing'))
        return PCE("Steps", [q for q in out if q], n=Y, gap=30.0, key=None if SPLIT[0] else 'body')
    steel = style == 'steel'
    th = max(10.0 if steel else 42.0, WALL[0])
    u, d = (45.0, 190.0) if steel else (55.0, 235.0)
    d = max(d, r + 40.0)
    xs = -g * 0.45
    XE = X1 + 6.0
    body = clip_z([(xs, pitch(xs) - d), (XE, pitch(XE) - d), (XE, pitch(XE) + u), (xs, pitch(xs) + u)], foot, H - 1.0)
    pt = 'steel' if steel else 'timber'
    for s in (-1, 1):
        y0, y1 = sorted((s * W / 2.0, s * (W / 2.0 - th)))
        out.append(xz(body, y0, y1, pt))
        if steel:                                           # a channel: its flanges turn outwards
            f0, f1 = sorted((s * (W / 2.0 - 1.0), s * (W / 2.0 + 38.0)))
            for a, b in ((u - 11.0, u), (-d, -d + 11.0)):
                out.append(xz(clip_z([(xs, pitch(xs) + a), (XE, pitch(XE) + a), (XE, pitch(XE) + b), (xs, pitch(xs) + b)], foot, H - 1.5), f0, f1, pt))
    for k in range(1, n):
        out += tread(style, kind, (k - 1) * g, g, k * r, W, th - 4.0)
        if style == 'wood':
            out.append(box((k - 1) * g, (k - 1) * g + max(18.0, WALL[0]), -W / 2 + th - 4.0, W / 2 - th + 4.0, (k - 1) * r - 39.0 if k > 1 else 0.0, k * r - 30.0, 'timber'))
    if style == 'wood':
        out.append(box(X1, X1 + max(18.0, WALL[0]), -W / 2 + th - 4.0, W / 2 - th + 4.0, H - r - 39.0, H - 1.0, 'timber'))
    return PCE("Stair", [q for q in out if q], mode='flight', pts=((0.0, 0.0, 0.0), X, Y, Z, (X1, 0.0, 0.0), (0.0, W, 0.0), (0.0, 0.0, H)))


def deck(x0, x1, y0, y1, z, style='steel', kind='plate', legs=True, ground=0.0, edge=(1, 1, 1, 1), brace=True, in_=45.0):
    """A landing: its floor with an edge beam round it, on legs down to the ground (or solid, in stone and brick).
    edge: which sides have a beam (x0, x1, y0, y1)."""
    out = []
    if style in ('stone', 'brick'):
        if style == 'stone':
            return PCE("Landing" if SPLIT[0] else "Steps", [box(x0, x1, y0, y1, ground, z, 'stone')], n=Y, gap=30.0, key=None if SPLIT[0] else 'body')
        return PCE("Landing" if SPLIT[0] else "Steps", [box(x0, x1, y0, y1, ground, z - 73.0, 'brick'), box(x0 - 20.0, x1 + 20.0, y0 - 20.0, y1 + 20.0, z - 75.0, z, 'stone')], n=Y, gap=30.0, key=None if SPLIT[0] else 'body')
    if style == 'concrete':
        out.append(box(x0, x1, y0, y1, z - 230.0, z, 'concrete'))
        PCE("Landing" if SPLIT[0] else "Steps", out, n=Y, gap=30.0, key=None if SPLIT[0] else 'body')
        nb_ = len(out)
        if legs and z - ground > 400.0:
            for y in ((y0 + y1) / 2.0,) if y1 - y0 < 1500.0 else (y0 + 220.0, y1 - 220.0):
                xm = (x0 + x1) / 2.0
                out.append(box(xm - 150.0, xm + 150.0, y - 150.0, y + 150.0, ground, z - 228.0, 'concrete'))
            out.append(box((x0 + x1) / 2.0 - 130.0, (x0 + x1) / 2.0 + 130.0, y0 + 60.0, y1 - 60.0, z - 460.0, z - 227.0, 'concrete'))
        PCE("Support", out[nb_:])
        return out
    steel = style == 'steel'
    pt = 'steel' if steel else 'timber'
    b, h_ = (60.0, 200.0) if steel else (70.0, 225.0)
    if steel and kind == 'grating':
        n = max(2, int(round((x1 - x0) / 45.0)))
        out += [box(x0 + (x1 - x0) * k / n - 3.0, x0 + (x1 - x0) * k / n + 3.0, y0 + 5.0, y1 - 5.0, z - 30.0, z - 1.0, 'tread') for k in range(1, n)]
        m = max(1, int(round((y1 - y0) / 250.0)))
        out += [box(x0 + 5.0, x1 - 5.0, y0 + (y1 - y0) * k / m - 4.0, y0 + (y1 - y0) * k / m + 4.0, z - 22.0, z - 4.0, 'tread') for k in range(1, m)]
    elif steel and kind == 'plate':
        out.append(box(x0 + 4.0, x1 - 4.0, y0 + 4.0, y1 - 4.0, z - max(8.0, WALL[0]), z - 0.5, 'tread'))
    else:                                                   # planks, across the way you walk
        t = max(38.0, WALL[0])
        n = max(1, int(round((x1 - x0) / 150.0)))
        w_ = (x1 - x0) / n
        out += [box(x0 + w_ * k + 3.0, x0 + w_ * (k + 1) - 3.0, y0 + 4.0, y1 - 4.0, z - t, z - 0.5, 'timber') for k in range(n)]
    zt = z if steel else z - 4.0
    for on, q in zip(edge, ((x0, x0 + b, y0, y1), (x1 - b, x1, y0, y1), (x0, x1, y0, y0 + b), (x0, x1, y1 - b, y1))):
        if on:
            out.append(box(q[0], q[1], q[2], q[3], z - h_, zt - 1.5, pt))
    span = x1 - x0
    if span > 1600.0:                                       # joists under a long one
        n = int(span / 900.0)
        out += [box(x0 + span * k / (n + 1) - 25.0, x0 + span * k / (n + 1) + 25.0, y0 + 20.0, y1 - 20.0, z - h_ + 40.0, z - 7.0, pt) for k in range(1, n + 1)]
    PCE("Landing", out, n=(0.0, 0.0, -1.0), gap=14.0)
    if legs and z - ground > h_ + 60.0:
        s = 90.0 if steel else 125.0
        bays = max(1, int(math.ceil(span / 3200.0)))
        xs = [x0 + in_ + (span - 2 * in_) * k / bays for k in range(bays + 1)] if span > 700.0 else [x0 + span / 2.0]
        ys = (y0 + in_, y1 - in_)
        _UID[0] += 1
        u_ = _UID[0]
        long_ = len(xs) > 1                                 # leg frames along it, with crosses between, or one across
        leg = lambda x, y, q: PCE("Legs", q, n=(0.0, 1.0 if y == ys[0] else -1.0, 0.0) if long_ else X, gap=150.0, key=('legs', u_, y if long_ else x))
        for x in xs:
            for y in ys:
                out.append(leg(x, y, box(x - s / 2, x + s / 2, y - s / 2, y + s / 2, ground, z - h_ + 12.0, pt)))
                if steel:
                    out.append(leg(x, y, box(x - 100.0, x + 100.0, y - 100.0, y + 100.0, ground, ground + 14.0, pt)))
            if brace and z - ground > 1500.0:
                a, c = ground + 250.0, z - h_ - 40.0
                w_ = min(ys[1] - ys[0], 1e9)
                st = max(1, int(round((c - a) / max(900.0, w_ * 1.4))))
                for k in range(st):
                    za, zb = a + (c - a) * k / st, a + (c - a) * (k + 1) / st
                    cb = cross_brace((x, ys[0], za), (x, ys[1], zb), pt, 55.0 if steel else 75.0)
                    out += PCE("Cross", cb, n=X, gap=150.0, key=('cross', u_, x)) if long_ else leg(x, ys[0], cb)
        if brace and z - ground > 1500.0:
            for xa, xb in zip(xs, xs[1:]):
                for y in ys:
                    out += leg(xa, y, cross_brace((xa, y, ground + 250.0), (xb, y, z - h_ - 40.0), pt, 55.0 if steel else 75.0))
    if KIT[0] and legs and z - ground > h_ + 60.0 and not (brace and z - ground > 1500.0):
        for za in (ground + 0.18 * (z - h_ - ground), z - h_ - 50.0):
            if long_:
                out += [leg(xs[0], y, box(xs[0], xs[-1], y - 20.0, y + 20.0, za - 35.0, za + 35.0, pt)) for y in ys]
            else:
                out.append(leg(xs[0], ys[0], box(xs[0] - 20.0, xs[0] + 20.0, ys[0], ys[1], za - 35.0, za + 35.0, pt)))
    return out


def cross_brace(a, b, paint, w):
    """An X of flat bars between two uprights: a is the foot of one, b the head of the other."""
    c, d = (a[0], a[1], b[2]), (b[0], b[1], a[2])
    s = v_norm(v_cross(Z, v_norm((b[0] - a[0], b[1] - a[1], 0.0))))
    o = max(5.0, THICK[0] * 0.9)
    return [sq(v_add(p, v_mul(s, k)), v_add(q, v_mul(s, k)), 2 * o + 2.0, w, paint) for p, q, k in ((a, b, o), (c, d, -o))]


def turned_to(sols, at, heading):
    """Solids made along +x from the origin, put at a point and turned to a heading (degrees)."""
    a = math.radians(heading)
    ex = (math.cos(a), math.sin(a), 0.0)
    fn = frame_fn(at, ex, (-ex[1], ex[0], 0.0), Z)
    return [so.mapped(fn) for so in sols]


def pt_to(p, at, heading):
    a = math.radians(heading)
    return (at[0] + math.cos(a) * p[0] - math.sin(a) * p[1], at[1] + math.sin(a) * p[0] + math.cos(a) * p[1], at[2] + p[2])


def steps_for(H, rise):
    n = max(2, int(round(H / max(60.0, rise))))
    return n, H / n


def straight_run(H, W, v, style, kind, most=16, mid=1200.0, ground=True):
    """A straight stair up H, with a landing after every `most` steps. -> (its solids, the pitch line [(x, z)], how long it is)."""
    n, r = steps_for(H, v['rise'])
    g = v['going']
    fl = max(1, int(math.ceil(n / float(most))))
    counts = [n // fl + (1 if k < n % fl else 0) for k in range(fl)]
    out, line, x, z = [], [], 0.0, 0.0
    for k, m in enumerate(counts):
        out += moved(flight(m, r, g, W, style, kind, base=z), (x, 0.0, z))
        line += [(x, z + r) if k == 0 else (x - g, z), (x + (m - 1) * g, z + m * r)]
        x += (m - 1) * g
        z += m * r
        if k < fl - 1:
            out += deck(x, x + mid, -W / 2, W / 2, z, style, kind)
            x += mid
    note_("%d steps, %.0f mm up and %.0f mm along each" % (n, r, g))
    if fl > 1:
        note_("%d flights" % fl)
    return out, line, x


# ---------------------------------------------------------------------------
# Ladders. Made flat (up is +x, the way you face is +z), then stood up at their lean
# ---------------------------------------------------------------------------
def lean_to(sols, lean, foot=(0.0, 0.0, 0.0)):
    if KIT[0]:
        rest = [so for so in sols if so is not None and so.tag is None]
        PCE("Ladder", rest, n=(0.0, 0.0, -1.0), gap=40.0)
    a = math.radians(lean)
    ex = (math.cos(a), 0.0, math.sin(a))
    fn = frame_fn(foot, ex, Y, v_cross(ex, Y))
    return [so.mapped(fn) for so in sols if so is not None]


def rungs_at(L, gap, first=None):
    first = gap if first is None else first
    n = max(1, int((L - first - 60.0) / gap + 1e-6) + 1)
    return [first + gap * k for k in range(n)]


def pole_ladder(v):
    """The builder's and signalman's old wooden ladder: a split pole each side, turned rungs through them."""
    a = math.radians(v['lean'])
    L = v['H'] / math.sin(a) + v['over']
    W = v['W']
    out = []
    w0, w1 = W / 2.0, W / 2.0 * 0.82
    y = lambda s: w0 + (w1 - w0) * s / L
    for s in (-1, 1):
        out.append(sweep([(0.0, s * w0, 0.0), (L, s * w1, 0.0)], [thk(33.0), thk(24.0)], n=max(8, nr() // 2), paint='timber', up0=Z))
    R = rungs_at(L, v['rung'])
    for k, x in enumerate(R):
        yy = y(x) + 22.0
        out.append(tube((x, -yy, 0.0), (x, yy, 0.0), 15.0, 'timber'))
        if k % 5 == 1:                                      # an iron tie under every fifth
            out.append(tube((x - 26.0, -yy - 12.0, 0.0), (x - 26.0, yy + 12.0, 0.0), 5.0, 'steel', 6))
    note_("%d rungs, %.0f mm long" % (len(R), L))
    return [("Wooden pole ladder", lean_to(out, v['lean']))]


def box_ladder(L, W, gap, st=(26.0, 66.0), r=15.0, paint='alu', feet=True, first=None, taper=0.0, tread_=0.0, z=0.0):
    """A ladder with box stiles, flat: stiles st wide and deep, round rungs (or flat treads)."""
    out = []
    y = lambda s: W / 2.0 * (1.0 - taper * s / L)
    for s in (-1, 1):
        a, b = (0.0, s * (y(0) - st[0] / 2), z), (L, s * (y(L) - st[0] / 2), z)
        out.append(sq(a, b, st[0], st[1], paint))
        if feet:
            out.append(sq((-22.0, a[1], z), (45.0, a[1], z), st[0] + 14.0, st[1] + 12.0, 'rubber'))
    R = rungs_at(L, gap, first)
    for x in R:
        yy = y(x) - st[0] * 0.4
        if tread_:
            out.append(box(x - 14.0, x + 14.0, -yy, yy, z - tread_ / 2.0, z + tread_ / 2.0, paint))
        else:
            out.append(tube((x, -yy, z), (x, yy, z), r, paint))
    return [q for q in out if q], R


def ali_ladder(v):
    a = math.radians(v['lean'])
    L = v['H'] / math.sin(a) + v['over']
    out, R = box_ladder(L, v['W'], v['rung'])
    note_("%d rungs, %.0f mm long" % (len(R), L))
    return [("Aluminium ladder", lean_to(out, v['lean']))]


def extension_ladder(v):
    """Two or three ladders that slide up one another, with hooks and guides."""
    a = math.radians(v['lean'])
    n = int(v['sections'])
    tot = v['H'] / math.sin(a) + v['over']
    lap = max(600.0, min(1100.0, tot * 0.14))
    gap = v['rung']
    SL = math.ceil((tot + (n - 1) * lap) / n / gap) * gap
    step = math.floor((tot - SL) / max(1, n - 1) / gap) * gap
    out = []
    dz = 63.0
    pt = 'timber' if v['ladder_mat'] == 'wood' else 'alu'
    for k in range(n):
        W = v['W'] - 0.0
        part, _r = box_ladder(SL, W, gap, paint=pt, feet=(k == 0), z=k * dz)
        out += PCE("Section", moved(part, (k * step, 0.0, 0.0)), n=(0.0, 0.0, -1.0), gap=40.0, key='sec%d' % k)
        n0_ = len(out)
        if k:
            for s in (-1, 1):
                yy = s * (W / 2.0 - 13.0)
                out.append(box(k * step + 40.0, k * step + 110.0, yy - 19.0, yy + 19.0, (k - 1) * dz - 40.0, k * dz + 20.0, 'steel'))      # the hook
                out.append(box((k - 1) * step + SL - 110.0, (k - 1) * step + SL - 70.0, yy - 19.0, yy + 19.0, (k - 1) * dz - 20.0, k * dz + 38.0, 'steel'))   # and the guide
                PCE("Section", out[n0_:], n=(0.0, 0.0, -1.0), gap=40.0, key='sec%d' % k)
    note_("%d sections %.0f mm long, reaching %.0f mm" % (n, SL, (SL + (n - 1) * step) * math.sin(a)))
    return [("Extension ladder", lean_to(out, v['lean']))]


def roof_ladder(v):
    """Lies up the slope of a roof with its hook over the ridge."""
    a = math.radians(v['pitch'])
    L = v['L']
    out, R = box_ladder(L, v['W'], v['rung'], feet=False, paint='timber' if v['ladder_mat'] == 'wood' else 'alu')
    for s in (-1, 1):
        yy = s * (v['W'] / 2.0 - 13.0)
        out.append(sq((L - 220.0, yy, -30.0), (L + 60.0, yy, -30.0), 34.0, 34.0, 'steel'))
        # over the ridge and down the other side
        t = 2 * a
        dx, dz = math.cos(t), -math.sin(t)
        out.append(sq((L + 45.0, yy, -28.0), (L + 45.0 + 380.0 * dx, yy, -28.0 + 380.0 * dz), 34.0, 34.0, 'steel'))
        out.append(box(L - 260.0, L - 150.0, yy - 24.0, yy + 24.0, -48.0, -20.0, 'steel'))
        for x in (150.0, L / 2.0):                          # bearers, to spread the load on the slates
            out.append(box(x - 40.0, x + 40.0, yy - 30.0, yy + 30.0, -62.0, -20.0, 'rubber'))
    note_("%d rungs up a %.0f degree roof" % (len(R), v['pitch']))
    return [("Roof ladder", lean_to(out, v['pitch']))]


def step_ladder(v, high=False):
    """A pair of steps: treads up the front, a frame behind to prop them and stays between. high: a rail to hold at the top."""
    H, W = v['H'], v['W']
    wood = v['ladder_mat'] == 'wood'
    pt = 'timber' if wood else 'alu'
    n = max(2, int(round(H / v['rung'])))
    r = H / n
    af, ab = math.radians(70.0), math.radians(74.0)
    xf = lambda z: z / math.tan(af)
    top = xf(H)
    D = 260.0 if not high else 420.0
    xb = lambda z: top + D * 0.72 + (H - z) / math.tan(ab)
    wide = lambda z: W / 2.0 + (H - z) * 0.045
    st = (24.0, 88.0) if wood else (22.0, 74.0)
    out = []
    nf, nb_ = (-math.sin(af), 0.0, math.cos(af)), (math.sin(ab), 0.0, math.cos(ab))
    F_ = lambda q: PCE("Front", q, n=v_mul(nf, -1.0), gap=45.0, key='front')
    B_ = lambda q: PCE("Back frame", q, n=v_mul(nb_, -1.0), gap=40.0, key='back')
    for s in (-1, 1):
        out.append(F_(sq((0.0, s * wide(0), 0.0), (xf(H - 4.0), s * wide(H), H - 4.0), st[0], st[1], pt)))
        out.append(B_(sq((xb(0), s * wide(0), 0.0), (xb(H - 12.0), s * wide(H), H - 12.0), st[0], 44.0, pt)))
        zs = H * 0.42
        out.append(PCE("Stay", sq((xf(zs), s * wide(zs), zs), (xb(zs), s * wide(zs), zs), 8.0, 24.0, 'steel'), n=Y))
        if not wood:
            for x in (0.0, xb(0)):
                out.append((F_ if x == 0.0 else B_)(box(x - 38.0, x + 38.0, s * wide(0) - 24.0, s * wide(0) + 24.0, -12.0, 32.0, 'rubber')))
    dt = 95.0 if wood else 85.0
    for k in range(1, n):
        z = k * r
        yy = wide(z)
        out.append(F_(box(xf(z) - dt * 0.55, xf(z) + dt * 0.6, -yy, yy, z - 24.0, z, pt if wood else 'tread')))
    out.append(PCE("Top", box(top - 60.0, top + D, -W / 2 - 24.0, W / 2 + 24.0, H - 26.0, H, pt if wood else 'tread')))
    for z in (H * 0.16, H * 0.62):
        out.append(B_(sq((xb(z), -wide(z), z), (xb(z), wide(z), z), 22.0, 60.0 if wood else 40.0, pt)))
    if high:
        for s in (-1, 1):
            yy = s * (W / 2.0 + 4.0)
            out.append(PCE("Hand rail", tube_path([(top - 30.0, yy, H - 20.0), (top + 40.0, yy, H + 620.0), (top + D - 40.0, yy, H + 620.0), (top + D - 40.0, yy, H - 20.0)], 14.0, pt, 60.0), n=Y))
        out.append(PCE("Back rail", tube((top + D - 40.0, -W / 2.0 - 4.0, H + 600.0), (top + D - 40.0, W / 2.0 + 4.0, H + 600.0), 14.0, pt), n=Z))
    note_("%d treads" % n)
    return [("Platform steps" if high else "Step ladder", [q for q in out if q])]


def fruit_ladder(v):
    """An orchard ladder: wide at the foot, narrow at the head, with one long prop behind."""
    H, W = v['H'], v['W']
    L = H / math.sin(math.radians(72.0))
    out, R = box_ladder(L, W, v['rung'], st=(32.0, 58.0), r=15.0, paint='timber', feet=False, taper=0.62)
    out = lean_to(out, 72.0)
    top = (H / math.tan(math.radians(72.0)), 0.0, H - 40.0)
    out.append(PCE("Prop", tube((top[0] - 10.0, 0.0, top[2]), (top[0] + H * 0.42, 0.0, 0.0), 24.0, 'timber'), n=Y))
    out.append(box(top[0] - 50.0, top[0] + 45.0, -W * 0.19 - 25.0, W * 0.19 + 25.0, H - 85.0, H - 5.0, 'timber'))
    PCE("Head", out[-1])
    note_("%d rungs" % len(R))
    return [("Orchard ladder", out)]


def library_ladder(v):
    """Leans on a rail along the bookcase, on wheels, with treads and a handrail each side."""
    H, W = v['H'], v['W']
    a = math.radians(v['lean'])
    L = H / math.sin(a)
    out, _R = box_ladder(L, W, 1e9, st=(28.0, 95.0), paint='timber', feet=False)
    out = out[:2]
    out = lean_to(out, v['lean'])
    nl = (math.sin(a), 0.0, -math.cos(a))
    PCE("Ladder", out, n=nl, gap=40.0, key='lib')
    n = max(2, int(round(H / v['rung'])))
    for k in range(1, n):
        z = k * H / n
        x = z / math.tan(a)
        out.append(PCE("Ladder", box(x - 60.0, x + 75.0, -W / 2 + 20.0, W / 2 - 20.0, z - 26.0, z, 'timber'), n=nl, gap=40.0, key='lib'))
    top = H / math.tan(a)
    for s in (-1, 1):
        yy = s * (W / 2.0 - 14.0)
        out.append(tube_path([(top * 0.35 - 0.0, yy, H * 0.35), (top * 0.42 - 130.0, yy, H * 0.45), (top - 130.0, yy, H + 60.0 - 0.0), (top - 6.0, yy, H - 45.0)], 13.0, 'brass', 50.0))
        PCE("Hand rail", out[-1], n=Y)
        n1_ = len(out)
        out.append(cyl((28.0, yy - 14.0, 38.0), (28.0, yy + 14.0, 38.0), 38.0, n=max(12, nr()), paint='rubber', up0=X))
        out.append(box(0.0, 56.0, yy - 24.0, yy - 13.0, 30.0, 130.0, 'brass'))
        out.append(tube_path([(top - 20.0, yy, H - 40.0), (top + 55.0, yy, H + 5.0), (top + 90.0, yy, H - 60.0)], 11.0, 'brass', 25.0))
        PCE("Hook", out[-1], n=Y)
        PCE("Wheel", out[n1_:-1], n=Y)
    out.append(tube((top + 90.0, -W * 0.9, H - 66.0), (top + 90.0, W * 0.9, H - 66.0), 16.0, 'brass'))
    PCE("Top rail", out[-1], n=Z)
    note_("%d treads" % n)
    return [("Library ladder", [q for q in out if q])]


TOPS = [("Level with the top", 'flush'), ("Stands up to hold on to", 'up'), ("Rails curve over on to the roof", 'over'),
        ("Up and over a wall, down the back", 'wall'), ("Platform with a rail round it", 'platform')]


def fixed_ladder(v):
    """A steel ladder on a wall or tank, with or without safety hoops, and what it does at the top. The wall's face is
    at x = 0 and the ladder stands in front of it, at -x."""
    H, W, gap = v['H'], v['W'], v['rung']
    off = v['off']
    top = v['top']
    round_ = v['stile'] == 'tube'
    out = []
    x = -off
    LAD = lambda q: PCE("Ladder", q, n=X, gap=45.0, key='ladder')
    hold = {'flush': 0.0}.get(top, 1100.0)
    hh = H + hold
    ys = (-W / 2.0, W / 2.0)
    r = 21.0

    def stile(y):
        if top == 'over' and KIT[0]:
            return [(x, y, 0.0), (x, y, H)]
        if top == 'over':                                   # out to the sides a bit, then over and down on to the roof
            s = 1.0 if y > 0 else -1.0
            y2 = y + s * 90.0
            return [(x, y, 0.0), (x, y, H - 60.0), (x, y2, H + 180.0), (x, y2, hh), (x + off + 700.0, y2, hh), (x + off + 700.0, y2, H)]
        return [(x, y, 0.0), (x, y, hh)]
    for y in ys:
        P = stile(y)
        if round_ or top == 'over':
            out.append(LAD(tube_path(P, r, 'steel', 260.0 if top == 'over' and not KIT[0] else None)))
        else:
            out.append(LAD(box(x - 32.0, x + 32.0, y - 6.0, y + 6.0, 0.0, hh, 'steel')))
    n = int((H - 1.0) / gap)
    first = H - n * gap
    if first < 120.0 and n > 1:
        n -= 1
        first += gap
    for k in range(n + 1):
        z = first + k * gap
        if z > H + (1.0 if top != 'over' else -75.0):
            break
        out.append(LAD(tube((x, ys[0], z), (x, ys[1], z), 11.0, 'steel')))
    nb = max(2, int(math.ceil(H / 2200.0)) + 1)             # brackets back to the wall
    if v['brackets']:
        for k in range(nb):
            z = 250.0 + (H - 500.0) * k / (nb - 1) if H > 900.0 else H * (0.3 + 0.5 * k)
            for y in ys:
                out.append(LAD(box(x - (5.0 if not KIT[0] else max(r, THICK[0]) if round_ or top == 'over' else 32.0), -6.0, y - 5.0, y + 5.0, z - 25.0, z + 25.0, 'steel')))
                out.append(LAD(box(-10.0, 0.0, y - 40.0, y + 40.0, z - 60.0, z + 60.0, 'steel')))
    if v['cage'] and hh > 2700.0:
        R = 370.0
        z0, z1 = 2300.0, hh - (60.0 if top != 'over' else 80.0)
        m = max(1, int(math.ceil((z1 - z0) / 900.0)))
        wy = W / 2.0 + (90.0 if top == 'over' else 0.0)
        cx = x - 330.0
        a0 = math.atan2(min(W / 2.0, R * 0.95), math.sqrt(max(1.0, R * R - min(W / 2.0, R * 0.95) ** 2)))
        arcs_, zs_, straps_, n2_ = [], [], [], len(out)
        for k in range(m + 1):
            z = z0 + (z1 - z0) * k / m
            wide = wy if z > H + 150.0 else W / 2.0
            arc = [(cx + R * math.cos(a), R * math.sin(a), z) for a in [a0 + (2 * math.pi - 2 * a0) * i / 20 for i in range(21)]]
            arc = [(x + 3.0, wide, z)] + [p for p in arc if p[0] < x - 40.0] + [(x + 3.0, -wide, z)]
            arcs_.append(arc)
            zs_.append(z)
            out.append(flat_path(arc, Z, 50.0, 8.0, 'steel'))
        for ang in (75.0, 128.0, 180.0, 232.0, 285.0):
            a = math.radians(ang)
            px, py = cx + (R - 5.0) * math.cos(a), (R - 5.0) * math.sin(a)
            n_ = (math.cos(a), math.sin(a), 0.0)
            straps_.append((px, py))
            tt = v_cross(Z, n_)
            C = [(-20.0, -4.5), (20.0, -4.5), (20.0, 4.5), (-20.0, 4.5)]
            c4 = [(px + tt[0] * p + n_[0] * q, py + tt[1] * p + n_[1] * q) for p, q in C]
            out.append(hexa([(p[0], p[1], z0 - 24.0) for p in c4] + [(p[0], p[1], z1 + 24.0) for p in c4], 'steel'))
        if KIT[0]:
            del out[n2_:]
            out += flat_cage(arcs_, straps_, zs_, z0 - 24.0, z1 + 24.0, x)
            if v.get('former'):
                out += cage_former(arcs_[0], z0, z1)
        note_("%d hoops" % (m + 1))
    if top == 'wall':
        T = v['wallT']
        zt = H
        down = v['down']
        xb = T + off
        for y in ys:                                        # over the wall and down the back
            out.append(PCE("Back ladder", box(xb - 32.0, xb + 32.0, y - 6.0, y + 6.0, zt - down, hh, 'steel'), n=X, key='back'))
        for k in range(int(down / gap) + 1):
            out.append(PCE("Back ladder", tube((xb, ys[0], zt - k * gap), (xb, ys[1], zt - k * gap), 11.0, 'steel'), n=X, key='back'))
        w2 = W / 2.0
        out += [q for q in deck(x + 30.0, xb - 30.0, -w2 + 2.0, w2 - 2.0, zt, 'steel', v['treads'], legs=False) if q]
        for y in ys:
            for z in (hh - 25.0, zt + 550.0):
                out.append(PCE("Rail", box(x - 5.0, xb + 5.0, y - 6.5, y + 6.5, z - 25.0, z + 25.0, 'rail'), n=Y, key=('over', y)))
            if KIT[0]:                                      # something to hold the two rails together, against the ladders
                out += PCE("Rail", [box(q - 30.0, q + 30.0, y - 6.5, y + 6.5, zt + 500.0, hh, 'rail') for q in (x + 62.0, xb - 62.0)], n=Y, key=('over', y))
        note_("over a wall %.0f mm thick" % T)
    elif top == 'platform':
        PL, PW = v['L'], max(v['D'], W + 300.0)
        dk = deck(x + 15.0, x + 15.0 + PL, -PW / 2, PW / 2, H, 'steel', v['treads'], legs=False)
        out += dk
        for s in (-1, 1):                                   # brackets under it
            out.append(PCE("Bracket", sq((0.0, s * PW * 0.36, H - 700.0), (x + 15.0 + PL * 0.0 + 60.0, s * PW * 0.36, H - 185.0), 12.0, 60.0, 'steel'), n=Y) if off > 260.0 else None)
        e = 24.0
        x0_, x1_ = x + 15.0 + e, x + 15.0 + PL - e
        out += rail([(x0_, W / 2.0 + 4.0, H), (x0_, PW / 2 - e, H), (x1_, PW / 2 - e, H)] + ([] if v['backopen'] else [(x1_, 0.0, H)]), v['railkind'], 1100.0, toe=True)
        out += rail([(x0_, -W / 2.0 - 4.0, H), (x0_, -PW / 2 + e, H), (x1_, -PW / 2 + e, H)] + ([] if v['backopen'] else [(x1_, 0.0, H)]), v['railkind'], 1100.0, toe=True)
    elif top == 'over':
        for s in (-1, 1):
            yy = s * (W / 2.0 + 90.0)
            n3_ = len(out)
            out.append(box(off * 0.0 + 640.0, 760.0, yy - 50.0, yy + 50.0, H - 1.0, H + 10.0, 'steel'))
            out.append(tube((x, yy, H + 560.0), (700.0, yy, H + 560.0), 15.0, 'rail'))
            if KIT[0]:
                out.append(tube_path([(x, yy, H - 350.0), (x, yy, hh), (x + off + 700.0, yy, hh), (x + off + 700.0, yy, H)], r, 'steel', 260.0))
                PCE("Rail over the top", out[n3_:], n=Y)
    note_("%d rungs" % (n + 1))
    return [("Fixed ladder", [q for q in out if q])]


def step_irons(v):
    """Iron steps built into a wall, a chimney or a manhole."""
    H, W, gap = v['H'], v['W'], v['rung']
    out = [box(0.0, 60.0, -W / 2 - 250.0, W / 2 + 250.0, 0.0, H + 200.0, 'brick')] if v['backing'] else []
    n = max(1, int(H / gap))
    parts = []
    for k in range(n):
        z = gap * (k + 1)
        y = (W / 3.2 if k % 2 else -W / 3.2) if v['stagger'] else 0.0
        w = W * 0.55 if v['stagger'] else W
        parts.append(tube_path([(30.0, y - w / 2, z), (-120.0, y - w / 2, z), (-120.0, y + w / 2, z), (30.0, y + w / 2, z)], 11.0, 'steel', 30.0))
    note_("%d step irons" % n)
    if out:
        return [("Step irons", out + parts)]
    return [("Step irons" if k == 0 else "Step iron %d (separate)" % (k + 1), [p]) for k, p in enumerate(parts)]


def tank_ring(v):
    """A walkway round the top of a round tank, with its handrail and a hooped ladder up to it."""
    R, H, W = v['R'], v['H'], v['D']
    n = max(16, int(math.ceil(2 * math.pi * R / 900.0 / 4.0)) * 4)
    out = []
    at = lambda r, k, z: (r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)
    t = max(8.0, WALL[0])
    gate = n // 2                                           # the ladder comes up at -x
    if v['tank']:
        out.append(cyl((0.0, 0.0, 0.0), (0.0, 0.0, H), R + 4.0, n=n, paint='tank', up0=X, phase=0.0))
        PCE("Tank", out[-1], mode='stand')
    n4_ = len(out)
    for k in range(n):
        out.append(hexa([at(R - 4.0, k, H - t), at(R + W, k, H - t), at(R + W, k + 1, H - t), at(R - 4.0, k + 1, H - t),
                         at(R - 4.0, k, H), at(R + W, k, H), at(R + W, k + 1, H), at(R - 4.0, k + 1, H)], 'tread'))
        for r0, r1, a in ((R - 4.0, R + 6.0, 90.0), (R + W - 8.0, R + W + 1.0, 130.0)):
            out.append(hexa([at(r0, k, H - a), at(r1, k, H - a), at(r1, k + 1, H - a), at(r0, k + 1, H - a), at(r0, k, H - 0.5), at(r1, k, H - 0.5), at(r1, k + 1, H - 0.5), at(r0, k + 1, H - 0.5)], 'steel'))
        if k % 2 == 0:
            out.append(sq(at(R + 2.0, k, H - 60.0 - W * 0.8), at(R + W - 4.0, k, H - 70.0), 12.0, 60.0, 'steel'))
            out.append(sq(at(R + 2.0, k, H - 40.0), at(R + W - 4.0, k, H - 40.0), 12.0, 70.0, 'steel'))
    PCE("Walkway", out[n4_:], n=(0.0, 0.0, -1.0), gap=14.0)
    a = 2 * math.pi / n
    gap_ = max(1, int(math.ceil(330.0 / (a * (R + W)))))
    ring = [at((R + W - 22.0), gate + k, H) for k in range(gap_, n - gap_ + 1)]
    if KIT[0]:
        q_ = 2 * (R + W - 22.0) * math.sin(a / 2.0)
        out += PCE("Rail", rail_([(q_ * i, 0.0, 0.0) for i in range(len(ring))], v['railkind'], 1050.0, gap=2 * a * (R + W), toe=True), n=Y, gap=45.0)
        note_("bend the rail round the walkway")
    else:
        out += rail(ring, v['railkind'], 1050.0, gap=2 * a * (R + W), toe=True)
    if v['ladderin']:
        f = fixed_ladder(dict(v, H=H, W=420.0, rung=300.0, off=60.0, top='up', cage=v['cage'], brackets=False, stile='flat'))[0][1]
        out += moved(f, (-(R + W) * math.cos(math.pi / n) + 32.0, 0.0, 0.0))
        for z in [600.0 + k * 2400.0 for k in range(int((H - 900.0) / 2400.0) + 1)]:
            for y in (-210.0, 210.0):
                out.append(box(-(R + W) - 38.0, -math.sqrt(max(1.0, R * R - y * y)) + 70.0, y - 6.0, y + 6.0, z - 30.0, z + 30.0, 'steel'))
                PCE("Tie", out[-1], n=Y)
    return [("Tank walkway", [q for q in out if q])]


# ---------------------------------------------------------------------------
# Steps for engines, carriages and wagons
# ---------------------------------------------------------------------------
def cab_steps(v):
    """The steps under a locomotive's cab door: two hangers with a chequer-plate tread at each step. They hang from their
    top plate, so the top is where they join the frame."""
    n, W, r, D = int(v['nsteps']), v['W'], v['srise'], v['D']
    t = max(10.0, WALL[0])
    H = n * r + 60.0
    out = []
    kind = v['hanger']
    for s in (-1, 1):
        y0, y1 = sorted((s * W / 2.0, s * (W / 2.0 - t)))
        if kind == 'plate':
            out.append(box(0.0, D - 0.5, y0, y1, 0.0, H, 'steel'))
        else:
            out.append(box(D * 0.42 - 30.0, D * 0.42 + 30.0, y0, y1, 0.0, H, 'steel'))
    for k in range(n):
        z = 40.0 + k * r
        d = D * (1.0 + v['splay'] / 100.0 * (n - 1 - k))    # the lower ones can stick out further
        out.append(box(-(d - D), D, -W / 2 + 0.6, W / 2 - 0.6, z - t, z, 'tread'))
        out.append(box(D - t, D, -W / 2 + 0.6, W / 2 - 0.6, z - 1.0, z + 70.0, 'steel'))
        out.append(box(-(d - D), -(d - D) + t, -W / 2 + 0.6, W / 2 - 0.6, z - 45.0, z - 1.0, 'tread'))
        for i in range(1, 4):                               # raised bars to grip on
            x = -(d - D) + d * i / 4.0
            out.append(box(x - 6.0, x + 6.0, -W / 2 + 35.0, W / 2 - 35.0, z - 1.0, z + 5.0, 'tread'))
    out.append(box(0.0, D, -W / 2 - 40.0, W / 2 + 40.0, H - 1.0, H + max(12.0, WALL[0]), 'steel'))
    if v['back']:
        out.append(box(D - t, D, -W / 2 + 0.6, W / 2 - 0.6, 0.0, H, 'steel'))
    PCE("Steps", out)
    if v['grabs']:
        for s in (-1, 1):
            y = s * (W / 2.0 + 70.0)
            n5_ = len(out)
            out.append(box(D * 0.2, D, y - 45.0, y + 45.0, H - 1.0, H + 12.0, 'steel'))
            out.append(tube_path([(D * 0.7, y, H + 5.0), (D * 0.35, y, H + 60.0), (D * 0.35, y, H + 1000.0), (D, y, H + 1000.0)], 14.0, 'rail', 50.0))
            out.append(box(D - 6.0, D + 6.0, y - 30.0, y + 30.0, H + 970.0, H + 1030.0, 'steel'))
            out.append(box(D - 5.0, D + 5.0, y - 22.0, y + 22.0, H, H + 980.0, 'steel'))
            PCE("Grab rail", out[n5_:], n=Y, gap=50.0)
    note_("%d steps, %.0f mm apart - they join on at the top plate" % (n, r))
    return [("Loco cab steps", [q for q in out if q])]


def wagon_ladder(v):
    """The short ladder on the end of a wagon or tank wagon, bent over at the top with a grab rail."""
    H, W, gap = v['H'], v['W'], v['rung']
    out = []
    for s in (-1, 1):
        y = s * W / 2.0
        out.append(tube_path([(-90.0, y, 0.0), (-90.0, y, H + 130.0), (160.0, y, H + 130.0), (160.0, y, H - 4.0)] if v['bentover'] else [(-90.0, y, 0.0), (-90.0, y, H)], 15.0, 'steel', 80.0))
        for z in (120.0, H - 160.0):
            out.append(box(-95.0, 0.0, y - 5.0, y + 5.0, z - 18.0, z + 18.0, 'steel'))
            out.append(box(-8.0, 0.0, y - 30.0, y + 30.0, z - 40.0, z + 40.0, 'steel'))
    z = gap * 0.6
    k = 0
    while z < H - 20.0:
        out.append(tube((-90.0, -W / 2.0, z), (-90.0, W / 2.0, z), 11.0, 'steel'))
        z += gap
        k += 1
    note_("%d rungs" % k)
    PCE("Ladder", out, n=X, gap=25.0)
    return [("Wagon ladder", [q for q in out if q])]


def box_steps(v):
    """Portable steps put down for passengers, or to get up to a carriage door."""
    n, W, r, g = int(v['nsteps']), v['W'], v['srise'], v['going']
    out = []
    t = max(30.0, WALL[0])
    for s in (-1, 1):
        y0, y1 = sorted((s * W / 2.0, s * (W / 2.0 - t)))
        for k in range(1, n + 1):
            out.append(box((k - 1) * g + 8.0, n * g, y0, y1, 0.0 if k == 1 else (k - 1) * r - 25.0, k * r - 20.0, 'timber'))
    for k in range(1, n + 1):
        out.append(box((k - 1) * g - 10.0, k * g + (18.0 if k < n else 0.0), -W / 2 - 14.0, W / 2 + 14.0, k * r - max(32.0, WALL[0]), k * r, 'timber'))
        out.append(box((k - 1) * g + 8.0, (k - 1) * g + 8.0 + 20.0, -W / 2 + t - 3.0, W / 2 - t + 3.0, (k - 1) * r, k * r - 25.0, 'timber'))
    if v['hold']:
        for s in ((-1, 1) if v['hold'] == 2 else (-1,)):
            y = s * (W / 2.0 - t / 2.0)
            out.append(tube_path([(g * 0.4, y, r * 0.5), (g * 0.4, y, r + 850.0), (n * g - 40.0, y, n * r + 850.0), (n * g - 40.0, y, n * r * 0.5)], 16.0, 'rail', 60.0))
    note_("%d steps up to %.0f mm" % (n, n * r))
    return [("Portable steps", out)]


def wheeled_steps(v):
    """Steps on wheels with a platform at the top: for engine sheds, aircraft hangars and warehouses."""
    H, W = v['H'], v['W']
    vv = dict(v, rise=v['rise'], going=v['going'])
    out, line, x = straight_run(H, W, vv, 'steel', v['treads'], most=40)
    PL = v['L']
    out = moved(out, (0.0, 0.0, 0.0))
    out += deck(x, x + PL, -W / 2, W / 2, H, 'steel', v['treads'], legs=False)
    z0 = 230.0
    e = 30.0
    for s in (-1, 1):
        y = s * (W / 2.0 - e)
        for px in (x + 35.0, x + PL - 35.0):
            out.append(sq((px, y, z0), (px, y, H - 150.0), 50.0, None, 'steel'))
        out.append(sq((40.0, y, z0), (x + PL - 12.0, y, z0), 50.0, None, 'steel'))
        out.append(sq((x + 35.0, y, z0 + 120.0), (x + PL - 35.0, y, H - 230.0), 14.0, 40.0, 'steel'))
        for px in (150.0, x + PL - 110.0):
            out.append(cyl((px, y - 26.0, 100.0), (px, y + 26.0, 100.0), 100.0, n=max(12, nr()), paint='rubber', up0=X))
            out.append(cyl((px, y - 32.0, 100.0), (px, y + 32.0, 100.0), 30.0, n=12, paint='steel', up0=X))
            for q in (-34.0, 34.0):
                out.append(box(px - 28.0, px + 28.0, y + q - 5.0, y + q + 5.0, 80.0, z0 + 10.0, 'steel'))
            out.append(box(px - 60.0, px + 60.0, y - 42.0, y + 42.0, z0 - 28.0, z0 + 2.0, 'steel'))
    for px in (40.0 + 25.0, x + PL - 38.0):
        out.append(sq((px, -W / 2 + e, z0), (px, W / 2 - e, z0), 50.0, None, 'steel'))
    out += cross_brace((x + PL - 35.0, -W / 2 + e, z0 + 60.0), (x + PL - 35.0, W / 2 - e, H - 230.0), 'steel', 40.0) if H > 1300.0 else []
    top = [(q[0], q[1]) for q in line]
    for s in (-1, 1):
        y = s * (W / 2.0 - 8.0)
        P = [(a, y, b) for a, b in top] + [(x + PL - 26.0, y, H)]
        if v.get('kit') and s == 1 and not v['endopen']:
            out += rail([(x + PL - 26.0, -y, H), (x + PL - 26.0, y, H)], v['railkind'], 1000.0, drop=100.0)
        elif s == 1 and not v['endopen']:
            P += [(x + PL - 26.0, -y + 0.0, H)]
        out += rail(P, v['railkind'], 1000.0, drop=100.0)
    return [("Wheeled platform steps", [q for q in out if q])]


# ---------------------------------------------------------------------------
# Stairs
# ---------------------------------------------------------------------------
SHAPES = [("Straight", 'straight'), ("Straight, landing part way", 'landing'), ("Turns left", 'left'), ("Turns right", 'right'),
          ("Doubles back on the left", 'uleft'), ("Doubles back on the right", 'uright')]
SIDES_ = [("Both sides", 'both'), ("Left only", 'left'), ("Right only", 'right'), ("None", 'none')]


def stair(v, style=None):
    """Any stair: straight, with a landing, turning or doubling back, in steel, timber, concrete, stone or brick."""
    style = style or v['style']
    H, W, kind, shape = v['H'], v['W'], v['treads'], v['shape']
    n, r = steps_for(H, v['rise'])
    g = v['going']
    e = {'steel': 6.0, 'wood': 21.0, 'openwood': 21.0}.get(style, 70.0)       # the rail stands on the strings
    if v['railkind'] in ('timber', 'spindle') and style in ('stone', 'brick', 'concrete'):
        e = 80.0
    out, left, right = [], [], []
    hw = W / 2.0
    pl = lambda x0, z0, m: (lambda s: (x0 + s, z0 + r + s * r / g))
    if shape in ('straight', 'landing'):
        most = 200 if shape == 'straight' else max(2, int(math.ceil(n / 2.0)))
        out, line, x = straight_run(H, W, v, style, kind, most=most, mid=v['landing'])
        NOTES[:] = NOTES[:1]
        left = [(a, hw - e, b) for a, b in line]
        right = [(a, -hw + e, b) for a, b in line]
        endx, endy, head = x, 0.0, 0.0
    else:
        s = 1.0 if shape in ('left', 'uleft') else -1.0
        n1 = max(2, min(n - 2, int(round(n * v['split'] / 100.0))))
        n2 = n - n1
        z1 = n1 * r
        X1 = (n1 - 1) * g
        LD = max(W, v['landing'])
        out += flight(n1, r, g, W, style, kind)
        note_("%d steps, %.0f mm up and %.0f mm along each" % (n, r, g))
        run2 = (n2 - 1) * g
        lo_ = [(0.0, hw - e, r), (X1, hw - e, z1)]
        # worked out turning left, then mirrored for right
        if shape in ('left', 'right'):
            D_ = deck(X1, X1 + W, -hw, hw, z1, style, kind)
            F2 = turned_to(flight(n2, r, g, W, style, kind, base=z1), (X1 + hw, hw, z1), 90.0)
            inner = [(0.0, hw - e, r), (X1 + e, hw - e, z1), (X1 + e, hw - e, z1 + r - e * r / g), (X1 + e, hw + run2, H)]
            outer = [(0.0, -hw + e, r), (X1, -hw + e, z1), (X1 + W - e, -hw + e, z1), (X1 + W - e, hw - g, z1), (X1 + W - e, hw + run2, H)]
            end = (X1 + hw, hw + run2, 90.0)
        else:
            gp = v['well']
            D_ = deck(X1, X1 + LD, -hw, W * 1.5 + gp, z1, style, kind)
            F2 = turned_to(flight(n2, r, g, W, style, kind, base=z1), (X1, W + gp, z1), 180.0)
            yb = hw + gp
            inner = [(0.0, hw - e, r), (X1 + e, hw - e, z1), (X1 + e, yb + e, z1), (X1 + e, yb + e, z1 + r - e * r / g), (X1 - run2, yb + e, H)]
            outer = [(0.0, -hw + e, r), (X1, -hw + e, z1), (X1 + LD - e, -hw + e, z1), (X1 + LD - e, W * 1.5 + gp - e, z1),
                     (X1 + g, W * 1.5 + gp - e, z1), (X1 - run2, W * 1.5 + gp - e, H)]
            end = (X1 - run2, W + gp, 180.0)
        bits = D_ + F2
        if s < 0:
            m = lambda p: (p[0], -p[1], p[2])
            bits = [so.mapped(m) for so in bits]
            left, right = [m(p) for p in outer], [m(p) for p in inner]
            endx, endy, head = end[0], -end[1], -end[2]
        else:
            left, right = inner, outer
            endx, endy, head = end
        out += bits
    # a platform at the top
    if v['topL'] > 50.0:
        T = v['topL']
        out += turned_to(deck(0.0, T, -hw, hw, H, style, kind), (endx, endy, H * 0.0), head)
        a = math.radians(head)
        for path, sd in ((left, 1.0), (right, -1.0)):
            path.append(pt_to((T - e, sd * (hw - e), H), (endx, endy, 0.0), head))
            if v['topclosed'] and v.get('kit'):
                if sd > 0:
                    out += rail([pt_to((T - e, q * (hw - e), H), (endx, endy, 0.0), head) for q in (-1.0, 1.0)], v['railkind'], v['railH'], drop=110.0)
            elif v['topclosed']:
                path.append(pt_to((T - e, 0.0 + sd * 1.0, H), (endx, endy, 0.0), head))
    drop = 300.0 if style in ('stone', 'brick', 'concrete') else 110.0
    if style in ('stone', 'brick', 'concrete'):
        drop = r - 8.0
    for side, path in (('left', left), ('right', right)):
        if v['sides_on'] in ('both', side):
            out += rail(path, v['railkind'], v['railH'], drop=drop)
    names = {'steel': "Steel stair", 'openwood': "Open timber stair", 'wood': "Timber stair", 'concrete': "Concrete stair", 'stone': "Stone steps",
             'brick': "Brick steps"}
    return [(names.get(style, "Stair"), [q for q in out if q])]


def ships_ladder(v):
    """Steep steps with flat treads, half stair and half ladder: for boats, lofts, signal boxes and plant."""
    H, W = v['H'], v['W']
    a = math.radians(v['steep'])
    n = max(2, int(round(H / v['srise'])))
    r = H / n
    wood = v['ladder_mat'] == 'wood'
    pt = 'timber' if wood else 'steel'
    k = 1.0 / math.tan(a)
    th = 38.0 if wood else 10.0
    out = []
    X1 = H * k
    d = 75.0 / math.sin(a)
    body = clip_z([(-d, 0.0), (d, 0.0), (X1 + d, H), (X1 - d, H)], 0.0, H)
    for s in (-1, 1):
        y0, y1 = sorted((s * W / 2.0, s * (W / 2.0 - th)))
        out.append(xz(body, y0, y1, pt))
    for i in range(1, n):
        x = i * r * k
        if v['paddle']:                                     # alternate treads: one foot each
            y0, y1 = (-W / 2 + th - 3.0, 12.0) if i % 2 else (-12.0, W / 2 - th + 3.0)
            out.append(box(x - 115.0, x + 60.0, y0, y1, i * r - 30.0, i * r, pt if wood else 'tread'))
        else:
            out.append(box(x - 85.0, x + 65.0, -W / 2 + th - 3.0, W / 2 - th + 3.0, i * r - (30.0 if wood else 8.0), i * r, pt if wood else 'tread'))
            if not wood:
                out.append(box(x - 85.0, x - 77.0, -W / 2 + th - 3.0, W / 2 - th + 3.0, i * r - 40.0, i * r - 1.0, 'tread'))
    if v['paddle']:
        out.append(sq((0.0, 0.0, 4.0), (X1 - 4.0 * k, 0.0, H - 4.0), 24.0, 110.0, pt))
    for s in ((-1, 1) if v['sides_on'] == 'both' else (1,) if v['sides_on'] == 'left' else (-1,) if v['sides_on'] == 'right' else ()):
        y = s * (W / 2.0 - th / 2.0)
        off = -260.0
        P = [(300.0 * k, y, 300.0), (300.0 * k + off, y, 560.0), (X1 + off, y, H + 260.0), (X1 + off + 40.0, y, H + 900.0), (X1 + 260.0, y, H + 900.0), (X1 + 260.0, y, H - 30.0)]
        out.append(tube_path(P, 17.0, 'rail', 90.0))
        for q in (0.4, 0.75):
            z = H * q
            out.append(tube((z * k, y, z), (z * k + off, y, z + 260.0), 11.0, 'rail'))
        out.append(box(X1 - 20.0, X1 + 300.0, y - 25.0 if s < 0 else y - 25.0, y + 25.0, H - 45.0, H - 1.0, pt))
    note_("%d treads, %.0f mm apart" % (n - 1, r))
    return [("Paddle stairs" if v['paddle'] else "Ship's ladder", [q for q in out if q])]


def spiral(v):
    """A spiral stair round a post, in steel or ornate cast iron."""
    H, R = v['H'], v['R']
    iron = v['spiral'] == 'iron'
    n, r = steps_for(H, v['srise'])
    da = math.radians(v['turn']) / max(1, n - 1) * (1 if v['hand'] == 'left' else -1)
    rc = 60.0
    out = [cyl((0.0, 0.0, 0.0), (0.0, 0.0, H + 1000.0), rc, n=max(12, nr()), paint='steel', up0=X)]
    out.append(cyl((0.0, 0.0, 0.0), (0.0, 0.0, 20.0), 170.0, n=max(12, nr()), paint='steel', up0=X))
    out.append(ball((0.0, 0.0, H + 1030.0), 85.0, 'steel'))
    P = lambda rad, a, z: (rad * math.cos(a), rad * math.sin(a), z)
    # the rail opened out flat: round it goes along x
    P_ = (lambda rad, a, z: ((R - 27.0) * a, rad - R, z)) if KIT[0] else P
    BAL = lambda q: PCE("Rail", q, n=Y, gap=45.0, key='bal')
    PCE("Post", [out[0], out[2]], n=Y, gap=90.0, key='post')
    PCE("Foot", out[1])
    t = max(30.0 if iron else 10.0, WALL[0])
    wd = abs(da) * 1.18
    hand = []
    for k in range(1, n):
        a = da * (k - 1)
        z = k * r
        m = 3
        A = [a - wd / 2 + wd * i / m for i in range(m + 1)]
        n6_ = len(out)
        for i in range(m):                                  # the tread, in wedges
            q0 = [P(rc - 8.0, A[i], z - t), P(R, A[i], z - t), P(R, A[i + 1], z - t), P(rc - 8.0, A[i + 1], z - t)]
            out.append(hexa(q0 + [(p[0], p[1], z) for p in q0], 'tread'))
        for b in (A[0], A[-1]):
            s = 1.0 if b == A[0] else -1.0
            q0 = [P(rc - 5.0, b, z - 48.0), P(R - 2.0, b, z - 48.0), P(R - 2.0, b + s * 10.0 / R, z - 48.0), P(rc - 5.0, b + s * 10.0 / rc, z - 48.0)]
            out.append(hexa(q0 + [(p[0], p[1], z - t + 1.0) for p in q0], 'tread'))
        PCE("Step", out[n6_:], n=(0.0, 0.0, -1.0), gap=5.0)
        out.append(PCE("Post", cyl((0.0, 0.0, z - r * 0.55), (0.0, 0.0, z + 12.0), rc + 14.0, n=max(12, nr()), paint='steel', up0=X), n=Y, gap=90.0, key='post'))
        if iron:
            out.append(BAL(revolve([(z - 6.0, 26.0), (z + 40.0, 26.0), (z + 70.0, 14.0), (z + 400.0, 10.0), (z + 440.0, 22.0), (z + 480.0, 10.0), (z + 860.0, 9.0)], (0, 0, 0), Z, n=8, paint='rail').mapped(lambda p, c=P_(R - 30.0, a, 0.0): (p[0] + c[0], p[1] + c[1], p[2]))))
            b = a + da / 2
            zz = z + r / 2
            out.append(BAL(tube(P_(R - 30.0, b, zz - r * 0.5 - 6.0), P_(R - 30.0, b, zz + 860.0), 8.0, 'rail', 6))) if k < n - 1 and abs(b - a) < wd / 2 else None
        else:
            out.append(BAL(tube(P_(R - 24.0, a, z - 45.0), P_(R - 24.0, a, z + 880.0), 11.0, 'rail', 8)))
            b = a + da / 2
            if abs(b - a) < wd / 2:
                out.append(BAL(tube(P_(R - 24.0, b, z - 5.0), P_(R - 24.0, b, z + r / 2 + 880.0), 11.0, 'rail', 8)))
        hand += [P_(R - 27.0, a + da * i / 2.0, z + 880.0 + r * i / 2.0) for i in range(2)]
    hand = hand[:-1]
    # the top landing: a wedge out to the floor
    a = da * (n - 2) + da
    s = 1 if da > 0 else -1
    q = v['quarter']
    m = 6
    B = [a - s * wd / 2 + s * math.radians(q) * i / m for i in range(m + 1)]
    n7_ = len(out)
    for i in range(m):
        q0 = [P(rc - 8.0, B[i], H - 60.0), P(R, B[i], H - 60.0), P(R, B[i + 1], H - 60.0), P(rc - 8.0, B[i + 1], H - 60.0)]
        out.append(hexa(q0 + [(p[0], p[1], H) for p in q0], 'tread'))
    PCE("Top landing", out[n7_:], n=(0.0, 0.0, -1.0), gap=5.0)
    hand.append(P_(R - 27.0, a, H + 930.0))
    hand += [P_(R - 27.0, B[i], H + 930.0) for i in range(1, m + 1) if abs(B[i] - a) > abs(da) * 0.5 and (B[i] - a) * s > 0]
    for i in range(1, m + 1):
        out.append(BAL(tube(P_(R - 25.0, B[i] - s * 0.03, H - 20.0), P_(R - 25.0, B[i] - s * 0.03, H + 930.0), 11.0, 'rail', 8)))
    rr = thk(20.0)
    out.append(BAL(sweep(hand, [rr] * len(hand), n=8, paint='rail', up0=Z)))
    if KIT[0]:
        note_("the rail is flat: wind it round as you glue it to the steps")
        if v.get('former'):
            out.append(PCE("Former for the rail", cyl((0.0, 0.0, 0.0), (0.0, 0.0, max(600.0, min(H, 3000.0))), max(80.0, R - 27.0 - rr), n=48, paint='steel', up0=X), mode='stand'))
    note_("%d steps of %.0f mm, turning %.0f degrees" % (n, r, v['turn']))
    return [("Spiral stair", [o for o in out if o])]


def _on_line(pts, s):
    """The point at s along pts, [(s, ...)] in order, worked out between the two either side."""
    for a, b in zip(pts, pts[1:]):
        if s <= b[0] + 1e-9:
            t = max(0.0, min(1.0, (s - a[0]) / max(1e-9, b[0] - a[0])))
            return (s,) + tuple(p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return (s,) + tuple(pts[-1][1:])


def _cut_line(pts, a, b):
    """Just the part of pts between a and b."""
    a, b = max(a, pts[0][0]), min(b, pts[-1][0])
    return [_on_line(pts, a)] + [p for p in pts if a + 0.5 < p[0] < b - 0.5] + [_on_line(pts, b)]


def _dense(pts, most):
    """pts with more put in, so it goes round the tank smoothly."""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        k = max(1, int(math.ceil((b[0] - a[0]) / most - 1e-6)))
        out += [tuple(p + (q - p) * i / k for p, q in zip(a, b)) for i in range(1, k + 1)]
    return out


def _band(pts, o0, o1, fn, paint='steel', most=300.0):
    """A plate on edge, bent to a line. pts: [(along, bottom, top)]; o0, o1: its two faces; fn(along, out, up) -> the point."""
    P = _dense(pts, most)
    so = Solid(paint)
    A = [(fn(s, o0, lo), fn(s, o1, lo), fn(s, o1, hi), fn(s, o0, hi)) for s, lo, hi in P]
    so.add(list(reversed(A[0])))
    so.add(list(A[-1]))
    for a, b in zip(A, A[1:]):
        for i in range(4):
            j = (i + 1) % 4
            q = [a[i], a[j], b[j], b[i]]
            if abs(v_dot(v_norm(v_cross(v_sub(q[1], q[0]), v_sub(q[2], q[0]))), v_sub(q[3], q[0]))) < 0.05:
                so.add(q)
            else:                                           # it twists as it climbs: two triangles
                so.add([q[0], q[1], q[2]])
                so.add([q[0], q[2], q[3]])
    return so.fix()


def tank_stair_plan(v):
    """How a stair round a tank goes, opened out flat. Everything's measured along the middle of the stair."""
    H, W, g = v['H'], v['W'], v['going']
    n, r = steps_for(H, v['rise'])
    fl = max(1, int(math.ceil((n - 1) / max(2.0, v['between']))))
    counts = [n // fl + (1 if k < n % fl else 0) for k in range(fl)]
    t = max(45.0, WALL[0], 6.0)
    d, u, dl = max(190.0, r + 40.0, t + 60.0), 45.0, max(190.0, t + 60.0)
    band, path, treads, decks = [], [], [], []
    s, z = 0.0, 0.0
    LL = max(v['landing'], 0.6 * W)
    for k, m in enumerate(counts):
        pitch = lambda x: z + r + x * r / g
        X1 = (m - 1) * g
        xs = -0.45 * g
        lo = lambda x: max(0.0, pitch(x) - d)
        if k == 0:
            band.append((s + xs, lo(xs), max(lo(xs) + 20.0, pitch(xs) + u)))
            x0 = (d - r) * g / r                            # where its bottom edge leaves the ground
            if xs + 5.0 < x0 < X1 - 5.0:
                band.append((s + x0, 0.0, pitch(x0) + u))
        else:
            band.append((s + xs + 2.0, max(0.0, z - dl), pitch(xs) + u))
        xe = X1 - u * g / r                                 # the top edge stops level with the landing
        zl = z + m * r
        if xe > xs + 10.0:
            band.append((s + xe, lo(xe), zl))
        band.append((s + X1 + 2.0, max(0.0, zl - dl), zl))
        path += [(s, z + r) if k == 0 else (s - g, z), (s + X1, zl)]
        treads += [(s + (i - 1) * g, z + i * r) for i in range(1, m)]
        s, z = s + X1, zl
        L = LL if k < fl - 1 else max(v['topL'], 0.6 * W)
        nx = L - (0.45 * g if k < fl - 1 else 0.0)          # the next flight's sides start a bit before its first step
        band.append((s + nx, max(0.0, zl - dl), zl))
        decks.append((s, s + L, zl))
        s += L
    path.append((s - 25.0, H))
    return dict(n=n, r=r, g=g, fl=fl, band=band, path=path, treads=treads, decks=decks, end=s, t=t)


def tank_stair(v):
    """A stair that winds up the outside of a round tank, with its landings, handrail and brackets."""
    H, W, R, gp = v['H'], v['W'], v['R'], v['gapt']
    p = tank_stair_plan(v)
    Rm = R + gp + W / 2.0
    turn = 1.0 if v['hand'] == 'right' else -1.0      # as you face the tank
    a0 = math.radians(-124.0) - turn * p['end'] / Rm / 2.0
    F = lambda s, o, z: ((R + gp + o) * math.cos(a0 + turn * s / Rm), (R + gp + o) * math.sin(a0 + turn * s / Rm), z)
    most = max(120.0, min(400.0, math.sqrt(8.0 * Rm * 5.0)))
    th = max(10.0, WALL[0])
    r, g = p['r'], p['g']
    out = []
    if v['tank']:
        n = max(48, nr() * 3)
        out.append(cyl((0.0, 0.0, 0.0), (0.0, 0.0, H), R, n=n, paint='tank', up0=X, phase=0.0))
        PCE("Tank", out[-1], mode='stand')
    kit = KIT[0]
    # the steps and landings. The steps are straight across, so each is turned to face along the stair where it is
    lay = lambda so: so.mapped(lambda q: F(q[0], q[1] + W / 2.0, q[2]))
    lw = max(28.0, 2.0 * THICK[0], 2.4 * HIGH[0] if kit else 0.0)      # the ledges stand well up from the flat sides
    ledges = []
    for s, z in p['treads']:
        out += PCE("Step", [lay(q) for q in tread('steel', v['treads'], s, g, z, W, th - 4.0)], n=(0.0, 0.0, -1.0), gap=5.0)
        ledges.append((s + 6.0, s + g - 12.0, z - p['t']))
    for i, (a, b, z) in enumerate(p['decks']):
        m = max(1, int(round((b - a) / g)))
        q_ = (b - a - 4.0) / m
        ss = []
        for k in range(m):
            ss += [lay(q) for q in tread('steel', v['treads'], a + 18.0 + k * q_, q_ - 21.0, z, W, th - 4.0)]
        out += PCE("Top platform" if i == len(p['decks']) - 1 else "Landing", ss, n=(0.0, 0.0, -1.0), gap=5.0)
        ledges.append((a + 25.0, b - 25.0, z - p['t']))
    # the sides, each with a ledge under every step. In flat pieces they're opened out, with the handrail on, to bend round
    cuts = [p['band'][0][0], p['end']]
    if kit:
        while cuts[-1] - cuts[-2] > v['maxlen']:            # too long: part it at a landing
            mids = [(a + b) / 2.0 for a, b, _z in p['decks'][:-1] if a > cuts[-2] + 500.0]
            ok = [q for q in mids if q - cuts[-2] <= v['maxlen']] or mids[:1]
            if not ok:
                break
            cuts.insert(-1, max(ok))
    post = []
    for (sa, za), (sb, zb) in zip(p['path'], p['path'][1:]):
        k = max(1, int(math.ceil((sb - sa) / 1250.0)))
        post += [sa + (sb - sa) * i / k for i in range(k)]
    post.append(p['path'][-1][0])
    post = [q for i, q in enumerate(post) if i == 0 or q - post[i - 1] > 150.0]
    e = 6.0
    longest = 0.0
    for side, nm in ((1, "Outside"), (0, "Tank side")):
        o0, o1 = (W - th, W) if side else (0.0, th)
        ro = R + gp + (W if side else 0.0)
        k_ = ro / Rm                                        # how much longer (or shorter) this side is than the middle
        fn = (lambda s, o, z: (turn * s * k_, -o, z)) if kit else F      # as you'd see it from outside, so it isn't the wrong way round
        railed = v['sides_on2'] in ('both',) or side
        for c0, c1 in zip(cuts, cuts[1:]):
            ss = [_band(_cut_line(p['band'], c0, c1), o0, o1, fn, 'steel', 1e9 if kit else most)]
            y0, y1 = (o0 - lw, o0 + 3.0) if side else (o1 - 3.0, o1 + lw)
            for a, b, z in ledges:
                a, b = max(a, c0 + 2.0), min(b, c1 - 2.0)
                if b - a > 40.0:
                    ss.append(_band([(a, z - lw + 2.0, z + 2.0), (b, z - lw + 2.0, z + 2.0)], y0, y1, fn, 'steel', 1e9 if kit else most))
            if railed and v['railkind'] != 'none':
                P = _cut_line(p['path'], c0 + (30.0 if c0 > cuts[0] else 0.0), c1 - (30.0 if c1 < cuts[-1] else 0.0))
                at = [q for q in post if P[0][0] - 1.0 <= q <= P[-1][0] + 1.0]
                at = [P[0][0]] + [q for q in at if P[0][0] + 200.0 < q < P[-1][0] - 200.0] + [P[-1][0]]
                keep = {round(q, 3) for q in at}
                line = sorted({round(q[0], 3) for q in P} | keep)
                if not kit:
                    line = sorted({round(q[0], 3) for q in _dense([(q,) for q in line], most)})
                oo = W - e if side else e
                pts = [fn(s, oo, _on_line(P, s)[1]) for s in line]
                skip = [q for q, s in zip(pts, line) if s not in keep]
                if side and v['topclosed'] and c1 == cuts[-1] and not kit:
                    pts.append(F(P[-1][0], 14.0, H))
                ss += rail_(pts, v['railkind'], v['railH'], gap=1e9, drop=110.0, skip=skip)
            longest = max(longest, (c1 - c0) * k_)
            out += PCE(nm + " with handrail" if railed and v['railkind'] != 'none' else nm, ss, n=(0.0, 1.0, 0.0) if side else (0.0, -1.0, 0.0), gap=60.0)
    if kit and v['topclosed'] and v['railkind'] != 'none':
        out += PCE("End rail", rail_([F(p['path'][-1][0], 60.0, H), F(p['path'][-1][0], W - 70.0, H)], v['railkind'], v['railH'], drop=60.0),
                   n=v_norm(v_sub(F(p['end'] + 1.0, 0.0, H), F(p['end'], 0.0, H))), gap=45.0)
    # brackets out from the tank, under the sides
    if v['brackets']:
        at = [q for a, b, _z in p['decks'] for q in (a + 60.0, b - 60.0)]
        s = p['band'][0][0]
        for q in sorted(at) + []:
            pass
        run = [q for q in range(int(1200.0), int(p['decks'][-1][0]), 1700)]
        at += [float(q) for q in run if all(q < a - 600.0 or q > b + 600.0 for a, b, _z in p['decks'])]
        w_ = max(45.0, 2.0 * THICK[0])
        for s in sorted(at):
            z = _on_line(p['band'], s)[1] + 6.0
            z = min(z, _on_line(p['band'], s - w_ * 0.5)[1] + 6.0) if s - w_ > p['band'][0][0] else z
            drop = min(W * 0.75, z - 150.0)
            if drop < 0.3 * W or z < 700.0:
                continue
            wall = -gp - (6.0 if v['tank'] and not kit else 0.0)
            zc = z - w_ / 2.0
            bits = [sq(F(s, wall, zc), F(s, W - 2.0, zc), w_, w_, 'steel'),
                    sq(F(s, wall + 2.0, zc - drop), F(s, W - 60.0, zc - 2.0), w_, w_, 'steel'),
                    sq(F(s, wall + w_ / 2.0 + 2.0, zc - drop - w_), F(s, wall + w_ / 2.0 + 2.0, zc + w_ / 2.0), w_, w_, 'steel')]
            out += PCE("Bracket", bits, n=v_norm(v_sub(F(s + 1.0, 0.0, 0.0), F(s, 0.0, 0.0))), gap=20.0)
    # the handrail round the edge of the tank's top, open where the platform meets it
    if v['toprail'] and v['railkind'] != 'none':
        rr = R - 45.0
        s0, s1 = p['decks'][-1][0], p['end']
        full = 2 * math.pi * Rm
        a, b = s1 - 20.0, s0 + full + 20.0
        k = max(16, int(math.ceil((b - a) / most)))
        if kit:
            q = (b - a) * rr / Rm
            kk = max(1, int(math.ceil(q / v['maxlen'])))
            for i in range(kk):
                out += PCE("Rail round the top", rail_([(0.0, 0.0, 0.0), (q / kk - 40.0, 0.0, 0.0)], v['railkind'], v['railH'], drop=30.0, toe=True), n=Y, gap=45.0)
        else:
            line = [a + (b - a) * i / k for i in range(k + 1)]
            pts = [F(s, -gp - 45.0, H) for s in line]
            ev = max(1, int(round(1500.0 / ((b - a) / k))))
            out += rail_(pts, v['railkind'], v['railH'], gap=1e9, drop=30.0, toe=True, skip=[q for i, q in enumerate(pts) if i % ev and i != k])
    note_("%d steps, %.0f mm up and %.0f mm along each, going %.0f degrees round the tank" % (p['n'], r, g, math.degrees(p['end'] / Rm)))
    if p['end'] / Rm > 2 * math.pi - 0.05:
        up = H * (2 * math.pi * Rm) / p['end']
        note_("it goes more than once round, with about %.1f m of headroom" % (up / 1000.0))
    if kit:
        note_("bend the two sides round the tank as you glue the steps in")
    return [("Stair round a tank", [q for q in out if q])]


def tank_template(v):
    """The paper template for a stair round a tank: its outline in real mm, opened out as it goes round the tank's face:
    (top edge [(along, up)], [(along, up, words)] marks)."""
    p = tank_stair_plan(v)
    k = v['R'] / (v['R'] + v['gapt'] + v['W'] / 2.0)
    s0 = p['band'][0][0]
    top = [((s - s0) * k, lo) for s, lo, _hi in p['band']]
    marks = [((a - s0) * k, z, "landing" if i < len(p['decks']) - 1 else "top") for i, (a, _b, z) in enumerate(p['decks'])]
    return top, marks


def tank_steps(v, flat):
    """How to put it together, in order: [words]."""
    rail = v['railkind'] != 'none'
    out = ["Cut the template out and tape it round the tank with its bottom edge on the ground. Move it round until the stair starts where you "
           "want it. Mark along its sloping top edge with a pencil: that's where the bottom of the stair goes."]
    if flat:
        out.append("Bend the two sides round the tank, a little at a time. \"Tank side\" is the one nearest the tank"
                   + (" and \"Outside with handrail\" is the other." if rail else " and \"Outside\" is the other.")
                   + " The little ledges on them face each other. A hairdryer helps if the plastic is stiff.")
        out.append("Glue the landing" + ("s" if tank_stair_plan(v)['fl'] > 2 else "") + " and top platform on to the ledges first, as they hold the two sides the right distance apart."
                   if tank_stair_plan(v)['fl'] > 1 else "Glue the top platform on to its ledges first, as it holds the two sides the right distance apart.")
        out.append("Glue the steps in, working up from the bottom. They're all the same. The wide end goes to the outside.")
        if v['brackets']:
            out.append("Glue the brackets under the sides, with the upright against the tank. Two go under each landing and the rest are spread along the stair.")
    out.append("Check it against your pencil line, then glue " + ("the stair and its brackets" if v['brackets'] else "the stair") + " to the tank and take the template off.")
    if flat and rail and v['topclosed']:
        out.append("Glue the end rail across the end of the top platform.")
    if flat and rail and v['toprail']:
        out.append("Bend the rail for the top of the tank and glue it round the edge, with the gap where the platform meets it.")
    out.append("Paint it.")
    return out


def _steps_page(wr, p, k, v, scale, flat):
    """The first sheet: how to put it together, with a picture."""
    from PySide6.QtGui import QFont, QColor
    from PySide6.QtCore import QRectF, Qt
    font = lambda s, b=False: QFont("Arial", s, QFont.Bold if b else QFont.Normal)
    p.setPen(QColor(120, 20, 35))
    p.setFont(font(18, True))
    p.drawText(QRectF(15 * k, 12 * k, 260 * k, 12 * k), Qt.AlignLeft | Qt.AlignVCenter, "Stair round a tank - how to put it together")
    p.setPen(QColor(60, 60, 60))
    p.setFont(font(10))
    p.drawText(QRectF(15 * k, 24 * k, 260 * k, 7 * k), Qt.AlignLeft | Qt.AlignVCenter,
               "1:%g    Tank %.0f mm across and %.0f mm high at your scale" % (round(scale, 2), 2.0 * v['R'] / scale, v['H'] / scale))
    y = 36.0
    for i, s in enumerate(tank_steps(v, flat)):
        p.setFont(font(12, True))
        p.setPen(QColor(120, 20, 35))
        p.drawText(QRectF(15 * k, y * k, 9 * k, 7 * k), Qt.AlignLeft | Qt.AlignTop, "%d." % (i + 1))
        p.setFont(font(11))
        p.setPen(QColor(30, 30, 30))
        r = p.boundingRect(QRectF(24 * k, y * k, 146 * k, 100 * k), Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap, s)
        p.drawText(r, Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap, s)
        y += r.height() / k + 3.5
    old, KIT[0] = KIT[0], False
    try:
        pv = dict(DEFAULTS, part='tankstair', how='resin', lay=False, items={'tankstair': dict(v, tank=True)})
        im = zbuffer_image(scene_tris(build_part('tankstair', pv), run_paints(pv)), 1000, 1000, ss=2)
        p.drawImage(QRectF(180 * k, 36 * k, 102 * k, 102 * k), im)
    except Exception as e:
        print("%s: no picture on the template: %s" % (PLUGIN_NAME, e))
    finally:
        KIT[0] = old
    p.setFont(font(9))
    p.setPen(QColor(90, 90, 90))
    p.drawText(QRectF(180 * k, 142 * k, 102 * k, 20 * k), Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap, "The template is on the next sheet. Print it all at 100%.")
    p.drawText(QRectF(15 * k, 197 * k, 260 * k, 6 * k), Qt.AlignLeft | Qt.AlignVCenter, "EssexBrick Model Works    essexbrick.com")


def save_template(path, v, scale, flat=True):
    """Writes the paper template as a PDF at the model's scale, over as many A4 sheets as it takes. -> how many sheets."""
    from PySide6.QtGui import QPdfWriter, QPainter, QPageSize, QPageLayout, QPen, QColor, QPolygonF, QFont
    from PySide6.QtCore import QMarginsF, QPointF, QRectF, Qt
    top, marks = tank_template(v)
    top = [(x / scale, y / scale) for x, y in top]
    L, Hh = top[-1][0], max(y for _x, y in top)
    pw, ph, mg, lap = 297.0, 210.0, 10.0, 10.0
    foot = 26.0                                             # room for the words at the bottom of each sheet
    uw, uh = pw - 2 * mg - lap, ph - 2 * mg - foot - lap
    nx, ny = max(1, int(math.ceil((L - lap) / uw))), max(1, int(math.ceil((Hh - lap) / uh)))
    wr = QPdfWriter(path)
    wr.setResolution(600)
    wr.setPageSize(QPageSize(QPageSize.A4))
    wr.setPageOrientation(QPageLayout.Landscape)
    wr.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Millimeter)
    p = QPainter(wr)
    if not p.isActive():
        raise IOError("The PDF couldn't be written. If it's open in another program, close it and try again.")
    k = 600 / 25.4
    count = 0
    try:
        _steps_page(wr, p, k, v, scale, flat)
        for j in range(ny):
            for i in range(nx):
                x0, y0 = i * uw, j * uh
                over = [q for q in _dense(top, 5.0) if x0 <= q[0] <= x0 + uw + lap]
                if ny > 1 and j and (not over or max(q[1] for q in over) <= y0):
                    continue                                # nothing of it on this sheet
                wr.newPage()
                count += 1
                P = lambda x, y: QPointF((mg + x - x0) * k, (ph - mg - foot - (y - y0)) * k)
                p.setClipRect(QRectF(mg * k, mg * k, (uw + lap) * k, (uh + lap) * k))
                poly = [P(0.0, 0.0)] + [P(x, y) for x, y in top] + [P(L, 0.0)]
                p.setPen(QPen(QColor(120, 20, 35), 0.25 * k))
                p.setBrush(QColor(250, 244, 230))
                p.drawPolygon(QPolygonF(poly))
                p.setFont(QFont("Arial", 7))
                p.setPen(QPen(QColor(60, 60, 60), 0.15 * k, Qt.DashLine))
                for x, y, t in marks:
                    q = _on_line(top, x / scale)
                    p.drawLine(P(q[0], 0.0), P(q[0], q[1]))
                    p.drawText(P(q[0] + 1.0, max(2.0, q[1] - 5.0)), t)
                p.setPen(QPen(QColor(90, 120, 170), 0.15 * k, Qt.DotLine))
                if i:
                    p.drawLine(P(x0 + lap, y0 - 5.0), P(x0 + lap, y0 + uh + lap))
                if j:
                    p.drawLine(P(x0 - 5.0, y0 + lap), P(x0 + uw + lap, y0 + lap))
                p.setClipping(False)
                p.setPen(QColor(30, 30, 30))
                T = lambda x, y, s: p.drawText(QPointF(x * k, y * k), s)
                yb = ph - mg - foot + 7.0
                p.setFont(QFont("Arial", 9))
                T(mg, yb, "Stair round a tank - paper template, 1:%g    Sheet %d (across %d, up %d)" % (round(scale, 2), count, i + 1, j + 1))
                p.setFont(QFont("Arial", 8))
                T(mg, yb + 5.0, "Print at 100% (actual size, not fit to page). Cut along the top edge, wrap it round the tank with its bottom edge on the ground "
                                "and tape it.")
                T(mg, yb + 9.5, "The bottom of the stair sits along the top edge." + (" Glue the sheets together up to the dotted lines." if nx * ny > 1 else "")
                  + (" This side shows outwards." if v['hand'] == 'right' else " Turn it over, so the printed side is against the tank."))
                p.setPen(QPen(QColor(0, 0, 0), 0.3 * k))
                x_, y_ = (pw - mg - 50.0), yb - 1.0
                p.drawLine(QPointF(x_ * k, y_ * k), QPointF((x_ + 50.0) * k, y_ * k))
                for q in (0.0, 50.0):
                    p.drawLine(QPointF((x_ + q) * k, (y_ - 1.5) * k), QPointF((x_ + q) * k, (y_ + 1.5) * k))
                T(x_ + 6.0, yb + 5.0, "This line should be 50 mm")
    finally:
        p.end()
    return count


def fire_escape(v):
    """An iron fire escape on a wall (the wall's face is at y = 0, the stairs in front of it at -y): a landing at each floor with
    stairs between, and a drop ladder at the bottom."""
    S, fl = v['storey'], int(v['floors'])
    kind = v['treads']
    n, r = steps_for(S, v['rise'])
    g = v['going']
    run = (n - 1) * g
    W = v['W']
    aisle = 750.0
    end = 900.0
    L = run + 2 * end
    D = aisle + W + 40.0
    z0 = v['first']
    out = []
    kindr = v['railkind']
    for f in range(fl):
        z = z0 + f * S
        way = 1 if f % 2 == 0 else -1
        # the flight leaving this floor starts at the end it goes from; the one arriving comes up through the floor
        arr = None if f == 0 else -way
        n8_ = len(out)
        out += deck(0.0, L, -aisle, -3.0, z, 'steel', kind, legs=False)
        ox0, ox1 = 0.0, L                                   # the outer strip, with a hole over the flight coming up
        if arr is not None:
            if arr > 0:
                ox0 = end + run
            else:
                ox1 = end
            rest = [(ox0, ox1)]
            hole = (0.0 + end * 0.0, end + run) if arr > 0 else (end, L)
            keep = (0.0, 0.0)
        else:
            rest = [(0.0, L)]
        for a, b in rest:
            out += deck(a, b, -D, -aisle + 30.0, z, 'steel', kind, legs=False)
        if arr is not None:                                 # a beam along the outside of the hole
            a, b = (0.0, ox0 + 20.0) if arr > 0 else (ox1 - 20.0, L)
            out.append(box(a, b, -D, -D + 60.0, z - 200.0, z - 1.5, 'steel'))
            x_ = a if arr > 0 else b - 60.0
            out.append(box(x_, x_ + 60.0, -D, -aisle + 20.0, z - 200.0, z - 1.5, 'steel'))
        PCE("Landing", out[n8_:], n=(0.0, 0.0, -1.0), gap=14.0)
        for x in [120.0 + (L - 240.0) * k / max(1, int(round(L / 2200.0))) for k in range(int(round(L / 2200.0)) + 1)]:
            n9_ = len(out)
            out.append(sq((x, -4.0, z - 200.0 - D * 0.75), (x, -D + 80.0, z - 190.0), 14.0, 75.0, 'steel'))
            out.append(box(x - 30.0, x + 30.0, -14.0, 0.0, z - 260.0 - D * 0.75, z - 1.5, 'steel'))
            out.append(box(x - 25.0, x + 25.0, -D + 20.0, -4.0, z - 199.0, z - 150.0, 'steel'))
            PCE("Bracket", out[n9_:], n=X)
        if f < fl - 1:
            F = flight(n, r, g, W, 'steel', kind, base=1.0)
            yc = -D + W / 2.0 + 10.0
            at, hd = ((end, yc, z), 0.0) if way > 0 else ((L - end, yc, z), 180.0)
            out += turned_to(F, at, hd)
            for s in (-1, 1):
                P = [pt_to((0.0, s * (W / 2 - 6.0), r), at, hd), pt_to((run, s * (W / 2 - 6.0), S), at, hd)]
                out += rail(P, 'tube' if kindr == 'none' else kindr, 950.0, drop=110.0)
        h = 1050.0
        ring = [(24.0, -20.0, z), (24.0, -D + 24.0, z), (L - 24.0, -D + 24.0, z), (L - 24.0, -20.0, z)]
        out += rail(ring, kindr, h)
        if arr is not None:                                 # round the hole, along the aisle
            a, b = (30.0, ox0 - 0.0) if arr > 0 else (ox1, L - 30.0)
            out += rail([(a, -aisle + 25.0, z), (b, -aisle + 25.0, z)], kindr, h)
    lad = v['first'] - v['ladoff']
    if v['ladderin'] and lad > 600.0:                       # the drop ladder, hung from the first floor's outer edge
        x, w = L - 500.0, 420.0
        n10_ = len(out)
        for s in (-1, 1):
            out.append(box(x + s * w / 2 - 6.0, x + s * w / 2 + 6.0, -D - 40.0, -D + 12.0, v['ladoff'], z0 + 1050.0, 'steel'))
        k = 0
        while v['ladoff'] + 80.0 + k * 300.0 < z0:
            zz = v['ladoff'] + 80.0 + k * 300.0
            out.append(tube((x - w / 2, -D - 16.0, zz), (x + w / 2, -D - 16.0, zz), 11.0, 'steel'))
            k += 1
        PCE("Drop ladder", out[n10_:], n=Y)
    note_("%d floors, %d steps between them (%.0f mm up, %.0f mm along)" % (fl, n, r, g))
    return [("Fire escape", [q for q in out if q])]


def stair_tower(v):
    """An outside staircase that doubles back floor after floor, on four corner posts."""
    S, fl = v['storey'], int(v['floors'])
    W, g, kind = v['W'], v['going'], v['treads']
    n, r = steps_for(S, v['rise'])
    n1 = int(math.ceil(n / 2.0))
    n2 = n - n1
    run = (max(n1, n2) - 1) * g
    gp = 80.0
    LD = max(W, v['landing'])
    out = []
    y1, y2 = 0.0, W + gp
    ya, yb = -W / 2, W * 1.5 + gp
    X0, X1 = 0.0, run
    k = v['railkind']
    for f in range(fl):
        z = f * S
        zm = z + n1 * r
        xs = X1 - (n1 - 1) * g
        out += turned_to(flight(n1, r, g, W, 'steel', kind, base=z), (xs, y1, z), 0.0)
        out += deck(X1, X1 + LD, ya, yb, zm, 'steel', kind, legs=False)
        out += turned_to(flight(n2, r, g, W, 'steel', kind, base=zm), (X1, y2, zm), 180.0)
        xe = X1 - (n2 - 1) * g
        out += deck(X0 - LD, X0, ya, yb, z + S, 'steel', kind, legs=False)
        if xe > X0 + 1.0:
            out += deck(X0 - 60.0, xe, y2 - W / 2, y2 + W / 2, z + S, 'steel', kind, legs=False)
        e = 6.0
        out += rail([(xs, ya + e, z + r), (X1, ya + e, zm), (X1 + LD - e, ya + e, zm), (X1 + LD - e, yb - e, zm), (X1 + g, yb - e, zm), (xe, yb - e, z + S)] + ([(X0, yb - e, z + S)] if xe > X0 + 1.0 else []), k, 1000.0)
        out += rail([(xs, W / 2 - e, z + r), (X1 + e, W / 2 - e, zm), (X1 + e, W / 2 + gp + e, zm), (X1 + e, W / 2 + gp + e, zm + r), (xe, W / 2 + gp + e, z + S)], k, 1000.0)
        last = f == fl - 1
        ring = [(X0, yb - e, z + S), (X0 - LD + e, yb - e, z + S)]
        ring += [(X0 - LD + e, ya + e, z + S), (X0, ya + e, z + S)]
        if v['doors']:
            out += rail(ring[:2], k, 1000.0) + rail(ring[2:], k, 1000.0)
        else:
            out += rail(ring, k, 1000.0)
        if last:
            out += rail([(X0 - e, ya + e, z + S), (X0 - e, W / 2 + gp, z + S)], k, 1000.0)
    top = fl * S
    for x in (X0 - LD + 45.0, X0 - 45.0, X1 + 45.0, X1 + LD - 45.0):
        for y in (ya - 38.0, yb + 38.0):
            zt = top if x < X0 else top - S + n1 * r
            out.append(box(x - 50.0, x + 50.0, y - 50.0, y + 50.0, 0.0, zt - 4.0, 'steel'))
            out.append(box(x - 110.0, x + 110.0, y - 110.0, y + 110.0, 0.0, 14.0, 'steel'))
            PCE("Corner post", out[-2:], n=Y, gap=70.0)
    note_("%d floors, %d steps to each (%.0f mm up, %.0f mm along)" % (fl, n, r, g))
    return [("Outside staircase", [q for q in out if q])]


def entrance_steps(v):
    """Steps up to a door: straight, with steps on three sides, or half round."""
    n, W, g = int(v['nsteps']), v['W'], v['going']
    r = v['srise']
    D = v['D']
    how = v['front']
    out = []
    for k in range(1, n + 1):
        e = (n - k) * g
        z0, z1 = (0.0 if k == 1 else (k - 1) * r - 3.0), k * r
        if how == 'round':
            m = max(16, nr() * 2)
            R = W / 2.0 + e
            sx = (D + e) / R
            pts = [(-sx * R * math.sin(math.pi * i / m), R * math.cos(math.pi * i / m)) for i in range(m + 1)]
            out.append(slab(pts, z0, z1, 'stone'))
        elif how == 'three':
            out.append(box(-D - e, 0.0, -W / 2 - e, W / 2 + e, z0, z1, 'stone'))
        else:
            out.append(box(-D - e, 0.0, -W / 2, W / 2, z0, z1, 'stone'))
    H = n * r
    n11_ = len(out)
    if how == 'walls':
        for s in (-1, 1):
            y0, y1 = sorted((s * (W / 2.0 - 2.0), s * (W / 2.0 + 230.0)))
            out.append(box(-D - (n - 1) * g - 60.0, 0.0, y0, y1, 0.0, r + 260.0, 'brick'))
            out.append(box(-D - 20.0, 0.0, y0, y1, 0.0, H + 380.0, 'brick'))
            out.append(box(-D - (n - 1) * g - 90.0, -D, y0 - 30.0, y1 + 30.0, r + 258.0, r + 330.0, 'stone'))
            out.append(box(-D - 50.0, 0.0, y0 - 30.0, y1 + 30.0, H + 378.0, H + 450.0, 'stone'))
        PCE("Steps", out[:n11_], mode='stand', key='steps')
        for i_, so in enumerate(out[n11_:]):
            PCE("Side wall", so, n=Y, gap=35.0, key='wall%d' % (i_ // 4))
    elif how in ('straight', 'three') and v['railkind'] != 'none':
        for s in (-1, 1):
            y = s * (W / 2.0 - 60.0)
            out += rail([(-D - (n - 1) * g + 60.0, y, r), (-D + 60.0, y, H), (-60.0, y, H)], v['railkind'], v['railH'], drop=r * 0.6)
    if how != 'walls':
        PCE("Steps", out[:n11_], mode='stand', key='steps')
    note_("%d steps up to %.0f mm" % (n, H))
    return [("Entrance steps", [q for q in out if q])]


def sleeper_steps(v):
    """Old sleepers set in a bank, held by pegs, with ballast or ash behind each."""
    n = int(v['nsteps'])
    W, g, r = v['W'], v['going'], v['srise']
    out = []
    for k in range(1, n + 1):
        x = (k - 1) * g
        z = k * r
        out.append(box(x, x + 125.0, -W / 2, W / 2, z - r - 40.0 if k > 1 else 0.0, z, 'sleeper'))
        out.append(box(x + 122.0, x + g + 3.0, -W / 2 + 40.0, W / 2 - 40.0, max(0.0, z - r - 90.0), z - 18.0, 'ballast'))
        for s in (-1, 1):
            y = s * (W / 2.0 - 220.0)
            out.append(box(x - 45.0, x + 3.0, y - 28.0, y + 28.0, max(0.0, z - r - 200.0), z - 25.0, 'timber'))
    PCE("Steps", out, n=Y, gap=45.0)
    if v['railkind'] != 'none':
        for s in ((-1, 1) if v['sides_on'] == 'both' else (1,) if v['sides_on'] == 'left' else (-1,) if v['sides_on'] == 'right' else ()):
            y = s * (W / 2.0 - 60.0)
            out += rail([(62.0, y, r), ((n - 1) * g + 62.0, y, n * r)], v['railkind'], v['railH'], drop=min(r, 160.0))
    note_("%d steps up a bank %.0f mm high" % (n, n * r))
    return [("Sleeper steps", [q for q in out if q])]


def ramp(v):
    """A ramp with a kerb and handrail: platform ends, barrow crossings and doorways."""
    H, W = v['H'], v['W']
    L = H * v['slope1']
    T = v['topL']
    if v['style'] in ('steel', 'openwood', 'wood'):
        pt = 'steel' if v['style'] == 'steel' else 'timber'
        t = max(45.0, WALL[0])
        out = [xz([(0.0, 0.0), (t * v['slope1'], 0.0), (L + 1.0, H - t), (L + 1.0, H), ], -W / 2 + 5.0, W / 2 - 5.0, 'tread' if pt == 'steel' else 'timber')]
        for s in (-1, 1):
            out.append(xz(clip_z([(0.0, -140.0), (L, H - 140.0), (L, H + 60.0), (0.0, 60.0)], 0.0), *sorted((s * W / 2, s * (W / 2 - 40.0))), pt))
        m = max(1, int(L / 2000.0))
        for k in range(1, m + 1):
            x = L * k / (m + 0.0) - 60.0
            z = x / L * H
            if z > 330.0:
                for s in (-1, 1):
                    out.append(box(x - 40.0, x + 40.0, s * (W / 2 - 50.0) - 40.0, s * (W / 2 - 50.0) + 40.0, 0.0, z - 60.0, pt))
    else:
        m_ = 'concrete' if v['style'] == 'concrete' else 'brick' if v['style'] == 'brick' else 'stone'
        out = [xz([(0.0, 0.0), (L + 1.0, 0.0), (L + 1.0, H)], -W / 2, W / 2, m_)]
        for s in (-1, 1):
            out.append(xz([(0.0, 0.0), (L, H - 20.0), (L, H + 75.0), (0.0, 75.0)], *sorted((s * (W / 2 + 1.0), s * (W / 2 - 110.0))), 'stone' if m_ == 'brick' else m_))
    if v['style'] in ('steel', 'openwood', 'wood'):         # 2.0: the walkway and its two sides, each lying flat
        PCE("Ramp - walkway", [out[0]], n=v_norm((-H, 0.0, L)), gap=30.0, key='body')
        for s, nm in ((-1, "Ramp - side 1"), (1, "Ramp - side 2")):
            PCE(nm, [so for so in out[1:] if (sum(_span_of(so, 1)) > 0) == (s > 0)], n=(0.0, float(s), 0.0), gap=30.0, key='side%d' % s)
    else:
        PCE("Ramp", out, n=Y, gap=30.0, key='body')
    P = [(60.0, 60.0 * H / L), (L, H)]
    if T > 50.0:
        out += deck(L, L + T, -W / 2, W / 2, H, v['style'], v['treads'])
        P.append((L + T - 60.0, H))
    if v['railkind'] != 'none':
        for s in ((-1, 1) if v['sides_on'] == 'both' else (1,) if v['sides_on'] == 'left' else (-1,) if v['sides_on'] == 'right' else ()):
            y = s * (W / 2.0 - (20.0 if v['style'] in ('steel', 'openwood', 'wood') else 55.0))
            out += rail([(a, y, b) for a, b in P], v['railkind'], v['railH'], drop=20.0)
    note_("%.0f mm long, 1 in %.0f" % (L, v['slope1']))
    return [("Ramp", [q for q in out if q])]


def escalator(v):
    """A moving staircase, for a big station or a shop."""
    H, W = v['H'], v['W']
    k = math.tan(math.radians(30.0))
    g = 400.0
    r = g * k
    n = max(2, int(round(H / r)))
    r = H / n
    flat_ = 1300.0
    X1 = flat_ + n * g
    out = []
    Lx = X1 + flat_
    hw = W / 2.0
    base = clip_z([(0.0, -500.0), (flat_ - 200.0, -500.0), (X1 + 200.0, H - 500.0), (Lx, H - 500.0), (Lx, H - 1.0), (X1, H - 1.0), (flat_, -1.0), (0.0, -1.0)], None)
    # its body, in three straight lengths
    for p in ([(0.0, 0.0), (flat_ + 2.0, 0.0), (flat_ + 2.0, 60.0), (0.0, 60.0)], [(flat_, 0.0), (flat_ + 560.0 / (H / (n * g)), 0.0), (X1 + 2.0, H - 560.0), (X1 + 2.0, H + 60.0), (flat_, 60.0)],
              [(X1, H - 560.0), (Lx, H - 560.0), (Lx, H + 60.0), (X1, H + 60.0)]):
        for s in (-1, 1):
            out.append(xz(p, *sorted((s * hw, s * (hw - 170.0))), 'steel'))
    out.append(box(0.0, flat_, -hw + 165.0, hw - 165.0, 0.0, 12.0, 'tread'))
    out.append(xz([(flat_, 0.0), (flat_ + 560.0 / (H / (n * g)), 0.0), (X1, H - 560.0), (X1, H - r - 5.0), (flat_, 5.0)], -hw + 165.0, hw - 165.0, 'steel'))
    out.append(box(X1, Lx, -hw + 165.0, hw - 165.0, H - 560.0, H, 'tread'))
    for i in range(1, n + 1):
        x = flat_ + (i - 1) * g
        out.append(box(x, x + g + 2.0, -hw + 168.0, hw - 168.0, (i - 1) * r - 8.0 if i > 1 else 0.0, i * r - (0.0 if i < n else 1.0), 'tread'))
        for s in (-1, 1):
            out.append(box(x - 1.0, x + 40.0, *sorted((s * (hw - 172.0), s * (hw - 205.0))), i * r - 30.0, i * r + 2.0, 'nosing'))
    hh = 900.0
    for s in (-1, 1):
        y = s * (hw - 85.0)
        gl = 'glass' if v['railkind'] == 'glass' else 'steel'
        out.append(sheet((140.0, y, 0.0), (flat_ + 1.0, y, 0.0), 50.0, hh, 40.0, gl))
        out.append(sheet((flat_, y, 0.0), (X1, y, H), 50.0, hh, 40.0, gl))
        out.append(sheet((X1 - 1.0, y, H), (Lx - 140.0, y, H), 50.0, hh, 40.0, gl))
        loop = [(300.0, y, 70.0), (60.0, y, 230.0), (-20.0, y, hh * 0.55), (60.0, y, hh - 90.0), (250.0, y, hh + 15.0), (flat_, y, hh + 15.0), (X1, y, H + hh + 15.0), (Lx - 250.0, y, H + hh + 15.0), (Lx - 60.0, y, H + hh - 90.0),
                (Lx + 20.0, y, H + hh * 0.55), (Lx - 60.0, y, H + 230.0), (Lx - 300.0, y, H + 70.0)]
        out.append(tube_path(loop, 40.0, 'rubber', 160.0))
        out.append(sheet((30.0, y, 0.0), (142.0, y, 0.0), 260.0, hh - 150.0, 36.0, gl))
        out.append(sheet((Lx - 142.0, y, H), (Lx - 30.0, y, H), 260.0, hh - 150.0, 36.0, gl))
    note_("%d moving steps" % n)
    return [("Escalator", [q for q in out if q])]


# ---------------------------------------------------------------------------
# Over the tracks
# ---------------------------------------------------------------------------
FB_STYLES = [("Steel lattice (Victorian)", 'lattice'), ("Steel plate girder", 'plate'), ("Concrete (Southern style)", 'concrete'), ("Timber", 'timber'),
             ("Modern steel, upright bars", 'modern')]
WAYS = [("Straight on, in line with the bridge", 'on'), ("Both down the platform the same way", 'same'), ("One each way along the platforms", 'opp'),
        ("Two at each end, both ways", 'both')]


def fb_side(a, b, st, closed=(True, True), steps=False):
    """One side of the bridge, a landing or a stair, from a to b (the deck or the nosings)."""
    out = []
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    up = lambda p, z: (p[0], p[1], p[2] + z)
    lo = -240.0
    hi = 1300.0
    if L < 30.0:
        return []
    if st == 'lattice':
        for z0, z1, w in ((lo, lo + 90.0, 85.0), (hi - 70.0, hi, 85.0), (-20.0, 40.0, 60.0)):
            out.append(sheet(a, b, z0, z1, w, 'steel'))
        out += lattice(a, b, lo + 45.0, hi - 35.0, max(420.0, min(700.0, L / max(1, round(L / 620.0)))), 62.0, 12.0, 'steel')
        n = max(1, int(round(L / 1860.0)))
        pts = [k for k in range(n + 1) if (k > 0 or closed[0]) and (k < n or closed[1])]
        for k in pts:
            p = v_lerp(a, b, k / n)
            out.append(sq(up(p, lo), up(p, hi - 3.0), 58.0, None, 'steel'))
    elif st == 'plate':
        out.append(sheet(a, b, lo, hi, 14.0, 'steel'))
        for z0, z1, w in ((lo, lo + 24.0, 170.0), (hi - 24.0, hi, 130.0)):
            out.append(sheet(a, b, z0, z1, w, 'steel'))
        n = max(1, int(round(L / 1200.0)))
        for k in range(n + 1):
            p = v_lerp(a, b, k / n)
            out.append(sq(up(p, lo + 2.0), up(p, hi - 2.0), 80.0 if 0 < k < n else 90.0, None, 'steel')) if (k > 0 or closed[0]) and (k < n or closed[1]) else None
    elif st == 'concrete':
        out.append(sheet(a, b, lo - 120.0, hi - 60.0, 80.0, 'concrete'))
        out.append(sheet(a, b, hi - 62.0, hi + 20.0, 150.0, 'concrete'))
        out.append(sheet(a, b, -60.0, 60.0, 130.0, 'concrete'))
        n = max(1, int(round(L / 1500.0)))
        for k in range(n + 1):
            p = v_lerp(a, b, k / n)
            out.append(sq(up(p, lo - 100.0), up(p, hi + 14.0), 140.0, None, 'concrete')) if (k > 0 or closed[0]) and (k < n or closed[1]) else None
    elif st == 'timber':
        out.append(sheet(a, b, lo - 60.0, -5.0, 110.0, 'timber'))
        out.append(sheet(a, b, hi - 90.0, hi - 10.0, 90.0, 'timber'))
        out.append(sheet(a, b, 80.0, 170.0, 80.0, 'timber'))
        n = max(1, int(round(L / 1700.0)))
        for k in range(n):
            p, q = v_lerp(a, b, k / n), v_lerp(a, b, (k + 1) / n)
            out.append(sheet(p, q, 90.0, 160.0, 44.0, 'timber', 12.0, hi - 150.0, hi - 80.0))
            out.append(sheet(p, q, hi - 150.0, hi - 80.0, 44.0, 'timber', -12.0, 90.0, 160.0))
        for k in range(n + 1):
            p = v_lerp(a, b, k / n)
            out.append(sq(up(p, lo - 58.0), up(p, hi + 30.0), 125.0, None, 'timber')) if (k > 0 or closed[0]) and (k < n or closed[1]) else None
    else:
        out.append(sheet(a, b, lo, 20.0, 60.0, 'steel'))
        out.append(sheet(a, b, hi - 60.0, hi, 60.0, 'steel'))
        n = max(1, int(round(L / 120.0)))
        for k in range(1, n):
            p = v_lerp(a, b, k / n)
            out.append(sheet(v_lerp(a, b, (k - 0.08) / n), v_lerp(a, b, (k + 0.08) / n), 15.0, hi - 55.0, 14.0, 'steel'))
        m = max(1, int(round(L / 2000.0)))
        for k in range(m + 1):
            p = v_lerp(a, b, k / m)
            out.append(sq(up(p, lo), up(p, hi - 2.0), 70.0, None, 'steel')) if (k > 0 or closed[0]) and (k < m or closed[1]) else None
    return [q for q in out if q]


def footbridge(v):
    """A bridge over the tracks with stairs at each end. The tracks run along y; it crosses along x."""
    S, H, W, st, ways = v['span'], v['H'], v['W'], v['fb'], v['ways']
    style = {'concrete': 'concrete', 'timber': 'openwood'}.get(st, 'steel')
    kind = v['treads']
    n, r = steps_for(H, v['rise'])
    g = v['going']
    most = 14
    fl = max(1, int(math.ceil(n / float(most))))
    mid = 1200.0
    counts = [n // fl + (1 if k < n % fl else 0) for k in range(fl)]
    run = sum((m - 1) * g for m in counts) + (fl - 1) * mid
    hw = W / 2.0
    e = {'concrete': 70.0, 'timber': 62.0}.get(st, 45.0)    # the sides stand inside the edge
    groups = []
    legs = v['legs']

    def one_stair():
        out, line, x, z = [], [], 0.0, 0.0
        for k, m in enumerate(counts):
            out += moved(flight(m, r, g, W - 2 * (e + 20.0), style, kind, base=z), (x, 0.0, z))
            line += [(x, z + r) if k == 0 else (x - g, z), (x + (m - 1) * g, z + m * r)]
            x += (m - 1) * g
            z += m * r
            if k < fl - 1:
                out += deck(x, x + mid, -hw + e * 0.5, hw - e * 0.5, z, style, kind, legs=legs, in_=70.0)
                x += mid
        for s in (-1, 1):
            P = [(a, s * (hw - e), b) for a, b in line]
            P[0] = (P[0][0] - 0.0, P[0][1], P[0][2])
            segs = [(a, b) for a, b in zip(P, P[1:]) if b[0] - a[0] > 30.0]
            for i, (a, b) in enumerate(segs):
                side = fb_side(a, b, st, (True, i == len(segs) - 1), True)
                out += side
            # a newel at the foot, down to the ground
            q = P[0]
            t_ = {'concrete': 150.0, 'timber': 130.0}.get(st, 95.0)
            out.append(sq((q[0], q[1], 0.0), (q[0], q[1], q[2] + 1340.0), t_, None, {'concrete': 'concrete', 'timber': 'timber'}.get(st, 'steel')))
        # nothing goes below the ground
        return [so for so in (floor_cut(q) for q in out if q) if so]

    if KIT[0]:
        KIT[0] = False
        base = one_stair()
        KIT[0] = True
    LX = W                                                  # the landings are square
    base = base if KIT[0] else one_stair()
    kinds = {'on': ((180.0,), (0.0,)), 'same': ((-90.0,), (-90.0,)), 'opp': ((-90.0,), (90.0,)), 'both': ((-90.0, 90.0), (-90.0, 90.0))}[ways]
    # the span: a floor and two sides, each side a piece that prints flat
    d = deck(-20.0, S + 20.0, -hw + e * 0.4, hw - e * 0.4, H, style, kind if style != 'concrete' else 'plate', legs=False, edge=(0, 0, 1, 1))
    if style == 'concrete':
        d.append(box(0.0, S, -hw + e, hw - e, H - 420.0, H - 228.0, 'concrete'))
    if v['piers'] and S > 9000.0:
        pass
    span = list(d)
    sides = []
    for s in (-1, 1):
        y = s * (hw - e)
        sides.append(fb_side((0.0, y, H), (S, y, H), st))
    if v['flatsides'] or KIT[0]:
        groups.append(("Bridge floor (separate)", laid_flat(span) if KIT[0] else span))
        groups.append(("Bridge side 1 (separate)", laid_flat(sides[0]) if KIT[0] else sides[0]))
        groups.append(("Bridge side 2 (separate)", laid_flat(sides[1]) if KIT[0] else sides[1]))
    else:
        groups.append(("Bridge span (separate)", span + sides[0] + sides[1]))
    for t, (x0, x1, heads) in enumerate(((-LX, 0.0, kinds[0]), (S, S + LX, kinds[1]))):
        tw = deck(x0, x1, -hw, hw, H, style, kind, legs=legs, in_=90.0)
        open_ = {0.0: 'x1', 180.0: 'x0', 90.0: 'y1', -90.0: 'y0'}
        gaps = {open_[h] for h in heads} | {'x1' if t == 0 else 'x0'}
        xa, xb = x0 + e, x1 - e
        E = {'x0': ((xa, -hw + e, H), (xa, hw - e, H)), 'x1': ((xb, -hw + e, H), (xb, hw - e, H)),
             'y0': ((xa, -hw + e, H), (xb, -hw + e, H)), 'y1': ((xa, hw - e, H), (xb, hw - e, H))}
        for k_, (a, b) in E.items():
            if k_ not in gaps:
                d_ = v_norm(v_sub(b, a))
                tw += PCE("Landing side", fb_side(a, b, st), n=(-d_[1], d_[0], 0.0), gap=60.0)
        name = "Left" if t == 0 else "Right"
        if KIT[0]:
            groups += [("%s %s" % (name, nm[0].lower() + nm[1:]), ss) for nm, ss in kit_pieces([q for q in tw if q])]
        else:
            groups.append(("%s landing (separate)" % name, [q for q in tw if q]))
        for i, h in enumerate(heads):
            # the stair goes DOWN towards h, so it's climbed the other way
            edge = {0.0: (x1, 0.0), 180.0: (x0, 0.0), 90.0: ((x0 + x1) / 2, hw), -90.0: ((x0 + x1) / 2, -hw)}[h]
            a = math.radians(h)
            foot = (edge[0] + math.cos(a) * run, edge[1] + math.sin(a) * run, 0.0)
            if KIT[0]:
                groups += [("%s stair%s%s" % (name, " %d" % (i + 1) if len(heads) > 1 else "", nm[6:]), ss) for nm, ss in sides_down(flat_sides("Stairs", base))]
                continue
            groups.append(("%s stair%s (separate)" % (name, " %d" % (i + 1) if len(heads) > 1 else ""), turned_to(base, foot, h + 180.0)))
    under = H - {'concrete': 420.0, 'openwood': 300.0}.get(style, 240.0)
    note_("%d steps (%.0f mm up, %.0f mm along) in %d flight%s, %.0f mm clear underneath" % (n, r, g, fl, "" if fl == 1 else "s", under))
    note_("print the pieces apart, then glue them together")
    return groups


def floor_cut(so):
    """A solid with anything under the ground lifted to it (only ever the toe of a sloping side)."""
    lo = min(p[2] for f, _c in so.faces for p in f)
    if lo >= -0.01:
        return so
    hi = max(p[2] for f, _c in so.faces for p in f)
    if hi <= 1.0:
        return None
    return cut_flat(so)


def cut_flat(so):
    """A convex solid cut off at z = 0, with a flat bottom."""
    out = Solid(so.paint)
    rim = []
    for pts, c in so.faces:
        q = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if a[2] >= 0:
                q.append(a)
            if (a[2] > 1e-9 and b[2] < -1e-9) or (a[2] < -1e-9 and b[2] > 1e-9):
                t = a[2] / (a[2] - b[2])
                p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.0)
                q.append(p)
        if len(q) >= 3:
            out.add(q, c)
        rim += [p for p in q if abs(p[2]) < 1e-7]
    if len(rim) >= 3:
        cx, cy = sum(p[0] for p in rim) / len(rim), sum(p[1] for p in rim) / len(rim)
        pts = []
        for p in sorted(rim, key=lambda p: math.atan2(p[1] - cy, p[0] - cx)):
            if not pts or v_len(v_sub(p, pts[-1])) > 1e-6:
                pts.append((p[0], p[1], 0.0))
        while len(pts) > 1 and v_len(v_sub(pts[0], pts[-1])) < 1e-6:
            pts.pop()
        out.add(pts[::-1])
    return out.fix()


def crossover(v):
    """Steps up and over something low: pipes, a conveyor, a bund wall."""
    H, W, L = v['H'], v['W'], v['L']
    n, r = steps_for(H, v['rise'])
    g = v['going']
    style = v['style'] if v['style'] in ('steel', 'openwood', 'wood') else 'steel'
    F = flight(n, r, g, W, style, v['treads'])
    run = (n - 1) * g
    out = list(F)
    out += deck(run, run + L, -W / 2, W / 2, H, style, v['treads'])
    out += turned_to(F, (2 * run + L, 0.0, 0.0), 180.0)
    e = 6.0 if style == 'steel' else 21.0
    for s in (-1, 1):
        y = s * (W / 2 - e)
        out += rail([(0.0, y, r), (run, y, H), (run + L, y, H), (2 * run + L, y, r)], v['railkind'], v['railH'], drop=110.0)
    note_("%d steps each side, %.0f mm clear under it" % (n, H - 200.0))
    return [("Step-over", [q for q in out if q])]


# ---------------------------------------------------------------------------
# Walkways and handrails
# ---------------------------------------------------------------------------
ENDS = [("Closed off", 'closed'), ("Stairs at one end", 'one'), ("Stairs at both ends", 'two'), ("Ladder at one end", 'ladder'), ("Open", 'open')]


def walkway(v):
    """A raised walkway on legs (or on brackets from a wall), with rails and a way up."""
    H, W, L = v['H'], v['W'], v['L']
    style = v['style'] if v['style'] in ('steel', 'openwood', 'wood', 'concrete') else 'steel'
    kind = v['treads']
    wall = v['onwall']
    out = deck(0.0, L, -W / 2, W / 2, H, style, kind, legs=not wall)
    if wall:
        n = max(1, int(round(L / 1800.0)))
        for k in range(n + 1):
            x = 80.0 + (L - 160.0) * k / n
            n12_ = len(out)
            out.append(sq((x, W / 2 - 6.0, H - 190.0 - W * 0.8), (x, -W / 2 + 60.0, H - 185.0), 14.0, 70.0, 'steel'))
            out.append(box(x - 40.0, x + 40.0, W / 2 - 12.0, W / 2, H - 260.0 - W * 0.8, H - 2.0, 'steel'))
            PCE("Bracket", out[n12_:], n=X)
    e = 6.0 if style == 'steel' else 21.0 if style != 'concrete' else 70.0
    y0, y1 = -W / 2 + e, W / 2 - e
    ends = v['ends']
    n, r = steps_for(H, v['rise'])
    g = v['going']
    run = (n - 1) * g
    F = flight(n, r, g, W, style, kind)
    left, right = [(e, y1, H), (L - e, y1, H)], [(e, y0, H), (L - e, y0, H)]
    if ends in ('one', 'two'):
        out += moved(F, (-run, 0.0, 0.0))
        left = [(-run, y1, r), (0.0, y1, H)] + left[1:]
        right = [(-run, y0, r), (0.0, y0, H)] + right[1:]
        note_("%d steps, %.0f mm up and %.0f mm along each" % (n, r, g))
    if ends == 'two':
        out += turned_to(flight(n, r, g, W, style, kind) if KIT[0] else F, (L + run, 0.0, 0.0), 180.0)
        left = left[:-1] + [(L, y1, H), (L + run, y1, r)]
        right = right[:-1] + [(L, y0, H), (L + run, y0, r)]
    if ends == 'ladder':
        f = fixed_ladder(dict(v, W=min(450.0, W - 120.0), H=H, rung=300.0, off=0.0, top='up', cage=v['cage'], brackets=False, stile='flat'))[0][1]
        out += moved(f, (-28.0, 0.0, 0.0))
    if wall:
        out += rail(right, v['railkind'], v['railH'], drop=110.0, toe=v['toe'])
    else:
        for P in (left, right):
            out += rail(P, v['railkind'], v['railH'], drop=110.0, toe=v['toe'])
    close = []
    if ends == 'closed':
        close = [e, L - e]
    elif ends in ('one', 'ladder'):
        close = [L - e]
    for x in close:
        out += rail([(x, y0, H), (x, y1 if not wall else W / 2 - 30.0, H)], v['railkind'], v['railH'], drop=110.0, toe=v['toe'])
    if ends == 'ladder':
        for a, b in ((y0, -min(450.0, W - 120.0) / 2 - 8.0), (min(450.0, W - 120.0) / 2 + 8.0, y1)):
            if abs(b - a) > 120.0:
                out += rail([(e, a, H), (e, b, H)], v['railkind'], v['railH'], drop=110.0)
    return [("Walkway", [q for q in out if q])]


def handrail(v):
    """A handrail or railing: a straight length, or following the line you've drawn."""
    path = v.get('_path') or [(0.0, 0.0, 0.0), (v['L'], 0.0, 0.0)]
    kind = v['railkind'] if v['railkind'] != 'none' else 'tube'
    if KIT[0]:
        out = bent_rail(path, kind, v['railH'], v['postgap'], 0.0, v['toe'], v['feet'])
    else:
        out = rail(path, kind, v['railH'], gap=v['postgap'], drop=0.0, toe=v['toe'])
    done = []
    for p, _c in along(path, v['postgap']):
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 60.0 for q in done):
            done.append(p)
            if v['feet'] and not KIT[0]:
                out.append(box(p[0] - 65.0, p[0] + 65.0, p[1] - 65.0, p[1] + 65.0, p[2] - 0.0, p[2] + 14.0, 'timber' if kind in ('timber', 'spindle') else 'rail'))
    L = sum(v_len(v_sub(b, a)) for a, b in zip(path, path[1:]))
    note_("%.0f mm long, %d posts" % (L, len(done)))
    return [("Handrail", out)]


def wall_rail(v):
    """A handrail on brackets, for the wall beside a stair (rises by Height over its Length)."""
    L, H = v['L'], v['H0']
    a, b = (0.0, -75.0, v['railH']), (L, -75.0, H + v['railH'])
    d = v_norm(v_sub(b, a))
    wood = v['ladder_mat'] == 'wood'
    r = 25.0 if wood else 21.0
    out = [tube_path([(a[0] - 0.0, 0.0, a[2]), a, b, (b[0], 0.0, b[2])], r, 'timber' if wood else 'rail', 40.0)]
    n = max(1, int(round(L / 1200.0)))
    for k in range(n + 1):
        p = v_lerp(v_add(a, v_mul(d, 180.0)), v_sub(b, v_mul(d, 180.0)), k / n)
        out.append(tube_path([(p[0], 0.0, p[2] - 85.0), (p[0], -75.0, p[2] - 85.0), (p[0], -75.0, p[2] - 5.0)], 9.0, 'steel', 40.0))
        out.append(cyl((p[0], 0.0, p[2] - 85.0), (p[0], -9.0, p[2] - 85.0), 32.0, n=max(10, nr()), paint='steel', up0=X))
    return [("Wall handrail", PCE("Rail", out, n=Y, gap=5.0))]


def gate(v):
    """A self-closing gate for the head of a ladder or a gap in a rail."""
    W, h = v['W'], v['railH']
    out = [tube((0.0, 0.0, 0.0), (0.0, 0.0, h), 21.0, 'rail'), tube((W, 0.0, 0.0), (W, 0.0, h), 21.0, 'rail')]
    a, b = 55.0, W - 30.0
    out.append(tube_path([(a, 0.0, h * 0.45), (b, 0.0, h * 0.45), (b, 0.0, h - 30.0), (a, 0.0, h - 30.0), (a, 0.0, h * 0.45 + 1.5)], 16.0, 'yellow', 60.0))
    out.append(tube((a, 0.0, h * 0.45), (a, 0.0, h - 30.0), 16.0, 'yellow'))
    for z in (h * 0.55, h - 130.0):
        out.append(cyl((0.0, 0.0, z - 35.0), (0.0, 0.0, z + 35.0), 29.0, n=max(10, nr()), paint='steel', up0=X))
        out.append(sq((0.0, 0.0, z), (a, 0.0, z), 14.0, 26.0, 'steel'))
    out.append(sq((b, 18.0, h * 0.7), (W + 22.0, 18.0, h * 0.7), 10.0, 40.0, 'steel'))
    out.append(box(b - 12.0, b + 12.0, 0.0, 22.0, h * 0.7 - 20.0, h * 0.7 + 20.0, 'steel'))
    for x in (0.0, W):
        out.append(box(x - 60.0, x + 60.0, -60.0, 60.0, 0.0, 12.0, 'rail'))
    return [("Safety gate", PCE("Gate", out, n=Y, gap=85.0))]


# ---------------------------------------------------------------------------
# Scaffolding
# ---------------------------------------------------------------------------
BOARDS_ON = [("Every lift", 'all'), ("The top lift", 'top'), ("The top two", 'two'), ("None", 'none'), ("The lifts ticked on the Scaffolding page", 'pick')]
LOOKS = [("Steel tube and fittings", 'tube'), ("Old wooden poles, lashed", 'pole')]


def coupler(p, r, look):
    """What holds two tubes together: a steel fitting, or a lashing of rope on wooden poles."""
    if look == 'pole':
        return cyl((p[0], p[1], p[2] - 70.0), (p[0], p[1], p[2] + 70.0), r + 11.0, n=8, paint='rope', up0=X)
    return box_c(p, 2 * r + 24.0, 2 * r + 24.0, 78.0, 'fitting')


def scaffold_run(v, L, first=True, last=True, single=False, ladder=True, ends=(True, True)):
    """One straight run of scaffold along x from 0 to L. The building is on the +y side: the inside poles are at y = 0 and
    the outside ones at y = -width."""
    look = v['look']
    pole = look == 'pole'
    r = thk(55.0 if pole else 24.15)
    W = v['D']
    n = max(1, int(math.ceil(L / v['bay'] - 1e-6)))
    xs = [L * k / n for k in range(n + 1)]
    lifts, LH = int(v['lifts']), v['lift']
    up_ = 1150.0
    top = lifts * LH + (up_ if not pole or v['guard'] else 700.0)
    pt = 'timber' if pole else 'tube'
    sides = max(8, nr() // 2)
    c = lambda a, b, p=pt, rr=r: cyl(a, b, rr, n=sides, paint=p, up0=perp_up(v_norm(v_sub(b, a))))
    out = []
    rows = [-W] if single else [0.0, -W]
    base = 0.0
    for x in xs:
        for y in rows:
            h = top if y < 0 or single else lifts * LH + 120.0
            out.append(c((x, y, base), (x, y, h)))
            if not pole:
                out.append(box(x - 75.0, x + 75.0, y - 75.0, y + 75.0, 38.0, 46.0, 'fitting'))
                out.append(box(x - 225.0, x + 225.0, y - 112.0, y + 112.0, 0.0, 39.0, 'board'))
            else:
                out.append(cyl((x, y, 0.0), (x, y, 260.0), 190.0, n=12, paint='barrel', up0=X))
    q = r * 1.75                                            # tubes pass beside each other
    ext = 150.0
    x0, x1 = (-ext, L + ext)
    want = lifts_boarded(v)
    bw = 225.0
    nb = max(1, int((W - 2 * r - 20.0) / (bw + 6.0)))
    for k in range(1, lifts + 1):
        z = k * LH
        for y in rows:                                      # ledgers along, on the outside of the uprights
            yy = y - q if y < 0 else y + q
            out.append(c((x0, yy, z - 2 * q), (x1, yy, z - 2 * q)))
            for x in xs:
                out.append(coupler((x, (y + yy) / 2, z - 2 * q), r, look))
        tx = []
        for a, b in zip(xs, xs[1:]):
            tx += [a + q, (a + b) / 2.0]
        tx.append(xs[-1] - q)
        for x in tx:                                        # transoms across, on top of the ledgers
            out.append(c((x, -W - q - 130.0, z - q * 1.0), (x, (q + 130.0) if not single else 60.0 + v['wallin'], z - q * 1.0)))
        bz = z - q + r
        if k in want:
            j0 = min(nb, 2) if ladder and k <= lifts and nb >= 4 else 0       # room in the last bay for the ladder to come through
            span_y = nb * (bw + 6.0) - 6.0
            ys = -r - 12.0 - (W - 2 * r - 24.0 - span_y) / 2.0
            for j in range(nb):
                yb = ys - j * (bw + 6.0)
                cuts = [(-100.0, L + 100.0)]
                if ladder and j >= nb - j0:                 # the hole the ladder comes up through
                    hx = L - 220.0 - LH / math.tan(math.radians(75.0))
                    cuts = [(-100.0, hx - 330.0), (hx + 130.0, L + 100.0)]
                for c0, c1 in cuts:
                    if c1 - c0 > 150.0:
                        out.append(box(c0, c1, yb - bw, yb, bz - 5.0, bz + 34.0, 'board'))
            if v['guard']:
                for h in (470.0, 1000.0):
                    out.append(c((x0, -W + q, z + h), (x1, -W + q, z + h)))
                    for x in xs:
                        out.append(coupler((x, -W + q / 2, z + h), r, look))
                    for on, x in zip(ends, (xs[0], xs[-1])):
                        if on:
                            s = -1.0 if x == xs[0] else 1.0
                            zz = z + h + 2 * q * (1 if h > 500 else 1)
                            if zz < top - 5.0 and not single and k < lifts:
                                out.append(c((x + s * q, -W - q - 60.0, zz), (x + s * q, 130.0, zz)))
                if v['toe']:
                    out.append(box(-100.0, L + 100.0, -W + r * 0.85, -W + r + 35.0, bz + 30.0, bz + 255.0, 'board'))
    if v['bracing']:
        y = -W - q * 2.0
        z0, z1 = 250.0, lifts * LH - 2 * q
        span = min(L, max(v['bay'] * 1.0, (z1 - z0)))
        m = max(1, int(round(L / max(span, 1.0))))
        for k in range(m):                                  # the long diagonals on the face
            a, b = L * k / m, L * (k + 1) / m
            if (k % 2) == 1:
                a, b = b, a
            out.append(c((a, y, z0), (b, y, z1)))
            for (x, z) in ((a, z0), (b, z1)):
                out.append(cyl((x, y - r, z), (x, -W + 2.0, z), r * 1.05, n=8, paint='fitting' if not pole else 'rope', up0=X))
        if not single:
            for i, x in enumerate(xs):                      # and across, on every other pair
                if i % 2 == 0:
                    for k in range(lifts):
                        s = q if i < len(xs) - 1 else -q
                        a, b = (-W, 0.0) if k % 2 == 0 else (0.0, -W)
                        out.append(c((x - s, a, k * LH + 260.0), (x - s, b, (k + 1) * LH - 300.0)))
                        out += [cyl((x - s * 1.6, yy, zz), (x + 1.0, yy, zz), r * 1.05, n=8, paint='fitting' if not pole else 'rope', up0=Y) for yy, zz in ((a, k * LH + 260.0), (b, (k + 1) * LH - 300.0))]
    if ladder and v['ladderin'] and nb >= 4:
        for k in range(lifts):
            z0_, z1_ = k * LH + (34.0 - q + r if k else 0.0), (k + 1) * LH
            foot = xs[-1] - 220.0
            Lz = (z1_ - z0_ + 950.0) / math.sin(math.radians(75.0))
            f, _r = box_ladder(Lz, 360.0, 260.0, st=(24.0, 60.0), r=13.0, paint='ladder', feet=False)
            f = lean_to(f, 75.0)
            cy = -W + r + 40.0 + 190.0
            out += [so.mapped(lambda p, fx=foot, z_=z0_ - 3.0, c_=cy: (fx - p[0], c_ + p[1], z_ + p[2])) for so in f]
            zt = z1_ - 2 * q                                # tied to the outside tube, so it can't slip
            xt = foot - (zt - z0_) / math.tan(math.radians(75.0))
            out.append(tube((xt, -W - q, zt), (xt, cy - 160.0, zt), 16.0, 'rope'))
    return [s for s in out if s], top, xs


def scaffold(v, single=False):
    vv = dict(v)
    if v.get('kit'):
        out, top, xs = scaffold_kit(vv, v['L'], ladder=v['ladderin'] and not single)
        if single:
            out = [q for q in out if 'back panel' not in q[0] and 'end rail' not in q[0]]
    else:
        out, top, xs = scaffold_run(vv, v['L'], single=single, ladder=v['ladderin'])
    note_("%d bays, %d lifts, %.0f mm to the top boards" % (len(xs) - 1, int(v['lifts']), v['lifts'] * v['lift']))
    if single:
        note_("the building's wall is %.0f mm in from the poles" % v['D'])
    if v.get('kit'):
        kit_note(v, out)
        return out
    return [("Scaffold", out)]


def scaffold_round(v):
    """Scaffold all the way round a building: type the building's length and depth, wall to wall."""
    A, B, gp, W = v['bL'], v['bD'], v['gapw'], v['D']
    if v.get('kit'):
        a, b = A / 2.0, B / 2.0
        out, _runs = scaffold_outline(dict(v, offs=''), [(-a, -b), (a, -b), (a, b), (-a, b)])
        note_("round a building %.0f x %.0f mm, %.0f mm off its walls" % (A, B, gp))
        kit_note(v, out)
        return out
    out = []
    hx, hy = A / 2.0 + gp, B / 2.0 + gp
    # the long sides run right through the corners, the short ones fit between them
    f, _t, xs = scaffold_run(v, A + 2 * gp + 2 * W, ladder=v['ladderin'])
    out.append(("Scaffold front (separate)", moved(f, (-hx - W, -hy, 0.0))))
    f2, _t, _x = scaffold_run(v, A + 2 * gp + 2 * W, ladder=False)
    out.append(("Scaffold back (separate)", moved(turned_to(f2, (0, 0, 0), 180.0), (hx + W, hy, 0.0))))
    L2 = 2 * hy
    in_ = 170.0
    g3, _t, _x = scaffold_run(v, L2 - 2 * in_, ladder=False, ends=(False, False))
    out.append(("Scaffold side 1 (separate)", moved(turned_to(g3, (0, 0, 0), -90.0), (-hx, hy - in_, 0.0))))
    out.append(("Scaffold side 2 (separate)", moved(turned_to(g3, (0, 0, 0), 90.0), (hx, -hy + in_, 0.0))))
    note_("round a building %.0f x %.0f mm, %.0f mm off its walls" % (A, B, gp))
    note_("the building stands in the middle of it")
    return out


def lifts_boarded(v):
    """Which lifts have boards on: {1, 3...}."""
    n = int(v['lifts'])
    if v['boards'] == 'pick':
        out = set()
        for q in str(v.get('blifts') or '').replace(';', ',').split(','):
            try:
                out.add(int(float(q)))
            except ValueError:
                pass
        return {k for k in out if 1 <= k <= n}
    return {'all': set(range(1, n + 1)), 'top': {n}, 'two': {n, n - 1}, 'none': set()}.get(v['boards'], set()) & set(range(1, n + 1))


def flat_bar(a, b, r, paint):
    """A tube with eight sides, one of them flat to the front and one to the back, so a panel of them lies flat."""
    d = v_norm(v_sub(b, a))
    s = v_norm(v_cross(Y, d))
    k = r * math.tan(math.pi / 8.0)
    ring = [(r, k), (k, r), (-k, r), (-r, k), (-r, -k), (-k, -r), (k, -r), (r, -k)]      # (across, front to back)
    so = Solid(paint)
    A = [v_add(a, v_add(v_mul(s, p), v_mul(Y, q))) for p, q in ring]
    B = [v_add(b, v_add(v_mul(s, p), v_mul(Y, q))) for p, q in ring]
    so.add(list(reversed(A)))
    so.add(B)
    for i in range(8):
        j = (i + 1) % 8
        so.add([A[i], A[j], B[j], B[i]])
    return so.fix()


def scaffold_kit(v, L, tag="Scaffold ", ladder=True, ends=(True, True), ext=(150.0, 150.0)):
    """1.2: one straight run as flat pieces: front and back panels, a deck for each lift that sits on ledges inside them, rails for
    the ends and the ladders. Each lies flat to print; glue the decks between the panels. Laid out as scaffold_run is."""
    pole = v['look'] == 'pole'
    r = thk(55.0 if pole else 24.15)
    pt = 'timber' if pole else 'tube'
    W, LH, lifts = v['D'], v['lift'], int(v['lifts'])
    n = max(1, int(math.ceil(L / v['bay'] - 1e-6)))
    xs = [L * k / n for k in range(n + 1)]
    want = lifts_boarded(v)
    bt = max(38.0, WALL[0])                                 # the boards
    top = lifts * LH + (1150.0 if v['guard'] and lifts in want else 250.0)
    zl = lambda k: k * LH + 34.0 - bt - 3.0 * r             # the ledgers, so the boards come at the lift's height
    # as many bays to a section as will go in the longest piece
    each = max(1, int((max(v.get('maxlen') or 0.0, 1000.0) - 300.0) // (L / n))) if v.get('maxlen') else n
    secs = [(i, min(n, i + each)) for i in range(0, n, each)]
    ups_ = [0] + sorted(want)
    climbs = {b: a for a, b in zip(ups_, ups_[1:])}           # {the lift a ladder comes up to: where it starts}
    at_ = lambda a, b, z: L - 220.0 - (z - a * LH) / math.tan(math.radians(75.0))      # where along it is, at a height
    out = []
    many = len(secs) > 1
    bw, clear = 225.0, 8.0
    ya, yb = -W + r + clear, -r - clear                     # between the panels
    nb = max(1, int((yb - ya + 6.0) / (bw + 6.0)))
    for si, (i0, i1) in enumerate(secs):
        nm = lambda what: "%s%s%s (separate)" % (tag, what, " %d" % (si + 1) if many else "")
        first, last = i0 == 0, i1 == n
        x0 = -ext[0] if first else xs[i0] + r + 3.0
        x1 = L + ext[1] if last else xs[i1] + r
        posts = xs[i0 if first else i0 + 1:i1 + 1]
        for front in (True, False):
            y = -W if front else 0.0
            s = []
            h = top if front else lifts * LH + 150.0
            bar = lambda a, b, p=pt: s.append(flat_bar((a[0], y, a[1]), (b[0], y, b[1]), r, p))
            for x in posts:
                bar((x, 0.0), (x, h))
                s.append(box(x - 110.0, x + 110.0, y - r, y + r, 0.0, max(39.0, WALL[0]), 'board'))
            for k in range(1, lifts + 1):
                bar((x0, zl(k)), (x1, zl(k)))
                q = 1.0 if front else -1.0                  # the ledge the deck sits on: it prints upwards, with nothing under it to hold up
                y0_, y1_ = sorted((y + q * r * 0.9, y + q * (r + max(45.0, 2.0 * r))))
                s.append(box(x0 + 20.0, x1 - 20.0, y0_, y1_, zl(k) - r * 0.7, zl(k) + r, pt))
                if front and k in want and v['guard']:
                    for hh in (470.0, 1000.0):
                        bar((x0, k * LH + hh), (x1, k * LH + hh))
                if front and k in want and v['toe']:
                    s.append(box(x0, x1, y - r, y + r * 0.9, k * LH + 34.0, k * LH + 255.0, 'board'))
            if front and v['bracing']:
                m = max(1, int(round((x1 - x0) / max(v['bay'], lifts * LH - 300.0))))
                for j in range(m):
                    a, b = xs[i0] + (xs[i1] - xs[i0]) * j / m, xs[i0] + (xs[i1] - xs[i0]) * (j + 1) / m
                    if (j + si) % 2:
                        a, b = b, a
                    a, b = (max(min(q_, x1 - r), x0 + r) for q_ in (a, b))
                    bar((a, 260.0), (b, zl(lifts)))
            out.append((nm("front panel" if front else "back panel"), s))
        for k in range(1, lifts + 1):
            s = []
            bz = k * LH + 34.0 - bt                         # under the boards
            tx = [x for a, b in zip(xs[i0:i1], xs[i0 + 1:i1 + 1]) for x in (a + 2.2 * r, (a + b) / 2.0)] + [xs[i1] - 2.2 * r]
            lad_ = next(((a, b) for b, a in climbs.items() if a < k < b), None) if ladder and v['ladderin'] and nb >= 4 and last else None
            for x in tx:                                    # the cross tubes: square, so they sit flat on the ledges
                if lad_ and abs(x - at_(lad_[0], lad_[1], bz)) < 130.0 + r:
                    continue                                # a long ladder goes up past here
                s.append(box(x - r, x + r, ya, yb, bz - 2.0 * r, bz + (2.0 if k in want else 0.0), pt))
            if k in want:
                hole = ladder and v['ladderin'] and nb >= 4 and last
                e0, e1 = (x0 + 30.0 if first else xs[i0] + 4.0), (x1 - 30.0 if last else xs[i1] - 4.0)
                step_ = (yb - ya + 6.0) / nb
                cy_ = ya + max(45.0, 2.0 * r) + 206.0 + max(0.0, WALL[0] - 24.0)      # the middle of the ladder
                for j in range(nb):
                    b1 = yb - j * step_
                    cuts = [(e0, e1)]
                    if hole and b1 - step_ < cy_ + 206.0 + max(0.0, WALL[0] - 24.0):
                        hx = at_(climbs[k], k, k * LH)
                        cuts = [(e0, hx - 330.0), (hx + 130.0, e1)]
                    for c0, c1 in cuts:
                        if c1 - c0 > 120.0:
                            s.append(box(c0, c1, b1 - step_ + 6.0, b1, bz, bz + bt, 'board'))
                if step_ > 6.0:                             # a strip under the joints, so the boards are all one piece
                    for x in (e0 + 60.0, e1 - 60.0):
                        s.append(box(x - 40.0, x + 40.0, ya, yb, bz - r * 0.6, bz + 2.0, 'board'))
            else:
                for y in (ya + r, yb - r):                  # no boards: the cross tubes held together by one each side
                    s.append(box(tx[0], tx[-1], y - r, y + r, bz - 2.0 * r, bz, pt))
            out.append((nm("deck, lift %d" % k if k in want else "cross tubes, lift %d" % k), s))
            if k in want and v['guard']:
                for on, x, wh in ((ends[0] and first, xs[0], "left"), (ends[1] and last, xs[-1], "right")):
                    if on:
                        z0, z1 = k * LH + 34.0, k * LH + 1000.0 + r
                        s2 = [box(x - r, x + r, ya, yb, k * LH + hh - r, k * LH + hh + r, pt) for hh in (470.0, 1000.0)]
                        s2 += [box(x - r, x + r, y, y + 2 * r, z0, z1, pt) for y in (ya, yb - 2 * r)]
                        out.append((nm("%s end rail, lift %d" % (wh, k)), s2))
        if last and ladder and v['ladderin'] and nb >= 4:
            for q_, (k1, k) in enumerate(sorted(climbs.items())):
                z0_, z1_ = (k * LH + 34.0 if k else 0.0), k1 * LH
                f, _r = box_ladder((z1_ - z0_ + 950.0) / math.sin(math.radians(75.0)), 360.0, 260.0, st=(max(24.0, WALL[0]), 60.0), r=13.0,
                                   paint='ladder', feet=False)
                f = lean_to(f, 75.0)
                cy, foot = ya + max(45.0, 2.0 * r) + 26.0 + 180.0 + max(0.0, WALL[0] - 24.0), xs[-1] - 220.0
                out.append((nm("ladder %d" % (q_ + 1)), [so.mapped(lambda p, z_=z0_, c_=cy, fx=foot: (fx - p[0], c_ + p[1], z_ + p[2])) for so in f]))
    return out, top, xs


# ---- round any shape of building
def _turn(a, b):
    return a[0] * b[1] - a[1] * b[0]


def scaffold_sides(v, pts):
    """A run along each side of a building's outline pts [(x, y) mm, anticlockwise]: [(side number, where it starts, heading, length,
    (rail at the start, rail at the end))]. At a corner one run goes right through and the next one starts against it."""
    n = len(pts)
    off = set(int(q) for q in str(v.get('offs') or '').split(',') if q.strip().isdigit())
    gp, W, in_ = v['gapw'], v['D'], 170.0
    dirs = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        dirs.append(((b[0] - a[0]) / L, (b[1] - a[1]) / L))
    corner = []                                             # the outline moved out by the gap
    for i in range(n):
        d0, d1 = dirs[i - 1], dirs[i]
        n0, n1 = (d0[1], -d0[0]), (d1[1], -d1[0])
        c = 1.0 + n0[0] * n1[0] + n0[1] * n1[1]
        k = gp / max(c, 0.3)
        corner.append((pts[i][0] + (n0[0] + n1[0]) * k, pts[i][1] + (n0[1] + n1[1]) * k))
    out = []
    for i in range(n):
        if i in off:
            continue
        a, b = corner[i], corner[(i + 1) % n]
        d = dirs[i]
        L = (b[0] - a[0]) * d[0] + (b[1] - a[1]) * d[1]
        s0, s1 = 0.0, 0.0
        before, after = (i - 1) % n not in off, (i + 1) % n not in off
        t0 = math.atan2(_turn(dirs[i - 1], d), dirs[i - 1][0] * d[0] + dirs[i - 1][1] * d[1])
        d2 = dirs[(i + 1) % n]
        t1 = math.atan2(_turn(d, d2), d[0] * d2[0] + d[1] * d2[1])
        if after:
            s1 = W * math.tan(min(t1, 1.7) / 2.0) if t1 > 0 else -20.0
        if before:
            s0 = in_ + (max(0.0, W * math.tan(min(t0, 1.7) / 2.0) * math.cos(t0)) if t0 > 0 else W * max(math.sin(-t0), math.tan(-t0 / 2.0)))
        if L + s1 - s0 < 700.0:
            continue
        out.append((i, (a[0] + d[0] * s0, a[1] + d[1] * s0), math.degrees(math.atan2(d[1], d[0])), L + s1 - s0, (not before, not after)))
    return out


def side_name(d):
    a = d % 360.0
    return {0: "front", 1: "right side", 2: "back", 3: "left side"}[int(((a + 45.0) % 360.0) // 90.0)]


def scaffold_outline(v, pts):
    out = []
    runs = scaffold_sides(v, pts)
    if not runs:
        raise ValueError("Every side is switched off - tick one.")
    used = {}
    for q, (i, at, head, L, ends) in enumerate(runs):
        nm = side_name(head)
        used[nm] = used.get(nm, 0) + 1
        if sum(1 for r_ in runs if side_name(r_[2]) == nm) > 1:
            nm = "%s %d" % (nm, used[nm])
        lad = v['ladderin'] and q == 0
        if v.get('kit'):
            ex = (150.0 if ends[0] else 60.0, 150.0 if ends[1] else 60.0)
            gs, _t, _x = scaffold_kit(v, L, nm.capitalize() + ", ", ladder=lad, ends=ends, ext=ex)
            out += [(n_, turned_to(ss, (at[0], at[1], 0.0), head)) for n_, ss in gs]
        else:
            f, _t, _x = scaffold_run(v, L, ladder=lad, ends=ends)
            out.append(("Scaffold %s (separate)" % nm, turned_to(f, (at[0], at[1], 0.0), head)))
    return out, runs


def kit_note(v, gs):
    if not v.get('kit'):
        return
    note_("%d flat pieces to print and glue" % len(gs))
    big = 0.0
    for _n, ss in gs:
        lo, hi = _bbox([("", ss)])
        big = max(big, hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
    note_("the longest is %.0f mm (%.0f mm at 1:80)" % (big, big / 80.0))


HOUSE = [(-4000.0, -3000.0), (4000.0, -3000.0), (4000.0, 3000.0), (-4000.0, 3000.0)]


def foot_of(v):
    f = v.get('foot')
    if isinstance(f, dict) and len(f.get('pts') or []) >= 3:
        return [(float(p[0]), float(p[1])) for p in f['pts']]
    return HOUSE


def scaffold_picked(v):
    """1.2: scaffold round the building you've selected in the model (or a plain house until you do)."""
    out, runs = scaffold_outline(v, foot_of(v))
    n = int(v['lifts'])
    note_("%d side%s, %d lift%s, top boards %.0f mm up" % (len(runs), "" if len(runs) == 1 else "s", n, "" if n == 1 else "s", n * v['lift']))
    kit_note(v, out)
    if not v.get('foot'):
        note_("select your building, then click Fit it round what I've selected")
    return out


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


def building_outline(faces):
    """The outline of a building's walls on the ground, and how high they are: {'pts': [(x, y) mm] anticlockwise, 'z0', 'eaves'} -
    from its upright faces (so steps, roofs and gutters don't count), or the box round it if it has none."""
    allp = [p for f in faces for p in f]
    if not allp:
        return None
    up = []
    for f in faces:
        n = _newell(f)
        ln = v_len(n)
        zs = [p[2] for p in f]
        if ln > 1e-12 and abs(n[2]) < 0.2 * ln and max(zs) - min(zs) > 1.5:
            up.append((f, (n[0] / ln, n[1] / ln), min(zs), max(zs)))
    lo = [min(p[k] for p in allp) for k in range(3)]
    hi = [max(p[k] for p in allp) for k in range(3)]
    z0 = min([q[2] for q in up] or [lo[2]])
    up = [q for q in up if q[2] < z0 + 1.5] or up           # standing on the ground, not up on the roof (a chimney)
    box_ = [(lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1])]
    pts = None
    if up:
        # which way it's turned: the way most of its walls run
        turn = {}
        for f, nn, a, b in up:
            w = max(math.hypot(p[0] - q[0], p[1] - q[1]) for p in f for q in f[:1] + f[len(f) // 2:len(f) // 2 + 1])
            k = round(math.degrees(math.atan2(nn[1], nn[0])) % 90.0, 1) % 90.0
            turn[k] = turn.get(k, 0.0) + w * (b - a)
        ang = math.radians(max(turn, key=turn.get))
        c, s = math.cos(ang), math.sin(ang)
        T = lambda p: (p[0] * c + p[1] * s, -p[0] * s + p[1] * c)
        U = lambda p: (p[0] * c - p[1] * s, p[0] * s + p[1] * c)
        segs = []
        for f, _nn, _a, b in up:
            q = [T(p) for p in f]
            a_ = min(q)
            b_ = max(q)
            if math.hypot(b_[0] - a_[0], b_[1] - a_[1]) > 0.02:
                segs.append((a_, b_, b))
        pts = _trace(segs)
        if pts:
            pts = [U(p) for p in pts]
    if not pts:
        pts = box_
        segs = []
    # the eaves: the lowest of the walls' tops, side by side (a gable goes up past them)
    tops = []
    if segs:
        ps = [T(p) for p in pts]
        for i in range(len(ps)):
            a, b = ps[i], ps[(i + 1) % len(ps)]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 1.5:
                continue
            d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            best = None
            for p, q, zt in segs:
                m = ((p[0] + q[0]) / 2.0 - a[0], (p[1] + q[1]) / 2.0 - a[1])
                if abs(_turn(d, m)) < 0.5 and -0.3 < m[0] * d[0] + m[1] * d[1] < L + 0.3:
                    best = zt if best is None else max(best, zt)
            if best is not None:
                tops.append(best)
    eaves = min(tops) if tops else hi[2]
    return {'pts': [[round(p[0] * 1000.0, 1), round(p[1] * 1000.0, 1)] for p in pts], 'z0': z0 * 1000.0, 'eaves': (eaves - z0) * 1000.0,
            'top': (hi[2] - z0) * 1000.0}


def _trace(segs, step=0.1):
    """Walls as lines on squared paper, the outside flooded in, and the edge of what's left followed round: [(x, y)] m."""
    x0 = min(min(a[0], b[0]) for a, b, _z in segs) - 3 * step
    y0 = min(min(a[1], b[1]) for a, b, _z in segs) - 3 * step
    x1 = max(max(a[0], b[0]) for a, b, _z in segs) + 3 * step
    y1 = max(max(a[1], b[1]) for a, b, _z in segs) + 3 * step
    while (x1 - x0) * (y1 - y0) / step / step > 400000.0:
        step *= 1.4
    nx, ny = int((x1 - x0) / step) + 2, int((y1 - y0) / step) + 2
    wall = bytearray(nx * ny)
    for a, b, _z in segs:
        m = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step * 2.0))
        for k in range(m + 1):
            i = int((a[0] + (b[0] - a[0]) * k / m - x0) / step)
            j = int((a[1] + (b[1] - a[1]) * k / m - y0) / step)
            wall[j * nx + i] = 1
    # close small gaps between walls
    gap = [q for q in range(nx * ny) if not wall[q]]
    for q in gap:
        i, j = q % nx, q // nx
        if 2 < i < nx - 3 and 2 < j < ny - 3 and ((wall[q - 1] == 1 and wall[q + 1] == 1) or (wall[q - nx] == 1 and wall[q + nx] == 1)):
            wall[q] = 2
    out = bytearray(nx * ny)
    todo = [0]
    out[0] = 1
    while todo:
        q = todo.pop()
        i, j = q % nx, q // nx
        for r_, ok in ((q - 1, i > 0), (q + 1, i < nx - 1), (q - nx, j > 0), (q + nx, j < ny - 1)):
            if ok and not out[r_] and not wall[r_]:
                out[r_] = 1
                todo.append(r_)
    inside = lambda i, j: 0 <= i < nx and 0 <= j < ny and not out[j * nx + i]
    # the edges between in and out, joined up with the inside on the left
    nxt = {}
    for j in range(ny):
        for i in range(nx):
            if inside(i, j):
                if not inside(i, j - 1):
                    nxt.setdefault((i, j), []).append((i + 1, j))
                if not inside(i + 1, j):
                    nxt.setdefault((i + 1, j), []).append((i + 1, j + 1))
                if not inside(i, j + 1):
                    nxt.setdefault((i + 1, j + 1), []).append((i, j + 1))
                if not inside(i - 1, j):
                    nxt.setdefault((i, j + 1), []).append((i, j))
    best, area = None, 0.0
    while nxt:
        a = next(iter(nxt))
        lp, p = [a], a
        while True:
            q = nxt[p].pop()
            if not nxt[p]:
                del nxt[p]
            if q == a or q not in nxt:
                break
            lp.append(q)
            p = q
        s = sum(lp[k - 1][0] * lp[k][1] - lp[k][0] * lp[k - 1][1] for k in range(len(lp))) / 2.0
        if s > area:
            best, area = lp, s
    if not best or area * step * step < 1.0:
        return None
    pts = [(x0 + i * step, y0 + j * step) for i, j in best]
    pts = _corners(pts, 0.45)
    if len(pts) < 3:
        return None
    # squares are half a step out: put each side on the wall's own line
    n = len(pts)
    lines = []
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        far, how = None, None
        for p, q, _z in segs:
            l2 = math.hypot(q[0] - p[0], q[1] - p[1])
            e = ((q[0] - p[0]) / l2, (q[1] - p[1]) / l2)
            if abs(_turn(d, e)) > 0.12 or l2 < 0.3 * min(L, 3.0):
                continue
            o = _turn(d, (p[0] - a[0], p[1] - a[1]))        # minus = outside
            m = ((p[0] + q[0]) / 2.0 - a[0]) * d[0] + ((p[1] + q[1]) / 2.0 - a[1]) * d[1]
            if abs(o) < 0.55 and -0.2 < m < L + 0.2 and (far is None or o < far):
                far, how = o, (p, e if e[0] * d[0] + e[1] * d[1] > 0 else (-e[0], -e[1]))
        lines.append(how or (a, d))
    res = []
    for i in range(n):
        (p, d), (q, e) = lines[i - 1], lines[i]
        den = _turn(d, e)
        if abs(den) < 0.05:
            res.append(pts[i])
            continue
        t = _turn((q[0] - p[0], q[1] - p[1]), e) / den
        x = (p[0] + d[0] * t, p[1] + d[1] * t)
        res.append(x if math.hypot(x[0] - pts[i][0], x[1] - pts[i][1]) < 1.2 else pts[i])
    return res


def _corners(pts, tol):
    """A closed outline with only its real corners left: anything within tol of a straight side is part of it."""
    def rdp(ps):
        if len(ps) < 3:
            return ps
        a, b = ps[0], ps[-1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        k, far = 0, -1.0
        for i in range(1, len(ps) - 1):
            p = ps[i]
            d = abs(dx * (p[1] - a[1]) - dy * (p[0] - a[0])) / L if L > 1e-9 else math.hypot(p[0] - a[0], p[1] - a[1])
            if d > far:
                k, far = i, d
        return [a, b] if far <= tol else rdp(ps[:k + 1])[:-1] + rdp(ps[k:])
    # start from a real corner: the point furthest from the middle
    cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    s = max(range(len(pts)), key=lambda i: (pts[i][0] - cx) ** 2 + (pts[i][1] - cy) ** 2)
    ps = pts[s:] + pts[:s]
    h = max(range(len(ps)), key=lambda i: (ps[i][0] - ps[0][0]) ** 2 + (ps[i][1] - ps[0][1]) ** 2)
    out = rdp(ps[:h + 1])[:-1] + rdp(ps[h:] + ps[:1])[:-1]
    return out


def tower(v):
    """A scaffold tower on wheels."""
    L, W, H = v['L'], v['D'], v['H']
    r = thk(25.0)
    pt = 'alu'
    n = max(1, int(round(H / 2000.0)))
    F = H / n
    z0 = 260.0
    top = H + 1000.0
    out = []
    X_ = (0.0, L)
    Y_ = (-W / 2, W / 2)
    for x in X_:
        END = lambda q, x=x: PCE("End frame", q, n=X, gap=30.0, key='end%.0f' % x)
        for y in Y_:
            out.append(END(tube((x, y, z0 - 60.0), (x, y, top), r, pt)))
            out.append(END(tube((x, y, 150.0), (x, y, z0), r * 0.75, 'steel')))
            n13_ = len(out)
            out.append(cyl((x + 25.0, y - 24.0, 90.0), (x + 25.0, y + 24.0, 90.0), 90.0, n=max(12, nr()), paint='rubber', up0=X))
            out.append(cyl((x + 25.0, y - 34.0, 90.0), (x + 25.0, y + 34.0, 90.0), 22.0, n=10, paint='steel', up0=X))
            for s in (-1, 1):
                out.append(box(x - 12.0, x + 45.0, y + s * 31.0 - 4.0, y + s * 31.0 + 4.0, 68.0, 172.0, 'steel'))
            out.append(box(x - 30.0, x + 48.0, y - 38.0, y + 38.0, 158.0, 172.0, 'steel'))
            PCE("Wheel", out[n13_:], n=Y, gap=30.0)
        m = int((top - z0 - 60.0) / 480.0)
        for k in range(m + 1):
            z = z0 + 40.0 + k * (top - z0 - 90.0) / m
            out.append(END(tube((x, Y_[0], z), (x, Y_[1], z), r * 0.8, pt)))
        for y in (-W * 0.14, W * 0.14):                     # the climbing rungs' uprights
            out.append(END(tube((x, y, z0 + 38.0), (x, y, top - 48.0), r * 0.6, pt))) if x == 0.0 else None
    if True:
        k = 0
        z = z0 + 280.0
        while z < top - 100.0:
            out.append(PCE("End frame", tube((0.0, -W * 0.14, z), (0.0, W * 0.14, z), r * 0.6, pt), n=X, gap=30.0, key='end0'))
            z += 240.0
    SIDE = lambda y, q: PCE("Side frame", q, n=(0.0, 1.0 if y < 0 else -1.0, 0.0), gap=80.0, key='side%.0f' % y)
    if KIT[0]:                                              # uprights of its own, to glue beside the end frames'
        for y in Y_:
            out += SIDE(y, [tube((x, y, z0 + 5.0), (x, y, H + 975.0), r * 0.8, pt) for x in (2.2 * r, L - 2.2 * r)])
    for k in range(n):
        za, zb = z0 + 60.0 + k * F, z0 + k * F + F - 120.0
        for i, y in enumerate(Y_):
            s = 1 if i == 0 else -1
            a, b = (0.0, L) if (k + i) % 2 == 0 else (L, 0.0)
            o = s * r * 1.5
            out.append(SIDE(y, tube((a, y + o, za), (b, y + o, zb), r * 0.8, pt)))
            for x, z in ((a, za), (b, zb)):
                out.append(SIDE(y, box(x - 34.0, x + 34.0, *sorted((y - s * 8.0, y + o + s * 14.0)), z - 34.0, z + 34.0, 'fitting')))
    for y in Y_:
        for z in (z0 + 20.0, H - 60.0, H + 480.0, H + 960.0):
            out.append(SIDE(y, tube((0.0, y, z), (L, y, z), r * 0.8, pt)))
    b0 = W / 2.0 - 45.0
    gp = 620.0
    n14_ = len(out)
    hz = 620.0
    out.append(box(-40.0, L + 40.0, -b0, b0 - hz if W > 1000 else b0, H - 42.0, H, 'board'))
    if W > 1000:
        out.append(box(gp + 60.0, L + 40.0, b0 - hz - 2.0, b0, H - 42.0, H, 'board'))
        out.append(box(-40.0, 40.0, b0 - hz - 2.0, b0, H - 42.0, H, 'board'))
        a = math.radians(105.0)                             # the trapdoor, propped open
        fn = lambda p: (gp + 60.0 + p[0] * math.cos(a) - p[2] * math.sin(a), p[1], H - 12.0 + p[0] * math.sin(a) + p[2] * math.cos(a))
        out.append(box(-10.0, gp - 60.0, b0 - hz + 20.0, b0 - 20.0, -12.0, 12.0, 'board').mapped(fn))
        PCE("Trapdoor", out[-1])
    out.append(box(-30.0, -5.0, -W / 2 + 10.0, W / 2 - 10.0, H - 10.0, H + 150.0, 'board'))
    out.append(box(L + 5.0, L + 30.0, -W / 2 + 10.0, W / 2 - 10.0, H - 10.0, H + 150.0, 'board'))
    for y in Y_:
        s = 1 if y > 0 else -1
        out.append(box(-20.0, L + 20.0, *sorted((y - s * 50.0, y - s * 18.0)), H - 10.0, H + 150.0, 'board'))
    PCE("Deck", [so for so in out[n14_:] if so.tag is None], n=Z, gap=40.0)
    if v['stab']:
        for x in X_:
            for y in Y_:
                sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
                f = (x + sx * 700.0, y + sy * 1000.0, 20.0)
                out.append(tube((x, y, min(H - 200.0, 1900.0)), f, r * 0.85, pt))
                out.append(tube((x, y, 420.0), v_lerp(f, (x, y, min(H - 200.0, 1900.0)), 0.18), r * 0.7, pt))
                out.append(cyl((f[0], f[1], 0.0), (f[0], f[1], 40.0), 60.0, n=12, paint='rubber', up0=X))
                d_ = v_norm((f[0] - x, f[1] - y, 0.0))
                PCE("Outrigger", out[-3:], n=(-d_[1], d_[0], 0.0), gap=60.0)
    note_("%d lift%s, boards at %.0f mm" % (n, "" if n == 1 else "s", H))
    return [("Scaffold tower", [q for q in out if q])]


def trestles(v):
    """Painters' trestles or folding ones with boards across."""
    L, H, W = v['L'], v['H'], v['W']
    n = max(2, int(math.ceil(L / 2400.0)) + 1)
    out = []
    for k in range(n):
        x = 250.0 + (L - 500.0) * k / (n - 1)
        for s in (-1, 1):
            n15_ = len(out)
            for y in (-W / 2, W / 2):
                yf = y * 1.18
                out.append(sq((x + s * (60.0 + H * 0.22), yf, 0.0), (x + s * 18.0, y, H - 2.0), 40.0, 60.0, 'timber'))
            for q in (0.22, 0.5, 0.78):
                z = H * q
                w = W / 2 * (1.18 - 0.18 * q)
                out.append(sq((x + s * (18.0 + (42.0 + H * 0.22) * (1 - q)), -w - 10.0, z), (x + s * (18.0 + (42.0 + H * 0.22) * (1 - q)), w + 10.0, z), 26.0, 55.0, 'timber'))
            nt_ = v_norm((H, 0.0, s * (42.0 + H * 0.22)))
            PCE("Trestle side", out[n15_:], n=nt_, gap=40.0, key='tr%d%d' % (k, s))
        out.append(box(x - 55.0, x + 55.0, -W / 2 - 40.0, W / 2 + 40.0, H - 60.0, H, 'timber'))
        PCE("Trestle top", out[-1])
        for y in (-W / 2 * 1.08, W / 2 * 1.08):
            zz = H * 0.36
            q = 18.0 + (42.0 + H * 0.22) * 0.64
            out.append(sq((x - q, y, zz), (x + q, y, zz), 8.0, 22.0, 'steel'))
            PCE("Stay", out[-1], n=Y)
    m = max(1, int((W + 80.0) / 231.0))
    y0 = -(m * 231.0 - 6.0) / 2
    out += PCE("Boards", [box(0.0, L, y0 + 231.0 * k, y0 + 231.0 * k + (232.0 if KIT[0] and k < m - 1 else 225.0), H - 3.0, H + 36.0 + (k % 2) * (1.0 if KIT[0] else 0.0), 'board') for k in range(m)], n=Z)
    note_("%d trestles, %d boards" % (n, m))
    return [("Trestles and boards", out)]


def board_stack(v):
    """A stack of scaffold boards on bearers."""
    L = v['L']
    n, m = int(v['count']), 3
    out = [box(x - 45.0, x + 45.0, -m * 116.0, m * 116.0, 0.0, 75.0, 'timber') for x in (L * 0.18, L * 0.5, L * 0.82)]
    import random as _r
    R = _r.Random(7)
    k = 0
    z = 73.0
    while k < n:
        for j in range(m):
            if k >= n:
                break
            dx = R.uniform(-55.0, 55.0)
            y = -m * 114.0 + j * 229.0
            out.append(box(dx, L + dx, y, y + 225.0, z, z + 40.0, 'board'))
            for x in (dx, L + dx - 45.0):
                out.append(box(x - 2.0, x + 47.0, y - 1.5, y + 226.5, z + 3.0, z + 37.0, 'fitting'))
            k += 1
        z += 38.0
    PCE("Boards", [q for q in out if q], mode='stand')
    return [("Stack of scaffold boards", out)]


def tube_rack(v):
    """Scaffold tubes in a stillage."""
    L = v['L']
    n = int(v['count'])
    out = []
    W, H = 800.0, 720.0
    r = thk(24.15)
    for x in (L * 0.2, L * 0.8):
        for y in (-W / 2, W / 2):
            out.append(box(x - 35.0, x + 35.0, y - 35.0, y + 35.0, 0.0, H, 'steel'))
        out.append(box(x - 35.0, x + 35.0, -W / 2, W / 2, 80.0, 160.0, 'steel'))
    for y in (-W / 2, W / 2):
        out.append(box(L * 0.2, L * 0.8, y - 20.0, y + 20.0, 90.0, 150.0, 'steel'))
    import random as _r
    R = _r.Random(3)
    per = int((W - 80.0) / (1.86 * r))
    k = row = 0
    while k < n:
        m = per - (row % 2)
        z = 158.0 + r + row * 1.6 * r
        if z > H - 30.0:
            break
        for j in range(m):
            if k >= n:
                break
            dx = R.uniform(-90.0, 90.0)
            y = -(m - 1) * 0.93 * r + j * 1.86 * r
            out.append(cyl((dx, y, z), (L + dx, y, z), r, n=12, paint='tube', up0=Z))
            k += 1
        row += 1
    note_("%d tubes" % k)
    PCE("Rack", [q for q in out if q], mode='stand')
    return [("Rack of scaffold tubes", out)]


def roof_edge(v):
    """Guard rails and a toe board clamped along the edge of a flat roof."""
    L = v['L']
    n = max(1, int(round(L / 2000.0)))
    out = []
    R_ = lambda q: PCE("Rail", q, n=Y, gap=80.0, key='rail')
    for k in range(n + 1):
        x = 60.0 + (L - 120.0) * k / n
        out.append(R_(tube((x, 0.0, 0.0), (x, 0.0, 1150.0), 24.15, 'tube')))
        n16_ = len(out)
        out.append(tube((x, 0.0, 60.0), (x, 1500.0, 60.0), 24.15, 'tube'))
        out.append(tube((x, 0.0, 900.0), (x, 1100.0, 70.0), 24.15, 'tube'))
        out.append(box(x - 170.0, x + 170.0, 1250.0, 1560.0, 0.0, 120.0, 'concrete'))
        PCE("Arm and weight", out[n16_:], n=X, gap=160.0)
        out.append(box(x - 60.0, x + 60.0, -60.0, 60.0, 0.0, 14.0, 'fitting'))
        R_(out[-1])
        out += R_([coupler((x, -20.0, z), 24.15, 'tube') for z in (520.0, 1050.0)])
    for z in (520.0, 1050.0):
        out.append(R_(tube((0.0, -46.0, z), (L, -46.0, z), 24.15, 'tube')))
    out.append(R_(box(0.0, L, 18.0, 56.0, 0.0, 225.0, 'board')))
    return [("Roof edge rail", out)]


# ---------------------------------------------------------------------------
# What can be changed. Each item shows only the ones that change it, and remembers its own.
# ---------------------------------------------------------------------------
# key: (label, lowest, highest, unit, step, tip)
SIZES = {
    'H': ("Height to climb", 200.0, 60000.0, MM, 50.0, "From the ground to the top step, the landing or the deck."),
    'H0': ("Rises by", 0.0, 30000.0, MM, 50.0, "How much higher the far end is. 0 is level."),
    'L': ("Length", 200.0, 100000.0, MM, 100.0, "How long it is."),
    'W': ("Width", 150.0, 12000.0, MM, 50.0, "How wide it is, over all."),
    'D': ("Depth", 80.0, 6000.0, MM, 25.0, "Front to back (on a walkway or scaffold: how wide the deck is)."),
    'R': ("Radius", 300.0, 30000.0, MM, 50.0, "From the middle to the outside."),
    'lean': ("Lean (from the ground)", 45.0, 90.0, " deg", 1.0, "How steeply it leans. 75 is the safe angle for a ladder; 90 stands straight up."),
    'pitch': ("Roof slope", 10.0, 70.0, " deg", 1.0, "The slope of the roof it lies on."),
    'steep': ("Steepness", 50.0, 80.0, " deg", 1.0, "How steep it is. A stair is about 35, a ship's ladder 60 to 70."),
    'over': ("Goes on above the top by", 0.0, 3000.0, MM, 50.0, "How far the ladder sticks up past the height you climb to. About 1 m is safe."),
    'rung': ("Rungs apart", 150.0, 500.0, MM, 5.0, "From one rung (or tread) to the next. Usually 250 to 300."),
    'between': ("Steps between landings, at most", 4.0, 200.0, "", 1.0, "It gets a landing after this many. 16 to 18 is usual, 200 for no landings."),
    'gapt': ("Gap to the tank", 0.0, 1000.0, MM, 10.0, "Between the tank and the stair."),
    'off': ("Stands off the wall by", 80.0, 1500.0, MM, 10.0, "From the wall to the middle of the ladder. 200 leaves room for your toes."),
    'wallT': ("Wall to go over is", 100.0, 5000.0, MM, 50.0, "How thick the parapet or bund wall is."),
    'down': ("Down the back by", 200.0, 20000.0, MM, 50.0, "How far down the other side the back ladder goes."),
    'rise': ("Each step up, about", 100.0, 300.0, MM, 5.0, "It's altered a touch so the steps all come out the same. 170 to 190 is usual."),
    'going': ("Each step along", 150.0, 600.0, MM, 5.0, "From one step's front edge to the next. 250 to 300 is usual."),
    'srise': ("Each step up", 80.0, 500.0, MM, 5.0, "From one step to the next."),
    'nsteps': ("Number of steps", 1.0, 80.0, "", 1.0, "How many steps."),
    'landing': ("Landing", 600.0, 6000.0, MM, 50.0, "How long the landing is (never less than the stair's width where it turns)."),
    'split': ("Landing how far up", 15.0, 85.0, " %", 5.0, "50 puts it half way."),
    'well': ("Gap between the flights", 0.0, 3000.0, MM, 10.0, "The gap up the middle where the stair doubles back."),
    'topL': ("Platform at the top", 0.0, 20000.0, MM, 100.0, "How long a platform to put at the top. 0 for none."),
    'railH': ("Handrail height", 500.0, 1600.0, MM, 25.0, "Up from the front of the steps or the deck. 900 to 1100 is usual."),
    'postgap': ("Posts apart", 300.0, 4000.0, MM, 50.0, "The most there is between posts."),
    'turn': ("Turns through", 90.0, 1080.0, " deg", 15.0, "How far round it goes. 360 is once round."),
    'quarter': ("Top landing", 30.0, 180.0, " deg", 5.0, "How much of the circle the top landing fills."),
    'storey': ("Floor to floor", 1800.0, 6000.0, MM, 50.0, "The height from one floor to the next."),
    'floors': ("Floors", 1.0, 12.0, "", 1.0, "How many floors it serves."),
    'first': ("First floor up", 1500.0, 8000.0, MM, 50.0, "How high the lowest landing is."),
    'ladoff': ("Ladder stops short of the ground by", 0.0, 4000.0, MM, 50.0, "So nobody can get up from the street."),
    'slope1': ("Slope: 1 in", 2.0, 30.0, "", 1.0, "1 in 12 is easy with a barrow, 1 in 8 is a platform end."),
    'span': ("Bridge, end to end", 2000.0, 60000.0, MM, 100.0, "Between the two landings, measured across the tracks. About 7.5 m clears two tracks, 14.5 m four (UK)."),
    'bay': ("Uprights apart, at most", 800.0, 3000.0, MM, 50.0, "2100 is usual."),
    'lift': ("Each lift", 1200.0, 3000.0, MM, 50.0, "From one deck to the next. 2000 is usual."),
    'lifts': ("Lifts", 1.0, 15.0, "", 1.0, "How many decks high."),
    'wallin': ("Goes into the wall by", 0.0, 300.0, MM, 10.0, "How far the cross tubes go into the brickwork."),
    'bL': ("Building's length", 1000.0, 60000.0, MM, 100.0, "Wall to wall, along the front."),
    'bD': ("Building's depth", 1000.0, 60000.0, MM, 100.0, "Wall to wall, front to back."),
    'gapw': ("Gap to the walls", 50.0, 1500.0, MM, 10.0, "Between the building and the inside poles."),
    'splay': ("Lower steps stick out more", 0.0, 60.0, " %", 5.0, "Each step down comes out this much further."),
    'maxlen': ("Longest piece", 3000.0, 60000.0, MM, 500.0, "Longer panels are cut into sections at the uprights. 16000 is 200 mm printed at 1:80."),
    'count': ("How many", 1.0, 200.0, "", 1.0, "How many are in it."),
}
WHOLE = ('nsteps', 'between', 'floors', 'lifts', 'count', 'slope1', 'lean', 'pitch', 'steep', 'split', 'turn', 'quarter', 'splay')
MATS = [("Aluminium / steel", 'metal'), ("Wood", 'wood')]
CHOICES = {
    'shape': ("Shape", SHAPES, "Which way the stair goes from the bottom step."),
    'style': ("Made of", STYLES, "What the stair is made of."),
    'treads': ("Treads and decks", TREADS, "What you walk on, on a steel stair. Open grating has a lot more faces."),
    'railkind': ("Handrail", RAIL_KINDS, "The kind of handrail."),
    'sides_on': ("Handrail on", SIDES_, "Which side, going up."),
    'sides_on2': ("Handrail on", [("The outside", 'out'), ("Both sides", 'both')], "Most have one on the outside only, as the tank's on the other side."),
    'top': ("At the top", TOPS, "What the ladder does when it gets there."),
    'stile': ("Sides", [("Flat bars", 'flat'), ("Round tube", 'tube')], "The two long sides of the ladder."),
    'ladder_mat': ("Made of", MATS, "What it's made of."),
    'sections': ("Sections", [("Two", 2), ("Three", 3)], "How many ladders slide up one another."),
    'hanger': ("Sides", [("Plates", 'plate'), ("Bars", 'bar')], "What the steps hang from."),
    'spiral': ("Style", [("Plain steel", 'steel'), ("Ornate cast iron", 'iron')], "Plain and modern, or Victorian."),
    'hand': ("Winds up to the", [("Left", 'left'), ("Right", 'right')], "Which way round it goes as you climb."),
    'front': ("Shape", [("Straight", 'straight'), ("Straight, with side walls", 'walls'), ("Steps on three sides", 'three'), ("Half round", 'round')], "The shape of the steps."),
    'fb': ("Style", FB_STYLES, "The kind of bridge."),
    'ways': ("Stairs go", WAYS, "Which way the stairs go down from each end."),
    'ends': ("Ends", ENDS, "How you get on to it."),
    'boards': ("Boards on", BOARDS_ON, "Which lifts have boards."),
    'look': ("Kind", LOOKS, "Steel tube, or wooden poles lashed with rope as it was up to the 1920s or so."),
    'hold': ("Rail to hold", [("None", 0), ("One side", 1), ("Both sides", 2)], "A rail to steady yourself."),
}
TICKS = {
    'former': ("Make a former to bend it on", "The hoops (or a spiral's rail) are laid out flat. This makes a block the right shape to bend them on."),
    'cage': ("Safety hoops", "Hoops round the ladder from about 2.3 m up."),
    'brackets': ("Brackets to the wall", "Brackets holding it to the wall every couple of metres."),
    'backopen': ("Open at the back of the platform", "Leaves out the rail along the back, to walk on to a roof."),
    'backing': ("Put a bit of wall behind", "Joins the irons together so they print as one. Without it each one's a piece of its own to push into your wall."),
    'stagger': ("Staggered, left and right", "Alternate steps to each side, as in a manhole."),
    'tank': ("Put the tank in", "The round tank it goes on."),
    'toprail': ("Rail round the top of the tank", "A handrail round the edge of the tank's roof, open where the stair gets there."),
    'ladderin': ("Ladder", "The ladder up to it."),
    'back': ("Solid back", "A plate behind the steps."),
    'grabs': ("Grab rails", "A rail each side to pull yourself up with."),
    'bentover': ("Bent over at the top", "The sides curve over on to the wagon's roof."),
    'endopen': ("Open at the end", "Leaves the end of the platform open to step off."),
    'topclosed': ("Rail across the end of the platform", "Closes off the far end of the top platform."),
    'paddle': ("Paddle treads (one foot each)", "Alternate half treads, to go up steeper in less room."),
    'doors': ("Open at each floor", "Leaves out the rail at each floor's landing, for the doors."),
    'legs': ("Legs", "Legs down to the ground."),
    'piers': ("Middle pier", "A pier half way."),
    'flatsides': ("Bridge sides as separate pieces", "The floor and the two sides apart, so each prints lying flat."),
    'onwall': ("On brackets from a wall", "No legs: it's held out from a wall on its left side, with a rail on the outside only."),
    'toe': ("Toe boards", "A board along the edge so nothing gets kicked off."),
    'guard': ("Guard rails", "Two rails along the outside at each boarded lift."),
    'bracing': ("Bracing", "The long diagonals that stop it falling over sideways."),
    'stab': ("Stabiliser legs", "The splayed legs that stop it tipping."),
    'feet': ("Foot plates", "A plate under each post."),
    'kit': ("In flat pieces to print and glue", "Ticked: one side carries the steps and platform, the other side is on its own and so is each cross, every one with a flat face to print on. Unticked: all in one."),
}
OPT_DEF = dict(between=16.0, gapt=80.0, sides_on2='out', toprail=True, H=3000.0, H0=0.0, L=3000.0, W=900.0, D=900.0, R=1500.0, lean=75.0, pitch=40.0, steep=65.0, over=900.0, rung=280.0, off=200.0, wallT=600.0,
               down=1200.0, rise=185.0, going=260.0, srise=200.0, nsteps=3.0, landing=1000.0, split=50.0, well=100.0, topL=0.0, railH=1000.0, postgap=1500.0,
               turn=360.0, quarter=70.0, storey=3000.0, floors=3.0, first=3600.0, ladoff=2300.0, slope1=8.0, span=7500.0, bay=2100.0, lift=2000.0,
               lifts=3.0, wallin=100.0, bL=8000.0, bD=6000.0, gapw=250.0, splay=0.0, count=24.0,
               shape='straight', style='steel', treads='plate', railkind='tube', sides_on='both', top='up', stile='flat', ladder_mat='metal', sections=2,
               hanger='plate', spiral='steel', hand='left', front='straight', fb='lattice', ways='same', ends='closed', boards='all', look='tube', hold=0,
               cage=False, brackets=True, backopen=True, backing=False, stagger=False, tank=True, ladderin=True, back=False, grabs=False, bentover=True,
               endopen=True, topclosed=True, paddle=False, doors=True, legs=True, piers=False, flatsides=True, onwall=False, toe=False, guard=True,
               bracing=True, stab=True, feet=True, kit=True, former=False, maxlen=16000.0, blifts='', foot=None, offs='')

ST_ = ['H', 'W', 'shape', 'rise', 'going', 'landing', 'split', 'well', 'topL', 'topclosed', 'railkind', 'railH', 'sides_on']
SC_ = ['lifts', 'lift', 'bay', 'D', 'boards', 'guard', 'toe', 'bracing', 'ladderin']


def _of(f, **kw):
    return lambda v: f(v, **kw)


# (name, key, builder, what can be changed, what it starts at)
CATALOGUE_X = [
    ("Ladders", [
        ("Wooden pole ladder", 'poleladder', pole_ladder, ['H', 'W', 'lean', 'over', 'rung'], dict(H=4000.0, W=420.0, rung=230.0)),
        ("Aluminium ladder", 'aliladder', ali_ladder, ['H', 'W', 'lean', 'over', 'rung'], dict(H=3500.0, W=400.0)),
        ("Extension ladder", 'extladder', extension_ladder, ['H', 'W', 'lean', 'over', 'sections', 'rung', 'ladder_mat'], dict(H=6000.0, W=420.0)),
        ("Step ladder (wooden)", 'stepwood', step_ladder, ['H', 'W', 'rung', 'ladder_mat'], dict(H=1700.0, W=400.0, rung=240.0, ladder_mat='wood')),
        ("Step ladder (aluminium)", 'stepali', step_ladder, ['H', 'W', 'rung', 'ladder_mat'], dict(H=1700.0, W=400.0, rung=240.0)),
        ("Platform steps, with a rail", 'stephigh', _of(step_ladder, high=True), ['H', 'W', 'rung', 'ladder_mat'], dict(H=1450.0, W=430.0, rung=240.0)),
        ("Orchard ladder", 'fruit', fruit_ladder, ['H', 'W', 'rung'], dict(H=3000.0, W=900.0, rung=300.0)),
        ("Library ladder", 'library', library_ladder, ['H', 'W', 'lean', 'rung'], dict(H=2500.0, W=450.0, lean=74.0, rung=270.0)),
        ("Roof ladder", 'roofladder', roof_ladder, ['L', 'W', 'pitch', 'rung', 'ladder_mat'], dict(L=4500.0, W=380.0)),
    ]),
    ("Fixed ladders", [
        ("Wall ladder", 'wall', fixed_ladder, ['H', 'W', 'off', 'rung', 'top', 'stile', 'cage', 'brackets', 'wallT', 'down', 'L', 'D', 'treads', 'railkind', 'backopen'], dict(H=4000.0, W=400.0, rung=300.0)),
        ("Ladder with safety hoops", 'hoops', fixed_ladder, ['H', 'W', 'off', 'rung', 'top', 'stile', 'cage', 'brackets', 'wallT', 'down', 'L', 'D', 'treads', 'railkind', 'backopen'], dict(H=6000.0, W=420.0, rung=300.0, cage=True)),
        ("Ladder curving over on to a roof", 'overtop', fixed_ladder, ['H', 'W', 'off', 'rung', 'top', 'cage', 'brackets', 'wallT', 'down', 'L', 'D', 'treads', 'railkind', 'backopen'], dict(H=5000.0, W=420.0, rung=300.0, top='over', cage=True)),
        ("Ladder up and over a wall", 'overwall', fixed_ladder, ['H', 'W', 'off', 'rung', 'top', 'stile', 'cage', 'brackets', 'wallT', 'down', 'L', 'D', 'treads', 'railkind', 'backopen'], dict(H=3600.0, W=450.0, rung=300.0, top='wall')),
        ("Ladder to a platform", 'toplat', fixed_ladder, ['H', 'W', 'off', 'rung', 'L', 'D', 'top', 'stile', 'cage', 'brackets', 'treads', 'railkind', 'backopen', 'wallT', 'down'], dict(H=4500.0, W=420.0, rung=300.0, top='platform', cage=True, L=1500.0, D=1300.0)),
        ("Step irons", 'irons', step_irons, ['H', 'W', 'rung', 'stagger', 'backing'], dict(H=3000.0, W=300.0, rung=300.0, backing=True)),
        ("Tank walkway and ladder", 'tankring', tank_ring, ['R', 'H', 'D', 'tank', 'ladderin', 'cage', 'railkind'], dict(R=2200.0, H=6000.0, D=700.0, cage=True)),
        ("Stair round a tank", 'tankstair', tank_stair, ['R', 'H', 'W', 'hand', 'rise', 'going', 'between', 'landing', 'topL', 'gapt', 'treads', 'railkind', 'railH', 'sides_on2', 'topclosed', 'toprail', 'brackets', 'tank'],
         dict(hand='right', R=3000.0, H=6000.0, W=700.0, rise=195.0, going=235.0, landing=900.0, topL=1100.0, railkind='tube')),
    ]),
    ("Engines & rolling stock", [
        ("Loco cab steps", 'cabsteps', cab_steps, ['nsteps', 'srise', 'W', 'D', 'splay', 'hanger', 'back', 'grabs'], dict(nsteps=3.0, srise=330.0, W=480.0, D=170.0)),
        ("Loco steps with grab rails", 'cabgrabs', cab_steps, ['nsteps', 'srise', 'W', 'D', 'splay', 'hanger', 'back', 'grabs'], dict(nsteps=3.0, srise=330.0, W=480.0, D=170.0, grabs=True)),
        ("Wagon ladder", 'wagonladder', wagon_ladder, ['H', 'W', 'rung', 'bentover'], dict(H=2400.0, W=380.0, rung=300.0)),
        ("Portable carriage steps", 'boxsteps', box_steps, ['nsteps', 'srise', 'going', 'W', 'hold'], dict(nsteps=3.0, srise=200.0, going=250.0, W=650.0, hold=1)),
        ("Wheeled platform steps", 'wheeled', wheeled_steps, ['H', 'W', 'L', 'rise', 'going', 'treads', 'railkind', 'endopen'], dict(H=1500.0, W=750.0, L=900.0, rise=215.0, going=230.0)),
        ("Carriage cleaning platform", 'cleaning', walkway, ['H', 'W', 'L', 'ends', 'style', 'treads', 'railkind', 'railH', 'rise', 'going', 'toe', 'cage'], dict(H=1150.0, W=1100.0, L=12000.0, ends='two', style='openwood', railkind='tube', treads='plank')),
    ]),
    ("Stairs", [
        ("Steel stair", 'steelstair', stair, ['H', 'W', 'shape', 'treads'] + ST_[3:] + ['style'], dict(H=2600.0, W=900.0, style='steel', rise=195.0, going=250.0)),
        ("Steel stair, doubles back", 'steelback', stair, ['H', 'W', 'shape', 'treads'] + ST_[3:] + ['style'], dict(H=3200.0, W=1000.0, style='steel', shape='uleft', treads='grating', topL=1200.0)),
        ("Timber stair, closed", 'woodstair', stair, ST_ + ['style'], dict(H=2600.0, W=900.0, style='wood', railkind='spindle', going=230.0, railH=900.0)),
        ("Timber stair, open treads", 'openstair', stair, ST_ + ['style'], dict(H=2600.0, W=900.0, style='openwood', railkind='timber', going=250.0)),
        ("Signal box steps", 'boxstair', stair, ST_ + ['style'], dict(H=3000.0, W=850.0, style='openwood', railkind='timber', going=240.0, topL=1000.0, shape='straight', topclosed=True)),
        ("Turning stair", 'turnstair', stair, ST_ + ['style'], dict(H=2700.0, W=900.0, style='wood', railkind='spindle', shape='left', going=230.0, railH=900.0)),
        ("Concrete stair", 'concstair', stair, ST_ + ['style'], dict(H=2700.0, W=1200.0, style='concrete', shape='landing', railkind='tube2', going=280.0, rise=170.0)),
        ("Stone steps", 'stonestair', stair, ST_ + ['style'], dict(H=1500.0, W=1500.0, style='stone', railkind='iron', going=300.0, rise=165.0)),
        ("Brick steps", 'brickstair', stair, ST_ + ['style'], dict(H=1200.0, W=1200.0, style='brick', railkind='iron', going=300.0, rise=170.0)),
        ("Spiral stair", 'spiral', spiral, ['H', 'R', 'turn', 'srise', 'quarter', 'hand', 'spiral'], dict(H=2900.0, R=850.0, srise=205.0)),
        ("Cast iron spiral stair", 'ironspiral', spiral, ['H', 'R', 'turn', 'srise', 'quarter', 'hand', 'spiral'], dict(H=3200.0, R=900.0, srise=205.0, spiral='iron')),
        ("Ship's ladder", 'ships', ships_ladder, ['H', 'W', 'steep', 'srise', 'ladder_mat', 'sides_on', 'paddle'], dict(H=2400.0, W=650.0, srise=230.0)),
        ("Paddle stairs", 'paddle', ships_ladder, ['H', 'W', 'steep', 'srise', 'ladder_mat', 'sides_on', 'paddle'], dict(H=2500.0, W=620.0, srise=215.0, ladder_mat='wood', paddle=True, steep=60.0)),
        ("Escalator", 'escalator', escalator, ['H', 'W', 'railkind'], dict(H=4000.0, W=1400.0, railkind='glass')),
    ]),
    ("Outside steps", [
        ("Fire escape", 'fireescape', fire_escape, ['floors', 'storey', 'first', 'W', 'rise', 'going', 'treads', 'railkind', 'ladderin', 'ladoff'], dict(W=700.0, rise=205.0, going=210.0, railkind='iron')),
        ("Outside staircase", 'stairtower', stair_tower, ['floors', 'storey', 'W', 'landing', 'rise', 'going', 'treads', 'railkind', 'doors'], dict(W=1000.0, floors=3.0, railkind='bars')),
        ("Entrance steps", 'entrance', entrance_steps, ['nsteps', 'srise', 'going', 'W', 'D', 'front', 'railkind', 'railH'], dict(nsteps=4.0, srise=165.0, going=300.0, W=1500.0, D=900.0, railkind='iron')),
        ("Entrance steps, side walls", 'entrwalls', entrance_steps, ['nsteps', 'srise', 'going', 'W', 'D', 'front', 'railkind', 'railH'], dict(nsteps=5.0, srise=165.0, going=300.0, W=1800.0, D=900.0, front='walls', railkind='none')),
        ("Half round steps", 'entrround', entrance_steps, ['nsteps', 'srise', 'going', 'W', 'D', 'front', 'railkind', 'railH'], dict(nsteps=3.0, srise=160.0, going=300.0, W=1800.0, D=900.0, front='round', railkind='none')),
        ("Sleeper steps up a bank", 'sleepers', sleeper_steps, ['nsteps', 'srise', 'going', 'W', 'railkind', 'sides_on', 'railH'], dict(nsteps=14.0, srise=180.0, going=330.0, W=1300.0, railkind='timber', sides_on='right')),
        ("Ramp", 'ramp', ramp, ['H', 'W', 'slope1', 'topL', 'style', 'treads', 'railkind', 'sides_on', 'railH'], dict(H=900.0, W=1500.0, style='concrete', railkind='tube2', topL=1500.0)),
    ]),
    ("Over the tracks", [
        ("Footbridge, steel lattice", 'fblattice', footbridge, ['span', 'H', 'W', 'ways', 'rise', 'going', 'fb', 'treads', 'legs', 'flatsides'], dict(H=5000.0, W=1900.0, rise=165.0, going=280.0, treads='plank')),
        ("Footbridge, plate girder", 'fbplate', footbridge, ['span', 'H', 'W', 'ways', 'rise', 'going', 'fb', 'treads', 'legs', 'flatsides'], dict(H=5000.0, W=1900.0, rise=165.0, going=280.0, fb='plate', treads='plank', ways='opp')),
        ("Footbridge, concrete", 'fbconc', footbridge, ['span', 'H', 'W', 'ways', 'rise', 'going', 'fb', 'treads', 'legs', 'flatsides'], dict(H=5200.0, W=2100.0, rise=165.0, going=290.0, fb='concrete')),
        ("Footbridge, timber", 'fbtimber', footbridge, ['span', 'H', 'W', 'ways', 'rise', 'going', 'fb', 'treads', 'legs', 'flatsides'], dict(H=5000.0, W=1700.0, rise=175.0, going=260.0, fb='timber', ways='on', span=5500.0)),
        ("Footbridge, modern", 'fbmodern', footbridge, ['span', 'H', 'W', 'ways', 'rise', 'going', 'fb', 'treads', 'legs', 'flatsides'], dict(H=5600.0, W=2200.0, rise=160.0, going=300.0, fb='modern', ways='both', span=14500.0)),
        ("Step-over for pipes", 'stepover', crossover, ['H', 'W', 'L', 'rise', 'going', 'style', 'treads', 'railkind', 'railH'], dict(H=1000.0, W=800.0, L=1200.0, rise=200.0, going=230.0)),
    ]),
    ("Scaffolding", [
        ("Scaffold, straight run", 'scaffold', scaffold, ['L'] + SC_ + ['look'], dict(L=8400.0, D=1300.0, toe=True)),
        ("Scaffold round my building", 'scafpick', scaffold_picked, ['gapw'] + SC_ + ['look'], dict(D=1300.0, lifts=2.0, toe=True)),
        ("Scaffold round a building (type its size)", 'scafround', scaffold_round, ['bL', 'bD', 'gapw'] + SC_ + ['look'], dict(D=1300.0, lifts=2.0, toe=True)),
        ("Scaffold into the wall (one row)", 'putlog', _of(scaffold, single=True), ['L'] + SC_[:-1] + ['wallin', 'look'], dict(L=6300.0, D=1200.0, lifts=2.0, toe=True, bracing=True, ladderin=False)),
        ("Old wooden pole scaffold", 'polescaf', scaffold, ['L'] + SC_ + ['look'], dict(L=7200.0, D=1500.0, bay=2400.0, lift=1650.0, look='pole', guard=False)),
        ("Scaffold tower on wheels", 'tower', tower, ['H', 'L', 'D', 'stab'], dict(H=4000.0, L=2500.0, D=1350.0)),
        ("Trestles and boards", 'trestles', trestles, ['L', 'H', 'W'], dict(L=3900.0, H=1200.0, W=620.0)),
        ("Roof edge rail", 'roofedge', roof_edge, ['L'], dict(L=6000.0)),
        ("Stack of scaffold boards", 'boardstack', board_stack, ['L', 'count'], dict(L=3900.0)),
        ("Rack of scaffold tubes", 'tuberack', tube_rack, ['L', 'count'], dict(L=4000.0, count=60.0)),
    ]),
    ("Walkways & rails", [
        ("Raised walkway", 'walkway', walkway, ['H', 'W', 'L', 'ends', 'style', 'treads', 'railkind', 'railH', 'rise', 'going', 'toe', 'onwall', 'cage'], dict(H=2600.0, W=900.0, L=6000.0, ends='one', treads='grating', toe=True)),
        ("Walkway on a wall", 'wallwalk', walkway, ['H', 'W', 'L', 'ends', 'style', 'treads', 'railkind', 'railH', 'rise', 'going', 'toe', 'onwall', 'cage'], dict(H=3000.0, W=800.0, L=6000.0, ends='ladder', onwall=True, toe=True, cage=True)),
        ("Tube handrail", 'hrtube', handrail, ['L', 'railH', 'postgap', 'railkind', 'toe', 'feet'], dict(L=6000.0, railkind='tube')),
        ("Ball stanchion handrail", 'hrball', handrail, ['L', 'railH', 'postgap', 'railkind', 'toe', 'feet'], dict(L=6000.0, railkind='ball', feet=False)),
        ("Iron railings", 'hriron', handrail, ['L', 'railH', 'postgap', 'railkind', 'toe', 'feet'], dict(L=4500.0, railkind='iron', feet=False)),
        ("Timber handrail", 'hrwood', handrail, ['L', 'railH', 'postgap', 'railkind', 'toe', 'feet'], dict(L=5000.0, railkind='timber', feet=False)),
        ("Handrail on a wall", 'wallrail', wall_rail, ['L', 'H0', 'railH', 'ladder_mat'], dict(L=3000.0, H0=2000.0, railH=950.0, ladder_mat='wood')),
        ("Safety gate", 'gate', gate, ['W', 'railH'], dict(W=750.0, railH=1050.0)),
    ]),
]
SCAF_KINDS = ('scafpick', 'scaffold', 'scafround', 'polescaf')
SCAF_SORTS = [("Round the building I've selected", 'scafpick'), ("Along a wall (a straight run)", 'scaffold'),
              ("Round a building, typing its size", 'scafround'), ("Along a wall, old wooden poles", 'polescaf')]
CATALOGUE = [(c, [(n, k, f) for n, k, f, _p, _d in items]) for c, items in CATALOGUE_X]
ITEM_KEYS = {k: list(p) for _c, items in CATALOGUE_X for _n, k, _f, p, _d in items}
ITEM_DEF = {k: dict(OPT_DEF, **d) for _c, items in CATALOGUE_X for _n, k, _f, _p, d in items}
FOLLOWS = ('hrtube', 'hrball', 'hriron', 'hrwood')          # these can follow a line with corners in it
ORIGIN_BACK = ('wall', 'hoops', 'overtop', 'overwall', 'toplat', 'fireescape', 'irons')


# ---------------------------------------------------------------------------
# Flat pieces to print and glue (1.2): one side with the steps and platform on it, the other side, and each cross as a piece of its own
# ---------------------------------------------------------------------------
def _span_of(so, k):
    q = [p[k] for f, _c in so.faces for p in f]
    return min(q), max(q)


def y_limit(so, lo, hi):
    """A solid with whatever goes past lo or hi (front to back) flattened off there."""
    out = Solid(so.paint)
    for f, c in so.faces:
        q = []
        for p in f:
            p = (p[0], min(max(p[1], lo), hi), p[2])
            if not q or v_len(v_sub(p, q[-1])) > 1e-6:
                q.append(p)
        while len(q) > 1 and v_len(v_sub(q[0], q[-1])) < 1e-6:
            q.pop()
        if len(q) >= 3 and v_len(_newell(q)) > 1e-6:
            out.add(q, c)
    return out


def _reach(so, end, to):
    """A solid with one end (front or back) moved out to where it's to be glued."""
    out = so.mapped(lambda p: (p[0], to, p[2]) if abs(p[1] - end) < 2.0 else p)
    return out


def _to_face(so, plane, s):
    """A part of one side, moved so its outside face is on the side's own flat face. Round ones get a flat along them. s: -1 or 1."""
    a, b = _span_of(so, 1)
    outer = b if s > 0 else a
    flat = False
    for f, _c in so.faces:
        if all(abs(p[1] - outer) < 0.5 for p in f):
            flat = True
            break
    d = plane - outer + (0.0 if flat else s * 0.14 * (b - a))
    so = moved([so], (0.0, d, 0.0))[0]
    return so if flat else y_limit(so, -1e9 if s > 0 else plane, plane if s > 0 else 1e9)


def flat_sides(name, sols, deck_apart=False):
    """[(piece name, solids)] for something with two sides and steps or decks between them, going along x."""
    sols = [so for so in sols if so is not None and so.faces]
    S = [(so, _span_of(so, 0), _span_of(so, 1), _span_of(so, 2)) for so in sols]
    lo, hi = min(q[2][0] for q in S), max(q[2][1] for q in S)
    W, mid = hi - lo, (lo + hi) / 2.0
    side = {-1: [], 1: []}
    between = []
    for q in S:
        a, b = q[2]
        if b < mid - 0.12 * W:
            side[-1].append(q)
        elif a > mid + 0.12 * W:
            side[1].append(q)
        else:
            between.append(q)
    if not side[-1] or not side[1]:
        return [(name, sols)]
    plane = {}
    for s in (-1, 1):                                       # the side's own face: where most of it is
        by = {}
        for so, _x, y, _z in side[s]:
            outer = y[1] if s > 0 else y[0]
            for f, _c in so.faces:
                if all(abs(p[1] - outer) < 0.5 for p in f):
                    k = round(outer / 2.0)
                    by[k] = by.get(k, 0.0) + v_len(_newell(f)) / 2.0
        plane[s] = max(by, key=by.get) * 2.0 if by else (hi if s > 0 else lo)
    done = {-1: [], 1: []}
    for s in (-1, 1):
        for so, _x, y, _z in side[s]:
            if (y[0] if s > 0 else -y[1]) > s * plane[s] - 2.5:
                continue                                    # a flange turned outwards: the side couldn't lie flat on it
            done[s].append(_to_face(so, plane[s], s))
    # what goes across: the crosses and end rails as panels of their own, everything else on the first side
    cross, stay = {}, []
    for q in between:
        so, x, y, z = q
        thin = x[1] - x[0] < 160.0
        slant = thin and z[1] - z[0] > 280.0 and (y[1] - y[0]) > 0.35 * W
        railing = thin and so.paint == 'rail' and (y[1] - y[0]) > 0.35 * W
        if slant or railing:
            c = (x[0] + x[1]) / 2.0
            k = next((k_ for k_ in cross if abs(k_[0] - c) < 90.0 and k_[1] == railing), None)
            cross.setdefault(k or (c, railing), []).append(q)
        else:
            stay.append(q)
    for (c, railing), qs in cross.items():                  # a bar across in the same place goes with its cross
        if railing:
            continue
        z0, z1 = min(q[3][0] for q in qs), max(q[3][1] for q in qs)
        for q in list(stay):
            if q[1][1] - q[1][0] < 160.0 and abs((q[1][0] + q[1][1]) / 2.0 - c) < 90.0 and z0 - 160.0 < q[3][0] and q[3][1] < z1 - 100.0:
                stay.remove(q)
                qs.append(q)
    inner = {}
    boxes = {s: [(_span_of(so, 0), _span_of(so, 1), _span_of(so, 2), so.paint == 'rail') for so in done[s]] for s in (-1, 1)}

    def room(s, x, z, gap=1.5, rails=False):
        """How far across you can go before you meet that side, for something at x and z."""
        lim = plane[s]
        for bx, by, bz, israil in boxes[s]:
            if israil and not rails:
                continue
            if bx[0] < x[1] - 2.0 and bx[1] > x[0] + 2.0 and bz[0] < z[1] - 2.0 and bz[1] > z[0] + 2.0:
                lim = min(lim, by[0]) if s > 0 else max(lim, by[1])
        return lim - s * gap
    main, deck_ = done[-1], []
    zd = max([q[3][1] for q in stay if q[1][1] - q[1][0] > 0.0] or [0.0])
    top_ = [q[1] for q in stay if q[3][1] > zd - 10.0]
    dx0, dx1 = (min(q[0] for q in top_), max(q[1] for q in top_)) if top_ else (0.0, 0.0)
    for so, x, y, z in stay:
        flat_deck = deck_apart and dx0 - 5.0 <= x[0] and x[1] <= dx1 + 5.0 and z[1] > zd - 260.0 and z[0] > zd - 420.0
        a = room(-1, x, z) if flat_deck else plane[-1]
        i_, o_ = room(-1, x, z, -3.0), room(1, x, z)
        if i_ < plane[-1] + 4.0 and y[1] - y[0] > 0.4 * W:  # past the end of the string: line up with the others
            i_ = max([room(-1, q[1], q[3], -3.0) for q in stay if q[2][1] - q[2][0] > 0.4 * W])
        if not flat_deck and y[1] - y[0] > 0.4 * W and y[0] > i_:
            so = _reach(so, y[0], i_)
        if y[1] - y[0] > 0.4 * W and y[1] < o_ - 1.0 and o_ - y[1] < 0.2 * W and not flat_deck:
            so = _reach(so, y[1], o_)
        so = y_limit(so, a, o_)
        (deck_ if flat_deck else main).append(so)
    out = [("%s - side with the steps (separate)" % name if not deck_apart else "%s - one side (separate)" % name, main),
           ("%s - other side (separate)" % name, done[1])]
    if deck_:                                               # two bearers along under it, so the planks are all one piece
        b_ = [[_span_of(so, k) for so in deck_] for k in range(3)]
        x0, x1 = min(q[0] for q in b_[0]), max(q[1] for q in b_[0])
        y0, y1 = max(q[0] for q in b_[1]), min(q[1] for q in b_[1])
        zt = max(q[1] for q in b_[2])
        t = max(q[1] - q[0] for q, z in zip(b_[2], b_[2]) if q[1] > zt - 6.0 and q[1] - q[0] < 100.0) if any(q[1] > zt - 6.0 and q[1] - q[0] < 100.0 for q in b_[2]) else 40.0
        w_ = max(60.0, WALL[0], 2.0 * THICK[0])
        if y1 - y0 > 3.0 * w_:
            deck_ += [box(x0 + 2.0, x1 - 2.0, y, y + w_, zt - t - w_, zt - t + 3.0, deck_[0].paint) for y in (y0 + 30.0, y1 - 30.0 - w_)]
        out.append(("%s - deck (separate)" % name, deck_))
    many = {}
    for (c, railing), qs in sorted(cross.items(), key=lambda q: q[0][0]):
        t = max(28.0, 2.0 * THICK[0], WALL[0])
        x0, x1 = c - t / 2.0, c + t / 2.0
        z0, z1 = min(q[3][0] for q in qs), max(q[3][1] for q in qs)
        ya, yb = room(-1, (x0, x1), (z0, z1), rails=railing), room(1, (x0, x1), (z0, z1), rails=railing)
        bits = []
        for so, x, _y, _z in qs:                            # all the same thickness, side by side, so it lies flat both ways
            wd = max(x[1] - x[0], 1e-6)
            so = so.mapped(lambda p, x_=x[0], w=wd: (x0 + (p[0] - x_) / w * t, p[1], p[2]))
            bits.append(y_limit(so, ya, yb))
        u = max(45.0, 2.0 * THICK[0], WALL[0])
        pt = 'rail' if railing else qs[0][0].paint
        for y in ((ya, ya + u), (yb - u, yb)):
            bits.append(box(x0, x1, y[0], y[1], z0, z1, pt))
        nm = "end rail" if railing else "back cross" if len([k for k in cross if not k[1]]) == 1 else "cross"
        many[nm] = many.get(nm, 0) + 1
        out.append(("%s - %s%s (separate)" % (name, nm, " %d" % many[nm] if many[nm] > 1 or sum(1 for k in cross if k[1] == railing) > 1 else ""), bits))
    return out


SIDED = {'wheeled': False, 'boxsteps': False, 'ships': False, 'paddle': False, 'cleaning': True, 'walkway': True, 'stepover': False}


def can_flat(kind, v):
    """Whether this item can be made in flat pieces as it's set now: False, or how."""
    f = BUILDERS.get(kind)
    if kind in SCAF_KINDS or kind == 'putlog':
        return 'scaf'
    fn = getattr(f, 'base_', f)
    if fn is stair and v.get('style') not in ('stone', 'brick', 'concrete') and v.get('shape') in ('straight', 'landing'):
        return 'deck' if v.get('topL', 0.0) > 2500.0 else 'steps'
    if fn is escalator:
        return 'steps'
    if fn in (wheeled_steps, box_steps, ships_ladder, crossover):
        return 'steps' if v.get('style') != 'concrete' else False
    if fn is walkway and not v.get('onwall') and v.get('style') != 'concrete' and v.get('ends') != 'ladder':
        return 'deck'
    return False


def shown_keys(kind, v):
    """The sizes and choices that change this item as it's set now."""
    ks = list(ITEM_KEYS.get(kind, []))
    how = can_flat(kind, v)
    if how:
        if how == 'scaf' and v.get('kit'):
            ks.append('maxlen')
    if v.get('kit') and ((v.get('cage') and 'cage' in ks and (kind != 'tankring' or v.get('ladderin')) and (v.get('ends') == 'ladder' or 'ends' not in ks)) or kind in ('spiral', 'ironspiral')):
        ks.append('former')
    off = set()
    if 'shape' in ks:
        sh = v.get('shape')
        if sh in ('straight', 'landing'):
            off |= {'split', 'well'}
        if sh == 'straight':
            off.add('landing')
        if sh in ('left', 'right'):
            off |= {'well', 'landing'}
        if v.get('topL', 0.0) <= 50.0:
            off.add('topclosed')
        if v.get('style') != 'steel':
            off.add('treads')
        elif 'treads' not in ks:
            ks.append('treads')
    if 'top' in ks:
        t = v.get('top')
        if t != 'wall':
            off |= {'wallT', 'down'}
        if t != 'platform':
            off |= {'L', 'D', 'railkind', 'backopen'}
        if t not in ('platform', 'wall'):
            off.add('treads')
        if t == 'over':
            off.add('stile')
    if kind in ('walkway', 'wallwalk', 'cleaning', 'ramp', 'stepover') and v.get('style') != 'steel':
        off.add('treads')
    if kind in ('walkway', 'wallwalk', 'cleaning'):
        if v.get('ends') not in ('one', 'two'):
            off |= {'rise', 'going'}
        if v.get('ends') != 'ladder':
            off.add('cage')
    if 'railH' in ks and v.get('railkind') == 'none':
        off.add('railH')
    if kind in ('entrance', 'entrwalls', 'entrround') and v.get('front') in ('walls', 'round'):
        off |= {'railkind', 'railH'}
    if kind == 'fireescape' and not v.get('ladderin'):
        off.add('ladoff')
    if 'fb' in ks and v.get('fb') in ('concrete', 'timber'):
        off.add('treads')
    if kind == 'tankring' and not v.get('ladderin'):
        off.add('cage')
    if kind == 'tankstair' and v.get('kit'):
        ks.append('maxlen')
    return [k for k in ks if k not in off]


def _bbox(groups):
    lo, hi = [1e18] * 3, [-1e18] * 3
    for _n, sols in groups:
        for so in sols:
            for pts, _pk in so.faces:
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
            for pts, _pk in so.faces:
                for p in pts:
                    for i in range(3):
                        lo[i] = min(lo[i], p[i])
                        hi[i] = max(hi[i], p[i])
    max_len = max(1.0, max(hi[i] - lo[i] for i in range(3)) / (45.0 if fine else 16.0))
    budget = [45000 if fine else 5000]                               # small triangles we may cut big faces into (keeps it quick)
    for _n, sols in groups:
        for so in sols:
            for pts, pk in so.faces:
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


PIECES = [False]                                                    # it comes as more than one piece


def drawn(so):
    return so.faces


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
    return square_up([so.mapped(lambda p: (v_dot(p, ex), v_dot(p, ey), v_dot(p, ez))) for so in sols])


def square_up(sols):
    """A piece that's already lying down, turned round so its length is along x."""
    ex, ey, ez = X, Y, Z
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
            for pts, pk in so.faces:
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
    base = "Eddy - Ladders " + name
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
FIRST = 'wall'

DEFAULTS = {'part': FIRST, 'items': {}, 'c_steel': 'grey', 'c_rail': 'same', 'c_timber': 'brown', 'c_stone': 'sand', 'c_brick': 'red',
            'paint': True, 'how': 'fdm', 'show': 'built', 'tunit': 1.0, 'pscale': 0.0, 'tlines': 1.0, 'tlayers': 2.0, 'rmm': 0.5, 'nozzle': 0.4, 'layerh': 0.2, 'min_high': 0.0, 'min_rod': 0.0, 'min_wall': 0.0, 'sides': 16, 'smooth': 1.0, 'size_pct': 100.0, 'one_group': True, 'separate': True}

# Thicken to print: the scale it's for, and how thick the thinnest part prints
PRINT_SCALES = [("No - as thin as real", 0.0), ("1:80", 80.0), ("OO 1:76", 76.2), ("HO 1:87", 87.0), ("TT 1:120", 120.0), ("N 1:148", 148.0),
                ("N 1:160", 160.0), ("Z 1:220", 220.0), ("O 1:43.5", 43.5), ("O 1:48", 48.0), ("S 1:64", 64.0), ("Gauge 1 1:32", 32.0), ("G 1:22.5", 22.5),
                ("My own thickness", -1.0)]
BUILTIN_PRESETS = {
    "Diesel loco - three cab steps": dict(part='cabsteps', items={'cabsteps': dict(nsteps=3.0, srise=330.0, W=480.0, D=170.0)}),
    "Steam loco - two steps, bar hangers": dict(part='cabsteps', items={'cabsteps': dict(nsteps=2.0, srise=380.0, W=380.0, D=230.0, hanger='bar', splay=10.0)}),
    "Water tower ladder, hoops and rails over the top": dict(part='overtop', items={'overtop': dict(H=7000.0, top='over', cage=True)}),
    "Village station footbridge, two tracks": dict(part='fblattice', items={'fblattice': dict(span=7500.0, H=4900.0, W=1700.0, ways='same')}, c_steel='green'),
    "Big station footbridge, four tracks": dict(part='fbplate', items={'fbplate': dict(span=14500.0, H=5000.0, W=2400.0, ways='opp')}, c_steel='maroon'),
    "Foot crossing bridge, one track, timber": dict(part='fbtimber', items={'fbtimber': dict(span=4500.0, H=4900.0, W=1500.0, ways='on')}),
    "House being built, scaffold all round": dict(part='scafround', items={'scafround': dict(bL=9000.0, bD=7000.0, lifts=2.0, lift=2000.0)}),
    "Fine detail (big scales)": dict(min_rod=0.0, min_wall=0.0, sides=24),
}

INFO_TEXT = (
    "<b>Pick</b> something from the pictures on the left, then type its sizes on the <b>Sizes</b> page. <b>Build it up</b> puts "
    "it in the model: at the start of a selected line, going the way the line goes, or else in the middle.<br>"
    "<b>Save measuring</b>: draw a line in your model where it's to go (up a wall, along a platform, across the tracks), select it "
    "and click <b>Take the size from my line</b>.<br>"
    "<b>Handrails follow your line</b>: draw a line with as many corners and slopes as you like, click it, then Build it up.<br>"
    "Everything is built <b>full size</b> (real mm). Scale Studio takes it down to your scale.<br>"
    "<b>Thin parts</b>: rungs and handrails are only 20 to 50 mm thick in real life. For small scales choose yours in <b>Thicken to print</b> on the Sizes page "
    "(it's on the Scaffolding page too).<br>"
)

EDDY_TIPS = {
    "Steelwork": "The colour of anything steel or iron: ladders, stairs, bridges and brackets.",
    "Handrails": "The colour of steel handrails. Pick yellow for a modern works.",
    "Timber": "The colour of wooden ladders, stairs, handrails and planks. (Scaffold boards keep their own colour.)",
    "Stone": "Stone steps, copings and treads.",
    "Brick": "Brick steps and side walls.",
    "Size (all over)": "Makes the whole item bigger or smaller than the sizes typed (100% = as typed).",
    "Paint the parts": "Gives the faces their colours (a material for each).",
    "Thicken thin rods to at least": "The thinnest a rung, tube or rail may be (real mm). 0 = as real. Try 40 for OO, 20 for O.",
    "Thicken plates and boards to at least": "The thinnest a tread, plate, board or stair side may be (real mm). 0 = as real. Try 40 for OO, 20 for O.",
    "Roundness": "How many flat sides round things have. More is rounder but heavier for IngeTrazo.",
    "Take the size from my line": "Select a line you've drawn first. A line going up sets the height; a level one sets the length. A sloping one sets both on a stair.",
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
    out['steel'] = ("Steelwork", st)
    out['rail'] = ("Handrails", _pick(RAILS_, v.get('c_rail'), None) or st)
    lift = lambda c: tuple(int(x + (255 - x) * 0.16) for x in c)
    out['tread'] = ("Treads", lift(st))
    out['timber'] = ("Timber", _pick(TIMBERS, v.get('c_timber'), PAINT['timber'][1]))
    out['stone'] = ("Stone", _pick(STONES, v.get('c_stone'), PAINT['stone'][1]))
    out['brick'] = ("Brick", _pick(BRICKS_, v.get('c_brick'), PAINT['brick'][1]))
    return out


def item_values(kind, v):
    """This item's own sizes and choices, as typed, over the ones it starts with."""
    d = dict(ITEM_DEF.get(kind, OPT_DEF))
    mine = (v.get('items') or {}).get(kind) or {}
    d.update({k: mine[k] for k in mine if k in OPT_DEF})
    if v.get('_path'):
        d['_path'] = v['_path']
    if v.get('how'):
        d['kit'] = v['how'] == 'fdm'                                # in flat pieces, or all in one
    return d


def build_part(kind, v):
    """One item: [(group name, [solids in mm])], standing on the ground. Pieces to print apart have '(separate)' in their names."""
    s = max(0.05, float(v.get('size_pct', 100.0)) / 100.0)
    THICK[0] = max(0.0, float(v.get('min_rod', 0.0))) / 2.0 / s
    WALL[0] = max(0.0, float(v.get('min_wall', 0.0))) / s
    HIGH[0] = max(0.0, float(v.get('min_high', 0.0))) / s if v.get('how') != 'resin' else 0.0
    SIDES[0] = max(8, int(v.get('sides', 16)))
    SMOOTH[0] = float(v.get('smooth', 1.0))
    del NOTES[:]
    f = BUILDERS.get(kind) or BUILDERS[FIRST]
    iv = item_values(kind, v)
    lay = bool(v.get('lay')) and v.get('how') != 'resin'
    how = can_flat(kind, iv) if v.get('separate', True) or lay else False
    f0 = getattr(f, 'base_', f)
    kit = lay and (not how or f0 is handrail)
    iv['kit'] = bool(iv.get('kit')) and bool(how) and not v.get('_path')
    KIT[0], SPLIT[0] = kit, kit and (f0 in (fire_escape, stair_tower) or (f0 is walkway and iv.get('ends') in ('one', 'two'))
                                     or (f0 is stair and iv.get('shape') not in ('straight', 'landing')))
    try:
        got = f(iv)
        if kit and f0 is not footbridge:
            got = kit_pieces([so for _n, ss in got for so in ss])
    finally:
        KIT[0], SPLIT[0] = False, False
    groups = [(n, [so for so in ss if so is not None and so.faces]) for n, ss in got]
    if iv['kit'] and how in ('steps', 'deck'):
        groups = [q for n, ss in groups for q in flat_sides(n, ss, how == 'deck')]
        note_("%d flat pieces to print and glue" % len(groups))
    groups = [(n, ss) for n, ss in groups if ss]
    if not v.get('_path'):
        lo, _hi = _bbox(groups)
        if abs(lo[2]) > 1e-6:
            groups = [(n, moved(ss, (0.0, 0.0, -lo[2]))) for n, ss in groups]
    PIECES[0] = v.get('how') != 'resin'
    if lay:
        groups = in_rows([(n, ss if n.startswith('Former') else settle(ss)) for n, ss in (groups if kit else sides_down(groups))])
        if kit and len(groups) > 1:
            note_("%d flat pieces to glue" % sum(1 for n, _s in groups if not n.startswith("Former")))
    elif len(groups) > 1 and not v.get('separate', True):
        groups = [(PART_NAMES.get(kind, kind), [so for _n, ss in groups for so in ss])]
    if abs(s - 1.0) > 1e-6:
        groups = [(n, scaled(ss, s)) for n, ss in groups]
    return groups


def part_thumbnail(kind, v, size=96):
    """A little shaded picture of an item, for the catalogue."""
    from PySide6.QtGui import QPixmap, QPainter, QColor
    vv = dict(v)
    vv.update(sides=8, size_pct=100.0, items={}, min_rod=0.0, min_wall=0.0, min_high=0.0, smooth=1.0)
    vv.pop('_path', None)
    vv.update(how='resin', lay=False)
    vv['items'] = {kind: THUMB.get(kind, {})}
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
        img = zbuffer_image(tris, size - 8, size - 8) if tris is not None else None
        if img is not None:
            p.drawImage(4, 4, img)
        else:
            draw_items(p, items or [], 4, 4, size - 8, size - 8)
    finally:
        p.end()
    return pm


# smaller ones for the catalogue's pictures, so they can be made out (and are quick to draw)
THUMB = {
    'poleladder': dict(H=2600.0), 'aliladder': dict(H=2400.0, over=500.0), 'extladder': dict(H=3200.0, over=500.0), 'roofladder': dict(L=2600.0), 'wall': dict(H=2400.0),
    'hoops': dict(H=3600.0), 'overtop': dict(H=3400.0), 'overwall': dict(H=2200.0), 'toplat': dict(H=3000.0), 'irons': dict(H=1800.0), 'tankring': dict(R=1500.0, H=3400.0), 'tankstair': dict(R=2000.0, H=3600.0, W=700.0, treads='plate'),
    'cleaning': dict(L=5000.0), 'steelback': dict(treads='plate'), 'fireescape': dict(floors=2.0, storey=2600.0, first=3000.0), 'stairtower': dict(floors=2.0, railkind='tube'),
    'sleepers': dict(nsteps=8.0), 'fblattice': dict(span=5000.0, H=3600.0, treads='plate'), 'fbplate': dict(span=5000.0, H=3600.0, treads='plate'), 'fbconc': dict(span=5000.0, H=3600.0),
    'fbtimber': dict(span=4000.0, H=3000.0), 'fbmodern': dict(span=7000.0, H=3600.0, ways='opp', treads='plate'), 'scaffold': dict(L=4200.0, lifts=2.0), 'scafround': dict(bL=4500.0, bD=3500.0, lifts=2.0),
    'putlog': dict(L=4200.0), 'polescaf': dict(L=4800.0, lifts=2.0), 'tower': dict(H=2600.0, L=1800.0), 'walkway': dict(L=3000.0, H=1800.0, treads='plate'), 'wallwalk': dict(L=3000.0, H=2400.0, cage=False),
    'hrtube': dict(L=3000.0), 'hrball': dict(L=3000.0), 'hriron': dict(L=2400.0), 'hrwood': dict(L=3000.0), 'roofedge': dict(L=4000.0), 'escalator': dict(H=2400.0),
}


class LaddersPreview(QWidget):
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
            if k == 'scafpick' and not (v.get('lay') and PIECES[0]):
                iv = item_values(k, v)
                h_ = (iv.get('foot') or {}).get('eaves') or iv['lifts'] * iv['lift'] + 300.0
                self.shown = self.groups + [("building", [slab(foot_of(iv), 0.0, h_, 'ghost')])]
                self.paints = dict(self.paints or run_paints(v), ghost=("Building", (226, 222, 212)))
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


class LaddersKey(QWidget):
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
                      "rungs and handrails don't vanish."):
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


class LaddersDialog(StartAndPlace, QDialog):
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
                         "'Eddy's Ladders & Stairs', so it's there to drag in again.")
        b_lib.clicked.connect(self.save_component)
        lrow.addWidget(b_lib, 1)
        cpl.addLayout(lrow)
        cat_panel.setFixedWidth(270)
        row.addWidget(cat_panel)
        # ---- Preview and Key
        self.preview = LaddersPreview()
        self.key = LaddersKey()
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
        self._thick = []                                    # the Thicken to print boxes: Sizes first, then Scaffolding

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
        st_ = QLabel("<b>1</b> Click a picture on the left.<br><b>2</b> Type your sizes on the <b>Sizes</b> page.<br>"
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
        self._unit, self._units = 1.0, []
        wl.insertLayout(1, self._unit_row())
        self.b_templ = QPushButton("Save the template and instructions (PDF)")
        self.b_templ.setToolTip("Prints at your scale. Cut it out, wrap it round your tank and it shows you where the stair goes.")
        self.b_templ.clicked.connect(self.save_templ)
        self.b_templ.setAutoDefault(False)
        self.b_templ.hide()
        wl.addWidget(self.b_templ)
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
        self._scaffold_page()
        # ---- Colours
        fc = page("Colours")
        combo(fc, 'c_steel', "Steelwork", STEELS)
        combo(fc, 'c_rail', "Handrails", RAILS_)
        combo(fc, 'c_timber', "Timber", TIMBERS)
        combo(fc, 'c_stone', "Stone", STONES)
        combo(fc, 'c_brick', "Brick", BRICKS_)
        check(fc, 'paint', "Paint the parts")
        note(fc, "Each colour is a material of its own (Eddy - Ladders ...), so you can change it later in "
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
        check(fp, 'separate', "Big things built up in pieces")
        note(fp, "Thicken to print has moved to the Sizes page (and the Scaffolding page).")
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
        """The same box goes on Sizes and on Scaffolding. The Sizes one holds the values; the other copies it."""
        from PySide6.QtWidgets import QFrame
        fr = QFrame()
        fr.setObjectName("thickbox")
        fl = QFormLayout(fr)
        fl.setContentsMargins(8, 6, 8, 6)
        b = {'frame': fr}
        for k, lab, items, tip in (
                ('pscale', "<b>Thicken to print</b>", PRINT_SCALES, "The scale you're printing at. Thin rails, rungs, treads and plates are made just thick enough "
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
        for k, lab in (('min_rod', "Rails and rungs at least"), ('min_wall', "Plates and boards at least")):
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
                say = "Not thickened. A 40 mm handrail is only half a millimetre thick at 1:80, so choose your scale before you print."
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

    # ------------------------------------------------------------ the Scaffolding page (1.2)
    def _unit_row(self):
        """The Type sizes in box. One goes on Sizes and one on Scaffolding, and they always say the same."""
        c = QComboBox()
        for t_, u_ in [("Real-world mm", 1.0)] + [("Model mm at " + n_, s_) for n_, s_ in PRINT_SCALES if s_ > 0]:
            c.addItem(t_, u_)
        c.setToolTip("Real-world: type how big the real thing is. Model: type how big you want it on your layout, handy when you've measured "
                     "a gap. Either way it's the same thing and it's built full size, for Scale Studio to scale down.")
        c.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        c.setMinimumContentsLength(12)
        if not self._units:
            self.cbx['tunit'] = c
        self._units.append(c)
        c.currentIndexChanged.connect(lambda i: self._unit_changed(i))
        r = QHBoxLayout()
        lb = QLabel("Type sizes in")
        lb.setToolTip(c.toolTip())
        r.addWidget(lb)
        r.addWidget(c, 1)
        return r

    def _unit_changed(self, i):
        if self._busy:
            return
        self._busy = True
        try:
            for c in self._units:
                c.setCurrentIndex(i)
        finally:
            self._busy = False
        self.show_item()
        self.changed()

    def _per(self, k):
        """What 1 in the box for k is worth: real mm for a length when model mm are being typed, or just 1."""
        return self._unit if k in SIZES and SIZES[k][3] == MM else 1.0

    def _set_units(self):
        """Real-world or model mm in the size boxes. The sizes kept are always real ones, so it's the same thing either way."""
        u = float(self._units[0].currentData() or 1.0)
        was, self._busy = self._busy, True
        try:
            for c in self._units[1:]:
                c.setCurrentIndex(self._units[0].currentIndex())
            if u == self._unit:
                return
            self._unit = u
            for box in (self.iw, getattr(self, 'sc', {})):
                for k, (_lb, s) in box.items():
                    if k not in SIZES or SIZES[k][3] != MM or not isinstance(s, QDoubleSpinBox):
                        continue
                    _l, lo, hi, _u, step, _t = SIZES[k]
                    s.setDecimals(0 if u == 1.0 else 2)
                    s.setRange(lo if u == 1.0 else lo if lo == 0 else lo / u, hi / u)
                    s.setSingleStep(step if u == 1.0 else 0.1 if step / u < 0.3 else 0.5 if step / u < 1.0 else 1.0)
        finally:
            self._busy = was

    def _scaffold_page(self):
        from PySide6.QtWidgets import QScrollArea, QGridLayout, QFrame
        from PySide6.QtCore import Qt
        w = QWidget()
        v = QVBoxLayout(w)
        self.sc_sort = QComboBox()
        for lab, k in SCAF_SORTS:
            self.sc_sort.addItem(lab, k)
        self.sc_sort.currentIndexChanged.connect(self._sc_sorted)
        r = QHBoxLayout()
        r.addWidget(QLabel("<b>Where?</b>"))
        r.addWidget(self.sc_sort, 1)
        v.addLayout(r)
        v.addLayout(self._unit_row())
        self.b_fit = QPushButton("Fit it round what I've selected")
        self.b_fit.setAutoDefault(False)
        self.b_fit.setStyleSheet("QPushButton{background:#c0560c;color:white;font-weight:bold;padding:8px;border-radius:5px}")
        self.b_fit.setToolTip("Select your building or bridge in the model first (click it once), then click this. It works out where the walls are and how "
                              "high they go.")
        self.b_fit.clicked.connect(self.fit_round)
        v.addWidget(self.b_fit)
        self.sc_say = QLabel()
        self.sc_say.setWordWrap(True)
        v.addWidget(self.sc_say)
        self.sc_sides = QWidget()
        self.sc_sides_l = QGridLayout(self.sc_sides)
        self.sc_sides_l.setContentsMargins(0, 0, 0, 0)
        v.addWidget(self.sc_sides)
        f = QFormLayout()
        self.sc = {}

        def num(k, lab):
            _l, lo, hi, unit, step, tip = SIZES[k]
            s = QDoubleSpinBox()
            s.setDecimals(0)
            s.setRange(lo, hi)
            s.setSuffix(unit)
            s.setSingleStep(step)
            s.setKeyboardTracking(False)
            s.setToolTip(tip)
            lb = QLabel(lab)
            s.valueChanged.connect(lambda _x, k=k: self._sc_changed(k))
            f.addRow(lb, s)
            self.sc[k] = (lb, s)
        num('L', "How long?")
        num('bL', "Building's length")
        num('bD', "Building's depth")
        num('lifts', "How many lifts?")
        self.sc_boards = QWidget()
        self.sc_boards_l = QGridLayout(self.sc_boards)
        self.sc_boards_l.setContentsMargins(0, 0, 0, 0)
        f.addRow(QLabel("Boards on"), self.sc_boards)
        num('lift', "Height of each lift")
        num('bay', "Uprights apart, at most")
        num('D', "Width of the deck")
        num('gapw', "Gap to the walls")
        v.addLayout(f)
        g = QGridLayout()
        for i, (k, lab) in enumerate((('guard', "Guard rails"), ('toe', "Toe boards"), ('bracing', "Bracing"), ('ladderin', "Ladders"))):
            c = QCheckBox(lab)
            c.setToolTip(TICKS[k][1])
            c.toggled.connect(lambda _x, k=k: self._sc_changed(k))
            g.addWidget(c, i // 2, i % 2)
            self.sc[k] = (None, c)
        v.addLayout(g)
        c = QCheckBox("In flat pieces to print and glue together")
        c.setStyleSheet("font-weight: bold;")
        c.setToolTip("Ticked: front and back panels, decks, end rails and ladders, each lying flat on the print bed. Unticked: each side is one whole "
                     "piece with all its fittings - better for resin, or just to look at.")
        c.toggled.connect(lambda _x: self._sc_changed('kit'))
        self.sc['kit'] = (None, c)
        v.addWidget(c)
        f2 = QFormLayout()
        s = QDoubleSpinBox()
        s.setDecimals(0)
        s.setRange(3000.0, 60000.0)
        s.setSuffix(MM)
        s.setSingleStep(500.0)
        s.setKeyboardTracking(False)
        s.setToolTip("Longer panels are cut into sections at the uprights. 16000 is 200 mm printed at 1:80, 210 mm at OO and 108 mm at N.")
        s.valueChanged.connect(lambda _x: self._sc_changed('maxlen'))
        lb = QLabel("Longest piece")
        f2.addRow(lb, s)
        self.sc['maxlen'] = (lb, s)
        v.addLayout(f2)
        v.addWidget(self._thick_box())
        v.addStretch(1)
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QFrame.Shape.NoFrame)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        sa.setWidget(w)
        self._sc_tab = self.tabs.addTab(sa, "Scaffolding")
        self.tabs.currentChanged.connect(self._sc_shown)

    def _sc_shown(self, i):
        """Opening the page starts a scaffold, if something else was picked."""
        if i == self._sc_tab and self.part not in SCAF_KINDS and not self._busy:
            self.part = _ui_settings().get('last_scaffold') if _ui_settings().get('last_scaffold') in SCAF_KINDS else 'scaffold'
            self._show_in_catalogue()
            self.show_item()
            self.changed()

    def _sc_sorted(self, *_):
        if self._busy:
            return
        self.part = self.sc_sort.currentData()
        _ui_settings_save(last_scaffold=self.part)
        self._show_in_catalogue()
        self.show_item()
        self.changed()

    def _sc_changed(self, k):
        if self._busy:
            return
        w = self.sc[k][1]
        self.item_vals.setdefault(self.part, {})[k] = bool(w.isChecked()) if isinstance(w, QCheckBox) else float(w.value()) * self._per(k)
        self._later_show()
        self.changed()

    def _later_show(self):
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, self.show_item)

    def _sc_ticks(self, lay, names, on, fn):
        """A row of tick boxes, made afresh."""
        while lay.count():
            q = lay.takeAt(0).widget()
            if q is not None:
                q.hide()
                q.deleteLater()
        for i, nm in enumerate(names):
            c = QCheckBox(nm)
            c.setChecked(i in on)
            c.toggled.connect(lambda x, i=i: fn(i, bool(x)))
            lay.addWidget(c, i // 3, i % 3)

    def _sc_board(self, i, on):
        v = self.iv_()
        was = lifts_boarded(v)
        was = was | {i + 1} if on else was - {i + 1}
        self.item_vals.setdefault(self.part, {}).update(boards='pick', blifts=",".join(str(k) for k in sorted(was)))
        self._later_show()
        self.changed()

    def _sc_side(self, i, on):
        v = self.iv_()
        off = set(q for q in str(v.get('offs') or '').split(',') if q)
        off = off - {str(i)} if on else off | {str(i)}
        self.item_vals.setdefault(self.part, {})['offs'] = ",".join(sorted(off, key=int))
        self.changed()

    def _sc_fill(self, v):
        """The page, for the scaffold picked."""
        if self.part not in SCAF_KINDS or not hasattr(self, 'sc'):
            return
        was, self._busy = self._busy, True
        try:
            self.sc_sort.setCurrentIndex(max(0, self.sc_sort.findData(self.part)))
            keys = set(ITEM_KEYS[self.part]) | ({'maxlen'} if v.get('kit') else set())
            for k, (lb, w) in self.sc.items():
                on = k in keys
                w.setVisible(on)
                if lb is not None:
                    lb.setVisible(on)
                if isinstance(w, QCheckBox):
                    w.setChecked(bool(v.get(k)))
                else:
                    w.setValue(float(v.get(k) or 0.0) / self._per(k))
            n = int(v['lifts'])
            key = (self.part, n, tuple(sorted(lifts_boarded(v))))
            if key != getattr(self, '_sc_bkey', None):
                self._sc_bkey = key
                self._sc_ticks(self.sc_boards_l, ["Lift %d" % (k + 1) for k in range(n)], {k - 1 for k in lifts_boarded(v)}, self._sc_board)
            pick = self.part == 'scafpick'
            self.b_fit.setVisible(True)
            self.sc_say.setVisible(pick)
            self.sc_sides.setVisible(pick)
            if pick:
                pts = foot_of(v)
                ft = v.get('foot') or {}
                self.sc_say.setText(
                    ("<b>%s</b>: %d sides, walls about %.1f m high. Untick a side you don't want." % (ft.get('name') or "Your building", len(pts), ft.get('eaves', 0.0) / 1000.0))
                    if ft else "Click your building in the model once, then the orange button. (This is just a plain house until you do.)")
                key = (tuple(pts), str(v.get('offs')))
                if key != getattr(self, '_sc_skey', None):
                    self._sc_skey = key
                    names = []
                    for i in range(len(pts)):
                        a, b = pts[i], pts[(i + 1) % len(pts)]
                        names.append("%s %.1f m" % (side_name(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))).capitalize(),
                                                    math.hypot(b[0] - a[0], b[1] - a[1]) / 1000.0))
                    off = set(q for q in str(v.get('offs') or '').split(',') if q)
                    self._sc_ticks(self.sc_sides_l, names, {i for i in range(len(pts)) if str(i) not in off}, self._sc_side)
        finally:
            self._busy = was

    def fit_round(self):
        scene = getattr(self.viewport, 'scene', None)
        sel = list(getattr(scene, 'selection', None) or [])
        faces = world_faces(sel)
        f = building_outline(faces) if faces else None
        if not f:
            self.show_report("Click your building in the model first, so it's selected, then this button.", bad=True)
            return
        f['name'] = next((str(getattr(e, 'name', '') or '') for e in sel if getattr(e, 'name', '')), "") or "Your building"
        self.part = 'scafpick'
        d = self.item_vals.setdefault('scafpick', {})
        d['foot'], d['offs'] = f, ''
        lift = item_values('scafpick', {'items': self.item_vals})['lift']
        d['lifts'] = float(max(1, min(15, int(round((f['eaves'] - 250.0) / lift)))))
        d['boards'] = 'all'
        _ui_settings_save(last_scaffold='scafpick')
        self._show_in_catalogue()
        self.show_item()
        self.changed()
        self.show_report("Fitted round %s: %d sides, walls %.1f m high, %d lift%s. Click Build it up to put it there." % (
            f['name'], len(f['pts']), f['eaves'] / 1000.0, d['lifts'], "" if d['lifts'] == 1 else "s"))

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
        key = tuple(v.get(k) for k in ('c_steel', 'c_rail', 'c_timber', 'c_stone', 'c_brick'))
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
        if self.part in SCAF_KINDS and self.tabs.currentIndex() == 1:
            self.tabs.setCurrentIndex(self._sc_tab)
        elif self.part not in SCAF_KINDS and self.tabs.currentIndex() == self._sc_tab:
            self.tabs.setCurrentIndex(1)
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

    def save_templ(self):
        """The paper template for a stair round a tank, at the scale that's picked."""
        from PySide6.QtWidgets import QFileDialog
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtCore import QUrl
        sc = float(self.values().get('pscale') or 0.0)
        if sc <= 0.0:
            names = [(n_, s_) for n_, s_ in PRINT_SCALES if s_ > 0]
            pick, ok = QInputDialog.getItem(self, PLUGIN_NAME, "What scale is your model?", [n_ for n_, _s in names], 0, False)
            if not ok:
                return
            sc = dict(names)[pick]
        path, _f = QFileDialog.getSaveFileName(self, "Save the paper template", os.path.join(os.path.expanduser("~"), "Documents", "Tank stair template 1-%g.pdf" % round(sc, 1)), "PDF (*.pdf)")
        if not path:
            return
        if not path.lower().endswith(".pdf"):
            path += ".pdf"
        size = max(0.05, float(self.values().get('size_pct', 100.0)) / 100.0)
        try:
            n = save_template(path, self.iv_(), sc / size, self.how != 'resin')
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "The template couldn't be saved.\n\n%s" % e)
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(path))
        QMessageBox.information(self, PLUGIN_NAME, "Saved how to put it together, then your template on %d sheet%s of A4.\n\nPrint it at 100%% (actual size), not \"fit to page\"." % (n, "" if n == 1 else "s"))

    def show_item(self):
        """Fills the Sizes page for the item picked, with only what changes it."""
        self._set_units()
        v = self.iv_()
        keys = shown_keys(self.part, v)
        self.b_templ.setVisible(self.part == 'tankstair')
        was = self._busy
        self._busy = True
        try:
            for k in keys:
                w = self.iw[k][1]
                if isinstance(w, QDoubleSpinBox):
                    w.setValue(float(v[k]) / self._per(k))
                elif isinstance(w, QCheckBox):
                    w.setChecked(bool(v[k]))
                else:
                    i = w.findData(v[k])
                    w.setCurrentIndex(max(0, i))
        finally:
            self._busy = was
        order = [k for k in keys if k in CHOICES] + [k for k in keys if k in SIZES] + [k for k in keys if k in TICKS]
        if order != self._rows:
            foc = self.focusWidget()
            while self.fl_item.rowCount():
                r = self.fl_item.takeRow(0)
                for q in (r.labelItem, r.fieldItem):
                    if q is not None and q.widget() is not None:
                        q.widget().hide()
            for k in order:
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
        self.lbl_item.setText("<b>%s</b>" % PART_NAMES.get(self.part, self.part))
        self._sc_fill(v)
        self._pick_show()

    def item_changed(self, k):
        if self._busy:
            return
        w = self.iw[k][1]
        val = float(w.value()) * self._per(k) if isinstance(w, QDoubleSpinBox) else bool(w.isChecked()) if isinstance(w, QCheckBox) else w.currentData()
        self.item_vals.setdefault(self.part, {})[k] = val
        if self.part in SCAF_KINDS:
            self._later_show()
        if k not in SIZES or k in ('topL', 'lifts'):
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self.show_item)            # a choice can bring other rows with it
        self.changed()

    def usual(self):
        self.item_vals.pop(self.part, None)
        self.show_item()
        self.changed()

    no_line_ = "type a length."

    def follows_(self):
        return self.part in FOLLOWS

    def needs_(self):
        return ('line', False) if self.part in FOLLOWS else None

    def tip_(self):
        if self.part in FOLLOWS:
            return "Click a line in your model and the handrail follows it, corners, slopes and all."
        if self.part in SCAF_KINDS:
            return "Click your building, then <b>Fit it round what I've selected</b> on the Scaffolding page."
        if self.how == 'fdm' and not self._can_lay:
            return "This one is made in one piece."
        return "To put it somewhere exact, click a line in your model first. It goes at the start of the line, facing along it."

    def _watch_faces(self, scene, what):
        pass

    def _line(self):
        """The line to follow or start from."""
        return self.path if self.part in FOLLOWS else self._sel_line()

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
        if len(pts) < 2:
            return None
        if pts[-1][2] < pts[0][2] - 50.0:
            pts.reverse()
        return pts

    def from_line(self):
        pts = self._sel_line()
        if pts is None:
            self.show_report("Select a line in your model first: up a wall for a height, along the ground for a length.", bad=True)
            return
        a, b = pts[0], pts[-1]
        up_, go = b[2] - a[2], math.hypot(b[0] - a[0], b[1] - a[1])
        ks = shown_keys(self.part, self.iv_())
        d = self.item_vals.setdefault(self.part, {})
        did = []

        def put(k, x):
            lab, lo, hi, _u, _s, _t = SIZES[k]
            d[k] = float(round(max(lo, min(hi, x))))
            did.append("%s %.0f mm" % (lab.lower(), d[k]))
        if up_ > 150.0:
            k = next((k for k in ('H', 'H0') if k in ks), None)
            if k:
                put(k, up_)
        if go > 150.0:
            v = self.iv_()
            if up_ > 150.0 and 'going' in ks and v.get('shape', 'straight') == 'straight' and 'L' not in ks and 'span' not in ks:
                n, _r = steps_for(up_, v['rise'])
                put('going', go / max(1, n - 1))
            elif up_ <= 150.0 or 'H0' in ks:
                k = next((k for k in ('span', 'bL', 'L') if k in ks), None)
                if k:
                    put(k, go)
        self.show_item()
        self.changed()
        if did:
            self.show_report("From your line: %s." % ", ".join(did))
        else:
            self.show_report("That line doesn't give this item a size: draw one going up for a height, or level for a length.", bad=True)

    # ------------------------------------------------------------ the components library
    def save_component(self):
        scene = getattr(self.viewport, 'scene', None)
        if scene is None:
            return
        try:
            vals, base = self.values(), PART_NAMES.get(self.part, self.part)
            vals['lay'] = self.view_ == 'laid' and self.how == 'fdm'      # what the Preview shows is what's saved
            if vals.get('lay'):
                base += " - flat pieces"
            name, i = base, 2
            while library_file(self.part, name).exists():
                name, i = "%s %d" % (base, i), i + 1
            while True:
                name, ok = QInputDialog.getText(self, PLUGIN_NAME, "What do you want to call it?", QLineEdit.Normal, name)
                name = name.strip()
                if not ok:
                    return
                if not name:
                    name = base
                    continue
                if not library_file(self.part, name).exists() or QMessageBox.question(
                        self, PLUGIN_NAME, "You've already got one called \"%s\".\n\nReplace it?" % name) == QMessageBox.Yes:
                    break
            path = save_to_library(scene, self.part, vals, name)
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.warning(self, PLUGIN_NAME, "Couldn't save it to the components library:\n%s" % e)
            return
        self.show_report("Saved \"%s\" to your components library:\n%s" % (name, path))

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
        self.lbl_tip.setText(self.tip_())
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
        v['items'] = {self.part: item_values(self.part, v)}    # the item picked and all its sizes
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
class LaddersTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Shift+L"
    description = "Ladders, stairs, footbridges over the tracks, fire escapes, scaffolding, walkways and handrails - ready to print, in any scale."

    _dialog = None

    def on_activate(self, viewport):
        dlg = LaddersTool._dialog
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
        dlg = LaddersDialog(cur, viewport, self)
        LaddersTool._dialog = dlg

        def closed(*_):
            LaddersTool._dialog = None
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
        _ui_settings_save(last_values=dlg.values())
        scene = getattr(dlg.viewport, 'scene', None)
        if scene is None or not dlg._ready():
            return
        k = v['part']
        pts = dlg._line()
        follow = pts is not None and k in FOLLOWS
        try:
            groups = build_part(k, v)
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't make it:\n%s" % e)
            return
        origin, ex = (0.0, 0.0, 0.0), X
        where = "at the middle of the model"
        ft = item_values(k, v).get('foot') if k == 'scafpick' else None
        if ft:
            pts, origin, where = None, (0.0, 0.0, float(ft.get('z0', 0.0))), "round %s" % (ft.get('name') or "your building")
        if pts is not None:
            origin = pts[0]
            where = "along your line" if follow else "at the start of your line"
            if not follow:
                d = next((q for q in ((b[0] - a[0], b[1] - a[1], 0.0) for a, b in zip(pts, pts[1:])) if v_len(q) > 1e-3), None)
                if d is not None:
                    ex = v_norm(d)
        if v['lay'] and PIECES[0]:
            groups, where = beside_model(scene, groups), "laid out beside your model"
        else:
            fn = frame_fn(origin, ex, v_cross(Z, ex), Z)
            groups = [(n, [so.mapped(fn) for so in sols]) for n, sols in groups]
        groups, holder, name = named_groups(k, v, groups)
        had = len(scene.groups)
        if self.add_to_scene(dlg.viewport, groups, v, holder):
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

    def add_to_scene(self, viewport, groups, v, holder):
        """groups: [(name, [solids in mm])]. One undo step for all of it."""
        stats = {'faces': 0, 'errors': 0, 'err': None}

        def mutate(scene):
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
            for pts, pk in so.faces:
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


# ---------------------------------------------------------------------------
# IngeTrazo's components library: items saved as component files (.igz) in a folder of their own in it
# ---------------------------------------------------------------------------
LIBRARY_FOLDER = "Eddy's Ladders & Stairs"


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


def library_folder(kind):
    ul = _user_library()
    if ul is None:
        raise RuntimeError("This IngeTrazo has no components library to save to.")
    from pathlib import Path
    return Path(library_root()) / ul.safe_name(LIBRARY_FOLDER) / ul.safe_name(PART_CAT.get(kind, "Other"))


def library_file(kind, name):
    """The file an item saved under this name goes in."""
    return library_folder(kind) / (_user_library().safe_name(name) + ".igz")


def save_to_library(scene, kind, v, called=None):
    """Saves one item, as set up in the window, into the components library under its kind
    (Eddy's Ladders & Stairs / Ladders / Wooden pole ladder.igz). Returns the file written."""
    ul = _user_library()
    if ul is None:
        raise RuntimeError("This IngeTrazo has no components library to save to.")
    root = library_root()
    groups, holder, name = named_groups(kind, v, build_part(kind, v))
    tops, meshes = build_groups(scene, groups, v, holder)
    finish_meshes(meshes)
    folder = library_folder(kind)
    folder.mkdir(parents=True, exist_ok=True)
    path = library_file(kind, called or name)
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
    LaddersTool().on_activate(viewport)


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


# Other plugins look for this one as "ed3d_ladders_stairs". IngeTrazo loads a plugin installed from its
# Extensions window under its catalogue name instead, so it's also put under that name here.
try:
    import sys as _ed3d_sys
    if __name__ != "ed3d_ladders_stairs" and _ed3d_sys.modules.get(__name__) is not None:
        _ed3d_sys.modules.setdefault("ed3d_ladders_stairs", _ed3d_sys.modules[__name__])
except Exception:
    pass
