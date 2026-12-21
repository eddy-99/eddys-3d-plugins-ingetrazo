# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Farm & Industrial for IngeTrazo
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
3D Farm & Industrial - farm buildings, outbuildings and small factory units for IngeTrazo.

  * Dutch barn: steel stanchions with a curved (or pitched) open roof, the back and ends
    clad down from the eaves as far as you like.
  * Cart shed / open-fronted shed: posts along the front, walls round the back and ends.
  * Lean-to: select a wall face and it builds off it, the roof sloping away from the wall.
  * Nissen hut: a half-round corrugated shell with end walls, a door and windows.
  * Northlight factory: the saw-tooth roof, its steep faces glazed.
  * Factory unit: a modern portal-frame unit, box-profile cladding, a roller shutter door,
    a side door, windows and louvred vents in the gables.

Louvred vents are see-through: slanted slats with gaps between them, in a frame, over a hole
in the wall. Sliding barn doors hang on a rail; roller shutters have their slats, guides and
coil box. Walls and roofs can be plain, corrugated, box profile or timber boarded.

Select a flat face (the ground) and click Build: the building stands on it, along its longest
edge (0 for the length or width fills the face). For a lean-to, select the wall face. Nothing
selected: it goes at the origin. Every wall, roof sheet, door and vent is a piece of its own,
so each prints lying flat. Sizes are real-world mm: Scale Studio takes it down to your scale.
Ctrl+Alt+Shift+G.
"""

import math
import os
import json
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtCore import Qt
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QComboBox, QCheckBox,
                               QDoubleSpinBox, QSpinBox, QPushButton, QLabel, QMessageBox, QWidget,
                               QTabWidget)

PLUGIN_NAME = "3D Farm & Industrial"
VERSION = "1.5"  # 1.5: a proper ridge cap - a bent sheet lying on the roof (it was a solid wedge hanging below the roof at the gables, with the ribs poking through it); the ribs stop at the cap; door ledges, braces and roller shutter slats stand out more so they print; new tick "Doors and windows print with their wall" (one piece each wall); 1.4: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; 1.3: walls stop just under the roof (they showed through it); pieces longer than the Split setting (15 m to start) are cut into parts that fit the print bed - walls cut between the openings, roof sheets, curved sheets, beams and northlight slopes; 1.2: everything lies flat on the print bed - curved roofs printed flat beside the building (warm and bend them into shape, like the Bridges arch lining), and each window, vent, post, tie and beam a piece of its own; 1.1: windows see-through (no glass unless you tick Glass in the windows); each door, sliding door and roller shutter a piece of its own; 1.0: Dutch barn, cart shed, lean-to, Nissen hut, northlight factory and factory unit; see-through louvred vents, sliding barn doors, roller shutters, windows; plain, corrugated, box profile or boarded cladding

SCALE = 0.001            # sizes are in mm; IngeTrazo stores geometry in metres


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
MAKES = [("dutch", "Dutch barn"), ("cartshed", "Cart shed / open-fronted shed"),
         ("leanto", "Lean-to (off a wall)"), ("nissen", "Nissen hut"),
         ("northlight", "Northlight factory (saw-tooth roof)"), ("unit", "Factory unit (portal frame)")]
ROOFS = [("pitched", "Pitched (two slopes)"), ("curved", "Curved (Dutch barn)"), ("mono", "Mono (one slope)")]
CLADS = [("corrugated", "Corrugated sheet"), ("box", "Box profile sheet"), ("boards", "Timber boards"),
         ("plain", "Plain (for bricks, or paint)")]
POSTS = [("steel", "Steel stanchions (H section)"), ("timber", "Timber posts")]
FRONTS = [("open", "Open, on posts"), ("wall", "Walled, with a door")]
DOORS = [("sliding", "Sliding barn door"), ("door", "Ordinary door"), ("shutter", "Roller shutter"),
         ("none", "No door")]

DEFAULTS = dict(make='dutch', length=0.0, width=0.0, eaves=5000.0, bay=4500.0, roof='curved', pitch=20.0,
                rise=1500.0, overhang=300.0, roof_t=40.0, roof_clad='corrugated', wall_clad='corrugated',
                wall_t=100.0, clad_drop=2500.0, post_style='steel', post_w=200.0, beam_d=250.0,
                front='open', door='sliding', door_w=3000.0, door_h=3000.0, win_n=3, win_w=1200.0,
                win_h=1000.0, vents=True, vent_w=900.0, vent_h=600.0, teeth=4, glaze=True, floor=False,
                flip=False, back_wall=True, end_walls=True, rib_sp=0.0, glass=False, curve_flat=True, split=15000.0,
                join_openings=False)

MAKE_DEFAULTS = {
    'dutch': dict(length=18000.0, width=9000.0, eaves=5000.0, bay=4500.0, roof='curved', rise=1800.0,
                  overhang=300.0, roof_clad='corrugated', wall_clad='corrugated', clad_drop=2500.0,
                  post_style='steel', post_w=200.0, back_wall=True, end_walls=True),
    'cartshed': dict(length=12000.0, width=5500.0, eaves=3000.0, bay=3000.0, roof='pitched', pitch=35.0,
                     overhang=300.0, roof_clad='plain', wall_clad='boards', wall_t=225.0,
                     post_style='timber', post_w=200.0, vents=False),
    'leanto': dict(length=0.0, width=2500.0, eaves=2200.0, bay=2500.0, roof='mono', pitch=15.0,
                   overhang=200.0, roof_clad='corrugated', wall_clad='boards', wall_t=100.0, front='open',
                   door='door', door_w=900.0, door_h=2000.0, post_style='timber', post_w=150.0),
    'nissen': dict(length=11000.0, width=5000.0, roof_clad='corrugated', wall_clad='boards', wall_t=100.0,
                   door='door', door_w=1200.0, door_h=2100.0, win_n=2, win_w=900.0, win_h=900.0),
    'northlight': dict(length=24000.0, width=15000.0, eaves=5000.0, teeth=4, pitch=25.0, roof_clad='plain',
                       wall_clad='plain', wall_t=225.0, door='shutter', door_w=4000.0, door_h=4500.0,
                       win_n=5, win_w=1800.0, win_h=1800.0, overhang=0.0, glaze=True),
    'unit': dict(length=20000.0, width=12000.0, eaves=6000.0, pitch=8.0, roof='pitched', overhang=200.0,
                 roof_clad='box', wall_clad='box', wall_t=100.0, door='shutter', door_w=4500.0,
                 door_h=5000.0, win_n=4, win_w=1500.0, win_h=1200.0, vents=True),
}

PRESETS = [
    ("Dutch barn, curved roof, 4 bays", dict(DEFAULTS, make='dutch', **MAKE_DEFAULTS['dutch'])),
    ("Dutch barn, open all round", dict(DEFAULTS, make='dutch', **dict(MAKE_DEFAULTS['dutch'], back_wall=False,
                                                                      end_walls=False))),
    ("Cart shed, slate roof, 4 bays", dict(DEFAULTS, make='cartshed', **MAKE_DEFAULTS['cartshed'])),
    ("Lean-to woodstore, open front", dict(DEFAULTS, make='leanto', **MAKE_DEFAULTS['leanto'])),
    ("Lean-to outhouse with a door", dict(DEFAULTS, make='leanto', **dict(MAKE_DEFAULTS['leanto'], front='wall',
                                                                         width=1800.0))),
    ("Nissen hut", dict(DEFAULTS, make='nissen', **MAKE_DEFAULTS['nissen'])),
    ("Northlight weaving shed, 4 teeth", dict(DEFAULTS, make='northlight', **MAKE_DEFAULTS['northlight'])),
    ("Small factory unit, roller shutter", dict(DEFAULTS, make='unit', **MAKE_DEFAULTS['unit'])),
]

UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_farm_industrial.json")
PRESETS_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Farm & Industrial")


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


# ---------------------------------------------------------------------------
# Solids, in the building's own mm: x along the length, y across (front at y = 0), z up.
# A solid is a list of faces (outer points, [holes]).
# ---------------------------------------------------------------------------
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


def rect(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def box(x0, x1, y0, y1, z0, z1):
    if x1 - x0 < 1e-6 or y1 - y0 < 1e-6 or z1 - z0 < 1e-6:
        return None
    return plate(rect(x0, x1, y0, y1), [], (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0),
                 z0, z1)


def _add(lst, so):
    if so:
        lst.append(so)


# ---------------------------------------------------------------------------
# A wall's own frame: u along the wall (seen from outside, left to right), v up, t inward
# ---------------------------------------------------------------------------
class WallFrame:
    def __init__(self, O, U, Wn):
        self.O, self.U, self.V, self.W = O, U, (0.0, 0.0, 1.0), Wn

    def plate(self, outline, holes, t0, t1):
        return plate(outline, holes, self.O, self.U, self.V, self.W, t0, t1)

    def P(self, u, v, t):
        return v_add(self.O, v_add(v_mul(self.U, u), v_add(v_mul(self.V, v), v_mul(self.W, t))))

    def section(self, outline_vt, u0, u1):
        """A solid whose cross-section (in v, t) runs along the wall from u0 to u1 - a slat."""
        O = v_add(self.O, v_mul(self.U, 0.0))
        return plate(outline_vt, [], O, self.V, self.W, self.U, u0, u1)


def wall_frames(L, W):
    return {'front': WallFrame((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
            'back': WallFrame((L, W, 0.0), (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0)),
            'left': WallFrame((0.0, W, 0.0), (0.0, -1.0, 0.0), (1.0, 0.0, 0.0)),
            'right': WallFrame((L, 0.0, 0.0), (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0))}


def u_to_y(side, u, W):
    return W - u if side == 'left' else u


def top_at(top, u):
    """Height of a wall's top line (a list of (u, v), u rising) at u."""
    if u <= top[0][0]:
        return top[0][1]
    for (a, va), (b, vb) in zip(top, top[1:]):
        if a <= u <= b:
            return va if b - a < 1e-9 else va + (vb - va) * (u - a) / (b - a)
    return top[-1][1]


RIB_SP = {'corrugated': 150.0, 'box': 250.0}


def rib_size(clad):
    """(spacing, rib width, how far it stands out) for corrugated or box-profile sheet. The
    spacing is a setting: real corrugations are 76 mm apart, but at OO that's too fine to print,
    so it starts at 150 mm (2 mm at OO)."""
    sp = max(40.0, RIB_SP.get(clad, 150.0))
    if clad == 'box':
        return sp, sp * 0.25, min(35.0, sp * 0.12)
    return sp, sp * 0.4, min(25.0, sp * 0.18)


