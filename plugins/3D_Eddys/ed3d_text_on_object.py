# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Text on Object for IngeTrazo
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
3D Text on Object - type rows of words and put them on any face of any object.

Select a face (a wall, the top of a block, a sloping roof...), type the words - one row per line -
and click Put text on face.

  * Raised: the letters stand out from the face, as a group of their own (a piece for each row),
    so they can be coloured or printed on their own.
  * Cut in: the letters are carved into the face, as deep as you say - the object itself is
    changed (Ctrl+Z puts it back).
  * Any font on your computer, bold and italic, the letter height, the width (stretch or squash),
    the space between rows, left / centred / right, moved across or up, turned round.
  * Letter height 0 fits the words to the face.
  * Straight, or following the bottom or top edge of the face round a curve (a rocker, an arch).
  * A border round the edge of the face if you like, the words filling the space inside it.
Ctrl+Alt+Shift+T.
"""

import math
import os
import json
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtCore import Qt, QTimer, QPointF, QRectF
from PySide6.QtGui import QVector3D, QPainter, QPen, QColor, QBrush, QPainterPath, QFont
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QComboBox, QCheckBox,
                               QDoubleSpinBox, QSpinBox, QPushButton, QLabel, QMessageBox, QWidget,
                               QPlainTextEdit, QTabWidget, QFontComboBox)

PLUGIN_NAME = "3D Text on Object"
VERSION = "1.13"  # 1.13: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; 1.12: tick boxes show a white tick when ticked (a plain maroon box wasn't clear); 1.11: the version number is only in the title bar now, not the maroon header;  # 1.10: only the main button is gold (small buttons like Swap and Copy were turning gold and their words were cut off);  # 1.9: the new look - maroon header with its gold icon and version, cream background, maroon tabs and a gold main button; 1.8: Join to the object (on by default) - raised letters go into the object itself, sunk a touch into the face, so the slicer and Scale Studio see one piece (not letters laid off on their own); 1.7: round a curve the words sit in the middle of the band (not along its edge); Stretch to fill - with letter height 0, long words are made taller and narrower to fill the space; 1.6: straight words go in the middle of the face itself, up and down (on a curved rocker the box round it is off the face); letter height 0 fits the words inside the real shape of the face (and its border), not just the box round it - so they stay on a curved rocker; 1.5: the border works on curved faces (a rocker) - little sides that vanish as the border moves in are dropped, instead of giving up; 1.4: when the space round the words is too big, it says the sizes (the face, and the space taken up each side) so you can see what to change; 1.3: Model drawn bigger (x10, x100, x1000) - type the sizes as you want them printed, for models built big and scaled down on export (the SketchUp trick); 1.2: the words can follow the bottom (or top) edge of the face round a curve - a rocker, an arch; 1.1: a border round the face, following its shape and set in from its edge (raised or cut in, like the words), the words filling the space inside it; 1.0: rows of words on any face - raised (a group of their own) or cut in (carved into the object), any font, sized, stretched, lined up, moved and turned

SCALE = 0.001            # sizes are in mm; IngeTrazo stores geometry in metres
Z = (0.0, 0.0, 1.0)

STYLES = [("raised", "Raised (stand out from the face)"), ("cut", "Cut in (carved into the face)")]
FOLLOWS = [("straight", "Straight"), ("bottom", "Along the bottom edge (curved)"), ("top", "Along the top edge (curved)")]
DRAWN = [(1.0, "Real size"), (10.0, "10 times bigger"), (100.0, "100 times bigger"),
         (1000.0, "1000 times bigger (built big, scaled down on export)")]
SIZE_KEYS = ('letter_h', 'depth', 'margin', 'border', 'border_in', 'across', 'up')


def big(v):
    """The settings at the size the model is drawn: the sizes typed in are the printed sizes."""
    k = float(v.get('drawn_x', 1.0) or 1.0)
    if k == 1.0:
        return v
    out = dict(v)
    for key in SIZE_KEYS:
        out[key] = float(v.get(key, 0.0) or 0.0) * k
    return out


ALIGNS = [("centre", "Centred"), ("left", "Left"), ("right", "Right")]

DEFAULTS = dict(text="YOUR WORDS", style='raised', font="Arial", bold=True, italic=False,
                letter_h=100.0, width_pct=100.0, line_gap=40.0, depth=5.0, margin=20.0,
                align='centre', across=0.0, up=0.0, angle=0.0, flip=False, border=0.0, border_in=10.0, follow='straight', drawn_x=1.0, fill=True, join=True)

PRESETS = [
    ("Raised name plate", dict(text="NAME", style='raised', font="Arial", bold=True, italic=False,
                               letter_h=0.0, width_pct=100.0, line_gap=40.0, depth=5.0, margin=30.0,
                               align='centre', border=0.0, border_in=0.0)),
    ("Name plate with a border", dict(text="NAME", style='raised', font="Arial", bold=True, italic=False,
                                      letter_h=0.0, width_pct=100.0, line_gap=40.0, depth=5.0, margin=30.0,
                                      align='centre', border=20.0, border_in=10.0)),
    ("Date stone (cut in)", dict(text="ANNO\n1897", style='cut', font="Times New Roman", bold=False,
                                 italic=False, letter_h=0.0, width_pct=100.0, line_gap=40.0, depth=8.0,
                                 margin=40.0, align='centre')),
    ("Painted-on wall advert (raised, thin)", dict(text="FINE ALES\nAND STOUT", style='raised', font="Times New Roman",
                                                   bold=True, italic=False, letter_h=0.0, width_pct=100.0,
                                                   line_gap=30.0, depth=1.0, margin=100.0, align='centre')),
    ("Small label (cut in)", dict(text="LABEL", style='cut', font="Arial", bold=True, italic=False,
                                  letter_h=50.0, width_pct=100.0, line_gap=40.0, depth=2.0, margin=10.0,
                                  align='centre')),
]

UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_text_on_object.json")
PRESETS_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Text on Object")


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


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))


# ---------------------------------------------------------------------------
# Small helpers (the same as in the other 3D plugins)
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
    return (a[0] / L, a[1] / L, a[2] / L) if L > 1e-12 else (0.0, 0.0, 0.0)


def area2(poly):
    a = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        a += x1 * y2 - x2 * y1
    return a * 0.5


def clean(poly, eps=1e-6):
    out = []
    for p in poly:
        if not out or abs(p[0] - out[-1][0]) > eps or abs(p[1] - out[-1][1]) > eps:
            out.append((float(p[0]), float(p[1])))
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) <= eps and abs(out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out if len(out) >= 3 and abs(area2(out)) > 1e-9 else None


def _inside_pt(p, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        if (ay > p[1]) != (by > p[1]):
            if p[0] < ax + (p[1] - ay) * (bx - ax) / (by - ay):
                inside = not inside
    return inside


def _items(x):
    if x is None:
        return []
    if callable(x):
        try:
            x = x()
        except Exception:
            return []
    try:
        return list(x)
    except Exception:
        return []


def _pos(v):
    for get in (lambda q: (q.x(), q.y(), q.z()), lambda q: (q.x, q.y, q.z), lambda q: tuple(q)[:3]):
        try:
            p = get(v)
            return (float(p[0]), float(p[1]), float(p[2]))
        except Exception:
            continue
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
            pts = [p for p in (_pos(q) for q in _items(vs)) if p is not None]
            if len(pts) >= 3:
                out.append(pts)
    return out


def prism(outer, holes, z0, z1):
    """A solid from a 2D outline (with holes) between z0 and z1."""
    outer = clean(outer)
    if outer is None or z1 - z0 < 1e-9:
        return None
    if area2(outer) < 0:
        outer = list(reversed(outer))
    hs = []
    for h in holes or []:
        h = clean(h)
        if h is None:
            continue
        if area2(h) > 0:
            h = list(reversed(h))
        hs.append(h)
    faces = [([(x, y, z1) for x, y in outer], [[(x, y, z1) for x, y in h] for h in hs]),
             ([(x, y, z0) for x, y in reversed(outer)], [[(x, y, z0) for x, y in reversed(h)] for h in hs])]
    for loop in [outer] + hs:
        n = len(loop)
        for i in range(n):
            (ax, ay), (bx, by) = loop[i], loop[(i + 1) % n]
            faces.append(([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], []))
    return faces


def group_loops(loops):
    """[(outline, [holes])]: a loop inside an odd number of others is a hole in the smallest one."""
    info = []
    for i, lp in enumerate(loops):
        a = abs(area2(lp))
        inside = [j for j, other in enumerate(loops) if j != i and abs(area2(other)) > a
                  and _inside_pt(lp[0], other)]
        info.append((i, inside))
    outers = {i: [] for i, inside in info if len(inside) % 2 == 0}
    for i, inside in info:
        if len(inside) % 2 == 1:
            parents = [j for j in inside if j in outers]
            if parents:
                outers[min(parents, key=lambda j: abs(area2(loops[j])))].append(loops[i])
    return [(loops[i], hs) for i, hs in outers.items()]


def thin(pts, tol):
    """Fewer points on a curved outline (far finer than any print still)."""
    if len(pts) < 8:
        return pts
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= tol:
            out.append(p)
    return out if len(out) >= 3 and abs(area2(out)) > 0.5 * abs(area2(pts)) else pts


# --- groups and their placements (as in 3D Openings) ---
def _kids_of(g):
    out = []
    for attr in ('children', 'groups'):
        out += _items(getattr(g, attr, None))
    return out


def _walk_groups(groups, out, depth=0):
    for g in _items(groups):
        if depth > 50:
            return
        out.append(g)
        _walk_groups(_kids_of(g), out, depth + 1)


def _as_matrix(m):
    """A group's placement as a QMatrix4x4 (or None for 'where it is')."""
    if m is None:
        return None
    if hasattr(m, 'map'):
        return m
    try:
        from PySide6.QtGui import QMatrix4x4
        vals = [float(x) for x in m]
        if len(vals) == 16:
            return QMatrix4x4(*vals).transposed()       # stored column by column
    except Exception:
        pass
    return None


def _placements(top):
    """(group, world matrix or None) for a group and every group inside it."""
    try:
        from core.group import iter_placements
        return [(g, _as_matrix(m)) for g, m in iter_placements(top)]
    except Exception:
        pass
    out = []

    def walk(g, base, depth):
        m = _as_matrix(getattr(g, 'xform', None))
        if base is not None:
            m = base if m is None else base * m
        out.append((g, m))
        if depth < 30:
            for c in _kids_of(g):
                walk(c, m, depth + 1)
    walk(top, None, 0)
    return out


