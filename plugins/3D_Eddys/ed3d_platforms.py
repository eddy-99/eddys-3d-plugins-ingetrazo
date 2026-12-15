# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Platforms for IngeTrazo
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
3D Platforms - railway platforms for IngeTrazo, ready to print
Brick (Victorian), stone, brick with arches going through under it, timber on trestles, concrete posts
and slabs, or modern (concrete with a yellow line and tactile paving). Side or island platforms, with
the coping hanging over the track, a painted edge line, square ends or ramps down to the ground.

  Where    Select a line along the platform edge (or the middle of the track) and it's built along
           it - straights and curves joined together are followed all the way, the platform turning
           where it's cut into lengths. With nothing selected it's built at the middle of the model.
  Print    Every piece is its own group; the face, back and end walls are marked for Brick & Block
           Studio; long pieces are cut into lengths that fit your print bed.

Sizes are real-world mm (or model mm at your scale) - the platform is built full size and Scale
Studio takes it down to your model scale. Ctrl+Alt+Shift+Z.

Version 1.0: the first version - six kinds of platform, side or island, ramps, edge lines and tactile
paving, built along your own line, with the window laid out like Eddy's other plugins (Start here,
presets, Key, Info). Its line following, arch rings and pieces come from 3D Bridges & Arches.
"""

import os
import json
import math
import copy
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QDoubleSpinBox, QComboBox, QCheckBox,
    QPushButton, QLabel, QMessageBox, QWidget, QInputDialog, QSpinBox, QTabWidget, QLineEdit
)

PLUGIN_NAME = "3D Platforms"
VERSION = "1.5"           # 1.5: the arches can stop part way in (Arches page, How far the arches go in - 0 = right through), closed off at the back like recesses or stores; 1.4: the arches go right through under the platform - the same openings in the back wall (with rings), a curved barrel under each arch and the pier sides below the springing - instead of a grey plate behind them (which left a gap under the surface); 1.3: the end walls go right up to the coping and the surface (they stopped short, leaving a gap) and follow the slope of a ramp; 1.2: the arches in the face are notches in the bottom of the wall instead of holes touching its edge, which left stray faces at the bottom of each arch; 1.1: nothing overlaps - the timber frames are one clean outline each (posts, beam and braces), the deck planks one piece with the cross beams their own pieces between the frames, the concrete posts part of the slab wall, the arch rings sit on the face (not in it), the tactile strip sits in the surface, the end walls clear the arch recess and ramp; no edge line pieces (paint them on the coping); 1.0: the first version

OUTSIDE_KEY = "ed3d_outside"        # read by 3D Brick & Block Studio (7.3): the way a piece's outside looks
NOT_WALL_KEY = "ed3d_not_wall"      # ... and pieces that get no walling at all
SCALE = 0.001             # IngeTrazo stores metres; the platform is worked out in real-world mm
PRESET_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Platforms")
UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_platforms.json")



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
    for a in ('outside', 'wall', 'flat_world', 'print_piece', 'outside_world'):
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


_XCLIP = [None]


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


def _norm2(x, z):
    d = math.hypot(x, z) or 1.0
    return (x / d, z / d)


HORSESHOE_DEG = 25.0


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


def _shift(poly, dx, dz):
    return [(x + dx, z + dz) for x, z in poly]


def _mark(so, outside=None):
    """Tells Brick & Block Studio about a piece: outside = the way its outside face looks (square to
    the bridge), or None for a piece that's not a wall (no walling on it)."""
    if so is not None:
        so.outside = outside
        so.wall = outside is not None
    return so


