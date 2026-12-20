# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Bend for IngeTrazo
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
3D Bend - bend anything round a curve, or along a line you draw, for IngeTrazo

Select a group (or several) - a wall, a kerb, a bridge, a length of fence, anything - and:

  * Round a curve: give an angle (90 degrees, say) or a radius, and which way. It bends
    sideways (in plan: a curved wall, a viaduct on a curve), up into a hump or down into a
    dip (a hump-backed bridge, a sagging rope). The middle of it keeps its length.
  * Along a line: select a line you've drawn as well (Shift-click it; straight pieces, arcs,
    any shape) and the object follows it from one end to the other - a train of fence
    panels round a field, a viaduct along your track's centre line. Its length can stretch to
    fit the line, and the line's corners can be rounded off.

Pull on a face: select the object, click Pick the face and click the side facing you - the red arrow comes
out of that face: pull it towards you and the object bows out, push it and it bows in.

Everything inside comes too: groups within groups keep their names and colours, so a bridge
bends with its bricks, rings, parapets and all. Upright things stay upright (piers stay
vertical); the bend is made of straight sections, as fine as you like, so every flat face
stays flat. The bent copy is a new group; the original is hidden (not deleted), so you can
go back to it. Ctrl+Alt+Shift+V.
"""

import math
import os
import json
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QComboBox, QCheckBox,
                               QDoubleSpinBox, QPushButton, QLabel, QMessageBox, QRadioButton,
                               QButtonGroup, QWidget, QLineEdit)

PLUGIN_NAME = "3D Bend"
VERSION = "3.0"   # 3.0: the arrow comes out of the side facing you from an ordinary view (looking down a bit) - it could pick the top; only looking nearly straight down (or up) gives the top (or bottom); 2.9: the red arrow comes square out of the side of the object facing you when you start, and stays fixed on that face when you turn the view (it swung round to follow the view); 2.8: closing the window puts the red arrow away (it stayed in the model); 2.7: a Start again button - picked the wrong thing (or the wrong face)? it forgets the face, puts the arrow away and clears the selection, so you can start from the beginning without closing the window; 2.6: bending along a drawn line that runs straight and then into a curve (an arc drawn in short pieces) no longer kinks where they meet - the line was smoothed with a spline that overshot there, folding the model back on itself; now it runs smoothly into the curve, and rough lines are smoothed more evenly too; 2.5: two buttons at the bottom of the window open the videos - the quick one and the 17 examples; 2.4: Pick the face finds the face you are looking at - the first one along your line of sight through the mouse (it could pick the top when you clicked the front); 2.3: the mouse can pull it right round to 360 degrees - past the point where the middle stops coming out, keep pulling and it carries on round until the ends meet; 2.2: right round - up to 360 degrees, the two ends meeting in a ring (by the Angle box, the arrow keys or the mouse); 2.1: no more folding through itself - a bend too tight for how thick it is that way is stopped, with the most it can turn (the mouse stops there too); with a face picked, choose the way it bends (the face's longest way, level across it, or up it) and the window says how long and how thick that is; 2.0: the face you pick is the one you pull - the red arrow comes straight out of it; pull towards you and it bows out, push and it bows in; it bends along the face's longest way; Hold still says what stays put (both ends, or one end); 1.9: Pull with the mouse - the red arrow points at you: pull it towards you and it bends towards you, push it away and it bends away (turn the view to bend it another way); 1.8: Pick the face button - click it, then click the face of your object to bend from (it lights up red under the mouse); no need to select the face yourself; 1.7: bend any object from any face - select it and Shift-click one of its faces (the end of a wall, the bottom of a chimney): that face stays put and it bends away from it, whichever way it points; Along its has Z (upright) too, and for upright things the Bends choices say which way (+X / -X / +Y / -Y); 1.6: Hold still - bend from one end (that end stays put and the rest curves away), or from the middle as before; with Pull with the mouse the red arrow is on the free end; faces that bend round an arch (a viaduct's face walls) are cut cleanly - some came out the wrong way round before; 1.5: Pull with the mouse - a red arrow stands out from the middle, facing you: press on it, hold and move, and it bends as you go; let go and grab it again to adjust; Enter or Bend it makes it, Esc stops; 1.4: Pull with the mouse is easier to control - it clicks to whole degrees (Shift = tenths, Ctrl = 5 degree steps), goes no further than 180 degrees, the arrow keys nudge it a degree at a time (Shift = a tenth), and the window shows the angle and radius as you go; 1.3: Round a curve / Along the line I picked can always be clicked, and show a white tick when picked (Along the line was switched off until a line was selected, but didn't look it); picking Along the line with no line selected says to Shift-click one; 1.2: Ctrl+Z undoes a bend (the bent copy goes and the original shows again) - also when the Bend window is in front, and Ctrl+Y puts it back; Pull with the mouse - an arrow on the middle of what you picked; move the mouse and it bends live (outline), click when it looks right, or type how far and press Enter; the ends stay where they are; 1.1: the window no longer freezes IngeTrazo - it stays open beside your model, so you can select things (and pick a line) while it is open; it follows what you select, and Bend it bends whatever is selected at the time; 1.0: first version - bend round a curve (sideways, up or down, by an angle or a radius) or along a line you've drawn; groups inside keep their names and colours; the original is hidden
VIDEO_URL = "https://youtu.be/glwVS6FncJI"         # the quick video
MORE_VIDEO_URL = "https://youtu.be/QXElrB48soM"    # 17 examples


def _open_video(url):
    try:
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtCore import QUrl
        QDesktopServices.openUrl(QUrl(url))
    except Exception:
        pass
SCALE = 0.001          # IngeTrazo's model units are metres; sizes in this window are mm

MODEL_SCALES = [("mm as drawn", 1.0), ("1:80", 80.0), ("OO  1:76.2", 76.2), ("HO  1:87", 87.0),
                ("TT  1:120", 120.0), ("N  1:148 (British)", 148.0), ("N  1:160", 160.0), ("O  1:43.5", 43.5),
                ("O  1:48 (US)", 48.0), ("S  1:64", 64.0), ("G  1:22.5", 22.5), ("Z  1:220", 220.0)]
BEND_WAYS = [("Sideways - to the left", 'left'), ("Sideways - to the right", 'right'),
             ("Up - a hump", 'up'), ("Down - a dip", 'down')]
HOLDS = [("The middle (both ends swing round)", 'middle'), ("Its start end (lowest X / Y / Z)", 'start'),
         ("Its far end (highest X / Y / Z)", 'end')]
FACE_WAYS = [("Its longest way", 'auto'), ("Level, across it", 'level'), ("Up it", 'up')]
AXES = [("Its longest way (worked out)", 'auto'), ("Along X (red)", 'x'), ("Along Y (green)", 'y'),
        ("Along Z (blue, upright)", 'z')]
SET_BY = [("An angle", 'angle'), ("A radius", 'radius')]

DEFAULTS = dict(mode='curve', way='left', set_by='angle', angle=90.0, radius=10000.0, scale=1.0, axis='auto',
                step=3.0, stretch=True, round_line=True, hide=True, hold='middle', face_way='auto')


# ---------------------------------------------------------------------------
# Small helpers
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
    for get in (lambda: (v.x(), v.y(), v.z()), lambda: (v.x, v.y, v.z), lambda: (v[0], v[1], v[2]),
                lambda: (v.pos.x(), v.pos.y(), v.pos.z())):
        try:
            x, y, z = get()
            return (float(x), float(y), float(z))
        except Exception:
            pass
    return None


def _val(obj, name):
    x = getattr(obj, name, None)
    if callable(x):
        try:
            x = x()
        except Exception:
            return None
    return x


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))


def _xform_fn(xf):
    if xf is None:
        return None
    try:
        if hasattr(xf, 'isIdentity') and xf.isIdentity():
            return None
    except Exception:
        pass
    if hasattr(xf, 'map'):
        def f(p):
            q = xf.map(QVector3D(*p))
            return (q.x(), q.y(), q.z())
        return f
    return None


def group_label(g):
    for a in ('name', 'label'):
        n = getattr(g, a, None)
        if isinstance(n, str) and n:
            return n
    return "Group"


# ---------------------------------------------------------------------------
# Reading what's selected: a tree of groups, each with its faces in world coordinates
# ---------------------------------------------------------------------------
class Node:
    def __init__(self, name):
        self.name = name
        self.faces = []          # (outer, holes, attrs)
        self.kids = []
        self.src = None


def read_tree(g, fn=None, depth=0):
    node = Node(group_label(g))
    node.src = g
    if depth > 60:
        return node
    own = _xform_fn(getattr(g, 'xform', None))
    if own is not None and fn is not None:
        f = (lambda p, a=own, b=fn: b(a(p)))
    else:
        f = own or fn or (lambda p: p)
    mesh = getattr(g, 'mesh', None)
    for face in _items(getattr(mesh, 'faces', None)):
        pts = [p for p in (_pos(q) for q in _items(getattr(face, 'vertices', None))) if p is not None]
        if len(pts) < 3:
            continue
        holes = []
        for h in _items(getattr(face, 'holes', None)):
            hp = [p for p in (_pos(q) for q in _items(h)) if p is not None]
            if len(hp) >= 3:
                holes.append([f(p) for p in hp])
        attrs = getattr(face, 'attrs', None)
        node.faces.append(([f(p) for p in pts], holes, dict(attrs) if isinstance(attrs, dict) else None))
    for c in _items(getattr(g, 'children', None)):
        node.kids.append(read_tree(c, f, depth + 1))
    return node


def all_points(node):
    for f, hs, _a in node.faces:
        for p in f:
            yield p
    for k in node.kids:
        for p in all_points(k):
            yield p


def count_faces(node):
    return len(node.faces) + sum(count_faces(k) for k in node.kids)


def edge_ends(e):
    for a, b in (('a', 'b'), ('v0', 'v1'), ('v1', 'v2'), ('start', 'end')):
        try:
            p, q = _pos(getattr(e, a, None)), _pos(getattr(e, b, None))
        except Exception:
            continue
        if p is not None and q is not None:
            return p, q
    return None


def chain_segments(segs, tol=1e-7):
    """Joins line pieces end to end into the longest open chain of points."""
    def key(p):
        return (int(round(p[0] / tol)), int(round(p[1] / tol)), int(round(p[2] / tol)))
    segs = [(a, b) for a, b in segs if key(a) != key(b)]
    if not segs:
        return []
    ends = {}
    for k, (a, b) in enumerate(segs):
        ends.setdefault(key(a), []).append(k)
        ends.setdefault(key(b), []).append(k)
    best = []
    for k0 in range(len(segs)):
        for flip in (False, True):
            a, b = segs[k0]
            if flip:
                a, b = b, a
            if len(ends[key(a)]) == 2:
                continue
            used = {k0}
            out = [a, b]
            kp = key(b)
            while True:
                cand = [j for j in ends.get(kp, []) if j not in used]
                if len(ends.get(kp, [])) != 2 or not cand:
                    break
                j = cand[0]
                used.add(j)
                p, q = segs[j]
                nxt = q if key(p) == kp else p
                out.append(nxt)
                kp = key(nxt)
            if len(out) > len(best):
                best = out
    if not best:
        a, b = segs[0]
        best = [a, b]
        used = {0}
        kp = key(b)
        while True:
            cand = [j for j in ends.get(kp, []) if j not in used]
            if not cand:
                break
            j = cand[0]
            used.add(j)
            p, q = segs[j]
            nxt = q if key(p) == kp else p
            best.append(nxt)
            kp = key(nxt)
    return best


def find_face(scene, face):
    """The top group holding a face (anywhere inside it), and the face's corners in the model: (group, points)."""
    def walk(g, fn, depth):
        own = _xform_fn(getattr(g, 'xform', None))
        if own is not None and fn is not None:
            f = (lambda p, a=own, b=fn: b(a(p)))
        else:
            f = own or fn
        mesh = getattr(g, 'mesh', None)
        for fc in _items(getattr(mesh, 'faces', None)):
            if fc is face:
                pts = [p for p in (_pos(q) for q in _items(getattr(face, 'vertices', None))) if p is not None]
                return [f(p) for p in pts] if f else pts
        if depth < 60:
            for c in _items(getattr(g, 'children', None)):
                r = walk(c, f, depth + 1)
                if r:
                    return r
        return None
    for top in _items(getattr(scene, 'groups', None)):
        r = walk(top, None, 0)
        if r:
            return top, r
    return None, None