def _wmap(m, p):
    if m is None:
        return p
    q = m.map(QVector3D(*p))
    return (q.x(), q.y(), q.z())


def _inverse(m):
    if m is None:
        return None
    try:
        inv = m.inverted()
        if isinstance(inv, tuple):
            inv, ok = inv
            if not ok:
                return None
        return inv
    except Exception:
        return None

def _faces_of(mesh):
    """[dict(pts, holes, attrs, obj)] for every face of a mesh (its own coordinates, metres)."""
    out = []
    for f in _items(getattr(mesh, 'faces', None)):
        pts = [q for q in (_pos(v) for v in _items(getattr(f, 'vertices', None))) if q is not None]
        if len(pts) < 3:
            continue
        hls = []
        for h in _items(getattr(f, 'holes', None)):
            hp = [q for q in (_pos(v) for v in _items(h)) if q is not None]
            if len(hp) >= 3:
                hls.append(hp)
        out.append({'pts': pts, 'holes': hls, 'attrs': dict(getattr(f, 'attrs', None) or {}), 'obj': f})
    return out


def mesh_of_face(scene, face):
    """(mesh, group or None, world matrix) the face belongs to: the loose geometry, or a group's mesh."""
    m0 = getattr(scene, 'mesh', None)
    try:
        if m0 is not None and face in m0.faces:
            return m0, None, None
    except Exception:
        pass
    for t in _items(getattr(scene, 'groups', None)):
        for g, m in _placements(t):
            mesh = getattr(g, 'mesh', None)
            try:
                if mesh is not None and face in mesh.faces:
                    return mesh, g, m
            except Exception:
                pass
    return None, None, None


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


# ---------------------------------------------------------------------------
# The face: where it is and which way the words go on it
# ---------------------------------------------------------------------------
def picked_face(scene):
    """The first face in the selection (not a group), or None."""
    for e in _items(getattr(scene, 'selection', None)):
        if getattr(e, 'mesh', None) is not None:
            continue
        vs = getattr(e, 'vertices', None)
        if vs is not None and not callable(vs) and len(_items(vs)) >= 3:
            return e
    return None


def _loop_pts(vs):
    return [q for q in (_pos(v) for v in _items(vs)) if q is not None]


def inset(poly, d):
    """The outline moved in by d (mm) all round, keeping its shape, or None if it can't be. Little
    sides that vanish as it moves in (tight bends, tiny edges) are dropped."""
    p = clean(poly, 1e-4)
    if not p:
        return None
    p = _ccw(p)
    lines = []
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        L = math.hypot(ex, ey)
        if L < 1e-9:
            continue
        nx, ny = -ey / L, ex / L                      # into a ccw outline
        lines.append(((a[0] + nx * d, a[1] + ny * d), (ex / L, ey / L)))

    def corners(ls):
        out = []
        for i in range(len(ls)):
            (p1, d1), (p2, d2) = ls[i - 1], ls[i]
            den = d1[0] * d2[1] - d1[1] * d2[0]
            if abs(den) < 1e-9:                        # straight on: no corner here
                out.append(p2)
                continue
            t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
            out.append((p1[0] + d1[0] * t, p1[1] + d1[1] * t))
        return out
    for _round in range(len(lines)):
        if len(lines) < 3:
            return None
        out = corners(lines)
        n = len(lines)
        gone = [i for i in range(n)                    # sides that turned back on themselves
                if (out[(i + 1) % n][0] - out[i][0]) * lines[i][1][0]
                + (out[(i + 1) % n][1] - out[i][1]) * lines[i][1][1] < -1e-6]
        if not gone:
            break
        if len(gone) == n:
            return None
        drop = set(gone[::2]) if len(gone) > 1 else set(gone)   # a few at a time, so neighbours settle
        lines = [ln for i, ln in enumerate(lines) if i not in drop]
    else:
        return None
    out = clean(out, 1e-4)
    if not out or area2(out) <= 0:
        return None
    for i in range(len(out)):                          # it mustn't cross itself
        for j in range(i + 2, len(out)):
            if i == 0 and j == len(out) - 1:
                continue
            if _segs_cross(out[i], out[(i + 1) % len(out)], out[j], out[(j + 1) % len(out)]):
                return None
    return out


class FaceInfo:
    """A picked face: its mesh, group and placement, its points (own and world), and the frame the
    words are laid out in - O on the face, 'along' and 'upt' across it, n out of it."""

    def __init__(self, scene, face, v):
        self.face = face
        self.mesh, self.group, self.m = mesh_of_face(scene, face)
        self.inv = _inverse(self.m)
        self.local = _loop_pts(getattr(face, 'vertices', None))
        self.local_holes = [h for h in (_loop_pts(h) for h in _items(getattr(face, 'holes', None))) if len(h) >= 3]
        if len(self.local) < 3:
            raise ValueError("that face has no corners")
        self.world = [_wmap(self.m, q) for q in self.local]
        self.world_holes = [[_wmap(self.m, q) for q in h] for h in self.local_holes]
        wound = _newell(self.world)                   # the way the face's own corners go round
        if v_len(wound) < 0.5:
            raise ValueError("that face is too small or not flat")
        n = wound
        # which way is out of the object: away from the middle of the object
        mid = self._object_middle()
        fc = tuple(sum(p[i] for p in self.world) / len(self.world) for i in range(3))
        if mid is not None and v_dot(n, v_sub(fc, mid)) < 0:
            n = v_mul(n, -1.0)
        if v.get('flip'):
            n = v_mul(n, -1.0)
        self.n = n
        self.same_way = v_dot(wound, n) > 0           # new faces are wound like the object's own
        if abs(n[2]) < 0.9:                           # a wall or a slope: the words stand upright
            upt = v_norm(v_sub(Z, v_mul(n, n[2])))
        else:                                         # a flat face: along its long way
            e = self._long_way(n)
            upt = v_cross(n, e)
            if n[2] < 0:                              # the underside: read from below
                upt = v_mul(upt, -1.0)
        along = v_cross(upt, n)
        # the middle of the face (before turning), on the face
        p0 = self.world[0]
        us = [v_dot(v_sub(p, p0), along) for p in self.world]
        ws = [v_dot(v_sub(p, p0), upt) for p in self.world]
        self.O = v_add(p0, v_add(v_mul(along, (min(us) + max(us)) / 2), v_mul(upt, (min(ws) + max(ws)) / 2)))
        a = math.radians(v.get('angle', 0.0) or 0.0)
        ca, sa = math.cos(a), math.sin(a)
        self.cs = (ca, sa)
        self.along = v_add(v_mul(along, ca), v_mul(upt, sa))
        self.upt = v_add(v_mul(along, -sa), v_mul(upt, ca))
        self.flat = abs(n[2]) >= 0.9

    def _long_way(self, n):
        """The way the face is longest (across a flat face), pointing roughly +x (or +y), so the
        words read left to right looking from the front."""
        e1 = v_norm(v_cross(n, (0.0, 1.0, 0.0) if abs(n[1]) < 0.9 else (1.0, 0.0, 0.0)))
        e2 = v_cross(n, e1)
        pts = self.world
        sw = sx = sy = 0.0
        mids = []
        for i in range(len(pts)):                     # the middle of each side, weighted by its length
            a, b = pts[i], pts[(i + 1) % len(pts)]
            w = v_len(v_sub(b, a))
            mp = v_mul(v_add(a, b), 0.5)
            mids.append((v_dot(mp, e1), v_dot(mp, e2), w))
            sw += w
        if sw <= 0:
            return e1
        mxx = sum(x * w for x, _y, w in mids) / sw
        myy = sum(y * w for _x, y, w in mids) / sw
        cxx = sum((x - mxx) ** 2 * w for x, _y, w in mids)
        cyy = sum((y - myy) ** 2 * w for _x, y, w in mids)
        cxy = sum((x - mxx) * (y - myy) * w for x, y, w in mids)
        ang = 0.5 * math.atan2(2 * cxy, cxx - cyy)
        e = v_add(v_mul(e1, math.cos(ang)), v_mul(e2, math.sin(ang)))
        if abs(e[0]) >= abs(e[1]):
            if e[0] < 0:
                e = v_mul(e, -1.0)
        elif e[1] < 0:
            e = v_mul(e, -1.0)
        return v_norm(e)

    def _object_middle(self):
        mesh = self.mesh
        pts = []
        for f in _items(getattr(mesh, 'faces', None)):
            for q in _loop_pts(getattr(f, 'vertices', None)):
                pts.append(q)
            if len(pts) > 20000:
                break
        if len(pts) < 4:
            return None
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        return _wmap(self.m, tuple((lo[i] + hi[i]) / 2 for i in range(3)))

    def to2d(self, p):
        """A world point as mm across (x) and up (y) the face, from its middle."""
        d = v_sub(p, self.O)
        return (v_dot(d, self.along) / SCALE, v_dot(d, self.upt) / SCALE)

    def to3d(self, x, y, z=0.0):
        """mm across, up and out from the face, as a world point (metres)."""
        return v_add(self.O, v_add(v_mul(self.along, x * SCALE),
                                   v_add(v_mul(self.upt, y * SCALE), v_mul(self.n, z * SCALE))))

    def border2d(self, width, gap):
        """The border round the face, following its shape (any shape), set in from its edge: (outline,
        the hole inside it), or None."""
        if width <= 0:
            return None
        outline, _h = self.outline2d()
        o = inset(outline, gap) if gap > 0 else _ccw(clean(outline, 1e-4) or outline)
        h = inset(outline, gap + width)
        if not o or not h:
            raise ValueError("the border is too wide (or set in too far) for the face")
        return (o, list(reversed(h)))

    def outline2d(self):
        return [self.to2d(p) for p in self.world], [[self.to2d(p) for p in h] for h in self.world_holes]

    def size2d(self):
        o, _h = self.outline2d()
        xs, ys = [p[0] for p in o], [p[1] for p in o]
        return min(xs), max(xs), min(ys), max(ys)


