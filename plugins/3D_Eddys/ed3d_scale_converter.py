# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Scale Studio for IngeTrazo (was 3D Scale Converter)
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
3D Scale Studio - scale, repair and export, for IngeTrazo
One window with pages (tabs) and a live 3D preview of what's selected:

  Converter  real sizes (ft / in / mm) to model sizes at any scale, as before.
  Scale      scales the selected object in the work area: to a model scale (1:76.2 ...),
             by a percentage, to a size you type (width, depth, height, kept in proportion
             or not), or from one model scale to another. In place or as a copy.
  Pieces     splits it into pieces (one per group, or your own plan), shown in colour in
             the preview, laid out on the bed. In the plan: 'Everything left' makes the grey
             parts still showing one piece; open pieces can have their holes closed when
             printed; each piece can go to its own slicer (FDM one way, resin the other).
  3D print   print bed, nozzle, thin-wall warnings, lay flat, slicer.
  Repair     checks for cracks, holes, faces the wrong way, thin walls; mends them.
  Export     3D printing (STL, 3MF), other 3D programs (OBJ with colours, PLY), web, games
             and AR (GLB / glTF), CAD (DXF), electronics (VRML), laser cutting and drawings
             (DXF / SVG outlines), and a picture (PNG).

Scale + next can gather objects onto one bed and send them to the slicer together.
Scale & Print  click an object, see it on the print bed, add it, click the next - then send
             the bed to your printer. Coloured buttons pick the printer.

Ctrl+Alt+K opens the window. The quick converter bar along the top of the main window is
still there (turn it on or off on the Converter page).
"""

import os
import json
import math
import re
import time
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QGridLayout, QFormLayout, QDoubleSpinBox, QSpinBox,
    QComboBox, QLabel, QFrame, QDialog, QPushButton, QCheckBox, QLineEdit, QMessageBox,
    QTabWidget, QSplitter, QRadioButton, QButtonGroup, QGroupBox, QPlainTextEdit,
    QTableWidget, QTableWidgetItem, QScrollArea
)

PLUGIN_NAME = "3D Scale Studio"
VERSION = "1.54"           # 1.54: pieces are fitted round each other by their real shape, so they take fewer beds; move a piece to another bed (or a new one): right-click it on the bed, or pick it and press Move; 1.53: flat pieces from 3D Ladders & Stairs and 3D Lattice stay the way up they were made to print; 1.52: a ladder or other narrow open frame is laid on its flat side, not stood on its edge, and a piece already lying flat is left that way up; 1.51: an open frame (a stair's side, a scaffold panel) is laid on its flat side; 1.50: Easy print: a click picks just that piece, Ctrl+click adds or takes away; 1.49: right-click the pieces you've picked and make them one piece (a wall with its doors shut); 1.48: click a piece on the bed and press Take off (or Delete) to remove just that; 1.47: a timer on the button while it sends, and it can't be pressed twice; Easy print and Pieces up front, the rest under More; 1.46: a simple Easy print page: click the building, press Send (or Enter), or click just the bits you want first; 1.45: each printer and the laser has its own Send button in Plan the pieces, for one lot at a time, and the plan is kept for next time; 1.44: a roof slope and its tiles are picked together; Plan the pieces stays open when parts go to the laser, and you can work in 3D Laser Cut beside it; 1.43: one button on the Send step sends every part where it goes: the printers and the laser; 1.42: pick parts and click Laser cutter, as with a printer: they open in 3D Laser Cut and the rest still goes to your printers; 1.41: the cutting sheets button is on the Machine step too, as soon as you pick the laser; 1.40: Send all beds for Bambu Studio and OrcaSlicer too (experimental) - every piece opens in one window and A puts them on plates; 1.39: says what Send all beds will do in your slicer before you press it; 1.38: Send all beds sends more than nine to PrusaSlicer too - nine in one window (all it takes) and the rest in a second; 1.37: the Pieces list says when a piece is too big for the bed it is going on; 1.36: Back and Next for the beds with how many there are (pick any bed from the list), and Send this bed or Send all beds - PrusaSlicer 2.9 or later opens them all in one window, each on its own bed; "mostly up in the air" is only said of flat pieces, not a bridge standing on its piers; 1.35: copings are no longer laid on their ridge; Flatten bent pieces (Pieces page) - a roadway on a slope, or the walls and parapets of a bridge made in a true curve, printed flat and bent to fit; the Pieces list says when a piece is mostly up in the air; 1.34: Send this bed only works when your plan uses more than one printer too - it sends just the bed in the preview, then Next bed for the next one; 1.33: things joined into one piece that do not touch each other (the two end walls of a building) are all laid flat on the bed side by side - only one lay flat and the other hung in the air; 1.32: Start again and Forget plan on the Pieces page can be clicked again - the rows below lay over them, so nothing happened; when everything in the plan has been printed or left out, the page says so and how to bring it back; 1.31: CNC router is marked experimental until somebody has cut with it; 1.30: Plan the pieces asks what you're making it on - 3D printer, laser cutter or CNC router - with your tested materials, and sends the pieces to 3D Laser Cut as cutting sheets; 1.29: Send to printer in the main window marks the planned pieces printed too (when "Mark as printed when sent" is ticked in the plan); "not printed" now reads "left out this time", and a piece all printed shows "printed already"; the stand-on-its-base check measures the faces themselves (the bridge still went on its top); 1.28: with a plan that gives printers, Send doesn't stop to ask which slicer (pieces with no printer go on the first one); with "Mark as printed when sent" ticked, the pieces are marked after they're sent (marking them first left nothing to send - "there's nothing to save"); a part that stands on a proper base is never laid upside down on its top (a whole bridge went onto its deck); the printer step counts only the parts going; 1.27: from Don's feedback - when a print takes several beds only bed 1 opens in the slicer (with the folder of the other beds), instead of the slicer starting once for every bed; Plan pieces counts only what's going to the printer ("8 to print (83 parts left out)") instead of every part, and a plan that only picks what to print (nothing joined) is used - it was ignored, so all 91 parts went; Plan pieces has "Leave out Stone face walls" - every wall sent to the Stone face plugin (4.6 or later) is left out, so the rest print in one go; 1.26: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; 1.25: on a Mac the preview uses the plain drawing (the graphics-card one came out upside down there); 1.24: when a printer has too much for one bed, the preview shows its pieces a bed at a time (Next bed), as they are sent; 1.23: right-click a piece in Plan pieces - It prints fine - no warning: the open warning goes (kept with the plan); 1.22: the print pieces list no longer jumps back to the top when you give a piece a printer; 1.21: in Plan pieces, a piece you have given a printer shows in bold; 1.20: in Plan pieces, a hidden piece or part you click in the list shows in the picture (picked, in yellow); 1.19: the pieces and parts you hid in Plan pieces stay hidden - kept with the plan and in Save project; 1.18: Turn picture moved up beside the Look from buttons; 1.17: Plan pieces has Look from: Top, Bottom, Front, Back, Left, Right and 3D buttons over the picture; 1.16: with 'Lay each piece flat' ticked, the Pieces list gives each piece's size as it lies on the bed (a roof slope no longer shows its tilted size); 1.15: clicking a piece on the bed picks the right row in the Pieces list (and shows its own size); 1.14: the bed list shows that size too; 1.13: an object kept whole for a resin printer is laid flat as one (its chimney pots no longer float off)
ONE_PIECE = "one piece"       # a group with this in its name prints as one piece, whatever is inside it


PRINT_PIECE_KEY = "ed3d_print_piece"     # set by 3D Show / Hide: groups with the same name print as one piece


def _print_tag(g):
    """The print piece a group was joined into in Show / Hide's Groups tab ("" if none)."""
    ext = getattr(g, 'ext', None)
    if isinstance(ext, dict):
        t = ext.get(PRINT_PIECE_KEY)
        if isinstance(t, str) and t.strip():
            return t.strip()
    return ""


def _one_piece(g):
    """'Roof (one piece)', 'One Piece part2', 'one-piece chimney' - brackets and capitals don't matter."""
    nm = " ".join(str(getattr(g, 'name', '') or '').lower().replace("-", " ").replace("_", " ").split())
    return ONE_PIECE in nm
TOOLBAR_NAME = "ScaleConverterToolbar"
MM_PER_INCH = 25.4
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_scale_converter.json")

SCALES = [("OO / EM / P4  1:76.2", 76.2), ("1:80", 80.0), ("HO  1:87", 87.1), ("TT  1:120", 120.0),
          ("N (UK)  1:148", 148.0), ("N (Japan)  1:150", 150.0), ("N  1:160", 160.0),
          ("Z  1:220", 220.0), ("S  1:64", 64.0), ("O (UK)  1:43.5", 43.5), ("O (Europe)  1:45", 45.0),
          ("O (US)  1:48", 48.0), ("Gauge 1  1:32", 32.0), ("G  1:22.5", 22.5), ("Gauge 3  1:20.3", 20.3),
          ("1:12", 12.0), ("1:24", 24.0), ("1:50", 50.0), ("1:100", 100.0), ("1:200", 200.0),
          ("1:500", 500.0), ("1:1000", 1000.0), ("Custom", None)]

REAL_MAX_MM = 10000000.0                     # 10 km: the biggest real size the boxes take
REAL_MAX_FT = int(REAL_MAX_MM / MM_PER_INCH // 12) - 1   # leaves room for the inches

# (shown in the list, saved in settings)
REAL_UNITS = [("ft in", "ftin"), ("mm", "mm"), ("Both", "both")]
MODEL_UNITS = [("mm", "mm"), ("in", "in"), ("Both", "both")]

DEFAULTS = {'scale': 76.2, 'real_mm': 112.0, 'visible': True,
            'real_units': 'both', 'model_units': 'both', 'studio': {}}

# the model's own units: IngeTrazo keeps every model in metres
UNITS = [("Metres (m)", 1000.0, "m"), ("Centimetres (cm)", 10.0, "cm"), ("Millimetres (mm)", 1.0, "mm")]
# units sizes are shown and typed in: (label, mm in one)
SHOW_UNITS = [("mm", 1.0), ("cm", 10.0), ("m", 1000.0), ("in", MM_PER_INCH), ("ft", MM_PER_INCH * 12)]
PIVOTS = [("Bottom centre (stays on the ground)", "bottom"),
          ("Centre of the object", "centre"),
          ("Lowest corner", "corner"),
          ("World origin (0, 0, 0)", "origin")]
SCALE_MODES = [("To a model scale (1:76.2, 1:148 ...)", "scale"),
               ("By a percentage", "percent"),
               ("To a size I type", "size"),
               ("From one model scale to another", "rescale")]
SPLITS = [("One piece (everything selected together)", -1),
          ("Every group with faces (smallest pieces)", 0), ("Groups 1 level in", 1),
          ("Groups 2 levels in", 2), ("Groups 3 levels in", 3), ("Groups 4 levels in", 4)]
BEDS = [("Your own size", None),
        ("Small FDM  180 x 180 x 180", (180.0, 180.0, 180.0)),
        ("Medium FDM  220 x 220 x 250", (220.0, 220.0, 250.0)),
        ("Medium FDM  250 x 210 x 220", (250.0, 210.0, 220.0)),
        ("Large FDM  256 x 256 x 256", (256.0, 256.0, 256.0)),
        ("Extra large FDM  350 x 350 x 400", (350.0, 350.0, 400.0)),
        ("Small resin  130 x 80 x 160", (130.0, 80.0, 160.0)),
        ("Medium resin  220 x 125 x 250", (220.0, 125.0, 250.0))]
# file units: (label, mm in one unit)
FILE_UNITS = [("Millimetres", 1.0, "mm"), ("Centimetres", 10.0, "cm"), ("Metres", 1000.0, "m"),
              ("Inches", MM_PER_INCH, "in"), ("Tenths of an inch (electronics 3D models)", 2.54, "tenth")]
VIEWS = [("Seen from above (plan)", "top"), ("Seen from the front", "front"),
         ("Seen from the side", "side"), ("All three, side by side", "all")]

STUDIO_DEFAULTS = {
    'tab': 1, 'unit': 'm', 'show_unit': 'mm', 'mode': 'scale', 'scale': 76.2, 'percent': 50.0,
    'from_scale': 76.2, 'to_scale': 148.0, 'lock': True, 'pivot': 'bottom',
    'split': -1, 'gap': 5.0, 'lay_flat': True, 'unbend': True,
    'bed': True, 'bed_x': 220.0, 'bed_y': 220.0, 'bed_z': 250.0, 'bed_edge': 5.0, 'nozzle': 0.4, 'warn_thin': True,
    'slicer': '', 'slicers': [], 'open_after': False,
    'fix_clean': True, 'fix_cracks': True, 'fix_holes': True, 'hole_edges': 60, 'fix_winding': True,
    'purpose': 'print', 'format': '3mf', 'file_unit': 'mm', 'y_up': False, 'use_scale': True,
    'per_piece': True, 'layout': 'bed', 'colours': True, 'apply_fixes': True, 'view': 'top',
    'png_size': 2000, 'follow': True, 'preview': 'model', 'last_folder': '', 'show_preview': True, 'beside': True, 'next_how': 'slicer', 'print_folder': '',
    'pv_width': 320, 'printers': [], 'printer': '', 'kind': 'fdm', 'print_format': '3mf',
    'before_fit': None, 'project_folder': '', 'tab_name': '', 'split_sizes': [],
}

COPY_GAP = 0.1   # gap between original and copy, as a fraction of the original's width


# ---------------------------------------------------------------------------
# Sums (no Qt, so they can be checked on their own)
# ---------------------------------------------------------------------------
def ft_in_to_mm(ft, inch):
    return (ft * 12.0 + inch) * MM_PER_INCH


def mm_to_ft_in(mm):
    """(feet, inches) with inches under 12, rounded to 1/1000 in."""
    total = round(abs(mm) / MM_PER_INCH, 3)
    ft = int(total // 12)
    inch = round(total - ft * 12, 3)
    if inch >= 12.0:
        ft, inch = ft + 1, 0.0
    return ft, inch


def load_settings():
    s = dict(DEFAULTS)
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            s.update(json.load(f))
    except Exception:
        pass
    st = dict(STUDIO_DEFAULTS)
    if isinstance(s.get('studio'), dict):
        st.update({k: v for k, v in s['studio'].items() if k in STUDIO_DEFAULTS})
    s['studio'] = st
    return s


def save_settings(s):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f, indent=1)
    except Exception:
        pass


def update_settings(**changes):
    """Changes only the settings named, keeping all the others."""
    s = load_settings()
    s.update(changes)
    save_settings(s)



# ---------------------------------------------------------------------------
# Geometry: reading the selection, files for printing, mending, the piece pictures
# (the same as in 3D Print Scaler, so this file works on its own)
# ---------------------------------------------------------------------------
def vertex_to_vector3d(v):
    """Returns the vertex position as a QVector3D, or None if it can't be read."""
    if isinstance(v, QVector3D):
        return QVector3D(v.x(), v.y(), v.z())
    for get in (lambda: (v.x(), v.y(), v.z()),
                lambda: (v.x, v.y, v.z),
                lambda: (v[0], v[1], v[2]),
                lambda: (v.pos.x(), v.pos.y(), v.pos.z()),
                lambda: (v.position.x(), v.position.y(), v.position.z())):
        try:
            x, y, z = get()
            return QVector3D(float(x), float(y), float(z))
        except Exception:
            pass
    return None


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))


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


def _is_group(e):
    return (not _is_face(e)) and getattr(e, 'mesh', None) is not None


def _meshes_of(e, out, seen):
    """Collect the meshes of a group, including nested groups."""
    m = getattr(e, 'mesh', None)
    if m is not None and id(m) not in seen:
        seen.add(id(m))
        out.append(m)
    for ch in _items(getattr(e, 'groups', None)) + _items(getattr(e, 'children', None)):
        if getattr(ch, 'mesh', None) is not None:
            _meshes_of(ch, out, seen)


def _face_vertices(f):
    vs = list(_items(getattr(f, 'vertices', None)))
    for hole in _items(getattr(f, 'holes', None)):
        vs.extend(_items(hole))
    return vs


def collect(entities):
    """Returns (unique vertices, unique faces, meshes touched) for the selection.
    Vertices whose position can't be read are left out."""
    verts, faces, meshes = [], [], []
    vseen, fseen, mseen = set(), set(), set()

    def add_v(v):
        if id(v) not in vseen:
            vseen.add(id(v))
            if vertex_to_vector3d(v) is not None:
                verts.append(v)

    def add_f(f):
        if id(f) in fseen:
            return
        fseen.add(id(f))
        faces.append(f)
        for v in _face_vertices(f):
            add_v(v)

    for e in entities:
        if _is_group(e):
            ms = []
            _meshes_of(e, ms, mseen)
            for m in ms:
                meshes.append(m)
                for v in _items(getattr(m, 'vertices', None)):
                    add_v(v)
                for f in _items(getattr(m, 'faces', None)):
                    add_f(f)
        elif _is_face(e):
            add_f(e)
        else:
            vs = [getattr(e, a) for a in ('v1', 'v2', 'a', 'b', 'start', 'end')
                  if getattr(e, a, None) is not None]
            vs += _items(getattr(e, 'vertices', None))
            if vs:
                for v in vs:
                    add_v(v)
            else:
                add_v(e)
    return verts, faces, meshes


def world_loops(entities):
    """The selection's faces in world space, as [(outer [QVector3D], [holes], face)]: component
    instances and moved groups come through their placement (as IngeTrazo's own STL export
    does), so a copy or an STL comes out where - and the way round - the object really is."""
    out = []
    seen = set()
    try:
        from core.group import world_mesh
    except Exception:
        world_mesh = None

    def pos(v):
        return vertex_to_vector3d(v)

    def add(f):
        if id(f) in seen:
            return
        seen.add(id(f))
        outer = [pos(v) for v in _items(getattr(f, 'vertices', None))]
        if len(outer) < 3 or any(q is None for q in outer):
            return
        holes = []
        for h in _items(getattr(f, 'holes', None)):
            hl = [pos(v) for v in _items(h)]
            if len(hl) >= 3 and all(q is not None for q in hl):
                holes.append(hl)
        out.append((outer, holes, f))
    for e in entities:
        if _is_group(e):
            m = None
            if world_mesh is not None:
                try:
                    m = world_mesh(e)
                except Exception:
                    m = None
            if m is None:
                ms = []
                _meshes_of(e, ms, set())
                for m_ in ms:
                    for f in _items(getattr(m_, 'faces', None)):
                        add(f)
            else:
                for f in _items(getattr(m, 'faces', None)):
                    add(f)
        elif _is_face(e):
            add(e)
    return out


def loops_bounds(loops):
    pts = [q for o, hs, _ in loops for q in o]
    lo = QVector3D(min(q.x() for q in pts), min(q.y() for q in pts), min(q.z() for q in pts))
    hi = QVector3D(max(q.x() for q in pts), max(q.y() for q in pts), max(q.z() for q in pts))
    return lo, hi


class SendClock:
    """1.47: while something's being sent, the button that was pressed turns amber and counts the seconds, and can't be
    pressed again; then it's green for a moment while the slicer opens. One at a time."""
    live = None             # the one running now
    HOLD = 8                # seconds the button stays off after sending, while the slicer opens
    held = {}               # id(button): the clock looking after it

    def __init__(self, button, say, word, done, hold=None):
        import time
        self.now = time.monotonic
        self.b, self.say, self.word, self.done = button, say, word, done
        self.hold = SendClock.HOLD if hold is None else min(hold, SendClock.HOLD)
        old = SendClock.held.get(id(button)) if button is not None else None
        if old is not None:
            old.release()
        self.t0 = self.last = self.now()
        self.tris, self.busy, self.timer = {}, False, None
        if button is not None:
            self.was = [button.text(), button.isEnabled(), button.styleSheet()]
            button.setMinimumWidth(max(button.minimumWidth(), button.width()))
            SendClock.held[id(button)] = self
            button.setEnabled(False)
        SendClock.live = self
        self.show()

    def look(self, text, col):
        if self.b is not None:
            try:
                self.b.setStyleSheet("QPushButton,QPushButton:disabled{background:%s;color:white;font-weight:bold;font-size:11pt;padding:8px 14px;"
                                     "border-radius:5px}" % col)
                self.b.setText(text)
            except RuntimeError:
                self.b = None

    def show(self):
        from PySide6.QtCore import QEventLoop
        from PySide6.QtWidgets import QApplication
        self.busy = True
        try:
            n = int(self.now() - self.t0)
            self.look("\u23f3 %s... %d s" % (self.word, n), "#d98200")
            self.say("\u23f3 %s... %d second%s. Big models take a little while - no need to press again." % (self.word, n, "" if n == 1 else "s"))
            QApplication.processEvents(QEventLoop.ProcessEventsFlag.ExcludeUserInputEvents)
        finally:
            self.busy = False
            self.last = self.now()

    def finish(self, ok):
        from PySide6.QtCore import QTimer
        SendClock.live = None
        self.tris = {}
        if self.b is None:
            return
        n = max(1, int(round(self.now() - self.t0)))
        self.look(("\u2714 Sent in %d s - %s" % (n, self.done)) if ok else "Not sent - see the note", "#2e8b57" if ok else "#b0452c")
        if self.b is None:
            return
        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.release)
        self.timer.start(int(1000 * (self.hold if ok else min(2, self.hold))))

    def release(self):
        if self.timer is not None:
            self.timer.stop()
        if self.b is None:
            return
        SendClock.held.pop(id(self.b), None)
        try:
            self.b.setStyleSheet(self.was[2])
            self.b.setText(self.was[0])
            self.b.setEnabled(self.was[1])
        except RuntimeError:
            pass
        self.b = None


def send_tick():
    c = SendClock.live
    if c is not None and not c.busy and c.now() - c.last > 0.3:
        c.show()


def set_button(b, text=None, on=None):
    """A button's words and whether it works - kept for afterwards if it's busy showing that something's being sent."""
    c = SendClock.held.get(id(b))
    if c is not None and c.b is b:
        c.was = [c.was[0] if text is None else text, c.was[1] if on is None else on, c.was[2]]
        return
    if text is not None:
        b.setText(text)
    if on is not None:
        b.setEnabled(on)


def timed(name, word="Sending", done="your slicer is opening", hold=None):
    """Puts the clock on a sending job: name is the button it's on when nothing says which was pressed."""
    from functools import wraps

    def wrap(fn):
        @wraps(fn)
        def job(self, *a, **k):
            b, self._press = getattr(self, '_press', None), None
            if SendClock.live is not None or k.get('save_as') or (fn.__name__ == 'send_to_slicer' and a and a[0]):
                return fn(self, *a, **k)
            if b is None:
                b = a[0] if a and isinstance(a[0], QPushButton) else getattr(self, name, None)
            before = self._last
            c = SendClock(b, self.sending_note, word, done, hold)
            ok = False
            try:
                ok = fn(self, *a, **k)
                return ok
            finally:
                c.finish(bool(ok))
                if self.lbl_report.text().startswith("\u23f3"):
                    self.lbl_report.setText(self._last)
                    self.lbl_report.setVisible(bool(self._last) and self._last != before)
        return job
    return wrap


def face_triangles(face):
    c = SendClock.live
    if c is None:
        return _face_triangles(face)
    send_tick()
    got = c.tris.get(id(face))                      # each face is only worked out once in a sending
    if got is None:
        got = c.tris[id(face)] = (face, _face_triangles(face))
    return got[1]


def _face_triangles(face):
    """A face's triangles (world space), as IngeTrazo's own STL export makes them."""
    try:
        from formats.meshexport import export_triangles
        return list(export_triangles(face))
    except Exception:
        pass
    try:
        return list(face.triangulate())
    except Exception:
        return []


def write_stl(path, tris, name="scaled"):
    """A binary STL: tris = [((x, y, z), (x, y, z), (x, y, z))] in mm."""
    import struct
    with open(path, "wb") as fh:
        head = ("IngeTrazo %s - %s" % (PLUGIN_NAME, name)).encode("ascii", "replace")[:80]
        fh.write(head + b" " * (80 - len(head)))
        fh.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            L = (nx * nx + ny * ny + nz * nz) ** 0.5 or 1.0
            fh.write(struct.pack("<12fH", nx / L, ny / L, nz / L, *a, *b, *c, 0))


def weld(tris, decimals=6):
    """Shared corners for formats that list vertices once (3MF, OBJ, PLY): (points, triangles
    as index triples). Points are welded only where they are the same to a millionth of a mm, so
    nothing small is merged."""
    pts, idx, out = [], {}, []
    for t in tris:
        tri = []
        for c in t:
            k = (round(c[0], decimals), round(c[1], decimals), round(c[2], decimals))
            if k not in idx:
                idx[k] = len(pts)
                pts.append(c)
            tri.append(idx[k])
        if len(set(tri)) == 3:
            out.append(tuple(tri))
    return pts, out


def write_stl_ascii(path, tris, name="scaled"):
    with open(path, "w", encoding="ascii", errors="replace") as fh:
        fh.write("solid %s\n" % name.replace(" ", "_"))
        for a, b, c in tris:
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            L = (nx * nx + ny * ny + nz * nz) ** 0.5 or 1.0
            fh.write(" facet normal %.6e %.6e %.6e\n  outer loop\n" % (nx / L, ny / L, nz / L))
            for q in (a, b, c):
                fh.write("   vertex %.9g %.9g %.9g\n" % q)
            fh.write("  endloop\n endfacet\n")
        fh.write("endsolid %s\n" % name.replace(" ", "_"))


def write_obj(path, tris, name="scaled"):
    pts, faces = weld(tris)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# %s - %s (millimetres)\n" % (PLUGIN_NAME, name))
        fh.write("o %s\n" % name.replace(" ", "_"))
        for q in pts:
            fh.write("v %.9g %.9g %.9g\n" % q)
        for a, b, c in faces:
            fh.write("f %d %d %d\n" % (a + 1, b + 1, c + 1))


def write_ply(path, tris, name="scaled"):
    import struct
    pts, faces = weld(tris)
    with open(path, "wb") as fh:
        fh.write(("ply\nformat binary_little_endian 1.0\ncomment %s - %s (millimetres)\n"
                  "element vertex %d\nproperty float x\nproperty float y\nproperty float z\n"
                  "element face %d\nproperty list uchar int vertex_indices\nend_header\n"
                  % (PLUGIN_NAME, name, len(pts), len(faces))).encode("ascii", "replace"))
        for q in pts:
            fh.write(struct.pack("<3f", *q))
        for f in faces:
            fh.write(struct.pack("<B3i", 3, *f))


def write_3mf(path, tris, name="scaled"):
    """A 3MF (what most slicers like best): one object, units millimetres."""
    import zipfile
    from xml.sax.saxutils import escape
    pts, faces = weld(tris)
    vs = "".join('<vertex x="%.9g" y="%.9g" z="%.9g"/>' % q for q in pts)
    ts = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % f for f in faces)
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             '<metadata name="Application">IngeTrazo %s</metadata>'
             '<resources><object id="1" name="%s" type="model"><mesh><vertices>%s</vertices>'
             '<triangles>%s</triangles></mesh></object></resources>'
             '<build><item objectid="1"/></build></model>' % (escape(PLUGIN_NAME), escape(name), vs, ts))
    types = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
             '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)


def write_3mf_parts(path, parts, ghosts=()):
    """A 3MF with each part a separate object (they open as separate items in the slicer).
    parts = [(name, tris)] in mm, already laid out on the bed. ghosts: names of parts marked not to print."""
    import zipfile
    from xml.sax.saxutils import escape
    objs, items = [], []
    for i, (name, tris) in enumerate(parts):
        pts, faces = weld(tris)
        # each object is stored round its own centre and put in its place by the build item's
        # transform - the way slicers expect, so they keep the layout (and the gaps) as made
        cx = (min(q[0] for q in pts) + max(q[0] for q in pts)) / 2.0
        cy = (min(q[1] for q in pts) + max(q[1] for q in pts)) / 2.0
        cz = min(q[2] for q in pts)
        vs = "".join('<vertex x="%.9g" y="%.9g" z="%.9g"/>' % (q[0] - cx, q[1] - cy, q[2] - cz) for q in pts)
        ts = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % f for f in faces)
        objs.append('<object id="%d" name="%s" type="model"><mesh><vertices>%s</vertices>'
                    '<triangles>%s</triangles></mesh></object>' % (i + 1, escape(name), vs, ts))
        items.append('<item objectid="%d" transform="1 0 0 0 1 0 0 0 1 %.9g %.9g %.9g"%s/>' % (
            i + 1, cx, cy, cz, ' printable="0"' if name in ghosts else ''))
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
             '<metadata name="Application">IngeTrazo %s</metadata>'
             '<resources>%s</resources><build>%s</build></model>' % (escape(PLUGIN_NAME), "".join(objs),
                                                                     "".join(items)))
    types = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
             '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)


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


BENDS_KEY = "ed3d_bends"           # on a bent piece from 3D Bridges & Arches: the lines across where it turns


class BentTri(tuple):
    """A triangle of a bent piece that also knows where it goes with the piece straightened out (.flat)."""
    flat = None


def _straightener(g):
    """For a wall or parapet bent round a curve (it says how, on its group): points -> the same points with it
    straightened out, so it can be printed lying flat. None for anything else."""
    ext = getattr(g, 'ext', None)
    b = ext.get(BENDS_KEY) if isinstance(ext, dict) else None
    if not isinstance(b, dict) or b.get('kind') != 'wall':
        return None
    try:
        import numpy as np
        ln = np.asarray(b['lines'], dtype=float)
        A, B = ln[:, :2], ln[:, 2:]
        if len(A) < 3:
            return None
        e = float(b.get('edge', 0.02))
        e = 1.0 - e if b.get('at') else e
        along = A + (B - A) * e                       # the line everything is measured along
        d = np.linalg.norm(along[1:] - along[:-1], axis=1)
        S = np.concatenate([[0.0], np.cumsum(d)])
        u = A[1:] - A[:-1]
        u = u / np.maximum(np.linalg.norm(u, axis=1), 1e-12)[:, None]
        nr = np.stack([-u[:, 1], u[:, 0]], axis=1)
        wide = ((B[:-1] - A[:-1]) * nr).sum(axis=1)
        W = float(np.median(np.abs(wide)))
    except Exception:
        return None

    def fn(P):
        P = np.asarray(P, dtype=float)
        best = None
        for i in range(len(u)):
            y = ((P[:, :2] - A[i]) @ nr[i]) / wide[i]              # how far across: 0 the front, 1 the back
            p0 = A[i] + (B[i] - A[i]) * y[:, None]
            p1 = A[i + 1] + (B[i + 1] - A[i + 1]) * y[:, None]
            t = ((P[:, :2] - p0) @ u[i]) / np.maximum(((p1 - p0) @ u[i]), 1e-12)
            off = np.maximum(np.maximum(-t, t - 1.0), 0.0) * d[i] + np.maximum(np.maximum(-y - 0.5, y - 1.5), 0.0) * W
            x = S[i] + t * d[i]
            if best is None:
                best = [off, x, y * W]
            else:
                k = off < best[0] - 1e-9
                for q, val in zip(best, (off, x, y * W)):
                    q[k] = val[k]
        if float(best[0].max()) > W:
            return None                                # it's been moved or changed since: leave it as it is
        return np.stack([best[1], best[2], P[:, 2]], axis=1)
    return fn


LAID_KEY = "ed3d_laid"              # on a piece the plugin that made it has already laid the right way up to print
STAY_UP = [False]


class LaidTri(tuple):
    """A triangle of a piece that's already lying the way it should print."""


def same_way_up(was, now):
    """A mended piece that was laid ready to print is still laid ready to print."""
    if was and now is not was and all(isinstance(t, LaidTri) for t in was):
        return [LaidTri(t) for t in now]
    return now


def _still_laid(g, m):
    """True if the piece says it's laid out ready, and it hasn't been tipped over since."""
    ext = getattr(g, 'ext', None)
    if not isinstance(ext, dict) or not ext.get(LAID_KEY):
        return False
    if m is None:
        return True
    a, b = m.map(QVector3D(0.0, 0.0, 0.0)), m.map(QVector3D(0.0, 0.0, 1.0))
    d = b - a
    return d.z() > 0.9999 * d.length() > 0.0


def _tris_of(faces, m=None, g=None):
    out = _tris_of_(faces, m, g)
    return [LaidTri(t) for t in out] if g is not None and _still_laid(g, m) else out


def _tris_of_(faces, m=None, g=None):
    fn = _straightener(g) if g is not None else None
    if fn is not None:
        try:
            raw = _tris_of_(faces, None)
            flat = fn([p for t in raw for p in t])
            if flat is not None:
                out = []
                put = (lambda p: p) if m is None else (lambda p: (lambda q: (q.x(), q.y(), q.z()))(m.map(QVector3D(*p))))
                for i, t in enumerate(raw):
                    bt = BentTri(put(p) for p in t)
                    bt.flat = tuple(put(tuple(float(c) for c in flat[3 * i + j])) for j in range(3))
                    out.append(bt)
                return out
        except Exception:
            import traceback
            traceback.print_exc()
    tris = []
    for f in faces:
        for t in face_triangles(f):
            q = [vertex_to_vector3d(v) if not isinstance(v, QVector3D) else v for v in t]
            if any(x is None for x in q):
                continue
            if m is not None:
                q = [m.map(x) for x in q]
            tris.append(tuple((x.x(), x.y(), x.z()) for x in q))
    return tris


def _piece_groups(e, depth):
    """The groups under a selected group e that each make one piece: [(group, [(group, matrix)])],
    the second list being every group (with its world placement) whose faces go into that piece.
    depth 0: every group with faces of its own is a piece. depth n: each group n levels in is a
    piece with everything inside it (so a group you made, holding several, prints as one); a
    group with faces nearer the top than that is a piece of its own."""
    place = {}
    for g, m in _placements(e):
        place.setdefault(id(g), m)
    out = []

    def faces_of(g):
        return _items(getattr(getattr(g, 'mesh', None), 'faces', None))

    def subtree(g, acc, lvl=0):
        acc.append((g, place.get(id(g), getattr(g, 'xform', None))))
        if lvl < 12:
            for c in _kids(g):
                subtree(c, acc, lvl + 1)
        return acc

    def walk(g, lvl):
        kids = _kids(g)
        if (depth and lvl >= depth) or _one_piece(g) or _print_tag(g):
            out.append((g, subtree(g, [])))
            return
        if faces_of(g):
            out.append((g, [(g, place.get(id(g), getattr(g, 'xform', None)))]))
        if lvl < 12:
            for c in kids:
                walk(c, lvl + 1)
    walk(e, 0)
    return out


FLAT_KEY = "ed3d_flat_kit"          # on things built up by 3D Ladders & Stairs and 3D Lattice: how to make their flat pieces
FLAT_KITS = [True]                  # False: take them as they stand
_KIT_CACHE = {}


def _plugin_with(name, func):
    """One of the other plugins, if it's here and has what's needed, else None."""
    import sys as _sys
    import importlib.util as _iu
    for nm, mod in list(_sys.modules.items()):
        try:
            if nm.split(".")[-1] == name and hasattr(mod, func):
                return mod
        except Exception:
            pass
    pth = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py")
    if not re.match(r"ed3d_[a-z_]+$", name) or not os.path.exists(pth):
        return None
    nm = (__name__.rsplit(".", 1)[0] + "." if "." in __name__ else "") + name
    if nm in _sys.modules:
        return None                         # it's here, but too old
    try:
        sp = _iu.spec_from_file_location(nm, pth)
        mod = _iu.module_from_spec(sp)
        _sys.modules[nm] = mod
        sp.loader.exec_module(mod)
        return mod if hasattr(mod, func) else None
    except Exception:
        _sys.modules.pop(nm, None)
        return None


def flat_kit_of(e):
    """1.52: the flat pieces of a ladder, stair or lattice that's been built up (a group that isn't in the model), where it
    stands and at its size. None if it hasn't any, or it's been changed since it was made."""
    ext = getattr(e, 'ext', None)
    spec = ext.get(FLAT_KEY) if isinstance(ext, dict) else None
    if not FLAT_KITS[0] or not isinstance(spec, dict):
        return None
    try:
        mod = _plugin_with(str(spec.get('maker')), 'flat_kit')
        if mod is None:
            return None
        n, rms, far = mod.flat_measure([e])
        if n != spec['faces'] or not rms:
            return None                     # something's been added or cut away: print what's there
        k = rms / spec['rms']
        if abs(far / spec['far'] - k) > 0.01 * k:
            return None                     # stretched one way
        key = (spec['maker'], spec['v'], round(k, 5))
        if key not in _KIT_CACHE:
            if len(_KIT_CACHE) > 12:
                _KIT_CACHE.clear()
            g = mod.flat_kit(spec)
            if g is not None and abs(k - 1.0) > 1e-4:
                from PySide6.QtGui import QMatrix4x4
                m = QMatrix4x4()
                m.scale(k)
                g.xform = m if getattr(g, 'xform', None) is None else m * g.xform
            _KIT_CACHE[key] = g
        return _KIT_CACHE[key]
    except Exception:
        import traceback
        traceback.print_exc()
        return None


def with_flat_kits(entities):
    return [e if _is_face(e) else (flat_kit_of(e) or e) for e in entities]


def split_parts(entities, depth=0):
    """The selection as separate parts: [(name, [triangles in world metres])]. With depth 0
    every group that has faces of its own is a part (a canopy gives a part per column, bracket,
    valance ...); with depth n, each group n levels in is one part with all that's inside it.
    Faces picked on their own make one part."""
    parts, loose, names = [], [], {}
    for e in with_flat_kits(entities):
        if _is_face(e):
            loose.append(e)
            continue
        for g, members in _piece_groups(e, depth):
            tris = []
            for h, m in members:
                tris += _tris_of(_items(getattr(getattr(h, 'mesh', None), 'faces', None)), m, h)
            if not tris:
                continue
            tag = _print_tag(g)
            if tag:
                # joined in Show / Hide: every group with this name is one piece
                for i_, (n_, t_) in enumerate(parts):
                    if n_ == tag:
                        parts[i_] = (n_, t_ + tris)
                        break
                else:
                    parts.append((tag, tris))
                continue
            nm = str(getattr(g, 'name', '') or "Part")
            names[nm] = names.get(nm, 0) + 1
            parts.append((nm if names[nm] == 1 else "%s (%d)" % (nm, names[nm]), tris))
    if loose:
        tris = _tris_of(loose)
        if tris:
            parts.append(("Selected faces", tris))
    return parts


def count_parts(entities, depth=0):
    """How many parts 'Each group as a separate part' would make (cheap: no triangles)."""
    n, loose, tags = 0, False, set()
    for e in with_flat_kits(entities):
        if _is_face(e):
            loose = True
            continue
        for g, members in _piece_groups(e, depth):
            if any(_items(getattr(getattr(h, 'mesh', None), 'faces', None)) for h, _m in members):
                tag = _print_tag(g)
                if tag:
                    tags.add(tag)
                else:
                    n += 1
    return n + len(tags) + (1 if loose else 0)


def _turn_to_down(n):
    """The rotation (3x3) that turns direction n to point straight down."""
    import math
    tx, ty, tz = 0.0, 0.0, -1.0
    ax, ay, az = n[1] * tz - n[2] * ty, n[2] * tx - n[0] * tz, n[0] * ty - n[1] * tx
    s = math.sqrt(ax * ax + ay * ay + az * az)
    cth = n[0] * tx + n[1] * ty + n[2] * tz
    if s < 1e-9:
        if cth > 0:
            return ((1, 0, 0), (0, 1, 0), (0, 0, 1))
        return ((1, 0, 0), (0, -1, 0), (0, 0, -1))      # facing straight up: over on its back
    ax, ay, az = ax / s, ay / s, az / s
    C = 1 - cth
    return ((cth + ax * ax * C, ax * ay * C - az * s, ax * az * C + ay * s),
            (ay * ax * C + az * s, cth + ay * ay * C, ay * az * C - ax * s),
            (az * ax * C - ay * s, az * ay * C + ax * s, cth + az * az * C))


# ---- 1.5: work that doesn't change with the scale is done once and remembered, so changing the
# scale with a big model (a brick building, thousands of bricks) doesn't bog the preview down.
_TURN_CACHE = {}       # which way up each piece lies (the same at any scale)
_EDGE_CACHE = {}       # which edges are fold lines in the preview (the same at any scale or place)
_SIZE_CACHE = {}
_FLAT_SIZE_CACHE = {}         # the size of a piece laid flat, at a scale


def _shape_key(tris, with_dir=True):
    """A quick finger-print of a piece that stays the same when it's scaled up or down evenly or
    moved (and, without with_dir, turned): its triangle count and the shapes of a spread of its
    triangles. Two pieces with the same finger-print are the same shape, so what was worked out
    for one is right for the other."""
    import math
    n = len(tris)
    if not n:
        return (0,)
    step = max(1, n // 48)
    bits = [n]
    for i in list(range(0, n, step))[:60] + [n - 1]:
        try:
            a, b, c = tris[i]
            ab = math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)
            ac = math.sqrt((c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2 + (c[2] - a[2]) ** 2)
            bc = math.sqrt((c[0] - b[0]) ** 2 + (c[1] - b[1]) ** 2 + (c[2] - b[2]) ** 2)
            if ac < 1e-15 or bc < 1e-15:
                bits.append(None)
                continue
            bits.append((round(ab / ac, 5), round(bc / ac, 5)))
            if with_dir and ab > 1e-15:
                bits.append((round((b[0] - a[0]) / ab, 4), round((b[1] - a[1]) / ab, 4),
                             round((b[2] - a[2]) / ab, 4)))
        except Exception:
            bits.append(None)
    return tuple(bits)


def _remember(cache, key, value, most=600):
    if len(cache) >= most:
        cache.clear()
    cache[key] = value
    return value


def lay_flat(tris):
    """lay_flat_raw, remembered: the same piece at another scale turns the same way, at once."""
    send_tick()
    if len(tris) < 200:
        return lay_flat_raw(tris)
    key = _shape_key(tris, with_dir=True)
    turn = _TURN_CACHE.get(key)
    if turn is None:
        turn = _remember(_TURN_CACHE, key, lay_flat_turn(tris))
    return apply_flat_turn(tris, turn)


def _apart(tris, tol):
    """1.33: the triangles in lots with clear air between them (more than tol mm along x, y or z):
    lists of indexes. Bits that touch, or nearly, are always in the same lot."""
    import numpy as np
    a = np.asarray(tris, dtype=float).reshape(-1, 3, 3)
    lo, hi = a.min(axis=1), a.max(axis=1)
    todo, done = [np.arange(len(a))], []
    while todo:
        ix = todo.pop()
        for ax in (2, 0, 1):
            o = ix[np.argsort(lo[ix, ax], kind='stable')]
            top = np.maximum.accumulate(hi[o, ax])
            cut = np.nonzero(lo[o[1:], ax] - top[:-1] > tol)[0] + 1
            if len(cut):
                todo.extend(np.split(o, cut))
                break
        else:
            done.append(ix)
        if len(done) + len(todo) > 400:
            return [list(range(len(a)))]
    return [[int(i) for i in d] for d in done]


def _right_way_up(flat):
    """1.35: a thin piece lying on its ridge (a coping laid upside down) turned over on to its flat side."""
    try:
        if len(flat) < 4 or bed_contact(flat) > 0.3:
            return flat
        over = [tuple((p[0], -p[1], -p[2]) for p in t) for t in flat]
        if bed_contact(over) < 0.6:
            return flat
        lo = min(p[2] for t in flat for p in t)
        up = min(p[2] for t in over for p in t)
        my = min(p[1] for t in flat for p in t) - min(p[1] for t in over for p in t)
        return [tuple((p[0], p[1] + my, p[2] - up + lo) for p in t) for t in over]
    except Exception:
        return flat


def lay_piece(tris, tol=1.0, gap=3.0):
    """1.33: lay_flat, for one piece of a plan. Things joined into a piece that don't touch each other
    (the two end walls of a building) keep their distance, so with one flat on the bed the other
    hung in the air: anything left in the air is laid flat too, beside the rest. tris in printed mm."""
    send_tick()
    if tris and all(isinstance(t, LaidTri) for t in tris):
        STAY_UP[0] = True
        try:
            return [LaidTri(t) for t in lay_flat_raw(tris)]
        finally:
            STAY_UP[0] = False
    tris, _bent = unbend(tris)
    flat = _right_way_up(lay_flat(tris))
    if len(flat) < 2:
        return flat
    try:
        base = min(p[2] for t in flat for p in t)
        lots = _apart(flat, tol)
        up = [ix for ix in lots if min(p[2] for i in ix for p in flat[i]) > base + tol]
        if up and len(up) < len(lots):
            # 1.49: a door in its opening isn't hanging in the air: what sits within a wall lying down stays where it is
            hi_ = set(i for ix in up for i in ix)
            q_ = [p for i, t in enumerate(flat) if i not in hi_ for p in t]
            lo_, tp_ = [min(p[k] for p in q_) for k in range(3)], [max(p[k] for p in q_) for k in range(3)]
            if tp_[2] - lo_[2] < 0.35 * max(tp_[0] - lo_[0], tp_[1] - lo_[1]):
                def within(ix):
                    w_ = [p for i in ix for p in flat[i]]
                    mid = [(min(p[k] for p in w_) + max(p[k] for p in w_)) / 2.0 for k in (0, 1)]
                    return lo_[0] < mid[0] < tp_[0] and lo_[1] < mid[1] < tp_[1] and min(p[2] for p in w_) < tp_[2] + tol
                up = [ix for ix in up if not within(ix)]
                if not up:
                    return flat
        if len(lots) < 2 or len(lots) > 60 and not up or len(up) > 60:
            return flat
        if not up or len(up) == len(lots):
            # all on the bed, but maybe stood on edge together (two walls facing each other): lay the
            # biggest flat and the rest beside it, if that's a lot lower
            lots.sort(key=lambda ix: -len(ix))
            sz = [tris_size([flat[i] for i in ix]) for ix in lots]
            k = max(range(len(lots)), key=lambda j: sz[j][0] * sz[j][1] + sz[j][1] * sz[j][2] + sz[j][0] * sz[j][2])
            low = max(tris_size(lay_flat([flat[i] for i in ix]))[2] for ix in lots)
            if low > 0.6 * tris_size(flat)[2]:
                return flat
            first = lots.pop(k)
            flat = list(flat)
            tr = lay_flat([flat[i] for i in first])
            for i, t in zip(first, tr):
                flat[i] = t
            base = min(p[2] for t in tr for p in t)
            up = lots
        out = list(flat)
        high = set(i for ix in up for i in ix)
        pts = [p for i, t in enumerate(flat) if i not in high for p in t]
        x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
        y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
        laid = []
        for ix in up:
            tr = lay_flat([flat[i] for i in ix])
            q = [p for t in tr for p in t]
            mn = [min(p[k] for p in q) for k in range(3)]
            mx = [max(p[k] for p in q) for k in range(3)]
            laid.append((mx[1] - mn[1], ix, tr, mn, mx))
        laid.sort(key=lambda l: -l[0])
        wide = max([x1 - x0] + [l[4][0] - l[3][0] for l in laid])
        # in rows behind what's on the bed already
        x, y, deep = x0, y1 + gap, 0.0
        for d, ix, tr, mn, mx in laid:
            w = mx[0] - mn[0]
            if x > x0 and x + w > x0 + wide + 1e-6:
                x, y, deep = x0, y + deep + gap, 0.0
            dx, dy, dz = x - mn[0], y - mn[1], base - mn[2]
            for i, t in zip(ix, tr):
                out[i] = tuple((p[0] + dx, p[1] + dy, p[2] + dz) for p in t)
            x += w + gap
            deep = max(deep, d)
        return out
    except Exception:
        import traceback
        traceback.print_exc()
        return flat


def apply_flat_turn(tris, turn):
    if not turn:
        return tris
    R, ang = turn
    ca, sa = math.cos(ang), math.sin(ang)
    out = []
    for t in tris:
        q = []
        for p in t:
            x = R[0][0] * p[0] + R[0][1] * p[1] + R[0][2] * p[2]
            y = R[1][0] * p[0] + R[1][1] * p[1] + R[1][2] * p[2]
            z = R[2][0] * p[0] + R[2][1] * p[1] + R[2][2] * p[2]
            q.append((x * ca - y * sa, x * sa + y * ca, z))
        out.append(tuple(q))
    return out


def lay_flat_raw(tris):
    return apply_flat_turn(tris, lay_flat_turn(tris))


def _round_area(ps):
    """The area inside a string pulled tight round some points (x, y)."""
    ps = sorted(set((round(x, 3), round(y, 3)) for x, y in ps))
    if len(ps) < 3:
        return 0.0
    hull = []
    for way in (ps, ps[::-1]):
        h = []
        for p in way:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        hull += h[:-1]
    return abs(sum(hull[i - 1][0] * hull[i][1] - hull[i][0] * hull[i - 1][1] for i in range(len(hull)))) / 2.0


def lay_flat_turn(tris):
    """Turns a part to print: on its biggest flat face if that face really carries it (a sheet's
    flat back, a panel, a column's square cap), otherwise - a thin wavy tin sheet, say - on its
    thinnest side, so it lies flat rather than standing on an edge. Then spins it round so it
    takes up the least room, long side along X. tris in mm."""
    import math
    pts = list({p for t in tris for p in t})
    if len(pts) < 3:
        return None
    sample = pts if len(pts) <= 6000 else pts[::max(1, len(pts) // 6000)]
    planes, dirs = {}, {}
    for a, b, c in tris:
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        L = math.sqrt(nx * nx + ny * ny + nz * nz)
        if L < 1e-12:
            continue
        nx, ny, nz = nx / L, ny / L, nz / L
        d = nx * a[0] + ny * a[1] + nz * a[2]
        key = (round(nx, 3), round(ny, 3), round(nz, 3), round(d, 2))
        e = planes.setdefault(key, [0.0, (nx, ny, nz), d])
        e[0] += L / 2.0
        dk = (round(nx, 2), round(ny, 2), round(nz, 2))
        f = dirs.setdefault(dk, [0.0, (nx, ny, nz)])
        f[0] += L / 2.0
    if not planes:
        return None

    def frame(n):
        u = (0.0, -n[2], n[1]) if abs(n[0]) < 0.9 else (-n[2], 0.0, n[0])
        L = math.sqrt(u[0] ** 2 + u[1] ** 2 + u[2] ** 2)
        u = (u[0] / L, u[1] / L, u[2] / L)
        w = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
        return u, w

    def dots(n):
        return [n[0] * p[0] + n[1] * p[1] + n[2] * p[2] for p in sample]

    def footprint(n):
        u, w = frame(n)
        a_, b_ = dots(u), dots(w)
        return (max(a_) - min(a_)) * (max(b_) - min(b_))
    chosen = None

    def ext(n):
        ds = dots(n)
        return max(ds) - min(ds)
    # 0. a thin plate (a sheet, a valance, a strip) always lies down on its thinnest side
    # ways to try: the faces' own directions, the three axes, and each direction averaged with
    # its neighbours (a wavy sheet's facets lean both ways; their average is the sheet's own)
    tops = sorted(dirs.values(), key=lambda e: -e[0])[:60]
    cands = [e[1] for e in tops] + [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)]
    for _a, n0 in tops[:12]:
        sx_ = sy_ = sz_ = 0.0
        for a_, n1 in dirs.values():
            if n0[0] * n1[0] + n0[1] * n1[1] + n0[2] * n1[2] > 0.5:
                sx_, sy_, sz_ = sx_ + n1[0] * a_, sy_ + n1[1] * a_, sz_ + n1[2] * a_
        L_ = math.sqrt(sx_ * sx_ + sy_ * sy_ + sz_ * sz_)
        if L_ > 1e-12:
            cands.append((sx_ / L_, sy_ / L_, sz_ / L_))
    thin = min(cands, key=ext)
    u_, w_ = frame(thin)
    plate = ext(thin) < 0.2 * min(ext(u_), ext(w_))
    # 1. the biggest flat faces that are on the outside (the part could stand on them) and cover
    #    a good share of the part's footprint that way down
    biggest = max(e[0] for e in planes.values())
    for area, n, d in sorted(planes.values(), key=lambda e: -e[0])[:8]:
        if area < 0.3 * biggest:
            break                                      # a small face: not one to lay it on
        if d < max(dots(n)) - 1e-3:
            continue                                   # not on the outside: it can't stand on it
        if plate and ext(n) > 1.5 * ext(thin):
            continue                                   # a plate isn't stood on its edge
        if area >= 0.25 * footprint(n):
            chosen = n
            break
    if chosen is None:
        # 1.51: an open frame - a stair's side, a scaffold panel - has little face for its size, but it's all on one flat:
        # what's on that face reaches as far round as the whole piece does
        for area, n, d in sorted(planes.values(), key=lambda e: -e[0])[:6]:
            if area < 0.3 * biggest or d < max(dots(n)) - 1e-3:
                continue
            u, w = frame(n)
            flat_ = lambda ps: [(u[0] * p[0] + u[1] * p[1] + u[2] * p[2], w[0] * p[0] + w[1] * p[1] + w[2] * p[2]) for p in ps]
            on = [p for p in pts if n[0] * p[0] + n[1] * p[1] + n[2] * p[2] > d - 0.02]
            if len(on) > 3 and _round_area(flat_(on)) > 0.8 * _round_area(flat_(sample)):
                chosen = n
                break
    if chosen is None:
        # 2. no face to stand on: the thinnest way through, so it lies down
        n = thin
        # the side with more surface facing that way goes down (a sheet's back, not its front)
        out_ = sum(e[0] for e in dirs.values() if sum(a * b for a, b in zip(e[1], n)) > 0.5)
        in_ = sum(e[0] for e in dirs.values() if sum(a * b for a, b in zip(e[1], n)) < -0.5)
        chosen = n if out_ >= in_ else (-n[0], -n[1], -n[2])
    # 1.52: a narrow open frame (a ladder) has more face on its edge than on its flat, but it's the flat that prints
    def reach(n):
        """(how far round what's on the bed reaches, how much of the footprint is solid) with n facing down."""
        d = max(dots(n))
        u, w = frame(n)
        flat_ = lambda ps: [(u[0] * p[0] + u[1] * p[1] + u[2] * p[2], w[0] * p[0] + w[1] * p[1] + w[2] * p[2]) for p in ps]
        on = [p for p in pts if n[0] * p[0] + n[1] * p[1] + n[2] * p[2] > d - 0.02]
        solid = sum(e[0] for e in planes.values() if e[2] > d - 0.02 and sum(a * b for a, b in zip(e[1], n)) > 0.999)
        return (_round_area(flat_(on)) / max(1e-9, _round_area(flat_(sample))) if len(on) > 3 else 0.0), solid / max(1e-9, footprint(n))
    if ext(chosen) > 1.5 * ext(thin):
        for n in ((-thin[0], -thin[1], -thin[2]), thin) if thin[2] > 0 else (thin, (-thin[0], -thin[1], -thin[2])):
            far, solid = reach(n)
            if far > 0.8 and 0.05 < solid < 0.6:
                chosen = n
                break
    # and one that's lying as low as it goes already, on a flat that reaches all round it, stays that way up
    if chosen[2] > -0.999 and ext((0.0, 0.0, 1.0)) <= 1.05 * ext(thin):
        far, solid = reach((0.0, 0.0, -1.0))
        if far > 0.8 and solid > 0.05:
            chosen = (0.0, 0.0, -1.0)
    # one already lying face down wins if it does as well (no turning for nothing)
    if chosen[2] > -0.999 and not (plate and ext((0.0, 0.0, 1.0)) > 1.5 * ext(thin)):
        for area, n, d in planes.values():
            if n[2] < -0.999 and d >= max(dots(n)) - 1e-3 and area >= 0.95 * max(e[0] for e in planes.values()):
                chosen = n
                break
    # 1.28: never turn a part upside down onto its top (a bridge onto its deck) when it already stands
    # on a proper base: the faces it stands on now carry a fair share of it
    if chosen[2] > 0.9 and not plate:
        low = min(p[2] for p in pts)
        high = max(p[2] for p in pts)
        band = max(0.01, 0.05 * (high - low))
        # what it stands on now (faces facing down near the bottom) against what it would lie on
        # (faces facing up near the top)
        base = top_area = 0.0
        for a, b_, c in tris:
            ux, uy, uz = b_[0] - a[0], b_[1] - a[1], b_[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            L = math.sqrt(nx * nx + ny * ny + nz * nz)
            if L < 1e-12:
                continue
            if nz / L < -0.9 and max(a[2], b_[2], c[2]) - low < band:
                base += L / 2.0
            elif nz / L > 0.9 and high - min(a[2], b_[2], c[2]) < band:
                top_area += L / 2.0
        if base >= 0.15 * max(top_area, 1e-9):
            chosen = (0.0, 0.0, -1.0)
    if STAY_UP[0]:
        chosen = (0.0, 0.0, -1.0)
    R = _turn_to_down(chosen)

    def turn(p):
        return (R[0][0] * p[0] + R[0][1] * p[1] + R[0][2] * p[2],
                R[1][0] * p[0] + R[1][1] * p[1] + R[1][2] * p[2],
                R[2][0] * p[0] + R[2][1] * p[1] + R[2][2] * p[2])
    # spin about z for the smallest footprint (long side along x)
    xy = list({(round(q[0], 3), round(q[1], 3)) for q in (turn(p) for p in pts)})
    if len(xy) > 4000:
        xy = xy[::max(1, len(xy) // 4000)]
    best_a, best_area = 0.0, None
    for k in range(0, 90, 2):
        a = math.radians(k)
        ca, sa = math.cos(a), math.sin(a)
        xs = [x * ca - y * sa for x, y in xy]
        ys = [x * sa + y * ca for x, y in xy]
        area = (max(xs) - min(xs)) * (max(ys) - min(ys))
        if best_area is None or area < best_area - 1e-9:
            best_a, best_area = a, area
    ca, sa = math.cos(best_a), math.sin(best_a)
    xs = [x * ca - y * sa for x, y in xy]
    ys = [x * sa + y * ca for x, y in xy]
    if max(ys) - min(ys) > max(xs) - min(xs):
        best_a += math.pi / 2
    return (R, best_a)


def mend_cracks(tris, tol=2e-4):
    """Mends hairline cracks: where a corner of one face sits part way along an edge of the face
    next to it (a 'T-junction'), the slicer sees open edges. Each such edge is split at that corner
    so every edge is shared by exactly two triangles. tris in mm.
    Returns (tris, open edges found, open edges left)."""
    send_tick()
    import math
    pts, idx, tri = [], {}, []
    for t in tris:
        f = []
        for c in t:
            k = (round(c[0], 6), round(c[1], 6), round(c[2], 6))
            if k not in idx:
                idx[k] = len(pts)
                pts.append(c)
            f.append(idx[k])
        if len(set(f)) == 3:
            tri.append(f)

    def open_edges(tri):
        cnt = {}
        for a, b, c in tri:
            for e in ((a, b), (b, c), (c, a)):
                cnt[e] = cnt.get(e, 0) + 1
        return [e for e, n in cnt.items() if cnt.get((e[1], e[0]), 0) != n]
    first = open_edges(tri)
    if not first:
        return tris, 0, 0
    for _round in range(3):
        bad = open_edges(tri)
        if not bad:
            break
        on = sorted({v for e in bad for v in e})
        span = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)) or 1.0
        cell = max(span / 256.0, 10 * tol)
        grid = {}
        for v in on:
            p = pts[v]
            grid.setdefault((int(math.floor(p[0] / cell)), int(math.floor(p[1] / cell)),
                             int(math.floor(p[2] / cell))), []).append(v)
        bad_set = set(bad)
        new, changed = [], False
        for f in tri:
            splits = {}
            for i in range(3):
                a, b = f[i], f[(i + 1) % 3]
                if (a, b) not in bad_set:
                    continue
                A, B = pts[a], pts[b]
                d = (B[0] - A[0], B[1] - A[1], B[2] - A[2])
                L2 = d[0] ** 2 + d[1] ** 2 + d[2] ** 2
                if L2 < 1e-18:
                    continue
                lo = [int(math.floor(min(A[j], B[j]) / cell)) - 1 for j in range(3)]
                hi = [int(math.floor(max(A[j], B[j]) / cell)) + 1 for j in range(3)]
                if (hi[0] - lo[0] + 1) * (hi[1] - lo[1] + 1) * (hi[2] - lo[2] + 1) > 4 * len(grid):
                    cand = on
                else:
                    cand = [v for gx in range(lo[0], hi[0] + 1) for gy in range(lo[1], hi[1] + 1)
                            for gz in range(lo[2], hi[2] + 1) for v in grid.get((gx, gy, gz), ())]
                found = []
                for v in cand:
                    if v in (a, b):
                        continue
                    P = pts[v]
                    t_ = ((P[0] - A[0]) * d[0] + (P[1] - A[1]) * d[1] + (P[2] - A[2]) * d[2]) / L2
                    if t_ <= 1e-7 or t_ >= 1 - 1e-7:
                        continue
                    q = (A[0] + d[0] * t_ - P[0], A[1] + d[1] * t_ - P[1], A[2] + d[2] * t_ - P[2])
                    if q[0] ** 2 + q[1] ** 2 + q[2] ** 2 <= tol * tol:
                        found.append((t_, v))
                if found:
                    splits[i] = [v for _, v in sorted(found)]
            if not splits:
                new.append(f)
                continue
            changed = True
            # the triangle's outline with the extra corners, fanned from a corner not on a split edge
            ring = []
            for i in range(3):
                ring.append(f[i])
                ring += splits.get(i, [])
            if len(splits) == 1:
                # one edge split: fan from the corner across from it
                i = list(splits)[0]
                v0 = f[(i + 2) % 3]
                start = ring.index(v0)
                ring = ring[start:] + ring[:start]
                for k in range(1, len(ring) - 1):
                    new.append([ring[0], ring[k], ring[k + 1]])
            else:
                # more than one: fan from the middle of the triangle
                c = len(pts)
                pts.append(tuple(sum(pts[v][j] for v in f) / 3.0 for j in range(3)))
                for k in range(len(ring)):
                    new.append([ring[k], ring[(k + 1) % len(ring)], c])
        tri = new
        if not changed:
            break
    left = len(open_edges(tri))
    return [tuple(pts[v] for v in f) for f in tri], len(first), left


# ---------------------------------------------------------------------------
# Planning the print pieces: which parts print together, colour coded
# ---------------------------------------------------------------------------
PIECE_COLOURS = [(230, 90, 70), (60, 140, 220), (90, 180, 80), (240, 170, 40), (160, 90, 200), (40, 180, 180),
                 (220, 100, 170), (140, 110, 60), (120, 160, 40), (90, 90, 200), (200, 60, 110), (60, 120, 90)]
LOOSE_COLOUR = (175, 175, 172)


# ---------------------------------------------------------------------------
# Checks before printing: faces the wrong way, walls thinner than the nozzle, overlaps
# ---------------------------------------------------------------------------
import math


def _shells(tris, decimals=4):
    """Welded corners and the triangles' shells: (keys, [[tri index]]) where a shell is
    triangles joined edge to edge (an edge shared by exactly two)."""
    send_tick()
    keys = [tuple((round(c[0], decimals), round(c[1], decimals), round(c[2], decimals)) for c in t) for t in tris]
    edges = {}
    for i, k in enumerate(keys):
        for j in range(3):
            a, b = k[j], k[(j + 1) % 3]
            if a != b:
                edges.setdefault((a, b) if a < b else (b, a), []).append(i)
    nbr = [[] for _ in tris]
    for e, ts in edges.items():
        if len(ts) == 2 and ts[0] != ts[1]:
            nbr[ts[0]].append((ts[1], e))
            nbr[ts[1]].append((ts[0], e))
    seen = [False] * len(tris)
    shells = []
    for s in range(len(tris)):
        if seen[s]:
            continue
        seen[s] = True
        comp, stack = [], [s]
        while stack:
            i = stack.pop()
            comp.append(i)
            for j, _ in nbr[i]:
                if not seen[j]:
                    seen[j] = True
                    stack.append(j)
        shells.append(comp)
    return keys, nbr, shells


def _runs(k, a, b):
    """True if the triangle (corner keys k) runs a -> b."""
    for j in range(3):
        if k[j] == a and k[(j + 1) % 3] == b:
            return True
    return False


def fix_winding(tris):
    """Turns faces that point the wrong way: inside each closed shell every triangle is made to
    agree with its neighbours, then the whole shell is turned outward if it came out inside out.
    tris in mm. Returns (tris, triangles turned, shells turned inside-out)."""
    send_tick()
    if not tris:
        return tris, 0, 0
    keys, nbr, shells = _shells(tris)
    flip = [None] * len(tris)
    for comp in shells:
        flip[comp[0]] = False
        stack = [comp[0]]
        while stack:
            i = stack.pop()
            for j, (a, b) in nbr[i]:
                if flip[j] is not None:
                    continue
                # the edge as triangle i runs it (after its own flip)
                ia = _runs(keys[i], a, b) != flip[i]
                ja = _runs(keys[j], a, b)
                flip[j] = (ja == ia)          # both run it the same way: turn j
                stack.append(j)
    # whichever way most of a shell's faces point is taken as meant (the first face might be
    # the odd one out)
    for comp in shells:
        if sum(1 for i in comp if flip[i]) * 2 > len(comp):
            for i in comp:
                flip[i] = not flip[i]
    out = [tuple(reversed(t)) if flip[i] else t for i, t in enumerate(tris)]
    turned_shells = 0
    for comp in shells:
        if len(comp) < 4 or any(len(nbr[i]) != 3 for i in comp):
            continue                  # not closed: its inside and outside can't be told
        vol = 0.0
        for i in comp:
            a, b, c = out[i]
            vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                    + a[2] * (b[0] * c[1] - b[1] * c[0]))
        if vol < 0:
            turned_shells += 1
            for i in comp:
                out[i] = tuple(reversed(out[i]))
                flip[i] = not flip[i]
    return out, sum(1 for f in flip if f), turned_shells


def _tri_n(t):
    a, b, c = t
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    L = (nx * nx + ny * ny + nz * nz) ** 0.5
    return (nx / L, ny / L, nz / L, L / 2.0) if L > 1e-15 else None


def _ray_hit(o, d, t):
    """Distance along ray o + s*d to triangle t, or None (Moller-Trumbore)."""
    a, b, c = t
    e1 = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    e2 = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    p = (d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0])
    det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2]
    if abs(det) < 1e-14:
        return None
    inv = 1.0 / det
    s = (o[0] - a[0], o[1] - a[1], o[2] - a[2])
    u = (s[0] * p[0] + s[1] * p[1] + s[2] * p[2]) * inv
    if u < -1e-9 or u > 1 + 1e-9:
        return None
    q = (s[1] * e1[2] - s[2] * e1[1], s[2] * e1[0] - s[0] * e1[2], s[0] * e1[1] - s[1] * e1[0])
    w = (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) * inv
    if w < -1e-9 or u + w > 1 + 1e-9:
        return None
    return (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) * inv


def thin_walls(tris, nozzle, samples=4000):
    """How much of a part is thinner than the nozzle: a ray goes in from each face (a sample of
    them) and looks for the far side of the wall within one nozzle width (3 % allowed over, so a
    wall made exactly the nozzle's width passes). tris in printed mm, facing outward. Returns
    (the usual thickness where it's thin, or None; share of the surface that is thin)."""
    send_tick()
    if not tris or nozzle <= 0:
        return None, 0.0
    # each solid on its own: a wall is measured to its own far side, not into a neighbour
    shell_of = [0] * len(tris)
    for k_, comp in enumerate(_shells(tris)[2]):
        for i in comp:
            shell_of[i] = k_
    cell = max(nozzle * 2.0, 1e-3)
    grid, big = {}, []
    info = []
    for i, t in enumerate(tris):
        n = _tri_n(t)
        info.append(n)
        if n is None:
            continue
        lo = [int(math.floor(min(c[k] for c in t) / cell)) for k in range(3)]
        hi = [int(math.floor(max(c[k] for c in t) / cell)) for k in range(3)]
        if (hi[0] - lo[0] + 1) * (hi[1] - lo[1] + 1) * (hi[2] - lo[2] + 1) > 3000:
            big.append(i)
            continue
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                for z in range(lo[2], hi[2] + 1):
                    grid.setdefault((x, y, z), []).append(i)
    idx = [i for i in range(len(tris)) if info[i]]
    step = max(1, len(idx) // samples)
    area = thin = 0.0
    hits = []
    for i in idx[::step]:
        nx, ny, nz, A = info[i]
        t = tris[i]
        cx = (t[0][0] + t[1][0] + t[2][0]) / 3.0
        cy = (t[0][1] + t[1][1] + t[2][1]) / 3.0
        cz = (t[0][2] + t[1][2] + t[2][2]) / 3.0
        d = (-nx, -ny, -nz)
        area += A
        e = (cx + d[0] * nozzle, cy + d[1] * nozzle, cz + d[2] * nozzle)
        cand = set(big)
        for x in range(int(math.floor(min(cx, e[0]) / cell)), int(math.floor(max(cx, e[0]) / cell)) + 1):
            for y in range(int(math.floor(min(cy, e[1]) / cell)), int(math.floor(max(cy, e[1]) / cell)) + 1):
                for z in range(int(math.floor(min(cz, e[2]) / cell)), int(math.floor(max(cz, e[2]) / cell)) + 1):
                    cand.update(grid.get((x, y, z), ()))
        best = None
        for j in cand:
            if j == i or shell_of[j] != shell_of[i]:
                continue
            nj = info[j]
            # only the far side of the wall, roughly facing the other way (not a sloping face
            # met at a sharp edge, which isn't the wall's thickness)
            if nj is None or nj[0] * d[0] + nj[1] * d[1] + nj[2] * d[2] <= 0.8:
                continue
            s = _ray_hit((cx, cy, cz), d, tris[j])
            if s is not None and 1e-5 < s < nozzle * 0.97 and (best is None or s < best):
                best = s
        if best is not None:
            thin += A
            hits.append((best, A))
    if not hits:
        return None, 0.0
    # the thickness over most of the thin area (not a sliver at a sharp edge)
    hits.sort()
    half, acc = thin / 2.0, 0.0
    usual = hits[-1][0]
    for th, A in hits:
        acc += A
        if acc >= half:
            usual = th
            break
    return usual, (thin / area if area > 0 else 0.0)


def overlapping_solids(tris, limit=400):
    """How many closed solids in a part reach inside another one (they print fine - the slicer
    merges them - but some slicers mention it). tris in mm, facing outward."""
    keys, nbr, shells = _shells(tris)
    shells = [s for s in shells if len(s) >= 4][:limit]
    if len(shells) < 2:
        return 0
    boxes = []
    for comp in shells:
        pts = [c for i in comp for c in tris[i]]
        boxes.append([min(p[k] for p in pts) for k in range(3)] + [max(p[k] for p in pts) for k in range(3)])
    d = (0.5773, 0.5774, 0.5772)
    hit = set()
    work = 0
    for a in range(len(shells)):
        for b in range(len(shells)):
            if a == b or a in hit:
                continue
            A, B = boxes[a], boxes[b]
            if any(A[k] >= B[k + 3] - 1e-3 or B[k] >= A[k + 3] - 1e-3 for k in range(3)):
                continue
            # a few points just inside a: is any inside b?
            comp = shells[a]
            for i in comp[::max(1, len(comp) // 12)]:
                n = _tri_n(tris[i])
                if n is None:
                    continue
                t = tris[i]
                o = tuple((t[0][k] + t[1][k] + t[2][k]) / 3.0 - n[k] * 0.02 for k in range(3))
                if not all(B[k] < o[k] < B[k + 3] for k in range(3)):
                    continue
                work += len(shells[b])
                if work > 3000000:
                    return len(hit)
                cross = sum(1 for j in shells[b] if (lambda s_: s_ is not None and s_ > 1e-7)(_ray_hit(o, d, tris[j])))
                if cross % 2 == 1:
                    hit.add(a)
                    break
    return len(hit)


def check_parts(parts, nozzle=0.0):
    """Checks parts [(name, tris)] in printed mm before printing. Returns (parts with faces
    turned the right way, [lines of report], anything worth a warning)."""
    lines, warn = [], False
    out = []
    turned = inside = 0
    for name, tr in parts:
        tr, f_, s_ = fix_winding(tr)
        turned += f_
        inside += s_
        out.append((name, tr))
        if nozzle > 0:
            th, share = thin_walls(tr, nozzle)
            if th is not None and share > 0.005:
                warn = True
                lines.append("%s: %d%% of it is thinner than the %.2f mm nozzle (about %.2f mm thick)." % (
                    name, int(round(share * 100)) or 1, nozzle, th))
        ov = overlapping_solids(tr)
        if ov:
            lines.append("%s: %d solid%s overlap another (fine - the slicer joins them)." % (
                name, ov, "" if ov == 1 else "s"))
    if turned:
        lines.insert(0, "Turned %d face%s that pointed the wrong way%s." % (
            turned, "" if turned == 1 else "s",
            " (%d solid%s inside out)" % (inside, "" if inside == 1 else "s") if inside else ""))
    return out, lines, warn


# words in a slicer's program name that mean it's for resin printers (they want STL)
RESIN_SLICERS = ('chitubox', 'lychee', 'photon', 'halot', 'voxeldance', 'tango', 'elegoo', 'uniformation',
                 'formware', 'ameralabs', 'nova3d', 'phrozen')

LASER_KEY = "@laser"                     # 1.42: 'printed' on the laser: a key no printer can have


def laser_keys(plan, keys):
    """The parts (their keys) a plan sends to the laser cutter."""
    own, pc, pcs = (plan or {}).get('printer') or {}, (plan or {}).get('keys') or {}, set((plan or {}).get('pieces') or [])
    if LASER_KEY not in own.values():
        return set()
    return set(k for k in keys if own.get(pc.get(k) if pc.get(k) in pcs else "", "") == LASER_KEY)


PRINTER_COLOURS = [(46, 139, 87), (142, 68, 173), (211, 120, 20), (41, 128, 185), (192, 57, 43)]


def piece_colour(i):
    return PIECE_COLOURS[i % len(PIECE_COLOURS)]


STONE_KEYS = set()      # 1.27: parts that are walls sent to the Stone face plugin


def piece_leaves(entities, with_tris=True, tops_out=None):
    """Every smallest part of the selection: [(key, name, kind, [triangles in world metres])].
    key is the part's path of group names (so a plan still fits after the window is reopened),
    kind the name of the group it's in. tops_out: filled with the number of the selected object
    each part belongs to (-1: loose faces)."""
    out, seen = [], {}
    loose = []
    tagged = {}                                     # print pieces joined in Show / Hide
    for ei, e in enumerate(with_flat_kits(entities)):
        if _is_face(e):
            loose.append(e)
            continue
        place = {}
        for g, m in _placements(e):
            place.setdefault(id(g), m)

        def walk(g, path, lvl):
            nm = str(getattr(g, 'name', '') or "Group")
            here = path + [nm]
            faces = _items(getattr(getattr(g, 'mesh', None), 'faces', None))
            tag = _print_tag(g)
            if tag:
                # joined in Show / Hide: one part, the same as every other group joined under this name
                tris = []
                for h, m in _placements(g):
                    fs = _items(getattr(getattr(h, 'mesh', None), 'faces', None))
                    if fs:
                        tris += (_tris_of(fs, place.get(id(h), m), h) if with_tris else [None])
                if tris:
                    if tag in tagged:
                        tagged[tag][0].extend(tris)
                    else:
                        tagged[tag] = (tris, ei)
                return
            whole = _one_piece(g)                   # everything inside it is one part
            if whole:
                tris = []
                for h, m in _placements(g):
                    fs = _items(getattr(getattr(h, 'mesh', None), 'faces', None))
                    if fs:
                        tris += (_tris_of(fs, place.get(id(h), m), h) if with_tris else [None])
                if tris:
                    key = "/".join(here)
                    seen[key] = seen.get(key, 0) + 1
                    if seen[key] > 1:
                        key += "#%d" % seen[key]
                    out.append((key, nm, path[-1] if len(path) >= 2 else nm, tris))
                    if tops_out is not None:
                        tops_out.append(ei)
                return
            if faces:
                tris = _tris_of(faces, place.get(id(g), getattr(g, 'xform', None)), g) if with_tris else [None]
                if tris:
                    key = "/".join(here)
                    seen[key] = seen.get(key, 0) + 1
                    if seen[key] > 1:
                        key += "#%d" % seen[key]
                    ext_ = getattr(g, 'ext', None)
                    if isinstance(ext_, dict) and (ext_.get("ed3d_stone_sent") or ext_.get("ed3d_realistic_wall")):
                        STONE_KEYS.add(key)          # 1.27: a wall that went to Stone face (Blender)
                    # the group it's in - or, straight under what you selected, its own name
                    kind = path[-1] if len(path) >= 2 else nm
                    out.append((key, nm, kind, tris))
                    if tops_out is not None:
                        tops_out.append(ei)
            if lvl < 12:
                for c in _kids(g):
                    walk(c, here, lvl + 1)
        walk(e, [], 0)
    for tag, (tris, ei) in tagged.items():
        out.append(("Print piece: " + tag, tag, "Joined in Show / Hide", tris))
        if tops_out is not None:
            tops_out.append(ei)
    if loose:
        tris = _tris_of(loose) if with_tris else [None]
        if tris:
            out.append(("Selected faces", "Selected faces", "", tris))
            if tops_out is not None:
                tops_out.append(-1)
    return out


_FLOW = []


def laser_cut_module():
    """3D Laser Cut, if it's installed (its version 2.4 or later), else None."""
    import sys as _sys
    for _nm, _mod in list(_sys.modules.items()):
        try:
            if _nm.split(".")[-1] == "ed3d_laser_cut" and hasattr(_mod, "open_from_studio"):
                return _mod
        except Exception:
            pass
    # not loaded yet: it's beside this plugin
    import os as _os
    import importlib.util as _iu
    pth = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "ed3d_laser_cut.py")
    if not _os.path.exists(pth):
        return None
    try:
        nm = (__name__.rsplit(".", 1)[0] + "." if "." in __name__ else "") + "ed3d_laser_cut"
        sp = _iu.spec_from_file_location(nm, pth)
        mod = _iu.module_from_spec(sp)
        _sys.modules[nm] = mod
        try:
            sp.loader.exec_module(mod)
        except Exception:
            _sys.modules.pop(nm, None)
            raise
        return mod if hasattr(mod, "open_from_studio") else None
    except Exception:
        return None


def flow_layout(spacing=6):
    """A row of buttons that wraps onto more lines when the window is too narrow for them all."""
    if not _FLOW:
        from PySide6.QtWidgets import QLayout
        from PySide6.QtCore import QRect, QSize, QPoint

        class FlowLayout(QLayout):
            def __init__(self, parent=None, sp=6):
                super().__init__(parent)
                self._items = []
                self._sp = sp
                self.setContentsMargins(0, 0, 0, 0)

            def addItem(self, item):
                self._items.append(item)

            def count(self):
                return len(self._items)

            def itemAt(self, i):
                return self._items[i] if 0 <= i < len(self._items) else None

            def takeAt(self, i):
                return self._items.pop(i) if 0 <= i < len(self._items) else None

            def expandingDirections(self):
                from PySide6.QtCore import Qt
                try:
                    return Qt.Orientation(0)
                except Exception:
                    return Qt.Orientations(0)

            def hasHeightForWidth(self):
                return True

            def heightForWidth(self, w):
                return self._place(QRect(0, 0, w, 0), True)

            def setGeometry(self, r):
                super().setGeometry(r)
                self._place(r, False)

            def sizeHint(self):
                return self.minimumSize()

            def minimumSize(self):
                sz = QSize()
                for it in self._items:
                    sz = sz.expandedTo(it.minimumSize())
                return sz

            def _place(self, r, test):
                x, y, line = r.x(), r.y(), 0
                for it in self._items:
                    h = it.sizeHint()
                    nx = x + h.width() + self._sp
                    if nx - self._sp > r.right() + 1 and line > 0:
                        x, y = r.x(), y + line + self._sp
                        nx, line = x + h.width() + self._sp, 0
                    if not test:
                        it.setGeometry(QRect(QPoint(x, y), h))
                    x = nx
                    line = max(line, h.height())
                return y + line - r.y()
        _FLOW.append(FlowLayout)
    return _FLOW[0](None, spacing)


def plan_parts(leaves, plan, with_piece=False):
    """Parts from leaves and a plan {'pieces': [names], 'keys': {key: piece name}}: each planned
    piece is all its parts together; parts in no piece print on their own.
    with_piece: (name, tris, the plan's piece it is - "" for a part on its own)."""
    pieces = list(plan.get('pieces', [])) if plan else []
    keys = plan.get('keys', {}) if plan else {}
    skip = set(plan.get('skip', [])) if plan else set()
    if plan:
        skip |= laser_keys(plan, [lf[0] for lf in leaves])   # those go to the laser, not a printer
    merged = dict((p, []) for p in pieces)
    alone = []
    for key, name, kind, tris in leaves:
        if key in skip:
            continue                             # taken out of the print
        p = keys.get(key)
        if p in merged:
            merged[p] += tris
        else:
            alone.append((name, tris, ""))
    out = [(p, merged[p], p) for p in pieces if merged[p]]
    names = {}
    for n, tr, _p in out + alone:
        names[n] = names.get(n, 0) + 1
    seen = {}
    res = []
    for n, tr, p in out + alone:
        seen[n] = seen.get(n, 0) + 1
        nm = n if names[n] == 1 else "%s (%d)" % (n, seen[n])
        res.append((nm, tr, p) if with_piece else (nm, tr))
    return res


def piece_state(tris):
    """'ok' (closed - prints solid), 'open' (holes: the slicer may leave it out or fill it
    wrongly) or 'flat' (a sheet with no thickness - needs thickness to print)."""
    if not tris:
        return 'ok'
    s = tris_size(tris)
    big = max(s) or 1.0
    if min(s) <= big * 1e-6:
        return 'flat'
    opened, _many = edge_report(tris)
    return 'open' if opened else 'ok'


def close_all_holes(tris):
    """Closes every hole, whatever its size (a missing bottom, an open end), so the piece is a
    closed solid the slicer can print. Returns (tris, holes closed, holes that couldn't be)."""
    tris, filled, left = fill_holes(tris, 10 ** 9)
    if filled:
        tris, _t, _i = fix_winding(tris)
    return tris, filled, left


def _qt(group, name):
    """A Qt enum value, old or new spelling (Qt.Checked or Qt.CheckState.Checked)."""
    from PySide6.QtCore import Qt
    v = getattr(Qt, name, None)
    return v if v is not None else getattr(getattr(Qt, group), name)


def _prep_part(tris, limit=200000):
    """A part's triangles ready to draw: [(tri, normal, edge flags)] - an edge is drawn as a line
    where the surface folds (or ends), so the part's shape reads clearly, not its triangles.
    Every triangle is kept (leaving some out makes holes and stripes in the picture), up to a very
    big model. A part whose faces don't all agree which way is out (an STL with faces written the
    wrong way round) gets each face both ways round, so none goes missing from the picture."""
    import math
    step = max(1, int(math.ceil(len(tris) / float(limit))))
    if step > 1:
        tris = tris[::step]
    out, edges = [], {}

    def k(p):
        return (round(p[0], 7), round(p[1], 7), round(p[2], 7))
    directed = {}
    for t in tris:
        a, b, c = t
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        w = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        L = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
        if L < 1e-18:
            continue
        n = (n[0] / L, n[1] / L, n[2] / L)
        idx = len(out)
        out.append([t, n, [False, False, False]])
        ks = (k(a), k(b), k(c))
        for e in range(3):
            p_, q_ = ks[e], ks[(e + 1) % 3]
            edges.setdefault(tuple(sorted((p_, q_))), []).append((idx, e))
            directed[(p_, q_)] = directed.get((p_, q_), 0) + 1
    # do the faces agree? each edge run one way by one face and back the other way by the next
    mixed = any(directed.get((q_, p_), 0) != n_ for (p_, q_), n_ in directed.items())
    for lst in edges.values():
        if len(lst) != 2:
            for idx, e in lst:
                out[idx][2][e] = True
            continue
        (i1, e1), (i2, e2) = lst
        n1, n2 = out[i1][1], out[i2][1]
        d = n1[0] * n2[0] + n1[1] * n2[1] + n1[2] * n2[2]
        if (abs(d) if mixed else d) < 0.94:      # a fold of more than ~20 degrees
            out[i1][2][e1] = True
            out[i2][2][e2] = True
    if mixed:
        out += [[(t[0], t[2], t[1]), (-n[0], -n[1], -n[2]), [fl[2], fl[1], fl[0]]] for t, n, fl in out]
    return out


def fold_edges(tris, limit=200000):
    """The edges _prep_part would draw as lines, as (triangle number, edge 0-2), remembered by
    the piece's shape, so the same piece scaled, turned or moved doesn't have them worked out
    again (1.5)."""
    key = (_shape_key(tris, with_dir=False), limit)
    got = _EDGE_CACHE.get(key)
    if got is not None:
        return got
    import math
    n = len(tris)
    step = max(1, int(math.ceil(n / float(limit))))
    normals, edges, directed = {}, {}, {}

    def k(p):
        return (round(p[0], 7), round(p[1], 7), round(p[2], 7))
    for i in range(0, n, step):
        a, b, c = tris[i]
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        w = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        nn = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        L = math.sqrt(nn[0] ** 2 + nn[1] ** 2 + nn[2] ** 2)
        if L < 1e-18:
            continue
        normals[i] = (nn[0] / L, nn[1] / L, nn[2] / L)
        ks = (k(a), k(b), k(c))
        for e in range(3):
            p_, q_ = ks[e], ks[(e + 1) % 3]
            edges.setdefault((p_, q_) if p_ <= q_ else (q_, p_), []).append((i, e))
            directed[(p_, q_)] = directed.get((p_, q_), 0) + 1
    mixed = any(directed.get((q_, p_), 0) != n_ for (p_, q_), n_ in directed.items())
    out = []
    for lst in edges.values():
        if len(lst) != 2:
            out.extend(lst)
            continue
        (i1, e1), (i2, e2) = lst
        n1, n2 = normals[i1], normals[i2]
        d = n1[0] * n2[0] + n1[1] * n2[1] + n1[2] * n2[2]
        if (abs(d) if mixed else d) < 0.94:
            out.append((i1, e1))
    return _remember(_EDGE_CACHE, key, out, most=300)


def _split_big(prepped, size):
    """Big triangles cut into smaller ones (each edge no longer than size), so they sort
    properly against their neighbours in the picture. The fold lines stay on the outer edges."""
    out = []
    stack = list(prepped)
    while stack:
        t, n, fl = stack.pop()
        a, b, c = t
        L = [sum((t[(e + 1) % 3][k] - t[e][k]) ** 2 for k in range(3)) for e in range(3)]
        if max(L) <= size * size or len(out) + len(stack) > 60000:
            out.append((t, n, fl))
            continue
        ab = tuple((a[k] + b[k]) / 2 for k in range(3))
        bc = tuple((b[k] + c[k]) / 2 for k in range(3))
        ca = tuple((c[k] + a[k]) / 2 for k in range(3))
        stack += [((a, ab, ca), n, [fl[0], False, fl[2]]), ((ab, b, bc), n, [fl[0], fl[1], False]),
                  ((ca, bc, c), n, [False, fl[1], fl[2]]), ((ab, bc, ca), n, [False, False, False])]
    return out


def _view_axes(az, el=32.0):
    import math
    a, e = math.radians(az), math.radians(el)
    D = (math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), -math.sin(e))   # looking along D
    R = (D[1], -D[0], 0.0)
    L = math.sqrt(R[0] ** 2 + R[1] ** 2) or 1.0
    R = (R[0] / L, R[1] / L, 0.0)
    U = (R[1] * D[2] - R[2] * D[1], R[2] * D[0] - R[0] * D[2], R[0] * D[1] - R[1] * D[0])
    return D, R, U


LIGHT = (-0.3, -0.45, 0.84)


def _project(prepped, D, R, U, leaf=0):
    """[(depth, leaf, pts2d, shade, [(p, q) feature edges in 2d])], front faces only."""
    out = []
    LIGHT = (-0.3, -0.45, 0.84) if D[2] <= 0 else (-0.3, -0.45, -0.84)     # lit from the side you look
    for t, n, fl in prepped:
        if n[0] * D[0] + n[1] * D[1] + n[2] * D[2] >= 0:
            continue
        sh = 0.5 + 0.5 * max(0.0, n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2])
        pts = [(p[0] * R[0] + p[1] * R[1] + p[2] * R[2], -(p[0] * U[0] + p[1] * U[1] + p[2] * U[2])) for p in t]
        d = sum(p[0] * D[0] + p[1] * D[1] + p[2] * D[2] for p in t) / 3.0
        ed = [(pts[e], pts[(e + 1) % 3]) for e in range(3) if fl[e]]
        out.append((d, leaf, pts, sh, ed))
    return out


def part_thumbnail(prepped, colour, size, az):
    """A small picture of one part on its own, in its piece's colour."""
    from PySide6.QtGui import QPixmap, QPainter, QColor, QPolygonF, QPen
    from PySide6.QtCore import QPointF
    pm = QPixmap(size, size)
    pm.fill(QColor(255, 255, 255))
    D, R, U = _view_axes(az)
    items = sorted(_project(prepped, D, R, U), key=lambda e: -e[0])
    if not items:
        return pm
    xs = [x for e in items for x, _ in e[2]]
    ys = [y for e in items for _, y in e[2]]
    m = 4
    sc = min((size - 2 * m) / ((max(xs) - min(xs)) or 1), (size - 2 * m) / ((max(ys) - min(ys)) or 1))
    ox = m + (size - 2 * m - (max(xs) - min(xs)) * sc) / 2 - min(xs) * sc
    oy = m + (size - 2 * m - (max(ys) - min(ys)) * sc) / 2 - min(ys) * sc
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    edge = QPen(QColor(40, 40, 40), 0.8)
    for _d, _i, pts, sh, ed in items:
        col = QColor(int(colour[0] * sh), int(colour[1] * sh), int(colour[2] * sh))
        p.setBrush(col)
        p.setPen(QPen(col, 0.6))
        p.drawPolygon(QPolygonF([QPointF(ox + x * sc, oy + y * sc) for x, y in pts]))
        if ed:
            p.setPen(edge)
            for a, b in ed:
                p.drawLine(QPointF(ox + a[0] * sc, oy + a[1] * sc), QPointF(ox + b[0] * sc, oy + b[1] * sc))
    p.end()
    return pm


# ---------------------------------------------------------------------------
# Repairs (triangles in mm, no Qt)
# ---------------------------------------------------------------------------
def _canon(k):
    """A triangle's corner keys turned so the smallest comes first (same direction kept)."""
    i = k.index(min(k))
    return k[i:] + k[:i]


def clean_triangles(tris, decimals=6):
    """Takes out triangles with no area (corners on top of each other or in a straight line)
    and doubled faces: the same triangle twice is kept once; two the same but facing opposite
    ways (a wall with nothing in it, back to back) are both taken out.
    Returns (tris, no-area removed, doubles removed)."""
    keyed, zero = [], 0
    for t in tris:
        k = tuple((round(c[0], decimals), round(c[1], decimals), round(c[2], decimals)) for c in t)
        if k[0] == k[1] or k[1] == k[2] or k[0] == k[2]:
            zero += 1
            continue
        a, b, c = t
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        L2 = nx * nx + ny * ny + nz * nz
        e2 = max(ux * ux + uy * uy + uz * uz, vx * vx + vy * vy + vz * vz, 1e-30)
        if L2 < 1e-18 or L2 / e2 < 1e-14:
            zero += 1
            continue
        keyed.append((t, _canon(k)))
    first = {}
    drop = set()
    dup = 0
    for i, (t, ck) in enumerate(keyed):
        if ck in first:
            drop.add(i)
            dup += 1
            continue
        rk = _canon((ck[0], ck[2], ck[1]))
        if rk in first and first[rk] not in drop:
            drop.add(i)
            drop.add(first[rk])
            dup += 2
            continue
        first[ck] = i
    return [t for i, (t, _ck) in enumerate(keyed) if i not in drop], zero, dup


def _welded(tris, decimals=6):
    pts, idx, tri = [], {}, []
    for t in tris:
        f = []
        for c in t:
            k = (round(c[0], decimals), round(c[1], decimals), round(c[2], decimals))
            if k not in idx:
                idx[k] = len(pts)
                pts.append(c)
            f.append(idx[k])
        if len(set(f)) == 3:
            tri.append(tuple(f))
    return pts, tri


def edge_report(tris):
    """(open edges, edges shared by more than two faces) for triangles in mm."""
    _pts, tri = _welded(tris)
    cnt = {}
    for a, b, c in tri:
        for e in ((a, b), (b, c), (c, a)):
            k = (e[0], e[1]) if e[0] < e[1] else (e[1], e[0])
            cnt[k] = cnt.get(k, 0) + 1
    return sum(1 for n in cnt.values() if n == 1), sum(1 for n in cnt.values() if n > 2)


def open_edge_segments(tris, limit=4000):
    """The open edges (gaps) as [(p, q)] lines, for showing in red."""
    pts, tri = _welded(tris)
    cnt = {}
    for a, b, c in tri:
        for e in ((a, b), (b, c), (c, a)):
            k = (e[0], e[1]) if e[0] < e[1] else (e[1], e[0])
            cnt[k] = cnt.get(k, 0) + 1
    out = [(pts[a], pts[b]) for (a, b), n in cnt.items() if n == 1]
    return out[:limit]


def fill_holes(tris, max_edges=60):
    """Closes holes: every loop of open edges no longer than max_edges round is filled (a fan
    from its middle), facing the same way as the faces round it. Bigger openings are left -
    they're more likely meant. Returns (tris, holes filled, holes left)."""
    pts, tri = _welded(tris)
    cnt, owner = {}, {}
    for a, b, c in tri:
        for e in ((a, b), (b, c), (c, a)):
            k = (e[0], e[1]) if e[0] < e[1] else (e[1], e[0])
            cnt[k] = cnt.get(k, 0) + 1
            owner[k] = e
    # each open edge (on one face only) runs a->b on its face: the hole runs b->a
    nxt, many = {}, set()
    for k, n_ in cnt.items():
        if n_ != 1:
            continue
        a, b = owner[k]
        if b in nxt:
            many.add(b)
        nxt[b] = a
    used = set()
    new, filled, left = [], 0, 0
    for s in list(nxt):
        if s in used or s in many:
            continue
        loop, v, ok = [s], nxt[s], True
        while v != s:
            if v in many or v not in nxt or v in used or len(loop) > max_edges:
                ok = False
                break
            loop.append(v)
            v = nxt[v]
        for q in loop:
            used.add(q)
        if not ok or len(loop) < 3:
            left += 1
            continue
        if len(loop) == 3:
            new.append(tuple(pts[q] for q in loop))
        else:
            c = tuple(sum(pts[q][k] for q in loop) / len(loop) for k in range(3))
            for i in range(len(loop)):
                new.append((pts[loop[i]], pts[loop[(i + 1) % len(loop)]], c))
        filled += 1
    out = [tuple(pts[q] for q in f) for f in tri] + new
    return out, filled, left


def repair_part(tris, opts):
    """Runs the repairs ticked on the Repair page over one part (mm). Returns (tris, counts)."""
    send_tick()
    n = {'zero': 0, 'dup': 0, 'cracks': 0, 'holes': 0, 'holes_left': 0, 'turned': 0, 'inside': 0}
    if opts.get('fix_clean', True):
        tris, n['zero'], n['dup'] = clean_triangles(tris)
    if opts.get('fix_cracks', True):
        tris, f_, l_ = mend_cracks(tris)
        n['cracks'] = max(0, f_ - l_)
    if opts.get('fix_winding', True):
        tris, n['turned'], n['inside'] = fix_winding(tris)
    if opts.get('fix_holes', True):
        tris, n['holes'], n['holes_left'] = fill_holes(tris, int(opts.get('hole_edges', 60) or 60))
        if n['holes'] and opts.get('fix_winding', True):
            tris, t_, i_ = fix_winding(tris)          # a filled solid may now be closed, and inside out
            n['inside'] += i_
    return tris, n


# ---------------------------------------------------------------------------
# Writers for other uses (parts = [(name, (r, g, b), tris)] in the file's own units)
# ---------------------------------------------------------------------------
def _safe(name, keep=" -_."):
    return "".join(ch if (ch.isalnum() or ch in keep) else "_" for ch in str(name)).strip() or "part"


def write_obj_parts(path, parts, colours=True):
    """OBJ with each piece its own object, and (with colours) a .mtl file beside it."""
    base = os.path.splitext(os.path.basename(path))[0]
    mtl = os.path.splitext(path)[0] + ".mtl"
    off = 1
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# %s\n" % PLUGIN_NAME)
        if colours:
            fh.write("mtllib %s.mtl\n" % base)
        for i, (name, col, tris) in enumerate(parts):
            pts, faces = weld(tris)
            fh.write("o %s\n" % _safe(name, "-_."))
            if colours:
                fh.write("usemtl piece_%d\n" % (i + 1))
            for q in pts:
                fh.write("v %.9g %.9g %.9g\n" % tuple(q))
            for a, b, c in faces:
                fh.write("f %d %d %d\n" % (a + off, b + off, c + off))
            off += len(pts)
    if colours:
        with open(mtl, "w", encoding="utf-8") as fh:
            for i, (name, col, _t) in enumerate(parts):
                r, g, b = [x / 255.0 for x in col]
                fh.write("newmtl piece_%d\nKd %.4f %.4f %.4f\nKa 0 0 0\nKs 0.1 0.1 0.1\nd 1\nillum 2\n\n" % (
                    i + 1, r, g, b))
    return [path, mtl] if colours else [path]


def write_ply_parts(path, parts, colours=True):
    """Binary PLY, every piece in one file, each corner in its piece's colour."""
    import struct
    allp, allf = [], []
    for name, col, tris in parts:
        pts, faces = weld(tris)
        o = len(allp)
        allp += [(q, col) for q in pts]
        allf += [(a + o, b + o, c + o) for a, b, c in faces]
    with open(path, "wb") as fh:
        head = ("ply\nformat binary_little_endian 1.0\ncomment %s\nelement vertex %d\n"
                "property float x\nproperty float y\nproperty float z\n" % (PLUGIN_NAME, len(allp)))
        if colours:
            head += "property uchar red\nproperty uchar green\nproperty uchar blue\n"
        head += "element face %d\nproperty list uchar int vertex_indices\nend_header\n" % len(allf)
        fh.write(head.encode("ascii"))
        for q, col in allp:
            fh.write(struct.pack("<3f", *q))
            if colours:
                fh.write(struct.pack("<3B", *[int(max(0, min(255, x))) for x in col]))
        for f in allf:
            fh.write(struct.pack("<B3i", 3, *f))
    return [path]


def _gltf_doc(parts, colours=True):
    """The glTF 2.0 JSON and its binary data: a node, mesh and material for each piece."""
    import struct
    binb = bytearray()
    views, accs, meshes, nodes, mats = [], [], [], [], []
    for name, col, tris in parts:
        pts, faces = weld(tris)
        if not faces:
            continue
        o = len(binb)
        for q in pts:
            binb += struct.pack("<3f", *q)
        views.append({'buffer': 0, 'byteOffset': o, 'byteLength': len(pts) * 12, 'target': 34962})
        accs.append({'bufferView': len(views) - 1, 'componentType': 5126, 'count': len(pts), 'type': 'VEC3',
                     'min': [min(float(q[k]) for q in pts) for k in range(3)],
                     'max': [max(float(q[k]) for q in pts) for k in range(3)]})
        pa = len(accs) - 1
        o = len(binb)
        for f in faces:
            binb += struct.pack("<3I", *f)
        views.append({'buffer': 0, 'byteOffset': o, 'byteLength': len(faces) * 12, 'target': 34963})
        accs.append({'bufferView': len(views) - 1, 'componentType': 5125, 'count': len(faces) * 3, 'type': 'SCALAR'})
        ia = len(accs) - 1
        c = col if colours else (200, 200, 200)
        mats.append({'name': str(name), 'doubleSided': False,
                     'pbrMetallicRoughness': {'baseColorFactor': [round((x / 255.0) ** 2.2, 5) for x in c] + [1.0],
                                              'metallicFactor': 0.0, 'roughnessFactor': 0.8}})
        meshes.append({'name': str(name), 'primitives': [{'attributes': {'POSITION': pa}, 'indices': ia,
                                                          'material': len(mats) - 1}]})
        nodes.append({'name': str(name), 'mesh': len(meshes) - 1})
    while len(binb) % 4:
        binb += b"\0"
    doc = {'asset': {'version': '2.0', 'generator': 'IngeTrazo ' + PLUGIN_NAME},
           'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes,
           'materials': mats, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(binb)}]}
    return doc, bytes(binb)


def write_glb(path, parts, colours=True):
    """GLB: glTF 2.0 in one binary file (web pages, games, AR and VR viewers)."""
    import struct
    doc, binb = _gltf_doc(parts, colours)
    js = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    while len(js) % 4:
        js += b" "
    total = 12 + 8 + len(js) + 8 + len(binb)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, total))
        fh.write(struct.pack("<II", len(js), 0x4E4F534A))
        fh.write(js)
        fh.write(struct.pack("<II", len(binb), 0x004E4942))
        fh.write(binb)
    return [path]


def write_gltf(path, parts, colours=True):
    """glTF 2.0 as a text file with the data inside it."""
    import base64
    doc, binb = _gltf_doc(parts, colours)
    doc['buffers'][0]['uri'] = "data:application/octet-stream;base64," + base64.b64encode(binb).decode("ascii")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(doc, fh)
    return [path]


def write_vrml(path, parts, colours=True):
    """VRML 2.0 (.wrl), each piece a shape in its own colour - the 3D model format electronics
    design programs use for parts on a circuit board."""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("#VRML V2.0 utf8\n# %s\n" % PLUGIN_NAME)
        for name, col, tris in parts:
            pts, faces = weld(tris)
            if not faces:
                continue
            r, g, b = [x / 255.0 for x in (col if colours else (200, 200, 200))]
            fh.write("DEF %s Shape {\n appearance Appearance { material Material { diffuseColor %.4f %.4f %.4f "
                     "specularColor 0.1 0.1 0.1 shininess 0.2 } }\n" % (_safe(name, "_"), r, g, b))
            fh.write(" geometry IndexedFaceSet {\n  creaseAngle 0.5\n  coord Coordinate { point [\n")
            fh.write(",\n".join("   %.7g %.7g %.7g" % tuple(q) for q in pts))
            fh.write("\n  ] }\n  coordIndex [\n")
            fh.write(",\n".join("   %d, %d, %d, -1" % f for f in faces))
            fh.write("\n  ]\n }\n}\n")
    return [path]


def _dxf_head(units_code):
    return ("0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n9\n$INSUNITS\n70\n%d\n0\nENDSEC\n"
            "0\nSECTION\n2\nENTITIES\n" % units_code)


DXF_UNITS = {'mm': 4, 'cm': 5, 'm': 6, 'in': 1, 'tenth': 0}


def _dxf_layer(name):
    return _safe(name, "-_")[:60]


def write_dxf_faces(path, parts, units='mm'):
    """DXF with every triangle as a 3D face, each piece on its own layer (CAD programs)."""
    with open(path, "w", encoding="ascii", errors="replace") as fh:
        fh.write(_dxf_head(DXF_UNITS.get(units, 4)))
        for name, col, tris in parts:
            lay = _dxf_layer(name)
            for a, b, c in tris:
                fh.write("0\n3DFACE\n8\n%s\n" % lay)
                for i, q in enumerate((a, b, c, c)):
                    fh.write("1%d\n%.9g\n2%d\n%.9g\n3%d\n%.9g\n" % (i, q[0], i, q[1], i, q[2]))
        fh.write("0\nENDSEC\n0\nEOF\n")
    return [path]


# ---------------------------------------------------------------------------
# Flat drawings: the edges of each piece seen from one side (laser cutting, plans, elevations)
# ---------------------------------------------------------------------------
def feature_edges(tris, fold=0.94):
    """The lines that show a part's shape: edges where the surface folds by more than about
    20 degrees, or ends. [(p, q)] in the part's own units."""
    import math as _m
    edges = {}

    def k(p):
        return (round(p[0], 6), round(p[1], 6), round(p[2], 6))
    norms = []
    for i, t in enumerate(tris):
        a, b, c = t
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        w = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        L = _m.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
        norms.append((n[0] / L, n[1] / L, n[2] / L))
        for e in range(3):
            p, q = t[e], t[(e + 1) % 3]
            kp, kq = k(p), k(q)
            key = (kp, kq) if kp < kq else (kq, kp)
            edges.setdefault(key, [p, q, []])[2].append(i)
    out = []
    for p, q, ts in edges.values():
        if len(ts) != 2:
            out.append((p, q))
            continue
        n1, n2 = norms[ts[0]], norms[ts[1]]
        if n1[0] * n2[0] + n1[1] * n2[1] + n1[2] * n2[2] < fold:
            out.append((p, q))
    return out


def project_view(segs, view):
    """3D lines to flat ones for a view: plan (from above), front or side. 2D y points up."""
    if view == 'front':
        f = lambda p: (p[0], p[2])
    elif view == 'side':
        f = lambda p: (p[1], p[2])
    else:
        f = lambda p: (p[0], p[1])
    out, seen = [], set()
    for p, q in segs:
        a, b = f(p), f(q)
        ka = (round(a[0], 4), round(a[1], 4))
        kb = (round(b[0], 4), round(b[1], 4))
        if ka == kb:
            continue
        key = (ka, kb) if ka < kb else (kb, ka)
        if key in seen:
            continue
        seen.add(key)
        out.append((a, b))
    return out


def drawing_sheets(parts, view, gap=10.0):
    """The flat drawings laid side by side: [(name, colour, [(a, b)] in mm, (x0, y0) offset)],
    and the total (width, height)."""
    views = ['top', 'front', 'side'] if view == 'all' else [view]
    out = []
    x = 0.0
    height = 0.0
    for v in views:
        y = 0.0
        colw = 0.0
        for name, col, tris in parts:
            lines = project_view(feature_edges(tris), v)
            if not lines:
                continue
            xs = [c[0] for ln in lines for c in ln]
            ys = [c[1] for ln in lines for c in ln]
            w, h = max(xs) - min(xs), max(ys) - min(ys)
            dx, dy = x - min(xs), y - min(ys)
            out.append(("%s - %s" % (name, v) if view == 'all' else name, col,
                        [((a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy)) for a, b in lines]))
            y += h + gap
            colw = max(colw, w)
        height = max(height, y - gap)
        x += colw + gap * 2
    return out, (max(0.0, x - gap * 2), max(0.0, height))


def write_dxf_lines(path, parts, view='top', units='mm'):
    """A flat DXF of each piece's edges (laser cutters, CNC, 2D CAD), each piece on its layer."""
    sheets, _size = drawing_sheets(parts, view)
    with open(path, "w", encoding="ascii", errors="replace") as fh:
        fh.write(_dxf_head(DXF_UNITS.get(units, 4)))
        for name, col, lines in sheets:
            lay = _dxf_layer(name)
            for a, b in lines:
                fh.write("0\nLINE\n8\n%s\n10\n%.9g\n20\n%.9g\n30\n0\n11\n%.9g\n21\n%.9g\n31\n0\n" % (
                    lay, a[0], a[1], b[0], b[1]))
        fh.write("0\nENDSEC\n0\nEOF\n")
    return [path]


def write_svg_lines(path, parts, view='top', units='mm', colours=True, title="", scale_note=""):
    """An SVG drawing at true size (it prints the right size at 100 %), each piece in a group of
    its own, with a 10 mm (or 1 inch) bar to check the size."""
    from xml.sax.saxutils import escape
    sheets, (W, H) = drawing_sheets(parts, view)
    unit = {'mm': 'mm', 'cm': 'cm', 'in': 'in'}.get(units, 'mm')
    m = 8.0 if unit == 'mm' else (0.8 if unit == 'cm' else 0.3)
    bar = 10.0 if unit == 'mm' else (1.0 if unit in ('cm', 'in') else 10.0)
    W2, H2 = W + 2 * m, H + 2 * m + 3 * m
    lw = {'mm': 0.1, 'cm': 0.01, 'in': 0.004}.get(unit, 0.1)
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<svg xmlns="http://www.w3.org/2000/svg" width="%.4f%s" height="%.4f%s" viewBox="0 0 %.4f %.4f">'
           % (W2, unit, H2, unit, W2, H2),
           '<title>%s</title>' % escape(title or PLUGIN_NAME)]
    for name, col, lines in sheets:
        c = "rgb(%d,%d,%d)" % tuple(int(x * 0.7) for x in col) if colours else "black"
        out.append('<g id="%s" fill="none" stroke="%s" stroke-width="%.4f" stroke-linecap="round">'
                   % (escape(_safe(name, "-_")), c, lw))
        for a, b in lines:
            out.append('<line x1="%.5f" y1="%.5f" x2="%.5f" y2="%.5f"/>' % (
                a[0] + m, H + m - a[1], b[0] + m, H + m - b[1]))
        out.append('</g>')
    y = H + m + 2 * m
    out.append('<g stroke="black" stroke-width="%.4f"><line x1="%.4f" y1="%.4f" x2="%.4f" y2="%.4f"/>'
               '<line x1="%.4f" y1="%.4f" x2="%.4f" y2="%.4f"/><line x1="%.4f" y1="%.4f" x2="%.4f" y2="%.4f"/></g>'
               % (lw * 2, m, y, m + bar, y, m, y - m * 0.3, m, y + m * 0.3, m + bar, y - m * 0.3, m + bar, y + m * 0.3))
    out.append('<text x="%.4f" y="%.4f" font-family="sans-serif" font-size="%.4f">%g %s%s</text>' % (
        m + bar + m * 0.5, y + m * 0.25, m * 0.6, bar, unit, ("   " + escape(scale_note)) if scale_note else ""))
    out.append('</svg>')
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    return [path]


def _one_file_writer(fn):
    """Wraps a printing writer (one lot of triangles) to take pieces: all in one file."""
    def w(path, parts, **_kw):
        fn(path, [t for _n, _c, tr in parts for t in tr], os.path.splitext(os.path.basename(path))[0])
        return [path]
    return w


def _3mf_writer(path, parts, **_kw):
    if len(parts) > 1:
        write_3mf_parts(path, [(n, tr) for n, _c, tr in parts])
    else:
        write_3mf(path, parts[0][2], parts[0][0])
    return [path]


# key: (label, extension, writer, kind, what it's for)
#   kind: 'mesh' (3D), 'lines' (flat drawing), 'picture'
FORMATS = [
    ('3mf', "3MF - for slicers (pieces stay separate)", ".3mf", _3mf_writer, 'mesh',
     "3D printing. Most slicers like 3MF best: one file, every piece a separate item, in mm."),
    ('stl', "STL - binary", ".stl", _one_file_writer(write_stl), 'mesh',
     "3D printing, and almost any 3D program. Shape only - no colours, no names. With pieces split "
     "and 'Each piece in its own file' ticked, one STL per piece in a new folder."),
    ('stla', "STL - text (ASCII)", ".stl", _one_file_writer(write_stl_ascii), 'mesh',
     "The same as STL, as readable text - for older programs that want it. Much bigger files."),
    ('obj', "OBJ + MTL - with piece colours", ".obj", write_obj_parts, 'mesh',
     "Other 3D modelling, rendering and animation programs. Each piece is a named object with its "
     "colour (in a .mtl file saved beside it). Most of them expect Y up."),
    ('ply', "PLY - with piece colours", ".ply", write_ply_parts, 'mesh',
     "3D scanning and mesh-repair programs. Colours stored on the corners."),
    ('glb', "GLB - web, games, AR and VR", ".glb", write_glb, 'mesh',
     "One small file for web pages, game engines, phone AR viewers and VR. Pieces are named, with "
     "colours. The format is in metres with Y up, so pick Metres and Y up."),
    ('gltf', "glTF - web and games (text)", ".gltf", write_gltf, 'mesh',
     "The same as GLB as a text file - easier to look inside. Metres, Y up."),
    ('wrl', "VRML (.wrl) - electronics 3D models", ".wrl", write_vrml, 'mesh',
     "VRML 2.0 with colours. Circuit-board design programs use it for the 3D look of parts "
     "(they usually want tenths of an inch, Z up). Also opens in many older 3D viewers."),
    ('dxf3d', "DXF - 3D faces (CAD)", ".dxf", write_dxf_faces, 'mesh',
     "CAD programs. Every triangle as a 3D face, each piece on its own layer."),
    ('dxf2d', "DXF - flat outline drawing (laser, CNC, 2D CAD)", ".dxf", write_dxf_lines, 'lines',
     "Laser cutters, vinyl and CNC cutters, 2D CAD. The edges of each piece seen from one side, "
     "true size. For cutting, tick 'Lay each piece flat' (Pieces page) and use 'Seen from above'. "
     "Every edge is drawn, as if the part were glass."),
    ('svg', "SVG - flat outline drawing (true size)", ".svg", write_svg_lines, 'lines',
     "Laser cutters and cutting machines, drawing programs, and printing on paper: prints at true "
     "size at 100 %, with a 10 mm bar to check. Plans, elevations, templates."),
    ('png', "PNG - picture of the preview", ".png", None, 'picture',
     "A picture of the preview as it is now - for web pages, forums, video thumbnails."),
]
FMT = {f[0]: f for f in FORMATS}

# what it's for -> the settings that suit it
PURPOSES = [
    ("3D printing (FDM, filament)", 'print', {'format': '3mf', 'file_unit': 'mm', 'y_up': False, 'use_scale': True,
                                              'layout': 'bed', 'apply_fixes': True, 'colours': False}),
    ("3D printing (resin)", 'resin', {'format': 'stl', 'file_unit': 'mm', 'y_up': False, 'use_scale': True,
                                      'layout': 'bed', 'apply_fixes': True, 'colours': False}),
    ("Other 3D modelling and rendering programs", 'model3d', {'format': 'obj', 'file_unit': 'm', 'y_up': True,
                                                              'use_scale': False, 'layout': 'keep',
                                                              'apply_fixes': False, 'colours': True}),
    ("Web pages, games, AR and VR", 'web', {'format': 'glb', 'file_unit': 'm', 'y_up': True, 'use_scale': False,
                                            'layout': 'centre', 'apply_fixes': True, 'colours': True}),
    ("CAD (3D)", 'cad', {'format': 'dxf3d', 'file_unit': 'mm', 'y_up': False, 'use_scale': False,
                         'layout': 'keep', 'apply_fixes': False, 'colours': False}),
    ("Laser cutting / CNC (flat outlines)", 'laser', {'format': 'dxf2d', 'file_unit': 'mm', 'y_up': False,
                                                      'use_scale': True, 'layout': 'bed', 'apply_fixes': False,
                                                      'colours': False, 'view': 'top', 'lay_flat': True}),
    ("Drawings: plan, front and side (SVG)", 'drawing', {'format': 'svg', 'file_unit': 'mm', 'y_up': False,
                                                         'use_scale': True, 'layout': 'keep',
                                                         'apply_fixes': False, 'colours': True, 'view': 'all'}),
    ("Electronics: 3D model of a part (VRML)", 'pcb', {'format': 'wrl', 'file_unit': 'tenth', 'y_up': False,
                                                       'use_scale': False, 'layout': 'centre',
                                                       'apply_fixes': True, 'colours': True}),
    ("A picture of it (PNG)", 'picture', {'format': 'png'}),
    ("My own choice", 'own', {}),
]


def to_file(parts, unit_mm, y_up):
    """Pieces in mm, Z up -> the file's units, and Y up if asked (turned, not mirrored)."""
    s = 1.0 / unit_mm
    out = []
    for name, col, tris in parts:
        if y_up:
            tr = [tuple((c[0] * s, c[2] * s, -c[1] * s) for c in t) for t in tris]
        else:
            tr = [tuple((c[0] * s, c[1] * s, c[2] * s) for c in t) for t in tris]
        out.append((name, col, tr))
    return out


def tris_size(tris):
    if not tris:
        return (0.0, 0.0, 0.0)
    return tuple(max(c[k] for t in tris for c in t) - min(c[k] for t in tris for c in t) for k in range(3))


def stand_centred(tris):
    """Centred on the origin, standing on z = 0."""
    if not tris:
        return tris
    xs = [c[0] for t in tris for c in t]
    ys = [c[1] for t in tris for c in t]
    zs = [c[2] for t in tris for c in t]
    ox, oy, oz = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)
    return [tuple((c[0] - ox, c[1] - oy, c[2] - oz) for c in t) for t in tris]


def scale_tris(tris, f):
    send_tick()
    fx, fy, fz = f
    if any(isinstance(t, BentTri) for t in tris):
        out = []
        for t in tris:
            q = tuple((c[0] * fx, c[1] * fy, c[2] * fz) for c in t)
            if isinstance(t, BentTri):
                q = BentTri(q)
                q.flat = tuple((c[0] * fx, c[1] * fy, c[2] * fz) for c in t.flat)
            out.append(q)
        return out
    if tris and all(isinstance(t, LaidTri) for t in tris) and min(f) > 0.0:
        return [LaidTri((c[0] * fx, c[1] * fy, c[2] * fz) for c in t) for t in tris]
    return [tuple((c[0] * fx, c[1] * fy, c[2] * fz) for c in t) for t in tris]


FLATTEN = [True]                    # the 'Flatten bent pieces' tick


def unbend(tris):
    """1.35: a bent piece as it's printed flat: walls straightened out, a sloping roadway let down on to the
    bed. (tris, True) when it changed anything, else (the same tris, False). tris in printed mm."""
    send_tick()
    if not FLATTEN[0] or not tris:
        return tris, False
    n = sum(1 for t in tris if isinstance(t, BentTri))
    if n:
        # joined with something that isn't bent (or goes another way), it has to stay as it is
        return ([t.flat for t in tris], True) if n == len(tris) else (tris, False)
    try:
        got = _let_down(tris)
    except Exception:
        import traceback
        traceback.print_exc()
        got = None
    return (got, True) if got is not None else (tris, False)


def _let_down(tris):
    """A thin sheet that climbs as it curves (a roadway on a slope) let straight down on to the bed, and made
    the hair longer that the slope is. None when it isn't one, or it lies flat anyway."""
    import numpy as np
    if len(tris) > 20000:
        return None
    T = np.asarray(tris, dtype=float)
    lo, hi = T.reshape(-1, 3).min(axis=0), T.reshape(-1, 3).max(axis=0)
    size = hi - lo
    plan = math.hypot(size[0], size[1])
    if plan < 1e-9 or size[2] < 0.3 or size[2] > 0.2 * plan:
        return None
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    L = np.maximum(np.linalg.norm(N, axis=1), 1e-15)
    down = T[(N[:, 2] / L) < -0.5]
    if not len(down):
        return None
    V, inv = np.unique(np.round(T.reshape(-1, 3), 6), axis=0, return_inverse=True)
    if len(V) * len(down) > 60000000:
        return None
    # the underside's height below every corner
    base = np.full(len(V), np.inf)
    a, b, c = down[:, 0], down[:, 1], down[:, 2]
    den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    ok = np.abs(den) > 1e-12
    a, b, c, den = a[ok], b[ok], c[ok], den[ok]
    tol = max(plan * 1e-6, 1e-6)
    slack = tol / np.sqrt(np.abs(den))
    for s0 in range(0, len(V), 400):
        q = V[s0:s0 + 400]
        dx, dy = q[:, 0:1] - c[:, 0], q[:, 1:2] - c[:, 1]
        l1 = ((b[:, 1] - c[:, 1]) * dx + (c[:, 0] - b[:, 0]) * dy) / den
        l2 = ((c[:, 1] - a[:, 1]) * dx + (a[:, 0] - c[:, 0]) * dy) / den
        l3 = 1.0 - l1 - l2
        m_ = np.minimum(np.minimum(l1, l2), l3)
        z = np.where(m_ >= -np.maximum(slack * 50.0, 1e-4), l1 * a[:, 2] + l2 * b[:, 2] + l3 * c[:, 2], np.inf)
        base[s0:s0 + 400] = z.min(axis=1)
    if not np.isfinite(base).all():
        return None
    high = V[:, 2] - base
    thick = float(high.max())
    if high.min() < -max(0.02, thick * 0.05) or thick > 0.12 * plan or size[2] < thick * 1.25 + 0.2:
        return None                                    # not a sheet, or as good as flat already
    if tris_size(lay_flat(tris))[2] <= thick * 1.2 + 0.2:
        return None                                    # a flat sheet that's only tipped up (a roof slope)
    # how steep it is: the hair longer it has to be
    g2 = ((N[:, 0] ** 2 + N[:, 1] ** 2) / np.maximum(N[:, 2] ** 2, 1e-15))[(np.abs(N[:, 2]) / L) > 0.5]
    k = math.sqrt(1.0 + float(np.median(g2))) if len(g2) else 1.0
    F = np.stack([V[:, 0] * k, V[:, 1] * k, np.maximum(high, 0.0)], axis=1)[inv.reshape(-1)].reshape(-1, 3, 3)
    return [tuple(tuple(float(x) for x in p) for p in t) for t in F]


def bed_contact(tris):
    """How much of a piece's underside is on the bed, 0 to 1 (seen from below)."""
    import numpy as np
    T = np.asarray(tris, dtype=float)
    if not len(T):
        return 1.0
    nz = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]
    dn = nz < 0
    if not dn.any():
        return 1.0
    low = T[:, :, 2].min()
    on = dn & (T[:, :, 2].max(axis=1) < low + 0.25)
    box_ = np.ptp(T.reshape(-1, 3), axis=0)
    all_ = min(float(-nz[dn].sum()), 2.0 * float(box_[0] * box_[1]))
    return float(-nz[on].sum()) / max(all_, 1e-12)


def biggest_that_fits(size_mm, bed):
    """The biggest factor that fits size_mm (x, y, z) on the bed (x, y, z), either way round."""
    sx, sy, sz = [max(1e-12, v) for v in size_mm]
    bx, by, bz = bed
    flat = max(min(bx / sx, by / sy), min(bx / sy, by / sx))
    return min(flat, bz / sz)


# words found in the names of slicer programs (FDM and resin): used only to look for them
SLICER_HINTS = ("slicer", "cura", "chitubox", "lychee", "bambu", "orca", "simplify3d", "ideamaker",
                "voxeldance", "photon", "halot", "anycubic", "elegoo", "flashprint", "creality", "kisslicer")


def find_slicer_programs(limit=40):
    """Slicer programs in the usual program folders (a few levels down): their full paths."""
    roots = []
    for var in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "LOCALAPPDATA"):
        d = os.environ.get(var)
        if d:
            roots.append(d if var != "LOCALAPPDATA" else os.path.join(d, "Programs"))
    if os.name != 'nt':
        roots += ["/usr/bin", "/opt", "/Applications", os.path.expanduser("~/Applications")]
    found, seen = [], set()
    skip = ("uninstall", "unins", "update", "crash", "helper", "console", "engine", "setup")
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dirpath, dirs, files in os.walk(root):
            depth = dirpath[len(root):].count(os.sep)
            if depth >= 3:
                dirs[:] = []
            here = dirpath.lower()
            for fn in files:
                low = fn.lower()
                if not (low.endswith(".exe") or os.name != 'nt') or any(k in low for k in skip):
                    continue
                if any(h in low for h in SLICER_HINTS) or (any(h in here for h in SLICER_HINTS)
                                                           and low.endswith(".exe")
                                                           and os.path.splitext(low)[0] in here):
                    full = os.path.join(dirpath, fn)
                    if full.lower() not in seen:
                        seen.add(full.lower())
                        found.append(full)
                        if len(found) >= limit:
                            return found
    return sorted(found, key=lambda x: os.path.basename(x).lower())


def lay_out_packed(parts, bed_w, bed_d, gap):
    """Lays pieces (mm, already standing as they'll print) close together in the middle of the bed:
    biggest first, in rows only as wide as a tidy block needs (not stretched across the whole bed),
    each standing on z = 0, the block centred on the origin. Returns (parts moved, (w, d, h))."""
    info = []
    for name, tris in parts:
        xs = [c[0] for t in tris for c in t]
        ys = [c[1] for t in tris for c in t]
        zs = [c[2] for t in tris for c in t]
        info.append((name, tris, min(xs), min(ys), min(zs), max(xs) - min(xs), max(ys) - min(ys)))
    if not info:
        return [], (0.0, 0.0, 0.0)
    area = sum((w + gap) * (d + gap) for *_x, w, d in info)
    widest = max(w for *_x, w, d in info)
    row_w = max(widest, min(bed_w if bed_w > 0 else 1e9, math.sqrt(area) * 1.15))
    order = sorted(range(len(info)), key=lambda i: (-info[i][6], -info[i][5]))   # deepest first: neat rows
    placed = [None] * len(info)
    x = y = row_d = 0.0
    for i in order:
        name, tris, x0, y0, z0, w, d = info[i]
        if x > 0 and x + w > row_w + 1e-9:
            x, y, row_d = 0.0, y + row_d + gap, 0.0
        dx, dy, dz = x - x0, y - y0, -z0
        placed[i] = (name, [tuple((c[0] + dx, c[1] + dy, c[2] + dz) for c in t) for t in tris])
        x += w + gap
        row_d = max(row_d, d)
    allx = [c[0] for _n, tr in placed for t in tr for c in t]
    ally = [c[1] for _n, tr in placed for t in tr for c in t]
    allz = [c[2] for _n, tr in placed for t in tr for c in t]
    cx, cy = (min(allx) + max(allx)) / 2, (min(ally) + max(ally)) / 2
    placed = [(n, [tuple((c[0] - cx, c[1] - cy, c[2]) for c in t) for t in tr]) for n, tr in placed]
    wide, deep = max(allx) - min(allx), max(ally) - min(ally)
    if bed_w > 0 and bed_d > 0 and len(parts) > 1 and (wide > bed_w or deep > bed_d) and area * 0.45 < bed_w * bed_d:
        try:                                                # 1.54: fitted round each other it may still go on the one bed
            one = nest_beds(parts, bed_w, bed_d, gap, 1)
        except Exception:
            one = None
        if one:
            at = dict(one[0])
            placed = [(n, at[i]) for i, (n, _t) in enumerate(parts)]
            q = [c for _n, tr in placed for t in tr for c in t]
            wide, deep = max(c[0] for c in q) - min(c[0] for c in q), max(c[1] for c in q) - min(c[1] for c in q)
    return placed, (wide, deep, max(allz) - min(allz))


# ---------------------------------------------------------------------------
# 1.54: fitting pieces round each other. Each piece's real outline is used (not just the box round it), so a small
# piece goes in the bend of a curved one, and pieces are turned a quarter, a half or three quarters where it helps.
# ---------------------------------------------------------------------------
BED_MOVES = {}          # {names of all the pieces: {which piece: bed it was put on by hand}}
_NEST_MEMO = {}


def _turned(tris, deg):
    """Tris turned that many degrees on the bed."""
    if not deg % 360:
        return tris
    c_, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    if deg % 90 == 0:
        c_, s_ = float(round(c_)), float(round(s_))
    return [tuple((c[0] * c_ - c[1] * s_, c[0] * s_ + c[1] * c_, c[2]) for c in t) for t in tris]


def _shadow(P, sx, sy, fine=4):
    """What a piece covers on the bed, in squares sx by sy mm (P: n x 3 x 2, its corner at 0, 0). Never too small."""
    import numpy as np
    from PySide6.QtGui import QImage, QPainter, QPolygonF, QColor, QPen
    from PySide6.QtCore import QPointF, Qt as Q_
    w = max(1, int(math.ceil(float(P[..., 0].max()) / sx - 1e-3)))
    h = max(1, int(math.ceil(float(P[..., 1].max()) / sy - 1e-3)))
    im = QImage(w * fine, h * fine, QImage.Format_Grayscale8)
    im.fill(0)
    p = QPainter(im)
    p.setPen(QPen(QColor(255, 255, 255), 0))
    p.setBrush(QColor(255, 255, 255))
    for t in P * np.array([fine / sx, fine / sy]):
        p.drawPolygon(QPolygonF([QPointF(float(a), float(b)) for a, b in t]), Q_.WindingFill)
    p.end()
    a = np.frombuffer(im.constBits(), dtype=np.uint8, count=im.bytesPerLine() * im.height()).reshape(im.height(), im.bytesPerLine())[:, :w * fine]
    return a.reshape(h, fine, w, fine).max((1, 3)) > 0


def _nest_once(np, shapes, order, N, grow, pins, stop, tidy):
    """One go at it. shapes[i]: [(quarter turns, mask, its transform)]. [[(i, turns, col, row)] per bed], or None if it took too long."""
    Ny, Nx = N
    beds = []

    def new():
        beds.append(dict(full=np.zeros((Ny, Nx), bool), f=None, left=Ny * Nx, items=[]))

    def try_on(b, i):
        if b['left'] < shapes[i][0][1].sum():
            return None
        if b['f'] is None:
            b['f'] = np.fft.rfft2(b['full'].astype(np.float32))
        best = None
        for k, m, fm in shapes[i]:
            h, w = m.shape
            hit = np.fft.irfft2(b['f'] * np.conj(fm), s=(Ny, Nx))[:Ny - h + 1, :Nx - w + 1]
            ys, xs = np.nonzero(hit < 0.5)
            if not len(ys):
                continue
            sc = (ys + h) * 1000.0 + xs + w if tidy == 0 else np.maximum((ys + h) / Ny, (xs + w) / Nx) * 1e6 + ys + xs if tidy == 1 else (xs + w) * 1000.0 + ys + h
            j = int(np.argmin(sc))
            if best is None or sc[j] < best[0]:
                best = (float(sc[j]), k, m, int(xs[j]), int(ys[j]))
        return best

    def put(b, i, got):
        _s, k, m, x, y = got
        h, w = m.shape
        b['items'].append((i, k, x, y))
        b['left'] -= int(m.sum())
        for dy, dx in grow:
            y0, x0 = y + dy, x + dx
            a, c, e, g = max(0, y0), min(Ny, y0 + h), max(0, x0), min(Nx, x0 + w)
            if c > a and g > e:
                b['full'][a:c, e:g] |= m[a - y0:c - y0, e - x0:g - x0]
        b['f'] = None
    for i in [q for q in order if q in pins] + [q for q in order if q not in pins]:
        if stop is not None and time.time() > stop:
            return None
        if i in pins:
            while len(beds) <= pins[i]:
                new()
            got = try_on(beds[pins[i]], i)
            if got:
                put(beds[pins[i]], i, got)
                continue
        for b in beds:
            got = try_on(b, i)
            if got:
                put(b, i, got)
                break
        else:
            new()
            got = try_on(beds[-1], i)
            if got is None:
                return None
            put(beds[-1], i, got)
    return [b['items'] for b in beds]


def nest_beds(parts, uw, ud, gap, most=None):
    """Shares the pieces out over as few beds as it can: [[(index, tris moved)] per bed], or None when it can't be done
    this way (a piece too big for the bed, or numpy missing). most: give up unless it's no more than this many beds."""
    try:
        import numpy as np
    except Exception:
        return None
    names = tuple(n for n, _t in parts)
    pins = {i: b for i, b in BED_MOVES.get(names, {}).items() if i < len(parts)}
    T = []
    for _n, tr in parts:
        T.append(np.array([[c[:3] for c in t] for t in tr], dtype=float))
    key = (names, round(uw, 3), round(ud, 3), round(gap, 3), tuple(sorted(pins.items())), tuple((len(a), round(float(a.sum()), 2), round(float(np.abs(a[:, 0]).sum()), 2)) for a in T))
    plan = _NEST_MEMO.get(key)
    if plan is None:
        n = len(parts)
        cell = 1.0 if n <= 60 else 1.5 if n <= 150 else 2.5
        Nx, Ny = max(8, int(round(uw / cell))), max(8, int(round(ud / cell)))
        sx, sy = uw / Nx, ud / Ny
        shapes, area = [], []
        for a in T:
            P = a[..., :2]
            size = P.reshape(-1, 2).max(0) - P.reshape(-1, 2).min(0)
            mine, done = [], []
            fits = size[0] <= uw + 1e-6 and size[1] <= ud + 1e-6 or size[1] <= uw + 1e-6 and size[0] <= ud + 1e-6
            for k in (0, 90, 180, 270) if fits else (45, 135, 40, 50, 130, 140, 35, 55, 125, 145):     # a long one goes corner to corner
                if not fits and len(mine) > 1:
                    break
                c_, s_ = math.cos(math.radians(k)), math.sin(math.radians(k))
                q = np.stack((P[..., 0] * c_ - P[..., 1] * s_, P[..., 0] * s_ + P[..., 1] * c_), -1)
                q = q - q.reshape(-1, 2).min(0)
                w, h = q.reshape(-1, 2).max(0)
                if w > uw + 1e-6 or h > ud + 1e-6:
                    continue
                m = _shadow(q, sx, sy)[:Ny, :Nx]
                if any(m.shape == o.shape and (m != o).mean() < 0.02 for o in done) or n > 150 and len(done) > 1:
                    continue
                done.append(m)
                full = np.zeros((Ny, Nx), np.float32)
                full[:m.shape[0], :m.shape[1]] = m
                mine.append((k, m, np.fft.rfft2(full)))
            if not mine:
                shapes.append(None)                         # bigger than the bed: one of its own, after the others
                area.append(0)
                continue
            shapes.append(mine)
            area.append(int(mine[0][1].sum()))
        rx, ry = gap / sx, gap / sy
        grow = [(dy, dx) for dy in range(-int(math.ceil(ry)), int(math.ceil(ry)) + 1) for dx in range(-int(math.ceil(rx)), int(math.ceil(rx)) + 1)
                if (max(0, abs(dx) - 1) / rx if rx else 0) ** 2 + (max(0, abs(dy) - 1) / ry if ry else 0) ** 2 < 1.0]
        box = [m[0][1].shape if m else (0, 0) for m in shapes]
        big = [i for i in range(n) if not shapes[i]]
        where, pins = pins, {i: b for i, b in pins.items() if shapes[i]}
        if len(big) == n:
            _NEST_MEMO[key] = False
            return None
        some = [i for i in range(n) if shapes[i]]
        orders = [sorted(some, key=lambda i: -box[i][0] * box[i][1]), sorted(some, key=lambda i: -area[i]),
                  sorted(some, key=lambda i: (-max(box[i]), -min(box[i]))), sorted(some, key=lambda i: (-min(box[i]), -max(box[i])))]
        least = max(1, int(math.ceil(sum(area) / float(Nx * Ny))), 1 + max(pins.values()) if pins else 1)
        t0, best = time.time(), None
        for tidy in (0, 1, 2):
            for o in orders:
                got = _nest_once(np, shapes, o, (Ny, Nx), grow, pins, None if best is None else t0 + 5.0, tidy)
                if got:
                    got = [list(b) for b in got]
                    for i in big:                           # each on a bed by itself: the one it was put on, if that's free
                        if i in where and where[i] >= len(got):
                            got += [[] for _q in range(where[i] + 1 - len(got))]
                        if i in where and not got[where[i]]:
                            got[where[i]].append((i, 0, 0, 0))
                        else:
                            got.append([(i, 0, 0, 0)])
                    sc = (sum(1 for b_, q in enumerate(got) for z in q if where.get(z[0], b_) != b_), sum(1 for b in got if b), min(sum(area[q[0]] for q in b) for b in got if b) if len(got) > 1 else 0)
                    if best is None or sc < best[0]:
                        best = (sc, got)
                if best and (best[0][:2] <= (0, least + len(big)) or time.time() > t0 + 5.0):
                    break
            if best and (best[0][:2] <= (0, least + len(big)) or time.time() > t0 + 5.0):
                break
        plan = ([b for b in best[1] if b], sx, sy) if best else False
        if len(_NEST_MEMO) > 40:
            _NEST_MEMO.clear()
        _NEST_MEMO[key] = plan
    if not plan or most is not None and len(plan[0]) > most:
        return None
    beds, sx, sy = plan
    out = []
    for b in beds:
        moved, lo, hi = [], [1e9, 1e9], [-1e9, -1e9]
        for i, k, x, y in sorted(b):
            tr = _turned(parts[i][1], k)
            xs, ys, zs = [c[0] for t in tr for c in t], [c[1] for t in tr for c in t], [c[2] for t in tr for c in t]
            d = (x * sx - min(xs), y * sy - min(ys), -min(zs))
            moved.append((i, tr, d))
            lo = [min(lo[0], x * sx), min(lo[1], y * sy)]
            hi = [max(hi[0], x * sx + max(xs) - min(xs)), max(hi[1], y * sy + max(ys) - min(ys))]
        cx, cy = (lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0
        out.append([(i, [tuple((c[0] + d[0] - cx, c[1] + d[1] - cy, c[2] + d[2]) for c in t) for t in tr]) for i, tr, d in moved])
    return out


def split_beds(parts, bed_w, bed_d, gap, margin=None):
    """When the pieces are too much for one bed: shares them out over as many beds as they need.
    parts = [(name, tris)] in mm, already standing as they'll print. Biggest first, in rows across
    each bed; a piece goes on the first bed with room for it (a long piece is turned a quarter turn
    if that's what lets it fit). Returns [[(index into parts, tris moved)] for each bed], each bed's
    block centred on the origin. A piece bigger than the bed gets a bed of its own."""
    if bed_w <= 0 or bed_d <= 0 or not parts:
        return [[(i, tr) for i, (_n, tr) in enumerate(parts)]]
    if margin is None:
        margin = min(gap, 5.0)
    uw, ud = max(1.0, bed_w - margin), max(1.0, bed_d - margin)
    try:                                                    # 1.54: fitted round each other, unless plain rows do better
        near = nest_beds(parts, uw, ud, gap)
    except Exception as e:
        print("%s: pieces not fitted together: %s" % (PLUGIN_NAME, e))
        near = None
    if near and (len(near) < 2 or BED_MOVES.get(tuple(n for n, _t in parts))):
        return near
    info = []
    for i, (_n, tris) in enumerate(parts):
        xs = [c[0] for t in tris for c in t]
        ys = [c[1] for t in tris for c in t]
        w, d = max(xs) - min(xs), max(ys) - min(ys)
        if (w > uw + 1e-6 or d > ud + 1e-6) and d <= uw + 1e-6 and w <= ud + 1e-6:
            # a quarter turn and it fits
            tris = [tuple((-c[1], c[0], c[2]) for c in t) for t in tris]
            w, d = d, w
        xs = [c[0] for t in tris for c in t]
        ys = [c[1] for t in tris for c in t]
        zs = [c[2] for t in tris for c in t]
        info.append((tris, min(xs), min(ys), min(zs), w, d))
    order = sorted(range(len(info)), key=lambda i: (-info[i][5], -info[i][4]))
    beds = []
    for i in order:
        _t, _x0, _y0, _z0, w, d = info[i]
        done = False
        for b in beds:
            for r in b['rows']:
                if r['x'] + w <= uw + 1e-6 and d <= r['d'] + 1e-6:
                    b['items'].append((i, r['x'], r['y']))
                    r['x'] += w + gap
                    done = True
                    break
            if done:
                break
            if b['y'] + d <= ud + 1e-6 and w <= uw + 1e-6:
                b['rows'].append({'x': w + gap, 'y': b['y'], 'd': d})
                b['items'].append((i, 0.0, b['y']))
                b['y'] += d + gap
                done = True
                break
        if not done:
            beds.append({'rows': [{'x': w + gap, 'y': 0.0, 'd': d}], 'y': d + gap, 'items': [(i, 0.0, 0.0)]})
    if near and len(near) <= len(beds):
        return near
    out = []
    for b in beds:
        moved = []
        for i, x, y in sorted(b['items']):
            tris, x0, y0, z0, _w, _d = info[i]
            dx, dy, dz = x - x0, y - y0, -z0
            moved.append((i, [tuple((c[0] + dx, c[1] + dy, c[2] + dz) for c in t) for t in tris]))
        allx = [c[0] for _i, tr in moved for t in tr for c in t]
        ally = [c[1] for _i, tr in moved for t in tr for c in t]
        cx, cy = (min(allx) + max(allx)) / 2, (min(ally) + max(ally)) / 2
        out.append([(i, [tuple((c[0] - cx, c[1] - cy, c[2]) for c in t) for t in tr]) for i, tr in moved])
    return out


def beds_needed(parts, bed_w, bed_d, gap, margin=None):
    """How many beds these pieces (mm, [(name, colour, tris)]) take when shared out over beds."""
    try:
        return len(split_beds([(n, tr) for n, _c, tr in parts], bed_w, bed_d, gap, margin))
    except Exception:
        return 1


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
# The converter: a strip in the toolbar, and the same as a page in the window
# ---------------------------------------------------------------------------
EDDY_TIPS = {'@cb_scale': "The model scale to convert to. Pick 'Custom' to type your own.",
             '@cb_real_units': "Which real-world units to show: feet and inches, mm, or both.",
             '@cb_model_units': "Which model units to show: mm, inches, or both."}
EDDY_TIPS_END = None

_CONVERTERS = []          # every converter open, so typing in one shows in the others


class ConverterStrip(QWidget):
    def __init__(self, cur, parent=None, page=False, studio_button=False):
        super().__init__(parent)
        self._busy = False
        self.page = page

        def dspin(val, dec, hi, suffix, width):
            s = QDoubleSpinBox()
            s.setDecimals(dec)
            s.setRange(0.0, hi)
            s.setSuffix(suffix)
            s.setValue(val)
            s.setKeyboardTracking(False)
            s.setMinimumWidth(width)
            if not page:
                s.setButtonSymbols(QDoubleSpinBox.NoButtons)
            return s

        def unit_list(options, current):
            cb = QComboBox()
            for text, key in options:
                cb.addItem(text, key)
            i = cb.findData(current)
            cb.setCurrentIndex(i if i >= 0 else len(options) - 1)
            return cb

        self.cb_scale = QComboBox()
        for text, n in SCALES:
            self.cb_scale.addItem(text, n)
        idx = len(SCALES) - 1
        for i, (_, n) in enumerate(SCALES):
            if n is not None and abs(n - cur['scale']) < 1e-9:
                idx = i
        self.cb_scale.setCurrentIndex(idx)
        self.sp_custom = dspin(cur['scale'], 2, 10000.0, "", 60)
        self.sp_custom.setRange(1.0, 10000.0)
        self.sp_custom.setPrefix("1:")
        self.sp_custom.setToolTip("The scale as a number. Picking a scale in the list fills it in; type your own "
                                  "here and the list changes to Custom.")
        self.sp_ft = QSpinBox()
        self.sp_ft.setRange(0, REAL_MAX_FT)          # matches the mm box's limit
        self.sp_ft.setSuffix(" ft")
        self.sp_ft.setKeyboardTracking(False)
        if not page:
            self.sp_ft.setButtonSymbols(QSpinBox.NoButtons)
        self.sp_ft.setMinimumWidth(55)
        self.sp_in = dspin(0.0, 3, 11.999, " in", 70)
        self.sp_real = dspin(cur['real_mm'], 1, REAL_MAX_MM, " mm", 90)
        self.sp_ft.setToolTip("Real-world size: feet")
        self.sp_in.setToolTip("Real-world size: inches")
        self.sp_real.setToolTip("Real-world size in millimetres")
        self.cb_real_units = unit_list(REAL_UNITS, cur.get('real_units'))
        self.sp_model = dspin(0.0, 3, 100000.0, " mm", 85)
        self.sp_model_in = dspin(0.0, 4, 10000.0, " in", 80)
        self.sp_model.setToolTip("Size on the model in millimetres")
        self.sp_model_in.setToolTip("Size on the model in inches")
        self.cb_model_units = unit_list(MODEL_UNITS, cur.get('model_units'))

        if page:
            # each row: its boxes side by side from the left (hidden ones take no room), then the units
            form = QFormLayout(self)
            try:
                form.setRowWrapPolicy(getattr(QFormLayout, 'DontWrapRows', None) or
                                      QFormLayout.RowWrapPolicy.DontWrapRows)
            except Exception:
                pass

            def line(*ws):
                h = QHBoxLayout()
                h.setSpacing(6)
                for w in ws:
                    h.addWidget(w)
                h.addStretch(1)
                return h
            for w in (self.sp_ft, self.sp_in, self.sp_real, self.sp_model, self.sp_model_in, self.sp_custom):
                w.setMinimumWidth(90)
            self.cb_real_units.setToolTip("Which real-world units to show: feet and inches, mm, or both.")
            self.cb_model_units.setToolTip("Which model units to show: mm, inches, or both.")
            form.addRow("Scale:", line(self.cb_scale, self.sp_custom))
            form.addRow("Real size:", line(self.sp_ft, self.sp_in, self.sp_real))
            form.addRow("   show in:", line(self.cb_real_units))
            form.addRow("Model size:", line(self.sp_model, self.sp_model_in))
            form.addRow("   show in:", line(self.cb_model_units))
            note = QLabel("Type in any box and the others follow. Real sizes are the full-size thing; "
                          "model sizes are what you make or print at the scale above.")
            note.setWordWrap(True)
            form.addRow(note)
        else:
            row = QHBoxLayout(self)
            row.setContentsMargins(4, 0, 4, 0)
            row.setSpacing(4)

            def sep():
                line = QFrame()
                line.setFrameShape(QFrame.VLine)
                line.setFrameShadow(QFrame.Sunken)
                row.addWidget(line)
            row.addWidget(QLabel("Scale:"))
            row.addWidget(self.cb_scale)
            row.addWidget(self.sp_custom)
            sep()
            row.addWidget(QLabel("Real:"))
            for w in (self.sp_ft, self.sp_in, self.sp_real, self.cb_real_units):
                row.addWidget(w)
            sep()
            row.addWidget(QLabel("Model:"))
            for w in (self.sp_model, self.sp_model_in, self.cb_model_units):
                row.addWidget(w)
            if studio_button:
                sep()
                b = QPushButton("Studio...")
                b.setToolTip("Opens the %s window: scale objects in the work area, split them into "
                             "pieces, repair and export them (Ctrl+Alt+K)." % PLUGIN_NAME)
                b.clicked.connect(lambda *_: open_studio())
                row.addWidget(b)

        self.cb_real_units.currentIndexChanged.connect(self.units_changed)
        self.cb_model_units.currentIndexChanged.connect(self.units_changed)
        self.units_changed()
        self.cb_scale.currentIndexChanged.connect(self.scale_changed)
        self.sp_custom.valueChanged.connect(self.custom_typed)
        self.sp_ft.valueChanged.connect(lambda *_: self.edited('ftin'))
        self.sp_in.valueChanged.connect(lambda *_: self.edited('ftin'))
        self.sp_real.valueChanged.connect(lambda *_: self.edited('real'))
        self.sp_model.valueChanged.connect(lambda *_: self.edited('model'))
        self.sp_model_in.valueChanged.connect(lambda *_: self.edited('model_in'))
        self.scale_changed()
        _CONVERTERS.append(self)

    def units_changed(self, *_):
        """Shows only the boxes for the units picked. Hidden boxes still keep up,
        so switching back shows the right numbers straight away."""
        r = self.cb_real_units.currentData()
        m = self.cb_model_units.currentData()
        self.sp_ft.setVisible(r in ('ftin', 'both'))
        self.sp_in.setVisible(r in ('ftin', 'both'))
        self.sp_real.setVisible(r in ('mm', 'both'))
        self.sp_model.setVisible(m in ('mm', 'both'))
        self.sp_model_in.setVisible(m in ('in', 'both'))
        update_settings(real_units=r, model_units=m)

    def scale(self):
        n = self.cb_scale.currentData()
        return n if n else self.sp_custom.value()

    def custom_typed(self, v):
        """A scale typed in the box: the list shows it (by name if it has one, else Custom)."""
        if self._busy:
            return
        n = self.cb_scale.currentData()
        if n is None or abs(n - v) > 1e-9:
            j = next((i for i, (_t, x) in enumerate(SCALES) if x is not None and abs(x - v) < 1e-9),
                     len(SCALES) - 1)
            self.cb_scale.blockSignals(True)
            self.cb_scale.setCurrentIndex(j)
            self.cb_scale.blockSignals(False)
        self.edited('real')

    def scale_changed(self, *_):
        n = self.cb_scale.currentData()
        if n:
            self.sp_custom.blockSignals(True)
            self.sp_custom.setValue(n)
            self.sp_custom.blockSignals(False)
        self.edited('real')          # keep the real size, work out the new model size

    def show_values(self, scale, real_mm):
        """Shows another converter's scale and size (no saving, no passing on)."""
        if self._busy:
            return
        self._busy = True
        try:
            idx = len(SCALES) - 1
            for i, (_, n) in enumerate(SCALES):
                if n is not None and abs(n - scale) < 1e-9:
                    idx = i
            self.cb_scale.blockSignals(True)
            self.cb_scale.setCurrentIndex(idx)
            self.cb_scale.blockSignals(False)
            self.sp_custom.blockSignals(True)
            self.sp_custom.setValue(scale)
            self.sp_custom.blockSignals(False)
            ft, inch = mm_to_ft_in(real_mm)
            self.sp_ft.setValue(ft)
            self.sp_in.setValue(inch)
            self.sp_real.setValue(real_mm)
            self.sp_model.setValue(real_mm / scale)
            self.sp_model_in.setValue(real_mm / scale / MM_PER_INCH)
        finally:
            self._busy = False

    def edited(self, which):
        if self._busy:
            return
        self._busy = True
        try:
            n = self.scale()
            if which == 'ftin':
                real = ft_in_to_mm(self.sp_ft.value(), self.sp_in.value())
            elif which == 'real':
                real = self.sp_real.value()
            elif which == 'model':
                real = self.sp_model.value() * n
            else:
                real = self.sp_model_in.value() * MM_PER_INCH * n
            ft, inch = mm_to_ft_in(real)
            if which != 'ftin':
                self.sp_ft.setValue(ft)
                self.sp_in.setValue(inch)
            if which != 'real':
                self.sp_real.setValue(real)
            if which != 'model':
                self.sp_model.setValue(real / n)
            if which != 'model_in':
                self.sp_model_in.setValue(real / n / MM_PER_INCH)
        finally:
            self._busy = False
        update_settings(scale=self.scale(), real_mm=self.sp_real.value())
        for other in list(_CONVERTERS):
            if other is not self:
                try:
                    other.show_values(self.scale(), self.sp_real.value())
                except Exception:          # closed (its window has gone): forget it
                    try:
                        _CONVERTERS.remove(other)
                    except Exception:
                        pass


# ---------------------------------------------------------------------------
# Planning the pieces (the same window as in 3D Print Scaler)
# ---------------------------------------------------------------------------
class PieceCanvas(QWidget):
    """A picture of the parts, each in its piece's colour, outlined where the surfaces fold.
    Click a part to pick it (Ctrl / Shift for more); the mouse wheel zooms in on the pointer;
    drag with the right (or middle) button to move the picture; double-click to fit it again."""

    def __init__(self, dlg):
        super().__init__(dlg)
        self.dlg = dlg
        self.setMinimumSize(200, 180)          # small enough for a narrow window
        self.az = 52.0
        self.el = 32.0                  # negative: looking up from underneath
        self.zoom, self.pan = 1.0, (0.0, 0.0)
        self._drag = None
        self._spin = None
        self.prep = [_prep_part(lf[3]) for lf in dlg.leaves]
        # for the big picture, big triangles are cut smaller so they sort properly
        pts = [q for pp in self.prep for t, _n, _f in pp for q in t]
        span = max(max(q[k] for q in pts) - min(q[k] for q in pts) for k in range(3)) if pts else 1.0
        size = span / 15.0
        for _try in range(5):                  # no more pieces than the picture can draw quickly
            self.big = [_split_big(pp, size) for pp in self.prep]
            if sum(len(b) for b in self.big) <= 30000:
                break
            size *= 1.6
        # the model's middle and size: the picture keeps the same scale and centre however it's turned
        import math
        if pts:
            c3 = tuple((max(q[k] for q in pts) + min(q[k] for q in pts)) / 2.0 for k in range(3))
            self.centre = c3
            self.radius = max(1e-9, max(math.sqrt(sum((q[k] - c3[k]) ** 2 for k in range(3))) for q in pts[::max(1, len(pts) // 5000)]))
        else:
            self.centre, self.radius = (0.0, 0.0, 0.0), 1.0
        self.items = []
        self.boxes = None
        self.moving = False             # while the mouse is turning or moving it: a quick picture
        self._need_view = False
        self._settle_n = 0
        self.view()

    def _start_moving(self):
        """Quick pictures while the mouse moves; the full one a moment after it stops."""
        self.moving = True
        self._settle_n += 1
        n = self._settle_n
        try:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(220, lambda: self._settle(n))
        except Exception:
            pass

    def _settle(self, n):
        if n != self._settle_n or self._spin is not None:
            return
        self.moving = False
        self._need_view = True
        self.update()

    def view(self, fast=False):
        """Works out the picture. fast: a thinned-out one, quick enough to follow the mouse while
        you turn the model (the full one is drawn when you let go)."""
        import math
        D, R, U = _view_axes(self.az, self.el)
        self.axes = (D, R, U)
        items = []
        # the same pieces while moving as when still, so the picture looks the same as it turns
        # (only the smoothing is left off while it moves, which is what makes it quick)
        for i, pp in enumerate(self.big):
            items += _project(pp, D, R, U, i)
        items.sort(key=lambda e: -e[0])
        self.items = items
        if items:
            # frame what's showing (one object on its own fills the picture)
            try:
                vis = [e for e in items if self.dlg.shown(e[1])] or items
            except Exception:
                vis = items
            xs = [x for e in vis for x, _ in e[2]]
            ys = [y for e in vis for _, y in e[2]]
            self.boxes = (min(xs), max(xs), min(ys), max(ys))

    def _map(self):
        # scaled to the model's size and centred on its middle - the same however it's turned,
        # so it turns smoothly in place instead of jumping about
        _D, R, U = self.axes
        c = self.centre
        cx = c[0] * R[0] + c[1] * R[1] + c[2] * R[2]
        cy = -(c[0] * U[0] + c[1] * U[1] + c[2] * U[2])
        w, h = self.width() - 20, self.height() - 20
        sc = min(w, h) / (2.0 * self.radius) * 1.05 * self.zoom
        ox = 10 + w / 2 - cx * sc + self.pan[0]
        oy = 10 + h / 2 - cy * sc + self.pan[1]
        return sc, ox, oy

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPolygonF, QPen, QLinearGradient, QBrush
        from PySide6.QtCore import QPointF, Qt
        if self._need_view:
            self._need_view = False
            self.view(fast=self.moving)
        p = QPainter(self)
        if not self.moving:
            p.setRenderHint(QPainter.Antialiasing)
        g = QLinearGradient(0, 0, 0, self.height())
        g.setColorAt(0.0, QColor(252, 252, 250))
        g.setColorAt(1.0, QColor(222, 226, 230))
        p.fillRect(self.rect(), QBrush(g))
        if not self.items:
            p.drawText(self.rect(), Qt.AlignCenter, "Nothing to show")
            p.end()
            return
        sc, ox, oy = self._map()
        picked = set(self.dlg.picked_rows())
        edge = QPen(QColor(35, 35, 35), 0.9)
        edge_pick = QPen(QColor(0, 0, 0), 1.6)
        quick = max(1, len(self.items) // 25000) if self.moving else 1
        for n_, (_d, i, pts, sh, ed) in enumerate(self.items):
            if quick > 1 and n_ % quick:
                continue
            if not self.dlg.shown(i) and i not in picked:
                continue                           # 1.20: hidden, unless you've picked it (to see it)
            base = self.dlg.colour_of(i)
            if i in picked:
                base = (255, 225, 40)              # the parts you've picked show up bright yellow
            col = QColor(int(base[0] * sh), int(base[1] * sh), int(base[2] * sh))
            p.setBrush(col)
            p.setPen(QPen(col, 0.7))
            p.drawPolygon(QPolygonF([QPointF(ox + x * sc, oy + y * sc) for x, y in pts]))
            if ed:
                p.setPen(edge_pick if i in picked else edge)
                for a, b in ed:
                    p.drawLine(QPointF(ox + a[0] * sc, oy + a[1] * sc), QPointF(ox + b[0] * sc, oy + b[1] * sc))
        p.setPen(QColor(90, 90, 90))
        p.drawText(8, self.height() - 8, "Left-drag: turn   Wheel: zoom   Right-drag: move   Right-click: menu   "
                                         "Double-click: fit   Click: pick   Ctrl+click: pick more   "
                                         "Shift+click: un-pick")
        p.end()

    def _pos(self, ev):
        try:
            q = ev.position()
            return q.x(), q.y()
        except Exception:
            return ev.x(), ev.y()

    def wheelEvent(self, ev):
        if not self.boxes:
            return
        try:
            dy = ev.angleDelta().y()
        except Exception:
            dy = 0
        if not dy:
            return
        mx, my = self._pos(ev)
        sc, ox, oy = self._map()
        wx, wy = (mx - ox) / sc, (my - oy) / sc          # the point under the pointer stays put
        f = 1.15 ** (dy / 120.0)
        self.zoom = max(0.3, min(60.0, self.zoom * f))
        sc2, ox2, oy2 = self._map()
        self.pan = (self.pan[0] + mx - (ox2 + wx * sc2), self.pan[1] + my - (oy2 + wy * sc2))
        self._start_moving()
        self.update()

    def mouseDoubleClickEvent(self, ev):
        self.zoom, self.pan = 1.0, (0.0, 0.0)
        self.update()

    def mouseMoveEvent(self, ev):
        mx, my = self._pos(ev)
        if self._spin is not None:
            x0_, y0_, az0, el0, add, moved = self._spin
            if not moved and abs(mx - x0_) + abs(my - y0_) <= 4:
                return
            self._spin = (x0_, y0_, az0, el0, add, True)
            # left-drag turns the model: across turns it round, up and down tilts it
            self.az = (az0 - (mx - x0_) * 0.45) % 360.0
            self.el = max(-85.0, min(85.0, el0 + (my - y0_) * 0.35))
            self.moving = True
            self._need_view = True           # worked out when it's drawn: only once however many moves
            self.update()
            return
        if self._drag is None:
            return
        self.pan = (self._drag[2] + mx - self._drag[0], self._drag[3] + my - self._drag[1])
        self._start_moving()
        self.update()

    def mouseReleaseEvent(self, ev):
        sp, self._spin = self._spin, None
        if sp is not None:
            if sp[5]:
                self.moving = False
                self._need_view = True         # the full picture again
                self.update()
                try:
                    self.dlg.b_below.setText("Look from above" if self.el < 0 else "Look from below")
                except Exception:
                    pass
            else:
                i = self.part_at(sp[0], sp[1])  # a click, not a turn: pick what's under it
                if i is not None:
                    self.dlg.pick_part(i, sp[4])
            return
        d, self._drag = self._drag, None
        if d is None or len(d) < 5 or not d[4]:
            return
        mx, my = self._pos(ev)
        if abs(mx - d[0]) + abs(my - d[1]) <= 4:
            # a right-click (not a drag): pick the part under the pointer if it isn't picked, then the menu
            i = self.part_at(mx, my)
            if i is not None and i not in set(self.dlg.picked_rows()):
                self.dlg.pick_row(i, False)
            try:
                gp = ev.globalPosition().toPoint()
            except Exception:
                gp = ev.globalPos()
            self.dlg.context_menu(gp)

    def part_at(self, mx, my):
        """The nearest shown part under the pointer, or None."""
        if not self.items:
            return None
        sc, ox, oy = self._map()
        x, y = (mx - ox) / sc, (my - oy) / sc

        def inside(pts):
            (ax, ay), (bx, by), (cx, cy) = pts
            d1 = (x - bx) * (ay - by) - (ax - bx) * (y - by)
            d2 = (x - cx) * (by - cy) - (bx - cx) * (y - cy)
            d3 = (x - ax) * (cy - ay) - (cx - ax) * (y - ay)
            return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))
        for _d, i, pts, _sh, _ed in reversed(self.items):
            if self.dlg.shown(i) and inside(pts):
                return i
        return None

    def mousePressEvent(self, ev):
        if not self.items:
            return
        from PySide6.QtCore import Qt
        mx, my = self._pos(ev)
        try:
            btn = ev.button()
            if btn in (Qt.RightButton, Qt.MiddleButton):
                # the last flag: a right button that doesn't move opens the menu on release
                self._drag = (mx, my, self.pan[0], self.pan[1], btn == Qt.RightButton)
                return
        except Exception:
            pass
        # Ctrl+click picks more, Shift+click un-picks, a plain click picks just that one
        mode = 'only'
        try:
            mods = ev.modifiers()
            if mods & (Qt.ShiftModifier | Qt.AltModifier):
                mode = 'remove'
            elif mods & Qt.ControlModifier:
                mode = 'add'
        except Exception:
            pass
        self._spin = (mx, my, self.az, self.el, mode, False)


COVERING_WORDS = ("tile", "slate", "pantile", "shingle", "corrugated", "sheet", "cladding", "weatherboard")
NOT_COVERING = ("fascia", "barge", "soffit", "finial", "ridge", "hip", "floor", "ceiling")


def covering_partners(leaves):
    """1.44: {part: the parts that belong with it}: a roof slope and the tiles on it, a wall and its cladding. Roof Tiles puts a
    slope and its tiles in a group called 'Tiled - ...'; anything else goes by lying flat on, and over, the other part."""
    out, tied = {}, {}
    for i, lf in enumerate(leaves):
        path = lf[0].split("/")
        for k in range(len(path) - 1):
            if path[k].startswith("Tiled - "):
                tied.setdefault("/".join(path[:k + 1]), []).append(i)
                break
    done = set()
    for rows in tied.values():
        if 1 < len(rows) <= 6:
            done.update(rows)
            for i in rows:
                out.setdefault(i, set()).update(q for q in rows if q != i)
    covers = [i for i, lf in enumerate(leaves) if i not in done and any(w in lf[1].lower() for w in COVERING_WORDS)
              and not any(w in lf[1].lower() for w in NOT_COVERING)]
    if not covers:
        return out
    sub, dot = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2]), lambda a, b: a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
    shape = {}

    def look(i):
        if i not in shape:
            dirs = {}
            for t in leaves[i][3]:
                a, b = sub(t[1], t[0]), sub(t[2], t[0])
                n = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
                L = math.sqrt(dot(n, n))
                if L < 1e-12:
                    continue
                n = tuple(q / L for q in n)
                if (round(n[2], 2), round(n[1], 2), round(n[0], 2)) < (0.0, 0.0, 0.0):
                    n = tuple(-q for q in n)
                q = dirs.setdefault(tuple(round(x, 1) for x in n), [0.0, n])
                q[0] += L
            shape[i] = max(dirs.values(), key=lambda q: q[0])[1] if dirs else None
        return shape[i]
    for i in covers:
        best = None
        for j_, lf in enumerate(leaves):
            if j_ == i or j_ in covers:
                continue
            n = look(j_)
            if n is None or not lf[3]:
                continue
            m = look(i)
            if m is None or abs(dot(n, m)) < 0.94:
                continue
            u = (n[1], -n[0], 0.0) if abs(n[0]) + abs(n[1]) > 1e-3 else (1.0, 0.0, 0.0)
            L = math.sqrt(dot(u, u))
            u = tuple(q / L for q in u)
            v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
            box = lambda k: [(min(q), max(q)) for q in ([dot(p, w) for t in leaves[k][3] for p in t[:3]] for w in (n, u, v))]
            A, B = box(i), box(j_)
            size = max(B[1][1] - B[1][0], B[2][1] - B[2][0], 1e-9)
            if A[0][0] > B[0][1] + 0.02 * size or A[0][1] < B[0][0] - 0.02 * size:
                continue
            over = max(0.0, min(A[1][1], B[1][1]) - max(A[1][0], B[1][0])) * max(0.0, min(A[2][1], B[2][1]) - max(A[2][0], B[2][0]))
            area = (A[1][1] - A[1][0]) * (A[2][1] - A[2][0])
            if area > 0 and over > 0.6 * area and (best is None or over > best[0]):
                best = (over, j_)
        if best:
            out.setdefault(i, set()).add(best[1])
            out.setdefault(best[1], set()).add(i)
    for i in list(out):                                     # both halves of a slope's tiles, by way of the slope
        for q in list(out[i]):
            out[i] |= out.get(q, set()) - {i}
    return out


PLANS_FILE = os.path.join(os.path.dirname(SETTINGS_FILE), ".ingetrazo_scale_studio_plans.json")


def plan_sig(leaves):
    """What a building's plan is kept under: its parts' names and how many faces each has."""
    import hashlib
    return hashlib.md5("|".join("%s:%d" % (lf[0], len(lf[3])) for lf in sorted(leaves, key=lambda q: q[0])).encode("utf-8")).hexdigest()


def kept_plans():
    try:
        with open(PLANS_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def keep_plan(sig, plan):
    """Keeps (or with None, forgets) a building's plan, so it's there after IngeTrazo's been shut. The last 20 are kept."""
    if not sig:
        return
    import time
    d = kept_plans()
    d.pop(sig, None)
    if plan:
        d[sig] = {'plan': plan, 'when': time.time()}
    for k in sorted(d, key=lambda q: (d[q] or {}).get('when', 0) if isinstance(d[q], dict) else 0)[:-20]:
        d.pop(k)
    try:
        with open(PLANS_FILE + ".new", "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(PLANS_FILE + ".new", PLANS_FILE)
    except Exception as e:
        print("Keeping the plan: %s" % e)


class PiecesDialog(QDialog):
    """Shows every part of the selection; you pick parts and put them into print pieces, each
    piece its own colour. Parts in no piece print on their own."""

    def __init__(self, parent, leaves, plan, targets=None, objects=None):
        super().__init__(parent)
        from PySide6.QtWidgets import QTableWidget, QAbstractItemView, QSplitter
        self.setWindowTitle(PLUGIN_NAME + " - Plan the print pieces")
        self.leaves = leaves
        self.pieces = list((plan or {}).get('pieces', []))
        keys = (plan or {}).get('keys', {})
        known = set(k for k, _n, _kd, _t in leaves)
        self.keys = {k: p for k, p in keys.items() if k in known and p in self.pieces}
        # pieces to close the holes in, and which slicer each piece goes to ("" = parts on their own)
        self.close = set((plan or {}).get('close', []))
        # 1.23: pieces you've said print fine as they are - no 'open' warning on them
        self.fine = set((plan or {}).get('fine', []))
        # which printer each piece prints on: {piece: printer key} - not there: the first printer
        self.slicer_of = dict((plan or {}).get('printer', {}))
        # [(printer key, "Printer - Slicer")] - the printer on the 3D print page first (key "")
        self.targets = list(targets or []) or [("", "This printer")]
        self.n_printers = len(self.targets)
        if laser_cut_module() is not None:
            self.targets.append((LASER_KEY, "Laser cutter"))
        # parts you've taken out of the print (still in your model): their keys
        self.skip = set(k for k in (plan or {}).get('skip', []) if k in known)
        # parts already sent to the printer: left out of later prints until you print them again
        self.printed = set(k for k in (plan or {}).get('printed', []) if k in known)
        self._mark_sent = bool((plan or {}).get('mark_sent', True))
        self.sent_to = {k: set(v) for k, v in ((plan or {}).get('sent_to') or {}).items()}      # 1.45: what's gone where
        self.by_printer = bool(self.slicer_of)
        self._state = {}
        self._undo, self._redo, self._restoring = [], [], False
        lay = QVBoxLayout(self)
        self._lay = lay
        # the four steps along the top (filled in at the end, once every button is made)
        self.step_bar = QHBoxLayout()
        lay.addLayout(self.step_bar)
        # several objects selected: work on them one at a time
        self.objects = list(objects or [])          # [(object number, name, [part numbers])]
        self.cur_obj, self.done_objs = None, set()
        self.cb_obj = None
        if len(self.objects) > 1:
            orow = QHBoxLayout()
            orow.addWidget(QLabel("<b>Object:</b>"))
            self.cb_obj = QComboBox()
            self.cb_obj.setToolTip("You selected several objects: pick one to work on just that one - the others are "
                                   "hidden. Plan its pieces and printers, then 'Scale & next' puts it on the gathered "
                                   "bed and moves on to the next object.")
            orow.addWidget(self.cb_obj)
            self.lbl_obj = QLabel()
            orow.addWidget(self.lbl_obj, 1)
            lay.addLayout(orow)
        from PySide6.QtCore import Qt as _Qt
        row = QSplitter(_Qt.Horizontal)           # drag the bars to make the boxes bigger or smaller
        row.setChildrenCollapsible(False)
        row.setHandleWidth(7)
        lay.addWidget(row, 1)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Part", "In group", "Print piece", "Prints on"])
        try:
            self.table.setSelectionBehavior(getattr(QAbstractItemView, 'SelectRows', None) or
                                            QAbstractItemView.SelectionBehavior.SelectRows)
            self.table.setSelectionMode(getattr(QAbstractItemView, 'ExtendedSelection', None) or
                                        QAbstractItemView.SelectionMode.ExtendedSelection)
            self.table.setEditTriggers(getattr(QAbstractItemView, 'NoEditTriggers', None) or
                                       QAbstractItemView.EditTrigger.NoEditTriggers)
            self.table.verticalHeader().setVisible(False)
            self.table.horizontalHeader().setStretchLastSection(True)
        except Exception:
            pass
        self.table.setToolTip("Every part of what you selected. Pick some (Ctrl+click for more, Shift+click to un-pick), then use the "
                              "buttons below.")
        try:
            from PySide6.QtCore import QSize
            self.table.setIconSize(QSize(64, 64))
            self.table.verticalHeader().setDefaultSectionSize(70)
            self.table.setColumnWidth(0, 230)
            self.table.setColumnWidth(1, 140)
        except Exception:
            pass
        from PySide6.QtWidgets import QListWidget
        # 1.19: what you'd hidden comes back too (kept in the plan, and in Save project)
        self.hidden_parts = set(k for k in (plan or {}).get('hidden_parts', []) if k in known)
        self.hidden_pieces = set(n for n in (plan or {}).get('hidden_pieces', []) if n in self.pieces or n == "")
        vsplit = QSplitter(_Qt.Vertical)
        vsplit.setChildrenCollapsible(False)
        vsplit.setHandleWidth(7)
        vsplit.setToolTip("Drag the bar between the parts and the print pieces to make either box bigger.")
        vsplit.addWidget(self.table)
        lower = QWidget()
        left = QVBoxLayout(lower)
        left.setContentsMargins(0, 0, 0, 0)
        lp = QLabel("Print pieces - untick to hide them in the picture, right-click for holes and slicer "
                    "(drag the bar above to make this box bigger):")
        lp.setWordWrap(True)
        left.addWidget(lp)
        self.piece_list = QListWidget()
        self.piece_list.setMinimumHeight(60)
        try:
            from PySide6.QtWidgets import QAbstractItemView as _AIV
            self.piece_list.setSelectionMode(getattr(_AIV, 'ExtendedSelection', None) or
                                             _AIV.SelectionMode.ExtendedSelection)
        except Exception:
            pass
        self.piece_list.setToolTip("Every piece, in its colour, and the parts printing on their own. Untick one "
                                   "to hide it in the picture, so you can see what's behind. (Hidden parts are "
                                   "still printed.)")
        left.addWidget(self.piece_list, 1)
        vsplit.addWidget(lower)
        row.addWidget(vsplit)
        self.canvas = PieceCanvas(self)
        self.canvas.setToolTip("The parts, coloured by the piece they're in (grey: on their own). Click a part to "
                               "pick it - Ctrl+click to pick more, Shift+click to un-pick. Picked parts show yellow.")
        # buttons to look at it from each side, so there's no turning it round with the mouse
        cv_box = QWidget()
        cv_lay = QVBoxLayout(cv_box)
        cv_lay.setContentsMargins(0, 0, 0, 0)
        cv_lay.setSpacing(2)
        vrow = QHBoxLayout()
        vrow.setSpacing(2)
        vrow.addWidget(QLabel("Look from:"))
        for txt, az, el, tip in (("Top", 90.0, 85.0, "Looks straight down on it."),
                                 ("Bottom", 90.0, -85.0, "Looks straight up at its underside."),
                                 ("Front", 90.0, 0.0, "Looks at its front."),
                                 ("Back", 270.0, 0.0, "Looks at its back."),
                                 ("Left", 0.0, 0.0, "Looks at its left end."),
                                 ("Right", 180.0, 0.0, "Looks at its right end."),
                                 ("3D", 52.0, 32.0, "The usual view, from the front left and a little above.")):
            b_ = QPushButton(txt)
            b_.setToolTip(tip)
            b_.setMinimumWidth(44)
            b_.clicked.connect(lambda _c=False, a_=az, e_=el: self.look_from(a_, e_))
            vrow.addWidget(b_)
        b_turn = QPushButton("Turn picture")          # 1.18: up here with the Look from buttons
        b_turn.setToolTip("Turns the picture a quarter of the way round, to see the other side.")
        b_turn.clicked.connect(self.turn)
        vrow.addWidget(b_turn)
        vrow.addStretch(1)
        cv_lay.addLayout(vrow)
        cv_lay.addWidget(self.canvas, 1)
        row.addWidget(cv_box)
        self.hsplit, self.vsplit = row, vsplit
        try:
            sz = load_settings().get('plan_splits') or {}
            row.setSizes([int(x) for x in sz.get('h', [520, 780])])
            vsplit.setSizes([int(x) for x in sz.get('v', [520, 220])])
        except Exception:
            pass

        brow = flow_layout()                   # the buttons wrap onto more lines in a narrow window
        b_new = QPushButton("New piece from picked")
        b_new.setToolTip("Makes a new piece (a new colour) holding the parts you've picked.")
        self.cb_piece = QComboBox()
        self.cb_piece.setToolTip("The piece to add the picked parts to.")
        b_add = QPushButton("Add picked to")
        b_add.setToolTip("Puts the picked parts into the piece chosen beside it.")
        b_out = QPushButton("Print on their own")
        b_out.setToolTip("Takes the picked parts out of their piece, so each prints on its own.")
        b_rest = QPushButton("Everything left: new piece and hide")
        b_rest.setToolTip("Puts every grey part still showing (on its own, not hidden) into one new piece and "
                          "hides it - for when lots of little bits are left that will print fine together.")
        b_rest.clicked.connect(self.rest_piece_and_hide)
        b_holes = QPushButton("Close holes in open pieces")
        b_holes.setToolTip("Every piece marked 'open' (holes - it won't print as a solid) gets its holes closed "
                           "when it's printed. Right-click a piece in the pieces list to do just that one. Your "
                           "model isn't changed.")
        b_holes.clicked.connect(self.close_all_open)
        for w in (b_new, b_add, self.cb_piece, b_out, b_rest, b_holes):
            brow.addWidget(w)
        self.more_box = QWidget()
        more_lay = QVBoxLayout(self.more_box)
        more_lay.setContentsMargins(0, 0, 0, 0)
        more_lay.addLayout(brow)
        brow2 = flow_layout()
        b_kind = QPushButton("A piece for each group")
        b_kind.setToolTip("Quick start: one piece per group the parts are in - all the columns together, all "
                          "the brackets together and so on.")
        b_grp = QPushButton("Pick whole group")
        b_grp.setToolTip("Picks every part in the same group as the parts you've picked (the 'In group' column) - "
                         "pick one bar of a wall, click this, and the whole wall is picked. Then 'Add picked to' "
                         "puts it in another piece, so one group joins another.")
        b_grp.clicked.connect(self.pick_whole_group)
        b_clear = QPushButton("Clear all")
        b_clear.setToolTip("Every part on its own again.")
        self.b_below = QPushButton("Look from below")
        self.b_below.setToolTip("Looks up at the model from underneath (press again to look from above).")
        self.b_below.clicked.connect(self.flip_view)
        b_hide = QPushButton("Hide picked")
        b_hide.setToolTip("Hides the picked parts in the picture (they still print). Tick them again in the list "
                          "to bring them back.")
        b_hide.clicked.connect(self.hide_picked)
        b_showall = QPushButton("Show all")
        b_showall.setToolTip("Shows every part and piece again.")
        b_showall.clicked.connect(self.show_all)
        b_only = QPushButton("\u2714 Print only picked")
        b_only.setToolTip("Prints just the parts you've picked - or the piece picked in the pieces list - and "
                          "nothing else (the rest stay in your model, marked 'not printed'). 'Print all again' "
                          "puts the rest back.")
        b_only.clicked.connect(self.print_only_picked)
        b_stone = QPushButton("Leave out Stone face walls")
        b_stone.setToolTip("Takes out every wall you sent to the Stone face plugin (you print those from Blender), "
                           "so everything else prints from here in one go. 'Print all again' puts them back.")
        b_stone.clicked.connect(self.leave_out_stone)
        b_all = QPushButton("Print all again")
        b_all.setToolTip("Every part prints again (undoes 'Print only picked' and Delete).")
        b_all.clicked.connect(self.print_all_again)
        b_ren = QPushButton("Rename piece...")
        b_ren.setToolTip("Gives the piece chosen above a name of your own (it's the name the slicer shows).")
        self.lbl = QLabel()
        # ---- which printer each piece prints on: a big button for each of your printers
        pbox = QGroupBox("Where does each part go? Pick parts (in the list or picture), then click where they go")
        pbl = QVBoxLayout(pbox)
        brow3 = flow_layout()
        self.printer_buttons_ = []
        for k_, (key, lab) in enumerate(self.targets):
            b_ = QPushButton(lab)
            col = PRINTER_COLOURS[k_ % len(PRINTER_COLOURS)]
            b_.setStyleSheet("QPushButton{background:rgb(%d,%d,%d);color:white;font-weight:bold;"
                             "padding:6px 12px;border-radius:4px}QPushButton:pressed{background:rgb(%d,%d,%d)}"
                             % (col + tuple(int(c * 0.75) for c in col)))
            b_.setToolTip("The picked parts (or the pieces picked in the pieces list) print on %s. Parts not "
                          "in a piece are made into one new piece first.%s" % (
                              lab, " Anything you don't give a printer prints on this one." if k_ == 0 else ""))
            b_.clicked.connect(lambda *_a, key=key: self.send_picked(key))
            brow3.addWidget(b_)
            self.printer_buttons_.append(b_)
        if len(self.targets) > 1:
            self.b_else = QPushButton("Everything else \u25be")
            self.b_else.setStyleSheet("QPushButton{font-weight:bold;padding:6px 12px}")
            self.b_else.setToolTip("Every part you haven't given a printer yet (the pieces with no \u2192 and the "
                                   "grey parts) - pick the printer they all print on. Or just pick them to see them.")
            self.b_else.clicked.connect(lambda *_: self.everything_else_menu(self.b_else))
            brow3.addWidget(self.b_else)
        # then: keep the plan, and keep the plan + Scale + next - all four buttons in one row
        def big(text, col, tip, fn):
            b_ = QPushButton(text)
            b_.setStyleSheet("QPushButton{background:rgb(%d,%d,%d);color:white;font-weight:bold;"
                             "padding:6px 12px;border-radius:4px}QPushButton:pressed{background:rgb(%d,%d,%d)}"
                             % (col + tuple(int(c * 0.75) for c in col)))
            b_.setToolTip(tip)
            b_.clicked.connect(lambda *_a: fn())
            brow3.addWidget(b_)
            return b_
        big("\u2714 Use these pieces", (90, 100, 110), "Keeps this plan now - the window stays open so you can "
            "carry on (the preview and the Pieces page behind show it). 'Done' closes.", self.apply_now)
        big("Scale & next \u25b6", (200, 70, 50), "Puts the object on the gathered bed at the scale on the Scale "
            "page - each piece on its own printer's bed. With several objects selected it's the one picked under "
            "'Object' (the window stays open and moves on to the next one); with one object the window closes and "
            "the preview shows the gathered bed.", self.use_and_scale_next)
        brow3b = flow_layout()
        b_sl_clear = QPushButton("All on %s" % self.targets[0][1].split(" - ")[0])
        b_sl_clear.setToolTip("Puts every piece back on the first printer.")
        b_sl_clear.clicked.connect(self.clear_slicers)
        brow3b.addWidget(b_sl_clear)
        self.cb_byp = QCheckBox("Colour the picture by printer")
        self.cb_byp.setChecked(self.by_printer)
        self.cb_byp.setToolTip("Ticked: each part shows in its printer's colour (the colour of its button). "
                               "Unticked: the piece colours.")
        self.cb_byp.toggled.connect(self.colour_by_printer)
        brow3b.addWidget(self.cb_byp)
        pbl.addLayout(brow3)
        pbl.addLayout(brow3b)
        self.lbl_sl = QLabel()
        self.lbl_sl.setWordWrap(True)
        pbl.addWidget(self.lbl_sl)
        self.b_lasers = []
        self._laser_button(pbl)
        if self.n_printers < 2:
            na = QLabel("Only one printer: to print some pieces on another, save that printer (with its slicer) "
                        "on the 3D print page.")
            na.setWordWrap(True)
            pbl.addWidget(na)
        self.pbox = pbox
        self.send_after = False
        b_ok = QPushButton("Done")
        b_ok.setDefault(True)
        b_ok.setToolTip("Keeps this plan and closes the window: the next export prints these pieces.")
        b_go = QPushButton("Use and send to the printers")
        b_go.setToolTip("Keeps this plan and sends it straight away: each printer's slicer opens once, with its "
                        "own pieces on its own bed.")
        b_go.clicked.connect(self.use_and_send)
        b_cancel = QPushButton("Cancel")
        b_cancel.setToolTip("Closes without keeping changes made since you last pressed 'Use these pieces'.")
        self.b_undo = QPushButton("Undo")
        self.b_undo.setToolTip("Takes back the last change to the pieces (Ctrl+Z). Ctrl+Y puts it back again.")
        self.b_undo.clicked.connect(self.undo)
        self.b_redo = QPushButton("Redo")
        self.b_redo.setToolTip("Puts back what Undo took back (Ctrl+Y).")
        self.b_redo.clicked.connect(self.redo)
        try:
            from PySide6.QtGui import QShortcut, QKeySequence
            for seq, fn in (("Ctrl+Z", self.undo), ("Ctrl+Y", self.redo), ("Ctrl+Shift+Z", self.redo),
                            ("Delete", self.delete_key)):
                sc = QShortcut(QKeySequence(seq), self)
                sc.activated.connect(fn)
        except Exception:
            pass
        for w in (b_kind, b_grp, b_clear, b_ren, self.b_below, b_hide, b_showall, b_only, b_stone, b_all):
            brow2.addWidget(w)
        more_lay.addLayout(brow2)
        self.lbl.setWordWrap(True)
        self._build_steps(b_ok, b_go, b_cancel)
        b_new.clicked.connect(self.new_piece)
        b_add.clicked.connect(self.add_to)
        b_out.clicked.connect(self.take_out)
        b_kind.clicked.connect(self.by_kind)
        b_clear.clicked.connect(self.clear_all)
        b_ren.clicked.connect(self.rename)
        b_ok.clicked.connect(self.accept)
        b_cancel.clicked.connect(self.reject)
        self.table.itemSelectionChanged.connect(self.with_coverings)
        self.table.itemSelectionChanged.connect(self.canvas.update)
        self._pick_source, self._syncing = 'parts', False
        self.table.itemSelectionChanged.connect(self.parts_picked)
        self.piece_list.itemSelectionChanged.connect(self.piece_list_picked)
        try:
            self.table.viewport().installEventFilter(self)
            self.piece_list.viewport().installEventFilter(self)
        except Exception:
            pass
        self.table.itemChanged.connect(self.part_ticked)
        self.piece_list.itemChanged.connect(self.piece_ticked)
        try:
            pol = _qt('ContextMenuPolicy', 'CustomContextMenu')
            self.table.setContextMenuPolicy(pol)
            self.table.customContextMenuRequested.connect(
                lambda pos: self.context_menu(self.table.viewport().mapToGlobal(pos)))
            self.piece_list.setContextMenuPolicy(pol)
            self.piece_list.customContextMenuRequested.connect(
                lambda pos: self.piece_menu(self.piece_list.itemAt(pos), self.piece_list.viewport().mapToGlobal(pos)))
        except Exception:
            pass
        try:
            from PySide6.QtWidgets import QApplication
            scr = QApplication.primaryScreen().availableGeometry()
            self.resize(int(scr.width() * 0.85), int(scr.height() * 0.85))
            self.setSizeGripEnabled(True)
        except Exception:
            pass
        if self.cb_obj is not None:
            self.fill_objects()
            self.cb_obj.currentIndexChanged.connect(self.object_picked)
            self.cb_obj.setCurrentIndex(0)                # start with all of them (pick one to work on it alone)
        _refresh0 = self.refresh

        def _refresh(*a, **k):
            try:
                self._apply_mode()
            except Exception as e:
                print("%s: %s" % (PLUGIN_NAME, e))
            r_ = _refresh0(*a, **k)
            try:
                self.update_steps()
            except Exception as e:
                print("%s: %s" % (PLUGIN_NAME, e))
            return r_
        self.refresh = _refresh
        self.refresh()

    # ---- the steps: 1 Choose & join, 2 Printer, 3 Send
    STEPS = ("1  Choose && join", "2  Machine", "3  Send")
    MODES = (('joined', "Just my joined pieces", "Only the pieces you've joined go to the printer; every part on "
              "its own stays at home (still in your model). Keeps up as you join more."),
             ('all', "Everything", "Every part goes: your joined pieces, and every other part on its own."),
             ('picked', "Only what I've picked", "Pick parts in the list or picture (or a piece in the pieces "
              "list) first, then click this: just those go."))

    def _build_steps(self, b_ok, b_go, b_cancel):
        from PySide6.QtWidgets import QStackedWidget, QButtonGroup, QFrame

        def big(text, tip, fn, col=(46, 125, 80)):
            b_ = QPushButton(text)
            b_.setStyleSheet("QPushButton{background:rgb(%d,%d,%d);color:white;font-weight:bold;font-size:11pt;"
                             "padding:8px 16px;border-radius:5px}QPushButton:pressed{background:rgb(%d,%d,%d)}"
                             % (col + tuple(int(c * 0.75) for c in col)))
            b_.setToolTip(tip)
            b_.clicked.connect(lambda *_a: fn())
            return b_

        def plain(text, tip, fn):
            b_ = QPushButton(text)
            b_.setToolTip(tip)
            b_.clicked.connect(lambda *_a: fn())
            return b_

        def head(text):
            l_ = QLabel(text)
            l_.setWordWrap(True)
            return l_
        if not hasattr(self, 'send_mode'):
            self.send_mode = 'picked' if self.skip else 'all'
        # the step buttons along the top
        grp = QButtonGroup(self)
        grp.setExclusive(True)
        self.step_btns = []
        for i, t in enumerate(self.STEPS):
            if i:
                arr = QLabel("▶")
                arr.setStyleSheet("color:#888")
                self.step_bar.addWidget(arr)
            b_ = QPushButton(t)
            b_.setCheckable(True)
            b_.setStyleSheet("QPushButton{padding:6px 14px;font-size:10pt}QPushButton:checked{font-weight:bold;"
                             "background:#cfe3f7;border:2px solid #5b8fc7;border-radius:4px}")
            try:
                f_ = b_.font()
                f_.setBold(True)
                f_.setPointSizeF(max(f_.pointSizeF(), 10.0))
                from PySide6.QtGui import QFontMetrics
                b_.setMinimumWidth(QFontMetrics(f_).horizontalAdvance(t.replace("&&", "&")) + 40)
            except Exception:
                pass
            grp.addButton(b_, i)
            self.step_bar.addWidget(b_)
            self.step_btns.append(b_)
        self.step_bar.addStretch(1)
        self.b_undo.setMaximumWidth(70)
        self.b_redo.setMaximumWidth(70)
        self.step_bar.addWidget(self.b_undo)
        self.step_bar.addWidget(self.b_redo)
        grp.idClicked.connect(self.go_step)
        self.step_stack = QStackedWidget()
        try:
            self.step_stack.setFrameShape(getattr(QFrame, 'StyledPanel', None) or QFrame.Shape.StyledPanel)
        except Exception:
            pass
        self.step_text = []
        # 1 Choose & join
        w1 = QWidget()
        l1 = QVBoxLayout(w1)
        l1.addWidget(head("<b>Join the parts that print together</b> - pick them in the list or the picture "
                          "(Ctrl+click for more, Shift+click a range), then <b>Join into ONE piece</b>. Each piece "
                          "prints as one, in its own colour. With nothing picked, it joins everything that's going."))
        r1 = QHBoxLayout()
        r1.addWidget(big("➕ Join into ONE piece", "The picked parts (or, with nothing picked, everything "
                         "that's going) become one piece that prints as one.", self.join_one))
        r1.addWidget(plain("Each on its own", "The picked parts (or, with nothing picked, all of them) print "
                           "on their own again.", self.each_own))
        r1.addWidget(plain("Pick whole group", "Picks every part in the same group as the parts you've picked.",
                           self.pick_whole_group))
        r1.addWidget(plain("A piece for each group", "One piece for each group the parts are in.", self.by_kind))
        r1.addWidget(plain("Rename piece...", "A name of your own for the piece picked in the pieces list (the "
                           "name the slicer shows).", self.rename))
        r1.addStretch(1)
        l1.addLayout(r1)
        r1b = QHBoxLayout()
        r1b.addWidget(QLabel("<b>What goes to the printer:</b>"))
        self.mode_btns = {}
        mgrp = QButtonGroup(self)
        mgrp.setExclusive(True)
        for key_, lab_, tip_ in self.MODES:
            rb = QRadioButton(lab_)
            rb.setToolTip(tip_)
            rb.clicked.connect(lambda _c=False, k_=key_: self.set_mode(k_))
            mgrp.addButton(rb)
            r1b.addWidget(rb)
            self.mode_btns[key_] = rb
        self.b_unprint = plain("Print the printed ones again", "Parts you've marked as printed are left out of "
                               "later prints - this puts them all back.", self.unmark_printed)
        r1b.addWidget(self.b_unprint)
        # 1.29: easy to find here too (it's also under More tools)
        self.b_stone1 = plain("Leave out Stone face walls", "Takes out every wall you sent to the Stone face plugin "
                              "(you print those from Blender), so everything else prints from here.",
                              self.leave_out_stone)
        r1b.addWidget(self.b_stone1)
        try:
            self.b_stone1.setVisible(any(k in STONE_KEYS for k, _n, _kd, _t in self.leaves))
        except Exception:
            pass
        self.tie_covers = bool(load_settings().get('plan_tie_covers', True))
        try:
            self.partners = covering_partners(self.leaves)
        except Exception as e:
            print("Tiles with their roof: %s" % e)
            self.partners = {}
        self.ck_tie = QCheckBox("Pick a roof and its tiles together")
        self.ck_tie.setToolTip("Click the roof slope or its tiles and you get both (and a wall with its cladding), so they join, print or go to the "
                               "laser as one. Untick it to do them apart - tiles in resin, say.")
        self.ck_tie.setChecked(self.tie_covers)

        def tie_(on):
            self.tie_covers = bool(on)
            update_settings(plan_tie_covers=bool(on))
        self.ck_tie.toggled.connect(tie_)
        self.ck_tie.setVisible(bool(self.partners))
        r1b.addWidget(self.ck_tie)
        r1b.addStretch(1)
        l1.addLayout(r1b)
        self.step_text.append(head(""))
        l1.addWidget(self.step_text[0])
        # 2 Printer
        w2 = QWidget()
        l2 = QVBoxLayout(w2)
        self._build_machine(l2)
        l2.addWidget(self.pbox)
        self.step_text.append(head(""))
        l2.addWidget(self.step_text[1])
        # 3 Send
        w3 = QWidget()
        l3 = QVBoxLayout(w3)
        self.step_text.append(head(""))
        l3.addWidget(self.step_text[2])
        self.lot_box = QGroupBox("Send one lot now, and come back for the others when you like (this window stays open)")
        lb_ = QHBoxLayout(self.lot_box)
        self.lot_btns = []
        for n_, (k_, lab_) in enumerate(self.targets):
            b_ = QPushButton(lab_.split(" - ")[0])
            c_ = PRINTER_COLOURS[n_ % len(PRINTER_COLOURS)]
            b_.setStyleSheet("QPushButton{background:rgb(%d,%d,%d);color:white;font-weight:bold;font-size:11pt;padding:8px 18px;border-radius:5px}"
                             "QPushButton:disabled{background:#b9bdc4;color:#444}" % tuple(c_[:3]))
            b_.clicked.connect(lambda _=False, k=k_: self.send_lot(k))
            lb_.addWidget(b_)
            self.lot_btns.append((k_, b_))
        lb_.addStretch(1)
        l3.addWidget(self.lot_box)
        r3 = QHBoxLayout()
        self.b_only_joined4 = big("Just my joined pieces", "Leaves out every part on its own, so only the pieces "
                                  "you joined go to the printer.", lambda: self.set_mode('joined'), col=(40, 110, 160))
        r3.addWidget(self.b_only_joined4)
        b_go.setText("➤ Send to the printer")
        b_go.setStyleSheet("QPushButton{background:rgb(120,60,160);color:white;font-weight:bold;font-size:11pt;"
                           "padding:8px 18px;border-radius:5px}")
        b_ok.setText("Done for now (keep the plan)")
        r3.addWidget(b_go)
        self.cb_mark = QCheckBox("Mark as printed when sent")
        self.cb_mark.setChecked(bool(getattr(self, '_mark_sent', True)))
        self.cb_mark.setToolTip("Ticked: what you send is marked 'printed', so next time it's left out "
                                "automatically - you just carry on with the rest.")
        r3.addWidget(self.cb_mark)
        self.b_go = b_go
        self.b_mark_now = plain("Mark these as printed", "Marks everything that's going now as printed (without "
                           "sending) - for things you printed another way.", self.mark_printed)
        r3.addWidget(self.b_mark_now)
        r3.addWidget(b_ok)
        self.b_close_open = plain("Close holes in open pieces", "Any piece marked 'open' (it won't print as a solid) "
                           "gets its holes closed when it's printed. Your model isn't changed.", self.close_all_open)
        r3.addWidget(self.b_close_open)
        r3.addStretch(1)
        l3.addLayout(r3)
        for w_ in (w1, w2, w3):
            self.step_stack.addWidget(w_)
        self._lay.addWidget(self.step_stack)
        self._lay.addWidget(self.lbl)
        nav = QHBoxLayout()
        self.b_more = QPushButton("More tools ▾")
        self.b_more.setCheckable(True)
        self.b_more.setToolTip("Every other tool: add to a piece, take out, hide, turn the picture, look from below...")
        self.b_more.toggled.connect(self._show_more)
        nav.addWidget(self.b_more)
        nav.addStretch(1)
        self.b_back = QPushButton("◀ Back")
        self.b_back.clicked.connect(lambda: self.go_step(self.step_stack.currentIndex() - 1))
        self.b_next = QPushButton("Next ▶")
        self.b_next.setStyleSheet("QPushButton{font-weight:bold;padding:5px 16px}")
        self.b_next.clicked.connect(lambda: self.go_step(self.step_stack.currentIndex() + 1))
        nav.addWidget(self.b_back)
        nav.addWidget(self.b_next)
        nav.addWidget(b_cancel)
        self._lay.addLayout(nav)
        self.more_box.setVisible(False)
        self._lay.addWidget(self.more_box)
        self.set_machine(self.machine, quiet=True)
        self.go_step(0)

    # ---- 1.30: what it's being made on
    def _build_machine(self, l2):
        from PySide6.QtWidgets import QButtonGroup
        self.laser_mod = laser_cut_module()
        self.machine = (self.laser_mod.load_settings().get('plan_all_on', 'print')
                        if self.laser_mod is not None else 'print')
        self.laser_after = False
        row = QHBoxLayout()
        row.addWidget(QLabel("<b>What are you making it on?</b>"))
        self.mach_btns = {}
        grp = QButtonGroup(self)
        grp.setExclusive(True)
        for k, lab, tip in (("print", "Printer, or some of each", "Pick which parts go to each printer and which go to the laser."),
                            ("laser", "All on the laser", "The pieces are laid out flat on sheets for a laser cutter, "
                             "with bricks scored on and joints at the corners."),
                            ("cnc", "All on the CNC (experimental)", "Nobody has cut with this yet, so try a small piece on scrap first. The pieces are laid out flat on sheets for a CNC router, with "
                             "round notches in the inside corners.")):
            b_ = QPushButton(lab)
            b_.setCheckable(True)
            b_.setToolTip(tip)
            b_.setStyleSheet("QPushButton{padding:7px 16px;font-size:10pt;font-weight:bold}QPushButton:checked{"
                             "background:#d9ead3;border:2px solid #4b8b3b;border-radius:4px}")
            b_.clicked.connect(lambda _c=False, k_=k: self.set_machine(k_))
            grp.addButton(b_)
            row.addWidget(b_)
            self.mach_btns[k] = b_
        row.addStretch(1)
        self.mach_row = QWidget()
        self.mach_row.setLayout(row)
        row.setContentsMargins(0, 0, 0, 0)
        l2.addWidget(self.mach_row)
        self.mach_row.setVisible(self.laser_mod is not None)
        self.cutbox = QWidget()
        cv = QVBoxLayout(self.cutbox)
        cv.setContentsMargins(0, 0, 0, 0)
        r = QHBoxLayout()
        r.addWidget(QLabel("Material"))
        self.cb_cut_mat = QComboBox()
        self.cb_cut_mat.setToolTip("Your tested materials (from 3D Laser Cut's My materials), then the usual ones.")
        r.addWidget(self.cb_cut_mat, 1)
        r.addWidget(QLabel("Thickness"))
        self.sp_cut_t = QDoubleSpinBox()
        self.sp_cut_t.setRange(0.2, 12.0)
        self.sp_cut_t.setDecimals(2)
        self.sp_cut_t.setSingleStep(0.1)
        self.sp_cut_t.setSuffix(" mm")
        r.addWidget(self.sp_cut_t)
        r.addWidget(QLabel("Sheet or bed"))
        self.cb_cut_bed = QComboBox()
        r.addWidget(self.cb_cut_bed, 1)
        self.lbl_bit = QLabel("Cutter width")
        r.addWidget(self.lbl_bit)
        self.sp_cut_bit = QDoubleSpinBox()
        self.sp_cut_bit.setRange(0.2, 12.0)
        self.sp_cut_bit.setDecimals(3)
        self.sp_cut_bit.setSuffix(" mm")
        r.addWidget(self.sp_cut_bit)
        cv.addLayout(r)
        r = QHBoxLayout()
        self.ck_cut_base = QCheckBox("Base the walls drop into")
        self.ck_cut_stones = QCheckBox("Corner tabs look like corner stones")
        self.ck_cut_stack = QCheckBox("Chimneys in layers with a tongue")
        for w_ in (self.ck_cut_base, self.ck_cut_stones, self.ck_cut_stack):
            r.addWidget(w_)
        r.addStretch(1)
        cv.addLayout(r)
        self.lbl_cut = QLabel("")
        self.lbl_cut.setWordWrap(True)
        cv.addWidget(self.lbl_cut)
        r = QHBoxLayout()
        self.b_cut_now = QPushButton("\u27a4 Make the cutting sheets")
        self.b_cut_now.setToolTip("Opens 3D Laser Cut with these pieces laid out on sheets.")
        self.b_cut_now.setStyleSheet("QPushButton{background:#4b8b3b;color:white;font-weight:bold;font-size:11pt;padding:7px 18px;border-radius:4px}")
        self.b_cut_now.clicked.connect(lambda: self.b_go.click())
        r.addWidget(self.b_cut_now)
        r.addWidget(QLabel("Opens 3D Laser Cut with these pieces laid out, ready to check."))
        r.addStretch(1)
        cv.addLayout(r)
        l2.addWidget(self.cutbox)
        if self.laser_mod is None:
            self.cutbox.setVisible(False)
            return
        m = self.laser_mod
        lst = dict(m.DEFAULTS)
        lst.update((k, v) for k, v in m.load_settings().items() if k in m.DEFAULTS)
        self._cut = lst
        self.sp_cut_bit.setValue(float(lst['bit']))
        self.ck_cut_base.setChecked(bool(lst['base']))
        self.ck_cut_stones.setChecked(bool(lst['quoins']))
        self.ck_cut_stack.setChecked(bool(lst['stacks']))
        for lab, wh in m.LASER_BEDS:
            if wh is not None:
                self.cb_cut_bed.addItem(lab, (lab, wh[0], wh[1]))
        self.fill_cut_materials()
        self.cb_cut_mat.currentIndexChanged.connect(self.cut_material_picked)
        self.sp_cut_t.valueChanged.connect(lambda *_: self.update_cut_text())
        self.cb_cut_bed.currentIndexChanged.connect(lambda *_: self.update_cut_text())

    def fill_cut_materials(self):
        """Your tested materials for this machine first, then the usual woods and cards."""
        m = self.laser_mod
        want = m.load_settings().get('my_material') or self._cut.get('main_mat')
        self.cb_cut_mat.blockSignals(True)
        self.cb_cut_mat.clear()
        cnc = self.machine == 'cnc'
        for nm, d in m.my_materials().items():
            if (d.get('machine', 'laser') == 'cnc') == cnc:
                self.cb_cut_mat.addItem(nm + "  (tested)", ('mine', nm))
        for lab, _th, _rgb in m.MATERIALS:
            if lab != "My own":
                self.cb_cut_mat.addItem(lab, ('usual', lab))
        self.cb_cut_mat.addItem("Something else (type its thickness)", ('usual', "My own"))
        for i in range(self.cb_cut_mat.count()):
            if self.cb_cut_mat.itemData(i)[1] == want:
                self.cb_cut_mat.setCurrentIndex(i)
                break
        self.cb_cut_mat.blockSignals(False)
        self.cut_material_picked(start=True)

    def _cut_bed(self, name, w, h):
        for i in range(self.cb_cut_bed.count()):
            d = self.cb_cut_bed.itemData(i)
            if abs(d[1] - w) < 0.5 and abs(d[2] - h) < 0.5:
                self.cb_cut_bed.setCurrentIndex(i)
                return
        self.cb_cut_bed.addItem("%g x %g mm sheet" % (w, h), ("My own size", float(w), float(h)))
        self.cb_cut_bed.setCurrentIndex(self.cb_cut_bed.count() - 1)

    def cut_material_picked(self, *_, start=False):
        m = self.laser_mod
        how, nm = self.cb_cut_mat.currentData()
        if how == 'mine':
            d = m.my_materials().get(nm, {})
            self.sp_cut_t.setValue(float(d.get('thick', self._cut['thick'])))
            self._cut_bed(d.get('bed'), float(d.get('sheet_w', 400.0)), float(d.get('sheet_h', 400.0)))
            if d.get('bit'):
                self.sp_cut_bit.setValue(float(d['bit']))
        else:
            th = dict((q[0], q[1]) for q in m.MATERIALS).get(nm)
            self.sp_cut_t.setValue(float(th if th is not None else self._cut['thick']))
            if start:
                self._cut_bed(self._cut['bed'], float(self._cut['sheet_w']), float(self._cut['sheet_h']))
        self.update_cut_text()

    def cut_options(self):
        """What was picked here, as 3D Laser Cut's settings."""
        m = self.laser_mod
        how, nm = self.cb_cut_mat.currentData()
        o = {'machine': self.machine, 'my_material': None}
        if how == 'mine':
            o.update((k, v) for k, v in m.my_materials().get(nm, {}).items() if k in m.MAT_KEYS)
            o['machine'] = self.machine
            o['my_material'] = nm
            o['main_mat'] = m.my_materials().get(nm, {}).get('main_mat', "My own")
        else:
            o['main_mat'] = nm
            o['slot'] = 0.0                                # that was another wood's test
            for k in ('score_power', 'score_speed', 'cut_power', 'cut_speed'):
                o[k] = 0.0
        bed = self.cb_cut_bed.currentData()
        o.update(thick=self.sp_cut_t.value(), bed=bed[0], sheet_w=bed[1], sheet_h=bed[2], bit=self.sp_cut_bit.value(),
                 base=self.ck_cut_base.isChecked(), quoins=self.ck_cut_stones.isChecked(),
                 stacks=self.ck_cut_stack.isChecked())
        return o

    def update_cut_text(self):
        if self.laser_mod is None or self.machine == 'print':
            return
        o = self.cut_options()
        if self.machine == 'cnc':
            t = "Corners get finger joints with a round notch for the cutter. Your CNC program allows for its width."
        elif o.get('my_material'):
            t = "Tested: burn width %.2f mm" % float(o.get('kerf', 0.1))
            if o.get('slot'):
                t += ", grips in a %.1f mm slot" % float(o['slot'])
            pt = self.laser_mod.power_text(o)
            t += ("; " + pt) if pt else ""
            t += "."
        else:
            t = ("Not tested yet - cut the test sheet in 3D Laser Cut first (page 7, Testing), then save the wood "
                 "on its page 1 and it shows here.")
        self.lbl_cut.setText(t)

    def set_machine(self, k, quiet=False):
        if self.laser_mod is None:
            k = 'print'
        if k not in self.mach_btns:
            k = 'print'
        was, self.machine = self.machine, k
        self.mach_btns[k].setChecked(True)
        pr = k == 'print'
        self.pbox.setVisible(pr)
        self.cutbox.setVisible(not pr)
        for w_ in (self.lbl_bit, self.sp_cut_bit):
            w_.setVisible(k == 'cnc')
        for w_ in (self.cb_mark, self.b_mark_now, self.b_close_open):
            w_.setVisible(pr)
        self.b_go.setText("\u27a4 Send to the printer" if pr else "\u27a4 Make the cutting sheets")
        self.b_go.setToolTip("Keeps this plan and sends it straight away: each printer's slicer opens once, with its "
                             "own pieces on its own bed." if pr else
                             "Keeps this plan and opens 3D Laser Cut with these pieces laid out on sheets.")
        if not pr and self.laser_mod is not None and (was != k or not quiet):
            self.fill_cut_materials()
        elif not pr:
            self.update_cut_text()
        if not quiet:
            try:
                self.laser_mod.save_settings(plan_all_on=k)
            except Exception:
                pass
            self.update_steps()

    def _show_more(self, on):
        self.more_box.setVisible(bool(on))
        self.b_more.setText("More tools ▴" if on else "More tools ▾")

    def go_step(self, i):
        i = max(0, min(len(self.STEPS) - 1, int(i)))
        self.step_stack.setCurrentIndex(i)
        for k, b_ in enumerate(self.step_btns):
            b_.setChecked(k == i)
        self.b_back.setEnabled(i > 0)
        self.b_next.setVisible(i < len(self.STEPS) - 1)
        try:
            self.update_steps()
        except Exception:
            pass

    def _apply_mode(self):
        """'Just my joined pieces' keeps up as you join: every part not in a piece stays at home."""
        done = set(getattr(self, 'printed', ()))
        if getattr(self, 'send_mode', None) == 'joined':
            self.skip = set(self.leaves[i][0] for i in range(len(self.leaves))
                            if self.keys.get(self.leaves[i][0]) not in self.pieces) | done
        elif getattr(self, 'send_mode', None) == 'all':
            self.skip = done

    def set_mode(self, mode):
        if mode == 'picked':
            self.print_only_picked()        # sets the mode if anything's picked
            if getattr(self, 'send_mode', None) != 'picked':
                self.update_steps()          # nothing picked: the buttons go back to how they were
            return
        if mode == 'joined' and not any(self.keys.get(k) in self.pieces for k, _n, _kd, _t in self.leaves):
            self.lbl.setText("No pieces joined yet - pick some parts and click 'Join into ONE piece' first.")
            self.update_steps()
            return
        self.send_mode = mode
        self.table.clearSelection()
        self.refresh()

    def print_only_joined(self):
        self.set_mode('joined')

    def _printed_rows(self):
        return [i for i in range(len(self.leaves)) if self.leaves[i][0] not in self.skip]

    def join_one(self):
        rows = self.picked_rows() or self._printed_rows()
        if not rows:
            self.lbl.setText("Nothing to join - pick some parts first.")
            return
        name = self.name_new_piece(rows)
        self.pieces.append(name)
        for r in rows:
            self.keys[self.leaves[r][0]] = name
            if getattr(self, 'send_mode', None) == 'picked':
                self.skip.discard(self.leaves[r][0])     # what you join, you mean to print
        self.table.clearSelection()
        self.refresh(name)
        self.lbl.setText("✔ Joined %d part%s into one piece: '%s'. It prints as one."
                         % (len(rows), "" if len(rows) == 1 else "s", name))

    def each_own(self):
        rows = self.picked_rows() or list(range(len(self.leaves)))
        for r in rows:
            self.keys.pop(self.leaves[r][0], None)
        self.table.clearSelection()
        self.refresh()
        self.lbl.setText("%d part%s will print on %s own." % (len(rows), "" if len(rows) == 1 else "s",
                                                           "its" if len(rows) == 1 else "their"))

    def update_steps(self):
        if not hasattr(self, 'step_text'):
            return
        rows = self._printed_rows()
        n_all, n_pr = len(self.leaves), len(rows)
        out_ = n_all - n_pr
        lz_ = set(self.laser_rows()) if getattr(self, 'machine', 'print') == 'print' else set()
        rows = [r_ for r_ in rows if r_ not in lz_]
        if getattr(self, 'machine', 'print') == 'print' and hasattr(self, 'b_go'):
            if hasattr(self, 'lot_btns'):
                self.lot_buttons()
            self.b_go.setText("\u27a4 Send everything where it goes" if (lz_ and not self.laser_gone() and rows) or len(set(self.slicer_of.get(self.piece_of(q_), '') for q_ in rows)) > 1 else "\u27a4 Send to the printer")
            self.b_go.setToolTip("Each printer's slicer opens with its own pieces, then 3D Laser Cut opens with the laser ones." if lz_ and rows else
                                 "Keeps this plan and sends it straight away: each printer's slicer opens once, with its own pieces on its own bed.")
            self.b_go.setEnabled(bool(rows) or not lz_)
        elif hasattr(self, 'b_go'):
            self.b_go.setEnabled(True)
            if hasattr(self, 'lot_box'):
                self.lot_box.setVisible(False)
        for b_ in getattr(self, 'b_lasers', []):
            b_.setText("\u27a4 Send just the %d laser part%s for now" % (len(lz_), "" if len(lz_) == 1 else "s") if rows else
                       "\u27a4 Open the %d laser part%s in 3D Laser Cut" % (len(lz_), "" if len(lz_) == 1 else "s"))
            b_.setVisible(bool(lz_))
        mem, loose = {}, 0
        for r in rows:
            p_ = self.keys.get(self.leaves[r][0])
            if p_ in self.pieces:
                mem[p_] = mem.get(p_, 0) + 1
            else:
                loose += 1
        bits = ["'%s' (%d part%s)" % (p_, c, "" if c == 1 else "s") for p_, c in mem.items()]
        if loose:
            bits.append("%d part%s on %s own" % (loose, "" if loose == 1 else "s", "its" if loose == 1 else "their"))
        n_files = len(mem) + loose
        for key_, rb in getattr(self, 'mode_btns', {}).items():
            rb.blockSignals(True)
            rb.setChecked(key_ == getattr(self, 'send_mode', 'all'))
            rb.blockSignals(False)
        n_done = len(getattr(self, 'printed', ()))
        stay = (", %d part%s staying at home" % (out_, "" if out_ == 1 else "s")) if out_ else ""
        if n_done:
            stay += " (%d printed already)" % n_done
        try:
            self.b_unprint.setVisible(bool(n_done))
        except Exception:
            pass
        self.step_text[0].setText("<b>%d piece%s will be sent%s:</b> %s" % (
            n_files, "" if n_files == 1 else "s", stay, ", ".join(bits) or "nothing"))
        try:
            ps = self.printer_summary()
        except Exception:
            ps = ""
        self.step_text[1].setText("Pick parts (or a piece in the pieces list), then click the printer or the laser they go "
                                  "to. Anything you don't give one prints on the first printer.   %s" % ps)
        cut_ = getattr(self, 'machine', 'print') != 'print'
        if cut_:
            self.step_text[1].setText("Every piece is laid out flat. Joined pieces are cut as one where they lie flat "
                                      "together (a gable on its wall), the rest are cut separately and glued.")
            ps = "On the %s in %s, %.2f mm thick" % (
                "laser cutter" if self.machine == 'laser' else "CNC router",
                self.cb_cut_mat.currentText().replace("  (tested)", ""), self.sp_cut_t.value())
        warn = ""
        if loose and mem and not cut_:
            warn = ("<br><span style='color:#b03a00'><b>The %d part%s on %s own will go to the printer too.</b> "
                    "To send just your joined pieces, click <b>Just my joined pieces</b>.</span>"
                    % (loose, "" if loose == 1 else "s", "its" if loose == 1 else "their"))
        try:
            self.b_only_joined4.setVisible(bool(loose and mem and getattr(self, "machine", "print") == "print"))
        except Exception:
            pass
        self.step_text[2].setText("<b>Ready to %s %d piece%s:</b> %s%s.%s"
                                  % ("cut" if cut_ else "send", n_files, "" if n_files == 1 else "s", ", ".join(bits) or "nothing",
                                     ("   " + ps) if ps else "", warn) +
                                  (("<br><b>%d part%s for the laser</b> - " + ("already sent.%.0s%.0s" if self.laser_gone() else "%s open%s in 3D Laser Cut after that.")) % (
                                      len(lz_), "" if len(lz_) == 1 else "s", "it" if len(lz_) == 1 else "they", "s" if len(lz_) == 1 else "") if lz_ else ""))

    def colour_of(self, i):
        if self.leaves[i][0] in getattr(self, 'skip', ()):
            return (95, 95, 95)                  # left out of the print: dark grey
        p = self.keys.get(self.leaves[i][0])
        if getattr(self, 'by_printer', False):
            return self.printer_colour(self.slicer_of.get(p if p in self.pieces else "", ""))
        return piece_colour(self.pieces.index(p)) if p in self.pieces else LOOSE_COLOUR

    def printer_colour(self, key):
        keys = [k for k, _l in self.targets]
        return PRINTER_COLOURS[(keys.index(key) if key in keys else 0) % len(PRINTER_COLOURS)]

    def colour_by_printer(self, on):
        self.by_printer = bool(on)
        self.refresh()

    def with_coverings(self, *_):
        """A slope brings its tiles along, whichever of them was picked, in the list or the picture."""
        if getattr(self, '_tying', False) or not getattr(self, 'partners', None) or not self.tie_covers:
            return
        rows = set(self.picked_rows())
        came = rows - getattr(self, '_was_picked', set())
        gone = getattr(self, '_was_picked', set()) - rows
        self._tying = True
        try:
            from PySide6.QtCore import QItemSelectionModel
            sm, F = self.table.selectionModel(), QItemSelectionModel.SelectionFlag
            for i in came:
                for q in self.partners.get(i, ()):
                    if q not in rows and self.shown(q):
                        sm.select(self.table.model().index(q, 0), F.Select | F.Rows)
                        rows.add(q)
            for i in gone - came:
                for q in self.partners.get(i, ()):
                    if q in rows and not (self.partners.get(q, set()) & came) and q not in came:
                        sm.select(self.table.model().index(q, 0), F.Deselect | F.Rows)
                        rows.discard(q)
        finally:
            self._tying = False
            self._was_picked = set(self.picked_rows())
        self.canvas.update()

    def picked_rows(self):
        try:
            return sorted({ix.row() for ix in self.table.selectionModel().selectedRows()})
        except Exception:
            return []

    def pick_part(self, i, mode='only'):
        """mode 'only': pick just this part; 'add': pick it as well (Ctrl); 'remove': un-pick it (Shift)."""
        if mode == 'remove':
            try:
                from PySide6.QtCore import QItemSelectionModel
                sm = self.table.selectionModel()
                flag = getattr(QItemSelectionModel, 'Deselect', None) or QItemSelectionModel.SelectionFlag.Deselect
                rows = getattr(QItemSelectionModel, 'Rows', None) or QItemSelectionModel.SelectionFlag.Rows
                sm.select(self.table.model().index(i, 0), flag | rows)
            except Exception:
                pass
            self.canvas.update()
            return
        self.pick_row(i, mode == 'add')

    def eventFilter(self, obj, ev):
        # the parts list works the same way as the picture: Ctrl+click picks more, Shift+click
        # un-picks (instead of Qt's usual 'Shift picks a run of rows')
        try:
            from PySide6.QtCore import QEvent, Qt
            if obj is self.table.viewport() and ev.type() == QEvent.MouseButtonPress and \
                    ev.button() == Qt.LeftButton:
                mods = ev.modifiers()
                if mods & (Qt.ShiftModifier | Qt.ControlModifier | Qt.AltModifier):
                    try:
                        pos = ev.position().toPoint()
                    except Exception:
                        pos = ev.pos()
                    r = self.table.rowAt(pos.y())
                    if r >= 0:
                        self.pick_part(r, 'remove' if mods & (Qt.ShiftModifier | Qt.AltModifier) else 'add')
                    return True
            # the pieces list: Alt+click (or Shift+click) un-picks a piece, Ctrl+click picks more
            if obj is self.piece_list.viewport() and ev.type() == QEvent.MouseButtonPress and \
                    ev.button() == Qt.LeftButton and ev.modifiers() & (Qt.AltModifier | Qt.ShiftModifier):
                try:
                    pos = ev.position().toPoint()
                except Exception:
                    pos = ev.pos()
                it = self.piece_list.itemAt(pos)
                if it is not None:
                    it.setSelected(False)
                    self.piece_list_picked()
                return True
        except Exception:
            pass
        return super().eventFilter(obj, ev)

    def pick_whole_group(self, *_):
        """Adds every part in the same group as the picked parts to what's picked."""
        rows = self.picked_rows()
        if not rows:
            QMessageBox.information(self, PLUGIN_NAME, "Pick a part first (in the list or the picture), then "
                                    "click 'Pick whole group' to pick the rest of its group.")
            return
        kinds = set(self.leaves[r][2] for r in rows)
        have = set(rows)
        for i, lf in enumerate(self.leaves):
            if lf[2] in kinds and i not in have:
                self.pick_row(i, add=True)

    def pick_row(self, i, add=False):
        try:
            from PySide6.QtCore import QItemSelectionModel
            sm = self.table.selectionModel()
            flag = getattr(QItemSelectionModel, 'Select', None) or QItemSelectionModel.SelectionFlag.Select
            rows = getattr(QItemSelectionModel, 'Rows', None) or QItemSelectionModel.SelectionFlag.Rows
            if not add:
                self.table.clearSelection()
            sm.select(self.table.model().index(i, 0), flag | rows)
            self.table.scrollToItem(self.table.item(i, 0))
        except Exception:
            self.table.selectRow(i)
        self.canvas.update()

    def suggest_name(self, rows):
        """A name for a new piece from its parts: the part's own name, the group they're all in, or
        the object they're from - else 'Piece n'."""
        rows = list(rows)
        if len(rows) == 1:
            nm = self.leaves[rows[0]][1]
        else:
            kinds = set(self.leaves[r][2] for r in rows)
            nm = kinds.pop() if len(kinds) == 1 else ""
            if not nm:
                objs = set(o[1] for o in getattr(self, 'objects', []) for r in rows if r in o[2])
                nm = objs.pop() if len(objs) == 1 else ""
        nm = str(nm or "").strip() or self._unused_name()
        return self.unique_name(nm)

    def unique_name(self, nm):
        if nm not in self.pieces:
            return nm
        k = 2
        while "%s %d" % (nm, k) in self.pieces:
            k += 1
        return "%s %d" % (nm, k)

    def name_new_piece(self, rows):
        """Asks for the new piece's name; Cancel (or nothing typed) keeps the name it's given from
        its parts."""
        if getattr(self, '_for_laser', False):              # nobody sees this name on the laser, so don't ask
            return self.unique_name("For the laser")
        sug = self.suggest_name(rows)
        try:
            from PySide6.QtWidgets import QInputDialog
            res = QInputDialog.getText(self, PLUGIN_NAME + " - new piece",
                                       "A name for the new piece (%d part%s) - the slicer shows it.\n"
                                       "Cancel keeps '%s'." % (len(rows), "" if len(rows) == 1 else "s", sug),
                                       text=sug)
            new, ok = (res[0], res[1]) if isinstance(res, (tuple, list)) else (res, bool(res))
        except Exception:
            new, ok = sug, False
        new = str(new or "").strip()
        if not ok or not new:
            return sug
        return new if new == sug else self.unique_name(new)

    def _unused_name(self):
        k = len(self.pieces) + 1
        while "Piece %d" % k in self.pieces:
            k += 1
        return "Piece %d" % k

    def new_piece(self, *_):
        rows = self.picked_rows()
        if not rows:
            self.lbl.setText("Pick some parts first.")
            return
        name = self.name_new_piece(rows)
        self.pieces.append(name)
        for r in rows:
            self.keys[self.leaves[r][0]] = name
        self.refresh(name)

    def add_to(self, *_):
        rows = self.picked_rows()
        name = self.cb_piece.currentData()
        if not rows or not name:
            self.lbl.setText("Pick some parts, and a piece to add them to.")
            return
        for r in rows:
            self.keys[self.leaves[r][0]] = name
        self.refresh(name)

    def take_out(self, *_):
        for r in self.picked_rows():
            self.keys.pop(self.leaves[r][0], None)
        self.refresh()

    def by_kind(self, *_):
        self.pieces, self.keys = [], {}
        for key, _n, kind, _t in self.leaves:
            nm = kind or "Parts"
            if nm not in self.pieces:
                self.pieces.append(nm)
            self.keys[key] = nm
        self.refresh()

    def clear_all(self, *_):
        self.pieces, self.keys = [], {}
        self.refresh()

    def rename(self, *_):
        from PySide6.QtWidgets import QInputDialog
        sel_ = [n_ for n_ in self.selected_pieces() if n_]
        old = sel_[0] if sel_ else self.cb_piece.currentData()
        if not old and len(self.pieces) == 1:
            old = self.pieces[0]                   # only one piece: that's the one
        if not old:
            self.lbl.setText("Click the piece to rename in the pieces list first.")
            return
        new, ok = QInputDialog.getText(self, PLUGIN_NAME, "A name for %s:" % old, text=old)
        new = str(new).strip() if ok else ""
        if not new or new == old or new in self.pieces:
            return
        self.pieces[self.pieces.index(old)] = new
        for k, p in list(self.keys.items()):
            if p == old:
                self.keys[k] = new
        if old in self.close:
            self.close.discard(old)
            self.close.add(new)
        if old in self.slicer_of:
            self.slicer_of[new] = self.slicer_of.pop(old)
        self.refresh(new)

    def refresh(self, current=None):
        from PySide6.QtWidgets import QTableWidgetItem
        from PySide6.QtGui import QColor, QBrush
        # pieces nothing's in any more go
        used = set(self.keys.values())
        self.pieces = [p for p in self.pieces if p in used]
        self.close &= set(self.pieces) | {""}
        self.slicer_of = {p: s for p, s in self.slicer_of.items() if (p in self.pieces or p == "") and s}
        picked = self.picked_rows()
        self.table.blockSignals(True)
        self.table.setRowCount(len(self.leaves))
        for i, (key, name, kind, _t) in enumerate(self.leaves):
            p = self.keys.get(key)
            col = self.colour_of(i)
            light = QColor(int(col[0] * 0.35 + 255 * 0.65), int(col[1] * 0.35 + 255 * 0.65),
                           int(col[2] * 0.35 + 255 * 0.65))
            got = self.slicer_of.get(p if p in self.pieces else "", "")
            on = ("\u2714 " + self.slicer_name(got)) if got else ""
            if key in self.skip:
                on = "\u2714 printed already" if key in getattr(self, 'printed', ()) else "\u2716 left out this time"
            for c, txt in enumerate((name, kind, p or "(on its own)", on)):
                it = QTableWidgetItem(("■ " + txt) if (c == 2 and p) or (c == 3 and txt) else txt)
                if c == 0:
                    try:
                        it.setFlags(it.flags() | _qt('ItemFlag', 'ItemIsUserCheckable'))
                        it.setCheckState(_qt('CheckState', 'Unchecked') if key in self.hidden_parts
                                         else _qt('CheckState', 'Checked'))
                        it.setToolTip("Untick to hide this part in the picture (it still prints).")
                    except Exception:
                        pass
                    try:
                        from PySide6.QtGui import QIcon
                        it.setIcon(QIcon(part_thumbnail(self.canvas.prep[i], col, 64, self.canvas.az)))
                    except Exception:
                        pass
                told = self.slicer_of.get(p if p in self.pieces else "", "")
                if told:
                    # given a printer: the row in that printer's colour, bold, so you can see it's done
                    pc_ = self.printer_colour(told)
                    it.setBackground(QBrush(QColor(int(pc_[0] * 0.3 + 255 * 0.7), int(pc_[1] * 0.3 + 255 * 0.7),
                                                   int(pc_[2] * 0.3 + 255 * 0.7))))
                    try:
                        f_ = it.font()
                        f_.setBold(True)
                        it.setFont(f_)
                    except Exception:
                        pass
                else:
                    it.setBackground(QBrush(light))
                if c == 2 and p:
                    it.setForeground(QBrush(QColor(*col).darker(130)))
                if c == 3:
                    pc_ = self.printer_colour(self.slicer_of.get(p if p in self.pieces else "", ""))
                    it.setForeground(QBrush(QColor(*pc_).darker(115)))
                self.table.setItem(i, c, it)
        self.table.blockSignals(False)
        for r in picked:
            self.pick_row(r, True)
        self.cb_piece.clear()
        for k, p in enumerate(self.pieces):
            self.cb_piece.addItem("■ " + p, p)
        if current in self.pieces:
            self.cb_piece.setCurrentIndex(self.pieces.index(current))
        self.hidden_pieces &= set(self.pieces) | {""}
        try:
            from PySide6.QtWidgets import QListWidgetItem
            from PySide6.QtGui import QPixmap, QIcon
            self.piece_list.blockSignals(True)
            # 1.22: the list stays where you'd scrolled to, with the same pieces picked
            try:
                keep_scroll = self.piece_list.verticalScrollBar().value()
                keep_sel = set(self.selected_pieces())
            except Exception:
                keep_scroll, keep_sel = None, set()
            self.piece_list.clear()
            for k_, p_ in enumerate(self.pieces + [""]):
                n_ = sum(1 for kk, _n, _kd, _t in self.leaves if (self.keys.get(kk) or "") == p_)
                if p_ == "" and not n_:
                    continue
                li = QListWidgetItem("%s  (%d part%s)%s" % (p_ or "On their own", n_, "" if n_ == 1 else "s",
                                                            self.piece_note(p_)))
                li.setToolTip(self.piece_tip(p_))
                if p_ in self.slicer_of:          # 1.21: a printer's been given to it - bold
                    f_ = li.font()
                    f_.setBold(True)
                    li.setFont(f_)
                pm = QPixmap(16, 16)
                pm.fill(QColor(*(piece_colour(k_) if p_ else LOOSE_COLOUR)))
                li.setIcon(QIcon(pm))
                li.setData(_qt('ItemDataRole', 'UserRole'), p_)
                li.setFlags(li.flags() | _qt('ItemFlag', 'ItemIsUserCheckable'))
                li.setCheckState(_qt('CheckState', 'Unchecked') if p_ in self.hidden_pieces
                                 else _qt('CheckState', 'Checked'))
                self.piece_list.addItem(li)
                if p_ in keep_sel:
                    li.setSelected(True)
            if keep_scroll is not None:
                self.piece_list.verticalScrollBar().setValue(keep_scroll)
                try:
                    from PySide6.QtCore import QTimer
                    QTimer.singleShot(0, lambda v_=keep_scroll: self.piece_list.verticalScrollBar().setValue(v_))
                except Exception:
                    pass
            self.piece_list.blockSignals(False)
        except Exception:
            pass
        self.remember()
        try:
            if len(self.targets) > 1:
                self.lbl_sl.setText(self.printer_summary())
        except Exception:
            pass
        # 1.27: count only what's going to the printer (parts left out - 'Print only picked', Delete,
        # printed already - aren't in the number)
        skip_ = set(getattr(self, 'skip', ()) or ())
        going = [k for k, _n, _kd, _t in self.leaves if k not in skip_]
        used_pcs = set(self.keys.get(k) for k in going if self.keys.get(k) in self.pieces)
        n_alone = sum(1 for k in going if self.keys.get(k) not in self.pieces)
        n_out = len(self.leaves) - len(going)
        self.lbl.setText("%d piece%s, %d part%s on their own - %d to print%s." % (
            len(used_pcs), "" if len(used_pcs) == 1 else "s", n_alone, "" if n_alone == 1 else "s",
            len(used_pcs) + n_alone, (" (%d part%s left out)" % (n_out, "" if n_out == 1 else "s")) if n_out else ""))
        self.canvas.update()

    def context_menu(self, gpos):
        """Right-click on the parts (in the list or the picture): what to do with the picked ones."""
        from PySide6.QtWidgets import QMenu
        rows = self.picked_rows()
        n = len(rows)
        m = QMenu(self)
        what = ("%d picked part%s" % (n, "" if n == 1 else "s")) if n else "nothing picked"
        t = m.addAction(what)
        t.setEnabled(False)
        m.addSeparator()
        # first: make a piece of them and hide it, so you work your way round the model
        a_one = m.addAction("Make these %d ONE piece" % n if n > 1 else "Make ONE piece (pick two or more first)")
        a_one.setEnabled(n > 1)
        a_one.triggered.connect(lambda *_: self.join_one())
        a_nh = m.addAction("New piece and hide it")
        a_nh.setEnabled(n > 0)
        try:
            f_ = a_nh.font()
            f_.setBold(True)
            a_nh.setFont(f_)
            m.setDefaultAction(a_nh)
        except Exception:
            pass
        sub_h = m.addMenu("Add to piece and hide")
        sub_h.setEnabled(n > 0 and bool(self.pieces))
        for p_ in self.pieces:
            act = sub_h.addAction("\u25a0 " + p_)
            act.triggered.connect(lambda _=False, p_=p_: self._add_to(p_, hide=True))
        a_h1 = m.addAction("Hide picked")
        a_h1.setEnabled(n > 0)
        a_h1.triggered.connect(self.hide_picked)
        a_nh.triggered.connect(self.new_piece_and_hide)
        n_left = len(self.left_rows())
        a_rest = m.addAction("Everything left (%d part%s): new piece and hide" % (n_left, "" if n_left == 1 else "s"))
        a_rest.setEnabled(n_left > 0)
        a_rest.triggered.connect(self.rest_piece_and_hide)
        a_pl = m.addAction("Pick everything left")
        a_pl.setEnabled(n_left > 0)
        a_pl.triggered.connect(self.pick_left)
        m.addSeparator()
        sub_ps = m.addMenu("Print picked on")
        sub_ps.setEnabled(n > 0)
        self.fill_slicer_menu(sub_ps, self.send_picked)
        sub_pr = m.addMenu("Everything else on")
        self.fill_slicer_menu(sub_pr, self.send_rest)
        m.addSeparator()
        a_new = m.addAction("New piece from picked")
        a_new.setEnabled(n > 0)
        sub = m.addMenu("Add picked to")
        sub.setEnabled(n > 0 and bool(self.pieces))
        for p_ in self.pieces:
            act = sub.addAction("\u25a0 " + p_)
            act.triggered.connect(lambda _=False, p_=p_: self._add_to(p_))
        a_out = m.addAction("Print on their own")
        a_out.setEnabled(n > 0 and any(self.leaves[r][0] in self.keys for r in rows))
        m.addSeparator()
        a_del = m.addAction("\u2716 Don't print picked (Delete)")
        a_del.setEnabled(n > 0 and any(self.leaves[r][0] not in self.skip for r in rows))
        a_del.triggered.connect(lambda _=False: self.leave_out([self.leaves[r][0] for r in rows], True))
        a_back = m.addAction("Print picked again")
        a_back.setEnabled(n > 0 and any(self.leaves[r][0] in self.skip for r in rows))
        a_back.triggered.connect(lambda _=False: self.leave_out([self.leaves[r][0] for r in rows], False))
        m.addSeparator()
        a_only = m.addAction("Show only picked")
        a_only.setEnabled(n > 0)
        a_show = m.addAction("Show all")
        m.addSeparator()
        a_below = m.addAction("Look from above" if self.canvas.el < 0 else "Look from below")
        a_turn = m.addAction("Turn picture")
        a_new.triggered.connect(self.new_piece)
        a_out.triggered.connect(self.take_out)
        a_only.triggered.connect(self.show_only_picked)
        a_show.triggered.connect(self.show_all)
        a_below.triggered.connect(self.flip_view)
        a_turn.triggered.connect(self.turn)
        m.exec(gpos)

    def piece_menu(self, item, gpos):
        """Right-click on a piece in the pieces list."""
        from PySide6.QtWidgets import QMenu
        if item is None:
            return
        name = item.data(_qt('ItemDataRole', 'UserRole'))
        sel = self.selected_pieces()
        names = sel if name in sel and len(sel) > 1 else [name]
        m = QMenu(self)
        if len(names) > 1:
            t_ = m.addAction("%d pieces picked" % len(names))
            t_.setEnabled(False)
            m.addSeparator()
        rows = [i for i in range(len(self.leaves)) if self.piece_of(i) == name]
        a_pick = m.addAction("Pick its parts")
        a_hide = m.addAction("Show" if name in self.hidden_pieces else "Hide")
        a_only = m.addAction("Show only this")
        a_ren = m.addAction("Rename...")
        a_ren.setEnabled(bool(name))
        a_free = m.addAction("Break up (each part on its own)")
        a_free.setEnabled(bool(name))
        m.addSeparator()
        keys_ = [self.leaves[i][0] for i in range(len(self.leaves)) if self.piece_of(i) in names]
        all_out = bool(keys_) and all(k in self.skip for k in keys_)
        a_del = m.addAction("Print %s again" % ("these" if len(names) > 1 else "it") if all_out else
                            "\u2716 Don't print %s (Delete)" % ("these" if len(names) > 1 else "it"))
        a_del.setEnabled(bool(keys_))
        a_del.triggered.connect(lambda _=False: self.leave_out(keys_, not all_out))
        m.addSeparator()
        st_ = self.state_of(name)
        a_close = m.addAction("Close its holes when printing")
        a_close.setCheckable(True)
        a_close.setChecked(all(n_ in self.close for n_ in names))
        a_close.setEnabled(any(n_ in self.close or self.state_of(n_) == 'open' for n_ in names))
        a_close.setToolTip("Closes every hole (any size) in the print file so it prints as a solid. Your model "
                           "isn't changed.")
        a_close.triggered.connect(lambda on=False: [self.set_close(n_, bool(on)) for n_ in names])
        a_fine = m.addAction("It prints fine - no warning")
        a_fine.setCheckable(True)
        a_fine.setChecked(all(n_ in self.fine for n_ in names))
        a_fine.setEnabled(any(n_ in self.fine or self.state_of(n_) == 'open' for n_ in names))

        def set_fine(on, names_=names):
            for n_ in names_:
                if on:
                    self.fine.add(n_)
                else:
                    self.fine.discard(n_)
            self.refresh()
        a_fine.triggered.connect(lambda on=False: set_fine(bool(on)))
        sub_s = m.addMenu("Print %s on" % ("these" if len(names) > 1 else "it"))
        self.fill_slicer_menu(sub_s, lambda p_: self.set_slicers_for(names, p_),
                              self.slicer_of.get(name, "") if len(names) == 1 else None)
        sub_r = m.addMenu("Everything else on")
        self.fill_slicer_menu(sub_r, self.send_rest)
        try:
            m.setToolTipsVisible(True)
            sub_s.setToolTipsVisible(True)
        except Exception:
            pass

        def pick():
            self.table.clearSelection()
            for r in rows:
                self.pick_row(r, True)

        def hide():
            if name in self.hidden_pieces:
                self.hidden_pieces.discard(name)
            else:
                self.hidden_pieces.add(name)
            self.refresh()

        def only():
            self.hidden_parts = set()
            self.hidden_pieces = (set(self.pieces) | {""}) - {name}
            self.refresh()

        def ren():
            for i in range(self.cb_piece.count()):
                if self.cb_piece.itemData(i) == name:
                    self.cb_piece.setCurrentIndex(i)
            self.rename()

        def free():
            for k, p_ in list(self.keys.items()):
                if p_ == name:
                    del self.keys[k]
            self.refresh()
        a_pick.triggered.connect(pick)
        a_hide.triggered.connect(hide)
        a_only.triggered.connect(only)
        a_ren.triggered.connect(ren)
        a_free.triggered.connect(free)
        m.exec(gpos)

    def _add_to(self, name, hide=False):
        rows = self.picked_rows()
        if not rows or name not in self.pieces:
            return
        for r in rows:
            self.keys[self.leaves[r][0]] = name
        if hide:
            self.hidden_pieces.add(name)
            self.table.clearSelection()
        self.refresh(name)

    def new_piece_and_hide(self, *_a, rows=None):
        """Makes a piece of the picked parts and hides it, so what's left is easier to get at."""
        rows = self.picked_rows() if rows is None else rows
        if not rows:
            self.lbl.setText("Pick some parts first.")
            return
        name = self.name_new_piece(rows)
        self.pieces.append(name)
        for r in rows:
            self.keys[self.leaves[r][0]] = name
        self.hidden_pieces.add(name)
        self.table.clearSelection()
        self.refresh(name)
        self.lbl.setText("%s made (%d part%s) and hidden - tick it in the pieces list to see it again." % (
            name, len(rows), "" if len(rows) == 1 else "s"))

    def show_only_picked(self, *_):
        picked = set(self.picked_rows())
        self.hidden_pieces = set()
        self.hidden_parts = {self.leaves[i][0] for i in range(len(self.leaves)) if i not in picked}
        self.refresh()

    def piece_of(self, i):
        p = self.keys.get(self.leaves[i][0])
        return p if p in self.pieces else ""

    def shown(self, i):
        return self.leaves[i][0] not in self.hidden_parts and self.piece_of(i) not in self.hidden_pieces

    def part_ticked(self, it):
        if it.column() != 0:
            return
        key = self.leaves[it.row()][0]
        if it.checkState() == _qt('CheckState', 'Checked'):
            self.hidden_parts.discard(key)
        else:
            self.hidden_parts.add(key)
        self.canvas.update()

    def piece_ticked(self, it):
        name = it.data(_qt('ItemDataRole', 'UserRole'))
        if it.checkState() == _qt('CheckState', 'Checked'):
            self.hidden_pieces.discard(name)
        else:
            self.hidden_pieces.add(name)
        self.canvas.update()

    def hide_picked(self, *_):
        for r in self.picked_rows():
            self.hidden_parts.add(self.leaves[r][0])
        self.table.clearSelection()
        self.refresh()

    def show_all(self, *_):
        self.hidden_parts, self.hidden_pieces = set(), set()
        self.refresh()

    def look_from(self, az, el):
        self.canvas.az, self.canvas.el = float(az), float(el)
        self.canvas.zoom, self.canvas.pan = 1.0, (0.0, 0.0)
        try:
            self.b_below.setText("Look from above" if self.canvas.el < 0 else "Look from below")
        except Exception:
            pass
        self.canvas.view()
        self.canvas.update()

    def flip_view(self, *_):
        self.canvas.el = -self.canvas.el
        self.b_below.setText("Look from above" if self.canvas.el < 0 else "Look from below")
        self.canvas.view()
        self.canvas.update()

    def turn(self, *_):
        self.canvas.az = (self.canvas.az + 90.0) % 360.0
        self.canvas.view()
        self.refresh()

    def plan(self):
        return {'pieces': list(self.pieces), 'keys': dict(self.keys), 'close': sorted(self.close),
                'printer': dict(self.slicer_of), 'skip': sorted(self.skip),
                'printed': sorted(getattr(self, 'printed', set())),
                'sent_to': {k: sorted(v) for k, v in self.sent_to.items() if v},
                'hidden_pieces': sorted(self.hidden_pieces), 'hidden_parts': sorted(self.hidden_parts),
                'fine': sorted(n for n in self.fine if n in self.pieces),
                'mark_sent': bool(getattr(self, 'cb_mark', None) is None or self.cb_mark.isChecked())}

    # ---- undo and redo (Ctrl+Z, Ctrl+Y)
    def snapshot(self):
        return (tuple(self.pieces), tuple(sorted(self.keys.items())), tuple(sorted(self.close)),
                tuple(sorted(self.slicer_of.items())), tuple(sorted(self.hidden_pieces)),
                tuple(sorted(self.hidden_parts)), tuple(sorted(self.skip)))

    def remember(self):
        """Called after every change (refresh): keeps the state so Ctrl+Z can go back to it."""
        if self._restoring:
            return
        now = self.snapshot()
        if not self._undo or self._undo[-1] != now:
            self._undo.append(now)
            del self._undo[:-200]
            self._redo = []
        self.undo_buttons()

    def undo_buttons(self):
        try:
            self.b_undo.setEnabled(len(self._undo) > 1)
            self.b_redo.setEnabled(bool(self._redo))
        except Exception:
            pass

    def restore(self, snap):
        pcs, keys, close, sl, hp, hparts, skip = snap
        self.pieces, self.keys, self.close, self.skip = list(pcs), dict(keys), set(close), set(skip)
        if getattr(self, 'send_mode', None) != 'joined' or not self.skip:
            self.send_mode = 'picked' if self.skip else 'all'
        self.slicer_of, self.hidden_pieces, self.hidden_parts = dict(sl), set(hp), set(hparts)
        self._restoring = True
        try:
            self.refresh()
        finally:
            self._restoring = False
        self.undo_buttons()

    def undo(self, *_):
        if len(self._undo) < 2:
            self.lbl.setText("Nothing to undo.")
            return
        self._redo.append(self._undo.pop())
        self.restore(self._undo[-1])
        self.lbl.setText("Undone. " + self.lbl.text())

    def redo(self, *_):
        if not self._redo:
            self.lbl.setText("Nothing to redo.")
            return
        snap = self._redo.pop()
        self._undo.append(snap)
        self.restore(snap)
        self.lbl.setText("Redone. " + self.lbl.text())

    def done(self, r):
        self.keep_splits()                 # the box sizes, for next time
        super().done(r)

    def keep_splits(self):
        try:
            update_settings(plan_splits={'h': list(self.hsplit.sizes()), 'v': list(self.vsplit.sizes())})
        except Exception:
            pass

    # ---- everything left
    def left_rows(self):
        """The parts still showing in the picture that aren't in a piece (the grey ones)."""
        return [i for i in range(len(self.leaves)) if not self.piece_of(i) and self.shown(i)]

    def pick_left(self, *_):
        rows = self.left_rows()
        self.table.clearSelection()
        for r in rows:
            self.pick_row(r, True)
        self.lbl.setText("Picked the %d part%s left." % (len(rows), "" if len(rows) == 1 else "s"))

    def rest_piece_and_hide(self, *_):
        """Every grey part still showing goes into one new piece, which is hidden."""
        rows = self.left_rows()
        if not rows:
            self.lbl.setText("Nothing's left showing on its own.")
            return
        self.new_piece_and_hide(rows=rows)

    # ---- holes and slicers, piece by piece
    def piece_tris(self, name):
        """The triangles of a piece ("" : each part on its own, as a list of parts)."""
        if name:
            return [t for k, _n, _kd, tr in self.leaves if self.keys.get(k) == name for t in tr]
        return None

    def state_of(self, name):
        """'ok', 'open' or 'flat' for a piece; for the parts on their own, the worst of them."""
        if name:
            sig = (name, tuple(sorted(k for k, p in self.keys.items() if p == name)))
            if sig not in self._state:
                try:
                    self._state[sig] = piece_state(self.piece_tris(name))
                except Exception:
                    self._state[sig] = 'ok'
            return self._state[sig]
        worst = 'ok'
        for k, _n, _kd, tr in self.leaves:
            if self.keys.get(k) in self.pieces:
                continue
            sig = ("", k)
            if sig not in self._state:
                try:
                    self._state[sig] = piece_state(tr)
                except Exception:
                    self._state[sig] = 'ok'
            if self._state[sig] == 'open':
                return 'open'
            if self._state[sig] == 'flat':
                worst = 'flat'
        return worst

    def slicer_label(self, key):
        key = "" if key == "*" else key
        for k, lab in self.targets:
            if k == key:
                return lab
        return self.targets[0][1]

    def piece_note(self, name):
        bits = []
        rows_ = [i for i in range(len(self.leaves)) if self.piece_of(i) == name]
        out_ = sum(1 for i in rows_ if self.leaves[i][0] in self.skip)
        done_ = sum(1 for i in rows_ if self.leaves[i][0] in getattr(self, 'printed', ()))
        if done_ and done_ == len(rows_):
            bits.append("\u2714 printed already")
        elif out_:
            bits.append("\u2716 left out this time" if out_ == len(rows_) else "%d left out" % out_)
        st = self.state_of(name)
        if name in self.close:
            bits.append("holes closed")
        elif self.slicer_of.get(name) == LASER_KEY:
            pass                                            # holes don't matter to the laser
        elif st == 'open' and name not in self.fine:
            bits.append("\u26a0 open - won't print solid")
        elif st == 'flat':
            bits.append("\u26a0 flat - no thickness")
        if self.slicer_of.get(name):            # only once you've told it which printer
            bits.append("\u2192 " + self.slicer_label(self.slicer_of[name]).split(" - ")[0])
        return ("   " + ", ".join(bits)) if bits else ""

    def piece_tip(self, name):
        st = self.state_of(name)
        t = {'ok': "Closed all round - it prints as a solid.",
             'open': "Has holes (open edges) - the slicer may leave bits out or fill it wrongly. Right-click: "
                     "'Close its holes when printing'.",
             'flat': "A flat sheet with no thickness - it needs thickness to print (closing holes won't help)."}[st]
        if name in self.close:
            t = ("Its holes are closed in the print file, so it prints as a solid (your model isn't changed). "
                 "Right-click to turn that off.")
        t += " Prints on %s." % self.slicer_label(self.slicer_of.get(name, ""))
        return t

    def set_close(self, name, on):
        if on:
            self.close.add(name)
        else:
            self.close.discard(name)
        self.refresh(name or None)

    def close_all_open(self, *_):
        n = 0
        for p_ in self.pieces + [""]:
            if p_ not in self.close and self.state_of(p_) == 'open':
                self.close.add(p_)
                n += 1
        self.refresh()
        self.lbl.setText(("Holes will be closed in %d piece%s when printed." % (n, "" if n == 1 else "s"))
                         if n else "No open pieces - nothing to close.")

    # ---- slicers: picked pieces to one, everything else to another
    def selected_pieces(self):
        try:
            return [it.data(_qt('ItemDataRole', 'UserRole')) for it in self.piece_list.selectedItems()]
        except Exception:
            return []

    def fill_slicer_menu(self, menu, apply, current=None):
        """Your printers as menu items; picking one calls apply(printer key)."""
        cur_ = ("" if current == "*" else current) if current else None
        for k, lab in self.targets:
            act = menu.addAction(lab)
            if current is not None:
                act.setCheckable(True)
                act.setChecked(cur_ == k)
            act.triggered.connect(lambda _=False, k_=k: apply(k_))
        if len(self.targets) < 2:
            na = menu.addAction("(save your other printer on the 3D print page)")
            na.setEnabled(False)

    def slicer_popup(self, button, apply):
        from PySide6.QtWidgets import QMenu
        m = QMenu(self)
        self.fill_slicer_menu(m, apply)
        try:
            m.exec(button.mapToGlobal(button.rect().bottomLeft()))
        except Exception:
            m.exec()

    def piece_list_picked(self, *_):
        """Pieces clicked in the print pieces list: they're what the printer buttons act on, and
        their parts light up in the picture."""
        names = self.selected_pieces()
        if not names:
            if getattr(self, '_pick_source', '') == 'list':
                self._syncing = True
                try:
                    self.table.clearSelection()
                finally:
                    self._syncing = False
                self.canvas.update()
            return
        self._pick_source = 'list'
        self._syncing = True
        try:
            self.table.clearSelection()
            for i in range(len(self.leaves)):
                if self.piece_of(i) in names:
                    self.pick_row(i, True)
        finally:
            self._syncing = False
        self.canvas.update()

    def parts_picked(self, *_):
        """Parts picked in the list or picture: they're what the printer buttons act on now."""
        if self._syncing:
            return
        self._pick_source = 'parts'
        try:
            self.piece_list.blockSignals(True)
            self.piece_list.clearSelection()
        finally:
            self.piece_list.blockSignals(False)

    def picked_pieces(self, make=True):
        """The pieces of the picked parts (picked in the list or picture), or else the pieces picked in
        the pieces list. Picked parts on their own are made into one new piece first (make)."""
        if getattr(self, '_pick_source', 'parts') == 'list':
            names = self.selected_pieces()
            if names:
                return names
        rows = self.picked_rows()
        if not rows:
            return self.selected_pieces()
        names = []
        loose = [r for r in rows if not self.piece_of(r)]
        for r in rows:
            p_ = self.piece_of(r)
            if p_ and p_ not in names:
                names.append(p_)
        if loose and make:
            nm = self.name_new_piece(loose)
            self.pieces.append(nm)
            for r in loose:
                self.keys[self.leaves[r][0]] = nm
            names.append(nm)
        return names

    def slicer_name(self, key):
        return self.slicer_label(key).split(" - ")[0]

    def printer_summary(self):
        """How many parts print on each printer, in words."""
        cnt = {}
        skip_ = set(getattr(self, 'skip', ()) or ())
        for i in range(len(self.leaves)):
            if self.leaves[i][0] in skip_:
                continue                          # 1.27: left out - not going to any printer
            k = self.slicer_of.get(self.piece_of(i), "")
            k = "" if k == "*" else k
            cnt[k] = cnt.get(k, 0) + 1
        out = []
        for k, lab in self.targets:
            if cnt.get(k):
                out.append("%s: %d part%s" % (lab.split(" - ")[0], cnt[k], "" if cnt[k] == 1 else "s"))
        return "   \u2022   ".join(out)

    def rows_for(self, key):
        """The parts still to go to one printer (or the laser)."""
        lz = set(self.laser_rows())
        if key == LASER_KEY:
            return sorted(lz)
        first = lambda q: "" if q in ("*", None) else q
        return [i for i in self._printed_rows() if i not in lz and first(self.slicer_of.get(self.piece_of(i), "")) == key]

    def laser_gone(self):
        lz = set(self.leaves[i][0] for i in self.laser_rows())
        return bool(lz) and lz <= self.sent_to.get(LASER_KEY, set())

    def lot_buttons(self):
        live = getattr(self, 'machine', 'print') == 'print' and getattr(self, 'on_lot', None) is not None
        any_ = 0
        for k, b_ in self.lot_btns:
            rows, nm = self.rows_for(k), "Laser cutter" if k == LASER_KEY else self.slicer_name(k)
            was = self.sent_to.get(k, set())
            words = "%s (%d part%s)" % (nm, len(rows), "" if len(rows) == 1 else "s")
            if rows and not set(self.leaves[i][0] for i in rows) <= was:
                set_button(b_, "\u27a4 " + words)
                b_.setToolTip("Sends just these to %s, now. Everything else waits here." % nm)
            elif rows:
                set_button(b_, "\u2714 %s sent - send again" % words)
                b_.setToolTip("These have been sent already. Click to send them again.")
            else:
                set_button(b_, "\u2714 %s - sent" % nm)
            set_button(b_, on=bool(rows))
            b_.setVisible(bool(rows or was))
            any_ += bool(rows or was)
        self.lot_box.setVisible(live and any_ > 0)

    def send_lot(self, key):
        """1.45: just one printer's parts, or the laser's, and the window stays open for the rest."""
        rows = self.rows_for(key)
        if not rows:
            return
        if key == LASER_KEY:
            self.use_and_laser()
            return
        keys = [self.leaves[i][0] for i in rows]
        nm = self.slicer_name(key)
        if not self.on_lot(self, key, keys):
            self.lbl.setText("%s's parts weren't sent - see the message in Scale Studio's own window." % nm)
            return
        self.sent_to.setdefault(key, set()).update(keys)
        if self.cb_mark.isChecked():
            self.printed |= set(keys)
            self.skip |= set(keys)
        self.refresh()
        self.on_keep(self)
        self.lbl.setText("\u2714 %d part%s sent to %s. The rest are waiting here - or click Done and they'll be here when you come back." % (
            len(keys), "" if len(keys) == 1 else "s", nm))

    def laser_rows(self):
        own = {'printer': self.slicer_of, 'keys': self.keys, 'pieces': self.pieces}
        going = laser_keys(own, [lf[0] for lf in self.leaves])
        return [i for i in self._printed_rows() if self.leaves[i][0] in going]

    def _laser_button(self, where):
        b_ = QPushButton("")
        b_.setStyleSheet("QPushButton{background:#c0560c;color:white;font-weight:bold;font-size:11pt;padding:8px 18px;border-radius:5px}")
        b_.setToolTip("Opens 3D Laser Cut with just the laser parts laid out, for you to adjust before you save them. "
                      "This window stays open, so you can come back to it for the rest.")
        b_.clicked.connect(self.use_and_laser)
        b_.hide()
        self.b_lasers.append(b_)
        where.addWidget(b_)

    def beside(self):
        """Like exec(), but other windows can be used at the same time (3D Laser Cut, with this one still open)."""
        from PySide6.QtCore import QEventLoop
        loop = QEventLoop()
        self.finished.connect(loop.quit)
        self.setModal(False)
        self.show()
        loop.exec()
        return self.result()

    def laser_now(self, part):
        """1.44: over to 3D Laser Cut without shutting this window."""
        n_ = len(self.laser_rows()) if part else len(self._printed_rows())
        ok = self.on_laser(self, part)
        if ok and part:
            self.sent_to.setdefault(LASER_KEY, set()).update(self.leaves[i][0] for i in self.laser_rows())
            self.update_steps()
            self.on_keep(self)
        self.lbl.setText(("\u2714 %d part%s sent to 3D Laser Cut. This window stays open, so carry on with the rest here when you're ready."
                          % (n_, "" if n_ == 1 else "s")) if ok else "Couldn't send those to 3D Laser Cut - see the message in Scale Studio's own window.")

    def use_and_laser(self, *_):
        if not self.laser_rows():
            self.lbl.setText("No parts are going to the laser yet - pick some and click Laser cutter.")
            return
        self._laser_too()
        if getattr(self, 'on_laser', None) is not None:
            self.laser_now(True)
            self.laser_part = False
            return
        self.laser_after = True
        self.accept()

    def _laser_too(self):
        self.laser_part = True
        self.cut_opts = {'machine': 'laser', 'my_material': self.laser_mod.load_settings().get('my_material')}

    def send_picked(self, key):
        if key != LASER_KEY:                                # off the laser again: just the ones picked, each on its own
            for r_ in self.picked_rows():
                p_ = self.piece_of(r_)
                if p_ and p_.startswith("For the laser") and self.slicer_of.get(p_) == LASER_KEY:
                    self.keys.pop(self.leaves[r_][0], None)
        self._for_laser = key == LASER_KEY
        try:
            names = self.picked_pieces()
        finally:
            self._for_laser = False
        if not names:
            self.lbl_sl.setText("Pick some parts first (click them in the picture or the list - Ctrl+click for "
                                "more), then click the printer.")
            return
        self.set_slicers_for(names, key)
        if not self.by_printer:
            self.cb_byp.setChecked(True)          # show it: each part in its printer's colour
        self.table.clearSelection()
        n_parts = sum(1 for i in range(len(self.leaves)) if self.piece_of(i) in names)
        self.lbl_sl.setText("\u2714 %s (%d part%s) now go%s to %s.   All:  %s" % (
            ", ".join(n_ or "Parts on their own" for n_ in names), n_parts, "" if n_parts == 1 else "s",
            "es" if len(names) == 1 else "", "the laser cutter" if key == LASER_KEY else self.slicer_name(key), self.printer_summary()))

    def rest_pieces(self):
        """The pieces with no printer told yet ("" = the grey parts on their own, if there are any)."""
        rest = [p_ for p_ in self.pieces + [""] if not self.slicer_of.get(p_)]
        if "" in rest and not any(not self.piece_of(i) for i in range(len(self.leaves))):
            rest.remove("")
        return rest

    def everything_else_menu(self, button):
        from PySide6.QtWidgets import QMenu
        rest = self.rest_pieces()
        n = sum(1 for i in range(len(self.leaves)) if self.piece_of(i) in rest)
        m = QMenu(self)
        t = m.addAction("Everything else: %d part%s with no printer yet" % (n, "" if n == 1 else "s"))
        t.setEnabled(False)
        m.addSeparator()
        for k, lab in self.targets:
            act = m.addAction("All on " + lab)
            act.setEnabled(n > 0)
            act.triggered.connect(lambda _=False, k_=k: self.send_rest(k_))
        m.addSeparator()
        a_pick = m.addAction("Just pick them (to see them)")
        a_pick.setEnabled(n > 0)
        a_pick.triggered.connect(self.pick_rest)
        try:
            m.exec(button.mapToGlobal(button.rect().bottomLeft()))
        except Exception:
            m.exec()

    def pick_rest(self, *_):
        rest = self.rest_pieces()
        self.table.clearSelection()
        for i in range(len(self.leaves)):
            if self.piece_of(i) in rest:
                self.pick_row(i, True)
        self.lbl_sl.setText("Picked everything with no printer yet - click a printer button to put them on it.")

    def send_rest(self, key):
        rest = [p_ for p_ in self.pieces + [""] if not self.slicer_of.get(p_)]
        if "" in rest and not any(not self.piece_of(i) for i in range(len(self.leaves))):
            rest.remove("")
        if not rest:
            self.lbl_sl.setText("Every piece already has a printer.")
            return
        self.set_slicers_for(rest, key)
        if not self.by_printer:
            self.cb_byp.setChecked(True)
        self.lbl_sl.setText("\u2714 Everything else \u2192 %s.   All:  %s" % (self.slicer_name(key), self.printer_summary()))

    def set_slicers_for(self, names, key):
        first = self.targets[0][0]
        for n_ in names:
            # "*": you chose the first printer for it (shown as chosen, prints on the 3D print page's printer)
            self.slicer_of[n_] = key if (key and key != first) else "*"
        self.refresh(names[0] if len(names) == 1 and names[0] else None)

    def clear_slicers(self, *_):
        self.slicer_of = {}
        self.refresh()
        self.lbl_sl.setText("Everything prints on %s." % self.slicer_name(self.targets[0][0]))

    def apply_now(self, *_):
        """'Use these pieces': keeps the plan without closing the window."""
        fn = getattr(self, 'on_apply', None)
        if fn is not None:
            try:
                fn(self.plan())
            except Exception as e:
                self.lbl_sl.setText("Couldn't use the plan: %s" % e)
                return
        self.lbl_sl.setText("\u2714 Kept - this plan is in use now (the preview behind shows it).   %s   Next: "
                            "'Scale & next' puts this object on the gathered bed, or 'Done' to close." %
                            self.printer_summary())

    def leave_out(self, keys, out=True):
        """Takes parts out of the print (they stay in your model), or puts them back. Ctrl+Z undoes."""
        keys = [k for k in keys if k]
        if not keys:
            return
        if out:
            self.skip |= set(keys)
        else:
            self.skip -= set(keys)
        self.send_mode = 'picked' if self.skip else 'all'     # your own choice of what goes
        self.table.clearSelection()
        self.refresh()
        n = len(keys)
        self.lbl.setText(("\u2716 %d part%s won't be printed (still in your model) - right-click > 'Print picked "
                          "again', or Ctrl+Z, to put %s back." % (n, "" if n == 1 else "s", "it" if n == 1 else "them"))
                         if out else "%d part%s will be printed again." % (n, "" if n == 1 else "s"))

    def print_only_picked(self, *_):
        """Just the picked parts (or the parts of the pieces picked in the pieces list) print."""
        keep = {self.leaves[r][0] for r in self.picked_rows()}
        if not keep:
            names = self.selected_pieces()
            keep = {self.leaves[i][0] for i in range(len(self.leaves)) if self.piece_of(i) in names}
        keep.discard("")
        keep.discard(None)
        if not keep:
            self.lbl.setText("Pick what you want to print first: click your piece in the pieces list, or "
                             "parts in the list or picture - then 'Print only picked'.")
            return
        every = [self.leaves[i][0] for i in range(len(self.leaves)) if self.leaves[i][0]]
        self.skip = set(k for k in every if k not in keep)
        self.send_mode = 'picked'
        self.table.clearSelection()
        self.refresh()
        self.lbl.setText("\u2714 Only %d part%s will print - the other %d stay in your model, marked 'left out this time'. "
                         "'Print all again' (or Ctrl+Z) puts them back. Now press Done."
                         % (len(keep), "" if len(keep) == 1 else "s", len(self.skip)))

    def leave_out_stone(self, *_):
        """1.27: the walls sent to the Stone face plugin aren't printed from here."""
        keys = [k for k, _n, _kd, _t in self.leaves if k in STONE_KEYS]
        if not keys:
            self.lbl.setText("None of these parts went to the Stone face plugin (send the walls from Stone face "
                             "first - they're marked when they go to Blender).")
            return
        self.leave_out(keys, True)
        going = sum(1 for k, _n, _kd, _t in self.leaves if k not in self.skip)
        self.lbl.setText("\u2716 Left out the %d Stone face wall%s - %d part%s print from here. 'Print all again' "
                         "puts them back." % (len(keys), "" if len(keys) == 1 else "s", going, "" if going == 1 else "s"))

    def print_all_again(self, *_):
        self.send_mode = 'all'
        if not self.skip:
            self.refresh()
            self.lbl.setText("Everything prints.")
            return
        n = len(self.skip)
        self.skip = set()
        self.refresh()
        self.lbl.setText("All %d left-out part%s will print again." % (n, "" if n == 1 else "s"))

    def delete_key(self, *_):
        """The Delete key: the picked parts (or pieces picked in the pieces list) aren't printed."""
        rows = self.picked_rows()
        if rows:
            self.leave_out([self.leaves[r][0] for r in rows], True)
            return
        names = self.selected_pieces()
        if names:
            self.leave_out([self.leaves[i][0] for i in range(len(self.leaves)) if self.piece_of(i) in names], True)

    def use_and_send(self, *_):
        if getattr(self, 'machine', 'print') != 'print':
            if not self._printed_rows():
                self.lbl.setText("Nothing to cut - every part is staying at home.")
                return
            self.cut_opts = self.cut_options()
            if getattr(self, 'on_laser', None) is not None:
                self.laser_now(False)
                return
            self.laser_after = True
            self.accept()
            return
        if self._printed_rows() and len(self.laser_rows()) == len(self._printed_rows()):
            self.lbl.setText("Every part is going to the laser - click the orange button for those.")
            return
        # 1.28: marked 'printed' AFTER it's been sent - marking first left nothing to send
        self.mark_after = bool(getattr(self, 'cb_mark', None) is not None and self.cb_mark.isChecked())
        self.send_after = True
        if self.laser_rows() and not self.laser_gone():
            self._laser_too()
            self.sent_to.setdefault(LASER_KEY, set()).update(self.leaves[i][0] for i in self.laser_rows())
        for k_, _l in self.targets:
            if k_ != LASER_KEY:
                self.sent_to.setdefault(k_, set()).update(self.leaves[i][0] for i in self.rows_for(k_))
        self.accept()

    def mark_printed(self, quiet=False):
        """Everything that's going to the printer now is marked 'printed': later prints leave it out."""
        going = [self.leaves[i][0] for i in range(len(self.leaves)) if self.leaves[i][0] not in self.skip]
        if not going:
            if not quiet:
                self.lbl.setText("Nothing's going to the printer, so nothing to mark.")
            return
        self.printed |= set(going)
        self.refresh()
        if not quiet:
            self.lbl.setText("\u2714 %d part%s marked as printed - they're left out of later prints. 'Print the "
                             "printed ones again' (step 1) brings them back." % (len(going), "" if len(going) == 1 else "s"))

    def unmark_printed(self):
        n = len(self.printed)
        self.printed = set()
        if getattr(self, 'send_mode', None) == 'picked':
            self.skip = set()
            self.send_mode = 'all'
        self.refresh()
        self.lbl.setText("%d printed part%s will print again." % (n, "" if n == 1 else "s"))

    def use_and_scale_next(self, *_):
        if len(self.objects) < 2 or getattr(self, 'on_scale_next', None) is None:
            self.scale_next_after = True
            self.accept()
            return
        # several objects: this one (or, with 'All objects', every one not done yet) onto the bed
        if self.cur_obj is not None and self.cur_obj in self.done_objs:
            self.lbl_sl.setText("'%s' is on the gathered bed already. To redo it, use 'Take one off' on the Scale "
                                "page first, or pick another object under 'Object'." % self.objects[self.cur_obj][1])
            return
        todo = [self.cur_obj] if self.cur_obj is not None else \
            [j for j in range(len(self.objects)) if j not in self.done_objs]
        if not todo:
            self.lbl_sl.setText("Every object is on the bed already - press Done, then 'Preview the bed' or "
                                "'Send the bed to slicer'.")
            return
        said = []
        for j in todo:
            t, nm, _rows = self.objects[j]
            ok, words = self.on_scale_next(self.plan(), t, nm)
            if not ok:
                self.lbl_sl.setText("Couldn't put '%s' on the bed: %s" % (nm, words))
                return
            self.done_objs.add(j)
            said.append(words)
        self.fill_objects()
        left = [j for j in range(len(self.objects)) if j not in self.done_objs]
        if left:
            self.cb_obj.setCurrentIndex(left[0] + 1)      # on to the next object
            nxt = "Now '%s'." % self.objects[left[0]][1]
        else:
            nxt = "All %d objects are on the bed - press Done, then 'Preview the bed' or 'Send the bed to slicer'." % (
                len(self.objects))
        self.lbl_sl.setText("\u2714 " + " ".join(said) + "  " + nxt)

    # ---- several objects: one at a time
    def fill_objects(self):
        if self.cb_obj is None:
            return
        keep = self.cb_obj.currentIndex()
        self.cb_obj.blockSignals(True)
        self.cb_obj.clear()
        self.cb_obj.addItem("All objects (%d)" % len(self.objects))
        for j, (_t, nm, rows) in enumerate(self.objects):
            self.cb_obj.addItem("%s%d. %s  (%d part%s)" % ("\u2714 " if j in self.done_objs else "", j + 1, nm,
                                                         len(rows), "" if len(rows) == 1 else "s"))
        self.cb_obj.setCurrentIndex(max(0, keep))
        self.cb_obj.blockSignals(False)
        n = len(self.done_objs)
        self.lbl_obj.setText("%d of %d on the gathered bed (\u2714)" % (n, len(self.objects)) if n else "")

    def object_picked(self, i):
        """Object list: 0 = all of them, else just that object (the others hidden)."""
        j = i - 1
        if not (0 <= j < len(self.objects)):
            self.cur_obj = None
            self.hidden_parts = set()
        else:
            self.cur_obj = j
            mine = set(self.objects[j][2])
            self.hidden_parts = {self.leaves[r][0] for r in range(len(self.leaves)) if r not in mine}
        self.hidden_pieces = set()
        self.table.clearSelection()
        self.refresh()
        try:
            self.canvas.view()
        except Exception:
            pass

    def set_slicer(self, name, key):
        self.set_slicers_for([name], key)


def lay_out(parts, row_width, gap):
    """Lays the parts (already in mm) side by side on the bed in rows, each standing on z = 0,
    the whole lot centred on the origin. Returns the parts moved, and the total size."""
    placed = []
    x = y = row_h = 0.0
    for name, tris in parts:
        xs = [c[0] for t in tris for c in t]
        ys = [c[1] for t in tris for c in t]
        zs = [c[2] for t in tris for c in t]
        w, d = max(xs) - min(xs), max(ys) - min(ys)
        if x > 0 and x + w > row_width:
            x, y, row_h = 0.0, y + row_h + gap, 0.0
        dx, dy, dz = x - min(xs), y - min(ys), -min(zs)
        placed.append((name, [tuple((c[0] + dx, c[1] + dy, c[2] + dz) for c in t) for t in tris]))
        x += w + gap
        row_h = max(row_h, d)
    allx = [c[0] for _, tr in placed for t in tr for c in t]
    ally = [c[1] for _, tr in placed for t in tr for c in t]
    allz = [c[2] for _, tr in placed for t in tr for c in t]
    cx, cy = (min(allx) + max(allx)) / 2, (min(ally) + max(ally)) / 2
    placed = [(n, [tuple((c[0] - cx, c[1] - cy, c[2]) for c in t) for t in tr]) for n, tr in placed]
    return placed, (max(allx) - min(allx), max(ally) - min(ally), max(allz) - min(allz))


# ---------------------------------------------------------------------------
# Every bed in one window (version 1.36). PrusaSlicer 2.9 and later has up to nine beds side by side; a piece
# belongs to the bed it's lying on. How far apart they are goes by the size of the bed in PrusaSlicer's own
# printer settings, so those are read (never changed).
# ---------------------------------------------------------------------------
PRUSA_BEDS = 9


def _prusa_folder():
    import sys
    for d in ([os.path.join(os.environ.get('APPDATA', ''), "PrusaSlicer")] if os.environ.get('APPDATA') else []) + [
            os.path.join(os.path.expanduser("~"), "Library", "Application Support", "PrusaSlicer"),
            os.path.join(os.path.expanduser("~"), ".config", "PrusaSlicer")]:
        if os.path.isfile(os.path.join(d, "PrusaSlicer.ini")):
            return d
    return ""


def _ini(path):
    """A slicer's settings file: {section: {name: value}} ('' = before the first section)."""
    out = {'': {}}
    sec = out['']
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for ln in f:
            ln = ln.strip()
            if not ln or ln[0] in '#;':
                continue
            if ln[0] == '[' and ln[-1] == ']':
                sec = out.setdefault(ln[1:-1], {})
            elif '=' in ln:
                k, v = ln.split('=', 1)
                sec[k.strip()] = v.strip()
    return out


def prusa_setup():
    """What PrusaSlicer is set to: (version as (2, 9, 4) or None, bed (x0, y0, x1, y1) or None)."""
    ver = bed = None
    try:
        d = _prusa_folder()
        if not d:
            return None, None
        main = _ini(os.path.join(d, "PrusaSlicer.ini"))
        for sec in main.values():
            if 'version' in sec and ver is None:
                m = re.match(r"(\d+)\.(\d+)(?:\.(\d+))?", sec['version'])
                if m:
                    ver = tuple(int(q or 0) for q in m.groups())
        name = (main.get('presets') or {}).get('printer', '')
        packs = {}

        def shape(nm, depth=0):
            """The bed of a printer: its own, or the one it's made from."""
            if not nm or depth > 12:
                return None
            own = os.path.join(d, "printer", nm + ".ini")
            sets = []
            if os.path.isfile(own):
                sets.append(_ini(own)[''])
            vd = os.path.join(d, "vendor")
            for fn in (sorted(os.listdir(vd)) if os.path.isdir(vd) else []):
                if fn.lower().endswith(".ini"):
                    if fn not in packs:
                        packs[fn] = _ini(os.path.join(vd, fn))
                    q = packs[fn].get("printer:" + nm)
                    if q is not None:
                        sets.append(q)
            for q in sets:
                if q.get('bed_shape'):
                    return q['bed_shape']
                for up in reversed([u.strip() for u in q.get('inherits', '').split(';') if u.strip()]):
                    got = shape(up, depth + 1)
                    if got:
                        return got
            return None
        sh = shape(name)
        if sh:
            pts = [tuple(float(c) for c in p.split('x')) for p in sh.split(',')]
            bed = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
    except Exception:
        import traceback
        traceback.print_exc()
    return ver, bed


_PRUSA_VER = [None, None]


def prusa_version():
    """PrusaSlicer's version, as (2, 9, 4), or None - read again only when its settings file changes."""
    try:
        p = os.path.join(_prusa_folder(), "PrusaSlicer.ini")
        t = os.path.getmtime(p)
        if _PRUSA_VER[0] != (p, t):
            _PRUSA_VER[:] = [(p, t), None]
            for sec in _ini(p).values():
                m = re.match(r"(\d+)\.(\d+)(?:\.(\d+))?", sec.get('version', ''))
                if m:
                    _PRUSA_VER[1] = tuple(int(q or 0) for q in m.groups())
                    break
        return _PRUSA_VER[1]
    except Exception:
        return None


def prusa_single():
    """True when PrusaSlicer is set to 'Allow just a single instance'."""
    try:
        for sec in _ini(os.path.join(_prusa_folder(), "PrusaSlicer.ini")).values():
            if 'single_instance' in sec:
                return sec['single_instance'] == '1'
    except Exception:
        pass
    return False


def prusa_cell(i):
    """Where PrusaSlicer puts bed number i (0 = the first): (across, back) in beds."""
    if i <= 0:
        return 0, 0
    k = i + 1
    a = 1
    while (a + 1) * (a + 1) < k:
        a += 1
    k -= a * a
    return (a, k - 1) if k <= a else (k - a - 1, a)


def plate_slicer(path):
    """'Bambu Studio' or 'OrcaSlicer' when that's the slicer, else "". Both take up to 36 plates in a window."""
    nm = os.path.basename(str(path or "")).lower()
    return "Bambu Studio" if 'bambu' in nm else "OrcaSlicer" if 'orca' in nm else ""


PLATES = 36


def plates_apart(beds, w, d):
    """Several beds' pieces set out side by side with clear space between, for a slicer that shares them out itself."""
    cols = int(math.ceil(math.sqrt(len(beds))))
    out = []
    for i, b in enumerate(beds):
        ox, oy = (i % cols) * w * 1.2, -(i // cols) * d * 1.2
        out += [(n, [tuple((p[0] + ox, p[1] + oy, p[2]) for p in t) for t in tr]) for n, tr in b]
    return out


def beds_together(beds, bed, spacer="Spacer - not printed"):
    """Several beds' pieces in one lot, each on its own bed as PrusaSlicer sets them out. beds: [[(name, tris)]]
    laid out round (0, 0). bed: (x0, y0, x1, y1). It centres whatever it opens, so a tiny block marked not to
    print goes at the far corner to keep the middle where it should be. Returns (parts, names not printed)."""
    x0, y0, x1, y1 = bed
    w, d = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    gap = min(100.0, math.hypot(w, d) * 0.3)
    out = []
    for i, b in enumerate(beds):
        a, c = prusa_cell(i)
        ox, oy = cx + a * (w + gap), cy + c * (d + gap)
        for n, tr in b:
            out.append((n, [tuple((p[0] + ox, p[1] + oy, p[2]) for p in t) for t in tr]))
    P = [p for _n, tr in out for t in tr for p in t]
    lo = [min(p[k] for p in P) for k in (0, 1, 2)]
    hi = [max(p[k] for p in P) for k in (0, 1)]
    s_ = 1.0
    corner = []
    for k, c in enumerate((cx, cy)):
        far, near = hi[k] - c, c - lo[k]
        # the far side is matched on the near side (or the other way about): the outer edge of the block
        corner.append((c - far, c - far + s_) if far >= near else (c + near - s_, c + near))
    (ax, bx), (ay, by) = corner
    z0 = lo[2]
    v = [(x, y, z) for z in (z0, z0 + s_) for y in (ay, by) for x in (ax, bx)]
    tri = []
    for a, b, c, e in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        tri += [(v[a], v[b], v[c]), (v[a], v[c], v[e])]
    out.append((spacer, tri))
    return out, (spacer,)


def open_in_slicer(files, slicer=""):
    """Opens the saved file(s): in the slicer you named (all at once, so they load together),
    or else in whatever program Windows opens that type of file with. Returns a note."""
    import subprocess
    import sys
    files = [f for f in files if f]
    if not files:
        return ""
    try:
        if slicer and os.path.exists(slicer):
            subprocess.Popen([slicer] + files)
            return "Opened in %s." % os.path.basename(slicer)
        target = os.path.dirname(files[0]) if len(files) > 1 else files[0]
        if hasattr(os, 'startfile'):
            os.startfile(target)
        elif sys.platform == 'darwin':
            subprocess.Popen(['open', target])
        else:
            subprocess.Popen(['xdg-open', target])
        if len(files) > 1:
            return ("Opened the folder (%d files). Set your slicer's program in the window to have them "
                    "all opened in it at once." % len(files))
        return "Opened it with your default program for that type of file."
    except Exception as e:
        return "Couldn't open it (%s)." % e



def bounds(verts):
    pts = [p for p in (vertex_to_vector3d(v) for v in verts) if p is not None]
    if not pts:
        raise RuntimeError("Could not read the position of any selected vertex.")
    lo = QVector3D(min(p.x() for p in pts), min(p.y() for p in pts), min(p.z() for p in pts))
    hi = QVector3D(max(p.x() for p in pts), max(p.y() for p in pts), max(p.z() for p in pts))
    return lo, hi


def pivot_point(kind, lo, hi):
    if kind == "origin":
        return QVector3D(0, 0, 0)
    if kind == "corner":
        return QVector3D(lo.x(), lo.y(), lo.z())
    if kind == "centre":
        return QVector3D((lo.x() + hi.x()) / 2, (lo.y() + hi.y()) / 2, (lo.z() + hi.z()) / 2)
    return QVector3D((lo.x() + hi.x()) / 2, (lo.y() + hi.y()) / 2, lo.z())   # bottom centre


def set_vertex(v, p):
    """Moves a vertex to p using whichever mechanism the vertex object supports.
    Returns True only if the vertex is verifiably at p afterwards."""
    x, y, z = p.x(), p.y(), p.z()
    attempts = []
    if isinstance(v, QVector3D):
        attempts.append(lambda: (v.setX(x), v.setY(y), v.setZ(z)))
    for name in ('pos', 'position', 'co'):
        if hasattr(v, name):
            attempts.append(lambda n=name: setattr(v, n, QVector3D(x, y, z)))
            attempts.append(lambda n=name: getattr(v, n).setX(x) or getattr(v, n).setY(y) or getattr(v, n).setZ(z))
    if all(hasattr(v, a) and not callable(getattr(v, a)) for a in 'xyz'):
        attempts.append(lambda: (setattr(v, 'x', x), setattr(v, 'y', y), setattr(v, 'z', z)))
    if callable(getattr(v, 'set', None)):
        attempts.append(lambda: v.set(x, y, z))
    tol = 1e-6 * (1.0 + abs(x) + abs(y) + abs(z))
    for attempt in attempts:
        try:
            attempt()
        except Exception:
            continue
        q = vertex_to_vector3d(v)
        if q is not None and abs(q.x() - x) < tol and abs(q.y() - y) < tol and abs(q.z() - z) < tol:
            return True
    return False


def refresh_meshes(meshes):
    for m in meshes:
        for name in ('recompute_normals', 'update_normals', 'rebuild', 'invalidate'):
            fn = getattr(m, name, None)
            if callable(fn):
                try:
                    fn()
                except Exception:
                    pass


def guess_unit(size):
    """IngeTrazo stores models in metres. Only something over 500 'metres' long is taken to be a
    model that came in from millimetres without being converted."""
    return "m" if max(size) < 500.0 else "mm"


# ---------------------------------------------------------------------------
# Dialog
# ---------------------------------------------------------------------------


def _mm(x):
    """A size in mm, with enough figures to read: 1234, 12.3, 0.20, 0.0057."""
    a = abs(x)
    if a >= 100:
        return "%.0f" % x
    if a >= 1:
        return "%.1f" % x
    if a >= 0.01:
        return "%.2f" % x
    return "%.2g" % x



def selection_size(entities):
    """((x, y, z) size in model units, 'Selected: ...' text) for what's selected."""
    verts, faces, meshes = collect(entities)
    if not verts:
        return (0.0, 0.0, 0.0), "Nothing selected - select the object (a group, or its faces)."
    lo, hi = bounds(verts)
    try:
        wl = world_loops(entities)             # a moved or turned component: its real size
        if wl:
            lo, hi = loops_bounds(wl)
    except Exception:
        pass
    return (hi.x() - lo.x(), hi.y() - lo.y(), hi.z() - lo.z()), \
        "Selected: %d vertices, %d faces" % (len(verts), len(faces))


# ---------------------------------------------------------------------------
# The preview box: the selection (or its pieces) in 3D, turned with the mouse
# ---------------------------------------------------------------------------
def right_click(cv, ev):
    """The right button let go: if it hadn't moved the picture, whoever's listening gets the piece under it."""
    at, cv._rclick = getattr(cv, '_rclick', None), None
    fn = getattr(cv, 'on_menu', None)
    if at is None or fn is None:
        return
    mx, my = cv._pos(ev)
    if abs(mx - at[0]) + abs(my - at[1]) > 4:
        return
    try:
        gp = ev.globalPosition().toPoint()
    except Exception:
        gp = ev.globalPos()
    fn(cv.part_at(mx, my), gp)


class PreviewCanvas(QWidget):
    """Shows the pieces [(name, colour, tris)] shaded, outlined where the surfaces fold.
    Left-drag turns it, the wheel zooms on the pointer, right-drag moves it, double-click fits it
    again, a click on a piece names it. A print bed (x, y in mm) can be drawn under it, and red
    lines (gaps found by a check)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 300)
        self.az, self.el = 52.0, 30.0
        self.zoom, self.pan = 1.0, (0.0, 0.0)
        self.parts, self.big, self.items = [], [], []
        self.bed = None
        self.marks = []
        self.lines_2d = []
        self.overlay = []
        self.picked = None
        self.on_pick = None
        self.empty_text = "Select an object (a group, or its faces)"
        self._spin = self._drag = None
        self.moving = False
        self._need_view = False
        self._n = 0
        self.centre, self.radius = (0.0, 0.0, 0.0), 1.0
        self.axes = _view_axes(self.az, self.el)

    # ---- what's shown
    def set_parts(self, parts, bed=None, marks=None, keep_view=True):
        self.parts = parts or []
        self.bed = bed
        self.marks = marks or []
        self.picked = None
        total = sum(len(t) for _n, _c, t in self.parts) or 1
        # every triangle drawn (thinning them out made holes and stripes), up to a very big model
        keep = min(1.0, 250000.0 / total)
        prep = [_prep_part(t, max(1, int(len(t) * keep) + 1)) for _n, _c, t in self.parts]
        pts = [q for pp in prep for t, _n, _f in pp for q in t]
        if self.bed:
            bx, by = self.bed[0] / 2.0, self.bed[1] / 2.0
            pts += [(-bx, -by, 0.0), (bx, by, 0.0)]
        if pts:
            span = max(max(q[k] for q in pts) - min(q[k] for q in pts) for k in range(3)) or 1.0
            size = span / 12.0
            for _try in range(5):
                self.big = [_split_big(pp, size) for pp in prep]
                if sum(len(b) for b in self.big) <= 24000:
                    break
                size *= 1.6
            c3 = tuple((max(q[k] for q in pts) + min(q[k] for q in pts)) / 2.0 for k in range(3))
            self.centre = c3
            self.radius = max(1e-12, max(math.sqrt(sum((q[k] - c3[k]) ** 2 for k in range(3)))
                                         for q in pts[::max(1, len(pts) // 5000)] + pts[-2:]))
        else:
            self.big = []
            self.centre, self.radius = (0.0, 0.0, 0.0), 1.0
        if not keep_view:
            self.zoom, self.pan = 1.0, (0.0, 0.0)
        self.view()
        self.update()

    def set_marks(self, marks):
        self.marks = marks or []
        self.update()

    def set_view(self, az, el):
        self.az, self.el = az, el
        self.zoom, self.pan = 1.0, (0.0, 0.0)
        self.view()
        self.update()

    def view(self):
        D, R, U = _view_axes(self.az, self.el)
        self.axes = (D, R, U)
        items = []
        for i, pp in enumerate(self.big):
            items += _project(pp, D, R, U, i)
        items.sort(key=lambda e: -e[0])
        self.items = items

    def _map(self):
        _D, R, U = self.axes
        c = self.centre
        cx = c[0] * R[0] + c[1] * R[1] + c[2] * R[2]
        cy = -(c[0] * U[0] + c[1] * U[1] + c[2] * U[2])
        w, h = self.width() - 20, self.height() - 20
        sc = min(w, h) / (2.0 * self.radius) * 1.05 * self.zoom
        return sc, 10 + w / 2 - cx * sc + self.pan[0], 10 + h / 2 - cy * sc + self.pan[1]

    def _to2d(self, p, sc, ox, oy):
        _D, R, U = self.axes
        x = p[0] * R[0] + p[1] * R[1] + p[2] * R[2]
        y = -(p[0] * U[0] + p[1] * U[1] + p[2] * U[2])
        return ox + x * sc, oy + y * sc

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPolygonF, QPen, QLinearGradient, QBrush
        from PySide6.QtCore import QPointF, Qt
        if self._need_view:
            self._need_view = False
            self.view()
        p = QPainter(self)
        if not self.moving:
            p.setRenderHint(QPainter.Antialiasing)
        g = QLinearGradient(0, 0, 0, self.height())
        g.setColorAt(0.0, QColor(252, 252, 250))
        g.setColorAt(1.0, QColor(214, 220, 226))
        p.fillRect(self.rect(), QBrush(g))
        sc, ox, oy = self._map()
        if self.bed:
            bx, by = self.bed[0] / 2.0, self.bed[1] / 2.0
            corners = [(-bx, -by, 0.0), (bx, -by, 0.0), (bx, by, 0.0), (-bx, by, 0.0)]
            poly = QPolygonF([QPointF(*self._to2d(c, sc, ox, oy)) for c in corners])
            p.setBrush(QColor(236, 238, 242))
            p.setPen(QPen(QColor(120, 130, 145), 1.2))
            p.drawPolygon(poly)
            p.setPen(QPen(QColor(200, 205, 214), 0.6))
            step = 10.0 if max(bx, by) <= 200 else 50.0
            x = -bx + step
            while x < bx - 1e-6:
                p.drawLine(QPointF(*self._to2d((x, -by, 0), sc, ox, oy)), QPointF(*self._to2d((x, by, 0), sc, ox, oy)))
                x += step
            y = -by + step
            while y < by - 1e-6:
                p.drawLine(QPointF(*self._to2d((-bx, y, 0), sc, ox, oy)), QPointF(*self._to2d((bx, y, 0), sc, ox, oy)))
                y += step
        if not self.items:
            p.setPen(QColor(90, 90, 90))
            p.drawText(self.rect(), Qt.AlignCenter, self.empty_text)
        edge = QPen(QColor(35, 35, 35), 0.9)
        quick = max(1, len(self.items) // 25000) if self.moving else 1
        for n_, (_d, i, pts, sh, ed) in enumerate(self.items):
            if quick > 1 and n_ % quick:
                continue
            base = self.parts[i][1] if i < len(self.parts) else (180, 180, 180)
            if i == self.picked:
                base = (255, 225, 40)
            col = QColor(int(base[0] * sh), int(base[1] * sh), int(base[2] * sh))
            p.setBrush(col)
            p.setPen(QPen(col, 0.7))
            p.drawPolygon(QPolygonF([QPointF(ox + x * sc, oy + y * sc) for x, y in pts]))
            if ed:
                p.setPen(edge)
                for a, b in ed:
                    p.drawLine(QPointF(ox + a[0] * sc, oy + a[1] * sc), QPointF(ox + b[0] * sc, oy + b[1] * sc))
        if self.marks:
            p.setPen(QPen(QColor(220, 20, 30), 2.2))
            for a, b in self.marks:
                p.drawLine(QPointF(*self._to2d(a, sc, ox, oy)), QPointF(*self._to2d(b, sc, ox, oy)))
        # the words over the top: sizes, the picked piece
        p.setPen(QColor(30, 30, 30))
        y = 18
        for ln in self.overlay:
            p.drawText(10, y, ln)
            y += 16
        if self.picked is not None and self.picked < len(self.parts):
            nm = self.parts[self.picked][0]
            sz = getattr(self, 'piece_sizes', {}).get(self.picked, "")
            p.drawText(10, y + 4, "Picked: %s  %s" % (nm, sz))
        if getattr(self, '_quiet', False):
            p.end()
            return
        p.setPen(QColor(100, 100, 100))
        p.drawText(8, self.height() - 8, "Left-drag: turn   Wheel: zoom   Right-drag: move   "
                                         "Double-click: fit   Click: name a piece")
        p.end()

    # ---- the mouse
    def _pos(self, ev):
        try:
            q = ev.position()
            return q.x(), q.y()
        except Exception:
            return ev.x(), ev.y()

    def _start_moving(self):
        self.moving = True
        self._n += 1
        n = self._n
        try:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(220, lambda: self._settle(n))
        except Exception:
            pass

    def _settle(self, n):
        if n != self._n or self._spin is not None:
            return
        self.moving = False
        self.update()

    def wheelEvent(self, ev):
        try:
            dy = ev.angleDelta().y()
        except Exception:
            dy = 0
        if not dy:
            return
        mx, my = self._pos(ev)
        sc, ox, oy = self._map()
        wx, wy = (mx - ox) / sc, (my - oy) / sc
        self.zoom = max(0.2, min(80.0, self.zoom * 1.15 ** (dy / 120.0)))
        sc2, ox2, oy2 = self._map()
        self.pan = (self.pan[0] + mx - (ox2 + wx * sc2), self.pan[1] + my - (oy2 + wy * sc2))
        self._start_moving()
        self.update()

    def mouseDoubleClickEvent(self, ev):
        self.zoom, self.pan = 1.0, (0.0, 0.0)
        self.update()

    def mousePressEvent(self, ev):
        from PySide6.QtCore import Qt
        mx, my = self._pos(ev)
        try:
            if ev.button() in (Qt.RightButton, Qt.MiddleButton):
                self._drag = (mx, my, self.pan[0], self.pan[1])
                self._rclick = (mx, my) if ev.button() == Qt.RightButton else None
                return
        except Exception:
            pass
        self._spin = (mx, my, self.az, self.el, False)

    def mouseMoveEvent(self, ev):
        mx, my = self._pos(ev)
        if self._spin is not None:
            x0, y0, az0, el0, moved = self._spin
            if not moved and abs(mx - x0) + abs(my - y0) <= 4:
                return
            self._spin = (x0, y0, az0, el0, True)
            self.az = (az0 - (mx - x0) * 0.45) % 360.0
            self.el = max(-89.0, min(89.0, el0 + (my - y0) * 0.35))
            self.moving = True
            self._need_view = True
            self.update()
            return
        if self._drag is not None:
            self.pan = (self._drag[2] + mx - self._drag[0], self._drag[3] + my - self._drag[1])
            self._start_moving()
            self.update()

    def mouseReleaseEvent(self, ev):
        sp, self._spin = self._spin, None
        self._drag = None
        if sp is None:
            right_click(self, ev)
            return
        if sp[4]:
            self.moving = False
            self._need_view = True
            self.update()
            return
        i = self.part_at(sp[0], sp[1])
        self.picked = i
        self.update()
        if self.on_pick is not None:
            try:
                self.on_pick(i)
            except Exception:
                pass

    def part_at(self, mx, my):
        if not self.items:
            return None
        sc, ox, oy = self._map()
        x, y = (mx - ox) / sc, (my - oy) / sc

        def inside(pts):
            (ax, ay), (bx, by), (cx, cy) = pts
            d1 = (x - bx) * (ay - by) - (ax - bx) * (y - by)
            d2 = (x - cx) * (by - cy) - (bx - cx) * (y - cy)
            d3 = (x - ax) * (cy - ay) - (cx - ax) * (y - ay)
            return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))
        for _d, i, pts, _sh, _ed in reversed(self.items):
            if inside(pts):
                return i
        return None

    def picture(self, size):
        """A picture of the preview as it is now, size pixels across (for PNG export)."""
        from PySide6.QtGui import QPixmap
        from PySide6.QtCore import QSize
        keep = self.overlay, self.picked
        self.overlay, self.picked = [], None
        self._quiet = True
        try:
            w, h = max(1, self.width()), max(1, self.height())
            k = size / float(max(w, h))
            pm = QPixmap(QSize(int(w * k), int(h * k)))
            try:
                pm.setDevicePixelRatio(k)
            except Exception:
                pass
            self.render(pm)
            return pm
        finally:
            self.overlay, self.picked = keep
            self._quiet = False


# ---------------------------------------------------------------------------
# The fast preview: the same box, drawn by the graphics card (OpenGL). Turning, zooming and
# moving are instant, every triangle is drawn with proper depth (nothing pokes through), smooth
# edges, and lighting that shows the shape. If the graphics card can't do it, the plain
# PreviewCanvas above is put back in its place by itself.
# ---------------------------------------------------------------------------
_GL = {'COLOR': 0x4000, 'DEPTH': 0x0100, 'DEPTH_TEST': 0x0B71, 'TRIANGLES': 0x0004, 'LINES': 0x0001,
       'OFFSET_FILL': 0x8037, 'BLEND': 0x0BE2, 'FLOAT': 0x1406, 'CULL': 0x0B44, 'LEQUAL': 0x0203,
       'SRC_ALPHA': 0x0302, 'ONE_MINUS_SRC_ALPHA': 0x0303, 'MULTISAMPLE': 0x809D, 'SCISSOR': 0x0C11,
       'STENCIL': 0x0B90}

_GL_TRI_VS = """
attribute vec3 a_pos;
attribute vec3 a_nrm;
attribute vec3 a_col;
attribute float a_id;
uniform mat4 u_mvp;
varying vec3 v_nrm;
varying vec3 v_col;
varying float v_id;
void main() {
    v_nrm = a_nrm;
    v_col = a_col;
    v_id = a_id;
    gl_Position = u_mvp * vec4(a_pos, 1.0);
}
"""

_GL_TRI_FS = """
#ifdef GL_ES
precision mediump float;
#endif
uniform vec3 u_light;
uniform vec3 u_look;
uniform float u_picked;
uniform float u_pick;
varying vec3 v_nrm;
varying vec3 v_col;
varying float v_id;
void main() {
    float id = floor(v_id + 0.5);
    if (u_pick > 0.5) {
        float k = id + 1.0;
        gl_FragColor = vec4(mod(k, 256.0) / 255.0, floor(k / 256.0) / 255.0, 1.0, 1.0);
        return;
    }
    vec3 n = normalize(v_nrm);
    if (dot(n, u_look) > 0.0) n = -n;            // both sides lit, so a face the wrong way round still shows
    vec3 h = normalize(u_light - u_look);
    float sh = 0.36 + 0.46 * max(0.0, dot(n, u_light)) + 0.24 * max(0.0, -dot(n, u_look));
    float sp = pow(max(0.0, dot(n, h)), 40.0) * 0.18;
    vec3 c = v_col;
    if (abs(id - u_picked) < 0.5) c = vec3(1.0, 0.882, 0.157);
    gl_FragColor = vec4(min(c * sh + vec3(sp), vec3(1.0)), 1.0);
}
"""

_GL_LINE_VS = """
attribute vec3 a_pos;
uniform mat4 u_mvp;
void main() {
    gl_Position = u_mvp * vec4(a_pos, 1.0);
}
"""

_GL_LINE_FS = """
#ifdef GL_ES
precision mediump float;
#endif
uniform vec4 u_col;
void main() {
    gl_FragColor = u_col;
}
"""

GL_MAX_TRIS = 1500000        # triangles drawn (a huge model above that is thinned out)
GL_MAX_EDGE_TRIS = 400000    # fold lines worked out up to this many triangles


def _gl_float(prog, name, v):
    try:
        prog.setUniformValue1f(name, v)
    except Exception:
        prog.setUniformValue(name, float(v))


def _gl_ok():
    try:
        from PySide6.QtOpenGLWidgets import QOpenGLWidget          # noqa: F401
        from PySide6.QtOpenGL import QOpenGLShaderProgram, QOpenGLBuffer   # noqa: F401
        return True
    except Exception:
        return False


def make_preview_canvas(parent, owner=None):
    """The fast (graphics card) preview if this PC can do it, otherwise the plain one.
    On a Mac the graphics-card preview came out upside down, so a Mac gets the plain one."""
    import sys
    if sys.platform == 'darwin':
        return PreviewCanvas(parent)
    if _gl_ok():
        try:
            return GLPreviewCanvas(parent, owner)
        except Exception:
            pass
    return PreviewCanvas(parent)


def _gl_base():
    try:
        from PySide6.QtOpenGLWidgets import QOpenGLWidget
        return QOpenGLWidget
    except Exception:
        return QWidget


class GLPreviewCanvas(_gl_base()):
    """Same as PreviewCanvas (same calls, same mouse), drawn by the graphics card."""

    def __init__(self, parent=None, owner=None):
        super().__init__(parent)
        from PySide6.QtGui import QSurfaceFormat
        fmt = QSurfaceFormat()
        fmt.setDepthBufferSize(24)
        fmt.setStencilBufferSize(8)
        fmt.setSamples(4)                          # smooth edges
        self.setFormat(fmt)
        self.setMinimumSize(320, 300)
        self.owner = owner
        self.az, self.el = 52.0, 30.0
        self.zoom, self.pan = 1.0, (0.0, 0.0)
        self.parts, self.bed, self.marks = [], None, []
        self.overlay, self.picked, self.on_pick = [], None, None
        self.piece_sizes = {}
        self.empty_text = "Select an object (a group, or its faces)"
        self.lines_2d = []
        self._spin = self._drag = None
        self._quiet = False
        self.centre, self.radius = (0.0, 0.0, 0.0), 1.0
        self.axes = _view_axes(self.az, self.el)
        self.items = []                 # kept for anything that asks whether something is shown
        self.big = []
        self.thinned = False
        self._tri_data = self._edge_data = self._bed_fill = self._bed_grid = None
        self._n_tri = self._n_edge = self._n_bed_fill = self._n_bed_grid = 0
        self._dirty = True
        self._ready = False
        self._broken = False
        self._swapped = False
        self.f = None

    # ---- what's shown
    def set_parts(self, parts, bed=None, marks=None, keep_view=True):
        from array import array
        self.parts = parts or []
        self.bed = bed
        self.marks = marks or []
        self.picked = None
        total = sum(len(t) for _n, _c, t in self.parts)
        step = max(1, int(math.ceil(total / float(GL_MAX_TRIS)))) if total else 1
        self.thinned = step > 1
        want_edges = total <= GL_MAX_EDGE_TRIS
        tri = array('f')
        edge = array('f')
        lo = [1e30, 1e30, 1e30]
        hi = [-1e30, -1e30, -1e30]
        sqrt = math.sqrt
        for i, (_nm, col, tris) in enumerate(self.parts):
            cr, cg, cb = col[0] / 255.0, col[1] / 255.0, col[2] / 255.0
            fi = float(i)
            src = tris[::step] if step > 1 else tris
            for t in src:
                try:
                    a, b, c = t
                    ax, ay, az = a[0], a[1], a[2]
                    bx, by, bz = b[0], b[1], b[2]
                    cx, cy, cz = c[0], c[1], c[2]
                except Exception:
                    continue
                ux, uy, uz = bx - ax, by - ay, bz - az
                wx, wy, wz = cx - ax, cy - ay, cz - az
                nx, ny, nz = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx
                L = sqrt(nx * nx + ny * ny + nz * nz)
                if L < 1e-18:
                    continue
                nx, ny, nz = nx / L, ny / L, nz / L
                tri.extend((ax, ay, az, nx, ny, nz, cr, cg, cb, fi,
                            bx, by, bz, nx, ny, nz, cr, cg, cb, fi,
                            cx, cy, cz, nx, ny, nz, cr, cg, cb, fi))
                for x, y, z in ((ax, ay, az), (bx, by, bz), (cx, cy, cz)):
                    if x < lo[0]: lo[0] = x
                    if x > hi[0]: hi[0] = x
                    if y < lo[1]: lo[1] = y
                    if y > hi[1]: hi[1] = y
                    if z < lo[2]: lo[2] = z
                    if z > hi[2]: hi[2] = z
            if want_edges and tris:
                try:
                    for ti, e in fold_edges(tris, GL_MAX_EDGE_TRIS):     # remembered (1.5)
                        t = tris[ti]
                        p_, q_ = t[e], t[(e + 1) % 3]
                        edge.extend((p_[0], p_[1], p_[2], q_[0], q_[1], q_[2]))
                except Exception:
                    pass
        if self.bed:
            bx, by = self.bed[0] / 2.0, self.bed[1] / 2.0
            lo = [min(lo[0], -bx), min(lo[1], -by), min(lo[2], 0.0)]
            hi = [max(hi[0], bx), max(hi[1], by), max(hi[2], 0.0)]
        if lo[0] <= hi[0]:
            c3 = tuple((lo[k] + hi[k]) / 2.0 for k in range(3))
            self.centre = c3
            self.radius = max(1e-9, 0.5 * sqrt(sum((hi[k] - lo[k]) ** 2 for k in range(3))))
        else:
            self.centre, self.radius = (0.0, 0.0, 0.0), 1.0
        # the bed: a plate with a grid, just under the pieces so they sit on it cleanly
        bf, bg = array('f'), array('f')
        if self.bed:
            bx, by = self.bed[0] / 2.0, self.bed[1] / 2.0
            z0 = -self.radius * 0.003
            z1 = -self.radius * 0.0015
            bf.extend((-bx, -by, z0, bx, -by, z0, bx, by, z0, -bx, -by, z0, bx, by, z0, -bx, by, z0))
            step_g = 10.0 if max(bx, by) <= 200 else 50.0
            x = -bx + step_g
            while x < bx - 1e-6:
                bg.extend((x, -by, z1, x, by, z1))
                x += step_g
            y = -by + step_g
            while y < by - 1e-6:
                bg.extend((-bx, y, z1, bx, y, z1))
                y += step_g
            for (x0, y0, x1, y1) in ((-bx, -by, bx, -by), (bx, -by, bx, by), (bx, by, -bx, by), (-bx, by, -bx, -by)):
                bg.extend((x0, y0, z1, x1, y1, z1))
        self._tri_data, self._edge_data = tri, edge
        self._bed_fill, self._bed_grid = bf, bg
        self._n_tri = len(tri) // 10
        self._n_edge = len(edge) // 3
        self._n_bed_fill = len(bf) // 3
        self._n_bed_grid = len(bg) // 3
        self.items = [1] if self._n_tri else []
        self._dirty = True
        if not keep_view:
            self.zoom, self.pan = 1.0, (0.0, 0.0)
        self.update()

    def set_marks(self, marks):
        self.marks = marks or []
        self.update()

    def set_view(self, az, el):
        self.az, self.el = az, el
        self.zoom, self.pan = 1.0, (0.0, 0.0)
        self.view()
        self.update()

    def view(self):
        self.axes = _view_axes(self.az, self.el)

    def _map(self):
        _D, R, U = self.axes
        c = self.centre
        cx = c[0] * R[0] + c[1] * R[1] + c[2] * R[2]
        cy = -(c[0] * U[0] + c[1] * U[1] + c[2] * U[2])
        w, h = self.width() - 20, self.height() - 20
        sc = min(w, h) / (2.0 * self.radius) * 1.05 * self.zoom
        return sc, 10 + w / 2 - cx * sc + self.pan[0], 10 + h / 2 - cy * sc + self.pan[1]

    def _mvp(self, w=None, h=None):
        """Model mm -> the screen, matching _map exactly (looking straight on, no perspective)."""
        from PySide6.QtGui import QMatrix4x4
        w = float(w or self.width() or 1)
        h = float(h or self.height() or 1)
        D, R, U = self.axes
        sc, ox, oy = self._map()
        k = sc * (w / float(self.width() or 1))       # bigger picture: same view, more pixels
        ox, oy = ox * w / float(self.width() or 1), oy * h / float(self.height() or 1)
        c = self.centre
        cd = c[0] * D[0] + c[1] * D[1] + c[2] * D[2]
        dk = self.radius * 1.3
        return QMatrix4x4(2 * k / w * R[0], 2 * k / w * R[1], 2 * k / w * R[2], 2 * ox / w - 1,
                          2 * k / h * U[0], 2 * k / h * U[1], 2 * k / h * U[2], 1 - 2 * oy / h,
                          D[0] / dk, D[1] / dk, D[2] / dk, -cd / dk,
                          0, 0, 0, 1)

    # ---- the graphics card
    def initializeGL(self):
        try:
            from PySide6.QtOpenGL import QOpenGLShaderProgram, QOpenGLShader
            ctx = self.context()
            if ctx is None or not ctx.isValid():
                raise RuntimeError("no OpenGL")
            self.f = ctx.functions()
            vs = getattr(QOpenGLShader, 'Vertex', None) or QOpenGLShader.ShaderTypeBit.Vertex
            fs = getattr(QOpenGLShader, 'Fragment', None) or QOpenGLShader.ShaderTypeBit.Fragment
            self.p_tri = QOpenGLShaderProgram(self)
            ok = (self.p_tri.addShaderFromSourceCode(vs, _GL_TRI_VS) and
                  self.p_tri.addShaderFromSourceCode(fs, _GL_TRI_FS))
            for n, name in enumerate(('a_pos', 'a_nrm', 'a_col', 'a_id')):
                self.p_tri.bindAttributeLocation(name, n)
            ok = ok and self.p_tri.link()
            self.p_line = QOpenGLShaderProgram(self)
            ok = ok and (self.p_line.addShaderFromSourceCode(vs, _GL_LINE_VS) and
                         self.p_line.addShaderFromSourceCode(fs, _GL_LINE_FS))
            self.p_line.bindAttributeLocation('a_pos', 0)
            ok = ok and self.p_line.link()
            if not ok:
                raise RuntimeError("shaders")
            self.vao = None
            try:
                from PySide6.QtOpenGL import QOpenGLVertexArrayObject
                v = QOpenGLVertexArrayObject(self)
                if v.create():
                    self.vao = v
            except Exception:
                self.vao = None
            self.bufs = {}
            self._ready = True
            self._dirty = True
        except Exception:
            self._broken = True

    def _buf(self, key, data):
        """A graphics-card buffer filled with data (an array of floats)."""
        from PySide6.QtOpenGL import QOpenGLBuffer
        b = self.bufs.get(key)
        if b is None:
            b = QOpenGLBuffer()
            b.create()
            self.bufs[key] = b
        b.bind()
        raw = data.tobytes() if len(data) else b'\0\0\0\0'
        try:
            b.allocate(raw, len(raw))
        except Exception:
            from shiboken6 import VoidPtr
            b.allocate(VoidPtr(raw), len(raw))
        b.release()
        return b

    def _upload(self):
        from array import array
        self._buf('tri', self._tri_data or array('f'))
        self._buf('edge', self._edge_data or array('f'))
        self._buf('bedf', self._bed_fill or array('f'))
        self._buf('bedg', self._bed_grid or array('f'))
        self._dirty = False

    def _draw_lines(self, key, n, mvp, rgba, mode=None, data=None):
        if not n and data is None:
            return
        f, P = self.f, self.p_line
        if data is not None:
            if not len(data):
                return
            self._buf(key, data)
            n = len(data) // 3
        b = self.bufs[key]
        P.bind()
        P.setUniformValue('u_mvp', mvp)
        from PySide6.QtGui import QVector4D
        P.setUniformValue('u_col', QVector4D(*rgba))
        b.bind()
        P.enableAttributeArray(0)
        P.setAttributeBuffer(0, _GL['FLOAT'], 0, 3, 12)
        f.glDrawArrays(mode if mode is not None else _GL['LINES'], 0, n)
        P.disableAttributeArray(0)
        b.release()
        P.release()

    def _draw_scene(self, mvp, pick=False, quiet=False):
        """Everything in the box, with the depth test on. pick: each piece in its own flat colour."""
        from PySide6.QtGui import QVector3D
        f = self.f
        if self._dirty:
            self._upload()
        if self.vao is not None:
            self.vao.bind()
        f.glDisable(_GL['SCISSOR'])
        f.glDisable(_GL['STENCIL'])
        f.glDisable(_GL['CULL'])
        f.glDisable(_GL['BLEND'])
        f.glEnable(_GL['DEPTH_TEST'])
        f.glDepthFunc(_GL['LEQUAL'])
        try:
            f.glDepthMask(True)
        except Exception:
            f.glDepthMask(1)
        f.glClear(_GL['DEPTH'])
        try:
            f.glEnable(_GL['MULTISAMPLE'])
        except Exception:
            pass
        if not pick and self._n_bed_fill:
            self._draw_lines('bedf', self._n_bed_fill, mvp, (236 / 255., 238 / 255., 242 / 255., 1.0),
                             _GL['TRIANGLES'])
            self._draw_lines('bedg', self._n_bed_grid, mvp, (195 / 255., 201 / 255., 211 / 255., 1.0))
        if self._n_tri:
            D, _R, _U = self.axes
            L = (-0.3, -0.45, 0.84) if D[2] <= 0 else (-0.3, -0.45, -0.84)
            ll = math.sqrt(sum(x * x for x in L))
            P = self.p_tri
            b = self.bufs['tri']
            P.bind()
            P.setUniformValue('u_mvp', mvp)
            P.setUniformValue('u_light', QVector3D(L[0] / ll, L[1] / ll, L[2] / ll))
            P.setUniformValue('u_look', QVector3D(D[0], D[1], D[2]))
            _gl_float(P, 'u_picked', float(self.picked) if self.picked is not None else -10.0)
            _gl_float(P, 'u_pick', 1.0 if pick else 0.0)
            b.bind()
            for n, (off, size) in enumerate(((0, 3), (12, 3), (24, 3), (36, 1))):
                P.enableAttributeArray(n)
                P.setAttributeBuffer(n, _GL['FLOAT'], off, size, 40)
            f.glEnable(_GL['OFFSET_FILL'])
            f.glPolygonOffset(1.0, 1.0)              # the faces sit just behind their fold lines
            f.glDrawArrays(_GL['TRIANGLES'], 0, self._n_tri * 3)
            f.glDisable(_GL['OFFSET_FILL'])
            for n in range(4):
                P.disableAttributeArray(n)
            b.release()
            P.release()
            if not pick and self._n_edge:
                f.glEnable(_GL['BLEND'])
                f.glBlendFunc(_GL['SRC_ALPHA'], _GL['ONE_MINUS_SRC_ALPHA'])
                self._draw_lines('edge', self._n_edge, mvp, (0.12, 0.12, 0.12, 0.85))
                f.glDisable(_GL['BLEND'])
        if not pick and self.marks:
            from array import array
            m = array('f')
            for a, bb in self.marks:
                m.extend((a[0], a[1], a[2], bb[0], bb[1], bb[2]))
            f.glDisable(_GL['DEPTH_TEST'])          # gaps found by a check always show
            try:
                f.glLineWidth(2.0)
            except Exception:
                pass
            self._draw_lines('marks', 0, mvp, (220 / 255., 20 / 255., 30 / 255., 1.0), data=m)
            try:
                f.glLineWidth(1.0)
            except Exception:
                pass
        f.glDisable(_GL['DEPTH_TEST'])
        if self.vao is not None:
            self.vao.release()

    def _background(self, p, w, h):
        from PySide6.QtGui import QColor, QLinearGradient, QBrush
        from PySide6.QtCore import QRectF
        g = QLinearGradient(0, 0, 0, h)
        g.setColorAt(0.0, QColor(252, 252, 250))
        g.setColorAt(1.0, QColor(214, 220, 226))
        p.fillRect(QRectF(0, 0, w, h), QBrush(g))

    def paintGL(self):
        from PySide6.QtGui import QPainter, QColor
        from PySide6.QtCore import Qt
        if self._broken or not self._ready:
            self._fall_back()
            return
        p = QPainter(self)
        try:
            self._background(p, self.width(), self.height())
            p.beginNativePainting()
            try:
                self._draw_scene(self._mvp())
            except Exception:
                self._broken = True
            finally:
                p.endNativePainting()
            if self._broken:
                p.end()
                self._fall_back()
                return
            p.setRenderHint(QPainter.Antialiasing)
            p.setRenderHint(QPainter.TextAntialiasing)
            if not self._n_tri:
                p.setPen(QColor(90, 90, 90))
                p.drawText(self.rect(), Qt.AlignCenter, self.empty_text)
            p.setPen(QColor(30, 30, 30))
            y = 18
            for ln in self.overlay:
                p.drawText(10, y, ln)
                y += 16
            if self.thinned:
                p.setPen(QColor(150, 90, 20))
                p.drawText(10, y, "A very big model: some of it is left out of this picture (not the files)")
                y += 16
                p.setPen(QColor(30, 30, 30))
            if self.picked is not None and self.picked < len(self.parts):
                nm = self.parts[self.picked][0]
                sz = (self.piece_sizes or {}).get(self.picked, "")
                p.drawText(10, y + 4, "Picked: %s  %s" % (nm, sz))
            if not self._quiet:
                p.setPen(QColor(100, 100, 100))
                p.drawText(8, self.height() - 8, "Left-drag: turn   Wheel: zoom   Right-drag: move   "
                                                 "Double-click: fit   Click: name a piece")
        finally:
            if p.isActive():
                p.end()

    def _fall_back(self):
        """The graphics card couldn't draw it: put the plain preview in this one's place."""
        if self._swapped:
            return
        self._swapped = True
        try:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self._swap)
        except Exception:
            pass

    def _swap(self):
        try:
            par = self.parentWidget()
            lay = par.layout() if par is not None else None
            new = PreviewCanvas(par)
            new.on_pick = self.on_pick
            new.empty_text = self.empty_text
            new.overlay = self.overlay
            new.piece_sizes = self.piece_sizes
            new.setToolTip(self.toolTip())
            new.setMinimumSize(self.minimumSize())
            new.az, new.el = self.az, self.el
            new.set_parts(self.parts, self.bed, self.marks)
            if lay is not None:
                lay.replaceWidget(self, new)
            if self.owner is not None and getattr(self.owner, 'canvas', None) is self:
                self.owner.canvas = new
            self.hide()
            self.deleteLater()
        except Exception:
            pass

    # ---- the mouse
    def _pos(self, ev):
        try:
            q = ev.position()
            return q.x(), q.y()
        except Exception:
            return ev.x(), ev.y()

    def wheelEvent(self, ev):
        try:
            dy = ev.angleDelta().y()
        except Exception:
            dy = 0
        if not dy:
            return
        mx, my = self._pos(ev)
        sc, ox, oy = self._map()
        wx, wy = (mx - ox) / sc, (my - oy) / sc
        self.zoom = max(0.2, min(200.0, self.zoom * 1.15 ** (dy / 120.0)))
        sc2, ox2, oy2 = self._map()
        self.pan = (self.pan[0] + mx - (ox2 + wx * sc2), self.pan[1] + my - (oy2 + wy * sc2))
        self.update()

    def mouseDoubleClickEvent(self, ev):
        self.zoom, self.pan = 1.0, (0.0, 0.0)
        self.update()

    def mousePressEvent(self, ev):
        from PySide6.QtCore import Qt
        mx, my = self._pos(ev)
        try:
            if ev.button() in (Qt.RightButton, Qt.MiddleButton):
                self._drag = (mx, my, self.pan[0], self.pan[1])
                self._rclick = (mx, my) if ev.button() == Qt.RightButton else None
                return
        except Exception:
            pass
        self._spin = (mx, my, self.az, self.el, False)

    def mouseMoveEvent(self, ev):
        mx, my = self._pos(ev)
        if self._spin is not None:
            x0, y0, az0, el0, moved = self._spin
            if not moved and abs(mx - x0) + abs(my - y0) <= 4:
                return
            self._spin = (x0, y0, az0, el0, True)
            self.az = (az0 - (mx - x0) * 0.45) % 360.0
            self.el = max(-89.0, min(89.0, el0 + (my - y0) * 0.35))
            self.view()
            self.update()
            return
        if self._drag is not None:
            self.pan = (self._drag[2] + mx - self._drag[0], self._drag[3] + my - self._drag[1])
            self.update()

    def mouseReleaseEvent(self, ev):
        sp, self._spin = self._spin, None
        self._drag = None
        if sp is None:
            right_click(self, ev)
        if sp is None or sp[4]:
            return
        i = self.part_at(sp[0], sp[1])
        self.picked = i
        self.update()
        if self.on_pick is not None:
            try:
                self.on_pick(i)
            except Exception:
                pass

    def _offscreen(self, w, h, samples=0):
        from PySide6.QtOpenGL import QOpenGLFramebufferObject, QOpenGLFramebufferObjectFormat
        ff = QOpenGLFramebufferObjectFormat()
        att = getattr(QOpenGLFramebufferObject, 'CombinedDepthStencil', None)
        if att is None:
            att = QOpenGLFramebufferObject.Attachment.CombinedDepthStencil
        ff.setAttachment(att)
        if samples:
            ff.setSamples(samples)
        return QOpenGLFramebufferObject(int(w), int(h), ff)

    def part_at(self, mx, my):
        """Which piece is under the pointer: each piece drawn in its own colour, off screen."""
        if not self._n_tri or not self._ready:
            return None
        w, h = max(1, self.width()), max(1, self.height())
        try:
            self.makeCurrent()
            fbo = self._offscreen(w, h)
            fbo.bind()
            self.f.glViewport(0, 0, w, h)
            self.f.glClearColor(0.0, 0.0, 0.0, 0.0)
            self.f.glClear(_GL['COLOR'] | _GL['DEPTH'])
            self._draw_scene(self._mvp(), pick=True)
            fbo.release()
            img = fbo.toImage()
            self.doneCurrent()
            x, y = int(mx), int(my)
            if not (0 <= x < img.width() and 0 <= y < img.height()):
                return None
            c = img.pixelColor(x, y)
            if c.blue() < 128:
                return None
            k = c.red() + 256 * c.green()
            return (k - 1) if 1 <= k <= len(self.parts) else None
        except Exception:
            try:
                self.doneCurrent()
            except Exception:
                pass
            return None

    def picture(self, size):
        """A picture of the preview as it is now, size pixels across (for PNG export)."""
        from PySide6.QtGui import QPixmap, QImage, QPainter
        w, h = max(1, self.width()), max(1, self.height())
        k = size / float(max(w, h))
        W, H = max(1, int(w * k)), max(1, int(h * k))
        try:
            self.makeCurrent()
            fbo = self._offscreen(W, H, 4)
            fbo.bind()
            self.f.glViewport(0, 0, W, H)
            self.f.glClearColor(0.0, 0.0, 0.0, 0.0)
            self.f.glClear(_GL['COLOR'] | _GL['DEPTH'])
            keep = self.picked
            self.picked = None
            try:
                self._draw_scene(self._mvp(W, H))
            finally:
                self.picked = keep
            fbo.release()
            shot = fbo.toImage()
            self.doneCurrent()
            out = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
            p = QPainter(out)
            self._background(p, W, H)
            p.drawImage(0, 0, shot)
            p.end()
            return QPixmap.fromImage(out)
        except Exception:
            try:
                self.doneCurrent()
            except Exception:
                pass
            return QPixmap.fromImage(self.grabFramebuffer())


# ---------------------------------------------------------------------------
# The window: pages (tabs) on the left, the preview on the right
# ---------------------------------------------------------------------------
INFO_TEXT = (
    "<b>%s</b> - scale, repair and export<br><br>"
    "<b>Easy print</b>: the quick way. Click your building, press Send (or Enter) and every piece goes to your printer. "
    "Want just some of it? Click a piece in the picture first, and Ctrl+click to add more.<br>"
    "<b>Converter</b>: real sizes to model sizes at any scale. The same as the bar along the top "
    "of the window (turn that on or off here).<br>"
    "<b>Scale</b>: changes the selected object in the work area - to a model scale, by a "
    "percentage, to a size you type (width, depth and height, in proportion or each its own), "
    "or from one model scale to another (an OO model to N). <i>Scale in place</i> changes the object "
    "itself (Undo puts it back); <i>Scale a copy</i> leaves it and puts a scaled copy beside it. "
    "<i>Scale + next</i> does the same to one object after another; set to <i>Adds it to one bed</i>, "
    "it gathers them and <i>Send the bed to slicer</i> opens them all in one slicer window, on one bed. "
    "IngeTrazo treats points closer than 0.1 mm as one, so details that small are lost when a "
    "model is made very small in the work area - the Export page keeps every detail.<br>"
    "<b>Scale &amp; Print</b>: the quick way to fill a print bed. Click an object in the work area and it shows "
    "on the bed in yellow, where it will go; <i>Add to bed</i> puts it there at the scale picked; click the "
    "next one and add it too. The coloured printer buttons pick whose bed it goes on; <i>Send</i> opens "
    "that bed in its slicer. It's the same bed as Scale + next. Your model isn't changed.<br>"
    "<b>Pieces</b>: splits what's selected into pieces - one per group, or your own plan - each "
    "in its own colour in the preview. Laid flat and side by side on the bed for printing. In "
    "<i>Plan the pieces</i>, <i>Everything left: new piece and hide</i> puts every grey part still "
    "showing into one piece; a piece marked <i>open</i> won't print as a solid - right-click it to close "
    "its holes when printing; right-click <i>Send to slicer</i> sends a piece to any of your slicers "
    "(each slicer opens once, with its own pieces on its own printer's bed).<br>"
    "<b>3D print</b>: your print bed (it says if it fits, and the biggest scale that does), "
    "nozzle, thin walls, and your slicer.<br>"
    "<b>Repair</b>: <i>Check</i> looks for faces with no area, doubled faces, hairline cracks, "
    "holes, faces pointing the wrong way and walls thinner than the nozzle, and shows any gaps "
    "left in red. The ticked repairs are made in every exported file - your model isn't changed. "
    "<i>Put a repaired copy in the model</i> makes a mended copy (as triangles) beside it.<br>"
    "<b>Export</b>: pick what it's for and the right file type and settings are picked for you. "
    "<i>Save pieces by slicer</i> saves your planned pieces in that file type, one file for each slicer, "
    "and can send each to its slicer. In <i>Plan the pieces</i>, Ctrl+Z undoes a change (Ctrl+Y redoes) "
    "and the bars between the boxes drag to make them bigger. "
    "3MF and STL for printing; OBJ (with colours) and PLY for other 3D programs; GLB / glTF for web "
    "pages, games, AR and VR; DXF 3D faces for CAD; VRML for electronics 3D models; flat DXF and "
    "SVG drawings for laser cutting and plans; a PNG picture of the preview.<br><br>"
    "<b>Preview</b>: left-drag turns it, the wheel zooms, right-drag moves it, double-click fits it. "
    "Click a piece to see its name and size. <i>Laid out on the print bed</i> shows the pieces as "
    "they'll be printed.<br><br>"
    "<b>Model's units</b>: IngeTrazo keeps every model in metres, so this is nearly always Metres. "
    "Only change it for a model that came in 1000 times too big." % PLUGIN_NAME)


def _fmt_mm(x):
    a = abs(x)
    if a >= 100:
        return "%.0f" % x
    if a >= 1:
        return "%.1f" % x
    if a >= 0.01:
        return "%.2f" % x
    return "%.2g" % x


def fmt_len(mm, unit):
    """A length for showing, in the unit picked (ft shows feet and inches)."""
    if unit == 'ft':
        ft, inch = mm_to_ft_in(mm)
        return "%d' %.1f\"" % (ft, inch) if ft else "%.2f\"" % inch
    k = dict(SHOW_UNITS).get(unit, 1.0)
    v = mm / k
    if unit == 'mm':
        return _fmt_mm(v) + " mm"
    return ("%.4g" % v) + " " + unit


def fmt_size(mm3, unit):
    return " x ".join(fmt_len(v, unit) for v in mm3)


class _ModePages(QWidget):
    """Like a stack of pages, but only the page shown takes up room (so a short one leaves no gap)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._lay = QVBoxLayout(self)
        self._lay.setContentsMargins(0, 0, 0, 0)
        self._pages = []

    def addWidget(self, w):
        self._lay.addWidget(w)
        self._pages.append(w)
        w.setVisible(len(self._pages) == 1)

    def setCurrentIndex(self, i):
        for j, w in enumerate(self._pages):
            w.setVisible(j == i)


def colour_button_style(col):
    """The big coloured buttons: white bold words on a colour, darker when pressed."""
    col = tuple(col)
    return ("QPushButton{background:rgb(%d,%d,%d);color:white;font-weight:bold;"
            "padding:8px 14px;border-radius:4px}"
            "QPushButton:pressed{background:rgb(%d,%d,%d)}"
            "QPushButton:disabled{background:rgb(200,200,200);color:rgb(245,245,245)}"
            % (col + tuple(int(c * 0.75) for c in col)))


class StudioDialog(QDialog):
    _plan = None
    _gathered = []          # the gathered bed, kept while IngeTrazo is open (closing the window keeps it)
    _flat_raw = {}          # 1.13: id(parts on the bed) -> (those parts, the same parts before each was laid flat)
    _easy_joined = {}       # Easy print: which parts you've made one piece, for each building
    _taken = []             # what was taken off it, newest last, so 'Put back' can undo: [(place, item)]

    def __init__(self, viewport, tool, parent=None):
        super().__init__(parent or viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport, self.tool = viewport, tool
        self.settings = load_settings()
        st = self.st = dict(self.settings['studio'])
        self.plan = StudioDialog._plan
        self._sel_key = None
        self.ents = []
        self.size = (0.0, 0.0, 0.0)
        self._raw = None
        self._marks = []
        self._busy = False
        self._last = ""
        self._done = 0
        self._waiting = False
        self._done_key = None
        self._bed = StudioDialog._gathered   # objects gathered by Scale + next: [(name, scale, parts, printers)]
        self._bed_view = 0      # which slicer's bed the preview shows
        self._plan_view = 0     # the same for your planned pieces ('On the print bed')
        self._bed_note = []     # lines over the preview: which bed, does it fit
        self._last_files = []
        self._raw_pieces = []
        self._typed = False
        self._drive_ax = 0
        self._shown = None
        self._shown_unit = 'mm'
        self._quiet = False
        from PySide6.QtCore import Qt, QTimer

        lay = QVBoxLayout(self)
        # ---- along the top: what's selected, the units
        self.lbl_sel = QLabel("Nothing selected")
        self.lbl_sel.setWordWrap(True)
        self.lbl_sel.setToolTip("What's selected in the work area now, and its size.")
        lay.addWidget(self.lbl_sel)
        top = QHBoxLayout()
        top.addWidget(QLabel("Sizes in:"))
        self.cb_show = QComboBox()
        for lab, _k in SHOW_UNITS:
            self.cb_show.addItem(lab, lab)
        self.cb_show.setCurrentIndex(max(0, self.cb_show.findData(st['show_unit'])))
        self.cb_show.setToolTip("The units sizes are shown and typed in, all through this window.")
        top.addWidget(self.cb_show)
        top.addWidget(QLabel("Model:"))
        self.cb_unit = QComboBox()
        for lab, mm, key in UNITS:
            self.cb_unit.addItem(lab, key)
        self.cb_unit.setCurrentIndex(max(0, self.cb_unit.findData(st['unit'])))
        self.cb_unit.setToolTip("IngeTrazo keeps every model in metres, whatever units it shows you, so this "
                                "is nearly always Metres. Only change it for a model that came in 1000 times "
                                "too big (a file in millimetres brought in as metres).")
        top.addWidget(self.cb_unit)
        self.cb_follow = QCheckBox("Follow selection")
        self.cb_follow.setChecked(bool(st['follow']))
        self.cb_follow.setToolTip("Sizes and the preview change as you select other things in the work area. "
                                  "Untick to keep working on what was selected (big models: quicker).")
        top.addWidget(self.cb_follow)
        b_ref = QPushButton("Refresh")
        b_ref.setToolTip("Reads the selection again and redraws the preview.")
        b_ref.clicked.connect(lambda *_: self.watch_selection(force=True))
        top.addWidget(b_ref)
        b_sv = QPushButton("Save project...")
        b_sv.setToolTip("Saves this job to a file - the piece plan, the gathered bed (every printer's) and the "
                        "scale - so you can work on something else and come back to it, even after closing "
                        "IngeTrazo.")
        b_sv.clicked.connect(lambda *_: self.save_project())
        top.addWidget(b_sv)
        b_op = QPushButton("Open project...")
        b_op.setToolTip("Opens a job saved with 'Save project...': its piece plan, gathered bed and scale come back. "
                        "(The plan fits when the same model is selected.)")
        b_op.clicked.connect(lambda *_: self.open_project())
        top.addWidget(b_op)
        top.addStretch(1)
        self.cb_pv = QCheckBox("Preview")
        self.cb_pv.setChecked(bool(st.get('show_preview', True)))
        self.cb_pv.setToolTip("Shows or hides the 3D preview, to make the window smaller.")
        top.addWidget(self.cb_pv)
        self.b_big = QPushButton("Bigger")
        self.b_big.setToolTip("Fills the screen with the window (press again for its usual size). You can also "
                              "drag its edges to any size - it opens at that size next time.")
        self.b_big.clicked.connect(self.toggle_big)
        top.addWidget(self.b_big)
        lay.addLayout(top)

        split = QSplitter(Qt.Horizontal)
        lay.addWidget(split, 1)
        self.tabs = QTabWidget()
        # the page names go in two rows of buttons above the pages, so none hide behind arrows
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        ll.setSpacing(3)
        self.tab_rows = QGridLayout()
        self.tab_rows.setContentsMargins(0, 0, 0, 0)
        self.tab_rows.setSpacing(2)
        ll.addLayout(self.tab_rows)
        ll.addWidget(self.tabs, 1)
        split.addWidget(left)
        right = self.right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        self.canvas = make_preview_canvas(right, self)
        self.canvas.on_pick = self.piece_picked
        self.canvas.on_menu = self.canvas_menu
        self.canvas.setToolTip("A preview of what's selected. Left-drag to turn it, wheel to zoom, right-drag to "
                               "move, double-click to fit. Click a piece to see its name and size.")
        rl.addWidget(self.canvas, 1)
        vrow = QHBoxLayout()
        self.cb_preview = QComboBox()
        self.cb_preview.addItem("As in the model", 'model')
        self.cb_preview.addItem("On the print bed", 'bed')
        self.cb_preview.setCurrentIndex(max(0, self.cb_preview.findData(st['preview'])))
        self._gathered_on = False       # 'Preview the bed' (Scale page) shows the gathered bed until you pick here
        self.cb_preview.activated.connect(self.preview_picked)
        self.cb_preview.setToolTip("As in the model: the object (or its pieces in colour) where they are. "
                                   "Laid out on the print bed: the pieces scaled, laid flat and side by side, the "
                                   "way they'll print, on your bed.")
        self.vrow_w = self.cb_preview
        vrow.addWidget(self.cb_preview, 1)
        # the beds have a row of their own, over the views: Back, which one of how many, Next, and sending
        self.bed_row = QWidget()
        nrow = QHBoxLayout(self.bed_row)
        nrow.setContentsMargins(0, 0, 0, 0)
        self.b_prevbed = QPushButton("\u25c2 Back")
        self.b_prevbed.setToolTip("Shows the bed before this one.")
        self.b_prevbed.clicked.connect(lambda *_a: self.step_bed(-1))
        self.b_prevbed.setMaximumWidth(90)
        nrow.addWidget(self.b_prevbed)
        self.cb_bednav = QComboBox()
        self.cb_bednav.setToolTip("Which bed is showing, and how many there are for all your printers. Pick one to go "
                                  "straight to it.")
        self.cb_bednav.setMinimumWidth(130)
        self.cb_bednav.activated.connect(self.go_bed)
        nrow.addWidget(self.cb_bednav, 1)
        self.b_nextbed = QPushButton("Next \u25b8")
        self.b_nextbed.setToolTip("Shows the bed after this one.")
        self.b_nextbed.clicked.connect(self.next_bed)
        self.b_nextbed.setMaximumWidth(90)
        nrow.addWidget(self.b_nextbed)
        self.b_movebed = QPushButton("Move \u25be")         # 1.54
        self.b_movebed.setToolTip("Puts a piece on another bed, or on a new one. Click the piece on the bed first, then press this. "
                                  "Or right-click the piece.")
        self.b_movebed.clicked.connect(self.move_pressed)
        self.b_movebed.setMaximumWidth(90)
        nrow.addWidget(self.b_movebed)
        self.b_sendone = QPushButton("Send this bed")
        self.b_sendone.setToolTip("Sends just the bed showing to its slicer, so you can print one bed at a time.")
        self.b_sendone.clicked.connect(self.send_this_bed)
        nrow.addWidget(self.b_sendone)
        self.b_sendall = QPushButton("Send all beds")
        self.b_sendall.setToolTip("Sends every bed at once. PrusaSlicer 2.9 or later opens them all in one window, each on "
                                  "its own bed, so you can pick and choose there. Bambu Studio and OrcaSlicer get "
                                  "every piece at once: press A there to put them on plates (experimental). Other slicers open the first bed, and "
                                  "the folder with a file for each of the rest.")
        self.b_sendall.clicked.connect(lambda *_a: self.send_to_slicer())
        nrow.addWidget(self.b_sendall)
        self.bed_row.setVisible(False)
        for lab, az, el, tip in (("3D", 52.0, 30.0, "A view from above and to one side."),
                                 ("Top", 270.0, 89.0, "Looking straight down."),
                                 ("Front", 90.0, 0.0, "Looking at the front."),
                                 ("Side", 180.0, 0.0, "Looking at the side."),
                                 ("Below", 52.0, -45.0, "Looking up from underneath.")):
            b = QPushButton(lab)
            b.setMaximumWidth(46)
            b.setToolTip(tip)
            b.clicked.connect(lambda *_a, a=az, e=el: self.canvas.set_view(a, e))
            vrow.addWidget(b)
        rl.addWidget(self.bed_row)
        self.lbl_beds = QLabel("")
        self.lbl_beds.setStyleSheet("color: gray;")
        self.lbl_beds.setWordWrap(True)
        self.lbl_beds.setVisible(False)
        rl.addWidget(self.lbl_beds)
        rl.addLayout(vrow)
        split.addWidget(right)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 1)
        split.setChildrenCollapsible(False)
        split.setHandleWidth(7)
        split.setToolTip("Drag the bar between the pages and the preview to make the preview wider. Pull the "
                         "window's right edge and the preview grows.")
        self.split = split

        self.build_converter_page()
        self.build_scale_page()
        self.build_print_next_page()
        self.build_pieces_page()
        self.build_print_page()
        self.build_repair_page()
        self.build_export_page()
        self.build_easy_page()
        self.build_tab_rows()
        self.pn_ready()
        # the page you were on last time - by its name, so a new page doesn't change which one opens
        names = [self.tabs.tabText(i) for i in range(self.tabs.count())]
        want = st.get('tab_name')
        if want in names:
            self.tabs.setCurrentIndex(names.index(want))
        elif not want:
            self.tabs.setCurrentIndex(self._easy_index)         # never used before: the simple page
        else:
            self.tabs.setCurrentIndex(int(st.get('tab', 1)) if 0 <= int(st.get('tab', 1)) < self.tabs.count() else 1)

        self.lbl_report = QLabel()
        self.lbl_report.setWordWrap(True)
        self.lbl_report.setVisible(False)
        try:
            self.lbl_report.setTextInteractionFlags(Qt.TextSelectableByMouse)
        except Exception:
            pass
        lay.addWidget(self.lbl_report)
        brow = QHBoxLayout()
        b_info = QPushButton("Info")
        b_info.setToolTip("What each page does, and what happened last time.")
        b_info.clicked.connect(self.show_info)
        b_close = QPushButton("Close")
        b_close.clicked.connect(self.close)
        brow.addWidget(b_info)
        brow.addStretch(1)
        # the buttons that do the work: they change with the page you're on, always in view
        self.page_buttons = {}

        def btn(page, text, tip, fn, default=False, colour=None):
            b = QPushButton(text)
            b.setToolTip(tip)
            if colour:
                b.setStyleSheet(colour_button_style(colour))
            b.clicked.connect(lambda *_: fn())
            brow.addWidget(b)
            self.page_buttons.setdefault(page, []).append(b)
            return b
        btn(3, "Plan the pieces...", "Pick parts and put them into pieces of your own.", self.plan_pieces)
        self.b_send2 = btn(3, "Send to printer", "Saves the pieces at the new size (no save box - into the folder "
                           "on the 3D print page) and opens them: each piece in the slicer your plan gives it (see "
                           "the Printing column) - each slicer opens once, with its own pieces on one bed. Your "
                           "model isn't changed.", lambda: self.send_to_slicer_pick(self.b_send2),
                           colour=(41, 128, 185))
        self.b_save2 = btn(3, "Save and send to printer...", "The same as 'Send to printer', but you pick where "
                           "the print files are saved first (a save box), then they open in the slicer.",
                           lambda: self.send_to_slicer_pick(self.b_save2, save_as=True), colour=(142, 68, 173))
        self.b_send3 = btn(4, "Send to slicer", "Saves it at the new size (no save box) and opens it in this "
                           "printer's slicer - with more than one, you pick which suits this model. Your model "
                           "isn't changed.", lambda: self.send_to_slicer_pick(self.b_send3))
        btn(4, "Export for printing...", "Saves it for printing: at the new size, in mm, repaired, the pieces laid "
            "out on the bed - you pick where. Your model isn't changed.", self.export_print, True)
        btn(5, "Check", "Checks what's selected at the new size, without saving anything. Gaps left after the "
            "repairs show red in the preview.", self.check_now, True)
        btn(5, "Repaired copy", "Puts a mended copy (as triangles, full size) beside the original in the work "
            "area.", self.repaired_copy)
        btn(6, "Export...", "Saves what's selected with these settings. Your model isn't changed.",
            self.export, True)
        btn(6, "Save pieces by slicer...", "Saves your planned pieces with these settings, one file for each "
            "slicer, and sends each to its slicer if ticked.", self.export_by_slicer)
        brow.addWidget(b_close)
        lay.addLayout(brow)
        self.tabs.currentChanged.connect(self.page_shown)

        # anything changed: sizes again, preview (a moment later), remember it
        self._pv_timer = QTimer(self)
        self._pv_timer.setSingleShot(True)
        self._pv_timer.timeout.connect(lambda: self._pv_timer.start(400) if SendClock.live is not None else self.refresh_preview())
        self._save_timer = QTimer(self)
        self._save_timer.setSingleShot(True)
        self._save_timer.timeout.connect(lambda: self._save_timer.start(1200) if SendClock.live is not None else self.save_now())
        self.connect_changes()
        try:
            from PySide6.QtWidgets import QComboBox as _QC
            from PySide6.QtWidgets import QSizePolicy as _SP
            pol = getattr(_QC, 'AdjustToContents', None) or _QC.SizeAdjustPolicy.AdjustToContents
            fixed = getattr(_SP, 'Fixed', None) or _SP.Policy.Fixed
            for cb in self.findChildren(_QC):
                cb.setSizeAdjustPolicy(pol)
                cb.setSizePolicy(fixed, fixed)
        except Exception:
            pass
        try:
            self.setWindowFlags(self.windowFlags() | Qt.WindowMaximizeButtonHint | Qt.WindowMinimizeButtonHint)
        except Exception:
            pass
        # Enter in a box must never scale or save anything by itself
        for b in self.findChildren(QPushButton):
            try:
                b.setAutoDefault(False)
                b.setDefault(False)
            except Exception:
                pass
        self.canvas.setMinimumSize(280, 260)
        self.right.setVisible(self.cb_pv.isChecked())
        self.cb_pv.toggled.connect(self.toggle_preview)
        self.page_shown(self.tabs.currentIndex())
        self.resize(760 if self.cb_pv.isChecked() else 440, 560)
        # the bar between the pages and the preview: back where you left it, and remembered when moved
        self.split.splitterMoved.connect(lambda *_: self._save_timer.start(1200))
        try:
            QTimer.singleShot(0, self.restore_split)
        except Exception:
            pass
        self.watch_selection(force=True)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.watch_selection)
        self._timer.timeout.connect(self._pn_tick)
        self._timer.start(800)

    # ------------------------------------------------------------------ pages
    def build_tab_rows(self):
        """Every page's name as a button, in two rows over the pages (in place of the tabs, which
        hid some behind little arrows when the window's narrow). The window needn't be any wider."""
        n = self.tabs.count()
        per = (n + 1) // 2                      # 7 pages: 4 on the top row, 3 below
        self.tab_group = QButtonGroup(self)
        self.tab_group.setExclusive(True)
        style = ("QPushButton { padding: 3px 6px; border: 1px solid palette(mid); border-radius: 3px; "
                 "background: palette(button); }"
                 "QPushButton:checked { background: palette(highlight); color: palette(highlighted-text); "
                 "font-weight: bold; }")
        front = [self._easy_index, next((i for i in range(n) if self.tabs.tabText(i) == "Pieces"), 3)]
        rest = [i for i in range(n) if i not in front]
        self._front, self._rest = front, rest
        self.b_more = QPushButton("More \u25be")
        self.b_more.setCheckable(True)
        self.b_more.setToolTip("Everything else: the converter, scales, printers, repairs and exporting. They're filled in already, so "
                               "you only need them to change something.")
        self.b_more.setStyleSheet("QPushButton{padding:8px 6px;border:1px solid palette(mid);border-radius:4px;background:palette(button)}")
        self.b_more.toggled.connect(self.show_more)
        front_row = QHBoxLayout()
        front_row.setSpacing(3)
        self.more_w = QWidget()
        more_g = QGridLayout(self.more_w)
        more_g.setContentsMargins(0, 0, 0, 0)
        more_g.setSpacing(2)
        for i in range(n):
            b = QPushButton(self.tabs.tabText(i))
            b.setCheckable(True)
            b.setToolTip(self.tabs.tabToolTip(i) or self.tabs.tabText(i).replace("&&", "&"))
            b.setStyleSheet(style)
            b.setMinimumWidth(10)
            self.tab_group.addButton(b, i)
            if i in rest:
                more_g.addWidget(b, rest.index(i) // 3, rest.index(i) % 3)
            else:
                b.setStyleSheet(style.replace("padding: 3px 6px", "padding: 8px 6px; font-size: 11pt; font-weight: bold"))
        for i in front:
            front_row.addWidget(self.tab_group.button(i), 3)
        front_row.addWidget(self.b_more, 1)
        self.tab_rows.addLayout(front_row, 0, 0)
        self.tab_rows.addWidget(self.more_w, 1, 0)
        self.more_w.setVisible(False)
        try:
            self.tab_group.idClicked.connect(self.tabs.setCurrentIndex)
        except Exception:
            self.tab_group.buttonClicked.connect(lambda b: self.tabs.setCurrentIndex(self.tab_group.id(b)))

        def follow(i):
            b = self.tab_group.button(i)
            if b is not None:
                b.setChecked(True)
            if i in rest:
                self.b_more.setChecked(True)
        self.tabs.currentChanged.connect(follow)
        follow(self.tabs.currentIndex())
        self.tabs.tabBar().hide()

    def show_more(self, on):
        self.more_w.setVisible(bool(on))
        self.b_more.setText("Less \u25b4" if on else "More \u25be")
        if not on and self.tabs.currentIndex() in self._rest:
            self.tabs.setCurrentIndex(self._easy_index)

    def _page(self, title, tip=None):
        w = QWidget()
        v = QVBoxLayout(w)
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setWidget(w)
        try:
            from PySide6.QtCore import Qt
            sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        except Exception:
            pass
        try:
            sa.setFrameShape(QFrame.NoFrame)
        except Exception:
            pass
        i = self.tabs.addTab(sa, title)
        if tip:
            self.tabs.setTabToolTip(i, tip)
        return v

    def _form(self, parent=None):
        f = QFormLayout(parent) if parent is not None else QFormLayout()
        try:
            f.setRowWrapPolicy(getattr(QFormLayout, 'WrapLongRows', None) or QFormLayout.RowWrapPolicy.WrapLongRows)
        except Exception:
            pass
        try:
            f.setFieldGrowthPolicy(getattr(QFormLayout, 'FieldsStayAtSizeHint', None) or
                                   QFormLayout.FieldGrowthPolicy.FieldsStayAtSizeHint)
        except Exception:
            pass
        return f

    def _dspin(self, val, lo, hi, dec=2, suffix="", prefix="", tip=""):
        s = QDoubleSpinBox()
        s.setRange(lo, hi)
        s.setDecimals(dec)
        s.setSuffix(suffix)
        s.setPrefix(prefix)
        s.setValue(val)
        s.setKeyboardTracking(False)
        if tip:
            s.setToolTip(tip)
        return s

    def _scale_list(self, value, tip=""):
        cb = QComboBox()
        for text, n in SCALES:
            cb.addItem(text, n)
        idx = len(SCALES) - 1
        for i, (_t, n) in enumerate(SCALES):
            if n is not None and abs(n - value) < 1e-9:
                idx = i
        cb.setCurrentIndex(idx)
        sp = self._dspin(value, 0.001, 1000000.0, 3, prefix="1 : ",
                         tip="The scale as a number. Picking a scale in the list fills it in; type your own "
                             "here (1 : 50, 1 : 33.3 ...) and the list changes to Custom.")

        def picked(*_):
            n = cb.currentData()
            if n:
                sp.blockSignals(True)
                sp.setValue(n)
                sp.blockSignals(False)

        def typed(v):
            n = cb.currentData()
            if n is not None and abs(n - v) < 1e-9:
                return
            j = next((i for i, (_t, x) in enumerate(SCALES) if x is not None and abs(x - v) < 1e-9),
                     len(SCALES) - 1)
            cb.blockSignals(True)
            cb.setCurrentIndex(j)
            cb.blockSignals(False)
        cb.currentIndexChanged.connect(picked)
        sp.valueChanged.connect(typed)
        if tip:
            cb.setToolTip(tip)
        row = QHBoxLayout()
        row.addWidget(cb)
        row.addWidget(sp)
        row.addStretch(1)
        return cb, sp, row

    def build_converter_page(self):
        v = self._page("Converter", "Real sizes (ft / in / mm) to model sizes at any scale.")
        self.conv = ConverterStrip(self.settings, page=True)
        try:
            eddy_tips(self.conv, EDDY_TIPS)
        except Exception:
            pass
        v.addWidget(self.conv)
        self.cb_bar = QCheckBox("Converter bar along the top")
        tb = find_toolbar()
        self.cb_bar.setChecked(bool(tb is not None and tb.isVisible()))
        self.cb_bar.setToolTip("The same converter as a bar along the top of IngeTrazo's window, always to hand.")
        self.cb_bar.toggled.connect(show_toolbar)
        v.addWidget(self.cb_bar)
        b = QPushButton("Use this scale on the Scale page")
        b.setToolTip("Sets the Scale page to 'To a model scale' at the scale picked here.")
        b.clicked.connect(self.use_converter_scale)
        row = QHBoxLayout()
        row.addWidget(b)
        row.addStretch(1)
        v.addLayout(row)
        v.addStretch(1)

    def build_scale_page(self):
        st = self.st
        v = self._page("Scale", "Scale the selected object in the work area: to a scale, a percentage or a size.")
        form = self._form()
        self.cb_mode = QComboBox()
        for lab, key in SCALE_MODES:
            self.cb_mode.addItem(lab, key)
        self.cb_mode.setCurrentIndex(max(0, self.cb_mode.findData(st['mode'])))
        self.cb_mode.setToolTip("How the new size is worked out.")
        form.addRow("Scale it:", self.cb_mode)
        self.stack = _ModePages()
        # a model scale
        w = QWidget()
        f = self._form(w)
        f.setContentsMargins(0, 0, 0, 0)
        self.cb_scale, self.sp_scale, r = self._scale_list(st['scale'], "The scale to make it: 1:76.2 makes it "
                                                           "76.2 times smaller than it is in the model.")
        f.addRow("Model scale:", r)
        self.stack.addWidget(w)
        # a percentage
        w = QWidget()
        f = self._form(w)
        f.setContentsMargins(0, 0, 0, 0)
        self.sp_pct = self._dspin(st['percent'], 0.001, 100000.0, 3, " %",
                                  tip="100 % keeps the size; 50 % is half the size; 200 % twice the size.")
        prow = QHBoxLayout()
        prow.addWidget(self.sp_pct)
        for p in (10, 25, 50, 75, 150, 200):
            b = QPushButton("%d%%" % p)
            b.setMaximumWidth(52)
            b.setToolTip("%d %%" % p)
            b.clicked.connect(lambda *_a, p=p: self.sp_pct.setValue(p))
            prow.addWidget(b)
        prow.addStretch(1)
        f.addRow("Percentage:", prow)
        self.stack.addWidget(w)
        # a size
        w = QWidget()
        g = QGridLayout(w)
        g.setContentsMargins(0, 0, 0, 0)
        self.sp_w = self._dspin(0, 0, 1e9, 3, tip="The new width (along X).")
        self.sp_d = self._dspin(0, 0, 1e9, 3, tip="The new depth (along Y).")
        self.sp_h = self._dspin(0, 0, 1e9, 3, tip="The new height (along Z).")
        self.lbl_now = [QLabel(), QLabel(), QLabel()]
        for i, (lab, sp) in enumerate((("Width (X):", self.sp_w), ("Depth (Y):", self.sp_d),
                                       ("Height (Z):", self.sp_h))):
            g.addWidget(QLabel(lab), i, 0)
            g.addWidget(sp, i, 1)
            g.addWidget(self.lbl_now[i], i, 2)
        self.cb_lock = QCheckBox("Keep in proportion")
        self.cb_lock.setChecked(bool(st['lock']))
        self.cb_lock.setToolTip("Ticked: the shape stays the same - type any one size and the others follow. Unticked: each size is "
                                "its own, so you can stretch or squash it (taller, narrower ...).")
        g.addWidget(self.cb_lock, 3, 0, 1, 3)
        b = QPushButton("Back to its size now")
        b.setToolTip("Puts the boxes back to the object's size as it is.")
        b.clicked.connect(self.reset_size_boxes)
        g.addWidget(b, 4, 0, 1, 2)
        self.stack.addWidget(w)
        # one scale to another
        w = QWidget()
        f = self._form(w)
        f.setContentsMargins(0, 0, 0, 0)
        self.cb_from, self.sp_from, r1 = self._scale_list(st['from_scale'], "The scale the model is made at now.")
        self.cb_to, self.sp_to, r2 = self._scale_list(st['to_scale'], "The scale you want it at.")
        f.addRow("It's made at:", r1)
        f.addRow("Make it:", r2)
        self.stack.addWidget(w)
        form.addRow(self.stack)
        self.cb_pivot = QComboBox()
        for lab, key in PIVOTS:
            self.cb_pivot.addItem(lab, key)
        self.cb_pivot.setCurrentIndex(max(0, self.cb_pivot.findData(st['pivot'])))
        self.cb_pivot.setToolTip("The point that stays put while it changes size.")
        form.addRow("Scale about:", self.cb_pivot)
        v.addLayout(form)
        self.lbl_scale_info = QLabel()
        self.lbl_scale_info.setWordWrap(True)
        try:
            from PySide6.QtCore import Qt
            self.lbl_scale_info.setTextFormat(Qt.RichText)
        except Exception:
            pass
        v.addWidget(self.lbl_scale_info)
        f2 = self._form()
        self.cb_beside = QCheckBox("Scale in place: move it beside where it was")
        self.cb_beside.setChecked(bool(st.get('beside', True)))
        self.cb_beside.setToolTip("Scale in place: the scaled object is moved to one side of where it stood, so "
                                  "it isn't left inside (or under) the space it took up. Untick to leave it where "
                                  "it is.")
        f2.addRow(self.cb_beside)
        self.cb_next = QComboBox()
        self.cb_next.addItem("Sends it to the slicer (model kept)", 'slicer')
        self.cb_next.addItem("Adds it to one bed - send them all together (model kept)", 'bed')
        self.cb_next.addItem("Makes a scaled copy (original kept)", 'copy')
        self.cb_next.addItem("Scales it in place", 'inplace')
        self.cb_next.setCurrentIndex(max(0, self.cb_next.findData(st.get('next_how', 'slicer'))))
        self.cb_next.setToolTip("What 'Scale + next' does to each object before getting ready for the next one. "
                                "'Adds it to one bed': each object is scaled and kept here; when they're all "
                                "done, 'Send the bed to slicer' lays them out side by side and opens them in "
                                "one slicer window, on one bed.")
        f2.addRow("Scale + next:", self.cb_next)
        v.addLayout(f2)
        srow = flow_layout()                  # wraps in a narrow window, nothing cut off
        for text, tip, fn in (
                ("Send to slicer", "Leaves your model as it is: saves it at the new size as a print file (no "
                 "save box - into the folder set on the 3D print page) and opens it in your printer's slicer. "
                 "The preview shows it as it goes on the bed. With more than one slicer for this printer, "
                 "you pick which suits this model.", 'send'),
                ("Scale a copy", "Leaves the object as it is and puts a scaled copy beside it.",
                 lambda: self.scale_model('copy')),
                ("Scale in place", "Changes the selected object itself (moved beside where it was, if that's "
                 "ticked). Edit > Undo puts it back.", lambda: self.scale_model('inplace')),
                ("Scale + next", "Does what 'Scale + next' is set to above (send to the slicer, a copy, or in "
                 "place), then gets ready for the next object: select the next one and press this again.",
                 self.scale_and_next)):
            b = QPushButton(text)
            b.setToolTip(tip)
            if fn == 'send':
                b.clicked.connect(lambda *_a, b=b: self.send_to_slicer_pick(b))
            else:
                b.clicked.connect(lambda *_a, fn=fn: fn())
            srow.addWidget(b)

        v.addLayout(srow)
        brow_ = flow_layout()
        self.b_sendbed = QPushButton("Send the bed to slicer")
        self.b_sendbed.setToolTip("Lays every object gathered by 'Scale + next' (set to 'Adds it to one bed') side "
                                  "by side on your print bed and opens them all in this printer's slicer - one "
                                  "window, one bed. Then the bed is emptied, ready for the next lot.")
        self.b_sendbed.clicked.connect(lambda *_: self.send_bed(self.b_sendbed))
        self.b_takeoff = QPushButton("Take one off \u25be")
        self.b_takeoff.setToolTip("Takes one object off the bed (the last one added, or any one you pick) - for "
                                  "one added by mistake. Nothing else on the bed changes.")
        self.b_takeoff.clicked.connect(lambda *_: self.take_off_menu(self.b_takeoff))
        self.b_putback = QPushButton("Put back \u21b6")
        self.b_putback.setToolTip("Puts back the last object taken off the bed (or everything, after 'Empty the "
                                  "bed') - in case you took off the wrong one. Press again for the one before.")
        self.b_putback.clicked.connect(self.put_back)
        self.b_emptybed = QPushButton("Empty the bed")
        self.b_emptybed.setToolTip("Forgets the objects gathered so far (nothing is saved or sent).")
        self.b_emptybed.clicked.connect(self.empty_bed)
        self.b_seebed = QPushButton("Preview the bed")
        self.b_seebed.setToolTip("Shows the objects gathered so far laid out on your bed in the preview, as "
                                 "they'll go to the slicer (each object its own colour). Pick 'As in the model' "
                                 "under the preview to go back.")
        self.b_seebed.clicked.connect(self.show_gathered)
        brow_.addWidget(self.b_seebed)
        brow_.addWidget(self.b_sendbed)
        brow_.addWidget(self.b_takeoff)
        brow_.addWidget(self.b_putback)
        brow_.addWidget(self.b_emptybed)
        b_again = QPushButton("Start again")
        b_again.setToolTip("Empties the gathered bed (every printer's) and forgets your piece plan - a clean start. "
                           "Your model isn't changed.")
        b_again.clicked.connect(self.start_again)
        brow_.addWidget(b_again)

        v.addLayout(brow_)
        self.bed_buttons()
        self.lbl_count = QLabel()
        self.lbl_count.setWordWrap(True)
        v.addWidget(self.lbl_count)
        note = QLabel("The Export page uses this size too, without changing your model.")
        note.setWordWrap(True)
        v.addWidget(note)
        v.addStretch(1)
        self.stack.setCurrentIndex(self.cb_mode.currentIndex())

    def build_pieces_page(self):
        st = self.st
        v = self._page("Pieces", "Split it into pieces, shown in colour in the preview.")
        form = self._form()
        self.cb_split = QComboBox()
        for lab, key in SPLITS:
            self.cb_split.addItem(lab, key)
        self.cb_split.setCurrentIndex(max(0, self.cb_split.findData(st['split'])))
        self.cb_split.setToolTip(
            "Which groups become the pieces. One piece: everything together. Every group: each group with "
            "faces of its own is a piece (a canopy: every column, bracket and board). 'n levels in': each group "
            "that many levels inside what you selected is one piece with everything in it - so group together "
            "the bits you'll print as one and they come out as one.")
        form.addRow("Pieces:", self.cb_split)
        prow = QHBoxLayout()        # 1.32: a plain row of its own (wrapping, it ended up under the rows below)
        self.b_plan = QPushButton("Plan the pieces...")
        self.b_plan.setToolTip("Shows every part in a list and a picture: pick parts and put them into pieces of "
                               "your own, each its own colour. A plan decides the pieces (instead of the list "
                               "above).")
        self.b_plan.clicked.connect(self.plan_pieces)
        self.b_unplan = QPushButton("Forget plan")
        self.b_unplan.setToolTip("Goes back to the list above to decide the pieces.")
        self.b_unplan.clicked.connect(self.forget_plan)
        prow.addWidget(self.b_plan)
        b_again2 = QPushButton("Start again")
        b_again2.setToolTip("Empties the gathered bed (every printer's) and forgets your piece plan - a clean start. "
                            "Your model isn't changed.")
        b_again2.clicked.connect(self.start_again)
        prow.addWidget(self.b_unplan)
        prow.addWidget(b_again2)
        prow.addStretch(1)
        form.addRow(prow)
        self.sp_gap = self._dspin(st['gap'], 0.2, 200.0, 1, " mm",
                                  tip="The space left between the pieces when they're laid out on the bed "
                                      "(printed mm).")
        form.addRow("Gap between pieces:", self.sp_gap)
        self.cb_flat = QCheckBox("Lay each piece flat")
        self.cb_flat.setChecked(bool(st['lay_flat']))
        self.cb_flat.setToolTip("Turns each piece so its biggest flat face lies on the bed - a panel or sheet on its "
                                "back - long side along X, the way you'd print or cut it. Untick to keep pieces "
                                "standing as they are in the model.")
        form.addRow(self.cb_flat)
        self.cb_unbend = QCheckBox("Flatten bent pieces (you bend them to fit)")
        self.cb_unbend.setChecked(bool(st.get('unbend', True)))
        self.cb_unbend.setToolTip("Thin pieces that are bent in the model but can be printed flat and bent into place: a "
                                  "roadway on a slope, and the walls, parapets and copings of a bridge made in a true "
                                  "curve with 3D Bridges & Arches. Warm thick ones gently first. Untick it to print them "
                                  "in their bent shape.")
        FLATTEN[0] = self.cb_unbend.isChecked()
        self.cb_unbend.setEnabled(self.cb_flat.isChecked())
        self.cb_flat.toggled.connect(self.cb_unbend.setEnabled)
        self.cb_unbend.toggled.connect(self.unbend_ticked)
        form.addRow(self.cb_unbend)
        v.addLayout(form)
        self.lbl_pieces = QLabel()
        self.lbl_pieces.setWordWrap(True)
        v.addWidget(self.lbl_pieces)
        self.tbl = QTableWidget(0, 4)
        self.tbl.setHorizontalHeaderLabels(["Piece", "Size (new)", "Faces", "Printing"])
        self.tbl.setToolTip("The pieces, in their preview colours, at the new size. Click one to show it in the "
                            "preview.")
        try:
            from PySide6.QtWidgets import QAbstractItemView
            self.tbl.setEditTriggers(getattr(QAbstractItemView, 'NoEditTriggers', None) or
                                     QAbstractItemView.EditTrigger.NoEditTriggers)
            self.tbl.setSelectionBehavior(getattr(QAbstractItemView, 'SelectRows', None) or
                                          QAbstractItemView.SelectionBehavior.SelectRows)
            self.tbl.verticalHeader().setVisible(False)
            self.tbl.horizontalHeader().setStretchLastSection(True)
            self.tbl.setColumnWidth(0, 140)
            self.tbl.setColumnWidth(1, 150)
        except Exception:
            pass
        self.tbl.itemSelectionChanged.connect(self.piece_row_picked)
        v.addWidget(self.tbl, 1)

    def build_print_page(self):
        st = self.st
        v = self._page("3D print", "Your printers: bed, nozzle or resin, slicer.")
        # ---- the printer: your own (in your order) first, then the ready-made sizes
        prow = QHBoxLayout()
        prow.addWidget(QLabel("Printer:"))
        self.cb_bedp = QComboBox()
        self.cb_bedp.setToolTip("Your own printers first (in the order you put them), then ready-made bed sizes. "
                                "Pick one and the page is filled in.")
        prow.addWidget(self.cb_bedp)
        prow.addStretch(1)
        v.addLayout(prow)
        brow = flow_layout()
        for text, tip, fn in (
                ("Save as new...", "Saves everything on this page as a printer of your own, under a name you type. "
                 "It goes at the top of the list.", self.printer_save_as),
                ("Save", "Updates the printer you have picked (your own printers only) with what's on this page.",
                 self.printer_save),
                ("Delete", "Deletes the printer you have picked (your own printers only).", self.printer_delete),
                ("Up", "Moves your printer up the list.", lambda: self.printer_move(-1)),
                ("Down", "Moves your printer down the list.", lambda: self.printer_move(1))):
            b = QPushButton(text)
            b.setToolTip(tip)
            if text in ("Up", "Down"):
                b.setMaximumWidth(52)
            b.clicked.connect(lambda *_a, fn=fn: fn())
            brow.addWidget(b)
            setattr(self, 'b_pr_' + text.split()[0].lower().rstrip('.'), b)

        v.addLayout(brow)
        form = self._form()
        self.cb_kind = QComboBox()
        for lab, key in (("FDM (filament)", 'fdm'), ("Resin", 'resin'), ("Other", 'other')):
            self.cb_kind.addItem(lab, key)
        self.cb_kind.setToolTip("What kind of printer it is. Resin: thin-wall warnings use the smallest detail it "
                                "prints instead of a nozzle, and the file is STL.")
        form.addRow("Kind:", self.cb_kind)
        self.cb_bed = QCheckBox("Check it fits on the print bed")
        self.cb_bed.setChecked(bool(st['bed']))
        self.cb_bed.setToolTip("Says whether the new size fits on your bed, and the biggest scale that does.")
        form.addRow(self.cb_bed)
        bedrow = QHBoxLayout()
        self.bed = []
        for key, axis in (('bed_x', 'X'), ('bed_y', 'Y'), ('bed_z', 'Z')):
            s_ = self._dspin(st[key], 1.0, 100000.0, 1, " mm", axis + " ",
                             "Your print bed (or resin vat) size in mm: width, depth and height.")
            self.bed.append(s_)
            bedrow.addWidget(s_)
        form.addRow("Bed size:", bedrow)
        self.sp_edge = self._dspin(st['bed_edge'], 0.0, 100.0, 1, " mm",
                                   tip="Pieces are kept at least this far in from every edge of the bed - "
                                       "room for a brim or skirt. 0 = right up to the edge.")
        form.addRow("Gap from bed edge:", self.sp_edge)
        self.lbl_fit = QLabel()
        self.lbl_fit.setWordWrap(True)
        form.addRow(self.lbl_fit)
        frow = QHBoxLayout()
        self.b_fit = QPushButton("Use the biggest that fits")
        self.b_fit.setToolTip("Sets the Scale page to the biggest size that still fits on your bed.")
        self.b_fit.clicked.connect(self.use_biggest)
        frow.addWidget(self.b_fit)
        self.b_unfit = QPushButton("Back to the scale before")
        self.b_unfit.setToolTip("Puts the Scale page back the way it was before 'Use the biggest that fits'.")
        self.b_unfit.clicked.connect(self.scale_back)
        frow.addWidget(self.b_unfit)
        frow.addStretch(1)
        form.addRow(frow)
        nrow = QHBoxLayout()
        self.cb_thin = QCheckBox("Warn of walls thinner than")
        self.cb_thin.setChecked(bool(st['warn_thin']))
        self.cb_thin.setToolTip("Looks for walls, rods and letters thinner than this once scaled - the slicer may "
                                "leave them out. FDM: your nozzle width. Resin: the thinnest detail it prints.")
        self.sp_nozzle = self._dspin(st['nozzle'], 0.01, 2.0, 2, " mm",
                                     tip="FDM: your nozzle width (0.4 mm usually). Resin: the thinnest wall it "
                                         "prints (about 0.2 mm).")
        self.sp_nozzle.setSingleStep(0.05)
        nrow.addWidget(self.cb_thin)
        nrow.addWidget(self.sp_nozzle)
        nrow.addStretch(1)
        form.addRow(nrow)
        self.cb_pfmt = QComboBox()
        for key in ('3mf', 'stl', 'stla'):
            self.cb_pfmt.addItem(FMT[key][1], key)
        self.cb_pfmt.setToolTip("The file 'Export for printing' saves. 3MF keeps the pieces as separate items in one "
                                "file (most FDM slicers); STL is the shape only and reads the right size in every "
                                "slicer - use it for resin (some older resin slicers read 3MF too small).")
        form.addRow("Print file:", self.cb_pfmt)
        v.addLayout(form)
        # ---- the slicer for this printer
        v.addWidget(QLabel("<b>Slicers for this printer</b>"))
        self.cb_slicer = QComboBox()
        self.cb_slicer.setEditable(True)
        self.cb_slicer.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        # don't grow to fit long program paths (that pushed the buttons off the right edge)
        self.cb_slicer.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.cb_slicer.setMinimumContentsLength(12)
        self.cb_slicer.setMinimumWidth(80)
        self.ed_slicer = self.cb_slicer.lineEdit()
        self.ed_slicer.setPlaceholderText("(the computer's usual program for the file)")
        self.cb_slicer.setToolTip("The slicers for this printer (the files that start them) - FDM slicers, resin "
                                  "slicers or any other program. Add as many as you like with Browse... or Find "
                                  "slicers; the one showing is the one used. With more than one, 'Send to slicer' "
                                  "asks which suits this model. Each of your printers keeps its own list. Empty: "
                                  "files open in the computer's usual program for that type of file.")
        self.set_slicers(st.get('slicers') or [], st.get('slicer', ''))
        v.addWidget(self.cb_slicer)          # the path on its own line, the buttons under it
        srow = flow_layout()
        b_browse = QPushButton("Browse...")
        b_browse.setToolTip("Find a slicer's program yourself and add it to this printer's list.")
        b_browse.clicked.connect(self.browse_slicer)
        b_find = QPushButton("Find slicers")
        b_find.setToolTip("Looks in the usual program folders for slicers on this computer and lists them to pick "
                          "from (picked ones are added to this printer's list).")
        b_find.clicked.connect(lambda *_: self.find_slicers(b_find))
        b_rem = QPushButton("Remove")
        b_rem.setToolTip("Takes the slicer showing off this printer's list (the program itself isn't touched).")
        b_rem.clicked.connect(self.remove_slicer)
        for b in (b_browse, b_find, b_rem):
            srow.addWidget(b)

        v.addLayout(srow)
        self.cb_open = QCheckBox("Open it in the slicer straight after saving")
        self.cb_open.setChecked(bool(st['open_after']))
        self.cb_open.setToolTip("After 'Export for printing' (or Export), the file opens by itself: printing files in "
                                "this printer's slicer, others in the computer's usual program for them.")
        v.addWidget(self.cb_open)
        frow2 = QHBoxLayout()
        v.addWidget(QLabel("Print files go in:"))
        self.lbl_pfolder = QLabel(self.st.get('print_folder') or os.path.join(os.path.expanduser("~"), "Downloads",
                                                                             "3D Scale Studio"))
        self.lbl_pfolder.setWordWrap(True)
        self.lbl_pfolder.setMinimumWidth(80)
        self.lbl_pfolder.setToolTip("Where 'Send to slicer' saves the print files (no save box each time).")
        v.addWidget(self.lbl_pfolder)
        b_pf = QPushButton("Change...")
        b_pf.setToolTip("Pick the folder 'Send to slicer' saves into.")
        b_pf.clicked.connect(self.browse_print_folder)
        frow2.addWidget(b_pf)
        frow2.addStretch(1)
        v.addLayout(frow2)
        self.lbl_printer = QLabel()
        self.lbl_printer.setWordWrap(True)
        v.addWidget(self.lbl_printer)
        v.addStretch(1)
        self.cb_kind.setCurrentIndex(max(0, self.cb_kind.findData(st.get('kind', 'fdm'))))
        self.cb_pfmt.setCurrentIndex(max(0, self.cb_pfmt.findData(st.get('print_format', '3mf'))))
        self.fill_printers(st.get('printer', ''))
        self.fit_buttons()

    def build_repair_page(self):
        st = self.st
        v = self._page("Repair", "Check for problems and mend them.")
        intro = QLabel("The ticked repairs are made in every file you export (when 'Make the repairs' is "
                       "ticked on the Export page). Your model in the work area isn't changed.")
        intro.setWordWrap(True)
        v.addWidget(intro)
        self.cb_fclean = QCheckBox("Take out flat and doubled faces")
        self.cb_fclean.setChecked(bool(st['fix_clean']))
        self.cb_fclean.setToolTip("Faces squashed to a line or a point, the same face twice, and two faces back to "
                                  "back with nothing between them - they confuse slicers.")
        self.cb_fcracks = QCheckBox("Mend hairline cracks")
        self.cb_fcracks.setChecked(bool(st['fix_cracks']))
        self.cb_fcracks.setToolTip("Where a corner of one face sits part way along the edge of the next, the "
                                   "slicer sees a crack. The edge is split there so they join properly.")
        hrow = QHBoxLayout()
        self.cb_fholes = QCheckBox("Fill holes up to")
        self.cb_fholes.setChecked(bool(st['fix_holes']))
        self.cb_fholes.setToolTip("Closes small holes in a solid (a missing face). Bigger openings are left, as "
                                  "they're more likely meant. For solids - leave it off for single sheets.")
        self.sp_hole = QSpinBox()
        self.sp_hole.setRange(3, 5000)
        self.sp_hole.setValue(int(st['hole_edges']))
        self.sp_hole.setSuffix(" edges round")
        self.sp_hole.setToolTip("The biggest hole to fill, by how many edges go round it.")
        hrow.addWidget(self.cb_fholes)
        hrow.addWidget(self.sp_hole)
        hrow.addStretch(1)
        self.cb_fwind = QCheckBox("Turn faces the right way out")
        self.cb_fwind.setChecked(bool(st['fix_winding']))
        self.cb_fwind.setToolTip("Every face of a solid should face out. Faces that don't are turned round.")
        for w in (self.cb_fclean, self.cb_fcracks):
            v.addWidget(w)
        v.addLayout(hrow)
        v.addWidget(self.cb_fwind)
        self.txt_check = QPlainTextEdit()
        self.txt_check.setReadOnly(True)
        self.txt_check.setPlaceholderText("Press Check to see what's wrong (if anything).")
        v.addWidget(self.txt_check, 1)

    def build_export_page(self):
        st = self.st
        v = self._page("Export", "Save it for printing, other 3D programs, web, CAD, laser cutting or drawings.")
        form = self._form()
        self.cb_purpose = QComboBox()
        for lab, key, _s in PURPOSES:
            self.cb_purpose.addItem(lab, key)
        self.cb_purpose.setCurrentIndex(max(0, self.cb_purpose.findData(st['purpose'])))
        self.cb_purpose.setToolTip("What the file is for. Picking one sets the file type and the settings below "
                                   "to suit it - you can still change them.")
        form.addRow("What it's for:", self.cb_purpose)
        self.cb_fmt = QComboBox()
        for f in FORMATS:
            self.cb_fmt.addItem(f[1], f[0])
        self.cb_fmt.setCurrentIndex(max(0, self.cb_fmt.findData(st['format'])))
        self.cb_fmt.setToolTip("The type of file to save.")
        form.addRow("File type:", self.cb_fmt)
        self.lbl_fmt = QLabel()
        self.lbl_fmt.setWordWrap(True)
        self.lbl_fmt.setStyleSheet("color: #555;")
        form.addRow(self.lbl_fmt)
        self.cb_funit = QComboBox()
        for lab, _mm, key in FILE_UNITS:
            self.cb_funit.addItem(lab, key)
        self.cb_funit.setCurrentIndex(max(0, self.cb_funit.findData(st['file_unit'])))
        self.cb_funit.setToolTip("The units the numbers in the file are in. Printing: millimetres. Web, games "
                                 "and most 3D programs: metres.")
        form.addRow("Units in the file:", self.cb_funit)
        self.cb_up = QComboBox()
        self.cb_up.addItem("Z up (printing, CAD)", False)
        self.cb_up.addItem("Y up (games, web, 3D programs)", True)
        self.cb_up.setCurrentIndex(1 if st['y_up'] else 0)
        self.cb_up.setToolTip("Which way is up in the file. It's turned, not mirrored.")
        form.addRow("Up is:", self.cb_up)
        self.cb_usescale = QCheckBox("At the new size (Scale page)")
        self.cb_usescale.setChecked(bool(st['use_scale']))
        self.cb_usescale.setToolTip("Ticked: the file is the new size (the model isn't changed). Unticked: the "
                                    "size it is in the model.")
        form.addRow(self.cb_usescale)
        self.cb_perpiece = QCheckBox("Keep the pieces separate")
        self.cb_perpiece.setChecked(bool(st['per_piece']))
        self.cb_perpiece.setToolTip("Each piece a separate named object (3MF, OBJ, GLB, VRML), layer (DXF) or group "
                                    "(SVG) - for STL and PLY, one file each in a new folder. Untick: all as one.")
        form.addRow(self.cb_perpiece)
        self.cb_layout = QComboBox()
        self.cb_layout.addItem("Side by side (on the bed)", 'bed')
        self.cb_layout.addItem("Centred on the ground", 'centre')
        self.cb_layout.addItem("Where they are", 'keep')
        self.cb_layout.setCurrentIndex(max(0, self.cb_layout.findData(st['layout'])))
        self.cb_layout.setToolTip("Where the pieces go in the file. Side by side: laid flat if ticked on the Pieces "
                                  "page, the gap between them set there.")
        form.addRow("Place them:", self.cb_layout)
        self.cb_colours = QCheckBox("Piece colours")
        self.cb_colours.setChecked(bool(st['colours']))
        self.cb_colours.setToolTip("For files that keep colours: OBJ, PLY, GLB / glTF, VRML, SVG.")
        form.addRow(self.cb_colours)
        self.cb_fixes = QCheckBox("Make the repairs (Repair page)")
        self.cb_fixes.setChecked(bool(st['apply_fixes']))
        form.addRow(self.cb_fixes)
        self.cb_view = QComboBox()
        for lab, key in VIEWS:
            self.cb_view.addItem(lab, key)
        self.cb_view.setCurrentIndex(max(0, self.cb_view.findData(st['view'])))
        self.cb_view.setToolTip("For flat drawings (DXF outline, SVG): which way the pieces are seen.")
        self.lab_view = QLabel("Drawing:")
        form.addRow(self.lab_view, self.cb_view)
        self.sp_png = QSpinBox()
        self.sp_png.setRange(200, 8000)
        self.sp_png.setSingleStep(200)
        self.sp_png.setValue(int(st['png_size']))
        self.sp_png.setSuffix(" pixels across")
        self.sp_png.setToolTip("How big the picture is. It's the preview as it is now - turn and zoom it first.")
        self.lab_png = QLabel("Picture size:")
        form.addRow(self.lab_png, self.sp_png)
        v.addLayout(form)
        # ---- your planned pieces, each lot to its own slicer, in the file type picked above
        box = QGroupBox("Your planned pieces (Pieces page)")
        bl = QVBoxLayout(box)
        self.lbl_exp_plan = QLabel()
        self.lbl_exp_plan.setWordWrap(True)
        bl.addWidget(self.lbl_exp_plan)
        self.cb_exp_send = QCheckBox("Send each lot to its slicer after saving (3MF and STL)")
        self.cb_exp_send.setChecked(True)
        self.cb_exp_send.setToolTip("After saving, each file opens in the slicer its pieces are planned for - one "
                                    "window per slicer. Other file types are just saved.")
        bl.addWidget(self.cb_exp_send)
        hb = flow_layout()
        self.b_exp_pieces = QPushButton("Save pieces by slicer...")
        self.b_exp_pieces.setToolTip("Saves your planned pieces with the settings above (file type, units, "
                                     "layout, repairs): one file for each slicer, in a folder you pick. Then "
                                     "sends each to its slicer if that's ticked. Your model isn't changed.")
        self.b_exp_pieces.clicked.connect(lambda *_: self.export_by_slicer())
        b_plan5 = QPushButton("Plan the pieces...")
        b_plan5.setToolTip("Pick parts, put them into pieces and choose each piece's slicer.")
        b_plan5.clicked.connect(lambda *_: self.plan_pieces())
        hb.addWidget(self.b_exp_pieces)
        hb.addWidget(b_plan5)

        bl.addLayout(hb)
        v.addWidget(box)
        v.addStretch(1)

    # ------------------------------------------------------------------ wiring
    def connect_changes(self):
        upd = self.changed
        self._shown_unit = self.show_unit()
        self.cb_show.currentIndexChanged.connect(lambda *_: self.reset_size_boxes(keep=True))
        self.cb_unit.currentIndexChanged.connect(lambda *_: self.reset_size_boxes())
        for cb in (self.cb_show, self.cb_unit, self.cb_mode, self.cb_scale, self.cb_from, self.cb_to,
                   self.cb_pivot, self.cb_split, self.cb_fmt, self.cb_funit, self.cb_up, self.cb_layout,
                   self.cb_view, self.cb_preview):
            cb.currentIndexChanged.connect(upd)
        for sp in [self.sp_scale, self.sp_pct, self.sp_from, self.sp_to, self.sp_gap, self.sp_nozzle,
                   self.sp_hole, self.sp_png, self.sp_edge] + self.bed:
            sp.valueChanged.connect(upd)
        self.cb_next.currentIndexChanged.connect(upd)
        for c in (self.cb_beside, self.cb_lock, self.cb_flat, self.cb_bed, self.cb_thin, self.cb_open, self.cb_fclean,
                  self.cb_fcracks, self.cb_fholes, self.cb_fwind, self.cb_usescale, self.cb_perpiece,
                  self.cb_colours, self.cb_fixes, self.cb_follow):
            c.toggled.connect(upd)
        self.ed_slicer.textChanged.connect(upd)
        self.cb_mode.currentIndexChanged.connect(lambda i: self.stack.setCurrentIndex(i))
        self.cb_purpose.currentIndexChanged.connect(self.purpose_picked)
        self.cb_fmt.currentIndexChanged.connect(self.format_picked)
        self.cb_bedp.currentIndexChanged.connect(self.printer_picked)
        self.cb_kind.currentIndexChanged.connect(upd)
        self.cb_pfmt.currentIndexChanged.connect(upd)
        self.tabs.currentChanged.connect(upd)
        for sp, ax in ((self.sp_w, 0), (self.sp_d, 1), (self.sp_h, 2)):
            sp.valueChanged.connect(lambda _v, ax=ax: self.size_typed(ax))
        self.format_picked(user=False)

    def changed(self, *_):
        if self._busy:
            return
        self.update_info()
        self._raw_ok = False
        self._pv_timer.start(350)
        self._save_timer.start(1200)

    def save_now(self):
        st = self.st
        st.update({
            'tab': self.tabs.currentIndex(), 'tab_name': self.tabs.tabText(self.tabs.currentIndex()), 'unit': self.cb_unit.currentData(),
            'show_unit': self.cb_show.currentData(), 'mode': self.cb_mode.currentData(),
            'scale': self.sp_scale.value(), 'percent': self.sp_pct.value(),
            'from_scale': self.sp_from.value(), 'to_scale': self.sp_to.value(),
            'lock': self.cb_lock.isChecked(), 'pivot': self.cb_pivot.currentData(),
            'split': self.cb_split.currentData(), 'gap': self.sp_gap.value(), 'lay_flat': self.cb_flat.isChecked(), 'unbend': self.cb_unbend.isChecked(),
            'bed': self.cb_bed.isChecked(), 'bed_x': self.bed[0].value(), 'bed_y': self.bed[1].value(),
            'bed_z': self.bed[2].value(), 'bed_edge': self.sp_edge.value(), 'nozzle': self.sp_nozzle.value(), 'warn_thin': self.cb_thin.isChecked(),
            'slicer': self.ed_slicer.text().strip(), 'slicers': self.slicers(),
            'open_after': self.cb_open.isChecked(),
            'printers': self.printers(), 'printer': self.cb_bedp.currentData() or '',
            'kind': self.cb_kind.currentData(), 'print_format': self.cb_pfmt.currentData(),
            'fix_clean': self.cb_fclean.isChecked(), 'fix_cracks': self.cb_fcracks.isChecked(),
            'fix_holes': self.cb_fholes.isChecked(), 'hole_edges': self.sp_hole.value(),
            'fix_winding': self.cb_fwind.isChecked(), 'purpose': self.cb_purpose.currentData(),
            'format': self.cb_fmt.currentData(), 'file_unit': self.cb_funit.currentData(),
            'y_up': bool(self.cb_up.currentData()), 'use_scale': self.cb_usescale.isChecked(),
            'per_piece': self.cb_perpiece.isChecked(), 'layout': self.cb_layout.currentData(),
            'colours': self.cb_colours.isChecked(), 'apply_fixes': self.cb_fixes.isChecked(),
            'view': self.cb_view.currentData(), 'png_size': self.sp_png.value(),
            'follow': self.cb_follow.isChecked(), 'preview': self.cb_preview.currentData(),
            'show_preview': self.cb_pv.isChecked(), 'beside': self.cb_beside.isChecked(),
            'next_how': self.cb_next.currentData(), 'before_fit': self.st.get('before_fit'),
            'project_folder': self.st.get('project_folder', '')})
        try:
            if self.right.isVisible():
                st['split_sizes'] = [int(x) for x in self.split.sizes()]
        except Exception:
            pass
        update_settings(studio=dict(st))

    def restore_split(self):
        """Puts the bar between the pages and the preview where it was when the window was last closed."""
        sz = self.st.get('split_sizes')
        if not (isinstance(sz, list) and len(sz) == 2 and self.right.isVisible()):
            return
        try:
            total = sum(self.split.sizes())
            left = max(200, min(int(sz[0]), total - 280))
            self.split.setSizes([left, max(280, total - left)])
        except Exception:
            pass

    def closeEvent(self, ev):
        if SendClock.live is not None:
            ev.ignore()                                 # not in the middle of sending
            return
        if getattr(self, '_planning', None) is not None:
            self._planning.reject()
        try:
            self._timer.stop()
            self.save_now()
        except Exception:
            pass
        super().closeEvent(ev)

    # ---- export page: what it's for, the file type
    def purpose_picked(self, *_):
        key = self.cb_purpose.currentData()
        sets = next((s for _l, k, s in PURPOSES if k == key), {})
        if not sets:
            return
        self._busy = True
        try:
            if 'format' in sets:
                self.cb_fmt.setCurrentIndex(max(0, self.cb_fmt.findData(sets['format'])))
            if 'file_unit' in sets:
                self.cb_funit.setCurrentIndex(max(0, self.cb_funit.findData(sets['file_unit'])))
            if 'y_up' in sets:
                self.cb_up.setCurrentIndex(1 if sets['y_up'] else 0)
            for k, w in (('use_scale', self.cb_usescale), ('apply_fixes', self.cb_fixes),
                         ('colours', self.cb_colours), ('lay_flat', self.cb_flat)):
                if k in sets:
                    w.setChecked(bool(sets[k]))
            if 'layout' in sets:
                self.cb_layout.setCurrentIndex(max(0, self.cb_layout.findData(sets['layout'])))
            if 'view' in sets:
                self.cb_view.setCurrentIndex(max(0, self.cb_view.findData(sets['view'])))
        finally:
            self._busy = False
        self.format_picked(user=False)
        self.changed()

    def format_picked(self, *_a, user=True):
        f = FMT.get(self.cb_fmt.currentData(), FORMATS[0])
        self.lbl_fmt.setText(f[5])
        lines, pic = f[4] == 'lines', f[4] == 'picture'
        self.cb_view.setEnabled(lines)
        self.lab_view.setEnabled(lines)
        self.sp_png.setEnabled(pic)
        self.lab_png.setEnabled(pic)
        for w in (self.cb_funit, self.cb_up, self.cb_usescale, self.cb_perpiece, self.cb_layout, self.cb_fixes):
            w.setEnabled(not pic)
        self.cb_up.setEnabled(f[4] == 'mesh')
        self.cb_colours.setEnabled(f[0] in ('obj', 'ply', 'glb', 'gltf', 'wrl', 'svg'))
        if user and not self._busy:
            # picked by hand: 'What it's for' no longer says what was picked
            own = self.cb_purpose.findData('own')
            want = next((k for _l, k, s in PURPOSES if s.get('format') == f[0]), None)
            if want != self.cb_purpose.currentData() and own >= 0:
                self.cb_purpose.blockSignals(True)
                self.cb_purpose.setCurrentIndex(own)
                self.cb_purpose.blockSignals(False)

    # ---- printers: your own, in your order, then the ready-made sizes
    def printers(self):
        own = self.st.get('printers')
        if not isinstance(own, list):
            own = self.st['printers'] = []
        return own

    def fill_printers(self, select=None):
        """The printer list: your own printers (key 'own:<name>') in your order, a line, then the
        ready-made sizes (key 'preset:<n>')."""
        cb = self.cb_bedp
        keep = select if select is not None else cb.currentData()
        cb.blockSignals(True)
        cb.clear()
        for p in self.printers():
            cb.addItem("%s  (%s)" % (p.get('name', '?'), {'resin': 'resin', 'other': 'other'}.get(p.get('kind'), 'FDM')),
                       "own:" + str(p.get('name', '')))
        if self.printers():
            cb.insertSeparator(cb.count())
        for i, (lab, size) in enumerate(BEDS):
            cb.addItem(lab, "preset:%d" % i)
        j = cb.findData(keep) if keep else -1
        cb.setCurrentIndex(j if j >= 0 else 0)
        cb.blockSignals(False)
        self.printer_buttons()

    def picked_printer(self):
        """(your printer's dict, its place in your list) or (None, None) for a ready-made one."""
        key = self.cb_bedp.currentData() or ""
        if key.startswith("own:"):
            name = key[4:]
            for i, p in enumerate(self.printers()):
                if p.get('name') == name:
                    return p, i
        return None, None

    def printer_buttons(self):
        p, i = self.picked_printer()
        mine = p is not None
        for b in ('save', 'delete', 'up', 'down'):
            w = getattr(self, 'b_pr_' + b, None)
            if w is not None:
                w.setEnabled(mine)
        if mine:
            self.b_pr_up.setEnabled(i > 0)
            self.b_pr_down.setEnabled(i < len(self.printers()) - 1)

    def printer_picked(self, *_):
        p, _i = self.picked_printer()
        key = self.cb_bedp.currentData() or ""
        self._busy = True
        try:
            if p is not None:
                for s_, val in zip(self.bed, p.get('bed', (220, 220, 250))):
                    s_.setValue(float(val))
                self.cb_kind.setCurrentIndex(max(0, self.cb_kind.findData(p.get('kind', 'fdm'))))
                self.sp_nozzle.setValue(float(p.get('nozzle', 0.4)))
                self.cb_thin.setChecked(bool(p.get('warn_thin', True)))
                self.cb_pfmt.setCurrentIndex(max(0, self.cb_pfmt.findData(p.get('format', '3mf'))))
                self.set_slicers(p.get('slicers') or [], str(p.get('slicer', '')))
                if p.get('gap'):
                    self.sp_gap.setValue(float(p['gap']))
                self.cb_open.setChecked(bool(p.get('open_after', False)))
                self.lbl_printer.setText("Your printer '%s'. Change anything here and press Save to keep it." %
                                         p.get('name'))
            elif key.startswith("preset:"):
                lab, size = BEDS[int(key[7:])]
                if size:
                    for s_, val in zip(self.bed, size):
                        s_.setValue(val)
                resin = 'resin' in lab.lower()
                if size:
                    self.cb_kind.setCurrentIndex(self.cb_kind.findData('resin' if resin else 'fdm'))
                    self.sp_nozzle.setValue(0.2 if resin else 0.4)
                    self.cb_pfmt.setCurrentIndex(self.cb_pfmt.findData('stl' if resin else '3mf'))
                    self.sp_gap.setValue(2.0 if resin else 5.0)
                self.lbl_printer.setText("A ready-made size. To keep your own printer - its bed, nozzle and "
                                         "slicer - set this page up and press 'Save as new...'.")
        finally:
            self._busy = False
        self.printer_buttons()
        self.changed()

    def printer_now(self, name):
        return {'name': name, 'kind': self.cb_kind.currentData(), 'gap': self.sp_gap.value(),
                'bed': [s_.value() for s_ in self.bed], 'nozzle': self.sp_nozzle.value(),
                'warn_thin': self.cb_thin.isChecked(), 'format': self.cb_pfmt.currentData(),
                'slicer': self.ed_slicer.text().strip(), 'slicers': self.slicers(),
                'open_after': self.cb_open.isChecked()}

    def printer_save_as(self):
        from PySide6.QtWidgets import QInputDialog
        p, _i = self.picked_printer()
        normal = QLineEdit.EchoMode.Normal if hasattr(QLineEdit, 'EchoMode') else QLineEdit.Normal
        res = QInputDialog.getText(self, "New printer", "A name for this printer:", normal,
                                   (p.get('name', '') + " copy") if p else "My printer")
        name, ok = (res[0], res[1]) if isinstance(res, (tuple, list)) else (res, bool(res))
        name = (name or "").strip()
        if not ok or not name:
            return
        own = self.printers()
        old = next((j for j, q in enumerate(own) if q.get('name') == name), None)
        if old is not None:
            if QMessageBox.question(self, PLUGIN_NAME, "You already have a printer called '%s'. Replace it?" % name) \
                    != QMessageBox.StandardButton.Yes:
                return
            own[old] = self.printer_now(name)
        else:
            own.insert(0, self.printer_now(name))          # new ones go at the top
        self.fill_printers("own:" + name)
        self.printer_picked()
        self.save_now()
        self.report("Saved your printer '%s'. Use Up and Down to put your printers in the order you like." % name)

    def printer_save(self):
        p, i = self.picked_printer()
        if p is None:
            return
        self.printers()[i] = self.printer_now(p.get('name'))
        self.fill_printers("own:" + p.get('name'))
        self.save_now()
        self.report("Updated your printer '%s'." % p.get('name'))

    def printer_delete(self):
        p, i = self.picked_printer()
        if p is None:
            return
        if QMessageBox.question(self, PLUGIN_NAME, "Delete your printer '%s'?" % p.get('name')) \
                != QMessageBox.StandardButton.Yes:
            return
        del self.printers()[i]
        self.fill_printers()
        self.printer_picked()
        self.save_now()

    def printer_move(self, d):
        p, i = self.picked_printer()
        own = self.printers()
        if p is None or not (0 <= i + d < len(own)):
            return
        own[i], own[i + d] = own[i + d], own[i]
        self.fill_printers("own:" + p.get('name'))
        self.save_now()

    def find_slicers(self, button=None):
        """Looks in the usual program folders for slicers; a menu of what's found to pick from."""
        from PySide6.QtWidgets import QMenu, QApplication
        from PySide6.QtCore import Qt
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            found = find_slicer_programs()
        finally:
            QApplication.restoreOverrideCursor()
        if not found:
            self.report("No slicers found in the usual program folders - use Browse... to find yours.", bad=True)
            return
        menu = QMenu(self)
        for path in found:
            act = menu.addAction(path)
            act.triggered.connect(lambda *_a, p=path: self.add_slicer(p))
        try:
            menu.exec(button.mapToGlobal(button.rect().bottomLeft()) if button is not None else None)
        except Exception:
            menu.exec()

    def use_converter_scale(self, *_):
        n = self.conv.scale()
        self.cb_mode.setCurrentIndex(max(0, self.cb_mode.findData('scale')))
        idx = self.cb_scale.count() - 1
        for i in range(self.cb_scale.count()):
            d = self.cb_scale.itemData(i)
            if d is not None and abs(d - n) < 1e-9:
                idx = i
        self.cb_scale.setCurrentIndex(idx)
        self.sp_scale.setValue(n)
        self.tabs.setCurrentIndex(1)

    def browse_slicer(self, *_):
        from PySide6.QtWidgets import QFileDialog
        start = self.ed_slicer.text() or ("C:\\Program Files" if os.name == 'nt' else os.path.expanduser("~"))
        res = QFileDialog.getOpenFileName(self, "Your slicer's program", start, "Programs (*.exe);;All files (*)")
        path = res[0] if isinstance(res, (tuple, list)) else res
        if path:
            self.add_slicer(os.path.normpath(path))

    # ------------------------------------------------------------------ this printer's slicers
    def slicers(self):
        """This printer's slicers (full paths), the one showing included."""
        out = []
        for i in range(self.cb_slicer.count()):
            out.append(self.cb_slicer.itemData(i) or self.cb_slicer.itemText(i))
        now = self.ed_slicer.text().strip()
        if now:
            out.append(now)
        seen, keep = set(), []
        for x in out:
            x = str(x or "").strip()
            if x and os.path.normcase(x) not in seen:
                seen.add(os.path.normcase(x))
                keep.append(x)
        return keep

    def set_slicers(self, paths, current=""):
        """Fills the slicer list (a printer's old single slicer counts as a list of one)."""
        from PySide6.QtCore import Qt
        paths = [str(x).strip() for x in (paths or []) if str(x or "").strip()]
        current = str(current or "").strip()
        if current and os.path.normcase(current) not in [os.path.normcase(x) for x in paths]:
            paths.insert(0, current)
        cb = self.cb_slicer
        cb.blockSignals(True)
        cb.clear()
        for x in paths:
            cb.addItem(x, x)
            cb.setItemData(cb.count() - 1, x, Qt.ItemDataRole.ToolTipRole)
        cb.blockSignals(False)
        self.ed_slicer.setText(current or (paths[0] if paths else ""))

    def add_slicer(self, path):
        path = str(path or "").strip()
        if not path:
            return
        self.set_slicers(self.slicers() + [path], path)
        self.report("Added %s to this printer's slicers (%d now). Save the printer to keep it." %
                    (os.path.basename(path), len(self.slicers())))

    def remove_slicer(self, *_):
        now = self.ed_slicer.text().strip()
        if not now:
            return
        rest = [x for x in self.slicers() if os.path.normcase(x) != os.path.normcase(now)]
        self.set_slicers(rest, rest[0] if rest else "")
        self.report("Took %s off this printer's slicers." % os.path.basename(now))

    def pick_slicer(self, button=None):
        """With more than one slicer: a menu to pick the one that suits this model. True to carry on."""
        from PySide6.QtWidgets import QMenu
        from PySide6.QtGui import QCursor
        many = self.slicers()
        if len(many) < 2:
            return True
        now = os.path.normcase(self.ed_slicer.text().strip())
        menu = QMenu(self)
        menu.addSection("Send it to which slicer?")
        for path in many:
            name = os.path.splitext(os.path.basename(path))[0] or path
            act = menu.addAction(name)
            act.setToolTip(path)
            act.setCheckable(True)
            act.setChecked(os.path.normcase(path) == now)
            act.setData(path)
        try:
            menu.setToolTipsVisible(True)
        except Exception:
            pass
        at = button.mapToGlobal(button.rect().bottomLeft()) if button is not None else QCursor.pos()
        chosen = menu.exec(at)
        if chosen is None or not chosen.data():
            return False
        self.ed_slicer.setText(str(chosen.data()))
        return True

    def send_to_slicer_pick(self, button=None, save_as=False):
        """'Send to slicer' button: asks which slicer first when this printer has more than one
        (not when your plan already says where every piece goes)."""
        own = ((self.plan or {}).get('printer') or {}) if self.plan_on() else {}
        pcs = self.raw_piece_names() if own else []
        # 1.28: a plan that gives printers is enough - pieces without one go on the first printer, as the
        # plan window says (it asked 'which slicer?' here, and that menu could get stuck)
        all_set = bool(pcs) and bool(own)
        if not all_set and not self.pick_slicer(button):
            return False
        self._press = button
        ok_ = self.send_to_slicer(save_as)
        self._press = None
        # 1.29: sent from here with a plan: marked printed too, when the plan window's tick says so
        if ok_ and not getattr(self, '_in_plan_send', False) and self.plan_on() and \
                (self.plan or {}).get('mark_sent', False):
            self.mark_plan_printed()
        return ok_

    # ------------------------------------------------------------------ the selection
    def selection(self):
        scene = getattr(self.viewport, 'scene', None)
        return list(getattr(scene, 'selection', None) or [])

    def watch_selection(self, force=False):
        if getattr(self, '_planning', None) is not None or (SendClock.live is not None and not force):
            return
        if not force and not self.cb_follow.isChecked():
            return
        try:
            ents = self.selection()
        except Exception:
            return
        key = tuple(id(e) for e in ents)
        if key == self._sel_key and not force:
            return
        if not force and not ents and self.ents:
            return              # clicked off it: keep showing what was selected
        if not force and key == self._sel_key:
            return
        self._sel_key = key
        self.ents = ents
        self._waiting = False
        try:
            self.size, text = selection_size(ents)
        except Exception as e:
            self.size, text = (0.0, 0.0, 0.0), "Couldn't read the selection: %s" % e
        self._sel_text = text
        self._raw = self._pn_cache = None
        self._marks = []
        if getattr(self, '_typed', False) and self.cb_mode.currentData() == 'size':
            self.follow_typed_size()          # the size you typed, for this object too
        else:
            self.reset_size_boxes()
        self.update_info()
        self.refresh_preview()

    def name(self):
        for e in self.ents:
            if getattr(e, 'name', None):
                return str(e.name)
        return "model"

    def unit_mm(self):
        key = self.cb_unit.currentData()
        return dict((u[2], u[1]) for u in UNITS).get(key, 1000.0)

    def show_unit(self):
        return self.cb_show.currentData() or 'mm'

    def size_mm(self):
        k = self.unit_mm()
        return tuple(v * k for v in self.size)

    # ---- the new size
    def _den(self, cb, sp):
        n = cb.currentData()
        return n if n else sp.value()

    def factors(self):
        """How much each way (x, y, z) the Scale page makes it bigger (or smaller)."""
        mode = self.cb_mode.currentData()
        if mode == 'scale':
            f = 1.0 / max(1e-12, self._den(self.cb_scale, self.sp_scale))
            return (f, f, f)
        if mode == 'percent':
            f = self.sp_pct.value() / 100.0
            return (f, f, f)
        if mode == 'rescale':
            f = self._den(self.cb_from, self.sp_from) / max(1e-12, self._den(self.cb_to, self.sp_to))
            return (f, f, f)
        k = dict(SHOW_UNITS).get(self.show_unit(), 1.0)
        now = self.size_mm()
        want = (self.sp_w.value() * k, self.sp_d.value() * k, self.sp_h.value() * k)
        fs = [w / n if n > 1e-12 else None for w, n in zip(want, now)]
        if self.cb_lock.isChecked():
            ax = getattr(self, '_drive_ax', 0)
            f = fs[ax] if fs[ax] is not None else next((x for x in fs if x is not None), 1.0)
            return (f, f, f)
        return tuple(1.0 if x is None else x for x in fs)

    def describe(self):
        """The new size in words: '1:76.2', '50 %', '120 x 40 x 60 mm'."""
        mode = self.cb_mode.currentData()
        if mode == 'scale':
            return "1:%g" % self._den(self.cb_scale, self.sp_scale)
        if mode == 'percent':
            return "%g %%" % self.sp_pct.value()
        if mode == 'rescale':
            return "1:%g to 1:%g" % (self._den(self.cb_from, self.sp_from), self._den(self.cb_to, self.sp_to))
        f = self.factors()
        if abs(f[0] - f[1]) < 1e-9 and abs(f[1] - f[2]) < 1e-9:
            return "%g %%" % round(f[0] * 100, 4)
        return "%g x %g x %g %%" % tuple(round(x * 100, 3) for x in f)

    def new_size_mm(self):
        f = self.factors()
        return tuple(v * x for v, x in zip(self.size_mm(), f))

    def reset_size_boxes(self, *_a, keep=False):
        """The size boxes show the object's size now (or, keep: the size typed, in the new units)."""
        u = self.show_unit()
        k = dict(SHOW_UNITS).get(u, 1.0)
        old_k = dict(SHOW_UNITS).get(getattr(self, '_shown_unit', u), 1.0)
        now = self.size_mm()
        self._busy = True
        try:
            for i, sp in enumerate((self.sp_w, self.sp_d, self.sp_h)):
                mm = sp.value() * old_k if keep else now[i]
                sp.setDecimals(3 if k < 25 else 4)
                sp.setSuffix(" " + u)
                sp.setValue(mm / k)
                self.lbl_now[i].setText("now " + fmt_len(now[i], u))
            self._shown_unit = u
            if not keep:
                self._typed = False
        finally:
            self._busy = False
        self.update_info()

    def follow_typed_size(self):
        """A new object selected after typing a size: keeps the size typed (in proportion: the one you
        typed, the others worked out for this object's shape)."""
        now = self.size_mm()
        for i in range(3):
            self.lbl_now[i].setText("now " + fmt_len(now[i], self.show_unit()))
        if self.cb_lock.isChecked():
            self.size_typed(getattr(self, '_drive_ax', 0), quiet=True)
        self.update_info()

    def size_typed(self, ax, quiet=False):
        if self._busy:
            return
        self._typed = True
        self._drive_ax = ax
        if self.cb_lock.isChecked():
            now = self.size_mm()
            k = dict(SHOW_UNITS).get(self.show_unit(), 1.0)
            sps = (self.sp_w, self.sp_d, self.sp_h)
            if now[ax] > 1e-12:
                f = sps[ax].value() * k / now[ax]
                self._busy = True
                try:
                    for i, sp in enumerate(sps):
                        if i != ax:
                            sp.setValue(now[i] * f / k)
                finally:
                    self._busy = False
        if not quiet:
            self.changed()

    # ------------------------------------------------------------------ sizes and words
    def update_info(self, *_):
        u = self.show_unit()
        now = self.size_mm()
        new = self.new_size_mm()
        has = max(now) > 0
        sel = getattr(self, '_sel_text', "Nothing selected")
        if self._waiting:
            self.lbl_sel.setText("<b>%s</b>" % sel)
        else:
            self.lbl_sel.setText("<b>%s</b>   %s" % (self.name() if self.ents else "", sel) +
                                 ("   -   size %s" % fmt_size(now, u) if has else ""))
        f = self.factors()
        txt = ("Now: %s<br><b>New size: %s</b>  (%s)" % (fmt_size(now, u), fmt_size(new, u), self.describe())
               if has else "Select the object (a group, or its faces) in the work area.")
        small = [v for v in new if v > 0]
        if has and small and max(new) < 0.1:
            txt += ("<br><span style='color:#b35900'>Under 0.1 mm: IngeTrazo merges points closer than that, "
                    "so scaling it this small in the work area loses it. Export keeps every detail.</span>")
        elif has and small and min(f) < 1.0 and min(small) < 1.0:
            txt += "<br>Some of it is under 1 mm - fine detail: good for resin, too small for a 0.4 mm nozzle."
        elif has and 0 < min(f) < 0.05:
            txt += ("<br>Small details (under about %s at full size) end up under 0.1 mm - in the work area "
                    "IngeTrazo merges them; Export keeps them." % fmt_len(0.1 / min(f), u))
        self.lbl_scale_info.setText(txt)
        # print page: does it fit
        if self.cb_bed.isChecked() and has:
            bed = self.usable(*[s.value() for s in self.bed])
            sx, sy, sz = new
            fits = sz <= bed[2] and ((sx <= bed[0] and sy <= bed[1]) or (sy <= bed[0] and sx <= bed[1]))
            big = biggest_that_fits(now, bed)
            n_fit = 1.0 / big if big > 0 else 0
            t = ("<b>This object at the new size: %s</b><br>" % fmt_size(new, 'mm'))
            t += ("<span style='color:#2e7d32'>It fits on the print bed.</span>" if fits else
                  "<span style='color:#c0392b'>Too big for the print bed (as it stands; laying pieces flat "
                  "may help).</span>")
            t += "<br>Biggest that fits as it stands: 1:%s (%s %% of full size)." % (
                ("%.1f" % n_fit) if n_fit >= 10 else ("%.3g" % n_fit), "%.3g" % (big * 100))
            self.lbl_fit.setText(t + self.gathered_fit_html())
            self.b_fit.setEnabled(True)
        else:
            self.lbl_fit.setText(("" if has else "Select the object first.") + self.gathered_fit_html())
            self.b_fit.setEnabled(False)
        for w in self.bed + [self.sp_edge]:
            w.setEnabled(self.cb_bed.isChecked())
        self.sp_nozzle.setEnabled(self.cb_thin.isChecked())
        self.sp_hole.setEnabled(self.cb_fholes.isChecked())
        planned = self.plan_on()
        self.cb_split.setEnabled(not planned)
        self.b_unplan.setEnabled(bool(self.plan and (self.plan.get('pieces') or self.plan.get('skip'))))
        on_pn = getattr(self, '_pn_index', -1) == self.tabs.currentIndex()
        self.canvas.overlay = (["Now: " + fmt_size(now, u), "New: %s  (%s)" % (fmt_size(new, u), self.describe())]
                               if has and not (on_pn and self._waiting) else []) + list(getattr(self, '_bed_note', None) or [])
        self.canvas.update()

    def use_biggest(self, *_):
        bed = self.usable(*[s.value() for s in self.bed])
        big = biggest_that_fits(self.size_mm(), bed)
        if big <= 0:
            return
        n = 1.0 / big
        n = math.ceil(n * 10.0 - 1e-9) / 10.0 if n >= 1 else n     # a round number that still fits
        self.st['before_fit'] = self.scale_state()                  # so 'Back to the scale before' can undo it
        self.cb_mode.setCurrentIndex(max(0, self.cb_mode.findData('scale')))
        self.cb_scale.setCurrentIndex(self.cb_scale.count() - 1)       # Custom
        self.sp_scale.setValue(n)
        self.report("Set the scale to 1:%g - the biggest that fits on your bed as it stands. 'Back to the scale "
                    "before' (3D print page) undoes it." % n)
        self.fit_buttons()
        self.save_now()

    # ------------------------------------------------------------------ projects
    def project_folder(self):
        d = self.st.get('project_folder') or os.path.join(os.path.expanduser("~"), "Documents",
                                                            "3D Scale Studio projects")
        try:
            os.makedirs(d, exist_ok=True)
        except Exception:
            pass
        return d

    def save_project(self):
        from PySide6.QtWidgets import QFileDialog

        def tr_out(tris):
            return [[[round(c, 4) for c in p] for p in t] for t in tris]
        name = "".join(ch for ch in self.name() if ch not in '\\/:*?"<>|').strip() or "My project"
        res = QFileDialog.getSaveFileName(self, "Save project", os.path.join(self.project_folder(), name + ".json"),
                                          "3D Scale Studio project (*.json)")
        path = res[0] if isinstance(res, (tuple, list)) else res
        if not path:
            return False
        if not path.lower().endswith(".json"):
            path += ".json"
        cur, _i = self.picked_printer()
        data = {'kind': '3D Scale Studio project', 'version': 1,
                'plan': self.plan, 'scale': self.scale_state(), 'before_fit': self.st.get('before_fit'),
                'printer': cur.get('name') if cur else '',
                'pieces': {'split': self.cb_split.currentData(), 'gap': self.sp_gap.value(),
                           'lay_flat': self.cb_flat.isChecked()},
                'bed': [{'name': nm, 'scale': sc, 'printers': list(ds),
                         'parts': [{'name': n, 'colour': list(c), 'tris': tr_out(tr)} for n, c, tr in parts]}
                        for nm, sc, parts, ds in self._bed]}
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except Exception as e:
            self.report("Couldn't save the project: %s" % e, bad=True)
            return False
        self.st['project_folder'] = os.path.dirname(path)
        self.save_now()
        n = len(self._bed)
        self.report("Saved the project:\n%s\n(%s, %d object%s on the gathered bed, scale %s)" % (
            path, "a piece plan" if self.plan else "no piece plan", n, "" if n == 1 else "s", self.describe()))
        return True

    def open_project(self):
        from PySide6.QtWidgets import QFileDialog
        res = QFileDialog.getOpenFileName(self, "Open project", self.project_folder(),
                                          "3D Scale Studio project (*.json);;All files (*)")
        path = res[0] if isinstance(res, (tuple, list)) else res
        if not path:
            return False
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get('kind') != '3D Scale Studio project':
                raise ValueError("that isn't a 3D Scale Studio project")
            bed = []
            for b in data.get('bed') or []:
                parts = [(str(p.get('name', 'Piece')), tuple(p.get('colour') or (200, 200, 200)),
                          [tuple(tuple(c) for c in t) for t in p.get('tris') or []]) for p in b.get('parts') or []]
                bed.append((str(b.get('name', 'Object')), str(b.get('scale', '')), parts,
                            list(b.get('printers') or [""] * len(parts))))
        except Exception as e:
            self.report("Couldn't open the project: %s" % e, bad=True)
            return False
        if self._bed:
            StudioDialog._taken.append((None, list(self._bed)))     # 'Put back' brings the old bed back
        del self._bed[:]
        self._bed.extend(bed)
        self.plan = data.get('plan') or None
        StudioDialog._plan = self.plan
        self._raw = None
        self._busy = True
        try:
            self.set_scale_state(data.get('scale'))
            pc = data.get('pieces') or {}
            if 'split' in pc:
                self.cb_split.setCurrentIndex(max(0, self.cb_split.findData(pc['split'])))
            if pc.get('gap'):
                self.sp_gap.setValue(float(pc['gap']))
            if 'lay_flat' in pc:
                self.cb_flat.setChecked(bool(pc['lay_flat']))
        finally:
            self._busy = False
        self.st['before_fit'] = data.get('before_fit')
        if data.get('printer'):
            j = self.cb_bedp.findData("own:" + data['printer'])
            if j >= 0:
                self.cb_bedp.setCurrentIndex(j)
        self.st['project_folder'] = os.path.dirname(path)
        self._bed_view = self._plan_view = 0
        self.fit_buttons()
        self.bed_buttons()
        self.changed()
        self.refresh_preview()
        n = len(bed)
        self.report("Opened the project %s: %s, %d object%s on the gathered bed, scale %s.%s" % (
            os.path.basename(path), "its piece plan" if self.plan else "no piece plan", n, "" if n == 1 else "s",
            self.describe(), " Select the same model for the plan to fit." if self.plan else ""))
        return True

    def scale_state(self):
        """How the Scale page is set (to save and put back)."""
        return {'mode': self.cb_mode.currentData(), 'scale': self.sp_scale.value(),
                'scale_item': self.cb_scale.currentIndex(), 'percent': self.sp_pct.value(),
                'from_scale': self.sp_from.value(), 'to_scale': self.sp_to.value()}

    def set_scale_state(self, d):
        if not d:
            return
        self.cb_mode.setCurrentIndex(max(0, self.cb_mode.findData(d.get('mode', 'scale'))))
        i = int(d.get('scale_item', -1))
        if 0 <= i < self.cb_scale.count():
            self.cb_scale.setCurrentIndex(i)
        self.sp_scale.setValue(float(d.get('scale', self.sp_scale.value())))
        self.sp_pct.setValue(float(d.get('percent', self.sp_pct.value())))
        self.sp_from.setValue(float(d.get('from_scale', self.sp_from.value())))
        self.sp_to.setValue(float(d.get('to_scale', self.sp_to.value())))

    def scale_back(self, *_):
        d = self.st.get('before_fit')
        if not d:
            self.report("There's no scale to go back to.")
            return
        self.set_scale_state(d)
        self.st['before_fit'] = None
        self.fit_buttons()
        self.changed()
        self.save_now()
        self.report("Back to %s, the scale before 'Use the biggest that fits'." % self.describe())

    def fit_buttons(self):
        d = self.st.get('before_fit')
        try:
            self.b_unfit.setVisible(bool(d))
            if d:
                self.b_unfit.setText("Back to 1:%g" % float(d.get('scale', 0)) if d.get('mode') == 'scale'
                                     else "Back to the scale before")
        except Exception:
            pass

    # ------------------------------------------------------------------ pieces
    def split_depth(self):
        return self.cb_split.currentData()

    def plan_on(self):
        """True when there's a plan and it was made for what's selected now (a plan made for the
        canopy mustn't be used on a cylinder selected later)."""
        # 1.27: a plan that only leaves parts out ('Only what I've picked', nothing joined) counts too -
        # it was ignored, so every part was sent
        if self.plan and ((self.plan.get('printer') or {}).get('') == LASER_KEY) and self.ents:
            return True
        if not (self.plan and (self.plan.get('pieces') or self.plan.get('skip'))) or not self.ents:
            return False
        sig = (self._sel_key, id(self.plan))
        fit = getattr(self, '_plan_fit', None)
        if fit and fit[0] == sig:
            return fit[1]
        try:
            known = set(k for k, _n, _kd, _t in piece_leaves(self.ents, with_tris=False))
        except Exception:
            known = set()
        ok = bool((set((self.plan.get('keys') or {}).keys()) | set(self.plan.get('skip') or [])) & known)
        self._plan_fit = (sig, ok)
        return ok

    def raw_parts(self):
        """The pieces in the model's units: [(name, colour, tris)]."""
        planned = self.plan_on()
        key = (self._sel_key, self.split_depth(), id(self.plan) if planned else None,
               getattr(self, '_only_top', None))
        if self._raw is not None and self._raw[0] == key:
            return self._raw[1]
        ents = self.ents
        out = []
        self._raw_pieces = []
        if ents:
            if planned:
                tops = []
                leaves = piece_leaves(ents, tops_out=tops)
                only = getattr(self, '_only_top', None)
                if only is not None:
                    leaves = [lf for lf, t in zip(leaves, tops) if t == only]
                raw3 = plan_parts(leaves, self.plan, with_piece=True)
                raw = [(n, tr) for n, tr, _p in raw3]
                self._raw_pieces = [p_ for n, tr, p_ in raw3 if tr]
            elif getattr(self, '_only_top', None) is not None:
                # one of the selected objects on its own (no plan): its parts as the Pieces list says
                tops = []
                leaves = [lf for lf, t in zip(piece_leaves(ents, tops_out=tops), tops) if t == self._only_top]
                if self.split_depth() is not None and self.split_depth() >= 0:
                    raw = [(nm, tr) for _k, nm, _kd, tr in leaves]
                else:
                    raw = [("Object", [t for lf in leaves for t in lf[3]])] if leaves else []
            elif self.split_depth() is not None and self.split_depth() >= 0:
                raw = split_parts(ents, int(self.split_depth()))
            else:
                tris = []
                for outer, holes, f in world_loops(ents):
                    for t in face_triangles(f):
                        q = [vertex_to_vector3d(v) if not isinstance(v, QVector3D) else v for v in t]
                        if any(x is None for x in q):
                            continue
                        tris.append(tuple((x.x(), x.y(), x.z()) for x in q))
                raw = [(self.name(), tris)] if tris else []
            single = len(raw) == 1
            out = [(n, (206, 172, 120) if single else piece_colour(i), tr) for i, (n, tr) in enumerate(raw) if tr]
        self._raw = (key, out)
        return out

    def raw_piece_names(self):
        """The plan's piece for each part raw_parts gives ("" on its own; None without a plan)."""
        raw = self.raw_parts()
        pcs = list(getattr(self, '_raw_pieces', None) or [])
        return pcs if len(pcs) == len(raw) else [None] * len(raw)

    def plan_pieces(self, *_):
        tops = []
        leaves = piece_leaves(self.ents, tops_out=tops)
        if not leaves:
            self.report("Select the object (a group, or its faces) first.", bad=True)
            return
        # the objects you selected, so you can work on them one at a time
        objects = []
        for t in sorted(set(tops), key=lambda x: (x < 0, x)):
            if t >= 0:
                e = self.ents[t]
                nm = str(getattr(e, 'name', '') or "Object %d" % (t + 1))
            else:
                nm = "Selected faces"
            objects.append((t, nm, [i for i, x in enumerate(tops) if x == t]))
        sig, back_ = plan_sig(leaves), False
        if getattr(self, '_forgot', False):                 # 'Start again' or 'Forget' since: a clean start
            keep_plan(sig, None)
            self._forgot = False
        known = set(lf[0] for lf in leaves)
        if not self.plan or not (known & (set(self.plan.get('keys') or {}) | set(self.plan.get('skip') or []))):
            old = (kept_plans().get(sig) or {}).get('plan')
            if old:
                self.plan = StudioDialog._plan = old
                back_ = True
        self._plan_sig = sig
        self.keep_printers()
        pdlg = PiecesDialog(self, leaves, self.plan, [(k, lab) for k, lab, _p, _pr in self.printer_targets()],
                            objects=objects)
        pdlg.on_apply = self.apply_plan
        pdlg.on_scale_next = self.scale_next_object
        pdlg.on_laser = self.laser_from_plan
        def pressed(k_, fn_, *a_):
            self._press = dict(pdlg.lot_btns).get(k_)
            return fn_(*a_)
        pdlg.on_laser = lambda dl, part: pressed(LASER_KEY if part else None, self.laser_from_plan, dl, part)
        pdlg.on_lot = lambda dl, k_, ks_: pressed(k_, self.send_one_lot, dl, k_, ks_)
        pdlg.on_keep = lambda dl: self.apply_plan(dl.plan())
        pdlg.update_steps()
        if back_:
            pdlg.lbl.setText("Your plan for this from last time is back, with anything you've already sent left out. 'Start again' in the main window clears it.")
        try:
            eddy_window(pdlg, PLUGIN_NAME + " - pieces", EDDY_TIPS, place=True)
        except Exception:
            pass
        self._planning = pdlg                               # this window waits, and keeps to the same selection, till that one shuts
        self.setEnabled(False)
        pdlg.setEnabled(True)                               # (that switched off the windows belonging to this one too)
        try:
            done_ = pdlg.beside()
        finally:
            self._planning = None
            self.setEnabled(True)
        if done_:
            self.plan = dict(pdlg.plan(), first=(self.picked_printer()[0] or {}).get('name') or "")
            StudioDialog._plan = self.plan
            keep_plan(sig, self.plan)
            self._raw = None
            self.changed()
            self.refresh_preview()
            if getattr(pdlg, 'laser_after', False):
                self.send_to_laser_cut(pdlg.laser_mod, pdlg.cut_opts, getattr(pdlg, 'laser_part', False))
            elif getattr(pdlg, 'send_after', False):
                self._in_plan_send = True
                try:
                    ok_ = self.send_to_slicer_pick(self.b_send2)
                finally:
                    self._in_plan_send = False
                if ok_ and getattr(pdlg, 'mark_after', False):
                    self.mark_plan_printed()
                if getattr(pdlg, 'laser_part', False):      # then the laser's share
                    self.send_to_laser_cut(pdlg.laser_mod, pdlg.cut_opts, True)
            elif getattr(pdlg, 'scale_next_after', False):
                # straight onto the gathered bed, and show it, so you can see where each piece went
                self.scale_and_next('bed', force=True)
                if self._bed:
                    self._bed_view = 0
                    self.show_gathered()

    def keep_printers(self):
        """The printer on the 3D print page is just 'the first one' in a plan. If you've picked another since, a plan
        that shares the parts between printers still means the printers it meant then."""
        if not self.plan:
            return
        cur, _i = self.picked_printer()
        now, was = (cur or {}).get('name') or "", self.plan.get('first') or ""
        own = dict(self.plan.get('printer') or {})
        if was and now and was != now and any(p.get('name') == was for p in self.printers()) and \
                any(v and v not in ("*", LASER_KEY) for v in own.values()):
            swap = lambda v: was if v in ("", "*", None) else ("" if v == now else v)
            for p in list(self.plan.get('pieces') or []) + [""]:
                own.setdefault(p, "")
            sent = self.plan.get('sent_to') or {}
            self.plan = dict(self.plan, printer={p: swap(v) for p, v in own.items()}, sent_to={swap(k): v for k, v in sent.items()})
        self.plan = StudioDialog._plan = dict(self.plan, first=now)

    @timed('')
    def send_one_lot(self, pdlg, key, keys):
        """1.45: only these parts to their printer; the plan is put back as it was afterwards."""
        self.apply_plan(pdlg.plan())
        whole = self.plan
        every = [lf[0] for lf in pdlg.leaves]
        self.plan = dict(whole, skip=sorted(set(every) - set(keys)))
        self._raw = self._plan_fit = None
        self._in_plan_send = True
        try:
            return bool(self.send_to_slicer())
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.report("Couldn't send those: %s" % e, bad=True)
            return False
        finally:
            self._in_plan_send = False
            self.plan = StudioDialog._plan = whole
            self._raw = self._plan_fit = None

    @timed('', "Opening 3D Laser Cut", "3D Laser Cut is open", 3)
    def laser_from_plan(self, pdlg, part):
        self.apply_plan(pdlg.plan())
        return self.send_to_laser_cut(pdlg.laser_mod, pdlg.cut_opts, part)

    def send_to_laser_cut(self, mod, opts, part=False):
        """1.30: the planned pieces over to 3D Laser Cut, at this window's scale."""
        fx, fy, fz = self.factors()
        if max(fx, fy, fz) - min(fx, fy, fz) > 1e-4 * max(fx, fy, fz):
            QMessageBox.information(self, PLUGIN_NAME, "The Scale page stretches this by different amounts each way, "
                                    "so it can't be cut from flat sheets as it is. Pick one scale there first.")
            return False
        if fx <= 0:
            return False
        opts = dict(opts, scale=1000.0 / (self.unit_mm() * fx))      # 3D Laser Cut takes the model as metres
        try:
            plan = self.plan
            if part:                                        # just the parts given to the laser
                keys = [k for k, _n, _kd, _t in piece_leaves(self.ents, with_tris=False)]
                go = laser_keys(plan, keys)
                plan = dict(plan, skip=sorted(set(plan.get('skip') or []) | set(k for k in keys if k not in go)))
            mod.open_from_studio(self.viewport, self.ents, plan, opts)
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.report("Couldn't open 3D Laser Cut: %s" % e, bad=True)
            return False
        self.report("The pieces are in 3D Laser Cut, laid out on sheets. Check them, then click Make laser files...")
        return True

    def mark_plan_printed(self):
        """1.28: what was just sent is marked 'printed' in the plan, so later prints leave it out."""
        if not self.plan:
            return
        try:
            keys = [k for k, _n, _kd, _t in piece_leaves(self.ents, with_tris=False)]
        except Exception:
            return
        skip = set(self.plan.get('skip') or [])
        going = set(k for k in keys if k not in skip) - laser_keys(self.plan, keys)
        if not going:
            return
        self.plan['printed'] = sorted(set(self.plan.get('printed') or []) | going)
        self.plan['skip'] = sorted(skip | going)
        StudioDialog._plan = self.plan
        keep_plan(getattr(self, '_plan_sig', None), self.plan)
        self._raw = None
        self._plan_fit = None
        try:
            self.report((getattr(self, '_last', '') or '') + "\nMarked %d part%s as printed - they're left out next "
                        "time.\nNext: click Plan the pieces..., choose Everything (the printed ones stay out) and send the rest."
                        % (len(going), "" if len(going) == 1 else "s"))
        except Exception:
            pass

    def scale_next_object(self, plan, top, name):
        """Plan window, several objects selected: puts just this one on the gathered bed, at the
        scale on the Scale page. Returns (it worked, words)."""
        self.apply_plan(plan)
        ok = self.add_to_bed(top=top, name=name)
        if not ok:
            return False, self._last
        self._done += 1
        n = len(self._bed)
        try:
            self.lbl_count.setText("On the bed: %d object%s." % (n, "" if n == 1 else "s"))
        except Exception:
            pass
        words = "'%s' is on the gathered bed at %s - %s." % (name, self.describe(), getattr(self, '_bed_split', ""))
        self.report(words + " (%d on the bed)" % n)
        return True, words

    def apply_plan(self, plan):
        """'Use these pieces' in the plan window: the plan is used at once, the window stays open."""
        plan = dict(plan, first=(self.picked_printer()[0] or {}).get('name') or "")
        self.plan = plan
        StudioDialog._plan = plan
        keep_plan(getattr(self, '_plan_sig', None), plan)
        self._raw = None
        self.changed()
        self.refresh_preview()

    def forget_plan(self, *_):
        self._forgot = True
        keep_plan(getattr(self, '_plan_sig', None), None)
        self.plan = None
        StudioDialog._plan = None
        self._raw = None
        self.changed()
        self.refresh_preview()

    def kits_on(self, ask=False):
        """1.52: whether things built up are swapped for their flat pieces: yes, unless you want it as it stands.
        True if that's changed since last time (ask: only looks)."""
        easy = getattr(self, '_easy_index', -1) == self.tabs.currentIndex()
        want = not self.ez_one.isChecked() if easy and hasattr(self, 'ez_one') else self.cb_flat.isChecked()
        if want == FLAT_KITS[0]:
            return False
        if not ask:
            FLAT_KITS[0] = want
            self._raw = self._plan_fit = self._pn_cache = self._easy_for = None
        return True

    def unbend_ticked(self, on):
        FLATTEN[0] = bool(on)
        self._plan_fit = None
        self.changed()
        self.refresh_preview()

    def fill_piece_table(self, parts):
        from PySide6.QtGui import QPixmap, QColor, QIcon
        u = self.show_unit()
        f = self.factors()
        k = self.unit_mm()
        self.tbl.setRowCount(len(parts))
        sizes = {}
        # what your plan says for each piece: holes closed, which slicer
        notes = []
        pcs = self.raw_piece_names() if len(parts) == len(self.raw_parts()) else [None] * len(parts)
        own_s = ((self.plan or {}).get('printer') or {}) if self.plan_on() else {}
        close = set((self.plan or {}).get('close', []))
        for pc in pcs:
            bits = []
            if pc is not None and pc in close:
                bits.append("holes closed")
            if pc is not None and own_s.get(pc or ""):
                bits.append("\u2192 " + self.target_name(own_s.get(pc or "", "")).split(" - ")[0])
            notes.append(", ".join(bits))
        flat = self.cb_flat.isChecked()
        try:
            self.tbl.setHorizontalHeaderItem(1, QTableWidgetItem("Size (laid flat)" if flat else "Size (new)"))
        except Exception:
            pass
        for r, (n, col, tr) in enumerate(parts):
            s = None
            if flat and tr:
                # as it will lie on the bed (a roof slope is a thin sheet, not its height on the house)
                key = (id(tr), round(k * f[0], 9), round(k * f[1], 9), round(k * f[2], 9), FLATTEN[0])
                got = _FLAT_SIZE_CACHE.get(key)
                if got is None or got[0] is not tr:
                    word = ""
                    try:
                        q_, bent = unbend(scale_tris(tr, (k * f[0], k * f[1], k * f[2])))
                        q_ = lay_piece(q_)
                        fs = tris_size(q_)
                        if bent:
                            word = "flat - bend to fit"
                        elif max(fs[:2]) > 20.0 and fs[2] < 0.25 * max(fs[:2]) and bed_contact(q_) < 0.08:
                            word = "\u26a0 mostly up in the air"
                    except Exception:
                        fs = None
                    got = _remember(_FLAT_SIZE_CACHE, key, (tr, fs, word), most=400)
                s = got[1]
                word = got[2]
                if s is not None and self.cb_bed.isChecked():
                    # longer than the bed it's going on, whichever way round it's put
                    try:
                        pc = pcs[r] if r < len(pcs) else None
                        bx, by, bz, _g, _k = self.printer_settings(self.target(own_s.get(pc or "", ""))[1]
                                                                   if own_s and pc is not None else None)
                        if max(s[:2]) > max(bx, by) + 0.01 or min(s[:2]) > min(bx, by) + 0.01 or s[2] > bz + 0.01:
                            word = "\u26a0 too big for the bed" + (", " + word if word else "")
                    except Exception:
                        pass
                if word and r < len(notes):
                    notes[r] = ", ".join(q for q in (notes[r], word) if q)
            if s is None:
                got = _SIZE_CACHE.get(id(tr))
                if got is None or got[0] is not tr:
                    got = _remember(_SIZE_CACHE, id(tr), (tr, tris_size(tr)), most=400)
                s = got[1]
                s = (s[0] * k * f[0], s[1] * k * f[1], s[2] * k * f[2])
            sizes[r] = fmt_size(s, u)
            pm = QPixmap(14, 14)
            pm.fill(QColor(*col))
            it = QTableWidgetItem(QIcon(pm), str(n))
            self.tbl.setItem(r, 0, it)
            self.tbl.setItem(r, 1, QTableWidgetItem(sizes[r]))
            self.tbl.setItem(r, 2, QTableWidgetItem(str(len(tr))))
            self.tbl.setItem(r, 3, QTableWidgetItem(notes[r] if r < len(notes) else ""))
        self._row_sizes = sizes
        self._set_canvas_rows(getattr(self, '_canvas_rows', None))
        planned = self.plan_on()
        other = bool(self.plan and self.plan.get('pieces')) and not planned and bool(self.ents)
        self.lbl_pieces.setText("%d piece%s%s." % (len(parts), "" if len(parts) == 1 else "s",
                                                   " (your plan)" if planned else
                                                   " - your plan is for another object, so it isn't used here"
                                                   if other else ""))
        if planned and not parts:
            done = bool((self.plan or {}).get('printed'))
            self.lbl_pieces.setText("<b>0 pieces left in your plan - %s.</b> Click <b>Start again</b> to bring "
                                    "everything back, or Plan the pieces... to choose what goes next."
                                    % ("they're all marked as printed or left out" if done else
                                       "they're all left out"))
        try:
            self.lbl_exp_plan.setText(self.plan_words())
        except Exception:
            pass

    def _set_canvas_rows(self, rows):
        """Which row of the Pieces list each piece in the preview is. On the bed the pieces are packed
        (biggest first) and shared over beds, so the preview's order isn't the list's."""
        n = len(getattr(self.canvas, 'parts', None) or [])
        if rows is not None:
            rows = list(rows)
            if len(rows) != n:
                rows = None
        self._canvas_rows = rows
        sz = getattr(self, '_row_sizes', None) or {}
        self.canvas.piece_sizes = {ci: sz.get(r, "") for ci, r in enumerate(rows) if r is not None} \
            if rows else {}

    def _select_row_quietly(self, r):
        try:
            self.tbl.blockSignals(True)
            if r is None:
                self.tbl.clearSelection()
            else:
                self.tbl.selectRow(r)
                it = self.tbl.item(r, 0)
                if it is not None:
                    self.tbl.scrollToItem(it)
        finally:
            self.tbl.blockSignals(False)

    def piece_row_picked(self, *_):
        sel = sorted({ix.row() for ix in self.tbl.selectionModel().selectedRows()}) \
            if self.tbl.selectionModel() else []
        if not sel:
            return
        r = sel[0]
        rows = getattr(self, '_canvas_rows', None)
        if rows is not None and r not in rows:
            # on another bed: show that bed
            beds = getattr(self, '_view_beds', None)
            k = next((j for j, b in enumerate(beds or []) if r in b), None)
            if k is not None and not getattr(self, '_gathered_on', False):
                self._plan_view = k
                self.refresh_preview()
                self._select_row_quietly(r)
                rows = getattr(self, '_canvas_rows', None)
        if rows is None:
            return
        self.canvas.picked = rows.index(r) if r in rows else None
        self.canvas.update()

    def piece_picked(self, i):
        if self._on_easy_beds():
            self.canvas.picked = i
            self.canvas.update()
            return
        if getattr(self, '_easy_index', -1) == self.tabs.currentIndex():
            self.easy_pick(i)
            return
        if getattr(self, '_pn_index', -1) == self.tabs.currentIndex():
            ps = self.canvas.parts
            self._pn_pick = ps[i] if i is not None and 0 <= i < len(ps) else None
            if self._pn_pick is not None:
                at_ = self.pn_where(i)
                if at_:
                    self.pn_list.setCurrentRow(at_[0])
                self.report("Picked '%s'. Press Duplicate for an extra one of just that piece%s." % (
                    self._pn_pick[0].replace("NEW: ", ""), ", or Take off (or Delete) to remove it" if at_ else ""))
            self._pn_at = self.pn_where(i) if self._pn_pick is not None else None
            return
        rows = getattr(self, '_canvas_rows', None)
        r = rows[i] if (i is not None and rows and 0 <= i < len(rows)) else None
        self._select_row_quietly(r)

    # ------------------------------------------------------------------ preview
    def refresh_preview(self):
        self._bed_now = None
        self.kits_on()
        if getattr(self, '_easy_index', -1) == self.tabs.currentIndex():
            try:
                self.easy_preview()
            except Exception as e:
                self.canvas.set_parts([], None)
                self.report("Couldn't draw the pieces: %s" % e, bad=True)
            self.update_info()
            return
        if getattr(self, '_pn_index', -1) == self.tabs.currentIndex():
            try:
                self.preview_print_next()
            except Exception as e:
                self.canvas.set_parts([], None)
                self.report("Couldn't draw the bed: %s" % e, bad=True)
            self._set_canvas_rows(None)
            self.update_info()
            return
        if getattr(self, '_gathered_on', False):
            self.preview_gathered()
            self._canvas_rows = None
            if self.ents:
                try:
                    self.fill_piece_table(self.raw_parts())
                except Exception:
                    pass
            self.update_info()
            return
        if not self.ents:
            self._bed_note = []
            self.bed_nav([], 0)
            self.canvas.set_parts([], None)
            self._shown = None
            self._canvas_rows = None
            self.fill_piece_table([])
            return
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import Qt
        QApplication.setOverrideCursor(Qt.WaitCursor)
        self._view_beds = None
        try:
            raw = self.raw_parts()
            self.fill_piece_table(raw)
            groups = self.planned_slicers() if self.cb_preview.currentData() == 'bed' else None
            if groups:
                self.preview_planned_bed(groups)
                self._set_canvas_rows(getattr(self, '_shown_rows', None))
            elif self.cb_preview.currentData() == 'bed':
                self.bed_nav([], 0)
                self._bed_note = []
                self._plan_nbeds, self._plan_bed = 1, 0
                parts, _notes, _w = self.make_parts({'use_scale': True, 'layout': 'bed', 'apply_fixes': False,
                                                    'per_piece': True})
                beds = self._bed_split
                rows = getattr(self, '_part_rows', None)
                if beds and len(beds) > 1:
                    # too much for one bed: 'Next bed' shows each one
                    k = getattr(self, '_plan_view', 0) % len(beds)
                    parts = beds[k]
                    self._bed_now = dict(self._bed_ids, k=k) if getattr(self, '_bed_ids', None) else None
                    br = getattr(self, '_bed_rows', None)
                    rows = br[k] if br and k < len(br) else None
                    self._view_beds = br
                    self.bed_nav(["Bed %d of %d" % (j + 1, len(beds)) for j in range(len(beds))], k)
                    s = tris_size([t for _n, _c, tr in parts for t in tr])
                    self._bed_note = ["Bed %d of %d" % (k + 1, len(beds)),
                        "%d piece%s, %s mm" % (len(parts), "" if len(parts) == 1 else "s",
                                               " x ".join(_fmt_mm(v) for v in s))]
                bed = (self.bed[0].value(), self.bed[1].value()) if self.cb_bed.isChecked() else None
                if bed is None and parts:
                    s = tris_size([t for _n, _c, tr in parts for t in tr])
                    bed = (s[0] * 1.15 + 10, s[1] * 1.15 + 10)
                self.canvas.empty_text = "Nothing to show"
                self.canvas.set_parts(parts, bed, None)
                self._shown = None
                self._set_canvas_rows(rows)
            else:
                self.bed_nav([], 0)
                self._bed_note = []
                shown = (id(raw), len(self._marks), 'model')
                if getattr(self, '_shown', None) != shown:
                    self.canvas.set_parts(raw, None, self._marks)
                    self._shown = shown
                self._set_canvas_rows(range(len(raw)))
        except Exception as e:
            self._canvas_rows = None
            self.canvas.set_parts([], None)
            self.report("Couldn't draw the preview: %s" % e, bad=True)
        finally:
            QApplication.restoreOverrideCursor()
        self.update_info()

    # ------------------------------------------------------------------ making the pieces
    def repair_opts(self):
        return {'fix_clean': self.cb_fclean.isChecked(), 'fix_cracks': self.cb_fcracks.isChecked(),
                'fix_holes': self.cb_fholes.isChecked(), 'hole_edges': self.sp_hole.value(),
                'fix_winding': self.cb_fwind.isChecked()}

    def make_parts(self, o):
        """The pieces in mm ready for a file: scaled, repaired, laid out. Returns (parts, notes,
        anything worth a warning)."""
        notes, warn = [], False
        self._bed_split = None          # set by lay_on_bed when it takes more than one bed
        self._bed_rows = None           # ...and which Pieces-list rows are on each of those beds
        rows = None                     # the Pieces-list row of each piece
        if o.get('parts') is not None:
            # ready-made pieces (in mm, already scaled and mended) - the objects gathered on one bed
            parts = list(o['parts'])
        else:
            raw = self.raw_parts()
            pcs = self.raw_piece_names()
            k = self.unit_mm()
            f = self.factors() if o.get('use_scale', True) else (1.0, 1.0, 1.0)
            only = o.get('only')
            close = set((self.plan or {}).get('close', [])) if self.plan and self.plan.get('pieces') else set()
            parts = []
            rows = []
            flats = []
            for i, (n, c, tr) in enumerate(raw):
                if only is not None and i not in only:
                    continue
                rows.append(i)
                raw_tr = tr
                tr = scale_tris(tr, (k * f[0], k * f[1], k * f[2]))
                if o.get('layout', 'keep') == 'bed' and self.cb_flat.isChecked():
                    tr, bent = unbend(tr)
                    if bent:
                        flats.append(n)
                if pcs[i] is not None and pcs[i] in close:
                    tr, filled, left = close_all_holes(tr)
                    if filled or left:
                        notes.append("%s: closed %d hole%s%s." % (
                            n, filled, "" if filled == 1 else "s",
                            (" (%d couldn't be - edges shared by more than two faces)" % left) if left else ""))
                parts.append((n, c, same_way_up(raw_tr, tr)))
            if flats:
                notes.append("Printed flat, to bend to fit: %s%s." % (
                    ", ".join(flats[:6]), " and %d more" % (len(flats) - 6) if len(flats) > 6 else ""))
            if not o.get('per_piece', True) and len(parts) > 1 and o.get('layout', 'keep') != 'bed':
                # all as one, where they are (on the bed they're laid out first, then joined - below)
                parts = [(o.get('name') or self.name(), parts[0][1], [t for _n, _c, tr in parts for t in tr])]
                rows = None
        if o.get('apply_fixes') and o.get('parts') is None:
            tot = {}
            fixed = []
            for n, c, tr in parts:
                was = tr
                tr, cnt = repair_part(tr, self.repair_opts())
                tr = same_way_up(was, tr)
                for kk, vv in cnt.items():
                    tot[kk] = tot.get(kk, 0) + vv
                fixed.append((n, c, tr))
            parts = fixed
            notes += repair_lines(tot)
        if o.get('thin') and self.cb_thin.isChecked():
            nz = self.sp_nozzle.value()
            resin = self.cb_kind.currentData() == 'resin'
            if resin and nz >= 0.25:
                nz = 0.05            # a resin printer saved with an FDM nozzle size: check against resin detail
            what = "the %.2f mm smallest detail this resin printer does" % nz if resin else "the %.2f mm nozzle" % nz
            for n, c, tr in parts:
                try:
                    th, share = thin_walls(tr, nz)
                except Exception:
                    continue
                if th is not None and share > 0.005:
                    warn = True
                    notes.append("%s: %d%% of it is thinner than %s (about %.2f mm thick)." % (
                        n, int(round(share * 100)) or 1, what, th))
        if rows is not None and len(rows) == len(parts):
            rows = [r for r, p in zip(rows, parts) if p[2]]
        else:
            rows = None
        parts = [p for p in parts if p[2]]
        self._part_rows = rows
        lay = o.get('layout', 'keep')
        if lay == 'bed':
            parts = self.lay_on_bed(parts, flat=self.cb_flat.isChecked() and o.get('parts') is None)
            if self._bed_split and not o.get('per_piece', True):
                # one file holding each bed's pieces (resin STL)
                nb = len(self._bed_split)
                self._bed_rows = None
                self._part_rows = None
                self._bed_split = [[("%s - bed %d of %d" % (o.get('name') or self.name(), k + 1, nb), b[0][1],
                                     [t for _n, _c, tr in b for t in tr])] for k, b in enumerate(self._bed_split)]
                parts = [p for b in self._bed_split for p in b]
            elif not o.get('per_piece', True) and len(parts) > 1:
                # one file holding them all (resin STL): laid out side by side on the plate first
                parts = [(o.get('name') or self.name(), parts[0][1], [t for _n, _c, tr in parts for t in tr])]
                self._part_rows = None
        elif lay == 'centre' and parts:
            allt = stand_centred([t for _n, _c, tr in parts for t in tr])
            i = 0
            out = []
            for n, c, tr in parts:
                out.append((n, c, allt[i:i + len(tr)]))
                i += len(tr)
            parts = out
        return [p for p in parts if p[2]], notes, warn

    def lay_on_bed(self, parts, flat=True):
        """Pieces (mm) laid flat if asked, side by side in the middle of the bed."""
        if flat:
            parts = [(n, c, lay_piece(tr)) for n, c, tr in parts]
        if len(parts) > 1:
            bw = self.bed[0].value() if self.cb_bed.isChecked() else 0.0
            bd = self.bed[1].value() if self.cb_bed.isChecked() else 0.0
            if bw > 0 and bd > 0:
                bw, bd = self.usable(bw, bd)        # keep clear of the edge (room for a brim)
            placed, _size = lay_out_packed([(n, tr) for n, _c, tr in parts], bw, bd,
                                           max(0.2, self.sp_gap.value()))
            self._bed_ids = None
            if bw > 0 and bd > 0 and (_size[0] > bw + 1e-6 or _size[1] > bd + 1e-6 or BED_MOVES.get(tuple(p[0] for p in parts))):
                # too much for one bed: as many beds as it needs, each its own file in the slicer
                beds = split_beds([(n, tr) for n, _c, tr in parts], bw, bd, max(0.2, self.sp_gap.value()),
                                  0.0 if self.edge_gap() > 0 else None)
                if len(beds) > 1:
                    self._bed_ids = dict(parts=[(n, tr) for n, _c, tr in parts], beds=[[i for i, _t in b] for b in beds], w=bw, d=bd,
                                         gap=max(0.2, self.sp_gap.value()), margin=0.0 if self.edge_gap() > 0 else None)
                    self._bed_split = [[(parts[i][0], parts[i][1], tr) for i, tr in b] for b in beds]
                    pr = getattr(self, '_part_rows', None)
                    self._bed_rows = [[pr[i] for i, _tr in b] for b in beds] \
                        if pr is not None and len(pr) == len(parts) else None
                    if pr is not None:
                        self._part_rows = [r for b in (self._bed_rows or []) for r in b] or None
                    return [p for b in self._bed_split for p in b]
            parts = [(n, c, tr) for (n, tr), (_n, c, _t) in zip(placed, parts)]
        elif parts:
            parts = [(parts[0][0], parts[0][1], stand_centred(parts[0][2]))]
        return parts

    # ------------------------------------------------------------------ the window itself
    def page_shown(self, i):
        for page, bs in self.page_buttons.items():
            for b in bs:
                b.setVisible(page == i)
        easy = i == getattr(self, '_easy_index', -1)
        if easy or getattr(self, '_was_easy', False):
            self._shown = None
            self._pv_timer.start(60)
        self._was_easy = easy
        self.vrow_w.setVisible(not easy)

    def toggle_preview(self, on):
        """Shows or hides the preview; the window grows or shrinks by its width."""
        w = self.right.width() if self.right.isVisible() else max(300, int(self.st.get('pv_width', 320)))
        if not on and self.right.isVisible():
            self.st['pv_width'] = self.right.width()
        self.right.setVisible(bool(on))
        if not self.isMaximized():
            self.resize(max(420, self.width() + (w if on else -w)), self.height())
        if on:
            self._shown = None
            self.refresh_preview()
        self._save_timer.start(1200)

    def toggle_big(self, *_):
        if self.isMaximized():
            self.showNormal()
            self.b_big.setText("Bigger")
        else:
            self.showMaximized()
            self.b_big.setText("Smaller")

    def print_opts(self):
        resin = self.cb_kind.currentData() == 'resin'
        fmt = self.cb_pfmt.currentData() or ('stl' if resin else '3mf')
        # resin slicers want one plain STL in mm, standing in the middle of the plate
        return {'format': fmt, 'file_unit': 'mm', 'y_up': False, 'use_scale': True,
                'layout': 'bed', 'apply_fixes': True, 'per_piece': not (resin and fmt != '3mf')}

    def export_print(self):
        groups = self.planned_slicers() if self.ents else None
        if groups:
            # pieces going to different slicers: one file for each slicer, in a folder you pick
            from PySide6.QtWidgets import QFileDialog
            start = self.st.get('last_folder') or os.path.join(os.path.expanduser("~"), "Downloads")
            d = QFileDialog.getExistingDirectory(self, "Save the print files in", start)
            if not d:
                return
            self.st['last_folder'] = d
            self.send_split(groups, to_path=self.folder_namer(d), open_them=self.cb_open.isChecked())
            return
        self.export(self.print_opts())
        self.warn_resin_3mf()

    def warn_resin_3mf(self):
        if self.cb_kind.currentData() == 'resin' and self.cb_pfmt.currentData() == '3mf':
            self.report(self._last + "\nNote: some resin slicers read 3MF files too small - if it comes in the "
                        "wrong size, set 'Print file' to STL on the 3D print page.", True)

    def print_folder(self):
        d = self.st.get('print_folder') or os.path.join(os.path.expanduser("~"), "Downloads", "3D Scale Studio")
        try:
            os.makedirs(d, exist_ok=True)
        except Exception:
            d = os.path.expanduser("~")
        return d

    def print_path(self, name, ext):
        """A new file name in the print folder (never over an old one)."""
        folder = self.print_folder()
        path = os.path.join(folder, name + ext)
        n = 2
        while os.path.exists(path):
            path = os.path.join(folder, "%s (%d)%s" % (name, n, ext))
            n += 1
        return path

    # ---- every slicer you have, and the printer each belongs to
    def slicer_targets(self):
        """[(label, slicer program, your printer it's on - None: the 3D print page as it is now)]:
        this printer's slicers first, then your other printers' slicers."""
        out, seen = [], set()
        cur, _i = self.picked_printer()

        def add(path, p, where):
            path = str(path or "").strip()
            if not path or os.path.normcase(path) in seen:
                return
            seen.add(os.path.normcase(path))
            nm = os.path.splitext(os.path.basename(path))[0] or path
            out.append(("%s  (%s)" % (nm, where), path, p))
        for path in self.slicers():
            add(path, None, (cur.get('name') if cur else "this printer"))
        for p in self.printers():
            if cur is not None and p.get('name') == cur.get('name'):
                continue
            for path in list(p.get('slicers') or []) + [p.get('slicer', '')]:
                add(path, p, p.get('name', '?'))
        return out

    def printer_of_slicer(self, path):
        """The printer whose settings (bed, resin or FDM, file type) suit this slicer: the 3D print
        page as it is (None) if the slicer's on its list, else your first printer that has it."""
        for _lab, p_, pr in self.slicer_targets():
            if os.path.normcase(p_) == os.path.normcase(path):
                return pr
        return None

    def run_as_printer(self, printer, slicer, fn):
        """Runs fn() with the 3D print page set up as that printer (bed, kind, nozzle, file type,
        gap) and that slicer showing, then puts the page back just as it was."""
        if printer is None:
            keep = self.ed_slicer.text()
            self._busy = True
            try:
                self.ed_slicer.setText(slicer)
            finally:
                self._busy = False
            try:
                return fn()
            finally:
                self._busy = True
                try:
                    self.ed_slicer.setText(keep)
                finally:
                    self._busy = False
        was = self.printer_now("")
        self._busy = True
        try:
            for s_, val in zip(self.bed, printer.get('bed', was['bed'])):
                s_.setValue(float(val))
            self.cb_kind.setCurrentIndex(max(0, self.cb_kind.findData(printer.get('kind', 'fdm'))))
            self.sp_nozzle.setValue(float(printer.get('nozzle', was['nozzle'])))
            self.cb_thin.setChecked(bool(printer.get('warn_thin', was['warn_thin'])))
            self.cb_pfmt.setCurrentIndex(max(0, self.cb_pfmt.findData(printer.get('format', '3mf'))))
            if printer.get('gap'):
                self.sp_gap.setValue(float(printer['gap']))
            self.ed_slicer.setText(slicer)
        finally:
            self._busy = False
        try:
            return fn()
        finally:
            self._busy = True
            try:
                for s_, val in zip(self.bed, was['bed']):
                    s_.setValue(float(val))
                self.cb_kind.setCurrentIndex(max(0, self.cb_kind.findData(was['kind'])))
                self.sp_nozzle.setValue(float(was['nozzle']))
                self.cb_thin.setChecked(bool(was['warn_thin']))
                self.cb_pfmt.setCurrentIndex(max(0, self.cb_pfmt.findData(was['format'])))
                self.sp_gap.setValue(float(was['gap']))
                self.set_slicers(was['slicers'], was['slicer'])
            finally:
                self._busy = False
            self.save_now()

    # ---- printers the pieces print on (each with its own slicer and bed)
    def printer_targets(self):
        """[(key, label, slicer, printer or None)]: the printer on the 3D print page first (key "" -
        its settings as they are now), then your other saved printers."""
        cur, _i = self.picked_printer()
        sl_now = self.ed_slicer.text().strip()
        nm_now = os.path.splitext(os.path.basename(sl_now))[0] if sl_now else "usual program"
        out = [("", "%s - %s" % (cur.get('name') if cur else "This printer (3D print page)", nm_now), sl_now, None)]
        for p in self.printers():
            if cur is not None and p.get('name') == cur.get('name'):
                continue
            path = str(p.get('slicer') or (list(p.get('slicers') or []) + [""])[0] or "").strip()
            nm = os.path.splitext(os.path.basename(path))[0] if path else "usual program"
            out.append((p.get('name', '?'), "%s - %s" % (p.get('name', '?'), nm), path, p))
        return out

    def norm_target(self, key):
        """"" for the printer on the 3D print page (by name too), else the saved printer's name."""
        cur, _i = self.picked_printer()
        if not key or (cur is not None and key == cur.get('name')):
            return ""
        if not any(p.get('name') == key for p in self.printers()):
            return ""                       # a printer that's been deleted: the one on the page
        return key

    def target(self, key):
        """(slicer, printer or None) for a printer key."""
        key = self.norm_target(key)
        for k, _lab, path, pr in self.printer_targets():
            if k == key:
                return path, pr
        return self.ed_slicer.text().strip(), None

    def target_name(self, key):
        key = self.norm_target(key)
        for k, lab, _path, _pr in self.printer_targets():
            if k == key:
                return lab
        return key

    def planned_slicers(self):
        """With a plan that puts pieces on different printers: [(slicer, [part numbers], printer
        or None)] in the order they come (pieces with no printer go on the 3D print page's). Else None."""
        if not (self.plan and self.plan.get('pieces') is not None and self.plan.get('printer')) or \
                not self.plan_on():
            return None
        own = self.plan.get('printer') or {}
        pcs = self.raw_piece_names()
        groups, order = {}, []
        for i, pc in enumerate(pcs):
            k = self.norm_target(own.get(pc or "", "") if pc is not None else "")
            if k not in groups:
                path, pr = self.target(k)
                groups[k] = (path, [], pr)
                order.append(k)
            groups[k][1].append(i)
        if order == [""]:
            return None
        return [groups[k] for k in order]

    def plan_words(self):
        """Where the pieces go, in words (for the Export page)."""
        if not self.ents:
            return "Select the object first."
        raw = self.raw_parts()
        groups = self.planned_slicers()
        if not groups:
            return ("%d piece%s, all on %s. To print some pieces on another printer, use 'Plan the pieces...' "
                    "and the 'Print on' buttons." % (len(raw), "" if len(raw) == 1 else "s", self.target_name("")))
        return "; ".join("%d piece%s \u2192 %s" % (len(idx), "" if len(idx) == 1 else "s",
                                                    (pr.get('name') if pr else self.target_name("").split(" - ")[0]))
                         for p_, idx, pr in groups) + "."

    def ask_folder(self, title="Save the print files in"):
        """A folder picked in a box (remembered for next time), or "" if you cancel."""
        from PySide6.QtWidgets import QFileDialog
        start = self.st.get('last_folder') or os.path.join(os.path.expanduser("~"), "Downloads")
        d = QFileDialog.getExistingDirectory(self, title, start)
        if d:
            self.st['last_folder'] = d
        return d or ""

    def folder_namer(self, d):
        def where(name, ext):
            path = os.path.join(d, name + ext)
            n = 2
            while os.path.exists(path):
                path = os.path.join(d, "%s (%d)%s" % (name, n, ext))
                n += 1
            return path
        return where

    def export_by_slicer(self):
        """Export page: the planned pieces, one file per slicer, in the file type picked there."""
        if not self.ents:
            self.report("Select the object (a group, or its faces) first.", bad=True)
            return False
        raw = self.raw_parts()
        groups = self.planned_slicers() or [(self.ed_slicer.text().strip(), list(range(len(raw))), None)]
        from PySide6.QtWidgets import QFileDialog
        start = self.st.get('last_folder') or os.path.join(os.path.expanduser("~"), "Downloads")
        d = QFileDialog.getExistingDirectory(self, "Save the files in", start)
        if not d:
            return False
        self.st['last_folder'] = d
        printing = self.cb_fmt.currentData() in ('3mf', 'stl', 'stla')
        return self.send_split(groups, to_path=self.folder_namer(d),
                               open_them=printing and self.cb_exp_send.isChecked(), use_export=True)

    def for_slicer(self, o, path, pr):
        """Settings for a file a slicer opens: always millimetres, Z up (slicers read numbers as mm -
        a file in metres or inches comes in tiny). Resin slicers (Chitubox, Lychee, Photon
        Workshop...) read 3MF too small, so they get STL."""
        o = dict(o)
        if o.get('format') not in ('3mf', 'stl', 'stla'):
            return o
        o['file_unit'] = 'mm'
        o['y_up'] = False
        nm = os.path.basename(str(path or "")).lower()
        resin = (pr.get('kind') == 'resin') if pr else (self.cb_kind.currentData() == 'resin')
        if any(w in nm for w in RESIN_SLICERS):
            resin = True
        if resin and o.get('format') == '3mf':
            o['format'] = 'stl'
            o['per_piece'] = False             # one STL holding the pieces, laid out on the plate
        return o

    def send_split(self, groups, to_path=None, open_them=True, use_export=False, only_bed=None):
        """Each slicer gets its own pieces, laid out on its own printer's bed, in one go: one
        window per slicer, not one per piece."""
        lines, bad, sent = [], False, 0
        base = "".join(ch for ch in self.name() if ch not in '\\/:*?"<>|').strip() or "model"
        base += " " + self.describe().replace(":", "-").replace("%", "pc").replace(" ", "")
        for path, idx, pr in groups:
            nm = (os.path.splitext(os.path.basename(path))[0] if path else "") or "usual program"

            def one(path=path, idx=idx, nm=nm):
                o_ = dict(self.export_opts() if use_export else self.print_opts(), only=set(idx),
                          name="%s - %s" % (base, nm))
                if only_bed is not None:
                    o_['only_bed'] = only_bed
                ok = self.export(self.for_slicer(o_, path, pr),
                                 to_path=to_path or self.print_path, open_it=False)
                return ok, self._last, list(getattr(self, '_last_files', []) or [])
            ok, text, files = self.run_as_printer(pr, path, one)
            if not ok:
                bad = True
                lines.append("%s: %s" % (nm, text))
                continue
            sent += 1
            note = self.open_beds(files, path) if open_them else ("Saved: " + ", ".join(
                os.path.basename(x) for x in files))
            lines.append("%s: %d piece%s%s. %s" % (nm, len(idx), "" if len(idx) == 1 else "s",
                                                  (" (on %s's bed)" % pr.get('name')) if pr else "", note))
        head = ("Sent to %d slicer%s - each slicer gets its own pieces:" if open_them else
                "Saved a file for each of %d slicer%s - each with its own pieces:") % (
            sent, "" if sent == 1 else "s")
        self.report(head + "\n" + "\n".join(lines) + "\nYour model in the work area is just as it was.", bad)
        if sent and self.cb_preview.currentData() != 'bed':
            self.cb_preview.setCurrentIndex(self.cb_preview.findData('bed'))
        return sent > 0

    def sending_note(self, text):
        self.lbl_report.setStyleSheet("color: #b35900;")
        self.lbl_report.setText(text)
        self.lbl_report.setVisible(True)

    @timed('b_sendall')
    def send_to_slicer(self, save_as=False):
        """Saves the object at its new size as a print file (no save box) and opens it in this
        printer's slicer. The model in the work area is left exactly as it is. With a plan that
        sends pieces to different slicers, each slicer gets its own pieces."""
        live = self.selection()
        if not live:
            self.report("Select the object (a group, or its faces) first.", bad=True)
            return False
        # always read it afresh: it may have been grouped or changed since it was last read
        self._waiting = False
        self.watch_selection(force=True)
        groups = self.planned_slicers()
        if groups:
            to = None
            if save_as:
                d = self.ask_folder()
                if not d:
                    return False
                to = self.folder_namer(d)
            return self.send_split(groups, to_path=to)
        where = None if save_as else self.print_path       # None: a save box
        ok = self.export(self.for_slicer(self.print_opts(), self.ed_slicer.text().strip(), None),
                         to_path=where, open_it=True)
        if ok:
            self.warn_resin_3mf()
        if ok and self.cb_preview.currentData() != 'bed':
            self.cb_preview.setCurrentIndex(self.cb_preview.findData('bed'))   # show what went to the slicer
        return ok

    @timed('b_sendone')
    def send_this_bed(self, *_):
        """'Send this bed only' under the preview: when the pieces take more than one bed, saves just
        the bed shown and opens it in the slicer - one bed at a time."""
        live = self.selection()
        if not live:
            self.report("Select the object (a group, or its faces) first.", bad=True)
            return False
        self._waiting = False
        self.watch_selection(force=True)
        groups = self.planned_slicers()
        if groups:
            # 1.34: with a plan for more than one printer too - just the printer (and bed) in the preview
            g = groups[getattr(self, '_plan_view', 0) % len(groups)]
            nb = getattr(self, '_plan_nbeds', 1)
            k = (getattr(self, '_plan_bed', 0) % nb) if nb > 1 else None
            ok = self.send_split([g], only_bed=k)
            if ok:
                who = g[2].get('name') if g[2] else self.target_name("").split(" - ")[0]
                self.report("Sent %s for %s to the slicer. 'Next' shows the next one, then press 'Send this bed' "
                            "again.\nYour model in the work area is just as it was."
                            % ("bed %d of %d" % (k + 1, nb) if k is not None else "the bed", who))
            return ok
        o = self.for_slicer(self.print_opts(), self.ed_slicer.text().strip(), None)
        o['only_bed'] = getattr(self, '_plan_view', 0)
        ok = self.export(o, to_path=self.print_path, open_it=True)
        if ok:
            self.warn_resin_3mf()
        return ok

    def browse_print_folder(self, *_):
        from PySide6.QtWidgets import QFileDialog
        d = QFileDialog.getExistingDirectory(self, "Save print files in", self.print_folder())
        if d:
            self.st['print_folder'] = d
            self.lbl_pfolder.setText(d)
            self.save_now()

    # ------------------------------------------------------------------ scaling in the work area
    def scale_model(self, how):
        # always what's selected NOW in the work area (never one already done by Scale + next)
        live = self.selection()
        if not live:
            self.report("Select the object (a group, or its faces) first.", bad=True)
            return False
        # always read it afresh: it may have been grouped or changed since it was last read
        self._waiting = False
        self.watch_selection(force=True)
        f = self.factors()
        if any(x <= 0 for x in f):
            self.report("The new size can't be nothing - type a size above 0.", bad=True)
            return False
        res = self.tool.scale_selection(self.viewport, self.ents, f, self.cb_pivot.currentData(), how,
                                        self.describe(), beside=self.cb_beside.isChecked())
        text, bad = res
        self.report(text, bad)
        self._sel_key = None
        self.watch_selection(force=True)
        return not bad

    def scale_and_next(self, how=None, force=False):
        """Scales what's selected, then clears the selection ready for the next object. The
        preview keeps showing the one just scaled until you select the next. how: 'bed' etc. (else
        what 'Scale + next' is set to); force: even if it's the one just done."""
        live = self.selection()
        if not live:
            self.report("Select the object in the work area first, then press Scale + next.", bad=True)
            return
        if not force and self._waiting and tuple(id(e) for e in live) == self._done_key:
            self.report("That one's done - select the next object in the work area, then press Scale + next.",
                        bad=True)
            return
        how = how or self.cb_next.currentData()
        if how == 'bed':
            ok = self.add_to_bed()
        else:
            ok = self.send_to_slicer() if how == 'slicer' else self.scale_model(how)
        if not ok:
            return
        name = self.name()
        self._done += 1
        self._done_key = self._sel_key
        self.tool.clear_selection(self.viewport)
        try:
            self._sel_key = tuple(id(e) for e in self.selection())
        except Exception:
            self._sel_key = ()
        self._waiting = True
        self._sel_text = "Done: %s, now %s. Select the next object." % (name, fmt_size(self.size_mm(), self.show_unit()))
        self.update_info()
        if how == 'bed':
            n_ = len(self._bed)
            self.lbl_count.setText("On the bed: %d object%s. Select the next one and press Scale + next - or "
                                   "'Send the bed to slicer' when they're all on." % (n_, "" if n_ == 1 else "s"))
            self.report("Put '%s' on the bed at %s (%d on it) - its pieces: %s. Select the next object, then press "
                        "Scale + next again - or 'Send the bed to slicer'." % (
                            name, self.describe(), n_, getattr(self, '_bed_split', "")))
            return
        self.lbl_count.setText("Done: %d object%s this time. Select the next one and press Scale + next." % (
            self._done, "" if self._done == 1 else "s"))
        self.report("Scaled '%s' to %s (%d done). Select the next object, then press Scale + next again." % (
            name, self.describe(), self._done))

    # ---- one bed for many objects (Scale + next)
    def bed_buttons(self):
        n = len(self._bed)
        set_button(self.b_sendbed, "Send the bed to slicer (%d)" % n if n else "Send the bed to slicer")
        set_button(self.b_sendbed, on=n > 0)
        self.b_emptybed.setEnabled(n > 0)
        try:
            self.update_info()
        except Exception:
            pass
        try:
            self.b_takeoff.setEnabled(n > 0)
            t = StudioDialog._taken
            self.b_putback.setEnabled(bool(t))
            if t:
                last = t[-1][1]
                self.b_putback.setText("Put back %s \u21b6" % (
                    ("'%s'" % last[0]) if t[-1][0] is not None else "all %d" % len(last)))
            else:
                self.b_putback.setText("Put back \u21b6")
            self.b_seebed.setEnabled(n > 0)
            if getattr(self, '_gathered_on', False):
                self._pv_timer.start(200)
        except Exception:
            pass
        try:
            self.pn_refresh_list()
            if getattr(self, '_pn_index', -1) == self.tabs.currentIndex():
                self._pn_cache = None
                self._pv_timer.start(30)
        except Exception:
            pass

    def add_to_bed(self, top=None, name=None):
        """Scales what's selected (mended, as it will print) and keeps it for the one bed. The
        model in the work area isn't changed. With a plan that sends pieces to different slicers,
        each piece remembers its slicer: the bed is sent as one bed per slicer."""
        live = self.selection()
        if not live:
            self.report("Select the object (a group, or its faces) first.", bad=True)
            return False
        # always read it afresh: it may have been grouped or changed since it was last read
        self._waiting = False
        if top is None:
            self.watch_selection(force=True)
        else:
            self._only_top = top           # just one of the objects selected (from the plan window)
            self._raw = None
        try:
            o = dict(self.print_opts(), layout='keep', per_piece=True)
            groups = self.planned_slicers()
            parts, dests = [], []
            if groups:
                for path, idx, pr in groups:
                    p_, _n, _w = self.make_parts(dict(o, only=set(idx)))
                    parts += p_
                    dests += [pr.get('name') if pr else self.norm_target("")] * len(p_)
            else:
                parts, _n, _w = self.make_parts(o)
                dests = [""] * len(parts)          # "": the printer on the 3D print page when it's sent
        except Exception as e:
            self.report("Couldn't put it on the bed: %s" % e, bad=True)
            return False
        finally:
            if top is not None:
                self._only_top = None
                self._raw = None
        if not parts:
            self.report("There's nothing to put on the bed - select the object (a group, or its faces).", bad=True)
            return False
        raw = parts
        if self.cb_flat.isChecked():
            parts = [(n, c, lay_piece(tr)) for n, c, tr in parts]
        # 1.13: kept as they were too, so a printer that keeps each object whole (resin) can lay the
        # whole object flat as one - laying each piece flat on its own moves them apart
        StudioDialog._flat_raw[id(parts)] = (parts, raw)
        self._bed.append((name or self.name(), self.describe(), parts, dests))
        self._bed_view = 0
        self._bed_split = self.split_words(dests)
        self.bed_buttons()
        return True

    def split_words(self, dests):
        """'12 pieces on Ender 3 V3 SE, 3 on Mars 2 Pro' - which printer's bed the pieces went on."""
        cnt, order = {}, []
        for d in dests:
            k = self.norm_target(d)
            if k not in cnt:
                order.append(k)
            cnt[k] = cnt.get(k, 0) + 1
        return ", ".join("%d on %s" % (cnt[k], self.target_name(k).split(" - ")[0]) for k in order)

    def take_off_menu(self, button=None):
        """A menu of the objects on the bed: pick one to take it off."""
        from PySide6.QtWidgets import QMenu
        if not self._bed:
            return
        m = QMenu(self)
        last = m.addAction("The last one added (%s)" % self._bed[-1][0])
        last.triggered.connect(lambda _=False: self.take_off(len(self._bed) - 1))
        m.addSeparator()
        for i, (name, sc, parts, _d) in enumerate(self._bed):
            sz = self.object_size(parts, _d)
            act = m.addAction("%d. %s - %s, %s mm" % (i + 1, name, sc, " x ".join(_fmt_mm(v) for v in sz)))
            act.triggered.connect(lambda _=False, i=i: self.take_off(i))
        try:
            m.exec(button.mapToGlobal(button.rect().bottomLeft()))
        except Exception:
            m.exec()

    def take_off(self, i):
        if not (0 <= i < len(self._bed)):
            return
        item = self._bed.pop(i)
        name = item[0]
        StudioDialog._taken.append((i, item))
        del StudioDialog._taken[:-20]
        self._done = max(0, self._done - 1)
        self._waiting = False              # so the same object can be put back on
        self._bed_view = 0
        self.bed_buttons()
        n = len(self._bed)
        self.lbl_count.setText("On the bed: %d object%s." % (n, "" if n == 1 else "s") if n else "")
        self.report("Took '%s' off the bed (%d left on it). Wrong one? Press 'Put back'." % (name, n))

    def put_back(self, *_):
        """Undoes the last 'Take one off' (or 'Empty the bed')."""
        t = StudioDialog._taken
        if not t:
            self.report("Nothing to put back.")
            return
        place, item = t.pop()
        if isinstance(place, tuple):                        # one piece of an object: back where it was in it
            at_ = next((i for i, b in enumerate(self._bed) if b is place[2]), None)
            if at_ is None:
                self._bed.append(place[1])
            else:
                self._bed[at_] = place[1]
            self._bed_view = 0
            self.bed_buttons()
            self.report("Put '%s' back." % item[0])
            self.refresh_preview()
            return
        if place is None:                      # a whole bed emptied: all of it back
            self._bed.extend(item)
            what = "all %d object%s" % (len(item), "" if len(item) == 1 else "s")
        else:
            self._bed.insert(min(place, len(self._bed)), item)
            what = "'%s'" % item[0]
        self._bed_view = 0
        self.bed_buttons()
        n = len(self._bed)
        self.lbl_count.setText("On the bed: %d object%s." % (n, "" if n == 1 else "s"))
        self.report("Put %s back on the bed (%d on it now)." % (what, n))

    def start_again(self, *_):
        """Empties the gathered bed and forgets the plan: back to a clean start."""
        n = len(self._bed)
        if n:
            StudioDialog._taken.append((None, list(self._bed)))
        del self._bed[:]
        self._bed_view = self._plan_view = 0
        self._done = 0
        self._waiting = False
        self._bed_note = []
        self.bed_buttons()
        try:
            self.lbl_count.setText("")
        except Exception:
            pass
        self._forgot = True
        keep_plan(getattr(self, '_plan_sig', None), None)
        self.plan = None
        StudioDialog._plan = None
        self._raw = None
        if self.cb_preview.currentData() != 'model':
            self.cb_preview.setCurrentIndex(self.cb_preview.findData('model'))
        self.changed()
        self.refresh_preview()
        back = ""
        if self.st.get('before_fit'):
            self.set_scale_state(self.st['before_fit'])
            self.st['before_fit'] = None
            self.fit_buttons()
            back = " The scale is back to %s (from before 'Use the biggest that fits')." % self.describe()
        self.report("Started again: the gathered bed is empty%s and the piece plan is forgotten.%s 'Put back' "
                    "brings the bed back." % ((" (%d object%s taken off)" % (n, "" if n == 1 else "s")) if n else "",
                                              back))

    def empty_bed(self, *_):
        n = len(self._bed)
        if n:
            StudioDialog._taken.append((None, list(self._bed)))
        del self._bed[:]
        self._bed_view = 0
        self.bed_buttons()
        self._done = 0
        self.lbl_count.setText("")
        if n:
            self.report("Emptied the bed (%d object%s taken off). Didn't mean to? Press 'Put back'." % (
                n, "" if n == 1 else "s"))

    # ---- the gathered bed, one bed for each slicer
    def bed_slicers(self, default=None):
        """The printers the gathered pieces go on, in order: keys ("" = the one on the 3D print page)."""
        out = []
        for _n, _sc, _p, dests in self._bed:
            for d in dests:
                k = self.norm_target(d)
                if k not in out:
                    out.append(k)
        return out

    def edge_gap(self):
        """The gap kept clear round the edge of the bed (for a brim) - 0 when not checking the bed."""
        try:
            return max(0.0, self.sp_edge.value()) if self.cb_bed.isChecked() else 0.0
        except Exception:
            return 0.0

    def usable(self, bx, by, bz=None):
        """The part of the bed pieces may go on: the bed less the gap from the edge all round."""
        e = self.edge_gap()
        out = (max(1.0, bx - 2 * e), max(1.0, by - 2 * e))
        return out if bz is None else out + (bz,)

    def printer_settings(self, pr):
        """(bed x, y, z, gap, pieces kept separate) for one of your printers - None: the 3D print page."""
        if pr is None:
            o = self.print_opts()
            return (self.bed[0].value(), self.bed[1].value(), self.bed[2].value(), self.sp_gap.value(),
                    o.get('per_piece', True))
        b = list(pr.get('bed') or [s.value() for s in self.bed]) + [250.0, 250.0, 250.0]
        resin = pr.get('kind') == 'resin'
        fmt = pr.get('format') or ('stl' if resin else '3mf')
        return (float(b[0]), float(b[1]), float(b[2]), float(pr.get('gap') or self.sp_gap.value()),
                not (resin and fmt != '3mf'))

    def bed_items(self, o=None, colour_each=False, dest=None, default=None, per_piece=None):
        """dest: a printer key - only the pieces going on that printer."""
        """The gathered objects as pieces for the file: [(name, colour, tris)] (mm, not laid out).
        colour_each: each object in its own colour (for the preview). dest: only the pieces going
        to that slicer."""
        o = o or self.print_opts()
        keep = o.get('per_piece', True) if per_piece is None else per_piece
        default = self.ed_slicer.text().strip() if default is None else default
        items = []
        for k, (name, _sc, parts, dests) in enumerate(self._bed):
            whole = parts
            if dest is not None:
                want = self.norm_target(dest)
                parts = [p for p, d in zip(parts, dests) if self.norm_target(d) == want]
            if not parts:
                continue
            if colour_each:
                parts = [(n, piece_colour(k), tr) for n, _c, tr in parts]
            if not keep and len(parts) > 1:
                # resin: each object stays in one piece, laid out with the others, all in one STL
                allt = [t for _n, _c, tr in parts for t in tr]
                rr = StudioDialog._flat_raw.get(id(whole))
                if rr and rr[0] is whole and len(rr[1]) == len(whole):
                    # 1.13: the pieces as they were (in place), laid flat together as one object
                    raw = rr[1]
                    if dest is not None:
                        raw = [p for p, d in zip(raw, dests) if self.norm_target(d) == want]
                    allt = [t for _n, _c, tr in raw for t in tr]
                    if self.cb_flat.isChecked():
                        allt = lay_flat(allt)
                parts = [(name, parts[0][1], allt)]
            for n, c, tr in parts:
                items.append((n if len(parts) == 1 else "%s - %s" % (name, n), c, tr))
        names = {}
        for n, _c, _t in items:
            names[n] = names.get(n, 0) + 1
        seen, uniq = {}, []
        for n, c, tr in items:
            seen[n] = seen.get(n, 0) + 1
            uniq.append((n if names[n] == 1 else "%s (%d)" % (n, seen[n]), c, tr))
        return uniq

    def bed_for_slicer(self, key, colour_each=False):
        """(pieces laid out on that printer's bed, (bed x, y, z), printer or None)."""
        _path, pr = self.target(key)
        bx, by, bz, gap, keep = self.printer_settings(pr)
        items = self.bed_items(colour_each=colour_each, dest=key, per_piece=keep)
        parts = items
        if len(items) > 1:
            ux, uy = self.usable(bx, by)
            placed, _s = lay_out_packed([(n, tr) for n, _c, tr in items],
                                        ux if self.cb_bed.isChecked() else 0.0,
                                        uy if self.cb_bed.isChecked() else 0.0, max(0.2, gap))
            parts = [(n, c, tr) for (n, tr), (_n, c, _t) in zip(placed, items)]
        elif items:
            parts = [(items[0][0], items[0][1], stand_centred(items[0][2]))]
        return parts, (bx, by, bz), pr

    def bed_fit_words(self, key):
        parts, bed, pr = self.bed_for_slicer(key)
        path, _pr = self.target(key)
        if not parts:
            return "", True
        s = tris_size([t for _n, _c, tr in parts for t in tr])
        ub = self.usable(*bed)
        fits = (not self.cb_bed.isChecked()) or (s[0] <= ub[0] + 1e-6 and s[1] <= ub[1] + 1e-6 and
                                                 s[2] <= bed[2] + 1e-6)
        nm = os.path.splitext(os.path.basename(path))[0] if path else "your usual program"
        where = ("%s's bed" % pr.get('name')) if pr else "the bed on the 3D print page"
        t = "%s: %d piece%s, %s mm altogether, on %s (%s x %s mm)" % (
            nm, len(parts), "" if len(parts) == 1 else "s", " x ".join(_fmt_mm(v) for v in s), where,
            _fmt_mm(bed[0]), _fmt_mm(bed[1]))
        t += " - fits." if fits else self.more_beds_words(parts, bed, pr,
                                                          " - TOO BIG: take something off, or send fewer at a time.")
        return t, fits

    def gathered_fit_html(self):
        """For the 3D print page: the gathered bed (everything Scale + next has put on it), laid out
        the way it will be sent - not just the object selected."""
        if not self._bed or not self.cb_bed.isChecked():
            return ""
        key = (tuple(id(x) for x in self._bed), tuple(s_.value() for s_ in self.bed), self.sp_gap.value(), self.edge_gap(),
               self.ed_slicer.text(), self.cb_kind.currentData(), self.cb_pfmt.currentData())
        c = getattr(self, '_fit_cache', None)
        if c and c[0] == key:
            return c[1]
        out = []
        try:
            for path in self.bed_slicers():
                t, fits = self.bed_fit_words(path)
                if t:
                    out.append("<span style='color:%s'>%s</span>" % ("#2e7d32" if fits else "#c0392b", t))
        except Exception as e:
            out.append("Couldn't lay out the gathered bed: %s" % e)
        html = ("<br><br><b>The gathered bed (Scale + next) - all of it, laid out:</b><br>" + "<br>".join(out)) \
            if out else ""
        self._fit_cache = (key, html)
        return html

    def bed_nav(self, labels, now, always=False, send=True):
        """The row under the preview: Back, 'Bed 3 of 8', Next and the Send buttons. No labels: hidden."""
        n = len(labels)
        self._nav_n = n
        self.b_movebed.setVisible(bool(getattr(self, '_bed_now', None)))
        self.bed_row.setVisible(n > 1 or (always and n == 1))
        self.lbl_beds.setVisible(send and n > 1)
        if not n:
            return
        if send and n > 1:
            self.lbl_beds.setText(self.send_all_words(labels))
        self.cb_bednav.blockSignals(True)
        if [self.cb_bednav.itemText(i) for i in range(self.cb_bednav.count())] != labels:
            self.cb_bednav.clear()
            self.cb_bednav.addItems(labels)
        self.cb_bednav.setCurrentIndex(now)
        self.cb_bednav.blockSignals(False)
        self.b_prevbed.setEnabled(now > 0)
        self.b_nextbed.setEnabled(now < n - 1)
        self.b_sendone.setVisible(send)
        self.b_sendall.setVisible(send and n > 1)

    def send_all_words(self, labels):
        """What 'Send all beds' will do, said before it's pressed: each slicer in turn."""
        try:
            groups = self.planned_slicers()
            if groups:
                at = getattr(self, '_bed_at', None) or []
                jobs = [(g[0], sum(1 for j, _b in at if j == i)) for i, g in enumerate(groups)]
            else:
                jobs = [(self.ed_slicer.text().strip(), len(labels))]
            say = []
            for path, n in jobs:
                nm = os.path.splitext(os.path.basename(path))[0] if path else "your usual program"
                if n < 2:
                    say.append("1 bed to %s" % nm)
                elif 'prusa' in nm.lower() and (prusa_version() or (0, 0)) >= (2, 9):
                    say.append("all %d beds open in PrusaSlicer" % n if n <= PRUSA_BEDS else
                               "all %d beds open in PrusaSlicer, %d to a window" % (n, PRUSA_BEDS))
                elif plate_slicer(path):
                    say.append("all %d beds open in %s - press A there to put them on plates (experimental)" % (
                        n, plate_slicer(path)))
                else:
                    say.append("bed 1 of %d opens in %s, with a folder of the others" % (n, nm))
            return "Send all beds: " + "; ".join(say) + "."
        except Exception:
            return ""

    def next_bed(self, *_):
        self.step_bed(1)

    def step_bed(self, way):
        self.go_bed(max(0, min(getattr(self, '_nav_n', 1) - 1, self.cb_bednav.currentIndex() + way)))

    def go_bed(self, k):
        """Shows bed number k (0 = the first) of all of them."""
        if self._on_easy_beds():
            self._ez_k = k
        elif getattr(self, '_gathered_on', False):
            self._bed_view = k
        elif self.planned_slicers():
            at = getattr(self, '_bed_at', None) or [(0, 0)]
            self._plan_view, self._plan_bed = at[max(0, min(len(at) - 1, k))]
        else:
            self._plan_view = k
        self.refresh_preview()

    def count_beds(self, group):
        """How many beds one printer's pieces take (worked out as they're sent, and remembered)."""
        path, idx, pr = group
        bx, by, _bz, gap, _k = self.printer_settings(pr)
        key = (id(self.raw_parts()), tuple(idx), bx, by, gap, self.describe(), self.unit_mm(), self.cb_flat.isChecked(),
               FLATTEN[0], self.cb_bed.isChecked(), self.edge_gap(), id(self.plan), getattr(self, '_moves_n', 0))
        memo = getattr(self, '_bed_counts', None)
        if memo is None:
            memo = self._bed_counts = {}
        if key in memo:
            return memo[key]
        n = 1
        try:
            if self.cb_bed.isChecked() and len(idx) > 1:
                keep = getattr(self, '_part_rows', None), self._bed_split, self._bed_rows
                parts, _n, _w = self.make_parts({'use_scale': True, 'layout': 'keep', 'apply_fixes': False,
                                                 'per_piece': True, 'only': set(idx)})
                self._part_rows, self._bed_split, self._bed_rows = keep
                if self.cb_flat.isChecked():
                    parts = [(nm, c, lay_piece(tr)) for nm, c, tr in parts]
                parts, _bed = self.lay_for_printer(parts, pr)
                ub = self.usable(bx, by)
                s_ = tris_size([t for _n, _c, tr in parts for t in tr])
                if s_[0] > ub[0] + 1e-6 or s_[1] > ub[1] + 1e-6 or BED_MOVES.get(tuple(p[0] for p in parts)):
                    n = max(1, len(split_beds([(nm, tr) for nm, _c, tr in parts], ub[0], ub[1], max(0.2, gap),
                                              0.0 if self.edge_gap() > 0 else None)))
        except Exception as e:
            print("%s: beds not counted: %s" % (PLUGIN_NAME, e))
        if len(memo) > 60:
            memo.clear()
        memo[key] = n
        return n

    def lay_for_printer(self, parts, pr):
        """Pieces (mm, already flat if wanted) laid out on one printer's bed. Returns (parts, bed)."""
        bx, by, bz, gap, _keep = self.printer_settings(pr)
        if len(parts) > 1:
            ux, uy = self.usable(bx, by)
            placed, _s = lay_out_packed([(n, tr) for n, _c, tr in parts],
                                        ux if self.cb_bed.isChecked() else 0.0,
                                        uy if self.cb_bed.isChecked() else 0.0, max(0.2, gap))
            parts = [(n, c, tr) for (n, tr), (_n, c, _t) in zip(placed, parts)]
        elif parts:
            parts = [(parts[0][0], parts[0][1], stand_centred(parts[0][2]))]
        return parts, (bx, by, bz)

    def fit_words(self, parts, bed, path, pr):
        s = tris_size([t for _n, _c, tr in parts for t in tr]) if parts else (0.0, 0.0, 0.0)
        ub = self.usable(*bed)
        fits = (not self.cb_bed.isChecked()) or (s[0] <= ub[0] + 1e-6 and s[1] <= ub[1] + 1e-6 and
                                                 s[2] <= bed[2] + 1e-6)
        nm = os.path.splitext(os.path.basename(path))[0] if path else "your usual program"
        where = ("%s's bed" % pr.get('name')) if pr else "the bed on the 3D print page"
        t = "%s: %d piece%s, %s mm altogether, on %s (%s x %s mm)" % (
            nm, len(parts), "" if len(parts) == 1 else "s", " x ".join(_fmt_mm(v) for v in s), where,
            _fmt_mm(bed[0]), _fmt_mm(bed[1]))
        t += " - fits." if fits else self.more_beds_words(parts, bed, pr, " - TOO BIG for that bed.")
        return t, fits

    def more_beds_words(self, parts, bed, pr, too_big):
        """When it's too much for one bed: how many beds it goes on (or too_big if a piece is
        bigger than the bed itself)."""
        if len(parts) < 2:
            return too_big
        gap = self.printer_settings(pr)[3]
        ub = self.usable(bed[0], bed[1])
        nb = beds_needed(parts, ub[0], ub[1], max(0.2, gap), 0.0 if self.edge_gap() > 0 else None)
        if nb < 2 or any(tris_size(tr)[2] > bed[2] + 1e-6 for _n, _c, tr in parts):
            return too_big
        return " - too much for one bed: it goes on %d beds (a file for each, each opened on its own)." % nb

    def bed_note(self, parts, bed, path, pr, i, n):
        """Two short lines over the preview: which printer's bed, and does it all fit."""
        s = tris_size([t for _n, _c, tr in parts for t in tr]) if parts else (0.0, 0.0, 0.0)
        ub = self.usable(*bed)
        fits = (not self.cb_bed.isChecked()) or (s[0] <= ub[0] + 1e-6 and s[1] <= ub[1] + 1e-6 and
                                                 s[2] <= bed[2] + 1e-6)
        nm = os.path.splitext(os.path.basename(path))[0] if path else "usual program"
        who = pr.get('name') if pr else self.target_name("").split(" - ")[0]
        return ["Bed %d of %d: %s  (%s, %s x %s mm)" % (i + 1, n, nm, who, _fmt_mm(bed[0]), _fmt_mm(bed[1])),
                "%d piece%s, %s mm - %s" % (len(parts), "" if len(parts) == 1 else "s",
                                            " x ".join(_fmt_mm(v) for v in s),
                                            "fits" if fits else "TOO BIG for this bed")]

    def preview_planned_bed(self, groups):
        """'On the print bed' when your plan sends pieces to more than one slicer: each printer's own
        bed, one at a time ('Next bed' shows the next)."""
        i = getattr(self, '_plan_view', 0) % len(groups)
        path, idx, pr = groups[i]
        _bx, _by, _bz, _gap, keep = self.printer_settings(pr)
        parts, _n, _w = self.make_parts({'use_scale': True, 'layout': 'keep', 'apply_fixes': False,
                                         'per_piece': True, 'only': set(idx)})
        self._shown_rows = getattr(self, '_part_rows', None)
        if self.cb_flat.isChecked():
            parts = [(n, c, lay_piece(tr)) for n, c, tr in parts]
        parts, bed = self.lay_for_printer(parts, pr)
        # 1.24: too much for this printer's bed - shown a bed at a time, as it will be sent
        nb, kb = 1, 0
        try:
            if self.cb_bed.isChecked() and len(parts) > 1:
                ub = self.usable(bed[0], bed[1])
                s_ = tris_size([t for _n, _c, tr in parts for t in tr])
                if s_[0] > ub[0] + 1e-6 or s_[1] > ub[1] + 1e-6 or BED_MOVES.get(tuple(p[0] for p in parts)):
                    beds = split_beds([(n, tr) for n, _c, tr in parts], ub[0], ub[1], max(0.2, _gap),
                                      0.0 if self.edge_gap() > 0 else None)
                    if len(beds) > 1:
                        nb = len(beds)
                        kb = getattr(self, '_plan_bed', 0) % nb
                        self._bed_now = dict(parts=[(n, tr) for n, _c, tr in parts], beds=[[j for j, _t in b] for b in beds], w=ub[0], d=ub[1], gap=max(0.2, _gap),
                                             margin=0.0 if self.edge_gap() > 0 else None, k=kb)
                        rows_ = getattr(self, '_shown_rows', None)
                        if rows_ is not None and len(rows_) == len(parts):
                            self._shown_rows = [rows_[j] for j, _tr in beds[kb]]
                        else:
                            self._shown_rows = None
                        parts = [(parts[j][0], parts[j][1], tr) for j, tr in beds[kb]]
        except Exception as e:
            print("%s: beds not shared out in the preview: %s" % (PLUGIN_NAME, e))
        self._plan_nbeds = nb
        shown_bed = (bed[0], bed[1])
        if not self.cb_bed.isChecked() and parts:
            s = tris_size([t for _n, _c, tr in parts for t in tr])
            shown_bed = (s[0] * 1.15 + 10, s[1] * 1.15 + 10)
        self.canvas.empty_text = "Nothing to show"
        self.canvas.set_parts(parts, shown_bed, None)
        self._shown = None
        # every printer's beds, counted straight through
        counts = [nb if j == i else self.count_beds(q) for j, q in enumerate(groups)]
        labels, self._bed_at = [], []
        tot = sum(counts)
        for j, (q, m) in enumerate(zip(groups, counts)):
            who = q[2].get('name') if q[2] else self.target_name("").split(" - ")[0]
            for b in range(m):
                labels.append("Bed %d of %d - %s" % (len(labels) + 1, tot, who))
                self._bed_at.append((j, b))
        now = self._bed_at.index((i, kb)) if (i, kb) in self._bed_at else 0
        self.bed_nav(labels, now, always=bool(parts))
        self._bed_note = self.bed_note(parts, bed, path, pr, now, tot)

    def preview_gathered(self):
        """Shows the gathered objects laid out on the bed, as they'll be sent. With pieces going to
        more than one slicer, each press of 'Preview the bed' shows the next slicer's bed."""
        if not self._bed:
            self.bed_nav([], 0)
            self._bed_note = []
            self.canvas.empty_text = ("The bed's empty - set Scale + next to 'Adds it to one bed', then select "
                                      "each object and press Scale + next.")
            self.canvas.set_parts([], None)
            self._shown = None
            return
        sl = self.bed_slicers()
        i = getattr(self, '_bed_view', 0) % max(1, len(sl))
        self.bed_nav(["Bed %d of %d - %s" % (j + 1, len(sl), self.target_name(q).split(" - ")[0]) for j, q in enumerate(sl)],
                     i, send=False)
        key = sl[i] if sl else ""
        path, _p0 = self.target(key)
        parts, bed, _pr = self.bed_for_slicer(key, colour_each=True)
        if not self.cb_bed.isChecked() and parts:
            s = tris_size([t for _n, _c, tr in parts for t in tr])
            bed = (s[0] * 1.15 + 10, s[1] * 1.15 + 10, s[2])
        self.canvas.empty_text = "Nothing to show"
        self.canvas.set_parts(parts, (bed[0], bed[1]), None)
        self._shown = None
        pr = _pr
        bx, by, bz, _g, _k = self.printer_settings(pr)
        self._bed_note = ["The gathered bed (%d object%s) - pick under the preview to go back" % (
            len(self._bed), "" if len(self._bed) == 1 else "s")] + \
            self.bed_note(parts, (bx, by, bz), path, pr, i, max(1, len(sl)))

    def preview_picked(self, *_):
        """Picking under the preview (even the one already showing) leaves the gathered bed."""
        if getattr(self, '_gathered_on', False):
            self._gathered_on = False
            self._bed_note = []
            self.refresh_preview()

    def show_gathered(self, *_):
        """'Preview the bed': the gathered bed in the preview (pick anything under the preview to go back)."""
        if not getattr(self, '_gathered_on', False):
            self._gathered_on = True
            self._bed_view = 0
        else:
            self._bed_view = getattr(self, '_bed_view', 0) + 1   # the next printer's bed
        self.refresh_preview()
        if not self.cb_pv.isChecked():
            self.cb_pv.setChecked(True)

    @timed('b_sendbed')
    def send_bed(self, button=None, only=None, save_as=False):
        """Every object gathered on the bed, laid out side by side and opened at once: one bed (and
        one window) for each slicer the pieces go to. only: just these printers' beds (keys) - the
        rest stay on the bed."""
        if not self._bed:
            self.report("The bed's empty: set 'Scale + next' to 'Adds it to one bed', then select each object "
                        "and press Scale + next.", bad=True)
            return False
        only = None if only is None else [self.norm_target(k) for k in only]
        sl = [k for k in self.bed_slicers() if only is None or k in only]
        if not sl:
            self.report("Nothing on that printer's bed to send.", bad=True)
            return False
        if "" in sl and not self.pick_slicer(button):
            return False
        if SendClock.live is not None:
            SendClock.live.t0 = SendClock.live.now()
        to = self.print_path
        if save_as:
            d = self.ask_folder()
            if not d:
                return False
            to = self.folder_namer(d)
        default = self.ed_slicer.text().strip()
        going = [it for it in self._bed if any(self.norm_target(d) in sl for d in it[3])]
        scales = sorted(set(sc for _n, sc, _p, _d in going))
        words = scales[0] if len(scales) == 1 else "mixed scales"
        n_obj = len(going)
        done_keys = []
        lines, sent, bad = [], 0, False
        for key in sl:
            path, pr = self.target(key)
            nm = (pr.get('name') if pr else "") or (os.path.splitext(os.path.basename(path))[0] if path else "") \
                or "usual program"

            def one(key=key, nm=nm):
                o = self.for_slicer(self.print_opts(), path, pr)
                uniq = self.bed_items(o, dest=key, default=default)
                o.update({'parts': uniq, 'apply_fixes': False, 'scale_words': words,
                          'name': "Bed of %d - %s%s" % (n_obj, words.replace(":", "-").replace("%", "pc").replace(
                              " ", ""), (" - " + nm) if len(sl) > 1 else "")})
                ok = self.export(o, to_path=to, open_it=False)
                return ok, self._last, list(getattr(self, '_last_files', []) or []), len(uniq)
            ok, text, files, n_p = self.run_as_printer(pr, path, one)
            if not ok:
                bad = True
                lines.append("%s: %s" % (nm, text))
                continue
            sent += 1
            done_keys.append(key)
            note = self.open_beds(files, path)
            lines.append("%s: %d piece%s%s. %s" % (nm, n_p, "" if n_p == 1 else "s",
                                                  (" on %s's bed" % pr.get('name')) if pr else "", note))
        if sent:
            if only is None and len(done_keys) == len(sl):
                del self._bed[:]
            else:
                # just the pieces that went: the rest (other printers' beds) stay on
                left = []
                for name, sc, parts, dests in self._bed:
                    kept = [(p, d) for p, d in zip(parts, dests) if self.norm_target(d) not in done_keys]
                    if kept:
                        left.append((name, sc, [p for p, _d in kept], [d for _p, d in kept]))
                self._bed[:] = left
            self._bed_view = 0
            self._done = 0
            self.bed_buttons()
            self.lbl_count.setText("Sent %d object%s to %d slicer%s.%s" % (
                n_obj, "" if n_obj == 1 else "s", sent, "" if sent == 1 else "s",
                " The bed's empty again." if not self._bed else " %d still on the bed." % len(self._bed)))
        self.report("Sent the gathered bed (%d object%s) - one bed for each slicer:\n" % (
            n_obj, "" if n_obj == 1 else "s") + "\n".join(lines), bad)
        return sent > 0

    # ------------------------------------------------------------------ Scale & Print page
    # One page for the everyday job: click an object in the work area, it shows on the print bed
    # (in yellow, where it will go), press Add to bed, click the next one ... then send the bed.
    # It uses the same gathered bed as Scale + next, so the two work together.
    PN_NEW_COLOUR = (250, 205, 20)        # the object selected now, not on the bed yet

    # ------------------------------------------------------------------ Easy print (1.46)
    def build_easy_page(self):
        v = self._page("Easy print", "The quick way: click your building, press Send. Nothing else to set up.")
        self._easy_index = self.tabs.count() - 1
        self._easy_picked, self._easy_rows, self._easy_for = set(), [], None
        self._ez_undo, self._ez_redo = [], []
        how = QLabel("<b>1.</b> Click your building in the work area.<br>"
                     "<b>2.</b> Press the green button, or <b>Enter</b>.<br><br>"
                     "Only want some of it? Click a piece in the picture - it turns "
                     "<span style='background:#ff8c1a;color:white'>&nbsp;orange&nbsp;</span>. Hold <b>Ctrl</b> and click to add more.<br>"
                     "Want a wall printed with its doors shut? Click the wall, <b>Ctrl</b>+click the doors, then <b>right-click</b> and make them one piece. <b>Ctrl+Z</b> undoes a wrong pick.")
        how.setWordWrap(True)
        v.addWidget(how)
        form = self._form()
        self.ez_printer = QComboBox()
        self.ez_printer.setToolTip("Your printer. It stays on the one you used last. Add printers on the 3D print page.")
        self.ez_printer.activated.connect(self.easy_printer)
        form.addRow("Printer:", self.ez_printer)
        self.ez_cb_scale, self.ez_sp_scale, r_ = self._scale_list(
            self.sp_scale.value(), "The scale it prints at - the same as on the Scale page.")
        form.addRow("Scale:", r_)
        self.ez_sp_scale.valueChanged.connect(self.pn_scale_typed)
        v.addLayout(form)
        self.ez_lbl_scale = QLabel()
        self.ez_lbl_scale.setWordWrap(True)
        v.addWidget(self.ez_lbl_scale)
        self.ez_one = QCheckBox("Print it as one solid piece")
        self.ez_one.setToolTip("Ticked: everything going is kept together as it stands, in one piece. Unticked: each wall, roof and so on "
                               "is laid out on the bed by itself (a roof keeps its tiles).")
        self.ez_one.toggled.connect(lambda *_: (self.kits_on(), self.refresh_preview()) if self.kits_on(True) else self.easy_words())
        v.addWidget(self.ez_one)
        self.ez_send = QPushButton("Send to printer")
        self.ez_send.setStyleSheet("QPushButton{background:rgb(46,139,87);color:white;font-weight:bold;font-size:13pt;padding:14px 18px;"
                                   "border-radius:6px}QPushButton:disabled{background:#b9bdc4;color:#444}")
        self.ez_send.setToolTip("Lays the pieces out and opens them in your slicer. Your model isn't changed. Enter does the same.")
        self.ez_send.clicked.connect(lambda *_: self.easy_send())
        v.addWidget(self.ez_send)
        self.ez_beds = QPushButton("See it on the beds")    # 1.54
        self.ez_beds.setCheckable(True)
        self.ez_beds.setStyleSheet("QPushButton{padding:7px 12px;font-weight:bold}QPushButton:checked{background:#2b8bd0;color:white}")
        self.ez_beds.setToolTip("Shows each bed as it will be sent. Right-click a piece to put it on another bed, or on a new one. Press it again to go back.")
        self.ez_beds.toggled.connect(self.show_easy_beds)
        v.addWidget(self.ez_beds)
        self.ez_none = QPushButton("Un-pick them - send it all")
        self.ez_none.setToolTip("Clears the orange pieces, so the whole building goes.")
        self.ez_none.clicked.connect(lambda *_: self.easy_clear())
        v.addWidget(self.ez_none)
        self.ez_lbl = QLabel()
        self.ez_lbl.setWordWrap(True)
        v.addWidget(self.ez_lbl)
        v.addStretch(1)
        from PySide6.QtGui import QShortcut, QKeySequence
        self._ez_keys = []
        for k_ in ("Return", "Enter"):
            sc_ = QShortcut(QKeySequence(k_), self)
            sc_.activated.connect(self.easy_enter)
            sc_.setEnabled(False)
            self._ez_keys.append(sc_)
        for k_, redo_ in (("Ctrl+Z", False), ("Ctrl+Y", True)):
            sc_ = QShortcut(QKeySequence(k_), self)
            sc_.activated.connect(lambda redo_=redo_: self.easy_undo(redo_))
            sc_.activatedAmbiguously.connect(lambda redo_=redo_: self.easy_undo(redo_))     # IngeTrazo has a Ctrl+Z too
            sc_.setEnabled(False)
            self._ez_keys.append(sc_)
        self.tabs.currentChanged.connect(lambda i: [k_.setEnabled(i == self._easy_index) for k_ in self._ez_keys])

    def easy_enter(self):
        from PySide6.QtWidgets import QApplication, QAbstractSpinBox
        w = QApplication.focusWidget()
        if isinstance(w, QAbstractSpinBox):             # still typing the scale: just take it
            w.interpretText()
            w.clearFocus()
            return
        if self.ez_send.isEnabled():
            self.easy_send()

    def easy_sync(self):
        """The scale and the printer here: the same as on their own pages."""
        if not hasattr(self, 'ez_sp_scale'):
            return
        val = self.sp_scale.value()
        if abs(self.ez_sp_scale.value() - val) > 1e-9:
            self.ez_sp_scale.blockSignals(True)
            self.ez_sp_scale.setValue(val)
            self.ez_sp_scale.blockSignals(False)
        j = next((i for i, (_t, x) in enumerate(SCALES) if x is not None and abs(x - val) < 1e-9), len(SCALES) - 1)
        self.ez_cb_scale.blockSignals(True)
        self.ez_cb_scale.setCurrentIndex(j)
        self.ez_cb_scale.blockSignals(False)
        own = self.cb_mode.currentData() != 'scale'
        self.ez_lbl_scale.setText("<span style='color:#b35900'>The Scale page is set to %s, so that's what it uses. Pick a scale here "
                                  "to use that instead.</span>" % self.describe() if own else "")
        self.ez_lbl_scale.setVisible(own)

    def easy_printers(self):
        cb = self.ez_printer
        want = [(self.cb_bedp.itemText(i), self.cb_bedp.itemData(i)) for i in range(self.cb_bedp.count())
                if str(self.cb_bedp.itemData(i) or "").startswith("own:") or i == self.cb_bedp.currentIndex()]
        if want != [(cb.itemText(i), cb.itemData(i)) for i in range(cb.count())]:
            cb.blockSignals(True)
            cb.clear()
            for t_, k_ in want:
                cb.addItem(t_, k_)
            cb.blockSignals(False)
        cb.setCurrentIndex(max(0, cb.findData(self.cb_bedp.currentData())))

    def easy_printer(self, *_):
        i = self.cb_bedp.findData(self.ez_printer.currentData())
        if i >= 0 and i != self.cb_bedp.currentIndex():
            self.cb_bedp.setCurrentIndex(i)
            self.printer_picked()
        self.easy_words()

    def easy_preview(self):
        self.easy_printers()
        self.easy_sync()
        self.bed_nav([], 0)
        self._bed_note = []
        self._canvas_rows = None
        if not self.ents:
            self._easy_rows, self._easy_picked, self._easy_for = [], set(), None
            self._shown = None
            self.canvas.empty_text = "Click your building in the work area"
            self.canvas.set_parts([], None)
            self.easy_words()
            return
        if self._easy_for != self._sel_key or self._raw is None or not self._easy_rows:
            leaves = [lf for lf in piece_leaves(self.ents) if lf[3]]
            tied = covering_partners(leaves)
            home, groups = {}, []
            for i in range(len(leaves)):                    # a slope and its tiles count as one
                if i in home:
                    continue
                todo, mine = [i], []
                while todo:
                    q = todo.pop()
                    if q not in home:
                        home[q] = len(groups)
                        mine.append(q)
                        todo += [w for w in tied.get(q, ()) if w not in home]
                groups.append(sorted(mine))
            self._easy_sig = plan_sig(leaves)
            for ks_ in StudioDialog._easy_joined.get(self._easy_sig, []):       # the ones you've made one piece
                hit = [g_ for g_ in groups if any(leaves[q][0] in ks_ for q in g_)]
                if len(hit) > 1:
                    groups[groups.index(hit[0])] = sorted(q for g_ in hit for q in g_)
                    groups = [g_ for g_ in groups if not any(g_ is h_ for h_ in hit[1:])]
            if self._easy_for != self._sel_key:
                self._easy_picked = set()
                self._ez_undo, self._ez_redo = [], []
                self.easy_said = ""
            self._easy_for = self._sel_key
            used, rows = {}, []
            for mine in groups:
                first = max(mine, key=lambda q: (not re.search("tile|slate|clad|door|window|step|glass", leaves[q][1], re.I), -q))
                nm = leaves[first][1]
                used[nm] = used.get(nm, 0) + 1
                if used[nm] > 1:
                    nm = "%s (%d)" % (nm, used[nm])
                rows.append((nm, [leaves[q][0] for q in mine], [t for q in mine for t in leaves[q][3]]))
            self._easy_rows = rows
            self._easy_picked &= set(range(len(rows)))
            if self._raw is None:
                self._raw = (None, [])
        self.easy_colours()

    def easy_colours(self):
        if self.ez_beds.isChecked():
            self.easy_beds_now()
            return
        pk = self._easy_picked
        self.canvas.set_parts([(nm, (255, 140, 26) if i in pk else (190, 194, 200) if pk else piece_colour(i), tr)
                               for i, (nm, _k, tr) in enumerate(self._easy_rows)], None)
        self._shown = None
        self.easy_words()

    def easy_pick(self, i, add=None):
        """A click picks just that piece (or, clicking away from the building, none). With Ctrl or Shift held it's added to
        the ones picked, or taken away if it was one of them."""
        if add is None:
            from PySide6.QtWidgets import QApplication
            from PySide6.QtCore import Qt
            add = bool(QApplication.keyboardModifiers() & (Qt.ControlModifier | Qt.ShiftModifier))
        if i is not None and not 0 <= i < len(self._easy_rows):
            i = None
        want = (self._easy_picked if i is None else self._easy_picked ^ {i}) if add else set() if i is None or \
            self._easy_picked == {i} else {i}
        if want == self._easy_picked:
            return
        self.easy_remember()
        self._easy_picked = set(want)
        c_ = SendClock.held.get(id(self.ez_send))
        if c_ is not None and SendClock.live is None:
            c_.release()                                # you're on to the next lot: ready straight away
        self.easy_said = ""
        self.easy_colours()

    # ------------------------------------------------------------------ 1.54: moving pieces from bed to bed
    def canvas_menu(self, i, gpos):
        """Right-click on the picture: which bed a piece goes on, or Easy print's own menu."""
        if getattr(self, '_easy_index', -1) == self.tabs.currentIndex() and not self._on_easy_beds():
            self.easy_menu(i, gpos)
        elif getattr(self, '_bed_now', None) and i is not None and SendClock.live is None:
            self.piece_picked(i)
            self.canvas.picked = i
            self.canvas.update()
            self.move_menu(i, gpos)

    def move_pressed(self, *_):
        i = getattr(self.canvas, 'picked', None)
        q = getattr(self, '_bed_now', None)
        if not q or SendClock.live is not None:
            return
        if i is None or not 0 <= i < len(q['beds'][q['k']]):
            i = None
            if not BED_MOVES.get(tuple(n for n, _t in q['parts'])):
                self.report("Click the piece on the bed first, then press Move.")
                return
        self.move_menu(i, self.b_movebed.mapToGlobal(self.b_movebed.rect().bottomLeft()))

    def move_menu(self, i, gpos):
        from PySide6.QtWidgets import QMenu
        q = self._bed_now
        m = QMenu(self)
        if i is not None:
            j = q['beds'][q['k']][i]
            t = m.addAction("Move '%s' to" % q['parts'][j][0])
            t.setEnabled(False)
            for b in range(len(q['beds'])):
                if b != q['k']:
                    m.addAction("Bed %d (%d piece%s on it)" % (b + 1, len(q['beds'][b]), "" if len(q['beds'][b]) == 1 else "s")).triggered.connect(lambda *_a, b=b, j=j: self.move_piece(j, b))
            if len(q['beds'][q['k']]) > 1:
                m.addAction("A new bed").triggered.connect(lambda *_a, j=j: self.move_piece(j, len(q['beds'])))
        if BED_MOVES.get(tuple(n for n, _t in q['parts'])):
            m.addSeparator()
            m.addAction("Share them all out again for me").triggered.connect(self.moves_off)
        self._move_m = m
        m.popup(gpos)

    def moves_off(self, *_):
        q = getattr(self, '_bed_now', None)
        if q:
            BED_MOVES.pop(tuple(n for n, _t in q['parts']), None)
            self._moves_n = getattr(self, '_moves_n', 0) + 1
            self._bed_view_to(0)
            self.report("The pieces are shared out for you again.")

    def _bed_view_to(self, k):
        if self._on_easy_beds():
            self._ez_k = k
        elif self.planned_slicers():
            self._plan_bed = k
        else:
            self._plan_view = k
        self.refresh_preview()

    def move_piece(self, j, to):
        """Piece j goes on bed 'to' (0 = the first); all the others stay on the beds they're on."""
        q = getattr(self, '_bed_now', None)
        if not q:
            return
        names = tuple(n for n, _t in q['parts'])
        was = BED_MOVES.get(names)
        want = {i: b for b, ids in enumerate(q['beds']) for i in ids}
        want[j] = to
        BED_MOVES[names] = dict(want)
        try:
            beds = split_beds(q['parts'], q['w'], q['d'], q['gap'], q['margin'])
        except Exception:
            beds = []
        got = {i: b for b, ids in enumerate(beds) for i, _t in ids}
        used = sorted(set(want.values()))
        if not beds or any(got.get(i) != used.index(b) for i, b in want.items()):
            if was is None:
                BED_MOVES.pop(names, None)
            else:
                BED_MOVES[names] = was
            self.report("There isn't room for '%s' on bed %d. Move something off it first." % (names[j], to + 1), bad=True)
            return
        BED_MOVES[names] = got
        self._moves_n = getattr(self, '_moves_n', 0) + 1
        self._bed_view_to(got[j])
        self.report("'%s' is on bed %d now%s." % (names[j], got[j] + 1, "" if len(beds) == len(q['beds']) else " (%d beds altogether)" % len(beds)))

    def easy_menu(self, i, gpos):
        """Right-click on the picture in Easy print."""
        if self.tabs.currentIndex() != self._easy_index or not self._easy_rows or SendClock.live is not None:
            return
        from PySide6.QtWidgets import QMenu
        if i is not None and not self._easy_picked:
            self.easy_pick(i, True)                         # nothing picked yet: the one under the pointer
        n = len(self._easy_picked)
        m = QMenu(self)
        a1 = m.addAction("Make these %d ONE piece" % n if n > 1 else "Make ONE piece (Ctrl+click to pick two or more)")
        a1.setEnabled(n > 1)
        f_ = a1.font()
        f_.setBold(True)
        a1.setFont(f_)
        a1.triggered.connect(lambda *_: self.easy_join())
        if self.easy_joined_here():
            m.addAction("Take apart again").triggered.connect(lambda *_: self.easy_apart())
        m.addSeparator()
        a2 = m.addAction("Send just %s" % ("this piece" if n == 1 else "these %d pieces" % n))
        a2.setEnabled(n > 0 and self.ez_send.isEnabled())
        a2.triggered.connect(lambda *_: self.easy_send())
        a3 = m.addAction("Un-pick them")
        a3.setEnabled(n > 0)
        a3.triggered.connect(lambda *_: self.easy_clear())
        a4 = m.addAction("Undo (Ctrl+Z)")
        a4.setEnabled(bool(self._ez_undo))
        a4.triggered.connect(lambda *_: self.easy_undo())
        self._easy_m = m
        m.popup(gpos)

    def easy_keys(self):
        return set(k_ for i in self._easy_picked for k_ in self._easy_rows[i][1])

    def easy_joined_here(self):
        ks = self.easy_keys()
        return [j_ for j_ in StudioDialog._easy_joined.get(getattr(self, '_easy_sig', ""), []) if j_ & ks]

    def easy_now(self):
        return (self.easy_keys(), list(StudioDialog._easy_joined.get(getattr(self, '_easy_sig', ""), [])))

    def easy_remember(self):
        self._ez_undo.append(self.easy_now())
        del self._ez_undo[:-100]
        self._ez_redo = []

    def easy_undo(self, redo=False):
        """Ctrl+Z on Easy print: the last pick (or join) undone; Ctrl+Y puts it back."""
        if SendClock.live is not None or not self._easy_rows:
            return
        frm, to = (self._ez_redo, self._ez_undo) if redo else (self._ez_undo, self._ez_redo)
        if not frm:
            self.easy_said = "Nothing more to %s." % ("redo" if redo else "undo")
            self.easy_words()
            return
        to.append(self.easy_now())
        ks, joined = frm.pop()
        StudioDialog._easy_joined[self._easy_sig] = list(joined)
        self.easy_redo(ks, "")

    def easy_redo(self, ks, said):
        self._easy_rows = []
        self._easy_picked = set()
        self.easy_preview()
        self._easy_picked = set(i for i, r_ in enumerate(self._easy_rows) if ks & set(r_[1]))
        self.easy_said = said
        self.easy_colours()

    def easy_join(self):
        ks = self.easy_keys()
        if len(self._easy_picked) < 2:
            return
        self.easy_remember()
        n, old = len(self._easy_picked), self.easy_joined_here()
        lst = StudioDialog._easy_joined.setdefault(self._easy_sig, [])
        lst[:] = [j_ for j_ in lst if j_ not in old] + [frozenset(ks)]
        self.easy_redo(ks, "\u2714 Those %d are one piece now, kept just as they stand (doors shut). Right-click it to take it apart again." % n)

    def easy_apart(self):
        self.easy_remember()
        ks, old = self.easy_keys(), self.easy_joined_here()
        lst = StudioDialog._easy_joined.get(self._easy_sig, [])
        lst[:] = [j_ for j_ in lst if j_ not in old]
        self.easy_redo(ks, "Taken apart again.")

    def easy_clear(self):
        self.easy_remember()
        self._easy_picked = set()
        self.easy_colours()

    def easy_going(self):
        return [r_ for i, r_ in enumerate(self._easy_rows) if not self._easy_picked or i in self._easy_picked]

    def easy_words(self):
        going, pk = self.easy_going(), len(self._easy_picked)
        who = (self.picked_printer()[0] or {}).get('name') or "your printer"
        n = len(going)
        if not n:
            set_button(self.ez_send, "Click your building first")
        elif n == 1:
            set_button(self.ez_send, "\u27a4 Send %s\nto %s" % ("just this piece" if pk else "it", who))
        else:
            set_button(self.ez_send, "\u27a4 Send %s\nto %s" % (("just these %d pieces" if pk else "all %d pieces") % n, who))
        set_button(self.ez_send, on=bool(n))
        self.ez_none.setVisible(bool(pk))
        self.ez_one.setVisible(n > 1 or self.ez_one.isChecked())
        said = getattr(self, 'easy_said', "")
        self.ez_lbl.setText(said or ("Picked: " + ", ".join(r_[0] for r_ in going[:12]) + (" ..." if n > 12 else "") if pk else ""))

    def show_easy_beds(self, on=True):
        """1.54: Easy print's picture: the beds as they'll be sent, or the building as it stands."""
        if self.ez_beds.isChecked() != bool(on):
            self.ez_beds.setChecked(bool(on))
            return
        self.ez_beds.setText("Back to the pieces" if on else "See it on the beds")
        self._ez_k = 0
        self._shown = None
        self.refresh_preview()

    def _easy_plan(self, going):
        """What Easy print sends, as a plan: (the plan, its pieces)."""
        keys, pieces = {}, []
        one = self.ez_one.isChecked() and len(going) > 1
        for nm, ks, _tr in going:
            if one:
                nm = self.name() or "Building"
            if nm not in pieces:
                pieces.append(nm)
            keys.update((k_, nm) for k_ in ks)
        stay = [k_ for _nm, ks, _t in self._easy_rows for k_ in ks if k_ not in keys]
        return {'pieces': pieces, 'keys': keys, 'printer': {}, 'skip': stay, 'close': []}, pieces, one

    def easy_beds_now(self):
        """The bed showing, laid out just as Send will."""
        kept = self.plan
        self.plan = self._easy_plan(self.easy_going())[0]
        self._raw = self._plan_fit = None
        try:
            parts, _n, _w = self.make_parts({'use_scale': True, 'layout': 'bed', 'apply_fixes': False, 'per_piece': True})
            beds, ids = self._bed_split, getattr(self, '_bed_ids', None)
        finally:
            self.plan = kept
            self._raw = self._plan_fit = None
        n, k = 1, 0
        if beds and len(beds) > 1 and ids:
            n, k = len(beds), min(getattr(self, '_ez_k', 0), len(beds) - 1)
            parts = beds[k]
            self._bed_now = dict(ids, k=k)
        self.bed_nav(["Bed %d of %d" % (b + 1, n) for b in range(n)] if n > 1 else [], k, send=False)
        self._bed_note = ["Bed %d of %d" % (k + 1, n), "%d piece%s" % (len(parts), "" if len(parts) == 1 else "s")]
        self.canvas.set_parts([(nm, piece_colour(i), tr) for i, (nm, _c, tr) in enumerate(parts)],
                              (self.bed[0].value(), self.bed[1].value()) if self.cb_bed.isChecked() else None, None)
        self._shown = None
        self.easy_words()

    def _on_easy_beds(self):
        return getattr(self, '_easy_index', -1) == self.tabs.currentIndex() and self.ez_beds.isChecked()

    @timed('ez_send')
    def easy_send(self):
        """Everything (or just the orange pieces) straight to the printer. Any plan of your own is left alone."""
        if not self.selection():
            self.easy_said = "Click your building in the work area first."
            self.easy_words()
            return False
        self.watch_selection(force=True)
        going = self.easy_going()
        if not going:
            return False
        plan, pieces, one = self._easy_plan(going)
        kept, view = self.plan, self.cb_preview.currentIndex()
        self.plan = plan
        self._raw = self._plan_fit = None
        ok = False
        try:
            ok = bool(self.send_to_slicer())
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.report("Couldn't send it: %s" % e, bad=True)
        finally:
            self.plan = kept
            self._raw = self._plan_fit = None
            self.cb_preview.setCurrentIndex(view)
        if ok:
            who = (self.picked_printer()[0] or {}).get('name') or "your printer"
            self.easy_said = "\u2714 Sent %s to %s. %s" % (
                "it" if len(pieces) == 1 and not self._easy_picked else "%d piece%s" % (len(pieces), "" if len(pieces) == 1 else "s"), who,
                "Click the next pieces you want, or another building." if self._easy_picked else "Click another building for the next one.")
            self._easy_picked = set()
            f_, u_, bed_ = self.factors(), self.unit_mm(), sorted(s_.value() for s_ in self.bed)
            lots = [("It", [t for _n, _k, tr in going for t in tr])] if one else [(nm, tr) for nm, _k, tr in going]
            big = [nm for nm, tr in lots if self.cb_bed.isChecked() and
                   any(a_ > b_ + 0.01 for a_, b_ in zip(sorted(q * k * u_ for q, k in zip(tris_size(tr), f_)), bed_))]
            if big:
                self.easy_said += "<br><span style='color:#b35900'>Too big for the bed: %s.</span>" % ", ".join(big[:6])
            self.lbl_report.setVisible(bool(big))           # the full story is under Info
        self.easy_colours()
        return ok

    def build_print_next_page(self):
        from PySide6.QtWidgets import QListWidget
        v = self._page("Scale && Print", "Click an object, see it on the print bed, add it - then the next one. "
                                       "Send the bed to your printer when it's full.")
        self._pn_index = self.tabs.count() - 1
        self._pn_key = None
        self._pn_cache = None
        self._pn_targets = None
        how = QLabel("<b>1.</b> Click an object in the work area - it shows on the bed in "
                     "<span style='background:#fad014'>&nbsp;yellow&nbsp;</span>.<br>"
                     "<b>2.</b> Press <b>Add to bed</b>. <b>3.</b> Click the next object, and again.<br>"
                     "<b>4.</b> Press <b>Send</b> when the bed's full. Your model isn't changed.")
        how.setWordWrap(True)
        v.addWidget(how)

        # the scale - the same as the Scale page
        form = self._form()
        self.pn_cb_scale, self.pn_sp_scale, r = self._scale_list(
            self.sp_scale.value(), "The scale it prints at - the same as on the Scale page.")
        form.addRow("Scale:", r)
        v.addLayout(form)
        self.pn_lbl_scale = QLabel()
        self.pn_lbl_scale.setWordWrap(True)
        v.addWidget(self.pn_lbl_scale)
        self.pn_sp_scale.valueChanged.connect(self.pn_scale_typed)
        self.sp_scale.valueChanged.connect(lambda *_: self.pn_sync_scale())
        self.cb_mode.currentIndexChanged.connect(lambda *_: self.pn_sync_scale())

        # the printer the next objects go on: one coloured button for each
        v.addWidget(QLabel("<b>Print on:</b>"))
        self.pn_prow = flow_layout()
        v.addLayout(self.pn_prow)
        self.pn_pbuttons = []

        # the big coloured buttons
        def big(text, col, tip, fn):
            b_ = QPushButton(text)
            b_.setStyleSheet(colour_button_style(col))
            b_.setToolTip(tip)
            b_.clicked.connect(lambda *_a: fn())
            return b_
        crow = QHBoxLayout()
        crow.addWidget(QLabel("How many:"))
        self.pn_sp_copies = QSpinBox()
        self.pn_sp_copies.setRange(1, 200)
        self.pn_sp_copies.setValue(1)
        self.pn_sp_copies.setToolTip("How many of the selected object 'Add to bed' puts on the bed - 4 for four "
                                     "of the same chimney, say. Each is laid out on its own.")
        crow.addWidget(self.pn_sp_copies)
        crow.addStretch(1)
        v.addLayout(crow)
        self.pn_sp_copies.valueChanged.connect(lambda *_: self._pv_timer.start(250))
        row1 = flow_layout()
        self.pn_b_add = big("➕ Add to bed", (46, 139, 87),
                            "Puts the object selected in the work area on the bed at this scale (your model "
                            "isn't changed), then gets ready for the next one: click it and press this again.",
                            self.pn_add)
        self.pn_b_dup = big("⧉ Duplicate", (60, 140, 220),
                            "One more: of the piece you clicked in the picture, or the object picked in the list below, or the last one "
                            "added. With nothing on the bed yet, it puts two of the object you've selected on.", self.pn_duplicate)
        self.pn_b_off = big("Take off", (211, 120, 20),
                            "Takes off the piece you clicked in the picture, or the object picked in the list below (or the last one added, "
                            "if none is picked).", self.pn_take_off)
        self.pn_b_back = big("Put back ↶", (120, 130, 140),
                             "Puts back the last object taken off (or the whole bed after 'Empty').",
                             self.put_back)
        self.pn_b_empty = big("Empty", (150, 150, 150), "Takes everything off the bed (nothing is sent). "
                              "'Put back' brings it back.", self.empty_bed)
        for b_ in (self.pn_b_add, self.pn_b_dup, self.pn_b_off, self.pn_b_back, self.pn_b_empty):
            row1.addWidget(b_)
        v.addLayout(row1)
        row2 = flow_layout()
        self.pn_b_send = big("Send to printer", (41, 128, 185),
                             "Lays out this printer's bed and opens it in its slicer - one window, one bed. "
                             "Then those objects come off the bed, ready for the next lot.",
                             lambda: self.pn_send(False))
        self.pn_b_sendall = big("Send every printer's bed", (142, 68, 173),
                                "Sends each printer's bed to its own slicer, all at once.",
                                lambda: self.pn_send(True))
        self.pn_b_save = big("Save and send...", (40, 160, 150),
                             "The same as Send, but you pick where the print file is saved first (a "
                             "folder box), then it opens in the slicer.", lambda: self.pn_send(False, True))
        row2.addWidget(self.pn_b_send)
        row2.addWidget(self.pn_b_save)
        row2.addWidget(self.pn_b_sendall)
        v.addLayout(row2)

        # what's on the bed
        self.pn_lbl_fit = QLabel()
        self.pn_lbl_fit.setWordWrap(True)
        v.addWidget(self.pn_lbl_fit)
        self.pn_list = QListWidget()
        from PySide6.QtGui import QShortcut, QKeySequence
        self._pn_del = QShortcut(QKeySequence("Delete"), self)
        self._pn_del.activated.connect(self.pn_take_off)
        self._pn_del.setEnabled(False)
        self.tabs.currentChanged.connect(lambda i: self._pn_del.setEnabled(i == self._pn_index))
        self.pn_list.itemClicked.connect(lambda *_: setattr(self, '_pn_pick', None))
        self.pn_list.setToolTip("Everything on the bed, in the colour it has in the preview. Pick one and "
                                "press 'Take off' to take it off.")
        self.pn_list.setMinimumHeight(120)
        v.addWidget(self.pn_list, 1)

    def pn_ready(self):
        """Once every page is built: the printer buttons, the scale and the list."""
        self._pn_ok = True
        self.pn_fill_printers()
        self.pn_sync_scale()
        self.pn_refresh_list()

    # ---- the scale, kept the same as the Scale page
    def pn_scale_typed(self, val):
        if self._busy:
            return
        i = self.cb_mode.findData('scale')
        if self.cb_mode.currentIndex() != i:
            self.cb_mode.setCurrentIndex(i)
        if abs(self.sp_scale.value() - val) > 1e-9:
            self.sp_scale.setValue(val)
        self.pn_sync_scale()

    def pn_sync_scale(self):
        if not hasattr(self, 'pn_sp_scale'):
            return
        val = self.sp_scale.value()
        if abs(self.pn_sp_scale.value() - val) > 1e-9:
            self.pn_sp_scale.blockSignals(True)
            self.pn_sp_scale.setValue(val)
            self.pn_sp_scale.blockSignals(False)
            j = next((i for i, (_t, x) in enumerate(SCALES) if x is not None and abs(x - val) < 1e-9),
                     len(SCALES) - 1)
            self.pn_cb_scale.blockSignals(True)
            self.pn_cb_scale.setCurrentIndex(j)
            self.pn_cb_scale.blockSignals(False)
        if self.cb_mode.currentData() == 'scale':
            self.pn_lbl_scale.setText("")
            self.pn_lbl_scale.setVisible(False)
        else:
            self.pn_lbl_scale.setText("<span style='color:#b35900'>The Scale page is set to %s - that's what "
                                      "'Add to bed' uses. Pick a scale here to use a model scale instead.</span>"
                                      % self.describe())
            self.pn_lbl_scale.setVisible(True)
        self.easy_sync()

    # ---- the printers
    def pn_fill_printers(self):
        """One coloured button for each printer (the one on the 3D print page first)."""
        from PySide6.QtWidgets import QButtonGroup
        targets = [(k, lab) for k, lab, _p, _pr in self.printer_targets()]
        if targets == self._pn_targets and self.pn_pbuttons:
            return
        self._pn_targets = targets
        for b_ in self.pn_pbuttons:
            self.pn_prow.removeWidget(b_)
            b_.deleteLater()
        self.pn_pbuttons = []
        self.pn_group = QButtonGroup(self)
        self.pn_group.setExclusive(True)
        want = self.norm_target(self.st.get('pn_printer', ""))
        for i, (key, lab) in enumerate(targets):
            col = PRINTER_COLOURS[i % len(PRINTER_COLOURS)]
            b_ = QPushButton(lab)
            b_.setCheckable(True)
            b_.setAutoDefault(False)
            b_.setStyleSheet("QPushButton{padding:6px 10px;border-radius:4px;border:2px solid rgb(%d,%d,%d);"
                             "color:rgb(%d,%d,%d);font-weight:bold;background:white}"
                             "QPushButton:checked{background:rgb(%d,%d,%d);color:white}" % (col + col + col))
            b_.setToolTip("Objects you add go on %s's bed, and the preview shows that bed." % lab.split(" - ")[0])
            b_.setProperty('pn_key', key)
            b_.setChecked(key == want)
            b_.clicked.connect(lambda *_a: self.pn_printer_picked())
            self.pn_group.addButton(b_)
            self.pn_prow.addWidget(b_)
            self.pn_pbuttons.append(b_)
        if self.pn_pbuttons and not any(b_.isChecked() for b_ in self.pn_pbuttons):
            self.pn_pbuttons[0].setChecked(True)

    def pn_printer(self):
        """The printer key picked on this page ("" = the one on the 3D print page)."""
        for b_ in getattr(self, 'pn_pbuttons', []):
            if b_.isChecked():
                return self.norm_target(b_.property('pn_key') or "")
        return ""

    def pn_printer_picked(self):
        self.st['pn_printer'] = self.pn_printer()
        self._save_timer.start(1200)
        self.pn_refresh_list()
        self.refresh_preview()

    # ---- adding, taking off, sending
    def pn_add(self):
        live = self.selection()
        if not live:
            self.report("Click an object in the work area first (a group, or its faces), then press Add to bed.",
                        bad=True)
            return
        key = tuple(id(e) for e in live)
        if self._waiting and key == self._done_key:
            self.report("That one's on the bed already - click the next object, then press Add to bed.", bad=True)
            return
        n_before = len(self._bed)
        if not self.add_to_bed():
            return
        dest = self.pn_printer()
        if len(self._bed) > n_before:
            name, sc, parts, dests = self._bed[-1]
            if all(not self.norm_target(d) for d in dests):     # no plan saying where pieces go
                self._bed[-1] = (name, sc, parts, [dest] * len(parts))
                self._bed_split = self.split_words(self._bed[-1][3])
            many = max(1, int(self.pn_sp_copies.value()))
            for _k in range(many - 1):
                self._bed.append(self._bed[-1])
        name = self._bed[-1][0]
        many = len(self._bed) - n_before
        self._done += 1
        self._done_key = key
        self.tool.clear_selection(self.viewport)
        try:
            self._sel_key = tuple(id(e) for e in self.selection())
        except Exception:
            self._sel_key = ()
        self._waiting = True
        self._sel_text = "Added %s to the bed. Click the next object." % name
        self._pn_key = None
        self.bed_buttons()
        self.update_info()
        n = len(self._bed)
        self.report("Put %s'%s' on the bed at %s (%d on it) - %s. Click the next object and press Add to bed, "
                    "or Send when the bed's full." % ("%d x " % many if many > 1 else "", name, self.describe(), n,
                                                      getattr(self, '_bed_split', "")))
        self.refresh_preview()

    def pn_duplicate(self):
        """One more of the object picked in the list (or the last one added), right after it."""
        pick = getattr(self, '_pn_pick', None)
        if pick is not None:                    # 1.47: a piece clicked in the picture: one more of just that
            nm, col, tr = pick
            new = nm.startswith("NEW: ")
            nm = nm[5:] if new else nm
            sc = next((it[1] for it in self._bed if not new and any(p[0] == nm for p in it[2])), self.describe())
            self._bed.append((nm, sc, [(nm, col, stand_centred(tr))], [self.pn_printer()]))
            self._bed_view = 0
            self.bed_buttons()
            self.refresh_preview()
            self.report("One extra '%s' is on the bed.%s" % (nm, " Now press Add to bed to put the whole object on too." if new else ""))
            return
        if not self._bed:
            if not self.selection():
                self.report("Click an object in the work area first, then press Duplicate for two of it.", bad=True)
                return
            self.pn_add()
            if not self._bed:
                return
        row = self.pn_list.currentRow()
        i = row if 0 <= row < len(self._bed) else len(self._bed) - 1
        self._bed.insert(i + 1, self._bed[i])
        self.bed_buttons()
        self.pn_list.setCurrentRow(i + 1)
        self.report("One more '%s' on the bed (%d on it)." % (self._bed[i][0], len(self._bed)))

    def pn_where(self, i):
        """The piece clicked in the picture: (which object on the bed, which of its parts - None for all of it), or None."""
        key = self.pn_printer()
        keep, n = self.printer_settings(self.target(key)[1])[4], 0
        for k, (_nm, _sc, parts, dests) in enumerate(self._bed):
            mine = [q for q, d_ in enumerate(dests[:len(parts)]) if self.norm_target(d_) == key]
            if not mine:
                continue
            if not keep or len(mine) == 1:
                if i == n:
                    return (k, None if len(parts) == 1 or not keep else mine[0])
                n += 1
            elif i < n + len(mine):
                return (k, mine[i - n])
            else:
                n += len(mine)
        return None

    def pn_take_off(self):
        if not self._bed:
            self.report("The bed's empty.")
            return
        if getattr(self, '_pn_pick', None) is not None:
            at_ = self._pn_at
            if at_ is None:
                self.report("That one's yellow: it isn't on the bed yet, so there's nothing to take off.", bad=True)
                return
            k, q = at_
            if q is not None:                               # just that piece of the object
                nm, sc, parts, dests = self._bed[k]
                left = [p for z, p in enumerate(parts) if z != q]
                rr = StudioDialog._flat_raw.get(id(parts))
                if rr and rr[0] is parts and len(rr[1]) == len(parts):
                    StudioDialog._flat_raw[id(left)] = (left, [p for z, p in enumerate(rr[1]) if z != q])
                self._bed[k] = (nm, sc, left, [d_ for z, d_ in enumerate(dests) if z != q])
                StudioDialog._taken.append((('part', (nm, sc, parts, dests), self._bed[k]), (parts[q][0],)))
                del StudioDialog._taken[:-20]
                self.bed_buttons()
                self.report("Took just '%s' off the bed. Wrong one? Press 'Put back'." % parts[q][0])
            else:
                self.take_off(k)
            self.refresh_preview()
            return
        row = self.pn_list.currentRow()
        self.take_off(row if 0 <= row < len(self._bed) else len(self._bed) - 1)
        self.refresh_preview()

    def pn_send(self, every, save_as=False):
        if not self._bed:
            self.report("The bed's empty - click an object in the work area and press Add to bed first.", bad=True)
            return
        if every:
            self.send_bed(self.pn_b_sendall, save_as=save_as)
        else:
            key = self.pn_printer()
            if key not in self.bed_slicers():
                self.report("Nothing's on %s's bed yet." % self.target_name(key).split(" - ")[0], bad=True)
                return
            self.send_bed(self.pn_b_save if save_as else self.pn_b_send, only=[key], save_as=save_as)
        self.refresh_preview()

    # ---- the list, the buttons, the bed in the preview
    def pn_refresh_list(self):
        if not getattr(self, '_pn_ok', False):
            return
        from PySide6.QtGui import QPixmap, QColor, QIcon
        self.pn_fill_printers()
        keep = self.pn_list.currentRow()
        self.pn_list.clear()
        many = len(self.bed_slicers()) > 1 or len(self._pn_targets or []) > 1
        for k, (name, sc, parts, dests) in enumerate(self._bed):
            sz = self.object_size(parts, dests)
            where = ""
            if many:
                where = "  -  " + ", ".join(sorted(set(self.target_name(d).split(" - ")[0] for d in dests)))
            pm = QPixmap(14, 14)
            pm.fill(QColor(*piece_colour(k)))
            self.pn_list.addItem("%d. %s  -  %s, %s mm%s" % (k + 1, name, sc, " x ".join(_fmt_mm(x) for x in sz),
                                                             where))
            self.pn_list.item(k).setIcon(QIcon(pm))
        if 0 <= keep < self.pn_list.count():
            self.pn_list.setCurrentRow(keep)
        n = len(self._bed)
        key = self.pn_printer()
        on_this = sum(1 for _n, _s, _p, ds in self._bed if any(self.norm_target(d) == key for d in ds))
        who = self.target_name(key).split(" - ")[0]
        set_button(self.pn_b_send, "Send to %s (%d)" % (who, on_this) if on_this else "Send to %s" % who)
        set_button(self.pn_b_send, on=on_this > 0)
        self.pn_b_save.setEnabled(on_this > 0)
        sl = self.bed_slicers()
        set_button(self.pn_b_sendall, "Send every printer's bed (%d)" % len(sl))
        self.pn_b_sendall.setVisible(len(sl) > 1)
        self.pn_b_off.setEnabled(n > 0)
        self.pn_b_empty.setEnabled(n > 0)
        self.pn_b_back.setEnabled(bool(StudioDialog._taken))
        try:
            t, fits = self.bed_fit_words(key) if on_this else ("", True)
        except Exception as e:
            t, fits = "Couldn't lay out the bed: %s" % e, False
        if n:
            head = "<b>On the bed: %d object%s</b>" % (n, "" if n == 1 else "s")
            self.pn_lbl_fit.setText(head + (("<br><span style='color:%s'>%s</span>" % (
                "#2e7d32" if fits else "#c0392b", t)) if t else ""))
        else:
            self.pn_lbl_fit.setText("<b>The bed's empty.</b>")

    def object_size(self, parts, dests):
        """1.13: an object's size on the bed - laid flat as one when its printer keeps it whole (resin)."""
        tris = [t for _n, _c, tr in parts for t in tr]
        try:
            keys = set(self.norm_target(d) for d in dests)
            if len(parts) > 1 and len(keys) == 1:
                _path, pr = self.target(dests[0])
                if not self.printer_settings(pr)[4]:
                    rr = StudioDialog._flat_raw.get(id(parts))
                    if rr and rr[0] is parts:
                        tris = [t for _n, _c, tr in rr[1] for t in tr]
                        if self.cb_flat.isChecked():
                            tris = lay_flat(tris)
        except Exception:
            pass
        return tris_size(tris)

    def pn_ghost(self):
        """The object selected now, scaled and laid flat the way 'Add to bed' would put it: [(name,
        colour, tris)] - or [] when nothing new is selected."""
        live = self.selection()
        if not live or not self.ents:
            return []
        key = tuple(id(e) for e in live)
        if key != self._sel_key or (self._waiting and key == self._done_key):
            return []
        ck = (key, self.describe(), self.unit_mm(), self.cb_flat.isChecked(), FLATTEN[0], len(self._marks),
              id(self.plan), self.cb_split.currentData())
        if self._pn_cache and self._pn_cache[0] == ck:
            self._pn_ghost_raw = self._pn_cache[2] if len(self._pn_cache) > 2 else None
            return self._pn_cache[1]
        parts, _n, _w = self.make_parts({'use_scale': True, 'layout': 'keep', 'apply_fixes': False,
                                         'per_piece': True})
        raw = [(n, self.PN_NEW_COLOUR, tr) for n, _c, tr in parts]
        if self.cb_flat.isChecked():
            parts = [(n, c, lay_piece(tr)) for n, c, tr in parts]
        parts = [(n, self.PN_NEW_COLOUR, tr) for n, _c, tr in parts]
        self._pn_ghost_raw = raw          # 1.13: as they were, for a printer that keeps the object whole
        self._pn_cache = (ck, parts, raw)
        return parts

    def preview_print_next(self):
        self._pn_pick = None
        """This page's preview: the picked printer's bed - what's on it in colour, the object selected
        now in yellow, all laid out the way they'll be sent."""
        self.bed_nav([], 0)
        key = self.pn_printer()
        _path, pr = self.target(key)
        bx, by, bz, gap, keep = self.printer_settings(pr)
        items = self.bed_items(colour_each=True, dest=key, per_piece=keep)
        try:
            ghost = self.pn_ghost()
        except Exception as e:
            ghost = []
            self.report("Couldn't read the selected object: %s" % e, bad=True)
        if ghost and not keep and len(ghost) > 1:
            raw = getattr(self, '_pn_ghost_raw', None)
            if raw and len(raw) == len(ghost):
                # 1.13: the whole object laid flat as one, the way it will be sent
                allt = [t for _n, _c, tr in raw for t in tr]
                if self.cb_flat.isChecked():
                    allt = lay_flat(allt)
            else:
                allt = [t for _n, _c, tr in ghost for t in tr]
            ghost = [(ghost[0][0], self.PN_NEW_COLOUR, allt)]
        many = max(1, int(self.pn_sp_copies.value())) if ghost else 0
        ghost = [("NEW: " + n, c, tr) for n, c, tr in ghost] * many
        allp = items + ghost
        who = pr.get('name') if pr else self.target_name("").split(" - ")[0]
        if not allp:
            self._bed_note = ["%s's bed (%s x %s mm) - empty" % (who, _fmt_mm(bx), _fmt_mm(by))]
            self.canvas.empty_text = "Click an object in the work area - it shows here, on the bed, ready to add."
            self.canvas.set_parts([], (bx, by) if self.cb_bed.isChecked() else None)
            self._shown = None
            return
        use_bed = self.cb_bed.isChecked()
        if len(allp) > 1:
            ux, uy = self.usable(bx, by)
            placed, _s = lay_out_packed([(n, tr) for n, _c, tr in allp], ux if use_bed else 0.0,
                                        uy if use_bed else 0.0, max(0.2, gap))
            allp = [(n, c, tr) for (n, tr), (_n, c, _t) in zip(placed, allp)]
        else:
            allp = [(allp[0][0], allp[0][1], stand_centred(allp[0][2]))]
        s = tris_size([t for _n, _c, tr in allp for t in tr])
        ux, uy = self.usable(bx, by)
        fits = (not use_bed) or (s[0] <= ux + 1e-6 and s[1] <= uy + 1e-6 and s[2] <= bz + 1e-6)
        shown = (bx, by) if use_bed else (s[0] * 1.15 + 10, s[1] * 1.15 + 10)
        self.canvas.empty_text = "Nothing to show"
        self.canvas.set_parts(allp, shown, None)
        self._shown = None
        n_on = len(set(i for i, (_n, _s, _p, ds) in enumerate(self._bed)
                       if any(self.norm_target(d) == key for d in ds)))
        self._bed_note = ["%s's bed (%s x %s mm): %d on it%s" % (
            who, _fmt_mm(bx), _fmt_mm(by), n_on, ("  + %d to add (yellow)" % many) if ghost else ""),
            "%s mm altogether - %s" % (" x ".join(_fmt_mm(v) for v in s),
                                       "fits" if fits else "TOO BIG for this bed")]

    def _pn_tick(self):
        """Every moment while this page shows: the preview follows what's selected, even with
        'Follow selection' off, and clears when you click off."""
        if SendClock.live is not None:
            return
        if self.tabs.currentIndex() not in (getattr(self, '_pn_index', -1), getattr(self, '_easy_index', -1)) or \
                (self.tabs.currentIndex() != self._easy_index and not self.right.isVisible()):
            return
        try:
            live = self.selection()
        except Exception:
            return
        key = tuple(id(e) for e in live)
        if key == self._pn_key:
            return
        self._pn_key = key
        if live and key != self._sel_key:
            self.watch_selection(force=True)
        else:
            self._pv_timer.start(60)

    # ------------------------------------------------------------------ checking and repairing
    def check_now(self, *_):
        if not self.ents:
            self.report("Select the object (a group, or its faces) first.", bad=True)
            return
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import Qt
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            text, bad, marks = self.run_check()
        except Exception as e:
            text, bad, marks = "Couldn't check it: %s" % e, True, []
        finally:
            QApplication.restoreOverrideCursor()
        self.txt_check.setPlainText(text)
        self._marks = marks
        if marks and self.cb_preview.currentData() != 'model':
            self.cb_preview.setCurrentIndex(self.cb_preview.findData('model'))
        self._shown = None
        self.refresh_preview()
        self.report(text.split("\n")[0] + (" - see the Repair page." if bad else ""), bad)

    def run_check(self):
        raw = self.raw_parts()
        k = self.unit_mm()
        f = self.factors()
        kk = (k * f[0], k * f[1], k * f[2])
        parts = [(n, c, scale_tris(tr, kk)) for n, c, tr in raw]
        if not parts:
            return "Nothing to check: select the object (a group, or its faces) first.", True, []
        before_open = sum(edge_report(tr)[0] for _n, _c, tr in parts)
        tot, lines, marks, warn = {}, [], [], False
        ntri = shells = many = 0
        nz = self.sp_nozzle.value() if self.cb_thin.isChecked() else 0.0
        for n, c, tr in parts:
            tr, cnt = repair_part(tr, self.repair_opts())
            for a, b in cnt.items():
                tot[a] = tot.get(a, 0) + b
            ntri += len(tr)
            try:
                shells += len([s for s in _shells(tr)[2] if len(s) >= 2])
            except Exception:
                pass
            op, mn = edge_report(tr)
            many += mn
            if op:
                marks += [(tuple(p[i] / kk[i] for i in range(3)), tuple(q[i] / kk[i] for i in range(3)))
                          for p, q in open_edge_segments(tr)]
            if nz > 0:
                th, share = thin_walls(tr, nz)
                if th is not None and share > 0.005:
                    warn = True
                    lines.append("%s: %d%% of it is thinner than the %.2f mm nozzle (about %.2f mm thick)." % (
                        n, int(round(share * 100)) or 1, nz, th))
            ov = overlapping_solids(tr)
            if ov:
                lines.append("%s: %d solid%s overlap another (fine for printing - the slicer joins them)." % (
                    n, ov, "" if ov == 1 else "s"))
        size = tris_size([t for _n, _c, tr in parts for t in tr])
        out = ["Checked %d piece%s at %s - %s mm." % (len(parts), "" if len(parts) == 1 else "s", self.describe(),
                                                   " x ".join(_fmt_mm(v) for v in size)),
               "%d triangles, %d solid%s. Open edges before repairs: %d." % (
                   ntri, shells, "" if shells == 1 else "s", before_open)]
        rl = repair_lines(tot, will=True)
        out += rl if rl else ["Nothing needed mending with the repairs ticked."]
        if marks:
            warn = True
            out.append("%d open edge%s left - real gaps, shown in red in the preview (As in the model). Try "
                       "'Fill holes' with more edges, or mend the model there." % (len(marks), "" if len(marks) == 1 else "s"))
        else:
            out.append("No gaps: every piece is closed (watertight).")
        if many:
            out.append("%d edge%s shared by more than two faces - solids touching along an edge. Usually fine; "
                       "some slicers mention it." % (many, "" if many == 1 else "s"))
        out += lines
        if nz > 0 and not any("thinner" in ln for ln in lines):
            out.append("Every wall is at least %.2f mm (your nozzle)." % nz)
        return "\n".join(out), warn, marks

    def repaired_copy(self, *_):
        if not self.ents:
            self.report("Select the object (a group, or its faces) first.", bad=True)
            return
        try:
            k = self.unit_mm()
            tris = [t for _n, _c, tr in self.raw_parts() for t in tr]
            mm = scale_tris(tris, (k, k, k))
            mm, cnt = repair_part(mm, self.repair_opts())
            back = scale_tris(mm, (1.0 / k, 1.0 / k, 1.0 / k))
            text, bad = self.tool.add_triangles_copy(self.viewport, back, "Repaired copy of %s" % self.name())
            if not bad:
                lines = repair_lines(cnt)
                text += (" " + " ".join(lines)) if lines else " (nothing needed mending)"
        except Exception as e:
            text, bad = "Couldn't make the copy: %s" % e, True
        self.report(text, bad)

    # ------------------------------------------------------------------ export
    def export_opts(self):
        return {'format': self.cb_fmt.currentData(), 'file_unit': self.cb_funit.currentData(),
                'y_up': bool(self.cb_up.currentData()), 'use_scale': self.cb_usescale.isChecked(),
                'per_piece': self.cb_perpiece.isChecked(), 'layout': self.cb_layout.currentData(),
                'colours': self.cb_colours.isChecked(), 'apply_fixes': self.cb_fixes.isChecked(),
                'view': self.cb_view.currentData(), 'png_size': self.sp_png.value()}

    def export(self, override=None, to_path=None, open_it=None):
        """Saves what's selected (the model itself is never changed). to_path: save there with no
        save box. open_it: open it afterwards (None: as ticked). Returns True if it was saved."""
        from PySide6.QtWidgets import QFileDialog, QApplication
        from PySide6.QtCore import Qt
        o = self.export_opts()
        o.update(override or {})
        self._last_files = []
        self._last_beds = []
        if not self.ents and o.get('parts') is None:
            self.report("Select the object (a group, or its faces) first.", bad=True)
            return False
        fmt = FMT.get(o['format'], FORMATS[0])
        key, label, ext, writer, kind = fmt[0], fmt[1], fmt[2], fmt[3], fmt[4]
        safe = "".join(ch for ch in (o.get('name') or self.name()) if ch not in '\\/:*?"<>|').strip() or "model"
        if o.get('use_scale') and kind != 'picture' and not o.get('name'):
            safe += " " + self.describe().replace(":", "-").replace("%", "pc").replace(" ", "")
        folder = self.st.get('last_folder') or os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.isdir(folder):
            folder = os.path.expanduser("~")
        if to_path:
            path = to_path(safe, ext)
        else:
            res = QFileDialog.getSaveFileName(self, "Save as %s" % label, os.path.join(folder, safe + ext),
                                              "%s (*%s);;All files (*)" % (label, ext))
            path = res[0] if isinstance(res, (tuple, list)) else res
            if not path:
                return False
            if not path.lower().endswith(ext):
                path += ext
            self.st['last_folder'] = os.path.dirname(path)
        if kind == 'picture':
            try:
                ok = self.canvas.picture(int(o.get('png_size', 2000))).save(path, "PNG")
            except Exception as e:
                ok, path = False, "%s (%s)" % (path, e)
            self.report(("Saved the picture:\n%s" % path) if ok else "Couldn't save the picture %s" % path, not ok)
            if ok and (self.cb_open.isChecked() if open_it is None else open_it):
                open_in_slicer([path], "")
            return bool(ok)
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            o['thin'] = key in ('3mf', 'stl', 'stla') and bool(o.get('use_scale'))
            parts, notes, warn = self.make_parts(o)
            if not parts:
                raise RuntimeError("there's nothing to save - select the object (a group, or its faces).")
            if not o.get('colours'):
                parts = [(n, (200, 200, 200), tr) for n, _c, tr in parts]
            size = tris_size([t for _n, _c, tr in parts for t in tr])
            unit_key = o.get('file_unit', 'mm')
            umm = dict((u[2], u[1]) for u in FILE_UNITS).get(unit_key, 1.0)
            if key == '3mf':
                umm, unit_key = 1.0, 'mm'                     # 3MF is always millimetres
                if o.get('layout') == 'bed' and len(parts) > 1:
                    bx, by = self.bed[0].value() / 2.0, self.bed[1].value() / 2.0
                    parts = [(n, c, [tuple((q[0] + bx, q[1] + by, q[2]) for q in t) for t in tr])
                             for n, c, tr in parts]
            if key == 'svg' and unit_key not in ('mm', 'cm', 'in'):
                umm, unit_key = 1.0, 'mm'                     # a drawing: mm, cm or inches
            if kind == 'lines':
                fparts = to_file(parts, umm, False)
                files = writer(path, fparts, view=o.get('view', 'top'), units=unit_key) if key == 'dxf2d' else \
                    writer(path, fparts, view=o.get('view', 'top'), units=unit_key, colours=o.get('colours'),
                           title=self.name(), scale_note=self.describe() if o.get('use_scale') else "full size")
                what = "a drawing of %d piece%s" % (len(parts), "" if len(parts) == 1 else "s")
            else:
                fparts = to_file(parts, umm, bool(o.get('y_up')))
                beds = self._bed_split if o.get('layout') == 'bed' else None
                if beds and len(beds) > 1 and key in ('3mf', 'stl', 'stla'):
                    # too much for one bed: a file for each bed, each opened as its own bed in the slicer
                    stem = path[:-len(ext)] if path.lower().endswith(ext) else path
                    files = []
                    only = o.get('only_bed')
                    self._last_split = [list(b) for b in beds] if only is None else None
                    if only is not None:
                        only = int(only) % len(beds)
                    for bi, bp in enumerate(beds, 1):
                        if only is not None and bi - 1 != only:
                            continue
                        if key == '3mf':
                            hx, hy = self.bed[0].value() / 2.0, self.bed[1].value() / 2.0
                            bp = [(n, c, [tuple((q[0] + hx, q[1] + hy, q[2]) for q in t) for t in tr])
                                  for n, c, tr in bp]
                        bpath = "%s - bed %d of %d%s" % (stem, bi, len(beds), ext)
                        bf = self._write_bed(bpath, ext, key, writer, to_file(bp, umm, bool(o.get('y_up'))),
                                             bool(o.get('per_piece')))
                        files += bf
                        self._last_beds.append(bf)
                    path = os.path.dirname(stem) or stem
                    if only is not None:
                        nb_ = len(beds[only])
                        what = "bed %d of %d only - %d piece%s" % (only + 1, len(beds), nb_, "" if nb_ == 1 else "s")
                    else:
                        what = "%d piece%s - too much for one bed, so on %d beds (a file for each bed)" % (
                            sum(len(b) for b in beds), "" if sum(len(b) for b in beds) == 1 else "s", len(beds))
                elif key in ('stl', 'stla') and o.get('per_piece') and len(fparts) > 1:
                    folder = path[:-len(ext)]
                    os.makedirs(folder, exist_ok=True)
                    files, used = [], set()
                    for pn, pc, ptr in fparts:
                        fn = "".join(ch for ch in pn if ch not in '\\/:*?"<>|').strip() or "piece"
                        base, i = fn, 2
                        while fn.lower() in used:
                            fn, i = "%s %d" % (base, i), i + 1
                        used.add(fn.lower())
                        fp = os.path.join(folder, fn + ext)
                        writer(fp, [(pn, pc, ptr)])
                        files.append(fp)
                    path = folder
                    what = "%d pieces, one file each, in the folder" % len(fparts)
                elif key in ('obj', 'ply', 'glb', 'gltf', 'wrl'):
                    files = writer(path, fparts, colours=bool(o.get('colours')))
                    what = "%d piece%s" % (len(fparts), "" if len(fparts) == 1 else "s")
                elif key == 'dxf3d':
                    files = writer(path, fparts, units=unit_key)
                    what = "%d piece%s as 3D faces" % (len(fparts), "" if len(fparts) == 1 else "s")
                else:
                    files = writer(path, fparts)
                    what = "%d piece%s" % (len(fparts), "" if len(fparts) == 1 else "s")
        except Exception as e:
            QApplication.restoreOverrideCursor()
            self.report("Couldn't export it: %s" % e, bad=True)
            return False
        QApplication.restoreOverrideCursor()
        self._last_files = list(files)
        msg = "Saved %s, %s mm (%s):\n%s" % (what, " x ".join(_fmt_mm(v) for v in size),
                                              o.get('scale_words') or (self.describe() if o.get('use_scale')
                                                                       else "full size"), path)
        for ln in notes:
            msg += "\n" + ln
        if self.cb_open.isChecked() if open_it is None else open_it:
            printing = key in ('3mf', 'stl', 'stla')
            msg += "\n" + (self.open_beds(files, self.ed_slicer.text().strip()) if printing else
                           open_in_slicer(files[:1], ""))
        msg += "\nYour model in the work area is just as it was."
        self.report(msg, warn)
        self.save_now()
        return True

    def _write_bed(self, bpath, ext, key, writer, fparts, per_piece):
        """Saves one bed's pieces: one file, or (STL, a file per piece) a folder for that bed."""
        if key in ('stl', 'stla') and per_piece and len(fparts) > 1:
            folder = bpath[:-len(ext)]
            os.makedirs(folder, exist_ok=True)
            files, used = [], set()
            for pn, pc, ptr in fparts:
                fn = "".join(ch for ch in pn if ch not in '\\/:*?"<>|').strip() or "piece"
                base, i = fn, 2
                while fn.lower() in used:
                    fn, i = "%s %d" % (base, i), i + 1
                used.add(fn.lower())
                fp = os.path.join(folder, fn + ext)
                writer(fp, [(pn, pc, ptr)])
                files.append(fp)
            return files
        return list(writer(bpath, fparts) or [bpath])

    def open_all_together(self, beds, slicer):
        """1.36: every bed in one window, if the slicer can (PrusaSlicer 2.9 or later). "" if it can't."""
        try:
            nm = os.path.basename(str(slicer or "")).lower()
            split = getattr(self, '_last_split', None) or []
            both = plate_slicer(slicer)
            if both and len(split) == len(beds) and str(beds[0][0]).lower().endswith('.3mf'):
                return self.open_as_plates(beds, split, slicer, both)
            if 'prusa' not in nm or len(split) != len(beds) or not str(beds[0][0]).lower().endswith('.3mf'):
                return ""
            ver, bed = prusa_setup()
            if ver is None or ver < (2, 9):
                return ""
            if bed is None:
                bed = (0.0, 0.0, self.bed[0].value(), self.bed[1].value())
            # nine to a window (that's all PrusaSlicer takes), so any more open in a second one
            tot, files, spans = len(split), [], []
            for a in range(0, tot, PRUSA_BEDS):
                lot = split[a:a + PRUSA_BEDS]
                spans.append((a + 1, a + len(lot)))
                if len(lot) == 1:
                    files.append(beds[a][0])               # one bed on its own: the file it already has
                    continue
                parts, ghosts = beds_together([[(n, tr) for n, _c, tr in b] for b in lot], bed)
                path = re.sub(r" - bed \d+ of \d+(?=\.3mf$)", " - all %d beds" % tot if tot <= PRUSA_BEDS else
                              " - beds %d to %d" % spans[-1], beds[a][0])
                if path == beds[a][0]:
                    return ""
                write_3mf_parts(path, parts, ghosts)
                files.append(path)
            single = prusa_single()                        # set to keep to one window: the rest can't open beside it
            for f in files[:1] if single else files:
                note = open_in_slicer([f], slicer)
                if not note.startswith("Opened"):
                    return ""
            words = ("%s - pick a bed at the side of PrusaSlicer to slice and print it. The tiny greyed-out 'Spacer' isn't "
                     "printed: leave it, it only keeps the beds lined up." % (
                         "%d beds, all in one window" % tot if len(files) == 1 else "%d beds" % tot))
            if len(files) > 1:
                say = ["bed %d" % p if p == q else "beds %d to %d" % (p, q) for p, q in spans]
                words += " PrusaSlicer takes %d beds in a window, so " % PRUSA_BEDS
                if single:
                    words += ("%s opened and %s saved in the same folder (PrusaSlicer is set to allow only one window - open "
                              "the rest when you've printed these)." % (say[0], " and ".join(say[1:]) + (
                                  " is" if len(files) == 2 and spans[1][0] == spans[1][1] else " are")))
                else:
                    words += "%s opened in another window of %s own." % (" and ".join(say[1:]), "its" if len(files) == 2 else "their")
            return words
        except Exception:
            import traceback
            traceback.print_exc()
            return ""

    def open_as_plates(self, beds, split, slicer, who):
        """1.40, experimental: every piece in one file for Bambu Studio or OrcaSlicer. They only make plates from a
        project file, which would change your own printer and filament settings - so the pieces go over on their
        own and their Arrange button puts them on as many plates as it takes."""
        tot = len(split)
        w, d = self.bed[0].value(), self.bed[1].value()
        first = split[:PLATES]
        path = re.sub(r" - bed \d+ of \d+(?=\.3mf$)", " - all %d beds" % tot if tot <= PLATES else
                      " - beds 1 to %d" % PLATES, beds[0][0])
        if path == beds[0][0]:
            return ""
        write_3mf_parts(path, plates_apart([[(n, tr) for n, _c, tr in b] for b in first], w, d))
        note = open_in_slicer([path], slicer)
        if not note.startswith("Opened"):
            return ""
        words = ("%d pieces for %d beds, all open in %s. Press A there (Arrange all objects) and it puts them on as many "
                 "plates as it needs. This is EXPERIMENTAL: nobody has tried it in %s yet - tell Eddy how you get on. If it "
                 "isn't right, there's a file for each bed in the same folder." % (
                     sum(len(b) for b in first), len(first), who, who))
        if tot > PLATES:
            words += " %s takes %d plates: beds %d to %d are in the folder." % (who, PLATES, PLATES + 1, tot)
        return words

    def open_beds(self, files, slicer):
        """Opens what was just saved. 1.27: when it took more than one bed, only the first bed opens in
        the slicer (starting the slicer once for every bed opened lots of copies of it, and some slicers
        won't run twice); the folder with all the beds opens too, so you load the next one when you're ready."""
        beds = [b for b in (getattr(self, '_last_beds', None) or []) if b]
        if len(beds) < 2:
            return open_in_slicer(files, slicer)
        got = self.open_all_together(beds, slicer)
        if got:
            return got
        note = open_in_slicer(beds[0], slicer)
        try:
            folder = os.path.dirname(beds[0][0])
            if hasattr(os, 'startfile') and os.path.isdir(folder):
                os.startfile(folder)
        except Exception:
            pass
        return ("Too much for one bed: %d beds saved, each its own file. Bed 1 is open in the slicer - %s "
                "The folder with the other beds is open too: load the next one when bed 1 is done."
                % (len(beds), note))

    # ------------------------------------------------------------------ odds and ends
    def report(self, text, bad=False):
        self._last = text
        self.lbl_report.setStyleSheet("color: %s;" % ("#b35900" if bad else "#2e7d32"))
        self.lbl_report.setText(text)
        self.lbl_report.setVisible(True)

    def show_info(self, *_):
        txt = INFO_TEXT
        if self._last:
            txt += "<br><br><b>Last time:</b><br>" + self._last.replace("\n", "<br>")
        box = QMessageBox(self)
        box.setWindowTitle(PLUGIN_NAME + " - Info")
        box.setText(txt)
        box.exec()


def repair_lines(n, will=False):
    """What the repairs did, in words."""
    out = []
    if n.get('zero'):
        out.append("%s %d face%s with no area." % ("Will take out" if will else "Took out", n['zero'],
                                                   "" if n['zero'] == 1 else "s"))
    if n.get('dup'):
        out.append("%s %d doubled face%s." % ("Will take out" if will else "Took out", n['dup'],
                                              "" if n['dup'] == 1 else "s"))
    if n.get('cracks'):
        out.append("%s %d hairline crack%s." % ("Will mend" if will else "Mended", n['cracks'],
                                                "" if n['cracks'] == 1 else "s"))
    if n.get('holes'):
        out.append("%s %d hole%s." % ("Will fill" if will else "Filled", n['holes'], "" if n['holes'] == 1 else "s"))
    if n.get('holes_left'):
        out.append("%d opening%s too big to fill (left open)." % (n['holes_left'], "" if n['holes_left'] == 1 else "s"))
    if n.get('turned'):
        out.append("%s %d face%s that pointed the wrong way%s." % (
            "Will turn" if will else "Turned", n['turned'], "" if n['turned'] == 1 else "s",
            " (%d solid%s inside out)" % (n['inside'], "" if n['inside'] == 1 else "s") if n.get('inside') else ""))
    return out


# ---------------------------------------------------------------------------
# The converter bar on IngeTrazo's main window
# ---------------------------------------------------------------------------
def _main_window():
    from PySide6.QtWidgets import QApplication, QMainWindow
    app = QApplication.instance()
    if app is None:
        return None
    wins = [w for w in app.topLevelWidgets() if isinstance(w, QMainWindow)]
    shown = [w for w in wins if w.isVisible()]
    return (shown or wins or [None])[0]


def find_toolbar(win=None):
    from PySide6.QtWidgets import QToolBar
    win = win or _main_window()
    return win.findChild(QToolBar, TOOLBAR_NAME) if win is not None else None


def install_toolbar(win=None):
    """Adds the converter bar along the top of the main window (once)."""
    from PySide6.QtWidgets import QToolBar
    from PySide6.QtCore import Qt
    win = win or _main_window()
    if win is None:
        return None
    tb = find_toolbar(win)
    if tb is not None:
        return tb
    cur = load_settings()
    tb = QToolBar("Scale Converter", win)
    tb.setObjectName(TOOLBAR_NAME)
    tb.setToolTip("Scale converter (%s)" % PLUGIN_NAME)
    strip = ConverterStrip(cur, tb, studio_button=True)
    eddy_window(strip, PLUGIN_NAME, EDDY_TIPS, place=False)
    tb.addWidget(strip)
    win.addToolBar(Qt.TopToolBarArea, tb)

    def vis_changed(on):
        update_settings(visible=bool(on))
    tb.visibilityChanged.connect(vis_changed)
    tb.setVisible(bool(cur.get('visible', True)))
    return tb


def show_toolbar(on=True):
    tb = find_toolbar() or (install_toolbar() if on else None)
    if tb is not None:
        tb.setVisible(bool(on))
    update_settings(visible=bool(on))


def _install_when_ready(tries=0):
    """IngeTrazo loads plugins before its window is up, so wait for the window."""
    try:
        from PySide6.QtCore import QTimer
        win = _main_window()
        if win is None or not win.isVisible():
            if tries < 240:
                QTimer.singleShot(500, lambda: _install_when_ready(tries + 1))
            return
        if load_settings().get('visible', True):
            install_toolbar(win)
    except Exception as e:
        print("%s: could not add the converter bar (%s)." % (PLUGIN_NAME, e))


try:
    _install_when_ready()
except Exception:
    pass


def _find_viewport():
    """Finds the IngeTrazo viewport: the widget that has a scene and an undo history."""
    from PySide6.QtWidgets import QApplication
    for w in QApplication.allWidgets():
        if hasattr(w, 'scene') and hasattr(w, 'history') and hasattr(w, 'notify_scene_changed'):
            return w
    return None


def open_studio(viewport=None):
    """Opens the window (or brings it to the front if it's open)."""
    dlg = ScaleStudioTool._dialog
    if dlg is not None:
        try:
            if dlg.isVisible():
                if viewport is not None:
                    dlg.viewport = viewport
                dlg.raise_()
                dlg.activateWindow()
                return dlg
        except Exception:
            pass
    viewport = viewport or _find_viewport()
    if viewport is None:
        print("%s: could not find the work area." % PLUGIN_NAME)
        return None
    try:
        tool = ScaleStudioTool()
    except TypeError:
        tool = ScaleStudioTool.__new__(ScaleStudioTool)
    dlg = StudioDialog(viewport, tool)
    ScaleStudioTool._dialog = dlg

    def closed(*_):
        ScaleStudioTool._dialog = None
        try:
            dlg._timer.stop()
        except Exception:
            pass
    dlg.finished.connect(closed)
    eddy_window(dlg, PLUGIN_NAME + " window", EDDY_TIPS, place=True)
    dlg.show()
    return dlg


# ---------------------------------------------------------------------------
# Scaling in the work area the way IngeTrazo's own Scale tool does it
# ---------------------------------------------------------------------------
try:
    from core.history import Command as _Cmd
except Exception:
    _Cmd = object


class StudioTransformCommand(_Cmd):
    """Puts the selected groups (and any loose faces) through the matrix m - scale about the
    pivot, then over to one side. A component (a group with a placement) just has its placement
    changed; a plain group has every vertex of its mesh moved (and the groups inside it). Each
    mesh is snapshotted, so Undo and Redo put back exactly what was there."""
    keeps_paint = True

    def __init__(self, groups, points, m):
        self.groups = list(groups)
        self.points = [QVector3D(p) for p in points]
        self.m = m
        self._targets = None
        self._before = self._after = None

    def _find(self):
        out = []

        def walk(g, depth=0):
            if getattr(g, 'xform', None) is not None:
                out.append((g, 'x'))           # its placement carries everything inside it
                return
            if getattr(g, 'mesh', None) is not None:
                out.append((g, 'm'))
            if depth < 16:
                for c in (getattr(g, 'children', None) or ()):
                    walk(c, depth + 1)
        for g in self.groups:
            walk(g)
        return out

    def _snap(self, scene):
        from PySide6.QtGui import QMatrix4x4
        shots = []
        for g, kind in self._targets:
            if kind == 'x':
                shots.append(QMatrix4x4(g.xform))
            else:
                shots.append((g.mesh.capture_state(), getattr(g, 'axes', None)))
        loose = scene.mesh.capture_state() if self.points else None
        return shots, loose

    def _put(self, scene, snap):
        from PySide6.QtGui import QMatrix4x4
        shots, loose = snap
        for (g, kind), v in zip(self._targets, shots):
            if kind == 'x':
                g.xform = QMatrix4x4(v)
            else:
                g.mesh.restore_state(v[0])
                try:
                    g.axes = v[1]
                except Exception:
                    pass
        if loose is not None:
            scene.mesh.restore_state(loose)
        scene.version += 1

    def do(self, scene):
        if self._after is not None:                 # redo
            self._put(scene, self._after)
            return
        self._targets = self._find()
        self._before = self._snap(scene)
        m = self.m
        for g, kind in self._targets:
            if kind == 'x':
                g.xform = m * g.xform
                continue
            gm = g.mesh
            for v in list(gm.vertices):
                gm.move_vertex(v, m.map(v.position) - v.position)
            try:
                from core.group import _remap_uvws
                _remap_uvws(gm, m)                  # textures follow
            except Exception:
                pass
            try:
                from core.group import carry_axes
                carry_axes(g, m)                    # and its own axes
            except Exception:
                pass
        if self.points:
            try:
                from core.history import _key
            except Exception:
                from core.mesh import _key
            keys = {_key(p) for p in self.points}
            for v in [v for v in scene.mesh.vertices if _key(v.position) in keys]:
                scene.mesh.move_vertex(v, m.map(v.position) - v.position)
            try:
                from core.topology import fold_nonplanar_faces
                fold_nonplanar_faces(scene.mesh)
            except Exception:
                pass
        self._after = self._snap(scene)
        scene.version += 1

    def undo(self, scene):
        if self._before is not None:
            self._put(scene, self._before)


# ---------------------------------------------------------------------------
# Tool: Ctrl+Alt+K opens the window
# ---------------------------------------------------------------------------
class ScaleStudioTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+K"
    description = ("Scale, repair and export: scales the selected object in the work area (to a model "
                   "scale, a percentage or a size), splits it into pieces with a live preview, mends it "
                   "and exports it for printing, other 3D programs, web, CAD, laser cutting or drawings. "
                   "With the real-to-model size converter.")
    _dialog = None

    def on_activate(self, viewport):
        open_studio(viewport)

    def on_deactivate(self, viewport):
        pass

    def scale_selection(self, viewport, entities, f, pivot, how, words, beside=True):
        """Scales the selection by f = (fx, fy, fz) about the pivot, in place or as a copy beside it.
        In place with beside: it's moved along X to stand just beside where it was.
        Returns (message, warning)."""
        report = {}
        fx, fy, fz = f

        def mutate(scene):
            from core.mesh import Mesh
            from core.group import Group
            if how == 'copy':
                loops = world_loops(entities)
                if not loops:
                    raise RuntimeError("A copy needs faces in the selection.")
                lo, hi = loops_bounds(loops)
                pv = pivot_point(pivot, lo, hi)

                def scaled(pt):
                    return QVector3D(pv.x() + (pt.x() - pv.x()) * fx, pv.y() + (pt.y() - pv.y()) * fy,
                                     pv.z() + (pt.z() - pv.z()) * fz)
                report.update(self._make_copy(scene, Mesh, Group, loops, lo, hi, scaled, "Scaled %s" % words))
                return
            verts, faces, meshes = collect(entities)
            if not verts:
                raise RuntimeError("Nothing to scale.")
            lo, hi = bounds(verts)
            pv = pivot_point(pivot, lo, hi)
            # (older IngeTrazo only: the vertices are moved one by one)
            size_max = max(hi.x() - lo.x(), hi.y() - lo.y(), hi.z() - lo.z(), 1e-9)
            tol = size_max * 1e-7

            def key(q):
                return (round(q.x() / tol), round(q.y() / tol), round(q.z() / tol))

            # beside: the scaled one's left side a little past where its right side was
            dx = 0.0
            if beside:
                width = hi.x() - lo.x()
                dx = hi.x() + width * COPY_GAP - (pv.x() + (lo.x() - pv.x()) * fx)

            def scaled(pt):
                return QVector3D(pv.x() + (pt.x() - pv.x()) * fx + dx, pv.y() + (pt.y() - pv.y()) * fy,
                                 pv.z() + (pt.z() - pv.z()) * fz)
            self._scale_in_place(scene, verts, faces, meshes, scaled, key)

        try:
            if how != 'copy' and _Cmd is not object:
                # IngeTrazo's own way: groups move as a whole (their meshes told they changed, so the
                # work area redraws straight away), undo puts every group back
                loops = world_loops(entities)
                if loops:
                    lo, hi = loops_bounds(loops)
                else:
                    lo, hi = bounds(collect(entities)[0])
                pv = pivot_point(pivot, lo, hi)
                dx = 0.0
                if beside:
                    width = hi.x() - lo.x()
                    dx = hi.x() + width * COPY_GAP - (pv.x() + (lo.x() - pv.x()) * fx)
                from PySide6.QtGui import QMatrix4x4
                m = QMatrix4x4()
                m.translate(QVector3D(pv.x() + dx, pv.y(), pv.z()))
                m.scale(float(fx), float(fy), float(fz))
                m.translate(QVector3D(-pv.x(), -pv.y(), -pv.z()))
                groups = [e for e in entities if _is_group(e)]
                points = []
                for e in entities:
                    if _is_group(e):
                        continue
                    if _is_face(e):
                        points += [q for q in (vertex_to_vector3d(v) for v in _face_vertices(e)) if q is not None]
                    else:
                        for a in ('a', 'b', 'v1', 'v2', 'start', 'end'):
                            q = vertex_to_vector3d(getattr(e, a, None)) if getattr(e, a, None) is not None else None
                            if q is not None:
                                points.append(q)
                if not groups and not points:
                    raise RuntimeError("Nothing to scale.")
                self._run(viewport, StudioTransformCommand(groups, points, m))
            else:
                self._run(viewport, SnapshotImport(mutate))
        except Exception as e:
            return "Scaling failed: %s" % e, True
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        try:
            viewport.update()
        except Exception:
            pass
        if report.get('lost'):
            return ("The copy at %s is missing %d of %d faces: IngeTrazo treats points closer than 0.1 mm as "
                    "one point, so details that small can't be kept in the model. To print it, use the "
                    "Export page instead - every detail is kept." % (
                        words, report['lost'], report['lost'] + report['made'])), True
        return "Scaled %s to %s%s. (Edit > Undo puts it back.)" % (
            "a copy" if how == 'copy' else "it", words,
            ", beside where it was" if (how != 'copy' and beside) else ""), False

    @staticmethod
    def _run(viewport, cmd):
        """Runs a command through the undo history. IngeTrazo keeps quiet when one fails (it puts
        the model back and notes why): that note is turned into an error here."""
        h = viewport.history
        for a in ('last_error', 'last_rejected'):
            try:
                setattr(h, a, None)
            except Exception:
                pass
        h.execute(cmd)
        err = getattr(h, 'last_error', None) or getattr(h, 'last_rejected', None)
        if err:
            raise RuntimeError(str(err))

    def clear_selection(self, viewport):
        """Nothing selected, ready for the next object (whichever way this IngeTrazo does it)."""
        scene = getattr(viewport, 'scene', None)
        done = False
        for fn in ('clear_selection', 'deselect_all', 'select_none'):
            m = getattr(scene, fn, None) or getattr(viewport, fn, None)
            if callable(m):
                try:
                    m()
                    done = True
                    break
                except Exception:
                    pass
        if not done:
            try:
                sel = getattr(scene, 'selection', None)
                if hasattr(sel, 'clear'):
                    sel.clear()
                else:
                    scene.selection = []
            except Exception:
                pass
        for fn in ('notify_selection_changed', 'notify_scene_changed', 'update'):
            m = getattr(viewport, fn, None)
            if callable(m):
                try:
                    m()
                except Exception:
                    pass

    def add_triangles_copy(self, viewport, tris, name):
        """Puts triangles (model units) into the model as a new group beside the selection."""
        loops = [([QVector3D(*a), QVector3D(*b), QVector3D(*c)], [], None) for a, b, c in tris]
        if not loops:
            return "Nothing to copy.", True
        report = {}

        def mutate(scene):
            from core.mesh import Mesh
            from core.group import Group
            lo, hi = loops_bounds(loops)
            report.update(self._make_copy(scene, Mesh, Group, loops, lo, hi, lambda q: QVector3D(q), name))
        try:
            self._run(viewport, SnapshotImport(mutate))
        except Exception as e:
            return "Couldn't make the copy: %s" % e, True
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        msg = "Put '%s' beside it (%d faces)." % (name, report.get('made', 0))
        if report.get('lost'):
            msg += " %d tiny faces couldn't be made in the model." % report['lost']
        return msg, bool(report.get('lost'))

    # ------------------------------------------------------------------ copy
    def _make_copy(self, scene, Mesh, Group, loops, lo, hi, scaled, den):
        # den: the name the copy gets
        # Put the copy beside the original (along +X) so it isn't hidden inside it.
        width = hi.x() - lo.x()
        scaled_lo = scaled(QVector3D(lo))
        offset = QVector3D(hi.x() + width * COPY_GAP - scaled_lo.x(), 0, 0)

        def P(q):
            n = scaled(q) + offset
            return VertexWrapper(n.x(), n.y(), n.z())
        target = Mesh()
        made = lost = 0
        for outer, holes, f in loops:
            try:
                nf = target.add_face([P(q) for q in outer], [[P(q) for q in h] for h in holes] or None)
            except TypeError:                          # an older IngeTrazo: holes one by one
                try:
                    nf = target.add_face([P(q) for q in outer])
                    for h in holes:
                        target.add_hole(nf, [P(q) for q in h])
                except Exception:
                    lost += 1
                    continue
            except Exception:
                lost += 1                              # too small to keep: its corners merged
                continue
            if nf is None:
                lost += 1
                continue
            made += 1
            try:
                col = getattr(f, 'attrs', {}).get('color')
                if col is not None:
                    nf.attrs['color'] = col
            except Exception:
                pass
        if made == 0:
            raise RuntimeError("None of the faces could be made at this scale (they're all smaller than "
                               "IngeTrazo's 0.1 mm). Use the Export page instead.")
        try:
            g = Group(target, name=den)
        except TypeError:
            g = Group(den)
            g.mesh = target
        try:
            g.name = den
        except Exception:
            pass
        if hasattr(scene, 'add_group'):
            scene.add_group(g)
        elif hasattr(scene, 'groups') and isinstance(scene.groups, list):
            scene.groups.append(g)
        else:
            raise RuntimeError("Could not add the scaled copy to the scene.")
        refresh_meshes([target])
        return {'made': made, 'lost': lost}

    # -------------------------------------------------------------- in place
    def _scale_in_place(self, scene, verts, faces, meshes, scaled, key):
        # Points of the selection, grouped by position (faces may hold their own
        # copies of a vertex, so every object at a position moves together).
        groups = {}
        for v in verts:
            q = vertex_to_vector3d(v)
            groups.setdefault(key(q), {'pos': q, 'objs': []})['objs'].append(v)

        seen_ids = set(id(v) for v in verts)
        sm = getattr(scene, 'mesh', None)
        if sm is not None and not any(sm is m for m in meshes):
            # Loose faces selected from the main scene mesh. Refuse if they share any
            # point with faces that are NOT selected: moving those points would drag
            # the neighbouring geometry, and not moving them would tear the mesh.
            face_ids = set(id(f) for f in faces)
            shared = set()
            for f in _items(getattr(sm, 'faces', None)):
                if id(f) in face_ids:
                    continue
                for v in _face_vertices(f):
                    q = vertex_to_vector3d(v)
                    if q is not None and key(q) in groups:
                        shared.add(key(q))
            if shared:
                raise RuntimeError(
                    "The selection is joined to other geometry at %d point(s), so scaling it "
                    "in place would distort its neighbours. Make it a group first, or use "
                    "'Scale a copy'." % len(shared))
            # Safe now: any main-mesh vertex at a selected position belongs only to the selection.
            for v in _items(getattr(sm, 'vertices', None)):
                if id(v) in seen_ids:
                    continue
                q = vertex_to_vector3d(v)
                if q is not None and key(q) in groups:
                    seen_ids.add(id(v))
                    groups[key(q)]['objs'].append(v)

        # Compute every destination before anything moves, and remember where
        # everything was so a failure can be undone.
        plan = [(g['objs'], g['pos'], scaled(g['pos'])) for g in groups.values()]
        moved = []
        failed = 0
        for objs, oldpos, newpos in plan:
            ok = True
            for o in objs:
                moved.append((o, oldpos))
                if not set_vertex(o, newpos):
                    ok = False
            if not ok:
                failed += 1

        if failed:
            for o, oldpos in moved:
                set_vertex(o, oldpos)
            raise RuntimeError(
                "Could not move %d of %d points, so the model was put back as it was. "
                "Use 'Scale a copy' instead." % (failed, len(plan)))

        touched = list(meshes)
        if sm is not None and not any(sm is m for m in touched):
            touched.append(sm)
        refresh_meshes(touched)
        print("%s: scaled %d points" % (PLUGIN_NAME, len(plan)))


# ---------------------------------------------------------------------------


def run(viewport=None):
    """Console entry point: run() opens the window."""
    return open_studio(viewport)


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
