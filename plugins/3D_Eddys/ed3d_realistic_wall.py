# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Realistic Wall for IngeTrazo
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
3D Realistic Wall - a real stone (or brick) face from a picture of a wall
Pick the walls (tick them in the list, or click them in the picture of the building), pick a
picture of a wall from your pictures folder, and it opens your 3D program with the walls carved: light parts of the picture stand out, dark parts (the joints) sink in.
The finished walls can then be brought back into the model.
Sizes in real-world mm - Scale Studio takes it down to your model scale.
Version 1.0: first version (with 'Hide the repeats', so a small picture doesn't show its repeats).
Version 1.1: a Realistic Wall panel in the 3D program (N sidebar) to change the settings there and
carve again, and to send the walls back with any changes made there; the Sizes page shows the detail
each wall really gets, and 'Most points per wall' can be raised.
Version 1.2: K Crisp edges (sharper joints); a quick 1 m test patch; picking a colour photo uses its
height picture from the same folder; the slow cut is no longer used by itself on a big wall; the
Sizes page shows how fine the detail comes out on the print; starts at detail 300.
Version 1.3: walls are joined up into closed solids before cutting (arches meeting straight walls), so
the quick cut works and a whole wall takes seconds; flat shading in the 3D program (no streaks).
Version 1.4: the colour photo shown on the walls in the 3D program, lined up with the carving (just for
looking - 'Show the colours' turns it on and off).
Version 1.5: walls come back into the model properly - the tilted bits of the stones come back as
triangles (IngeTrazo wants flat faces), and the plain parts as whole faces, not fans of triangles.
Version 1.6: settings changed in the 3D program are kept - its file is saved on Re-carve and Send, and
'Bring the walls back' takes them into this window for next time.
Version 1.7: a choice for the plain walls when the carved ones come back - leave them, hide them, or
replace them (the carved wall goes in the plain wall's place in the building, with its name).
Version 1.8: what comes back is thinned to 'L Most faces brought back' (150 thousand to start) so
IngeTrazo doesn't seize up - the wall in the 3D program keeps all its detail; a warning before
bringing in a very big wall.
Version 1.9: thinning joins the flat faces up first (no detail lost), and only takes points out of
the rest if it's still too big - more detail kept in the joints for the same number of faces.
Version 2.0: 'Show what goes back' in the 3D program's panel shows the thinned copy, and changing L
redoes it there and then - lower L until you're happy with how it looks.
Version 2.1: the stone looks smooth in IngeTrazo - its gentle edges are softened (as Gutters & Downpipes
does), so no black mesh of lines, while the edges of the bricks stay crisp; M Smooth the stone smooths
the joints and broken bits of what goes back.
Version 2.2: 'Send to my printer' in the 3D program's panel - the carved walls at full detail, at
Scale Studio's scale, laid flat, straight into your printer's slicer (no need to bring them back).
Version 2.3: 'Send to my printer' always prints the full detail - M Smoothing is only used for what goes
back to IngeTrazo.
Version 2.4: 'Get wall pictures online...' on the Picture page - browse Poly Haven's free (CC0) wall,
brick and stone pictures, download one into your wall pictures folder, and it's picked, with B and C
set to the size of wall it shows.
Version 2.5: the carved wall keeps the colours of the plain wall - windows, doors and frames built into
it come back in their own colours, and the stone in the wall's colour.
Version 2.6: walls with windows, doors and sills built in are carved - the wall itself is carved and the
pieces built onto it put back (the quick cut couldn't work with them on); the slow cut is used by itself
on walls up to about a gable end's size.
Version 2.7: windows and doors built into a wall are their own part in the 3D program - not carved, no
photo on them, quicker - and still come back (and print) with the wall; the plain wall kept behind them
follows their real outline (no blocky steps round an arch).
Version 2.8: the online pictures stay tidy in their rows while they load (each has its own square), and
floors and pavements are left out of the wall lists.
Version 2.9: windows and doors built into a wall are told apart by their colour (painted differently
from the wall), so they're kept off the stone and out of the cut even where they share corners with the
wall - quick again, and no photo on them.
Version 3.0: a new way of carving - the wall's front face is rebuilt with the stone shape (joined to its
edges and openings), instead of cutting a block out of the wall. It doesn't need the wall to be a closed
solid, so walls with windows built in carve in seconds, not minutes. The old cut is kept as a backup.
Version 3.1: no more straight lines across the stone (from how the flat face had been split into
triangles) - only the wall's real outline and openings are kept, the stone fills the rest freely.
Version 3.2: windows and doors are kept off the stone again (the wall had a few doubled-up triangles,
which threw the window marks out); quicker into the 3D program - the copy for IngeTrazo is only made
when you click Send to IngeTrazo, the 3D program's file is saved once the wall is showing, no points are
made behind windows, and the colours are worked out with a sixth of the work.
Version 3.3: in the 3D program's panel the picture settings are in their own Picture section, rolled up
to start with.
Version 3.4: a simpler window - pick the walls and the picture here (with how big a piece of wall the
picture shows), carve, and do all the fine tuning in the 3D program's panel, where you can see it. The
settings used there last are taken in for the next carve.
Version 3.5: window and door openings go right through the wall again (they were being filled in when
the windows were lifted off for carving).
Version 3.6: you pick the building to work on (a Building list at the top of the Walls page - the
selected one is picked for you), so with several models in the scene only that building's walls are
listed, and each wall's outside face is worked out from the middle of its own building.
Version 4.2: no change to how it works - the 3D program's part of the plugin is now written out
line by line in this file, so it can be read and compared between versions.
"""

import os
import json
import math
import time
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtCore import Qt, QPointF, QRectF, QSize, QTimer
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QDoubleSpinBox, QSpinBox, QCheckBox, QComboBox,
    QMessageBox, QPushButton, QInputDialog, QListWidget, QListWidgetItem, QLineEdit, QLabel, QWidget,
    QTabWidget, QFileDialog
)

PLUGIN_NAME = "3D Realistic Wall"
VERSION = "5.4"             # 5.4: Blender opens without its black text box; 5.3: the barrels' underside shows brown in the picture (it was looking at the wrong faces); 5.2: the arch barrels show brown underneath in the picture (the side that gets the stone); 5.1: the bridge's arch barrels (the curved underside of each arch) are listed and carved underneath, wrapped round the curve; and no plain line up a wall where its face is made of two parts; 5.0: "Carve inside the arches" and "Carve the wall ends" ticks on the Walls page, so there's no need to go into the 3D program for them; 4.9: carves the upright ends of each wall too ("Carve the wall ends" in the 3D program's panel), and the bridge's arch lining (printed flat and bent into the arch) can be picked and carved; 4.8: each wall's stone goes on the side the plugin that made it marks as its outside (the bridge's pier sides had it on the hidden side); 4.7: carves the insides of the arches too (the curved underside and the sides of the piers under it), with the stones running through the wall like an arch ring - "Carve inside the arches" in the 3D program's panel (on to start with); 4.6: every wall sent to Blender is marked, so Scale Studio's Plan pieces can leave them all out at once ("Leave out Stone face walls") and print the rest; 4.5: 1:80 at the top of the roller scales (and the one it starts on); 4.4: 4.4: Make a roller - a new Roller page turns the stone pattern inside out and wraps it round a roller, to roll a stone wall into clay, DAS or foam; pick the scale, roller size, depth and handle hole, and it saves an STL ready to print (no 3D program needed), with the pattern meeting all the way round; 4.3: 4.3: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; shown in the window title, so you can tell which file is loaded

SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_realistic_wall.json")
PRESET_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Realistic Wall")
WORK_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Realistic Walls")
PICTURE_TYPES = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".tga", ".exr", ".webp")
DONE_KEY = "ed3d_realistic_wall"      # set on a wall group brought back with its stone face
SENT_KEY = "ed3d_stone_sent"         # set on a wall group sent to Blender for its stone face (4.6)

# sizes in real-world mm
SIZE_KEYS = ('depth', 'tile_w', 'tile_h', 'off_x', 'off_y')
DEFAULTS = {
    'depth': 30.0, 'tile_w': 2500.0, 'tile_h': 2500.0, 'detail': 300, 'blur': 0, 'light_out': True,
    'off_x': 0.0, 'off_y': 0.0, 'mix': 60, 'seed': 1, 'max_pts': 1000, 'crisp': 50,
}
BUILTIN_PRESETS = {
    "Stone wall (2 x 2 m picture)": dict(DEFAULTS, tile_w=2000.0, tile_h=2000.0),
    "Rough stone (deep joints)": dict(DEFAULTS, depth=50.0, blur=1, crisp=30),
    "Brick wall (2.5 x 2.5 m picture)": dict(DEFAULTS, depth=25.0, detail=450, max_pts=2000, mix=30, crisp=60),
    "Brick wall (1 x 1 m picture)": dict(DEFAULTS, depth=12.0, tile_w=1000.0, tile_h=1000.0, detail=200,
                                         mix=30, crisp=60),
    "Dressed stone (shallow)": dict(DEFAULTS, depth=15.0),
}
# what the window remembers between times (besides the sizes)
KEEP = {'folder': '', 'picture': '', 'blender': '', 'work_dir': WORK_DIR, 'keep_blend': True,
        'patch': False, 'allow_slow': False, 'arches': True, 'ends': True, 'colour': True, 'back_mode': 'hide', 'max_faces': 150, 'smooth': 2,
        'inside_walls': False, 'inside_faces': False, 'tab': 0, 'remember_tab': True, 'last_preset': None,
        'preset_order': [], 'last_job': '', 'hidden_pics': []}


def load_settings():
    d = dict(DEFAULTS)
    d.update(KEEP)
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            got = json.load(f)
        if isinstance(got, dict):
            d.update({k: v for k, v in got.items() if k in d})
    except Exception:
        pass
    return d


def save_settings(**kw):
    d = load_settings()
    d.update(kw)
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
    except Exception:
        pass


def _safe_name(name):
    return "".join(c if c.isalnum() or c in " -_()" else "_" for c in name).strip() or "preset"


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


def save_preset_file(name, values):
    os.makedirs(PRESET_DIR, exist_ok=True)
    d = {'name': name}
    d.update({k: values[k] for k in DEFAULTS if k in values})
    with open(os.path.join(PRESET_DIR, _safe_name(name) + ".json"), "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)


def delete_preset_file(name):
    path = os.path.join(PRESET_DIR, _safe_name(name) + ".json")
    if os.path.exists(path):
        os.remove(path)


# ---------------------------------------------------------------------------
# Finding Blender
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
    """The Blender to open: the one set in the window, else the one 3D Pieces In was set to, else
    the newest one installed in the usual places. '' if none is found."""
    if saved and os.path.isfile(saved):
        return _main_exe(saved)
    try:
        with open(os.path.join(os.path.expanduser("~"), ".ingetrazo_pieces_in.json"), "r", encoding="utf-8") as f:
            p = json.load(f).get('open_prog', '')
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
    if not found:
        try:
            import shutil
            w = shutil.which("blender")
            if w:
                found.append(w)
        except Exception:
            pass
    return found[0] if found else ""


# ---------------------------------------------------------------------------
# Finding the walls (the same way 3D Brick & Block Studio does)
# ---------------------------------------------------------------------------
_NOT_WALLS = ("floor", "ledge", "plate", "roof", "chimney", "subframe", "glazing", "gutter", "pipe",
              "tile", "walling", "quoin", "coping", "backing", "rubble", "heads and sills", "brick",
              "stone work", "canopy", "fence", "plank", "step", "sill", "frame", "sash", "post",
              "lintel", "brace", "stud", "rail", "rafter", "purlin", "truss", "nogging", "fascia",
              "barge", "soffit", "finial", "core", "pot", "flaunching")
_NEVER_WALLS = ("subframe", "chimney", "barge", "fascia", "soffit", "finial", "gutter", "downpipe",
                "roof", "canopy", "fence", "glazing frame", "truss")
_WALL_MAX = 0.6          # thickest wall looked for, as a fraction of a metre-drawn model (600 mm)
OUTSIDE_KEY = "ed3d_outside"        # set by Bridges & Arches (and others): the way a piece's outside looks
NOT_WALL_KEY = "ed3d_not_wall"


def _items(x):
    if x is None:
        return []
    if isinstance(x, dict):
        return list(x.values())
    try:
        return list(x)
    except Exception:
        return []


def _pos3(v):
    for get in (lambda: (v.x(), v.y(), v.z()), lambda: (v.x, v.y, v.z), lambda: (v[0], v[1], v[2])):
        try:
            x, y, z = get()
            return (float(x), float(y), float(z))
        except Exception:
            pass
    return None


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


def _vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _vlen(a):
    return math.sqrt(_vdot(a, a))


def _newell(pts):
    nx = ny = nz = 0.0
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return (nx, ny, nz)


def _unit(a):
    L = _vlen(a)
    return (a[0] / L, a[1] / L, a[2] / L) if L > 1e-12 else (0.0, 0.0, 0.0)


def _mid(pts):
    xs, ys, zs = [q[0] for q in pts], [q[1] for q in pts], [q[2] for q in pts]
    return ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0, (min(zs) + max(zs)) / 2.0)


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


def _wall_polys(mesh, m):
    """Every face of a wall in the world: dict(pts, holes, n, area, obj)."""
    out = []
    for f in _items(getattr(mesh, 'faces', None)):
        pts = [q for q in (_pos3(v) for v in _items(getattr(f, 'vertices', None))) if q is not None]
        if len(pts) < 3:
            continue
        hls = []
        for h in _items(getattr(f, 'holes', None)):
            hp = [q for q in (_pos3(v) for v in _items(h)) if q is not None]
            if len(hp) >= 3:
                hls.append([_wmap(m, q) for q in hp])
        wp = [_wmap(m, q) for q in pts]
        nv = _newell(wp)
        area = _vlen(nv) / 2.0 - sum(_vlen(_newell(h)) / 2.0 for h in hls)
        out.append({'pts': wp, 'holes': hls, 'n': _unit(nv), 'area': area, 'obj': f})
    return out


def _main_faces(polys, centre, inside=False):
    """(front, back) - the wall's two big upright faces, front being the outside one (or the inside
    one, if asked) - or None if it isn't shaped like a wall."""
    up = (0.0, 0.0, 1.0)
    side = [i for i, fd in enumerate(polys) if fd['area'] > 0 and abs(_vdot(fd['n'], up)) < 0.05]
    if not side:
        return None
    side.sort(key=lambda i: -polys[i]['area'])
    big = polys[side[0]]
    size = max(_vlen(_vsub(q, big['pts'][0])) for q in big['pts']) or 1.0
    wall_max = _WALL_MAX * (1.0 if size < 50.0 else 1000.0)
    best = None
    for ia in side[:12]:
        a = polys[ia]
        for ib in side:
            b = polys[ib]
            if ib == ia or _vdot(a['n'], b['n']) > -0.995:
                continue
            d = _vdot(_vsub(a['pts'][0], b['pts'][0]), a['n'])
            if not (0.0 < d <= wall_max):
                continue
            score = min(a['area'], b['area'])
            if best is None or score > best[0]:
                best = (score, ia, ib)
        if best is not None:
            break
    if best is None:
        return None
    _s, ia, ib = best
    a = polys[ia]
    outward = _vdot(a['n'], _vsub(_mid(a['pts']), centre)) >= 0
    if outward == bool(inside):
        ia, ib = ib, ia
    return ia, ib


def _model_size(top):
    """How big a model is (the floor area its box covers), to tell a building from a figure beside it."""
    lo, hi = [1e18] * 3, [-1e18] * 3
    try:
        for g, m in _placements(top):
            mesh = getattr(g, 'mesh', None)
            for f in _items(getattr(mesh, 'faces', None)):
                for v in _items(getattr(f, 'vertices', None)):
                    p = _pos3(v)
                    if p is None:
                        continue
                    xyz = _wmap(m, p)
                    for k in range(3):
                        lo[k] = min(lo[k], xyz[k])
                        hi[k] = max(hi[k], xyz[k])
    except Exception:
        return 0.0
    if hi[0] < lo[0]:
        return 0.0
    d = sorted(hi[k] - lo[k] for k in range(3))
    return d[1] * d[2]


def building_of(scene, g):
    """The building (top-level group of the model) that a group is in, or None."""
    for t in _items(getattr(scene, 'groups', None)):
        if any(x is g for x, _ in _placements(t)):
            return t
    return None


def find_walls(scene, inside_walls=False, inside_faces=False, top=None):
    """The walls of one building (top), or of the selected building or groups (the whole model if
    nothing is selected). [dict(name, group, m, polys, front, back, face, k, length, height, done)]"""
    sel = _items(getattr(scene, 'selection', None))
    picked = [e for e in sel if getattr(e, 'mesh', None) is not None or _kids(e)]
    tops = _items(getattr(scene, 'groups', None))
    if top is not None:
        tops, picked = [top], []
    if picked:
        def in_tree(t, g):
            return any(x is g for x, _ in _placements(t))
        tops = [t for t in tops if any(in_tree(t, g) for g in picked)]
    places, order, parents = {}, [], {}

    def walk_names(g, above, depth=0):
        if depth > 40:
            return
        for c in _kids(g):
            parents[id(c)] = above + [str(getattr(g, 'name', '') or '')]
            walk_names(c, parents[id(c)], depth + 1)
    for t in tops:
        walk_names(t, [])
        for g, m in _placements(t):
            if id(g) not in places:
                places[id(g)] = (g, m)
                order.append(id(g))
    if picked:
        want = set()
        for pg in picked:
            for g, _m in _placements(pg):
                want.add(id(g))
        order = [k for k in order if k in want]
    allp = []
    for k in order:
        g, m = places[k]
        for f in _items(getattr(getattr(g, 'mesh', None), 'faces', None)):
            for v in _items(getattr(f, 'vertices', None)):
                q = _pos3(v)
                if q is not None:
                    allp.append(_wmap(m, q))
    centre = _mid(allp) if allp else (0.0, 0.0, 0.0)
    out = []
    for k in order:
        g, m = places[k]
        mesh = getattr(g, 'mesh', None)
        if mesh is None or not _items(getattr(mesh, 'faces', None)):
            continue
        ext = getattr(g, 'ext', None)
        name = str(getattr(g, 'name', '') or 'Wall')
        lining = name.lower().startswith("arch lining")     # 4.9: printed flat, bent into the arch
        barrel = " - barrel" in name.lower()                 # 5.1: the curved underside of an arch
        if isinstance(ext, dict) and ext.get(NOT_WALL_KEY) and not (lining or barrel):
            continue
        last = name.lower().split(" - ")[-1]
        if any(w_ in nm_.lower() for nm_ in [name] + parents.get(k, []) for w_ in _NEVER_WALLS):
            continue
        if lining or barrel:
            pass
        elif "inside wall" in last:
            if not inside_walls:
                continue
        elif any(w_ in last for w_ in _NOT_WALLS):
            continue
        polys = _wall_polys(mesh, m)
        if barrel:                                # its ends are its biggest faces; the stone goes underneath
            ends = sorted((i for i, fd_ in enumerate(polys) if fd_['area'] > 0), key=lambda i: -polys[i]['area'])
            if len(ends) < 2:
                continue
            allq = [q for p_ in polys for q in p_['pts']]
            size = max(max(q[i] for q in allq) - min(q[i] for q in allq) for i in range(3))
            k_ = 0.001 if size < 50.0 else 1.0
            # its ends: the faces looking the way hardly any of the rest of it looks (its long curved
            # strips can be bigger than the ends, so not just the biggest face)
            def _score(i):
                c_ = polys[i]['n']
                return sum(abs(fd_['area']) * _vdot(fd_['n'], c_) ** 2 for fd_ in polys)
            e0 = min(ends, key=_score)
            a_ = polys[e0]
            b_ = next((i for i in ends if i != e0 and _vdot(polys[i]['n'], a_['n']) < -0.99), ends[1])
            ends = [e0] + [i for i in ends if i != e0]
            spans = sorted(max(q[i] for q in allq) - min(q[i] for q in allq) for i in range(3))
            zlo = min(q[2] for q in allq)
            stone = set()                         # its underside, shown brown in the picture
            for i, fd_ in enumerate(polys):
                if abs(_vdot(fd_['n'], a_['n'])) > 0.05 or fd_['n'][2] > 0.05:
                    continue
                if fd_['n'][2] < -0.98 and abs(_mid(fd_['pts'])[2] - zlo) < 1e-3 * (spans[1] or 1.0):
                    continue                      # a foot, standing on the pier
                stone.add(i)
            out.append({'name': name, 'group': g, 'm': m, 'mesh': mesh, 'polys': polys, 'front': ends[0],
                        'back': b_, 'face': ends[0], 'k': k_, 'barrel': True, 'stone': stone,
                        'length': spans[2] / k_, 'height': spans[1] / k_,
                        'done': bool(isinstance(ext, dict) and ext.get(DONE_KEY))})
            continue
        if lining:                                # lying flat: the top gets the stone (the side you see)
            ups = [i for i, fd_ in enumerate(polys) if fd_['area'] > 0 and fd_['n'][2] > 0.99]
            downs = [i for i, fd_ in enumerate(polys) if fd_['area'] > 0 and fd_['n'][2] < -0.99]
            if not ups or not downs:
                continue
            top_z = max(polys[i]['pts'][0][2] for i in ups)
            front = max((i for i in ups if abs(polys[i]['pts'][0][2] - top_z) < 1e-6 * (1 + abs(top_z))),
                        key=lambda i: polys[i]['area'])
            back = max(downs, key=lambda i: polys[i]['area'])
            allq = [q for p_ in polys for q in p_['pts']]
            size = max(max(q[i] for q in allq) - min(q[i] for q in allq) for i in range(3))
            k_ = 0.001 if size < 50.0 else 1.0
            out.append({'name': name, 'group': g, 'm': m, 'mesh': mesh, 'polys': polys, 'front': front,
                        'back': back, 'face': front, 'k': k_,
                        'length': (max(q[0] for q in allq) - min(q[0] for q in allq)) / k_,
                        'height': (max(q[1] for q in allq) - min(q[1] for q in allq)) / k_,
                        'done': bool(isinstance(ext, dict) and ext.get(DONE_KEY))})
            continue
        hint = None
        if isinstance(ext, dict):                 # 4.7: the plugin that made it says which way its outside looks
            try:
                hint = tuple(float(c) for c in ext.get(OUTSIDE_KEY))[:3]
                if len(hint) != 3 or not any(abs(c) > 1e-9 for c in hint):
                    hint = None
            except Exception:
                hint = None
        if hint:
            mid_ = _mid([q for fd_ in polys for q in fd_['pts']])
            got = _main_faces(polys, tuple(mid_[i] - hint[i] * 1e6 for i in range(3)), inside_faces)
        else:
            got = _main_faces(polys, centre, inside_faces)
        if got is None:
            continue
        front, back = got
        fd = polys[front]
        n_ = fd['n']
        along = _unit((-n_[1], n_[0], 0.0))
        xs = [_vdot(q, along) for q in fd['pts']]
        zs = [q[2] for q in fd['pts']]
        allq = [q for p in polys for q in p['pts']]
        size = max(max(q[i] for q in allq) - min(q[i] for q in allq) for i in range(3))
        k_ = 0.001 if size < 50.0 else 1.0           # model units for each real mm
        out.append({'name': name, 'group': g, 'm': m, 'mesh': mesh, 'polys': polys, 'front': front,
                    'back': back, 'face': front, 'k': k_,
                    'length': (max(xs) - min(xs)) / k_, 'height': (max(zs) - min(zs)) / k_,
                    'done': bool(isinstance(ext, dict) and ext.get(DONE_KEY)) or "realistic wall" in name.lower()})
    return out


def _paint_key(f):
    a = getattr(f, 'attrs', None)
    if not isinstance(a, dict):
        return None
    c = a.get('color') or a.get('colour')
    try:
        c = tuple(round(float(x), 3) for x in c) if c is not None else None
    except Exception:
        c = str(c)
    m = a.get('material')
    return (c, str(m) if m is not None else None)


def wall_mesh_data(wall):
    """The wall's triangles in the world, as (points, triangles, extra) with shared corners. extra is
    1 for a triangle of something built onto the wall - painted differently from the wall's face
    (windows, doors, sills, arches) - else 0."""
    pts, tris, extra, index = [], [], [], {}
    m = wall['m']
    main = _paint_key(wall['polys'][wall['face']]['obj'])

    def key_of(p):
        return (round(p[0], 7), round(p[1], 7), round(p[2], 7))
    for f in _items(getattr(wall['mesh'], 'faces', None)):
        is_extra = 1 if _paint_key(f) != main else 0
        for t in face_triangles(f):
            q = [_pos3(v) for v in t]
            if len(q) != 3 or any(x is None for x in q):
                continue
            ids = []
            for p in q:
                p = _wmap(m, p)
                kk = key_of(p)
                i = index.get(kk)
                if i is None:
                    i = index[kk] = len(pts)
                    pts.append([p[0], p[1], p[2]])
                ids.append(i)
            if len(set(ids)) == 3:
                tris.append(ids)
                extra.append(is_extra)
    return pts, tris, extra


# ---------------------------------------------------------------------------
# Bringing the finished walls back in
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
                cur = [line.strip()[1:].strip() or "Wall", []]
                objs.append(cur)
            elif parts[0] == 'v' and len(parts) >= 4:
                verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
            elif parts[0] == 'f' and len(parts) >= 4:
                if cur is None:
                    cur = ["Wall", []]
                    objs.append(cur)
                cur[1].append([int(t.split('/')[0]) - 1 for t in parts[1:]])
    return [(name, verts, faces) for name, faces in objs]


def _flat2(pts, n):
    """Corners turned into 2D on the face's own plane (dropping the biggest part of its normal)."""
    ax = max(range(3), key=lambda i: abs(n[i]))
    a, b = [i for i in range(3) if i != ax]
    return [(q[a], q[b]) for q in pts]


def _inside(x, y, poly):
    ins = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-30) + xi:
            ins = not ins
        j = i
    return ins


def copy_colours(plain, new_faces, verts):
    """Gives each face of the carved wall the colour (face paint) it had on the plain wall: faces
    that are still where they were (windows, doors, frames, the wall's ends) take their own colour,
    the new stone takes the wall's. Returns how many faces were given a colour."""
    g, m = plain
    orig, biggest = [], None
    for f in _items(getattr(getattr(g, 'mesh', None), 'faces', None)):
        a = getattr(f, 'attrs', None)
        a = dict(a) if isinstance(a, dict) else {}
        pts = [_wmap(m, q) for q in (_pos3(v) for v in _items(getattr(f, 'vertices', None))) if q is not None]
        if len(pts) < 3:
            continue
        holes = [[_wmap(m, q) for q in (_pos3(v) for v in _items(h)) if q is not None]
                 for h in _items(getattr(f, 'holes', None))]
        nv = _newell(pts)
        area = _vlen(nv) / 2.0
        n = _unit(nv)
        orig.append((n, _vdot(n, pts[0]), _flat2(pts, n), [_flat2(h, n) for h in holes if len(h) >= 3], a))
        if biggest is None or area > biggest[0]:
            biggest = (area, a)
    if not orig:
        return 0
    allq = [q for o in orig for q in o[2]]
    span = max(max(q[i] for q in allq) - min(q[i] for q in allq) for i in range(2)) or 1.0
    tol = span * 1e-4
    buckets = {}
    for o in orig:
        key = (round(o[0][0], 2), round(o[0][1], 2), round(o[0][2], 2), round(o[1] / tol))
        buckets.setdefault(key, []).append(o)
    wall_paint = biggest[1] if biggest else {}
    done = 0
    for nf, idx in new_faces:
        pts = [verts[i] for i in idx]
        n = _unit(_newell(pts))
        d = _vdot(n, pts[0])
        c = (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts), sum(q[2] for q in pts) / len(pts))
        paint = None
        k0 = (round(n[0], 2), round(n[1], 2), round(n[2], 2))
        for dk in (0, -1, 1):
            for o in buckets.get(k0 + (round(d / tol) + dk,), ()):
                cx, cy = _flat2([c], o[0])[0]
                if _inside(cx, cy, o[2]) and not any(_inside(cx, cy, h) for h in o[3]):
                    paint = o[4]
                    break
            if paint is not None:
                break
        if paint is None:
            paint = wall_paint
        if paint:
            try:
                nf.attrs = dict(paint)
                done += 1
            except Exception:
                pass
    return done


def soften_edges(mesh, max_angle=30.0):
    """Softens (hides and smooths) the edges between faces meeting at less than max_angle degrees -
    the crinkles in the stone - so it looks smooth, not a black mesh of lines. The edges round the
    bricks and joints, and the wall's corners, stay sharp. (As Gutters & Downpipes does it.)"""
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
            pts = [q for q in (_pos3(v) for v in _items(val(f, 'vertices'))) if q is not None]
            nrm = _unit(_newell(pts)) if len(pts) >= 3 else None
            if nrm is None or _vlen(nrm) < 0.5:
                q = _pos3(val(f, 'normal')) if val(f, 'normal') is not None else None
                nrm = _unit(q) if q else None
            normals[k] = nrm
        return normals[k]
    cos_lim = math.cos(math.radians(max_angle))
    soft = 0
    for e in _items(val(mesh, 'edges')):
        fs = _items(val(e, 'faces'))
        if len(fs) != 2:
            continue
        n1, n2 = normal_of(fs[0]), normal_of(fs[1])
        if n1 is None or n2 is None:
            continue
        if _vdot(n1, n2) >= cos_lim:
            try:
                e.soft = True
                soft += 1
            except Exception:
                pass
    return soft


