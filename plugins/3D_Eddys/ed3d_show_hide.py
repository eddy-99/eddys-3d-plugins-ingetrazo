# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Show / Hide for IngeTrazo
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
3D Show / Hide - one small window, with a tab for each kind of thing you want out of the way
while you work. The first tab, 'Elements', has a tick for each kind of thing in the model - walls,
floors, roof, roof tiles, windows, doors, shop fronts, bricks, chimneys, gutters, pipes, fences... -
windows, doors and shop fronts built into their walls and bricks built into a wall too (just their
own faces are hidden, the wall stays). The other tabs, in build order: the floors, plates and roof of a Floor Plan building (step 1),
and the boards, roof panels and loose trusses of a Subframe (step 3). A Bridges tab hides the deck,
parapets, face walls, end and wing walls or arch infill of a 3D Bridges & Arches bridge (version 2.16).
The last tab, 'All groups',
lists every main group in the model (and the groups one level inside them): tick to show, and
tick 'Print' and click 'Select to print' to select them in the model, so 3D Scale Studio
(with 'Follow selection' ticked) takes just those groups. Ticked = shown, untick to hide. Each click is one Ctrl+Z step, using
IngeTrazo's own Hide, so Edit > Unhide brings things back too.

It's the window that Floor Plan's 'Show floors...' and Subframe's 'Show / hide...' buttons open
(on their own tab), or Ctrl+Alt+Shift+H. It floats over the model and stays open until you close
it, and opens where you left it, on the tab you last used.

Adding a tab later: write a page class like FloorsPage below (a title, refresh() and show_all())
and add it to PAGES at the bottom of the pages section.
"""

import os
import sys
import json

from tools.base import Tool
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
                               QCheckBox, QPushButton, QTabWidget, QMessageBox, QTreeWidget,
                               QTreeWidgetItem, QHeaderView)

PLUGIN_NAME = "3D Show / Hide"
VERSION = "2.28"             # 2.28: Delete on Bricks & blocks takes the bricks off walls they are built into as well, leaving the walls with their windows and doors, ready to brick again (it said to use the windows and doors plugins, which do not do that); 2.27: the other plugins can find this one when it was installed from IngeTrazo's Extensions window (it registers itself under its usual name); 2.26: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; shown in the window title, so you can tell which file is loaded. 2.25: a Signals tab (3D Railway Signals: ladders, arms, heads, gantries, signs, lever frames) and Signals on the Elements tab; 2.23: Elements - hiding windows also hides the inside face of the wall that carries the window panes' shape (more holes than openings), so every opening looks clean, downstairs as well as up; 2.22: Elements - walls with windows hidden in them are marked as changed, so the view really redraws them (it could keep showing the old picture); 2.21: Elements - windows, doors and bricks built into walls that are marked as components (like Photo to Building's walls) now really hide (the wall is made its own, as 3D Period Windows does); the "&" in the names shows properly; fascia boards and roof gables (dormers) no longer count as walls; 2.20: a Delete button by each line of the Elements tab (inside walls, the Subframe, the roof tiles...) - asks first, one undo step; 2.19: Elements - hiding built-in windows and doors hides their edges too (no wireframe left), and inside (dividing) walls have a tick of their own; 2.18: Delete... on the Groups tab - deletes the groups you click (a Subframe, inside walls...) so they can be built again, after asking, one undo step; 2.17: an Elements tab - a tick for each kind of thing in the model (walls, windows, doors, shop fronts, bricks, roof, tiles, chimneys, gutters...), windows and doors built into their walls too
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_eddy_show_hide.json")


def _items(x):
    if x is None:
        return []
    if isinstance(x, dict):
        return list(x.values())
    try:
        return list(x)
    except Exception:
        return []


def _load():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
            return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _save(**kw):
    d = _load()
    d.update(kw)
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
    except Exception:
        pass


PRINT_PIECE_KEY = "ed3d_print_piece"     # read by 3D Scale Studio: groups with the same name print as one


def _print_tag(g):
    ext = getattr(g, 'ext', None)
    if isinstance(ext, dict):
        t = ext.get(PRINT_PIECE_KEY)
        if isinstance(t, str):
            return t.strip()
    return ""


def _set_print_tag(g, name):
    ext = getattr(g, 'ext', None)
    if not isinstance(ext, dict):
        try:
            g.ext = {}
            ext = g.ext
        except Exception:
            return
    if name:
        ext[PRINT_PIECE_KEY] = name
    else:
        ext.pop(PRINT_PIECE_KEY, None)


def delete_groups_asking(parent, viewport, gs, what=None):
    """Deletes groups (and everything in them) after asking, listing them - one undo step.
    Returns True if they went."""
    ids = set(id(g) for g in gs)
    sc = getattr(viewport, 'scene', None)
    where = []

    def walk(lst, depth, gone):
        if depth > 40 or not isinstance(lst, list):
            return
        for g in lst:
            if g is None:
                continue
            if id(g) in ids and not gone:
                where.append((lst, g))
            for attr in ('children', 'groups'):
                walk(getattr(g, attr, None), depth + 1, gone or id(g) in ids)
    walk(getattr(sc, 'groups', None), 0, False)
    if not where:
        return False
    names = [str(getattr(g, 'name', '') or 'Group') for _l, g in where]
    txt = "\n".join("  " + n for n in names[:12]) + ("\n  ... and %d more" % (len(names) - 12)
                                                     if len(names) > 12 else "")
    it = "it" if len(where) == 1 else "them"
    head = ("Delete the %s - %d group%s?" % (what, len(where), "" if len(where) == 1 else "s")) if what else \
        ("Delete %d group%s, with everything in %s?" % (len(where), "" if len(where) == 1 else "s", it))
    if QMessageBox.question(parent, PLUGIN_NAME, "%s\n\n%s\n\nCtrl+Z puts %s back." % (head, txt, it),
                            QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
        return False
    try:
        viewport.history.execute(delete_command(where))
    except Exception as e:
        QMessageBox.warning(parent, PLUGIN_NAME, "Couldn't delete %s:\n%s" % (it, e))
        return False
    try:
        viewport.notify_scene_changed()
    except Exception:
        pass
    return True


def delete_command(where):
    """One undo step that takes groups out of the model: where = [(the list each is in, group)]."""
    try:
        from core.history import Command
    except Exception:
        Command = object

    class DeleteGroups(Command):
        def __init__(self):
            self.spots = []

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
            self.spots = []
            for lst, g in where:
                i = next((k for k, x in enumerate(lst) if x is g), None)
                if i is not None:
                    del lst[i]
                self.spots.append(i)
            self._tidy(scene)

        def undo(self, scene):
            for (lst, g), i in reversed(list(zip(where, self.spots))):
                if i is not None:
                    lst.insert(min(i, len(lst)), g)
            self._tidy(scene)

    return DeleteGroups()


def plugin_module(stem):
    """Another of the 3D plugins, as it's loaded (by the 3D_Eddys folder or on its own), or None."""
    for name, mod in list(sys.modules.items()):
        if mod is None:
            continue
        if name == stem or name.endswith("_" + stem) or name.endswith("." + stem):
            return mod
    return None


def hide_things(viewport, ents, hidden, is_hidden=None):
    """Hides (or shows) groups the way IngeTrazo's own Edit > Hide does, so it can be undone."""
    is_hidden = is_hidden or (lambda e: bool(getattr(e, 'hidden', False)))
    ents = [e for e in ents if is_hidden(e) != bool(hidden)]
    if not ents:
        return
    try:
        from core.history import HideCommand
        viewport.history.execute(HideCommand(ents, bool(hidden)))
    except Exception as e:
        print("%s: Hide didn't take (%s) - doing it by hand" % (PLUGIN_NAME, e))
    # anything the Hide didn't reach (a group inside another, say): done by hand
    for e in ents:
        if is_hidden(e) != bool(hidden):
            try:
                e.hidden = bool(hidden)
            except Exception:
                pass
    try:
        sc = viewport.scene
        sc.version += 1
    except Exception:
        pass
    try:
        viewport.notify_scene_changed()
    except Exception:
        pass