# ---------------------------------------------------------------------------
# The words, laid out flat (mm): x across, y up, the middle of the face at 0, 0
# ---------------------------------------------------------------------------
def _font(v):
    f = QFont(str(v.get('font') or "Arial"))
    f.setPixelSize(200)
    f.setBold(bool(v.get('bold')))
    f.setItalic(bool(v.get('italic')))
    return f


def _cap_height(f):
    try:
        from PySide6.QtGui import QFontMetricsF
        c = QFontMetricsF(f).capHeight()
        if c and c > 20:
            return float(c)
    except Exception:
        pass
    return 145.0


def rows_of(text):
    rows = [r.rstrip() for r in (text or "").replace("\r", "").split("\n")]
    while rows and not rows[0].strip():
        rows.pop(0)
    while rows and not rows[-1].strip():
        rows.pop()
    return rows


def _row_loops(row, f):
    path = QPainterPath()
    path.addText(0.0, 0.0, f, row)
    try:
        path = path.simplified()
    except Exception:
        pass
    loops = []
    for poly in path.toSubpathPolygons():
        pts = [(float(p.x()), -float(p.y())) for p in poly]
        if len(pts) > 1 and abs(pts[0][0] - pts[-1][0]) < 1e-6 and abs(pts[0][1] - pts[-1][1]) < 1e-6:
            pts.pop()
        q = clean(pts, 1e-3)
        if q and abs(area2(q)) > 1e-3:
            loops.append(q)
    return loops


def lay_out(v, letter_h):
    """[(row number, [(outline, [holes])])] in mm, and (width, height) of the whole block.
    letter_h is the height of the capitals."""
    f = _font(v)
    cap = _cap_height(f)
    s = letter_h / cap
    sx = s * max(1.0, v.get('width_pct', 100.0)) / 100.0
    pitch = letter_h * (1.0 + max(0.0, v.get('line_gap', 40.0)) / 100.0)
    rows = rows_of(v.get('text'))
    per = []
    for r in rows:
        lp = _row_loops(r, f) if r.strip() else []
        if lp:
            xs = [p[0] for l_ in lp for p in l_]
            per.append((lp, min(xs), max(xs)))
        else:
            per.append(([], 0.0, 0.0))
    if not any(lp for lp, _a, _b in per):
        return [], (0.0, 0.0)
    W = max((b - a) * sx for _lp, a, b in per)
    H = letter_h + (len(per) - 1) * pitch
    top = H / 2.0
    tol = max(0.05, 0.02 * letter_h)              # curves in 2% steps of the letter: smooth, few faces
    dx, dy = v.get('across', 0.0), v.get('up', 0.0)
    out = []
    for k, (lp, a, b) in enumerate(per):
        if not lp:
            continue
        w = (b - a) * sx
        al = v.get('align', 'centre')
        x0 = -W / 2.0 if al == 'left' else (W / 2.0 - w if al == 'right' else -w / 2.0)
        ybase = top - letter_h - k * pitch

        def P(p):
            return (dx + x0 + (p[0] - a) * sx, dy + ybase + p[1] * s)
        shapes = []
        for outer, holes in group_loops(lp):
            o = clean(thin([P(p) for p in outer], tol), 1e-4)
            if not o:
                continue
            hs = [h for h in (clean(thin([P(p) for p in h_], tol), 1e-4) for h_ in holes) if h]
            shapes.append((o, hs))
        out.append((k + 1, shapes))
    return out, (W, H)


def fit_height(v, face):
    """The letter height that makes the words fill the face (less the space round them)."""
    _rows, (W, H) = lay_out(dict(v, across=0.0, up=0.0), 100.0)
    if W <= 0 or H <= 0:
        return 100.0
    x0, x1, y0, y1 = face.size2d() if face is not None else (-500.0, 500.0, -250.0, 250.0)
    if face is not None and v.get('follow', 'straight') != 'straight':
        # round a curve: as tall as the face is across, through its middle; along most of the curve
        ys = edge_ys(face.outline2d()[0], (x0 + x1) / 2)
        if len(ys) >= 2:
            y0, y1 = min(ys), max(ys)
        mid, half = (x0 + x1) / 2, (x1 - x0) * 0.4
        x0, x1 = mid - half, mid + half
    m = max(0.0, v.get('margin', 0.0))
    if face is not None and v.get('border', 0.0) > 0:
        m += v.get('border', 0.0) + max(0.0, v.get('border_in', 0.0))
    k = min((x1 - x0 - 2 * m) / W, (y1 - y0 - 2 * m) / H)
    if k <= 0:
        kx = float(v.get('drawn_x', 1.0) or 1.0)
        raise ValueError("the face is only %.1f x %.1f mm, but the space round the words, the border and its gap "
                         "take up %.1f mm each side - make them smaller (Size page E, F, G)"
                         % ((x1 - x0) / kx, (y1 - y0) / kx, m / kx))
    return 100.0 * k


def edge_ys(poly, x):
    """Where an upright line at x crosses the outline (the y of each crossing)."""
    out = []
    for i in range(len(poly)):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % len(poly)]
        if (ax <= x < bx) or (bx <= x < ax):
            out.append(ay + (x - ax) * (by - ay) / (bx - ax))
    return out


def _circle(p1, p2, p3):
    """(centre, radius) of the circle through three points, or None if they're in a line."""
    ax, ay = p1
    bx, by = p2
    cx, cy = p3
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-9:
        return None
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    return (ux, uy), math.hypot(ax - ux, ay - uy)


def _finer(loop, step):
    """More points along long straight sides, so they bend smoothly round the curve."""
    out = []
    for i in range(len(loop)):
        a, b = loop[i], loop[(i + 1) % len(loop)]
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for k in range(n):
            out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    return out


def bend(rows, face, follow, v, lh):
    """The words bent round the bottom (or top) edge of the face, set in from it by the space round
    the words (and the border)."""
    outline = face.outline2d()[0]
    x0, x1, _y0, _y1 = face.size2d()
    pick = min if follow == 'bottom' else max
    pts = []
    for f in (0.2, 0.5, 0.8):
        x = x0 + (x1 - x0) * f
        ys = edge_ys(outline, x)
        if not ys:
            return rows
        pts.append((x, pick(ys)))
    c = _circle(*pts)
    least = max(0.0, v.get('margin', 0.0))
    if v.get('border', 0.0) > 0:
        least += v.get('border', 0.0) + max(0.0, v.get('border_in', 0.0))
    extra = v.get('up', 0.0) if follow == 'bottom' else -v.get('up', 0.0)
    ally = [p[1] for _k, sh in rows for o, _h in sh for p in o]
    if not ally:
        return rows
    ylo, yhi = min(ally), max(ally)
    H = yhi - ylo
    # in the middle of the band: how deep the face is, straight in from the edge at the middle
    across = sorted(edge_ys(outline, pts[1][0]))
    T = 0.0
    for i in range(0, len(across) - 1, 2):
        if across[i] - 1e-6 <= pts[1][1] <= across[i + 1] + 1e-6:
            T = across[i + 1] - across[i]
    gap = max(least, (T - H) / 2.0) + extra

    def depth_in(y):                       # how far in from the edge a point of the words is
        return gap + ((y - ylo) if follow == 'bottom' else (yhi - y))
    if c is None or c[1] > 1e6:            # a straight edge: just set the words in from it
        base = pts[1][1]

        def P(p):
            d = depth_in(p[1])
            return (p[0], base + d if follow == 'bottom' else base - d)
    else:
        (cx, cy), R = c
        below = cy < pts[1][1]             # the centre is below the edge (a hump, like a rainbow)
        inward_up = follow == 'bottom'
        away = (inward_up and below) or (not inward_up and not below)
        sgn = 1.0 if below else -1.0
        rm = R + (gap + H / 2) * (1.0 if away else -1.0)
        if rm <= 1e-6:
            raise ValueError("the curve is too tight for words this size")
        t0 = math.asin(max(-1.0, min(1.0, (0.0 - cx) / R)))     # the words are centred at x 0

        def P(p):
            r = R + depth_in(p[1]) * (1.0 if away else -1.0)
            t = t0 + p[0] / rm
            return (cx + r * math.sin(t), cy + sgn * r * math.cos(t))
        if not away and R - gap - H <= 0:
            raise ValueError("the curve is too tight for words this size")
    step = max(0.5, lh * 0.08)
    out = []
    for k, shapes in rows:
        new = []
        for o, hs in shapes:
            o2 = clean([P(p) for p in _finer(o, step)], 1e-4)
            hs2 = [h for h in (clean([P(p) for p in _finer(h, step)], 1e-4) for h in hs) if h]
            if o2:
                new.append((o2, hs2))
        out.append((k, new))
    return out


def _place_words(v, face, lh):
    follow = v.get('follow', 'straight')
    if face is not None and follow != 'straight':
        rows, size = lay_out(dict(v, up=0.0), lh)
        rows = bend(rows, face, follow, v, lh)
    else:
        v2 = v
        if face is not None:
            # in the middle of the face up and down, where the words are (on a curved rocker the
            # middle of the box round it isn't the middle of the face)
            outline = face.outline2d()[0]
            ys = sorted(edge_ys(outline, v.get('across', 0.0)))
            if len(ys) >= 2:
                best = max(range(0, len(ys) - 1, 2), key=lambda i: ys[i + 1] - ys[i])
                v2 = dict(v, up=v.get('up', 0.0) + (ys[best] + ys[best + 1]) / 2)
        rows, size = lay_out(v2, lh)
    return rows, size


def _room(v, face):
    """Where the words must stay: inside the border (or the face), less the space round them."""
    outline = face.outline2d()[0]
    keep = max(0.0, v.get('margin', 0.0))
    if v.get('border', 0.0) > 0:
        keep += v.get('border', 0.0) + max(0.0, v.get('border_in', 0.0))
    return inset(outline, keep * 0.98) if keep > 0 else _ccw(clean(outline, 1e-4) or outline)


def _all_in(rows, room):
    for _k, shapes in rows:
        for o, _hs in shapes:
            if not all(_inside_pt(p, room) for p in o) or _loops_cross(o, room):
                return False
    return True