def _is_face_item(e):
    if getattr(e, 'mesh', None) is not None or _items(getattr(e, 'children', None)):
        return False
    return len(_items(getattr(e, 'vertices', None))) >= 3


def selection_parts(scene, want_face=False):
    """(groups, line points) from what's selected - and with want_face, the face picked: (groups, line, face
    points or None)."""
    groups, segs, face = [], [], None
    for e in _items(getattr(scene, 'selection', None)):
        if getattr(e, 'mesh', None) is not None or _items(getattr(e, 'children', None)):
            groups.append(e)
            continue
        if _is_face_item(e):
            if face is None:
                top, pts = find_face(scene, e)
                if pts:
                    face = pts
                    if top is not None and not any(top is g for g in groups):
                        face_top = top
                        groups.append(face_top)
            continue
        if _items(_val(e, 'faces')):
            continue
        ends = edge_ends(e)
        if ends:
            segs.append(ends)
    line = []
    if segs:
        span = max(v_len(v_sub(b, a)) for a, b in segs) or 1.0
        line = chain_segments(segs, tol=max(1e-9, span * 1e-7))
    if want_face:
        return groups, line, face
    return groups, line


# ---------------------------------------------------------------------------
# Flat faces: triangles, cutting at a plane
# ---------------------------------------------------------------------------
def _newell(pts):
    nx = ny = nz = 0.0
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return (nx, ny, nz)


def _area2(q):
    n = len(q)
    return 0.5 * sum(q[i][0] * q[(i + 1) % n][1] - q[(i + 1) % n][0] * q[i][1] for i in range(n))


def _in_tri(p, a, b, c):
    def s(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
    d1, d2, d3 = s(p, a, b), s(p, b, c), s(p, c, a)
    neg = d1 < -1e-18 or d2 < -1e-18 or d3 < -1e-18
    pos = d1 > 1e-18 or d2 > 1e-18 or d3 > 1e-18
    return not (neg and pos)


def _segs_cross(p1, p2, p3, p4):
    def o(a, b, c):
        v_ = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return 0 if abs(v_) < 1e-18 else (1 if v_ > 0 else -1)
    o1, o2, o3, o4 = o(p1, p2, p3), o(p1, p2, p4), o(p3, p4, p1), o(p3, p4, p2)
    return o1 != o2 and o3 != o4 and 0 not in (o1, o2, o3, o4)


def triangulate(pts, holes=()):
    """A flat face (3D, with any holes) -> triangles (3D, same way round)."""
    nrm = _newell(pts)
    ax = max(range(3), key=lambda i: abs(nrm[i]))
    sgn = nrm[ax]
    keep = [i for i in range(3) if i != ax]

    def to2(lp):
        q = [(p[keep[0]], p[keep[1]]) for p in lp]
        if (ax == 1) == (sgn > 0):
            q = [(-a, b) for a, b in q]
        return q
    outer = list(zip(to2(pts), pts))
    if _area2([a for a, _ in outer]) < 0:
        outer.reverse()
    hl = []
    for h in holes:
        if len(h) < 3:
            continue
        q = list(zip(to2(h), h))
        if _area2([a for a, _ in q]) > 0:
            q.reverse()
        hl.append(q)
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
            for loop in (poly, q):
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
    while len(idx) > 3 and guard < 200000:
        guard += 1
        n_ = len(idx)
        found = False
        for k in range(n_):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % n_]
            a, b, c = poly[i0][0], poly[i1][0], poly[i2][0]
            cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cr <= 1e-18:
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
            del idx[min(range(n_), key=lambda k: abs(
                (poly[idx[k]][0][0] - poly[idx[k - 1]][0][0]) * (poly[idx[(k + 1) % n_]][0][1] - poly[idx[k - 1]][0][1])
                - (poly[idx[k]][0][1] - poly[idx[k - 1]][0][1]) * (poly[idx[(k + 1) % n_]][0][0] - poly[idx[k - 1]][0][0])))]
    if len(idx) == 3:
        a, b, c = (poly[i] for i in idx)
        cr = (b[0][0] - a[0][0]) * (c[0][1] - a[0][1]) - (b[0][1] - a[0][1]) * (c[0][0] - a[0][0])
        if cr > 1e-18:
            tris.append((a[1], b[1], c[1]))
    return tris


def clip_axis(poly, k, a, b):
    """A flat 3D loop cut to a <= p[k] <= b."""
    out = list(poly)
    for cm, keep_low in ((a, False), (b, True)):
        if len(out) < 3:
            return []
        res = []
        n = len(out)
        ins = (lambda p: p[k] <= cm + 1e-12) if keep_low else (lambda p: p[k] >= cm - 1e-12)
        for i in range(n):
            p, q = out[i], out[(i + 1) % n]
            if ins(p):
                res.append(p)
            if ins(p) != ins(q):
                t = (cm - p[k]) / (q[k] - p[k])
                res.append(tuple(p[j] + t * (q[j] - p[j]) for j in range(3)))
        out = res
    clean = []
    for p in out:
        if not clean or v_len(v_sub(p, clean[-1])) > 1e-12:
            clean.append(p)
    if len(clean) > 1 and v_len(v_sub(clean[0], clean[-1])) <= 1e-12:
        clean.pop()
    return clean


def flat_enough(pts, tol):
    if len(pts) <= 3:
        return True
    n = _newell(pts)
    L = v_len(n)
    if L < 1e-24:
        return False
    n = v_mul(n, 1.0 / L)
    c = v_mul(tuple(sum(p[i] for p in pts) for i in range(3)), 1.0 / len(pts))
    return all(abs(v_dot(v_sub(p, c), n)) <= tol for p in pts)


# ---------------------------------------------------------------------------
# The bend: a chain of stations along the object's length. At each one, where the object's
# middle goes and which way its 'side' and 'up' point there. In between, straight.
# ---------------------------------------------------------------------------
class Bend:
    def __init__(self, k, s, C, A, B, w0, z0):
        self.k = k            # which coordinate runs along the object (0 = x, 1 = y)
        self.s = s            # station positions along it (object's own coordinate)
        self.C = C            # where the middle goes at each station
        self.A = A            # which way (and how far, per unit) the side offset goes
        self.B = B            # same for the height offset
        self.w0 = w0          # the object's middle, across
        self.z0 = z0          # the object's reference height

    def seg(self, u):
        import bisect
        i = bisect.bisect_left(self.s, u - 1e-12) - 1
        return max(0, min(i, len(self.s) - 2))

    def map(self, p, i=None):
        k = self.k
        u = p[k]
        w = p[1 - k] - self.w0
        if k == 1:
            w = -w                          # side offset: to the left of the way along
        h = p[2] - self.z0
        if i is None:
            i = self.seg(u)
        a, b = self.s[i], self.s[i + 1]
        t = (u - a) / ((b - a) or 1e-12)
        pa = v_add(self.C[i], v_add(v_mul(self.A[i], w), v_mul(self.B[i], h)))
        pb = v_add(self.C[i + 1], v_add(v_mul(self.A[i + 1], w), v_mul(self.B[i + 1], h)))
        return v_add(pa, v_mul(v_sub(pb, pa), t))


def frame_of(lo, hi, axis):
    """(k, start, end along, middle across, bottom) for the object's box."""
    if axis == 'x':
        k = 0
    elif axis == 'y':
        k = 1
    else:
        k = 0 if (hi[0] - lo[0]) >= (hi[1] - lo[1]) else 1
    return k, lo[k], hi[k], (lo[1 - k] + hi[1 - k]) / 2.0, lo[2]


def _dir_vectors(k):
    """Along, left (looking along) for the object's own axis."""
    if k == 0:
        return (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)
    return (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0)


def curve_bend(lo, hi, v):
    """A bend round a circle: v has way, set_by, angle or radius (mm, at the model scale), axis, step."""
    k, u0, u1, w0, zb = frame_of(lo, hi, v.get('axis', 'auto'))
    L = u1 - u0
    if L <= 1e-9:
        raise ValueError("The selection has no length to bend.")
    way = v.get('way', 'left')
    zc = (lo[2] + hi[2]) / 2.0
    if v.get('set_by') == 'radius':
        R = max(float(v.get('radius', 0.0)), 1e-6) * float(v.get('scale', 1.0)) * SCALE
        theta = L / R
    else:
        theta = math.radians(max(1e-6, min(float(v.get('angle', 90.0)), 360.0)))
        R = L / theta
    if theta > math.radians(360.01):
        raise ValueError("That's more than once round: the bend is %.0f degrees. Use a bigger radius." %
                         math.degrees(theta))
    step = math.radians(max(0.2, float(v.get('step', 3.0))))
    n = max(1, int(math.ceil(theta / step)))
    along, left = _dir_vectors(k)
    up = (0.0, 0.0, 1.0)
    # the middle of the object stays where it is and both ends swing round: sideways to the left
    # or right, down at both ends (a hump) or up at both ends (a dip)
    hold = v.get('hold', 'middle')
    um = {'start': u0, 'end': u1}.get(hold, (u0 + u1) / 2.0)      # the point that stays put
    ph0 = {'start': 0.0, 'end': -theta}.get(hold, -theta / 2.0)
    mid = [0.0, 0.0, 0.0]
    mid[k] = um
    mid[1 - k] = w0
    if way in ('left', 'right'):
        z0 = zb
        cdir = left if way == 'left' else v_mul(left, -1.0)       # towards the centre of the curve
    else:
        z0 = zc
        cdir = v_mul(up, -1.0) if way == 'up' else up
        if v.get('hold', 'middle') in ('start', 'end'):
            cdir = up if way == 'up' else v_mul(up, -1.0)      # an end held: Up lifts the free end
    mid[2] = z0
    mid = tuple(mid)
    dv = v.get('dir_vec')
    q_ = None
    if dv is not None and k == 0:
        # any way round (the way the arrow points): its centre line through the middle of the cross-section
        c_ = v_norm((0.0, float(dv[1]), float(dv[2])))
        if v_len(c_) > 0.5:
            cdir = c_
            z0 = zc
            mid = (um, w0, zc)
            q_ = (0.0, cdir[2], -cdir[1])
    # how far its inside is from its centre line, the way it bends: the radius must be more than that
    if q_ is not None:
        half_in = abs(cdir[1]) * (hi[1 - k] - lo[1 - k]) / 2.0 + abs(cdir[2]) * (hi[2] - lo[2]) / 2.0
    elif way in ('left', 'right'):
        half_in = (hi[1 - k] - lo[1 - k]) / 2.0
    else:
        half_in = (hi[2] - lo[2]) / 2.0
    if half_in > 1e-12 and R <= half_in * 1.02:
        most = math.degrees(L / (half_in * 1.02))
        raise ValueError("Too tight: it's %.0f mm thick the way it bends, so the radius has to be more than %.0f mm "
                         "(this is %.0f mm) - or the inside folds through itself. The most it can turn is about "
                         "%.0f\u00b0." % (2 * half_in / SCALE, half_in * 1.02 / SCALE, R / SCALE, most))
    s, C, A, B = [], [], [], []
    # the straight sections' ends sit on a circle just big enough that each one is as long as its
    # share of the middle - so the middle keeps its length exactly
    dth = theta / n
    Rc = (L / n) / (2.0 * math.sin(dth / 2.0))
    for j in range(n + 1):
        ph = ph0 + dth * j
        s.append(u0 + L * j / n)
        C.append(v_add(mid, v_add(v_mul(along, Rc * math.sin(ph)), v_mul(cdir, Rc * (1.0 - math.cos(ph))))))
        rad = v_add(v_mul(along, -math.sin(ph)), v_mul(cdir, math.cos(ph)))     # towards the centre
        # sections meet on the lines to the centre, so neighbours share their ends exactly
        if q_ is not None:
            A.append(v_add(v_mul(rad, cdir[1]), v_mul(q_, q_[1])))
            B.append(v_add(v_mul(rad, cdir[2]), v_mul(q_, q_[2])))
        elif way in ('left', 'right'):
            A.append(v_mul(rad, v_dot(cdir, left)))
            B.append(up)
        else:
            A.append(left)
            B.append(v_mul(rad, v_dot(cdir, up)))
    closed = theta >= 2.0 * math.pi - 1e-9
    if closed:
        C[-1], A[-1], B[-1] = C[0], A[0], B[0]       # right round: the last section ends exactly where the first began
    if v.get('keep') == 'ends' and hold == 'middle':
        # the ends stay where they were and the middle moves out instead
        sag = Rc * (1.0 - math.cos(theta / 2.0))
        C = [v_sub(c, v_mul(cdir, sag)) for c in C]
    bd = Bend(k, s, C, A, B, w0, z0)
    bd.closed = closed
    return bd, dict(angle=math.degrees(theta), radius=R / SCALE, length=L / SCALE, sections=n)