# ---------------------------------------------------------------------------
# The pages (one tab each)
# ---------------------------------------------------------------------------
class FloorsPage(QWidget):
    """Floor Plan: a tick for each storey's walls and one for its floor; the plates on their own."""
    key = 'floors'
    title = "1 Floors"
    plugin = "ed3d_floor_plan"

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.checks = {}
        self._shape = None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(3)
        self.lbl = QLabel()
        self.lbl.setWordWrap(True)
        lay.addWidget(self.lbl)
        self.grid_w = QWidget()
        self.grid = QGridLayout(self.grid_w)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setVerticalSpacing(1)
        lay.addWidget(self.grid_w)
        b_fl = QPushButton("Hide floors")
        b_fl.setToolTip("Hides every floor slab, floor panel and plate but keeps all the walls - the "
                        "inside walls too - so you can see every room from above.")
        b_fl.clicked.connect(self.hide_floors)
        lay.addWidget(b_fl)
        lay.addStretch(1)

    def mod(self):
        m = plugin_module(self.plugin)
        return m if m is not None and hasattr(m, 'floor_groups') else None

    def _rows(self):
        m, sc = self.mod(), self.win.scene()
        if m is None or sc is None:
            return {}, []
        return m.floor_groups(sc)

    def refresh(self):
        m = self.mod()
        if m is None:
            self._clear()
            self._shape = None
            self.lbl.setText("3D Floor Plan isn't loaded, so there are no floors to show here.")
            return
        rows, _h = self._rows()
        labels = sorted(rows, key=m._floor_order)
        shape = [(l_, bool(rows[l_]['walls']), bool(rows[l_]['floor'])) for l_ in labels]
        if shape != self._shape:
            self._shape = shape
            self._clear()
            mid = Qt.AlignHCenter | Qt.AlignVCenter
            if labels:
                for c_, txt in ((1, "Walls"), (2, "Floor")):
                    h = QLabel("<b>%s</b>" % txt)
                    h.setAlignment(mid)
                    self.grid.addWidget(h, 0, c_, mid)
            for r, (lab, has_w, has_f) in enumerate(shape, start=1):
                self.grid.addWidget(QLabel(lab), r, 0, Qt.AlignLeft | Qt.AlignVCenter)
                for c_, part, has in ((1, 'walls', has_w), (2, 'floor', has_f)):
                    if not has:
                        continue
                    cb = QCheckBox()
                    cb.setToolTip("Untick to hide the %s %s." % (lab.lower(), "walls" if part == 'walls' else
                                  ("floor" if lab not in ("Top plate", "Base plate") else "")))
                    cb.toggled.connect(lambda on, l_=lab, p_=part: self.toggle(l_, p_, on))
                    self.grid.addWidget(cb, r, c_, mid)
                    self.checks[(lab, part)] = cb
        for (lab, part), cb in self.checks.items():
            ents = rows.get(lab, {}).get(part, [])
            cb.blockSignals(True)
            cb.setChecked(not (ents and all(m._is_hidden(e) for e in ents)))
            cb.blockSignals(False)
        self.lbl.setText("Untick to hide. Hide the floors and plates to see into the rooms." if labels else
                         "No floor plan in the model yet - build one and its floors show up here.")

    def _clear(self):
        while self.grid.count():
            it = self.grid.takeAt(0)
            w = it.widget()
            if w is not None:
                w.deleteLater()
        self.checks = {}

    def toggle(self, lab, part, on):
        m = self.mod()
        if m is None:
            return
        rows, _h = self._rows()
        m.set_hidden(self.win.viewport, rows.get(lab, {}).get(part, []), not on)
        self.win.changed()

    def show_all(self):
        m = self.mod()
        if m is None:
            return
        rows, holders = self._rows()
        m.set_hidden(self.win.viewport, holders + [e for r in rows.values() for e in r['walls'] + r['floor']],
                     False)

    def hide_floors(self):
        m = self.mod()
        if m is None:
            return
        rows, holders = self._rows()
        m.set_hidden(self.win.viewport, [e for r in rows.values() for e in r['floor']], True)
        m.set_hidden(self.win.viewport, holders + [e for r in rows.values() for e in r['walls']], False)
        self.win.changed()


class RoofPage(QWidget):
    """Subframe: the roof, the fascia / barge / soffit boards and the loose trusses, so you can see
    the frame inside. The wall frames themselves are never touched."""
    key = 'roof'
    title = "3 Frame"
    plugin = "ed3d_subframe"

    def __init__(self, win):
        super().__init__()
        self.win = win
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(3)
        self.lbl = QLabel()
        self.lbl.setWordWrap(True)
        lay.addWidget(self.lbl)
        self.ticks = {}
        self.box = QVBoxLayout()
        self.box.setSpacing(1)
        lay.addLayout(self.box)
        lay.addStretch(1)
        self._built = False

    def mod(self):
        m = plugin_module(self.plugin)
        return m if m is not None and hasattr(m, 'show_hide_groups') else None

    def _build(self, m):
        if self._built:
            return
        self._built = True
        tips = getattr(m, 'SHOW_HIDE_TIPS', {})
        for k, lab, _s in m.SHOW_HIDE:
            cb = QCheckBox(lab)
            try:
                from PySide6.QtWidgets import QSizePolicy
                cb.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)    # lets the window go narrow
            except Exception:
                pass
            cb.setToolTip(tips.get(k, ""))
            cb.clicked.connect(lambda _on=False, k=k: self.flip(k))
            self.box.addWidget(cb)
            self.ticks[k] = (cb, lab)

    def refresh(self):
        m, sc = self.mod(), self.win.scene()
        if m is None:
            self.lbl.setText("3D Subframe isn't loaded, so there's nothing to show here.")
            return
        self._build(m)
        self.lbl.setText("Untick to hide it - the wall frames stay put.")
        found = m.show_hide_groups(sc) if sc is not None else {}
        for k, (cb, lab) in self.ticks.items():
            gs = found.get(k, [])
            cb.blockSignals(True)
            if not gs:
                cb.setText("%s - none" % lab)
                cb.setChecked(True)
                cb.setEnabled(False)
            else:
                hid = sum(1 for g in gs if getattr(g, 'hidden', False))
                cb.setEnabled(True)
                cb.setText("%s (%d)" % (lab, len(gs)) if hid in (0, len(gs)) else
                           "%s (%d, %d hidden)" % (lab, len(gs), hid))
                cb.setChecked(hid == 0)
            cb.blockSignals(False)

    def flip(self, key):
        m, sc = self.mod(), self.win.scene()
        if m is None or sc is None:
            return
        gs = m.show_hide_groups(sc).get(key, [])
        # shown (or partly shown) -> hide them all; all hidden -> show them all
        hide_things(self.win.viewport, gs, any(not getattr(g, 'hidden', False) for g in gs))
        self.win.changed()

    def show_all(self):
        m, sc = self.mod(), self.win.scene()
        if m is None or sc is None:
            return
        hide_things(self.win.viewport, [g for gs in m.show_hide_groups(sc).values() for g in gs], False)


class SignalsPage(RoofPage):
    """3D Railway Signals: ladders and platforms, arms, heads, gantries, signs, lever frames..."""
    key = 'signals'
    title = "Signals"
    plugin = "ed3d_signals"

    def refresh(self):
        m, sc = self.mod(), self.win.scene()
        if m is None:
            self.lbl.setText("3D Railway Signals isn't loaded, so there's nothing to show here.")
            return
        self._build(m)
        self.lbl.setText("Untick to hide it in every signal you've built.")
        found = m.show_hide_groups(sc) if sc is not None else {}
        for k, (cb, lab) in self.ticks.items():
            gs = found.get(k, [])
            cb.blockSignals(True)
            if not gs:
                cb.setText("%s - none" % lab)
                cb.setChecked(True)
                cb.setEnabled(False)
            else:
                hid = sum(1 for g in gs if getattr(g, 'hidden', False))
                cb.setEnabled(True)
                cb.setText("%s (%d)" % (lab, len(gs)) if hid in (0, len(gs)) else
                           "%s (%d, %d hidden)" % (lab, len(gs), hid))
                cb.setChecked(hid == 0)
            cb.blockSignals(False)


class BridgesPage(RoofPage):
    """3D Bridges & Arches: the deck, parapets, face walls, end and wing walls and the arch infill,
    so you can get at the rest of the bridge."""
    key = 'bridges'
    title = "Bridges"
    plugin = "ed3d_bridges_arches"

    def refresh(self):
        m, sc = self.mod(), self.win.scene()
        if m is None:
            self.lbl.setText("3D Bridges & Arches isn't loaded, so there's nothing to show here.")
            return
        self._build(m)
        self.lbl.setText("Untick to hide it - the barrels and piers stay put.")
        found = m.show_hide_groups(sc) if sc is not None else {}
        for k, (cb, lab) in self.ticks.items():
            gs = found.get(k, [])
            cb.blockSignals(True)
            if not gs:
                cb.setText("%s - none" % lab)
                cb.setChecked(True)
                cb.setEnabled(False)
            else:
                hid = sum(1 for g in gs if getattr(g, 'hidden', False))
                cb.setEnabled(True)
                cb.setText("%s (%d)" % (lab, len(gs)) if hid in (0, len(gs)) else
                           "%s (%d, %d hidden)" % (lab, len(gs), hid))
                cb.setChecked(hid == 0)
            cb.blockSignals(False)


