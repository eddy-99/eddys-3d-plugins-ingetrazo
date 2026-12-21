# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Tunnel Portals for IngeTrazo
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
3D Tunnel Portals - tunnel mouths for IngeTrazo
The face wall of a tunnel, with its arch ring, parapet and coping, pilasters or towers, a date
plaque, wing walls holding back the cutting, and the tunnel lining going back into the hill.

  Bore          One, two or three bores side by side. Semicircular, horseshoe, elliptical,
                segmental, pointed, Tudor or flat-topped (box) openings - single track, double
                track or narrow gauge, filled in for you on Start here.
  Arch ring     Rings of bricks, stone voussoirs with a keystone, a plain band, or none - built
                into the face wall, so Brick & Block Studio's walling stops at the ring.
  Top           Straight with a parapet, a curved top, a gable (pediment), a stepped top with a
                raised middle, or castellated - battlements with towers at the ends.
  Decoration    A string course, pilasters beside the arch or at the ends (with caps), and a
                raised plaque over the arch for a name or date (Text on Object puts the words on).
  Wing walls    In line with the face or angled forward along the cutting, sloping down to the
                ground, with coping stones along their tops - in two halves if you want to brick
                both sides.
  Lining        The tunnel going back into the hill (black inside, so it looks deep), and a
                plate to close the far end if you want one.
  Where         Select a line along the track, starting at the tunnel mouth and going into the
                hill: the portal faces back along it. Nothing selected: it goes at the middle of
                the model.

Every piece is its own group, so Scale Studio's Pieces page lays each one flat on the print bed:
the face wall prints lying on its back (the ring, pilasters and plaque standing up off it, no
supports), the coping and wing walls flat, the lining standing on its end.

Sizes are real-world mm, like the other plugins - Scale Studio takes it down to your model
scale. Ctrl+Alt+Shift+O.

Version 1.0: first version.
Version 1.1: the wing walls and their coping cut flush against the end of the portal.
Version 1.2: the wing coping tucks under the portal's coping, which reaches out past the ends over it.
Version 1.3: Start here's auto sizes kept up to date.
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

PLUGIN_NAME = "3D Tunnel Portals"
VERSION = "1.4"           # 1.4: twin or triple bores can be different widths (A2, A3 on the bore page) - a double-track bore beside a single-track one; 1.3: the sizes on Start here say what "0 = auto" comes to for the portal you have now (they kept the first one); 1.2: the wing walls' coping tucks under the portal's coping, which now reaches out past the ends of the portal over it (nothing sticking up at the join); 1.1: the wing walls and their coping are cut flush against the end of the portal (no gap, nothing poking out); 1.0: first version - single, double and narrow gauge tunnel mouths, twin bores, seven arch shapes, brick or stone rings with a keystone, five tops (straight, curved, gable, stepped, castellated), pilasters, string course, plaque, wing walls and the lining going back into the hill

OUTSIDE_KEY = "ed3d_outside"        # read by 3D Brick & Block Studio (7.3): the way a piece's outside looks
NOT_WALL_KEY = "ed3d_not_wall"      # ... and pieces that get no walling at all
SCALE = 0.001             # IngeTrazo stores metres; the portal is worked out in real-world mm
PRESET_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Tunnel Portals")
UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_tunnel_portals.json")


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


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
SHAPES = [("Semicircular", 'semi'), ("Horseshoe", 'horseshoe'), ("Elliptical", 'elliptical'),
          ("Segmental (part of a circle)", 'segmental'), ("Pointed (Gothic)", 'pointed'),
          ("Tudor (four-centred)", 'tudor'), ("Flat top (box - modern concrete)", 'flat')]
RING_STYLES = [("Brick rings", 'brick'), ("Stone voussoirs", 'stone'), ("Plain band", 'plain'),
               ("No ring", 'none')]
TOPS = [("Straight, with a parapet", 'straight'), ("Curved top", 'arched'), ("Gable (pediment)", 'gable'),
        ("Stepped (raised middle)", 'stepped'), ("Castellated (battlements and towers)", 'castle')]
TOP_NAMES = {'straight': "straight top", 'arched': "curved top", 'gable': "gable top", 'stepped': "stepped top",
             'castle': "castellated"}
PILASTERS = [("None", 'none'), ("Beside the arch", 'arch'), ("At the ends of the portal", 'ends'),
             ("Both", 'both')]
WINGS = [("None", 'none'), ("In line with the face", 'straight'),
         ("Angled forward, along the cutting", 'splayed')]
COPE_STYLES = [("Saddleback (ridged)", 'saddle'), ("Half-round", 'round'), ("Chamfered", 'chamfer'),
               ("Flat", 'flat')]
TRACKS = [("-- pick one to fill in the bore --", None),
          ("Single track (standard gauge)", dict(shape='semi', span=4600.0, wall_h=2600.0, rise=0.0)),
          ("Double track (standard gauge)", dict(shape='semi', span=8200.0, wall_h=2100.0, rise=0.0)),
          ("Single track, horseshoe", dict(shape='horseshoe', span=4400.0, wall_h=2300.0, rise=0.0)),
          ("Double track, elliptical", dict(shape='elliptical', span=8500.0, wall_h=2400.0, rise=3800.0)),
          ("Single track, electrified (taller)", dict(shape='semi', span=4900.0, wall_h=3300.0, rise=0.0)),
          ("Narrow gauge", dict(shape='semi', span=3000.0, wall_h=1800.0, rise=0.0)),
          ("Modern concrete box, double track", dict(shape='flat', span=9000.0, wall_h=6000.0, rise=0.0))]
MODEL_SCALES = [("1:80", 80.0), ("OO  1:76.2", 76.2), ("HO  1:87", 87.0), ("TT  1:120", 120.0),
                ("N  1:148 (British)", 148.0), ("N  1:160", 160.0), ("O  1:43.5", 43.5), ("O  1:48 (US)", 48.0),
                ("S  1:64", 64.0), ("G  1:22.5", 22.5), ("Z  1:220", 220.0), ("1:100", 100.0),
                ("Custom (type it in)", -1.0)]
UNIT_MODES = [("Real-world mm (full size)", 'real'), ("Model mm (at my model scale)", 'model')]
MM_MODEL = " mm (model)"

DEFAULTS = dict(
    shape='semi', span=4600.0, span2=0.0, span3=0.0, rise=0.0, wall_h=2600.0, bores=1, pier=3000.0,
    ring_style='brick', rings=4, ring_depth=225.0, vous_w=75.0, joint=10.0, ring_proud=60.0,
    keystone=False, key_w=0.0, key_up=0.0,
    port_w=0.0, port_h=0.0, face_t=450.0, top='straight', par_h=1000.0, top_rise=0.0, step_w=0.0,
    cope_style='saddle', cope_t=200.0, cope_over=100.0, cope_len=900.0,
    string=True, str_h=300.0, str_out=75.0,
    pilasters='none', pil_w=900.0, pil_out=225.0, pil_up=0.0, pil_gap=450.0, pil_caps=True,
    towers=True, merlon_w=900.0, crenel_w=600.0, crenel_d=600.0, tower_w=1800.0, tower_out=450.0,
    tower_up=1500.0,
    plaque=False, pq_w=1800.0, pq_h=900.0, pq_out=75.0, pq_gap=450.0,
    wing='splayed', wing_len=6000.0, wing_ang=30.0, wing_end=600.0, wing_t=450.0, wing_halves=False,
    wing_cope=True,
    lining=True, depth=4000.0, lin_t=300.0, black=True, back_plate=False, lin_halves=False,
    split_face=False, flip=False, fit_depth=False, paint=True,
    units='real', model_scale=80.0, custom_scale=80.0)

BUILTIN_PRESETS = {
    "Brick portal - single track": dict(
        shape='semi', span=4600.0, rise=0.0, wall_h=2600.0, bores=1, ring_style='brick', rings=4,
        ring_depth=225.0, keystone=False, port_w=0.0, port_h=0.0, top='straight', par_h=1000.0,
        string=True, pilasters='none', plaque=False, wing='splayed', wing_len=6000.0, wing_ang=30.0,
        wing_end=600.0, depth=4000.0),
    "Brick portal - double track, pilasters": dict(
        shape='semi', span=8200.0, rise=0.0, wall_h=2100.0, bores=1, ring_style='brick', rings=5,
        ring_depth=225.0, keystone=False, port_w=0.0, port_h=0.0, top='straight', par_h=1100.0,
        string=True, pilasters='ends', pil_w=1200.0, pil_out=300.0, pil_up=600.0, pil_caps=True,
        plaque=False, wing='splayed', wing_len=8000.0, wing_ang=30.0, wing_end=600.0, depth=5000.0),
    "Stone portal - voussoirs, keystone and plaque": dict(
        shape='semi', span=8200.0, rise=0.0, wall_h=2100.0, bores=1, ring_style='stone', rings=1,
        ring_depth=750.0, vous_w=450.0, joint=12.0, keystone=True, port_w=0.0, port_h=0.0, top='straight',
        par_h=1100.0, cope_style='chamfer', string=True, pilasters='arch', pil_w=900.0, pil_out=225.0,
        pil_up=0.0, pil_gap=600.0, plaque=True, pq_w=2400.0, pq_h=900.0, wing='splayed', wing_len=7000.0,
        wing_ang=35.0, wing_end=600.0, depth=5000.0),
    "Castellated portal - battlements and towers": dict(
        shape='semi', span=8200.0, rise=0.0, wall_h=2100.0, bores=1, ring_style='stone', rings=1,
        ring_depth=900.0, vous_w=500.0, joint=12.0, keystone=True, port_w=0.0, port_h=0.0, top='castle',
        par_h=1500.0, string=True, pilasters='none', towers=True, tower_w=2400.0, tower_out=600.0,
        tower_up=2400.0, merlon_w=900.0, crenel_w=600.0, crenel_d=600.0, plaque=False, wing='splayed',
        wing_len=7000.0, wing_ang=30.0, wing_end=900.0, depth=5000.0),
    "Classical portal - pediment and pilasters": dict(
        shape='semi', span=8200.0, rise=0.0, wall_h=2100.0, bores=1, ring_style='stone', rings=1,
        ring_depth=750.0, vous_w=450.0, joint=12.0, keystone=True, port_w=0.0, port_h=0.0, top='gable',
        top_rise=0.0, par_h=600.0, cope_style='flat', cope_t=300.0, string=True, pilasters='both',
        pil_w=900.0, pil_out=300.0, pil_up=0.0, pil_gap=600.0, plaque=True, pq_w=2400.0, pq_h=900.0,
        wing='splayed', wing_len=7000.0, wing_ang=30.0, wing_end=600.0, depth=5000.0),
    "Curved top portal - single track": dict(
        shape='elliptical', span=4800.0, rise=2400.0, wall_h=2600.0, bores=1, ring_style='brick', rings=4,
        keystone=False, port_w=0.0, port_h=0.0, top='arched', top_rise=0.0, par_h=600.0,
        cope_style='round', string=True, pilasters='none', plaque=False, wing='splayed', wing_len=6000.0,
        wing_ang=25.0, wing_end=600.0, depth=4000.0),
    "Stepped portal - double track": dict(
        shape='semi', span=8200.0, rise=0.0, wall_h=2100.0, bores=1, ring_style='brick', rings=5,
        keystone=False, port_w=0.0, port_h=0.0, top='stepped', top_rise=1200.0, step_w=0.0, par_h=900.0,
        string=True, pilasters='arch', pil_w=900.0, pil_out=225.0, pil_up=0.0, pil_gap=450.0, plaque=True,
        pq_w=1800.0, pq_h=750.0, wing='straight', wing_len=5000.0, wing_end=600.0, depth=5000.0),
    "Twin bores - single track each": dict(
        shape='semi', span=4600.0, rise=0.0, wall_h=2600.0, bores=2, pier=3000.0, ring_style='brick',
        rings=4, keystone=False, port_w=0.0, port_h=0.0, top='straight', par_h=1000.0, string=True,
        pilasters='ends', pil_w=1200.0, pil_out=300.0, pil_up=600.0, plaque=False, wing='splayed',
        wing_len=7000.0, wing_ang=30.0, wing_end=600.0, depth=4000.0),
    "Modern concrete portal - box": dict(
        shape='flat', span=9000.0, rise=0.0, wall_h=6000.0, bores=1, ring_style='none', keystone=False,
        port_w=0.0, port_h=0.0, top='straight', par_h=0.0, cope_style='flat', cope_t=300.0, cope_over=0.0,
        cope_len=0.0, string=False, pilasters='none', plaque=False, wing='splayed', wing_len=8000.0,
        wing_ang=20.0, wing_end=300.0, depth=5000.0),
    "Narrow gauge portal - small and plain": dict(
        shape='semi', span=3000.0, rise=0.0, wall_h=1800.0, bores=1, ring_style='brick', rings=3,
        keystone=False, port_w=0.0, port_h=0.0, top='straight', par_h=600.0, cope_t=150.0, string=False,
        pilasters='none', plaque=False, wing='splayed', wing_len=4000.0, wing_ang=30.0, wing_end=450.0,
        wing_t=350.0, face_t=350.0, depth=3000.0),
}


def _f(v, k):
    try:
        return float(v.get(k, DEFAULTS[k]))
    except Exception:
        return float(DEFAULTS[k])


def _i(v, k):
    try:
        return int(v.get(k, DEFAULTS[k]))
    except Exception:
        return int(DEFAULTS[k])


# ---------------------------------------------------------------------------
# Little geometry helpers (x across the portal, y into the hill, z up; 2D work is in x, z).
# The front of the face wall is at y = 0; things standing out from it are at minus y.
# ---------------------------------------------------------------------------
def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_len(a): return math.sqrt(v_dot(a, a))


def v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def area2(poly):
    a = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        a += x0 * y1 - x1 * y0
    return a / 2.0


def ccw(poly):
    poly = clean(poly)
    return poly if area2(poly) > 0 else list(reversed(poly))


def cw(poly):
    poly = clean(poly)
    return poly if area2(poly) < 0 else list(reversed(poly))


