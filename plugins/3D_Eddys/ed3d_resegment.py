# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Resegment for IngeTrazo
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
3D Resegment - give a push-pulled round shape more (or fewer) segments, after it's made.

Drew a 24-segment circle, push-pulled it up, and now want it rounder? Select it (the group,
or all its faces), type how many segments a full circle should have (say 50) and click
Resegment. It finds the curves in the shape - whole circles, part circles, the round ends of
a slot, a D shape, the hole in a tube - and rebuilds the shape the same size and height with
that many segments; the straight parts stay exactly as they were. The old one is hidden.

It works on anything drawn flat and push-pulled up (a prism: the same shape all the way up).
Ctrl+Alt+Shift+R.
"""

import math
import os
import json
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtCore import Qt
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QCheckBox, QSpinBox,
                               QPushButton, QLabel, QMessageBox)

PLUGIN_NAME = "3D Resegment"
VERSION = "1.9"  # 1.9: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; 1.8: tick boxes show a white tick when ticked (a plain maroon box wasn't clear); 1.7: the old one really disappears when it is a group (it was hidden but still drawn until the view refreshed); the Triangle / Square / Hexagon / Octagon buttons are gone - type any number of sides; 1.6: hiding the old one works on loose shapes too (not in a group) - the old one is kept as a hidden group, so it doesn't stay showing under the new one; 1.5: changes the shape too - a regular shape (triangle, square, hexagon, octagon...) counts as a circle, so a hexagon can become a triangle, a square, an octagon or a round, and a cylinder any of those; quick buttons for 3, 4, 6 and 8 sides; 1.4: the version number is only in the title bar now, not the maroon header;  # 1.3: only the main button is gold (small buttons like Swap and Copy were turning gold and their words were cut off);  # 1.2: quick buttons for 24, 36, 48, 72 and 96 segments, and the new look - maroon header with its gold icon and version, cream background, maroon tabs and a gold main button; 1.1: an Undo button - takes away the last one made and brings back the old one; 1.0: rebuilds a push-pulled shape with more (or fewer) segments in its curves
UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_resegment.json")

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


def area2(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                     for i in range(len(poly)))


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
    return out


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


def plate(outline, holes, O, U, V, W, t0, t1):
    """A flat piece: a 2D outline (with holes) drawn in the plane through O spanned by U and V,
    standing from t0 to t1 along W."""
    outline = clean(outline)
    if outline is None or t1 - t0 < 1e-6:
        return None
    if area2(outline) < 0:
        outline = outline[::-1]
    hs = []
    for h in holes or []:
        h = clean(h)
        if h is None:
            continue
        hs.append(h if area2(h) < 0 else h[::-1])

    def P(u, v, w):
        return (O[0] + U[0] * u + V[0] * v + W[0] * w,
                O[1] + U[1] * u + V[1] * v + W[1] * w,
                O[2] + U[2] * u + V[2] * v + W[2] * w)
    faces = [([P(u, v, t1) for u, v in outline], [[P(u, v, t1) for u, v in h] for h in hs]),
             ([P(u, v, t0) for u, v in reversed(outline)], [[P(u, v, t0) for u, v in reversed(h)] for h in hs])]
    for loop in [outline] + hs:
        n = len(loop)
        for i in range(n):
            (a, b), (c, d) = loop[i], loop[(i + 1) % n]
            faces.append(([P(a, b, t0), P(c, d, t0), P(c, d, t1), P(a, b, t1)], []))
    # the handedness of U, V, W decides which way round the faces are: put them outward
    if v_dot(v_cross(U, V), W) < 0:
        faces = [(list(reversed(o)), [list(reversed(h)) for h in hs_]) for o, hs_ in faces]
    return fixed(faces)


# ---------------------------------------------------------------------------
# The shape: a prism (a flat drawing push-pulled up)
# ---------------------------------------------------------------------------
def selected_shapes(scene):
    """[(name, faces, the thing picked)] - each group picked is a shape of its own; loose faces
    picked together are one shape."""
    out, loose, loose_ents = [], [], []
    for e in _items(getattr(scene, 'selection', None)):
        if _is_face(e) or (getattr(e, 'mesh', None) is None and getattr(e, 'vertices', None) is not None):
            fl = _face_loops(e)
            if fl:
                loose.append(fl)
                loose_ents.append(e)
            continue
        if getattr(e, 'mesh', None) is not None or _kids(e):
            faces = []
            for g, m in _placements(e):
                for f in _items(getattr(getattr(g, 'mesh', None), 'faces', None)):
                    fl = _face_loops(f, m)
                    if fl:
                        faces.append(fl)
            if faces:
                out.append((str(getattr(e, 'name', '') or "Shape"), faces, [e]))
    if loose:
        out.append(("Shape", loose, loose_ents))
    return out


def area_vec(pts):
    nx = ny = nz = 0.0
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return (nx / 2, ny / 2, nz / 2)


def find_prism(pts, wf):
    """(base face, axis, height) if the shape is the same all the way up, else None. The base is
    the end facing down the axis; the top faces up it; every other face stands square between."""
    info = []
    for k, (lo, hs) in enumerate(wf):
        a = area_vec([pts[i] for i in lo])
        for h in hs:
            ah = area_vec([pts[i] for i in h])
            a = v_add(a, ah)
        info.append((v_len(a), v_norm(a), k))
    info.sort(key=lambda t: -t[0])
    for area, n, k in info[:8]:
        for area2_, n2, k2 in info:
            if k2 == k or v_dot(n, n2) > -0.9999 or abs(area2_ - area) > 0.01 * area:
                continue
            lo1, lo2 = wf[k][0], wf[k2][0]
            if len(lo1) != len(lo2) or len(wf[k][1]) != len(wf[k2][1]):
                continue
            # everything else stands square to the ends
            if all(abs(v_dot(info_n, n)) < 0.01 for _a, info_n, kk in info if kk not in (k, k2)):
                h = v_dot(v_sub(pts[lo1[0]], pts[lo2[0]]), n)
                if h > 1e-9:
                    return k2, n, h                 # k2 faces -n: the base; n points up to the top
                if h < -1e-9:
                    return k, v_mul(n, -1.0), -h
    return None


# ---------------------------------------------------------------------------
# Finding the curves in an outline, and putting more segments in them
# ---------------------------------------------------------------------------
def _turn(a, b):
    """The signed angle from direction a to direction b (2D)."""
    return math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])


def fit_circle(ps):
    """Centre and radius of the circle through the points (least squares)."""
    n = len(ps)
    mx = sum(p[0] for p in ps) / n
    my = sum(p[1] for p in ps) / n
    suu = svv = suv = suuu = svvv = suvv = svuu = 0.0
    for x, y in ps:
        u, v = x - mx, y - my
        suu += u * u
        svv += v * v
        suv += u * v
        suuu += u * u * u
        svvv += v * v * v
        suvv += u * v * v
        svuu += v * u * u
    det = suu * svv - suv * suv
    if abs(det) < 1e-30:
        return None
    rhs1 = 0.5 * (suuu + suvv)
    rhs2 = 0.5 * (svvv + svuu)
    uc = (rhs1 * svv - rhs2 * suv) / det
    vc = (suu * rhs2 - suv * rhs1) / det
    c = (uc + mx, vc + my)
    r = sum(math.hypot(x - c[0], y - c[1]) for x, y in ps) / n
    return c, r


def find_arcs(P):
    """The curves in a closed outline: [(first point, last point, number of edges)] - point
    numbers along the outline - or 'circle' if the whole outline is one round curve. A curve is
    a run of at least 3 equal edges turning by the same small angle at each corner."""
    n = len(P)
    if n < 3:
        return []
    if regular_polygon(P):
        return 'circle'
    if n < 5:
        return []
    E = [(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    Ls = [math.hypot(*e) for e in E]
    if min(Ls) < 1e-12:
        return []
    t = [_turn(E[i - 1], E[i]) for i in range(n)]          # turn at point i (between edges i-1 and i)

    def alike(i, j):
        a, b = t[i], t[j]
        if a * b <= 0 or abs(a) < math.radians(0.3) or abs(a) > math.radians(60):
            return False
        if abs(a - b) > max(math.radians(0.5), 0.08 * abs(a)):
            return False
        # the edges either side of point i and of point j are all about the same length
        ls = (Ls[i - 1], Ls[i], Ls[j - 1], Ls[j])
        return max(ls) - min(ls) <= 0.03 * max(ls)
    arc_pt = [alike(i, i) for i in range(n)]
    if all(arc_pt) and all(alike(i, (i + 1) % n) for i in range(n)):
        return 'circle'
    # start somewhere that isn't in a curve, then gather the runs
    start = next((i for i in range(n) if not arc_pt[i]), None)
    if start is None:
        return []
    runs, cur = [], []
    for k in range(1, n + 1):
        i = (start + k) % n
        if arc_pt[i] and (not cur or alike(cur[-1], i)):
            cur.append(i)
        else:
            if len(cur) >= 2:
                runs.append(cur)
            cur = [i] if arc_pt[i] else []
    if len(cur) >= 2:
        runs.append(cur)
    # a run of turning points j..k: the curve goes from the point before j to the point after k
    return [((r[0] - 1) % n, (r[-1] + 1) % n, len(r) + 1) for r in runs]


def regular_polygon(P):
    """True if the outline is a regular shape - every side the same length, every corner the
    same turn (a triangle, square, hexagon, octagon... or a many-sided circle)."""
    n = len(P)
    if n < 3:
        return False
    E = [(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    Ls = [math.hypot(*e) for e in E]
    if min(Ls) < 1e-12 or max(Ls) - min(Ls) > 0.02 * max(Ls):
        return False
    t = [_turn(E[i - 1], E[i]) for i in range(n)]
    want = 2 * math.pi / n
    return all(abs(abs(a) - want) < math.radians(1.0) for a in t) and (all(a > 0 for a in t) or all(a < 0 for a in t))


def resegment_loop(P, seg, report):
    """The outline with every curve given 'seg' segments for a full circle (in proportion for
    part of one). Straight parts and the ends of each curve stay exactly where they were."""
    arcs = find_arcs(P)
    if not arcs:
        return P
    n = len(P)
    if arcs == 'circle':
        fit = fit_circle(P)
        if fit is None:
            return P
        (cx, cy), r = fit
        a0 = math.atan2(P[0][1] - cy, P[0][0] - cx)
        sgn = 1.0 if area2(P) > 0 else -1.0
        names = {3: "a triangle", 4: "a square", 5: "a pentagon", 6: "a hexagon", 8: "an octagon"}
        report.append("%s to %s" % (names.get(n, "a circle of %d sides" % n), names.get(seg, "%d sides" % seg)))
        return [(cx + r * math.cos(a0 + sgn * 2 * math.pi * k / seg), cy + r * math.sin(a0 + sgn * 2 * math.pi * k / seg))
                for k in range(seg)]
    replace = {}
    for i0, i1, m in arcs:
        idx = [(i0 + k) % n for k in range(m + 1)]
        fit = fit_circle([P[i] for i in idx])
        if fit is None:
            continue
        (cx, cy), r = fit
        a0 = math.atan2(P[i0][1] - cy, P[i0][0] - cx)
        sweep = sum(_turn((P[idx[k + 1]][0] - P[idx[k]][0], P[idx[k + 1]][1] - P[idx[k]][1]),
                          (P[idx[k + 2]][0] - P[idx[k + 1]][0], P[idx[k + 2]][1] - P[idx[k + 1]][1]))
                    for k in range(m - 1))
        sweep = sweep * m / max(1, m - 1)                  # m edges turn m times round the centre
        new_m = max(2, int(round(seg * abs(sweep) / (2 * math.pi))))
        pts = [(cx + r * math.cos(a0 + sweep * k / new_m), cy + r * math.sin(a0 + sweep * k / new_m))
               for k in range(1, new_m)]
        replace[i0] = (idx[1:-1], pts)
        report.append("a curve of %.0f°, %d segments to %d" % (abs(math.degrees(sweep)), m, new_m))
    out, skip = [], set()
    for i0, (gone, _p) in replace.items():
        skip.update(gone)
    for i in range(n):
        if i in skip:
            continue
        out.append(P[i])
        if i in replace:
            out.extend(replace[i][1])
    return out


def resegment(faces, seg):
    """The shape rebuilt with 'seg' segments in its curves: (solid, report lines), or (None, why)."""
    pts, wf = weld(faces)
    pr = find_prism(pts, wf)
    if pr is None:
        return None, ("it isn't the same shape all the way up (it needs to be a flat drawing push-pulled up, "
                      "with its ends flat)")
    base, axis, h = pr
    lo, hs = wf[base]
    O = pts[lo[0]]
    U = v_norm(v_sub(pts[lo[1]], pts[lo[0]]))
    U = v_norm(v_sub(U, v_mul(axis, v_dot(U, axis))))
    Wv = v_cross(axis, U)

    def to2(p):
        d = v_sub(p, O)
        return (v_dot(d, U), v_dot(d, Wv))
    report = []
    outer = resegment_loop([to2(pts[i]) for i in lo], seg, report)
    holes = [resegment_loop([to2(pts[i]) for i in hl], seg, report) for hl in hs]
    if not report:
        return None, "no curves were found in it (a curve needs at least 3 equal segments)"
    sol = plate(outer, holes, O, U, Wv, axis, 0.0, h)
    if sol is None:
        return None, "its outline couldn't be rebuilt"
    return sol, report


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
    "@sp_seg": "How many segments a whole circle gets. Part of a circle gets its share (a half circle, half "
               "as many). More is rounder but heavier; 48 to 72 is plenty for most printing.",
    "@ck_hide": "Hide the old shape once the new one's made (Show all brings it back).",
}


def _settings():
    try:
        with open(UI_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _settings_save(**kw):
    d = _settings()
    d.update(kw)
    try:
        with open(UI_FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
    except Exception:
        pass


class ResegmentDialog(QDialog):
    def __init__(self, viewport, tool):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        st = _settings()
        lay = QVBoxLayout(self)
        self.info_box = QLabel("Select a round shape you've push-pulled up (its group, or all its faces), type "
                               "how many segments a whole circle should have and click Resegment. The curves are "
                               "rebuilt with that many segments - whole circles, part circles, the round ends of a "
                               "slot, the hole in a tube - and the straight parts stay exactly as they were. It "
                               "stays the same size and height.")
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)
        fl = QFormLayout()
        self.sp_seg = QSpinBox()
        self.sp_seg.setRange(3, 720)
        self.sp_seg.setValue(int(st.get('seg', 48)))
        fl.addRow("Sides (segments for a whole circle)", self.sp_seg)
        chips = QHBoxLayout()
        chips.setSpacing(4)
        for n_ in (24, 36, 48, 72, 96):
            c = QPushButton(str(n_))
            c.setToolTip("%d segments for a whole circle" % n_)
            c.setFixedWidth(46)
            c.clicked.connect(lambda _=False, n_=n_: self.sp_seg.setValue(n_))
            chips.addWidget(c)
        chips.addStretch(1)
        fl.addRow("Round", chips)
        self.ck_hide = QCheckBox("Hide the old one")
        self.ck_hide.setChecked(bool(st.get('hide', True)))
        fl.addRow(self.ck_hide)
        lay.addLayout(fl)
        self.lbl_report = QLabel("Select the shape, then Resegment.")
        self.lbl_report.setWordWrap(True)
        lay.addWidget(self.lbl_report)
        row = QHBoxLayout()
        b_go = QPushButton("Resegment")
        b_go.setDefault(True)
        self.b_undo = QPushButton("Undo")
        self.b_undo.setToolTip("Takes back the last one made here, and shows again anything it hid.")
        self.b_undo.setEnabled(bool(getattr(tool, '_made', None)))
        self.b_undo.clicked.connect(lambda: take_back(self.tool, self))
        row.addWidget(self.b_undo)
        b_info = QPushButton("Info")
        b_info.setCheckable(True)
        b_close = QPushButton("Close")
        row.addWidget(b_go)
        row.addStretch(1)
        row.addWidget(b_info)
        row.addWidget(b_close)
        lay.addLayout(row)
        b_go.clicked.connect(lambda: self.tool.go(self))
        b_info.toggled.connect(self.info_box.setVisible)
        b_close.clicked.connect(self.close)

    def closeEvent(self, e):
        _settings_save(seg=int(self.sp_seg.value()), hide=self.ck_hide.isChecked())
        super().closeEvent(e)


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


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))


class ResegmentTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+R"
    description = "Give a push-pulled round shape more (or fewer) segments, after it's made."
    _dialog = None

    def on_activate(self, viewport):
        dlg = ResegmentTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        dlg = ResegmentDialog(viewport, self)
        ResegmentTool._dialog = dlg
        dlg.finished.connect(lambda *_: setattr(ResegmentTool, '_dialog', None))
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        eddy_remaster(dlg, 'Resegment', "Make round shapes rounder, after they're made", 'resegment', VERSION)
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    def go(self, dlg):
        seg = int(dlg.sp_seg.value())
        hide = dlg.ck_hide.isChecked()
        _settings_save(seg=seg, hide=hide)
        scene = getattr(dlg.viewport, 'scene', None)
        shapes = selected_shapes(scene) if scene is not None else []
        if not shapes:
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText("Nothing selected: select the shape (its group, or all its faces) first.")
            return
        made, lines, bad = [], [], []
        for name, faces, ents in shapes:
            try:
                sol, rep = resegment(faces, seg)
            except Exception as e:
                sol, rep = None, str(e)
            if sol is None:
                bad.append("%s: %s" % (name, rep))
                continue
            nm = name.split(" (")[0] + " (%d segments)" % seg
            made.append((nm, sol, ents))
            lines += rep
        self._just_made, hid = [], []
        for nm, sol, ents in made:
            loose = [e for e in ents if _is_face(e)] if hide else []
            whole = [e for e in ents if not _is_face(e)] if hide else []
            stats = {}
            if self.add_to_scene(dlg.viewport, nm, sol, old_faces=loose, old_groups=whole,
                                 stats_out=stats) is None:
                return
            if stats.get('old_group') is not None:
                hid.append(stats['old_group'])
            hid.extend(stats.get('hid', []))
        if made:
            if not hasattr(self, '_made'):
                ResegmentTool._made = []
            self._made.append((list(self._just_made), hid, "the resegment to %d" % seg))
            dlg.b_undo.setEnabled(True)
        try:
            dlg.viewport.update()
        except Exception:
            pass
        if made:
            msg = "Done - %s." % "; ".join(lines)
            if hide:
                msg += " The old one is hidden."
            if bad:
                msg += "  Left alone: " + "; ".join(bad)
            dlg.lbl_report.setStyleSheet("color: #2e7d32;")
        else:
            msg = "Couldn't do it: " + "; ".join(bad)
            dlg.lbl_report.setStyleSheet("color: #b00;")
        dlg.lbl_report.setText(msg)

    def add_to_scene(self, viewport, name, sol, old_faces=None, old_groups=None, stats_out=None):
        stats = {'faces': 0, 'err': None, 'hid': []}
        tol = 1e-9

        def mutate(scene):
            from core.mesh import Mesh
            from core.group import Group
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
                    stats['err'] = e
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be made (%s)." % stats['err'])
            try:
                g = Group(mesh, name=name)
            except TypeError:
                g = Group(name)
                g.mesh = mesh
            try:
                g.name = name
            except Exception:
                pass
            g.component = False
            _ed3d_organise(scene, g)
            scene.groups.append(g)
            self._just_made.append(g)
            for e in old_groups or ():
                # hidden in the same step, so the view redraws without it
                try:
                    e.hidden = True
                    stats['hid'].append(e)
                    scene.selection.discard(e)
                except Exception:
                    pass
            if old_faces:
                # the old loose shape: kept as a hidden group (loose faces can't be hidden),
                # and taken out of the loose geometry so it doesn't show under the new one
                old = Mesh()
                for f in old_faces:
                    try:
                        outer = [VertexWrapper(*_pos(v)) for v in f.loop]
                        holes = [[VertexWrapper(*_pos(v)) for v in h] for h in (f.hole_loops or ())]
                        if holes:
                            try:
                                old.add_face(outer, holes)
                            except TypeError:
                                f2 = old.add_face(outer)
                                for h in holes:
                                    old.add_hole(f2, h)
                        else:
                            old.add_face(outer)
                    except Exception:
                        pass
                og = Group(old, name=name.split(" (")[0] + " (old)")
                og.component = False
                og.hidden = True
                scene.groups.append(og)
                m = scene.mesh
                edges = set()
                for f in old_faces:
                    for lp in [list(f.loop)] + [list(h) for h in (f.hole_loops or ())]:
                        for i in range(len(lp)):
                            e = m.find_edge(lp[i], lp[(i + 1) % len(lp)])
                            if e is not None:
                                edges.add(e)
                    m.remove_face(f)
                    scene.selection.discard(f)
                for e in edges:
                    if not e.faces:
                        try:
                            m.remove_edge(e)
                        except Exception:
                            pass
                        scene.selection.discard(e)
                stats['old_group'] = og
        try:
            viewport.history.execute(SnapshotImport(mutate))
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add it:\n%s" % e)
            return None
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        if stats_out is not None:
            stats_out.update(stats)
        return stats['faces']


def run(viewport=None):
    ResegmentTool().on_activate(viewport)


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