def _resample_round(P, spacing):
    """A line with its corners rounded off: a smooth curve through the line's points.
    2.6: centripetal spline - a long straight running into a curve drawn in short pieces (a straight
    then an arc) used to overshoot and kink right where they met; now it runs smoothly into the curve."""
    if len(P) < 3:
        return P

    def lerp(a, b, ta, tb, t):
        if tb - ta < 1e-12:
            return a
        f = (t - ta) / (tb - ta)
        return tuple(a[i] + (b[i] - a[i]) * f for i in range(3))

    def knot(t, a, b):
        return t + max(v_len(v_sub(b, a)), 1e-9) ** 0.5

    def cat(p0, p1, p2, p3, u):
        t0 = 0.0
        t1 = knot(t0, p0, p1)
        t2 = knot(t1, p1, p2)
        t3 = knot(t2, p2, p3)
        t = t1 + (t2 - t1) * u
        a1, a2, a3 = lerp(p0, p1, t0, t1, t), lerp(p1, p2, t1, t2, t), lerp(p2, p3, t2, t3, t)
        b1, b2 = lerp(a1, a2, t0, t2, t), lerp(a2, a3, t1, t3, t)
        return lerp(b1, b2, t1, t2, t)
    # long pieces cut to the length of the line's usual piece first, so a long straight meeting a curve
    # drawn in short pieces is only rounded right at the join (where they already meet smoothly)
    lens = sorted(v_len(v_sub(b, a)) for a, b in zip(P[:-1], P[1:]))
    usual = lens[len(lens) // 2]
    if usual > 1e-9 and lens[-1] > usual * 1.5:
        P = _split_long(P, usual)
    ext = [v_sub(v_mul(P[0], 2.0), P[1])] + list(P) + [v_sub(v_mul(P[-1], 2.0), P[-2])]
    out = [P[0]]
    for i in range(1, len(ext) - 2):
        seg = v_len(v_sub(ext[i + 1], ext[i]))
        m = max(2, int(math.ceil(seg / spacing)))
        for j in range(1, m + 1):
            out.append(cat(ext[i - 1], ext[i], ext[i + 1], ext[i + 2], j / m))
    return out


def _split_long(P, spacing):
    out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        m = max(1, int(math.ceil(v_len(v_sub(b, a)) / spacing)))
        for j in range(1, m + 1):
            out.append(v_add(a, v_mul(v_sub(b, a), j / m)))
    return out


def line_bend(lo, hi, line, v):
    """A bend along a drawn line: the object's middle at its bottom runs along the line."""
    k, u0, u1, w0, zb = frame_of(lo, hi, v.get('axis', 'auto'))
    L = u1 - u0
    if L <= 1e-9:
        raise ValueError("The selection has no length to bend.")
    P = [p for i, p in enumerate(line) if i == 0 or v_len(v_sub(p, line[i - 1])) > 1e-12]
    if len(P) < 2:
        raise ValueError("The line is too short.")
    # which end of the line the object starts at: the one nearer its start
    st = [0.0, 0.0, 0.0]
    st[k], st[1 - k], st[2] = u0, w0, zb
    if v_len(v_sub(P[-1], tuple(st))) < v_len(v_sub(P[0], tuple(st))):
        P = P[::-1]
    total = sum(v_len(v_sub(b, a)) for a, b in zip(P[:-1], P[1:]))
    spacing = max(total / 400.0, L / 400.0, 1e-6)
    if v.get('round_line', True):
        P = _resample_round(P, spacing * 4)
    P = _split_long(P, max(spacing * 4, total / 200.0))
    cum = [0.0]
    for a, b in zip(P[:-1], P[1:]):
        cum.append(cum[-1] + v_len(v_sub(b, a)))
    total = cum[-1]
    f = (L / total) if v.get('stretch', True) else 1.0     # object length per line length
    up = (0.0, 0.0, 1.0)

    def flat(d):
        d2 = (d[0], d[1], 0.0)
        return v_norm(d2) if v_len(d2) > 1e-12 else (1.0, 0.0, 0.0)
    tang = [flat(v_sub(b, a)) for a, b in zip(P[:-1], P[1:])]
    s, C, A, B = [], [], [], []
    for j, p in enumerate(P):
        if j == 0:
            t_ = tang[0]
            mit = 1.0
            side = v_cross(up, t_)
        elif j == len(P) - 1:
            t_ = tang[-1]
            mit = 1.0
            side = v_cross(up, t_)
        else:
            t1, t2 = tang[j - 1], tang[j]
            bis = v_norm(v_add(t1, t2))
            if v_len(bis) < 1e-9:
                bis = t1
            side = v_cross(up, bis)
            c = max(0.2, v_dot(bis, t1))
            mit = 1.0 / c
        s.append(u0 + cum[j] * f)
        # heights: the object keeps its own, plus however much the line climbs from its start
        C.append((p[0], p[1], zb + (p[2] - P[0][2])))
        A.append(v_mul(side, mit))
        B.append(up)
    # past the end of the line (if it isn't stretched): carry straight on
    if s[-1] < u1 - 1e-12:
        ext = u1 - s[-1]
        s.append(u1)
        C.append(v_add(C[-1], v_mul(tang[-1], ext / f)))
        A.append(v_cross(up, tang[-1]))
        B.append(up)
    return Bend(k, s, C, A, B, w0, zb), dict(length=L / SCALE, line=total / SCALE, sections=len(s) - 1,
                                              stretched=bool(v.get('stretch', True)))


def merge_flat(polys, nrm, q=1e-9):
    """Flat pieces lying side by side in one plane joined back into faces: [(outer, [holes])].
    Edges they share go; the edges left round the outside make the loops."""
    key = lambda p: (round(p[0] / q), round(p[1] / q), round(p[2] / q))
    cnt = {}
    pt = {}
    for poly in polys:
        n = len(poly)
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            ka, kb = key(a), key(b)
            if ka == kb:
                continue
            pt[ka], pt[kb] = a, b
            if cnt.get((kb, ka), 0) > 0:
                cnt[(kb, ka)] -= 1               # shared with its neighbour: inside the face
            else:
                cnt[(ka, kb)] = cnt.get((ka, kb), 0) + 1
    nxt = {}
    for (ka, kb), c in cnt.items():
        for _ in range(c):
            nxt.setdefault(ka, []).append(kb)
    loops = []
    while nxt:
        k0 = next(iter(nxt))
        loop, k, guard = [], k0, 0
        while guard < 1000000:
            guard += 1
            lst = nxt.get(k)
            if not lst:
                break
            k2 = lst.pop()
            if not lst:
                del nxt[k]
            loop.append(pt[k])
            k = k2
            if k == k0:
                break
        if len(loop) >= 3:
            loops.append(loop)
    outers, holes = [], []
    for lp in loops:
        a = v_dot(_newell(lp), nrm)
        if abs(a) < 1e-24:
            continue
        (outers if a > 0 else holes).append(lp)
    ax = max(range(3), key=lambda i: abs(nrm[i]))
    keep = [i for i in range(3) if i != ax]

    def inside(p, poly):
        x, y = p[keep[0]], p[keep[1]]
        c = False
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i][keep[0]], poly[i][keep[1]]
            x2, y2 = poly[(i + 1) % n][keep[0]], poly[(i + 1) % n][keep[1]]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / ((y2 - y1) or 1e-30):
                c = not c
        return c
    out = [(o, []) for o in outers]
    for h in holes:
        mid = v_mul(v_add(v_add(h[0], h[1]), h[2]), 1.0 / 3.0) if len(h) >= 3 else h[0]
        home = [o for o in out if inside(h[0], o[0])]
        if not home:
            home = [o for o in out if inside(mid, o[0])]
        if home:
            min(home, key=lambda o: abs(v_dot(_newell(o[0]), nrm)))[1].append(h)
    return out


def bend_faces(faces, bend, tol):
    """[(outer, holes, attrs)] -> the same faces bent: cut where the sections meet, flat pieces kept
    whole, anything twisted made into triangles."""
    k = bend.k
    s = bend.s
    out = []
    for f, hs, attrs in faces:
        fx = [p[k] for p in f]
        lo_i, hi_i = bend.seg(min(fx) + 1e-12), bend.seg(max(fx) - 1e-12)
        if lo_i == hi_i:
            pieces = [(lo_i, f, hs)]
        else:
            pieces = []
            # cut as triangles (a face that bends round an arch would cut into pieces that overlap themselves),
            # then each section's triangles are joined back into whole flat faces
            nrm = v_norm(_newell(f))
            by_sec = {}
            for t in triangulate(f, hs):
                px = [p[k] for p in t]
                a_i, b_i = bend.seg(min(px) + 1e-12), bend.seg(max(px) - 1e-12)
                for i in range(a_i, b_i + 1):
                    a = s[i] if i > 0 else -1e30
                    b = s[i + 1] if i < len(s) - 2 else 1e30
                    c = clip_axis(list(t), k, a, b)
                    if len(c) >= 3:
                        by_sec.setdefault(i, []).append(c)
            for i, polys in sorted(by_sec.items()):
                for outer, hh in merge_flat(polys, nrm, max(tol * 1e-3, 1e-12)):
                    pieces.append((i, outer, hh))
        for i, poly, hh in pieces:
            mp = [bend.map(p, i) for p in poly]
            mh = [[bend.map(p, i) for p in h] for h in hh]
            if flat_enough(mp, tol) and all(flat_enough(mp + h, tol) for h in mh):
                out.append((mp, mh, attrs))
            else:
                for t in triangulate(poly, hh):
                    out.append(([bend.map(p, i) for p in t], [], attrs))
    return out


def drop_meeting_faces(faces):
    """Right round, the two ends meet: their faces lie on each other, facing opposite ways - both go,
    so the ring is one closed solid (no wall inside it)."""
    key = lambda f: tuple(sorted((round(p[0] * 1e7), round(p[1] * 1e7), round(p[2] * 1e7)) for p in f))
    seen = {}
    for i, (f, hs, _a) in enumerate(faces):
        if not hs:
            seen.setdefault(key(f), []).append(i)
    gone = set()
    for k_, idx in seen.items():
        if len(idx) == 2:
            a, b = faces[idx[0]][0], faces[idx[1]][0]
            if v_dot(_newell(a), _newell(b)) < 0:
                gone.update(idx)
    return [f for i, f in enumerate(faces) if i not in gone]


def bend_tree(node, bend, tol):
    new = Node(node.name)
    new.src = node.src
    new.faces = bend_faces(node.faces, bend, tol)
    if getattr(bend, 'closed', False):
        new.faces = drop_meeting_faces(new.faces)
    new.kids = [bend_tree(c, bend, tol) for c in node.kids]
    return new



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
# Any direction: the object is turned into its own frame (along, side, up), bent there, and turned back
# ---------------------------------------------------------------------------
class Frame:
    def __init__(self, a, s, u, vertical=False):
        self.a, self.s, self.u = a, s, u
        self.vertical = vertical
        self.key = tuple(round(c, 6) for c in a + s)

    def L(self, p):
        return (v_dot(p, self.a), v_dot(p, self.s), v_dot(p, self.u))

    def W(self, q):
        return v_add(v_add(v_mul(self.a, q[0]), v_mul(self.s, q[1])), v_mul(self.u, q[2]))


def axis_name(d):
    i = max(range(3), key=lambda k: abs(d[k]))
    return "%s%s (%s)" % ("+" if d[i] > 0 else "-", "XYZ"[i], ("red", "green", "blue")[i])