def clean(poly, eps=1e-6):
    out = []
    for p in poly:
        if not out or abs(p[0] - out[-1][0]) > eps or abs(p[1] - out[-1][1]) > eps:
            out.append((float(p[0]), float(p[1])))
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) <= eps and abs(out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def pip(p, poly):
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xc = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xc > x:
                inside = not inside
    return inside


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def _keep_marks(old, new):
    """Carries a piece's marks for Brick & Block Studio (is it a wall, which way is its outside) over to
    the same piece moved or cut - on a gradient every piece is moved up, and the marks went with it."""
    for a in ('outside', 'wall', 'flat_world'):
        if hasattr(old, a):
            setattr(new, a, getattr(old, a))
    return new


class Solid:
    """Closed solid: faces[i] is a loop of 3D points, holes[i] loops cut out of faces[i]."""
    def __init__(self):
        self.faces = []
        self.holes = {}

    def add(self, pts, holes=()):
        if holes:
            self.holes[len(self.faces)] = [list(h) for h in holes]
        self.faces.append(list(pts))

    def loops(self):
        for i, f in enumerate(self.faces):
            yield f
            for h in self.holes.get(i, ()):
                yield h

    def volume(self):
        v = 0.0
        for pts in self.loops():
            for j in range(1, len(pts) - 1):
                v += v_dot(pts[0], v_cross(pts[j], pts[j + 1]))
        return v / 6.0

    def fix(self):
        if self.volume() < 0:
            self.faces = [list(reversed(f)) for f in self.faces]
            self.holes = {i: [list(reversed(h)) for h in hs] for i, hs in self.holes.items()}
        return self

    def mapped(self, fn):
        s = Solid()
        s.faces = [[fn(p) for p in f] for f in self.faces]
        s.holes = {i: [[fn(p) for p in h] for h in hs] for i, hs in self.holes.items()}
        _keep_marks(self, s)
        return s.fix()

    def merged(self, other):
        """Two bodies in one piece (one mesh) - a ring plate and its raised blocks, say."""
        if other is None:
            return self
        n = len(self.faces)
        self.faces += [list(f) for f in other.faces]
        for i, hs in other.holes.items():
            self.holes[n + i] = [list(h) for h in hs]
        return self


_XCLIP = [None]       # (a, b): while a long piece is cut to fit the print bed, only what's between x = a and b


def _clip_between(poly, a, b):
    out = list(poly)
    for xm, low in ((a, False), (b, True)):
        if len(out) < 3:
            return []
        res = []
        n = len(out)
        ins = (lambda p: p[0] <= xm + 1e-9) if low else (lambda p: p[0] >= xm - 1e-9)
        for i in range(n):
            p, q = out[i], out[(i + 1) % n]
            if ins(p):
                res.append(p)
            if ins(p) != ins(q):
                t = (xm - p[0]) / (q[0] - p[0])
                res.append((xm, p[1] + t * (q[1] - p[1])))
        out = res
    return out


def prism(poly, y0, y1, holes=()):
    """A flat plate: the (x, z) outline (with any holes) standing from y0 to y1."""
    if _XCLIP[0] is not None:
        a, b = _XCLIP[0]
        poly = _clip_between(poly, a, b)
        holes = [h2 for h2 in (_clip_between(h, a, b) for h in holes) if len(h2) >= 3]
        if len(clean(poly)) < 3 or (max(p[0] for p in poly) - min(p[0] for p in poly)) < 1e-6:
            return None
    poly = ccw(poly)
    holes = [cw(h) for h in holes if len(clean(h)) >= 3]
    if len(poly) < 3:
        return None
    s = Solid()
    s.add([(x, y0, z) for x, z in poly], [[(x, y0, z) for x, z in h] for h in holes])
    s.add([(x, y1, z) for x, z in reversed(poly)], [[(x, y1, z) for x, z in reversed(h)] for h in holes])
    for loop in [poly] + holes:
        n = len(loop)
        for i in range(n):
            (ax, az), (bx, bz) = loop[i], loop[(i + 1) % n]
            s.add([(ax, y0, az), (ax, y1, az), (bx, y1, bz), (bx, y0, bz)])
    return s.fix()


def box(x0, y0, z0, x1, y1, z1):
    return prism(rect(x0, z0, x1, z1), min(y0, y1), max(y0, y1))


HORSESHOE_DEG = 25.0


def _norm2(x, z):
    d = math.hypot(x, z) or 1.0
    return (x / d, z / d)


def arch_curve(shape, S, R, n=48):
    """(points, normals, rise) for an arch of clear span S. R is the rise (0 = the usual for
    the shape). n (even) is how many straight pieces the curve is made of; the crown is
    point n // 2 on the symmetric shapes."""
    n = max(8, int(n) // 2 * 2)
    S = float(S)
    R = float(R or 0.0)
    pts, nrm = [], []
    if shape == 'segmental':
        R = min(max(R if R > 0 else S / 4.0, S * 0.02), S / 2.0)
        r = (S * S / 4.0 + R * R) / (2.0 * R)
        zc = R - r
        b = math.asin(min(1.0, (S / 2.0) / r))
        for k in range(n + 1):
            t = math.pi / 2.0 + b - 2.0 * b * k / n
            pts.append((S / 2.0 + r * math.cos(t), zc + r * math.sin(t)))
            nrm.append((math.cos(t), math.sin(t)))
        pts[0], pts[-1] = (0.0, 0.0), (S, 0.0)
        return pts, nrm, R
    if shape == 'elliptical':
        a, b = S / 2.0, (R if R > 0 else S / 3.0)
        for k in range(n + 1):
            t = math.pi - math.pi * k / n
            pts.append((a + a * math.cos(t), b * math.sin(t)))
            nrm.append(_norm2(math.cos(t) / a, math.sin(t) / b))
        return pts, nrm, b
    if shape == 'pointed':
        R = max(R if R > 0 else S * math.sqrt(3.0) / 2.0, S / 2.0)
        r = (R * R + S * S / 4.0) / S
        ta = math.atan2(R, S / 2.0 - r)
        h = n // 2
        for k in range(h + 1):
            t = math.pi - (math.pi - ta) * k / h
            pts.append((r + r * math.cos(t), r * math.sin(t)))
            nrm.append((math.cos(t), math.sin(t)))
        pts[h] = (S / 2.0, R)
        nrm[h] = (0.0, 1.0)
        for k in range(h - 1, -1, -1):
            x, z = pts[k]
            nx, nz = nrm[k]
            pts.append((S - x, z))
            nrm.append((-nx, nz))
        return pts, nrm, R
    if shape == 'tudor':
        R = min(max(R if R > 0 else S / 3.0, S / 6.0), S / 2.0)
        r1 = min(S / 4.0, R * 0.75)
        al = math.radians(45.0)
        E = (r1 - r1 * math.cos(al), r1 * math.sin(al))
        u = (math.cos(al), -math.sin(al))
        P = (S / 2.0, R)
        dx, dz = E[0] - P[0], E[1] - P[1]
        den = 2.0 * (u[0] * dx + u[1] * dz)
        r2 = -(dx * dx + dz * dz) / den if abs(den) > 1e-9 else -1.0
        if r2 <= r1:
            return arch_curve('segmental', S, R, n)
        C2 = (E[0] + u[0] * r2, E[1] + u[1] * r2)
        tE = math.atan2(E[1] - C2[1], E[0] - C2[0])
        tP = math.atan2(P[1] - C2[1], P[0] - C2[0])
        if not tP < tE:
            return arch_curve('segmental', S, R, n)
        h = n // 2
        k1 = max(2, h // 3)
        half_p, half_n = [], []
        for k in range(k1 + 1):
            t = math.pi - al * k / k1
            half_p.append((r1 + r1 * math.cos(t), r1 * math.sin(t)))
            half_n.append((math.cos(t), math.sin(t)))
        for k in range(1, h - k1 + 1):
            t = tE - (tE - tP) * k / (h - k1)
            half_p.append((C2[0] + r2 * math.cos(t), C2[1] + r2 * math.sin(t)))
            half_n.append((math.cos(t), math.sin(t)))
        half_p[-1] = (S / 2.0, R)
        half_n[-1] = (0.0, 1.0)
        pts, nrm = list(half_p), list(half_n)
        for k in range(h - 1, -1, -1):
            x, z = half_p[k]
            nx, nz = half_n[k]
            pts.append((S - x, z))
            nrm.append((-nx, nz))
        return pts, nrm, R
    if shape == 'horseshoe':
        a = math.radians(HORSESHOE_DEG)
        r = S / (2.0 * math.cos(a))
        zc = r * math.sin(a)
        for k in range(n + 1):
            t = math.pi + a - (math.pi + 2.0 * a) * k / n
            pts.append((S / 2.0 + r * math.cos(t), zc + r * math.sin(t)))
            nrm.append((math.cos(t), math.sin(t)))
        pts[0], pts[-1] = (0.0, 0.0), (S, 0.0)
        return pts, nrm, zc + r
    if shape == 'flat':
        F = (S / 2.0, -S * 0.866)               # the joints all point back to here (60 degree skewbacks)
        for k in range(n + 1):
            x = S * k / n
            pts.append((x, 0.0))
            nrm.append(_norm2(x - F[0], -F[1]))
        return pts, nrm, 0.0
    # semicircular
    r = S / 2.0
    for k in range(n + 1):
        t = math.pi - math.pi * k / n
        pts.append((r + r * math.cos(t), r * math.sin(t)))
        nrm.append((math.cos(t), math.sin(t)))
    pts[0], pts[-1], pts[n // 2] = (0.0, 0.0), (S, 0.0), (S / 2.0, r)
    return pts, nrm, r


def horseshoe_out(shape, S):
    """How far a horseshoe arch bulges out past its jambs, each side."""
    if shape != 'horseshoe':
        return 0.0
    a = math.radians(HORSESHOE_DEG)
    return S / (2.0 * math.cos(a)) - S / 2.0


def offset_line(pts, nrm, d):
    return [(x + d * nx, z + d * nz) for (x, z), (nx, nz) in zip(pts, nrm)]


def _at(pts, nrm, s):
    """The point and normal part-way along the curve: s is a point number, with a fraction."""
    n = len(pts) - 1
    s = min(max(s, 0.0), float(n))
    i = min(int(s), n - 1)
    f = s - i
    (x0, z0), (x1, z1) = pts[i], pts[i + 1]
    (a0, b0), (a1, b1) = nrm[i], nrm[i + 1]
    return (x0 + f * (x1 - x0), z0 + f * (z1 - z0)), (a0 + f * (a1 - a0), b0 + f * (b1 - b0))


def _lengths(line):
    out = [0.0]
    for (x0, z0), (x1, z1) in zip(line[:-1], line[1:]):
        out.append(out[-1] + math.hypot(x1 - x0, z1 - z0))
    return out


def _param_at(cum, L):
    """The point number (with a fraction) a length L along a line whose running lengths are cum."""
    if L <= 0:
        return 0.0
    if L >= cum[-1]:
        return float(len(cum) - 1)
    lo, hi = 0, len(cum) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if cum[m] <= L:
            lo = m
        else:
            hi = m
    seg = cum[hi] - cum[lo]
    return lo + ((L - cum[lo]) / seg if seg > 0 else 0.0)


def band(pts, nrm, s0, s1, d0, d1):
    """The piece of ring between points s0 and s1 along the curve, d0 to d1 out from the
    intrados - an outline (x, z), following the curve."""
    inner, outer = [], []
    ks = [s0] + [float(k) for k in range(int(math.floor(s0)) + 1, int(math.ceil(s1)))] + [s1]
    for s in ks:
        (x, z), (nx, nz) = _at(pts, nrm, s)
        inner.append((x + d0 * nx, z + d0 * nz))
        outer.append((x + d1 * nx, z + d1 * nz))
    return inner + list(reversed(outer))


def _length_to(cum, s):
    """The running length at point s (with a fraction)."""
    i = min(int(s), len(cum) - 2)
    f = s - i
    return cum[i] + f * (cum[i + 1] - cum[i])


def clip_half(poly, a, b, c):
    """Keeps the part of the outline where a*x + b*z + c >= 0."""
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
    return clean(out)


def _shift(poly, dx, dz):
    return [(x + dx, z + dz) for x, z in poly]


def ring_piece(L_, v, x0, into=0.0):
    """The arch ring on the front face of one arch: a flat piece standing out from the wall,
    with the joints cut in (brick rings or stone voussoirs) and the keystone standing out more."""
    proud = max(_f(v, 'ring_proud'), 1.0)
    H = L_.H
    if L_.style == 'none':
        return None
    if L_.style == 'plain' or not L_.blocks:
        return prism(_shift(L_.ring_band, x0, H), -proud, max(into, -proud + 1.0))
    groove = min(max(_f(v, 'joint') * 1.5, proud * 0.3), proud * 0.6)
    back = proud - groove
    s = prism(_shift(L_.ring_band, x0, H), -back, into)        # 'into': a little way into the wall
    if s is None:
        return None
    for b in L_.blocks:
        so = prism(_shift(b, x0, H), -proud, -back * 0.5)
        if so is not None:
            s.merged(so)
    if L_.key:
        so = prism(_shift(L_.key, x0, H), -proud * 1.5, into if getattr(L_, 'ring_cut', False) else -back * 0.5)
        if so is not None:
            s.merged(so)
    return s


def _fix_outward(s):
    """Turns each face to face out of the solid (for small convex solids)."""
    pts = [q for f in s.faces for q in f]
    c = tuple(sum(q[k] for q in pts) / len(pts) for k in range(3))
    faces = []
    for f in s.faces:
        n = (0.0, 0.0, 0.0)
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            n = (n[0] + (a[1] - b[1]) * (a[2] + b[2]), n[1] + (a[2] - b[2]) * (a[0] + b[0]),
                 n[2] + (a[0] - b[0]) * (a[1] + b[1]))
        fc = tuple(sum(q[k] for q in f) / len(f) for k in range(3))
        faces.append(f if v_dot(n, v_sub(fc, c)) >= 0 else list(reversed(f)))
    s.faces = faces
    return s


def coping_profile(style, Wc, H, over, drip=True):
    """The cross-section of a coping, (u, z): u across it (0 to Wc), z up from its bottom (0 to H).
    Drip grooves under the overhangs, so rain drips off rather than running down the wall."""
    H = max(H, 1.0)
    if style == 'saddle':
        top = [(Wc, H * 0.45), (Wc / 2.0, H), (0.0, H * 0.45)]
    elif style == 'round':
        top = [(Wc / 2.0 + Wc / 2.0 * math.cos(math.pi * k / 12.0),
                H * 0.4 + H * 0.6 * math.sin(math.pi * k / 12.0)) for k in range(13)]
    elif style == 'chamfer':
        c = min(H * 0.35, Wc * 0.15)
        top = [(Wc, H - c), (Wc - c, H), (c, H), (0.0, H - c)]
    else:
        top = [(Wc, H), (0.0, H)]
    bottom = [(0.0, 0.0)]
    g = min(over * 0.4, 40.0)
    if drip and over > 30.0 and g > 5.0:
        d = min(g * 0.6, H * 0.3)
        a = over / 2.0 - g / 2.0
        bottom += [(a, 0.0), (a, d), (a + g, d), (a + g, 0.0),
                   (Wc - a - g, 0.0), (Wc - a - g, d), (Wc - a, d), (Wc - a, 0.0)]
    bottom.append((Wc, 0.0))
    return clean(bottom + top)


def coping_bar(v, length, Wc, H, over):
    """A run of coping stones, length long, as one piece: (u across, l along, z up). Each stone is the
    full shape, with a joint between them; a slimmer core runs through underneath, so the joints
    look like recessed mortar but it all stays one piece."""
    prof = coping_profile(v.get('cope_style', 'saddle'), Wc, H, over, False)
    # the joint between stones: wider than a brick joint, so it still shows once it's scaled down
    j = max(_f(v, 'joint') * 2.5, 20.0) if _f(v, 'joint') > 0 else 0.0
    sl = max(_f(v, 'cope_len'), 0.0)
    if j <= 0 or sl <= 0 or length < 2.0 * sl:
        return prism(prof, 0.0, length)
    n = max(1, int(round(length / sl)))
    step = length / n
    jd = min(max(j * 1.5, 8.0), H * 0.3, Wc * 0.2)    # how far the joint goes in
    edge = min([z for u, z in prof if (u <= 1e-6 or u >= Wc - 1e-6) and z > 0] or [H])
    core = prism(rect(jd, 0.0, Wc - jd, max(edge - jd, H * 0.25)), 0.0, length)
    for k in range(n):
        a = k * step + (j / 2.0 if k > 0 else 0.0)
        b = (k + 1) * step - (j / 2.0 if k < n - 1 else 0.0)
        core.merged(prism(prof, a, b))
    return core


def coping_along(v, x0, x1, y0, Wc, zb, H, over):
    """A straight coping from x0 to x1, across y0 to y0 + Wc, its bottom at zb - one piece."""
    so = coping_bar(v, x1 - x0, Wc, H, over)          # (u, l, z)
    return so.mapped(lambda p: (x0 + p[1], y0 + p[0], zb + p[2]))


def _mark(so, outside=None):
    """Tells Brick & Block Studio about a piece: outside = the way its outside face looks (square to
    the bridge), or None for a piece that's not a wall (no walling on it)."""
    if so is not None:
        so.outside = outside
        so.wall = outside is not None
    return so



# ---------------------------------------------------------------------------
# The portal, worked out flat first (the front face, in x and z), then built
# ---------------------------------------------------------------------------
class Layout:
    pass


def line_z(line, x):
    """The height of a line (points left to right) at x - the last height for x past its ends."""
    if x <= line[0][0]:
        return line[0][1]
    for (x0, z0), (x1, z1) in zip(line[:-1], line[1:]):
        if x0 - 1e-9 <= x <= x1 + 1e-9:
            if x1 - x0 < 1e-9:
                return max(z0, z1)
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return line[-1][1]


def line_range(line, a, b):
    """(lowest, highest) of a line between x = a and b."""
    zs = [line_z(line, a), line_z(line, b)] + [z for x, z in line if a < x < b]
    return min(zs), max(zs)


def crenels(a, b, z, mw, cw, cd):
    """A battlemented top edge from x = a to b at height z, left to right: merlons mw wide with gaps cw
    wide and cd deep between them, a merlon at each end."""
    span = b - a
    if span <= 1.0 or cd <= 0 or mw <= 0 or cw <= 0:
        return [(a, z), (b, z)]
    n = max(2, int(round((span + cw) / (mw + cw))))
    k = span / (n * mw + (n - 1) * cw)
    m, g = mw * k, cw * k
    pts = [(a, z)]
    x = a
    for i in range(n):
        x += m
        pts.append((x, z))
        if i < n - 1:
            pts += [(x, z - cd), (x + g, z - cd), (x + g, z)]
            x += g
    pts[-1] = (b, z)
    return pts


def ring_layout(L_, v):
    """The arch ring of one bore (as on Bridges & Arches): a backing band, the bricks or stones with joints
    between them, and a keystone - all in (x, z) from the left springing."""
    pts, nrm, style, shape = L_.pts, L_.nrm, L_.style, L_.shape
    rings, rd, ring_tot = L_.rings, L_.rd, L_.ring_tot
    L_.ring_band = band(pts, nrm, 0.0, float(len(pts) - 1), 0.0, ring_tot) if ring_tot > 0 else []
    blocks, key, kpar, kup = [], None, None, 0.0
    j = max(_f(v, 'joint'), 0.0)
    if style in ('brick', 'stone'):
        if v.get('keystone') and shape != 'flat':
            kw = _f(v, 'key_w') or (max(_f(v, 'vous_w') * (1.6 if style == 'stone' else 6.0), rd * 0.6))
            ku = _f(v, 'key_up') or ring_tot * 0.2
            outer = offset_line(pts, nrm, ring_tot)
            cum = _lengths(outer)
            kc = cum[-1] / 2.0
            ka, kb = _param_at(cum, kc - kw / 2.0), _param_at(cum, kc + kw / 2.0)
            kpar = (ka, kb)
            kup = ku
            key = band(pts, nrm, ka, kb, 0.0, ring_tot + ku)
        vw = max(_f(v, 'vous_w'), j + 5.0)
        for r in range(rings):
            d0 = r * rd + (j / 2.0 if r > 0 else 0.0)
            d1 = (r + 1) * rd - (j / 2.0 if r < rings - 1 else 0.0)
            mid = offset_line(pts, nrm, (d0 + d1) / 2.0)
            cum = _lengths(mid)
            if kpar:
                La = _length_to(cum, kpar[0]) - j / 2.0
                halves = [(0.0, La), (cum[-1] - La, cum[-1])]
            else:
                halves = [(0.0, cum[-1])]
            for a, b in halves:
                if b - a < 1.0:
                    continue
                nb = max(1, int(round((b - a) / vw)))
                if style == 'stone' and not kpar and nb % 2 == 0:
                    nb += 1                         # a stone in the middle at the crown
                step = (b - a) / nb
                for k in range(nb):
                    la = a + k * step + (j / 2.0 if (k > 0 or a > 0) else 0.0)
                    lb = a + (k + 1) * step - (j / 2.0 if (k < nb - 1 or b < cum[-1]) else 0.0)
                    if lb - la < 0.5:
                        continue
                    blocks.append(band(pts, nrm, _param_at(cum, la), _param_at(cum, lb), d0, d1))
    L_.blocks, L_.key, L_.kpar, L_.kup = blocks, key, kpar, kup
    # the outside edge of the ring (and round the keystone): the face wall is cut back to it
    ext = []
    if style != 'none' and ring_tot > 2.0:
        cut = ring_tot - 1.0                       # a whisker inside the ring, so the two overlap
        ks = [float(k) for k in range(len(pts))]
        if kpar:
            ks = sorted(set(ks + [kpar[0], kpar[1]]))
        for s_ in ks:
            (x, z), (nx, nz) = _at(pts, nrm, s_)
            if kpar and abs(s_ - kpar[0]) < 1e-9:
                ds = [cut, cut + kup]
            elif kpar and abs(s_ - kpar[1]) < 1e-9:
                ds = [cut + kup, cut]
            elif kpar and kpar[0] < s_ < kpar[1]:
                ds = [cut + kup]
            else:
                ds = [cut]
            ext += [(x + d * nx, z + d * nz) for d in ds]
    L_.ext = ext


BORE_KEYS = ('S', 'pts', 'nrm', 'rise', 'ext', 'ring_band', 'blocks', 'key', 'kpar', 'kup')


def _use_bore(L_, k):
    """1.4: bores can be different widths - sets the layout's bore sizes (S, the arch curve, its ring) to
    bore k's, for the code that works on one bore at a time."""
    b = L_.bores[k]
    for key in BORE_KEYS:
        setattr(L_, key, b[key])


def portal_layout(v):
    """Everything about the portal that the build and the preview both need. x = 0 is the middle of the
    portal, z = 0 rail level (the bottom of the opening), y = 0 the front of the face wall."""
    L_ = Layout()
    L_.problems = []
    shape = v.get('shape', 'semi')
    n = max(1, min(3, _i(v, 'bores')))
    S = _f(v, 'span')
    if S < 500.0:
        raise ValueError("The bore is too narrow (%.0f mm) - at least 500 mm." % S)
    H = max(_f(v, 'wall_h'), 0.0)
    # 1.4: each bore its own width (a double-track bore beside a single-track one)
    spans = [S] + [(_f(v, k_) or S) for k_ in ('span2', 'span3')]
    spans = [max(sk, 500.0) for sk in spans[:n]]
    out = max(horseshoe_out(shape, sk) for sk in spans)
    P = max(_f(v, 'pier'), 1.0)
    if n > 1 and P < 2.0 * out + 300.0:
        L_.problems.append("Horseshoe bores bulge %.0f mm past their sides - the wall between them was made "
                           "%.0f mm wide." % (out, 2.0 * out + 300.0))
        P = 2.0 * out + 300.0
    style = v.get('ring_style', 'brick')
    rings = 1 if style == 'stone' else max(1, _i(v, 'rings'))
    rd = max(_f(v, 'ring_depth'), 1.0)
    ring_tot = 0.0 if style == 'none' else rings * rd
    open_w = sum(spans) + (n - 1) * P
    xs = []
    x_ = -open_w / 2.0
    for sk in spans:
        xs.append(x_)
        x_ += sk + P
    T = max(_f(v, 'face_t'), 20.0)
    L_.__dict__.update(dict(shape=shape, n=n, H=H, P=P, style=style, rings=rings, rd=rd, ring_tot=ring_tot,
                            open_w=open_w, xs=xs, T=T, out=out, spans=spans))
    L_.bores = []
    rv = _f(v, 'rise')
    for sk in spans:
        r_ = rv * sk / S if rv > 0 else rv                 # a narrower bore: its rise in proportion
        L_.S = sk
        L_.pts, L_.nrm, L_.rise = arch_curve(shape, sk, r_, 48 if sk < 20000 else 72)
        ring_layout(L_, v)
        L_.bores.append({key: getattr(L_, key) for key in BORE_KEYS})
    ring_top = 0.0
    for k_ in range(n):
        _use_bore(L_, k_)
        rt = H + L_.rise + ring_tot + (L_.kup if L_.key else 0.0)
        if L_.ext:
            rt = max(rt, H + max(z for _x, z in L_.ext))
        ring_top = max(ring_top, rt)
    # the biggest bore stands for them all where one is needed (the sizes shown)
    big = max(range(n), key=lambda k_: spans[k_])
    _use_bore(L_, big)
    L_.big = big
    S = L_.S
    L_.ring_top = ring_top
    # the plaque over the arch (or the middle bore)
    pq = bool(v.get('plaque'))
    pq_w, pq_h = max(_f(v, 'pq_w'), 10.0), max(_f(v, 'pq_h'), 10.0)
    pq_gap = max(_f(v, 'pq_gap'), 0.0)
    sh = max(_f(v, 'str_h'), 1.0) if v.get('string', True) else 0.0
    # the portal's size: 0 = worked out
    reach = max([abs(x0) for x0 in xs] + [abs(x0 + sk) for x0, sk in zip(xs, spans)]) + out + ring_tot
    least_w = 2.0 * (reach + 300.0)
    pil = v.get('pilasters', 'none')
    pw = max(_f(v, 'pil_w'), 10.0)
    auto_w = 2.0 * (reach + 1800.0)
    if pil in ('arch', 'both'):
        auto_w = max(auto_w, 2.0 * (reach + max(_f(v, 'pil_gap'), 0.0) + pw + 1200.0))
    top = v.get('top', 'straight')
    if top == 'castle' and v.get('towers', True):
        auto_w = max(auto_w, 2.0 * (reach + 900.0 + max(_f(v, 'tower_w'), 10.0)))
    X = _f(v, 'port_w') or auto_w
    if X < least_w:
        L_.problems.append("The portal (L) is too narrow for the opening and its ring - made %.0f mm wide."
                           % least_w)
        X = least_w
    auto_h = ring_top + 600.0 + sh + ((pq_gap + pq_h) if pq else 0.0)
    PH = _f(v, 'port_h') or auto_h
    if PH < ring_top + sh + 150.0:
        L_.problems.append("The wall (M) is too low to go over the arch ring - made %.0f mm high."
                           % (ring_top + sh + 300.0))
        PH = ring_top + sh + 300.0
    L_.X, L_.PH, L_.auto_w, L_.auto_h = X, PH, auto_w, auto_h
    # the top of the wall, left to right
    tr = _f(v, 'top_rise')
    L_.auto_rise = {'arched': X * 0.08, 'gable': X * 0.18, 'stepped': 1200.0}.get(top, 0.0)
    tr = tr or L_.auto_rise
    L_.auto_step = min(open_w + 2.0 * (ring_tot + out) + 1200.0, X - 1000.0)
    if top == 'arched' and tr > 1.0:
        c = X / 2.0
        r = (c * c + tr * tr) / (2.0 * tr)
        zc = PH + tr - r
        tl = [(x, zc + math.sqrt(max(r * r - x * x, 0.0))) for x in
              [-c + 2.0 * c * k / 32.0 for k in range(33)]]
        tl[0], tl[-1] = (-c, PH), (c, PH)
    elif top == 'gable' and tr > 1.0:
        tl = [(-X / 2.0, PH), (0.0, PH + tr), (X / 2.0, PH)]
    elif top == 'stepped' and tr > 1.0:
        cw = _f(v, 'step_w') or L_.auto_step
        cw = min(max(cw, 500.0), X - 500.0)
        tl = [(-X / 2.0, PH), (-cw / 2.0, PH), (-cw / 2.0, PH + tr), (cw / 2.0, PH + tr), (cw / 2.0, PH),
              (X / 2.0, PH)]
    else:
        tl = [(-X / 2.0, PH), (X / 2.0, PH)]
    L_.top, L_.tr, L_.top_line = top, tr, tl
    # the parapet and coping: the face goes up to ft, the coping on top of that
    ph = max(_f(v, 'par_h'), 0.0)
    ct = max(_f(v, 'cope_t'), 0.0) if top != 'castle' else 0.0
    L_.ct, L_.co = ct, max(_f(v, 'cope_over'), 0.0)
    lift = max(ph - ct, 0.0) if ct > 0 else ph
    L_.ph = ph
    L_.ft = [(x, z + lift) for x, z in tl]
    L_.sh = sh
    # pilasters: (x0, x1, top) - beside the arch and/or at the ends; and the towers of a castellated top
    pils = []
    po = max(_f(v, 'pil_out'), 1.0)
    pu = max(_f(v, 'pil_up'), 0.0)
    towers = []
    tw = 0.0
    if top == 'castle' and v.get('towers', True):
        tw = min(max(_f(v, 'tower_w'), 10.0), X / 2.0 - reach - 50.0)
        if tw > 100.0:
            zt = PH + ph + max(_f(v, 'tower_up'), 0.0)
            towers = [(-X / 2.0, -X / 2.0 + tw, zt), (X / 2.0 - tw, X / 2.0, zt)]
        else:
            L_.problems.append("No room for the towers - make the portal wider (L).")
            tw = 0.0
    spots = []
    if pil in ('ends', 'both') and not towers:
        spots += [(-X / 2.0, -X / 2.0 + pw), (X / 2.0 - pw, X / 2.0)]
    if pil in ('arch', 'both'):
        g = max(_f(v, 'pil_gap'), 0.0)
        a = reach + g
        if a + pw <= X / 2.0 - (pw if spots or towers else 0.0) - (tw if towers else 0.0) + 1e-6:
            spots += [(-a - pw, -a), (a, a + pw)]
        else:
            L_.problems.append("No room for the pilasters beside the arch - make the portal wider (L) or "
                               "the gap (AA) smaller.")
    for xa, xb in spots:
        lo, hi = line_range(L_.ft, xa, xb)
        if pu > 0:
            pils.append((xa, xb, (hi + ct if top != 'castle' else PH + ph) + pu))
        else:
            pils.append((xa, xb, lo if top != 'castle' else PH + ph))
    L_.pils, L_.po, L_.pu, L_.towers = pils, po, pu, towers
    # the face's top edge, right to left
    if top == 'castle':
        zt = PH + ph
        a, b = (-X / 2.0 + tw, X / 2.0 - tw) if towers else (-X / 2.0, X / 2.0)
        cr = crenels(a, b, zt, _f(v, 'merlon_w'), _f(v, 'crenel_w'),
                     min(max(_f(v, 'crenel_d'), 0.0), max(ph - 50.0, 0.0)))
        edge = ([(-X / 2.0, zt)] if towers else []) + cr + ([(X / 2.0, zt)] if towers else [])
        top_rl = list(reversed(edge))
    else:
        top_rl = list(reversed(L_.ft))
    # the bottom edge: the openings, cut back to the outside of the ring if it fits
    L_.ring_cut = False
    if all(b_['ext'] for b_ in L_.bores):
        ok, prev = True, -X / 2.0 + 50.0
        lowest_top = min(z for _x, z in L_.ft) - sh
        for k_, x0 in enumerate(xs):
            e = [(x0 + x, H + z) for x, z in L_.bores[k_]['ext']]
            if min(q[0] for q in e) < prev + 1.0 or max(q[1] for q in e) > lowest_top - 10.0 \
                    or min(q[1] for q in e) < 1.0:
                ok = False
                break
            prev = max(q[0] for q in e)
        L_.ring_cut = ok and prev < X / 2.0 - 50.0
    bottom = [(-X / 2.0, 0.0)]
    L_.openings = []
    for k_, x0 in enumerate(xs):
        bk = L_.bores[k_]
        pts_, sk, ext_ = bk['pts'], bk['S'], bk['ext']
        hole = [(x0, 0.0)] + [(x0 + x, H + z) for x, z in pts_] + [(x0 + sk, 0.0)]
        L_.openings.append(clean(hole))
        if L_.ring_cut:
            bottom += [(x0, 0.0), (x0 + pts_[0][0], H + pts_[0][1])] + [(x0 + x, H + z) for x, z in ext_] + \
                      [(x0 + pts_[-1][0], H + pts_[-1][1]), (x0 + sk, 0.0)]
        else:
            bottom += hole
    bottom.append((X / 2.0, 0.0))
    L_.face = clean(bottom + top_rl)
    # the plaque
    L_.plaque = None
    if pq:
        z0 = ring_top + pq_gap
        z1 = z0 + pq_h
        lo, _hi = line_range(L_.top_line, -pq_w / 2.0, pq_w / 2.0)
        if z1 > lo - sh - 50.0:
            L_.problems.append("No room for the plaque over the arch - make the wall taller (M = 0 works it "
                               "out), or the plaque smaller.")
        else:
            L_.plaque = (-pq_w / 2.0, z0, pq_w / 2.0, z1)
    L_.height = max(max(z for _x, z in L_.ft) + ct, max([t[2] for t in towers] + [0.0]),
                    max([t[2] for t in pils] + [0.0]), PH + ph)
    return L_


def string_poly(L_):
    """The string course along the top of the wall, under the parapet: (x, z) outline. Straight across on a
    straight, stepped or castellated top; following the top on a curved or gable top."""
    sh = L_.sh
    if L_.top in ('arched', 'gable'):
        tl = L_.top_line
        return clean(list(tl) + [(x, z - sh) for x, z in reversed(tl)])
    X, PH = L_.X, L_.PH
    return rect(-X / 2.0, PH - sh, X / 2.0, PH)


def face_solid(L_, v):
    """The face wall in one piece: the wall with the openings, the arch rings built in, the string course,
    pilasters (and their caps), towers and the plaque - everything standing out from the front, the back
    flat, so it prints lying on its back with no supports."""
    T = L_.T
    f = prism(L_.face, 0.0, T)
    if f is None:
        return None
    for k_, x0 in enumerate(L_.xs):
        _use_bore(L_, k_)
        r = ring_piece(L_, v, x0, into=T if L_.ring_cut else min(1.0, T * 0.25))
        if r is not None:
            f.merged(r)
    _use_bore(L_, L_.big)
    if L_.sh > 0:
        so = max(_f(v, 'str_out'), 1.0)
        f.merged(prism(string_poly(L_), -so, 1.0))
    po = L_.po
    cap_h = max(L_.ct, 150.0)
    for xa, xb, zt in L_.pils:
        f.merged(box(xa, -po, 0.0, xb, T, zt))
        if v.get('pil_caps', True) and (L_.pu > 0 or L_.top == 'castle'):
            c = min(max(L_.co, 30.0), (xb - xa) * 0.15)
            f.merged(box(xa - c, -po - c, zt, xb + c, T, zt + cap_h))
    to = max(_f(v, 'tower_out'), 1.0)
    for xa, xb, zt in L_.towers:
        tu = zt - L_.PH - L_.ph
        cd = min(max(_f(v, 'crenel_d'), 0.0), tu * 0.8 if tu > 100.0 else (zt - L_.PH) * 0.5)
        edge = crenels(xa, xb, zt, (xb - xa) / 3.0, (xb - xa) / 3.0, cd)
        poly = [(xa, 0.0), (xb, 0.0)] + list(reversed(edge))
        f.merged(prism(poly, -to, T))
    if L_.plaque:
        x0, z0, x1, z1 = L_.plaque
        f.merged(box(x0, -max(_f(v, 'pq_out'), 1.0), z0, x1, 1.0, z1))
    return f


def coping_pieces(L_, v):
    """The coping on top of the parapet, in one piece (cut round any pilasters that go up past it) - each
    piece straight in the portal's group, so it lies flat on its own."""
    ct, co, T = L_.ct, L_.co, L_.T
    if ct <= 0:
        return []
    X = L_.X
    blocked = sorted((xa, xb) for xa, xb, zt in L_.pils if L_.pu > 0)
    segs, a = [], -X / 2.0
    for xa, xb in blocked:
        if xa > a + 1.0:
            segs.append((a, xa))
        a = max(a, xb)
    if a < X / 2.0 - 1.0:
        segs.append((a, X / 2.0))
    ft = L_.ft
    # with coped wing walls, the portal's coping reaches out past each end, over the top of their coping
    e = 0.0
    if v.get('wing', 'none') != 'none' and v.get('wing_cope', True):
        a = math.radians(max(0.0, min(80.0, _f(v, 'wing_ang')))) if v.get('wing') == 'splayed' else 0.0
        e = co + (max(_f(v, 'wing_t'), 20.0) + 2.0 * co) * math.sin(a) + 50.0
    if e > 0:
        ft = [(ft[0][0] - e, ft[0][1])] + list(ft) + [(ft[-1][0] + e, ft[-1][1])]
        segs = [(sa - e if sa <= -X / 2.0 + 1e-6 else sa, sb + e if sb >= X / 2.0 - 1e-6 else sb)
                for sa, sb in segs]
    level = all(abs(z1 - z0) < 1e-6 or abs(x1 - x0) < 1e-6 for (x0, z0), (x1, z1) in zip(ft[:-1], ft[1:]))
    out = []
    for sa, sb in segs:
        if level:
            # a straight top (or a stepped one): straight runs of coping stones, one at each level
            runs = [(x0, x1, z0) for (x0, z0), (x1, z1) in zip(ft[:-1], ft[1:]) if x1 - x0 > 1.0]
            for ra, rb, z in runs:
                lo, hi = max(ra, sa), min(rb, sb)
                if hi - lo > 1.0:
                    out.append(coping_along(v, lo, hi, -co, T + 2.0 * co, z, ct, co))
        else:
            # a curved or gable top: a flat band following it
            poly = clean(list(ft) + [(x, z + ct) for x, z in reversed(ft)])
            poly = _clip_between(poly, sa, sb)
            if len(poly) >= 3:
                so = prism(poly, -co, T + co)
                if so is not None:
                    out.append(so)
    return [("Coping%s" % ("" if len(out) == 1 else " %d" % (k + 1)), 'coping', _mark(so))
            for k, so in enumerate(out)]


def clip_ground(so, cut=-0.5):
    """A solid with everything below the ground cut away and the cut closed over - for arches sinking into
    the ground at the low end of a gradient. The cut is a hair below z = 0, so faces lying right on the
    ground are left whole. None if nothing is left."""
    if so is None:
        return None
    if min(p[2] for f in so.faces for p in f) >= cut:
        return so
    new = Solid()
    segs = []
    for i, f in enumerate(so.faces):
        zs = [p[2] for p in f]
        if min(zs) >= cut:
            new.add([tuple(p) for p in f], [[tuple(q) for q in h] for h in so.holes.get(i, ())])
            continue
        if max(zs) < cut:
            continue
        out = []
        n = len(f)
        exit_ = None
        first_entry = None
        for k in range(n):
            p, q = f[k], f[(k + 1) % n]
            pin, qin = p[2] >= cut, q[2] >= cut
            if pin:
                out.append(tuple(p))
            if pin != qin:
                t = (p[2] - cut) / (p[2] - q[2])
                c = (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]), cut)
                out.append(c)
                if pin:
                    exit_ = c
                elif exit_ is not None:
                    segs.append((c, exit_))           # the cap runs the other way round
                    exit_ = None
                else:
                    first_entry = c
        if exit_ is not None and first_entry is not None:
            segs.append((first_entry, exit_))
        if len(out) >= 3:
            hs = [[tuple(q) for q in h] for h in so.holes.get(i, ()) if min(q[2] for q in h) >= cut]
            new.add(out, hs)
    key = lambda p: (round(p[0], 3), round(p[1], 3))
    nxt = {}
    for a, b in segs:
        nxt.setdefault(key(a), []).append((a, b))
    for k0 in list(nxt.keys()):
        while nxt.get(k0):
            a, b = nxt[k0].pop()
            loop = [a]
            cur = b
            ok = True
            for _ in range(100000):
                kk = key(cur)
                if kk == key(loop[0]):
                    break
                if not nxt.get(kk):
                    ok = False
                    break
                loop.append(cur)
                _a, cur = nxt[kk].pop()
            if ok and len(loop) >= 3:
                new.add(loop)
    return _keep_marks(so, new) if new.faces else None



def clip_plane(so, a):
    """Keeps the part of a wing wall piece (s along it, t through it, z up) on the wall's side of the end of the
    portal - cos(a) s + sin(a) t >= 0 - with the cut closed over, so it sits flush against the portal."""
    if so is None:
        return None
    c, sn = math.cos(a), math.sin(a)
    r = so.mapped(lambda p: (-sn * p[0] + c * p[1], p[2], c * p[0] + sn * p[1]))
    r = clip_ground(r, 0.0)
    if r is None:
        return None
    return r.mapped(lambda p: (-sn * p[0] + c * p[2], c * p[0] + sn * p[2], p[1]))


def wing_pieces(L_, v):
    """The wing walls each side, holding back the sides of the cutting: in line with the face or angled
    forward along the track, sloping down from the top of the face wall to AP at their far end. Each wall and
    its coping are cut square against the end of the portal, so they sit flush against it, and the coping
    meets the portal's coping."""
    if v.get('wing', 'none') == 'none':
        return []
    X = L_.X
    Lw = max(_f(v, 'wing_len'), 100.0)
    a = math.radians(max(0.0, min(80.0, _f(v, 'wing_ang')))) if v.get('wing') == 'splayed' else 0.0
    wt = max(_f(v, 'wing_t'), 20.0)
    ct_w, co_w = max(_f(v, 'cope_t'), 0.0), max(_f(v, 'cope_over'), 0.0)
    coped = v.get('wing_cope', True) and ct_w > 0
    d = (math.cos(a), -math.sin(a))                  # along the wall, out and forward
    t = (math.sin(a), math.cos(a))                   # through it, into the bank
    out = []
    for side, sx in (("left", -1.0), ("right", 1.0)):
        # up to the top of the face wall at its end (under the portal's coping), so the copings meet
        zw = line_z(L_.ft, sx * X / 2.0) if L_.ct > 0 else line_z(L_.top_line, sx * X / 2.0) + L_.ph
        he = min(max(_f(v, 'wing_end'), 0.0), zw)
        if coped:
            # lowered a little, so the top of its sloping coping comes level with the top of the portal's
            # coping where the two meet
            # its top no higher than the underside of the portal's coping, which reaches out over it
            top = zw - 1.0
            for _k in range(4):
                sl = max(zw - he, 0.0) / Lw
                zw = max(top - ct_w * math.sqrt(1.0 + sl * sl) - sl * (wt + co_w) * math.tan(a), he + 1.0)
        slope = (zw - he) / Lw
        # started a little behind the end of the portal, then cut off flush with it
        s0 = -(wt + co_w) * math.tan(a) - (ct_w * (slope + 1.0) if coped else 0.0) - 1.0
        z0 = zw - slope * s0
        poly = [(s0, 0.0), (Lw, 0.0), (Lw, he), (s0, z0)]
        if v.get('wing_halves', False):
            plates = [(" (outer half)", prism(poly, 0.0, wt / 2.0), -1.0),
                      (" (inner half)", prism(poly, wt / 2.0, wt), 1.0)]
        else:
            plates = [("", prism(poly, 0.0, wt), -1.0)]
        if coped:
            (s_0, z_0), (s_1, z_1) = poly[3], poly[2]
            ln = math.hypot(s_1 - s_0, z_1 - z_0) or 1.0
            e_ = ((s_1 - s_0) / ln, (z_1 - z_0) / ln)
            n_ = (-e_[1], e_[0])
            cs = coping_bar(v, ln, wt + 2.0 * co_w, ct_w, co_w).mapped(
                lambda p, s_0=s_0, z_0=z_0, e_=e_, n_=n_: (s_0 + e_[0] * p[1] + n_[0] * p[2], -co_w + p[0],
                                                           z_0 + e_[1] * p[1] + n_[1] * p[2]))
            plates.append((" coping", cs, None))

        def to(p, sx=sx):
            s_, t_, z_ = p
            return (sx * (X / 2.0 + d[0] * s_ + t[0] * t_), d[1] * s_ + t[1] * t_, z_)
        for tail, plate, way in plates:
            plate = clip_plane(plate, a)
            if plate is None:
                continue
            so = plate.mapped(to)
            outside = None if way is None else (sx * t[0] * way, t[1] * way, 0.0)
            out.append(("Wing wall - %s%s" % (side, tail), 'coping' if way is None else 'wing', _mark(so, outside)))
    return out


def offset_open(line, d):
    """An open line (x, z) moved d out to its left (outwards, for a line going up, over and down) - the
    corners mitred."""
    n = len(line)
    segs = []
    for i in range(n - 1):
        (x0, z0), (x1, z1) = line[i], line[i + 1]
        L = math.hypot(x1 - x0, z1 - z0) or 1.0
        segs.append((-(z1 - z0) / L, (x1 - x0) / L))
    out = []
    for i in range(n):
        if i == 0:
            nx, nz = segs[0]
            k = 1.0
        elif i == n - 1:
            nx, nz = segs[-1]
            k = 1.0
        else:
            a, b = segs[i - 1], segs[i]
            nx, nz = a[0] + b[0], a[1] + b[1]
            ln = math.hypot(nx, nz)
            if ln < 1e-9:
                nx, nz = b
                k = 1.0
            else:
                nx, nz = nx / ln, nz / ln
                k = 1.0 / max(nx * a[0] + nz * a[1], 0.3)
        out.append((line[i][0] + nx * d * k, line[i][1] + nz * d * k))
    return out


def bore_line(L_):
    """The inside of one bore, from the bottom of the left side, up, over and down the right side."""
    H = L_.H
    line = [(0.0, 0.0)] + [(x, H + z) for x, z in L_.pts] + [(L_.S, 0.0)]
    return clean(line)


def lining_pieces(L_, v):
    """The tunnel going back into the hill behind the face wall: the lining of each bore (it prints standing
    on its end), and a plate to close the far end if wanted."""
    if not v.get('lining', True):
        return []
    T = L_.T
    D = max(_f(v, 'depth'), 10.0)
    bt = max(_f(v, 'lin_t'), 5.0)
    out = []
    for k, x0 in enumerate(L_.xs):
        _use_bore(L_, k)
        line = bore_line(L_)
        m = len(line) // 2
        parts = [("", line)]
        if v.get('lin_halves', False):
            parts = [(" (left half)", line[:m + 1]), (" (right half)", line[m:])]
        nm = "Tunnel lining" + (" - bore %d" % (k + 1) if L_.n > 1 else "")
        for tail, ln in parts:
            outer = offset_open(ln, bt)
            if tail == " (left half)":
                outer[-1] = (ln[-1][0], ln[-1][1] + bt)          # square across at the crown
            elif tail == " (right half)":
                outer[0] = (ln[0][0], ln[0][1] + bt)
            poly = [(x0 + x, z) for x, z in list(ln) + list(reversed(outer))]
            so = prism(clean(poly), T, T + D)
            if so is not None:
                out.append((nm + tail, 'lining', _mark(so)))
        if v.get('back_plate', False):
            so = prism([(x0 + x, z) for x, z in line], T + D - bt, T + D)
            if so is not None:
                out.append(("Tunnel back" + (" - bore %d" % (k + 1) if L_.n > 1 else ""), 'back', _mark(so)))
    _use_bore(L_, L_.big)
    return out


def portal_pieces(L_, v):
    """[(name, type, solid)], notes - every piece of the portal, in real-world mm."""
    FRONT = (0.0, -1.0, 0.0)
    out, notes = [], []
    if v.get('split_face', False):
        for nm, clip in (("left half", (-1e9, 0.0)), ("right half", (0.0, 1e9))):
            _XCLIP[0] = clip
            try:
                f = face_solid(L_, v)
            finally:
                _XCLIP[0] = None
            if f is not None:
                out.append(("Portal face (%s)" % nm, 'face', _mark(f, FRONT)))
        notes.append("The face wall is in two halves, cut down the middle - glue them edge to edge.")
    else:
        f = face_solid(L_, v)
        if f is not None:
            out.append(("Portal face", 'face', _mark(f, FRONT)))
    out += coping_pieces(L_, v)
    out += wing_pieces(L_, v)
    out += lining_pieces(L_, v)
    return [p for p in out if p[2] is not None], notes


def world_mapper(place):
    """Portal mm -> the model, in metres. place = (x, y, z, angle) in mm and radians: the middle of the
    tunnel mouth at rail level, and the way the tunnel goes into the hill."""
    ox, oy, oz, ang = place
    ex = (math.sin(ang), -math.cos(ang))             # across the face (to the right, looking in)
    ey = (math.cos(ang), math.sin(ang))              # into the hill

    def fn(p):
        x, y, z = p
        return ((ox + ex[0] * x + ey[0] * y) * SCALE, (oy + ex[1] * x + ey[1] * y) * SCALE, (oz + z) * SCALE)
    return fn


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


# ---------------------------------------------------------------------------
# The window
# ---------------------------------------------------------------------------
MM, DEG = " mm", " °"

# (key, label, min, max, decimals, tip, unit)
BORE_FIELDS = [
    ('span', "A   Bore width", 500.0, 50000.0, 0, "The clear width of the tunnel mouth, side to side at the "
                                                 "springing. About 4600 for single track, 8200 for double "
                                                 "track (standard gauge).", MM),
    ('rise', "B   Rise", 0.0, 50000.0, 0, "How high the arch rises above the springing (where the curve starts). "
                                          "Semicircular and horseshoe arches set their own. 0 = the usual rise "
                                          "for the shape.", MM),
    ('wall_h', "C   Height to the springing", 0.0, 50000.0, 0, "From rail level (the bottom of the opening) up to "
                                                              "where the arch starts to curve - the height of "
                                                              "the tunnel's side walls. On a flat top it's the "
                                                              "height of the opening.", MM),
    ('span2', "A2  Second bore's width", 0.0, 50000.0, 0, "Two or three bores of different widths (a "
                                                         "double-track bore beside a single-track one): the "
                                                         "width of the second bore, from the left. 0 = the "
                                                         "same as A.", MM),
    ('span3', "A3  Third bore's width", 0.0, 50000.0, 0, "Three bores: the width of the third (right-hand) "
                                                        "bore. 0 = the same as A.", MM),
    ('pier', "D   Wall between the bores", 300.0, 50000.0, 0, "Two or three bores: how much wall there is "
                                                             "between the openings.", MM),
]
RING_FIELDS = [
    ('ring_depth', "E   Ring depth", 1.0, 5000.0, 0, "How deep each ring of the arch is, out from the inside "
                                                    "curve - 225 for a ring of bricks laid on end (headers), "
                                                    "600 to 1000 for stone voussoirs.", MM),
    ('vous_w', "F   Brick / voussoir width", 5.0, 5000.0, 0, "How wide each brick or stone looks on the face of "
                                                            "the ring, joint included. 75 for bricks.", MM),
    ('joint', "G   Joint", 0.0, 200.0, 1, "The mortar joint between the bricks or stones (and between the "
                                         "rings). 0 = no joints showing.", MM),
    ('ring_proud', "H   Ring stands out", 1.0, 1000.0, 0, "How far the arch ring stands out from the face wall. "
                                                         "The joints are cut part way into it.", MM),
    ('key_w', "J   Keystone width", 0.0, 5000.0, 0, "How wide the keystone at the top of the arch is. "
                                                   "0 = worked out from the bricks or stones.", MM),
    ('key_up', "K   Keystone above the ring", 0.0, 5000.0, 0, "How far the keystone stands up past the top of "
                                                             "the ring. 0 = a fifth of the ring depth.", MM),
]
FACE_FIELDS = [
    ('port_w', "L   Portal width", 0.0, 200000.0, 0, "The width of the face wall, end to end. 0 = worked out "
                                                     "from the opening, with room for the ring, pilasters and "
                                                     "towers.", MM),
    ('port_h', "M   Wall height", 0.0, 100000.0, 0, "From rail level up to the top of the face wall, where the "
                                                    "parapet starts (on a curved, gable or stepped top: at its "
                                                    "ends). 0 = worked out - over the ring, and the plaque if "
                                                    "there is one.", MM),
    ('face_t', "P   Face wall thickness", 20.0, 10000.0, 0, "How thick the face wall is. It prints lying on its "
                                                           "back, so this is how high it stands on the bed. "
                                                           "450 = about 5.6 mm at 1:80.", MM),
]
TOP_FIELDS = [
    ('par_h', "N   Parapet height", 0.0, 10000.0, 0, "How high the parapet stands above the wall, coping "
                                                     "included. 0 = no parapet (the coping sits on the "
                                                     "wall).", MM),
    ('top_rise', "Q   Top rises by", 0.0, 50000.0, 0, "Curved, gable and stepped tops: how much higher the "
                                                      "middle is than the ends. 0 = worked out from the "
                                                      "width.", MM),
    ('step_w', "R   Raised middle width", 0.0, 200000.0, 0, "Stepped top: how wide the raised middle part is. "
                                                            "0 = a little wider than the arch ring.", MM),
    ('cope_t', "S   Coping thickness", 0.0, 2000.0, 0, "How thick the coping stones on top of the parapet (and "
                                                      "the wing walls) are. 0 = no coping.", MM),
    ('cope_over', "T   Coping overhang", 0.0, 2000.0, 0, "How far the coping hangs over the front and back of the "
                                                         "wall.", MM),
    ('cope_len', "U   Coping stone length", 0.0, 10000.0, 0, "How long each coping stone looks. The joints "
                                                             "between them are recessed like mortar (2.5 x the "
                                                             "joint G, so it still shows when scaled down), but "
                                                             "the coping is still one piece. 0 = no joints.", MM),
    ('str_h', "V   String course height", 1.0, 5000.0, 0, "How tall the string course is - the band across the "
                                                           "face at the top of the wall, under the parapet.", MM),
    ('str_out', "W   String course stands out", 1.0, 2000.0, 0, "How far the string course stands out from the "
                                                                "face.", MM),
]
CASTLE_FIELDS = [
    ('merlon_w', "AB  Merlon width", 50.0, 20000.0, 0, "Castellated: how wide each raised block of the "
                                                       "battlements is.", MM),
    ('crenel_w', "AC  Gap width", 50.0, 20000.0, 0, "Castellated: how wide each gap between the merlons is.", MM),
    ('crenel_d', "AD  Gap depth", 0.0, 10000.0, 0, "Castellated: how deep the gaps go down into the parapet "
                                                  "(never more than the parapet, N).", MM),
    ('tower_w', "AE  Tower width", 100.0, 50000.0, 0, "Castellated: how wide the towers at each end are.", MM),
    ('tower_out', "AF  Tower stands out", 1.0, 10000.0, 0, "Castellated: how far the towers stand out from the "
                                                          "face.", MM),
    ('tower_up', "AG  Tower above the parapet", 0.0, 20000.0, 0, "Castellated: how far the towers rise above the "
                                                                "top of the parapet.", MM),
]
PIL_FIELDS = [
    ('pil_w', "X   Pilaster width", 10.0, 20000.0, 0, "How wide each pilaster is.", MM),
    ('pil_out', "Y   Pilaster stands out", 1.0, 5000.0, 0, "How far the pilasters stand out from the face.", MM),
    ('pil_up', "Z   Pilaster above the coping", 0.0, 10000.0, 0, "How far the pilasters rise above the top of "
                                                                 "the coping (they get a cap, and the coping "
                                                                 "stops against them). 0 = they stop under the "
                                                                 "coping.", MM),
    ('pil_gap', "AA  Gap beside the ring", 0.0, 20000.0, 0, "Pilasters beside the arch: the gap between the "
                                                          "outside of the arch ring and the pilaster.", MM),
]
PLAQUE_FIELDS = [
    ('pq_w', "AH  Plaque width", 10.0, 50000.0, 0, "How wide the plaque over the arch is.", MM),
    ('pq_h', "AJ  Plaque height", 10.0, 50000.0, 0, "How tall the plaque is.", MM),
    ('pq_out', "AK  Plaque stands out", 1.0, 2000.0, 0, "How far the plaque stands out from the face.", MM),
    ('pq_gap', "AL  Plaque above the ring", 0.0, 20000.0, 0, "The gap between the top of the arch ring (or "
                                                            "keystone) and the bottom of the plaque.", MM),
]
WING_FIELDS = [
    ('wing_len', "AM  Wing wall length", 100.0, 100000.0, 0, "How long each wing wall is, out from the end of the "
                                                            "face wall.", MM),
    ('wing_ang', "AN  Wing wall angle", 0.0, 89.0, 1, "Angled wing walls: 0 = in line with the face, 90 = "
                                                     "running straight along the track. 20 to 45 is usual.", DEG),
    ('wing_end', "AP  Height at the far end", 0.0, 100000.0, 0, "The wing walls slope down from the top of the "
                                                               "face wall to this height at their far end, with "
                                                               "the sides of the cutting.", MM),
    ('wing_t', "AQ  Wing wall thickness", 20.0, 10000.0, 0, "How thick the wing walls are.", MM),
]
LINING_FIELDS = [
    ('depth', "AR  Tunnel depth", 10.0, 1000000.0, 0, "How far the tunnel goes back into the hill behind the face "
                                                      "wall. Deep enough that you can't see the end - 4000 = "
                                                      "50 mm at 1:80.", MM),
    ('lin_t', "AS  Lining thickness", 5.0, 5000.0, 0, "How thick the tunnel lining is.", MM),
]
ALL_FIELDS = BORE_FIELDS + RING_FIELDS + FACE_FIELDS + TOP_FIELDS + CASTLE_FIELDS + PIL_FIELDS + PLAQUE_FIELDS + \
    WING_FIELDS + LINING_FIELDS

EDDY_TIPS = {
    'Start here': "Making a tunnel mouth step by step: what sort, the bore, the face, the ring, the decoration, "
                  "the wing walls and the tunnel - then build it. Each step fills in the other pages.",
    'Arch shape': "The shape of the tunnel mouth. Semicircular on straight sides is the usual railway tunnel; "
                  "horseshoe and elliptical are common too. Flat top makes a box, for a modern concrete portal.",
    'Bores': "How many tunnels side by side - 2 for twin single-track bores.",
    'Tracks': "Fills in the bore for single track, double track or narrow gauge. Fine-tune it afterwards.",
    'Ring': "What the arch ring on the face looks like: rings of bricks, stone voussoirs, a plain band, or none.",
    'Rings of bricks': "How many rings of bricks, one outside the other (tunnel mouths usually have 3 to 6).",
    'Keystone': "A keystone at the top of the arch, standing out more than the ring.",
    'Top': "The shape of the top of the portal: straight with a parapet, a curved top, a gable (pediment), "
           "stepped with a raised middle, or castellated - battlements with towers at the ends.",
    'Coping': "The shape of the coping stones on the parapet and the wing walls. On a curved or gable top the "
              "coping is a flat band following the top.",
    'String course across the face': "A band standing out across the face at the top of the wall, under the "
                                     "parapet.",
    'Towers at the ends': "Castellated: a square tower at each end of the portal, standing out from the face and "
                          "rising above the battlements, with battlements of its own.",
    'Pilasters': "Flat columns standing out from the face: beside the arch, at the ends of the portal, or both. "
                 "They're part of the face wall, so they print with it.",
    'Caps on the pilasters': "A cap on each pilaster that rises above the coping (Z), hanging over it a little.",
    'Plaque over the arch': "A raised panel over the arch, for the tunnel's name or a date - put the words on "
                            "with 3D Text on Object.",
    'Wing walls': "Walls each side of the portal holding back the sides of the cutting: in line with the face, "
                  "or angled forward along the track.",
    'Wing walls in two halves': "Each wing wall in two pieces, each half as thick: brick each one on its own face "
                                "with Brick & Block Studio, then glue them back to back - bricks both sides.",
    'Coping on the wing walls': "Coping stones along the sloping top of each wing wall - the same thickness (S) "
                                "and overhang (T) as the parapet coping. One piece over the whole wall.",
    'Tunnel lining': "The tunnel going back into the hill behind the face, so you see into it. It prints "
                     "standing on its end, with no supports.",
    'Black inside': "Paints the tunnel lining black, so it looks deep and dark.",
    'Close the far end': "A plate across the far end of the tunnel, so you can't see light through it.",
    'Lining in two halves': "Each lining in two halves, split at the crown - for a big tunnel that won't fit the "
                            "print bed standing on end.",
    'Split the face down the middle': "The face wall in two halves, cut down the middle, for a print bed too "
                                      "small for it - glue them edge to edge.",
    'Turn it round': "The portal faces back along the line you select. If it comes out facing the wrong way, "
                     "tick this.",
    'Make the tunnel as long as the line': "The tunnel depth (AR) is worked out so the tunnel reaches the end of "
                                           "the line you selected.",
    'Paint the pieces': "Stone, coping and black-tunnel colours, so the pieces are easy to tell apart. Untick to "
                        "leave the colours to Layers & Colours.",
    'Build the portal': "Builds the portal - at the start of the line you selected (the line going into the "
                        "hill along the track), or at the middle of the model with nothing selected.",
}

INFO_TEXT = ("<b>How to use it</b><br>"
             "Go through 'Start here', or set the pages and click 'Build the portal'. Select a line first, "
             "along the track, starting at the tunnel mouth and going into the hill: the portal is built at "
             "its start, facing back along it (tick 'Turn it round' if it faces the wrong way). With nothing "
             "selected it's built at the middle of the model.<br><br>"
             "<b>Bricks and stone</b><br>"
             "The face wall and wing walls are plain, ready for Brick & Block Studio - its walling stops at the "
             "arch ring. Put the tunnel's name or a date on the plaque with Text on Object.<br><br>"
             "<b>Printing</b><br>"
             "Every piece is its own group: in Scale Studio's Pieces page pick 'Every group with faces "
             "(smallest pieces)' and tick 'Lay each piece flat'. The face wall prints lying on its back, with "
             "the ring, pilasters and plaque standing up off it - no supports. The lining prints standing on "
             "its end.<br><br>"
             "Sizes are real-world mm - Scale Studio takes it down to your model scale.")

PRINT_NOTE = ("Every piece is its own group, straight in the portal's group: in Scale Studio's Pieces page "
              "pick 'Every group with faces (smallest pieces)' or 'Groups 1 level in', and tick 'Lay each "
              "piece flat'.")

# which settings make each kind of piece - looked up by the piece's name when you click on it
PIECE_KEYS = [
    ("portal face", ('port_w', 'port_h', 'face_t', 'span', 'wall_h')),
    ("coping", ('cope_t', 'cope_over', 'cope_len')),
    ("wing wall", ('wing_len', 'wing_ang', 'wing_end', 'wing_t')),
    ("lining", ('depth', 'lin_t')),
    ("tunnel back", ('lin_t', 'depth')),
]
_PIECE_STARTS = ("Portal face", "Coping", "Wing wall", "Tunnel lining", "Tunnel back")


def piece_keys(name):
    name = str(name or '')
    if not name.startswith(_PIECE_STARTS):
        return ()
    low = name.lower()
    for word, keys in PIECE_KEYS:
        if word in low:
            return keys
    return ()


def _auto_sizes(v, L_=None):
    """What the boxes left at 0 come to."""
    S = _f(v, 'span')
    shape = v.get('shape', 'semi')
    rise = {'semi': S / 2.0, 'segmental': S / 4.0, 'elliptical': S / 3.0, 'pointed': S * math.sqrt(3.0) / 2.0,
            'tudor': S / 3.0, 'horseshoe': None, 'flat': None}.get(shape)
    style = v.get('ring_style', 'brick')
    rd = _f(v, 'ring_depth')
    tot = rd * (1 if style == 'stone' else max(1, _i(v, 'rings')))
    out = {'rise': rise, 'key_w': max(_f(v, 'vous_w') * (1.6 if style == 'stone' else 6.0), rd * 0.6),
           'key_up': tot * 0.2}
    if L_ is not None:
        out.update(port_w=L_.auto_w, port_h=L_.auto_h, top_rise=L_.auto_rise or None, step_w=L_.auto_step)
    return out


# colours: what each kind of piece is painted (if 'Paint the pieces' is ticked)
PAINT = {'face': ("Stonework", (196, 178, 150)), 'wing': ("Stonework", (196, 178, 150)),
         'coping': ("Dressed stone", (214, 204, 184)), 'lining': ("Tunnel inside", (150, 140, 128)),
         'back': ("Tunnel inside", (150, 140, 128))}
BLACK = ("Tunnel black", (34, 34, 38))


# ---------------------------------------------------------------------------
# The preview: the front of the portal, and the plan underneath
# ---------------------------------------------------------------------------
def preview_items(L_, v):
    """(front view, plan) - lists of (outline, colour, holes) - for the preview and the pictures."""
    stone, dressed = (221, 210, 188), (236, 230, 216)
    ring = (200, 188, 166) if L_.style == 'stone' else (176, 98, 70)
    keyc = (226, 214, 190) if L_.style == 'stone' else (232, 196, 150)
    dark = (40, 40, 44) if v.get('lining', True) else (236, 243, 248)
    X, T = L_.X, L_.T
    el, pl = [], []
    wing = v.get('wing', 'none')
    a = math.radians(max(0.0, min(89.0, _f(v, 'wing_ang')))) if wing == 'splayed' else 0.0
    if wing != 'none':
        lw = _f(v, 'wing_len') * math.cos(a)
        for sx in (-1.0, 1.0):
            zw = line_z(L_.top_line, sx * X / 2.0)
            he = min(_f(v, 'wing_end'), zw)
            el.append(([(sx * X / 2.0, 0.0), (sx * (X / 2.0 + lw), 0.0), (sx * (X / 2.0 + lw), he),
                        (sx * X / 2.0, zw)], (205, 196, 176), []))
    el.append((L_.face, stone, []))
    for o in L_.openings:
        el.append((o, dark, []))
    for k_, x0 in enumerate(L_.xs):
        _use_bore(L_, k_)
        if L_.style != 'none' and L_.ring_band:
            el.append((_shift(L_.ring_band, x0, L_.H), ring, []))
        for b in L_.blocks:
            el.append((_shift(b, x0, L_.H), tuple(min(255, c + 22) for c in ring), []))
        if L_.key:
            el.append((_shift(L_.key, x0, L_.H), keyc, []))
    _use_bore(L_, L_.big)
    if L_.sh > 0:
        el.append((string_poly(L_), (230, 222, 204), []))
    if L_.ct > 0:
        for _nm, _t, so in coping_pieces(L_, v):
            xs_ = [q[0] for f in so.faces for q in f]
            zs_ = [q[2] for f in so.faces for q in f]
            # the coping seen from the front: its outline between the face top and the top of the coping
            a_, b_ = min(xs_), max(xs_)
            top = [(x, z + L_.ct) for x, z in L_.ft if a_ - 1e-6 <= x <= b_ + 1e-6]
            bot = [(x, z) for x, z in L_.ft if a_ - 1e-6 <= x <= b_ + 1e-6]
            if len(top) < 2:
                top = [(a_, max(zs_)), (b_, max(zs_))]
                bot = [(a_, min(zs_)), (b_, min(zs_))]
            else:
                top = [(a_, line_z(L_.ft, a_) + L_.ct)] + top + [(b_, line_z(L_.ft, b_) + L_.ct)]
                bot = [(a_, line_z(L_.ft, a_))] + bot + [(b_, line_z(L_.ft, b_))]
            el.append((clean(bot + list(reversed(top))), dressed, []))
    for xa, xb, zt in L_.pils:
        el.append((rect(xa, 0.0, xb, zt), dressed, []))
        if v.get('pil_caps', True) and (L_.pu > 0 or L_.top == 'castle'):
            c = min(max(L_.co, 30.0), (xb - xa) * 0.15)
            el.append((rect(xa - c, zt, xb + c, zt + max(L_.ct, 150.0)), dressed, []))
    for xa, xb, zt in L_.towers:
        tu = zt - L_.PH - L_.ph
        cd = min(max(_f(v, 'crenel_d'), 0.0), tu * 0.8 if tu > 100.0 else (zt - L_.PH) * 0.5)
        edge = crenels(xa, xb, zt, (xb - xa) / 3.0, (xb - xa) / 3.0, cd)
        el.append(([(xa, 0.0), (xb, 0.0)] + list(reversed(edge)), (228, 218, 198), []))
    if L_.plaque:
        x0, z0, x1, z1 = L_.plaque
        el.append((rect(x0, z0, x1, z1), dressed, []))
    # the plan: from above, the hill at the top, the track coming towards you at the bottom
    D = _f(v, 'depth') if v.get('lining', True) else 0.0
    bt = _f(v, 'lin_t')
    if D > 0:
        for k_, x0 in enumerate(L_.xs):
            sk = L_.spans[k_]
            pl.append((rect(x0 - bt, T, x0 + sk + bt, T + D), (120, 116, 108), []))
            pl.append((rect(x0, T, x0 + sk, T + D - (bt if v.get('back_plate') else 0.0)), dark, []))
    pl.append((rect(-X / 2.0, 0.0, X / 2.0, T), stone, []))
    if L_.sh > 0:
        pl.append((rect(-X / 2.0, -_f(v, 'str_out'), X / 2.0, 0.0), (230, 222, 204), []))
    if L_.ct > 0:
        pl.append((rect(-X / 2.0, -L_.co, X / 2.0, T + L_.co), dressed, []))
    for xa, xb, zt in L_.pils:
        pl.append((rect(xa, -L_.po, xb, T), dressed, []))
    for xa, xb, zt in L_.towers:
        pl.append((rect(xa, -_f(v, 'tower_out'), xb, T), (228, 218, 198), []))
    if wing != 'none':
        lw, wt = _f(v, 'wing_len'), _f(v, 'wing_t')
        d, t = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))
        for sx in (-1.0, 1.0):
            q = [(X / 2.0, 0.0), (X / 2.0 + d[0] * lw, d[1] * lw),
                 (X / 2.0 + d[0] * lw + t[0] * wt, d[1] * lw + t[1] * wt), (X / 2.0 + t[0] * wt, t[1] * wt)]
            pl.append(([(sx * x, y) for x, y in q], (205, 196, 176), []))
    return el, pl


