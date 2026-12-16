# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Furniture & Fittings for IngeTrazo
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
3D Furniture & Fittings - furniture and everyday things for houses, stations and offices, ready to print,
for model railways and doll's houses alike.

  Chairs     Windsor chair and armchair, smoker's bow, ladder-back, kitchen chair, balloon-back,
             office swivel chair, stools, armchair, wing chair, settee, rocking chair, deckchair, folding chair.
  Tables     Kitchen, dining, round tilt-top, pub, gate-leg and side tables, pedestal desk, clerk's high
             desk, washstand.
  Station    Platform bench, settle, platform trolley, porter's barrow, sack truck, milk churn, trunk,
             suitcase, hamper, weighing machine, parcel scales, station clock, ticket case, litter bin,
             chocolate machine.
  Office     Filing cabinet, safe, bookcase, coat stand, typewriter, candlestick telephone, desk lamp,
             waste paper basket.
  House      Dresser, chest of drawers, wardrobe, bedstead, sideboard, longcase and mantel clocks, kitchen
             range, Belfast sink, mangle, tin bath, piano, dolly tub, coal scuttle.
  Kitchen    Saucepans, frying pan, cooking pot, kettle, teapot, cup and saucer, plates, knife fork and
             spoon, place setting, jug, mixing bowl, tea tray, scales, bread bin, tins, oil lamp,
             candlestick, milk bottles.

Pick from the picture catalogue on the left and it shows in the Preview; Add the part puts it in the model.
Everything is built full size (real mm) - Scale Studio takes it down to your scale: 1:12 for a doll's
house, 1:43 / 1:48 for O gauge, 1:76 for OO and so on. The Key shows how big it will be at each.
Ctrl+Alt+Shift+A.
"""

import os
import json
import math
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QDoubleSpinBox, QComboBox, QCheckBox,
    QPushButton, QLabel, QMessageBox, QWidget, QInputDialog, QSpinBox, QTabWidget, QLineEdit
)

PLUGIN_NAME = "3D Furniture & Fittings"
VERSION = "2.0"           # 2.0: tidied a note in the code for the IngeTrazo catalogue (works the same); 1.9: changing a colour on the Colours page and building again uses the new colour (it kept the first colour before); 1.8: the pillar clock and station clock are in Clocks (were in Street and Station); the old WC's outlet joined into the pan; new Toilets section - high cistern WC with pull chain, low cistern WC, close-coupled WC, thunderbox, commode chair, chamber pot, station urinal bowls, Victorian slab urinal and a portable site toilet (with the old WC and the privy); 1.7: the Options page shows just the options for the item picked, and a tick box for each of its separate pieces (jug, basin, lid...) - untick to join it on; the legs, arm posts and back posts on the Windsor chairs, rocking chair and smoker's bow brought in so they come up through the seat, not out past its edge; 1.6: phone box glass (Options page): glass in, glass as a separate piece to print clear, or no glass with open windows - the K2, K6 and K8 are hollow then with the payphone inside; Smoother round parts (Print page) - twice or three times the sides on everything round, for smoother post boxes, pots and the like; 1.5: new - galvanised dustbin (lid on, off or none), coffin (lid on or off), outside toilet, old pedestal WC, garden bench and picnic table; 1.4: My own models - add your own STL files, with the scale they are made at, any size, and litres for the gas bottles; 1.3: proper raised lettering (clean outline letters, no lumps at the corners) and better crowns on the phone boxes and post boxes; 1.2: Save to my components - an item (or all of them) goes into IngeTrazo's My Library, ready to drag in; 1.1: Width / Depth / Height for every item (the middle stretches, the ends keep their shape); loose things as separate pieces (jug and basin, plates, lids, books, the dresser base / rack / plates, the Belfast sink in four, clocks in three); thicken rods and thicken walls and boards (two settings); nothing black (mid grey); the chairs joined into their seats and every item checked for loose bits; new: sofas and armchairs, phone boxes (K2, K6 with either crown, K8, modern booth, hood), post boxes (pillar, Penfold, Type C, Type K, airmail, lamp box, wall box and Ludlow, with their cyphers), litter bins (pole, wall, Victorian, wheelie, platform, recycling, concrete), vending machines (old chocolate, platform ticket, cigarettes, snacks, drinks, coffee, ticket machine), phones (1930s, 1960s, wall, push-button, cordless), clocks (grandmother, regulator, Art Deco, bracket, carriage, pillar clock), station clock with 1 to 4 faces, wall / hanging / post and plain / Victorian / Edwardian, plant pots, planter, hanging basket, wicker basket, bottles, crates, tins, cartons, sacks and a full shop shelf; better: milk churn, parcel scales, ticket case, bookcase, coat stand, tin bath, coal scuttle, jugs (a proper lip), knife fork and spoon, cups; 1.0: the first version - chairs, tables, station, office, house and kitchen things
SCALE = 0.001             # IngeTrazo stores metres; everything is worked out in real-world mm
PRESET_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Furniture")
UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_furniture.json")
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
    'slate': ("Slate", (95, 100, 110)),
    'doorgreen': ("Door green", (50, 95, 65)),
    'mymodel': ("My model", (150, 150, 150)),
    'wood': ("Wood", (150, 110, 65)),
    'pipe': ("Metal", (150, 152, 155)),
    'fabric': ("Upholstery", (55, 95, 60)),
    'iron': ("Ironwork", (128, 128, 128)),
    'brass': ("Brass", (200, 165, 70)),
    'china': ("China", (240, 240, 235)),
    'glaze': ("Brown glaze", (100, 55, 30)),
    'pan': ("Pans", (190, 192, 195)),
    'copper': ("Copper", (185, 105, 60)),
    'steel': ("Steel", (200, 203, 206)),
    'chrome': ("Chrome", (200, 203, 206)),
    'handle': ("Knife handles", (235, 228, 205)),
    'dark': ("Dark details", (70, 70, 74)),
    'white': ("White", (242, 242, 238)),
    'dial': ("Clock face", (245, 243, 232)),
    'glass': ("Glass", (170, 210, 225)),
    'greenglass': ("Green glass", (40, 120, 70)),
    'mirror': ("Mirror", (190, 205, 215)),
    'leather': ("Leather", (105, 60, 35)),
    'marble': ("Marble", (228, 226, 220)),
    'tile': ("Tiles", (210, 225, 220)),
    'enamel': ("Enamel", (230, 222, 195)),
    'bedding': ("Mattress", (225, 220, 200)),
    'rush': ("Rush seat", (175, 150, 95)),
    'canvas': ("Deckchair canvas", (240, 235, 220)),
    'stripe': ("Stripes", (40, 90, 160)),
    'wicker': ("Wicker", (190, 160, 105)),
    'rubber': ("Rubber", (112, 112, 114)),
    'candle': ("Candle", (245, 240, 220)),
    'brick': ("Brick", (160, 75, 55)),
    'office': ("Office steel", (70, 95, 75)),
    'safe': ("Safe", (40, 70, 50)),
    'range': ("Range (black lead)", (120, 120, 122)),
    'fire': ("Fire", (230, 110, 30)),
    'galv': ("Galvanised", (180, 184, 186)),
    'churn': ("Churn", (195, 198, 200)),
    'trunk': ("Trunk", (110, 80, 50)),
    'ticket': ("Tickets", (220, 200, 140)),
    'vending': ("Machine", (165, 35, 35)),
    'piano': ("Piano", (95, 58, 42)),
    'coal': ("Coal", (100, 100, 102)),
    'redpaint': ("Pillar box red", (200, 30, 30)),
    'cream2': ("Cream", (225, 215, 180)),
    'plant': ("Leaves", (60, 130, 60)),
    'flower': ("Flowers", (220, 80, 120)),
    'soil': ("Soil", (95, 70, 50)),
    'terracotta': ("Terracotta", (190, 100, 65)),
    'concrete': ("Concrete", (175, 172, 162)),
    'binbody': ("Bin", (60, 110, 70)),
    'plastic2': ("Lid", (60, 90, 160)),
    'card': ("Card", (200, 170, 120)),
    'label1': ("Label 1", (200, 50, 40)),
    'label2': ("Label 2", (40, 100, 170)),
    'label3': ("Label 3", (230, 190, 50)),
    'bottlebrown': ("Brown glass", (110, 60, 25)),
    'bottlegreen': ("Green glass", (40, 100, 50)),
    'clearglass': ("Clear glass", (190, 215, 220)),
    'stoneware': ("Stoneware", (215, 200, 165)),
    'sack': ("Sacking", (175, 150, 110)),
    'gold': ("Gold", (210, 170, 60)),
    'screen': ("Screen", (60, 80, 100)),
    'bakelite': ("Bakelite", (95, 60, 40)),
    'milk': ("Milk", (250, 250, 248)),
    'foil': ("Foil cap", (200, 200, 205)),
    'book1': ("Books 1", (130, 35, 35)),
    'book2': ("Books 2", (40, 70, 120)),
    'book3': ("Books 3", (45, 95, 55)),
    'book4': ("Books 4", (140, 110, 60)),
}

WOODS = [("Oak", 'oak', (150, 110, 65)), ("Mahogany", 'mahogany', (105, 50, 35)), ("Walnut", 'walnut', (95, 65, 45)),
         ("Pine", 'pine', (205, 165, 105)), ("Scrubbed deal (pale)", 'deal', (215, 195, 160)),
         ("Ebonised (black)", 'ebony', (40, 35, 32)), ("Painted cream", 'cream', (225, 215, 180)),
         ("Painted green", 'green', (60, 100, 70)), ("Painted brown", 'brown', (110, 70, 45))]
FABRICS = [("Green", 'green', (55, 95, 60)), ("Red velvet", 'red', (140, 30, 35)), ("Brown leather", 'leather', (105, 60, 35)),
           ("Blue", 'blue', (50, 70, 120)), ("Brown moquette", 'moquette', (120, 85, 60)), ("Cream", 'cream', (220, 210, 185)),
           ("Gold", 'gold', (190, 150, 60))]
IRONS = [("Mid grey (shows the detail)", 'black', (128, 128, 128)), ("Black", 'trueblack', (35, 35, 37)), ("Dark green", 'green', (30, 70, 45)), ("Maroon", 'maroon', (100, 30, 35)),
         ("Brown", 'brown', (80, 55, 40)), ("Cream", 'cream', (225, 215, 180)), ("Light grey", 'grey', (150, 152, 155))]
CHINAS = [("White", 'white', (240, 240, 235)), ("Cream", 'cream', (235, 225, 195)), ("Blue", 'blue', (80, 110, 180)),
          ("Green", 'green', (110, 160, 120)), ("Brown glaze", 'brown', (100, 55, 30))]
PANS = [("Aluminium", 'alu', (190, 192, 195)), ("Copper", 'copper', (185, 105, 60)), ("Cream enamel", 'enamel', (230, 222, 195)),
        ("Black iron", 'iron', (45, 45, 47))]
OFFICES = [("Office green", 'green', (70, 95, 75)), ("Grey", 'grey', (135, 138, 140)), ("Brown", 'brown', (100, 75, 55)),
           ("Cream", 'cream', (220, 212, 185))]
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


def place(solids, origin, ex, ey=None, ez=None):
    ez = ez or perp_up(ex)
    ey = ey or v_cross(ez, ex)
    fn = frame_fn(origin, ex, ey, ez)
    return [s.mapped(fn) for s in solids]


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


def hexagon(a, b, across_flats, paint='bolt', up0=None):
    return sweep([a, b], [across_flats / 2.0 / math.cos(math.pi / 6)] * 2, n=6, paint=paint, up0=up0, phase=0.0)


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


def arc_pts(c, e1, e2, R, a0, a1, segs):
    return [v_add(c, v_add(v_mul(e1, R * math.cos(a0 + (a1 - a0) * i / segs)),
                           v_mul(e2, R * math.sin(a0 + (a1 - a0) * i / segs)))) for i in range(segs + 1)]


def torus(c, axis, R, r, n_big=32, n_small=10, a0=0.0, a1=None, paint='wheel'):
    """A ring (or part of one, from angle a0 to a1) of tube radius r round axis through c."""
    r = thk(r)
    e1 = perp_up(axis, X if abs(axis[0]) < 0.9 else Y)
    e2 = v_cross(axis, e1)
    if a1 is None:
        pts = arc_pts(c, e1, e2, R, 0.0, 2 * math.pi, n_big)[:-1]
        return sweep(pts, [r] * len(pts), n=n_small, closed=True, paint=paint, up0=axis)
    segs = max(3, int(n_big * abs(a1 - a0) / (2 * math.pi)) + 1)
    pts = arc_pts(c, e1, e2, R, a0, a1, segs)
    return sweep(pts, [r] * len(pts), n=n_small, paint=paint, up0=axis)


def dish(stations_r, depth, n_steps=6):
    """Stations for a dished end: from radius R down to a point, depth long (x from 0 to depth)."""
    out = []
    for i in range(n_steps + 1):
        a = (math.pi / 2) * i / n_steps
        out.append((depth * math.sin(a), stations_r * math.cos(a)))
    return out


def handwheel(c, axis, R, n_spokes=5, paint='wheel'):
    """A valve handwheel: rim, spokes and hub, square to axis, centred at c."""
    r = thk(max(2.5, R * 0.075))
    out = [torus(c, axis, R, r, n_big=36, n_small=8, paint=paint)]
    hub_r = max(r * 1.6, R * 0.16)
    out.append(cyl(v_add(c, v_mul(axis, -r * 1.4)), v_add(c, v_mul(axis, r * 1.4)), hub_r, n=12, paint=paint))
    e1 = perp_up(axis, X if abs(axis[0]) < 0.9 else Y)
    e2 = v_cross(axis, e1)
    for k in range(n_spokes):
        a = 2 * math.pi * k / n_spokes
        d = v_add(v_mul(e1, math.cos(a)), v_mul(e2, math.sin(a)))
        out.append(cyl(v_add(c, v_mul(d, hub_r * 0.8)), v_add(c, v_mul(d, R)), r * 0.75, n=6, paint=paint))
    return out


def rivet_ring(c, axis, R, n, size, paint='boiler'):
    """A row of rivet heads round a shell of radius R."""
    out = []
    e1 = perp_up(axis, Z if abs(axis[2]) < 0.9 else X)
    e2 = v_cross(axis, e1)
    for k in range(n):
        a = 2 * math.pi * k / n
        d = v_add(v_mul(e1, math.cos(a)), v_mul(e2, math.sin(a)))
        p = v_add(c, v_mul(d, R - size * 0.3))
        out.append(revolve([(0, size * 0.5), (size * 0.45, size * 0.42), (size * 0.75, 0.0)], p, d, n=8,
                           paint=paint))
    return out


# ---------------------------------------------------------------------------
# The centre line of a run: straights joined by bends (arcs)
# ---------------------------------------------------------------------------
class Centreline:
    def __init__(self, pts):
        self.pts = [tuple(p) for p in pts]
        self.s = [0.0]
        for a, b in zip(self.pts[:-1], self.pts[1:]):
            self.s.append(self.s[-1] + v_len(v_sub(b, a)))
        self.L = self.s[-1]
        self.arcs = []          # (s0, s1, radius) of each bend
        self.spans = []         # (s0, s1, direction) of each straight

    def _seg(self, s):
        import bisect
        k = bisect.bisect_right(self.s, s) - 1
        return max(0, min(len(self.pts) - 2, k))

    def point_at(self, s):
        k = self._seg(s)
        ds = self.s[k + 1] - self.s[k]
        t = 0.0 if ds < 1e-12 else (s - self.s[k]) / ds
        return v_lerp(self.pts[k], self.pts[k + 1], max(0.0, min(1.0, t)))

    def tangent_at(self, s):
        k = self._seg(s)
        return v_norm(v_sub(self.pts[k + 1], self.pts[k]))

    def on_arc(self, s, tol=1e-6):
        return any(a - tol <= s <= b + tol for a, b, _r in self.arcs)


def make_centreline(points, bend_r_fn):
    """Straight lines through points, each corner rounded into a bend of radius bend_r_fn(i, angle)
    (0 = a sharp mitred corner). Returns the Centreline and a note list."""
    pts = [tuple(p) for p in points]
    notes = []
    n = len(pts)
    d = [v_norm(v_sub(pts[i + 1], pts[i])) for i in range(n - 1)]
    ln = [v_len(v_sub(pts[i + 1], pts[i])) for i in range(n - 1)]
    want = [0.0] * n                    # the trim at each corner
    ang = [0.0] * n
    rad = [0.0] * n
    for i in range(1, n - 1):
        c = max(-1.0, min(1.0, v_dot(d[i - 1], d[i])))
        th = math.acos(c)
        ang[i] = th
        if th < math.radians(0.5):
            continue
        if th > math.radians(170):
            notes.append("a corner turns right back on itself, so it's left sharp")
            continue
        r = bend_r_fn(i, th)
        rad[i] = r
        want[i] = r * math.tan(th / 2)
    # each straight can only give so much to the bends at its two ends
    for _it in range(3):
        for k in range(n - 1):
            need = want[k] + want[k + 1]
            room = ln[k] * 0.98
            if need > room and need > 1e-9:
                f = room / need
                want[k] *= f
                want[k + 1] *= f
    out = [pts[0]]
    arcs = []
    for i in range(1, n - 1):
        t = want[i]
        th = ang[i]
        if t < 1e-6 or th < math.radians(0.5) or th > math.radians(170):
            out.append(pts[i])
            continue
        r = t / math.tan(th / 2)
        if r < rad[i] * 0.999:
            notes.append("a bend was made tighter to fit its short straight")
        A = v_sub(pts[i], v_mul(d[i - 1], t))
        B = v_add(pts[i], v_mul(d[i], t))
        ax = v_norm(v_cross(d[i - 1], d[i]))
        inward = v_norm(v_sub(d[i], d[i - 1]))
        C = v_add(pts[i], v_mul(inward, r / math.cos(th / 2)))
        segs = max(3, int(math.ceil(th / math.radians(7.5))))
        rel = v_sub(A, C)
        arc = [v_add(C, rotate(rel, ax, th * k / segs)) for k in range(segs + 1)]
        arc[-1] = B
        out.append(A)
        arcs.append((len(out) - 1, len(out) - 1 + segs, r))
        out.extend(arc[1:])
    out.append(pts[-1])
    # drop points on top of each other
    clean = [out[0]]
    remap = {0: 0}
    for j, p in enumerate(out[1:], 1):
        if v_len(v_sub(p, clean[-1])) > 1e-6:
            clean.append(p)
        remap[j] = len(clean) - 1
    C_ = Centreline(clean)
    for a, b, r in arcs:
        C_.arcs.append((C_.s[remap[a]], C_.s[remap[b]], r))
    # the straights between the bends
    edges = [0.0]
    for a, b, _r in C_.arcs:
        edges += [a, b]
    edges.append(C_.L)
    for k in range(0, len(edges), 2):
        s0, s1 = edges[k], edges[k + 1]
        if s1 - s0 > 1e-6:
            C_.spans.append((s0, s1, C_.tangent_at((s0 + s1) / 2)))
    return C_, notes

# ---------------------------------------------------------------------------
# Yard and forecourt: drums, pumps, cans, bottles, buckets, gas holders. Real sizes, standing on the
# ground (z = 0), in mm. Made with plenty of detail for resin printing; thin rods, handles and hoses are
# never thinner than 'Thinnest rods' on the Print page, so they still print at small scales.
# ---------------------------------------------------------------------------
def _minr(v):
    return max(0.0, float(v.get('min_rod', 0.0))) / 2.0


def _set_thick(v):
    THICK[0] = max(0.0, float(v.get('min_rod', 0.0))) / 2.0


def rod(points, r, v, paint, bend=None, n=12):
    """A round rod or tube along points, its corners bent smoothly (bend radius `bend`, or 2.5 x the rod)."""
    rr = max(r, _minr(v))
    pts = [tuple(p) for p in points]
    if len(pts) > 2:
        br = bend if bend is not None else 2.5 * rr
        C, _n = make_centreline(pts, lambda i, th, br=br: br)
        pts = C.pts
    return sweep(pts, [rr] * len(pts), n=n, paint=paint, up0=perp_up(v_norm(v_sub(pts[1], pts[0]))))


def ridge(a, b, w0, w1, h, origin, eu, ev, en, paint):
    """A raised strip from a to b (2D points on the plane origin + u*eu + v*ev), w0 wide at its foot and w1 at
    its top, standing h out along en (and sunk 1 mm into the surface so it joins it)."""
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay) or 1.0
    dx, dy = (bx - ax) / L, (by - ay) / L
    nx, ny = -dy, dx

    def P(u, w_, s, t):
        uu, vv = u[0] + nx * w_ * s, u[1] + ny * w_ * s
        return v_add(origin, v_add(v_add(v_mul(eu, uu), v_mul(ev, vv)), v_mul(en, t)))
    sa = (ax - dx * w1 * 0.0, ay - dy * w1 * 0.0)
    pts_b = [P(sa, w0 / 2, -1, -1.0), P((bx, by), w0 / 2, -1, -1.0), P((bx, by), w0 / 2, 1, -1.0), P(sa, w0 / 2, 1, -1.0)]
    pts_t = [P(sa, w1 / 2, -1, h), P((bx, by), w1 / 2, -1, h), P((bx, by), w1 / 2, 1, h), P(sa, w1 / 2, 1, h)]
    sol = Solid(paint)
    sol.add(list(reversed(pts_b)))
    sol.add(pts_t)
    for i in range(4):
        j = (i + 1) % 4
        sol.add([pts_b[i], pts_b[j], pts_t[j], pts_t[i]])
    return sol.fix()


# A block font for raised lettering: each letter's outline on a 4 wide x 6 high grid (made from strokes,
# with holes split so every piece is one plain outline), and that outline cut into convex pieces for its face.
GLYPHS = {
    'A': [([(2.0, 2.1), (2.0, 3.1), (0.5, 3.1), (0.5, 4.293), (1.707, 5.5), (2.0, 5.5), (2.0, 6.5), (1.293, 6.5), (-0.5, 4.707), (-0.5, -0.5), (0.5, -0.5), (0.5, 2.1)], [[11, 0, 1, 2], [4, 5, 6, 7], [4, 7, 8, 3], [8, 9, 10, 11, 2, 3]]), ([(4.5, 4.707), (2.707, 6.5), (2.0, 6.5), (2.0, 5.5), (2.293, 5.5), (3.5, 4.293), (3.5, 3.1), (2.0, 3.1), (2.0, 2.1), (3.5, 2.1), (3.5, -0.5), (4.5, -0.5)], [[10, 11, 0, 5, 6, 9], [0, 1, 2, 4, 5], [2, 3, 4], [6, 7, 8, 9]])],
    'B': [([(1.885, -0.5), (1.885, 0.5), (0.5, 0.5), (0.5, 2.5), (1.885, 2.5), (1.885, 3.5), (0.5, 3.5), (0.5, 5.5), (1.885, 5.5), (1.885, 6.5), (-0.5, 6.5), (-0.5, -0.5)], [[11, 0, 1, 2], [11, 2, 3, 6, 7, 10], [3, 4, 5, 6], [7, 8, 9, 10]]), ([(3.207, -0.5), (4.5, 0.793), (4.5, 2.207), (3.707, 3.0), (4.5, 3.793), (4.5, 5.207), (3.207, 6.5), (1.885, 6.5), (1.885, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (2.793, 3.5), (1.885, 3.5), (1.885, 2.5), (2.793, 2.5), (3.5, 1.793), (3.5, 1.207), (2.793, 0.5), (1.885, 0.5), (1.885, -0.5)], [[19, 20, 0, 18], [0, 1, 2, 17, 18], [3, 4, 5, 10, 11], [5, 6, 7, 9, 10], [7, 8, 9], [12, 13, 14, 15], [12, 15, 16, 3, 11], [17, 2, 3, 16]])],
    'C': [([(1.207, 5.5), (2.793, 5.5), (4.0, 4.293), (4.5, 4.793), (4.5, 5.207), (3.207, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 1.207), (4.0, 1.707), (2.793, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 4.793)], [[1, 2, 3, 4, 5], [1, 5, 6, 0], [6, 7, 8, 17], [8, 9, 10, 15], [10, 11, 12, 13, 14], [10, 14, 15], [8, 15, 16], [8, 16, 17], [17, 0, 6]])],
    'D': [([(1.93, 6.5), (1.93, 5.5), (2.593, 5.5), (3.5, 4.593), (3.5, 1.407), (2.593, 0.5), (1.93, 0.5), (1.93, -0.5), (3.007, -0.5), (4.5, 0.993), (4.5, 5.007), (3.007, 6.5)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(-0.5, 6.5), (-0.5, -0.5), (1.93, -0.5), (1.93, 0.5), (0.5, 0.5), (0.5, 5.5), (1.93, 5.5), (1.93, 6.5)], [[6, 7, 0, 5], [1, 2, 3, 4], [1, 4, 5, 0]])],
    'E': [([(3.5, 2.5), (3.5, 3.5), (0.5, 3.5), (0.5, 5.5), (4.5, 5.5), (4.5, 6.5), (-0.5, 6.5), (-0.5, -0.5), (4.5, -0.5), (4.5, 0.5), (0.5, 0.5), (0.5, 2.5)], [[11, 0, 1, 2], [3, 4, 5, 6], [3, 6, 7, 10, 11, 2], [7, 8, 9, 10]])],
    'F': [([(3.5, 2.5), (3.5, 3.5), (0.5, 3.5), (0.5, 5.5), (4.5, 5.5), (4.5, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 2.5)], [[9, 0, 1, 2], [3, 4, 5, 6], [3, 6, 7, 8, 9, 2]])],
    'G': [([(1.207, 5.5), (2.793, 5.5), (4.0, 4.293), (4.5, 4.793), (4.5, 5.207), (3.207, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 3.5), (1.7, 3.5), (1.7, 2.5), (3.5, 2.5), (3.5, 1.207), (2.793, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 4.793)], [[1, 2, 3, 4, 5], [1, 5, 6, 0], [6, 7, 8, 20], [8, 9, 10, 18], [10, 11, 12, 16], [12, 13, 14, 15], [12, 15, 16], [10, 16, 17], [10, 17, 18], [20, 0, 6], [8, 18, 19], [8, 19, 20]])],
    'H': [([(0.5, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 2.5), (3.5, 2.5), (3.5, -0.5), (4.5, -0.5), (4.5, 6.5), (3.5, 6.5), (3.5, 3.5), (0.5, 3.5)], [[11, 0, 1, 2, 3, 4], [5, 6, 7, 8, 9, 10], [11, 4, 5, 10]])],
    'I': [([(3.7, -0.5), (3.7, 0.5), (2.5, 0.5), (2.5, 5.5), (3.7, 5.5), (3.7, 6.5), (0.3, 6.5), (0.3, 5.5), (1.5, 5.5), (1.5, 0.5), (0.3, 0.5), (0.3, -0.5)], [[10, 11, 0, 1, 2, 9], [3, 4, 5, 6, 7, 8], [9, 2, 3, 8]])],
    'J': [([(4.5, 0.793), (4.5, 6.5), (1.0, 6.5), (1.0, 5.5), (3.5, 5.5), (3.5, 1.207), (2.793, 0.5), (1.207, 0.5), (0.0, 1.707), (-0.5, 1.207), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5)], [[11, 12, 0, 6], [1, 2, 3, 4], [1, 4, 5, 0], [7, 8, 9, 10, 11], [0, 5, 6], [6, 7, 11]])],
    'K': [([(4.159, -0.5), (4.5, -0.259), (4.5, 0.159), (2.169, 3.462), (4.5, 5.793), (4.5, 6.207), (4.207, 6.5), (3.793, 6.5), (0.5, 3.207), (0.5, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 1.993), (0.6, 1.893), (1.451, 2.744), (3.741, -0.5)], [[15, 16, 0, 1, 2, 3], [3, 4, 5, 6, 7, 8, 13, 14, 15], [8, 9, 10, 11, 12, 13]])],
    'L': [([(0.5, 0.5), (0.5, 6.5), (-0.5, 6.5), (-0.5, -0.5), (4.5, -0.5), (4.5, 0.5)], [[4, 5, 0, 3], [0, 1, 2, 3]])],
    'M': [([(2.0, 3.901), (0.268, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 4.349), (2.0, 2.099), (3.5, 4.349), (3.5, -0.5), (4.5, -0.5), (4.5, 6.5), (3.732, 6.5)], [[10, 11, 0, 6, 7], [0, 1, 2, 5, 6], [2, 3, 4, 5], [7, 8, 9, 10]])],
    'N': [([(3.5, 1.651), (0.268, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 4.349), (3.732, -0.5), (4.5, -0.5), (4.5, 6.5), (3.5, 6.5)], [[8, 9, 0, 7], [0, 1, 2, 5, 6, 7], [2, 3, 4, 5]])],
    'O': [([(2.0, 6.5), (2.0, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 1.207), (2.793, 0.5), (2.0, 0.5), (2.0, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 5.207), (3.207, 6.5)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(-0.5, 0.793), (0.793, -0.5), (2.0, -0.5), (2.0, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 4.793), (1.207, 5.5), (2.0, 5.5), (2.0, 6.5), (0.793, 6.5), (-0.5, 5.207)], [[10, 11, 0, 6], [0, 1, 2, 4, 5], [2, 3, 4], [7, 8, 9, 10], [0, 5, 6], [6, 7, 10]])],
    'P': [([(1.885, 6.5), (1.885, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (2.793, 3.5), (1.885, 3.5), (1.885, 2.5), (3.207, 2.5), (4.5, 3.793), (4.5, 5.207), (3.207, 6.5)], [[10, 11, 0, 2, 3, 9], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [9, 3, 4]]), ([(-0.5, -0.5), (0.5, -0.5), (0.5, 2.5), (1.885, 2.5), (1.885, 3.5), (0.5, 3.5), (0.5, 5.5), (1.885, 5.5), (1.885, 6.5), (-0.5, 6.5)], [[9, 0, 1, 2, 5, 6], [2, 3, 4, 5], [6, 7, 8, 9]])],
    'Q': [([(1.693, 1.6), (1.925, 1.367), (1.925, 1.833)], [[1, 2, 0]]), ([(1.925, -0.5), (1.925, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 4.793), (1.207, 5.5), (1.925, 5.5), (1.925, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 0.793), (0.793, -0.5)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(4.407, -0.7), (4.7, -0.407), (4.7, 0.007), (4.207, 0.5), (4.5, 0.793), (4.5, 5.207), (3.207, 6.5), (1.925, 6.5), (1.925, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 1.207), (2.4, 2.307), (1.925, 1.833), (1.925, 1.367), (2.793, 0.5), (1.925, 0.5), (1.925, -0.5), (3.207, -0.5), (3.5, -0.207), (3.993, -0.7)], [[19, 20, 0, 1, 2, 3, 11, 15], [3, 4, 5, 10, 11], [5, 6, 7, 9, 10], [7, 8, 9], [11, 12, 13, 14, 15], [15, 16, 17, 18, 19]])],
    'R': [([(1.884, 2.273), (1.884, 3.523), (1.849, 3.5), (0.5, 3.5), (0.5, 5.5), (1.884, 5.5), (1.884, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 2.5), (1.732, 2.5)], [[11, 0, 1, 2], [11, 2, 3, 10], [4, 5, 6, 7], [4, 7, 8, 9, 10, 3]]), ([(4.151, -0.5), (4.5, -0.268), (4.5, 0.151), (2.934, 2.5), (3.207, 2.5), (4.5, 3.793), (4.5, 5.207), (3.207, 6.5), (1.884, 6.5), (1.884, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (2.793, 3.5), (2.268, 3.5), (2.139, 3.693), (1.884, 3.523), (1.884, 2.273), (3.732, -0.5)], [[17, 18, 0, 1, 2, 3], [3, 4, 5, 6, 12, 13], [6, 7, 8, 10, 11], [8, 9, 10], [14, 15, 16, 17, 3], [6, 11, 12], [13, 14, 3]])],
    'S': [([(1.207, 5.5), (2.793, 5.5), (4.0, 4.293), (4.5, 4.793), (4.5, 5.207), (3.207, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 3.793), (0.793, 2.5), (2.793, 2.5), (3.5, 1.793), (3.5, 1.207), (2.793, 0.5), (1.207, 0.5), (0.0, 1.707), (-0.5, 1.207), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 2.207), (3.207, 3.5), (1.207, 3.5), (0.5, 4.207), (0.5, 4.793)], [[1, 2, 3, 4, 5], [1, 5, 6, 0], [6, 7, 8, 25, 0], [8, 9, 10, 23], [14, 15, 16, 17, 18], [14, 18, 19, 13], [19, 20, 21, 12, 13], [21, 22, 23, 10], [24, 25, 8], [11, 12, 21], [23, 24, 8], [10, 11, 21]])],
    'T': [([(1.5, -0.5), (2.5, -0.5), (2.5, 5.5), (4.5, 5.5), (4.5, 6.5), (-0.5, 6.5), (-0.5, 5.5), (1.5, 5.5)], [[7, 0, 1, 2], [2, 3, 4, 5, 6, 7]])],
    'U': [([(1.207, 0.5), (0.5, 1.207), (0.5, 6.5), (-0.5, 6.5), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 6.5), (3.5, 6.5), (3.5, 1.207), (2.793, 0.5)], [[1, 2, 3, 4], [1, 4, 5, 0], [5, 6, 7, 11], [7, 8, 9, 10], [7, 10, 11], [5, 11, 0]])],
    'V': [([(2.0, 1.581), (0.36, 6.5), (-0.081, 6.5), (-0.5, 6.36), (-0.5, 5.919), (1.64, -0.5), (2.36, -0.5), (4.5, 5.919), (4.5, 6.36), (4.081, 6.5), (3.64, 6.5)], [[9, 10, 0, 5, 6, 7, 8], [0, 1, 2, 3, 4, 5]])],
    'W': [([(1.813, 4.7), (1.067, 2.257), (0.431, 6.5), (-0.037, 6.5), (-0.5, 6.431), (-0.5, 5.963), (0.469, -0.5), (1.27, -0.5), (2.0, 1.889), (2.73, -0.5), (3.531, -0.5), (4.5, 5.963), (4.5, 6.431), (4.037, 6.5), (3.569, 6.5), (2.933, 2.257), (2.187, 4.7)], [[15, 16, 0, 1, 8], [1, 2, 3, 4, 5, 6, 7], [1, 7, 8], [8, 9, 10, 15], [10, 11, 12, 13, 14, 15]])],
    'X': [([(4.151, -0.5), (4.5, -0.268), (4.5, 0.151), (2.601, 3.0), (4.5, 5.849), (4.5, 6.268), (4.151, 6.5), (3.732, 6.5), (2.0, 3.901), (0.268, 6.5), (-0.151, 6.5), (-0.5, 6.268), (-0.5, 5.849), (1.399, 3.0), (-0.5, 0.151), (-0.5, -0.268), (-0.151, -0.5), (0.268, -0.5), (2.0, 2.099), (3.732, -0.5)], [[18, 19, 0, 1, 2, 3], [18, 3, 4, 5, 6, 7, 8], [18, 8, 9, 10, 11, 12, 13], [18, 13, 14, 15, 16, 17]])],
    'Y': [([(1.5, -0.5), (2.5, -0.5), (2.5, 2.849), (4.5, 5.849), (4.5, 6.268), (4.151, 6.5), (3.732, 6.5), (2.0, 3.901), (0.268, 6.5), (-0.151, 6.5), (-0.5, 6.268), (-0.5, 5.849), (1.5, 2.849)], [[12, 0, 1, 2], [12, 2, 3, 4, 5, 6, 7], [12, 7, 8, 9, 10, 11]])],
    'Z': [([(0.934, 0.5), (4.5, 5.849), (4.5, 6.5), (-0.5, 6.5), (-0.5, 5.5), (3.066, 5.5), (-0.5, 0.151), (-0.5, -0.5), (4.5, -0.5), (4.5, 0.5)], [[8, 9, 0, 7], [0, 1, 2, 5, 6, 7], [2, 3, 4, 5]])],
    '0': [([(2.0, 6.5), (2.0, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 1.207), (2.793, 0.5), (2.0, 0.5), (2.0, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 5.207), (3.207, 6.5)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(-0.5, 0.793), (0.793, -0.5), (2.0, -0.5), (2.0, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 4.793), (1.207, 5.5), (2.0, 5.5), (2.0, 6.5), (0.793, 6.5), (-0.5, 5.207)], [[10, 11, 0, 6], [0, 1, 2, 4, 5], [2, 3, 4], [7, 8, 9, 10], [0, 5, 6], [6, 7, 10]])],
    '1': [([(4.1, -0.5), (4.1, 0.5), (2.7, 0.5), (2.7, 6.5), (1.993, 6.5), (0.093, 4.6), (0.8, 3.893), (1.7, 4.793), (1.7, 0.5), (0.3, 0.5), (0.3, -0.5)], [[9, 10, 0, 1, 2, 8], [2, 3, 4, 7, 8], [4, 5, 6, 7]])],
    '2': [([(3.207, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 4.793), (0.0, 4.293), (1.207, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (-0.5, 0.207), (-0.5, -0.5), (4.5, -0.5), (4.5, 0.5), (1.207, 0.5), (4.5, 3.793), (4.5, 5.207)], [[14, 15, 0, 6, 7], [0, 1, 2, 3, 5], [3, 4, 5], [8, 9, 10, 13, 14], [10, 11, 12, 13], [0, 5, 6], [14, 7, 8]])],
    '3': [([(3.207, -0.5), (4.5, 0.793), (4.5, 2.207), (3.707, 3.0), (4.5, 3.793), (4.5, 5.207), (3.207, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 4.793), (0.0, 4.293), (1.207, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (2.793, 3.5), (0.9, 3.5), (0.9, 2.5), (2.793, 2.5), (3.5, 1.793), (3.5, 1.207), (2.793, 0.5), (1.207, 0.5), (0.0, 1.707), (-0.5, 1.207), (-0.5, 0.793), (0.793, -0.5)], [[25, 26, 0, 22, 24], [0, 1, 2, 20, 21], [3, 4, 5, 13, 14], [5, 6, 7, 12], [7, 8, 9, 10, 11], [7, 11, 12], [15, 16, 17, 18], [15, 18, 19, 3, 14], [22, 23, 24], [5, 12, 13], [21, 22, 0], [3, 19, 20, 2]])],
    '4': [([(1.991, 5.447), (1.991, 3.727), (2.5, 4.44), (2.5, 2.3), (1.991, 2.3), (1.991, 1.3), (2.5, 1.3), (2.5, -0.5), (3.5, -0.5), (3.5, 1.3), (4.5, 1.3), (4.5, 2.3), (3.5, 2.3), (3.5, 6.5), (2.743, 6.5)], [[13, 14, 0, 1, 2], [13, 2, 3, 6, 7, 8, 9, 12], [3, 4, 5, 6], [9, 10, 11, 12]]), ([(-0.5, 1.3), (1.991, 1.3), (1.991, 2.3), (0.972, 2.3), (1.991, 3.727), (1.991, 5.447), (-0.5, 1.96)], [[5, 6, 0, 3, 4], [0, 1, 2, 3]])],
    '5': [([(0.5, 3.9), (0.5, 5.5), (4.5, 5.5), (4.5, 6.5), (-0.5, 6.5), (-0.5, 2.9), (2.793, 2.9), (3.5, 2.193), (3.5, 1.207), (2.793, 0.5), (1.207, 0.5), (0.0, 1.707), (-0.5, 1.207), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 2.607), (3.207, 3.9)], [[17, 18, 0, 6], [1, 2, 3, 4], [1, 4, 5, 0], [10, 11, 12, 13, 14], [10, 14, 15, 9], [15, 16, 17, 8], [0, 5, 6], [17, 6, 7], [17, 7, 8], [8, 9, 15]])],
    '6': [([(1.951, 3.9), (1.951, 2.9), (2.793, 2.9), (3.5, 2.193), (3.5, 1.207), (2.793, 0.5), (1.951, 0.5), (1.951, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 2.607), (3.207, 3.9)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(1.951, 6.5), (1.951, 5.5), (2.793, 5.5), (4.0, 4.293), (4.5, 4.793), (4.5, 5.207), (3.207, 6.5)], [[5, 6, 0, 2, 3, 4], [0, 1, 2]]), ([(-0.5, 0.793), (0.793, -0.5), (1.951, -0.5), (1.951, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 2.9), (1.951, 2.9), (1.951, 3.9), (0.5, 3.9), (0.5, 4.793), (1.207, 5.5), (1.951, 5.5), (1.951, 6.5), (0.793, 6.5), (-0.5, 5.207)], [[14, 15, 0, 10], [0, 1, 2, 4, 5], [2, 3, 4], [6, 7, 8, 9], [11, 12, 13, 14], [0, 5, 6, 9, 10], [10, 11, 14]])],
    '7': [([(4.5, 5.896), (4.5, 6.5), (-0.5, 6.5), (-0.5, 5.5), (3.238, 5.5), (0.742, -0.26), (1.296, -0.5), (1.728, -0.5)], [[6, 7, 0, 1, 4, 5], [1, 2, 3, 4]])],
    '8': [([(2.0, 6.5), (2.0, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (2.793, 3.5), (2.0, 3.5), (2.0, 2.5), (2.793, 2.5), (3.5, 1.793), (3.5, 1.207), (2.793, 0.5), (2.0, 0.5), (2.0, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 2.207), (3.707, 3.0), (4.5, 3.793), (4.5, 5.207), (3.207, 6.5)], [[19, 20, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 17, 4], [11, 12, 13, 14], [11, 14, 15, 16, 10], [17, 18, 19, 3, 4], [10, 16, 17, 9]]), ([(-0.5, 5.207), (-0.5, 3.793), (0.293, 3.0), (-0.5, 2.207), (-0.5, 0.793), (0.793, -0.5), (2.0, -0.5), (2.0, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 1.793), (1.207, 2.5), (2.0, 2.5), (2.0, 3.5), (1.207, 3.5), (0.5, 4.207), (0.5, 4.793), (1.207, 5.5), (2.0, 5.5), (2.0, 6.5), (0.793, 6.5)], [[19, 20, 0, 1, 16, 17], [2, 3, 4, 11], [4, 5, 6, 8, 9], [6, 7, 8], [11, 12, 13, 14], [11, 14, 15, 2], [17, 18, 19], [4, 9, 10], [11, 10, 4], [16, 1, 2, 15]])],
    '9': [([(2.049, -0.5), (2.049, 0.5), (1.207, 0.5), (0.0, 1.707), (-0.5, 1.207), (-0.5, 0.793), (0.793, -0.5)], [[5, 6, 0, 2, 3, 4], [0, 1, 2]]), ([(2.049, 2.1), (2.049, 3.1), (1.207, 3.1), (0.5, 3.807), (0.5, 4.793), (1.207, 5.5), (2.049, 5.5), (2.049, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 3.393), (0.793, 2.1)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(2.793, 0.5), (2.049, 0.5), (2.049, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 5.207), (3.207, 6.5), (2.049, 6.5), (2.049, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 3.1), (2.049, 3.1), (2.049, 2.1), (3.5, 2.1), (3.5, 1.207)], [[0, 1, 2, 3], [0, 3, 4, 15], [4, 5, 6, 10], [6, 7, 8, 9], [6, 9, 10], [11, 12, 13, 14], [4, 10, 11, 14, 15]])],
    '-': [([(3.7, 3.5), (0.3, 3.5), (0.3, 2.5), (3.7, 2.5)], [[2, 3, 0, 1]])],
    '.': [([(1.5, 0.9), (1.5, -0.5), (2.5, -0.5), (2.5, 0.9)], [[2, 3, 0, 1]])],
    '/': [([(3.3, 6.5), (-0.276, -0.206), (0.275, -0.5), (0.7, -0.5), (4.276, 6.206), (3.725, 6.5)], [[4, 5, 0, 1, 2, 3]])],
    '&': [([(1.545, 6.452), (1.545, 5.038), (2.007, 5.5), (2.35, 5.5), (2.7, 5.033), (2.7, 4.827), (1.832, 4.067), (1.545, 4.488), (1.545, 2.487), (1.641, 2.572), (2.642, 1.103), (2.16, 0.5), (1.545, 0.5), (1.545, -0.5), (2.64, -0.5), (3.232, 0.239), (3.736, -0.5), (4.154, -0.5), (4.5, -0.264), (4.5, 0.154), (3.885, 1.056), (4.5, 1.825), (4.5, 2.24), (3.922, 2.703), (3.296, 1.92), (2.399, 3.235), (3.7, 4.373), (3.7, 5.367), (2.85, 6.5), (1.593, 6.5)], [[28, 29, 0, 1, 2], [28, 2, 3], [28, 3, 4], [28, 4, 5, 27], [6, 7, 8, 9], [6, 9, 10, 25], [11, 12, 13, 14, 15], [15, 16, 17, 18, 19, 20], [20, 21, 22, 23, 24], [20, 24, 25, 10, 15], [25, 26, 27, 5, 6], [10, 11, 15]]), ([(0.5, 5.407), (0.5, 4.246), (1.074, 3.404), (-0.5, 2.027), (-0.5, 0.793), (0.793, -0.5), (1.545, -0.5), (1.545, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 1.573), (1.545, 2.487), (1.545, 4.488), (1.5, 4.554), (1.5, 4.993), (1.545, 5.038), (1.545, 6.452)], [[15, 16, 0, 1, 14], [2, 3, 4, 10], [4, 5, 6, 8, 9], [6, 7, 8], [10, 11, 12, 13, 2], [14, 1, 2, 13], [4, 9, 10]])],
    '^': [([(1.5, 6.5), (1.5, 6.133), (-0.5, 2.633), (-0.5, 2.21), (0.186, 1.818), (1.5, 4.117), (1.5, -0.5), (2.5, -0.5), (2.5, 4.117), (3.814, 1.818), (4.5, 2.21), (4.5, 2.633), (2.5, 6.133), (2.5, 6.5)], [[12, 13, 0, 1], [12, 1, 2, 3, 4, 5], [12, 5, 6, 7, 8], [8, 9, 10, 11, 12]])],
}
FONT = GLYPHS


def text_strokes(text, height, origin, eu, ev, en, depth, paint, centre=True):
    """Raised block letters on a flat face: origin is the middle (or left end) of the text's baseline. Each
    letter is a proper outline pushed out (sunk 1 mm into the surface so it joins it) - clean corners."""
    unit = height / 6.0
    adv = 5.6 * unit
    total = adv * len(text) - 1.6 * unit
    x0 = -total / 2.0 if centre else 0.0
    out = []

    def P(u, v, t):
        return v_add(origin, v_add(v_add(v_mul(eu, u), v_mul(ev, v)), v_mul(en, t)))
    for k, ch in enumerate(text.upper()):
        for poly, parts in GLYPHS.get(ch, []):
            uv = [(x0 + k * adv + x * unit, y * unit) for x, y in poly]
            bot = [P(u, v, -1.0) for u, v in uv]
            top = [P(u, v, depth) for u, v in uv]
            sol = Solid(paint)
            for ix in parts:
                sol.add([top[i] for i in ix])
                sol.add([bot[i] for i in reversed(ix)])
            n = len(uv)
            for i in range(n):
                j = (i + 1) % n
                sol.add([bot[i], bot[j], top[j], top[i]])
            out.append(sol.fix())
    return out


def text_round(text, height, centre, axis_z, radius, facing, depth, paint, taper=0.0):
    """Raised letters round a cylinder (axis up z), each letter on its own flat, centred on the angle facing.
    taper: how much the radius grows per mm up (a tapered bucket), so the letters lie on the side."""
    unit = height / 6.0
    adv = 5.6 * unit
    out = []
    n = len(text)
    a0 = math.atan2(facing[1], facing[0])
    for k, ch in enumerate(text):
        da = (k - (n - 1) / 2.0) * adv / radius
        a = a0 + da
        er = (math.cos(a), math.sin(a), 0.0)
        eu = (-math.sin(a), math.cos(a), 0.0)
        ev = v_norm((er[0] * taper, er[1] * taper, 1.0))
        en = v_cross(eu, ev)
        o = (centre[0] + er[0] * radius, centre[1] + er[1] * radius, axis_z)
        out += text_strokes(ch, height, o, eu, ev, en, depth, paint)
    return out


def rivet(p, n, size, paint):
    return revolve([(0.0, size * 0.5), (size * 0.4, size * 0.42), (size * 0.7, 0.0)], axis_from=v_sub(p, v_mul(n, size * 0.2)),
                   axis=n, n=8, paint=paint)




# ---------------------------------------------------------------------------
# Helpers for furniture: turned legs, vessels (cups, pans, baths), outlines pushed out, curved bands
# ---------------------------------------------------------------------------
SIDES = [16]          # how round round things are: set from 'Roundness' at each build
WALL = [0.0]          # the thinnest a wall, board, rim or blade may be (mm): set from 'Thicken walls and boards'


def wt(t):
    return max(t, WALL[0])


def nr():
    return SIDES[0]


# turned profiles: (part of the length, part of the radius)
TURN = {
    'leg': [(0.0, 0.72), (0.03, 0.8), (0.05, 1.0), (0.1, 1.0), (0.12, 0.78), (0.45, 0.9), (0.72, 1.0), (0.76, 1.18),
            (0.8, 0.85), (0.84, 1.0), (1.0, 1.0)],
    'windsor': [(0.0, 0.7), (0.25, 0.95), (0.55, 1.0), (0.6, 0.72), (0.66, 1.05), (0.72, 0.75), (0.86, 0.9), (1.0, 0.6)],
    'spindle': [(0.0, 0.75), (0.35, 1.1), (0.65, 0.95), (1.0, 0.7)],
    'bulb': [(0.0, 0.7), (0.06, 0.85), (0.1, 0.7), (0.3, 1.05), (0.45, 1.35), (0.6, 1.0), (0.66, 0.75), (0.72, 0.95),
             (0.76, 0.78), (0.8, 1.0), (1.0, 1.0)],
    'baluster': [(0.0, 1.3), (0.06, 1.3), (0.08, 0.9), (0.3, 1.35), (0.5, 0.95), (0.8, 0.7), (0.86, 0.95), (0.9, 0.7),
                 (0.97, 1.0), (1.0, 1.0)],
    'plain': [(0.0, 1.0), (1.0, 1.0)],
    'taper': [(0.0, 0.65), (1.0, 1.0)],
    'finial': [(0.0, 1.0), (0.3, 1.0), (0.4, 0.6), (0.7, 1.5), (0.92, 0.9), (1.0, 0.0)],
}


def turned(a, b, r, style='leg', paint='wood', n=None):
    """A turned leg, spindle or post from a to b, radius r at its widest normal part."""
    r = max(r, THICK[0])
    d = v_sub(b, a)
    L = v_len(d)
    if L < 1e-6:
        return Solid(paint)
    d = v_norm(d)
    st = [(f * L, k * r) for f, k in TURN.get(style, TURN['plain'])]
    return revolve(st, axis_from=a, axis=d, n=n or nr(), paint=paint, up0=perp_up(d))


def bar(a, b, r, paint='wood', n=None):
    """A plain round rod (stretcher, rail) from a to b."""
    return cyl(a, b, r, n=n or max(8, nr() // 2), paint=paint, up0=perp_up(v_norm(v_sub(b, a))))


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


def rrect(w, d, r, segs=4, cx=0.0, cy=0.0):
    """A rounded-corner rectangle outline (w x d, corner radius r) round cx, cy."""
    r = max(0.0, min(r, w / 2 - 0.01, d / 2 - 0.01))
    out = []
    for (sx, sy, a0) in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        ccx, ccy = cx + sx * (w / 2 - r), cy + sy * (d / 2 - r)
        if r < 0.01:
            out.append((cx + sx * w / 2, cy + sy * d / 2))
            continue
        for k in range(segs + 1):
            a = math.radians(a0 + 90.0 * k / segs)
            out.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
    return out


def ellipse_pts(rx, ry, n=32, cx=0.0, cy=0.0):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def slab(poly, z0, z1, paint='wood'):
    """A flat outline (in plan) from z0 up to z1."""
    return extrude(poly, z0, z1, axes='xyz', paint=paint)


def rbox(x0, x1, y0, y1, z0, z1, r, paint='wood'):
    """A box with its upright edges rounded."""
    return slab(rrect(x1 - x0, y1 - y0, r, 3, (x0 + x1) / 2, (y0 + y1) / 2), z0, z1, paint)


def band(path2d, w, d0, d1, axes='yzx', paint='wood'):
    """A strip w wide following a 2D path, pushed out from d0 to d1 (a rocker, a curved slat, a bench end)."""
    left, right = [], []
    n = len(path2d)
    for k in range(n):
        a = path2d[max(0, k - 1)]
        b = path2d[min(n - 1, k + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / L * w / 2, tx / L * w / 2
        left.append((path2d[k][0] + nx, path2d[k][1] + ny))
        right.append((path2d[k][0] - nx, path2d[k][1] - ny))
    return extrude(left + list(reversed(right)), d0, d1, axes=axes, paint=paint)


def knob(p, r, out=(0.0, -1.0, 0.0), paint='brass'):
    """A round drawer knob on a face, standing out along `out`."""
    return revolve([(0.0, r * 0.55), (r * 0.4, r * 0.45), (r * 0.9, r), (r * 1.4, r * 0.8), (r * 1.6, 0.0)],
                   axis_from=v_sub(p, v_mul(out, 1.0)), axis=out, n=max(8, nr() // 2), paint=paint)


def drawer(x0, x1, z0, z1, yf, n_knobs=2, paint='wood', handle='brass', cup=False):
    """A drawer front standing a little proud of the face at yf (front is -y), with knobs or cup handles."""
    out = [box(x0 + 4.0, x1 - 4.0, yf - 6.0, yf + 1.0, z0 + 4.0, z1 - 4.0, paint=paint)]
    zc = (z0 + z1) / 2
    xs = [(x0 + x1) / 2] if n_knobs == 1 else [x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75]
    for x in xs:
        if cup:
            out.append(box(x - 35.0, x + 35.0, yf - 14.0, yf - 5.0, zc - 6.0, zc + 12.0, paint=handle))
        else:
            out.append(knob((x, yf - 6.0, zc), max(9.0, (z1 - z0) * 0.08), paint=handle))
    return out


def panel_door(x0, x1, z0, z1, yf, paint='wood', handle_x=None):
    """A panelled door on a face at yf: the frame proud, the panel sunk, and a knob."""
    out = [box(x0 + 3.0, x1 - 3.0, yf - 5.0, yf + 1.0, z0 + 3.0, z1 - 3.0, paint=paint)]
    m = min(60.0, (x1 - x0) * 0.18)
    out.append(box(x0 + m, x1 - m, yf - 9.0, yf - 4.0, z0 + m, z1 - m, paint=paint))
    if handle_x is not None:
        out.append(knob((handle_x, yf - 5.0, (z0 + z1) / 2), 12.0))
    return out


def vessel(prof, wall, base, paint='china', n=None, at=(0.0, 0.0, 0.0), sx=1.0, sy=1.0, inner_paint=None, lip=0.0):
    """A hollow pot turned round z: prof = [(z, outer radius)] going up; the walls are `wall` thick and the
    inside floor is `base` up. Open at the top (cup, pan, bowl, bath, bucket)."""
    n = n or nr()
    wall = max(wall, WALL[0], 0.4)
    ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]

    ztop = prof[-1][0]
    zl = ztop - max(10.0, (ztop - prof[0][0]) * 0.25)

    def ring(z, r):
        out_ = []
        for a in ang:
            rr = r
            zz = z
            if lip and z > zl:
                f = ((z - zl) / (ztop - zl)) * max(0.0, math.cos(a)) ** 6
                rr = r + lip * f
                zz = z + lip * 0.35 * f
            out_.append((at[0] + sx * rr * math.cos(a), at[1] + sy * rr * math.sin(a), at[2] + zz))
        return out_

    def r_at(z):
        for (za, ra), (zb, rb) in zip(prof[:-1], prof[1:]):
            if za <= z <= zb and zb > za:
                return ra + (rb - ra) * (z - za) / (zb - za)
        return prof[-1][1]
    outer = [ring(z, r) for z, r in prof]
    zs = [base] + [z for z, _r in prof if z > base + 0.5]
    inner = [ring(z, max(0.3, r_at(z) - wall)) for z in zs]
    ip = inner_paint or paint
    sol = Solid(paint)
    for k in range(len(outer) - 1):
        r0, r1 = outer[k], outer[k + 1]
        for i in range(n):
            j = (i + 1) % n
            sol.add([r0[i], r0[j], r1[j], r1[i]])
    for k in range(len(inner) - 1):
        q0, q1 = inner[k], inner[k + 1]
        for i in range(n):
            j = (i + 1) % n
            sol.add([q1[i], q1[j], q0[j], q0[i]], ip)
    for i in range(n):
        j = (i + 1) % n
        sol.add([outer[-1][i], outer[-1][j], inner[-1][j], inner[-1][i]])
    sol.add(list(reversed(outer[0])))
    sol.add(list(inner[0]), ip)
    return sol.fix()


def solid_turned(prof, paint='china', n=None, at=(0.0, 0.0, 0.0), sx=1.0, sy=1.0):
    """A solid turned round z: prof = [(z, r)] going up (a lid, a teapot body, a plate)."""
    out = revolve(prof, axis_from=at, axis=Z, n=n or nr(), paint=paint)
    if sx != 1.0 or sy != 1.0:
        out = out.mapped(lambda p: (at[0] + (p[0] - at[0]) * sx, at[1] + (p[1] - at[1]) * sy, p[2]))
    return out


def loop_handle(c, plane_u, plane_v, ru, rv, r, a0, a1, paint='china', segs=12):
    """A curved handle: part of an ellipse (ru by rv) round c in the plane of plane_u, plane_v."""
    pts = [v_add(c, v_add(v_mul(plane_u, ru * math.cos(a0 + (a1 - a0) * k / segs)),
                          v_mul(plane_v, rv * math.sin(a0 + (a1 - a0) * k / segs)))) for k in range(segs + 1)]
    rr = max(r, THICK[0])
    return sweep(pts, [rr] * len(pts), n=8, paint=paint, up0=v_cross(plane_u, plane_v))


def curve_rod(pts, r, paint, n=8):
    rr = max(r, THICK[0])
    return sweep(pts, [rr] * len(pts), n=n, paint=paint, up0=perp_up(v_norm(v_sub(pts[1], pts[0]))))


def spout(base, d0, length, r0, r1, rise, paint='china', segs=8):
    """A tapering spout from base, setting off along d0 (flat), curving up by rise over its length."""
    d0 = v_norm(d0)
    pts, rad = [], []
    for k in range(segs + 1):
        t = k / segs
        p = v_add(base, v_add(v_mul(d0, length * t), (0.0, 0.0, rise * t * t)))
        pts.append(p)
        rad.append(max(r0 + (r1 - r0) * t, THICK[0]))
    return sweep(pts, rad, n=10, paint=paint, up0=Z)


def lerp3(a, b, t):
    return v_lerp(a, b, t)


def rot_z(sols, ang, about=(0.0, 0.0, 0.0)):
    c, s = math.cos(ang), math.sin(ang)

    def fn(p):
        x, y = p[0] - about[0], p[1] - about[1]
        return (about[0] + c * x - s * y, about[1] + s * x + c * y, p[2])
    return [so.mapped(fn) for so in sols]


def moved(sols, d):
    return [so.mapped(lambda p: (p[0] + d[0], p[1] + d[1], p[2] + d[2])) for so in sols]


def scaled(sols, s):
    return [so.mapped(lambda p: (p[0] * s, p[1] * s, p[2] * s)) for so in sols]


def bez(pts, n=12):
    """Points along a smooth Bezier curve through control points pts."""
    out = []
    m = len(pts) - 1
    for k in range(n + 1):
        t = k / float(n)
        p = [0.0, 0.0, 0.0]
        for i, q in enumerate(pts):
            b = math.comb(m, i) * (t ** i) * ((1 - t) ** (m - i))
            for j in range(3):
                p[j] += b * q[j]
        out.append(tuple(p))
    return out


def handle_c(top, bot, out_dir, reach, r, paint='china'):
    """A C handle from top to bottom (both ends just inside the pot's wall), bowing out along out_dir by reach."""
    o = v_norm(out_dir)
    p1 = v_add(top, v_add(v_mul(o, reach * 1.25), (0.0, 0.0, reach * 0.15)))
    p2 = v_add(bot, v_add(v_mul(o, reach * 1.25), (0.0, 0.0, -reach * 0.1)))
    pts = bez([v_sub(top, v_mul(o, r)), p1, p2, v_sub(bot, v_mul(o, r))], 14)
    return curve_rod(pts, r, paint)


# ---------------------------------------------------------------------------
# Chairs and seats. The front of everything is towards -y (the way the Preview looks at it).
# ---------------------------------------------------------------------------
def _splay_legs(top_pts, bot_pts, r, style, paint='wood'):
    return [turned(b, t, r, style, paint) for t, b in zip(top_pts, bot_pts)]


def _h_stretchers(legs_top, legs_bot, z, r, paint='wood'):
    """The H stretcher: a rail between front and back legs each side, and one across between them."""
    def at(k):
        t, b = legs_top[k], legs_bot[k]
        f = (z - b[2]) / ((t[2] - b[2]) or 1.0)
        return v_lerp(b, t, f)
    fl, fr, br, bl = at(0), at(1), at(2), at(3)
    out = [bar(fl, bl, r, paint), bar(fr, br, r, paint)]
    ml, mr = v_lerp(fl, bl, 0.45), v_lerp(fr, br, 0.45)
    out.append(turned(ml, mr, r * 1.15, 'spindle', paint))
    return out


def saddle_seat(w, d, z0, z1, paint='wood'):
    """A Windsor's carved seat: a shield shape, wider at the back, with a rounded front edge."""
    pts = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        x = w / 2 * math.cos(a)
        y = d / 2 * math.sin(a)
        if y > 0:
            x *= 1.0
        else:
            x *= 0.9 + 0.1 * (1 + math.sin(a))
        pts.append((x, y))
    out = [slab(pts, z0, z1 - 6.0, paint)]
    out.append(slab([(x * 0.94, y * 0.94 - 4.0) for x, y in pts], z1 - 7.0, z1, paint))     # the dished top, a step in
    return out


def windsor_chair(v, arms=False):
    """A hoop-back Windsor: carved seat, splayed turned legs with an H stretcher, a bent bow with seven
    spindles and (armchair) arms on turned supports."""
    zs, st = 440.0, 42.0
    out = saddle_seat(440.0, 400.0, zs - st, zs)
    tops = [(-130.0, -105.0, zs - st + 6), (130.0, -105.0, zs - st + 6), (140.0, 120.0, zs - st + 6), (-140.0, 120.0, zs - st + 6)]
    bots = [(-205.0, -185.0, 0.0), (205.0, -185.0, 0.0), (190.0, 195.0, 0.0), (-190.0, 195.0, 0.0)]
    out += _splay_legs(tops, bots, 19.0, 'windsor')
    out += _h_stretchers(tops, bots, 170.0, 11.0)
    # the bow: an arch from the seat's back corners up to the top, leaning back
    H = 980.0
    R = 185.0
    bow = []
    for k in range(1, 24):
        t = math.pi * k / 24
        bow.append((R * math.cos(t), 150.0 + 80.0 * math.sin(t), zs - 8.0 + (H - zs) * math.sin(t)))
    bow = [(R * 0.8, 125.0, zs - 30.0)] + bow + [(-R * 0.8, 125.0, zs - 30.0)]      # the ends go down into the seat
    out.append(curve_rod(bow, 13.0, 'wood'))
    # spindles into the bow
    for k in range(7):
        x = -R * 0.78 + k * (R * 1.56 / 6)
        t = math.acos(max(-1.0, min(1.0, x / R)))
        top = (x, 150.0 + 80.0 * math.sin(t), zs - 8.0 + (H - zs) * math.sin(t))
        out.append(turned((x * 0.95, 140.0, zs - 25.0), v_add(top, (0.0, 0.0, 8.0)), 8.0, 'spindle'))
    if arms:
        za = 660.0
        tb = math.asin(max(-1.0, min(1.0, (za - (zs - 8.0)) / (H - zs))))
        bx, by = R * math.cos(tb), 150.0 + 80.0 * math.sin(tb)          # where the arm meets the bow
        for s in (-1, 1):
            a = [(s * 200.0, -160.0, za), (s * 215.0, -40.0, za), (s * 200.0, 80.0, za), (s * (bx - 4.0), by, za)]
            out.append(curve_rod(a, 14.0, 'wood'))
            out.append(revolve([(0.0, 16.0), (10.0, 22.0), (24.0, 18.0), (30.0, 0.0)], axis_from=(s * 200.0, -165.0, za - 4.0),
                               axis=Z, n=nr(), paint='wood'))                  # the turned knob on the arm's end
            out.append(turned((s * 140.0, -115.0, zs - 25.0), (s * 200.0, -160.0, za + 4.0), 14.0, 'spindle'))  # inside the seat (1.6)
            out.append(turned((s * 180.0, -30.0, zs - 25.0), (s * 213.0, -40.0, za + 4.0), 8.0, 'spindle'))
    return [("Windsor armchair" if arms else "Windsor chair", out)]


def smokers_bow(v):
    """A smoker's bow (captain's) chair: a low horseshoe back and arm rail on short spindles - the pub,
    office and waiting room chair."""
    zs, st = 440.0, 42.0
    out = saddle_seat(460.0, 420.0, zs - st, zs)
    tops = [(-138.0, -112.0, zs - st + 6), (138.0, -112.0, zs - st + 6), (150.0, 130.0, zs - st + 6), (-150.0, 130.0, zs - st + 6)]
    bots = [(-215.0, -195.0, 0.0), (215.0, -195.0, 0.0), (200.0, 200.0, 0.0), (-200.0, 200.0, 0.0)]
    out += _splay_legs(tops, bots, 19.0, 'windsor')
    out += _h_stretchers(tops, bots, 170.0, 11.0)
    zr = 700.0
    rail = []
    for k in range(29):
        a = math.pi * (-0.15 + 1.3 * k / 28)
        rail.append((-245.0 * math.cos(a), 30.0 + 225.0 * math.sin(a), zr + 25.0 * math.sin(a)))
    rail = [(x, y, z) for x, y, z in rail]
    # the rail's back is a thick crest: two rods side by side, one above the other
    out.append(curve_rod(rail, 22.0, 'wood'))
    crest = [p for p in rail if p[1] > 150.0]
    out.append(curve_rod([(x, y, z + 28.0) for x, y, z in crest], 20.0, 'wood'))
    for k in range(11):
        a = math.pi * (-0.1 + 1.2 * k / 10)
        x, y = -238.0 * math.cos(a), 30.0 + 218.0 * math.sin(a)
        zt = zr + 25.0 * math.sin(a)
        out.append(turned((x * 0.78, 10.0 + (y - 10.0) * 0.78, zs - 25.0), (x, y, zt + 6.0), 10.0 if k in (0, 10) else 8.0,
                          'spindle'))
    return [("smoker's bow chair", out)]


def ladderback_chair(v):
    """A country ladder-back: tall turned back posts with four curved slats, a rush seat, turned front legs
    and two rows of stretchers."""
    zs = 440.0
    out = []
    W, Db = 460.0, 400.0
    for s in (-1, 1):
        out.append(turned((s * W / 2, Db / 2, 0.0), (s * (W / 2 - 10.0), Db / 2 + 30.0, 1050.0), 17.0, 'plain'))
        out.append(revolve(TURN_FINIAL(17.0), axis_from=(s * (W / 2 - 10.0), Db / 2 + 30.0, 1040.0), axis=Z, n=nr(),
                           paint='wood'))
        out.append(turned((s * (W / 2 + 10.0), -Db / 2, 0.0), (s * (W / 2 + 10.0), -Db / 2, zs + 30.0), 18.0, 'plain'))
        out.append(revolve(TURN_FINIAL(18.0, short=True), axis_from=(s * (W / 2 + 10.0), -Db / 2, zs + 26.0), axis=Z,
                           n=nr(), paint='wood'))
    # rails round the seat, and the rush seat wrapped over them
    for a, b in (((-W / 2 - 10, -Db / 2, zs), (W / 2 + 10, -Db / 2, zs)), ((-W / 2, Db / 2, zs), (W / 2, Db / 2, zs)),
                 ((-W / 2 - 10, -Db / 2, zs), (-W / 2, Db / 2, zs)), ((W / 2 + 10, -Db / 2, zs), (W / 2, Db / 2, zs))):
        out.append(bar(a, b, 13.0))
    seat = [(-W / 2 - 18.0, -Db / 2 - 8.0), (W / 2 + 18.0, -Db / 2 - 8.0), (W / 2 + 8.0, Db / 2 + 8.0), (-W / 2 - 8.0, Db / 2 + 8.0)]
    out.append(slab(seat, zs - 14.0, zs + 16.0, 'rush'))
    for k in range(5):                                                        # the rush weave's ridges
        f = (k + 1) / 6.0
        out.append(box(-W / 2 * (1 - f) - 4.0, W / 2 * (1 - f) + 4.0, -Db / 2 + Db * f / 2 - 3.0,
                       -Db / 2 + Db * f / 2 + 3.0, zs + 15.0, zs + 19.0, paint='rush'))
    for zz in (180.0, 280.0):                                                 # stretchers
        out.append(bar((-W / 2 - 10, -Db / 2, zz), (W / 2 + 10, -Db / 2, zz), 10.0))
        out.append(bar((-W / 2 - 10, -Db / 2, zz + 40), (-W / 2, Db / 2, zz + 40), 10.0))
        out.append(bar((W / 2 + 10, -Db / 2, zz + 40), (W / 2, Db / 2, zz + 40), 10.0))
    out.append(bar((-W / 2, Db / 2, 220.0), (W / 2, Db / 2, 220.0), 10.0))
    # four slats, bowed backwards, getting wider towards the top
    for k, zc in enumerate((600.0, 720.0, 840.0, 960.0)):
        y = Db / 2 + 30.0 * (zc / 1050.0)
        path = [(x, y + 25.0 * (1 - (x / (W / 2)) ** 2)) for x in [(-W / 2 + 12.0) + i * (W - 24.0) / 10 for i in range(11)]]
        out.append(band(path, 12.0, zc - 25.0 - 4.0 * k, zc + 25.0 + 4.0 * k, axes='xyz', paint='wood'))
    return [("ladder-back chair", out)]


def TURN_FINIAL(r, short=False):
    h = r * (2.2 if short else 3.4)
    return [(0.0, r), (h * 0.3, r * 0.75), (h * 0.65, r * 1.15), (h * 0.9, r * 0.7), (h, 0.0)]


def kitchen_chair(v):
    """A plain Victorian kitchen chair: turned legs, a flat wooden seat, a broad top rail and a middle bar on
    the back posts."""
    zs = 450.0
    W, Db = 430.0, 400.0
    out = [rbox(-W / 2 - 10, W / 2 + 10, -Db / 2 - 20, Db / 2 + 10, zs - 25.0, zs, 12.0)]
    for s in (-1, 1):
        out.append(turned((s * (W / 2 - 15.0), -Db / 2 + 10.0, 0.0), (s * (W / 2 - 15.0), -Db / 2 + 10.0, zs - 24.0), 20.0, 'leg'))
        out.append(sq((s * (W / 2 - 15.0), Db / 2 - 10.0, 0.0), (s * (W / 2 - 15.0), Db / 2 - 10.0, zs), 36.0))
        out.append(sq((s * (W / 2 - 15.0), Db / 2 - 10.0, zs - 1.0), (s * (W / 2 - 15.0), Db / 2 + 30.0, 900.0), 34.0, 30.0))
    for zz in (160.0,):
        out.append(bar((-W / 2 + 15, -Db / 2 + 10, zz), (W / 2 - 15, -Db / 2 + 10, zz), 11.0))
        out.append(bar((-W / 2 + 15, -Db / 2 + 10, zz + 40), (-W / 2 + 15, Db / 2 - 10, zz + 40), 11.0))
        out.append(bar((W / 2 - 15, -Db / 2 + 10, zz + 40), (W / 2 - 15, Db / 2 - 10, zz + 40), 11.0))
    out.append(box(-W / 2 - 20.0, W / 2 + 20.0, Db / 2 + 16.0, Db / 2 + 44.0, 790.0, 900.0, 'wood'))   # top rail
    out.append(box(-W / 2 + 10.0, W / 2 - 10.0, Db / 2 + 6.0, Db / 2 + 26.0, 640.0, 680.0, 'wood'))   # middle bar
    for k in range(3):                                                                                 # short spindles
        x = -60.0 + k * 60.0
        out.append(turned((x, Db / 2 + 15.0, 678.0), (x, Db / 2 + 28.0, 792.0), 9.0, 'spindle'))
    return [("kitchen chair", out)]


def balloon_back_chair(v):
    """A Victorian balloon-back dining chair: the round back on its posts, a stuffed seat, and turned front legs."""
    zs = 460.0
    W, Db = 440.0, 420.0
    out = []
    out.append(rbox(-W / 2 - 8, W / 2 + 8, -Db / 2 - 12, Db / 2, zs - 70.0, zs - 30.0, 30.0, 'wood'))        # seat rails
    out.append(rbox(-W / 2 - 4, W / 2 + 4, -Db / 2 - 8, Db / 2 - 4, zs - 32.0, zs + 10.0, 40.0, 'fabric'))   # stuffed seat
    out.append(rbox(-W / 2 + 15, W / 2 - 15, -Db / 2 + 10, Db / 2 - 20, zs + 8.0, zs + 22.0, 50.0, 'fabric'))
    for s in (-1, 1):
        out.append(turned((s * (W / 2 - 20.0), -Db / 2 + 15.0, 0.0), (s * (W / 2 - 20.0), -Db / 2 + 15.0, zs - 40.0), 22.0, 'bulb'))
        out.append(sq((s * (W / 2 - 22.0), Db / 2 + 30.0, 0.0), (s * (W / 2 - 22.0), Db / 2 - 18.0, zs - 40.0), 34.0))
        out.append(sq((s * (W / 2 - 22.0), Db / 2 - 18.0, zs - 41.0), (s * (W / 2 - 40.0), Db / 2 + 8.0, 620.0), 32.0, 26.0))
    # the balloon: a loop from post to post, waisted at the bottom
    loop = []
    for k in range(41):
        t = 2 * math.pi * k / 40
        x = 185.0 * math.sin(t)
        z = 790.0 + 150.0 * math.cos(t)
        if z < 700.0:
            x *= 0.85 + 0.15 * (z - 640.0) / 60.0
        loop.append((x, Db / 2 + 8.0 + 30.0 * ((z - 620.0) / 320.0), z))
    loop = [p for p in loop if p[2] >= 645.0]
    out.append(curve_rod(loop, 15.0, 'wood'))
    out.append(curve_rod([(-W / 2 + 40.0, Db / 2 + 8.0, 620.0), (-160.0, Db / 2 + 10.0, 665.0)], 15.0, 'wood'))
    out.append(curve_rod([(W / 2 - 40.0, Db / 2 + 8.0, 620.0), (160.0, Db / 2 + 10.0, 665.0)], 15.0, 'wood'))
    out.append(sq((-150.0, Db / 2 + 13.0, 670.0), (150.0, Db / 2 + 13.0, 670.0), 22.0, 40.0))            # the waist rail
    return [("balloon-back chair", out)]


def bankers_chair(v):
    """A wooden office swivel chair (banker's / clerk's chair): four splayed feet on castors, the column and
    spring, a saddle seat and a curved arm rail on spindles."""
    zs = 480.0
    out = []
    out.append(bar((0.0, 0.0, 70.0), (0.0, 0.0, zs - 110.0), 26.0, 'iron'))
    out.append(box(-70.0, 70.0, -70.0, 70.0, zs - 120.0, zs - 60.0, 'iron'))                        # the tilt spring box
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        d = (math.cos(a), math.sin(a), 0.0)
        foot = [(0.0, 0.0, 120.0), v_add(v_mul(d, 200.0), (0, 0, 100.0)), v_add(v_mul(d, 320.0), (0, 0, 60.0))]
        out.append(curve_rod(foot, 18.0, 'wood'))
        c = v_add(v_mul(d, 320.0), (0, 0, 0.0))
        out.append(bar(v_add(c, (0, 0, 30.0)), v_add(c, (0, 0, 62.0)), 10.0, 'iron'))
        out.append(revolve([(0.0, 0.0), (8.0, 22.0), (30.0, 28.0), (52.0, 22.0), (60.0, 0.0)], axis_from=(c[0], c[1], 0.0),
                           axis=Z, n=nr(), paint='iron'))                                    # castor
    out.append(revolve([(0.0, 30.0), (40.0, 70.0), (60.0, 70.0)], axis_from=(0.0, 0.0, 100.0), axis=Z, n=nr(), paint='iron'))
    out += saddle_seat(470.0, 440.0, zs - 60.0, zs)
    rail = []
    for k in range(25):
        a = math.pi * (-0.05 + 1.1 * k / 24)
        rail.append((-240.0 * math.cos(a), 10.0 + 220.0 * math.sin(a), 720.0 + 40.0 * math.sin(a)))
    out.append(curve_rod(rail, 22.0, 'wood'))
    out.append(curve_rod([(x, y, z + 40.0) for x, y, z in rail if y > 120.0], 20.0, 'wood'))
    for k in range(9):
        a = math.pi * (0.0 + 1.0 * k / 8)
        x, y = -232.0 * math.cos(a), 10.0 + 212.0 * math.sin(a)
        out.append(turned((x * 0.88, y * 0.88, zs - 25.0), (x, y, 726.0 + 40.0 * math.sin(a)), 10.0, 'spindle'))
    return [("office swivel chair", out)]


def milking_stool(v):
    """A three-legged stool: round seat, three splayed legs."""
    out = [solid_turned([(270.0, 140.0), (290.0, 150.0), (305.0, 145.0)], 'wood')]
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        t = (80.0 * math.cos(a), 80.0 * math.sin(a), 275.0)
        b = (150.0 * math.cos(a), 150.0 * math.sin(a), 0.0)
        out.append(turned(b, t, 17.0, 'taper'))
    return [("three-legged stool", out)]


def high_stool(v):
    """A tall clerk's or bar stool: square seat, four splayed legs, two rows of stretchers (the lower one a
    foot rest)."""
    zs = 760.0
    out = [rbox(-185, 185, -185, 185, zs - 35.0, zs, 20.0)]
    tops = [(-140.0, -140.0, zs - 30.0), (140.0, -140.0, zs - 30.0), (140.0, 140.0, zs - 30.0), (-140.0, 140.0, zs - 30.0)]
    bots = [(-210.0, -210.0, 0.0), (210.0, -210.0, 0.0), (210.0, 210.0, 0.0), (-210.0, 210.0, 0.0)]
    for t, b in zip(tops, bots):
        out.append(sq(b, t, 34.0))
    for zz, r in ((260.0, 12.0), (520.0, 10.0)):
        f = zz / (zs - 30.0)
        ps = [v_lerp(b, t, f) for t, b in zip(tops, bots)]
        for i in range(4):
            out.append(bar(ps[i], ps[(i + 1) % 4], r))
    return [("high stool", out)]


def _upholstered(W, D, zseat, zback, arm_h, arm_w, roll=True, wings=False, feet='turned', length=None):
    """An upholstered chair or settee body: base, seat cushion(s), back, rolled arms and short feet."""
    out = []
    L = length or W
    zb = 110.0
    out.append(rbox(-L / 2, L / 2, -D / 2, D / 2, zb, zseat - 90.0, 40.0, 'fabric'))                          # base
    n_cush = 1 if L < 1100 else (2 if L < 1700 else 3)
    cw = (L - 2 * arm_w) / n_cush
    for k in range(n_cush):
        x0 = -L / 2 + arm_w + k * cw
        out.append(rbox(x0 + 4.0, x0 + cw - 4.0, -D / 2 + 10.0, D / 2 - 180.0, zseat - 92.0, zseat, 45.0, 'fabric'))
    out.append(rbox(-L / 2 + arm_w - 10.0, L / 2 - arm_w + 10.0, D / 2 - 190.0, D / 2, zb + 50.0, zback, 50.0, 'fabric'))
    out.append(cyl((-L / 2 + arm_w - 10.0, D / 2 - 95.0, zback), (L / 2 - arm_w + 10.0, D / 2 - 95.0, zback), 95.0,
                   n=nr(), paint='fabric', up0=Z))                                                          # rounded top
    for s in (-1, 1):
        x0, x1 = (-L / 2, -L / 2 + arm_w) if s < 0 else (L / 2 - arm_w, L / 2)
        out.append(rbox(x0, x1, -D / 2, D / 2, zb, arm_h, 25.0, 'fabric'))
        if roll:
            xc = (x0 + x1) / 2 + s * 15.0
            out.append(cyl((xc, -D / 2 - 20.0, arm_h), (xc, D / 2 - 40.0, arm_h), arm_w / 2 + 20.0, n=nr(), paint='fabric', up0=Z))
            out.append(cyl((xc, -D / 2 - 24.0, arm_h), (xc, -D / 2 - 18.0, arm_h), arm_w / 2 + 6.0, n=nr(), paint='fabric', up0=Z))
        if wings:
            wing = [(D / 2 - 40.0, arm_h - 20.0), (D / 2 - 40.0, zback + 60.0), (D / 2 - 140.0, zback + 80.0),
                    (-D / 2 + 180.0, zback - 40.0), (-D / 2 + 120.0, arm_h + 120.0), (-D / 2 + 80.0, arm_h - 20.0)]
            xa = (L / 2 - arm_w + 5.0) * s
            out.append(extrude(wing, xa - 40.0, xa + 40.0, axes='yzx', paint='fabric'))
    for x in (-L / 2 + 50.0, L / 2 - 50.0):
        for y in (-D / 2 + 50.0, D / 2 - 50.0):
            if feet == 'turned':
                out.append(turned((x, y, 0.0), (x, y, zb + 5.0), 26.0, 'bulb'))
            else:
                out.append(revolve([(0.0, 22.0), (60.0, 30.0), (zb + 5.0, 30.0)], axis_from=(x, y, 0.0), axis=Z, n=nr(), paint='wood'))
            out.append(cyl((x, y, -0.0), (x, y, 6.0), 14.0, n=10, paint='brass'))
    return out


def club_armchair(v):
    return [("armchair", _upholstered(900.0, 880.0, 450.0, 820.0, 620.0, 170.0))]


def wing_chair(v):
    return [("wing chair", _upholstered(820.0, 860.0, 460.0, 1050.0, 620.0, 120.0, roll=True, wings=True, feet='bun'))]


def settee(v):
    return [("settee", _upholstered(900.0, 900.0, 450.0, 830.0, 640.0, 180.0, length=1950.0))]


def rocking_chair(v):
    """A Windsor rocking chair: spindle back with a top rail, arms, and the legs set on rockers."""
    zs, st = 420.0, 40.0
    out = saddle_seat(470.0, 430.0, zs - st, zs)
    tops = [(-135.0, -120.0, zs - st + 6), (135.0, -120.0, zs - st + 6), (140.0, 118.0, zs - st + 6), (-140.0, 118.0, zs - st + 6)]
    bots = [(-200.0, -230.0, 90.0), (200.0, -230.0, 90.0), (200.0, 220.0, 90.0), (-200.0, 220.0, 90.0)]
    out += _splay_legs(tops, bots, 18.0, 'windsor')
    out += _h_stretchers(tops, bots, 230.0, 11.0)
    for s in (-1, 1):
        path = []
        for k in range(17):
            y = -480.0 + 960.0 * k / 16
            path.append((y, 50.0 + y * y / 4000.0))
        out.append(band(path, 70.0, s * 200.0 - 14.0, s * 200.0 + 14.0, axes='yzx', paint='wood'))
        out.append(turned((s * 200.0, -230.0, 70.0), (s * 200.0, -230.0, 100.0), 18.0, 'plain'))
        out.append(turned((s * 200.0, 220.0, 70.0), (s * 200.0, 220.0, 100.0), 18.0, 'plain'))
    # back: two posts, a shaped top rail and seven long spindles
    H = 1080.0
    for s in (-1, 1):
        out.append(turned((s * 150.0, 130.0, zs - 25.0), (s * 210.0, 262.0, H + 20.0), 16.0, 'spindle'))
    out.append(band([(x, 262.0 + 20.0 * (1 - (x / 230.0) ** 2)) for x in [-230.0 + 46.0 * i for i in range(11)]],
                    26.0, H - 30.0, H + 70.0, axes='xyz', paint='wood'))
    for k in range(7):
        x = -120.0 + 40.0 * k
        out.append(turned((x * 0.9, 145.0, zs - 25.0), (x, 262.0 + 20.0 * (1 - (x / 230.0) ** 2), H - 10.0), 7.0, 'spindle'))
    for s in (-1, 1):
        f_ = (700.0 - zs + 25.0) / (H + 20.0 - zs + 25.0)
        bp = (s * (150.0 + 60.0 * f_), 130.0 + 132.0 * f_, 700.0)                      # on the back post
        out.append(curve_rod([(s * 200.0, -160.0, 660.0), (s * 222.0, 0.0, 670.0), bp], 15.0, 'wood'))
        out.append(turned((s * 150.0, -125.0, zs - 25.0), (s * 200.0, -160.0, 668.0), 13.0, 'spindle'))   # inside the seat (1.6)
    return [("rocking chair", out)]


def deckchair(v):
    """A seaside / platform deckchair: the wooden frame and a striped canvas sling."""
    W = 560.0
    out = []
    for s in (-1, 1):
        x = s * W / 2
        out.append(sq((x, -420.0, 0.0), (x, 330.0, 900.0), 40.0, 22.0))        # back frame
        out.append(sq((x + s * 26.0, 380.0, 0.0), (x + s * 26.0, -330.0, 520.0), 40.0, 22.0))  # leg frame
        out.append(sq((x + s * 52.0, -480.0, 480.0), (x + s * 52.0, 60.0, 250.0), 40.0, 22.0))  # the arm / seat bearer
    for y, z, xo in ((-410.0, 12.0, 0.0), (320.0, 890.0, 0.0), (370.0, 12.0, 26.0), (-470.0, 478.0, 52.0)):
        out.append(bar((-W / 2 - xo, y, z), (W / 2 + xo, y, z), 14.0))
    sling = []
    for k in range(13):
        t = k / 12.0
        y = -440.0 + 760.0 * t
        z = 470.0 - 360.0 * math.sin(math.pi * min(1.0, t * 1.4) / 2) * (1 - t) + 420.0 * t * t
        sling.append((y, z))
    for k in range(5):                                        # the canvas, in stripes
        x0 = -W / 2 + 10.0 + k * (W - 20.0) / 5
        out.append(band(sling, 5.0, x0, x0 + (W - 20.0) / 5, axes='yzx', paint='canvas' if k % 2 else 'stripe'))
    return [("deckchair", out)]


def folding_chair(v):
    """A wooden slatted folding chair (village hall, waiting room): seat and back slats on an X frame."""
    out = []
    W = 420.0
    zs = 440.0
    for s in (-1, 1):
        x = s * W / 2
        out.append(sq((x, 230.0, 0.0), (x, 150.0, 900.0), 34.0, 22.0))
        out.append(sq((x + s * 24.0, -230.0, 0.0), (x + s * 24.0, 200.0, zs - 10.0), 34.0, 22.0))
        out.append(sq((x + s * 24.0, -260.0, zs - 18.0), (x + s * 24.0, 210.0, zs - 18.0), 34.0, 22.0))
    for k in range(5):
        y = -240.0 + k * 92.0
        out.append(box(-W / 2 - 30.0, W / 2 + 30.0, y, y + 72.0, zs - 12.0, zs + 8.0, 'wood'))
    for k in range(3):
        z = 640.0 + k * 85.0
        y = 230.0 - 80.0 * (z / 900.0) - 14.0
        out.append(box(-W / 2 + 14.0, W / 2 - 14.0, y - 8.0, y + 8.0, z, z + 65.0, 'wood'))
    for y, z, xo in ((225.0, 60.0, 0.0), (-170.0, 60.0, 24.0)):
        out.append(bar((-W / 2 - xo, y, z), (W / 2 + xo, y, z), 11.0))
    return [("folding chair", out)]


# ---------------------------------------------------------------------------
# Tables and desks
# ---------------------------------------------------------------------------
def _table(L, W, H, leg_style='leg', leg_r=34.0, top_t=32.0, apron=110.0, drawer_n=0, moulded=False, r=10.0):
    out = [rbox(-L / 2, L / 2, -W / 2, W / 2, H - top_t, H, r)]
    if moulded:
        out.append(rbox(-L / 2 + 15, L / 2 - 15, -W / 2 + 15, W / 2 - 15, H - top_t - 12.0, H - top_t + 1.0, r))
    inset = 70.0
    za = H - top_t - apron
    for x in (-L / 2 + inset, L / 2 - inset):
        for y in (-W / 2 + inset, W / 2 - inset):
            if leg_style == 'square':
                out.append(sq((x, y, 0.0), (x, y, H - top_t + 1.0), leg_r * 2))
            else:
                out.append(turned((x, y, 0.0), (x, y, za), leg_r, leg_style))
                out.append(box(x - leg_r, x + leg_r, y - leg_r, y + leg_r, za - 1.0, H - top_t + 1.0, 'wood'))
    out.append(box(-L / 2 + inset, L / 2 - inset, -W / 2 + inset - 12.0, -W / 2 + inset + 12.0, za, H - top_t + 1.0))
    out.append(box(-L / 2 + inset, L / 2 - inset, W / 2 - inset - 12.0, W / 2 - inset + 12.0, za, H - top_t + 1.0))
    out.append(box(-L / 2 + inset - 12.0, -L / 2 + inset + 12.0, -W / 2 + inset, W / 2 - inset, za, H - top_t + 1.0))
    out.append(box(L / 2 - inset - 12.0, L / 2 - inset + 12.0, -W / 2 + inset, W / 2 - inset, za, H - top_t + 1.0))
    if drawer_n:
        span = (L - 2 * inset - 2 * leg_r) / drawer_n
        for k in range(drawer_n):
            x0 = -L / 2 + inset + leg_r + k * span
            out += drawer(x0 + 20.0, x0 + span - 20.0, za + 10.0, H - top_t - 6.0, -W / 2 + inset - 12.0, n_knobs=1,
                          paint='wood', handle='wood')
    return out


def kitchen_table(v):
    """A scrubbed farmhouse kitchen table: thick pine top, turned legs, a drawer at the end."""
    out = _table(1500.0, 850.0, 760.0, 'leg', 36.0, 38.0, 120.0, drawer_n=1)
    return [("kitchen table", out)]


def dining_table(v):
    """A Victorian dining table: moulded top, bulbous turned legs, and brass castors."""
    out = _table(1800.0, 1000.0, 750.0, 'bulb', 40.0, 30.0, 100.0, moulded=True, r=60.0)
    for x in (-830.0, 830.0):
        for y in (-430.0, 430.0):
            out.append(revolve([(0.0, 18.0), (12.0, 22.0), (22.0, 16.0)], axis_from=(x, y, -6.0), axis=Z, n=10, paint='brass'))
    return [("dining table", moved(out, (0.0, 0.0, 6.0)))]


def _tripod(paint, top_z, col_r, foot_r, n=3):
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        path = [(col_r * 0.6, 200.0), (col_r + 60.0, 170.0), (foot_r * 0.6, 90.0), (foot_r, 25.0), (foot_r + 25.0, 12.0)]
        leg = band(path, 46.0, -18.0, 18.0, axes='xzy', paint=paint)
        out.append(leg.mapped(lambda p, c=c, s=s: (c * p[0] - s * p[1], s * p[0] + c * p[1], p[2])))
        out.append(box_c((c * (foot_r + 30.0), s * (foot_r + 30.0), 10.0), 36.0, 36.0, 20.0, paint=paint).mapped(
            lambda p: p))
    return out


def tilt_top_table(v):
    """A round tilt-top table on a turned pillar and three curved legs."""
    out = [solid_turned([(700.0, 440.0), (712.0, 450.0), (728.0, 448.0)], 'wood')]
    out.append(box(-120.0, 120.0, -60.0, 60.0, 670.0, 702.0, 'wood'))
    out.append(turned((0.0, 0.0, 150.0), (0.0, 0.0, 672.0), 42.0, 'baluster'))
    out += _tripod('wood', 700.0, 42.0, 330.0)
    return [("round tilt-top table", out)]


def pub_table(v):
    """A pub table: cast iron tripod base and pillar, with a round copper (or wood) top."""
    out = [solid_turned([(690.0, 290.0), (700.0, 300.0), (720.0, 300.0), (724.0, 294.0)], 'copper')]
    out.append(revolve([(0.0, 70.0), (30.0, 60.0), (40.0, 30.0)], axis_from=(0.0, 0.0, 650.0), axis=Z, n=nr(), paint='iron'))
    out.append(turned((0.0, 0.0, 150.0), (0.0, 0.0, 660.0), 30.0, 'baluster', 'iron'))
    out += _tripod('iron', 690.0, 30.0, 280.0)
    return [("pub table", out)]


def gateleg_table(v):
    """An oak gate-leg table with its leaves up: oval top, turned legs and stretchers, and the gates swung out
    under the leaves."""
    out = [slab(ellipse_pts(600.0, 450.0, 40), 720.0, 745.0, 'wood')]
    L, W = 380.0, 760.0
    legs = [(-L / 2, -W / 2 + 60.0), (L / 2, -W / 2 + 60.0), (L / 2, W / 2 - 60.0), (-L / 2, W / 2 - 60.0)]
    for x, y in legs:
        out.append(turned((x, y, 60.0), (x, y, 640.0), 24.0, 'bulb'))
        out.append(box(x - 24.0, x + 24.0, y - 24.0, y + 24.0, 0.0, 60.0))
        out.append(box(x - 24.0, x + 24.0, y - 24.0, y + 24.0, 640.0, 721.0))
    out.append(box(-L / 2 - 20.0, L / 2 + 20.0, -W / 2 + 40.0, W / 2 - 40.0, 640.0, 721.0))          # the bed under the top
    for x in (-L / 2, L / 2):
        out.append(sq((x, -W / 2 + 60.0, 40.0), (x, W / 2 - 60.0, 40.0), 40.0, 50.0))
    for y in (-W / 2 + 60.0, W / 2 - 60.0):
        out.append(sq((-L / 2, y, 40.0), (L / 2, y, 40.0), 40.0, 50.0))
    for s in (-1, 1):                                                                             # the gates
        gx = s * 520.0
        out.append(turned((gx, 0.0, 60.0), (gx, 0.0, 640.0), 22.0, 'bulb'))
        out.append(box(gx - 22.0, gx + 22.0, -22.0, 22.0, 0.0, 60.0))
        out.append(box(gx - 22.0, gx + 22.0, -22.0, 22.0, 640.0, 721.0))
        for z in (40.0, 680.0):
            out.append(sq((s * L / 2, 0.0, z), (gx, 0.0, z), 36.0, 40.0))
    return [("gate-leg table", out)]


def side_table(v):
    """A small occasional table with a shelf below."""
    out = [rbox(-260.0, 260.0, -220.0, 220.0, 680.0, 702.0, 15.0)]
    for x in (-220.0, 220.0):
        for y in (-180.0, 180.0):
            out.append(turned((x, y, 0.0), (x, y, 682.0), 20.0, 'leg'))
    out.append(rbox(-235.0, 235.0, -195.0, 195.0, 180.0, 198.0, 10.0))
    out.append(box(-200.0, 200.0, -194.0, -170.0, 600.0, 681.0))
    out.append(box(-200.0, 200.0, 170.0, 194.0, 600.0, 681.0))
    return [("side table", out)]


def pedestal_desk(v):
    """A partners' style pedestal desk: leather-topped desk over two pedestals of drawers, on a plinth."""
    L, W, H = 1520.0, 760.0, 760.0
    out = [rbox(-L / 2, L / 2, -W / 2, W / 2, H - 30.0, H, 6.0)]
    out.append(box(-L / 2 + 60.0, L / 2 - 60.0, -W / 2 + 60.0, W / 2 - 60.0, H - 2.0, H + 1.5, 'leather'))
    pw = 420.0
    for s in (-1, 1):
        x0, x1 = (-L / 2 + 20.0, -L / 2 + 20.0 + pw) if s < 0 else (L / 2 - 20.0 - pw, L / 2 - 20.0)
        out.append(box(x0, x1, -W / 2 + 20.0, W / 2 - 20.0, 70.0, H - 30.0))
        out.append(box(x0 - 10.0, x1 + 10.0, -W / 2 + 10.0, W / 2 - 10.0, 0.0, 72.0))
        for k in range(3):
            z0 = 80.0 + k * 200.0
            out += drawer(x0 + 6.0, x1 - 6.0, z0, z0 + 195.0, -W / 2 + 20.0, n_knobs=2, cup=True)
    out += drawer(-L / 2 + 20.0 + pw + 6.0, L / 2 - 20.0 - pw - 6.0, H - 130.0, H - 32.0, -W / 2 + 20.0, n_knobs=2, cup=True)
    out.append(box(-L / 2 + 20.0 + pw, L / 2 - 20.0 - pw, -W / 2 + 20.0, -W / 2 + 40.0, H - 135.0, H - 30.0))
    out.append(box(-L / 2 + 20.0 + pw, L / 2 - 20.0 - pw, W / 2 - 40.0, W / 2 - 20.0, 70.0, H - 30.0))   # modesty panel
    return [("pedestal desk", out)]


def clerks_desk(v):
    """A clerk's high desk (booking office, counting house): sloping lid on a box, a ledge at the top for the
    inkwell and pens, and tall legs with a foot rail."""
    L, W = 1100.0, 620.0
    out = []
    for x in (-L / 2 + 40.0, L / 2 - 40.0):
        for y in (-W / 2 + 40.0, W / 2 - 40.0):
            out.append(sq((x, y, 0.0), (x, y, 900.0), 50.0))
    out.append(sq((-L / 2 + 40.0, -W / 2 + 40.0, 150.0), (L / 2 - 40.0, -W / 2 + 40.0, 150.0), 45.0))
    for x in (-L / 2 + 40.0, L / 2 - 40.0):
        out.append(sq((x, -W / 2 + 40.0, 250.0), (x, W / 2 - 40.0, 250.0), 40.0))
    out.append(sq((-L / 2 + 40.0, W / 2 - 40.0, 250.0), (L / 2 - 40.0, W / 2 - 40.0, 250.0), 40.0))
    side = [(-W / 2, 880.0), (W / 2, 880.0), (W / 2, 1150.0), (W / 2 - 120.0, 1150.0), (W / 2 - 120.0, 1110.0), (-W / 2, 1010.0)]
    out.append(extrude(side, -L / 2, L / 2, axes='yzx', paint='wood'))
    lid = [(-W / 2 - 15.0, 1006.0), (W / 2 - 120.0, 1112.0), (W / 2 - 120.0, 1132.0), (-W / 2 - 15.0, 1026.0)]
    out.append(extrude(lid, -L / 2 + 5.0, L / 2 - 5.0, axes='yzx', paint='wood'))
    out.append(box(-L / 2 + 30.0, L / 2 - 30.0, -W / 2 - 25.0, -W / 2 - 5.0, 995.0, 1030.0))           # the stop rail
    out.append(box(-L / 2, L / 2, W / 2 - 125.0, W / 2 + 10.0, 1150.0, 1170.0))                       # ledge
    out.append(box(-L / 2, L / 2, W / 2 - 10.0, W / 2 + 10.0, 1170.0, 1260.0))                        # back gallery
    out.append(revolve([(0.0, 28.0), (35.0, 30.0), (45.0, 18.0), (52.0, 0.0)], axis_from=(-L / 4, W / 2 - 60.0, 1170.0),
                       axis=Z, n=12, paint='glass'))                                                   # inkwell
    out.append(bar((-L / 4 + 60.0, W / 2 - 70.0, 1172.0), (-L / 4 + 220.0, W / 2 - 80.0, 1176.0), 4.0, 'dark'))  # pen
    out.append(knob((L / 2 - 200.0, -W / 2 + 20.0, 1018.0), 12.0, out=v_norm((0.0, -0.8, 0.6))))
    return [("clerk's high desk", out)]


def washstand(v):
    """A marble-topped washstand: tiled splashback, a drawer, a shelf below - with the basin and the ewer (jug)
    each as their own piece."""
    L, W, H = 1000.0, 480.0, 780.0
    out = [box(-L / 2, L / 2, -W / 2, W / 2, H - 30.0, H, 'marble')]
    for x in (-L / 2 + 40.0, L / 2 - 40.0):
        for y in (-W / 2 + 40.0, W / 2 - 40.0):
            out.append(turned((x, y, 0.0), (x, y, H - 110.0), 26.0, 'leg'))
    out.append(box(-L / 2 + 20.0, L / 2 - 20.0, -W / 2 + 20.0, W / 2 - 20.0, H - 120.0, H - 30.0))
    out += drawer(-L / 2 + 40.0, L / 2 - 40.0, H - 115.0, H - 34.0, -W / 2 + 20.0, n_knobs=2)
    out.append(box(-L / 2 + 30.0, L / 2 - 30.0, -W / 2 + 30.0, W / 2 - 30.0, 160.0, 180.0 + wt(0.0)))
    out.append(box(-L / 2, L / 2, W / 2 - wt(25.0), W / 2, H, H + 300.0, 'tile'))
    for k in range(1, 6):
        x = -L / 2 + k * L / 6
        out.append(box(x - 1.5, x + 1.5, W / 2 - wt(25.0) - 2.0, W / 2 - wt(25.0) + 1.0, H + 5.0, H + 295.0, 'white'))
    out.append(box(-L / 2 + 5.0, L / 2 - 5.0, W / 2 - wt(25.0) - 2.0, W / 2 - wt(25.0) + 1.0, H + 148.0, H + 152.0, 'white'))
    out.append(box(-L / 2 - 10.0, L / 2 + 10.0, W / 2 - 40.0, W / 2 + 5.0, H + 300.0, H + 330.0, 'wood'))
    basin = [vessel([(0.0, 90.0), (40.0, 150.0), (110.0, 200.0), (118.0, 206.0)], 6.0, 10.0, 'china', at=(0.0, -20.0, H))]
    return [("washstand (separate)", out), ("basin (separate)", basin),
            ("ewer (separate)", jug_parts((0.0, -20.0, H + 10.0), 1.0))]




# ---------------------------------------------------------------------------
# Station furniture
# ---------------------------------------------------------------------------
def _bench_end(x, t, paint='iron', arm=True):
    """A cast iron bench end, seen from the side (y forward-back, z up), t thick at x."""
    out = []
    strips = [((-250.0, 0.0), (-215.0, 420.0), 46.0),          # front leg, raked
              ((170.0, 0.0), (130.0, 420.0), 46.0),            # back leg
              ((-270.0, 410.0), (190.0, 430.0), 44.0),         # seat bearer
              ((140.0, 420.0), (260.0, 860.0), 44.0)]          # back support, leaning back
    for (a, b, w) in strips:
        out.append(band([a, v2_lerp(a, b, 0.5), b], w, x - t / 2, x + t / 2, axes='yzx', paint=paint))
    out.append(band([(-232.0, 160.0), (0.0, 140.0), (150.0, 165.0)], 34.0, x - t / 2, x + t / 2, axes='yzx', paint=paint))
    # feet
    out.append(box(x - t / 2 - 6.0, x + t / 2 + 6.0, -285.0, -210.0, 0.0, 18.0, paint))
    out.append(box(x - t / 2 - 6.0, x + t / 2 + 6.0, 135.0, 205.0, 0.0, 18.0, paint))
    if arm:
        arm_p = [(-300.0, 560.0), (-200.0, 610.0), (-40.0, 615.0), (120.0, 600.0), (180.0, 620.0)]
        out.append(band(arm_p, 40.0, x - t / 2, x + t / 2, axes='yzx', paint=paint))
        out.append(band([(-215.0, 420.0), (-250.0, 500.0), (-290.0, 560.0)], 40.0, x - t / 2, x + t / 2, axes='yzx', paint=paint))
        out.append(cyl((x - t / 2, -300.0, 548.0), (x + t / 2, -300.0, 548.0), 32.0, n=nr(), paint=paint, up0=Z))  # scroll
    return out


def v2_lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def platform_bench(v):
    """The classic platform seat: cast iron ends (and a middle one on long seats) with timber slats for the seat
    and back."""
    L = max(900.0, float(v.get('bench_l', 1800.0)))
    t = 30.0
    xs = [-L / 2 + 40.0, L / 2 - 40.0]
    if L > 2100.0:
        xs.insert(1, 0.0)
    out = []
    for k, x in enumerate(xs):
        out += _bench_end(x, t, 'iron', arm=(k in (0, len(xs) - 1)))
    for k in range(4):                                                                   # seat slats
        y0 = -290.0 + k * 118.0
        out.append(box(-L / 2, L / 2, y0, y0 + 100.0, 440.0, 470.0, 'wood'))
    for k in range(3):                                                                   # back slats, leaning back
        z0 = 540.0 + k * 115.0
        y = 140.0 + (z0 - 420.0) * (120.0 / 440.0) + 20.0
        sl = [(y - 12.0, z0), (y + 12.0, z0), (y + 12.0 + 26.0, z0 + 95.0), (y - 12.0 + 26.0, z0 + 95.0)]
        out.append(extrude(sl, -L / 2, L / 2, axes='yzx', paint='wood'))
    return [("platform bench", out)]


def settle(v):
    """A high-backed wooden settle (waiting room seat): boarded back, shaped ends with arms, a box seat."""
    L = max(900.0, float(v.get('bench_l', 1800.0)))
    out = [box(-L / 2, L / 2, -220.0, 260.0, 0.0, 420.0, 'wood')]
    out.append(box(-L / 2 - 10.0, L / 2 + 10.0, -240.0, 260.0, 420.0, 450.0, 'wood'))
    out.append(box(-L / 2, L / 2, 260.0, 300.0, 0.0, 1650.0, 'wood'))
    n = int(L // 110)
    for k in range(1, n):
        x = -L / 2 + k * L / n
        out.append(box(x - 3.0, x + 3.0, 255.0, 262.0, 460.0, 1600.0, 'dark'))
    out.append(box(-L / 2 - 30.0, L / 2 + 30.0, 230.0, 330.0, 1650.0, 1690.0, 'wood'))
    end = [(-260.0, 0.0), (300.0, 0.0), (300.0, 1650.0), (230.0, 1650.0), (100.0, 900.0), (20.0, 680.0),
           (-200.0, 660.0), (-260.0, 610.0)]
    for s in (-1, 1):
        x = s * (L / 2 + 20.0)
        out.append(extrude(end, x - 22.0, x + 22.0, axes='yzx', paint='wood'))
    out.append(box(-L / 2 + 20.0, L / 2 - 20.0, -232.0, -218.0, 30.0, 400.0, 'wood'))
    return [("settle", out)]


def _wheel(c, axis, R, w, paint='iron', spokes=0, tyre='rubber'):
    out = [cyl(v_sub(c, v_mul(axis, w / 2)), v_add(c, v_mul(axis, w / 2)), R, n=max(16, nr()), paint=tyre, up0=Z)]
    out.append(cyl(v_sub(c, v_mul(axis, w / 2 + 6.0)), v_add(c, v_mul(axis, w / 2 + 6.0)), R * 0.3, n=12, paint=paint, up0=Z))
    return out


def luggage_trolley(v):
    """A four-wheeled platform (parcels) trolley: boarded deck on iron frame, big wheels at one end and a
    pivoting pair at the other, and a handle rail."""
    L, W = 1600.0, 800.0
    zd = 380.0
    out = [box(-L / 2, L / 2, -W / 2, W / 2, zd - 60.0, zd - 20.0, 'iron')]
    for k in range(8):
        y0 = -W / 2 + k * W / 8
        out.append(box(-L / 2 - 10.0, L / 2 + 10.0, y0 + 3.0, y0 + W / 8 - 3.0, zd - 22.0, zd, 'wood'))
    for s in (-1, 1):
        out += _wheel((L / 2 - 250.0, s * (W / 2 - 40.0), 250.0), Y, 250.0, 50.0)
        out.append(box(L / 2 - 290.0, L / 2 - 210.0, s * (W / 2 - 40.0) - 40.0, s * (W / 2 - 40.0) + 40.0, 250.0, zd - 55.0, 'iron'))
        out += _wheel((-L / 2 + 180.0, s * (W / 2 - 80.0), 140.0), Y, 140.0, 40.0)
        out.append(box(-L / 2 + 150.0, -L / 2 + 210.0, s * (W / 2 - 80.0) - 30.0, s * (W / 2 - 80.0) + 30.0, 140.0, zd - 55.0, 'iron'))
    out.append(curve_rod([(L / 2 - 10.0, -W / 2 + 30.0, zd), (L / 2 - 10.0, -W / 2 + 30.0, zd + 750.0),
                          (L / 2 - 10.0, W / 2 - 30.0, zd + 750.0), (L / 2 - 10.0, W / 2 - 30.0, zd)], 17.0, 'iron'))
    out.append(bar((L / 2 - 10.0, -W / 2 + 30.0, zd + 400.0), (L / 2 - 10.0, W / 2 - 30.0, zd + 400.0), 12.0, 'iron'))
    return [("platform trolley", out)]


def porters_barrow(v):
    """A porter's barrow: two long handles running down to a nose plate, a pair of wheels near the front, and
    slatted deck."""
    out = []
    W = 560.0
    for s in (-1, 1):
        y = s * W / 2
        out.append(sq((-700.0, y, 120.0), (800.0, y, 700.0), 50.0, 60.0, 'wood'))
        out.append(bar((750.0, y, 680.0), (980.0, y, 770.0), 20.0, 'wood'))                  # handle grips
        out.append(sq((550.0, y, 600.0), (580.0, y, 0.0), 40.0, 40.0, 'iron'))               # back leg
        out += _wheel((-420.0, y + s * 70.0, 230.0), Y, 230.0, 45.0)
    out.append(bar((-420.0, -W / 2 - 100.0, 230.0), (-420.0, W / 2 + 100.0, 230.0), 15.0, 'iron'))
    for k in range(6):
        x = -560.0 + k * 220.0
        z = 120.0 + (x + 700.0) * (580.0 / 1500.0) + 28.0
        out.append(box(x, x + 80.0, -W / 2 - 25.0, W / 2 + 25.0, z, z + 22.0, 'wood'))
    nose = [(-700.0, 120.0), (-760.0, 30.0), (-720.0, 30.0), (-660.0, 120.0)]
    out.append(extrude(nose, -W / 2 - 20.0, W / 2 + 20.0, axes='xzy', paint='iron'))
    return [("porter's barrow", out)]


def sack_truck(v):
    """A sack truck: two iron-shod rails, a nose plate, the axle with its two wheels, and the handle grips."""
    out = []
    W = 420.0
    for s in (-1, 1):
        y = s * W / 2
        out.append(sq((0.0, y, 40.0), (160.0, y, 1250.0), 40.0, 34.0, 'wood'))
        out.append(bar((150.0, y, 1240.0), (260.0, y, 1330.0), 18.0, 'wood'))
        out += _wheel((30.0, y + s * 50.0, 130.0), Y, 130.0, 40.0)
    for z in (300.0, 650.0, 1000.0):
        out.append(bar((z * 0.135, -W / 2, z), (z * 0.135, W / 2, z), 12.0, 'iron'))
    out.append(box(-260.0, 20.0, -W / 2 - 10.0, W / 2 + 10.0, 0.0, 12.0, 'iron'))
    out.append(box(0.0, 40.0, -W / 2 - 10.0, W / 2 + 10.0, 0.0, 150.0, 'iron'))
    out.append(bar((30.0, -W / 2 - 60.0, 130.0), (30.0, W / 2 + 60.0, 130.0), 15.0, 'iron'))
    return [("sack truck", out)]


def milk_churn(v):
    """A 17 gallon railway milk churn: rolling rings, the tall body, the shoulder, neck and the mushroom lid with
    its knob, and two strong carrying handles from the body up to the shoulder."""
    st = [(0.0, 180.0), (10.0, 190.0), (40.0, 190.0), (50.0, 178.0), (560.0, 178.0), (565.0, 186.0), (590.0, 186.0),
          (595.0, 178.0), (650.0, 178.0), (760.0, 95.0), (800.0, 95.0), (808.0, 112.0), (830.0, 112.0)]
    out = [solid_turned(st, 'churn')]
    lid = [(826.0, 122.0), (850.0, 124.0), (856.0, 118.0)]
    for i in range(1, 7):
        a = (math.pi / 2) * i / 6
        lid.append((856.0 + 30.0 * math.sin(a), 118.0 * math.cos(a) if i < 6 else 26.0))
    lid += [(905.0, 26.0), (915.0, 34.0), (928.0, 30.0), (933.0, 0.0)]
    out.append(solid_turned(lid, 'churn'))
    for s in (-1, 1):
        pts = bez([(s * 170.0, 0.0, 600.0), (s * 260.0, 0.0, 620.0), (s * 230.0, 0.0, 760.0), (s * 135.0, 0.0, 720.0)], 14)
        out.append(curve_rod(pts, max(14.0, THICK[0]), 'churn'))
    return [("milk churn", out)]


def trunk(v):
    """A travelling trunk: domed lid, wooden battens and iron bands, corner caps, end handles and the lock."""
    L, W, H = 900.0, 520.0, 480.0
    out = [box(-L / 2, L / 2, -W / 2, W / 2, 0.0, H, 'trunk')]
    lid = [(-W / 2, H)] + [(W / 2 * math.cos(math.pi - math.pi * k / 10), H + 70.0 * math.sin(math.pi * k / 10))
                           for k in range(11)] + [(W / 2, H)]
    out.append(extrude(lid[1:-1], -L / 2, L / 2, axes='yzx', paint='trunk'))
    for x in (-L / 2 + 120.0, -L / 2 + 280.0, L / 2 - 280.0, L / 2 - 120.0):                          # battens
        out.append(box(x - 25.0, x + 25.0, -W / 2 - 8.0, W / 2 + 8.0, 0.0, H, 'wood'))
        out.append(extrude([(y * 1.02, z + (6.0 if z > H else 0.0)) for y, z in lid[1:-1]], x - 25.0, x + 25.0, axes='yzx',
                           paint='wood'))
    for z in (60.0, H - 40.0):                                                                          # bands
        out.append(box(-L / 2 - 5.0, L / 2 + 5.0, -W / 2 - 5.0, W / 2 + 5.0, z - 12.0, z + 12.0, 'brass'))
    for s in (-1, 1):
        out.append(box(s * L / 2 - 12.0, s * L / 2 + 12.0, -60.0, 60.0, H * 0.6 - 15.0, H * 0.6 + 15.0, 'leather'))
    out.append(box(-50.0, 50.0, -W / 2 - 14.0, -W / 2, H - 90.0, H + 10.0, 'brass'))
    return [("trunk", out)]


def suitcase(v):
    """A leather suitcase, standing: handle, two catches and straps round it."""
    L, W, H = 650.0, 200.0, 440.0
    out = [rbox(-L / 2, L / 2, -W / 2, W / 2, 0.0, H, 30.0, 'leather')]
    out.append(rbox(-L / 2 - 3.0, L / 2 + 3.0, -W / 2 - 3.0, W / 2 + 3.0, H * 0.72 - 6.0, H * 0.72 + 6.0, 32.0, 'leather'))
    out.append(curve_rod([(-70.0, 0.0, H - 2.0), (-60.0, 0.0, H + 40.0), (60.0, 0.0, H + 40.0), (70.0, 0.0, H - 2.0)], 14.0, 'dark'))
    for x in (-L / 2 + 120.0, L / 2 - 120.0):
        out.append(box(x - 20.0, x + 20.0, -W / 2 - 8.0, -W / 2, H * 0.72 - 25.0, H * 0.72 + 25.0, 'brass'))
        out.append(box(x - 25.0, x + 25.0, -W / 2 - 4.0, W / 2 + 4.0, -2.0, H + 2.0, 'dark'))
    return [("suitcase", out)]


def hamper(v):
    """A wicker hamper: woven sides (ridges), the lid with leather straps and the hasp, and end handles."""
    L, W, H = 700.0, 450.0, 400.0
    out = [box(-L / 2, L / 2, -W / 2, W / 2, 0.0, H, 'wicker')]
    for k in range(1, 12):
        z = k * H / 12
        out.append(box(-L / 2 - 5.0, L / 2 + 5.0, -W / 2 - 5.0, W / 2 + 5.0, z - 6.0, z + 6.0, 'wicker'))
    out.append(box(-L / 2 - 10.0, L / 2 + 10.0, -W / 2 - 10.0, W / 2 + 10.0, H, H + 60.0, 'wicker'))
    out.append(box(-L / 2 + 10.0, L / 2 - 10.0, -W / 2 + 10.0, W / 2 - 10.0, H + 60.0, H + 70.0, 'wicker'))
    for x in (-L / 4, L / 4):
        out.append(box(x - 30.0, x + 30.0, -W / 2 - 14.0, W / 2 + 14.0, H + 40.0, H + 76.0, 'leather'))
        out.append(box(x - 30.0, x + 30.0, -W / 2 - 14.0, -W / 2 - 8.0, H - 80.0, H + 76.0, 'leather'))
    for s in (-1, 1):
        out.append(curve_rod([(s * L / 2, -80.0, H - 60.0), (s * (L / 2 + 40.0), -60.0, H - 60.0),
                              (s * (L / 2 + 40.0), 60.0, H - 60.0), (s * L / 2, 80.0, H - 60.0)], 12.0, 'leather'))
    return [("hamper", out)]


def penny_scales(v):
    """A platform weighing machine (the penny-in-the-slot station scales): the step-on platform, a pillar and
    the big round dial."""
    out = [box(-280.0, 280.0, -380.0, 220.0, 0.0, 120.0, 'iron')]
    out.append(box(-250.0, 250.0, -360.0, 150.0, 118.0, 135.0, 'rubber'))
    out.append(box(-160.0, 160.0, 150.0, 300.0, 0.0, 1300.0, 'iron'))
    out.append(box(-190.0, 190.0, 130.0, 320.0, 1250.0, 1290.0, 'iron'))
    out.append(cyl((0.0, 120.0, 1540.0), (0.0, 300.0, 1540.0), 270.0, n=max(24, nr()), paint='iron', up0=Z))
    vv = dict(v)
    vv['clock_numbers'] = 'plain'
    out += dial((0.0, 122.0, 1540.0), (0.0, -1.0, 0.0), 230.0, vv, rim_paint='brass')
    out.append(box(-120.0, 120.0, 100.0, 150.0, 1320.0, 1340.0, 'brass'))
    out.append(box(-30.0, 30.0, 96.0, 101.0, 1325.0, 1335.0, 'dark'))
    return [("weighing machine", out)]


def parcel_scales(v):
    """A parcels office platform scale, made strong: the platform on its wheels, a wide column with a gusset into
    the base, the steelyard beam (thick) sitting in a fork on the column, the chunky poise, and the weights
    hung on their hanger at the beam's end."""
    out = [box(-400.0, 400.0, -300.0, 300.0, 40.0, 140.0, 'iron')]
    out.append(box(-380.0, 380.0, -280.0, 280.0, 138.0, 160.0, 'wood'))
    for x in (-340.0, 340.0):
        for y in (-260.0, 260.0):
            out.append(cyl((x, y - 18.0, 40.0), (x, y + 18.0, 40.0), 40.0, n=16, paint='iron', up0=Z))
    out.append(box(290.0, 390.0, -55.0, 55.0, 140.0, 1060.0, 'iron'))
    out.append(extrude([(190.0, 140.0), (290.0, 140.0), (290.0, 420.0)], -20.0, 20.0, axes='xzy', paint='iron'))
    out.append(box(270.0, 410.0, -60.0, 60.0, 1040.0, 1070.0, 'iron'))
    for s in (-1, 1):                                    # the fork
        out.append(box(310.0, 370.0, s * 45.0 - 10.0, s * 45.0 + 10.0, 1060.0, 1140.0, 'iron'))
    out.append(box(325.0, 355.0, -560.0, 140.0, 1085.0, 1135.0, 'brass'))                 # the beam
    out.append(cyl((340.0, -60.0, 1110.0), (340.0, 60.0, 1110.0), 12.0, n=10, paint='brass', up0=Z))
    out.append(box(305.0, 375.0, -300.0, -230.0, 1070.0, 1150.0, 'brass'))                 # the poise
    out.append(box(325.0, 355.0, -560.0, -530.0, 900.0, 1090.0, 'brass'))                  # the hanger
    for k in range(4):
        z = 900.0 - k * 34.0
        out.append(cyl((340.0, -545.0, z - 34.0), (340.0, -545.0, z + 1.0), 75.0 - 9.0 * k, n=nr(), paint='iron'))
    return [("parcel scales", out)]


def station_clock(v):
    """A station clock: one face flat on the wall, two faces on a bracket (or hanging, or on a post), or a three
    or four sided box clock - plain, Victorian (scrolled cast iron, finial) or Edwardian (cut-out frame, ball
    finial and drops). Roman or plain numbers, black on white or white on black. The wall is at y = 0."""
    faces = int(v.get('clock_faces', 2))
    mount = v.get('clock_mount', 'wall')
    style = v.get('clock_style', 'victorian')
    R = 300.0
    out = []
    ip = 'iron'
    if faces == 1:
        c = (0.0, -110.0, 600.0)
        out.append(revolve([(0.0, R + 40.0), (70.0, R + 40.0), (90.0, R + 20.0), (110.0, R + 10.0)], axis_from=(0.0, 0.0, 600.0),
                           axis=(0.0, -1.0, 0.0), n=max(32, nr()), paint=ip))
        out += dial(v_add(c, (0.0, 2.0, 0.0)), (0.0, -1.0, 0.0), R, v)
        if style != 'plain':
            out.append(revolve(TURN_FINIAL(40.0), axis_from=(0.0, -55.0, 600.0 + R + 30.0), axis=Z, n=nr(), paint='brass'))
        return [("station clock", out)]
    # the clock itself, built round (0, 0, zc)
    zc = 0.0
    if faces == 2:
        out.append(revolve([(0.0, 180.0), (12.0, R + 40.0), (90.0, R + 40.0), (178.0, R + 40.0), (190.0, 180.0)],
                           axis_from=(-95.0, 0.0, zc), axis=X, n=max(32, nr()), paint=ip, up0=Z))
        for s in (-1, 1):
            out += dial((s * 96.0, 0.0, zc), (float(s), 0.0, 0.0), R, v)
        top_z, half = zc + R + 40.0, R + 40.0
    else:
        n = faces
        apo = R + 70.0                                       # middle to the middle of a face
        rc = apo / math.cos(math.pi / n)
        poly = [(rc * math.cos(2 * math.pi * k / n + math.pi / n), rc * math.sin(2 * math.pi * k / n + math.pi / n)) for k in range(n)]
        out.append(slab(poly, zc - R - 70.0, zc + R + 70.0, ip))
        out.append(slab([(x * 1.06, y * 1.06) for x, y in poly], zc + R + 70.0, zc + R + 110.0, ip))
        out.append(slab([(x * 1.06, y * 1.06) for x, y in poly], zc - R - 110.0, zc - R - 70.0, ip))
        for k in range(n):
            a = 2 * math.pi * k / n + math.pi / n + math.pi / n
            d = (math.cos(a - math.pi / n), math.sin(a - math.pi / n), 0.0)
            out += dial(v_add((0.0, 0.0, zc), v_mul(d, apo)), d, R * 0.92, v)
        top_z, half = zc + R + 110.0, R + 110.0
    # finial and drops
    if style == 'victorian':
        out.append(revolve(TURN_FINIAL(45.0), axis_from=(0.0, 0.0, top_z - 5.0), axis=Z, n=nr(), paint='brass'))
    elif style == 'edwardian':
        out.append(cyl((0.0, 0.0, top_z - 5.0), (0.0, 0.0, top_z + 60.0), 20.0, n=nr(), paint=ip))
        out.append(solid_turned([(top_z + 55.0, 20.0), (top_z + 80.0, 55.0), (top_z + 120.0, 50.0), (top_z + 145.0, 0.0)], 'brass'))
        for s in (-1, 1):
            out.append(revolve([(0.0, 18.0), (40.0, 30.0), (80.0, 0.0)], axis_from=(s * (half * 0.6), 0.0, zc - half + 5.0),
                               axis=(0.0, 0.0, -1.0), n=nr(), paint='brass'))
    # mounting
    if mount == 'wall':
        yc = -(half + 350.0)
        out = moved(out, (0.0, yc, 900.0))
        top = top_z + 900.0
        out.append(box(-120.0, 120.0, -12.0, 0.0, 900.0 - 300.0, top + 60.0, ip))                 # wall plate
        out.append(sq((0.0, -5.0, top + 30.0), (0.0, yc, top + 30.0), 40.0, 50.0, ip))              # top arm
        out.append(cyl((0.0, yc, top + 40.0), (0.0, yc, top - 20.0), 18.0, n=10, paint=ip))
        brace = bez([(0.0, -10.0, 900.0 - 260.0), (0.0, -200.0, 900.0), (0.0, yc * 0.6, top - 60.0), (0.0, yc * 0.85, top + 20.0)], 16)
        out.append(curve_rod(brace, 18.0, ip))
        if style != 'plain':
            for zz, sz in ((900.0 - 60.0, 120.0), (top - 140.0, 90.0)):
                out.append(_scroll((0.0, -10.0, zz), (0.0, yc * 0.45, zz + 60.0), (0.0, 0.0, 1.0), sz, 10.0, ip))
    elif mount == 'hang':
        out = moved(out, (0.0, 0.0, 2600.0))
        top = top_z + 2600.0
        out.append(cyl((0.0, 0.0, top - 10.0), (0.0, 0.0, 3600.0), 25.0, n=12, paint=ip))
        out.append(cyl((0.0, 0.0, 3590.0), (0.0, 0.0, 3620.0), 120.0, n=nr(), paint=ip))
        if style != 'plain':
            for s in (-1, 1):
                out.append(_scroll((0.0, 0.0, 3500.0), (s * 200.0, 0.0, top + 40.0), (float(s), 0.0, 0.0), 120.0, 9.0, ip))
    else:   # on a post
        zclock = 2700.0
        out = moved(out, (0.0, 0.0, zclock))
        out.append(turned((0.0, 0.0, 0.0), (0.0, 0.0, zclock - half + 10.0), 90.0, 'baluster', ip))
        out.append(slab(rrect(500.0, 500.0, 20.0), 0.0, 120.0, ip))
        if style != 'plain':
            for k in range(4):
                a = math.pi / 2 * k
                d = (math.cos(a), math.sin(a), 0.0)
                out.append(_scroll(v_add((0.0, 0.0, zclock - half - 300.0), v_mul(d, 60.0)),
                                   v_add((0.0, 0.0, zclock - half + 20.0), v_mul(d, half * 0.5)), d, 100.0, 9.0, ip))
    return [("station clock", out)]


def rot_about_x(p, c, a):
    y, z = p[1] - c[1], p[2] - c[2]
    ca, sa = math.cos(a), math.sin(a)
    return (p[0], c[1] + ca * y - sa * z, c[2] + sa * y + ca * z)


def ticket_case(v):
    """A booking office ticket case: the cabinet with rows of ticket tubes, a stack of card tickets in most of
    them (each with a coloured class band showing on the front ticket) - or left empty."""
    L, D, H = 900.0, 220.0, 700.0
    rows, cols = 8, 12
    out = [box(-L / 2, L / 2, 0.0, D, 0.0, 30.0, 'wood'), box(-L / 2, L / 2, D - 20.0, D, 0.0, H, 'wood')]
    out.append(box(-L / 2 - 20.0, -L / 2, 0.0, D, 0.0, H, 'wood'))
    out.append(box(L / 2, L / 2 + 20.0, 0.0, D, 0.0, H, 'wood'))
    out.append(box(-L / 2 - 30.0, L / 2 + 30.0, -10.0, D + 10.0, H, H + 40.0, 'wood'))
    out.append(box(-L / 2, L / 2, 40.0, D - 20.0, 30.0, H, 'dark'))
    for i in range(1, cols):
        x = -L / 2 + i * L / cols
        out.append(box(x - 4.0, x + 4.0, 0.0, 45.0, 30.0, H, 'wood'))
    for j in range(1, rows):
        z = 30.0 + j * (H - 30.0) / rows
        out.append(box(-L / 2, L / 2, 0.0, 45.0, z - 4.0, z + 4.0, 'wood'))
    if v.get('fill', True):
        cw = L / cols
        rh = (H - 30.0) / rows
        bands = ('label3', 'label2', 'label1', 'book3')
        for j in range(rows):
            for i in range(cols):
                if (i * 7 + j * 3) % 5 == 0:
                    continue
                x = -L / 2 + (i + 0.5) * cw
                z = 30.0 + j * rh + 4.0
                out.append(box(x - cw * 0.32, x + cw * 0.32, 8.0, 40.0 + 1.0, z, z + rh * 0.62, 'ticket'))   # the stack
                out.append(box(x - cw * 0.32, x + cw * 0.32, 7.0, 9.0, z + rh * 0.25, z + rh * 0.37, bands[(i + j) % 4]))
    return [("ticket case", out)]


def litter_bin(v):
    """A station litter bin: a slatted barrel shape with iron hoops, on three feet."""
    out = [vessel([(80.0, 190.0), (400.0, 215.0), (700.0, 225.0)], 12.0, 100.0, 'wood', inner_paint='dark')]
    for z in (180.0, 620.0):
        out.append(solid_turned([(z - 12.0, 196.0 + (z - 80.0) * 0.06), (z + 12.0, 198.0 + (z - 80.0) * 0.06)], 'iron'))
    for k in range(16):
        a = 2 * math.pi * k / 16
        c_, s_ = math.cos(a), math.sin(a)
        out.append(sq((193.0 * c_, 193.0 * s_, 110.0), (225.5 * c_, 225.5 * s_, 690.0), 5.0, 5.0, 'dark'))
    for k in range(3):
        a = 2 * math.pi * k / 3
        out.append(sq((180.0 * math.cos(a), 180.0 * math.sin(a), 0.0), (180.0 * math.cos(a), 180.0 * math.sin(a), 120.0), 40.0, 40.0, 'iron'))
    return [("litter bin", out)]


def dial(c, nrm, R, v, rim_paint='iron', depth=6.0):
    """A clock face at c facing nrm (radius R): the face disc, a rim, the hour marks or Roman numerals and the
    hands - all standing proud of the case, so they show and print."""
    nrm = v_norm(nrm)
    up = perp_up(nrm, Z)
    side = v_cross(up, nrm)
    dark_face = v.get('clock_dial_col', 'white') == 'black'
    face_p, mark_p = ('dark', 'white') if dark_face else ('dial', 'dark')
    out = [cyl(v_sub(c, v_mul(nrm, 2.0)), v_add(c, v_mul(nrm, depth)), R, n=max(32, nr()), paint=face_p, up0=up)]
    out.append(torus(v_add(c, v_mul(nrm, depth)), nrm, R + 3.0, max(6.0, R * 0.05), n_big=max(32, nr()), n_small=8,
                     paint=rim_paint))
    top = v_add(c, v_mul(nrm, depth))
    roman = v.get('clock_numbers', 'roman') == 'roman'
    nums = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for k in range(12):
        a = math.pi / 2 - 2 * math.pi * k / 12
        d = v_add(v_mul(side, math.cos(a)), v_mul(up, math.sin(a)))
        if roman:
            p = v_add(top, v_mul(d, R * 0.76))
            out += text_strokes(nums[k], R * 0.15, v_sub(p, v_mul(up, R * 0.075)), side, up, nrm, 2.5, mark_p)
        else:
            p = v_add(top, v_mul(d, R * 0.82))
            ln = R * (0.16 if k % 3 == 0 else 0.09)
            w = R * (0.05 if k % 3 == 0 else 0.03)
            out.append(sq(v_sub(p, v_mul(d, ln / 2)), v_add(p, v_mul(d, ln / 2)), w, 3.0, mark_p).mapped(
                lambda q, nr_=nrm: v_add(q, v_mul(nr_, 1.0))))
    for ang, ln, w in ((0.35, R * 0.5, R * 0.06), (-2.2, R * 0.75, R * 0.04)):
        d = v_add(v_mul(side, math.sin(ang)), v_mul(up, math.cos(ang)))
        out.append(sq(v_add(top, v_mul(nrm, 1.5)), v_add(v_add(top, v_mul(nrm, 1.5)), v_mul(d, ln)), w, 3.0, mark_p))
    out.append(cyl(top, v_add(top, v_mul(nrm, 6.0)), R * 0.06, n=12, paint=mark_p, up0=up))
    return out


def _scroll(a, b, side, size, r, paint):
    """A cast iron scroll from a to b, curling round at b (a C scroll)."""
    m = v_lerp(a, b, 0.5)
    pts = bez([a, v_add(m, v_mul(side, size)), b], 10)
    t = v_norm(v_sub(b, a))
    curl = []
    for k in range(1, 10):
        ang = math.pi * 1.6 * k / 9
        rr = size * 0.45 * (1 - 0.06 * k)
        curl.append(v_add(b, v_add(v_mul(side, rr * (1 - math.cos(ang))), v_mul(t, rr * math.sin(ang)))))
    return curve_rod(pts + curl, r, paint)


# ---------------------------------------------------------------------------
# Office
# ---------------------------------------------------------------------------
def filing_cabinet(v):
    """A four-drawer steel filing cabinet: drawer fronts with pull handles and card holders."""
    W, D, H = 470.0, 620.0, 1320.0
    out = [rbox(-W / 2, W / 2, -D / 2, D / 2, 0.0, H, 6.0, 'office')]
    for k in range(4):
        z0 = 30.0 + k * (H - 50.0) / 4
        z1 = z0 + (H - 50.0) / 4 - 10.0
        out.append(box(-W / 2 + 15.0, W / 2 - 15.0, -D / 2 - 6.0, -D / 2 + 1.0, z0, z1, 'office'))
        zc = z1 - 90.0
        out.append(box(-70.0, 70.0, -D / 2 - 22.0, -D / 2 - 6.0, zc - 12.0, zc + 8.0, 'chrome'))
        out.append(box(-45.0, 45.0, -D / 2 - 9.0, -D / 2 - 6.0, zc + 25.0, zc + 60.0, 'chrome'))
        out.append(box(-38.0, 38.0, -D / 2 - 10.0, -D / 2 - 8.0, zc + 30.0, zc + 55.0, 'white'))
    return [("filing cabinet", out)]


def iron_safe(v):
    """A heavy iron safe: the body on a plinth with castors, the door with its rebate, hinges, brass handle,
    keyhole and the maker's plate."""
    W, D, H = 700.0, 650.0, 1100.0
    out = [box(-W / 2, W / 2, -D / 2, D / 2, 60.0, H, 'safe')]
    out.append(box(-W / 2 - 20.0, W / 2 + 20.0, -D / 2 - 20.0, D / 2 + 20.0, 40.0, 110.0, 'safe'))
    out.append(box(-W / 2 - 10.0, W / 2 + 10.0, -D / 2 - 10.0, D / 2 + 10.0, H, H + 40.0, 'safe'))
    out.append(box(-W / 2 + 50.0, W / 2 - 50.0, -D / 2 - 20.0, -D / 2 + 1.0, 160.0, H - 50.0, 'safe'))
    out.append(box(-W / 2 + 90.0, W / 2 - 90.0, -D / 2 - 26.0, -D / 2 - 19.0, 200.0, H - 90.0, 'safe'))
    for z in (300.0, H - 200.0):
        out.append(cyl((-W / 2 + 40.0, -D / 2 - 15.0, z - 60.0), (-W / 2 + 40.0, -D / 2 - 15.0, z + 60.0), 22.0, n=12, paint='safe'))
    out += handwheel((100.0, -D / 2 - 60.0, 640.0), Y, 80.0, n_spokes=4, paint='brass')
    out.append(cyl((100.0, -D / 2 - 26.0, 640.0), (100.0, -D / 2 - 62.0, 640.0), 18.0, n=12, paint='brass', up0=Z))
    out.append(cyl((-120.0, -D / 2 - 26.0, 640.0), (-120.0, -D / 2 - 34.0, 640.0), 30.0, n=16, paint='brass', up0=Z))
    out.append(box(-124.0, -116.0, -D / 2 - 36.0, -D / 2 - 33.0, 622.0, 650.0, 'dark'))
    out.append(box(-120.0, 120.0, -D / 2 - 30.0, -D / 2 - 25.0, H - 240.0, H - 150.0, 'brass'))
    for x in (-W / 2 + 60.0, W / 2 - 60.0):
        for y in (-D / 2 + 60.0, D / 2 - 60.0):
            out += _wheel((x, y, 40.0), X, 40.0, 30.0, tyre='iron')
    return [("safe", out)]


def bookcase(v):
    """A bookcase: sides, top, plinth, shelves - and the books, picked at random (the Random number gives
    another arrangement), as full as you set, some shelves left empty if you like, a few leaning over and the
    odd one lying flat with a small pile on it. The books are their own piece."""
    import random
    W, D, H = 1000.0, 320.0, 1900.0
    case = [box(-W / 2, -W / 2 + 22.0, -D / 2, D / 2, 0.0, H, 'wood'), box(W / 2 - 22.0, W / 2, -D / 2, D / 2, 0.0, H, 'wood')]
    case.append(box(-W / 2 - 20.0, W / 2 + 20.0, -D / 2 - 15.0, D / 2, H, H + 50.0, 'wood'))
    case.append(box(-W / 2, W / 2, -D / 2 - 8.0, D / 2, 0.0, 90.0, 'wood'))
    case.append(box(-W / 2, W / 2, D / 2 - 10.0, D / 2, 0.0, H, 'wood'))
    shelves = [90.0, 470.0, 820.0, 1170.0, 1520.0, H - 22.0]
    for z in shelves[1:]:
        case.append(box(-W / 2 + 20.0, W / 2 - 20.0, -D / 2 + 5.0, D / 2 - 5.0, z, z + 22.0, 'wood'))
    out = [("bookcase (separate)", case)]
    full = float(v.get('how_full', 75.0)) / 100.0
    if not v.get('fill', True) or full <= 0:
        return out
    rnd = random.Random(int(v.get('seed', 1)))
    empty_n = int(v.get('empty_shelves', 1))
    rows = list(range(len(shelves) - 1))
    empties = set(rnd.sample(rows, min(empty_n, len(rows)))) if empty_n else set()
    rows_out = []
    cols = ['book1', 'book2', 'book3', 'book4', 'wood', 'leather', 'fabric']
    for i in rows:
        if i in empties:
            continue
        z = shelves[i] + 22.0
        top = shelves[i + 1]
        books = []
        last_h = 150.0
        last_stand = False
        room = top - z - 25.0
        x = -W / 2 + 22.0 + (rnd.uniform(0, 120.0) if rnd.random() < 0.4 else 0.0)
        xmax = -W / 2 + 22.0 + (W - 44.0) * full
        while x < xmax - 30.0:
            if rnd.random() < 0.12 and x > -W / 2 + 80.0:
                x += rnd.uniform(30.0, 90.0)                     # a gap
                last_stand = False
                continue
            if rnd.random() < 0.08 and xmax - x > 300.0:
                # a book lying flat, with one or two on top of it
                bw, bd = rnd.uniform(190.0, 260.0), rnd.uniform(170.0, 230.0)
                zz = z
                for k in range(rnd.randint(1, 3)):
                    th = rnd.uniform(25.0, 45.0)
                    books.append(box(x + k * 6.0, x + bw - k * 6.0, -D / 2 + 30.0, -D / 2 + 30.0 + bd, zz, zz + th,
                                     rnd.choice(cols)))
                    zz += th - 0.5
                x += bw + 5.0
                last_stand = False
                continue
            t = rnd.uniform(18.0, 55.0)
            h = min(room, rnd.uniform(170.0, 290.0))
            dp = rnd.uniform(150.0, D - 50.0)
            books.append(box(x, x + t, -D / 2 + 30.0, -D / 2 + 30.0 + dp, z, z + h, rnd.choice(cols)))
            last_h = h
            last_stand = True
            x += t + 0.6
        if books:
            books.append(box(-W / 2 + 24.0, min(x, W / 2 - 24.0), -D / 2 + 40.0, -D / 2 + 120.0, z, z + 3.0, 'wood'))   # strip they stand on
        if last_stand and rnd.random() < 0.6 and x < W / 2 - 120.0:
            # the last one leaning over against the rest, its foot on the shelf
            t = rnd.uniform(22.0, 40.0)
            a = rnd.uniform(0.25, 0.45)
            h = min(room - 10.0, rnd.uniform(190.0, 260.0), last_h / math.cos(a) * 0.97)
            x0 = x + h * math.sin(a) - 8.0
            lean = box(0.0, t, -D / 2 + 30.0, -D / 2 + 30.0 + rnd.uniform(150.0, 220.0), 0.0, h, rnd.choice(cols))
            books.append(lean.mapped(lambda p, x0=x0, z=z, a=a: (x0 + p[0] * math.cos(a) - p[2] * math.sin(a), p[1],
                                                                  z - 1.0 + p[0] * math.sin(a) + p[2] * math.cos(a))))
        if books:
            rows_out.append(("books, shelf %d (separate)" % (i + 1), books))
    out += rows_out
    return out


def coat_stand(v):
    """A bentwood hat and coat stand: the turned pole with a collar and finial, three feet sweeping down to pads
    on the floor, and two rows of hooks curling up and over, each ending in a knob."""
    out = [turned((0.0, 0.0, 40.0), (0.0, 0.0, 1800.0), 26.0, 'spindle')]
    out.append(revolve(TURN_FINIAL(28.0), axis_from=(0.0, 0.0, 1790.0), axis=Z, n=nr(), paint='wood'))
    for z in (1560.0, 1680.0, 330.0):
        out.append(revolve([(0.0, 30.0), (14.0, 36.0), (28.0, 30.0)], axis_from=(0.0, 0.0, z - 14.0), axis=Z, n=nr(), paint='wood'))
    for k in range(3):
        a = 2 * math.pi * k / 3
        c, s = math.cos(a), math.sin(a)
        pts = bez([(5.0 * c, 5.0 * s, 330.0), (120.0 * c, 120.0 * s, 300.0), (300.0 * c, 300.0 * s, 120.0),
                   (360.0 * c, 360.0 * s, 18.0)], 14)
        out.append(curve_rod(pts, 17.0, 'wood'))
        out.append(cyl((360.0 * c, 360.0 * s, 0.0), (360.0 * c, 360.0 * s, 22.0), 26.0, n=nr(), paint='wood'))
    for row, (zt, reach) in enumerate(((1660.0, 175.0), (1540.0, 140.0))):
        for k in range(4):
            a = 2 * math.pi * k / 4 + (0.0 if row == 0 else math.pi / 4)
            c, s = math.cos(a), math.sin(a)
            pts = bez([(5.0 * c, 5.0 * s, zt), (reach * 0.6 * c, reach * 0.6 * s, zt + 70.0),
                       (reach * 1.15 * c, reach * 1.15 * s, zt + 60.0), (reach * 1.1 * c, reach * 1.1 * s, zt - 40.0),
                       (reach * 0.9 * c, reach * 0.9 * s, zt - 60.0)], 16)
            out.append(curve_rod(pts, 10.0, 'wood'))
            e = pts[-1]
            out.append(revolve([(0.0, 10.0), (8.0, 15.0), (18.0, 0.0)], axis_from=v_add(e, (0.0, 0.0, -2.0)),
                               axis=v_norm((-c, -s, 0.4)), n=10, paint='wood'))
    return [("coat stand", out)]


def typewriter(v):
    """An office typewriter: the black body, banks of round keys, the carriage roller with its knobs and
    return lever, and a sheet of paper."""
    out = []
    body = [(-200.0, 0.0), (190.0, 0.0), (190.0, 70.0), (120.0, 200.0), (-60.0, 230.0), (-200.0, 110.0)]
    out.append(extrude(body, -230.0, 230.0, axes='yzx', paint='dark'))
    out.append(box(-170.0, 170.0, 60.0, 160.0, 140.0, 230.0, 'dark'))
    for row in range(4):
        y = -170.0 + row * 45.0
        z = 60.0 + row * 33.0
        for k in range(10 + (row % 2)):
            x = -180.0 + k * 36.0 + (row % 2) * 18.0
            if x > 185.0:
                continue
            out.append(cyl((x, y, z), (x, y, z + 30.0), 3.5, n=6, paint='chrome'))
            out.append(cyl((x, y, z + 30.0), (x, y, z + 38.0), 14.0, n=10, paint='white'))
    out.append(box(-120.0, 120.0, -205.0, -185.0, 40.0, 60.0, 'chrome'))                      # space bar
    out.append(cyl((-260.0, 140.0, 270.0), (260.0, 140.0, 270.0), 45.0, n=nr(), paint='rubber', up0=Z))
    for s in (-1, 1):
        out.append(cyl((s * 260.0, 140.0, 270.0), (s * 300.0, 140.0, 270.0), 35.0, n=12, paint='chrome', up0=Z))
    out.append(curve_rod([(-262.0, 120.0, 300.0), (-300.0, 60.0, 340.0), (-330.0, 20.0, 345.0)], 7.0, 'chrome'))
    out.append(box(-150.0, 150.0, 150.0, 160.0, 300.0, 620.0, 'white').mapped(
        lambda p: (p[0], p[1] + (p[2] - 300.0) * 0.25, p[2])))
    return [("typewriter", out)]


def desk_lamp(v):
    """A banker's desk lamp: brass base and stem, the green glass shade."""
    out = [solid_turned([(0.0, 90.0), (18.0, 90.0), (28.0, 60.0), (36.0, 25.0)], 'brass')]
    out.append(curve_rod([(0.0, 0.0, 30.0), (0.0, 0.0, 280.0), (0.0, -40.0, 330.0), (0.0, -60.0, 330.0)], 9.0, 'brass'))
    sh = [(-60.0 + 75.0 * math.cos(math.pi * k / 10), 300.0 + 90.0 * math.sin(math.pi * k / 10)) for k in range(11)]
    out.append(extrude(sh, -170.0, 170.0, axes='yzx', paint='greenglass'))
    out.append(bar((110.0, -60.0, 300.0), (110.0, -60.0, 250.0), 3.0, 'brass'))
    return [("desk lamp", out)]


def waste_basket(v):
    """A wicker waste paper basket."""
    out = [vessel([(0.0, 120.0), (330.0, 160.0), (345.0, 166.0)], 8.0, 10.0, 'wicker')]
    for k in range(1, 9):
        z = k * 36.0
        out.append(torus((0.0, 0.0, z), Z, 120.0 + z * 40.0 / 330.0 + 1.0, 4.0, n_big=32, n_small=6, paint='wicker'))
    return [("waste paper basket", out)]


# ---------------------------------------------------------------------------
# House
# ---------------------------------------------------------------------------
def welsh_dresser(v):
    """A dresser in its three pieces, as the real one comes apart: the base (drawers, cupboard doors and the
    worktop), the rack (sides, shelves, plate rails, back and cornice) that sits on it with a lip to locate it,
    and the plates for each shelf as a strip that drops onto its rail."""
    W, D, H = 1500.0, 500.0, 870.0
    base = [box(-W / 2, W / 2, -D / 2 + 20.0, D / 2, 80.0, H - 30.0)]
    base.append(box(-W / 2 - 10.0, W / 2 + 10.0, -D / 2 + 10.0, D / 2, 0.0, 85.0))
    base.append(box(-W / 2 - 20.0, W / 2 + 20.0, -D / 2, D / 2 + 5.0, H - 30.0, H))
    for k in range(3):
        x0 = -W / 2 + 20.0 + k * (W - 40.0) / 3
        base += drawer(x0, x0 + (W - 40.0) / 3, H - 180.0, H - 34.0, -D / 2 + 20.0, n_knobs=2)
    third = (W - 40.0) / 3
    base += panel_door(-W / 2 + 20.0, -W / 2 + 20.0 + third, 95.0, H - 185.0, -D / 2 + 20.0, handle_x=-W / 2 + 20.0 + third - 50.0)
    base += panel_door(W / 2 - 20.0 - third, W / 2 - 20.0, 95.0, H - 185.0, -D / 2 + 20.0, handle_x=W / 2 - 20.0 - third + 50.0)
    base += panel_door(-W / 2 + 20.0 + third, W / 2 - 20.0 - third, 95.0, H - 185.0, -D / 2 + 20.0)
    Hr, Dr = 1100.0, 230.0
    yb = D / 2 - Dr
    rack = [box(-W / 2 + 20.0, W / 2 - 20.0, D / 2 - 15.0, D / 2, H, H + Hr)]
    for s in (-1, 1):
        rack.append(box(s * (W / 2 - 20.0) - 11.0, s * (W / 2 - 20.0) + 11.0, yb, D / 2, H, H + Hr))
    rack.append(box(-W / 2 - 10.0, W / 2 + 10.0, yb - 40.0, D / 2 + 10.0, H + Hr, H + Hr + 60.0))
    rack.append(box(-W / 2 + 20.0, W / 2 - 20.0, yb - 10.0, yb + 10.0, H + Hr - 120.0, H + Hr))
    rack.append(box(-W / 2 + 20.0, W / 2 - 20.0, yb, D / 2, H, H + 20.0))                  # bottom board, sits on the base
    rack.append(box(-W / 2 + 40.0, W / 2 - 40.0, yb + 20.0, D / 2 - 25.0, H - 8.0, H + 1.0))   # its locating lip
    shelves = [H + 20.0, H + 350.0, H + 670.0]
    for z in shelves[1:]:
        rack.append(box(-W / 2 + 20.0, W / 2 - 20.0, yb, D / 2, z - 20.0, z))
    for z in shelves:
        rack.append(box(-W / 2 + 20.0, W / 2 - 20.0, yb + 30.0, yb + 42.0, z, z + 25.0))        # plate rails
    out = [("dresser base (separate)", base), ("dresser rack (separate)", rack)]
    if v.get('fill', True):
        t = 0.25
        u = (0.0, math.sin(t), math.cos(t))
        nn = (0.0, -math.cos(t), math.sin(t))
        for i, z in enumerate(shelves):
            row = [box(-W / 2 + 60.0, W / 2 - 60.0, yb + 42.0, yb + 60.0, z, z + 14.0, 'china')]   # strip the plates stand on
            for k in range(6):
                x = -W / 2 + 130.0 + k * (W - 260.0) / 5
                r = 115.0 if k % 2 == 0 else 95.0
                base_p = (x, yb + 50.0 + r * math.sin(t), z + r * math.cos(t) + 4.0)
                row.append(plate_solid(r, 'china').mapped(
                    lambda q, base_p=base_p: v_add(base_p, v_add(v_add((q[0], 0.0, 0.0), v_mul(u, q[1])), v_mul(nn, q[2] - 8.0)))))
            out.append(("plates, shelf %d (separate)" % (i + 1), row))
    return out


def plate_solid(r, paint='china', at=(0.0, 0.0, 0.0)):
    """A dinner plate: the foot ring, the well and the raised rim."""
    return vessel([(0.0, r * 0.55), (2.0, r * 0.6), (5.0, r * 0.64), (13.0, r * 0.98), (15.0, r)], wt(3.5), 6.0, paint, at=at)


def chest_of_drawers(v):
    """A chest of drawers: two short drawers over three long ones, knobs, a moulded top and bun feet."""
    W, D, H = 1000.0, 480.0, 1000.0
    out = [box(-W / 2, W / 2, -D / 2, D / 2, 70.0, H - 25.0)]
    out.append(rbox(-W / 2 - 20.0, W / 2 + 20.0, -D / 2 - 15.0, D / 2, H - 25.0, H, 8.0))
    out.append(box(-W / 2 - 8.0, W / 2 + 8.0, -D / 2 - 8.0, D / 2, 70.0, 100.0))
    rows = [(110.0, 300.0), (310.0, 520.0), (530.0, 740.0)]
    for z0, z1 in rows:
        out += drawer(-W / 2 + 15.0, W / 2 - 15.0, z0, z1, -D / 2, n_knobs=2)
    for s in (-1, 1):
        x0, x1 = (-W / 2 + 15.0, -5.0) if s < 0 else (5.0, W / 2 - 15.0)
        out += drawer(x0, x1, 750.0, H - 35.0, -D / 2, n_knobs=1)
    for x in (-W / 2 + 50.0, W / 2 - 50.0):
        for y in (-D / 2 + 50.0, D / 2 - 50.0):
            out.append(revolve([(0.0, 30.0), (20.0, 45.0), (50.0, 42.0), (72.0, 30.0)], axis_from=(x, y, 0.0), axis=Z, n=nr(), paint='wood'))
    return [("chest of drawers", out)]


def wardrobe(v):
    """A double wardrobe: panelled doors, a drawer below, cornice and plinth."""
    W, D, H = 1250.0, 600.0, 2000.0
    out = [box(-W / 2, W / 2, -D / 2, D / 2, 100.0, H - 60.0)]
    out.append(box(-W / 2 - 25.0, W / 2 + 25.0, -D / 2 - 25.0, D / 2, H - 60.0, H))
    out.append(box(-W / 2 - 10.0, W / 2 + 10.0, -D / 2 - 10.0, D / 2, 0.0, 110.0))
    out += drawer(-W / 2 + 15.0, W / 2 - 15.0, 115.0, 330.0, -D / 2, n_knobs=2)
    for s in (-1, 1):
        x0, x1 = (-W / 2 + 15.0, -3.0) if s < 0 else (3.0, W / 2 - 15.0)
        out += panel_door(x0, x1, 340.0, H - 75.0, -D / 2, handle_x=-s * 40.0)
        out.append(box(x0 + 60.0, x1 - 60.0, -D / 2 - 10.0, -D / 2 - 8.0, 1000.0, H - 140.0, 'mirror'))
    return [("wardrobe", out)]


def iron_bed(v):
    """A brass and iron bedstead: head and foot ends with rails, uprights and brass knobs, the side irons, a
    mattress, pillows and a folded-back cover."""
    L, W = 1950.0, 1370.0
    out = []
    for y, h in ((L / 2, 1300.0), (-L / 2, 950.0)):
        for s in (-1, 1):
            out.append(bar((s * W / 2, y, 0.0), (s * W / 2, y, h), 20.0, 'iron'))
            out.append(revolve([(0.0, 28.0), (10.0, 38.0), (30.0, 40.0), (48.0, 20.0), (60.0, 0.0)],
                               axis_from=(s * W / 2, y, h - 4.0), axis=Z, n=12, paint='brass'))
            out.append(revolve([(0.0, 26.0), (30.0, 26.0)], axis_from=(s * W / 2, y, 0.0), axis=Z, n=10, paint='brass'))
        for z in (h - 40.0, h * 0.55, 380.0):
            out.append(bar((-W / 2, y, z), (W / 2, y, z), 11.0 if z < h - 50 else 16.0, 'brass' if z > h - 50 else 'iron'))
        for k in range(1, 9):
            x = -W / 2 + k * W / 9
            out.append(bar((x, y, 380.0), (x, y, h - 40.0), 7.0, 'iron'))
    for s in (-1, 1):
        out.append(box(s * W / 2 - 15.0, s * W / 2 + 15.0, -L / 2, L / 2, 330.0, 380.0, 'iron'))
    out.append(rbox(-W / 2 + 15.0, W / 2 - 15.0, -L / 2 + 25.0, L / 2 - 25.0, 380.0, 560.0, 50.0, 'bedding'))
    for s in (-1, 1):
        out.append(rbox(s * 330.0 - 290.0, s * 330.0 + 290.0, L / 2 - 470.0, L / 2 - 90.0, 560.0, 680.0, 60.0, 'white'))
    out.append(rbox(-W / 2 + 5.0, W / 2 - 5.0, -L / 2 + 15.0, L / 2 - 560.0, 555.0, 600.0, 40.0, 'fabric'))
    out.append(rbox(-W / 2 + 5.0, W / 2 - 5.0, L / 2 - 700.0, L / 2 - 560.0, 560.0, 615.0, 40.0, 'white'))
    for s in (-1, 1):
        out.append(box(s * (W / 2 + 4.0) - 6.0, s * (W / 2 + 4.0) + 6.0, -L / 2 + 30.0, L / 2 - 560.0, 330.0, 600.0, 'fabric'))
    return [("bedstead", out)]


def sideboard(v):
    """A sideboard: three drawers over cupboards, a raised back with a shelf, on turned feet."""
    W, D, H = 1650.0, 520.0, 900.0
    out = [box(-W / 2, W / 2, -D / 2, D / 2, 120.0, H - 25.0)]
    out.append(rbox(-W / 2 - 20.0, W / 2 + 20.0, -D / 2 - 15.0, D / 2, H - 25.0, H, 6.0))
    for k in range(3):
        x0 = -W / 2 + 15.0 + k * (W - 30.0) / 3
        out += drawer(x0, x0 + (W - 30.0) / 3, H - 190.0, H - 30.0, -D / 2, n_knobs=2, cup=True)
        out += panel_door(x0, x0 + (W - 30.0) / 3, 130.0, H - 200.0, -D / 2, handle_x=x0 + (W - 30.0) / 6)
    for x in (-W / 2 + 40.0, W / 2 - 40.0):
        for y in (-D / 2 + 40.0, D / 2 - 40.0):
            out.append(turned((x, y, 0.0), (x, y, 125.0), 32.0, 'bulb'))
    out.append(box(-W / 2, W / 2, D / 2 - 25.0, D / 2, H, H + 380.0))
    out.append(box(-W / 2 + 40.0, W / 2 - 40.0, D / 2 - 170.0, D / 2, H + 260.0, H + 285.0))
    for s in (-1, 1):
        out.append(turned((s * (W / 2 - 60.0), D / 2 - 140.0, H), (s * (W / 2 - 60.0), D / 2 - 140.0, H + 262.0), 18.0, 'baluster'))
    return [("sideboard", out)]


def mantel_clock(v):
    """A mantel clock: arched wooden case on a stepped base, the dial with its bezel and hands."""
    out = [box(-200.0, 200.0, -80.0, 80.0, 0.0, 30.0), box(-180.0, 180.0, -70.0, 70.0, 30.0, 200.0)]
    arch = [(180.0 * math.cos(math.pi * k / 14), 200.0 + 110.0 * math.sin(math.pi * k / 14)) for k in range(15)]
    out.append(extrude(arch, -70.0, 70.0, axes='xzy', paint='wood'))
    out.append(cyl((0.0, -70.0, 210.0), (0.0, -78.0, 210.0), 95.0, n=max(24, nr()), paint='brass', up0=Z))
    out.append(cyl((0.0, -76.0, 210.0), (0.0, -80.0, 210.0), 82.0, n=max(24, nr()), paint='dial', up0=Z))
    out.append(box(-3.0, 3.0, -83.0, -79.0, 210.0, 275.0, 'dark'))
    out.append(box(0.0, 50.0, -84.0, -80.0, 207.0, 213.0, 'dark'))
    for x in (-185.0, 185.0):
        out.append(revolve([(0.0, 14.0), (10.0, 14.0), (20.0, 0.0)], axis_from=(x, -70.0, -8.0), axis=Z, n=10, paint='brass'))
    return [("mantel clock", moved(out, (0, 0, 8.0)))]


def kitchen_range(v):
    """A black-leaded kitchen range: the fire in the middle with its bars, an oven one side and a boiler the
    other (brass tap), the hot plate on top, the mantel shelf with its brass rail, and the flue into the
    chimney breast."""
    W, D, H = 1500.0, 550.0, 900.0
    out = [box(-W / 2, W / 2, -D / 2, D / 2, 0.0, H - 40.0, 'range')]
    out.append(box(-W / 2 - 20.0, W / 2 + 20.0, -D / 2 - 30.0, D / 2, H - 40.0, H, 'range'))
    out.append(box(-W / 2 - 30.0, W / 2 + 30.0, -D / 2 - 40.0, D / 2, 0.0, 40.0, 'range'))
    # the fire
    out.append(box(-220.0, 220.0, -D / 2 - 8.0, -D / 2 + 60.0, 300.0, 700.0, 'dark'))
    out.append(box(-200.0, 200.0, -D / 2 + 50.0, -D / 2 + 70.0, 320.0, 690.0, 'fire'))
    for k in range(6):
        z = 330.0 + k * 60.0
        out.append(bar((-230.0, -D / 2 - 15.0, z), (230.0, -D / 2 - 15.0, z), 9.0, 'range'))
    for x in (-230.0, 230.0):
        out.append(box(x - 15.0, x + 15.0, -D / 2 - 25.0, -D / 2, 280.0, 710.0, 'range'))
    out.append(box(-260.0, 260.0, -D / 2 - 40.0, -D / 2, 120.0, 280.0, 'range'))                       # ash pit front
    out.append(box(-150.0, 150.0, -D / 2 - 44.0, -D / 2 - 40.0, 160.0, 240.0, 'brass'))
    for s in (-1, 1):
        x0, x1 = (-W / 2 + 40.0, -290.0) if s < 0 else (290.0, W / 2 - 40.0)
        out.append(box(x0, x1, -D / 2 - 15.0, -D / 2, 140.0, 700.0, 'range'))                           # oven / boiler door
        out.append(box(x0 + 40.0, x1 - 40.0, -D / 2 - 22.0, -D / 2 - 14.0, 180.0, 660.0, 'range'))
        hx = x1 - 50.0 if s < 0 else x0 + 50.0
        out.append(box(hx - 10.0, hx + 10.0, -D / 2 - 55.0, -D / 2 - 15.0, 380.0, 460.0, 'brass'))
        out.append(cyl(((x0 + x1) / 2, -D / 2 - 22.0, 600.0), ((x0 + x1) / 2, -D / 2 - 30.0, 600.0), 40.0, n=12, paint='brass', up0=Z))
    out.append(curve_rod([(W / 2 - 150.0, -D / 2 + 5.0, 120.0), (W / 2 - 150.0, -D / 2 - 70.0, 120.0),
                          (W / 2 - 150.0, -D / 2 - 70.0, 90.0)], 12.0, 'brass'))                       # boiler tap
    for x in (-500.0, 0.0, 500.0):                                                                  # hot plate rings
        out.append(cyl((x, 0.0, H), (x, 0.0, H + 6.0), 140.0, n=max(20, nr()), paint='range'))
        out.append(cyl((x, 0.0, H + 5.0), (x, 0.0, H + 9.0), 60.0, n=max(12, nr()), paint='range'))
    # chimney breast surround and the mantel
    out.append(box(-W / 2 - 150.0, -W / 2 - 30.0, -D / 2 - 30.0, D / 2, 0.0, 1650.0, 'range'))
    out.append(box(W / 2 + 30.0, W / 2 + 150.0, -D / 2 - 30.0, D / 2, 0.0, 1650.0, 'range'))
    out.append(box(-W / 2 - 30.0, W / 2 + 30.0, -D / 2 + 100.0, D / 2, H, 1650.0, 'range'))
    out.append(box(-W / 2 - 200.0, W / 2 + 200.0, -D / 2 - 90.0, D / 2, 1650.0, 1690.0, 'wood'))       # mantel shelf
    out.append(bar((-W / 2 - 20.0, -D / 2 + 40.0, 1450.0), (W / 2 + 20.0, -D / 2 + 40.0, 1450.0), 12.0, 'brass'))
    for x in (-W / 2 - 20.0, W / 2 + 20.0):
        out.append(box(x - 10.0, x + 10.0, -D / 2 + 30.0, -D / 2 + 100.0, 1440.0, 1460.0, 'brass'))
    return [("kitchen range", out)]


def belfast_sink(v):
    """A deep Belfast sink in pieces that print easily: the sink (an open box, the front edge rounded, overflow
    slot and plug hole), the brick piers joined by a plinth with a ledge the sink drops into, the draining board
    (printed flat, grooves cut in, a lip over the sink edge and a leg) and the splashback with its taps (printed
    flat on its back, short chunky taps)."""
    L, W, H = 760.0, 460.0, 250.0
    zt = 900.0
    z0 = zt - H
    t = wt(30.0)
    sink = [box(-L / 2, L / 2, -W / 2, W / 2, z0, z0 + t, 'china')]
    sink.append(box(-L / 2, L / 2, -W / 2, -W / 2 + t, z0, zt, 'china'))
    sink.append(box(-L / 2, L / 2, W / 2 - t, W / 2, z0, zt, 'china'))
    sink.append(box(-L / 2, -L / 2 + t, -W / 2, W / 2, z0, zt, 'china'))
    sink.append(box(L / 2 - t, L / 2, -W / 2, W / 2, z0, zt, 'china'))
    sink.append(cyl((-L / 2 + 1.0, -W / 2 + t / 2, zt), (L / 2 - 1.0, -W / 2 + t / 2, zt), t / 2 + 2.0, n=12, paint='china', up0=Z))
    sink.append(cyl((0.0, 0.0, z0 + t - 1.0), (0.0, 0.0, z0 + t + 1.0), 30.0, n=12, paint='dark'))
    sink.append(box(-50.0, 50.0, W / 2 - t - 1.0, W / 2 - t + 1.0, zt - 60.0, zt - 45.0, 'dark'))
    piers = [box(-L / 2 - 60.0, L / 2 + 60.0, -W / 2 + 10.0, W / 2, 0.0, 80.0, 'brick')]
    for x in (-L / 2 + 60.0, L / 2 - 60.0):
        piers.append(box(x - 110.0, x + 110.0, -W / 2 + 10.0, W / 2, 0.0, z0, 'brick'))
        for k in range(1, int(z0 / 75.0)):
            z = k * 75.0
            piers.append(box(x - 112.0, x + 112.0, -W / 2 + 8.0, -W / 2 + 12.0, z - 4.0, z + 4.0, 'concrete'))
        piers.append(box(x - 112.0, x + 112.0, -W / 2 + 8.0, W / 2, z0 - 20.0, z0, 'concrete'))     # the ledge
    db = [box(L / 2, L / 2 + 650.0, -W / 2, W / 2, zt, zt + wt(28.0), 'wood')]
    for k in range(6):
        y = -W / 2 + 60.0 + k * (W - 120.0) / 5
        db.append(box(L / 2 + 30.0, L / 2 + 620.0, y - 5.0, y + 5.0, zt + wt(28.0) - 0.5, zt + wt(28.0) + 4.0, 'wood'))
    db.append(box(L / 2 - 25.0, L / 2 + 5.0, -W / 2, W / 2, zt - 12.0, zt + wt(28.0), 'wood'))     # lip over the sink
    db.append(box(L / 2 + 600.0, L / 2 + 640.0, -20.0, 20.0, 0.0, zt, 'wood'))                     # its leg
    sb = [box(-L / 2 - 50.0, L / 2 + 700.0, W / 2, W / 2 + wt(15.0), zt - 20.0, zt + 300.0, 'tile')]
    for s in (-1, 1):
        x = s * 120.0
        sb.append(cyl((x, W / 2 + 1.0, zt + 200.0), (x, W / 2 - 50.0, zt + 200.0), 18.0, n=12, paint='brass', up0=Z))
        sb.append(cyl((x, W / 2 - 50.0, zt + 210.0), (x, W / 2 - 50.0, zt + 150.0), 16.0, n=12, paint='brass'))
        sb.append(revolve([(0.0, 26.0), (22.0, 26.0), (30.0, 12.0)], axis_from=(x, W / 2 - 50.0, zt + 205.0), axis=Z, n=8, paint='brass'))
    return [("sink (separate)", sink), ("brick piers (separate)", piers), ("draining board (separate)", db),
            ("splashback and taps (separate)", sb)]


def mangle(v):
    """A cast iron mangle: the A frame ends, two wooden rollers, the big hand wheel with its handle, the
    pressure screw on top and the wooden tray."""
    out = []
    W = 700.0
    for s in (-1, 1):
        x = s * W / 2
        end = [(-350.0, 0.0), (-250.0, 0.0), (-80.0, 800.0), (80.0, 800.0), (250.0, 0.0), (350.0, 0.0),
               (110.0, 1350.0), (-110.0, 1350.0)]
        out.append(extrude(end, x - 18.0, x + 18.0, axes='yzx', paint='iron'))
        out += _wheel((x, -300.0, 50.0), X, 50.0, 30.0, tyre='iron')
        out += _wheel((x, 300.0, 50.0), X, 50.0, 30.0, tyre='iron')
    out.append(box(-W / 2, W / 2, -20.0, 20.0, 1330.0, 1370.0, 'iron'))
    out.append(cyl((0.0, 0.0, 1370.0), (0.0, 0.0, 1500.0), 16.0, n=10, paint='iron'))
    out.append(cyl((-120.0, 0.0, 1500.0), (120.0, 0.0, 1500.0), 14.0, n=10, paint='iron', up0=Z))
    for z in (1060.0, 1220.0):
        out.append(cyl((-W / 2 + 20.0, 0.0, z), (W / 2 - 20.0, 0.0, z), 75.0, n=max(16, nr()), paint='wood', up0=Z))
        out.append(cyl((-W / 2 - 30.0, 0.0, z), (W / 2 + 30.0, 0.0, z), 20.0, n=10, paint='iron', up0=Z))
    out += handwheel((W / 2 + 60.0, 0.0, 1060.0), X, 330.0, n_spokes=6, paint='iron')
    out.append(cyl((W / 2 + 60.0, 0.0, 1060.0 + 290.0), (W / 2 + 170.0, 0.0, 1060.0 + 290.0), 18.0, n=10, paint='wood', up0=Z))
    out.append(box(-W / 2, W / 2, -450.0, -60.0, 960.0, 980.0, 'wood'))
    out.append(box(-W / 2, W / 2, -60.0, 0.0, 960.0, 990.0, 'wood'))
    return [("mangle", out)]


def tin_bath(v):
    """A galvanised tin bath: oval and tapering, a ridge pressed round its sides, the rolled rim, and at each end
    a strong handle - a pressed plate riveted to the side with a thick rolled grip."""
    sx = 1.75
    out = [vessel([(0.0, 290.0), (12.0, 300.0), (330.0, 330.0), (340.0, 336.0)], 7.0, 8.0, 'galv', sx=sx, sy=1.0)]
    out.append(torus((0.0, 0.0, 338.0), Z, 334.0, 9.0, n_big=48, n_small=8, paint='galv').mapped(lambda p: (p[0] * sx, p[1], p[2])))
    out.append(torus((0.0, 0.0, 170.0), Z, 316.0, 7.0, n_big=48, n_small=6, paint='galv').mapped(lambda p: (p[0] * sx, p[1], p[2])))
    for s in (-1, 1):
        xw = s * (320.0 * sx + 5.0)                      # the end of the bath at about z = 250
        out.append(box(xw - 14.0 if s > 0 else xw - 6.0, xw + 6.0 if s > 0 else xw + 14.0, -70.0, 70.0, 215.0, 305.0, 'galv'))
        for y in (-50.0, 50.0):
            out.append(rivet((xw + s * 6.0, y, 285.0), (float(s), 0.0, 0.0), 12.0, 'galv'))
        grip = bez([(xw, -55.0, 300.0), (xw + s * 60.0, -55.0, 300.0), (xw + s * 65.0, 0.0, 300.0), (xw + s * 60.0, 55.0, 300.0),
                    (xw, 55.0, 300.0)], 14)
        out.append(curve_rod(grip, max(12.0, THICK[0]), 'galv'))
    return [("tin bath", out)]


def upright_piano(v):
    """An upright piano: the case, keyboard with white and black keys, the fall board, the music desk with
    candle sconces, pedals and the toes at the front."""
    W, D, H = 1420.0, 600.0, 1300.0
    out = [box(-W / 2, W / 2, 0.0, D, 0.0, H, 'piano')]
    out.append(box(-W / 2 - 15.0, W / 2 + 15.0, -20.0, D + 15.0, H, H + 30.0, 'piano'))
    out.append(box(-W / 2, W / 2, -280.0, 0.0, 640.0, 700.0, 'piano'))                                # key bed
    for s in (-1, 1):
        x0, x1 = (-W / 2, -W / 2 + 40.0) if s < 0 else (W / 2 - 40.0, W / 2)
        out.append(box(x0, x1, -280.0, 0.0, 640.0, 800.0, 'piano'))
        out.append(turned((s * (W / 2 - 40.0), -260.0, 0.0), (s * (W / 2 - 40.0), -260.0, 640.0), 30.0, 'bulb', 'piano'))
    kw = (W - 120.0) / 52
    for k in range(52):
        x = -W / 2 + 60.0 + k * kw
        out.append(box(x + 0.8, x + kw - 0.8, -270.0, -100.0, 700.0, 722.0, 'white'))
        if k % 7 not in (2, 6) and k < 51:
            out.append(box(x + kw * 0.7, x + kw * 1.3, -190.0, -100.0, 722.0, 734.0, 'dark'))
    out.append(box(-W / 2 + 40.0, W / 2 - 40.0, -110.0, 0.0, 722.0, 800.0, 'piano'))                    # fall board
    out.append(box(-W / 2 + 60.0, W / 2 - 60.0, -40.0, 0.0, 820.0, 1150.0, 'piano'))                   # front panel
    out.append(box(-300.0, 300.0, -80.0, -40.0, 900.0, 920.0, 'piano'))                                # music ledge
    for s in (-1, 1):
        out.append(curve_rod([(s * 520.0, -40.0, 1000.0), (s * 560.0, -120.0, 1000.0)], 10.0, 'brass'))
        out.append(revolve([(0.0, 30.0), (10.0, 30.0), (14.0, 0.0)], axis_from=(s * 560.0, -125.0, 995.0), axis=Z, n=10, paint='brass'))
        out.append(cyl((s * 560.0, -125.0, 1008.0), (s * 560.0, -125.0, 1090.0), 11.0, n=8, paint='candle'))
    for x in (-60.0, 60.0):
        out.append(box(x - 20.0, x + 20.0, -120.0, 0.0, 70.0, 85.0, 'brass'))
    return [("upright piano", out)]


def dolly_tub(v):
    """A ribbed galvanised dolly tub with the wooden dolly (posser) standing in it."""
    out = [vessel([(0.0, 220.0), (10.0, 230.0), (650.0, 260.0), (660.0, 266.0)], 6.0, 10.0, 'galv')]
    for k in range(1, 7):
        z = k * 90.0
        out.append(torus((0.0, 0.0, z), Z, 231.0 + z * 30.0 / 650.0, 9.0, n_big=36, n_small=6, paint='galv'))
    out.append(torus((0.0, 0.0, 663.0), Z, 263.0, 9.0, n_big=36, n_small=6, paint='galv'))
    out.append(solid_turned([(10.0, 110.0), (130.0, 110.0), (140.0, 30.0)], 'wood'))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        out.append(bar((70.0 * math.cos(a), 70.0 * math.sin(a), 10.0), (70.0 * math.cos(a), 70.0 * math.sin(a), 130.0), 16.0))
    out.append(bar((0.0, 0.0, 130.0), (0.0, 0.0, 1000.0), 18.0))
    out.append(bar((-170.0, 0.0, 950.0), (170.0, 0.0, 950.0), 17.0))
    return [("dolly tub and posser", out)]


def coal_scuttle(v):
    """A coal scuttle with its handles, heaped with coal."""
    out = [vessel([(30.0, 170.0), (250.0, 200.0), (300.0, 205.0)], wt(5.0), 40.0, 'range')]
    out.append(solid_turned([(0.0, 150.0), (32.0, 172.0)], 'range'))
    for s in (-1, 1):
        out.append(box_c((s * 200.0, 0.0, 280.0), 16.0, 30.0, 40.0, 'range'))
    out.append(curve_rod(bez([(-200.0, 0.0, 285.0), (-200.0, 0.0, 460.0), (200.0, 0.0, 460.0), (200.0, 0.0, 285.0)], 16), 9.0, 'brass'))
    out.append(curve_rod(bez([(0.0, 185.0, 90.0), (0.0, 280.0, 110.0), (0.0, 280.0, 220.0), (0.0, 195.0, 240.0)], 12), 9.0, 'brass'))
    out.append(solid_turned([(150.0, 196.0), (230.0, 150.0), (270.0, 80.0), (285.0, 0.0)], 'coal'))        # the heap
    import random
    rnd = random.Random(3)
    for k in range(16):
        a = 2.39996 * k
        r = 150.0 * math.sqrt((k + 0.5) / 16)
        zc = 285.0 - 140.0 * (r / 196.0) ** 1.6
        c = (r * math.cos(a), r * math.sin(a), zc - 8.0)
        out += rot_z([box_c(c, rnd.uniform(40.0, 70.0), rnd.uniform(35.0, 55.0), rnd.uniform(30.0, 45.0), 'coal')], a, about=c)
    return [("coal scuttle", out)]





# ---------------------------------------------------------------------------
# Kitchen and table: pots and pans, the teapot, cups, plates, knives, forks and spoons
# ---------------------------------------------------------------------------



def lid_on(z, r, paint='pan', knob_paint=None):
    """A pan lid sitting on a rim at height z: a shallow dome with a knob."""
    out = [solid_turned([(z - 4.0, r - 4.0), (z, r + 3.0), (z + 4.0, r + 3.0), (z + r * 0.18, r * 0.55),
                         (z + r * 0.22, r * 0.2)], paint)]
    out.append(solid_turned([(z + r * 0.2, 9.0), (z + r * 0.2 + 12.0, 9.0), (z + r * 0.2 + 18.0, 18.0),
                             (z + r * 0.2 + 26.0, 16.0), (z + r * 0.2 + 28.0, 0.0)], knob_paint or 'dark'))
    return out


def saucepan_at(x, r, h, with_lid=True):
    out = [vessel([(0.0, r - 6.0), (4.0, r), (h, r), (h + 3.0, r + 2.0)], 2.5, 4.0, 'pan', at=(x, 0.0, 0.0))]
    a = (x + r - 2.0, 0.0, h - 18.0)
    b = (x + r + 2.6 * r, 0.0, h + 10.0)
    out.append(sq(a, b, 22.0, 10.0, 'pan'))
    out.append(sq(v_lerp(a, b, 0.45), v_add(b, (25.0, 0.0, 6.0)), 26.0, 18.0, 'dark'))
    if with_lid:
        out += moved(lid_on(h + 3.0, r, 'pan'), (x, 0.0, 0.0))
    return out


def saucepans(v):
    """Three saucepans, small to large, each with its lid as its own piece."""
    out = []
    for i, (x, r, h) in enumerate(((-360.0, 70.0, 90.0), (-60.0, 90.0, 110.0), (280.0, 110.0, 130.0))):
        pan = saucepan_at(x, r, h, with_lid=False)
        out.append(("saucepan %d (separate)" % (i + 1), pan))
        out.append(("lid %d (separate)" % (i + 1), moved(lid_on(h + 3.0, r, 'pan'), (x, 0.0, 0.0))))
    return out


def frying_pan(v):
    """A frying pan: flared sides and a long handle."""
    out = [vessel([(0.0, 105.0), (6.0, 120.0), (45.0, 140.0), (48.0, 142.0)], 3.0, 4.0, 'iron')]
    out.append(sq((132.0, 0.0, 38.0), (420.0, 0.0, 70.0), 26.0, 10.0, 'iron'))
    out.append(cyl((400.0, 0.0, 68.0), (412.0, 0.0, 69.0), 9.0, n=10, paint='dark', up0=Z))
    return [("frying pan", out)]


def stew_pot(v):
    """A cast iron cooking pot on its three legs, with the bail handle - and its lid as its own piece."""
    out = [vessel([(40.0, 80.0), (60.0, 140.0), (130.0, 165.0), (230.0, 150.0), (240.0, 156.0)], 6.0, 50.0, 'iron')]
    for k in range(3):
        a = 2 * math.pi * k / 3
        out.append(bar((105.0 * math.cos(a), 105.0 * math.sin(a), 0.0), (90.0 * math.cos(a), 90.0 * math.sin(a), 65.0), 12.0, 'iron'))
    for s in (-1, 1):
        out.append(cyl((s * 145.0, 0.0, 215.0), (s * 172.0, 0.0, 215.0), 14.0, n=10, paint='iron', up0=Z))
    out.append(curve_rod([(-168.0, 0.0, 215.0)] + [(-168.0 * math.cos(math.pi * k / 10), 0.0, 215.0 + 150.0 * math.sin(math.pi * k / 10))
                                                  for k in range(1, 10)] + [(168.0, 0.0, 215.0)], 5.0, 'iron'))
    return [("cooking pot (separate)", out), ("lid (separate)", lid_on(240.0, 150.0, 'iron', 'iron'))]


def kettle(v):
    """A stove-top kettle: round body, the spout, the hinged bail handle with its wooden grip and the lid."""
    out = [solid_turned([(0.0, 105.0), (6.0, 112.0), (80.0, 115.0), (120.0, 95.0), (150.0, 60.0), (156.0, 58.0)], 'pan')]
    out += lid_on(156.0, 56.0, 'pan', 'wood')
    out.append(spout((80.0, 0.0, 50.0), (1.0, 0.0, 0.0), 120.0, 22.0, 10.0, 150.0, 'pan'))
    for s in (-1, 1):
        out.append(box_c((0.0, s * 75.0, 150.0), 20.0, 14.0, 26.0, 'pan'))
    out.append(curve_rod([(0.0, -75.0, 160.0)] + [(0.0, -75.0 * math.cos(math.pi * k / 10), 160.0 + 120.0 * math.sin(math.pi * k / 10))
                                                 for k in range(1, 10)] + [(0.0, 75.0, 160.0)], 6.0, 'pan'))
    out.append(cyl((0.0, -40.0, 275.0), (0.0, 40.0, 274.0), 14.0, n=10, paint='wood', up0=Z))
    return [("kettle", out)]


def teapot_parts(at=(0.0, 0.0, 0.0), s=1.0, paint='glaze'):
    """A round 'Brown Betty' teapot: the body, its spout and handle, the lid and knob."""
    def P(x, y, z):
        return (at[0] + x * s, at[1] + y * s, at[2] + z * s)
    out = [solid_turned([(0.0, 55.0 * s), (5.0 * s, 62.0 * s), (30.0 * s, 95.0 * s), (70.0 * s, 110.0 * s), (110.0 * s, 98.0 * s),
                         (132.0 * s, 72.0 * s), (136.0 * s, 64.0 * s)], paint, at=at)]
    out.append(solid_turned([(134.0 * s, 64.0 * s), (138.0 * s, 66.0 * s), (152.0 * s, 48.0 * s), (158.0 * s, 16.0 * s),
                             (170.0 * s, 18.0 * s), (176.0 * s, 0.0)], paint, at=at))
    out.append(spout(P(90.0, 0.0, 50.0), (1.0, 0.0, 0.0), 95.0 * s, 20.0 * s, 9.0 * s, 85.0 * s, paint))
    out.append(loop_handle(P(-100.0, 0.0, 75.0), (-1.0, 0.0, 0.0), Z, 40.0 * s, 45.0 * s, 8.0 * s, -1.7, 1.7, paint))
    return out


def teapot(v):
    return [("teapot", teapot_parts())]


def cup_parts(at=(0.0, 0.0, 0.0), paint='china', saucer=True):
    out = []
    z = 0.0
    if saucer:
        out.append(solid_turned([(0.0, 40.0), (3.0, 45.0), (6.0, 45.0), (9.0, 62.0), (17.0, 75.0), (17.0 + wt(3.0), 75.0),
                                 (18.0 + wt(3.0), 0.0)], paint, at=at))
        z = 12.0
    prof = [(z, 26.0), (z + 4.0, 30.0), (z + 30.0, 40.0), (z + 65.0, 45.0)]
    out.append(vessel(prof, 3.0, z + 5.0, paint, at=(at[0], at[1], at[2])))
    out.append(handle_c(v_add(at, (41.0, 0.0, z + 52.0)), v_add(at, (33.0, 0.0, z + 20.0)), X, 18.0, 4.5, paint))
    return out


def cup_and_saucer(v):
    """A teacup and saucer (the cup its own piece, to sit on the saucer)."""
    parts = cup_parts()
    return [("saucer (separate)", parts[:1]), ("cup (separate)", parts[1:])]


def plate_stack(v):
    """A stack of dinner plates, and a side plate on top."""
    n = max(1, int(v.get('plates', 6)))
    out = [plate_solid(125.0, 'china', at=(0.0, 0.0, k * 5.5)) for k in range(n)]
    out.append(plate_solid(90.0, 'china', at=(0.0, 0.0, n * 5.5)))
    return [("plates", out)]


def _flat(poly, t, z0=0.0, paint='steel'):
    return extrude(poly, z0, z0 + t, axes='xyz', paint=paint)


def cutlery_parts(at=(0.0, 0.0, 0.0), ang=0.0):
    """A knife, fork and spoon laid side by side, flat on the table: each one outline, end to end."""
    t = wt(2.2)
    k_ = []
    # knife: blade into a bolster and handle - one outline, the handle a touch thicker
    knife = [(-215.0, -46.0), (-115.0, -47.0), (-108.0, -48.0), (-100.0, -44.0), (10.0, -47.0), (20.0, -44.0), (24.0, -40.0),
             (20.0, -35.0), (-100.0, -33.0), (-108.0, -32.0), (-115.0, -33.0), (-215.0, -34.0)]
    k_.append(_flat(knife, t, 0.0, 'steel'))
    k_.append(slab(rrect(100.0, 13.0, 6.0, 3, -165.0, -40.0), t - 0.2, t * 1.9, 'handle'))
    # fork: handle and neck as one outline, the four tines running out of the neck (overlapping it)
    k_.append(_flat([(-215.0, -6.0), (-120.0, -8.0), (-40.0, -4.0), (-15.0, -11.0), (-5.0, -11.0), (-5.0, 11.0),
                     (-15.0, 11.0), (-40.0, 4.0), (-120.0, 8.0), (-215.0, 6.0)], t, 0.0, 'steel'))
    for k in range(4):
        y = -8.5 + k * 5.65
        k_.append(box(-12.0, 35.0, y - max(1.6, WALL[0] / 2), y + max(1.6, WALL[0] / 2), 0.0, t, 'steel'))
    # spoon: handle running into a dished oval bowl
    k_.append(_flat([(-215.0, 34.0), (-80.0, 36.5), (-10.0, 38.0), (-10.0, 42.0), (-80.0, 43.5), (-215.0, 46.0)], t, 0.0, 'steel'))
    bowl = []
    n = 20
    for i in range(n):
        a = 2 * math.pi * i / n
        bowl.append((25.0 + 36.0 * math.cos(a), 40.0 + 21.0 * math.sin(a)))
    k_.append(_flat(bowl, t, 0.0, 'steel'))
    k_.append(solid_turned([(t - 0.5, 16.0), (t + 3.0, 19.0), (t + 4.0, 0.0)], 'steel', at=(25.0, 40.0, 0.0), sx=2.0, sy=1.0))
    out = k_
    if ang:
        out = rot_z(out, ang)
    return moved(out, at)


def cutlery(v):
    """A knife, a fork and a spoon - each its own piece."""
    c = cutlery_parts()
    return [("knife (separate)", c[0:2]), ("fork (separate)", c[2:7]), ("spoon (separate)", c[7:10])]


def place_setting(v):
    """A place setting: dinner plate, the knife, fork and spoon, and a cup and saucer - each its own piece."""
    cut = cutlery_parts((0.0, 0.0, 0.0), math.pi / 2)
    cp = cup_parts((230.0, 150.0, 0.0))
    return [("dinner plate (separate)", [plate_solid(125.0, 'china')]),
            ("knife (separate)", moved(cut[0:2], (180.0, 0.0, 0.0))), ("fork (separate)", moved(cut[2:7], (-200.0, 0.0, 0.0))),
            ("spoon (separate)", moved(cut[7:10], (215.0, 0.0, 0.0))),
            ("saucer (separate)", cp[:1]), ("cup (separate)", cp[1:])]


def jug_parts(at=(0.0, 0.0, 0.0), s=1.0, paint='china'):
    """A jug: the body with its rim pulled out into a pouring lip at the front (+x), and the handle opposite."""
    prof = [(0.0, 55.0 * s), (5.0 * s, 62.0 * s), (60.0 * s, 78.0 * s), (130.0 * s, 62.0 * s), (190.0 * s, 70.0 * s),
            (200.0 * s, 74.0 * s)]
    out = [vessel(prof, 4.0 * s, 6.0 * s, paint, at=at, lip=26.0 * s)]
    out.append(handle_c(v_add(at, (-66.0 * s, 0.0, 180.0 * s)), v_add(at, (-70.0 * s, 0.0, 85.0 * s)), (-1.0, 0.0, 0.0),
                        34.0 * s, max(7.0 * s, 2.0), paint))
    return out


def milk_jug(v):
    """A milk jug with a pulled-out pouring lip."""
    return [("jug", jug_parts(s=0.6))]


def mixing_bowl(v):
    """A big earthenware mixing bowl: cream inside, the outside ribbed."""
    out = [vessel([(0.0, 90.0), (8.0, 100.0), (60.0, 160.0), (130.0, 190.0), (140.0, 196.0)], 7.0, 10.0, 'glaze',
                  inner_paint='china')]
    return [("mixing bowl", out)]


def tea_tray(v):
    """A tea tray with the teapot, milk jug, sugar bowl and two cups and saucers - each its own piece."""
    tray = [rbox(-330.0, 330.0, -220.0, 220.0, 0.0, wt(10.0), 30.0, 'wood')]
    for (x0, x1, y0, y1) in ((-330.0, 330.0, -220.0, -220.0 + wt(10.0)), (-330.0, 330.0, 220.0 - wt(10.0), 220.0),
                             (-330.0, -330.0 + wt(10.0), -220.0, 220.0), (330.0 - wt(10.0), 330.0, -220.0, 220.0)):
        tray.append(box(x0, x1, y0, y1, 0.0, 40.0, 'wood'))
    zt = wt(10.0)
    c1, c2 = cup_parts((120.0, 90.0, zt)), cup_parts((250.0, 40.0, zt))
    return [("tray (separate)", tray), ("teapot (separate)", teapot_parts((-140.0, -40.0, zt), 0.9)),
            ("milk jug (separate)", jug_parts((90.0, -120.0, zt), 0.5)),
            ("sugar bowl (separate)", [vessel([(0.0, 35.0), (40.0, 50.0), (50.0, 52.0)], 3.0, 5.0, 'china', at=(220.0, -130.0, zt))]),
            ("saucer 1 (separate)", c1[:1]), ("cup 1 (separate)", c1[1:]),
            ("saucer 2 (separate)", c2[:1]), ("cup 2 (separate)", c2[1:])]


def kitchen_scales(v):
    """Kitchen balance scales: cast iron stand, the brass pan on one side and the platform with a stack of
    weights on the other."""
    out = [rbox(-200.0, 200.0, -70.0, 70.0, 0.0, 40.0, 15.0, 'iron')]
    out.append(box(-30.0, 30.0, -30.0, 30.0, 40.0, 110.0, 'iron'))
    out.append(box(-180.0, 180.0, -18.0, 18.0, 100.0, 125.0, 'iron'))
    for s in (-1, 1):
        out.append(bar((s * 150.0, 0.0, 120.0), (s * 150.0, 0.0, 150.0), 10.0, 'iron'))
    out.append(vessel([(150.0, 60.0), (175.0, 110.0), (185.0, 120.0)], 2.5, 153.0, 'brass', at=(-150.0, 0.0, 0.0)))
    out.append(cyl((150.0, 0.0, 148.0), (150.0, 0.0, 156.0), 75.0, n=nr(), paint='iron'))
    for k, r in enumerate((45.0, 38.0, 32.0, 26.0)):
        out.append(solid_turned([(156.0 + k * 22.0, r), (174.0 + k * 22.0, r), (178.0 + k * 22.0, r * 0.4),
                                 (178.5 + k * 22.0, 0.0)], 'brass', at=(150.0, 0.0, 0.0)))
    return [("kitchen scales", out)]


def bread_bin(v):
    """An enamel bread bin with a roll-top lid, a knob, and BREAD raised on the front."""
    L, D, H = 380.0, 260.0, 160.0
    out = [rbox(-L / 2, L / 2, -D / 2, D / 2, 0.0, H, 12.0, 'enamel')]
    top = [(D / 2 * math.cos(math.pi * k / 12), H + 90.0 * math.sin(math.pi * k / 12)) for k in range(13)]
    out.append(extrude(top, -L / 2, L / 2, axes='yzx', paint='enamel'))
    out.append(knob((0.0, -D / 2 + 4.0, H + 20.0), 10.0, out=v_norm((0.0, -1.0, 0.3)), paint='dark'))
    out += text_strokes("BREAD", 60.0, (0.0, -D / 2, 45.0), X, Z, (0.0, -1.0, 0.0), 3.0, 'dark')
    return [("bread bin", out)]


def canisters(v):
    """Three kitchen tins with lids: TEA, SUGAR and FLOUR raised on them - each tin its own piece."""
    out = []
    for x, word, r, h in ((-220.0, "TEA", 60.0, 150.0), (0.0, "SUGAR", 75.0, 180.0), (230.0, "FLOUR", 85.0, 210.0)):
        tin = [solid_turned([(0.0, r), (h, r)], 'enamel', at=(x, 0.0, 0.0))]
        tin.append(solid_turned([(h - 15.0, r + 3.0), (h + 6.0, r + 3.0), (h + 10.0, r * 0.9), (h + 12.0, 0.0)], 'enamel',
                                at=(x, 0.0, 0.0)))
        tin.append(solid_turned([(h + 10.0, 12.0), (h + 26.0, 14.0), (h + 28.0, 0.0)], 'dark', at=(x, 0.0, 0.0)))
        tin += text_round(word, min(36.0, 1.05 * r * 6.0 / (5.6 * len(word))), (x, 0.0), h * 0.45, r - 1.2, (0.0, -1.0, 0.0),
                          3.0, 'dark')
        out.append(("%s tin (separate)" % word.lower(), tin))
    return out


def oil_lamp(v):
    """A table oil lamp: turned base, the glass oil font, brass burner, glass chimney and a white globe shade."""
    out = [solid_turned([(0.0, 75.0), (20.0, 75.0), (30.0, 40.0), (130.0, 22.0), (150.0, 40.0)], 'brass')]
    out.append(solid_turned([(148.0, 40.0), (175.0, 75.0), (215.0, 72.0), (235.0, 30.0)], 'greenglass'))
    out.append(solid_turned([(232.0, 32.0), (265.0, 36.0), (275.0, 45.0), (282.0, 30.0)], 'brass'))
    out.append(sweep([(0.0, 0.0, 280.0), (0.0, 0.0, 300.0), (0.0, 0.0, 340.0), (0.0, 0.0, 480.0)], [28.0, 38.0, 22.0, 22.0],
                     n=nr(), bore=17.0, paint='glass', up0=X))
    out.append(vessel([(300.0, 50.0), (360.0, 105.0), (420.0, 100.0), (450.0, 70.0)], 4.0, 302.0, 'white'))
    return [("oil lamp", out)]


def candlestick(v):
    """A brass candlestick with its drip pan, and the candle."""
    out = [solid_turned([(0.0, 65.0), (12.0, 65.0), (20.0, 35.0), (30.0, 18.0), (60.0, 14.0), (75.0, 22.0), (85.0, 12.0),
                         (150.0, 14.0), (160.0, 26.0), (170.0, 18.0)], 'brass')]
    out.append(solid_turned([(160.0, 45.0), (168.0, 48.0)], 'brass'))
    out.append(solid_turned([(168.0, 11.0), (330.0, 11.0), (336.0, 8.0), (338.0, 0.0)], 'candle'))
    out.append(bar((0.0, 0.0, 336.0), (0.0, 0.0, 350.0), 1.5, 'dark'))
    return [("candlestick", out)]


def milk_bottles(v):
    """Three pint milk bottles with foil caps - each its own piece."""
    out = []
    for k, x in enumerate((-80.0, 0.0, 80.0)):
        at = (x, -40.0 * (k == 1), 0.0)
        b = [solid_turned([(0.0, 34.0), (3.0, 37.0), (130.0, 37.0), (165.0, 28.0), (195.0, 22.0), (200.0, 24.0),
                           (203.0, 20.0)], 'milk', at=at)]
        b.append(solid_turned([(198.0, 25.0), (206.0, 25.0), (207.0, 0.0)], 'foil', at=at))
        out.append(("milk bottle %d (separate)" % (k + 1), b))
    return out




# ---------------------------------------------------------------------------
# Litter bins
# ---------------------------------------------------------------------------
def bin_barrel(v):
    """A station litter bin: a slatted barrel with iron hoops, on three feet."""
    return litter_bin(v)


def bin_pole(v):
    """A litter bin on a post: a round bin with its hinged lid on a single post set in the ground (two bins back
    to back with the tick 'two of them')."""
    out = [turned((0.0, 0.0, 0.0), (0.0, 0.0, 1150.0), 38.0, 'plain', 'binbody')]
    out.append(slab(rrect(180.0, 180.0, 20.0), 0.0, 30.0, 'concrete'))
    n = 2 if v.get('bin_pair', False) else 1
    for k in range(n):
        s = 1 if k == 0 else -1
        c = (0.0, -s * 215.0, 0.0)
        out.append(vessel([(450.0, 170.0), (900.0, 185.0)], wt(4.0), 460.0, 'binbody', at=c))
        out.append(solid_turned([(898.0, 192.0), (915.0, 192.0), (935.0, 150.0), (940.0, 0.0)], 'binbody', at=c))
        out.append(box(-60.0, 60.0, min(-s * 40.0, -s * 40.0 - s * 20.0), max(-s * 40.0, -s * 40.0 - s * 20.0), 600.0, 820.0, 'binbody'))
        out.append(box(-50.0, 50.0, min(-s * 30.0, -s * 60.0), max(-s * 30.0, -s * 60.0), 840.0, 880.0, 'binbody'))
    return [("litter bin on a post", out)]


def bin_wall(v):
    """A wall-mounted half-round litter bin on its back plate (the wall at y = 0)."""
    poly = [(0.0, 0.0)] + [(220.0 * math.cos(math.pi * k / 16), -220.0 * math.sin(math.pi * k / 16)) for k in range(17)]
    out = [slab(poly, 600.0, 610.0 + wt(6.0), 'binbody')]
    t = wt(6.0)
    outer = [(220.0 * math.cos(math.pi * k / 16), -220.0 * math.sin(math.pi * k / 16)) for k in range(17)]
    inner = [(x * (220.0 - t) / 220.0, y * (220.0 - t) / 220.0) for x, y in reversed(outer)]
    out.append(slab(outer + inner, 600.0, 1100.0, 'binbody'))
    out.append(box(-230.0, 230.0, -2.0, 12.0, 520.0, 1200.0, 'binbody'))
    out.append(slab([(x * 1.04, y * 1.04 - 4.0) for x, y in poly], 1100.0, 1120.0, 'binbody'))
    return [("wall litter bin", out)]


def bin_victorian(v):
    """A cast iron Victorian litter bin: a fluted, tapering body on a plinth, the hole in its side, a domed lid
    and a finial."""
    out = [solid_turned([(0.0, 230.0), (60.0, 230.0), (80.0, 210.0), (90.0, 200.0)], 'iron')]
    out.append(vessel([(90.0, 200.0), (800.0, 240.0)], wt(8.0), 100.0, 'iron'))
    for k in range(20):
        a = 2 * math.pi * k / 20
        c_, s_ = math.cos(a), math.sin(a)
        out.append(sq((202.0 * c_, 202.0 * s_, 120.0), (241.0 * c_, 241.0 * s_, 760.0), 14.0, 8.0, 'iron'))
    out.append(solid_turned([(795.0, 255.0), (830.0, 255.0), (850.0, 230.0), (950.0, 160.0), (1000.0, 60.0), (1010.0, 0.0)], 'iron'))
    out.append(revolve(TURN_FINIAL(35.0), axis_from=(0.0, 0.0, 1000.0), axis=Z, n=nr(), paint='iron'))
    out.append(box(-120.0, 120.0, -262.0, -235.0, 600.0, 760.0, 'dark'))           # the opening (shown dark)
    out.append(box(-135.0, 135.0, -268.0, -240.0, 590.0, 600.0, 'iron'))
    out.append(box(-135.0, 135.0, -268.0, -240.0, 760.0, 775.0, 'iron'))
    return [("Victorian litter bin", out)]


def bin_wheelie(v):
    """A wheelie bin: the tapered body, hinged lid with its handle, the two wheels on their axle."""
    W, D, H = 580.0, 730.0, 1070.0
    body = [(-W / 2 + 30.0, -D / 2 + 40.0), (W / 2 - 30.0, -D / 2 + 40.0), (W / 2 - 30.0, D / 2 - 30.0), (-W / 2 + 30.0, D / 2 - 30.0)]
    sol = slab(body, 30.0, H - 40.0, 'binbody').mapped(lambda p: (p[0] * (0.85 + 0.15 * p[2] / H), p[1] * (0.85 + 0.15 * p[2] / H), p[2]))
    out = [sol]
    out.append(slab(rrect(W, D, 20.0), H - 45.0, H, 'plastic2'))
    out.append(box(-W / 2 + 40.0, W / 2 - 40.0, D / 2 - 20.0, D / 2 + 30.0, H - 100.0, H - 10.0, 'binbody'))   # hinge / handle
    out.append(cyl((-W / 2 + 20.0, D / 2 - 40.0, 100.0), (W / 2 - 20.0, D / 2 - 40.0, 100.0), 18.0, n=10, paint='rubber', up0=Z))
    for s in (-1, 1):
        out += _wheel((s * (W / 2 - 40.0), D / 2 - 40.0, 100.0), X, 100.0, 50.0)
    return [("wheelie bin", out)]


def bin_platform(v):
    """A modern square steel platform bin: rain hood with the posting slots, a door at the front."""
    W = 450.0
    out = [box(-W / 2, W / 2, -W / 2, W / 2, 0.0, 900.0, 'binbody')]
    out.append(box(-W / 2 - 20.0, W / 2 + 20.0, -W / 2 - 20.0, W / 2 + 20.0, 0.0, 60.0, 'binbody'))
    hood = [(-W / 2 - 25.0, 900.0), (W / 2 + 25.0, 900.0), (W / 2 + 25.0, 960.0), (0.0, 1040.0), (-W / 2 - 25.0, 960.0)]
    out.append(extrude(hood, -W / 2 - 25.0, W / 2 + 25.0, axes='xzy', paint='binbody'))
    for s in (-1, 1):
        out.append(box(-150.0, 150.0, s * (W / 2) - 3.0 * (s > 0), s * (W / 2) + 3.0 * (s < 0) + 1.0, 820.0, 880.0, 'dark'))
    out.append(box(-W / 2 + 40.0, W / 2 - 40.0, -W / 2 - 6.0, -W / 2 + 1.0, 100.0, 760.0, 'binbody'))
    out.append(box(W / 2 - 90.0, W / 2 - 60.0, -W / 2 - 16.0, -W / 2 - 5.0, 420.0, 480.0, 'steel'))
    return [("platform bin (modern)", out)]


def bin_recycling(v):
    """Recycling bins side by side, each with its own coloured lid and posting hole."""
    groups = []
    for k, col in enumerate(('plastic2', 'label1', 'label3', 'book3')):
        x = (k - 1.5) * 480.0
        b = [box(x - 220.0, x + 220.0, -260.0, 260.0, 0.0, 950.0, 'binbody')]
        b.append(box(x - 230.0, x + 230.0, -270.0, 270.0, 950.0, 1000.0, col))
        b.append(cyl((x, -150.0, 999.0), (x, -150.0, 1003.0), 70.0, n=nr(), paint='dark'))
        groups.append(("recycling bin %d (separate)" % (k + 1), b))
    return groups


def bin_concrete(v):
    """A round precast concrete litter bin (the 1960s-70s one) with its liner showing inside."""
    out = [vessel([(0.0, 300.0), (700.0, 300.0)], wt(60.0), 80.0, 'concrete')]
    out.append(vessel([(80.0, 228.0), (720.0, 236.0)], wt(4.0), 90.0, 'binbody'))
    for z in (150.0, 600.0):
        out.append(torus((0.0, 0.0, z), Z, 300.0, 8.0, n_big=48, n_small=6, paint='concrete'))
    return [("concrete litter bin", out)]


# ---------------------------------------------------------------------------
# Vending machines
# ---------------------------------------------------------------------------
def vending_machine(v):
    """The old platform chocolate machine (wall-mounted, the wall at the back): a tall cast iron cabinet, a
    blank maker's panel at the top, a glass window over each column of bars, a pull-out drawer and coin slot under
    each column, and the price plates."""
    W, D, H = 680.0, 230.0, 1550.0
    z0 = 400.0
    out = [box(-W / 2, W / 2, 0.0, D, z0, z0 + H, 'vending')]
    out.append(box(-W / 2 - 25.0, W / 2 + 25.0, -15.0, D + 10.0, z0 + H, z0 + H + 50.0, 'vending'))
    out.append(box(-W / 2 - 15.0, W / 2 + 15.0, -10.0, D, z0 - 30.0, z0, 'vending'))
    out.append(box(-W / 2 + 40.0, W / 2 - 40.0, -6.0, 1.0, z0 + H - 200.0, z0 + H - 50.0, 'cream2'))   # maker's panel
    cols = 4
    cw = (W - 80.0) / cols
    for k in range(cols):
        x = -W / 2 + 40.0 + (k + 0.5) * cw
        out.append(box(x - cw * 0.42, x + cw * 0.42, -6.0, 1.0, z0 + 420.0, z0 + H - 240.0, 'glass'))
        for j in range(8):
            out.append(box(x - cw * 0.34, x + cw * 0.34, -8.0, -5.0, z0 + 440.0 + j * 105.0, z0 + 520.0 + j * 105.0,
                           ('label1', 'label2', 'label3')[(j + k) % 3]))
        out.append(box(x - cw * 0.4, x + cw * 0.4, -40.0, 1.0, z0 + 230.0, z0 + 320.0, 'chrome'))       # drawer
        out.append(box(x - 35.0, x + 35.0, -70.0, -39.0, z0 + 255.0, z0 + 295.0, 'chrome'))             # its pull
        out.append(box(x - 12.0, x + 12.0, -6.0, 1.0, z0 + 350.0, z0 + 380.0, 'dark'))                   # coin slot
        out.append(box(x - cw * 0.3, x + cw * 0.3, -5.0, 1.0, z0 + 385.0, z0 + 410.0, 'brass'))         # price plate
    out.append(box(-W / 2 - 30.0, W / 2 + 30.0, D, D + 15.0, z0 - 30.0, z0 + H + 50.0, 'vending'))
    return [("chocolate machine (old)", out)]


def platform_ticket_machine(v):
    """A penny platform ticket machine: a small wall box with the coin slot, a lever and the ticket chute."""
    out = [rbox(-180.0, 180.0, 0.0, 200.0, 1000.0, 1500.0, 15.0, 'vending')]
    out.append(box(-150.0, 150.0, -6.0, 1.0, 1350.0, 1460.0, 'cream2'))
    out.append(box(-20.0, 20.0, -8.0, 1.0, 1300.0, 1320.0, 'dark'))
    out.append(cyl((100.0, 0.0, 1250.0), (100.0, -80.0, 1250.0), 14.0, n=10, paint='chrome', up0=Z))
    out.append(box(-80.0, 80.0, -50.0, 1.0, 1040.0, 1100.0, 'chrome'))
    out.append(box(-200.0, 200.0, 200.0, 215.0, 980.0, 1520.0, 'vending'))
    return [("platform ticket machine", out)]


def cigarette_machine(v):
    """A 1950s-60s wall cigarette machine: rows of pull knobs, a glass front showing the packets, coin slot and
    the tray."""
    W, D, H = 600.0, 200.0, 800.0
    z0 = 1000.0
    out = [box(-W / 2, W / 2, 0.0, D, z0, z0 + H, 'vending')]
    out.append(box(-W / 2 + 30.0, W / 2 - 30.0, -6.0, 1.0, z0 + 400.0, z0 + H - 40.0, 'glass'))
    for k in range(6):
        x = -W / 2 + 70.0 + k * (W - 140.0) / 5
        out.append(box(x - 32.0, x + 32.0, -9.0, -5.0, z0 + 430.0, z0 + 510.0, ('label1', 'label2', 'cream2')[k % 3]))
        out.append(cyl((x, 0.0, z0 + 300.0), (x, -60.0, z0 + 300.0), 14.0, n=10, paint='chrome', up0=Z))
        out.append(cyl((x, -55.0, z0 + 300.0), (x, -70.0, z0 + 300.0), 26.0, n=12, paint='chrome', up0=Z))
    out.append(box(-W / 2 + 30.0, W / 2 - 30.0, -60.0, 1.0, z0 + 60.0, z0 + 110.0, 'chrome'))
    out.append(box(150.0, 190.0, -6.0, 1.0, z0 + 200.0, z0 + 230.0, 'dark'))
    out.append(box(-W / 2 - 20.0, W / 2 + 20.0, D, D + 15.0, z0 - 20.0, z0 + H + 20.0, 'vending'))
    return [("cigarette machine", out)]


def _modern_cabinet(W, D, H, col):
    out = [box(-W / 2, W / 2, -D / 2, D / 2, 50.0, H, col)]
    out.append(box(-W / 2 + 20.0, W / 2 - 20.0, -D / 2 + 20.0, D / 2 - 20.0, 0.0, 51.0, 'dark'))
    return out


def snack_machine(v):
    """A modern snack machine: tall cabinet, a big glass front over rows of spiral shelves with packets, the
    keypad and card reader, and the pick-up flap at the bottom."""
    W, D, H = 900.0, 850.0, 1830.0
    out = _modern_cabinet(W, D, H, 'vending')
    yf = -D / 2
    out.append(box(-W / 2 + 40.0, W / 2 - 250.0, yf - 6.0, yf + 1.0, 400.0, H - 80.0, 'glass'))
    for j in range(6):
        z = 450.0 + j * 210.0
        out.append(box(-W / 2 + 50.0, W / 2 - 260.0, yf - 3.0, yf + 1.0, z, z + 6.0, 'chrome'))
        for i in range(5):
            x = -W / 2 + 90.0 + i * 110.0
            out.append(box(x - 40.0, x + 40.0, yf - 5.0, yf - 2.0, z + 20.0, z + 150.0, ('label1', 'label2', 'label3', 'book3')[(i + j) % 4]))
    out.append(box(W / 2 - 220.0, W / 2 - 40.0, yf - 6.0, yf + 1.0, 1100.0, 1300.0, 'screen'))
    for r in range(4):
        for c in range(3):
            out.append(box(W / 2 - 200.0 + c * 50.0, W / 2 - 165.0 + c * 50.0, yf - 10.0, yf + 1.0, 900.0 + r * 45.0, 935.0 + r * 45.0, 'chrome'))
    out.append(box(W / 2 - 200.0, W / 2 - 60.0, yf - 12.0, yf + 1.0, 760.0, 860.0, 'dark'))
    out.append(box(-W / 2 + 60.0, W / 2 - 280.0, yf - 8.0, yf + 1.0, 120.0, 300.0, 'dark'))
    return [("snack machine (modern)", out)]


def drinks_machine(v):
    """A modern drinks machine: solid front with a lit picture panel, a column of buttons, the coin and card
    slot and the can drop at the bottom."""
    W, D, H = 900.0, 800.0, 1830.0
    out = _modern_cabinet(W, D, H, 'label2')
    yf = -D / 2
    out.append(box(-W / 2 + 40.0, W / 2 - 220.0, yf - 6.0, yf + 1.0, 500.0, H - 100.0, 'label1'))
    for j in range(8):
        out.append(box(W / 2 - 180.0, W / 2 - 60.0, yf - 12.0, yf + 1.0, 1000.0 + j * 80.0, 1060.0 + j * 80.0, 'cream2'))
    out.append(box(W / 2 - 180.0, W / 2 - 60.0, yf - 8.0, yf + 1.0, 820.0, 940.0, 'dark'))
    out.append(box(-W / 2 + 100.0, W / 2 - 300.0, yf - 10.0, yf + 1.0, 150.0, 330.0, 'dark'))
    return [("drinks machine (modern)", out)]


def coffee_machine(v):
    """A coffee machine: the front panel with its picture area, a row of buttons and the cup bay."""
    W, D, H = 700.0, 700.0, 1830.0
    out = _modern_cabinet(W, D, H, 'dark')
    yf = -D / 2
    out.append(box(-W / 2 + 40.0, W / 2 - 40.0, yf - 6.0, yf + 1.0, 1000.0, H - 80.0, 'label1'))
    for j in range(4):
        for i in range(3):
            out.append(box(-200.0 + i * 140.0, -100.0 + i * 140.0, yf - 10.0, yf + 1.0, 700.0 + j * 70.0, 750.0 + j * 70.0, 'cream2'))
    out.append(box(-150.0, 150.0, yf - 2.0, yf + 120.0, 420.0, 640.0, 'dark'))
    out.append(box(-160.0, 160.0, yf - 4.0, yf + 1.0, 410.0, 420.0, 'chrome'))
    return [("coffee machine", out)]


def ticket_machine_modern(v):
    """A modern station ticket machine: the free-standing cabinet with its sloping screen, card reader, the coin
    slot and the ticket tray."""
    W, D, H = 650.0, 500.0, 1750.0
    out = [box(-W / 2, W / 2, -D / 2, D / 2, 0.0, H, 'label2')]
    slope = [(-D / 2, 1050.0), (-D / 2 - 120.0, 1100.0), (-D / 2 - 120.0, 1450.0), (-D / 2, 1550.0)]
    out.append(extrude(slope, -W / 2 + 20.0, W / 2 - 20.0, axes='yzx', paint='label2'))
    out.append(extrude([(y + 3.0, z + 3.0) for y, z in [(-D / 2 - 118.0, 1120.0), (-D / 2 - 118.0, 1420.0), (-D / 2 - 128.0, 1420.0),
                                                         (-D / 2 - 128.0, 1120.0)]], -W / 2 + 80.0, W / 2 - 80.0, axes='yzx', paint='screen'))
    out.append(box(150.0, 230.0, -D / 2 - 8.0, -D / 2 + 1.0, 920.0, 1000.0, 'dark'))
    out.append(box(-230.0, -150.0, -D / 2 - 8.0, -D / 2 + 1.0, 920.0, 1000.0, 'chrome'))
    out.append(box(-200.0, 200.0, -D / 2 - 60.0, -D / 2 + 1.0, 600.0, 700.0, 'dark'))
    out.append(box(-W / 2 + 40.0, W / 2 - 40.0, -D / 2 - 6.0, -D / 2 + 1.0, H - 150.0, H - 40.0, 'cream2'))
    return [("ticket machine (modern)", out)]


# ---------------------------------------------------------------------------
# Phones
# ---------------------------------------------------------------------------
def coil_cord(a, b, r=6.0, coil=14.0, turns=None, sag=60.0, paint='dark'):
    """A coiled telephone cord from a to b, sagging in the middle."""
    d = v_sub(b, a)
    L = v_len(d)
    t_ = v_norm(d)
    side = perp_up(t_, Z)
    up = v_cross(t_, side)
    turns = turns or max(6, int(L / (coil * 1.6)))
    pts = []
    n = turns * 8
    for k in range(n + 1):
        f = k / float(n)
        base = v_add(v_add(a, v_mul(d, f)), (0.0, 0.0, -sag * 4 * f * (1 - f)))
        ang = 2 * math.pi * turns * f
        w = coil * min(1.0, 4 * f, 4 * (1 - f))
        pts.append(v_add(base, v_add(v_mul(side, w * math.cos(ang)), v_mul(up, w * math.sin(ang)))))
    return curve_rod(pts, max(r, THICK[0]), paint)


def candlestick_phone(v):
    """A candlestick telephone: the round base, the upright stem with the mouthpiece, the earpiece hanging on its
    hook, and its cord in a loose loop back to the base."""
    out = [solid_turned([(0.0, 70.0), (25.0, 70.0), (40.0, 45.0), (50.0, 20.0)], 'bakelite')]
    out.append(bar((0.0, 0.0, 40.0), (0.0, 0.0, 300.0), 13.0, 'bakelite'))
    out.append(revolve([(0.0, 25.0), (20.0, 30.0), (40.0, 45.0), (60.0, 30.0)], axis_from=(0.0, -10.0, 300.0),
                       axis=v_norm((0.0, -0.6, 0.8)), n=nr(), paint='bakelite'))
    out.append(box(8.0, 50.0, -8.0, 8.0, 220.0, 236.0, 'bakelite'))
    out.append(revolve([(0.0, 14.0), (90.0, 18.0), (110.0, 34.0), (125.0, 34.0)], axis_from=(48.0, 0.0, 115.0), axis=Z,
                       n=12, paint='bakelite'))
    out.append(curve_rod(bez([(48.0, 0.0, 118.0), (90.0, 60.0, 20.0), (110.0, 120.0, 10.0), (60.0, 75.0, 10.0), (20.0, 50.0, 20.0)], 16),
                         max(5.0, THICK[0]), 'bakelite'))
    return [("candlestick telephone", out)]


def _handset(c, ang=0.0, paint='dark', L=220.0):
    """A telephone handset lying along x at c: the grip with the ear and mouth cups."""
    out = [sq(v_add(c, (-L / 2 + 30.0, 0.0, 0.0)), v_add(c, (L / 2 - 30.0, 0.0, 0.0)), 34.0, 28.0, paint)]
    for s in (-1, 1):
        out.append(revolve([(0.0, 26.0), (30.0, 36.0), (42.0, 34.0), (44.0, 0.0)], axis_from=v_add(c, (s * (L / 2 - 40.0), 0.0, 8.0)),
                           axis=(0.0, 0.0, -1.0), n=nr(), paint=paint))
    return rot_z(out, ang, about=c) if ang else out


def desk_phone_30s(v):
    """A 1930s desk telephone: the domed body with the dial on the front, the cradle with its handset, and the
    coiled cord."""
    out = [solid_turned([(0.0, 100.0), (60.0, 95.0), (110.0, 60.0), (120.0, 40.0)], 'bakelite', sx=1.1)]
    out.append(cyl((0.0, -60.0, 70.0), (0.0, -100.0, 95.0), 45.0, n=nr(), paint='bakelite'))
    out.append(cyl((0.0, -98.0, 94.0), (0.0, -104.0, 98.0), 40.0, n=nr(), paint='white'))
    ax = v_norm((0.0, -24.0, 16.0))
    e1 = X
    e2 = v_cross(ax, e1)
    fc = (0.0, -101.0, 96.0)
    for k in range(10):
        a = math.radians(60 + k * 27)
        p = v_add(fc, v_add(v_mul(e1, 28.0 * math.cos(a)), v_mul(e2, 28.0 * math.sin(a))))
        out.append(cyl(v_sub(p, v_mul(ax, 3.0)), v_add(p, v_mul(ax, 4.0)), 6.0, n=8, paint='bakelite'))
    for s in (-1, 1):
        out.append(box(s * 80.0 - 12.0, s * 80.0 + 12.0, -20.0, 20.0, 110.0, 160.0, 'bakelite'))
    out += _handset((0.0, 0.0, 180.0), paint='bakelite')
    out.append(coil_cord((90.0, 30.0, 180.0), (90.0, 60.0, 30.0), coil=12.0, sag=10.0, paint='bakelite'))
    return [("desk telephone (1930s)", out)]


def desk_phone_60s(v):
    """A 1960s rotary dial telephone: the wedge body with the dial on its sloping front, the handset across the
    top, the coiled cord."""
    body = [(-130.0, 0.0), (130.0, 0.0), (110.0, 90.0), (-60.0, 120.0), (-130.0, 100.0)]
    out = [extrude(body, -100.0, 100.0, axes='yzx', paint='label3').mapped(lambda p: (p[1] * 0.0 + p[0], p[1], p[2]))]
    nrm = v_norm((0.0, -0.3, 1.0))
    c = (0.0, -60.0, 112.0)
    out.append(cyl(c, v_add(c, v_mul(nrm, 8.0)), 55.0, n=nr(), paint='cream2', up0=Y))
    for k in range(10):
        a = math.radians(70 + k * 25)
        e1 = X
        e2 = v_cross(nrm, e1)
        p = v_add(v_add(c, v_mul(nrm, 8.0)), v_add(v_mul(e1, 40.0 * math.cos(a)), v_mul(e2, 40.0 * math.sin(a))))
        out.append(cyl(v_sub(p, v_mul(nrm, 3.0)), v_add(p, v_mul(nrm, 6.0)), 7.0, n=8, paint='dark'))
    for s in (-1, 1):
        out.append(box(s * 75.0 - 15.0, s * 75.0 + 15.0, 40.0, 90.0, 100.0, 145.0, 'label3'))
    out += _handset((0.0, 65.0, 160.0), paint='label3')
    out.append(coil_cord((-95.0, 65.0, 160.0), (-100.0, 40.0, 60.0), coil=12.0, sag=-20.0))
    return [("rotary dial telephone (1960s)", out)]


def wall_phone(v):
    """An old wall telephone: the wooden box with its bells on top, the crank, the hanging earpiece and the
    mouthpiece on its arm (the wall at the back)."""
    out = [box(-120.0, 120.0, 0.0, 120.0, 1200.0, 1600.0, 'wood')]
    out.append(box(-140.0, 140.0, 100.0, 130.0, 1180.0, 1620.0, 'wood'))
    for s in (-1, 1):
        out.append(solid_turned([(1600.0, 40.0), (1630.0, 50.0), (1660.0, 0.0)], 'brass', at=(s * 60.0, 50.0, 0.0)))
    out.append(curve_rod([(110.0, 60.0, 1450.0), (170.0, 60.0, 1450.0), (170.0, 20.0, 1390.0)], 8.0, 'dark'))
    out.append(cyl((170.0, 20.0, 1390.0), (170.0, -30.0, 1390.0), 12.0, n=10, paint='wood', up0=Z))
    out.append(sq((0.0, 10.0, 1450.0), (0.0, -110.0, 1450.0), 30.0, 30.0, 'dark'))
    out.append(revolve([(0.0, 25.0), (30.0, 35.0), (45.0, 45.0)], axis_from=(0.0, -105.0, 1450.0), axis=(0.0, -1.0, 0.0), n=nr(), paint='dark'))
    out.append(box(-150.0, -110.0, 20.0, 60.0, 1380.0, 1420.0, 'dark'))
    out.append(revolve([(0.0, 14.0), (90.0, 18.0), (110.0, 34.0), (125.0, 34.0)], axis_from=(-140.0, 40.0, 1258.0), axis=Z, n=12, paint='dark'))
    out.append(curve_rod(bez([(-140.0, 40.0, 1255.0), (-200.0, 40.0, 1200.0), (-180.0, 60.0, 1300.0), (-120.0, 60.0, 1300.0)], 14), 5.0, 'dark'))
    return [("wall telephone (old)", out)]


def pushbutton_phone(v):
    """A push-button telephone: the low body with its keypad, the handset in its rest and the coiled cord."""
    out = [rbox(-110.0, 110.0, -100.0, 100.0, 0.0, 60.0, 20.0, 'cream2')]
    out.append(extrude([(-100.0, 60.0), (40.0, 60.0), (40.0, 75.0), (-100.0, 90.0)], -100.0, 100.0, axes='yzx', paint='cream2'))
    for r in range(4):
        for c in range(3):
            out.append(box(-45.0 + c * 32.0, -25.0 + c * 32.0, -85.0 + r * 30.0, -65.0 + r * 30.0, 59.0, 64.0 + r * 4.5, 'dark'))
    out += _handset((0.0, 75.0, 100.0), paint='cream2')
    out.append(box(-80.0, 80.0, 55.0, 95.0, 70.0, 85.0, 'cream2'))
    out.append(coil_cord((-95.0, 75.0, 100.0), (-100.0, 50.0, 20.0), coil=10.0, sag=-20.0))
    return [("push-button telephone", out)]


def cordless_phone(v):
    """A modern cordless phone standing in its base."""
    out = [rbox(-70.0, 70.0, -60.0, 60.0, 0.0, 30.0, 25.0, 'dark')]
    hand = rbox(-25.0, 25.0, -12.0, 12.0, 0.0, 160.0, 10.0, 'screen')
    hand = hand.mapped(lambda p: (p[0], p[1] + p[2] * 0.25, p[2] + 20.0))
    out.append(hand)
    out.append(box(-20.0, 20.0, -14.0 + 25.0, -10.0 + 25.0, 120.0, 165.0, 'clearglass'))
    return [("cordless telephone", out)]


# ---------------------------------------------------------------------------
# Phone boxes - built at their real size, doors and glazing as solid panels so they print
# ---------------------------------------------------------------------------
PHONE_GLASS = [("Glass in (all one piece)", 'in'), ("Glass as a separate piece (print it clear)", 'separate'),
               ("No glass - open windows (glaze it yourself)", 'open')]


def _kiosk_glazing(out, x0, x1, z0, z1, y, rows, cols, bar_w, paint, frame_p, glass=None, deep=0.0):
    """A glazed panel on the face y (front = -y): glass set back, the glazing bars standing proud. glass: None puts
    the glass in out, a list gets it on its own, False leaves it out. deep: bars run that far in (hollow kiosk)."""
    g = box(x0, x1, y - 1.0, y + 8.0, z0, z1, 'clearglass')
    if glass is None:
        out.append(g)
    elif glass is not False:
        glass.append(g)
    yb = y + 2.0 + deep
    for i in range(cols + 1):
        x = x0 + (x1 - x0) * i / cols
        out.append(box(x - bar_w / 2, x + bar_w / 2, y - 6.0, yb, z0, z1, frame_p))
    for j in range(rows + 1):
        z = z0 + (z1 - z0) * j / rows
        out.append(box(x0, x1, y - 6.0, yb, z - bar_w / 2, z + bar_w / 2, frame_p))


def _kiosk_wall(out, W, z0, z1, holes, t, paint):
    """One wall of a hollow kiosk (front, y = -W/2, t thick) with window holes [(x0, x1, za, zb)] sharing x0, x1."""
    y0, y1 = -W / 2, -W / 2 + t
    hx0, hx1 = holes[0][0], holes[0][1]
    out.append(box(-W / 2, hx0, y0, y1, z0, z1, paint))
    out.append(box(hx1, W / 2, y0, y1, z0, z1, paint))
    z = z0
    for _a, _b, za, zb in sorted(holes, key=lambda h: h[2]):
        if za > z:
            out.append(box(hx0, hx1, y0, y1, z, za, paint))
        z = zb
    if z1 > z:
        out.append(box(hx0, hx1, y0, y1, z, z1, paint))


# The crowns' outlines (1 wide, up to 1 high) and their convex pieces.
CROWNS = {'tudor': [([(-0.3011, 0.0), (-0.3011, 0.17), (-0.3841, 0.17), (-0.3712, 0.2997), (-0.3323, 0.4072), (-0.3011, 0.4505), (-0.3011, 0.612), (-0.3913, 0.5197), (-0.4313, 0.4552), (-0.4593, 0.3907), (-0.4894, 0.2561), (-0.5124, 0.2424), (-0.53, 0.2), (-0.5254, 0.177), (-0.5, 0.1493), (-0.5, 0.0)], [[14, 15, 0, 1, 2], [14, 2, 3], [14, 3, 4, 6, 7, 8, 9, 10], [4, 5, 6], [10, 11, 12, 13, 14]]), ([(-0.1037, 0.0), (-0.1037, 0.17), (-0.18, 0.17), (-0.18, 0.296), (-0.1252, 0.5701), (-0.1037, 0.5779), (-0.1037, 0.7008), (-0.1927, 0.6761), (-0.3011, 0.612), (-0.3011, 0.4505), (-0.2714, 0.4916), (-0.2128, 0.5397), (-0.2592, 0.3078), (-0.26, 0.17), (-0.3011, 0.17), (-0.3011, 0.0)], [[14, 15, 0, 1, 2, 13], [4, 5, 6, 7, 8, 11], [8, 9, 10], [8, 10, 11], [11, 12, 13, 3, 4], [13, 2, 3]]), ([(0.1037, 0.0), (0.1037, 0.17), (0.045, 0.17), (0.045, 0.5993), (0.1037, 0.5779), (0.1037, 0.7008), (0.0737, 0.7091), (0.08, 0.74), (0.0739, 0.7706), (0.035, 0.811), (0.035, 0.885), (0.08, 0.885), (0.08, 0.955), (0.035, 0.955), (0.035, 1.0), (-0.035, 1.0), (-0.035, 0.955), (-0.08, 0.955), (-0.08, 0.885), (-0.035, 0.885), (-0.035, 0.811), (-0.0739, 0.7706), (-0.08, 0.74), (-0.0737, 0.7091), (-0.1037, 0.7008), (-0.1037, 0.5779), (-0.045, 0.5993), (-0.045, 0.17), (-0.1037, 0.17), (-0.1037, 0.0)], [[28, 29, 0, 1, 2, 27], [3, 4, 5, 6], [3, 6, 7, 8, 9], [10, 11, 12, 13], [13, 14, 15, 16, 19, 20], [16, 17, 18, 19], [20, 21, 22, 23], [23, 24, 25, 26], [27, 2, 3, 9], [27, 9, 10, 13, 26], [13, 20, 23, 26]]), ([(0.3011, 0.0), (0.3011, 0.17), (0.26, 0.17), (0.2598, 0.3039), (0.2128, 0.5397), (0.2714, 0.4916), (0.3011, 0.4505), (0.3011, 0.6123), (0.1927, 0.6761), (0.1037, 0.7008), (0.1037, 0.5779), (0.1252, 0.5701), (0.18, 0.296), (0.18, 0.17), (0.1037, 0.17), (0.1037, 0.0)], [[14, 15, 0, 1, 2, 13], [2, 3, 4, 12, 13], [5, 6, 7, 8], [5, 8, 9, 4], [9, 10, 11], [9, 11, 12, 4]]), ([(0.5, 0.0), (0.5, 0.1493), (0.5254, 0.177), (0.53, 0.2), (0.5124, 0.2424), (0.4894, 0.2561), (0.4593, 0.3907), (0.4278, 0.4619), (0.3533, 0.5651), (0.3011, 0.6123), (0.3011, 0.4505), (0.3323, 0.4072), (0.3712, 0.2997), (0.3841, 0.17), (0.3011, 0.17), (0.3011, 0.0)], [[14, 15, 0, 1, 13], [1, 2, 3, 4, 5], [1, 5, 6, 7, 8, 9, 11, 12], [9, 10, 11], [1, 12, 13]])], 'edward': [([(0.3031, 0.6658), (0.3031, 0.5644), (0.3352, 0.558), (0.3406, 0.5169), (0.3031, 0.5419), (0.3031, 0.3958), (0.3343, 0.3593), (0.3559, 0.3182), (0.3772, 0.2427), (0.3839, 0.17), (0.3031, 0.17), (0.3031, 0.0), (0.5, 0.0), (0.5, 0.1493), (0.5254, 0.177), (0.53, 0.2), (0.5124, 0.2424), (0.4865, 0.2567), (0.4654, 0.338), (0.4235, 0.6246), (0.3944, 0.6479)], [[19, 20, 0, 1, 2], [19, 2, 3, 8], [3, 4, 5, 6], [3, 6, 7], [3, 7, 8], [9, 10, 11, 12, 13], [9, 13, 14, 15, 16, 17], [9, 17, 18], [9, 18, 19, 8]]), ([(0.1048, 0.6534), (0.1048, 0.4975), (0.1269, 0.4895), (0.18, 0.2946), (0.18, 0.17), (0.1048, 0.17), (0.1048, 0.0), (0.3031, 0.0), (0.3031, 0.17), (0.26, 0.17), (0.2594, 0.3071), (0.2151, 0.47), (0.2748, 0.4288), (0.3031, 0.3958), (0.3031, 0.5419), (0.2546, 0.5741), (0.3031, 0.5644), (0.3031, 0.6658), (0.1798, 0.69)], [[17, 18, 0, 1, 2, 15], [4, 5, 6, 7], [7, 8, 9], [9, 10, 11, 2, 3], [12, 13, 14, 15], [15, 16, 17], [3, 4, 7, 9], [11, 12, 15], [11, 15, 2]]), ([(-0.1048, 0.6534), (-0.1048, 0.4975), (-0.0575, 0.5147), (-0.045, 0.5078), (-0.045, 0.17), (-0.1048, 0.17), (-0.1048, 0.0), (0.1048, 0.0), (0.1048, 0.17), (0.045, 0.17), (0.045, 0.5078), (0.0575, 0.5147), (0.1048, 0.4975), (0.1048, 0.6534), (0.0759, 0.6394), (0.0739, 0.6906), (0.035, 0.731), (0.035, 0.805), (0.08, 0.805), (0.08, 0.875), (0.035, 0.875), (0.035, 0.92), (-0.035, 0.92), (-0.035, 0.875), (-0.08, 0.875), (-0.08, 0.805), (-0.035, 0.805), (-0.035, 0.731), (-0.0739, 0.6906), (-0.0759, 0.6394)], [[29, 0, 1, 2], [29, 2, 3, 27, 28], [4, 5, 6, 7, 8, 9], [11, 12, 13, 14], [11, 14, 15, 16, 10], [17, 18, 19, 20, 23, 24, 25, 26], [20, 21, 22, 23], [27, 3, 4, 16, 17], [4, 9, 10, 16], [17, 26, 27]]), ([(-0.3025, 0.6659), (-0.3025, 0.5645), (-0.2546, 0.5741), (-0.3025, 0.5422), (-0.3025, 0.3964), (-0.2748, 0.4288), (-0.2151, 0.47), (-0.26, 0.3), (-0.26, 0.17), (-0.3025, 0.17), (-0.3025, 0.0), (-0.1048, 0.0), (-0.1048, 0.17), (-0.18, 0.17), (-0.18, 0.2946), (-0.1269, 0.4895), (-0.1048, 0.4975), (-0.1048, 0.6534), (-0.1798, 0.69)], [[17, 18, 0, 1, 2], [17, 2, 3, 4, 5], [17, 5, 6], [17, 6, 7, 8, 14, 15], [8, 9, 10, 11, 12, 13], [15, 16, 17], [8, 13, 14]]), ([(-0.5, 0.1493), (-0.5, 0.0), (-0.3025, 0.0), (-0.3025, 0.17), (-0.3839, 0.17), (-0.3717, 0.2722), (-0.3343, 0.3593), (-0.3025, 0.3964), (-0.3025, 0.5422), (-0.3406, 0.5169), (-0.3352, 0.558), (-0.3025, 0.5645), (-0.3025, 0.6659), (-0.3944, 0.6479), (-0.4235, 0.6246), (-0.4654, 0.338), (-0.4865, 0.2567), (-0.5124, 0.2424), (-0.53, 0.2), (-0.5254, 0.177)], [[18, 19, 0, 16, 17], [0, 1, 2, 3, 4], [0, 4, 5], [0, 5, 6, 8, 9, 16], [6, 7, 8], [10, 11, 12, 13, 14], [10, 14, 15], [10, 15, 16, 9]])]}


def _crown(c, nrm, size, paint, kind='tudor'):
    """A royal crown in low relief on a face (c is the middle of its foot): the band, arches, orb and cross -
    Tudor, or St Edward's with its arches dipping to the middle. size: how wide it is."""
    nrm = v_norm(nrm)
    up = Z
    side = v_cross(up, nrm)
    out = []
    depth = max(2.0, 0.05 * size)
    for poly, parts in CROWNS.get(kind, CROWNS['tudor']):
        bot = [v_add(c, v_add(v_add(v_mul(side, x * size), v_mul(up, y * size)), v_mul(nrm, -1.0))) for x, y in poly]
        top = [v_add(p, v_mul(nrm, depth + 1.0)) for p in bot]
        sol = Solid(paint)
        for ix in parts:
            sol.add([top[i] for i in ix])
            sol.add([bot[i] for i in reversed(ix)])
        n = len(poly)
        for i in range(n):
            j = (i + 1) % n
            sol.add([bot[i], bot[j], top[j], top[i]])
        out.append(sol.fix())
    return out


def phone_box(v, kind='k6'):
    """A red telephone kiosk. K2 (1926, big, small panes in a pattern), K6 (1935: domed roof, crowns pierced in
    the top panels - Tudor crown, or the St Edward's crown from 1953 - TELEPHONE signs on all four sides, 8 x 3
    small panes) and K8 (1968: big single windows)."""
    W = {'k2': 1370.0, 'k6': 910.0, 'k8': 1000.0}[kind]
    H = {'k2': 2750.0, 'k6': 2500.0, 'k8': 2430.0}[kind]
    red, frame = 'redpaint', 'redpaint'
    gl = v.get('phone_glass', 'in')
    hollow = gl != 'in'
    tw = 40.0                                                                          # wall thickness, hollow
    glass_out = []
    out = [box(-W / 2 - 40.0, W / 2 + 40.0, -W / 2 - 40.0, W / 2 + 40.0, 0.0, 120.0, 'concrete')]     # the base
    sign_z = H - 420.0
    if not hollow:
        out.append(box(-W / 2, W / 2, -W / 2, W / 2, 120.0, H - 420.0, red))
    else:
        # hollow, so you can see in (and glaze it yourself): floor, and the payphone on the back wall
        out.append(box(-W / 2, W / 2, -W / 2, W / 2, 120.0, 160.0, red))
        yb = W / 2 - tw                                                                # inside of the back wall
        out.append(box(-W / 2 + tw, W / 2 - tw, yb - 20.0, yb + 1.0, 1100.0, 1700.0, 'wood'))   # board across the back
        out.append(box(-180.0, 180.0, yb - 130.0, yb - 19.0, 1150.0, 1650.0, 'dark'))
        out.append(box(-150.0, 150.0, yb - 136.0, yb - 129.0, 1250.0, 1450.0, 'chrome'))
    if kind == 'k8':
        holes = [(-W / 2 + 90.0, W / 2 - 90.0, 1000.0, sign_z - 60.0), (-W / 2 + 90.0, W / 2 - 90.0, 250.0, 950.0)]
    elif kind == 'k2':
        holes = [(-W / 2 + 120.0, W / 2 - 120.0, 450.0, sign_z - 80.0)]
    else:
        holes = [(-W / 2 + 110.0, W / 2 - 110.0, 450.0, sign_z - 70.0)]
    out.append(box(-W / 2 - 15.0, W / 2 + 15.0, -W / 2 - 15.0, W / 2 + 15.0, sign_z, sign_z + 200.0, red))
    crown_kind = v.get('crown', 'edward')
    for k in range(4):
        a = math.pi / 2 * k
        c_, s_ = math.cos(a), math.sin(a)

        def rot(sol, c_=c_, s_=s_):
            return sol.mapped(lambda p: (p[0] * c_ - p[1] * s_, p[0] * s_ + p[1] * c_, p[2]))
        face = []
        gface = []
        y = -W / 2
        ga = dict(glass=(gface if gl == 'separate' else False) if hollow else None, deep=12.0 if hollow else 0.0)
        if hollow:
            _kiosk_wall(face, W, 160.0, sign_z, holes, tw, red)
        if kind == 'k8':
            _kiosk_glazing(face, -W / 2 + 90.0, W / 2 - 90.0, 1000.0, sign_z - 60.0, y, 1, 1, 40.0, red, frame, **ga)
            _kiosk_glazing(face, -W / 2 + 90.0, W / 2 - 90.0, 250.0, 950.0, y, 1, 1, 40.0, red, frame, **ga)
            face.append(box(-W / 2 + 60.0, W / 2 - 60.0, y - 6.0, y + 1.0, 950.0, 1000.0, red))     # the rail between
        elif kind == 'k2':
            _kiosk_glazing(face, -W / 2 + 120.0, W / 2 - 120.0, 450.0, sign_z - 80.0, y, 6, 6, 28.0, red, frame, **ga)
        else:
            _kiosk_glazing(face, -W / 2 + 110.0, W / 2 - 110.0, 450.0, sign_z - 70.0, y, 8, 3, 26.0, red, frame, **ga)
            face.append(box(-W / 2 + 110.0, W / 2 - 110.0, y - 6.0, y + 1.0, 200.0, 440.0, red))      # the bottom panel
        face.append(box(-W / 2 + 60.0, W / 2 - 60.0, y - 18.0, y - 14.0, sign_z + 40.0, sign_z + 160.0, 'white'))   # sign window
        face += text_strokes("TELEPHONE", 70.0, (0.0, y - 18.0, sign_z + 65.0), X, Z, (0.0, -1.0, 0.0), 3.0, 'dark')
        for s in (-1, 1):
            face.append(box(s * (W / 2) - 50.0 * (s > 0), s * (W / 2) + 50.0 * (s < 0), y - 25.0, y + 30.0, 120.0, H - 400.0, red))
        if kind in ('k6', 'k2'):
            face += _crown((0.0, y - 14.0, sign_z + 206.0), (0.0, -1.0, 0.0), 100.0, red, crown_kind)
        if k == 0:
            hx = W / 2 - 75.0 if kind == 'k8' else W / 2 - 140.0                      # K8: on the door frame
            face.append(box(hx - 20.0, hx + 20.0, y - 40.0, y + 2.0, 1050.0, 1250.0, 'chrome'))    # door handle
        out += [rot(so) for so in face]
        glass_out += [rot(so) for so in gface]
    # the roof: a dome rising from the four pediments (K2 and K6), flat for the K8
    if kind == 'k8':
        out.append(box(-W / 2 - 30.0, W / 2 + 30.0, -W / 2 - 30.0, W / 2 + 30.0, sign_z + 200.0, H, red))
    else:
        for k in range(4):
            a = math.pi / 2 * k
            ped = [(-W / 2 - 15.0, sign_z + 200.0), (W / 2 + 15.0, sign_z + 200.0), (W / 2 + 15.0, H - 220.0)] + \
                  [((W / 2 + 15.0) * math.cos(math.pi * i / 10), H - 220.0 + 120.0 * math.sin(math.pi * i / 10)) for i in range(1, 10)] + \
                  [(-W / 2 - 15.0, H - 220.0)]
            sol = extrude(ped, -W / 2 - 15.0, -W / 2 + 40.0, axes='xzy', paint=red)
            out.append(sol.mapped(lambda p, a=a: (p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2])))
        dome = [(sign_z + 200.0, W / 2 - 10.0), (H - 220.0, W / 2 - 10.0)]
        for i in range(1, 9):
            ang = (math.pi / 2) * i / 8
            dome.append((H - 220.0 + 220.0 * math.sin(ang), (W / 2 - 10.0) * math.cos(ang) if i < 8 else 0.0))
        out.append(solid_turned(dome, red, n=max(24, nr())))
    nm = {'k2': "K2 telephone kiosk", 'k6': "K6 telephone kiosk", 'k8': "K8 telephone kiosk"}[kind]
    res = [(nm, out)]
    if glass_out:
        res.append(("kiosk glass (separate)", glass_out))
    return res


def phone_booth_modern(v):
    """A modern glass phone booth on its post: the hood, glass sides and the payphone inside."""
    out = [slab(rrect(1000.0, 1000.0, 40.0), 0.0, 40.0, 'concrete')]
    for x in (-470.0, 470.0):
        out.append(box(x - 30.0, x + 30.0, 440.0, 500.0, 40.0, 2400.0, 'steel'))
    out.append(box(-500.0, 500.0, -500.0, 500.0, 2300.0, 2400.0, 'steel'))
    out.append(box(-470.0, 470.0, 470.0, 500.0, 40.0, 2300.0, 'steel'))
    gl = v.get('phone_glass', 'in')
    glass = []
    for s in (-1, 1):
        g = box(s * 485.0 - 15.0, s * 485.0 + 15.0, -500.0, 500.0, 300.0, 2300.0, 'clearglass')
        (out if gl == 'in' else glass).append(g)
        out.append(box(s * 485.0 - 20.0, s * 485.0 + 20.0, -500.0, -460.0, 40.0, 2300.0, 'steel'))
        if gl != 'in':                                                                 # a rail under the glass to hold it
            out.append(box(s * 485.0 - 20.0, s * 485.0 + 20.0, -500.0, 470.0, 260.0, 300.0, 'steel'))
    out.append(box(-200.0, 200.0, 380.0, 470.0, 1100.0, 1700.0, 'dark'))
    out.append(box(-150.0, 150.0, 375.0, 382.0, 1450.0, 1600.0, 'screen'))
    out += moved(_handset((0.0, 0.0, 0.0), paint='dark', L=200.0), (-120.0, 350.0, 1350.0))
    res = [("phone booth (modern)", out)]
    if gl == 'separate':
        res.append(("booth glass (separate)", glass))
    return res


def phone_hood(v):
    """A phone hood on a stand (or the wall hood inside a station): the open hood round the payphone."""
    out = [turned((0.0, 250.0, 0.0), (0.0, 250.0, 1100.0), 45.0, 'plain', 'steel')]
    out.append(slab(rrect(300.0, 300.0, 20.0, cx=0.0, cy=250.0), 0.0, 25.0, 'steel'))
    shell = [(-330.0, 0.0), (330.0, 0.0)] + [(330.0 * math.cos(math.pi * i / 12), -300.0 * math.sin(math.pi * i / 12) * 0.0 + 0.0) for i in range(0)]
    out.append(box(-330.0, 330.0, 190.0, 300.0, 1050.0, 1900.0, 'label2'))
    for s in (-1, 1):
        out.append(box(s * 330.0 - 15.0, s * 330.0 + 15.0, -120.0, 300.0, 1050.0, 1900.0, 'label2'))
    out.append(box(-345.0, 345.0, -140.0, 300.0, 1900.0, 1950.0, 'label2'))
    out.append(box(-180.0, 180.0, 120.0, 190.0, 1300.0, 1700.0, 'dark'))
    out += moved(_handset((0.0, 0.0, 0.0), L=200.0), (-120.0, 100.0, 1450.0))
    return [("phone hood", out)]


# ---------------------------------------------------------------------------
# Post boxes - red, with the slot and its hood, the door with the collection plate, and the royal cypher
# ---------------------------------------------------------------------------
CYPHERS = [("Victoria (VR)", 'VR'), ("Edward VII (EVIIR)", 'EVIIR'), ("George V (GR)", 'GR'),
           ("George VI (GVIR)", 'GVIR'), ("Elizabeth II (EIIR)", 'EIIR'), ("Scotland (crown only)", ''),
           ("Charles III (CIIIR)", 'CIIIR')]


def _postbox_face(out, y, w, z_slot, z_door0, z_door1, cypher, paint, crown=True):
    """On the front face at y (front = -y): the slot under its hood, the door with the collection plate, and the
    crown and cypher."""
    out.append(box(-w * 0.32, w * 0.32, y - 30.0, y + 25.0, z_slot + 40.0, z_slot + 62.0, paint))         # the hood
    out.append(box(-w * 0.28, w * 0.28, y - 3.0, y + 25.0, z_slot, z_slot + 38.0, 'dark'))                # the slot
    out.append(box(-w * 0.34, w * 0.34, y - 8.0, y + 25.0, z_door0, z_door1, paint))                      # the door
    out.append(box(-w * 0.2, w * 0.2, y - 12.0, y - 7.0, z_door1 - 170.0, z_door1 - 60.0, 'white'))       # collection plate
    out.append(box(w * 0.24, w * 0.3, y - 14.0, y - 7.0, (z_door0 + z_door1) / 2 - 20.0, (z_door0 + z_door1) / 2 + 20.0, 'brass'))
    zc = z_door0 + 60.0
    if cypher:
        out += text_strokes(cypher, 55.0, (0.0, y - 8.0, zc), X, Z, (0.0, -1.0, 0.0), 3.0, paint)
    if crown:
        out += _crown((0.0, y - 8.0, zc + 75.0), (0.0, -1.0, 0.0), 70.0, paint, 'tudor' if cypher not in ('EIIR', '') else 'edward')


def pillar_box(v, kind='round'):
    """A pillar box: round (the usual kind), Penfold (Victorian hexagonal with its acanthus bud on top), Type C
    (double, two slots), Type K (1980s, plainer) or the blue airmail box - with the cypher picked."""
    paint = 'label2' if kind == 'airmail' else 'redpaint'
    cy = v.get('cypher', 'EIIR')
    out = []
    if kind == 'penfold':
        R = 330.0
        n = 6
        out.append(slab([(R * math.cos(2 * math.pi * k / n), R * math.sin(2 * math.pi * k / n)) for k in range(n)], 0.0, 120.0, paint))
        out.append(slab([(R * 0.88 * math.cos(2 * math.pi * k / n), R * 0.88 * math.sin(2 * math.pi * k / n)) for k in range(n)], 120.0, 1300.0, paint))
        out.append(slab([(R * 1.05 * math.cos(2 * math.pi * k / n), R * 1.05 * math.sin(2 * math.pi * k / n)) for k in range(n)], 1300.0, 1380.0, paint))
        out.append(solid_turned([(1380.0, 250.0), (1460.0, 200.0), (1520.0, 120.0), (1560.0, 60.0), (1640.0, 40.0), (1700.0, 0.0)], paint))
        _postbox_face(out, -R * 0.88 * math.cos(math.pi / 6), 400.0, 1150.0, 300.0, 1100.0, 'VR', paint)
        return [("Penfold pillar box", out)]
    R = {'round': 280.0, 'typec': 360.0, 'typek': 270.0, 'airmail': 280.0}[kind]
    if kind == 'typec':
        sx = 1.45
    else:
        sx = 1.0
    out.append(solid_turned([(0.0, R + 30.0), (120.0, R + 30.0), (150.0, R), (1350.0, R), (1380.0, R + 30.0), (1420.0, R + 30.0)], paint, sx=sx))
    if kind == 'typek':
        out.append(solid_turned([(1418.0, R + 20.0), (1520.0, R * 0.9), (1560.0, 0.0)], paint))
    else:
        cap = [(1418.0, R + 40.0)]
        for i in range(1, 9):
            a = (math.pi / 2) * i / 8
            cap.append((1418.0 + 150.0 * math.sin(a), (R + 30.0) * math.cos(a) if i < 8 else 0.0))
        out.append(solid_turned(cap, paint, sx=sx))
        out.append(solid_turned([(1300.0, R + 6.0), (1330.0, R + 6.0)], paint, sx=sx))
    y = -R * math.cos(math.pi / max(16, nr()))
    if kind == 'typec':
        for x in (-R * 0.55, R * 0.55):
            part = []
            _postbox_face(part, y, 360.0, 1150.0, 350.0, 1080.0, '' if x < 0 else cy, paint, crown=(x > 0))
            out += moved(part, (x, 0.0, 0.0))
    else:
        _postbox_face(out, y, 2 * R, 1150.0, 350.0, 1080.0, cy, paint, crown=(kind != 'typek' or True))
    nm = {'round': "pillar box", 'typec': "pillar box (Type C, double)", 'typek': "pillar box (Type K)",
          'airmail': "airmail pillar box"}[kind]
    return [(nm, out)]


def lamp_box(v):
    """A lamp box on its post: the small box with the slot and door, its little roof, on a post set in the
    ground."""
    out = [turned((0.0, 60.0, 0.0), (0.0, 60.0, 1150.0), 45.0, 'plain', 'redpaint')]
    out.append(box(-180.0, 180.0, -120.0, 120.0, 1000.0, 1450.0, 'redpaint'))
    out.append(extrude([(-200.0, 1450.0), (200.0, 1450.0), (200.0, 1470.0), (0.0, 1520.0), (-200.0, 1470.0)], -140.0, 140.0,
                       axes='xzy', paint='redpaint'))
    _postbox_face(out, -120.0, 300.0, 1320.0, 1030.0, 1300.0, v.get('cypher', 'EIIR'), 'redpaint', crown=False)
    return [("lamp box (on a post)", out)]


def wall_box(v):
    """A wall box: set in the wall (the wall face at y = 0), its frame standing proud, the slot and the door
    with the plate and cypher - or a Ludlow box, with the enamel plate above the slot."""
    ludlow = v.get('ludlow', False)
    W, H = (450.0, 650.0) if not ludlow else (420.0, 600.0)
    out = [box(-W / 2 - 40.0, W / 2 + 40.0, -40.0, 0.0, 800.0, 800.0 + H + 80.0, 'redpaint')]
    if ludlow:
        out.append(box(-W / 2, W / 2, -46.0, -39.0, 800.0 + H - 30.0, 800.0 + H + 40.0, 'white'))
    _postbox_face(out, -40.0, W, 800.0 + H - 150.0, 840.0, 800.0 + H - 180.0, v.get('cypher', 'EIIR'), 'redpaint', crown=not ludlow)
    return [("Ludlow wall box" if ludlow else "wall box", out)]


# ---------------------------------------------------------------------------
# Clocks
# ---------------------------------------------------------------------------
def _hood(cx, zb, W, D, Hh, arch, v, style='swan'):
    """A longcase hood: the case with its break-arch dial (moon in the arch), pillars either side and a swan-neck
    or flat top with finials."""
    out = [box(cx - W / 2, cx + W / 2, -D / 2, D / 2, zb, zb + Hh)]
    ar = [(cx - W / 2, zb + Hh)] + [(cx + (W / 2) * math.cos(math.pi * k / 12), zb + Hh + arch * math.sin(math.pi * k / 12))
                                     for k in range(12, -1, -1)]
    out.append(extrude(ar[1:], -D / 2, D / 2, axes='xzy', paint='wood'))
    dw = W - 90.0
    zd = zb + 40.0
    dial_pts = [(cx - dw / 2, zd), (cx + dw / 2, zd), (cx + dw / 2, zd + dw)] + \
               [(cx + dw / 2 * math.cos(math.pi * k / 12), zd + dw + dw * 0.45 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + \
               [(cx - dw / 2, zd + dw)]
    out.append(extrude(dial_pts, -D / 2 - 6.0, -D / 2 + 1.0, axes='xzy', paint='dial'))
    vv = dict(v)
    vv['clock_numbers'] = 'roman'
    out += dial((cx, -D / 2 - 6.0, zd + dw / 2), (0.0, -1.0, 0.0), dw * 0.42, vv, rim_paint='brass', depth=3.0)
    for sx in (-1, 1):                                    # spandrels in the corners, winding holes
        out.append(box_c((cx + sx * dw * 0.42, -D / 2 - 7.0, zd + dw * 0.08), 30.0, 3.0, 30.0, 'brass'))
        out.append(cyl((cx + sx * dw * 0.15, -D / 2 - 6.0, zd + dw * 0.38), (cx + sx * dw * 0.15, -D / 2 - 9.0, zd + dw * 0.38), 9.0,
                       n=10, paint='dark'))
    out.append(cyl((cx, -D / 2 - 6.0, zd + dw + dw * 0.18), (cx, -D / 2 - 9.0, zd + dw + dw * 0.18), dw * 0.2, n=24, paint='label2'))  # moon
    for sx in (-1, 1):
        out.append(turned((cx + sx * (W / 2 - 18.0), -D / 2 - 10.0, zb + 5.0), (cx + sx * (W / 2 - 18.0), -D / 2 - 10.0, zb + Hh - 5.0),
                          16.0, 'spindle'))
    out.append(box(cx - W / 2 - 20.0, cx + W / 2 + 20.0, -D / 2 - 20.0, D / 2, zb + Hh + arch - 10.0, zb + Hh + arch + 20.0))
    ztop = zb + Hh + arch + 20.0
    if style == 'swan':
        for sx in (-1, 1):
            pts = bez([(cx + sx * W / 2, -D / 2 - 5.0, ztop), (cx + sx * W * 0.3, -D / 2 - 5.0, ztop + 160.0),
                       (cx + sx * W * 0.12, -D / 2 - 5.0, ztop + 60.0)], 10)
            out.append(curve_rod(pts, 22.0, 'wood'))
            out.append(cyl((cx + sx * W * 0.12, -D / 2 - 30.0, ztop + 62.0), (cx + sx * W * 0.12, -D / 2 + 20.0, ztop + 62.0), 28.0,
                           n=12, paint='brass', up0=Z))
    if style == 'swan':
        out.append(box_c((cx, -D / 4, ztop + 30.0), 60.0, D / 2, 70.0))                     # the plinth between the necks
    for x in (cx - W / 2, cx, cx + W / 2):
        out.append(revolve(TURN_FINIAL(22.0), axis_from=(x, 0.0 if x != cx else -D / 4, ztop - 5.0 + (60.0 if (x == cx and style == 'swan') else 0.0)),
                           axis=Z, n=12, paint='brass'))
    return out


def longcase_clock(v, small=False):
    """A longcase (grandfather) clock in three pieces that print well: the base on bracket feet, the trunk with
    its long door and a little window showing the pendulum bob, and the hood with the break-arch dial (moon in the
    arch), Roman numerals, spandrels, winding holes, pillars and a swan-neck top with finials."""
    k = 0.8 if small else 1.0
    W, D = 520.0 * k, 300.0 * k
    zb_top = 470.0 * k
    zt_top = 1500.0 * k
    base = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            base.append(box_c((sx * (W / 2 - 20.0), sy * (D / 2 - 30.0), 30.0), 100.0, 80.0, 60.0))      # bracket feet
    base.append(box(-W / 2 - 20.0, W / 2 + 20.0, -D / 2 - 20.0, D / 2, 50.0, zb_top - 40.0))
    base.append(box(-W / 2 - 30.0, W / 2 + 30.0, -D / 2 - 30.0, D / 2, zb_top - 40.0, zb_top))
    base += panel_door(-W / 2 + 40.0, W / 2 - 40.0, 120.0, zb_top - 80.0, -D / 2 - 20.0)
    base.append(box(-W / 2 + 70.0, W / 2 - 70.0, -D / 2 + 40.0, D / 2 - 40.0, zb_top - 1.0, zb_top + 25.0))   # locating lip
    trunk = [box(-W * 0.38, W * 0.38, -D * 0.4, D / 2, zb_top, zt_top)]
    trunk += panel_door(-W * 0.3, W * 0.3, zb_top + 50.0, zt_top - 50.0, -D * 0.4)
    trunk.append(revolve([(0.0, 48.0 * k), (6.0, 52.0 * k), (8.0, 0.0)], axis_from=(0.0, -D * 0.4 - 9.0, zt_top - 380.0 * k),
                         axis=(0.0, -1.0, 0.0), n=24, paint='glass'))
    trunk.append(cyl((0.0, -D * 0.4 - 7.0, zt_top - 380.0 * k), (0.0, -D * 0.4 - 12.0, zt_top - 380.0 * k), 30.0 * k, n=16, paint='brass'))
    trunk.append(box(-W / 2, W / 2, -D / 2, D / 2, zt_top - 50.0, zt_top))
    trunk.append(box(-W * 0.3, W * 0.3, -D * 0.3, D * 0.3, zt_top - 1.0, zt_top + 25.0))       # locating lip
    hood = _hood(0.0, zt_top, W - 20.0, D, 450.0 * k, 130.0 * k, v)
    nm = "grandmother clock" if small else "longcase clock"
    return [(nm + " - base (separate)", base), (nm + " - trunk (separate)", trunk), (nm + " - hood (separate)", hood)]


def grandmother_clock(v):
    """A grandmother clock: the smaller, slimmer longcase (three pieces)."""
    return longcase_clock(v, small=True)


def regulator_clock(v):
    """A regulator (office or station master's clock): a tall glazed wall case showing the long pendulum and
    the weights, the round dial at the top with a moulded crest (the wall is at the back)."""
    W, D, H = 420.0, 180.0, 1300.0
    z0 = 900.0
    out = [box(-W / 2, W / 2, 0.0, D, z0, z0 + H)]
    out.append(box(-W / 2 - 20.0, W / 2 + 20.0, -15.0, D, z0 + H, z0 + H + 60.0))
    crest = [(-W / 2 - 20.0, z0 + H + 60.0), (W / 2 + 20.0, z0 + H + 60.0), (W * 0.2, z0 + H + 160.0), (0.0, z0 + H + 200.0),
             (-W * 0.2, z0 + H + 160.0)]
    out.append(extrude(crest, -10.0, 20.0, axes='xzy', paint='wood'))
    out.append(box(-W / 2 - 10.0, W / 2 + 10.0, -10.0, D, z0 - 60.0, z0))
    out.append(box(-W / 2 + 30.0, W / 2 - 30.0, -6.0, 1.0, z0 + 40.0, z0 + H - 420.0, 'glass'))
    out.append(box(-6.0, 6.0, -8.0, -5.0, z0 + 200.0, z0 + H - 430.0, 'brass'))                 # pendulum rod
    out.append(cyl((0.0, -4.0, z0 + 200.0), (0.0, -14.0, z0 + 200.0), 55.0, n=24, paint='brass', up0=Z))
    for x in (-110.0, 110.0):
        out.append(cyl((x, -6.0, z0 + H - 700.0), (x, -6.0, z0 + H - 480.0), 30.0, n=12, paint='brass'))
        out.append(box(x - 2.0, x + 2.0, -8.0, -5.0, z0 + H - 480.0, z0 + H - 430.0, 'brass'))
    vv = dict(v)
    out += dial((0.0, -2.0, z0 + H - 210.0), (0.0, -1.0, 0.0), 170.0, vv, rim_paint='brass')
    return [("regulator clock", out)]


def deco_clock(v):
    """A 1930s Art Deco floor clock: stepped case rising to a round dial set in its front."""
    out = []
    steps = [(0.0, 100.0, 520.0, 360.0), (100.0, 160.0, 460.0, 320.0), (160.0, 1350.0, 360.0, 280.0),
             (1350.0, 1400.0, 440.0, 320.0), (1400.0, 1720.0, 420.0, 300.0), (1720.0, 1760.0, 360.0, 260.0),
             (1760.0, 1790.0, 280.0, 200.0)]
    for z0, z1, w, d in steps:
        out.append(rbox(-w / 2, w / 2, -d / 2, d / 2, z0, z1, 25.0))
    for x in (-110.0, -70.0, 70.0, 110.0):
        out.append(box(x - 6.0, x + 6.0, -147.0, -138.0, 200.0, 1320.0, 'gold'))
    out += dial((0.0, -152.0, 1560.0), (0.0, -1.0, 0.0), 140.0, dict(v, clock_numbers='plain'), rim_paint='gold')
    return [("Art Deco floor clock", out)]


def pillar_clock(v):
    """A street (or station forecourt) clock on a cast iron pillar, its clock two or four sided."""
    vv = dict(v)
    vv['clock_mount'] = 'post'
    if int(vv.get('clock_faces', 2)) < 2:
        vv['clock_faces'] = 2
    g = station_clock(vv)
    return [("pillar clock", g[0][1])]


def bracket_clock(v):
    """A bracket clock to stand on a sideboard: the case with its arched top, the carrying handle, brass dial and
    bracket feet."""
    out = [box(-170.0, 170.0, -110.0, 110.0, 25.0, 380.0)]
    ar = [(170.0 * math.cos(math.pi * k / 12), 380.0 + 90.0 * math.sin(math.pi * k / 12)) for k in range(13)]
    out.append(extrude(ar, -110.0, 110.0, axes='xzy', paint='wood'))
    out.append(box(-185.0, 185.0, -125.0, 125.0, 25.0, 55.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(box_c((sx * 150.0, sy * 90.0, 12.5), 50.0, 50.0, 25.0, 'brass'))
    out += dial((0.0, -112.0, 240.0), (0.0, -1.0, 0.0), 120.0, dict(v, clock_numbers='roman'), rim_paint='brass', depth=4.0)
    out.append(curve_rod(bez([(-80.0, 0.0, 460.0), (-80.0, 0.0, 540.0), (80.0, 0.0, 540.0), (80.0, 0.0, 460.0)], 14), 10.0, 'brass'))
    for sx in (-1, 1):
        out.append(cyl((sx * 80.0, 0.0, 455.0), (sx * 80.0, 0.0, 475.0), 14.0, n=10, paint='brass'))
    return [("bracket clock", out)]


def carriage_clock(v):
    """A brass carriage clock: the frame with glass sides, corner pillars, the dial and the handle on top."""
    W, D, H = 90.0, 75.0, 140.0
    out = [box(-W / 2, W / 2, -D / 2, D / 2, 10.0, H, 'clearglass')]
    out.append(box(-W / 2 - 6.0, W / 2 + 6.0, -D / 2 - 6.0, D / 2 + 6.0, 0.0, 12.0, 'brass'))
    out.append(box(-W / 2 - 6.0, W / 2 + 6.0, -D / 2 - 6.0, D / 2 + 6.0, H, H + 12.0, 'brass'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(cyl((sx * W / 2, sy * D / 2, 10.0), (sx * W / 2, sy * D / 2, H), 6.0, n=10, paint='brass'))
    out.append(box(-W / 2 + 4.0, W / 2 - 4.0, -D / 2 - 2.0, -D / 2 + 1.0, 25.0, H - 15.0, 'brass'))
    out += dial((0.0, -D / 2 - 2.0, 75.0), (0.0, -1.0, 0.0), 34.0, dict(v, clock_numbers='plain'), rim_paint='brass', depth=1.5)
    out.append(curve_rod(bez([(-35.0, 0.0, H + 10.0), (-35.0, 0.0, H + 60.0), (35.0, 0.0, H + 60.0), (35.0, 0.0, H + 10.0)], 12),
                         max(4.0, THICK[0]), 'brass'))
    return [("carriage clock", out)]


# ---------------------------------------------------------------------------
# Bottles and groceries - labels are plain colour bands, no names
# ---------------------------------------------------------------------------
def bottle(prof, glass, at=(0.0, 0.0, 0.0), label=None, cap=None, sx=1.0, sy=1.0):
    """A bottle turned round z: prof = [(z, r)] up to the top of the neck. label = (z0, z1, paint) - a band
    raised a little; cap = (height, paint) on the neck."""
    prof = [(z, max(r, THICK[0])) for z, r in prof]
    out = [solid_turned(prof, glass, at=at, sx=sx, sy=sy)]
    if label:
        z0, z1, lp = label

        def r_at(z):
            for (za, ra), (zb, rb) in zip(prof[:-1], prof[1:]):
                if za <= z <= zb and zb > za:
                    return ra + (rb - ra) * (z - za) / (zb - za)
            return prof[-1][1]
        out.append(solid_turned([(z0, r_at(z0) + 0.8), (z1, r_at(z1) + 0.8)], lp, at=at, sx=sx, sy=sy))
    if cap:
        h, cp = cap
        zt, rt = prof[-1]
        out.append(solid_turned([(zt - h * 0.6, rt + 1.5), (zt + h * 0.4, rt + 1.5), (zt + h * 0.45, 0.0)], cp, at=at))
    return out


def _bottle_kind(kind, at=(0.0, 0.0, 0.0)):
    if kind == 'quart':
        return bottle([(0.0, 40.0), (3.0, 43.0), (190.0, 43.0), (235.0, 18.0), (290.0, 14.0), (295.0, 16.0), (300.0, 15.0)],
                      'bottlebrown', at, (70.0, 160.0, 'label1'), (12.0, 'label3'))
    if kind == 'stubby':
        return bottle([(0.0, 31.0), (3.0, 33.0), (110.0, 33.0), (140.0, 15.0), (175.0, 13.0), (180.0, 14.0)],
                      'bottlebrown', at, (40.0, 95.0, 'label2'), (10.0, 'label3'))
    if kind == 'longneck':
        return bottle([(0.0, 30.0), (3.0, 31.0), (140.0, 31.0), (170.0, 18.0), (235.0, 12.0), (240.0, 13.0)],
                      'bottlegreen', at, (40.0, 110.0, 'label3'), (10.0, 'dark'))
    if kind == 'swingtop':
        out = bottle([(0.0, 36.0), (3.0, 38.0), (170.0, 38.0), (205.0, 17.0), (240.0, 15.0)], 'bottlegreen', at, (60.0, 140.0, 'cream2'))
        out.append(solid_turned([(240.0, 13.0), (258.0, 15.0), (262.0, 0.0)], 'white', at=at))
        out.append(curve_rod([v_add(at, p) for p in bez([(-16.0, 0.0, 228.0), (-20.0, 0.0, 262.0), (20.0, 0.0, 262.0), (16.0, 0.0, 228.0)], 10)],
                             max(2.0, THICK[0]), 'steel'))
        return out
    if kind == 'gingerbeer':
        return bottle([(0.0, 36.0), (3.0, 38.0), (130.0, 38.0), (165.0, 22.0), (185.0, 13.0), (192.0, 15.0)],
                      'stoneware', at, (130.0, 192.0, 'bottlebrown'))
    if kind == 'bordeaux':
        return bottle([(0.0, 36.0), (3.0, 37.5), (200.0, 37.5), (225.0, 16.0), (295.0, 13.5), (300.0, 15.0)],
                      'bottlegreen', at, (60.0, 150.0, 'cream2'), (45.0, 'label1'))
    if kind == 'burgundy':
        return bottle([(0.0, 40.0), (3.0, 41.5), (160.0, 41.5), (230.0, 15.0), (295.0, 13.5), (300.0, 15.0)],
                      'bottlegreen', at, (50.0, 140.0, 'cream2'), (45.0, 'label2'))
    if kind == 'hock':
        return bottle([(0.0, 36.0), (3.0, 37.0), (180.0, 37.0), (280.0, 13.0), (345.0, 12.5), (350.0, 14.0)],
                      'bottlebrown', at, (60.0, 150.0, 'cream2'), (45.0, 'label3'))
    if kind == 'champagne':
        return bottle([(0.0, 44.0), (4.0, 45.0), (200.0, 45.0), (245.0, 20.0), (300.0, 16.0), (305.0, 19.0)],
                      'bottlegreen', at, (70.0, 150.0, 'cream2'), (55.0, 'gold'))
    if kind == 'port':
        return bottle([(0.0, 46.0), (3.0, 47.0), (150.0, 47.0), (185.0, 20.0), (240.0, 15.0), (246.0, 17.0)],
                      'bottlebrown', at, (50.0, 120.0, 'cream2'), (35.0, 'label1'))
    if kind == 'pop':
        return bottle([(0.0, 30.0), (3.0, 31.0), (60.0, 28.0), (140.0, 33.0), (190.0, 16.0), (225.0, 13.0), (230.0, 14.0)],
                      'clearglass', at, (70.0, 120.0, 'label1'), (8.0, 'steel'))
    if kind == 'medicine':
        return bottle([(0.0, 22.0), (2.0, 23.0), (110.0, 23.0), (125.0, 10.0), (140.0, 9.0)], 'label2', at, None, (14.0, 'white'),
                      sx=1.0, sy=0.6)
    if kind == 'whisky':
        return bottle([(0.0, 40.0), (3.0, 42.0), (190.0, 42.0), (225.0, 17.0), (275.0, 13.0), (280.0, 14.0)], 'clearglass', at,
                      (60.0, 150.0, 'cream2'), (30.0, 'label1'), sx=1.0, sy=0.55)
    if kind == 'flagon':
        out = bottle([(0.0, 62.0), (4.0, 65.0), (230.0, 65.0), (290.0, 22.0), (330.0, 17.0), (335.0, 19.0)], 'bottlegreen', at,
                     (70.0, 180.0, 'label3'), (20.0, 'dark'))
        out.append(handle_c(v_add(at, (14.0, 0.0, 315.0)), v_add(at, (48.0, 0.0, 265.0)), X, 30.0, 7.0, 'bottlegreen'))
        return out
    if kind == 'demijohn':
        st = [(0.0, 150.0), (5.0, 160.0), (150.0, 175.0), (300.0, 150.0), (380.0, 60.0), (440.0, 30.0), (450.0, 34.0)]
        out = [solid_turned(st, 'bottlegreen', at=at)]
        out.append(vessel([(0.0, 165.0), (220.0, 182.0), (240.0, 180.0)], wt(10.0), 0.0 + 5.0, 'wicker', at=at))
        for k in range(1, 6):
            out.append(torus(v_add(at, (0.0, 0.0, k * 40.0)), Z, 168.0 + k * 3.0, 5.0, n_big=32, n_small=6, paint='wicker'))
        return out
    return []


BOTTLES = [("Beer bottle (quart)", 'quart'), ("Beer bottle (stubby)", 'stubby'), ("Beer bottle (long neck)", 'longneck'),
           ("Swing-top bottle", 'swingtop'), ("Ginger beer (stoneware)", 'gingerbeer'), ("Wine bottle (Bordeaux)", 'bordeaux'),
           ("Wine bottle (Burgundy)", 'burgundy'), ("Wine bottle (hock)", 'hock'), ("Champagne bottle", 'champagne'),
           ("Port bottle", 'port'), ("Pop bottle", 'pop'), ("Medicine bottle", 'medicine'), ("Whisky bottle (flat)", 'whisky'),
           ("Cider flagon", 'flagon'), ("Demijohn in its basket", 'demijohn')]


def make_bottle(kind):
    return lambda v: [(dict((k, n) for n, k in BOTTLES)[kind].lower(), _bottle_kind(kind))]


def beer_crate(v):
    """A wooden beer crate of quart bottles (or a wire milk crate of pint milk bottles with the tick)."""
    milk = v.get('crate_milk', False)
    out = []
    cols, rows = (5, 4) if not milk else (4, 5)
    pitch = 95.0 if not milk else 80.0
    L, W = cols * pitch + 30.0, rows * pitch + 30.0
    if milk:
        out.append(box(-L / 2, L / 2, -W / 2, W / 2, 0.0, wt(10.0), 'label2'))
        for z in (60.0, 140.0):
            for (x0, x1, y0, y1) in ((-L / 2, L / 2, -W / 2, -W / 2 + 10.0), (-L / 2, L / 2, W / 2 - 10.0, W / 2),
                                     (-L / 2, -L / 2 + 10.0, -W / 2, W / 2), (L / 2 - 10.0, L / 2, -W / 2, W / 2)):
                out.append(box(x0, x1, y0, y1, z - 8.0, z + 8.0, 'label2'))       # the wire rails
        for sx in (-1, 1):
            for sy in (-1, 1):
                out.append(box(sx * L / 2 - (12.0 if sx > 0 else 0.0), sx * L / 2 + (12.0 if sx < 0 else 0.0),
                               sy * W / 2 - (12.0 if sy > 0 else 0.0), sy * W / 2 + (12.0 if sy < 0 else 0.0), 0.0, 150.0, 'label2'))
    else:
        out.append(box(-L / 2, L / 2, -W / 2, W / 2, 0.0, wt(12.0), 'wood'))
        t = wt(14.0)
        for (x0, x1, y0, y1) in ((-L / 2, L / 2, -W / 2, -W / 2 + t), (-L / 2, L / 2, W / 2 - t, W / 2),
                                 (-L / 2, -L / 2 + t, -W / 2, W / 2), (L / 2 - t, L / 2, -W / 2, W / 2)):
            out.append(box(x0, x1, y0, y1, 0.0, 200.0, 'wood'))
        for s in (-1, 1):
            out.append(box(s * L / 2 - (t if s > 0 else 0.0) - 2.0 * s, s * L / 2 + (t if s < 0 else 0.0) - 2.0 * s, -60.0, 60.0, 150.0, 185.0, 'dark'))
        for i in range(1, cols):
            x = -L / 2 + 15.0 + i * pitch
            out.append(box(x - 4.0, x + 4.0, -W / 2 + t, W / 2 - t, 0.0, 120.0, 'wood'))
    for i in range(cols):
        for j in range(rows):
            at = (-L / 2 + 15.0 + (i + 0.5) * pitch, -W / 2 + 15.0 + (j + 0.5) * pitch, wt(10.0) - 1.0)
            if milk:
                out.append(solid_turned([(0.0, 34.0), (130.0, 37.0), (165.0, 28.0), (195.0, 22.0), (203.0, 20.0)], 'milk', at=at))
                out.append(solid_turned([(198.0, 25.0), (206.0, 25.0), (207.0, 0.0)], 'foil', at=at))
            else:
                out += _bottle_kind('quart', at)
    return [("milk crate" if milk else "beer crate", out)]


def tins(v):
    """Food tins: tall, short, a flat sardine tin and a corned beef tin - ridges round the round ones, a plain
    label band - each its own piece."""
    groups = []
    for i, (h, r, lp) in enumerate(((120.0, 38.0, 'label1'), (75.0, 42.0, 'label2'), (110.0, 52.0, 'label3'))):
        at = (i * 120.0, 0.0, 0.0)
        t = [solid_turned([(0.0, r - 2.0), (3.0, r), (h - 3.0, r), (h, r - 2.0)], 'steel', at=at)]
        t.append(solid_turned([(10.0, r + 0.8), (h - 10.0, r + 0.8)], lp, at=at))
        for z in (6.0, h - 6.0):
            t.append(torus(v_add(at, (0.0, 0.0, z)), Z, r + 0.5, 1.6, n_big=nr(), n_small=4, paint='steel'))
        groups.append(("tin %d (separate)" % (i + 1), t))
    sard = [rbox(-55.0, 55.0, 130.0, 200.0, 0.0, 25.0, 18.0, 'steel'), box(-50.0, 50.0, 140.0, 190.0, 24.0, 26.0, 'label2')]
    sard.append(box(55.0, 75.0, 158.0, 172.0, 22.0, 26.0, 'steel'))
    groups.append(("sardine tin (separate)", sard))
    cb = [extrude([(-50.0, 0.0), (50.0, 0.0), (40.0, 95.0), (-40.0, 95.0)], 240.0, 300.0, axes='xzy', paint='steel').mapped(
        lambda p: (p[0] + 200.0, p[1] - 30.0, p[2]))]
    cb.append(box(148.0, 252.0, 239.0 - 30.0, 241.0 - 30.0, 20.0, 75.0, 'label1'))
    groups.append(("corned beef tin (separate)", cb))
    return groups


def cartons(v):
    """Cartons and packets: cereal box, tea packet, soap powder box, a milk carton, a juice carton, an egg box and
    a cardboard delivery box - each its own piece."""
    g = []
    def boxy(nm, x, w, d, h, body, band):
        b = [box(x - w / 2, x + w / 2, -d / 2, d / 2, 0.0, h, body)]
        b.append(box(x - w / 2 + 6.0, x + w / 2 - 6.0, -d / 2 - 1.0, -d / 2 + 1.0, h * 0.3, h * 0.7, band))
        g.append((nm + " (separate)", b))
    boxy("cereal box", 0.0, 190.0, 70.0, 280.0, 'label3', 'label1')
    boxy("tea packet", 170.0, 75.0, 50.0, 120.0, 'label2', 'cream2')
    boxy("soap powder box", 290.0, 140.0, 60.0, 200.0, 'label1', 'label3')
    milk = [box(400.0, 470.0, -35.0, 35.0, 0.0, 190.0, 'white'),
            extrude([(-35.0, 190.0), (35.0, 190.0), (0.0, 225.0)], 400.0, 470.0, axes='yzx', paint='white'),
            box(400.0, 470.0, -3.0, 3.0, 220.0, 240.0, 'white'),
            box(405.0, 465.0, -36.0, -34.0, 50.0, 150.0, 'label2')]
    g.append(("milk carton (separate)", milk))
    juice = [box(500.0, 565.0, -45.0, 45.0, 0.0, 250.0, 'label3'), box(505.0, 560.0, -46.0, -44.0, 60.0, 190.0, 'label1'),
             cyl((532.0, 20.0, 249.0), (532.0, 20.0, 265.0), 12.0, n=12, paint='white')]
    g.append(("juice carton (separate)", juice))
    egg = [rbox(600.0, 890.0, -55.0, 55.0, 0.0, 60.0, 10.0, 'card')]
    for k in range(6):
        egg.append(solid_turned([(58.0, 22.0), (70.0, 20.0), (76.0, 0.0)], 'card', at=(625.0 + k * 48.0, 0.0, 0.0)))
    g.append(("egg box (separate)", egg))
    deliv = [box(0.0, 400.0, 150.0, 450.0, 0.0, 260.0, 'card'), box(195.0, 205.0, 150.0, 450.0, 259.0, 262.0, 'label3')]
    g.append(("delivery box (separate)", deliv))
    return g


def biscuit_tin(v):
    """A big round biscuit tin with its lid (the lid its own piece)."""
    body = [solid_turned([(0.0, 118.0), (3.0, 120.0), (95.0, 120.0), (100.0, 116.0)], 'label1')]
    body.append(solid_turned([(20.0, 120.8), (70.0, 120.8)], 'gold'))
    lid = [solid_turned([(92.0, 123.0), (112.0, 123.0), (118.0, 118.0), (120.0, 0.0)], 'label1')]
    lid.append(solid_turned([(119.0, 70.0), (121.0, 70.0), (121.5, 0.0)], 'gold'))
    return [("biscuit tin (separate)", body), ("biscuit tin lid (separate)", lid)]


def sacks(v):
    """Flour and potato sacks, filled, tied at the top - each its own piece."""
    g = []
    for i, (col, h) in enumerate((('cream2', 620.0), ('sack', 560.0))):
        at = (i * 420.0, 0.0, 0.0)
        st = [(0.0, 160.0), (40.0, 190.0), (h * 0.6, 185.0), (h * 0.85, 120.0), (h * 0.95, 40.0), (h, 38.0), (h + 40.0, 55.0),
              (h + 60.0, 0.0)]
        s = [solid_turned(st, col, at=at).mapped(lambda p, at=at: (at[0] + (p[0] - at[0]) * 1.25, p[1], p[2]))]
        s.append(torus(v_add(at, (0.0, 0.0, h)), Z, 40.0, 7.0, n_big=16, n_small=6, paint='sack'))
        g.append(("%s sack (separate)" % ('flour' if i == 0 else 'potato'), s))
    return g


def shop_shelf(v):
    """A shop or pantry shelf full of mixed tins, packets and bottles (all one piece, standing on the shelf)."""
    import random
    rnd = random.Random(int(v.get('seed', 1)))
    L = 1200.0
    out = [box(-L / 2, L / 2, -150.0, 150.0, 0.0, wt(20.0), 'wood')]
    x = -L / 2 + 20.0
    z = wt(20.0) - 1.0
    while x < L / 2 - 90.0:
        k = rnd.random()
        if k < 0.4:
            r, h = rnd.choice(((38.0, 120.0), (42.0, 75.0), (52.0, 110.0)))
            out.append(solid_turned([(z, r), (z + h, r)], 'steel', at=(x + r, 0.0, 0.0)))
            out.append(solid_turned([(z + 10.0, r + 0.8), (z + h - 10.0, r + 0.8)], rnd.choice(('label1', 'label2', 'label3')),
                                    at=(x + r, 0.0, 0.0)))
            x += 2 * r + 4.0
        elif k < 0.75:
            w, h = rnd.uniform(60.0, 150.0), rnd.uniform(110.0, 260.0)
            out.append(box(x, x + w, -60.0, 60.0, z, z + h, rnd.choice(('label1', 'label2', 'label3', 'card'))))
            x += w + 4.0
        else:
            kind = rnd.choice(('pop', 'quart', 'medicine', 'stubby'))
            out += _bottle_kind(kind, (x + 45.0, 0.0, z))
            x += 90.0
    return [("shop shelf", out)]


# ---------------------------------------------------------------------------
# Garden: plant pots, planters, hanging baskets, and the big wicker basket
# ---------------------------------------------------------------------------
def _leaves(c, r, h, rnd, n=14, paint='plant', flowers=0):
    """A mound of leaves (and a few flowers) sitting in a pot's top at c."""
    out = [solid_turned([(0.0, r), (h * 0.5, r * 1.05), (h * 0.85, r * 0.7), (h, 0.0)], paint, at=c)]
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.3, 0.95) * r
        p = (c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + h * (0.55 - 0.4 * (rr / r) ** 2) + rnd.uniform(0, h * 0.2))
        out.append(box_c(p, r * 0.35, r * 0.18, max(8.0, h * 0.15), paint).mapped(
            lambda q, p=p, a=a: (p[0] + (q[0] - p[0]) * math.cos(a) - (q[1] - p[1]) * math.sin(a),
                                 p[1] + (q[0] - p[0]) * math.sin(a) + (q[1] - p[1]) * math.cos(a), q[2])))
    for k in range(flowers):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.2, 0.85) * r
        p = (c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + h * (0.75 - 0.5 * (rr / r) ** 2))
        out.append(solid_turned([(0.0, r * 0.12), (r * 0.08, r * 0.14), (r * 0.12, 0.0)], 'flower', at=p))
    return out


def plant_pots(v):
    """Terracotta plant pots: a small, a middling and a big one with a saucer, each holding a plant (or empty)
    - each pot its own piece."""
    import random
    rnd = random.Random(int(v.get('seed', 1)))
    g = []
    for i, (r, h) in enumerate(((60.0, 110.0), (100.0, 170.0), (160.0, 260.0))):
        at = (i * 400.0 - 400.0, 0.0, 0.0)
        p = [vessel([(0.0, r * 0.72), (h * 0.82, r * 0.95), (h * 0.84, r * 1.05), (h, r * 1.05)], wt(max(5.0, r * 0.06)), r * 0.12,
                    'terracotta', at=at)]
        lift = 6.0 if i == 2 else 0.0
        if i == 2:
            p = moved(p, (0.0, 0.0, lift))
            p.append(vessel([(0.0, r * 0.95), (25.0, r * 1.05)], wt(4.0), 7.0, 'terracotta', at=at))
        if v.get('fill', True):
            p.append(solid_turned([(h * 0.8, r * 0.99), (h * 0.9, r * 1.02)], 'soil', at=v_add(at, (0.0, 0.0, lift))))
            p += _leaves(v_add(at, (0.0, 0.0, h * 0.88 + lift)), r * 0.95, r * 1.4, rnd, 10 + i * 4, flowers=i * 3)
        g.append(("plant pot %d (separate)" % (i + 1), p))
    return g


def planter(v):
    """A long wooden (or concrete with the tick) planter trough, full of plants and flowers."""
    import random
    rnd = random.Random(int(v.get('seed', 1)))
    L, W, H = 1200.0, 400.0, 420.0
    conc = v.get('planter_concrete', False)
    p = 'concrete' if conc else 'wood'
    t = wt(40.0 if not conc else 60.0)
    out = [box(-L / 2, L / 2, -W / 2, W / 2, 0.0, 60.0, p)]
    for (x0, x1, y0, y1) in ((-L / 2, L / 2, -W / 2, -W / 2 + t), (-L / 2, L / 2, W / 2 - t, W / 2),
                             (-L / 2, -L / 2 + t, -W / 2, W / 2), (L / 2 - t, L / 2, -W / 2, W / 2)):
        out.append(box(x0, x1, y0, y1, 0.0, H, p))
    if not conc:
        for k in range(1, 6):
            z = k * H / 6
            out.append(box(-L / 2 - 2.0, L / 2 + 2.0, -W / 2 - 2.0, -W / 2 + 1.0, z - 2.0, z + 2.0, 'dark'))
        for sx in (-1, 1):
            x0, x1 = (L / 2 - 30.0, L / 2 + 10.0) if sx > 0 else (-L / 2 - 10.0, -L / 2 + 30.0)
            out.append(box(x0, x1, -W / 2 - 20.0, W / 2 + 20.0, 0.0, H + 20.0, p))          # corner posts
    if v.get('fill', True):
        out.append(box(-L / 2 + t, L / 2 - t, -W / 2 + t, W / 2 - t, 60.0, H - 30.0, 'soil'))
        for k in range(4):
            out += _leaves((-L / 2 + 150.0 + k * (L - 300.0) / 3, 0.0, H - 40.0), W / 2 - t + 20.0, 260.0, rnd, 10, flowers=4)
    return [("planter", out)]


def hanging_basket(v):
    """A hanging basket: the wire basket (shown as a solid moss-lined bowl with its wires), full of trailing
    plants and flowers, hung by three chains (solid rods) from a hook - with a wall bracket (the wall at y = 0)."""
    import random
    rnd = random.Random(int(v.get('seed', 1)))
    zc = 1800.0
    c = (0.0, -450.0, zc)
    out = [vessel([(-150.0, 30.0), (-120.0, 120.0), (-60.0, 170.0), (0.0, 180.0)], wt(18.0), -135.0, 'sack', at=c)]
    for k in range(8):
        a = 2 * math.pi * k / 8
        out.append(curve_rod([v_add(c, (r_ * math.cos(a), r_ * math.sin(a), z_)) for z_, r_ in
                              ((-150.0, 25.0), (-120.0, 122.0), (-60.0, 172.0), (0.0, 182.0))], max(3.0, THICK[0]), 'dark'))
    out.append(torus(v_add(c, (0.0, 0.0, 0.0)), Z, 182.0, max(5.0, THICK[0]), n_big=32, n_small=6, paint='dark'))
    out += _leaves(v_add(c, (0.0, 0.0, -20.0)), 175.0, 160.0, rnd, 18, flowers=10)
    for k in range(10):                                   # trailing stems over the edge
        a = 2 * math.pi * k / 10 + 0.2
        p0 = v_add(c, (170.0 * math.cos(a), 170.0 * math.sin(a), 10.0))
        p1 = v_add(c, (230.0 * math.cos(a), 230.0 * math.sin(a), -200.0 - rnd.uniform(0, 150.0)))
        out.append(curve_rod(bez([p0, v_add(p0, (60.0 * math.cos(a), 60.0 * math.sin(a), 20.0)), p1], 8), max(8.0, THICK[0]), 'plant'))
        out.append(solid_turned([(0.0, 22.0), (14.0, 26.0), (24.0, 0.0)], 'flower', at=p1))
    top = v_add(c, (0.0, 0.0, 420.0))
    for k in range(3):
        a = 2 * math.pi * k / 3
        out.append(curve_rod([v_add(c, (180.0 * math.cos(a), 180.0 * math.sin(a), 0.0)), top], max(4.0, THICK[0]), 'dark'))
    out.append(torus(v_add(top, (0.0, 0.0, 25.0)), Y, 25.0, max(5.0, THICK[0]), n_big=12, n_small=6, paint='dark'))
    br = [box(-40.0, 40.0, -15.0, 0.0, zc + 250.0, zc + 650.0, 'iron')]
    br.append(sq((0.0, -5.0, zc + 600.0), (0.0, -470.0, zc + 600.0), 30.0, 40.0, 'iron'))
    br.append(curve_rod(bez([(0.0, -10.0, zc + 300.0), (0.0, -200.0, zc + 400.0), (0.0, -380.0, zc + 590.0)], 12), 14.0, 'iron'))
    br.append(curve_rod([(0.0, -450.0, zc + 590.0), (0.0, -450.0, zc + 470.0)], max(6.0, THICK[0]), 'iron'))
    return [("hanging basket (separate)", out), ("basket bracket (separate)", br)]


def wicker_basket(v):
    """A big wicker basket: oval, hollow and open at the top, the woven sides showing as ridges, a rolled rim, a
    flat base, and a tall arched handle over the top joined into the rim at both ends."""
    sx = 1.45
    R, H = 200.0, 260.0
    out = [vessel([(0.0, R * 0.85), (H * 0.9, R), (H, R * 1.02)], wt(8.0), 12.0, 'wicker', sx=sx, sy=1.0)]
    for k in range(1, 9):
        z = k * H / 9
        rr = R * 0.85 + (R * 0.15) * min(1.0, z / (H * 0.9))
        out.append(torus((0.0, 0.0, z), Z, rr + 1.0, 4.5, n_big=40, n_small=6, paint='wicker').mapped(lambda p: (p[0] * sx, p[1], p[2])))
    for k in range(24):                                   # the uprights of the weave
        a = 2 * math.pi * k / 24
        out.append(sq((R * 0.85 * sx * math.cos(a), R * 0.85 * math.sin(a), 5.0),
                      (R * 1.0 * sx * math.cos(a), R * 1.0 * math.sin(a), H * 0.9), 6.0, 6.0, 'wicker'))
    out.append(torus((0.0, 0.0, H), Z, R * 1.02, 9.0, n_big=40, n_small=8, paint='wicker').mapped(lambda p: (p[0] * sx, p[1], p[2])))
    hx = R * 1.0 * sx - 6.0
    handle = bez([(-hx, 0.0, H - 40.0), (-hx * 0.9, 0.0, H + 330.0), (hx * 0.9, 0.0, H + 330.0), (hx, 0.0, H - 40.0)], 24)
    out.append(curve_rod(handle, max(14.0, THICK[0]), 'wicker'))
    for s in (-1, 1):
        out.append(box_c((s * hx, 0.0, H - 20.0), 30.0, 40.0, 60.0, 'wicker'))
    return [("wicker basket", out)]


# ---------------------------------------------------------------------------
# More sofas and armchairs
# ---------------------------------------------------------------------------
def chesterfield(v):
    """A Chesterfield sofa: the back and arms all one height, rolled over, deep-buttoned, on bun feet."""
    L, D = 2000.0, 900.0
    zb, zs, zt = 120.0, 430.0, 760.0
    out = [rbox(-L / 2, L / 2, -D / 2, D / 2, zb, zs - 80.0, 30.0, 'fabric')]
    out.append(rbox(-L / 2 + 160.0, L / 2 - 160.0, -D / 2 + 20.0, D / 2 - 180.0, zs - 82.0, zs, 30.0, 'fabric'))
    out.append(box(-L / 2, L / 2, D / 2 - 200.0, D / 2, zb, zt))
    out.append(cyl((-L / 2, D / 2 - 100.0, zt), (L / 2, D / 2 - 100.0, zt), 110.0, n=nr(), paint='fabric', up0=Z))
    for s in (-1, 1):
        out.append(box(s * L / 2 - 160.0 * (s > 0), s * L / 2 + 160.0 * (s < 0), -D / 2, D / 2, zb, zt))
        out.append(cyl((s * (L / 2 - 80.0), -D / 2 - 20.0, zt), (s * (L / 2 - 80.0), D / 2 - 100.0, zt), 110.0, n=nr(), paint='fabric', up0=Z))
    out = [so.painted('fabric') for so in out]
    for i in range(10):                                   # buttons on the back
        for j in range(2):
            x = -L / 2 + 250.0 + i * (L - 500.0) / 9 + (j * (L - 500.0) / 18)
            if x > L / 2 - 240.0:
                continue
            out.append(revolve([(0.0, 10.0), (6.0, 8.0), (8.0, 0.0)], axis_from=(x, D / 2 - 199.0, zs + 120.0 + j * 120.0),
                               axis=(0.0, -1.0, 0.0), n=8, paint='fabric'))
    for x in (-L / 2 + 70.0, L / 2 - 70.0):
        for y in (-D / 2 + 70.0, D / 2 - 70.0):
            out.append(revolve([(0.0, 40.0), (30.0, 55.0), (80.0, 50.0), (zb + 5.0, 40.0)], axis_from=(x, y, 0.0), axis=Z, n=nr(), paint='wood'))
    return [("Chesterfield sofa", out)]


def sofa_1930s(v):
    """A 1930s club sofa: deep, with big rounded arms and a rounded back, on a low plinth."""
    out = _upholstered(900.0, 920.0, 440.0, 800.0, 600.0, 240.0, roll=True, feet='bun', length=1800.0)
    return [("1930s club sofa", out)]


def sofa_1960s(v):
    """A 1960s sofa: low and square, thin arms, separate seat and back cushions, on splayed tapered wooden legs."""
    L, D = 1800.0, 800.0
    zb = 200.0
    out = [box(-L / 2, L / 2, -D / 2, D / 2, zb, zb + 120.0, 'fabric')]
    for k in range(3):
        x0 = -L / 2 + 70.0 + k * (L - 140.0) / 3
        out.append(rbox(x0 + 5.0, x0 + (L - 140.0) / 3 - 5.0, -D / 2 + 10.0, D / 2 - 160.0, zb + 118.0, zb + 260.0, 25.0, 'fabric'))
        out.append(rbox(x0 + 5.0, x0 + (L - 140.0) / 3 - 5.0, D / 2 - 170.0, D / 2 - 20.0, zb + 118.0, zb + 560.0, 25.0, 'fabric'))
    out.append(box(-L / 2, L / 2, D / 2 - 40.0, D / 2, zb, zb + 500.0, 'fabric'))
    for s in (-1, 1):
        out.append(box(s * L / 2 - 70.0 * (s > 0), s * L / 2 + 70.0 * (s < 0), -D / 2, D / 2, zb, zb + 380.0, 'fabric'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(turned((sx * (L / 2 - 40.0), sy * (D / 2 - 20.0), 0.0), (sx * (L / 2 - 90.0), sy * (D / 2 - 70.0), zb + 5.0), 22.0,
                              'taper', 'wood'))
    return [("1960s sofa", out)]


def armchair_1960s(v):
    """A 1960s armchair to match the sofa."""
    g = sofa_1960s(v)[0][1]
    return [("1960s armchair", fit_groups([("x", g)], (800.0, 0.0, 0.0))[0][1])]


def two_seater(v):
    """A small two-seater settee (a 'loveseat')."""
    return [("two-seater settee", _upholstered(900.0, 860.0, 450.0, 830.0, 640.0, 170.0, length=1400.0))]


# ---------------------------------------------------------------------------
# 1.5: dustbins, coffin, the outside toilet, a WC, a garden bench and a picnic table
# ---------------------------------------------------------------------------
def _galv_bin_body(out, R0=230.0, R1=250.0, H=650.0, n=None):
    n = n or max(32, nr())
    out.append(vessel([(0.0, R0 - 6.0), (14.0, R0), (H, R1)], wt(2.5), 18.0, 'galv', n=n))
    out.append(torus((0.0, 0.0, 6.0), Z, R0 - 2.0, 7.0, n_big=n, n_small=8, paint='galv'))          # foot ring
    out.append(torus((0.0, 0.0, H - 3.0), Z, R1 + 1.0, 6.0, n_big=n, n_small=8, paint='galv'))       # rolled rim
    ribs = 28
    for k in range(ribs):                                                               # the corrugations
        a = 2 * math.pi * (k + 0.5) / ribs
        ca, sa = math.cos(a), math.sin(a)
        out.append(cyl(((R0 + 5.0) * ca, (R0 + 5.0) * sa, 80.0), ((R0 + 5.0 + (R1 - R0) * 0.55) * ca,
                        (R0 + 5.0 + (R1 - R0) * 0.55) * sa, H * 0.55), 8.0, n=6, paint='galv'))
        out.append(cyl(((R0 + 5.0 + (R1 - R0) * 0.65) * ca, (R0 + 5.0 + (R1 - R0) * 0.65) * sa, H * 0.65),
                       ((R1 + 3.0) * ca, (R1 + 3.0) * sa, H - 50.0), 8.0, n=6, paint='galv'))
    for s in (-1, 1):                                                                   # the drop handles
        x = s * (R0 + (R1 - R0) * 0.8 + 6.0)
        out.append(box(x - 8.0, x + 8.0, -45.0, 45.0, H * 0.78 - 30.0, H * 0.78 + 30.0, 'galv'))
        hx = x + s * 22.0
        out.append(rod([(x, -40.0, H * 0.78), (hx, -40.0, H * 0.78 - 10.0), (hx, 40.0, H * 0.78 - 10.0), (x, 40.0, H * 0.78)],
                       5.0, {}, 'galv', bend=10.0))
    return out


def _galv_bin_lid(R1=250.0, z=0.0):
    out = [solid_turned([(z, R1 + 14.0), (z + 30.0, R1 + 14.0), (z + 34.0, R1 - 10.0), (z + 70.0, R1 * 0.6),
                         (z + 85.0, 0.0)], 'galv')]
    for rr in (R1 * 0.85, R1 * 0.6):                                                   # pressed rings on the lid
        out.append(torus((0.0, 0.0, z + 34.0 + (R1 - 10.0 - rr) / (R1 - 10.0 - R1 * 0.6) * 36.0), Z, rr, 3.0, n_big=36,
                         n_small=6, paint='galv'))
    out.append(rod([(-60.0, 0.0, z + 78.0), (-50.0, 0.0, z + 118.0), (50.0, 0.0, z + 118.0), (60.0, 0.0, z + 78.0)], 9.0, {},
                   'galv', bend=18.0))                                                  # handle
    return out


def dustbin(v, lid='on'):
    """The old galvanised dustbin: a corrugated body with a rolled rim and foot ring, two drop handles, and its
    domed lid with the handle - lid on (a separate piece, to print apart) or off and leaning on the bin."""
    H, R1 = 650.0, 250.0
    body = _galv_bin_body([], H=H, R1=R1)
    if lid == 'none':
        return [("dustbin", body)]
    if lid == 'on':
        return [("dustbin (separate)", body), ("dustbin lid (separate)", _galv_bin_lid(R1, H - 26.0))]
    lid_s = [so.mapped(lambda p: (p[2] - 0.0 + R1 + 30.0, p[1], -p[0] + R1 + 20.0)) for so in _galv_bin_lid(R1, 0.0)]
    lid_s = moved(lid_s, (0.0, 0.0, -min(q[2] for so in lid_s for f, _ in so.faces for q in f)))
    return [("dustbin (separate)", body), ("dustbin lid (separate)", lid_s)]


def _coffin_outline(L=2000.0, Wh=560.0, Wf=360.0, Ws=620.0, sh=0.27):
    """The six-sided coffin shape, head at +x: wide at the shoulders."""
    xs = L * (0.5 - sh)
    return [(-L / 2, -Wf / 2), (xs, -Ws / 2), (L / 2, -Wh / 2), (L / 2, Wh / 2), (xs, Ws / 2), (-L / 2, Wf / 2)]


def coffin(v, lid_on=True):
    """A traditional six-sided coffin: the box with its moulded base, brass handles down the sides, and the lid
    (with its nameplate) as a separate piece - on, or lifted off beside it."""
    H = 420.0
    outline = _coffin_outline()
    out = [slab(outline, 0.0, H, 'wood')]
    base = _coffin_outline(2040.0, 600.0, 400.0, 660.0)
    out.append(slab(base, 0.0, 40.0, 'wood'))
    # handles: three a side on the long edges, each a bar on two bosses
    for (x0, y0), (x1, y1) in ((outline[0], outline[1]), (outline[5], outline[4])):
        s = 1 if y0 > 0 else -1
        for t in (0.25, 0.55, 0.85):
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            yo = y + s * 30.0
            for dx in (-60.0, 60.0):
                out.append(cyl((x + dx, y - s * 2.0, 240.0), (x + dx, yo, 240.0), 12.0, n=10, paint='brass'))
            out.append(cyl((x - 75.0, yo, 240.0), (x + 75.0, yo, 240.0), 11.0, n=10, paint='brass'))
    lid = [slab(_coffin_outline(2030.0, 590.0, 390.0, 650.0), 0.0, 40.0, 'wood'),
           slab(_coffin_outline(1900.0, 500.0, 300.0, 560.0), 40.0, 70.0, 'wood'),
           box(150.0, 450.0, -90.0, 90.0, 70.0, 74.0, 'brass')]                         # nameplate
    if lid_on:
        return [("coffin (separate)", out), ("coffin lid (separate)", moved(lid, (0.0, 0.0, H)))]
    return [("coffin (separate)", out), ("coffin lid (separate)", moved(lid, (0.0, 900.0, 0.0)))]


def privy(v):
    """An outside toilet (privy): a little brick building with a lean-to slate roof, the plank door (separate, to
    print apart and fit open or shut), and the wooden seat inside."""
    W, D = 1000.0, 1350.0
    Hf, Hb = 2050.0, 1750.0
    t = 115.0
    walls = []
    walls.append(box(-W / 2, W / 2, D / 2 - t, D / 2, 0.0, Hb, 'brick'))                 # back
    for s in (-1, 1):                                                                    # sides, sloping tops
        side = [(-D / 2, 0.0), (D / 2, 0.0), (D / 2, Hb), (-D / 2, Hf)]
        x = s * (W / 2 - t / 2)
        walls.append(extrude(side, x - t / 2, x + t / 2, axes='yzx', paint='brick'))
    dw = 700.0
    walls.append(box(-W / 2, -dw / 2, -D / 2, -D / 2 + t, 0.0, Hf, 'brick'))          # front, either side of the door
    walls.append(box(dw / 2, W / 2, -D / 2, -D / 2 + t, 0.0, Hf, 'brick'))
    walls.append(box(-dw / 2, dw / 2, -D / 2, -D / 2 + t, 1900.0, Hf, 'brick'))         # over the door
    walls.append(box(-dw / 2 - 20.0, dw / 2 + 20.0, -D / 2 - 6.0, -D / 2 + t, 1880.0, 1905.0, 'wood'))   # lintel
    walls.append(box(-W / 2, W / 2, -D / 2, D / 2, 0.0, 40.0, 'concrete'))             # floor
    # brick courses: thin raised lines every 75 mm round the outside
    for z in range(75, int(Hb), 75):
        walls.append(box(-W / 2 - 2.0, W / 2 + 2.0, D / 2, D / 2 + 2.0, z - 3.0, z + 3.0, 'concrete'))
    # the seat: a boarded box across the back with its hole (shown as a dark disc)
    walls.append(box(-W / 2 + t, W / 2 - t, D / 2 - t - 520.0, D / 2 - t, 40.0, 450.0, 'wood'))
    walls.append(cyl((0.0, D / 2 - t - 260.0, 450.0), (0.0, D / 2 - t - 260.0, 452.0), 130.0, n=24, paint='dark'))
    # the roof: slates on a board, overhanging all round
    over = 120.0
    z0f, z0b = Hf + 10.0, Hb + 10.0
    k = (Hf - Hb) / D
    roof = []
    pts = [(-D / 2 - over, Hf + over * k), (D / 2 + over, Hb - over * k), (D / 2 + over, Hb - over * k + 40.0),
           (-D / 2 - over, Hf + over * k + 40.0)]
    roof.append(extrude(pts, -W / 2 - over, W / 2 + over, axes='yzx', paint='slate'))
    for r_ in range(1, 8):                                                               # slate courses
        y = -D / 2 - over + r_ * (D + 2 * over) / 8
        zz = Hf + over * k - (y + D / 2 + over) * k + 40.0
        roof.append(box(-W / 2 - over, W / 2 + over, y - 8.0, y + 8.0, zz - 2.0, zz + 6.0, 'slate'))
    door = [box(-dw / 2 + 10.0, dw / 2 - 10.0, -D / 2 - 30.0, -D / 2 - 5.0, 60.0, 1870.0, 'doorgreen')]
    for zz in (300.0, 1000.0, 1650.0):                                                   # ledges
        door.append(box(-dw / 2 + 30.0, dw / 2 - 30.0, -D / 2 - 5.0, -D / 2 + 15.0, zz - 60.0, zz + 60.0, 'doorgreen'))
    for kk in range(1, 6):
        x = -dw / 2 + 10.0 + kk * (dw - 20.0) / 6
        door.append(box(x - 3.0, x + 3.0, -D / 2 - 34.0, -D / 2 - 29.0, 70.0, 1860.0, 'doorgreen'))
    door.append(box(-dw / 2 + 60.0, -dw / 2 + 180.0, -D / 2 - 38.0, -D / 2 - 30.0, 1460.0, 1490.0, 'iron'))
    door.append(box(-dw / 2 + 60.0, -dw / 2 + 180.0, -D / 2 - 38.0, -D / 2 - 30.0, 400.0, 430.0, 'iron'))
    door.append(box(dw / 2 - 120.0, dw / 2 - 60.0, -D / 2 - 45.0, -D / 2 - 30.0, 1000.0, 1030.0, 'iron'))   # latch
    door.append(box(-dw / 2 + 200.0, dw / 2 - 200.0, -D / 2 - 32.0, -D / 2 - 29.0, 1700.0, 1760.0, 'dark'))  # vent slot
    return [("outside toilet walls (separate)", walls), ("outside toilet roof (separate)", roof),
            ("outside toilet door (separate)", door)]


def wc_pan(v):
    """An old pedestal WC: the china pan on its foot, the outlet at the back, and the wooden seat and lid (a
    separate piece)."""
    out = []
    n = max(28, nr())
    body = solid_turned([(0.0, 150.0), (20.0, 140.0), (200.0, 120.0), (300.0, 170.0), (380.0, 200.0), (390.0, 0.0)], 'china',
                        n=n, sx=1.0, sy=1.3)
    out.append(body)
    out.append(cyl((0.0, 110.0, 265.0), (0.0, 330.0, 240.0), 50.0, n=16, paint='china'))   # outlet, out of the pan (1.8)
    out.append(solid_turned([(390.0, 205.0), (395.0, 160.0), (395.0, 0.0)], 'dark', n=n, sx=1.0, sy=1.3))  # the bowl shown dark
    seat = [solid_turned([(398.0, 215.0), (420.0, 215.0), (420.0, 0.0)], 'wood', n=n, sx=1.0, sy=1.32)]
    seat.append(box(-60.0, 60.0, 260.0, 300.0, 395.0, 425.0, 'brass'))
    return [("WC (separate)", out), ("WC seat (separate)", seat)]


def garden_bench(v):
    """A plain wooden bench: thick slats on two splayed leg frames with a stretcher between - no back."""
    L = max(900.0, float(v.get('bench_l', 1500.0)))
    out = []
    for k in range(3):
        y0 = -200.0 + k * 135.0
        out.append(box(-L / 2, L / 2, y0, y0 + 125.0, 410.0, 450.0, 'wood'))
    for x in (-L / 2 + 180.0, L / 2 - 180.0):
        out.append(box(x - 30.0, x + 30.0, -210.0, 210.0, 360.0, 410.0, 'wood'))            # bearer
        for s in (-1, 1):
            out.append(sweep([(x, s * 190.0, 0.0), (x, s * 150.0, 365.0)], [35.0, 32.0], n=4, paint='wood', phase=math.pi / 4))
        out.append(box(x - 25.0, x + 25.0, -170.0, 170.0, 120.0, 170.0, 'wood'))            # leg rail
    out.append(box(-L / 2 + 180.0, L / 2 - 180.0, -25.0, 25.0, 130.0, 170.0, 'wood'))        # stretcher
    return [("garden bench", out)]


def picnic_table(v):
    """A picnic table: the slatted top with a bench each side, all on two A-frames with cross braces."""
    L = max(1200.0, float(v.get('bench_l', 1800.0)))
    out = []
    for k in range(5):                                                                    # top
        y0 = -380.0 + k * 154.0
        out.append(box(-L / 2, L / 2, y0, y0 + 144.0, 730.0, 770.0, 'wood'))
    for s in (-1, 1):                                                                     # seats
        for k in range(2):
            y0 = s * 600.0 - 125.0 + k * 130.0
            out.append(box(-L / 2, L / 2, y0, y0 + 120.0, 420.0, 460.0, 'wood'))
    for x in (-L / 2 + 250.0, L / 2 - 250.0):
        out.append(box(x - 25.0, x + 25.0, -400.0, 400.0, 680.0, 730.0, 'wood'))           # top bearer
        out.append(box(x - 25.0, x + 25.0, -760.0, 760.0, 370.0, 420.0, 'wood'))           # seat bearer
        for s in (-1, 1):
            out.append(sweep([(x, s * 700.0, 0.0), (x, s * 90.0, 728.0)], [35.0, 35.0], n=4, paint='wood', phase=math.pi / 4))
        out.append(sweep([(x, 0.0, 395.0), (0.0 + (x * 0.25), 0.0, 700.0)], [25.0, 25.0], n=4, paint='wood', phase=math.pi / 4))
    return [("picnic table", out)]


# ---------------------------------------------------------------------------
# Toilets (1.8): the pan shared by the WCs, high and low cisterns, close-coupled, thunderbox, commode,
# chamber pot, station urinals and a site toilet. Front is -y, the wall is behind at +y.
# ---------------------------------------------------------------------------
def _pan(out, n):
    """The china pedestal pan with its outlet at the back and the bowl shown dark."""
    out.append(solid_turned([(0.0, 150.0), (20.0, 140.0), (200.0, 120.0), (300.0, 170.0), (380.0, 200.0), (390.0, 0.0)],
                            'china', n=n, sx=1.0, sy=1.3))
    out.append(cyl((0.0, 110.0, 265.0), (0.0, 330.0, 240.0), 50.0, n=16, paint='china'))            # outlet
    out.append(solid_turned([(390.0, 205.0), (395.0, 160.0), (395.0, 0.0)], 'dark', n=n, sx=1.0, sy=1.3))


def _pan_seat(hinge_y=280.0):
    seat = [solid_turned([(398.0, 215.0), (420.0, 215.0), (420.0, 0.0)], 'wood', n=max(28, nr()), sx=1.0, sy=1.32)]
    seat.append(box(-60.0, 60.0, hinge_y - 20.0, hinge_y + 20.0, 395.0, 425.0, 'brass'))
    return seat


def _pull_chain(v, top, bottom_z):
    """A pull chain hanging from top down to bottom_z, with a china pull on the end."""
    out = [rod([top, (top[0], top[1], bottom_z + 40.0)], 3.0, v, 'brass')]
    out.append(solid_turned([(bottom_z - 50.0, 4.0), (bottom_z - 40.0, 16.0), (bottom_z, 20.0), (bottom_z + 30.0, 12.0),
                             (bottom_z + 45.0, 4.0)], 'china', n=12, at=(top[0], top[1], 0.0)))
    return out


def high_cistern_wc(v):
    """A Victorian high-level WC: the pan, a cast-iron cistern up near the ceiling on brackets, the long flush pipe
    down to the pan and the pull chain."""
    out = []
    n = max(28, nr())
    _pan(out, n)
    zc = 1950.0
    out.append(box(-240.0, 240.0, 250.0, 430.0, zc, zc + 260.0, 'iron'))                   # the cistern
    out.append(box(-255.0, 255.0, 240.0, 440.0, zc + 260.0, zc + 285.0, 'iron'))             # its lid
    for x in (-180.0, 180.0):                                                              # the brackets, to the wall
        out.append(extrude([(250.0, zc + 1.0), (470.0, zc + 1.0), (470.0, zc - 220.0)], x - 12.0, x + 12.0, axes='yzx',
                           paint='iron'))
        out.append(box(x - 30.0, x + 30.0, 455.0, 470.0, zc - 240.0, zc + 20.0, 'iron'))       # wall plate
    out.append(rod([(0.0, 330.0, zc + 10.0), (0.0, 330.0, 560.0), (0.0, 230.0, 372.0)], 22.0, v, 'pipe', bend=120.0))
    out.append(box(230.0, 330.0, 330.0, 350.0, zc + 190.0, zc + 215.0, 'iron'))              # the lever
    out += _pull_chain(v, (310.0, 340.0, zc + 195.0), 1300.0)
    return [("high cistern WC", out), ("WC seat (separate)", _pan_seat())]


def low_cistern_wc(v):
    """A 1930s-50s low-level WC: a china cistern just above the seat, a short flush pipe and a lever handle."""
    out = []
    n = max(28, nr())
    _pan(out, n)
    zc = 900.0
    out.append(rbox(-230.0, 230.0, 250.0, 420.0, zc, zc + 250.0, 15.0, 'china'))
    out.append(rbox(-240.0, 240.0, 240.0, 430.0, zc + 250.0, zc + 275.0, 10.0, 'china'))     # lid
    out.append(rod([(0.0, 330.0, zc + 10.0), (0.0, 330.0, 560.0), (0.0, 230.0, 372.0)], 22.0, v, 'chrome', bend=110.0))
    out.append(cyl((-200.0, 252.0, zc + 200.0), (-200.0, 230.0, zc + 200.0), 14.0, n=12, paint='chrome'))
    out.append(rod([(-200.0, 236.0, zc + 200.0), (-120.0, 232.0, zc + 196.0)], 8.0, v, 'chrome'))    # the lever
    return [("low cistern WC", out), ("WC seat (separate)", _pan_seat())]


def close_coupled_wc(v):
    """A modern close-coupled WC: the cistern sits straight on the back of the pan, with a push button on top."""
    out = []
    n = max(28, nr())
    _pan(out, n)
    out.append(box(-150.0, 150.0, 170.0, 330.0, 300.0, 392.0, 'china'))                     # the neck the cistern sits on
    out.append(rbox(-210.0, 210.0, 300.0, 470.0, 385.0, 780.0, 25.0, 'china'))
    out.append(rbox(-215.0, 215.0, 295.0, 475.0, 780.0, 800.0, 12.0, 'china'))               # lid
    out.append(cyl((0.0, 385.0, 795.0), (0.0, 385.0, 806.0), 28.0, n=16, paint='chrome'))     # the button
    return [("close-coupled WC", out), ("WC seat (separate)", _pan_seat(hinge_y=270.0))]


def thunderbox(v):
    """A thunderbox: the wooden box seat with a hole and a hinged lid (the lid is a separate piece) - army camps,
    huts and the bottom of the garden."""
    W, D, H = 520.0, 460.0, 430.0
    out = []
    t = 20.0
    out.append(box(-W / 2, W / 2, -D / 2, -D / 2 + t, 0.0, H, 'wood'))                       # front
    out.append(box(-W / 2, W / 2, D / 2 - t, D / 2, 0.0, H, 'wood'))                          # back
    for s in (-1, 1):
        out.append(box(s * W / 2 - t * (s > 0), s * W / 2 + t * (s < 0), -D / 2, D / 2, 0.0, H, 'wood'))
    for k in range(1, 4):                                                                 # the boards of the front
        z = H * k / 4
        out.append(box(-W / 2 + 2.0, W / 2 - 2.0, -D / 2 - 3.0, -D / 2 + 1.0, z - 2.0, z + 2.0, 'dark'))
    out.append(box(-W / 2 - 15.0, W / 2 + 15.0, -D / 2 - 15.0, D / 2, H, H + 25.0, 'wood'))  # the seat board
    out.append(slab(ellipse_pts(120.0, 140.0, 24, 0.0, -30.0), H + 24.0, H + 27.0, 'dark'))   # the hole
    for x in (-160.0, 160.0):
        out.append(box(x - 30.0, x + 30.0, D / 2 - 30.0, D / 2 + 4.0, H + 25.0, H + 31.0, 'iron'))    # hinge straps
    lid = [box(-W / 2 - 10.0, W / 2 + 10.0, -D / 2 - 10.0, D / 2 - 35.0, H + 27.0, H + 47.0, 'wood')]
    lid.append(box(-60.0, 60.0, -D / 2 - 10.0, -D / 2 + 40.0, H + 47.0, H + 62.0, 'wood'))  # lifting block
    return [("thunderbox", out), ("thunderbox lid (separate)", lid)]


def commode_chair(v):
    """A Victorian commode chair: a boxed-in seat with a lift-up lid (separate), turned legs, arms and a rail back."""
    W, D = 520.0, 480.0
    zs = 460.0
    out = []
    for x in (-W / 2 + 25.0, W / 2 - 25.0):
        out.append(turned((x, -D / 2 + 25.0, 0.0), (x, -D / 2 + 25.0, zs - 120.0), 24.0, 'leg'))
        out.append(sq((x, D / 2 - 25.0, 0.0), (x, D / 2 - 25.0, 980.0), 44.0))               # back posts
        out.append(sq((x, -D / 2 + 25.0, zs - 125.0), (x, -D / 2 + 25.0, 690.0), 40.0))    # arm posts
        out.append(sq((x, -D / 2 + 5.0, 690.0), (x, D / 2 - 25.0, 690.0), 50.0, 26.0))    # arms
    out.append(box(-W / 2, W / 2, -D / 2, D / 2, zs - 130.0, zs, 'wood'))                    # the box
    out.append(box(-W / 2 + 30.0, W / 2 - 30.0, -D / 2 - 4.0, -D / 2 + 1.0, zs - 110.0, zs - 20.0, 'wood'))   # front panel
    for z in (760.0, 880.0):
        out.append(sq((-W / 2 + 25.0, D / 2 - 25.0, z), (W / 2 - 25.0, D / 2 - 25.0, z), 60.0, 26.0))
    out.append(sq((-W / 2 + 10.0, D / 2 - 25.0, 960.0), (W / 2 - 10.0, D / 2 - 25.0, 960.0), 90.0, 30.0))   # top rail
    lid = [box(-W / 2 + 40.0, W / 2 - 40.0, -D / 2 + 15.0, D / 2 - 55.0, zs, zs + 22.0, 'wood')]
    lid.append(box(-40.0, 40.0, -D / 2 + 15.0, -D / 2 + 45.0, zs + 22.0, zs + 34.0, 'wood'))
    return [("commode chair", out), ("commode lid (separate)", lid)]


def chamber_pot(v):
    """A china chamber pot with its rolled rim and handle."""
    out = [vessel([(0.0, 75.0), (10.0, 85.0), (60.0, 112.0), (110.0, 118.0), (125.0, 112.0), (132.0, 125.0),
                   (140.0, 128.0)], 7.0, 10.0, 'china')]
    out.append(handle_c((118.0, 0.0, 120.0), (114.0, 0.0, 55.0), (1.0, 0.0, 0.0), 32.0, 8.0, 'china'))
    return [("chamber pot", out)]


def urinal_bowls(v):
    """A row of three china urinal bowls on a slate back, with china screens between and the flush pipe along the
    top - the gents on the station."""
    out = [box(-900.0, 900.0, 0.0, 40.0, 0.0, 1500.0, 'slate')]
    n = max(24, nr())
    for x in (-600.0, 0.0, 600.0):
        out.append(solid_turned([(0.0, 60.0), (90.0, 150.0), (260.0, 185.0), (300.0, 190.0), (310.0, 0.0)], 'china', n=n,
                                at=(x, -140.0, 640.0), sx=1.0, sy=0.8))                      # the bowl, its back in the slate
        out.append(rod([(x, -12.0, 1380.0), (x, -12.0, 1150.0), (x, -40.0, 940.0)], 12.0, v, 'chrome'))   # drop to the bowl
        out.append(cyl((x, -140.0, 660.0), (x, -140.0, 560.0), 20.0, n=12, paint='chrome'))   # waste
    for x in (-900.0, -300.0, 300.0, 900.0):                                                   # the screens
        out.append(box(x - 15.0, x + 15.0, -420.0, 1.0, 350.0, 1400.0, 'china'))
    out.append(rod([(-880.0, -12.0, 1380.0), (880.0, -12.0, 1380.0)], 15.0, v, 'chrome'))       # the flush pipe
    return [("urinal bowls", out)]


def slab_urinal(v):
    """A Victorian slab urinal: a tall glazed back slab with cheeks at the ends, the floor channel and the
    sparge pipe along the top."""
    L = 1800.0
    out = [box(-L / 2, L / 2, 0.0, 60.0, 0.0, 1400.0, 'china')]
    for s in (-1, 1):
        out.append(box(s * L / 2 - 40.0 * (s > 0), s * L / 2 + 40.0 * (s < 0), -450.0, 60.0, 0.0, 1450.0, 'china'))
    out.append(box(-L / 2, L / 2, -450.0, 1.0, 0.0, 30.0, 'china'))                          # the step
    out.append(box(-L / 2 + 40.0, L / 2 - 40.0, -200.0, 1.0, 28.0, 34.0, 'dark'))            # the channel
    out.append(rod([(-L / 2 + 40.0, -10.0, 1330.0), (L / 2 - 40.0, -10.0, 1330.0)], 14.0, v, 'pipe'))   # sparge pipe
    for x in (-L / 2 + 200.0, 0.0, L / 2 - 200.0):
        out.append(box(x - 20.0, x + 20.0, -14.0, 1.0, 1310.0, 1350.0, 'pipe'))              # its clips
    return [("slab urinal", out)]


def site_toilet(v):
    """A portable site toilet: the plastic cabin with its door, vents, roof and the vent pipe."""
    W, D, H = 1100.0, 1150.0, 2250.0
    out = [box(-W / 2, W / 2, -D / 2, D / 2, 80.0, H, 'office')]
    out.append(box(-W / 2 - 20.0, W / 2 + 20.0, -D / 2 - 20.0, D / 2 + 20.0, 0.0, 90.0, 'dark'))      # skid base
    out.append(box(-W / 2 - 30.0, W / 2 + 30.0, -D / 2 - 30.0, D / 2 + 30.0, H, H + 60.0, 'white'))   # roof
    out.append(box(-W / 2 + 90.0, W / 2 - 90.0, -D / 2 - 25.0, -D / 2 + 1.0, 150.0, H - 100.0, 'doorgreen'))   # door
    for z in (500.0, H - 400.0):                                                             # hinges
        out.append(box(-W / 2 + 70.0, -W / 2 + 100.0, -D / 2 - 30.0, -D / 2 + 1.0, z, z + 120.0, 'dark'))
    out.append(box(W / 2 - 200.0, W / 2 - 130.0, -D / 2 - 50.0, -D / 2 - 24.0, 1050.0, 1110.0, 'dark'))   # handle
    out.append(box(W / 2 - 230.0, W / 2 - 140.0, -D / 2 - 30.0, -D / 2 - 24.0, 1150.0, 1190.0, 'redpaint'))  # engaged sign
    for s in (-1, 1):
        for k in range(4):                                                                   # vents high on the sides
            z = H - 300.0 + k * 50.0
            out.append(box(s * W / 2 - 4.0 * (s > 0), s * W / 2 + 4.0 * (s < 0), -200.0, 200.0, z, z + 20.0, 'dark'))
    out.append(cyl((W / 2 - 150.0, D / 2 - 150.0, H + 50.0), (W / 2 - 150.0, D / 2 - 150.0, H + 350.0), 45.0, n=16,
                   paint='dark'))                                                            # vent pipe
    out.append(cyl((W / 2 - 150.0, D / 2 - 150.0, H + 340.0), (W / 2 - 150.0, D / 2 - 150.0, H + 380.0), 60.0, n=16,
                   paint='dark'))
    return [("site toilet", out)]


# ---------------------------------------------------------------------------
# Width, depth and height (1.6): the part is stretched to the sizes typed, the stretch going into its middle so
# the ends (feet, handles, wheels, flanges) keep their shape and thickness.
# ---------------------------------------------------------------------------
def groups_bbox(groups):
    lo, hi = [1e18] * 3, [-1e18] * 3
    for _n, sols in groups:
        for so in sols:
            for pts, _pk in so.faces:
                for p in pts:
                    for i in range(3):
                        lo[i] = min(lo[i], p[i])
                        hi[i] = max(hi[i], p[i])
    return lo, hi


def fit_groups(groups, target):
    """target = (width x, depth y, height z) in mm; 0 = leave that way alone."""
    lo, hi = groups_bbox(groups)
    maps = []
    for ax in range(3):
        t = float(target[ax] or 0.0)
        s = hi[ax] - lo[ax]
        if t <= 0.0 or s <= 1e-6 or abs(t - s) < 0.5:
            maps.append(None)
            continue
        c = (lo[ax] + hi[ax]) / 2.0
        half = s / 2.0
        core = 0.5 * half
        delta = t - s
        k = (2 * core + delta) / (2 * core)
        if k < 0.25:
            u = t / s                                   # too much smaller to stretch the middle: scale it all
            maps.append(lambda x, c=c, u=u, lo_=lo[ax], ax=ax: (lo_ + (x - lo_) * u) if ax == 2 else c + (x - c) * u)
            continue
        shift = delta / 2.0 if ax == 2 else 0.0         # the bottom stays where it is

        def m(x, c=c, core=core, k=k, shift=shift):
            d = x - c
            if abs(d) <= core:
                return c + d * k + shift
            sg = 1.0 if d > 0 else -1.0
            return c + sg * (core * k + abs(d) - core) + shift
        maps.append(m)
    if not any(maps):
        return groups

    def fn(p):
        return tuple(maps[i](p[i]) if maps[i] else p[i] for i in range(3))
    return [(n_, [so.mapped(fn) for so in sols]) for n_, sols in groups]


# ---------------------------------------------------------------------------
# The catalogue: (category, [(name, key, builder)])
# ---------------------------------------------------------------------------
CATALOGUE = [
    ("Chairs & seats", [
        ("Windsor chair", 'windsor', lambda v: windsor_chair(v)),
        ("Windsor armchair", 'windsor_arm', lambda v: windsor_chair(v, arms=True)),
        ("Smoker's bow chair", 'smokers', smokers_bow),
        ("Ladder-back chair", 'ladder', ladderback_chair),
        ("Kitchen chair", 'kchair', kitchen_chair),
        ("Balloon-back chair", 'balloon', balloon_back_chair),
        ("Office swivel chair", 'swivel', bankers_chair),
        ("Rocking chair", 'rocker', rocking_chair),
        ("Three-legged stool", 'stool', milking_stool),
        ("High stool", 'highstool', high_stool),
        ("Armchair", 'armchair', club_armchair),
        ("Wing chair", 'wingchair', wing_chair),
        ("1960s armchair", 'arm60s', armchair_1960s),
        ("Settee", 'settee', settee),
        ("Two-seater settee", 'twoseater', two_seater),
        ("Chesterfield sofa", 'chesterfield', chesterfield),
        ("1930s club sofa", 'sofa30s', sofa_1930s),
        ("1960s sofa", 'sofa60s', sofa_1960s),
        ("Deckchair", 'deckchair', deckchair),
        ("Folding chair", 'folding', folding_chair),
    ]),
    ("Tables & desks", [
        ("Kitchen table", 'ktable', kitchen_table),
        ("Dining table", 'dtable', dining_table),
        ("Round tilt-top table", 'roundtable', tilt_top_table),
        ("Pub table", 'pubtable', pub_table),
        ("Gate-leg table", 'gateleg', gateleg_table),
        ("Side table", 'sidetable', side_table),
        ("Pedestal desk", 'desk', pedestal_desk),
        ("Clerk's high desk", 'clerkdesk', clerks_desk),
        ("Washstand", 'washstand', washstand),
    ]),
    ("Station", [
        ("Platform bench", 'bench', platform_bench),
        ("Settle (waiting room)", 'settle', settle),
        ("Platform trolley", 'trolley', luggage_trolley),
        ("Porter's barrow", 'barrow', porters_barrow),
        ("Sack truck", 'sacktruck', sack_truck),
        ("Coffin", 'coffin', lambda v: coffin(v, True)),
        ("Coffin, lid off", 'coffin_open', lambda v: coffin(v, False)),
        ("Milk churn", 'churn', milk_churn),
        ("Trunk", 'trunk', trunk),
        ("Suitcase", 'suitcase', suitcase),
        ("Hamper", 'hamper', hamper),
        ("Weighing machine", 'weigh', penny_scales),
        ("Parcel scales", 'parcelscales', parcel_scales),
        ("Ticket case", 'tickets', ticket_case),
        ("Chocolate machine (old)", 'vending', vending_machine),
        ("Platform ticket machine", 'platticket', platform_ticket_machine),
        ("Cigarette machine", 'cigs', cigarette_machine),
        ("Snack machine (modern)", 'snack', snack_machine),
        ("Drinks machine (modern)", 'drinks', drinks_machine),
        ("Coffee machine", 'coffee', coffee_machine),
        ("Ticket machine (modern)", 'tvm', ticket_machine_modern),
    ]),
    ("Street", [
        ("K2 phone box", 'k2', lambda v: phone_box(v, 'k2')),
        ("K6 phone box", 'k6', lambda v: phone_box(v, 'k6')),
        ("K8 phone box", 'k8', lambda v: phone_box(v, 'k8')),
        ("Phone booth (modern)", 'booth', phone_booth_modern),
        ("Phone hood", 'hood', phone_hood),
        ("Pillar box", 'pillar', lambda v: pillar_box(v, 'round')),
        ("Penfold pillar box", 'penfold', lambda v: pillar_box(v, 'penfold')),
        ("Pillar box (Type C, double)", 'pillarc', lambda v: pillar_box(v, 'typec')),
        ("Pillar box (Type K)", 'pillark', lambda v: pillar_box(v, 'typek')),
        ("Airmail pillar box (blue)", 'airmail', lambda v: pillar_box(v, 'airmail')),
        ("Lamp box (on a post)", 'lampbox', lamp_box),
        ("Wall box", 'wallbox', wall_box),
        ("Litter bin (slatted barrel)", 'bin', bin_barrel),
        ("Litter bin on a post", 'binpole', bin_pole),
        ("Wall litter bin", 'binwall', bin_wall),
        ("Victorian litter bin", 'binvic', bin_victorian),
        ("Wheelie bin", 'wheelie', bin_wheelie),
        ("Platform bin (modern)", 'binplat', bin_platform),
        ("Recycling bins", 'recycle', bin_recycling),
        ("Concrete litter bin", 'binconc', bin_concrete),
        ("Dustbin (galvanised, lid on)", 'dustbin', lambda v: dustbin(v, 'on')),
        ("Dustbin, lid off", 'dustbin_off', lambda v: dustbin(v, 'off')),
        ("Dustbin, no lid", 'dustbin_none', lambda v: dustbin(v, 'none')),
    ]),
    ("Garden", [
        ("Plant pots", 'pots', plant_pots),
        ("Planter", 'planter', planter),
        ("Garden bench", 'gbench', garden_bench),
        ("Picnic table", 'picnic', picnic_table),
        ("Hanging basket", 'basket_hang', hanging_basket),
        ("Wicker basket", 'wicker', wicker_basket),
    ]),
    ("Office", [
        ("Filing cabinet", 'filing', filing_cabinet),
        ("Safe", 'safe', iron_safe),
        ("Bookcase", 'bookcase', bookcase),
        ("Coat stand", 'coatstand', coat_stand),
        ("Typewriter", 'typewriter', typewriter),
        ("Candlestick telephone", 'phone', candlestick_phone),
        ("Desk telephone (1930s)", 'phone30s', desk_phone_30s),
        ("Rotary dial telephone (1960s)", 'phone60s', desk_phone_60s),
        ("Wall telephone (old)", 'phonewall', wall_phone),
        ("Push-button telephone", 'phonepush', pushbutton_phone),
        ("Cordless telephone", 'phonecordless', cordless_phone),
        ("Desk lamp", 'desklamp', desk_lamp),
        ("Waste paper basket", 'basket', waste_basket),
    ]),
    ("Clocks", [
        ("Longcase clock", 'longcase', longcase_clock),
        ("Grandmother clock", 'grandmother', grandmother_clock),
        ("Regulator clock", 'regulator', regulator_clock),
        ("Art Deco floor clock", 'deco', deco_clock),
        ("Bracket clock", 'bracketclock', bracket_clock),
        ("Mantel clock", 'mantelclock', mantel_clock),
        ("Carriage clock", 'carriage', carriage_clock),
        ("Pillar clock", 'pillarclock', pillar_clock),
        ("Station clock", 'stclock', station_clock),
    ]),
    ("Toilets", [
        ("WC (old pedestal)", 'wc', wc_pan),
        ("High cistern WC (Victorian, pull chain)", 'wc_high', high_cistern_wc),
        ("Low cistern WC (1930s-50s)", 'wc_low', low_cistern_wc),
        ("Close-coupled WC (modern)", 'wc_close', close_coupled_wc),
        ("Thunderbox", 'thunderbox', thunderbox),
        ("Commode chair", 'commode', commode_chair),
        ("Chamber pot", 'chamberpot', chamber_pot),
        ("Urinal bowls (station gents)", 'urinals', urinal_bowls),
        ("Slab urinal (Victorian)", 'slaburinal', slab_urinal),
        ("Outside toilet (privy)", 'privy', privy),
        ("Site toilet (portable)", 'sitetoilet', site_toilet),
    ]),
    ("House", [
        ("Dresser", 'dresser', welsh_dresser),
        ("Chest of drawers", 'chest', chest_of_drawers),
        ("Wardrobe", 'wardrobe', wardrobe),
        ("Bedstead", 'bed', iron_bed),
        ("Sideboard", 'sideboard', sideboard),
        ("Kitchen range", 'range', kitchen_range),
        ("Belfast sink", 'sink', belfast_sink),
        ("Mangle", 'mangle', mangle),
        ("Tin bath", 'tinbath', tin_bath),
        ("Upright piano", 'piano', upright_piano),
        ("Dolly tub", 'dolly', dolly_tub),
        ("Coal scuttle", 'scuttle', coal_scuttle),
    ]),
    ("Kitchen & table", [
        ("Saucepans", 'saucepans', saucepans),
        ("Frying pan", 'fryingpan', frying_pan),
        ("Cooking pot", 'stewpot', stew_pot),
        ("Kettle", 'kettle', kettle),
        ("Teapot", 'teapot', teapot),
        ("Cup and saucer", 'cup', cup_and_saucer),
        ("Plates", 'plates', plate_stack),
        ("Knife, fork and spoon", 'cutlery', cutlery),
        ("Place setting", 'setting', place_setting),
        ("Jug", 'jug', milk_jug),
        ("Mixing bowl", 'bowl', mixing_bowl),
        ("Tea tray", 'teatray', tea_tray),
        ("Kitchen scales", 'kscales', kitchen_scales),
        ("Bread bin", 'breadbin', bread_bin),
        ("Tea, sugar and flour tins", 'tins', canisters),
        ("Oil lamp", 'oillamp', oil_lamp),
        ("Candlestick", 'candle', candlestick),
        ("Milk bottles", 'milkbottles', milk_bottles),
    ]),
    ("Bottles & groceries", [(n, 'b_' + k, make_bottle(k)) for n, k in BOTTLES] + [
        ("Beer crate (or milk crate)", 'crate', beer_crate),
        ("Food tins", 'foodtins', tins),
        ("Cartons and packets", 'cartons', cartons),
        ("Biscuit tin", 'biscuit', biscuit_tin),
        ("Sacks", 'sacks', sacks),
        ("Shop shelf (full)", 'shopshelf', shop_shelf),
    ]),
]
PARTS = [(n, k) for _cat, items in CATALOGUE for n, k, _f in items]
PART_CAT = {k: cat for cat, items in CATALOGUE for _n, k, _f in items}
PART_NAMES = {k: n for n, k in PARTS}
BUILDERS = {k: f for _cat, items in CATALOGUE for _n, k, f in items}
MY_FOLDER = ""            # one folder of my own models, shared with 3D Industrial & Yard
MY_PAINT = 'mymodel'
PACK_PLUGIN = 'fur'          # which of the ready-made models are this plugin's


def _my_item(name, key):
    return (name, key, lambda v, k=key: (pack_groups if k.startswith('pk:') else my_model_groups)(k, v))


def _my_refresh_extra():
    BUILDERS.clear()
    BUILDERS.update({k: f for _cat, items in CATALOGUE for _n, k, f in items})





# ---------------------------------------------------------------------------
# My own models: STL files kept in a private folder (Documents / IngeTrazo / My models / <this plugin>) show in
# the catalogue under "My own models", to preview and add like the plugin's own parts. They stay on this
# computer: they are never part of the plugin file.
# ---------------------------------------------------------------------------
MY_CAT = "My own models"
MY_SCALES = [("1:80", 80.0), ("1:76 (OO)", 76.0), ("1:87 (HO)", 87.0), ("1:148 (N)", 148.0), ("1:120 (TT)", 120.0),
             ("1:43.5 (O)", 43.5), ("1:48", 48.0), ("1:32 (gauge 1)", 32.0), ("1:24", 24.0), ("1:12 (doll's house)", 12.0),
             ("Full size", 1.0)]
_MY_MESH = {}            # file -> (mtime, vertices, triangles)


def my_models_dir():
    import os
    docs = None
    try:
        from PySide6.QtCore import QStandardPaths
        docs = QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation)
    except Exception:
        pass
    if not docs:
        docs = os.path.join(os.path.expanduser("~"), "Documents")
    return os.path.join(docs, "IngeTrazo", "My models", MY_FOLDER)


def _my_index_path():
    import os
    return os.path.join(my_models_dir(), "models.json")


def my_models_index():
    """{file name: {'name': shown name, 'scale': the scale the file is made at}} for every STL in the folder."""
    import os
    import json
    d = my_models_dir()
    try:
        files = sorted(f for f in os.listdir(d) if f.lower().endswith('.stl'))
    except Exception:
        return {}
    try:
        with open(_my_index_path(), encoding='utf-8') as fh:
            idx = json.load(fh)
    except Exception:
        idx = {}
    out = {}
    for f in files:
        e = idx.get(f) or {}
        nm = e.get('name') or os.path.splitext(f)[0].replace('_', ' ').strip()
        try:
            sc = float(e.get('scale', 76.0))
        except Exception:
            sc = 76.0
        out[f] = {'name': nm, 'scale': sc if sc > 0 else 76.0}
        try:
            if float(e.get('litres', 0) or 0) > 0:
                out[f]['litres'] = float(e['litres'])
        except Exception:
            pass
    return out


def save_my_models_index(idx):
    import os
    import json
    os.makedirs(my_models_dir(), exist_ok=True)
    with open(_my_index_path(), 'w', encoding='utf-8') as fh:
        json.dump(idx, fh, indent=1)


def refresh_my_models():
    """Puts the files in the folder into the catalogue (CATALOGUE, PARTS, PART_CAT and PART_NAMES are changed
    in place, so everything that uses them sees the change)."""
    for i in range(len(CATALOGUE) - 1, -1, -1):
        if CATALOGUE[i][0] == MY_CAT:
            del CATALOGUE[i]
    idx = my_models_index()
    items = [_my_item(idx[f]['name'], 'my:' + f) for f in idx]
    if items:
        CATALOGUE.append((MY_CAT, items))
    PARTS[:] = [(it[0], it[1]) for _c, its in CATALOGUE for it in its]
    PART_CAT.clear()
    PART_CAT.update({it[1]: c for c, its in CATALOGUE for it in its})
    PART_NAMES.clear()
    PART_NAMES.update({k: n for n, k in PARTS})
    extra = globals().get('_my_refresh_extra')
    if extra:
        extra()


def _read_stl(path):
    """(vertices, triangles) from an STL file (binary or text), the corners shared."""
    import struct
    with open(path, 'rb') as fh:
        data = fh.read()
    tris = []
    binary = False
    if len(data) >= 84:
        n = struct.unpack('<I', data[80:84])[0]
        binary = (84 + n * 50 == len(data))
    if binary:
        for i in range(n):
            o = 84 + i * 50 + 12
            tris.append(struct.unpack('<9f', data[o:o + 36]))
    else:
        cur = []
        for line in data.decode('utf-8', 'ignore').splitlines():
            t = line.strip().split()
            if t and t[0] == 'vertex' and len(t) >= 4:
                cur += [float(t[1]), float(t[2]), float(t[3])]
                if len(cur) == 9:
                    tris.append(tuple(cur))
                    cur = []
    verts, look, out = [], {}, []
    for t in tris:
        ix = []
        for j in range(3):
            p = (t[3 * j], t[3 * j + 1], t[3 * j + 2])
            k = (round(p[0], 5), round(p[1], 5), round(p[2], 5))
            if k not in look:
                look[k] = len(verts)
                verts.append(p)
            ix.append(look[k])
        if ix[0] != ix[1] and ix[1] != ix[2] and ix[0] != ix[2]:
            out.append(tuple(ix))
    return verts, _drop_crumbs(verts, out)


def _drop_crumbs(verts, tris):
    """Leaves out stray specks (tiny loose slivers) that some STL exports carry; real loose parts (spokes,
    a lid) stay."""
    par = list(range(len(verts)))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for a, b, c in tris:
        ra = find(a)
        rb = find(b)
        if rb != ra:
            par[rb] = ra
        rc = find(c)
        if rc != ra:
            par[rc] = ra
    lo, hi = {}, {}
    for v_i in range(len(verts)):
        r = find(v_i)
        p = verts[v_i]
        if r not in lo:
            lo[r], hi[r] = list(p), list(p)
        else:
            l_, h_ = lo[r], hi[r]
            for i in range(3):
                if p[i] < l_[i]:
                    l_[i] = p[i]
                if p[i] > h_[i]:
                    h_[i] = p[i]
    if len(lo) < 2:
        return tris
    allo = [min(l_[i] for l_ in lo.values()) for i in range(3)]
    alhi = [max(h_[i] for h_ in hi.values()) for i in range(3)]
    whole = sum((alhi[i] - allo[i]) ** 2 for i in range(3)) ** 0.5
    keep = {r for r in lo if sum((hi[r][i] - lo[r][i]) ** 2 for i in range(3)) ** 0.5 >= whole * 0.012}
    return [t for t in tris if find(t[0]) in keep]


def _my_mesh(f):
    import os
    path = os.path.join(my_models_dir(), f)
    mt = os.path.getmtime(path)
    m = _MY_MESH.get(f)
    if m is None or m[0] != mt:
        verts, tris = _read_stl(path)
        m = (mt, verts, tris)
        _MY_MESH[f] = m
    return m


def my_model_groups(kind, v):
    """One of my own models at full size: the file times its scale, standing on the ground in the middle."""
    f = kind[3:]
    idx = my_models_index()
    e = idx.get(f, {'name': f, 'scale': 76.0})
    _mt, verts, tris = _my_mesh(f)
    if not tris:
        raise RuntimeError("Nothing could be read from %s." % f)
    sc = e['scale']
    lo = [min(p[i] for p in verts) for i in range(3)]
    hi = [max(p[i] for p in verts) for i in range(3)]
    cx, cy = (lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0
    t = [float(v.get('fit_w', 0.0) or 0.0), float(v.get('fit_d', 0.0) or 0.0), float(v.get('fit_h', 0.0) or 0.0)]
    nat = [(hi[i] - lo[i]) * sc for i in range(3)]
    ks = [sc, sc, sc]
    given = [i for i in range(3) if t[i] > 0 and nat[i] > 1e-6 and abs(t[i] - nat[i]) >= 0.5]
    if len(given) == 1:                         # one size typed: the whole model grows to it, keeping its shape
        ks = [sc * t[given[0]] / nat[given[0]]] * 3
    else:
        for i in given:
            ks[i] = sc * t[i] / nat[i]
    key = (f, _mt, tuple(round(k_, 6) for k_ in ks), e['name'])
    hit = _MY_BUILT.get(key)
    if hit is None:
        pts = [((p[0] - cx) * ks[0], (p[1] - cy) * ks[1], (p[2] - lo[2]) * ks[2]) for p in verts]
        sol = Solid(MY_PAINT)
        sol.faces = [([pts[a], pts[b], pts[c]], MY_PAINT) for a, b, c in tris]
        sol._my = True
        hit = [("%s (one piece)" % e['name'], [sol])]
        if len(_MY_BUILT) > 6:
            _MY_BUILT.clear()
        _MY_BUILT[key] = hit
    return [(n_, list(ss)) for n_, ss in hit]


_MY_BUILT = {}
_MY_DRAWN = {}


def my_render_cache():
    """The pictures of my own models (they can be big - a bike of 400,000 faces) are worked out once and kept,
    so the Preview stays quick."""
    g = globals()
    st0, zb0 = g['scene_tris'], g['zbuffer_image']
    if getattr(st0, '_my_cached', False):
        return

    def scene_tris(groups, paints):
        sols = [so for _n, ss in groups for so in ss]
        if not sols or not all(getattr(so, '_my', False) for so in sols):
            return st0(groups, paints)
        rgb = (paints or {}).get(MY_PAINT, (None, None))[1]
        key = ('t', tuple(id(so) for so in sols), tuple(g.get('VIEW', ())), rgb)
        if key not in _MY_DRAWN:
            if len(_MY_DRAWN) > 12:
                _MY_DRAWN.clear()
            _MY_DRAWN[key] = (st0(groups, paints), sols)
        return _MY_DRAWN[key][0]

    def zbuffer_image(tris, W, H, *a, **kw):
        if tris is None or not any(k_[0] == 't' and v_[0] is tris for k_, v_ in list(_MY_DRAWN.items())):
            return zb0(tris, W, H, *a, **kw)
        key = ('z', id(tris), W, H, a, tuple(sorted(kw.items())))
        if key not in _MY_DRAWN:
            _MY_DRAWN[key] = (zb0(tris, W, H, *a, **kw), tris)
        return _MY_DRAWN[key][0]
    scene_tris._my_cached = True
    g['scene_tris'] = scene_tris
    g['zbuffer_image'] = zbuffer_image

    pt0 = g.get('part_thumbnail')
    if pt0 is not None:
        def part_thumbnail(kind, v, size=96):
            if not str(kind).startswith(('my:', 'pk:')):
                return pt0(kind, v, size)
            import os
            from PySide6.QtGui import QPixmap
            if kind.startswith('pk:'):
                src = os.path.join(pack_dir(), kind[3:] + ".ed3m")
                png = os.path.join(my_models_dir(), ".pictures", "ready-made %s.%d.png" % (kind[3:], size))
            else:
                src = os.path.join(my_models_dir(), kind[3:])
                png = os.path.join(my_models_dir(), ".pictures", "%s.%d.png" % (kind[3:], size))
            try:
                if os.path.getmtime(png) >= os.path.getmtime(src):
                    pm = QPixmap(png)
                    if not pm.isNull():
                        return pm
            except Exception:
                pass
            pm = pt0(kind, v, size)
            try:
                os.makedirs(os.path.dirname(png), exist_ok=True)
                pm.save(png, "PNG")
            except Exception:
                pass
            return pm
        g['part_thumbnail'] = part_thumbnail


def my_natural_size(kind):
    f = kind[3:]
    e = my_models_index().get(f, {'scale': 76.0})
    _mt, verts, _t = _my_mesh(f)
    return tuple((max(p[i] for p in verts) - min(p[i] for p in verts)) * e['scale'] for i in range(3))


def add_my_model(parent):
    """Asks for an STL file, its name and the scale it was made at, and puts a copy in the My models folder.
    Returns the new part's key, or None."""
    import os
    import shutil
    from PySide6.QtWidgets import QFileDialog, QInputDialog
    path, _f = QFileDialog.getOpenFileName(parent, "Add one of my models", os.path.expanduser("~"),
                                           "3D print files (*.stl)")
    if not path:
        return None
    base = os.path.basename(path)
    name, ok = QInputDialog.getText(parent, "Add one of my models", "Name in the catalogue:",
                                    text=os.path.splitext(base)[0].replace('_', ' ').strip())
    if not ok or not name.strip():
        return None
    labels = [l for l, _s in MY_SCALES]
    lab, ok = QInputDialog.getItem(parent, "Add one of my models", "What scale is the file made at?\n"
                                   "(as it would print - 1 in the file = 1 mm printed)", labels, 1, False)
    if not ok:
        return None
    sc = dict(MY_SCALES)[lab]
    d = my_models_dir()
    os.makedirs(d, exist_ok=True)
    dest = os.path.join(d, base)
    if os.path.abspath(path) != os.path.abspath(dest):
        shutil.copyfile(path, dest)
    idx = my_models_index()
    idx[base] = {'name': name.strip(), 'scale': sc}
    save_my_models_index(idx)
    refresh_my_models()
    return 'my:' + base


def set_my_scale(kind, scale):
    idx = my_models_index()
    f = kind[3:]
    if f in idx:
        old = idx[f]['scale']
        idx[f]['scale'] = float(scale)
        if idx[f].get('litres') and old > 0:
            idx[f]['litres'] = idx[f]['litres'] * (float(scale) / old) ** 3
        save_my_models_index(idx)


def open_my_models_folder():
    import os
    d = my_models_dir()
    os.makedirs(d, exist_ok=True)
    try:
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtCore import QUrl
        QDesktopServices.openUrl(QUrl.fromLocalFile(d))
    except Exception:
        pass


# ---- the window's part of it: buttons under the catalogue, and the scale of the model picked
def my_controls(dlg, layout):
    from PySide6.QtWidgets import QHBoxLayout, QPushButton, QComboBox, QLabel, QWidget
    row = QHBoxLayout()
    b_add = QPushButton("Add one of my models...")
    b_add.setToolTip("Puts one of your own STL files into the catalogue, under '%s' - to preview and add like "
                     "the rest. It's copied into your own folder on this computer (never into the plugin)." % MY_CAT)
    b_add.clicked.connect(lambda: my_add_clicked(dlg))
    b_dir = QPushButton("Folder")
    b_dir.setToolTip("Opens your models folder. STL files put straight in there show up next time the window "
                     "opens (set their scale below).")
    b_dir.clicked.connect(open_my_models_folder)
    row.addWidget(b_add, 1)
    row.addWidget(b_dir)
    layout.addLayout(row)
    w = QWidget()
    r2 = QHBoxLayout(w)
    r2.setContentsMargins(0, 0, 0, 0)
    r2.addWidget(QLabel("File made at"))
    cb = QComboBox()
    for lab, s in MY_SCALES:
        cb.addItem(lab, s)
    cb.setToolTip("The scale this model's file is made at (1 in the file = 1 mm printed), so it comes in at "
                  "full size like everything else. Change it if it comes in too big or too small.")
    r2.addWidget(cb, 1)
    layout.addWidget(w)
    dlg._my_scale_box, dlg._my_scale_cb = w, cb
    w.setVisible(False)
    cb.currentIndexChanged.connect(lambda _i: my_scale_changed(dlg))
    from PySide6.QtWidgets import QDoubleSpinBox
    wl = QWidget()
    r3 = QHBoxLayout(wl)
    r3.setContentsMargins(0, 0, 0, 0)
    r3.addWidget(QLabel("Holds"))
    sl = QDoubleSpinBox()
    sl.setRange(0.1, 100000.0)
    sl.setDecimals(1)
    sl.setSuffix(" litres")
    sl.setKeyboardTracking(False)
    sl.setToolTip("Make it to hold this many litres - it grows or shrinks all over, keeping its shape.")
    r3.addWidget(sl, 1)
    layout.addWidget(wl)
    wl.setVisible(False)
    dlg._my_litre_box, dlg._my_litre_sp = wl, sl
    sl.valueChanged.connect(lambda _v: my_litres_changed(dlg))


def my_show_scale(dlg, kind):
    box_, cb = getattr(dlg, '_my_scale_box', None), getattr(dlg, '_my_scale_cb', None)
    if box_ is None:
        return
    dlg._my_kind = kind
    mine = bool(kind) and str(kind).startswith('my:')
    box_.setVisible(mine)
    if mine:
        sc = my_models_index().get(kind[3:], {}).get('scale', 76.0)
        cb.blockSignals(True)
        i = cb.findData(sc)
        if i < 0:
            cb.addItem("1:%g" % sc, sc)
            i = cb.count() - 1
        cb.setCurrentIndex(i)
        cb.blockSignals(False)
    my_show_litres(dlg)


def _my_fit_spins(dlg):
    return [dlg.sp[k_][0] for k_ in ('fit_w', 'fit_d', 'fit_h')]


def my_show_litres(dlg):
    """Shows how many litres the model holds at the size it's set to (if it's known what it holds)."""
    wl, sl = getattr(dlg, '_my_litre_box', None), getattr(dlg, '_my_litre_sp', None)
    k = getattr(dlg, '_my_kind', None)
    if wl is None:
        return
    L0 = model_entry(k).get('litres')
    wl.setVisible(bool(L0))
    if not L0:
        return
    try:
        nat = model_natural_size(k)
        h = _my_fit_spins(dlg)[2].value()
        r = (h / nat[2]) if nat[2] > 0 and h > 0 else 1.0
    except Exception:
        r = 1.0
    sl.blockSignals(True)
    sl.setValue(round(L0 * r ** 3, 1))
    sl.blockSignals(False)


def my_litres_changed(dlg):
    k = getattr(dlg, '_my_kind', None)
    L0 = model_entry(k).get('litres')
    if not L0:
        return
    r = (dlg._my_litre_sp.value() / L0) ** (1.0 / 3.0)
    nat = model_natural_size(k)
    was = dlg._busy
    dlg._busy = True
    try:
        for sp_, n_ in zip(_my_fit_spins(dlg), nat):
            sp_.setValue(round(n_ * r))
    finally:
        dlg._busy = was
    dlg.changed()


def my_scale_changed(dlg):
    k = getattr(dlg, '_my_kind', None)
    if not k or not str(k).startswith('my:'):
        return
    set_my_scale(k, dlg._my_scale_cb.currentData())
    my_after_change(dlg, k)


def my_after_change(dlg, k, relist=False):
    dlg._my_after_change(k, relist)


def my_add_clicked(dlg):
    try:
        k = add_my_model(dlg)
    except Exception as e:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't add it:\n%s" % e)
        return
    if k:
        my_after_change(dlg, k, relist=True)


# ---------------------------------------------------------------------------
# Ready-made models that come with the plugin (the ed3d_models folder beside it): each a full mesh for the
# model and a lighter one for the Preview and the catalogue pictures, so the window stays quick.
# ---------------------------------------------------------------------------
_PACK = {}
_PACK_MESH = {}
_PACK_FULL = [False]


def pack_dir():
    import os
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except Exception:
        here = "."
    return os.path.join(here, "ed3d_models")


def load_pack():
    """Puts the ready-made models into their places in the catalogue (once)."""
    import os
    import json
    if _PACK:
        return
    try:
        with open(os.path.join(pack_dir(), "models.json"), encoding='utf-8') as fh:
            idx = json.load(fh)
    except Exception:
        return
    for pid, e in idx.items():
        if e.get('plugin') != PACK_PLUGIN:
            continue
        _PACK[pid] = e
        key = 'pk:' + pid
        cat = e.get('cat') or "Ready-made models"
        for c, items in CATALOGUE:
            if c == cat:
                items.append(_my_item(e['name'], key))
                break
        else:
            pos = len(CATALOGUE)
            for i, (c, _its) in enumerate(CATALOGUE):
                if c == MY_CAT:
                    pos = i
                    break
            CATALOGUE.insert(pos, (cat, [_my_item(e['name'], key)]))


def _pack_mesh(pid, full):
    import os
    import zlib
    import struct
    from array import array
    m = _PACK_MESH.get(pid)
    if m is None:
        with open(os.path.join(pack_dir(), pid + ".ed3m"), 'rb') as fh:
            raw = fh.read()
        blob = zlib.decompress(raw[4:])
        n = struct.unpack('<I', blob[:4])[0]
        import json
        h = json.loads(blob[4:4 + n].decode('utf-8'))
        o = 4 + n
        parts = []
        for nv, nf in ((h['nv'], h['nf']), (h['pv'], h['pf'])):
            fv = array('f')
            fv.frombytes(blob[o:o + nv * 12])
            o += nv * 12
            ft = array('I')
            ft.frombytes(blob[o:o + nf * 12])
            o += nf * 12
            verts = [(fv[3 * i], fv[3 * i + 1], fv[3 * i + 2]) for i in range(nv)]
            tris = [(ft[3 * i], ft[3 * i + 1], ft[3 * i + 2]) for i in range(nf)]
            parts.append((verts, tris))
        m = parts
        _PACK_MESH[pid] = m
    return m[0] if full else m[1]


def pack_groups(kind, v):
    pid = kind[3:]
    e = _PACK.get(pid) or {'name': pid, 'size': [1, 1, 1]}
    full = bool(_PACK_FULL[0])
    verts, tris = _pack_mesh(pid, full)
    nat = e['size']
    t = [float(v.get('fit_w', 0.0) or 0.0), float(v.get('fit_d', 0.0) or 0.0), float(v.get('fit_h', 0.0) or 0.0)]
    ks = [1.0, 1.0, 1.0]
    given = [i for i in range(3) if t[i] > 0 and nat[i] > 1e-6 and abs(t[i] - nat[i]) >= 0.5]
    if len(given) == 1:
        ks = [t[given[0]] / nat[given[0]]] * 3
    else:
        for i in given:
            ks[i] = t[i] / nat[i]
    key = ('pk', pid, full, tuple(round(k_, 6) for k_ in ks))
    hit = _MY_BUILT.get(key)
    if hit is None:
        pts = [(p[0] * ks[0], p[1] * ks[1], p[2] * ks[2]) for p in verts]
        sol = Solid(MY_PAINT)
        sol.faces = [([pts[a], pts[b], pts[c]], MY_PAINT) for a, b, c in tris]
        sol._my = True
        hit = [("%s (one piece)" % e['name'], [sol])]
        if len(_MY_BUILT) > 8:
            _MY_BUILT.clear()
        _MY_BUILT[key] = hit
    return [(n_, list(ss)) for n_, ss in hit]


def model_entry(kind):
    """What's known about one of the models (mine or ready-made): name, litres..."""
    k = str(kind or '')
    if k.startswith('pk:'):
        return _PACK.get(k[3:], {})
    if k.startswith('my:'):
        return my_models_index().get(k[3:], {})
    return {}


def model_natural_size(kind):
    if str(kind).startswith('pk:'):
        return tuple(_PACK.get(kind[3:], {}).get('size', (1.0, 1.0, 1.0)))
    return my_natural_size(kind)


def full_meshes(fn):
    """Runs fn with the ready-made models at full detail (for the model itself, not the Preview)."""
    def run(*a, **k):
        _PACK_FULL[0] = True
        try:
            return fn(*a, **k)
        finally:
            _PACK_FULL[0] = False
    return run


try:
    refresh_my_models()
except Exception as _e:
    print("My own models: %s" % _e)
TABLES = ('ktable', 'dtable', 'roundtable', 'pubtable', 'gateleg')
CHAIR_KINDS = [("Windsor chair", 'windsor'), ("Smoker's bow chair", 'smokers'), ("Ladder-back chair", 'ladder'),
               ("Kitchen chair", 'kchair'), ("Balloon-back chair", 'balloon'), ("Three-legged stool", 'stool')]
# common scales, for the Key
KEY_SCALES = [("1:12  doll's house", 12.0), ("1:24  doll's house (half)", 24.0), ("1:32  gauge 1", 32.0),
              ("1:43.5  O gauge (UK)", 43.5), ("1:48  O gauge (USA)", 48.0), ("1:76  OO", 76.0), ("1:80  1:80", 80.0),
              ("1:87  HO", 87.0), ("1:148  N (UK)", 148.0), ("1:160  N", 160.0)]

DEFAULTS = {
    'part': 'windsor', 'wood': 'oak', 'fabric': 'green', 'ironwork': 'black', 'china': 'white', 'pans': 'alu',
    'office_col': 'green', 'size_pct': 100.0, 'bench_l': 1800.0, 'plates': 6.0, 'fill': True,
    'chairs': False, 'n_chairs': 4.0, 'chair_kind': 'windsor', 'paint': True, 'min_rod': 0.0, 'sides': 16, 'smooth': 1.0,
    'one_group': True, 'separate': True, 'min_wall': 0.0, 'fit_w': 0.0, 'fit_d': 0.0, 'fit_h': 0.0,
    'how_full': 75.0, 'empty_shelves': 1.0, 'seed': 1.0, 'clock_faces': 2, 'clock_mount': 'wall', 'clock_style': 'victorian',
    'clock_numbers': 'roman', 'clock_dial_col': 'white', 'crown': 'edward', 'phone_glass': 'in', 'piece_sep': {}, 'cypher': 'EIIR', 'bin_pair': False,
    'ludlow': False, 'crate_milk': False, 'planter_concrete': False,
}

BUILTIN_PRESETS = {
    "Farmhouse kitchen (pine, cream china)": dict(wood='pine', fabric='green', ironwork='black', china='cream',
                                                  pans='copper', chair_kind='windsor'),
    "Victorian parlour (mahogany, red velvet)": dict(wood='mahogany', fabric='red', ironwork='black', china='white',
                                                     chair_kind='balloon'),
    "Station - dark green and cream": dict(wood='brown', fabric='moquette', ironwork='green', china='white',
                                           office_col='green', chair_kind='smokers'),
    "Station - maroon": dict(wood='oak', fabric='moquette', ironwork='maroon', china='white', chair_kind='smokers'),
    "Office (oak, grey steel)": dict(wood='oak', fabric='leather', ironwork='black', office_col='grey',
                                     chair_kind='smokers'),
    "OO gauge - thickened to print": dict(min_rod=40.0, min_wall=40.0, sides=12),
    "O gauge - thickened to print": dict(min_rod=20.0, min_wall=20.0, sides=16),
    "Doll's house 1:12 - fine detail": dict(min_rod=0.0, min_wall=0.0, sides=24),
}

INFO_TEXT = (
    "<b>Pick</b> something from the pictures on the left (the drop-down above them shows one kind at a time) - it "
    "shows in the <b>Preview</b>. <b>Add the part</b> puts it in the model: at the start of a selected line, "
    "pointing along it, or else at the middle of the model.<br>"
    "Everything is built <b>full size</b> (real mm) - in Scale Studio pick your scale: 1:12 for a doll's house, "
    "1:43.5 or 1:48 for O, 1:76 for OO and so on. The <b>Key</b> tab shows how big the item comes out at each "
    "scale.<br>"
    "<b>Thin parts</b>: chair spindles, cutlery and the like are only a few mm thick in real life. For small "
    "scales put a figure in <b>Thicken thin parts</b> (Print page) - about 40 mm (real) gives 0.5 mm at 1:76.<br>"
    "Each item is one group with '(one piece)' in its name, so it prints as one piece; nothing is left floating. "
    "A table with chairs round it is a group holding the table and each chair (each its own piece).<br>"
)

EDDY_TIPS = {
    "Wood": "The wood (or paint) for anything wooden: chairs, tables, cupboards, handles.",
    "Upholstery": "The cloth or leather for stuffed seats, armchairs, settees and the bed cover.",
    "Ironwork": "The colour of cast iron and painted iron: bench ends, trolleys, the bedstead, pub table base, "
                "scales, the station clock.",
    "China": "Cups, saucers, plates, jugs, the washstand set, the Belfast sink.",
    "Pans": "Saucepans and the kettle.",
    "Office steel": "Filing cabinets.",
    "Size": "Makes the item bigger or smaller than its usual real size (100% = as it comes).",
    "Bench / settle length": "How long the platform bench or the settle is. Long benches get a middle iron end.",
    "Plates in the stack": "How many dinner plates in the Plates stack.",
    "Fill it (books on the shelves, plates on the dresser)": "Ticked, the bookcase is filled with books and the "
                                                             "dresser with plates. Untick for an empty one.",
    "Chairs round the tables": "Ticked, the kitchen, dining, round, pub and gate-leg tables come with chairs set "
                               "round them (each chair its own piece).",
    "Number of chairs": "How many chairs round a table.",
    "Chairs": "Which chair goes round the tables.",
    "Paint the parts": "Gives the faces their colours (a material for each).",
    "Thicken thin parts to at least": "The thinnest a rod, spindle, handle or knife may be (real mm). 0 = as real. "
                                      "Try 40 for OO, 20 for O, 0 for 1:12.",
    "Roundness": "How many flat sides round things have. More is rounder but heavier for IngeTrazo.",
    "Add the part": "Puts the item you've picked into the model as one group.",
    "Info": "How to use it, and what the last build came out like.",
    "Open at the last page used": "Ticked, the window opens at the page you had open last time.",
}


def _pick(lst, key, default):
    for lab, k, rgb in lst:
        if k == key:
            return rgb
    return default


def run_paints(v):
    out = dict(PAINT)
    out['wood'] = ("Wood", _pick(WOODS, v.get('wood'), PAINT['wood'][1]))
    out['fabric'] = ("Upholstery", _pick(FABRICS, v.get('fabric'), PAINT['fabric'][1]))
    out['iron'] = ("Ironwork", _pick(IRONS, v.get('ironwork'), PAINT['iron'][1]))
    out['china'] = ("China", _pick(CHINAS, v.get('china'), PAINT['china'][1]))
    out['pan'] = ("Pans", _pick(PANS, v.get('pans'), PAINT['pan'][1]))
    out['office'] = ("Office steel", _pick(OFFICES, v.get('office_col'), PAINT['office'][1]))
    return out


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


def _build_raw(kind, v):
    s = max(0.1, float(v.get('size_pct', 100.0)) / 100.0)
    THICK[0] = max(0.0, float(v.get('min_rod', 0.0))) / 2.0 / s
    WALL[0] = max(0.0, float(v.get('min_wall', 0.0))) / s
    SIDES[0] = max(8, int(v.get('sides', 16)))
    SMOOTH[0] = float(v.get('smooth', 1.0))
    f = BUILDERS.get(kind) or BUILDERS['windsor']
    groups = f(v)
    if kind not in ('stclock', 'vending', 'platticket', 'cigs', 'regulator', 'wallbox', 'binwall', 'basket_hang'):
        lo, _hi = _bbox(groups)
        if abs(lo[2]) > 1e-6:
            groups = [(n_, moved(sols, (0.0, 0.0, -lo[2]))) for n_, sols in groups]
    if kind in TABLES and v.get('chairs'):
        lo, hi = _bbox(groups)
        n = max(1, int(v.get('n_chairs', 4)))
        ck = v.get('chair_kind', 'windsor')
        chair = BUILDERS.get(ck, BUILDERS['windsor'])(v)
        chair_sols = [so for _n, ss in chair for so in ss]
        clo, chi = _bbox(chair)
        cy = (chi[1] - clo[1]) / 2.0
        Lx, Ly = (hi[0] - lo[0]) / 2.0, (hi[1] - lo[1]) / 2.0
        spots = []
        if kind in ('roundtable', 'pubtable', 'gateleg') or n <= 2:
            R = max(Lx, Ly) * (0.95 if kind == 'gateleg' else 1.0) + cy * 0.55
            for k in range(n):
                a = -math.pi / 2 + 2 * math.pi * k / n
                spots.append((R * math.cos(a), R * math.sin(a), a - math.pi / 2))
        else:
            per_side = max(1, (n - 2) // 2) if n > 2 else 1
            for side in (-1, 1):
                for k in range(per_side):
                    x = -Lx + (k + 0.5) * 2 * Lx / per_side
                    spots.append((x, side * (Ly + cy * 0.55), math.pi if side < 0 else 0.0))
            if n > 2:
                for side in (-1, 1):
                    if len(spots) < n:
                        spots.append((side * (Lx + cy * 0.55), 0.0, -side * math.pi / 2))
        groups = [(n_ if '(separate)' in n_ else n_ + " (separate)", ss) for n_, ss in groups]
        for k, (x, y, a) in enumerate(spots[:n]):
            groups.append(("%s %d (separate)" % (chair[0][0].replace(" (separate)", ""), k + 1), moved(rot_z(chair_sols, a), (x, y, 0.0))))
    if abs(s - 1.0) > 1e-6:
        groups = [(n_, scaled(sols, s)) for n_, sols in groups]
    return groups


def piece_name(n):
    """A separate piece's name without '(separate)' or a number on the end: 'book 3 (separate)' -> 'book'."""
    import re as _re
    return _re.sub(r"\s*\d+$", "", n.replace("(separate)", "").replace("(one piece)", "").strip())


def item_signature(groups):
    """Something that changes when the item's shape or colours do."""
    nf, sx = 0, 0.0
    pk = set()
    for _n, ss in groups:
        for so in ss:
            for pts, p in so.faces:
                nf += 1
                pk.add(p)
                for q in pts:
                    sx += q[0] * 1.3 + q[1] * 0.7 + q[2]
    return (len(groups), nf, round(sx, 0), tuple(sorted(map(str, pk))))


def _join_pieces(kind, groups, v):
    """Each separate piece stays separate or joins the item's main group: as ticked for this item on the Options
    page, otherwise as 'Loose things as separate pieces' on the Print page says."""
    if len(groups) < 2:
        return groups
    glob = bool(v.get('separate', True))
    ps = v.get('piece_sep') or {}
    main = (groups[0][0], list(groups[0][1]))
    first = piece_name(main[0])
    keep = []
    for n_, ss in groups[1:]:
        p = piece_name(n_)
        if '(separate)' in n_ and p != first:
            sep = ps.get("%s|%s" % (kind, p), glob)
        else:
            sep = glob
        if sep:
            keep.append((n_, ss))
        else:
            main = (main[0], main[1] + list(ss))
    return [main] + keep


def build_part(kind, v):
    """One item: [(group name, [solids in mm])], standing on z = 0 at the origin, at the sizes typed in Width /
    Depth / Height; with 'Loose things as separate pieces' unticked everything is one group."""
    groups = _build_raw(kind, v)
    if not (kind in TABLES and v.get('chairs')):
        groups = _join_pieces(kind, groups, v)
    t = (float(v.get('fit_w', 0.0) or 0.0), float(v.get('fit_d', 0.0) or 0.0), float(v.get('fit_h', 0.0) or 0.0))
    if any(t) and not kind.startswith(('my:', 'pk:')):
        groups = fit_groups(groups, t)
    if len(groups) == 1 and not v.get('separate', True):
        groups = [(PART_NAMES.get(kind, kind), groups[0][1])]
    return groups


def natural_size(kind, v):
    vv = dict(v)
    vv['fit_w'] = vv['fit_d'] = vv['fit_h'] = 0.0
    lo, hi = _bbox(_build_raw(kind, vv))
    return (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])


VIEW = v_norm((0.9, -1.35, 0.85))
LIGHT = v_norm((0.4, -0.6, 1.0))
VIEW = v_norm((0.9, -1.35, 0.85))
LIGHT = v_norm((0.4, -0.6, 1.0))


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
    fitted into W x H, smoothed by drawing ss times bigger. Returns a QImage, or None."""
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
    D = P[:, :, 2]                                      # bigger = nearer
    img = np.empty((h, w, 3), dtype=np.float32)
    img[:] = bg
    zb = np.full((h, w), -np.inf)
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
        img[cy[order], cx[order]] = C[idx[order]]
        zb[cy[order], cx[order]] = cd[order]
    for t in np.nonzero(~small)[0]:
        xs = np.arange(x0[t], x1[t] + 1) + 0.5
        ys = np.arange(y0[t], y1[t] + 1) + 0.5
        gx, gy = np.meshgrid(xs, ys)
        (ax, ay), (bx, by), (cx_, cy_) = S[t]
        den = (by - cy_) * (ax - cx_) + (cx_ - bx) * (ay - cy_)
        if abs(den) < 1e-12:
            continue
        l1 = ((by - cy_) * (gx - cx_) + (cx_ - bx) * (gy - cy_)) / den
        l2 = ((cy_ - ay) * (gx - cx_) + (ax - cx_) * (gy - cy_)) / den
        l3 = 1.0 - l1 - l2
        e = -1e-3
        inside = (l1 >= e) & (l2 >= e) & (l3 >= e)
        if not inside.any():
            continue
        z = l1 * D[t, 0] + l2 * D[t, 1] + l3 * D[t, 2]
        sub = zb[y0[t]:y1[t] + 1, x0[t]:x1[t] + 1]
        m = inside & (z > sub)
        sub[m] = z[m]
        img[y0[t]:y1[t] + 1, x0[t]:x1[t] + 1][m] = C[t]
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
# Reading lines from the model (from 3D Soil & Waste Pipes)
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
    base = "Eddy - Furniture " + name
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




class AutoSpin(QDoubleSpinBox):
    """A size box where 0 means 'auto'. The box itself only ever holds a plain number, so you can
    type straight into it; what auto comes to is shown in the label beside it ('auto 320 mm').
    The up arrow from 0 starts at the auto size instead of 1 mm."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._auto = None

    def stepBy(self, steps):
        if steps > 0 and self.value() <= self.minimum() and self._auto:
            self.setValue(min(self.maximum(), round(self._auto, self.decimals())))
            return
        super().stepBy(steps)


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




def part_thumbnail(kind, v, size=96):
    """A little shaded picture of an item, for the catalogue."""
    from PySide6.QtGui import QPixmap, QPainter, QColor
    vv = dict(v)
    vv['sides'] = 12
    vv['chairs'] = False
    vv['size_pct'] = 100.0
    vv['fit_w'] = vv['fit_d'] = vv['fit_h'] = 0.0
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


class FurniturePreview(QWidget):
    """The item picked, drawn shaded."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(340, 300)
        self.items = []
        self.tris = None
        self._img = None
        self.caption = ""
        self.msg = ""

    def show_it(self, v):
        try:
            k = v.get('part', 'windsor')
            groups = build_part(k, v)
            paints = run_paints(v) if v.get('paint', True) else {}
            self.tris = scene_tris(groups, paints)
            self._img = None
            self.items = [(0.0, [(0.0, 0.0)], (0, 0, 0))] if self.tris is not None else shade_items(groups, paints)
            lo, hi = _bbox(groups)
            self.caption = PART_NAMES.get(k, k)
            self.msg = "%.0f wide x %.0f deep x %.0f high (mm, full size)" % (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
        except Exception as e:
            self.items = []
            self.msg = "Can't draw it: %s" % e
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
            top, bot = 26, 22
            W_, H_ = max(10, self.width() - 16), max(10, self.height() - top - bot)
            if self.tris is not None:
                if self._img is None or self._img.width() != W_ or self._img.height() != H_:
                    self._img = zbuffer_image(self.tris, W_, H_)
                if self._img is not None:
                    p.drawImage(8, top, self._img)
            else:
                draw_items(p, self.items, 8, top, W_, H_)
            f = QFont()
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor(50, 50, 50))
            p.drawText(8, 4, self.width() - 16, 20, Qt.AlignLeft | Qt.AlignVCenter, self.caption)
            p.setFont(QFont())
            p.setPen(QColor(90, 90, 90))
            p.drawText(8, self.height() - 20, self.width() - 16, 18, Qt.AlignLeft | Qt.AlignVCenter, self.msg)
        finally:
            p.end()


class FurnitureKey(QWidget):
    """How big the item comes out at the usual scales."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(340, 360)
        self.size_mm = None
        self.name = ""

    def show_it(self, v):
        try:
            groups = build_part(v.get('part', 'windsor'), v)
            lo, hi = _bbox(groups)
            self.size_mm = (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
            self.name = PART_NAMES.get(v.get('part'), "")
        except Exception:
            self.size_mm = None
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
            p.drawText(10, 20, "How big it comes out (W x D x H)")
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
            for t in ("Scale Studio does the scaling - this is just to see.",
                      "At small scales thicken thin parts (Print page) so",
                      "spindles, handles and cutlery don't vanish."):
                p.drawText(10, y, t)
                y += 18
        finally:
            p.end()

    def sizeHint(self):
        from PySide6.QtCore import QSize
        return QSize(340, 420)


class FurnitureDialog(QDialog):
    def __init__(self, cur, viewport, tool):
        super().__init__(viewport)
        try:
            refresh_my_models()          # picks up models put in the folder since IngeTrazo started
        except Exception as e:
            print("My own models: %s" % e)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self.user_presets = load_presets()
        self._busy = False
        lay = QVBoxLayout(self)
        self.info_box = QWidget()
        ib = QVBoxLayout(self.info_box)
        ib.setContentsMargins(0, 0, 0, 0)
        self.lbl_info = QLabel(INFO_TEXT)
        self.lbl_info.setWordWrap(True)
        ib.addWidget(self.lbl_info)
        self.lbl_report = QLabel()
        self.lbl_report.setWordWrap(True)
        self.lbl_report.setVisible(False)
        ib.addWidget(self.lbl_report)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)

        row = QHBoxLayout()
        lay.addLayout(row)
        # ---- the catalogue, on the far left
        from PySide6.QtWidgets import QListWidget, QListView, QScrollArea
        from PySide6.QtCore import QSize
        cat_panel = QWidget()
        cpl = QVBoxLayout(cat_panel)
        cpl.setContentsMargins(0, 0, 0, 0)
        lab_cat = QLabel("<b>Catalogue</b>")
        cpl.addWidget(lab_cat)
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
        self.lst_cat.setUniformItemSizes(True)
        self.lst_cat.setMinimumHeight(300)
        self.lst_cat.setSpacing(2)
        self.lst_cat.setToolTip("Click a picture to see it in the Preview - then 'Add the part'.")
        cpl.addWidget(self.lst_cat, 1)
        b_add_cat = QPushButton("Add the part")
        b_add_cat.setToolTip("Puts the item you've picked into the model, as one group.")
        b_add_cat.clicked.connect(lambda: self.tool.build(self))
        cpl.addWidget(b_add_cat)
        lrow = QHBoxLayout()
        b_lib = QPushButton("Save to my components")
        b_lib.setToolTip("Saves the item picked, as set up here, into IngeTrazo's components library, in a folder "
                         "'Eddy's Furniture & Fittings', under its kind - so it's there to drag in, like the Sofa and Bench.")
        b_lib.clicked.connect(self.save_component)
        b_all = QPushButton("All of them...")
        b_all.setToolTip("Saves every item in the catalogue into your components library (with these colours and "
                         "settings). Takes a minute or two.")
        b_all.clicked.connect(self.save_all_components)
        lrow.addWidget(b_lib, 1)
        lrow.addWidget(b_all)
        cpl.addLayout(lrow)
        my_controls(self, cpl)
        cat_panel.setFixedWidth(270)
        row.addWidget(cat_panel)
        # ---- Preview and Key
        self.preview = FurniturePreview()
        self.key = FurnitureKey()
        self.left = QTabWidget()
        self.left.addTab(self.preview, "Preview")
        sc_ = QScrollArea()
        sc_.setWidgetResizable(True)
        sc_.setWidget(self.key)
        self.left.addTab(sc_, "Key (sizes)")
        self.left.setTabToolTip(1, "How big the item comes out at the usual scales.")
        row.addWidget(self.left, 1)
        # ---- the pages
        self.tabs = QTabWidget()
        row.addWidget(self.tabs, 1)
        self.sp = {}
        self.ck = {}
        self.cbx = {}

        def page(title):
            w = QWidget()
            fl = QFormLayout(w)
            self.tabs.addTab(w, title)
            return fl

        def spin(fl, key, label, lo, hi, dec, unit, step=None):
            s = AutoSpin()
            s.setDecimals(dec)
            s.setRange(lo, hi)
            s.setSuffix(unit)
            s.setSingleStep(step or (1.0 if hi <= 20 else (10.0 if hi <= 1000 else 100.0)))
            lab = QLabel(label)
            fl.addRow(lab, s)
            self.sp[key] = (s, lab)
            s.valueChanged.connect(self.changed)
            return s

        self.cbx_lbl = {}

        def combo(fl, key, label, items):
            c = QComboBox()
            for it in items:
                c.addItem(it[0], it[1])
            lb_ = QLabel(label)
            self.cbx_lbl[key] = lb_
            fl.addRow(lb_, c)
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
        st_ = QLabel("<b>1</b> Pick a kind of thing in the drop-down over the catalogue (or leave it on Everything).<br><br>"
                     "<b>2</b> Click a picture - it shows big in the <b>Preview</b>, and the <b>Key</b> tab shows how big "
                     "it comes out at 1:12 (doll's house), O, OO, HO, N...<br><br>"
                     "<b>3</b> Pick the wood, cloth and paint colours on the <b>Colours</b> page.<br><br>"
                     "<b>4</b> Printing small? On the <b>Print</b> page thicken the thin parts (40 for OO).<br><br>"
                     "<b>5</b> Click <b>Add the part</b>. Select a line first to put it at the start of the line, "
                     "facing along it.<br><br>"
                     "<b>6</b> Then 3D Scale Studio to scale it and print it.")
        st_.setWordWrap(True)
        fs.addRow(st_)
        self.lbl_picked = QLabel()
        self.lbl_picked.setWordWrap(True)
        fs.addRow(self.lbl_picked)
        # ---- Colours
        fc = page("Colours")
        combo(fc, 'wood', "Wood", WOODS)
        combo(fc, 'fabric', "Upholstery", FABRICS)
        combo(fc, 'ironwork', "Ironwork", IRONS)
        combo(fc, 'china', "China", CHINAS)
        combo(fc, 'pans', "Pans", PANS)
        combo(fc, 'office_col', "Office steel", OFFICES)
        check(fc, 'paint', "Paint the parts")
        note(fc, "Each colour is a material of its own (Eddy - Furniture ...), so you can change it later in "
                 "IngeTrazo's materials, or with 3D Layers & Colours.")
        # ---- Sizes
        fsz = page("Sizes")
        spin(fsz, 'fit_w', "Width", 0.0, 100000.0, 0, MM, 10.0)
        spin(fsz, 'fit_d', "Depth", 0.0, 100000.0, 0, MM, 10.0)
        spin(fsz, 'fit_h', "Height", 0.0, 100000.0, 0, MM, 10.0)
        self._natural = None
        b_usual = QPushButton("Back to usual size")
        b_usual.setToolTip("Puts the width, depth and height back to the item's usual sizes.")
        b_usual.clicked.connect(lambda: (self._reset_fit(), self.changed()))
        fsz.addRow(b_usual)
        spin(fsz, 'size_pct', "Size (all over)", 25.0, 400.0, 0, " %", 5.0)
        spin(fsz, 'bench_l', "Bench / settle length", 900.0, 6000.0, 0, MM, 100.0)
        spin(fsz, 'plates', "Plates in the stack", 1.0, 20.0, 0, "")
        check(fsz, 'fill', "Fill it (books on the shelves, plates on the dresser)")
        check(fsz, 'chairs', "Chairs round the tables")
        spin(fsz, 'n_chairs', "Number of chairs", 1.0, 8.0, 0, "")
        combo(fsz, 'chair_kind', "Chairs", CHAIR_KINDS)
        spin(fsz, 'how_full', "How full (bookcase)", 0.0, 100.0, 0, " %", 10.0)
        spin(fsz, 'empty_shelves', "Empty shelves (bookcase)", 0.0, 5.0, 0, "")
        spin(fsz, 'seed', "Random", 1.0, 999.0, 0, "")
        note(fsz, "Width, Depth and Height fill in with the item's usual sizes when you pick it - type new ones and it's "
                  "rebuilt to fit: the middle stretches, the ends (feet, handles, knobs) keep their shape. Size makes "
                  "it all bigger or smaller. Random gives another arrangement of books, plants and shop shelves.")
        # ---- Options: only the ones that change the item picked, and its own pieces (1.6)
        fo = page("Options")
        _keys_before = set(self.cbx) | set(self.ck)
        self.lbl_opt_head = QLabel()
        self.lbl_opt_head.setWordWrap(True)
        fo.addRow(self.lbl_opt_head)
        combo(fo, 'clock_faces', "Clock faces", [("1 (flat on the wall)", 1), ("2 (double sided)", 2), ("3 sided", 3),
                                                ("4 sided", 4)])
        combo(fo, 'clock_mount', "Clock hangs", [("On a wall bracket", 'wall'), ("From the roof on a rod", 'hang'),
                                                ("On a post", 'post')])
        combo(fo, 'clock_style', "Clock style", [("Plain", 'plain'), ("Victorian (scrolls, finial)", 'victorian'),
                                                ("Edwardian (ball finial, drops)", 'edwardian')])
        combo(fo, 'clock_numbers', "Numbers", [("Roman", 'roman'), ("Plain marks", 'plain')])
        combo(fo, 'clock_dial_col', "Dial", [("Black on white", 'white'), ("White on black", 'black')])
        combo(fo, 'crown', "K6 crown", [("St Edward's crown (from 1953, Queen Elizabeth II)", 'edward'),
                                        ("Tudor crown (before 1953)", 'tudor')])
        combo(fo, 'phone_glass', "Phone box glass", PHONE_GLASS)
        combo(fo, 'cypher', "Post box cypher", [(n_, k_) for n_, k_ in CYPHERS])
        check(fo, 'ludlow', "Wall box: Ludlow (enamel plate)")
        check(fo, 'bin_pair', "Bin on a post: two, back to back")
        check(fo, 'crate_milk', "Crate: a milk crate (pint bottles)")
        check(fo, 'planter_concrete', "Planter: concrete")
        self.opt_keys = [k_ for k_ in list(self.cbx) + list(self.ck) if k_ not in _keys_before]
        self.lbl_opt_note = note(fo, "Phone box glass: with the glass separate or left out the kiosk is hollow, so you "
                                     "can see the payphone inside - print the glass in clear, or glaze it yourself.")
        self.lbl_pieces = QLabel("<b>This item's pieces</b> - ticked is a piece of its own (print it apart, or "
                                 "colour it); untick to join it on. Until you change them they follow 'Loose things as "
                                 "separate pieces' on the Print page.")
        self.lbl_pieces.setWordWrap(True)
        fo.addRow(self.lbl_pieces)
        self.pieces_box = QWidget()
        self.pieces_lay = QVBoxLayout(self.pieces_box)
        self.pieces_lay.setContentsMargins(0, 0, 0, 0)
        fo.addRow(self.pieces_box)
        self._piece_sep = {}
        self._opt_part = None
        self._opt_cache = {}
        # ---- Print
        fp = page("Print")
        spin(fp, 'min_rod', "Thicken thin rods to at least", 0.0, 200.0, 0, MM, 5.0)
        spin(fp, 'min_wall', "Thicken walls and boards to at least", 0.0, 200.0, 0, MM, 5.0)
        combo(fp, 'sides', "Roundness", [("8 sides (very light)", 8), ("12 sides (light)", 12), ("16 sides", 16),
                                         ("24 sides", 24), ("32 sides (very round)", 32)])
        combo(fp, 'smooth', "Smoother round parts", [("Normal", 1.0), ("Smoother (twice the sides)", 2.0),
                                                     ("Smoothest (three times)", 3.0)])
        check(fp, 'one_group', "Each item in one group (prints as one piece)")
        check(fp, 'separate', "Loose things as separate pieces (jug and basin, plates, lids, books...)")
        note(fp, "Thicken thin rods: the thinnest a leg, spindle, rod or handle may be. Thicken walls and boards: the "
                 "thinnest a cup, jug, pan or bucket wall, a plate's rim, a shelf, a tray side or a knife may be. Both "
                 "in real mm, 0 = as real (fine for 1:12); about 40 for OO (0.5 mm printed), 20 for O. Anything thicker "
                 "is left alone, so the outside sizes don't change. Nothing is left floating.")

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
        self.b_build = QPushButton("Add the part")
        self.b_build.setDefault(True)
        b_close = QPushButton("Close")
        self.cb_lasttab = QCheckBox("Open at the last page used")
        st = _ui_settings()
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        brow.addWidget(self.b_build)
        brow.addStretch(1)
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.toggled.connect(self.toggle_info)
        brow.addWidget(self.b_info)
        brow.addWidget(self.cb_lasttab)
        brow.addWidget(b_close)
        lay.addLayout(brow)
        self.cb_preset.currentIndexChanged.connect(self.apply_preset)
        b_save.clicked.connect(self.save_preset)
        b_saveas.clicked.connect(lambda: self.save_preset_as())
        b_del.clicked.connect(self.delete_preset)
        b_dir.clicked.connect(self.open_folder)
        self.b_build.clicked.connect(lambda: self.tool.build(self))
        b_close.clicked.connect(self.close)
        self.part = cur.get('part', 'windsor')
        try:
            from PySide6.QtCore import QTimer
            self._pv_timer = QTimer(self)
            self._pv_timer.setSingleShot(True)
            self._pv_timer.timeout.connect(self.redraw)
        except Exception:
            self._pv_timer = None
        self._fill_catalogue()
        self.cb_cat.currentIndexChanged.connect(self._filter_catalogue)
        self.lst_cat.currentItemChanged.connect(self._catalogue_picked)
        self.refresh_presets()
        self.set_values(cur)
        last = st.get('last_preset')
        if last and last in self.preset_order():
            self.refresh_presets(select=last)
        if self.cb_lasttab.isChecked():
            try:
                self.tabs.setCurrentIndex(int(st.get('tab', 0)))
            except Exception:
                pass
        self.tabs.currentChanged.connect(lambda i: _ui_settings_save(tab=int(i)))
        self.tabs.currentChanged.connect(lambda i: self.preset_bar.setVisible(int(i) != 0))
        self.preset_bar.setVisible(self.tabs.currentIndex() != 0)
        self.cb_lasttab.toggled.connect(lambda on: _ui_settings_save(remember_tab=bool(on)))
        self._show_in_catalogue()
        self._reset_fit()
        self.changed()

    # ------------------------------------------------------------ the catalogue
    def _fill_catalogue(self):
        from PySide6.QtWidgets import QListWidgetItem
        from PySide6.QtGui import QIcon, QPixmap, QColor
        from PySide6.QtCore import Qt
        self.lst_cat.clear()
        self._cat_items = {}
        blank = QPixmap(96, 96)
        blank.fill(QColor(246, 246, 242))
        for cat, items in CATALOGUE:
            for name, k, _f in items:
                it = QListWidgetItem(QIcon(blank), name)
                it.setData(Qt.UserRole, k)
                it.setToolTip("%s - %s" % (cat, name))
                self.lst_cat.addItem(it)
                self._cat_items[k] = it
        self._thumb_todo = [k for _n, k in PARTS]
        self._thumb_colours = None
        try:
            from PySide6.QtCore import QTimer
            self._thumb_timer = QTimer(self)
            self._thumb_timer.timeout.connect(self._thumb_tick)
            self._thumb_timer.start(15)
        except Exception:
            self._thumb_timer = None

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
        key = tuple(v.get(k) for k in ('wood', 'fabric', 'ironwork', 'china', 'pans', 'office_col', 'paint', 'fill'))
        if key == self._thumb_colours:
            return
        first = self._thumb_colours is None
        self._thumb_colours = key
        if first or self._thumb_timer is None:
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
        try:
            self.left.setCurrentIndex(0)
        except Exception:
            pass
        self._reset_fit()
        my_show_scale(self, self.part)
        self.changed()

    def _reset_fit(self):
        v = self.values()
        try:
            nat = natural_size(self.part, v)
        except Exception as e:
            print("%s: size: %s" % (PLUGIN_NAME, e))
            return
        self._natural = nat
        was = self._busy
        self._busy = True
        try:
            for i_, k_ in enumerate(('fit_w', 'fit_d', 'fit_h')):
                self.sp[k_][0].setValue(round(nat[i_]))
        finally:
            self._busy = was

    def _my_after_change(self, k, relist=False):
        if relist:
            self._busy = True
            try:
                self.cb_cat.clear()
                self.cb_cat.addItem("Everything", None)
                for cat, _items in CATALOGUE:
                    self.cb_cat.addItem(cat, cat)
            finally:
                self._busy = False
            self._fill_catalogue()
        else:
            self._thumb_todo = [k] + [x for x in self._thumb_todo if x != k]
            if self._thumb_timer is not None:
                self._thumb_timer.start(15)
        self.part = k
        self._show_in_catalogue()
        self._reset_fit()
        self.changed()

    def _show_in_catalogue(self, *_):
        my_show_scale(self, self.part)
        it = self._cat_items.get(self.part)
        if it is not None and self.lst_cat.currentItem() is not it:
            self.lst_cat.blockSignals(True)
            self.lst_cat.setCurrentItem(it)
            self.lst_cat.blockSignals(False)
            self.lst_cat.scrollToItem(it)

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

    def save_all_components(self):
        scene = getattr(self.viewport, 'scene', None)
        if scene is None:
            return
        root = library_root()
        if QMessageBox.question(self, PLUGIN_NAME, "Save all %d items into your components library, with the colours and "
                                "settings you have now?\n\nThey go in:\n%s\\%s\n(one folder for each kind). Any saved "
                                "before are replaced." % (len(PARTS), root, LIBRARY_FOLDER)) != QMessageBox.Yes:
            return
        from PySide6.QtWidgets import QProgressDialog, QApplication
        from PySide6.QtCore import Qt
        prog = QProgressDialog("Saving to the components library...", "Stop", 0, len(PARTS), self)
        prog.setWindowModality(Qt.WindowModal)
        prog.setMinimumDuration(0)
        v = self.values()
        v['fit_w'] = v['fit_d'] = v['fit_h'] = 0.0
        done, bad = 0, []
        for i, (name, k) in enumerate(PARTS):
            if prog.wasCanceled():
                break
            prog.setValue(i)
            prog.setLabelText("Saving %s..." % name)
            QApplication.processEvents()
            try:
                save_to_library(scene, k, dict(v, part=k))
                done += 1
            except Exception as e:
                bad.append("%s (%s)" % (name, e))
        prog.setValue(len(PARTS))
        self.show_report("Saved %d items to your components library (%s\\%s)%s" % (
            done, root, LIBRARY_FOLDER, (". Couldn't save: " + ", ".join(bad[:5])) if bad else "."), bad=bool(bad))

    # ------------------------------------------------------------ values
    def values(self):
        d = {'part': self.part}
        for k, (s, _l) in self.sp.items():
            d[k] = float(s.value())
        for k, c in self.ck.items():
            d[k] = bool(c.isChecked())
        for k, c in self.cbx.items():
            d[k] = c.currentData()
        d['piece_sep'] = dict(getattr(self, '_piece_sep', {}))
        nat = getattr(self, '_natural', None)
        for i_, k_ in enumerate(('fit_w', 'fit_d', 'fit_h')):
            if nat is None or abs(d.get(k_, 0.0) - nat[i_]) < 0.5:
                d[k_] = 0.0
        return d

    def set_values(self, d):
        self._busy = True
        try:
            for k, (s, _l) in self.sp.items():
                if k in d:
                    try:
                        s.setValue(float(d[k]))
                    except Exception:
                        pass
            for k, c in self.ck.items():
                if k in d:
                    c.setChecked(bool(d[k]))
            for k, c in self.cbx.items():
                if k in d:
                    i = c.findData(d[k])
                    if i >= 0:
                        c.setCurrentIndex(i)
            if 'piece_sep' in d:
                self._piece_sep = dict(d.get('piece_sep') or {})
                self._opt_part = None
            if d.get('part') in BUILDERS:
                self.part = d['part']
                self._show_in_catalogue()
        finally:
            self._busy = False

    def changed(self, *_):
        if self._busy:
            return
        v = self.values()
        my_show_litres(self)
        on = v.get('part') in TABLES
        for k in ('n_chairs',):
            self.sp[k][0].setEnabled(bool(v.get('chairs')))
        self.cbx['chair_kind'].setEnabled(bool(v.get('chairs')))
        self.lbl_picked.setText("Picked: <b>%s</b> (%s)" % (PART_NAMES.get(self.part, self.part), PART_CAT.get(self.part, "")))
        if self.part != self._opt_part:
            try:
                self._item_options(v)
            except Exception as e:
                print("Item options: %s" % e)
        try:
            self._thumbs_follow_colours(v)
        except Exception:
            pass
        if self._pv_timer is not None:
            self._pv_timer.start(120)
        else:
            self.redraw()

    def _opt_values(self, key):
        if key in self.cbx:
            c = self.cbx[key]
            return [c.itemData(i) for i in range(c.count())]
        return [False, True]

    def _item_options(self, v):
        """Shows only the options that change the item picked, and a tick box for each of its separate pieces."""
        kind = self.part
        self._opt_part = kind
        base = dict(v, separate=True, piece_sep={}, fit_w=0.0, fit_d=0.0, fit_h=0.0, size_pct=100.0)
        mine = str(kind).startswith(('my:', 'pk:'))
        if kind not in self._opt_cache:
            show = []
            if not mine:
                for key in self.opt_keys:
                    sigs = set()
                    for val in self._opt_values(key):
                        try:
                            sigs.add(item_signature(build_part(kind, dict(base, **{key: val}))))
                        except Exception:
                            pass
                        if len(sigs) > 1:
                            show.append(key)
                            break
            pieces = []
            try:
                gs = build_part(kind, base)
                first = piece_name(gs[0][0]) if gs else ""
                for n_, _ss in gs[1:]:
                    if '(separate)' in n_ and piece_name(n_) != first:
                        p = piece_name(n_)
                        if p not in pieces:
                            pieces.append(p)
            except Exception:
                pass
            self._opt_cache[kind] = (show, pieces[:16])
        show, pieces = self._opt_cache[kind]
        for key in self.opt_keys:
            on = key in show
            if key in self.cbx:
                self.cbx[key].setVisible(on)
                self.cbx_lbl[key].setVisible(on)
            else:
                self.ck[key].setVisible(on)
        self.lbl_opt_note.setVisible('phone_glass' in show)
        nm = PART_NAMES.get(kind, kind)
        if show or pieces:
            self.lbl_opt_head.setText("Options for the <b>%s</b>:" % nm if show else "<b>%s</b>" % nm)
        else:
            self.lbl_opt_head.setText("Nothing to choose for the <b>%s</b> - it's all one piece." % nm)
        while self.pieces_lay.count():
            w_ = self.pieces_lay.takeAt(0).widget()
            if w_ is not None:
                w_.hide()
                w_.setParent(None)
                w_.deleteLater()
        self.lbl_pieces.setVisible(bool(pieces))
        for p in pieces:
            cb = QCheckBox("%s - a separate piece" % (p[:1].upper() + p[1:]))
            key = "%s|%s" % (kind, p)
            cb.setChecked(bool(self._piece_sep.get(key, v.get('separate', True))))
            cb.toggled.connect(lambda on, key=key: self._piece_toggled(key, on))
            self.pieces_lay.addWidget(cb)

    def _piece_toggled(self, key, on):
        self._piece_sep[key] = bool(on)
        self.changed()

    def redraw(self):
        v = self.values()
        self.preview.show_it(v)
        self.key.show_it(v)

    def show_report(self, text, bad=False):
        self.lbl_report.setText(text)
        self.lbl_report.setStyleSheet("color: #a05000;" if bad else "color: #206020;")
        self.lbl_report.setVisible(True)
        try:
            self.viewport.flash_status(text, 4000)
        except Exception:
            pass

    def toggle_info(self, on):
        self.info_box.setVisible(bool(on))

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
        d = dict(BUILTIN_PRESETS.get(n, {}))
        d.update(self.user_presets.get(n, {}))
        d.pop('name', None)
        d.pop('part', None)
        cur = self.values()
        cur.update(d)
        self.set_values(cur)
        _ui_settings_save(last_preset=n)
        self.changed()

    def save_preset(self):
        n = self.cb_preset.currentData()
        if not n or n in BUILTIN_PRESETS:
            self.save_preset_as(prefill=(n + " (mine)") if n else "")
            return
        save_preset(n, self.values())
        self.user_presets = load_presets()
        self.show_report("Saved the preset '%s'." % n)

    def save_preset_as(self, prefill=""):
        name, ok = QInputDialog.getText(self, PLUGIN_NAME, "Name for the preset:", QLineEdit.Normal, prefill)
        name = (name or "").strip()
        if not ok or not name:
            return
        save_preset(name, self.values())
        self.user_presets = load_presets()
        self.refresh_presets(select=name)
        _ui_settings_save(last_preset=name)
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
class FurnitureTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+A"
    description = "Furniture & fittings: chairs, tables, station benches and trolleys, office and house furniture, " \
                  "pots, pans, teapots, cups, plates and cutlery - ready to print, for model railways and doll's houses."

    _dialog = None

    def on_activate(self, viewport):
        dlg = FurnitureTool._dialog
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
        dlg = FurnitureDialog(cur, viewport, self)
        FurnitureTool._dialog = dlg

        def closed(*_):
            FurnitureTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    @full_meshes
    def build(self, dlg):
        v = dlg.values()
        _ui_settings_save(last_values={k: v[k] for k in DEFAULTS if k in v})
        scene = getattr(dlg.viewport, 'scene', None)
        if scene is None:
            return
        sel = list(getattr(scene, 'selection', None) or [])
        k = v['part']
        try:
            groups = build_part(k, v)
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't make it:\n%s" % e)
            return
        origin, ex = (0.0, 0.0, 0.0), X
        where = "at the middle of the model"
        try:
            chains = route_lines(scene, sel)
        except Exception:
            chains = []
        if chains:
            pts = chains[0][0]
            a = tuple(c / SCALE for c in pts[0])
            b = tuple(c / SCALE for c in pts[1])
            d = (b[0] - a[0], b[1] - a[1], 0.0)
            origin = a
            if v_len(d) > 1e-6:
                ex = v_norm(d)
            where = "at the start of your line"
        ey = v_cross(Z, ex)
        fn = frame_fn(origin, ex, ey, Z)
        groups = [(n, [so.mapped(fn) for so in sols]) for n, sols in groups]
        name = PART_NAMES.get(k, k)
        one = bool(v.get('one_group', True))
        if len(groups) == 1:
            groups = [(("%s (one piece)" % name) if one else name, groups[0][1])]
            holder = None
        else:
            # several pieces: each prints as one piece of its own, in a plain group holding them all
            groups = [(("%s (one piece)" % n.replace(" (separate)", "")) if one else n.replace(" (separate)", ""), sols)
                      for n, sols in groups]
            holder = ("%s and chairs" % name) if (k in TABLES and v.get('chairs')) else name
        if self.add_to_scene(dlg.viewport, groups, v, holder):
            dlg.show_report("Added: %s, %s." % (name if len(groups) == 1 else holder, where))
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
        msg = "%s: %d groups, %d faces" % (PLUGIN_NAME, len(groups), stats['faces'])
        print(msg)
        if stats['errors']:
            print("%s: %d faces couldn't be made (%s)" % (PLUGIN_NAME, stats['errors'], stats['err']))
        try:
            viewport.flash_status(msg, 3000)
        except Exception:
            pass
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
                        nm, rgb = paints.get(pk, paints['wood'])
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
        except Exception:
            pass
        made.append(g)
        meshes.append(mesh)
    if stats['faces'] == 0:
        raise RuntimeError("No faces could be created (%s)." % stats['err'])
    top = _make_holder(Group, holder, made) if holder and len(made) > 1 else None
    return ([top] if top is not None else made), meshes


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
LIBRARY_FOLDER = "Eddy's Furniture & Fittings"


def named_groups(kind, v, groups):
    """The names the groups get in the model: (groups, holder name or None, the item's name)."""
    name = PART_NAMES.get(kind, kind)
    one = bool(v.get('one_group', True))
    if len(groups) == 1:
        return [(("%s (one piece)" % name) if one else name, groups[0][1])], None, name
    gs = [(("%s (one piece)" % n.replace(" (separate)", "")) if one else n.replace(" (separate)", ""), sols)
          for n, sols in groups]
    holder = ("%s and chairs" % name) if (kind in TABLES and v.get('chairs')) else name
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


@full_meshes
def save_to_library(scene, kind, v):
    """Saves one item, as set up in the window, into the components library under its kind
    (Eddy's Furniture & Fittings / Chairs & seats / Windsor chair.igz). Returns the file written."""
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


my_render_cache()


def run(viewport=None):
    viewport = viewport or _find_viewport()
    if viewport is None:
        print("%s: could not find the viewport." % PLUGIN_NAME)
        return
    FurnitureTool().on_activate(viewport)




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




# Other plugins look for this one as "ed3d_furniture". IngeTrazo loads a plugin installed from its
# Extensions window under its catalogue name instead, so it's also put under that name here.
try:
    import sys as _ed3d_sys
    if __name__ != "ed3d_furniture" and _ed3d_sys.modules.get(__name__) is not None:
        _ed3d_sys.modules.setdefault("ed3d_furniture", _ed3d_sys.modules[__name__])
except Exception:
    pass