def _stretch(v, face, lh, room):
    """Long words that are held back by their length: make them taller and narrower (down to 40%
    wide) until they fill the space. Returns (letter height, rows, size, settings used)."""
    w0 = max(1.0, v.get('width_pct', 100.0))
    best = None

    def tries(h):
        vv = dict(v, width_pct=w0 * lh / h)
        try:
            r, sz = _place_words(vv, face, h)
        except ValueError:
            return None
        return (h, r, sz, vv) if r and _all_in(r, room) else None
    first = tries(lh)
    if first is None:
        lh2 = lh
        for _i in range(80):                       # shrink first until it fits at all
            lh2 *= 0.94
            first = tries(lh2)
            if first:
                lh = lh2
                break
        if first is None:
            r, sz = _place_words(v, face, lh)
            return lh, r, sz, v
    best = first
    lo, hi = lh, lh * min(2.5, w0 / 40.0)
    for _i in range(14):
        mid = (lo + hi) / 2
        got = tries(mid) if mid > lo else None
        if got:
            best, lo = got, mid
        else:
            hi = mid
    return best


def the_words(v, face):
    """(rows, letter height used, (width, height)). A border round the face is row 0."""
    lh = v.get('letter_h', 0.0)
    fitting = lh <= 0
    if fitting:
        lh = fit_height(v, face)
    try:
        rows, size = _place_words(v, face, lh)
    except ValueError:
        if not fitting:
            raise
        rows, size = [], (0.0, 0.0)
    if fitting and face is not None:
        # make them smaller until they really fit the shape (a curved rocker isn't a rectangle)
        room = _room(v, face)
        if room and v.get('fill'):
            lh, rows, size, v = _stretch(v, face, lh, room)
        if not room:
            raise ValueError("the space round the words, the border and its gap leave no room on the face - "
                             "make them smaller (Size page E, F, G)")
        for _i in range(80 if room else 0):
            if rows and _all_in(rows, room):
                break
            lh *= 0.94
            try:
                rows, size = _place_words(v, face, lh)
            except ValueError:
                rows = []
    if rows and face is not None:
        b = face.border2d(v.get('border', 0.0), max(0.0, v.get('border_in', 0.0)))
        if b:
            rows = [(0, [(b[0], [b[1]])])] + rows
    return rows, lh, size


# ---------------------------------------------------------------------------
# Checking the words stay on the face (for cutting in)
# ---------------------------------------------------------------------------
def _segs_cross(p1, p2, p3, p4):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = o(p3, p4, p1), o(p3, p4, p2), o(p1, p2, p3), o(p1, p2, p4)
    return ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0))


def _loops_cross(a, b):
    for i in range(len(a)):
        p1, p2 = a[i], a[(i + 1) % len(a)]
        for j in range(len(b)):
            if _segs_cross(p1, p2, b[j], b[(j + 1) % len(b)]):
                return True
    return False


def words_fit(rows, face):
    """None if every letter is on the face, clear of its edges and holes; else what's wrong."""
    outline, holes = face.outline2d()
    inner = [sh[0][1][0] for k, sh in rows if k == 0]
    if inner:
        for k, shapes in rows:
            if k and any(not all(_inside_pt(p, inner[0]) for p in o) or _loops_cross(o, inner[0])
                         for o, _hs in shapes):
                return "the words go over the border"
    for _k, shapes in rows:
        for o, _hs in shapes:
            if not all(_inside_pt(p, outline) for p in o) or _loops_cross(o, outline):
                return "the words go over the edge of the face"
            for h in holes:
                if any(_inside_pt(p, h) for p in o) or any(_inside_pt(p, o) for p in h) or _loops_cross(o, h):
                    return "the words go over a hole in the face"
    return None


# ---------------------------------------------------------------------------
# Raised: a group of letters standing on the face
# ---------------------------------------------------------------------------
def raised_parts(rows, face, depth, first_row_names, sink=0.0):
    """{name: [solids]} in world metres - a piece for each row. sink: how far the letters go down
    into the face (so they're one with the object when joined to it)."""
    parts = {}
    for k, shapes in rows:
        sols = []
        for o, hs in shapes:
            so = prism(o, hs, -abs(sink), depth)
            if so:
                sols.append([([face.to3d(*p) for p in outer], [[face.to3d(*p) for p in h] for h in hls])
                             for outer, hls in so])
        if sols:
            nm = "Border" if k == 0 else "Row %d - %s" % (k, first_row_names.get(k, ""))
            parts[nm.strip(" -")] = sols
    return parts


# ---------------------------------------------------------------------------
# Cut in: the face gets a hole for each letter, and each hole a pocket behind it
# ---------------------------------------------------------------------------
def _ccw(loop):
    return loop if area2(loop) > 0 else list(reversed(loop))


def pocket_faces(rows, face, depth):
    """The new faces for the carved letters, in world metres: [(outer, [holes])], each wound the
    same way as the object's own faces. And the letter outlines on the face (its new holes)."""
    d = -abs(depth)
    new, face_holes = [], []

    def wound(outer, holes, want):
        """outer / holes turned so the face points the way 'want' (a world direction)."""
        nrm = _newell(outer)
        if v_dot(nrm, want) < 0:
            outer = list(reversed(outer))
            holes = [list(reversed(h)) for h in holes]
        if not face.same_way:
            outer = list(reversed(outer))
            holes = [list(reversed(h)) for h in holes]
        return outer, holes

    def walls(loop2d, into_letter):
        """Upright faces round a loop, from the face down to the bottom of the pocket, facing into
        the pocket."""
        lp = _ccw(loop2d)
        for i in range(len(lp)):
            a, b = lp[i], lp[(i + 1) % len(lp)]
            ex, ey = b[0] - a[0], b[1] - a[1]
            left = (-ey, ex)                               # into a ccw loop
            if not into_letter:
                left = (ey, -ex)                           # out of the loop (a counter's walls)
            want = v_norm(v_sub(face.to3d(left[0], left[1]), face.to3d(0.0, 0.0)))
            q = [face.to3d(a[0], a[1], 0.0), face.to3d(b[0], b[1], 0.0),
                 face.to3d(b[0], b[1], d), face.to3d(a[0], a[1], d)]
            new.append(wound(q, [], want))

    border = [sh for k, sh in rows if k == 0]
    inside = [o for k, sh in rows if k for o, _hs in sh] if border else []
    for k, shapes in rows:
        for o, hs in shapes:
            if border and k:
                continue                                   # carved into the border's middle, below
            face_holes.append([face.to3d(p[0], p[1], 0.0) for p in o])
            # the bottom of the pocket, facing out (its counters are holes in it)
            new.append(wound([face.to3d(p[0], p[1], d) for p in o],
                             [[face.to3d(p[0], p[1], d) for p in h] for h in hs], face.n))
            walls(o, True)
            for h in hs:
                walls(h, False)
                # the counter (the middle of an O, A... or inside the border) stays at the face
                lets = [[face.to3d(p[0], p[1], 0.0) for p in q] for q in inside] if k == 0 else []
                new.append(wound([face.to3d(p[0], p[1], 0.0) for p in h], lets, face.n))
    if border:                                             # now the words, carved into that middle
        for k, shapes in rows:
            if not k:
                continue
            for o, hs in shapes:
                new.append(wound([face.to3d(p[0], p[1], d) for p in o],
                                 [[face.to3d(p[0], p[1], d) for p in h] for h in hs], face.n))
                walls(o, True)
                for h in hs:
                    walls(h, False)
                    new.append(wound([face.to3d(p[0], p[1], 0.0) for p in h], [], face.n))
    return new, face_holes


# --- settings and presets ---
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
    except Exception as e:
        print("%s: could not keep your settings: %s" % (PLUGIN_NAME, e))


def remember_last(values):
    keep = {k: val for k, val in values.items()
            if not k.startswith('_') and isinstance(val, (bool, int, float, str, type(None)))}
    _ui_settings_save(last=keep)


def last_used():
    d = _ui_settings().get('last')
    return d if isinstance(d, dict) else {}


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
    safe = "".join(ch for ch in name if ch not in '\\/:*?"<>|').strip() or "My sign"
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


EDDY_TIPS = {
    "@ed_text": "Type or paste (Ctrl+V) the words. Each line is a row on the face.",
    "@cb_font": "Any font on your computer.",
    "style": "Raised: the letters stand out from the face, as a group of their own. Cut in: the letters are "
             "carved into the face - the object itself is changed (Ctrl+Z puts it back).",
    "line up": "How the rows line up with each other.",
    "turn it round (the letters came out the wrong side)": "Tick this if the letters came out on the inside of "
                                                            "the object instead of the outside.",
    "put text on selected face": "Puts the words on the face you've selected.",
    "info": "Shows how to use this window.",
    "open at the last page used": "Opens on the page you were last on.",
}

# (tab, key, label, low, high, decimals, suffix, tip)
FIELDS = [
    ("Size", 'letter_h', "A   Letter height (0 = fit the face)", 0.0, 50000.0, 1, " mm",
     "How tall the capital letters are. 0 makes the words as big as will fit on the face."),
    ("Size", 'width_pct', "B   Width (stretch or squash)", 10.0, 500.0, 0, " %",
     "100% is the font as it is. Lower squashes the letters narrower, higher stretches them wider."),
    ("Size", 'line_gap', "C   Gap between rows", 0.0, 500.0, 0, " %",
     "The gap between one row and the next, as a part of the letter height."),
    ("Size", 'depth', "D   Stands out / cut in", 0.1, 1000.0, 1, " mm",
     "Raised: how far the letters stand out. Cut in: how deep they're carved."),
    ("Size", 'margin', "E   Space round the words (fitting)", 0.0, 10000.0, 0, " mm",
     "When the letter height is 0: the space left between the words and the edges of the face (or the border)."),
    ("Size", 'border', "F   Border width (0 = none)", 0.0, 10000.0, 0, " mm",
     "A border round the edge of the face, raised or cut in like the words. The words fill the space inside it."),
    ("Size", 'border_in', "G   Border in from the edge", 0.0, 10000.0, 0, " mm",
     "How far in from the edge of the face the border is set. It follows the face's shape, whatever it is."),
    ("Place", 'across', "Move across", -50000.0, 50000.0, 0, " mm",
     "Moves the words along the face (+ is to the right, as you look at it)."),
    ("Place", 'up', "Move up", -50000.0, 50000.0, 0, " mm", "Moves the words up the face (- is down)."),
    ("Place", 'angle', "Turn", -360.0, 360.0, 0, " °", "Turns the words round on the face (anticlockwise)."),
]