def cladding(fr, u0, u1, vb, top, holes, clad, out_t):
    """The ribs or boards on the outside of a wall: corrugations and box-profile ribs run up,
    boards run along. They stop round the openings and under the top line."""
    sols = []
    if clad in ('corrugated', 'box'):
        sp, rw, ro = rib_size(clad)
        u = u0 + sp / 2
        while u + rw / 2 < u1 - 1:
            a, b = u - rw / 2, u + rw / 2
            vt = min(top_at(top, a), top_at(top, b)) - 5.0
            segs = [(vb + 5.0, vt)]
            for (hu0, hu1, hv0, hv1) in holes:
                if b > hu0 - 5 and a < hu1 + 5:
                    nxt = []
                    for s0, s1 in segs:
                        if hv0 - 5 > s0:
                            nxt.append((s0, min(s1, hv0 - 5)))
                        if hv1 + 5 < s1:
                            nxt.append((max(s0, hv1 + 5), s1))
                    segs = nxt
            for s0, s1 in segs:
                if s1 - s0 > rw:
                    _add(sols, fr.plate([(a, s0), (b, s0), (b, s1), (a, s1)], [], -ro, 0.0))
            u += sp
    elif clad == 'boards':
        bh, lap = 150.0, 6.0
        v = vb + 5.0
        while v + bh * 0.25 < max(p[1] for p in top) - 5:
            v0, v1 = v, v + 18.0                       # the shadow line under each board's lap
            # where along the wall the strip fits under the top line
            runs, inside, start = [], False, None
            steps = max(2, int((u1 - u0) / 25.0))
            for k in range(steps + 1):
                uu = u0 + (u1 - u0) * k / steps
                ok = top_at(top, uu) - 5 >= v1
                if ok and not inside:
                    inside, start = True, uu
                elif not ok and inside:
                    inside = False
                    runs.append((start, uu - (u1 - u0) / steps))
            if inside:
                runs.append((start, u1))
            for r0, r1 in runs:
                segs = [(r0 + 5.0, r1 - 5.0)]
                for (hu0, hu1, hv0, hv1) in holes:
                    if v1 > hv0 - 5 and v0 < hv1 + 5:
                        nxt = []
                        for s0, s1 in segs:
                            if hu0 - 5 > s0:
                                nxt.append((s0, min(s1, hu0 - 5)))
                            if hu1 + 5 < s1:
                                nxt.append((max(s0, hu1 + 5), s1))
                        segs = nxt
                for s0, s1 in segs:
                    if s1 - s0 > 20:
                        _add(sols, fr.plate(rect(s0, s1, v0, v1), [], -lap, 0.0))
            v += bh
    return sols


ROOF_GAP = 10.0       # walls stop this far under the roof, so the two never share a face


def chunks(a, b, avoid=()):
    """a..b cut into lengths no longer than the Split setting (0 = never cut), the cuts moved
    clear of anything in avoid ((from, to) ranges - the doors and windows)."""
    sp = OPTS.get('split', 0.0)
    n = b - a
    if sp <= 0 or n <= sp * 1.02:
        return [(a, b)]
    k = int(math.ceil(n / sp))
    cuts = []
    for i in range(1, k):
        c = a + n * i / k
        for h0, h1 in avoid:
            if h0 - 60.0 < c < h1 + 60.0:
                c = h0 - 60.0 if c - h0 < h1 - c else h1 + 60.0
        lo = cuts[-1] + 200.0 if cuts else a + 200.0
        if lo < c < b - 200.0:
            cuts.append(c)
    edges = [a] + cuts + [b]
    return list(zip(edges, edges[1:]))


def piece_names(nm, n):
    return [nm] if n == 1 else ["%s (part %d of %d)" % (nm, i + 1, n) for i in range(n)]


def wall(fr, u0, u1, vb, top, holes, t0, t1, clad):
    """A wall: from u0 to u1 along, vb up to the top line (less a little, to stay under the roof),
    with rectangular holes; cladding on the outside. Too long for the bed: cut between the
    openings. Returns [(wall solid, [cladding solids])] - one for each part."""
    top = [(u, v - ROOF_GAP) for u, v in top]
    out = []
    for a, b in chunks(u0, u1, [(h[0], h[1]) for h in holes]):
        tp = [(a, top_at(top, a))] + [p for p in top if a + 1e-6 < p[0] < b - 1e-6] + [(b, top_at(top, b))]
        hs = [h for h in holes if h[0] >= a - 1e-6 and h[1] <= b + 1e-6]
        outline = [(a, vb), (b, vb)] + list(reversed(tp))
        main = fr.plate(outline, [rect(*h) for h in hs], t0, t1)
        ribs = cladding(fr, a, b, vb, tp, hs, clad, t1 - t0) if clad != 'plain' else []
        # ribs stand out from the wall's outside face (t0)
        if ribs and abs(t0) > 1e-9:
            ribs = [[([v_sub(p, v_mul(fr.W, -t0)) for p in o], [[v_sub(p, v_mul(fr.W, -t0)) for p in h] for h in hs_])
                     for o, hs_ in so] for so in ribs]
        out.append((main, ribs))
    return out


def add_wall(parts, nm, pieces):
    for name, (main, ribs) in zip(piece_names(nm, len(pieces)), pieces):
        _add(parts.setdefault(name, []), main)
        parts[name].extend(ribs)


def add_long_box(parts, nm, x0, x1, y0, y1, z0, z1, along='x'):
    """A beam or gutter, cut into parts if it's too long for the bed."""
    rng = chunks(x0, x1) if along == 'x' else chunks(y0, y1)
    for name, (a, b) in zip(piece_names(nm, len(rng)), rng):
        if along == 'x':
            _add(parts.setdefault(_own(parts, name) if name in parts else name, []), box(a, b, y0, y1, z0, z1))
        else:
            _add(parts.setdefault(_own(parts, name) if name in parts else name, []), box(x0, x1, a, b, z0, z1))


# ---------------------------------------------------------------------------
# Openings: windows, doors, sliding doors, roller shutters, louvred vents
# ---------------------------------------------------------------------------
OPTS = {'glass': False, 'curve_flat': True, 'split': 15000.0, 'join_openings': False}
DETAIL = 40.0     # 1.5: how far door ledges, braces and shutter slats stand out (0.5 mm at OO - enough to print)


def _own(parts, base):
    """A name for a piece of its own: 'Door 1', 'Door 2'..."""
    k = 1
    while "%s %d" % (base, k) in parts:
        k += 1
    return "%s %d" % (base, k)


def window_unit(fr, u0, u1, v0, v1, T, parts):
    fb = max(40.0, min(80.0, (u1 - u0) * 0.06))
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    panes = [rect(u0 + fb, um - fb / 2, v0 + fb, vm - fb / 2), rect(um + fb / 2, u1 - fb, v0 + fb, vm - fb / 2),
             rect(u0 + fb, um - fb / 2, vm + fb / 2, v1 - fb), rect(um + fb / 2, u1 - fb, vm + fb / 2, v1 - fb)]
    tm = T * 0.3
    _add(parts.setdefault(_own(parts, 'Window'), []), fr.plate(rect(u0, u1, v0, v1), panes, tm, tm + min(70.0, T * 0.6)))
    if OPTS['glass']:
        _add(parts.setdefault(_own(parts, 'Glass'), []), fr.plate(rect(u0 + fb * 0.5, u1 - fb * 0.5, v0 + fb * 0.5,
                                                          v1 - fb * 0.5), [], tm + min(70.0, T * 0.6),
                                                     tm + min(70.0, T * 0.6) + 4.0))


def plain_door(fr, u0, u1, v0, v1, T, parts):
    t0 = min(T * 0.4, 60.0)
    leaf = fr.plate(rect(u0 + 3, u1 - 3, v0, v1 - 3), [], t0, t0 + 45.0)
    sols = [leaf]
    # ledges across the leaf, standing out a little
    for vv in (v0 + 250.0, (v0 + v1) / 2, v1 - 300.0):
        _add(sols, fr.plate(rect(u0 + 60, u1 - 60, vv - 75, vv + 75), [], t0 - DETAIL, t0))   # 1.5: stands out more
    parts.setdefault(_own(parts, 'Door'), []).extend([s for s in sols if s])


def sliding_door(fr, u0, u1, v0, v1, parts):
    """A ledged and braced sliding door hanging outside the doorway, on a rail."""
    w, h = u1 - u0, v1 - v0
    a, b, c, d = u0 - 75.0, u1 + 75.0, v0 + 10.0, v1 + 75.0
    sols = [fr.plate(rect(a, b, c, d), [], -70.0, -25.0)]
    led = []
    for vv in (c + 200.0, (c + d) / 2, d - 200.0):
        led.append(vv)
        _add(sols, fr.plate(rect(a + 40, b - 40, vv - 75, vv + 75), [], -70.0 - DETAIL, -70.0))
    # braces between the ledges, rising toward the hanging side
    for lo, hi in ((led[0], led[1]), (led[1], led[2])):
        bw = 130.0
        x0, x1 = a + 80, b - 80
        y0, y1 = lo + 75, hi - 75
        dx, dy = x1 - x0, y1 - y0
        L_ = math.hypot(dx, dy)
        nx, ny = -dy / L_ * bw / 2, dx / L_ * bw / 2
        _add(sols, fr.plate([(x0 + nx, y0 + ny), (x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny)],
                            [], -70.0 - DETAIL * 0.85, -70.0))
    # the rail along the top, twice the door's width so it can slide open
    rail = [fr.plate(rect(a - 50, b + w + 100, d + 40, d + 120), [], -60.0, 0.0)]
    for uu in (a + 150, b - 150):
        _add(rail, fr.plate(rect(uu - 40, uu + 40, d - 80, d + 110), [], -80.0, -60.0))
    nm = _own(parts, 'Sliding door')
    parts.setdefault(nm, []).extend([s for s in sols if s])
    parts.setdefault(nm.replace('Sliding door', 'Door rail'), []).extend([s for s in rail if s])


def roller_shutter(fr, u0, u1, v0, v1, T, parts):
    """The slatted curtain in the doorway, its guides up each side and the coil box at the top."""
    tc = min(T * 0.5, 50.0)
    sols = [fr.plate(rect(u0, u1, v0, v1), [], tc, tc + 15.0)]
    # 1.5: fewer, bolder slats, so they print (real ones are far too fine at model sizes)
    v = v0 + 150.0
    while v < v1 - 40:
        _add(sols, fr.plate(rect(u0 + 2, u1 - 2, v - 20, v + 20), [], tc - DETAIL, tc))
        v += 150.0
    guides = []
    for gu0, gu1 in ((u0 - 90.0, u0 + 10.0), (u1 - 10.0, u1 + 90.0)):
        _add(guides, fr.plate(rect(gu0, gu1, v0, v1 + 50.0), [], -60.0, 0.0))
    _add(guides, fr.plate(rect(u0 - 120.0, u1 + 120.0, v1 + 50.0, v1 + 450.0), [], -400.0, 0.0))
    nm = _own(parts, 'Roller shutter')
    parts.setdefault(nm, []).extend([s for s in sols if s])
    parts.setdefault(nm.replace('Roller shutter', 'Shutter guides & box'), []).extend(guides)


