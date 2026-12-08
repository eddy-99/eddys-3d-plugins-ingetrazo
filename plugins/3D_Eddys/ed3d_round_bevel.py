# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Round & Bevel for IngeTrazo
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
3D Round & Bevel - round over, chamfer, cove or mould the edges of a solid, picking just the
edges you want, for IngeTrazo.

  1. Pick the edges: click them one by one (click again to take one off), click a face to
     take all its edges, or use the quick buttons - all edges, top edges, bottom edges,
     upright edges, sharp edges.
  2. Choose the shape (round over, chamfer, cove, ogee, round with flats, steps, cornice,
     crown) and the size - how far it cuts back into each face, in mm.
  3. Round it. Undo takes it back (Ctrl+Z does too).

It uses IngeTrazo's own Fillet 3D engine underneath, so box corners where three rounded
edges meet are filled properly (round, or a flat cut). The edges must be loose or in an
open group: double-click a group to open it first.
Ctrl+Alt+Shift+E.
"""

import math
import os
import json
from tools.base import Tool
from PySide6.QtCore import Qt
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QMessageBox, QWidget,
                               QDoubleSpinBox, QSpinBox)

PLUGIN_NAME = "3D Round & Bevel"
VERSION = "2.0"  # 2.0: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; 1.9: the slider works on Ogee too (more hollow - more round) and on Round + flats (a small round with big flats - a big round); it remembers where you had it for each shape; 1.8: a Curve slider (hollow - straight - round - full) for Round over, Chamfer and Cove; Keep adjusting the last one - after Round it, change the size, curve, segments or shape and it re-does it on the model straight away; 1.7: the shape tiles keep their size (they were squashed over each other when the window was short); 1.6: when IngeTrazo can only do the first of the two goes (the uprights and top edges of one face of a hexagon), nothing is changed and it says why, rather than leaving it half done; the second go only takes the edges you picked; 1.5: shapes with corners IngeTrazo cannot round in one go (a hexagon, an octagon) are done in two goes in one step - the edges running the same way first, then the edges round the ends; 1.4: Your own shape - draw the outline of the edge yourself (click to add a point, drag to move, double-click for round or sharp, right-click to take off), name it and keep it, or start from any of the shapes; 1.3: drag a box to pick, as with the Select tool (only edges that can be rounded count, so smooth seams are left out); picking with the ordinary Select tool updates the count too; 1.2: Keep the flat faces separate (on to start with) - after rounding, a click on a flat face picks just that face, not the whole shape (the round itself still picks as one); 1.1: the size box has no squashed little up/down arrows at its end (type it, or roll the mouse wheel over it); 1.0: pick edges by clicking (or whole faces, or all / top / bottom / upright / sharp edges), eight shapes with pictures, size in mm, box corners round or cut, a live preview, Undo; the new look

UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_round_bevel.json")
DEFAULTS = dict(shape='round', size=1.0, segments=8, corners='round', sharp=30.0, separate=True, adjust=True)
#: IngeTrazo joins points closer than this (0.1 mm): smaller rounds can't be made cleanly.
WELD_M = 1e-4


def _arc_controls(concave):
    """A quarter circle as control points from (1, 0) to (0, 1) - round over (bulging out
    to the old edge) or cove (hollowed in from it)."""
    pts = [(1.0, 0.0, False)]
    for k in (1, 2, 3, 4, 5):
        a = math.pi / 12.0 * k
        if concave:
            pts.append((1.0 - math.sin(a), 1.0 - math.cos(a), True))
        else:
            pts.append((math.cos(a), math.sin(a), True))
    return pts + [(0.0, 1.0, False)]


def _ogee_controls(k=0.5):
    """An S: a round out of the first face, then a hollow into the second. k (0.15-0.85) is
    how much of it is the round - small k mostly hollow, big k mostly round."""
    k = max(0.15, min(0.85, float(k)))
    pts = [(1.0, 0.0, False)]
    for t in (1, 2, 3):
        a = math.pi / 8.0 * t
        pts.append((1.0 - k + k * math.cos(a), k * math.sin(a), True))
    pts.append((1.0 - k, k, True))
    r = 1.0 - k
    for t in (1, 2, 3):
        a = math.pi / 8.0 * t
        pts.append((1.0 - k - r * math.sin(a), 1.0 - r * math.cos(a), True))
    return pts + [(0.0, 1.0, False)]


def _flats_controls(r=0.5):
    """A round of radius r (0.15-0.95 of the size) with a flat run on each side."""
    r = max(0.15, min(0.95, float(r)))
    pts = [(1.0, 0.0, False), (1.0, 1.0 - r, False)]
    for t in (1, 2, 3):
        a = math.pi / 8.0 * t
        pts.append((1.0 - r + r * math.cos(a), 1.0 - r + r * math.sin(a), True))
    return pts + [(1.0 - r, 1.0, False), (0.0, 1.0, False)]


# (key, tile name, what it does, how it's made: profile / shape / segments)
SHAPES = [
    ('round', "Round over", "A plain rounded edge - a quarter circle.", dict(profile=0.5)),
    ('chamfer', "Chamfer", "A flat cut across the edge, at 45 degrees on a square edge.",
     dict(profile=0.25, segments=1)),
    ('cove', "Cove", "A hollow - the edge scooped out in a quarter circle.", dict(shape='cove')),
    ('ogee', "Ogee", "An S shape: rounded out from one face, hollowed into the other (like a "
                     "mantelpiece or a plinth).", dict(shape='ogee')),
    ('flats', "Round + flats", "A round with a little flat step each side - keeps the round crisp.",
     dict(shape='flats')),
    ('steps', "Steps", "Square steps down the edge.", dict(shape='steps', segments=4)),
    ('cornice', "Cornice", "A cornice moulding - for the top of a wall or a chimney.",
     dict(shape='cornice')),
    ('crown', "Crown", "A crown moulding.", dict(shape='crown')),
    ('custom', "Your own", "A shape you draw yourself - click Draw your own shape to draw or change it. "
                           "Name it to keep it for next time.", dict(shape='custom')),
]
SHAPE_OUTLINES = {'cove': _arc_controls(True), 'ogee': _ogee_controls(), 'flats': _flats_controls()}
#: A shape to start the drawing from: a round with a little step (a quirk) each side.
CUSTOM_START = [(1.0, 0.0, False), (1.0, 0.15, False), (0.85, 0.15, False), (0.78, 0.45, True),
                (0.6, 0.65, True), (0.3, 0.78, True), (0.15, 0.85, False), (0.15, 1.0, False), (0.0, 1.0, False)]


def custom_controls():
    """The drawn shape, as control points (x, y, smooth) from (1, 0) to (0, 1)."""
    try:
        pts = _ui_settings().get('custom')
        pts = [(float(x), float(y), bool(s)) for x, y, s in pts]
        if len(pts) >= 2 and pts[0][:2] == (1.0, 0.0) and pts[-1][:2] == (0.0, 1.0):
            return pts
    except Exception:
        pass
    return list(CUSTOM_START)


# ---------------------------------------------------------------------------
# The edges: which can be rounded, and the quick picks
# ---------------------------------------------------------------------------
def _xyz(p):
    return (float(p.x()), float(p.y()), float(p.z()))


def _unit3(v):
    n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / n, v[1] / n, v[2] / n) if n > 1e-15 else None


def _face_n(f):
    try:
        return _unit3(_xyz(f.normal()))
    except Exception:
        return None


def _is_edge(e):
    return hasattr(e, 'v0') and hasattr(e, 'v1') and hasattr(e, 'faces')


def _is_face(e):
    return hasattr(e, 'loop') and hasattr(e, 'normal')


def edge_angle(e):
    """How sharp the edge is: the angle (degrees) between its two faces' normals - 90 on a
    box, 0 on a flat face's seam. None if it isn't between exactly two faces."""
    fs = list(getattr(e, 'faces', ()) or ())
    if len(fs) != 2:
        return None
    a, b = _face_n(fs[0]), _face_n(fs[1])
    if a is None or b is None:
        return None
    c = max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]))
    return math.degrees(math.acos(c))


def roundable(e, min_angle=2.0):
    """An edge the round can go on: between two faces that aren't flat to each other."""
    if not _is_edge(e) or getattr(e, 'hidden', False):
        return False
    ang = edge_angle(e)
    return ang is not None and min_angle <= ang <= 178.0