def draw_items(p, items, ox, oy, sc, outline=True):
    """Draws (outline, colour, holes) items with the painter: x across, up = up."""
    from PySide6.QtGui import QColor, QPolygonF, QPen, QPainterPath
    from PySide6.QtCore import QPointF, Qt
    for pts, rgb, holes in items:
        if len(pts) < 3:
            continue
        col = QColor(*rgb)
        path = QPainterPath()
        path.addPolygon(QPolygonF([QPointF(ox + x * sc, oy - y * sc) for x, y in pts]))
        path.closeSubpath()
        for hl in holes:
            path.addPolygon(QPolygonF([QPointF(ox + x * sc, oy - y * sc) for x, y in hl]))
            path.closeSubpath()
        path.setFillRule(Qt.OddEvenFill)
        p.setBrush(col)
        p.setPen(QPen(col.darker(165), 0.7) if outline else Qt.NoPen)
        p.drawPath(path)


class PortalPreview(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 260)
        self.elev, self.plan = [], []
        self.msg = ""
        self.caption = ""

    def show_portal(self, v):
        try:
            L_ = portal_layout(v)
            self.elev, self.plan = preview_items(L_, v)
            np_ = len(portal_pieces(L_, v)[0])
            self.caption = "%s, %s - %.1f m wide, %.1f m high - %d pieces" % (
                "1 bore" if L_.n == 1 else "%d bores" % L_.n, TOP_NAMES.get(L_.top, L_.top),
                L_.X / 1000.0, L_.height / 1000.0, np_)
            self.msg = ""
        except Exception as e:
            self.elev, self.plan, self.msg = [], [], str(e)
        self.update()

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor
        from PySide6.QtCore import Qt
        try:
            self._paint()
        except Exception as e:
            try:
                p = QPainter(self)
                p.fillRect(self.rect(), QColor(246, 246, 242))
                p.drawText(self.rect().adjusted(8, 8, -8, -8), Qt.AlignCenter | Qt.TextWordWrap,
                           "The preview couldn't be drawn:\n%s" % e)
                p.end()
            except Exception:
                pass

    def _paint(self):
        from PySide6.QtGui import QPainter, QColor, QFont, QPen
        from PySide6.QtCore import Qt, QPointF
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(246, 246, 242))
        if not self.elev:
            p.drawText(self.rect().adjusted(8, 8, -8, -8), Qt.AlignCenter | Qt.TextWordWrap, self.msg or "No preview")
            p.end()
            return
        ex = [q[0] for it in self.elev for q in it[0]]
        ez = [q[1] for it in self.elev for q in it[0]]
        px = [q[0] for it in self.plan for q in it[0]]
        py = [q[1] for it in self.plan for q in it[0]]
        x0, x1 = min(ex + px), max(ex + px)
        eh, ph = (max(ez) - min(ez)) or 1.0, (max(py) - min(py)) or 1.0
        h_cap, gap = 18, 22
        w, h = self.width() - 20, self.height() - 20 - h_cap - gap
        sc = min(w / ((x1 - x0) or 1.0), h / (eh + ph))
        ox = 10 + (w - (x1 - x0) * sc) / 2.0 - x0 * sc
        top = 10 + h_cap
        gy = top + max(ez) * sc
        draw_items(p, self.elev, ox, gy, sc)
        p.setPen(QPen(QColor(110, 150, 90), 2))
        p.drawLine(QPointF(4, gy + 1), QPointF(self.width() - 4, gy + 1))
        oy2 = top + eh * sc + gap + max(py) * sc
        draw_items(p, self.plan, ox, oy2, sc)
        f = QFont()
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor(50, 50, 50))
        p.drawText(8, 4, self.width() - 16, h_cap, Qt.AlignLeft | Qt.AlignVCenter, self.caption)
        f.setBold(False)
        p.setFont(f)
        p.setPen(QColor(110, 110, 110))
        p.drawText(8, int(top + eh * sc + 2), 260, gap, Qt.AlignLeft | Qt.AlignVCenter,
                   "Plan (from above) - the hill at the top")
        p.end()