def louvred_vent(fr, u0, u1, v0, v1, T, parts, name='Louvred vent'):
    """A louvred vent you can see through: a frame round the hole and slanted slats with clear
    gaps between them (looking straight in you see light through every gap)."""
    fw = max(30.0, min(60.0, (u1 - u0) * 0.08))
    depth = max(40.0, min(T, 120.0))
    sols = [fr.plate(rect(u0, u1, v0, v1), [rect(u0 + fw, u1 - fw, v0 + fw, v1 - fw)], 0.0, depth)]
    iv0, iv1 = v0 + fw, v1 - fw
    pitch = max(60.0, min(120.0, (iv1 - iv0) / 4.0))
    n = max(2, int((iv1 - iv0) / pitch))
    pitch = (iv1 - iv0) / n
    # each slat: a thin board at 45 degrees; seen straight on it covers ~60% of the pitch,
    # leaving a clear gap below it
    th = max(8.0, pitch * 0.12)
    drop = pitch * 0.45                                 # how far it falls front to back
    tf, tb = depth * 0.15, depth * 0.15 + drop          # front and back of the slat (t)
    for k in range(n):
        top = iv0 + (k + 1) * pitch - pitch * 0.08
        # in (v, t): high at the back, low at the front (rain runs out)
        sec = [(top - drop - th, tf), (top - drop, tf), (top, tb), (top - th, tb)]
        _add(sols, fr.section(sec, u0 + fw - 2.0, u1 - fw + 2.0))
    parts.setdefault(_own(parts, name), []).extend([s for s in sols if s])


def opening_pieces(fr, kind, u0, u1, v0, v1, T, parts):
    if kind == 'window':
        window_unit(fr, u0, u1, v0, v1, T, parts)
    elif kind == 'door':
        plain_door(fr, u0, u1, v0, v1, T, parts)
    elif kind == 'sliding':
        sliding_door(fr, u0, u1, v0, v1, parts)
    elif kind == 'shutter':
        roller_shutter(fr, u0, u1, v0, v1, T, parts)
    elif kind == 'vent':
        louvred_vent(fr, u0, u1, v0, v1, T, parts)


# ---------------------------------------------------------------------------
# Posts and beams
# ---------------------------------------------------------------------------
def post(cx, cy, z0, z1, w, style):
    if style == 'steel':
        f = w * 0.12
        t = w * 0.09
        h = w / 2
        ol = [(-h, -h), (h, -h), (h, -h + f), (t / 2, -h + f), (t / 2, h - f), (h, h - f), (h, h), (-h, h),
              (-h, h - f), (-t / 2, h - f), (-t / 2, -h + f), (-h, -h + f)]
        ol = [(cx + a, cy + b) for a, b in ol]
        return plate(ol, [], (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), z0, z1)
    return box(cx - w / 2, cx + w / 2, cy - w / 2, cy + w / 2, z0, z1)


def bay_xs(L, bay, inset):
    n = max(1, int(round(L / max(500.0, bay))))
    return [inset + (L - 2 * inset) * i / n for i in range(n + 1)]


# ---------------------------------------------------------------------------
# Roofs
# ---------------------------------------------------------------------------
def roof_under(v, W):
    """The roof's underside height above a line across the building (y), and the ridge."""
    E, p = v['eaves'], math.radians(max(1.0, min(70.0, v['pitch'])))
    kind = v['roof']
    if kind == 'pitched':
        return lambda y: E + min(max(y, 0.0), max(W - y, 0.0)) * math.tan(p)
    if kind == 'mono':
        if v['make'] == 'leanto':
            return lambda y: E + y * math.tan(p)        # high at the wall (the back)
        return lambda y: E + (W - y) * math.tan(p)      # high at the front
    # curved: a circle through both eaves and the rise in the middle
    h = max(100.0, min(v['rise'], W * 0.49))
    R = (W * W / 4.0 + h * h) / (2 * h)
    zc = E + h - R

    def f(y):
        d = R * R - (y - W / 2) ** 2
        return zc + math.sqrt(max(0.0, d))
    return f


def slope_sheet(L, oh_x, ya, za, yb, zb, oh, rt, clad, parts, name, ends=(0.0, 0.0), rib_stop=0.0):
    """A flat roof sheet whose underside runs from (ya, za) up to (yb, zb) across, the whole length
    (plus the overhang at each end), oh past the low edge. Corrugations run down the slope."""
    d = v_norm((0.0, yb - ya, zb - za))
    Ls = math.hypot(yb - ya, zb - za)
    O = (0.0, ya - d[1] * oh, za - d[2] * oh)
    U = (1.0, 0.0, 0.0)
    nrm = v_cross(U, d)
    if nrm[2] < 0:
        nrm = v_mul(nrm, -1.0)
    rng = chunks(-oh_x, L + oh_x)
    for nm, (s0, s1) in zip(piece_names(name, len(rng)), rng):
        sols = [plate(rect(s0, s1, 0.0, Ls + oh + ends[1]), [], O, U, d, nrm, 0.0, rt)]
        if clad in ('corrugated', 'box'):
            sp, rw, ro = rib_size(clad)
            x = s0 + sp / 2
            while x + rw / 2 < s1:
                _add(sols, plate(rect(x - rw / 2, x + rw / 2, 0.0, Ls + oh + ends[1] - 5.0 - rib_stop), [], O, U, d,
                                 nrm, rt, rt + ro))
                x += sp
        parts.setdefault(nm, []).extend([s for s in sols if s])
    return O, d, nrm


def flat_sheet(parts, nm, x0, x1, arc, rt, clad, slot):
    """A curved roof sheet opened out flat, lying on the ground in front of the building, to
    print flat and warm and bend into the curve. Its corrugations run across it (round the
    curve once it's bent)."""
    gap = 1000.0
    y1 = -gap - slot * (arc + gap)
    y0 = y1 - arc
    rng = chunks(x0, x1)
    for name, (a, b) in zip(piece_names(nm, len(rng)), rng):
        a_, b_ = a + (100.0 if a > x0 else 0.0), b          # a small gap between the parts
        sols = [box(a_, b_, y0, y1, 0.0, rt)]
        if clad in ('corrugated', 'box'):
            sp, rw, ro = rib_size(clad)
            x = a_ + sp / 2
            while x + rw / 2 < b_:
                _add(sols, box(x - rw / 2, x + rw / 2, y0 + 5.0, y1 - 5.0, rt, rt + ro))
                x += sp
        parts.setdefault(name, []).extend([s for s in sols if s])


def curved_roof(L, W, v, parts):
    """The Dutch barn's curved roof, in two halves (each prints on its own), corrugations
    running round the curve."""
    E = v['eaves']
    h = max(100.0, min(v['rise'], W * 0.49))
    R = (W * W / 4.0 + h * h) / (2 * h)
    zc = E + h - R
    rt = v['roof_t']
    oh = v['overhang']
    a_front = math.atan2(E - zc, -W / 2)
    a_back = math.atan2(E - zc, W / 2)
    ext = oh / R
    halves = [("Roof (front half)", a_front + ext, math.pi / 2), ("Roof (back half)", math.pi / 2, a_back - ext)]
    n = 18
    if OPTS['curve_flat']:
        for i, (nm, a0, a1) in enumerate(halves):
            flat_sheet(parts, nm + " - print flat, bend to fit", -oh, L + oh, (R + rt / 2) * abs(a0 - a1), rt,
                       v['roof_clad'], i)
        return R, zc
    for nm, a0, a1 in halves:
        angs = [a0 + (a1 - a0) * k / n for k in range(n + 1)]

        def band(r0, r1, angs=angs):
            outer = [(W / 2 + r1 * math.cos(a), zc + r1 * math.sin(a)) for a in angs]
            inner = [(W / 2 + r0 * math.cos(a), zc + r0 * math.sin(a)) for a in reversed(angs)]
            return outer + inner
        U, V, Wd = (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)
        rng = chunks(-oh, L + oh)
        for name, (a, b) in zip(piece_names(nm, len(rng)), rng):
            sols = [plate(band(R, R + rt), [], (0.0, 0.0, 0.0), U, V, Wd, a, b)]
            if v['roof_clad'] in ('corrugated', 'box'):
                sp, rw, ro = rib_size(v['roof_clad'])
                x = a + sp / 2
                while x + rw / 2 < b:
                    _add(sols, plate(band(R + rt, R + rt + ro, angs[::3]), [], (0.0, 0.0, 0.0), U, V, Wd,
                                     x - rw / 2, x + rw / 2))
                    x += sp
            parts.setdefault(name, []).extend([s for s in sols if s])
    return R, zc


# ---------------------------------------------------------------------------
# The buildings
# ---------------------------------------------------------------------------
def gable_top(side, W, T, under, n=1):
    """The top line of an end wall, from u = T to W - T, under the roof."""
    us = [T + (W - 2 * T) * k / n for k in range(n + 1)]
    if n == 1 and abs(under(W / 2) - under(T)) > 1 and abs(under(W / 2) - under(W - T)) > 1:
        us = [T, W / 2, W - T]
    return [(u, under(u_to_y(side, u, W))) for u in us]


def end_holes(v, W, under, side, kind_door, with_vent, T):
    """Holes (and what goes in them) for a gable end: the door in the middle, a vent up in the apex."""
    holes = []
    if kind_door and kind_door != 'none':
        dw, dh = min(v['door_w'], W - 2 * T - 400), min(v['door_h'], v['eaves'] - 300)
        if dw > 300 and dh > 500:
            holes.append((kind_door, W / 2 - dw / 2, W / 2 + dw / 2, 0.0, dh))
    if with_vent:
        top = under(W / 2)
        vw, vh = v['vent_w'], v['vent_h']
        v1 = top - max(200.0, vh * 0.4)
        v0 = v1 - vh
        lo = max(h[4] for h in holes) + 300 if holes else v['eaves'] * 0.5
        if v0 > lo and vw < W - 2 * T - 400:
            # it must sit under the slopes: narrow enough at its top corners
            if min(under(W / 2 - vw / 2), under(W / 2 + vw / 2)) > v1 + 50:
                holes.append(('vent', W / 2 - vw / 2, W / 2 + vw / 2, v0, v1))
    return holes


def side_windows(v, L, T, lo_u, hi_u, top_v):
    n = int(v['win_n'])
    if n <= 0:
        return []
    ww, wh = v['win_w'], v['win_h']
    span = hi_u - lo_u
    if ww * n > span * 0.8:
        ww = span * 0.8 / n
    v1 = min(top_v - 400.0, 900.0 + wh)
    v0 = v1 - wh
    if v0 < 300:
        return []
    out = []
    for i in range(n):
        uc = lo_u + span * (i + 0.5) / n
        out.append(('window', uc - ww / 2, uc + ww / 2, v0, v1))
    return out