def _bar2(p, q, w):
    """A straight bar w wide from p to q, as an outline (2D)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w / 2.0, dx / ln * w / 2.0
    return [(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)]


def _newell(pts):
    nx = ny = nz = 0.0
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return nx, ny, nz


def _flat2(pts, ax):
    """3D points of a flat face -> 2D (dropping the axis it mostly faces)."""
    if ax == 0:
        return [(p[1], p[2]) for p in pts]
    if ax == 1:
        return [(p[0], p[2]) for p in pts]
    return [(p[0], p[1]) for p in pts]


def _area2(q):
    return 0.5 * sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))


def _in_tri(p, a, b, c):
    def s(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
    d1, d2, d3 = s(p, a, b), s(p, b, c), s(p, c, a)
    neg = d1 < -1e-12 or d2 < -1e-12 or d3 < -1e-12
    pos = d1 > 1e-12 or d2 > 1e-12 or d3 > 1e-12
    return not (neg and pos)


def _segs_cross(p1, p2, p3, p4):
    def o(a, b, c):
        v_ = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return 0 if abs(v_) < 1e-9 else (1 if v_ > 0 else -1)
    o1, o2, o3, o4 = o(p1, p2, p3), o(p1, p2, p4), o(p3, p4, p1), o(p3, p4, p2)
    return o1 != o2 and o3 != o4 and 0 not in (o1, o2, o3, o4)


def triangulate(pts, holes=()):
    """A flat face (3D, with any holes) -> triangles (3D), ear clipping with the holes bridged in."""
    nx, ny, nz = _newell(pts)
    ax = max(range(3), key=lambda i: abs((nx, ny, nz)[i]))
    sgn = (nx, ny, nz)[ax]
    # 2D with the face's front looking at us (counter-clockwise outline)
    P3 = list(pts)
    loops3 = [list(h) for h in holes if len(h) >= 3]

    def to2(lp):
        q = _flat2(lp, ax)
        if (ax == 1) == (sgn > 0):        # dropping y flips the handedness
            q = [(-a, b) for a, b in q]
        return q
    outer = list(zip(to2(P3), P3))
    if _area2([a for a, _ in outer]) < 0:
        outer.reverse()
    hl = []
    for h in loops3:
        q = list(zip(to2(h), h))
        if _area2([a for a, _ in q]) > 0:
            q.reverse()
        hl.append(q)
    # bridge each hole into the outline, rightmost hole first
    hl.sort(key=lambda q: -max(a[0] for a, _ in q))
    poly = outer
    for q in hl:
        mi = max(range(len(q)), key=lambda i: q[i][0][0])
        M = q[mi][0]
        best, bd = None, None
        for j, (Pj, _p3) in enumerate(poly):
            d = (Pj[0] - M[0]) ** 2 + (Pj[1] - M[1]) ** 2
            if bd is not None and d >= bd:
                continue
            ok = True
            for loop in [poly, q]:
                n_ = len(loop)
                for k in range(n_):
                    a, b = loop[k][0], loop[(k + 1) % n_][0]
                    if a in (Pj, M) or b in (Pj, M):
                        continue
                    if _segs_cross(M, Pj, a, b):
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                best, bd = j, d
        if best is None:
            best = 0
        hq = q[mi:] + q[:mi]
        poly = poly[:best + 1] + hq + [hq[0]] + poly[best:]
    tris = []
    idx = list(range(len(poly)))
    guard = 0
    while len(idx) > 3 and guard < 100000:
        guard += 1
        found = False
        n_ = len(idx)
        for k in range(n_):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % n_]
            a, b, c = poly[i0][0], poly[i1][0], poly[i2][0]
            cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cr <= 1e-12:
                continue
            bad = False
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                pj = poly[j][0]
                if pj in (a, b, c):
                    continue
                if _in_tri(pj, a, b, c):
                    bad = True
                    break
            if bad:
                continue
            tris.append((poly[i0][1], poly[i1][1], poly[i2][1]))
            del idx[k]
            found = True
            break
        if not found:
            # leftovers (a degenerate corner): drop the flattest point and carry on
            k = min(range(n_), key=lambda k: abs(
                (poly[idx[k]][0][0] - poly[idx[k - 1]][0][0]) * (poly[idx[(k + 1) % n_]][0][1] - poly[idx[k - 1]][0][1])
                - (poly[idx[k]][0][1] - poly[idx[k - 1]][0][1]) * (poly[idx[(k + 1) % n_]][0][0] - poly[idx[k - 1]][0][0])))
            del idx[k]
    if len(idx) == 3:
        a, b, c = (poly[i] for i in idx)
        cr = (b[0][0] - a[0][0]) * (c[0][1] - a[0][1]) - (b[0][1] - a[0][1]) * (c[0][0] - a[0][0])
        if cr > 1e-12:
            tris.append((a[1], b[1], c[1]))
    return tris


def _clip3_x(poly, a, b):
    """A flat 3D loop cut to a ≤ x ≤ b (straight cuts across)."""
    out = list(poly)
    for xm, keep_low in ((a, False), (b, True)):
        if len(out) < 3:
            return []
        res = []
        n = len(out)
        ins = (lambda p: p[0] <= xm + 1e-7) if keep_low else (lambda p: p[0] >= xm - 1e-7)
        for i in range(n):
            p, q = out[i], out[(i + 1) % n]
            if ins(p):
                res.append(p)
            if ins(p) != ins(q):
                t = (xm - p[0]) / (q[0] - p[0])
                res.append((xm, p[1] + t * (q[1] - p[1]), p[2] + t * (q[2] - p[2])))
        out = res
    return [p for i, p in enumerate(out) if (p[0] - out[i - 1][0]) ** 2 + (p[1] - out[i - 1][1]) ** 2 +
            (p[2] - out[i - 1][2]) ** 2 > 1e-10]


def _flat_enough(pts, tol=0.05):
    if len(pts) <= 3:
        return True
    nx, ny, nz = _newell(pts)
    n = math.sqrt(nx * nx + ny * ny + nz * nz)
    if n < 1e-12:
        return False
    nx, ny, nz = nx / n, ny / n, nz / n
    c = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
    return all(abs((p[0] - c[0]) * nx + (p[1] - c[1]) * ny + (p[2] - c[2]) * nz) <= tol for p in pts)


def _caps(faces, xm, left):
    """Closes a part where it was cut at x = xm: the loops of cut edges lying in that plane, turned round."""
    key = lambda p: (round(p[1], 4), round(p[2], 4))
    nxt, pts_of = {}, {}
    for f in faces:
        if all(abs(p[0] - xm) < 1e-6 for p in f):
            continue                                  # a face lying right on the cut
        n = len(f)
        for i in range(n):
            p, q = f[i], f[(i + 1) % n]
            if abs(p[0] - xm) < 1e-6 and abs(q[0] - xm) < 1e-6 and key(p) != key(q):
                nxt.setdefault(key(q), []).append((key(p), p))      # the cap runs the edge the other way
                pts_of.setdefault(key(p), p)
                pts_of.setdefault(key(q), q)
    caps = []
    while nxt:
        k0 = next(iter(nxt))
        loop, k, guard = [], k0, 0
        while guard < 100000:
            guard += 1
            lst = nxt.get(k)
            if not lst:
                break
            k2, p2 = lst.pop()
            if not lst:
                del nxt[k]
            loop.append(pts_of[k])
            k = k2
            if k == k0:
                break
        if len(loop) >= 3 and abs(_area2([(p[1], p[2]) for p in loop])) > 1e-6:
            caps.append(loop)
    return caps


def curve_solid(so, C):
    """[(section index, solid)] - the piece bent round the curve, cut where it turns if it runs across."""
    xs = C['xs']
    allx = [p[0] for f in so.faces for p in f]
    lo, hi = min(allx), max(allx)
    first, last = C['seg_of'](lo + 1e-6), C['seg_of'](hi - 1e-6)
    out = []
    for i in range(first, last + 1):
        a = xs[i] if i > first else -1e12
        b = xs[i + 1] if i < last else 1e12
        if first == last:
            a, b = -1e12, 1e12
        faces = []
        for fi, f in enumerate(so.faces):
            hs = so.holes.get(fi, ())
            fx = [p[0] for p in f]
            if min(fx) >= a - 1e-7 and max(fx) <= b + 1e-7:
                faces.append((f, hs))
                continue
            if max(fx) < a or min(fx) > b:
                continue
            if any(min(p[0] for p in h) < a or max(p[0] for p in h) > b for h in hs):
                tri = triangulate(f, hs)
                for t in tri:
                    c_ = _clip3_x(list(t), a, b)
                    if len(c_) >= 3:
                        faces.append((c_, ()))
                continue
            c_ = _clip3_x(f, a, b)
            if len(c_) >= 3:
                faces.append((c_, [h for h in hs if min(p[0] for p in h) >= a and max(p[0] for p in h) <= b]))
        if not faces:
            continue
        plain = [f for f, _h in faces]
        caps = []
        if i > first:
            caps += _caps(plain, a, True)
        if i < last:
            caps += _caps(plain, b, False)
        m = C['mapper_for'](i)
        s = Solid()
        for f, hs in faces + [(c, ()) for c in caps]:
            mf = [m(p) for p in f]
            mh = [[m(p) for p in h] for h in hs]
            if _flat_enough(mf):
                s.add(mf, mh)
            else:
                for t in triangulate(f, hs):
                    s.add([m(p) for p in t])
        _keep_marks(so, s)
        out.append((i, s.fix()))
    return out


def chain_lines(segs):
    """Your selected lines joined end to end into one: [(x, y, z)...] - the longest run if they don't all
    join up."""
    if not segs:
        return []
    span = max(v_len(v_sub(b, a)) for a, b in segs) or 1.0
    tol = span * 1e-6

    def key(p):
        return (int(round(p[0] / tol)), int(round(p[1] / tol)), int(round(p[2] / tol)))
    ends = {}
    for k, (a, b) in enumerate(segs):
        ends.setdefault(key(a), []).append(k)
        ends.setdefault(key(b), []).append(k)
    used = [False] * len(segs)
    best = []
    order = sorted(range(len(segs)), key=lambda k: -(len(ends[key(segs[k][0])]) == 1 or
                                                     len(ends[key(segs[k][1])]) == 1))
    for k0 in order:
        if used[k0]:
            continue
        a, b = segs[k0]
        if len(ends[key(a)]) != 1 and len(ends[key(b)]) == 1:
            a, b = b, a
        used[k0] = True
        pts = [a, b]
        for way in (1, -1):
            while True:
                tip = pts[-1] if way == 1 else pts[0]
                cand = [j for j in ends.get(key(tip), []) if not used[j]]
                if len(ends.get(key(tip), [])) > 2 or not cand:
                    break
                j = cand[0]
                used[j] = True
                p_, q_ = segs[j]
                nxt = q_ if key(p_) == key(tip) else p_
                if way == 1:
                    pts.append(nxt)
                else:
                    pts.insert(0, nxt)
        ln = sum(v_len(v_sub(q, p)) for p, q in zip(pts[:-1], pts[1:]))
        if not best or ln > best[0]:
            best = (ln, pts)
    return best[1] if best else []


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


# --- Eddy's 3D plugins: the 'Start here' page - a few steps, one at a time, with Back and Next ---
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
            import re as _re
            ml = QLabel(_re.sub(r'^[A-Z]{1,2}\s{2,}', '', lab.text()))   # no Key letters on Start here
            ml.setToolTip(main.toolTip())
            fl.addRow(ml, m)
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
# --- 'Start here' page (end) ---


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
    mname = "Eddy - Bridge " + name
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


# ===========================================================================
# 3D Platforms - the platform itself
# ===========================================================================
# Square to the platform: x runs along it (0 at the start), y across it - y = 0 is the face of the wall
# on the track side, going back away from the track - and z is up from the ground (the bottom of the
# face). The coping hangs out over the track to y = -C.

PLATFORM_KINDS = [("Brick (Victorian)", 'brick'), ("Stone", 'stone'), ("Brick with arches in the face", 'arched'),
                  ("Timber (on trestles)", 'timber'), ("Concrete posts and slabs", 'concrete'),
                  ("Modern (concrete, yellow line, tactile)", 'modern')]
PLATFORM_TYPES = [("Side platform (one track)", 'side'), ("Island platform (track both sides)", 'island')]
BACKS = [("A wall down the back", 'wall'), ("No back wall (against a bank)", 'none')]
END_KINDS = [("Square end", 'square'), ("Ramp down", 'ramp')]
LINE_IS = [("The platform edge (the front of the coping)", 'edge'),
           ("The middle of the track (set how far away)", 'track')]
SIDES = [("Left", 'left'), ("Right", 'right')]
EDGE_LINES = [("None", 'none'), ("White", 'white'), ("Yellow", 'yellow')]
UNIT_MODES = [("Real-world mm (full size)", 'real'), ("Model mm (at my model scale)", 'model')]
MODEL_SCALES = [("1:80", 80.0), ("OO  1:76.2", 76.2), ("HO  1:87", 87.0), ("TT  1:120", 120.0),
                ("N  1:148 (British)", 148.0), ("N  1:160", 160.0), ("O  1:43.5", 43.5), ("O  1:48 (US)", 48.0),
                ("S  1:64", 64.0), ("G  1:22.5", 22.5), ("Z  1:220", 220.0), ("1:100", 100.0),
                ("Custom (type it in)", -1.0)]
MM, MM_MODEL = " mm", " mm (model)"

DEFAULTS = dict(
    kind='brick', ptype='side', back='wall', length=60000.0, height=915.0, width=4000.0,
    cope_over=300.0, cope_w=600.0, cope_t=150.0, cope_len=900.0, wall_t=300.0, surf_t=100.0, back_t=225.0,
    end_t=225.0, edge_line='white', line_w=100.0, tactile=False, tact_w=400.0,
    end_start='square', end_finish='square', ramp_ratio=8.0, ramp_low=200.0,
    arch_span=900.0, arch_pier=600.0, arch_spring=150.0, ring_depth=113.0, ring_proud=25.0, barrel_t=100.0, arch_depth=0.0,
    post_sp=2400.0, post_w=200.0, post_out=40.0, plank_w=225.0, plank_gap=15.0, plank_t=75.0,
    beam_d=225.0, brace_w=100.0,
    line_is='edge', track_off=1450.0, side='left', fit_line=True, line_rev=False,
    sec_len=6000.0, bed_len=250.0, units='real', model_scale=76.2, custom_scale=76.2, paint=True)

BUILTIN_PRESETS = {
    "Victorian brick platform": dict(kind='brick', ptype='side', back='wall', height=915.0, width=4000.0,
                                     cope_over=300.0, cope_w=600.0, cope_t=150.0, edge_line='white',
                                     tactile=False, end_start='ramp', end_finish='ramp'),
    "Stone platform": dict(kind='stone', ptype='side', back='wall', height=915.0, width=4500.0, cope_over=300.0,
                           cope_w=750.0, cope_t=175.0, wall_t=450.0, edge_line='none', tactile=False,
                           end_start='ramp', end_finish='ramp'),
    "Brick platform with arches in the face": dict(kind='arched', ptype='side', back='wall', height=915.0,
                                                   width=4000.0, cope_over=300.0, cope_w=600.0, cope_t=150.0,
                                                   arch_span=900.0, arch_pier=600.0, arch_spring=150.0,
                                                   edge_line='white', end_start='square', end_finish='square'),
    "Island platform - brick": dict(kind='brick', ptype='island', height=915.0, width=8000.0, cope_over=300.0,
                                    cope_w=600.0, cope_t=150.0, edge_line='white', tactile=False,
                                    end_start='ramp', end_finish='ramp'),
    "Timber halt platform": dict(kind='timber', ptype='side', back='wall', height=915.0, width=2400.0,
                                 length=20000.0, cope_over=150.0, post_sp=2400.0, post_w=200.0, plank_w=225.0,
                                 plank_gap=15.0, plank_t=75.0, beam_d=225.0, edge_line='white',
                                 end_start='square', end_finish='square'),
    "Concrete posts and slabs (Southern style)": dict(kind='concrete', ptype='side', back='wall', height=915.0,
                                                      width=3500.0, cope_over=300.0, cope_w=600.0, cope_t=125.0,
                                                      post_sp=1800.0, post_w=200.0, post_out=40.0,
                                                      edge_line='white', end_start='ramp', end_finish='ramp'),
    "Modern platform - yellow line and tactile": dict(kind='modern', ptype='side', back='wall', height=915.0,
                                                      width=4000.0, cope_over=300.0, cope_w=600.0, cope_t=150.0,
                                                      edge_line='yellow', tactile=True, tact_w=400.0,
                                                      end_start='ramp', end_finish='ramp'),
}

# what each kind of piece is painted
PAINT = {'brick': ("Platform brick", (168, 82, 60)), 'stone': ("Platform stone", (196, 178, 150)),
         'coping': ("Platform coping", (205, 200, 188)), 'surface': ("Platform surface", (110, 110, 112)),
         'white': ("Platform white line", (245, 245, 240)), 'yellow': ("Platform yellow line", (240, 200, 30)),
         'tactile': ("Tactile paving", (214, 190, 120)), 'timber': ("Platform timber", (120, 92, 62)),
         'concrete': ("Platform concrete", (186, 184, 176)), 'ring': ("Platform arch ring", (150, 70, 52)),
         'inner': ("Platform hidden", (150, 150, 150))}


def _plat_face_kind(v):
    k = v.get('kind', 'brick')
    return {'stone': 'stone', 'concrete': 'concrete', 'modern': 'concrete', 'timber': 'timber'}.get(k, 'brick')


class PLayout:
    pass


def platform_layout(v, length=None):
    """Everything the build and the preview need, square to the platform."""
    P = PLayout()
    P.problems = []
    P.kind = v.get('kind', 'brick')
    P.island = v.get('ptype', 'side') == 'island'
    P.L = max(float(length if length is not None else _f(v, 'length')), 500.0)
    P.H = max(_f(v, 'height'), 50.0)
    P.co = max(_f(v, 'cope_over'), 0.0)
    P.ct = min(max(_f(v, 'cope_t'), 10.0), P.H * 0.6)
    P.wt = max(_f(v, 'wall_t'), 20.0)
    P.st = min(max(_f(v, 'surf_t'), 10.0), P.H * 0.5)
    P.W = max(_f(v, 'width'), 2.0 * P.co + 2.0 * P.wt + 300.0 if P.island else P.co + P.wt + 300.0)
    if P.W > _f(v, 'width') + 1.0:
        P.problems.append("The platform was made %.0f mm wide - too narrow for the coping and walls." % P.W)
    P.cw = min(max(_f(v, 'cope_w'), P.co + P.wt), (P.W / 2.0 if P.island else P.W) - 50.0)
    P.yb = P.W - P.co                       # the back face (or, on an island, the other track face)
    P.timber = P.kind == 'timber'
    # the ramps: the top runs down from full height to the ramp's foot at each end
    low = max(_f(v, 'ramp_low'), P.ct + 30.0)
    low = min(low, P.H)
    ratio = max(_f(v, 'ramp_ratio'), 1.0)
    rl = (P.H - low) * ratio
    ends = []
    for k_ in ('end_start', 'end_finish'):
        ends.append(v.get(k_, 'square') == 'ramp' and not P.timber and P.H - low > 1.0)
    if P.timber and (v.get('end_start') == 'ramp' or v.get('end_finish') == 'ramp'):
        P.problems.append("Timber platforms are built with square ends (steps or a separate ramp at the ends).")
    if ends[0] and ends[1] and 2.0 * rl > P.L - 500.0:
        rl = max((P.L - 500.0) / 2.0, 1.0)
        P.problems.append("The platform is short for its ramps - they were made steeper to fit.")
    elif (ends[0] or ends[1]) and rl > P.L - 500.0:
        rl = max(P.L - 500.0, 1.0)
        P.problems.append("The platform is short for its ramp - it was made steeper to fit.")
    P.ramps = ends
    P.rl = rl
    P.low = low
    k = [(0.0, low if ends[0] else P.H)]
    if ends[0]:
        k.append((rl, P.H))
    if ends[1]:
        k.append((P.L - rl, P.H))
    k.append((P.L, low if ends[1] else P.H))
    P.knots = k
    P.flat0 = rl if ends[0] else 0.0          # where the top is level
    P.flat1 = P.L - rl if ends[1] else P.L
    # arches in the face: as many as fit the level part, centred
    P.arches = []
    if P.kind == 'arched':
        S = max(_f(v, 'arch_span'), 100.0)
        pier = max(_f(v, 'arch_pier'), 50.0)
        sp = max(_f(v, 'arch_spring'), 0.0)
        rd = max(_f(v, 'ring_depth'), 10.0)
        bth = max(_f(v, 'barrel_t'), 20.0)
        # the ring under the coping, and the ring and barrel (at the back) under the surface
        lim = min(P.H - P.ct - 40.0 - rd, P.H - P.st - 10.0 - max(rd, bth))
        if sp + S / 2.0 > lim:
            S = max(2.0 * (lim - sp), 0.0)
            if S < 100.0:
                P.problems.append("The platform is too low for arches in the face - lower the springing.")
                S = 0.0
            else:
                P.problems.append("The arches were made %.0f mm wide so they fit under the coping." % S)
        if S > 0:
            room = (P.flat1 - P.flat0) - pier
            n = int(room // (S + pier))
            if n >= 1:
                used = n * S + (n + 1) * pier
                x = P.flat0 + ((P.flat1 - P.flat0) - used) / 2.0 + pier
                for _i_ in range(n):
                    P.arches.append(x)
                    x += S + pier
        P.aS, P.asp, P.ard, P.abt = S, sp, rd, bth
    return P


def top_at(P, x):
    """The height of the top of the platform at x."""
    k = P.knots
    if x <= k[0][0]:
        return k[0][1]
    for (xa, za), (xb, zb) in zip(k[:-1], k[1:]):
        if x <= xb:
            return za if xb - xa < 1e-9 else za + (zb - za) * (x - xa) / (xb - xa)
    return k[-1][1]


def _top_poly(P, drop, base=0.0):
    """The outline (x, z) from the ground (base) up to the top less 'drop', following the ramps."""
    pts = [(0.0, base), (P.L, base)]
    for x, z in reversed(P.knots):
        pts.append((x, max(z - drop, base + 1.0)))
    return pts


def _band_poly(P, d0, d1):
    """A strip following the top, from (top - d1) up to (top - d0)."""
    lo = [(x, z - d1) for x, z in P.knots]
    hi = [(x, z - d0) for x, z in reversed(P.knots)]
    return lo + hi


def prism_x(poly_yz, x0, x1):
    """A plate across the platform: the (y, z) outline standing from x0 to x1. While the platform is made
    a length at a time, it's only made in the length it falls in."""
    clip = _XCLIP[0]
    if clip is not None and not (clip[0] - 1e-6 <= x0 and x1 <= clip[1] + 1e-6):
        return None
    _XCLIP[0] = None
    try:
        so = prism(poly_yz, x0, x1)
    finally:
        _XCLIP[0] = clip
    return so.mapped(lambda p: (p[1], p[0], p[2])) if so is not None else None