def in_mesh(e, mesh):
    """The edge is in the mesh being worked on (loose, or the open group)."""
    try:
        return mesh is not None and e in getattr(e.v0, 'edges', ())
    except Exception:
        return False


def face_edges(f):
    """The edges round a face (its outline and any holes)."""
    out = []
    loops = [list(getattr(f, 'loop', ()) or ())] + [list(h) for h in (getattr(f, 'hole_loops', ()) or ())]
    for loop in loops:
        n = len(loop)
        for i in range(n):
            a, b = loop[i], loop[(i + 1) % n]
            for e in getattr(a, 'edges', ()) or ():
                if (e.v0 is a and e.v1 is b) or (e.v0 is b and e.v1 is a):
                    out.append(e)
                    break
    return out


def scope_edges(scene):
    """The edges the quick buttons choose from: those of the faces you've selected; else the
    whole shape(s) the selected edges belong to; else everything loose (or in the open group)."""
    mesh = getattr(scene, 'mesh', None)
    sel = list(getattr(scene, 'selection', None) or ())
    faces = [f for f in sel if _is_face(f)]
    if faces:
        es = []
        for f in faces:
            es.extend(face_edges(f))
        return list(dict.fromkeys(e for e in es if in_mesh(e, mesh)))
    seeds = [e for e in sel if _is_edge(e) and in_mesh(e, mesh)]
    if seeds:
        seen_f, seen_e, todo = set(), {}, []
        for e in seeds:
            seen_e[id(e)] = e
            todo.extend(e.faces)
        while todo:
            f = todo.pop()
            if id(f) in seen_f:
                continue
            seen_f.add(id(f))
            for e in face_edges(f):
                if id(e) not in seen_e:
                    seen_e[id(e)] = e
                    todo.extend(e.faces)
        return list(seen_e.values())
    return list(getattr(mesh, 'edges', ()) or ())


def quick_pick(edges, which, sharp=30.0):
    """The edges of 'which' kind among 'edges' (only ones that can be rounded)."""
    out = []
    for e in edges:
        if not roundable(e):
            continue
        ang = edge_angle(e)
        ns = [_face_n(f) for f in e.faces]
        d = _unit3(tuple(b - a for a, b in zip(_xyz(e.v0.position), _xyz(e.v1.position))))
        if d is None or None in ns:
            continue
        up = [n[2] > 0.7 for n in ns]
        down = [n[2] < -0.7 for n in ns]
        if which == 'all':
            ok = not getattr(e, 'soft', False) or ang >= sharp
        elif which == 'top':
            ok = any(up) and not all(up)
        elif which == 'bottom':
            ok = any(down) and not all(down)
        elif which == 'upright':
            ok = abs(d[2]) > 0.9
        elif which == 'sharp':
            ok = ang >= sharp
        else:
            ok = False
        if ok:
            out.append(e)
    return out


def picked_edges(scene):
    """The edges in the selection that can be worked on here."""
    mesh = getattr(scene, 'mesh', None)
    sel = getattr(scene, 'selection', None) or ()
    return [e for e in sel if _is_edge(e) and in_mesh(e, mesh) and roundable(e)]


def selected_groups(scene):
    sel = getattr(scene, 'selection', None) or ()
    return [g for g in sel if not _is_edge(g) and not _is_face(g) and hasattr(g, 'mesh')]


# ---------------------------------------------------------------------------
# The round: planned with IngeTrazo's own Fillet 3D engine
# ---------------------------------------------------------------------------
def engine():
    """IngeTrazo's fillet engine (plan_fillet, apply_fillet), or None on an IngeTrazo too old
    to have Fillet 3D."""
    try:
        from core.fillet import plan_fillet, apply_fillet
        return plan_fillet, apply_fillet
    except Exception:
        return None


def bulge_profile(b):
    """The curve slider (-100 hollow ... 0 straight ... 50 round ... 100 nearly square) as
    IngeTrazo's profile number (0.25 straight, 0.5 a quarter circle, toward 0 a hollow, toward
    1 square)."""
    b = max(-100.0, min(100.0, float(b)))
    if b < 0:
        return 0.25 * (1.0 + 0.9 * b / 100.0)
    if b <= 50:
        return 0.25 + 0.25 * b / 50.0
    return 0.5 + 0.45 * (b - 50.0) / 50.0


#: Where the curve slider sits for these tiles (the others are drawn outlines).
BULGE_TILES = {'round': 50.0, 'chamfer': 0.0, 'cove': -60.0}
#: Shapes with a slider of their own: (start value, the slider's name, left word, right word).
SLIDER_TILES = {'round': (50.0, "Curve:", "hollow", "full"), 'chamfer': (0.0, "Curve:", "hollow", "full"),
                'cove': (-60.0, "Curve:", "hollow", "full"), 'ogee': (0.0, "S shape:", "more hollow", "more round"),
                'flats': (0.0, "Round:", "small", "big")}


