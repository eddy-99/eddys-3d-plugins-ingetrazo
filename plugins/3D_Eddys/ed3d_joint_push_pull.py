# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Push Pull / Scale for IngeTrazo (was 3D Joint Push Pull)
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
3D Push Pull / Scale - push/pull a curved surface (lots of faces) all in one go, the faces
staying joined, for IngeTrazo.

Select the faces of a curved surface (a roof, a boiler, a dome, a wavy sheet) - or a group -
click Push / pull with the mouse, then click on the surface, move out and click again (or type
a distance and press Enter), just like the ordinary Push/Pull. Out comes a closed solid of its own, the surface
thickened by that much:

  * Joint: every face moves out square to itself and the corners between faces are worked out
    so they stay joined (the usual one for curved surfaces: an even thickness all over).
  * Each face on its own: every face pushed out separately, a solid for each (like pushing
    each face with Push/Pull) - for panels, scales, cobbles.
  * Straight up / along the average: everything moved the same way, like one big push/pull.

Both ways: half the thickness each side of the surface. Inward: the other way (into the
surface). The faces you picked are left as they are; the new solid is a group of its own, on
top of them - hide or delete the old faces if you don't want them.
Ctrl+Alt+Shift+J.
"""

import math
import os
import json
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtCore import Qt
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QComboBox, QCheckBox,
                               QDoubleSpinBox, QPushButton, QLabel, QMessageBox, QWidget)

PLUGIN_NAME = "3D Push Pull / Scale"
VERSION = "1.16"  # 1.16: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; 1.15: Scale to size - a percentage box (linked to the sizes), Width / Depth / High buttons to fill Size now from the object, Stretch all or just one way, scale from the bottom middle or the middle, and keep the old one if you untick Hide; 1.14: Scale to size - type the size now and the new size (500 -> 600) and the whole thing is scaled up evenly, standing where it was; 1.13: renamed Push Pull / Scale (was Joint Push Pull); 1.12: Make it bigger works on any closed shape (a hex block, a box) - every face moved out by exactly the amount, one solid in place of the old one; if it can't make it bigger it says so instead of quietly making a shell; 1.11: Ctrl+Z / Ctrl+Y work after a push/pull - making it and hiding the old one are one undo step (Ctrl+Z used to leave the old one hidden), and the keys work with this window in front too; 1.10: the thickness box has no squashed little up/down arrows at its end (type it, or roll the mouse wheel over it); 1.9: pushing with the mouse reads the distance along the push line from where the cursor is on screen (like IngeTrazo's own Push/Pull), so small shapes and pulls above the horizon follow the mouse smoothly instead of jumping;  # 1.8: the version number is only in the title bar now, not the maroon header;  # 1.7: the new look - maroon header, 1-2-3 steps, picture tiles for Which way and Result, Out / In / Both buttons, a big thickness box and a gold Push / pull button; kept small; 1.6: Vector - everything moved the same way, along a direction you click (the second click sets both the way and the distance; or type the distance); 1.5: an Undo button - takes away the last one made and brings back what it hid; 1.4: Make it bigger - pick a whole shape (a cylinder) and its curved side is pushed out with the ends stretched to fit, one solid just bigger (or smaller), in place of the old one; or a shell of its own as before; 1.3: faces that meet are found even when their corners are a hair apart (they came out as separate fins, and the flat side wasn't left out); 1.2: push/pull with the mouse - click the surface, move out (or in) and click again, the new surface showing as you go; or type a distance and Enter, like the ordinary Push/Pull; 1.1: Just the curved faces - when you pick a whole cylinder (or group), the flat ends are left out and only the curved surface is pushed; 1.0: joint, each face on its own, straight up or along the average; out, in or both ways; a closed solid of its own

MODES = [("joint", "Joint (faces stay joined, even thickness)"), ("each", "Each face on its own"),
         ("up", "Straight up"), ("average", "All the same way (the average)"),
         ("vector", "Vector (along a direction you click)")]
SIDES = [("out", "Out (the way the faces face)"), ("in", "In (behind the faces)"), ("both", "Both ways (half each side)")]
DEFAULTS = dict(dist=2.0, mode='joint', side='out', hide=False, curved_only=True, result='grow')
RESULTS = [('grow', "Make it bigger (one solid, ends stretched to fit)"), ('shell', "A shell of its own (a skin over it)"),
           ('scale', "Scale to size: type the size it is now and the size you want (500 -> 600) - the whole thing "
                     "grows evenly, the same shape, standing where it was")]
UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_joint_push_pull.json")


def _ed3d_organise(scene, group):
    import sys as _sys
    try:
        for _nm, _mod in list(_sys.modules.items()):
            if _nm.endswith("ed3d_layers_colours") and hasattr(_mod, "organise"):
                _mod.organise(scene, group, PLUGIN_NAME)
                return
    except Exception as _e:
        print("%s: layers & colours skipped: %s" % (PLUGIN_NAME, _e))


# ---------------------------------------------------------------------------
# Vectors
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


def newell(pts):
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return v_norm((nx, ny, nz))


# ---------------------------------------------------------------------------
# Reading the selection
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
    for get in (lambda: (v.x(), v.y(), v.z()), lambda: (v.x, v.y, v.z), lambda: (v[0], v[1], v[2]),
                lambda: (v.pos.x(), v.pos.y(), v.pos.z()), lambda: (v.position.x(), v.position.y(), v.position.z())):
        try:
            x, y, z = get()
            return (float(x), float(y), float(z))
        except Exception:
            pass
    return None


def _is_face(e):
    return hasattr(e, 'loop') or 'face' in type(e).__name__.lower()


def _kids(g):
    return [c for c in _items(getattr(g, 'children', None)) + _items(getattr(g, 'groups', None)) if not _is_face(c)]


def _placements(top):
    try:
        from core.group import iter_placements
        return list(iter_placements(top))
    except Exception:
        pass
    out = []

    def walk(g, base, depth):
        m = getattr(g, 'xform', None)
        if base is not None:
            m = base if m is None else base * m
        out.append((g, m))
        if depth < 12:
            for c in _kids(g):
                walk(c, m, depth + 1)
    walk(top, None, 0)
    return out


def _face_loops(f, m=None):
    def P(v):
        p = _pos(v)
        if p is None:
            return None
        if m is not None:
            try:
                q = m.map(QVector3D(*p))
                return (q.x(), q.y(), q.z())
            except Exception:
                pass
        return p
    outer = [P(v) for v in _items(getattr(f, 'vertices', None))]
    if len(outer) < 3 or any(p is None for p in outer):
        return None
    holes = []
    for h in _items(getattr(f, 'holes', None)):
        hp = [P(v) for v in _items(h)]
        if len(hp) >= 3 and not any(p is None for p in hp):
            holes.append(hp)
    return outer, holes


def selected_surface(scene):
    """The faces picked: loose faces as they are, and every face in any group picked (in the
    model's own coordinates). [(outer points, [hole points])]"""
    out = []
    for e in _items(getattr(scene, 'selection', None)):
        if _is_face(e) or (getattr(e, 'mesh', None) is None and getattr(e, 'vertices', None) is not None):
            fl = _face_loops(e)
            if fl:
                out.append(fl)
            continue
        if getattr(e, 'mesh', None) is not None or _kids(e):
            for g, m in _placements(e):
                for f in _items(getattr(getattr(g, 'mesh', None), 'faces', None)):
                    fl = _face_loops(f, m)
                    if fl:
                        out.append(fl)
    return out


# ---------------------------------------------------------------------------
# The push/pull (all in metres)
# ---------------------------------------------------------------------------
def weld(faces, tol=None):
    """Faces as loops of point numbers, points that sit in the same place made one - 'the same
    place' meaning within a hair (a millionth of the surface's size, at least 0.001 mm), as
    corners that should meet often differ in the last decimal places."""
    allp = [p for o, hs in faces for loop in [o] + list(hs) for p in loop]
    if tol is None:
        if allp:
            diag = v_len(v_sub(tuple(max(p[i] for p in allp) for i in range(3)),
                               tuple(min(p[i] for p in allp) for i in range(3))))
        else:
            diag = 1.0
        tol = max(1e-6, diag * 1e-6)
    pts, idx = [], {}

    def k(p):
        g = (int(math.floor(p[0] / tol)), int(math.floor(p[1] / tol)), int(math.floor(p[2] / tol)))
        # a point near a cell edge may have its twin in the next cell: look round about
        for dx in (0, -1, 1):
            for dy in (0, -1, 1):
                for dz in (0, -1, 1):
                    j = idx.get((g[0] + dx, g[1] + dy, g[2] + dz))
                    if j is not None and v_len(v_sub(pts[j], p)) <= tol:
                        return j
        idx[g] = len(pts)
        pts.append(p)
        return idx[g]
    out = []
    for outer, holes in faces:
        lo = [k(p) for p in outer]
        hs = [[k(p) for p in h] for h in holes]
        lo = [a for i, a in enumerate(lo) if a != lo[i - 1]]
        if len(set(lo)) >= 3:
            out.append((lo, [[a for i, a in enumerate(h) if a != h[i - 1]] for h in hs]))
    return pts, out


def offsets(pts, faces, d, mode):
    """How far each point moves: [vector] (one per point). Joint: so every face moves d square
    to itself and they stay joined at the corners."""
    normals = [newell([pts[i] for i in lo]) for lo, _h in faces]
    if mode in ('up', 'average'):
        if mode == 'up':
            n = (0.0, 0.0, 1.0)
        else:
            n = v_norm(v_add((0.0, 0.0, 0.0), tuple(sum(c) for c in zip(*normals))))
            if v_len(n) < 0.5:
                n = (0.0, 0.0, 1.0)
        return [v_mul(n, d)] * len(pts), normals
    around = [[] for _ in pts]
    for fi, (lo, hs) in enumerate(faces):
        for loop in [lo] + hs:
            for i in loop:
                around[i].append(normals[fi])
    out = []
    for i, ns in enumerate(around):
        if not ns:
            out.append((0.0, 0.0, 0.0))
            continue
        # the different ways the faces round this point face (near-equal ones counted once)
        uniq = []
        for n in ns:
            if v_len(n) < 0.5:
                continue
            if not any(v_dot(n, u) > 0.9999 for u in uniq):
                uniq.append(n)
        if not uniq:
            out.append((0.0, 0.0, 0.0))
            continue
        avg = v_norm(tuple(sum(c) for c in zip(*uniq)))
        if v_len(avg) < 0.5:
            avg = uniq[0]
        # stretched so each face's plane moves the full distance (not less, at a corner)
        lo_dot = min(v_dot(n, avg) for n in uniq)
        out.append(v_mul(avg, d / max(0.35, lo_dot)))
    return out, normals


def thicken(pts, faces, off_a, off_b):
    """A closed solid between the surface moved by off_a and by off_b (one per point): the
    surface on one side, a copy on the other, and sides round the open edges. The side moved
    further out (along the faces' fronts) is the solid's outside."""
    A = [v_add(p, o) for p, o in zip(pts, off_a)]
    B = [v_add(p, o) for p, o in zip(pts, off_b)]
    sol = []
    for lo, hs in faces:
        # B is the outer side: faces kept the way round; A, the inner side, turned over
        sol.append(([B[i] for i in lo], [[B[i] for i in h] for h in hs]))
        sol.append(([A[i] for i in reversed(lo)], [[A[i] for i in reversed(h)] for h in hs]))
    # open edges: used by one face only (counted by direction)
    used = {}
    for lo, hs in faces:
        for loop in [lo] + hs:
            for j in range(len(loop)):
                a, b = loop[j], loop[(j + 1) % len(loop)]
                used[(a, b)] = used.get((a, b), 0) + 1
    for (a, b), n in used.items():
        if (b, a) in used:
            continue
        sol.append(([A[a], A[b], B[b], B[a]], []))
    return sol


def unify(wf):
    """Turns over any face that faces the other way from its neighbours, so the whole surface
    faces one way (the way most of it faced already)."""
    edge_of = {}
    for fi, (lo, hs) in enumerate(wf):
        for loop in [lo] + hs:
            for j in range(len(loop)):
                a, b = loop[j], loop[(j + 1) % len(loop)]
                edge_of.setdefault((min(a, b), max(a, b)), []).append((fi, a, b))
    flip = [None] * len(wf)
    turned = 0
    for start in range(len(wf)):
        if flip[start] is not None:
            continue
        flip[start] = False
        comp, todo = [start], [start]
        while todo:
            fi = todo.pop()
            lo, hs = wf[fi]
            for loop in [lo] + hs:
                for j in range(len(loop)):
                    a, b = loop[j], loop[(j + 1) % len(loop)]
                    if flip[fi]:
                        a, b = b, a
                    for fj, c, d in edge_of[(min(a, b), max(a, b))]:
                        if fj == fi or flip[fj] is not None:
                            continue
                        # neighbours run a shared edge opposite ways when they face the same way
                        flip[fj] = (c == a and d == b)
                        comp.append(fj)
                        todo.append(fj)
        # keep the way most of this piece faced to begin with
        if sum(1 for f in comp if flip[f]) > len(comp) / 2:
            for f in comp:
                flip[f] = not flip[f]
        turned += sum(1 for f in comp if flip[f])
    out = []
    for fi, (lo, hs) in enumerate(wf):
        if flip[fi]:
            out.append((list(reversed(lo)), [list(reversed(h)) for h in hs]))
        else:
            out.append((lo, hs))
    return out, turned


def curved_faces(pts, wf, max_angle=40.0):
    """Only the faces that are part of a curve: faces joined to a neighbour at a shallow angle
    (a smooth run of faces). A flat end, a lid, a big flat side - joined to the rest at a sharp
    corner - is left out. If there's no curve at all, all the faces are kept."""
    lim = math.cos(math.radians(max_angle))
    normals = [newell([pts[i] for i in lo]) for lo, _h in wf]
    edge_of = {}
    for fi, (lo, hs) in enumerate(wf):
        for loop in [lo] + hs:
            for j in range(len(loop)):
                a, b = loop[j], loop[(j + 1) % len(loop)]
                edge_of.setdefault((min(a, b), max(a, b)), []).append(fi)
    smooth = [False] * len(wf)
    for fs in edge_of.values():
        for x in fs:
            for y in fs:
                # a soft join: the two faces face nearly the same way (either way round)
                if x != y and abs(v_dot(normals[x], normals[y])) >= lim and \
                        abs(v_dot(normals[x], normals[y])) < 0.99999:
                    smooth[x] = smooth[y] = True
    keep = [f for f, sm in zip(wf, smooth) if sm]
    return (keep, len(wf) - len(keep)) if keep else (wf, 0)


def prepare(faces, mode, curved_only=False, report=None):
    """The faces picked, ready to push: welded, the flat ends left out (if asked), turned to
    face one way, and how each point moves for a push of 1."""
    pts, wf = weld(faces)
    allf = unify(wf)[0] if mode != 'each' else wf
    if curved_only and mode != 'each':
        wf, left = curved_faces(pts, wf)
        if report is not None:
            report['left_out'] = left
    if mode != 'each':
        wf, turned = unify(wf)
        if report is not None:
            report['turned'] = turned
    unit = offsets(pts, wf, 1.0, mode)[0] if (wf and mode != 'each') else None
    normals = [newell([pts[i] for i in lo]) for lo, _h in wf]
    cents = [tuple(sum(pts[i][k] for i in lo) / len(lo) for k in range(3)) for lo, _h in wf]
    # the faces that stay where they are (ends, flat sides): they stretch when the shape grows
    moving = set(tuple(sorted(lo)) for lo, _h in wf)
    fixed = [f for f in allf if tuple(sorted(f[0])) not in moving]
    return dict(pts=pts, wf=wf, unit=unit, mode=mode, normals=normals, cents=cents, allf=allf, fixed=fixed)


def _solve_offset(ns, d):
    """The move for one corner so that every face plane round it moves exactly d (one, two or
    three or more ways the faces face)."""
    if len(ns) == 1:
        return v_mul(ns[0], d)
    if len(ns) == 2:
        a, b = ns
        c = v_dot(a, b)
        den = 1.0 - c * c
        if den < 1e-9:
            return v_mul(a, d)
        k = d / (1.0 + c)
        return v_mul(v_add(a, b), k)
    # three or more: least squares (A^T A) o = A^T d
    M = [[sum(n[i] * n[j] for n in ns) for j in range(3)] for i in range(3)]
    r = [sum(n[i] * d for n in ns) for i in range(3)]

    def det3(m):
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) -
                m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) +
                m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    D = det3(M)
    if abs(D) < 1e-9:
        return _solve_offset(ns[:2], d)
    out = []
    for k in range(3):
        mk = [row[:] for row in M]
        for i in range(3):
            mk[i][k] = r[i]
        out.append(det3(mk) / D)
    return tuple(out)