def build_walls(v, L, W, under, spec, parts, report):
    """spec: {side: (holes with kinds, vb, outside)} - builds each wall, its cladding and what
    goes in its holes. A wall with outside=True hangs outside the posts (cladding)."""
    T = v['wall_t']
    frs = wall_frames(L, W)
    for side, (holes, vb, outside) in spec.items():
        fr = frs[side]
        if side in ('front', 'back'):
            u0, u1 = (0.0, L)
            y_line = 0.0 if side == 'front' else W
            if outside:
                top = [(u0, v['eaves']), (u1, v['eaves'])]
            else:
                top = [(u0, under(y_line + (T if side == 'front' else -T)) if v['roof'] == 'mono' else v['eaves']),
                       (u1, under(y_line + (T if side == 'front' else -T)) if v['roof'] == 'mono' else v['eaves'])]
                if v['roof'] == 'mono':
                    zz = min(under(y_line), under(y_line + (T if side == 'front' else -T)))
                    top = [(u0, zz), (u1, zz)]
        else:
            u0, u1 = (0.0, W) if outside else (T, W - T)
            if outside:
                top = [(u0, v['eaves']), (u1, v['eaves'])]
            else:
                top = gable_top(side, W, T, under, n=(16 if v['roof'] == 'curved' else 1))
        t0, t1 = ((-T, 0.0) if outside else (0.0, T))
        hl = [(a, b, c, d) for _k, a, b, c, d in holes]
        pieces = wall(fr, u0, u1, vb, top, hl, t0, t1, v['wall_clad'])
        nm = {'front': "Front wall", 'back': "Back wall", 'left': "End wall (left)",
              'right': "End wall (right)"}[side]
        if outside:
            nm = nm.replace("wall", "cladding")
        add_wall(parts, nm, pieces)
        names = piece_names(nm, len(pieces))
        rngs = chunks(u0, u1, [(h[0], h[1]) for h in hl])
        for kind, a, b, c, d in holes:
            if outside:
                continue
            before = set(parts)
            opening_pieces(fr, kind, a, b, c, d, T, parts)
            report[kind] = report.get(kind, 0) + 1
            if OPTS.get('join_openings'):
                # 1.5: the door or window goes in with its wall - one piece to print (glass stays apart)
                home = names[0]
                for nm_, (ra, rb) in zip(names, rngs):
                    if ra - 1e-6 <= a and b <= rb + 1e-6:
                        home = nm_
                for k_ in [k_ for k_ in parts if k_ not in before and not k_.startswith('Glass')]:
                    parts[home].extend(parts.pop(k_))


def posts_along(v, xs, y, z_top, parts, name="Post"):
    for x in xs:
        _add(parts.setdefault(_own(parts, name), []), post(x, y, 0.0, z_top, v['post_w'], v['post_style']))


def build_dutch(v, L, W, parts, report):
    v = dict(v)
    if v['roof'] == 'mono':
        v['roof'] = 'curved'
    under = roof_under(v, W)
    pw = v['post_w']
    xs = bay_xs(L, v['bay'], pw / 2)
    bd = v['beam_d']
    E = v['eaves']
    for y in (pw / 2, W - pw / 2):
        posts_along(v, xs, y, E - bd, parts, "Stanchion")
        add_long_box(parts, "Eaves beam %s" % ("(front)" if y < W / 2 else "(back)"), 0.0, L, y - pw / 2,
                     y + pw / 2, E - bd, E)
    # a tie across at every pair of stanchions, under the roof
    for x in xs:
        _add(parts.setdefault(_own(parts, "Tie"), []), box(x - pw * 0.3, x + pw * 0.3, pw, W - pw, E - bd * 0.8, E - bd * 0.2))
    report['bays'] = len(xs) - 1
    drop = max(0.0, min(v['clad_drop'], E))
    spec = {}
    if drop > 0:
        if v.get('back_wall', True):
            spec['back'] = ([], E - drop, True)
        if v.get('end_walls', True):
            spec['left'] = ([], E - drop, True)
            spec['right'] = ([], E - drop, True)
    build_walls(v, L, W, under, spec, parts, report)
    if v['roof'] == 'curved':
        curved_roof(L, W, v, parts)
    else:
        pitched_roof(v, L, W, under, parts)


def pitched_roof(v, L, W, under, parts):
    E, rt, oh = v['eaves'], v['roof_t'], v['overhang']
    zr = under(W / 2)
    p = math.radians(max(1.0, v['pitch']))
    # 1.5: the ridge cap - a bent sheet lying on the two slopes, cw out each side of the ridge. The ribs stop
    # just short of it and it is as thick as they stand, so it reads as a cap, not a wedge hanging below the
    # roof at the gables
    cw = 250.0
    clad = v['roof_clad']
    ro = rib_size(clad)[2] if clad in ('corrugated', 'box') else 0.0
    stop = cw / math.cos(p) + 10.0
    slope_sheet(L, oh, 0.0, E, W / 2, zr, oh, rt, clad, parts, "Roof (front slope)",
                ends=(0.0, rt * 0.5), rib_stop=stop)
    slope_sheet(L, oh, W, E, W / 2, zr, oh, rt, clad, parts, "Roof (back slope)", ends=(0.0, rt * 0.5), rib_stop=stop)
    ztop = zr + rt / math.cos(p)                  # the top of the roof sheets at the ridge
    tc = max(rt * 0.75, ro + 10.0)                # the cap's thickness (up from the sheet)
    lift = 0.5                                    # just clear of the sheets: no shared faces

    def zs(y):                                    # the top of the roof sheet, y out from the ridge
        return ztop - abs(y) * math.tan(p) + lift
    sec = [(-cw, zs(-cw)), (0.0, zs(0.0)), (cw, zs(cw)),
           (cw, zs(cw) + tc), (0.0, zs(0.0) + tc / math.cos(p)), (-cw, zs(-cw) + tc)]
    _add(parts.setdefault("Ridge", []), plate(sec, [], (0.0, W / 2, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0),
                                              (1.0, 0.0, 0.0), -oh - 10, L + oh + 10))


def mono_roof(v, L, W, under, parts, wall_side=False):
    E, rt, oh = v['eaves'], v['roof_t'], v['overhang']
    if v['make'] == 'leanto':
        slope_sheet(L, oh * 0.5, 0.0, under(0.0), W, under(W), oh, rt, v['roof_clad'], parts, "Roof")
    else:
        slope_sheet(L, oh, W, under(W), 0.0, under(0.0), oh, rt, v['roof_clad'], parts, "Roof",
                    ends=(0.0, oh))


def build_cartshed(v, L, W, parts, report):
    if v['roof'] == 'curved':
        v = dict(v, roof='pitched')
    under = roof_under(v, W)
    T, pw, E = v['wall_t'], v['post_w'], v['eaves']
    xs = bay_xs(L, v['bay'], pw / 2)
    ztop = under(0.0) if v['roof'] == 'mono' else E
    posts_along(v, xs[1:-1], pw / 2, ztop - v['beam_d'], parts)
    add_long_box(parts, "Front beam", T, L - T, 0.0, pw, ztop - v['beam_d'], ztop)
    report['bays'] = len(xs) - 1
    spec = {'back': ([], 0.0, False)}
    for side in ('left', 'right'):
        spec[side] = (end_holes(v, W, under, side, None, v['vents'] and v['roof'] == 'pitched', T), 0.0, False)
    # the ends run the full depth; the front corners are the ends' own piers
    build_walls(v, L, W, under, spec, parts, report)
    if v['roof'] == 'mono':
        mono_roof(v, L, W, under, parts)
    else:
        pitched_roof(v, L, W, under, parts)


def build_leanto(v, L, W, parts, report):
    v = dict(v, roof='mono')
    under = roof_under(v, W)
    T, pw = v['wall_t'], v['post_w']
    spec = {}
    if v['front'] == 'open':
        xs = bay_xs(L, v['bay'], pw / 2)
        posts_along(v, xs, pw / 2, under(0.0) - v['beam_d'], parts)
        add_long_box(parts, "Front beam", 0.0, L, 0.0, pw, under(0.0) - v['beam_d'], under(0.0))
        report['bays'] = len(xs) - 1
    else:
        holes = []
        if v['door'] != 'none':
            dw, dh = min(v['door_w'], L - 600), min(v['door_h'], under(0.0) - 150)
            if dw > 300 and dh > 500:
                holes.append((v['door'], L / 2 - dw / 2, L / 2 + dw / 2, 0.0, dh))
        if int(v['win_n']) > 0 and L > 2500:
            ww, wh = min(v['win_w'], 900.0), min(v['win_h'], 700.0)
            uc = L * 0.8 if L / 2 + v['door_w'] / 2 < L * 0.8 - ww / 2 - 150 else None
            if uc and under(0.0) - 250 > 1200 + wh:
                holes.append(('window', uc - ww / 2, uc + ww / 2, 1200.0, 1200.0 + wh))
        spec['front'] = (holes, 0.0, False)
    if v.get('end_walls', True):
        for side in ('left', 'right'):
            spec[side] = ([], 0.0, False)
    # the ends stop at the wall it's built against
    frs = wall_frames(L, W)
    for side, (holes, vb, outside) in spec.items():
        fr = frs[side]
        if side == 'front':
            zz = under(T)
            top = [(0.0, under(0.0)), (L, under(0.0))]
            top = [(0.0, min(zz, under(0.0))), (L, min(zz, under(0.0)))]
            u0, u1 = 0.0, L
        else:
            u0, u1 = (T, W) if side == 'right' else (0.0, W - T)
            top = [(u0, under(u_to_y(side, u0, W))), (u1, under(u_to_y(side, u1, W)))]
            if side == 'left':
                top = [(u0, under(W - u0)), (u1, under(W - u1))]
        pieces = wall(fr, u0, u1, vb, top, [(a, b, c, d) for _k, a, b, c, d in holes], 0.0, T, v['wall_clad'])
        nm = {'front': "Front wall", 'left': "End wall (left)", 'right': "End wall (right)"}[side]
        add_wall(parts, nm, pieces)
        for kind, a, b, c, d in holes:
            opening_pieces(fr, kind, a, b, c, d, T, parts)
            report[kind] = report.get(kind, 0) + 1
    # a plate along the wall it hangs from, for the roof to sit on
    add_long_box(parts, "Wall plate", 0.0, L, W - 100.0, W, under(W) - 100.0, under(W) - 5.0)
    mono_roof(v, L, W, under, parts)