def shape_args(key, segments, bulge=None):
    """(profile, shape, segments) for plan_fillet."""
    if key in BULGE_TILES and bulge is not None:
        b = float(bulge)
        if abs(b) < 0.5:
            return 0.25, None, 1
        return bulge_profile(b), None, max(1, int(segments))
    if key == 'ogee' and bulge is not None:
        return 0.5, tuple(_ogee_controls(0.5 + 0.35 * float(bulge) / 100.0)), max(1, int(segments))
    if key == 'flats' and bulge is not None:
        return 0.5, tuple(_flats_controls(0.55 + 0.4 * float(bulge) / 100.0)), max(1, int(segments))
    spec = dict(SHAPES[[k for k, *_ in SHAPES].index(key)][3]) if key in [k for k, *_ in SHAPES] else {}
    profile = spec.get('profile', 0.5)
    shape = spec.get('shape')
    if shape == 'custom':
        shape = tuple(custom_controls())
    elif shape in SHAPE_OUTLINES:
        shape = tuple(SHAPE_OUTLINES[shape])
    segs = spec.get('segments', segments)
    if key == 'steps':
        segs = max(2, segments // 2 * 2)
    return profile, shape, max(1, int(segs))


def plan(mesh, edges, v):
    """IngeTrazo's plan for rounding 'edges' as the window says, or a message saying why not."""
    eng = engine()
    if eng is None:
        return "This needs a newer IngeTrazo (one with the Fillet 3D tool, Shift+F)."
    if not edges:
        return "Pick some edges first."
    size = float(v['size']) * 0.001
    profile, shape, segs = shape_args(v['shape'], int(v['segments']), v.get('bulge'))
    try:
        p = eng[0](mesh, edges, size, segs, profile, 'offset', v.get('corners', 'round'), shape)
    except Exception as e:
        return "IngeTrazo couldn't plan it: %s" % e
    return p


def _dir(e):
    return _unit3(tuple(b - a for a, b in zip(_xyz(e.v0.position), _xyz(e.v1.position))))


def _plane(f):
    n = _face_n(f)
    if n is None:
        return None
    q = _xyz(f.loop[0].position)
    return n, n[0] * q[0] + n[1] * q[1] + n[2] * q[2]


def split_two_pass(edges):
    """When IngeTrazo can't round a whole shape in one go (a hexagon's corners, say): the
    edges that all run the same way (the upright ones) to do first, and the planes of the
    end faces whose edges go second. None if there's no such split."""
    dirs = [(e, _dir(e)) for e in edges]
    dirs = [(e, d) for e, d in dirs if d is not None]
    best = []
    for _e, d in dirs:
        group = [x for x, dx in dirs if abs(dx[0] * d[0] + dx[1] * d[1] + dx[2] * d[2]) > 0.999]
        if len(group) > len(best):
            best = group
    first = set(id(e) for e in best)
    rest = [e for e in edges if id(e) not in first]
    if not best or not rest:
        return None
    touch_first = set(id(f) for e in best for f in e.faces)
    planes = []
    for e in rest:
        for f in e.faces:
            if id(f) not in touch_first:
                pl = _plane(f)
                if pl is not None and not any(abs(pl[0][0] * q[0][0] + pl[0][1] * q[0][1] + pl[0][2] * q[0][2]) >
                                              0.9999 and abs(pl[1] - q[1]) < 1e-7 for q in planes):
                    planes.append(pl)
    segs = [(_xyz(e.v0.position), _xyz(e.v1.position)) for e in rest]
    return (best, planes, segs) if planes else None


def _seg_dist(q, a, b):
    d = [b[i] - a[i] for i in range(3)]
    L2 = sum(x * x for x in d) or 1e-24
    t = max(0.0, min(1.0, sum((q[i] - a[i]) * d[i] for i in range(3)) / L2))
    return math.sqrt(sum((q[i] - a[i] - t * d[i]) ** 2 for i in range(3)))


def second_pass_edges(mesh, planes, min_angle=20.0, segs=None, reach=0.0):
    """After the first go: the edges round the end faces (now with the rounded corners in) -
    only those along the edges you picked (segs), with the new round bits at their ends."""
    out = []
    for e in getattr(mesh, 'edges', ()) or ():
        if not roundable(e):
            continue
        ang = edge_angle(e)
        if ang is None or ang < min_angle:
            continue
        for f in e.faces:
            pl = _plane(f)
            if pl is None:
                continue
            if any(pl[0][0] * q[0][0] + pl[0][1] * q[0][1] + pl[0][2] * q[0][2] > 0.9999 and abs(pl[1] - q[1]) < 1e-7
                   for q in planes):
                if segs:
                    ends = (_xyz(e.v0.position), _xyz(e.v1.position))
                    if not any(all(_seg_dist(q, a, b) <= reach for q in ends) for a, b in segs):
                        break
                out.append(e)
                break
    return out


def _pkey(p):
    return (round(float(p.x()) * 1e6), round(float(p.y()) * 1e6), round(float(p.z()) * 1e6))


def harden_tangents(mesh, p):
    """After the round: the lines where the round meets the flat faces made hard again, so a
    click on a flat face picks just that face (IngeTrazo softens them, which joins the flat
    faces and the round into one surface - one click picked the whole box). The seams
    across the round itself stay soft, so the round still picks as one piece. Returns how
    many were hardened."""
    new = set(frozenset(_pkey(q) for q in loop) for loop in getattr(p, 'new_faces', []) or [])

    def is_new(f):
        try:
            return frozenset(_pkey(v.position) for v in f.loop) in new
        except Exception:
            return False
    n = 0
    for lp, holes, *_rest in getattr(p, 'rebuilt', []) or []:
        for loop in [list(lp)] + [list(h) for h in (holes or [])]:
            m = len(loop)
            for i in range(m):
                try:
                    va, vb = mesh.vertex_at(loop[i]), mesh.vertex_at(loop[(i + 1) % m])
                    e = mesh.find_edge(va, vb) if va is not None and vb is not None else None
                except Exception:
                    e = None
                if e is None or not getattr(e, 'soft', False):
                    continue
                fs = list(e.faces)
                if len(fs) == 2 and is_new(fs[0]) != is_new(fs[1]):
                    e.soft = False
                    n += 1
    return n


def too_small(v):
    """A warning if the size is under IngeTrazo's 0.1 mm limit, else ''."""
    if float(v['size']) * 0.001 < WELD_M:
        return ("%.2f mm is below IngeTrazo's 0.1 mm limit - it will join the points. Work bigger and "
                "scale down for printing." % v['size'])
    return ""


def plan_min_step(p):
    """The shortest edge the round will make (metres)."""
    best = None
    for loop in getattr(p, 'new_faces', []) or []:
        n = len(loop)
        for i in range(n):
            d = (loop[i] - loop[(i + 1) % n]).length()
            if d > 0 and (best is None or d < best):
                best = d
    return best


def gap_warning(p, v):
    """A warning if the planned round has steps under 0.1 mm (IngeTrazo may leave gaps), else ''."""
    ms = plan_min_step(p)
    if ms is None or ms >= WELD_M:
        return ""
    tips = []
    if int(v['segments']) > 2 and v['shape'] not in ('chamfer', 'steps'):
        tips.append("fewer segments")
    if v.get('corners') == 'round':
        tips.append("Flat cut corners")
    tips.append("a bigger size")
    return ("Some steps of this come out under 0.1 mm (%.3f mm), which IngeTrazo may join up and leave gaps. "
            "Try %s - or work bigger and scale down for printing." % (ms * 1000.0, ", ".join(tips[:-1]) +
                                                                       (" or " if len(tips) > 1 else "") + tips[-1]))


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


EDDY_TIPS = {
    "@sp_size": "How far the round (or chamfer) cuts back into each face, in the model's mm. On a square edge "
                "that's the radius of the round.",
    "@sp_segs": "How many flat strips make up the curve. More is smoother; at small sizes keep it low "
                "(IngeTrazo joins points closer than 0.1 mm).",
    "@sp_sharp": "For 'Sharp edges': only edges whose faces meet at least this many degrees off flat "
                 "(90 is a square edge).",
}


def _outline_points(key, segments=8):
    """The shape's outline in the unit square, (1, 0) to (0, 1) - for the tile pictures."""
    if key == 'round':
        return [(math.cos(a), math.sin(a)) for a in [math.pi / 2 * i / 12 for i in range(13)]]
    if key == 'chamfer':
        return [(1.0, 0.0), (0.0, 1.0)]
    if key in ('cove', 'ogee'):
        return [(x, y) for x, y, _s in SHAPE_OUTLINES[key]]
    if key == 'custom':
        ctl = custom_controls()
        try:
            from core import bevel_profiles
            return bevel_profiles.sample(tuple(ctl), 16)
        except Exception:
            return [(x, y) for x, y, _s in ctl]
    if key == 'flats':
        return [(x, y) for x, y, _s in SHAPE_OUTLINES['flats']]
    name = {'steps': 'steps', 'cornice': 'cornice', 'crown': 'crown'}[key]
    try:
        from core import bevel_profiles
        return bevel_profiles.sample(name, 6 if key == 'steps' else 12)
    except Exception:
        if key == 'steps':
            return [(1, 0), (0.67, 0), (0.67, 0.33), (0.33, 0.33), (0.33, 0.67), (0, 0.67), (0, 1)]
        return [(math.cos(a), math.sin(a)) for a in [math.pi / 2 * i / 12 for i in range(13)]]


def _icon(kind, size=34):
    """The little pictures on the tiles, drawn here (no image files)."""
    from PySide6.QtGui import QPixmap, QPainter, QPen, QColor, QPainterPath, QIcon, QPolygonF, QBrush
    from PySide6.QtCore import QPointF
    pm = QPixmap(size, size)
    pm.fill(QColor(0, 0, 0, 0))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    k = size / 40.0

    def P(x, y):
        return QPointF((4 + 30 * (x + 0.25) / 1.25) * k, (36 - 30 * (y + 0.25) / 1.25) * k)
    if kind == 'logo':
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(GOLD))
        p.drawRoundedRect(0, 0, size, size, 7 * k, 7 * k)
        pts = _outline_points('round')
        poly = QPolygonF([P(-0.25, -0.25), P(1, -0.25)] + [P(x, y) for x, y in pts] + [P(-0.25, 1)])
        p.setBrush(QColor(MAROON_DK))
        p.drawPolygon(poly)
        p.end()
        return QIcon(pm), pm
    pts = _outline_points(kind)
    poly = QPolygonF([P(-0.25, -0.25), P(1, -0.25)] + [P(x, y) for x, y in pts] + [P(-0.25, 1)])
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#d9dce2"))
    p.drawPolygon(poly)
    q = QPen(QColor("#b3b8c2"), 1.2 * k, Qt.DashLine)
    p.setPen(q)
    p.drawLine(P(1, 0), P(1, 1))
    p.drawLine(P(1, 1), P(0, 1))
    q = QPen(QColor(GOLD_DK), 2.6 * k)
    q.setCapStyle(Qt.RoundCap)
    q.setJoinStyle(Qt.RoundJoin)
    p.setPen(q)
    path = QPainterPath(P(*pts[0]))
    for x, y in pts[1:]:
        path.lineTo(P(x, y))
    p.drawPath(path)
    p.end()
    return QIcon(pm), pm