def closed(faces):
    """True if every edge of these faces is shared by exactly two of them (a whole solid)."""
    count = {}
    for lo, hs in faces:
        for loop in [lo] + hs:
            for j in range(len(loop)):
                a, b = loop[j], loop[(j + 1) % len(loop)]
                k = (min(a, b), max(a, b))
                count[k] = count.get(k, 0) + 1
    return bool(count) and all(c == 2 for c in count.values())


def grow_all(prep, dist_m):
    """A whole closed shape (a hex block, a box) made bigger all round: every face moves out
    exactly dist_m, the corners worked out so the faces stay flat and joined. One solid."""
    pts, faces = prep['pts'], prep['allf']
    normals = [v_norm(newell([pts[i] for i in lo])) for lo, _h in faces]
    around = {}
    for fi, (lo, hs) in enumerate(faces):
        for loop in [lo] + hs:
            for i in loop:
                lst = around.setdefault(i, [])
                n = normals[fi]
                if v_len(n) > 0.5 and not any(v_dot(n, m) > 0.9999 for m in lst):
                    lst.append(n)
    # the faces should face outward: if the solid comes out inside out, push the other way
    vol = 0.0
    for lo, _h in faces:
        for j in range(1, len(lo) - 1):
            vol += v_dot(pts[lo[0]], v_cross(pts[lo[j]], pts[lo[j + 1]]))
    d = dist_m if vol >= 0 else -dist_m
    newp = list(pts)
    for i, ns in around.items():
        newp[i] = v_add(pts[i], _solve_offset(ns, d))
    sol = [([newp[i] for i in lo], [[newp[i] for i in h] for h in hs]) for lo, hs in faces]
    return [("Grown", sol)]