def _half(poly, a, b, c):
    """The part of a 2D outline where a*x + b*z + c >= 0 (cut with a straight line)."""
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
    return clean(out) if len(out) >= 3 else []


def trestle_frame_outline(L, n, pw, zb, zt, bw):
    """One timber trestle frame as a single outline with holes - posts, the beam along the top and an X
    of braces in each bay - so nothing in it overlaps (it prints as one clean solid)."""
    xs = [min(max(k * L / n - pw / 2.0, 0.0), L - pw) for k in range(n + 1)]       # each post's left side
    notches, holes = [], []
    for k in range(n):
        xa, xb = xs[k] + pw, xs[k + 1]                    # the opening between two posts, under the beam
        if xb - xa < 2.0 * bw or zb < 2.0 * bw:
            notches.append(rect(xa, 0.0, xb, zb))
            continue
        R_ = rect(xa, 0.0, xb, zb)
        lines = []
        for (x0, z0), (x1, z1) in (((xa, 0.0), (xb, zb)), ((xa, zb), (xb, 0.0))):
            dx, dz = x1 - x0, z1 - z0
            ln = math.hypot(dx, dz)
            nx, nz = -dz / ln, dx / ln                    # to the left of the brace
            lines.append((nx, nz, -(nx * x0 + nz * z0)))
        (a1, b1, c1), (a2, b2, c2) = lines
        h = bw / 2.0
        up1 = lambda P_: _half(P_, a1, b1, c1 - h)        # above / left of brace 1
        dn1 = lambda P_: _half(P_, -a1, -b1, -c1 - h)
        up2 = lambda P_: _half(P_, a2, b2, c2 - h)        # above / right of brace 2
        dn2 = lambda P_: _half(P_, -a2, -b2, -c2 - h)
        top = up2(up1(R_))
        left = dn2(up1(R_))
        right = up2(dn1(R_))
        bottom = dn2(dn1(R_))
        holes += [q for q in (top, left, right) if q and abs(area2(q)) > 1.0]
        if bottom and abs(area2(bottom)) > 1.0:
            notches.append(bottom)
    # the outline: along the ground, up into each notch and back down, then round the top
    out = [(0.0, 0.0)]
    for nt in notches:
        base = sorted([q for q in nt if abs(q[1]) < 1e-6], key=lambda q: q[0])
        upper = sorted([q for q in nt if abs(q[1]) >= 1e-6], key=lambda q: q[0])
        if len(base) < 2:
            continue
        out += [base[0]] + upper + [base[-1]]
    out += [(L, 0.0), (L, zt), (0.0, zt)]
    return clean(out), holes


def plan_solid(outline_xy, zfn):
    """A wall standing on the ground: its plan outline (x, y), up to the height zfn(x) at each x. While the
    platform is made a length at a time it's only made in that length (where its top is one flat slope)."""
    poly = outline_xy
    if _XCLIP[0] is not None:
        a, b = _XCLIP[0]
        poly = _clip_between(poly, a, b)
        if len(clean(poly)) < 3:
            return None
    poly = ccw(poly)
    if len(poly) < 3:
        return None
    s = Solid()
    s.add([(x, y, 0.0) for x, y in reversed(poly)])
    s.add([(x, y, zfn(x)) for x, y in poly])
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        s.add([(ax, ay, 0.0), (bx, by, 0.0), (bx, by, zfn(bx)), (ax, ay, zfn(ax))])
    return s.fix()


def _mirror(so, yb):
    """The same piece on the other side of an island platform (its track face at y = yb)."""
    if so is None:
        return None
    s = so.mapped(lambda p: (p[0], yb - p[1], p[2]))
    if getattr(so, 'outside', None) is not None:
        o = so.outside
        s.outside = (o[0], -o[1], o[2])
    return s


def _arch_opening(P, x0):
    """One arch's opening, from the ground up round the curve and back down: (x, z)."""
    pts, _n, _r = arch_curve('semi', P.aS, 0.0, 32)
    return clean([(x0, 0.0)] + [(x0 + x, P.asp + z) for x, z in pts] + [(x0 + P.aS, 0.0)])


def _arch_ring_blocks(P, v, x0):
    """The brick ring round one arch: raised blocks with joints, standing proud of the face."""
    pts, nrm, _r = arch_curve('semi', P.aS, 0.0, 32)
    rd = P.ard
    j = 10.0
    vw = 75.0
    mid = offset_line(pts, nrm, rd / 2.0)
    cum = _lengths(mid)
    nb = max(3, int(round(cum[-1] / vw)))
    step = cum[-1] / nb
    out = []
    for k in range(nb):
        la = k * step + (j / 2.0 if k > 0 else 0.0)
        lb = (k + 1) * step - (j / 2.0 if k < nb - 1 else 0.0)
        out.append(band(pts, nrm, _param_at(cum, la), _param_at(cum, lb), 0.0, rd))
    return [_shift(b, x0, P.asp) for b in out]