class RoundDialog(QDialog):
    """The window: maroon header, 1-2-3 steps, edge picking, shape tiles, size, one gold button."""

    def __init__(self, viewport, tool):
        super().__init__(viewport)
        from PySide6.QtWidgets import QToolButton, QButtonGroup, QGridLayout, QFrame, QSizePolicy
        from PySide6.QtCore import QSize
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.setStyleSheet(STYLE + "\nQPushButton#quick { background: white; border: 1px solid #d8ccb8; "
                                   "border-radius: 6px; padding: 5px 6px; color: #2a2320; }"
                                   "\nQPushButton#quick:hover { border-color: %s; }"
                                   "\nQPushButton#quick:checked { background: #fff8e6; border: 2px solid %s; "
                                   "font-weight: bold; }" % (GOLD, GOLD))
        self.viewport = viewport
        self.tool = tool
        st = dict(DEFAULTS, **(_ui_settings().get('last') or {}))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 10)
        lay.setSpacing(8)

        head = QFrame()
        head.setStyleSheet("QFrame { background: %s; }" % MAROON)
        hl = QHBoxLayout(head)
        hl.setContentsMargins(12, 8, 12, 8)
        logo = QLabel()
        logo.setPixmap(_icon('logo', 32)[1])
        hl.addWidget(logo)
        tl = QVBoxLayout()
        tl.setSpacing(0)
        t1 = QLabel("Round & Bevel")
        t1.setStyleSheet("color: white; font-size: 15px; font-weight: bold; background: transparent;")
        t2 = QLabel("Round over, chamfer or mould the edges you pick")
        t2.setStyleSheet("color: #f3d9a0; font-size: 11px; background: transparent;")
        tl.addWidget(t1)
        tl.addWidget(t2)
        hl.addLayout(tl, 1)
        lay.addWidget(head)

        self.steps = []
        sr = QHBoxLayout()
        sr.setContentsMargins(12, 0, 12, 0)
        for n, txt in ((1, "Pick the edges"), (2, "Choose the shape"), (3, "Round it")):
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

        body = QVBoxLayout()
        body.setContentsMargins(12, 0, 12, 0)
        body.setSpacing(6)
        lay.addLayout(body)

        def small(txt):
            lab = QLabel(txt)
            lab.setObjectName("small")
            body.addWidget(lab)

        # --- 1: the edges
        small("THE EDGES")
        pr = QHBoxLayout()
        self.b_pick = QPushButton("Click edges")
        self.b_pick.setObjectName("quick")
        self.b_pick.setCheckable(True)
        self.b_pick.setToolTip("Then click edges in the model to add them (click again to take one off). Click a "
                               "face to add all its edges, or drag a box round the model. Enter rounds them, Esc "
                               "stops. Picking with IngeTrazo's own Select tool works too - the count follows.")
        self.b_pick.toggled.connect(self.pick_toggled)
        pr.addWidget(self.b_pick, 2)
        self.lbl_count = QLabel("")
        self.lbl_count.setStyleSheet("font-weight: bold;")
        pr.addWidget(self.lbl_count, 2)
        body.addLayout(pr)
        qg = QGridLayout()
        qg.setSpacing(4)
        quick = [('all', "All edges", "Every edge of the shape (the faces you've selected, or the shape your "
                                      "picked edges are on, or everything loose / in the open group)."),
                 ('top', "Top edges", "The edges round the top - where an upward face meets a side."),
                 ('bottom', "Bottom edges", "The edges round the bottom."),
                 ('upright', "Upright edges", "The standing corners - edges that go straight up."),
                 ('sharp', "Sharp edges", "Edges at least as sharp as the angle below (leaves the smooth seams "
                                          "of a curve alone)."),
                 ('clear', "Clear", "Pick nothing (start again).")]
        for i, (k, t, tip) in enumerate(quick):
            b = QPushButton(t)
            b.setObjectName("quick")
            b.setToolTip(tip)
            b.clicked.connect(lambda _=False, k=k: self.tool.quick(self, k))
            qg.addWidget(b, i // 3, i % 3)
        body.addLayout(qg)
        sh = QHBoxLayout()
        sh.addWidget(QLabel("Sharp means at least"))
        self.sp_sharp = QDoubleSpinBox()
        self.sp_sharp.setRange(5.0, 175.0)
        self.sp_sharp.setDecimals(0)
        self.sp_sharp.setSuffix("°")
        self.sp_sharp.setValue(float(st.get('sharp', 30.0)))
        sh.addWidget(self.sp_sharp)
        sh.addStretch(1)
        body.addLayout(sh)

        # --- 2: the shape
        small("THE SHAPE")
        grid = QGridLayout()
        grid.setSpacing(5)
        self.shape_grp = QButtonGroup(self)
        for i, (k, name, tip, _spec) in enumerate(SHAPES):
            b = QToolButton()
            b.setObjectName("tile")
            b.setCheckable(True)
            b.setText(name)
            b.setIcon(_icon(k)[0])
            b.setIconSize(QSize(30, 30))
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            b.setFixedHeight(60)
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            b.setProperty("key", k)
            b.setToolTip(tip)
            self.shape_grp.addButton(b)
            grid.addWidget(b, i // 5, i % 5)
            if k == 'custom':
                self.custom_tile = b
            if k == st.get('shape', 'round'):
                b.setChecked(True)
        body.addLayout(grid)
        self.b_draw = QPushButton("Draw your own shape...")
        self.b_draw.setObjectName("quick")
        self.b_draw.setToolTip("Draw the outline the edge will be cut to - or start from any of the shapes and "
                               "change it. Name it to keep it.")
        self.b_draw.clicked.connect(self.draw_shape)
        body.addWidget(self.b_draw)
        from PySide6.QtWidgets import QSlider, QCheckBox
        cv = QHBoxLayout()
        self.lbl_curve = QLabel("Curve:")
        cv.addWidget(self.lbl_curve)
        lh = self.lbl_left = QLabel("hollow")
        lh.setObjectName("small")
        cv.addWidget(lh)
        self.sl_bulge = QSlider(Qt.Horizontal)
        self.sl_bulge.setRange(-100, 100)
        self.sl_bulge.setValue(int(st.get('bulge', BULGE_TILES.get(st.get('shape', 'round'), 50))))
        self.sl_bulge.setToolTip("Slide left for a deeper hollow (a cove), the middle for a straight chamfer, right "
                                 "for a round - and further right for a fuller, squarer round.")
        cv.addWidget(self.sl_bulge, 1)
        lr = self.lbl_right = QLabel("full")
        lr.setObjectName("small")
        cv.addWidget(lr)
        body.addLayout(cv)
        self.ck_adjust = QCheckBox("Keep adjusting the last one (change the size, curve or shape and it re-does it)")
        self.ck_adjust.setChecked(bool(st.get('adjust', True)))
        self.ck_adjust.setToolTip("After Round it, changing the size, segments, curve or shape re-does the last "
                                  "round straight away, so you can try it out on the model. Picking new edges "
                                  "starts a new one.")
        body.addWidget(self.ck_adjust)

        row = QHBoxLayout()
        col = QVBoxLayout()
        col.setSpacing(2)
        lab = QLabel("SIZE (CUT INTO EACH FACE)")
        lab.setObjectName("small")
        col.addWidget(lab)
        self.sp_size = QDoubleSpinBox()
        self.sp_size.setObjectName("big")
        from PySide6.QtWidgets import QAbstractSpinBox
        self.sp_size.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)   # the arrows came out squashed in the big box
        self.sp_size.setDecimals(2)
        self.sp_size.setRange(0.01, 100000.0)
        self.sp_size.setSuffix(" mm")
        self.sp_size.setValue(float(st.get('size', 1.0)))
        self.sp_size.setMinimumWidth(130)
        col.addWidget(self.sp_size)
        row.addLayout(col)
        row.addSpacing(8)
        col2 = QVBoxLayout()
        col2.setSpacing(2)
        lab2 = QLabel("SEGMENTS")
        lab2.setObjectName("small")
        col2.addWidget(lab2)
        self.sp_segs = QSpinBox()
        self.sp_segs.setRange(1, 64)
        self.sp_segs.setValue(int(st.get('segments', 8)))
        col2.addWidget(self.sp_segs)
        row.addLayout(col2)
        row.addSpacing(8)
        col3 = QVBoxLayout()
        col3.setSpacing(2)
        lab3 = QLabel("BOX CORNERS")
        lab3.setObjectName("small")
        col3.addWidget(lab3)
        cr = QHBoxLayout()
        cr.setSpacing(3)
        self.corner_grp = QButtonGroup(self)
        for k, t, tip in (("round", "Round", "Where three rounded edges meet (a box corner): a rounded corner."),
                          ("cut", "Flat cut", "Where three rounded edges meet: a flat cut across the corner.")):
            b = QPushButton(t)
            b.setObjectName("seg")
            b.setCheckable(True)
            b.setProperty("key", k)
            b.setToolTip(tip)
            self.corner_grp.addButton(b)
            cr.addWidget(b)
            if k == st.get('corners', 'round'):
                b.setChecked(True)
        col3.addLayout(cr)
        row.addLayout(col3, 1)
        body.addLayout(row)

        from PySide6.QtWidgets import QCheckBox
        self.ck_separate = QCheckBox("Keep the flat faces separate (a click picks one face, not the whole shape)")
        self.ck_separate.setChecked(bool(st.get('separate', True)))
        self.ck_separate.setToolTip("Ticked: the lines where the round meets the flat faces stay as edges, so clicking "
                                    "a flat face picks just that face, and clicking the round picks the round. "
                                    "Unticked: IngeTrazo's way - the round and the faces it joins become one smooth "
                                    "surface (one click picks it all).")
        body.addWidget(self.ck_separate)

        self.lbl_warn = QLabel("")
        self.lbl_warn.setWordWrap(True)
        self.lbl_warn.setStyleSheet("color: #a35a00;")
        self.lbl_warn.setVisible(False)
        body.addWidget(self.lbl_warn)

        self.info_box = QLabel("Pick the edges: Click edges, then click them in the model (click again to take one "
                               "off, click a face for all its edges) - or use the quick buttons. Choose a shape and "
                               "the size, and Round it. The rounded strip shows in the model as you change things. "
                               "The edges must be loose or in an open group: double-click a group to open it. "
                               "Undo here (or Ctrl+Z) takes it back.")
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        body.addWidget(self.info_box)

        br = QHBoxLayout()
        br.setContentsMargins(12, 4, 12, 0)
        b_go = QPushButton("Round it")
        b_go.setObjectName("go")
        b_go.setDefault(True)
        b_go.setToolTip("Rounds (or bevels) the picked edges with the shape and size above.")
        b_go.clicked.connect(lambda: self.tool.apply(self))
        br.addWidget(b_go, 1)
        self.b_undo = QPushButton("Undo")
        self.b_undo.setObjectName("plain")
        self.b_undo.setToolTip("Takes back the last round made here (Ctrl+Z does the same).")
        self.b_undo.setEnabled(False)
        self.b_undo.clicked.connect(lambda: self.tool.undo(self))
        br.addWidget(self.b_undo)
        b_info = QPushButton("?")
        b_info.setObjectName("plain")
        b_info.setCheckable(True)
        b_info.setFixedWidth(34)
        b_info.setToolTip("Info: how to use it")
        b_info.toggled.connect(self.info_box.setVisible)
        br.addWidget(b_info)
        lay.addLayout(br)

        self.lbl_report = QLabel("")
        self.lbl_report.setWordWrap(True)
        self.lbl_report.setContentsMargins(12, 0, 12, 0)
        lay.addWidget(self.lbl_report)

        for w in (self.sp_size, self.sp_segs):
            w.valueChanged.connect(self.changed)
        self.shape_grp.buttonToggled.connect(self.tile_picked)
        self.sl_bulge.valueChanged.connect(self.bulge_moved)
        from PySide6.QtCore import QTimer as _QT
        self._adj_timer = _QT(self)
        self._adj_timer.setSingleShot(True)
        self._adj_timer.timeout.connect(lambda: self.tool.readjust(self))
        self.slider_for(self._key(self.shape_grp, 'round'))
        self.corner_grp.buttonToggled.connect(lambda *_: self.changed())
        self.setMaximumWidth(470)
        self.resize(430, 10)
        self._sel_key = None
        self.refresh()
        # notice when the selection changes with IngeTrazo's own Select tool too
        from PySide6.QtCore import QTimer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._watch)
        self._timer.start(400)

    def _watch(self):
        try:
            sel = getattr(self.viewport.scene, 'selection', None) or ()
            key = (len(sel), sum(id(x) for x in sel) % 1000000007)
        except Exception:
            return
        if key != self._sel_key:
            self.refresh()

    def set_step(self, n):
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

    @staticmethod
    def _key(grp, default):
        b = grp.checkedButton()
        return b.property("key") if b is not None else default

    def values(self):
        return dict(shape=self._key(self.shape_grp, 'round'), size=float(self.sp_size.value()),
                    segments=int(self.sp_segs.value()), corners=self._key(self.corner_grp, 'round'),
                    sharp=float(self.sp_sharp.value()), separate=self.ck_separate.isChecked(),
                    bulge=float(self.sl_bulge.value()), adjust=self.ck_adjust.isChecked())

    def changed(self, *_):
        _ui_settings_save(last=self.values())
        self.slider_for(self._key(self.shape_grp, 'round'))
        self.refresh()
        if self.ck_adjust.isChecked() and getattr(RoundBevelTool, '_last', None):
            self._adj_timer.start(350)

    def slider_for(self, k):
        """The slider's words for this shape - or greyed out if the shape has none."""
        spec = SLIDER_TILES.get(k)
        self.sl_bulge.setEnabled(spec is not None)
        if spec:
            self.lbl_curve.setText(spec[1])
            self.lbl_left.setText(spec[2])
            self.lbl_right.setText(spec[3])

    def tile_picked(self, btn, on):
        """A tile puts the slider where you last had it for that shape (or where the shape starts)."""
        if not on:
            return
        k = btn.property("key")
        if k in SLIDER_TILES:
            saved = (_ui_settings().get('sliders') or {}).get(k)
            if k in BULGE_TILES:
                saved = BULGE_TILES[k] if saved is None or (k == 'chamfer') else saved
            val = SLIDER_TILES[k][0] if saved is None else saved
            self.sl_bulge.blockSignals(True)
            self.sl_bulge.setValue(int(val))
            self.sl_bulge.blockSignals(False)
        self.changed()

    def bulge_moved(self, val):
        """On Round over / Chamfer / Cove the slider picks the tile that matches: hollow = Cove,
        middle = Chamfer, round = Round over. Where it is is kept for each shape."""
        cur = self._key(self.shape_grp, 'round')
        sl = dict(_ui_settings().get('sliders') or {})
        sl[cur] = val
        _ui_settings_save(sliders=sl)
        k = 'cove' if val < 0 else ('chamfer' if val == 0 else 'round')
        if cur in BULGE_TILES and cur != k:
            for b in self.shape_grp.buttons():
                if b.property("key") == k:
                    self.shape_grp.blockSignals(True)
                    b.setChecked(True)
                    self.shape_grp.blockSignals(False)
        self.changed()

    def refresh(self):
        """The count of picked edges, the step lit, the small-size warning and the preview."""
        scene = getattr(self.viewport, 'scene', None)
        try:
            sel = getattr(scene, 'selection', None) or ()
            self._sel_key = (len(sel), sum(id(x) for x in sel) % 1000000007)
        except Exception:
            pass
        n = len(picked_edges(scene)) if scene is not None else 0
        if n:
            RoundBevelTool._last = None
        self.lbl_count.setText("%d edge%s picked" % (n, "" if n == 1 else "s") if n else "No edges picked")
        self.set_step(2 if n else 1)
        w = too_small(self.values())
        self.lbl_warn.setText(w)
        self.lbl_warn.setVisible(bool(w))
        self.tool.replan(self)

    def draw_shape(self):
        ed = ShapeEditor(self, custom_controls())
        if ed.exec():
            _ui_settings_save(custom=[list(p) for p in ed.controls])
            try:
                self.custom_tile.setIcon(_icon('custom')[0])
                self.custom_tile.setChecked(True)
            except Exception:
                pass
            self.changed()

    def pick_toggled(self, on):
        if on:
            self.tool.start_pick(self)
        else:
            self.tool.stop_pick(self)

    def closeEvent(self, e):
        try:
            self._timer.stop()
        except Exception:
            pass
        _ui_settings_save(last=self.values())
        try:
            self.tool.stop_pick(self)
        except Exception:
            pass
        super().closeEvent(e)