class TextPreview(QWidget):
    """The face (if one is selected) and the words on it, as you'd look at it."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(300, 220)
        self.rows, self.outline, self.holes, self.style, self.msg = [], None, [], 'raised', ""

    def set_data(self, rows, outline, holes, style, msg):
        self.rows, self.outline, self.holes, self.style, self.msg = rows, outline, holes or [], style, msg
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor(246, 246, 242))
        pts = [q for _k, sh in self.rows for o, _h in sh for q in o]
        if self.outline:
            pts += list(self.outline)
        if not pts:
            p.setPen(QColor(120, 120, 120))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.msg or "Type some words")
            return
        x0, x1 = min(q[0] for q in pts), max(q[0] for q in pts)
        y0, y1 = min(q[1] for q in pts), max(q[1] for q in pts)
        W, H = max(1e-6, x1 - x0), max(1e-6, y1 - y0)
        pad = 14.0
        k = min((self.width() - 2 * pad) / W, (self.height() - 2 * pad - 16) / H)
        ox = (self.width() - W * k) / 2 - x0 * k
        oy = (self.height() - 16 + H * k) / 2 + y0 * k

        def path_of(loop, path=None):
            path = path or QPainterPath()
            path.moveTo(QPointF(ox + loop[0][0] * k, oy - loop[0][1] * k))
            for q in loop[1:]:
                path.lineTo(QPointF(ox + q[0] * k, oy - q[1] * k))
            path.closeSubpath()
            return path
        if self.outline:
            fp = path_of(self.outline)
            for h in self.holes:
                path_of(h, fp)
            fp.setFillRule(Qt.FillRule.OddEvenFill)
            p.setPen(QPen(QColor(90, 90, 90), 1.2))
            p.setBrush(QColor(214, 200, 176))
            p.drawPath(fp)
        lp = QPainterPath()
        lp.setFillRule(Qt.FillRule.OddEvenFill)
        for _k, sh in self.rows:
            for o, hs in sh:
                path_of(o, lp)
                for h in hs:
                    path_of(h, lp)
        if self.style == 'cut':
            p.setPen(QPen(QColor(70, 50, 30), 1.0))
            p.setBrush(QColor(120, 96, 66))
        else:
            p.setPen(QPen(QColor(20, 20, 20), 1.0))
            p.setBrush(QColor(60, 60, 70))
        p.drawPath(lp)
        p.setPen(QColor(90, 90, 90) if not self.msg.startswith("!") else QColor(190, 30, 30))
        p.drawText(QRectF(4, self.height() - 18, self.width() - 8, 16), Qt.AlignmentFlag.AlignCenter,
                   self.msg.lstrip("!"))


class TextKey(QWidget):
    """What the letters A-D on the Size page mean."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(300, 220)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor(246, 246, 242))
        f = QFont("Arial")
        f.setPixelSize(44)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor(60, 60, 70))
        p.drawText(QPointF(60, 70), "ABC")
        p.drawText(QPointF(60, 140), "DEF")
        dim = QPen(QColor(200, 40, 40), 1.4)
        p.setPen(dim)
        p.drawLine(QPointF(40, 38), QPointF(40, 70))          # A: letter height
        p.drawLine(QPointF(60, 150), QPointF(160, 150))        # B: width
        p.drawLine(QPointF(185, 70), QPointF(185, 108))        # C: gap
        lab = QFont("Arial")
        lab.setPixelSize(13)
        lab.setBold(True)
        p.setFont(lab)
        p.drawText(QPointF(24, 58), "A")
        p.drawText(QPointF(104, 168), "B")
        p.drawText(QPointF(192, 94), "C")
        # D: a side view - raised and cut in
        p.setPen(QPen(QColor(90, 90, 90), 1.0))
        p.setBrush(QColor(214, 200, 176))
        p.drawRect(QRectF(230, 40, 26, 120))
        p.setBrush(QColor(60, 60, 70))
        p.drawRect(QRectF(256, 70, 10, 30))
        p.setBrush(QColor(246, 246, 242))
        p.drawRect(QRectF(248, 115, 8, 30))
        p.setPen(dim)
        p.drawText(QPointF(270, 90), "D")
        p.drawText(QPointF(238, 136), "D")
        sm = QFont("Arial")
        sm.setPixelSize(11)
        p.setFont(sm)
        p.setPen(QColor(90, 90, 90))
        p.drawText(QPointF(212, 180), "raised / cut in")
        p.drawText(QRectF(8, 186, self.width() - 16, 30), Qt.AlignmentFlag.AlignLeft,
                   "A letter height, B width, C gap between rows, D how far out / how deep. F border, G in from the edge")


