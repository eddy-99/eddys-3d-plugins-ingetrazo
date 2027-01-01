# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Laser Cut for IngeTrazo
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
3D Laser Cut - lays a model out flat for a laser cutter or CNC router, for IngeTrazo
Select a building (or some walls) and every piece is laid out flat at your scale, packed onto
sheets the size of your laser's bed, ready to cut:

  * Cut lines (red) round each piece and its window openings; the bricks, stones, planks and tiles
    on its face scored (blue) or engraved (black).
  * Finger joints at the corners, sized for the thickness of the material, so the walls lock
    together (or the end walls made shorter to fit between the sides, or no joints).
  * The laser's burn width (kerf) allowed for, so pieces come out the right size and the joints fit;
    a slot fit test works out the burn width from your own material, and a small test piece checks
    the fit first.
  * Window and door frames (with their glazing bars and sills) as pieces of their own, to glue on
    the front; doors and window backs set back in the wall to glue behind; clear glazing.
  * Each sheet saved as an SVG and a DXF (they open in nearly any laser program), with a building
    guide (PDF) - how to cut and build it, the parts list and every sheet with its pieces numbered.

For a CNC router: each inside corner gets a round notch the cutter's size (a dog-bone) so square
parts fit, the cutter's width is left to the CNC program, and parts too fine for the bit are listed.

Pieces are worked out like 3D Card Kit and Scale Studio's Pieces page: one per group (or groups a
few levels in), and groups joined in Show / Hide's Groups tab come out as one piece.
Ctrl+Alt+Shift+X opens it.
"""

import os
import json
import math

PLUGIN_NAME = "3D Laser Cut"
VERSION = "4.21"   # 4.21: opens each sheet in your laser program, every set of files has a folder of its own, the Glowforge Aura's bed; 4.20: open timber frames (a platform on trestles) with the gaps between the braces cut right out, thin timbers kept strong enough to cut; no stray lines beside a cut edge; 4.19: no line where a gable joins its wall, and none from the plain wall hidden behind the bricks; 4.18: a wall sent on its own is seen from its brick side; 4.17: the wood comes first, on page 1, and only there; a saved wood lets go when you type another thickness; 4.16: doors and windows each have their own choice - cut out, or drawn on the wall; 4.14: the piece labels on the preview are off till you tick them, and brick rows stop at the brick's end; 4.13: each wall's number goes on its tabs and by its slots inside the base, where it doesn't show; 4.12: a Falcon file for the Creality Falcon A1 Pro 20W, its power and speed filled in; 4.11: numbered pages; corners that lock together brick by brick; the Material page in plain questions; woods by name and you type the thickness; a roof jig for any angle, over 45 too; 4.10: three more bed sizes - xTool F2 (baseplate and slide extension) and Bambu Lab H2D 10W laser; 4.9: the 3D printed depth stop is firm to set: no pin and no plates - a scrap of your own wood stands in the gap while you set it, so it goes forward exactly that much whatever the wood; the wing nut does up tight, and two springy fingers take up any play at the sides; 4.8: the 3D printed depth stop's block has a rail each side of the pusher's arm, so it slides straight and can't swing about its bolt (only the block changes); 4.7: CNC router is marked experimental until somebody has cut with it; 4.6: the sanding jig can be put in the model in 3D, together on your sander, to look round before you cut it; 4.5: the jig bed's width is called that, with a button for the widest your sheet allows, and the jig has its own sheet size; 4.4: one button saves the whole jig and says what you get, with the extras under it; 4.3: the 3D printed depth stop is held by 4 mm bolts (pan or hex head) and a wing nut; 4.2: the sanding jig's wooden parts have their number, name and where they go etched on them; 4.1: the 3D printed depth stop has its own preview (Parts to print), and everything that saves as one file has its name filled in; 4.0: the sanding jig makes room for gables and bigger scales; with a big enough sheet the depth stop is clamped to the bed, so it slides along with the wall; 3.9: a tilting table with no slot gets the bed and depth stop as well, clamped down; 3.8: the 3D printed depth stop takes swap-in plates, one for each thickness of wood, with its size on it - type any size and print it; 3.7: a depth stop for the sanding jig - butt the wall up to the disc, take the pin out and it backs off 1 mm, then goes forward exactly the thickness of the wood and no further - cut from the wood, or 3D printed with 3 mm bolts; 3.6: see the sanding jig laid out on its sheets before you save it; 3.5: a Sanding jig button on the Start page, the angle gauge has its corners cut back so dust or a corner that isn't quite sharp can't throw it off, and it can be saved on its own to set the table first; 3.4: the jig for a tilting table is a bed with a fence down each side: clamp its tail to the table to fix it, or slide it along the slot to work a tall corner across the disc; 3.3: for a sander whose table tilts down to 45 degrees the jig is a fence in the table's slot (the wall lies on the table, brick face up) - the ramp is for tables that don't tilt; 3.2: a live picture of the sanding jig on your sander, from the side and from above, with its sizes on; 3.1: the sanding jig has a tab of its own; 3.0: the sanding jig runs in the slot in your sander's table (the one for its mitre guide), so it stays square and can't reach the disc; 2.9: mitred corners (full size walls you sand to 45 degrees, so the bricks meet at the corner) and a sanding jig for them, made to the size of your own disc sander; 2.8: a test sheet of its own to play with (slots, joints and bricks at four powers) in place of test pieces on the building's first sheet; 2.7: the corner stones tick is greyed out unless the corners are finger joints (it does nothing otherwise), and an inside wall made taller to reach the base has no line across it; 2.6: picking the material that's already picked sets it up again, and the built-in one brings its newer margins with it (fewer sheets); 2.5: doors are cut (their lines scored on the wood that comes out of the doorway), a base plate in the model is cut flat with slots for the walls (it was taken for a box), pieces nest together to use fewer sheets, inside walls are shortened to fit between thick walls, and a wall with door steps going lower than it gets a straight bottom edge (it sloped down to the steps), so it stands flat and its base tabs work; 2.4: a base the walls drop into (tabs and slots), corner tabs drawn as stone blocks, chimneys cut in layers with a tongue through the roof, and 3D Scale Studio can send its planned pieces here; 2.3: room for the corner fingers to slide together (there was none - they were too tight), brick joints as one line each (long rows, short uprights) instead of a line round every brick, My materials (a wood's test results and laser power and speed, saved), and a brick test to paint; 2.2: the burn width is worked out from the 20 mm square (the slot alone gave too little, so finger joints would have been loose), and the slot that grips sets the width of the test pieces' slots; 2.1: Slot fit test on the Material & joints page - saves a small comb of slots, a key and a 20 mm square to cut from your own material; Creality Falcon A1 Pro bed (358 x 268 mm); 2.0: pieces can be joined to cut as one - each gable is joined to the wall it stands on (Parts page, ticked to start with), and Ctrl+click pieces then Join picked joins any that lie flat together; Split parts them again; 1.9: a gable (or any piece that is almost its own clean shape) is cut with straight edges - brick ends poking past the slope made a ragged edge with round bites; 1.8: a wall with steps, sills or a porch on it is no longer taken for a 3D part (the front and back walls were "3D - not cut") - if most of it is the wall face it is a wall; flaunching and door leaves are extras; 1.7: an extra is found by whole words in its name ("Goods depot" was taken for a pot, so a whole building was left off), and if every piece looks like an extra the flat ones are ticked after all; 1.6: only the main walls and roof slopes start ticked - chimneys, pots, flashing, pipes and small bits are left off, marked "extra - left off", with a warning if you tick one; Tick all ticks the main pieces only; 1.5: 1.5: CNC router as well as laser (Sheets page, Machine): round notches (dog-bones) in the inside corners so square parts fit, the cutter's width left to the CNC program, a warning for parts too fine for the bit, and the guide's steps for a router; 1.4: a chimney stack (or any box) comes out as its four sides, with its bricks scored on, to glue up into a box - it was left out as 3D (the core and its bricks are taken as one stack); 1.3: the pieces on the sheets are numbered as in the Parts list - a piece's frames, doors and glazing 3a, 3b..., the test pieces T1 and T2 (they were counted on past the list's numbers); 1.2: the ridge comes out as a plain strip to bend over the top of the roof (fold and tile joints scored), not a tangle of tile ends and finials laid flat; parts that can't lie flat (pots, a chimney's bricks, a vane) start unticked, marked "3D - not cut"; 1.1: clicking a piece (in the Parts list or the preview) zooms the preview in on it - small pieces on a big bed can be seen (double-click to see the whole sheet again); 1.0: first version - lays a model out flat for a laser cutter: finger joints at the corners, bricks and planks scored on, window frames, doors and glazing as their own pieces, burn width allowed for, a test piece, SVG and DXF for each sheet and a building guide

SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_laser_cut.json")
PRESET_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Laser Cut")
KIT_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Laser Cut")

ONE_PIECE = "one piece"
PRINT_PIECE_KEY = "ed3d_print_piece"          # set by 3D Show / Hide: groups joined into one piece
DEFAULT_FACE = (0.86, 0.86, 0.84)             # a face with no colour of its own

SCALES = [("OO  1:76.2", 76.2), ("HO  1:87", 87.1), ("TT  1:120", 120.0), ("N (UK)  1:148", 148.0),
          ("N  1:160", 160.0), ("Z  1:220", 220.0), ("S  1:64", 64.0), ("O (UK)  1:43.5", 43.5),
          ("O (Europe)  1:45", 45.0), ("G  1:22.5", 22.5), ("1:24", 24.0), ("1:32", 32.0),
          ("1:100", 100.0), ("Already at cutting size (1:1)", 1.0)]
SIDE_MODES = [("Outside", 'front'), ("Other side", 'back')]
DEPTHS = [("Each group with faces is a piece", 0), ("Groups 1 level in", 1),
          ("Groups 2 levels in", 2), ("Groups 3 levels in", 3)]

DEFAULTS = dict(machine='laser', bit=3.175, dogbone=True, scale=80.0, bed="400 x 400 mm (most diode lasers)", sheet_w=400.0, sheet_h=400.0, margin=5.0,
                gap=3.0, main_mat="MDF", thick=3.0, detail_mat="Greyboard", detail_thick=1.0, detail_same=False,
                clear_mat="Clear plastic (PET)", clear_thick=0.5, joints='finger', finger=6.0, kerf=0.1, slot=0.0,
                tidy=0.6, detail='score', min_line=0.3, frames=True, doors=True, door_as='cut', window_as='cut', glazing=True, overlap_mm=1.0,
                slack=0.2, mortar=True, burn=0.23, base=True, base_edge=6.0, quoins=False, brick_rows=1, stacks=True,
                score_power=0.0, score_speed=0.0, cut_power=0.0, cut_speed=0.0, passes=1,
                numbers=False, number_at='tabs', test=False, svg=True, dxf=True, falcon=False, guide=True, depth=0, kit_name="")

BUILTIN_PRESETS = {
    "OO in 2 mm MDF, 400 x 400 diode laser": dict(scale=76.2, bed="400 x 400 mm (most diode lasers)", sheet_w=400.0,
                                                  sheet_h=400.0, main_mat="MDF", thick=2.0, kerf=0.1, finger=5.0),
    "OO in 1.5 mm card, small CO2 laser": dict(scale=76.2, bed="300 x 200 mm (small CO2 laser)", sheet_w=300.0,
                                                sheet_h=200.0, main_mat="Greyboard", thick=1.5,
                                                kerf=0.15, finger=4.0),
    "1:80 in 2 mm MDF": dict(scale=80.0, main_mat="MDF", thick=2.0, kerf=0.1, finger=5.0),
    "O in 3 mm MDF": dict(scale=43.5, main_mat="MDF", thick=3.0, kerf=0.12, finger=8.0),
    "N in 1 mm card": dict(scale=148.0, main_mat="Greyboard", thick=1.0, kerf=0.1, finger=3.0,
                           detail_mat="Card", detail_thick=0.5),
}


# ---------------------------------------------------------------------------
# Small sums (no Qt in them, so they can be checked on their own) - shared with 3D Card Kit
# ---------------------------------------------------------------------------
def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)


def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_len(a): return math.sqrt(v_dot(a, a))


def v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def v_unit(a):
    L = v_len(a)
    return v_mul(a, 1.0 / L) if L > 1e-15 else None


def newell(loop):
    nx = ny = nz = 0.0
    for i in range(len(loop)):
        a, b = loop[i], loop[(i + 1) % len(loop)]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return (nx, ny, nz)


def area2(poly):
    """Signed area of a flat loop (x, y): plus when it goes round anticlockwise (y up)."""
    s = 0.0
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return s / 2.0


def pip(p, poly):
    """Is point p inside the loop?"""
    x, y = p
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y):
            xc = xi + (y - yi) * (xj - xi) / ((yj - yi) or 1e-30)
            if x < xc:
                inside = not inside
        j = i
    return inside


def inside_outline(p, loops):
    """Inside the piece: inside an odd number of its loops (outlines and holes)."""
    return sum(1 for lp in loops if pip(p, lp)) % 2 == 1


def bounds2(loops):
    xs = [p[0] for lp in loops for p in lp]
    ys = [p[1] for lp in loops for p in lp]
    if not xs:
        return (0.0, 0.0, 0.0, 0.0)
    return (min(xs), min(ys), max(xs), max(ys))


def clean_loop(loop, eps=1e-6):
    out = []
    for p in loop:
        if not out or abs(p[0] - out[-1][0]) > eps or abs(p[1] - out[-1][1]) > eps:
            out.append((float(p[0]), float(p[1])))
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) <= eps and abs(out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def classify_loops(loops):
    """[(loop, is_hole)]: a loop inside an odd number of the others is a hole."""
    out = []
    for i, lp in enumerate(loops):
        # a point just inside this loop, to test against the others
        p = lp[0]
        depth = sum(1 for j, other in enumerate(loops) if j != i and pip(p, other))
        out.append((lp, depth % 2 == 1))
    return out


def merged_edges(loop, angle_deg=4.0, eps=1e-6):
    """The loop's straight runs: [(a, b)], consecutive segments in (nearly) the same direction joined.
    The loop must already go anticlockwise (y up)."""
    pts = clean_loop(loop, eps)
    n = len(pts)
    if n < 3:
        return []
    cos_lim = math.cos(math.radians(angle_deg))

    def d(i):
        a, b = pts[i % n], pts[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        return ((b[0] - a[0]) / L, (b[1] - a[1]) / L) if L > eps else None

    def corner(i):                      # does the direction change at point i?
        a, b = d(i - 1), d(i)
        if a is None or b is None:
            return False
        return a[0] * b[0] + a[1] * b[1] < cos_lim
    starts = [i for i in range(n) if corner(i)]
    if not starts:
        return []
    edges = []
    for k, s in enumerate(starts):
        e = starts[(k + 1) % len(starts)]
        a, b = pts[s], pts[e]
        if math.hypot(b[0] - a[0], b[1] - a[1]) > eps:
            edges.append((a, b))
    return edges


def _items(x):
    if x is None:
        return []
    if isinstance(x, dict):
        return list(x.values())
    try:
        return list(x)
    except Exception:
        return []


def _is_face(e):
    return hasattr(e, 'loop') or 'face' in type(e).__name__.lower()


def _pos(v):
    for get in (lambda: (v.x(), v.y(), v.z()),
                lambda: (v.x, v.y, v.z),
                lambda: (v[0], v[1], v[2]),
                lambda: (v.pos.x(), v.pos.y(), v.pos.z()),
                lambda: (v.position.x(), v.position.y(), v.position.z())):
        try:
            x, y, z = get()
            return (float(x), float(y), float(z))
        except Exception:
            pass
    return None


def _print_tag(g):
    ext = getattr(g, 'ext', None)
    if isinstance(ext, dict):
        t = ext.get(PRINT_PIECE_KEY)
        if isinstance(t, str) and t.strip():
            return t.strip()
    return ""


def _one_piece(g):
    nm = " ".join(str(getattr(g, 'name', '') or '').lower().replace("-", " ").replace("_", " ").split())
    return ONE_PIECE in nm


def _kids(g):
    return [c for c in _items(getattr(g, 'children', None)) + _items(getattr(g, 'groups', None))
            if not _is_face(c)]


def _placements(top):
    """(group, world matrix or None) for a group and every group inside it."""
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


def _hidden(g):
    for a in ('hidden', 'is_hidden', '_hidden'):
        v = getattr(g, a, None)
        if isinstance(v, bool) and v:
            return True
    return False


FRAME_GROUPS = ("subframe", "glazing frame", "roof truss", "roof trusses")


OUTSIDE_WORDS = ("fascia", "barge", "soffit", "finial")


def _low(g):
    return " ".join(str(getattr(g, 'name', '') or '').lower().split())


def _frame_group(g):
    return _low(g).startswith(FRAME_GROUPS)


def _outside_board(g):
    nm = _low(g)
    return any(w in nm for w in OUTSIDE_WORDS)


def _piece_groups(e, depth, skip_frame=False):
    """[(group, [(group, matrix)])]: the groups under e that each make one piece. With skip_frame,
    Subframe's frame is left out but its outside boards are kept."""
    place = {}
    for g, m in _placements(e):
        place.setdefault(id(g), m)
    out = []

    def faces_of(g):
        return _items(getattr(getattr(g, 'mesh', None), 'faces', None))

    def subtree(g, acc, lvl=0):
        if not _hidden(g):
            acc.append((g, place.get(id(g), getattr(g, 'xform', None))))
            if lvl < 12:
                for c in _kids(g):
                    subtree(c, acc, lvl + 1)
        return acc

    def walk(g, lvl, in_frame=False):
        if _hidden(g):
            return
        if skip_frame:
            if _outside_board(g):
                in_frame = False            # a board: kept, whatever it sits in
            elif in_frame or _frame_group(g):
                if lvl < 12:                # part of the frame: only look inside it for boards
                    for c in _kids(g):
                        walk(c, lvl + 1, True)
                return
        if (depth and lvl >= depth) or _one_piece(g) or _print_tag(g):
            out.append((g, subtree(g, [])))
            return
        if faces_of(g):
            out.append((g, [(g, place.get(id(g), getattr(g, 'xform', None)))]))
        if lvl < 12:
            for c in _kids(g):
                walk(c, lvl + 1)
    walk(e, 0)
    return out


def _mapper(m):
    if m is None:
        return lambda p: p
    try:
        from PySide6.QtGui import QVector3D

        def f(p):
            q = m.map(QVector3D(p[0], p[1], p[2]))
            return (q.x(), q.y(), q.z())
        return f
    except Exception:
        return lambda p: p


def _face_loops(f, mp):
    outer = [_pos(v) for v in _items(getattr(f, 'vertices', None))]
    if len(outer) < 3 or any(q is None for q in outer):
        return None
    holes = []
    for h in _items(getattr(f, 'holes', None)):
        hl = [_pos(v) for v in _items(h)]
        if len(hl) >= 3 and all(q is not None for q in hl):
            holes.append([mp(q) for q in hl])
    return [mp(q) for q in outer], holes


def _attrs_of(f, group):
    a = {}
    gm = getattr(group, 'material', None)
    if isinstance(gm, dict):
        a.update(gm)
    fa = getattr(f, 'attrs', None)
    if isinstance(fa, dict):
        a.update(fa)
    return a


def leaf_keys(entities):
    """Each group's part name as 3D Scale Studio's planner knows it: {id(group): key}."""
    out, seen = {}, {}
    for e in entities:
        if _is_face(e):
            continue

        def walk(g, path, lvl):
            here = path + [str(getattr(g, 'name', '') or "Group")]
            tag = _print_tag(g)
            if tag:
                out[id(g)] = "Print piece: " + tag
                return
            whole = _one_piece(g)
            if whole or _items(getattr(getattr(g, 'mesh', None), 'faces', None)):
                key = "/".join(here)
                seen[key] = seen.get(key, 0) + 1
                out[id(g)] = key if seen[key] == 1 else "%s#%d" % (key, seen[key])
            if not whole and lvl < 12:
                for c in _kids(g):
                    walk(c, here, lvl + 1)
        walk(e, [], 0)
    return out


def plan_pieces_of(raw, plan):
    """The pieces the plan sends to be made, and the ones it joins: (pieces, [[names]])."""
    skip, keys = set(plan.get('skip') or []), plan.get('keys') or {}
    raw = [r for r in raw if r.get('key') not in skip]
    by = {}
    for r in raw:
        p = keys.get(r.get('key'))
        if p:
            by.setdefault(p, []).append(r['name'])
    return raw, [g for g in by.values() if len(g) > 1]


def read_pieces(entities, depth=0, skip_frame=True):
    """The selection as pieces: [{'name', 'faces': [face record]}], a face record being
    {'outer', 'holes', 'attrs', 'face', 'mesh'} in world metres."""
    pieces, names, tags = [], {}, {}
    loose = []
    keys = leaf_keys(entities)

    def recs(members):
        out = []
        for h, m in members:
            mesh = getattr(h, 'mesh', None)
            mp = _mapper(m)
            for f in _items(getattr(mesh, 'faces', None)):
                lp = _face_loops(f, mp)
                if lp:
                    out.append({'outer': lp[0], 'holes': lp[1], 'attrs': _attrs_of(f, h),
                                'face': f, 'mesh': mesh})
        return out
    for e in entities:
        if _is_face(e):
            loose.append(e)
            continue
        for g, members in _piece_groups(e, depth, skip_frame):
            fr = recs(members)
            if not fr:
                continue
            tag = _print_tag(g)
            if tag:
                if tag in tags:
                    tags[tag]['faces'] += fr
                else:
                    tags[tag] = {'name': tag, 'faces': fr, 'key': "Print piece: " + tag}
                    pieces.append(tags[tag])
                continue
            nm = str(getattr(g, 'name', '') or "Part")
            names[nm] = names.get(nm, 0) + 1
            pieces.append({'name': nm if names[nm] == 1 else "%s (%d)" % (nm, names[nm]), 'faces': fr,
                           'key': keys.get(id(g))})
    if loose:
        fr = []
        for f in loose:
            lp = _face_loops(f, lambda p: p)
            if lp:
                fr.append({'outer': lp[0], 'holes': lp[1], 'attrs': dict(getattr(f, 'attrs', None) or {}),
                           'face': f, 'mesh': None})
        if fr:
            pieces.append({'name': "Selected faces", 'faces': fr, 'key': "Selected faces"})
    return pieces


COVER_WORDS = ("slate", "tile", "pantile", "shingle", "sheet", "corrugated", "plank", "cladding",
               "weatherboard", "board")


def join_coverings(pieces, gap=0.03):
    """Slates or tiles laid on a roof slope (and cladding on a wall) come from their own plugin as
    a piece of their own. On card they belong on the piece under them: each covering is joined
    onto the piece it lies flat on (same way round, touching or within gap metres, and over it)."""
    info = []
    for pc in pieces:
        n = main_direction(pc['faces'])
        u, v = view_axes(n)
        pts = [p for fr in pc['faces'] for p in fr['outer']]
        ds = [v_dot(p, n) for p in pts]
        xs = [v_dot(p, u) for p in pts]
        ys = [v_dot(p, v) for p in pts]
        info.append({'n': n, 'u': u, 'v': v, 'd': (min(ds), max(ds)),
                     'box': (min(xs), min(ys), max(xs), max(ys))})
    target = {}
    for i, pc in enumerate(pieces):
        nm = pc['name'].lower()
        if not any(w in nm for w in COVER_WORDS) or any(w in nm for w in OUTSIDE_WORDS):
            continue
        a = info[i]
        if abs(a['n'][2]) > 0.97:
            continue                           # 2.5: a floor's boards lie flat: a piece of their own
        best = None
        for j, other in enumerate(pieces):
            if j == i:
                continue
            b = info[j]
            if abs(v_dot(a['n'], b['n'])) < 0.98:
                continue
            # depths along the shared direction: they must touch or nearly
            n = b['n']
            da = [v_dot(p, n) for fr in pc['faces'] for p in fr['outer']]
            if min(da) > b['d'][1] + gap or max(da) < b['d'][0] - gap:
                continue
            # the covering must lie over the other piece
            xs = [v_dot(p, b['u']) for fr in pc['faces'] for p in fr['outer']]
            ys = [v_dot(p, b['v']) for fr in pc['faces'] for p in fr['outer']]
            cx0, cy0, cx1, cy1 = min(xs), min(ys), max(xs), max(ys)
            bx0, by0, bx1, by1 = b['box']
            ox = max(0.0, min(cx1, bx1) - max(cx0, bx0))
            oy = max(0.0, min(cy1, by1) - max(cy0, by0))
            cover = (cx1 - cx0) * (cy1 - cy0)
            if cover <= 0 or ox * oy < 0.5 * cover:
                continue
            if any(w in other['name'].lower() for w in COVER_WORDS) and not any(
                    w in other['name'].lower() for w in OUTSIDE_WORDS):
                continue                       # not onto another covering
            score = ox * oy
            if best is None or score > best[0]:
                best = (score, j)
        if best is not None:
            target[i] = best[1]
    if not target:
        return pieces
    out = []
    for j, pc in enumerate(pieces):
        if j in target:
            continue
        joined = [pieces[i] for i, t in target.items() if t == j]
        if joined:
            pc = {'name': pc['name'] + " (with " + ", ".join(
                p['name'].split(" - ")[0].split("(")[0].strip() for p in joined) + ")",
                  'faces': pc['faces'] + [fr for p in joined for fr in p['faces']]}
        out.append(pc)
    return out


def _mat_get(materials, name):
    if not name or materials is None:
        return None
    try:
        return materials.get(name)
    except Exception:
        try:
            return materials[name]
        except Exception:
            return None


def _rgb(c):
    try:
        c = tuple(float(x) for x in c)[:3]
        if len(c) == 3:
            if max(c) > 1.0:
                c = tuple(x / 255.0 for x in c)
            return tuple(min(1.0, max(0.0, x)) for x in c)
    except Exception:
        pass
    return None


def texture_info(t):
    """(image path, tile width m, tile height m) from a texture setting, or None."""
    if isinstance(t, dict):
        p = t.get('path')
        if p and os.path.isfile(str(p)):
            return (str(p), float(t.get('sw') or 1.0), float(t.get('sh') or 1.0))
        return None
    if isinstance(t, str) and os.path.isfile(t):
        return (t, 1.0, 1.0)
    p = getattr(t, 'path', None)
    if p and os.path.isfile(str(p)):
        return (str(p), float(getattr(t, 'sw', 1.0) or 1.0), float(getattr(t, 'sh', 1.0) or 1.0))
    return None


def material_look(mat):
    """(colour, opacity, texture) of one of the document's materials."""
    rgb = _rgb(getattr(mat, 'color', None)) or DEFAULT_FACE
    op = getattr(mat, 'opacity', 1.0)
    try:
        op = float(op)
    except Exception:
        op = 1.0
    return rgb, op, texture_info(getattr(mat, 'texture', None))


def face_look(attrs, materials):
    """(colour, is_glass, texture, material name) for a face."""
    name = attrs.get('mat') or ""
    mat = _mat_get(materials, name)
    rgb = _rgb(attrs.get('color')) if attrs.get('color') is not None else None
    tex = texture_info(attrs.get('texture'))
    op = attrs.get('opacity')
    if mat is not None:
        m_rgb, m_op, m_tex = material_look(mat)
        rgb = rgb or m_rgb
        if op is None:
            op = m_op
        tex = tex or m_tex
    if rgb is None:
        rgb = (0.78, 0.74, 0.68) if tex else DEFAULT_FACE
    try:
        op = 1.0 if op is None else float(op)
    except Exception:
        op = 1.0
    low = name.lower()
    glass = op < 0.9 or "glass" in low or "glaz" in low
    return rgb, glass, tex, name


def colour_key(rgb):
    return tuple(int(round(c * 255)) for c in rgb)


def main_direction(faces):
    """The direction most of a piece's area faces (either way), as a unit vector."""
    acc = {}
    for fr in faces:
        nv = newell(fr['outer'])
        A = v_len(nv) / 2.0
        n = v_unit(nv)
        if n is None or A <= 0:
            continue
        # one key for both ways
        s = 1.0
        for c in n:
            if abs(c) > 1e-3:
                s = 1.0 if c > 0 else -1.0
                break
        n = v_mul(n, s)
        k = tuple(int(round(c * 20)) for c in n)
        t = acc.setdefault(k, [0.0, (0.0, 0.0, 0.0)])
        t[0] += A
        t[1] = v_add(t[1], v_mul(n, A))
    if not acc:
        return (0.0, -1.0, 0.0)
    best = max(acc.values(), key=lambda t: t[0])
    return v_unit(best[1]) or (0.0, -1.0, 0.0)


def view_axes(n):
    """(u right, v up) on the paper, looking at the side n points out of."""
    up = (0.0, 0.0, 1.0)
    v = v_sub(up, v_mul(n, v_dot(up, n)))
    if v_len(v) < 0.15:                           # a flat piece (floor, flat roof): north is up
        y = (0.0, 1.0, 0.0)
        v = v_sub(y, v_mul(n, v_dot(y, n)))
    v = v_unit(v) or (0.0, 0.0, 1.0)
    u = v_unit(v_cross(v, n)) or (1.0, 0.0, 0.0)
    return u, v


def world_bounds(faces):
    pts = [p for fr in faces for p in fr['outer']]
    lo = tuple(min(p[k] for p in pts) for k in range(3))
    hi = tuple(max(p[k] for p in pts) for k in range(3))
    return lo, hi


def outward_sign(faces, n, centre):
    """+1 if n points out of the building (away from centre), -1 if in; by face count when
    the piece is in the middle (an inside wall)."""
    lo, hi = world_bounds(faces)
    mid = v_mul(v_add(lo, hi), 0.5)
    size = max(hi[k] - lo[k] for k in range(3)) or 1.0
    off = v_dot(v_sub(mid, centre), n) if centre is not None else 0.0
    if abs(off) > 0.05 * size:
        return 1.0 if off > 0 else -1.0
    front = back = 0
    ds = [v_dot(p, n) for fr in faces for p in fr['outer']]
    half = (min(ds) + max(ds)) / 2.0 if ds else 0.0
    for fr in faces:
        nf = v_unit(newell(fr['outer']))
        if nf is None:
            continue
        d, at = v_dot(nf, n), v_dot(fr['outer'][0], n)
        # 4.18: only what's on that side counts: a brick's back lies on the front of the wall, not on the wall's back
        if d > 0.5 and at >= half:
            front += 1
        elif d < -0.5 and at <= half:
            back += 1
    return 1.0 if front >= back else -1.0


def flatten_piece(raw, centre, flip=False, materials=None, outline_fn=None):
    """Lays a piece out flat in real-size mm (y up), seen from the outside (or the other side
    with flip). Returns a dict with its faces in 2D, its outline loops, its edges and how to
    get from the paper back to the model (for finding where pieces meet)."""
    faces = raw['faces']
    n = main_direction(faces)
    if abs(n[2]) > 0.9:                            # lying flat (base, floor): seen from above
        s = 1.0 if n[2] > 0 else -1.0
    else:
        s = outward_sign(faces, n, centre)
    if flip:
        s = -s
    n = v_mul(n, s)
    u, v = view_axes(n)
    K = 1000.0                                     # model metres to real mm
    draw, front_side, back_side = [], [], []
    depths = []
    for fr in faces:
        nf = v_unit(newell(fr['outer']))
        if nf is None:
            continue
        d = v_dot(nf, n)
        o2 = [(v_dot(p, u) * K, v_dot(p, v) * K) for p in fr['outer']]
        h2 = [[(v_dot(p, u) * K, v_dot(p, v) * K) for p in h] for h in fr['holes']]
        if abs(area2(o2)) < 1e-6:
            continue
        dep = sum(v_dot(p, n) for p in fr['outer']) / len(fr['outer'])
        depths.append(dep)
        if d > 0.3:
            front_side.append((o2, h2))
        elif d < -0.3:
            back_side.append((o2, h2))
        if abs(d) > 0.05:
            rgb, glass, tex, mname = face_look(fr['attrs'], materials)
            # glass counts whichever way its face points: a pane built as a single face can point
            # into the building, and leaving it out showed the frame behind it instead
            if d > 0.05 or (glass and d < -0.3):
                at = fr['attrs'] or {}
                plain = at.get('color') is None and not at.get('mat') and not at.get('texture')
                draw.append({'outer': o2, 'holes': h2, 'depth': dep, 'shade': abs(d), 'rgb': rgb,
                             'glass': glass, 'tex': tex, 'mat': mname, 'rec': fr, 'plain': plain})
    if not draw:
        return None
    # a window built into a wall has no glass (glazing frames go in later), so through its panes
    # you'd see whatever sits at the back of the wall - on card that's no use: anything set back
    # past the middle of the piece is left out, and the openings get the glass look instead
    # The wall's own face is the depth with the most area facing out (bricks and windows stand
    # out in front of it); a part set back behind it - the back of a window frame - can only be
    # seen through an opening, so it's left out.
    if draw:
        by_depth = {}
        for f in draw:
            if f['shade'] > 0.9:
                k = int(round(f['depth'] * 1000.0))          # 1 mm (real) levels
                by_depth[k] = by_depth.get(k, 0.0) + abs(area2(f['outer']))
        if by_depth:
            base = max(by_depth, key=by_depth.get) / 1000.0
            kept = [f for f in draw if f['glass'] or f['depth'] >= base - 0.001]
            if kept and len(kept) < len(draw):
                draw = kept
    # the outline: from whichever side has fewer faces (the plain back of a brick wall)
    side = back_side if back_side and len(back_side) < len(front_side) else (front_side or back_side)
    loops = []
    if outline_fn is not None:
        try:
            loops = outline_fn(side, abs(n[2]) < 0.2)
        except Exception as e:
            print("%s: outline: %s" % (PLUGIN_NAME, e))
            loops = []
    if not loops:
        loops = simple_outline(side or [(f['outer'], f['holes']) for f in draw])
    loops = [clean_loop(lp) for lp in loops]
    loops = [lp for lp in loops if len(lp) >= 3 and abs(area2(lp)) > 1e-4]
    if not loops:
        return None
    if 0.2 < abs(n[2]) < 0.97:
        # a roof slope: one clean shape round it all. Where a chimney goes through, the roof was
        # cut round it (a slot, a notch) - on card the chimney is cut to fit and sits on top.
        hl = hull2([p for lp in loops for p in lp])
        if len(hl) >= 3:
            loops = [hl]
    x0, y0, x1, y1 = bounds2(loops)
    for f in draw:
        f['outer'] = [(x - x0, y - y0) for x, y in f['outer']]
        f['holes'] = [[(x - x0, y - y0) for x, y in h] for h in f['holes']]
    loops = [[(x - x0, y - y0) for x, y in lp] for lp in loops]
    draw.sort(key=lambda f: f['depth'])            # far ones first, near ones over them
    # the main colour: the one covering most of the piece (what a material picked on the Parts
    # page replaces - the windows and doors keep theirs)
    # faces with no colour of their own (the bare wall behind bricks) only count if nothing else
    # has a colour, or a brick wall's main colour came out as that grey and a picked material
    # went on the wall behind instead of the bricks
    area_by, plain_by = {}, {}
    for f in draw:
        if not f['glass']:
            k = colour_key(f['rgb'])
            tgt = plain_by if f.get('plain') else area_by
            tgt[k] = tgt.get(k, 0.0) + abs(area2(f['outer'])) * f['shade']
    if not area_by:
        area_by = plain_by
    main = max(area_by, key=area_by.get) if area_by else None
    cls = classify_loops(loops)
    outers = []
    for lp, hole in cls:
        if not hole:
            outers.append(lp if area2(lp) > 0 else lp[::-1])
    edges = []
    for lp in outers:
        for a, b in merged_edges(lp):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            o = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L)      # right of the way round = outwards
            m = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
            if inside_outline((m[0] + o[0] * 0.3, m[1] + o[1] * 0.3), loops):
                o = (-o[0], -o[1])
            edges.append({'a': a, 'b': b, 'len': L, 'out': o})
    dmid = sum(depths) / len(depths) if depths else 0.0
    lo, hi = world_bounds(faces)
    ds = [v_dot(p, n) for fr in faces for p in fr['outer']]
    thick = max(max(ds) - min(ds), 1e-9)
    openings = [lp for lp, hole in cls if hole]
    return {'name': raw['name'], 'draw': draw, 'loops': loops, 'edges': edges, 'w': x1 - x0, 'h': y1 - y0,
            'openings': openings,
            'u': u, 'v': v, 'n': n, 'shift': (x0, y0), 'dmid': dmid, 'lo': lo, 'hi': hi,
            'thick': thick, 'main': main, 'raw': raw}


def hull2(pts):
    """The convex outline round some points (x, y), anticlockwise."""
    pts = sorted(set((round(p[0], 6), round(p[1], 6)) for p in pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def simple_outline(side):
    """Without Qt to join the faces up: the biggest face's loops (good for a plain back)."""
    if not side:
        return []
    o, hs = max(side, key=lambda t: abs(area2(t[0])))
    return [o] + list(hs)


def to_world(piece, p):
    """A point on the flat piece (real mm) back in the model (metres), half way through it."""
    x = (p[0] + piece['shift'][0]) / 1000.0
    y = (p[1] + piece['shift'][1]) / 1000.0
    return v_add(v_add(v_mul(piece['u'], x), v_mul(piece['v'], y)), v_mul(piece['n'], piece['dmid']))


def find_joins(pieces):
    """For each edge of each piece: the number of the piece it meets (or None)."""
    for i, pc in enumerate(pieces):
        for e in pc['edges']:
            e['meets'] = None
            m = ((e['a'][0] + e['b'][0]) / 2.0, (e['a'][1] + e['b'][1]) / 2.0)
            # just outside the edge, so it lands in the next piece and not this one
            step = max(pc['thick'] * 1000.0 * 0.5, 0.5)
            q = to_world(pc, (m[0] + e['out'][0] * step, m[1] + e['out'][1] * step))
            tol = max(pc['thick'] * 0.6, 1e-6)
            best = None
            for j, other in enumerate(pieces):
                if j == i:
                    continue
                lo, hi = other['lo'], other['hi']
                if all(lo[k] - tol <= q[k] <= hi[k] + tol for k in range(3)):
                    size = v_len(v_sub(hi, lo))
                    if best is None or size < best[0]:
                        best = (size, j)
            if best is not None:
                e['meets'] = best[1]


def scale_name(scale):
    for lab, s in SCALES:
        if abs(s - scale) < 1e-6:
            return " ".join(lab.split())
    return "1:%g" % scale


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = "   " + w
        else:
            cur = (cur + " " + w) if cur else w
    if cur:
        lines.append(cur)
    return lines


def clip_text(t, n):
    return t if len(t) <= n else t[:max(1, n - 3)] + "..."


def qt_outline(side):
    """The outline of a piece: its faces on one side joined into one shape (with any holes
    right through it), as loops in mm.
    2.7: the corners are snapped to a 0.1 mm grid first. Thousands of bricks with edges a hair's
    breadth off the wall's own edges made Qt's joining lose the wall itself on some walls (the
    piece came out inside out - only the window openings and the quoins drawn). If the join still
    loses the main face, the plain outline of the biggest face is used instead."""
    from PySide6.QtGui import QPainterPath, QPolygonF
    from PySide6.QtCore import QPointF, Qt
    S = 10.0                                   # 0.1 mm steps
    snap = lambda lp: [QPointF(round(x * S), round(y * S)) for x, y in lp]
    path = QPainterPath()
    path.setFillRule(Qt.FillRule.WindingFill)
    for outer, holes in side:
        o = outer if area2(outer) > 0 else outer[::-1]
        path.addPolygon(QPolygonF(snap(o)))
        path.closeSubpath()
        for h in holes:
            hh = h if area2(h) < 0 else h[::-1]
            path.addPolygon(QPolygonF(snap(hh)))
            path.closeSubpath()
    simp = path.simplified()
    out = []
    for poly in simp.toSubpathPolygons():
        lp = clean_loop([(p.x() / S, p.y() / S) for p in poly])
        if len(lp) >= 3:
            out.append(lp)
    if not side:
        return out
    # check it: the biggest face must still be there, whole
    big = max(abs(area2(o)) for o, _h in side)
    cls = classify_loops(out) if out else []
    best = max([abs(area2(lp)) for lp, hole in cls if not hole] or [0.0])
    if best < 0.95 * big:
        print("%s: outline join lost the main face - using the plain outline" % PLUGIN_NAME)
        return simple_outline(side)
    # leave out specks left between snapped bricks (a hole smaller than 50 x 50 mm, real size)
    keep = [lp for lp, hole in cls if not hole or abs(area2(lp)) >= 2500.0]
    return keep


def _safe_name(name):
    return "".join(c if c.isalnum() or c in " -_" else "_" for c in name).strip() or "preset"


# ===========================================================================
# 3D Laser Cut: from the flat pieces to cut sheets
# (everything here in sheet mm: real size divided by the scale)
# ===========================================================================

LASER_BEDS = [("400 x 400 mm (most diode lasers)", (400.0, 400.0)),
              ("300 x 200 mm (small CO2 laser)", (300.0, 200.0)),
              ("358 x 268 mm (Creality Falcon A1 Pro)", (358.0, 268.0)),
              ("115 x 115 mm (xTool F2, baseplate)", (115.0, 115.0)),
              ("115 x 400 mm (xTool F2, slide extension)", (115.0, 400.0)),
              ("310 x 270 mm (Bambu Lab H2D, 10W laser)", (310.0, 270.0)),
              ("305 x 305 mm (Glowforge Aura)", (305.0, 305.0)),
              ("385 x 300 mm", (385.0, 300.0)),
              ("495 x 279 mm", (495.0, 279.0)),
              ("498 x 319 mm", (498.0, 319.0)),
              ("500 x 300 mm", (500.0, 300.0)),
              ("600 x 305 mm", (600.0, 305.0)),
              ("600 x 400 mm", (600.0, 400.0)),
              ("A4 sheet (297 x 210 mm)", (297.0, 210.0)),
              ("A3 sheet (420 x 297 mm)", (420.0, 297.0)),
              ("My own size", None)]
# 4.11: just what it is - how thick is typed in, as MDF and ply are hardly ever what it says on the label
MATERIALS = [("Birch plywood", None, (0.90, 0.80, 0.62)), ("MDF", None, (0.80, 0.68, 0.50)),
             ("Greyboard", None, (0.70, 0.70, 0.68)), ("Card", None, (0.93, 0.92, 0.88)),
             ("Acrylic", None, (0.92, 0.92, 0.95)), ("Clear plastic (PET)", None, (0.82, 0.90, 0.95)),
             ("Clear acrylic", None, (0.82, 0.90, 0.95)), ("My own", None, (0.85, 0.80, 0.70))]
OLD_MATERIALS = {"2 mm MDF": "MDF", "3 mm MDF": "MDF", "1.5 mm birch plywood": "Birch plywood", "3 mm birch plywood": "Birch plywood",
                 "1 mm greyboard (card)": "Greyboard", "1.5 mm greyboard (card)": "Greyboard", "0.5 mm card": "Card",
                 "2 mm acrylic": "Acrylic", "0.5 mm clear plastic (PET)": "Clear plastic (PET)", "1 mm clear acrylic": "Clear acrylic"}


def new_names(d):
    """Settings and presets from before 4.11, their materials by today's names."""
    for k in ('main_mat', 'detail_mat', 'clear_mat'):
        if isinstance(d, dict) and d.get(k) in OLD_MATERIALS:
            d[k] = OLD_MATERIALS[d[k]]
    return d


JOINTS = [("Finger joints (they lock together)", 'finger'),
          ("Brick by brick (every other row locks into the next wall)", 'brick'),
          ("Overlap (the end walls fit between the sides)", 'overlap'),
          ("Mitred (you sand the corners to 45 degrees, no joint shows)", 'mitre'),
          ("None (every piece cut to its full size)", 'none')]
DETAILS = [("Score lines (a light cut - blue)", 'score'),
           ("Engrave lines (black)", 'engrave'),
           ("None - plain pieces", 'none')]
KINDS = [("Main", 'main'), ("Detail", 'detail'), ("Clear", 'clear')]
CUT_RGB = (1.0, 0.0, 0.0)
SCORE_RGB = (0.0, 0.0, 1.0)
ENGRAVE_RGB = (0.0, 0.0, 0.0)
LABEL_RGB = (0.0, 0.6, 0.0)


def _q(p, k=100.0):
    return (int(round(p[0] * k)), int(round(p[1] * k)))


def piece_base_depth(pc):
    """The depth of the piece's own face (the plain wall behind the bricks)."""
    by_depth = {}
    for f in pc['draw']:
        if f['shade'] > 0.9:
            k = int(round(f['depth'] * 1000.0))
            by_depth[k] = by_depth.get(k, 0.0) + abs(area2(f['outer']))
    return (max(by_depth, key=by_depth.get) / 1000.0) if by_depth else None


def opening_groups(pc, f, near_mm=1.2):
    """The window and door parts standing out from the wall round each opening: the faces that
    aren't the wall's own colour and lie over (or just round) an opening. -> [(opening loop,
    [face index])] in real mm."""
    main = pc.get('main')
    ops = []
    for lp in pc.get('openings', []):
        x0, y0, x1, y1 = bounds2([lp])
        m = max(near_mm / f, 0.25 * min(x1 - x0, y1 - y0))
        ops.append([lp, (x0 - m, y0 - m, x1 + m, y1 + m), []])
    if not ops:
        return []
    base = piece_base_depth(pc)
    # the colours that cover a lot of the piece (the bricks, the wall) aren't window colours
    by_col, total = {}, 0.0
    for fc in pc['draw']:
        a = abs(area2(fc['outer']))
        total += a
        k = colour_key(fc['rgb'])
        by_col[k] = by_col.get(k, 0.0) + a
    common = {k for k, a in by_col.items() if a > 0.12 * total}
    for i, fc in enumerate(pc['draw']):
        if fc['glass'] or fc.get('plain'):
            continue
        k = colour_key(fc['rgb'])
        if (main is not None and k == main) or k in common:
            continue
        if base is not None and fc['depth'] < base - 1e-4:
            continue
        bx0, by0, bx1, by1 = bounds2([fc['outer']])
        for op in ops:
            ox0, oy0, ox1, oy1 = op[1]
            if bx0 >= ox0 and by0 >= oy0 and bx1 <= ox1 and by1 <= oy1:
                op[2].append(i)
                break
    return [(lp, ids) for lp, _b, ids in ops]


_SEG_CACHE = {}


def detail_segments(pc, f, skip=(), min_len=0.3):
    key = (id(pc), round(f, 9), tuple(sorted(skip)), round(min_len, 4))
    if key not in _SEG_CACHE:
        if len(_SEG_CACHE) > 200:
            _SEG_CACHE.clear()
        _SEG_CACHE[key] = _detail_segments(pc, f, skip, min_len)
    return list(_SEG_CACHE[key])


def _detail_segments(pc, f, skip=(), min_len=0.3):
    """The lines of the bricks, stones, planks, tiles (and anything else drawn on the face), as
    straight runs in sheet mm, each line once, joined where they run on from one another, and none
    along the outline (that's cut anyway)."""
    segs = {}
    for i, fc in enumerate(pc['draw']):
        if i in skip or fc['glass']:
            continue
        for lp in [fc['outer']] + list(fc['holes']):
            n = len(lp)
            for k in range(n):
                a = (lp[k][0] * f, lp[k][1] * f)
                b = (lp[(k + 1) % n][0] * f, lp[(k + 1) % n][1] * f)
                if math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-3:
                    continue
                ka, kb = _q(a), _q(b)
                key = (ka, kb) if ka <= kb else (kb, ka)
                segs[key] = (a, b)
    # join lines that carry straight on (a row of bricks is one long line)
    lines = {}
    for a, b in segs.values():
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        if ux < -1e-9 or (abs(ux) < 1e-9 and uy < 0):
            ux, uy = -ux, -uy
        ang = int(round(math.degrees(math.atan2(uy, ux)) * 4))     # quarter degrees
        th = math.radians(ang / 4.0)
        ux, uy = math.cos(th), math.sin(th)
        off = int(round((-a[0] * uy + a[1] * ux) * 50))             # 0.02 mm
        t0, t1 = a[0] * ux + a[1] * uy, b[0] * ux + b[1] * uy
        lines.setdefault((ang, off), []).append((min(t0, t1), max(t0, t1)))
    out = []
    for (ang, off), spans in lines.items():
        th = math.radians(ang / 4.0)
        ux, uy = math.cos(th), math.sin(th)
        o = off / 50.0
        px, py = -uy * o, ux * o
        spans.sort()
        merged, cur = [], None
        for s0, s1 in spans:
            if cur and s0 <= cur[1] + 0.02:
                cur[1] = max(cur[1], s1)
            else:
                if cur:
                    merged.append(cur)
                cur = [s0, s1]
        if cur:
            merged.append(cur)
        for s0, s1 in merged:
            out.append(((px + ux * s0, py + uy * s0), (px + ux * s1, py + uy * s1)))
    return [s for s in out if math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]) >= min_len]


def _seg_hits(a, b, c, d):
    """Where segment a-b crosses segment c-d: the fraction along a-b, or None."""
    rx, ry = b[0] - a[0], b[1] - a[1]
    sx, sy = d[0] - c[0], d[1] - c[1]
    den = rx * sy - ry * sx
    if abs(den) < 1e-12:
        return None
    qx, qy = c[0] - a[0], c[1] - a[1]
    t = (qx * sy - qy * sx) / den
    u = (qx * ry - qy * rx) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return t
    return None


def _near_edge(p, edges, tol):
    for c, d in edges:
        dx, dy = d[0] - c[0], d[1] - c[1]
        L2 = dx * dx + dy * dy
        if L2 < 1e-12:
            continue
        t = max(0.0, min(1.0, ((p[0] - c[0]) * dx + (p[1] - c[1]) * dy) / L2))
        if math.hypot(p[0] - c[0] - t * dx, p[1] - c[1] - t * dy) < tol:
            return True
    return False


def _inside_test(loops):
    """A fast 'is this point inside the piece' (Qt's own, when it's there)."""
    try:
        from PySide6.QtCore import QPointF
        path = _qt_path(loops)
        return lambda p: path.contains(QPointF(p[0], p[1]))
    except Exception:
        return lambda p: inside_outline(p, loops)


def clip_segments(segs, loops, keep_off=0.15, cell=6.0):
    """Only the parts of the lines inside the piece, and not running along its cut edge."""
    inside = _inside_test(loops)
    edges = []
    for lp in loops:
        n = len(lp)
        for k in range(n):
            edges.append((lp[k], lp[(k + 1) % n]))
    grid = {}
    for ei, (c, d) in enumerate(edges):
        x0, x1 = int(math.floor(min(c[0], d[0]) / cell)), int(math.floor(max(c[0], d[0]) / cell))
        y0, y1 = int(math.floor(min(c[1], d[1]) / cell)), int(math.floor(max(c[1], d[1]) / cell))
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                grid.setdefault((gx, gy), []).append(ei)
    out = []
    for a, b in segs:
        x0, x1 = int(math.floor(min(a[0], b[0]) / cell)), int(math.floor(max(a[0], b[0]) / cell))
        y0, y1 = int(math.floor(min(a[1], b[1]) / cell)), int(math.floor(max(a[1], b[1]) / cell))
        near = set()
        if (x1 - x0 + 1) * (y1 - y0 + 1) <= 400:
            for gx in range(x0, x1 + 1):
                for gy in range(y0, y1 + 1):
                    near.update(grid.get((gx, gy), ()))
        else:
            near = set(range(len(edges)))
        ts = [0.0, 1.0]
        for ei in near:
            t = _seg_hits(a, b, *edges[ei])
            if t is not None:
                ts.append(t)
        ts = sorted(set(round(t, 9) for t in ts))
        ne = [edges[ei] for ei in near]
        for t0, t1 in zip(ts, ts[1:]):
            if t1 - t0 < 1e-7:
                continue
            p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            m = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0)
            if not inside(m):
                continue
            if ne and _near_edge(m, ne, keep_off):
                continue
            out.append((p0, p1))
    return out


# ---- joints ----------------------------------------------------------------
def centre_depths(pieces):
    """A piece's middle (for finding where pieces meet) half way between its front and back:
    the average of its faces leans to the front on a brick wall (thousands of bricks), which put
    the point looked for outside the next wall."""
    for pc in pieces:
        if pc is None:
            continue
        ds = [v_dot(p, pc['n']) for fr in pc['raw']['faces'] for p in fr['outer']]
        if ds:
            pc['dmid'] = (min(ds) + max(ds)) / 2.0


def _edge_world(pc, e):
    return to_world(pc, e['a']), to_world(pc, e['b'])


def joint_pairs(pieces):
    """Corners where two walls meet side by side at an angle: [(i, edge of i, j, edge of j)].
    Roofs on walls, and pieces in line with each other, aren't joints (they're glued)."""
    cand = set()
    for i, pc in enumerate(pieces):
        for e in pc['edges']:
            j = e.get('meets')
            if j is not None and j != i:
                cand.add((min(i, j), max(i, j)))
    out = []
    used = set()
    for i, j in sorted(cand):
        pi, pj = pieces[i], pieces[j]
        if abs(pi['n'][2]) > 0.3 or abs(pj['n'][2]) > 0.3:
            continue                                # a roof or a floor
        if abs(v_dot(pi['n'], pj['n'])) > 0.7:
            continue                                # in line, not a corner
        tol = max(pi['thick'], pj['thick']) * 1.5 + 0.06
        best = None
        for e in pi['edges']:
            if id(e) in used:
                continue
            A, B = _edge_world(pi, e)
            da = v_unit(v_sub(B, A))
            if da is None or abs(da[2]) < 0.9:
                continue                            # the upright edges at the corners
            mid = v_mul(v_add(A, B), 0.5)
            for e2 in pj['edges']:
                if id(e2) in used:
                    continue
                C, D = _edge_world(pj, e2)
                db = v_unit(v_sub(D, C))
                if db is None or abs(v_dot(da, db)) < 0.97:
                    continue
                m2 = v_mul(v_add(C, D), 0.5)
                gap = v_sub(m2, mid)
                along = v_dot(gap, da)
                across = v_len(v_sub(gap, v_mul(da, along)))
                if across > tol:
                    continue
                # they must overlap along their length
                s1 = sorted((v_dot(A, da), v_dot(B, da)))
                s2 = sorted((v_dot(C, da), v_dot(D, da)))
                ov = min(s1[1], s2[1]) - max(s1[0], s2[0])
                if ov < 0.5 * min(s1[1] - s1[0], s2[1] - s2[0]):
                    continue
                if best is None or across < best[0]:
                    best = (across, e, e2)
        if best is not None:
            used.add(id(best[1]))
            used.add(id(best[2]))
            out.append((i, best[1], j, best[2]))
    return out


def _span(pc, e, d):
    A, B = _edge_world(pc, e)
    return v_dot(A, d), v_dot(B, d)


def edge_path(pc, e, f, kind, t, fingers=None):
    """The points (sheet mm) that replace an edge from a to b: the edge moved in (overlap), or
    castellated (finger joint)."""
    a = (e['a'][0] * f, e['a'][1] * f)
    b = (e['b'][0] * f, e['b'][1] * f)
    o = e['out']
    ina = (a[0] - o[0] * t, a[1] - o[1] * t)
    inb = (b[0] - o[0] * t, b[1] - o[1] * t)
    if kind == 'overlap':
        return [ina, inb]
    if kind != 'finger' or not fingers:
        return [a, b]
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L

    def at(u, inset):
        return (a[0] + ux * u - o[0] * inset, a[1] + uy * u - o[1] * inset)
    pts = []
    # fingers: [(u0, u1, cut)] covering 0..L in order
    for u0, u1, cut in fingers:
        dep = t if cut else 0.0
        pts.append(at(u0, dep))
        pts.append(at(u1, dep))
    # tidy: drop points that sit on a straight run
    out = []
    for p in pts:
        if out and abs(p[0] - out[-1][0]) < 1e-6 and abs(p[1] - out[-1][1]) < 1e-6:
            continue
        out.append(p)
    return out


def finger_layout(pc_i, e_i, pc_j, e_j, f, t, fw_min, slack=0.0, rows=None, brick=0):
    """[(u0, u1, cut)] along e_i and along e_j (sheet mm from each edge's a): the first piece keeps
    the fingers at both corners, the second the ones between."""
    A, B = _edge_world(pc_i, e_i)
    d = v_unit(v_sub(B, A))
    k = max(range(3), key=lambda q: abs(d[q]))
    if d[k] < 0:
        d = v_mul(d, -1.0)
    sa = _span(pc_i, e_i, d)
    sb = _span(pc_j, e_j, d)
    lo, hi = max(min(sa), min(sb)), min(max(sa), max(sb))
    if hi - lo <= 1e-6:
        return None, None
    span_mm = (hi - lo) * 1000.0 * f
    n = max(3, int(round(span_mm / max(fw_min, 3.0 * t))))
    if n % 2 == 0:
        n -= 1 if n > 3 else -1
    n = max(3, n)
    bounds = [lo + (hi - lo) * q / n for q in range(n + 1)]
    if brick:
        b2 = brick_bounds(rows, span_mm, f, brick)
        if b2:
            up = d[2] > 0
            bounds = [lo + q / 1000.0 / f for q in b2] if up else [hi - q / 1000.0 / f for q in b2[::-1]]
            n = len(bounds) - 1
    elif rows:
        # 2.4: corner stones - each finger a whole number of brick courses high
        b2 = course_bounds(rows, span_mm, max(3.0, 1.6 * t))
        if b2:
            up = d[2] > 0
            bounds = [lo + q / 1000.0 / f for q in b2] if up else [hi - q / 1000.0 / f for q in b2[::-1]]
            n = len(bounds) - 1

    def layout(pc, e, s_ab, first):
        s_a, s_b = s_ab
        L = math.hypot(e['b'][0] - e['a'][0], e['b'][1] - e['a'][1]) * f
        if abs(s_b - s_a) < 1e-12:
            return None
        def u_of(s):
            return (s - s_a) / (s_b - s_a) * L
        out = []
        for q in range(n):
            u0, u1 = sorted((u_of(bounds[q]), u_of(bounds[q + 1])))
            finger = (q % 2 == 0) == first
            out.append((max(0.0, u0), min(L, u1), not finger))
        # before and after the shared stretch: kept (no cut)
        out.sort()
        full = []
        cur = 0.0
        for u0, u1, cut in out:
            if u0 > cur + 1e-6:
                full.append((cur, u0, False))
            full.append((u0, u1, cut))
            cur = u1
        if cur < L - 1e-6:
            full.append((cur, L, False))
        # 2.3: each gap a touch bigger than the finger that goes in it, or they won't go together
        g = max(0.0, slack) / 4.0
        for q in range(len(full) - 1):
            (a0, a1, ca), (b0, b1, cb) = full[q], full[q + 1]
            if ca != cb:
                m = a1 + (g if ca else -g)
                full[q], full[q + 1] = (a0, m, ca), (m, b1, cb)
        return full
    one = layout(pc_i, e_i, sa, True), layout(pc_j, e_j, sb, False)
    if brick and one[0] and one[1]:                         # which rows are cut out of which wall: the ones that end in a half brick
        two = layout(pc_i, e_i, sa, False), layout(pc_j, e_j, sb, True)
        if sum(_end_bricks(p_, e_, f, q) for p_, e_, q in ((pc_i, e_i, two[0]), (pc_j, e_j, two[1]))) < \
                sum(_end_bricks(p_, e_, f, q) for p_, e_, q in ((pc_i, e_i, one[0]), (pc_j, e_j, one[1]))) - 0.01:
            return two
    return one


def rebuild_loop(loop, f, replace):
    """The outline (real mm, going anticlockwise) in sheet mm, with some of its edges replaced:
    replace maps the edge's two ends (real mm, rounded) to the points that go in its place."""
    n = len(loop)
    sc = [(p[0] * f, p[1] * f) for p in loop]
    if not replace:
        return sc
    keys = [_q(p, 1000.0) for p in loop]
    idx = {k: i for i, k in enumerate(keys)}
    cover, skip = {}, set()
    for (ka, kb), path in replace.items():
        if ka not in idx or kb not in idx:
            continue
        i, j = idx[ka], idx[kb]
        cover[i] = (j, path)
        skip.add(i)
        skip.add(j)
        m = (i + 1) % n
        while m != j:
            skip.add(m)
            m = (m + 1) % n
    start = next((k for k in range(n) if k in cover), None)
    if start is None:
        return sc
    out, i, count = [], start, 0
    while count < n:
        if i in cover:
            j, path = cover[i]
            out.extend(path)
            count += (j - i) % n or n
            i = j
            if i in cover:
                continue
            i = (i + 1) % n
            count += 1
            continue
        if i not in skip:
            out.append(sc[i])
        i = (i + 1) % n
        count += 1
    return clean_loop(out, 1e-6)


# ---- shapes with Qt: joining faces into one, growing a shape (for the laser's burn width) ------
def _qt_path(loops, scale=1.0):
    from PySide6.QtGui import QPainterPath, QPolygonF
    from PySide6.QtCore import QPointF, Qt
    p = QPainterPath()
    p.setFillRule(Qt.FillRule.OddEvenFill)
    for lp in loops:
        if len(lp) >= 3:
            p.addPolygon(QPolygonF([QPointF(x * scale, y * scale) for x, y in lp]))
            p.closeSubpath()
    return p


def _qt_loops(path, scale=1.0, min_area=0.0004):
    out = []
    for poly in path.toSubpathPolygons():
        lp = clean_loop([(q.x() / scale, q.y() / scale) for q in poly], 1e-7)
        if len(lp) >= 3 and abs(area2(lp)) > min_area:
            out.append(lp)
    return out


def union_shapes(shapes):
    """Faces [(outer, holes)] (sheet mm) joined into one shape: its loops."""
    from PySide6.QtGui import QPainterPath
    from PySide6.QtCore import Qt
    S = 1000.0                                  # work in thousandths of a mm
    path = QPainterPath()
    path.setFillRule(Qt.FillRule.WindingFill)
    from PySide6.QtGui import QPolygonF
    from PySide6.QtCore import QPointF
    for outer, holes in shapes:
        o = outer if area2(outer) > 0 else outer[::-1]
        path.addPolygon(QPolygonF([QPointF(round(x * S), round(y * S)) for x, y in o]))
        path.closeSubpath()
        for h in holes:
            hh = h if area2(h) < 0 else h[::-1]
            path.addPolygon(QPolygonF([QPointF(round(x * S), round(y * S)) for x, y in hh]))
            path.closeSubpath()
    return _qt_loops(path.simplified(), S)


def grow_shape(loops, d):
    """The shape (outline and holes) grown all round by d mm (shrunk if d is minus):
    the outline moves out and the holes get smaller. Sharp corners stay sharp."""
    if abs(d) < 1e-6 or not loops:
        return loops
    from PySide6.QtGui import QPainterPathStroker
    from PySide6.QtCore import Qt
    S = 1000.0
    path = _qt_path(loops, S)
    st = QPainterPathStroker()
    st.setWidth(abs(d) * 2.0 * S)
    st.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
    st.setMiterLimit(3.0)
    st.setCapStyle(Qt.PenCapStyle.SquareCap)
    band = st.createStroke(path)
    res = path.united(band) if d > 0 else path.subtracted(band)
    return _qt_loops(res.simplified(), S)


def tidy_outline(loops, r):
    """Takes off small steps and spikes round the outside of a piece narrower than 2 r (the ends
    of cladding ribs poking up along a gable); the holes (windows, panes) are left as they are."""
    if r <= 0:
        return loops
    outs, holes = [], []
    for lp, hole in classify_loops(loops):
        (holes if hole else outs).append(lp)
    if not outs:
        return loops
    sm = grow_shape(grow_shape(outs, -r), r)
    sm = [lp for lp in sm if abs(area2(lp)) > 1.0]
    if not sm:
        return loops
    # keep the holes that are still inside
    keep = [h for h in holes if inside_outline(h[0], sm) or any(pip(h[0], o) for o in sm)]
    return sm + keep


# ---- numbers scored on a piece (a simple line figure, so any laser program can cut it) ---------
_SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc',
        '7': 'abc', '8': 'abcdefg', '9': 'abcdfg',
        'a': 'abcdeg', 'b': 'cdefg', 'c': 'deg', 'd': 'bcdeg', 'e': 'adefg', 'f': 'aefg', 'g': 'abcdfg',
        'h': 'cefg', 'i': 'c', 'j': 'bcd', 'k': 'cefg', 'l': 'def', 'm': 'ceg', 'n': 'ceg', 'o': 'cdeg',
        'p': 'abefg', 'q': 'abcfg', 'r': 'eg', 's': 'acdfg', 't': 'defg', 'u': 'cde', 'v': 'cde',
        'w': 'cde', 'x': 'bcefg', 'y': 'bcdfg', 'z': 'abdeg', 'T': 'aef'}


def number_lines(text, x, y, h):
    """Line figures for a number, its bottom-left at x, y (y up), h mm high."""
    w = h * 0.55
    gap = h * 0.25
    segs = []
    for k, ch in enumerate(text):
        ox = x + k * (w + gap)
        P = {'tl': (ox, y + h), 'tr': (ox + w, y + h), 'ml': (ox, y + h / 2), 'mr': (ox + w, y + h / 2),
             'bl': (ox, y), 'br': (ox + w, y)}
        lines = {'a': ('tl', 'tr'), 'b': ('tr', 'mr'), 'c': ('mr', 'br'), 'd': ('bl', 'br'),
                 'e': ('ml', 'bl'), 'f': ('tl', 'ml'), 'g': ('ml', 'mr')}
        for s in _SEG.get(ch, ''):
            a, b = lines[s]
            segs.append((P[a], P[b]))
    return segs, len(text) * (w + gap) - gap


# 4.2: single-line letters, on a grid 4 across and 6 up
_LETTERS = {
    'A': "00 26 40|12 32", 'B': "00 06 36 45 44 33 03|33 42 41 30 00", 'C': "45 36 16 05 01 10 30 41", 'D': "00 06 26 44 42 20 00",
    'E': "46 06 00 40|03 33", 'F': "46 06 00|03 33", 'G': "45 36 16 05 01 10 30 41 43 23", 'H': "00 06|40 46|03 43", 'I': "20 26",
    'J': "46 41 30 10 01", 'K': "00 06|46 02|13 40", 'L': "06 00 40", 'M': "00 06 23 46 40", 'N': "00 06 40 46",
    'O': "10 01 05 16 36 45 41 30 10", 'P': "00 06 36 45 44 33 03", 'Q': "10 01 05 16 36 45 41 30 10|22 40",
    'R': "00 06 36 45 44 33 03|23 40", 'S': "45 36 16 05 04 13 33 42 41 30 10 01", 'T': "06 46|26 20", 'U': "06 01 10 30 41 46",
    'V': "06 20 46", 'W': "06 10 23 30 46", 'X': "00 46|06 40", 'Y': "06 23 46|23 20", 'Z': "06 46 00 40",
    '0': "10 01 05 16 36 45 41 30 10", '1': "14 26 20|10 30", '2': "05 16 36 45 44 00 40", '3': "05 16 36 45 44 33 42 41 30 10 01|13 33",
    '4': "30 36 02 42", '5': "46 06 03 33 42 41 30 10 01", '6': "36 16 05 01 10 30 41 42 33 13 02", '7': "06 46 10",
    '8': "13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33", '9': "10 30 41 45 36 16 05 04 13 33 44", '-': "13 33", '.': "20 21", ',': "21 10"}


def letter_lines(text, h):
    """A line of single-stroke capitals, h mm high, its bottom-left at 0, 0 (y up): (lines, how wide)."""
    u, out, x = h / 6.0, [], 0.0
    for ch in text.upper():
        for run in _LETTERS.get(ch, "").split("|"):
            pts = [(x + int(q[0]) * u, int(q[1]) * u) for q in run.split()]
            out += list(zip(pts, pts[1:]))
        x += (3.6 if ch == ' ' else 5.4) * u
    return out, max(0.0, x - 1.4 * u)


def etch(cut, tries, taken, sizes=(3.0, 2.6, 2.2, 1.8), at=None, turns=(0, 1)):
    """Lines for the first of these labels (each a list of lines of words) that fits on the wood, clear of its
    edges, its slots and what's there already (taken: boxes, added to). at: (x, y) to be as near to as it can.
    turns: 0 along the piece, 1 a quarter turn (read with the piece's left end at the top)."""
    x0, y0, x1, y1 = bounds2(cut)
    cx, cy = at or ((x0 + x1) / 2.0, (y0 + y1) / 2.0)
    segs = [(lp[k - 1], lp[k]) for lp in cut for k in range(len(lp))]

    def crosses(a, b, r):
        lo, hi = 0.0, 1.0
        for k in (0, 1):
            d = b[k] - a[k]
            if abs(d) < 1e-12:
                if not r[k] < a[k] < r[k + 2]:
                    return False
                continue
            s_, e_ = sorted(((r[k] - a[k]) / d, (r[k + 2] - a[k]) / d))
            lo, hi = max(lo, s_), min(hi, e_)
        return lo < hi
    for words in tries:
        for h in sizes:
            rows = [letter_lines(q, h) for q in words]
            w, ht = max(q[1] for q in rows), h * (1.0 + 1.6 * (len(rows) - 1))
            for turn in turns:
                bw, bh = (ht, w) if turn else (w, ht)
                fx, fy = x1 - x0 - bw - 2.0, y1 - y0 - bh - 2.0
                if fx < -1e-6 or fy < -1e-6:
                    continue
                nx, ny = max(1, int(fx / 1.5)), max(1, int(fy / 1.5))
                spots = [(x0 + 1.0 + fx * a / nx, y0 + 1.0 + fy * b / ny) for a in range(nx + 1) for b in range(ny + 1)]
                spots.sort(key=lambda q: (q[0] + bw / 2 - cx) ** 2 + (q[1] + bh / 2 - cy) ** 2)
                for x, y in spots:
                    r = (x - 0.9, y - 0.9, x + bw + 0.9, y + bh + 0.9)
                    if any(r[0] < b_[2] and r[2] > b_[0] and r[1] < b_[3] and r[3] > b_[1] for b_ in taken):
                        continue
                    if not inside_outline((x + bw / 2.0, y + bh / 2.0), cut) or any(crosses(a, b, r) for a, b in segs):
                        continue
                    taken.append(r)
                    out = []
                    for k, (ln, lw) in enumerate(rows):
                        ox, oy = (w - lw) / 2.0, ht - h - k * 1.6 * h
                        for a, b in ln:
                            a, b = [((x + ht - (oy + q[1]), y + ox + q[0]) if turn else (x + ox + q[0], y + oy + q[1])) for q in (a, b)]
                            out.append((a, b))
                    return out
    return []


# ---- the parts to cut -------------------------------------------------------------------------
def _outer_ccw(loops):
    """(outer loops anticlockwise, holes) of a piece."""
    outs, holes = [], []
    for lp, hole in classify_loops(loops):
        if hole:
            holes.append(lp)
        else:
            outs.append(lp if area2(lp) > 0 else lp[::-1])
    return outs, holes


def _is_door(lp, piece_loops):
    x0, y0, x1, y1 = bounds2([lp])
    px0, py0, px1, py1 = bounds2(piece_loops)
    return y0 <= py0 + max(0.02 * (py1 - py0), 1e-3)


def setback_shapes(pc, f, cut):
    """The doors and windows set back in the wall (seen through its openings), joined into one
    shape each: [(loops, [face loops for their lines])] in sheet mm, from the piece's own corner."""
    raw = pc.get('raw') or {}
    n, u, v = pc['n'], pc['u'], pc['v']
    sx, sy = pc['shift']
    base = piece_base_depth(pc)
    if base is None:
        return []
    x0, y0, x1, y1 = bounds2(cut)
    shapes = []
    for fr in raw.get('faces', []):
        nf = v_unit(newell(fr['outer']))
        if nf is None or v_dot(nf, n) < 0.5:
            continue
        dep = sum(v_dot(p, n) for p in fr['outer']) / len(fr['outer'])
        if dep > base - 0.0005:
            continue
        rgb, glass, _tex, _mn = face_look(fr['attrs'] or {}, None)
        if glass:
            continue
        o = [((v_dot(p, u) * 1000.0 - sx) * f, (v_dot(p, v) * 1000.0 - sy) * f) for p in fr['outer']]
        if abs(area2(o)) < 0.01:
            continue
        cx = sum(q[0] for q in o) / len(o)
        cy = sum(q[1] for q in o) / len(o)
        if not (x0 <= cx <= x1 and y0 <= cy <= y1) or inside_outline((cx, cy), cut):
            continue                                # only what's seen through an opening
        hs = [[((v_dot(p, u) * 1000.0 - sx) * f, (v_dot(p, v) * 1000.0 - sy) * f) for p in h] for h in fr['holes']]
        shapes.append((o, hs))
    if not shapes:
        return []
    loops = union_shapes(shapes)
    out = []
    for lp, hole in classify_loops(loops):
        if hole or abs(area2(lp)) < 1.0:
            continue
        mine = [h for h, hh in classify_loops(loops) if hh and pip(h[0], lp)]
        lines = [s_ for s_ in shapes if pip(s_[0][0], lp) or inside_outline(s_[0][0], [lp])]
        out.append(([lp if area2(lp) > 0 else lp[::-1]] + mine, lines))
    return out


def is_3d(pc):
    """A part that can't lie flat (a pot, a chimney's bricks, a finial, a vane): as thick as it is
    wide, or thicker. A wall or roof slope is thin for its size."""
    if pc is None:
        return False
    if is_ridge(pc) or (pc.get('raw') or {}).get('box_side'):
        return False
    lo, hi = pc['lo'], pc['hi']
    sz = sorted(hi[k] - lo[k] for k in range(3))
    if pc['thick'] <= 0.25 * max(sz[1], 1e-9):
        return False
    # 1.8: thick only because of steps, sills or a porch on it: if most of what you see from the front
    # is the wall's own face (bricks and all, near its base depth), it's a wall, not a 3D part
    base = piece_base_depth(pc)
    if base is None:
        return True
    band = max(0.15 * sz[1], 0.05)
    near = tot = 0.0
    for f in pc.get('draw', ()):
        a_ = abs(area2(f['outer']))
        tot += a_
        if abs(f['depth'] - base) <= band:
            near += a_
    return not (tot > 0 and near >= 0.6 * tot)


EXTRA_WORDS = ('chimney', 'stack', 'pot', 'flue', 'cowl', 'flaunching', 'finial', 'vane', 'vent', 'gutter', 'pipe',
               'flashing', 'aerial', 'lamp', 'sign', 'bench', 'barrel', 'crate', 'figure')


def is_leaf(pc):
    """A door on its own (3D Doors and windows puts the door in as a group of its own)."""
    nm = " ".join(str((pc or {}).get('name', '')).lower().split())
    return pc is not None and nm.startswith(("door leaf", "door leaves", "garage door"))


def is_extra(pc, big_area=0.0):
    """1.6: an extra rather than a main wall or roof slope - a chimney (its stack or sides), pots,
    flashing, gutters and pipes, a vane, or any small bit (under 4% of the biggest piece). These
    start unticked: they often don't come out cleanly as flat parts."""
    if pc is None:
        return False
    if is_ridge(pc):
        return False
    if is_3d(pc) or (pc.get('raw') or {}).get('box_side'):
        return True
    import re
    nm = str(pc.get('name', '')).lower()
    if is_leaf(pc):
        return False                                  # 2.5: a door
    words = set(re.findall(r"[a-z]+", nm))
    # whole words only, plurals too ("Goods depot" is not a pot)
    if any(w in words or w + 's' in words for w in EXTRA_WORDS):
        return True
    return big_area > 0 and pc['w'] * pc['h'] < 0.04 * big_area


def _bridges_a_step(lp, hl):
    """2.5: would the clean shape cut a corner - run at a slant from one square corner to another, over
    a long straight edge that isn't slanted (a wall's bottom edge beside a door step)?"""
    n = len(lp)
    at = lambda q: min(range(n), key=lambda i: (lp[i][0] - q[0]) ** 2 + (lp[i][1] - q[1]) ** 2)
    step = 1 if area2(lp) * area2(hl) > 0 else -1
    big = bounds2([hl])
    for k, a in enumerate(hl):
        b = hl[(k + 1) % len(hl)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        if L < 0.12 * max(big[2] - big[0], big[3] - big[1]) or min(abs(dx), abs(dy)) < 0.005 * L:
            continue                                        # straight along or straight up
        i, j = at(a), at(b)
        while i != j:
            p, q = lp[i], lp[(i + step) % n]
            i = (i + step) % n
            sx, sy = q[0] - p[0], q[1] - p[1]
            m = math.hypot(sx, sy)
            if m >= 0.4 * L and abs(sx * dy - sy * dx) > 0.008 * m * L:
                return True
    return False


def trim_below(loops, deepest=400.0):
    """2.5: a wall whose door steps (or a plinth's end) go lower than its own bottom edge: cut straight
    along the bottom edge, so it stands flat on its base with the other walls. Real mm, y up."""
    outs = [lp if area2(lp) > 0 else lp[::-1] for lp, hole in classify_loops(loops) if not hole]
    if len(outs) != 1:
        return loops
    lp = outs[0]
    bottom = min(p[1] for p in lp)
    x_l, x_r = min(p[0] for p in lp), max(p[0] for p in lp)
    at_l = min([p[1] for p in lp if p[0] < x_l + 60.0])          # the bottom corners (a brick's end or so in)
    at_r = min([p[1] for p in lp if p[0] > x_r - 60.0])
    if abs(at_l - at_r) > 15.0:
        return loops
    main = max(at_l, at_r)
    if main - bottom < 3.0 or main - bottom > deepest:
        return loops
    x0, x1 = min(p[0] for p in lp) - 100.0, max(p[0] for p in lp) + 100.0
    y0 = bottom - 100.0
    out = cut_out(loops, [[(x0, y0), (x1, y0), (x1, float(main)), (x0, float(main))]])
    out = [clean_loop(q) for q in out if abs(area2(q)) > 2500.0]
    return out or loops


def straight_outline(loops, name=""):
    """1.9: brick ends poking past a gable's slope (or a few bitten out of it) made a ragged edge with
    round bites. A piece whose outline is almost its own convex shape (98% or more - a gable, a plain
    wall) is cut to that clean shape; a gable (by its name) even if raggeder. Holes stay; a wall with a
    doorway up from the bottom edge or a stepped top stays as it is."""
    if not loops:
        return loops
    cls = classify_loops(loops)
    outs = [lp for lp, hole in cls if not hole]
    holes = [lp for lp, hole in cls if hole]
    if len(outs) != 1:
        return loops
    hl = hull2(outs[0])
    if len(hl) < 3:
        return loops
    a_out, a_hull = abs(area2(outs[0])), abs(area2(hl))
    if a_hull <= 0:
        return loops
    r = a_out / a_hull
    if _bridges_a_step(outs[0], hl):
        return loops
    if r >= 0.98 or ('gable' in str(name).lower() and r >= 0.8):
        return [hl] + holes
    return loops


# ---- 2.0: joining pieces that lie flat together (an end wall and the gable on it) into one part
def _raw_plane(r):
    n = main_direction(r['faces'])
    pts = [p for fr in r['faces'] for p in fr['outer']]
    if not pts:
        return n, 0.0, None, None
    ds = sorted(v_dot(p, n) for p in pts)
    lo = tuple(min(p[k] for p in pts) for k in range(3))
    hi = tuple(max(p[k] for p in pts) for k in range(3))
    return n, ds[len(ds) // 2], lo, hi


def can_join(a, b, depth_tol=0.15, gap=0.05):
    """Two pieces lie flat together: facing the same way, in (near enough) the same plane, and
    touching. Returns None if they can, or why not."""
    na, da, la, ha = _raw_plane(a)
    nb, db, lb, hb = _raw_plane(b)
    if la is None or lb is None:
        return "one of them is empty"
    dt = v_dot(na, nb)
    if abs(dt) < 0.98:
        return "they face different ways"
    if dt < 0:
        db = -db
    if abs(da - db) > depth_tol:
        return "they aren't in line (one stands %.0f mm in front of the other)" % (abs(da - db) * 1000.0)
    for k in range(3):
        if la[k] > hb[k] + gap or lb[k] > ha[k] + gap:
            return "they don't touch"
    return None


def join_raw(raw, groups):
    """Each group (a list of piece names) made into one piece, where the pieces lie flat together.
    Returns the new list and notes of any that couldn't be joined."""
    by = {r['name']: r for r in raw}
    used, made, notes = set(), {}, []
    for g in groups:
        mem = [by[n] for n in g if n in by and n not in used]
        if len(mem) < 2:
            continue
        ok = [mem[0]]
        for r in mem[1:]:
            why = None
            for o in ok:
                why = can_join(o, r)
                if why is None:
                    break
            if why is None:
                ok.append(r)
            else:
                notes.append("%s couldn't join %s: %s." % (r['name'], mem[0]['name'], why))
        if len(ok) < 2:
            continue
        j = dict(ok[0])
        j['faces'] = [fr for r in ok for fr in r['faces']]
        whose, k_ = {}, 0                               # which of the joined pieces each face came from
        for r in ok:
            was = r.get('whose') or {}
            for fr in r['faces']:
                whose[id(fr)] = k_ + was.get(id(fr), 0)
            k_ += 1 + max(was.values() or [0])
        j['whose'] = whose
        j['members'] = [m for r in ok for m in (r.get('members') or [r['name']])]
        j['name'] = " + ".join(r['name'] for r in ok)
        j.pop('box_side', None)
        made[ok[0]['name']] = j
        used.update(r['name'] for r in ok[1:])
    out = []
    for r in raw:
        if r['name'] in used:
            continue
        out.append(made.get(r['name'], r))
    return out, notes


def gable_groups(raw, never=()):
    """A gable and the wall it stands on (in line and touching), for joining. A wall named in the
    gable's own name ("Gable on Wall 2") is picked first."""
    import re
    groups = []
    taken = set()
    for g in raw:
        nm = g['name']
        if 'gable' not in nm.lower() or nm in never:
            continue
        best = None
        for w in raw:
            if w is g or 'gable' in w['name'].lower() or w['name'] in never or w['name'] in taken:
                continue
            if can_join(g, w) is not None:
                continue
            m = re.search(r"on (wall \w+)", nm.lower())
            score = 2 if (m and m.group(1) in w['name'].lower()) else 1
            if best is None or score > best[0]:
                best = (score, w)
        if best:
            taken.add(best[1]['name'])
            groups.append([best[1]['name'], nm])
    return groups


def is_ridge(pc):
    nm = str(pc.get('name', '')).lower()
    return 'ridge' in nm and 'slope' not in nm


def ridge_strip(pc, f, opts):
    """The ridge as a plain strip to bend over the top of the roof: its length, a ridge tile's girth
    wide, a scored fold down the middle and the tile joints scored across (sheet mm)."""
    lo, hi = pc['lo'], pc['hi']
    L = max(hi[0] - lo[0], hi[1] - lo[1]) * 1000.0 * f
    girth = float(opts.get('ridge_girth', 450.0)) * f
    n = max(1, int(round(L / max(1e-6, 450.0 * f))))
    cut = [[(0.0, 0.0), (L, 0.0), (L, girth), (0.0, girth)]]
    score = [((0.0, girth / 2.0), (L, girth / 2.0))]
    for k in range(1, n):
        x = L * k / n
        score.append(((x, 0.0), (x, girth)))
    return cut, score


# ---- 2.3: brick joints as single lines ----------------------------------------------------------
def _line_runs(pc, f, skip=()):
    """The edges of the bricks, stones and boards on the face as {(angle, side): {offset: [(from, to)]}}
    in sheet mm. side: which side of the line the brick is on (+1 left of its direction, -1 right,
    0 both - a line across a flat face)."""
    segs = {}
    for i, fc in enumerate(pc['draw']):
        if i in skip or fc['glass']:
            continue
        for k0, lp in enumerate([fc['outer']] + list(fc['holes'])):
            s_ = 1 if area2(lp) > 0 else -1
            if k0:
                s_ = -s_
            n = len(lp)
            for k in range(n):
                a = (lp[k][0] * f, lp[k][1] * f)
                b = (lp[(k + 1) % n][0] * f, lp[(k + 1) % n][1] * f)
                if math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-3:
                    continue
                ka, kb = _q(a), _q(b)
                key = (ka, kb) if ka <= kb else (kb, ka)
                dep = fc['depth']
                old = segs.get(key)
                sd = s_ if ka <= kb else -s_
                pa, pb = (a, b) if ka <= kb else (b, a)
                if old is None or dep > old[3] + 1e-4:
                    segs[key] = (pa, pb, sd, dep)          # the one standing proud is the brick
                elif abs(dep - old[3]) <= 1e-4 and old[2] != sd:
                    segs[key] = (pa, pb, 0, dep)
    runs = {}
    for a, b, sd, _dep in segs.values():
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        if ux < -1e-6 or (abs(ux) <= 1e-6 and uy < 0):
            ux, uy, sd = -ux, -uy, -sd
        ang = int(round(math.degrees(math.atan2(uy, ux)) * 4))
        if ang == -360:
            ang, sd = 360, -sd                              # straight down is straight up
        th = math.radians(ang / 4.0)
        ux, uy = math.cos(th), math.sin(th)
        off = int(round((-(a[0] + b[0]) * uy + (a[1] + b[1]) * ux) * 25))      # its middle, 0.02 mm
        t0, t1 = a[0] * ux + a[1] * uy, b[0] * ux + b[1] * uy
        runs.setdefault((ang, sd), {}).setdefault(off, []).append((min(t0, t1), max(t0, t1)))
    return runs


def _join_spans(spans, gap):
    out = []
    for s0, s1 in sorted(spans):
        if out and s0 <= out[-1][1] + gap:
            out[-1][1] = max(out[-1][1], s1)
        else:
            out.append([s0, s1])
    return out


def _facing_gaps(runs):
    """How wide the gap is between each brick's edge and the edge of the brick facing it (sheet mm)."""
    gaps = []
    for (ang, sd), offs in runs.items():
        if sd != -1:
            continue
        other = runs.get((ang, 1), {})
        ks = sorted(other)
        import bisect
        for o, spans in offs.items():
            i = bisect.bisect_right(ks, o)
            sp = _join_spans(spans, 0.02)
            for k in ks[i:i + 6]:
                if k - o > 50:                              # over 1 mm: not a mortar joint
                    break
                if any(min(a1, b1) - max(a0, b0) > 0.2 for a0, a1 in sp for b0, b1 in other[k]):
                    gaps.append((k - o) / 50.0)
                    break
    return gaps


_JOINT_CACHE = {}


def joint_lines(pc, f, skip=()):
    """(the joint's width, [(angle, offset, from, to, a joint?)]) in sheet mm: the two edges of each
    mortar joint become one line down its middle. The width is None if there are no brick joints."""
    key = (id(pc), round(f, 9), tuple(sorted(skip)))
    if key in _JOINT_CACHE:
        return _JOINT_CACHE[key]
    runs = _line_runs(pc, f, skip)
    gaps = sorted(_facing_gaps(runs))
    j = gaps[len(gaps) // 2] if len(gaps) >= 8 else None
    out = []
    if j is None:
        for (ang, _sd), offs in runs.items():
            for o, spans in offs.items():
                out += [(ang, o / 50.0, a, b, False) for a, b in _join_spans(spans, 0.02)]
    else:
        g = 1.35 * j + 0.03
        lines = {}
        for (ang, sd), offs in runs.items():
            for o, spans in offs.items():
                for a, b in _join_spans(spans, g if sd else 0.02):
                    lines.setdefault((ang, sd), []).append([o / 50.0, a, b, False])
        made = {}
        for (ang, sd), lst in lines.items():
            if sd == 0:
                out += [(ang, o, a, b, False) for o, a, b, _u in lst]
                continue
            if sd != -1:
                continue
            other = sorted(lines.get((ang, 1), []), key=lambda q: q[0])
            import bisect
            ks = [q[0] for q in other]
            for A in lst:
                i = bisect.bisect_right(ks, A[0] + 1e-6)
                while i < len(other) and other[i][0] - A[0] <= g:
                    B = other[i]
                    if min(A[2], B[2]) - max(A[1], B[1]) > 0.15:
                        A[3] = B[3] = True
                        made.setdefault((ang, round((A[0] + B[0]) / 2.0, 2)), []).append(
                            (min(A[1], B[1]) - j / 2.0, max(A[2], B[2]) + j / 2.0))
                    i += 1
        for (ang, sd), lst in lines.items():
            if sd:
                out += [(ang, o, a, b, False) for o, a, b, u in lst if not u]
        for (ang, o), spans in made.items():
            cut_ = j / 2.0 if ang == 0 else 0.0             # a row stops where its last brick does (it went half a joint past)
            out += [(ang, o, a + cut_, b - cut_, True) for a, b in _join_spans(spans, 0.05) if b - a > 2.0 * cut_]
    if len(_JOINT_CACHE) > 200:
        _JOINT_CACHE.clear()
    _JOINT_CACHE[key] = (j, out)
    return j, out


THIN_TIMBER = 1.4       # mm: thinner than this and a brace burns away or snaps


def is_open_frame(pc):
    """4.20: posts, a beam and cross braces with daylight between them (a platform's trestles), not a wall with windows: at
    least two three-cornered gaps, or called a trestle, and a good part of it is gap."""
    if pc is None or abs(pc['n'][2]) > 0.3:
        return False
    if 'open_frame' in pc:
        return pc['open_frame']
    net, tri = 0.0, 0
    for lp, hole in classify_loops(pc['loops']):
        a = abs(area2(lp))
        net += -a if hole else a
        if hole:
            x0, y0, x1, y1 = bounds2([lp])
            q = hull2(lp)
            tri += len(q) == 3 or (len(q) == 4 and a < 0.7 * (x1 - x0) * (y1 - y0))
    gone = 1.0 - net / max(pc['w'] * pc['h'], 1e-9)
    pc['open_frame'] = bool(gone > 0.15 and (tri >= 2 or 'trestle' in str(pc.get('name', '')).lower()))
    return pc['open_frame']


def thinnest(loops):
    """How wide the thinnest timber in an open frame is (mm): the least distance from one gap to the next, or to the outside."""
    best = 1e9
    gaps_ = [i for i, (_lp, hole) in enumerate(classify_loops(loops)) if hole]
    for i in gaps_:
        A = loops[i]
        for j, B in enumerate(loops):
            if i == j:
                continue
            mids = [(A[k - 1][0] + (A[k][0] - A[k - 1][0]) * q, A[k - 1][1] + (A[k][1] - A[k - 1][1]) * q) for k in range(len(A)) for q in (0.3, 0.5, 0.7)]
            for p in mids:                          # along the timbers, not where they run into each other at the corners
                for k in range(len(B)):
                    a, b = B[k - 1], B[k]
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    L2 = dx * dx + dy * dy
                    u = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2)) if L2 > 1e-12 else 0.0
                    best = min(best, math.hypot(p[0] - a[0] - u * dx, p[1] - a[1] - u * dy))
    return best


def stout_frame(loops, least=THIN_TIMBER):
    """An open frame's timbers made at least this wide, into the gaps - it stays the same size round the outside."""
    x0, y0, x1, y1 = bounds2(loops)
    thin = thinnest(loops)
    if thin >= least - 0.05:
        return loops, thin
    fat = grow_shape(loops, (least - thin) / 2.0)
    m = 50.0
    edge = [[(x0 - m, y0 - m), (x1 + m, y0 - m), (x1 + m, y0), (x0 - m, y0)], [(x0 - m, y1), (x1 + m, y1), (x1 + m, y1 + m), (x0 - m, y1 + m)],
            [(x0 - m, y0 - m), (x0, y0 - m), (x0, y1 + m), (x0 - m, y1 + m)], [(x1, y0 - m), (x1 + m, y0 - m), (x1 + m, y1 + m), (x1, y1 + m)]]
    fat = cut_out(fat, edge)
    fat = [clean_loop(lp) for lp in fat if abs(area2(lp)) > 0.3]
    return (fat or loops), thin


def off_the_edges(segs, loops, near=0.3, slant=0.75):
    """4.20: the bits of scored line that run right beside a cut (closer beside a slope, where a gable's edge brick goes)."""
    edges = []
    for lp in loops:
        for k in range(len(lp)):
            a, b = lp[k - 1], lp[k]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L > 0.4:
                d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
                edges.append((a, d, L, slant if min(abs(d[0]), abs(d[1])) > 0.1 and L > 8.0 else near))
    out = []
    for p, q in segs:
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        if L < 1e-6:
            continue
        d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        gone = []
        for a, e, le, lim in edges:
            if abs(d[0] * e[1] - d[1] * e[0]) > 0.035:
                continue
            v = (p[0] - a[0], p[1] - a[1])
            w = (q[0] - a[0], q[1] - a[1])
            if min(abs(v[0] * e[1] - v[1] * e[0]), abs(w[0] * e[1] - w[1] * e[0])) > lim:
                continue
            u = sorted((d[0] * (a[0] - p[0]) + d[1] * (a[1] - p[1]), d[0] * (a[0] + e[0] * le - p[0]) + d[1] * (a[1] + e[1] * le - p[1])))
            mid = (max(0.0, u[0]) + min(L, u[1])) / 2.0
            m = (p[0] + d[0] * mid - a[0], p[1] + d[1] * mid - a[1])
            if min(L, u[1]) - max(0.0, u[0]) > 0.02 and abs(m[0] * e[1] - m[1] * e[0]) <= lim:
                gone.append((max(0.0, u[0]), min(L, u[1])))
        at = 0.0
        for g0, g1 in _join_spans(sorted(gone), 0.05) + [(L, L)]:
            if g0 - at > (0.3 if gone else 0.0):
                out.append(((p[0] + d[0] * at, p[1] + d[1] * at), (p[0] + d[0] * g0, p[1] + d[1] * g0)))
            at = max(at, g1)
    return out


def seam_spans(pc, f):
    """4.19: where joined pieces touch, flush with each other: {(angle, offset): [(from, to)]} in sheet mm. It's one board
    now, so nothing's scored there."""
    whose = (pc.get('raw') or {}).get('whose')
    if not whose:
        return []
    if 'seams' not in pc:
        pc['seams'] = {}
    key = round(f, 9)
    if key in pc['seams']:
        return pc['seams'][key]
    by = {}
    for i, fc in enumerate(pc['draw']):
        by.setdefault(whose.get(id(fc['rec']), 0), set()).add(i)
    every = set(range(len(pc['draw'])))
    runs = {m: _line_runs(pc, f, every - ids) for m, ids in by.items()}
    out = []
    for m, rm in runs.items():
        for (ang, sd), offs in rm.items():
            if sd != 1:
                continue
            for m2, rn in runs.items():
                if m2 == m:
                    continue
                there = rn.get((ang, -1)) or {}
                for o, spans in offs.items():
                    for o2 in range(o - 2, o + 3):
                        if o2 in there:
                            A, B = _join_spans(list(spans), 0.3), _join_spans(list(there[o2]), 0.3)
                            out += [(ang, (o + o2) / 100.0, max(a[0], b[0]), min(a[1], b[1])) for a in A for b in B
                                    if min(a[1], b[1]) - max(a[0], b[0]) > 0.05]
    pc['seams'][key] = out
    return out


def off_the_seams(segs, seams, near=0.05):
    """The lines without the bits that run along a seam."""
    if not seams:
        return segs
    out = []
    for a, b in segs:
        bits = [(0.0, 1.0)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        for ang, o, s0, s1 in seams:
            th = math.radians(ang / 4.0)
            ux, uy = math.cos(th), math.sin(th)
            if abs(-a[0] * uy + a[1] * ux - o) > near or abs(-b[0] * uy + b[1] * ux - o) > near or L < 1e-6:
                continue
            ta, tb = a[0] * ux + a[1] * uy, b[0] * ux + b[1] * uy
            if abs(tb - ta) < 0.5 * L:
                continue
            u0, u1 = sorted(((s0 - 0.1 - ta) / (tb - ta), (s1 + 0.1 - ta) / (tb - ta)))
            bits = [q for p in bits for q in ((p[0], min(p[1], u0)), (max(p[0], u1), p[1])) if q[1] - q[0] > 1e-6]
        out += [((a[0] + dx * p, a[1] + dy * p), (a[0] + dx * q, a[1] + dy * q)) for p, q in bits if (q - p) * L > 0.1]
    return out


def hidden_walls(pc):
    """The plain wall faces with bricks laid all over them: their edges aren't seen, so they're not scored."""
    if 'behind' in pc:
        return pc['behind']
    info = [(abs(area2(fc['outer'])), fc['depth'], bounds2([fc['outer']])) for fc in pc['draw']]
    flat = sorted(q[0] for q in info)
    out = set()
    if len(flat) >= 30:
        mid = flat[len(flat) // 2]
        for i, (a, d, (x0, y0, x1, y1)) in enumerate(info):
            if a < 25.0 * mid or pc['draw'][i]['glass']:
                continue
            on = [q[0] for q in info if q[1] > d + 5e-4 and q[0] < 12.0 * mid and x0 - 1 <= (q[2][0] + q[2][2]) / 2.0 <= x1 + 1
                  and y0 - 1 <= (q[2][1] + q[2][3]) / 2.0 <= y1 + 1]
            net = a - sum(abs(area2(h)) for h in pc['draw'][i]['holes'])
            if len(on) >= 12 and sum(on) > 0.45 * max(net, 1.0):
                out.add(i)
    pc['behind'] = out
    return out


def piece_lines(pc, f, skip, opts):
    """The lines to score on a piece. With 'mortar': each brick joint is one line (a long row that needs
    to be wider than the laser burns is two, close together); else a line round everything."""
    small, seams = float(opts.get('min_line', 0.3)), seam_spans(pc, f)
    skip = tuple(set(skip) | hidden_walls(pc))
    if not opts.get('mortar', True):
        return off_the_seams(detail_segments(pc, f, skip, small), seams)
    j, lines = joint_lines(pc, f, skip)
    if j is None:
        return off_the_seams(detail_segments(pc, f, skip, small), seams)
    wide = (j - float(opts.get('burn', 0.23))) / 2.0
    out, row = [], []                                   # a row of mortar on the seam is a real one: that stays
    for ang, o, a, b, joint in lines:
        if b - a < small:
            continue
        th = math.radians(ang / 4.0)
        ux, uy = math.cos(th), math.sin(th)
        for o2 in ((o - wide, o + wide) if joint and wide > 0.02 and b - a >= 4.0 else (o,)):
            px, py = -uy * o2, ux * o2
            (row if joint else out).append(((px + ux * a, py + uy * a), (px + ux * b, py + uy * b)))
    return off_the_seams(out, seams) + row


# ---- 2.4: corner stones -------------------------------------------------------------------------
def course_rows(pc, e, f):
    """How high each brick row's joint is up this upright edge (sheet mm from its bottom), or None."""
    j, lines = joint_lines(pc, f)
    if j is None:
        return None
    y0 = min(e['a'][1], e['b'][1]) * f
    y1 = max(e['a'][1], e['b'][1]) * f
    tot = {}
    for ang, o, a, b, joint in lines:
        if joint and ang == 0 and y0 + 0.3 < o < y1 - 0.3:
            tot[round(o - y0, 2)] = tot.get(round(o - y0, 2), 0.0) + b - a
    if len(tot) < 3:
        return None
    big = max(tot.values())
    rows = []
    for y in sorted(tot):
        if tot[y] >= 0.25 * big and (not rows or y - rows[-1] > j):
            rows.append(y)
    return rows if len(rows) >= 3 else None


def course_bounds(rows, span, want):
    """Finger edges (sheet mm from the bottom) at brick joints, each finger at least 'want' high."""
    if rows == [0.0]:
        n = max(3, int(span / max(want, 4.0)))
        return [span * q / n for q in range(n + 1)]
    gaps = sorted(b - a for a, b in zip(rows, rows[1:]))
    p = gaps[len(gaps) // 2]
    if p <= 0:
        return None
    m = max(1, int(math.ceil(want / p - 0.05)))
    out = [0.0] + [y for y in rows[m - 1::m] if y < span - 0.6 * m * p] + [span]
    return out if len(out) >= 4 else None


def brick_bounds(rows, span, f, m=1):
    """4.11: tooth edges (sheet mm from the bottom), one for every m rows of bricks right up the corner. Rows the model
    doesn't show there (behind a sill, no bricks drawn) are put in at the same spacing."""
    p = 75.0 * f                                            # a brick and its joint
    if rows and len(rows) >= 3:
        gaps = sorted(b - a for a, b in zip(rows, rows[1:]))
        p = gaps[len(gaps) // 2]
    else:
        rows = [p]
    if p <= 0.05:
        return None
    all_ = [rows[0]]
    for y in rows[1:]:
        k = max(1, int(round((y - all_[-1]) / p)))
        all_ += [all_[-1] + (y - all_[-1]) * q / k for q in range(1, k + 1)]
    while all_[0] > 1.4 * p:
        all_.insert(0, all_[0] - p)
    while all_[-1] < span - 1.4 * p:
        all_.append(all_[-1] + p)
    out = [0.0] + [y for y in all_[max(1, int(m)) - 1::max(1, int(m))] if 0.4 * p < y < span - 0.4 * p] + [span]
    return out if len(out) >= 4 else None


def _end_bricks(pc, e, f, fingers):
    """How far in from this edge the first upright joint is in each row that's cut, all told: small when it's the
    half bricks that are cut away, so the next wall's end takes a half brick's place."""
    j, lines = joint_lines(pc, f)
    if j is None:
        return 0.0
    ex, y0, right = e['a'][0] * f, min(e['a'][1], e['b'][1]) * f, e['out'][0] > 0
    down = e['a'][1] > e['b'][1]
    L, tot = abs(e['b'][1] - e['a'][1]) * f, 0.0
    ups = [(((ex + o) if right else (-o - ex)), a, b) for ang, o, a, b, joint in lines if joint and ang == 360]
    for u0, u1, cut in fingers:
        if cut:
            y = y0 + (L - (u0 + u1) / 2.0 if down else (u0 + u1) / 2.0)
            near = [v for v, a, b in ups if a <= y <= b and 0.2 < v < 400.0 * f]
            tot += min(near) if near else 200.0 * f
    return tot


def _less_box(segs, a, d, o, u0, u1, v1):
    """The lines with the part inside a corner stone taken off: u along the edge from a, v in from it."""
    out = []
    for p, q in segs:
        t0, t1 = 0.0, 1.0
        pu = (p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]
        pv = -((p[0] - a[0]) * o[0] + (p[1] - a[1]) * o[1])
        qu = (q[0] - a[0]) * d[0] + (q[1] - a[1]) * d[1]
        qv = -((q[0] - a[0]) * o[0] + (q[1] - a[1]) * o[1])
        for c0, c1, lo, hi in ((pu, qu, u0 + 0.02, u1 - 0.02), (pv, qv, -1.0, v1)):
            dc = c1 - c0
            if abs(dc) < 1e-9:
                if not lo < c0 < hi:
                    t0, t1 = 1.0, 0.0
                continue
            x, y = sorted(((lo - c0) / dc, (hi - c0) / dc))
            t0, t1 = max(t0, x), min(t1, y)
        if t1 <= t0:
            out.append((p, q))
            continue
        at = lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        if t0 > 1e-6:
            out.append((p, at(t0)))
        if t1 < 1 - 1e-6:
            out.append((at(t1), q))
    return [(p, q) for p, q in out if math.hypot(q[0] - p[0], q[1] - p[1]) > 0.25]


def corner_stones(segs, edges, f, t):
    """Each finger of a corner joint drawn as a stone block: its face is the long side here, and its
    end shows as the short side round the corner - so the tab's end looks meant."""
    ql = 1.75 * t
    for e, fingers in edges:
        a = (e['a'][0] * f, e['a'][1] * f)
        b = (e['b'][0] * f, e['b'][1] * f)
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        o = e['out']
        at = lambda u, v: (a[0] + d[0] * u - o[0] * v, a[1] + d[1] * u - o[1] * v)
        for u0, u1, cut in fingers:
            if cut or u1 - u0 > 4.0 * ql:                   # a long plain stretch isn't a stone
                continue
            segs = _less_box(segs, a, d, o, u0, u1, ql)
            near = []
            for p, q in segs:                               # no sliver of brick beside a stone
                vs = [-((r[0] - a[0]) * o[0] + (r[1] - a[1]) * o[1]) for r in (p, q)]
                um = ((p[0] + q[0]) / 2 - a[0]) * d[0] + ((p[1] + q[1]) / 2 - a[1]) * d[1]
                if abs(vs[0] - vs[1]) < 0.05 and ql - 0.05 < vs[0] < ql + 0.28 * t and u0 < um < u1:
                    continue
                near.append((p, q))
            segs = near
            segs += [(at(u0, ql), at(u1, ql)), (at(u0, 0.0), at(u0, ql)), (at(u1, 0.0), at(u1, ql))]
    return segs


# ---- 2.4: a base the walls drop into --------------------------------------------------------------
def cut_out(loops, shapes):
    """The piece with some shapes cut out of it (slots; a notch where they run off its edge)."""
    S = 1000.0
    path = _qt_path(loops, S)
    for sh in shapes:
        path = path.subtracted(_qt_path([sh], S))
    return _qt_loops(path.simplified(), S)


def _flat_xy(pc, P, f):
    """A point in the model (metres) on this piece's paper, in sheet mm."""
    return ((v_dot(P, pc['u']) * 1000.0 - pc['shift'][0]) * f, (v_dot(P, pc['v']) * 1000.0 - pc['shift'][1]) * f)


def small_number(text, cx, cy, h):
    """A number's lines centred on a spot (sheet mm, y up). Small ones are drawn wider, so the burn doesn't fill them in."""
    segs, w = number_lines(text, 0.0, 0.0, h)
    k = max(1.0, 1.1 / (0.55 * h))
    return [((cx + (a[0] - w / 2.0) * k, cy + a[1] - h / 2.0), (cx + (b[0] - w / 2.0) * k, cy + b[1] - h / 2.0)) for a, b in segs], w * k


def slot_numbers(spots, cut, h=2.5):
    """The walls' numbers by their slots, on the side that ends up inside the building. spots: (number, the slot's middle,
    a bit further in)."""
    out = []
    for no, (x, y), (x2, y2), wide in spots:
        dx, dy = x2 - x, y2 - y
        L = math.hypot(dx, dy) or 1.0
        dx, dy = dx / L, dy / L
        _s, w = number_lines(no, 0.0, 0.0, h)
        far = wide / 2.0 + 1.2 + abs(dx) * w / 2.0 + abs(dy) * h / 2.0
        cx, cy = x + dx * far, y + dy * far
        if all(inside_outline((cx + a * (w / 2.0 + 0.4), cy + b * (h / 2.0 + 0.4)), cut) for a in (-1, 0, 1) for b in (-1, 0, 1)):
            out += small_number(no, cx, cy, h)[0]
    return out


def base_plate(pieces, use, choices, f, t, w_slot, slack, opts, replace, take_out, tabbed, marks=None):
    """Tabs along the bottom of the walls (put into 'replace') and the base with slots for them - or
    the slots go in the model's own base, if it has one under all the walls. Returns the base or None."""
    walls = []
    for i in use:
        pc = pieces[i]
        if choices.get(i, {}).get('kind', 'main') != 'main' or abs(pc['n'][2]) > 0.3 or is_3d(pc) or is_leaf(pc) or is_ridge(pc) or is_open_frame(pc) \
                or (pc.get('raw') or {}).get('box_side'):
            continue
        walls.append(i)
    low_ = [pieces[i]['lo'][2] for i in use if is_open_frame(pieces[i])]
    walls = [i for i in walls if not low_ or pieces[i]['lo'][2] < min(low_) + 0.05]      # not a beam up in the air
    if len(walls) < 2:
        return None
    gz = min(pieces[i]['shift'][1] / 1000.0 for i in walls)      # their bottom edges, not a step below them
    slots, foot, tabs, spots, on_tab = [], [], [], [], []
    longest = (0.0, (1.0, 0.0))
    for i in walls:
        pc = pieces[i]
        bd = piece_base_depth(pc)
        if bd is None:
            continue
        ends = set(k for pair in replace[i] for k in pair)
        for e in pc['edges']:
            if e['out'][1] > -0.95:
                continue

            def at3(p, dep):
                x, y = (p[0] + pc['shift'][0]) / 1000.0, (p[1] + pc['shift'][1]) / 1000.0
                return v_add(v_add(v_mul(pc['u'], x), v_mul(pc['v'], y)), v_mul(pc['n'], dep))
            A, B = at3(e['a'], bd), at3(e['b'], bd)
            if abs(A[2] - gz) > 0.04 or abs(B[2] - gz) > 0.04:
                continue
            L = e['len'] * f
            for P in (A, B):
                for q in (0.0, t):
                    X = v_sub(v_mul(P, 1000.0 * f), v_mul(pc['n'], q))
                    foot.append((X[0], X[1]))
            if L > longest[0]:
                longest = (L, (pc['u'][0], pc['u'][1]))
            ka, kb = _q(e['a'], 1000.0), _q(e['b'], 1000.0)
            c0 = t + 1.0 if ka in ends else 1.5
            c1 = t + 1.0 if kb in ends else 1.5
            room = L - c0 - c1
            if room < 4.0:
                continue
            if L < 28.0:
                w = max(4.0, min(12.0, 0.4 * room))
                mids = [(c0 + L - c1) / 2.0]
            else:
                w = max(5.0, min(14.0, 0.2 * room))
                mids = [c0 + room * q for q in ((0.2, 0.8) if L < 130 else (0.15, 0.5, 0.85))]
            a = (e['a'][0] * f, e['a'][1] * f)
            d = ((e['b'][0] - e['a'][0]) / e['len'], (e['b'][1] - e['a'][1]) / e['len'])
            o = e['out']
            pt = lambda u, v: (a[0] + d[0] * u + o[0] * v, a[1] + d[1] * u + o[1] * v)
            path = [] if ka in ends else [pt(0.0, 0.0)]
            for m in mids:
                path += [pt(m - w / 2, 0.0), pt(m - w / 2, t), pt(m + w / 2, t), pt(m + w / 2, 0.0)]
                D = v_sub(B, A)
                q = []
                for u, v in ((m - w / 2 - slack / 2, 0), (m + w / 2 + slack / 2, 0), (m + w / 2 + slack / 2, 1),
                             (m - w / 2 - slack / 2, 1)):
                    P = v_mul(v_add(A, v_mul(D, u / L)), 1000.0 * f)
                    P = v_sub(P, v_mul(pc['n'], t / 2.0 + (w_slot / 2.0 if v else -w_slot / 2.0)))
                    q.append((P[0], P[1]))
                slots.append(q)
                P = v_sub(v_mul(v_add(A, v_mul(D, m / L)), 1000.0 * f), v_mul(pc['n'], t / 2.0))
                Q = v_sub(P, v_mul(pc['n'], 10.0))          # that way is into the building
                spots.append((str(i + 1), (P[0], P[1]), (Q[0], Q[1]), w_slot))
                c_ = pt(m, t / 2.0)
                on_tab.append((i, small_number(str(i + 1), c_[0], c_[1], min(2.5, t - 0.6)), w))
            if kb not in ends:
                path.append(pt(L, 0.0))
            tabs.append((i, (ka, kb), path))
    if len(slots) < 2:
        return None
    def tab_marks():
        if marks is not None and t >= 1.4:
            for k, (segs, wd), w in on_tab:
                if wd <= w - 0.8:
                    marks.setdefault(k, []).extend(segs)
    # the model's own base, if it's under every wall
    for i in use:
        pc = pieces[i]
        if abs(pc['n'][2]) < 0.9 or abs(pc['hi'][2] - gz) > 0.06 or choices.get(i, {}).get('kind', 'main') != 'main':
            continue
        flat = [[_flat_xy(pc, (x / 1000.0 / f, y / 1000.0 / f, 0.0), f) for x, y in q] for q in slots]
        loops = [[(x * f, y * f) for x, y in lp] for lp in pc['loops']]
        big = grow_shape(loops, -1.0)
        if big and all(inside_outline(p, big) for q in flat for p in q):
            take_out[i] += flat
            tabbed.update(k for k, _k, _p in tabs)
            for k, key, path in tabs:
                replace[k][key] = path
            tab_marks()
            if marks is not None:
                xy = lambda p: _flat_xy(pc, (p[0] / 1000.0 / f, p[1] / 1000.0 / f, 0.0), f)
                marks.setdefault(i, []).extend(slot_numbers([(no, xy(a), xy(b), q) for no, a, b, q in spots], cut_out(loops, flat)))
            return None
    c, s = longest[1]
    h = math.hypot(c, s) or 1.0
    c, s = c / h, s / h
    turn = lambda p: (p[0] * c + p[1] * s, -p[0] * s + p[1] * c)
    ft = [turn(p) for p in foot]
    m = max(0.0, float(opts.get('base_edge', 6.0)))
    x0, y0 = min(p[0] for p in ft) - m, min(p[1] for p in ft) - m
    x1, y1 = max(p[0] for p in ft) + m, max(p[1] for p in ft) + m
    cut = cut_out([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], [[turn(p) for p in q] for q in slots])
    for k, key, path in tabs:
        replace[k][key] = path
        tabbed.add(k)
    tab_marks()
    return {'name': "Base - the walls' tabs drop into it", 'kind': 'main', 'cut': cut,
            'score': slot_numbers([(no, turn(a), turn(b), q) for no, a, b, q in spots], cut) if marks is not None else [], 'piece': -1,
            'what': 'base'}


# ---- 2.4: chimneys in layers ------------------------------------------------------------------------
def in_bits(loops):
    """How many separate bits a piece falls into when it's cut out."""
    return sum(1 for lp, hole in classify_loops(loops) if not hole)


def chimney_layers(pieces, use, choices, f, t, w_slot, slack, opts, take_out):
    """Each chimney stack that stands on a roof as layers glued side by side, cut to sit on the roof, the
    middle one with a tongue that drops through a slot in it (the slots go into take_out)."""
    stacks = {}
    for i, pc in enumerate(pieces):
        r = pc.get('raw') or {}
        if r.get('box_side') and 'chimney' in pc['name'].lower():
            stacks.setdefault((tuple(round(q, 3) for q in r['box_centre'])), []).append(i)
    roofs = []
    for i in range(len(pieces)):                            # every slope, cut now or not: it sits on them all
        pc = pieces[i]
        if pc is None:
            continue
        if 0.2 < abs(pc['n'][2]) < 0.97 and pc['n'][2] > 0 and choices.get(i, {}).get('kind', 'main') == 'main':
            bd = piece_base_depth(pc)
            if bd is not None:
                # it rests on the walls, so in thicker wood than the model its top is higher
                deep_ = float(pc.get('thick') or 0.0)
                roofs.append((i, pc, bd - deep_ + t / 1000.0 / f if deep_ > 1e-4 else bd))
    out = []
    K = 1000.0 * f
    for _c, ids in stacks.items():
        n_out = len(out)
        if any(i in use for i in ids):
            continue                                        # you ticked its sides: they're cut as sides
        lo = tuple(min(pieces[i]['lo'][k] for i in ids) for k in range(3))
        hi = tuple(max(pieces[i]['hi'][k] for i in ids) for k in range(3))
        under = [q for q in roofs if all(q[1]['lo'][k] < hi[k] and q[1]['hi'][k] > lo[k] for k in range(3))]
        if not under:
            continue
        n0 = under[0][1]['n']
        hl = math.hypot(n0[0], n0[1])
        H = (n0[0] / hl, n0[1] / hl, 0.0)                    # down the slope
        G = (-H[1], H[0], 0.0)                               # along the ridge
        under = [q for q in under if abs(v_dot(q[1]['n'], G)) < 0.02]
        sides = [i for i in ids if abs(v_dot(pieces[i]['n'], G)) > 0.98]
        ends = [i for i in ids if abs(v_dot(pieces[i]['n'], H)) > 0.98]
        if not under or not sides or not ends:
            continue                                        # it stands skew to the roof
        ep = pieces[ends[0]]
        gs = [v_dot(p, G) for fr in ep['raw']['faces'] for p in fr['outer']]
        deep = (max(gs) - min(gs)) * K
        gc = (max(gs) + min(gs)) / 2.0
        N = max(1, int(round(deep / t)))
        planes = [(v_dot(pc['n'], H), pc['n'][2], bd) for _i, pc, bd in under]

        def roof_z(h):                                      # the roof's surface, h down the slope (metres)
            return min((bd - nh * h) / nz for nh, nz, bd in planes)
        first = min(sides, key=lambda i: v_dot(pieces[i]['n'], G))
        last = max(sides, key=lambda i: v_dot(pieces[i]['n'], G))
        hs = [v_dot(to_world(pieces[first], p), H) for lp in pieces[first]['loops'] for p in lp]
        h0, h1 = min(hs), max(hs)
        mids = [h0, h1]
        for a in range(len(planes)):
            for b in range(a):
                (na, za, da), (nb, zb, db) = planes[a], planes[b]
                den = na * zb - nb * za
                if abs(den) > 1e-9:
                    x = (da * zb - db * za) / den
                    if h0 < x < h1:
                        mids.append(x)
        mids.sort()
        hc = (h0 + h1) / 2.0
        steep = max(abs(q[0]) for q in planes)
        half = min(0.25 * (h1 - h0) * K, 0.5 * (h1 - h0) * K - t * steep - 0.4)
        tongue = half >= 1.0 and N >= 1
        mid = N // 2
        depth_z = 0.0
        if tongue:
            hw = half / K
            depth_z = min(roof_z(hc - hw), roof_z(hc + hw), roof_z(hc)) - (t / min(q[1] for q in planes) + 2.5) / K
        for k in range(N):
            pc = pieces[last if k == N - 1 and N > 1 else first]
            xy = lambda h, z: _flat_xy(pc, (H[0] * h + G[0] * gc, H[1] * h + G[1] * gc, z), f)
            shape = [[(x * f, y * f) for x, y in lp] for lp in _outer_ccw(pc['loops'])[0]]
            far = h1 - h0 + 1.0
            low = [xy(h0 - far, -1e3)] + [xy(h, roof_z(h)) for h in [h0 - far] + mids + [h1 + far]] + [xy(h1 + far, -1e3)]
            shape = cut_out(shape, [low])
            shape = [lp for lp in shape if abs(area2(lp)) > 1.0]
            if not shape:
                del out[n_out:]
                break
            if tongue and k == mid:
                top = min(roof_z(hc - hw), roof_z(hc + hw), roof_z(hc)) + 1.0 / K
                peg = [xy(hc - hw, depth_z), xy(hc + hw, depth_z), xy(hc + hw, top), xy(hc - hw, top)]
                # up into the layer, following the roof
                peg2 = [xy(h_, z_) for h_, z_ in ((hc - hw, depth_z), (hc + hw, depth_z), (hc + hw, roof_z(hc + hw) + 1.0 / K),
                                                  (hc, roof_z(hc) + 1.0 / K), (hc - hw, roof_z(hc - hw) + 1.0 / K))]
                shape = union_shapes([(max(shape, key=lambda q: abs(area2(q))), []), (peg, []), (peg2, [])])
            what = "with the tongue - goes in the middle" if tongue and k == mid and N > 1 else "layer %d" % (k + 1)
            out.append({'name': "Chimney - %s (of %d, glued side by side)" % (what, N), 'kind': 'main', 'cut': shape,
                        'score': piece_lines(pc, f, (), opts) if k in (0, N - 1) else [], 'piece': first, 'what': 'stack'})
        else:
            if any(in_bits(q['cut']) > 1 for q in out[n_out:]):
                del out[n_out:]                             # the wood's too thick for it at this scale
                continue
            if tongue:
                g0 = gc + (mid + 0.5 - N / 2.0) * t / K
                gw = w_slot / 2.0 / K
                for i, pc, bd in under:
                    nh, nz = v_dot(pc['n'], H), pc['n'][2]
                    a, b = hc - hw - (slack / 2.0) / K, hc + hw + (slack / 2.0) / K
                    if nh > 0:
                        b += t * nh / K
                    else:
                        a += t * nh / K
                    take_out[i].append([_flat_xy(pc, (H[0] * h + G[0] * g, H[1] * h + G[1] * g, (bd - nh * h) / nz), f)
                                        for h, g in ((a, g0 - gw), (b, g0 - gw), (b, g0 + gw), (a, g0 + gw))])
    return out


def _above(a, b, y=0.02):
    """The part of a line above the wall's bottom edge."""
    if a[1] >= y and b[1] >= y:
        return a, b
    if a[1] < y and b[1] < y:
        return None
    t = (y - a[1]) / (b[1] - a[1])
    m = (a[0] + (b[0] - a[0]) * t, y)
    return (m, b) if a[1] < y else (a, m)


def _same_box(lp, f, box, tol=2.0):
    x0, y0, x1, y1 = bounds2([[(x * f, y * f) for x, y in lp]])
    return all(abs(a - b) <= tol for a, b in zip((x0, y0, x1, y1), box))


def doorway_gaps(pc, f):
    """4.15: doorways that go right down to the ground, so they're gaps in the wall's bottom edge and not holes in it (sheet mm)."""
    if abs(pc['n'][2]) > 0.3:
        return []
    outs = [[(x * f, y * f) for x, y in lp] for lp in _outer_ccw(pc['loops'])[0]]
    if not outs:
        return []
    x0, _y0, x1, y1 = bounds2(outs)
    left = cut_out([[(x0, 0.0), (x1, 0.0), (x1, y1), (x0, y1)]], outs)
    got = []
    for lp, hole in classify_loops(left):
        a, b, c, d = bounds2([lp])
        if not hole and b < 0.05 and a > x0 + 0.5 and c < x1 - 0.5 and d < y1 - 0.5 and c - a > 1.0 and d - b > 1.0:
            got.append(lp)
    return got


def is_doorway(lp, pc, leaves=()):
    """Is this hole a doorway (real mm)? It has a door in it, or it's near the ground and the height of a door. A step or
    a sill under it is allowed for."""
    x0, y0, x1, y1 = bounds2([lp])
    if any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in leaves):
        return True
    up = y0 - bounds2(pc['loops'])[1]
    return y1 - y0 >= 1500.0 and (up <= 50.0 or (up <= 700.0 and x1 - x0 <= 1500.0))


def add_lines(score, more, near=0.15):
    """More lines to score, leaving out what's drawn already (or near enough), so nothing's burnt twice."""
    grid = {}

    def put(a, b):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.5))
        for k in range(n + 1):
            grid.setdefault((int((a[0] + (b[0] - a[0]) * k / n) // 1.0), int((a[1] + (b[1] - a[1]) * k / n) // 1.0)), set()).add((a, b))
    for a, b in score:
        put(a, b)
    out = list(score)
    for a, b in more:
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 0.05:
            continue
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        n, run, new = max(1, int(math.ceil(L / 0.4))), None, []
        for k in range(n):
            m = (a[0] + ux * L * (k + 0.5) / n, a[1] + uy * L * (k + 0.5) / n)
            gx, gy = int(m[0] // 1.0), int(m[1] // 1.0)
            there = False
            for c, d in (q for i in (-1, 0, 1) for j in (-1, 0, 1) for q in grid.get((gx + i, gy + j), ())):
                l2 = math.hypot(d[0] - c[0], d[1] - c[1]) or 1.0
                vx, vy = (d[0] - c[0]) / l2, (d[1] - c[1]) / l2
                u = (m[0] - c[0]) * vx + (m[1] - c[1]) * vy
                if abs(ux * vx + uy * vy) > 0.97 and -0.05 <= u <= l2 + 0.05 and abs((m[0] - c[0]) * vy - (m[1] - c[1]) * vx) < near:
                    there = True
                    break
            if there:
                run = None
            elif run is None:
                run = [k, k + 1]
                new.append(run)
            else:
                run[1] = k + 1
        for k0, k1 in new:
            p, q = [(a[0] + ux * L * k / n, a[1] + uy * L * k / n) for k in (k0, k1)]
            out.append((p, q))
            put(p, q)
    return out


def doors_in_doorways(pieces, use, choices, f, gaps=None):
    """2.5: each door that's a piece of its own and fills a doorway in a wall: the wood that drops out of
    the doorway is the door, so its panels are scored there and it needs no wood of its own.
    -> ({wall: [(door, lines)]}, the doors done)."""
    out, done = {}, set()
    for j in use:
        d = pieces[j]
        if not is_leaf(d) or choices.get(j, {}).get('kind', 'main') != 'main':
            continue
        for i in use:
            w = pieces[i]
            if i == j or is_leaf(w) or abs(v_dot(w['n'], d['n'])) < 0.98 or not (w.get('openings') or (gaps or {}).get(i)):
                continue
            # the door's outline on the wall's paper
            on = lambda p: _flat_xy(w, to_world(d, p), f)
            pts = [on(p) for lp in d['loops'] for p in lp]
            bx = bounds2([pts])
            if abs(v_dot(v_mul(v_add(d['lo'], d['hi']), 0.5), w['n']) - w['dmid']) > 0.6:
                continue
            for lp in list(w['openings']) + [[(x / f, y / f) for x, y in q] for q in (gaps or {}).get(i, [])]:
                x0, y0, x1, y1 = bounds2([[(x * f, y * f) for x, y in lp]])
                ox = min(x1, bx[2]) - max(x0, bx[0])
                oy = min(y1, bx[3]) - max(y0, bx[1])
                if ox <= 0 or oy <= 0 or ox * oy < 0.75 * (x1 - x0) * (y1 - y0) or \
                        ox * oy < 0.6 * (bx[2] - bx[0]) * (bx[3] - bx[1]):
                    continue
                hole = [(x * f, y * f) for x, y in lp]
                small = grow_shape([hole if area2(hole) > 0 else hole[::-1]], -0.25)
                segs = []
                for fc in d['draw']:
                    if fc['shade'] < 0.5:
                        continue
                    for q in [fc['outer']] + list(fc['holes']):
                        for k in range(len(q)):
                            segs.append((on(q[k]), on(q[(k + 1) % len(q)])))
                uniq = {}
                for a, b in segs:
                    if math.hypot(a[0] - b[0], a[1] - b[1]) >= 0.3:
                        uniq[tuple(sorted((_q(a, 20.0), _q(b, 20.0))))] = (a, b)
                segs = clip_segments(list(uniq.values()), small, keep_off=0.0) if small else []
                out.setdefault(i, []).append((j, segs))
                done.add(j)
                break
            if j in done:
                break
    return out, done


def between_frames(pieces, use, f, t, replace):
    """4.20: a cross beam goes between two open frames. In wood thicker (or thinner) than the frames are in the model, its
    ends move by the difference, so it still fits."""
    fr = [i for i in use if is_open_frame(pieces[i])]
    for j in use:
        pj = pieces[j]
        if j in fr or not fr or abs(pj['n'][2]) > 0.3:
            continue
        for e in pj['edges']:
            if abs(e['out'][0]) < 0.99:
                continue
            m = to_world(pj, ((e['a'][0] + e['b'][0]) / 2.0, (e['a'][1] + e['b'][1]) / 2.0))
            for i in fr:
                pi = pieces[i]
                if abs(v_dot(pi['n'], pj['n'])) > 0.2:
                    continue
                x, y = _flat_xy(pi, m, 1.0)
                back = [v_dot(p, pi['n']) for p in (pi['lo'], pi['hi'])]
                end = v_dot(m, pi['n'])
                if not (-20.0 < x < pi['w'] + 20.0 and -20.0 < y < pi['h'] + 20.0) or abs(end - min(back)) > 0.01:
                    continue
                over = t - pi['thick'] * 1000.0 * f
                if -t < over < 0.4 * e_len(pj) * f:
                    replace[j][(_q(e['a'], 1000.0), _q(e['b'], 1000.0))] = edge_path(pj, e, f, 'overlap', over)
                break


def e_len(pc):
    return pc['w']


def between_walls(pieces, use, choices, f, t, replace):
    """2.5: an inside wall runs up to the back of the outside walls. In thicker wood than the model's
    walls those backs are further in, so its ends are cut back to fit between them."""
    n_done = 0
    up = [i for i in use if abs(pieces[i]['n'][2]) < 0.2 and not is_leaf(pieces[i]) and not is_3d(pieces[i])
          and choices.get(i, {}).get('kind', 'main') == 'main' and not (pieces[i].get('raw') or {}).get('box_side')]
    for j in up:
        pj = pieces[j]
        for e in pj['edges']:
            if abs(e['out'][0]) < 0.99 or e['len'] < 500.0:
                continue
            key = (_q(e['a'], 1000.0), _q(e['b'], 1000.0))
            if key in replace[j]:
                continue
            m = to_world(pj, ((e['a'][0] + e['b'][0]) / 2.0, (e['a'][1] + e['b'][1]) / 2.0))
            for i in up:
                pi = pieces[i]
                if i == j or is_open_frame(pi) or is_open_frame(pj) or abs(v_dot(pi['n'], pj['n'])) > 0.2:
                    continue
                bd = piece_base_depth(pi)
                if bd is None:
                    continue
                x, y = _flat_xy(pi, m, 1.0)
                if not (150.0 < x < pi['w'] - 150.0 and -50.0 < y < pi['h'] + 50.0):
                    continue                                # at a corner: that's a joint
                back = bd - t / 1000.0 / f                  # the back of that wall once it's cut
                end = v_dot(m, pi['n'])
                over = (end - back) * 1000.0 * f
                if 0.02 < over < 2.5 * t and end < bd + 0.02:
                    replace[j][key] = edge_path(pj, e, f, 'overlap', over + 0.15)
                    n_done += 1
                    break
    return n_done


def down_to_base(pieces, use, choices, f):
    """2.5: an inside wall stands on the floor. If the floor isn't being cut, how much taller each one is
    made so it stands on the base instead (sheet mm)."""
    up = [i for i in use if abs(pieces[i]['n'][2]) < 0.2 and not is_leaf(pieces[i]) and not is_3d(pieces[i])
          and choices.get(i, {}).get('kind', 'main') == 'main' and not (pieces[i].get('raw') or {}).get('box_side')]
    if len(up) < 3:
        return {}
    z = dict((i, pieces[i]['shift'][1] / 1000.0) for i in up)
    gz = min(z.values())
    if any(abs(pieces[i]['n'][2]) > 0.9 and gz + 0.02 < pieces[i]['hi'][2] < gz + 0.5 for i in use):
        return {}                                           # the floor is being cut: it stands on that
    return dict((i, (h - gz) * 1000.0 * f) for i, h in z.items()
                if 0.02 < h - gz < 0.5 and 'inside' in pieces[i]['name'].lower())


def no_specks(lp, eps=0.002):
    """The outline without points on top of each other, and without there-and-back spikes."""
    pts = [q for k, q in enumerate(lp) if math.hypot(q[0] - lp[k - 1][0], q[1] - lp[k - 1][1]) > eps]
    k = 0
    while len(pts) >= 3 and k < len(pts):
        a, b = pts[k - 1], pts[(k + 1) % len(pts)]
        if math.hypot(a[0] - b[0], a[1] - b[1]) <= eps:
            j = (k + 1) % len(pts)
            pts = [q for n, q in enumerate(pts) if n not in (k, j)]
            k = max(0, k - 2)
        else:
            k += 1
    return pts


def make_parts(pieces, opts, choices):
    """Everything to cut: [part], a part being {'name', 'kind' (main, detail or clear), 'cut': loops,
    'score': lines, 'w', 'h', 'piece': piece number} in sheet mm, y up, from its bottom-left."""
    f = 1.0 / float(opts['scale'])
    t = float(opts['thick'])
    cnc = opts.get('machine', 'laser') == 'cnc'
    kerf = 0.0 if cnc else float(opts.get('kerf', 0.0))     # a CNC program allows for its cutter itself
    detail = opts.get('detail', 'score')
    joints = opts.get('joints', 'finger')
    slack = float(opts.get('slack', 0.2))
    w_slot = t if cnc else slot_thickness(t, float(opts.get('slot', 0.0)), kerf)
    use = [i for i in range(len(pieces)) if choices.get(i, {}).get('cut', True)]
    # 1 the joints, worked out for every corner between two pieces that are both being cut
    replace = {i: {} for i in range(len(pieces))}
    notes = []
    mitred = {}                                             # {piece: [how long each corner to sand is]}
    stones = {i: [] for i in range(len(pieces))}            # the fingers to draw as corner stones
    if joints != 'none':
        for i, ei, j, ej in joint_pairs(pieces):
            if i not in use or j not in use or is_open_frame(pieces[i]) or is_open_frame(pieces[j]):
                continue
            pi, pj = pieces[i], pieces[j]
            if choices.get(i, {}).get('kind', 'main') != 'main' or choices.get(j, {}).get('kind', 'main') != 'main':
                continue
            if joints == 'overlap':
                # the narrower piece (an end wall) fits between the other's ends
                short, se = (i, ei) if pi['w'] <= pj['w'] else (j, ej)
                replace[short][(_q(se['a'], 1000.0), _q(se['b'], 1000.0))] = edge_path(pieces[short], se, f, 'overlap', t)
            elif joints == 'mitre':
                # 2.9: full size - the edge is only marked, so the base tabs keep clear of the bevel
                for k_, e_ in ((i, ei), (j, ej)):
                    replace[k_][(_q(e_['a'], 1000.0), _q(e_['b'], 1000.0))] = edge_path(pieces[k_], e_, f, 'plain', t)
                    mitred.setdefault(k_, []).append(e_['len'] * f)
            else:
                rows, brick = None, int(opts.get('brick_rows', 1) or 1) if joints == 'brick' else 0
                if brick:
                    rows = course_rows(pi, ei, f) or course_rows(pj, ej, f)
                elif opts.get('quoins') and detail != 'none':
                    rows = course_rows(pi, ei, f) or course_rows(pj, ej, f) or [0.0]
                li, lj = finger_layout(pi, ei, pj, ej, f, t, float(opts.get('finger', 6.0)), slack, rows, brick)
                if li is None:
                    continue
                replace[i][(_q(ei['a'], 1000.0), _q(ei['b'], 1000.0))] = edge_path(pi, ei, f, 'finger', t, li)
                replace[j][(_q(ej['a'], 1000.0), _q(ej['b'], 1000.0))] = edge_path(pj, ej, f, 'finger', t, lj)
                if rows is not None and not brick:
                    stones[i].append((ei, li))
                    stones[j].append((ej, lj))
            notes.append((i, j))
    between_frames(pieces, use, f, t, replace)
    between_walls(pieces, use, choices, f, t, replace)
    to_base = down_to_base(pieces, use, choices, f)
    d_doors, d_wins = (opts.get(k_, 'cut') == 'drawn' for k_ in ('door_as', 'window_as'))      # scored on the wall, not cut out
    gaps = {i: doorway_gaps(pieces[i], f) for i in use if not is_leaf(pieces[i])} if d_doors else {}
    doorway, in_door = ({}, set()) if cnc and not d_doors else doors_in_doorways(pieces, use, choices, f, gaps)
    parts = []
    take_out = {i: [] for i in range(len(pieces))}          # slots to cut in a piece already there
    tabbed = set()
    marks = {} if opts.get('number_at', 'tabs') == 'tabs' and not cnc else None      # {piece: its number's lines, where it won't show}
    if opts.get('base', True):
        bp = base_plate(pieces, use, choices, f, t, w_slot, slack, opts, replace, take_out, tabbed, marks)
        if bp is not None:
            if kerf > 0:
                bp['cut'] = grow_shape(bp['cut'], kerf / 2.0)
            parts.append(bp)
    if opts.get('stacks', True):
        for sp in chimney_layers(pieces, use, choices, f, t, w_slot, slack, opts, take_out):
            half = []                                       # long rows in two, so one that just touches the point stays
            for a_, b_ in sp['score']:
                m_ = ((a_[0] + b_[0]) / 2.0, (a_[1] + b_[1]) / 2.0)
                half += [(a_, m_), (m_, b_)] if math.hypot(b_[0] - a_[0], b_[1] - a_[1]) > 4.0 else [(a_, b_)]
            sp['score'] = half
            sp['score'] = clip_segments(sp['score'], sp['cut'], keep_off=max(0.1, kerf)) if detail != 'none' else []
            if kerf > 0:
                sp['cut'] = grow_shape(sp['cut'], kerf / 2.0)
            parts.append(sp)
    for i in use:
        if i in in_door:
            continue
        pc = pieces[i]
        ch = choices.get(i, {})
        kind = ch.get('kind', 'main')
        open_ = is_open_frame(pc)
        frames = opts.get('frames', True) and kind == 'main' and not open_
        wall_ = kind == 'main' and abs(pc['n'][2]) < 0.9 and not open_
        leaves = []
        for _j, segs in doorway.get(i, []):
            if segs:
                bx_ = bounds2([[q for sg in segs for q in sg]])
                leaves.append(((bx_[0] + bx_[2]) / 2.0 / f, (bx_[1] + bx_[3]) / 2.0 / f))
        on_wall = lambda lp: wall_ and (d_doors if is_doorway(lp, pc, leaves) else d_wins)
        if is_ridge(pc):
            # 1.2: the ridge (rounded tiles over the top) as a strip to bend over, not laid flat
            cut, score = ridge_strip(pc, f, opts)
            if detail == 'none' or not ch.get('detail', True):
                score = []
            if kerf > 0:
                cut = grow_shape(cut, kerf / 2.0)
            parts.append({'name': pc['name'] + " - strip to bend over the top", 'kind': 'detail',
                          'cut': cut, 'score': score, 'piece': i, 'what': 'piece'})
            continue
        groups = [q for q in opening_groups(pc, f) if not on_wall(q[0])] if frames else []
        skip = set(k for _lp, ids in groups for k in ids)
        outs, holes = _outer_ccw(pc['loops'])
        cut = [rebuild_loop(lp, f, replace.get(i)) for lp in outs] + [[(x * f, y * f) for x, y in h] for h in holes]
        cut = [lp for lp in cut if len(lp) >= 3]
        dn = to_base.get(i, 0.0)
        if dn > 0:
            cut = [[(x, y - dn if y < 0.02 else y) for x, y in lp] for lp in cut]
        thin_ = None
        if open_:
            cut, thin_ = stout_frame(cut)
        elif abs(pc['n'][2]) < 0.3:
            td_ = float(opts.get('tidy', 0.6))              # not so hard that it takes off teeth one brick high
            cut = tidy_outline(cut, min(td_, 18.0 * f * int(opts.get('brick_rows', 1) or 1)) if joints == 'brick' else td_)
        shown, with_holes = [], cut
        fill = [h for h in holes if on_wall(h)] or (wall_ and gaps.get(i))
        if fill:
            shown = [[(x * f, y * f) for x, y in h] for h in holes if on_wall(h)] + gaps.get(i, [])
            still = [[(x * f, y * f) for x, y in h] for h in holes if not on_wall(h)]
            cut = [lp for lp, hole in classify_loops(cut) if not hole]
            if gaps.get(i):
                cut = union_shapes([(lp, []) for lp in cut] + [
                    (q, []) for g_ in gaps[i] for q in grow_shape([[(x, y - dn if y < 0.02 else y) for x, y in g_]], 0.02)])
                yb = min(q[1] for lp in with_holes for q in lp)
                cut = [[(x, max(y, yb)) for x, y in lp] for lp in cut]
            cut = cut + still
        if take_out[i]:
            cut = cut_out(cut, take_out[i])
        score = []
        if detail != 'none' and ch.get('detail', True):
            segs = piece_lines(pc, f, skip, opts) if not open_ else []
            if stones[i]:
                segs = corner_stones(segs, stones[i], f, t)
            if i in tabbed:
                segs = [q for q in (_above(a, b) for a, b in segs) if q]     # the tabs are hidden in the base
            if dn > 0:
                segs = [q for q in segs if max(q[0][1], q[1][1]) > 0.05]     # its old bottom edge
            if take_out[i] and abs(pc['n'][2]) > 0.9:
                segs = []
            score = off_the_edges(clip_segments(segs, cut, keep_off=max(0.1, kerf)), cut)
            if fill and shown:
                ring = lambda lp: [(lp[k - 1], lp[k]) for k in range(len(lp))]
                more = [q for lp in shown for q in ring(lp) if max(q[0][1], q[1][1]) > 0.05]
                holes_ = shown
                for _lp, lines in setback_shapes(pc, f, with_holes):    # the doors and windows seen through the openings
                    more += clip_segments([q for o_, hs_ in lines for lp in [o_] + list(hs_) for q in ring(lp)], holes_, keep_off=0.0)
                for _j, segs in doorway.get(i, []):
                    more += segs
                score = add_lines(score, clip_segments(more, cut, keep_off=max(0.1, kerf)))
        if detail != 'none' and not d_doors:
            for _j, segs in doorway.get(i, []):             # the door is the wood that comes out of the doorway
                score += segs
        for a_, b_ in (marks or {}).get(i, []):
            q_ = dn if dn > 0 and max(a_[1], b_[1]) < 0.02 else 0.0
            score.append(((a_[0], a_[1] - q_), (b_[0], b_[1] - q_)))
        if kerf > 0:
            cut = grow_shape(cut, kerf / 2.0)
        parts.append({'name': pc['name'] + (" (its doors come out of the doorways)" if doorway.get(i) and not d_doors else ""),
                      'doors': 0 if d_doors else len(doorway.get(i, [])), 'kind': kind, 'cut': cut, 'score': score, 'piece': i,
                      'what': 'piece', 'tabs': i in tabbed, 'mitre': mitred.get(i, []), 'open': open_, 'thin': thin_})
        # 2 the window and door frames, as pieces of their own to glue on the front
        for k, (lp, ids) in enumerate(groups):
            if not ids:
                continue
            shapes = [([(x * f, y * f) for x, y in pc['draw'][q]['outer']],
                       [[(x * f, y * f) for x, y in h] for h in pc['draw'][q]['holes']]) for q in ids]
            fl = union_shapes(shapes)
            fl = [lp_ for lp_ in fl if abs(area2(lp_)) > 0.05]
            if not fl:
                continue
            sc = []
            if detail != 'none':
                segs = []
                for q in ids:
                    fc = pc['draw'][q]
                    for l2 in [fc['outer']] + list(fc['holes']):
                        n2 = len(l2)
                        for m in range(n2):
                            segs.append(((l2[m][0] * f, l2[m][1] * f), (l2[(m + 1) % n2][0] * f, l2[(m + 1) % n2][1] * f)))
                sc = clip_segments(segs, fl, keep_off=max(0.1, kerf))
            door = _is_door(lp, pc['loops'])
            if kerf > 0:
                fl = grow_shape(fl, kerf / 2.0)
            parts.append({'name': "%s - %s frame %d" % (pc['name'], "door" if door else "window", k + 1),
                          'kind': 'detail', 'cut': fl, 'score': sc, 'piece': i, 'what': 'frame'})
        # 3 behind the openings: the doors and windows set back in the wall, to glue in behind
        if opts.get('doors', True) and kind == 'main' and not open_:
            for k, (loops, lines) in enumerate(setback_shapes(pc, f, cut) if d_doors or not doorway.get(i) else []):
                sc = []
                if detail != 'none':
                    segs = []
                    for o, hs in lines:
                        for l2 in [o] + list(hs):
                            n2 = len(l2)
                            for m in range(n2):
                                segs.append((l2[m], l2[(m + 1) % n2]))
                    sc = clip_segments(segs, loops, keep_off=max(0.1, kerf))
                shp = grow_shape(loops, float(opts.get('overlap_mm', 1.0)))
                if kerf > 0:
                    shp = grow_shape(shp, kerf / 2.0)
                parts.append({'name': "%s - behind opening %d" % (pc['name'], k + 1), 'kind': 'detail',
                              'cut': shp, 'score': sc, 'piece': i, 'what': 'door'})
        # 4 clear glazing behind the windows (holes through the piece): one piece per window,
        # covering all its panes
        if opts.get('glazing', True) and kind == 'main' and pc.get('openings') and not open_:
            ov = float(opts.get('overlap_mm', 1.0))
            grown = []
            for lp in pc['openings']:
                if on_wall(lp):
                    continue
                if any(_same_box(lp, f, segs_box) for segs_box in (bounds2([[q for sg in segs for q in sg]])
                                                                  for _j, segs in doorway.get(i, []) if segs)):
                    continue                                # a door goes there
                g_ = grow_shape([[(x * f, y * f) for x, y in lp]], ov)
                grown += [(q, []) for q in g_ if area2(q) != 0]
            for k, lp in enumerate(l_ for l_, hole in classify_loops(union_shapes(grown)) if not hole):
                shp = [lp if area2(lp) > 0 else lp[::-1]]
                if kerf > 0:
                    shp = grow_shape(shp, kerf / 2.0)
                parts.append({'name': "%s - glazing %d" % (pc['name'], k + 1), 'kind': 'clear',
                              'cut': shp, 'score': [], 'piece': i, 'what': 'glazing'})
    # every part from its own bottom-left corner
    for p in parts:
        p['cut'] = [q for q in (no_specks(lp) for lp in p['cut']) if len(q) >= 3]
        x0, y0, x1, y1 = bounds2(p['cut'])
        p['cut'] = [[(x - x0, y - y0) for x, y in lp] for lp in p['cut']]
        p['score'] = [((a[0] - x0, a[1] - y0), (b[0] - x0, b[1] - y0)) for a, b in p['score']]
        p['w'], p['h'] = x1 - x0, y1 - y0
        p['org'] = (x0, y0)
    # 1.5: a CNC router's round cutter: a notch in each inside corner, and a warning for bits too fine
    if cnc:
        r = float(opts.get('bit', 3.175)) / 2.0
        for p in parts:
            p['too_fine'] = too_fine(p['cut'], r)
            if opts.get('dogbone', True):
                p['cut'] = dogbones(p['cut'], r)
    # 1.3: numbered as in the Parts list - a piece's own number, and its frames, doors and glazing
    # 3a, 3b... (they were counted on from the last piece, so the sheets went past the list's numbers)
    extra = {}
    for p in parts:
        if p['what'] == 'base':
            p['no'] = "B"
        elif p['what'] == 'piece':
            p['no'] = str(p['piece'] + 1)
        else:
            k = extra.get(p['piece'], 0)
            extra[p['piece']] = k + 1
            p['no'] = "%d%s" % (p['piece'] + 1, chr(ord('a') + k) if k < 26 else str(k + 1))
    return parts, notes


def pack_parts(parts, aw, ah, gap):
    """Shelves of parts on sheets aw x ah: [(sheet, part, x, y, turned)] (x, y from the top-left of
    the cutting area, y down), the number of sheets, and the parts too big for a sheet."""
    placed, sheets, too_big = [], [], []
    order = sorted(parts, key=lambda p: -max(p['w'], p['h']))
    for p in order:
        fits = []
        for turn in (False, True):
            w, h = (p['h'], p['w']) if turn else (p['w'], p['h'])
            if w <= aw + 1e-6 and h <= ah + 1e-6:
                fits.append((turn, w, h))
        if not fits:
            too_big.append(p)
            continue
        # lie it the way that is lower (shelves stay shallow)
        fits.sort(key=lambda q: q[2])
        done = False
        for si, shelves in enumerate(sheets):
            for turn, w, h in fits:
                for sh in shelves:
                    if h <= sh[1] + 1e-6 and sh[2] + w <= aw + 1e-6:
                        placed.append((si, p, sh[2], sh[0], turn))
                        sh[2] += w + gap
                        done = True
                        break
                if done:
                    break
                top = (shelves[-1][0] + shelves[-1][1] + gap) if shelves else 0.0
                if top + h <= ah + 1e-6:
                    shelves.append([top, h, w + gap])
                    placed.append((si, p, 0.0, top, turn))
                    done = True
                    break
            if done:
                break
        if not done:
            turn, w, h = fits[0]
            sheets.append([[0.0, h, w + gap]])
            placed.append((len(sheets) - 1, p, 0.0, 0.0, turn))
    return placed, len(sheets), too_big


_NEST_CACHE = {}


def _nest_rows(p, turn, cell, gap):
    """A part turned, as the cells it covers: [(first, last) or None] a row from the top, half the gap
    grown on every side - and how many cells wide."""
    cut, _s = placed_geometry(dict(p, score=[]), 0.0, 0.0, turn, 0.0)
    w, h = (p['h'], p['w']) if turn in (1, 3) else (p['w'], p['h'])
    g = gap / 2.0
    nr = int(math.ceil((h + 2 * g) / cell - 1e-6))
    lo, hi = [1e9] * nr, [-1e9] * nr
    for lp in cut:
        for k in range(len(lp)):
            (xa, ya), (xb, yb) = lp[k], lp[(k + 1) % len(lp)]
            if ya > yb:
                xa, ya, xb, yb = xb, yb, xa, ya
            r0 = max(0, int(math.floor(ya / cell + 1e-9)))
            r1 = min(nr - 1, int(math.floor((yb + 2 * g) / cell - 1e-9)))
            for r in range(r0, r1 + 1):
                # the line's stretch that comes within half the gap of this row
                y0, y1 = max(ya, r * cell - 2 * g), min(yb, (r + 1) * cell)
                if y1 < y0:
                    continue
                if yb - ya < 1e-9:
                    x0, x1 = xa, xb
                else:
                    x0 = xa + (xb - xa) * (y0 - ya) / (yb - ya)
                    x1 = xa + (xb - xa) * (y1 - ya) / (yb - ya)
                lo[r], hi[r] = min(lo[r], x0, x1), max(hi[r], x0, x1)
    rows = []
    for r in range(nr):
        rows.append(None if hi[r] < lo[r] else (max(0, int(math.floor(lo[r] / cell + 1e-9))),
                                                int(math.ceil((hi[r] + 2 * g) / cell - 1e-9)) - 1))
    return rows, max(q[1] for q in rows if q) + 1


def _nest_place(occ, rows, wide, nx, ny):
    """The highest, then leftmost, place on a sheet for these rows: (row, column) or None. occ: the
    cells taken, a whole number for each row (a bit for each cell)."""
    nr = len(rows)
    if wide > nx or nr > ny:
        return None
    full = (1 << (nx - wide + 1)) - 1
    spread = {}

    def near(y, w):
        """Where a run of w cells would touch something in row y."""
        k = (y, w)
        if k not in spread:
            v, have = occ[y], 1
            while have < w and v:
                st = min(have, w - have)
                v |= v >> st
                have += st
            spread[k] = v
        return spread[k]
    order = sorted((r for r in range(nr) if rows[r]), key=lambda r: rows[r][0] - rows[r][1])
    order = order[::7] + [r for q in range(1, 7) for r in order[q::7]]
    for y in range(ny - nr + 1):
        bad = 0
        for r in order:
            a, b = rows[r]
            if occ[y + r]:
                bad |= near(y + r, b - a + 1) >> a
                if bad & full == full:
                    break
        else:
            free = ~bad & full
            if free:
                return y, (free & -free).bit_length() - 1
    return None


def nest_parts(parts, aw, ah, gap, seconds=2.5):
    """2.5: pieces packed by their real shape, turned any quarter way (a gable's slope beside another's),
    to use as few sheets as it can. The simple rows (pack_parts) are used if they're as good."""
    import time
    simple = pack_parts(parts, aw, ah, gap)
    if simple[1] <= 1:
        return simple
    big = set(id(p) for p in simple[2])
    todo = [p for p in parts if id(p) not in big]
    area = {}
    for p in todo:
        area[id(p)] = sum(abs(area2(lp)) for lp, hole in classify_loops(p['cut']) if not hole)
    least = max(1, int(math.ceil(sum(area.values()) / (aw * ah) - 1e-6)))
    if simple[1] <= least:
        return simple
    key = (round(aw, 2), round(ah, 2), round(gap, 2),
           tuple((round(p['w'], 2), round(p['h'], 2), round(area[id(p)], 1), len(p['cut'][0])) for p in todo))
    if key in _NEST_CACHE:
        n, where = _NEST_CACHE[key]
        return [(si, todo[k], x, y, turn) for si, k, x, y, turn in where], n, simple[2]
    cell = max(0.5, max(aw, ah) / 320.0)
    nx, ny = int((aw + gap) / cell + 1e-6), int((ah + gap) / cell + 1e-6)
    shapes = {}
    t0 = time.time()

    def rows_of(k, turn):
        if (k, turn) not in shapes:
            shapes[(k, turn)] = _nest_rows(todo[k], turn, cell, gap)
        return shapes[(k, turn)]
    n_ = range(len(todo))
    orders = [sorted(n_, key=lambda k: -area[id(todo[k])]),
              sorted(n_, key=lambda k: -max(todo[k]['w'], todo[k]['h'])),
              sorted(n_, key=lambda k: -todo[k]['w'] * todo[k]['h']),
              sorted(n_, key=lambda k: -(todo[k]['w'] + todo[k]['h']))]
    import random
    rnd = random.Random(5)
    best, tries, since = None, 0, 0
    while True:
        if tries < len(orders):
            order = orders[tries]
        else:
            order = list(best[2])                           # the best so far with a couple swapped
            for _k in range(rnd.choice((1, 1, 2, 3))):
                a, b = rnd.randrange(len(order)), rnd.randrange(len(order))
                order[a], order[b] = order[b], order[a]
        sheets, where, ok = [], [], True
        for k in order:
            got = None
            for si in range(len(sheets) + 1):
                if si == len(sheets):
                    if best is not None and len(sheets) + 1 > best[0][0]:
                        break                               # no better than what we have
                    sheets.append([0] * ny)
                occ = sheets[si]
                top = max([r + 1 for r in range(ny) if occ[r]] or [0])
                for turn in (0, 1, 2, 3):
                    rows, wide = rows_of(k, turn)
                    at = _nest_place(occ, rows, wide, nx, ny)
                    if at is not None:
                        # lowest reach down the sheet, then furthest up, then furthest left
                        sc = (max(top, at[0] + len(rows)), at[0] + len(rows), at[1])
                        if got is None or sc < got[0]:
                            got = (sc, si, turn, at, rows)
                if got is not None:
                    break
            if got is None:
                ok = False
                break
            _s, si, turn, (y, x), rows = got
            for r, q in enumerate(rows):
                if q:
                    sheets[si][y + r] |= ((1 << (q[1] - q[0] + 1)) - 1) << (x + q[0])
            where.append((si, k, x * cell, y * cell, turn))
        if ok:
            last = sum(bin(v).count("1") for v in sheets[-1])
            sc = (len(sheets), last)                        # fewest sheets, then the emptiest last one
            if best is None or sc < best[0]:
                best, since = (sc, where, order), 0
        tries += 1
        since += 1
        if best is None and tries >= len(orders):
            return simple
        if tries >= len(orders) and (best[0][0] <= least or since > 25 or time.time() - t0 > seconds):
            break
        if time.time() - t0 > 3 * seconds:
            break
    if best is None or best[0][0] > simple[1]:
        n, where = simple[1], None
        return simple
    if len(_NEST_CACHE) > 40:
        _NEST_CACHE.clear()
    _NEST_CACHE[key] = (best[0][0], best[1])
    return [(si, todo[k], x, y, turn) for si, k, x, y, turn in best[1]], best[0][0], simple[2]


def placed_geometry(p, x, y, turn, margin):
    """A part's cut loops and score lines on the sheet (mm from its top-left, y down)."""
    def go(q):
        if turn == 2:                               # upside down
            lx, ly = p['w'] - q[0], p['h'] - q[1]
            hh = p['h']
        elif turn == 3:
            lx, ly = p['h'] - q[1], q[0]
            hh = p['w']
        elif turn:
            lx, ly = q[1], p['w'] - q[0]            # a quarter turn
            hh = p['w']
        else:
            lx, ly = q[0], q[1]
            hh = p['h']
        return (margin + x + lx, margin + y + (hh - ly))
    cut = [[go(q) for q in lp] for lp in p['cut']]
    score = [(go(a), go(b)) for a, b in p['score']]
    return cut, score


def layout_sheets(parts, opts):
    """{kind: [sheet]}, each sheet {'parts': [(part, cut, score, centre)]}, plus the parts too big."""
    W, H = opts['sheet_w'], opts['sheet_h']
    m, gap = float(opts.get('margin', 5.0)), float(opts.get('gap', 3.0))
    out, too_big = {}, []
    for kind in ('main', 'detail', 'clear'):
        ps = [p for p in parts if p['kind'] == kind]
        if not ps:
            continue
        placed, n, big = nest_parts(ps, W - 2 * m, H - 2 * m, gap)
        too_big += big
        sheets = [{'parts': []} for _ in range(n)]
        for si, p, x, y, turn in placed:
            cut, score = placed_geometry(p, x, y, turn, m)
            bw, bh = (p['h'], p['w']) if turn in (1, 3) else (p['w'], p['h'])
            sheets[si]['parts'].append((p, cut, score, (m + x + bw / 2.0, m + y + bh / 2.0), (m + x, m + y, bw, bh)))
        out[kind] = sheets
    return out, too_big


def number_score(p, cut, h=2.5):
    """Lines for a part's number, somewhere inside it near its bottom-left (page mm, y down), or []."""
    if p.get('etched'):
        return []                                           # it's on there already
    x0, y0, x1, y1 = bounds2(cut)
    txt = str(p['no'])
    _s, w = number_lines(txt, 0, 0, h)
    for fx, fy in ((0.08, 0.92), (0.5, 0.92), (0.08, 0.5), (0.5, 0.5), (0.3, 0.7)):
        bx = x0 + (x1 - x0) * fx
        by = y0 + (y1 - y0) * fy
        box = [(bx, by), (bx + w, by), (bx + w, by - h), (bx, by - h), (bx + w / 2, by - h / 2)]
        if all(inside_outline(q, cut) for q in box) and bx + w < x1 and by - h > y0:
            segs, _w = number_lines(txt, bx, 0, h)
            # flip the figures (they're drawn y up) onto the page (y down)
            return [((a[0], by - a[1]), (b[0], by - b[1])) for a, b in segs]
    return []


# ---- files --------------------------------------------------------------------------------------
def _hex(rgb):
    return "#%02X%02X%02X" % tuple(int(round(c * 255)) for c in rgb)


def write_svg(path, W, H, sheet, opts, title=""):
    detail = opts.get('detail', 'score')
    dcol = _hex(ENGRAVE_RGB if detail == 'engrave' else SCORE_RGB)
    cuts, scores, labels = [], [], []
    for p, cut, score, _c, _b in sheet['parts']:
        for lp in cut:
            cuts.append("M" + " L".join("%.3f %.3f" % q for q in lp) + " Z")
        for a, b in score:
            scores.append("M%.3f %.3f L%.3f %.3f" % (a[0], a[1], b[0], b[1]))
        if opts.get('numbers'):
            for a, b in number_score(p, cut):
                labels.append("M%.3f %.3f L%.3f %.3f" % (a[0], a[1], b[0], b[1]))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        fh.write('<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="%.3fmm" height="%.3fmm" '
                 'viewBox="0 0 %.3f %.3f">\n' % (W, H, W, H))
        fh.write('<title>%s</title>\n' % (title.replace("&", "and").replace("<", "").replace(">", "")))
        if scores:
            fh.write('<g id="%s" fill="none" stroke="%s" stroke-width="0.1">\n' %
                     ("Engrave" if detail == 'engrave' else "Score", dcol))
            for k in range(0, len(scores), 200):
                fh.write('<path d="%s"/>\n' % " ".join(scores[k:k + 200]))
            fh.write('</g>\n')
        if labels:
            fh.write('<g id="Numbers" fill="none" stroke="%s" stroke-width="0.1">\n' % _hex(LABEL_RGB))
            fh.write('<path d="%s"/>\n' % " ".join(labels))
            fh.write('</g>\n')
        fh.write('<g id="Cut" fill="none" stroke="%s" stroke-width="0.1">\n' % _hex(CUT_RGB))
        for c in cuts:
            fh.write('<path d="%s"/>\n' % c)
        fh.write('</g>\n</svg>\n')


# ---- 4.12: a project file for Falcon Design Space: the same shapes, with each colour's power and speed set ----
FALCON = (
    "eNrtW+tv2zgS/1cE37dDnErWw3a+5dFke21SI85tcVgUC1qibW4kUaWkpL6i//vNDClKfsRJc4u7LeB8aCPOiPP+zUhUfvvWS/iDiPkNy3jvpHeuOEtFtXIuWRrL3Dn1nImSvaMezxeKPfD3ouqduE"
    "e9jFVcCZb2Tr7B70VOd3/rebDFGSvLRykTZyaZSuBWz3Vh+R/1H/WMO5rCuXIWKTASeYCCeZo6xVLm3FnKNOGKKD5S5HzOeT+WqVQ8oQ143tk8BJ7TtM5EXmfOWV2KnJelcw5kp++cpSy+J7YIVUO5"
    "suC52X4IaxPgd2apNGyjfbtNalWknPjGwDeNFavipVOwAvb93QH1kOahude8YqkTyyzjmQQ28cDhSuRlvxTpg5bveXsZF+AHYhvsZZsp+Zj3G9nosdNcJuLf4KvWEPTrhVw4d2xBbAGq/6Vmiju3YL"
    "pzLllZGa1CcrpS9QKCnDgx2G697aEb70TFclFntICO+MAhNSiWqOot3FQplpcFbJ9XDovVKhUxkdE1b389deaSZW0MBx6JLMCN/SLVUoWKa1FpHr017j05d4ChrETsPGIKAr2qUiMbbb/guSDFBmji"
    "tciFA7vO64wbVqKhiWegYuKcsWSh1yLr5YJXDma0U2lvDTBPPrASxE2WspLOBANOFEyXX+5+dZacVdroOXA9iHyV6rQgrrEWp9MdtbyVJadKKNIV/k/r6JtpxUSeYspBODgEvC6Ihg6aQlTrrB9DZe"
    "L/kEcCS9TWkY8Oej923uXgmBzsOFerEu15S7UrcjLGpww5m0I6/wtqTj46MyiRhZI1eONRVEsoBlMzfmBZPy1Fxbc4TdL54TN87Y6R5aTK3N4RHOM0ie8Pn+FuS8kfPcNq9xxTmNGTDuBIiVg3FzOu"
    "bDIGGIczSL+lM9HRcaZLzivycUAlywAFdhEJyJZcqdUuqk8xTEXiGJ5PJvJBYCmERnY9tOtapCVETUJB4QIG0Np+5BI5BSDQqQiI4VyLWEky3Zn804ESrpbalyj1I7vv5mZIPiHHPn0bukbH/2megR"
    "V/yxd1yrYYfCvoCYbASnmCIbQiblhVK6wD+bgUCV/jiqycfVzD1mymZho8QnT0leIQYz6DNWdaAboSZWzZrwAKQEdcjVxdlk01vuereAlVTjT02fvQ0q6aWo4GGlaT/qXifAed/CShXBAFAAk7JPTQ"
    "JU8rDVOmyokSrlPadhZF65SztNbr6IBzlj8wvfWIcLoCg+lyrBF5ItMVdImZzJk2eYhmTd4SgVfLVcq1g4YE4RNaL5QsWoJPN9zpcqGVQK9cQVwK3AbbU4dMTYpkOpeUaC0JbfnE0ryunJKKp51GyI"
    "phG9VyA26X2BIM5g5HNtN2smU14elwrIeI+71cI0wC7e+9fLjZZVrDpFPG2DvL7ohBDKjV5MMp/Y7cp4ElDlrDGzSj1tU2d1+357XxjNrGhLMYcVqWpcw6le/rCQxGL2gfdtDhGYeKSZwF5CZmAjUA"
    "7VFTPVCcBROQYqT9lHAaphDIHGzO/nA//xWAdYd7vEuHVCyWYKdO1IDmzmwmpTWLYPxDvViwBTVyDD2ht27hc4UjKywNdm2eMHVvrSPgNrGTBftS82akcUqTdITUNHbFDiMMxv4ivwKeIHW4S0aj+k"
    "7raKgDKu77XrF5ZYNMULw5edpGSCB8wx5WtD2kVoVUns77LFnyEqdG7IREwCnqXt+FTvgIkAWuyoRSUnWGNoLkTYGPS41uBMebRGMZIfEmbdWgESFwBws74LmlQqSL3Y6hUaea5oCBODB2uJ/3gfbX"
    "hhcIc/c8SZBRUWTbS2obBcHkFTw3IUY1lpqJgzBzk2bjFe16jmgSb9iAchN7wlUcr7c8RMh6hfc9MXoTwtpHs7bACWf1jdubtmVtbAVNyrKQCgqPRmPCWpM424EY7h1Jpo0PGgTlDihgenpsIWtENt"
    "Mg11kkqNNPggCfCzOpj9rpYVubUaATzqEnDFwId5Y+50WTwaNonwFXOsAjDJMZpXf7foR+eJ9jCiTQkuJ7xKLRHlSDBFgBy9h9EpuMgmN64FY14FCy2VeQ3EGureiOA9095NqoN95VtCaVx9FuHNPD"
    "/XgnyqXsnlttRzbXtsMzNg+SlGYm0mXv+/qrhhheT1T8TuDbBpgm/DAI/KELP/iCguGAhi8nRAJbeaOB77u+Hw6HQ3ccBCE8unY3++1P3O0cEhGZ4E3G+uI7uDdw3aHrufBc0dLuVgXegHvgg2ZzP1"
    "xC8rCs3FIP7o1rePXSa1/FkED3Dczm8E/P6Ol2FHjXLBTyEaoG2I9RoOJzyM+YXyj2iM+EsOf3oyekoQA/1Pu3YgNYdF8u1X2NUHeH0PAHhA5eITTcEur/kNDBaywNd7k3+gGhr7F0tCV0EP6I0OA1"
    "lg62hA7DH0mk8BUyPW8rpt4PWRq5/4eSGR4/Zevno14Jr/bIDPfv+Fx+1KuWMMFgY+qd+HhVZ7OcCYC43hcVn7wRGUzAb5rWf/xHsaBtDth1wK4Ddh2w66fDru9W1sA1v04rpYVQFsObpT94XJFm+h"
    "JG0Wp1i6M1GQuPHaWQ+Q2cYJy46IyEz1mdVtedSdMs3ViE846atUkr3axMN80y63dr1tnFFxh51EvZCgdgBFN4MdI7mbO05Ee9mUiEAutAf5ZeijT9OJ+XXNs1ozcmcHQD51u3DF5xl3pZCTjjOJd5"
    "ru/T2rrHYUvCO67JTHd9sdndb5frHK69lq+uJlzhy6rOzW9pfE5arWl1Q8L0XhTNWcUG57RgMUUU5dDJHzjrbwNvHM39nlmxpxrX7KvVwHPdLbLIuwpCpndclhQCIhkGkO8gdlLn8fIDOt7qMwcXn+"
    "YL8yyAV6TyA6rsHnt6Cd5aoRmUJKL8mPNPbIWxsbukes+ei8lBz3hTWYNOOkNt14X/F1KtzFnsJGX00r4hr+Vis7iVerZNr+Veu/p88gF3I0Wf62q14bluIXKcDTbDIeuqQPyoVA22Siivc7x0j317"
    "9bsAz+KS67VrWdZhmsYMHDjArOzOEfDiITcFR8Er8Z3gSV6nKQQPKvuCF9VShxKu3sJGqxsTwSfipTi8wcvjlT7HFp3dDaz4+GsNceud9D2EslTwuQYLQLCCY16H9JT4KNU9ETyC1IOue3Wl2nyBsn"
    "8FXUcvUNX7rxxLlbClr/dKfZ9UdxBGVuG/hGdf4tiR+79OWT96Vl3Pf7m6OOos4TW3gcRKFltdWX8sIFV22XYY6hZo66Hj6xaDjp3Pf+aOD1/a/Dwd37Udn9Te6vg2HIeOf+j4h45/6PiHjn/o+H9u"
    "x5/P0bU/dccPf86OH+7q+DYch45/6PiHjn/o+IeO/6d0fLoZPpFBBPysz2PoC9+3zanLt575dcJUpj99IYYzlpp+EKKD9CLAdZ2Znv8brIfu55YGf3XTpawRrzttB+DerMIXsDP8Xsdc6gNf1x4J2R"
    "ZPfcWoqZ1i1i5bp4cNXzcurj/WP/DXO2P8rMbwYJfXIRk2t13beA2apalBEcRFaroXAtTMYxp4XCxY/BkGoRuO3Ah78ZdaJL9wff6DCmHvSzcUp7UNxWntXXnHv8In4tzGxjR8orYqh2GztKYyLRmV"
    "g4iSTuTVMyrj8RmL8Y98QLfj0NXecoPIh1ofwenQh/Z0qDM68cgfBwkd3i1x9wwGol8Ff6RovchVyEMHZ9/8uTdIktjtDwYR7wcJc/ujOAr73tDlo8GMD7xg/t3MEekEvlc205ZUSVNTMHBwrWOCZX"
    "suM/jTq5LhfNpUTSJK+ByvmYY+1lWK3wHyzh+s8GbM1DfMN1Krm1Xb9mTr0VkLTG4CX3ZiU+2KNBZrgR8N3xIyXAj66rPJgg5Fuzp4WYhLmIWum0nPyrVh8y+shErXH6qBN6QXrGIEG98//wdvJ5MB")
FALCON_BED = (358.0, 268.0)                                 # what a Falcon A1 Pro can reach


def falcon_ready(v):
    """Why a Falcon file can't be made with these settings, or ""."""
    if v.get('machine') == 'cnc':
        return "it's only for a laser"
    if not (v.get('score_power') and v.get('score_speed') and v.get('cut_power') and v.get('cut_speed')):
        return "type the power and speed in on page 7 first"
    return ""


def write_falcon(path, W, H, sheet, opts):
    """One sheet as a Falcon project. It's three blocks, each its length, its unpacked length and packed text."""
    import base64
    import struct
    import zlib
    head, body, tail = json.loads(zlib.decompress(base64.b64decode(FALCON)).decode("utf-8"))
    _spare, blue, red = body['layers']
    # each layer keeps the numbers for every way of working: 0 is a line engraved, 1 is filled in, 2 is a line cut
    for ly, mode, pw, sp, n in ((blue, 0, opts['score_power'], opts['score_speed'], 1),
                                (red, 2, opts['cut_power'], opts['cut_speed'], max(1, int(opts.get('passes', 1) or 1)))):
        ly['mode'] = mode
        ly['params'][mode].update(power=int(round(pw)), speed=int(round(sp)), workNum=n)
    dx, dy = max(0.0, (FALCON_BED[0] - W) / 2.0), max(0.0, (FALCON_BED[1] - H) / 2.0)
    num = lambda q: int(round(q)) if abs(q - round(q)) < 5e-4 else round(q, 3)
    pt = lambda q, t, ox=0.0, oy=0.0: {'p': {'x': num(q[0] + ox), 'y': num(q[1] + oy)}, 't': t}
    lines, cuts = [], []
    for p, cut, score, _c, _b in sheet['parts']:
        for lp in cut:
            cuts.append([(q, 1 if k else 0) for k, q in enumerate(list(lp) + [lp[0]])])
        for a, b in list(score) + (number_score(p, cut) if opts.get('numbers') else []):
            lines += [(a, 0), (b, 1)]
    runs = [(1, lines[k:k + 400]) for k in range(0, len(lines), 400)] + [(2, c) for c in cuts]

    def shape(kind, layer, path_, x, y):
        return {'cornerRadius': 0, 'cutOrder': 0, 'edgesNum': 6, 'isLocked': False, 'layerIndex': layer, 'path': path_, 'power': 100, 'radius': 0,
                'rect': {'h': 0, 'w': 0, 'x': 0, 'y': 0}, 'transform': {'dx': x, 'dy': y, 'm11': 1, 'm12': 0, 'm21': 0, 'm22': 1}, 'type': kind}
    kids = [{'leftdownRadius': 0, 'leftupRadius': 0, 'rightdownRadius': 0, 'rightupRadius': 0,
             'shape': shape('Custom', layer, [pt(q, t) for q, t in run], num(dx), num(dy))} for layer, run in runs]
    body['shapes'] = [{'originShapes': kids, 'shape': shape('ClGroup', -1, [pt(q, t, num(dx), num(dy)) for _l, run in runs for q, t in run], 0, 0)}]
    with open(path, "wb") as fh:
        for q in (head, body, tail):
            raw = json.dumps(q, separators=(',', ':'), sort_keys=True, ensure_ascii=False).encode("utf-8")
            z = zlib.compress(raw)
            fh.write(struct.pack("<I", len(z) + 4) + struct.pack(">I", len(raw)) + z)


def write_dxf(path, W, H, sheet, opts):
    """A plain DXF (the oldest kind, that every program reads), in mm: layers CUT (red),
    SCORE or ENGRAVE (blue / black) and NUMBERS (green)."""
    detail = opts.get('detail', 'score')
    dl = "ENGRAVE" if detail == 'engrave' else "SCORE"
    L = []

    def w(*kv):
        for k in range(0, len(kv), 2):
            L.append("%d\n%s" % (kv[k], kv[k + 1]))
    w(0, "SECTION", 2, "HEADER", 9, "$ACADVER", 1, "AC1009", 9, "$INSUNITS", 70, 4,
      9, "$EXTMIN", 10, "0.0", 20, "0.0", 9, "$EXTMAX", 10, "%.3f" % W, 20, "%.3f" % H, 0, "ENDSEC")
    w(0, "SECTION", 2, "TABLES", 0, "TABLE", 2, "LAYER", 70, 3)
    for name, col in (("CUT", 1), (dl, 5 if dl == "SCORE" else 7), ("NUMBERS", 3)):
        w(0, "LAYER", 2, name, 70, 0, 62, col, 6, "CONTINUOUS")
    w(0, "ENDTAB", 0, "ENDSEC", 0, "SECTION", 2, "ENTITIES")
    for p, cut, score, _c, _b in sheet['parts']:
        for a, b in score:
            w(0, "LINE", 8, dl, 10, "%.3f" % a[0], 20, "%.3f" % (H - a[1]), 30, "0.0",
              11, "%.3f" % b[0], 21, "%.3f" % (H - b[1]), 31, "0.0")
        if opts.get('numbers'):
            for a, b in number_score(p, cut):
                w(0, "LINE", 8, "NUMBERS", 10, "%.3f" % a[0], 20, "%.3f" % (H - a[1]), 30, "0.0",
                  11, "%.3f" % b[0], 21, "%.3f" % (H - b[1]), 31, "0.0")
        for lp in cut:
            w(0, "POLYLINE", 8, "CUT", 66, 1, 70, 1, 10, "0.0", 20, "0.0", 30, "0.0")
            for q in lp:
                w(0, "VERTEX", 8, "CUT", 10, "%.3f" % q[0], 20, "%.3f" % (H - q[1]), 30, "0.0")
            w(0, "SEQEND", 8, "CUT")
    w(0, "ENDSEC", 0, "EOF")
    with open(path, "w", encoding="ascii", errors="replace") as fh:
        fh.write("\n".join(L) + "\n")


# ---- boxes (a chimney stack) as their four sides ----------------------------------------------
def _raw_box(r):
    """Is this piece a box standing up (a chimney stack)? -> (its bounds, the four sideways
    directions) or None. A box shows faces looking three or four ways round."""
    faces = r['faces']
    if not faces:
        return None
    pts = [p for fr in faces for p in fr['outer']]
    lo = tuple(min(p[k] for p in pts) for k in range(3))
    hi = tuple(max(p[k] for p in pts) for k in range(3))
    dx, dy, dz = hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]
    if min(dx, dy) <= 0 or dz <= 0:
        return None
    if max(dx, dy) > 4.0 * min(dx, dy):
        return None                                   # a wall, not a stack
    if dz < 0.3 * min(dx, dy):
        return None                                   # 2.5: a floor or a base plate
    # the sideways faces, by which way they look (the main way and its turns)
    area = {}
    ang0 = None
    best = 0.0
    for fr in faces:
        n = newell(fr['outer'])
        a = v_len(n) / 2.0
        if a <= 0:
            continue
        nu = v_mul(n, 1.0 / (2.0 * a))
        if abs(nu[2]) > 0.3:
            continue
        if a > best:
            best, ang0 = a, math.atan2(nu[1], nu[0])
    if ang0 is None:
        return None
    for fr in faces:
        n = newell(fr['outer'])
        a = v_len(n) / 2.0
        if a <= 0:
            continue
        nu = v_mul(n, 1.0 / (2.0 * a))
        if abs(nu[2]) > 0.3:
            continue
        k = int(round(((math.atan2(nu[1], nu[0]) - ang0) % (2 * math.pi)) / (math.pi / 2))) % 4
        area[k] = area.get(k, 0.0) + a
    top = max(area.values())
    if sum(1 for a in area.values() if a > 0.15 * top) < 3:
        return None
    dirs = [(math.cos(ang0 + k * math.pi / 2), math.sin(ang0 + k * math.pi / 2), 0.0) for k in range(4)]
    return (lo, hi), dirs


SIDE_NAMES = ("front", "left side", "back", "right side")


def split_boxes(raw):
    """Chimney stacks and other boxes as four sides each, so each can be cut flat and glued up
    into a box. Two boxes in the same place (a stack's core and the bricks round it) are one box:
    the bricks are scored onto its sides."""
    info = [(_raw_box(r) if r['faces'] else None) for r in raw]
    used = set()
    out = []
    for i, r in enumerate(raw):
        if i in used:
            continue
        if info[i] is None:
            out.append(r)
            continue
        (lo, hi), dirs = info[i]
        faces = list(r['faces'])
        names = [r['name']]
        g = 0.2                                        # m: the bricks stand round the core
        for j in range(i + 1, len(raw)):
            if j in used or info[j] is None:
                continue
            (lo2, hi2), _d = info[j]
            if all(lo2[k] >= lo[k] - g and hi2[k] <= hi[k] + g for k in range(3)) or \
                    all(lo[k] >= lo2[k] - g and hi[k] <= hi2[k] + g for k in range(3)):
                faces += raw[j]['faces']
                names.append(raw[j]['name'])
                used.add(j)
        low = [n_.lower() for n_ in names]
        if any(w_ in n_ for n_ in low for w_ in ('chimney', 'core', 'brick', 'stack')):
            base = "Chimney stack"
        else:
            base = " + ".join(names[:2]) if len(names) > 1 else names[0]
        sides = {k: [] for k in range(4)}
        for fr in faces:
            n = newell(fr['outer'])
            a = v_len(n)
            if a <= 0:
                continue
            nu = v_mul(n, 1.0 / a)
            k = max(range(4), key=lambda q: v_dot(nu, dirs[q]))
            if v_dot(nu, dirs[k]) > 0.6:
                sides[k].append(fr)
            elif abs(nu[2]) <= 0.6:
                # a brick's end at the corner: with the side it faces most
                sides[k].append(fr)
        for k in range(4):
            if sides[k]:
                out.append({'name': "%s - %s" % (base, SIDE_NAMES[k]), 'faces': sides[k], 'box_side': True,
                            'box_centre': v_mul(v_add(lo, hi), 0.5)})
    return out


# ---- CNC router: a round cutter can't cut a sharp inside corner ----------------------------------
def dogbones(loops, r):
    """Each inside corner of the piece (where a square part has to fit - finger joints, window
    corners) gets a round notch the cutter's size, so the cutter reaches right into the corner."""
    if r <= 0 or not loops:
        return loops
    from PySide6.QtGui import QPainterPath
    from PySide6.QtCore import QPointF, Qt
    S = 1000.0
    path = _qt_path(loops, S)
    holes_ = QPainterPath()
    holes_.setFillRule(Qt.FillRule.WindingFill)
    n_bones = 0
    for lp, hole in classify_loops(loops):
        a2 = area2(lp)
        if (hole and a2 > 0) or (not hole and a2 < 0):
            lp = lp[::-1]                               # the material on the left, going round
        n = len(lp)
        for i in range(n):
            a, v, b = lp[i - 1], lp[i], lp[(i + 1) % n]
            e1 = (v[0] - a[0], v[1] - a[1])
            e2 = (b[0] - v[0], b[1] - v[1])
            l1, l2 = math.hypot(*e1), math.hypot(*e2)
            if l1 < 1e-6 or l2 < 1e-6:
                continue
            cr = e1[0] * e2[1] - e1[1] * e2[0]
            if cr >= -1e-9 * l1 * l2:
                continue                                # an outside corner (or straight on)
            u1 = (-e1[0] / l1, -e1[1] / l1)
            u2 = (e2[0] / l2, e2[1] / l2)
            if u1[0] * u2[0] + u1[1] * u2[1] < math.cos(math.radians(150)):
                continue                                # hardly a corner at all
            bx, by = u1[0] + u2[0], u1[1] + u2[1]
            bl = math.hypot(bx, by)
            if bl < 1e-9:
                continue
            c = (v[0] + bx / bl * r, v[1] + by / bl * r)
            holes_.addEllipse(QPointF(c[0] * S, c[1] * S), r * 1.02 * S, r * 1.02 * S)
            n_bones += 1
    if not n_bones:
        return loops
    return _qt_loops(path.subtracted(holes_).simplified(), S)


def too_fine(loops, r):
    """Has the piece bits narrower than the cutter (thin glazing bars)? True if rounding it off by
    the cutter's size loses more than a little of it."""
    if r <= 0 or not loops:
        return False
    try:
        a0 = sum(abs(area2(lp)) * (-1 if hole else 1) for lp, hole in classify_loops(loops))
        sm = grow_shape(grow_shape(loops, -r), r)
        a1 = sum(abs(area2(lp)) * (-1 if hole else 1) for lp, hole in classify_loops(sm))
        return a0 > 0 and (a0 - a1) / a0 > 0.04
    except Exception:
        return False


# ===========================================================================
# The window
# ===========================================================================
from tools.base import Tool
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QDoubleSpinBox, QComboBox, QCheckBox,
    QPushButton, QLabel, QMessageBox, QWidget, QInputDialog, QTabWidget, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QFileDialog, QApplication, QAbstractItemView, QGroupBox, QDialogButtonBox)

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


def load_settings():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict):
            for q in (d.get('my_materials') or {}).values() if isinstance(d.get('my_materials'), dict) else ():
                new_names(q)
            return new_names(d)
    except Exception:
        pass
    return {}


def save_settings(**kw):
    d = load_settings()
    d.update(kw)
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
    except Exception:
        pass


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
    d.update({k: values[k] for k in DEFAULTS if k in values and k != 'kit_name'})
    with open(os.path.join(PRESET_DIR, _safe_name(name) + ".json"), "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)


class ListCombo(QComboBox):
    """A drop-down in the Parts list: the mouse wheel scrolls the list, it never changes the choice
    (rolling the wheel over a list full of these was quietly picking materials)."""

    def __init__(self, *a):
        super().__init__(*a)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def wheelEvent(self, ev):
        ev.ignore()


def test_piece(t, kerf, n=1, slack=0.0, depth=None):
    """A small piece to check the fit before cutting the lot: two of them, each with a slot as wide
    as the material, slot into each other - and fingers along the bottom that lock together like the
    corner of a building (sheet mm, y up). depth: how deep the fingers are (the wood's thickness)."""
    q_ = t if depth is None else depth
    w, h, d = 30.0, 16.0 + q_, 8.0
    x0 = (w - t) / 2.0
    o = [(w, h), (x0 + t, h), (x0 + t, h - d), (x0, h - d), (x0, h), (0.0, h)]
    g, m = max(0.0, slack) / 4.0, 5
    low = []
    for k in range(m):
        cut = (k + n) % 2 == 0
        a = 0.0 if k == 0 else w * k / m + (-g if cut else g)
        b = w if k == m - 1 else w * (k + 1) / m + (g if cut else -g)
        low += [(a, q_ if cut else 0.0), (b, q_ if cut else 0.0)]
    loops = [o + low]
    if kerf > 0:
        loops = grow_shape(loops, kerf / 2.0)
    bx0, by0, bx1, by1 = bounds2(loops)
    loops = [[(x - bx0, y - by0) for x, y in lp] for lp in loops]
    return {'name': "Test piece %d - try the slots and the fingers" % n, 'kind': 'main', 'cut': loops,
            'score': [], 'piece': -1, 'what': 'test', 'w': bx1 - bx0, 'h': by1 - by0}


BRICK_TEST = ((40, (0.0, 0.0, 1.0), "blue"), (60, (0.0, 0.6, 0.0), "green"), (80, (1.0, 0.0, 1.0), "magenta"),
              (100, (1.0, 0.5, 0.0), "orange"))


def brick_test(f, burn, brick=(208.0, 104.0, 24.0)):
    """Four patches of brickwork at your scale, a colour each, to score at 40, 60, 80 and 100% power and
    see which still shows after paint (sheet mm, y down). -> (w, h, [(power, rgb, colour, lines)], cut)."""
    pw, ph, m = 30.0, 18.0, 4.0
    bl, bh, j = brick[0] * f, brick[1] * f, brick[2] * f
    wide = (j - burn) / 2.0
    out = []
    for k, (pc_, rgb, col) in enumerate(BRICK_TEST):
        x0, y0 = m + k * (pw + m), m
        segs = []
        r, y = 0, 0.0
        while y < ph - 1e-6:
            yy = min(ph, y + bh)
            x = (bl + j) * (0.5 if r % 2 else 1.0) - j / 2.0
            while x < pw - 0.3:
                segs.append(((x0 + x, y0 + y), (x0 + x, y0 + min(ph, yy + j / 2.0))))
                x += bl + j
            if yy < ph - 0.3:
                for o in ((-wide, wide) if wide > 0.02 else (0.0,)):
                    segs.append(((x0, y0 + yy + j / 2.0 + o), (x0 + pw, y0 + yy + j / 2.0 + o)))
            y += bh + j
            r += 1
        xx = x0
        for ch in "%d%%" % pc_:
            if ch == '%':
                break
            ln, w_ = number_lines(ch, 0.0, 0.0, 4.0)
            segs += [((xx + a_[0], y0 + ph + 6.5 - a_[1]), (xx + b_[0], y0 + ph + 6.5 - b_[1])) for a_, b_ in ln]
            xx += w_ + 1.0
        out.append((pc_, rgb, col, segs))
    W, H = m + 4 * (pw + m), ph + 2 * m + 6.5
    return W + 2.0, H + 2.0, out, [(1.0, 1.0), (W + 1.0, 1.0), (W + 1.0, H + 1.0), (1.0, H + 1.0)]


def write_brick_test(path, f, burn):
    W, H, patches, cut = brick_test(f, burn)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
                 'width="%.3fmm" height="%.3fmm" viewBox="0 0 %.3f %.3f">\n<title>Brick test</title>\n' % (W, H, W, H))
        for pw_, rgb, col, segs in patches:
            fh.write('<g id="Score %d percent (%s)" fill="none" stroke="%s" stroke-width="0.1"><path d="%s"/></g>\n' % (
                pw_, col, _hex(rgb), " ".join("M%.3f %.3f L%.3f %.3f" % (a[0], a[1], b[0], b[1]) for a, b in segs)))
        fh.write('<g id="Cut" fill="none" stroke="%s" stroke-width="0.1"><path d="M%s Z"/></g>\n</svg>\n' % (
            _hex(CUT_RGB), " L".join("%.3f %.3f" % q for q in cut)))


def test_sheet(t, kerf, slot, slack, f, burn):
    """2.8: one small sheet to try a wood on: the slot fit test, two joint pieces and four patches of
    brick. -> (w, h, cut loops, [(colour name, rgb, lines)]) in sheet mm, y down."""
    g = 3.0
    W1, H1, cut1, score1, _z = slot_test(t)
    cuts = [[(x + g, y + g) for x, y in lp] for lp in cut1]
    marks = [((a[0] + g, a[1] + g), (b[0] + g, b[1] + g)) for a, b in score1]
    x, y = g + W1 + 2.0, g + 1.0
    down = 0.0
    for n in (1, 2):
        tp = test_piece(slot_thickness(t, slot, kerf), kerf, n, slack, t)
        cuts += [[(x + a, y + tp['h'] - b) for a, b in lp] for lp in tp['cut']]
        y += tp['h'] + 2.0
        down = max(down, y)
    wide = x + 30.0 + kerf
    y0 = max(g + H1, down) + 2.0
    W2, H2, patches, _c = brick_test(f, burn)
    x0 = max(0.0, (max(wide + g, W2) - W2) / 2.0)
    lines = []
    for pw_, rgb, col, segs in patches:
        lines.append(("%s %d percent" % (col, pw_), rgb, [((a[0] + x0, a[1] + y0 - 2.0), (b[0] + x0, b[1] + y0 - 2.0)) for a, b in segs]))
    lines[0] = (lines[0][0], lines[0][1], marks + lines[0][2])
    return max(wide + g, W2), y0 + H2 - 2.0, cuts, lines


def write_test_sheet(path, *a):
    W, H, cuts, lines = test_sheet(*a)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
                 'width="%.3fmm" height="%.3fmm" viewBox="0 0 %.3f %.3f">\n<title>Laser test sheet</title>\n' % (W, H, W, H))
        for col, rgb, segs in lines:
            fh.write('<g id="Score %s" fill="none" stroke="%s" stroke-width="0.1"><path d="%s"/></g>\n' % (
                col, _hex(rgb), " ".join("M%.3f %.3f L%.3f %.3f" % (p[0], p[1], q[0], q[1]) for p, q in segs)))
        fh.write('<g id="Cut" fill="none" stroke="%s" stroke-width="0.1">' % _hex(CUT_RGB))
        for lp in cuts:
            fh.write('<path d="M%s Z"/>' % " L".join("%.3f %.3f" % q for q in lp))
        fh.write('</g>\n</svg>\n')
    return W, H


# ---- 2.3: my materials ----------------------------------------------------------------------------
MAT_KEYS = ('machine', 'bit', 'thick', 'kerf', 'slot', 'slack', 'burn', 'score_power', 'score_speed', 'cut_power',
            'cut_speed', 'passes', 'bed', 'sheet_w', 'sheet_h', 'margin', 'gap', 'glazing')
BUILTIN_MATERIALS = {
    "2.8 mm ply, 150 x 150 (Falcon A1 Pro 20W)": dict(
        machine='laser', main_mat="Birch plywood", thick=2.8, kerf=0.24, slot=2.8, slack=0.2, burn=0.23, score_power=60.0, score_speed=5000.0,
        cut_power=100.0, cut_speed=500.0, passes=1, bed="My own size", sheet_w=150.0, sheet_h=150.0,
        margin=3.0, gap=1.5, glazing=False)}


def my_materials():
    """Every material saved with its test results: {name: settings}, yours first."""
    d = load_settings().get('my_materials')
    out = dict((k, dict(v)) for k, v in sorted(d.items()) if isinstance(v, dict)) if isinstance(d, dict) else {}
    for k, v in BUILTIN_MATERIALS.items():
        out.setdefault(k, dict(v))
    return out


def power_text(v):
    """The laser's settings in words ('' if none are saved)."""
    if v.get('machine') == 'cnc':
        return ""
    bits = []
    if v.get('score_power') and v.get('score_speed'):
        bits.append("score (blue) %.0f%% power at %.0f mm/min" % (v['score_power'], v['score_speed']))
    if v.get('cut_power') and v.get('cut_speed'):
        n = max(1, int(v.get('passes', 1) or 1))
        bits.append("cut (red) %.0f%% power at %.0f mm/min, %d pass%s" % (v['cut_power'], v['cut_speed'], n,
                                                                       "" if n == 1 else "es"))
    return "; ".join(bits)


def slot_test(t):
    """The slot fit test (sheet mm, y down): a comb of slots 0.1 mm apart either side of the material's
    thickness, each with its size, a key to push into them and a 20 mm square to measure. Drawn at the
    exact size with no burn width added - that's what it finds. -> (width, height, cut loops, scored
    lines, slot sizes)."""
    first = max(0.1, round(t - 0.5, 1))
    sizes = [round(first + 0.1 * i, 1) for i in range(10)]
    pitch = max(9.5, sizes[-1] + 6.0)
    m, W, H1, d = 1.0, pitch * len(sizes), 24.0, 10.0
    top, score = [(0.0, 0.0)], []

    def figures(text, x, y, h):
        """Numbers with their bottom-left at x, y (y down); the point is a short upright line."""
        x0 = x
        for ch in text:
            if ch == '.':
                score.append(((x0, y - 0.7), (x0, y)))
                x0 += h * 0.3
                continue
            segs, w = number_lines(ch, 0.0, 0.0, h)
            score.extend(((x0 + a[0], y - a[1]), (x0 + b[0], y - b[1])) for a, b in segs)
            x0 += w + h * 0.25
    for i, sz in enumerate(sizes):
        c = pitch * (i + 0.5)
        top += [(c - sz / 2.0, 0.0), (c - sz / 2.0, d), (c + sz / 2.0, d), (c + sz / 2.0, 0.0)]
        figures("%.1f" % sz, c - 2.6, d + 6.5, 3.6)
    comb = top + [(W, 0.0), (W, H1), (0.0, H1)]
    y2 = H1 + 4.0
    key = [(0.0, y2), (45.0, y2), (45.0, y2 + 20.0), (0.0, y2 + 20.0)]
    sq = [(50.0, y2), (70.0, y2), (70.0, y2 + 20.0), (50.0, y2 + 20.0)]
    figures("20", 56.5, y2 + 12.5, 5.0)
    off = lambda q: (q[0] + m, q[1] + m)
    return (W + 2 * m, y2 + 20.0 + 2 * m, [[off(q) for q in lp] for lp in (comb, key, sq)],
            [(off(a), off(b)) for a, b in score], sizes)


def burn_from_square(size):
    """The burn width from the test's 20 mm square: half of it is lost off each side. None if that
    can't be right."""
    k = round(20.0 - size, 2)
    return k if 0.0 <= k <= 0.8 else None


def slot_thickness(t, slot, kerf):
    """The width a slot must come out at to grip this material: the slot that gripped in the slot fit
    test plus the burn width. The measured thickness if there's no test for this material."""
    return slot + kerf if slot > 0 and abs(slot + kerf - t) <= 0.5 else t


def corner_step(opts, no):
    """The guide's words for putting the corners together."""
    how = opts.get('joints', 'finger')
    if how == 'mitre':
        return no + ("Walls: sand the back of each corner to 45 degrees (page 8, Corner jig, makes a jig that "
                     "does it) until the bevel just reaches the brick face, %.1f mm in. Tape the corners together on the "
                     "brick side, fold them round and glue them." % float(opts['thick']))
    if how == 'overlap':
        return no + "Walls: the end walls fit between the front and back - glue them square, on a flat board."
    if how == 'brick':
        return no + ("Walls: every other row of bricks at the corners locks into the next wall. Line the rows up, ease them together "
                     "and glue them square, on a flat board. The teeth are fine, so don't force them.")
    if how == 'none':
        return no + "Walls: glue them square, on a flat board."
    return no + "Walls: the fingers at the corners lock together - glue them square, on a flat board."


# ---- 2.9: a 45 degree sanding jig -----------------------------------------------------------------
JIG_DEFAULTS = dict(tilt=1.0, sw=0.0, sh=0.0, longest=0.0, stop=1.0, high=70.0, depth=145.0, width=230.0, disc=150.0, top=85.0, slot=1.0, slot_at=70.0, slot_w=15.7, slot_d=8.0)
JIG_GAP = 1.0                                               # between the jig and the disc
JIG_FENCE = 8.0


FENCE_W = 36.0
TAIL_W = 34.0


def fence_sizes(j, t, most=142.0):
    """3.3: the jig for a table that tilts down to 45 degrees. A bed with a fence down each side (4.0: as far apart as the
    widest wall, gable and all) that runs in the slot, or along the table's front edge on a lip, or is clamped still; or just
    a fence, two boards thick. The sizes are measured with the table tilted.
    half: the tallest corner that one side of the disc can take; corner: the tallest it takes, sliding if it slides."""
    r = j['disc'] / 2.0
    mid = j['top'] - r
    dz = max(abs(mid), abs(t * math.sqrt(2.0) - mid))
    half = (math.sqrt(r * r - dz * dz) if dz < r else 0.0) - 6.0
    gap, depth, stop = 1.5, j['depth'], int(j.get('stop') or 0)
    q_ = stop_sizes(dict(stop=stop, t=t))
    out = dict(t=t, tilt=True, edge=half, half=half, corner=half, gap=gap, lip=False, tail=0.0)
    if half < 15.0:
        out['why'] = "The disc is too small, or the table is too far from its middle."
        return out
    slot = bool(j.get('slot'))
    if slot:
        n = int((j['slot_d'] - 0.2) / t + 1e-6)
        if n < 1:
            out['why'] = "The slot isn't as deep as this wood is thick. Untick the slot."
        elif j['slot_w'] < t + 4.0:
            out['why'] = "The slot is too narrow for a strip of this wood."
    edge = min(j['high'], most - 2 * JIG_FENCE)
    lip_at = depth - gap + t + 3.0                          # how long the bed must be to carry a lip
    if slot or (stop and edge >= 40.0 and most + gap >= depth - 8.0):
        bed = dict(bed=True, edge=edge, wide=edge + 2 * JIG_FENCE, strips=min(max(n, 1), 4) if slot else 0, tail_w=TAIL_W, stop=0)
        bed['strip'] = bed['wide']
        need = j['slot_at'] + j['slot_w'] + 6.0 - gap if slot else 0.0
        long_ = max(need, min(90.0, depth - gap - 1.0))
        tail = min(most, depth - 1.0 - gap)                 # out to the table's front edge, for the clamp
        if stop and edge >= 40.0:
            long_ = max(long_, min(105.0, most, depth - gap - 18.0))
            bed['tail_w'] = min(60.0, edge - 4.0)
            wall_ = max(j.get('longest', 0.0), min(120.0, most - 62.0))     # no building loaded: room for a good long one
            past = max(depth - gap + 28.0, wall_ + 62.0, long_ + 34.0)
            if past > most >= depth - gap + 28.0 and most >= long_ + 34.0:
                past = most
            if past <= most:
                # 4.0: the tail goes on past the table, so the stop's clamped to the bed and moves with it
                tail = past
                long_ = max(long_, min(tail - 34.0, wall_ + 24.0))
                bed['ride'], bed['stop'] = True, stop
                bed['walls'] = (max(20.0, max(depth, gap + long_) + 12.0 - q_['block'] - q_['long']), gap + min(tail - 12.0 - q_['block'], long_ - 14.0))
            elif tail >= long_ + 5.0 and tail + gap >= depth - 8.0:
                # the block has to reach the table's front edge for the clamp: how long a wall can be
                bed['stop'] = stop
                bed['walls'] = (max(20.0, depth + 5.0 - q_['block'] - q_['long']), depth - 12.0 - q_['block'])
        if long_ > most or (slot and j['slot_at'] + j['slot_w'] > depth):
            out['why'] = out.get('why') or "The slot is off the end of the table, or too far from the disc for this sheet."
        if tail < long_ + 5.0:
            tail = 0.0
        if not slot and bed['stop'] and lip_at <= most:
            bed['lip'], tail = True, max(tail, lip_at)
        bed.update(long=long_, tail=tail)
        if slot or bed['stop']:
            out.update(bed)
            out['slides'] = slot or out['lip']
            out['corner'] = edge if out['slides'] else min(edge, half)
            return out
    out['lip'], out['open'] = lip_at <= most, True          # just a fence: nothing in a gable's way
    out['long'] = lip_at if out['lip'] else min(most, depth - 1.0 - gap)
    return out


STOP = dict(head=20.0, block=24.0, long=75.0, peg=36.0, peg_l=12.0, pin=54.0, tongue=64.0, tongue_w=18.0, back=1.0)


def stop_parts(z, t, w_slot):
    """3.7: the depth stop. A pusher goes behind the wall, its tongue over a block that's clamped to the
    table's edge. A peg in the block runs in a slot in the tongue: with the pin in, the wall is set just touching
    the disc; with it out, the pusher goes back 1 mm and forward by the thickness of the wood, no more.
    Distances in STOP are back from the pusher's front, with the pin in."""
    box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    q, w2, bw = STOP, STOP['tongue_w'] / 2.0, z['tail_w']
    a, b = q['peg'] - q['peg_l'] / 2.0, q['peg'] + q['peg_l'] / 2.0
    run = t + 0.25                                          # the peg slides along this one
    tongue = [box(0, 0, q['tongue'], 2 * w2),
              box(a - q['back'], w2 - run / 2, b + t, w2 + run / 2),
              box(q['pin'] - w_slot / 2, w2 - 5.1, q['pin'] + w_slot / 2, w2 + 5.1)]
    o, m = q['block'], bw / 2.0
    block = [box(0, 0, q['long'], bw), box(a - o, m - w_slot / 2, b - o, m + w_slot / 2),
             box(q['pin'] - o - w_slot / 2, m - 5.1, q['pin'] - o + w_slot / 2, m + 5.1)]
    return [("Pusher", [box(0, 0, q['head'], z['edge'] - 1.0)]), ("Pusher tongue", tongue), ("Stop block", block),
            ("Peg", [box(0, 0, q['peg_l'], 2 * t - 0.2)]), ("Set pin", [box(0, 0, 10.0, 2 * t + 14.0)])]


PRINT = dict(block=6.0, tongue=5.0, clear=0.3, pocket=3.5, bolt=4.0, hole=4.4, grip=4.1, head=9.0,
             post=(6.0, 12.0, 12.0, 6.35), win_w=14.0,      # the post: how far along the block, long, wide, high
             cap=(11.0, 22.0, 2.5, 1.0, 12.4),              # long, wide, thick over the post, how far its sides come down, room for the post
             finger=(1.6, 1.2, 0.35), set_w=12.0,           # the springy fingers: how thick, the slit behind, how hard they press
             rail=(48.0, 4.0, 4.5, 0.15))                   # how long, wide and high, and the gap to the pusher's arm


def stop_sizes(z):
    """The depth stop's sizes, back from the pusher's front as it's set. 4.9: the printed one has a post on its block,
    standing in a window in the pusher's arm. The window's back edge comes up against the back of the post: that's the
    stop. A bit of the wood stood between the two while it's set leaves exactly the wood's thickness to go."""
    if z.get('stop') != 2:
        return STOP
    room = max(7.5, z['t'] + 1.5)                           # how far back the pusher goes: enough for the bit of wood
    return dict(head=20.0, block=21.0 + room - z['t'], long=75.0 + room - 7.5, tongue=70.5 + room, tongue_w=26.0, room=room,
                win=(26.5, 39.0 + room))


def _ring(x, y, d, n=40):
    return [(x + d / 2.0 * math.cos(2 * math.pi * k / n), y + d / 2.0 * math.sin(2 * math.pi * k / n)) for k in range(n)]


def plate_size(t):
    """How a thickness reads: 3, 2.8, 2.75."""
    return ("%.2f" % t).rstrip('0').rstrip('.')


def stop_prints(z, t):
    """3.7: the depth stop as parts to 3D print, held by a 4 mm bolt: {name: [(loops, from, to)]}, each
    the way up it prints (no supports)."""
    q, P = stop_sizes(z), PRINT
    box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    ring = _ring
    W, bw = z['edge'] - 1.0, z['tail_w']
    m, tw = W / 2.0, q['tongue_w'] / 2.0
    e, T = q['room'] - 7.5, m + tw
    ft, fs, press = P['finger']
    rl, rw, rh, rg = P['rail']
    b_ = rg + press                                         # how far a finger's tip stands out
    # the pusher, upside down: its arm, then the head standing on it. Two fingers cut in one edge press on a rail
    side = [(29.8, T), (29.8, T - ft - fs), (47.0, T - ft - fs), (47.0, T - ft), (31.0, T - ft), (31.0, T), (32.0, T + b_), (34.0, T + b_), (36.5, T),
            (60.5, T), (63.0, T + b_), (65.0, T + b_), (66.0, T), (66.0, T - ft), (50.0, T - ft), (50.0, T - ft - fs), (67.2, T - ft - fs), (67.2, T)]
    arm = [(0, 0), (q['head'], 0), (q['head'], m - tw), (q['tongue'], m - tw), (q['tongue'], T)] + \
          [(x + e, y) for x, y in side[::-1]] + [(q['head'], T), (q['head'], W), (0, W)]
    ww = P['win_w'] / 2.0
    pusher = [([arm, box(q['win'][0], m - ww, q['win'][1], m + ww)], 0.0, P['tongue']),
              ([box(0, 0, q['head'], W)], P['tongue'], P['tongue'] + P['clear'] + P['block'] - 0.2)]
    n = bw / 2.0
    # the block, the way up it's used: the bolt's head goes in the pocket underneath. The pocket's roof closes in
    # steps, straight across, then square, then round, so it prints in thin air with no supports
    px, pl, pw, ph = P['post']
    x_, h, d, g = px + pl / 2.0, P['grip'] / 2.0, P['head'] / 2.0, P['pocket'] + 0.3
    out_ = box(0, 0, q['long'], bw)
    a_ = math.asin(h / d)
    arc = lambda c: [(x_ + d * math.cos(c - a_ + a_ * k / 5.0), n + d * math.sin(c - a_ + a_ * k / 5.0)) for k in range(11)]
    block = [([out_, ring(x_, n, P['head'])], 0.0, g), ([out_, arc(0.0) + arc(math.pi)], g, g + 0.4),
             ([out_, box(x_ - h, n - h, x_ + h, n + h)], g + 0.4, g + 0.8), ([out_, ring(x_, n, P['grip'])], g + 0.8, P['block']),
             ([box(px, n - pw / 2.0, px + pl, n + pw / 2.0), ring(x_, n, P['hole'])], P['block'], P['block'] + ph)]
    # 4.8: a rail each side of the pusher's arm keeps it straight. Their tops lean back, to let the fingers in
    for k in (-1, 1):
        for a, b, off in ((0.0, rh - 1.2, 0.0), (rh - 1.2, rh - 0.6, 0.4), (rh - 0.6, rh, 0.8)):
            u, v = sorted((n + k * (tw + rg + off), n + k * (tw + rg + rw)))
            block.append(([box(0, u, rl, v)], P['block'] + a, P['block'] + b))
    # the cap, upside down: it's done up tight on the post, its two sides just clear of the arm
    cl, cw, ct, cd, cg = P['cap']
    cap = [([box(0, 0, cl, cw), ring(cl / 2.0, cw / 2.0, P['hole'])], 0.0, ct)] + \
          [([box(0, u, cl, v)], ct, ct + cd) for u, v in ((0.0, (cw - cg) / 2.0), ((cw + cg) / 2.0, cw))]
    return {"Depth stop - pusher": pusher, "Depth stop - block": block, "Depth stop - cap": cap}


def triangles(loops):
    """An outline with holes cut into triangles (ears clipped, each hole joined on by a bridge)."""
    outer = [tuple(p) for p in loops[0]]
    if area2(outer) < 0:
        outer = outer[::-1]
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    for h in sorted(loops[1:], key=lambda q: -max(p[0] for p in q)):
        h = [tuple(p) for p in h]
        if area2(h) > 0:
            h = h[::-1]
        i = max(range(len(h)), key=lambda k: h[k][0])
        M = h[i]
        # joined to the nearest corner it can see, from the inside of that corner
        rest = [q for q in loops[1:]]
        walls = [(outer[k], outer[(k + 1) % len(outer)]) for k in range(len(outer))] + \
                [(q[k], q[(k + 1) % len(q)]) for q in rest for k in range(len(q))]

        def sees(k):
            P_, a, b = outer[k], outer[k - 1], outer[(k + 1) % len(outer)]
            l_, r_ = cross(P_, b, M) > 1e-9, cross(a, P_, M) > 1e-9
            if not ((l_ and r_) if cross(a, P_, b) > 0 else (l_ or r_)):
                return False
            for u, v in walls:
                if P_ in (tuple(u), tuple(v)) or M in (tuple(u), tuple(v)):
                    continue
                if cross(M, P_, u) * cross(M, P_, v) <= 0 and cross(u, v, M) * cross(u, v, P_) <= 0:
                    return False
            return True
        k2 = next(k for k in sorted(range(len(outer)), key=lambda k: (outer[k][0] - M[0]) ** 2 + (outer[k][1] - M[1]) ** 2)
                  if sees(k))
        outer = outer[:k2 + 1] + h[i:] + h[:i + 1] + outer[k2:]
    idx, out = list(range(len(outer))), []
    while len(idx) > 3:
        for n in range(len(idx)):
            a, b, c = outer[idx[n - 1]], outer[idx[n]], outer[idx[(n + 1) % len(idx)]]
            if cross(a, b, c) <= 1e-9:
                continue
            if any(outer[q] not in (a, b, c) and _in_tri(outer[q], a, b, c) for q in idx):
                continue
            out.append((a, b, c))
            idx.pop(n)
            break
        else:
            n = min(range(len(idx)), key=lambda n: abs(cross(outer[idx[n - 1]], outer[idx[n]], outer[idx[(n + 1) % len(idx)]])))
            idx.pop(n)                                      # a flat corner: nothing to cut
    out.append(tuple(outer[q] for q in idx))
    return out


def _in_tri(p, a, b, c):
    s_ = [(v[0] - u[0]) * (p[1] - u[1]) - (v[1] - u[1]) * (p[0] - u[0]) for u, v in ((a, b), (b, c), (c, a))]
    return min(s_) >= -1e-9 or max(s_) <= 1e-9


def write_stl(path, layers):
    """A part as slabs, one on the next, in mm."""
    import struct
    tris = []
    for loops, z0, z1 in layers:
        z0 = max(0.0, z0 - 0.2)                             # let into the slab below, so they're one solid when sliced
        for a, b, c in triangles(loops):
            tris.append(((a[0], a[1], z1), (b[0], b[1], z1), (c[0], c[1], z1)))
            tris.append(((c[0], c[1], z0), (b[0], b[1], z0), (a[0], a[1], z0)))
        for k, lp in enumerate(loops):
            lp = lp if (area2(lp) > 0) == (k == 0) else lp[::-1]
            for n, a in enumerate(lp):
                b = lp[(n + 1) % len(lp)]
                tris.append(((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1)))
                tris.append(((a[0], a[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)))
    with open(path, "wb") as fh:
        fh.write(b"3D Laser Cut - depth stop, in mm".ljust(80, b" ") + struct.pack("<I", len(tris)))
        for a, b, c in tris:
            u, v = v_sub(b, a), v_sub(c, a)
            nn = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
            ln = math.sqrt(sum(q * q for q in nn)) or 1.0
            fh.write(struct.pack("<12fH", *([q / ln for q in nn] + list(a) + list(b) + list(c) + [0])))


def fence_parts(j, z, t, w_slot):
    """The fence's pieces: [(name, loops)], x out from the disc along the table."""
    box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    L, g, kl = z['long'], 0.1, 9.0
    ys = (8.0, FENCE_W - 8.0)
    top = [box(0, 0, L, FENCE_W)]
    out = []
    if z.get('bed'):
        W, kl = z['wide'], 12.0
        xk = j['slot_at'] - z['gap'] + j['slot_w'] / 2.0
        if not z['strips']:                                 # no slot: a lip may hook its tail over the table's front edge
            xk, kl = j['depth'] - z['gap'] + t / 2.0, 9.0
        ys = (W * 0.2, W * 0.8) if z['strips'] else (W / 2 - z['tail_w'] / 2 + 10.0, W / 2 + z['tail_w'] / 2 - 10.0) if z['lip'] else ()
        sw = j['slot_w'] - 0.3
        bed = box(0, 0, L, W)
        if z.get('tail'):
            bed = [(0, 0), (L, 0), (L, W / 2 - z['tail_w'] / 2), (z['tail'], W / 2 - z['tail_w'] / 2), (z['tail'], W / 2 + z['tail_w'] / 2),
                   (L, W / 2 + z['tail_w'] / 2), (L, W), (0, W)]
        out.append(("Bed", [bed] + [box(xk - w_slot / 2, y - kl / 2 - g, xk + w_slot / 2, y + kl / 2 + g) for y in ys]))
        out += [("Fence", [box(0, 0, L, JIG_FENCE)])] * 2
        out += [("Slot strip", [box(0, 0, W, sw)] + [box(y - kl / 2 - g, sw / 2 - w_slot / 2, y + kl / 2 + g, sw / 2 + w_slot / 2)
                                                     for y in ys])] * z['strips']
        if z['strips']:
            out += [("Key", [box(0, 0, kl, (z['strips'] + 1) * t - 0.3)])] * 2
        elif z['lip']:
            ll, dp, o = z['tail_w'], t - 0.3, (z['tail_w'] - W) / 2.0
            lip = [(0, 0), (ll, 0), (ll, 12.0)]
            for y in ys[::-1]:
                lip += [(o + y + kl / 2, 12.0), (o + y + kl / 2, 12.0 + dp), (o + y - kl / 2, 12.0 + dp), (o + y - kl / 2, 12.0)]
            out.append(("Lip", [lip + [(0, 12.0)]]))
        if z.get('stop') == 1:
            out += stop_parts(z, t, w_slot)
        elif z.get('stop'):
            out.append(("Set piece", [box(0, 0, PRINT['set_w'], 40.0)]))
    elif j.get('slot'):
        xk = j['slot_at'] - z['gap'] + j['slot_w'] / 2.0
        top += [box(xk - w_slot / 2, y - kl / 2 - g, xk + w_slot / 2, y + kl / 2 + g) for y in ys]
        out += [("Fence", top)] * 2
        sw, sl = j['slot_w'] - 0.3, z['strip']
        o = (sl - FENCE_W) / 2.0
        out += [("Slot strip", [box(0, 0, sl, sw)] + [box(o + y - kl / 2 - g, sw / 2 - w_slot / 2, o + y + kl / 2 + g,
                                                          sw / 2 + w_slot / 2) for y in ys])] * z['strips']
        out += [("Key", [box(0, 0, kl, (z['strips'] + 2) * t - 0.3)])] * 2
    elif z['lip']:
        xl = j['depth'] - z['gap'] + t / 2.0
        top += [box(xl - w_slot / 2, y - kl / 2 - g, xl + w_slot / 2, y + kl / 2 + g) for y in ys]
        out += [("Fence", top)] * 2
        ll, dp = 100.0, 2 * t - 0.3
        o = (ll - FENCE_W) / 2.0
        lip = [(0, 0), (ll, 0), (ll, 12.0)]
        for y in ys[::-1]:
            lip += [(o + y + kl / 2, 12.0), (o + y + kl / 2, 12.0 + dp), (o + y - kl / 2, 12.0 + dp), (o + y - kl / 2, 12.0)]
        out.append(("Lip", [lip + [(0, 12.0)]]))
    else:
        out += [("Fence", top)] * 2
    return out


def shown_wall(z):
    """How long a wall the pictures show on the bed."""
    e_ = min(z['long'] + 6.0, 85.0)
    return min(max(e_, z['walls'][0] + 2.0), z['walls'][1]) if z.get('stop') else e_


def fence_side(j, z, t, low):
    """The tilted table and the fence from the side, as [(what, points)], x out from the disc's face and
    y up from where the table meets it."""
    r2 = math.sqrt(2.0)
    T = lambda s_, h: ((s_ + h) / r2, (h - s_) / r2)         # s_ down the table, h up off it
    bx = lambda a, h0, b, h1: [T(a, h0), T(b, h0), T(b, h1), T(a, h1)]
    d, sa, sb = j['depth'], j['slot_at'], j['slot_at'] + j['slot_w']
    tb = [T(1.0, 0), T(low + 1.5, -low), T(d, -low), T(d, 0)]
    if j.get('slot') and sb < d:
        tb += [T(sb, 0), T(sb, -j['slot_d']), T(sa, -j['slot_d']), T(sa, 0)]
    out = [("table", tb)]
    if z.get('why'):
        return out
    for q in range(z.get('strips', 0)):
        out.append(("wood", bx(sa + .15, -(q + 1) * t, sb - .15, -q * t)))
    if z.get('lip'):
        out.append(("wood", bx(d, -12, d + t, 0)))
    for q in (0, 1):
        out.append(("wood", bx(z['gap'], q * t, z['gap'] + z['long'], (q + 1) * t)))
    if z.get('tail'):
        out.append(("wood", bx(z['gap'] + z['long'] - 1, 0, z['gap'] + z['tail'], t)))
    if z.get('bed'):
        e_ = shown_wall(z)
        out.append(("wall", [T(-t, t), T(e_, t), T(e_, 2 * t), T(-2 * t, 2 * t)]))
        if z.get('stop'):
            q = stop_sizes(z)
            if z['stop'] == 2:
                P = PRINT
                h1, h2 = t + P['block'], t + P['block'] + P['clear']
                px, pl, _pw, ph = P['post']
                xp, h3 = e_ + q['block'] + px, h2 + P['tongue']
                out.append(("rail", bx(e_ + q['block'], h1, e_ + q['block'] + P['rail'][0], h1 + P['rail'][2])))
                out.append(("print", bx(e_ + q['block'], t, e_ + q['block'] + q['long'], h1)))
                out.append(("print", bx(xp, h1, xp + pl, h1 + ph)))
                out.append(("arm", bx(e_, t + 0.2, e_ + q['head'], h3)))
                out.append(("arm", bx(e_ + q['head'], h2, e_ + q['win'][0], h3)))
                out.append(("arm", bx(e_ + q['win'][1], h2, e_ + q['tongue'], h3)))
                out.append(("wood", bx(e_ + q['win'][1] - t, h1, e_ + q['win'][1], h1 + 40.0)))      # the bit of wood that sets it
                top_ = h1 + ph + P['cap'][2]
                xb = xp + pl / 2.0
                out.append(("bolt", bx(xb - 2.0, t + 1.0, xb + 2.0, top_ + 7.0)))
                out.append(("plate", bx(xb - P['cap'][0] / 2, h1 + ph - P['cap'][3], xb + P['cap'][0] / 2, top_)))
                out.append(("bolt", bx(xb - 4, top_, xb + 4, top_ + 3.0)))
                return out
            out.append(("wood", bx(e_ + q['block'], t, e_ + q['block'] + q['long'], 2 * t)))
            out.append(("wood", bx(e_, t, e_ + q['head'], 2 * t)))
            out.append(("wood", bx(e_, 2 * t, e_ + q['tongue'], 3 * t)))
            out.append(("wood", bx(e_ + q['pin'] - t / 2, t, e_ + q['pin'] + t / 2, 3 * t + 14.0)))
        return out
    out.append(("wall", [(0.0, 0.0), T(min(95.0, d * 0.66), 0), T(min(95.0, d * 0.66), t), (0.0, t * r2)]))
    return out


def jig_sizes(j, t, most=142.0):
    """The jig's sizes for a disc sander: depth (its table, disc to outer edge), width (of the table),
    disc (across), top (of the disc above the table), and for a table with a slot for a mitre guide slot,
    slot_at (disc to its near side), slot_w (its width) and slot_d (how deep), all mm; t: the
    wood's thickness; most: the longest piece that fits the sheet. -> dict, 'why' if it can't be made."""
    if j.get('tilt'):
        return fence_sizes(j, t, most)
    r2 = math.sqrt(2.0)
    z = t + t / r2                                          # where a wall's edge meets the disc
    r = j['disc'] / 2.0
    mid = j['top'] - r                                      # the disc's centre above the table
    dz = max(abs(z - mid), abs(z + 1.5 * t - mid))
    half = math.sqrt(r * r - dz * dz) if dz < r else 0.0
    corner = min(half - 3.0 - JIG_FENCE / 2.0, most - 2 * JIG_FENCE - 2.0)
    edge = max(corner, min(j.get('high', 0.0), most - 2 * JIG_FENCE - 2.0, j['width'] / 2.0 - 12.0))
    toe = JIG_GAP + t / r2                                  # the ramp's bottom corner, out from the disc
    ramp = min(90.0, most, (j['depth'] - toe - 2.0) * r2)
    out = dict(t=t, edge=edge, corner=corner, half=corner, ramp=ramp, toe=toe, wide=edge + 2 * JIG_FENCE)
    if corner < 15.0:
        out['why'] = "The disc is too small, or its centre is too far from the table's height."
        return out
    if ramp < 35.0:
        out['why'] = "The table isn't deep enough for a ramp."
        return out
    ear = max(0.0, min(15.0, j['width'] / 2.0 - half - JIG_FENCE, (most - out['wide']) / 2.0))
    if j.get('slot'):
        ear = min(ear, 4.0)                                 # the tail takes the clamps
    out['base_w'] = out['wide'] + 2 * ear
    out['foot'] = toe + ramp / r2
    if j.get('slot'):
        n = int((j['slot_d'] - 0.2) / t + 1e-6)             # strips of the wood that fit in its depth
        if n < 1:
            out['why'] = "The slot isn't as deep as this wood is thick. Untick the slot."
            return out
        if j['slot_w'] < t + 4.0:
            out['why'] = "The slot is too narrow for a strip of this wood."
            return out
        out['strips'], out['lip'] = min(n, 4), False
        out['base_d'] = max(out['foot'] + 2.0, j['slot_at'] + j['slot_w'] + 6.0) - JIG_GAP
        # a tail back to the table's edge, to clamp
        out['tail'] = min(most, j['depth'] - 1.0 - JIG_GAP)
        if out['base_d'] > most:
            out['why'] = "The slot is too far from the disc for this sheet. Untick the slot."
        elif out['tail'] < out['base_d'] + 8.0:
            out['tail'] = 0.0
        return out
    out['lip'] = j['depth'] - JIG_GAP + t <= most           # a strip that hooks over the table's outer edge
    out['base_d'] = j['depth'] - JIG_GAP + t if out['lip'] else min(most, toe + ramp / r2 + 25.0)
    return out


def ramp_parts(j, z, t, w_slot):
    """The ramp jig's pieces: ([(name, loops)], how many supports)."""
    r2 = math.sqrt(2.0)
    W, L, D, BW = z['wide'], z['ramp'], z['base_d'], z['base_w']
    n = 2 if W < 90 else 3 + int(max(0.0, W - 130.0) / 60.0)
    ys = [8.0 + (W - 16.0) * k / (n - 1) for k in range(n)]     # across the ramp
    ear = (BW - W) / 2.0
    s = L * 0.97                                            # a support's slope
    tab, deep = min(12.0, 0.16 * L), t - 0.15
    box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    b_at = [0.30 * s / r2, 0.75 * s / r2]                   # the tabs' middles, along the bottom
    h_at = [0.28 * s, 0.74 * s]                             # and up the slope
    g = 0.1
    base = [box(0, 0, D, BW)]                               # x: out from the disc
    base += [box(z['toe'] - JIG_GAP + q - tab / 2 - g, ear + y - w_slot / 2, z['toe'] - JIG_GAP + q + tab / 2 + g,
                 ear + y + w_slot / 2) for y in ys for q in b_at]
    if z.get('strips'):
        if z['tail']:
            h_ = min(20.0, BW / 2.0 - 4.0)
            base[0] = [(0, 0), (D, 0), (D, BW / 2 - h_), (z['tail'], BW / 2 - h_), (z['tail'], BW / 2 + h_), (D, BW / 2 + h_),
                       (D, BW), (0, BW)]
        # keys through the base and the strips under it hold them exactly in line with the slot
        xk, kl = j['slot_at'] - JIG_GAP + j['slot_w'] / 2.0, 12.0
        sup = [bounds2([q]) for q in base[1:]]
        free = [y for y in [BW * q / 40.0 for q in range(4, 37)] if y - kl / 2 > 4 and y + kl / 2 < BW - 4 and not any(
            b_[0] - 2 < xk + w_slot / 2 and b_[2] + 2 > xk - w_slot / 2 and b_[1] - 2 < y + kl / 2 and b_[3] + 2 > y - kl / 2
            for b_ in sup)]
        keys = [free[0], free[-1]]
        base += [box(xk - w_slot / 2, y - kl / 2 - g, xk + w_slot / 2, y + kl / 2 + g) for y in keys]
        sw = j['slot_w'] - 0.3
        strip = [box(0, 0, BW, sw)] + [box(y - kl / 2 - g, sw / 2 - w_slot / 2, y + kl / 2 + g, sw / 2 + w_slot / 2) for y in keys]
        more = [("Slot strip", strip)] * z['strips'] + [("Key", [box(0, 0, kl, (z['strips'] + 1) * t - 0.3)])] * 2
    else:
        more = []
    if z['lip']:
        # the lip's inside face sits on the table's outer edge
        xl = j['depth'] - JIG_GAP + t / 2.0
        base = [box(0, 0, D + 3.0, BW)] + base[1:]
        base += [box(xl - w_slot / 2, BW * q - tab / 2 - g, xl + w_slot / 2, BW * q + tab / 2 + g) for q in (0.2, 0.8)]
    ramp = [box(0, 0, L, W)] + [box(q - tab / 2 - g, y - w_slot / 2, q + tab / 2 + g, y + w_slot / 2)
                                for y in ys for q in h_at]
    B = s / r2
    up = lambda a, o=0.0: (a / r2 - o / r2, a / r2 + o / r2)     # a up the slope, o out of it
    tri = [(3.0, 0.0)]
    for q in b_at:
        tri += [(q - tab / 2, 0.0), (q - tab / 2, -deep), (q + tab / 2, -deep), (q + tab / 2, 0.0)]
    tri += [(B, 0.0), (B, B)]
    for q in h_at[::-1]:
        tri += [up(q + tab / 2), up(q + tab / 2, deep), up(q - tab / 2, deep), up(q - tab / 2)]
    tri += [(3.0, 3.0)]
    out = [("Base", base)] + [("Support", [tri])] * n + [("Ramp", ramp), ("Fence", [box(0, 0, L - t - 1.0, JIG_FENCE)]), ("Fence", [box(0, 0, L - t - 1.0, JIG_FENCE)])]   # short of the disc
    if z['lip']:
        lip = [(0, 0), (BW, 0)]
        lip += [(BW, 12.0)]
        for q in (0.8, 0.2):
            lip += [(BW * q + tab / 2, 12.0), (BW * q + tab / 2, 12.0 + deep), (BW * q - tab / 2, 12.0 + deep),
                    (BW * q - tab / 2, 12.0)]
        lip += [(0, 12.0)]
        out.append(("Lip", [lip]))
    out += more
    return out, n


def gauge_shape():
    """The angle gauge: corners of 90, 45, 135 and 90 degrees, a small round bite out of each so it sits on
    its two edges and never on the corner itself."""
    pts = [(0.0, 0.0), (70.0, 0.0), (40.0, 30.0), (0.0, 30.0)]
    bites = [[(x + r_ * math.cos(math.pi * k / 24.0), y + r_ * math.sin(math.pi * k / 24.0)) for k in range(48)]
             for (x, y), r_ in zip(pts, (2.5, 4.0, 2.5, 2.5))]
    return cut_out([pts], bites)


def gauge_sheet(kerf, w=78.0, h=38.0):
    """The gauge on its own small sheet, laid out like the others."""
    cut = grow_shape(gauge_shape(), kerf / 2.0) if kerf > 0 else gauge_shape()
    x0, y0, x1, y1 = bounds2(cut)
    return [[(x - x0, y - y0) for x, y in lp] for lp in cut], gauge_marks(x0, y0), x1 - x0, y1 - y0


def gauge_marks(x0=0.0, y0=0.0):
    marks = []
    for tx, gx, gy in (("90", 4, 4), ("45", 45, 4), ("135", 25, 21), ("90", 4, 21)):
        for ch in tx:
            ln, w_ = number_lines(ch, 0.0, 0.0, 5.0)
            marks += [((gx + a_[0] - x0, gy + a_[1] - y0), (gx + b_[0] - x0, gy + b_[1] - y0)) for a_, b_ in ln]
            gx += w_ + 1.0
    return marks


def jig_etch(z, nm, no, cut, nos, taken):
    """4.2: what's etched on one of the jig's parts: its number and name, where it goes, and lines to glue to.
    nos: {name: [numbers]}."""
    x0, y0, x1, y1 = bounds2(cut)
    n = lambda q: " ".join(nos.get(q, []))
    first = lambda q: (nos.get(q) or [""])[0]
    out, mid, bed = [], (y0 + y1) / 2.0, z.get('bed')
    add = lambda tries, **k: out.extend(etch(cut, tries, taken, **k))
    if nm == "Bed":
        L, W = x0 + z['long'], y1 - y0
        for q, f in zip((y0 + JIG_FENCE, y1 - JIG_FENCE), nos["Fence"]):
            out.append(((x0 + 1.0, q), (L - 1.0, q)))       # the fence is glued outside this line
            at = (x0 + z['long'] / 2.0, q - JIG_FENCE / 2.0 if q < mid else q + JIG_FENCE / 2.0)
            add([["GLUE FENCE %s HERE" % f], ["FENCE %s" % f]], at=at, turns=(0,), sizes=(3.0, 2.6))
        for q in (y0, y1 - JIG_FENCE):
            taken.append((x0, q, L, q + JIG_FENCE))
        add([["DISC THIS END"]], at=(x0 + 4.0, mid), turns=(1,), sizes=(4.0, 3.0))
        add([["%s BED" % no, "THIS SIDE UP"]], at=(x0 + z['long'] * 0.35, mid), turns=(1,), sizes=(5.0, 4.0, 3.0))
        if z['strips']:
            add([["GLUE STRIPS %s UNDERNEATH" % n("Slot strip"), "KEYS %s DOWN THROUGH THE SLOTS" % n("Key")],
                 ["STRIPS %s UNDERNEATH" % n("Slot strip"), "KEYS %s IN SLOTS" % n("Key")]], at=(x0 + z['long'] * 0.55, mid), turns=(1,))
        elif z.get('lip'):
            add([["LIP %s UNDERNEATH" % n("Lip"), "TABS UP THROUGH SLOTS"], ["LIP %s UNDER" % n("Lip")]], at=(x1 - 12.0, mid), turns=(1,))
        if z.get('tail'):
            add([["CLAMP HERE"]], at=(x1 - 5.0, mid), turns=(1,))
    elif nm == "Fence" and bed:
        add([["%s FENCE - GLUE ON TOP OF BED %s ALONG ITS EDGE" % (no, n("Bed"))], ["%s FENCE - GLUE ON BED %s" % (no, n("Bed"))]], turns=(0,))
    elif nm == "Fence" and z.get('tilt'):
        add([["DISC THIS END"]], at=(x0 + 4.0, mid), turns=(1,), sizes=(2.6, 2.2))
        add([["%s FENCE" % no, "GLUE %s TOGETHER" % n("Fence").replace(" ", " AND ")]], turns=(0,))
    elif nm == "Fence":
        add([["%s FENCE - GLUE ON RAMP %s LEVEL WITH ITS TOP" % (no, n("Ramp"))], ["%s FENCE - GLUE ON RAMP %s" % (no, n("Ramp"))],
             ["%s FENCE - ON %s" % (no, n("Ramp"))]], turns=(0,))
    elif nm == "Slot strip":
        add([["%s SLOT STRIP - GLUE UNDER %s %s" % (no, "BED" if bed else "BASE" if nos.get("Base") else "FENCE",
                                                    first("Bed") or first("Base") or first("Fence"))], ["%s SLOT STRIP" % no]], turns=(0,))
    elif nm == "Lip":
        add([["%s LIP - UNDER %s, TABS UP" % (no, first("Bed") or first("Base") or first("Fence"))], ["%s LIP" % no]], turns=(0,))
    elif nm == "Pusher":
        w2 = STOP['tongue_w'] / 2.0
        out += [((x0 + 1.0, q), (x1 - 1.0, q)) for q in (mid - w2, mid + w2)]     # the tongue goes between these
        taken.append((x0, mid - w2, x1, mid + w2))
        add([["%s PUSHER" % no]], at=(x0 + 10.0, mid + w2 + 12.0), turns=(1, 0))
        add([["GLUE TONGUE", "%s HERE" % n("Pusher tongue")], ["TONGUE", n("Pusher tongue")]], at=(x0 + 10.0, mid - w2 - 12.0), turns=(1, 0))
    elif nm == "Pusher tongue":
        add([["%s TONGUE" % no, "GLUE ON", "PUSHER %s" % n("Pusher")], ["%s TONGUE" % no]], at=(x0 + 10.0, mid), turns=(1,), sizes=(2.6, 2.2, 1.8))
    elif nm == "Stop block":
        add([["GLUE PEG %s IN THE LONG SLOT" % n("Peg"), "STANDING UP"], ["PEG %s HERE" % n("Peg")]], at=(x0 + 22.0, mid), turns=(1,))
        add([["%s STOP BLOCK" % no]], at=(x0 + 45.0, mid), turns=(1,), sizes=(4.0, 3.0))
        add([["CLAMP HERE"]], at=(x1 - 12.0, mid), turns=(1,))
    elif nm == "Set pin":
        add([[no, "PIN"], [no]], at=((x0 + x1) / 2.0, y1 - 6.0), turns=(0,))
    elif nm == "Set piece":
        add([["%s SET PIECE" % no, "FOR DEPTH STOP"], ["%s SET PIECE" % no], [no]], turns=(1, 0))
    elif nm == "Angle gauge":
        add([["%s ANGLE GAUGE" % no], ["%s GAUGE" % no], [no]])
    elif nm == "Base":
        add([["DISC THIS END"]], at=(x0 + 3.0, mid), turns=(1,))
        add([["%s BASE - THIS SIDE UP" % no], ["%s BASE" % no]], turns=(1, 0))
        add([["SUPPORTS %s IN THE SLOTS" % n("Support")]], turns=(1, 0))
    elif nm == "Ramp":
        add([["%s RAMP - THIS SIDE UP" % no], ["%s RAMP" % no]], turns=(1, 0))
        add([["FENCES %s ON TOP" % n("Fence")]], turns=(1, 0))
    elif nm == "Support":
        add([["%s SUPPORT" % no, "GLUE IN BASE %s" % n("Base")], ["%s SUPPORT" % no], [no]], turns=(0,))
    else:                                                   # keys, the peg
        add([["%s %s" % (no, nm)], [no, nm], [no]], turns=(0,))
    return out


def jig_parts(j, t, w_slot, kerf, most=142.0):
    """The sanding jig's pieces, ready to lay out: a base, 2 or 3 sloping supports, the ramp, two fences, a lip
    and a set square (sheet mm, y up)."""
    z = jig_sizes(j, t, most)
    if z.get('why'):
        return z, []
    if z.get('tilt'):
        out, n = fence_parts(j, z, t, w_slot), 0
    else:
        out, n = ramp_parts(j, z, t, w_slot)
    # corners of 90, 45, 135 and 90 degrees: sets the table, checks the ramp and the finished corners
    out.append(("Angle gauge", gauge_shape()))
    parts, nos = [], {}
    for k, (nm, _c) in enumerate(out):
        nos.setdefault(nm, []).append("J%d" % (k + 1))
    for k, (nm, cut) in enumerate(out):
        if kerf > 0:
            cut = grow_shape(cut, kerf / 2.0)
        x0, y0, x1, y1 = bounds2(cut)
        marks = []
        if nm == "Angle gauge":
            marks = gauge_marks(x0, y0)
        cut = [[(x - x0, y - y0) for x, y in lp] for lp in cut]
        taken = [(min(a[0], b[0]) - 0.6, min(a[1], b[1]) - 0.6, max(a[0], b[0]) + 0.6, max(a[1], b[1]) + 0.6) for a, b in marks]
        marks = marks + jig_etch(z, nm, "J%d" % (k + 1), cut, nos, taken)
        parts.append({'name': nm, 'kind': 'main', 'cut': cut, 'score': marks, 'etched': True, 'piece': -1, 'what': 'jig', 'w': x1 - x0, 'h': y1 - y0, 'no': "J%d" % (k + 1)})
    z['n'] = n
    return z, parts


JIG_KEY = "ed3d_sanding_jig"           # on the jig's group in the model, so it's found again


def _prism(loops, h, o=(0.0, 0.0, 0.0), X=(1.0, 0.0, 0.0), Y=(0.0, 1.0, 0.0), Z=(0.0, 0.0, 1.0)):
    """A flat shape h thick as [(outline, holes)], stood where the axes X, Y, Z from o put it."""
    lps = [[tuple(q[:2]) for q in lp] for lp in loops]
    lps = [lp if (area2(lp) > 0) == (k == 0) else lp[::-1] for k, lp in enumerate(lps)]
    at = lambda q, w: tuple(o[k] + X[k] * q[0] + Y[k] * q[1] + Z[k] * w for k in range(3))
    faces = [([at(q, h) for q in lps[0]], [[at(q, h) for q in lp] for lp in lps[1:]]),
             ([at(q, 0.0) for q in lps[0][::-1]], [[at(q, 0.0) for q in lp[::-1]] for lp in lps[1:]])]
    for lp in lps:
        for a, b in zip(lp, lp[1:] + lp[:1]):
            faces.append(([at(a, 0.0), at(b, 0.0), at(b, h), at(a, h)], []))
    return faces


def jig_solids(j, t, most=142.0, tall=0.0, widest=0.0):
    """4.6: the jig put together on the sander, in metres, z up: (sizes, [(name, colour, faces, just for show?)])."""
    z, parts = jig_parts(j, t, t, 0.0, most)
    if not parts:
        return z, []
    ply, blue, dark, orange, steel = (0.87, 0.74, 0.50), (0.45, 0.66, 0.86), (0.24, 0.43, 0.62), (0.95, 0.56, 0.20), (0.78, 0.80, 0.83)
    out, r2 = [], math.sqrt(2.0)
    W, seen = z.get('wide', FENCE_W), {}
    ex, ey, ez = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
    gap = z.get('gap', JIG_GAP)
    ear = (z['base_w'] - W) / 2.0 if z.get('base_w') else 0.0
    q = stop_sizes(z)
    p = shown_wall(z) if z.get('bed') else 0.0
    mid = W / 2.0
    keyholes = []
    n_sup = max(2, sum(1 for x in parts if x['name'] == "Support"))
    for x in parts:
        nm, c = x['name'], x['cut']
        k = seen[nm] = seen.get(nm, -1) + 1
        f = None
        if nm in ("Bed", "Base"):
            f = _prism(c, t, (gap, 0.0, 0.0))
            if z.get('strips'):
                keyholes = [bounds2([lp]) for lp in (c[1:3] if nm == "Bed" else c[-2:])]
        elif nm == "Fence" and z.get('bed'):
            f = _prism(c, t, (gap, k * (W - JIG_FENCE), t))
        elif nm == "Fence" and z.get('tilt'):
            f = _prism(c, t, (gap, 0.0, k * t))
        elif nm == "Fence":                             # on the ramp
            up_ = (1 / r2, 0.0, 1 / r2)
            nn = (-1 / r2, 0.0, 1 / r2)
            u_ = z['ramp'] - x['w']                    # level with the ramp's top
            f = _prism(c, t, (z['toe'] + nn[0] * t + up_[0] * u_, ear + k * (W - JIG_FENCE), t + nn[2] * t + up_[2] * u_), up_, ey, nn)
        elif nm == "Ramp":
            f = _prism(c, t, (z['toe'], ear, t), (1 / r2, 0.0, 1 / r2), ey, (-1 / r2, 0.0, 1 / r2))
        elif nm == "Support":
            y = ear + 8.0 + (W - 16.0) * k / (n_sup - 1)
            f = _prism(c, t, (z['toe'] + 3.0, y + t / 2.0, 0.15), ex, ez, (0.0, -1.0, 0.0))
        elif nm == "Slot strip":
            y = mid - z['strip'] / 2.0 if z.get('bed') else 0.0
            f = _prism(c, t, (j['slot_at'] + j['slot_w'] - 0.15, y, -(k + 1) * t), ey, (-1.0, 0.0, 0.0), ez)
        elif nm == "Key" and k < len(keyholes):
            b = keyholes[k]
            f = _prism(c, t, (gap + (b[0] + b[2]) / 2.0 - t / 2.0, (b[1] + b[3]) / 2.0 - x['w'] / 2.0, -z['strips'] * t + 0.15), ey, ez, ex)
        elif nm == "Lip":
            y = mid - z['tail_w'] / 2.0 if z.get('bed') else 0.0 if not z.get('tilt') else mid - x['w'] / 2.0
            f = _prism(c, t, (j['depth'], y, -12.0), ey, ez, ex)
        elif nm == "Stop block":
            f = _prism(c, t, (p + q['block'], mid - z['tail_w'] / 2.0, t))
        elif nm == "Pusher":
            f = _prism(c, t, (p, JIG_FENCE + 0.5, t))
        elif nm == "Pusher tongue":
            f = _prism(c, t, (p, mid - q['tongue_w'] / 2.0, 2 * t))
        elif nm == "Peg":
            f = _prism(c, t, (p + q['peg'] - q['peg_l'] / 2.0, mid + t / 2.0, t), ex, ez, (0.0, -1.0, 0.0))
        elif nm == "Set pin":
            f = _prism(c, t, (p + q['pin'] - t / 2.0, mid - 5.0, t), ey, ez, ex)
        elif nm == "Set piece":                         # standing between the post and the arm
            f = _prism(c, t, (p + q['win'][1] - t, mid - x['w'] / 2.0, t + PRINT['block'] + 0.1), ey, ez, ex)
        elif nm == "Angle gauge":                       # lying beside the sander
            f = _prism(c, t, (10.0, -x['h'] - 25.0, 0.0))
        if f:
            out.append(("%s %s" % (x['no'], nm), ply, f, False))
    if z.get('stop') == 2:
        P = PRINT
        top = t + P['block'] + P['clear'] + P['tongue']
        px, pl, _pw, ph = P['post']
        xb, nut = p + q['block'] + px + pl / 2.0, t + P['block'] + ph + P['cap'][2]
        where = {"pusher": (p, mid + (z['edge'] - 1.0) / 2.0, top, blue), "cap": (xb - P['cap'][0] / 2.0, mid + P['cap'][1] / 2.0, nut, orange),
                 "block": (0, 0, 0, dark)}
        for nm, la in stop_prints(z, t).items():
            x_, y_, z_, col = next(v for k, v in where.items() if nm.endswith(k))
            f = []
            for loops, a, b in la:                      # as they print is upside down, but for the block
                f += _prism(loops, b - a, (p + q['block'], mid - z['tail_w'] / 2.0, t + a)) if nm.endswith("block") else _prism([[(u, -v) for u, v in lp] for lp in loops], b - a, (x_, y_, z_ - b))
            out.append(("%s (3D printed)" % nm, col, f, False))
        ring = lambda d, n=24: [[(d / 2.0 * math.cos(2 * math.pi * k / n), d / 2.0 * math.sin(2 * math.pi * k / n)) for k in range(n)]]
        rod = lambda x_, d, a, b, n=24: _prism(ring(d, n), b - a, (x_, mid, a))
        hd = t + P['pocket'] - 0.3
        out.append(("4 mm bolt, washer and wing nut", steel, rod(xb, 8.0, t + 0.2, hd) + rod(xb, 4.0, hd, hd + 20.0) +
                    rod(xb, 9.0, nut, nut + 0.8) + rod(xb, 7.5, nut + 0.8, nut + 4.0, 6) +
                    _prism([[(-1.0, -9.0), (1.0, -9.0), (1.0, 9.0), (-1.0, 9.0)]], 5.0, (xb, mid, nut + 1.8)), False))
    # the sander, and a wall on the bed
    depth, wide, cy = j['depth'], j['width'], j['width'] / 2.0
    foot = 13.5 if z.get('tilt') else 1.0               # its edge is cut back to clear the disc
    prof = [(foot, -12.0), (depth, -12.0), (depth, 0.0), (1.0, 0.0)]
    if j.get('slot'):
        a, b, d = j['slot_at'], j['slot_at'] + j['slot_w'], min(j['slot_d'], 11.0)
        prof = [(foot, -12.0), (depth, -12.0), (depth, 0.0), (b, 0.0), (b, -d), (a, -d), (a, 0.0), (1.0, 0.0)]
    if z.get('bed'):
        y0 = min(cy - 5.0, max(0.0, wide - W))
    elif z.get('tilt'):
        y0 = min(cy + 3.0, max(0.0, wide - W))
    else:
        y0 = cy - JIG_FENCE / 2.0 - ear
    show = [("The sander's table", (0.70, 0.72, 0.75), _prism([prof], wide, (0.0, wide - y0, 0.0), ex, ez, (0.0, -1.0, 0.0)), True)]
    if z.get('bed'):
        top_ = min(widest or z['edge'] * 0.95, z['edge'])
        eaves = min(tall or z['edge'] * 0.5, z['corner'], top_)
        wl = [(-t, 0.0), (p, 0.0), (p, eaves)] + ([((p - t) / 2.0, top_)] if top_ > eaves + 1.0 else []) + [(-t, eaves)]
        show.append(("A wall being sanded", (0.72, 0.33, 0.26), _prism([wl], t, (0.0, JIG_FENCE, t)), True))
    turn = (lambda v: ((v[0] + v[2]) / r2, v[1], (v[2] - v[0]) / r2)) if z.get('tilt') else (lambda v: v)
    out = [(nm, col, [([turn(v) for v in o], [[turn(v) for v in h] for h in hs]) for o, hs in f], s_) for nm, col, f, s_ in out + show]
    r = j['disc'] / 2.0
    disc = [[(r * math.cos(2 * math.pi * k / 72), r * math.sin(2 * math.pi * k / 72)) for k in range(72)]]
    out.append(("The sander's disc", (0.45, 0.27, 0.20), _prism(disc, 6.0, (-6.0, cy - y0, j['top'] - r), ey, ez, ex), True))
    m = lambda v: (v[0] / 1000.0, v[1] / 1000.0, v[2] / 1000.0)
    return z, [(nm, col, [([m(v) for v in o], [[m(v) for v in h] for h in hs]) for o, hs in f], s_) for nm, col, f, s_ in out]


# ---- 4.11: a jig for any angle: roofs, wall tops, bays -----------------------------------------------
# (what it is, its key, the slope is asked for? , how far the table's tilted for it, the face that goes up on a table that
# tilts down, the face on the other side)
ROOF_EDGES = [
    ("The ridge, where the two slopes meet", 'ridge', lambda p: p, "tiles", "plain side"),
    ("The top of a slope, up against a wall", 'lean', lambda p: p, "tiles", "plain side"),
    ("The bottom edge of a slope, cut upright", 'eaves', lambda p: p, "plain side", "tiles"),
    ("The bottom edge of a slope, cut level", 'level', lambda p: 90.0 - p, "tiles", "plain side"),
    ("The top of a wall, to sit flat under the roof", 'top', lambda p: p, "inside", "brick face"),
    ("A corner that isn't square (a bay window)", 'bay', lambda c: (180.0 - c) / 2.0, "brick face", "inside")]
RAIL_W = 15.0


def roof_edge(key):
    return next(q for q in ROOF_EDGES if q[1] == key)


def degs(a):
    return ("%.1f" % a).rstrip("0").rstrip(".")


def roof_sizes(j, a, tilts, t, most=142.0, key='ridge', slope=None):
    """The jig that sands an edge back by a degrees from square. tilts: how far down the table goes (0: it stays flat).
    A table that goes that far only wants the gauge to set it, and a rail. Past that, a wedge stands on the table to make
    up the rest; on a flat one, a ramp. Distances are out from the disc along the table, and up off it."""
    R = math.radians
    r = j['disc'] / 2.0
    mid = j['top'] - r
    z = dict(a=a, t=t, tilts=tilts, key=key, slope=slope, wedge=False, flat=tilts < 1.0, m=a, w=0.0, bevel=t * math.tan(R(min(a, 85.0))))
    half = lambda y: math.sqrt(max(0.0, r * r - max(abs(y - mid), abs(y + t / math.cos(R(a)) - mid)) ** 2)) - 6.0
    if not 5.0 <= a <= 78.0:
        z['why'] = ("Under 5 degrees there's nothing to sand - leave the edge square." if a < 5.0 else
                    "%s degrees is too sharp to sand: the edge would be paper thin." % degs(a))
        return z
    g, front = 1.5, j['depth'] - 1.0
    z['gap'] = g
    if not z['flat'] and a <= tilts + 0.05:                 # the table does it on its own
        z.update(half=half(0.0), takes=j['depth'] - RAIL_W - 5.0, wide=min(most, 140.0))
        if z['half'] < 15.0:
            z['why'] = "The disc is too small, or the table is too far from its middle."
        return z
    z['wedge'] = True
    z['wide'] = min(most, 130.0, j['width'] - 10.0)
    base = min(most, front - g)
    z['base'] = base
    if z['flat']:
        z['m'], z['w'] = 0.0, a
        ca, sa = math.cos(R(a)), math.sin(R(a))
        bx = g + t * sa                                     # where the ramp's underside meets the base
        run = min(min(100.0, most) * ca, g + base - 22.0 - bx)
        z.update(long=run / ca, bx=bx)
        z['half'] = half(t + t * ca - g * math.tan(R(a)))
        s0, s1 = bx + 3.0, bx + run - 1.0
        k = math.tan(R(a))
        z['sup'] = [(s0, 0.0), (s1, 0.0), (s1, (s1 - bx) * k), (s0, (s0 - bx) * k)]
        z['takes'] = None
        if run < 25.0:
            z['why'] = "There's no room on this table (or this sheet) for the ramp."
    else:
        # two degrees in hand, so the table can be set with the gauge; and never so thin a wedge it can't be made
        z['m'] = m = min(tilts - 2.0, a - 6.0)
        z['w'] = w = a - m
        tw, tm = math.tan(R(w)), math.tan(R(m))
        best = None
        so = g + base - 22.0
        while so >= 38.0:
            c = t + 3.0 + so * tw                           # the wedge's top, carried back to the disc's end of the table
            den = 1.0 - tw * tm
            if den > 0.05:
                sf = (g - c * tm) / den                     # its front end leans back with the disc
                long_ = (so - sf) / math.cos(R(w))
                y = roof_point(m, so, t + 3.0)
                n = (math.sin(R(a)), math.cos(R(a)))
                Y = y[1] + n[1] * t + (y[0] + n[0] * t) * math.tan(R(a))
                if long_ <= most and half(Y) >= 0.55 * r - 6.0:
                    best = (so, sf, long_, half(Y), Y)
                    break
            so -= 1.0
        if best is None:
            z['why'] = "A wedge for %s degrees won't fit this sander. Use a bigger disc, or a bigger sheet of wood." % degs(a)
            return z
        so, sf, long_, z['half'], z['y'] = best
        z.update(so=so, sf=sf, long=long_, takes=long_ - RAIL_W - 2.0)
        s2 = sf + 2.0
        top = lambda s_: 3.0 + (so - s_) * tw
        z['sup'] = [(g + 2.0, 0.0), (so, 0.0), (so, 3.0), (s2, top(s2))]
    return z


def roof_point(m, s_, h):
    """s_ out along a table tilted m degrees down and h up off it, as x out from the disc and y up."""
    c, s = math.cos(math.radians(m)), math.sin(math.radians(m))
    return (s_ * c + h * s, h * c - s_ * s)


def any_gauge(a):
    """A gauge like the 45 degree one, for any angle: corners of 90, 90 - a, 90 + a and 90."""
    k = math.tan(math.radians(a))
    h = max(14.0, min(30.0, 45.0 / k))
    pts = [(0.0, 0.0), (40.0 + h * k, 0.0), (40.0, h), (0.0, h)]
    bites = [[(x + r_ * math.cos(math.pi * q / 24.0), y + r_ * math.sin(math.pi * q / 24.0)) for q in range(48)]
             for (x, y), r_ in zip(pts, (2.5, 3.0, 2.5, 2.5))]
    return cut_out([pts], bites)


def roof_cradle(p):
    """Holds the two slopes upside down at the right pitch while the ridge dries."""
    c, s = 45.0 * math.cos(math.radians(p)), 45.0 * math.sin(math.radians(p))
    pts = [(-c - 7.0, 0.0), (c + 7.0, 0.0), (c + 7.0, s + 8.0), (c, s + 8.0), (0.0, 8.0), (-c, s + 8.0), (-c - 7.0, s + 8.0)]
    return cut_out([pts], [[(2.5 * math.cos(math.pi * q / 24.0), 8.0 + 2.5 * math.sin(math.pi * q / 24.0)) for q in range(48)]])


def roof_parts(z, t, w_slot, kerf):
    """The roof jig's pieces, ready to lay out."""
    if z.get('why'):
        return []
    box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    out, W, A = [], z['wide'], degs(z['a'])
    ys = (8.0, W / 2.0, W - 8.0)
    if z['wedge']:
        sp = z['sup']
        x0, x1 = sp[0][0], sp[1][0]
        c, hw = (x0 + x1) / 2.0, min(9.0, (x1 - x0) / 2.0 - 4.0)
        g = z['gap']
        out.append(("Base", [box(0, 0, z['base'], W)] + [box(c - hw - g - 0.1, y - w_slot / 2, c + hw - g + 0.1, y + w_slot / 2) for y in ys]))
        tab = [(c - hw, 0.0), (c - hw, -(t - 0.2)), (c + hw, -(t - 0.2)), (c + hw, 0.0)]
        out += [("Support", [[sp[0]] + tab + sp[1:]])] * 3
        out.append(("Top board", [box(0, 0, z['long'], W)]))
    out.append(("Rail", [box(0, 0, W, RAIL_W)]))
    out.append(("Gauge", any_gauge(z['a'])))
    if z['key'] == 'ridge':
        out += [("Ridge cradle", roof_cradle(z['slope']))] * 2
    parts = []
    for k, (nm, cut) in enumerate(out):
        no = "R%d" % (k + 1)
        if kerf > 0:
            cut = grow_shape(cut, kerf / 2.0)
        x0, y0, x1, y1 = bounds2(cut)
        cut = [[(x - x0, y - y0) for x, y in lp] for lp in cut]
        w, h, taken, marks = x1 - x0, y1 - y0, [], []
        add = lambda tries, **kw: marks.extend(etch(cut, tries, taken, **kw))
        if nm == "Base":
            add([["DISC THIS END"]], at=(4.0, h / 2), turns=(1,), sizes=(3.0, 2.6))
            add([["CLAMP HERE"]], at=(w - 6.0, h / 2), turns=(1,))
            add([["%s BASE - THIS SIDE UP" % no], ["%s BASE" % no]], at=(w * 0.75, h * 0.3), turns=(1, 0))
        elif nm == "Support":
            add([["%s SUPPORT" % no], [no]], turns=(0, 1))
        elif nm == "Top board":
            low, high = ("DISC THIS END", "%s TOP BOARD - %s DEGREES" % (no, A))
            add([[low]], at=(4.0, h / 2), turns=(1,), sizes=(3.0, 2.6))
            add([[high], ["%s TOP BOARD" % no]], at=(w / 2, h / 2), turns=(1, 0))
        elif nm == "Rail":
            add([["%s RAIL - KEEP IT LEVEL WITH THE DISC" % no], ["%s RAIL" % no]], turns=(0,))
        elif nm == "Gauge":
            hh = 5.0 if h > 16.0 else 3.6
            k2 = math.tan(math.radians(z['a']))
            for tx, at in (("90", (7.0, 7.0)), (degs(90.0 - z['a']), (40.0 + h * k2 * 0.55 - 6.0, 4.0)), (degs(90.0 + z['a']), (34.0, h - 5.0))):
                add([[tx]], at=at, turns=(0,), sizes=(hh, 3.0, 2.6))
            add([["%s GAUGE %s" % (no, A)], [no]], turns=(0,), sizes=(2.6, 2.2))
        else:
            add([["%s RIDGE %s" % (no, degs(z['slope']))], [no]], at=(w / 2, 3.0), turns=(0,), sizes=(3.0, 2.6, 2.2))
        parts.append({'name': nm, 'kind': 'main', 'cut': cut, 'score': marks, 'etched': True, 'piece': -1, 'what': 'jig', 'w': w, 'h': h, 'no': no})
    return parts


def roof_side(j, z):
    """The sander and the jig from the side: [(what, points)], x out from the disc and y up."""
    t, m, d = z['t'], z['m'], j['depth']
    low = max(12.0, j['slot_d'] + 3.0 if j.get('slot') else 0.0)
    P = lambda s_, h: roof_point(m, s_, h)
    a = math.radians(z['a'])
    top = [P(max(1.0, low * math.tan(math.radians(m)) + 1.0), -low), P(d, -low), P(d, 0)]
    if j.get('slot') and j['slot_at'] + j['slot_w'] < d:
        sa, sb = j['slot_at'], j['slot_at'] + j['slot_w']
        top += [P(sb, 0), P(sb, -j['slot_d']), P(sa, -j['slot_d']), P(sa, 0)]
    out = [("table", top + [P(1.0, 0)])]
    if z.get('why'):
        return out
    ca, sa_ = math.cos(a), math.sin(a)
    if z['wedge']:
        g = z['gap']
        out.append(("wood", [P(g, 0), P(g + z['base'], 0), P(g + z['base'], t), P(g, t)]))
        out.append(("wood2", [P(x, t + y) for x, y in z['sup']]))
    if z['flat']:                                           # up away from the disc
        dn, nn, o = (ca, sa_), (-sa_, ca), (z['bx'], t)
        L, back = z['long'], z['long'] * 0.62
        at = lambda u, h: (o[0] + dn[0] * u + nn[0] * h, o[1] + dn[1] * u + nn[1] * h)
        out.append(("wood", [at(0, 0), at(L, 0), at(L, t), at(0, t)]))
        u0 = lambda h: -(o[0] + nn[0] * h) / dn[0]          # where it meets the disc
        out.append(("wall", [at(u0(t), t), at(back, t), at(back, 2 * t), at(u0(2 * t), 2 * t)]))
        out.append(("rail", [at(back, t), at(back + RAIL_W, t), at(back + RAIL_W, 2 * t), at(back, 2 * t)]))
        return out
    dn, nn = (ca, -sa_), (sa_, ca)                          # down away from it
    if z['wedge']:
        o, L = P(z['sf'], t + 3.0 + (z['so'] - z['sf']) * math.tan(math.radians(z['w']))), z['long']
        out.append(("wood", [(o[0] + dn[0] * u + nn[0] * h, o[1] + dn[1] * u + nn[1] * h) for u, h in ((0, 0), (L, 0), (L, t), (0, t))]))
        lift, back = t, L - RAIL_W - 3.0
    else:
        o, lift, back = (0.0, 0.0), 0.0, min(80.0, d - RAIL_W - 8.0)
    at = lambda u, h: (o[0] + dn[0] * u + nn[0] * h, o[1] + dn[1] * u + nn[1] * h)
    u0 = lambda h: -(o[0] + nn[0] * h) / dn[0]
    out.append(("wall", [at(u0(lift), lift), at(back, lift), at(back, lift + t), at(u0(lift + t), lift + t)]))
    out.append(("rail", [at(back, lift), at(back + RAIL_W, lift), at(back + RAIL_W, lift + t), at(back, lift + t)]))
    return out


def roof_joint(key, v, T=9.0, L=62.0):
    """What the joint looks like when it's done: ([(what, points)], the sanded edge), y up. v: the pitch, or the corner."""
    p = math.radians((180.0 - v) / 2.0 if key == 'bay' else v)
    c, s = math.cos(p), math.sin(p)
    slab = [(0.0, 0.0), (L * c, -L * s), (L * c - T * s, -L * s - T * c), (0.0, -T / c)]
    if key in ('ridge', 'bay'):
        k = "roof" if key == 'ridge' else "brick"
        return [(k, slab), (k, [(-x, y) for x, y in slab])], [(0.0, 0.0), (0.0, -T / c)]
    if key == 'lean':
        return [("brick", [(-T, 22.0), (0.0, 22.0), (0.0, -58.0), (-T, -58.0)]), ("roof", slab)], [(0.0, 0.0), (0.0, -T / c)]
    if key == 'eaves':
        return [("roof", [(0.0, 0.0), (0.0, T / c), (-L * c, T / c + L * s), (-L * c, L * s)]),
                ("brick", [(-16.0 - T, 0.0 - 45.0), (-16.0, -45.0), (-16.0, 16.0 * s / c), (-16.0 - T, (16.0 + T) * s / c)])], [(0.0, 0.0), (0.0, T / c)]
    if key == 'level':
        return [("roof", [(0.0, 0.0), (-L * c, L * s), (-L * c - T / s, L * s), (-T / s, 0.0)])], [(0.0, 0.0), (-T / s, 0.0)]
    e = 14.0                                                # a wall's top, with the slope resting on it
    return [("brick", [(0.0, 0.0), (0.0, -50.0), (-T, -50.0), (-T, T * s / c)]),
            ("roof", [(e, -e * s / c), (-44.0 * c, 44.0 * s), (-44.0 * c + T * s, 44.0 * s + T * c), (e + T * s, -e * s / c + T * c)])], [(0.0, 0.0), (-T, T * s / c)]


def roof_steps(j, z):
    """The guide's words: (put it together, use it)."""
    A, e = degs(z['a']), roof_edge(z['key'])
    up, down = (e[4], e[3]) if z['flat'] else (e[3], e[4])
    make, use = [], []
    if z['wedge']:
        make = ["Glue the three supports into the slots in the base, standing up, %s." % (
                    "their tall ends away from the disc" if z['flat'] else "their tall ends at the DISC THIS END end"),
                "Glue the top board on the supports, its DISC THIS END end towards the disc%s. Leave it to dry." % (
                    "" if z['flat'] else ". It sticks out past the base there: that's right, the disc leans away when the table's tilted")]
    if z['key'] == 'ridge':
        make.append("The two ridge cradles are for gluing the roof up at the end.")
    use.append("Switch the sander off.")
    G = degs(90.0 + z['a'])
    if z['flat']:
        use.append("Set the table square to the disc. Stand the jig on it with the top board about 1.5 mm off the disc. Turn the disc by hand to check it's "
                   "clear and clamp the base at the table's front edge.")
        use.append("Check it: the gauge's %s corner fits between the ramp and the disc." % degs(90.0 - z['a']))
    elif z['wedge']:
        use.append("Tilt the table down to about %s degrees. Put the jig on it, about 1.5 mm off the disc, and clamp the base at the table's front edge." % degs(z['m']))
        use.append("Now set it properly: move the table a touch until the gauge's %s corner fits between the top board and the disc with no gap. "
                   "Check it's still clear of the disc by turning the disc by hand." % G)
    else:
        use.append("Tilt the table down until the gauge's %s corner fits between the table and the disc with no gap. That's %s degrees." % (G, A))
    use.append("Lay the piece on with its %s UP and its edge against the disc. Put the rail behind it, level with the disc, and clamp the rail down at both ends%s." % (
        up.upper(), " to the top board" if z['wedge'] else ""))
    use.append("Only sand on the side where the disc is going DOWN. Set the jig a hair further off the disc on the other side, so that side doesn't touch." if z['wedge'] else
               "Only sand on the side where the disc is going DOWN. Never on the side coming UP: it lifts the piece.")
    use.append("Switch on. Slide the piece along the rail, past the disc and back. Then switch off, move the rail up a touch and go again. A long edge goes "
               "through a bit at a time.")
    use.append("Stop when the bevel just reaches the other face. In this wood it'll be %.1f mm wide on the %s." % (z['bevel'], down))
    use.append("Try it on scrap first." + (" Two scraps held together should sit in the ridge cradle with no gap." if z['key'] == 'ridge' else
                                           " Two scraps held together should make the corner you typed." if z['key'] == 'bay' else ""))
    if z['key'] == 'ridge':
        use.append("To glue the roof: stand the two cradles up, lay both slopes in them upside down (tiles down) and glue along the ridge.")
    use.append("Wear goggles and a dust mask. Keep your fingers well back from the disc.")
    return make, use


ROOF_COLS = {"table": ((198, 202, 208), (110, 115, 125)), "wood": ((226, 200, 150), (95, 75, 45)), "wood2": ((241, 224, 188), (95, 75, 45)),
             "wall": ((120, 132, 150), (50, 60, 75)), "roof": ((120, 132, 150), (50, 60, 75)), "brick": ((196, 92, 70), (110, 40, 25)),
             "rail": ((245, 170, 80), (130, 70, 10)), "disc": ((150, 84, 70), (90, 45, 35))}


def write_roof_guide(path, j, z):
    """One page: what it's for, the jig from the side, how to make it and use it."""
    from PySide6.QtGui import QPdfWriter, QPainter, QPageSize, QFont, QPen, QColor, QPolygonF, QPageLayout
    from PySide6.QtCore import QMarginsF, QPointF
    w = QPdfWriter(path)
    w.setResolution(300)
    w.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    w.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Millimeter)
    p = QPainter(w)
    if not p.isActive():
        raise IOError("Could not write %s (is it open in another program?)" % path)

    def text(x, y, s_, size=3.4, bold=False, col=(0, 0, 0)):
        f_ = QFont("Arial")
        f_.setPixelSize(100)
        f_.setBold(bold)
        p.save()
        p.translate(x, y)
        p.scale(size * 1.35 / 100.0, size * 1.35 / 100.0)
        p.setFont(f_)
        p.setPen(QColor.fromRgbF(*col))
        p.drawText(QPointF(0, 0), s_)
        p.restore()

    def polys(shapes, x, y, wd, ht):
        qs = [q for _w, pts in shapes for q in pts]
        x0, x1 = min(q[0] for q in qs), max(q[0] for q in qs)
        y0, y1 = min(q[1] for q in qs), max(q[1] for q in qs)
        sc = min(1.0, wd / (x1 - x0), ht / (y1 - y0))
        for what, pts in shapes:
            pen = QPen(QColor(*ROOF_COLS[what][1]))
            pen.setWidthF(0.25)
            p.setPen(pen)
            p.setBrush(QColor(*ROOF_COLS[what][0]))
            p.drawPolygon(QPolygonF([QPointF(x + (a - x0) * sc, y + (y1 - b) * sc) for a, b in pts]))
        return (y1 - y0) * sc
    try:
        k = w.resolution() / 25.4
        p.scale(k, k)
        e = roof_edge(z['key'])
        text(15, 20, "Jig to sand %s degrees" % degs(z['a']), 6.5, True)
        text(15, 27, "%s. %s %s degrees, %s mm wood." % (e[0], "Corner" if z['key'] == 'bay' else "Pitch", degs(z['slope']), degs(z['t'])), 3.2, False, (.35, .35, .35))
        text(15, 37, "What you're making", 3.4, True)
        text(85, 37, "On the sander, from the side", 3.4, True)
        h1 = polys(roof_joint(z['key'], z['slope'])[0], 15, 41, 58, 56)
        dt = min(j['top'], 90.0)
        side = roof_side(j, z)
        bot = min(q[1] for _w, pts in side for q in pts)
        h2 = polys([("disc", [(-6, max(bot, j['top'] - j['disc'])), (0, max(bot, j['top'] - j['disc'])), (0, dt), (-6, dt)])] + side, 85, 41, 112, 66)
        y = 41 + max(h1, h2) + 7
        text(85, y, "Red: the disc.  Slate: your piece.  Orange: the rail.  Wood: the jig.", 2.8, False, (.35, .35, .35))
        y += 11
        make, use = roof_steps(j, z)
        for head, lines in (("Put it together", make), ("Use it", use)):
            if not lines:
                continue
            text(15, y, head, 4.4, True)
            y += 7.0
            for n, ln in enumerate(lines):
                for q in wrap("%d. %s" % (n + 1, ln), 96):
                    text(15, y, q)
                    y += 5.3
                y += 0.6
            y += 3.0
    finally:
        p.end()


def model_pitches(pieces):
    """The slopes found in the building: [(degrees, how many pieces, a name)], the biggest first."""
    got = []
    for pc in pieces or []:
        if pc is None or is_3d(pc) or is_ridge(pc) or pc['w'] * pc['h'] < 0.25e6:
            continue
        a = math.degrees(math.acos(max(-1.0, min(1.0, abs(pc['n'][2])))))
        if not 5.0 <= a <= 82.0:
            continue
        for q in got:
            if abs(q[0] - a) < 0.25:
                q[1] += 1
                q[3] += pc['w'] * pc['h']
                break
        else:
            got.append([a, 1, pc['name'], pc['w'] * pc['h']])
    got.sort(key=lambda q: -q[3])
    return [tuple(q[:3]) for q in got]


def _model_edge(scene, skip=()):
    """The right-hand side and the front of what's in the model (metres), to stand something beside it."""
    best = None
    for top in _items(getattr(scene, 'groups', None)):
        if any(top is x for x in skip) or getattr(top, 'billboard', False):
            continue
        for g, mx in _placements(top):
            for f in _items(getattr(getattr(g, 'mesh', None), 'faces', None)):
                for v in _items(getattr(f, 'vertices', None)):
                    q = _pos(v)
                    if q is None:
                        continue
                    if mx is not None and hasattr(mx, 'map'):
                        from PySide6.QtGui import QVector3D
                        w = mx.map(QVector3D(*q))
                        q = (w.x(), w.y(), w.z())
                    best = (q[0], q[1]) if best is None else (max(best[0], q[0]), min(best[1], q[1]))
    return best


def put_jig_in_model(viewport, solids):
    """Adds the jig as one group with a group for each part, in one undo step. One put there before is
    swapped for it, where it stands."""
    from core.history import SnapshotImport
    from PySide6.QtGui import QVector3D
    scene = viewport.scene
    old = [g for g in _items(getattr(scene, 'groups', None)) if isinstance(getattr(g, 'ext', None), dict) and JIG_KEY in g.ext]
    if old and isinstance(old[0].ext[JIG_KEY], dict):
        at = [float(c) for c in old[0].ext[JIG_KEY].get('at', (0.0, 0.0, 0.0))]
    else:
        e = _model_edge(scene)
        low = min(v[2] for _n, _c, f, _s in solids for o, _h in f for v in o)
        at = [e[0] + 0.5, e[1], -low] if e else [0.0, 0.0, -low]

    def make(Group, Mesh, name, col, faces):
        mesh, verts = Mesh(), {}

        def vx(v):
            k = tuple(round(c * 1e7) for c in v)
            if k not in verts:
                verts[k] = QVector3D(v[0] + at[0], v[1] + at[1], v[2] + at[2])
            return verts[k]
        for o, hs in faces:
            ring, holes = [vx(v) for v in o], [[vx(v) for v in h] for h in hs]
            if holes:
                try:
                    f = mesh.add_face(ring, holes)
                except TypeError:                       # an older IngeTrazo: holes one by one
                    f = mesh.add_face(ring)
                    for h in holes:
                        mesh.add_hole(f, h)
            else:
                f = mesh.add_face(ring)
            if f is not None:
                f.attrs = {"color": col}
        for e_ in _items(getattr(mesh, 'edges', None)):     # no lines round the disc and the bolts
            fs = _items(getattr(e_, 'faces', None))
            if len(fs) == 2:
                try:
                    a, b = [_newell_unit([_pos(v) for v in _items(f_.vertices)]) for f_ in fs]
                    if sum(a[k] * b[k] for k in range(3)) > 0.95:
                        e_.soft = True
                except Exception:
                    pass
        return wrap(Group, name, mesh)

    def wrap(Group, name, mesh=None):
        if mesh is None:
            g = Group(name=name)
        else:
            try:
                g = Group(mesh, name=name)
            except TypeError:
                g = Group(name)
                g.mesh = mesh
        g.name = name
        try:
            g.component = False
        except Exception:
            pass
        return g

    def gather(Group, name, kids):
        g = wrap(Group, name)
        if hasattr(g, 'adopt'):
            g.adopt(kids)
        else:
            g.children = kids
        return g

    def mutate(sc):
        from core.mesh import Mesh
        from core.group import Group
        kids = [make(Group, Mesh, nm, col, f) for nm, col, f, show in solids if not show]
        kids.append(gather(Group, "Sander and wall - just for show", [make(Group, Mesh, nm, col, f) for nm, col, f, show in solids if show]))
        g = gather(Group, "Sanding jig - 45 degrees", kids)
        if not isinstance(getattr(g, 'ext', None), dict):
            g.ext = {}
        g.ext[JIG_KEY] = {'at': at}
        if old and getattr(old[0], 'xform', None) is not None:
            g.xform = old[0].xform                      # it was moved: the new one goes there too
        if old:
            sc.groups[:] = [x for x in sc.groups if not any(x is y for y in old)]
        sc.groups.append(g)
    viewport.history.execute(SnapshotImport(mutate))
    try:                                                # come in to look at it
        cam, first = getattr(viewport, 'camera', None), not old
        if cam is not None and first and hasattr(cam, 'distance'):
            vs = [v for _n, _c, f, _s in solids for o, _h in f for v in o]
            c = [(min(v[k] for v in vs) + max(v[k] for v in vs)) / 2.0 + at[k] for k in range(3)]
            cam.target = QVector3D(*c)
            cam.distance = 0.9
    except Exception:
        pass
    for nm in ('notify_scene_changed', 'update'):
        try:
            getattr(viewport, nm)()
        except Exception:
            pass
    return bool(old)


def _newell_unit(pts):
    n = [0.0, 0.0, 0.0]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n[0] += (a[1] - b[1]) * (a[2] + b[2])
        n[1] += (a[2] - b[2]) * (a[0] + b[0])
        n[2] += (a[0] - b[0]) * (a[1] + b[1])
    ln = math.sqrt(sum(c * c for c in n)) or 1.0
    return [c / ln for c in n]


def _fence_page(p, text, j, z, turn=None):
    """The guide's picture and words for the fence jig (a table that tilts to 45 degrees)."""
    from PySide6.QtGui import QPen, QColor, QPolygonF
    from PySide6.QtCore import QPointF
    t, r2 = z['t'], math.sqrt(2.0)
    low = max(12.0, j['slot_d'] + 3.0 if j.get('slot') else 0.0)
    top = min(j['top'], 60.0)
    far = max([j['depth'] + low] + ([z['gap'] + z['tail'] + 2 * t, shown_wall(z) + stop_sizes(z)['block'] + stop_sizes(z)['long'] - 6.0] if z.get('stop') else []))
    sc = min(1.0, 105.0 / (top + far / r2))
    ox, oy = 45.0, 42.0 + top * sc
    fill = {"print": ((120, 164, 204), (50, 80, 110)), "arm": ((178, 206, 230), (60, 90, 120)), "rail": ((146, 184, 216), (60, 90, 120)), "plate": ((245, 160, 70), (130, 70, 10)), "bolt": ((225, 226, 230), (80, 80, 85)),
            "table": ((195, 198, 204), (80, 80, 80)), "wood": ((226, 200, 150), (90, 70, 40)),
            "wall": ((196, 92, 70), (110, 40, 25)), "disc": ((150, 150, 155), (60, 60, 60))}
    foot = -min(j['disc'] - j['top'], (j['depth'] + low) / r2)
    for what, pts in [("disc", [(-6, foot), (0, foot), (0, top), (-6, top)])] + fence_side(j, z, t, low):
        pen = QPen(QColor(*fill[what][1]))
        pen.setWidthF(0.25)
        p.setPen(pen)
        p.setBrush(QColor(*fill[what][0]))
        p.drawPolygon(QPolygonF([QPointF(ox + a * sc, oy - b * sc) for a, b in pts]))
    text(ox - 30, oy - top * sc - 2, "Sanding disc", 3.0, True)
    text(ox + 34 * sc + 8, oy - 2 * sc, "Wall, brick face UP", 3.0, True, (.65, .2, .1))
    e_ = (z['gap'] + z['long']) / r2
    c1, c2 = ("Clamp the tail here to fix it,", "or leave it off to slide") if z.get('bed') else ("Clamp here: fence and", "table edge together")
    cx, cy = ox + e_ * sc + (24 if z.get('stop') else 11), oy + (e_ - (14 if z.get('stop') else 6)) * sc
    if z.get('stop'):
        c1, c2 = ("Depth stop: clamp it to the bed's", "tail, out past the table") if z.get('ride') else (
            "Depth stop: clamp it, the tail and", "the table's front edge together")
    if z.get('ride'):
        cx, cy = min(140.0, ox + (z['gap'] + z['tail']) / r2 * sc + 8.0), oy + ((z['gap'] + z['tail']) / r2 - 14.0) * sc
    text(cx, cy, c1, 3.0)
    text(cx, cy + 4.5, c2, 3.0)
    y = oy + far / r2 * sc + 16.0
    if z.get('strips'):
        a = (j['slot_at'] + j['slot_w'] / 2.0) / r2
        text(ox + 2, oy + (a + low / r2) * sc + 9, "Strips in", 3.0)
        text(ox + 2, oy + (a + low / r2) * sc + 13.5, "the slot", 3.0)
    use = None
    if z.get('bed'):
        build = ["1. Glue the slot strip%s under the bed, with the two keys pushed down through the lot to line %s up." % (
                    ("", "it") if z['strips'] == 1 else ("s", "them")),
                 "2. Glue a fence on top of the bed down each side.",
                 "3. Before the glue sets, check the bed slides freely in the table's slot. Sand the strips' edges if it's tight."]
        if not z['strips']:
            build = build[1:2]
            if z['lip']:
                build.append("2. Glue the lip under the end of the tail, its tabs up through the slots. It hooks over the table's front edge "
                             "and keeps the bed square.")
            build = ["%d. %s" % (n + 1, q.split(". ", 1)[1]) for n, q in enumerate(build)]
        if z.get('stop') == 2:
            build.append("4. Depth stop: print the three parts as they come, no supports. You need one 4 mm bolt 20 mm long (pan or hex head), a washer "
                         "and a wing nut. Screw the bolt up through the block from its pocket until it's tight. Pinch the two springy fingers in as you "
                         "drop the pusher over the post, its arm between the rails. Put the cap on the post, open side down, then the washer and "
                         "wing nut. Do the nut up TIGHT: the pusher still slides, but it can't rock.")
            build.append("5. The set piece is a bit of the same wood as your walls. For another thickness, up to %s mm, just use a scrap of that "
                         "wood, 12 mm wide. No need to print anything again." % plate_size(stop_sizes(z)['room'] - 1.5))
        elif z.get('stop'):
            build.append("4. Depth stop: glue the peg in the block's long slot, standing up. Glue the tongue on the pusher, front edges "
                         "level and in the middle. The tongue's long slot goes over the peg - don't glue that. The pin stays loose.")
        if not z['strips']:                                 # the depth stop's steps carry on from these
            n0 = 2 if z['lip'] else 1
            for n in range(n0, len(build)):
                build[n] = "%d. %s" % (n + 1, build[n].split(". ", 1)[1])
        use = ["Switch off. Tilt the table down to 45 degrees: the gauge's 135 corner fits between the table and the disc.",
               "Put the bed in the slot and slide it right along by hand to check it never touches the disc." if z['strips'] else
               "Lay the bed on the table with its lip hooked over the front edge. Keep it pushed up that way, towards the disc." if z['lip'] else
               "Lay the bed on the table with its end about 1.5 mm off the disc. Set it square to the disc with the gauge's 90 corner.",
               "Lay a wall on the bed, brick face UP, with its bottom edge (or its tabs) against a fence. Use the other fence for the "
               "other end of the wall. A bit of double-sided tape under it stops it lifting.",
               "Move the bed so the corner is on the side where the disc is going DOWN, past the disc's middle. Turn the disc by hand to "
               "check it's clear of the bed."]
        if z['slides']:
            use += ["FIXED, for corners up to %.0f mm: grip the %s and the table's front edge together with a spring clamp." % (
                        z['half'], "bed" if z.get('ride') else "bed's tail"),
                    "SLIDING, for taller ones: no clamp on the table. Start with the wall out past the disc's edge and slide the bed in "
                    "slowly, a little deeper each time, so only the side going down is cutting. Never start a cut on the side coming UP."]
        else:
            use += ["Corners up to %.0f mm only, as the bed can't slide: grip its tail and the table's front edge together with a "
                    "spring clamp." % z['corner']]
        if z.get('stop') == 2:
            use += [("DEPTH STOP, for walls %.0f to %.0f mm long%s: switch off and stand the set piece in the gap behind the post. Put the "
                     "pusher behind the wall. Push on the back end of the pusher's ARM, not the block, so the set piece is pinched tight and it all "
                     "moves up together until the wall touches the disc. Clamp the block %s, to one side of the arm. Pull the pusher back a touch "
                     "and lift the set piece out. The pusher now goes forward %.1f mm and stops dead, just enough for the bevel.%s") % (
                         z['walls'] + (("" if z.get('ride') or not z['slides'] else " (when it's fixed)"),
                                       "to the bed's tail, out past the table" if z.get('ride') else "and the tail to the table's edge",
                                       t, " It moves with the bed, so it works sliding as well." if z.get('ride') else ""))]
        elif z.get('stop'):
            use += [("DEPTH STOP, for walls %.0f to %.0f mm long%s: switch off and push the pin through the pusher and block. Put the pusher "
                     "behind the wall, slide the lot up until the wall touches the disc and clamp the block %s, to one side of "
                     "the pusher's arm. Pull the pin out. It now goes back %.0f mm and forward %.1f mm, just enough for the bevel.%s") % (
                         z['walls'] + (("" if z.get('ride') or not z['slides'] else " (when it's fixed)"),
                                       "to the bed's tail, out past the table" if z.get('ride') else "and the tail to the table's edge",
                                       STOP['back'], t, " It moves with the bed, so it works sliding as well." if z.get('ride') else ""))]
        use += ["Hold the wall down on the bed and stop when the bevel just reaches the brick face.",
                "Try it on scrap first. Two bevels held together should make the gauge's 90 corner."]
        use = ["%d. %s" % (n + 1, q) for n, q in enumerate(use)] + ["Wear goggles and a dust mask. Keep your fingers well back from the disc."]
    elif z.get('strips'):
        build = ["1. Stack them up: the slot strip%s at the bottom, then the two fence boards, with the two keys pushed down "
                 "through the lot to line them up. Glue and clamp them." % ("" if z['strips'] == 1 else "s"),
                 "2. Before the glue sets, check the fence is square to the strips with the gauge's 90 corner and that it slides in "
                 "the table's slot. Sand the strips' edges if they're tight."]
    elif z['lip']:
        build = ["1. Glue the two fence boards together, with the lip's tabs through both.",
                 "2. The lip hooks over the table's front edge and keeps the fence square."]
    else:
        build = ["1. Glue the two fence boards together. Set the fence square to the disc with the gauge's 90 corner each "
                 "time you clamp it."]
    use = use or ["1. Switch off. Tilt the table down to 45 degrees: the gauge's 135 corner fits between the table and the disc.",
           "2. Put the fence on the table, just clear of the disc, and grip it and the table's front edge together with a spring clamp. "
           "The wall goes on the side where the disc is going DOWN. Turn the disc by hand to check it's clear.",
           "3. Lay a wall on the table, brick face UP, with its bottom edge (or its tabs) against the fence.",
           "4. Push it gently up to the disc. Stop when the bevel just reaches the brick face.",
           "5. For the other end of the wall, slide the fence along and use its other side.",
           "6. Try it on scrap first. Two bevels held together should make the gauge's 90 corner.",
           "Wear goggles and a dust mask. Keep your fingers away from the disc."]
    for head, lines in (("Put it together", build), ("Use it", use)):
        need = 7.2 + sum(len(wrap(ln, 92)) * 5.4 + 0.7 for ln in lines)
        if turn and y + need > 288.0:
            turn()                                          # it won't all go on this page
            y = 22.0
        text(15, y, head, 4.4, True)
        y += 7.2
        for ln in lines:
            for q in wrap(ln, 92):
                text(15, y, q, 3.4)
                y += 5.4
            y += 0.7
        y += 3.0


def write_jig_guide(path, j, z):
    """One page: how the jig goes together and how to use it, with a picture from the side."""
    from PySide6.QtGui import QPdfWriter, QPainter, QPageSize, QFont, QPen, QColor, QPolygonF
    from PySide6.QtCore import QMarginsF, QPointF, Qt
    from PySide6.QtGui import QPageLayout
    w = QPdfWriter(path)
    w.setResolution(300)
    w.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    w.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Millimeter)
    p = QPainter(w)
    if not p.isActive():
        raise IOError("Could not write %s (is it open in another program?)" % path)
    k = w.resolution() / 25.4
    r2, t = math.sqrt(2.0), z['t']

    def text(x, y, s_, size=3.6, bold=False, col=(0, 0, 0)):
        f_ = QFont("Arial")
        f_.setPixelSize(100)
        f_.setBold(bold)
        p.save()
        p.translate(x, y)
        p.scale(size * 1.35 / 100.0, size * 1.35 / 100.0)
        p.setFont(f_)
        p.setPen(QColor.fromRgbF(*col))
        p.drawText(QPointF(0, 0), s_)
        p.restore()
    try:
        p.scale(k, k)
        text(15, 20, "45 degree sanding jig", 6.5, True)
        text(15, 31.5, "Every wooden part has its number, its name and where it goes etched on it.", 3.0, False, (.35, .35, .35))
        text(15, 27, "For a %.0f mm disc and a table %.0f mm deep%s, in %.1f mm wood. Takes a corner up to %.0f mm high." % (
            j['disc'], j['depth'], " that tilts" if z.get('tilt') else "", t, z['corner']), 3.0, False, (.35, .35, .35))
        if z.get('tilt'):
            _fence_page(p, text, j, z, w.newPage)
            return
        # from the side: the disc on the left
        sc = min(1.15, 150.0 / (j['depth'] + 20.0))
        ox, oy = 38.0, 128.0

        def poly(pts, fill, line=(90, 70, 40)):
            pen = QPen(QColor(*line))
            pen.setWidthF(0.25)
            p.setPen(pen)
            p.setBrush(QColor(*fill))
            p.drawPolygon(QPolygonF([QPointF(ox + a * sc, oy - b * sc) for a, b in pts]))
        r = j['disc'] / 2.0
        top = min(j['top'], 82.0 / sc)
        poly([(-6, -14), (0, -14), (0, top), (-6, top)], (150, 150, 155), (60, 60, 60))
        tb = [(1.5, 0), (1.5, -12), (j['depth'], -12), (j['depth'], 0)]
        if z.get('strips'):
            sa, sb = j['slot_at'], j['slot_at'] + j['slot_w']
            tb += [(sb, 0), (sb, -min(j['slot_d'], 10.0)), (sa, -min(j['slot_d'], 10.0)), (sa, 0)]
        poly(tb, (195, 198, 204), (80, 80, 80))
        D = (z.get('tail') or z['base_d']) + (3.0 if z['lip'] else 0.0)
        for q in range(z.get('strips', 0)):
            poly([(sa + 0.3, -(q + 1) * t), (sb - 0.3, -(q + 1) * t), (sb - 0.3, -q * t), (sa + 0.3, -q * t)], (226, 200, 150))
        poly([(JIG_GAP, 0), (JIG_GAP + D, 0), (JIG_GAP + D, t), (JIG_GAP, t)], (226, 200, 150))
        if z['lip']:
            poly([(j['depth'], -12), (j['depth'] + t, -12), (j['depth'] + t, 0), (j['depth'], 0)], (226, 200, 150))
        x1, L = z['toe'], z['ramp']
        B = 0.97 * L / r2
        poly([(x1 + 3, t), (x1 + B, t), (x1 + B, t + B), (x1 + 3, t + 3)], (240, 222, 184))
        n = (-t / r2, t / r2)
        a, b = (x1, t), (x1 + L / r2, t + L / r2)
        poly([a, b, (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])], (226, 200, 150))
        # the wall on it, bevelled where it meets the disc
        q0 = (a[0] + n[0] - JIG_GAP, a[1] + n[1] - JIG_GAP)
        lw = min(L * 0.8, 80.0)
        c = (q0[0] + lw / r2, q0[1] + lw / r2)
        poly([(0.0, q0[1]), c, (c[0] + n[0], c[1] + n[1]), (0.0, q0[1] + t * r2)], (196, 92, 70))
        text(ox - 24, oy - top * sc - 3, "Sanding disc", 3.0, True)
        text(ox + 5, oy - (b[1] + n[1]) * sc - 4, "Wall, brick face DOWN", 3.0, True, (.65, .2, .1))
        text(ox + (x1 + B) * sc + 3, oy - (t + B * 0.45) * sc, "Ramp on its supports", 3.0)
        if z.get('strips'):
            text(ox + (sa + sb) / 2 * sc - 22, oy + 19, "Strips in the table's slot", 3.0)
        text(ox + j['depth'] * sc + (6 if z['lip'] else -30), oy + (3 if z['lip'] else -t * sc - 3),
             "Lip over the table's edge" if z['lip'] else "Clamp the base here", 3.0)
        y = 158.0
        build = "%d supports into the slots in the base, then press the ramp onto their tabs" % z['n']
        for head, lines in (("Put it together", [
                "1. Glue the " + build + ".",
                "2. Glue the two fences on top of the ramp, one along each side, level with its top. They stop short of the disc at the bottom."]
                + (["3. Glue the lip into its two slots so it hangs down underneath. It hooks over the table's outer edge "
                    "and keeps the jig %.0f mm from the disc." % JIG_GAP] if z['lip'] else
                   ["3. Glue the %s under the base, with the two keys pushed through to line %s up. Check it slides "
                    "in the table's slot before the glue sets - sand the edges if it's tight." % (
                        ("slot strip", "it") if z['strips'] == 1 else ("%d slot strips" % z['strips'], "them"))]
                   if z.get('strips') else [])),
                ("Use it", [
                    "1. Switch off. Stand the gauge's 90 corner on the table against the disc and set the table to it. Then "
                    "check the ramp: the gauge's 45 corner fits between the ramp and the disc.",
                    "2. Clamp the jig down with spring clamps%s, on the side where the disc is going DOWN. Turn the disc by "
                    "hand to check it's clear." % (" on its tail, at the table's outer edge" if z.get('tail') else ""),
                    "3. Lay a wall on the ramp, brick face down, with its bottom edge (or its tabs) against a fence. For the other "
                    "end of the wall, use the other fence.",
                    "4. Slide it gently down into the disc. Stop when the bevel just reaches the brick face: it'll be %.1f mm "
                    "wide on the back." % t,
                    "5. Try it on scrap first. Two bevels held together should make the gauge's 90 corner.",
                    "Wear goggles and a dust mask. Keep your fingers up the ramp, away from the disc."])):
            text(15, y, head, 4.4, True)
            y += 7.5
            for ln in lines:
                for q in wrap(ln, 92):
                    text(15, y, q, 3.4)
                    y += 5.6
                y += 0.8
            y += 3.5
    finally:
        p.end()


def write_guide(path, name, sheets_by_kind, parts, opts, mats, notes_txt):
    """The building guide: how to cut and build it, the list of parts, and each sheet with the
    pieces numbered."""
    from PySide6.QtGui import QPdfWriter, QPainter, QPageSize, QPageLayout, QFont, QPen, QColor, QPainterPath
    from PySide6.QtCore import QMarginsF, QPointF, QRectF, Qt
    w = QPdfWriter(path)
    w.setResolution(300)
    w.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    w.setPageOrientation(QPageLayout.Orientation.Landscape)
    w.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Millimeter)
    try:
        w.setTitle(name)
        w.setCreator("%s %s" % (PLUGIN_NAME, VERSION))
    except Exception:
        pass
    p = QPainter(w)
    if not p.isActive():
        raise IOError("Could not write %s (is it open in another program?)" % path)
    PW, PH = 297.0, 210.0
    k = w.resolution() / 25.4

    def text(x, y, s, size=3.0, bold=False, col=(0, 0, 0), centre=False):
        """Text size mm high (capitals), its baseline at y (or centred on x, y)."""
        from PySide6.QtGui import QFontMetricsF
        f = QFont("Arial")
        f.setPixelSize(100)
        f.setBold(bold)
        fm = QFontMetricsF(f)
        kk = size * 1.35 / 100.0
        dx = -fm.horizontalAdvance(s) / 2.0 if centre else 0.0
        dy = (fm.ascent() - fm.descent()) / 2.0 if centre else 0.0
        p.save()
        p.translate(x, y)
        p.scale(kk, kk)
        p.setFont(f)
        p.setPen(QColor.fromRgbF(*col))
        p.drawText(QPointF(dx, dy), s)
        p.restore()
    try:
        p.save()
        p.scale(k, k)
        text(12, 16, name + (" - CNC cut kit" if opts.get('machine') == 'cnc' else " - laser cut kit"), 6.0, True)
        text(12, 23, "Made with %s %s - Eddy's Model Works.   Scale %s." % (PLUGIN_NAME, VERSION, scale_name(opts['scale'])),
             2.6, False, (0.35, 0.35, 0.35))
        y = 33.0
        text(12, y, "How to cut and build it", 4.0, True)
        y += 7.0
        cnc = opts.get('machine') == 'cnc'
        has_base = bool(opts.get('has_base'))
        has_stack = any(q.get('what') == 'stack' for q in parts)
        pt_ = power_text(opts)
        if pt_:
            text(12, y, "Your laser settings: " + pt_ + ".", 2.8, True)
            y += 6.0
        steps = [
            "1. Open each sheet's file (SVG or DXF) in your laser program. Check it opened at its real size: "
            "the sheet is %.0f x %.0f mm." % (opts['sheet_w'], opts['sheet_h']),
            "2. Red lines are cut right through. Blue lines are scored (a light pass that only marks the "
            "surface - bricks, planks, tiles). Black lines are engraved. Green are the piece numbers.",
            ("3. Cut the two test pieces first (on the first main sheet) and lock them together. Fingers too tight - more "
             "'Room to slide joints together'." if opts.get('test') else
             "3. A wood you haven't used before? Cut the test sheet first (page 7, Testing) to check the joints fit "
             "and find the best power for the bricks."),
            corner_step(opts, "4. ")
            + (" The tabs along the bottom drop into the slots in the base (B)." if has_base else "")
            + (" Chimney: glue its layers side by side, the one with the tongue in the middle, then drop the "
               "tongue through the roof once the roof's on." if has_stack else ""),
            "5. The doors and windows are drawn on the walls, so there's nothing to fit in them." if opts.get('door_as') == opts.get('window_as') == 'drawn' else
            "5. Window and door frames (Detail sheets) glue onto the front of the walls, round the openings." if any(q.get('what') == 'frame' for q in parts) else
            "5. Timber frames: glue the cross beams between the front and back frames, square and level, then the deck on top." if any(q.get('open') for q in parts) else
            "5. Let the glue go off with everything held square before you go on.",
            "6. Paint the walls before you put them together if you want the doors and windows picked out." if opts.get('door_as') == opts.get('window_as') == 'drawn' else
            "6. " + ("The doors are burnt on the walls. Any windows set back glue in behind their openings. " if opts.get('door_as') == 'drawn' else "The doors are the wood that comes out of the doorways: keep them and glue them back in, set back "
                     "a little. " if any(q.get('doors') for q in parts) else "Doors glue behind their openings. ")
            + "Then the clear glazing goes behind the windows.",
            "7. Roofs go on last. Never cut PVC or vinyl with a laser - its fumes are poisonous.",
        ]
        if cnc:
            steps = [
                "CNC is experimental in this plugin: cut a small piece from scrap first and check it fits.",
                "1. Open each sheet's file (DXF or SVG) in your CNC program and check it's at its real size: "
                "the sheet is %.0f x %.0f mm." % (opts['sheet_w'], opts['sheet_h']),
                "2. Red lines are the pieces: cut them as outside profiles (the holes as inside profiles) with a "
                "%.2f mm bit, and add holding tabs so pieces don't move as they're cut free." % opts.get('bit', 3.175),
                "3. Blue (or black) lines are the bricks, planks and tiles: engrave them with a V-bit, shallow, "
                "before cutting the pieces out.",
                "4. The little round notches in the inside corners (dog-bones) let square parts fit right in.",
                "5. Cut a small test first to check the joints push together firmly.",
                corner_step(opts, "6. ")
                + (" The tabs along the bottom drop into the slots in the base (B)." if has_base else "")
                + (" Chimney: glue its layers side by side, the one with the tongue in the middle." if has_stack else ""),
                "7. Window and door frames glue on the front, doors and glazing behind. Roofs go on last.",
            ]
        for s in steps:
            for line in wrap(s, 150):
                text(12, y, line, 2.8)
                y += 4.6
            y += 0.8
        if notes_txt:
            y += 2.0
            for line in wrap(notes_txt, 150):
                text(12, y, line, 2.6, False, (0.25, 0.25, 0.25))
                y += 4.3
        y += 4.0
        text(12, y, "Parts", 4.0, True)
        y += 6.0
        col_w = (PW - 24) / 2.0
        per = max(1, int((PH - 10 - y) / 4.2))
        for kk, pt in enumerate(parts):
            if kk >= per * 2:
                text(12, PH - 8, "... and %d more" % (len(parts) - kk), 2.6)
                break
            cx = 12 + (kk // per) * col_w
            cy = y + (kk % per) * 4.2
            mat = mats.get(pt['kind'], "")
            s_ = "%s   %s   %.0f x %.0f mm   (%s)" % (pt['no'], pt['name'], pt['w'], pt['h'], mat)
            text(cx, cy, clip_text(s_, int(col_w / 1.5)), 2.5)
        p.restore()
        # each sheet, with the pieces numbered
        for kind in ('main', 'detail', 'clear'):
            sheets = sheets_by_kind.get(kind) or []
            for si, sh in enumerate(sheets):
                w.newPage()
                p.save()
                p.scale(k, k)
                text(12, 14, "%s sheet %d of %d - %s" % (dict(KINDS_NAMES).get(kind, kind), si + 1, len(sheets),
                                                         mats.get(kind, "")), 4.0, True)
                W, H = opts['sheet_w'], opts['sheet_h']
                # the part of the sheet that's used, as big as the page allows
                bx0, by0, bx1, by1 = bounds2([lp for _pt, cut, _s, _c, _b in sh['parts'] for lp in cut])
                bx0, by0 = max(0.0, bx0 - 3.0), max(0.0, by0 - 3.0)
                bx1, by1 = min(W, bx1 + 3.0), min(H, by1 + 3.0)
                sc = min((PW - 24) / max(bx1 - bx0, 1.0), (PH - 34) / max(by1 - by0, 1.0), 4.0)
                ox, oy = 12.0 - bx0 * sc, 24.0 - by0 * sc
                text(12, 20, "The sheet is %.0f x %.0f mm; shown %s." % (
                    W, H, "at full size" if abs(sc - 1.0) < 0.02 else ("%.0f%% of full size" % (sc * 100.0))),
                     2.6, False, (0.35, 0.35, 0.35))
                pen = QPen(QColor(150, 150, 150))
                pen.setWidthF(0.2)
                p.setPen(pen)
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRect(QRectF(ox, oy, W * sc, H * sc).intersected(QRectF(12, 24, PW - 24, PH - 34)))
                for pt, cut, score, c, _b in sh['parts']:
                    path = QPainterPath()
                    path.setFillRule(Qt.FillRule.OddEvenFill)
                    for lp in cut:
                        path.moveTo(ox + lp[0][0] * sc, oy + lp[0][1] * sc)
                        for q in lp[1:]:
                            path.lineTo(ox + q[0] * sc, oy + q[1] * sc)
                        path.closeSubpath()
                    p.fillPath(path, QColor(240, 232, 214))
                    pen = QPen(QColor(200, 0, 0))
                    pen.setWidthF(0.15)
                    p.setPen(pen)
                    p.drawPath(path)
                    pen = QPen(QColor(120, 140, 235))
                    pen.setWidthF(0.04)
                    p.setPen(pen)
                    for a, b in score:
                        p.drawLine(QPointF(ox + a[0] * sc, oy + a[1] * sc), QPointF(ox + b[0] * sc, oy + b[1] * sc))
                    cx_, cy_ = ox + c[0] * sc, oy + c[1] * sc
                    bw_ = 2.2 + 1.6 * len(str(pt['no']))
                    p.fillRect(QRectF(cx_ - bw_ / 2, cy_ - 2.2, bw_, 4.4), QColor(255, 255, 255, 215))
                    text(cx_, cy_, str(pt['no']), 2.6, True, (0, 0, 0), True)
                p.restore()
    finally:
        p.end()


KINDS_NAMES = [('main', "Main"), ('detail', "Detail"), ('clear', "Clear")]


def _file_name(name):
    """A name that's safe for a file: letters, numbers, spaces, dots and dashes."""
    out = "".join(c if (c.isalnum() or c in " .-_") else ("" if c in "()[]{}" else " ") for c in name)
    return " ".join(out.split()).strip(" .") or "Laser kit"


# ===========================================================================
# The window
# ===========================================================================
class PrintPreview(QWidget):
    """4.1: the depth stop's 3D printed parts, the way up they're used. Drag to look round them. Each part is flat
    slabs, one on the next, seen from above: drawn from the bottom up, nothing needs hiding."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(320, 320)
        self.parts, self.say, self.turn, self.tip, self.at = [], "", -68.0, 52.0, None
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def set_parts(self, parts, say=""):
        """parts: [(name, layers as they print, colour)]"""
        self.parts, self.say = [], say
        for nm, la, col in parts:
            xs, ys = [p[0] for p in la[0][0][0]], [p[1] for p in la[0][0][0]]
            cx, cy, top = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0, la[-1][2]
            slabs = []
            up = nm == "Block"                              # the only one that prints the way up it's used
            for loops, z0, z1 in la if up else la[::-1]:    # turned over: the last printed is the bottom
                lps = []
                for k, lp in enumerate(loops):
                    q = [(p[0] - cx, (p[1] - cy) if up else (cy - p[1])) for p in lp]
                    lps.append(q if (area2(q) > 0) == (k == 0) else q[::-1])
                slabs.append((lps, z0, z1) if up else (lps, top - z1, top - z0))
            size = "%.0f x %.0f x %.1f mm" % (max(xs) - min(xs), max(ys) - min(ys), top)
            r = max(math.hypot(p[0], p[1]) for s_ in slabs for lp in s_[0] for p in lp)
            self.parts.append((nm, size, slabs, col, r, top))
        self.update()

    def mousePressEvent(self, ev):
        self.at = ev.position()

    def mouseMoveEvent(self, ev):
        if self.at is not None:
            d = ev.position() - self.at
            self.turn += d.x() * 0.6
            self.tip = max(12.0, min(90.0, self.tip + d.y() * 0.4))
            self.at = ev.position()
            self.update()

    def mouseReleaseEvent(self, _ev):
        self.at = None

    def paintEvent(self, _ev):
        from PySide6.QtCore import QPointF, QRectF
        from PySide6.QtGui import QPen, QPolygonF, QFont, QFontMetricsF, QPainterPath
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 249, 246))
        W, H = float(self.width()), float(self.height())
        fm = QFontMetricsF(self.font())
        th = fm.height()
        if not self.parts:
            p.setPen(QColor(90, 90, 90))
            p.drawText(QRectF(20, 20, W - 40, H - 40), int(Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap), self.say)
            return
        ca, sa = math.cos(math.radians(self.turn)), math.sin(math.radians(self.turn))
        se, ce = math.sin(math.radians(self.tip)), math.cos(math.radians(self.tip))
        # all to one scale, each with a row as deep as it needs
        need = [2 * r * se + top * ce for _n, _s, _l, _c, r, top in self.parts]
        room = H - th * 1.6 - len(self.parts) * (th * 2.6)
        sc = max(0.1, min((W - 30.0) / (2 * max(q[4] for q in self.parts)), room / sum(need)))
        y = th * 0.6 + max(0.0, (room - sum(need) * sc) / 2.0)
        for (nm, size, slabs, col, r, top), nd in zip(self.parts, need):
            f_ = QFont(self.font())
            f_.setBold(True)
            p.setFont(f_)
            p.setPen(QColor(40, 40, 40))
            p.drawText(QPointF(12.0, y + th), nm)
            x_ = 12.0 + QFontMetricsF(f_).horizontalAdvance(nm) + 10.0
            p.setFont(self.font())
            p.setPen(QColor(100, 105, 120))
            p.drawText(QPointF(x_, y + th), size)
            y += th * 1.5
            oy = y + (top * ce + r * se) * sc
            at = lambda a, b, h: QPointF(W / 2.0 + (a * ca - b * sa) * sc, oy - ((a * sa + b * ca) * se + h * ce) * sc)

            def pen(k):
                q = QPen(QColor(*[int(v * k) for v in col]))
                q.setWidthF(0.8)
                p.setPen(q)
            for loops, z0, z1 in slabs:
                for k in list(range(1, len(loops))) + [0]:  # the holes' far sides, then the outside
                    lp, faces = loops[k], []
                    for n in range(len(lp)):
                        a, b = lp[n], lp[(n + 1) % len(lp)]
                        nx, ny = b[1] - a[1], a[0] - b[0]   # out of the material
                        ln = math.hypot(nx, ny)
                        if ln < 1e-9 or (nx * sa + ny * ca) >= 0:
                            continue                        # turned away
                        far = ((a[0] + b[0]) * sa + (a[1] + b[1]) * ca)
                        faces.append((far, a, b, 0.62 + 0.2 * abs((nx * ca - ny * sa) / ln)))
                    for _f, a, b, k_ in sorted(faces, key=lambda q: -q[0]):
                        c_ = QColor(*[int(v * k_) for v in col])
                        p.setBrush(c_)
                        q = QPen(c_)
                        q.setWidthF(0.6)
                        p.setPen(q)
                        p.drawPolygon(QPolygonF([at(a[0], a[1], z0), at(b[0], b[1], z0), at(b[0], b[1], z1), at(a[0], a[1], z1)]))
                path = QPainterPath()
                path.setFillRule(Qt.FillRule.OddEvenFill)
                for lp in loops:
                    path.addPolygon(QPolygonF([at(a, b, z1) for a, b in lp]))
                    path.closeSubpath()
                pen(0.5)
                p.setBrush(QColor(*col))
                p.drawPath(path)
            y += nd * sc + th * 1.1
        p.setPen(QColor(100, 105, 120))
        p.drawText(QPointF(12.0, H - th * 0.5), "Drag to look round them")


class JigPreview(QWidget):
    """3.2: the sanding jig on your sander, from the side and from above, to scale with its sizes on. It's
    drawn again as you type; the size you're typing is picked out in orange."""
    WOOD, WOOD2, TABLE, DISC, BRICK = (226, 200, 150), (241, 224, 188), (200, 204, 210), (150, 84, 70), (196, 92, 70)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 300)
        self.j, self.z, self.t, self.tall, self.boxes = dict(JIG_DEFAULTS), {'why': ""}, 3.0, 0.0, {}
        self.setToolTip("Your sander in grey and red, the jig in wood colour. Change a size on the right and it's drawn again.")

    def show_jig(self, j, z, t, tall, boxes, wide=0.0):
        self.widest = max(tall, wide)                       # a wall's full height, up to the top of its gable
        self.j, self.z, self.t, self.tall, self.boxes = j, z, t, tall, boxes
        self.update()

    def _tilted(self, p, S, shape, dim, guide, j, z, t, low, sc, th, fm, lit, mm, fnt):
        """The side view with the table tilted down to 45 degrees."""
        from PySide6.QtCore import QPointF, QRectF
        from PySide6.QtGui import QFont
        r2 = math.sqrt(2.0)
        T = lambda s_, h: S((s_ + h) / r2, (h - s_) / r2)
        depth, r = j['depth'], j['disc'] / 2.0
        kinds = {"print": ((120, 164, 204), (50, 80, 110)), "arm": ((178, 206, 230), (60, 90, 120)), "rail": ((146, 184, 216), (60, 90, 120)), "plate": ((245, 160, 70), (130, 70, 10)), "bolt": ((215, 218, 222), (80, 80, 85)),
                 "table": (self.TABLE, (120, 125, 135)), "wood": (self.WOOD, (95, 75, 45)), "wall": (self.BRICK, (110, 40, 25))}
        shape(S, [(-6, j['top'] - 2 * r), (0, j['top'] - 2 * r), (0, j['top']), (-6, j['top'])], self.DISC, (90, 45, 35))
        for what, pts in fence_side(j, z, t, low - 1.0):
            shape(S, pts, *kinds[what])
        guide(S(-6, j['top']), S(-6 - 14.0 / sc, j['top']))
        guide(S(0, 0), S(-6 - 14.0 / sc, 0))
        dim(S(-6 - 9.0 / sc, 0), S(-6 - 9.0 / sc, j['top']), 'top', "Disc top\n" + mm(j['top']), side=-1)

        def note(q, s_, key=None, own=False, lead=None):
            on = key is not None and key == lit
            col = QColor(225, 110, 0) if on else (QColor(40, 110, 60) if own else QColor(60, 70, 95))
            f_ = QFont(fnt)
            f_.setBold(on)
            p.setFont(f_)
            p.setPen(col)
            if lead is not None:
                p.drawLine(q, lead)
            tw = fm.horizontalAdvance(s_) * (1.08 if on else 1.0)
            p.fillRect(QRectF(q.x() - 2.0, q.y() - fm.ascent(), tw + 4.0, th), QColor(250, 249, 246, 235))
            p.drawText(q, s_)
            p.setFont(fnt)
        up1, up2 = 2 * t + (18.0 + th * 1.7) / sc, 2 * t + (18.0 + th * 3.4) / sc     # the two rows of sizes over the table
        rows = [(0.0, depth, 'depth', "Table depth " + mm(depth), up2 if j.get('slot') else up1)]
        if j.get('slot'):
            rows.append((0.0, j['slot_at'], 'slot_at', "To slot " + mm(j['slot_at']), up1))
        for a, b, key, lab, up in rows:
            for q in (a, b):
                guide(T(q, 0), T(q, up + 5.0 / sc))
            dim(T(a, up), T(b, up), key, lab, side=3 if key == 'depth' else 2)
        if j.get('slot'):
            sa, sb = j['slot_at'], j['slot_at'] + j['slot_w']
            c = T((sa + sb) / 2.0, -low)
            x_ = S(0, 0).x() + 6.0
            w_ = fm.horizontalAdvance("Slot width " + mm(j['slot_w']))
            if c.x() - w_ - 12.0 > x_:
                x_ = c.x() - w_ - 12.0
            note(QPointF(x_, c.y() + th * 0.9), "Slot width " + mm(j['slot_w']), 'slot_w')
            note(QPointF(x_, c.y() + th * 2.0), "Slot depth " + mm(j['slot_d']), 'slot_d')
        if z.get('why') is None or not z.get('why'):
            note(QPointF(S(0, 0).x() + 5.0, S(0, 0).y() - t * r2 * sc - 6.0), "135\u00b0", own=True)

    def paintEvent(self, _ev):
        from PySide6.QtCore import QPointF, QRectF
        from PySide6.QtGui import QPen, QPolygonF, QFont, QFontMetricsF
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 249, 246))
        j, z, t = self.j, self.z, self.t
        ok = not z.get('why')
        slot = bool(j.get('slot'))
        r2 = math.sqrt(2.0)
        lit = next((k for k, w_ in self.boxes.items() if w_.hasFocus()), None)
        W, H = float(self.width()), float(self.height())
        fnt = QFont(self.font())
        fnt.setPointSizeF(max(7.0, min(9.5, W / 62.0)))
        p.setFont(fnt)
        fm = QFontMetricsF(fnt)
        th = fm.height()
        depth, wide, r = j['depth'], j['width'], j['disc'] / 2.0
        low = max(j['slot_d'] if slot else 0.0, 12.0) + 2.0
        tilt = bool(j.get('tilt'))
        rise = (t * 2 + z['ramp'] / r2) if ok and not tilt else 0.0
        high = max(min(j['top'], 2 * r), rise) + 3.0
        reach = max(depth, (z['gap'] + z['long'] if tilt else JIG_GAP + (z.get('tail') or z['base_d'])) if ok else 0.0) + (t + 3.0 if ok and z.get('lip') else 0.0)
        if ok and z.get('stop'):
            reach = max(reach, shown_wall(z) + stop_sizes(z)['block'] + stop_sizes(z)['long'], z['gap'] + z['tail'])
        left, right = fm.horizontalAdvance("Disc width") + 26.0, fm.horizontalAdvance("Table width") + 24.0
        rows = 3 if slot else 2                             # lines of sizes under the side view
        used = th * 2.6 + rows * (th + 5.0) + th * 1.8 + th * 1.6 + 12.0
        sc = max(0.05, min((W - left - right) / (reach + 8.0), (H - used) / (high + low + wide)))
        if tilt:
            fall = (depth + low) / r2                       # how far the tilted table drops
            used = th * 7.4 + 12.0
            sc = max(0.05, min((W - left - right) / (reach + 8.0), (H - used) / (min(j['top'], 2 * r) + fall + wide)))
        ox = left + 8.0 * sc + max(0.0, (W - left - right - (reach + 8.0) * sc) / 2.0)
        oy = th * 2.4 + high * sc                           # the table's top, from the side
        py = oy + low * sc + rows * (th + 5.0) + th * 2.2   # the table's near end, from above
        if tilt:
            oy = th * 2.4 + min(j['top'], 2 * r) * sc
            py = oy + fall * sc + th * 3.4
        S = lambda x, y: QPointF(ox + x * sc, oy - y * sc)
        A = lambda x, y: QPointF(ox + x * sc, py + y * sc)

        def shape(at, pts, fill, line=(95, 75, 45), wd=1.0):
            pen = QPen(QColor(*line))
            pen.setWidthF(wd)
            p.setPen(pen)
            p.setBrush(QColor(*fill))
            p.drawPolygon(QPolygonF([at(a, b) for a, b in pts]))
        box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

        def dim(a, b, key, label, side=1, own=False):
            """A size between two points on the screen, with arrows. own: one of the jig's own sizes."""
            col = QColor(225, 110, 0) if key == lit and key else (QColor(40, 110, 60) if own else QColor(60, 70, 95))
            pen = QPen(col)
            pen.setWidthF(2.0 if key == lit and key else 1.0)
            p.setPen(pen)
            p.drawLine(a, b)
            dx, dy = b.x() - a.x(), b.y() - a.y()
            L = math.hypot(dx, dy) or 1.0
            ux, uy = dx / L, dy / L
            hd = min(5.0, L / 3.0)
            for q, sg in ((a, 1), (b, -1)):
                for s_ in (1, -1):
                    p.drawLine(q, QPointF(q.x() + sg * ux * hd - s_ * uy * hd * 0.55, q.y() + sg * uy * hd + s_ * ux * hd * 0.55))
            f_ = QFont(fnt)
            f_.setBold(key == lit and bool(key))
            p.setFont(f_)
            many = label.split("\n")
            tw = max(QFontMetricsF(f_).horizontalAdvance(q) for q in many)
            mx, my = (a.x() + b.x()) / 2.0, (a.y() + b.y()) / 2.0
            if abs(uy) > 0.9:                               # an upright size: its label beside it
                x_ = mx + 5.0 if side > 0 else mx - 5.0 - tw
                y_ = my + th * 0.32 - (len(many) - 1) * th / 2.0
            elif side == 2:                                 # down the tilted table: in the line
                x_, y_ = mx - tw / 2.0, my + th * 0.32
            elif side == 3:                                 # and beside it
                x_, y_ = mx + 8.0, my - 2.0
            elif abs(uy) > 0.1:                             # along the ramp
                x_, y_ = mx - tw - 7.0, my - 3.0
                if x_ < ox + 3.0:
                    x_, y_ = b.x() - tw / 2.0, b.y() - 5.0
            else:
                x_, y_ = mx - tw / 2.0, my + th * 0.32
                if tw + 14.0 < L:                           # room in the line
                    pass
                else:
                    x_ = max(a.x(), b.x()) + 6.0
            for q in many:
                p.fillRect(QRectF(x_ - 2.0, y_ - fm.ascent(), tw + 4.0, th), QColor(250, 249, 246, 235))
                p.drawText(QPointF(x_, y_), q)
                y_ += th
            p.setFont(fnt)

        def head(x, y, s_):
            f_ = QFont(fnt)
            f_.setBold(True)
            p.setFont(f_)
            p.setPen(QColor(40, 40, 40))
            p.drawText(QPointF(x, y), s_)
            p.setFont(fnt)

        def guide(a, b):
            pen = QPen(QColor(150, 155, 165))
            pen.setWidthF(0.7)
            pen.setStyle(Qt.PenStyle.DotLine)
            p.setPen(pen)
            p.drawLine(a, b)
        mm = lambda v: ("%.1f" % v).rstrip("0").rstrip(".") + " mm"
        sa, sb = j['slot_at'], j['slot_at'] + j['slot_w']
        # ---- from the side
        head(8.0, th * 1.1, "From the side")
        if tilt:
            self._tilted(p, S, shape, dim, guide, j, z, t, low, sc, th, fm, lit, mm, fnt)
        if not tilt:
            tb = [(1.0, 0), (1.0, -low + 1), (depth, -low + 1), (depth, 0)]
            if slot and sb < depth:
                tb += [(sb, 0), (sb, -j['slot_d']), (sa, -j['slot_d']), (sa, 0)]
            shape(S, tb, self.TABLE, (120, 125, 135))
            shape(S, box(-6, max(-low, j['top'] - 2 * r), 0, j['top']), self.DISC, (90, 45, 35))
            if ok:
                D = z.get('tail') or z['base_d']
                x1, n = z['toe'], (-t / r2, t / r2)
                B = 0.97 * z['ramp'] / r2
                if z.get('lip'):
                    shape(S, box(depth, -12, depth + t, 0), self.WOOD)
                for q in range(z.get('strips', 0)):
                    shape(S, box(sa + 0.15, -(q + 1) * t, sb - 0.15, -q * t), self.WOOD)
                shape(S, box(JIG_GAP, 0, JIG_GAP + D + (3.0 if z.get('lip') else 0.0), t), self.WOOD)
                shape(S, [(x1 + 3, t), (x1 + B, t), (x1 + B, t + B), (x1 + 3, t + 3)], self.WOOD2)
                a, b = (x1, t), (x1 + z['ramp'] / r2, t + z['ramp'] / r2)
                shape(S, [a, b, (b[0] + n[0], b[1] + n[1]), (a[0] + n[0], a[1] + n[1])], self.WOOD)
                q0 = (a[0] + n[0] - JIG_GAP, a[1] + n[1] - JIG_GAP)
                lw = z['ramp'] * 0.75
                c = (q0[0] + lw / r2, q0[1] + lw / r2)
                shape(S, [(0.0, q0[1]), c, (c[0] + n[0], c[1] + n[1]), (0.0, q0[1] + t * r2)], self.BRICK, (110, 40, 25))
                # the jig's own sizes
                o_ = 9.0 / sc + t * 1.2
                dim(S(a[0] + n[0] - o_ / r2 + 6 / sc, a[1] + n[1] + o_ / r2 + 6 / sc), S(b[0] + n[0] - o_ / r2, b[1] + n[1] + o_ / r2),
                    None, mm(round(z['ramp'])), own=True)
                hx = b[0] + 7.0 / sc
                dim(S(hx, 0), S(hx, b[1] + n[1]), None, mm(round(b[1] + n[1])) + " high", own=True)
            # the sander's sizes
            guide(S(-6, j['top']), S(-6 - 14.0 / sc, j['top']))
            guide(S(1, 0), S(-6 - 14.0 / sc, 0))
            dim(S(-6 - 9.0 / sc, 0), S(-6 - 9.0 / sc, j['top']), 'top', "Disc top\n" + mm(j['top']), side=-1)
            yy = oy + low * sc + th * 0.6
            line = lambda x, k: QPointF(ox + x * sc, yy + k * (th + 5.0))
            if slot:
                for x in (sa, sb):
                    guide(S(x, -j['slot_d']), line(x, 1 if x == sb else 0))
                dim(line(0, 0), line(sa, 0), 'slot_at', "To slot " + mm(sa))
                dim(line(sa, 1), line(sb, 1), 'slot_w', "Slot width " + mm(j['slot_w']))
                guide(S(sb, -j['slot_d']), S(depth + 12.0 / sc, -j['slot_d']))
                guide(S(depth, 0), S(depth + 12.0 / sc, 0))
                dim(S(depth + 8.0 / sc, 0), S(depth + 8.0 / sc, -j['slot_d']), 'slot_d', "Slot depth\n" + mm(j['slot_d']))
            guide(S(depth, -low), line(depth, rows - 1))
            guide(S(0, max(-low, j['top'] - 2 * r)), line(0, rows - 1))
            dim(line(0, rows - 1), line(depth, rows - 1), 'depth', "Table depth " + mm(depth))
        # ---- from above
        head(8.0, py - th * 0.7, "Looking straight at the table" if tilt else "From above")
        shape(A, box(1.0, 0, depth, wide), self.TABLE, (120, 125, 135))
        if slot and sb < depth:
            shape(A, box(sa, 0, sb, wide), (168, 173, 182), (120, 125, 135))
        cy = wide / 2.0
        shape(A, box(-6, cy - r, 0, cy + r), self.DISC, (90, 45, 35))
        fits = ok and self.tall <= z['corner'] + 0.01 and (z.get('open') or self.widest <= z['edge'] + 0.01)
        if ok and z.get('bed'):
            y0, x9, lw = min(cy + 3.0 - JIG_FENCE, max(0.0, wide - z['wide'])), z['gap'] + z['long'], shown_wall(z)
            ym = y0 + z['wide'] / 2.0
            pts = [(z['gap'], y0), (x9, y0)]
            if z.get('tail'):
                xt = z['gap'] + z['tail']
                pts += [(x9, ym - z['tail_w'] / 2), (xt, ym - z['tail_w'] / 2), (xt, ym + z['tail_w'] / 2), (x9, ym + z['tail_w'] / 2)]
            shape(A, pts + [(x9, y0 + z['wide']), (z['gap'], y0 + z['wide'])], self.WOOD2)
            if z.get('lip'):
                shape(A, box(depth, ym - z['tail_w'] / 2, depth + t, ym + z['tail_w'] / 2), self.WOOD)
            tl_ = self.tall or min(40.0, z['edge'])
            yw, top_ = y0 + JIG_FENCE, max(tl_, self.widest)
            shape(A, [(0, yw), (lw, yw), (lw, yw + tl_)] + ([(lw / 2.0, yw + top_)] if top_ > tl_ + 1.0 else []) + [(0, yw + tl_)], self.BRICK if fits else (215, 40, 40), (110, 40, 25))
            for q in (0, z['wide'] - JIG_FENCE):
                shape(A, box(z['gap'], y0 + q, x9, y0 + q + JIG_FENCE), self.WOOD)
            p.setPen(QColor(255, 255, 255))
            s_ = ("your wall, %.0f mm" % self.tall) if self.tall else "a wall, brick face up"
            if fm.horizontalAdvance(s_) > lw * sc - 12:
                s_ = "%.0f mm" % self.tall if self.tall else "wall"
            p.drawText(QPointF(ox + 6.0, py + (y0 + JIG_FENCE + tl_ / 2.0) * sc + th * 0.3), s_)
            if z.get('stop'):
                q = stop_sizes(z)
                pr = z['stop'] == 2
                wa, wb = ((150, 185, 215), (178, 206, 230)) if pr else (self.WOOD, self.WOOD2)
                shape(A, box(lw + q['block'], ym - z['tail_w'] / 2, lw + q['block'] + q['long'], ym + z['tail_w'] / 2), wa)
                shape(A, box(lw, y0 + JIG_FENCE + .5, lw + q['head'], y0 + z['wide'] - JIG_FENCE - .5), wb if pr else wa)
                shape(A, box(lw, ym - q['tongue_w'] / 2, lw + q['tongue'], ym + q['tongue_w'] / 2), wb)
                if pr:
                    rl, rw, _rh, rg = PRINT['rail']
                    aw = q['tongue_w'] / 2
                    for y_ in (ym - aw - rg - rw, ym + aw + rg):
                        shape(A, box(lw + q['block'], y_, lw + q['block'] + rl, y_ + rw), (112, 156, 196))
                    px, pl, pw, _ph = PRINT['post']
                    xp = lw + q['block'] + px
                    shape(A, box(lw + q['win'][0], ym - PRINT['win_w'] / 2, lw + q['win'][1], ym + PRINT['win_w'] / 2), wa)
                    shape(A, box(xp, ym - pw / 2, xp + pl, ym + pw / 2), (112, 156, 196))
                    shape(A, box(xp + .5, ym - PRINT['cap'][1] / 2, xp + pl - .5, ym + PRINT['cap'][1] / 2), (245, 160, 70))
                    shape(A, _ring(xp + pl / 2, ym, 7.5, 16), (215, 218, 222))
                    shape(A, box(xp + pl, ym - PRINT['set_w'] / 2, xp + pl + t, ym + PRINT['set_w'] / 2), (225, 110, 0))
                else:
                    a_, b_ = lw + q['peg'] - q['peg_l'] / 2, lw + q['peg'] + q['peg_l'] / 2
                    shape(A, box(a_ - q['back'], ym - t / 2, b_ + t, ym + t / 2), (90, 80, 65))
                    shape(A, box(a_, ym - t / 2, b_, ym + t / 2), self.WOOD)
                    shape(A, box(lw + q['pin'] - t / 2, ym - 5, lw + q['pin'] + t / 2, ym + 5), (225, 110, 0))
                p.setPen(QColor(90, 65, 30))
                xc = max(lw + q['block'], depth, x9) if z.get('ride') else lw + q['block']
                p.drawText(QPointF(ox + xc * sc + 4.0, py + (ym + z['tail_w'] / 2) * sc - 4.0), "clamp here")
            elif z.get('tail'):
                p.setPen(QColor(90, 65, 30))
                for q_, s_ in enumerate(("clamp here", "to fix it")):
                    p.drawText(QPointF(ox + xt * sc - fm.horizontalAdvance(s_) - 4.0, py + ym * sc - 3.0 + q_ * th), s_)
            xr = lw - 6.0 / sc if z.get('stop') else x9 - 9.0 / sc
            dim(A(xr, y0 + JIG_FENCE), A(xr, y0 + z['wide'] - JIG_FENCE), 'high', "%.0f mm" % z['edge'], side=-1, own=True)
            xs = (sa + sb) / 2.0
            if z['strips'] and (y0 - 6.0) * sc > 40:
                dim(A(xs, y0 - 4.0 / sc), A(xs, y0 - min(38.0, y0 - 4.0)), None, "bed slides", own=True)
        elif ok and tilt:
            y0, x9 = cy + 3.0 - FENCE_W, z['gap'] + z['long']
            if z.get('strips'):
                shape(A, box(sa + .15, y0 + FENCE_W / 2 - z['strip'] / 2, sb - .15, y0 + FENCE_W / 2 + z['strip'] / 2), self.WOOD2)
            if z.get('lip'):
                shape(A, box(depth, y0 + FENCE_W / 2 - 50, depth + t, y0 + FENCE_W / 2 + 50), self.WOOD2)
            shape(A, box(z['gap'], y0, x9, y0 + FENCE_W), self.WOOD)
            tl_ = self.tall or min(40.0, z['edge'])
            lw = min(95.0, depth * 0.66)
            shape(A, box(0, y0 + FENCE_W, lw, y0 + FENCE_W + tl_), self.BRICK if fits else (215, 40, 40), (110, 40, 25))
            p.setPen(QColor(255, 255, 255))
            s_ = ("your wall, %.0f mm" % self.tall) if self.tall else "a wall, brick face up"
            if fm.horizontalAdvance(s_) > lw * sc - 12:
                s_ = "%.0f mm" % self.tall if self.tall else "wall"
            p.drawText(QPointF(ox + 6.0, py + (y0 + FENCE_W + tl_ / 2.0) * sc + th * 0.3), s_)
            p.setPen(QColor(90, 65, 30))
            p.drawText(QPointF(ox + z['gap'] * sc + 5.0, py + (y0 + FENCE_W / 2.0) * sc + th * 0.3), "fence")
            s_ = "clamp here"
            p.drawText(QPointF(ox + x9 * sc - fm.horizontalAdvance(s_) - 5.0, py + (y0 + FENCE_W / 2.0) * sc + th * 0.3), s_)
            dim(A(lw + 6.0 / sc, y0 + FENCE_W), A(lw + 6.0 / sc, y0 + FENCE_W + z['edge']), None, "room for %.0f mm" % z['edge'], own=True)
        if ok and not tilt:
            y0 = cy - JIG_FENCE / 2.0 - (z['base_w'] - z['wide']) / 2.0
            BW = z['base_w']
            D0 = JIG_GAP + z['base_d'] + (3.0 if z.get('lip') else 0.0)
            pts = [(JIG_GAP, y0), (D0, y0)]
            if z.get('tail'):
                h_ = min(20.0, BW / 2.0 - 4.0)
                T_ = JIG_GAP + z['tail']
                pts += [(D0, y0 + BW / 2 - h_), (T_, y0 + BW / 2 - h_), (T_, y0 + BW / 2 + h_), (D0, y0 + BW / 2 + h_)]
            pts += [(D0, y0 + BW), (JIG_GAP, y0 + BW)]
            shape(A, pts, self.WOOD)
            ry = cy - JIG_FENCE / 2.0
            x0_, x1_ = z['toe'] - t / r2, z['toe'] + z['ramp'] / r2
            shape(A, box(x0_, ry, x1_, ry + z['wide']), self.WOOD2)
            if self.tall:
                shape(A, box(0, ry + JIG_FENCE, min(z['toe'] + lw / r2, x1_), ry + JIG_FENCE + self.tall),
                      self.BRICK if fits else (215, 40, 40), (110, 40, 25))
            for q in (0, z['wide'] - JIG_FENCE):
                shape(A, box(x0_ + t, ry + q, x1_, ry + q + JIG_FENCE), self.WOOD)
            if self.tall:
                p.setPen(QColor(255, 255, 255))
                s_ = "your wall, %.0f mm" % self.tall
                if fm.horizontalAdvance(s_) > min(z['toe'] + lw / r2, x1_) * sc - 12:
                    s_ = "%.0f mm" % self.tall
                p.drawText(QPointF(ox + 6.0, py + (ry + JIG_FENCE + self.tall / 2.0) * sc + th * 0.3), s_)
            dx_ = x1_ + 5.0 / sc
            if (depth - dx_) * sc < 10:
                dx_ = x1_ - 9.0 / sc
            dim(A(dx_, ry + JIG_FENCE), A(dx_, ry + z['wide'] - JIG_FENCE), None, "room for %.0f mm" % z['edge'], own=True)
            if z.get('tail') and (T_ - D0) * sc > fm.horizontalAdvance("clamp here") + 6:
                p.setPen(QColor(90, 65, 30))
                p.drawText(QPointF(ox + D0 * sc + 4.0, py + (y0 + BW / 2.0 + h_) * sc - 4.0), "clamp here")
        dim(QPointF(ox - 6 * sc - 9.0, py + (cy - r) * sc), QPointF(ox - 6 * sc - 9.0, py + (cy + r) * sc), 'disc', "Disc width\n" + mm(j['disc']), side=-1)
        far = max(reach, depth) + 8.0 / sc
        dim(A(far, 0), A(far, wide), 'width', "Table width\n" + mm(wide))
        yb = H - th * 0.55
        if not ok:
            p.setPen(QColor(190, 0, 30))
            s_ = str(z.get('why') or "")
        elif self.tall and not fits:
            p.setPen(QColor(190, 0, 30))
            s_ = "Your walls are too tall for this jig."
        else:
            p.setPen(QColor(40, 110, 60))
            s_ = "It fits." if not self.tall else "It fits your sander and your walls."
        f_ = QFont(fnt)
        f_.setBold(True)
        p.setFont(f_)
        p.drawText(QPointF(8.0, yb), s_)
        p.end()


class RoofPreview(QWidget):
    """4.11: the joint you're making, and the jig that does it on your sander, from the side."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 300)
        self.j, self.z = dict(JIG_DEFAULTS), None

    def show_jig(self, j, z):
        self.j, self.z = j, z
        self.update()

    def paintEvent(self, _ev):
        from PySide6.QtCore import QPointF
        from PySide6.QtGui import QPen, QPolygonF, QFont
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 249, 246))
        z, j = self.z, self.j
        if not z:
            return
        W, H = float(self.width()), float(self.height())
        th = p.fontMetrics().height()

        def say(x, y, s_, bold=False, col=(40, 40, 40)):
            f_ = QFont(self.font())
            f_.setBold(bold)
            p.setFont(f_)
            p.setPen(QColor(*col))
            p.drawText(QPointF(x, y), s_)

        def fit(shapes, x, y, wd, ht):
            qs = [q for _w, pts in shapes for q in pts]
            x0, x1 = min(q[0] for q in qs), max(q[0] for q in qs)
            y0, y1 = min(q[1] for q in qs), max(q[1] for q in qs)
            sc = min(wd / (x1 - x0), ht / (y1 - y0), 3.0)
            ox, oy = x + (wd - (x1 - x0) * sc) / 2.0 - x0 * sc, y + (ht - (y1 - y0) * sc) / 2.0 + y1 * sc
            S = lambda q: QPointF(ox + q[0] * sc, oy - q[1] * sc)
            for what, pts in shapes:
                p.setPen(QPen(QColor(*ROOF_COLS[what][1]), 1.0))
                p.setBrush(QColor(*ROOF_COLS[what][0]))
                p.drawPolygon(QPolygonF([S(q) for q in pts]))
            return S
        say(8, th * 1.1, "What you're making" + (" (looking down on it)" if z['key'] == 'bay' else ""), True)
        shapes, cut = roof_joint(z['key'], z['slope'])
        h1 = H * 0.32
        S = fit(shapes, 40, th * 1.8, W - 80, h1 - th * 1.5)
        p.setPen(QPen(QColor(225, 110, 0), 4.0))
        p.drawLine(S(cut[0]), S(cut[1]))
        q = S(cut[0])
        say(min(W - 150.0, q.x() + 14.0), max(th * 2.6, q.y() - 8.0), "sand this edge", True, (225, 110, 0))
        y = h1 + th * 1.6
        say(8, y, "On your sander, from the side", True)
        if z.get('why'):
            say(8, y + th * 1.6, "No jig for this one - see the note on the right.", col=(176, 0, 32))
            return
        side = roof_side(j, z)
        top = max([min(j['top'], 90.0)] + [q[1] + 3.0 for w_, pts in side for q in pts if q[0] < 20.0])
        bot = min(q[1] for _w, pts in side for q in pts)
        lo = max(bot, j['top'] - j['disc'])
        S = fit([("disc", [(-6, lo), (0, lo), (0, top), (-6, top)])] + side, 20, y + th * 0.8, W - 40, H - y - th * 3.4)
        wall = next(pts for w_, pts in side if w_ == "wall")
        q = S(wall[-1])
        say(q.x() + 8, q.y() - 8, "%s\u00b0" % degs(90.0 - z['a'] if z['flat'] else 90.0 + z['a']), True, (40, 110, 60))
        say(8, H - th * 0.8, "Red: disc.  Slate: your piece, %s up.  Orange: rail%s." % (
            roof_edge(z['key'])[4 if z['flat'] else 3], ".  Wood: the jig" if z['wedge'] else ""), col=(90, 90, 90))


class LaserPreview(QWidget):
    """One sheet as it will be cut: the material, red cut lines, blue score lines, the numbers."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 300)
        self.sheet = None
        self.W, self.H = 400.0, 400.0
        self.mat_rgb = (0.8, 0.68, 0.5)
        self.detail = 'score'
        self.lit = None
        self.on_pick = None
        self.labels = True
        self._map = None
        self.zoom, self.pan = 1.0, (0.0, 0.0)
        self._drag = None
        self.setToolTip("Roll the mouse wheel to zoom in, drag to move about, double-click to see the "
                        "whole sheet. Click a piece to zoom in on it and find it in the Parts list.")

    def set_sheet(self, W, H, sheet, mat_rgb, detail, lit=None):
        self.W, self.H, self.sheet, self.mat_rgb, self.detail = W, H, sheet, mat_rgb, detail
        self.lit = lit
        self.update()

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainterPath, QPen
        from PySide6.QtCore import QPointF, QRectF
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.fillRect(self.rect(), QColor(70, 72, 76))
        if self.sheet is None:
            p.setPen(QColor(220, 220, 220))
            p.drawText(self.rect(), int(Qt.AlignmentFlag.AlignCenter),
                       "Select a building in the model\nand click Read the selection")
            p.end()
            return
        m = 12.0
        sc0 = min((self.width() - 2 * m) / self.W, (self.height() - 2 * m) / self.H)
        sc = sc0 * self.zoom
        ox = (self.width() - self.W * sc0) / 2.0 + self.pan[0]
        oy = (self.height() - self.H * sc0) / 2.0 + self.pan[1]
        self._map = (ox, oy, sc)
        r, g, b = self.mat_rgb
        p.fillRect(QRectF(ox, oy, self.W * sc, self.H * sc), QColor.fromRgbF(r * 0.85, g * 0.85, b * 0.85))
        light = QColor.fromRgbF(min(1, r * 1.08), min(1, g * 1.08), min(1, b * 1.08))
        dcol = QColor(0, 0, 0) if self.detail == 'engrave' else QColor(30, 60, 230)
        for pt, cut, score, c, box in self.sheet['parts']:
            path = QPainterPath()
            path.setFillRule(Qt.FillRule.OddEvenFill)
            for lp in cut:
                path.moveTo(ox + lp[0][0] * sc, oy + lp[0][1] * sc)
                for q in lp[1:]:
                    path.lineTo(ox + q[0] * sc, oy + q[1] * sc)
                path.closeSubpath()
            p.fillPath(path, light)
            pen = QPen(dcol)
            pen.setWidthF(0.6)
            p.setPen(pen)
            for a, b_ in score:
                p.drawLine(QPointF(ox + a[0] * sc, oy + a[1] * sc), QPointF(ox + b_[0] * sc, oy + b_[1] * sc))
            lit = self.lit is not None and pt.get('piece') == self.lit
            pen = QPen(QColor(255, 150, 0) if lit else QColor(230, 0, 0))
            pen.setWidthF(2.4 if lit else 1.0)
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)
            if pt.get('etched') or not self.labels:
                continue                                    # its number's etched on it
            p.setPen(QColor(0, 0, 0))
            rr = QRectF(ox + c[0] * sc - 14, oy + c[1] * sc - 8, 28, 16)
            p.fillRect(QRectF(rr.center().x() - 9, rr.center().y() - 7, 18, 14), QColor(255, 255, 255, 190))
            p.drawText(rr, int(Qt.AlignmentFlag.AlignCenter), str(pt['no']))
        p.end()

    def zoom_to(self, box):
        """Zooms in on one piece (its box on the sheet, mm), so a small piece on a big bed can be seen."""
        bx, by, bw, bh = box
        m = 12.0
        sc0 = min((self.width() - 2 * m) / self.W, (self.height() - 2 * m) / self.H)
        if sc0 <= 0:
            return
        z = 0.6 * min((self.width() - 2 * m) / max(bw * sc0, 1e-6), (self.height() - 2 * m) / max(bh * sc0, 1e-6))
        z = max(1.0, min(40.0, z))
        sc = sc0 * z
        ox0 = (self.width() - self.W * sc0) / 2.0
        oy0 = (self.height() - self.H * sc0) / 2.0
        cx, cy = bx + bw / 2.0, by + bh / 2.0
        self.zoom = z
        self.pan = (self.width() / 2.0 - cx * sc - ox0, self.height() / 2.0 - cy * sc - oy0)
        self.update()

    def wheelEvent(self, ev):
        if self._map is None:
            return
        ox, oy, sc = self._map
        k = 1.25 if ev.angleDelta().y() > 0 else 0.8
        z = max(1.0, min(40.0, self.zoom * k))
        k = z / self.zoom
        mx, my = ev.position().x(), ev.position().y()
        # keep the point under the mouse where it is
        self.pan = (self.pan[0] + (mx - ox) * (1 - k), self.pan[1] + (my - oy) * (1 - k))
        self.zoom = z
        if z <= 1.0001:
            self.pan = (0.0, 0.0)
        self.update()

    def mouseDoubleClickEvent(self, ev):
        self.zoom, self.pan = 1.0, (0.0, 0.0)
        self.update()

    def mouseMoveEvent(self, ev):
        if self._drag is not None:
            x, y, px, py = self._drag
            dx, dy = ev.position().x() - x, ev.position().y() - y
            if abs(dx) + abs(dy) > 3 or self._drag_moved:
                self._drag_moved = True
                self.pan = (px + dx, py + dy)
                self.update()

    def mouseReleaseEvent(self, ev):
        moved = getattr(self, '_drag_moved', False)
        self._drag = None
        self._drag_moved = False
        if not moved:
            self.pick_at(ev)

    def mousePressEvent(self, ev):
        self._drag = (ev.position().x(), ev.position().y(), self.pan[0], self.pan[1])
        self._drag_moved = False

    def pick_at(self, ev):
        if self.sheet is None or self._map is None or self.on_pick is None:
            return
        ox, oy, sc = self._map
        x = (ev.position().x() - ox) / sc
        y = (ev.position().y() - oy) / sc
        for pt, cut, score, c, (bx, by, bw, bh) in self.sheet['parts']:
            if bx <= x <= bx + bw and by <= y <= by + bh and inside_outline((x, y), cut):
                self.on_pick(pt.get('piece'))
                return


class LaserKey(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 300)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPen
        from PySide6.QtCore import QPointF, QRectF
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        p.fillRect(self.rect(), QColor(250, 250, 248))
        y = 28
        rows = [(QColor(230, 0, 0), "Cut - right through (red)"),
                (QColor(30, 60, 230), "Score - a light pass, just marks it (blue)"),
                (QColor(0, 0, 0), "Engrave (black), if you pick engrave"),
                (QColor(0, 150, 0), "Piece numbers (green), if ticked")]
        for col, txt in rows:
            pen = QPen(col)
            pen.setWidthF(2.5)
            p.setPen(pen)
            p.drawLine(QPointF(20, y), QPointF(70, y))
            p.setPen(QColor(30, 30, 30))
            p.drawText(QPointF(82, y + 5), txt)
            y += 30
        # a finger joint
        y += 10
        p.drawText(QPointF(20, y), "Finger joints at the corners (seen from above):")
        y += 18
        x0 = 40
        t = 14
        pen = QPen(QColor(230, 0, 0))
        pen.setWidthF(2)
        p.setPen(pen)
        mat = QColor(204, 173, 128)
        for k in range(5):
            yy = y + k * 22
            if k % 2 == 0:
                p.fillRect(QRectF(x0, yy, 160, 22), mat)
                p.fillRect(QRectF(x0, yy, t, 22), mat.darker(115))
            else:
                p.fillRect(QRectF(x0 + t, yy, 146, 22), mat)
                p.fillRect(QRectF(x0, yy, t, 22), mat.darker(140))
        p.setPen(QColor(30, 30, 30))
        p.drawText(QPointF(x0 + 175, y + 50), "front wall")
        p.drawText(QPointF(x0 - 30, y + 135), "end wall (its fingers fill the gaps)")
        y += 150
        p.drawText(QRectF(20, y, self.width() - 40, 120), int(Qt.TextFlag.TextWordWrap),
                   "Window and door frames come on a Detail sheet: glue them on the front, round the openings. "
                   "Doors and window backs glue behind, and the clear glazing behind those.")
        p.end()


INFO_TEXT = ("<b>How to use it</b><br>"
             "1. Select the building (or some walls) in the model and click <b>Read the selection</b>. "
             "Each piece is laid out flat, seen from outside, at your scale.<br>"
             "2. Pick what you're cutting from, the scale and your laser's bed size on <b>1 Start</b> (or the other pages).<br>"
             "3. On <b>2 Parts</b>, untick pieces you don't want and choose which sheet each is cut from.<br>"
             "4. Click <b>Make laser files...</b> and pick a folder: each sheet is saved as an SVG and a DXF "
             "(open them in your laser program), with a building guide (PDF).<br><br>"
             "Red is cut, blue is scored (bricks, planks, tiles), black is engraved, green numbers. The walls "
             "lock together at the corners with finger joints sized for your material, and the laser's burn "
             "width is allowed for so they fit. Cut the test piece first to check the fit. Groups joined in "
             "Show / Hide's Groups tab come out as one piece, as in Scale Studio, and Scale Studio's <b>Plan the "
             "pieces</b> can send its pieces straight here.<br>"
             "Once a wood works, save it on <b>1 Start</b>: next time that sets its thickness, burn width and laser settings in one go. <b>9 Roof jig</b> makes a jig to sand a roof to its own pitch. Never cut PVC or vinyl.")

EDDY_TIPS = {
    "read the selection": "Reads what's selected in the model: each group with faces becomes a piece "
                          "(or groups a few levels in - see 'Pieces are'), laid out flat as seen from outside.",
    "make laser files...": "Saves every sheet as an SVG and a DXF (and the building guide as a PDF) in a "
                           "folder you pick, then opens the folder.",
    "scale": "The model scale the pieces are cut at.",
    "machine": "CNC router is experimental: nobody has cut with it yet, so try a small piece on scrap first and tell Eddy how it goes. Laser cutter: a fine beam - sharp corners, the burn width allowed for. CNC router: a round "
               "cutter - each inside corner gets a round notch so square parts fit, and your CNC program allows "
               "for the cutter's width (the pieces are drawn their true size).",
    "cutter (bit) width": "The width of the cutter you cut the pieces out with (an 1/8 inch bit is 3.175 mm). "
                          "Sets the round notches in the corners, and warns of parts too fine for it.",
    "round notches in the inside corners (dog-bones)": "A round cutter can't cut a sharp inside corner, so "
        "finger joints and window corners wouldn't fit. A small round notch the cutter's size in each inside "
        "corner lets the square part go right in.",
    "laser bed": "The size of your laser's cutting area (or the sheet of material you cut from). The "
                 "pieces are packed onto sheets this size.",
    "sheet width": "The cutting area's width.",
    "sheet height": "The cutting area's depth.",
    "margin": "Blank border kept round each sheet.",
    "gap between pieces": "Space left between pieces - at least the burn width, more for thick wood.",
    "or what is it?": "What the walls, roofs and floors are cut from. Its thickness sets the finger joints.",
    "how thick? (measure it)": "The material's real thickness - measure it, MDF and ply are often a little off.",
    "what is it?": "What the window and door frames, the doors and window backs are cut from - "
                       "thin card or ply is best.",
    "which plastic?": "What the glazing is cut from - clear plastic (PET) or thin acrylic.",
    "@cb_joints": "Finger joints: the walls lock together at the corners. Overlap: the end walls are made "
               "shorter by the thickness, to fit between the side walls. Brick by brick: a tooth for every row of bricks, so each wall's cut ends show "
               "as half bricks in the next, like a real corner. Mitred: the walls are full size on the "
               "outside and you sand the backs of the corners to 45 degrees, so the bricks meet with no joint to "
               "see. None: every piece its full size.",
    "save the jig...": "Cuts a ramp to stand on your disc sander's table, made to its size: slide a "
        "wall down it, brick face down, and the corner comes out at 45 degrees.",
    "width of the corner fingers": "About how wide each finger is (they're spread evenly along the corner, an odd number "
                    "so both ends are the same).",
    "a wood i've saved": "Woods and cards you've tested: the thickness, burn width, slot that grips, laser power and speed "
                    "and the size of the sheet, all set in one go. 3D Scale Studio uses the same list.",
    "room to slide joints together": "How much looser each finger's gap is than the finger that goes in it. 0.2 mm slides "
                              "together by hand and still glues well. 0 is a very tight fit.",
    "make the corner tabs look like corner stones": "Each corner finger is a whole number of brick rows high with a "
        "stone's outline scored on it, so the ends of the tabs look like the corner stones (quoins) of the building.",
    "a base the walls drop into": "Tabs along the bottom of the walls drop into "
        "slots in a base. The tabs and slots are the thickness of the material you picked - nothing to set. If the "
        "model has its own flat base, the slots are cut in that.",
    "cut the window panes on my laser": "Makes a sheet of window panes to cut from clear plastic. A "
        "diode laser (the blue light sort, like the Falcon) can't cut clear plastic - the light goes straight "
        "through - so leave it off and cut the panes with a knife.",
    "base sticks out by": "How far the base goes past the walls all round, like a bit of pavement. It isn't the "
                          "material's thickness. Not used if the model has its own base.",
    "chimneys in layers, with a tongue through the roof": "A chimney is cut as layers you glue side by side, shaped "
        "to sit on the roof, the middle one with a tongue that drops through a slot in the roof.",
    "blue lines (bricks)": "The power and speed for the blue lines (bricks, planks). For your notes: they're shown when you "
                "save the files and in the guide - you set them in your laser program.",
    "red lines (cut out)": "The power, speed and number of passes for the red lines (cut right through).",
    "save a brick test...": "Four patches of brickwork at your scale in four colours, to score at 40, 60, 80 and 100% "
                            "power. Paint it and see which still shows.",
    "each brick joint as one line (long rows and short uprights)": "The mortar between the bricks is one line, so the "
        "bricks keep their shape. Unticked: a line round every brick (it burns twice and the bricks shrink).",
    "how wide a blue line comes out": "How wide a line your laser burns. Where the joint is wider than that, long rows are "
                              "two lines close together.",
    "how wide the laser burns": "How much the laser burns away (the kerf) - about 0.1 mm for a diode laser, 0.15-0.2 "
                        "mm for a CO2. Every piece is made bigger by half of it all round, so the pieces "
                        "come out the right size and the joints fit. Cut the test piece to check.",
    "make a test sheet to play with...": "Saves one small SVG to cut from your own material: brickwork at four powers, two pieces that lock together and a comb of slots, a key and a 20 mm square to cut from your own "
                               "material. Push the key into each slot to find the one that grips.",
    "2 the 20 mm square came out at": "The test's 20 mm square, measured across with calipers (both ways, and use the "
                       "middle figure). What's missing is the laser's burn width.",
    "slot that grips": "The number by the slot the key pushes into firmly and stays put. If it's between "
                       "two, type the size half way.",
    "set the burn width from my test": "Works out the laser burn width from the square and puts it in for you.",
    "trim off bumps smaller than": "Leave this at 0.6. Takes off little steps round the outside of a wall (the ends of cladding ribs "
                          "poking up along a gable), so the cut edge is clean. 0 leaves it as it is.",
    "lines": "Score: a light pass that marks the bricks, stones, planks and tiles on the face. Engrave: "
             "the same lines, as engraving. None: plain pieces.",
    "leave out lines shorter than": "Leaves out very short lines (the laser just makes dots of them).",
    "frames to glue on the front": "The frames, glazing bars and "
        "sills round each window and door come out as pieces of their own on the Detail sheet, to glue on "
        "the front - so they stand out from the wall like the real thing.",
    "doors and windows to glue in behind": "A door or window set back in "
        "its opening is cut as a piece of its own, a little bigger than the opening, to glue in behind it.",
    "clear glazing behind the windows": "A piece of clear plastic for each window, a little bigger than "
                                        "the opening, to glue in behind it.",
    "doors behind overlap the hole by": "How far the glazing and the pieces glued behind an opening reach past "
                                  "it all round, for the glue.",
    "score each piece's number on it": "A small number scored on each piece (green). Handy, but it shows "
                                       "on the front - the building guide has the numbers anyway.",
    "test pieces on the first sheet": "Two small pieces with a slot as wide as the material: cut them "
                                       "first and slot them together, to check the fit of your material "
                                       "and burn width before cutting the lot.",
    "svg files": "Opens in nearly every laser program. Red is cut, blue scored, black engraved.",
    "falcon files, with the power and speed filled in (creality falcon a1 pro 20w)": "Opens in Falcon Design Space with File, Open Project. The blue and red lines have the power and speed from page 7 already set. Only for the wood on page 1.",
    "dxf files": "For laser programs that like DXF: layers CUT, SCORE (or ENGRAVE) and NUMBERS, in mm.",
    "building guide (pdf)": "How to cut and build it, the list of parts, and every sheet with its pieces "
                            "numbered.",
    "kit name": "Starts the name of every file. Empty: the name of the first group.",
    "pieces are": "How the model is split into pieces - the same as Scale Studio's Pieces page.",
    "leave out the frame (keep the fascia, barge and soffit boards)": "Subframe's studs, plates, trusses "
        "and glazing frames aren't wanted (the board is the strength). The boards on the outside stay in.",
    "join slates, tiles and cladding onto the piece under them": "Roof Tiles, Corrugated Iron and Wood "
        "Planking make their covering as a piece of its own. Ticked, it's scored onto the roof slope or wall "
        "it lies on, as one piece.",
    "tick all": "Cuts every piece.",
    "untick all": "Cuts none - then tick the ones you want.",
    "open the folder": "Opens the folder the last laser files were saved in.",
    "sheet": "Which sheets to look at: Main (walls and roofs), Detail (frames, doors) or Clear (glazing).",
}

LASER_SCALES = [("1:80", 80.0)] + list(SCALES)


class LaserCutDialog(QDialog):
    def __init__(self, viewport, tool):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self.user_presets = load_presets()
        self.raw, self.pieces, self.flat_cache, self.entities = [], [], {}, []
        self.parts, self.sheets, self.too_big, self.notes = [], {}, [], []
        self.idx = []
        self.choices = {}
        self.centre = None
        self._busy = False
        self.plan = None
        self.has_base = False
        self.lit = None
        st = load_settings()
        lay = QVBoxLayout(self)
        self.info_box = QLabel(INFO_TEXT)
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)
        row = QHBoxLayout()
        lay.addLayout(row)

        # left: preview and key
        self.left = QTabWidget()
        pv = QWidget()
        pvl = QVBoxLayout(pv)
        pvl.setContentsMargins(0, 0, 0, 0)
        self.preview = LaserPreview()
        self.preview.on_pick = self.pick_in_list
        pvl.addWidget(self.preview, 1)
        nav = QHBoxLayout()
        nav.addWidget(QLabel("Sheet"))
        self.cb_kind = ListCombo()
        for k, lab in KINDS_NAMES:
            self.cb_kind.addItem(lab, k)
        nav.addWidget(self.cb_kind)
        self.b_prev = QPushButton("◀")
        self.b_next = QPushButton("▶")
        for b in (self.b_prev, self.b_next):
            b.setFixedWidth(36)
        self.lbl_sheet = QLabel("No sheets yet")
        nav.addWidget(self.b_prev)
        nav.addWidget(self.lbl_sheet, 1)
        nav.addWidget(self.b_next)
        self.ck_labels = QCheckBox("Show piece numbers")
        self.ck_labels.setToolTip("Labels to help you find a piece. They're only on the screen: they never get cut or burnt.")
        self.ck_labels.setChecked(bool(st.get('show_labels', False)))
        self.preview.labels = self.ck_labels.isChecked()

        def labels_(on):
            self.preview.labels = bool(on)
            self.preview.update()
            save_settings(show_labels=bool(on))
        self.ck_labels.toggled.connect(labels_)
        nav.addWidget(self.ck_labels)
        pvl.addLayout(nav)
        self.sheet_index = 0
        self.b_prev.clicked.connect(lambda: self.show_sheet(self.sheet_index - 1))
        self.b_next.clicked.connect(lambda: self.show_sheet(self.sheet_index + 1))
        self.cb_kind.currentIndexChanged.connect(lambda *_: self.show_sheet(0))
        self.left.addTab(pv, "Preview")
        self.left.addTab(LaserKey(), "Key")
        self.jig_view = JigPreview()
        # 3.6: on the sander, or laid out on the sheets it's cut from
        self.jig_box = QWidget()
        jl = QVBoxLayout(self.jig_box)
        jl.setContentsMargins(0, 0, 0, 0)
        self.jig_sheet = LaserPreview()
        self.jig_sheet.hide()
        jl.addWidget(self.jig_view, 1)
        jl.addWidget(self.jig_sheet, 1)
        self.jig_print = PrintPreview()
        self.jig_print.hide()
        jl.addWidget(self.jig_print, 1)
        self.jig_key = QLabel("")
        self.jig_key.setWordWrap(True)
        self.jig_key.hide()
        jl.addWidget(self.jig_key)
        jr = QHBoxLayout()
        self.b_jig_on, self.b_jig_cut = QPushButton("On the sander"), QPushButton("Sheets to cut")
        self.b_jig_3d = QPushButton("Parts to print")
        for b_, k_ in ((self.b_jig_on, 0), (self.b_jig_cut, 1), (self.b_jig_3d, 2)):
            b_.setCheckable(True)
            b_.setChecked(not k_)
            b_.clicked.connect(lambda _c=False, q_=k_: self.jig_show(q_))
            jr.addWidget(b_)
        self.b_jig_prev, self.b_jig_next, self.lbl_jig = QPushButton("\u25c4"), QPushButton("\u25ba"), QLabel("")
        for b_, d_ in ((self.b_jig_prev, -1), (self.b_jig_next, 1)):
            b_.setMaximumWidth(40)
            b_.clicked.connect(lambda _c=False, q_=d_: self.jig_turn(q_))
        ja = QHBoxLayout()
        ja.addWidget(self.b_jig_prev)
        ja.addWidget(self.lbl_jig)
        ja.addWidget(self.b_jig_next)
        ja.addStretch(1)
        jl.addLayout(ja)
        jl.addLayout(jr)
        for w_ in (self.b_jig_prev, self.b_jig_next, self.lbl_jig):
            w_.hide()
        self.jig_sheets, self.jig_at = [], 0
        self.jig_timer = QTimer(self)
        self.jig_timer.setSingleShot(True)
        self.jig_timer.timeout.connect(self.jig_layout)
        self.left.addTab(self.jig_box, "Corner jig")
        self.roof_view = RoofPreview()
        self.left.addTab(self.roof_view, "Roof jig")
        row.addWidget(self.left, 1)

        self.tabs = QTabWidget()
        row.addWidget(self.tabs, 1)

        # --- Start here
        ps = QWidget()
        fs = QVBoxLayout(ps)
        self.tabs.addTab(ps, "1 Start")

        def step(text):
            l_ = QLabel(text)
            l_.setWordWrap(True)
            l_.setStyleSheet("font-weight: bold; margin-top: 8px;")
            fs.addWidget(l_)
        intro = QLabel("Cut your model on a laser cutter: every wall, roof and floor laid out flat on "
                       "sheets, with the bricks, planks and tiles scored on, finger joints at the corners, "
                       "and the window frames, doors and glazing as pieces of their own.")
        intro.setWordWrap(True)
        fs.addWidget(intro)
        step("1  What are you cutting from?")
        f1 = QFormLayout()
        self.cb_scale2 = ListCombo()
        self.cb_bed2 = ListCombo()
        self.cb_mat2 = ListCombo()
        self.f1 = f1
        fs.addLayout(f1)
        self.lbl_wood = QLabel("")
        self.lbl_wood.setWordWrap(True)
        fs.addWidget(self.lbl_wood)
        step("2  Your scale and your laser:")
        f2 = QFormLayout()
        f2.addRow("Scale", self.cb_scale2)
        f2.addRow("Laser bed", self.cb_bed2)
        fs.addLayout(f2)
        step("3  Select the building (or some walls) in the model, then:")
        self.b_read2 = QPushButton("Read the selection")
        fs.addWidget(self.b_read2)
        step("4  Pieces, joints and detail (or leave them as they are):")
        rb_ = QHBoxLayout()
        b_parts = QPushButton("2 Parts")
        b_joints = QPushButton("3 Joints")
        b_det = QPushButton("4 Detail")
        self.b_start_jig = QPushButton("8 Corner jig")
        self.b_start_jig.setToolTip("Mitred corners? See the 45 degree jig for your disc sander and save it to cut.")
        self.b_start_roof = QPushButton("9 Roof jig")
        self.b_start_roof.setToolTip("Sand a roof to its own pitch, whatever it is - over 45 degrees too.")
        self.b_start_roof.clicked.connect(lambda: self.tabs.setCurrentWidget(self.roof_pg))
        for b in (b_parts, b_joints, b_det, self.b_start_jig, self.b_start_roof):
            rb_.addWidget(b)
        fs.addLayout(rb_)
        step("5  Make the files:")
        self.b_make2 = QPushButton("Make laser files...")
        fs.addWidget(self.b_make2)
        self.lbl_start = QLabel("")
        self.lbl_start.setWordWrap(True)
        self.lbl_start.setStyleSheet("color: gray;")
        fs.addWidget(self.lbl_start)
        fs.addStretch(1)

        # --- Parts
        pp = QWidget()
        fp = QVBoxLayout(pp)
        self.tabs.addTab(pp, "2 Parts")
        rp = QHBoxLayout()
        rp.addWidget(QLabel("Pieces are"))
        self.cb_depth = ListCombo()
        for lab, k in DEPTHS:
            self.cb_depth.addItem(lab, k)
        rp.addWidget(self.cb_depth, 1)
        fp.addLayout(rp)
        self.cb_noframe = QCheckBox("Leave out the frame (keep the fascia, barge and soffit boards)")
        self.cb_noframe.setChecked(bool(st.get('skip_frame', True)))
        fp.addWidget(self.cb_noframe)
        self.cb_covers = QCheckBox("Join slates, tiles and cladding onto the piece under them")
        self.cb_covers.setChecked(bool(st.get('join_covers', True)))
        fp.addWidget(self.cb_covers)
        self.cb_gables = QCheckBox("Join each gable to the wall it stands on (cut as one piece)")
        self.cb_gables.setChecked(bool(st.get('join_gables', True)))
        self.cb_gables.setToolTip("An end wall and the gable on top of it come out as one part - no join "
                                  "across the wall to glue or line up.")
        fp.addWidget(self.cb_gables)
        self.tbl = QTableWidget(0, 6)
        self.tbl.setHorizontalHeaderLabels(["Cut", "No.", "Piece", "Cut from", "Seen from", "Lines"])
        self.tbl.verticalHeader().setVisible(False)
        self.tbl.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.tbl.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        hh = self.tbl.horizontalHeader()
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        for c in (0, 1, 3, 4, 5):
            hh.setSectionResizeMode(c, QHeaderView.ResizeMode.ResizeToContents)
        fp.addWidget(self.tbl, 1)
        note = QLabel("Cut from: Main is the walls' material, Detail the thin one for frames and doors, Clear "
                      "for glazing. Click a piece here to see it, or click a piece in the preview to find it here. "
                      "Ctrl+click to pick more than one, then Join picked to cut them as one piece.")
        note.setWordWrap(True)
        note.setStyleSheet("color: gray;")
        fp.addWidget(note)
        rb = QHBoxLayout()
        b_all = QPushButton("Tick all")
        b_none = QPushButton("Untick all")
        rb.addWidget(b_all)
        rb.addWidget(b_none)
        b_join = QPushButton("Join picked")
        b_join.setToolTip("Ctrl+click two or more pieces that lie flat together (a wall and the gable on it, "
                          "two halves of a wall), then this: they're cut as one piece.")
        b_split = QPushButton("Split")
        b_split.setToolTip("Splits a joined piece back into its pieces.")
        rb.addWidget(b_join)
        rb.addWidget(b_split)
        b_join.clicked.connect(self.join_picked)
        b_split.clicked.connect(self.split_picked)
        rb.addStretch(1)
        fp.addLayout(rb)
        b_all.clicked.connect(lambda: self.tick_all(True))
        b_none.clicked.connect(lambda: self.tick_all(False))
        self.tbl.itemSelectionChanged.connect(self.piece_picked)
        self.tbl.cellClicked.connect(lambda *_: self.piece_picked())

        # --- Material (4.11: a question at a time)
        pm = QWidget()
        pml = QVBoxLayout(pm)
        fm = QFormLayout()                              # what goes on the Testing page is made here, then moved
        self.pm = pm
        self.tabs.addTab(pm, "3 Joints")

        def group(title):
            g_ = QGroupBox(title)
            g_.setStyleSheet("QGroupBox { font-weight: bold; }")
            f_ = QFormLayout(g_)
            pml.addWidget(g_)
            f_.box = g_
            return f_
        self.cb_mat, self.cb_dmat, self.cb_cmat = ListCombo(), ListCombo(), ListCombo()
        self.sp_thick = self._spin(0.2, 12.0, 2, " mm")
        self.sp_thick2 = self._spin(0.2, 12.0, 2, " mm")
        self.sp_dthick = self._spin(0.2, 12.0, 2, " mm")
        self.sp_cthick = self._spin(0.2, 12.0, 2, " mm")
        self.cb_mine, self.cb_mine2 = ListCombo(), ListCombo()
        for cb in (self.cb_mat, self.cb_dmat, self.cb_cmat, self.cb_mat2):
            for lab, _th, _rgb in MATERIALS:
                cb.addItem("Something else" if lab == "My own" else lab, lab)
        g1 = group("")                                  # these work behind the ones on page 1
        g1.box.hide()
        self.g1 = g1
        mrow = QHBoxLayout()
        g1.addRow(self.cb_mine)
        mrow.addWidget(self.cb_mine2, 1)
        self.b_mine_save = QPushButton("Save it...")
        self.b_mine_save.setToolTip("Saves this wood under a name, with its thickness and the laser settings that worked, so next time you just pick it.")
        self.b_mine_del = QPushButton("Remove")
        mrow.addWidget(self.b_mine_save)
        mrow.addWidget(self.b_mine_del)
        g1.addRow("or what is it?", self.cb_mat)
        g1.addRow("How thick? (measure it)", self.sp_thick)
        self.f1.addRow("A wood I've saved", mrow)
        self.f1.addRow("or what is it?", self.cb_mat2)
        self.f1.addRow("How thick? (measure it)", self.sp_thick2)
        g2 = group("1  What are the doors, window frames and trims cut from?")
        self.ck_same = QCheckBox("The same wood as the walls")
        g2.addRow(self.ck_same)
        g2.addRow("What is it?", self.cb_dmat)
        g2.addRow("How thick is it?", self.sp_dthick)
        # its own page: hardly anybody needs it
        self.glass_pg = QWidget()
        gl_ = QVBoxLayout(self.glass_pg)
        l_ = QLabel("<b>Most people can leave this page alone.</b><br>It's only for cutting the clear window panes out with your laser, and that "
                    "takes a CO2 laser. The light from a diode laser (the blue sort, like the Falcon) goes straight through clear plastic. "
                    "With one of those, leave this unticked and cut the panes from clear plastic with a knife.")
        l_.setWordWrap(True)
        gl_.addWidget(l_)
        g3 = QFormLayout()
        gl_.addLayout(g3)
        self.ck_glazing = QCheckBox("Cut the window panes on my laser")
        g3.addRow(self.ck_glazing)
        g3.addRow("Which plastic?", self.cb_cmat)
        g3.addRow("How thick is the plastic?", self.sp_cthick)
        gl_.addStretch(1)
        g4 = group("2  How do the walls join at the corners?")
        self.cb_joints = ListCombo()
        for lab, k in JOINTS:
            self.cb_joints.addItem(lab, k)
        g4.addRow(self.cb_joints)
        self.sp_finger = self._spin(2.0, 40.0, 1, " mm")
        fm.addRow("Finger width", self.sp_finger)
        self.sp_slack = self._spin(0.0, 1.0, 2, " mm")
        self.sp_slack.setSingleStep(0.05)
        fm.addRow("Room to slide together", self.sp_slack)
        self.ck_quoins = QCheckBox("Make the corner tabs look like corner stones")
        g4.addRow(self.ck_quoins)
        self.sp_rows = self._spin(1, 8, 0, "")
        self.sp_rows.setToolTip("1: every other row of bricks is cut, like a real wall. If the teeth are too fine to cut or they snap, try 2 or 3.")
        g4.addRow("Rows of bricks to a tooth", self.sp_rows)
        self.lbl_bond = QLabel("")
        self.lbl_bond.setWordWrap(True)
        self.lbl_bond.setStyleSheet("color: gray;")
        g4.addRow(self.lbl_bond)
        self.g4 = g4
        self.b_jig = QPushButton("Make a jig to sand these corners...")
        self.b_jig.clicked.connect(lambda: self.tabs.setCurrentWidget(self.jig_pg))
        g4.addRow(self.b_jig)
        g5 = group("3  Extras")
        self.ck_base = QCheckBox("A base the walls drop into")
        self.sp_edge = self._spin(0.0, 60.0, 1, " mm")
        g5.addRow(self.ck_base)
        g5.addRow("Base sticks out by", self.sp_edge)
        self.ck_base.toggled.connect(lambda on: g5.setRowVisible(self.sp_edge, on))
        self.ck_stacks = QCheckBox("Chimneys in layers, with a tongue through the roof")
        g5.addRow(self.ck_stacks)
        self.mat_forms = (g2, g3, g5)
        self.sp_kerf = self._spin(0.0, 1.0, 2, " mm")
        self.sp_kerf.setSingleStep(0.02)
        fm.addRow("Laser burn width", self.sp_kerf)
        tbox = QGroupBox("Only for a wood you haven't tested yet")
        tl = QVBoxLayout(tbox)
        srow = QHBoxLayout()
        srow.addWidget(QLabel("1"))
        self.b_slot = QPushButton("Make a test sheet to play with...")
        srow.addWidget(self.b_slot)
        srow.addStretch(1)
        tl.addLayout(srow)
        srow = QHBoxLayout()
        srow.addWidget(QLabel("2  The 20 mm square came out at"))
        self.sp_square = self._spin(0.0, 21.0, 2, " mm")
        self.sp_square.setValue(20.0)
        self.sp_square.setSingleStep(0.01)
        srow.addWidget(self.sp_square)
        srow.addWidget(QLabel("The slot that grips"))
        self.sp_slot = self._spin(0.0, 12.0, 2, " mm")
        self.sp_slot.setSingleStep(0.05)
        srow.addWidget(self.sp_slot)
        srow.addStretch(1)
        tl.addLayout(srow)
        srow = QHBoxLayout()
        srow.addWidget(QLabel("3"))
        self.b_slot_use = QPushButton("Set the burn width from my test")
        srow.addWidget(self.b_slot_use)
        srow.addStretch(1)
        tl.addLayout(srow)
        self.lbl_slot = QLabel("One small sheet with everything to try: slots of different widths and a loose key to push "
                               "in them, two pieces that lock together like the corner of a building, a square to measure "
                               "and brickwork at four powers (blue 40%, green 60%, magenta 80%, orange 100%). Type your "
                               "wood's thickness in on page 1 first. When you're happy, save it there "
                               "and you won't need this again for that wood.")
        self.lbl_slot.setWordWrap(True)
        self.lbl_slot.setStyleSheet("color: gray;")
        tl.addWidget(self.lbl_slot)
        fm.addRow(tbox)
        self.b_slot.clicked.connect(self.save_test_sheet)
        self.b_slot_use.clicked.connect(self.use_slot)
        prow_ = QHBoxLayout()
        self.sp_spow = self._spin(0, 100, 0, " %")
        self.sp_sspd = self._spin(0, 60000, 0, " mm/min")
        self.sp_cpow = self._spin(0, 100, 0, " %")
        self.sp_cspd = self._spin(0, 60000, 0, " mm/min")
        self.sp_pass = self._spin(1, 20, 0, "")
        self.sp_sspd.setSingleStep(100)
        self.sp_cspd.setSingleStep(50)
        prow_.addWidget(self.sp_spow)
        prow_.addWidget(self.sp_sspd)
        self.b_brick = QPushButton("Save a brick test...")      # (in the test sheet now)
        self.b_brick.hide()
        self.b_brick.setParent(pm)
        prow_.addStretch(1)
        fm.addRow("Score at", prow_)
        self.row_score = prow_
        prow_ = QHBoxLayout()
        self.row_cut = prow_
        prow_.addWidget(self.sp_cpow)
        prow_.addWidget(self.sp_cspd)
        prow_.addWidget(QLabel("Passes"))
        prow_.addWidget(self.sp_pass)
        prow_.addStretch(1)
        fm.addRow("Cut at", prow_)
        self.b_brick.clicked.connect(self.save_brick_test)
        self.b_mine_save.clicked.connect(self.save_mine)
        self.b_mine_del.clicked.connect(self.delete_mine)
        self.sp_tidy = self._spin(0.0, 3.0, 1, " mm")
        self.sp_tidy.setSingleStep(0.1)
        fm.addRow("Trim off tiny bumps", self.sp_tidy)
        mn = QLabel("Never cut PVC or vinyl (some plastic card is PVC) - its fumes are poisonous and wreck "
                    "the laser. MDF, ply, card, acrylic and PET are fine.")
        mn.setWordWrap(True)
        mn.setStyleSheet("color: #b71c1c;")
        pml.addWidget(mn)
        pml.addStretch(1)

        # --- Detail & windows
        pd = QWidget()
        fd = QFormLayout(pd)
        self.tabs.addTab(pd, "4 Detail")
        self.cb_detail = ListCombo()
        for lab, k in DETAILS:
            self.cb_detail.addItem(lab, k)
        fd.addRow("Lines", self.cb_detail)
        self.ck_mortar = QCheckBox("Each brick joint as one line (long rows and short uprights)")
        fd.addRow(self.ck_mortar)
        self.sp_burn = self._spin(0.05, 1.0, 2, " mm")
        self.sp_burn.setSingleStep(0.01)
        fd.addRow("Width of a scored line", self.sp_burn)
        self.sp_minline = self._spin(0.0, 5.0, 1, " mm")
        self.sp_minline.setSingleStep(0.1)
        fd.addRow("Leave out lines shorter than", self.sp_minline)
        self.cb_dooras, self.cb_winas = ListCombo(), ListCombo()
        for cb_, nm_, tip_ in ((self.cb_dooras, "Doors", "The doors are burnt on the wall like the bricks, so the wall stays solid there."),
                               (self.cb_winas, "Windows", "The windows are burnt on the wall like the bricks. To put lights and curtains behind, cut them out.")):
            cb_.addItem("Cut out", 'cut')
            cb_.addItem("Burnt on the wall (not cut out)", 'drawn')
            cb_.setToolTip("Burnt on the wall: " + tip_)
            fd.addRow(nm_, cb_)
        self.fd = fd
        self.ck_frames = QCheckBox("Frames to glue on the front")
        fd.addRow(self.ck_frames)
        self.ck_doors = QCheckBox("Doors and windows to glue in behind")
        fd.addRow(self.ck_doors)
        self.sp_overlap = self._spin(0.0, 10.0, 1, " mm")
        fd.addRow("Bigger than the opening by", self.sp_overlap)
        self.cb_numbers = ListCombo()
        for lab_, k_ in (("On the tabs and inside the base (hidden)", 'tabs'), ("On the front of every piece", 'face'), ("Don't number them", 'none')):
            self.cb_numbers.addItem(lab_, k_)
        self.cb_numbers.setToolTip("On the tabs: each wall's number is burnt on the tabs that drop into the base, and by the slots they go in, on the "
                                   "inside. It's all hidden once it's built. Pieces with no tabs, like the roof, don't get one: the building guide has them.")
        fd.addRow("Burn the numbers", self.cb_numbers)
        self.ck_test = QCheckBox("Put the joint test pieces on the building's first sheet too")
        fd.addRow(self.ck_test)

        # --- Sheets
        pa = QWidget()
        fa = QFormLayout(pa)
        self.tabs.addTab(self.glass_pg, "5 Glazing")
        self.tabs.addTab(pa, "6 Sheets")
        self.cb_machine = ListCombo()
        self.cb_machine.addItem("Laser cutter", 'laser')
        self.cb_machine.addItem("CNC router (experimental)", 'cnc')
        fa.addRow("Machine", self.cb_machine)
        self.sp_bit = self._spin(0.2, 12.0, 3, " mm")
        self.sp_bit.setSingleStep(0.1)
        fa.addRow("Cutter (bit) width", self.sp_bit)
        self.ck_dogbone = QCheckBox("Round notches in the inside corners (dog-bones)")
        fa.addRow(self.ck_dogbone)
        self.cb_scale = ListCombo()
        for lab, v in LASER_SCALES:
            self.cb_scale.addItem(lab, v)
            self.cb_scale2.addItem(lab, v)
        fa.addRow("Scale", self.cb_scale)
        self.cb_bed = ListCombo()
        for lab, wh in LASER_BEDS:
            self.cb_bed.addItem(lab, lab)
            self.cb_bed2.addItem(lab, lab)
        fa.addRow("Laser bed", self.cb_bed)
        self.sp_w = self._spin(50, 2000, 0, " mm")
        self.sp_h = self._spin(50, 2000, 0, " mm")
        fa.addRow("Sheet width", self.sp_w)
        fa.addRow("Sheet height", self.sp_h)
        self.sp_margin = self._spin(0, 30, 1, " mm")
        fa.addRow("Margin", self.sp_margin)
        self.sp_gap = self._spin(0.5, 30, 1, " mm")
        fa.addRow("Gap between pieces", self.sp_gap)
        self.ck_svg = QCheckBox("SVG files")
        self.ck_dxf = QCheckBox("DXF files")
        self.ck_falcon = QCheckBox("Falcon files, with the power and speed filled in (Creality Falcon A1 Pro 20W)")
        self.ck_guide = QCheckBox("Building guide (PDF)")
        for c in (self.ck_falcon, self.ck_svg, self.ck_dxf, self.ck_guide):
            fa.addRow(c)
        self.ed_name = QLineEdit()
        self.ed_name.setPlaceholderText("(the name of the first group)")
        fa.addRow("Kit name", self.ed_name)
        self.lbl_summary = QLabel("")
        self.lbl_summary.setWordWrap(True)
        self.lbl_summary.setStyleSheet("color: gray;")
        fa.addRow(self.lbl_summary)

        # --- Testing & extras: set once for a wood, so out of the way
        px = QWidget()
        fx = QFormLayout(px)
        l_ = QLabel("<b>Cut this wood before?</b> Pick it on page 1 and leave this page alone.")
        l_.setWordWrap(True)
        fx.addRow(l_)
        fm.takeRow(tbox)
        fx.addRow(tbox)
        gp_ = QGroupBox("The power and speed that worked")
        fg_ = QFormLayout(gp_)
        for form, w_ in ((fm, self.row_score), (fm, self.row_cut)):
            form.takeRow(w_)
        fg_.addRow("Blue lines (bricks)", self.row_score)
        fg_.addRow("Red lines (cut out)", self.row_cut)
        l_ = QLabel("Got a Creality Falcon A1 Pro 20W? Tick Falcon files on page 6 and these are filled in for you. For any other laser this is just a note: SVG and DXF files can't carry them, so type them into your laser program each time.")
        l_.setWordWrap(True)
        l_.setStyleSheet("color: #b71c1c;")
        fg_.addRow(l_)
        fx.addRow(gp_)
        self.b_fine = QPushButton("Show the fine tuning (you hardly ever need it)")
        self.b_fine.setCheckable(True)
        fx.addRow(self.b_fine)
        self.fine_box = QWidget()
        ff_ = QFormLayout(self.fine_box)
        ff_.setContentsMargins(0, 0, 0, 0)
        for form, w_, lab_ in ((fm, self.sp_kerf, "How wide the laser burns"), (fm, self.sp_slack, "Room to slide joints together"),
                               (fm, self.sp_finger, "Width of the corner fingers"), (fm, self.sp_tidy, "Trim off bumps smaller than"),
                               (fd, self.sp_burn, "How wide a blue line comes out"), (fd, self.sp_minline, "Leave out lines shorter than"),
                               (fd, self.sp_overlap, "Doors behind overlap the hole by"), (fd, self.ck_mortar, None), (fd, self.ck_test, None)):
            r_ = form.takeRow(w_)
            if r_.labelItem is not None and r_.labelItem.widget() is not None:
                r_.labelItem.widget().deleteLater()
            if lab_:
                ff_.addRow(lab_, w_)
            else:
                ff_.addRow(w_)
        self.fine_box.hide()
        self.b_fine.toggled.connect(self.fine_box.setVisible)
        self.b_fine.toggled.connect(lambda on: self.b_fine.setText("Hide the fine tuning" if on else "Show the fine tuning (you hardly ever need it)"))
        fx.addRow(self.fine_box)
        self.tabs.addTab(px, "7 Testing")

        # --- 3.1: Sanding jig
        self.jig_pg = self._jig_page()
        self.tabs.addTab(self.jig_pg, "8 Corner jig")
        self.roof_pg = self._roof_page()
        self.tabs.addTab(self.roof_pg, "9 Roof jig")

        # --- presets
        prow = QHBoxLayout()
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = ListCombo()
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
        self.btn_preset_save = b_save
        b_saveas = QPushButton("Save as...")
        b_del = QPushButton("Delete")
        b_dir = QPushButton("Folder")
        for b in (b_save, b_saveas, b_del, b_dir):
            prow.addWidget(b)
        lay.addLayout(prow)
        b_save.clicked.connect(self.save_preset)
        b_saveas.clicked.connect(lambda: self.save_preset_as())
        b_del.clicked.connect(self.delete_preset)
        b_dir.clicked.connect(self.open_preset_folder)

        # --- buttons
        brow = QHBoxLayout()
        self.b_read = QPushButton("Read the selection")
        self.b_make = QPushButton("Make laser files...")
        self.b_make.setDefault(True)
        self.b_folder = QPushButton("Open the folder")
        self.b_send = QPushButton("Open in my laser program \u25be")
        self.b_send.setToolTip("Pick a sheet and it opens in your laser program, ready to cut. Falcon files open in Falcon by themselves; for any "
                               "other laser, choose your program once and it's remembered.")
        self.b_send.setStyleSheet("QPushButton{background:#c0560c;color:white;font-weight:bold;padding:5px 12px;border-radius:4px}"
                                  "QPushButton:disabled{background:#c9ccd1;color:#666}")
        self.b_send.clicked.connect(self.send_menu)
        self.sent_ = set()
        brow.addWidget(self.b_read)
        brow.addWidget(self.b_make)
        brow.addWidget(self.b_send)
        brow.addWidget(self.b_folder)
        brow.addStretch(1)
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.setToolTip("Shows how to use it.")
        self.b_info.toggled.connect(self.info_box.setVisible)
        brow.addWidget(self.b_info)
        self.cb_lasttab = QCheckBox("Open at the last page used")
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        brow.addWidget(self.cb_lasttab)
        b_close = QPushButton("Close")
        brow.addWidget(b_close)
        lay.addLayout(brow)
        self.lbl_report = QLabel("")
        self.lbl_report.setWordWrap(True)
        lay.addWidget(self.lbl_report)

        for b in (self.b_read, self.b_read2):
            b.clicked.connect(self.read_selection)
        for b in (self.b_make, self.b_make2):
            b.clicked.connect(self.make_files)
        self.b_folder.clicked.connect(self.open_last_folder)
        b_parts.clicked.connect(lambda: self.tabs.setCurrentIndex(1))
        b_joints.clicked.connect(lambda: self.tabs.setCurrentIndex(2))
        b_det.clicked.connect(lambda: self.tabs.setCurrentIndex(3))
        self.b_start_jig.clicked.connect(lambda: self.tabs.setCurrentWidget(self.jig_pg))
        b_close.clicked.connect(self.close)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.relayout)
        if st.get('openings') == 'drawn' and 'door_as' not in st:      # 4.15 had one choice for the two
            st['door_as'] = 'drawn'
        if 'falcon' not in st and 'falcon' in str(st.get('my_material') or '').lower():
            st['falcon'] = True
        self.set_values(dict(DEFAULTS, **{k: st[k] for k in DEFAULTS if k in st and (k != 'test' or st.get('test_sheet'))}))
        for w in (self.cb_scale, self.cb_joints, self.cb_detail, self.cb_numbers, self.cb_dooras, self.cb_winas, self.cb_dmat, self.cb_cmat, self.cb_machine):
            w.currentIndexChanged.connect(self.changed)
        self.cb_machine.currentIndexChanged.connect(lambda *_: self._machine_enable())
        self.cb_joints.currentIndexChanged.connect(self._stones_enable)
        self._stones_enable()
        for w_ in (self.sp_rows, self.sp_thick, self.sp_kerf):
            w_.valueChanged.connect(self._bond_note)
        self.sp_rows.valueChanged.connect(self.changed)
        self.cb_scale.currentIndexChanged.connect(self._bond_note)
        self.sp_bit.valueChanged.connect(self.changed)
        self.ck_dogbone.toggled.connect(self.changed)
        self.cb_mat.currentIndexChanged.connect(self.changed)
        self.ck_same.toggled.connect(self._mat_rows)
        for w_ in (self.cb_dooras, self.cb_winas):
            w_.currentIndexChanged.connect(self._mat_rows)
        self.ck_same.toggled.connect(self.changed)
        self.ck_glazing.toggled.connect(self._mat_rows)
        self._mat_rows()
        self.cb_bed.currentIndexChanged.connect(self.bed_changed)
        for w in (self.sp_thick, self.sp_dthick, self.sp_cthick, self.sp_finger, self.sp_kerf, self.sp_slot, self.sp_tidy,
                  self.sp_minline, self.sp_overlap, self.sp_slack, self.sp_edge, self.sp_burn, self.sp_spow, self.sp_sspd,
                  self.sp_cpow, self.sp_cspd, self.sp_pass, self.sp_w, self.sp_h, self.sp_margin, self.sp_gap):
            w.valueChanged.connect(self.changed)
        for w in (self.ck_quoins, self.ck_base, self.ck_stacks, self.ck_mortar, self.ck_frames, self.ck_doors,
                  self.ck_glazing, self.ck_test,
                  self.ck_svg, self.ck_dxf, self.ck_falcon, self.ck_guide):
            w.toggled.connect(self.changed)
        self.ed_name.textChanged.connect(self.changed)
        self.cb_depth.currentIndexChanged.connect(self.depth_changed)
        self.cb_noframe.toggled.connect(self.reread_option)
        self.cb_covers.toggled.connect(self.reread_option)
        self.cb_gables.toggled.connect(self.reread_option)
        self._mirror(self.cb_scale, self.cb_scale2)
        self._mirror(self.cb_bed, self.cb_bed2)
        self._mirror(self.cb_mat, self.cb_mat2)
        self.sp_thick2.setValue(self.sp_thick.value())
        self.sp_thick.valueChanged.connect(self.sp_thick2.setValue)
        self.sp_thick2.valueChanged.connect(self.sp_thick.setValue)
        self.sp_thick.valueChanged.connect(self.wood_check)
        self.cb_mat.currentIndexChanged.connect(self.wood_check)
        self.fill_mine(st.get('my_material'))
        self._mirror(self.cb_mine, self.cb_mine2)
        self.cb_mine.currentIndexChanged.connect(self.use_mine)
        self.cb_mine.activated.connect(self.use_mine)       # the same one picked again
        self.cb_mine2.activated.connect(self.use_mine)
        if st.get('my_material') in BUILTIN_MATERIALS and st.get('mat_from') != '2.6':
            self.use_mine()                                 # set up by an older version: bring it up to date
        save_settings(mat_from='2.6', test_sheet=True)
        self.cb_preset.currentIndexChanged.connect(self.apply_preset)
        self.refresh_presets(select=st.get('last_preset'))
        if self.cb_lasttab.isChecked():
            try:
                self.tabs.setCurrentIndex(int(st.get('tab', 0)))
            except Exception:
                pass
        self.tabs.currentChanged.connect(lambda i: save_settings(tab=int(i)))
        self.cb_lasttab.toggled.connect(lambda on: save_settings(remember_tab=bool(on)))
        self.tabs.setStyleSheet("QTabBar::tab { padding: 5px 7px; }")
        self.tabs.setUsesScrollButtons(True)
        self.tabs.setMinimumWidth(min(720, self.tabs.tabBar().sizeHint().width() + 6))      # every page's tab in sight
        self.resize(1240, 720)
        self.wood_check()

    # ---- small helpers
    def _spin(self, lo, hi, dec, suffix):
        s = QDoubleSpinBox()
        s.setRange(lo, hi)
        s.setDecimals(dec)
        s.setSuffix(suffix)
        return s

    def _mirror(self, a, b):
        def ab(i):
            b.blockSignals(True)
            b.setCurrentIndex(i)
            b.blockSignals(False)

        def ba(i):
            a.setCurrentIndex(i)
        a.currentIndexChanged.connect(ab)
        b.currentIndexChanged.connect(ba)
        ab(a.currentIndex())

    @staticmethod
    def _set_combo(cb, value):
        for i in range(cb.count()):
            d = cb.itemData(i)
            if d == value or (isinstance(d, float) and isinstance(value, (int, float)) and abs(d - value) < 1e-6):
                cb.setCurrentIndex(i)
                return

    def scene(self):
        return getattr(self.viewport, 'scene', None)

    def materials(self):
        return getattr(self.scene(), 'materials', None)

    def values(self):
        return dict(machine=self.cb_machine.currentData(), bit=self.sp_bit.value(),
                    dogbone=self.ck_dogbone.isChecked(),
                    scale=float(self.cb_scale.currentData()), bed=self.cb_bed.currentData(),
                    sheet_w=self.sp_w.value(), sheet_h=self.sp_h.value(), margin=self.sp_margin.value(),
                    gap=self.sp_gap.value(), main_mat=self.cb_mat.currentData(), thick=self.sp_thick.value(),
                    detail_same=self.ck_same.isChecked(),
                    detail_mat=(self.cb_mat if self.ck_same.isChecked() else self.cb_dmat).currentData(),
                    detail_thick=(self.sp_thick if self.ck_same.isChecked() else self.sp_dthick).value(),
                    clear_mat=self.cb_cmat.currentData(), clear_thick=self.sp_cthick.value(),
                    joints=self.cb_joints.currentData(), finger=self.sp_finger.value(), kerf=self.sp_kerf.value(), slot=self.sp_slot.value(),
                    slack=self.sp_slack.value(), mortar=self.ck_mortar.isChecked(), burn=self.sp_burn.value(),
                    base=self.ck_base.isChecked(), base_edge=self.sp_edge.value(), quoins=self.ck_quoins.isChecked(), brick_rows=int(self.sp_rows.value()),
                    stacks=self.ck_stacks.isChecked(), score_power=self.sp_spow.value(),
                    score_speed=self.sp_sspd.value(), cut_power=self.sp_cpow.value(), cut_speed=self.sp_cspd.value(),
                    passes=int(self.sp_pass.value()),
                    tidy=self.sp_tidy.value(), detail=self.cb_detail.currentData(), min_line=self.sp_minline.value(),
                    frames=self.ck_frames.isChecked(), doors=self.ck_doors.isChecked(), door_as=self.cb_dooras.currentData(), window_as=self.cb_winas.currentData(),
                    glazing=self.ck_glazing.isChecked(), overlap_mm=self.sp_overlap.value(),
                    numbers=self.cb_numbers.currentData() == 'face', number_at=self.cb_numbers.currentData(), test=self.ck_test.isChecked(),
                    svg=self.ck_svg.isChecked(), dxf=self.ck_dxf.isChecked(), falcon=self.ck_falcon.isChecked(), guide=self.ck_guide.isChecked(),
                    depth=int(self.cb_depth.currentData() or 0), kit_name=self.ed_name.text().strip())

    def set_values(self, d):
        d = new_names(dict(d))
        self._busy = True
        try:
            self._set_combo(self.cb_machine, d.get('machine', 'laser'))
            self.sp_bit.setValue(float(d.get('bit', 3.175)))
            self.ck_dogbone.setChecked(bool(d.get('dogbone', True)))
            self.set_scale(float(d.get('scale', 80.0)))
            self._set_combo(self.cb_bed, d.get('bed', LASER_BEDS[0][0]))
            self._set_combo(self.cb_mat, d.get('main_mat', "MDF"))
            self._set_combo(self.cb_dmat, d.get('detail_mat', "Greyboard"))
            self._set_combo(self.cb_cmat, d.get('clear_mat', "Clear plastic (PET)"))
            self._set_combo(self.cb_joints, d.get('joints', 'finger'))
            self._set_combo(self.cb_detail, d.get('detail', 'score'))
            self._set_combo(self.cb_depth, int(d.get('depth', 0)))
            self.sp_w.setValue(float(d.get('sheet_w', 400.0)))
            self.sp_h.setValue(float(d.get('sheet_h', 400.0)))
            self.sp_margin.setValue(float(d.get('margin', 5.0)))
            self.sp_gap.setValue(float(d.get('gap', 3.0)))
            self.sp_thick.setValue(float(d.get('thick', 3.0)))
            self.sp_dthick.setValue(float(d.get('detail_thick', 1.0)))
            self.sp_cthick.setValue(float(d.get('clear_thick', 0.5)))
            self.sp_finger.setValue(float(d.get('finger', 6.0)))
            self.sp_rows.setValue(float(d.get('brick_rows', 1)))
            self.sp_kerf.setValue(float(d.get('kerf', 0.1)))
            self.sp_square.setValue(20.0 - float(d.get('kerf', 0.1)))    # what the test square would measure
            self.sp_slot.setValue(float(d.get('slot', 0.0)))
            self.sp_tidy.setValue(float(d.get('tidy', 0.6)))
            for w_, k_ in ((self.sp_slack, 'slack'), (self.sp_burn, 'burn'), (self.sp_edge, 'base_edge'),
                           (self.sp_spow, 'score_power'), (self.sp_sspd, 'score_speed'), (self.sp_cpow, 'cut_power'),
                           (self.sp_cspd, 'cut_speed'), (self.sp_pass, 'passes')):
                w_.setValue(float(d.get(k_, DEFAULTS[k_])))
            for w_, k_ in ((self.ck_mortar, 'mortar'), (self.ck_base, 'base'), (self.ck_quoins, 'quoins'),
                           (self.ck_stacks, 'stacks')):
                w_.setChecked(bool(d.get(k_, DEFAULTS[k_])))
            self.sp_minline.setValue(float(d.get('min_line', 0.3)))
            self.sp_overlap.setValue(float(d.get('overlap_mm', 1.0)))
            self._set_combo(self.cb_dooras, d.get('door_as', 'cut'))
            self._set_combo(self.cb_winas, d.get('window_as', 'cut'))
            self.ck_frames.setChecked(bool(d.get('frames', True)))
            self.ck_doors.setChecked(bool(d.get('doors', True)))
            self.ck_glazing.setChecked(bool(d.get('glazing', True)))
            self.ck_same.setChecked(bool(d.get('detail_same', False)))
            self._mat_rows()
            self._set_combo(self.cb_numbers, d.get('number_at', 'tabs'))
            self.ck_test.setChecked(bool(d.get('test', False)))
            self.ck_svg.setChecked(bool(d.get('svg', True)))
            self.ck_dxf.setChecked(bool(d.get('dxf', True)))
            self.ck_falcon.setChecked(bool(d.get('falcon', False)))
            self.ck_guide.setChecked(bool(d.get('guide', True)))
            if 'kit_name' in d:
                self.ed_name.setText(d.get('kit_name') or "")
            self._bed_enable()
            self._machine_enable()
        finally:
            self._busy = False
        self.changed()
        self.wood_check()

    def set_scale(self, sc):
        """The scale, added to the list if it isn't one of the usual ones."""
        for i in range(self.cb_scale.count()):
            if abs(float(self.cb_scale.itemData(i)) - sc) < 0.01:
                self.cb_scale.setCurrentIndex(i)
                self.cb_scale2.setCurrentIndex(i)
                return
        for cb in (self.cb_scale2, self.cb_scale):
            cb.addItem("1:%s" % ("%.2f" % sc).rstrip("0").rstrip("."), float(sc))
        self.cb_scale.setCurrentIndex(self.cb_scale.count() - 1)
        self.cb_scale2.setCurrentIndex(self.cb_scale.count() - 1)

    # ---- my materials
    def fill_mine(self, select=None):
        for cb in (self.cb_mine, self.cb_mine2):
            cb.blockSignals(True)
            cb.clear()
            cb.addItem("(none - fill in below)", None)
            for nm in my_materials():
                cb.addItem(nm, nm)
                if nm == select:
                    cb.setCurrentIndex(cb.count() - 1)
            cb.blockSignals(False)

    def use_mine(self, *_):
        nm = self.cb_mine.currentData()
        save_settings(my_material=nm)
        d = my_materials().get(nm)
        if not d:
            self.wood_note(None)
            return
        v = self.values()
        v.update((k, x) for k, x in d.items() if k in MAT_KEYS)
        v['main_mat'] = d.get('main_mat', "My own")
        self.set_values(v)
        self.wood_note(nm)
        pt = power_text(v)
        self.report("Using %s.%s" % (nm, (" Set your laser to: %s." % pt) if pt else ""))

    def wood_check(self, *_):
        """4.17: a saved wood is only that wood at that thickness. Type another and it lets go, and says about the power."""
        if self._busy or not hasattr(self, 'lbl_wood'):
            return
        nm = self.cb_mine.currentData()
        d = my_materials().get(nm) if nm else None
        if d and (abs(float(d.get('thick', 0.0)) - self.sp_thick.value()) > 0.05 or
                  d.get('main_mat', "My own") not in ("My own", self.cb_mat.currentData())):
            for cb in (self.cb_mine, self.cb_mine2):
                cb.blockSignals(True)
                cb.setCurrentIndex(0)
                cb.blockSignals(False)
            save_settings(my_material=None)
            nm = None
        self.wood_note(nm)

    def wood_note(self, nm):
        if nm or not (self.sp_cpow.value() and self.sp_cspd.value()):
            self.lbl_wood.setText("")
            return
        self.lbl_wood.setText("<span style='color:#b00020'>This isn't a wood you've saved. The power and speed on page 7 (cut %.0f%% at %.0f) were for another "
                              "one, so test it on scrap and change them. Then click Save it.</span>" % (self.sp_cpow.value(), self.sp_cspd.value()))

    def save_mine(self):
        v = self.values()
        was = self.cb_mine.currentData()
        nm, ok = QInputDialog.getText(self, "Save this material", "Its name (the thickness, burn width, slot, laser "
                                      "power and speed and the sheet size are saved with it):",
                                      QLineEdit.EchoMode.Normal, was or "%.1f mm ply" % v['thick'])
        nm = (nm or "").strip()
        if not ok or not nm:
            return
        st = load_settings()
        d = st.get('my_materials')
        d = dict(d) if isinstance(d, dict) else {}
        d[nm] = dict((k, v[k]) for k in MAT_KEYS + ('main_mat',))
        save_settings(my_materials=d, my_material=nm)
        self.fill_mine(nm)
        self.wood_note(nm)
        self.report("Saved '%s'. It's in 3D Scale Studio's list too." % nm)

    def delete_mine(self):
        nm = self.cb_mine.currentData()
        d = load_settings().get('my_materials')
        if not nm or not isinstance(d, dict) or nm not in d:
            self.report("Pick one of your own materials first (the built-in one stays)." , bad=True)
            return
        if QMessageBox.question(self, PLUGIN_NAME, "Remove '%s' from your saved woods?" % nm) != QMessageBox.StandardButton.Yes:
            return
        d = dict(d)
        d.pop(nm)
        save_settings(my_materials=d, my_material=None)
        self.fill_mine()

    def _jig_page(self):
        """3.1: the sanding jig's own page: your sander's sizes, what it takes, and save."""
        pg = QWidget()
        lay = QVBoxLayout(pg)
        l_ = QLabel("<b>A 45 degree jig for your disc sander</b><br>For walls with mitred corners, so the bricks meet at the "
                    "corner and no joint shows. Measure your sander and type its sizes in: the jig is cut to suit it, "
                    "from the wood you've picked.")
        l_.setWordWrap(True)
        lay.addWidget(l_)
        fo = QFormLayout()
        lay.addLayout(fo)
        j = dict(JIG_DEFAULTS, **{k: float(x) for k, x in (load_settings().get('jig') or {}).items() if k in JIG_DEFAULTS})
        self.cb_jig = ListCombo()
        self.cb_jig.addItem("Tilts down to 45 degrees", 1.0)
        self.cb_jig.addItem("Stays flat (makes a ramp to stand on it)", 0.0)
        self.cb_jig.setCurrentIndex(0 if j['tilt'] else 1)
        fo.addRow("Your sander's table", self.cb_jig)
        self.jig_tip = QLabel("Tilt the table to 45 first and take these with it tilted, measuring along the table.")
        self.jig_tip.setWordWrap(True)
        fo.addRow(self.jig_tip)
        self.jig_sp = {}
        for k, lab, lo, hi in (("depth", "Table depth (abrasive to its front edge)", 30, 600),
                               ("width", "Table width", 60, 1000), ("disc", "Disc width", 60, 600),
                               ("top", "Disc top (above the table)", 20, 400),
                               ("slot_at", "To slot (abrasive to its near side)", 5, 300),
                               ("slot_w", "Slot width", 3, 60), ("slot_d", "Slot depth", 1, 40),
                               ("high", "Jig bed width (between the fences)", 20, 600)):
            if k == "slot_at":
                self.jig_has = QCheckBox("The table has a slot along it (for a mitre guide)")
                self.jig_has.setChecked(bool(j['slot']))
                fo.addRow(self.jig_has)
            self.jig_sp[k] = self._spin(lo, hi, 1, " mm")
            self.jig_sp[k].setValue(j[k])
            if k == 'high':
                self.jig_own = j['sw'] >= 60.0 and j['sh'] >= 60.0  # its own sheet; until it's typed, the building's
                rs_ = QHBoxLayout()
                self.jig_sheet_sp = [self._spin(60, 2000, 1, " mm"), self._spin(60, 2000, 1, " mm")]
                for w_, x_ in zip(self.jig_sheet_sp, (j['sw'], j['sh']) if self.jig_own else (self.sp_w.value(), self.sp_h.value())):
                    w_.setValue(x_)
                    w_.setToolTip("The piece of wood you'll cut the jig from. It doesn't change your building's sheets.")
                    w_.valueChanged.connect(self.jig_sheet_typed)
                    if rs_.count():
                        rs_.addWidget(QLabel("x"))
                    rs_.addWidget(w_, 1)
                fo.addRow("Sheet to cut the jig from", rs_)
                self.jig_sp[k].setToolTip("The room between the two fences. A wall lies on its side here, so it has to be as wide as "
                                          "your tallest wall, up to the top of its gable.")
                self.b_widest = QPushButton("Widest my sheet allows")
                self.b_widest.setToolTip("The bed can't be wider than the wood it's cut from. (It stops at 200 mm: that's plenty for a "
                                         "disc sander, and a 3D printed pusher still fits most printers. Type more if you need it.)")
                self.b_widest.clicked.connect(lambda *_: self.jig_sp['high'].setValue(
                    max(20.0, min(200.0, math.floor(self.jig_wood()[3] - 2 * JIG_FENCE - 1.0)))))
                rw_ = QHBoxLayout()
                rw_.addWidget(self.jig_sp[k], 1)
                rw_.addWidget(self.b_widest, 1)
                fo.addRow(lab, rw_)
                continue
            fo.addRow(lab, self.jig_sp[k])
        self.cb_stop = ListCombo()
        for lab_, k_ in (("Cut from the wood", 1.0), ("3D printed, with a 4 mm bolt", 2.0), ("None", 0.0)):
            self.cb_stop.addItem(lab_, k_)
            if k_ == j['stop']:
                self.cb_stop.setCurrentIndex(self.cb_stop.count() - 1)
        self.cb_stop.setToolTip("Butt the wall up to the disc, take the pin (or the set piece) out, and it can only go forward by the thickness of "
                                "the wood - just enough for a 45 degree corner. 3D printed: the firmer of the two. You get three STL files to print "
                                "and a scrap of your wood sets it, so the one print does every thickness.")
        fo.addRow("Depth stop", self.cb_stop)
        self.cb_stop.currentIndexChanged.connect(self.jig_look)
        self.jig_say = QLabel("")
        self.jig_say.setWordWrap(True)
        lay.addWidget(self.jig_say)
        self.b_jig_save = QPushButton("Save the whole jig...")
        self.b_jig_save.setStyleSheet("font-weight: bold; padding: 6px;")
        self.b_jig_save.clicked.connect(self.make_jig)
        lay.addWidget(self.b_jig_save)
        self.jig_get = QLabel("")
        self.jig_get.setWordWrap(True)
        lay.addWidget(self.jig_get)
        lay.addSpacing(10)
        lay.addWidget(QLabel("<b>Extras</b> - only if you want them, they're not needed for the jig:"))
        self.b_jig_model = QPushButton("Look at the jig in IngeTrazo in 3D")
        self.b_jig_model.setToolTip("Puts the jig in your model, together on your sander, every part its own group with its number - to "
                                    "turn round and see how it fits. Change a size here and click again and it's swapped for the new one. "
                                    "It's the jig's real size, so it's small beside a full size building. Ctrl+Z takes it away.")
        self.b_jig_model.clicked.connect(self.jig_to_model)
        lay.addWidget(self.b_jig_model)
        self.b_gauge = QPushButton("Save the angle gauge on its own...")
        self.b_gauge.setToolTip("A small piece with exact 45, 90 and 135 degree corners, to set your sander's table before "
                                "you measure it. (It comes with the jig as well.)")
        self.b_gauge.clicked.connect(self.save_gauge)
        lay.addWidget(self.b_gauge)
        l_ = QLabel("Once you've made the jig, set <b>Corners</b> to <b>Mitred</b> on page 3 and make your building's files.")
        l_.setWordWrap(True)
        l_.setStyleSheet("color: gray;")
        lay.addWidget(l_)
        lay.addStretch(1)
        for w_ in self.jig_sp.values():
            w_.valueChanged.connect(self.jig_look)
        self.jig_has.toggled.connect(self.jig_look)
        self.cb_jig.currentIndexChanged.connect(self.jig_look)
        self.tabs.currentChanged.connect(self.jig_look)
        self.tabs.currentChanged.connect(self.jig_side)
        for w_ in self.jig_sp.values():
            w_.installEventFilter(self)
        return pg

    # ---- 4.11: the roof jig
    def _roof_page(self):
        pg = QWidget()
        lay = QVBoxLayout(pg)
        l_ = QLabel("<b>A jig to sand any angle</b><br>Roofs are hardly ever 45 degrees. Say which edge you're sanding and how steep the roof is, and "
                    "this works out the angle. If your sander's table won't tilt that far, it makes a wedge to go on it.")
        l_.setWordWrap(True)
        lay.addWidget(l_)
        st = load_settings().get('roof_jig')
        st = st if isinstance(st, dict) else {}
        num = lambda k, d_: float(st[k]) if isinstance(st.get(k), (int, float)) else d_
        fo = self.roof_form = QFormLayout()
        lay.addLayout(fo)
        self.cb_redge = ListCombo()
        for q in ROOF_EDGES:
            self.cb_redge.addItem(q[0], q[1])
        self._set_combo(self.cb_redge, st.get('key', 'ridge'))
        fo.addRow("Which edge?", self.cb_redge)
        self.cb_rfrom = ListCombo()
        self.cb_rfrom.addItem("I know it - I'll type it", 'type')
        self.cb_rfrom.addItem("I don't - work it out from two sizes", 'sizes')
        self._set_combo(self.cb_rfrom, st.get('from', 'type'))
        fo.addRow("The roof's pitch", self.cb_rfrom)
        self.sp_pitch = self._spin(5.0, 85.0, 1, "\u00b0")
        self.sp_pitch.setValue(num('pitch', 40.0))
        fo.addRow("Pitch (0 is flat, 90 upright)", self.sp_pitch)
        self.sp_rise = self._spin(1.0, 20000.0, 1, " mm")
        self.sp_rise.setValue(num('rise', 50.0))
        self.sp_rise.setToolTip("Straight up, from the bottom of the slope to the ridge.")
        fo.addRow("How high is the slope?", self.sp_rise)
        self.sp_run = self._spin(1.0, 20000.0, 1, " mm")
        self.sp_run.setValue(num('run', 50.0))
        self.sp_run.setToolTip("Measured level, from the bottom of the slope to under the ridge. For an ordinary roof that's half the building's width.")
        fo.addRow("How far across is it? (half the roof)", self.sp_run)
        self.sp_bay = self._spin(30.0, 170.0, 1, "\u00b0")
        self.sp_bay.setValue(num('bay', 135.0))
        fo.addRow("Angle between the two walls", self.sp_bay)
        self.sp_rtilt = self._spin(5.0, 60.0, 0, "\u00b0")
        self.sp_rtilt.setValue(num('tilts', 45.0))
        fo.addRow("My sander's table tilts down to", self.sp_rtilt)
        self.lbl_rflat = QLabel("Your table stays flat (set on page 8), so this makes a ramp.")
        self.lbl_rflat.setWordWrap(True)
        fo.addRow(self.lbl_rflat)
        self.roof_say = QLabel("")
        self.roof_say.setWordWrap(True)
        lay.addWidget(self.roof_say)
        self.b_roof = QPushButton("Save the roof jig...")
        self.b_roof.setStyleSheet("font-weight: bold; padding: 6px;")
        self.b_roof.clicked.connect(self.make_roof)
        lay.addWidget(self.b_roof)
        l_ = QLabel("It uses your sander's sizes and the sheet of wood from <b>8 Corner jig</b>, so check those are right first.")
        l_.setWordWrap(True)
        l_.setStyleSheet("color: gray;")
        lay.addWidget(l_)
        lay.addStretch(1)
        for w_ in (self.cb_redge, self.cb_rfrom):
            w_.currentIndexChanged.connect(self.roof_look)
        for w_ in (self.sp_pitch, self.sp_rise, self.sp_run, self.sp_bay, self.sp_rtilt):
            w_.valueChanged.connect(self.roof_look)
        return pg

    def roof_fill(self):
        """The slopes in the building that's been read, to pick from."""
        got = model_pitches(self.pieces)
        if got == getattr(self, 'roof_got', []):
            return
        first = not getattr(self, 'roof_got', [])
        self.roof_got = got
        was = self.cb_rfrom.currentData()
        cb = self.cb_rfrom
        cb.blockSignals(True)
        while cb.count() > 2:
            cb.removeItem(2)
        for a, n, nm in got[:8]:
            cb.addItem("%s\u00b0 - from my building (%s)" % (degs(a), "%d pieces" % n if n > 1 else nm), round(a, 2))
        if got and (first or isinstance(was, float)):
            cb.setCurrentIndex(2)
        elif was in ('type', 'sizes'):
            self._set_combo(cb, was)
        cb.blockSignals(False)

    def roof_values(self):
        """(which edge, the pitch or the corner, the angle to sand)."""
        key, how = self.cb_redge.currentData(), self.cb_rfrom.currentData()
        if key == 'bay':
            v = self.sp_bay.value()
        elif how == 'type':
            v = self.sp_pitch.value()
        elif how == 'sizes':
            v = math.degrees(math.atan2(self.sp_rise.value(), self.sp_run.value()))
        else:
            v = float(how)
        return key, v, roof_edge(key)[2](v)

    def roof_z(self):
        j = self.jig_values()
        key, v, a = self.roof_values()
        t, _ws, _k, most = self.jig_wood()
        return j, roof_sizes(j, a, self.sp_rtilt.value() if j['tilt'] else 0.0, t, most, key, v)

    def roof_look(self, *_):
        if not hasattr(self, 'roof_say') or self.tabs.currentWidget() is not self.roof_pg:
            return
        self.roof_fill()
        j, z = self.roof_z()
        key, how = z['key'], self.cb_rfrom.currentData()
        fo = self.roof_form
        fo.setRowVisible(self.cb_rfrom, key != 'bay')
        fo.setRowVisible(self.sp_pitch, key != 'bay' and how == 'type')
        for w_ in (self.sp_rise, self.sp_run):
            fo.setRowVisible(w_, key != 'bay' and how == 'sizes')
        fo.setRowVisible(self.sp_bay, key == 'bay')
        fo.setRowVisible(self.sp_rtilt, not z['flat'])
        fo.setRowVisible(self.lbl_rflat, z['flat'])
        self.roof_view.show_jig(j, z)
        self.b_roof.setEnabled(not z.get('why'))
        m = "" if key == 'bay' or how == 'type' else "The pitch is <b>%s\u00b0</b>. " % degs(z['slope'])
        if z.get('why'):
            self.roof_say.setText(m + "<span style='color:#b00020'>%s</span>" % z['why'])
            return
        m += "Sand it to <b>%s\u00b0</b>. " % degs(z['a'])
        if z['flat']:
            m += "You get a ramp to stand on your table."
        elif z['wedge']:
            m += "Your table stops at %s\u00b0, so you get a <b>wedge</b> that goes on it and makes up the rest." % degs(z['tilts'])
        else:
            m += "Your table tilts that far on its own, so you get a <b>gauge</b> to set it with. No wedge needed."
        m += " There's a rail to slide the piece along%s." % (" and two cradles to hold the roof while the glue dries" if key == 'ridge' else "")
        if z['takes']:
            m += "<br>It takes a piece up to %.0f mm from that edge to the opposite one, any length." % z['takes']
        self.roof_say.setText(m)

    def make_roof(self):
        """The roof jig's files, in a folder of their own."""
        v = self.jig_opts()
        t, ws, kerf, _most = self.jig_wood()
        j, z = self.roof_z()
        how = self.cb_rfrom.currentData()
        save_settings(jig=j, roof_jig=dict(key=z['key'], pitch=self.sp_pitch.value(), rise=self.sp_rise.value(), run=self.sp_run.value(),
                                           bay=self.sp_bay.value(), tilts=self.sp_rtilt.value(), **({'from': how} if isinstance(how, str) else {})))
        start = load_settings().get('last_dir') or KIT_DIR
        try:
            os.makedirs(start, exist_ok=True)
        except Exception:
            pass
        name = "Roof jig - %s, %s degrees" % ({'ridge': "ridge", 'lean': "against a wall", 'eaves': "bottom edge upright", 'level': "bottom edge level",
                                             'top': "wall top", 'bay': "bay corner"}[z['key']], degs(z['a']))
        base = QFileDialog.getExistingDirectory(self, "Where shall the jig go? It makes its own folder there: " + name, start)
        if not base:
            return
        fold = os.path.join(base, name)
        try:
            sheets, big = layout_sheets(roof_parts(z, t, ws, kerf), v)
            if big:
                raise IOError("The sheet is too small for: %s. Set a bigger sheet on page 8." % ", ".join("%s %s" % (q['no'], q['name'].lower()) for q in big))
            os.makedirs(fold, exist_ok=True)
            import re
            for old in os.listdir(fold):
                if re.match(r"Roof jig - sheet \d+ of \d+\.(svg|dxf|fds)$", old):
                    os.remove(os.path.join(fold, old))
            sh = sheets['main']
            for k, q in enumerate(sh):
                nm = os.path.join(fold, "Roof jig - sheet %d of %d" % (k + 1, len(sh)))
                write_svg(nm + ".svg", v['sheet_w'], v['sheet_h'], q, v)
                if v.get('falcon') and not falcon_ready(v):
                    write_falcon(nm + ".fds", v['sheet_w'], v['sheet_h'], q, v)
                if v.get('dxf'):
                    write_dxf(nm + ".dxf", v['sheet_w'], v['sheet_h'], q, v)
            write_roof_guide(os.path.join(fold, "Roof jig - how to use it.pdf"), j, z)
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not save the jig:\n%s" % e)
            return
        save_settings(last_dir=base, last_folder=fold)
        self.report("Saved the roof jig (%d sheet%s for the laser and how to use it) in %s" % (len(sh), "" if len(sh) == 1 else "s", fold))


    def jig_side(self, k):
        """The jig's picture on the left while its page is open, the sheets again after."""
        if self.tabs.widget(k) is self.jig_pg:
            self.left.setCurrentWidget(self.jig_box)
        elif self.tabs.widget(k) is self.roof_pg:
            self.left.setCurrentWidget(self.roof_view)
            self.roof_look()
        elif self.left.currentWidget() in (self.jig_box, self.roof_view):
            self.left.setCurrentIndex(0)

    def eventFilter(self, ob, ev):
        if ev.type() in (ev.Type.FocusIn, ev.Type.FocusOut) and ob in getattr(self, 'jig_sp', {}).values():
            QTimer.singleShot(0, self.jig_view.update)      # the size being typed is picked out
        return super().eventFilter(ob, ev)

    def jig_show(self, cut):
        """The jig's picture on the sander, or its sheets."""
        self.b_jig_on.setChecked(cut == 0)
        self.b_jig_cut.setChecked(cut == 1)
        self.b_jig_3d.setChecked(cut == 2)
        self.jig_view.setVisible(cut == 0)
        self.jig_print.setVisible(cut == 2)
        if cut == 2:
            self.jig_prints()
        cut = cut == 1
        for w_ in (self.jig_sheet, self.jig_key, self.b_jig_prev, self.b_jig_next, self.lbl_jig):
            w_.setVisible(cut)
        if cut:
            self.jig_layout()

    def jig_prints(self, *_):
        """4.1: the depth stop's printed parts, as they'll be saved."""
        if not self.b_jig_3d.isChecked():
            return
        t, _ws, _k, most = self.jig_wood()
        z = jig_sizes(self.jig_values(), t, most)
        if z.get('why') or z.get('stop') != 2:
            self.jig_print.set_parts([], z.get('why') or (
                "Nothing to 3D print. Set Depth stop to '3D printed, with a 4 mm bolt' to see its parts here."
                if self.cb_stop.currentData() != 2.0 or not self.cb_stop.isEnabled() else "The depth stop won't fit this sander or sheet."))
            return
        cols = {"pusher": (150, 192, 230), "block": (96, 142, 190)}
        out = [(nm.replace("Depth stop - ", "").capitalize(), la, next((c for k, c in cols.items() if nm.endswith(k)), (245, 160, 70)))
               for nm, la in stop_prints(z, t).items()]
        self.jig_print.set_parts(out)

    def jig_lay(self):
        """(the jig's sizes, its sheets as they'll be cut)."""
        v = self.jig_opts()
        t, ws, kerf, most = self.jig_wood()
        z, parts = jig_parts(self.jig_values(), t, ws, kerf, most)
        if not parts:
            return z, []
        sheets, big = layout_sheets(parts, v)
        if big:
            raise IOError("the sheet is too small for the jig")
        return z, sheets['main']

    def jig_layout(self):
        if not self.b_jig_cut.isChecked():
            return
        try:
            z, self.jig_sheets = self.jig_lay()
            why = z.get('why') or ""
        except Exception as e:
            self.jig_sheets, why = [], str(e)
        self.jig_at = min(self.jig_at, max(0, len(self.jig_sheets) - 1))
        self.jig_turn(0)
        if why:
            self.jig_key.setText("<span style='color:#b00020'>%s</span>" % why)

    def jig_turn(self, d):
        """Another of the jig's sheets."""
        n = len(self.jig_sheets)
        self.jig_at = max(0, min(n - 1, self.jig_at + d)) if n else 0
        self.lbl_jig.setText("Sheet %d of %d" % (self.jig_at + 1, n) if n else "No sheets")
        self.b_jig_prev.setEnabled(self.jig_at > 0)
        self.b_jig_next.setEnabled(self.jig_at < n - 1)
        v = self.jig_opts()
        sh = self.jig_sheets[self.jig_at] if n else None
        self.jig_sheet.set_sheet(v['sheet_w'], v['sheet_h'], sh, (0.86, 0.75, 0.56), 'score')
        names = []
        for q in (sh['parts'] if sh else []):
            names.append((str(q[0]['no']), q[0]['name']))
        names.sort(key=lambda q: int(q[0][1:]))
        self.jig_key.setText(",  ".join("<b>%s</b> %s" % q for q in names))

    def jig_values(self):
        q = {k: w_.value() for k, w_ in self.jig_sp.items()}
        q['slot'] = 1.0 if self.jig_has.isChecked() else 0.0
        q['tilt'] = float(self.cb_jig.currentData())
        q['longest'] = getattr(self, 'jig_long', 0.0)
        q['stop'] = float(self.cb_stop.currentData())
        q['sw'], q['sh'] = [w_.value() if self.jig_own else 0.0 for w_ in self.jig_sheet_sp]
        return q

    def jig_sheet_typed(self, *_):
        self.jig_own = True
        self.jig_look()

    def jig_opts(self):
        """4.5: the settings, with the jig's own sheet of wood in place of the building's."""
        v = self.values()
        if self.jig_own:
            v = dict(v, sheet_w=self.jig_sheet_sp[0].value(), sheet_h=self.jig_sheet_sp[1].value())
        else:
            for w_, x_ in zip(self.jig_sheet_sp, (v['sheet_w'], v['sheet_h'])):
                w_.blockSignals(True)
                w_.setValue(x_)
                w_.blockSignals(False)
        return v

    def jig_wood(self):
        """(the wood's thickness, the slot that grips it, the burn width, the longest piece that fits)."""
        v = self.jig_opts()
        kerf = 0.0 if v['machine'] == 'cnc' else v['kerf']
        ws = v['thick'] if v['machine'] == 'cnc' else slot_thickness(v['thick'], v['slot'], kerf)
        return v['thick'], ws, kerf, min(v['sheet_w'], v['sheet_h']) - 2 * v['margin'] - kerf

    def jig_look(self, *_):
        """What the jig will take, as the sizes are typed."""
        if not hasattr(self, 'sp_h') and not hasattr(self, 'parts'):
            return
        try:
            t, _ws, _k, most = self.jig_wood()
        except AttributeError:
            return                                          # the window's still being made
        for k in ("slot_at", "slot_w", "slot_d"):
            self.jig_sp[k].setEnabled(self.jig_has.isChecked())
        self.cb_stop.setEnabled(bool(self.cb_jig.currentData()))
        self.jig_sp['high'].setEnabled(self.cb_stop.isEnabled() and (self.jig_has.isChecked() or bool(self.cb_stop.currentData())))
        self.b_widest.setEnabled(self.jig_sp['high'].isEnabled())
        self.jig_tip.setVisible(bool(self.cb_jig.currentData()))
        # 4.0: room for the building's own walls, gables and all
        ww = [(max(q[1] for q in p['cut'][0]) - min(q[1] for q in p['cut'][0]), max(q[0] for q in p['cut'][0]) - min(q[0] for q in p['cut'][0]))
              for p in (getattr(self, 'parts', None) or []) if p.get('mitre')]
        wide_, sp_ = max([q[0] for q in ww] or [0.0]), self.jig_sp['high']
        self.jig_long = max([q[1] for q in ww] or [0.0])
        if wide_ and sp_.value() < wide_ <= sp_.maximum() - 1.0:
            sp_.blockSignals(True)
            sp_.setValue(math.ceil(wide_ + 0.5))
            sp_.blockSignals(False)
        z = jig_sizes(self.jig_values(), t, most)
        tall = max([q for p in (getattr(self, 'parts', None) or []) for q in p.get('mitre', [])] or [0.0])
        self.jig_view.show_jig(self.jig_values(), z, t, tall, self.jig_sp, wide_)
        if self.b_jig_cut.isChecked():
            self.jig_timer.start(350)
        self.jig_prints()
        self.b_jig_save.setEnabled(not z.get('why'))
        self.b_jig_model.setEnabled(not z.get('why'))
        if z.get('why'):
            self.jig_say.setText("<span style='color:#b00020'>%s</span>" % z['why'])
            return
        j_ = self.jig_values()
        bad = lambda q: " <span style='color:#b00020'>%s</span>" % q
        m = "In %.1f mm wood it takes a corner up to <b>%.0f mm</b> high%s." % (
            t, z['corner'], "" if z.get('open') else " and a wall up to <b>%.0f mm</b> to the top of its gable" % z['edge'])
        if tall > z['corner'] + 0.01:
            m += bad("Your corners are up to %.0f mm - too tall for this jig." % tall)
        elif not z.get('open') and wide_ > z['edge'] + 0.01:
            m += bad("Your walls are up to %.0f mm - too wide for this jig." % wide_)
        elif tall:
            m += " Yours fit."
        elif not z.get('open'):
            m += bad("No mitred building is loaded, so check the Jig bed width yourself: your tallest wall, up to the top of its gable, has to lie between the fences.")
        self.jig_get.setText("This one button saves everything:<br>&bull; <b>For the laser:</b> the ply parts (SVG%s)%s<br>&bull; "
                             "<b>How to</b> put it together and use it (PDF)" % (
                                 " and DXF" if self.values().get('dxf') else "",
                                 "<br>&bull; <b>For the 3D printer:</b> pusher, block and cap (STL)"
                                 if z.get('stop') == 2 else ""))
        if z.get('bed'):
            if z['strips']:
                m += " Clamp it to the table's edge to fix it, or slide it along the slot (on %d strip%s of the wood)." % (
                    z['strips'], "" if z['strips'] == 1 else "s")
            else:
                m += " It hooks over the table's front edge: clamp it there, or slide it along." if z['lip'] else \
                     " Set it square to the disc with the gauge and clamp it."
            if z.get('stop'):
                m += " The depth stop lets it go forward %.1f mm, on walls %.0f to %.0f mm long%s." % (
                    (t,) + z['walls'] + (" - and slides along with the bed" if z.get('ride') else "",))
                out_ = sorted(set("%.0f" % q[1] for q in ww if not z['walls'][0] - 0.5 <= q[1] <= z['walls'][1] + 0.5), key=float)
                if out_:
                    m += bad("Your %s mm walls are outside that: stop those by eye." % " and ".join(out_))
                if z['stop'] == 2 and z['edge'] > 210.0:
                    m += bad("The pusher is %.0f mm wide: check it fits your printer." % (z['edge'] - 1.0))
                if z['stop'] == 2:
                    pass
            elif j_['stop']:
                m += (" The depth stop won't fit: your sheet's too small to reach the front of the table." if most + JIG_GAP < j_['depth'] - 8.0
                      else " There's no room for the depth stop on this table.")
        elif z.get('strips'):
            m += " It runs in the slot on %d strip%s of the wood." % (z['strips'], "" if z['strips'] == 1 else "s")
        elif z.get('tilt'):
            m += " It hooks over the table's front edge." if z['lip'] else " Clamp it square to the disc with the gauge."
            if j_['stop']:
                m += (" The depth stop won't fit: your sheet's too small to reach the front of the table." if most + JIG_GAP < j_['depth'] - 8.0
                      else " There's no room for the depth stop on this table.")
        elif not z['lip']:
            m += " Your table's deeper than the sheet, so there's no lip: clamp the jig %.0f mm from the disc." % JIG_GAP
        self.jig_say.setText(m)

    def ask_file(self, title, name):
        """4.1: where to save one file, its name filled in already. -> its path, or None."""
        start = load_settings().get('last_dir') or KIT_DIR
        try:
            os.makedirs(start, exist_ok=True)
        except Exception:
            pass
        end = os.path.splitext(name)[1]
        pth, _f = QFileDialog.getSaveFileName(self, title, os.path.join(start, name),
                                              ("3D print files" if end == ".stl" else "Laser files") + " (*%s)" % end)
        if pth and not pth.lower().endswith(end):
            pth += end
        return pth or None

    def jig_to_model(self):
        """4.6: the jig in the model, to look round."""
        t, _ws, _k, most = self.jig_wood()
        try:
            _z, solids = jig_solids(self.jig_values(), t, most, self.jig_view.tall, self.jig_view.widest)
            again = put_jig_in_model(self.viewport, solids)
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not put the jig in the model:\n%s" % e)
            return
        self.report("The jig in the model has been changed to these sizes." if again else
                    "The jig is in the model, to the right of anything that was there. It's its real size, so it's small beside a building.")

    def save_gauge(self):
        """3.5: the angle gauge on its own, to set the table to 45 degrees first."""
        v = self.values()
        t, _ws, kerf, _most = self.jig_wood()
        st = load_settings()
        pth = self.ask_file("Save the angle gauge", "Angle gauge 45 90 135.svg")
        if not pth:
            return
        base = os.path.dirname(pth)
        pth = pth[:-4]
        try:
            cut, marks, w_, h_ = gauge_sheet(kerf)
            pt = {'name': "Angle gauge", 'kind': 'main', 'cut': cut, 'score': marks, 'piece': -1, 'what': 'jig', 'w': w_, 'h': h_,
                  'no': "J1"}
            v2 = dict(v, sheet_w=math.ceil(w_ + 6.0), sheet_h=math.ceil(h_ + 6.0), margin=3.0, numbers=False)
            sh = layout_sheets([pt], v2)[0]['main'][0]
            write_svg(pth + ".svg", v2['sheet_w'], v2['sheet_h'], sh, v2)
            if v.get('dxf'):
                write_dxf(pth + ".dxf", v2['sheet_w'], v2['sheet_h'], sh, v2)
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not save the gauge:\n%s" % e)
            return
        save_settings(last_dir=base, last_folder=base)
        self.report("Saved the angle gauge in %s. Tilt the table until its 135 corner fits between the table and the disc." % base)

    def make_jig(self):
        """2.9: the sanding jig, to the size of your own sander."""
        v = self.jig_opts()
        t, ws, kerf, most = self.jig_wood()
        st = load_settings()
        j = self.jig_values()
        save_settings(jig=j)
        start = st.get('last_dir') or KIT_DIR
        try:
            os.makedirs(start, exist_ok=True)
        except Exception:
            pass
        base = QFileDialog.getExistingDirectory(self, "Where shall the jig go? It makes its own folder there: 45 degree sanding jig", start)
        if not base:
            return
        fold = os.path.join(base, "45 degree sanding jig")
        try:
            os.makedirs(fold, exist_ok=True)
            z, sh = self.jig_lay()
            import re
            for old in os.listdir(fold):                    # last time's sheets, so the two don't get mixed up
                if re.match(r"Sanding jig - sheet \d+ of \d+\.(svg|dxf|fds)$|Depth stop plate [\d.]+ mm\.stl$", old):
                    os.remove(os.path.join(fold, old))
            for k, q in enumerate(sh):
                nm = os.path.join(fold, "Sanding jig - sheet %d of %d" % (k + 1, len(sh)))
                write_svg(nm + ".svg", v['sheet_w'], v['sheet_h'], q, v)
                if v.get('falcon') and not falcon_ready(v):
                    write_falcon(nm + ".fds", v['sheet_w'], v['sheet_h'], q, v)
                if v.get('dxf'):
                    write_dxf(nm + ".dxf", v['sheet_w'], v['sheet_h'], q, v)
            if z.get('stop') == 2:
                for nm_, la_ in stop_prints(z, t).items():
                    write_stl(os.path.join(fold, nm_ + ".stl"), la_)
            else:
                for nm_ in ("Depth stop - pusher", "Depth stop - block", "Depth stop - cap"):
                    if os.path.exists(os.path.join(fold, nm_ + ".stl")):
                        os.remove(os.path.join(fold, nm_ + ".stl"))     # left from last time: this one's cut from the wood
            write_jig_guide(os.path.join(fold, "Sanding jig - how to use it.pdf"), j, z)
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not save the jig:\n%s" % e)
            return
        save_settings(last_dir=base, last_folder=fold)
        self.report("Saved the sanding jig (%d sheet%s for the laser%s and how to use it) in %s" % (
            len(sh), "" if len(sh) == 1 else "s", ", 3 files for the 3D printer" if z.get('stop') == 2 else "", fold))

    def save_test_sheet(self):
        """2.8: everything to try a wood with, on one small sheet."""
        v = self.values()
        st = load_settings()
        pth = self.ask_file("Save the test sheet", "Laser test sheet - %s mm wood.svg" % plate_size(v['thick']))
        if not pth:
            return
        base = os.path.dirname(pth)
        try:
            W, H = write_test_sheet(pth, v['thick'], v['kerf'], v['slot'], v['slack'], 1.0 / v['scale'], v['burn'])
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not save the test sheet:\n%s" % e)
            return
        save_settings(last_dir=base, last_folder=base)
        self.report("Saved the test sheet (%.0f x %.0f mm) in %s. Bricks: blue 40%% power, green 60%%, magenta 80%%, orange "
                    "100%%, all at %.0f mm/min. Then cut the red." % (W, H, base, v['score_speed'] or 5000))

    def save_brick_test(self):
        v = self.values()
        st = load_settings()
        pth = self.ask_file("Save the brick test", "Brick test - %s.svg" % _file_name("1 to %g" % v['scale']))
        if not pth:
            return
        base = os.path.dirname(pth)
        try:
            write_brick_test(pth, 1.0 / v['scale'], v['burn'])
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not save the test:\n%s" % e)
            return
        save_settings(last_dir=base, last_folder=base)
        self.report("Saved the brick test in %s. Score blue at 40%% power, green 60%%, magenta 80%% and orange 100%%, "
                    "all at the same speed (%s mm/min is a good start), then cut the red. Paint it and type the best "
                    "one into Score at." % (base, "%.0f" % (v['score_speed'] or 5000)))

    def _mat_rows(self, *_):
        """4.11: only what's needed for what's ticked."""
        g2, g3, g5 = self.mat_forms
        for w_ in (self.cb_dmat, self.sp_dthick):
            g2.setRowVisible(w_, not self.ck_same.isChecked())
        for w_ in (self.cb_cmat, self.sp_cthick):
            g3.setRowVisible(w_, self.ck_glazing.isChecked())
        g5.setRowVisible(self.sp_edge, self.ck_base.isChecked())
        for w_ in (self.ck_frames, self.ck_doors):
            self.fd.setRowVisible(w_, 'cut' in (self.cb_dooras.currentData(), self.cb_winas.currentData()))

    def _bond_note(self, *_):
        on = self.cb_joints.currentData() == 'brick'
        self.g4.setRowVisible(self.sp_rows, on)
        self.g4.setRowVisible(self.lbl_bond, on)
        sc, t = float(self.cb_scale.currentData() or 80.0), self.sp_thick.value()
        half, row = 102.5 / sc, 75.0 / sc * self.sp_rows.value()
        m = "A real brick at 1:%g is %.1f mm long and half of one is %.1f mm. A board about %.1f mm thick makes its cut ends look like half bricks." % (sc, 215.0 / sc, half, half)
        if t > 1.35 * half:
            m += " Yours is %.1f mm, so the ends will look long." % t
        burn = 0.0 if self.cb_machine.currentData() == 'cnc' else self.sp_kerf.value()
        if row < 3.0 * burn or row < 0.8:
            m += " <span style='color:#b00020'>The teeth are only %.1f mm high: very fine to cut. Try 2 or 3 rows.</span>" % row
        else:
            m += " Each tooth is %.1f mm high, so try a bit of scrap first." % row
        self.lbl_bond.setText(m)

    def _stones_enable(self, *_):
        self.ck_quoins.setVisible(self.cb_joints.currentData() == 'finger')
        self._bond_note()
        self.b_jig.setVisible(self.cb_joints.currentData() == 'mitre')

    def _machine_enable(self):
        cnc = self.cb_machine.currentData() == 'cnc'
        self.sp_bit.setEnabled(cnc)
        self.ck_dogbone.setEnabled(cnc)
        self.sp_kerf.setEnabled(not cnc)
        for w in (self.b_slot, self.sp_square, self.sp_slot, self.b_slot_use, self.sp_spow, self.sp_sspd, self.sp_cpow,
                  self.sp_cspd, self.sp_pass, self.b_brick):
            w.setEnabled(not cnc)              # a CNC program allows for its cutter itself

    def _bed_enable(self):
        own = dict(LASER_BEDS).get(self.cb_bed.currentData()) is None
        self.sp_w.setEnabled(own)
        self.sp_h.setEnabled(own)

    def bed_changed(self, *_):
        wh = dict(LASER_BEDS).get(self.cb_bed.currentData())
        if wh and not self._busy:
            self._busy = True
            self.sp_w.setValue(wh[0])
            self.sp_h.setValue(wh[1])
            self._busy = False
        self._bed_enable()
        self.changed()

    def changed(self, *_):
        if self._busy:
            return
        save_settings(**self.values())
        self._timer.start(300)

    def report(self, text, bad=False):
        self.lbl_report.setStyleSheet("color: %s;" % ("#b71c1c" if bad else "#2e7d32"))
        self.lbl_report.setText(text)

    # ---- reading the model
    def read_selection(self):
        ents = list(getattr(self.scene(), 'selection', None) or [])
        if not ents:
            QMessageBox.information(self, PLUGIN_NAME, "Select the building (or the walls and roof you want) "
                                    "in the model first, then click 'Read the selection'.")
            return
        self.entities = ents
        self.plan = None                          # what's selected now, not a plan sent from Scale Studio
        self._read()

    def depth_changed(self, *_):
        if self._busy:
            return
        save_settings(depth=int(self.cb_depth.currentData() or 0))
        if self.entities:
            self._read()

    def reread_option(self, *_):
        save_settings(skip_frame=self.cb_noframe.isChecked(), join_covers=self.cb_covers.isChecked(),
                      join_gables=self.cb_gables.isChecked())
        if self.entities:
            self._read()

    def _read(self):
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            self.entities = [e for e in self.entities if not (isinstance(getattr(e, 'ext', None), dict) and JIG_KEY in e.ext)]
            self.raw = read_pieces(self.entities, int(self.cb_depth.currentData() or 0),
                                   skip_frame=self.cb_noframe.isChecked())
            planned = []
            everything = self.raw                     # the building's middle goes by all of it, not only what's being cut
            if self.plan:
                self.raw, planned = plan_pieces_of(self.raw, self.plan)
            if self.cb_covers.isChecked():
                self.raw = join_coverings(self.raw)
            self.raw = split_boxes(self.raw)          # 1.4: a chimney stack as its four sides
            # 2.0: pieces joined to cut as one - each gable on its wall, and any you joined
            st_ = load_settings()
            groups = []
            if self.cb_gables.isChecked():
                groups += gable_groups(self.raw, set(st_.get('no_join', [])))
            groups += [list(g) for g in st_.get('joins', [])]
            self.raw, self.join_notes = join_raw(self.raw, groups)
            if planned:                               # joined in Scale Studio: one piece where they lie flat
                now = {}
                for r in self.raw:
                    for m in (r.get('members') or [r['name']]):
                        now[m] = r['name']
                self.raw, more = join_raw(self.raw, [sorted(set(now[n] for n in g if n in now)) for g in planned])
                if more:
                    self.join_notes = ["Joined pieces that don't lie flat together are cut separately and glued."]
            self.flat_cache = {}
            pts = [p for r in everything for fr in r['faces'] for p in fr['outer']]
            if pts:
                lo = tuple(min(p[k] for p in pts) for k in range(3))
                hi = tuple(max(p[k] for p in pts) for k in range(3))
                self.centre = v_mul(v_add(lo, hi), 0.5)
            else:
                self.centre = None
            if not self.ed_name.text().strip():
                try:
                    self.ed_name.setPlaceholderText(str(getattr(self.entities[0], 'name', '') or "Laser kit"))
                except Exception:
                    pass
            self.choices = {}
            remembered = load_settings().get('parts', {})
            self.flatten_all()
            big = max([p['w'] * p['h'] for p in self.pieces if p is not None] or [0.0])
            self.extras = set()
            framed = any(is_open_frame(p) for p in self.pieces if p is not None)
            for i, r in enumerate(self.raw):
                pc = self.pieces[i]
                # 1.6: only the main walls and roof slopes start ticked - chimneys, pots, flashing,
                # pipes and small bits are left off (they rarely come out cleanly as flat parts)
                extra = is_extra(pc, big) and not (framed and str(r['name']).lower().startswith('cross beam'))
                if extra:
                    self.extras.add(i)
                c = dict(cut=not extra, kind='main', side='front', detail=True)
                rem = dict(remembered.get(r['name']) or {})
                if extra and not rem.get('extra_ok'):
                    rem.pop('cut', None)          # an old tick from before 1.6 doesn't count
                c.update({k: v for k, v in rem.items() if k in c})
                self.choices[i] = c
            # 2.5: a floor indoors with a base plate under it isn't needed to hold the walls: left off
            flat_ = [i for i, p in enumerate(self.pieces) if p is not None and abs(p['n'][2]) > 0.9]
            for i in flat_:
                p = self.pieces[i]
                if any(j != i and self.pieces[j]['w'] * self.pieces[j]['h'] >= p['w'] * p['h']
                       and self.pieces[j]['hi'][2] < p['hi'][2] - 0.02 for j in flat_):
                    self.extras.add(i)
                    if not (remembered.get(self.raw[i]['name']) or {}).get('extra_ok'):
                        self.choices[i]['cut'] = False
            # 1.6: if that leaves nothing to cut (every piece looked like an extra), the flat pieces go back on
            if self.choices and not any(c['cut'] for c in self.choices.values()):
                for i, c in self.choices.items():
                    if self.pieces[i] is not None and not is_3d(self.pieces[i]):
                        c['cut'] = True
                        self.extras.discard(i)
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.report("Couldn't read the selection: %s" % e, bad=True)
            return
        finally:
            QApplication.restoreOverrideCursor()
        self.fill_table()
        self.relayout()
        bad = [r['name'] for r, p in zip(self.raw, self.pieces) if p is None]
        msg = "Read %d piece(s)." % len([p for p in self.pieces if p is not None])
        njoin = len([r for r in self.raw if r.get('members')])
        if njoin:
            msg += " %d joined (gables on their walls, and yours)." % njoin
        if getattr(self, 'join_notes', None):
            msg += " " + " ".join(self.join_notes[:3])
        if bad:
            msg += " Left out (nothing to see from outside): %s" % ", ".join(bad[:6])
        self.report(msg)

    def flatten_all(self):
        mats = self.materials()
        out = []
        for i, r in enumerate(self.raw):
            side = self.choices.get(i, {}).get('side', 'front')
            key = (i, side)
            if key not in self.flat_cache:
                self.flat_cache[key] = flatten_piece(
                    r, r.get('box_centre') or self.centre, flip=(side == 'back'), materials=mats,
                    outline_fn=lambda sd, wall, nm=r['name']: straight_outline(
                        trim_below(qt_outline(sd)) if wall else qt_outline(sd), nm))
            out.append(self.flat_cache[key])
        self.pieces = out
        ok = [p for p in out if p is not None]
        centre_depths(ok)
        find_joins(ok)

    # ---- the parts table
    def fill_table(self):
        self.tbl.blockSignals(True)
        self.tbl.setRowCount(0)
        f = 1.0 / float(self.cb_scale.currentData())
        n = 0
        for i, (r, pc) in enumerate(zip(self.raw, self.pieces)):
            if pc is None:
                continue
            ch = self.choices[i]
            self.tbl.insertRow(n)
            it = QTableWidgetItem()
            it.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            it.setCheckState(Qt.CheckState.Checked if ch.get('cut', True) else Qt.CheckState.Unchecked)
            it.setData(Qt.ItemDataRole.UserRole, i)
            self.tbl.setItem(n, 0, it)
            it1 = QTableWidgetItem(str(n + 1))
            it1.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            self.tbl.setItem(n, 1, it1)
            it2 = QTableWidgetItem("%s   (%.0f x %.0f mm)%s" % (pc['name'], pc['w'] * f, pc['h'] * f,
                                                             "   3D - not cut" if is_3d(pc) else
                                                             ("   strip to bend over" if is_ridge(pc) else
                                                              ("   extra - left off" if i in getattr(self, 'extras', ())
                                                               else ""))))
            it2.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            self.tbl.setItem(n, 2, it2)
            cb = ListCombo()
            for lab, k in KINDS:
                cb.addItem(lab, k)
            self._set_combo(cb, ch.get('kind', 'main'))
            cb.currentIndexChanged.connect(lambda _x, i=i, cb=cb: self.set_choice(i, 'kind', cb.currentData()))
            self.tbl.setCellWidget(n, 3, cb)
            cs = ListCombo()
            for lab, k in SIDE_MODES:
                cs.addItem(lab, k)
            self._set_combo(cs, ch.get('side', 'front'))
            cs.currentIndexChanged.connect(lambda _x, i=i, cs=cs: self.set_choice(i, 'side', cs.currentData()))
            self.tbl.setCellWidget(n, 4, cs)
            itl = QTableWidgetItem()
            itl.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            itl.setCheckState(Qt.CheckState.Checked if ch.get('detail', True) else Qt.CheckState.Unchecked)
            itl.setData(Qt.ItemDataRole.UserRole, i)
            self.tbl.setItem(n, 5, itl)
            n += 1
        self.tbl.blockSignals(False)
        if not getattr(self, '_item_hooked', False):
            self.tbl.itemChanged.connect(self.item_changed)
            self._item_hooked = True

    def item_changed(self, it):
        i = it.data(Qt.ItemDataRole.UserRole)
        if i is None:
            return
        key = 'cut' if it.column() == 0 else ('detail' if it.column() == 5 else None)
        if key:
            self.set_choice(int(i), key, it.checkState() == Qt.CheckState.Checked)

    def set_choice(self, i, key, value):
        self.choices.setdefault(i, {})[key] = value
        st = load_settings()
        parts = st.get('parts', {})
        nm = self.raw[i]['name']
        parts.setdefault(nm, {})[key] = value
        if key == 'cut' and i in getattr(self, 'extras', ()):
            parts[nm]['extra_ok'] = bool(value)
            if value:
                self.report("Warning: %s is an extra (a chimney, pot, pipe or small bit). Extras often don't "
                            "come out cleanly as flat parts - check its shape in the preview before you cut, "
                            "or make it another way (3D print or card)." % nm, bad=True)
        save_settings(parts=parts)
        if key == 'side':
            self.flatten_all()
        self._timer.start(200)

    def _picked_pieces(self):
        out = []
        for ix in self.tbl.selectionModel().selectedRows():
            it = self.tbl.item(ix.row(), 0)
            if it is not None and it.data(Qt.ItemDataRole.UserRole) is not None:
                out.append(int(it.data(Qt.ItemDataRole.UserRole)))
        return out

    def join_picked(self):
        """2.0: the pieces picked in the list are cut as one (if they lie flat together)."""
        ids = self._picked_pieces()
        if len(ids) < 2:
            QMessageBox.information(self, PLUGIN_NAME, "Ctrl+click two or more pieces in the list first "
                                    "(a wall and the gable on it, say), then Join picked.")
            return
        names = []
        for i in ids:
            names += self.raw[i].get('members') or [self.raw[i]['name']]
        rs = [self.raw[i] for i in ids]
        for r in rs[1:]:
            why = can_join(rs[0], r)
            if why is not None:
                QMessageBox.information(self, PLUGIN_NAME, "%s and %s can't be cut as one piece: %s.\n\n"
                                        "Only pieces that lie flat together (in line and touching) can be "
                                        "joined." % (rs[0]['name'], r['name'], why))
                return
        st = load_settings()
        joins = [g for g in st.get('joins', []) if not set(g) & set(names)]
        joins.append(names)
        no_join = [n for n in st.get('no_join', []) if n not in names]
        save_settings(joins=joins, no_join=no_join)
        self._read()
        self.report("Joined: %s - cut as one piece." % " + ".join(names))

    def split_picked(self):
        """2.0: a joined piece back into its pieces (and a gable stays off its wall)."""
        ids = [i for i in self._picked_pieces() if self.raw[i].get('members')]
        if not ids:
            QMessageBox.information(self, PLUGIN_NAME, "Pick a joined piece in the list (its name has a + in "
                                    "it), then Split.")
            return
        st = load_settings()
        joins, no_join = list(st.get('joins', [])), list(st.get('no_join', []))
        for i in ids:
            mem = self.raw[i]['members']
            joins = [g for g in joins if not set(g) & set(mem)]
            no_join += [n for n in mem if 'gable' in n.lower() and n not in no_join]
        save_settings(joins=joins, no_join=no_join)
        self._read()
        self.report("Split back into its pieces.")

    def tick_all(self, on):
        # 1.6: ticking all ticks the main pieces only - tick an extra yourself if you want it
        ex = getattr(self, 'extras', set())
        for r in range(self.tbl.rowCount()):
            it = self.tbl.item(r, 0)
            if it is not None:
                i = it.data(Qt.ItemDataRole.UserRole)
                want = on and (i is None or int(i) not in ex)
                it.setCheckState(Qt.CheckState.Checked if want else Qt.CheckState.Unchecked)
        if on and ex:
            self.report("Ticked the main pieces. Extras (chimneys, pots, pipes, small bits) stay off - tick "
                        "one yourself if you want it, and check it in the preview.")

    def piece_picked(self):
        rows = self.tbl.selectionModel().selectedRows()
        if not rows:
            return
        it = self.tbl.item(rows[0].row(), 0)
        i = it.data(Qt.ItemDataRole.UserRole) if it else None
        if i is None:
            return
        k = self.idx.index(int(i)) if int(i) in self.idx else None
        self.lit = k
        # show the sheet it's on
        for what in ('piece', None):
            for kind, sheets in self.sheets.items():
                for si, sh in enumerate(sheets):
                    for pt, _cut, _sc, _c, box in sh['parts']:
                        if pt.get('piece') == k and (what is None or pt.get('what') == what):
                            self._set_combo(self.cb_kind, kind)
                            self.show_sheet(si)
                            self.preview.zoom_to(box)     # 1.1: zoom in on it - a small piece on a big bed
                            return
        self.show_sheet(self.sheet_index)

    def pick_in_list(self, k):
        if k is None or k < 0 or k >= len(self.idx):
            return
        i = self.idx[k]
        for r in range(self.tbl.rowCount()):
            it = self.tbl.item(r, 0)
            if it is not None and it.data(Qt.ItemDataRole.UserRole) == i:
                self.tbl.selectRow(r)
                self.tabs.setCurrentIndex(1)
                self.piece_picked()
                break

    # ---- laying out
    def mat_names(self, v):
        def nm(lab, th):
            return "%s mm %s" % (("%.2f" % th).rstrip("0").rstrip("."), "material" if lab == "My own" else lab if lab.endswith(")") or lab == "MDF"
                                 else lab.lower())
        mine = self.cb_mine.currentData()
        if mine and abs(my_materials().get(mine, {}).get('thick', -1) - v['thick']) < 0.005:
            main_ = mine.split(",")[0].split("(")[0].strip() or nm(v['main_mat'], v['thick'])
        else:
            main_ = nm(v['main_mat'], v['thick'])
        return {'main': main_, 'detail': nm(v['detail_mat'], v['detail_thick']),
                'clear': nm(v['clear_mat'], v['clear_thick'])}

    def relayout(self):
        if not self.pieces or not any(p is not None for p in self.pieces):
            self.preview.set_sheet(400, 400, None, (0.8, 0.7, 0.5), 'score')
            self.lbl_sheet.setText("No sheets yet")
            return
        v = self.values()
        self.idx = [i for i, p in enumerate(self.pieces) if p is not None]
        pieces = [self.pieces[i] for i in self.idx]
        ch = {k: dict(self.choices.get(i, {})) for k, i in enumerate(self.idx)}
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            parts, notes = make_parts(pieces, v, ch)
            if v.get('test') and any(p['kind'] == 'main' for p in parts):
                kf = 0.0 if v.get('machine') == 'cnc' else v['kerf']
                st_ = slot_thickness(v['thick'], v.get('slot', 0.0), kf) if kf > 0 else v['thick']
                tps = [test_piece(st_, kf, n_, v['slack'], v['thick']) for n_ in (1, 2)]
                for n, p in enumerate(tps):
                    p['no'] = "T%d" % (n + 1)
                    if v.get('machine') == 'cnc' and v.get('dogbone', True):
                        p['cut'] = dogbones(p['cut'], v['bit'] / 2.0)
                parts[0:0] = tps
            sheets, too_big = layout_sheets(parts, v)
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.report("Couldn't lay the pieces out: %s" % e, bad=True)
            return
        finally:
            QApplication.restoreOverrideCursor()
        self.parts, self.sheets, self.too_big, self.notes = parts, sheets, too_big, notes
        cuts = [p for p in parts if p.get('tabs')]
        self.has_base = bool(cuts)
        mats = self.mat_names(v)
        bits = []
        for kind, lab in KINDS_NAMES:
            n = len(sheets.get(kind, []))
            if n:
                np_ = sum(len(s['parts']) for s in sheets[kind])
                bits.append("%s (%s): %d sheet(s), %d piece(s)" % (lab, mats[kind], n, np_))
        txt = ". ".join(bits) + "."
        if notes and v['joints'] != 'none':
            txt += " %d corner(s) %s." % (len(notes), "finger jointed" if v['joints'] == 'finger' else "locked together brick by brick" if v['joints'] == 'brick' else
                                               "to sand to 45 degrees" if v['joints'] == 'mitre' else "overlapped")
        bits_ = [p for p in parts if p.get('what') in ('piece', 'base') and p.get('kind') == 'main'
                 and in_bits(p['cut']) > max(1, in_bits(pieces[p['piece']]['loops']) if p.get('piece', -1) >= 0 else 1)]
        if bits_:
            warn_ = "%s come%s out in more than one bit: the material is too thick for %s%s." % (
                ", ".join("%s %s" % (p['no'], p['name']) for p in bits_[:5]), "s" if len(bits_) == 1 else "",
                scale_name(v['scale']), " or the cutter is too wide" if v.get('machine') == 'cnc' else "")
            txt += " " + warn_
            self.report(warn_, bad=True)
        nd_ = sum(p.get('doors', 0) for p in parts)
        if nd_:
            txt += " %d door%s scored in the doorways - keep the wood that drops out." % (nd_, "" if nd_ == 1 else "s")
        if self.has_base:
            txt += " The walls have tabs that drop into the base."
        pt_ = power_text(v)
        if pt_:
            txt += " Laser: %s." % pt_
        fine = [p for p in parts if p.get('too_fine')]
        if fine and v.get('machine') == 'cnc':
            txt += (" Too fine for a %.1f mm cutter (glazing bars and the like will be lost): %s - a smaller "
                    "bit, or cut those on a laser." % (v['bit'], ", ".join(str(p['no']) for p in fine[:12])))
        if too_big:
            txt += " Too big for the sheet: %s - pick a bigger bed or a smaller scale." % \
                   ", ".join("%s %s" % (p['no'], p['name']) for p in too_big[:5])
            self.report("Some pieces are too big for the sheet: %s" % ", ".join(p['name'] for p in too_big[:5]), bad=True)
        self.lbl_summary.setText(txt)
        self.lbl_start.setText(txt)
        self.jig_look()
        self.roof_look()
        # show a kind that has sheets
        if not sheets.get(self.cb_kind.currentData()):
            for kind, _lab in KINDS_NAMES:
                if sheets.get(kind):
                    self._set_combo(self.cb_kind, kind)
                    break
        self.show_sheet(self.sheet_index)

    def show_sheet(self, k):
        kind = self.cb_kind.currentData()
        lst = self.sheets.get(kind) or []
        v = self.values()
        if not lst:
            self.preview.set_sheet(v['sheet_w'], v['sheet_h'], None, (0.8, 0.7, 0.5), v['detail'])
            self.lbl_sheet.setText("No %s sheets" % dict(KINDS_NAMES).get(kind, "").lower())
            return
        k = max(0, min(k, len(lst) - 1))
        self.sheet_index = k
        lab = {'main': v['main_mat'], 'detail': v['detail_mat'], 'clear': v['clear_mat']}.get(kind)
        rgb = next((m[2] for m in MATERIALS if m[0] == lab), (0.8, 0.7, 0.5))
        self.preview.set_sheet(v['sheet_w'], v['sheet_h'], lst[k], rgb, v['detail'], self.lit)
        self.lbl_sheet.setText("Sheet %d of %d" % (k + 1, len(lst)))

    # ---- the slot fit test
    def save_slot_test(self):
        t = self.sp_thick.value()
        st = load_settings()
        pth = self.ask_file("Save the slot fit test", "Slot fit test - %.2f mm material.svg" % t)
        if not pth:
            return
        base = os.path.dirname(pth)
        stem = pth[:-4]
        W, H, cut, score, sizes = slot_test(t)
        sheet = {'parts': [({'no': ''}, cut, score, None, None)]}
        opts = {'detail': 'score', 'numbers': False}
        try:
            write_svg(stem + ".svg", W, H, sheet, opts, title="Slot fit test")
            write_dxf(stem + ".dxf", W, H, sheet, opts)
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not save the test:\n%s" % e)
            return
        save_settings(last_dir=base, last_folder=base)
        self.report("Saved the slot fit test (SVG and DXF) in %s. Cut the red lines and score the blue, on the "
                    "material you'll use. Slots go from %.1f to %.1f mm." % (base, sizes[0], sizes[-1]))

    def use_slot(self):
        t, sq, slot = self.sp_thick.value(), self.sp_square.value(), self.sp_slot.value()
        k = burn_from_square(sq)
        if k is not None and k < 0.005:
            QMessageBox.information(self, PLUGIN_NAME, "The square is down as exactly 20 mm, which means the laser burns "
                                    "nothing away. Measure the square you cut and type in what it is (19.8 mm, say).")
            return
        if k is None:
            QMessageBox.information(self, PLUGIN_NAME, "The square should measure 20 mm or a little less (%.2f mm "
                                    "was typed in). Measure it across both ways and use the middle figure." % sq)
            return
        if slot > 0 and abs(slot + k - t) > 0.5:
            QMessageBox.information(self, PLUGIN_NAME, "That slot doesn't match a thickness of %.2f mm. Check the "
                                    "Thickness is what you measured, and the number by the slot." % t)
            return
        self.sp_kerf.setValue(k)
        self.changed()
        self.report("Laser burn width set to %.2f mm.%s" % (k, " Slots will be cut to grip like the %.2f mm one."
                                                            % slot if slot > 0 else ""))

    # ---- making the files
    def falcon_wood(self, kind, v):
        """The power on page 7 is for the walls' wood: only that wood gets a Falcon file."""
        return kind == 'main' or (kind == 'detail' and v['detail_mat'] == v['main_mat'] and abs(v['detail_thick'] - v['thick']) <= 0.3)

    def make_files(self):
        if not self.sheets:
            self.read_selection()
            if not self.sheets:
                return
        v = self.values()
        if not (v['svg'] or v['dxf'] or v['falcon'] or v['guide']):
            QMessageBox.information(self, PLUGIN_NAME, "Tick Falcon files, SVG files, DXF files or the building guide "
                                    "on page 6, Sheets, first.")
            return
        name = v['kit_name'] or self.ed_name.placeholderText().strip("()") or "Laser kit"
        st = load_settings()
        start = st.get('last_dir') or KIT_DIR
        try:
            os.makedirs(start, exist_ok=True)
        except Exception:
            pass
        base = QFileDialog.getExistingDirectory(self, "Save the laser files in", start)
        if not base:
            return
        save_settings(last_dir=base)
        mats = self.mat_names(v)
        # 4.21: each set in a folder of its own, by its wood, so sheets for one thickness never sit among another's
        own = "%s - %s" % (_file_name(name), _file_name(mats['main']))
        if os.path.basename(base).startswith(_file_name(name) + " - "):
            base = os.path.dirname(base)                    # you picked the last set's folder: this one goes beside it
        folder, k_ = os.path.join(base, own), 2
        while os.path.isdir(folder) and os.listdir(folder):
            folder = os.path.join(base, "%s (%d)" % (own, k_))
            k_ += 1
        written = []
        why_, left_ = falcon_ready(v), set()
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            os.makedirs(folder, exist_ok=True)
            W, H = v['sheet_w'], v['sheet_h']
            for kind, lab in KINDS_NAMES:
                lst = self.sheets.get(kind) or []
                for si, sh in enumerate(lst):
                    stem = "%s - %s - %s - sheet %d of %d" % (_file_name(name), lab, _file_name(mats[kind]), si + 1, len(lst))
                    if v['svg']:
                        pth = os.path.join(folder, stem + ".svg")
                        write_svg(pth, W, H, sh, v, title="%s %s sheet %d" % (name, lab, si + 1))
                        written.append(pth)
                    if v['falcon'] and not why_ and self.falcon_wood(kind, v):
                        pth = os.path.join(folder, stem + ".fds")
                        write_falcon(pth, W, H, sh, v)
                        written.append(pth)
                    elif v['falcon'] and not why_:
                        left_.add(lab)
                    if v['dxf']:
                        pth = os.path.join(folder, stem + ".dxf")
                        write_dxf(pth, W, H, sh, v)
                        written.append(pth)
            if v['guide']:
                pth = os.path.join(folder, _file_name(name) + " - building guide.pdf")
                nt = ""
                if self.too_big:
                    nt = "Too big for the sheet (left out): " + ", ".join(p['name'] for p in self.too_big)
                write_guide(pth, name, self.sheets, self.parts, dict(v, has_base=self.has_base), mats, nt)
                written.append(pth)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            import traceback
            traceback.print_exc()
            QMessageBox.warning(self, PLUGIN_NAME, "Could not save the files:\n%s" % e)
            return
        QApplication.restoreOverrideCursor()
        save_settings(last_folder=folder, last_sheets=[p for p in written if not p.lower().endswith('.pdf')])
        self.sent_ = set()
        pt_ = power_text(v)
        m_ = "Saved %d file(s) in %s" % (len(written), folder)
        if v['falcon'] and why_:
            m_ += ". No Falcon files: " + why_
        elif v['falcon']:
            m_ += ". Click Open in my laser program, pick a sheet, and check the power and speed before you start"
            if left_:
                m_ += ". No Falcon file for %s: it's a different material from page 1, so it needs its own power" % " or ".join(sorted(left_))
        self.report(m_ + ((". Set your laser to: %s." % pt_) if pt_ and not (v['falcon'] and not why_ and not left_) else "."))
        self.b_send.setFocus()
        self.open_last_folder()

    # ---- 4.21: straight into the laser program
    def sheet_files(self):
        """The sheets made last time that are still there: [(what to call it, its file)] - the Falcon file if there is one."""
        out, seen = [], {}
        for p in load_settings().get('last_sheets') or []:
            if not os.path.isfile(p):
                continue
            stem, ext = os.path.splitext(p)
            if stem not in seen:
                seen[stem] = {}
            seen[stem][ext.lower()] = p
        for stem, by in seen.items():
            p = by.get('.fds') or by.get('.svg') or by.get('.dxf')
            if p:
                out.append((os.path.basename(stem), p))
        return out

    def send_menu(self, *_):
        from PySide6.QtWidgets import QMenu
        m = QMenu(self)
        files = self.sheet_files()
        if not files:
            m.addAction("Click Make laser files... first").setEnabled(False)
        for nm, p in files:
            a = m.addAction(("\u2714 " if p in self.sent_ else "") + nm)
            a.triggered.connect(lambda _=False, p=p: self.open_sheet(p))
        m.addSeparator()
        prog = load_settings().get('laser_program') or ""
        a = m.addAction("Choose my laser program..." if not prog else "My laser program: %s - change it..." % os.path.basename(prog))
        a.triggered.connect(lambda *_: self.choose_program())
        if prog:
            m.addAction("Forget it (Falcon files open in Falcon)").triggered.connect(lambda *_: save_settings(laser_program=""))
        self._send_m = m
        m.popup(self.b_send.mapToGlobal(self.b_send.rect().bottomLeft()))

    def choose_program(self):
        start = os.path.dirname(load_settings().get('laser_program') or "") or os.environ.get('ProgramFiles') or os.path.expanduser("~")
        p, _f = QFileDialog.getOpenFileName(self, "Your laser program (LightBurn, xTool Studio, LaserGRBL...)", start,
                                            "Programs (*.exe *.app);;All files (*)")
        if p:
            save_settings(laser_program=p)
            self.report("Your laser program is %s. Now pick a sheet to open in it." % os.path.basename(p))
        return p

    def open_sheet(self, path):
        import subprocess
        import sys
        prog = load_settings().get('laser_program') or ""
        falcon = path.lower().endswith('.fds')
        if not falcon and not os.path.exists(prog):
            prog = self.choose_program()                    # Windows would open an SVG in the web browser
            if not prog:
                return
        try:
            if not falcon or 'falcon' in os.path.basename(prog).lower():
                subprocess.Popen([prog, path])
            elif hasattr(os, 'startfile'):
                os.startfile(path)
            else:
                subprocess.Popen(['open' if sys.platform == 'darwin' else 'xdg-open', path])
        except Exception as e:
            QMessageBox.information(self, PLUGIN_NAME, "Couldn't open it (%s).\n\nThe file is here:\n%s" % (e, path))
            return
        self.sent_.add(path)
        v = self.values()
        pt_ = "" if falcon else power_text(v)
        self.report("Opening %s. It can take a few seconds.%s" % (os.path.basename(path), (" Set your laser to: %s." % pt_) if pt_ else ""))

    def open_last_folder(self):
        folder = load_settings().get('last_folder')
        if not folder or not os.path.isdir(folder):
            QMessageBox.information(self, PLUGIN_NAME, "No laser files saved yet - click Make laser files... first.")
            return
        try:
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(folder))
        except Exception as e:
            QMessageBox.information(self, PLUGIN_NAME, "The files are in:\n%s\n\n(%s)" % (folder, e))

    # ---- presets
    def preset_order(self):
        names = list(BUILTIN_PRESETS) + sorted(n for n in self.user_presets if n not in BUILTIN_PRESETS)
        order = [n for n in load_settings().get('preset_order', []) if n in names]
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
            save_settings(preset_order=order)
            self.refresh_presets(select=name)

    def apply_preset(self, *_):
        name = self.cb_preset.currentData()
        save_settings(last_preset=name or None)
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
        d.pop('kit_name', None)
        self.set_values(d)

    def save_preset(self):
        name = self.cb_preset.currentData()
        if name and name in self.user_presets and name not in BUILTIN_PRESETS:
            if self.save_preset_as(quiet_name=name):
                self.btn_preset_save.setText("Saved")
                QTimer.singleShot(1500, lambda: self.btn_preset_save.setText("Save"))
        else:
            self.save_preset_as(prefill=(name + " (my copy)") if name else "")

    def save_preset_as(self, prefill="", quiet_name=None):
        if quiet_name:
            name, ok = quiet_name, True
        else:
            name, ok = QInputDialog.getText(self, "Save preset", "Preset name:", QLineEdit.EchoMode.Normal, prefill)
        name = (name or "").strip()
        if not ok or not name:
            return False
        if name in BUILTIN_PRESETS:
            QMessageBox.warning(self, PLUGIN_NAME, "That name is used by a built-in preset.")
            return False
        if not quiet_name and name in self.user_presets and QMessageBox.question(
                self, PLUGIN_NAME, "Preset '%s' already exists. Overwrite it?" % name) != QMessageBox.StandardButton.Yes:
            return False
        try:
            save_preset_file(name, self.values())
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not save the preset:\n%s" % e)
            return False
        self.user_presets = load_presets()
        self.refresh_presets(select=name)
        save_settings(last_preset=name)
        return True

    def delete_preset(self):
        name = self.cb_preset.currentData()
        if not name or name not in self.user_presets or name in BUILTIN_PRESETS:
            QMessageBox.information(self, PLUGIN_NAME, "Pick one of your own presets to delete "
                                    "(built-in presets can't be deleted).")
            return
        if QMessageBox.question(self, PLUGIN_NAME, "Delete preset '%s'?" % name) != QMessageBox.StandardButton.Yes:
            return
        try:
            os.remove(os.path.join(PRESET_DIR, _safe_name(name) + ".json"))
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not delete it:\n%s" % e)
            return
        self.user_presets = load_presets()
        self.refresh_presets()

    def open_preset_folder(self):
        try:
            os.makedirs(PRESET_DIR, exist_ok=True)
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(PRESET_DIR))
        except Exception as e:
            QMessageBox.information(self, PLUGIN_NAME, "Presets folder:\n%s\n\n(%s)" % (PRESET_DIR, e))


# ---------------------------------------------------------------------------
# Tool
# ---------------------------------------------------------------------------
class LaserCutTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+X"
    description = ("Lays the selected model out flat for a laser cutter: walls, roofs and floors on sheets "
                   "with finger joints at the corners, bricks and planks scored on, window frames, doors and "
                   "glazing as their own pieces - saved as SVG and DXF, with a building guide.")
    _dialog = None

    def on_activate(self, viewport):
        dlg = LaserCutTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        dlg = LaserCutDialog(viewport, self)
        LaserCutTool._dialog = dlg

        def closed(*_):
            LaserCutTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)  # eddy-window
        dlg.show()
        try:
            if list(getattr(getattr(viewport, 'scene', None), 'selection', None) or []):
                QTimer.singleShot(50, lambda: None if dlg.entities else dlg.read_selection())
        except Exception:
            pass

    def on_deactivate(self, viewport):
        pass


def open_from_studio(viewport, entities, plan, opts, name=""):
    """3D Scale Studio's planner sends its pieces here: what to cut (the plan's joined pieces and the ones
    left out), and the machine, material and scale picked there."""
    LaserCutTool().on_activate(viewport)
    dlg = LaserCutTool._dialog
    dlg.plan = dict(plan or {})
    dlg.entities = list(entities)
    dlg._busy = True
    dlg._set_combo(dlg.cb_depth, 0)               # the planner's parts are the groups with faces
    dlg._busy = False
    v = dlg.values()
    v.update((k, x) for k, x in opts.items() if k in v)
    v['depth'] = 0
    dlg.fill_mine(opts.get('my_material'))
    dlg.set_values(v)
    save_settings(my_material=opts.get('my_material'))
    dlg.cb_noframe.blockSignals(True)
    dlg.cb_noframe.setChecked(True)
    dlg.cb_noframe.blockSignals(False)
    dlg._read()
    dlg.tabs.setCurrentIndex(1)
    dlg.raise_()
    dlg.activateWindow()
    return dlg


def run(viewport=None):
    LaserCutTool().on_activate(viewport)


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