BACK_MODES = [("Leave the plain walls as they are", 'leave'), ("Hide the plain walls", 'hide'),
              ("Replace the plain walls with the carved ones", 'replace')]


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


def _owner_list(scene, g):
    """The list a group sits in (the model's top list, or the children of the group it's in)."""
    try:
        from core.history import group_owner_list
        return group_owner_list(scene, g)
    except Exception:
        pass
    if g in _items(getattr(scene, 'groups', None)):
        return scene.groups
    for top in _items(getattr(scene, 'groups', None)):
        for pg, _m in _placements(top):
            for attr in ('children', 'groups'):
                kids = getattr(pg, attr, None)
                if isinstance(kids, list) and any(k is g for k in kids):
                    return kids
    return None


def find_plain_wall(scene, name, lo, hi):
    """The plain wall a carved wall was made from: same name, and the carved wall fits inside it.
    (group, world matrix) or None."""
    base = name
    if base.endswith(")") and " (" in base:
        head, tail = base.rsplit(" (", 1)
        if tail[:-1].isdigit():
            base = head
    span = max(hi[i] - lo[i] for i in range(3)) or 1.0
    tol = span * 0.03
    best = None
    for top in _items(getattr(scene, 'groups', None)):
        for g, m in _placements(top):
            if str(getattr(g, 'name', '') or '') != base:
                continue
            ext = getattr(g, 'ext', None)
            if isinstance(ext, dict) and ext.get(DONE_KEY):
                continue
            pts = [_wmap(m, q) for f in _items(getattr(getattr(g, 'mesh', None), 'faces', None))
                   for q in (_pos3(v) for v in _items(getattr(f, 'vertices', None))) if q is not None]
            if not pts:
                continue
            glo = [min(q[i] for q in pts) for i in range(3)]
            ghi = [max(q[i] for q in pts) for i in range(3)]
            if any(lo[i] < glo[i] - tol or hi[i] > ghi[i] + tol for i in range(3)):
                continue
            score = sum(abs(lo[i] - glo[i]) + abs(hi[i] - ghi[i]) for i in range(3))
            if best is None or score < best[0]:
                best = (score, g, m)
    return (best[1], best[2]) if best else None


def bring_back(viewport, path, mode='leave', prefix="Realistic wall - "):
    """Puts the finished walls in the model, one group each, where the plain walls are, and leaves,
    hides or replaces the plain walls (mode). Returns (message, warning)."""
    objs = read_obj(path)
    report = {'groups': 0, 'faces': 0, 'lost': 0, 'replaced': 0, 'unmatched': 0}
    to_hide = []

    def mutate(scene):
        from core.mesh import Mesh
        from core.group import Group
        for name, verts, faces in objs:
            target = Mesh()
            shared = {}

            def P(i):
                # one corner shared by every face that uses it, so IngeTrazo knows which faces meet
                v = shared.get(i)
                if v is None:
                    v = shared[i] = VertexWrapper(*verts[i])
                return v
            made = 0
            span = max((max(q[i] for q in verts) - min(q[i] for q in verts)) for i in range(3)) if verts else 1.0
            flat_tol = max(span * 1e-6, 1e-9) * 10
            split = []
            for f in faces:                                   # a face that isn't flat: as its triangles
                if len(f) > 3:
                    pts = [verts[i] for i in f]
                    nrm = _unit(_newell(pts))
                    c0 = pts[0]
                    if any(abs(_vdot(_vsub(q, c0), nrm)) > flat_tol for q in pts):
                        split += [[f[0], f[k], f[k + 1]] for k in range(1, len(f) - 1)]
                        continue
                split.append(f)
            new_faces = []                                  # (face, its corners) - for the colours
            for f in split:
                nf = None
                try:
                    nf = target.add_face([P(i) for i in f])
                except Exception:
                    nf = None
                if nf is None and len(f) > 3:
                    for k in range(1, len(f) - 1):          # IngeTrazo wouldn't take it whole: triangles
                        tri = [f[0], f[k], f[k + 1]]
                        try:
                            tf = target.add_face([P(i) for i in tri])
                            if tf is not None:
                                made += 1
                                new_faces.append((tf, tri))
                            else:
                                report['lost'] += 1
                        except Exception:
                            report['lost'] += 1
                    continue
                if nf is None:
                    report['lost'] += 1
                else:
                    made += 1
                    new_faces.append((nf, f))
            if not made:
                continue
            used = sorted(set(i for f in split for i in f))
            lo = [min(verts[i][k] for i in used) for k in range(3)]
            hi = [max(verts[i][k] for i in used) for k in range(3)]
            plain = find_plain_wall(scene, name, lo, hi)
            if mode in ('hide', 'replace') and plain is None:
                report['unmatched'] += 1
            if plain is not None:
                try:
                    report['coloured'] = report.get('coloured', 0) + copy_colours(plain, new_faces, verts)
                except Exception as e:
                    print("%s: colours: %s" % (PLUGIN_NAME, e))
            owner = _owner_list(scene, plain[0]) if (plain and mode == 'replace') else None
            gname = (str(plain[0].name) if owner is not None else "%s%s" % (prefix, name))
            try:
                g = Group(target, name=gname)
            except TypeError:
                g = Group(gname)
                g.mesh = target
            try:
                g.name = gname
                ext = getattr(g, 'ext', None)
                if isinstance(ext, dict):
                    ext[DONE_KEY] = 1
            except Exception:
                pass
            if owner is not None:
                old, m_old = plain
                # the carved wall is in the model's places: turn it back by what the groups it's
                # going into do, so it lands where the plain wall was
                own = _as_matrix(getattr(old, 'xform', None))
                ok_ = True
                if m_old is None:
                    parent = None                       # nothing moved or turned: no change needed
                elif own is None:
                    parent = m_old
                else:
                    io = _inverse(own)
                    parent = (m_old * io) if io is not None else None
                    ok_ = io is not None
                inv = _inverse(parent) if parent is not None else None
                if parent is not None and inv is None:
                    ok_ = False
                if ok_:
                    if inv is not None:
                        try:
                            g.xform = inv
                        except Exception:
                            pass
                    for attr in ('layer', 'material'):
                        try:
                            setattr(g, attr, getattr(old, attr))
                        except Exception:
                            pass
                    idx = next(i for i, x in enumerate(owner) if x is old)
                    owner[idx] = g
                    try:
                        scene.selection.discard(old)
                    except Exception:
                        pass
                    report['replaced'] += 1
                    owner = 'done'
            if owner != 'done':
                if hasattr(scene, 'add_group'):
                    scene.add_group(g)
                elif hasattr(scene, 'groups') and isinstance(scene.groups, list):
                    scene.groups.append(g)
                else:
                    raise RuntimeError("Could not add the wall to the model.")
                if plain is not None and mode in ('hide', 'replace'):
                    to_hide.append(plain[0])
            report['groups'] += 1
            report['faces'] += made
            for fn in ('recompute_normals', 'update_normals', 'rebuild', 'invalidate'):
                mm = getattr(target, fn, None)
                if callable(mm):
                    try:
                        mm()
                    except Exception:
                        pass
            try:
                report['soft'] = report.get('soft', 0) + soften_edges(target)
            except Exception as e:
                print("%s: softening: %s" % (PLUGIN_NAME, e))
        if not report['groups']:
            raise RuntimeError("None of the faces could be made.")

    h = viewport.history
    for a in ('last_error', 'last_rejected'):
        try:
            setattr(h, a, None)
        except Exception:
            pass
    try:
        h.execute(SnapshotImport(mutate))
        err = getattr(h, 'last_error', None) or getattr(h, 'last_rejected', None)
        if err:
            raise RuntimeError(str(err))
    except Exception as e:
        return "Bringing the wall back failed: %s" % e, True
    hidden = 0
    if to_hide:
        try:
            from core.history import HideCommand
            h.execute(HideCommand(to_hide, True))
        except Exception as e:
            print("%s: Hide didn't take (%s) - doing it by hand" % (PLUGIN_NAME, e))
        for e in to_hide:
            if not getattr(e, 'hidden', False):
                try:
                    e.hidden = True
                except Exception:
                    pass
            hidden += bool(getattr(e, 'hidden', False))
    try:
        viewport.scene.version += 1
    except Exception:
        pass
    try:
        viewport.notify_scene_changed()
    except Exception:
        pass
    n = report['groups']
    msg = "Brought back %d wall%s (%d faces)." % (n, "" if n == 1 else "s", report['faces'])
    if report['replaced']:
        msg += " Replaced %d plain wall%s (Undo puts %s back)." % (
            report['replaced'], "" if report['replaced'] == 1 else "s", "it" if report['replaced'] == 1 else "them")
    if hidden:
        msg += " Hid %d plain wall%s (Show/Hide or Undo shows %s again)." % (
            hidden, "" if hidden == 1 else "s", "it" if hidden == 1 else "them")
    if mode == 'leave':
        msg += " The plain wall%s still there." % (" is" if n == 1 else "s are")
    if report['unmatched']:
        msg += " %d plain wall%s couldn't be found (renamed or moved?) - %s left as %s." % (
            report['unmatched'], "" if report['unmatched'] == 1 else "s",
            "it's" if report['unmatched'] == 1 else "they're", "it was" if report['unmatched'] == 1 else "they were")
    if report['lost']:
        msg += " %d tiny faces were too small for IngeTrazo and left out." % report['lost']
    return msg, False


# ---------------------------------------------------------------------------
# Make a roller (version 4.4): the stone pattern turned inside out and wrapped round a cylinder,
# to roll a stone wall into clay, DAS or foam. Done here in IngeTrazo - no 3D program needed.
# Sizes are the printed roller's own mm (it's a tool, printed at 100%, not scaled down).
# ---------------------------------------------------------------------------
ROLLER_SCALES = [("1:80", 80.0), ("OO (1:76.2)", 76.2), ("HO (1:87)", 87.0), ("TT (1:120)", 120.0), ("N (1:148)", 148.0),
                 ("N (1:160)", 160.0), ("O (1:43.5)", 43.5), ("O (1:48)", 48.0), ("G (1:22.5)", 22.5),
                 ("1:12 (dolls house)", 12.0), ("1:24 (dolls house)", 24.0), ("Full size (1:1)", 1.0)]
ROLLER_DETAIL = [("Fine - resin (0.1 mm)", 0.10), ("Normal (0.15 mm)", 0.15), ("Coarse - FDM (0.25 mm)", 0.25)]
ROLLER_DEFAULTS = {'scale': 80.0, 'diameter': 30.0, 'width': 50.0, 'depth': 0.6, 'hole': 6.0, 'cell': 0.15,
                   'tile_w': 2500.0, 'tile_h': 2500.0, 'to_model': False}


def _height_grid(path, nu, nv, light_out=True):
    """The picture as nu x nv heights 0..1 (one whole picture). 1 = the parts that stand out on the wall."""
    from PySide6.QtGui import QImage
    img = QImage(path)
    if img.isNull():
        raise ValueError("IngeTrazo can't read %s - use a PNG or JPG picture (an EXR height picture needs "
                         "the 3D program)." % os.path.basename(path))
    img = img.convertToFormat(QImage.Format_Grayscale16).scaled(nu, nv, Qt.IgnoreAspectRatio,
                                                                    Qt.SmoothTransformation)
    img = img.convertToFormat(QImage.Format_Grayscale16)
    rows = []
    bpl = img.bytesPerLine()
    try:
        raw = bytes(img.constBits())
    except Exception:
        raw = bytes(img.constBits().asstring(img.sizeInBytes()))
    import struct
    for y in range(nv):
        line = raw[y * bpl: y * bpl + nu * 2]
        rows.append(list(struct.unpack('<%dH' % nu, line)))
    lo = min(min(r) for r in rows)
    hi = max(max(r) for r in rows)
    span = float(hi - lo) or 1.0
    out = []
    for r in rows:
        if light_out:
            out.append([(v - lo) / span for v in r])
        else:
            out.append([(hi - v) / span for v in r])
    return out


def roller_sizes(o):
    """Works out the roller: a whole number of pictures round it, so the pattern meets with no join."""
    tile_u = o['tile_w'] / float(o['scale'])            # one picture, round the roller, printed mm
    tile_v = o['tile_h'] / float(o['scale'])            # and along it
    if tile_u < 1.0 or tile_v < 1.0:
        raise ValueError("At this scale one picture is under 1 mm on the roller - pick a bigger picture size "
                         "or a bigger scale.")
    k = max(1, int(round(math.pi * o['diameter'] / tile_u)))
    dia = k * tile_u / math.pi
    cell = max(0.05, float(o['cell']))
    pu = max(8, int(round(tile_u / cell)))               # points round one picture
    pv = max(8, int(round(tile_v / cell)))               # points along one picture
    nu = k * pu
    nv = max(2, int(round(o['width'] / (tile_v / pv))) + 1)
    return {'k': k, 'dia': dia, 'tile_u': tile_u, 'tile_v': tile_v, 'pu': pu, 'pv': pv, 'nu': nu, 'nv': nv,
            'dz': tile_v / pv, 'width': (nv - 1) * tile_v / pv}


def roller_mesh(picture, o, light_out=True, progress=None):
    """(points, triangles, sizes): a closed solid, its axis up (Z), standing on the bed at Z = 0."""
    s = roller_sizes(o)
    hole = max(0.0, float(o.get('hole', 0.0)))
    R = s['dia'] / 2.0
    depth = max(0.0, float(o['depth']))
    if depth >= R - (hole / 2.0) - 1.0:
        raise ValueError("The pattern is too deep for a roller this size - make it shallower or the roller "
                         "bigger.")
    if hole and hole / 2.0 >= R - depth - 1.0:
        raise ValueError("The hole is too big - it would leave less than 1 mm of roller.")
    grid = _height_grid(picture, s['pu'], s['pv'], light_out)
    nu, nv, pu, pv = s['nu'], s['nv'], s['pu'], s['pv']
    cs = [math.cos(2 * math.pi * i / nu) for i in range(nu)]
    sn = [math.sin(2 * math.pi * i / nu) for i in range(nu)]
    pts = []
    for j in range(nv):                                  # the patterned outside, ring by ring
        z = j * s['dz']
        row = grid[(pv - 1) - (j % pv)]                  # picture's top at the top of the roller
        for i in range(nu):
            r = R - depth * row[i % pu]                 # the stones sink in, the joints stand proud
            pts.append((r * cs[i], r * sn[i], z))
        if progress and j % 50 == 0:
            progress(j / float(nv))
    tris = []
    for j in range(nv - 1):
        a0, b0 = j * nu, (j + 1) * nu
        for i in range(nu):
            i2 = (i + 1) % nu
            tris.append((a0 + i, a0 + i2, b0 + i2))
            tris.append((a0 + i, b0 + i2, b0 + i))
    top_z = (nv - 1) * s['dz']
    if hole > 0:
        rh = hole / 2.0
        ib = len(pts)
        for i in range(nu):
            pts.append((rh * cs[i], rh * sn[i], 0.0))
        it = len(pts)
        for i in range(nu):
            pts.append((rh * cs[i], rh * sn[i], top_z))
        top0 = (nv - 1) * nu
        for i in range(nu):
            i2 = (i + 1) % nu
            tris.append((i, ib + i2, i2))               # bottom end ring
            tris.append((i, ib + i, ib + i2))
            tris.append((top0 + i, top0 + i2, it + i2)) # top end ring
            tris.append((top0 + i, it + i2, it + i))
            tris.append((ib + i, it + i2, ib + i2))     # the hole's wall
            tris.append((ib + i, it + i, it + i2))
    else:
        cb = len(pts)
        pts.append((0.0, 0.0, 0.0))
        ct = len(pts)
        pts.append((0.0, 0.0, top_z))
        top0 = (nv - 1) * nu
        for i in range(nu):
            i2 = (i + 1) % nu
            tris.append((cb, i2, i))
            tris.append((ct, top0 + i, top0 + i2))
    s['width'] = top_z
    return pts, tris, s


def _tri_normal(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return nx / ln, ny / ln, nz / ln


def write_stl(path, pts, tris, name="Roller"):
    import struct
    with open(path, "wb") as fh:
        fh.write(("Eddy's Model Works - %s" % name).encode("ascii", "replace")[:80].ljust(80, b" "))
        fh.write(struct.pack("<I", len(tris)))
        pk = struct.Struct("<12fH").pack
        for a, b, c in tris:
            A, B, C = pts[a], pts[b], pts[c]
            fh.write(pk(*_tri_normal(A, B, C), *A, *B, *C, 0))


def write_obj(path, pts, tris, name="Roller"):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("o %s\n" % name)
        for p in pts:
            fh.write("v %.5f %.5f %.5f\n" % p)
        for a, b, c in tris:
            fh.write("f %d %d %d\n" % (a + 1, b + 1, c + 1))


def make_roller(picture, o, folder, light_out=True, progress=None):
    """Makes the roller's STL (and a lighter OBJ for the model if asked). Returns (stl, obj or None, sizes)."""
    if not picture or not os.path.isfile(picture):
        raise ValueError("Choose a picture of a wall first (Picture page).")
    os.makedirs(folder, exist_ok=True)
    pts, tris, s = roller_mesh(picture, o, light_out, progress)
    base = os.path.splitext(os.path.basename(picture))[0]
    scale_name = next((n.split(" ")[0] for n, v in ROLLER_SCALES if abs(v - o['scale']) < 1e-6), "1-%g" % o['scale'])
    stem = "Roller - %s - %s - %.0f x %.0f mm" % (base, scale_name, s['dia'], s['width'])
    stem = "".join(c for c in stem if c.isalnum() or c in " -_.").strip()
    stl = os.path.join(folder, stem + ".stl")
    write_stl(stl, pts, tris, stem)
    obj = None
    if o.get('to_model'):
        light = dict(o, cell=max(0.4, o['cell'] * 3))   # a lighter copy, so IngeTrazo stays quick
        p2, t2, _s2 = roller_mesh(picture, light, light_out)
        obj = os.path.join(folder, stem + " (model copy).obj")
        write_obj(obj, p2, t2, "Roller")
    s['tris'] = len(tris)
    return stl, obj, s


# ---------------------------------------------------------------------------
# Wall pictures online: Poly Haven's free (CC0) textures, through its public API
# ---------------------------------------------------------------------------
PH_API = "https://api.polyhaven.com"
PH_AGENT = "EddysModelWorks-RealisticWall/%s (IngeTrazo plugin)" % VERSION
PH_KINDS = [("Walls", ("wall",)), ("Brick", ("brick",)), ("Stone and rock", ("rock", "cobblestone", "sandstone")),
            ("Plaster and concrete", ("plaster-concrete", "plaster", "concrete")), ("Roofing", ("roofing",)),
            ("Wood", ("wood",)), ("Everything", ())]
PH_SIZES = [("2K (quick)", "2k"), ("4K (good)", "4k"), ("8K (very fine, big files)", "8k")]
DEFAULT_PICTURES = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Wall Pictures")


def ph_get(url, timeout=30):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": PH_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def ph_list():
    """{id: info} of every texture on Poly Haven."""
    return json.loads(ph_get(PH_API + "/assets?t=textures").decode("utf-8"))


def ph_thumb_url(aid, size=128):
    return "https://cdn.polyhaven.com/asset_img/thumbs/%s.png?width=%d&height=%d" % (aid, size, size)


def ph_pick(entries, kind_cats, words):
    """The ids to show: in one of kind_cats (or all), with every typed word in the name or tags,
    most downloaded first."""
    words = [w for w in (words or "").lower().split() if w]
    out = []
    for aid, e in entries.items():
        cats = [c.lower() for c in (e.get("categories") or [])]
        if kind_cats and not any(c in cats for c in kind_cats):
            continue
        if kind_cats and ("floor" in cats or "road" in cats) and "wall" not in cats:
            continue                                     # floors and pavements: no use on a wall
        text = " ".join([aid, str(e.get("name", ""))] + [str(t) for t in (e.get("tags") or [])] + cats).lower()
        if all(w in text for w in words):
            out.append(aid)
    out.sort(key=lambda a: -int(entries[a].get("download_count") or 0))
    return out


def ph_download(aid, res, folder, progress=None):
    """Downloads the height picture (and the colour photo, if there is one) into folder.
    Returns (height picture path, colour photo path or None)."""
    files = json.loads(ph_get(PH_API + "/files/" + aid).decode("utf-8"))

    def url_of(kind, fmts):
        k = files.get(kind) or {}
        r = k.get(res) or k.get("4k") or k.get("2k") or (list(k.values())[0] if k else {})
        for f in fmts:
            if isinstance(r, dict) and isinstance(r.get(f), dict) and r[f].get("url"):
                return r[f]["url"]
        return None
    disp = url_of("Displacement", ("png", "jpg", "exr"))
    diff = url_of("Diffuse", ("jpg", "png"))
    if not disp:
        raise RuntimeError("That one has no height picture to carve from - pick another.")
    os.makedirs(folder, exist_ok=True)
    got = []
    for url in (disp, diff):
        if not url:
            got.append(None)
            continue
        path = os.path.join(folder, url.split("/")[-1].split("?")[0])
        if not os.path.isfile(path):
            if progress:
                progress("Downloading %s..." % os.path.basename(path))
            data = ph_get(url, timeout=120)
            tmp = path + ".part"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, path)
        got.append(path)
    return got[0], got[1]