class TextDialog(QDialog):
    def __init__(self, viewport, tool, cur):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self._face_key = None
        self._face = None
        lay = QVBoxLayout(self)
        self.info_box = QLabel(
            "1  Select a face on any object - a wall, the top of a block, a roof.\n"
            "2  Type the words: each line is a row.\n"
            "3  Pick Raised or Cut in, the font and the size (letter height 0 fits the words to the face).\n"
            "4  Click Put text on selected face.\n"
            "Raised letters are joined into the object (one piece to print), or - with Join unticked - a group of "
            "their own, a piece for each row. Cut-in letters are carved into the "
            "object itself - Ctrl+Z puts it back. If the letters come out on the wrong side, tick Turn it round. "
            "Sizes are in mm. If the model is built bigger than it prints (e.g. 1000 times in SketchUp), set Model drawn "
            "on the Size page and type the sizes as you want them printed.")
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)
        self.lbl_report = QLabel()
        self.lbl_report.setWordWrap(True)
        lay.addWidget(self.lbl_report)
        top = QFormLayout()
        self.cb_style = QComboBox()
        for k, t in STYLES:
            self.cb_style.addItem(t, k)
        top.addRow("Style", self.cb_style)
        self.ck_join = QCheckBox("Join raised letters to the object (prints as one piece)")
        self.ck_join.setToolTip("Ticked: the raised letters go into the object itself, sunk a touch into the face, so "
                                "Scale Studio and the slicer see one piece. Unticked: the letters are a group of "
                                "their own (to colour or print separately).")
        top.addRow(self.ck_join)
        lay.addLayout(top)

        self.preview = TextPreview()
        self.preview.setToolTip("The selected face and the words on it, as you look at it. It changes as you "
                                "change the settings.")
        self.views = QTabWidget()
        self.views.addTab(self.preview, "Preview")
        self.views.addTab(TextKey(), "Key (A, B, C...)")
        row = QHBoxLayout()
        lay.addLayout(row)
        row.addWidget(self.views, 1)
        self.tabs = QTabWidget()
        pages = {}
        for title in ("Words", "Size", "Place"):
            pg = QWidget()
            pages[title] = _form(pg)
            self.tabs.addTab(pg, title)
        for tw_ in (self.views, self.tabs):
            tw_.setUsesScrollButtons(False)
            tw_.setElideMode(Qt.TextElideMode.ElideNone)
            tw_.tabBar().setExpanding(False)
        row.addWidget(self.tabs, 1)
        pages["Words"].addRow(QLabel("The words (a new line for each row):"))
        self.ed_text = QPlainTextEdit()
        self.ed_text.setFixedHeight(90)
        pages["Words"].addRow(self.ed_text)
        self.cb_font = QFontComboBox()
        pages["Words"].addRow("Font", self.cb_font)
        self.ck_bold = QCheckBox("Bold")
        self.ck_italic = QCheckBox("Italic")
        brow = QHBoxLayout()
        brow.addWidget(self.ck_bold)
        brow.addWidget(self.ck_italic)
        brow.addStretch(1)
        pages["Words"].addRow(brow)
        self.cb_align = QComboBox()
        for k, t in ALIGNS:
            self.cb_align.addItem(t, k)
        pages["Words"].addRow("Line up", self.cb_align)
        self.cb_follow = QComboBox()
        for k, t in FOLLOWS:
            self.cb_follow.addItem(t, k)
        self.cb_follow.setToolTip("Straight across, or bent round to follow the bottom (or top) edge of the face - "
                                  "like round the curve of a rocker or an arch.")
        pages["Words"].addRow("Follow", self.cb_follow)
        self.w = {}
        for tab, key, label, lo, hi, dec, suf, tip in FIELDS:
            sp = QDoubleSpinBox()
            sp.setDecimals(dec)
            sp.setRange(lo, hi)
            sp.setSuffix(suf)
            sp.setKeyboardTracking(False)
            sp.setToolTip(tip)
            lab = QLabel(label)
            lab.setToolTip(tip)
            pages[tab].addRow(lab, sp)
            self.w[key] = sp
        self.cb_drawn = QComboBox()
        for k, t in DRAWN:
            self.cb_drawn.addItem(t, k)
        self.cb_drawn.setToolTip("If the model is drawn bigger than it will be printed (built big in SketchUp and "
                                 "scaled down on export), pick how much bigger. Then type every size as you want "
                                 "it printed - 1.2 mm stands out 1.2 mm once it's scaled down.")
        pages["Size"].insertRow(0, "Model drawn", self.cb_drawn)
        self.ck_fill = QCheckBox("Stretch to fill (letter height 0)")
        self.ck_fill.setToolTip("When the letter height is 0 and the words are long, they're made taller and "
                                "narrower (down to 40% wide) to fill the space, instead of leaving room above "
                                "and below.")
        pages["Size"].addRow(self.ck_fill)
        b_mid = QPushButton("Back to the middle")
        b_mid.setToolTip("Puts the words back in the middle of the face, not turned.")
        b_mid.clicked.connect(self.to_middle)
        pages["Place"].addRow(b_mid)
        self.ck_flip = QCheckBox("Turn it round (the letters came out the wrong side)")
        pages["Place"].addRow(self.ck_flip)

        prow = QHBoxLayout()
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        _narrow(self.cb_preset, 14)
        prow.addWidget(self.cb_preset, 1)
        b_up = QPushButton("▲")
        b_dn = QPushButton("▼")
        for b_ in (b_up, b_dn):
            b_.setFixedWidth(28)
            prow.addWidget(b_)
        b_up.clicked.connect(lambda: self.move_preset(-1))
        b_dn.clicked.connect(lambda: self.move_preset(1))
        b_save = QPushButton("Save")
        self.btn_preset_save = b_save
        b_saveas = QPushButton("Save as...")
        b_del = QPushButton("Delete")
        b_dir = QPushButton("Folder")
        for b_ in (b_save, b_saveas, b_del, b_dir):
            prow.addWidget(b_)
        lay.addLayout(prow)
        brow = QHBoxLayout()
        b_go = QPushButton("Put text on selected face")
        b_go.setDefault(True)
        b_close = QPushButton("Close")
        self.cb_lasttab = QCheckBox("Open at the last page used")
        brow.addWidget(b_go)
        brow.addStretch(1)
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.toggled.connect(self.toggle_info)
        brow.addWidget(self.b_info)
        brow.addWidget(self.cb_lasttab)
        brow.addWidget(b_close)
        lay.addLayout(brow)
        b_saveas.clicked.connect(self.save_as)
        b_del.clicked.connect(self.delete_preset)
        b_dir.clicked.connect(self.open_folder)
        b_save.clicked.connect(self.save_preset)
        b_go.clicked.connect(lambda: self.tool.build(self))
        b_close.clicked.connect(self.close)
        self.set_values(cur)
        self.fill_presets()
        for sp in self.w.values():
            sp.valueChanged.connect(self.redraw)
        for cb in (self.cb_style, self.cb_align, self.cb_font, self.cb_follow, self.cb_drawn):
            cb.currentIndexChanged.connect(self.redraw)
        for ck in (self.ck_bold, self.ck_italic, self.ck_flip, self.ck_fill, self.ck_join):
            ck.toggled.connect(self.redraw)
        self._text_timer = QTimer(self)
        self._text_timer.setSingleShot(True)
        self._text_timer.timeout.connect(self.redraw)
        self.ed_text.textChanged.connect(lambda: self._text_timer.start(400))
        try:
            self.cb_preset.activated.connect(self.preset_picked)
        except Exception:
            self.cb_preset.currentIndexChanged.connect(self.preset_picked)
        # keep an eye on what's selected, so the preview shows the face
        self._sel_timer = QTimer(self)
        self._sel_timer.timeout.connect(self.watch_selection)
        self._sel_timer.start(700)
        st = _ui_settings()
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        if self.cb_lasttab.isChecked():
            try:
                i_ = int(st.get('tab', -1))
                if i_ >= 0:
                    self.tabs.setCurrentIndex(i_)
            except Exception:
                pass
        self.tabs.currentChanged.connect(lambda i: _ui_settings_save(tab=int(i)))
        self.cb_lasttab.toggled.connect(lambda on: _ui_settings_save(remember_tab=bool(on)))
        self.watch_selection()
        self.redraw()

    def toggle_info(self, on):
        self.info_box.setVisible(bool(on))
        try:
            self.adjustSize()
        except Exception:
            pass

    def to_middle(self):
        for k in ('across', 'up', 'angle'):
            self.w[k].setValue(0.0)

    def scene(self):
        return getattr(self.viewport, 'scene', None)

    def watch_selection(self):
        try:
            sc = self.scene()
            f = picked_face(sc) if sc is not None else None
        except Exception:
            f = None
        key = id(f) if f is not None else None
        if key != self._face_key:
            self._face_key = key
            self._face = f
            self.redraw()

    def face_info(self, v=None):
        if self._face is None:
            return None
        try:
            return FaceInfo(self.scene(), self._face, v or self.values())
        except Exception:
            return None

    def redraw(self, *_):
        try:
            v0 = self.values()
            v = big(v0)
            k_ = v0.get('drawn_x', 1.0) or 1.0
            fi = self.face_info(v)
            outline, holes = fi.outline2d() if fi is not None else (None, [])
            msg = "" if fi is not None else "No face selected - select one to see it here"
            try:
                rows, lh, (W, H) = the_words(v, fi)
                if rows:
                    msg = (msg + " | " if msg else "") + "Letters %.1f mm tall, %.0f x %.0f mm%s" % (
                        lh / k_, W / k_, H / k_, " printed" if k_ != 1.0 else "")
                    if fi is not None and v['style'] == 'cut':
                        bad = words_fit(rows, fi)
                        if bad:
                            msg = "!Too big to cut in: " + bad
            except ValueError as e:
                rows, msg = [], "!" + str(e)
            self.preview.set_data(rows, outline, holes, v['style'], msg)
        except Exception as e:
            self.preview.set_data([], None, [], 'raised', "!" + str(e))

    def _own_file(self, name):
        if not name or name in dict(PRESETS):
            return None
        fn = os.path.join(PRESETS_DIR, name + ".json")
        return fn if os.path.exists(fn) else None

    def save_preset(self, *_):
        name = self.cb_preset.currentData()
        if self._own_file(name):
            save_preset(name, self.values())
            self._presets = dict(load_presets())
            self.btn_preset_save.setText("Saved")
            QTimer.singleShot(1500, lambda: self.btn_preset_save.setText("Save"))
        else:
            self.save_as()

    def delete_preset(self, *_):
        name = self.cb_preset.currentData()
        fn = self._own_file(name)
        if not fn:
            QMessageBox.information(self, PLUGIN_NAME, "Pick one of your own presets to delete "
                                    "(built-in presets can't be deleted).")
            return
        if QMessageBox.question(self, PLUGIN_NAME, "Delete preset '%s'?" % name) != QMessageBox.Yes:
            return
        try:
            os.remove(fn)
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

    def preset_order(self):
        names = []
        for name, _vals in load_presets():
            if name not in names:
                names.append(name)
        order = [n for n in (_ui_settings().get('order') or []) if n in names]
        return order + [n for n in names if n not in order]

    def move_preset(self, step):
        name = self.cb_preset.currentData()
        if not name:
            QMessageBox.information(self, PLUGIN_NAME, "Pick a preset first, then move it up or down.")
            return
        order = self.preset_order()
        i = order.index(name)
        j = max(0, min(len(order) - 1, i + step))
        if i == j:
            return
        order[i], order[j] = order[j], order[i]
        _ui_settings_save(order=order)
        self.fill_presets()
        for k in range(self.cb_preset.count()):
            if self.cb_preset.itemData(k) == name:
                self.cb_preset.blockSignals(True)
                self.cb_preset.setCurrentIndex(k)
                self.cb_preset.blockSignals(False)

    def fill_presets(self):
        self.cb_preset.clear()
        self.cb_preset.addItem("(pick a preset)", None)
        for name in self.preset_order():
            self.cb_preset.addItem(name, name)
        self._presets = dict(load_presets())

    def preset_picked(self, *_):
        name = self.cb_preset.currentData()
        if not name:
            return
        vals = dict(self.values())
        vals.update(self._presets.get(name, {}))
        self.set_values(vals)
        self.redraw()

    def save_as(self, *_):
        from PySide6.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(self, PLUGIN_NAME, "Name for this preset:")
        if not ok or not str(name).strip():
            return
        safe = save_preset(str(name), self.values())
        self.fill_presets()
        for i in range(self.cb_preset.count()):
            if self.cb_preset.itemData(i) == safe:
                self.cb_preset.setCurrentIndex(i)

    def set_values(self, cur):
        for wdg in [self.ed_text, self.cb_style, self.cb_align, self.cb_follow, self.cb_drawn, self.cb_font, self.ck_bold, self.ck_italic,
                    self.ck_flip, self.ck_fill, self.ck_join] + list(self.w.values()):
            wdg.blockSignals(True)
        try:
            self.ed_text.setPlainText(str(cur.get('text', "")))
            for cb, key in ((self.cb_style, 'style'), (self.cb_align, 'align'), (self.cb_follow, 'follow')):
                for i in range(cb.count()):
                    if cb.itemData(i) == cur.get(key):
                        cb.setCurrentIndex(i)
            for i in range(self.cb_drawn.count()):
                if abs(float(self.cb_drawn.itemData(i)) - float(cur.get('drawn_x', 1.0) or 1.0)) < 1e-6:
                    self.cb_drawn.setCurrentIndex(i)
            for cb, key in ():
                for i in range(cb.count()):
                    if cb.itemData(i) == cur.get(key):
                        cb.setCurrentIndex(i)
            try:
                self.cb_font.setCurrentFont(QFont(str(cur.get('font') or "Arial")))
            except Exception:
                pass
            self.ck_bold.setChecked(bool(cur.get('bold', True)))
            self.ck_italic.setChecked(bool(cur.get('italic', False)))
            self.ck_flip.setChecked(bool(cur.get('flip', False)))
            self.ck_fill.setChecked(bool(cur.get('fill', True)))
            self.ck_join.setChecked(bool(cur.get('join', True)))
            for k, sp in self.w.items():
                if k in cur:
                    sp.setValue(float(cur[k]))
        finally:
            for wdg in [self.ed_text, self.cb_style, self.cb_align, self.cb_follow, self.cb_drawn, self.cb_font, self.ck_bold, self.ck_italic,
                        self.ck_flip, self.ck_fill, self.ck_join] + list(self.w.values()):
                wdg.blockSignals(False)

    def values(self):
        v = dict(DEFAULTS)
        v.update({k: float(sp.value()) for k, sp in self.w.items()})
        v.update(text=self.ed_text.toPlainText(), style=self.cb_style.currentData(),
                 align=self.cb_align.currentData(), follow=self.cb_follow.currentData(),
                 drawn_x=float(self.cb_drawn.currentData() or 1.0), font=self.cb_font.currentFont().family(),
                 bold=self.ck_bold.isChecked(), italic=self.ck_italic.isChecked(), flip=self.ck_flip.isChecked(), fill=self.ck_fill.isChecked(),
                 join=self.ck_join.isChecked())
        return v


# ---------------------------------------------------------------------------
# Putting it in the model
# ---------------------------------------------------------------------------
def _new_mesh(face_list, keep=None):
    """A new mesh from [(points, holes, attrs)] (metres, the mesh's own). Returns (mesh, failed)."""
    from core.mesh import Mesh
    mesh = Mesh()
    tol = 1e-4 * 0.001
    verts = {}
    bad = [0]

    def vx(q):
        k = (round(q[0] / tol), round(q[1] / tol), round(q[2] / tol))
        if k not in verts:
            verts[k] = VertexWrapper(*q)
        return verts[k]
    for pts, hls, attrs in face_list:
        try:
            outer = [vx(q) for q in pts]
            hs = [[vx(q) for q in h] for h in hls if len(h) >= 3]
            if hs:
                try:
                    f_ = mesh.add_face(outer, hs)
                except TypeError:
                    f_ = mesh.add_face(outer)
                    for h in hs:
                        mesh.add_hole(f_, h)
            else:
                f_ = mesh.add_face(outer)
            if attrs and f_ is not None:
                try:
                    f_.attrs = dict(attrs)
                except Exception:
                    pass
        except Exception as e:
            bad[0] += 1
            print("%s: a face couldn't be made: %s" % (PLUGIN_NAME, e))
    return mesh, bad[0]