def grow(prep, dist_m):
    """The whole shape made bigger: the curved faces pushed out (joined), and every face that
    stays (an end, a flat side) stretched to meet them - its corners slide along its own plane,
    so a cylinder stays a cylinder, just fatter. One closed solid, like the one picked."""
    pts, unit = prep['pts'], prep['unit']
    moved = set(i for lo, hs in prep['wf'] for loop in [lo] + hs for i in loop)
    planes = {}
    for lo, hs in prep['fixed']:
        n = newell([pts[i] for i in lo])
        for loop in [lo] + hs:
            for i in loop:
                if i in moved:
                    lst = planes.setdefault(i, [])
                    if not any(abs(v_dot(n, m)) > 0.9999 for m in lst):
                        lst.append(n)
    newp = list(pts)
    for i in moved:
        o = v_mul(unit[i], dist_m)
        ns = planes.get(i, [])
        if len(ns) == 1:
            o = v_sub(o, v_mul(ns[0], v_dot(o, ns[0])))
        elif len(ns) >= 2:
            dirn = v_norm(v_cross(ns[0], ns[1]))
            o = v_mul(dirn, v_dot(o, dirn))
        newp[i] = v_add(pts[i], o)
    sol = [([newp[i] for i in lo], [[newp[i] for i in h] for h in hs]) for lo, hs in prep['allf']]
    return [("Grown", sol)]


def span(dist_m, side):
    """(a, b): how far the inner and outer sides move. A minus distance pushes in."""
    if side == 'both':
        return -abs(dist_m) / 2, abs(dist_m) / 2
    if side == 'in':
        dist_m = -dist_m
    return (0.0, dist_m) if dist_m >= 0 else (dist_m, 0.0)


def with_vector(prep, vec):
    """For Vector: every point moves the same way, along vec."""
    return dict(prep, unit=[v_norm(vec)] * len(prep['pts']))


def outward(sol):
    """Turned outward if it came out inside out (a vector pointing behind the faces does that)."""
    v = 0.0
    for outer, holes in sol:
        for loop in [outer] + list(holes):
            for j in range(1, len(loop) - 1):
                v += v_dot(loop[0], v_cross(loop[j], loop[j + 1]))
    if v < 0:
        return [(list(reversed(o)), [list(reversed(h)) for h in hs]) for o, hs in sol]
    return sol


def make(prep, dist_m, side, result='shell', vec=None):
    pts, wf = prep['pts'], prep['wf']
    if not wf or abs(dist_m) < 1e-9:
        return []
    if vec is not None:
        prep = with_vector(prep, vec)
        return [(nm, outward(so)) for nm, so in make(prep, dist_m, side, result)]
    if result == 'grow' and prep['mode'] != 'each':
        g = -dist_m if side == 'in' else dist_m
        if prep['fixed']:
            return grow(prep, g)
        if closed(prep['allf']):
            return grow_all(prep, g)
        prep['no_grow'] = True
    a, b = span(dist_m, side)
    if prep['mode'] == 'each':
        out = []
        for k, (lo, hs) in enumerate(wf):
            n = prep['normals'][k]
            sub_pts, sub = weld([([pts[i] for i in lo], [[pts[i] for i in h] for h in hs])])
            out.append(("Face %d" % (k + 1), thicken(sub_pts, sub, [v_mul(n, a)] * len(sub_pts),
                                                     [v_mul(n, b)] * len(sub_pts))))
        return out
    unit = prep['unit']
    return [("Thickened", thicken(pts, wf, [v_mul(u, a) for u in unit], [v_mul(u, b) for u in unit]))]


def push_pull(faces, dist_m, mode, side, report=None, curved_only=False, result='shell'):
    """[(name, solid)] from the faces picked."""
    return make(prepare(faces, mode, curved_only, report), dist_m, side, result)