# ---------------------------------------------------------------------------
# The keys: what each lettered size is
# ---------------------------------------------------------------------------
def _key_tools(p):
    from PySide6.QtGui import QColor, QPen
    from PySide6.QtCore import QPointF, QRectF, Qt
    red = QColor(200, 40, 40)

    def dim(x1, y1, x2, y2, letter, tx, ty):
        p.setPen(QPen(red, 1.1))
        p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        ang = math.atan2(y2 - y1, x2 - x1)
        for (x, y, a) in ((x1, y1, ang), (x2, y2, ang + math.pi)):
            for s in (0.45, -0.45):
                p.drawLine(QPointF(x, y), QPointF(x + 6 * math.cos(a + s), y + 6 * math.sin(a + s)))
        if letter:
            p.setPen(red)
            p.drawText(QRectF(tx - 13, ty - 9, 26, 18), Qt.AlignCenter, letter)

    def label(x, y, letter):
        p.setPen(red)
        p.drawText(QRectF(x - 13, y - 9, 26, 18), Qt.AlignCenter, letter)
    return dim, label


class KeyDrawing(QWidget):
    """The portal from the front and from above, with the lettered sizes."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 600)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPainterPath, QPolygonF
        from PySide6.QtCore import QPointF, QRectF, Qt
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 250, 246))
        k = min(self.width() / 360.0, self.height() / 600.0)
        p.scale(k, k)
        f = QFont()
        f.setBold(True)
        f.setPointSizeF(8.5)
        p.setFont(f)
        dim, label = _key_tools(p)
        stone, ring, dressed = QColor(225, 214, 192), QColor(176, 98, 70), QColor(236, 230, 216)
        edge = QPen(QColor(120, 110, 95), 0.8)
        p.setPen(QColor(60, 60, 60))
        p.drawText(QRectF(10, 2, 340, 16), Qt.AlignLeft, "From the front")
        G, SP, R, CX = 290.0, 240.0, 50.0, 180.0         # ground, springing, bore radius, middle
        L0, L1, WT, PT = 70.0, 290.0, 112.0, 92.0          # portal ends, wall top, parapet top
        # wing walls
        p.setPen(edge)
        p.setBrush(QColor(205, 196, 176))
        p.drawPolygon(QPolygonF([QPointF(L0, G), QPointF(14, G), QPointF(14, G - 28), QPointF(L0, WT)]))
        p.drawPolygon(QPolygonF([QPointF(L1, G), QPointF(346, G), QPointF(346, G - 28), QPointF(L1, WT)]))
        # the face with the opening and the ring
        path = QPainterPath()
        path.moveTo(L0, G)
        path.lineTo(CX - R, G)
        path.lineTo(CX - R, SP)
        path.arcTo(QRectF(CX - R, SP - R, 2 * R, 2 * R), 180, -180)
        path.lineTo(CX + R, G)
        path.lineTo(L1, G)
        path.lineTo(L1, PT)
        path.lineTo(L0, PT)
        path.closeSubpath()
        p.setBrush(stone)
        p.drawPath(path)
        RT = 18.0
        rp = QPainterPath()
        rp.arcMoveTo(QRectF(CX - R - RT, SP - R - RT, 2 * (R + RT), 2 * (R + RT)), 180)
        rp.arcTo(QRectF(CX - R - RT, SP - R - RT, 2 * (R + RT), 2 * (R + RT)), 180, -180)
        rp.lineTo(CX + R, SP)
        rp.arcTo(QRectF(CX - R, SP - R, 2 * R, 2 * R), 0, 180)
        rp.closeSubpath()
        p.setBrush(ring)
        p.drawPath(rp)
        p.setBrush(QColor(40, 40, 44))
        op = QPainterPath()
        op.moveTo(CX - R, G)
        op.lineTo(CX - R, SP)
        op.arcTo(QRectF(CX - R, SP - R, 2 * R, 2 * R), 180, -180)
        op.lineTo(CX + R, G)
        op.closeSubpath()
        p.drawPath(op)
        p.setBrush(QColor(232, 196, 150))                  # keystone
        p.drawRect(QRectF(CX - 7, SP - R - RT - 6, 14, RT + 8))
        p.setBrush(dressed)                                # plaque, string course, coping, pilasters
        p.drawRect(QRectF(CX - 30, 130, 60, 22))
        p.drawRect(QRectF(L0, WT, L1 - L0, 8))
        p.drawRect(QRectF(L0 - 4, PT - 8, L1 - L0 + 8, 8))
        p.drawRect(QRectF(L0, PT - 24, 18, G - PT + 24))
        p.drawRect(QRectF(L1 - 18, PT - 24, 18, G - PT + 24))
        p.drawRect(QRectF(L0 - 3, PT - 30, 24, 6))
        p.drawRect(QRectF(L1 - 21, PT - 30, 24, 6))
        p.setFont(f)
        dim(CX - R, G - 8, CX + R, G - 8, "A", CX, G - 18)
        p.setPen(QPen(QColor(200, 40, 40), 0.8, Qt.DashLine))
        p.drawLine(QPointF(CX - R, SP), QPointF(CX + R, SP))
        dim(CX + 14, SP, CX + 14, SP - R, "B", CX + 24, SP - 30)
        dim(CX - R + 10, G, CX - R + 10, SP, "C", CX - R + 22, (G + SP) / 2.0)
        label(CX - R - 10, SP - 10, "E")
        label(CX - R + 2, SP - R - 2, "F")
        label(CX - R + 18, SP - R + 18, "G")
        label(CX + R + 22, SP + 8, "H")
        dim(CX - 7, SP - R - RT - 12, CX + 7, SP - R - RT - 12, "J", CX + 20, SP - R - RT - 16)
        label(CX - 18, SP - R - RT - 2, "K")
        dim(L0, G + 12, L1, G + 12, "L", CX, G + 22)
        dim(L1 + 10, G, L1 + 10, WT, "M", L1 + 22, 200)
        dim(L1 + 26, WT, L1 + 26, PT - 8, "N", L1 + 38, WT - 8)
        label(150, PT - 16, "S")
        label(250, WT + 16, "V")
        dim(L0, PT - 38, L0 + 18, PT - 38, "X", L0 + 9, PT - 48)
        dim(L1 + 8, PT - 24, L1 + 8, PT - 8, "", 0, 0)
        label(L1 + 18, PT - 36, "Z")
        dim(CX - 30, 124, CX + 30, 124, "AH", CX, 116)
        dim(CX + 36, 130, CX + 36, 152, "AJ", CX + 50, 141)
        dim(CX - 40, 152, CX - 40, SP - R - RT - 6, "AL", CX - 54, 160)
        label(18, G - 44, "AP")
        p.setPen(QColor(60, 60, 60))
        p.drawText(QRectF(10, 318, 340, 16), Qt.AlignLeft, "From above (the plan) - the hill at the top")
        # ---- the plan: face from y 450 to 462, the tunnel going up (back), wings coming down (forward)
        FY0, FY1 = 462.0, 450.0                            # the front and back of the face wall
        p.setPen(edge)
        p.setBrush(QColor(120, 116, 108))
        p.drawRect(QRectF(CX - R - 8, 360, 2 * R + 16, FY1 - 360))
        p.setBrush(QColor(40, 40, 44))
        p.drawRect(QRectF(CX - R, 360, 2 * R, FY1 - 360))
        p.setBrush(dressed)
        p.drawRect(QRectF(L0 - 4, FY1 - 4, L1 - L0 + 8, FY0 - FY1 + 8))
        p.setBrush(stone)
        p.drawRect(QRectF(L0, FY1, L1 - L0, FY0 - FY1))
        p.setBrush(dressed)
        p.drawRect(QRectF(L0, FY0, 18, 8))
        p.drawRect(QRectF(L1 - 18, FY0, 18, 8))
        p.drawRect(QRectF(CX - 30, FY0, 60, 3))
        p.setBrush(QColor(205, 196, 176))
        a = math.radians(35.0)
        for sx in (-1, 1):
            bx = CX + sx * (L1 - CX)
            q = [QPointF(bx, FY0), QPointF(bx + sx * 80 * math.cos(a), FY0 + 80 * math.sin(a)),
                 QPointF(bx + sx * (80 * math.cos(a) + 8 * math.sin(a)), FY0 + 80 * math.sin(a) - 8 * math.cos(a)),
                 QPointF(bx + sx * 8 * math.sin(a), FY0 - 8 * math.cos(a))]
            p.drawPolygon(QPolygonF(q))
        dim(CX + R + 16, FY1, CX + R + 16, 360, "AR", CX + R + 30, 400)
        label(CX - R - 18, 380, "AS")
        dim(L0 - 14, FY1, L0 - 14, FY0, "", 0, 0)
        label(L0 - 26, FY1 + 6, "P")
        label(L0 + 9, FY0 + 18, "Y")
        label(CX, FY0 + 14, "AK")
        label(L1 - 10, FY1 - 12, "T")
        label(L1 - 60, FY0 + 14, "W")
        label(L1 + 30, FY0 + 52, "AM")
        p.setPen(QPen(QColor(200, 40, 40), 0.8, Qt.DashLine))
        p.drawLine(QPointF(L1, FY0), QPointF(L1 + 60, FY0))
        label(L1 + 45, FY0 + 8, "AN")
        label(L1 - 10, FY0 + 34, "AQ")
        p.setPen(QColor(90, 90, 90))
        f.setBold(False)
        f.setPointSizeF(8.0)
        p.setFont(f)
        p.drawText(QRectF(10, 520, 340, 80), Qt.TextWordWrap,
                   "D is the wall between two bores. E is the depth of one ring, F the width of one brick or "
                   "stone, G the joint. AA: the gap between the ring and pilasters beside the arch. U: coping "
                   "stone length. Q, R and AB - AG (the tops) are on the Key (tops) page.")
        p.end()


class KeyDrawing2(QWidget):
    """The five tops, with their lettered sizes."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 560)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPainterPath, QPolygonF
        from PySide6.QtCore import QPointF, QRectF, Qt
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 250, 246))
        k = min(self.width() / 360.0, self.height() / 560.0)
        p.scale(k, k)
        f = QFont()
        f.setBold(True)
        f.setPointSizeF(8.5)
        p.setFont(f)
        dim, label = _key_tools(p)
        stone, dressed = QColor(225, 214, 192), QColor(236, 230, 216)
        edge = QPen(QColor(120, 110, 95), 0.8)

        def portal(x0, y0, w, h, top_pts):
            """A little portal: x0..x0+w, ground at y0, top edge points (x, y) left to right."""
            p.setPen(edge)
            p.setBrush(stone)
            poly =[QPointF(x0, y0)] + [QPointF(x, y) for x, y in top_pts] + [QPointF(x0 + w, y0)]
            p.drawPolygon(QPolygonF(poly))
            cx, r = x0 + w / 2.0, w * 0.17
            p.setBrush(QColor(40, 40, 44))
            op = QPainterPath()
            op.moveTo(cx - r, y0)
            op.lineTo(cx - r, y0 - h * 0.35)
            op.arcTo(QRectF(cx - r, y0 - h * 0.35 - r, 2 * r, 2 * r), 180, -180)
            op.lineTo(cx + r, y0)
            op.closeSubpath()
            p.drawPath(op)

        def title(x, y, t):
            p.setPen(QColor(60, 60, 60))
            p.drawText(QRectF(x, y, 340, 16), Qt.AlignLeft, t)
        # straight
        title(10, 4, "Straight")
        portal(15, 120, 150, 90, [(15, 40), (165, 40)])
        p.setBrush(dressed)
        p.drawRect(QRectF(12, 34, 156, 6))
        # curved
        title(190, 4, "Curved top")
        pts = [(195 + 150 * i / 20.0, 50 - 18 * math.sin(math.pi * i / 20.0)) for i in range(21)]
        portal(195, 120, 150, 90, pts)
        dim(350, 50, 350, 32, "Q", 340, 26)
        # gable
        title(10, 140, "Gable (pediment)")
        portal(15, 260, 150, 90, [(15, 190), (90, 160), (165, 190)])
        dim(172, 190, 172, 160, "Q", 182, 175)
        # stepped
        title(190, 140, "Stepped")
        portal(195, 260, 150, 90, [(195, 190), (235, 190), (235, 168), (305, 168), (305, 190), (345, 190)])
        dim(235, 160, 305, 160, "R", 270, 152)
        dim(350, 190, 350, 168, "Q", 340, 164)
        # castellated
        title(10, 290, "Castellated (battlements and towers)")
        x0, y0, w = 40.0, 470.0, 280.0
        top = [(x0, 350.0)]
        tw = 46.0
        a, b = x0 + tw, x0 + w - tw
        zt = 360.0
        top = [(x0, zt)]
        for xx, yy in crenels(a, b, zt, 22.0, 16.0, 14.0):
            top.append((xx, yy))
        top.append((x0 + w, zt))
        portal(x0, y0, w, 100, top)
        p.setBrush(QColor(228, 218, 198))
        for tx in (x0 - 6, x0 + w - tw + 6):
            pts2 = [(tx, y0)] + [(xx, yy) for xx, yy in crenels(tx, tx + tw, 326.0, tw / 3.0, tw / 3.0, 12.0)] + \
                   [(tx + tw, y0)]
            p.setPen(edge)
            p.drawPolygon(QPolygonF([QPointF(pts2[0][0], pts2[0][1])] +
                                    [QPointF(xx, yy) for xx, yy in pts2[1:-1]] + [QPointF(pts2[-1][0], pts2[-1][1])]))
        cr = crenels(a, b, zt, 22.0, 16.0, 14.0)
        dim(cr[0][0], zt - 8, cr[1][0], zt - 8, "AB", (cr[0][0] + cr[1][0]) / 2.0, zt - 18)
        dim(cr[1][0], zt + 22, cr[3][0], zt + 22, "AC", (cr[1][0] + cr[3][0]) / 2.0, zt + 32)
        dim(cr[2][0] + 3, zt, cr[2][0] + 3, zt + 14, "", 0, 0)
        label(cr[2][0] + 24, zt + 8, "AD")
        dim(x0 - 6, y0 + 10, x0 - 6 + tw, y0 + 10, "AE", x0 + 17, y0 + 20)
        dim(x0 + w + 14, zt, x0 + w + 14, 326.0, "AG", x0 + w + 28, 340)
        label(x0 + w - 20, y0 - 30, "AF")
        p.setPen(QColor(90, 90, 90))
        f.setBold(False)
        f.setPointSizeF(8.0)
        p.setFont(f)
        p.drawText(QRectF(10, 495, 340, 60), Qt.TextWordWrap,
                   "Q: how much higher the middle of the top is than its ends (0 = worked out). R: the raised "
                   "middle of a stepped top. AF: how far the towers stand out from the face.")
        p.end()