class ShapeCanvas(QWidget):
    """The drawing square: the solid in grey, the old corner dashed, your outline in gold.
    Click to add a point, drag to move one, double-click to make it round or sharp,
    right-click to take it off. The two ends stay on the faces."""

    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.setMinimumSize(300, 300)
        self.drag = None
        self.setMouseTracking(True)

    def _geo(self):
        s = min(self.width(), self.height()) - 50
        return 25.0, 25.0, float(s)

    def to_px(self, x, y):
        from PySide6.QtCore import QPointF
        m, n, s = self._geo()
        return QPointF(m + x * s, n + (1.0 - y) * s)

    def from_px(self, px, py):
        m, n, s = self._geo()
        return (min(1.0, max(0.0, (px - m) / s)), min(1.0, max(0.0, 1.0 - (py - n) / s)))

    def nearest(self, pos, within=10.0):
        best, bi = None, None
        for i, (x, y, _sm) in enumerate(self.owner.controls):
            q = self.to_px(x, y)
            d = math.hypot(q.x() - pos.x(), q.y() - pos.y())
            if d <= within and (best is None or d < best):
                best, bi = d, i
        return bi

    def paintEvent(self, ev):
        from PySide6.QtGui import QPainter, QPen, QColor, QPolygonF, QBrush
        from PySide6.QtCore import QPointF
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor("white"))
        m, n, s = self._geo()
        p.setPen(QPen(QColor("#eee6d8"), 1))
        for k in range(11):
            t = k / 10.0
            p.drawLine(self.to_px(t, 0), self.to_px(t, 1))
            p.drawLine(self.to_px(0, t), self.to_px(1, t))
        pts = self.owner.sampled()
        poly = [self.to_px(-0.05, -0.05), self.to_px(1, -0.05)] + [self.to_px(x, y) for x, y in pts] + \
            [self.to_px(-0.05, 1)]
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#d9dce2"))
        p.drawPolygon(QPolygonF(poly))
        p.setPen(QPen(QColor("#9aa0aa"), 1, Qt.DashLine))
        p.drawLine(self.to_px(1, 0), self.to_px(1, 1))
        p.drawLine(self.to_px(1, 1), self.to_px(0, 1))
        pen = QPen(QColor(GOLD_DK), 3)
        pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen)
        for a, b in zip(pts, pts[1:]):
            p.drawLine(self.to_px(*a), self.to_px(*b))
        for i, (x, y, sm) in enumerate(self.owner.controls):
            q = self.to_px(x, y)
            end = i in (0, len(self.owner.controls) - 1)
            p.setPen(QPen(QColor(MAROON_DK), 1.5))
            p.setBrush(QColor("#c9c2b6") if end else (QColor(GOLD) if sm else QColor("white")))
            if sm and not end:
                p.drawEllipse(q, 5, 5)
            else:
                p.drawRect(int(q.x() - 5), int(q.y() - 5), 10, 10)
        p.setPen(QColor("#6b5d4d"))
        p.drawText(self.to_px(1, -0.05) + QPointF(-30, 16), "face 1")
        p.drawText(self.to_px(-0.05, 1) + QPointF(0, -8), "face 2")
        p.drawText(self.to_px(1, 1) + QPointF(-60, -8), "old edge")
        p.end()

    def mousePressEvent(self, ev):
        pos = ev.position() if hasattr(ev, 'position') else ev.pos()
        ctl = self.owner.controls
        i = self.nearest(pos)
        if ev.button() == Qt.RightButton:
            if i is not None and 0 < i < len(ctl) - 1:
                del ctl[i]
                self.owner.changed()
            return
        if i is not None:
            self.drag = i if 0 < i < len(ctl) - 1 else None
            return
        # a new point, put in where it's nearest the outline
        x, y = self.from_px(pos.x(), pos.y())
        best, at = None, 1
        for k in range(len(ctl) - 1):
            ax, ay, _ = ctl[k]
            bx, by, _ = ctl[k + 1]
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy or 1e-12
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
            d = math.hypot(ax + t * dx - x, ay + t * dy - y)
            if best is None or d < best:
                best, at = d, k + 1
        ctl.insert(at, (x, y, True))
        self.drag = at
        self.owner.changed()

    def mouseMoveEvent(self, ev):
        if self.drag is None:
            return
        pos = ev.position() if hasattr(ev, 'position') else ev.pos()
        x, y = self.from_px(pos.x(), pos.y())
        sm = self.owner.controls[self.drag][2]
        self.owner.controls[self.drag] = (round(x, 3), round(y, 3), sm)
        self.owner.changed()

    def mouseReleaseEvent(self, ev):
        self.drag = None

    def mouseDoubleClickEvent(self, ev):
        pos = ev.position() if hasattr(ev, 'position') else ev.pos()
        i = self.nearest(pos)
        ctl = self.owner.controls
        if i is not None and 0 < i < len(ctl) - 1:
            x, y, sm = ctl[i]
            ctl[i] = (x, y, not sm)
            self.owner.changed()