def platform_pieces(P, v):
    """[(kind, [(name, type, solid)])] - every piece its own group, square to the platform."""
    out = []
    L, H, co, ct, wt, st = P.L, P.H, P.co, P.ct, P.wt, P.st
    yb = P.yb
    cw = P.cw
    FRONT, BACK = (0.0, -1.0, 0.0), (0.0, 1.0, 0.0)
    face = _plat_face_kind(v)
    faces = []       # (name, type, solid) of the track side - mirrored for an island

    if not P.timber:
        # the face wall under the coping, with any arches cut in it
        holes = []
        if P.arches:
            for x0 in P.arches:
                holes.append(_arch_opening(P, x0))
        if P.kind == 'concrete':
            # the slabs with the concrete posts standing out from them - one solid, worked out from above
            ps = max(_f(v, 'post_sp'), 300.0)
            pw = max(_f(v, 'post_w'), 50.0)
            po = max(_f(v, 'post_out'), 1.0)
            n = max(1, int(round(L / ps)))
            front = []
            for k in range(n + 1):
                x0_ = min(max(k * L / n - pw / 2.0, 0.0), L - pw)
                front += [(x0_, 0.0), (x0_, -po), (x0_ + pw, -po), (x0_ + pw, 0.0)]
            outline = [(0.0, 0.0)] + front + [(L, 0.0), (L, wt), (0.0, wt)]
            fw = plan_solid(outline, lambda x: top_at(P, x) - ct)
        elif holes:
            # the arches come up out of the ground, so they're notches in the bottom edge of the wall, not
            # holes in it (a hole touching the edge makes stray faces)
            outline = [(0.0, 0.0)]
            for hl in sorted(holes, key=lambda q: min(p_[0] for p_ in q)):
                outline += hl
            outline += [(L, 0.0)] + [(x, max(z - ct, 1.0)) for x, z in reversed(P.knots)]
            fw = prism(clean(outline), 0.0, wt)
        else:
            fw = prism(_top_poly(P, ct), 0.0, wt)
        if P.arches:
            for x0 in P.arches:
                for b in _arch_ring_blocks(P, v, x0):
                    r_ = prism(b, -max(_f(v, 'ring_proud'), 1.0), 0.0)
                    if r_ is not None and fw is not None:
                        fw.merged(r_)
        faces.append(("Face wall", face, _mark(fw, FRONT)))
        # the coping along the edge, over the face wall
        cp = prism(_band_poly(P, 0.0, ct), -co, cw - co)
        faces.append(("Coping", 'coping', _mark(cp)))
        if v.get('tactile'):
            # set into the surface, the same thickness - beside it, not on top
            tw = max(_f(v, 'tact_w'), 50.0)
            tp = prism(_band_poly(P, 0.0, st), cw - co, cw - co + tw)
            faces.append(("Tactile strip", 'tactile', _mark(tp)))
    else:
        # timber: posts, a beam and cross braces along the front - one flat frame for each bay
        ps = max(_f(v, 'post_sp'), 600.0)
        pw = max(_f(v, 'post_w'), 50.0)
        pt = max(_f(v, 'plank_t'), 20.0)
        bd = max(_f(v, 'beam_d'), 50.0)
        bw = max(_f(v, 'brace_w'), 30.0)
        n = max(1, int(round(L / ps)))
        zt = H - pt                        # under the planks
        zb = zt - bd                       # under the beam
        outline, fholes = trestle_frame_outline(L, n, pw, zb, zt, bw)
        for side_y, nm in ((0.0, "front"), (yb - pw, "back")):
            if nm == "back" and P.island:
                continue
            fr = prism(outline, side_y, side_y + pw, fholes)
            if fr is not None:
                if nm == "front":
                    faces.append(("Trestle frame - front", 'timber', _mark(fr)))
                else:
                    out.append(("Back frame", [("Trestle frame - back", 'timber', _mark(fr))]))
        # the deck: the planks as one piece - a solid slab with the gaps between the planks cut into its top
        pl = max(_f(v, 'plank_w'), 50.0)
        gap = max(_f(v, 'plank_gap'), 0.0)
        gd = min(pt * 0.4, 30.0)
        y0d, y1d = -co, (yb + co if P.island else yb)
        top_pts = []
        x = pl
        while gap > 0.0 and x + gap < L - 1.0:
            top_pts += [(x, H), (x, H - gd), (x + gap, H - gd), (x + gap, H)]
            x += gap + pl
        comb = [(0.0, zt), (L, zt), (L, H)] + list(reversed(top_pts)) + [(0.0, H)]
        dk = prism(comb, y0d, y1d)
        if dk is not None:
            out.append(("Deck", [("Deck (planks)", 'timber', _mark(dk))]))
        # the cross beams under the deck, between the front and back frames
        yb0, yb1 = pw, (yb - pw)
        cbs = []
        for k in range(n + 1):
            x0_ = min(max(k * L / n - pw / 2.0, 0.0), L - pw)
            if yb1 > yb0 + 1.0:
                cb = box(x0_, yb0, zb, x0_ + pw, yb1, zt)
                if cb is not None:
                    cbs.append(("Cross beam %d" % (k + 1), 'timber', _mark(cb)))
        if cbs:
            out.append(("Cross beams", cbs))

    out.append(("Track side", faces))
    if P.island:
        out.append(("Other track side", [(nm.replace("Face wall", "Face wall") + " (other side)", t, _mirror(so, yb))
                                         for nm, t, so in faces if so is not None]))
    if not P.timber:
        # the surface between the copings (or the coping and the back)
        tw_ = max(_f(v, 'tact_w'), 50.0) if v.get('tactile') else 0.0
        y0s = cw - co + tw_
        y1s = (yb - (cw - co) - tw_) if P.island else yb
        if y1s > y0s + 1.0:
            sf = prism(_band_poly(P, 0.0, st), y0s, y1s)
            out.append(("Surface", [("Platform surface", 'surface', _mark(sf))]))
        # the back wall
        bt = max(_f(v, 'back_t'), 20.0)
        back_wall = not P.island and v.get('back', 'wall') == 'wall'
        # how far the arches go in: right through, or stopping part way (closed off at the back)
        y_far = (yb - wt) if P.island else (yb - bt if back_wall else yb)
        dep = max(_f(v, 'arch_depth'), 0.0)
        if P.island:
            stop = bool(P.arches) and dep > 0.0 and wt + dep + P.abt < (yb / 2.0)
        else:
            stop = bool(P.arches) and dep > 0.0 and wt + dep + P.abt < y_far
        through = bool(P.arches) and not stop
        if back_wall:
            if through:
                # the arches go right through: the same openings in the back wall, with their rings
                outline = [(0.0, 0.0)]
                for x0 in P.arches:
                    outline += _arch_opening(P, x0)
                outline += [(L, 0.0)] + [(x, max(z - st, 1.0)) for x, z in reversed(P.knots)]
                bw_ = prism(clean(outline), yb - bt, yb)
                for x0 in P.arches:
                    for b in _arch_ring_blocks(P, v, x0):
                        r_ = prism(b, yb, yb + max(_f(v, 'ring_proud'), 1.0))
                        if r_ is not None and bw_ is not None:
                            bw_.merged(r_)
            else:
                bw_ = prism(_top_poly(P, st), yb - bt, yb)
            out.append(("Back wall", [("Back wall", face, _mark(bw_, BACK))]))
        if P.arches:
            # under each arch: the curved barrel going in from the face wall, and the sides of the piers below
            # the springing - right through to the back (or the other face), or closed off part way in
            y0a = wt
            y1a = (wt + dep) if stop else y_far
            pts_, nrm_, _r = arch_curve('semi', P.aS, 0.0, 32)
            bth = P.abt
            ab = []
            for k, x0 in enumerate(P.arches):
                bb = _shift(band(pts_, nrm_, 0.0, float(len(pts_) - 1), 0.0, bth), x0, P.asp)
                ab.append(("Arch %d - barrel" % (k + 1), face, _mark(prism(bb, y0a, y1a))))
                if P.asp > 1.0:
                    ab.append(("Arch %d - pier side left" % (k + 1), face,
                               _mark(box(x0 - bth, y0a, 0.0, x0, y1a, P.asp), (1.0, 0.0, 0.0))))
                    ab.append(("Arch %d - pier side right" % (k + 1), face,
                               _mark(box(x0 + P.aS, y0a, 0.0, x0 + P.aS + bth, y1a, P.asp), (-1.0, 0.0, 0.0))))
                if stop:
                    # the back of the arch, closing it off - over the barrel and the pier sides
                    big, _n2, _r2 = arch_curve('semi', P.aS + 2.0 * bth, 0.0, 32)
                    back_ = clean([(x0 - bth, 0.0)] + [(x0 - bth + x, P.asp + z) for x, z in big] +
                                  [(x0 + P.aS + bth, 0.0)])
                    ab.append(("Arch %d - back" % (k + 1), face, _mark(prism(back_, y1a, y1a + bth), FRONT)))
            if stop and P.island:
                ab += [(nm + " (other side)", t, _mirror(so, yb)) for nm, t, so in ab if so is not None]
            out.append(("Arches", ab))
        # end walls closing each end
        et = max(_f(v, 'end_t'), 20.0)
        y_in0 = wt
        y_in1 = (yb - y_in0) if P.island else (yb - (bt if v.get('back', 'wall') == 'wall' else 0.0))
        ew = []
        # each end wall goes right up to what's on top of it: the coping near the edge (on an island, both
        # edges) and the surface in between - and follows the slope of a ramp
        yc0 = cw - co
        yc1 = (yb - yc0) if P.island else None
        prof = [(y_in0, 0.0), (y_in1, 0.0)]
        if yc1 is not None and yc1 < y_in1 - 1.0:
            prof += [(y_in1, H - ct), (yc1, H - ct), (yc1, H - st)]
        else:
            prof += [(y_in1, H - st)]
        if yc0 > y_in0 + 1.0:
            prof += [(yc0, H - st), (yc0, H - ct), (y_in0, H - ct)]
        else:
            prof += [(y_in0, H - st)]

        def _slope(p_):
            return (p_[0], p_[1], p_[2] + (top_at(P, p_[0]) - H)) if p_[2] > 1e-6 else p_
        for nm, x0_, x1_, way in (("start", 0.0, et, (-1.0, 0.0, 0.0)), ("finish", L - et, L, (1.0, 0.0, 0.0))):
            if min(top_at(P, x0_), top_at(P, x1_)) - max(st, ct) > 5.0 and y_in1 > y_in0 + 1.0:
                e_ = prism_x(clean(prof), x0_, x1_)
                if e_ is not None:
                    e_ = e_.mapped(_slope)
                ew.append(("End wall - %s" % nm, face, _mark(e_, way)))
        if ew:
            out.append(("End walls", ew))
    return [(k, [b for b in bs if b[2] is not None]) for k, bs in out if bs]


# ---------------------------------------------------------------------------
# Following your line: the platform is laid along it, turning where it's cut into lengths
# ---------------------------------------------------------------------------
def cut_points(P, v, bent):
    """Where the long pieces are cut - always at the tops of the ramps too, so each length's top is one
    flat slope."""
    cuts = _cut_points(P, v, bent)
    for k in ((P.flat0,) if P.ramps[0] else ()) + ((P.flat1,) if P.ramps[1] else ()):
        cuts = [c for c in cuts if abs(c - k) > 150.0] + [k]
    return sorted(c for c in cuts if 1.0 < c < P.L - 1.0)


