# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Wagon Loads for IngeTrazo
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
3D Wagon Loads - loads for wagons, lorries and yards, with a sheet (tarpaulin) draped over them.

THE SHEET NEEDS BLENDER: draping the sheet is done in Blender (free, from blender.org), which
must be installed on your computer. The loads themselves are built right here in IngeTrazo and
don't need Blender.

  * Loads: wooden barrels (casks), oil drums, milk churns, crates, sacks, sawn timber with its
    bearers, logs, pipes, and heaped loads (coal, ballast, sand, gravel). Standing up or lying
    down, in layers, tidy or a little untidy, filling the wagon floor you pick.
  * The sheet: drop a sheet over the load (or over anything you select) and Blender lets it fall
    and fold like real cloth, then pulls it in tight (shrinkwrap) as much as you like, with ropes
    over it. Every setting is here in IngeTrazo; fine tuning is in Blender's Wagon Sheet panel.
  * Printing the sheet: resin (a thin cover), FDM with supports built in under it, or solid - the
    sheet and the load in one piece. Thickness in printed mm, at Scale Studio's scale.

Select the wagon's floor (a flat face) and Build: the load fills it, lined up with its long side.
Nothing selected: it goes at the origin, the size set on the Size page.
Sizes are real-world mm: Scale Studio takes it down to your model scale. Ctrl+Alt+Shift+W.

Version 1.0: first version.
"""

import math
import os
import json
import time
import random
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QComboBox, QCheckBox,
                               QDoubleSpinBox, QSpinBox, QPushButton, QLabel, QMessageBox, QWidget,
                               QInputDialog, QTabWidget, QLineEdit, QFileDialog)

PLUGIN_NAME = "3D Wagon Loads"
VERSION = "1.7"   # 1.7: Blender opens without its black text box; 1.6: the sheet sizes itself to whatever it goes over (how far it hangs down, how high it drops from and the fold detail worked out from its size) - untick Size the sheet to fit on the Sheet page to set J, K and M yourself; 1.5: the ropes stay on the outside of the sheet - over the top and down the sides to its edge - and never cross underneath the load; 1.4: your own scale for typing model mm (Model mm at my own scale, then type it); the sheet settles about three times quicker in Blender - it stops as soon as the sheet has settled, works on a coarser sheet (made smooth again after) with fewer steps per frame (Steps per frame on the Sheet page, if it ever goes through the load); 1.3: type the sizes in real (full size) mm or in model mm at a scale you pick (Sizes in, at the top) - the model is still built full size; 1.2: mixed loads (the wagon split into sections, each from a preset), sacks standing on end (coal sacks) in hessian, coal-black or white, planked crates with a frame and brace, and the sheet can go over the wagon's sides (its outside size and height) and hang down outside them; 1.1: flat underneath for FDM printing (every barrel, drum, log, pipe... gets a flat to stand on); the sheet's ends can be pulled in tight on their own, the corners no longer stick out along the floor, smoother folds (smoothed more, never into the load, and an Extra smooth option); the preview no longer hides the back of the load behind the floor; 1.0: first version - barrels, drums, churns, crates, sacks, timber, logs, pipes and heaped loads, and a sheet draped over them in Blender

SCALE = 0.001            # sizes are in mm; IngeTrazo stores geometry in metres
UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_wagon_loads.json")
PRESETS_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Wagon Loads")
WORK_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Wagon Sheets")
SCALE_STUDIO_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_scale_converter.json")
NEEDS_BLENDER = ("The sheet needs Blender (free, from blender.org) installed on your computer. "
                 "The loads themselves don't need it.")


def _ed3d_organise(scene, group):
    """Hands a new group to 3D Layers & Colours, if it's there, to put on its layer. Never stops a
    build: if anything goes wrong the group is simply left as it is."""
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
KINDS = [("barrels", "Barrels (wooden casks)"), ("drums", "Oil drums (steel)"), ("churns", "Milk churns"),
         ("crates", "Crates"), ("sacks", "Sacks"), ("planks", "Sawn timber (planks)"),
         ("logs", "Logs (round timber)"), ("pipes", "Pipes"), ("heap", "Heaped load (coal, ballast, sand...)"),
         ("mixed", "Mixed load (sections of different loads)")]
KIND_NAME = {"barrels": "barrels", "drums": "oil drums", "churns": "milk churns", "crates": "crates",
             "sacks": "sacks", "planks": "sawn timber", "logs": "logs", "pipes": "pipes", "heap": "heaped load",
             "mixed": "mixed load"}
CRATE_STYLES = [("braced", "Planked, with a frame and brace"), ("planked", "Planked"), ("plain", "Plain box")]
SACK_COLS = [("hessian", "Hessian (brown)"), ("coal", "Coal sacks (black)"), ("white", "Flour or sugar (white)")]
MIX_ROWS = 4
STANDS = [("up", "Standing up"), ("along", "Lying down, lengthways"), ("across", "Lying down, across")]
HEAPS = [("coal", "Coal (big lumps)"), ("ballast", "Ballast (stone)"), ("gravel", "Gravel"), ("sand", "Sand (smooth)")]
DRUM_COLS = [("mixed", "Mixed colours"), ("blue", "Blue"), ("red", "Red"), ("black", "Black"), ("green", "Green"),
             ("yellow", "Yellow"), ("grey", "Grey")]
STIFFS = [("soft", "Soft (thin cloth - lots of small folds)"), ("medium", "Tarpaulin (canvas)"),
          ("stiff", "Stiff (heavy sheet - big folds)")]
SHEET_COLS = [("black", "Black (railway sheet)"), ("grey", "Dark grey"), ("green", "Green"), ("blue", "Blue"),
              ("brown", "Brown canvas")]
PRINTERS = [("resin", "Resin"), ("fdm", "FDM (filament)")]
UNDERS = [("cover", "Sheet only - a cover that lifts off the load"),
          ("supports", "Sheet only, with supports built in under it (FDM)"),
          ("solid", "Solid - the sheet and the load in one piece")]

DEFAULTS = {
    'kind': 'barrels', 'length': 5000.0, 'width': 2200.0, 'gap': 50.0, 'use_face': True, 'turn': 0.0,
    'plate': False, 'plate_t': 20.0, 'one_piece': True, 'colour': True, 'flat': False, 'flat_h': 30.0,
    'crate_style': 'braced', 'sack_col': 'hessian', 'units': 'real', 'units_custom': 80.0,
    'mix1': "Barrels, standing", 'mix1_pc': 50, 'mix2': "Crates, 2 high", 'mix2_pc': 50, 'mix3': "", 'mix3_pc': 0,
    'mix4': "", 'mix4_pc': 0, 'mix_gap': 100.0,
    'wagon': False, 'wag_out_l': 5600.0, 'wag_out_w': 2450.0, 'wag_h': 700.0, 'wag_below': 300.0,
    'dia': 620.0, 'item_h': 870.0, 'bilge': 12, 'hoop': 10.0, 'wall': 20.0, 'dia_min': 300.0,
    'item_l': 1000.0, 'item_w': 700.0, 'item_d': 600.0, 'plank_w': 225.0, 'plank_t': 75.0, 'bearer': 75.0,
    'sides': 16, 'drum_col': 'mixed',
    'stand': 'up', 'layers': 1, 'item_gap': 20.0, 'stagger': False, 'jiggle': 10.0, 'leave_out': 0, 'seed': 1,
    'heap_kind': 'coal', 'heap_side': 900.0, 'heap_peak': 500.0, 'lump': 200.0, 'heap_detail': 60.0,
    'auto_size': True, 'overhang': 700.0, 'drop': 300.0, 'tight': 30, 'tight_ends': 80, 'subdiv': True, 'stiff': 'medium', 'fold': 90.0, 'quality': 5,
    'frames': 80, 'smooth': 6,
    'self_coll': False, 'floor': True, 'trim': 0.0, 'ropes': 4, 'rope_d': 0.5, 'sheet_col': 'black',
    'printer': 'resin', 'thick': 0.4, 'under': 'cover', 'sup_gap': 4.0, 'sup_d': 0.8, 'max_faces': 150,
}

# the usual sizes for each load: filled in when you pick the load
KIND_DEFAULTS = {
    'barrels': dict(dia=620.0, item_h=870.0, bilge=12, hoop=10.0, stand='up', layers=1, item_gap=20.0),
    'drums': dict(dia=585.0, item_h=880.0, hoop=12.0, stand='up', layers=1, item_gap=10.0),
    'churns': dict(dia=330.0, item_h=700.0, stand='up', layers=1, item_gap=30.0),
    'crates': dict(item_l=1000.0, item_w=700.0, item_d=600.0, layers=2, item_gap=30.0),
    'sacks': dict(item_l=900.0, item_w=500.0, item_d=250.0, layers=3, item_gap=0.0, stand='along'),
    'planks': dict(plank_w=225.0, plank_t=75.0, bearer=75.0, layers=6, item_gap=10.0),
    'logs': dict(dia=500.0, dia_min=300.0, layers=3, item_gap=0.0),
    'pipes': dict(dia=300.0, wall=20.0, layers=3, item_gap=0.0),
    'heap': dict(),
    'mixed': dict(),
}

# what the sheet in Blender is set up with - the plugin sends these
SHEET_KEYS = ('quality', 'wagon', 'wag_out_l', 'wag_out_w', 'wag_h', 'wag_below', 'overhang', 'drop', 'tight', 'tight_ends', 'subdiv', 'stiff', 'fold', 'frames', 'smooth', 'self_coll', 'floor', 'trim',
              'ropes', 'rope_d', 'sheet_col', 'printer', 'thick', 'under', 'sup_gap', 'sup_d', 'max_faces')

PRESETS = [
    ("Barrels, standing", dict(kind='barrels', stand='up', layers=1)),
    ("Barrels, lying across in 2 layers", dict(kind='barrels', stand='across', layers=2)),
    ("Oil drums, standing (mixed colours)", dict(kind='drums', stand='up', layers=1, drum_col='mixed')),
    ("Oil drums, lying lengthways", dict(kind='drums', stand='along', layers=2, drum_col='blue')),
    ("Milk churns", dict(kind='churns', stand='up', layers=1, stagger=True)),
    ("Crates, 2 high", dict(kind='crates', layers=2)),
    ("Sacks, 3 layers", dict(kind='sacks', layers=3, stand='along')),
    ("Coal sacks, on end", dict(kind='sacks', stand='up', layers=1, sack_col='coal', item_l=850.0, item_w=520.0,
                                item_d=330.0, item_gap=10.0, jiggle=15.0)),
    ("Sawn timber", dict(kind='planks', layers=6)),
    ("Logs", dict(kind='logs', layers=3, dia=500.0, dia_min=300.0)),
    ("Pipes", dict(kind='pipes', layers=3, dia=300.0)),
    ("Coal, heaped", dict(kind='heap', heap_kind='coal', heap_side=900.0, heap_peak=500.0, lump=200.0)),
    ("Ballast", dict(kind='heap', heap_kind='ballast', heap_side=800.0, heap_peak=350.0, lump=90.0)),
    ("Sand", dict(kind='heap', heap_kind='sand', heap_side=700.0, heap_peak=450.0, lump=400.0)),
    ("Mixed: barrels and crates", dict(kind='mixed', mix1="Barrels, standing", mix1_pc=50, mix2="Crates, 2 high",
                                       mix2_pc=50, mix3="", mix3_pc=0, mix4="", mix4_pc=0)),
    ("Mixed: coal sacks and drums", dict(kind='mixed', mix1="Coal sacks, on end", mix1_pc=60,
                                         mix2="Oil drums, standing (mixed colours)", mix2_pc=40, mix3="", mix3_pc=0,
                                         mix4="", mix4_pc=0)),
]

COL = {
    'stave': (150, 105, 62), 'hoop': (40, 40, 42), 'churn': (192, 194, 198), 'crate': (198, 166, 114),
    'crate_belt': (150, 114, 70), 'sack': (176, 150, 104), 'sack_coal': (50, 46, 42), 'sack_white': (226, 220, 204),
    'wagon': (120, 92, 70), 'plank': (206, 172, 122), 'bearer': (118, 88, 54),
    'bark': (96, 74, 54), 'pipe': (98, 102, 108), 'plate': (90, 90, 92),
    'coal': (30, 30, 32), 'ballast': (150, 148, 140), 'gravel': (170, 160, 138), 'sand': (214, 190, 140),
    'blue': (30, 70, 150), 'red': (170, 34, 34), 'black': (32, 32, 34), 'green': (36, 100, 54),
    'yellow': (220, 172, 30), 'grey': (120, 124, 128),
}
SHEET_RGB = {'black': (38, 38, 40), 'grey': (70, 72, 74), 'green': (52, 70, 52), 'blue': (40, 56, 90),
             'brown': (140, 116, 80)}
ROPE_RGB = (196, 184, 150)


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


def _items(x):
    if x is None:
        return []
    if isinstance(x, dict):
        return list(x.values())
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


# ---------------------------------------------------------------------------
# Solids, in the load's own mm: x along the wagon, y across it, z up, the middle of the floor
# at 0. A solid is a list of faces (outer points, [holes]).
# ---------------------------------------------------------------------------
def circle(cx, cy, r, n=24, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n))
            for k in range(n)]


def hull2(pts):
    """The convex hull of 2D points, anticlockwise."""
    P = sorted(set((round(p[0], 4), round(p[1], 4)) for p in pts))
    if len(P) < 3:
        return P

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in P:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(P):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def prism(outer, holes, z0, z1):
    """A solid from a 2D outline (with holes) in x, y, between z0 and z1."""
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


def box(x0, x1, y0, y1, z0, z1):
    return prism(rect(x0, x1, y0, y1), [], z0, z1)


def xform(solid, f):
    if solid is None:
        return None
    return [([f(p) for p in o], [[f(p) for p in h] for h in hs]) for o, hs in solid]


def move(solid, dx, dy, dz):
    return xform(solid, lambda p: (p[0] + dx, p[1] + dy, p[2] + dz))


def turn_z(solid, a):
    ca, sa = math.cos(a), math.sin(a)
    return xform(solid, lambda p: (p[0] * ca - p[1] * sa, p[0] * sa + p[1] * ca, p[2]))


def tilt(solid, ax, ay):
    """Tipped a little: ax about x, then ay about y (radians), about the solid's own middle."""
    cx, cy, cz = (0.0, 0.0, 0.0)
    ca, sa = math.cos(ax), math.sin(ax)
    cb, sb = math.cos(ay), math.sin(ay)

    def f(p):
        x, y, z = p[0] - cx, p[1] - cy, p[2] - cz
        y, z = y * ca - z * sa, y * sa + z * ca
        x, z = x * cb + z * sb, -x * sb + z * cb
        return (x + cx, y + cy, z + cz)
    return xform(solid, f)


def lie_x(solid):
    """A solid made standing up (along z) laid down along x."""
    return xform(solid, lambda p: (p[2], p[1], -p[0]))


def lie_y(solid):
    """A solid made standing up (along z) laid down across (along y)."""
    return xform(solid, lambda p: (p[0], p[2], -p[1]))


def _outward(faces):
    """The faces turned to face outwards (by the solid's volume)."""
    vol = 0.0
    for outer, hs in faces:
        for loop in [outer] + list(hs):
            o = loop[0]
            for i in range(1, len(loop) - 1):
                vol += v_dot(o, v_cross(loop[i], loop[i + 1]))
    if vol < 0:
        return [(list(reversed(outer)), [list(reversed(h)) for h in hs]) for outer, hs in faces]
    return faces


def lathe(profile, nseg=20):
    """A turned solid about the z axis: profile [(radius, z)] from the bottom up. A ring of radius 0
    closes it to a point."""
    rings = []
    for r, z in profile:
        if r <= 1e-6:
            rings.append([(0.0, 0.0, z)])
        else:
            rings.append([(r * math.cos(2 * math.pi * k / nseg), r * math.sin(2 * math.pi * k / nseg), z)
                          for k in range(nseg)])
    faces = []
    if len(rings[0]) > 1:
        faces.append((list(reversed(rings[0])), []))
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for k in range(nseg):
                faces.append(([a[0], b[(k + 1) % nseg], b[k]], []))
        elif len(b) == 1:
            for k in range(nseg):
                faces.append(([a[k], a[(k + 1) % nseg], b[0]], []))
        else:
            for k in range(nseg):
                faces.append(([a[k], a[(k + 1) % nseg], b[(k + 1) % nseg], b[k]], []))
    if len(rings[-1]) > 1:
        faces.append((list(rings[-1]), []))
    return _outward(faces)


def ring(r_in, r_out, z0, z1, nseg):
    return prism(circle(0, 0, r_out, nseg), [circle(0, 0, r_in, nseg)], z0, z1)


def grid_solid(nu, nv, point):
    """A closed solid from a grid round a shape: point(i, j) for i in 0..nu-1 (round), j in 0..nv
    (bottom pole to top pole). Triangles, so every face is flat."""
    rows = []
    for j in range(nv + 1):
        if j == 0 or j == nv:
            rows.append([point(0, j)])
        else:
            rows.append([point(i, j) for i in range(nu)])
    faces = []
    for j in range(nv):
        a, b = rows[j], rows[j + 1]
        for i in range(nu):
            i2 = (i + 1) % nu
            if len(a) == 1:
                faces.append(([a[0], b[i2], b[i]], []))
            elif len(b) == 1:
                faces.append(([a[i], a[i2], b[0]], []))
            else:
                faces.append(([a[i], a[i2], b[i2]], []))
                faces.append(([a[i], b[i2], b[i]], []))
    return _outward(faces)


# ---------------------------------------------------------------------------
# The things in a load (each made standing up about its own middle, z from -h to h)
# ---------------------------------------------------------------------------
def cask(H, rb, re, t, nseg):
    """A wooden barrel's body (bulging staves, the ends set in) and its 4 hoops."""
    h = H / 2.0
    c = max(re * 0.06, 6.0)                    # the staves stand above the ends (the chime)
    rec = max(H * 0.03, 10.0)

    def r_at(z):
        s = z / h
        return re + (rb - re) * (1.0 - s * s)
    prof = [(0.0, -h + rec), (re - c, -h + rec), (re - c, -h), (re, -h)]
    for k in range(1, 14):
        z = -h + 2 * h * k / 14.0
        prof.append((r_at(z), z))
    prof += [(re, h), (re - c, h), (re - c, h - rec), (0.0, h - rec)]
    body = lathe(prof, nseg)
    hoops = []
    hw = H * 0.035
    for f in (-0.86, -0.55, 0.55, 0.86):
        za, zb = f * h - hw, f * h + hw
        ri = min(r_at(za), r_at(zb)) - 1.0
        ro = max(r_at(za), r_at(zb))
        hoops.append(ring(ri, ro + t, za, zb, nseg))
    return body, hoops


def drum(H, R, t, nseg):
    """A steel oil drum: the lid and base set in a rolled rim, two rolling hoops round it."""
    h = H / 2.0
    c = max(R * 0.04, 6.0)
    e = max(H * 0.02, 8.0)
    prof = [(0.0, -h + e), (R - c, -h + e), (R - c, -h), (R, -h)]
    for zc in (-H / 6.0, H / 6.0):
        w = max(H * 0.025, t * 1.5)
        prof += [(R, zc - w), (R + t, zc - w / 3.0), (R + t, zc + w / 3.0), (R, zc + w)]
    prof += [(R, h), (R - c, h), (R - c, h - e), (0.0, h - e)]
    return lathe(prof, nseg)


def churn(H, R, nseg):
    """A milk churn: the body, its shoulder, neck, collar and lid."""
    p = [(0.0, 0.02), (0.96, 0.02), (0.96, 0.0), (1.0, 0.0), (1.0, 0.06), (1.05, 0.07), (1.05, 0.09),
         (1.0, 0.10), (1.0, 0.55), (0.6, 0.72), (0.6, 0.80), (0.72, 0.81), (0.72, 0.86), (0.62, 0.87),
         (0.5, 0.95), (0.2, 1.0), (0.0, 1.0)]
    h = H / 2.0
    return lathe([(r * R, z * H - h) for r, z in p], nseg)


def _face_y(outline_xz, y0, y1):
    """A flat piece on a long side: an outline in (x, z), y0 to y1 thick."""
    so = prism(outline_xz, [], y0, y1)
    return _outward(xform(so, lambda p: (p[0], p[2], p[1]))) if so else None


def _face_x(outline_yz, x0, x1):
    """A flat piece on an end: an outline in (y, z), x0 to x1 thick."""
    so = prism(outline_yz, [], x0, x1)
    return _outward(xform(so, lambda p: (p[2], p[0], p[1]))) if so else None