class ShapeEditor(QDialog):
    """Draw your own edge shape; keep it under a name."""

    def __init__(self, parent, controls):
        super().__init__(parent)
        from PySide6.QtWidgets import QComboBox
        self.setWindowTitle("Draw your own shape")
        self.setStyleSheet(STYLE)
        self.controls = [tuple(c) for c in controls]
        lay = QVBoxLayout(self)
        tip = QLabel("Click to add a point, drag to move it, double-click to make it round (gold circle) or sharp "
                     "(white square), right-click to take it off. The grey is what's left of the solid; the ends "
                     "stay on the two faces.")
        tip.setWordWrap(True)
        lay.addWidget(tip)
        top = QHBoxLayout()
        top.addWidget(QLabel("Start from:"))
        self.cb_start = QComboBox()
        self.cb_start.addItem("(choose)", None)
        for k, name, _t, _s in SHAPES:
            if k != 'custom':
                self.cb_start.addItem(name, ('shape', k))
        for name in sorted((_ui_settings().get('saved_shapes') or {}).keys()):
            self.cb_start.addItem("Mine: " + name, ('saved', name))
        self.cb_start.activated.connect(self.start_from)
        top.addWidget(self.cb_start, 1)
        lay.addLayout(top)
        self.canvas = ShapeCanvas(self)
        lay.addWidget(self.canvas, 1)
        br = QHBoxLayout()
        b_save = QPushButton("Save with a name...")
        b_save.setObjectName("plain")
        b_save.clicked.connect(self.save_named)
        br.addWidget(b_save)
        b_del = QPushButton("Forget a saved one...")
        b_del.setObjectName("plain")
        b_del.clicked.connect(self.forget)
        br.addWidget(b_del)
        br.addStretch(1)
        b_ok = QPushButton("Use this shape")
        b_ok.setObjectName("go")
        b_ok.setDefault(True)
        b_ok.clicked.connect(self.accept)
        br.addWidget(b_ok)
        b_cancel = QPushButton("Cancel")
        b_cancel.setObjectName("plain")
        b_cancel.clicked.connect(self.reject)
        br.addWidget(b_cancel)
        lay.addLayout(br)
        self.resize(420, 500)

    def sampled(self):
        try:
            from core import bevel_profiles
            return bevel_profiles.sample(tuple(self.controls), 24)
        except Exception:
            return [(x, y) for x, y, _s in self.controls]

    def changed(self):
        self.canvas.update()

    def start_from(self, *_):
        d = self.cb_start.currentData()
        if not d:
            return
        kind, k = d
        if kind == 'saved':
            pts = (_ui_settings().get('saved_shapes') or {}).get(k)
            if pts:
                self.controls = [(float(x), float(y), bool(s)) for x, y, s in pts]
        else:
            if k in SHAPE_OUTLINES:
                self.controls = list(SHAPE_OUTLINES[k])
            elif k == 'chamfer':
                self.controls = [(1.0, 0.0, False), (0.0, 1.0, False)]
            elif k == 'round':
                self.controls = _arc_controls(False)
            else:
                name = {'flats': 'supports'}.get(k, k)
                try:
                    from core import bevel_profiles
                    self.controls = [tuple(c) for c in bevel_profiles.controls(name, 8)]
                except Exception:
                    pass
        self.changed()

    def save_named(self):
        from PySide6.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(self, "Save the shape", "Name for this shape:")
        name = (name or "").strip()
        if not ok or not name:
            return
        saved = dict(_ui_settings().get('saved_shapes') or {})
        saved[name] = [list(c) for c in self.controls]
        _ui_settings_save(saved_shapes=saved)
        if self.cb_start.findText("Mine: " + name) < 0:
            self.cb_start.addItem("Mine: " + name, ('saved', name))

    def forget(self):
        from PySide6.QtWidgets import QInputDialog
        saved = dict(_ui_settings().get('saved_shapes') or {})
        if not saved:
            QMessageBox.information(self, "Saved shapes", "You haven't saved any shapes yet.")
            return
        name, ok = QInputDialog.getItem(self, "Forget a saved shape", "Which one?", sorted(saved), 0, False)
        if ok and name in saved:
            del saved[name]
            _ui_settings_save(saved_shapes=saved)
            i = self.cb_start.findText("Mine: " + name)
            if i >= 0:
                self.cb_start.removeItem(i)