def build_nissen(v, L, W, parts, report):
    R = W / 2.0
    st = max(20.0, v['roof_t'])
    Ri = R - st
    n = 18
    halves = (("Shell (front half)", math.pi, math.pi / 2), ("Shell (back half)", math.pi / 2, 0.0))
    if OPTS['curve_flat']:
        for i, (nm, a0, a1) in enumerate(halves):
            flat_sheet(parts, nm + " - print flat, bend to fit", 0.0, L, (R + Ri) / 2 * abs(a0 - a1), st,
                       v['roof_clad'], i)
        halves = ()
    for nm, a0, a1 in halves:
        angs = [a0 + (a1 - a0) * k / n for k in range(n + 1)]

        def band(r0, r1, angs=angs):
            return ([(R + r1 * math.cos(a), r1 * math.sin(a)) for a in angs] +
                    [(R + r0 * math.cos(a), r0 * math.sin(a)) for a in reversed(angs)])
        U, V, Wd = (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)
        rng = chunks(0.0, L)
        for name, (a, b) in zip(piece_names(nm, len(rng)), rng):
            sols = [plate(band(Ri, R), [], (0.0, 0.0, 0.0), U, V, Wd, a, b)]
            if v['roof_clad'] in ('corrugated', 'box'):
                sp, rw, ro = rib_size(v['roof_clad'])
                x = a + sp / 2
                while x + rw / 2 < b:
                    _add(sols, plate(band(R, R + ro, angs[::3]), [], (0.0, 0.0, 0.0), U, V, Wd, x - rw / 2,
                                     x + rw / 2))
                    x += sp
            parts.setdefault(name, []).extend([s for s in sols if s])
    # the ends: half circles inside the shell, a door in one and windows each side of it
    T = v['wall_t']
    frs = wall_frames(L, W)
    m = 24
    for side in ('left', 'right'):
        fr = frs[side]
        top = [(R + Ri * math.cos(math.pi - math.pi * k / m), Ri * math.sin(math.pi - math.pi * k / m))
               for k in range(m + 1)]
        top[0] = (R - Ri, 0.0)
        top[-1] = (R + Ri, 0.0)
        holes = []
        if side == 'left' and v['door'] != 'none':
            dw = min(v['door_w'], Ri * 0.8)
            dh = min(v['door_h'], Ri * 0.9)
            holes.append((v['door'] if v['door'] != 'shutter' else 'door', R - dw / 2, R + dw / 2, 0.0, dh))
        nwin = int(v['win_n'])
        if nwin > 0:
            ww, wh = min(v['win_w'], Ri * 0.3), min(v['win_h'], Ri * 0.3)
            v0 = min(900.0, Ri * 0.3)
            dw_ = holes[0][2] - holes[0][1] if holes else 0.0
            for sgn in ((-1, 1) if (holes or nwin >= 2) else (0,)):
                uc = R + sgn * (dw_ / 2 + 300.0 + ww / 2) if holes else R + sgn * Ri * 0.45
                if top_at(top, uc - ww / 2) > v0 + wh + 100 and top_at(top, uc + ww / 2) > v0 + wh + 100:
                    holes.append(('window', uc - ww / 2, uc + ww / 2, v0, v0 + wh))
        # the outline: the arc (with its ends down on the ground) is the top line
        outline = list(reversed(top))
        hl = [rect(a, b, c, d) for _k, a, b, c, d in holes]
        main = fr.plate(outline, hl, 0.0, T)
        nm = "End wall (left)" if side == 'left' else "End wall (right)"
        _add(parts.setdefault(nm, []), main)
        ribs = cladding(fr, R - Ri, R + Ri, 0.0, top, [(a, b, c, d) for _k, a, b, c, d in holes],
                        v['wall_clad'], T) if v['wall_clad'] != 'plain' else []
        parts[nm].extend(ribs)
        for kind, a, b, c, d in holes:
            opening_pieces(fr, kind, a, b, c, d, T, parts)
            report[kind] = report.get(kind, 0) + 1