def crate(L, W, H, style='braced'):
    """A crate: (boards, battens). Planked: boards on every side and the lid with small gaps between
    them. Braced: a frame of battens round each side, and a brace across it."""
    if style == 'plain':
        t = max(8.0, L * 0.012)
        body = box(-L / 2, L / 2, -W / 2, W / 2, -H / 2, H / 2)
        bh = max(H * 0.12, 20.0)
        belts = [prism(rect(-L / 2 - t, L / 2 + t, -W / 2 - t, W / 2 + t),
                       [rect(-L / 2 + 0.5, L / 2 - 0.5, -W / 2 + 0.5, W / 2 - 0.5)], z0, z0 + bh)
                 for z0 in (-H / 2, -bh / 2, H / 2 - bh)]
        return [body], belts
    t = max(15.0, min(L, W, H) * 0.03)                 # board thickness
    g = max(4.0, t * 0.3)                               # the gap between boards
    boards = [box(-L / 2 + t, L / 2 - t, -W / 2 + t, W / 2 - t, -H / 2, H / 2 - t)]
    n = max(2, int(round(H / 150.0)))
    for i in range(n):
        z0 = -H / 2 + H * i / n + (g / 2 if i else 0.0)
        z1 = -H / 2 + H * (i + 1) / n - (g / 2 if i < n - 1 else 0.0)
        for y0, y1 in ((W / 2 - t, W / 2), (-W / 2, -W / 2 + t)):
            boards.append(box(-L / 2 + t, L / 2 - t, y0, y1, z0, z1))
        for x0, x1 in ((L / 2 - t, L / 2), (-L / 2, -L / 2 + t)):
            boards.append(box(x0, x1, -W / 2, W / 2, z0, z1))
    m = max(2, int(round((W - 2 * t) / 150.0)))
    for j in range(m):
        y0 = -W / 2 + t + (W - 2 * t) * j / m + (g / 2 if j else 0.0)
        y1 = -W / 2 + t + (W - 2 * t) * (j + 1) / m - (g / 2 if j < m - 1 else 0.0)
        boards.append(box(-L / 2 + t, L / 2 - t, y0, y1, H / 2 - t, H / 2))
    if style != 'braced':
        return boards, []
    b = max(2.5 * t, 50.0)                              # batten width
    bat = []

    def frame(span, put):
        a0, a1 = -span / 2, span / 2
        put(rect(a0, a0 + b, -H / 2, H / 2))
        put(rect(a1 - b, a1, -H / 2, H / 2))
        put(rect(a0 + b, a1 - b, -H / 2, -H / 2 + b))
        put(rect(a0 + b, a1 - b, H / 2 - b, H / 2))
        x0, z0, x1, z1 = a0 + b, -H / 2 + b, a1 - b, H / 2 - b
        if x1 - x0 > 2 * b and z1 - z0 > b:
            w2 = b * 1.25
            put([(x0, z0), (x0 + w2, z0), (x1, z1), (x1 - w2, z1)])
    frame(L, lambda o: bat.append(_face_y(o, W / 2, W / 2 + t)))
    frame(L, lambda o: bat.append(_face_y([(-x, z) for x, z in o], -W / 2 - t, -W / 2)))
    frame(W, lambda o: bat.append(_face_x(o, L / 2, L / 2 + t)))
    frame(W, lambda o: bat.append(_face_x([(-y, z) for y, z in o], -L / 2 - t, -L / 2)))
    return boards, [x for x in bat if x]


def sack_upright(Wd, Dp, H, rnd):
    """A sack standing on its end (a coal sack): flat underneath, full in the body, gathered in at
    the neck, a little different each time."""
    nu, nv = 18, 12
    e1, e2 = 0.4, 0.45
    lean = 1.0 + rnd.uniform(-0.06, 0.06)
    Hh = H / 1.25                                      # so it stands H tall, flat bottom and all

    def sp(w, m):
        c = math.cos(w)
        return math.copysign(abs(c) ** m, c)

    def sp2(w, m):
        s_ = math.sin(w)
        return math.copysign(abs(s_) ** m, s_)

    def point(i, j):
        u = 2 * math.pi * i / nu
        v = -math.pi / 2 + math.pi * j / nv
        x = Wd / 2 * sp(v, e1) * sp(u, e2) * lean
        y = Dp / 2 * sp(v, e1) * sp2(u, e2)
        z = Hh * sp2(v, e1)
        if z < 0:
            z *= 0.25                                  # stands on a flat bottom
        s_ = z / Hh
        if s_ > 0.55:                                  # gathered in at the top
            k = 1.0 - 0.5 * ((s_ - 0.55) / 0.45) ** 1.3
            x *= k
            y *= k
        return (x, y, z)
    return grid_solid(nu, nv, point)


def sack(L, W, H, rnd):
    """A sack: a squashed pillow, flatter underneath, a little different each time."""
    nu, nv = 18, 9
    e1, e2 = 0.55, 0.30
    sq = 1.0 + rnd.uniform(-0.08, 0.08)

    def sp(w, m):
        c = math.cos(w)
        return math.copysign(abs(c) ** m, c)

    def sp2(w, m):
        s = math.sin(w)
        return math.copysign(abs(s) ** m, s)

    def point(i, j):
        u = 2 * math.pi * i / nu
        v = -math.pi / 2 + math.pi * j / nv
        x = L / 2 * sp(v, e1) * sp(u, e2)
        y = W / 2 * sq * sp(v, e1) * sp2(u, e2)
        z = H / 2 * sp2(v, e1)
        if z < 0:
            z *= 0.45                             # flat underneath, where it lies
        return (x, y, z)
    return grid_solid(nu, nv, point)


def heap(L, W, side, peak, lump, detail, rnd, kind):
    """A heaped load filling L x W: up to 'side' at the edges, a ridge 'peak' higher along the
    middle, lumpy on top. One closed solid."""
    nx = max(4, int(round(L / max(detail, 10.0))))
    ny = max(4, int(round(W / max(detail, 10.0))))
    amp = {'coal': 0.35, 'ballast': 0.25, 'gravel': 0.18, 'sand': 0.06}.get(kind, 0.25) * lump
    cells = {}

    def noise(x, y, size):
        gx, gy = x / size, y / size
        ix, iy = int(math.floor(gx)), int(math.floor(gy))
        fx, fy = gx - ix, gy - iy

        def val(a, b):
            k = (a, b, size)
            if k not in cells:
                cells[k] = rnd.uniform(-1.0, 1.0)
            return cells[k]
        sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        top = val(ix, iy) * (1 - sx) + val(ix + 1, iy) * sx
        bot = val(ix, iy + 1) * (1 - sx) + val(ix + 1, iy + 1) * sx
        return top * (1 - sy) + bot * sy

    def z_at(i, j):
        x = -L / 2 + L * i / nx
        y = -W / 2 + W * j / ny
        u, v = abs(2 * x / L), abs(2 * y / W)
        shape = (1.0 - v ** 1.6) * (1.0 - u ** 6)
        z = side + peak * max(0.0, shape)
        if 0 < i < nx and 0 < j < ny:
            z += amp * (noise(x, y, lump) + 0.5 * noise(x, y, lump / 2.3))
        return max(z, side * 0.3, 1.0)
    P = [[(-L / 2 + L * i / nx, -W / 2 + W * j / ny, z_at(i, j)) for j in range(ny + 1)] for i in range(nx + 1)]
    faces = []
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]
            faces.append(([a, b, c], []))
            faces.append(([a, c, d], []))
    x0, x1, y0, y1 = -L / 2, L / 2, -W / 2, W / 2
    faces.append(([(x0, y0, 0.0), (x0, y1, 0.0), (x1, y1, 0.0), (x1, y0, 0.0)], []))
    # the four sides: the bottom corners and the top's edge, each one flat face
    faces.append(([(x0, y0, 0.0), (x1, y0, 0.0)] + [P[i][0] for i in range(nx, -1, -1)], []))
    faces.append(([(x1, y1, 0.0), (x0, y1, 0.0)] + [P[i][ny] for i in range(nx + 1)], []))
    faces.append(([(x1, y0, 0.0), (x1, y1, 0.0)] + [P[nx][j] for j in range(ny, -1, -1)], []))
    faces.append(([(x0, y1, 0.0), (x0, y0, 0.0)] + [P[0][j] for j in range(ny + 1)], []))
    return _outward(faces), max(p[2] for row in P for p in row)