def _set_values(dlg, v, quiet=True):
    """Puts values back in the window without setting off a re-do."""
    ws = [dlg.sp_size, dlg.sp_segs, dlg.sl_bulge, dlg.shape_grp, dlg.corner_grp]
    for w in ws:
        w.blockSignals(True)
    try:
        dlg.sp_size.setValue(float(v['size']))
        dlg.sp_segs.setValue(int(v['segments']))
        dlg.sl_bulge.setValue(int(v.get('bulge', 50)))
        for grp, key in ((dlg.shape_grp, v['shape']), (dlg.corner_grp, v.get('corners', 'round'))):
            for b in grp.buttons():
                if b.property("key") == key:
                    b.setChecked(True)
    finally:
        for w in ws:
            w.blockSignals(False)


def _closed(mesh):
    """True if the mesh is a closed solid, False if it has gaps, None if that can't be told."""
    try:
        from core.orient import is_closed
        return bool(is_closed(mesh))
    except Exception:
        return None


def _key_int(k):
    for get in (lambda: int(k), lambda: int(k.value)):
        try:
            return get()
        except Exception:
            pass
    return None


def make_pick_tool(owner, dlg):
    """Clicking edges (and faces) to pick them; shows the round as it will be."""

    class _PickTool(Tool):
        name = "Round & Bevel - pick edges"
        shortcut = None
        uses_snap = False
        box_select = True

        def on_box_select(self, viewport, rect, crossing, additive=False, mode=None):
            """A drag box picks like the Select tool does (only the edges that can be rounded count)."""
            try:
                from tools.select import SelectTool
                SelectTool.on_box_select(SelectTool(), viewport, rect, crossing, additive, mode)
            except Exception as ex:
                dlg.lbl_report.setText("Couldn't box select: %s" % ex)
            dlg.refresh()
            viewport.update()

        def on_activate(self, viewport):
            pass

        def on_deactivate(self, viewport):
            try:
                viewport.set_hover(None)
            except Exception:
                pass
            try:
                if dlg.b_pick.isChecked():
                    dlg.b_pick.blockSignals(True)
                    dlg.b_pick.setChecked(False)
                    dlg.b_pick.blockSignals(False)
            except Exception:
                pass

        def _under(self, vp, ctx):
            sx, sy = ctx.screen.x(), ctx.screen.y()
            e = None
            for name in ('pick_visible_edge', 'pick_edge'):
                f = getattr(vp, name, None)
                if f is not None:
                    try:
                        e = f(sx, sy)
                    except Exception:
                        e = None
                    break
            if e is not None and _is_edge(e):
                return e, None
            try:
                face, grp = vp.pick_face_any(sx, sy)
            except Exception:
                face, grp = None, None
            if face is not None:
                return None, (face, grp)
            return None, None

        def on_hover(self, ctx):
            vp = ctx.viewport
            try:
                e, fg = self._under(vp, ctx)
                vp.set_hover(e if e is not None else (fg[0] if fg and fg[1] is None else None))
            except Exception:
                pass
            vp.update()

        def on_click(self, ctx):
            vp = ctx.viewport
            scene = vp.scene
            try:
                e, fg = self._under(vp, ctx)
                if e is not None:
                    if not in_mesh(e, scene.mesh):
                        dlg.lbl_report.setText("That edge is inside a group: double-click the group to open it first.")
                        return
                    scene.select([e], mode='toggle')
                elif fg is not None:
                    face, grp = fg
                    if grp is not None:
                        dlg.lbl_report.setText("That face is inside a group: double-click the group to open it "
                                               "first.")
                        return
                    es = [x for x in face_edges(face) if roundable(x)]
                    sel = scene.selection
                    if es and all(x in sel for x in es):
                        scene.select(es, mode='remove')
                    else:
                        scene.select(es, mode='add')
                dlg.lbl_report.setStyleSheet("")
                dlg.lbl_report.setText("")
                dlg.refresh()
            except Exception as ex:
                dlg.lbl_report.setText("Couldn't pick that: %s" % ex)
            vp.update()

        def on_key(self, viewport, key, modifiers):
            if key == Qt.Key_Escape:
                owner.stop_pick(dlg)
                return True
            if key in (Qt.Key_Return, Qt.Key_Enter):
                owner.apply(dlg)
                return True
            return False

        def status_clause(self):
            return ("Click edges to pick them (again to take off), a face for all its edges, or drag a box. "
                    "Enter rounds, Esc stops.")

        def preview_faces(self):
            return owner.preview()

        def rubber_band_lines(self):
            return owner.preview_lines()

    return _PickTool()


class RoundBevelTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+E"
    description = "Round over, chamfer, cove or mould just the edges you pick."
    _dialog = None
    _made = []

    def on_activate(self, viewport):
        dlg = RoundBevelTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.raise_()
                    dlg.activateWindow()
                    dlg.refresh()
                    return
            except Exception:
                pass
        self._plan = None
        dlg = RoundDialog(viewport, self)
        RoundBevelTool._dialog = dlg
        dlg.finished.connect(lambda *_: setattr(RoundBevelTool, '_dialog', None))
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        dlg.show()
        if engine() is None:
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText("This needs a newer IngeTrazo - one with the Fillet 3D tool (Shift+F). "
                                   "Update IngeTrazo and it will work.")
        elif not picked_edges(viewport.scene) and selected_groups(viewport.scene):
            dlg.lbl_report.setText("You've picked a group: double-click it to open it, then pick its edges.")
        dlg.b_pick.setChecked(True)

    def on_deactivate(self, viewport):
        pass

    # --- picking
    def start_pick(self, dlg):
        try:
            dlg.viewport.set_active_tool(make_pick_tool(self, dlg))
            dlg.viewport.setFocus()
        except Exception as e:
            dlg.lbl_report.setText("Couldn't start picking: %s" % e)

    def stop_pick(self, dlg):
        try:
            if dlg.b_pick.isChecked():
                dlg.b_pick.blockSignals(True)
                dlg.b_pick.setChecked(False)
                dlg.b_pick.blockSignals(False)
            act = getattr(dlg.viewport.window(), "_activate_tool", None)
            if callable(act):
                act("select")
            else:
                dlg.viewport.set_active_tool(None)
        except Exception:
            pass

    def quick(self, dlg, which):
        scene = dlg.viewport.scene
        if which == 'clear':
            scene.clear_selection()
        else:
            if not picked_edges(scene) and not [f for f in (scene.selection or ()) if _is_face(f)] \
                    and selected_groups(scene):
                dlg.lbl_report.setText("You've picked a group: double-click it to open it first.")
                return
            es = quick_pick(scope_edges(scene), which, float(dlg.sp_sharp.value()))
            if not es:
                dlg.lbl_report.setText("No edges like that here.")
                return
            scene.select(es, mode='replace')
        dlg.lbl_report.setStyleSheet("")
        dlg.lbl_report.setText("")
        dlg.refresh()
        dlg.viewport.update()

    # --- planning and the preview
    def replan(self, dlg):
        scene = getattr(dlg.viewport, 'scene', None)
        edges = picked_edges(scene) if scene is not None else []
        if not edges or engine() is None:
            self._plan = None
            return
        p = plan(scene.mesh, edges, dlg.values())
        self._two = None
        if isinstance(p, str):
            two = split_two_pass(edges)
            p1 = plan(scene.mesh, two[0], dlg.values()) if two else None
            if two and not isinstance(p1, str):
                # shown: the first go; the rest is done straight after it
                self._two = two
                p = p1
                dlg.lbl_report.setStyleSheet("")
                dlg.lbl_report.setText("IngeTrazo can't do these corners in one go, so it'll be done in two: the "
                                       "%d edges running the same way first (shown), then the edges round the "
                                       "ends." % len(two[0]))
        if isinstance(p, str):
            self._plan = None
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText(p)
        else:
            self._plan = p
            if dlg.lbl_report.styleSheet() and not self._two:
                dlg.lbl_report.setStyleSheet("")
                dlg.lbl_report.setText("")
            w = gap_warning(p, dlg.values()) or too_small(dlg.values())
            dlg.lbl_warn.setText(w)
            dlg.lbl_warn.setVisible(bool(w))
        try:
            dlg.viewport.update()
        except Exception:
            pass

    def preview(self):
        p = getattr(self, '_plan', None)
        if p is None:
            return []
        try:
            from core.geometry import Face as PreviewFace
            return [PreviewFace(list(loop)) for loop in p.new_faces]
        except Exception:
            return []

    def preview_lines(self):
        p = getattr(self, '_plan', None)
        if p is None:
            return []
        out = []
        for pts in getattr(p, 'curves', []) or []:
            out.extend((pts[i], pts[i + 1]) for i in range(len(pts) - 1))
        return out

    # --- doing it
    def apply(self, dlg, edges=None, adjusting=False):
        eng = engine()
        scene = dlg.viewport.scene
        if eng is None:
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText("This needs a newer IngeTrazo - one with the Fillet 3D tool (Shift+F).")
            return
        if edges is None:
            edges = picked_edges(scene)
        if not edges:
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText("Pick some edges first (Click edges, or a quick button).")
            return False
        segs = [(_xyz(e.v0.position), _xyz(e.v1.position)) for e in edges]
        v = dlg.values()
        _ui_settings_save(last=v)
        p = plan(scene.mesh, edges, v)
        two = None
        if isinstance(p, str):
            two = split_two_pass(edges)
            p1 = plan(scene.mesh, two[0], v) if two else None
            if not two or isinstance(p1, str):
                dlg.lbl_report.setStyleSheet("color: #b00;")
                dlg.lbl_report.setText(p)
                return False
            p = p1
        closed_before = _closed(scene.mesh)
        state = {}
        try:
            from core.history import SnapshotMutation
            mesh = scene.mesh
            keep = bool(v.get('separate', True))

            def mutate(sc, p=p, two=two):
                eng[1](sc.mesh, p)
                if keep:
                    harden_tangents(sc.mesh, p)
                if two:
                    es2 = second_pass_edges(sc.mesh, two[1], segs=two[2],
                                            reach=float(v['size']) * 0.001 * 1.6 + 1e-6)
                    p2 = plan(sc.mesh, es2, v) if es2 else "No edges round the ends were found."
                    if isinstance(p2, str):
                        state['second'] = p2
                    else:
                        eng[1](sc.mesh, p2)
                        if keep:
                            harden_tangents(sc.mesh, p2)
                        state['n2'] = len(es2)
            cmd = SnapshotMutation(mutate, mesh=mesh)
            dlg.viewport.history.execute(cmd)
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't do it: %s" % e)
            return
        gappy = closed_before is True and _closed(scene.mesh) is False
        RoundBevelTool._made.append(cmd)
        self._plan = None
        scene.clear_selection()
        name = [t for k, t, *_ in SHAPES if k == v['shape']][0]
        dlg.b_undo.setEnabled(True)
        dlg.set_step(4)
        dlg.lbl_report.setStyleSheet("color: #a35a00;" if gappy else "color: #2e7d32;")
        msg = "%s, %.2f mm, on %d edge%s." % (name, v['size'], len(edges), "" if len(edges) == 1 else "s")
        if two and 'second' in state:
            # don't leave it half done: take the first go back
            try:
                hist = dlg.viewport.history
                if getattr(hist, 'undo_stack', [None])[-1] is cmd:
                    hist.undo()
                    RoundBevelTool._made.pop()
            except Exception:
                pass
            dlg.b_undo.setEnabled(bool(RoundBevelTool._made))
            dlg.set_step(2)
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText(
                "IngeTrazo can't round these edges together: where they meet, the corners aren't square (a "
                "hexagon's are 120 degrees), and its rounding only joins square corners. Nothing was changed. On a "
                "shape like this you can round the upright edges, or the top and bottom edges, but not both on one "
                "face - or pick All edges (that works, done in two goes). (%s)" % state['second'])
            dlg.viewport.update()
            return False
        elif two:
            msg = "%s, %.2f mm, done in two goes (%d edges, then %d round the ends)." % (
                name, v['size'], len(two[0]), state.get('n2', 0))
        if gappy:
            msg += (" It came out with gaps (some steps were under IngeTrazo's 0.1 mm) - Undo, and try a bigger "
                    "size or fewer segments.")
        dlg.lbl_report.setText(msg + ("" if not v.get('adjust') else
                                      "  Change the size, curve or shape to adjust it."))
        dlg.lbl_count.setText("No edges picked")
        RoundBevelTool._last = dict(cmd=cmd, segs=segs, v=v)
        dlg.viewport.update()
        return True

    def readjust(self, dlg):
        """Takes the last round back and does it again with what the window says now."""
        last = getattr(RoundBevelTool, '_last', None)
        if not last:
            return
        hist = dlg.viewport.history
        if not getattr(hist, 'undo_stack', None) or hist.undo_stack[-1] is not last['cmd']:
            RoundBevelTool._last = None
            return
        hist.undo()
        if RoundBevelTool._made and RoundBevelTool._made[-1] is last['cmd']:
            RoundBevelTool._made.pop()
        mesh = dlg.viewport.scene.mesh
        edges = []
        for a, b in last['segs']:
            try:
                va, vb = mesh.vertex_at(QVector3D(*a)), mesh.vertex_at(QVector3D(*b))
                e = mesh.find_edge(va, vb) if va is not None and vb is not None else None
            except Exception:
                e = None
            if e is None:
                dlg.lbl_report.setText("Couldn't find the edges again to adjust - pick them and Round it.")
                RoundBevelTool._last = None
                return
            edges.append(e)
        dlg.viewport.scene.clear_selection()
        if self.apply(dlg, edges=edges, adjusting=True):
            return
        why = dlg.lbl_report.text()
        # that didn't work: put the last good one back
        good = last['v']
        cur = dlg.values()
        _set_values(dlg, good)
        if self.apply(dlg, edges=edges, adjusting=True):
            dlg.lbl_report.setStyleSheet("color: #b00;")
            dlg.lbl_report.setText("That couldn't be done (%s) - put back as it was." % why)
        _set_values(dlg, cur, quiet=True)

    def undo(self, dlg):
        hist = dlg.viewport.history
        made = RoundBevelTool._made
        stack = getattr(hist, 'undo_stack', [])
        if made and stack and stack[-1] is made[-1]:
            hist.undo()
            made.pop()
            dlg.lbl_report.setStyleSheet("")
            dlg.lbl_report.setText("Taken back.")
        else:
            dlg.lbl_report.setText("Something else has been done since - use Ctrl+Z to step back.")
        dlg.b_undo.setEnabled(bool(made))
        dlg.refresh()
        dlg.viewport.update()


def run(viewport=None):
    RoundBevelTool().on_activate(viewport)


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
