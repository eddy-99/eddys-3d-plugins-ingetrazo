# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Quick Links for IngeTrazo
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
3D Quick Links - your folders, files and web pages, one click away in IngeTrazo
A small window that floats over IngeTrazo with a list of links: click one and it opens.
Keep a set of links for each job (one for each video, say) and switch between them.
Add links with the buttons, or drag folders, files and web addresses onto the list.
Right-click a link to rename it, change where it goes, move it up or down, or remove it.
Ctrl+Alt+A shows or hides it.
"""

import os
import json
from tools.base import Tool

PLUGIN_NAME = "3D Quick Links"
VERSION = "1.6"           # 1.6: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; shown in the window title, so you can tell which file is loaded
LINKS_FILE = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Quick Links.json")
FIRST_SET = "My links"
# Notes on what + File / + Folder were doing, so a crash can be tracked down (1.3)
LOG_FILE = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Quick Links log.txt")


def log_step(text, start=False):
    try:
        import time
        os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
        with open(LOG_FILE, "w" if start else "a", encoding="utf-8") as f:
            f.write("%s  %s %s  %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), PLUGIN_NAME, VERSION, text))
    except Exception:
        pass


class _CrashCatcher:
    """While a picker is open: if Python itself falls over, where it was goes in the log."""
    def __enter__(self):
        self.f = None
        try:
            import faulthandler
            self.was = faulthandler.is_enabled()
            if not self.was:
                self.f = open(LOG_FILE, "a", encoding="utf-8")
                faulthandler.enable(self.f)
        except Exception:
            pass
        return self

    def __exit__(self, *a):
        try:
            import faulthandler
            if self.f is not None:
                faulthandler.disable()
                self.f.close()
        except Exception:
            pass
        return False
PLUGIN_FOLDER = os.path.dirname(os.path.abspath(__file__))


def starter_links():
    home = os.path.expanduser("~")
    return [
        {'name': "My plugins folder", 'target': PLUGIN_FOLDER},
        {'name': "Presets and notes", 'target': os.path.join(home, "Documents", "IngeTrazo Presets")},
        {'name': "Downloads", 'target': os.path.join(home, "Downloads")},
        {'name': "Eddy's 3D plugins page", 'target': "https://github.com/eddy-99/eddys-3d-plugins-ingetrazo"},
    ]


# ---------------------------------------------------------------------------
# The links (no Qt, so they can be checked on their own)
# ---------------------------------------------------------------------------
def is_web(target):
    t = (target or "").strip().lower()
    return t.startswith(("http://", "https://", "www.", "mailto:"))


def web_url(target):
    t = (target or "").strip()
    return "https://" + t if t.lower().startswith("www.") else t


def kind_of(target):
    """'web', 'folder', 'file' or 'missing'."""
    if is_web(target):
        return 'web'
    t = os.path.expandvars(os.path.expanduser((target or "").strip().strip('"')))
    if os.path.isdir(t):
        return 'folder'
    if os.path.isfile(t):
        return 'file'
    return 'missing'


def local_path(target):
    return os.path.expandvars(os.path.expanduser((target or "").strip().strip('"')))


def name_for(target):
    """A sensible name for a new link."""
    t = (target or "").strip().rstrip("/\\")
    if is_web(t):
        u = web_url(t).split("://", 1)[-1]
        host = u.split("/", 1)[0]
        rest = [p for p in u.split("/")[1:] if p]
        return (host[4:] if host.startswith("www.") else host) + ((" - " + rest[-1]) if rest else "")
    base = os.path.basename(local_path(t))
    return base or t


def load_links():
    d = {'sets': {}, 'order': [], 'current': FIRST_SET}
    try:
        with open(LINKS_FILE, "r", encoding="utf-8") as f:
            got = json.load(f)
        if isinstance(got, dict) and isinstance(got.get('sets'), dict):
            d.update(got)
    except Exception:
        pass
    sets = {}
    for k, v in d['sets'].items():
        if isinstance(v, list):
            sets[str(k)] = [{'name': str(x.get('name') or name_for(x.get('target', ''))),
                             'target': str(x.get('target', ''))}
                            for x in v if isinstance(x, dict) and str(x.get('target', '')).strip()]
    if not sets:
        sets = {FIRST_SET: starter_links()}
    order = [n for n in d.get('order', []) if n in sets] + sorted(n for n in sets if n not in d.get('order', []))
    cur = d.get('current') if d.get('current') in sets else order[0]
    last = d.get('last_folder') if isinstance(d.get('last_folder'), str) else ""
    return {'sets': sets, 'order': order, 'current': cur, 'last_folder': last}


PICTURE_TYPES = ("png", "jpg", "jpeg", "gif", "bmp", "webp", "tif", "tiff", "ico", "svg")


def picker_places():
    """The shortcuts down the side of the picker (only the ones that exist)."""
    home = os.path.expanduser("~")
    places = [home]
    for sub in ("Desktop", "Documents", "Pictures", "Downloads", "Videos",
                os.path.join("OneDrive", "Pictures"), os.path.join("OneDrive", "Desktop"),
                os.path.join("Documents", "IngeTrazo Presets")):
        places.append(os.path.join(home, sub))
    places.append(PLUGIN_FOLDER)
    return [p for p in places if os.path.isdir(p)]


def save_links(d):
    try:
        os.makedirs(os.path.dirname(LINKS_FILE), exist_ok=True)
        tmp = LINKS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1)
        os.replace(tmp, LINKS_FILE)
        return True
    except Exception:
        return False


def open_target(target):
    """Opens the link the way the computer usually opens that kind of thing. Returns '' or a reason."""
    from PySide6.QtGui import QDesktopServices
    from PySide6.QtCore import QUrl
    if is_web(target):
        ok = QDesktopServices.openUrl(QUrl(web_url(target)))
        return "" if ok else "Couldn't open %s" % target
    p = local_path(target)
    if not os.path.exists(p):
        return "Can't find it any more:\n%s\n\n(Right-click the link > Change where it goes.)" % p
    ok = QDesktopServices.openUrl(QUrl.fromLocalFile(p))
    return "" if ok else "Couldn't open %s" % p


# ---------------------------------------------------------------------------
# The window
# ---------------------------------------------------------------------------
def make_window(parent):
    from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QComboBox, QPushButton, QLabel,
                                   QListWidget, QListWidgetItem, QInputDialog, QMessageBox, QMenu,
                                   QFileDialog, QAbstractItemView, QLineEdit, QStyle)
    from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor, QPen, QBrush
    from PySide6.QtCore import Qt, QFileInfo, QSize, QPointF, QRectF

    def web_icon():
        pm = QPixmap(32, 32)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(40, 90, 160), 1.6))
        p.setBrush(QColor(190, 220, 245))
        p.drawEllipse(QPointF(16, 16), 12, 12)
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(16, 16), 5, 12)
        p.drawLine(QPointF(4, 16), QPointF(28, 16))
        p.drawLine(QPointF(16, 4), QPointF(16, 28))
        p.drawLine(QPointF(6, 10), QPointF(26, 10))
        p.drawLine(QPointF(6, 22), QPointF(26, 22))
        p.end()
        return QIcon(pm)

    def missing_icon():
        pm = QPixmap(32, 32)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(190, 50, 40), 2.4))
        p.drawEllipse(QPointF(16, 16), 11, 11)
        p.drawLine(QPointF(9, 23), QPointF(23, 9))
        p.end()
        return QIcon(pm)

    class LinkList(QListWidget):
        """The list: click to open, drop folders, files or web addresses on it to add them."""

        def __init__(self, owner):
            super().__init__(owner)
            self.owner = owner
            self.setAcceptDrops(True)
            self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
            self.setDefaultDropAction(Qt.DropAction.MoveAction)
            self.setIconSize(QSize(22, 22))
            self.setSpacing(2)
            self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)

        def _outside(self, ev):
            return ev.source() is not self and (ev.mimeData().hasUrls() or ev.mimeData().hasText())

        def dragEnterEvent(self, ev):
            if self._outside(ev):
                ev.acceptProposedAction()
            else:
                super().dragEnterEvent(ev)

        def dragMoveEvent(self, ev):
            if self._outside(ev):
                ev.acceptProposedAction()
            else:
                super().dragMoveEvent(ev)

        def dropEvent(self, ev):
            if not self._outside(ev):
                super().dropEvent(ev)
                self.owner.order_changed()
                return
            md = ev.mimeData()
            targets = []
            if md.hasUrls():
                for u in md.urls():
                    targets.append(u.toLocalFile() if u.isLocalFile() else u.toString())
            elif md.hasText():
                targets = [t.strip() for t in md.text().splitlines() if t.strip()]
            ev.acceptProposedAction()
            self.owner.add_links([t for t in targets if t])

    class QuickLinksWindow(QDialog):
        def __init__(self, parent):
            super().__init__(parent)
            self.setWindowTitle("%s %s" % (PLUGIN_NAME, VERSION))
            self.setModal(False)
            # floats over IngeTrazo and never gets lost behind it
            self.setWindowFlags(Qt.Tool | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
            self.data = load_links()
            self._web, self._missing = web_icon(), missing_icon()
            self.resize(300, 380)
            lay = QVBoxLayout(self)
            lay.setContentsMargins(6, 6, 6, 6)
            lay.setSpacing(4)

            top = QHBoxLayout()
            top.addWidget(QLabel("Set:"))
            self.cb_set = QComboBox()
            top.addWidget(self.cb_set, 1)
            b_set = QPushButton("...")
            b_set.setFixedWidth(30)
            self.b_set = b_set
            m = QMenu(b_set)
            m.addAction("New set...", self.new_set)
            m.addAction("Copy this set...", lambda: self.new_set(copy=True))
            m.addAction("Rename this set...", self.rename_set)
            m.addAction("Delete this set", self.delete_set)
            m.addSeparator()
            m.addAction("Open the file the links are kept in", self.show_store)
            b_set.setMenu(m)
            top.addWidget(b_set)
            lay.addLayout(top)

            self.list = LinkList(self)
            self.list.itemClicked.connect(self.clicked)
            self.list.customContextMenuRequested.connect(self.menu_for)
            lay.addWidget(self.list, 1)

            self.lbl = QLabel("Click a link to open it. Drag folders, files or web addresses here to add them.")
            self.lbl.setWordWrap(True)
            self.lbl.setStyleSheet("color: gray; font-size: 9pt;")
            lay.addWidget(self.lbl)

            row = QHBoxLayout()
            self.b_folder = QPushButton("+ Folder")
            self.b_file = QPushButton("+ File")
            self.b_web = QPushButton("+ Web")
            for b in (self.b_folder, self.b_file, self.b_web):
                row.addWidget(b)
            lay.addLayout(row)
            self.b_folder.clicked.connect(self.add_folder)
            self.b_file.clicked.connect(self.add_file)
            self.b_web.clicked.connect(self.add_web)

            self.fill_sets()
            self.cb_set.currentIndexChanged.connect(self.set_picked)
            self.fill_links()

        # ---- the sets ----
        def links(self):
            return self.data['sets'].setdefault(self.data['current'], [])

        def save(self):
            if not save_links(self.data):
                self.note("Couldn't save the links to %s" % LINKS_FILE, bad=True)

        def fill_sets(self):
            self.cb_set.blockSignals(True)
            self.cb_set.clear()
            for n in self.data['order']:
                self.cb_set.addItem(n)
            self.cb_set.setCurrentIndex(max(0, self.cb_set.findText(self.data['current'])))
            self.cb_set.blockSignals(False)

        def set_picked(self, *_):
            name = self.cb_set.currentText()
            if name and name in self.data['sets']:
                self.data['current'] = name
                self.save()
                self.fill_links()

        def ask_name(self, title, text, start=""):
            normal = QLineEdit.EchoMode.Normal if hasattr(QLineEdit, 'EchoMode') else QLineEdit.Normal
            res = QInputDialog.getText(self, title, text, normal, start)
            name, ok = (res[0], res[1]) if isinstance(res, (tuple, list)) else (res, bool(res))
            return (name or "").strip() if ok else ""

        def new_set(self, copy=False):
            start = (self.data['current'] + " copy") if copy else "Video - "
            name = self.ask_name("New set", "A name for the set (e.g. the video it's for):", start)
            if not name:
                return
            if name in self.data['sets']:
                QMessageBox.information(self, PLUGIN_NAME, "You already have a set called '%s'." % name)
                return
            self.data['sets'][name] = [dict(x) for x in self.links()] if copy else []
            self.data['order'].insert(0, name)
            self.data['current'] = name
            self.save()
            self.fill_sets()
            self.fill_links()

        def rename_set(self):
            old = self.data['current']
            name = self.ask_name("Rename set", "New name for '%s':" % old, old)
            if not name or name == old:
                return
            if name in self.data['sets']:
                QMessageBox.information(self, PLUGIN_NAME, "You already have a set called '%s'." % name)
                return
            self.data['sets'][name] = self.data['sets'].pop(old)
            self.data['order'] = [name if n == old else n for n in self.data['order']]
            self.data['current'] = name
            self.save()
            self.fill_sets()

        def delete_set(self):
            old = self.data['current']
            if QMessageBox.question(self, PLUGIN_NAME, "Delete the set '%s' and its %d links?\n"
                                    "(Only the links - your folders, files and pages aren't touched.)"
                                    % (old, len(self.links()))) != QMessageBox.StandardButton.Yes:
                return
            del self.data['sets'][old]
            self.data['order'] = [n for n in self.data['order'] if n != old]
            if not self.data['order']:
                self.data['sets'][FIRST_SET] = []
                self.data['order'] = [FIRST_SET]
            self.data['current'] = self.data['order'][0]
            self.save()
            self.fill_sets()
            self.fill_links()

        def show_store(self):
            self.save()
            err = open_target(os.path.dirname(LINKS_FILE))
            if err:
                QMessageBox.information(self, PLUGIN_NAME, err)

        # ---- the links ----
        def icon_for(self, target):
            k = kind_of(target)
            if k == 'web':
                return self._web
            if k == 'missing':
                return self._missing
            # plain Qt icons, not the Windows ones (asking Windows for icons can crash IngeTrazo)
            try:
                return self.style().standardIcon(QStyle.StandardPixmap.SP_DirIcon if k == 'folder'
                                                 else QStyle.StandardPixmap.SP_FileIcon)
            except Exception:
                return QIcon()

        def fill_links(self):
            self.list.clear()
            for i, ln in enumerate(self.links()):
                it = QListWidgetItem(self.icon_for(ln['target']), ln['name'])
                it.setData(Qt.ItemDataRole.UserRole, i)
                tip = ln['target']
                if kind_of(ln['target']) == 'missing':
                    tip += "\n(can't find it - right-click to change where it goes)"
                    it.setForeground(QColor(150, 150, 150))
                it.setToolTip(tip)
                self.list.addItem(it)
            n = len(self.links())
            self.note("Click a link to open it. Drag folders, files or web addresses here to add them." if n
                      else "No links in this set yet: use the buttons below, or drag folders, files or "
                           "web addresses here.")

        def note(self, text, bad=False):
            self.lbl.setText(text)
            self.lbl.setStyleSheet("color: %s; font-size: 9pt;" % ("#b03020" if bad else "gray"))

        def clicked(self, it):
            i = it.data(Qt.ItemDataRole.UserRole)
            if i is None or not (0 <= i < len(self.links())):
                return
            ln = self.links()[i]
            err = open_target(ln['target'])
            if err:
                self.note(err.split("\n")[0], bad=True)
                QMessageBox.information(self, PLUGIN_NAME, err)
            else:
                self.note("Opened '%s'." % ln['name'])
            self.list.clearSelection()

        def add_links(self, targets):
            added = 0
            have = {os.path.normcase(x['target']) for x in self.links()}
            for t in targets:
                t = t.strip().strip('"')
                if not t or os.path.normcase(t) in have:
                    continue
                if not is_web(t):
                    t = os.path.normpath(t)
                self.links().append({'name': name_for(t), 'target': t})
                have.add(os.path.normcase(t))
                added += 1
            if added:
                self.save()
                self.fill_links()
                self.note("Added %d link%s. Right-click one to rename it." % (added, "" if added == 1 else "s"))
            elif targets:
                self.note("Already in this set.")

        def _picker(self, title, mode, pictures=False):
            """Qt's own picker with plain icons: no Windows picker and no Windows icons, both of
            which can crash IngeTrazo. Shortcuts down the side, opens where you last picked from,
            and (for files) a preview of the picture you click on (1.4)."""
            from PySide6.QtCore import QUrl
            from PySide6.QtGui import QImageReader
            from PySide6.QtWidgets import QGridLayout
            start = self.data.get('last_folder') or ""
            if not os.path.isdir(start):
                pics = os.path.join(os.path.expanduser("~"), "Pictures")
                start = pics if (pictures and os.path.isdir(pics)) else os.path.expanduser("~")
            dlg = QFileDialog(self, title, start)
            dlg.setFileMode(mode)
            dlg.setOption(QFileDialog.Option.DontUseNativeDialog, True)
            try:
                from PySide6.QtGui import QAbstractFileIconProvider
                self._plain_icons = QAbstractFileIconProvider()
                dlg.setIconProvider(self._plain_icons)
            except Exception as e:
                log_step("plain icons not set (%s)" % e)
            try:
                dlg.setSidebarUrls([QUrl.fromLocalFile(p) for p in picker_places()])
            except Exception:
                pass
            dlg.setViewMode(QFileDialog.ViewMode.Detail)     # names, sizes and dates
            dlg.resize(1050, 620)
            if mode != QFileDialog.FileMode.Directory:
                pic = "Pictures (%s)" % " ".join("*." + t for t in PICTURE_TYPES)
                dlg.setNameFilters([pic, "All files (*)"] if pictures else ["All files (*)", pic])
                # the preview on the right
                prev = QLabel("Click a picture\nto see it here")
                prev.setAlignment(Qt.AlignmentFlag.AlignCenter)
                prev.setFixedWidth(280)
                prev.setMinimumHeight(220)
                prev.setWordWrap(True)
                prev.setStyleSheet("border: 1px solid #bbb; background: #fafafa; color: gray;")
                lay = dlg.layout()
                if isinstance(lay, QGridLayout):
                    lay.addWidget(prev, 0, lay.columnCount(), lay.rowCount(), 1)

                def show_preview(path):
                    try:
                        if not path or not os.path.isfile(path) or \
                                os.path.splitext(path)[1][1:].lower() not in PICTURE_TYPES:
                            prev.setPixmap(QPixmap())
                            prev.setText("Click a picture\nto see it here")
                            return
                        r = QImageReader(path)
                        r.setAutoTransform(True)
                        sz = r.size()
                        if sz.isValid() and sz.width() > 0 and sz.height() > 0:
                            k = min(270.0 / sz.width(), 400.0 / sz.height(), 1.0)
                            r.setScaledSize(QSize(max(1, int(sz.width() * k)), max(1, int(sz.height() * k))))
                        img = r.read()
                        if img.isNull():
                            prev.setPixmap(QPixmap())
                            prev.setText("Can't show this one")
                            return
                        prev.setPixmap(QPixmap.fromImage(img))
                        prev.setToolTip("%s\n%d x %d" % (os.path.basename(path), sz.width(), sz.height()))
                    except Exception as e:
                        prev.setText("Can't show this one")
                        log_step("preview: %s" % e)
                dlg.currentChanged.connect(show_preview)
            return dlg

        def _remember_folder(self, dlg):
            try:
                d = dlg.directory().absolutePath()
                if os.path.isdir(d):
                    self.data['last_folder'] = os.path.normpath(d)
            except Exception:
                pass

        def add_folder(self):
            # Qt's own folder picker, not the Windows one: the Windows folder picker can take
            # the whole of IngeTrazo down with it (fixed in 1.3)
            log_step("+ Folder clicked", start=True)
            with _CrashCatcher():
                try:
                    dlg = self._picker("Pick a folder to add", QFileDialog.FileMode.Directory)
                    dlg.setOption(QFileDialog.Option.ShowDirsOnly, True)
                    log_step("folder picker opening")
                    if not dlg.exec():
                        log_step("folder picker cancelled")
                        return
                    picked = dlg.selectedFiles()
                    if picked and os.path.isdir(picked[0]):
                        self.data['last_folder'] = os.path.dirname(os.path.normpath(picked[0])) or picked[0]
                    log_step("picked %s" % picked)
                except Exception as e:
                    log_step("error: %s" % e)
                    self.note("Couldn't pick a folder (%s)" % e, bad=True)
                    return
                if picked and os.path.isdir(picked[0]):
                    self.add_links([picked[0]])
                log_step("added - all fine")

        def add_file(self):
            # Qt's own file picker, not the Windows one, which can crash IngeTrazo (fixed in 1.3)
            log_step("+ File clicked", start=True)
            with _CrashCatcher():
                try:
                    dlg = self._picker("Pick files to add", QFileDialog.FileMode.ExistingFiles, pictures=False)
                    log_step("file picker opening")
                    if not dlg.exec():
                        log_step("file picker cancelled")
                        return
                    self._remember_folder(dlg)
                    files = [f for f in dlg.selectedFiles() if os.path.isfile(f)]
                    log_step("picked %s" % files)
                except Exception as e:
                    log_step("error: %s" % e)
                    self.note("Couldn't pick a file (%s)" % e, bad=True)
                    return
                if files:
                    self.add_links(files)
                log_step("added - all fine")

        def add_web(self):
            url = self.ask_name("Add a web page", "The web address (copy it from the address bar):", "https://")
            if not url or url in ("https://", "http://"):
                return
            if not is_web(url):
                url = "https://" + url
            self.add_links([url])

        def order_changed(self):
            old = self.links()
            new = []
            for r in range(self.list.count()):
                i = self.list.item(r).data(Qt.ItemDataRole.UserRole)
                if i is not None and 0 <= i < len(old):
                    new.append(old[i])
            if len(new) == len(old):
                self.data['sets'][self.data['current']] = new
                self.save()
            self.fill_links()

        def menu_for(self, pos):
            it = self.list.itemAt(pos)
            if it is None:
                return
            i = it.data(Qt.ItemDataRole.UserRole)
            ln = self.links()[i]
            m = QMenu(self)
            m.addAction("Open", lambda: self.clicked(it))
            m.addAction("Rename...", lambda: self.rename_link(i))
            m.addAction("Change where it goes...", lambda: self.retarget_link(i))
            if not is_web(ln['target']) and kind_of(ln['target']) == 'file':
                m.addAction("Open the folder it's in", lambda: self.open_parent(i))
            m.addSeparator()
            up = m.addAction("Move up", lambda: self.move_link(i, -1))
            up.setEnabled(i > 0)
            dn = m.addAction("Move down", lambda: self.move_link(i, 1))
            dn.setEnabled(i < len(self.links()) - 1)
            if len(self.data['order']) > 1:
                sub = m.addMenu("Copy to set")
                for n in self.data['order']:
                    if n != self.data['current']:
                        sub.addAction(n, lambda n=n: self.copy_to(i, n))
            m.addSeparator()
            m.addAction("Remove from this set", lambda: self.remove_link(i))
            m.exec(self.list.viewport().mapToGlobal(pos))

        def rename_link(self, i):
            ln = self.links()[i]
            name = self.ask_name("Rename link", "Name to show:", ln['name'])
            if name:
                ln['name'] = name
                self.save()
                self.fill_links()

        def retarget_link(self, i):
            ln = self.links()[i]
            t = self.ask_name("Change where it goes", "Folder, file or web address:", ln['target'])
            if t:
                ln['target'] = t if is_web(t) else os.path.normpath(t.strip('"'))
                self.save()
                self.fill_links()

        def open_parent(self, i):
            err = open_target(os.path.dirname(local_path(self.links()[i]['target'])))
            if err:
                QMessageBox.information(self, PLUGIN_NAME, err)

        def move_link(self, i, d):
            L = self.links()
            j = i + d
            if 0 <= j < len(L):
                L[i], L[j] = L[j], L[i]
                self.save()
                self.fill_links()

        def copy_to(self, i, name):
            ln = dict(self.links()[i])
            dest = self.data['sets'].setdefault(name, [])
            if all(os.path.normcase(x['target']) != os.path.normcase(ln['target']) for x in dest):
                dest.append(ln)
                self.save()
            self.note("Copied '%s' to '%s'." % (ln['name'], name))

        def remove_link(self, i):
            ln = self.links().pop(i)
            self.save()
            self.fill_links()
            self.note("Removed '%s' (only the link - nothing on your computer was touched)." % ln['name'])

        def closeEvent(self, e):
            self.save()
            super().closeEvent(e)

    return QuickLinksWindow(parent)


def _main_window():
    from PySide6.QtWidgets import QApplication, QMainWindow
    app = QApplication.instance()
    if app is None:
        return None
    wins = [w for w in app.topLevelWidgets() if isinstance(w, QMainWindow)]
    shown = [w for w in wins if w.isVisible()]
    return (shown or wins or [None])[0]


# ---------------------------------------------------------------------------
# Tool: Ctrl+Alt+A shows or hides the links
# ---------------------------------------------------------------------------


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


EDDY_TIPS = {'Set': "Your sets of links - keep one for each video or job, and pick it here.",
 '@cb_set': "Your sets of links - keep one for each video or job, and pick it here.",
 '@b_set': "New set, copy, rename or delete this set.",
 '@list': "Click a link to open it. Right-click for rename, change, move or remove. Drag links up "
          "and down to put them in order, or drag folders, files and web addresses here to add them.",
 '+ Folder': "Adds a folder to this set.",
 '+ File': "Adds one or more files to this set (they open in their usual program).",
 '+ Web': "Adds a web page to this set (paste its address)."}
EDDY_TIPS_END = None


class QuickLinksTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+A"
    description = "Your folders, files and web pages in a small window over the work area: one click opens them."

    _window = None

    def on_activate(self, viewport):
        w = QuickLinksTool._window
        if w is not None:
            try:
                if w.isVisible():
                    w.hide()
                else:
                    # 1.5: read the list again, so links added outside the window show up
                    w.data = load_links()
                    w.fill_sets()
                    w.fill_links()
                    w.show()
                    w.raise_()
                    w.activateWindow()
                return
            except Exception:
                QuickLinksTool._window = None
        parent = None
        try:
            parent = viewport.window()
        except Exception:
            parent = _main_window()
        w = make_window(parent)
        QuickLinksTool._window = w
        eddy_window(w, PLUGIN_NAME, EDDY_TIPS)  # eddy-window
        w.show()
        w.raise_()

    def on_deactivate(self, viewport):
        pass


def run(viewport=None):
    """Console entry point: run() opens the quick links."""
    QuickLinksTool().on_activate(viewport)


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