def _cut_points(P, v, bent):
    """Where the long pieces are cut: at the arch piers or trestle posts if there are any, else every
    section length - and on a curve often enough to follow it. Each length also fits the print bed."""
    sc = _f(v, 'model_scale')
    if sc < 0:
        sc = _f(v, 'custom_scale')
    sc = max(sc, 1.0)
    bed = max(_f(v, 'bed_len'), 20.0) * sc * 0.95
    want = min(max(_f(v, 'sec_len'), 500.0), bed)
    if bent:
        want = min(want, 3000.0)               # short enough to follow a curve
    if P.timber:
        n = max(1, int(round(P.L / max(_f(v, 'post_sp'), 600.0))))
        pitch = P.L / n
        k = 1 if bent else max(1, int(want // pitch))
        return [i * pitch for i in range(k, n, k)]
    if P.arches:
        pier = max(_f(v, 'arch_pier'), 50.0)
        mids = [x - pier / 2.0 for x in P.arches[1:]]
        pts = [0.0] + mids + [P.L]
        cuts, last = [], 0.0
        for i in range(1, len(pts) - 1):
            if pts[i + 1] - last > want or bent:
                cuts.append(pts[i])
                last = pts[i]
        # long plain bits at the ends (ramps) still get cut
        extra = []
        allp = [0.0] + cuts + [P.L]
        for a, b in zip(allp[:-1], allp[1:]):
            m = int((b - a) // want)
            extra += [a + (b - a) * j / (m + 1) for j in range(1, m + 1)]
        return sorted(cuts + extra)
    n = max(1, int(math.ceil(P.L / want)))
    return [P.L * i / n for i in range(1, n)]


def path_mapper(P, v, path, cuts):
    """The maps that lay the straight-built platform along the line (in mm, in the model's plan).
    path: [(x, y)] the line from its start. The line is at y_line across the platform; side +1 puts the
    platform on the left of the line, -1 on the right."""
    side = 1.0 if v.get('side', 'left') == 'left' else -1.0
    y_line = -P.co - (max(_f(v, 'track_off'), 0.0) if v.get('line_is', 'edge') == 'track' else 0.0)
    cum = [0.0]
    for a, b in zip(path[:-1], path[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def seg_at(sv):
        for i in range(len(path) - 1):
            if sv <= cum[i + 1] + 1e-9 or i == len(path) - 2:
                return i
        return len(path) - 2

    def point_at(sv):
        i = seg_at(sv)
        d_ = (cum[i + 1] - cum[i]) or 1.0
        t = (sv - cum[i]) / d_
        a, b = path[i], path[i + 1]
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    def tangent(sv):
        i = seg_at(min(max(sv, 0.0), cum[-1]))
        a, b = path[i], path[i + 1]
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        return ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
    xs = [0.0] + [c for c in cuts if 1.0 < c < P.L - 1.0] + [P.L]
    Q = [point_at(x) for x in xs]
    dirs = []
    for i, (a, b) in enumerate(zip(Q[:-1], Q[1:])):
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        dirs.append(((b[0] - a[0]) / ln, (b[1] - a[1]) / ln) if ln > 1e-9 else tangent(xs[i]))
    mit = []
    for i in range(len(Q)):
        if i == 0:
            d_ = tangent(xs[0] + 1e-6)
        elif i == len(Q) - 1:
            d_ = tangent(xs[-1] - 1e-6)
        else:
            d_ = (dirs[i - 1][0] + dirs[i][0], dirs[i - 1][1] + dirs[i][1])
            ln = math.hypot(*d_) or 1.0
            d_ = (d_[0] / ln, d_[1] / ln)
        nl = (-d_[1], d_[0])
        ref = dirs[min(i, len(dirs) - 1)]
        c = abs(nl[0] * -ref[1] + nl[1] * ref[0]) or 1.0
        k_ = side / max(c, 0.2)
        mit.append((nl[0] * k_, nl[1] * k_))

    def at_i(i, y):
        q, m = Q[i], mit[i]
        return (q[0] + m[0] * (y - y_line), q[1] + m[1] * (y - y_line))

    def seg_of(x):
        for i in range(len(xs) - 1):
            if x <= xs[i + 1] + 1e-6:
                return i
        return len(xs) - 2

    def mapper_for(i):
        a, b = xs[i], xs[i + 1]

        def fn(p):
            x, y, z = p
            t = (x - a) / ((b - a) or 1.0)
            pa, pb = at_i(i, y), at_i(i + 1, y)
            return (pa[0] + t * (pb[0] - pa[0]), pa[1] + t * (pb[1] - pa[1]), z)
        return fn

    def frame(i):
        """(along, across) in the plan for section i - for which way a wall's outside looks."""
        d_ = dirs[i]
        return d_, (-d_[1] * side, d_[0] * side)
    turn = 0.0
    tl = [tangent(1e-6)] + dirs + [tangent(cum[-1] - 1e-6)]
    for a, b in zip(tl[:-1], tl[1:]):
        turn += math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))
    return dict(xs=xs, seg_of=seg_of, mapper_for=mapper_for, frame=frame, angle=turn)


def lay_along(parts, C):
    """Every piece laid along the line: cut where it turns, each bit with its outside in the model."""
    new = []
    for kind, pieces in parts:
        np_ = []
        for name, typ, so in pieces:
            bits = curve_solid(so, C)
            for i, s in bits:
                out_ = getattr(so, 'outside', None)
                if out_ is not None:
                    al, ac = C['frame'](i)
                    s.outside_world = (al[0] * out_[0] + ac[0] * out_[1], al[1] * out_[0] + ac[1] * out_[1], out_[2])
                s.wall = out_ is not None
                np_.append((name if len(bits) == 1 else "%s (part %d)" % (name, i + 1), typ, s))
        new.append((kind, np_))
    return new


def plan_path(L, place=None):
    """A straight line for a platform with no line selected: at the middle of the model."""
    return [(-L / 2.0, 0.0), (L / 2.0, 0.0)]


# ---------------------------------------------------------------------------
# The window
# ---------------------------------------------------------------------------
# (key, label, min, max, decimals, tip, unit)
SIZE_FIELDS = [
    ('length', "A   Length", 500.0, 2000000.0, 0, "How long the platform is (along the track). With a line "
                                                    "selected and 'As long as the line' ticked, the line sets it.", MM),
    ('height', "B   Height", 50.0, 10000.0, 0, "How high the top of the platform is above the ground it stands "
                                                "on. UK platforms are 915 mm above the rails.", MM),
    ('width', "C   Width", 500.0, 100000.0, 0, "How wide the platform is, from the front of the coping to the "
                                               "back (on an island, from one edge to the other).", MM),
]
EDGE_FIELDS = [
    ('cope_over', "D   Coping overhang", 0.0, 2000.0, 0, "How far the coping hangs out over the track past the "
                                                         "face wall.", MM),
    ('cope_w', "E   Coping width", 50.0, 3000.0, 0, "How wide the coping slabs are, from the edge back.", MM),
    ('cope_t', "F   Coping thickness", 10.0, 1000.0, 0, "How thick the coping slabs are.", MM),
    ('line_w', "Edge line width", 10.0, 1000.0, 0, "How wide the painted line along the edge is.", MM),
    ('tact_w', "Tactile strip width", 50.0, 2000.0, 0, "How wide the tactile (warning) paving behind the "
                                                       "coping is.", MM),
]
BUILD_FIELDS = [
    ('wall_t', "G   Face wall thickness", 20.0, 3000.0, 0, "How thick the face wall under the coping is.", MM),
    ('surf_t', "H   Surface thickness", 10.0, 1000.0, 0, "How thick the top surface of the platform is.", MM),
    ('back_t', "Back wall thickness", 20.0, 3000.0, 0, "How thick the wall down the back is.", MM),
    ('end_t', "End wall thickness", 20.0, 3000.0, 0, "How thick the walls closing the ends are.", MM),
]
RAMP_FIELDS = [
    ('ramp_ratio', "Ramp slope   1 in", 1.0, 50.0, 1, "How steep the ramps are: 1 in 8 drops 1 mm for every "
                                                      "8 mm along.", ""),
    ('ramp_low', "Ramp foot height", 0.0, 5000.0, 0, "How high the platform still is at the foot of each ramp "
                                                      "(it can't go below the coping).", MM),
]
ARCH_FIELDS_P = [
    ('arch_span', "J   Arch width", 100.0, 10000.0, 0, "How wide each arch in the face is.", MM),
    ('arch_pier', "K   Between the arches", 50.0, 10000.0, 0, "How much wall there is between the arches.", MM),
    ('arch_spring', "L   Springing height", 0.0, 5000.0, 0, "How high the arches start to curve, off the ground.", MM),
    ('ring_depth', "Ring depth", 10.0, 1000.0, 0, "How deep the brick ring round each arch is (113 = a brick "
                                                  "on end).", MM),
    ('ring_proud', "Ring stands out", 1.0, 500.0, 0, "How far the ring stands out from the face.", MM),
    ('arch_depth', "How far the arches go in", 0.0, 100000.0, 0, "0 = right through under the platform. Or how "
                   "far in from the face the arches go before they're closed off - like recesses or stores. "
                   "On an island each side's arches go in this far.", MM),
    ('barrel_t', "Arch barrel thickness", 20.0, 1000.0, 0, "How thick the curved roof of each arch is, going "
                                                         "right through under the platform.", MM),
]
POST_FIELDS = [
    ('post_sp', "Post spacing", 300.0, 20000.0, 0, "Timber: how far apart the trestles are. Concrete: how far "
                                                    "apart the posts in the face are.", MM),
    ('post_w', "Post width", 50.0, 2000.0, 0, "How wide the posts are.", MM),
    ('post_out', "Posts stand out", 1.0, 500.0, 0, "Concrete: how far the posts stand out from the slabs.", MM),
    ('plank_w', "Plank width", 50.0, 2000.0, 0, "Timber: how wide each deck plank is.", MM),
    ('plank_gap', "Gap between planks", 0.0, 200.0, 0, "Timber: the gap between the planks.", MM),
    ('plank_t', "Plank thickness", 20.0, 500.0, 0, "Timber: how thick the deck planks are.", MM),
    ('beam_d', "Beam depth", 50.0, 2000.0, 0, "Timber: how deep the beams under the planks are.", MM),
    ('brace_w', "Brace width", 30.0, 1000.0, 0, "Timber: how wide the cross braces are.", MM),
]
PLACE_FIELDS = [
    ('track_off', "Track middle to platform edge", 0.0, 10000.0, 0, "With the line along the middle of the "
                  "track: how far it is from there to the platform edge. UK standard gauge: about 1450.", MM),
    ('sec_len', "Cut into lengths of", 500.0, 1000000.0, 0, "The long pieces are cut into lengths no longer "
                "than this (and no longer than the print bed) - and on a curve wherever it turns.", MM),
    ('bed_len', "Print bed length", 20.0, 2000.0, 0, "How long a piece your print bed takes, in mm on the "
                "bed (the model size).", " mm on the bed"),
    ('custom_scale', "Custom scale   1 :", 1.0, 5000.0, 1, "Your own scale, as 1 : this number.", ""),
]
ALL_P_FIELDS = SIZE_FIELDS + EDGE_FIELDS + BUILD_FIELDS + RAMP_FIELDS + ARCH_FIELDS_P + POST_FIELDS + PLACE_FIELDS

EDDY_TIPS = {
    'Platform type': "What the platform is built of: brick, stone, brick with arches in the face, timber on "
                     "trestles, concrete posts and slabs, or modern (concrete with a yellow line and tactile "
                     "paving).",
    'Side or island': "A side platform has track along one edge and a wall down the back. An island platform "
                      "has track both sides - a face wall and coping on each.",
    'Back': "A side platform: a wall down the back, or none if it's built against a bank.",
    'Tactile strip': "Modern platforms: a strip of tactile (warning) paving just behind the coping.",
    'Start end': "A square end, or a ramp sloping down to the ground (1 in 8, like a real platform ramp).",
    'Finish end': "A square end, or a ramp sloping down at the finish end (the end at your line's last point).",
    'Line is': "If you select a line: is it the platform edge (the front of the coping), or the middle of the "
               "track (then set how far the platform edge is from it)?",
    'Platform is on the': "Which side of your line the platform is, looking along the line from its start.",
    'As long as the line': "Ticked, the platform is made as long as the line you selected.",
    'Start from the other end of the line': "The platform starts at one end of your line. Tick this if it came "
                                            "out the wrong way round.",
    'Paint the pieces': "Brick, stone, coping, surface and line colours, so the pieces are easy to tell apart.",
    'Build the platform': "Builds the platform along the line you selected, or at the middle of the model with "
                          "nothing selected.",
}

INFO_TEXT = ("<b>How to use it</b><br>"
             "Go through 'Start here', or set the pages and click 'Build the platform'. Draw a line along the "
             "platform edge (or the middle of the track) first and select it - straights and curves joined "
             "together are followed all the way, the platform turning where it's cut into lengths. With nothing "
             "selected it's built at the middle of the model.<br><br>"
             "<b>Printing</b><br>"
             "Every piece is its own group. The face walls, back wall and end walls are marked for Brick & Block "
             "Studio, so they can be bricked or stoned. Long pieces are cut into lengths that fit your print bed. "
             "In Scale Studio's Pieces page pick 'Every group with faces' and tick 'Lay each piece flat'.<br><br>"
             "<b>Sizes</b><br>"
             "Type them full size (real world) or in model mm at your scale - the platform is always BUILT full "
             "size and Scale Studio takes it down to your scale when you print.")


def _platform_icon(kind, ptype='side', w=110, h=64):
    """A little picture of each kind of platform, for Start here."""
    from PySide6.QtGui import QPixmap, QPainter, QColor, QPen, QPolygonF
    from PySide6.QtCore import QPointF, Qt, QRectF
    pm = QPixmap(w, h)
    pm.fill(QColor(236, 242, 248))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    gnd = h - 10
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(150, 140, 120))
    p.drawRect(0, gnd, w, 10)
    # the track in front
    p.setBrush(QColor(90, 80, 70))
    p.drawRect(0, gnd - 4, w, 4)
    top = gnd - 26
    face = {'stone': QColor(196, 178, 150), 'timber': QColor(120, 92, 62), 'concrete': QColor(186, 184, 176),
            'modern': QColor(186, 184, 176)}.get(kind, QColor(168, 82, 60))
    x0, x1 = 8, w - 8
    if kind == 'timber':
        p.setBrush(face)
        for k in range(5):
            xx = x0 + 4 + k * (x1 - x0 - 8) / 4.0
            p.drawRect(QRectF(xx - 2, top + 5, 4, gnd - top - 5))
        p.setPen(QPen(face, 2))
        for k in range(4):
            xa = x0 + 4 + k * (x1 - x0 - 8) / 4.0
            xb = x0 + 4 + (k + 1) * (x1 - x0 - 8) / 4.0
            p.drawLine(QPointF(xa, gnd), QPointF(xb, top + 9))
        p.setPen(Qt.NoPen)
        p.setBrush(face.lighter(130))
        p.drawRect(QRectF(x0 - 2, top, x1 - x0 + 4, 5))
        p.setBrush(face.darker(120))
        p.drawRect(QRectF(x0, top + 5, x1 - x0, 4))
    else:
        p.setBrush(face)
        p.drawPolygon(QPolygonF([QPointF(x0 - 6, gnd), QPointF(x0 + 10, top), QPointF(x1 - 10, top),
                                 QPointF(x1 + 6, gnd)]))
        if kind in ('brick', 'arched'):
            p.setPen(QPen(face.darker(140), 0.6))
            for yy in range(int(top) + 8, gnd, 4):
                p.drawLine(QPointF(x0 + 2, yy), QPointF(x1 - 2, yy))
            p.setPen(Qt.NoPen)
        if kind == 'arched':
            p.setBrush(QColor(60, 40, 35))
            for k in range(4):
                cx = x0 + 22 + k * 22
                p.drawRect(QRectF(cx - 6, gnd - 9, 12, 9))
                p.drawEllipse(QRectF(cx - 6, gnd - 15, 12, 12))
        if kind == 'concrete' or kind == 'modern':
            p.setBrush(face.darker(115))
            for k in range(7):
                xx = x0 + 8 + k * (x1 - x0 - 16) / 6.0
                p.drawRect(QRectF(xx - 2, top + 5, 4, gnd - top - 5))
        if kind == 'stone':
            p.setPen(QPen(face.darker(140), 0.6))
            for yy in range(int(top) + 9, gnd, 7):
                p.drawLine(QPointF(x0 + 2, yy), QPointF(x1 - 2, yy))
            p.setPen(Qt.NoPen)
        p.setBrush(QColor(214, 208, 196))
        p.drawRect(QRectF(x0 + 6, top - 3, x1 - x0 - 12, 5))
        p.setBrush(QColor(240, 200, 30) if kind == 'modern' else QColor(250, 250, 245))
        p.drawRect(QRectF(x0 + 6, top - 4, x1 - x0 - 12, 1.6))
        if kind == 'modern':
            p.setBrush(QColor(214, 190, 120))
            p.drawRect(QRectF(x0 + 6, top - 2.4, x1 - x0 - 12, 1.2))
    if ptype == 'island':
        p.setPen(QColor(60, 60, 60))
        p.drawText(QRectF(0, 0, w, 14), Qt.AlignCenter, "island")
    p.end()
    return pm


PLATFORM_PICTURES = [("Victorian brick", "Victorian brick platform", 'brick', 'side'),
                     ("Stone", "Stone platform", 'stone', 'side'),
                     ("Arches in the face", "Brick platform with arches in the face", 'arched', 'side'),
                     ("Island", "Island platform - brick", 'brick', 'island'),
                     ("Timber halt", "Timber halt platform", 'timber', 'side'),
                     ("Concrete", "Concrete posts and slabs (Southern style)", 'concrete', 'side'),
                     ("Modern", "Modern platform - yellow line and tactile", 'modern', 'side')]


class PlatformPicker(QWidget):
    """Picture buttons: click the platform you want."""
    def __init__(self, on_pick, parent=None):
        super().__init__(parent)
        from PySide6.QtWidgets import QGridLayout, QToolButton
        from PySide6.QtCore import QSize, Qt
        from PySide6.QtGui import QIcon
        g = QGridLayout(self)
        g.setContentsMargins(0, 0, 0, 0)
        g.setSpacing(4)
        self.buttons = []
        for i, (lab, preset, kind, pt) in enumerate(PLATFORM_PICTURES):
            b = QToolButton()
            try:
                b.setIcon(QIcon(_platform_icon(kind, pt)))
                b.setIconSize(QSize(110, 64))
            except Exception as e:
                print("Platform picture not drawn: %s" % e)
            b.setText(lab)
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            b.setCheckable(True)
            b.setAutoExclusive(True)
            b.setToolTip("Set up a %s platform - you can change everything afterwards." % lab.lower())
            b.setStyleSheet("QToolButton { padding: 2px; } QToolButton:checked { background-color: #c8e6c9; "
                            "border: 2px solid #2e7d32; border-radius: 4px; }")
            b.clicked.connect(lambda *_a, pr=preset: on_pick(pr))
            g.addWidget(b, i // 4, i % 4)
            self.buttons.append(b)


def section_drawing(P, v):
    """The platform across, for the preview: [(outline (y, z), colour, holes)], the track side on the left."""
    col = lambda t: PAINT.get(t, PAINT['inner'])[1]
    H, co, ct, wt, st, yb, cw = P.H, P.co, P.ct, P.wt, P.st, P.yb, P.cw
    face = _plat_face_kind(v)
    items = []
    if P.timber:
        pw = max(_f(v, 'post_w'), 50.0)
        pt = max(_f(v, 'plank_t'), 20.0)
        bd = max(_f(v, 'beam_d'), 50.0)
        items.append((rect(0.0, H - pt - bd, yb, H - pt), col('timber')))
        items.append((rect(0.0, 0.0, pw, H - pt - bd), col('timber')))
        items.append((rect(yb - pw, 0.0, yb, H - pt - bd), col('timber')))
        items.append((rect(-co, H - pt, yb + (co if P.island else 0.0), H), col('timber')))
    else:
        tw = max(_f(v, 'tact_w'), 50.0) if v.get('tactile') else 0.0
        y1s = (yb - (cw - co) - tw) if P.island else yb
        items.append((rect(cw - co + tw, H - st, y1s, H), col('surface')))
        sides = [(lambda y: y)] + ([lambda y: yb - y] if P.island else [])
        for f in sides:
            def r(y0, z0, y1, z1, t):
                a_, b_ = f(y0), f(y1)
                items.append((rect(min(a_, b_), z0, max(a_, b_), z1), col(t)))
            r(0.0, 0.0, wt, H - ct, face)
            r(-co, H - ct, cw - co, H, 'coping')
            if tw:
                r(cw - co, H - st, cw - co + tw, H, 'tactile')
        if not P.island and v.get('back', 'wall') == 'wall':
            bt = max(_f(v, 'back_t'), 20.0)
            items.append((rect(yb - bt, 0.0, yb, H - st), col(face)))
    return [(pts, c, []) for pts, c in items]


class PlatformPreview(QWidget):
    """The platform from the front (with the ramps) and across (its cross-section)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 260)
        self.elev, self.sect = [], []
        self.msg = ""
        self.caption = ""

    def show_platform(self, v):
        try:
            P = platform_layout(v)
            parts = platform_pieces(P, v)
            el, se = [], []
            col = lambda t: PAINT.get(t, PAINT['inner'])[1]
            # front view: the face and coping outlines, flattened
            for kind, bs in parts:
                for nm, t, so in bs:
                    if t in ('inner',) or so is None:
                        continue
                    # what's seen from the front: faces looking along -y
                    for fi, f in enumerate(so.faces):
                        nx, ny, nz = _newell(f)
                        if ny < -1e-6 and abs(ny) > abs(nx) and abs(ny) > abs(nz):
                            el.append((sum(q[1] for q in f) / len(f), [(q[0], q[2]) for q in f], col(t),
                                       [[(q[0], q[2]) for q in h] for h in so.holes.get(fi, ())]))
            se = section_drawing(P, v)
            el.sort(key=lambda it: -it[0])              # the furthest back first
            el = [it[1:] for it in el]
            self.elev, self.sect = el, se
            n = sum(len(b) for _k, b in parts)
            self.caption = "%.1f m long, %.0f mm high, %.1f m wide - %d pieces before cutting" % (
                P.L / 1000.0, P.H, P.W / 1000.0, n)
            self.msg = ""
        except Exception as e:
            self.elev, self.sect, self.msg = [], [], str(e)
        self.update()

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPolygonF, QPen, QFont, QPainterPath
        from PySide6.QtCore import QPointF, Qt
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing)
            p.fillRect(self.rect(), QColor(246, 246, 242))
            if not self.elev:
                p.drawText(self.rect(), Qt.AlignCenter | Qt.TextWordWrap, self.msg or "No preview")
                return
            h_cap = 18
            W_, H_ = self.width() - 20, self.height() - 20 - h_cap

            def draw(items, x0, y0, w, h, label, stretch=1.0):
                xs = [q[0] for it in items for q in it[0]]
                zs = [q[1] for it in items for q in it[0]]
                if not xs:
                    return
                sc = min(w / ((max(xs) - min(xs)) or 1.0), (h - 16) / ((max(zs) - min(zs)) or 1.0))
                scz = min((h - 16) / ((max(zs) - min(zs)) or 1.0), sc * stretch)
                if scz > sc * 1.05:
                    label += "  (height stretched x%.0f)" % (scz / sc)
                ox = x0 + (w - (max(xs) - min(xs)) * sc) / 2.0 - min(xs) * sc
                oy = y0 + 16 + (h - 16) - ((h - 16) - (max(zs) - min(zs)) * scz) / 2.0 + min(zs) * scz
                for pts, rgb, hs in items:
                    c = QColor(*rgb)
                    path = QPainterPath()
                    path.addPolygon(QPolygonF([QPointF(ox + x * sc, oy - z * scz) for x, z in pts]))
                    path.closeSubpath()
                    for h in hs:
                        path.addPolygon(QPolygonF([QPointF(ox + x * sc, oy - z * scz) for x, z in h]))
                        path.closeSubpath()
                    path.setFillRule(Qt.OddEvenFill)
                    p.setBrush(c)
                    p.setPen(QPen(c.darker(160), 0.6))
                    p.drawPath(path)
                p.setPen(QColor(110, 110, 110))
                p.drawText(int(x0), int(y0), int(w), 14, Qt.AlignLeft | Qt.AlignVCenter, label)
            top = 10 + h_cap
            draw(self.elev, 10, top, W_, H_ * 0.5, "From the track side", stretch=8.0)
            draw(self.sect, 10, top + H_ * 0.52, W_ * 0.6, H_ * 0.48, "Across (track on the left)")
            f = QFont()
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor(50, 50, 50))
            p.drawText(8, 4, self.width() - 16, h_cap, Qt.AlignLeft | Qt.AlignVCenter, self.caption)
        finally:
            p.end()


class PlatformKey(QWidget):
    """What each lettered size is: the platform across, and along."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 380)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPolygonF
        from PySide6.QtCore import QPointF, Qt, QRectF
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing)
            p.fillRect(self.rect(), QColor(250, 250, 247))
            f = QFont()
            f.setPointSize(9)
            p.setFont(f)
            dim = QPen(QColor(200, 30, 30), 1.2)

            def arrow(x1, y1, x2, y2, letter, tx, ty):
                p.setPen(dim)
                p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
                for (ax, ay), (bx, by) in (((x1, y1), (x2, y2)), ((x2, y2), (x1, y1))):
                    d = math.hypot(bx - ax, by - ay) or 1.0
                    ux, uy = (bx - ax) / d, (by - ay) / d
                    p.drawLine(QPointF(ax, ay), QPointF(ax + ux * 6 - uy * 3, ay + uy * 6 + ux * 3))
                    p.drawLine(QPointF(ax, ay), QPointF(ax + ux * 6 + uy * 3, ay + uy * 6 - ux * 3))
                p.setPen(QColor(200, 30, 30))
                fb = QFont(f)
                fb.setBold(True)
                p.setFont(fb)
                p.drawText(QRectF(tx - 20, ty - 8, 40, 16), Qt.AlignCenter, letter)
                p.setFont(f)
            # across
            p.setPen(QColor(60, 60, 60))
            p.drawText(10, 16, "Across the platform (track on the left)")
            gx, gy = 30, 200
            s = 0.11
            co, cw, ct, H, W, wt, st = 300, 600, 150, 915, 2600, 300, 100
            X = lambda y: gx + 40 + (y + co) * s * 1.0 / 1.0 * 1.0
            Z = lambda z: gy - z * s
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(90, 80, 70))
            p.drawRect(QRectF(gx - 20, gy - 6, 60, 6))
            p.setBrush(QColor(168, 82, 60))
            p.drawRect(QRectF(X(0), Z(H - ct), wt * s, (H - ct) * s))
            p.drawRect(QRectF(X(W - co - 225), Z(H - st), 225 * s, (H - st) * s))
            p.setBrush(QColor(110, 110, 112))
            p.drawRect(QRectF(X(cw - co), Z(H), (W - cw) * s, st * s))
            p.setBrush(QColor(205, 200, 188))
            p.drawRect(QRectF(X(-co), Z(H), cw * s, ct * s))
            p.setPen(QPen(QColor(150, 140, 120), 1))
            p.drawLine(QPointF(gx - 20, gy), QPointF(X(W), gy))
            arrow(X(W) + 14, Z(0), X(W) + 14, Z(H), "B", X(W) + 26, Z(H / 2))
            arrow(X(-co), Z(H) - 22, X(W - co), Z(H) - 22, "C", X(W / 2), Z(H) - 32)
            arrow(X(-co), Z(H) - 8, X(0), Z(H) - 8, "D", X(-co / 2) - 4, Z(H) + 2 - 40 + 30)
            arrow(X(-co), Z(H - ct) + 14, X(cw - co), Z(H - ct) + 14, "E", X(-co) - 12, Z(H - ct) + 14)
            arrow(X(-co) - 10, Z(H), X(-co) - 10, Z(H - ct), "F", X(-co) - 22, Z(H - ct / 2))
            arrow(X(0), Z(200), X(wt), Z(200), "G", X(wt / 2), Z(200) - 12)
            arrow(X(W - co) - 40, Z(H), X(W - co) - 40, Z(H - st), "H", X(W - co) - 52, Z(H - st / 2))
            # along: the arches
            p.setPen(QColor(60, 60, 60))
            p.drawText(10, 250, "Along (arches in the face, ramps)")
            gy2 = 360
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(168, 82, 60))
            p.drawPolygon(QPolygonF([QPointF(20, gy2), QPointF(20, gy2 - 14), QPointF(70, gy2 - 80),
                                     QPointF(300, gy2 - 80), QPointF(300, gy2)]))
            p.setBrush(QColor(60, 40, 35))
            for k in range(3):
                cx = 120 + k * 60
                p.drawRect(QRectF(cx - 15, gy2 - 30, 30, 30))
                p.drawEllipse(QRectF(cx - 15, gy2 - 45, 30, 30))
            arrow(105, gy2 + 10, 135, gy2 + 10, "J", 120, gy2 + 22)
            arrow(135, gy2 - 55, 165, gy2 - 55, "K", 150, gy2 - 66)
            arrow(95, gy2, 95, gy2 - 30, "L", 85, gy2 - 15)
            arrow(20, gy2 + 10, 70, gy2 + 10, "ramp", 45, gy2 + 22)
            arrow(20, gy2 - 95, 300, gy2 - 95, "A", 160, gy2 - 106)
        finally:
            p.end()