class OnlinePictures(QDialog):
    """Browse Poly Haven's free wall pictures and download one."""
    def __init__(self, folder, parent=None):
        super().__init__(parent)
        from PySide6.QtWidgets import QListView
        import queue
        self.setWindowTitle("Wall pictures online - Poly Haven (free, CC0)")
        self.resize(760, 620)
        self.folder = folder
        self.entries = {}
        self.result = None            # (height picture, colour photo, [width, height] mm)
        self.q = queue.Queue()
        self._busy = False
        self._thumbs_wanted = []
        lay = QVBoxLayout(self)
        info = QLabel("Free wall, brick and stone pictures from polyhaven.com (CC0 - free for anything). Click "
                      "one and click Download: the height picture and its colour photo go into your wall "
                      "pictures folder, and it's picked for you.")
        info.setWordWrap(True)
        lay.addWidget(info)
        row = QHBoxLayout()
        self.cb_kind = QComboBox()
        for label, _c in PH_KINDS:
            self.cb_kind.addItem(label)
        self.ed_find = QLineEdit()
        self.ed_find.setPlaceholderText("Search (castle, old, red, rough...)")
        self.cb_size = QComboBox()
        for label, key in PH_SIZES:
            self.cb_size.addItem(label, key)
        self.cb_size.setCurrentIndex(1)
        row.addWidget(QLabel("Show:"))
        row.addWidget(self.cb_kind)
        row.addWidget(self.ed_find, 1)
        row.addWidget(QLabel("Size:"))
        row.addWidget(self.cb_size)
        lay.addLayout(row)
        self.lst = QListWidget()
        self.lst.setViewMode(QListView.IconMode)
        self.lst.setIconSize(QSize(128, 128))
        self.lst.setGridSize(QSize(146, 168))
        self.lst.setResizeMode(QListView.Adjust)
        self.lst.setMovement(QListView.Static)
        self.lst.setWordWrap(True)
        self.lst.setUniformItemSizes(True)
        self.lst.setSpacing(4)
        lay.addWidget(self.lst, 1)
        self.lbl = QLabel("Getting the list...")
        self.lbl.setWordWrap(True)
        lay.addWidget(self.lbl)
        brow = QHBoxLayout()
        self.b_get = QPushButton("Download")
        self.b_get.setDefault(True)
        b_close = QPushButton("Close")
        brow.addStretch(1)
        brow.addWidget(self.b_get)
        brow.addWidget(b_close)
        lay.addLayout(brow)
        self.b_get.clicked.connect(self.download)
        self.lst.itemDoubleClicked.connect(lambda *_: self.download())
        self.lst.currentItemChanged.connect(self.show_info)
        b_close.clicked.connect(self.reject)
        self.cb_kind.currentIndexChanged.connect(self.fill)
        self.ed_find.textChanged.connect(self.fill)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(100)
        self.run(lambda: ("list", ph_list()))

    def run(self, job):
        import threading

        def work():
            try:
                self.q.put(job())
            except Exception as e:
                self.q.put(("error", e))
        threading.Thread(target=work, daemon=True).start()

    def poll(self):
        from PySide6.QtGui import QIcon, QPixmap
        import queue
        for _ in range(20):
            try:
                kind, data = self.q.get_nowait()
            except queue.Empty:
                break
            if kind == "list":
                self.entries = data
                self.fill()
            elif kind == "thumb":
                aid, raw = data
                pm = QPixmap()
                if raw and pm.loadFromData(raw):
                    pm = self._square(pm)
                    for i in range(self.lst.count()):
                        it = self.lst.item(i)
                        if it.data(Qt.UserRole) == aid:
                            it.setIcon(QIcon(pm))
                            break
            elif kind == "say":
                self.lbl.setText(data)
            elif kind == "done":
                self._busy = False
                self.b_get.setEnabled(True)
                self.result = data
                self.accept()
            elif kind == "error":
                self._busy = False
                self.b_get.setEnabled(True)
                self.lbl.setText("<span style='color:#b00'>Couldn't reach Poly Haven: %s. Check the internet "
                                 "connection and try again.</span>" % data)

    def _square(self, pm, side=128):
        """The picture fitted into a square of its own, so every slot is the same size."""
        from PySide6.QtGui import QPixmap, QPainter
        out = QPixmap(side, side)
        out.fill(Qt.transparent)
        sc = pm.scaled(side, side, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        p = QPainter(out)
        p.drawPixmap((side - sc.width()) // 2, (side - sc.height()) // 2, sc)
        p.end()
        return out

    def _blank(self, side=128):
        from PySide6.QtGui import QPixmap, QPainter, QColor
        if getattr(self, '_blank_pm', None) is None:
            pm = QPixmap(side, side)
            pm.fill(Qt.transparent)
            p = QPainter(pm)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(215, 215, 215))
            p.drawEllipse(8, 8, side - 16, side - 16)
            p.end()
            self._blank_pm = pm
        return self._blank_pm

    def fill(self, *_):
        from PySide6.QtGui import QIcon
        if not self.entries:
            return
        cats = PH_KINDS[max(0, self.cb_kind.currentIndex())][1]
        ids = ph_pick(self.entries, cats, self.ed_find.text())
        self.lst.clear()
        for aid in ids[:300]:
            e = self.entries[aid]
            it = QListWidgetItem(QIcon(self._blank()), str(e.get("name") or aid))
            it.setData(Qt.UserRole, aid)
            it.setSizeHint(QSize(146, 168))
            it.setTextAlignment(Qt.AlignHCenter | Qt.AlignTop)
            dims = e.get("dimensions") or []
            if len(dims) >= 2:
                it.setToolTip("%s - %.1f x %.1f m of wall" % (e.get("name", aid), dims[0] / 1000.0, dims[1] / 1000.0))
            self.lst.addItem(it)
        self.lbl.setText("%d pictures. Click one to see more about it." % len(ids))
        wanted = list(ids[:300])

        def thumbs():
            for aid in wanted:
                try:
                    self.q.put(("thumb", (aid, ph_get(ph_thumb_url(aid), timeout=20))))
                except Exception:
                    pass
            return ("say", "%d pictures. Click one to see more about it." % len(wanted))
        self.run(thumbs)

    def show_info(self, it, *_):
        if it is None:
            return
        e = self.entries.get(it.data(Qt.UserRole)) or {}
        dims = e.get("dimensions") or []
        size = " - shows %.1f x %.1f m of wall" % (dims[0] / 1000.0, dims[1] / 1000.0) if len(dims) >= 2 else ""
        self.lbl.setText("<b>%s</b>%s<br>%s" % (e.get("name", ""), size, e.get("description", "")))

    def download(self):
        it = self.lst.currentItem()
        if it is None or self._busy:
            if it is None:
                self.lbl.setText("Click a picture first.")
            return
        aid = it.data(Qt.UserRole)
        res = self.cb_size.currentData() or "4k"
        folder = self.folder
        dims = (self.entries.get(aid) or {}).get("dimensions") or []
        self._busy = True
        self.b_get.setEnabled(False)
        self.lbl.setText("Downloading %s (%s)..." % (it.text(), res.upper()))

        def job():
            disp, diff = ph_download(aid, res, folder, progress=lambda t: self.q.put(("say", t)))
            return ("done", (disp, diff, dims))
        self.run(job)


# ---------------------------------------------------------------------------
# The Blender side: written beside each job and run by Blender
# ---------------------------------------------------------------------------
BLENDER_SCRIPT = r'''# Eddy's Model Works - Realistic Wall, Blender side.
# Run by the Realistic Wall plugin:  blender --python ed3d_realistic_wall_blender.py -- job.json
# Works the same way as the "My realistic wall" Geometry Nodes file: a fine grid is pushed
# in and out by the wall picture (light = stands out, dark = sunk in), then that shape is
# cut out of the wall face. Openings, ends and edges keep the stone shape.
# Works with Blender 3.x to 5.x (no importers/exporters used - the mesh comes in as JSON).

import json, math, os, sys

try:
    import bpy, bmesh
    import numpy as np
    IN_BLENDER = True
except ImportError:          # lets the maths be tested without Blender
    import numpy as np
    IN_BLENDER = False

MAX_POINTS = 600_000         # most points per wall, unless the job says otherwise


# ---------------------------------------------------------------- maths (no Blender)
def unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def face_axes(normal):
    """u runs along the wall, v runs up it, n points out of the face."""
    n = unit(normal)
    up = np.array([0.0, 0.0, 1.0])
    if abs(n @ up) > 0.95:               # face lying flat (top of a wall) - use Y as 'up'
        up = np.array([0.0, 1.0, 0.0])
    u = unit(np.cross(up, n))
    v = np.cross(n, u)
    return u, v, n


def face_extent(verts, normal, plane_point, tol):
    """Corners (in u, v) of all wall points lying in the chosen face's plane."""
    u, v, n = face_axes(normal)
    P = np.asarray(verts, float)
    d0 = float(np.asarray(plane_point, float) @ n)
    on = np.abs(P @ n - d0) < tol
    if not on.any():
        raise ValueError("No wall points found on the chosen face")
    pu, pv = P[on] @ u, P[on] @ v
    return (pu.min(), pu.max(), pv.min(), pv.max()), d0


def gray_from_rgba(px):
    """px: (h, w, 4) floats 0..1 -> (h, w) brightness."""
    return px[..., 0] * 0.299 + px[..., 1] * 0.587 + px[..., 2] * 0.114


def box_blur(img, r):
    if r <= 0:
        return img
    k = 2 * r + 1
    pad = np.pad(img, r, mode="wrap")
    c = pad.cumsum(0).cumsum(1)
    c = np.pad(c, ((1, 0), (1, 0)))
    s = c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]
    return s / (k * k)


def sample_wrap(img, x, y):
    """Bilinear sample, repeating picture. x, y in picture widths (any value)."""
    h, w = img.shape
    fx = (x % 1.0) * w - 0.5
    fy = (y % 1.0) * h - 0.5
    x0 = np.floor(fx).astype(int); y0 = np.floor(fy).astype(int)
    tx = fx - x0; ty = fy - y0
    x0 %= w; y0 %= h
    x1 = (x0 + 1) % w; y1 = (y0 + 1) % h
    a = img[y0, x0] * (1 - tx) + img[y0, x1] * tx
    b = img[y1, x0] * (1 - tx) + img[y1, x1] * tx
    return a * (1 - ty) + b * ty


def normalise(img):
    lo, hi = np.percentile(img, 1), np.percentile(img, 99)
    if hi - lo < 1e-6:
        return np.zeros_like(img)
    return np.clip((img - lo) / (hi - lo), 0, 1)


def protect_mask(tris, axes, d0, depth, gu, gv):
    """Grid points behind anything standing out of the face (a window or sill built in, a pier):
    the face is left plain there, so nothing gets cut loose. tris: (T, 3, 3) wall triangles."""
    u, v, n = axes
    nu, nv = len(gu), len(gv)
    mask = np.zeros((nv, nu), bool)
    if tris is None or len(tris) == 0:
        return mask
    tol = max(depth * 0.05, 1e-9)
    dn = tris @ n                                           # (T, 3) how far out each corner is
    out_ = (dn > d0 + tol).any(1)                           # stands out of the face
    shallow = ((dn < d0 - tol) & (dn > d0 - depth - tol)).all(1)   # sunk in less than the stones go
    pick = tris[out_ | shallow]
    if len(pick) == 0:
        return mask
    du = (gu[-1] - gu[0]) / max(nu - 1, 1)
    dv = (gv[-1] - gv[0]) / max(nv - 1, 1)
    PU, PV = pick @ u, pick @ v                             # (T, 3) each
    for a, b in zip(PU, PV):
        i0 = max(0, int(math.floor((a.min() - gu[0]) / du)) - 1)
        i1 = min(nu - 1, int(math.ceil((a.max() - gu[0]) / du)) + 1)
        j0 = max(0, int(math.floor((b.min() - gv[0]) / dv)) - 1)
        j1 = min(nv - 1, int(math.ceil((b.max() - gv[0]) / dv)) + 1)
        if i1 < i0 or j1 < j0:
            continue
        X, Y = np.meshgrid(gu[i0:i1 + 1], gv[j0:j1 + 1])
        x0, y0 = a[0], b[0]
        e1 = (a[1] - x0, b[1] - y0); e2 = (a[2] - x0, b[2] - y0)
        det = e1[0] * e2[1] - e1[1] * e2[0]
        if abs(det) < 1e-9 * max(du, dv) ** 2:              # edge-on (seen side-on): along its edges
            for k in range(3):
                ax_, ay_ = a[k], b[k]
                bx_, by_ = a[(k + 1) % 3], b[(k + 1) % 3]
                steps = int(max(abs(bx_ - ax_) / du, abs(by_ - ay_) / dv) * 2) + 2
                t = np.linspace(0.0, 1.0, steps)
                ii = np.clip(np.round((ax_ + (bx_ - ax_) * t - gu[0]) / du).astype(int), 0, nu - 1)
                jj = np.clip(np.round((ay_ + (by_ - ay_) * t - gv[0]) / dv).astype(int), 0, nv - 1)
                mask[jj, ii] = True
            continue
        px, py = X - x0, Y - y0
        l1 = (px * e2[1] - py * e2[0]) / det
        l2 = (e1[0] * py - e1[1] * px) / det
        slack = 0.5 * max(du, dv) / max(math.sqrt(abs(det)), 1e-12)
        inside = (l1 >= -slack) & (l2 >= -slack) & (l1 + l2 <= 1 + slack)
        mask[j0:j1 + 1, i0:i1 + 1] |= inside
    # one more point all round, so the stones don't undercut its edges
    m = mask.copy()
    m[1:, :] |= mask[:-1, :]; m[:-1, :] |= mask[1:, :]
    m[:, 1:] |= mask[:, :-1]; m[:, :-1] |= mask[:, 1:]
    return m


def value_noise(x, y, seed):
    """Smooth random values 0..1 (one blob about every 1 unit of x, y)."""
    rng = np.random.default_rng(int(seed) + 12345)
    N = 64
    table = rng.random((N, N))
    xi = np.floor(x).astype(int); yi = np.floor(y).astype(int)
    tx = x - xi; ty = y - yi
    tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
    xi %= N; yi %= N
    x1 = (xi + 1) % N; y1 = (yi + 1) % N
    a = table[yi, xi] * (1 - tx) + table[yi, x1] * tx
    b = table[y1, xi] * (1 - tx) + table[y1, x1] * tx
    return a * (1 - ty) + b * ty


def hide_repeats(img, sx, sy, amount, seed, want_mix=False):
    """The picture, with a second copy (moved and mirrored) mixed in in big soft patches, so the
    repeats don't show. Where the copies meet, the higher stone wins (no blurry mush).
    With want_mix, also how much of the second copy shows at each point (for the colours)."""
    h1 = sample_wrap(img, sx, sy)
    if amount <= 0:
        return (h1, np.zeros_like(h1)) if want_mix else h1
    h2 = sample_wrap(img, -sx + MIRROR_SHIFT, sy)                   # mirrored and slid along (courses stay level)
    n = value_noise(sx / 1.7 + 3.1, sy / 1.7 + 7.3, seed)   # patches about 1.7 pictures across
    n = n * 0.6 + value_noise(sx / 0.7, sy / 0.7, seed + 1) * 0.4
    w2 = np.clip((n - (1.0 - amount * 0.5)) / 0.08 + 0.5, 0.0, 1.0)   # amount 1: about half each
    w1 = 1.0 - w2
    a, b = h1 + w1, h2 + w2
    top = np.maximum(a, b) - 0.25
    r1 = np.maximum(a - top, 0.0); r2 = np.maximum(b - top, 0.0)
    h = (h1 * r1 + h2 * r2) / (r1 + r2 + 1e-9)
    return (h, r2 / (r1 + r2 + 1e-9)) if want_mix else h


MIRROR_SHIFT = 0.37      # the second copy: mirrored, and slid along this much of a picture


def colour_picture_for(path):
    """For a height picture (name_disp_4k.png) with its colour photo beside it (name_diff_4k.jpg),
    the colour photo's path - else None."""
    folder, fn = os.path.split(path)
    low = fn.lower()
    for w in HEIGHT_WORDS:
        i = low.find(w)
        if i < 0:
            continue
        stem, rest = low[:i], os.path.splitext(low[i + len(w):])[0]
        try:
            names = os.listdir(folder)
        except Exception:
            return None
        best = None
        for other in names:
            o = other.lower()
            if not o.startswith(stem) or other == fn:
                continue
            for cw in COLOUR_WORDS:
                if o.startswith(stem + cw) and o.endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp")):
                    score = (os.path.splitext(o[len(stem + cw):])[0] == rest, o.endswith((".jpg", ".jpeg")))
                    if best is None or score > best[0]:
                        best = (score, os.path.join(folder, other))
        return best[1] if best else None
    return None


_mids = {}


def otsu_level(img):
    """The brightness that best splits the picture into joints (dark) and bricks (light)."""
    key = (id(img), img.shape)
    if key in _mids:
        return _mids[key]
    hist, edges = np.histogram(img[::4, ::4], bins=128, range=(0.0, 1.0))
    p = hist / max(hist.sum(), 1)
    w = np.cumsum(p)
    mu = np.cumsum(p * (edges[:-1] + edges[1:]) / 2)
    between = (mu[-1] * w - mu) ** 2 / np.maximum(w * (1 - w), 1e-12)
    level = float((edges[:-1] + edges[1:])[int(np.argmax(between))] / 2)
    _mids.clear()
    _mids[key] = level
    return level


def crisp_picture(img, amount):
    """Sharper steps from the bricks down into the joints, flatter brick faces - judged against the
    wall round each brick, so big hollows and bulges in the wall stay. amount 0..1."""
    if amount <= 0:
        return img
    key = ("crisp", id(img), img.shape, round(amount, 3))
    if key in _mids:
        return _mids[key]
    r = max(3, img.shape[1] // 48)                         # about a brick or two across
    low = box_blur(img, r)
    high = img - low
    sd = float(high.std()) or 1e-6
    g = 1.0 + 5.0 * amount
    sharp = np.tanh(g * high / (1.5 * sd)) * (1.5 * sd)
    out = normalise((1.0 - amount) * img + amount * (low + sharp))
    for k_ in [k for k in _mids if k[0] == "crisp"]:
        del _mids[k_]
    _mids[key] = out
    return out


HEIGHT_WORDS = ("_disp", "_displacement", "_height", "_heightmap", "_bump")
COLOUR_WORDS = ("_diff", "_diffuse", "_col", "_color", "_colour", "_albedo", "_basecolor", "_base_color")


def height_picture_for(path):
    """For a colour photo (name_diff_4k.jpg) with its height picture beside it (name_disp_4k.png),
    the height picture's path - else None."""
    folder, fn = os.path.split(path)
    low = fn.lower()
    for w in COLOUR_WORDS:
        i = low.find(w)
        if i < 0:
            continue
        stem, rest = low[:i], os.path.splitext(low[i + len(w):])[0]
        try:
            names = os.listdir(folder)
        except Exception:
            return None
        best = None
        for other in names:
            o = other.lower()
            if not o.startswith(stem) or other == fn:
                continue
            for hw in HEIGHT_WORDS:
                if o.startswith(stem + hw):
                    score = (os.path.splitext(o[len(stem + hw):])[0] == rest, o.endswith((".png", ".tif", ".tiff", ".exr")))
                    if best is None or score > best[0]:
                        best = (score, os.path.join(folder, other))
        return best[1] if best else None
    return None


def loose_parts(loop_start, loop_total, vidx, nverts):
    """Which separate piece each face belongs to (faces sharing a corner are one piece): an array
    of labels, one per face."""
    parent = np.arange(nverts)

    def find(a):
        root = a
        while parent[root] != root:
            root = parent[root]
        while parent[a] != root:
            parent[a], a = root, parent[a]
        return root
    for s0, n0 in zip(loop_start, loop_total):
        vs = vidx[s0:s0 + n0]
        r0 = find(int(vs[0]))
        for v in vs[1:]:
            r = find(int(v))
            if r != r0:
                parent[r] = r0
    return np.array([find(int(vidx[s0])) for s0 in loop_start])


def body_label(labels, face_pts, normal, d0, tol):
    """The piece that is the wall itself: the one with the most face lying flat on the face being
    carved (windows, doors and sills built onto it are the other pieces)."""
    n = np.asarray(normal, float)
    best, score = None, {}
    for lab, pts in zip(labels, face_pts):
        P = np.asarray(pts, float)
        if len(P) < 3 or np.abs(P @ n - d0).max() > tol:
            continue
        a = np.zeros(3)
        for i in range(1, len(P) - 1):
            a += np.cross(P[i] - P[0], P[i + 1] - P[0])
        score[lab] = score.get(lab, 0.0) + abs(float(a @ n)) / 2.0
    if score:
        best = max(score, key=score.get)
    return best


def relief_grid(extent, d0, axes, img, job, tris=None):
    """The stone surface as heights on a grid over the face: (gu, gv, W, kept plain, detail got).
    W is how far along the normal each point is (d0 = the wall's face, d0 - depth = deepest)."""
    u0, u1, v0, v1 = extent
    depth = float(job["depth"])
    tw, th = float(job["tile_width"]), float(job["tile_height"])
    res = max(8, int(job.get("detail", 120)))
    nu = max(2, int(math.ceil((u1 - u0) / tw * res)) + 1)
    nv = max(2, int(math.ceil((v1 - v0) / th * res)) + 1)
    cap_pts = int(job.get("max_points") or MAX_POINTS)
    if nu * nv > cap_pts:
        s_ = math.sqrt(cap_pts / (nu * nv))
        nu = max(2, int(nu * s_)); nv = max(2, int(nv * s_))
    gu = np.linspace(u0, u1, nu)
    gv = np.linspace(v0, v1, nv)
    UU, VV = np.meshgrid(gu, gv)
    sx = (UU - float(job.get("offset_x", 0.0))) / tw
    sy = (VV - float(job.get("offset_y", 0.0))) / th
    img = crisp_picture(img, float(job.get("crisp", 0.0)))
    h = hide_repeats(img, sx, sy, float(job.get("mix", 0.0)), job.get("seed", 1))
    if job.get("invert"):
        h = 1.0 - h
    keep = protect_mask(tris, axes, d0, depth, gu, gv)
    h[keep] = 1.0
    W = d0 - depth * (1.0 - h)
    across = (nu - 1) / max((u1 - u0) / tw, 1e-9)
    relief_grid.keep = keep
    return gu, gv, W, int(keep.sum()), across


def near_edges(gu, gv, segs, reach=0.6):
    """Grid points closer than 'reach' of a step to any of the 2D segments (the face's own edges) -
    left out so no point lands on an edge."""
    nu, nv = len(gu), len(gv)
    du = (gu[-1] - gu[0]) / max(nu - 1, 1)
    dv = (gv[-1] - gv[0]) / max(nv - 1, 1)
    mask = np.zeros((nv, nu), bool)
    for (ax, ay), (bx, by) in segs:
        steps = int(max(abs(bx - ax) / du, abs(by - ay) / dv) * 3) + 2
        t = np.linspace(0.0, 1.0, steps)
        x = ax + (bx - ax) * t
        y = ay + (by - ay) * t
        fi = (x - gu[0]) / du
        fj = (y - gv[0]) / dv
        for oi in (0, 1):
            for oj in (0, 1):
                ii = np.floor(fi).astype(int) + oi
                jj = np.floor(fj).astype(int) + oj
                ok = (ii >= 0) & (ii < nu) & (jj >= 0) & (jj < nv)
                ii, jj = ii[ok], jj[ok]
                close = (np.abs(gu[ii] - x[ok]) < du * reach) & (np.abs(gv[jj] - y[ok]) < dv * reach)
                mask[jj[close], ii[close]] = True
    return mask


def build_cutter(extent, d0, axes, img, job, tris=None):
    """Closed block: top is the stone relief, it reaches out past the face.
    Returns verts (N,3) and faces (list of tuples)."""
    u, v, n = axes
    u0, u1, v0, v1 = extent
    depth = float(job["depth"])
    tw, th = float(job["tile_width"]), float(job["tile_height"])
    res = max(8, int(job.get("detail", 120)))            # points across one picture
    margin = max(depth, 1e-6) * 0.5
    u0 -= margin; u1 += margin; v0 -= margin; v1 += margin
    nu = max(2, int(math.ceil((u1 - u0) / tw * res)) + 1)
    nv = max(2, int(math.ceil((v1 - v0) / th * res)) + 1)
    cap_pts = int(job.get("max_points") or MAX_POINTS)
    if nu * nv > cap_pts:                                 # keep it to a sensible size
        s = math.sqrt(cap_pts / (nu * nv))
        nu = max(2, int(nu * s)); nv = max(2, int(nv * s))
    gu = np.linspace(u0, u1, nu)
    gv = np.linspace(v0, v1, nv)
    UU, VV = np.meshgrid(gu, gv)                          # (nv, nu)
    sx = (UU - float(job.get("offset_x", 0.0))) / tw
    sy = (VV - float(job.get("offset_y", 0.0))) / th
    img = crisp_picture(img, float(job.get("crisp", 0.0)))
    h = hide_repeats(img, sx, sy, float(job.get("mix", 0.0)), job.get("seed", 1))
    if job.get("invert"):
        h = 1.0 - h
    keep = protect_mask(tris, axes, d0, depth, gu, gv)
    h[keep] = 1.0                                         # plain face behind things that stand out
    eps = depth * 0.01
    W = d0 + eps - depth * (1.0 - h)                      # white stays at the face, black is sunk in
    top = d0 + depth * 0.5                                # cutter reaches just past the face
    grid = (UU[..., None] * u + VV[..., None] * v + W[..., None] * n).reshape(-1, 3)

    # ring of boundary points, raised to 'top'
    ring = ([(0, i) for i in range(nu)] + [(j, nu - 1) for j in range(1, nv)] +
            [(nv - 1, i) for i in range(nu - 2, -1, -1)] + [(j, 0) for j in range(nv - 2, 0, -1)])
    ring_idx = [j * nu + i for j, i in ring]
    cap = grid[ring_idx] + 0.0
    cap = cap - np.outer(cap @ n, n) + top * n
    verts = np.vstack([grid, cap])
    base = len(grid)
    # relief surface (faces into the wall), as an array of quads
    J, I = np.meshgrid(np.arange(nv - 1), np.arange(nu - 1), indexing="ij")
    r0 = (J * nu + I).ravel()
    quads = np.stack([r0, r0 + nu, r0 + nu + 1, r0 + 1], 1)
    m = len(ring_idx)
    ri = np.array(ring_idx)
    k = np.arange(m)
    sides = np.stack([ri, ri[(k + 1) % m], base + (k + 1) % m, base + k], 1)   # sides
    faces = [quads, sides, np.arange(base, base + m)[None, :]]                  # + flat top cap
    across = (nu - 1) / max((u1 - u0) / tw, 1e-9)        # the detail it really came out at
    return verts, faces, (nu, nv, int(keep.sum()), across)


# ---------------------------------------------------------------- Blender part
# Each carved wall keeps its plain wall (hidden, in the "Realistic Wall - plain walls" collection),
# so it can be carved again with new settings from the Realistic Wall panel (N sidebar).
PLAIN_COLL = "Realistic Wall - plain walls"
_pictures = {}


def load_picture(path, blur):
    key = (os.path.normcase(os.path.abspath(path)), int(blur))
    if key in _pictures:
        return _pictures[key]
    im = bpy.data.images.load(path, check_existing=True)
    w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    g = gray_from_rgba(px.reshape(h, w, 4))
    g = normalise(box_blur(g, int(blur)))
    _pictures.clear()
    _pictures[key] = g
    return g


def build_mesh(name, verts, faces, face_ints=None):
    """A mesh from points and faces. faces: a list of tuples, or a list of numpy arrays each
    holding faces with the same number of corners (fast, for big grids). face_ints: {name: one
    number per face} kept with the faces (set before Blender tidies the mesh)."""
    me = bpy.data.meshes.new(name)
    verts = np.asarray(verts, dtype=np.float64)
    if faces and isinstance(faces[0], np.ndarray):
        loops = np.concatenate([f.ravel() for f in faces]).astype(np.int32)
        sizes = np.concatenate([np.full(len(f), f.shape[1], np.int32) for f in faces])
    else:
        loops = np.array([i for f in faces for i in f], np.int32)
        sizes = np.array([len(f) for f in faces], np.int32)
    starts = np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32)
    try:
        me.vertices.add(len(verts))
        me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
        me.loops.add(len(loops))
        me.loops.foreach_set("vertex_index", loops)
        me.polygons.add(len(sizes))
        me.polygons.foreach_set("loop_start", starts)
        try:
            me.polygons.foreach_set("loop_total", sizes)      # Blender 3.x needs this
        except Exception:
            pass
        me.update(calc_edges=True)
    except Exception as e:                                    # the slow way
        print("Realistic Wall: quick mesh build failed (%s), using from_pydata" % e)
        bpy.data.meshes.remove(me)
        me = bpy.data.meshes.new(name)
        fl = [tuple(int(i) for i in loops[s_:s_ + n_]) for s_, n_ in zip(starts, sizes)]
        me.from_pydata([tuple(p) for p in verts], [], fl)
    for an, vals in (face_ints or {}).items():
        if len(vals) == len(me.polygons):
            try:
                at = me.attributes.new(an, 'INT', 'FACE')
                at.data.foreach_set("value", np.asarray(vals, dtype=np.int32))
            except Exception as e:
                print("Realistic Wall: %s: %s" % (an, e))
    me.validate()
    me.update()
    return me


def make_object(name, me, coll=None):
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def tidy_mesh(me, recalc=True):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()


def close_gaps(me):
    """Joins a wall's edges up where one face has a corner part way along another face's edge (an
    arch meeting a straight wall, say), so the wall is a closed solid and Blender's quick cut works
    on it. Returns how many edges are still open (0 = closed)."""
    bm = bmesh.new()
    bm.from_mesh(me)
    try:
        co = [v.co for v in bm.verts]
        size = max((max(c[i] for c in co) - min(c[i] for c in co)) for i in range(3)) if co else 1.0
        tol = max(size * 2e-6, 1e-9)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=tol)
        for _round in range(4):
            bnd = [e for e in bm.edges if len(e.link_faces) == 1]
            if not bnd or len(bnd) > 4000:
                break
            pts = list({v for e in bnd for v in e.verts})
            splits = 0
            for e in bnd:
                if not e.is_valid:
                    continue
                va, vb = e.verts
                a, b = va.co.copy(), vb.co.copy()
                ab = b - a
                L2 = ab.length_squared
                if L2 < tol * tol:
                    continue
                on = []
                for v in pts:
                    if not v.is_valid or v is va or v is vb:
                        continue
                    t = (v.co - a).dot(ab) / L2
                    if t <= 1e-6 or t >= 1 - 1e-6:
                        continue
                    if (a + ab * t - v.co).length < tol * 5:
                        on.append((t, v))
                if not on:
                    continue
                on.sort(key=lambda x: x[0])
                cur, origin, done_t = e, va, 0.0
                for t, v in on:
                    fac = (t - done_t) / max(1.0 - done_t, 1e-12)
                    ne, nv = bmesh.utils.edge_split(cur, origin, fac)
                    nv.co = v.co.copy()
                    cur = ne if vb in ne.verts else cur
                    if vb not in cur.verts:
                        cur = next((x for x in nv.link_edges if vb in x.verts), cur)
                    origin, done_t = nv, t
                    splits += 1
            if not splits:
                break
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=tol * 5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        still = sum(1 for e in bm.edges if not e.is_manifold)
        bm.to_mesh(me)
    except Exception as ex:
        print("Realistic Wall: closing gaps:", ex)
        still = -1
    bm.free()
    me.update()
    return still


def shade_flat(me):
    try:
        me.shade_flat()                                   # Blender 4.1 and later
        return
    except Exception:
        pass
    try:
        me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
    except Exception:
        pass


def mesh_triangles(me):
    try:
        me.calc_loop_triangles()
    except Exception:
        pass                                # Blender works them out by itself now
    n = len(me.loop_triangles)
    idx = np.empty(n * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", idx)
    co = np.empty(len(me.vertices) * 3, dtype=np.float64)
    me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)[idx.reshape(-1, 3)]


def split_body(me, normal, point_or_d0, tol):
    """(the wall itself, everything built onto it) as two meshes - or (None, None) if the wall is
    all one piece."""
    np_ = len(me.polygons)
    if not np_:
        return None, None
    att = me.attributes.get("rw_extra")
    if att is not None and att.domain == 'FACE':
        marks = np.empty(np_, np.int32)
        att.data.foreach_get("value", marks)
        if 0 < marks.sum() < np_:
            print("Realistic Wall: %d faces painted as windows and doors kept aside" % int(marks.sum()))
            return (_part(me, marks == 0, me.name + " body"),     # openings stay open
                    _part(me, marks != 0, me.name + " extras"))
    ls = np.empty(np_, np.int32); lt = np.empty(np_, np.int32)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    labels = loose_parts(ls, lt, vi, len(me.vertices))
    if len(set(labels.tolist())) < 2:
        return None, None
    co = mesh_points(me)
    d0 = float(point_or_d0)
    face_pts = [co[vi[a:a + b]] for a, b in zip(ls, lt)]
    n = np.array(face_axes(normal)[2])
    body = body_label(labels, face_pts, n, d0, tol)
    if body is None:
        return None, None
    keep = labels == body
    print("Realistic Wall: %d pieces built onto the wall kept aside while it's carved" %
          (len(set(labels.tolist())) - 1))
    return _part(me, keep, me.name + " body"), _part(me, ~keep, me.name + " extras")


def _part(me, mask, name, fill=False):
    """The faces of me picked by mask, as a new mesh. With fill, holes left where other faces were
    taken away (behind a window's frame or arch) are filled flat, so the wall is a closed solid."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    gone = [f for f, k in zip(bm.faces, mask) if not k]
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    if fill:
        try:
            bnd = [e for e in bm.edges if e.is_boundary]
            if bnd:
                made = bmesh.ops.holes_fill(bm, edges=bnd, sides=0).get("faces", [])
                if made:
                    bmesh.ops.triangulate(bm, faces=made)
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                print("Realistic Wall: filled %d holes behind windows and doors" % len(made))
        except Exception as e:
            print("Realistic Wall: filling holes:", e)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    return out


def mesh_points(me):
    co = np.empty(len(me.vertices) * 3, dtype=np.float64)
    me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def inside_grid(gu, gv, segs):
    """Which grid points are inside the face's outline (its edges as 2D segments, even-odd rule,
    so window openings count as outside)."""
    nu, nv = len(gu), len(gv)
    inside = np.zeros((nv, nu), bool)
    if not segs:
        return inside
    S = np.array(segs, float)                       # (k, 2, 2)
    ax, ay, bx, by = S[:, 0, 0], S[:, 0, 1], S[:, 1, 0], S[:, 1, 1]
    for j, y in enumerate(gv):
        hit = (ay > y) != (by > y)
        if not hit.any():
            continue
        xs = np.sort(ax[hit] + (y - ay[hit]) * (bx[hit] - ax[hit]) / (by[hit] - ay[hit]))
        inside[j] = (np.searchsorted(xs, gu) % 2) == 1
    return inside


def _point_inside_faces(x, y, faces, U, V):
    """Is the point (on the face's plane, in u, v) on one of these faces?"""
    for idx in faces:
        xs, ys = U[idx], V[idx]
        if not (xs.min() <= x <= xs.max() and ys.min() <= y <= ys.max()):
            continue
        c = False
        n_ = len(idx)
        for i in range(n_):
            ax, ay, bx, by = xs[i], ys[i], xs[(i + 1) % n_], ys[(i + 1) % n_]
            if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
                c = not c
        if c:
            return True
    return False


def _point_inside(x, y, segs):
    c = 0
    for (ax, ay), (bx, by) in segs:
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c += 1
    return c % 2 == 1


def front_rebuild(co, polys, pnormals, axes, d0, tol, gu, gv, W, cdt):
    """The wall with its front face rebuilt from the relief grid. Only the face's real outline (its
    edges and openings) is kept as it was - inside it the stone runs freely (no straight lines across
    it from how the flat face was split into triangles). co: points (N,3); polys: index arrays;
    cdt(points, edges, eps) -> (out points, out faces, where each came from). Returns (points, face
    blocks, new points count) - or None if there's no front face."""
    u, v, n = axes
    nV = len(co)
    d = co @ n
    front, rest = [], []
    for idx, pn in zip(polys, pnormals):
        if pn @ n > 0.999 and np.abs(d[idx] - d0).max() < tol:
            front.append(idx)
        else:
            rest.append(idx)
    if not front:
        return None
    count = {}
    for idx in front:
        for a, b in zip(idx, np.roll(idx, -1)):
            key = (min(int(a), int(b)), max(int(a), int(b)))
            count[key] = count.get(key, 0) + 1
    outline = [k for k, c in count.items() if c == 1]
    U = co @ u
    Vv = co @ v
    segs = [((U[a], Vv[a]), (U[b], Vv[b])) for a, b in outline]
    # 5.1: a join across the face (two parts of the face not sharing their corners along it, like where
    # a face wall is made of two pieces) isn't an edge: stone on both sides of it, so it's left out -
    # it showed as a plain line up the wall
    size_ = max(float(np.ptp(U)), float(np.ptp(Vv)), 1e-9)
    e_ = size_ * 1e-4
    seam = set()
    for k_, ((ax, ay), (bx, by)) in zip(outline, segs):
        L_ = math.hypot(bx - ax, by - ay)
        if L_ < 1e-12:
            continue
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        px, py = -(by - ay) / L_ * e_, (bx - ax) / L_ * e_
        if _point_inside_faces(mx + px, my + py, front, U, Vv) and _point_inside_faces(mx - px, my - py, front, U, Vv):
            seam.add(k_)
    if seam:
        keep_v = {i for k_ in outline if k_ not in seam for i in k_}
        for idx in rest:
            keep_v.update(int(i) for i in idx)
        outline = [k_ for k_ in outline if k_ not in seam]
        segs = [((U[a], Vv[a]), (U[b], Vv[b])) for a, b in outline]
        print("Realistic Wall: %d joins across the face left out" % len(seam))
        fv = sorted(keep_v & {int(i) for idx in front for i in idx})
    else:
        fv = sorted({int(i) for idx in front for i in idx})
    keep = inside_grid(gu, gv, segs) & ~near_edges(gu, gv, segs)
    plain = getattr(relief_grid, "keep", None)
    if plain is not None and plain.shape == keep.shape and plain.any():
        inner = plain.copy()                         # plain behind windows: flat, no points needed
        inner[1:, :] &= plain[:-1, :]; inner[:-1, :] &= plain[1:, :]
        inner[:, 1:] &= plain[:, :-1]; inner[:, :-1] &= plain[:, 1:]
        keep &= ~inner
    UU, VV = np.meshgrid(gu, gv)
    pick = keep.ravel()
    gx, gy, gw = UU.ravel()[pick], VV.ravel()[pick], W.ravel()[pick]
    nf = len(fv)
    fv_arr = np.array(fv, dtype=np.int64)
    pts2 = [(float(U[i]), float(Vv[i])) for i in fv] + list(zip(gx.tolist(), gy.tolist()))
    where = {i: j for j, i in enumerate(fv)}
    edges_in = [(where[a], where[b]) for a, b in outline]
    eps = max((gu[-1] - gu[0]), (gv[-1] - gv[0])) * 1e-7
    o_co, o_faces, o_orig_v = cdt(pts2, edges_in, eps)
    src = np.fromiter((min(x) if x else -1 for x in o_orig_v), dtype=np.int64, count=len(o_orig_v))
    is_orig = (src >= 0) & (src < nf)
    is_grid = src >= nf
    vmap = np.empty(len(src), np.int64)
    vmap[is_orig] = fv_arr[src[is_orig]]
    newi = np.flatnonzero(~is_orig)
    vmap[newi] = nV + np.arange(len(newi))
    new_pts = np.empty((len(newi), 3))
    g_of_new = is_grid[newi]
    g = src[newi[g_of_new]] - nf
    new_pts[g_of_new] = (gx[g][:, None] * u + gy[g][:, None] * v + gw[g][:, None] * n)
    for k in np.flatnonzero(~g_of_new):              # a point the triangulation added on the face
        c2 = o_co[newi[k]]
        new_pts[k] = c2[0] * u + c2[1] * v + d0 * n
    T = np.array([f for f in o_faces if len(f) == 3], dtype=np.int64).reshape(-1, 3)
    touch = is_grid[T].any(1)
    ok_rows = touch.copy()
    for r in np.flatnonzero(~touch):                 # only the face's own corners: inside or a hole?
        f = T[r]
        cx = (o_co[f[0]][0] + o_co[f[1]][0] + o_co[f[2]][0]) / 3.0
        cy = (o_co[f[0]][1] + o_co[f[1]][1] + o_co[f[2]][1]) / 3.0
        ok_rows[r] = _point_inside(cx, cy, segs)
    new_faces = vmap[T[ok_rows]]
    verts = np.vstack([co, new_pts]) if len(new_pts) else co
    blocks = [new_faces] if len(new_faces) else []
    by_len = {}
    for idx in rest:
        by_len.setdefault(len(idx), []).append(list(idx))
    blocks += [np.array(v_, dtype=np.int64) for v_ in by_len.values()]
    return verts, blocks, len(new_pts)


def blender_cdt(pts2, edges_in, eps):
    from mathutils.geometry import delaunay_2d_cdt
    try:
        out = delaunay_2d_cdt(pts2, edges_in, [], 0, eps)          # plain pairs of numbers: quicker
    except Exception:
        from mathutils import Vector
        out = delaunay_2d_cdt([Vector(p) for p in pts2], edges_in, [], 0, eps)
    return out[0], out[2], out[3]


def carve_front(ob, img, job, keep_tris, normal, d0, extent, tol):
    """Carves the wall by rebuilding its front face: fine points pushed in by the picture, joined to
    the wall's own edges and openings (Blender's constrained triangulation). Needs no closed solid and
    no cut, so it's quick whatever is built onto the wall. Returns (ok, size)."""
    axes = face_axes(normal)
    me = ob.data
    co = mesh_points(me)
    np_ = len(me.polygons)
    ls = np.empty(np_, np.int32); lt = np.empty(np_, np.int32)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    pn = np.empty(np_ * 3, np.float64)
    me.polygons.foreach_get("normal", pn)
    polys = [vi[a:a + b] for a, b in zip(ls, lt)]
    gu, gv, W, kept, across = relief_grid(extent, d0, axes, img, job, keep_tris)
    res = front_rebuild(co, polys, pn.reshape(-1, 3), axes, d0, tol, gu, gv, W, blender_cdt)
    if res is None:
        return False, (0, 0, 0, 0)
    verts, blocks, added = res
    built = build_mesh(ob.name, verts, blocks)
    old = ob.data
    ob.data = built
    if old.users == 0:
        bpy.data.meshes.remove(old)
    print("Realistic Wall: front face rebuilt - %d points" % added)
    return True, (len(gu), len(gv), kept, across)


def _opening_faces(co, polys, pnormals, axes, d0, extent, tol, reach, ends=False):
    """The faces round the inside of an opening or arch: square to the face, looking into the gap
    (not out past the wall's own ends, top or bottom), and not facing up (a sill or the top of a
    pier, where something else sits). With ends, the wall's upright ends too (where it's seen
    end on, like a face wall at the end of a bridge). Index list into polys."""
    u, v, n = axes
    u0, u1, v0, v1 = extent
    m = max(u1 - u0, v1 - v0) * 1e-4
    out = []
    for k, (idx, pn) in enumerate(zip(polys, pnormals)):
        if abs(pn @ n) > 0.05 or pn @ v > 0.3:
            continue
        c = co[idx].mean(0)
        if c @ n > d0 + tol:                        # stands out of the face
            continue
        pu, pv = c @ u + (pn @ u) * reach, c @ v + (pn @ v) * reach
        if u0 + m < pu < u1 - m and v0 + m < pv < v1 - m:
            out.append(k)
        elif ends and abs(pn @ v) < 0.3 and v0 + m < pv < v1 - m:
            out.append(k)                           # an end of the wall
    return out


def _runs(faces, polys, pnormals=None, smooth=None):
    """The faces split into joined-up runs (sharing an edge). With smooth, only joined across an edge
    where the faces turn by less than that (normals' dot above it), so a sharp corner splits them."""
    owner = {}
    for k in faces:
        idx = polys[k]
        for a, b in zip(idx, np.roll(idx, -1)):
            owner.setdefault((min(int(a), int(b)), max(int(a), int(b))), []).append(k)
    parent = {k: k for k in faces}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for ks in owner.values():
        for k in ks[1:]:
            if smooth is not None and float(pnormals[ks[0]] @ pnormals[k]) < smooth:
                continue
            ra, rb = find(ks[0]), find(k)
            if ra != rb:
                parent[ra] = rb
    groups = {}
    for k in faces:
        groups.setdefault(find(k), []).append(k)
    return list(groups.values())


def unroll_run(co, polys, pnormals, run, axes, d0):
    """Lays a run of faces round an arch out flat: s = how far round the curve, t = how far in from
    the face. Returns (s per point, t per point, curve points (K,2), curve normals (K,2), curve
    lengths (K,)) - or None if it isn't a single curve swept straight through the wall."""
    u, v, n = axes
    U, V = co @ u, co @ v
    size = max(np.ptp(U), np.ptp(V), 1e-9)
    q = size * 1e-6
    vids = sorted({int(i) for k in run for i in polys[k]})
    key = {i: (int(round(U[i] / q)), int(round(V[i] / q))) for i in vids}
    nbr, nsum = {}, {}
    for k in run:
        idx = polys[k]
        p2 = np.array([pnormals[k] @ u, pnormals[k] @ v])
        for a, b in zip(idx, np.roll(idx, -1)):
            ka, kb = key[int(a)], key[int(b)]
            nsum[ka] = nsum.get(ka, 0) + p2
            if ka != kb:
                nbr.setdefault(ka, set()).add(kb)
                nbr.setdefault(kb, set()).add(ka)
    if not nbr or any(len(x) > 2 for x in nbr.values()):
        return None
    ends = [k_ for k_, x in nbr.items() if len(x) == 1]
    if len(ends) != 2:
        return None                                  # a closed ring (a round hole) - left plain
    chain = [ends[0]]
    prev = None
    while True:
        nxt = [x for x in nbr[chain[-1]] if x != prev]
        if not nxt:
            break
        prev = chain[-1]
        chain.append(nxt[0])
        if len(chain) > len(nbr):
            return None
    if len(chain) != len(nbr):
        return None
    P = np.array([(a * q, b * q) for a, b in chain])
    L = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    N = np.array([nsum.get(k_, np.zeros(2)) for k_ in chain], float)
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    where = {k_: j for j, k_ in enumerate(chain)}
    s = np.zeros(len(co)); t = np.zeros(len(co))
    for i in vids:
        s[i] = L[where[key[i]]]
        t[i] = d0 - co[i] @ n
    return s, t, P, N, L


def openings_rebuild(co, polys, pnormals, axes, d0, extent, tol, img, job, cdt, pick=None):
    """The insides of the arches (and openings) rebuilt with the stone pushed into them, the same way
    the front face is: each run of faces round an arch is laid out flat, a fine grid of points pushed
    in by the picture (its courses running through the wall, like the stones of an arch ring) is
    joined to the run's own edges, and wrapped back round the curve. The edges where it meets the face
    and the back stay where they were, so it joins up. Returns (points, face blocks, strip face
    count, how many runs) or None if there's nothing to do."""
    u, v, n = axes
    depth = float(job["depth"])
    tw, th = float(job["tile_width"]), float(job["tile_height"])
    res = max(8, int(job.get("detail", 120)))
    if pick is None:
        pick = _opening_faces(co, polys, pnormals, axes, d0, extent, tol, max(depth, tol) * 2.0,
                              bool(job.get("ends", True)))
    if not pick:
        return None
    nV = len(co)
    new_pts, new_faces, gone, runs, st_pts = [], [], set(), 0, []
    cap_pts = int(job.get("max_points") or MAX_POINTS)
    for run in _runs(pick, polys):
        got = unroll_run(co, polys, pnormals, run, axes, d0)
        if got is None:
            continue
        s, t, P, N, L = got
        count = {}
        for k in run:
            idx = polys[k]
            for a, b in zip(idx, np.roll(idx, -1)):
                kk = (min(int(a), int(b)), max(int(a), int(b)))
                count[kk] = count.get(kk, 0) + 1
        outline = [k_ for k_, c in count.items() if c == 1]
        fv = sorted({int(i) for k in run for i in polys[k]})
        segs = [((s[a], t[a]), (s[b], t[b])) for a, b in outline]
        s1 = L[-1]
        t0, t1 = float(t[fv].min()), float(t[fv].max())
        if s1 <= 0 or t1 - t0 <= depth * 0.5:
            continue
        ns = max(2, int(math.ceil(s1 / th * res)) + 1)
        nt = max(2, int(math.ceil((t1 - t0) / tw * res)) + 1)
        if ns * nt > cap_pts:
            k_ = math.sqrt(cap_pts / (ns * nt))
            ns = max(2, int(ns * k_)); nt = max(2, int(nt * k_))
        gs = np.linspace(0.0, s1, ns)
        gt = np.linspace(t0, t1, nt)
        keep = inside_grid(gs, gt, segs) & ~near_edges(gs, gt, segs)
        if not keep.any():
            continue
        SS, TT = np.meshgrid(gs, gt)
        # the picture's courses run through the wall (along t), as an arch ring's stones do
        sx = (TT - float(job.get("offset_x", 0.0))) / tw
        sy = (SS - float(job.get("offset_y", 0.0))) / th
        h = hide_repeats(crisp_picture(img, float(job.get("crisp", 0.0))), sx, sy,
                         float(job.get("mix", 0.0)), job.get("seed", 1) + 7)
        if job.get("invert"):
            h = 1.0 - h
        sel = keep.ravel()
        gx, gy, gh = SS.ravel()[sel], TT.ravel()[sel], h.ravel()[sel]
        # round the curve: where each grid point is, and which way is 'into the stone' there
        j = np.clip(np.searchsorted(L, gx, side="right") - 1, 0, len(L) - 2)
        f = (gx - L[j]) / np.maximum(L[j + 1] - L[j], 1e-12)
        cu = P[j, 0] + (P[j + 1, 0] - P[j, 0]) * f
        cv = P[j, 1] + (P[j + 1, 1] - P[j, 1]) * f
        nn = N[j] * (1 - f)[:, None] + N[j + 1] * f[:, None]
        nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]
        sink = depth * (1.0 - gh)
        g3 = ((cu - nn[:, 0] * sink)[:, None] * u + (cv - nn[:, 1] * sink)[:, None] * v +
              (d0 - gy)[:, None] * n)
        nf = len(fv)
        fv_arr = np.array(fv, dtype=np.int64)
        pts2 = [(float(s[i]), float(t[i])) for i in fv] + list(zip(gx.tolist(), gy.tolist()))
        where = {i: k for k, i in enumerate(fv)}
        edges_in = [(where[a], where[b]) for a, b in outline]
        eps = max(s1, t1 - t0) * 1e-7
        o_co, o_faces, o_orig_v = cdt(pts2, edges_in, eps)
        src = np.fromiter((min(x) if x else -1 for x in o_orig_v), dtype=np.int64, count=len(o_orig_v))
        is_orig = (src >= 0) & (src < nf)
        is_grid = src >= nf
        base = nV + sum(len(p) for p in new_pts)
        vmap = np.empty(len(src), np.int64)
        vmap[is_orig] = fv_arr[src[is_orig]]
        newi = np.flatnonzero(~is_orig)
        vmap[newi] = base + np.arange(len(newi))
        pts = np.empty((len(newi), 3))
        g_of_new = is_grid[newi]
        pts[g_of_new] = g3[src[newi[g_of_new]] - nf]
        for k in np.flatnonzero(~g_of_new):         # a point the triangulation added: on the curve
            sv, tv = o_co[newi[k]][0], o_co[newi[k]][1]
            jj = int(np.clip(np.searchsorted(L, sv, side="right") - 1, 0, len(L) - 2))
            ff = (sv - L[jj]) / max(L[jj + 1] - L[jj], 1e-12)
            c2 = P[jj] + (P[jj + 1] - P[jj]) * ff
            pts[k] = c2[0] * u + c2[1] * v + (d0 - tv) * n
        T = np.array([f_ for f_ in o_faces if len(f_) == 3], dtype=np.int64).reshape(-1, 3)
        # facing out into the gap: laid flat, s then t turning the usual way faces along
        # (the curve's way round) x (out of the face, -n); flip if that looks into the stone
        k0 = int(np.argmax(np.diff(L)))
        tan = (P[k0 + 1, 0] - P[k0, 0]) * u + (P[k0 + 1, 1] - P[k0, 1]) * v
        nrm = (N[k0, 0] + N[k0 + 1, 0]) * u + (N[k0, 1] + N[k0 + 1, 1]) * v
        if np.cross(tan, -n) @ nrm < 0:
            T = T[:, ::-1]
        ok_rows = is_grid[T].any(1)
        for r in np.flatnonzero(~ok_rows):
            f_ = T[r]
            cx = (o_co[f_[0]][0] + o_co[f_[1]][0] + o_co[f_[2]][0]) / 3.0
            cy = (o_co[f_[0]][1] + o_co[f_[1]][1] + o_co[f_[2]][1]) / 3.0
            ok_rows[r] = _point_inside(cx, cy, segs)
        new_pts.append(pts)
        new_faces.append(vmap[T[ok_rows]])
        # where each point sits when laid out flat (for lining the colour photo up)
        st_pts.append((vmap, np.array([(c[0], c[1]) for c in o_co])))
        gone.update(run)
        runs += 1
    if not runs:
        return None
    added = np.vstack(new_pts) if new_pts else np.zeros((0, 3))
    verts = np.vstack([co, added])
    strip = np.vstack(new_faces) if new_faces else np.zeros((0, 3), np.int64)
    blocks = [strip] if len(strip) else []
    by_len = {}
    for k, idx in enumerate(polys):
        if k not in gone:
            by_len.setdefault(len(idx), []).append(list(idx))
    blocks += [np.array(v_, dtype=np.int64) for v_ in by_len.values()]
    flat = np.full((len(verts), 2), np.nan)
    for vmap, st in st_pts:
        flat[vmap] = st
    openings_rebuild.flat = flat
    return verts, blocks, len(strip), runs


def barrel_faces(co, polys, pnormals, axes):
    """The underside of an arch barrel (the curved piece under the arch, running through the bridge):
    the faces square to its length that look downwards, leaving out the flat feet it stands on."""
    u, v, n = axes
    zmin = float((co @ v).min())
    span = float(np.ptp(co @ v)) or 1.0
    pick = []
    for k, (idx, pn) in enumerate(zip(polys, pnormals)):
        if abs(pn @ n) > 0.05:
            continue
        if pn @ v < -0.98 and abs(float((co[idx] @ v).mean()) - zmin) < span * 1e-3:
            continue                                    # a foot, standing on the pier
        pick.append(k)
    out = []
    for run in _runs(pick, polys, pnormals, 0.7):
        w = sum(float(pnormals[k] @ v) for k in run) / max(len(run), 1)
        if w < -0.2:                                    # the inside of the arch, looking down
            out.extend(run)
    return out


def carve_barrel(ob, img, job):
    """Carves the underside of an arch barrel, wrapped round the curve. Returns how many runs."""
    me = ob.data
    co = mesh_points(me)
    np_ = len(me.polygons)
    ls = np.empty(np_, np.int32); lt = np.empty(np_, np.int32)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    pn = np.empty(np_ * 3, np.float64)
    me.polygons.foreach_get("normal", pn)
    pn = pn.reshape(-1, 3)
    polys = [vi[a:a + b] for a, b in zip(ls, lt)]
    areas = np.empty(np_, np.float64)
    me.polygons.foreach_get("area", areas)
    # its length: the way hardly any of its surface faces (the curve's faces all look across it)
    M = (pn * areas[:, None]).T @ pn
    w_, vec = np.linalg.eigh(M)
    axis = unit(vec[:, 0])
    axes = face_axes(axis)
    d0 = float((co @ axes[2]).max())
    pick = barrel_faces(co, polys, pn, axes)
    if not pick:
        return 0
    tol = max(float(job["depth"]) * 0.05, 1e-6)
    res = openings_rebuild(co, polys, pn, axes, d0, None, tol, img, job, blender_cdt, pick=pick)
    if res is None:
        return 0
    return _use_rebuilt(ob, res)


def _use_rebuilt(ob, res):
    verts, blocks, nstrip, runs = res
    marks = np.zeros(sum(len(b) for b in blocks), np.int32)
    marks[:nstrip] = 1
    built = build_mesh(ob.name, verts, blocks, {"rw_strip": marks})
    flat = openings_rebuild.flat
    for nm, col in (("rw_s", 0), ("rw_t", 1)):
        try:
            at = built.attributes.new(nm, 'FLOAT', 'POINT')
            at.data.foreach_set("value", np.nan_to_num(flat[:, col]).astype(np.float32))
        except Exception as e:
            print("Realistic Wall: %s: %s" % (nm, e))
    old = ob.data
    ob.data = built
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return runs


def carve_openings(ob, img, job, normal, d0, extent, tol):
    """Carves the insides of the arches and openings of a wall whose face is already carved.
    Returns how many runs were carved."""
    axes = face_axes(normal)
    me = ob.data
    co = mesh_points(me)
    np_ = len(me.polygons)
    ls = np.empty(np_, np.int32); lt = np.empty(np_, np.int32)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    pn = np.empty(np_ * 3, np.float64)
    me.polygons.foreach_get("normal", pn)
    polys = [vi[a:a + b] for a, b in zip(ls, lt)]
    res = openings_rebuild(co, polys, pn.reshape(-1, 3), axes, d0, extent, tol, img, job, blender_cdt)
    if res is None:
        return 0
    verts, blocks, nstrip, runs = res
    marks = np.zeros(sum(len(b) for b in blocks), np.int32)
    marks[:nstrip] = 1
    built = build_mesh(ob.name, verts, blocks, {"rw_strip": marks})
    flat = openings_rebuild.flat
    for nm, col in (("rw_s", 0), ("rw_t", 1)):
        try:
            at = built.attributes.new(nm, 'FLOAT', 'POINT')
            at.data.foreach_set("value", np.nan_to_num(flat[:, col]).astype(np.float32))
        except Exception as e:
            print("Realistic Wall: %s: %s" % (nm, e))
    old = ob.data
    ob.data = built
    if old.users == 0:
        bpy.data.meshes.remove(old)
    print("Realistic Wall: %d arch inside%s / wall end%s carved" % (runs, "" if runs == 1 else "s", "" if runs == 1 else "s"))
    return runs


SLOW_OK = 1_200_000    # the slow cut is only used by itself on a cutter up to this size (a couple of minutes)


def carve(ob, cut, allow_slow=False):
    """Cuts the stone shape into the wall. Tries Blender's quick Manifold cut first (Blender 4.5
    and later, needs a closed wall). The slow Exact cut is only used on a small cutter, or if
    allowed. Returns 'quick', 'slow', 'too slow' or ''."""
    before = len(ob.data.polygons)
    for solver in ("MANIFOLD", "EXACT"):
        if solver == "EXACT" and len(cut.data.vertices) > SLOW_OK and not allow_slow:
            return "too slow"
        mod = ob.modifiers.new("Realistic face", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.object = cut
        try:
            mod.solver = solver
        except Exception:
            ob.modifiers.remove(mod)
            continue
        if solver == "EXACT":
            try:
                mod.use_hole_tolerant = True
            except Exception:
                pass
        try:
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        except Exception as e:
            print("Realistic Wall:", solver, e)
            ob.modifiers.remove(mod)
            continue
        ob.modifiers.remove(mod)
        if len(me.polygons) > before:                     # it has the stones in it
            old = ob.data
            ob.data = me
            bpy.data.meshes.remove(old)
            print("Realistic Wall: cut with", solver)
            return "quick" if solver == "MANIFOLD" else "slow"
        bpy.data.meshes.remove(me)
    return ""


def fitting_material():
    mat = bpy.data.materials.get("Windows and doors") or bpy.data.materials.new("Windows and doors")
    mat.diffuse_color = (0.92, 0.91, 0.88, 1.0)
    return mat


def extras_of(ob):
    """The windows and doors kept beside a carved wall (their own part), or None."""
    name = ob.get("rw_extras")
    return bpy.data.objects.get(name) if name else None


def stone_material():
    mat = bpy.data.materials.get("Realistic wall") or bpy.data.materials.new("Realistic wall")
    mat.diffuse_color = (0.62, 0.58, 0.52, 1.0)
    return mat


def add_colour(ob, img, job, colour_path):
    """Puts the colour photo on the wall, lined up with the carving (the same repeats and the same
    mixed-in patches). For looking at only - the shape doesn't change."""
    me = ob.data
    nl = len(me.loops)
    if not nl:
        return
    vi = np.empty(nl, dtype=np.int32)
    me.loops.foreach_get("vertex_index", vi)
    P = mesh_points(me)
    u, v, n = face_axes(list(ob.get("rw_normal", (0, -1, 0))))
    tw, th = float(job["tile_width"]), float(job["tile_height"])
    px = (P @ u - float(job.get("offset_x", 0.0))) / tw
    py = (P @ v - float(job.get("offset_y", 0.0))) / th
    _h, pmix = hide_repeats(crisp_picture(img, float(job.get("crisp", 0.0))), px, py,
                            float(job.get("mix", 0.0)), job.get("seed", 1), want_mix=True)
    sx, sy, mix = px[vi], py[vi], pmix[vi]
    strip = me.attributes.get("rw_strip")
    a_s, a_t = me.attributes.get("rw_s"), me.attributes.get("rw_t")
    if strip is not None and a_s is not None and a_t is not None and len(me.polygons):
        fm = np.empty(len(me.polygons), np.int32)
        strip.data.foreach_get("value", fm)
        if fm.any():                                       # the insides of the arches: laid out flat
            S_ = np.empty(len(P), np.float32); T_ = np.empty(len(P), np.float32)
            a_s.data.foreach_get("value", S_); a_t.data.foreach_get("value", T_)
            ls_ = np.empty(len(me.polygons), np.int32); lt_ = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("loop_start", ls_); me.polygons.foreach_get("loop_total", lt_)
            on = np.repeat(fm != 0, lt_)
            qx = (T_[vi[on]] - float(job.get("offset_x", 0.0))) / tw
            qy = (S_[vi[on]] - float(job.get("offset_y", 0.0))) / th
            _h2, qmix = hide_repeats(crisp_picture(img, float(job.get("crisp", 0.0))), qx, qy,
                                     float(job.get("mix", 0.0)), job.get("seed", 1) + 7, want_mix=True)
            sx = sx.copy(); sy = sy.copy(); mix = mix.copy()
            sx[on], sy[on], mix[on] = qx, qy, qmix
    for name, uv in (("RW picture", np.stack([sx, sy], 1)), ("RW mirrored", np.stack([-sx + MIRROR_SHIFT, sy], 1))):
        lay = me.uv_layers.get(name) or me.uv_layers.new(name=name)
        lay.data.foreach_set("uv", uv.astype(np.float32).ravel())
    att = me.attributes.get("rw_mix")
    if att is not None and (att.domain != 'CORNER' or att.data_type != 'FLOAT'):
        me.attributes.remove(att)
        att = None
    if att is None:
        att = me.attributes.new("rw_mix", 'FLOAT', 'CORNER')
    att.data.foreach_set("value", mix.astype(np.float32))
    try:
        me.uv_layers.active = me.uv_layers["RW picture"]
    except Exception:
        pass
    me.materials.clear()
    me.materials.append(colour_material(colour_path))


def colour_material(path):
    im = bpy.data.images.load(path, check_existing=True)
    name = "Realistic wall colour - %s" % os.path.basename(path)
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (0.55, 0.35, 0.28, 1.0)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (700, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (420, 0)
    try:
        bsdf.inputs["Roughness"].default_value = 0.9
    except Exception:
        pass
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
    texs = []
    for i, uvname in enumerate(("RW picture", "RW mirrored")):
        uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = uvname; uvn.location = (-500, 150 - i * 300)
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = im; tex.location = (-280, 150 - i * 300)
        nt.links.new(uvn.outputs[0], tex.inputs["Vector"])
        texs.append(tex)
    att = nt.nodes.new("ShaderNodeAttribute"); att.attribute_name = "rw_mix"; att.location = (-280, 350)
    try:
        att.attribute_type = 'GEOMETRY'
    except Exception:
        pass
    try:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        fac = next(i for i in mix.inputs if i.name == "Factor" and i.type == 'VALUE')
        a = next(i for i in mix.inputs if i.name == "A" and i.type == 'RGBA')
        b = next(i for i in mix.inputs if i.name == "B" and i.type == 'RGBA')
        res = next(o for o in mix.outputs if o.name == "Result" and o.type == 'RGBA')
    except Exception:
        mix = nt.nodes.new("ShaderNodeMixRGB")               # older Blender
        fac, a, b, res = mix.inputs[0], mix.inputs[1], mix.inputs[2], mix.outputs[0]
    mix.location = (120, 100)
    nt.links.new(att.outputs["Fac"], fac)
    nt.links.new(texs[0].outputs["Color"], a)
    nt.links.new(texs[1].outputs["Color"], b)
    nt.links.new(res, bsdf.inputs["Base Color"])
    nt.nodes.active = texs[0]
    return mat


def colour_path_for(st):
    if not st.colour_picture or not os.path.isfile(bpy.path.abspath(st.colour_picture)):
        pic = bpy.path.abspath(st.picture) if st.picture else ""
        cp = colour_picture_for(pic) if pic else None
        st.busy = True
        st.colour_picture = cp or pic
        st.busy = False
    p = bpy.path.abspath(st.colour_picture) if st.colour_picture else ""
    return p if p and os.path.isfile(p) else ""


def apply_colours(context):
    """Colours on (or off) every carved wall, without carving again."""
    st = context.scene.rw
    walls = carved_walls(context.scene)
    if not walls:
        return
    cp = colour_path_for(st) if st.show_colour else ""
    img = load_picture(bpy.path.abspath(st.picture), st.blur) if (cp and st.picture) else None
    job = settings_job(st)
    for ob, _p in walls:
        if cp and img is not None:
            add_colour(ob, img, job, cp)
        else:
            ob.data.materials.clear()
            ob.data.materials.append(stone_material())
    set_view(st.show_colour and bool(cp))


def set_view(colour):
    try:
        for win in bpy.context.window_manager.windows:
            for area in win.screen.areas:
                if area.type == "VIEW_3D":
                    sh = area.spaces[0].shading
                    if colour:
                        sh.type = "MATERIAL"
                    else:
                        sh.type = "SOLID"
                        sh.show_cavity = True
                        sh.cavity_type = "BOTH"
                        sh.light = "STUDIO"
    except Exception as e:
        print("view:", e)


def settings_job(st):
    """The panel's settings (real mm) as the sizes the cutting works in (model units)."""
    k = st.k or 1.0
    return {"depth": st.depth * k, "tile_width": st.tile_w * k, "tile_height": st.tile_h * k,
            "offset_x": st.off_x * k, "offset_y": st.off_y * k, "detail": st.detail,
            "max_points": st.max_points * 1000, "mix": st.mix / 100.0, "seed": st.seed,
            "invert": not st.light_out, "crisp": st.crisp / 100.0, "patch": st.patch,
            "allow_slow": st.allow_slow, "arches": st.arches, "ends": st.ends}


def carve_one(ob, plain, img, job):
    """Gives ob a fresh copy of its plain wall, carved. Returns a note for the panel."""
    me = plain.data.copy()
    old = ob.data
    ob.data = me
    if old is not None and old.users == 0:
        bpy.data.meshes.remove(old)
    tidy_mesh(ob.data)
    shade_flat(ob.data)
    if ob.get("rw_barrel"):                                # the underside of an arch: wrapped round the curve
        import time as _t
        t0 = _t.time()
        n_ = 0
        try:
            n_ = carve_barrel(ob, img, job)
        except Exception as e:
            print("Realistic Wall: the barrel wasn't carved (%s)" % e)
        ob.data.materials.clear()
        ob.data.materials.append(stone_material())
        shade_flat(ob.data)
        st = bpy.context.scene.rw
        if n_ and st.show_colour:
            cp = colour_path_for(st)
            if cp:
                try:
                    add_colour(ob, img, job, cp)
                except Exception as e:
                    print("Realistic Wall: colours:", e)
        note = ("underside of the arch carved, %.0f s" % (_t.time() - t0)) if n_ else "couldn't find the arch's underside"
        ob["rw_note"] = note
        print("Realistic Wall: %s - %s" % (ob.name, note))
        return bool(n_), note, False
    normal = list(ob.get("rw_normal", (0, -1, 0)))
    point = list(ob.get("rw_point", (0, 0, 0)))
    axes = face_axes(normal)
    tol = max(float(job["depth"]) * 0.05, 1e-6)
    extent, d0 = face_extent(mesh_points(ob.data), normal, point, tol)
    if job.get("patch"):                                   # just a 1 m square in the middle
        half = 500.0 * (bpy.context.scene.rw.k or 1.0)
        cu, cv = (extent[0] + extent[1]) / 2, (extent[2] + extent[3]) / 2
        extent = (max(extent[0], cu - half), min(extent[1], cu + half),
                  max(extent[2], cv - half), min(extent[3], cv + half))
    import time as _t
    t0 = _t.time()
    # windows, doors and sills built onto the wall are separate pieces: they become their own part
    # (not carved, no photo on them), and only the wall itself is carved - a clean solid, so the
    # quick cut works. They go back to IngeTrazo, and to the printer, with the wall.
    body, extras = split_body(ob.data, normal, d0, tol)
    old_x = bpy.data.objects.get(ob.get("rw_extras", "")) if ob.get("rw_extras") else None
    if old_x is not None:
        me_x = old_x.data
        bpy.data.objects.remove(old_x, do_unlink=True)
        if me_x.users == 0:
            bpy.data.meshes.remove(me_x)
        del ob["rw_extras"]
    if body is not None and extras is not None:
        keep_tris = mesh_triangles(extras)
        old = ob.data
        ob.data = body
        if old.users == 0:
            bpy.data.meshes.remove(old)
        shade_flat(extras)
        extras.materials.append(fitting_material())
        x_ob = make_object(ob.name + " - windows and doors", extras)
        x_ob.matrix_world = ob.matrix_world.copy()
        ob["rw_extras"] = x_ob.name
    else:
        keep_tris = mesh_triangles(ob.data)
    how, cut = "", None
    try:
        done, size = carve_front(ob, img, job, keep_tris, normal, d0, extent, tol)
        if done:
            how = "quick"
    except Exception as e:
        print("Realistic Wall: rebuilding the face didn't work (%s) - cutting instead" % e)
    arches = 0
    if how == "quick" and job.get("arches", True) and not job.get("patch"):
        try:
            arches = carve_openings(ob, img, job, normal, d0, extent, tol)
        except Exception as e:
            print("Realistic Wall: the insides of the arches weren't carved (%s)" % e)
    if how != "quick":
        verts, faces, size = build_cutter(extent, d0, axes, img, job, keep_tris)
        cut = make_object(ob.name + " cutter", build_mesh(ob.name + " cutter", verts, faces))
        tidy_mesh(cut.data)
        how = carve(ob, cut, job.get("allow_slow"))
    ok = how in ("quick", "slow")
    if cut is not None:
        me_cut = cut.data
        bpy.data.objects.remove(cut, do_unlink=True)
        bpy.data.meshes.remove(me_cut)
    ob.data.materials.clear()
    ob.data.materials.append(stone_material())
    shade_flat(ob.data)
    st = bpy.context.scene.rw
    if ok and st.show_colour:
        cp = colour_path_for(st)
        if cp:
            try:
                add_colour(ob, img, job, cp)
            except Exception as e:
                print("Realistic Wall: colours:", e)
    limited = size[3] < job["detail"] - 0.5
    note = "detail %d%s, %s cut%s, %.0f s%s" % (round(size[3]), " (limited)" if limited else "", how or "no",
                                              ", %d arch inside%s / end%s" % (arches, "" if arches == 1 else "s", "" if arches == 1 else "s")
                                              if arches else "",
                                              _t.time() - t0, " - test patch" if job.get("patch") else "")
    gaps = int(plain.get("rw_open", 0))
    if how == "too slow":
        note = "quick cut didn't work - tick 'Allow the slow cut' or lower J"
    if how in ("slow", "too slow") and gaps > 0:
        note += " (wall has %d open edges)" % gaps
    elif not ok:
        note = "could not cut"
    ob["rw_note"] = note
    print("Realistic Wall: %s - %s, %d kept plain" % (ob.name, note, size[2]))
    return ok, note, limited


def carved_walls(scene):
    out = []
    for ob in scene.objects:
        plain = bpy.data.objects.get(ob.get("rw_plain", "")) if ob.get("rw_plain") else None
        if plain is not None:
            out.append((ob, plain))
    return out


def recarve_all(context, only_selected=False):
    st = context.scene.rw
    if not st.picture or not os.path.isfile(bpy.path.abspath(st.picture)):
        return "Pick the picture first"
    hp = height_picture_for(bpy.path.abspath(st.picture))
    if hp:                                                  # a colour photo: use its height picture
        st.busy = True
        st.picture = hp
        st.busy = False
    img = load_picture(bpy.path.abspath(st.picture), st.blur)
    job = settings_job(st)
    if st.show_back:
        st.busy = True
        st.show_back = False
        st.busy = False
        show_what_goes_back(context, False)
    walls = carved_walls(context.scene)
    if only_selected:
        walls = [w for w in walls if w[0].select_get()]
    if not walls:
        return "No carved walls here"
    lim = bad = 0
    for ob, plain in walls:
        ok, note, limited = carve_one(ob, plain, img, job)
        lim += bool(limited)
        bad += not ok
    st.last_note = (("Test patch carved." if st.patch else
                     "Carved %d wall%s." % (len(walls), "" if len(walls) == 1 else "s")) +
                    ("  Detail limited on %d - raise J." % lim if lim else "") +
                    ("  %d not cut - see below." % bad if bad else ""))
    return None


def _bm_tris(bm):
    return sum(len(f.verts) - 2 for f in bm.faces)


def _join_flat(bm, tol):
    """Planar: faces lying flat together joined into one (no detail lost)."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=tol)
    try:
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.3), use_dissolve_boundaries=False,
                                 verts=bm.verts[:], edges=bm.edges[:])
    except Exception as e:
        print("Realistic Wall: joining flat faces:", e)


def _collapse(bm, max_faces):
    """Collapse: thins the bmesh to about max_faces triangles with Blender's Decimate, keeping the
    shape. Returns a new bmesh (the old one is freed)."""
    tris = _bm_tris(bm)
    me = bpy.data.meshes.new("rw thin")
    bm.to_mesh(me)
    bm.free()
    tmp = bpy.data.objects.new("rw thin", me)
    bpy.context.scene.collection.objects.link(tmp)
    out = None
    try:
        mod = tmp.modifiers.new("Thin", "DECIMATE")
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = max(0.01, min(1.0, 0.95 * max_faces / float(tris)))
        try:
            mod.use_collapse_triangulate = True
        except Exception:
            pass
        dg = bpy.context.evaluated_depsgraph_get()
        out = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    except Exception as e:
        print("Realistic Wall: thinning:", e)
    bpy.data.objects.remove(tmp, do_unlink=True)
    nb = bmesh.new()
    nb.from_mesh(out if out is not None else me)
    bpy.data.meshes.remove(me)
    if out is not None:
        bpy.data.meshes.remove(out)
    print("Realistic Wall: thinned from %d to %d faces for IngeTrazo" % (tris, _bm_tris(nb)))
    return nb


def full_mesh(ob):
    """The wall's full-detail mesh (while 'Show what goes back' is on, the wall shows a thinned copy)."""
    name = ob.get("rw_full")
    me = bpy.data.meshes.get(name) if name else None
    return me if me is not None else ob.data


def show_what_goes_back(context, on):
    """Swaps each carved wall to the thinned copy that goes back to IngeTrazo (on), or back to its
    full detail (off)."""
    st = context.scene.rw
    total = 0
    walls = [ob for ob, _p in carved_walls(context.scene)]
    shares = face_shares(walls, st.max_faces * 1000)
    for ob, share in zip(walls, shares):
        full = full_mesh(ob)
        if on:
            pts, faces = clean_for_ingetrazo(ob, share, st.smooth)
            inv = np.linalg.inv(np.array(ob.matrix_world))
            P = np.array(pts) @ inv[:3, :3].T + inv[:3, 3]
            me = build_mesh(ob.name + " (what goes back)", P, [tuple(f) for f in faces])
            shade_flat(me)
            for m in full.materials:
                me.materials.append(m)
            if not ob.get("rw_full"):
                full.use_fake_user = True
                ob["rw_full"] = full.name
            old = ob.data
            ob.data = me
            if old is not full and old.users == 0:
                bpy.data.meshes.remove(old)
            ob["rw_back_faces"] = len(faces)
            total += len(faces)
        elif ob.get("rw_full"):
            old = ob.data
            ob.data = full
            full.use_fake_user = False
            del ob["rw_full"]
            if old is not full and old.users == 0:
                bpy.data.meshes.remove(old)
    st.last_note = ("Showing what goes back: %d faces. Lower L until it starts to look worse." % total
                    if on else "Showing the full-detail wall.")


def _back_changed(self, context):
    if not self.busy:
        show_what_goes_back(context, self.show_back)


def _faces_changed(self, context):
    if not self.busy and self.show_back:
        show_what_goes_back(context, True)


def _smooth_relief(bm, ob, times):
    """Smooths the cut-in parts (joints, broken bits) a few times; the flat faces of the bricks, the
    wall's own corners and the openings' edges stay as they are."""
    if times <= 0:
        return
    n = np.array(face_axes(list(ob.get("rw_normal", (0, -1, 0))))[2])
    mw = np.array(ob.matrix_world)
    p0 = np.array(ob.get("rw_point", (0, 0, 0)), float)
    p0 = mw[:3, :3] @ p0 + mw[:3, 3]
    n = mw[:3, :3] @ n
    n = n / (np.linalg.norm(n) or 1.0)
    d0 = float(p0 @ n)
    depth = float(bpy.context.scene.rw.depth) * (bpy.context.scene.rw.k or 1.0)
    tol = max(depth * 0.02, 1e-9)
    sunk = [v for v in bm.verts if (d0 - depth * 1.5) < float(np.dot(v.co, n)) < d0 - tol and not v.is_boundary]
    if not sunk:
        return
    for _ in range(int(times)):
        try:
            bmesh.ops.smooth_vert(bm, verts=sunk, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        except Exception as e:
            print("Realistic Wall: smoothing:", e)
            return


def clean_for_ingetrazo(ob, max_faces=0, smooth=0):
    """The wall's faces as IngeTrazo likes them, in the model's places: flat areas joined into whole
    faces first (Planar - no fans of thin triangles, no detail lost), then thinned with Collapse only
    if it's still over max_faces triangles, and any face that isn't quite flat (the tilted bits of the
    stones) split into triangles, which always are. Returns (points, faces)."""
    bm = bmesh.new()
    bm.from_mesh(full_mesh(ob))
    bm.transform(ob.matrix_world)
    co = [v.co for v in bm.verts]
    size = max((max(c[i] for c in co) - min(c[i] for c in co)) for i in range(3)) if co else 1.0
    tol = max(size * 1e-6, 1e-9)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=tol)
    _smooth_relief(bm, ob, smooth)
    _join_flat(bm, tol)
    if max_faces and _bm_tris(bm) > max_faces:
        bm = _collapse(bm, max_faces)
        _join_flat(bm, tol)
    bent = []
    for f in bm.faces:
        if len(f.verts) <= 3:
            continue
        c = f.calc_center_median()
        nrm = f.normal
        if any(abs((v.co - c).dot(nrm)) > tol * 10 for v in f.verts):
            bent.append(f)
    if bent:
        bmesh.ops.triangulate(bm, faces=bent)
    bm.verts.index_update()
    pts = [tuple(v.co) for v in bm.verts]
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return pts, faces


def face_shares(obs, total):
    """'L' is for all the walls together: each wall gets its share, by how many faces it has."""
    if not total:
        return [0] * len(obs)
    sizes = []
    for ob in obs:
        try:
            sizes.append(max(1, len(full_mesh(ob).polygons)))
        except Exception:
            sizes.append(1)
    tot = float(sum(sizes))
    return [max(2000, int(total * n / tot)) for n in sizes]


def write_obj(path, obs, max_faces=0, smooth=0):
    sent = 0
    shares = face_shares(obs, max_faces)
    with open(path, "w") as f:
        f.write("# Eddy's Model Works - Realistic Wall\n")
        off = 1
        for ob, share in zip(obs, shares):
            pts, faces = clean_for_ingetrazo(ob, share, smooth)
            x = extras_of(ob)
            if x is not None:                              # the windows and doors go with it (not thinned)
                xp, xf = clean_for_ingetrazo(x, 0, 0)
                faces = faces + [[i + len(pts) for i in fc] for fc in xf]
                pts = pts + xp
            sent += len(faces)
            f.write("o %s\n" % ob.name)
            f.write("".join("v %.7f %.7f %.7f\n" % p for p in pts))
            f.write("".join("f " + " ".join(str(i + off) for i in fc) + "\n" for fc in faces))
            off += len(pts)
            print("Realistic Wall: sent %s - %d faces" % (ob.name, len(faces)))
    return sent


SETTINGS_NAME = "realistic wall settings.json"
SCALE_STUDIO_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_scale_converter.json")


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


def _printer_items(self, context):
    ss = scale_studio()
    items = [(p["name"], p["name"], "A printer set up in Scale Studio") for p in ss["printers"]]
    if not items:
        items = [("_", "Scale Studio's printer", "The printer and slicer set in Scale Studio")]
    _printer_items.keep = items           # Blender needs the list kept
    return items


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


def print_triangles(ob, smooth):
    """The wall at full detail as triangles, in the model's places (no thinning - it's going to the
    printer, not IngeTrazo)."""
    bm = bmesh.new()
    bm.from_mesh(full_mesh(ob))
    bm.transform(ob.matrix_world)
    co = [v.co for v in bm.verts]
    size = max((max(c[i] for c in co) - min(c[i] for c in co)) for i in range(3)) if co else 1.0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=max(size * 1e-6, 1e-9))
    _smooth_relief(bm, ob, smooth)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    tris = np.array([[tuple(v.co) for v in f.verts] for f in bm.faces], dtype=np.float64)
    bm.free()
    return tris


def lay_flat(tris, normal):
    """Turns the wall so its stone face points straight up, and sits it on the bed (z = 0)."""
    n = np.array(normal, float)
    n = n / (np.linalg.norm(n) or 1.0)
    z = np.array([0.0, 0.0, 1.0])
    c = float(n @ z)
    if c < -0.9999:
        R = np.diag([1.0, -1.0, -1.0])
    else:
        v = np.cross(n, z)
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R = np.eye(3) + K + K @ K / (1.0 + c)
    return tris @ R.T


def write_stl(path, tris):
    """Binary STL (mm)."""
    t = tris.astype(np.float32)
    nrm = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    ln = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = (nrm / np.where(ln > 0, ln, 1)).astype(np.float32)
    rec = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = nrm, t
    with open(path, "wb") as f:
        f.write(b"Eddy's Model Works - Realistic Wall".ljust(80, b" "))
        f.write(np.uint32(len(t)).tobytes())
        f.write(rec.tobytes())


def print_walls(context):
    """Saves each carved wall at Scale Studio's scale, laid flat, and opens them in the printer's
    slicer. Returns (message, warning)."""
    import subprocess
    st = context.scene.rw
    walls = carved_walls(context.scene)
    if not walls:
        return "No carved walls to print", True
    ss = scale_studio()
    slicer, bed = printer_setup(st.printer)
    k = st.k or 1.0
    to_mm = 1.0 / k / ss["scale"]               # model units -> real mm -> printed mm
    folder = ss["folder"]
    os.makedirs(folder, exist_ok=True)
    files, big = [], []
    label = ("%g" % ss["scale"]).replace(".", ".")
    for ob, _p in walls:
        tris = print_triangles(ob, 0)                   # full detail: M smoothing is only for IngeTrazo
        x = extras_of(ob)
        if x is not None:
            tris = np.concatenate([tris, print_triangles(x, 0)])
        tris = tris * to_mm
        if st.print_flat:
            mw = np.array(ob.matrix_world)
            tris = lay_flat(tris, mw[:3, :3] @ np.array(face_axes(list(ob.get("rw_normal", (0, -1, 0))))[2]))
        lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
        tris = tris - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])   # middle of the bed, on it
        size = hi - lo
        if size[0] > bed[0] or size[1] > bed[1] or size[2] > bed[2]:
            if size[1] <= bed[0] and size[0] <= bed[1] and size[2] <= bed[2]:
                tris = tris[..., [1, 0, 2]] * np.array([1, -1, 1])        # fits turned round
            else:
                big.append("%s (%.0f x %.0f x %.0f mm)" % (ob.name, size[0], size[1], size[2]))
        safe = "".join(ch if ch.isalnum() or ch in " -_()" else "_" for ch in ob.name).strip() or "Wall"
        path = os.path.join(folder, "%s - realistic 1-%s.stl" % (safe, label))
        write_stl(path, tris)
        files.append(path)
        print("Realistic Wall: %s - %d triangles, %.1f x %.1f x %.1f mm -> %s"
              % (ob.name, len(tris), size[0], size[1], size[2], path))
    try:
        if slicer and os.path.isfile(slicer):
            subprocess.Popen([slicer] + files)
            how = "opened in %s" % os.path.splitext(os.path.basename(slicer))[0]
        elif hasattr(os, "startfile"):
            os.startfile(files[0] if len(files) == 1 else folder)
            how = "opened"
        else:
            how = "saved"
    except Exception as e:
        return "Saved, but couldn't open the slicer: %s" % e, True
    msg = "%d wall%s at 1:%s %s (saved in %s)." % (len(files), "" if len(files) == 1 else "s", label, how, folder)
    if big:
        msg += " Bigger than the bed: %s - split it in Scale Studio." % ", ".join(big)
    return msg, bool(big)


def keep_settings(context, save_file=True):
    """Writes the panel's settings beside the carved walls (the plugin in IngeTrazo picks them up), and
    saves this Blender file so they are here next time it's opened."""
    st = context.scene.rw
    d = {"depth": st.depth, "tile_w": st.tile_w, "tile_h": st.tile_h, "detail": st.detail, "blur": st.blur,
         "off_x": st.off_x, "off_y": st.off_y, "mix": st.mix, "seed": st.seed, "max_pts": st.max_points,
         "crisp": st.crisp, "light_out": bool(st.light_out), "picture": bpy.path.abspath(st.picture),
         "colour": bool(st.show_colour), "allow_slow": bool(st.allow_slow), "max_faces": st.max_faces,
         "smooth": st.smooth, "arches": bool(st.arches), "ends": bool(st.ends)}
    if st.out_obj:
        try:
            with open(os.path.join(os.path.dirname(st.out_obj), SETTINGS_NAME), "w", encoding="utf-8") as f:
                json.dump(d, f, indent=1)
        except Exception as e:
            print("Realistic Wall: settings not kept:", e)
    if save_file and bpy.data.filepath:
        try:
            bpy.ops.wm.save_mainfile()
        except Exception as e:
            print("Realistic Wall: Blender file not saved:", e)


# the settings the Reset button puts back (the same as the plugin in IngeTrazo starts with);
# the picture itself is kept
RESET = {"depth": 30.0, "tile_w": 2500.0, "tile_h": 2500.0, "detail": 300, "blur": 0, "off_x": 0.0, "off_y": 0.0,
         "mix": 60, "seed": 1, "max_points": 1000, "crisp": 50, "light_out": True, "smooth": 2, "max_faces": 150,
         "patch": False, "allow_slow": False, "auto": False, "show_colour": True, "arches": True, "ends": True}


def reset_settings(context):
    st = context.scene.rw
    st.busy = True
    try:
        for k, v in RESET.items():
            setattr(st, k, v)
    finally:
        st.busy = False
    keep_settings(context)


# ---- the panel ----
def _auto(self, context):
    if self.auto and not self.busy:
        self.busy = True
        try:
            recarve_all(context)
        finally:
            self.busy = False


if IN_BLENDER:
    from bpy.props import FloatProperty, IntProperty, BoolProperty, StringProperty, PointerProperty, EnumProperty

    class RW_Settings(bpy.types.PropertyGroup):
        picture: StringProperty(name="Picture", subtype='FILE_PATH', update=_auto,
                                description="The wall picture the stone shape comes from - light parts stand "
                                "out, dark parts sink in")
        depth: FloatProperty(name="A  Depth of the joints (mm)", default=30.0, min=0.5, max=500.0, update=_auto,
                              description="How far the darkest parts (the joints) are cut into the wall, in "
                              "real-size mm")
        tile_w: FloatProperty(name="B  Picture covers across (mm)", default=2000.0, min=50.0, max=20000.0,
                              update=_auto, description="How wide a piece of real wall one picture covers - "
                              "bigger makes the stones bigger")
        tile_h: FloatProperty(name="C  Picture covers up (mm)", default=2000.0, min=50.0, max=20000.0,
                              update=_auto, description="How tall a piece of real wall one picture covers - "
                              "bigger makes the stones taller")
        detail: IntProperty(name="D  Detail (resolution)", default=300, min=20, max=2000, update=_auto,
                            description="Points across one picture. More is sharper but slower")
        blur: IntProperty(name="E  Smooth the picture", default=1, min=0, max=10, update=_auto,
                          description="Softens the picture before carving - takes out speckles and grain "
                          "(0 = as it is)")
        off_x: FloatProperty(name="F  Move picture along (mm)", default=0.0, update=_auto,
                             description="Slides the stone pattern along the wall, to line a joint up with a "
                             "corner or an opening")
        off_y: FloatProperty(name="G  Move picture up (mm)", default=0.0, update=_auto,
                             description="Slides the stone pattern up the wall, to put a course on the "
                             "ground or under a window sill")
        mix: IntProperty(name="H  Hide the repeats (%)", default=60, min=0, max=100, update=_auto,
                         description="Mixes in a mirrored copy of the picture in big patches so you can't see "
                         "it repeating along the wall (0 = plain repeats)")
        seed: IntProperty(name="I  Pattern number", default=1, min=1, max=999, update=_auto,
                          description="A different number gives a different spread of the patches from H")
        max_points: IntProperty(name="J  Most points per wall (thousands)", default=600, min=50, max=20000,
                                update=_auto, description="Limits the detail on a big wall so the cut "
                                "doesn't take too long. Raise it if your PC can cope")
        light_out: BoolProperty(name="Light parts stand out", default=True, update=_auto,
                                description="Ticked: light parts of the picture stand out and dark parts sink "
                                "in. Untick it if your photo has light mortar between darker bricks")
        smooth: IntProperty(name="M  Smooth the stone (times)", default=2, min=0, max=10, update=_faces_changed,
                            description="Smooths the cut-in parts (joints, broken bits) of what goes back to "
                            "IngeTrazo - less crinkly there. Never used for printing: the printer gets full detail")
        printer: EnumProperty(name="Printer", items=_printer_items,
                              description="Your printers from Scale Studio (each opens its own slicer)")
        print_flat: BoolProperty(name="Lay it flat, face up", default=True,
                                 description="The stone face points straight up, the back of the wall on the bed")
        show_back: BoolProperty(name="Show what goes back", default=False, update=_back_changed,
                                description="Shows the thinned copy that goes back to IngeTrazo, so you can "
                                "lower L until you're happy with it. Untick it to see (and edit) the full wall")
        max_faces: IntProperty(name="L  Most faces brought back (thousands, all walls)", default=150, min=5, max=5000,
                               update=_faces_changed,
                               description="What goes back to IngeTrazo is thinned to about this many "
                               "triangles for all the walls together, keeping the shape - IngeTrazo slows right down with too many. "
                               "The wall here keeps all its detail")
        crisp: IntProperty(name="K  Crisp edges (%)", default=50, min=0, max=100, update=_auto,
                           description="Flatter brick faces and sharper steps down into the joints")
        patch: BoolProperty(name="Just a 1 m test patch (quick)", default=False, update=_auto,
                            description="Carves only a 1 m square in the middle of each wall, to try settings")
        show_colour: BoolProperty(name="Show the colours", default=True,
                                  update=lambda self, context: None if self.busy else apply_colours(context),
                                  description="Puts the colour photo on the walls, lined up with the "
                                  "carving - just for looking, the shape doesn't change")
        colour_picture: StringProperty(name="Colour", subtype='FILE_PATH',
                                       update=lambda self, context: None if self.busy else apply_colours(context),
                                       description="The colour photo (found beside the height picture)")
        allow_slow: BoolProperty(name="Allow the slow cut", default=False,
                                 description="If the quick cut doesn't work on a wall (it isn't a closed "
                                 "solid), use the slow one anyway - can take a long time on a big wall")
        arches: BoolProperty(name="Carve inside the arches", default=True,
                             update=_auto,
                             description="Carves the insides of arches and openings too (the curved "
                             "underside of an arch, the sides of the piers under it), with the stones "
                             "running through the wall like an arch ring")
        ends: BoolProperty(name="Carve the wall ends", default=True, update=_auto,
                           description="Carves the upright ends of each wall too (where you see a wall "
                           "end on, like a face wall at the end of a bridge). Untick it for walls that "
                           "are glued end to end, so the ends stay flat for the glue")
        auto: BoolProperty(name="Update as I change", default=False,
                           description="Carve again every time a setting changes (slow on big walls)")
        k: FloatProperty(default=1.0)
        out_obj: StringProperty(default="")
        last_note: StringProperty(default="")
        busy: BoolProperty(default=False)

    class RW_OT_recarve(bpy.types.Operator):
        bl_idname = "eddy_rw.recarve"
        bl_label = "Re-carve the walls"
        bl_description = "Carves the walls again from the plain walls, with these settings (hand edits are lost)"

        def execute(self, context):
            msg = recarve_all(context)
            if msg:
                self.report({'WARNING'}, msg)
                return {'CANCELLED'}
            keep_settings(context)
            self.report({'INFO'}, context.scene.rw.last_note)
            return {'FINISHED'}

    class RW_OT_reset(bpy.types.Operator):
        bl_idname = "eddy_rw.reset"
        bl_label = "Reset to defaults"
        bl_description = ("Puts all the settings back to how they start (the picture is kept). "
                          "Then Re-carve the walls to see them")

        def invoke(self, context, event):
            return context.window_manager.invoke_confirm(self, event)

        def execute(self, context):
            reset_settings(context)
            context.scene.rw.last_note = "Settings back to defaults - click Re-carve the walls to see them."
            self.report({'INFO'}, "Realistic Wall: settings back to defaults")
            return {'FINISHED'}

    class RW_OT_send(bpy.types.Operator):
        bl_idname = "eddy_rw.send"
        bl_label = "Send to IngeTrazo"
        bl_description = ("Only if you really need them in the model: saves the carved walls (thinned to L) for "
                          "'Bring the walls back' in IngeTrazo. Carved walls can slow IngeTrazo right down - "
                          "printing from here is best")

        def invoke(self, context, event):
            wm = context.window_manager
            try:
                return wm.invoke_confirm(self, event, title="Send to IngeTrazo?",
                                         message="Carved walls are very detailed and can slow IngeTrazo right "
                                                 "down. Printing from here is best. Send them anyway?",
                                         confirm_text="Send anyway", icon='WARNING')
            except TypeError:                                  # older Blender
                return wm.invoke_confirm(self, event)

        def execute(self, context):
            st = context.scene.rw
            walls = [ob for ob, _p in carved_walls(context.scene)]
            if not walls or not st.out_obj:
                self.report({'WARNING'}, "No carved walls to send")
                return {'CANCELLED'}
            if context.object is not None and context.object.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')          # takes in edits made in Edit/Sculpt Mode
            n = write_obj(st.out_obj, walls, st.max_faces * 1000, st.smooth)
            st.last_note = "Sent %d faces - 'Bring the walls back' in IngeTrazo (it may slow it down)." % n
            keep_settings(context)
            self.report({'INFO'}, st.last_note)
            return {'FINISHED'}

    class RW_OT_print(bpy.types.Operator):
        bl_idname = "eddy_rw.print"
        bl_label = "Send to my printer"
        bl_description = ("Saves the carved walls at full detail, at Scale Studio's scale, laid flat, and opens "
                          "them in the printer's slicer")

        def execute(self, context):
            if context.object is not None and context.object.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')
            msg, bad = print_walls(context)
            context.scene.rw.last_note = msg
            self.report({'WARNING'} if bad else {'INFO'}, msg)
            keep_settings(context)
            return {'FINISHED'}

    class RW_PT_panel(bpy.types.Panel):
        bl_label = "Realistic Wall"
        bl_space_type = 'VIEW_3D'
        bl_region_type = 'UI'
        bl_category = "Realistic Wall"

        def draw(self, context):
            st = context.scene.rw
            col = self.layout.column()
            for name in ("depth", "tile_w", "tile_h", "detail", "blur", "off_x", "off_y", "mix", "seed",
                         "max_points", "crisp"):
                col.prop(st, name)
            col.separator()
            col.prop(st, "patch")
            col.prop(st, "allow_slow")
            col.prop(st, "arches")
            col.prop(st, "ends")
            col.prop(st, "auto")
            col.operator("eddy_rw.recarve", icon='MOD_BOOLEAN')
            col.operator("eddy_rw.reset", icon='LOOP_BACK')
            pbox = col.box()
            pbox.label(text="Print it (scale 1:%g from Scale Studio)" % scale_studio()["scale"], icon='MOD_SOLIDIFY')
            pbox.prop(st, "printer")
            pbox.prop(st, "print_flat")
            pbox.operator("eddy_rw.print", icon='FILE_3D')
            if st.last_note:
                col.label(text=st.last_note)
            for ob, _p in carved_walls(context.scene):
                if ob.get("rw_note"):
                    box = col.box()
                    box.label(text=ob.name, icon='MESH_PLANE')
                    box.label(text=ob["rw_note"])

    class RW_PT_picture(bpy.types.Panel):
        """The picture settings - rolled up to start with (they're usually set in IngeTrazo)."""
        bl_label = "Picture"
        bl_space_type = 'VIEW_3D'
        bl_region_type = 'UI'
        bl_category = "Realistic Wall"
        bl_parent_id = "RW_PT_panel"
        bl_options = {'DEFAULT_CLOSED'}

        def draw(self, context):
            st = context.scene.rw
            col = self.layout.column()
            col.prop(st, "picture")
            col.prop(st, "light_out")
            col.prop(st, "show_colour")
            if st.show_colour:
                col.prop(st, "colour_picture")

    class RW_PT_back(bpy.types.Panel):
        """Bringing the walls back into IngeTrazo - rolled up: only if you really need to."""
        bl_label = "Back to IngeTrazo (only if you need to)"
        bl_space_type = 'VIEW_3D'
        bl_region_type = 'UI'
        bl_category = "Realistic Wall"
        bl_parent_id = "RW_PT_panel"
        bl_options = {'DEFAULT_CLOSED'}

        def draw(self, context):
            st = context.scene.rw
            col = self.layout.column()
            warn = col.box().column(align=True)
            warn.label(text="Carved walls are very detailed and can", icon='ERROR')
            warn.label(text="slow IngeTrazo right down. Printing")
            warn.label(text="from here (Send to my printer) is best.")
            col.prop(st, "max_faces")
            col.prop(st, "smooth")
            col.prop(st, "show_back")
            if st.show_back:
                col.label(text="Untick to edit or re-carve the full wall")
            col.operator("eddy_rw.send", icon='EXPORT')

    CLASSES = (RW_Settings, RW_OT_recarve, RW_OT_reset, RW_OT_send, RW_OT_print, RW_PT_panel, RW_PT_picture, RW_PT_back)


def register():
    for c in CLASSES:
        try:
            bpy.utils.unregister_class(c)
        except Exception:
            pass
        bpy.utils.register_class(c)
    bpy.types.Scene.rw = bpy.props.PointerProperty(type=RW_Settings)


def view_nicely():
    try:
        for win in bpy.context.window_manager.windows:
            for area in win.screen.areas:
                if area.type == "VIEW_3D":
                    sp = area.spaces[0]
                    sh = sp.shading
                    sh.type = "SOLID"
                    sh.show_cavity = True
                    sh.cavity_type = "BOTH"
                    sh.light = "STUDIO"
                    if bpy.context.scene.rw.show_colour and bpy.context.scene.rw.colour_picture:
                        sh.type = "MATERIAL"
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
    st = sc.rw
    k = float(job.get("k") or 1.0)
    st.busy = True                                    # don't carve while filling in the settings
    st.k = k
    st.picture = job["picture"]
    st.depth = job["depth"] / k
    st.tile_w, st.tile_h = job["tile_width"] / k, job["tile_height"] / k
    st.off_x, st.off_y = job.get("offset_x", 0.0) / k, job.get("offset_y", 0.0) / k
    st.detail = int(job.get("detail", 150))
    st.blur = int(job.get("blur", 1))
    st.mix = int(round(float(job.get("mix", 0.0)) * 100))
    st.seed = int(job.get("seed", 1))
    st.max_points = max(50, int(job.get("max_points", MAX_POINTS)) // 1000)
    st.light_out = not job.get("invert")
    st.crisp = int(round(float(job.get("crisp", 0.0)) * 100))
    st.patch = bool(job.get("patch"))
    st.allow_slow = bool(job.get("allow_slow"))
    st.arches = bool(job.get("arches", True))
    st.ends = bool(job.get("ends", True))
    st.show_colour = bool(job.get("colour", True))
    st.max_faces = max(5, int(job.get("max_faces", 150)))
    st.smooth = int(job.get("smooth", 2))
    st.colour_picture = ""
    st.out_obj = job.get("out_obj", "")
    st.busy = False

    plains = bpy.data.collections.get(PLAIN_COLL) or bpy.data.collections.new(PLAIN_COLL)
    if plains.name not in sc.collection.children:
        sc.collection.children.link(plains)
    walls = []
    for wall in job["walls"]:
        ex = list(wall.get("extra") or [])
        faces, marks, seen = [], [], set()
        for k, f in enumerate(wall["faces"]):           # the same triangle twice: keep it once
            key = tuple(sorted(f))
            if key in seen:
                continue
            seen.add(key)
            faces.append(tuple(f))
            marks.append(ex[k] if k < len(ex) else 0)
        me = build_mesh(wall["name"] + " (plain)", wall["verts"], faces,
                        {"rw_extra": marks} if any(marks) else None)
        tidy_mesh(me)
        gaps = close_gaps(me)
        shade_flat(me)
        print("Realistic Wall: %s - %s" % (wall["name"], "closed solid" if gaps == 0 else
                                           "%d open edges left" % gaps))
        plain = make_object(wall["name"] + " (plain)", me, plains)
        plain["rw_open"] = gaps
        ob = make_object(wall["name"], plain.data.copy())
        ob["rw_plain"] = plain.name
        ob["rw_normal"] = list(wall["normal"])
        ob["rw_point"] = list(wall["point"])
        if wall.get("barrel"):
            ob["rw_barrel"] = True
        walls.append(ob)
    plains.hide_viewport = True
    plains.hide_render = True
    msg = recarve_all(bpy.context)
    if msg:
        print("Realistic Wall:", msg)
    for ob in walls:
        ob.select_set(True)
    if walls:
        bpy.context.view_layer.objects.active = walls[0]
    if st.out_obj:
        keep_settings(bpy.context, save_file=False)       # tells the plugin the carving is done
    # keep this script in the Blender file, so the panel is there when it's opened again
    try:
        src = open(__file__, encoding="utf-8").read()
        t = bpy.data.texts.get("realistic_wall.py") or bpy.data.texts.new("realistic_wall.py")
        t.clear()
        t.write(src)
        t.use_module = True
    except Exception as e:
        print("Realistic Wall: script not kept in the file:", e)
    blend = job.get("out_blend")
    bpy.app.timers.register(view_nicely, first_interval=0.5)
    if blend:
        def save_later():                                  # once the wall is on screen
            try:
                bpy.ops.wm.save_as_mainfile(filepath=blend)
            except Exception as e:
                print("Realistic Wall: Blender file not saved:", e)
            return None
        bpy.app.timers.register(save_later, first_interval=2.0)
    print("Realistic Wall: done")


if IN_BLENDER:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if __name__ == "__main__" and argv:
        run(argv[0])
    else:
        register()             # opened again from a saved file: just put the panel back
'''


HEIGHT_WORDS = ("_disp", "_displacement", "_height", "_heightmap", "_bump")
COLOUR_WORDS = ("_diff", "_diffuse", "_col", "_color", "_colour", "_albedo", "_basecolor", "_base_color")


def colour_picture_for(path):
    """For a height picture (name_disp_4k.png) with its colour photo beside it (name_diff_4k.jpg),
    the colour photo's path - else None."""
    folder, fn = os.path.split(path)
    low = fn.lower()
    for w in HEIGHT_WORDS:
        i = low.find(w)
        if i < 0:
            continue
        stem, rest = low[:i], os.path.splitext(low[i + len(w):])[0]
        try:
            names = os.listdir(folder)
        except Exception:
            return None
        best = None
        for other in names:
            o = other.lower()
            if not o.startswith(stem) or other == fn:
                continue
            for cw in COLOUR_WORDS:
                if o.startswith(stem + cw) and o.endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp")):
                    score = (os.path.splitext(o[len(stem + cw):])[0] == rest, o.endswith((".jpg", ".jpeg")))
                    if best is None or score > best[0]:
                        best = (score, os.path.join(folder, other))
        return best[1] if best else None
    return None


def height_picture_for(path):
    """For a colour photo (name_diff_4k.jpg) with its height picture beside it (name_disp_4k.png),
    the height picture's path - else None."""
    folder, fn = os.path.split(path)
    low = fn.lower()
    for w in COLOUR_WORDS:
        i = low.find(w)
        if i < 0:
            continue
        stem, rest = low[:i], os.path.splitext(low[i + len(w):])[0]
        try:
            names = os.listdir(folder)
        except Exception:
            return None
        best = None
        for other in names:
            o = other.lower()
            if not o.startswith(stem) or other == fn:
                continue
            for hw in HEIGHT_WORDS:
                if o.startswith(stem + hw):
                    score = (os.path.splitext(o[len(stem + hw):])[0] == rest,
                             o.endswith((".png", ".tif", ".tiff", ".exr")))
                    if best is None or score > best[0]:
                        best = (score, os.path.join(folder, other))
        return best[1] if best else None
    return None


def make_job(walls, values, picture, work_dir, keep_blend):
    """Writes everything Blender needs into a new folder. Returns (job file, script file, obj file)."""
    stamp = time.strftime("%Y-%m-%d %H%M%S")
    folder = os.path.join(work_dir, "Realistic wall %s" % stamp)
    os.makedirs(folder, exist_ok=True)
    k = min(w['k'] for w in walls)
    job = {
        'picture': picture,
        'depth': values['depth'] * k, 'tile_width': values['tile_w'] * k, 'tile_height': values['tile_h'] * k,
        'offset_x': values['off_x'] * k, 'offset_y': values['off_y'] * k,
        'detail': int(values['detail']), 'blur': int(values['blur']), 'invert': not values['light_out'],
        'mix': values.get('mix', 0) / 100.0, 'seed': int(values.get('seed', 1)),
        'max_points': int(values.get('max_pts', 600)) * 1000, 'k': k,
        'crisp': values.get('crisp', 0) / 100.0, 'patch': bool(values.get('patch')),
        'allow_slow': bool(values.get('allow_slow')), 'colour': bool(values.get('colour', True)),
        'arches': bool(load_settings().get('arches', True)), 'ends': bool(load_settings().get('ends', True)),
        'max_faces': int(values.get('max_faces', 150)), 'smooth': int(values.get('smooth', 2)),
        'out_obj': os.path.join(folder, "realistic wall.obj"),
        'out_blend': os.path.join(folder, "realistic wall.blend") if keep_blend else "",
        'walls': [],
    }
    used = {}
    for w in walls:
        # 4.6: marked, so Scale Studio can leave these walls out and print everything else in one go
        try:
            ext = getattr(w['group'], 'ext', None)
            if isinstance(ext, dict):
                ext[SENT_KEY] = 1
        except Exception:
            pass
        pts, tris, extra = wall_mesh_data(w)
        fd = w['polys'][w['face']]
        nm = w['name']
        used[nm] = used.get(nm, 0) + 1
        if used[nm] > 1:
            nm = "%s (%d)" % (nm, used[nm])
        # only worth telling apart if some of it is the wall's own paint and some isn't
        if not (0 < sum(extra) < len(extra)):
            extra = []
        job['walls'].append({'name': nm, 'verts': pts, 'faces': tris, 'normal': list(fd['n']),
                             'point': list(fd['pts'][0]), 'extra': extra, 'barrel': bool(w.get('barrel'))})
    jp = os.path.join(folder, "job.json")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(job, f)
    sp = os.path.join(folder, "realistic_wall_blender.py")
    with open(sp, "w", encoding="utf-8") as f:
        f.write(BLENDER_SCRIPT)
    return jp, sp, job['out_obj']


def open_blender(prog, script, job):
    import subprocess
    prog = _main_exe(prog)
    if not prog or not os.path.isfile(prog):
        return "The 3D program wasn't found - set where it is on the Program page.", True
    try:
        # 5.4: no black text box beside Blender (it stayed open until Blender was closed)
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        subprocess.Popen([prog, "--python", script, "--", job], cwd=os.path.dirname(job), creationflags=flags)
    except Exception as e:
        return "Couldn't open the 3D program: %s" % e, True
    return ("Opening the 3D program... It carves the walls, then shows them. A big wall can take a minute "
            "or two."), False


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
    "find walls in the selected building": "Lists the walls in the selected building or groups (or the whole "
                                            "model if nothing is selected), with a tick box for each.",
    "include inside walls": "List Floor Plan's inside walls (room dividers) too.",
    "use the inside face of each wall": "Carves the inside face of the walls (the side facing the middle of "
                                         "the building) instead of the outside.",
    "tick all": "Ticks every wall that hasn't been given a stone face yet.",
    "untick all": "Unticks every wall.",
    "choose folder...": "Pick the folder your wall pictures are in.",
    "open folder": "Opens the folder in Windows, so you can add pictures to it.",
    "light parts stand out": "Ticked: light parts of the picture stand out and dark parts (the joints) sink "
                             "in. Untick it if your picture is the other way round.",
    "carve the walls": "Sends the ticked walls and the picture to your 3D program, which opens with the "
                       "walls carved.",
    "bring the walls back": "Puts the carved walls into the model, where the plain walls are.",
    "find it": "Looks for the 3D program in the usual places (the newest version first).",
    "keep the 3d program's file": "Saves the 3D program's own file beside the carved walls, so you can open "
                                  "it again later.",
    "info": "Shows how to use it.",
    "open at the last page used": "Ticked, the window opens at the page you had open last time.",
}