def build_northlight(v, L, W, parts, report):
    """Saw-tooth roof: the teeth run across the building; each has a shallow slope one way and
    a steep glazed face the other (built facing north, away from the sun)."""
    E, T = v['eaves'], v['wall_t']
    nt = max(1, int(v['teeth']))
    tw = L / nt
    p = math.radians(max(10.0, min(45.0, v['pitch'])))
    gf = 0.22                                          # the glazed face's share of each tooth (plan)
    run = tw * (1 - gf)
    H = run * math.tan(p)
    rt = v['roof_t']

    def zt(x):
        """Underside height along the building."""
        k = min(nt - 1, max(0, int(x // tw)))
        s = x - k * tw
        return E + (H * s / run if s <= run else H * (1 - (s - run) / (tw - run)))
    # the walls: the long sides follow the teeth; the ends are flat to the eaves
    pts = []
    for k in range(nt):
        x0 = k * tw
        pts += [(x0, E), (x0 + run, E + H)]
    pts.append((L, E))
    holes_front = []
    if v['door'] != 'none':
        dw, dh = min(v['door_w'], tw * 0.8), min(v['door_h'], E - 400)
        holes_front.append((v['door'], tw * 0.5 - dw / 2, tw * 0.5 + dw / 2, 0.0, dh))
    if L > tw * 1.5:
        holes_front += side_windows(v, L, T, tw, L, E)
    frs = wall_frames(L, W)
    for side, holes in (('front', holes_front), ('back', side_windows(v, L, T, 0.0, L, E))):
        fr = frs[side]
        top = pts if side == 'front' else [(L - x, z) for x, z in reversed(pts)]
        pieces = wall(fr, 0.0, L, 0.0, top, [(a, b, c, d) for _k, a, b, c, d in holes], 0.0, T,
                      v['wall_clad'])
        add_wall(parts, "Front wall" if side == 'front' else "Back wall", pieces)
        for kind, a, b, c, d in holes:
            opening_pieces(fr, kind, a, b, c, d, T, parts)
            report[kind] = report.get(kind, 0) + 1
    spec = {'left': ([], 0.0, False), 'right': ([], 0.0, False)}
    v2 = dict(v, roof='mono')
    build_walls(v2, L, W, lambda y: E, spec, parts, report)
    # the teeth: a slope sheet and a glazed face for each
    for k in range(nt):
        x0 = k * tw
        Ls = math.hypot(run, H)
        d = (run / Ls, 0.0, H / Ls)
        O = (x0, 0.0, E)
        nrm_ = v_mul(v_cross(d, (0.0, 1.0, 0.0)), -1.0)
        rng = chunks(-50.0, W + 50.0)
        for name, (ya, yb) in zip(piece_names("Roof slope %d" % (k + 1), len(rng)), rng):
            sols = [plate(rect(0.0, Ls + rt, ya, yb), [], O, d, (0.0, 1.0, 0.0), nrm_, 0.0, rt)]
            if v['roof_clad'] in ('corrugated', 'box'):
                sp, rw, ro = rib_size(v['roof_clad'])
                yy = ya + sp / 2
                while yy + rw / 2 < yb:
                    _add(sols, plate(rect(0.0, Ls - 5.0, yy - rw / 2, yy + rw / 2), [], O, d, (0.0, 1.0, 0.0),
                                     nrm_, rt, rt + ro))
                    yy += sp
            parts.setdefault(name, []).extend([s for s in sols if s])
        # the glazed face: a frame with panes, sloping steeply down to the next tooth
        g0 = (x0 + run, 0.0, E + H)
        g1 = (x0 + tw, 0.0, E)
        Lg = v_len(v_sub(g1, g0))
        dg = v_norm(v_sub(g1, g0))
        ng = v_cross((0.0, 1.0, 0.0), dg)
        if ng[2] < 0:
            ng = v_mul(ng, -1.0)
        fb = 80.0
        rng = chunks(0.0, W)
        for name, (ya, yb) in zip(piece_names("Northlight glazing %d" % (k + 1), len(rng)), rng):
            npanes = max(1, int(round((yb - ya) / 1500.0)))
            panes = []
            for i in range(npanes):
                a = ya + (yb - ya) * i / npanes + (fb if i == 0 else fb / 2)
                b = ya + (yb - ya) * (i + 1) / npanes - (fb if i == npanes - 1 else fb / 2)
                panes.append(rect(fb, Lg - fb, a, b))
            if v.get('glaze', True):
                _add(parts.setdefault(name, []), plate(rect(0.0, Lg, ya, yb), panes, g0, dg, (0.0, 1.0, 0.0), ng,
                                                       0.0, 60.0))
                if OPTS['glass']:
                    _add(parts.setdefault(_own(parts, "Glass"), []),
                         plate(rect(fb * 0.5, Lg - fb * 0.5, ya + fb * 0.5, yb - fb * 0.5), [], g0, dg,
                               (0.0, 1.0, 0.0), ng, 60.0, 64.0))
            else:
                _add(parts.setdefault(name, []), plate(rect(0.0, Lg, ya, yb), [], g0, dg, (0.0, 1.0, 0.0), ng,
                                                       0.0, 60.0))
    # a valley gutter where each tooth meets the next
    for k in range(1, nt):
        x = k * tw
        add_long_box(parts, "Valley gutter %d" % k, x - 150.0, x + 150.0, -50.0, W + 50.0, E - 60.0, E, along='y')
    report['teeth'] = nt


def build_unit(v, L, W, parts, report):
    v = dict(v, roof='pitched')
    under = roof_under(v, W)
    T = v['wall_t']
    spec = {}
    lh = end_holes(v, W, under, 'left', v['door'], v['vents'], T)
    # a side door beside the big door
    if v['door'] in ('shutter', 'sliding'):
        sd_w, sd_h = 1000.0, 2100.0
        big = [h for h in lh if h[0] == v['door']]
        if big and big[0][1] - 1500 > T + 200:
            lh.append(('door', big[0][1] - 500 - sd_w, big[0][1] - 500, 0.0, sd_h))
    spec['left'] = (lh, 0.0, False)
    spec['right'] = (end_holes(v, W, under, 'right', None, v['vents'], T), 0.0, False)
    spec['front'] = (side_windows(v, L, T, 1500.0, L - 1500.0, v['eaves']), 0.0, False)
    spec['back'] = ([], 0.0, False)
    build_walls(v, L, W, under, spec, parts, report)
    pitched_roof(v, L, W, under, parts)


BUILDERS = {'dutch': build_dutch, 'cartshed': build_cartshed, 'leanto': build_leanto, 'nissen': build_nissen,
            'northlight': build_northlight, 'unit': build_unit}


def building_parts(v, L, W):
    """Every piece of the building, in its own mm: {piece name: [solids]}, and a report."""
    parts, report = {}, {}
    v = dict(DEFAULTS, **v)
    sp = float(v.get('rib_sp', 0.0) or 0.0)
    RIB_SP['corrugated'] = sp if sp > 0 else 150.0
    RIB_SP['box'] = sp if sp > 0 else 250.0
    OPTS['glass'] = bool(v.get('glass'))
    OPTS['curve_flat'] = bool(v.get('curve_flat', True))
    OPTS['split'] = float(v.get('split', 15000.0) or 0.0)
    OPTS['join_openings'] = bool(v.get('join_openings'))
    L = max(1000.0, L)
    W = max(1000.0, W)
    BUILDERS.get(v['make'], build_dutch)(v, L, W, parts, report)
    if v.get('floor'):
        _add(parts.setdefault("Floor", []), box(0.0, L, 0.0, W, -150.0, 0.0))
    parts = {k: [s for s in sols if s] for k, sols in parts.items()}
    parts = {k: s for k, s in parts.items() if s}
    report['L'], report['W'] = L, W
    return parts, report


# ---------------------------------------------------------------------------
# Where it goes in the model
# ---------------------------------------------------------------------------
def frame_for(polys, v):
    """(origin, x direction, y direction, length, width, where) in world metres. On a flat face:
    centred on it, along its longest edge. On a wall face (a lean-to): its back against the
    wall. Nothing: at the origin."""
    up = (0.0, 0.0, 1.0)
    L, W = v['length'], v['width']
    if v['make'] == 'nissen':
        W = W or 5000.0
    if not polys:
        L = L or MAKE_DEFAULTS.get(v['make'], {}).get('length') or 10000.0
        W = W or MAKE_DEFAULTS.get(v['make'], {}).get('width') or 5000.0
        return (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), L, W, "at the origin (nothing was selected)"
    pts = polys[0]
    n = _newell(pts)
    if abs(n[2]) > 0.7:
        best = max(range(len(pts)), key=lambda i: v_len(v_sub(pts[(i + 1) % len(pts)], pts[i])))
        e = v_sub(pts[(best + 1) % len(pts)], pts[best])
        along = v_norm((e[0], e[1], 0.0))
        acr = v_cross(up, along)
        if v.get('flip'):
            along, acr = v_mul(along, -1.0), v_mul(acr, -1.0)
        us = [v_dot(p, along) for p in pts]
        ws = [v_dot(p, acr) for p in pts]
        L = L or (max(us) - min(us)) / SCALE
        W = W or (max(ws) - min(ws)) / SCALE
        cu, cw = (min(us) + max(us)) / 2, (min(ws) + max(ws)) / 2
        z = max(p[2] for p in pts)
        c = v_add(v_mul(along, cu), v_mul(acr, cw))
        O = (c[0] - along[0] * L * SCALE / 2 - acr[0] * W * SCALE / 2,
             c[1] - along[1] * L * SCALE / 2 - acr[1] * W * SCALE / 2, z)
        return O, along, acr, L, W, "on the face you picked"
    # a wall face: a lean-to goes against it; anything else stands in front of it
    out = v_norm((n[0], n[1], 0.0))
    if v.get('flip'):
        out = v_mul(out, -1.0)
    acr = v_mul(out, -1.0)                                 # y runs toward the wall
    along = v_cross(acr, up)
    us = [v_dot(p, along) for p in pts]
    wall_w = (max(us) - min(us)) / SCALE
    L = L or wall_w
    W = W or MAKE_DEFAULTS.get(v['make'], {}).get('width') or 3000.0
    w_at = sum(v_dot(p, acr) for p in pts) / len(pts)
    uc = (min(us) + max(us)) / 2
    zb = min(p[2] for p in pts)
    c = v_add(v_mul(along, uc - L * SCALE / 2), v_mul(acr, w_at - W * SCALE))
    return (c[0], c[1], zb), along, acr, L, W, "against the wall you picked"


def place(parts, fr):
    O, X, Y = fr[0], fr[1], fr[2]
    S = SCALE

    def P(p):
        return (O[0] + (X[0] * p[0] + Y[0] * p[1]) * S, O[1] + (X[1] * p[0] + Y[1] * p[1]) * S, O[2] + p[2] * S)
    return {nm: [[([P(p) for p in o], [[P(p) for p in h] for h in hs]) for o, hs in so] for so in sols]
            for nm, sols in parts.items()}


# ---------------------------------------------------------------------------
# Settings files and presets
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
    safe = "".join(ch for ch in name if ch not in '\\/:*?"<>|').strip() or "My building"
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
    "@cb_make": "What to build. Picking one fills in sizes to suit it - change any you like.",
    "@cb_roof": "Pitched: two slopes meeting at a ridge. Curved: the Dutch barn's arched roof. Mono: one "
                "slope (the cart shed's falls to the back; a lean-to's falls away from the wall).",
    "@cb_roofclad": "What the roof sheets look like: corrugated or box-profile ribs, or plain (for 3D Roof "
                    "Tiles to cover, or slates).",
    "@cb_wallclad": "What the walls look like on the outside: corrugated or box-profile ribs running up, "
                    "timber boards running along, or plain (for 3D Brick & Block Studio to brick).",
    "@cb_posts": "Steel stanchions (H section, like a Dutch barn's) or square timber posts.",
    "@cb_front": "Lean-to: open on posts (a woodstore, a cart lodge) or walled in with a door and a window.",
    "@cb_door": "The big door: a sliding barn door on a rail, an ordinary door, or a roller shutter with its "
                "guides and coil box.",
    "@ck_vents": "Louvred vents up in the gables. You can see through them: slanted slats with gaps between.",
    "@ck_glaze": "Northlight: glass in the steep faces of the saw-tooth roof (untick for solid faces).",
    "@ck_back": "Dutch barn: cladding on the back, from the eaves down.",
    "@ck_ends": "Dutch barn: cladding on both ends. Lean-to: walls at both ends.",
    "@ck_curveflat": "A curved roof (Dutch barn, Nissen hut) can't lie flat on the print bed. Ticked, each "
                     "half is laid out flat in front of the building, the right size to bend round the end "
                     "walls: print it flat, warm it (hot water or a hair dryer) and bend it on. Untick to build "
                     "it curved, in place.",
    "@ck_floor": "A concrete floor slab under the building (150 mm).",
    "@ck_glass": "Untick and the windows have no glass - you can see through them (glaze them with clear "
                 "plastic after printing). Tick for a thin sheet of glass behind each frame.",
    "@ck_join": "Ticked, each door, sliding door, roller shutter, window and vent goes in the same piece as the wall "
                "it's in, so the wall prints in one go with them in place. Unticked, each is a piece of its own "
                "(print them separately and glue them in). Glass always stays a piece of its own.",
    "@ck_flip": "Turn it round: the front faces the other way (on a wall face: it goes the other side).",
}

FIELDS = [
    ("Size", 'length', "A   Length (0 = fill the face)", 0.0, 300000.0, 0, " mm",
     "How long the building is. 0 makes it as long as the face you picked (a lean-to: as long as the wall)."),
    ("Size", 'width', "B   Width (0 = fill the face)", 0.0, 100000.0, 0, " mm",
     "How deep the building is, front to back. 0 makes it fill the face you picked."),
    ("Size", 'eaves', "C   Height to the eaves", 1000.0, 40000.0, 0, " mm",
     "From the ground to where the roof starts (a lean-to: at the front)."),
    ("Size", 'bay', "D   Bay (post spacing)", 1000.0, 20000.0, 0, " mm",
     "How far apart the posts or stanchions are. The bays come out equal, as near this as fits."),
    ("Size", 'teeth', "Northlight: teeth", 1, 30, None, "", "How many saw-teeth the roof has."),
    ("Size", 'split', "Split pieces longer than (0 = never)", 0.0, 200000.0, 0, " mm",
     "Walls, roof sheets and beams longer than this are cut into parts that fit your print bed (walls are "
     "cut between the doors and windows). Real-world mm: 15000 is 197 mm at OO (1:76), 100 mm at N (1:148), "
     "349 mm at O (1:43) - set it to your bed's length times your scale."),
    ("Roof", 'pitch', "E   Roof pitch", 1.0, 70.0, 1, " °", "How steep the roof is (a northlight: the shallow slope)."),
    ("Roof", 'rise', "F   Curved roof: rise", 100.0, 20000.0, 0, " mm",
     "Dutch barn: how far the middle of the curved roof rises above the eaves."),
    ("Roof", 'overhang', "G   Overhang", 0.0, 3000.0, 0, " mm", "How far the roof sticks out past the walls."),
    ("Roof", 'roof_t', "H   Roof sheet thickness", 5.0, 300.0, 0, " mm", "How thick the roof sheets are."),
    ("Walls", 'wall_t', "J   Wall thickness", 10.0, 1000.0, 0, " mm",
     "How thick the walls are (a sheeted wall about 100, brick 225)."),
    ("Walls", 'clad_drop', "K   Dutch barn: cladding down from the eaves", 0.0, 30000.0, 0, " mm",
     "How far down from the eaves the Dutch barn's cladding comes. 0 = open."),
    ("Walls", 'rib_sp', "Rib spacing (0 = usual)", 0.0, 2000.0, 0, " mm",
     "How far apart the corrugations or ribs are. 0 = 150 mm corrugated (2 mm at OO - real ones are 76 mm, "
     "too fine to print) or 250 mm box profile."),
    ("Posts", 'post_w', "L   Post size", 50.0, 1500.0, 0, " mm", "How thick each post or stanchion is."),
    ("Posts", 'beam_d', "M   Beam depth", 50.0, 2000.0, 0, " mm", "How deep the beam along the tops of the posts is."),
    ("Doors & vents", 'door_w', "N   Door width", 300.0, 20000.0, 0, " mm", "How wide the big door is."),
    ("Doors & vents", 'door_h', "P   Door height", 500.0, 20000.0, 0, " mm", "How tall the big door is."),
    ("Doors & vents", 'win_n', "Windows", 0, 30, None, "", "How many windows along the side (0 = none)."),
    ("Doors & vents", 'win_w', "Q   Window width", 200.0, 10000.0, 0, " mm", "How wide each window is."),
    ("Doors & vents", 'win_h', "R   Window height", 200.0, 10000.0, 0, " mm", "How tall each window is."),
    ("Doors & vents", 'vent_w', "S   Vent width", 200.0, 5000.0, 0, " mm", "How wide each louvred vent is."),
    ("Doors & vents", 'vent_h', "T   Vent height", 200.0, 5000.0, 0, " mm", "How tall each louvred vent is."),
]

PART_COLOURS = [((70, 70, 72), ("Roof", "Shell", "Ridge", "Valley")), ((120, 150, 190), ("Glass",)),
                ((90, 60, 40), ("Door", "Sliding")), ((60, 90, 70), ("Roller", "Shutter")),
                ((210, 210, 200), ("Window", "Northlight glazing", "Louvred")),
                ((60, 100, 140), ("Stanchion", "Post", "Beam", "Ties", "Eaves", "Front beam", "Wall plate", "rail")),
                ((170, 120, 90), ("wall", "cladding", "Floor"))]


def part_colour(nm):
    for c, keys in PART_COLOURS:
        if any(k.lower() in nm.lower() for k in keys):
            return c
    return (170, 160, 150)


class FarmPreview(QWidget):
    """A 3D view of the building as it will be built. Drag to turn it round."""

    def __init__(self):
        super().__init__()
        self.v = dict(DEFAULTS)
        self.az, self.el = -55.0, 22.0
        self._drag = None
        self._faces = []
        self.setMinimumSize(380, 300)

    def set_values(self, v):
        self.v = dict(v)
        try:
            pv = dict(v, roof_clad='plain', wall_clad='plain')     # ribs left out of the preview, for speed
            L = v['length'] or MAKE_DEFAULTS.get(v['make'], {}).get('length') or 10000.0
            W = v['width'] or MAKE_DEFAULTS.get(v['make'], {}).get('width') or 5000.0
            parts, self.rep = building_parts(pv, L, W)
            self._faces = [(part_colour(nm), o, hs) for nm, sols in parts.items() for so in sols for o, hs in so]
            self._err = None
        except Exception as e:
            self._faces, self._err = [], str(e)
        self.update()

    def mousePressEvent(self, e):
        self._drag = (e.position().x(), e.position().y(), self.az, self.el)

    def mouseMoveEvent(self, e):
        if self._drag:
            x0, y0, a0, e0 = self._drag
            self.az = a0 - (e.position().x() - x0) * 0.5
            self.el = max(-5.0, min(85.0, e0 + (e.position().y() - y0) * 0.4))
            self.update()

    def mouseReleaseEvent(self, e):
        self._drag = None

    def paintEvent(self, _e):
        from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath, QPolygonF
        from PySide6.QtCore import QPointF
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(236, 236, 232))
        if not self._faces:
            p.drawText(10, 20, "(%s)" % (getattr(self, '_err', None) or "nothing to show"))
            return
        a, e = math.radians(self.az), math.radians(self.el)
        fwd = (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))
        right = v_norm(v_cross((0.0, 0.0, 1.0), fwd))
        up = v_cross(fwd, right)
        pts = [q for _c, o, _h in self._faces for q in o]
        lo = [min(q[i] for q in pts) for i in range(3)]
        hi = [max(q[i] for q in pts) for i in range(3)]
        cen = [(lo[i] + hi[i]) / 2 for i in range(3)]
        rad = max(1.0, v_len(v_sub(hi, lo)) / 2)
        s = min(self.width(), self.height() - 18) / (2.1 * rad)
        cx, cy = self.width() / 2, (self.height() - 18) / 2
        light = v_norm((0.4, -0.5, 0.8))
        todo = []
        for col, o, hs in self._faces:
            n = _newell(o)
            if v_dot(n, fwd) <= 0:
                continue
            d = sum(v_dot(v_sub(q, cen), fwd) for q in o) / len(o)
            todo.append((d, col, n, o, hs))
        todo.sort(key=lambda t: t[0])

        def S(q):
            r = v_sub(q, cen)
            return QPointF(cx + v_dot(r, right) * s, cy - v_dot(r, up) * s)
        p.setPen(QPen(QColor(40, 30, 30, 90), 0.5))
        for _d, col, n, o, hs in todo:
            k = 0.5 + 0.5 * max(0.0, v_dot(n, light))
            p.setBrush(QColor(int(col[0] * k), int(col[1] * k), int(col[2] * k)))
            if hs:
                path = QPainterPath()
                path.addPolygon(QPolygonF([S(q) for q in o]))
                path.closeSubpath()
                for h in hs:
                    path.addPolygon(QPolygonF([S(q) for q in h]))
                    path.closeSubpath()
                p.drawPath(path)
            else:
                p.drawPolygon(QPolygonF([S(q) for q in o]))
        p.setPen(QColor(60, 60, 60))
        rep = getattr(self, 'rep', {})
        p.drawText(8, self.height() - 6, "%.0f x %.0f mm  -  drag to turn it round  (ribs not shown here)" %
                   (rep.get('L', 0), rep.get('W', 0)))