class GroupsPage(QWidget):
    """Every main group in the model, and the groups one level inside each: tick to show or
    hide it; tick 'Print' and click 'Select to print' to select those groups in the model,
    so Scale Studio (with 'Follow selection' ticked) takes just them - a whole storey, the
    Subframe, the boards, the gutters... - without hunting through IngeTrazo's small group list."""
    key = 'groups'
    title = "Groups"
    plugin = None

    def __init__(self, win):
        super().__init__()
        self.win = win
        self._sig = None
        self._picked = set()          # ids of the groups ticked to print
        self._items = {}              # id -> (group, tree item)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(3)
        self.lbl = QLabel("Left tick: shown or hidden.  'Pick' tick: what the buttons work on.")
        self.lbl.setToolTip("Tick 'Pick' on what you want to print, then 'Select to print': those groups are "
                            "selected in the model, so Scale Studio (with 'Follow selection' ticked) has just them. "
                            "Double-click a group to select just that one.")
        self.lbl.setWordWrap(True)
        lay.addWidget(self.lbl)
        self.tree = QTreeWidget()
        self.tree.setColumnCount(3)
        self.tree.setHeaderLabels(["Shown  (untick to hide)", "Pick", "Prints as"])
        try:
            hi = self.tree.headerItem()
            hi.setToolTip(0, "The tick by each name shows or hides that group in the model - it's not for picking. "
                             "Untick to hide it; tick to show it again.")
            hi.setToolTip(1, "Tick 'Pick' on the groups you want a button below to work on (join, separate, "
                             "select to print...).")
        except Exception:
            pass
        self.tree.setIndentation(14)
        try:
            from PySide6.QtWidgets import QAbstractItemView
            try:
                self.tree.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
            except Exception:
                self.tree.setSelectionMode(QAbstractItemView.ExtendedSelection)
        except Exception:
            pass
        try:
            # drag the lines between the column headings to make any column wider or narrower
            hd = self.tree.header()
            for c_ in range(3):
                hd.setSectionResizeMode(c_, QHeaderView.Interactive)
            hd.setMinimumSectionSize(30)
            hd.setStretchLastSection(True)
            w_ = (_load().get('group_cols') or [170, 40])
            self.tree.setColumnWidth(0, int(w_[0]))
            self.tree.setColumnWidth(1, int(w_[1]))
            hd.sectionResized.connect(lambda *_a: _save(group_cols=[self.tree.columnWidth(0),
                                                                     self.tree.columnWidth(1)]))
        except Exception:
            pass
        self.tree.setMinimumHeight(60)
        self.tree.setMinimumWidth(80)
        self.tree.itemChanged.connect(self._item_changed)
        self.tree.itemDoubleClicked.connect(self._double)
        self.tree.itemClicked.connect(self._clicked)
        lay.addWidget(self.tree, 1)
        row = QGridLayout()
        row.setSpacing(2)
        b_sel = QPushButton("Select to print")
        b_sel.setToolTip("Selects every group ticked 'Pick' in the model (and nothing else), so Scale "
                         "Studio - with 'Follow selection' ticked - sizes and prints just those.")
        b_sel.clicked.connect(self.select_picked)
        b_clr = QPushButton("Clear all Pick ticks")
        b_clr.setToolTip("Unticks every 'Pick' box.")
        b_clr.clicked.connect(self.clear_picks)
        b_only = QPushButton("Show only these")
        b_only.setToolTip("Hides every main group that has nothing ticked 'Pick' in it, so you see just "
                          "what you're going to print. 'Show everything' brings the rest back.")
        b_only.clicked.connect(self.show_only_picked)
        row.addWidget(b_sel, 0, 0, 1, 2)
        row.addWidget(b_clr, 1, 0)
        row.addWidget(b_only, 1, 1)
        b_join = QPushButton("Join as one print piece...")
        b_join.setToolTip("Click the groups that print together (Ctrl+click for more - say a wall's ground "
                          "and first floor), then this: give the piece a name, and Scale Studio prints them as "
                          "one piece - no joining in 'Plan the pieces'. Saved with your model.")
        b_join.clicked.connect(lambda *_a: self.join_piece(hide=False))
        b_sep = QPushButton("Separate")
        b_sep.setToolTip("The groups you've clicked print on their own again (their 'Prints as' is cleared).")
        b_sep.clicked.connect(self.separate_piece)
        b_jh = QPushButton("Join && hide...")
        b_jh.setToolTip("Joins the clicked groups into one print piece (as 'Join as one print piece') and hides "
                        "them, so what's left is easier to see and pick. Tick them to show them again.")
        b_jh.clicked.connect(lambda *_a: self.join_piece(hide=True))
        row.addWidget(b_join, 2, 0)
        row.addWidget(b_jh, 2, 1)
        row.addWidget(b_sep, 3, 0, 1, 2)
        b_del = QPushButton("Delete...")
        b_del.setToolTip("Deletes the groups you've clicked in the list (Ctrl+click for more) - or, if none are "
                         "clicked, the ones ticked 'Pick' - so you can build them again (a Subframe, inside "
                         "walls after a new opening...). It asks first, and one Ctrl+Z puts them all back.")
        b_del.clicked.connect(self.delete_groups)
        row.addWidget(b_del, 4, 0, 1, 2)
        lay.addLayout(row)
        self.lbl_n = QLabel()                 # how many are ticked 'Pick' (kept up to date)
        lay.addWidget(self.lbl_n)
        self.lbl2 = QLabel()                  # what you just did (stays until you do something else)
        self.lbl2.setWordWrap(True)
        lay.addWidget(self.lbl2)

    # ---- the model's groups
    def _tops(self):
        sc = self.win.scene()
        return [g for g in _items(getattr(sc, 'groups', None)) if g is not None] if sc is not None else []

    @staticmethod
    def _kids(g):
        return [c for c in _items(getattr(g, 'children', None))
                if c is not None and (getattr(c, 'children', None) is not None or getattr(c, 'mesh', None) is not None)]

    @staticmethod
    def _name(g):
        return str(getattr(g, 'name', '') or 'Group')

    def refresh(self):
        tops = self._tops()
        rows = self._rows(tops)
        sig = tuple(path for path, _g, _par in rows)
        if sig != self._sig:
            self._sig = sig
            self._rebuild(rows)
        else:
            # the same groups: keep the list (and what's clicked and opened), just catch up with them
            for path, g, _par in rows:
                if path in self._items:
                    self._items[path] = (g, self._items[path][1])
        self._sync()

    def _rows(self, tops):
        """[(path, group, parent path)] - each named by its place in the model (by names, which stay the
        same while you work, so the list isn't rebuilt - and what you've clicked isn't lost - all the time)."""
        out, seen = [], {}

        def key(base):
            seen[base] = seen.get(base, 0) + 1
            return base if seen[base] == 1 else "%s#%d" % (base, seen[base])
        for t in tops:
            tp = key(self._name(t))
            out.append((tp, t, None))
            for c in self._kids(t):
                out.append((key(tp + "/" + self._name(c)), c, tp))
        return out

    def _rebuild(self, rows):
        open_, sel_ = set(), set()
        for path, (_g, it) in self._items.items():
            try:
                if it.isExpanded():
                    open_.add(path)
                if it.isSelected():
                    sel_.add(path)
            except Exception:
                pass
        self.tree.blockSignals(True)
        self.tree.clear()
        self._items = {}
        live = set()
        for path, g, par in rows:
            it = QTreeWidgetItem([self._name(g), "", ""])
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(0, Qt.Checked)
            it.setCheckState(1, Qt.Unchecked)
            it.setData(0, Qt.UserRole, path)
            if par is None or par not in self._items:
                self.tree.addTopLevelItem(it)
            else:
                self._items[par][1].addChild(it)
            self._items[path] = (g, it)
            live.add(path)
        for path, (_g, it) in self._items.items():
            if it.childCount():
                it.setExpanded(path in open_)     # just the main groups, until you open one (its arrow)
            if path in sel_:
                it.setSelected(True)
        self._picked &= live
        self.tree.blockSignals(False)
        if not rows:
            self.lbl2.setText("No groups in the model yet.")

    def _sync(self):
        self.tree.blockSignals(True)
        for gid, (g, it) in self._items.items():
            it.setCheckState(0, Qt.Unchecked if getattr(g, 'hidden', False) else Qt.Checked)
            it.setCheckState(1, Qt.Checked if gid in self._picked else Qt.Unchecked)
            it.setText(2, _print_tag(g))
        self.tree.blockSignals(False)
        n = len(self._picked)
        self.lbl_n.setText("%d group%s ticked 'Pick'." % (n, "" if n == 1 else "s") if n else
                          "Nothing ticked 'Pick'.")

    def _item_changed(self, it, col):
        gid = it.data(0, Qt.UserRole)
        g = self._items.get(gid, (None, None))[0]
        if g is None:
            return
        if col == 0:
            hide_things(self.win.viewport, [g], it.checkState(0) != Qt.Checked)
            self.win.changed()
        elif col == 1:
            if it.checkState(1) == Qt.Checked:
                self._picked.add(gid)
            else:
                self._picked.discard(gid)
            self._sync()

    def _select(self, gs):
        """Selects the groups in the model (so they light up), whichever way this IngeTrazo does it.
        Returns how it was done, or None."""
        sc, vp = self.win.scene(), self.win.viewport
        if sc is None:
            return None
        how = None
        # IngeTrazo's own 'select these' first, if it has one
        for owner in (sc, vp):
            for fn in ('set_selection', 'select_only', 'select_entities', 'select'):
                m = getattr(owner, fn, None)
                if callable(m) and how is None:
                    try:
                        m(list(gs))
                        how = fn
                    except Exception:
                        pass
        if how is None:
            sel = getattr(sc, 'selection', None)
            try:
                if hasattr(sel, 'clear') and hasattr(sel, 'add'):
                    sel.clear()
                    for g in gs:
                        sel.add(g)
                    how = 'selection.add'
                elif hasattr(sel, 'clear') and hasattr(sel, 'append'):
                    sel.clear()
                    sel.extend(gs)
                    how = 'selection list'
                else:
                    sc.selection = type(sel)(gs) if sel is not None else list(gs)
                    how = 'selection set'
            except Exception as e:
                self.lbl2.setText("Couldn't select it: %s" % e)
                return None
        for owner in (sc, vp):
            for fn in ('notify_selection_changed', 'selection_changed', 'notify_scene_changed'):
                m = getattr(owner, fn, None)
                if callable(m):
                    try:
                        m()
                    except Exception:
                        pass
        for fn in ('update', 'repaint'):
            m = getattr(vp, fn, None)
            if callable(m):
                try:
                    m()
                except Exception:
                    pass
        try:
            sc.version += 1
        except Exception:
            pass
        n_ = len(_items(getattr(sc, 'selection', None)))
        print("%s: selected %d group(s) by %s; the selection now holds %d" % (PLUGIN_NAME, len(gs), how, n_))
        return how

    def _clicked(self, it, col):
        # one click on a group lights it up in the model (it's selected there)
        gid = it.data(0, Qt.UserRole)
        g = self._items.get(gid, (None, None))[0]
        if g is None:
            return
        if getattr(g, 'hidden', False):
            self.lbl2.setText("'%s' is hidden - tick it to show it, then click it to light it up." % self._name(g))
            return
        gs = [x for x in self._clicked_groups() if not getattr(x, 'hidden', False)] or [g]
        how = self._select(gs)
        if how:
            self.lbl2.setText("Lit up in the model: %s" % ", ".join(self._name(x) for x in gs[:4]) +
                              (" and %d more" % (len(gs) - 4) if len(gs) > 4 else ""))

    def _targets(self):
        """What the join buttons work on: the groups ticked 'Pick' - or, with none ticked, what's selected
        in the model (groups, or the groups the selected faces are in) - or the ones clicked in the list."""
        return self._picked_groups() or self._model_groups() or self._clicked_groups()

    def _model_groups(self):
        """The groups selected in the model: a selected face counts as the group it's in."""
        sc = self.win.scene()
        sel = _items(getattr(sc, 'selection', None)) if sc is not None else []
        if not sel:
            return []
        out, seen = [], set()

        def add(g):
            if g is not None and id(g) not in seen:
                seen.add(id(g))
                out.append(g)
        faces = []
        for e in sel:
            if getattr(e, 'children', None) is not None or getattr(e, 'mesh', None) is not None:
                add(e)                                  # a group
            else:
                faces.append(e)                         # a face (or an edge)
        if faces:
            # which group's mesh each face is in
            owner = {}

            def walk(g, depth=0):
                m = getattr(g, 'mesh', None)
                for f in _items(getattr(m, 'faces', None)):
                    owner[id(f)] = g
                for ed in _items(getattr(m, 'edges', None)):
                    owner[id(ed)] = g
                if depth < 20:
                    for c in _items(getattr(g, 'children', None)):
                        walk(c, depth + 1)
            for t in _items(getattr(sc, 'groups', None)):
                walk(t)
            for f in faces:
                add(owner.get(id(f)))
        return out

    def _clicked_groups(self):
        out = []
        for it in self.tree.selectedItems():
            g = self._items.get(it.data(0, Qt.UserRole), (None, None))[0]
            if g is not None:
                out.append(g)
        return out

    def join_piece(self, hide=False):
        try:
            self._join_piece(bool(hide))
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.lbl2.setText("Couldn't join them: %s" % e)

    def _join_piece(self, hide=False):
        """The clicked groups print as one piece (a name kept on each, saved with the model)."""
        from PySide6.QtWidgets import QInputDialog
        gs = self._targets()
        if len(gs) < 1:
            self.lbl2.setText("Tick 'Pick' on the groups that print together first - or select them in the model "
                              "(Ctrl+click), then the button.")
            return
        have = sorted(set(t for t in (_print_tag(g) for g in self._all_groups()) if t))
        first = _print_tag(gs[0]) or self._name(gs[0]).split(" - ")[-1]
        name, ok = QInputDialog.getItem(self, PLUGIN_NAME, "A name for this print piece (pick one you've made "
                                        "to add these to it):", [first] + [h for h in have if h != first], 0, True)
        name = str(name or "").strip() if ok else ""
        if not name:
            return
        for g in gs:
            _set_print_tag(g, name)
        self._picked = set()                   # done with those: the ticks clear for the next lot
        self._touched()
        n_ = sum(1 for g in self._all_groups() if _print_tag(g) == name)
        msg = ("\u2714 '%s' prints as one piece (%d group%s). Scale Studio does the rest - no joining "
               "needed in 'Plan the pieces'." % (name, n_, "" if n_ == 1 else "s"))
        if hide:
            try:
                sc = self.win.scene()
                sc.selection.clear()               # nothing selected, so hidden things aren't lit up
            except Exception:
                pass
            hide_things(self.win.viewport, gs, True)
            still = [g for g in gs if not getattr(g, 'hidden', False)]
            self.tree.clearSelection()
            self.win.changed()
            msg += (" Hidden - tick them to show them again." if not still else
                    " (%d couldn't be hidden.)" % len(still))
        self.lbl2.setText(msg)

    def delete_groups(self):
        """Deletes the clicked groups (or those ticked 'Pick'), after asking - one undo step."""
        gs = self._clicked_groups()
        if not gs:
            gs = [self._items[p][0] for p in self._picked if p in self._items]
        if not gs:
            self.lbl2.setText("Click the groups to delete in the list first (Ctrl+click for more).")
            return
        # a group inside another one that's going too goes with it
        ids = set(id(g) for g in gs)
        sc = self.win.scene()
        where = []                       # (list it's in, group)

        def walk(lst, depth, gone):
            if depth > 40 or not isinstance(lst, list):
                return
            for g in lst:
                if g is None:
                    continue
                if id(g) in ids and not gone:
                    where.append((lst, g))
                for attr in ('children', 'groups'):
                    walk(getattr(g, attr, None), depth + 1, gone or id(g) in ids)
        walk(getattr(sc, 'groups', None), 0, False)
        if not where:
            return
        names = [self._name(g) for _l, g in where]
        txt = "\n".join("  " + n for n in names[:12]) + ("\n  ... and %d more" % (len(names) - 12)
                                                         if len(names) > 12 else "")
        if QMessageBox.question(self, PLUGIN_NAME, "Delete %d group%s, with everything in %s?\n\n%s\n\n"
                                "Ctrl+Z puts %s back." % (len(where), "" if len(where) == 1 else "s",
                                                           "it" if len(where) == 1 else "them", txt,
                                                           "it" if len(where) == 1 else "them"),
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        try:
            self.win.viewport.history.execute(delete_command(where))
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Couldn't delete them:\n%s" % e)
            return
        try:
            self.win.viewport.notify_scene_changed()
        except Exception:
            pass
        self._picked = set()
        self.lbl2.setText("Deleted: %s. Ctrl+Z puts %s back." % (", ".join(names[:6]) + (
            " and %d more" % (len(names) - 6) if len(names) > 6 else ""), "it" if len(names) == 1 else "them"))
        self.win.changed()

    def separate_piece(self):
        gs = [g for g in self._targets() if _print_tag(g)]
        if not gs:
            self.lbl2.setText("Tick 'Pick' on the joined groups to separate (their 'Prints as' shows a name).")
            return
        for g in gs:
            _set_print_tag(g, "")
        self._picked = set()
        self._touched()
        self.lbl2.setText("%d group%s will print on %s own again." % (len(gs), "" if len(gs) == 1 else "s",
                                                                     "its" if len(gs) == 1 else "their"))

    def _all_groups(self):
        return [g for g, _it in self._items.values()]

    def _touched(self):
        # the model has changed (so it's saved), and the list shows the new names
        sc = self.win.scene()
        for fn in ('mark_modified', 'set_modified', 'mark_dirty'):
            m = getattr(sc, fn, None)
            if callable(m):
                try:
                    m()
                    break
                except Exception:
                    pass
        try:
            sc.modified = True
        except Exception:
            pass
        try:
            sc.version += 1
        except Exception:
            pass
        try:
            self.win.viewport.notify_scene_changed()
        except Exception:
            pass
        self._sync()

    def _double(self, it, col):
        # double-click a group: it's the only one ticked to print, and it's selected at once
        gid = it.data(0, Qt.UserRole)
        if gid in self._items:
            self._picked = {gid}
            self._sync()
            self.select_picked()

    def _picked_groups(self):
        return [self._items[i][0] for i in self._picked if i in self._items]

    def select_picked(self):
        sc = self.win.scene()
        gs = self._picked_groups()
        if sc is None:
            return
        if not gs:
            self.lbl2.setText("Tick 'Pick' on the groups you want first (or double-click one).")
            return
        hid = [g for g in gs if getattr(g, 'hidden', False)]
        if hid:
            hide_things(self.win.viewport, hid, False)       # can't print what you can't see
        if not self._select(gs):
            return
        names = ", ".join(self._name(g) for g in gs[:4]) + (" and %d more" % (len(gs) - 4) if len(gs) > 4 else "")
        self.lbl2.setText("\u2714 Selected: %s. Scale Studio (with 'Follow selection' ticked) now has just "
                          "these." % names)

    def clear_picks(self):
        self._picked = set()
        self._sync()

    def show_only_picked(self):
        gs = self._picked_groups()
        if not gs:
            self.lbl2.setText("Tick 'Pick' on the groups you want first.")
            return
        keep = set(self._picked)
        rows = self._rows(self._tops())
        kids_of = {}
        for path, g, par in rows:
            if par is not None:
                kids_of.setdefault(par, []).append((path, g))
        hide, show = [], []
        for path, t, par in rows:
            if par is not None:
                continue
            kids = kids_of.get(path, [])
            if path in keep:
                show.append(t)
                continue
            if any(cp in keep for cp, _c in kids):
                show.append(t)                     # its picked groups stay; the rest of it goes
                for cp, c in kids:
                    (show if cp in keep else hide).append(c)
            else:
                hide.append(t)
        hide_things(self.win.viewport, show, False)
        hide_things(self.win.viewport, hide, True)
        self.win.changed()

    def show_all(self):
        every = [g for g, _it in self._items.values()]
        hide_things(self.win.viewport, every, False)


# ---------------------------------------------------------------------------
# Elements: a tick for each kind of thing in the model
# ---------------------------------------------------------------------------
# (key, label) in the order shown
ELEMENTS = [('walls', "Walls"), ('inside', "Inside (dividing) walls"), ('floors', "Floors & plates"), ('windows', "Windows"), ('doors', "Doors"),
            ('shop', "Shop fronts"), ('bricks', "Bricks & blocks"), ('timber', "Timber cladding"),
            ('roof', "Roof (slopes & panels)"), ('tiles', "Roof tiles & slates"), ('tin', "Corrugated iron"),
            ('boards', "Fascia, barge & soffit boards"), ('frame', "Subframe (frame & trusses)"),
            ('chimneys', "Chimneys"), ('gutters', "Gutters & downpipes"), ('pipes', "Soil & waste pipes"),
            ('canopies', "Canopies"), ('fences', "Fences & gates"), ('bridges', "Bridges & arches"),
            ('signals', "Signals")]
PLUGIN_KIND = {"3D Brick & Block Studio": 'bricks', "3D Wood Planking": 'timber', "3D Roof Tiles": 'tiles',
               "3D Corrugated Iron": 'tin', "3D Chimneys": 'chimneys', "3D Period Doors": 'doors',
               "3D Period Windows": 'windows', "3D Gutters & Downpipes": 'gutters',
               "3D Soil & Waste Pipes": 'pipes', "3D Canopies": 'canopies', "3D Station Canopies": 'canopies',
               "3D Fences & Gates": 'fences', "3D Shop Fronts": 'shop', "3D Bridges & Arches": 'bridges',
               "3D Railway Signals": 'signals'}
DEFAULT_LAYER_NAMES = {"3D Brick & Block Studio": "Walls - brick & block", "3D Wood Planking": "Walls - timber cladding",
                       "3D Roof Tiles": "Roofs - tiles & slates", "3D Corrugated Iron": "Roofs - corrugated iron",
                       "3D Chimneys": "Chimneys", "3D Period Doors": "Doors", "3D Period Windows": "Windows",
                       "3D Gutters & Downpipes": "Gutters & downpipes", "3D Soil & Waste Pipes": "Soil & waste pipes",
                       "3D Canopies": "Canopies", "3D Fences & Gates": "Fences & gates",
                       "3D Shop Fronts": "Shop fronts", "3D Railway Signals": "Signals"}
# words in a group's name (lower case) -> kind; the first that fits wins
NAME_KINDS = [(('signal - ',), 'signals', 'start'),
              (('roof slope', 'roof panel'), 'roof', 'start'),
              (('roof - ',), 'tiles', 'start'), (('sheeting - ',), 'tin', 'start'),
              (('subframe', 'roof truss'), 'frame', 'start'),
              (('fascia', 'barge', 'soffit'), 'boards', 'start'),
              (('door leaf', 'glass - door leaf'), 'doors', 'start'),
              (('casement ', 'glass - casements'), 'windows', 'start'),
              (('shop front', 'lobby'), 'shop', 'in'),
              (('inside wall', 'dividing wall', 'partition'), 'inside', 'in'),
              ((' - wall', 'gable'), 'walls', 'in'),
              (('wall',), 'walls', 'start'),
              (('floor', 'base plate', 'top plate', 'ceiling', 'ledge', 'slab'), 'floors', 'in'),
              (('chimney', 'pot', 'roof vent', 'doig'), 'chimneys', 'in'),
              (('gutter', 'downpipe', 'hopper'), 'gutters', 'in'),
              (('soil', 'waste', 'stack'), 'pipes', 'in'),
              (('canopy',), 'canopies', 'in'), (('fence', 'gate'), 'fences', 'in'),
              (('corrugated',), 'tin', 'in'), (('plank', 'cladding', 'weatherboard'), 'timber', 'in'),
              (('ridge', 'tile', 'slate'), 'tiles', 'in'),
              (('brick', 'walling', 'quoin', 'coping', 'rubble', 'block'), 'bricks', 'in'),
              (('window',), 'windows', 'in'), (('door',), 'doors', 'in'),
              (('bridge', 'arch', 'parapet', 'deck', 'pier', 'abutment'), 'bridges', 'in')]
# the record 3D Period Windows / Doors / Shop Fronts keep on a wall with them built in
OPENINGS_KEY = "ed3d_openings"
BUILT_KIND = {'window': 'windows', 'door': 'doors', 'shopfront': 'shop'}
BRICK_MATS = ("brick", "mortar", "block", "flint")
PAINT_KINDS = ((("window paint",), 'windows'), (("door paint", "ironmongery"), 'doors'),
               (("shop front paint", "stallriser", "lettering", "gilt", "granite", "vitrolite"), 'shop'))


def _layer_kinds():
    """{layer name: kind} - the layers 3D Layers & Colours puts each plugin's builds on."""
    names = dict(DEFAULT_LAYER_NAMES)
    lc = plugin_module("ed3d_layers_colours")
    try:
        if lc is not None and hasattr(lc, 'load_settings'):
            names.update(lc.load_settings().get('layers') or {})
    except Exception:
        pass
    return {lay: PLUGIN_KIND[pl] for pl, lay in names.items() if pl in PLUGIN_KIND and lay}


def _kids(g):
    out = []
    for attr in ('children', 'groups'):
        out += [c for c in _items(getattr(g, attr, None)) if getattr(c, 'mesh', None) is not None
                or _items(getattr(c, 'children', None))]
    return out


def _has_faces(g):
    return bool(_items(getattr(getattr(g, 'mesh', None), 'faces', None)))


def kind_of(g, layers):
    """What kind of thing a group is, or None (look inside it)."""
    ext = getattr(g, 'ext', None)
    if isinstance(ext, dict):
        if isinstance(ext.get('ed3d_door_leaf'), dict):
            return 'doors'
        if isinstance(ext.get('ed3d_window_leaf'), dict):
            return 'windows'
    nm = str(getattr(g, 'name', '') or '')
    low = nm.lower()
    if low.startswith(('boards - ', 'boards for ')):
        return 'boards'
    if low.startswith(('tiled - ', 'floor plan', 'top plate with walls', 'roof gable')):
        return None                                  # holders: what's inside them counts
    lay = getattr(g, 'layer', None)
    if isinstance(lay, str) and lay in layers:
        return layers[lay]
    for words, kind, how in NAME_KINDS:
        if any((low.startswith(w) if how == 'start' else w in low) for w in words):
            return kind
    return None


def _pos3(v):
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
    L = (nx * nx + ny * ny + nz * nz) ** 0.5
    return (nx / L, ny / L, nz / L) if L > 1e-15 else None


def _drop(n):
    """The two axes to look at a face along (dropping its main one)."""
    ax = max(range(3), key=lambda k: abs(n[k]))
    return [k for k in range(3) if k != ax]


def _pip(q, poly, ax):
    i0, i1 = ax
    x, y = q[i0], q[i1]
    inside = False
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if (a[i1] > y) != (b[i1] > y):
            t = (y - a[i1]) / (b[i1] - a[i1])
            if x < a[i0] + t * (b[i0] - a[i0]):
                inside = not inside
    return inside


def _inner_point(pts, n):
    """A point inside a face (its middle, or the middle of one of its corners if it's L shaped)."""
    ax = _drop(n)
    c = tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
    if _pip(c, pts, ax):
        return c
    for i in range(1, len(pts) - 1):
        t = tuple((pts[0][k] + pts[i][k] + pts[i + 1][k]) / 3.0 for k in range(3))
        if _pip(t, pts, ax):
            return t
    return c


_BUILT_CACHE = {}


def built_in_faces(g):
    """{kind: [faces]} for a wall group: the faces of the windows, doors and shop fronts built into it
    (found from the shapes the wall's record keeps of each one), and bricks or blocks built into it
    (by their colour). The wall's own faces are never in it."""
    mesh = getattr(g, 'mesh', None)
    faces = _items(getattr(mesh, 'faces', None))
    key = (id(mesh), len(faces))
    got = _BUILT_CACHE.get(id(g))
    if got is not None and got[0] == key:
        return got[1]
    out = {}
    ext = getattr(g, 'ext', None)
    rec = ext.get(OPENINGS_KEY) if isinstance(ext, dict) else None
    cell = 0.05
    grid = {}
    shapes = []
    rec_items = (rec.get('items') or []) if isinstance(rec, dict) else []
    rec_kinds = [BUILT_KIND.get(it.get('kind', 'window'), 'windows') for it in rec_items]
    for item in rec_items:
        kind = BUILT_KIND.get(item.get('kind', 'window'), 'windows')
        for so in item.get('solids') or []:
            fl = so.get('f') if isinstance(so, dict) else so
            for f in fl or []:
                pts = [tuple(float(c) for c in p) for p in f]
                if len(pts) < 3:
                    continue
                n = _newell(pts)
                if n is None:
                    continue
                d = sum(n[k] * pts[0][k] for k in range(3))
                lo = [min(p[k] for p in pts) - 1e-5 for k in range(3)]
                hi = [max(p[k] for p in pts) + 1e-5 for k in range(3)]
                si = len(shapes)
                shapes.append((kind, pts, n, d, lo, hi, _drop(n)))
                rng = [range(int(lo[k] // cell), int(hi[k] // cell) + 1) for k in range(3)]
                if len(rng[0]) * len(rng[1]) * len(rng[2]) > 20000:
                    continue
                for a in rng[0]:
                    for b in rng[1]:
                        for c_ in rng[2]:
                            grid.setdefault((a, b, c_), []).append(si)
    for f in faces:
        pts = [q for q in (_pos3(v) for v in _items(getattr(f, 'vertices', None))) if q is not None]
        if len(pts) < 3:
            continue
        hit = None
        if shapes:
            n = _newell(pts)
            if n is not None:
                c = _inner_point(pts, n)
                for si in grid.get((int(c[0] // cell), int(c[1] // cell), int(c[2] // cell)), ()):
                    kind, sp, sn, sd, lo, hi, ax = shapes[si]
                    if not all(lo[k] <= c[k] <= hi[k] for k in range(3)):
                        continue
                    if abs(sum(sn[k] * n[k] for k in range(3))) < 0.999:
                        continue
                    if abs(sum(sn[k] * c[k] for k in range(3)) - sd) > 2e-5:
                        continue
                    if _pip(c, sp, ax):
                        hit = kind
                        break
        if hit is None and rec_items:
            # the inside face of the wall, cut to the shape of the panes (more holes than openings):
            # it goes with the windows, or the opening shows their shape in reverse when they're hidden
            try:
                nh = len(_items(getattr(f, 'holes', None)) or _items(getattr(f, 'hole_loops', None)))
            except Exception:
                nh = 0
            if nh > len(rec_items):
                hit = 'windows' if 'windows' in rec_kinds else rec_kinds[0]
        if hit is None:
            a = getattr(f, 'attrs', None)
            mat = str(a.get('mat') or '').lower() if isinstance(a, dict) else ''
            if mat and any(w in mat for w in BRICK_MATS):
                hit = 'bricks'
            elif mat and shapes:
                # a corner the shapes missed: by its paint (only on a wall with windows / doors in it)
                for words, kind in (PAINT_KINDS):
                    if any(w in mat for w in words):
                        hit = kind
                        break
        if hit is not None:
            out.setdefault(hit, []).append(f)
    # their edges too - so no wireframe is left when they're hidden - but not the ones they share with
    # the wall (round the opening)
    kind_of_face = {}
    for k, fs in out.items():
        for f in fs:
            kind_of_face[id(f)] = k
    if kind_of_face:
        for e in _items(getattr(mesh, 'edges', None)):
            fs = _items(getattr(e, 'faces', None))
            if not fs:
                continue
            ks = set(kind_of_face.get(id(f)) for f in fs)
            if len(ks) == 1 and None not in ks:
                out.setdefault(('edges', ks.pop()), []).append(e)
    if len(_BUILT_CACHE) > 400:
        _BUILT_CACHE.clear()
    _BUILT_CACHE[id(g)] = (key, out)
    return out


def model_elements(scene):
    """{kind: [groups and faces]} for everything in the model."""
    layers = _layer_kinds()
    found = {}

    def walk(g, depth):
        if depth > 30 or getattr(g, 'billboard', False):
            return
        kind = kind_of(g, layers)
        if kind is not None:
            found.setdefault(kind, []).append(g)
            if kind in ('walls', 'inside') and _has_faces(g):
                try:
                    for k, fs in built_in_faces(g).items():
                        found.setdefault(k, []).extend(fs)
                except Exception as e:
                    print("%s: %s" % (PLUGIN_NAME, e))
            return
        for c in _kids(g):
            walk(c, depth + 1)
    for g in _items(getattr(scene, 'groups', None)):
        walk(g, 0)
    return found


def _ent_hidden(e):
    a = getattr(e, 'attrs', None)
    if isinstance(a, dict) and getattr(e, 'mesh', None) is None and getattr(e, 'children', None) is None:
        return bool(a.get('hidden')) or bool(getattr(e, 'hidden', False))    # a face (or an edge)
    return bool(getattr(e, 'hidden', False))


def set_hidden_ents(viewport, ents, hidden):
    """Groups and faces hidden (or shown) the way IngeTrazo's own Edit > Hide does - one undo step."""
    ents = [e for e in ents if _ent_hidden(e) != bool(hidden)]
    if not ents:
        return
    try:
        from core.history import HideCommand
        viewport.history.execute(HideCommand(ents, bool(hidden)))
    except Exception as e:
        print("%s: Hide didn't take (%s) - doing it by hand" % (PLUGIN_NAME, e))
    for e in ents:
        if _ent_hidden(e) == bool(hidden):
            continue
        try:
            a = getattr(e, 'attrs', None)
            if isinstance(a, dict) and getattr(e, 'mesh', None) is None:
                if hidden:
                    a['hidden'] = True
                else:
                    a.pop('hidden', None)
            if getattr(e, 'mesh', None) is not None or getattr(e, 'children', None) is not None \
                    or not isinstance(a, dict) or hasattr(e, 'hidden'):
                e.hidden = bool(hidden)
        except Exception:
            pass
    try:
        viewport.scene.version += 1
    except Exception:
        pass
    try:
        viewport.notify_scene_changed()
    except Exception:
        pass


BUILT_IN_KINDS = ('windows', 'doors', 'shop', 'bricks')


def unshare_walls(found, viewport=None):
    """Walls with windows, doors or bricks built in that are marked as components (Photo to Building's
    are): IngeTrazo won't redraw faces hidden inside a component, so each such wall is made its own,
    the way 3D Period Windows does when it builds a window in. Nothing else about the wall changes."""
    n = 0
    for w in found.get('walls', []) + found.get('inside', []):
        try:
            if getattr(w, 'component', False) and _has_faces(w) and any(
                    k in BUILT_IN_KINDS for k in built_in_faces(w).keys() if isinstance(k, str)):
                w.component = False
                n += 1
        except Exception as e:
            print("%s: %s" % (PLUGIN_NAME, e))
    if n:
        try:
            viewport.scene.version += 1
        except Exception:
            pass
    return n


def touch_walls(found, viewport=None):
    """Marks the walls with things built into them as changed, so the 3D view draws their hidden
    (or shown) faces again rather than the picture it kept of them."""
    for w in found.get('walls', []) + found.get('inside', []):
        m = getattr(w, 'mesh', None)
        if m is None or not (isinstance(getattr(w, 'ext', None), dict) and w.ext.get(OPENINGS_KEY)):
            continue
        for attr, val in (('_attrs_dirty', True),):
            try:
                if hasattr(m, attr):
                    setattr(m, attr, val)
            except Exception:
                pass
        for attr in ('_flags_gen', '_mut_serial'):
            try:
                v = getattr(m, attr, None)
                if isinstance(v, int):
                    setattr(m, attr, v + 1)
            except Exception:
                pass
    for call in ('notify_scene_changed', 'update'):
        try:
            getattr(viewport, call)()
        except Exception:
            pass


BRICK_MARK = 'ed3d_brick'             # 3D Brick & Block Studio puts this on the faces of its walling
LOOSE_MATS = ("brick", "block", "flint", "stone", "walling")


def bricks_on_wall(g):
    """2.28: (the faces of the bricks built into a wall, how many bricks, the faces left). Each brick is a
    closed piece of its own put on the wall's face, so it comes off without touching the wall, or the windows
    and doors built into it. None if there aren't any, or it isn't plain which part is the wall."""
    faces = _items(getattr(getattr(g, 'mesh', None), 'faces', None))
    if len(faces) < 2:
        return None
    up = list(range(len(faces)))

    def top(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    edges, boxes = {}, []
    for i, f in enumerate(faces):
        box = None
        for lp in [_items(getattr(f, 'vertices', None))] + [_items(h) for h in _items(getattr(f, 'holes', None))]:
            pts = [q for q in (_pos3(v) for v in lp) if q is not None]
            ks = [(round(q[0] * 1e6), round(q[1] * 1e6), round(q[2] * 1e6)) for q in pts]
            if box is None and pts:
                box = [min(q[k] for q in pts) for k in range(3)] + [max(q[k] for q in pts) for k in range(3)]
            for a, b in zip(ks, ks[1:] + ks[:1]):
                e = (a, b) if a < b else (b, a)
                edges.setdefault(e, []).append(i)
        boxes.append(box)
    for fs in edges.values():
        if len(fs) == 2:                              # more than two: two pieces only touching there
            up[top(fs[0])] = top(fs[1])
    parts = {}
    for i in range(len(faces)):
        parts.setdefault(top(i), []).append(i)
    if len(parts) < 2:
        return None

    def size(p):
        bs = [boxes[i] for i in p if boxes[i] is not None]
        return sum((max(b[k + 3] for b in bs) - min(b[k] for b in bs)) ** 2 for k in range(3)) ** 0.5 if bs else 0.0
    sizes = {k: size(p) for k, p in parts.items()}
    big = max(sizes.values())
    others = set()                                    # faces of windows, doors and shop fronts
    for k, fs in built_in_faces(g).items():
        if k in ('windows', 'doors', 'shop'):
            others.update(id(f) for f in fs)
    gone, n = set(), 0
    for k, p in parts.items():
        marked = painted = True
        for i in p:
            a = getattr(faces[i], 'attrs', None)
            a = a if isinstance(a, dict) else {}
            marked = marked and bool(a.get(BRICK_MARK))
            mat = str(a.get('mat') or '').lower()
            painted = painted and any(w in mat for w in LOOSE_MATS)
        # the mark is lost when a model is saved: then it goes by the paint, and never takes a big piece
        # (a wall painted as brick) or anything belonging to a window or door
        if marked or (painted and sizes[k] < 0.5 * big and sum(id(faces[i]) in others for i in p) < 0.9 * len(p)):
            gone.update(p)
            n += 1
    if not n or len(gone) == len(faces):
        return None
    return [faces[i] for i in sorted(gone)], n, [f for i, f in enumerate(faces) if i not in gone]


def _edge_ends(e):
    for get in (lambda: (e.v1, e.v2), lambda: (e.a, e.b), lambda: tuple(_items(getattr(e, 'vertices', None)))[:2],
                lambda: (e.start, e.end)):
        try:
            a, b = get()
            a, b = _pos3(a), _pos3(b)
            if a is not None and b is not None:
                a, b = [tuple(round(c * 1e6) for c in q) for q in (a, b)]
                return (a, b) if a < b else (b, a)
        except Exception:
            pass
    return None


def mesh_of_faces(faces, old):
    """A new mesh with just these faces of an old one, painted as they were."""
    from core.mesh import Mesh
    from PySide6.QtGui import QVector3D
    mesh, verts = Mesh(), {}

    def vx(v):
        q = _pos3(v)
        k = (round(q[0] * 1e7), round(q[1] * 1e7), round(q[2] * 1e7))
        if k not in verts:
            verts[k] = QVector3D(*q)
        return verts[k]
    for f in faces:
        outer = [vx(v) for v in _items(f.vertices)]
        hs = [[vx(v) for v in _items(h)] for h in _items(getattr(f, 'holes', None))]
        if hs:
            try:
                nf = mesh.add_face(outer, hs)
            except TypeError:                         # an older IngeTrazo: holes one by one
                nf = mesh.add_face(outer)
                for h in hs:
                    mesh.add_hole(nf, h)
        else:
            nf = mesh.add_face(outer)
        a = getattr(f, 'attrs', None)
        if nf is not None and isinstance(a, dict):
            nf.attrs = dict(a)
    soft = set()
    for e in _items(getattr(old, 'edges', None)):
        if getattr(e, 'soft', False) is True:
            soft.add(_edge_ends(e))
    soft.discard(None)
    if soft:
        for e in _items(getattr(mesh, 'edges', None)):
            if _edge_ends(e) in soft:
                try:
                    e.soft = True
                except Exception:
                    pass
    return mesh


def swap_meshes_command(swaps):
    """One undo step: swaps = [(group, its mesh now, its new mesh)]."""
    try:
        from core.history import Command
    except Exception:
        Command = object

    class TakeBricksOff(Command):
        def _set(self, scene, which):
            for g, old, new in swaps:
                g.mesh = new if which else old
            try:
                scene.selection.clear()
            except Exception:
                pass
            try:
                scene.version += 1
            except Exception:
                pass

        def do(self, scene):
            self._set(scene, True)

        def undo(self, scene):
            self._set(scene, False)

    return TakeBricksOff()


class ElementsPage(QWidget):
    """A tick for each kind of thing in the model. Windows, doors and shop fronts built into their
    walls, and bricks built into a wall, are hidden face by face - the wall stays."""
    key = 'elements'
    title = "Elements"

    def __init__(self, win):
        super().__init__()
        self.win = win
        self.checks = {}
        self._shape = None
        self._found = {}
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(3)
        self.lbl = QLabel()
        self.lbl.setWordWrap(True)
        lay.addWidget(self.lbl)
        self.box = QWidget()
        self.vb = QVBoxLayout(self.box)
        self.vb.setContentsMargins(0, 0, 0, 0)
        self.vb.setSpacing(1)
        lay.addWidget(self.box)
        lay.addStretch(1)

    def refresh(self):
        sc = self.win.scene()
        self._found = model_elements(sc) if sc is not None else {}
        shape = [(k, len(self._found[k])) for k, _l in ELEMENTS if self._found.get(k)]
        if [k for k, _n in shape] != [k for k, _n in (self._shape or [])]:
            while self.vb.count():
                it = self.vb.takeAt(0)
                w = it.widget()
                if w is not None:
                    w.deleteLater()
            self.checks = {}
            labels = dict(ELEMENTS)
            for k, _n in shape:
                roww = QWidget()
                rl = QHBoxLayout(roww)
                rl.setContentsMargins(0, 0, 0, 0)
                cb = QCheckBox(labels[k].replace("&", "&&"))
                cb.setToolTip("Untick to hide every %s in the model; tick to show them again. One Ctrl+Z "
                              "step each time." % labels[k].lower())
                cb.toggled.connect(lambda on, k_=k: self.toggle(k_, on))
                rl.addWidget(cb, 1)
                bd = QPushButton("Delete")
                bd.setToolTip("Deletes every %s in the model (it asks first, listing them) - to build them "
                              "again, or when they're not wanted. One Ctrl+Z puts them back. Bricks come off the "
                              "walls they're built into and the walls stay. Windows and doors "
                              "built into their walls are taken out with 'Take out ticked' in 3D Period "
                              "Windows / Doors instead." % labels[k].lower())
                try:
                    bd.setMaximumWidth(64)
                except Exception:
                    pass
                bd.clicked.connect(lambda _=False, k_=k: self.delete_kind(k_))
                rl.addWidget(bd)
                self.vb.addWidget(roww)
                self.checks[k] = cb
        self._shape = shape
        for k, cb in self.checks.items():
            ents = self._found.get(k, [])
            cb.blockSignals(True)
            cb.setChecked(not (ents and all(_ent_hidden(e) for e in ents)))
            cb.blockSignals(False)
        self.lbl.setText("Untick to hide. Windows, doors and shop fronts built into their walls (and bricks "
                         "built into a wall) are hidden on their own - the wall stays." if shape else
                         "Nothing in the model yet.")

    def toggle(self, k, on):
        f = model_elements(self.win.scene())
        ents = f.get(k, []) + f.get(('edges', k), [])
        if k in BUILT_IN_KINDS:
            unshare_walls(f, self.win.viewport)
        set_hidden_ents(self.win.viewport, ents, not on)
        if k in BUILT_IN_KINDS:
            touch_walls(f, self.win.viewport)
        self.win.changed()

    def show_all(self):
        f = model_elements(self.win.scene())
        unshare_walls(f, self.win.viewport)
        ents = [e for es in f.values() for e in es]
        set_hidden_ents(self.win.viewport, ents, False)
        touch_walls(f, self.win.viewport)

    def take_bricks_off(self, sc):
        """2.28: takes the bricks off the walls they're built into. None if there aren't any it can take
        off; False if you say no; True if they're off."""
        found = model_elements(sc)
        jobs, n, seen = [], 0, {}
        _wait(True)
        try:
            for g in found.get('walls', []) + found.get('inside', []):
                m = getattr(g, 'mesh', None)
                if id(m) not in seen:
                    seen[id(m)] = bricks_on_wall(g)
                if seen[id(m)] is not None:
                    jobs.append((g, m, seen[id(m)][2]))
                    n += seen[id(m)][1]
        finally:
            _wait(False)
        if not jobs:
            return None
        if QMessageBox.question(self, PLUGIN_NAME, "Take the bricks off %d wall%s (%s bricks)?\n\nThe walls stay, with "
                                "their windows and doors. You can then brick them again.\n\nCtrl+Z puts them back." % (
                                    len(jobs), "" if len(jobs) == 1 else "s", format(n, ",")),
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return False
        _wait(True)
        try:
            new = {}
            for g, m, keep in jobs:
                if id(m) not in new:
                    new[id(m)] = mesh_of_faces(keep, m)
            self.win.viewport.history.execute(swap_meshes_command([(g, m, new[id(m)]) for g, m, _k in jobs]))
        except Exception as e:
            _wait(False)
            QMessageBox.warning(self, PLUGIN_NAME, "Couldn't take the bricks off:\n%s\n\nNothing has been changed." % e)
            return False
        _wait(False)
        try:
            self.win.viewport.notify_scene_changed()
        except Exception:
            pass
        self.win.changed()
        return True

    def delete_kind(self, k):
        sc = self.win.scene()
        groups = [e for e in model_elements(sc).get(k, []) if getattr(e, 'mesh', None) is not None
                  or getattr(e, 'children', None) is not None]
        label = dict(ELEMENTS).get(k, k)
        if k == 'bricks':
            took = self.take_bricks_off(sc)
            if took is not None and not groups:
                return
        if not groups and k == 'bricks':
            QMessageBox.information(self, PLUGIN_NAME, "There are no loose bricks to take off. What's left is part of the walls, "
                                    "or brickwork that belongs to a window or door.")
            return
        if not groups:
            QMessageBox.information(self, PLUGIN_NAME, "The %s are all built into their walls - take them out "
                                    "with 'Take out ticked' on the Whole building page of 3D Period Windows, "
                                    "Doors or Shop Fronts." % label.lower())
            return
        if delete_groups_asking(self, self.win.viewport, groups, label.lower()):
            self.win.changed()


def _wait(on):
    try:
        from PySide6.QtWidgets import QApplication
        if on:
            QApplication.setOverrideCursor(Qt.WaitCursor)
        else:
            QApplication.restoreOverrideCursor()
    except Exception:
        pass


TAB_TIPS = {'elements': "A tick for each kind of thing in the model - built-in windows and doors too.",
            'floors': "Step 1, Floor Plan: each storey's walls and floor, the plates and the roof.",
            'roof': "Step 3, Subframe: the roof panels, the fascia, barge and soffit boards, and loose trusses.",
            'bridges': "Bridges & Arches: the deck, parapets, face walls, end and wing walls, and arch infill.",
            'signals': "Railway Signals: ladders, arms, heads, gantries, signs and lever frames, in every signal.",
            'groups': "Every main group in the model: show or hide it, and pick what to print."}

# the tabs, in order (the build order) - add new pages here
PAGES = [ElementsPage, FloorsPage, RoofPage, BridgesPage, SignalsPage, GroupsPage]


# ---------------------------------------------------------------------------
# The window
# ---------------------------------------------------------------------------
class ShowHideWindow(QDialog):
    _open = None            # the one that's open, kept here so it isn't thrown away

    def __init__(self, viewport, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Show / hide  (%s)" % VERSION)
        self.setModal(False)
        try:
            # a small floating tool window: it stays over the model while you click and work there
            self.setWindowFlags(Qt.Tool | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        except Exception:
            pass
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        self.setMinimumSize(100, 100)          # drag it as small as you like
        self.viewport = viewport
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(4)
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.pages = []
        for cls in PAGES:
            pg = cls(self)
            self.pages.append(pg)
            # each page scrolls, so the window can be dragged as small as you like
            from PySide6.QtWidgets import QScrollArea, QFrame
            sa = QScrollArea()
            sa.setWidgetResizable(True)
            try:
                sa.setFrameShape(getattr(QFrame, 'NoFrame', None) or QFrame.Shape.NoFrame)
            except Exception:
                pass
            sa.setWidget(pg)
            self.tabs.addTab(sa, cls.title)
            self.tabs.setTabToolTip(self.tabs.count() - 1, TAB_TIPS.get(cls.key, ""))
        try:
            self.tabs.setUsesScrollButtons(True)
        except Exception:
            pass
        lay.setContentsMargins(4, 4, 4, 4)
        lay.addWidget(self.tabs)
        row = QHBoxLayout()
        b_all = QPushButton("Show all")
        b_all.setToolTip("Shows everything on every tab again.")
        b_all.clicked.connect(self.show_all)
        b_close = QPushButton("Close")
        b_close.setToolTip("Closes this window (so does its X). Anything hidden stays hidden.")
        b_close.clicked.connect(self.close)
        row.addWidget(b_all)
        row.addStretch(1)
        row.addWidget(b_close)
        lay.addLayout(row)
        self.go_to(_load().get('tab'))
        self.tabs.currentChanged.connect(self._tab_changed)
        self._ver = None
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._poll)
        self._timer.start(800)              # keeps up with undo, new builds, Edit > Unhide...
        self.refresh()

    def scene(self):
        return getattr(self.viewport, 'scene', None)

    def go_to(self, key):
        for i, pg in enumerate(self.pages):
            if pg.key == key:
                self.tabs.setCurrentIndex(i)
                return

    def _tab_changed(self, i):
        if 0 <= i < len(self.pages):
            _save(tab=self.pages[i].key)
        self.refresh()

    def _poll(self):
        if getattr(self.scene(), 'version', None) != self._ver:
            self.refresh()

    def changed(self):
        self._ver = None
        self.refresh()

    def refresh(self):
        self._ver = getattr(self.scene(), 'version', None)
        i_ = self.tabs.currentIndex()
        pg = self.pages[i_] if 0 <= i_ < len(self.pages) else None
        if pg is not None:
            try:
                pg.refresh()
            except Exception as e:
                print("%s: %s" % (PLUGIN_NAME, e))

    def show_all(self):
        for pg in self.pages:
            try:
                pg.refresh()
                pg.show_all()
            except Exception as e:
                print("%s: %s" % (PLUGIN_NAME, e))
        self.changed()

    def keyPressEvent(self, ev):
        # Esc and Enter don't shut it - only its X or Close
        if ev.key() in (Qt.Key_Escape, Qt.Key_Return, Qt.Key_Enter):
            ev.ignore()
            return
        super().keyPressEvent(ev)

    def closeEvent(self, ev):
        try:
            self._timer.stop()
        except Exception:
            pass
        if ShowHideWindow._open is self:
            ShowHideWindow._open = None
        try:
            main_up = _main_window() is not None and _main_window().isVisible()
        except Exception:
            main_up = False
        if main_up and not _WATCH.get('quitting'):
            _remember_open(False)             # you closed it: this model opens without it next time
        super().closeEvent(ev)


def open_show_hide(viewport, tab=None):
    """Opens the Show / hide window (or brings it to the front), on the tab asked for. The other
    plugins' 'Show floors...' and 'Show / hide...' buttons call this."""
    w = ShowHideWindow._open
    try:
        if w is not None and w.isVisible():
            w.viewport = viewport
            if tab:
                w.go_to(tab)
            w.changed()
            w.raise_()
            w.activateWindow()
            return w
    except Exception:
        pass
    # it belongs to IngeTrazo's main window, so it stays on top of the model when you click there,
    # and stays open when the plugin that opened it is closed
    main = None
    try:
        main = viewport.window()
    except Exception:
        main = None
    w = ShowHideWindow(viewport, main)
    ShowHideWindow._open = w
    if tab:
        w.go_to(tab)
    mk = _model_key()
    if mk and (PLUGIN_NAME + " | " + mk) not in _eddy_places() and PLUGIN_NAME in _eddy_places():
        # first time with this model: start where it was last time with any model
        try:
            d = _eddy_places()
            d[PLUGIN_NAME + " | " + mk] = d[PLUGIN_NAME]
            with open(EDDY_PLACES_FILE, "w", encoding="utf-8") as f:
                json.dump(d, f, indent=1)
        except Exception:
            pass
    # opens where you left it with this model (each model remembers its own place)
    eddy_window(w, PLUGIN_NAME + (" | " + mk if mk else ""), None, place=True)
    w.show()
    _remember_open(True)
    return w


# ---------------------------------------------------------------------------
# Each model remembers whether Show / hide was open (and where): open that model again and the
# window comes back by itself, in the same place.
# ---------------------------------------------------------------------------
def _main_window():
    from PySide6.QtWidgets import QApplication, QMainWindow
    app = QApplication.instance()
    if app is None:
        return None
    wins = [w for w in app.topLevelWidgets() if isinstance(w, QMainWindow)]
    shown = [w for w in wins if w.isVisible()]
    return (shown or wins or [None])[0]


def _find_viewport(win):
    for attr in ('viewport', '_viewport', 'view'):
        vp = getattr(win, attr, None)
        if vp is not None and getattr(vp, 'scene', None) is not None:
            return vp
    from PySide6.QtWidgets import QWidget
    for w in win.findChildren(QWidget):
        if getattr(w, 'scene', None) is not None and getattr(w, 'history', None) is not None:
            return w
    return None


def _model_key():
    """The model that's open, from IngeTrazo's window title (its file name), or None."""
    win = _main_window()
    if win is None:
        return None
    t = str(win.windowTitle() or "").replace("[*]", "").strip().lstrip("*").rstrip("*").strip()
    for sep in (" \u2014 ", " - ", " | "):
        parts = [x.strip() for x in t.split(sep) if x.strip()]
        if len(parts) > 1:
            named = [x for x in parts if "." in x or "/" in x or "\\" in x]
            t = named[0] if named else parts[0] if "ingetrazo" not in parts[0].lower() else parts[-1]
            break
    t = t.strip().lstrip("*").rstrip("*").strip()
    if not t or t.lower() in ("ingetrazo", "untitled", "new model", "untitled model"):
        return None
    return t


def _remember_open(is_open):
    mk = _model_key()
    if not mk:
        return
    d = _load().get('models') or {}
    d[mk] = bool(is_open)
    _save(models=d)


_WATCH = {'key': None, 'timer': None}


def _watch():
    try:
        mk = _model_key()
        if mk == _WATCH['key']:
            return
        _WATCH['key'] = mk
        if not mk or not (_load().get('models') or {}).get(mk):
            return
        w = ShowHideWindow._open
        if w is not None and w.isVisible():
            return
        win = _main_window()
        vp = _find_viewport(win) if win is not None else None
        if vp is not None:
            open_show_hide(vp)
    except Exception as e:
        print("%s: %s" % (PLUGIN_NAME, e))


def _start_watch(tries=0):
    try:
        from PySide6.QtCore import QTimer
        win = _main_window()
        if win is None or not win.isVisible():
            if tries < 240:
                QTimer.singleShot(500, lambda: _start_watch(tries + 1))
            return
        try:
            from PySide6.QtWidgets import QApplication
            QApplication.instance().aboutToQuit.connect(lambda: _WATCH.__setitem__('quitting', True))
        except Exception:
            pass
        if _WATCH['timer'] is None:
            t = QTimer(win)
            t.timeout.connect(_watch)
            t.start(1500)
            _WATCH['timer'] = t
    except Exception as e:
        print("%s: couldn't watch for models opening (%s)" % (PLUGIN_NAME, e))


try:
    from PySide6.QtCore import QTimer as _QT
    _QT.singleShot(1000, _start_watch)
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


class ShowHideTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+H"
    description = ("One small window, with a tab each, to hide and show the floors of a Floor Plan "
                   "building and the roof, boards and trusses over a Subframe.")

    def on_activate(self, viewport):
        open_show_hide(viewport)

    def on_deactivate(self, viewport):
        pass


def run(viewport=None):
    ShowHideTool().on_activate(viewport)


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


# Other plugins look for this one as "ed3d_show_hide". IngeTrazo loads a plugin installed from its
# Extensions window under its catalogue name instead, so it's also put under that name here.
try:
    import sys as _ed3d_sys
    if __name__ != "ed3d_show_hide" and _ed3d_sys.modules.get(__name__) is not None:
        _ed3d_sys.modules.setdefault("ed3d_show_hide", _ed3d_sys.modules[__name__])
except Exception:
    pass