INFO_TEXT = ("<b>How to use it</b><br>"
             "1. <b>Walls</b>: pick the building to work on from the Building list (the selected one is picked for "
             "you). Tick the "
             "walls in the list, or click them in the picture on the left. Click the other side of a ticked "
             "wall to carve that side instead (the side that gets the stone is drawn brown).<br>"
             "2. <b>Picture</b>: choose the folder your wall pictures are in, and click a picture. Light parts "
             "stand out, dark parts (the joints) sink in. A height map (grey picture) works best, but a photo "
             "works too.<br>"
             "Set how big a piece of wall the picture shows (a picture called '2x2' is usually 2 x 2 m; "
             "'Get wall pictures online' sets it for you).<br>"
             "3. Click <b>Carve the walls</b>. Your 3D program opens with the walls carved. Its <b>Realistic "
             "Wall</b> panel (press N) has all the settings - depth, detail, crisp edges, hide the repeats, a "
             "quick 1 m test patch: change them and click Re-carve. Edit or sculpt the walls there if you like.<br>"
             "4. To print, click <b>Send to my printer</b> in the 3D program's panel: full detail, at Scale "
             "Studio's scale, straight into your slicer. That's the best way.<br>"
             "5. Only if you really need them in the model: in the panel's rolled-up <b>Back to IngeTrazo</b> "
             "section click <b>Send to IngeTrazo</b>, then <b>Bring the walls back</b> here. Carved walls are very "
             "detailed and can slow IngeTrazo right down. The Program page says what happens to the plain "
             "walls: left, hidden, or replaced by the carved ones.<br><br>"
             "Anything that stands out of the wall (a window or sill built in) is left alone, with plain wall "
             "behind it. Sizes are real-world mm - Scale Studio takes it down to your model scale.")