class FarmKey(QWidget):
    """What each lettered size is."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(380, 300)

    def paintEvent(self, _e):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPolygonF
        from PySide6.QtCore import QPointF, QRectF
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 250, 247))
        W, H = self.width(), self.height()
        # left: the end (gable) view; right: the side view with posts
        gx0, gx1, gy0 = W * 0.06, W * 0.40, H * 0.62
        eav = H * 0.36
        ridge = H * 0.16
        p.setPen(QPen(QColor(40, 20, 20), 1))
        p.setBrush(QColor(190, 140, 110))
        p.drawPolygon(QPolygonF([QPointF(gx0, gy0), QPointF(gx1, gy0), QPointF(gx1, eav),
                                 QPointF((gx0 + gx1) / 2, ridge), QPointF(gx0, eav)]))
        p.setBrush(QColor(80, 80, 85))
        oh = 10
        p.drawPolygon(QPolygonF([QPointF(gx0 - oh, eav + 6), QPointF((gx0 + gx1) / 2, ridge - 6),
                                 QPointF(gx1 + oh, eav + 6), QPointF(gx1 + oh, eav + 1),
                                 QPointF((gx0 + gx1) / 2, ridge - 11), QPointF(gx0 - oh, eav + 1)]))
        # a vent and a door in the gable
        p.setBrush(QColor(225, 225, 215))
        vx = (gx0 + gx1) / 2
        p.drawRect(QRectF(vx - 12, ridge + 30, 24, 16))
        for k in range(3):
            p.drawLine(QPointF(vx - 10, ridge + 34 + k * 4), QPointF(vx + 10, ridge + 34 + k * 4))
        p.setBrush(QColor(70, 100, 80))
        p.drawRect(QRectF(vx - 26, gy0 - 60, 52, 60))
        sx0, sx1 = W * 0.50, W * 0.96
        p.setBrush(QColor(80, 80, 85))
        p.drawRect(QRectF(sx0 - oh, eav - 30, sx1 - sx0 + 2 * oh, 30))
        p.setBrush(QColor(60, 100, 140))
        n = 4
        for i in range(n + 1):
            x = sx0 + (sx1 - sx0) * i / n
            p.drawRect(QRectF(x - 3, eav, 6, gy0 - eav))
        p.drawRect(QRectF(sx0, eav, sx1 - sx0, 7))
        p.setBrush(QColor(210, 210, 200))
        p.drawRect(QRectF(sx0 + 18, gy0 - 72, 28, 22))
        p.setPen(QPen(QColor(30, 60, 160), 1))
        f = QFont()
        f.setPointSize(9)
        f.setBold(True)
        p.setFont(f)

        def dim(a, b, txt, at):
            p.drawLine(a, b)
            p.drawText(at, txt)
        dim(QPointF(sx0, gy0 + 16), QPointF(sx1, gy0 + 16), "A", QPointF((sx0 + sx1) / 2 - 4, gy0 + 30))
        dim(QPointF(gx0, gy0 + 16), QPointF(gx1, gy0 + 16), "B", QPointF((gx0 + gx1) / 2 - 4, gy0 + 30))
        dim(QPointF(gx0 - 16, gy0), QPointF(gx0 - 16, eav), "C", QPointF(gx0 - 28, (gy0 + eav) / 2))
        x1 = sx0 + (sx1 - sx0) / n
        dim(QPointF(sx0, eav - 40), QPointF(x1, eav - 40), "D", QPointF((sx0 + x1) / 2 - 4, eav - 44))
        p.drawText(QPointF(gx0 + 26, eav - 4), "E")
        dim(QPointF(gx1 + 14, eav), QPointF(gx1 + 14, ridge), "F", QPointF(gx1 + 18, (eav + ridge) / 2))
        p.drawText(QPointF(gx0 - oh - 4, eav + 20), "G")
        p.drawText(QPointF((gx0 + gx1) / 2 + 30, ridge + 20), "H")
        p.drawText(QPointF(gx1 - 14, gy0 - 10), "J")
        p.drawText(QPointF(sx0 + 8, (eav + gy0) / 2), "L")
        p.drawText(QPointF((sx0 + x1) / 2 - 4, eav + 20), "M")
        p.drawText(QPointF(vx - 4, gy0 - 64), "N, P")
        p.drawText(QPointF(sx0 + 20, gy0 - 76), "Q, R")
        p.drawText(QPointF(vx + 16, ridge + 42), "S, T")
        f.setBold(False)
        p.setFont(f)
        p.setPen(QColor(50, 50, 50))
        notes = ["E  roof pitch,  F  curved roof's rise,  G  overhang,  H  roof thickness",
                 "J  wall thickness,  K  Dutch barn cladding down from the eaves",
                 "L  post size,  M  beam depth,  N, P  big door,  Q, R  windows,  S, T  vents"]
        for i, t in enumerate(notes):
            p.drawText(QPointF(12, H * 0.78 + i * 15), t)


class FarmDialog(QDialog):
    def __init__(self, viewport, tool, cur):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        lay = QVBoxLayout(self)
        self.info_box = QLabel("Select a flat face (the ground) and Build: the building stands on it, along its "
                               "longest edge - 0 for the length or width fills the face. For a lean-to, select "
                               "the wall it leans on. Every wall, roof sheet, door and vent is a piece of its own, "
                               "so each prints lying flat. Sizes are real-world mm: Scale Studio takes it down to "
                               "your model scale. The letters by the sizes are on the Key page.")
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)
        self.lbl_report = QLabel()
        self.lbl_report.setWordWrap(True)
        lay.addWidget(self.lbl_report)
        top = QFormLayout()
        self.cb_make = QComboBox()
        for k, t in MAKES:
            self.cb_make.addItem(t, k)
        _narrow(self.cb_make, 16)
        top.addRow("Make", self.cb_make)
        lay.addLayout(top)

        self.preview = FarmPreview()
        self.preview.setToolTip("A 3D view of what will be built. Drag it to turn it round.")
        self.views = QTabWidget()
        self.views.addTab(self.preview, "3D view")
        self.views.addTab(FarmKey(), "Key (A, B, C...)")
        row = QHBoxLayout()
        lay.addLayout(row)
        row.addWidget(self.views, 1)
        self.tabs = QTabWidget()
        pages = {}
        for title in ("Size", "Roof", "Walls", "Posts", "Doors & vents"):
            pg = QWidget()
            pages[title] = _form(pg)
            self.tabs.addTab(pg, title)
        for tw_ in (self.views, self.tabs):
            tw_.setUsesScrollButtons(False)
            tw_.setElideMode(Qt.TextElideMode.ElideNone)
            tw_.tabBar().setExpanding(False)
        row.addWidget(self.tabs, 1)

        def combo(items, n=12):
            cb = QComboBox()
            for k, t in items:
                cb.addItem(t, k)
            _narrow(cb, n)
            return cb
        self.cb_roof = combo(ROOFS)
        self.cb_roofclad = combo(CLADS)
        self.cb_wallclad = combo(CLADS)
        self.cb_posts = combo(POSTS)
        self.cb_front = combo(FRONTS)
        self.cb_door = combo(DOORS)
        pages["Roof"].addRow("Roof", self.cb_roof)
        pages["Roof"].addRow("Roof sheets", self.cb_roofclad)
        pages["Walls"].addRow("Walls", self.cb_wallclad)
        pages["Walls"].addRow("Lean-to front", self.cb_front)
        pages["Posts"].addRow("Posts", self.cb_posts)
        pages["Doors & vents"].addRow("Big door", self.cb_door)
        self.w = {}
        for tab, key, label, lo, hi, dec, suf, tip in FIELDS:
            if dec is None:
                sp = QSpinBox()
                sp.setRange(int(lo), int(hi))
            else:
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
        self.ck_vents = QCheckBox("Louvred vents in the gables (see-through)")
        self.ck_glass = QCheckBox("Glass in the windows (untick: see-through)")
        self.ck_glaze = QCheckBox("Northlight: glaze the steep faces")
        self.ck_curveflat = QCheckBox("Curved roofs printed flat (warm and bend to fit)")
        self.ck_back = QCheckBox("Dutch barn: clad the back")
        self.ck_ends = QCheckBox("Clad / wall the ends")
        self.ck_floor = QCheckBox("Concrete floor slab")
        self.ck_flip = QCheckBox("Turn it round")
        self.ck_join = QCheckBox("Doors and windows print with their wall (one piece)")
        pages["Doors & vents"].addRow(self.ck_vents)
        pages["Doors & vents"].addRow(self.ck_glass)
        pages["Doors & vents"].addRow(self.ck_join)
        pages["Roof"].addRow(self.ck_glaze)
        pages["Roof"].addRow(self.ck_curveflat)
        pages["Walls"].addRow(self.ck_back)
        pages["Walls"].addRow(self.ck_ends)
        pages["Size"].addRow(self.ck_floor)
        pages["Size"].addRow(self.ck_flip)

        prow = QHBoxLayout()
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        _narrow(self.cb_preset, 14)
        self.cb_preset.setToolTip("Ready-made buildings. Pick one and the window is filled in; your own presets "
                                  "are in the list too.")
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
        b_go = QPushButton("Build on selected face")
        b_go.setDefault(True)
        b_go.setToolTip("Builds it on the selected face (or at the origin if nothing is selected): one group, "
                        "each wall, roof sheet, door, window and vent a piece of its own.")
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
        for cb in (self.cb_roof, self.cb_roofclad, self.cb_wallclad, self.cb_posts, self.cb_front, self.cb_door):
            cb.currentIndexChanged.connect(self.changed)
        for ck in (self.ck_vents, self.ck_glaze, self.ck_back, self.ck_ends, self.ck_floor, self.ck_flip,
                   self.ck_glass, self.ck_curveflat, self.ck_join):
            ck.toggled.connect(self.changed)
        try:
            self.cb_make.activated.connect(self.make_picked)
            self.cb_preset.activated.connect(self.preset_picked)
        except Exception:
            self.cb_make.currentIndexChanged.connect(self.make_picked)
            self.cb_preset.currentIndexChanged.connect(self.preset_picked)
        self.changed()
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

    def toggle_info(self, on):
        self.info_box.setVisible(bool(on))
        try:
            self.adjustSize()
        except Exception:
            pass

    def make_picked(self, *_):
        """A new kind of building: fill in sizes to suit it."""
        mk = self.cb_make.currentData()
        vals = dict(self.values())
        vals.update(MAKE_DEFAULTS.get(mk, {}))
        vals['make'] = mk
        self.set_values(vals)
        self.changed()

    def changed(self, *_):
        mk = self.cb_make.currentData()
        roof = self.cb_roof.currentData()
        leanto_wall = mk == 'leanto' and self.cb_front.currentData() == 'wall'
        on = {
            'cb_roof': mk in ('dutch', 'cartshed'),
            'rise': mk == 'dutch' and roof == 'curved',
            'pitch': not (mk == 'dutch' and roof == 'curved') and mk != 'nissen',
            'teeth': mk == 'northlight', 'ck_glaze': mk == 'northlight',
            'clad_drop': mk == 'dutch', 'ck_back': mk == 'dutch', 'ck_ends': mk in ('dutch', 'leanto'),
            'cb_front': mk == 'leanto',
            'eaves': mk != 'nissen',
            'bay': mk in ('dutch', 'cartshed') or (mk == 'leanto' and not leanto_wall),
            'cb_door': mk in ('nissen', 'northlight', 'unit') or leanto_wall,
            'win_n': mk in ('nissen', 'northlight', 'unit') or leanto_wall,
            'ck_vents': mk in ('cartshed', 'unit'),
            'ck_curveflat': mk == 'nissen' or (mk == 'dutch' and roof == 'curved'),
            'overhang': mk not in ('nissen', 'northlight'),
        }
        posts = mk in ('dutch', 'cartshed') or (mk == 'leanto' and not leanto_wall)
        self.tabs.setTabEnabled(3, posts)
        for k, en in on.items():
            wdg = getattr(self, k, None) if k.startswith(('cb_', 'ck_')) else self.w.get(k)
            if wdg is not None:
                wdg.setEnabled(bool(en))
        door = on['cb_door'] and self.cb_door.currentData() != 'none'
        for k in ('door_w', 'door_h'):
            self.w[k].setEnabled(door)
        win = on['win_n'] and self.w['win_n'].value() > 0
        for k in ('win_w', 'win_h'):
            self.w[k].setEnabled(win)
        vent = on['ck_vents'] and self.ck_vents.isChecked()
        for k in ('vent_w', 'vent_h'):
            self.w[k].setEnabled(vent)
        self.redraw()

    def redraw(self, *_):
        try:
            self.preview.set_values(self.values())
        except Exception:
            pass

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
            try:
                from PySide6.QtCore import QTimer
                self.btn_preset_save.setText("Saved")
                QTimer.singleShot(1500, lambda: self.btn_preset_save.setText("Save"))
            except Exception:
                pass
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
        self.changed()

    def save_as(self, *_):
        try:
            from PySide6.QtWidgets import QInputDialog
            name, ok = QInputDialog.getText(self, PLUGIN_NAME, "Name for this preset:")
        except Exception:
            return
        if not ok or not str(name).strip():
            return
        safe = save_preset(str(name), self.values())
        self.fill_presets()
        for i in range(self.cb_preset.count()):
            if self.cb_preset.itemData(i) == safe:
                self.cb_preset.setCurrentIndex(i)

    def set_values(self, cur):
        for cb, key in ((self.cb_make, 'make'), (self.cb_roof, 'roof'), (self.cb_roofclad, 'roof_clad'),
                        (self.cb_wallclad, 'wall_clad'), (self.cb_posts, 'post_style'),
                        (self.cb_front, 'front'), (self.cb_door, 'door')):
            cb.blockSignals(True)
            for i in range(cb.count()):
                if cb.itemData(i) == cur.get(key):
                    cb.setCurrentIndex(i)
            cb.blockSignals(False)
        for ck, key in ((self.ck_vents, 'vents'), (self.ck_glaze, 'glaze'), (self.ck_back, 'back_wall'),
                        (self.ck_ends, 'end_walls'), (self.ck_floor, 'floor'), (self.ck_flip, 'flip'),
                        (self.ck_glass, 'glass'), (self.ck_curveflat, 'curve_flat'), (self.ck_join, 'join_openings')):
            ck.blockSignals(True)
            ck.setChecked(bool(cur.get(key, DEFAULTS.get(key))))
            ck.blockSignals(False)
        for k, sp in self.w.items():
            if k in cur:
                sp.blockSignals(True)
                sp.setValue(int(cur[k]) if isinstance(sp, QSpinBox) else float(cur[k]))
                sp.blockSignals(False)

    def values(self):
        v = dict(DEFAULTS)
        v.update({k: (int(sp.value()) if isinstance(sp, QSpinBox) else float(sp.value()))
                  for k, sp in self.w.items()})
        v.update(make=self.cb_make.currentData(), roof=self.cb_roof.currentData(),
                 roof_clad=self.cb_roofclad.currentData(), wall_clad=self.cb_wallclad.currentData(),
                 post_style=self.cb_posts.currentData(), front=self.cb_front.currentData(),
                 door=self.cb_door.currentData(), vents=self.ck_vents.isChecked(),
                 glaze=self.ck_glaze.isChecked(), back_wall=self.ck_back.isChecked(),
                 end_walls=self.ck_ends.isChecked(), floor=self.ck_floor.isChecked(),
                 flip=self.ck_flip.isChecked(), glass=self.ck_glass.isChecked(),
                 curve_flat=self.ck_curveflat.isChecked(), join_openings=self.ck_join.isChecked())
        return v


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))


class FarmIndustrialTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+G"
    description = ("Farm buildings, outbuildings and small factory units: Dutch barns, cart sheds, lean-tos, "
                   "Nissen huts, northlight factories and portal-frame units, with see-through louvred vents.")
    _dialog = None

    def on_activate(self, viewport):
        dlg = FarmIndustrialTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        dlg = FarmDialog(viewport, self, dict(DEFAULTS, **last_used()))
        FarmIndustrialTool._dialog = dlg

        def closed(*_):
            try:
                remember_last(dlg.values())
            except Exception:
                pass
            FarmIndustrialTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    def build(self, dlg):
        v = dlg.values()
        remember_last(v)
        scene = getattr(dlg.viewport, 'scene', None)
        polys = selected_faces(scene) if scene is not None else []
        fr = frame_for(polys, v)
        try:
            parts, rep = building_parts(v, fr[3], fr[4])
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't make it: %s" % e)
            return
        what = dict(MAKES).get(v['make'], "building").split(" (")[0]
        parts = place(parts, fr)
        nf = self.add_to_scene(dlg.viewport, "Farm - %s" % what, parts)
        if nf is None:
            return
        bits = []
        if rep.get('bays'):
            bits.append("%d bays" % rep['bays'])
        if rep.get('teeth'):
            bits.append("%d teeth" % rep['teeth'])
        for k, nm in (('window', "window"), ('door', "door"), ('sliding', "sliding door"),
                      ('shutter', "roller shutter"), ('vent', "louvred vent")):
            if rep.get(k):
                bits.append("%d %s%s" % (rep[k], nm, "" if rep[k] == 1 else "s"))
        msg = "Built a %s, %.0f x %.0f mm, %s" % (what.lower(), rep['L'], rep['W'], fr[5])
        if bits:
            msg += ": " + ", ".join(bits)
        dlg.lbl_report.setStyleSheet("color: #2e7d32;")
        dlg.lbl_report.setText(msg + ". %d pieces, %d faces." % (len(parts), nf))

    def add_to_scene(self, viewport, name, parts):
        stats = {'faces': 0, 'errors': 0, 'err': None}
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
            kids = [make_group(Group, mesh_of(sol), nm) for nm, sol in parts.items() if sol]
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be made (%s)." % stats['err'])
            top = None
            try:
                top = Group(name=name)
                if hasattr(top, 'adopt'):
                    top.adopt(kids)
                else:
                    top.children = kids
                top.component = False
            except Exception:
                top = None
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


def run(viewport=None):
    FarmIndustrialTool().on_activate(viewport)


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