# The pictures on Start here: click one to set up that kind of portal (it fills in a preset).
PORTAL_PICTURES = [
    ("Brick, single", "Brick portal - single track"),
    ("Brick, double", "Brick portal - double track, pilasters"),
    ("Stone", "Stone portal - voussoirs, keystone and plaque"),
    ("Castellated", "Castellated portal - battlements and towers"),
    ("Classical", "Classical portal - pediment and pilasters"),
    ("Curved top", "Curved top portal - single track"),
    ("Stepped", "Stepped portal - double track"),
    ("Twin bores", "Twin bores - single track each"),
    ("Concrete", "Modern concrete portal - box"),
    ("Narrow gauge", "Narrow gauge portal - small and plain"),
]


def _portal_icon(preset, w=110, h=64):
    """A little drawing of a portal from its preset, set in a green bank."""
    from PySide6.QtGui import QPixmap, QPainter, QColor
    pm = QPixmap(w, h)
    pm.fill(QColor(236, 243, 248))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    try:
        v = dict(DEFAULTS)
        v.update(BUILTIN_PRESETS[preset])
        L_ = portal_layout(v)
        el, _pl = preview_items(L_, v)
        xs = [q[0] for it in el for q in it[0]]
        zs = [q[1] for it in el for q in it[0]]
        x0, x1, ztop = min(xs), max(xs), max(zs)
        sc = min((w - 8) / ((x1 - x0) or 1.0), (h - 10) / ((ztop * 1.12) or 1.0))
        ox = (w - (x1 - x0) * sc) / 2.0 - x0 * sc
        gy = h - 4.0
        p.setBrush(QColor(128, 168, 98))
        p.setPen(QColor(110, 150, 90))
        p.drawRect(0, int(gy - ztop * 1.08 * sc), w, h)
        draw_items(p, el, ox, gy, sc, outline=False)
    except Exception as e:
        print("Portal picture not drawn: %s" % e)
    p.end()
    return pm