# ---------------------------------------------------------------------------
# The walls, drawn so you can click them
# ---------------------------------------------------------------------------
class WallPicker(QWidget):
    """The walls found, drawn in 3D. Click a wall to tick it; click the other side of a ticked wall
    to carve that side. Drag to turn it round, the wheel to zoom."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.walls = []
        self.ticked = set()
        self.yaw, self.pitch, self.zoom = -35.0, 25.0, 1.0
        self.on_pick = None
        self._press = None
        self._drawn = []          # (path, wall index, face index), back to front
        self.setMinimumSize(320, 300)
        self.setMouseTracking(True)
        self.hover = None

    def set_walls(self, walls, ticked):
        self.walls = walls
        self.ticked = set(ticked)
        self.update()

    def _project(self):
        pts = [q for w in self.walls for p in w['polys'] for q in p['pts']]
        if not pts:
            return None
        c = _mid(pts)
        cy, sy = math.cos(math.radians(self.yaw)), math.sin(math.radians(self.yaw))
        cp, sp = math.cos(math.radians(self.pitch)), math.sin(math.radians(self.pitch))

        def rot(q):
            x, y, z = q[0] - c[0], q[1] - c[1], q[2] - c[2]
            x, y = x * cy - y * sy, x * sy + y * cy
            y, z = y * cp + z * sp, -y * sp + z * cp
            return x, y, z
        rp = [rot(q) for q in pts]
        span = max(max(abs(r[0]) for r in rp), max(abs(r[2]) for r in rp)) or 1.0
        s = min(self.width(), self.height() - 30) / (2.2 * span) * self.zoom
        ox, oy = self.width() / 2.0, (self.height() + 24) / 2.0
        return rot, s, ox, oy, (cy, sy, cp, sp)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath, QBrush
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(236, 238, 240))
        p.setPen(QColor(70, 70, 70))
        p.drawText(QRectF(6, 4, self.width() - 12, 22), Qt.AlignLeft | Qt.AlignVCenter,
                   "Click a wall to tick it. Drag to turn, wheel to zoom." if self.walls else
                   "Pick the building on the Walls page to see its walls here.")
        pr = self._project()
        self._drawn = []
        if pr is None:
            p.end()
            return
        rot, s, ox, oy, (cy, sy, cp, sp) = pr
        view = (sy * cp * 0 + 0.0, 0.0, 0.0)
        items = []
        for wi, w in enumerate(self.walls):
            for fi, poly in enumerate(w['polys']):
                rr = [rot(q) for q in poly['pts']]
                depth = sum(r[1] for r in rr) / len(rr)
                n = poly['n']
                # the face's normal turned the same way (towards the viewer is -y after turning)
                nx, ny = n[0] * cy - n[1] * sy, n[0] * sy + n[1] * cy
                ny, nz = ny * cp + n[2] * sp, -ny * sp + n[2] * cp
                items.append((depth, wi, fi, rr, poly, ny))
        items.sort(key=lambda t: -t[0])          # far ones first
        for depth, wi, fi, rr, poly, facing in items:
            path = QPainterPath()
            path.setFillRule(Qt.OddEvenFill)
            path.moveTo(ox + rr[0][0] * s, oy - rr[0][2] * s)
            for r in rr[1:]:
                path.lineTo(ox + r[0] * s, oy - r[2] * s)
            path.closeSubpath()
            for h in poly['holes']:
                hh = [rot(q) for q in h]
                path.moveTo(ox + hh[0][0] * s, oy - hh[0][2] * s)
                for r in hh[1:]:
                    path.lineTo(ox + r[0] * s, oy - r[2] * s)
                path.closeSubpath()
            w = self.walls[wi]
            light = 0.65 + 0.35 * min(1.0, abs(facing))
            on_ = fi in w['stone'] if w.get('barrel') else fi == w['face']
            if wi in self.ticked and on_:
                base = (176, 112, 62)                     # the side that gets the stone face
            elif wi in self.ticked:
                base = (222, 205, 170)
            elif w.get('done'):
                base = (160, 175, 160)
            else:
                base = (200, 200, 204)
            col = QColor(*[int(min(255, c * light)) for c in base])
            p.setBrush(QBrush(col))
            pen = QPen(QColor(40, 90, 200) if wi == self.hover else QColor(90, 90, 90),
                       2.0 if wi == self.hover else 0.8)
            p.setPen(pen)
            p.drawPath(path)
            if wi in self.ticked and on_:
                p.setBrush(QBrush(QColor(90, 55, 30), Qt.DiagCrossPattern))
                p.setPen(Qt.NoPen)
                p.drawPath(path)
            self._drawn.append((path, wi, fi))
        p.end()

    def _hit(self, pos):
        for path, wi, fi in reversed(self._drawn):
            if path.contains(QPointF(pos)):
                return wi, fi
        return None

    def mousePressEvent(self, ev):
        self._press = (ev.position() if hasattr(ev, 'position') else ev.pos(), self.yaw, self.pitch)

    def mouseMoveEvent(self, ev):
        pos = ev.position() if hasattr(ev, 'position') else ev.pos()
        if self._press is not None and ev.buttons():
            p0, y0, t0 = self._press
            self.yaw = y0 + (pos.x() - p0.x()) * 0.5
            self.pitch = max(-89.0, min(89.0, t0 + (pos.y() - p0.y()) * 0.5))
            self.update()
            return
        hit = self._hit(pos)
        hv = hit[0] if hit else None
        if hv != self.hover:
            self.hover = hv
            self.setToolTip(self.walls[hv]['name'] if hv is not None else "")
            self.update()

    def mouseReleaseEvent(self, ev):
        pos = ev.position() if hasattr(ev, 'position') else ev.pos()
        if self._press is None:
            return
        p0 = self._press[0]
        self._press = None
        if abs(pos.x() - p0.x()) + abs(pos.y() - p0.y()) > 4:
            return                                     # it was a drag, not a click
        hit = self._hit(pos)
        if hit and self.on_pick:
            self.on_pick(*hit)

    def wheelEvent(self, ev):
        d = ev.angleDelta().y()
        self.zoom = max(0.3, min(8.0, self.zoom * (1.15 if d > 0 else 1 / 1.15)))
        self.update()


class KeyDrawing(QWidget):
    """What each lettered size is."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 490)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath, QFont
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 250, 248))
        dark = QPen(QColor(40, 40, 40), 1.2)
        red = QPen(QColor(200, 40, 40), 1.4)
        f = QFont(p.font())
        f.setBold(True)

        def letter(x, y, t):
            p.setFont(f)
            p.setPen(QColor(200, 40, 40))
            p.drawText(QRectF(x - 10, y - 10, 20, 20), Qt.AlignCenter, t)
            p.setFont(QFont())

        # ---- across the wall: the stone face cut in (A) ----
        p.setPen(dark)
        p.drawText(QRectF(10, 6, 300, 18), Qt.AlignLeft, "Looking down on the wall")
        x0, y0, W = 30.0, 40.0, 260.0
        path = QPainterPath()
        path.moveTo(x0, y0)
        import random
        rnd = random.Random(3)
        x = x0
        while x < x0 + W:
            seg = rnd.uniform(30, 55)
            x2 = min(x0 + W, x + seg)
            path.lineTo(x + 3, y0)
            path.lineTo(x + 6, y0 + 3)
            path.lineTo(x2 - 7, y0 + 3)
            path.lineTo(x2 - 3, y0)
            path.lineTo(x2, y0)
            if x2 < x0 + W:
                path.lineTo(x2, y0 + 14)
                path.lineTo(x2 + 4, y0 + 14)
                path.lineTo(x2 + 4, y0)
            x = x2 + 4
        path.lineTo(x0 + W, y0 + 60)
        path.lineTo(x0, y0 + 60)
        path.closeSubpath()
        p.setBrush(QColor(205, 195, 175))
        p.drawPath(path)
        p.setPen(red)
        jx = x0 + 60
        p.drawLine(QPointF(jx - 22, y0), QPointF(jx - 22, y0 + 14))
        p.drawLine(QPointF(jx - 26, y0), QPointF(jx - 18, y0))
        p.drawLine(QPointF(jx - 26, y0 + 14), QPointF(jx - 18, y0 + 14))
        letter(jx - 34, y0 + 7, "A")
        p.setPen(dark)
        p.drawText(QRectF(10, y0 + 66, 300, 34), Qt.AlignLeft | Qt.TextWordWrap,
                   "A  how deep the joints (the darkest parts of the picture) go.")

        # ---- the wall face: the picture repeated (B, C) and moved (F, G) ----
        top = 160.0
        p.drawText(QRectF(10, top, 300, 18), Qt.AlignLeft, "The wall face")
        fx, fy, fw, fh = 30.0, top + 30, 260.0, 170.0
        tw, th = 100.0, 80.0
        p.setBrush(QColor(228, 222, 210))
        p.setPen(dark)
        p.drawRect(QRectF(fx, fy, fw, fh))
        p.setPen(QPen(QColor(150, 140, 120), 1.0, Qt.DashLine))
        for i in range(1, 3):
            p.drawLine(QPointF(fx + i * tw, fy), QPointF(fx + i * tw, fy + fh))
        for j in range(1, 3):
            p.drawLine(QPointF(fx, fy + fh - j * th), QPointF(fx + fw, fy + fh - j * th))
        p.setBrush(QColor(176, 112, 62, 90))
        p.setPen(Qt.NoPen)
        p.drawRect(QRectF(fx, fy + fh - th, tw, th))
        p.setPen(red)
        p.drawLine(QPointF(fx, fy + fh + 12), QPointF(fx + tw, fy + fh + 12))
        letter(fx + tw / 2, fy + fh + 24, "B")
        p.drawLine(QPointF(fx - 12, fy + fh), QPointF(fx - 12, fy + fh - th))
        letter(fx - 22, fy + fh - th / 2, "C")
        p.setPen(dark)
        p.drawText(QRectF(10, fy + fh + 36, 310, 118), Qt.AlignLeft | Qt.TextWordWrap,
                   "B, C  how big a piece of wall one picture covers (shaded). It repeats across the "
                   "wall.\nF, G  move the picture along and up the wall.\nD  detail: points across one "
                   "picture.  E  smooths a grainy photo.\nH  hides the repeats (patches of a\nsecond copy).  I  a different set of patches.\nJ  most points per wall (limits D on a big wall).\nK  crisp edges: flatter faces, sharper joints.")
        p.end()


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
        n = len(self._buttons)
        per = max(1, -(-n // self._rows))         # tabs on each row
        for b in self._buttons:
            self._grid.removeWidget(b)
        for i, b in enumerate(self._buttons):
            self._grid.addWidget(b, i // per, i % per)

    def addTab(self, widget, title):
        b = QPushButton(title.replace("&&", "&"))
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
        return self._buttons[i].text() if 0 <= i < len(self._buttons) else ""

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


def _form(page):
    fl = QFormLayout(page)
    fl.setHorizontalSpacing(6)
    fl.setVerticalSpacing(4)
    return fl


class RealWallDialog(QDialog):
    CUSTOM = "-- Custom --"

    def __init__(self, viewport, tool=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self.found = []
        self.user_presets = load_presets()
        self._busy = False
        self._job_obj = None
        self._job_started = 0.0
        st = load_settings()

        lay = QVBoxLayout(self)
        self.info_box = QLabel(INFO_TEXT)
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)

        side = QHBoxLayout()
        lay.addLayout(side, 1)
        self.views = QTabWidget()
        self.picker = WallPicker()
        self.picker.on_pick = self.picked_in_view
        self.views.addTab(self.picker, "Walls")
        self.lbl_big = QLabel("No picture chosen yet.")
        self.lbl_big.setAlignment(Qt.AlignCenter)
        self.lbl_big.setMinimumSize(320, 300)
        self.views.addTab(self.lbl_big, "Picture")
        from PySide6.QtWidgets import QScrollArea
        ks = QScrollArea()
        ks.setWidgetResizable(True)
        ks.setWidget(KeyDrawing())
        self._key_view = ks                               # (sizes are set in the 3D program now)
        self.views.setTabToolTip(0, "The walls found. Click one to tick it; click the other side of a ticked "
                                    "wall to carve that side.")
        self.views.setTabToolTip(1, "The picture you've chosen.")

        side.addWidget(self.views, 1)

        self.tabs = TwoRowTabs(1)
        side.addWidget(self.tabs, 1)
        self._walls_page()
        self._picture_page(st)
        self._sizes_page()
        self._blender_page(st)
        self._roller_page(st)
        tips = ["Find the walls and tick the ones that get a stone face.",
                "Choose the picture of a wall, and how big a piece of wall it shows.",
                "Where your 3D program is, where the carved walls are saved, and what happens to the plain "
                "walls when the carved ones come back.",
                "Make a roller with the stone pattern on it, to roll a stone wall into clay, DAS or foam."]
        for i, t in enumerate(tips):
            self.tabs.setTabToolTip(i, t)

        # ---- presets ----
        prow = QHBoxLayout()
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        try:
            self.cb_preset.setMinimumContentsLength(16)
            self.cb_preset.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        except Exception:
            pass
        prow.addWidget(self.cb_preset, 1)
        b_up = QPushButton("▲")
        b_up.setToolTip("Moves the preset you have open up the list.")
        b_dn = QPushButton("▼")
        b_dn.setToolTip("Moves the preset you have open down the list.")
        for b_ in (b_up, b_dn):
            b_.setFixedWidth(28)
            prow.addWidget(b_)
        self.btn_save = QPushButton("Save")
        b_saveas = QPushButton("Save as...")
        b_del = QPushButton("Delete")
        b_fold = QPushButton("Folder")
        for b_ in (self.btn_save, b_saveas, b_del, b_fold):
            prow.addWidget(b_)
        self.preset_bar = QWidget()
        self.preset_bar.setLayout(prow)
        lay.addWidget(self.preset_bar)
        self.preset_bar.setVisible(False)                 # sizes are tuned in the 3D program now

        brow = QHBoxLayout()
        self.btn_make = QPushButton("Carve the walls")
        self.btn_make.setDefault(True)
        self.btn_back = QPushButton("Bring the walls back...")
        self.btn_back.setToolTip("Only if you really need the carved walls in the model - they're very detailed and "
                                 "can slow IngeTrazo right down. Printing from the 3D program is best.")
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.toggled.connect(self.info_box.setVisible)
        self.cb_lasttab = QCheckBox("Open at the last page used")
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        b_close = QPushButton("Close")
        self.b_reset = QPushButton("Reset to defaults")
        self.b_reset.setToolTip("Puts all the carving settings back to how they start (the picture you've "
                                "picked is kept). The 3D program has the same button in its panel.")
        self.cb_patch = QCheckBox("1 m test patch")
        self.cb_patch.setToolTip("Carves just a 1 m square in the middle of each ticked wall - quick, to try the "
                                 "settings. Untick it for the whole wall.")
        self.cb_patch.setChecked(bool(st.get('patch')))
        self.cb_patch.toggled.connect(lambda on: save_settings(patch=bool(on)))
        brow.addWidget(self.btn_make)
        brow.addWidget(self.cb_patch)
        self.cb_patch.setVisible(False)                   # the test patch is in the 3D program's panel
        brow.addWidget(self.btn_back)
        brow.addStretch(1)
        brow.addWidget(self.b_reset)
        brow.addWidget(self.b_info)
        brow.addWidget(self.cb_lasttab)
        brow.addWidget(b_close)
        lay.addLayout(brow)
        self.lbl_status = QLabel()
        self.lbl_status.setWordWrap(True)
        lay.addWidget(self.lbl_status)
        lay.setSpacing(4)
        lay.setContentsMargins(8, 8, 8, 8)

        self.refresh_presets()
        self.set_values(st)
        self.cb_preset.currentIndexChanged.connect(self.apply_preset)
        b_up.clicked.connect(lambda: self.move_preset(-1))
        b_dn.clicked.connect(lambda: self.move_preset(1))
        self.btn_save.clicked.connect(self.save_preset)
        b_saveas.clicked.connect(lambda: self.save_preset_as())
        b_del.clicked.connect(self.delete_preset)
        b_fold.clicked.connect(lambda: self._open_in_windows(PRESET_DIR))
        self.btn_make.clicked.connect(self.make_it)
        self.btn_back.clicked.connect(self.bring_back_clicked)
        b_close.clicked.connect(self.close)
        self.b_reset.clicked.connect(self.reset_defaults)
        if self.cb_lasttab.isChecked():
            try:
                self.tabs.setCurrentIndex(int(st.get('tab', 0)))
            except Exception:
                pass
        self.tabs.currentChanged.connect(lambda i: save_settings(tab=int(i)))
        self.cb_lasttab.toggled.connect(lambda on: save_settings(remember_tab=bool(on)))
        last = st.get('last_preset')
        if last and last in self.preset_order():
            self.refresh_presets(select=last)
        # when Blender has finished, say so
        self._watch = QTimer(self)
        self._watch.timeout.connect(self.watch_job)
        self._watch.start(2000)
        if st.get('last_job') and os.path.isfile(st['last_job']):
            self._job_obj = st['last_job']
        QTimer.singleShot(150, self._first_find)

    def _first_find(self):
        """When the window opens: picks the building (the selected one, else the biggest model)
        and finds its walls straight away."""
        try:
            self.refresh_buildings()
            self.find()
        except Exception as e:
            print("%s: couldn't find the walls by itself: %s" % (PLUGIN_NAME, e))

    # ---- pages ----
    def _page(self, title):
        from PySide6.QtWidgets import QScrollArea, QFrame
        pg = QWidget()
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QFrame.NoFrame)
        sa.setWidget(pg)
        self.tabs.addTab(sa, title)
        return pg

    def _walls_page(self):
        from PySide6.QtWidgets import QAbstractItemView
        lay = QVBoxLayout(self._page("Walls"))
        info = QLabel("Pick the building to work on, then tick the walls that get a stone face - here, or by "
                      "clicking them in the picture on the left. The side that gets the stone is drawn brown: "
                      "click the other side of a ticked wall to swap.")
        info.setWordWrap(True)
        lay.addWidget(info)
        brow_ = QHBoxLayout()
        brow_.addWidget(QLabel("Building:"))
        self.cb_building = QComboBox()
        self.cb_building.setToolTip("The building (model) to work on. If you've selected something in the model, "
                                    "its building is picked for you.")
        brow_.addWidget(self.cb_building, 1)
        b_sel = QPushButton("Use the selected one")
        b_sel.setToolTip("Picks the building you've selected in the model.")
        brow_.addWidget(b_sel)
        lay.addLayout(brow_)
        b_find = QPushButton("Find walls again")
        b_find.setToolTip("Looks at the building again (after you've changed it).")
        lay.addWidget(b_find)
        self._tops = []
        self.cb_inside_walls = QCheckBox("Include inside walls")
        self.cb_inside_faces = QCheckBox("Use the inside face of each wall")
        lay.addWidget(self.cb_inside_walls)
        lay.addWidget(self.cb_inside_faces)
        st_ = load_settings()
        self.cb_arches = QCheckBox("Carve inside the arches")
        self.cb_arches.setToolTip("Carves the insides of arches and openings too - the curved underside of "
                                  "an arch and the sides of the piers under it.")
        self.cb_arches.setChecked(bool(st_.get('arches', True)))
        self.cb_arches.toggled.connect(lambda on: save_settings(arches=bool(on)))
        self.cb_ends = QCheckBox("Carve the wall ends")
        self.cb_ends.setToolTip("Carves the upright ends of each wall too, where you see a wall end on (like a "
                                "face wall at the end of a bridge). Untick it for walls glued end to end, so "
                                "the ends stay flat for the glue.")
        self.cb_ends.setChecked(bool(st_.get('ends', True)))
        self.cb_ends.toggled.connect(lambda on: save_settings(ends=bool(on)))
        row_c = QHBoxLayout()
        row_c.addWidget(self.cb_arches)
        row_c.addWidget(self.cb_ends)
        row_c.addStretch(1)
        lay.addLayout(row_c)
        self.lst_walls = QListWidget()
        self.lst_walls.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.lst_walls.setToolTip("Ticked walls get a stone face. Click a line to light the wall up in the model.")
        lay.addWidget(self.lst_walls, 1)
        row = QHBoxLayout()
        b_all = QPushButton("Tick all")
        b_none = QPushButton("Untick all")
        row.addWidget(b_all)
        row.addWidget(b_none)
        row.addStretch(1)
        lay.addLayout(row)
        self.lbl_walls = QLabel()
        self.lbl_walls.setWordWrap(True)
        lay.addWidget(self.lbl_walls)
        b_find.clicked.connect(self.find)
        b_sel.clicked.connect(lambda: (self.refresh_buildings(True), self.find()))
        self.cb_building.currentIndexChanged.connect(lambda *_: None if self._busy else self.find())
        self.cb_inside_walls.toggled.connect(lambda *_: self.find() if self.found else None)
        self.cb_inside_faces.toggled.connect(lambda *_: self.find() if self.found else None)
        b_all.clicked.connect(lambda: self._tick_all(True))
        b_none.clicked.connect(lambda: self._tick_all(False))
        self.lst_walls.itemChanged.connect(lambda *_: self._sync_picker())
        self.lst_walls.itemSelectionChanged.connect(self._light_up)

    def _picture_page(self, st):
        lay = QVBoxLayout(self._page("Picture"))
        info = QLabel("Choose the folder your wall pictures are in, then click a picture. Light parts stand "
                      "out, dark parts sink in.")
        info.setWordWrap(True)
        lay.addWidget(info)
        self.ed_folder = QLineEdit()
        self.ed_folder.setReadOnly(True)
        lay.addWidget(self.ed_folder)
        row = QHBoxLayout()
        b_choose = QPushButton("Choose folder...")
        b_open = QPushButton("Open folder")
        b_online = QPushButton("Get wall pictures online...")
        b_online.setToolTip("Browse free wall, brick and stone pictures from Poly Haven (CC0) and download one "
                            "into this folder - it's picked for you, with B and C set to its size.")
        row.addWidget(b_choose)
        row.addWidget(b_open)
        row.addWidget(b_online)
        row.addStretch(1)
        lay.addLayout(row)
        b_online.clicked.connect(self.get_online)
        from PySide6.QtWidgets import QListView
        self.lst_pics = QListWidget()
        self.lst_pics.setViewMode(QListView.IconMode)
        self.lst_pics.setIconSize(QSize(96, 96))
        self.lst_pics.setGridSize(QSize(116, 128))
        self.lst_pics.setResizeMode(QListView.Adjust)
        self.lst_pics.setMovement(QListView.Static)
        self.lst_pics.setWordWrap(True)
        self.lst_pics.setToolTip("Click the picture to use. Right-click one to take it off the list or delete it.")
        self.lst_pics.setContextMenuPolicy(Qt.CustomContextMenu)
        self.lst_pics.customContextMenuRequested.connect(self._pics_menu)
        lay.addWidget(self.lst_pics, 1)
        drow = QHBoxLayout()
        b_hide = QPushButton("Take off the list")
        b_hide.setToolTip("Hides the clicked picture here - the file stays in the folder. 'Show hidden ones' "
                          "brings it back.")
        b_del = QPushButton("Delete the file...")
        b_del.setToolTip("Deletes the clicked picture's file (it goes to the Recycle Bin, so you can get it back "
                         "from there).")
        self.b_unhide = QPushButton("Show hidden ones")
        self.b_unhide.setToolTip("Puts the pictures you've taken off the list back on it.")
        drow.addWidget(b_hide)
        drow.addWidget(b_del)
        drow.addWidget(self.b_unhide)
        drow.addStretch(1)
        lay.addLayout(drow)
        b_hide.clicked.connect(lambda: self.hide_picture(self._clicked_pic()))
        b_del.clicked.connect(lambda: self.delete_picture(self._clicked_pic()))
        self.b_unhide.clicked.connect(self.unhide_pictures)
        self.lbl_pic = QLabel("No picture chosen.")
        self.lbl_pic.setWordWrap(True)
        self.lbl_pic.setStyleSheet("font-weight: bold;")
        lay.addWidget(self.lbl_pic)
        self.cb_light = QCheckBox("Light parts stand out")
        lay.addWidget(self.cb_light)
        self.cb_light.setVisible(False)                   # set in the 3D program's Picture section
        self._pic_lay = lay
        self.picture = st.get('picture', '')
        b_choose.clicked.connect(self.choose_folder)
        b_open.clicked.connect(lambda: self._open_in_windows(self.ed_folder.text()))
        self.lst_pics.itemClicked.connect(self.picture_clicked)
        self.set_folder(st.get('folder', ''))

    def _sizes_page(self):
        self._sizes_holder = QWidget()                    # not shown: the sizes are tuned in the 3D program
        fl = _form(self._sizes_holder)
        self.sp = {}

        def dbl(key, label, lo, hi, step, dec=0, suffix=" mm", tip=""):
            s = QDoubleSpinBox()
            s.setRange(lo, hi)
            s.setDecimals(dec)
            s.setSingleStep(step)
            s.setSuffix(suffix)
            s.setToolTip(tip)
            lab = QLabel(label)
            lab.setToolTip(tip)
            fl.addRow(lab, s)
            self.sp[key] = s

        def num(key, label, lo, hi, tip=""):
            s = QSpinBox()
            s.setRange(lo, hi)
            s.setToolTip(tip)
            lab = QLabel(label)
            lab.setToolTip(tip)
            fl.addRow(lab, s)
            self.sp[key] = s
        dbl('depth', "A   Depth of the joints", 1, 500, 5, 1,
            tip="How deep the darkest parts of the picture (the joints) are cut into the wall, in real mm. "
                "30 mm is about 0.4 mm on an OO model.")
        dbl('tile_w', "B   Picture covers - across", 50, 20000, 100,
            tip="How wide a piece of real wall the picture shows. A picture called '2x2' is usually 2000 mm. "
                "Bigger is better: the fewer times it repeats, the less it shows.")
        dbl('tile_h', "C   Picture covers - up", 50, 20000, 100,
            tip="How tall a piece of real wall the picture shows.")
        num('detail', "D   Detail (points across the picture)", 20, 2000,
            tip="How many points across one picture - the resolution. More is sharper but slower, and a "
                "bigger file. 150 is a point every 17 mm on a 2.5 m picture, 300 every 8 mm.")
        num('blur', "E   Smooth the picture", 0, 10,
            tip="Smooths a grainy photo before it's used. 0 for a clean height map.")
        dbl('off_x', "F   Move picture along", -20000, 20000, 50,
            tip="Slides the picture along the wall, to line the stones up with a corner or an opening.")
        dbl('off_y', "G   Move picture up", -20000, 20000, 50,
            tip="Slides the picture up the wall, to line a course up with the ground.")
        num('mix', "H   Hide the repeats (%)", 0, 100,
            tip="A small picture repeated across a big wall shows the same stones over and over. This "
                "mixes in a second copy (slid along and mirrored, courses kept level) in big random "
                "patches, so the repeats don't show. 0 = off.")
        num('seed', "I   Pattern number", 1, 999,
            tip="Change this for a different set of mixed-in patches.")
        num('max_pts', "J   Most points per wall (thousands)", 50, 20000,
            tip="Limits how many points a wall's stone face is made of, so the cut doesn't take too long. "
                "On a big wall this can bring the detail (D) down - the note below says when. Raise it if "
                "your PC can cope: 600 is quick, 3000 takes a few minutes.")
        num('crisp', "K   Crisp edges (%)", 0, 100,
            tip="Flatter brick and stone faces and sharper steps down into the joints, judged against the "
                "wall round each one (big hollows stay). 50 is a good start; 100 is very sharp.")
        self.lbl_detail = QLabel()
        self.lbl_detail.setWordWrap(True)
        fl.addRow(self.lbl_detail)
        # B and C on the Picture page: how big a piece of wall the picture shows
        pf = QFormLayout()
        lab_b = QLabel("Picture covers - across")
        lab_c = QLabel("Picture covers - up")
        for lab_, key in ((lab_b, 'tile_w'), (lab_c, 'tile_h')):
            lab_.setToolTip(self.sp[key].toolTip())
            pf.addRow(lab_, self.sp[key])
            self.sp[key].valueChanged.connect(self._touched)
        note = QLabel("Everything else (depth, detail, crisp edges...) is set in the 3D program's Realistic "
                      "Wall panel, where you can see it.")
        note.setWordWrap(True)
        note.setStyleSheet("color: #555;")
        pf.addRow(note)
        self._pic_lay.addLayout(pf)
        for s in self.sp.values():
            s.valueChanged.connect(self.changed)

    def _blender_page(self, st):
        lay = QVBoxLayout(self._page("Program"))
        info = QLabel("Your 3D program carves the walls and opens with them, ready to look at and print "
                      "(Send to my printer). Bringing them back into the model is only for when you really need "
                      "to - they can slow IngeTrazo right down.")
        info.setWordWrap(True)
        lay.addWidget(info)
        lay.addWidget(QLabel("The 3D program that carves the walls:"))
        self.ed_blender = QLineEdit()
        self.ed_blender.setPlaceholderText("Not found yet - click Find it or Choose...")
        lay.addWidget(self.ed_blender)
        row = QHBoxLayout()
        b_find = QPushButton("Find it")
        b_pick = QPushButton("Choose...")
        b_pick.setToolTip("Pick the program yourself.")
        row.addWidget(b_find)
        row.addWidget(b_pick)
        row.addStretch(1)
        lay.addLayout(row)
        lay.addWidget(QLabel("Carved walls are saved in:"))
        self.ed_work = QLineEdit()
        self.ed_work.setReadOnly(True)
        lay.addWidget(self.ed_work)
        row2 = QHBoxLayout()
        b_work = QPushButton("Choose...")
        b_work.setToolTip("Pick the folder the carved walls are saved in.")
        b_wopen = QPushButton("Open folder")
        row2.addWidget(b_work)
        row2.addWidget(b_wopen)
        row2.addStretch(1)
        lay.addLayout(row2)
        self.cb_keep = QCheckBox("Keep the 3D program's file")
        lay.addWidget(self.cb_keep)
        self.cb_slow = QCheckBox("Allow the slow cut")
        self.cb_slow.setToolTip("The quick cut needs each wall to be a closed solid. If it isn't, the slow cut "
                                "is used instead - by itself on walls up to about a gable end's size (a couple "
                                "of minutes); tick this to allow it on bigger walls too (it can take a long time).")
        self.cb_slow.setChecked(bool(st.get('allow_slow')))
        self.cb_slow.toggled.connect(lambda on: save_settings(allow_slow=bool(on)))
        lay.addWidget(self.cb_slow)
        self.cb_slow.setVisible(False)                    # in the 3D program's panel
        self.cb_colour = QCheckBox("Show the colours in the 3D program")
        self.cb_colour.setToolTip("Puts the colour photo (found beside the height picture) on the carved walls, "
                                  "lined up with the bricks - just for looking, the shape doesn't change.")
        self.cb_colour.setChecked(bool(st.get('colour', True)))
        self.cb_colour.toggled.connect(lambda on: save_settings(colour=bool(on)))
        lay.addWidget(self.cb_colour)
        self.cb_colour.setVisible(False)                  # in the 3D program's Picture section
        row3 = QHBoxLayout()
        lab_mf = QLabel("L   Most faces brought back (thousands)")
        self.sp_faces = QSpinBox()
        self.sp_faces.setRange(5, 5000)
        self.sp_faces.setValue(int(st.get('max_faces', 150)))
        tip = ("What comes back to IngeTrazo is thinned to about this many triangles, keeping the bricks and "
               "joints - IngeTrazo slows right down (or seizes up) with too many. The wall in the 3D program keeps "
               "all its detail. 150 is safe; try 300 if your PC copes.")
        self.sp_faces.setToolTip(tip)
        lab_mf.setToolTip(tip)
        self.sp_faces.valueChanged.connect(lambda v: save_settings(max_faces=int(v)))
        row3.addWidget(lab_mf)
        row3.addWidget(self.sp_faces)
        lab_mf.setVisible(False)                          # L and M are in the 3D program's panel
        self.sp_faces.setVisible(False)
        row3.addStretch(1)
        lay.addLayout(row3)
        row4 = QHBoxLayout()
        lab_sm = QLabel("M   Smooth the stone (times)")
        self.sp_smooth = QSpinBox()
        self.sp_smooth.setRange(0, 10)
        self.sp_smooth.setValue(int(st.get('smooth', 2)))
        tip = ("Smooths the cut-in parts (joints, broken bits) of what comes back into IngeTrazo, so it's less "
               "crinkly there. Never used for printing - 'Send to my printer' always gets the full detail. 0 = off.")
        self.sp_smooth.setToolTip(tip)
        lab_sm.setToolTip(tip)
        self.sp_smooth.valueChanged.connect(lambda v: save_settings(smooth=int(v)))
        row4.addWidget(lab_sm)
        row4.addWidget(self.sp_smooth)
        lab_sm.setVisible(False)
        self.sp_smooth.setVisible(False)
        row4.addStretch(1)
        lay.addLayout(row4)
        lay.addWidget(QLabel("When the carved walls come back:"))
        self.cb_back = QComboBox()
        for label, key in BACK_MODES:
            self.cb_back.addItem(label, key)
        self.cb_back.setToolTip("What happens to the plain walls when 'Bring the walls back' brings in the carved "
                                "ones. Hide: they're hidden (Show/Hide shows them again). Replace: the carved wall "
                                "takes the plain wall's place in the building, with its name. Undo works for both.")
        i = max(0, self.cb_back.findData(st.get('back_mode', 'hide')))
        self.cb_back.setCurrentIndex(i)
        self.cb_back.currentIndexChanged.connect(lambda *_: save_settings(back_mode=self.cb_back.currentData()))
        lay.addWidget(self.cb_back)
        lay.addStretch(1)
        self.ed_blender.setText(find_blender(st.get('blender', '')))
        self.ed_work.setText(st.get('work_dir') or WORK_DIR)
        self.cb_keep.setChecked(bool(st.get('keep_blend', True)))
        b_find.clicked.connect(self.find_blender_clicked)
        b_pick.clicked.connect(self.pick_blender)
        b_work.clicked.connect(self.pick_work)
        b_wopen.clicked.connect(lambda: self._open_in_windows(self.ed_work.text()))
        self.ed_blender.editingFinished.connect(lambda: save_settings(blender=self.ed_blender.text().strip()))
        self.cb_keep.toggled.connect(lambda on: save_settings(keep_blend=bool(on)))

    # ---- walls ----
    def _roller_page(self, st):
        lay = QVBoxLayout(self._page("Roller"))
        info = QLabel("Makes a roller with the wall pattern turned inside out - the stones sunk in and the joints "
                      "standing proud - to roll a stone or brick wall into clay, DAS, air-drying clay or foam. "
                      "It uses the picture on the Picture page and needs no 3D program. The sizes here are the "
                      "printed roller's own sizes: print it at 100%, don't scale it.")
        info.setWordWrap(True)
        lay.addWidget(info)
        ro = dict(ROLLER_DEFAULTS)
        for k_ in ('tile_w', 'tile_h'):                   # the picture's size, as the 3D program has it
            if st.get(k_):
                ro[k_] = float(st[k_])
        ro.update(st.get('roller') or {})
        holder = QWidget()
        fl = _form(holder)
        lay.addWidget(holder)
        self._roller_holder = holder
        self.cb_r_scale = QComboBox()
        for n_, v_ in ROLLER_SCALES:
            self.cb_r_scale.addItem(n_, v_)
        i_ = next((k for k, (n_, v_) in enumerate(ROLLER_SCALES) if abs(v_ - ro['scale']) < 1e-6), 0)
        self.cb_r_scale.setCurrentIndex(i_)
        self.cb_r_scale.setToolTip("The scale of the wall it rolls - the stones come out the right size for it.")
        fl.addRow("Scale", self.cb_r_scale)
        self.r_sp = {}

        def dbl(key, label, lo, hi, step, dec, suffix, tip):
            sb = QDoubleSpinBox()
            sb.setRange(lo, hi)
            sb.setDecimals(dec)
            sb.setSingleStep(step)
            sb.setSuffix(suffix)
            sb.setValue(float(ro.get(key, ROLLER_DEFAULTS[key])))
            sb.setToolTip(tip)
            lab = QLabel(label)
            lab.setToolTip(tip)
            fl.addRow(lab, sb)
            self.r_sp[key] = sb
            sb.valueChanged.connect(self._roller_note)
        dbl('tile_w', "Picture covers - across", 50, 20000, 100, 0, " mm (real wall)",
            "How wide a piece of real wall the picture shows (the same as B in the 3D program). A '2x2' "
            "picture is usually 2000 mm.")
        dbl('tile_h', "Picture covers - up", 50, 20000, 100, 0, " mm (real wall)",
            "How tall a piece of real wall the picture shows.")
        dbl('diameter', "Roller diameter (about)", 10, 200, 1, 1, " mm",
            "How fat the roller is. It's adjusted a little so a whole number of pictures goes round it - then "
            "the pattern meets with no join.")
        dbl('width', "Roller width", 5, 300, 5, 1, " mm", "How wide a strip it rolls.")
        dbl('depth', "Pattern depth", 0.1, 5, 0.1, 2, " mm",
            "How deep the stones are sunk into the roller, so how far they stand out on the clay. 0.4 - 0.8 mm "
            "suits OO.")
        dbl('hole', "Handle hole", 0, 50, 0.5, 1, " mm", "A hole through the middle for a dowel, a rod or a "
            "printed handle. 0 = no hole.")
        self.cb_r_detail = QComboBox()
        for n_, v_ in ROLLER_DETAIL:
            self.cb_r_detail.addItem(n_, v_)
        self.cb_r_detail.setCurrentIndex(next((k for k, (n_, v_) in enumerate(ROLLER_DETAIL)
                                               if abs(v_ - ro['cell']) < 1e-6), 1))
        self.cb_r_detail.setToolTip("How close the points are. Fine is best for resin; Coarse makes a smaller "
                                    "file for FDM.")
        fl.addRow("Detail", self.cb_r_detail)
        self.cb_r_model = QCheckBox("Also put a lighter copy in the model (to look at - print the STL file)")
        self.cb_r_model.setChecked(bool(ro.get('to_model')))
        lay.addWidget(self.cb_r_model)
        self.cb_r_scale.currentIndexChanged.connect(self._roller_note)
        self.cb_r_detail.currentIndexChanged.connect(self._roller_note)
        self.lbl_roller = QLabel()
        self.lbl_roller.setWordWrap(True)
        lay.addWidget(self.lbl_roller)
        row = QHBoxLayout()
        self.b_roller = QPushButton("Make the roller")
        self.b_roller.setToolTip("Saves the roller as an STL file in the carved walls folder (Program page), "
                                 "ready for your slicer.")
        b_rfold = QPushButton("Open folder")
        row.addWidget(self.b_roller)
        row.addWidget(b_rfold)
        row.addStretch(1)
        lay.addLayout(row)
        lay.addStretch(1)
        self.b_roller.clicked.connect(self.make_roller_clicked)
        b_rfold.clicked.connect(lambda: self._open_in_windows(self._roller_folder()))
        self._roller_note()

    def _roller_opts(self):
        o = {k: sb.value() for k, sb in self.r_sp.items()}
        o['scale'] = float(self.cb_r_scale.currentData())
        o['cell'] = float(self.cb_r_detail.currentData())
        o['to_model'] = self.cb_r_model.isChecked()
        return o

    def _roller_folder(self):
        try:
            base = self.ed_work.text().strip() or WORK_DIR
        except Exception:
            base = WORK_DIR
        return os.path.join(base, "Rollers")

    def _roller_note(self, *_):
        try:
            s_ = roller_sizes(self._roller_opts())
            self.lbl_roller.setText("It'll be %.1f mm across and %.1f mm wide, with the picture going round %d "
                                    "time%s (each one %.1f x %.1f mm on the roller)."
                                    % (s_['dia'], s_['width'], s_['k'], "" if s_['k'] == 1 else "s",
                                       s_['tile_u'], s_['tile_v']))
        except Exception as e:
            self.lbl_roller.setText(str(e))

    def make_roller_clicked(self):
        if not self.picture or not os.path.isfile(self.picture):
            self.tabs.setCurrentIndex(1)
            QMessageBox.information(self, PLUGIN_NAME, "Choose a picture of a wall first (Picture page).")
            return
        o = self._roller_opts()
        save_settings(roller=o)
        from PySide6.QtWidgets import QApplication
        self.say("Making the roller...")
        QApplication.processEvents()
        try:
            light = bool(self.cb_light.isChecked())
        except Exception:
            light = True
        try:
            stl, obj, s_ = make_roller(self.picture, o, self._roller_folder(), light,
                                       progress=lambda f: QApplication.processEvents())
        except Exception as e:
            self.say("Couldn't make the roller: %s" % e, True)
            return
        msg = ("Roller made: %.1f mm across, %.1f mm wide (%d triangles), saved as %s in the Rollers folder. "
               "Print it standing up, at 100%%." % (s_['dia'], s_['width'], s_['tris'], os.path.basename(stl)))
        warn = False
        if obj:
            m2, warn = bring_back(self.viewport, obj, 'leave', prefix="")
            msg += " " + (m2.replace("Brought back 1 wall", "Put a copy in the model").split(" The plain")[0]
                          if not warn else m2)
        self.say(msg, warn)

    def refresh_buildings(self, use_selected=False):
        """Fills the Building list with the models in the scene, picking the selected one (or the only
        one) if there is one."""
        scene = getattr(self.viewport, 'scene', None)
        if scene is None:
            return
        tops = [t for t in _items(getattr(scene, 'groups', None)) if _kids(t) or getattr(t, 'mesh', None) is not None]
        was = self.cb_building.currentData()
        chosen = None
        sel = [e for e in _items(getattr(scene, 'selection', None)) if getattr(e, 'mesh', None) is not None or _kids(e)]
        mine = []
        for e in sel:
            b = building_of(scene, e)
            if b is not None and all(b is not x for x in mine):
                mine.append(b)
        if mine:
            chosen = max(mine, key=_model_size)
        if chosen is None and not use_selected and was is not None and was < len(self._tops):
            old = self._tops[was]
            chosen = next((t for t in tops if t is old), None)
        if chosen is None and tops:
            chosen = max(tops, key=_model_size)     # a figure or a tree beside it isn't the building
        self._busy = True
        self._tops = tops
        self.cb_building.clear()
        self.cb_building.addItem("-- pick a building --", None)
        used = {}
        for i, t in enumerate(tops):
            nm = str(getattr(t, 'name', '') or "Model %d" % (i + 1))
            used[nm] = used.get(nm, 0) + 1
            self.cb_building.addItem(nm if used[nm] == 1 else "%s (%d)" % (nm, used[nm]), i)
        if chosen is not None:
            self.cb_building.setCurrentIndex(1 + next(i for i, t in enumerate(tops) if t is chosen))
        self._busy = False

    def find(self):
        scene = getattr(self.viewport, 'scene', None)
        if scene is None:
            return
        if self.cb_building.count() == 0 or self.cb_building.currentData() is None:
            self.refresh_buildings()
        idx = self.cb_building.currentData()
        top = self._tops[idx] if idx is not None and idx < len(self._tops) else None
        if top is None:
            self.found = []
            self.lst_walls.clear()
            self.lbl_walls.setText("There's more than one model here: pick the building to work on from the "
                                   "Building list (or select it in the model and click 'Use the selected one').")
            self._sync_picker()
            return
        save_settings(inside_walls=self.cb_inside_walls.isChecked(), inside_faces=self.cb_inside_faces.isChecked())
        try:
            self.found = find_walls(scene, self.cb_inside_walls.isChecked(), self.cb_inside_faces.isChecked(), top)
        except Exception as e:
            self.found = []
            QMessageBox.warning(self, PLUGIN_NAME, "Could not look for walls:\n%s" % e)
        self.lst_walls.blockSignals(True)
        self.lst_walls.clear()
        for i, w in enumerate(self.found):
            txt = "%s  -  %.0f x %.0f mm" % (w['name'], w['length'], w['height'])
            if w['done']:
                txt += "  - has a stone face"
            it = QListWidgetItem(txt)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Unchecked)
            self.lst_walls.addItem(it)
        self.lst_walls.blockSignals(False)
        if self.found:
            self.lbl_walls.setText("Found %d wall%s. Tick the ones to carve." % (
                len(self.found), "" if len(self.found) == 1 else "s"))
        else:
            self.lbl_walls.setText("No walls found in that building. Pick another building, or make sure its "
                                   "walls are plain (not already bricked).")
        self._sync_picker()
        self.views.setCurrentIndex(0)

    def _tick_all(self, on):
        self.lst_walls.blockSignals(True)
        for i in range(self.lst_walls.count()):
            w = self.found[i] if i < len(self.found) else None
            self.lst_walls.item(i).setCheckState(
                Qt.Checked if on and w is not None and not w['done'] else Qt.Unchecked)
        self.lst_walls.blockSignals(False)
        self._sync_picker()

    def ticked(self):
        return [i for i in range(self.lst_walls.count())
                if self.lst_walls.item(i).checkState() == Qt.Checked and i < len(self.found)]

    def _sync_picker(self):
        self.picker.set_walls(self.found, self.ticked())
        self.changed()

    def picked_in_view(self, wi, fi):
        """A click on a wall in the picture: ticks it, or swaps the side, or unticks it."""
        w = self.found[wi]
        it = self.lst_walls.item(wi)
        if it.checkState() != Qt.Checked:
            it.setCheckState(Qt.Checked)
            if fi in (w['front'], w['back']):
                w['face'] = fi
        elif fi == w['face'] or w.get('barrel'):
            it.setCheckState(Qt.Unchecked)
        elif fi in (w['front'], w['back']) or abs(w['polys'][fi]['area']) > 0.2 * abs(w['polys'][w['face']]['area']):
            w['face'] = fi                    # carve this side instead
            self._sync_picker()
        else:
            it.setCheckState(Qt.Unchecked)
        self.lst_walls.setCurrentRow(wi)

    def _light_up(self):
        scene = getattr(self.viewport, 'scene', None)
        rows = sorted({self.lst_walls.row(it) for it in self.lst_walls.selectedItems()})
        if scene is None or not rows:
            return
        try:
            scene.selection.clear()
            for r in rows:
                if r < len(self.found):
                    w = self.found[r]
                    scene.selection.add(w['polys'][w['face']]['obj'])
            self.viewport.notify_scene_changed()
        except Exception:
            try:
                self.viewport.update()
            except Exception:
                pass

    # ---- the picture ----
    def choose_folder(self):
        start = self.ed_folder.text() or os.path.join(os.path.expanduser("~"), "Pictures")
        try:
            opts = QFileDialog.Option.DontUseNativeDialog | QFileDialog.Option.ShowDirsOnly
        except Exception:
            opts = QFileDialog.DontUseNativeDialog | QFileDialog.ShowDirsOnly
        d = QFileDialog.getExistingDirectory(self, "The folder your wall pictures are in", start, opts)
        if d:
            self.set_folder(os.path.normpath(d))
            save_settings(folder=os.path.normpath(d))

    def set_folder(self, folder):
        from PySide6.QtGui import QIcon, QPixmap
        self.ed_folder.setText(folder or "")
        self.lst_pics.clear()
        if not folder or not os.path.isdir(folder):
            self._show_picture()
            return
        try:
            names = sorted(fn for fn in os.listdir(folder) if fn.lower().endswith(PICTURE_TYPES))
        except Exception:
            names = []
        hidden = set(load_settings().get('hidden_pics') or [])
        n_all = len(names)
        names = [fn for fn in names if os.path.normcase(os.path.join(folder, fn)) not in hidden]
        n_hid = n_all - len(names)
        self.b_unhide.setText("Show hidden ones (%d)" % n_hid if n_hid else "Show hidden ones")
        self.b_unhide.setEnabled(bool(n_hid))
        for fn in names:
            path = os.path.join(folder, fn)
            it = QListWidgetItem(os.path.splitext(fn)[0])
            it.setData(Qt.UserRole, path)
            it.setToolTip(path)
            pm = QPixmap(path)
            if not pm.isNull():
                it.setIcon(QIcon(pm.scaled(96, 96, Qt.KeepAspectRatio, Qt.SmoothTransformation)))
            self.lst_pics.addItem(it)
            if os.path.normcase(path) == os.path.normcase(self.picture or ""):
                it.setSelected(True)
        if not names:
            self.lst_pics.addItem(QListWidgetItem("(no pictures in this folder)"))
        self._show_picture()

    def _clicked_pic(self):
        it = self.lst_pics.currentItem()
        p = it.data(Qt.UserRole) if it is not None else None
        if not p:
            QMessageBox.information(self, PLUGIN_NAME, "Click a picture first.")
        return p

    def _pics_menu(self, pos):
        from PySide6.QtWidgets import QMenu
        it = self.lst_pics.itemAt(pos)
        p = it.data(Qt.UserRole) if it is not None else None
        if not p:
            return
        self.lst_pics.setCurrentItem(it)
        m = QMenu(self)
        a_hide = m.addAction("Take off the list (the file stays)")
        a_del = m.addAction("Delete the file...")
        got = m.exec(self.lst_pics.viewport().mapToGlobal(pos))
        if got is a_hide:
            self.hide_picture(p)
        elif got is a_del:
            self.delete_picture(p)

    def _forget_picture(self, p):
        if self.picture and os.path.normcase(self.picture) == os.path.normcase(p):
            self.picture = ''
            save_settings(picture='')

    def hide_picture(self, p):
        """Takes a picture off the list here; the file stays in the folder."""
        if not p:
            return
        hidden = list(load_settings().get('hidden_pics') or [])
        if os.path.normcase(p) not in hidden:
            hidden.append(os.path.normcase(p))
        save_settings(hidden_pics=hidden)
        self._forget_picture(p)
        self.set_folder(self.ed_folder.text())
        self.say("%s is off the list (the file is still in the folder)." % os.path.basename(p))

    def unhide_pictures(self):
        folder = os.path.normcase(self.ed_folder.text() or "")
        hidden = [h for h in (load_settings().get('hidden_pics') or []) if os.path.dirname(h) != folder]
        save_settings(hidden_pics=hidden)
        self.set_folder(self.ed_folder.text())

    def delete_picture(self, p):
        """Deletes a picture's file - to the Recycle Bin if it can - and its partner (the colour photo of a
        height picture, or the other way round) if you tick the box."""
        from PySide6.QtCore import QFile
        if not p or not os.path.isfile(p):
            return
        mate = colour_picture_for(p) or height_picture_for(p)
        box = QMessageBox(QMessageBox.Question, PLUGIN_NAME,
                          "Delete this picture?\n\n%s\n\nIt goes to the Recycle Bin, so you can get it back from "
                          "there." % p, QMessageBox.Yes | QMessageBox.No, self)
        box.setDefaultButton(QMessageBox.No)
        cb = None
        if mate and os.path.isfile(mate):
            cb = QCheckBox("Delete its partner too: %s" % os.path.basename(mate))
            cb.setChecked(True)
            box.setCheckBox(cb)
        if box.exec() != QMessageBox.Yes:
            return
        files = [p] + ([mate] if cb is not None and cb.isChecked() else [])
        done, bad = [], []
        for f in files:
            ok = False
            try:
                ok = bool(QFile.moveToTrash(f))
            except Exception:
                ok = False
            if not ok:
                if QMessageBox.question(self, PLUGIN_NAME, "%s couldn't go to the Recycle Bin.\n\nDelete it for "
                                        "good (it can't be got back)?" % os.path.basename(f)) == QMessageBox.Yes:
                    try:
                        os.remove(f)
                        ok = True
                    except Exception as e:
                        bad.append("%s (%s)" % (os.path.basename(f), e))
            if ok:
                done.append(os.path.basename(f))
                self._forget_picture(f)
        self.set_folder(self.ed_folder.text())
        if done:
            self.say("Deleted %s." % ", ".join(done) + (" Couldn't delete %s." % "; ".join(bad) if bad else ""),
                     bool(bad))
        elif bad:
            self.say("Couldn't delete %s." % "; ".join(bad), True)

    def get_online(self):
        folder = self.ed_folder.text() or DEFAULT_PICTURES
        dlg = OnlinePictures(folder, self)
        if dlg.exec() != QDialog.Accepted or not dlg.result:
            return
        disp, diff, dims = dlg.result
        if os.path.normcase(folder) != os.path.normcase(self.ed_folder.text() or ""):
            save_settings(folder=folder)
        self.picture = disp
        save_settings(picture=disp)
        self._touch = time.time()
        self.set_folder(folder)
        self._show_picture()
        if len(dims) >= 2:
            self.sp['tile_w'].setValue(float(dims[0]))
            self.sp['tile_h'].setValue(float(dims[1]))
        self.say("Got %s - it's picked%s." % (os.path.basename(disp),
                 ", and B and C are set to %.0f x %.0f mm" % (dims[0], dims[1]) if len(dims) >= 2 else ""))
        self.views.setCurrentIndex(1)

    def picture_clicked(self, it):
        path = it.data(Qt.UserRole)
        if not path:
            return
        hp = height_picture_for(path)
        if hp:
            self.say("That's a colour photo - using its height picture %s instead (it gives the bricks their "
                     "proper depth)." % os.path.basename(hp))
            path = hp
            for i in range(self.lst_pics.count()):
                x = self.lst_pics.item(i)
                x.setSelected(os.path.normcase(x.data(Qt.UserRole) or "") == os.path.normcase(hp))
        self.picture = path
        save_settings(picture=path)
        self._touch = time.time()
        self._show_picture()
        self.views.setCurrentIndex(1)

    def _show_picture(self):
        from PySide6.QtGui import QPixmap
        if self.picture and os.path.isfile(self.picture):
            self.lbl_pic.setText("Picture: %s" % os.path.basename(self.picture))
            pm = QPixmap(self.picture)
            if pm.isNull():
                self.lbl_big.setPixmap(QPixmap())
                self.lbl_big.setText("%s\n\n(IngeTrazo can't show this kind of picture, but the 3D program can "
                                     "use it.)" % os.path.basename(self.picture))
            else:
                self.lbl_big.setPixmap(pm.scaled(360, 360, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.lbl_pic.setText("No picture chosen.")
            self.lbl_big.setPixmap(QPixmap())
            self.lbl_big.setText("No picture chosen yet.")

    # ---- Blender ----
    def find_blender_clicked(self):
        p = find_blender("")
        if p:
            self.ed_blender.setText(p)
            save_settings(blender=p)
            self.say("Found it: %s" % p)
        else:
            self.say("It wasn't found in the usual places - click Choose... and pick the program.", True)

    def pick_blender(self):
        start = self.ed_blender.text() or os.environ.get("ProgramFiles", "")
        try:
            opt = QFileDialog.Option.DontUseNativeDialog
        except Exception:
            opt = QFileDialog.DontUseNativeDialog
        p, _f = QFileDialog.getOpenFileName(self, "The 3D program", start, "Programs (*.exe);;All files (*)",
                                            options=opt)
        if p:
            p = _main_exe(os.path.normpath(p))
            self.ed_blender.setText(p)
            save_settings(blender=p)

    def pick_work(self):
        try:
            opts = QFileDialog.Option.DontUseNativeDialog | QFileDialog.Option.ShowDirsOnly
        except Exception:
            opts = QFileDialog.DontUseNativeDialog | QFileDialog.ShowDirsOnly
        d = QFileDialog.getExistingDirectory(self, "Save the carved walls in", self.ed_work.text(), opts)
        if d:
            self.ed_work.setText(os.path.normpath(d))
            save_settings(work_dir=os.path.normpath(d))

    def make_it(self):
        walls = [self.found[i] for i in self.ticked()]
        if not walls:
            self.tabs.setCurrentIndex(0)
            QMessageBox.information(self, PLUGIN_NAME, "Tick the walls to carve first (Walls page), or click "
                                                       "them in the picture on the left.")
            return
        if not self.picture or not os.path.isfile(self.picture):
            self.tabs.setCurrentIndex(1)
            QMessageBox.information(self, PLUGIN_NAME, "Choose a picture of a wall first (Picture page).")
            return
        prog = self.ed_blender.text().strip() or find_blender("")
        if not prog or not os.path.isfile(prog):
            self.tabs.setCurrentIndex(2)
            QMessageBox.information(self, PLUGIN_NAME, "The 3D program wasn't found. Click Find it, or "
                                                       "Choose... and pick it (Program page).")
            return
        self._take_latest()
        vals = self.get_values()
        save_settings(**vals)
        vals['patch'] = False                             # the test patch is chosen in the 3D program
        vals['allow_slow'] = self.cb_slow.isChecked()
        vals['colour'] = self.cb_colour.isChecked()
        vals['max_faces'] = self.sp_faces.value()
        vals['smooth'] = self.sp_smooth.value()
        try:
            job, script, obj = make_job(walls, vals, self.picture, self.ed_work.text() or WORK_DIR,
                                        self.cb_keep.isChecked())
        except Exception as e:
            self.say("Couldn't get the walls ready: %s" % e, True)
            return
        msg, warn = open_blender(prog, script, job)
        self.say(msg, warn)
        if not warn:
            self._job_obj = obj
            self._job_started = time.time()
            self._seen = None
            save_settings(last_job=obj)

    def watch_job(self):
        if not self._job_obj:
            return
        done_file = os.path.join(os.path.dirname(self._job_obj), "realistic wall settings.json")
        try:
            if self._job_started and os.path.isfile(done_file) and \
                    os.path.getmtime(done_file) >= self._job_started - 1:
                self._job_started = 0.0
                self._seen = os.path.getmtime(self._job_obj) if os.path.isfile(self._job_obj) else 0.0
                self.say("The walls are carved. To print them, click Send to my printer in the 3D program's "
                         "Realistic Wall panel (N key).")
                return
            if not os.path.isfile(self._job_obj):
                return
            t = os.path.getmtime(self._job_obj)
        except Exception:
            return
        if not self._job_started and getattr(self, '_seen', None) is not None and t > self._seen + 0.5:
            self._seen = t
            self.say("The walls were sent from the 3D program. 'Bring the walls back' puts them in the model "
                     "(they may slow IngeTrazo down).")

    def bring_back_clicked(self):
        path = self._job_obj
        if path and not os.path.isfile(path) and os.path.isdir(os.path.dirname(path)):
            self.say("Nothing sent yet: in the 3D program's Realistic Wall panel (N key), click 'Send to "
                     "IngeTrazo' first, then click this again.", True)
            return
        if not path or not os.path.isfile(path):
            try:
                opt = QFileDialog.Option.DontUseNativeDialog
            except Exception:
                opt = QFileDialog.DontUseNativeDialog
            path, _f = QFileDialog.getOpenFileName(self, "Carved walls to bring back", self.ed_work.text(),
                                                   "Carved walls (*.obj)", options=opt)
            if not path:
                if self._job_started:
                    self.say("The 3D program hasn't finished carving yet - wait for it, then try again.", True)
                return
        try:
            nf = 0
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if line.startswith("f "):
                        nf += 1
        except Exception:
            nf = 0
        big = nf > 400000
        box = QMessageBox(QMessageBox.Warning, PLUGIN_NAME,
                          ("Bring the carved walls into the model?\n\n"
                           "They have about %d thousand faces. Carved walls are very detailed and can slow IngeTrazo "
                           "right down%s.\n\nOnly do this if you really need them in the model - to print them, "
                           "click 'Send to my printer' in the 3D program instead.")
                          % (max(1, nf // 1000), " - this many may make it seize up" if big else ""),
                          QMessageBox.Yes | QMessageBox.No, self)
        box.button(QMessageBox.Yes).setText("Bring them back anyway")
        box.button(QMessageBox.No).setText("Don't")
        box.setDefaultButton(QMessageBox.No)
        if box.exec() != QMessageBox.Yes:
            self.say("Not brought back. Print them from the 3D program with 'Send to my printer'.")
            return
        self.say("Bringing the walls back... (a big wall can take a little while)")
        try:
            from PySide6.QtWidgets import QApplication
            QApplication.processEvents()
        except Exception:
            pass
        msg, warn = bring_back(self.viewport, path, self.cb_back.currentData() or 'leave')
        if not warn and self._take_settings(path):
            msg += " The settings from the 3D program are kept here for next time."
        self.say(msg, warn)
        if not warn:
            self.find() if self.found else None

    def _touched(self, *_):
        if not self._busy:
            self._touch = time.time()

    def _take_latest(self):
        """Before carving: takes in the settings last used in the 3D program (changed in its panel), but
        not the picture or its size if they've been changed here since."""
        if not self._job_obj:
            return
        f = os.path.join(os.path.dirname(self._job_obj), "realistic wall settings.json")
        try:
            t = os.path.getmtime(f)
        except Exception:
            return
        keep_here = t < getattr(self, '_touch', 0.0)
        pic, tw, th = self.picture, self.sp['tile_w'].value(), self.sp['tile_h'].value()
        self._take_settings(self._job_obj)
        if keep_here:
            self.picture = pic
            self._busy = True
            self.sp['tile_w'].setValue(tw)
            self.sp['tile_h'].setValue(th)
            self._busy = False
            save_settings(picture=pic, tile_w=tw, tile_h=th)
            self._show_picture()

    def reset_defaults(self):
        """Every carving setting back to how it starts; the picture is kept. The settings the 3D program
        left from last time are set back too, so they aren't taken in again on the next carve."""
        if QMessageBox.question(self, PLUGIN_NAME, "Put all the carving settings back to how they start?\n"
                                "(The picture you've picked is kept.)") != QMessageBox.Yes:
            return
        extra = {'colour': True, 'allow_slow': False, 'max_faces': 150, 'smooth': 2, 'patch': False, 'arches': True, 'ends': True}
        self.set_values(dict(DEFAULTS, inside_walls=False, inside_faces=False))
        for key, box in (('colour', getattr(self, 'cb_colour', None)), ('allow_slow', getattr(self, 'cb_slow', None)),
                         ('patch', getattr(self, 'cb_patch', None)), ('arches', getattr(self, 'cb_arches', None)),
                         ('ends', getattr(self, 'cb_ends', None))):
            if box is not None:
                box.setChecked(extra[key])
        if hasattr(self, 'sp_smooth'):
            self.sp_smooth.setValue(2)
        if hasattr(self, 'sp_faces'):
            self.sp_faces.setValue(150)
        save_settings(inside_walls=False, inside_faces=False, **dict(DEFAULTS, **extra))
        if self._job_obj:
            f = os.path.join(os.path.dirname(self._job_obj), "realistic wall settings.json")
            try:
                with open(f, "r", encoding="utf-8") as fh:
                    d = json.load(fh)
            except Exception:
                d = None
            if isinstance(d, dict):
                d.update(DEFAULTS)
                d.update(extra)
                try:
                    with open(f, "w", encoding="utf-8") as fh:
                        json.dump(d, fh, indent=1)
                except Exception:
                    pass
        self._touch = time.time()
        self.say("Settings back to defaults (the picture is kept).")

    def _take_settings(self, obj_path):
        """Takes in the settings the 3D program left beside the carved walls (changed there with its
        Realistic Wall panel). True if there were some."""
        try:
            with open(os.path.join(os.path.dirname(obj_path), "realistic wall settings.json"), "r",
                      encoding="utf-8") as f:
                d = json.load(f)
        except Exception:
            return False
        if not isinstance(d, dict):
            return False
        vals = {k: d[k] for k in DEFAULTS if k in d}
        self.set_values(vals)
        keep = dict(vals)
        pic = d.get('picture')
        if pic and os.path.isfile(pic):
            self.picture = pic
            keep['picture'] = pic
            self._show_picture()
        for key, box in (('colour', getattr(self, 'cb_colour', None)), ('allow_slow', getattr(self, 'cb_slow', None))):
            if key in d and box is not None:
                box.setChecked(bool(d[key]))
                keep[key] = bool(d[key])
        for key in ('arches', 'ends'):
            if key in d:
                keep[key] = bool(d[key])
                box = getattr(self, 'cb_' + key, None)
                if box is not None:
                    box.blockSignals(True)
                    box.setChecked(bool(d[key]))
                    box.blockSignals(False)
        if 'smooth' in d and hasattr(self, 'sp_smooth'):
            self.sp_smooth.setValue(int(d['smooth']))
            keep['smooth'] = int(d['smooth'])
        if 'max_faces' in d and hasattr(self, 'sp_faces'):
            self.sp_faces.setValue(int(d['max_faces']))
            keep['max_faces'] = int(d['max_faces'])
        save_settings(**keep)
        return True

    def say(self, text, bad=False):
        self.lbl_status.setText(text)
        self.lbl_status.setStyleSheet("color: #b00;" if bad else "color: #050;")

    def _open_in_windows(self, folder):
        try:
            if folder:
                os.makedirs(folder, exist_ok=True)
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
        except Exception as e:
            QMessageBox.information(self, PLUGIN_NAME, "Folder:\n%s\n\n(%s)" % (folder, e))

    # ---- values ----
    def get_values(self):
        v = {k: (float(s.value()) if isinstance(s, QDoubleSpinBox) else int(s.value())) for k, s in self.sp.items()}
        v['light_out'] = self.cb_light.isChecked()
        return v

    def set_values(self, d):
        self._busy = True
        for k, s in self.sp.items():
            if k in d and d[k] is not None:
                s.setValue(d[k])
        if 'light_out' in d:
            self.cb_light.setChecked(bool(d['light_out']))
        if 'inside_walls' in d:
            self.cb_inside_walls.setChecked(bool(d['inside_walls']))
        if 'inside_faces' in d:
            self.cb_inside_faces.setChecked(bool(d['inside_faces']))
        self._busy = False
        self.changed()

    def changed(self, *_):
        if self._busy:
            return
        n = len(self.ticked()) if hasattr(self, 'lst_walls') else 0
        try:
            self._detail_note()
        except Exception:
            pass
        try:
            v = self.get_values()
            self.btn_make.setToolTip("Carves %d ticked wall%s %.0f mm deep, with the picture covering %.0f x %.0f mm."
                                     % (n, "" if n == 1 else "s", v['depth'], v['tile_w'], v['tile_h']))
        except Exception:
            pass

    def _detail_note(self):
        """Says what detail the ticked walls really get (a big wall can be held back by J)."""
        if not hasattr(self, 'lbl_detail'):
            return
        v = self.get_values()
        walls = [self.found[i] for i in self.ticked()]
        if not walls:
            self.lbl_detail.setText("Tick some walls to see the detail they'll get.")
            return
        cap = v['max_pts'] * 1000.0
        worst, worst_w = None, None
        for w in walls:
            nu = w['length'] / v['tile_w'] * v['detail'] + 1
            nv = w['height'] / v['tile_h'] * v['detail'] + 1
            got = v['detail'] * min(1.0, math.sqrt(cap / max(nu * nv, 1.0)))
            if worst is None or got < worst:
                worst, worst_w = got, w
        spacing = v['tile_w'] / max(worst, 1.0)
        printed = (" On the print that's %.2f mm at OO (1:76.2), %.2f mm at HO (1:87), %.2f mm at N (1:148) "
                   "- a resin printer shows about 0.05 mm, a filament printer about 0.4 mm."
                   % (spacing / 76.2, spacing / 87.0, spacing / 148.0))
        if worst < v['detail'] - 0.5:
            need = int(math.ceil((worst_w['length'] / v['tile_w'] * v['detail'] + 1) *
                                 (worst_w['height'] / v['tile_h'] * v['detail'] + 1) / 1000.0))
            self.lbl_detail.setText("<span style='color:#b00'>Detail is held back to about %d on '%s' (a point "
                                    "every %.0f mm) by J. For the full %d, set J to %d.</span>"
                                    % (worst, worst_w['name'], spacing, v['detail'], need) + printed)
        else:
            self.lbl_detail.setText("Every ticked wall gets the full detail: a point every %.0f mm of real wall."
                                    % spacing + printed)

    # ---- presets ----
    def all_presets(self):
        d = dict(BUILTIN_PRESETS)
        d.update(self.user_presets)
        return d

    def preset_order(self):
        names = list(BUILTIN_PRESETS) + sorted(n for n in self.user_presets if n not in BUILTIN_PRESETS)
        order = [n for n in load_settings().get('preset_order', []) if n in names]
        return order + [n for n in names if n not in order]

    def move_preset(self, step):
        name = self.cb_preset.currentData()
        if not name:
            return
        order = self.preset_order()
        i = order.index(name)
        j = i + step
        if 0 <= j < len(order):
            order[i], order[j] = order[j], order[i]
            save_settings(preset_order=order)
            self.refresh_presets(select=name)

    def refresh_presets(self, select=None):
        self.cb_preset.blockSignals(True)
        self.cb_preset.clear()
        self.cb_preset.addItem(self.CUSTOM, None)
        for name in self.preset_order():
            self.cb_preset.addItem(name + ("  (built-in)" if name in BUILTIN_PRESETS else ""), name)
        if select:
            for i in range(self.cb_preset.count()):
                if self.cb_preset.itemData(i) == select:
                    self.cb_preset.setCurrentIndex(i)
                    break
        self.cb_preset.blockSignals(False)

    def apply_preset(self, _idx=None):
        name = self.cb_preset.currentData()
        save_settings(last_preset=name or None)
        p = self.all_presets().get(name) if name else None
        if p:
            self.set_values({k: v for k, v in p.items() if k in DEFAULTS})

    def save_preset(self):
        name = self.cb_preset.currentData()
        if name and name in self.user_presets and name not in BUILTIN_PRESETS:
            if self.save_preset_as(quiet_name=name):
                self.btn_save.setText("Saved")
                QTimer.singleShot(1500, lambda: self.btn_save.setText("Save"))
        else:
            self.save_preset_as(prefill=(name + " (my copy)") if name else "")

    def save_preset_as(self, prefill="", quiet_name=None):
        if quiet_name:
            name, ok = quiet_name, True
        else:
            name, ok = QInputDialog.getText(self, "Save preset", "Preset name:", QLineEdit.Normal, prefill)
        name = (name or "").strip()
        if not ok or not name:
            return False
        if name in BUILTIN_PRESETS:
            QMessageBox.warning(self, "Name in use", "That name belongs to a built-in preset. Choose another name.")
            return False
        if name in self.user_presets and not quiet_name:
            if QMessageBox.question(self, "Overwrite preset",
                                    "Preset '%s' already exists. Overwrite it?" % name) != QMessageBox.Yes:
                return False
        try:
            save_preset_file(name, self.get_values())
        except Exception as e:
            QMessageBox.warning(self, "Save failed", "Could not save the preset:\n%s" % e)
            return False
        self.user_presets = load_presets()
        self.refresh_presets(select=name)
        save_settings(last_preset=name)
        return True

    def delete_preset(self):
        name = self.cb_preset.currentData()
        if not name or name in BUILTIN_PRESETS or name not in self.user_presets:
            QMessageBox.information(self, PLUGIN_NAME, "Pick one of your own presets to delete "
                                                       "(built-in presets can't be deleted).")
            return
        if QMessageBox.question(self, "Delete preset", "Delete preset '%s'?" % name) != QMessageBox.Yes:
            return
        try:
            delete_preset_file(name)
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not delete it:\n%s" % e)
        self.user_presets = load_presets()
        self.refresh_presets()


class RealisticWallTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Shift+W"
    description = ("A real stone or brick face on your walls from a picture of a wall: pick the walls and the "
                   "picture, and your 3D program carves them.")

    _dialog = None

    def on_activate(self, viewport):
        dlg = RealisticWallTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.viewport = viewport
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        dialog = RealWallDialog(viewport, tool=self, parent=viewport)
        RealisticWallTool._dialog = dialog

        def closed(*_):
            RealisticWallTool._dialog = None
        dialog.finished.connect(closed)
        eddy_window(dialog, PLUGIN_NAME, EDDY_TIPS, place=True)
        dialog.show()
        dialog.find()

    def on_deactivate(self, viewport):
        pass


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