class PlatformDialog(QDialog):
    def __init__(self, cur, viewport, tool):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self.user_presets = load_presets()
        self._busy = False
        self._unit = 1.0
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
        self.preview = PlatformPreview()
        self.left = QTabWidget()
        self.left.addTab(self.preview, "Preview")
        from PySide6.QtWidgets import QScrollArea
        sc_ = QScrollArea()
        sc_.setWidgetResizable(True)
        sc_.setWidget(PlatformKey())
        self.left.addTab(sc_, "Key (A - L)")
        self.left.setTabToolTip(1, "What each lettered size is.")
        row.addWidget(self.left, 1)
        self.tabs = TwoRowTabs(2)
        row.addWidget(self.tabs, 1)
        self.sp = {}
        self.mm_keys = {}
        self.page_start = QWidget()
        self.tabs.addTab(self.page_start, "Start here")

        def page(title):
            w = QWidget()
            fl = QFormLayout(w)
            self.tabs.addTab(w, title)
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

        def note(fl, text):
            n_ = QLabel(text)
            n_.setWordWrap(True)
            n_.setStyleSheet("color: gray;")
            fl.addRow(n_)
            return n_

        # ---- Platform
        fp = page("Platform")
        self.cb_kind = combo(fp, "Platform type", PLATFORM_KINDS, EDDY_TIPS['Platform type'])
        self.cb_ptype = combo(fp, "Side or island", PLATFORM_TYPES, EDDY_TIPS['Side or island'])
        self.cb_back = combo(fp, "Back", BACKS, EDDY_TIPS['Back'])
        spins(fp, SIZE_FIELDS)
        self.lbl_size = note(fp, "")
        # ---- Edge & coping
        fe = page("Edge & coping")
        spins(fe, EDGE_FIELDS[:3])
        note(fe, "No painted edge line is made - paint the white or yellow line on the coping.")
        self.ck_tact = check(fe, "Tactile strip behind the coping", EDDY_TIPS['Tactile strip'])
        spins(fe, EDGE_FIELDS[4:])
        # ---- Walls
        fw = page("Walls")
        spins(fw, BUILD_FIELDS)
        note(fw, "The face wall, back wall and end walls are marked for Brick & Block Studio - brick or stone "
                 "them afterwards.")
        # ---- Ends & ramps
        fr = page("Ends & ramps")
        self.cb_end_s = combo(fr, "Start end", END_KINDS, EDDY_TIPS['Start end'])
        self.cb_end_f = combo(fr, "Finish end", END_KINDS, EDDY_TIPS['Finish end'])
        spins(fr, RAMP_FIELDS)
        self.lbl_ramp = note(fr, "")
        # ---- Arches (arched face)
        fa = page("Arches")
        note(fa, "For 'Brick with arches in the face': a row of arches going right through under the level part of the "
                 "face, each with a brick ring.")
        spins(fa, ARCH_FIELDS_P)
        self.lbl_arch = note(fa, "")
        # ---- Timber & concrete
        ft = page("Timber & concrete")
        spins(ft, POST_FIELDS)
        # ---- Place & print
        fz = page("Place & print")
        note(fz, "Select a line along the platform edge (or the middle of the track) and it's built along it - "
                 "straights and curves joined together are followed all the way. With nothing selected it's "
                 "built at the middle of the model.")
        self.cb_line = combo(fz, "Line is", LINE_IS, EDDY_TIPS['Line is'])
        spins(fz, PLACE_FIELDS[:1])
        self.cb_side = combo(fz, "Platform is on the", SIDES, EDDY_TIPS['Platform is on the'])
        self.ck_fit = check(fz, "As long as the line", EDDY_TIPS['As long as the line'])
        self.ck_rev = check(fz, "Start from the other end of the line", EDDY_TIPS['Start from the other end of the line'])
        self.cb_units = combo(fz, "Sizes typed in", UNIT_MODES,
                              "Real-world mm: every size box is the full-size platform. Model mm: every size box "
                              "is the size in your model, at the model scale below. Either way it's BUILT full "
                              "size and Scale Studio scales it down when you print.")
        self.cb_scale = combo(fz, "Model scale", MODEL_SCALES, "Your model's scale - for typing sizes in model mm "
                                                               "and for the print bed lengths.")
        spins(fz, PLACE_FIELDS[3:])
        spins(fz, PLACE_FIELDS[1:3])
        self.ck_paint = check(fz, "Paint the pieces", EDDY_TIPS['Paint the pieces'])
        self.lbl_units = note(fz, "")
        self.lbl_units.setStyleSheet("QLabel { background-color: #fff3cd; color: #7a4a00; border: 2px solid "
                                     "#e0a800; border-radius: 5px; padding: 6px; font-weight: bold; }")
        for w_ in (self.cb_units, self.cb_scale):
            w_.currentIndexChanged.connect(lambda *_a: self.apply_units(True))
        self.sp['custom_scale'][0].valueChanged.connect(lambda *_a: self.apply_units(True))

        # ---- presets
        prow = QHBoxLayout()
        prow.setContentsMargins(0, 0, 0, 0)
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        prow.addWidget(self.cb_preset, 1)
        b_up = QPushButton("▲")
        b_up.setToolTip("Moves the preset you have open up the list.")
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
        self.preset_bar = QWidget()
        self.preset_bar.setLayout(prow)
        lay.addWidget(self.preset_bar)
        brow = QHBoxLayout()
        self.b_build = QPushButton("Build the platform")
        self.b_build.setDefault(True)
        b_close = QPushButton("Close")
        self.cb_lasttab = QCheckBox("Open at the last page used")
        self.cb_lasttab.setToolTip("Ticked, the window opens at the page you had open last time.")
        st = _ui_settings()
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        brow.addWidget(self.b_build)
        brow.addStretch(1)
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.setToolTip("Shows how to use it, and what the last platform you built came out like.")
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
        last = _ui_settings().get('last_preset')
        if last and last in self.preset_order():
            self.refresh_presets(select=last)
        self.make_start_here()
        if self.cb_lasttab.isChecked():
            try:
                self.tabs.setCurrentIndex(int(st.get('tab', 0)))
            except Exception:
                pass
        self.tabs.currentChanged.connect(lambda i: _ui_settings_save(tab=int(i)))
        self.tabs.currentChanged.connect(lambda i: self.preset_bar.setVisible(int(i) != 0))
        self.preset_bar.setVisible(self.tabs.currentIndex() != 0)
        self.cb_lasttab.toggled.connect(lambda on: _ui_settings_save(remember_tab=bool(on)))
        self.changed()

    def make_start_here(self):
        self.lbl_picked = QLabel()
        self.lbl_picked.setWordWrap(True)

        def picked():
            try:
                scene = getattr(self.viewport, 'scene', None)
                n = len(selected_lines(scene)) if scene is not None else 0
            except Exception:
                n = 0
            if n:
                self.lbl_picked.setText("A line is selected - the platform goes along it.")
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
        self.picker = PlatformPicker(self.pick_platform)
        steps = [
            ("What sort of platform", "Click the platform you want - it fills everything in, and the next steps "
                                      "fit it to your layout.",
             [('widget', None, self.picker), ('combo', "Or a preset", self.cb_preset),
              ('combo', "Side or island", self.cb_ptype),
              ('combo', "Type sizes in", self.cb_units), ('combo', "Model scale", self.cb_scale),
              ('spin', 'custom_scale'),
              ('warn', "Whichever you pick, the platform is BUILT FULL SIZE (real world) in IngeTrazo. Scale "
                       "Studio scales it down when you print - set the SAME scale there.")]),
            ("Its size", "How long, high and wide the platform is.",
             [('spin', 'length'), ('spin', 'height'), ('spin', 'width'), ('combo', "Back", self.cb_back),
              ('note', "Height: from the ground the platform stands on up to its top. UK platforms are 915 mm "
                       "above the rails. Width: from the platform edge to the back.")]),
            ("The edge", "The coping along the edge.",
             [('spin', 'cope_over'), ('spin', 'cope_w'), ('spin', 'cope_t'), ('check', self.ck_tact),
              ('note', "Paint the white or yellow edge line on the coping.")]),
            ("The ends", "Square ends, or ramps down to the ground.",
             [('combo', "Start end", self.cb_end_s), ('combo', "Finish end", self.cb_end_f),
              ('spin', 'ramp_ratio'), ('widget', None, self.lbl_ramp)]),
            ("Where it goes", "Select a line along the platform edge (or the middle of the track), or nothing for "
                              "the middle of the model.",
             [('widget', None, self.lbl_picked), ('combo', "Line is", self.cb_line), ('spin', 'track_off'),
              ('combo', "Platform is on the", self.cb_side), ('check', self.ck_fit), ('check', self.ck_rev),
              ('note', "Straights and curves joined into one line (Join Segments) are followed all the way.")]),
            ("Build it", "Build the platform.",
             [('button', "Build the platform", lambda: self.tool.build(self)),
              ('button', "↺ Start a new platform", lambda: self.start.go(0)),
              ('note', "What it made shows under Info. Next: brick or stone the walls with Brick & Block Studio, "
                       "then Scale Studio to print. Everything is on the pages to the right to fine-tune.")]),
        ]
        try:
            self.start = StartHere(self, self.page_start, steps, on_show={4: picked},
                                   intro="Go through the steps with Next - each one fills in the pages to the "
                                         "right, so you can fine-tune them there afterwards.")
        except Exception as e:
            print("%s: 'Start here' page not made: %s" % (PLUGIN_NAME, e))

    def pick_platform(self, name):
        d = BUILTIN_PRESETS.get(name)
        if not d:
            return
        cur = self.values()
        keep = {k: cur[k] for k in ('units', 'model_scale', 'custom_scale', 'line_is', 'track_off', 'side',
                                    'fit_line', 'line_rev', 'paint', 'bed_len', 'length') if k in cur}
        new = dict(DEFAULTS)
        new.update(d)
        new.update(keep)
        if 'length' in d:
            new['length'] = d['length']
        self.set_values(new)

    def _scale(self):
        try:
            sc = float(self.cb_scale.currentData() or 0.0)
            if sc < 0:
                sc = float(self.sp['custom_scale'][0].value())
            return max(sc, 1.0)
        except Exception:
            return 76.2

    def apply_units(self, convert=True):
        if getattr(self, '_in_units', False):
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
            self.sp['custom_scale'][0].setEnabled((self.cb_scale.currentData() or 0) < 0)
            self.lbl_units.setText("⚠  " + ("You're typing MODEL sizes at 1:%g. " % self._scale() if model else
                                                  "You're typing REAL-WORLD (full-size) sizes. ") +
                                   "Either way the platform is BUILT FULL SIZE in IngeTrazo. Scale Studio scales it "
                                   "down when you print - set the SAME scale there.")
            st_ = getattr(self, 'start', None)
            if st_ is not None:
                st_.sync_ranges()
            if convert:
                self.set_values(real)
        finally:
            self._in_units = False

    def values(self):
        v = dict(kind=self.cb_kind.currentData() or 'brick', ptype=self.cb_ptype.currentData() or 'side',
                 back=self.cb_back.currentData() or 'wall',
                 tactile=self.ck_tact.isChecked(), end_start=self.cb_end_s.currentData() or 'square',
                 end_finish=self.cb_end_f.currentData() or 'square', line_is=self.cb_line.currentData() or 'edge',
                 side=self.cb_side.currentData() or 'left', fit_line=self.ck_fit.isChecked(),
                 line_rev=self.ck_rev.isChecked(), units=self.cb_units.currentData() or 'real',
                 model_scale=self.cb_scale.currentData() if self.cb_scale.currentData() is not None else 76.2,
                 paint=self.ck_paint.isChecked())
        u = getattr(self, '_unit', 1.0)
        for key, (s, _) in self.sp.items():
            v[key] = float(s.value()) * (u if key in self.mm_keys else 1.0)
        return v

    def set_values(self, d):
        self._busy = True
        try:
            for cb, key in ((self.cb_kind, 'kind'), (self.cb_ptype, 'ptype'), (self.cb_back, 'back'),
                            (self.cb_end_s, 'end_start'), (self.cb_end_f, 'end_finish'),
                            (self.cb_line, 'line_is'), (self.cb_side, 'side'), (self.cb_units, 'units'),
                            (self.cb_scale, 'model_scale')):
                i_ = cb.findData(d.get(key, DEFAULTS[key]))
                cb.setCurrentIndex(max(0, i_))
            self.sp['custom_scale'][0].setValue(float(d.get('custom_scale', DEFAULTS['custom_scale'])))
            self.apply_units(False)
            for c, key in ((self.ck_tact, 'tactile'), (self.ck_fit, 'fit_line'), (self.ck_rev, 'line_rev'),
                           (self.ck_paint, 'paint')):
                c.setChecked(bool(d.get(key, DEFAULTS[key])))
            u = self._unit
            for key, (s, _) in self.sp.items():
                if key == 'custom_scale':
                    continue
                s.setValue(float(d.get(key, DEFAULTS[key])) / (u if key in self.mm_keys else 1.0))
        finally:
            self._busy = False
        self.changed()

    def changed(self, *_):
        if self._busy:
            return
        v = self.values()
        _ui_settings_save(last_values={k: v[k] for k in DEFAULTS if k in v})
        kind = v['kind']
        timber = kind == 'timber'
        island = v['ptype'] == 'island'
        self.cb_back.setEnabled(not island and not timber)
        for k in ('arch_span', 'arch_pier', 'arch_spring', 'ring_depth', 'ring_proud', 'barrel_t', 'arch_depth'):
            self.sp[k][0].setEnabled(kind == 'arched')
        for k in ('post_sp', 'post_w'):
            self.sp[k][0].setEnabled(kind in ('timber', 'concrete'))
        self.sp['post_out'][0].setEnabled(kind == 'concrete')
        for k in ('plank_w', 'plank_gap', 'plank_t', 'beam_d', 'brace_w'):
            self.sp[k][0].setEnabled(timber)
        for k in ('cope_w', 'cope_t', 'wall_t', 'surf_t', 'end_t'):
            self.sp[k][0].setEnabled(not timber)
        self.sp['back_t'][0].setEnabled(not timber and not island and v['back'] == 'wall')
        self.ck_tact.setEnabled(not timber)
        self.sp['tact_w'][0].setEnabled(v['tactile'] and not timber)
        for w_ in (self.cb_end_s, self.cb_end_f):
            w_.setEnabled(not timber)
        ramps = not timber and 'ramp' in (v['end_start'], v['end_finish'])
        for k in ('ramp_ratio', 'ramp_low'):
            self.sp[k][0].setEnabled(ramps)
        self.sp['track_off'][0].setEnabled(v['line_is'] == 'track')
        try:
            P = platform_layout(v)
            sc = self._scale()
            t_ = "%.0f mm long, %.0f mm high, %.0f mm wide." % (P.L, P.H, P.W)
            t_ += "\nIn the model at 1:%g: %.1f mm long, %.1f mm high, %.1f mm wide." % (sc, P.L / sc, P.H / sc,
                                                                                       P.W / sc)
            if P.problems:
                t_ += "\n" + "\n".join(P.problems)
            self.lbl_size.setText(t_)
            if ramps:
                self.lbl_ramp.setText("Each ramp is %.0f mm long (%.1f mm in the model)." % (P.rl, P.rl / sc))
            else:
                self.lbl_ramp.setText("")
            if kind == 'arched':
                self.lbl_arch.setText("%d arches fit along the level part." % len(P.arches))
        except Exception as e:
            self.lbl_size.setText(str(e))
        try:
            self.start.refresh_enabled()
        except Exception:
            pass
        self.preview.show_platform(v)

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