def carve_command(group, old_mesh, new_mesh, loose=None):
    """One undo step. A group gets its new mesh; loose geometry (loose = (mesh, edit)) is changed
    where it is, and put back from a snapshot."""
    try:
        from core.history import Command
    except Exception:
        Command = object

    class CarveCommand(Command):
        def __init__(self):
            self.before = self.after = None

        def _tidy(self, scene):
            try:
                scene.selection.clear()
            except Exception:
                pass
            try:
                scene.version += 1
            except Exception:
                pass

        def do(self, scene):
            if loose is not None:
                m, edit = loose
                if self.before is None:
                    self.before = m.capture_state()
                    edit(scene)
                    self.after = m.capture_state()
                else:
                    m.restore_state(self.after)
            else:
                group.mesh = new_mesh
            self._tidy(scene)

        def undo(self, scene):
            if loose is not None:
                loose[0].restore_state(self.before)
            else:
                group.mesh = old_mesh
            self._tidy(scene)

    return CarveCommand()


class TextOnObjectTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+T"
    description = "Rows of words on any face of any object - raised, or cut into it."
    _dialog = None

    def on_activate(self, viewport):
        dlg = TextOnObjectTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        dlg = TextDialog(viewport, self, dict(DEFAULTS, **last_used()))
        TextOnObjectTool._dialog = dlg

        def closed(*_):
            try:
                remember_last(dlg.values())
                dlg._sel_timer.stop()
            except Exception:
                pass
            TextOnObjectTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        eddy_remaster(dlg, 'Text on Object', 'Raised or cut-in lettering', 'text', VERSION)
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    def _report(self, dlg, msg, bad=False):
        dlg.lbl_report.setStyleSheet("color: #b71c1c;" if bad else "color: #2e7d32;")
        dlg.lbl_report.setText(msg)

    def build(self, dlg):
        v = dlg.values()
        remember_last(v)
        k_ = v.get('drawn_x', 1.0) or 1.0
        v = big(v)
        scene = dlg.scene()
        face = picked_face(scene) if scene is not None else None
        if face is None:
            QMessageBox.information(dlg, PLUGIN_NAME, "Select a face first - the face the words go on.")
            return
        try:
            fi = FaceInfo(scene, face, v)
            rows, lh, (W, H) = the_words(v, fi)
        except ValueError as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't do it: %s." % e)
            return
        if not rows:
            QMessageBox.information(dlg, PLUGIN_NAME, "Type some words first.")
            return
        if fi.mesh is None:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't find the object that face belongs to.")
            return
        lh, W, H = lh / k_, W / k_, H / k_          # reported at the printed size
        if v['style'] == 'cut':
            self.cut_in(dlg, scene, fi, rows, v, lh, W, H, k_)
        else:
            self.raise_up(dlg, scene, fi, rows, v, lh, W, H, k_)

    # -- raised --------------------------------------------------------------
    def raise_up(self, dlg, scene, fi, rows, v, lh, W, H, k_=1.0):
        names = {k: r.strip()[:30] for k, r in enumerate(rows_of(v['text']), 1)}
        first = " ".join(r.strip() for r in rows_of(v['text']))[:40]
        if v.get('join', True):
            sink = min(0.2 * k_, v['depth'] * 0.5)          # 0.2 mm (printed) into the face
            parts = raised_parts(rows, fi, v['depth'], names, sink)
            nf = self.join_on(dlg, fi, parts)
        else:
            parts = raised_parts(rows, fi, v['depth'], names)
            nf = self.add_group(dlg.viewport, "Text - %s" % first, parts)
        if nf is None:
            return
        msg = "Raised %d row%s, letters %.1f mm tall (%.0f x %.0f mm), standing out %.1f mm. %d faces." % (
            len(parts), "" if len(parts) == 1 else "s", lh, W, H, v['depth'] / k_, nf)
        bad = words_fit(rows, fi)
        if bad:
            msg += " Note: %s." % bad
        self._report(dlg, msg, bool(bad))

    def join_on(self, dlg, fi, parts):
        """The raised letters put into the object's own geometry: one piece to print."""
        loc = (lambda p: _wmap(fi.inv, p)) if fi.inv is not None else (lambda p: p)
        new = []
        for sols in parts.values():
            for so in sols:
                for outer, holes in so:
                    o = [loc(p) for p in outer]
                    hs = [[loc(p) for p in h] for h in holes]
                    if not fi.same_way:
                        o = list(reversed(o))
                        hs = [list(reversed(h)) for h in hs]
                    new.append((o, hs))
        attrs = dict(getattr(fi.face, 'attrs', None) or {})
        if fi.group is not None:
            faces = [(fd['pts'], fd['holes'], fd['attrs']) for fd in _faces_of(fi.mesh)]
            faces += [(o, hs, attrs) for o, hs in new]
            mesh, nbad = _new_mesh(faces)
            if nbad:
                QMessageBox.warning(dlg, PLUGIN_NAME, "%d face%s couldn't be made, so the object was left as it "
                                    "was. Try a plainer font, or untick Join to the object." % (nbad, "s" if nbad > 1 else ""))
                return None
            cmd = carve_command(fi.group, fi.mesh, mesh)
        else:
            m = fi.mesh
            if not (hasattr(m, 'capture_state') and hasattr(m, 'restore_state')):
                QMessageBox.warning(dlg, PLUGIN_NAME, "Can't join letters to loose faces here - make the object a "
                                    "group first, or untick Join to the object.")
                return None

            def edit(sc):
                tol = 1e-4 * 0.001
                verts = {}

                def vx(q):
                    k = (round(q[0] / tol), round(q[1] / tol), round(q[2] / tol))
                    if k not in verts:
                        verts[k] = VertexWrapper(*q)
                    return verts[k]
                for o, hs in new:
                    if hs:
                        try:
                            m.add_face([vx(p) for p in o], [[vx(p) for p in h] for h in hs])
                        except TypeError:
                            f_ = m.add_face([vx(p) for p in o])
                            for h in hs:
                                m.add_hole(f_, [vx(p) for p in h])
                    else:
                        m.add_face([vx(p) for p in o])
            cmd = carve_command(None, None, None, loose=(m, edit))
        try:
            dlg.viewport.history.execute(cmd)
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Could not add the letters:\n%s" % e)
            return None
        try:
            dlg.viewport.notify_scene_changed()
        except Exception:
            pass
        dlg._face_key = None
        dlg.watch_selection()
        return len(new)

    def add_group(self, viewport, name, parts):
        stats = {'faces': 0, 'err': None}
        tol = 1e-4 * 0.001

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
                for outer, holes in so:
                    try:
                        if holes:
                            hs = [[vx(p) for p in h] for h in holes]
                            try:
                                mesh.add_face([vx(p) for p in outer], hs)
                            except TypeError:
                                f_ = mesh.add_face([vx(p) for p in outer])
                                for h in hs:
                                    mesh.add_hole(f_, h)
                        else:
                            mesh.add_face([vx(p) for p in outer])
                        stats['faces'] += 1
                    except Exception as e:
                        stats['err'] = e
            return mesh

        def make_group(Group, mesh, nm):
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

        def mutate(scene):
            from core.group import Group
            kids = [make_group(Group, mesh_of(sol), nm) for nm, sol in parts.items() if sol]
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be made (%s)." % stats['err'])
            top = None
            if len(kids) > 1:
                try:
                    top = Group(name=name)
                    if hasattr(top, 'adopt'):
                        top.adopt(kids)
                    else:
                        top.children = kids
                    top.component = False
                except Exception:
                    top = None
            elif kids:
                try:
                    kids[0].name = name
                except Exception:
                    pass
            for g in ([top] if top is not None else kids):
                _ed3d_organise(scene, g)
                scene.groups.append(g)
        try:
            viewport.history.execute(SnapshotImport(mutate))
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add it:\n%s" % e)
            return None
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        return stats['faces']

    # -- cut in --------------------------------------------------------------
    def cut_in(self, dlg, scene, fi, rows, v, lh, W, H, k_=1.0):
        bad = words_fit(rows, fi)
        if bad:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Can't cut them in: %s.\nMake the letters smaller or move "
                                "them (the preview shows where they go)." % bad)
            return
        new_w, holes_w = pocket_faces(rows, fi, v['depth'])
        loc = lambda p: _wmap(fi.inv, p) if fi.inv is not None else p   # noqa: E731
        # the face's new holes go round the opposite way to its outline
        face_dir = _newell(fi.local)
        holes_l = []
        for h in holes_w:
            hl = [loc(p) for p in h]
            if v_dot(_newell(hl), face_dir) > 0:
                hl = list(reversed(hl))
            holes_l.append(hl)
        new_l = [([loc(p) for p in o], [[loc(p) for p in h] for h in hs]) for o, hs in new_w]
        attrs = dict(getattr(fi.face, 'attrs', None) or {})
        if fi.group is not None:
            faces = []
            for fd in _faces_of(fi.mesh):
                if fd['obj'] is fi.face:
                    faces.append((fd['pts'], fd['holes'] + holes_l, fd['attrs']))
                else:
                    faces.append((fd['pts'], fd['holes'], fd['attrs']))
            faces += [(o, hs, attrs) for o, hs in new_l]
            mesh, nbad = _new_mesh(faces)
            if nbad:
                QMessageBox.warning(dlg, PLUGIN_NAME, "%d face%s couldn't be made, so the object was left as it "
                                    "was. Try a plainer font or bigger letters." % (nbad, "s" if nbad > 1 else ""))
                return
            cmd = carve_command(fi.group, fi.mesh, mesh)
        else:
            m = fi.mesh
            if not (hasattr(m, 'capture_state') and hasattr(m, 'restore_state')):
                QMessageBox.warning(dlg, PLUGIN_NAME, "Can't cut into loose faces here - make the object a "
                                    "group first, then try again.")
                return
            face = fi.face
            outer_objs = list(_items(getattr(face, 'vertices', None)))
            old_holes = [list(_items(h)) for h in _items(getattr(face, 'holes', None))]

            def edit(sc):
                tol = 1e-4 * 0.001
                verts = {}

                def vx(q):
                    k = (round(q[0] / tol), round(q[1] / tol), round(q[2] / tol))
                    if k not in verts:
                        verts[k] = VertexWrapper(*q)
                    return verts[k]

                def add(outer, hs):
                    if hs:
                        try:
                            return m.add_face(outer, hs)
                        except TypeError:
                            f_ = m.add_face(outer)
                            for h in hs:
                                m.add_hole(f_, h)
                            return f_
                    return m.add_face(outer)
                try:
                    sc.selection.discard(face)
                except Exception:
                    pass
                m.remove_face(face)          # its corners stay, for the new face to use
                f_ = add(outer_objs, old_holes + [[vx(p) for p in h] for h in holes_l])
                for o, hs in new_l:
                    g_ = add([vx(p) for p in o], [[vx(p) for p in h] for h in hs])
                    if attrs and g_ is not None:
                        try:
                            g_.attrs = dict(attrs)
                        except Exception:
                            pass
                if attrs and f_ is not None:
                    try:
                        f_.attrs = dict(attrs)
                    except Exception:
                        pass
            cmd = carve_command(None, None, None, loose=(m, edit))
        try:
            dlg.viewport.history.execute(cmd)
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Could not cut the letters in:\n%s" % e)
            return
        try:
            dlg.viewport.notify_scene_changed()
        except Exception:
            pass
        n_rows = len(rows)
        self._report(dlg, "Cut in %d row%s, letters %.1f mm tall (%.0f x %.0f mm), %.1f mm deep. Ctrl+Z puts "
                     "it back." % (n_rows, "" if n_rows == 1 else "s", lh, W, H, v['depth'] / k_))
        dlg._face_key = None
        dlg.watch_selection()