def make_frame(v, lo, hi, face_n=None, face=None):
    """Which way the object runs (a), and its side (s) and up (u), from the face picked or Along its."""
    if face_n is not None:
        # along the face's longest way: across it level, or up it
        n = v_norm(face_n)
        cands = []
        if abs(n[2]) < 0.9:
            cands.append(v_norm(v_cross((0.0, 0.0, 1.0), n)))
            cands.append(v_norm(v_sub((0.0, 0.0, 1.0), v_mul(n, n[2]))))
        else:
            cands += [v_norm(v_sub((1.0, 0.0, 0.0), v_mul(n, n[0]))), v_norm(v_sub((0.0, 1.0, 0.0), v_mul(n, n[1])))]
        pts = face or []

        def ext(d):
            if not pts:
                return 0.0
            ds = [v_dot(p, d) for p in pts]
            return max(ds) - min(ds)
        fw = v.get('face_way', 'auto')
        if abs(n[2]) < 0.9 and fw == 'level':
            a = cands[0]
        elif abs(n[2]) < 0.9 and fw == 'up':
            a = cands[1]
        else:
            a = max(cands, key=ext)
        if a[0] + a[1] + a[2] < 0:
            a = v_mul(a, -1.0)
    else:
        ax = v.get('axis', 'auto')
        if ax == 'z':
            a = (0.0, 0.0, 1.0)
        elif ax == 'y' or (ax == 'auto' and (hi[1] - lo[1]) > (hi[0] - lo[0])):
            a = (0.0, 1.0, 0.0)
        else:
            a = (1.0, 0.0, 0.0)
    vertical = abs(a[2]) > 0.9
    if not vertical:
        u = v_norm(v_sub((0.0, 0.0, 1.0), v_mul(a, a[2])))
    else:
        u = v_norm(v_sub((1.0, 0.0, 0.0), v_mul(a, a[0])))
    s_ = v_cross(u, a)
    return Frame(a, s_, u, vertical)


def map_tree(node, fn):
    new = Node(node.name)
    new.src = node.src
    new.faces = [([fn(p) for p in f], [[fn(p) for p in h] for h in hs], at) for f, hs, at in node.faces]
    new.kids = [map_tree(c, fn) for c in node.kids]
    return new


def local_of(st, fr):
    """The selection turned into the frame (kept, so moving a slider doesn't redo it)."""
    cache = st.setdefault('local', {})
    if fr.key not in cache:
        lt = [map_tree(t, fr.L) for t in st['trees']]
        pts = [p for t in lt for p in all_points(t)]
        lo = tuple(min(p[i] for p in pts) for i in range(3))
        hi = tuple(max(p[i] for p in pts) for i in range(3))
        cache.clear()
        cache[fr.key] = (lt, lo, hi)
    return cache[fr.key]


def curve_values(v, st, fr=None):
    """The settings as the bend inside the frame sees them."""
    v2 = dict(v, axis='x')
    if st.get('face') is not None and fr is not None:
        # the face picked is the one pulled: Out = it comes towards its own side, In = away
        nl = fr.L(st['face_n'])
        nl = (0.0, nl[1], nl[2])
        out = v.get('way', 'left') in ('left', 'up')
        sg = 1.0 if out else -1.0
        hold = v.get('hold', 'middle')
        if hold == 'middle':
            v2['keep'] = 'ends'                       # the ends stay, the middle comes out
            sg = -sg
        v2['dir_vec'] = v_mul(nl, sg)
    return v2


def frame_for(v, st):
    return make_frame(v, st['lo'], st['hi'], st.get('face_n'), st.get('face'))


# ---------------------------------------------------------------------------
# Picking the face to bend from, by clicking on it
# ---------------------------------------------------------------------------
def face_table(trees):
    """Every face of the selection, ready to find which one the mouse is on: [(points, holes, normal, d)]."""
    out = []

    def walk(n):
        for f, hs, _a in n.faces:
            nn = _newell(f)
            L = v_len(nn)
            if L < 1e-18:
                continue
            nn = v_mul(nn, 1.0 / L)
            out.append((f, hs, nn, v_dot(nn, f[0])))
        for k in n.kids:
            walk(k)
    for t in trees:
        walk(t)
    return out


def face_at(table, p, tol):
    """The face the point p lies on (the nearest, if it's within tol of its plane and inside it)."""
    best = None
    for f, hs, nn, d in table:
        dist = abs(v_dot(nn, p) - d)
        if dist > tol or (best is not None and dist >= best[0]):
            continue
        ax = max(range(3), key=lambda i: abs(nn[i]))
        k0, k1 = [i for i in range(3) if i != ax]

        def inside(poly):
            c = False
            n = len(poly)
            for i in range(n):
                x1, y1 = poly[i][k0], poly[i][k1]
                x2, y2 = poly[(i + 1) % n][k0], poly[(i + 1) % n][k1]
                if (y1 > p[k1]) != (y2 > p[k1]) and p[k0] < x1 + (p[k1] - y1) * (x2 - x1) / ((y2 - y1) or 1e-30):
                    c = not c
            return c
        if inside(f) and not any(inside(h) for h in hs):
            best = (dist, f, nn)
    return (best[1], best[2]) if best else None


def _in_face(p, f, hs, nn):
    ax = max(range(3), key=lambda i: abs(nn[i]))
    k0, k1 = [i for i in range(3) if i != ax]

    def inside(poly):
        c = False
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i][k0], poly[i][k1]
            x2, y2 = poly[(i + 1) % n][k0], poly[(i + 1) % n][k1]
            if (y1 > p[k1]) != (y2 > p[k1]) and p[k0] < x1 + (p[k1] - y1) * (x2 - x1) / ((y2 - y1) or 1e-30):
                c = not c
        return c
    return inside(f) and not any(inside(h) for h in hs)


def face_on_sight(table, eye, d):
    """The first face (facing you) that your line of sight from eye, the way d, goes through."""
    best = None
    for f, hs, nn, dd in table:
        den = v_dot(nn, d)
        if den >= -1e-12:
            continue                                  # edge on, or facing away from you
        t = (dd - v_dot(nn, eye)) / den
        if t <= 0 or (best is not None and t >= best[0]):
            continue
        q = v_add(eye, v_mul(d, t))
        if _in_face(q, f, hs, nn):
            best = (t, f, nn)
    return (best[1], best[2]) if best else None


def make_face_tool(dlg, st, picked, stop):
    """Click on the face of the object to bend from; it lights up under the mouse."""
    from PySide6.QtCore import Qt as _Qt
    table = face_table(st['trees'])
    size = max(st['hi'][i] - st['lo'][i] for i in range(3)) or 1.0
    ps = {'face': None}

    class _FaceTool(Tool):
        name = "Bend - pick the face"
        shortcut = None
        uses_snap = False
        wireframe_color = (0.86, 0.08, 0.08, 1.0)

        def on_activate(self, viewport):
            pass

        def on_deactivate(self, viewport):
            pass

        def on_hover(self, ctx):
            try:
                w = ctx.world
                p = (w.x(), w.y(), w.z())
                e = _eye_of(ctx.viewport)
                hit = None
                if e is not None and v_len(v_sub(p, e)) > 1e-9:
                    # along your line of sight through the mouse: the first face it meets
                    hit = face_on_sight(table, e, v_norm(v_sub(p, e)))
                if hit is None:
                    hit = face_at(table, p, size * 2e-3)
                ps['face'] = hit
                ctx.viewport.update()
            except Exception:
                pass

        def on_click(self, ctx):
            self.on_hover(ctx)
            if ps['face'] is not None:
                picked(ps['face'][0], ps['face'][1])
            else:
                dlg.lbl.setText("That's not on the object you're bending - click one of its faces.")

        def on_key(self, viewport, key, modifiers):
            if key == _Qt.Key_Escape:
                stop()
                return True
            return False

        def status_clause(self):
            return "Click the face you want to pull on (it lights up red). Esc stops."

        def rubber_band_lines(self):
            if ps['face'] is None:
                return []
            f, nn = ps['face']
            lift = v_mul(nn, size * 1e-3)                # just in front of the face, so it shows
            pts = [v_add(q, lift) for q in f]
            out = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
            c = v_mul(tuple(sum(q[i] for q in pts) for i in range(3)), 1.0 / len(pts))
            out += [(c, q) for q in pts]
            return [(QVector3D(*a), QVector3D(*b)) for a, b in out]
    return _FaceTool()


# ---------------------------------------------------------------------------
# Pulling with the mouse: the middle is pulled out by a distance, the ends stay put
# ---------------------------------------------------------------------------
def _bulge_ratio(t, hold='middle'):
    """How far the moving point stands out, per unit length, for a bend of t radians."""
    if hold in ('start', 'end'):
        return (1.0 - math.cos(t)) / t            # the free end, the other held
    return (1.0 - math.cos(t / 2.0)) / t          # the middle, both ends held


def _theta_for_bulge(ratio, hold='middle'):
    """The angle that makes the moving point stand out ratio x the length."""
    f = lambda t: _bulge_ratio(t, hold)
    top = max((math.radians(a) for a in range(10, 340)), key=f)
    if ratio >= f(top):
        return top
    a, b = 1e-9, top
    for _ in range(80):
        m = (a + b) / 2.0
        if f(m) < ratio:
            a = m
        else:
            b = m
    return (a + b) / 2.0


def pull_frame(lo, hi, v):
    """Where the arrow sits (the object's middle) and which way it points."""
    k, u0, u1, w0, zb = frame_of(lo, hi, v.get('axis', 'auto'))
    along, left = _dir_vectors(k)
    p = [0.0, 0.0, 0.0]
    p[k] = {'start': u1, 'end': u0}.get(v.get('hold', 'middle'), (u0 + u1) / 2.0)     # the point that moves
    p[1 - k] = w0
    side = v.get('way', 'left') in ('left', 'right')
    if side:
        p[2] = hi[2]
        n = left
        half = (hi[1 - k] - lo[1 - k]) / 2.0
    else:
        p[2] = hi[2]
        n = (0.0, 0.0, 1.0)
        half = 0.0
    fixed = None
    if v.get('hold') in ('start', 'end'):
        q = list(p)
        q[k] = u0 if v.get('hold') == 'start' else u1
        fixed = tuple(q)
    return dict(k=k, L=u1 - u0, mid=tuple(p), n=n, half=half, side=side, hold=v.get('hold', 'middle'),
                fixed=fixed)


def pull_values(lo, hi, v, bulge):
    """The window's settings for a pull of 'bulge' (metres, + = the way the arrow points)."""
    fr = pull_frame(lo, hi, v)
    if abs(bulge) < fr['L'] * 1e-4:
        return None
    th = _theta_for_bulge(abs(bulge) / fr['L'])
    if fr['side']:
        way = 'right' if bulge > 0 else 'left'       # pulled to the left = curving round to the right
    else:
        way = 'up' if bulge > 0 else 'down'
    return dict(v, mode='curve', way=way, set_by='angle', angle=math.degrees(th), keep='ends')