class PortalPicker(QWidget):
    """Picture buttons: click the portal you want."""
    def __init__(self, on_pick, parent=None):
        super().__init__(parent)
        from PySide6.QtWidgets import QGridLayout, QToolButton
        from PySide6.QtCore import QSize, Qt
        from PySide6.QtGui import QIcon
        g = QGridLayout(self)
        g.setContentsMargins(0, 0, 0, 0)
        g.setSpacing(4)
        self.buttons = []
        for i, (lab, preset) in enumerate(PORTAL_PICTURES):
            b = QToolButton()
            try:
                b.setIcon(QIcon(_portal_icon(preset)))
                b.setIconSize(QSize(110, 64))
            except Exception as e:
                print("Portal picture not drawn: %s" % e)
            b.setText(lab)
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            b.setCheckable(True)
            b.setAutoExclusive(True)
            b.setToolTip("Set up a portal like this (%s) - you can change everything afterwards." % preset)
            b.setStyleSheet("QToolButton { padding: 2px; } QToolButton:checked { background-color: #c8e6c9; "
                            "border: 2px solid #2e7d32; border-radius: 4px; }")
            b.clicked.connect(lambda *_a, pr=preset: on_pick(pr))
            g.addWidget(b, i // 4, i % 4)
            self.buttons.append(b)


class TwoRowTabs(QWidget):
    """Pages with their tabs on two rows, so they all show without scrolling across.
    Works like a QTabWidget: addTab, setTabToolTip, currentIndex, setCurrentIndex, currentChanged."""
    try:
        from PySide6.QtCore import Signal as _Signal
        currentChanged = _Signal(int)
    except Exception:
        currentChanged = None

    def __init__(self, rows=2, parent=None):
        super().__init__(parent)
        from PySide6.QtWidgets import QGridLayout, QStackedWidget, QButtonGroup
        self._rows = rows
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        self._grid = QGridLayout()
        self._grid.setSpacing(2)
        lay.addLayout(self._grid)
        self._stack = QStackedWidget()
        try:
            from PySide6.QtWidgets import QFrame
            self._stack.setFrameShape(QFrame.StyledPanel)
        except Exception:
            pass
        lay.addWidget(self._stack, 1)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons = []
        self._group.idClicked.connect(self.setCurrentIndex)

    def _relayout(self):
        hidden = getattr(self, '_hidden', set())
        shown = [b for i, b in enumerate(self._buttons) if i not in hidden]
        n = len(shown)
        per = max(1, -(-n // self._rows))         # tabs on each row
        for b in self._buttons:
            self._grid.removeWidget(b)
        for i, b in enumerate(self._buttons):
            b.setVisible(b in shown)
        for i, b in enumerate(shown):
            self._grid.addWidget(b, i // per, i % per)

    def setTabVisible(self, i, on):
        """Shows or hides a page's tab (a hidden page can't be picked; if it was open, the first shows)."""
        self._hidden = getattr(self, '_hidden', set())
        was = i in self._hidden
        if on:
            self._hidden.discard(i)
        else:
            self._hidden.add(i)
        if was != (not on):
            self._relayout()
            if not on and self.currentIndex() == i:
                self.setCurrentIndex(0)

    def addTab(self, widget, title):
        b = QPushButton(title.replace("&", "&&"))      # "&" shown as itself, not as a shortcut mark
        b.setCheckable(True)
        b.setStyleSheet("QPushButton { padding: 3px 8px; }"
                        "QPushButton:checked { font-weight: bold; background-color: palette(base); "
                        "border: 1px solid palette(mid); border-bottom: 2px solid palette(highlight); }")
        i = len(self._buttons)
        self._group.addButton(b, i)
        self._buttons.append(b)
        self._stack.addWidget(widget)
        self._relayout()
        if i == 0:
            b.setChecked(True)
        return i

    def setTabToolTip(self, i, tip):
        if 0 <= i < len(self._buttons):
            self._buttons[i].setToolTip(tip)

    def tabText(self, i):
        return self._buttons[i].text().replace("&&", "&") if 0 <= i < len(self._buttons) else ""

    def count(self):
        return len(self._buttons)

    def currentIndex(self):
        return self._stack.currentIndex()

    def setCurrentIndex(self, i):
        try:
            i = int(i)
        except Exception:
            return
        if not 0 <= i < len(self._buttons) or i == self._stack.currentIndex() and self._buttons[i].isChecked():
            return
        self._buttons[i].setChecked(True)
        self._stack.setCurrentIndex(i)
        try:
            self.currentChanged.emit(i)
        except Exception:
            pass


class StartHere:
    """The 'Start here' page: steps to go through one at a time. Each step has its own copies of the boxes
    from the other pages ('mirrors'), kept in step with them both ways - so filling in a step fills in the
    page it belongs to, and the other pages are still there to fine-tune afterwards.
    steps: [(title, words, [item...])] where an item is one of
      ('spin', key_in_dlg_sp)              a size box from dlg.sp
      ('combo', label, combo)              a drop-down list
      ('check', tick)                      a tick box
      ('line', label, line_edit)           a text box
      ('spinint', label, int_spin_box)     a whole-number box
      ('note', words)                      a grey note
      ('button', words, callback)          a button
      ('widget', label, widget)            any widget of its own (not mirrored)
    on_show: {step number: callback} - run when that step is shown."""

    def __init__(self, dlg, page, steps, on_show=None, intro="", skip=None):
        from PySide6.QtWidgets import QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QPushButton, QWidget
        self.dlg = dlg
        self.on_show = on_show or {}
        self.skip = skip or {}
        self.pages = []
        self._sync = False
        lay = QVBoxLayout(page)
        if intro:
            li = QLabel(intro)
            li.setWordWrap(True)
            li.setStyleSheet("color: gray;")
            lay.addWidget(li)
        self.lbl_step = QLabel()
        self.lbl_step.setWordWrap(True)
        lay.addWidget(self.lbl_step)
        for title, words, items in steps:
            w = QWidget()
            fl = QFormLayout(w)
            if words:
                lw = QLabel(words)
                lw.setWordWrap(True)
                fl.addRow(lw)
            for it in items:
                try:
                    self._add(fl, it)
                except Exception as e:
                    print("Start here: a box left out: %s" % e)
            lay.addWidget(w)
            w.setVisible(False)
            self.pages.append((title, w))
        lay.addStretch(1)
        row = QHBoxLayout()
        self.b_back = QPushButton("< Back")
        self.b_next = QPushButton("Next >")
        self.b_back.clicked.connect(lambda: self.go(self.at - 1, -1))
        self.b_next.clicked.connect(lambda: self.go(self.at + 1, 1))
        self.b_next.setStyleSheet("QPushButton { background-color: #2e7d32; color: white; font-weight: bold; "
                                  "padding: 5px 14px; border-radius: 4px; }"
                                  "QPushButton:hover { background-color: #388e3c; }"
                                  "QPushButton:disabled { background-color: palette(button); color: gray; }")
        self.lbl_next = QLabel("")
        self.lbl_next.setStyleSheet("color: #2e7d32; font-weight: bold;")
        self.b_again = QPushButton("\u21ba Start again")
        self.b_again.setToolTip("Back to step 1, to pick a new bridge. What you'd set stays until you pick "
                                "another picture.")
        self.b_again.clicked.connect(lambda: self.go(0))
        row.addWidget(self.b_back)
        row.addWidget(self.b_again)
        row.addStretch(1)
        row.addWidget(self.lbl_next)
        row.addWidget(self.b_next)
        lay.addLayout(row)
        self.at = 0
        self.go(0)

    def _add(self, fl, it):
        from PySide6.QtWidgets import QLabel, QPushButton, QCheckBox, QComboBox, QDoubleSpinBox, QLineEdit, QSpinBox
        kind = it[0]
        if kind == 'warn':
            n_ = QLabel("\u26a0  " + it[1])
            n_.setWordWrap(True)
            n_.setStyleSheet("QLabel { background-color: #fff3cd; color: #7a4a00; border: 2px solid #e0a800; border-radius: 5px; padding: 6px; font-weight: bold; }")
            fl.addRow(n_)
        elif kind == 'note':
            n_ = QLabel(it[1])
            n_.setWordWrap(True)
            n_.setStyleSheet("color: gray;")
            fl.addRow(n_)
        elif kind == 'button':
            b = QPushButton(it[1])
            b.clicked.connect(lambda *_a, f=it[2]: f())
            fl.addRow(b)
        elif kind == 'widget':
            if it[1]:
                fl.addRow(it[1], it[2])
            else:
                fl.addRow(it[2])
        elif kind == 'spin':
            main, lab = self.dlg.sp[it[1]]
            m = AutoSpin()
            m.setDecimals(main.decimals())
            m.setRange(main.minimum(), main.maximum())
            m.setSuffix(main.suffix())
            m.setValue(main.value())
            m.setToolTip(main.toolTip())
            ml = QLabel(lab.text())
            ml.setToolTip(main.toolTip())
            fl.addRow(ml, m)
            self._labs = getattr(self, '_labs', [])
            self._labs.append((ml, lab))
            self._pair(m.valueChanged, lambda v, mn=main: mn.setValue(v),
                       main.valueChanged, lambda v, mi=m: mi.setValue(v), m)
            self._enable(m, main, ml)
            self._spins = getattr(self, '_spins', [])
            self._spins.append((m, main))
        elif kind == 'spinint':
            main = it[2]
            m = QSpinBox()
            m.setRange(main.minimum(), main.maximum())
            m.setValue(main.value())
            m.setToolTip(main.toolTip())
            fl.addRow(it[1], m)
            self._pair(m.valueChanged, lambda v, mn=main: mn.setValue(v),
                       main.valueChanged, lambda v, mi=m: mi.setValue(v), m)
            self._enable(m, main, fl.labelForField(m))
        elif kind == 'combo':
            main = it[2]
            m = QComboBox()
            for i in range(main.count()):
                m.addItem(main.itemText(i), main.itemData(i))
            m.setCurrentIndex(main.currentIndex())
            m.setToolTip(main.toolTip())
            fl.addRow(it[1], m)
            self._pair(m.currentIndexChanged, lambda i, mn=main: mn.setCurrentIndex(i),
                       main.currentIndexChanged, lambda i, mi=m: mi.setCurrentIndex(i), m)
            self._enable(m, main, fl.labelForField(m))
        elif kind == 'check':
            main = it[1]
            m = QCheckBox(main.text())
            m.setChecked(main.isChecked())
            m.setToolTip(main.toolTip())
            fl.addRow(m)
            self._pair(m.toggled, lambda on, mn=main: mn.setChecked(on),
                       main.toggled, lambda on, mi=m: mi.setChecked(on), m)
            self._enable(m, main)
        elif kind == 'line':
            main = it[2]
            m = QLineEdit()
            m.setText(main.text())
            m.setPlaceholderText(main.placeholderText())
            m.setToolTip(main.toolTip())
            fl.addRow(it[1], m)
            self._pair(m.textChanged, lambda t, mn=main: mn.setText(t) if mn.text() != t else None,
                       main.textChanged, lambda t, mi=m: mi.setText(t) if mi.text() != t else None, m)
            self._enable(m, main, fl.labelForField(m))

    def _pair(self, sig_m, to_main, sig_main, to_m, m):
        """Keeps a mirror and the box it copies in step, both ways, without going round in circles."""
        def a(*args):
            if self._sync:
                return
            self._sync = True
            try:
                to_main(*args)
            finally:
                self._sync = False

        def b(*args):
            if self._sync:
                return
            self._sync = True
            try:
                m.blockSignals(True)
                to_m(*args)
            finally:
                m.blockSignals(False)
                self._sync = False
        sig_m.connect(a)
        sig_main.connect(b)

    def _enable(self, m, main, lab=None):
        """Greyed out when the box it copies is (checked whenever the step is shown)."""
        self._en = getattr(self, '_en', [])
        self._en.append((m, main, lab))

    def refresh_enabled(self):
        """What doesn't apply (greyed out on its own page) is hidden here, to keep the steps simple."""
        for m, main, lab in getattr(self, '_en', []):
            try:
                on = main.isEnabled()
                m.setVisible(on)
                if lab is not None:
                    lab.setVisible(on)
            except Exception:
                pass

    def sync_ranges(self):
        """After the size boxes change between real and model mm: the copies here follow."""
        for m, main in getattr(self, '_spins', []):
            try:
                m.blockSignals(True)
                m.setDecimals(main.decimals())
                m.setRange(main.minimum(), main.maximum())
                m.setSuffix(main.suffix())
                m.setValue(main.value())
            finally:
                m.blockSignals(False)

    def _skipped(self, k):
        f = self.skip.get(k)
        try:
            return bool(f and f())
        except Exception:
            return False

    def go(self, k, way=1):
        k = max(0, min(len(self.pages) - 1, k))
        while self._skipped(k) and 0 < k < len(self.pages) - 1:
            k += 1 if way >= 0 else -1
        self.at = k
        for i, (_t, w) in enumerate(self.pages):
            w.setVisible(i == k)
        self.lbl_step.setText("<b>Step %d of %d: %s</b>" % (k + 1, len(self.pages), self.pages[k][0]))
        self.b_back.setEnabled(k > 0)
        try:
            self.b_again.setEnabled(k > 0)
        except Exception:
            pass
        self.b_next.setEnabled(k < len(self.pages) - 1)
        shown = [i for i in range(len(self.pages)) if not self._skipped(i)]
        nxt = [i for i in shown if i > k]
        try:
            if nxt:
                self.lbl_next.setText("Press Next for: %s" % self.pages[nxt[0]][0])
            else:
                self.lbl_next.setText("")
        except Exception:
            pass
        if k in shown:
            self.lbl_step.setText("<b>Step %d of %d: %s</b>" % (shown.index(k) + 1, len(shown), self.pages[k][0]))
        f = self.on_show.get(k)
        if f:
            try:
                f()
            except Exception as e:
                print("Start here: %s" % e)
        self.refresh_enabled()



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



class PortalDialog(QDialog):
    def __init__(self, cur, viewport, tool):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self.user_presets = load_presets()
        self._busy = False
        lay = QVBoxLayout(self)
        # how to use it, and what the last build did - only shown when Info is pressed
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
        self.preview = PortalPreview()
        self.left = QTabWidget()
        self.left.addTab(self.preview, "Preview")
        from PySide6.QtWidgets import QScrollArea
        for w_, t_ in ((KeyDrawing(), "Key (A - AS)"), (KeyDrawing2(), "Key (tops)")):
            sc_ = QScrollArea()
            sc_.setWidgetResizable(True)
            sc_.setWidget(w_)
            self.left.addTab(sc_, t_)
        self.left.setTabToolTip(1, "What each lettered size is.")
        self.left.setTabToolTip(2, "The tops: curved, gable, stepped and castellated, and their sizes.")
        row.addWidget(self.left, 1)
        self.tabs = TwoRowTabs(2)              # the pages' tabs on two rows, so they all show
        row.addWidget(self.tabs, 1)
        self.sp = {}
        self.page_of = {}
        self.page_start = QWidget()
        self.tabs.addTab(self.page_start, "Start here")

        self.tab_idx = {}
        self.mm_keys = {}            # the size boxes in mm: key -> (lowest, highest, decimals) in real mm
        self._unit = 1.0             # what one mm in the boxes is in real mm (the model scale, typing model mm)

        def page(title):
            w = QWidget()
            fl = QFormLayout(w)
            self.tabs.addTab(w, title)
            self.tab_idx[title] = self.tabs.count() - 1
            return fl

        def spins(fl, fields):
            for key, label, lo, hi, dec, tip, unit in fields:
                s = AutoSpin()
                s.setDecimals(dec)
                s.setRange(lo, hi)
                s.setKeyboardTracking(True)
                s.setSuffix(unit)
                lab = QLabel(label)
                s.setToolTip(tip)
                lab.setToolTip(tip)
                fl.addRow(lab, s)
                self.sp[key] = (s, lab)
                self.page_of[key] = self.tabs.count() - 1
                if unit == MM:
                    self.mm_keys[key] = (lo, hi, dec)
                s.valueChanged.connect(self.changed)

        def combo(fl, label, items, tip):
            c = QComboBox()
            for lab, k in items:
                c.addItem(lab, k)
            c.setToolTip(tip)
            lb = QLabel(label)
            lb.setToolTip(tip)
            fl.addRow(lb, c)
            c.currentIndexChanged.connect(self.changed)
            return c

        def check(fl, text, tip):
            c = QCheckBox(text)
            c.setToolTip(tip)
            fl.addRow(c)
            c.toggled.connect(self.changed)
            return c

        def intspin(fl, label, lo, hi, tip):
            s = QSpinBox()
            s.setRange(lo, hi)
            s.setToolTip(tip)
            lb = QLabel(label)
            lb.setToolTip(tip)
            fl.addRow(lb, s)
            s.valueChanged.connect(self.changed)
            return s

        def note(fl, text):
            n_ = QLabel(text)
            n_.setWordWrap(True)
            n_.setStyleSheet("color: gray;")
            fl.addRow(n_)
            return n_

        by = {f[0]: f for f in ALL_FIELDS}

        def ff(*keys):
            return [by[k] for k in keys]

        # ---- Bore
        fb = page("Bore")
        self.cb_track = QComboBox()
        for lab_, d_ in TRACKS:
            self.cb_track.addItem(lab_, lab_ if d_ else None)
        self.cb_track.setToolTip(EDDY_TIPS['Tracks'])
        lt = QLabel("Tracks")
        lt.setToolTip(EDDY_TIPS['Tracks'])
        fb.addRow(lt, self.cb_track)
        self.cb_track.currentIndexChanged.connect(self.track_picked)
        self.cb_shape = combo(fb, "Arch shape", SHAPES, EDDY_TIPS['Arch shape'])
        self.sp_bores = intspin(fb, "Bores", 1, 3, EDDY_TIPS['Bores'])
        spins(fb, BORE_FIELDS)
        note(fb, "Sizes are real-world mm - Scale Studio takes the finished portal down to your model scale.")
        # ---- Arch ring
        fr = page("Arch ring")
        self.cb_ring = combo(fr, "Ring", RING_STYLES, EDDY_TIPS['Ring'])
        self.sp_rings = intspin(fr, "Rings of bricks", 1, 8, EDDY_TIPS['Rings of bricks'])
        spins(fr, RING_FIELDS[:4])
        self.ck_key = check(fr, "Keystone", EDDY_TIPS['Keystone'])
        spins(fr, RING_FIELDS[4:])
        note(fr, "The ring is built into the face wall - one piece - and the wall is cut back to it, so Brick & "
                 "Block Studio's bricks or stone stop at the ring.")
        # ---- Portal face
        fp = page("Portal face")
        spins(fp, FACE_FIELDS)
        self.lbl_size = note(fp, "")
        # ---- Top & parapet
        ft = page("Top & parapet")
        self.cb_top = combo(ft, "Top", TOPS, EDDY_TIPS['Top'])
        spins(ft, ff('par_h', 'top_rise', 'step_w'))
        self.cb_cope = combo(ft, "Coping", COPE_STYLES, EDDY_TIPS['Coping'])
        spins(ft, ff('cope_t', 'cope_over', 'cope_len'))
        self.ck_string = check(ft, "String course across the face", EDDY_TIPS['String course across the face'])
        spins(ft, ff('str_h', 'str_out'))
        self.ck_towers = check(ft, "Towers at the ends", EDDY_TIPS['Towers at the ends'])
        spins(ft, CASTLE_FIELDS)
        # ---- Pilasters & plaque
        fd = page("Pilasters & plaque")
        self.cb_pil = combo(fd, "Pilasters", PILASTERS, EDDY_TIPS['Pilasters'])
        spins(fd, PIL_FIELDS)
        self.ck_caps = check(fd, "Caps on the pilasters", EDDY_TIPS['Caps on the pilasters'])
        self.ck_plaque = check(fd, "Plaque over the arch", EDDY_TIPS['Plaque over the arch'])
        spins(fd, PLAQUE_FIELDS)
        note(fd, "The pilasters and the plaque are part of the face wall, so they print with it. Put a name or "
                 "date on the plaque with 3D Text on Object.")
        # ---- Wing walls
        fw = page("Wing walls")
        self.cb_wing = combo(fw, "Wing walls", WINGS, EDDY_TIPS['Wing walls'])
        spins(fw, WING_FIELDS)
        self.ck_halves = check(fw, "Wing walls in two halves (brick both sides)", EDDY_TIPS['Wing walls in two halves'])
        self.ck_wcope = check(fw, "Coping on the wing walls", EDDY_TIPS['Coping on the wing walls'])
        note(fw, "The wing walls slope from the top of the face wall down to AP at their far end.")
        # ---- Tunnel lining
        fl_ = page("Tunnel lining")
        self.ck_lining = check(fl_, "Tunnel lining (going back into the hill)", EDDY_TIPS['Tunnel lining'])
        spins(fl_, LINING_FIELDS)
        self.ck_black = check(fl_, "Black inside", EDDY_TIPS['Black inside'])
        self.ck_back = check(fl_, "Close the far end", EDDY_TIPS['Close the far end'])
        self.ck_lhalves = check(fl_, "Lining in two halves (split at the crown)", EDDY_TIPS['Lining in two halves'])
        # ---- Place & print
        fz = page("Place & print")
        note(fz, "Select a line along the track, starting at the tunnel mouth and going into the hill: the "
                 "portal is built at its start, facing back along it. With nothing selected it's built at the "
                 "middle of the model.")
        self.ck_flip = check(fz, "Turn it round (face the other way)", EDDY_TIPS['Turn it round'])
        self.ck_fit = check(fz, "Make the tunnel as long as the line", EDDY_TIPS['Make the tunnel as long as the line'])
        self.cb_units = combo(fz, "Sizes typed in", UNIT_MODES,
                              "Real-world mm: every size box is the full-size portal. Model mm: every size box is "
                              "the size in your model, at the model scale below - handy when you've measured your "
                              "layout. Either way the portal is BUILT full size in IngeTrazo and Scale Studio "
                              "scales it down when you print.")
        self.cb_scale = combo(fz, "Model scale", MODEL_SCALES,
                              "Your model's scale - used for typing sizes in model mm and for the model sizes "
                              "shown. Use the same scale in Scale Studio when you print.")
        spins(fz, [('custom_scale', "Custom scale   1 :", 1.0, 5000.0, 1,
                    "Your own scale, as 1 : this number (e.g. 80 for 1:80).", "")])
        self.lbl_units = note(fz, "")
        self.lbl_units.setStyleSheet("QLabel { background-color: #fff3cd; color: #7a4a00; border: 2px solid #e0a800; border-radius: 5px; padding: 6px; font-weight: bold; }")
        for w_ in (self.cb_units, self.cb_scale):
            w_.currentIndexChanged.connect(lambda *_a: self.apply_units(True))
        self.sp['custom_scale'][0].valueChanged.connect(lambda *_a: self.apply_units(True))
        self.ck_split = check(fz, "Split the face down the middle (for a small print bed)",
                              EDDY_TIPS['Split the face down the middle'])
        self.ck_paint = check(fz, "Paint the pieces (stone, coping, black inside)", EDDY_TIPS['Paint the pieces'])
        note(fz, PRINT_NOTE + " The face wall prints lying on its back; the lining standing on its end.")

        # ---- presets
        prow = QHBoxLayout()
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        prow.addWidget(self.cb_preset, 1)
        b_up = QPushButton("▲")
        b_up.setToolTip("Moves the preset you have open up the list, so you can put your presets in your own order.")
        b_dn = QPushButton("▼")
        b_dn.setToolTip("Moves the preset you have open down the list.")
        for b_ in (b_up, b_dn):
            b_.setFixedWidth(28)
            prow.addWidget(b_)
        b_up.clicked.connect(lambda: self.move_preset(-1))
        b_dn.clicked.connect(lambda: self.move_preset(1))
        b_save = QPushButton("Save")
        b_saveas = QPushButton("Save as...")
        self.btn_preset_save = b_save
        b_del = QPushButton("Delete")
        b_dir = QPushButton("Folder")
        for b in (b_save, b_saveas, b_del, b_dir):
            prow.addWidget(b)
        lay.addLayout(prow)
        brow = QHBoxLayout()
        self.b_build = QPushButton("Build the portal")
        self.b_build.setDefault(True)
        b_close = QPushButton("Close")
        self.cb_lasttab = QCheckBox("Open at the last page used")
        self.cb_lasttab.setToolTip("Ticked, the window opens at the page you had open last time.")
        st = _ui_settings()
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        if self.cb_lasttab.isChecked():
            try:
                self.tabs.setCurrentIndex(int(st.get('tab', 0)))
            except Exception:
                pass
        self.tabs.currentChanged.connect(lambda i: _ui_settings_save(tab=int(i)))
        self.cb_lasttab.toggled.connect(lambda on: _ui_settings_save(remember_tab=bool(on)))
        brow.addWidget(self.b_build)
        brow.addStretch(1)
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.setChecked(False)
        self.b_info.setToolTip("Shows how to use it, and what the last portal you built came out like.")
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
        self.refresh_presets()
        self.set_values(cur)
        self._sel_names = None
        self._lit = []
        try:
            from PySide6.QtCore import QTimer
            self._sel_timer = QTimer(self)
            self._sel_timer.timeout.connect(self.watch_selection)
            self._sel_timer.start(400)
        except Exception:
            pass
        last = _ui_settings().get('last_preset')
        if last and last in self.preset_order():
            self.refresh_presets(select=last)
        self.make_start_here()

    def make_start_here(self):
        """The 'Start here' page: a tunnel mouth in a few steps."""
        self.lbl_picked = QLabel()
        self.lbl_picked.setWordWrap(True)

        def picked():
            try:
                scene = getattr(self.viewport, 'scene', None)
                n = len(selected_lines(scene)) if scene is not None else 0
            except Exception:
                n = 0
            if n:
                self.lbl_picked.setText("A line is selected - the portal goes at its start, the tunnel along it.")
                self.lbl_picked.setStyleSheet("color: #2e7d32;")
            else:
                self.lbl_picked.setText("No line selected - it'll go at the middle of the model.")
                self.lbl_picked.setStyleSheet("color: #b35900;")
        try:
            from PySide6.QtCore import QTimer
            self._pick_timer = QTimer(self)
            self._pick_timer.timeout.connect(picked)
            self._pick_timer.start(700)
        except Exception:
            pass
        picked()
        self.lbl_size2 = QLabel("")
        self.lbl_size2.setWordWrap(True)
        self.lbl_size2.setStyleSheet("color: gray;")
        self.picker = PortalPicker(self.pick_portal)
        steps = [
            ("What sort of portal", "Click the portal you want to make - it fills everything in, and the next "
                                    "steps fit it to your railway.",
             [('widget', None, self.picker), ('combo', "Or a preset", self.cb_preset),
              ('note', "Brick or stone: you choose the look afterwards, with Brick & Block Studio."),
              ('combo', "Type sizes in", self.cb_units), ('combo', "Model scale", self.cb_scale),
              ('spin', 'custom_scale'),
              ('warn', "Whichever you pick, the portal is BUILT FULL SIZE (real world) in IngeTrazo. Scale "
                       "Studio scales it down when you print - set the SAME scale there.")]),
            ("The bore", "The hole the trains go through: pick the tracks to fill it in, or type your own sizes.",
             [('combo', "Tracks", self.cb_track), ('combo', "Arch shape", self.cb_shape),
              ('spinint', "Bores", self.sp_bores), ('spin', 'span'), ('spin', 'span2'), ('spin', 'span3'),
              ('spin', 'wall_h'), ('spin', 'rise'), ('spin', 'pier'),
              ('note', "Check your trains fit: the bore width (A) and the height to the top of the arch must "
                       "clear your biggest loco.")]),
            ("The portal face", "The wall the tunnel comes out of. Leave L and M at 0 and they're worked out "
                                "from the opening.",
             [('spin', 'port_w'), ('spin', 'port_h'), ('combo', "Top", self.cb_top), ('spin', 'par_h'),
              ('spin', 'top_rise'), ('widget', None, self.lbl_size2)]),
            ("Arch ring", "What the ring round the opening looks like.",
             [('combo', "Ring", self.cb_ring), ('spinint', "Rings of bricks", self.sp_rings),
              ('check', self.ck_key)]),
            ("Decoration", "Dress the face up - or leave it plain.",
             [('combo', "Pilasters", self.cb_pil), ('check', self.ck_string), ('check', self.ck_plaque),
              ('check', self.ck_towers),
              ('note', "Fine-tune the pilasters, plaque and battlements on their own pages.")]),
            ("Wing walls", "The walls each side, holding back the sides of the cutting.",
             [('combo', "Wing walls", self.cb_wing), ('spin', 'wing_len'), ('spin', 'wing_ang'),
              ('spin', 'wing_end')]),
            ("Into the hill", "The tunnel going back behind the face, so it looks like a real tunnel.",
             [('check', self.ck_lining), ('spin', 'depth'), ('check', self.ck_black), ('check', self.ck_back)]),
            ("Where it goes", "Select a line along the track, starting at the tunnel mouth and going into the "
                              "hill - or nothing for the middle of the model.",
             [('widget', None, self.lbl_picked), ('check', self.ck_flip), ('check', self.ck_fit)]),
            ("Build it", "Build the portal.",
             [('button', "Build the portal", lambda: self.tool.build(self)),
              ('button', "↺ Start a new portal", lambda: self.start.go(0)),
              ('note', "What it made shows under Info. Next: brick the face and wing walls with Brick & Block "
                       "Studio, then Scale Studio to print. Everything is on the pages to the right to "
                       "fine-tune.")]),
        ]
        try:
            self.start = StartHere(self, self.page_start, steps, on_show={7: picked},
                                   intro="Go through the steps with Next - each one fills in the pages to the "
                                         "right, so you can fine-tune them there afterwards.")
        except Exception as e:
            print("%s: 'Start here' page not made: %s" % (PLUGIN_NAME, e))
        self.changed()

    def pick_portal(self, name):
        """A picture clicked on Start here: that kind of portal, keeping the units, scale and placing."""
        d = BUILTIN_PRESETS.get(name)
        if not d:
            return
        cur = self.values()
        keep = {k: cur[k] for k in ('units', 'model_scale', 'custom_scale', 'flip', 'fit_depth', 'paint',
                                    'split_face') if k in cur}
        new = dict(DEFAULTS)
        new.update(d)
        new.update(keep)
        self.set_values(new)

    def track_picked(self, *_):
        name = self.cb_track.currentData()
        d = dict(TRACKS).get(name) if name else None
        if not d:
            return
        cur = self.values()
        cur.update(d)
        self.set_values(cur)
        self.cb_track.blockSignals(True)
        self.cb_track.setCurrentIndex(0)
        self.cb_track.blockSignals(False)

    def _scale(self):
        """The model scale as 1 : this."""
        try:
            sc = float(self.cb_scale.currentData() or 0.0)
            if sc < 0:
                sc = float(self.sp['custom_scale'][0].value())
            return max(sc, 1.0)
        except Exception:
            return 80.0

    def apply_units(self, convert=True):
        """Real-world or model mm in the size boxes. The sizes stay the same portal: the boxes are
        changed over (range, decimals, the 'mm (model)' after the number) and filled in again."""
        if getattr(self, '_in_units', False) or not hasattr(self, 'cb_units'):
            return
        if convert and self._busy:
            convert = False
        self._in_units = True
        try:
            real = self.values() if convert else None
            model = self.cb_units.currentData() == 'model'
            self._unit = self._scale() if model else 1.0
            u = self._unit
            for key, (lo, hi, dec) in self.mm_keys.items():
                s_ = self.sp[key][0]
                s_.blockSignals(True)
                s_.setDecimals(2 if model else dec)
                s_.setRange(lo / u if lo > 0 else 0.0, hi / u)
                s_.setSuffix(MM_MODEL if model else MM)
                s_.blockSignals(False)
            sc_custom = self.cb_scale.currentData() is not None and self.cb_scale.currentData() < 0
            self.sp['custom_scale'][0].setEnabled(sc_custom)
            if hasattr(self, 'lbl_units'):
                self.lbl_units.setText(
                    "⚠  " + ("You're typing MODEL sizes at 1:%g. " % self._scale() if model else
                                  "You're typing REAL-WORLD (full-size) sizes. ") +
                    "Either way the portal is BUILT FULL SIZE in IngeTrazo. Scale Studio scales it down when "
                    "you print - set the SAME scale there.")
            st_ = getattr(self, 'start', None)
            if st_ is not None:
                st_.sync_ranges()
            if convert:
                self.set_values(real)
        finally:
            self._in_units = False

    # ---- values ----
    def values(self):
        v = dict(shape=self.cb_shape.currentData() or 'semi', ring_style=self.cb_ring.currentData() or 'brick',
                 rings=int(self.sp_rings.value()), bores=int(self.sp_bores.value()),
                 keystone=self.ck_key.isChecked(), top=self.cb_top.currentData() or 'straight',
                 cope_style=self.cb_cope.currentData() or 'saddle', string=self.ck_string.isChecked(),
                 towers=self.ck_towers.isChecked(), pilasters=self.cb_pil.currentData() or 'none',
                 pil_caps=self.ck_caps.isChecked(), plaque=self.ck_plaque.isChecked(),
                 wing=self.cb_wing.currentData() or 'none', wing_halves=self.ck_halves.isChecked(),
                 wing_cope=self.ck_wcope.isChecked(), lining=self.ck_lining.isChecked(),
                 black=self.ck_black.isChecked(), back_plate=self.ck_back.isChecked(),
                 lin_halves=self.ck_lhalves.isChecked(), split_face=self.ck_split.isChecked(),
                 flip=self.ck_flip.isChecked(), fit_depth=self.ck_fit.isChecked(), paint=self.ck_paint.isChecked(),
                 model_scale=self.cb_scale.currentData() if self.cb_scale.currentData() is not None else 80.0,
                 units=self.cb_units.currentData() or 'real')
        u = getattr(self, '_unit', 1.0)
        for key, (s, _) in self.sp.items():
            v[key] = float(s.value()) * (u if key in self.mm_keys else 1.0)
        return v

    def set_values(self, d):
        self._busy = True
        try:
            for cb, key in ((self.cb_shape, 'shape'), (self.cb_ring, 'ring_style'), (self.cb_top, 'top'),
                            (self.cb_cope, 'cope_style'), (self.cb_pil, 'pilasters'), (self.cb_wing, 'wing'),
                            (self.cb_scale, 'model_scale'), (self.cb_units, 'units')):
                i_ = cb.findData(d.get(key, DEFAULTS[key]))
                cb.setCurrentIndex(max(0, i_))
            self.sp['custom_scale'][0].setValue(float(d.get('custom_scale', DEFAULTS['custom_scale'])))
            self.apply_units(False)
            for sb, key in ((self.sp_rings, 'rings'), (self.sp_bores, 'bores')):
                sb.setValue(int(d.get(key, DEFAULTS[key])))
            for c, key in ((self.ck_key, 'keystone'), (self.ck_string, 'string'), (self.ck_towers, 'towers'),
                           (self.ck_caps, 'pil_caps'), (self.ck_plaque, 'plaque'), (self.ck_halves, 'wing_halves'),
                           (self.ck_wcope, 'wing_cope'), (self.ck_lining, 'lining'), (self.ck_black, 'black'),
                           (self.ck_back, 'back_plate'), (self.ck_lhalves, 'lin_halves'),
                           (self.ck_split, 'split_face'), (self.ck_flip, 'flip'), (self.ck_fit, 'fit_depth'),
                           (self.ck_paint, 'paint')):
                c.setChecked(bool(d.get(key, DEFAULTS[key])))
            u = self._unit
            for key, (s, _) in self.sp.items():
                s.setValue(float(d.get(key, DEFAULTS[key])) / (u if key in self.mm_keys else 1.0))
        finally:
            self._busy = False
        self.changed()

    def changed(self, *_):
        if self._busy:
            return
        v = self.values()
        try:
            L_ = portal_layout(v)
        except Exception as e:
            L_ = None
            self.lbl_size.setText(str(e))
        # boxes left at 0 show what they come to
        try:
            if not hasattr(self, '_lab_base'):
                self._lab_base = {}
            for k_, val in _auto_sizes(v, L_).items():
                box_, lab_ = self.sp[k_]
                base_ = self._lab_base.setdefault(k_, lab_.text())
                box_._auto = (val / self._unit) if val else val
                t_ = (("auto %.1f mm" % (val / self._unit)) if self._unit > 1.0 else ("auto %.0f mm" % val)) \
                    if val else "auto"
                want_ = base_ + ("   (0 = %s)" % t_ if box_.value() <= box_.minimum() else "")
                if lab_.text() != want_:
                    lab_.setText(want_)
        except Exception:
            pass
        _ui_settings_save(last_values={k: v[k] for k in DEFAULTS if k in v})   # opens like this next time
        style, top, shape = v['ring_style'], v['top'], v['shape']
        self.sp_rings.setEnabled(style in ('brick', 'plain'))
        for k in ('vous_w', 'joint'):
            self.sp[k][0].setEnabled(style in ('brick', 'stone'))
        self.sp['ring_depth'][0].setEnabled(style != 'none')
        self.sp['ring_proud'][0].setEnabled(style != 'none')
        self.ck_key.setEnabled(style in ('brick', 'stone') and shape != 'flat')
        for k in ('key_w', 'key_up'):
            self.sp[k][0].setEnabled(self.ck_key.isEnabled() and v['keystone'])
        self.sp['rise'][0].setEnabled(shape in ('segmental', 'elliptical', 'pointed', 'tudor'))
        self.sp['pier'][0].setEnabled(v['bores'] > 1)
        if 'span2' in self.sp:
            self.sp['span2'][0].setEnabled(v['bores'] > 1)
        if 'span3' in self.sp:
            self.sp['span3'][0].setEnabled(v['bores'] > 2)
        castle = top == 'castle'
        self.sp['top_rise'][0].setEnabled(top in ('arched', 'gable', 'stepped'))
        self.sp['step_w'][0].setEnabled(top == 'stepped')
        self.cb_cope.setEnabled(not castle)
        for k in ('cope_t', 'cope_over', 'cope_len'):
            self.sp[k][0].setEnabled(not castle or v['wing'] != 'none')
        for k in ('str_h', 'str_out'):
            self.sp[k][0].setEnabled(v['string'])
        self.ck_towers.setEnabled(castle)
        for k in ('merlon_w', 'crenel_w', 'crenel_d'):
            self.sp[k][0].setEnabled(castle)
        for k in ('tower_w', 'tower_out', 'tower_up'):
            self.sp[k][0].setEnabled(castle and v['towers'])
        pil = v['pilasters'] != 'none'
        for k in ('pil_w', 'pil_out', 'pil_up'):
            self.sp[k][0].setEnabled(pil)
        self.sp['pil_gap'][0].setEnabled(v['pilasters'] in ('arch', 'both'))
        self.ck_caps.setEnabled(pil)
        for k in ('pq_w', 'pq_h', 'pq_out', 'pq_gap'):
            self.sp[k][0].setEnabled(v['plaque'])
        wing = v['wing'] != 'none'
        for k in ('wing_len', 'wing_end', 'wing_t'):
            self.sp[k][0].setEnabled(wing)
        self.sp['wing_ang'][0].setEnabled(v['wing'] == 'splayed')
        self.ck_halves.setEnabled(wing)
        self.ck_wcope.setEnabled(wing)
        for w_ in (self.sp['depth'][0], self.sp['lin_t'][0], self.ck_black, self.ck_back, self.ck_lhalves):
            w_.setEnabled(v['lining'])
        if L_ is not None:
            sc = self._scale()
            t_ = ("The portal is %.0f mm wide and %.0f mm high, the opening %.0f mm to the top of the arch. At "
                   "1:%g that's %.1f x %.1f mm (the opening %.1f mm high)." % (
                       L_.X, L_.height, L_.H + L_.rise, sc, L_.X / sc, L_.height / sc, (L_.H + L_.rise) / sc))
            if L_.problems:
                t_ += "\n" + "\n".join(L_.problems)
            self.lbl_size.setText(t_)
            try:
                self.lbl_size2.setText(t_)
            except Exception:
                pass
        try:
            st_ = getattr(self, 'start', None)
            if st_ is not None:
                for ml_, lab_ in getattr(st_, '_labs', []):
                    if ml_.text() != lab_.text():
                        ml_.setText(lab_.text())
                st_.refresh_enabled()
        except Exception:
            pass
        self.preview.show_portal(v)

    def watch_selection(self):
        """For a piece of ours selected in the model, lights up the boxes that set it."""
        try:
            if not self.isVisible():
                return
            scene = getattr(self.viewport, 'scene', None)
            sel = _items(getattr(scene, 'selection', None)) if scene is not None else []
            names = tuple(str(getattr(e, 'name', '') or '') for e in sel)
        except Exception:
            return
        if names == self._sel_names:
            return
        self._sel_names = names
        keys = []
        for nm in names:
            for k_ in piece_keys(nm):
                if k_ not in keys:
                    keys.append(k_)
        self.light_up(keys)

    def light_up(self, keys):
        for s_, lab_ in self._lit:
            try:
                s_.setStyleSheet("")
                lab_.setStyleSheet("")
            except Exception:
                pass
        self._lit = []
        for k_ in keys:
            if k_ in self.sp:
                s_, lab_ = self.sp[k_]
                s_.setStyleSheet("background-color: #fff3a0;")
                lab_.setStyleSheet("background-color: #fff3a0; font-weight: bold;")
                self._lit.append((s_, lab_))
        if keys and keys[0] in self.page_of:
            try:
                self.tabs.setCurrentIndex(self.page_of[keys[0]])
            except Exception:
                pass

    def show_report(self, text, bad=False):
        self.lbl_report.setStyleSheet("color: %s;" % ("#b35900" if bad else "#2e7d32"))
        self.lbl_report.setText(text)
        self.lbl_report.setVisible(True)
        if not self.b_info.isChecked():
            self.b_info.setText("Info (!)" if bad else "Info (new)")
            self.b_info.setStyleSheet("font-weight: bold; color: %s;" % ("#b35900" if bad else "#2e7d32"))

    def toggle_info(self, on):
        self.info_box.setVisible(bool(on))
        if on:
            self.b_info.setText("Info")
            self.b_info.setStyleSheet("")
        try:
            self.adjustSize()
        except Exception:
            pass

    # ---- presets ----
    def preset_order(self):
        names = list(BUILTIN_PRESETS) + sorted(n for n in self.user_presets if n not in BUILTIN_PRESETS)
        order = [n for n in _ui_settings().get('preset_order', []) if n in names]
        return order + [n for n in names if n not in order]

    def refresh_presets(self, select=None):
        self.cb_preset.blockSignals(True)
        self.cb_preset.clear()
        self.cb_preset.addItem("-- Custom --", None)
        for name in self.preset_order():
            self.cb_preset.addItem(name + ("  (built-in)" if name in BUILTIN_PRESETS else ""), name)
        for i in range(self.cb_preset.count()):
            if select and self.cb_preset.itemData(i) == select:
                self.cb_preset.setCurrentIndex(i)
        self.cb_preset.blockSignals(False)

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
            self.refresh_presets(select=name)

    def apply_preset(self, *_):
        name = self.cb_preset.currentData()
        _ui_settings_save(last_preset=name or None)
        d = None
        if name and name in BUILTIN_PRESETS:
            d = dict(BUILTIN_PRESETS[name])
        elif name and name in self.user_presets:
            d = dict(self.user_presets[name])
        if d is None:
            return
        cur = self.values()
        for k in cur:
            d.setdefault(k, cur[k])
        self.set_values(d)

    def save_preset(self):
        name = self.cb_preset.currentData()
        if name and name in self.user_presets and name not in BUILTIN_PRESETS:
            if self.save_preset_as(quiet_name=name):
                try:
                    from PySide6.QtCore import QTimer
                    self.btn_preset_save.setText("Saved")
                    QTimer.singleShot(1500, lambda: self.btn_preset_save.setText("Save"))
                except Exception:
                    pass
        else:
            self.save_preset_as(prefill=(name + " (my copy)") if name else "")

    def delete_preset(self):
        name = self.cb_preset.currentData()
        if not name or name not in self.user_presets or name in BUILTIN_PRESETS:
            QMessageBox.information(self, PLUGIN_NAME, "Pick one of your own presets to delete "
                                    "(built-in presets can't be deleted).")
            return
        if QMessageBox.question(self, PLUGIN_NAME, "Delete preset '%s'?" % name) != QMessageBox.Yes:
            return
        try:
            os.remove(os.path.join(PRESET_DIR, _safe_name(name) + ".json"))
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not delete it:\n%s" % e)
            return
        self.user_presets = load_presets()
        self.refresh_presets()
        if _ui_settings().get('last_preset') == name:
            _ui_settings_save(last_preset=None)

    def open_folder(self):
        try:
            os.makedirs(PRESET_DIR, exist_ok=True)
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(PRESET_DIR))
        except Exception as e:
            QMessageBox.information(self, PLUGIN_NAME, "Presets folder:\n%s\n\n(%s)" % (PRESET_DIR, e))

    def save_preset_as(self, prefill="", quiet_name=None):
        if quiet_name:
            name, ok = quiet_name, True
        else:
            name, ok = QInputDialog.getText(self, "Save preset", "Preset name:", QLineEdit.Normal, prefill)
        name = (name or "").strip()
        if not ok or not name:
            return False
        if name in BUILTIN_PRESETS:
            QMessageBox.warning(self, PLUGIN_NAME, "That name is used by a built-in preset.")
            return False
        if not quiet_name and name in self.user_presets and QMessageBox.question(
                self, PLUGIN_NAME, "Preset '%s' already exists. Overwrite it?" % name) != QMessageBox.Yes:
            return False
        try:
            save_preset(name, self.values())
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not save the preset:\n%s" % e)
            return False
        self.user_presets = load_presets()
        self.refresh_presets(select=name)
        _ui_settings_save(last_preset=name)
        return True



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


def _edge_ends(e):
    for a, b in (('v1', 'v2'), ('a', 'b'), ('start', 'end')):
        pa, pb = getattr(e, a, None), getattr(e, b, None)
        if pa is not None and pb is not None:
            pa, pb = _pos(pa), _pos(pb)
            if pa is not None and pb is not None:
                return pa, pb
    vs = _items(getattr(e, 'vertices', None))
    if len(vs) == 2:
        pa, pb = _pos(vs[0]), _pos(vs[1])
        if pa is not None and pb is not None:
            return pa, pb
    return None


def selected_lines(scene):
    out = []
    for e in _items(getattr(scene, 'selection', None)):
        if getattr(e, 'mesh', None) is not None or hasattr(e, 'loop'):
            continue
        vs = getattr(e, 'vertices', None)
        if vs is not None and not callable(vs) and len(_items(vs)) >= 3:
            continue
        ends = _edge_ends(e)
        if ends and v_len(v_sub(ends[0], ends[1])) > 1e-9:
            out.append(ends)
    return out


def _paint_attrs(scene, name, rgb):
    """The face paint for a kind of piece: a material of its own in the document, set to rgb."""
    colour = (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
    mname = "Eddy - Tunnel " + name
    mats = getattr(scene, 'materials', None)
    if mats is not None:
        try:
            mat = mats.get(mname)
            if mat is None:
                from core.materials import Material
                mat = mats[mname] = Material(mname, color=colour, opacity=1.0)
            return dict(mat.face_attrs())
        except Exception as e:
            print("%s: colour: %s" % (PLUGIN_NAME, e))
    return {"color": colour}


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))



# ---------------------------------------------------------------------------
# Tool
# ---------------------------------------------------------------------------
class TunnelPortalsTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+O"
    description = "Tunnel mouths: the face wall with its arch ring, parapet and coping, pilasters or " \
                  "battlements and towers, a plaque, wing walls, and the tunnel going back into the hill - " \
                  "single, double or narrow gauge, one bore or twin."

    _dialog = None

    def on_activate(self, viewport):
        dlg = TunnelPortalsTool._dialog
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
            cur.update({k: last[k] for k in DEFAULTS if k in last})     # the last settings used
        dlg = PortalDialog(cur, viewport, self)
        TunnelPortalsTool._dialog = dlg

        def closed(*_):
            TunnelPortalsTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)  # eddy-window
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    def build(self, dlg):
        v = dlg.values()
        _ui_settings_save(last_values={k: v[k] for k in DEFAULTS if k in v})
        scene = getattr(dlg.viewport, 'scene', None)
        if scene is None:
            return
        lines = selected_lines(scene)
        where, fitted = "at the middle of the model", ""
        try:
            if lines:
                a, b = lines[0]
                a = (a[0] / SCALE, a[1] / SCALE, a[2] / SCALE)
                b = (b[0] / SCALE, b[1] / SCALE, b[2] / SCALE)
                if v.get('flip'):
                    a, b = b, a
                run_ = math.hypot(b[0] - a[0], b[1] - a[1])
                if run_ < 1.0:
                    QMessageBox.information(dlg, PLUGIN_NAME, "The line you selected goes straight up - draw it "
                                                              "along the track, from the tunnel mouth into the hill.")
                    return
                ang = math.atan2(b[1] - a[1], b[0] - a[0])
                if v.get('fit_depth') and v.get('lining', True):
                    d_ = run_ - _f(v, 'face_t')
                    if d_ < 100.0:
                        QMessageBox.warning(dlg, PLUGIN_NAME, "The line is only %.0f mm long - too short for the "
                                                              "tunnel. Untick 'Make the tunnel as long as the "
                                                              "line', or draw a longer line." % run_)
                        return
                    v['depth'] = d_
                    fitted = " The tunnel was made %.0f mm deep, to reach the end of the line." % d_
                place = (a[0], a[1], a[2], ang)
                where = "at the start of your line"
            else:
                place = (0.0, 0.0, 0.0, math.pi / 2.0)
            L_ = portal_layout(v)
            pieces, notes = portal_pieces(L_, v)
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't work out the portal:\n%s" % e)
            return
        top = "Tunnel portal - %s, %s" % ("1 bore" if L_.n == 1 else "%d bores" % L_.n,
                                         TOP_NAMES.get(L_.top, L_.top))
        n_made = self.add_to_scene(dlg.viewport, pieces, top, world_mapper(place), v)
        if n_made is None:
            return
        sc = dlg._scale()
        msg = ("Built a tunnel portal %s: %.1f m wide and %.1f m high (%.0f x %.0f mm at 1:%g) - %d pieces.%s" % (
            where, L_.X / 1000.0, L_.height / 1000.0, L_.X / sc, L_.height / sc, sc, len(pieces), fitted))
        msg += ("\nBrick the face and wing walls with Brick & Block Studio - the bricks stop at the arch ring."
                "%s" % (" Put a name or date on the plaque with Text on Object." if L_.plaque else ""))
        if lines:
            msg += " If it faces the wrong way, Undo, tick 'Turn it round' and build again."
        msg += "\n" + PRINT_NOTE
        probs = list(dict.fromkeys(L_.problems + notes))
        if probs:
            msg += "\n" + "\n".join(probs)
        dlg.show_report(msg, bad=bool(L_.problems))

    def add_to_scene(self, viewport, pieces, top_name, mapper, v):
        """A top group (the portal) holding a group for each piece - so every piece is one of its own
        for Scale Studio, and lies flat on the bed by itself."""
        stats = {'faces': 0, 'errors': 0, 'err': None}
        tol = 1e-7
        paint = bool(v.get('paint', True))
        black = bool(v.get('black', True))

        def make_group(Group, mesh, name):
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

        def holder(Group, name, kids):
            try:
                h = Group(name=name)
                if hasattr(h, 'adopt'):
                    h.adopt(kids)
                else:
                    h.children = kids
                h.component = False
                return h
            except Exception:
                return None

        def mutate(scene):
            from core.mesh import Mesh
            from core.group import Group
            attrs = {}
            loose = []
            for name, typ, so in pieces:
                # which way its outside looks, in the model - for Brick & Block Studio
                out_ = getattr(so, 'outside', None) if getattr(so, 'wall', False) else None
                if out_ is not None:
                    o0, o1 = mapper((0.0, 0.0, 0.0)), mapper(out_)
                    out_ = [o1[i] - o0[i] for i in range(3)]
                so = so.mapped(mapper)
                mesh = Mesh()
                verts = {}

                def vx(q):
                    k = (round(q[0] / tol), round(q[1] / tol), round(q[2] / tol))
                    if k not in verts:
                        verts[k] = VertexWrapper(*q)
                    return verts[k]
                made = 0
                for fi, pts in enumerate(so.faces):
                    try:
                        hs = [[vx(q) for q in h] for h in so.holes.get(fi, ())]
                        if hs:
                            try:
                                mesh.add_face([vx(q) for q in pts], hs)
                            except TypeError:
                                f_ = mesh.add_face([vx(q) for q in pts])
                                for h in hs:
                                    mesh.add_hole(f_, h)
                        else:
                            mesh.add_face([vx(q) for q in pts])
                        made += 1
                    except Exception as e:
                        stats['errors'] += 1
                        stats['err'] = e
                if not made:
                    continue
                stats['faces'] += made
                if paint:
                    pn, rgb = BLACK if (typ in ('lining', 'back') and black) else PAINT.get(typ, PAINT['face'])
                    if pn not in attrs:
                        attrs[pn] = _paint_attrs(scene, pn, rgb)
                    for f_ in _items(getattr(mesh, 'faces', None)):
                        try:
                            a_ = dict(getattr(f_, 'attrs', None) or {})
                            a_.update(attrs[pn])
                            f_.attrs = a_
                        except Exception:
                            pass
                g = make_group(Group, mesh, name)
                g.component = False
                try:
                    if not isinstance(getattr(g, 'ext', None), dict):
                        g.ext = {}
                    if out_ is not None:
                        g.ext[OUTSIDE_KEY] = out_      # Brick & Block Studio walls this face
                    else:
                        g.ext[NOT_WALL_KEY] = True     # not a wall: no walling on it
                except Exception:
                    pass
                loose.append(g)
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be created (%s)." % stats['err'])
            top = holder(Group, top_name, loose)
            for g in ([top] if top is not None else loose):
                _ed3d_organise(scene, g)
                if hasattr(scene, 'add_group') and top is None:
                    scene.add_group(g)
                else:
                    scene.groups.append(g)
        try:
            viewport.history.execute(SnapshotImport(mutate))
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add the portal:\n%s" % e)
            return None
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        if stats['errors']:
            print("%s: %d faces couldn't be made (%s)" % (PLUGIN_NAME, stats['errors'], stats['err']))
        return stats['faces']


def run(viewport=None):
    TunnelPortalsTool().on_activate(viewport)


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