class PullState:
    """Push/pull with the mouse: click on the surface, move out, click again - or type how far
    and press Enter. Distances in metres; the preview is the surface where it will end up."""

    def __init__(self, prep, side):
        self.prep, self.side = prep, side
        self.p0 = None
        self.n0 = (0.0, 0.0, 1.0)
        self.d = 0.0
        self.typed = ""
        self.vec = None                        # Vector: the way it's going

    def direction_at(self, p):
        prep = self.prep
        if prep['mode'] == 'up':
            return (0.0, 0.0, 1.0)
        if prep['mode'] == 'average' and prep['unit']:
            return v_norm(prep['unit'][0])
        if not prep['cents']:
            return (0.0, 0.0, 1.0)
        k = min(range(len(prep['cents'])), key=lambda i: v_len(v_sub(prep['cents'][i], p)))
        return prep['normals'][k]

    def click(self, p):
        """First click: where it's pulled from. Second: finished - returns the distance."""
        if self.p0 is None:
            self.p0 = p
            self.n0 = self.direction_at(p)
            self.d = 0.0
            return None
        return self.d

    def hover(self, p):
        if self.p0 is None:
            return
        if self.prep['mode'] == 'vector':
            dv = v_sub(p, self.p0)
            if v_len(dv) > 1e-9:
                self.vec = v_norm(dv)
                if not self.typed:
                    self.d = v_len(dv)
            return
        if not self.typed:
            self.d = v_dot(v_sub(p, self.p0), self.n0)

    def key(self, ch):
        if self.p0 is None and ch != 'back':
            return False
        if ch == 'back':
            self.typed = self.typed[:-1]
        elif ch == '-' and not self.typed:
            self.typed = '-'
        elif ch in '0123456789.,':
            self.typed += '.' if ch == ',' else ch
        else:
            return False
        try:
            self.d = float(self.typed) * 0.001
        except ValueError:
            pass
        return True

    def lines(self, most=4000):
        """Where the surface will go (and a few lines across to it), as pairs of points."""
        if self.p0 is None or abs(self.d) < 1e-9:
            return []
        prep = self.prep
        if prep['mode'] == 'vector':
            if self.vec is None:
                return []
            prep = with_vector(prep, self.vec)
        pts, wf = prep['pts'], prep['wf']
        a, b = span(self.d, self.side)
        out = []
        if prep['mode'] == 'each':
            for k, (lo, _h) in enumerate(wf):
                n = prep['normals'][k]
                for t in (a, b):
                    if abs(t) > 1e-12:
                        q = [v_add(pts[i], v_mul(n, t)) for i in lo]
                        out += [(q[j], q[(j + 1) % len(q)]) for j in range(len(q))]
                if len(out) > most:
                    break
            return out
        unit = prep['unit']
        seen = set()
        for lo, hs in wf:
            for loop in [lo] + hs:
                for j in range(len(loop)):
                    i1, i2 = loop[j], loop[(j + 1) % len(loop)]
                    key = (min(i1, i2), max(i1, i2))
                    if key in seen:
                        continue
                    seen.add(key)
                    for t in (a, b):
                        if abs(t) > 1e-12:
                            out.append((v_add(pts[i1], v_mul(unit[i1], t)), v_add(pts[i2], v_mul(unit[i2], t))))
            if len(out) > most:
                break
        out.append((self.p0, v_add(self.p0, v_mul(self.vec if prep['mode'] == 'vector' else self.n0, self.d))))
        return out

    def status(self):
        if self.p0 is None:
            return "Push pull: click on the surface (Esc = stop)"
        if self.prep['mode'] == 'vector':
            return ("Vector push pull: %.2f mm - move the way you want it to go and click (snap to the red, green "
                    "or blue axis), or type a distance and Enter (Esc = stop)%s" % (
                        self.d * 1000.0, ("   typed: " + self.typed) if self.typed else ""))
        return "Push pull: %.2f mm - move and click, or type a distance and Enter (Esc = stop)%s" % (
            self.d * 1000.0, ("   typed: " + self.typed) if self.typed else "")


# ---------------------------------------------------------------------------
# Window
# ---------------------------------------------------------------------------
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
    "@sp_dist": "How thick to make it (in the model's mm). The new solid is this thick all over.",
    "@cb_mode": "Joint: the faces move square to themselves and stay joined - an even thickness on a curved "
                "surface. Vector: everything moved the same way, along a direction you click - a curved roof pushed "
                "straight down keeps its curve with upright edges. Each face on its own: every face pushed out separately, a solid for each. Straight up / "
                "all the same way: the whole surface moved one way, like one big push/pull.",
    "@cb_side": "Out: the way the faces face (their front). In: behind them. Both ways: half each side.",
    "@cb_result": "Make it bigger: pick the whole shape (a cylinder, a group) - the curved side is pushed out and "
                  "the ends stretch to fit, so it stays the same shape, just bigger (In makes it smaller). The old "
                  "one is hidden. A shell of its own: a skin of that thickness over the faces, the old ones left as "
                  "they are.",
    "@ck_curved": "Ticked, only the curved part is pushed: if you pick a whole cylinder (or a group), its flat "
                  "ends are left out. Untick to push every face you picked.",
    "@ck_hide": "Hide the faces you picked once the solid's made (they're still there: Show all brings them back).",
}


MAROON, MAROON_DK, GOLD, GOLD_DK, CREAM, SAND = "#7a1426", "#4d0c18", "#e8b84a", "#c99a2e", "#f4efe6", "#ebe2d2"

STYLE = """
QDialog { background: %(cream)s; }
QLabel { color: #2a2320; }
QLabel#small { color: #6b5d4d; font-size: 11px; font-weight: 600; }
QToolButton#tile { background: white; border: 1px solid #d8ccb8; border-radius: 8px; padding: 4px; color: #2a2320; font-size: 11px; }
QToolButton#tile:hover { border-color: %(gold)s; }
QToolButton#tile:checked { background: #fff8e6; border: 2px solid %(gold)s; font-weight: bold; }
QToolButton#tile:disabled { color: #b5a99a; background: #efe9de; }
QPushButton#seg { background: #e3d8c4; border: 0; border-radius: 6px; padding: 6px 10px; color: #2a2320; }
QPushButton#seg:checked { background: %(maroon)s; color: white; font-weight: bold; }
QPushButton#go { background: %(gold)s; color: %(maroon_dk)s; border: 0; border-radius: 9px; padding: 10px 14px;
                 font-size: 14px; font-weight: bold; }
QPushButton#go:hover { background: #f0c860; }
QPushButton#plain { background: white; border: 1px solid #c9b99c; border-radius: 9px; padding: 8px 10px; color: #2a2320; }
QPushButton#plain:disabled { color: #b5a99a; }
QDoubleSpinBox#big { background: white; border: 2px solid %(gold)s; border-radius: 8px; padding: 2px 6px;
                     font-size: 18px; font-weight: bold; }
QCheckBox { color: #2a2320; }
""" % dict(cream=CREAM, gold=GOLD, maroon=MAROON, maroon_dk=MAROON_DK)


def _icon(kind, size=34):
    """The little pictures on the tiles, drawn here (no image files)."""
    from PySide6.QtGui import QPixmap, QPainter, QPen, QColor, QPainterPath, QIcon
    from PySide6.QtCore import QPointF
    pm = QPixmap(size, size)
    pm.fill(QColor(0, 0, 0, 0))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    k = size / 40.0
    grey, gold, dk = QColor("#8a8f99"), QColor(GOLD_DK), QColor(MAROON_DK)

    def pen(c, w=2.6):
        q = QPen(c, w * k)
        q.setCapStyle(Qt.RoundCap)
        p.setPen(q)

    def curve(y0, c):
        path = QPainterPath(QPointF(4 * k, y0 * k))
        path.cubicTo(12 * k, (y0 - 14) * k, 28 * k, (y0 - 14) * k, 36 * k, y0 * k)
        pen(c)
        p.drawPath(path)

    def line(x0, y0, x1, y1, c, w=2.6):
        pen(c, w)
        p.drawLine(QPointF(x0 * k, y0 * k), QPointF(x1 * k, y1 * k))
    if kind == 'joint':
        curve(32, grey)
        curve(22, gold)
    elif kind == 'each':
        for x0, y0, x1, y1 in ((6, 30, 12, 20), (16, 26, 19, 14), (24, 26, 21, 14), (34, 30, 28, 20)):
            line(x0, y0, x1, y1, grey)
    elif kind == 'up':
        line(20, 34, 20, 8, grey)
        line(14, 14, 20, 8, grey)
        line(26, 14, 20, 8, grey)
    elif kind == 'average':
        line(8, 32, 32, 10, grey)
        line(24, 10, 32, 10, grey)
        line(32, 10, 32, 18, grey)
    elif kind == 'vector':
        pen(grey)
        p.drawEllipse(QPointF(9 * k, 29 * k), 3 * k, 3 * k)
        line(12, 27, 33, 12, grey)
        line(27, 12, 33, 12, grey)
        line(33, 12, 33, 18, grey)
    elif kind in ('grow', 'shell'):
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#d5d8de"))
        p.drawEllipse(QPointF(20 * k, 20 * k), 9 * k, 9 * k)
        p.setBrush(Qt.NoBrush)
        q = QPen(gold, (2.4 if kind == 'grow' else 5.0) * k)
        if kind == 'grow':
            q.setStyle(Qt.DashLine)
        p.setPen(q)
        p.drawEllipse(QPointF(20 * k, 20 * k), (15 if kind == 'grow' else 13) * k, (15 if kind == 'grow' else 13) * k)
    elif kind == 'scale':
        pen(grey, 2.0)
        p.drawRect(int(6 * k), int(20 * k), int(12 * k), int(12 * k))
        pen(gold, 2.4)
        p.drawRect(int(6 * k), int(8 * k), int(24 * k), int(24 * k))
        line(18, 20, 28, 10, gold)
    elif kind == 'logo':
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(GOLD))
        p.drawRoundedRect(0, 0, size, size, 7 * k, 7 * k)
        curve(32, dk)
        curve(22, dk)
    p.end()
    return QIcon(pm), pm