# ---------------------------------------------------------------------------
# Laying the load out on the floor
# ---------------------------------------------------------------------------
def _fit(span, size, gap):
    """How many of 'size' fit in 'span' with 'gap' between them (at least 1)."""
    return max(1, int((span + gap + 1e-6) // (size + gap)))


def _drum_rgb(v, rnd):
    c = v.get('drum_col', 'mixed')
    if c == 'mixed':
        c = rnd.choice(['blue', 'red', 'black', 'green', 'yellow', 'grey', 'blue', 'red'])
    return COL.get(c, COL['blue'])


def round_thing(v, rnd, nseg):
    """One barrel, drum or churn, standing up about its own middle: ([(part, rgb, solid)], H, R)."""
    k = v['kind']
    D, H = float(v['dia']), float(v['item_h'])
    if k == 'barrels':
        rb = D / 2.0
        re = rb * (1.0 - float(v['bilge']) / 100.0)
        body, hoops = cask(H, rb, re, float(v['hoop']), nseg)
        parts = [("Barrel staves", COL['stave'], body)] + [("Barrel hoop", COL['hoop'], hp) for hp in hoops]
        return parts, H, rb + float(v['hoop'])
    if k == 'drums':
        R = D / 2.0
        return [("Oil drum", _drum_rgb(v, rnd), drum(H, R, float(v['hoop']), nseg))], H, R + float(v['hoop'])
    R = D / 2.0
    return [("Milk churn", COL['churn'], churn(H, R, nseg))], H, R * 1.05


def _place_parts(parts, f):
    return [(nm, rgb, xform(so, f)) for nm, rgb, so in parts if so]


def layout_round(v, rnd, nseg, L, W):
    """Barrels, drums or churns - standing in rows (or staggered), or lying down in a stack."""
    items = []
    gap = float(v['item_gap'])
    jig = float(v['jiggle'])
    layers = max(1, int(v['layers']))
    stand = v.get('stand', 'up') if v['kind'] != 'churns' else 'up'
    proto, H, R = round_thing(v, rnd, nseg)
    D = 2 * R
    name = {"barrels": "Barrel", "drums": "Oil drum", "churns": "Milk churn"}[v['kind']]
    if stand == 'up':
        if v.get('stagger'):
            pitch = D + gap
            row = pitch * math.sqrt(3) / 2.0
            ny = max(1, int((W - D + 1e-6) // row) + 1)
            spots = []
            for j in range(ny):
                off = pitch / 2.0 if j % 2 else 0.0
                nx = _fit(L - off, D, gap)
                for i in range(nx):
                    spots.append((-L / 2 + R + off + i * pitch, -W / 2 + R + j * row))
            if spots:                               # the whole block in the middle of the floor
                xs = [s[0] for s in spots]
                ys = [s[1] for s in spots]
                cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
                spots = [(x - cx, y - cy) for x, y in spots]
        else:
            nx, ny = _fit(L, D, gap), _fit(W, D, gap)
            spots = [((i - (nx - 1) / 2.0) * (D + gap), (j - (ny - 1) / 2.0) * (D + gap))
                     for i in range(nx) for j in range(ny)]
        for lay in range(layers):
            top = lay == layers - 1
            for (x, y) in spots:
                if top and rnd.uniform(0, 100) < float(v['leave_out']):
                    continue
                parts, _H, _R = round_thing(v, rnd, nseg) if v['kind'] == 'drums' else (proto, H, R)
                dx, dy = rnd.uniform(-jig, jig), rnd.uniform(-jig, jig)
                a = rnd.uniform(0, 2 * math.pi)
                z = H / 2.0 + lay * H
                ca, sa = math.cos(a), math.sin(a)
                items.append(("%s %d" % (name, len(items) + 1), _place_parts(parts, lambda p, x=x + dx, y=y + dy, z=z, ca=ca, sa=sa:
                              (x + p[0] * ca - p[1] * sa, y + p[0] * sa + p[1] * ca, z + p[2]))))
        return items, layers * H
    # lying down: rows side by side, the next layer in the dips between them
    along = stand == 'along'
    run_len = L if along else W                        # the way the barrels point
    cross = W if along else L                          # the way the rows go
    n_end = _fit(run_len, H, gap)
    pitch = D + gap
    n_row = _fit(cross, D, gap)
    rise = pitch * math.sqrt(3) / 2.0
    top_z = 0.0
    for lay in range(layers):
        n = n_row - lay
        if n < 1:
            break
        top = lay == layers - 1 or n_row - lay - 1 < 1
        for k in range(n):
            c = (k - (n - 1) / 2.0) * pitch
            for e in range(n_end):
                if top and rnd.uniform(0, 100) < float(v['leave_out']):
                    continue
                parts, _H, _R = round_thing(v, rnd, nseg) if v['kind'] == 'drums' else (proto, H, R)
                t = (e - (n_end - 1) / 2.0) * (H + gap) + rnd.uniform(-jig, jig)
                c2 = c + rnd.uniform(-jig, jig) * 0.3
                z = R + lay * rise
                a = rnd.uniform(0, 2 * math.pi)
                spun = [(nm, rgb, turn_z(so, a)) for nm, rgb, so in parts]
                laid = [(nm, rgb, (lie_x(so) if along else lie_y(so))) for nm, rgb, so in spun]
                if along:
                    f = (lambda p, t=t, c2=c2, z=z: (p[0] + t, p[1] + c2, p[2] + z))
                else:
                    f = (lambda p, t=t, c2=c2, z=z: (p[0] + c2, p[1] + t, p[2] + z))
                items.append(("%s %d" % (name, len(items) + 1), _place_parts(laid, f)))
                top_z = max(top_z, z + R)
    return items, top_z


def layout_long(v, rnd, nseg, L, W):
    """Logs or pipes, lying lengthways in a stack."""
    items = []
    gap = float(v['item_gap'])
    jig = float(v['jiggle'])
    layers = max(1, int(v['layers']))
    pipes = v['kind'] == 'pipes'
    Dmax = float(v['dia'])
    Dmin = Dmax if pipes else min(Dmax, float(v['dia_min']))
    pitch = Dmax + gap
    n_row = _fit(W, Dmax, gap)
    rise = pitch * math.sqrt(3) / 2.0
    top_z = 0.0
    below = []
    for lay in range(layers):
        n = n_row - lay
        if n < 1:
            break
        top = lay == layers - 1 or n - 1 < 1
        here = []
        for k in range(n):
            if top and rnd.uniform(0, 100) < float(v['leave_out']):
                continue
            d = rnd.uniform(Dmin, Dmax)
            r = d / 2.0
            ln = L - rnd.uniform(0, min(jig * 8, L * 0.15))
            if pipes:
                ri = max(r - float(v['wall']), r * 0.2)
                so = prism(circle(0, 0, r, nseg), [circle(0, 0, ri, nseg)], -ln / 2, ln / 2)
                part = ("Pipe", COL['pipe'], so)
                r2, prof = r, None
            else:
                r2 = r * rnd.uniform(0.82, 0.95)       # the top end is thinner
                if rnd.random() < 0.5:
                    prof = [(0.0, -ln / 2), (r, -ln / 2), (r2, ln / 2), (0.0, ln / 2)]
                else:
                    prof = [(0.0, -ln / 2), (r2, -ln / 2), (r, ln / 2), (0.0, ln / 2)]
                so = turn_z(lathe(prof, nseg), rnd.uniform(0, 6.3))
                part = ("Log", COL['bark'], so)
            t = rnd.uniform(-jig, jig) * 2
            laid = lie_x(part[2])
            if not pipes:                                # tipped so it lies along the one below, not on its thick end
                ang = math.atan2(abs(r - r2), ln) * (1 if prof[1][0] > prof[2][0] else -1)
                laid = tilt(laid, 0.0, ang)
            zlo = min(p[2] for o, _h in laid for p in o)
            c = (k - (n - 1) / 2.0) * pitch + rnd.uniform(-jig, jig) * 0.3
            ra = (r + r2) / 2.0
            if lay == 0:
                z = -zlo
            else:                                        # resting on the ones it sits between
                z = None
                for (ci, zi, ri) in below:
                    dc = abs(c - ci)
                    if dc < ra + ri + gap:
                        zz = zi + math.sqrt(max(0.0, (ra + ri + gap) ** 2 - dc * dc))
                        z = zz if z is None else max(z, zz)
                if z is None:
                    z = lay * rise - zlo
            here.append((c, z, ra))
            items.append(("%s %d" % (part[0], len(items) + 1),
                          [(part[0], part[1], move(laid, t, c, z))]))
            top_z = max(top_z, z + max(p[2] for o, _h in laid for p in o))
        below = here
    return items, top_z


def _tint(rgb, rnd, amount=0.08):
    k = 1.0 + rnd.uniform(-amount, amount)
    return tuple(max(0, min(255, int(c * k))) for c in rgb)


def layout_boxes(v, rnd, L, W):
    """Crates or sacks: rows in layers. Sacks lying down go like bricks (each layer half a sack
    along); sacks standing on end go in rows."""
    items = []
    gap = float(v['item_gap'])
    jig = float(v['jiggle'])
    layers = max(1, int(v['layers']))
    il, iw, ih = float(v['item_l']), float(v['item_w']), float(v['item_d'])
    sacks = v['kind'] == 'sacks'
    stand = v.get('stand', 'along') if sacks else 'along'
    sack_rgb = {'coal': COL['sack_coal'], 'white': COL['sack_white']}.get(v.get('sack_col'), COL['sack'])
    if sacks and stand == 'up':                        # on end: width along, depth across, length up
        fx, fy, hh0 = iw, ih, il
    elif sacks and stand == 'across':
        fx, fy, hh0 = iw, il, ih
    else:
        fx, fy, hh0 = il, iw, ih
    nx, ny = _fit(L, fx, gap), _fit(W, fy, gap)
    step = hh0 * (0.78 if (sacks and stand != 'up') else 1.0)
    top_z = 0.0
    for lay in range(layers):
        top = lay == layers - 1
        shift = (fx + gap) / 2.0 if (sacks and stand != 'up' and lay % 2) else 0.0
        mx = nx - 1 if shift else nx
        if mx < 1:
            mx, shift = nx, 0.0
        for i in range(mx):
            for j in range(ny):
                if top and rnd.uniform(0, 100) < float(v['leave_out']):
                    continue
                x = (i - (mx - 1) / 2.0) * (fx + gap) + rnd.uniform(-jig, jig)
                y = (j - (ny - 1) / 2.0) * (fy + gap) + rnd.uniform(-jig, jig)
                a = math.radians(rnd.uniform(-1.0, 1.0)) * (jig / 10.0)
                if sacks:
                    if stand == 'up':
                        so = sack_upright(iw, ih, il, rnd)
                        lean = jig / 10.0 * 2.5
                    else:
                        so = sack(il, iw, ih, rnd)
                        if stand == 'across':
                            so = turn_z(so, math.pi / 2)
                        lean = jig / 10.0
                    so = tilt(so, math.radians(rnd.uniform(-2, 2)) * lean, math.radians(rnd.uniform(-2, 2)) * lean)
                    zb = min(p[2] for o, _h in so for p in o)
                    z = lay * step - zb
                    parts = [("Sack", _tint(sack_rgb, rnd), turn_z(so, a))]
                    top_z = max(top_z, z + max(p[2] for o, _h in so for p in o))
                else:
                    hh = ih * (1.0 + rnd.uniform(-0.1, 0.1) * min(1.0, jig / 20.0))
                    boards, battens = crate(il, iw, hh, v.get('crate_style', 'braced'))
                    z = lay * ih + hh / 2.0
                    wood = _tint(COL['crate'], rnd)
                    parts = [("Crate", wood, turn_z(b, a)) for b in boards] + \
                            [("Crate batten", COL['crate_belt'], turn_z(b, a)) for b in battens]
                    top_z = max(top_z, z + hh / 2.0)
                nm = "Sack" if sacks else "Crate"
                items.append(("%s %d" % (nm, len(items) + 1),
                              [(pn, rgb, move(so, x, y, z)) for pn, rgb, so in parts if so]))
    return items, top_z


def layout_planks(v, rnd, L, W):
    """Sawn timber: planks side by side in layers, with bearers (sticks) across between the layers."""
    items = []
    gap = float(v['item_gap'])
    jig = float(v['jiggle'])
    layers = max(1, int(v['layers']))
    pw, pt, bs = float(v['plank_w']), float(v['plank_t']), float(v['bearer'])
    ny = _fit(W, pw, gap)
    nb = max(2, int(L // 1500) + 1)
    z = 0.0
    for lay in range(layers):
        top = lay == layers - 1
        for j in range(ny):
            if top and rnd.uniform(0, 100) < float(v['leave_out']):
                continue
            ln = L - rnd.uniform(0, min(jig * 10, L * 0.1))
            x0 = -L / 2 + rnd.uniform(0, L - ln)
            y = (j - (ny - 1) / 2.0) * (pw + gap) + rnd.uniform(-jig, jig) * 0.2
            items.append(("Plank %d" % (len(items) + 1),
                          [("Plank", COL['plank'], box(x0, x0 + ln, y - pw / 2, y + pw / 2, z, z + pt))]))
        z += pt
        if lay < layers - 1 and bs > 0:
            for b in range(nb):
                x = -L / 2 + bs + (L - 2 * bs) * b / (nb - 1)
                items.append(("Bearer %d" % (len(items) + 1),
                              [("Bearer", COL['bearer'], box(x - bs / 2, x + bs / 2, -W / 2, W / 2, z, z + bs))]))
            z += bs
    return items, z


def _item_points(parts):
    return [p for _pn, _rgb, so in parts if so for o, _h in so for p in o]


def settle(item):
    """A round thing on the bottom layer sits right down on the floor (its many sides can leave it a
    whisker above)."""
    nm, parts = item
    pts = _item_points(parts)
    if not pts:
        return item
    zmin = min(p[2] for p in pts)
    if 0.0 < zmin < 15.0:
        parts = [(pn, rgb, move(so, 0, 0, -zmin)) for pn, rgb, so in parts]
    return (nm, parts)


def flat_foot(item, hf):
    """For FDM printing: a flat underneath (hf deep), the width the thing is at that height, so it
    stands on the bed instead of on a line. Things already flat underneath are left alone."""
    nm, parts = item
    pts = _item_points(parts)
    if not pts or hf <= 0:
        return item
    zmin = min(p[2] for p in pts)
    for _pn, _rgb, so in parts:                       # points along the edges too, not just the corners
        for o, _h in so or []:
            for i in range(len(o)):
                p, q = o[i], o[(i + 1) % len(o)]
                if min(p[2], q[2]) <= zmin + hf:
                    pts += [(p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, p[2] + (q[2] - p[2]) * f)
                            for f in (0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875)]
    low = [(p[0], p[1]) for p in pts if p[2] <= zmin + hf]
    flat = [(p[0], p[1]) for p in pts if p[2] <= zmin + 0.5]
    h_low = hull2(low)
    if len(h_low) < 3:
        return item
    a_low = abs(area2(h_low))
    h_flat = hull2(flat)
    if len(h_flat) >= 3 and abs(area2(h_flat)) >= 0.6 * a_low:
        return item                                  # already stands on something flat
    foot = prism(h_low, [], zmin, zmin + hf)
    if not foot:
        return item
    return (nm, parts + [(parts[0][0], parts[0][1], foot)])


def mixed_parts(v, L, W, preview):
    """A mixed load: the floor split along its length into sections, each built from a preset."""
    presets = dict(load_presets())
    rows = []
    for i in range(1, MIX_ROWS + 1):
        name, pc = v.get('mix%d' % i) or "", float(v.get('mix%d_pc' % i) or 0)
        if name and pc > 0:
            rows.append((name, pc))
    notes = []
    if not rows:
        return [], 0.0, ["pick the loads for the mix on the Mix page"]
    gap = float(v.get('mix_gap', 100.0))
    total = sum(pc for _n, pc in rows)
    room = L - gap * (len(rows) - 1)
    x0 = -L / 2
    items, top = [], 0.0
    for idx, (name, pc) in enumerate(rows):
        p = presets.get(name)
        seg = room * pc / total
        if not isinstance(p, dict) or p.get('kind', 'mixed') == 'mixed':
            notes.append("'%s' can't go in a mix" % name if p else "no preset called '%s'" % name)
            x0 += seg + gap
            continue
        sv = dict(DEFAULTS)
        sv.update(KIND_DEFAULTS.get(p.get('kind'), {}))
        sv.update(p)
        sv.update(length=seg, width=W, plate=False, flat=False, seed=int(v.get('seed', 1)) + idx,
                  sides=v.get('sides', 16))
        sub, rep = load_parts(sv, preview)
        cx = x0 + seg / 2
        for nm, parts in sub:
            items.append(("%s - %s" % (name, nm), [(pn, rgb, move(so, cx, 0, 0)) for pn, rgb, so in parts]))
        top = max(top, rep['height'])
        notes += rep['notes']
        x0 += seg + gap
    return items, top, notes


def load_parts(v, preview=False):
    """The load in its own mm: ([(item name, [(part name, rgb, solid)])], report)."""
    rnd = random.Random(int(v.get('seed', 1)))
    nseg = max(8, int(v.get('sides', 20)))
    if preview:
        nseg = min(nseg, 12)
    L, W = float(v['length']), float(v['width'])
    k = v['kind']
    notes = []
    if k == 'mixed':
        items, top, notes = mixed_parts(v, L, W, preview)
    elif k == 'heap':
        so, top = heap(L, W, float(v['heap_side']), float(v['heap_peak']), float(v['lump']),
                       float(v['heap_detail']) * (2.0 if preview else 1.0), rnd, v.get('heap_kind', 'coal'))
        items = [("Heap", [("Heap of %s" % v.get('heap_kind', 'coal'), COL.get(v.get('heap_kind', 'coal'), COL['coal']), so)])]
    elif k in ('barrels', 'drums', 'churns'):
        items, top = layout_round(v, rnd, nseg, L, W)
    elif k in ('logs', 'pipes'):
        items, top = layout_long(v, rnd, nseg, L, W)
    elif k in ('crates', 'sacks'):
        items, top = layout_boxes(v, rnd, L, W)
    else:
        items, top = layout_planks(v, rnd, L, W)
    items = [settle(it) for it in items]
    if v.get('flat') and k != 'heap':
        hf = float(v.get('flat_h', 30.0))
        if k == 'pipes':
            hf = min(hf, float(v['wall']) * 0.9)
        items = [flat_foot(it, hf) for it in items]
    if v.get('plate'):
        t = float(v['plate_t'])
        items = [(nm, [(pn, rgb, move(so, 0, 0, t)) for pn, rgb, so in parts]) for nm, parts in items]
        items.insert(0, ("Base plate", [("Load base plate", COL['plate'], box(-L / 2, L / 2, -W / 2, W / 2, 0.0, t))]))
        top += t
    count = len([1 for nm, _p in items if nm != "Base plate" and "Bearer" not in nm])
    if count == 0:
        notes.append("nothing fits - make the load bigger or the things in it smaller")
    return items, {'what': KIND_NAME.get(k, k), 'count': count, 'height': top, 'notes': notes,
                   'length': L, 'width': W}


# ---------------------------------------------------------------------------
# Where the load goes: on the picked floor (lined up with its long side), or at the origin
# ---------------------------------------------------------------------------
def floor_frame(polys, v):
    """(origin, along, across, up, length, width) in world metres; length and width (real mm) are
    the picked face's, or None if nothing is picked."""
    up = (0.0, 0.0, 1.0)
    turn = math.radians(float(v.get('turn', 0.0)))
    if not polys:
        U = (math.cos(turn), math.sin(turn), 0.0)
        return (0.0, 0.0, 0.0), U, v_cross(up, U), up, None, None
    pts = polys[0]
    n = _newell(pts)
    best = max(range(len(pts)), key=lambda i: v_len(v_sub(pts[(i + 1) % len(pts)], pts[i])))
    e = v_sub(pts[(best + 1) % len(pts)], pts[best])
    U = v_norm((e[0], e[1], 0.0))
    if v_len(U) < 1e-9:
        U = (1.0, 0.0, 0.0)
    V = v_cross(up, U)
    us = [v_dot(p, U) for p in pts]
    vs = [v_dot(p, V) for p in pts]
    zs = [p[2] for p in pts]
    cz = max(zs) if abs(n[2]) > 0.7 else min(zs)
    cu, cv = (min(us) + max(us)) / 2.0, (min(vs) + max(vs)) / 2.0
    O = (U[0] * cu + V[0] * cv, U[1] * cu + V[1] * cv, cz)
    L, W = (max(us) - min(us)) / SCALE, (max(vs) - min(vs)) / SCALE
    if turn:
        ca, sa = math.cos(turn), math.sin(turn)
        U = (U[0] * ca - U[1] * sa, U[0] * sa + U[1] * ca, 0.0)
        V = v_cross(up, U)
        if abs(round(math.degrees(turn) / 90.0)) % 2 == 1:
            L, W = W, L
    return O, U, V, up, L, W


def place_items(items, frame):
    O, U, V, Z = frame[:4]
    S = SCALE

    def P(p):
        return (O[0] + (U[0] * p[0] + V[0] * p[1]) * S, O[1] + (U[1] * p[0] + V[1] * p[1]) * S, O[2] + p[2] * S)
    return [(nm, [(pn, rgb, xform(so, P)) for pn, rgb, so in parts]) for nm, parts in items]


# ---------------------------------------------------------------------------
# The sheet: done in Blender (it must be installed). The load, or whatever is selected, is sent
# to Blender, which drops the sheet on it and lets it settle.
# ---------------------------------------------------------------------------
def _version_key(path):
    import re
    nums = re.findall(r"\d+", os.path.basename(os.path.dirname(path)))
    return tuple(int(n) for n in nums[:3]) or (0,)


def _main_exe(prog):
    """Blender's launcher hands over to blender.exe: start that one."""
    if prog and os.path.basename(prog).lower().startswith("blender"):
        main = os.path.join(os.path.dirname(prog), "blender.exe" if os.name == 'nt' else "blender")
        if os.path.isfile(main):
            return main
    return prog


def find_blender(saved=""):
    """The Blender to open: the one set in the window, else the one 3D Realistic Wall or 3D Pieces In
    was set to, else the newest one installed in the usual places. '' if none is found."""
    if saved and os.path.isfile(saved):
        return _main_exe(saved)
    for fn, key in ((".ingetrazo_realistic_wall.json", 'blender'), (".ingetrazo_pieces_in.json", 'open_prog')):
        try:
            with open(os.path.join(os.path.expanduser("~"), fn), "r", encoding="utf-8") as f:
                p = json.load(f).get(key, '')
            if p and os.path.isfile(p) and "blender" in os.path.basename(p).lower():
                return _main_exe(p)
        except Exception:
            pass
    found = []
    bases = [os.environ.get(k, "") for k in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432")]
    bases.append(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs"))
    for base in [b for b in bases if b]:
        bf = os.path.join(base, "Blender Foundation")
        try:
            for d in os.listdir(bf):
                exe = os.path.join(bf, d, "blender.exe")
                if os.path.isfile(exe):
                    found.append(exe)
        except Exception:
            pass
    found.sort(key=_version_key, reverse=True)
    steam = os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Steam", "steamapps", "common", "Blender",
                         "blender.exe")
    if os.path.isfile(steam):
        found.append(steam)
    for mac in ("/Applications/Blender.app/Contents/MacOS/Blender",):
        if os.path.isfile(mac):
            found.append(mac)
    if not found:
        try:
            import shutil
            w = shutil.which("blender")
            if w:
                found.append(w)
        except Exception:
            pass
    return found[0] if found else ""


def studio_scale():
    try:
        with open(SCALE_STUDIO_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        st = d.get("studio") if isinstance(d.get("studio"), dict) else {}
        return float(st.get("scale") or d.get("scale") or 76.2)
    except Exception:
        return 76.2


def _kids(g):
    out = []
    for attr in ('children', 'groups'):
        out += _items(getattr(g, attr, None))
    return out


def _as_matrix(m):
    if m is None:
        return None
    if hasattr(m, 'map'):
        return m
    try:
        from PySide6.QtGui import QMatrix4x4
        vals = [float(x) for x in m]
        if len(vals) == 16:
            return QMatrix4x4(*vals).transposed()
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
            for c in _kids(g):
                walk(c, m, depth + 1)
    walk(top, None, 0)
    return out


def _wmap(m, p):
    if m is None:
        return p
    q = m.map(QVector3D(*p))
    return (q.x(), q.y(), q.z())


def face_triangles(face):
    """A face's triangles (holes left out), as IngeTrazo's own STL export makes them."""
    try:
        from formats.meshexport import export_triangles
        tris = list(export_triangles(face))
        if tris:
            return tris
    except Exception:
        pass
    try:
        tris = list(face.triangulate())
        if tris:
            return tris
    except Exception:
        pass
    vs = _items(getattr(face, 'vertices', None))
    return [(vs[0], vs[k], vs[k + 1]) for k in range(1, len(vs) - 1)]


def selected_groups(scene):
    return [e for e in _items(getattr(scene, 'selection', None))
            if getattr(e, 'mesh', None) is not None or _kids(e)]


def group_triangles(groups):
    """Every triangle of the groups (and the groups inside them), in the world: (points, triangles)."""
    pts, tris, index = [], [], {}
    seen = set()
    for top in groups:
        for g, m in _placements(top):
            if id(g) in seen or getattr(g, 'hidden', False):
                continue
            seen.add(id(g))
            mesh = getattr(g, 'mesh', None)
            for f in _items(getattr(mesh, 'faces', None)):
                for t in face_triangles(f):
                    q = [_pos(v) for v in t]
                    if len(q) != 3 or any(x is None for x in q):
                        continue
                    ids = []
                    for p in q:
                        p = _wmap(m, p)
                        kk = (round(p[0], 7), round(p[1], 7), round(p[2], 7))
                        i = index.get(kk)
                        if i is None:
                            i = index[kk] = len(pts)
                            pts.append([p[0], p[1], p[2]])
                        ids.append(i)
                    if len(set(ids)) == 3:
                        tris.append(ids)
    return pts, tris


def auto_sheet_size(values, pts):
    """The sheet sized to what it goes over (pts in metres): how far it hangs down (J), how high it's
    dropped from (K) and the fold detail (M), all in real mm. Returns (new values, a note for the user)."""
    v = dict(values)
    if not pts:
        return v, ""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    zs = [p[2] for p in pts]
    dx, dy, h = (max(xs) - min(xs)) * 1000.0, (max(ys) - min(ys)) * 1000.0, (max(zs) - min(zs)) * 1000.0
    big, small = max(dx, dy, 1.0), max(min(dx, dy), 1.0)
    h = max(h, 1.0)
    oh = min(max(0.6 * h, 0.15 * big), 1.0 * big)          # hangs down a bit over half its height
    if v.get('wagon'):
        oh += float(v.get('wag_h', 0.0)) + float(v.get('wag_below', 0.0))
    drop = max(0.25 * h, 0.08 * big)
    fold = max(5.0, (big + 2 * oh) / 70.0)                   # about 70 points along the sheet
    v['overhang'], v['drop'], v['fold'] = round(oh), round(drop), round(fold, 1)
    return v, " (sheet sized to fit: hangs down %d mm, fold detail %g mm)" % (round(oh), round(fold, 1))


def make_job(pts, tris, values, work_dir, keep_blend, name, frame=None):
    """Writes everything Blender needs into a new folder. Returns (job file, script file, obj file)."""
    stamp = time.strftime("%Y-%m-%d %H%M%S")
    folder = os.path.join(work_dir, "Wagon sheet %s" % stamp)
    os.makedirs(folder, exist_ok=True)
    s = {k: values[k] for k in SHEET_KEYS if k in values}
    s['printer_kind'] = values.get('printer', 'resin')
    job = {'objects': [{'name': name, 'verts': pts, 'faces': tris}], 'settings': s,
           'scale': studio_scale(), 'frame': frame,
           'out_obj': os.path.join(folder, "wagon sheet.obj"),
           'out_blend': os.path.join(folder, "wagon sheet.blend") if keep_blend else ""}
    jp = os.path.join(folder, "job.json")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(job, f)
    sp = os.path.join(folder, "wagon_sheet_blender.py")
    with open(sp, "w", encoding="utf-8") as f:
        f.write(BLENDER_SCRIPT)
    return jp, sp, job['out_obj']


def open_blender(prog, script, job):
    import subprocess
    prog = _main_exe(prog)
    if not prog or not os.path.isfile(prog):
        return "Blender wasn't found - it's needed for the sheet. Set where it is on the Blender page.", True
    try:
        # 1.7: no black text box beside Blender (it stayed open until Blender was closed)
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        subprocess.Popen([prog, "--python", script, "--", job], cwd=os.path.dirname(job), creationflags=flags)
    except Exception as e:
        return "Couldn't open Blender: %s" % e, True
    return ("Opening Blender... It drops the sheet and lets it settle, then shows it (about half a minute, "
            "longer for a big load or fine folds)."), False


# ---------------------------------------------------------------------------
# Bringing the sheet back in
# ---------------------------------------------------------------------------
class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))

    def toTuple(self):
        return (self.x(), self.y(), self.z())


def read_obj(path):
    """[(name, points, faces)], one per object in the file Blender wrote."""
    objs, verts = [], []
    cur = None
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.split()
            if not parts or parts[0].startswith('#'):
                continue
            if parts[0] == 'o':
                cur = [line.strip()[1:].strip() or "Sheet", []]
                objs.append(cur)
            elif parts[0] == 'v' and len(parts) >= 4:
                verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
            elif parts[0] == 'f' and len(parts) >= 4:
                if cur is None:
                    cur = ["Sheet", []]
                    objs.append(cur)
                cur[1].append([int(t.split('/')[0]) - 1 for t in parts[1:]])
    return [(name, verts, faces) for name, faces in objs]


def soften_edges(mesh, max_angle=35.0):
    """Softens (hides and smooths) the edges between faces meeting at less than max_angle degrees,
    so curved things look smooth, not a mesh of lines. Sharp edges stay crisp."""
    def val(o, name):
        x = getattr(o, name, None)
        if callable(x):
            try:
                x = x()
            except Exception:
                return None
        return x
    normals = {}

    def normal_of(f):
        k = id(f)
        if k not in normals:
            pts = [q for q in (_pos(v) for v in _items(val(f, 'vertices'))) if q is not None]
            normals[k] = _newell(pts) if len(pts) >= 3 else None
        return normals[k]
    cos_lim = math.cos(math.radians(max_angle))
    soft = 0
    for e in _items(val(mesh, 'edges')):
        fs = _items(val(e, 'faces'))
        if len(fs) != 2:
            continue
        n1, n2 = normal_of(fs[0]), normal_of(fs[1])
        if not n1 or not n2 or v_len(n1) < 0.5 or v_len(n2) < 0.5:
            continue
        if v_dot(n1, n2) >= cos_lim:
            try:
                e.soft = True
                soft += 1
            except Exception:
                pass
    return soft


def _paint(face, rgb):
    try:
        a = dict(getattr(face, 'attrs', None) or {})
        a['color'] = (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
        a['opacity'] = 1.0
        face.attrs = a
    except Exception:
        pass


def _new_group(Group, nm, mesh=None):
    if mesh is not None:
        try:
            g = Group(mesh, name=nm)
        except TypeError:
            g = Group(nm)
            g.mesh = mesh
    else:
        g = Group(name=nm)
    try:
        g.name = nm
    except Exception:
        pass
    try:
        g.component = False
    except Exception:
        pass
    return g


def _adopt(g, kids):
    if hasattr(g, 'adopt'):
        g.adopt(kids)
    else:
        g.children = kids


def _tag_piece(g, tag):
    """3D Scale Studio prints a group tagged like this as one piece."""
    try:
        if not isinstance(getattr(g, 'ext', None), dict):
            g.ext = {}
        g.ext["ed3d_print_piece"] = tag
    except Exception:
        pass


def bring_back(viewport, path, sheet_rgb):
    """Puts the sheet (and its ropes) from Blender into the model, where it was draped.
    Returns (message, warning)."""
    objs = read_obj(path)
    report = {'faces': 0, 'lost': 0}
    import random as _rnd
    tag = "Wagon sheet #%06x" % _rnd.randrange(16 ** 6)

    def mutate(scene):
        from core.mesh import Mesh
        from core.group import Group
        kids = []
        for name, verts, faces in objs:
            target = Mesh()
            shared = {}

            def P(i):
                v = shared.get(i)
                if v is None:
                    v = shared[i] = VertexWrapper(*verts[i])
                return v
            rgb = ROPE_RGB if "rope" in name.lower() else sheet_rgb
            made = 0
            for f in faces:
                pieces = [f]
                if len(f) > 3:                       # IngeTrazo wants flat faces: a bent one as triangles
                    pts = [verts[i] for i in f]
                    n = _newell(pts)
                    if any(abs(v_dot(v_sub(q, pts[0]), n)) > 1e-7 for q in pts):
                        pieces = [[f[0], f[k], f[k + 1]] for k in range(1, len(f) - 1)]
                for fc in pieces:
                    try:
                        nf = target.add_face([P(i) for i in fc])
                    except Exception:
                        nf = None
                    if nf is None:
                        report['lost'] += 1
                        continue
                    made += 1
                    _paint(nf, rgb)
            if not made:
                continue
            for fn in ('recompute_normals', 'update_normals', 'rebuild', 'invalidate'):
                mm = getattr(target, fn, None)
                if callable(mm):
                    try:
                        mm()
                    except Exception:
                        pass
            try:
                soften_edges(target, 40.0)
            except Exception as e:
                print("%s: softening: %s" % (PLUGIN_NAME, e))
            kids.append(_new_group(Group, "Tarpaulin ropes" if "rope" in name.lower() else "Tarpaulin sheet", target))
            report['faces'] += made
        if not kids:
            raise RuntimeError("None of the faces could be made.")
        top = _new_group(Group, "Wagon sheet")
        _adopt(top, kids)
        _tag_piece(top, tag)
        _ed3d_organise(scene, top)
        scene.groups.append(top)

    try:
        viewport.history.execute(SnapshotImport(mutate))
    except Exception as e:
        return "Bringing the sheet back failed: %s" % e, True
    try:
        viewport.notify_scene_changed()
    except Exception:
        pass
    msg = "Brought the sheet back (%d faces) - a group called Wagon sheet, where it was draped." % report['faces']
    if report['lost']:
        msg += " %d tiny faces were too small for IngeTrazo and left out." % report['lost']
    return msg, False


BLENDER_SCRIPT = r'''# Eddy's Model Works - Wagon Loads sheet (tarpaulin), Blender side.
# The load (or whatever was picked in IngeTrazo) comes in from the plugin, a sheet is dropped on it
# and left to fall and fold like cloth, then pulled in tight (shrinkwrap), roped and thickened for
# printing. The Wagon Sheet panel (N key) has every setting, to drape it again.
# Works with Blender 4.x and 5.x (no importers/exporters used - the mesh comes in as JSON).

import json, math, os, sys

try:
    import bpy, bmesh
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    IN_BLENDER = True
except ImportError:
    IN_BLENDER = False

SRC_COLL = "What the sheet goes over"
DONE_NAME = "wagon sheet done.json"
SETTINGS_NAME = "wagon sheet settings.json"
SCALE_STUDIO_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_scale_converter.json")
K = 0.001                    # real mm -> metres (the model is in metres)
MAX_SHEET_POINTS = 40000


def scale_studio():
    """Scale Studio's own settings: (scale, printers, the printer it has picked, its slicer, its bed,
    its print folder). The scale and printers are only ever set in Scale Studio."""
    try:
        with open(SCALE_STUDIO_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        d = {}
    st = d.get("studio") if isinstance(d.get("studio"), dict) else {}
    try:
        scale = float(st.get("scale") or d.get("scale") or 76.2)
    except Exception:
        scale = 76.2
    printers = [p for p in (st.get("printers") or []) if isinstance(p, dict) and p.get("name")]
    picked = str(st.get("printer") or "")
    picked = picked.split(":", 1)[1] if picked.startswith("own:") else ""
    bed = [float(st.get(k, v)) for k, v in (("bed_x", 220.0), ("bed_y", 220.0), ("bed_z", 250.0))]
    folder = st.get("print_folder") or os.path.join(os.path.expanduser("~"), "Downloads", "3D Scale Studio")
    return {"scale": scale, "printers": printers, "picked": picked, "slicer": str(st.get("slicer") or ""),
            "slicers": list(st.get("slicers") or []), "bed": bed, "folder": folder}


def printer_setup(name):
    """(slicer program, bed size [x, y, z] mm) for a Scale Studio printer."""
    ss = scale_studio()
    p = next((x for x in ss["printers"] if x.get("name") == name), None)
    if p is None:
        p = next((x for x in ss["printers"] if x.get("name") == ss["picked"]), None)
    slicer, bed = ss["slicer"] or (ss["slicers"] + [""])[0], ss["bed"]
    if p is not None:
        slicer = str(p.get("slicer") or (list(p.get("slicers") or []) + [""])[0] or slicer)
        try:
            bed = [float(x) for x in (p.get("bed") or bed)][:3]
        except Exception:
            pass
    return slicer, bed


def _printer_items(self, context):
    ss = scale_studio()
    items = [(p["name"], p["name"], "A printer set up in Scale Studio") for p in ss["printers"]]
    if not items:
        items = [("_", "Scale Studio's printer", "The printer and slicer set in Scale Studio")]
    _printer_items.keep = items           # Blender needs the list kept
    return items


def printed_to_real(mm, scale):
    """Printed mm -> real metres (what the model is drawn in)."""
    return float(mm) * float(scale) * K


# ---------------------------------------------------------------- maths (no Blender)
def hull2(pts):
    """The convex hull of 2D points (numpy N x 2), anticlockwise."""
    P = sorted(set((round(float(p[0]), 6), round(float(p[1]), 6)) for p in pts))
    if len(P) < 3:
        return P

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in P:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(P):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def footprint(pts):
    """The smallest rectangle round the load seen from above: (centre x, y, along (unit), across
    (unit), half length, half width), the length the longer way."""
    h = np.array(hull2(pts[:, :2]), dtype=float)
    best = None
    for i in range(len(h)):
        e = h[(i + 1) % len(h)] - h[i]
        L = np.linalg.norm(e)
        if L < 1e-9:
            continue
        u = e / L
        w = np.array([-u[1], u[0]])
        a, b = h @ u, h @ w
        area = (a.max() - a.min()) * (b.max() - b.min())
        if best is None or area < best[0] - 1e-12:
            best = (area, u, w, a.min(), a.max(), b.min(), b.max())
    if best is None:
        c = pts[:, :2].mean(0)
        return c[0], c[1], np.array([1.0, 0.0]), np.array([0.0, 1.0]), 0.5, 0.5
    _a, u, w, a0, a1, b0, b1 = best
    if (a1 - a0) < (b1 - b0):
        u, w = w, -u
        a0, a1, b0, b1 = b0, b1, -a1, -a0
    c = u * (a0 + a1) / 2 + w * (b0 + b1) / 2
    w = np.array([-u[1], u[0]])
    return c[0], c[1], u, w, (a1 - a0) / 2, (b1 - b0) / 2


# ---------------------------------------------------------------- building in Blender
def make_mesh(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    me.update()
    return me


def make_object(name, me, coll=None):
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def from_evaluated(ob):
    """The object's mesh with its modifiers applied (a new mesh)."""
    dg = bpy.context.evaluated_depsgraph_get()
    return bpy.data.meshes.new_from_object(ob.evaluated_get(dg))


def bake_modifiers(ob):
    me = from_evaluated(ob)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)


def sources(scene):
    c = bpy.data.collections.get(SRC_COLL)
    return [o for o in (c.objects if c else []) if o.type == 'MESH']


def results(scene):
    return [o for o in scene.objects if o.get("ws_result")]


def result(scene, kind):
    return next((o for o in results(scene) if o.get("ws_result") == kind), None)


def clear_results(scene):
    for o in results(scene):
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            try:
                bpy.data.meshes.remove(me)
            except Exception:
                pass
        elif me is not None and getattr(me, 'users', 1) == 0:
            pass


def world_points(obs):
    pts = []
    for o in obs:
        mw = o.matrix_world
        pts += [tuple(mw @ v.co) for v in o.data.vertices]
    return np.array(pts, dtype=float) if pts else np.zeros((0, 3))


def bvh_of(obs):
    verts, polys = [], []
    for o in obs:
        mw = o.matrix_world
        off = len(verts)
        verts += [mw @ v.co for v in o.data.vertices]
        polys += [[off + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, polys) if polys else None


def material(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0, 1.0)
    try:
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = m.diffuse_color
            bsdf.inputs["Roughness"].default_value = 0.85
    except Exception:
        pass
    return m


def give_material(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)


SHEET_RGB = {'black': (38, 38, 40), 'grey': (70, 72, 74), 'green': (52, 70, 52), 'blue': (40, 56, 90),
             'brown': (140, 116, 80)}
STIFF = {   # tension (and compression, shear), bending, mass (kg per vertex), air
    'soft': (5.0, 0.05, 0.15, 2.0),
    'medium': (15.0, 0.5, 0.3, 2.0),
    'stiff': (40.0, 5.0, 0.4, 2.0),
}


def tube_mesh(pts, r, n=6):
    """A rope: a tube of n sides along the points, with closed ends. (verts, faces)"""
    P = [np.array(p, float) for p in pts]
    verts, faces = [], []
    prev_u = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
        t = t / (np.linalg.norm(t) or 1.0)
        ref = np.array([0.0, 0.0, 1.0]) if prev_u is None else prev_u
        u = ref - t * (ref @ t)
        if np.linalg.norm(u) < 1e-6:
            u = np.array([1.0, 0.0, 0.0]) - t * t[0]
        u /= np.linalg.norm(u)
        prev_u = u
        w = np.cross(t, u)
        for k in range(n):
            a = 2 * math.pi * k / n
            verts.append(tuple(p + r * (math.cos(a) * u + math.sin(a) * w)))
    for i in range(len(P) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(range(n - 1, -1, -1)))
    last = (len(P) - 1) * n
    faces.append(tuple(last + k for k in range(n)))
    return verts, faces


def pillar(x, y, z0, z1, r, tip, n=8):
    """A support: a wider foot on the bed, a post, and a point that just touches the sheet.
    (verts, faces) or None if there's no room."""
    if z1 - z0 < 4 * r:
        return None
    foot = min(r * 0.6, (z1 - z0) * 0.1)
    rings = [(2.0 * r, z0), (2.0 * r, z0 + foot), (r, z0 + 2 * foot), (r, z1 - 3 * r), (tip, z1)]
    verts, faces = [], []
    for rr, z in rings:
        for k in range(n):
            a = 2 * math.pi * k / n
            verts.append((x + rr * math.cos(a), y + rr * math.sin(a), z))
    for i in range(len(rings) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(range(n - 1, -1, -1)))
    last = (len(rings) - 1) * n
    faces.append(tuple(last + k for k in range(n)))
    return verts, faces


def note(st, text):
    st.last_note = text
    print("Wagon Sheet:", text)


def drape(context):
    """Drops the sheet, lets it settle, pulls it tight, ropes it and makes it printable.
    Returns '' or what went wrong."""
    sc = context.scene
    st = sc.ws
    srcs = sources(sc)
    if not srcs:
        return "There's nothing to drape the sheet over."
    if context.object is not None and context.object.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    clear_results(sc)
    for o in srcs:
        o.hide_viewport = False
        o.hide_set(False)
    pts = world_points(srcs)
    zmin, zmax = float(pts[:, 2].min()), float(pts[:, 2].max())
    cx, cy, u, w, hu, hw = footprint(pts)
    scale = float(st.scale or scale_studio()["scale"])
    thick = printed_to_real(st.thick, scale)
    wagon = None
    if st.wagon:
        # the wagon's sides and ends: the inside is the floor the load is on, the outside as set
        if st.fr_ok:
            cx, cy = st.fr_cx, st.fr_cy
            u = np.array([st.fr_ux, st.fr_uy], dtype=float)
            u = u / (np.linalg.norm(u) or 1.0)
            w = np.array([-u[1], u[0]])
            in_l, in_w, z0 = st.fr_in_l, st.fr_in_w, st.fr_z0
        else:
            in_l, in_w, z0 = 2 * hu, 2 * hw, zmin
        wall = max(0.04, (hu + hw) * 0.02)
        out_l = max(st.wag_out_l * K, in_l + 2 * wall)
        out_w = max(st.wag_out_w * K, in_w + 2 * wall)
        top_z, bot_z = z0 + st.wag_h * K, z0 - st.wag_below * K
        wv, wf = [], []
        for (L_, W_) in ((out_l, out_w), (in_l, in_w)):
            for z in (bot_z, top_z):
                for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    wv.append((cx + u[0] * a * L_ / 2 + w[0] * b * W_ / 2, cy + u[1] * a * L_ / 2 + w[1] * b * W_ / 2, z))
        # 0-3 outside bottom, 4-7 outside top, 8-11 inside bottom, 12-15 inside top
        for i in range(4):
            j = (i + 1) % 4
            wf.append((i, j, 4 + j, 4 + i))                  # outside
            wf.append((8 + j, 8 + i, 12 + i, 12 + j))        # inside
            wf.append((4 + i, 4 + j, 12 + j, 12 + i))        # top
            wf.append((j, i, 8 + i, 8 + j))                  # bottom
        wagon = make_object("Wagon sides (for the sheet)", make_mesh("Wagon sides (for the sheet)", wv, wf))
        wagon["ws_result"] = "wagon"
        wagon.display_type = 'WIRE'
        hu, hw = out_l / 2, out_w / 2
        zmax = max(zmax, top_z)
        zmin = bot_z
    # ---- the sheet: a flat grid above the load, the load's way round
    oh = st.overhang * K
    spacing = max(st.fold * K, 0.005)
    au, aw = hu + oh, hw + oh
    nu = max(4, int(math.ceil(2 * au / spacing)))
    nw = max(4, int(math.ceil(2 * aw / spacing)))
    if (nu + 1) * (nw + 1) > MAX_SHEET_POINTS:
        f = math.sqrt((nu + 1) * (nw + 1) / MAX_SHEET_POINTS)
        nu, nw = max(4, int(nu / f)), max(4, int(nw / f))
    z_drop = zmax + st.drop * K
    verts = []
    for i in range(nu + 1):
        a = -au + 2 * au * i / nu
        for j in range(nw + 1):
            b = -aw + 2 * aw * j / nw
            verts.append((cx + u[0] * a + w[0] * b, cy + u[1] * a + w[1] * b, z_drop))
    faces = [(i * (nw + 1) + j, (i + 1) * (nw + 1) + j, (i + 1) * (nw + 1) + j + 1, i * (nw + 1) + j + 1)
             for i in range(nu) for j in range(nw)]
    sheet = make_object("Tarpaulin sheet", make_mesh("Tarpaulin sheet", verts, faces))
    sheet["ws_result"] = "sheet"
    # ---- what it lands on
    cell = 2 * au / nu
    temp = []
    # the sheet lands on a simpler copy of the load: small gaps and hollows (a drum's lid, the
    # gaps between barrels) filled in, as a real sheet would never get into them
    pverts, pfaces = [], []
    for o in srcs + ([wagon] if wagon else []):
        mw = o.matrix_world
        off = len(pverts)
        pverts += [tuple(mw @ v.co) for v in o.data.vertices]
        pfaces += [tuple(off + i for i in p.vertices) for p in o.data.polygons]
    proxy = make_object("Load shape (for the sheet)", make_mesh("Load shape (for the sheet)", pverts, pfaces))
    rm = proxy.modifiers.new("Simpler", 'REMESH')
    rm.mode = 'VOXEL'
    span = float(max(2 * hu, 2 * hw, zmax - zmin))
    rm.voxel_size = max(cell * 0.5, span / 300.0, 0.005)
    rm.adaptivity = 0.0
    bake_modifiers(proxy)
    proxy.modifiers.new("Collision", 'COLLISION')
    proxy.collision.thickness_outer = max(0.004, cell * 0.2)
    proxy.collision.cloth_friction = 2.0
    temp.append(proxy)
    for o in srcs:
        o.hide_viewport = True
    if st.floor:
        R = max(au, aw) * 3
        fl = make_object("Floor (for the sheet)", make_mesh("Floor (for the sheet)",
                         [(cx - R, cy - R, zmin), (cx + R, cy - R, zmin), (cx + R, cy + R, zmin),
                          (cx - R, cy + R, zmin)], [(0, 1, 2, 3)]))
        fl.modifiers.new("Collision", 'COLLISION')
        fl.collision.thickness_outer = max(0.004, cell * 0.2)
        fl.collision.cloth_friction = 10.0
        temp.append(fl)
    tension, bending, mass, air = STIFF.get(st.stiff, STIFF['medium'])
    cl = sheet.modifiers.new("Cloth", 'CLOTH')
    cs = cl.settings
    cs.quality = int(st.quality)
    cs.mass = mass
    cs.air_damping = air
    for attr in ('tension_stiffness', 'compression_stiffness', 'shear_stiffness'):
        setattr(cs, attr, tension)
    cs.bending_stiffness = bending
    cc = cl.collision_settings
    cc.use_collision = True
    cc.collision_quality = 3
    cc.distance_min = max(0.003, cell * 0.15)
    cc.use_self_collision = bool(st.self_coll)
    try:
        cc.self_distance_min = max(0.003, cell * 0.15)
    except Exception:
        pass
    frames = max(10, int(st.frames))
    cl.point_cache.frame_start = 1
    cl.point_cache.frame_end = frames
    sc.frame_start = 1
    sc.frame_end = max(sc.frame_end, frames)
    print("Wagon Sheet: letting the sheet fall (%d x %d points, %d frames)..." % (nu + 1, nw + 1, frames))
    import time as _t
    _t0 = _t.time()
    last = None
    still = 0
    n_pts = len(sheet.data.vertices)
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if f >= 12 and f % 3 == 0:                     # stop as soon as it has settled
            ev = sheet.evaluated_get(context.evaluated_depsgraph_get()).data
            co = np.empty(n_pts * 3, dtype=np.float32)
            ev.vertices.foreach_get("co", co)
            if last is not None:
                d = np.linalg.norm((co - last).reshape(-1, 3), axis=1)
                move = float(np.percentile(d, 95))             # most of it, not a corner flapping on the floor
                if os.environ.get("WS_DEBUG"):
                    print("frame %d move %.4f" % (f, move))
                still = still + 1 if move < max(cell * 0.15, 0.004) else 0
                if still >= 2:
                    print("Wagon Sheet: settled at frame %d" % f)
                    break
            last = co
        if os.environ.get("WS_DEBUG") and f % 5 == 0:
            ev = sheet.evaluated_get(context.evaluated_depsgraph_get()).data
            zs = [v.co.z for v in ev.vertices]
            xs = [v.co.x for v in ev.vertices]
            print("frame %d: z %.2f..%.2f  x %.2f..%.2f" % (f, min(zs), max(zs), min(xs), max(xs)))
    bake_modifiers(sheet)
    print("Wagon Sheet: settled in %.1f s" % (_t.time() - _t0))
    if os.environ.get("WS_DEBUG"):
        zs = [v.co.z for v in sheet.data.vertices]
        print("baked: z %.2f..%.2f" % (min(zs), max(zs)))
    sc.frame_set(1)
    for o in srcs:
        o.hide_viewport = False
    tree = bvh_of([proxy])
    for o in temp:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    # ---- pull it in tight (the ends as tight as asked), then smooth it out, never into the load
    bm = bmesh.new()
    bm.from_mesh(sheet.data)
    for _ in range(int(st.smooth) // 2):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    gap = max(thick * 0.3, 0.002)
    tight = st.tight / 100.0
    tight_end = max(tight, st.tight_ends / 100.0)
    if tree is not None and (tight > 0 or tight_end > 0):
        end_from = hu - cell
        for v in bm.verts:
            a = (v.co.x - cx) * u[0] + (v.co.y - cy) * u[1]
            t = tight_end if abs(a) > end_from else tight
            if t <= 0:
                continue
            loc, nrm, _i, _d = tree.find_nearest(v.co)
            if loc is None:
                continue
            new = v.co.lerp(loc + nrm * gap, t)
            new.z = max(new.z, zmin)
            v.co = new
    if tree is not None:
        reach = max(cell * 2.0, gap * 4)
        for _ in range(max(2, int(st.smooth))):
            bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
            for v in bm.verts:                         # anything smoothed into the load goes back out
                loc, nrm, _i, d = tree.find_nearest(v.co)
                if loc is None or d > reach:
                    continue
                if (v.co - loc).dot(nrm) < gap:
                    v.co = loc + nrm * gap
                if v.co.z < zmin:
                    v.co.z = zmin
    if st.trim > 0:
        cut = zmin + st.trim * K
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6,
                               plane_co=(0, 0, cut), plane_no=(0, 0, 1), clear_inner=True)
    bm.normal_update()
    up = sum(f.normal.z for f in bm.faces)
    if up < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(sheet.data)
    bm.free()
    sheet.data.update()
    if st.subdiv:                                      # smoother folds: every face split in four
        sd = sheet.modifiers.new("Smoother", 'SUBSURF')
        sd.levels = 1
        sd.render_levels = 1
        bake_modifiers(sheet)
        for v in sheet.data.vertices:
            if v.co.z < zmin:
                v.co.z = zmin
    thin_tree = bvh_of([sheet])
    # ---- ropes over it
    rope_ob = None
    if st.ropes > 0 and thin_tree is not None:
        rr = printed_to_real(st.rope_d, scale) / 2.0
        U = Vector((u[0], u[1], 0.0))
        Wv = Vector((w[0], w[1], 0.0))
        Z = Vector((0.0, 0.0, 1.0))
        Rbig = (hu + hw + (zmax - zmin)) * 3 + 1.0
        rv, rf = [], []
        zc = (zmin + zmax) / 2.0
        jump = max(cell * 4, rr * 20)
        for k in range(int(st.ropes)):
            s = -hu + 2 * hu * (k + 0.5) / int(st.ropes)
            c0 = Vector((cx, cy, zc)) + U * s
            lines, line = [], []
            for a in range(-60, 241, 3):
                d = Wv * math.cos(math.radians(a)) + Z * math.sin(math.radians(a))
                # from outside in, only as far as the middle - so a rope never crosses under the load
                loc, nrm, _i, _d = thin_tree.ray_cast(c0 + d * Rbig, -d, Rbig)
                if loc is None or nrm.dot(d) < 0.15:       # missed, or hit the inside of the sheet
                    if len(line) >= 2:
                        lines.append(line)
                    line = []
                    continue
                p = loc + nrm * (thick + rr * 0.7)
                if p.z < zmin + rr:
                    continue
                if line and (p - line[-1]).length < rr * 1.5:
                    continue
                if line and (p - line[-1]).length > jump:     # a gap: start a new piece of rope
                    if len(line) >= 2:
                        lines.append(line)
                    line = []
                line.append(p)
            if len(line) >= 2:
                lines.append(line)
            if lines:                                      # the longest piece is the rope over the top
                best = max(lines, key=len)
                tv, tf = tube_mesh([tuple(p) for p in best], rr)
                off = len(rv)
                rv += tv
                rf += [tuple(i + off for i in f) for f in tf]
        if rf:
            rope_ob = make_object("Tarpaulin ropes", make_mesh("Tarpaulin ropes", rv, rf))
            rope_ob["ws_result"] = "ropes"
            for p in rope_ob.data.polygons:
                p.use_smooth = True
            give_material(rope_ob, material("Wagon sheet rope", (196, 184, 150)))
    # ---- thick enough to print
    so = sheet.modifiers.new("Thickness", 'SOLIDIFY')
    so.thickness = thick
    so.offset = 1.0
    so.use_even_offset = False
    so.use_rim = True
    bake_modifiers(sheet)
    for v in sheet.data.vertices:                      # nothing below the floor
        if v.co.z < zmin:
            v.co.z = zmin
    for p in sheet.data.polygons:
        p.use_smooth = True
    give_material(sheet, material("Wagon sheet", SHEET_RGB.get(st.sheet_col, SHEET_RGB['black'])))
    thick_tree = bvh_of([sheet])
    # ---- what goes under it for printing
    under = st.under
    made = "sheet"
    if under == 'supports' and thick_tree is not None:
        gapm = max(printed_to_real(st.sup_gap, scale), cell)
        pr = printed_to_real(st.sup_d, scale) / 2.0
        tip = max(pr * 0.35, printed_to_real(0.25, scale))
        sv, sf = [], []
        n_sup = 0
        n_a = int(hu / gapm) + 2
        n_b = int(hw / gapm) + 2
        Rr = max(hu, hw) + st.overhang * K
        for i in range(-n_a - int(st.overhang * K / gapm) - 1, n_a + int(st.overhang * K / gapm) + 2):
            for j in range(-n_b - int(st.overhang * K / gapm) - 1, n_b + int(st.overhang * K / gapm) + 2):
                x = cx + u[0] * i * gapm + w[0] * j * gapm
                y = cy + u[1] * i * gapm + w[1] * j * gapm
                if abs(i * gapm) > Rr + gapm or abs(j * gapm) > Rr + gapm:
                    continue
                loc, nrm, _i, _d = thick_tree.ray_cast(Vector((x, y, zmin - 0.001)), Vector((0, 0, 1)), 1e6)
                if loc is None or nrm.z > -0.5:
                    continue                         # nothing above, or not hanging over
                pl = pillar(x, y, zmin, loc.z + thick * 0.15, pr, tip)
                if pl:
                    n_sup += 1
                    off = len(sv)
                    sv += pl[0]
                    sf += [tuple(i_ + off for i_ in f) for f in pl[1]]
        if sf:
            sup = make_object("Supports (for printing)", make_mesh("Supports (for printing)", sv, sf))
            sup["ws_result"] = "supports"
            give_material(sup, material("Wagon sheet supports", (230, 140, 40)))
            made = "sheet with %d supports" % n_sup
    elif under == 'solid':
        made = make_solid(context, srcs, sheet, rope_ob, thin_tree, zmin, thick, cell, cx, cy, u, w, hu, hw)
    st.k_cell = cell
    sel = [o for o in results(sc)]
    for o in sc.objects:
        o.select_set(o in sel)
    if sel:
        context.view_layer.objects.active = sel[0]
    n = len(sheet.data.polygons)
    note(st, "Draped: %s, %d faces. Change the settings and Drape again, or Send to my printer." % (made, n))
    return ""


def make_solid(context, srcs, sheet, rope_ob, thin_tree, zmin, thick, cell, cx, cy, u, w, hu, hw):
    """The sheet and the load (and the space under the sheet) made into one solid, for printing in
    one piece: everything joined and remeshed."""
    parts = [sheet] + ([rope_ob] if rope_ob else []) + list(srcs)
    verts, faces = [], []
    for o in parts:
        mw = o.matrix_world
        off = len(verts)
        verts += [tuple(mw @ v.co) for v in o.data.vertices]
        faces += [tuple(off + i for i in p.vertices) for p in o.data.polygons]
    # fill under the top of the sheet, column by column, so no air is left in it
    step = max(cell, thick * 2)
    hb = step * 0.55
    oh = context.scene.ws.overhang * K
    na, nb = int((hu + oh) / step) + 1, int((hw + oh) / step) + 1
    for i in range(-na, na + 1):
        for j in range(-nb, nb + 1):
            x = cx + u[0] * i * step + w[0] * j * step
            y = cy + u[1] * i * step + w[1] * j * step
            loc, _n, _i, _d = thin_tree.ray_cast(Vector((x, y, zmin + 1000.0)), Vector((0, 0, -1)), 2000.0)
            if loc is None or loc.z < zmin + thick * 3:
                continue
            ztop = loc.z - thick * 0.3
            off = len(verts)
            for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                verts.append((x + (u[0] * a + w[0] * b) * hb, y + (u[1] * a + w[1] * b) * hb, zmin))
            for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                verts.append((x + (u[0] * a + w[0] * b) * hb, y + (u[1] * a + w[1] * b) * hb, ztop))
            faces += [(off + 3, off + 2, off + 1, off + 0), (off + 4, off + 5, off + 6, off + 7),
                      (off + 0, off + 1, off + 5, off + 4), (off + 1, off + 2, off + 6, off + 5),
                      (off + 2, off + 3, off + 7, off + 6), (off + 3, off + 0, off + 4, off + 7)]
    ob = make_object("Sheet and load in one (for printing)", make_mesh("Sheet and load in one", verts, faces))
    ob["ws_result"] = "solid"
    size = max(2 * (hu + oh), 2 * (hw + oh))
    rm = ob.modifiers.new("Join into one", 'REMESH')
    rm.mode = 'VOXEL'
    rm.voxel_size = max(thick * 0.5, size / 600.0)
    rm.adaptivity = 0.0
    bake_modifiers(ob)
    give_material(ob, material("Wagon sheet", SHEET_RGB.get(context.scene.ws.sheet_col, SHEET_RGB['black'])))
    for o in [sheet] + ([rope_ob] if rope_ob else []):
        o.hide_set(True)
    for o in srcs:
        o.hide_set(True)
    return "the sheet and load in one solid piece (%d faces)" % len(ob.data.polygons)


# ---------------------------------------------------------------- out to the printer / IngeTrazo
def print_objects(scene):
    st = scene.ws
    if st.under == 'solid' and result(scene, 'solid'):
        return [result(scene, 'solid')]
    return [o for o in (result(scene, 'sheet'), result(scene, 'ropes'), result(scene, 'supports')) if o]


def triangles(obs):
    tris = []
    for ob in obs:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(ob.matrix_world)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        tris += [[tuple(v.co) for v in f.verts] for f in bm.faces]
        bm.free()
    return np.array(tris, dtype=np.float64).reshape(-1, 3, 3)


def write_stl(path, tris):
    """Binary STL (mm)."""
    t = tris.astype(np.float32)
    nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    ln = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = (nrm / np.where(ln > 0, ln, 1)).astype(np.float32)
    rec = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = nrm, t
    with open(path, "wb") as f:
        f.write(b"Eddy's Model Works - Wagon Sheet".ljust(80, b" "))
        f.write(np.uint32(len(t)).tobytes())
        f.write(rec.tobytes())


def print_sheet(context):
    """Saves the sheet at Scale Studio's scale, sitting on the bed as it lies on the load, and opens
    it in the printer's slicer. Returns (message, warning)."""
    import subprocess
    st = context.scene.ws
    obs = print_objects(context.scene)
    if not obs:
        return "Nothing to print yet - Drape the sheet first", True
    ss = scale_studio()
    scale = float(st.scale or ss["scale"])
    slicer, bed = printer_setup(st.printer)
    tris = triangles(obs) * (1000.0 / scale)          # metres -> real mm -> printed mm
    lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
    tris = tris - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
    size = hi - lo
    big = ""
    if size[0] > bed[0] or size[1] > bed[1] or size[2] > bed[2]:
        if size[1] <= bed[0] and size[0] <= bed[1] and size[2] <= bed[2]:
            tris = tris[..., [1, 0, 2]] * np.array([1, -1, 1])
        else:
            big = " It's bigger than the bed (%.0f x %.0f x %.0f mm)." % tuple(size)
    folder = ss["folder"]
    os.makedirs(folder, exist_ok=True)
    label = "%g" % scale
    kind = {"cover": "sheet", "supports": "sheet with supports", "solid": "sheet and load"}.get(st.under, "sheet")
    path = os.path.join(folder, "Wagon %s 1-%s.stl" % (kind, label))
    write_stl(path, tris)
    try:
        if slicer and os.path.isfile(slicer):
            subprocess.Popen([slicer, path])
            how = "opened in %s" % os.path.splitext(os.path.basename(slicer))[0]
        elif hasattr(os, "startfile"):
            os.startfile(path)
            how = "opened"
        else:
            how = "saved"
    except Exception as e:
        return "Saved, but couldn't open the slicer: %s" % e, True
    return ("%s at 1:%s, %.0f x %.0f x %.0f mm, %s (saved in %s).%s"
            % (kind.capitalize(), label, size[0], size[1], size[2], how, folder, big)), bool(big)


def write_obj(path, scene, max_faces):
    """The sheet and ropes for IngeTrazo, thinned to about max_faces in all. Returns faces sent."""
    obs = [o for o in (result(scene, 'sheet'), result(scene, 'ropes')) if o]
    total = sum(len(o.data.polygons) for o in obs) or 1
    sent = 0
    with open(path, "w") as f:
        f.write("# Eddy's Model Works - Wagon Sheet\n")
        off = 1
        for ob in obs:
            ratio = min(1.0, max_faces / float(total))
            tmp = None
            src = ob
            if ratio < 0.999 and ob.get("ws_result") == "sheet":
                dm = ob.modifiers.new("Thin", 'DECIMATE')
                dm.ratio = ratio
                me = from_evaluated(ob)
                ob.modifiers.remove(dm)
                tmp = me
            me = tmp or ob.data
            mw = ob.matrix_world
            f.write("o %s\n" % ob.name)
            f.write("".join("v %.7f %.7f %.7f\n" % tuple(mw @ v.co) for v in me.vertices))
            f.write("".join("f " + " ".join(str(i + off) for i in p.vertices) + "\n" for p in me.polygons))
            off += len(me.vertices)
            sent += len(me.polygons)
            if tmp is not None:
                bpy.data.meshes.remove(tmp)
    return sent


def keep_settings(context, save_file=True):
    """Writes the panel's settings beside the job (the plugin in IngeTrazo takes them in), and saves
    this Blender file so they are here next time it's opened."""
    st = context.scene.ws
    d = {k: getattr(st, k) for k in PANEL_KEYS}
    for k, val in list(d.items()):
        if not isinstance(val, (int, float, str, bool)):
            d[k] = str(val)
    if st.out_obj:
        try:
            with open(os.path.join(os.path.dirname(st.out_obj), SETTINGS_NAME), "w", encoding="utf-8") as f:
                json.dump(d, f, indent=1)
        except Exception as e:
            print("Wagon Sheet: settings not kept:", e)
    if save_file and bpy.data.filepath:
        try:
            bpy.ops.wm.save_mainfile()
        except Exception as e:
            print("Wagon Sheet: Blender file not saved:", e)


PANEL_KEYS = ('wagon', 'wag_out_l', 'wag_out_w', 'wag_h', 'wag_below', 'overhang', 'drop', 'tight', 'tight_ends', 'subdiv', 'stiff', 'fold', 'quality', 'frames', 'smooth', 'self_coll', 'floor', 'trim',
              'ropes', 'rope_d', 'sheet_col', 'thick', 'under', 'sup_gap', 'sup_d', 'max_faces', 'printer_kind')


# ---------------------------------------------------------------- the panel
if IN_BLENDER:
    from bpy.props import FloatProperty, IntProperty, BoolProperty, StringProperty, EnumProperty

    class WS_Settings(bpy.types.PropertyGroup):
        overhang: FloatProperty(name="A  Sheet hangs down by (mm)", default=700.0, min=0.0, max=5000.0,
                                description="How much bigger than the load the sheet is, all round (real mm)")
        drop: FloatProperty(name="B  Dropped from above the top (mm)", default=300.0, min=10.0, max=5000.0,
                            description="How high above the top of the load the sheet starts (real mm)")
        tight: IntProperty(name="C  Pull it tight (shrinkwrap %)", default=30, min=0, max=100,
                           description="0 = as it fell. 100 = pulled right in against the load")
        wagon: BoolProperty(name="Go over the wagon's sides too", default=False,
                            description="The sheet goes over the wagon's sides and ends and hangs down outside them")
        wag_out_l: FloatProperty(name="R  Wagon outside length (mm)", default=5600.0, min=500.0, max=30000.0)
        wag_out_w: FloatProperty(name="S  Wagon outside width (mm)", default=2450.0, min=300.0, max=6000.0)
        wag_h: FloatProperty(name="T  Sides above the floor (mm)", default=700.0, min=0.0, max=5000.0)
        wag_below: FloatProperty(name="U  Hangs below the floor (mm)", default=300.0, min=0.0, max=3000.0)
        fr_ok: BoolProperty(default=False)
        fr_cx: FloatProperty(default=0.0)
        fr_cy: FloatProperty(default=0.0)
        fr_z0: FloatProperty(default=0.0)
        fr_ux: FloatProperty(default=1.0)
        fr_uy: FloatProperty(default=0.0)
        fr_in_l: FloatProperty(default=0.0)
        fr_in_w: FloatProperty(default=0.0)
        tight_ends: IntProperty(name="C2 Pull the ends in tight (%)", default=80, min=0, max=100,
                                description="The ends of the sheet pulled in against the ends of the load - 100 "
                                "wraps them tight like a parcel. Never looser than C")
        subdiv: BoolProperty(name="Extra smooth (smoother folds, more faces)", default=True,
                             description="Splits every face of the sheet in four, so the folds print smooth")
        stiff: EnumProperty(name="D  Sheet", items=[("soft", "Soft (small folds)", ""), ("medium", "Tarpaulin (canvas)", ""),
                                                   ("stiff", "Stiff (big folds)", "")], default="medium",
                            description="How the sheet folds: soft cloth makes lots of small folds, a stiff sheet big ones")
        fold: FloatProperty(name="E  Fold detail (mm)", default=90.0, min=10.0, max=500.0,
                            description="How far apart the sheet's points are (real mm). Smaller gives finer "
                            "folds but takes longer")
        quality: IntProperty(name="Steps per frame (quality)", default=5, min=2, max=12,
                             description="More is steadier but slower. Raise it if the sheet goes through the load")
        frames: IntProperty(name="F  Most settle time (frames)", default=80, min=10, max=500,
                            description="How long the sheet is left to fall and settle")
        smooth: IntProperty(name="G  Smooth the folds (times)", default=6, min=0, max=20,
                            description="Smooths out small creases after it has settled")
        self_coll: BoolProperty(name="Sheet can't pass through itself (slower)", default=False,
                                description="Stops the folds going through each other - slower")
        floor: BoolProperty(name="Stop at the floor (the bottom of the load)", default=True,
                            description="The sheet lands on the floor the load stands on, instead of hanging on down")
        trim: FloatProperty(name="H  Cut it off below (mm, 0 = don't)", default=0.0, min=0.0, max=5000.0,
                            description="Cuts the sheet off level, this far above the floor (real mm)")
        ropes: IntProperty(name="J  Ropes over it", default=4, min=0, max=20,
                           description="Ropes across the sheet, from side to side, spread along it")
        rope_d: FloatProperty(name="K  Rope thickness (printed mm)", default=0.5, min=0.1, max=5.0,
                              description="How thick the ropes print")
        sheet_col: EnumProperty(name="Colour", items=[(k, k.capitalize(), "") for k in SHEET_RGB], default="black")
        printer_kind: EnumProperty(name="Printer", items=[("resin", "Resin", ""), ("fdm", "FDM (filament)", "")],
                                   default="resin")
        thick: FloatProperty(name="L  Sheet thickness (printed mm)", default=0.4, min=0.1, max=5.0,
                             description="How thick the sheet prints: about 0.3 to 0.5 for resin, 0.8 or more for FDM")
        under: EnumProperty(name="Printed as", items=[
            ("cover", "Sheet only (a cover that lifts off)", "Just the sheet - the slicer adds any supports"),
            ("supports", "Sheet with supports built in (FDM)", "Thin posts under every part that hangs over, "
                                                               "to snap off after printing"),
            ("solid", "Solid - sheet and load in one", "The sheet and the load joined into one solid piece")],
            default="cover")
        sup_gap: FloatProperty(name="M  Support spacing (printed mm)", default=4.0, min=1.0, max=20.0,
                               description="How far apart the built-in supports are")
        sup_d: FloatProperty(name="N  Support thickness (printed mm)", default=0.8, min=0.3, max=3.0,
                             description="How thick each support post is")
        max_faces: IntProperty(name="Most faces sent back (thousands)", default=150, min=5, max=2000,
                               description="What goes back to IngeTrazo is thinned to about this many faces")
        printer: EnumProperty(name="Print on", items=_printer_items,
                              description="Your printers from Scale Studio (each opens its own slicer)")
        scale: FloatProperty(default=0.0)
        k_cell: FloatProperty(default=0.0)
        out_obj: StringProperty(default="")
        last_note: StringProperty(default="")

    class WS_OT_drape(bpy.types.Operator):
        bl_idname = "eddy_ws.drape"
        bl_label = "Drape the sheet again"
        bl_description = "Drops a new sheet with these settings and lets it settle (takes a little while)"

        def execute(self, context):
            msg = drape(context)
            if msg:
                self.report({'WARNING'}, msg)
                return {'CANCELLED'}
            keep_settings(context)
            self.report({'INFO'}, context.scene.ws.last_note)
            return {'FINISHED'}

    class WS_OT_print(bpy.types.Operator):
        bl_idname = "eddy_ws.print"
        bl_label = "Send to my printer"
        bl_description = "Saves the sheet at Scale Studio's scale and opens it in the printer's slicer"

        def execute(self, context):
            if context.object is not None and context.object.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')
            msg, bad = print_sheet(context)
            context.scene.ws.last_note = msg
            self.report({'WARNING'} if bad else {'INFO'}, msg)
            keep_settings(context)
            return {'FINISHED'}

    class WS_OT_send(bpy.types.Operator):
        bl_idname = "eddy_ws.send"
        bl_label = "Send to IngeTrazo"
        bl_description = "Saves the sheet (and ropes) for 'Bring the sheet back' in IngeTrazo"

        def execute(self, context):
            st = context.scene.ws
            if not result(context.scene, 'sheet') or not st.out_obj:
                self.report({'WARNING'}, "No sheet to send - Drape it first")
                return {'CANCELLED'}
            if context.object is not None and context.object.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')
            n = write_obj(st.out_obj, context.scene, st.max_faces * 1000)
            st.last_note = "Sent %d faces - click 'Bring the sheet back' in IngeTrazo." % n
            keep_settings(context)
            self.report({'INFO'}, st.last_note)
            return {'FINISHED'}

    class WS_OT_printer_kind(bpy.types.Operator):
        bl_idname = "eddy_ws.printer_kind"
        bl_label = "Use the usual for this printer"
        bl_description = "Resin: 0.4 mm, a cover that lifts off. FDM: 0.8 mm, with supports built in"

        def execute(self, context):
            st = context.scene.ws
            if st.printer_kind == 'fdm':
                st.thick, st.under = 0.8, 'supports'
            else:
                st.thick, st.under = 0.4, 'cover'
            return {'FINISHED'}

    class WS_PT_panel(bpy.types.Panel):
        bl_label = "Wagon Sheet"
        bl_space_type = 'VIEW_3D'
        bl_region_type = 'UI'
        bl_category = "Wagon Sheet"

        def draw(self, context):
            st = context.scene.ws
            col = self.layout.column()
            col.label(text="The wagon", icon='MESH_CUBE')
            col.prop(st, "wagon")
            if st.wagon:
                for name in ("wag_out_l", "wag_out_w", "wag_h", "wag_below"):
                    col.prop(st, name)
            col.separator()
            col.label(text="The sheet", icon='MOD_CLOTH')
            for name in ("overhang", "drop", "tight", "tight_ends", "stiff", "fold", "quality", "frames", "smooth", "trim"):
                col.prop(st, name)
            col.prop(st, "subdiv")
            col.prop(st, "floor")
            col.prop(st, "self_coll")
            col.prop(st, "sheet_col")
            col.separator()
            col.label(text="Ropes", icon='CURVE_PATH')
            col.prop(st, "ropes")
            col.prop(st, "rope_d")
            col.separator()
            box = col.box()
            box.label(text="Printing (1:%g from Scale Studio)" % (st.scale or scale_studio()["scale"]),
                      icon='MOD_SOLIDIFY')
            row = box.row(align=True)
            row.prop(st, "printer_kind", text="")
            row.operator("eddy_ws.printer_kind", text="Usual settings")
            box.prop(st, "thick")
            box.prop(st, "under")
            if st.under == 'supports':
                box.prop(st, "sup_gap")
                box.prop(st, "sup_d")
            col.separator()
            col.operator("eddy_ws.drape", icon='FILE_REFRESH')
            pbox = col.box()
            pbox.prop(st, "printer")
            pbox.operator("eddy_ws.print", icon='FILE_3D')
            if st.last_note:
                for chunk in _wrap(st.last_note, 42):
                    col.label(text=chunk)

    class WS_PT_back(bpy.types.Panel):
        bl_label = "Back to IngeTrazo"
        bl_space_type = 'VIEW_3D'
        bl_region_type = 'UI'
        bl_category = "Wagon Sheet"
        bl_parent_id = "WS_PT_panel"
        bl_options = {'DEFAULT_CLOSED'}

        def draw(self, context):
            st = context.scene.ws
            col = self.layout.column()
            col.prop(st, "max_faces")
            col.operator("eddy_ws.send", icon='EXPORT')

    CLASSES = (WS_Settings, WS_OT_drape, WS_OT_print, WS_OT_send, WS_OT_printer_kind, WS_PT_panel, WS_PT_back)


def _wrap(text, n):
    out, line = [], ""
    for word in text.split():
        if len(line) + len(word) + 1 > n and line:
            out.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    if line:
        out.append(line)
    return out


def register():
    for c in CLASSES:
        try:
            bpy.utils.unregister_class(c)
        except Exception:
            pass
        bpy.utils.register_class(c)
    bpy.types.Scene.ws = bpy.props.PointerProperty(type=WS_Settings)


def view_nicely():
    try:
        for win in bpy.context.window_manager.windows:
            for area in win.screen.areas:
                if area.type == "VIEW_3D":
                    sp = area.spaces[0]
                    sp.shading.type = "SOLID"
                    sp.shading.color_type = "MATERIAL"
                    try:
                        sp.show_region_ui = True             # the N sidebar, with the panel in it
                    except Exception:
                        pass
                    with bpy.context.temp_override(window=win, area=area,
                                                   region=[r for r in area.regions if r.type == "WINDOW"][0]):
                        bpy.ops.view3d.view_selected()
    except Exception as e:
        print("view:", e)
    return None


def run(job_path):
    job = json.load(open(job_path))
    register()
    for ob in list(bpy.data.objects):                 # start from an empty scene
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene
    st = sc.ws
    s = job.get("settings") or {}
    for k in PANEL_KEYS:
        if k in s:
            try:
                setattr(st, k, s[k])
            except Exception as e:
                print("Wagon Sheet: setting %s not taken: %s" % (k, e))
    st.scale = float(job.get("scale") or 0.0)
    fr = job.get("frame")
    if isinstance(fr, dict):
        st.fr_ok = True
        st.fr_cx, st.fr_cy, st.fr_z0 = fr["cx"], fr["cy"], fr["z0"]
        st.fr_ux, st.fr_uy = fr["ux"], fr["uy"]
        st.fr_in_l, st.fr_in_w = fr["in_l"], fr["in_w"]
    st.out_obj = job.get("out_obj", "")
    coll = bpy.data.collections.get(SRC_COLL) or bpy.data.collections.new(SRC_COLL)
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)
    load_mat = material("Wagon load", (170, 150, 120))
    for o in job["objects"]:
        me = make_mesh(o["name"], o["verts"], o["faces"])
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        ob = make_object(o["name"], me, coll)
        give_material(ob, load_mat)
    msg = drape(bpy.context)
    if msg:
        print("Wagon Sheet:", msg)
    keep_settings(bpy.context, save_file=False)
    if st.out_obj:
        try:
            with open(os.path.join(os.path.dirname(st.out_obj), DONE_NAME), "w", encoding="utf-8") as f:
                json.dump({"done": True, "note": st.last_note}, f)
        except Exception as e:
            print("Wagon Sheet: couldn't say it's done:", e)
    # keep this script in the Blender file, so the panel is there when it's opened again
    try:
        src = open(__file__, encoding="utf-8").read()
        t = bpy.data.texts.get("wagon_sheet.py") or bpy.data.texts.new("wagon_sheet.py")
        t.clear()
        t.write(src)
        t.use_module = True
    except Exception as e:
        print("Wagon Sheet: script not kept in the file:", e)
    blend = job.get("out_blend")
    if not bpy.app.background:
        bpy.app.timers.register(view_nicely, first_interval=0.5)
    if blend:
        def save_later():
            try:
                bpy.ops.wm.save_as_mainfile(filepath=blend)
            except Exception as e:
                print("Wagon Sheet: Blender file not saved:", e)
            return None
        if bpy.app.background:
            save_later()
        else:
            bpy.app.timers.register(save_later, first_interval=2.0)
    print("Wagon Sheet: done")


if IN_BLENDER:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if __name__ == "__main__" and argv:
        run(argv[0])
    else:
        register()             # opened again from a saved file: just put the panel back
'''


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
# The window - laid out like the other 3D plugins: preview and key on the left, the settings
# pages on the right, presets and the buttons along the bottom
# ---------------------------------------------------------------------------
# how the sizes are typed in: real (full size) mm, or model mm at a scale
UNITS = [("real", "Real size (full size mm)"), ("80", "Model mm at 1:80 (my scale)"), ("76.2", "Model mm at OO (1:76.2)"),
         ("87", "Model mm at HO (1:87)"), ("148", "Model mm at N (1:148)"), ("160", "Model mm at N (1:160)"),
         ("120", "Model mm at TT (1:120)"), ("64", "Model mm at S (1:64)"), ("43.5", "Model mm at O (1:43.5)"),
         ("48", "Model mm at O (1:48)"), ("32", "Model mm at Gauge 1 (1:32)"), ("22.5", "Model mm at G (1:22.5)"),
         ("custom", "Model mm at my own scale")]


def units_scale(u, custom=80.0):
    """The scale the sizes are typed at (None for real size)."""
    if u in (None, "", "real"):
        return None
    try:
        return float(custom) if u == "custom" else float(u)
    except Exception:
        return None


def units_factor(u, custom=80.0):
    """What a real mm is in the sizes shown: 1 for real, 1/scale for model mm."""
    sc = units_scale(u, custom)
    return 1.0 / sc if sc else 1.0


TABS = ("Size", "Things", "Stack", "Mix", "Sheet", "Print", "Blender")

# (tab, key, label, options, tip)
COMBOS = [
    ("Things", 'drum_col', "Drum colour", DRUM_COLS, "Oil drums: one colour, or a mix."),
    ("Things", 'crate_style', "Crates", CRATE_STYLES, "Crates: planked (boards with gaps between them), with a "
                                                       "frame of battens and a brace on each side, or a plain box."),
    ("Things", 'sack_col', "Sacks", SACK_COLS, "Sacks: brown hessian, black coal sacks or white flour sacks."),
    ("Things", 'heap_kind', "Heap of", HEAPS, "Heaped loads: what it is. Coal is lumpy, sand is smooth."),
    ("Stack", 'stand', "They are", STANDS, "Barrels, drums and sacks: standing up (sacks on end, like coal sacks), or "
                                         "lying down - lengthways (along the wagon) or across it. Lying barrels and "
                                         "drums: the next layer sits in the dips."),
    ("Sheet", 'stiff', "Sheet", STIFFS, "How the sheet folds: soft cloth makes lots of small folds, a heavy "
                                        "sheet a few big ones."),
    ("Sheet", 'sheet_col', "Sheet colour", SHEET_COLS, "The sheet's colour in the model (and in Blender)."),
    ("Print", 'printer', "Printer", PRINTERS, "Resin or FDM (filament). Picking one sets the usual thickness and "
                                              "how it's printed - change them after if you like."),
    ("Print", 'under', "Print the sheet as", UNDERS, "A cover on its own (lifts off the load), with supports built "
                                                    "in under every part that hangs over (for FDM), or solid - "
                                                    "the sheet and the load in one piece."),
]

# (tab, key, label, low, high, decimals, suffix, tip)
FIELDS = [
    ("Size", 'length', "A   Load length", 300.0, 30000.0, 0, " mm",
     "How long the load is (along the wagon). With 'Fit the picked floor' ticked, the floor you pick sets it."),
    ("Size", 'width', "B   Load width", 300.0, 6000.0, 0, " mm",
     "How wide the load is (across the wagon). With 'Fit the picked floor' ticked, the floor you pick sets it."),
    ("Size", 'gap', "Gap to the wagon sides", 0.0, 500.0, 0, " mm",
     "With a floor picked: the load is kept this far in from its edges (inside the wagon sides)."),
    ("Size", 'turn', "Turn", -180.0, 180.0, 0, " deg",
     "Swings the load round. It lines up with the long side of the floor you pick (90 turns it across)."),
    ("Size", 'plate_t', "Base plate thickness", 2.0, 300.0, 0, " mm", "How thick the base plate is."),
    ("Size", 'flat_h', "How much is made flat", 5.0, 300.0, 0, " mm",
     "How far up from the bottom is made flat (30 mm full size is about 0.4 mm at 1:80) - more gives a "
     "wider, steadier stand on the bed."),
    ("Things", 'dia', "D   Across (each one)", 50.0, 3000.0, 0, " mm",
     "Barrels, drums, churns, logs and pipes: how wide each one is. Barrels: across the middle (the bulge). "
     "Logs: the thickest."),
    ("Things", 'item_h', "E   Height (each one)", 100.0, 3000.0, 0, " mm",
     "Barrels, drums and churns: how tall each one is (its length, lying down). About 870 for a barrel, 880 "
     "for a 45 gallon drum."),
    ("Things", 'bilge', "Barrel bulge", 0, 40, None, " %", "Barrels: how much narrower the ends are than the middle."),
    ("Things", 'hoop', "Hoops stand out", 0.0, 50.0, 0, " mm", "Barrels: the iron hoops. Drums: the two rolling hoops."),
    ("Things", 'dia_min', "Thinnest log", 50.0, 3000.0, 0, " mm",
     "Logs are a mix of sizes, from this to 'Across'."),
    ("Things", 'wall', "Pipe wall", 2.0, 200.0, 0, " mm", "Pipes: how thick the pipe wall is (they're hollow)."),
    ("Things", 'item_l', "F   Length (crates, sacks)", 100.0, 5000.0, 0, " mm", "Crates and sacks: how long each one is."),
    ("Things", 'item_w', "G   Width (crates, sacks)", 100.0, 5000.0, 0, " mm", "Crates and sacks: how wide each one is."),
    ("Things", 'item_d', "H   Height (crates, sacks)", 50.0, 5000.0, 0, " mm", "Crates and sacks: how tall each one is."),
    ("Things", 'plank_w', "Plank width", 50.0, 600.0, 0, " mm", "Sawn timber: how wide each plank is."),
    ("Things", 'plank_t', "Plank thickness", 10.0, 400.0, 0, " mm", "Sawn timber: how thick each plank is."),
    ("Things", 'bearer', "Bearers between layers", 0.0, 200.0, 0, " mm",
     "Sawn timber: the square sticks across between the layers (0 = none)."),
    ("Things", 'sides', "Roundness (sides)", 8, 48, None, "",
     "How many sides round things have. More is smoother, but slower in IngeTrazo."),
    ("Things", 'heap_side', "P   Heap height at the sides", 50.0, 5000.0, 0, " mm",
     "Heaped loads: how high it comes at the sides (the wagon sides' height)."),
    ("Things", 'heap_peak', "Q   Heaped up above that", 0.0, 3000.0, 0, " mm",
     "Heaped loads: how much higher the ridge along the middle is."),
    ("Things", 'lump', "Lump size", 20.0, 2000.0, 0, " mm", "Heaped loads: how big the lumps and dips are."),
    ("Things", 'heap_detail', "Heap detail", 15.0, 500.0, 0, " mm",
     "Heaped loads: how far apart the points are. Smaller is finer, but slower in IngeTrazo."),
    ("Stack", 'layers', "C   Layers", 1, 20, None, "", "How many layers, one on top of the other. Lying barrels, "
                                                       "drums, logs and pipes sit in the dips (one fewer each layer)."),
    ("Stack", 'item_gap', "Gap between them", 0.0, 500.0, 0, " mm", "How far apart they are."),
    ("Stack", 'jiggle', "Untidy", 0.0, 200.0, 0, " mm", "How far out of line each one can be (0 = all tidy)."),
    ("Stack", 'leave_out', "Leave some off the top", 0, 90, None, " %",
     "Takes some out of the top layer, so it looks part unloaded."),
    ("Stack", 'seed', "Pattern number", 1, 9999, None, "", "A different number gives a different mix of untidiness, "
                                                          "colours and sizes."),
    ("Sheet", 'wag_out_l', "R   Wagon outside length", 500.0, 30000.0, 0, " mm",
     "The wagon's length over its ends (outside). The inside is the floor the load is on."),
    ("Sheet", 'wag_out_w', "S   Wagon outside width", 300.0, 6000.0, 0, " mm",
     "The wagon's width over its sides (outside). The inside is the floor the load is on."),
    ("Sheet", 'wag_h', "T   Wagon sides, above the floor", 0.0, 5000.0, 0, " mm",
     "How high the wagon's sides and ends come above its floor."),
    ("Sheet", 'wag_below', "U   Sheet hangs below the floor", 0.0, 3000.0, 0, " mm",
     "How far below the wagon's floor the sheet can hang outside it (down over the solebars)."),
    ("Sheet", 'overhang', "J   Sheet hangs down by", 0.0, 5000.0, 0, " mm",
     "How much bigger the sheet is than the load, all round - so how far it hangs down."),
    ("Sheet", 'tight_ends', "L2  Pull the ends in tight", 0, 100, None, " %",
     "The ends of the sheet (front and back) pulled in against the ends of the load - 100 wraps them tight like "
     "a parcel, with no corners sticking out. Never looser than L."),
    ("Sheet", 'drop', "K   Dropped from above the top", 10.0, 5000.0, 0, " mm",
     "How high above the load the sheet starts before it falls."),
    ("Sheet", 'tight', "L   Pull it tight (shrinkwrap)", 0, 100, None, " %",
     "0 = as it fell. 100 = pulled right in against the load, showing the shapes under it."),
    ("Sheet", 'fold', "M   Fold detail", 10.0, 500.0, 0, " mm",
     "How far apart the sheet's points are. Smaller gives finer folds but takes Blender longer."),
    ("Sheet", 'frames', "Most settle time (frames)", 10, 500, None, "",
     "The longest the sheet is left to fall and settle - it stops sooner once it has settled."),
    ("Sheet", 'quality', "Steps per frame (quality)", 2, 12, None, "",
     "More is steadier but slower. Raise it if the sheet ever goes through the load."),
    ("Sheet", 'smooth', "Smooth the folds", 0, 20, None, " times", "Smooths out small creases after it has settled."),
    ("Sheet", 'trim', "Cut it off below", 0.0, 5000.0, 0, " mm",
     "Cuts the sheet off level, this far above the floor (0 = don't cut it)."),
    ("Sheet", 'ropes', "Ropes over it", 0, 20, None, "", "Ropes across the sheet from side to side (0 = none)."),
    ("Sheet", 'rope_d', "Rope thickness (printed mm)", 0.1, 5.0, 2, " mm", "How thick the ropes print."),
    ("Print", 'thick', "Sheet thickness (printed mm)", 0.1, 5.0, 2, " mm",
     "How thick the sheet prints, in printed mm: about 0.3 to 0.5 for resin, 0.8 or more for FDM."),
    ("Print", 'sup_gap', "Support spacing (printed mm)", 1.0, 20.0, 1, " mm", "FDM supports: how far apart they are."),
    ("Print", 'sup_d', "Support thickness (printed mm)", 0.3, 3.0, 2, " mm", "FDM supports: how thick each post is."),
    ("Print", 'max_faces', "Most faces brought back", 5, 2000, None, " thousand",
     "What comes back into IngeTrazo is thinned to about this many faces (the printer gets full detail)."),
]

# the sizes that change with Sizes in (real or model mm); the printed mm ones never do
LENGTH_KEYS = [f[1] for f in FIELDS if f[6] == " mm" and "printed" not in f[2]]

# (tab, key, label, tip)
CHECKS = [
    ("Size", 'use_face', "Fit the picked floor (select the wagon floor first)",
     "With a flat face selected (the wagon's floor), the load fills it. Untick to use A and B instead."),
    ("Size", 'plate', "Base plate under the load", "A plate under the whole load, so it all prints as one piece."),
    ("Size", 'one_piece', "Print the whole load as one piece",
     "Ticked: 3D Scale Studio prints the load as one piece. Unticked: every barrel, sack... is its own piece."),
    ("Size", 'colour', "Colour it", "Paints each part its own colour (wood, iron hoops, coal...)."),
    ("Size", 'flat', "Flat underneath, for FDM printing",
     "Every barrel, drum, log, pipe, sack... gets a flat underneath to stand on, so it prints on its own on an "
     "FDM printer without supports. Things already flat underneath are left as they are."),
    ("Stack", 'stagger', "Pack round ones tight (each row half along)",
     "Standing barrels, drums and churns: every other row moved half along, so more fit."),
    ("Sheet", 'auto_size', "Size the sheet to fit what it goes over (works out J, K and M)",
     "The sheet's size, how high it drops from and its fold detail are worked out from the size of what it goes "
     "over - a signal head or a whole wagon load alike. Untick to set J, K and M yourself."),
    ("Sheet", 'wagon', "Go over the wagon's sides too (sizes R, S, T, U)",
     "The sheet goes over the load and the wagon's sides and ends, and hangs down outside them, as on the real "
     "thing. The wagon is only used for draping - your own wagon stays as it is."),
    ("Sheet", 'floor', "Stop at the floor (the bottom of the load)",
     "The sheet lands on the floor the load stands on, instead of hanging on down."),
    ("Sheet", 'subdiv', "Extra smooth (smoother folds, more faces)",
     "Splits every face of the sheet in four, so the folds come out smooth when printed."),
    ("Sheet", 'self_coll', "Sheet can't pass through itself (slower)",
     "Stops folds going through each other. Slower - only needed for a very loose sheet."),
]

INFO = ("<b>Loads</b>: pick what the load is at the top. Select the wagon's floor (a flat face) and click "
        "<b>Build the load</b>: it fills the floor, lined up with its long side. Nothing selected: it goes at the "
        "origin, A long and B wide (Size page).<br><br>"
        "<b>The sheet needs Blender</b> (free, from blender.org) installed on your computer. Click "
        "<b>Drape a sheet over it</b>: the load you've just built (or whatever you select) goes to Blender, which "
        "drops the sheet on it and lets it fall and fold like real cloth, pulls it tight as much as you set, and "
        "puts the ropes over it. Every setting is on the Sheet and Print pages here; Blender's <b>Wagon Sheet</b> "
        "panel (N key) has them too, to fine tune and Drape again.<br><br>"
        "<b>Mixed loads</b>: pick Mixed load, then on the Mix page pick a preset for each section and how much "
        "of the length it takes. Make your own presets for the sections (Save as...) and they're in the list.<br><br>"
        "<b>Printing the sheet</b>: click <b>Send to my printer</b> in Blender's panel - full detail, at Scale "
        "Studio's scale, straight into your slicer. Resin: a thin cover that lifts off. FDM: thicker, with supports "
        "built in under it (snap them off). Solid: the sheet and the load in one piece.<br>"
        "To see it in the model, click <b>Send to IngeTrazo</b> in Blender, then <b>Bring the sheet back</b> "
        "here.<br><br>Sizes are real-world mm (the printed mm say so) - Scale Studio takes it down to your scale. "
        "The letters by the sizes are on the Key page.")

EDDY_TIPS = {
    "build the load": "Builds the load on the selected floor (or at the origin): one group, every part coloured.",
    "drape a sheet over it (blender)...": "Needs Blender installed. Sends the load you've just built (or what's "
                                           "selected) to Blender, which drops the sheet on it.",
    "bring the sheet back": "Puts the sheet sent from Blender into the model, where it was draped.",
    "find it": "Looks for Blender in the usual places (the newest version first).",
    "choose...": "Pick it yourself.",
    "keep blender's file": "Saves Blender's own file beside the sheet, so you can open it again later and carry "
                           "on.",
    "info": "Shows how to use it.",
    "open at the last page used": "Ticked, the window opens at the page you had open last time.",
}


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
    safe = "".join(ch for ch in name if ch not in '\\/:*?"<>|').strip() or "My load"
    with open(os.path.join(PRESETS_DIR, safe + ".json"), "w", encoding="utf-8") as f:
        json.dump({k: val for k, val in values.items() if not k.startswith('_')}, f, indent=1)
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


def preview_faces(items, v):
    """[(outline, holes, colour, piece, layer)] for the preview, in the preview's own way round
    (x across the screen, y up)."""
    def turn(p):
        return (p[0], p[2], -p[1])
    faces = []
    L, W = float(v['length']), float(v['width'])
    g = float(v.get('gap', 0.0)) if v.get('use_face') else 0.0
    floor = box(-L / 2 - g - 60, L / 2 + g + 60, -W / 2 - g - 60, W / 2 + g + 60, -60.0, 0.0)
    faces.extend(([turn(q) for q in o], [[turn(q) for q in h] for h in hs], (196, 190, 178), -1, 0)
                 for o, hs in floor)
    if v.get('wagon'):                                 # the top of the wagon's sides, to show where it goes
        il, iw = L + 2 * g, W + 2 * g
        ol, ow = max(float(v['wag_out_l']), il + 40), max(float(v['wag_out_w']), iw + 40)
        th = float(v['wag_h'])
        rim = prism(rect(-ol / 2, ol / 2, -ow / 2, ow / 2), [rect(-il / 2, il / 2, -iw / 2, iw / 2)],
                    th - 60.0, th) if th > 60 else None
        posts = [box(sx * ol / 2 - (80 if sx > 0 else 0), sx * ol / 2 + (0 if sx > 0 else 80),
                     sy * ow / 2 - (80 if sy > 0 else 0), sy * ow / 2 + (0 if sy > 0 else 80), 0.0, th)
                 for sx in (-1, 1) for sy in (-1, 1)] if th > 0 else []
        for so in [rim] + posts:
            if so:
                faces.extend(([turn(q) for q in o], [[turn(q) for q in h] for h in hs], COL['wagon'], 10 ** 6, 0)
                             for o, hs in so)
    for pi, (_nm, parts) in enumerate(items):
        for li, (_pn, rgb, so) in enumerate(parts):
            for o, hs in so or []:
                faces.append(([turn(q) for q in o], [[turn(q) for q in h] for h in hs], rgb, pi, li))
    return faces


def paint_order(faces, tr):
    """The faces facing us, turned by tr, in the order to paint them (far first)."""
    items = []
    for o, hs, col, pi, li in faces:
        to = [tr(q) for q in o]
        n = _newell(to)
        if n[2] < -1e-6:
            continue
        th = [[tr(q) for q in h] for h in hs]
        depth = sum(q[2] for q in to) / len(to)
        items.append([pi >= 0, depth, to, th, col, n])     # the floor always goes on first
    items.sort(key=lambda t: (t[0], t[1]))
    return [it[1:] for it in items]


class LoadPreview(QWidget):
    """The load as it will be built, turned a little so you see it in 3D."""

    def __init__(self):
        super().__init__()
        self.v = dict(DEFAULTS)
        self.view = '3d'
        self.setMinimumSize(360, 360)
        self._key = None
        self._faces = []
        self._rep = None

    def set_values(self, v):
        self.v = dict(v)
        self.update()

    def _build(self):
        key = json.dumps({k: val for k, val in self.v.items() if k in DEFAULTS and k not in SHEET_KEYS},
                         sort_keys=True, default=str)
        if key == self._key:
            return
        self._key = key
        items, rep = load_parts(self.v, preview=True)
        self._faces = preview_faces(items, self.v)
        self._rep = rep

    def paintEvent(self, _e):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPainterPath, QPolygonF
        from PySide6.QtCore import QPointF
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(222, 228, 232))
        try:
            self._build()
        except Exception as e:
            p.drawText(10, 20, "(%s)" % e)
            return
        if not self._faces:
            return
        yaw, pitch = {'3d': (-30.0, 28.0), 'side': (0.0, 0.0), 'end': (-90.0, 0.0),
                      'top': (0.0, 89.0)}.get(self.view, (-30.0, 28.0))
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

        def tr(q):
            x, y, z = q
            x1, z1 = x * cy + z * sy, -x * sy + z * cy
            y2, z2 = y * cp - z1 * sp, y * sp + z1 * cp
            return (x1, y2, z2)
        light = v_norm((0.4, 0.7, 0.6))
        items = paint_order(self._faces, tr)
        xs = [q[0] for it in items for q in it[1]]
        ys = [q[1] for it in items for q in it[1]]
        if not xs:
            return
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        m = 14
        sc = min((self.width() - 2 * m) / max(1.0, x1 - x0), (self.height() - 2 * m - 20) / max(1.0, y1 - y0))
        ox = self.width() / 2 - (x0 + x1) / 2 * sc
        oy = self.height() / 2 + (y0 + y1) / 2 * sc - 6
        for depth, to, th, col, n in items:
            k = 0.55 + 0.45 * max(0.0, v_dot(n, light))
            c = QColor(int(min(255, col[0] * k)), int(min(255, col[1] * k)), int(min(255, col[2] * k)))
            p.setPen(QPen(c.darker(115), 0.4))
            p.setBrush(c)
            path = QPainterPath()
            path.setFillRule(Qt.FillRule.OddEvenFill)
            path.addPolygon(QPolygonF([QPointF(ox + q[0] * sc, oy - q[1] * sc) for q in to]))
            path.closeSubpath()
            for h in th:
                path.addPolygon(QPolygonF([QPointF(ox + q[0] * sc, oy - q[1] * sc) for q in h]))
                path.closeSubpath()
            p.drawPath(path)
        rep = self._rep or {}
        f = QFont()
        f.setPointSize(8)
        p.setFont(f)
        p.setPen(QColor(50, 50, 50))
        txt = "%d %s, %.2f m high  -  the sheet is draped in Blender" % (rep.get('count', 0), {"sawn timber": "planks", "mixed load": "things in a mixed load"}.get(rep.get('what', ''), rep.get('what', '')),
                                                                        rep.get('height', 0.0) / 1000.0)
        if self.v.get('kind') == 'heap':
            txt = "Heaped load, %.2f m high  -  the sheet is draped in Blender" % (rep.get('height', 0.0) / 1000.0)
        p.drawText(8, self.height() - 6, txt)


class LoadKey(QWidget):
    """What each lettered size is."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(360, 360)

    def paintEvent(self, _e):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPainterPath
        from PySide6.QtCore import QRectF, QPointF
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 250, 247))
        W, H = self.width(), self.height()
        blue = QColor(30, 60, 160)
        f = QFont()
        f.setBold(True)
        f.setPointSize(9)

        def lab(x, y, t):
            p.setPen(blue)
            p.setFont(f)
            p.drawText(QPointF(x, y), t)

        def dim(x0, y0, x1, y1):
            p.setPen(QPen(blue, 1))
            p.drawLine(QPointF(x0, y0), QPointF(x1, y1))
        # the floor from above, with A and B
        fx, fy, fw, fh = W * 0.06, H * 0.05, W * 0.40, H * 0.17
        p.setPen(QPen(QColor(90, 80, 60), 1))
        p.setBrush(QColor(206, 196, 176))
        p.drawRect(QRectF(fx, fy, fw, fh))
        p.setBrush(QColor(150, 105, 62))
        for i in range(5):
            for j in range(2):
                p.drawEllipse(QRectF(fx + 6 + i * (fw - 12) / 5, fy + 6 + j * (fh - 12) / 2, (fw - 12) / 5 - 3,
                                     (fh - 12) / 2 - 3))
        dim(fx, fy + fh + 8, fx + fw, fy + fh + 8)
        lab(fx + fw / 2 - 4, fy + fh + 22, "A")
        dim(fx + fw + 8, fy, fx + fw + 8, fy + fh)
        lab(fx + fw + 12, fy + fh / 2 + 4, "B")
        # a barrel: D and E
        bx, by, bw, bh = W * 0.66, H * 0.04, W * 0.13, H * 0.20
        path = QPainterPath()
        path.moveTo(bx + bw * 0.12, by)
        path.quadTo(bx - bw * 0.05, by + bh / 2, bx + bw * 0.12, by + bh)
        path.lineTo(bx + bw * 0.88, by + bh)
        path.quadTo(bx + bw * 1.05, by + bh / 2, bx + bw * 0.88, by)
        path.closeSubpath()
        p.setPen(QPen(QColor(80, 60, 40), 1))
        p.setBrush(QColor(150, 105, 62))
        p.drawPath(path)
        p.setBrush(QColor(40, 40, 42))
        for fr in (0.1, 0.3, 0.7, 0.9):
            p.drawRect(QRectF(bx + bw * 0.02, by + bh * fr - 2, bw * 0.96, 4))
        dim(bx - 2, by + bh + 8, bx + bw + 2, by + bh + 8)
        lab(bx + bw / 2 - 4, by + bh + 22, "D")
        dim(bx + bw + 10, by, bx + bw + 10, by + bh)
        lab(bx + bw + 14, by + bh / 2 + 4, "E")
        # a crate: F, G, H
        cx, cy0 = W * 0.08, H * 0.47
        cw, ch, cd = W * 0.22, H * 0.13, W * 0.08
        p.setPen(QPen(QColor(90, 70, 40), 1))
        p.setBrush(QColor(198, 166, 114))
        p.drawRect(QRectF(cx, cy0 + cd * 0.5, cw, ch))
        p.setBrush(QColor(178, 146, 96))
        p.drawPolygon([QPointF(cx, cy0 + cd * 0.5), QPointF(cx + cd, cy0), QPointF(cx + cw + cd, cy0),
                       QPointF(cx + cw, cy0 + cd * 0.5)])
        p.drawPolygon([QPointF(cx + cw, cy0 + cd * 0.5), QPointF(cx + cw + cd, cy0), QPointF(cx + cw + cd, cy0 + ch),
                       QPointF(cx + cw, cy0 + ch + cd * 0.5)])
        dim(cx, cy0 + ch + cd * 0.5 + 8, cx + cw, cy0 + ch + cd * 0.5 + 8)
        lab(cx + cw / 2 - 4, cy0 + ch + cd * 0.5 + 22, "F")
        lab(cx + cw + cd * 0.6 + 6, cy0 + ch + 14, "G")
        dim(cx - 8, cy0 + cd * 0.5, cx - 8, cy0 + ch + cd * 0.5)
        lab(cx - 20, cy0 + ch / 2 + cd * 0.5 + 4, "H")
        # layers: C
        lx, ly, r = W * 0.62, H * 0.64, H * 0.035
        p.setPen(QPen(QColor(60, 60, 60), 1))
        p.setBrush(QColor(98, 102, 108))
        for lay in range(3):
            for k in range(4 - lay):
                p.drawEllipse(QPointF(lx + (k + lay * 0.5) * 2 * r, ly - lay * 1.75 * r), r, r)
        dim(lx + 8 * r + 4, ly + r, lx + 8 * r + 4, ly - 2 * 1.75 * r - r)
        lab(lx + 8 * r + 8, ly - 1.75 * r + 4, "C")
        # a heap: P and Q
        hx, hy, hw2, hh = W * 0.08, H * 0.93, W * 0.38, H * 0.11
        p.setPen(QPen(QColor(30, 30, 30), 1))
        p.setBrush(QColor(40, 40, 42))
        path = QPainterPath()
        path.moveTo(hx, hy)
        path.lineTo(hx, hy - hh * 0.55)
        path.quadTo(hx + hw2 / 2, hy - hh * 1.6, hx + hw2, hy - hh * 0.55)
        path.lineTo(hx + hw2, hy)
        path.closeSubpath()
        p.drawPath(path)
        dim(hx - 8, hy, hx - 8, hy - hh * 0.55)
        lab(hx - 20, hy - hh * 0.25, "P")
        dim(hx + hw2 / 2, hy - hh * 0.55, hx + hw2 / 2, hy - hh * 1.08)
        lab(hx + hw2 / 2 + 4, hy - hh * 0.8, "Q")
        # the sheet: J, K, L
        sx, sy, sw, sh = W * 0.58, H * 0.93, W * 0.30, H * 0.09
        p.setPen(QPen(QColor(120, 100, 70), 1))
        p.setBrush(QColor(170, 150, 120))
        p.drawRect(QRectF(sx, sy - sh, sw, sh))
        p.setPen(QPen(QColor(20, 20, 20), 2))
        p.drawLine(QPointF(sx - 6, sy - sh * 0.35), QPointF(sx - 6, sy - sh - 4))
        p.drawLine(QPointF(sx - 6, sy - sh - 4), QPointF(sx + sw + 6, sy - sh - 4))
        p.drawLine(QPointF(sx + sw + 6, sy - sh - 4), QPointF(sx + sw + 6, sy - sh * 0.35))
        p.setPen(QPen(QColor(20, 20, 20), 1, Qt.PenStyle.DashLine))
        p.drawLine(QPointF(sx - 20, sy - sh - 30), QPointF(sx + sw + 20, sy - sh - 30))
        dim(sx + sw + 14, sy - sh - 4, sx + sw + 14, sy - sh * 0.35)
        lab(sx + sw + 18, sy - sh * 0.6, "J")
        dim(sx + sw * 0.5, sy - sh - 6, sx + sw * 0.5, sy - sh - 28)
        lab(sx + sw * 0.5 + 4, sy - sh - 12, "K")
        lab(sx + sw * 0.15, sy - sh - 8, "L")
        p.setPen(QColor(50, 50, 50))
        f2 = QFont()
        f2.setPointSize(8)
        p.setFont(f2)
        notes = ["A B load length and width   C layers   D across   E height",
                 "F G H crate or sack length, width, height   P Q heap",
                 "J sheet hangs down   K dropped from   L pulled tight",
                 "R S wagon outside   T sides above the floor   U below it",
                 "Real or model mm (Sizes in, at the top)."]
        for i, t in enumerate(notes):
            p.drawText(QPointF(12, H * 0.30 + 12 + i * 12), t)


class LoadDialog(QDialog):
    def __init__(self, viewport, tool, cur):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self._job_obj = None
        self._job_started = 0.0
        self._seen = None
        lay = QVBoxLayout(self)
        self.info_box = QLabel(INFO)
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)
        self.lbl_report = QLabel()
        self.lbl_report.setWordWrap(True)
        lay.addWidget(self.lbl_report)
        top = QHBoxLayout()
        top.addWidget(QLabel("Load"))
        self.cb_kind = QComboBox()
        for k, t in KINDS:
            self.cb_kind.addItem(t, k)
        _narrow(self.cb_kind, 18)
        self.cb_kind.setToolTip("What the load is. Picking one fills in the usual sizes for it.")
        top.addWidget(self.cb_kind, 1)
        top.addWidget(QLabel("Sizes in"))
        self.cb_units = QComboBox()
        for k, t in UNITS:
            self.cb_units.addItem(t, k)
        _narrow(self.cb_units, 16)
        self.cb_units.setToolTip("Type the sizes in real (full size) mm, or in model mm at your scale - whichever "
                                 "is easier. It only changes how the sizes are typed: the load is still built full "
                                 "size, and Scale Studio scales it for printing.")
        top.addWidget(self.cb_units)
        self.lbl_one = QLabel("1:")
        self.sp_custom = QDoubleSpinBox()
        self.sp_custom.setDecimals(1)
        self.sp_custom.setRange(1.0, 1000.0)
        self.sp_custom.setKeyboardTracking(False)
        self.sp_custom.setToolTip("Your own scale: 1 to this. For example 80 for 1:80, 25 for 1:25.")
        top.addWidget(self.lbl_one)
        top.addWidget(self.sp_custom)
        lay.addLayout(top)
        self._fac = 1.0

        self.preview = LoadPreview()
        self.preview.setToolTip("The load as it will be built. It changes as you change the settings.")
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        vrow = QHBoxLayout()
        vrow.addWidget(QLabel("View"))
        self.cb_view = QComboBox()
        for k, t in (('3d', "3D"), ('side', "Side"), ('end', "End"), ('top', "From above")):
            self.cb_view.addItem(t, k)
        self.cb_view.setToolTip("Look at it in 3D, from the side, from the end or from above.")
        vrow.addWidget(self.cb_view)
        vrow.addStretch(1)
        ll.addLayout(vrow)
        ll.addWidget(self.preview, 1)
        self.views = QTabWidget()
        self.views.addTab(left, "3D view")
        self.views.addTab(LoadKey(), "Key (A, B, C...)")
        row = QHBoxLayout()
        lay.addLayout(row)
        row.addWidget(self.views, 1)
        self.tabs = QTabWidget()
        pages = {}
        self.page_lay = pages
        for title in TABS:
            pg = QWidget()
            pages[title] = _form(pg)
            self.tabs.addTab(pg, title)
        for tw_ in (self.views, self.tabs):
            tw_.setUsesScrollButtons(False)
            tw_.setElideMode(Qt.TextElideMode.ElideNone)
            tw_.tabBar().setExpanding(False)
        row.addWidget(self.tabs, 1)
        warn = QLabel("<b>The sheet needs Blender</b> (free, from blender.org) installed on your computer. "
                      "The settings here are sent to it; Blender's Wagon Sheet panel has them too.")
        warn.setWordWrap(True)
        warn.setStyleSheet("color: #7a1f2b;")
        pages["Sheet"].addRow(warn)
        self.cb = {}
        self.lab = {}
        for tab, key, label, opts, tip in COMBOS:
            cb = QComboBox()
            for k, t in opts:
                cb.addItem(t, k)
            _narrow(cb, 12)
            cb.setToolTip(tip)
            lab = QLabel(label)
            lab.setToolTip(tip)
            pages[tab].addRow(lab, cb)
            self.cb[key] = cb
            self.lab[key] = lab
        self.w = {}
        for tab, key, label, lo, hi, dec, suf, tip in FIELDS:
            if dec is None:
                sp = QSpinBox()
                sp.setRange(int(lo), int(hi))
                if suf:
                    sp.setSuffix(suf)
            else:
                sp = QDoubleSpinBox()
                sp.setDecimals(dec)
                sp.setRange(lo, hi)
                sp.setSuffix(suf)
                if dec >= 1:
                    sp.setSingleStep(0.1 if dec == 1 else 0.05)
            sp.setKeyboardTracking(False)
            sp.setToolTip(tip)
            lab = QLabel(label)
            lab.setToolTip(tip)
            pages[tab].addRow(lab, sp)
            self.w[key] = sp
            self.lab[key] = lab
        self.ck = {}
        for tab, key, label, tip in CHECKS:
            ck = QCheckBox(label)
            ck.setToolTip(tip)
            pages[tab].addRow(ck)
            self.ck[key] = ck
        self._mix_page(pages["Mix"])
        self.lbl_scale = QLabel()
        self.lbl_scale.setWordWrap(True)
        pages["Print"].addRow(self.lbl_scale)
        self._blender_page(pages["Blender"])

        prow = QHBoxLayout()
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        _narrow(self.cb_preset, 14)
        self.cb_preset.setToolTip("Ready-made loads. Pick one and the window is filled in; your own presets are "
                                  "in the list too.")
        prow.addWidget(self.cb_preset, 1)
        b_up = QPushButton("▲")
        b_dn = QPushButton("▼")
        b_up.setToolTip("Moves the preset you have open up the list.")
        b_dn.setToolTip("Moves the preset you have open down the list.")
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
        b_go = QPushButton("Build the load")
        b_go.setDefault(True)
        b_drape = QPushButton("Drape a sheet over it (Blender)...")
        b_drape.setToolTip("Needs Blender installed. Sends the load you've just built (or what's selected) to "
                           "Blender, which drops the sheet on it.")
        self.b_back = QPushButton("Bring the sheet back")
        b_close = QPushButton("Close")
        self.cb_lasttab = QCheckBox("Open at the last page used")
        brow.addWidget(b_go)
        brow.addWidget(b_drape)
        brow.addWidget(self.b_back)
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
        b_drape.clicked.connect(lambda: self.tool.drape(self))
        self.b_back.clicked.connect(lambda: self.tool.bring_back(self))
        b_close.clicked.connect(self.close)
        self.set_values(cur)
        self.fill_presets()
        for sp in self.w.values():
            sp.valueChanged.connect(self.redraw)
        self.cb_kind.currentIndexChanged.connect(self.kind_changed)
        for k_, cb in self.cb.items():
            cb.currentIndexChanged.connect(self.printer_changed if k_ == 'printer' else self.changed)
        for ck in self.ck.values():
            ck.toggled.connect(self.changed)
        self.cb_view.currentIndexChanged.connect(self.set_view)
        self.cb_units.currentIndexChanged.connect(self.units_changed)
        self.sp_custom.valueChanged.connect(self.units_changed)
        try:
            self.cb_preset.activated.connect(self.preset_picked)
        except Exception:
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
        self._watch = QTimer(self)
        self._watch.timeout.connect(self.watch_job)
        self._watch.start(2000)
        if st.get('last_job') and os.path.isdir(os.path.dirname(st['last_job'])):
            self._job_obj = st['last_job']

    # ---- the Mix page ----
    def _mix_page(self, fl):
        note = QLabel("A mixed load is split along its length into sections, each made from a preset - pick one for "
                      "each section and how much of the length it takes. Save your own presets (Save as...) to "
                      "use them here.")
        note.setWordWrap(True)
        fl.addRow(note)
        self.mix_cb, self.mix_sp = [], []
        for i in range(1, MIX_ROWS + 1):
            cb = QComboBox()
            _narrow(cb, 16)
            cb.setToolTip("The load for section %d (a preset). (none) leaves it out." % i)
            sp = QSpinBox()
            sp.setRange(0, 100)
            sp.setSuffix(" %")
            sp.setToolTip("How much of the length section %d takes (shared out between the sections)." % i)
            r = QHBoxLayout()
            r.addWidget(cb, 1)
            r.addWidget(sp)
            w = QWidget()
            w.setLayout(r)
            fl.addRow(QLabel("Section %d" % i), w)
            self.mix_cb.append(cb)
            self.mix_sp.append(sp)
            cb.currentIndexChanged.connect(self.redraw)
            sp.valueChanged.connect(self.redraw)

    def _fill_mix(self):
        keep = [cb.currentData() for cb in self.mix_cb]
        names = [n for n, p in load_presets() if isinstance(p, dict) and p.get('kind') != 'mixed']
        for cb, k in zip(self.mix_cb, keep):
            cb.blockSignals(True)
            cb.clear()
            cb.addItem("(none)", "")
            for n in names:
                if cb.findData(n) < 0:
                    cb.addItem(n, n)
            i = cb.findData(k or "")
            cb.setCurrentIndex(i if i >= 0 else 0)
            cb.blockSignals(False)

    # ---- the Blender page ----
    def _blender_page(self, fl):
        st = _ui_settings()
        note = QLabel("<b>Blender is needed for the sheet</b> - it's free, from <a href='https://www.blender.org'>"
                      "blender.org</a>. Install it, then click Find it. The loads themselves are built here "
                      "and don't need it.")
        note.setWordWrap(True)
        note.setOpenExternalLinks(True)
        fl.addRow(note)
        self.ed_blender = QLineEdit(find_blender(st.get('blender', '')))
        self.ed_blender.setToolTip("Where Blender is on your computer.")
        r1 = QHBoxLayout()
        r1.addWidget(self.ed_blender, 1)
        b_find = QPushButton("Find it")
        b_pick = QPushButton("Choose...")
        r1.addWidget(b_find)
        r1.addWidget(b_pick)
        w1 = QWidget()
        w1.setLayout(r1)
        fl.addRow(QLabel("Blender"), w1)
        self.ed_work = QLineEdit(st.get('work_dir') or WORK_DIR)
        self.ed_work.setToolTip("Where each sheet's files are kept (one folder for each time you drape).")
        r2 = QHBoxLayout()
        r2.addWidget(self.ed_work, 1)
        b_work = QPushButton("Choose...")
        r2.addWidget(b_work)
        w2 = QWidget()
        w2.setLayout(r2)
        fl.addRow(QLabel("Sheets saved in"), w2)
        self.cb_keep = QCheckBox("Keep Blender's file")
        self.cb_keep.setChecked(bool(st.get('keep_blend', True)))
        fl.addRow(self.cb_keep)
        self.lbl_blender = QLabel()
        self.lbl_blender.setWordWrap(True)
        fl.addRow(self.lbl_blender)
        b_find.clicked.connect(self.find_blender_clicked)
        b_pick.clicked.connect(self.pick_blender)
        b_work.clicked.connect(self.pick_work)
        self.cb_keep.toggled.connect(lambda on: _ui_settings_save(keep_blend=bool(on)))
        self._say_blender()

    def _say_blender(self):
        p = self.ed_blender.text().strip()
        if p and os.path.isfile(p):
            self.lbl_blender.setText("Found: %s" % p)
            self.lbl_blender.setStyleSheet("color: #2e7d32;")
        else:
            self.lbl_blender.setText("Blender isn't found. Install it (free, from blender.org), then click Find it - "
                                     "or Choose... and pick blender.exe.")
            self.lbl_blender.setStyleSheet("color: #b00020;")

    def find_blender_clicked(self):
        p = find_blender("")
        if p:
            self.ed_blender.setText(p)
            _ui_settings_save(blender=p)
        self._say_blender()

    def pick_blender(self):
        try:
            opt = QFileDialog.Option.DontUseNativeDialog
        except Exception:
            opt = QFileDialog.DontUseNativeDialog
        p, _f = QFileDialog.getOpenFileName(self, "Where is Blender?", os.environ.get("ProgramFiles", ""),
                                            "Blender (blender*.exe blender Blender);;All files (*)", options=opt)
        if p:
            self.ed_blender.setText(os.path.normpath(p))
            _ui_settings_save(blender=os.path.normpath(p))
        self._say_blender()

    def pick_work(self):
        try:
            opts = QFileDialog.Option.DontUseNativeDialog | QFileDialog.Option.ShowDirsOnly
        except Exception:
            opts = QFileDialog.DontUseNativeDialog | QFileDialog.ShowDirsOnly
        d = QFileDialog.getExistingDirectory(self, "Keep the sheets in", self.ed_work.text(), opts)
        if d:
            self.ed_work.setText(os.path.normpath(d))
            _ui_settings_save(work_dir=os.path.normpath(d))

    # ---- watching Blender ----
    def say(self, msg, warn=False):
        self.lbl_report.setStyleSheet("color: #b00020;" if warn else "color: #2e7d32;")
        self.lbl_report.setText(msg)

    def watch_job(self):
        if not self._job_obj:
            return
        folder = os.path.dirname(self._job_obj)
        done = os.path.join(folder, "wagon sheet done.json")
        try:
            if self._job_started and os.path.isfile(done) and os.path.getmtime(done) >= self._job_started - 1:
                self._job_started = 0.0
                self._seen = os.path.getmtime(self._job_obj) if os.path.isfile(self._job_obj) else 0.0
                self.say("The sheet is draped. In Blender's Wagon Sheet panel (N key): Send to my printer to print "
                         "it, or Send to IngeTrazo and then Bring the sheet back here.")
                return
            if not os.path.isfile(self._job_obj):
                return
            t = os.path.getmtime(self._job_obj)
        except Exception:
            return
        if not self._job_started and self._seen is not None and t > self._seen + 0.5:
            self._seen = t
            self.say("The sheet was sent from Blender - click Bring the sheet back.")

    def take_blender_settings(self, obj_path):
        """The settings last used in Blender's panel, taken in here for next time."""
        try:
            with open(os.path.join(os.path.dirname(obj_path), "wagon sheet settings.json"), "r", encoding="utf-8") as f:
                d = json.load(f)
        except Exception:
            return False
        cur = self.values()
        for k in SHEET_KEYS:
            if k in d:
                cur[k] = d[k]
        if d.get('printer_kind') in ('resin', 'fdm'):
            cur['printer'] = d['printer_kind']
        self.set_values(cur)
        self.changed()
        return True

    # ---- the rest ----
    def set_view(self, *_):
        self.preview.view = self.cb_view.currentData()
        self.preview.update()

    def toggle_info(self, on):
        self.info_box.setVisible(bool(on))
        try:
            self.adjustSize()
        except Exception:
            pass

    def kind_changed(self, *_):
        """A new load: the usual sizes for it."""
        cur = self.values()
        cur.update(KIND_DEFAULTS.get(cur['kind'], {}))
        self.set_values(cur)
        self.changed()

    def printer_changed(self, *_):
        cur = self.values()
        if cur['printer'] == 'fdm':
            cur.update(thick=0.8, under='supports', rope_d=max(cur['rope_d'], 0.8))
        else:
            cur.update(thick=0.4, under='cover')
        self.set_values(cur)
        self.changed()

    def changed(self, *_):
        k = self.cb_kind.currentData()
        rnd = k in ('barrels', 'drums', 'churns')
        lng = k in ('logs', 'pipes')
        box_ = k in ('crates', 'sacks')
        heap_ = k == 'heap'
        plank = k == 'planks'
        mixed = k == 'mixed'
        self.tabs.setTabEnabled(TABS.index("Things"), not mixed)
        self.tabs.setTabEnabled(TABS.index("Stack"), not mixed)
        self.tabs.setTabEnabled(TABS.index("Mix"), mixed)
        wag = self.ck['wagon'].isChecked()
        auto_ = self.ck['auto_size'].isChecked()
        on = {
            'crate_style': k == 'crates', 'sack_col': k == 'sacks',
            'overhang': not auto_, 'drop': not auto_, 'fold': not auto_,
            'wag_out_l': wag, 'wag_out_w': wag, 'wag_h': wag, 'wag_below': wag,
            'dia': rnd or lng, 'item_h': rnd, 'bilge': k == 'barrels', 'hoop': k in ('barrels', 'drums'),
            'dia_min': k == 'logs', 'wall': k == 'pipes', 'item_l': box_, 'item_w': box_, 'item_d': box_,
            'plank_w': plank, 'plank_t': plank, 'bearer': plank, 'sides': rnd or lng, 'drum_col': k == 'drums',
            'heap_kind': heap_, 'heap_side': heap_, 'heap_peak': heap_, 'lump': heap_, 'heap_detail': heap_,
            'stand': k in ('barrels', 'drums', 'sacks'), 'layers': not heap_, 'item_gap': not heap_,
            'stagger': rnd and self.cb['stand'].currentData() == 'up' or k == 'churns',
            'jiggle': not heap_, 'leave_out': not heap_, 'seed': True,
            'gap': self.ck['use_face'].isChecked(), 'plate_t': self.ck['plate'].isChecked(),
            'flat': not heap_, 'flat_h': self.ck['flat'].isChecked() and not heap_,
            'sup_gap': self.cb['under'].currentData() == 'supports',
            'sup_d': self.cb['under'].currentData() == 'supports',
        }
        for key, en in on.items():
            for d in (self.cb, self.w, self.ck):
                if key in d:
                    d[key].setEnabled(bool(en))
            if key in self.lab:
                self.lab[key].setEnabled(bool(en))
        self.redraw()

    def redraw(self, *_):
        try:
            v = self.values()
            self.preview.set_values(v)
            sc = studio_scale()
            self.lbl_scale.setText("Printed at 1:%g (set in Scale Studio): a %.2f mm sheet is %.0f mm thick full size. "
                                   "Resin: about 0.3 to 0.5 mm. FDM: 0.8 mm or more (two lines of a 0.4 nozzle)."
                                   % (sc, v['thick'], v['thick'] * sc))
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
        self._presets = dict(load_presets())
        try:
            self._fill_mix()
        except Exception:
            pass
        self.cb_preset.blockSignals(True)
        self.cb_preset.clear()
        self.cb_preset.addItem("(pick a preset)", None)
        for name in self.preset_order():
            self.cb_preset.addItem(name, name)
        self.cb_preset.blockSignals(False)

    def preset_picked(self, *_):
        name = self.cb_preset.currentData()
        if not name:
            return
        cur = self.values()                 # start afresh for the load, keeping the size and the sheet
        p = self._presets.get(name, {})
        vals = dict(DEFAULTS)
        for k in ('units', 'units_custom', 'length', 'width', 'gap', 'use_face', 'turn', 'plate', 'plate_t', 'one_piece', 'colour', 'flat',
                  'flat_h') + SHEET_KEYS:
            vals[k] = cur[k]
        vals.update(KIND_DEFAULTS.get(p.get('kind', cur['kind']), {}))
        vals.update(p)
        self.set_values(vals)
        self.changed()
        _ui_settings_save(last_preset=name)

    def save_as(self, *_):
        name, ok = QInputDialog.getText(self, PLUGIN_NAME, "Name for this preset:")
        if not ok or not str(name).strip():
            return
        safe = save_preset(str(name), self.values())
        self.fill_presets()
        for i in range(self.cb_preset.count()):
            if self.cb_preset.itemData(i) == safe:
                self.cb_preset.setCurrentIndex(i)

    def apply_units(self, u):
        """Shows the sizes in real mm or model mm (u is 'real' or a scale)."""
        f = units_factor(u, self.sp_custom.value())
        self._fac = f
        self.lbl_one.setVisible(u == "custom")
        self.sp_custom.setVisible(u == "custom")
        model = f != 1.0
        for tab, key, label, lo, hi, dec, suf, tip in FIELDS:
            if key not in LENGTH_KEYS:
                continue
            sp = self.w[key]
            sp.blockSignals(True)
            sp.setDecimals(2 if model else dec)
            sp.setRange(lo * f, hi * f)
            sp.setSingleStep(0.5 if model else 1.0)
            sp.setSuffix(" mm (model)" if model else " mm")
            sp.blockSignals(False)

    def units_changed(self, *_):
        old = self.values()                            # read with the old units
        old['units'] = self.cb_units.currentData()
        old['units_custom'] = self.sp_custom.value()
        self.set_values(old)
        self.changed()
        _ui_settings_save(units=old['units'])

    def set_values(self, cur):
        self.cb_units.blockSignals(True)
        self.sp_custom.blockSignals(True)
        i_ = self.cb_units.findData(cur.get('units', 'real'))
        self.cb_units.setCurrentIndex(i_ if i_ >= 0 else 0)
        try:
            self.sp_custom.setValue(float(cur.get('units_custom', 80.0) or 80.0))
        except Exception:
            pass
        self.cb_units.blockSignals(False)
        self.sp_custom.blockSignals(False)
        self.apply_units(self.cb_units.currentData())
        f = self._fac
        widgets = [self.cb_kind] + list(self.cb.values()) + list(self.w.values()) + list(self.ck.values())
        for wd in widgets:
            wd.blockSignals(True)
        for cb, key in [(self.cb_kind, 'kind')] + [(c, k) for k, c in self.cb.items()]:
            for i in range(cb.count()):
                if cb.itemData(i) == cur.get(key):
                    cb.setCurrentIndex(i)
        for k, ck in self.ck.items():
            ck.setChecked(bool(cur.get(k, DEFAULTS.get(k, False))))
        for k, sp in self.w.items():
            if k in cur:
                try:
                    if k in LENGTH_KEYS:
                        sp.setValue(float(cur[k]) * f)
                    else:
                        sp.setValue(int(cur[k]) if isinstance(sp, QSpinBox) else float(cur[k]))
                except Exception:
                    pass
        for i, (cb, sp) in enumerate(zip(getattr(self, 'mix_cb', []), getattr(self, 'mix_sp', [])), 1):
            cb.blockSignals(True)
            sp.blockSignals(True)
            name = cur.get('mix%d' % i, "") or ""
            j = cb.findData(name)
            if j < 0 and name:
                cb.addItem(name, name)
                j = cb.findData(name)
            cb.setCurrentIndex(j if j >= 0 else 0)
            sp.setValue(int(cur.get('mix%d_pc' % i, 0) or 0))
            cb.blockSignals(False)
            sp.blockSignals(False)
        for wd in widgets:
            wd.blockSignals(False)

    def values(self):
        v = dict(DEFAULTS)
        v.update({k: (int(sp.value()) if isinstance(sp, QSpinBox) else float(sp.value())) for k, sp in self.w.items()})
        f = getattr(self, '_fac', 1.0) or 1.0
        for k in LENGTH_KEYS:
            if k in self.w:
                v[k] = float(self.w[k].value()) / f
        v['units'] = self.cb_units.currentData()
        v['units_custom'] = float(self.sp_custom.value())
        v.update({k: cb.currentData() for k, cb in self.cb.items()})
        v.update({k: ck.isChecked() for k, ck in self.ck.items()})
        v['kind'] = self.cb_kind.currentData()
        for i, (cb, sp) in enumerate(zip(getattr(self, 'mix_cb', []), getattr(self, 'mix_sp', [])), 1):
            v['mix%d' % i] = cb.currentData() or ""
            v['mix%d_pc' % i] = int(sp.value())
        return v


class WagonLoadsTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+W"
    description = ("Wagon loads - barrels, drums, churns, crates, sacks, timber, logs, pipes and heaped coal or "
                   "ballast - and a sheet (tarpaulin) draped over them. The sheet needs Blender installed.")
    _dialog = None
    _last_load = None
    _last_frame = None

    def on_activate(self, viewport):
        dlg = WagonLoadsTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.viewport = viewport
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        cur = dict(DEFAULTS, **last_used())
        if not _ui_settings().get('v1_1'):              # 1.1: smoother by default
            cur['smooth'] = max(int(cur.get('smooth', 6)), 6)
            _ui_settings_save(v1_1=True)
        if not _ui_settings().get('v1_4'):              # 1.4: a coarser sheet (quicker), smoothed after
            if float(cur.get('fold', 90.0)) == 60.0:
                cur['fold'] = 90.0
            _ui_settings_save(v1_4=True)
        dlg = LoadDialog(viewport, self, cur)
        WagonLoadsTool._dialog = dlg

        def closed(*_):
            try:
                remember_last(dlg.values())
            except Exception:
                pass
            WagonLoadsTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    # ---- the load ----
    def build(self, dlg):
        v = dlg.values()
        remember_last(v)
        scene = getattr(dlg.viewport, 'scene', None)
        polys = selected_faces(scene) if scene is not None else []
        frame = floor_frame(polys, v)
        if polys and v.get('use_face') and frame[4]:
            g = float(v['gap'])
            v['length'] = max(100.0, frame[4] - 2 * g)
            v['width'] = max(100.0, frame[5] - 2 * g)
        try:
            items, rep = load_parts(v)
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't make the load: %s" % e)
            return
        if not rep['count'] and v['kind'] != 'heap':
            dlg.say("Nothing fits: %s." % rep['notes'][0], True)
            return
        items = place_items(items, frame)
        name = "Wagon load - %s" % rep['what']
        res = self.add_to_scene(dlg.viewport, name, items, v)
        if res is None:
            return
        nf, top = res
        WagonLoadsTool._last_load = top
        O, U = frame[0], frame[1]
        g = float(v['gap'])
        in_l = frame[4] if (polys and frame[4]) else float(v['length']) + 2 * g
        in_w = frame[5] if (polys and frame[5]) else float(v['width']) + 2 * g
        WagonLoadsTool._last_frame = {'cx': O[0], 'cy': O[1], 'z0': O[2], 'ux': U[0], 'uy': U[1],
                                      'in_l': in_l * SCALE, 'in_w': in_w * SCALE}
        where = "on the floor you picked" if polys else "at the origin (nothing was selected)"
        if v['kind'] == 'heap':
            what = "a heaped load of %s" % v.get('heap_kind', 'coal')
        else:
            what = "%d %s" % (rep['count'], {"sawn timber": "planks of sawn timber", "mixed load": "things in a mixed load"}.get(rep['what'], rep['what']))
        msg = "Built %s %s, %.0f x %.0f mm and %.0f mm high, %d faces." % (
            what, where, v['length'], v['width'], rep['height'], nf)
        sc_ = units_scale(v.get('units'), v.get('units_custom', 80.0))
        if sc_:
            f = 1.0 / sc_
            msg = msg[:-1] + " (%.1f x %.1f x %.1f mm at 1:%g)." % (v['length'] * f, v['width'] * f, rep['height'] * f, sc_)
        if rep['notes']:
            msg += " Note: " + "; ".join(rep['notes']) + "."
        msg += " Next: Drape a sheet over it (needs Blender)."
        dlg.say(msg)

    def add_to_scene(self, viewport, name, items, v):
        stats = {'faces': 0, 'errors': 0, 'err': None}
        tol = 1e-7
        colour = bool(v.get('colour', True))
        one = bool(v.get('one_piece', True))

        def mesh_of(solids_rgb):
            from core.mesh import Mesh
            mesh = Mesh()
            verts = {}

            def vx(p):
                k = (round(p[0] / tol), round(p[1] / tol), round(p[2] / tol))
                if k not in verts:
                    verts[k] = VertexWrapper(*p)
                return verts[k]
            for so, rgb in solids_rgb:
                for outer, holes in so:
                    try:
                        if holes:
                            hs = [[vx(p) for p in h] for h in holes]
                            try:
                                f_ = mesh.add_face([vx(p) for p in outer], hs)
                            except TypeError:
                                f_ = mesh.add_face([vx(p) for p in outer])
                                for h in hs:
                                    mesh.add_hole(f_, h)
                        else:
                            f_ = mesh.add_face([vx(p) for p in outer])
                        stats['faces'] += 1
                        if colour and f_ is not None:
                            _paint(f_, rgb)
                    except Exception as e:
                        stats['errors'] += 1
                        stats['err'] = e
            try:
                soften_edges(mesh, 35.0)
            except Exception:
                pass
            return mesh

        tag0 = "%s #%06x" % (name, random.randrange(16 ** 6))
        made = {}

        def mutate(scene):
            from core.group import Group
            kids = []
            if one:
                # one piece: everything of the same kind in one part (all the staves, all the hoops...)
                by = {}
                for _nm, parts in items:
                    for pn, rgb, so in parts:
                        if so:
                            by.setdefault(pn, []).append((so, rgb))
                for pn, lst in by.items():
                    kids.append(_new_group(Group, pn, mesh_of(lst)))
            else:
                for nm, parts in items:
                    parts = [(pn, rgb, so) for pn, rgb, so in parts if so]
                    if len(parts) == 1:
                        kids.append(_new_group(Group, nm, mesh_of([(parts[0][2], parts[0][1])])))
                    elif parts:
                        sub = [_new_group(Group, pn, mesh_of([(so, rgb)])) for pn, rgb, so in parts]
                        h = _new_group(Group, nm)
                        _adopt(h, sub)
                        _tag_piece(h, "%s: %s" % (tag0, nm))
                        kids.append(h)
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be made (%s)." % stats['err'])
            top = _new_group(Group, name)
            _adopt(top, kids)
            if one:
                _tag_piece(top, tag0)
            _ed3d_organise(scene, top)
            scene.groups.append(top)
            made['top'] = top
        try:
            viewport.history.execute(SnapshotImport(mutate))
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add it:\n%s" % e)
            return None
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        return stats['faces'], made.get('top')

    # ---- the sheet ----
    def drape(self, dlg):
        v = dlg.values()
        remember_last(v)
        prog = dlg.ed_blender.text().strip() or find_blender("")
        if not prog or not os.path.isfile(prog):
            dlg.tabs.setCurrentIndex(TABS.index("Blender"))
            QMessageBox.information(dlg, PLUGIN_NAME,
                                    "The sheet needs Blender, and it wasn't found.\n\nBlender is free, from "
                                    "blender.org. Install it, then click Find it on the Blender page (or Choose... "
                                    "and pick blender.exe).\n\nThe loads themselves don't need Blender.")
            return
        scene = getattr(dlg.viewport, 'scene', None)
        groups = selected_groups(scene) if scene is not None else []
        what = "what you selected"
        frame = None
        if not groups:
            last = WagonLoadsTool._last_load
            if last is not None and any(g is last for g in _items(getattr(scene, 'groups', None))):
                groups, what = [last], "the load you've just built"
                frame = WagonLoadsTool._last_frame
        if not groups:
            QMessageBox.information(dlg, PLUGIN_NAME, "Build a load first, or select what the sheet goes over "
                                                      "(a load, a vehicle, a machine...), then click this again.")
            return
        pts, tris = group_triangles(groups)
        if not tris:
            dlg.say("There's nothing to drape over in %s." % what, True)
            return
        if len(tris) > 400000 and QMessageBox.question(
                dlg, PLUGIN_NAME, "That's %d thousand triangles - Blender may take a while. Carry on?"
                % (len(tris) // 1000)) != QMessageBox.Yes:
            return
        _ui_settings_save(blender=prog, work_dir=dlg.ed_work.text() or WORK_DIR)
        sized = ""
        if v.get('auto_size', True):
            v, sized = auto_sheet_size(v, pts)
        try:
            name = str(getattr(groups[0], 'name', '') or "Load")
            job, script, obj = make_job(pts, tris, v, dlg.ed_work.text() or WORK_DIR, dlg.cb_keep.isChecked(), name,
                                        frame)
        except Exception as e:
            dlg.say("Couldn't get it ready for Blender: %s" % e, True)
            return
        msg, warn = open_blender(prog, script, job)
        dlg.say(("Draping over %s%s. " % (what, sized) if not warn else "") + msg, warn)
        if not warn:
            dlg._job_obj = obj
            dlg._job_started = time.time()
            dlg._seen = None
            _ui_settings_save(last_job=obj)

    def bring_back(self, dlg):
        path = dlg._job_obj
        if path and not os.path.isfile(path) and os.path.isdir(os.path.dirname(path)):
            dlg.say("Nothing sent yet: in Blender's Wagon Sheet panel (N key), open 'Back to IngeTrazo' and click "
                    "Send to IngeTrazo, then click this again.", True)
            return
        if not path or not os.path.isfile(path):
            try:
                opt = QFileDialog.Option.DontUseNativeDialog
            except Exception:
                opt = QFileDialog.DontUseNativeDialog
            path, _f = QFileDialog.getOpenFileName(dlg, "Sheet to bring back", dlg.ed_work.text(),
                                                   "Wagon sheet (*.obj)", options=opt)
            if not path:
                return
        dlg.say("Bringing the sheet back...")
        try:
            from PySide6.QtWidgets import QApplication
            QApplication.processEvents()
        except Exception:
            pass
        v = dlg.values()
        msg, warn = bring_back(dlg.viewport, path, SHEET_RGB.get(v.get('sheet_col', 'black'), SHEET_RGB['black']))
        if not warn and dlg.take_blender_settings(path):
            msg += " The settings from Blender are kept here for next time."
        dlg.say(msg, warn)


def run(viewport=None):
    WagonLoadsTool().on_activate(viewport)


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