def _laid(so, fn):
    """A piece laid along its bit of the line. A face that would come out twisted (the sloping top of a
    ramp on a curve) is put in as flat triangles, so every face stays flat."""
    s = Solid()
    for fi, f in enumerate(so.faces):
        hs = so.holes.get(fi, ())
        mf = [fn(p) for p in f]
        if _flat_enough(mf, 0.01):
            s.add(mf, [[fn(p) for p in h] for h in hs])
        else:
            for t in triangulate(f, hs):
                s.add([fn(p) for p in t])
    _keep_marks(so, s)
    return s.fix()


def build_platform(v, chain_mm=None):
    """(parts laid in the model in mm, the layout, the maps, a note) - chain_mm: your line, in mm, or None."""
    if chain_mm and len(chain_mm) >= 2:
        if v.get('line_rev'):
            chain_mm = list(reversed(chain_mm))
        path = [(p[0], p[1]) for p in chain_mm]
        run_ = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path[:-1], path[1:]))
        length = run_ if v.get('fit_line', True) else None
        z0 = chain_mm[0][2]
    else:
        path, length, z0 = None, None, 0.0
    P = platform_layout(v, length)
    if path is None:
        path = plan_path(P.L)
    bent = False
    if len(path) > 2:
        a, b = path[0], path[-1]
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        bent = any(abs((q[0] - a[0]) * (b[1] - a[1]) - (q[1] - a[1]) * (b[0] - a[0])) / ln > 1.0 for q in path)
    cuts = cut_points(P, v, bent)
    C = path_mapper(P, v, path, cuts)
    # made a length at a time (cut between the cut points), each length laid along its bit of the line
    xs = C['xs']
    kinds, order = {}, []
    try:
        for i in range(len(xs) - 1):
            _XCLIP[0] = (xs[i], xs[i + 1])
            fn = C['mapper_for'](i)
            al, ac = C['frame'](i)
            for kind, bs in platform_pieces(P, v):
                if kind not in kinds:
                    kinds[kind] = []
                    order.append(kind)
                for nm, t, so in bs:
                    if so is None:
                        continue
                    out_ = getattr(so, 'outside', None)
                    s2 = _laid(so, fn)
                    s2.wall = out_ is not None
                    if out_ is not None:
                        s2.outside_world = (al[0] * out_[0] + ac[0] * out_[1], al[1] * out_[0] + ac[1] * out_[1],
                                            out_[2])
                    kinds[kind].append((nm + ("" if len(xs) == 2 else " (length %d)" % (i + 1)), t, s2))
    finally:
        _XCLIP[0] = None
    parts = [(k, kinds[k]) for k in order if kinds[k]]
    parts = [(k, [(nm, t, so.mapped(lambda p, z0=z0: (p[0], p[1], p[2] + z0)) if z0 else so)
                  for nm, t, so in bs]) for k, bs in parts]
    return parts, P, C


class PlatformsTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+Z"
    description = "Railway platforms: brick, stone, arched, timber, concrete or modern, side or island, with " \
                  "copings, edge lines and ramps - built along your own line, curves and all, ready to print."

    _dialog = None

    def on_activate(self, viewport):
        dlg = PlatformsTool._dialog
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
        dlg = PlatformDialog(cur, viewport, self)
        PlatformsTool._dialog = dlg

        def closed(*_):
            PlatformsTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    def build(self, dlg):
        v = dlg.values()
        _ui_settings_save(last_values={k: v[k] for k in DEFAULTS if k in v})
        scene = getattr(dlg.viewport, 'scene', None)
        if scene is None:
            return
        chain = None
        lines = selected_lines(scene)
        if lines:
            chain = [(p[0] / SCALE, p[1] / SCALE, p[2] / SCALE) for p in chain_lines(lines)]
            chain = [p for i, p in enumerate(chain)
                     if i == 0 or math.hypot(p[0] - chain[i - 1][0], p[1] - chain[i - 1][1]) > 1e-3]
            if len(chain) < 2:
                QMessageBox.information(dlg, PLUGIN_NAME, "The line you selected goes straight up - draw it along "
                                                          "the platform edge, from one end to the other.")
                return
        try:
            parts, P, C = build_platform(v, chain)
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't work out the platform:\n%s" % e)
            return
        kind_name = {'brick': "brick", 'stone': "stone", 'arched': "brick (arched face)", 'timber': "timber",
                     'concrete': "concrete", 'modern': "modern"}.get(P.kind, P.kind)
        top = "Platform - %s%s" % (kind_name, ", island" if P.island else "")
        n_made = self.add_to_scene(dlg.viewport, parts, top, v)
        if n_made is None:
            return
        total = sum(len(b) for _k, b in parts)
        msg = "Built a %s%s platform %s: %.1f m long, %.0f mm high, %.1f m wide - %d pieces." % (
            kind_name, " island" if P.island else "", "along your line" if chain else "at the middle of the model", P.L / 1000.0, P.H,
            P.W / 1000.0, total)
        if chain and abs(C['angle']) > 0.5:
            msg += " It follows your line, turning %.1f degrees altogether." % abs(C['angle'])
        msg += (" Long pieces are cut into lengths that fit your print bed%s." % (
            " and turn with the curve" if chain and abs(C['angle']) > 0.5 else ""))
        msg += ("\nThe face, back and end walls are ready for Brick & Block Studio. In Scale Studio's Pieces page "
                "pick 'Every group with faces' and tick 'Lay each piece flat'.")
        if P.problems:
            msg += "\n" + "\n".join(P.problems)
        dlg.show_report(msg, bad=bool(P.problems))

    def add_to_scene(self, viewport, parts, top_name, v):
        stats = {'faces': 0, 'errors': 0, 'err': None}
        tol = 1e-7
        paint = bool(v.get('paint', True))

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
            for kind, pieces in parts:
                for name, typ, so in pieces:
                    out_ = getattr(so, 'outside_world', None) if getattr(so, 'wall', False) else None
                    so2 = so.mapped(lambda p: (p[0] * SCALE, p[1] * SCALE, p[2] * SCALE))
                    mesh = Mesh()
                    verts = {}

                    def vx(q):
                        k = (round(q[0] / tol), round(q[1] / tol), round(q[2] / tol))
                        if k not in verts:
                            verts[k] = VertexWrapper(*q)
                        return verts[k]
                    made = 0
                    for fi, pts in enumerate(so2.faces):
                        try:
                            hs = [[vx(q) for q in h] for h in so2.holes.get(fi, ())]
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
                        pn, rgb = PAINT.get(typ, PAINT['inner'])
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
                            g.ext[OUTSIDE_KEY] = list(out_)
                        else:
                            g.ext[NOT_WALL_KEY] = True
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
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add the platform:\n%s" % e)
            return None
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        if stats['errors']:
            print("%s: %d faces couldn't be made (%s)" % (PLUGIN_NAME, stats['errors'], stats['err']))
        return stats['faces']


def run(viewport=None):
    PlatformsTool().on_activate(viewport)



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


# Other plugins look for this one as "ed3d_platforms". IngeTrazo loads a plugin installed from its
# Extensions window under its catalogue name instead, so it's also put under that name here.
try:
    import sys as _ed3d_sys
    if __name__ != "ed3d_platforms" and _ed3d_sys.modules.get(__name__) is not None:
        _ed3d_sys.modules.setdefault("ed3d_platforms", _ed3d_sys.modules[__name__])
except Exception:
    pass