class PushPullDialog(QDialog):
    """The window: maroon header, 1-2-3 steps, picture tiles, a big thickness box and one gold button."""

    def __init__(self, viewport, tool):
        super().__init__(viewport)
        from PySide6.QtWidgets import QToolButton, QButtonGroup, QGridLayout, QFrame
        from PySide6.QtCore import QSize
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.setStyleSheet(STYLE)
        self.viewport = viewport
        self.tool = tool
        st = dict(DEFAULTS, **(_ui_settings().get('last') or {}))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 10)
        lay.setSpacing(8)

        # header
        head = QFrame()
        head.setStyleSheet("QFrame { background: %s; }" % MAROON)
        hl = QHBoxLayout(head)
        hl.setContentsMargins(12, 8, 12, 8)
        logo = QLabel()
        logo.setPixmap(_icon('logo', 32)[1])
        hl.addWidget(logo)
        tl = QVBoxLayout()
        tl.setSpacing(0)
        t1 = QLabel("Push Pull / Scale")
        t1.setStyleSheet("color: white; font-size: 15px; font-weight: bold; background: transparent;")
        t2 = QLabel("Thicken a surface, or make a shape bigger")
        t2.setStyleSheet("color: #f3d9a0; font-size: 11px; background: transparent;")
        tl.addWidget(t1)
        tl.addWidget(t2)
        hl.addLayout(tl, 1)
        lay.addWidget(head)

        # steps
        self.steps = []
        sr = QHBoxLayout()
        sr.setContentsMargins(12, 0, 12, 0)
        for n, txt in ((1, "Pick the faces"), (2, "Choose how"), (3, "Push with the mouse")):
            d = QLabel(str(n))
            d.setFixedSize(20, 20)
            d.setAlignment(Qt.AlignCenter)
            t = QLabel(txt)
            sr.addWidget(d)
            sr.addWidget(t)
            sr.addSpacing(6)
            self.steps.append((d, t, n))
        sr.addStretch(1)
        lay.addLayout(sr)
        self.set_step(2)

        body = QVBoxLayout()
        body.setContentsMargins(12, 0, 12, 0)
        body.setSpacing(6)
        lay.addLayout(body)

        # thickness + side
        row = QHBoxLayout()
        col = QVBoxLayout()
        col.setSpacing(2)
        lab = QLabel("TYPED THICKNESS")
        lab.setObjectName("small")
        col.addWidget(lab)
        self.sp_dist = QDoubleSpinBox()
        self.sp_dist.setObjectName("big")
        from PySide6.QtWidgets import QAbstractSpinBox
        self.sp_dist.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)   # the arrows came out squashed in the big box
        self.sp_dist.setDecimals(2)
        self.sp_dist.setRange(0.01, 100000.0)
        self.sp_dist.setSuffix(" mm")
        self.sp_dist.setValue(float(st.get('dist', 2.0)))
        self.sp_dist.setMinimumWidth(130)
        col.addWidget(self.sp_dist)
        row.addLayout(col)
        row.addSpacing(8)
        col2 = QVBoxLayout()
        col2.setSpacing(2)
        lab2 = QLabel("SIDE")
        lab2.setObjectName("small")
        col2.addWidget(lab2)
        segrow = QHBoxLayout()
        segrow.setSpacing(3)
        self.side_grp = QButtonGroup(self)
        for k, t in (("out", "Out"), ("in", "In"), ("both", "Both")):
            b = QPushButton(t)
            b.setObjectName("seg")
            b.setCheckable(True)
            b.setProperty("key", k)
            b.setToolTip(dict(SIDES)[k])
            self.side_grp.addButton(b)
            segrow.addWidget(b)
            if k == st.get('side', 'out'):
                b.setChecked(True)
        col2.addLayout(segrow)
        row.addLayout(col2, 1)
        body.addLayout(row)

        def tiles(title, items, cur, cols, tip):
            lab = QLabel(title)
            lab.setObjectName("small")
            body.addWidget(lab)
            grid = QGridLayout()
            grid.setSpacing(5)
            grp = QButtonGroup(self)
            btns = {}
            for i, (k, short, kind) in enumerate(items):
                b = QToolButton()
                b.setObjectName("tile")
                b.setCheckable(True)
                b.setText(short)
                b.setIcon(_icon(kind)[0])
                b.setIconSize(QSize(30, 30))
                b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon if cols > 2 else Qt.ToolButtonTextBesideIcon)
                b.setMinimumHeight(58 if cols > 2 else 44)
                b.setSizePolicy(b.sizePolicy().horizontalPolicy(), b.sizePolicy().verticalPolicy())
                b.setProperty("key", k)
                b.setToolTip(tip.get(k, ""))
                from PySide6.QtWidgets import QSizePolicy
                b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                grp.addButton(b)
                grid.addWidget(b, i // cols, i % cols)
                btns[k] = b
                if k == cur:
                    b.setChecked(True)
            body.addLayout(grid)
            return grp, btns
        self.mode_grp, self.mode_btns = tiles(
            "WHICH WAY", [("joint", "Joint", "joint"), ("each", "Each face", "each"), ("up", "Up", "up"),
                          ("average", "Average", "average"), ("vector", "Vector", "vector")],
            st.get('mode', 'joint'), 5, dict(MODES))
        self.result_grp, self.result_btns = tiles(
            "RESULT", [("grow", "Make it bigger", "grow"), ("shell", "A shell", "shell"),
                       ("scale", "Scale to size", "scale")],
            st.get('result', 'grow'), 3, dict(RESULTS))

        # Scale to size: size now -> new size (or a percentage)
        from PySide6.QtWidgets import QAbstractSpinBox as _A
        self.scale_box = QWidget()
        sv = QVBoxLayout(self.scale_box)
        sv.setContentsMargins(0, 0, 0, 0)
        sv.setSpacing(5)

        def num_box(val, suffix, lo=0.01, hi=1000000.0):
            b = QDoubleSpinBox()
            b.setButtonSymbols(_A.ButtonSymbols.NoButtons)
            b.setDecimals(2)
            b.setRange(lo, hi)
            b.setSuffix(suffix)
            b.setValue(float(val))
            b.setMinimumWidth(88)
            return b

        def seg_row(title, items, cur):
            r = QHBoxLayout()
            r.setSpacing(3)
            lab_ = QLabel(title)
            lab_.setMinimumWidth(70)
            r.addWidget(lab_)
            grp = QButtonGroup(self)
            for k, t, tip in items:
                b = QPushButton(t)
                b.setObjectName("seg")
                b.setCheckable(True)
                b.setProperty("key", k)
                b.setToolTip(tip)
                grp.addButton(b)
                r.addWidget(b)
                if k == cur:
                    b.setChecked(True)
            r.addStretch(1)
            sv.addLayout(r)
            return grp

        r1 = QHBoxLayout()
        r1.setSpacing(5)
        r1.addWidget(QLabel("Size now"))
        self.sp_now = num_box(st.get('size_now', 500.0), " mm")
        r1.addWidget(self.sp_now)
        r1.addWidget(QLabel("New"))
        self.sp_new = num_box(st.get('size_new', 600.0), " mm")
        r1.addWidget(self.sp_new)
        r1.addWidget(QLabel("or"))
        self.sp_pct = num_box(120.0, " %", 0.1, 100000.0)
        self.sp_pct.setMinimumWidth(78)
        self.sp_pct.setToolTip("How big, as a percentage of now: 120 % = a fifth bigger, 50 % = half size.")
        r1.addWidget(self.sp_pct)
        r1.addStretch(1)
        sv.addLayout(r1)

        r2 = QHBoxLayout()
        r2.setSpacing(3)
        lab_m = QLabel("Size now is")
        lab_m.setMinimumWidth(70)
        r2.addWidget(lab_m)
        self.meas = [0.0, 0.0, 0.0]
        for i, t in enumerate(("Width", "Depth", "Height")):
            b = QPushButton(t)
            b.setObjectName("seg")
            b.setToolTip("Fills Size now with the picked object's %s." % t.lower())
            b.clicked.connect(lambda _=False, i=i: self.use_measure(i))
            r2.addWidget(b)
        r2.addStretch(1)
        sv.addLayout(r2)

        self.stretch_grp = seg_row("Stretch", [
            ("all", "All", "The whole thing grows evenly - the same shape, just bigger."),
            ("x", "Width", "Only the width (left to right) changes."),
            ("y", "Depth", "Only the depth (front to back) changes."),
            ("z", "Height", "Only the height changes.")], st.get('stretch', 'all'))
        self.from_grp = seg_row("Scale from", [
            ("bottom", "Bottom middle", "It stays standing on the same spot."),
            ("middle", "Middle", "It grows out from its middle, up and down as well.")], st.get('scale_from', 'bottom'))
        body.addWidget(self.scale_box)

        self.lbl_size = QLabel("")
        self.lbl_size.setObjectName("small")
        self.lbl_size.setWordWrap(True)
        body.addWidget(self.lbl_size)

        # the sizes and the percentage kept in step
        self._linking = False

        def from_sizes(*_):
            if self._linking:
                return
            self._linking = True
            try:
                self.sp_pct.setValue(self.sp_new.value() / max(1e-9, self.sp_now.value()) * 100.0)
            finally:
                self._linking = False

        def from_pct(*_):
            if self._linking:
                return
            self._linking = True
            try:
                self.sp_new.setValue(self.sp_now.value() * self.sp_pct.value() / 100.0)
            finally:
                self._linking = False
        self.sp_now.valueChanged.connect(from_sizes)
        self.sp_new.valueChanged.connect(from_sizes)
        self.sp_pct.valueChanged.connect(from_pct)
        from_sizes()
        self.result_grp.buttonToggled.connect(lambda *_: self.result_changed())

        self.ck_curved = QCheckBox("Just the curved faces (leave out flat ends)")
        self.ck_curved.setChecked(bool(st.get('curved_only', True)))
        body.addWidget(self.ck_curved)
        self.ck_hide = QCheckBox("Hide the faces I picked afterwards")
        self.ck_hide.setChecked(bool(st.get('hide', False)))
        body.addWidget(self.ck_hide)

        self.info_box = QLabel("Select the faces of a curved surface (or a group) and click Push / pull with the "
                               "mouse: click on the surface, move out (or in) and click again - or type a distance "
                               "and press Enter. Make it bigger keeps it one solid (a cylinder stays a cylinder); "
                               "A shell gives a skin of its own.")
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        body.addWidget(self.info_box)

        # the buttons
        br = QHBoxLayout()
        br.setContentsMargins(12, 4, 12, 0)
        b_mouse = QPushButton("Push / pull with the mouse")
        b_mouse.setObjectName("go")
        b_mouse.setDefault(True)
        b_mouse.setToolTip("Like the ordinary Push/Pull: click on the surface, move out (or in) and click again. "
                           "Or type a distance and press Enter. Esc stops.")
        b_mouse.clicked.connect(lambda: self.tool.start_mouse(self))
        br.addWidget(b_mouse, 1)
        b_go = QPushButton("Typed")
        b_go.setObjectName("plain")
        b_go.setToolTip("Uses the typed thickness straight away (no mouse).")
        b_go.clicked.connect(lambda: self.tool.go(self))
        br.addWidget(b_go)
        self.b_mouse, self.b_go = b_mouse, b_go
        self.b_undo = QPushButton("Undo")
        self.b_undo.setObjectName("plain")
        self.b_undo.setToolTip("Takes back the last one made here, and shows again anything it hid.")
        self.b_undo.setEnabled(bool(getattr(tool, '_made', None)))
        self.b_undo.clicked.connect(lambda: take_back(self.tool, self))
        br.addWidget(self.b_undo)
        try:
            from PySide6.QtGui import QShortcut, QKeySequence
            QShortcut(QKeySequence.Undo, self, activated=lambda: history_step(self, 'undo'))
            QShortcut(QKeySequence.Redo, self, activated=lambda: history_step(self, 'redo'))
            QShortcut(QKeySequence("Ctrl+Y"), self, activated=lambda: history_step(self, 'redo'))
        except Exception:
            pass
        b_info = QPushButton("?")
        b_info.setObjectName("plain")
        b_info.setCheckable(True)
        b_info.setFixedWidth(34)
        b_info.setToolTip("Info: how to use it")
        b_info.toggled.connect(self.info_box.setVisible)
        br.addWidget(b_info)
        try:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self.result_changed)
        except Exception:
            pass
        lay.addLayout(br)

        self.lbl_report = QLabel("Select the faces, then Push / pull with the mouse.")
        self.lbl_report.setWordWrap(True)
        self.lbl_report.setContentsMargins(12, 0, 12, 0)
        lay.addWidget(self.lbl_report)
        self.result_changed()
        self.setMaximumWidth(460)
        self.resize(420, 10)

    def set_step(self, n):
        """Lights up the step you're on; the ones before it get a tick."""
        for d, t, k in self.steps:
            if k < n:
                d.setText("✓")
                d.setStyleSheet("background: #2e7d32; color: white; border-radius: 10px; font-weight: bold;")
                t.setStyleSheet("font-weight: normal;")
            elif k == n:
                d.setText(str(k))
                d.setStyleSheet("background: %s; color: %s; border-radius: 10px; font-weight: bold;" % (GOLD, MAROON_DK))
                t.setStyleSheet("font-weight: bold;")
            else:
                d.setText(str(k))
                d.setStyleSheet("background: white; color: #7d6e5c; border: 1px solid #c9b99c; border-radius: 10px;")
                t.setStyleSheet("color: #6b5d4d; font-weight: normal;")

    def _key(self, grp, default):
        b = grp.checkedButton()
        return b.property("key") if b is not None else default

    def result_changed(self, *_):
        """Making it bigger always keeps the faces joined, and the old one is hidden."""
        res = self._key(self.result_grp, 'grow')
        grow = res in ('grow', 'scale')
        scale = res == 'scale'
        if grow and self._key(self.mode_grp, 'joint') == 'each':
            self.mode_btns['joint'].setChecked(True)
        self.mode_btns['each'].setEnabled(not grow)
        self.ck_hide.setEnabled(not grow or scale)
        if scale:
            self.ck_hide.setText("Hide the old one afterwards (untick to keep it as well)")
        else:
            self.ck_hide.setText("Hide the faces I picked afterwards")
        for b in self.mode_btns.values():
            b.setVisible(not scale)
        for w in (self.sp_dist, self.ck_curved) + tuple(self.side_grp.buttons()):
            w.setEnabled(not scale)
        self.scale_box.setVisible(scale)
        self.lbl_size.setVisible(scale)
        try:
            self.b_mouse.setText("Scale it" if scale else "Push / pull with the mouse")
            self.b_go.setVisible(not scale)
        except Exception:
            pass
        if scale:
            self.measure()

    def measure(self):
        """Shows how big the picked thing is now, and fills Size now with its width."""
        try:
            faces = selected_surface(self.viewport.scene)
        except Exception:
            faces = []
        pts = [q for lo, hs in faces for loop in [lo] + list(hs) for q in loop]
        if not pts:
            self.lbl_size.setText("Pick the object first (click it), then click Scale to size again to measure it.")
            return
        size = [(max(q[i] for q in pts) - min(q[i] for q in pts)) * 1000.0 for i in range(3)]
        self.meas = size
        self.lbl_size.setText("It's %.1f wide x %.1f deep x %.1f high (mm). Click Width, Depth or Height to use one as "
                              "Size now, then type the new size or a percentage." % tuple(size))

    def use_measure(self, i):
        self.measure()
        if self.meas[i] > 0:
            pct = self.sp_pct.value()
            self.sp_now.setValue(round(self.meas[i], 2))
            self.sp_pct.setValue(pct)

    def values(self):
        return dict(dist=float(self.sp_dist.value()), mode=self._key(self.mode_grp, 'joint'),
                    side=self._key(self.side_grp, 'out'), hide=self.ck_hide.isChecked(),
                    curved_only=self.ck_curved.isChecked(), result=self._key(self.result_grp, 'grow'),
                    size_now=float(self.sp_now.value()), size_new=float(self.sp_new.value()),
                    stretch=self._key(self.stretch_grp, 'all'), scale_from=self._key(self.from_grp, 'bottom'))

    def closeEvent(self, e):
        _ui_settings_save(last=self.values())
        super().closeEvent(e)