def run(viewport=None):
    TextOnObjectTool().on_activate(viewport)


# --- Eddy's 3D plugins: the new look (begin) ---
# The same in each of the Shaping tools: a maroon header with the tool's gold icon, name and
# version, cream background, rounded boxes, maroon tabs and a gold main button.
EDDY_LOOK = """
QDialog { background: #f4efe6; }
QLabel { color: #2a2320; }
QLineEdit, QPlainTextEdit, QTextEdit, QListWidget {
    background: white; border: 1px solid #c9b99c; border-radius: 6px; padding: 3px 6px; color: #2a2320; }
QLineEdit:focus, QPlainTextEdit:focus { border: 2px solid #e8b84a; }
QPushButton { background: white; border: 1px solid #c9b99c; border-radius: 7px; padding: 3px 8px; color: #2a2320; }
QPushButton:hover { border-color: #e8b84a; }
QPushButton:checked { background: #7a1426; color: white; border-color: #7a1426; }
QPushButton:disabled { color: #b5a99a; background: #efe9de; }
QPushButton#eddy_go { background: #e8b84a; color: #4d0c18; border: 0; border-radius: 8px;
    padding: 5px 12px; font-weight: bold; }
QPushButton#eddy_go:hover { background: #f0c860; }
QPushButton#eddy_go:disabled { background: #efe2c0; color: #a8977c; }
QTabWidget::pane { border: 1px solid #d8ccb8; border-radius: 8px; background: #fbf8f2; top: -1px; }
QTabBar::tab { background: #ebe2d2; color: #4d3f33; border: 1px solid #d8ccb8; border-bottom: 0;
    border-top-left-radius: 7px; border-top-right-radius: 7px; padding: 5px 10px; margin-right: 2px; }
QTabBar::tab:selected { background: #7a1426; color: white; border-color: #7a1426; }
QTabBar::tab:hover:!selected { background: #f3e6c4; }
QGroupBox { border: 1px solid #d8ccb8; border-radius: 8px; margin-top: 14px; background: #fbf8f2; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; color: #7a1426; font-weight: bold; }
QCheckBox, QRadioButton { color: #2a2320; }
QCheckBox::indicator:checked, QRadioButton::indicator:checked { background: #7a1426; border: 1px solid #7a1426; border-radius: 3px; }
QCheckBox::indicator, QRadioButton::indicator { width: 14px; height: 14px; border: 1px solid #a8977c; border-radius: 3px; background: white; }
QSlider::handle:horizontal { background: #7a1426; width: 14px; margin: -5px 0; border-radius: 7px; }
QSlider::groove:horizontal { background: #d8ccb8; height: 4px; border-radius: 2px; }
"""

def _eddy_tick_css():
    """The look, with a white tick drawn in the maroon tick boxes (a filled box on its own
    didn't read as ticked)."""
    css = EDDY_LOOK
    try:
        import os as _os
        path = _os.path.join(_os.path.expanduser("~"), ".ingetrazo_eddy_tick.png")
        if not _os.path.exists(path):
            from PySide6.QtGui import QImage, QPainter, QPen, QColor
            from PySide6.QtCore import Qt as _Qt, QPointF
            img = QImage(28, 28, QImage.Format_ARGB32)
            img.fill(QColor(0, 0, 0, 0))
            p = QPainter(img)
            p.setRenderHint(QPainter.Antialiasing)
            pen = QPen(QColor("white"), 4.2)
            pen.setCapStyle(_Qt.RoundCap)
            pen.setJoinStyle(_Qt.RoundJoin)
            p.setPen(pen)
            p.drawPolyline([QPointF(6, 14.5), QPointF(11.5, 20), QPointF(22, 8)])
            p.end()
            img.save(path, "PNG")
        css += ("\nQCheckBox::indicator:checked { image: url(%s); }\n"
                % path.replace("\\", "/"))
    except Exception:
        pass
    return css


EDDY_LOOK_GO_WORDS = ("make", "build", "place", "loft", "blend", "find", "replace", "go", "apply", "put",
                      "resegment", "add", "mark", "centre", "center", "create", "do it", "run")


def eddy_logo(kind, size=32):
    """The tool's icon on a gold tile, drawn here (no image files)."""
    from PySide6.QtGui import QPixmap, QPainter, QPen, QColor, QPainterPath
    from PySide6.QtCore import QPointF, Qt as _Qt
    pm = QPixmap(size, size)
    pm.fill(QColor(0, 0, 0, 0))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    k = size / 32.0
    p.setPen(_Qt.NoPen)
    p.setBrush(QColor("#e8b84a"))
    p.drawRoundedRect(0, 0, size, size, 6 * k, 6 * k)
    q = QPen(QColor("#4d0c18"), 2.2 * k)
    q.setCapStyle(_Qt.RoundCap)
    p.setPen(q)
    p.setBrush(_Qt.NoBrush)

    def L(a, b, c, d):
        p.drawLine(QPointF(a * k, b * k), QPointF(c * k, d * k))

    def C(x, y, r):
        p.drawEllipse(QPointF(x * k, y * k), r * k, r * k)
    if kind == 'loft':
        L(6, 26, 16, 6); L(16, 6, 26, 26); L(9, 20, 23, 20)
    elif kind == 'blend':
        path = QPainterPath(QPointF(4 * k, 22 * k))
        path.lineTo(14 * k, 22 * k)
        path.cubicTo(14 * k, 14 * k, 26 * k, 14 * k, 26 * k, 22 * k)
        p.drawPath(path)
        C(20, 11, 4)
    elif kind == 'centre':
        L(16, 4, 16, 28); L(4, 16, 28, 16); C(16, 16, 5)
    elif kind == 'find':
        C(13, 13, 7); L(18, 18, 26, 26)
    elif kind == 'along':
        path = QPainterPath(QPointF(4 * k, 24 * k))
        path.cubicTo(10 * k, 8 * k, 22 * k, 8 * k, 28 * k, 24 * k)
        p.drawPath(path)
        for x, y in ((8, 17), (16, 11), (24, 17)):
            C(x, y, 2)
    elif kind == 'text':
        L(8, 8, 24, 8); L(16, 8, 16, 26)
    elif kind == 'resegment':
        import math as _m
        pts = [QPointF((16 + 11 * _m.cos(i * _m.pi / 4 + _m.pi / 8)) * k, (16 + 11 * _m.sin(i * _m.pi / 4 + _m.pi / 8)) * k)
               for i in range(8)]
        for i in range(8):
            p.drawLine(pts[i], pts[(i + 1) % 8])
        C(16, 16, 6)
    p.end()
    return pm


def eddy_remaster(dlg, title, subtitle, kind, version=None):
    """Puts the new look on a plugin's window: the header at the top, the colours and shapes,
    and the main button in gold. Never stops the window opening if anything goes wrong."""
    try:
        from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QBoxLayout
        dlg.setStyleSheet(_eddy_tick_css())
        lay = dlg.layout()
        if isinstance(lay, QBoxLayout) and not dlg.findChild(QFrame, "eddy_head"):
            head = QFrame()
            head.setObjectName("eddy_head")
            head.setStyleSheet("QFrame#eddy_head { background: #7a1426; border-radius: 9px; }")
            hl = QHBoxLayout(head)
            hl.setContentsMargins(10, 6, 10, 6)
            logo = QLabel()
            logo.setPixmap(eddy_logo(kind, 30))
            logo.setStyleSheet("background: transparent;")
            hl.addWidget(logo)
            col = QVBoxLayout()
            col.setSpacing(0)
            t1 = QLabel(title)
            t1.setStyleSheet("color: white; font-size: 14px; font-weight: bold; background: transparent;")
            t2 = QLabel(subtitle)
            t2.setStyleSheet("color: #f3d9a0; font-size: 11px; background: transparent;")
            col.addWidget(t1)
            col.addWidget(t2)
            hl.addLayout(col, 1)
            lay.insertWidget(0, head)
        # the main button: the window's default one, else the first whose words say 'do it'
        btns = dlg.findChildren(QPushButton)
        main = next((b for b in btns if b.isDefault()), None)
        if main is None:
            for b in btns:
                t = b.text().replace("&", "").strip().lower()
                if t and any(t.startswith(w) for w in EDDY_LOOK_GO_WORDS) and not b.isCheckable():
                    main = b
                    break
        if main is not None:
            main.setObjectName("eddy_go")
            main.setStyleSheet("")
            main.style().unpolish(main)
            main.style().polish(main)
    except Exception as e:
        print("new look skipped: %s" % e)
# --- Eddy's 3D plugins: the new look (end) ---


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