def outline_lines(lo, hi, bend, most=60):
    """The box round the object, bent: its four long edges and some cross pieces."""
    k = bend.k
    u0, u1 = lo[k], hi[k]

    def P(u, w, z):
        q = [0.0, 0.0, 0.0]
        q[k], q[1 - k], q[2] = u, w, z
        return tuple(q)
    ws = (lo[1 - k], hi[1 - k])
    zs = (lo[2], hi[2])
    us = [min(max(x, u0), u1) for x in bend.s]
    out = []
    for w in ws:
        for z in zs:
            pts = [bend.map(P(u, w, z)) for u in us]
            out += list(zip(pts[:-1], pts[1:]))
    step = max(1, (len(us) - 1) // 8)
    for i in list(range(0, len(us), step)) + [len(us) - 1]:
        c = [bend.map(P(us[i], w, z)) for w, z in ((ws[0], zs[0]), (ws[1], zs[0]), (ws[1], zs[1]), (ws[0], zs[1]))]
        out += [(c[j], c[(j + 1) % 4]) for j in range(4)]
    return out


def arrow_lines(a, b, up):
    """A line from a to b with an arrow head at b."""
    d = v_sub(b, a)
    L = v_len(d)
    if L < 1e-12:
        return []
    d = v_mul(d, 1.0 / L)
    sd = v_cross(d, up)
    if v_len(sd) < 1e-9:
        sd = v_cross(d, (1.0, 0.0, 0.0))
    sd = v_norm(sd)
    h = L * 0.18
    back = v_sub(b, v_mul(d, h))
    return [(a, b), (b, v_add(back, v_mul(sd, h * 0.6))), (b, v_sub(back, v_mul(sd, h * 0.6)))]


def _eye_of(viewport):
    try:
        cam = viewport.camera
        e = cam.eye() if callable(getattr(cam, 'eye', None)) else cam.eye
        return (float(e.x()), float(e.y()), float(e.z())) if hasattr(e, 'x') else tuple(float(c) for c in e[:3])
    except Exception:
        return None


def _ray_seg_dist(o, d, a, b):
    """Closest distance between a ray (o, unit d) and the segment a-b, and how far along the ray."""
    u = v_sub(b, a)
    w0 = v_sub(o, a)
    A, B, C = v_dot(d, d), v_dot(d, u), v_dot(u, u)
    D, E = v_dot(d, w0), v_dot(u, w0)
    den = A * C - B * B
    if den < 1e-18:
        sc, tc = 0.0, (E / C if C > 1e-18 else 0.0)
    else:
        sc = (B * E - C * D) / den
        tc = (A * E - B * D) / den
    tc = max(0.0, min(1.0, tc))
    sc = max(0.0, v_dot(v_sub(v_add(a, v_mul(u, tc)), o), d))
    return v_len(v_sub(v_add(o, v_mul(d, sc)), v_add(a, v_mul(u, tc)))), sc


def make_pull_tool(dlg, st, finish, stop, frame=None, v_in=None, lo_in=None, hi_in=None, face_n=None):
    """The 'pull with the mouse' tool for the 3D view (made here, so it gets no menu entry of its own):
    a red arrow out from the middle of the object - press on it, hold and move."""
    from PySide6.QtCore import Qt as _Qt, QObject, QEvent

    def kint(k):
        for get in (lambda: int(k), lambda: int(k.value)):
            try:
                return get()
            except Exception:
                pass
        return None
    keys = {kint(getattr(_Qt, 'Key_%d' % i)): str(i) for i in range(10)}
    keys[kint(_Qt.Key_Period)] = '.'
    keys[kint(_Qt.Key_Minus)] = '-'
    v0 = v_in if v_in is not None else dlg.values()
    lo, hi = (lo_in, hi_in) if lo_in is not None else (st['lo'], st['hi'])
    FW = frame.W if frame is not None else (lambda q: q)
    FL = frame.L if frame is not None else (lambda q: q)
    fr = pull_frame(lo, hi, dict(v0, axis='x'))
    # the point that moves: the middle of the cross-section, at the middle or the free end
    u_mv = {'start': hi[0], 'end': lo[0]}.get(fr['hold'], (lo[0] + hi[0]) / 2.0)
    mv_local = (u_mv, (lo[1] + hi[1]) / 2.0, (lo[2] + hi[2]) / 2.0)
    fr['mid'] = FW(mv_local)
    aW = FW((1.0, 0.0, 0.0))                         # the way the object runs, in the model
    if fr.get('fixed') is not None:
        fx = list(mv_local)
        fx[0] = lo[0] if fr['hold'] == 'start' else hi[0]
        fr['fixed'] = FW(tuple(fx))
    fr['n'] = FW(fr['n'])

    def facing_you():
        """The arrow's way: towards you, square to the way the object runs."""
        e = _eye_of(ps.get('vp')) if ps.get('vp') is not None else None
        if e is None:
            return None
        d = v_sub(e, fr['mid'])
        d = v_sub(d, v_mul(aW, v_dot(d, aW)))
        if v_len(d) < 1e-9:
            return None
        return v_norm(d)
    n0 = fr['n']
    ps = {'ang': 0.0, 'typed': '', 'bend': None, 'info': None, 'drag': None, 'ray': None, 'n': n0,
          'filter': None, 'vp': None, 'over': False}
    MAX_ANG = 360.0
    upv = aW

    def snapped(d):
        """2.9: the side of the object nearest the way you're looking from - so the arrow comes square out of a
        face and stays on it when you turn the view (it used to swing round to follow the view)."""
        if d is None:
            return None
        o = FW((0.0, 0.0, 0.0))
        best, side = None, None
        for q in ((0.0, 1.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0), (0.0, 0.0, -1.0)):
            w = v_sub(FW(q), o)
            if v_len(w) < 1e-12:
                continue
            w = v_norm(w)
            if best is None or v_dot(w, d) > v_dot(best, d):
                best = w
            if abs(w[2]) < 0.5 and (side is None or v_dot(w, d) > v_dot(side, d)):
                side = w
        # the usual view looks down a bit: take the side facing you unless you're looking nearly
        # straight down (or up) on it - 2.10: (3.0) it picked the top from an ordinary view after an undo
        if best is not None and abs(best[2]) >= 0.5 and side is not None and abs(d[2]) < 0.87:
            return side
        return best or d

    def set_facing():
        """Points the arrow out of the side facing you - once, when you start; then it stays put."""
        nonlocal n0
        f = v_norm(face_n) if face_n is not None else snapped(facing_you())
        if f is not None:
            n0 = f
            ps['n'] = f
            nl = FL(f)
            ps['nl'] = (0.0, nl[1], nl[2])
            ps['half'] = abs(nl[1]) * (hi[1] - lo[1]) / 2.0 + abs(nl[2]) * (hi[2] - lo[2]) / 2.0

    # past this angle, pulling further doesn't bring the moving point out any more (the ends come round
    # behind): from there on, every bit more pulled turns it further, a quarter of its length more = right round
    t_peak = max((math.radians(a_ / 4.0) for a_ in range(40, 1440)), key=lambda t: _bulge_ratio(t, fr['hold']))
    b_peak = fr['L'] * _bulge_ratio(t_peak, fr['hold'])
    a_peak = math.degrees(t_peak)
    more = fr['L'] * 0.25

    def ang_from_bulge(bulge):
        if abs(bulge) < fr['L'] * 1e-4:
            return 0.0
        if abs(bulge) >= b_peak:
            a = a_peak + (abs(bulge) - b_peak) / more * (MAX_ANG - a_peak)
        else:
            a = math.degrees(_theta_for_bulge(abs(bulge) / fr['L'], fr['hold']))
        return math.copysign(min(a, MAX_ANG), bulge)

    def bulge_now():
        t = math.radians(abs(ps['ang']))
        if t < 1e-9:
            return 0.0
        if abs(ps['ang']) > a_peak:
            return math.copysign(b_peak + (abs(ps['ang']) - a_peak) / (MAX_ANG - a_peak) * more, ps['ang'])
        return math.copysign(fr['L'] * _bulge_ratio(t, fr['hold']), ps['ang'])

    def mods():
        try:
            from PySide6.QtWidgets import QApplication
            m = QApplication.keyboardModifiers()
            return bool(m & _Qt.ShiftModifier), bool(m & _Qt.ControlModifier)
        except Exception:
            return False, False

    def set_ang(a, snap=True):
        if snap:
            sh, ct = mods()
            st_ = 0.1 if sh else (5.0 if ct else 1.0)
            a = round(a / st_) * st_
        top_ = MAX_ANG
        h_ = ps.get('half') or (fr['half'] if fr['side'] else (hi[2] - lo[2]) / 2.0)
        if h_ and h_ > 1e-12:
            top_ = min(MAX_ANG, math.degrees(fr['L'] / (h_ * 1.02)) * 0.98)     # not so tight it folds
        ps['ang'] = max(-top_, min(top_, a))
        update_bend()

    def update_bend():
        a = ps['ang']
        if abs(a) < 1e-6:
            ps['bend'], ps['info'] = None, None
        else:
            if fr['side']:
                way = 'right' if a > 0 else 'left'       # pulled to the left = curving round to the right
            else:
                way = 'up' if a > 0 else 'down'
            if fr['hold'] in ('start', 'end'):
                # an end pulled: the curve turns towards the pull (a pulled middle bows the other way round)
                way = {'left': 'right', 'right': 'left'}.get(way, way)
            vv = dict(v0, mode='curve', way=way, set_by='angle', angle=abs(a), keep='ends')
            if ps.get('nl') is not None:
                # bend the way the arrow points: an end follows it; a middle bows out along it
                sg = 1.0 if a > 0 else -1.0
                if fr['hold'] == 'middle':
                    sg = -sg
                vv['dir_vec'] = v_mul(ps['nl'], sg)
            try:
                ps['bend'], ps['info'] = curve_bend(lo, hi, vv)
                ps['v'] = vv
            except Exception:
                ps['bend'] = None
        try:
            dlg.lbl.setText(status())
        except Exception:
            pass

    def status():
        if ps['info']:
            txt = "Bending %.1f\u00b0 - radius %.0f mm, %s out %.0f mm. " % (
                ps['info']['angle'], ps['info']['radius'], "middle" if fr['hold'] == 'middle' else "end",
                abs(bulge_now()) / SCALE)
        else:
            txt = ""
        if ps['typed']:
            txt += "[typed %s mm - Enter] " % ps['typed']
        if ps['drag'] is not None:
            return txt + "Move the mouse - let go when it looks right. Shift = fine, Ctrl = 5\u00b0 steps."
        return txt + "Press on the red arrow, hold and move. Enter (or Bend it) makes it, Esc stops."

    # where the arrow is: out from the middle, on the side facing you, its size fitting the view
    def arrow():
        mid = fr['mid']
        e = _eye_of(ps['vp']) if ps['vp'] is not None else None
        dist = v_len(v_sub(e, mid)) if e is not None else fr['L']
        if ps.get('nl') is None and ps['drag'] is None and abs(ps['ang']) < 1e-9:
            set_facing()
        if ps.get('nl') is not None:
            start = v_add(mid, v_mul(ps['n'], ps['half']))
        elif fr['side'] or abs(n0[2]) < 0.9:
            n = n0
            if e is not None and v_dot(v_sub(e, mid), n0) < 0:
                n = v_mul(n0, -1.0)                   # the side facing you
            ps['n'] = n
            start = v_add(mid, v_mul(n, fr['half']))
        else:
            ps['n'] = n0
            start = mid
        size = max(0.08 * dist, 1e-4)
        b = bulge_now() * v_dot(ps['n'], n0)            # how far the middle has moved towards the arrow
        a0 = v_add(start, v_mul(ps['n'], b + 0.25 * size))
        a1 = v_add(a0, v_mul(ps['n'], size))
        return a0, a1, size

    def arrow_lines_thick(a0, a1, size):
        d = v_norm(v_sub(a1, a0))
        sd = v_cross(d, upv)
        if v_len(sd) < 1e-9:
            sd = v_cross(d, (1.0, 0.0, 0.0))
        sd = v_norm(sd)
        up2 = v_norm(v_cross(sd, d))
        out = []
        r = size * 0.04
        for k in range(8):                            # a round shaft of lines
            ang = k * math.pi / 4
            off = v_add(v_mul(sd, r * math.cos(ang)), v_mul(up2, r * math.sin(ang)))
            out.append((v_add(a0, off), v_add(v_sub(a1, v_mul(d, size * 0.3)), off)))
        base = v_sub(a1, v_mul(d, size * 0.35))
        for k in range(16):                           # a cone for the head
            ang = k * math.pi / 8
            rim = v_add(base, v_add(v_mul(sd, size * 0.16 * math.cos(ang)), v_mul(up2, size * 0.16 * math.sin(ang))))
            out.append((rim, a1))
            ang2 = (k + 1) * math.pi / 8
            rim2 = v_add(base, v_add(v_mul(sd, size * 0.16 * math.cos(ang2)), v_mul(up2, size * 0.16 * math.sin(ang2))))
            out.append((rim, rim2))
        return out

    def on_arrow():
        if ps['ray'] is None:
            return False
        o, d = ps['ray']
        a0, a1, size = arrow()
        dist, _s = _ray_seg_dist(o, d, a0, a1)
        return dist <= size * 0.3

    def along_arrow(sx, sy, world):
        """How far along the arrow's line the mouse is (metres from the middle)."""
        vp = ps['vp']
        proj = getattr(vp, "_project_to_lock_line", None) if vp is not None else None
        if proj is not None:
            try:
                q = proj(QVector3D(*fr['mid']), QVector3D(*ps['n']), sx, sy)
                return v_dot(v_sub((q.x(), q.y(), q.z()), fr['mid']), ps['n'])
            except Exception:
                pass
        if ps['ray'] is not None:
            o, d = ps['ray']
            # the closest point on the arrow's line to the mouse's line of sight
            far = v_add(fr['mid'], v_mul(ps['n'], 1000.0))
            near = v_sub(fr['mid'], v_mul(ps['n'], 1000.0))
            u = v_sub(far, near)
            w0 = v_sub(o, near)
            A, B, C = v_dot(d, d), v_dot(d, u), v_dot(u, u)
            D, E = v_dot(d, w0), v_dot(u, w0)
            den = A * C - B * B
            if den > 1e-18:
                tc = (A * E - B * D) / den
                return v_dot(v_sub(v_add(near, v_mul(u, tc)), fr['mid']), ps['n'])
        return v_dot(v_sub(world, fr['mid']), ps['n'])

    def grab():
        ps['drag'] = (ps['along'], bulge_now() * v_dot(ps['n'], n0))
        update_bend()

    def let_go():
        ps['drag'] = None
        update_bend()

    class _Mouse(QObject):
        """Watches the 3D view's mouse button: pressing on the arrow grabs it (the view doesn't turn)."""
        def eventFilter(self, obj, ev):
            try:
                t = ev.type()
                if t == QEvent.Type.MouseButtonPress and ev.button() == _Qt.LeftButton:
                    if on_arrow():
                        grab()
                        ps['pressed'] = True
                        return True
                elif t == QEvent.Type.MouseButtonRelease and ev.button() == _Qt.LeftButton:
                    if ps.get('pressed'):
                        ps['pressed'] = False
                        let_go()
                        try:
                            obj.update()
                        except Exception:
                            pass
                        return True
                elif t == QEvent.Type.MouseButtonDblClick and ps.get('pressed') is not None and on_arrow():
                    return True
            except Exception:
                pass
            return False

    class _PullTool(Tool):
        name = "Bend - pull with the mouse"
        shortcut = None
        uses_snap = False
        wireframe_color = (0.86, 0.08, 0.08, 1.0)

        def on_activate(self, viewport):
            ps['vp'] = viewport
            set_facing()
            try:
                f = _Mouse(viewport)
                viewport.installEventFilter(f)
                ps['filter'] = f
            except Exception:
                ps['filter'] = None
            update_bend()

        def on_deactivate(self, viewport):
            f = ps.get('filter')
            if f is not None:
                try:
                    (ps['vp'] or viewport).removeEventFilter(f)
                except Exception:
                    pass
                ps['filter'] = None
            dlg.pulled = None

        def on_hover(self, ctx):
            try:
                vp = ctx.viewport
                ps['vp'] = vp
                sx, sy = ctx.screen.x(), ctx.screen.y()
                w = ctx.world
                world = (w.x(), w.y(), w.z())
                e = _eye_of(vp)
                if e is not None and v_len(v_sub(world, e)) > 1e-9:
                    ps['ray'] = (e, v_norm(v_sub(world, e)))
                ps['along'] = along_arrow(sx, sy, world)
                if ps['drag'] is not None:
                    g0, b0 = ps['drag']
                    b = b0 + (ps['along'] - g0)
                    ps['typed'] = ''
                    set_ang(ang_from_bulge(b * v_dot(ps['n'], n0)))
                over = on_arrow()
                if over != ps['over']:
                    ps['over'] = over
                    try:
                        vp.setCursor(_Qt.OpenHandCursor if over else _Qt.ArrowCursor)
                    except Exception:
                        pass
                vp.update()
            except Exception:
                pass

        def on_click(self, ctx):
            # if the view sends clicks here instead of letting the arrow be held: click to pick it up,
            # move, click again to put it down
            try:
                self.on_hover(ctx)
            except Exception:
                pass
            if ps['drag'] is not None:
                let_go()
            elif on_arrow():
                grab()
            ctx.viewport.update()

        def on_key(self, viewport, key, modifiers):
            if key == _Qt.Key_Escape:
                if ps['typed']:
                    ps['typed'] = ''
                    update_bend()
                elif ps['drag'] is not None:
                    let_go()
                else:
                    stop()
                viewport.update()
                return True
            if key in (_Qt.Key_Return, _Qt.Key_Enter):
                if ps['bend'] is not None:
                    finish(ps['v'])
                return True
            if ps.get('nl') is None and ps['drag'] is None and abs(ps['ang']) < 1e-9:
                ps['vp'] = viewport
                set_facing()
            nudge = {kint(_Qt.Key_Up): 1, kint(_Qt.Key_Right): 1, kint(_Qt.Key_Down): -1,
                     kint(_Qt.Key_Left): -1}.get(kint(key))
            if nudge is not None:
                sh, _ct = mods()
                st_ = 0.1 if sh else 1.0
                # Up = towards the arrow (pull), Down = away (push) - through nothing and out the other way
                a = ps['ang'] + nudge * st_
                set_ang(round(a / st_) * st_, snap=False)
                viewport.update()
                return True
            if key == _Qt.Key_Backspace:
                ps['typed'] = ps['typed'][:-1]
            else:
                ch = keys.get(kint(key))
                if ch is None:
                    return False
                ps['typed'] += ch
            try:
                mm = float(ps['typed'])
                sgn = 1.0 if ps['ang'] >= 0 else -1.0
                if ps['typed'][:1] == '-':
                    sgn = 1.0
                set_ang(ang_from_bulge(sgn * mm * SCALE), snap=False)
            except ValueError:
                update_bend()
            viewport.update()
            return True

        def status_clause(self):
            return status()

        def rubber_band_lines(self):
            try:
                out = []
                if ps['bend'] is not None:
                    out += [(FW(a), FW(b)) for a, b in outline_lines(lo, hi, ps['bend'])]
                a0, a1, size = arrow()
                out += arrow_lines_thick(a0, a1, size)
                if fr.get('fixed') is not None:
                    # a small square on the end that stays put
                    c_ = fr['fixed']
                    r_ = size * 0.12
                    sq = [v_add(c_, v_add(v_mul(ps['n'], x_ * r_), v_mul(upv, z_ * r_))) for x_, z_ in
                          ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    out += [(sq[j], sq[(j + 1) % 4]) for j in range(4)] + [(sq[0], sq[2]), (sq[1], sq[3])]
                return [(QVector3D(*a), QVector3D(*b)) for a, b in out]
            except Exception:
                return []

    dlg.pulled = lambda: (ps['v'], frame) if ps['bend'] is not None else None
    return _PullTool()


def _command_base():
    try:
        from core.history import Command
        return Command
    except Exception:
        return object


class PutIn(_command_base()):
    """The bent copy, and the hiding of the original, as ONE step in IngeTrazo's undo list - so
    Ctrl+Z takes the bent copy away and shows the original again, and Ctrl+Y puts it back."""
    keeps_paint = False
    keeps_groups = True

    def __init__(self, build, hide):
        self.build, self.hide = build, list(hide)
        self.groups = None
        self.hidden = []

    def do(self, scene):
        if self.groups is None:
            self.groups = list(self.build(scene) or [])
        else:
            for g in self.groups:
                if g not in scene.groups:
                    scene.groups.append(g)
        self.hidden = []
        for e in self.hide:
            try:
                if not getattr(e, 'hidden', False):
                    e.hidden = True
                    self.hidden.append(e)
            except Exception:
                pass
        try:
            scene.version += 1
        except Exception:
            pass

    def undo(self, scene):
        for g in self.groups or []:
            try:
                if g in scene.groups:
                    scene.groups.remove(g)
                scene.selection.discard(g)
            except Exception:
                pass
        for e in self.hidden:
            try:
                e.hidden = False
            except Exception:
                pass
        try:
            scene.version += 1
        except Exception:
            pass


def history_step(viewport, which, dlg=None):
    """Ctrl+Z / Ctrl+Y pressed while the Bend window is in front: passed on to IngeTrazo's own undo."""
    try:
        getattr(viewport.history, which)()
    except Exception as e:
        if dlg is not None:
            dlg.what.setText("Couldn't %s: %s" % ("undo" if which == 'undo' else "redo", e))
        return
    for f in ('notify_scene_changed', 'update'):
        try:
            getattr(viewport, f)()
        except Exception:
            pass
    if dlg is not None:
        dlg.what.setText("Undone (Ctrl+Y puts it back)." if which == 'undo' else "Put back.")


# ---------------------------------------------------------------------------
# Settings kept between goes
# ---------------------------------------------------------------------------
def _settings_path():
    return os.path.join(os.path.expanduser("~"), ".ingetrazo_bend.json")


def _ui_settings():
    try:
        with open(_settings_path(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _ui_settings_save(**kw):
    d = _ui_settings()
    d.update(kw)
    try:
        with open(_settings_path(), "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# The window
# ---------------------------------------------------------------------------
EDDY_TIPS = {
    'Round a curve': "Bends it round part of a circle: give the angle it turns through, or the radius.",
    'Along the line I picked': "The object follows the line you selected with it, from one end to the other.",
    'Bends': "Sideways bends it round in plan (a curved wall, a viaduct on a curve). Up bends it into a hump "
             "(a hump-backed bridge), down into a dip.",
    'Set by': "Give the angle it turns through (90 = a quarter circle), or the radius of the curve.",
    'Angle': "How far round it turns, in degrees. 90 = a quarter circle, 180 = a half circle, 360 = right round "
             "into a ring (the two ends meet).",
    'Radius': "The radius of the curve, to the middle of the object - 117 mm for an N-scale track curve, say.",
    'Radius is in': "mm as drawn - or, if your model is drawn full size and you measured the curve on your "
                    "layout, pick your scale (N 1:148, say) and type the layout's radius.",
    'Bends along the face': "Which way along the face you picked it bends: its longest way, level across it, or up "
                            "it. The window below says how long that is and how thick the object is the way it bends.",
    'Hold still': "Which part stays where it is. The middle: both ends swing round. An end: that end stays put "
                  "and the rest curves away from it - like bending a viaduct off the end of a straight one. "
                  "Start end = the end at the lowest X (or Y); far end = the highest.",
    'Along its': "Which way along the object it bends. Worked out = its longest way.",
    'Smoothness (degrees per section)': "The bend is made of straight sections, each turning this much. "
                                        "Smaller = smoother (and more faces). 3 is smooth; 1 for close-ups.",
    'Stretch it to the length of the line': "Ticked: the object is stretched (or squeezed) so it runs the "
                                            "whole length of the line. Unticked: it keeps its own length.",
    "Round off the line's corners": "Makes a smooth curve through the line's points, so a line drawn with "
                                    "sharp corners still gives a smooth bend.",
    'Hide the original': "The original is kept (hidden), so you can go back to it. Untick to leave it showing.",
    'Bend it': "Makes the bent copy, in a new group.",
    'Pick the face': "Click this, then click the face of your object you want to pull on - the side facing you. "
                     "It lights up red under the mouse. Pull with the mouse puts the red arrow on that face: pull it "
                     "towards you and the object bows out, push and it bows in. It bends along the face's longest "
                     "way; Hold still says what stays put.",
    'Forget the face': "Stop bending from the face you picked - back to Hold still and Along its.",
    'Pull with the mouse': "A red arrow stands out from the middle of what you picked, facing you. Press on it, "
                           "hold and move: it bends as you go (Bends says sideways or up/down). Let go and grab it "
                           "again to adjust. Enter or Bend it makes it; the ends stay where they are. Esc stops.",
}


class BendDialog(QDialog):
    def __init__(self, cur, info, has_line, parent=None):
        super().__init__(parent)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.has_line = has_line
        lay = QVBoxLayout(self)
        what = QLabel(info)
        what.setWordWrap(True)
        lay.addWidget(what)
        self.what = what
        row = QHBoxLayout()
        self.rb_curve = QRadioButton("Round a curve")
        self.rb_line = QRadioButton("Along the line I picked")
        grp = QButtonGroup(self)
        grp.addButton(self.rb_curve)
        grp.addButton(self.rb_line)
        row.addWidget(self.rb_curve)
        row.addWidget(self.rb_line)
        row.addStretch(1)
        lay.addLayout(row)
        fl = QFormLayout()
        self.cb_way = QComboBox()
        for t, d in BEND_WAYS:
            self.cb_way.addItem(t, d)
        fl.addRow(QLabel("Bends"), self.cb_way)
        self.cb_set = QComboBox()
        for t, d in SET_BY:
            self.cb_set.addItem(t, d)
        fl.addRow(QLabel("Set by"), self.cb_set)
        self.sp_angle = QDoubleSpinBox()
        self.sp_angle.setRange(0.1, 360.0)
        self.sp_angle.setDecimals(1)
        self.sp_angle.setSuffix(" °")
        fl.addRow(QLabel("Angle"), self.sp_angle)
        self.sp_rad = QDoubleSpinBox()
        self.sp_rad.setRange(0.01, 100000000.0)
        self.sp_rad.setDecimals(2)
        self.sp_rad.setSuffix(" mm")
        fl.addRow(QLabel("Radius"), self.sp_rad)
        self.cb_scale = QComboBox()
        for t, d in MODEL_SCALES:
            self.cb_scale.addItem(t, d)
        fl.addRow(QLabel("Radius is in"), self.cb_scale)
        self.ck_stretch = QCheckBox("Stretch it to the length of the line")
        fl.addRow(self.ck_stretch)
        self.ck_round = QCheckBox("Round off the line's corners")
        fl.addRow(self.ck_round)
        self.cb_fway = QComboBox()
        for t, d in FACE_WAYS:
            self.cb_fway.addItem(t, d)
        fl.addRow(QLabel("Bends along the face"), self.cb_fway)
        self.cb_hold = QComboBox()
        for t, d in HOLDS:
            self.cb_hold.addItem(t, d)
        fl.addRow(QLabel("Hold still"), self.cb_hold)
        self.cb_axis = QComboBox()
        for t, d in AXES:
            self.cb_axis.addItem(t, d)
        fl.addRow(QLabel("Along its"), self.cb_axis)
        self.sp_step = QDoubleSpinBox()
        self.sp_step.setRange(0.2, 45.0)
        self.sp_step.setDecimals(1)
        fl.addRow(QLabel("Smoothness (degrees per section)"), self.sp_step)
        self.ck_hide = QCheckBox("Hide the original")
        fl.addRow(self.ck_hide)
        lay.addLayout(fl)
        self.form = fl
        self.lbl = QLabel("")
        self.lbl.setWordWrap(True)
        self.lbl.setStyleSheet("color: #6b5a48;")
        lay.addWidget(self.lbl)
        br = QHBoxLayout()
        self.b_go = QPushButton("Bend it")
        self.b_go.setDefault(True)
        self.b_pull = QPushButton("Pull with the mouse")
        self.b_pull.clicked.connect(lambda: getattr(self, 'on_pull', lambda: None)())
        self.b_face = QPushButton("Pick the face")
        self.b_face.clicked.connect(lambda: getattr(self, 'on_face', lambda: None)())
        self.b_noface = QPushButton("Forget the face")
        self.b_noface.clicked.connect(lambda: getattr(self, 'on_noface', lambda: None)())
        self.b_restart = QPushButton("Start again")
        self.b_restart.setToolTip("Picked the wrong thing? Forgets the face, puts away the arrow and clears what's "
                                  "selected, so you can start again from the beginning.")
        self.b_restart.clicked.connect(lambda: getattr(self, 'on_restart', lambda: None)())
        fr_row = QHBoxLayout()
        fr_row.addWidget(self.b_face)
        fr_row.addWidget(self.b_noface)
        fr_row.addStretch(1)
        fr_row.addWidget(self.b_restart)
        lay.addLayout(fr_row)
        b_close = QPushButton("Close")
        br.addWidget(self.b_pull)
        br.addStretch(1)
        br.addWidget(self.b_go)
        br.addWidget(b_close)
        lay.addLayout(br)
        self.b_go.clicked.connect(self.go)
        b_close.clicked.connect(self.close)
        vr = QHBoxLayout()                       # the videos: a quick one and the 17 examples
        for label, url, tip in (("\u25b6  Watch the video", VIDEO_URL, "The quick video (1\u00bd minutes)"),
                                ("\u25b6  17 examples", MORE_VIDEO_URL,
                                 "The full video: 17 things bent, from a park bench to a round tower")):
            b = QPushButton(label)
            b.setToolTip(tip)
            b.clicked.connect(lambda checked=False, u=url: _open_video(u))
            vr.addWidget(b)
        vr.addStretch(1)
        lay.addLayout(vr)
        self.set_values(cur)
        for w in (self.rb_curve, self.rb_line, self.ck_stretch, self.ck_round, self.ck_hide):
            w.toggled.connect(self.changed)
        for w in (self.cb_way, self.cb_set, self.cb_scale, self.cb_axis, self.cb_hold, self.cb_fway):
            w.currentIndexChanged.connect(self.changed)
        for w in (self.sp_angle, self.sp_rad, self.sp_step):
            w.valueChanged.connect(self.changed)
        self.changed()

    def go(self):
        f = getattr(self, 'on_go', None)
        if f is not None:
            f()

    def set_line(self, has_line):
        """A line has been selected (or unselected) while the window is open."""
        if has_line == self.has_line:
            return
        self.has_line = has_line
        if has_line:
            self.rb_line.setChecked(True)
        elif self.rb_line.isChecked():
            self.rb_curve.setChecked(True)
        self.changed()

    def set_values(self, d):
        line = d.get('mode') == 'line'
        (self.rb_line if line else self.rb_curve).setChecked(True)
        for cb, key in ((self.cb_way, 'way'), (self.cb_set, 'set_by'), (self.cb_axis, 'axis'), (self.cb_hold, 'hold'), (self.cb_fway, 'face_way')):
            i = cb.findData(d.get(key))
            if i >= 0:
                cb.setCurrentIndex(i)
        i = self.cb_scale.findData(float(d.get('scale', 1.0)))
        self.cb_scale.setCurrentIndex(max(0, i))
        self.sp_angle.setValue(float(d.get('angle', 90.0)))
        self.sp_rad.setValue(float(d.get('radius', 10000.0)))
        self.sp_step.setValue(float(d.get('step', 3.0)))
        self.ck_stretch.setChecked(bool(d.get('stretch', True)))
        self.ck_round.setChecked(bool(d.get('round_line', True)))
        self.ck_hide.setChecked(bool(d.get('hide', True)))

    def values(self):
        return dict(mode='line' if self.rb_line.isChecked() else 'curve', way=self.cb_way.currentData(),
                    set_by=self.cb_set.currentData(), angle=self.sp_angle.value(), radius=self.sp_rad.value(),
                    scale=float(self.cb_scale.currentData() or 1.0), axis=self.cb_axis.currentData(),
                    step=self.sp_step.value(), stretch=self.ck_stretch.isChecked(),
                    round_line=self.ck_round.isChecked(), hide=self.ck_hide.isChecked(),
                    hold=self.cb_hold.currentData() or 'middle',
                    face_way=self.cb_fway.currentData() or 'auto')

    def changed(self, *_a):
        v = self.values()
        curve = v['mode'] == 'curve'
        for w in (self.cb_way, self.cb_set):
            w.setEnabled(curve)
        self.sp_angle.setEnabled(curve and v['set_by'] == 'angle')
        self.sp_rad.setEnabled(curve and v['set_by'] == 'radius')
        self.cb_scale.setEnabled(curve and v['set_by'] == 'radius')
        self.ck_stretch.setEnabled(not curve)
        self.ck_round.setEnabled(not curve)
        self.sp_step.setEnabled(curve)
        self.b_pull.setVisible(curve)
        self.b_face.setVisible(curve)
        self.b_noface.setVisible(curve and bool(getattr(self, 'has_face', False)))
        # for something upright, or bent from a face: say which way each choice turns it
        try:
            labs = self.way_labels(v) if hasattr(self, 'way_labels') else None
        except Exception:
            labs = None
        if labs is None:
            labs = [t for t, _d in BEND_WAYS]
            if getattr(self, 'has_face', False) or v.get('hold', 'middle') != 'middle':
                labs[2:] = ["Up - the free end rises", "Down - the free end drops"]
        for i_, t_ in enumerate(labs):
            if self.cb_way.itemText(i_) != t_:
                self.cb_way.setItemText(i_, t_)
        face = bool(getattr(self, 'has_face', False))
        # only show what counts for the way you've picked
        try:
            for w in (self.cb_way, self.cb_set, self.sp_angle, self.sp_rad, self.cb_scale, self.sp_step, self.cb_hold):
                self.form.setRowVisible(w, curve)
            self.form.setRowVisible(self.cb_hold, curve)
            self.form.setRowVisible(self.cb_fway, curve and face)
            self.form.setRowVisible(self.cb_axis, not (curve and face))
            for w in (self.ck_stretch, self.ck_round):
                self.form.setRowVisible(w, not curve)
            for w in (self.sp_angle,):
                self.form.setRowVisible(w, curve and v['set_by'] == 'angle')
            for w in (self.sp_rad, self.cb_scale):
                self.form.setRowVisible(w, curve and v['set_by'] == 'radius')
            self.adjustSize()
        except Exception:
            pass
        try:
            self.lbl.setText(self.tool_info(v) if hasattr(self, 'tool_info') else "")
        except Exception:
            self.lbl.setText("")
        if not curve and not self.has_line:
            self.lbl.setText("Now pick the line too: hold Shift and click the line you've drawn in your model "
                             "(keep the object selected).")
        try:
            self.b_go.setEnabled(bool(getattr(self, 'can_go', True)) and (curve or self.has_line))
        except Exception:
            pass


class BendTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+V"
    description = ("Bend anything round a curve (sideways, up or down, by an angle or a radius) or along a "
                   "line you've drawn - walls, kerbs, fences, whole bridges with their bricks.")

    _dlg = None

    @staticmethod
    def read_selection(scene, state=None):
        """What's selected now: None, or (trees, groups, line, lo, hi, info)."""
        groups, line, face = selection_parts(scene, want_face=True)
        if face is None and state is not None and state.get('face') is not None:
            pts_, ids_ = state['face']
            if ids_ == tuple(id(g) for g in groups):
                face = pts_                           # the face clicked with Pick the face, on these same things
        if not groups:
            return None
        trees = [read_tree(g) for g in groups]
        pts = [p for t in trees for p in all_points(t)]
        if len(pts) < 3:
            return None
        lo = tuple(min(p[i] for p in pts) for i in range(3))
        hi = tuple(max(p[i] for p in pts) for i in range(3))
        nf = sum(count_faces(t) for t in trees)
        info = "Bending: %s - %d faces, %.0f x %.0f x %.0f mm%s." % (
            ", ".join(t.name for t in trees[:3]) + (" ..." if len(trees) > 3 else ""), nf,
            (hi[0] - lo[0]) / SCALE, (hi[1] - lo[1]) / SCALE, (hi[2] - lo[2]) / SCALE,
            (" - and a line %.0f mm long" % (sum(v_len(v_sub(b, a)) for a, b in zip(line[:-1], line[1:])) / SCALE))
            if line else "")
        face_n = None
        if face:
            nn = _newell(face)
            if v_len(nn) > 1e-18:
                face_n = v_norm(nn)
                info += " You pull the face you picked - the arrow comes out of it."
        return dict(trees=trees, groups=groups, line=line, lo=lo, hi=hi, info=info, nf=nf,
                    face=face if face_n else None, face_n=face_n)

    def on_activate(self, viewport):
        from PySide6.QtCore import QTimer, Qt as _Qt
        scene = getattr(viewport, 'scene', None)
        # already open: bring it to the front
        old = BendTool._dlg
        if old is not None:
            try:
                if old.isVisible():
                    old.raise_()
                    old.activateWindow()
                    return
            except Exception:
                pass
        state = {'sel': None, 'key': None, 'face': None}

        def sel_key():
            try:
                return tuple(id(e) for e in _items(getattr(viewport.scene, 'selection', None)))
            except Exception:
                return None

        def refresh(force=False):
            k = sel_key()
            if not force and k == state['key']:
                return
            state['key'] = k
            try:
                state['sel'] = self.read_selection(viewport.scene, state)
            except Exception as e:
                state['sel'] = None
                print("%s: couldn't read the selection (%s)" % (PLUGIN_NAME, e))
            st = state['sel']
            if st is None:
                dlg.what.setText("Select what you want to bend (a group: a wall, a chimney, a bridge...). To bend it "
                                 "from one of its faces, click Pick the face. To bend it along a line, Shift-click "
                                 "a line you've drawn as well.")
            else:
                dlg.what.setText(st['info'])
            dlg.set_line(bool(st and st['line']))
            dlg.has_face = bool(st and st.get('face') is not None)
            dlg.can_go = st is not None
            dlg.changed()

        cur = dict(DEFAULTS)
        cur.update(_ui_settings().get('last', {}))
        dlg = BendDialog(cur, "", False, viewport)
        dlg.setModal(False)
        try:
            from PySide6.QtGui import QShortcut, QKeySequence
            QShortcut(QKeySequence.Undo, dlg, activated=lambda: history_step(viewport, 'undo', dlg))
            QShortcut(QKeySequence.Redo, dlg, activated=lambda: history_step(viewport, 'redo', dlg))
            QShortcut(QKeySequence("Ctrl+Y"), dlg, activated=lambda: history_step(viewport, 'redo', dlg))
        except Exception:
            pass
        dlg.setAttribute(_Qt.WA_DeleteOnClose, True)

        def tool_info(v):
            st = state['sel']
            if st is None:
                return ""
            try:
                if v['mode'] == 'line':
                    _b, d = line_bend(st['lo'], st['hi'], st['line'], v)
                    return ("It's %.0f mm long; the line is %.0f mm - %s." % (
                        d['length'], d['line'], "it's stretched to fit" if d['stretched'] else
                        "it keeps its length"))
                fr = frame_for(v, st)
                _lt, llo, lhi = local_of(st, fr)
                pre = ""
                if st.get('face') is not None:
                    nl = fr.L(st['face_n'])
                    thick = abs(nl[1]) * (lhi[1] - llo[1]) + abs(nl[2]) * (lhi[2] - llo[2])
                    pre = "Bending along %.0f mm of it, %.0f mm thick the way it bends. " % (
                        (lhi[0] - llo[0]) / SCALE, thick / SCALE)
                try:
                    _b, d = curve_bend(llo, lhi, curve_values(v, st, fr))
                except Exception as e:
                    return pre + str(e)
                return pre + "It turns %.1f\u00b0 round a %.0f mm radius (as drawn), its middle %.0f mm long, in %d " \
                       "straight sections." % (d['angle'], d['radius'], d['length'], d['sections'])
            except Exception as e:
                return str(e)
        dlg.tool_info = tool_info

        def way_labels(v):
            """For something upright (or bent from a face), which way each choice turns it."""
            st = state['sel']
            if st is None or v.get('mode') == 'line':
                return None
            if st.get('face') is not None:
                return ["Out - the face you picked comes towards its side", "In - it goes back, away from its side",
                        "Out", "In"]
            fr = frame_for(v, st)
            if not fr.vertical:
                return None                       # lying down: left / right / up / down as usual
            hold = 'start' if st.get('face') is not None else v.get('hold', 'middle')
            up_dir = fr.u if hold in ('start', 'end') else v_mul(fr.u, -1.0)
            return ["Towards %s" % axis_name(fr.s), "Towards %s" % axis_name(v_mul(fr.s, -1.0)),
                    "Towards %s" % axis_name(up_dir), "Towards %s" % axis_name(v_mul(up_dir, -1.0))]
        dlg.way_labels = way_labels

        def stop_mouse():
            try:
                act = getattr(viewport.window(), "_activate_tool", None)
                if callable(act):
                    act("select")
                else:
                    viewport.set_active_tool(None)
            except Exception:
                pass
            try:
                viewport.update()
            except Exception:
                pass

        def pull():
            refresh(force=True)
            st = state['sel']
            if st is None:
                return
            _ui_settings_save(last=dlg.values())

            v_ = dlg.values()
            fr = frame_for(v_, st)
            _lt, llo, lhi = local_of(st, fr)

            def finish(v):
                stop_mouse()
                go(v, keep_sel=st, frame=fr)

            def stop():
                stop_mouse()
                dlg.what.setText("Stopped - nothing bent. " + st['info'])
            try:
                viewport.set_active_tool(make_pull_tool(dlg, st, finish, stop, fr, curve_values(v_, st, fr), llo, lhi, st.get('face_n')))
                viewport.setFocus()
            except Exception as e:
                QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't start pulling with the mouse:\n%s" % e)
                return
            dlg.what.setText("Press on the red arrow in your model, hold the button and move the mouse - it bends as "
                             "you go. Let go, and grab it again to adjust. Enter (or Bend it) makes it; Esc stops.")
        dlg.on_pull = pull

        def pick_face():
            refresh(force=True)
            st = state['sel']
            if st is None:
                return
            ids_ = tuple(id(g) for g in st['groups'])

            def picked(pts, nn):
                stop_mouse()
                state['face'] = (pts, ids_)
                refresh(force=True)
                # which face it was, and its size - so a wrong pick shows straight away
                ax_ = max(range(3), key=lambda i: abs(nn[i]))
                dims = [i for i in range(3) if i != ax_]
                size_ = ["%.0f" % ((max(q[i] for q in pts) - min(q[i] for q in pts)) / SCALE) for i in dims]
                dlg.what.setText(dlg.what.text() + " Face picked: looking towards %s, %s x %s mm." % (
                    axis_name(nn), size_[0], size_[1]))
                dlg.lbl.setText("Got it - that's the face you pull. Click Pull with the mouse: the red arrow comes out of "
                                "it - pull towards you to bow it out, push to bow it in. (Or Bend it.)")

            def stop():
                stop_mouse()
                refresh(force=True)
            try:
                viewport.set_active_tool(make_face_tool(dlg, st, picked, stop))
                viewport.setFocus()
            except Exception as e:
                QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't start picking the face:\n%s" % e)
                return
            dlg.what.setText("Now click the face of your object you want to pull on (the side facing you) - it lights "
                             "up red under the mouse. Esc stops.")
        dlg.on_face = pick_face

        def no_face():
            state['face'] = None
            refresh(force=True)
        dlg.on_noface = no_face

        def restart():
            """Start again: whatever was picked is forgotten - the face, the arrow, the selection."""
            dlg.pulled = None
            stop_mouse()
            state['face'] = None
            try:
                sel = viewport.scene.selection
                if hasattr(sel, 'clear'):
                    sel.clear()
                else:
                    viewport.scene.selection = []
            except Exception:
                pass
            try:
                viewport.notify_scene_changed()
            except Exception:
                pass
            refresh(force=True)
            dlg.lbl.setText("Started again - select what you want to bend.")
        dlg.on_restart = restart

        def go(v=None, keep_sel=None, frame=None):
            st = keep_sel
            if st is None:
                refresh(force=True)
                st = state['sel']
            if st is None:
                return
            if v is None:
                pulled = getattr(dlg, 'pulled', None)
                pv = pulled() if callable(pulled) else None
                if callable(pulled) and pv is None:
                    dlg.pulled = None
                    stop_mouse()                   # the arrow was out but not pulled: put it away
                if pv is not None:
                    dlg.pulled = None
                    stop_mouse()
                    v, frame = pv
                else:
                    v = dlg.values()
                    _ui_settings_save(last=v)
            from PySide6.QtWidgets import QApplication
            QApplication.setOverrideCursor(_Qt.WaitCursor)
            try:
                size = max(st['hi'][i] - st['lo'][i] for i in range(3)) or 1.0
                if v['mode'] == 'line':
                    bend, d = line_bend(st['lo'], st['hi'], st['line'], v)
                    bent = [bend_tree(t, bend, size * 1e-7) for t in st['trees']]
                else:
                    fr = frame or frame_for(v, st)
                    lt, llo, lhi = local_of(st, fr)
                    vv = v if frame is not None else curve_values(v, st, fr)
                    bend, d = curve_bend(llo, lhi, vv)
                    bent = [map_tree(bend_tree(t, bend, size * 1e-7), fr.W) for t in lt]
                made = self.add_to_scene(viewport, bent, st['groups'] if v.get('hide', True) else [])
            except Exception as e:
                QApplication.restoreOverrideCursor()
                QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't bend it:\n%s" % e)
                return
            QApplication.restoreOverrideCursor()
            if made is None:
                return
            msg = "%s: bent %d faces into %d." % (PLUGIN_NAME, st['nf'], made)
            print(msg)
            try:
                viewport.flash_status(msg, 4000)
            except Exception:
                pass
            dlg.what.setText(msg + " Select something else to bend, or Close.")
            state['key'] = sel_key()
        dlg.on_go = lambda: go()

        timer = QTimer(dlg)
        timer.setInterval(600)
        timer.timeout.connect(lambda: refresh())
        timer.start()

        def closed(*_a):
            BendTool._dlg = None

        def put_away(*_a):
            """Closing the window puts the red arrow (and the face picker) away - they stayed in the model."""
            try:
                timer.stop()
            except Exception:
                pass
            dlg.pulled = None
            stop_mouse()
        dlg.finished.connect(put_away)
        dlg.destroyed.connect(closed)
        BendTool._dlg = dlg
        refresh(force=True)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        eddy_remaster(dlg, 'Bend', 'Round a curve or along a line', 'bend', VERSION)
        dlg.show()
        dlg.raise_()

    def on_deactivate(self, viewport=None):
        pass

    def add_to_scene(self, viewport, trees, hide):
        stats = {'faces': 0, 'errors': 0, 'err': None}
        tol = 1e-10

        def build(node, Group, Mesh):
            mesh = None
            if node.faces:
                mesh = Mesh()
                verts = {}

                def vx(p):
                    k = (round(p[0] / tol), round(p[1] / tol), round(p[2] / tol))
                    if k not in verts:
                        verts[k] = VertexWrapper(*p)
                    return verts[k]
                for outer, holes, attrs in node.faces:
                    made = []
                    try:
                        hs = [[vx(q) for q in h] for h in holes]
                        if hs:
                            try:
                                made.append(mesh.add_face([vx(q) for q in outer], hs))
                            except TypeError:
                                f_ = mesh.add_face([vx(q) for q in outer])
                                for h in hs:
                                    mesh.add_hole(f_, h)
                                made.append(f_)
                        else:
                            made.append(mesh.add_face([vx(q) for q in outer]))
                    except Exception as e:
                        try:
                            for t in triangulate(outer, holes):
                                made.append(mesh.add_face([vx(q) for q in t]))
                        except Exception as e2:
                            stats['errors'] += 1
                            stats['err'] = e2
                            continue
                    stats['faces'] += len(made)
                    if attrs:
                        for f_ in made:
                            try:
                                if f_ is not None:
                                    f_.attrs = dict(attrs)
                            except Exception:
                                pass
            kids = [build(c, Group, Mesh) for c in node.kids]
            kids = [k for k in kids if k is not None]
            if mesh is None and not kids:
                return None
            name = node.name
            try:
                g = Group(mesh, name=name) if mesh is not None else Group(name=name)
            except TypeError:
                g = Group(name)
                if mesh is not None:
                    g.mesh = mesh
            try:
                g.name = name
            except Exception:
                pass
            if kids:
                if hasattr(g, 'adopt'):
                    g.adopt(kids)
                else:
                    g.children = kids
            try:
                g.component = False
            except Exception:
                pass
            try:
                ext = getattr(node.src, 'ext', None)
                if isinstance(ext, dict) and ext and isinstance(getattr(g, 'ext', None), dict):
                    g.ext.update({k_: v_ for k_, v_ in ext.items() if k_ != 'ed3d_outside'})
            except Exception:
                pass
            return g

        def mutate(scene):
            from core.mesh import Mesh
            from core.group import Group
            tops = []
            for t in trees:
                g = build(t, Group, Mesh)
                if g is None:
                    continue
                try:
                    g.name = "Bent - " + t.name
                except Exception:
                    pass
                tops.append(g)
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be made (%s)." % stats['err'])
            for g in tops:
                scene.groups.append(g)
            return tops
        try:
            viewport.history.execute(PutIn(mutate, hide))
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Couldn't add the bent copy:\n%s" % e)
            return None
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        if stats['errors']:
            print("%s: %d faces couldn't be made (%s)" % (PLUGIN_NAME, stats['errors'], stats['err']))
        return stats['faces']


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
    BendTool().on_activate(viewport)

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
        css += ("\nQCheckBox::indicator:checked, QRadioButton::indicator:checked { image: url(%s); }\n"
                % path.replace("\\", "/"))
    except Exception:
        pass
    return css


EDDY_LOOK_GO_WORDS = ("bend", "make", "build", "place", "loft", "blend", "find", "replace", "go", "apply", "put",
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
    elif kind == 'bend':
        path = QPainterPath(QPointF(5 * k, 27 * k))
        path.arcTo(5 * k, 5 * k, 44 * k, 44 * k, 180, -90)
        p.drawPath(path)
        path2 = QPainterPath(QPointF(12 * k, 27 * k))
        path2.arcTo(12 * k, 12 * k, 30 * k, 30 * k, 180, -90)
        p.drawPath(path2)
        L(5, 27, 12, 27); L(27, 5, 27, 12)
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