def _key_int(k):
    for get in (lambda: int(k), lambda: int(k.value)):
        try:
            return get()
        except Exception:
            pass
    return None


def make_pull_tool(owner, dlg, st):
    """The push/pull-with-the-mouse tool (made here, so it gets no menu entry of its own)."""
    keys = {_key_int(getattr(Qt, 'Key_%d' % i)): str(i) for i in range(10)}
    keys[_key_int(Qt.Key_Period)] = '.'
    keys[_key_int(Qt.Key_Comma)] = ','
    keys[_key_int(Qt.Key_Minus)] = '-'
    keys[_key_int(Qt.Key_Backspace)] = 'back'

    def W(p):
        return (float(p.x()), float(p.y()), float(p.z()))

    class _PullTool(Tool):
        name = "Joint push pull - mouse"
        shortcut = None
        uses_snap = True
        wireframe_color = (0.85, 0.55, 0.10, 1.0)

        def on_activate(self, viewport):
            pass

        def on_deactivate(self, viewport):
            pass

        def drag_plane(self, viewport):
            """While pulling: a plane through the start point that holds the push line and faces
            the camera, so the cursor always has somewhere to land (not the ground behind it)."""
            try:
                if st.p0 is None or st.prep['mode'] == 'vector':
                    return None
                cam = getattr(viewport, "camera", None)
                if cam is None:
                    return None
                fw = cam.target - cam.eye()
                n = QVector3D(*st.n0)
                side = fw - n * QVector3D.dotProduct(fw, n)
                if side.length() < 1e-6:
                    return None
                return QVector3D(*st.p0), side.normalized()
            except Exception:
                return None

        def on_hover(self, ctx):
            try:
                vp = ctx.viewport
                proj = getattr(vp, "_project_to_lock_line", None)
                if st.p0 is not None and st.prep['mode'] != 'vector' and proj is not None:
                    # the cursor's pixel read along the push line - smooth at any size
                    q = proj(QVector3D(*st.p0), QVector3D(*st.n0), ctx.screen.x(), ctx.screen.y())
                    st.hover(W(q))
                else:
                    st.hover(W(ctx.world))
                vp.update()
            except Exception:
                try:
                    st.hover(W(ctx.world))
                except Exception:
                    pass

        def on_click(self, ctx):
            try:
                d = st.click(W(ctx.world))
                if d is not None:
                    owner.finish_mouse(dlg, d, st.vec)
                else:
                    ctx.viewport.update()
            except Exception as e:
                dlg.lbl_report.setStyleSheet("color: #b00;")
                dlg.lbl_report.setText("Push pull: %s" % e)

        def on_key(self, viewport, key, modifiers):
            if key == Qt.Key_Escape:
                if st.typed:
                    st.typed = ""
                    viewport.update()
                else:
                    owner.stop_mouse(dlg)
                    dlg.lbl_report.setText("Stopped - nothing made.")
                return True
            if key in (Qt.Key_Return, Qt.Key_Enter):
                if st.p0 is not None and abs(st.d) > 1e-9:
                    owner.finish_mouse(dlg, st.d, st.vec)
                    return True
                return False
            ch = keys.get(_key_int(key))
            if ch is not None and st.key(ch):
                viewport.update()
                return True
            return False

        def status_clause(self):
            return st.status()

        def rubber_band_lines(self):
            try:
                return [(QVector3D(*a), QVector3D(*b)) for a, b in st.lines()]
            except Exception:
                return []
    return _PullTool()


def _command_base():
    try:
        from core.history import Command
        return Command
    except Exception:
        return object


class TakeBack(_command_base()):
    """The plugin's Undo: takes away what it last made and shows again what it hid. (One step
    in IngeTrazo's own undo list too, so Ctrl+Z / Ctrl+Y can put it back.)"""
    keeps_paint = False
    keeps_groups = True

    def __init__(self, groups, hidden):
        self.groups, self.hidden = list(groups), list(hidden)

    def do(self, scene):
        for g in self.groups:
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

    def undo(self, scene):
        for g in self.groups:
            if g not in scene.groups:
                scene.groups.append(g)
        for e in self.hidden:
            try:
                e.hidden = True
            except Exception:
                pass
        try:
            scene.version += 1
        except Exception:
            pass


def take_back(tool, dlg):
    """Undo button: the last thing made goes, and anything it hid comes back."""
    stack = getattr(tool, '_made', None) or []
    if not stack:
        dlg.lbl_report.setStyleSheet("")
        dlg.lbl_report.setText("Nothing to undo.")
        return
    groups, hidden, what = stack.pop()
    try:
        dlg.viewport.history.execute(TakeBack(groups, hidden))
    except Exception as e:
        QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't undo it:\n%s" % e)
        return
    try:
        dlg.viewport.notify_scene_changed()
    except Exception:
        pass
    try:
        dlg.viewport.update()
    except Exception:
        pass
    dlg.lbl_report.setStyleSheet("")
    dlg.lbl_report.setText("Undone: %s." % what)
    dlg.b_undo.setEnabled(bool(stack))


class PutIn(_command_base()):
    """What a push/pull makes, and the hiding of the old one, as ONE step in IngeTrazo's undo
    list - so Ctrl+Z takes the new one away and shows the old one again, and Ctrl+Y puts it back."""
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
                try:
                    e.visible = False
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
                try:
                    e.visible = True
                except Exception:
                    pass
        try:
            scene.version += 1
        except Exception:
            pass


def history_step(dlg, which):
    """Ctrl+Z / Ctrl+Y pressed while this window is in front: passed on to IngeTrazo's own undo."""
    try:
        hist = dlg.viewport.history
        getattr(hist, which)()
    except Exception as e:
        dlg.lbl_report.setStyleSheet("color: #b00;")
        dlg.lbl_report.setText("Couldn't %s: %s" % ("undo" if which == 'undo' else "redo", e))
        return
    try:
        dlg.viewport.notify_scene_changed()
    except Exception:
        pass
    try:
        dlg.viewport.update()
    except Exception:
        pass
    dlg.lbl_report.setStyleSheet("")
    dlg.lbl_report.setText("Undone (Ctrl+Y puts it back)." if which == 'undo' else "Put back.")


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))


class JointPushPullTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+J"
    description = "Push/pull a curved surface all in one go, the faces staying joined: thickens it into a solid."
    _dialog = None

    def on_activate(self, viewport):
        dlg = JointPushPullTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        dlg = PushPullDialog(viewport, self)
        JointPushPullTool._dialog = dlg
        dlg.finished.connect(lambda *_: setattr(JointPushPullTool, '_dialog', None))
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    def start_mouse(self, dlg):
        v = dlg.values()
        if v.get('result') == 'scale':
            return self.scale_it(dlg)
        _ui_settings_save(last=v)
        scene = getattr(dlg.viewport, 'scene', None)
        faces = selected_surface(scene) if scene is not None else []
        if not faces:
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText("Nothing to push: select the faces of the surface (or a group) first.")
            return
        rep = {}
        prep = prepare(faces, v['mode'], v.get('curved_only', True), rep)
        if not prep['wf']:
            dlg.lbl_report.setText("Those faces couldn't be read.")
            return
        self._mouse = dict(prep=prep, rep=rep, nfaces=len(faces), v=v,
                           picked=list(_items(getattr(scene, 'selection', None))))
        try:
            tool = make_pull_tool(self, dlg, PullState(prep, v['side']))
            dlg.viewport.set_active_tool(tool)
            dlg.viewport.setFocus()
        except Exception as e:
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText("Couldn't start the mouse push/pull: %s" % e)
            return
        dlg.set_step(3)
        dlg.lbl_report.setStyleSheet("")
        dlg.lbl_report.setText("Click on the surface, move out (or in) and click again - or type a distance and "
                               "press Enter. Esc stops.")

    def stop_mouse(self, dlg):
        try:
            act = getattr(dlg.viewport.window(), "_activate_tool", None)
            if callable(act):
                act("select")
            else:
                dlg.viewport.set_active_tool(None)
        except Exception:
            pass

    def finish_mouse(self, dlg, dist_m, vec=None):
        m = getattr(self, '_mouse', None)
        self.stop_mouse(dlg)
        if not m or abs(dist_m) < 1e-7:
            return
        v = m['v']
        if v['mode'] == 'vector' and vec is None:
            dlg.lbl_report.setText("Vector needs a direction: move the mouse the way you want it to go.")
            return
        solids = make(m['prep'], dist_m, v['side'], v.get('result', 'shell'), vec if v['mode'] == 'vector' else None)
        self.after(dlg, solids, abs(dist_m) * 1000.0, m['nfaces'], m['rep'], v, m['picked'])
        try:
            dlg.viewport.window().activateWindow()
            dlg.viewport.setFocus()
        except Exception:
            pass

    def go(self, dlg):
        v = dlg.values()
        if v.get('result') == 'scale':
            return self.scale_it(dlg)
        if v['mode'] == 'vector':
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText("Vector needs a direction: use Push / pull with the mouse (you can still type the "
                                   "distance after the first click).")
            return
        _ui_settings_save(last=v)
        scene = getattr(dlg.viewport, 'scene', None)
        faces = selected_surface(scene) if scene is not None else []
        if not faces:
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText("Nothing to push: select the faces of the surface (or a group) first.")
            return
        rep = {}
        try:
            solids = push_pull(faces, v['dist'] * 0.001, v['mode'], v['side'], rep, v.get('curved_only', True),
                               v.get('result', 'shell'))
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't do it: %s" % e)
            return
        if not solids:
            dlg.lbl_report.setText("Those faces couldn't be read.")
            return
        self.after(dlg, solids, v['dist'], len(faces), rep, v, list(_items(getattr(scene, 'selection', None))))

    def scale_it(self, dlg):
        """Scale to size: everything picked grown (or shrunk) evenly by new / now, standing on the
        same spot (scaled from the middle of its bottom). One solid, the old one hidden."""
        v = dlg.values()
        _ui_settings_save(last=v)
        scene = getattr(dlg.viewport, 'scene', None)
        faces = selected_surface(scene) if scene is not None else []
        if not faces:
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText("Nothing to scale: click the object (or its group) first.")
            return
        now, new = float(v['size_now']), float(v['size_new'])
        if now <= 0 or new <= 0:
            dlg.lbl_report.setText("Type the size it is now and the size you want.")
            return
        f = new / now
        how = v.get('stretch', 'all')
        fs = [f if how in ('all', ax) else 1.0 for ax in ('x', 'y', 'z')]
        pts = [q for lo, hs in faces for loop in [lo] + list(hs) for q in loop]
        cx = (max(q[0] for q in pts) + min(q[0] for q in pts)) / 2.0
        cy = (max(q[1] for q in pts) + min(q[1] for q in pts)) / 2.0
        if v.get('scale_from', 'bottom') == 'middle':
            cz = (max(q[2] for q in pts) + min(q[2] for q in pts)) / 2.0
        else:
            cz = min(q[2] for q in pts)

        def sc(q):
            return (cx + (q[0] - cx) * fs[0], cy + (q[1] - cy) * fs[1], cz + (q[2] - cz) * fs[2])
        sol = [([sc(q) for q in lo], [[sc(q) for q in h] for h in hs]) for lo, hs in faces]
        picked = list(_items(getattr(scene, 'selection', None)))
        self._put = None
        self._just_made = []
        nf = self.add_to_scene(dlg.viewport, "Scaled x%.3f" % f, [("Grown", sol)], picked if v['hide'] else [])
        if nf is None:
            return
        hid = list(self._put.hidden) if self._put is not None else []
        if not hasattr(self, '_made'):
            JointPushPullTool._made = []
        self._made.append((list(self._just_made), hid, "the scale"))
        dlg.b_undo.setEnabled(True)
        dlg.set_step(4)
        dlg.lbl_report.setStyleSheet("color: #2e7d32;")
        what = {'all': "everything the same shape", 'x': "width only", 'y': "depth only",
                'z': "height only"}.get(how, "")
        dlg.lbl_report.setText("Scaled %.2f -> %.2f mm (%.1f %%, %s); %s. Ctrl+Z takes it back." % (
            now, new, f * 100.0, what, "the old one is hidden" if v['hide'] else "the old one is kept"))
        try:
            dlg.viewport.update()
            dlg.viewport.window().activateWindow()
            dlg.viewport.setFocus()
        except Exception:
            pass
        try:
            scene.clear_selection()
            for g in self._just_made:
                scene.selection.add(g)
            dlg.viewport.update()
        except Exception:
            pass
        dlg.measure()

    def after(self, dlg, solids, dist_mm, nfaces, rep, v, picked):
        self._just_made = []
        grown = bool(solids) and solids[0][0] == "Grown"
        to_hide = list(picked) if (v['hide'] or grown) else []
        self._put = None
        nf = self.add_to_scene(dlg.viewport, "Push-pull %.2f mm" % dist_mm, solids, to_hide)
        if nf is None:
            return
        hid = list(self._put.hidden) if self._put is not None else []
        hidden = len(hid)
        try:
            dlg.viewport.update()
        except Exception:
            pass
        if grown:
            msg = "Made it %.2f mm bigger all round (one solid)" % dist_mm
        else:
            msg = "Made a %.2f mm thick solid from %d face%s" % (dist_mm, nfaces, "" if nfaces == 1 else "s")
        if len(solids) > 1:
            msg += " (%d solids, one per face)" % len(solids)
        if v.get('result') == 'grow' and not grown:
            msg = ("Couldn't make it bigger - the faces you picked aren't a whole shape, so it made a shell "
                   "instead. Pick the whole object (or its group) to make it bigger. " + msg)
        if rep.get('left_out'):
            msg += "; %d flat face%s left out (untick 'Just the curved faces' to include them)" % (
                rep['left_out'], "" if rep['left_out'] == 1 else "s")
        if rep.get('turned'):
            msg += "; %d face%s facing the wrong way turned round first" % (rep['turned'],
                                                                           "" if rep['turned'] == 1 else "s")
        if hidden:
            msg += "; the old one is hidden" if grown else "; the faces you picked are hidden"
        if not hasattr(self, '_made'):
            JointPushPullTool._made = []
        self._made.append((list(self._just_made), hid, "the %.2f mm push/pull" % dist_mm))
        dlg.b_undo.setEnabled(True)
        dlg.set_step(4)
        dlg.lbl_report.setStyleSheet("color: #2e7d32;")
        dlg.lbl_report.setText(msg + ".")

    def add_to_scene(self, viewport, name, solids, to_hide=()):
        stats = {'faces': 0, 'errors': 0, 'err': None}
        tol = 1e-7

        def mesh_of(sol):
            from core.mesh import Mesh
            mesh = Mesh()
            verts = {}

            def vx(p):
                k = (round(p[0] / tol), round(p[1] / tol), round(p[2] / tol))
                if k not in verts:
                    verts[k] = VertexWrapper(*p)
                return verts[k]
            for outer, holes in sol:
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
                    stats['errors'] += 1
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
            kids = [make_group(Group, mesh_of(sol), nm) for nm, sol in solids if sol]
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be made (%s)." % stats['err'])
            top = kids[0] if len(kids) == 1 else None
            if top is not None:
                top.name = name
            else:
                try:
                    top = Group(name=name)
                    if hasattr(top, 'adopt'):
                        top.adopt(kids)
                    else:
                        top.children = kids
                    top.component = False
                except Exception:
                    top = None
            out = []
            for g in ([top] if top is not None else kids):
                _ed3d_organise(scene, g)
                scene.groups.append(g)
                self._just_made.append(g)
                out.append(g)
            return out
        try:
            self._put = PutIn(mutate, to_hide)
            viewport.history.execute(self._put)
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add it:\n%s" % e)
            return None
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        return stats['faces']


def run(viewport=None):
    JointPushPullTool().on_activate(viewport)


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
