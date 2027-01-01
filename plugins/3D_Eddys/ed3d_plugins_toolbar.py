# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Plugins Toolbar for IngeTrazo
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
3D Plugins Toolbar (version 3.5) - one-click icons for your IngeTrazo plugins
A toolbar along the top of the IngeTrazo window with a button for each of the
3D plugins (Print Scaler, Part Splitter, Brick & Block Studio, Loft, Gutters & Downpipes,
Soil & Waste Pipes, Scale Studio, Period Windows, Roof Tiles, Notepad). Click a button to start
that plugin. Right-click the toolbar to pick which buttons it shows, and whether
they have labels. Ctrl+Alt+B shows or hides the toolbar.

Workflow toolbars: a toolbar of steps to work through in order - say, making a building: floor
plan, bricks, windows, doors, frame, roof... Copy any buttons onto it (the same plugin can be on
it more than once, and on your other toolbars too), each step numbered with a note of your own.
The next step is lit up; each one gets a tick when you've done it; 'Start again' clears them.
'Open last' (at the end of each workflow toolbar) opens the model you last had open, in one click -
the top one in IngeTrazo's own File > Open Recent list.
Make one with Arrange toolbars (right-click any of the toolbars).

Simple view (the first button on the main toolbar): hides all of IngeTrazo's other toolbars so only
yours are left - fewer buttons to frighten a beginner. Click it again and they all come back. It
stays on next time you start IngeTrazo, and puts them back for a moment as IngeTrazo closes, so
IngeTrazo never saves them hidden.

What do you want to make? (the big button after Simple view): pick Make a building, Make a bridge
and so on, and a maroon-and-gold toolbar comes up with that job's steps across your plugins -
1 Floor plan, 2 Openings, 3 Frame... Click a step to open that plugin; 'Next' closes the plugin
you're in and opens the next one. Done steps get a tick and the next one is lit up. It remembers
where you'd got to when you restart IngeTrazo. 'Close' puts it away.

Step toolbar: open any plugin and a toolbar of its pages comes up - 1 Start here, 2 Shape, 3 Walls...
Click a step to go to that page, or 'Next' for the next one. The page you're on is lit up and the
ones you've been to get a tick. It goes away when you close the plugin. Turn it off or on by
right-clicking any of the 3D Plugins toolbars.
"""

import os
import json
import math

VERSION = "3.94"  # 3.94: the video link for 3D Track Plan; 3.93: Track plan button (Railway & outside), for 3D Track Plan, and a "Plan the track (layout)" job; 3.92: the Make menu's Printing is now Print & cut, as laser cutting is in there too; 3.90: the video link for 3D Lattice & Framework; 3.89: Lattice button (Railway & outside), for 3D Lattice & Framework, and a "Make lattice steelwork" job; 3.88: the video link for 3D Ladders & Stairs; 3.87: Ladders button (Railway & outside), for 3D Ladders & Stairs, and a "Make ladders, stairs & scaffolding" job; 3.86: the video link for 3D Laser Cut; 3.85: Laser cut button (Scale & print), for 3D Laser Cut, and a "Make a laser-cut kit" job; 3.84: Track plan button (Railway & outside), for 3D Track Plan, and a "Plan the track (layout)" job; 3.83: an "&" in a button or menu name shows as "&" (it showed as "_" - "Brick _Block Studio") on the toolbars, the right-click tick list, workflow steps and the Quick toolbar; 3.82: How to install video is the new all-in-one-go one, a second video for installing one plugin at a time (or from GitHub), and the video link for 3D Age It; 3.81: Print studio button taken off again (printing is in Age It's Blender panel); 3.79: Age it button (Walls), for 3D Age It, and the video link for 3D Furniture & Fittings; 3.78: video link for 3D Industrial & Yard; 3.77: Furniture button (Railway & outside), for 3D Furniture & Fittings, and a "Make furniture & fittings" job; 3.76: 3D Industrial Pipework renamed 3D Industrial & Yard (saved layouts follow it), and its job is now "Make industrial & yard items"; 3.75: Industrial button (Pipes & gutters), for 3D Industrial Pipework, and a "Make industrial pipework" job; 3.74: video link for 3D Platforms; 3.73: Platform button (Railway & outside), for 3D Platforms, and a "Make a platform" job; 3.72: Clothes button (Railway & outside), for 3D Photo to Clothes; 3.71: video link for 3D Corrugated Iron; 3.70: video link for 3D Signs & Boards and 3D Text on Object (one video for both); 3.69: 3D Bend video link; 3.68: Make... lists every job whose first plugin you have - if a later step's plugin is missing, the job says which one ("needs 3D Scale Studio") instead of disappearing; 3.67: Bend button (Shaping tools), for 3D Bend; 3.66: Figures button (Railway & outside), for 3D Figures, and a "Make a figure (person)" job; 3.65: the other plugins can find this one when it was installed from IngeTrazo's Extensions window (it registers itself under its usual name); 3.64: video link for 3D Tunnel Portals; 3.63: Tunnel button (Railway & outside), for 3D Tunnel Portals, and a "Make a tunnel portal" job; 3.62: video link for 3D Wagon Loads; 3.61: Wagon loads button (Railway & outside), for 3D Wagon Loads, and a "Make a wagon load (with a sheet)" job; 3.60: Arrange toolbars list in two columns side by side, so more toolbars fit; 3.59: the same button can be on more than one toolbar - pick it in Arrange toolbars, choose the toolbar and click Copy there (untick it to hide it everywhere); 3.58: Arrange toolbars tidied up - the buttons sit in labelled boxes (The picked button, Toolbars, Ready-made, My layout), only the ones that fit what you have picked can be clicked, the ready-made layouts are in one drop-down, and a short 1-2-3 at the top; 3.57: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; 3.56: video link for 3D Railway Signals; 3.55: Signals button (Railway & outside), for 3D Railway Signals, and a "Make a railway signal" job; 3.54: Push pull button renamed Push pull / Scale (the plugin is now 3D Push Pull / Scale); 3.53: Round button (Shaping tools), for 3D Round & Bevel; 3.52: Which toolbars show (right-click a toolbar) - a tick list of your toolbars, tick the ones you want; 3.51: Show only this toolbar (right-click a toolbar) - hides your other 3D Plugins toolbars, leaving IngeTrazo's own tools; Show all my 3D Plugins toolbars brings them back; 3.50: Resegment button (Shaping tools), for 3D Resegment; 3.49: Push pull button (Shaping tools), for 3D Joint Push Pull; 3.48: Farm button (Railway & outside), for 3D Farm & Industrial, and Make a farm building / Make a factory unit jobs in a new Farm & industrial group in Make...; 3.47: Make... works out its list of jobs each time you click it, so on a Mac (where the plugins load after the toolbar) the jobs aren't missing; 3.46: a second video button on Bridges & Arches - Every bridge style (the long walk-through); 3.45: Show all my 3D Plugins toolbars (right-click a toolbar) - brings back any you have hidden; 3.44: video links for Shop Fronts, Low Relief and Photo to Building; 3.43: Add a button here... (right-click a toolbar) - pick buttons from a list and they jump straight onto that toolbar; 3.42: Quick toolbar: click a button's name to pick it (it lights up) - no little tick boxes to hit - and it says if anything goes wrong; 3.41: Quick toolbar... (right-click a toolbar) - a little extra toolbar with just the one or two buttons you pick, for now; your arranged toolbars aren't touched, and it goes when you close it (or IngeTrazo); Show only a few buttons taken off; 3.40: Show only a few buttons... now opens (it stopped on a mistake before); 3.39: Show only a few buttons... (right-click a toolbar) - tick just the ones you want, and Back to my usual buttons puts the rest back; 3.38: Text button (Shaping tools), for 3D Text on Object; 3.37: Canopies video link; 3.36: Station Canopies renamed 3D Canopies (saved layouts follow it); Make a canopy or veranda; 3.35: Save layout and Put back saved layout buttons in Arrange toolbars, and the settings can't be spoilt by a forced restart; 3.34: Signs button (Railway & outside), for 3D Signs & Boards; 3.33: Photo to Building button (Walls), and a "Make a building from a photo" job - the photo fills in Floor plan and Openings, then on to Frame; 3.32: Make... menu's "How to install" video is now the all-in-one-go install with 3D Check for Updates; 3.31: the Make... menu only lists the jobs whose plugins are all installed (Make a shop needs Shop Fronts, Make a low relief building needs Low Relief); 3.30: Low Relief button (Scale & print), and a "Make a low relief building" job with a Low relief step before Scale & print; 3.29: Shop Fronts button (Doors & windows), and a "Make a shop" job with a Shop front step after the windows; 3.28: video link for Bridges & Arches; 3.27: Make... sorted into groups (Buildings, Railway & outside, Locos, wagons & parts, Printing), with new jobs - station building, goods/engine shed, timber building, tin shed, factory chimney, riveted part, boiler with a dome; 3.26: closing the empty Untitled tab no longer asks you to save it (answers Don't Save for you); 3.25: Realistic Wall video link; 3.24: the Start window closes the empty Untitled tab IngeTrazo starts with, once your model is open; 3.23: the Start window shows each model's own name (not its folder), and uses IngeTrazo's list of recent models (not a list of folders); 3.22: a Start window when IngeTrazo opens - open the last model, open another, or start a new one; 3.21: Make a building / bridge: walling is a choice - Bricks or Realistic wall; 3.20: Realistic Wall button; 3.19: Card Kit video link; 3.18: version number taken off the main toolbar; 3.17: Card Kit button (Scale & print), and Make a card kit in Make...; 3.16: How to install video in the Make... menu; 3.15: Scale Studio video link; 3.14: Layers & Colours video link; 3.13: Soil & Waste Pipes video link; 3.12: Gutters video link; 3.11: Bricks video link; 3.10: Check for Updates button; 3.9: Roof Tiles video link; 3.8: Chimneys video link; 3.7: Doors video link; 3.6: Windows video link; 2.1: 'Open last' button on the workflow toolbars; 2.2: Bridges & Arches button;
                  # 2.3: Simple view button - hides all the toolbars except yours;
                  # 2.4: Step toolbar - a numbered toolbar of a plugin's pages when you open it;
                  # 2.5: Simple view first on the toolbar; step toolbar also checks every half second
                  #      (it didn't come up on Floor Plan);
                  # 2.6: step toolbar made bigger and bolder in maroon and gold, Simple view at its
                  #      start, '&' in page names shows properly (Base & top);
                  # 2.7: step buttons made bigger for sure (size and font set on each button, not just
                  #      the style); version number shown on the toolbars;
                  # 2.8: 'What do you want to make?' - pick a building, a bridge... and a maroon-and-gold
                  #      toolbar takes you through the plugins for it, one step at a time;
                  # 2.9: step toolbars and buttons a size smaller (2.8 was a bit too big);
                  # 3.0: the job toolbar (Make a building...) is your normal plugin buttons in a row,
                  #      numbered; 'What do you want to make?' is a normal button ('Make...');
                  # 3.1: picking a job lights up step 1 (the one you're on), not step 2; a step gets
                  #      its tick when you move on from it;
                  # 3.2: roof step with a choice of covering - roof tiles or roof sheets - on the
                  #      building and the canopy (it remembers which you picked);
                  # 3.3: Simple view and Make... are in Arrange toolbars like the other buttons, so
                  #      they can be moved, put on another toolbar, or unticked;
                  # 3.4: video links - 'Watch: Getting started' in Make..., and a 'Watch the video'
                  #      button on the page bar of any plugin that has a video;
                  # 3.5: video links for Openings and Subframe
from tools.base import Tool

PLUGIN_NAME = "3D Plugins Toolbar"
TOOLBAR_NAME = "ThreeDPluginsToolbar"
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_plugins_toolbar.json")
SAVED_FILE = SETTINGS_FILE + ".good_copy"      # 3.35: your saved layout (the Save layout button)

# (name the plugin registers with, its shortcut, short label, icon)
PLUGINS = [
    ("3D Period Windows", "Ctrl+Alt+N", "Windows", "window"),
    ("3D Brick & Block Studio", "Ctrl+Shift+T", "Bricks", "brick"),
    ("3D Gutters & Downpipes", "Ctrl+Alt+G", "Gutters", "gutter"),
    ("3D Soil & Waste Pipes", "Ctrl+Alt+W", "Soil pipes", "soil"),
    ("3D Loft", "Ctrl+Alt+L", "Loft", "loft"),
    ("3D Print Scaler", "Ctrl+Alt+P", "Scaler", "scaler"),
    ("3D Part Splitter", "Ctrl+Alt+Z", "Splitter", "splitter"),
    ("3D Scale Studio", "Ctrl+Alt+K", "Scale studio", "ruler"),
    ("3D Roof Tiles", "Ctrl+Alt+R", "Roof", "roof"),
    ("3D Notepad", "Ctrl+Alt+J", "Notes", "note"),
    ("3D Quick Links", "Ctrl+Alt+A", "Links", "links"),
    ("3D Wood Planking", "Ctrl+Alt+O", "Planks", "planks"),
    ("3D Period Doors", "Ctrl+Alt+D", "Doors", "door"),
    ("3D Shop Fronts", "Ctrl+Alt+Shift+S", "Shop front", "shopfront"),
    ("3D Signs & Boards", "Ctrl+Alt+Shift+N", "Signs", "sign"),
    ("3D Fences & Gates", "Ctrl+Alt+F", "Fences", "fence"),
    ("3D Wrap", "Ctrl+Alt+U", "Wrap", "wrap"),
    ("3D Chimneys", "Ctrl+Alt+H", "Chimneys", "chimney"),
    ("3D Corrugated Iron", "Ctrl+Alt+I", "Tin sheet", "corrugated"),
    ("3D Canopies", "Ctrl+Alt+C", "Canopy", "canopy"),
    ("3D Centre Finder", "Ctrl+Alt+M", "Centre", "centre"),
    ("3D Timeline", "Ctrl+Alt+T", "Timeline", "timeline"),
    ("3D Find & Replace", "Ctrl+Alt+X", "Swap parts", "swap"),
    ("3D Place Along Line", "Ctrl+Alt+S", "Along line", "along"),
    ("3D Layers & Colours", "Ctrl+Alt+V", "Layers", "layers"),
    ("3D Pieces In", "Ctrl+Alt+E", "Pieces in", "piecesin"),
    ("3D Blend", "Ctrl+Shift+B", "Blend", "blend"),
    ("3D Subframe", "Ctrl+Alt+Y", "Subframe", "subframe"),
    ("3D Floor Plan", "Ctrl+Alt+Shift+F", "Floor plan", "floorplan"),
    ("3D Openings", "Ctrl+Shift+O", "Openings", "openings"),
    ("3D Show / Hide", "Ctrl+Alt+Shift+H", "Show/hide", "eye"),
    ("3D Bridges & Arches", "Ctrl+Alt+Shift+B", "Bridges", "bridge"),
    ("3D Check for Updates", "Ctrl+Alt+Shift+U", "Updates", "update"),
    ("3D Card Kit", "Ctrl+Alt+Shift+K", "Card kit", "cardkit"),
    ("3D Realistic Wall", "Ctrl+Shift+W", "Stone face", "realwall"),
    ("3D Low Relief", "Ctrl+Alt+Shift+L", "Low relief", "lowrelief"),
    ("3D Photo to Building", "Ctrl+Alt+Shift+P", "From photo", "photo"),
    ("3D Text on Object", "Ctrl+Alt+Shift+T", "Text", "text"),
    ("3D Farm & Industrial", "Ctrl+Alt+Shift+G", "Farm", "barn"),
    ("3D Push Pull / Scale", "Ctrl+Alt+Shift+J", "Push pull / Scale", "pushpull"),
    ("3D Resegment", "Ctrl+Alt+Shift+R", "Resegment", "resegment"),
    ("3D Round & Bevel", "Ctrl+Alt+Shift+E", "Round", "roundbevel"),
    ("3D Bend", "Ctrl+Alt+Shift+V", "Bend", "bend"),
    ("3D Railway Signals", "Ctrl+Alt+Shift+Q", "Signals", "signal"),
    ("3D Wagon Loads", "Ctrl+Alt+Shift+W", "Wagon loads", "wagonload"),
    ("3D Tunnel Portals", "Ctrl+Alt+Shift+O", "Tunnel", "tunnel"),
    ("3D Platforms", "Ctrl+Alt+Shift+Z", "Platform", "platform"),
    ("3D Figures", "Ctrl+Alt+Shift+M", "Figures", "figure"),
    ("3D Photo to Clothes", "Ctrl+Alt+Shift+C", "Clothes", "clothes"),
    ("3D Industrial & Yard", "Ctrl+Alt+Shift+I", "Industrial", "industrial"),
    ("3D Furniture & Fittings", "Ctrl+Alt+Shift+A", "Furniture", "furniture"),
    ("3D Age It", "Ctrl+Alt+Shift+D", "Age it", "ageit"),
    ("3D Track Plan", "Ctrl+Alt+Shift+Y", "Track plan", "trackplan"),
    ("3D Laser Cut", "Ctrl+Alt+Shift+X", "Laser cut", "laser"),
    ("3D Ladders & Stairs", "Ctrl+Shift+L", "Ladders", "ladders"),
    ("3D Lattice & Framework", "Ctrl+Shift+F", "Lattice", "lattice"),
]


# buttons that aren't plugins, but can be moved about in Arrange toolbars like the rest
SIMPLE_ITEM = "Simple view (hide IngeTrazo's other toolbars)"
MAKE_ITEM = "Make... (what do you want to make?)"
SPECIAL = {SIMPLE_ITEM: "simple", MAKE_ITEM: "make"}



def _amp(text):
    """3.83: an '&' in a button or menu name is shown as itself - on its own Qt takes it as a shortcut-key mark
    and shows a '_' instead ('Brick _Block Studio')."""
    t = str(text or "")
    return t.replace("&&", "\x00").replace("&", "&&").replace("\x00", "&&")

def item_icon(entry):
    if entry in SPECIAL:
        return make_icon(SPECIAL[entry])
    p = next((p for p in PLUGINS if p[0] == entry), None)
    return make_icon(p[3]) if p else make_icon("note")


# plugins that have been renamed: (old name, new name), so saved button layouts still fit
RENAMED = {"3D Scale Converter": "3D Scale Studio", "3D Station Canopies": "3D Canopies",
           "3D Industrial Pipework": "3D Industrial & Yard"}


def load_settings():
    s = {'visible': True, 'hidden': [], 'labels': True}
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            s.update(json.load(f))
    except Exception:
        # 3.35: spoilt (a forced restart part-way through saving): your saved layout instead
        try:
            with open(SAVED_FILE, "r", encoding="utf-8") as f:
                s.update(json.load(f))
        except Exception:
            pass
    for k in ('layout', 'hidden'):
        if isinstance(s.get(k), list):
            s[k] = [RENAMED.get(x, x) for x in s[k]]
    return s


def save_settings(s):
    # 3.35: written to a spare file first, then swapped in - a forced restart can't leave it half written
    try:
        tmp = SETTINGS_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(s, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, SETTINGS_FILE)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Icons, drawn here so nothing extra has to be installed
# ---------------------------------------------------------------------------
def make_icon(kind):
    from PySide6.QtGui import QPixmap, QPainter, QColor, QPen, QBrush, QIcon, QPainterPath, QPolygonF
    from PySide6.QtCore import Qt, QRectF, QPointF
    S = 32
    pm = QPixmap(S, S)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    dark = QPen(QColor(50, 50, 50), 1.4)

    if kind == "window":
        p.setPen(dark)
        p.setBrush(QColor(245, 245, 240))
        path = QPainterPath()
        path.moveTo(7, 29)
        path.lineTo(7, 12)
        path.arcTo(QRectF(7, 3, 18, 18), 180, -180)
        path.lineTo(25, 29)
        path.closeSubpath()
        p.drawPath(path)
        p.setBrush(QColor(170, 210, 235))
        inner = QPainterPath()
        inner.moveTo(10, 26)
        inner.lineTo(10, 12)
        inner.arcTo(QRectF(10, 6, 12, 12), 180, -180)
        inner.lineTo(22, 26)
        inner.closeSubpath()
        p.drawPath(inner)
        p.drawLine(QPointF(16, 6), QPointF(16, 26))
        p.drawLine(QPointF(10, 17), QPointF(22, 17))
        p.setBrush(QColor(200, 195, 180))
        p.drawRect(QRectF(5, 27, 22, 3))
    elif kind == "brick":
        p.setPen(QPen(QColor(235, 225, 210), 1.2))
        p.setBrush(QColor(170, 80, 55))
        for r in range(4):
            y = 4 + r * 6.5
            off = 0 if r % 2 == 0 else -6
            for c in range(4):
                p.drawRect(QRectF(2 + off + c * 12, y, 11, 5.5))
    elif kind == "gutter":
        p.setPen(dark)
        p.setBrush(QColor(90, 95, 100))
        g = QPainterPath()
        g.moveTo(2, 6)
        g.lineTo(30, 6)
        g.arcTo(QRectF(2, 0, 28, 14), 0, -180)
        g.closeSubpath()
        p.drawPath(g)
        p.drawRect(QRectF(20, 12, 5, 14))
        p.drawRect(QRectF(16, 25, 10, 4))
    elif kind == "soil":
        p.setPen(dark)
        p.setBrush(QColor(80, 85, 90))
        p.drawRect(QRectF(12, 2, 8, 20))
        p.drawRect(QRectF(10, 2, 12, 4))
        b = QPainterPath()
        b.moveTo(12, 21)
        b.lineTo(20, 21)
        b.quadTo(20, 26, 26, 26)
        b.lineTo(30, 26)
        b.lineTo(30, 30)
        b.lineTo(26, 30)
        b.quadTo(12, 30, 12, 21)
        p.drawPath(b)
        p.setBrush(QColor(140, 145, 150))
        p.drawRect(QRectF(4, 12, 8, 5))
    elif kind == "furniture":
        # a wooden chair seen from the side, with a little teapot beside it
        p.setPen(dark)
        p.setBrush(QColor(150, 105, 60))
        p.drawRect(QRectF(5, 16, 14, 3))                      # the seat
        p.drawRect(QRectF(5, 19, 2.5, 11))                    # front leg
        p.drawRect(QRectF(16.5, 3, 2.5, 27))                  # back post and back leg
        p.drawRect(QRectF(12, 4, 6, 2.5))                     # top rail
        p.drawRect(QRectF(12, 9, 6, 2))                       # middle rail
        p.drawLine(QPointF(7, 25), QPointF(17, 25))           # stretcher
        p.setBrush(QColor(110, 60, 30))
        p.drawEllipse(QRectF(21, 22, 9, 8))                   # teapot
        p.drawLine(QPointF(30, 24), QPointF(32, 21))          # spout
    elif kind == "ladders":
        # a ladder leaning over a flight of steps
        p.setPen(dark)
        p.setBrush(QColor(170, 172, 176))
        for k in range(4):                                    # the steps
            p.drawRect(QRectF(11 + k * 5, 25 - k * 5, 20 - k * 5, 5))
        p.setPen(QPen(QColor(150, 95, 40), 2.6))
        p.drawLine(QPointF(2.5, 30), QPointF(12, 2))          # the ladder's sides
        p.drawLine(QPointF(10, 30), QPointF(19.5, 2))
        p.setPen(QPen(QColor(150, 95, 40), 1.8))
        for k in range(5):
            y = 26.0 - k * 5.0
            x = 2.5 + (30.0 - y) * 9.5 / 28.0
            p.drawLine(QPointF(x, y), QPointF(x + 7.5, y))
        p.setPen(dark)
    elif kind == "lattice":
        # a tapering lattice tower, X braced
        p.setPen(QPen(QColor(70, 80, 95), 1.5))
        rows = [(30, 3.0, 29.0), (19, 6.8, 25.2), (10, 9.9, 22.1), (3, 12.3, 19.7)]
        for (y0, a0, b0), (y1, a1, b1) in zip(rows, rows[1:]):
            p.drawLine(QPointF(a0, y0), QPointF(b1, y1))
            p.drawLine(QPointF(b0, y0), QPointF(a1, y1))
            p.drawLine(QPointF(a1, y1), QPointF(b1, y1))
        p.setPen(QPen(QColor(142, 29, 51), 2.6))
        p.drawLine(QPointF(3, 30), QPointF(12.3, 3))          # the legs
        p.drawLine(QPointF(29, 30), QPointF(19.7, 3))
        p.setPen(dark)
    elif kind == "industrial":
        # a steel pipe with a flanged gate valve and its red handwheel
        p.setPen(dark)
        p.setBrush(QColor(170, 172, 172))
        p.drawRect(QRectF(1, 20, 30, 7))                      # the pipe
        p.setBrush(QColor(60, 62, 66))
        p.drawRect(QRectF(9, 16, 3, 15))                      # flanges
        p.drawRect(QRectF(20, 16, 3, 15))
        p.drawRect(QRectF(12, 18, 8, 11))                     # the valve body
        p.drawRect(QRectF(14, 9, 4, 9))                       # bonnet
        p.drawLine(QPointF(16, 3), QPointF(16, 9))            # stem
        p.setPen(QPen(QColor(200, 30, 30), 2.0))
        p.drawLine(QPointF(9, 5), QPointF(23, 5))             # the handwheel, edge on
        p.setPen(dark)
        p.setBrush(QColor(40, 130, 70))
        p.drawRect(QRectF(26, 20, 3, 7))                      # a colour band
    elif kind == "loft":
        p.setPen(dark)
        p.setBrush(QColor(120, 160, 200))
        l = QPainterPath()
        l.moveTo(4, 28)
        l.lineTo(28, 28)
        l.lineTo(21, 6)
        l.lineTo(11, 6)
        l.closeSubpath()
        p.drawPath(l)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(30, 60, 120), 1.6))
        p.drawEllipse(QRectF(10, 3, 12, 6))
        p.drawRect(QRectF(4, 25, 24, 5))
    elif kind == "subframe":
        # a wall frame: plates, posts, a stud and a brace, round a window
        p.setPen(QPen(QColor(80, 50, 25), 1.0))
        p.setBrush(QColor(150, 104, 64))
        p.drawRect(QRectF(3, 26, 26, 3))                            # bottom plate
        p.drawRect(QRectF(3, 4, 26, 3))                             # top plate
        p.setBrush(QColor(120, 82, 50))
        p.drawRect(QRectF(3, 7, 3, 19))                             # end posts
        p.drawRect(QRectF(26, 7, 3, 19))
        p.setBrush(QColor(215, 150, 50))
        p.drawRect(QRectF(15, 11, 9, 2.5))                          # lintel and sill
        p.drawRect(QRectF(15, 20, 9, 2.5))
        p.setBrush(QColor(200, 120, 40))
        p.drawRect(QRectF(13, 7, 2.5, 19))                          # post by the window
        p.setPen(QPen(QColor(90, 120, 70), 2.4))
        p.drawLine(QPointF(7, 25), QPointF(12, 8))                  # brace
    elif kind == "floorplan":
        # a plan from above: an L of walls, an inside wall, the floor showing through
        p.setPen(QPen(QColor(110, 60, 40), 1.0))
        p.setBrush(QColor(196, 120, 90))
        o = QPainterPath()
        for x, y in ((3, 29), (29, 29), (29, 15), (17, 15), (17, 3), (3, 3)):
            (o.moveTo if o.elementCount() == 0 else o.lineTo)(x, y)
        o.closeSubpath()
        i = QPainterPath()
        for x, y in ((7, 25), (25, 25), (25, 19), (13, 19), (13, 7), (7, 7)):
            (i.moveTo if i.elementCount() == 0 else i.lineTo)(x, y)
        i.closeSubpath()
        p.drawPath(o.subtracted(i))
        p.setBrush(QColor(240, 225, 195))
        p.drawPath(i)
        p.setBrush(QColor(225, 170, 120))
        p.drawRect(QRectF(7, 13, 6, 2))                            # an inside wall
    elif kind == "openings":
        # a wall with a window hole and a doorway cut up from the bottom
        p.setPen(QPen(QColor(110, 60, 40), 1.0))
        p.setBrush(QColor(196, 120, 90))
        w_ = QPainterPath()
        for x, y in ((3, 29), (17, 29), (17, 15), (25, 15), (25, 29), (29, 29), (29, 5), (3, 5)):
            (w_.moveTo if w_.elementCount() == 0 else w_.lineTo)(x, y)
        w_.closeSubpath()
        h_ = QPainterPath()
        h_.addRect(QRectF(6, 10, 7, 9))
        p.drawPath(w_.subtracted(h_))
        p.setBrush(QColor(190, 215, 235))                           # sky through the window
        p.drawRect(QRectF(6, 10, 7, 9))
    elif kind == "blend":
        # a post standing on a block, a curved fillet blending one into the other
        p.setPen(dark)
        p.setBrush(QColor(200, 205, 212))
        p.drawRect(QRectF(3, 22, 26, 7))                            # the base
        p.setBrush(QColor(235, 120, 30))
        f = QPainterPath()
        f.moveTo(6, 22)
        f.quadTo(12, 22, 12, 15)
        f.lineTo(20, 15)
        f.quadTo(20, 22, 26, 22)
        f.closeSubpath()
        p.drawPath(f)                                               # the blend
        p.setBrush(QColor(60, 140, 220))
        p.drawRect(QRectF(12, 3, 8, 19))                            # the post
    elif kind == "scaler":
        p.setPen(dark)
        p.setBrush(QColor(225, 120, 40))
        p.drawRect(QRectF(5, 14, 14, 14))
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(225, 120, 40), 1.4, Qt.DashLine))
        p.drawRect(QRectF(5, 4, 24, 24))
        p.setPen(QPen(QColor(50, 50, 50), 2.0))
        p.drawLine(QPointF(17, 16), QPointF(26, 7))
        p.drawLine(QPointF(26, 7), QPointF(21, 7))
        p.drawLine(QPointF(26, 7), QPointF(26, 12))
    elif kind == "ruler":
        p.setPen(dark)
        p.setBrush(QColor(240, 205, 90))
        p.drawRect(QRectF(2, 10, 28, 12))
        for i in range(1, 9):
            x = 2 + i * 3.1
            h = 6 if i % 2 == 0 else 3.5
            p.drawLine(QPointF(x, 10), QPointF(x, 10 + h))
    elif kind == "roof":
        p.setPen(QPen(QColor(90, 40, 25), 1.0))
        p.setBrush(QColor(176, 84, 56))
        for r in range(4):
            y = 22 - r * 5.5
            inset = r * 3.0
            off = 0 if r % 2 == 0 else 3.0
            x = 3 + inset + off
            while x < 29 - inset - 0.5:
                w = min(6.0, 29 - inset - x)
                p.drawRect(QRectF(x, y, w, 5.0))
                x += 6.0
        p.setPen(QPen(QColor(60, 60, 60), 1.6))
        p.drawLine(QPointF(2, 28), QPointF(30, 28))
    elif kind == "wrap":
        p.setPen(QPen(QColor(90, 40, 25), 1.0))
        p.setBrush(QColor(176, 84, 56))
        for r in range(5):
            y = 26 - r * 5.0
            w0 = 10.0 - r * 1.0
            for k in range(-2, 2):
                x = 16 + k * w0 + (w0 / 2 if r % 2 else 0)
                if 16 - 2 * w0 <= x <= 16 + w0:
                    p.drawRect(QRectF(x, y, w0 - 0.8, 4.2))
    elif kind == "corrugated":
        path = QPainterPath()
        for row, y0 in enumerate((6.0, 18.0)):
            p.setPen(QPen(QColor(70, 76, 82), 1.0))
            p.setBrush(QColor(150, 158, 164) if row == 0 else QColor(168, 112, 74))
            pts = [QPointF(3 + i * 0.5, y0 + 1.6 * math.sin(i * 0.5 * 2 * math.pi / 5.0)) for i in range(53)]
            pts += [QPointF(29, y0 + 10), QPointF(3, y0 + 10)]
            p.drawPolygon(QPolygonF(pts))
            p.setPen(QPen(QColor(90, 96, 100), 0.7))
            for k in range(6):
                x = 5.5 + k * 5.0
                p.drawLine(QPointF(x, y0 + 2), QPointF(x, y0 + 10))
    elif kind == "roundbevel":
        # a grey block whose top corner is rounded off, the round picked out in gold
        import math as _m
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(170, 172, 180))
        pts = [QPointF(5, 27), QPointF(27, 27), QPointF(27, 15)]
        pts += [QPointF(15 + 12 * _m.cos(k * _m.pi / 16), 15 - 12 * _m.sin(k * _m.pi / 16)) for k in range(9)]
        pts += [QPointF(5, 3)]
        p.drawPolygon(QPolygonF(pts))
        pen = QPen(QColor(201, 154, 46), 2.4)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.NoBrush)
        p.drawPolyline(QPolygonF([QPointF(15 + 12 * _m.cos(k * _m.pi / 16), 15 - 12 * _m.sin(k * _m.pi / 16))
                                  for k in range(9)]))
        p.setPen(QPen(QColor(120, 120, 130), 1.0, Qt.DashLine))
        p.drawLine(QPointF(27, 15), QPointF(27, 3))
        p.drawLine(QPointF(27, 3), QPointF(15, 3))
    elif kind == "bend":
        # a straight grey bar (faint) and the same bar bent round a curve in gold
        p.setPen(QPen(QColor(150, 150, 160), 1.0, Qt.DashLine))
        p.setBrush(Qt.NoBrush)
        p.drawRect(QRectF(3, 24, 26, 5))
        band = QPainterPath()
        band.moveTo(3, 24)
        band.arcTo(QRectF(3, 6, 36, 36), 180, -90)
        band.lineTo(21, 13)
        band.arcTo(QRectF(10, 13, 22, 22), 90, 90)
        band.closeSubpath()
        p.setPen(QPen(QColor(60, 60, 70), 1.0))
        p.setBrush(QColor(225, 185, 70))
        p.drawPath(band)
    elif kind == "resegment":
        # a blocky 8-sided circle (grey) beside a smooth one (gold), an arrow between
        import math as _m
        p.setPen(QPen(QColor(60, 60, 70), 1.2))
        p.setBrush(QColor(170, 172, 180))
        p.drawPolygon(QPolygonF([QPointF(9 + 6.5 * _m.cos(k * _m.pi / 4 + _m.pi / 8),
                                         16 + 6.5 * _m.sin(k * _m.pi / 4 + _m.pi / 8)) for k in range(8)]))
        p.setBrush(QColor(225, 185, 70))
        p.drawEllipse(QPointF(24, 16), 6.5, 6.5)
        p.setPen(QPen(QColor(46, 125, 50), 1.6))
        p.drawLine(QPointF(14.5, 6), QPointF(19, 6))
        p.drawLine(QPointF(19, 6), QPointF(17, 4.5))
        p.drawLine(QPointF(19, 6), QPointF(17, 7.5))
    elif kind == "pushpull":
        # a curved sheet (blue) with a thickened copy (gold) lifted off it, arrows between
        p.setPen(QPen(QColor(50, 50, 60), 1.0))
        p.setBrush(QColor(225, 185, 70))
        top = QPainterPath()
        top.moveTo(3, 13)
        top.cubicTo(9, 3, 23, 3, 29, 13)
        top.lineTo(29, 17)
        top.cubicTo(23, 7, 9, 7, 3, 17)
        top.closeSubpath()
        p.drawPath(top)
        p.setPen(QPen(QColor(40, 90, 160), 2.2))
        p.setBrush(Qt.NoBrush)
        low = QPainterPath()
        low.moveTo(3, 27)
        low.cubicTo(9, 17, 23, 17, 29, 27)
        p.drawPath(low)
        p.setPen(QPen(QColor(46, 125, 50), 1.6))
        for x, y0 in ((8.0, 22.0), (16.0, 19.0), (24.0, 22.0)):
            p.drawLine(QPointF(x, y0), QPointF(x, y0 - 6))
            p.drawLine(QPointF(x, y0 - 6), QPointF(x - 2, y0 - 4))
            p.drawLine(QPointF(x, y0 - 6), QPointF(x + 2, y0 - 4))
    elif kind == "barn":
        # a Dutch barn: a curved grey roof on red stanchions, hay inside
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(225, 190, 90))
        p.drawRect(QRectF(7, 18, 18, 11))                                                     # the hay
        p.setBrush(QColor(160, 50, 40))
        for x in (4.0, 15.0, 26.0):
            p.drawRect(QRectF(x, 14, 2.4, 16))                                                # stanchions
        p.setPen(QPen(QColor(50, 50, 60), 1.0))
        p.setBrush(QColor(120, 124, 132))
        roof = QPainterPath()
        roof.moveTo(1, 16)
        roof.cubicTo(5, 3, 27, 3, 31, 16)
        roof.lineTo(29, 16)
        roof.cubicTo(25, 6.5, 7, 6.5, 3, 16)
        roof.closeSubpath()
        p.drawPath(roof)
        p.setPen(QPen(QColor(90, 94, 102), 0.6))
        for x in (8.0, 12.0, 16.0, 20.0, 24.0):
            p.drawLine(QPointF(x, 8.2 if 10 < x < 22 else 10.5), QPointF(x, 11.5 if 10 < x < 22 else 13.2))
    elif kind == "canopy":
        p.setPen(QPen(QColor(50, 50, 60), 1.0))
        p.setBrush(QColor(110, 112, 124))
        p.drawPolygon(QPolygonF([QPointF(2, 5), QPointF(30, 10), QPointF(30, 13), QPointF(2, 8)]))   # the roof
        p.setBrush(QColor(214, 200, 160))
        p.setPen(QPen(QColor(130, 110, 70), 0.8))
        pts = [QPointF(4, 13), QPointF(30, 13)]
        x = 30.0
        while x > 4.5:
            pts.append(QPointF(x, 16.5))
            pts.append(QPointF(x - 1.6, 19.5))
            pts.append(QPointF(x - 3.2, 16.5))
            x -= 3.2
        p.drawPolygon(QPolygonF(pts))                                                         # the valance
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(50, 80, 65))
        for cx in (9.0, 23.0):
            p.drawRect(QRectF(cx - 1.2, 16, 2.4, 13))
            p.drawRect(QRectF(cx - 2.2, 27, 4.4, 3))
            p.drawPolygon(QPolygonF([QPointF(cx - 4, 16), QPointF(cx + 4, 16), QPointF(cx + 1.2, 19),
                                     QPointF(cx - 1.2, 19)]))
    elif kind == "chimney":
        p.setPen(QPen(QColor(60, 60, 60), 1.4))
        p.drawLine(QPointF(1, 30), QPointF(31, 18))          # the roof slope
        p.setPen(QPen(QColor(90, 40, 25), 1.0))
        p.setBrush(QColor(176, 84, 56))
        p.drawPolygon(QPolygonF([QPointF(9, 27), QPointF(9, 11), QPointF(23, 11), QPointF(23, 21.7)]))
        p.drawRect(QRectF(7.5, 8.5, 17, 3))                     # oversailing course
        p.setBrush(QColor(200, 110, 60))
        p.drawRect(QRectF(10.5, 2.5, 4, 6))                     # the pots
        p.drawRect(QRectF(17.5, 2.5, 4, 6))
        p.setPen(QPen(QColor(120, 50, 30), 0.8))
        for y in (14, 17, 20, 23):
            p.drawLine(QPointF(9, y), QPointF(23, y))
    elif kind == "fence":
        p.setPen(QPen(QColor(80, 50, 25), 1.0))
        p.setBrush(QColor(150, 104, 64))
        p.drawRect(QRectF(2, 13, 28, 3.5))
        p.drawRect(QRectF(2, 22, 28, 3.5))
        for i in range(5):
            x = 3.5 + i * 5.6
            p.drawPolygon(QPolygonF([QPointF(x, 29), QPointF(x + 3.6, 29), QPointF(x + 3.6, 9),
                                     QPointF(x + 1.8, 5.5), QPointF(x, 9)]))
    elif kind == "door":
        p.setPen(QPen(QColor(220, 218, 210), 1.0))
        p.setBrush(QColor(236, 234, 226))
        p.drawRect(QRectF(7, 2, 18, 28))
        p.setPen(QPen(QColor(25, 55, 40), 1.0))
        p.setBrush(QColor(52, 96, 72))
        p.drawRect(QRectF(9.5, 4.5, 13, 25.5))
        p.setBrush(QColor(40, 78, 58))
        for y in (7, 17):
            p.drawRect(QRectF(11.5, y, 3.8, 8))
            p.drawRect(QRectF(16.7, y, 3.8, 8))
        p.setPen(QPen(QColor(30, 30, 30), 2.0))
        p.drawPoint(QPointF(20.5, 16.5))
    elif kind == "text":
        # a stone block with raised letters on it
        p.setPen(QPen(QColor(90, 80, 60), 1.0))
        p.setBrush(QColor(214, 200, 176))
        p.drawRect(QRectF(2, 7, 28, 18))
        from PySide6.QtGui import QFont
        f_ = QFont("Arial")
        f_.setPixelSize(15)
        f_.setBold(True)
        p.setFont(f_)
        p.setPen(QColor(55, 55, 65))
        p.drawText(QRectF(2, 7, 28, 18), Qt.AlignmentFlag.AlignCenter, "Abc")
    elif kind == "signal":
        # an upper quadrant signal: white post, red arm raised a little, lamp, and a green light
        p.setPen(QPen(QColor(70, 70, 70), 1.0))
        p.setBrush(QColor(236, 236, 230))
        p.drawRect(QRectF(19, 5, 4, 25))
        p.drawEllipse(QRectF(18.5, 2, 5, 5))
        p.setBrush(QColor(176, 30, 34))
        arm = QPainterPath()
        arm.moveTo(19, 11)
        arm.lineTo(3, 6)
        arm.lineTo(2.2, 9.8)
        arm.lineTo(19, 15)
        arm.closeSubpath()
        p.drawPath(arm)
        p.setPen(QPen(QColor(242, 242, 236), 1.6))
        p.drawLine(QPointF(6, 7.2), QPointF(5.3, 10.6))
        p.setPen(QPen(QColor(30, 30, 30), 1.0))
        p.setBrush(QColor(40, 40, 40))
        p.drawRect(QRectF(23, 16, 6, 7))
        p.setBrush(QColor(40, 200, 90))
        p.drawEllipse(QRectF(24.3, 17.8, 3.4, 3.4))
        p.setBrush(QColor(170, 168, 160))
        p.drawRect(QRectF(15, 28, 12, 3))
    elif kind == "wagonload":
        # an open wagon with a black sheet over its load, roped down
        p.setPen(QPen(QColor(40, 40, 40), 1.0))
        p.setBrush(QColor(110, 70, 50))
        p.drawRect(QRectF(2, 17, 28, 8))
        sheet = QPainterPath()
        sheet.moveTo(3, 18)
        sheet.cubicTo(4, 5, 28, 5, 29, 18)
        sheet.lineTo(29, 21)
        sheet.lineTo(3, 21)
        sheet.closeSubpath()
        p.setBrush(QColor(38, 38, 42))
        p.drawPath(sheet)
        p.setPen(QPen(QColor(214, 200, 160), 1.2))
        for x in (10.0, 16.0, 22.0):
            p.drawLine(QPointF(x, 8.8), QPointF(x, 21))
        p.setPen(QPen(QColor(30, 30, 30), 1.0))
        p.setBrush(QColor(60, 60, 64))
        p.drawEllipse(QRectF(5, 24, 6, 6))
        p.drawEllipse(QRectF(21, 24, 6, 6))
    elif kind == "sign":
        # a maroon name board with its lettering, and lamps along the top
        p.setPen(QPen(QColor(60, 16, 24), 1.0))
        p.setBrush(QColor(110, 34, 46))
        p.drawRect(QRectF(2, 15, 28, 9))
        p.setPen(QPen(QColor(240, 236, 224), 1.4))
        p.drawLine(QPointF(6, 19.5), QPointF(26, 19.5))
        p.setPen(QPen(QColor(120, 90, 30), 0.8))
        p.setBrush(QColor(214, 178, 84))
        for x in (7, 16, 25):
            p.drawLine(QPointF(x, 15), QPointF(x, 12))
            p.drawEllipse(QRectF(x - 3, 5, 6, 7))
    elif kind == "shopfront":
        # a little Victorian shop: cornice, fascia with its sign, two windows and a door
        maroon, gold = QColor(110, 34, 46), QColor(214, 178, 84)
        p.setPen(QPen(QColor(60, 16, 24), 1.0))
        p.setBrush(maroon)
        p.drawRect(QRectF(2, 4, 28, 3))                          # cornice
        p.drawRect(QRectF(3, 7, 26, 7))                          # fascia
        p.drawRect(QRectF(3, 14, 26, 16))                        # the shop front
        p.setPen(QPen(gold, 1.2))
        p.drawLine(QPointF(8, 10.5), QPointF(24, 10.5))          # the name on the sign
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(190, 220, 240))
        p.drawRect(QRectF(5, 16, 7, 9))                          # windows
        p.drawRect(QRectF(20, 16, 7, 9))
        p.setBrush(QColor(80, 22, 32))
        p.drawRect(QRectF(13.5, 16, 5, 14))                      # door
        p.setBrush(QColor(190, 220, 240))
        p.drawRect(QRectF(14.5, 17, 3, 5))
        p.setBrush(QColor(205, 198, 182))
        p.drawRect(QRectF(12.5, 29, 7, 2))                       # step
    elif kind == "planks":
        p.setPen(QPen(QColor(80, 50, 25), 1.0))
        for i, w in enumerate((5.5, 6.5, 5.0, 6.0)):
            x = 3 + sum((5.5, 6.5, 5.0, 6.0)[:i]) + i * 0.8
            p.setBrush(QColor(150 + 12 * (i % 2), 104 + 8 * (i % 2), 64))
            p.drawRect(QRectF(x, 4, w, 24))
        p.setPen(QPen(QColor(60, 40, 20), 1.6))
        p.drawPoint(QPointF(7, 10))
        p.drawPoint(QPointF(19, 22))
    elif kind == "centre":
        p.setPen(dark)
        p.setBrush(QColor(225, 232, 240))
        p.drawRect(QRectF(4, 6, 24, 20))                       # a face
        p.setPen(QPen(QColor(70, 120, 200), 1.0, Qt.DashLine))
        p.drawLine(QPointF(4, 16), QPointF(28, 16))           # centre lines
        p.drawLine(QPointF(16, 6), QPointF(16, 26))
        p.setPen(QPen(QColor(200, 50, 40), 1.6))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(16, 16), 4.5, 4.5)              # the centre mark
        p.drawLine(QPointF(16, 9.5), QPointF(16, 22.5))
        p.drawLine(QPointF(9.5, 16), QPointF(22.5, 16))
    elif kind == "timeline":
        p.setPen(dark)
        p.setBrush(QColor(235, 238, 242))
        p.drawRoundedRect(QRectF(2, 9, 28, 14), 3, 3)          # the strip
        for i, col in enumerate(((60, 120, 210), (230, 140, 30), (50, 150, 80), (190, 190, 190))):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(*col))
            p.drawRoundedRect(QRectF(4 + i * 6.5, 12, 5, 8), 1.5, 1.5)  # the steps
        p.setPen(QPen(QColor(210, 40, 40), 2.0))
        p.drawLine(QPointF(23.5, 6), QPointF(23.5, 26))          # where the model is now
    elif kind == "note":
        p.setPen(dark)
        p.setBrush(QColor(255, 244, 160))
        p.drawRect(QRectF(6, 4, 20, 25))
        p.setPen(QPen(QColor(120, 150, 200), 1.0))
        for i in range(5):
            y = 10 + i * 4
            p.drawLine(QPointF(9, y), QPointF(23, y))
        p.setPen(QPen(QColor(200, 60, 50), 2.2))
        p.drawLine(QPointF(19, 22), QPointF(29, 12))
        p.setPen(QPen(QColor(50, 50, 50), 1.0))
        p.drawLine(QPointF(17, 25), QPointF(19, 22))
    elif kind == "links":
        p.setPen(dark)
        p.setBrush(QColor(240, 200, 90))
        tab = QPainterPath()                                   # a folder
        tab.moveTo(3, 9)
        tab.lineTo(3, 6)
        tab.lineTo(12, 6)
        tab.lineTo(14, 9)
        tab.closeSubpath()
        p.drawPath(tab)
        p.drawRect(QRectF(3, 9, 26, 18))
        p.setPen(QPen(QColor(40, 90, 160), 2.2))               # a chain link on it
        p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(8, 15, 10, 6), 3, 3)
        p.drawRoundedRect(QRectF(14, 15, 10, 6), 3, 3)
    elif kind == "swap":
        import math as _m
        p.setPen(dark)
        p.setBrush(QColor(200, 205, 212))                      # a flat hex marker
        hexp = QPolygonF([QPointF(9 + 6 * _m.cos(_m.radians(a)), 10 + 6 * _m.sin(_m.radians(a)))
                          for a in range(0, 360, 60)])
        p.drawPolygon(hexp)
        grad_c = QColor(150, 110, 70)                          # becomes a domed rivet
        p.setBrush(grad_c)
        p.drawEllipse(QRectF(17, 16, 12, 12))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(235, 215, 185))
        p.drawEllipse(QRectF(20, 18.5, 4, 3))                  # its shine
        p.setPen(QPen(QColor(40, 120, 70), 2.0))               # the swap arrows
        p.setBrush(Qt.NoBrush)
        p.drawLine(QPointF(14, 6), QPointF(24, 6))
        p.drawLine(QPointF(24, 6), QPointF(24, 12))
        p.drawLine(QPointF(21, 9.5), QPointF(24, 12.5))
        p.drawLine(QPointF(27, 9.5), QPointF(24, 12.5))
        p.drawLine(QPointF(15, 26), QPointF(6, 26))
        p.drawLine(QPointF(6, 26), QPointF(6, 19))
        p.drawLine(QPointF(3, 22), QPointF(6, 18.5))
        p.drawLine(QPointF(9, 22), QPointF(6, 18.5))
    elif kind == "along":
        p.setPen(dark)
        p.setBrush(QColor(200, 205, 212))
        p.drawChord(QRectF(3, 9, 26, 40), 0, 180 * 16)            # a boiler's curve
        p.setPen(QPen(QColor(235, 120, 30), 1.4, Qt.DashLine))
        p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(5.5, 11.5, 21, 35), 15 * 16, 150 * 16)     # the line over it
        p.setPen(QPen(QColor(90, 60, 30), 0.8))
        p.setBrush(QColor(150, 110, 70))
        import math as _m
        for a in (25, 57, 90, 123, 155):                            # rivets along it
            r = _m.radians(a)
            p.drawEllipse(QPointF(16 + 10.5 * _m.cos(r), 29 - 17.5 * _m.sin(r)), 2.2, 2.2)
    elif kind == "splitter":
        # a block cut in two, the halves pulled apart, the cut line between them
        p.setPen(dark)
        p.setBrush(QColor(225, 120, 40))
        p.drawRect(QRectF(3, 9, 10, 18))
        p.setBrush(QColor(60, 140, 220))
        p.drawRect(QRectF(19, 5, 10, 18))
        p.setPen(QPen(QColor(200, 30, 30), 1.6, Qt.DashLine))
        p.drawLine(QPointF(16, 2), QPointF(16, 30))
    elif kind == "piecesin":
        # coloured pieces dropping into a tray, an arrow bringing them in
        p.setPen(dark)
        p.setBrush(QColor(200, 205, 212))
        p.drawRect(QRectF(3, 22, 26, 7))                            # the tray
        p.setBrush(QColor(230, 90, 70))
        p.drawRect(QRectF(5, 15, 8, 7))
        p.setBrush(QColor(60, 140, 220))
        p.drawRect(QRectF(13, 15, 7, 7))
        p.setBrush(QColor(90, 180, 80))
        p.drawRect(QRectF(20, 12, 7, 10))
        p.setPen(QPen(QColor(235, 120, 30), 2.2))
        p.drawLine(QPointF(16, 2), QPointF(16, 10))                 # the arrow coming in
        p.setBrush(QColor(235, 120, 30))
        p.drawPolygon(QPolygonF([QPointF(11.5, 8), QPointF(20.5, 8), QPointF(16, 13)]))
    elif kind == "again":
        # a round arrow: start the workflow again
        p.setPen(QPen(QColor(46, 125, 50), 3.0))
        p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(6, 6, 20, 20), 60 * 16, 290 * 16)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(46, 125, 50))
        p.drawPolygon(QPolygonF([QPointF(17, 1), QPointF(26, 6), QPointF(17, 12)]))
    elif kind == "openlast":
        # an open folder with a green arrow: open the model you had last
        p.setPen(dark)
        p.setBrush(QColor(222, 178, 82))
        p.drawPolygon(QPolygonF([QPointF(3, 8), QPointF(12, 8), QPointF(14, 11), QPointF(25, 11),
                                 QPointF(25, 27), QPointF(3, 27)]))
        p.setBrush(QColor(245, 205, 110))
        p.drawPolygon(QPolygonF([QPointF(3, 27), QPointF(8, 15), QPointF(30, 15), QPointF(25, 27)]))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(46, 125, 50))
        p.drawPolygon(QPolygonF([QPointF(19, 1), QPointF(28, 6), QPointF(19, 11)]))
        p.setPen(QPen(QColor(46, 125, 50), 3.0))
        p.drawLine(QPointF(12, 6), QPointF(20, 6))
    elif kind == "layers":
        p.setPen(dark)
        for i, col in enumerate(((168, 80, 56), (84, 90, 102), (46, 92, 68))):   # brick, slate, ironwork
            y = 18 - i * 6
            p.setBrush(QColor(*col))
            p.drawPolygon(QPolygonF([QPointF(4, y + 4), QPointF(16, y - 2), QPointF(28, y + 4),
                                     QPointF(16, y + 10)]))
    elif kind == "simple":
        # Simple view: a toolbar with one bright button and the rest faded away
        p.setPen(QPen(QColor(90, 90, 90), 1.4))
        p.setBrush(QColor(240, 240, 235))
        p.drawRoundedRect(QRectF(2, 9, 28, 14), 3, 3)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(200, 200, 200, 150))
        for x in (5.0, 10.5, 21.5):
            p.drawRect(QRectF(x, 13, 4, 6))
        p.setBrush(QColor(128, 24, 40))                      # maroon, like the works plate
        p.drawRoundedRect(QRectF(15, 11, 6.5, 10), 1.5, 1.5)
        p.setBrush(QColor(212, 168, 60))                     # gold dot
        p.drawEllipse(QRectF(16.6, 14.4, 3.4, 3.4))
    elif kind == "make":
        # what do you want to make: a little house with a gold star
        p.setPen(dark)
        p.setBrush(QColor(196, 98, 70))
        p.drawRect(QRectF(6, 15, 16, 13))
        p.setBrush(QColor(128, 24, 40))
        p.drawPolygon(QPolygonF([QPointF(3, 16), QPointF(14, 6), QPointF(25, 16)]))
        p.setBrush(QColor(170, 210, 235))
        p.drawRect(QRectF(9, 18, 4, 4))
        p.setBrush(QColor(90, 60, 40))
        p.drawRect(QRectF(15, 20, 4, 8))
        p.setBrush(QColor(240, 200, 90))
        star = QPolygonF()
        for i in range(10):
            r = 6.5 if i % 2 == 0 else 2.8
            a = math.pi / 2 + i * math.pi / 5
            star.append(QPointF(25 + r * math.cos(a), 8 - r * math.sin(a)))
        p.drawPolygon(star)
    elif kind == "close":
        p.setPen(QPen(QColor(150, 40, 40), 3.0))
        p.drawLine(QPointF(9, 9), QPointF(23, 23))
        p.drawLine(QPointF(23, 9), QPointF(9, 23))
    elif kind == "next":
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(46, 125, 50))
        p.drawPolygon(QPolygonF([QPointF(6, 12), QPointF(17, 12), QPointF(17, 5), QPointF(28, 16),
                                 QPointF(17, 27), QPointF(17, 20), QPointF(6, 20)]))
    elif kind == "eye":
        # an eye: show / hide
        p.setPen(QPen(QColor(50, 50, 50), 1.6))
        p.setBrush(QColor(250, 250, 245))
        eye = QPainterPath()
        eye.moveTo(3, 16)
        eye.quadTo(16, 3, 29, 16)
        eye.quadTo(16, 29, 3, 16)
        eye.closeSubpath()
        p.drawPath(eye)
        p.setBrush(QColor(70, 120, 170))
        p.drawEllipse(QRectF(10.5, 10.5, 11, 11))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(30, 30, 30))
        p.drawEllipse(QRectF(13.5, 13.5, 5, 5))
    elif kind == "bridge":
        # a little viaduct: deck, two arches and their piers
        p.setPen(QPen(QColor(110, 70, 50), 1.0))
        p.setBrush(QColor(196, 120, 86))
        path = QPainterPath()
        path.moveTo(2, 28)
        path.lineTo(2, 10)
        path.lineTo(30, 10)
        path.lineTo(30, 28)
        path.lineTo(26, 28)
        path.lineTo(26, 21)
        path.arcTo(QRectF(18, 15, 8, 12), 0, 180)
        path.lineTo(18, 28)
        path.lineTo(14, 28)
        path.lineTo(14, 21)
        path.arcTo(QRectF(6, 15, 8, 12), 0, 180)
        path.lineTo(6, 28)
        path.closeSubpath()
        p.drawPath(path)
        p.setBrush(QColor(225, 214, 192))
        p.drawRect(QRectF(1, 6, 30, 4))                       # the parapet and coping
        p.setPen(QPen(QColor(240, 225, 200), 1.0))
        for x0 in (6.0, 18.0):
            ring = QPainterPath()
            ring.arcMoveTo(QRectF(x0 - 1.5, 13.5, 11, 15), 180)
            ring.arcTo(QRectF(x0 - 1.5, 13.5, 11, 15), 180, -180)
            p.drawPath(ring)
    elif kind == "figure":
        # a workman in a flat cap and jacket, hands in pockets
        p.setPen(QPen(QColor(60, 40, 30), 1.0))
        p.setBrush(QColor(226, 196, 170))
        p.drawEllipse(QRectF(12.5, 4.5, 7, 7.5))                 # head
        p.setBrush(QColor(92, 84, 74))
        cap = QPainterPath()
        cap.moveTo(12, 7.2)
        cap.cubicTo(12.5, 2.5, 19.5, 2.5, 20.5, 6.5)
        cap.lineTo(22.5, 7.8)
        cap.lineTo(12, 7.8)
        cap.closeSubpath()
        p.drawPath(cap)
        p.setBrush(QColor(70, 78, 96))
        coat = QPainterPath()
        coat.moveTo(10, 13)
        coat.lineTo(22, 13)
        coat.lineTo(24, 22)
        coat.lineTo(8, 22)
        coat.closeSubpath()
        p.drawPath(coat)                                         # jacket
        p.setBrush(QColor(58, 52, 46))
        p.drawRect(QRectF(10.5, 22, 4.5, 8))                     # trouser legs
        p.drawRect(QRectF(17, 22, 4.5, 8))
        p.setBrush(QColor(30, 26, 22))
        p.drawRect(QRectF(9.5, 29, 6, 2))                        # boots
        p.drawRect(QRectF(16.5, 29, 6, 2))
        p.setPen(QPen(QColor(150, 140, 120), 0.8))
        p.drawLine(QPointF(16, 13), QPointF(16, 22))             # the jacket's opening
    elif kind == "clothes":
        # a jacket on a coat hanger
        p.setPen(QPen(QColor(90, 70, 40), 1.4))
        p.setBrush(Qt.NoBrush)
        hook = QPainterPath()
        hook.moveTo(16, 6)
        hook.cubicTo(16, 2.5, 20, 2.5, 20, 4.5)
        p.drawPath(hook)
        p.drawLine(QPointF(16, 6), QPointF(5, 11))                # the hanger
        p.drawLine(QPointF(16, 6), QPointF(27, 11))
        p.setPen(QPen(QColor(50, 44, 38), 1.0))
        p.setBrush(QColor(112, 92, 70))
        jk = QPainterPath()
        jk.moveTo(13, 8)
        jk.lineTo(19, 8)
        jk.lineTo(27, 11)
        jk.lineTo(30, 22)
        jk.lineTo(26.5, 23)
        jk.lineTo(24, 15)
        jk.lineTo(24, 29)
        jk.lineTo(8, 29)
        jk.lineTo(8, 15)
        jk.lineTo(5.5, 23)
        jk.lineTo(2, 22)
        jk.lineTo(5, 11)
        jk.closeSubpath()
        p.drawPath(jk)                                           # the jacket
        p.setPen(QPen(QColor(200, 180, 140), 0.9))
        p.drawLine(QPointF(16, 9), QPointF(16, 29))              # its opening
        p.setBrush(QColor(220, 200, 150))
        for y in (13.0, 18.0, 23.0):
            p.drawEllipse(QPointF(17.6, y), 0.9, 0.9)            # buttons
    elif kind == "trackplan":
        # a point from above: sleepers, the straight road and the turnout road curving off
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(236, 222, 190))
        p.drawRoundedRect(QRectF(1, 3, 30, 26), 3, 3)          # the baseboard
        p.setPen(QPen(QColor(120, 92, 66), 2.0))
        for x in (5.0, 10.0, 15.0, 20.0, 25.0):
            p.drawLine(QPointF(x, 9), QPointF(x, 19 + (x - 5) * 0.35))
        rail = QPen(QColor(55, 55, 60), 1.3)
        p.setPen(rail)
        p.setBrush(Qt.NoBrush)
        p.drawLine(QPointF(2, 11), QPointF(30, 11))
        p.drawLine(QPointF(2, 17), QPointF(30, 17))
        for off in (0.0, 6.0):
            path = QPainterPath(QPointF(8, 11 + off))
            path.quadTo(QPointF(18, 11 + off), QPointF(30, 20 + off))
            p.drawPath(path)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(220, 30, 30))
        p.drawEllipse(QPointF(5, 6), 2.0, 2.0)                  # a signal
    elif kind == "platform":
        # a platform from the end: the brick face, the coping over the track, the white edge and a rail
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(150, 140, 120))
        p.drawRect(QRectF(0, 27, 32, 5))                      # the ground
        p.setBrush(QColor(90, 80, 70))
        p.drawRect(QRectF(1, 24, 9, 3))                       # the track
        p.setBrush(QColor(168, 82, 60))
        p.drawRect(QRectF(12, 15, 18, 12))                    # the platform's brick face
        p.setPen(QPen(QColor(120, 55, 40), 0.7))
        for y in (18.0, 21.0, 24.0):
            p.drawLine(QPointF(12, y), QPointF(30, y))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(110, 110, 112))
        p.drawRect(QRectF(12, 12, 19, 3))                     # the surface
        p.setBrush(QColor(214, 208, 196))
        p.drawRect(QRectF(8, 11, 9, 4))                       # the coping, over the track
        p.setBrush(QColor(250, 250, 245))
        p.drawRect(QRectF(8, 10, 4, 1.4))                     # the white edge line
        p.setPen(QPen(QColor(70, 70, 70), 1.0))
        p.drawLine(QPointF(4, 6), QPointF(4, 11))
        p.setBrush(QColor(40, 90, 160))
        p.drawRect(QRectF(16, 3, 10, 5))                      # a running-in board
        p.drawLine(QPointF(18, 8), QPointF(18, 12))
        p.drawLine(QPointF(24, 8), QPointF(24, 12))
    elif kind == "tunnel":
        # a tunnel mouth in a green bank: the stone face, its brick ring and the dark bore
        p.setPen(QPen(QColor(90, 130, 70), 1.0))
        p.setBrush(QColor(128, 168, 98))
        bank = QPainterPath()
        bank.moveTo(0, 30)
        bank.lineTo(0, 12)
        bank.cubicTo(8, 4, 24, 4, 32, 12)
        bank.lineTo(32, 30)
        bank.closeSubpath()
        p.drawPath(bank)
        p.setPen(QPen(QColor(120, 110, 95), 1.0))
        p.setBrush(QColor(221, 210, 188))
        p.drawRect(QRectF(5, 9, 22, 21))                      # the face wall
        p.setBrush(QColor(236, 230, 216))
        p.drawRect(QRectF(4, 7, 24, 3))                       # the coping
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(176, 98, 70))
        ring = QPainterPath()
        ring.moveTo(8, 30)
        ring.lineTo(8, 20)
        ring.arcTo(QRectF(8, 12, 16, 16), 180, -180)
        ring.lineTo(24, 30)
        ring.closeSubpath()
        p.drawPath(ring)
        p.setBrush(QColor(34, 34, 38))
        bore = QPainterPath()
        bore.moveTo(11, 30)
        bore.lineTo(11, 21)
        bore.arcTo(QRectF(11, 16, 10, 10), 180, -180)
        bore.lineTo(21, 30)
        bore.closeSubpath()
        p.drawPath(bore)
    elif kind == "cardkit":
        # a sheet of paper with a little printed house on it: its glue tab and a dashed fold
        p.setPen(dark)
        p.setBrush(QColor(250, 250, 246))
        sheet = QPainterPath()
        sheet.moveTo(5, 2)
        sheet.lineTo(22, 2)
        sheet.lineTo(28, 8)
        sheet.lineTo(28, 30)
        sheet.lineTo(5, 30)
        sheet.closeSubpath()
        p.drawPath(sheet)
        p.setBrush(QColor(225, 225, 225))
        p.drawPolygon(QPolygonF([QPointF(22, 2), QPointF(22, 8), QPointF(28, 8)]))   # turned-up corner
        p.setBrush(QColor(215, 215, 215))
        p.drawPolygon(QPolygonF([QPointF(9, 25), QPointF(24, 25), QPointF(22, 28), QPointF(11, 28)]))  # tab
        p.setPen(QPen(QColor(110, 50, 35), 1.0))
        p.setBrush(QColor(176, 84, 56))
        p.drawPolygon(QPolygonF([QPointF(9, 25), QPointF(9, 15), QPointF(16.5, 8.5), QPointF(24, 15),
                                 QPointF(24, 25)]))                                   # the house
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 255, 255))
        p.drawRect(QRectF(12, 17, 4, 4))                                              # window to cut out
        p.setPen(QPen(QColor(30, 30, 30), 1.0, Qt.DashLine))
        p.drawLine(QPointF(9, 25), QPointF(24, 25))                                   # the fold
    elif kind == "laser":
        # a laser head beaming down onto a board, cutting out a little house (red cut line)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(204, 173, 128))
        p.drawPolygon(QPolygonF([QPointF(2, 30), QPointF(30, 30), QPointF(26, 21), QPointF(6, 21)]))   # the board
        p.setPen(QPen(QColor(220, 20, 20), 1.3))
        p.setBrush(QColor(224, 196, 150))
        p.drawPolygon(QPolygonF([QPointF(10, 28), QPointF(10, 24), QPointF(15, 21.5), QPointF(20, 24),
                                 QPointF(20, 28)]))                                   # the house being cut
        p.setPen(dark)
        p.setBrush(QColor(70, 74, 82))
        p.drawRect(QRectF(11, 2, 10, 8))                                              # the laser head
        p.setBrush(QColor(40, 42, 48))
        p.drawPolygon(QPolygonF([QPointF(13, 10), QPointF(19, 10), QPointF(17, 13), QPointF(15, 13)]))
        p.setPen(QPen(QColor(255, 60, 40), 1.6))
        p.drawLine(QPointF(16, 13), QPointF(20, 24))                                  # the beam
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 200, 60))
        p.drawEllipse(QPointF(20, 24), 1.8, 1.8)                                      # the spark
    elif kind == "update":
        # a green arrow coming down into a tray, under a blue circling arrow
        p.setPen(QPen(QColor(40, 110, 180), 2.4))
        p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(5, 3, 22, 22), 30 * 16, 300 * 16)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(40, 110, 180))
        p.drawPolygon(QPolygonF([QPointF(25.5, 4), QPointF(27.5, 11.5), QPointF(20.5, 10)]))
        p.setBrush(QColor(60, 160, 70))
        p.drawRect(QRectF(13.5, 7, 5, 9))
        p.drawPolygon(QPolygonF([QPointF(9.5, 15), QPointF(22.5, 15), QPointF(16, 22)]))
        p.setPen(dark)
        p.setBrush(QColor(225, 225, 220))
        p.drawRect(QRectF(5, 25, 22, 4))
    elif kind == "lowrelief":
        # a house front cut off shallow behind its face: gable front, short side, red cut line
        p.setPen(QPen(QColor(90, 40, 28), 1.0))
        p.setBrush(QColor(176, 84, 56))
        p.drawPolygon(QPolygonF([QPointF(3, 29), QPointF(3, 14), QPointF(13, 5), QPointF(23, 14),
                                 QPointF(23, 29)]))                                  # the front, gable end
        p.setBrush(QColor(140, 64, 42))
        p.drawPolygon(QPolygonF([QPointF(23, 29), QPointF(23, 14), QPointF(29, 11), QPointF(29, 26)]))  # short side
        p.setBrush(QColor(95, 95, 105))
        p.drawPolygon(QPolygonF([QPointF(13, 5), QPointF(19, 2), QPointF(29, 11), QPointF(23, 14)]))   # roof
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(235, 240, 245))
        p.drawRect(QRectF(6, 17, 5, 5))
        p.drawRect(QRectF(15, 17, 5, 5))
        p.setBrush(QColor(60, 40, 30))
        p.drawRect(QRectF(10.5, 23, 5, 6))                                          # door
        dp = QPen(QColor(220, 30, 30), 1.6)
        dp.setStyle(Qt.DashLine)
        p.setPen(dp)
        p.drawLine(QPointF(29, 0.5), QPointF(29, 31))                                # the cut
    elif kind == "printstudio":
        # a printer's bed with a piece on it and the nozzle above
        p.setPen(QPen(QColor(60, 60, 66), 1.2))
        p.setBrush(QColor(90, 96, 110))
        p.drawRect(QRectF(3, 25, 26, 4))                                             # the bed
        p.setBrush(QColor(200, 150, 60))
        p.drawRect(QRectF(8, 17, 9, 8))                                              # a piece on it
        p.drawRect(QRectF(19, 20, 6, 5))
        p.setBrush(QColor(120, 128, 140))
        p.drawRect(QRectF(15, 3, 8, 6))                                              # the print head
        p.drawPolygon(QPolygonF([QPointF(17.5, 9), QPointF(20.5, 9), QPointF(19, 13)]))  # its nozzle
        p.setPen(QPen(QColor(60, 60, 66), 1.0))
        p.drawLine(QPointF(2, 6), QPointF(30, 6))                                    # the rail
    elif kind == "ageit":
        # an old house: the roof sagging with slates gone, a crack down the wall, a boarded window
        p.setPen(QPen(QColor(70, 45, 35), 1.0))
        p.setBrush(QColor(176, 96, 70))
        p.drawRect(QRectF(5, 14, 22, 16))                                            # the wall
        p.setBrush(QColor(80, 88, 104))
        p.drawPolygon(QPolygonF([QPointF(2, 15), QPointF(8, 5.5), QPointF(16, 8), QPointF(24, 5.5),
                                 QPointF(30, 15)]))                                  # the roof, sagging
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(200, 190, 175))
        p.drawRect(QRectF(11, 9, 3, 2.5))                                            # slates gone
        p.drawRect(QRectF(19, 11, 3.5, 2.5))
        p.setPen(QPen(QColor(150, 110, 70), 1.6))
        for y in (18.5, 21.5, 24.5):                                                 # boards over a window
            p.drawLine(QPointF(8, y), QPointF(15.5, y + 0.6))
        p.setPen(QPen(QColor(40, 25, 20), 1.0))
        p.drawPolyline(QPolygonF([QPointF(21, 14), QPointF(22.5, 17.5), QPointF(21.3, 20.5),
                                  QPointF(23.2, 24), QPointF(22.4, 27)]))            # the crack
    elif kind == "realwall":
        # a wall of rough stones, carved in
        p.setPen(QPen(QColor(70, 60, 50), 1.0))
        p.setBrush(QColor(95, 85, 72))
        p.drawRect(QRectF(2, 3, 28, 26))
        stones = [(3, 4, 9, 6), (13, 4, 7, 6), (21, 4, 8, 6), (3, 11, 6, 6), (10, 11, 10, 6), (21, 11, 8, 6),
                  (3, 18, 10, 5), (14, 18, 6, 5), (21, 18, 8, 5), (3, 24, 7, 4), (11, 24, 9, 4), (21, 24, 8, 4)]
        shades = [(196, 186, 165), (175, 165, 145), (210, 200, 180), (185, 175, 152)]
        for i, (x, y, w, h) in enumerate(stones):
            p.setBrush(QColor(*shades[i % 4]))
            p.drawRoundedRect(QRectF(x, y, w, h), 1.6, 1.6)
    elif kind == "photo":
        # a photo (white border) of a house from its corner, with a red line lined up on its eaves
        p.setPen(QPen(QColor(90, 90, 90), 1.0))
        p.setBrush(QColor(250, 250, 248))
        p.drawRect(QRectF(1.5, 4.5, 29, 23))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(170, 205, 235))
        p.drawRect(QRectF(4, 7, 24, 18))                                             # sky
        p.setBrush(QColor(120, 170, 90))
        p.drawRect(QRectF(4, 21, 24, 4))                                             # grass
        p.setPen(QPen(QColor(90, 40, 28), 0.8))
        p.setBrush(QColor(196, 112, 80))
        p.drawPolygon(QPolygonF([QPointF(7, 23), QPointF(7, 15), QPointF(16, 16), QPointF(16, 24)]))   # front
        p.setBrush(QColor(160, 88, 62))
        p.drawPolygon(QPolygonF([QPointF(16, 24), QPointF(16, 16), QPointF(20, 11.5), QPointF(25, 15),
                                 QPointF(25, 22)]))                                  # gable side
        p.setBrush(QColor(90, 90, 100))
        p.drawPolygon(QPolygonF([QPointF(7, 15), QPointF(11, 10.5), QPointF(20, 11.5), QPointF(16, 16)]))  # roof
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(235, 240, 245))
        p.drawRect(QRectF(9, 17.5, 2.5, 2.5))
        p.drawRect(QRectF(19, 17, 2.5, 2.5))
        p.setBrush(QColor(60, 40, 30))
        p.drawRect(QRectF(12.5, 19.5, 2.2, 4))
        p.setPen(QPen(QColor(220, 30, 30), 1.4))
        p.drawLine(QPointF(3, 14.3), QPointF(18.5, 16.3))                            # lined up on the eaves
        p.setPen(QPen(QColor(30, 170, 60), 1.4))
        p.drawLine(QPointF(14.5, 16.8), QPointF(29, 13.6))
    p.end()
    return QIcon(pm)


# ---------------------------------------------------------------------------
# Starting a plugin: find the menu entry IngeTrazo made for it and trigger it
# ---------------------------------------------------------------------------
def _clean(text):
    return (text or "").split("\t")[0].replace("&", "").strip().lower()


def _ours(obj):
    """True for anything belonging to this toolbar (its buttons, its right-click menu)."""
    depth = 0
    while obj is not None and depth < 20:
        try:
            if (obj.objectName() or "").startswith(TOOLBAR_NAME):
                return True
            obj = obj.parent()
        except Exception:
            return False
        depth += 1
    return False


def find_plugin_action(win, name, shortcut):
    """The QAction IngeTrazo created for a plugin tool (matched by name, then shortcut)."""
    from PySide6.QtGui import QAction, QKeySequence
    want = QKeySequence(shortcut).toString()
    by_key = None
    acts = list(win.findChildren(QAction))
    # menu entries made without a parent aren't children of the window: walk the menus too

    def walk(actions, depth=0):
        for a in actions:
            acts.append(a)
            m = a.menu() if depth < 6 else None
            if m is not None:
                walk(m.actions(), depth + 1)
    try:
        walk(win.menuBar().actions())
    except Exception:
        pass
    for a in acts:
        if _ours(a):
            continue
        if _clean(a.text()) == name.lower():
            return a
        try:
            if by_key is None and want and a.shortcut().toString() == want:
                by_key = a
        except Exception:
            pass
    return by_key


_TOOLS = {}


def find_tool_class(name):
    """The plugin's Tool class, among every Tool IngeTrazo has loaded (matched by its name)."""
    found = None
    seen = set()
    todo = list(Tool.__subclasses__())
    while todo:
        c = todo.pop()
        if c in seen:
            continue
        seen.add(c)
        todo.extend(c.__subclasses__())
        if str(getattr(c, 'name', '')).strip().lower() == name.lower():
            found = c                    # the newest one wins if a plugin was loaded twice
    return found


def find_viewport(win):
    """IngeTrazo's 3D view: what a plugin tool is started with."""
    for attr in ('viewport', '_viewport', 'view'):
        vp = getattr(win, attr, None)
        if vp is not None and getattr(vp, 'scene', None) is not None:
            return vp
    from PySide6.QtWidgets import QWidget
    for w in win.findChildren(QWidget):
        if getattr(w, 'scene', None) is not None and getattr(w, 'history', None) is not None:
            return w
    return None


def run_plugin(win, name, shortcut):
    """Starts a plugin the way IngeTrazo's Extensions menu does: its tool's on_activate
    with the 3D view. Falls back to the plugin's menu entry."""
    from PySide6.QtWidgets import QMessageBox
    cls = find_tool_class(name)
    vp = find_viewport(win) if cls is not None else None
    if cls is not None and vp is not None:
        tool = _TOOLS.get(cls)           # one copy of each tool, kept between clicks
        for args in ((), (vp,)):
            if tool is not None:
                break
            try:
                tool = cls(*args)
                _TOOLS[cls] = tool
            except TypeError:
                continue
        if tool is not None:
            try:
                tool.on_activate(vp)
                return
            except Exception as e:
                QMessageBox.warning(win, PLUGIN_NAME, "%s could not start:\n%s" % (name, e))
                return
    a = find_plugin_action(win, name, shortcut)
    if a is None or a.menu() is not None:
        QMessageBox.information(win, PLUGIN_NAME,
                                "%s isn't loaded.\n\nCheck that its .py file is in your IngeTrazo "
                                "plugins folder, then restart IngeTrazo." % name)
        return
    a.trigger()


def refresh_buttons(tb):
    """Hides the buttons of plugins that aren't installed or are switched off (.off), so
    only working buttons show. They come back by themselves when the plugin is switched on."""
    win = tb.parent()
    hidden = set(load_settings().get('hidden') or [])
    for act in tb.actions():
        info = getattr(act, '_plugin', None)
        if not info:
            continue
        name, shortcut = info
        found = find_tool_class(name) is not None or find_plugin_action(win, name, shortcut) is not None
        act._missing = not found
        act.setEnabled(True)
        if hasattr(act, '_step'):
            act.setVisible(found)                # a workflow step: always shown if the plugin's there
            continue
        act.setToolTip("%s  (%s)" % (name, shortcut))
        act.setVisible(found and name not in hidden)


# ---------------------------------------------------------------------------
# The toolbar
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


DIVIDER = "|"          # in the saved layout: a divider between groups of buttons

# The plugins sorted by what they're for: the Extensions menu's sub-menus, and the
# ready-made 'one small toolbar for each kind' layout.
GROUPS = [
    ("Walls", ["3D Photo to Building", "3D Brick & Block Studio", "3D Realistic Wall", "3D Age It", "3D Wrap", "3D Wood Planking", "3D Subframe", "3D Floor Plan"]),
    ("Roofs", ["3D Roof Tiles", "3D Corrugated Iron", "3D Chimneys"]),
    ("Doors & windows", ["3D Openings", "3D Period Doors", "3D Period Windows", "3D Shop Fronts"]),
    ("Pipes & gutters", ["3D Gutters & Downpipes", "3D Soil & Waste Pipes", "3D Industrial & Yard"]),
    ("Railway & outside", ["3D Canopies", "3D Fences & Gates", "3D Bridges & Arches", "3D Tunnel Portals", "3D Platforms", "3D Signs & Boards", "3D Farm & Industrial", "3D Furniture & Fittings",
                           "3D Railway Signals", "3D Wagon Loads", "3D Figures", "3D Photo to Clothes", "3D Track Plan", "3D Ladders & Stairs", "3D Lattice & Framework"]),
    ("Shaping tools", ["3D Loft", "3D Blend", "3D Centre Finder", "3D Find & Replace", "3D Place Along Line", "3D Text on Object", "3D Push Pull / Scale", "3D Resegment", "3D Round & Bevel", "3D Bend"]),
    ("Scale & print", ["3D Low Relief", "3D Scale Studio", "3D Print Scaler", "3D Part Splitter", "3D Pieces In", "3D Card Kit", "3D Laser Cut"]),
    ("Notes & set-up", ["3D Show / Hide", "3D Layers & Colours", "3D Timeline", "3D Notepad", "3D Quick Links", "3D Better Icons", "3D Plugins Toolbar", "3D Check for Updates"]),
]
MAIN_ID = "main"

# ready-made workflow toolbars: (plugin, the step's note)
WORKFLOWS = {
    "Make a building": [
        ("3D Floor Plan", "Floor plan"), ("3D Openings", "Openings"), ("3D Brick & Block Studio", "Bricks"),
        ("3D Period Windows", "Windows"), ("3D Period Doors", "Doors"), ("3D Subframe", "Frame"),
        ("3D Roof Tiles", "Roof tiles"), ("3D Chimneys", "Chimneys"), ("3D Gutters & Downpipes", "Gutters"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")],
    "Get it ready to print": [
        ("3D Layers & Colours", "Check parts"), ("3D Scale Studio", "Scale & pieces"),
        ("3D Print Scaler", "Fit the bed")],
}
STEP_SEP = "::"          # a workflow step is saved as 'plugin name::your note'


def split_step(entry):
    name, _sep, note = str(entry).partition(STEP_SEP)
    return RENAMED.get(name, name), note.strip()


def join_step(name, note=""):
    note = (note or "").replace(STEP_SEP, ":").strip()
    return name + (STEP_SEP + note if note else "")


def _new_id(bars):
    used = {b.get('id') for b in bars}
    n = 1
    while "bar%d" % n in used:
        n += 1
    return "bar%d" % n


def current_bars():
    """The saved toolbars: [{'id', 'name', 'items': [plugin names and DIVIDER], 'visible', 'workflow'}].
    The first is always the main one. Every plugin is on at least one ordinary toolbar (it can be on several, once on each); new plugins go
    on the end of the main one. Workflow toolbars are extra: their steps can be any plugin, as often
    as you like ('name::note'). An old single-toolbar layout becomes the main toolbar."""
    st = load_settings()
    known = [p[0] for p in PLUGINS]
    bars = st.get('bars')
    if not isinstance(bars, list) or not bars:
        bars = [{'id': MAIN_ID, 'name': "3D Plugins", 'items': list(st.get('layout') or []),
                 'visible': bool(st.get('visible', True))}]
    out, seen = [], set()
    for b in bars:
        if not isinstance(b, dict):
            continue
        items, here = [], set()
        wf = bool(b.get('workflow')) and b.get('id') != MAIN_ID
        for x in b.get('items') or []:
            if x == DIVIDER:
                if items and items[-1] != DIVIDER:
                    items.append(x)
                continue
            nm, note = split_step(x)
            if nm in SPECIAL and not wf and nm not in seen:
                seen.add(nm)
                items.append(nm)
                continue
            if nm not in known:
                continue
            if wf:
                items.append(join_step(nm, note))
            elif nm not in here:                # (a button can be on more than one toolbar, once on each)
                here.add(nm)
                seen.add(nm)
                items.append(nm)
        while items and items[-1] == DIVIDER:
            items.pop()
        out.append({'id': str(b.get('id') or _new_id(out)), 'name': str(b.get('name') or "Toolbar"),
                    'items': items, 'visible': bool(b.get('visible', True)), 'workflow': wf})
    if not out or out[0]['id'] != MAIN_ID:
        out.insert(0, {'id': MAIN_ID, 'name': "3D Plugins", 'items': [], 'visible': True})
    for name in known:
        if name not in seen:
            out[0]['items'].append(name)
    front = [n for n in (SIMPLE_ITEM, MAKE_ITEM) if n not in seen]
    if front:                                   # first time: at the front of the main toolbar
        main = out[0]['items']
        out[0]['items'] = front + ([DIVIDER] if main and main[0] != DIVIDER else []) + main
    return out


def current_layout():
    """The main toolbar's buttons (kept for anything that still asks for the old single list)."""
    return current_bars()[0]['items']


def save_bars(bars):
    s = load_settings()
    s['bars'] = bars
    s['layout'] = bars[0]['items']           # older copies of this plugin still find their buttons
    save_settings(s)


def grouped_bars():
    """The ready-made layout: a small toolbar for each kind of plugin."""
    known = [p[0] for p in PLUGINS]
    bars, used = [], set()
    for i, (title, names) in enumerate(GROUPS):
        items = [n for n in names if n in known]
        used.update(items)
        if items:
            bars.append({'id': MAIN_ID if not bars else "bar%d" % (i + 1), 'name': title, 'items': items,
                         'visible': True})
    rest = [n for n in known if n not in used]
    if rest:
        bars[0]['items'] += [DIVIDER] + rest
    bars[0]['items'] = [SIMPLE_ITEM, MAKE_ITEM, DIVIDER] + bars[0]['items']
    return bars


def bar_object_name(bar_id):
    return TOOLBAR_NAME if bar_id == MAIN_ID else "%s_%s" % (TOOLBAR_NAME, bar_id)


def all_toolbars(win=None):
    """Every one of these toolbars on the window: [(bar id, QToolBar)]."""
    from PySide6.QtWidgets import QToolBar
    win = win or _main_window()
    if win is None:
        return []
    out = []
    for tb in win.findChildren(QToolBar):
        nm = tb.objectName() or ""
        if nm == TOOLBAR_NAME:
            out.append((MAIN_ID, tb))
        elif nm.startswith(TOOLBAR_NAME + "_bar"):
            out.append((nm[len(TOOLBAR_NAME) + 1:], tb))
    return out


def build_buttons(tb, win, items=None):
    """(Re)makes a toolbar's buttons in the saved order, with dividers."""
    from PySide6.QtGui import QAction
    if items is None:
        bid = getattr(tb, '_bar_id', MAIN_ID)
        items = next((b['items'] for b in current_bars() if b['id'] == bid), [])
    for a in list(tb.actions()):
        tb.removeAction(a)
        if getattr(a, '_plugin', None) or a.isSeparator() or getattr(a, '_wf', False):
            a.deleteLater()
    if getattr(tb, '_workflow', False):
        build_workflow(tb, win, items)
        return
    hidden = set(load_settings().get('hidden') or [])
    info = {p[0]: p for p in PLUGINS}
    for entry in items:
        if entry == DIVIDER:
            sep = tb.addSeparator()
            sep.setObjectName(TOOLBAR_NAME + "_divider")
            continue
        if entry in SPECIAL:                    # Simple view, Make... - wherever you've put them
            if entry not in hidden:
                (add_simple_button if entry == SIMPLE_ITEM else add_make_button)(tb, win)
            continue
        if entry not in info:
            continue
        name, shortcut, label, icon = info[entry]
        act = QAction(make_icon(icon), _amp(label), tb)
        act.setObjectName("%s_%s" % (TOOLBAR_NAME, icon))
        act.setToolTip("%s  (%s)" % (name, shortcut))
        act._plugin = (name, shortcut)
        act.triggered.connect(lambda checked=False, n=name, s=shortcut: run_plugin(win, n, s))
        tb.addAction(act)
        act.setVisible(name not in hidden)
    # (the version number used to sit at the end of the main toolbar; taken off in 3.18 - it's in
    # the title of the Arrange toolbars window instead)


# ---------------------------------------------------------------------------
# Simple view: hide all IngeTrazo's other toolbars, leaving only Eddy's
# ---------------------------------------------------------------------------
# toolbars that count as ours (they stay up in Simple view)
OUR_TOOLBARS = (TOOLBAR_NAME, "ScaleConverterToolbar", "ed3d", "Eddy")
SIMPLE_TIP = ("Simple view: hides all of IngeTrazo's other toolbars, so only your 3D Plugins "
              "toolbars are left. Click again to bring them all back.")


def is_our_toolbar(tb):
    nm = tb.objectName() or ""
    return any(nm.startswith(k) for k in OUR_TOOLBARS) or _ours(tb)


def _bar_key(tb, i):
    return tb.objectName() or tb.windowTitle() or "toolbar%d" % i


def other_toolbars(win):
    """IngeTrazo's own toolbars on the main window (not ours, not inside a plugin window)."""
    from PySide6.QtWidgets import QToolBar
    from PySide6.QtCore import Qt
    out = []
    if win is None:
        return out
    for i, tb in enumerate(win.findChildren(QToolBar)):
        try:
            if is_our_toolbar(tb) or win.toolBarArea(tb) == Qt.NoToolBarArea:
                continue
        except Exception:
            continue
        out.append((_bar_key(tb, i), tb))
    return out


def simple_view_on():
    return bool(load_settings().get('simple_view', False))


def set_simple_view(on, win=None, save=True):
    """On: hides IngeTrazo's other toolbars (noting which were showing). Off: shows them again."""
    win = win or _main_window()
    if win is None:
        return
    s = load_settings()
    if on:
        was = set(s.get('simple_hidden') or [])
        for key, tb in other_toolbars(win):
            if tb.isVisible():
                was.add(key)
                tb.setVisible(False)
        s['simple_hidden'] = sorted(was)
    else:
        keys = set(s.get('simple_hidden') or [])
        for key, tb in other_toolbars(win):
            if key in keys or not keys:
                tb.setVisible(True)
        s['simple_hidden'] = []
    if save:
        s['simple_view'] = bool(on)
    save_settings(s)
    bars = [t for _bid, t in all_toolbars(win)]
    st = _steps_bar(win, make=False)
    if st is not None:
        bars.append(st)
    for t in bars:                              # keep the button's tick in step on every toolbar
        for a in t.actions():
            if getattr(a, '_simple', False):
                a.blockSignals(True)
                a.setChecked(bool(on))
                a.blockSignals(False)


def _show_for_close(win):
    """As IngeTrazo closes: put its toolbars back for a moment, so it doesn't save them hidden.
    If the close is cancelled (say, you pressed Cancel on 'save changes?'), Simple view goes back on."""
    from PySide6.QtCore import QTimer
    keys = set(load_settings().get('simple_hidden') or [])
    for key, tb in other_toolbars(win):
        if key in keys:
            tb.setVisible(True)

    def again():
        try:
            if win.isVisible() and simple_view_on():
                set_simple_view(True, win)
        except Exception:
            pass
    QTimer.singleShot(300, again)


def _hook_close(win):
    from PySide6.QtCore import QObject, QEvent
    if getattr(win, '_eddy_simple_hooked', False):
        return

    class _CloseWatch(QObject):
        def eventFilter(self, obj, ev):
            try:
                if obj is win and ev.type() == QEvent.Close and simple_view_on():
                    _show_for_close(win)
            except Exception:
                pass
            return False
    win._eddy_simple_watch = _CloseWatch(win)
    win.installEventFilter(win._eddy_simple_watch)
    win._eddy_simple_hooked = True


def add_simple_button(tb, win):
    from PySide6.QtGui import QAction
    act = QAction(make_icon("simple"), "Simple view", tb)
    act._wf = True                              # made fresh each time the buttons are rebuilt
    act._simple = True
    act.setObjectName(TOOLBAR_NAME + "_simple")
    act.setCheckable(True)
    act.setChecked(simple_view_on())
    act.setToolTip(SIMPLE_TIP)
    act.toggled.connect(lambda on: set_simple_view(on, win))
    tb.addAction(act)


# ---------------------------------------------------------------------------
# Step toolbar: open a plugin and its pages come up as numbered steps to click through
# ---------------------------------------------------------------------------
STEPS_NAME = TOOLBAR_NAME + "_steps"
# maroon and gold, like the works plate: big round buttons that are easy to see and click
STEPS_BAR_CSS = ("QToolBar#%s { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #8e1d33, "
                 "stop:1 #650e20); border: none; border-top: 2px solid #d4a83c; "
                 "border-bottom: 2px solid #d4a83c; padding: 3px 6px; spacing: 5px; }" % STEPS_NAME)
_PILL = "border-radius: 13px; padding: 3px 10px; font-size: 10pt; "
STEP_CSS = ("QToolButton { color: #fff6e0; background: rgba(255,255,255,0.12); "
            "border: 1px solid rgba(255,255,255,0.35); " + _PILL + "} "
            "QToolButton:hover { background: rgba(255,255,255,0.28); border-color: #f0c85a; }")
HERE_CSS = ("QToolButton { color: #4a0a16; background: #f0c85a; border: 2px solid #fff3c0; "
            + _PILL + "font-weight: bold; }")
SEEN_CSS = ("QToolButton { color: #ffffff; background: #2e7d32; border: 1px solid #a5d6a7; " + _PILL + "} "
            "QToolButton:hover { background: #3d9a42; }")
NEXT_STEP_CSS = ("QToolButton { color: #4a0a16; background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
                 "stop:0 #ffe08a, stop:1 #e0b040); border: 2px solid #fff3c0; " + _PILL +
                 "font-weight: bold; font-size: 10pt; padding: 3px 14px; } "
                 "QToolButton:hover { background: #fff0b0; } "
                 "QToolButton:disabled { color: #b89aa0; background: rgba(255,255,255,0.08); "
                 "border: 1px solid rgba(255,255,255,0.2); }")
SIMPLE_STEP_CSS = ("QToolButton { color: #fff6e0; background: rgba(0,0,0,0.25); "
                   "border: 1px solid #d4a83c; " + _PILL + "} "
                   "QToolButton:hover { background: rgba(0,0,0,0.4); } "
                   "QToolButton:checked { color: #4a0a16; background: #f0c85a; font-weight: bold; }")
TITLE_CSS = "color: #f0c85a; font-weight: bold; font-size: 11pt; padding: 0 8px 0 4px; background: transparent;"
_STEPS = {'dlg': None}


def steps_on():
    return bool(load_settings().get('steps_bar', True))


def plugin_window_name(w):
    """The plugin's name if w is the main window of one of these plugins (with pages), else None."""
    try:
        title = w.windowTitle() or ""
        tabs = getattr(w, 'tabs', None)
        if tabs is None or not hasattr(tabs, 'setCurrentIndex') or tabs.count() < 2:
            return None
    except Exception:
        return None
    for name, _sc, _lab, _ic in PLUGINS:
        if title == name or title.startswith(name + "  (version"):
            return name
    return None


def _steps_bar(win, make=True):
    from PySide6.QtWidgets import QToolBar
    from PySide6.QtCore import Qt, QSize
    tb = win.findChild(QToolBar, STEPS_NAME)
    if tb is None and make:
        win.addToolBarBreak(Qt.TopToolBarArea)
        tb = QToolBar("3D Plugins - Steps", win)
        tb.setObjectName(STEPS_NAME)
        tb.setIconSize(QSize(20, 20))
        tb.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        tb.setStyleSheet(STEPS_BAR_CSS)
        tb.setMinimumHeight(42)
        win.addToolBar(Qt.TopToolBarArea, tb)
        tb.setContextMenuPolicy(Qt.CustomContextMenu)
        tb.customContextMenuRequested.connect(lambda pos, tb=tb: choose_buttons(tb, tb.mapToGlobal(pos)))
    return tb


def _big(w, size=10, bold=False, height=30):
    """Makes a toolbar button big: its own height and font, whatever IngeTrazo's style says."""
    if w is None:
        return
    from PySide6.QtGui import QFont
    f = QFont(w.font())
    f.setPointSize(size)
    f.setBold(bold)
    w.setFont(f)
    w.setMinimumHeight(height)
    w.setMinimumWidth(height)


def _version_label(dark=False):
    from PySide6.QtWidgets import QLabel
    lab = QLabel("v" + VERSION)
    lab.setToolTip("%s, version %s" % (PLUGIN_NAME, VERSION))
    lab.setStyleSheet("color: %s; font-size: 9pt; padding: 0 6px; background: transparent;"
                      % ("#f0c85a" if dark else "#777777"))
    return lab


def _style_steps(tb, dlg):
    try:
        cur = dlg.tabs.currentIndex()
    except Exception:
        return
    seen = getattr(dlg, '_eddy_seen', set())
    seen.add(cur)
    dlg._eddy_seen = seen
    for a in tb.actions():
        k = getattr(a, '_page', None)
        if k is None:
            continue
        a.setText(("\u2713 " if (k in seen and k != cur) else "") + a._label)
        w = tb.widgetForAction(a)
        if w is not None:
            w.setStyleSheet(HERE_CSS if k == cur else (SEEN_CSS if k in seen else STEP_CSS))
            _big(w, 10, k == cur)
    for a in tb.actions():
        if getattr(a, '_next', False):
            last = cur >= dlg.tabs.count() - 1
            a.setEnabled(not last)
            a.setText("All done \u2713" if last else "Next step \u25b6")
            _big(tb.widgetForAction(a), 10, True, 32)


def _go_page(dlg, k):
    try:
        if k == 'next':
            k = min(dlg.tabs.currentIndex() + 1, dlg.tabs.count() - 1)
        dlg.tabs.setCurrentIndex(k)
        dlg.raise_()
        dlg.activateWindow()
    except Exception:
        pass


def show_steps(dlg, win=None):
    """Puts up the step toolbar for this plugin window (any problem goes in IngeTrazo's log)."""
    try:
        _show_steps(dlg, win)
    except Exception:
        import traceback
        print("%s: step toolbar problem:\n%s" % (PLUGIN_NAME, traceback.format_exc()))


def _alive(w):
    try:
        return w is not None and w.isVisible()
    except Exception:                  # the window has been deleted
        return False


def _poll_steps(win):
    """Every half second: is a plugin open? Put its steps up (or take them away)."""
    try:
        if not steps_on():
            return
        from PySide6.QtWidgets import QApplication
        cur = _STEPS['dlg']
        act = QApplication.activeWindow()
        pick = None
        if _alive(act) and plugin_window_name(act):
            pick = act
        elif _alive(cur):
            pick = cur
        else:
            for w in QApplication.topLevelWidgets():
                if _alive(w) and plugin_window_name(w):
                    pick = w
                    break
        tb = _steps_bar(win, make=False)
        if pick is None:
            if cur is not None or (tb is not None and tb.isVisible()):
                _STEPS['dlg'] = None
                if tb is not None:
                    tb.setVisible(False)
            return
        if pick is not cur or tb is None or not tb.isVisible():
            show_steps(pick, win)
    except Exception:
        import traceback
        print("%s: step toolbar check:\n%s" % (PLUGIN_NAME, traceback.format_exc()))


def _show_steps(dlg, win=None):
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QLabel
    win = win or _main_window()
    name = plugin_window_name(dlg)
    if win is None or name is None or not steps_on():
        return
    tb = _steps_bar(win)
    if _STEPS['dlg'] is dlg and tb.isVisible() and tb.actions():
        _style_steps(tb, dlg)
        return
    _STEPS['dlg'] = dlg
    for a in list(tb.actions()):
        tb.removeAction(a)
        a.deleteLater()
    tb.setStyleSheet(STEPS_BAR_CSS)
    # Simple view first: hide IngeTrazo's other toolbars from right here
    sv = QAction(make_icon("simple"), "Simple view", tb)
    sv._simple = True
    sv.setCheckable(True)
    sv.setChecked(simple_view_on())
    sv.setToolTip(SIMPLE_TIP)
    sv.toggled.connect(lambda on: set_simple_view(on, win))
    tb.addAction(sv)
    w = tb.widgetForAction(sv)
    if w is not None:
        w.setStyleSheet(SIMPLE_STEP_CSS)
        _big(w, 9)
    title = QLabel(name.replace("3D ", "", 1) + ":")
    title.setStyleSheet(TITLE_CSS)
    _big(title, 11, True, 30)
    tb.addWidget(title)
    tabs = dlg.tabs
    for k in range(tabs.count()):
        text = (tabs.tabText(k) or "").replace("&&", "&")      # 'Base & top' as written on the page
        a = QAction("", tb)
        a._page = k
        a._label = "%d  %s" % (k + 1, text.replace("&", "&&"))  # && shows one & on a button
        a.setToolTip("Step %d: go to the '%s' page" % (k + 1, text))
        a.triggered.connect(lambda checked=False, d=dlg, k=k: _go_page(d, k))
        tb.addAction(a)
    nxt = QAction("Next step \u25b6", tb)
    nxt._next = True
    nxt.setToolTip("Go on to the next page")
    nxt.triggered.connect(lambda checked=False, d=dlg: _go_page(d, 'next'))
    tb.addAction(nxt)
    w = tb.widgetForAction(nxt)
    if w is not None:
        w.setStyleSheet(NEXT_STEP_CSS)
    if VIDEOS.get(name):                        # this plugin has a video: a button to watch it
        va = QAction("\u25b6  Watch the video", tb)
        va.setToolTip("Opens the %s video on YouTube" % name.replace("3D ", "", 1))
        va.triggered.connect(lambda checked=False, n=name: open_video(n))
        tb.addAction(va)
        w = tb.widgetForAction(va)
        if w is not None:
            w.setStyleSheet(SIMPLE_STEP_CSS)
            _big(w, 9)
    if MORE_VIDEOS.get(name):                   # a longer walk-through as well
        label, _url = MORE_VIDEOS[name]
        va2 = QAction("\u25b6  " + label, tb)
        va2.setToolTip("Opens the longer %s video on YouTube" % name.replace("3D ", "", 1))
        va2.triggered.connect(lambda checked=False, u=_url: _open_url(u))
        tb.addAction(va2)
        w = tb.widgetForAction(va2)
        if w is not None:
            w.setStyleSheet(SIMPLE_STEP_CSS)
            _big(w, 9)
    ver = tb.addWidget(_version_label(dark=True))
    ver._wf = True
    if not getattr(dlg, '_eddy_steps_hooked', False):
        try:
            tabs.currentChanged.connect(lambda _i, d=dlg: _STEPS['dlg'] is d and _style_steps(_steps_bar(win), d))
        except Exception:
            pass
        dlg._eddy_steps_hooked = True
    tb.setVisible(True)
    _style_steps(tb, dlg)


def hide_steps(dlg=None, win=None):
    """Takes the step toolbar away (when its plugin closes), or moves it to another open plugin."""
    from PySide6.QtWidgets import QApplication
    win = win or _main_window()
    if win is None:
        return
    if dlg is not None and _STEPS['dlg'] is not dlg:
        return
    _STEPS['dlg'] = None
    tb = _steps_bar(win, make=False)
    if tb is None:
        return
    for w in QApplication.instance().topLevelWidgets():       # another plugin still open: show its steps
        try:
            if w is not dlg and w.isVisible() and plugin_window_name(w):
                show_steps(w, win)
                return
        except Exception:
            continue
    tb.setVisible(False)


def _hook_steps(win):
    from PySide6.QtCore import QObject, QEvent, QTimer
    from PySide6.QtWidgets import QApplication
    if getattr(win, '_eddy_steps_watch', None) is not None:
        return
    wanted = (QEvent.Show, QEvent.Hide, QEvent.Close, QEvent.WindowActivate)

    class _StepWatch(QObject):
        def eventFilter(self, obj, ev):
            try:
                t = ev.type()
                if t in wanted and obj.isWidgetType() and obj.isWindow() and plugin_window_name(obj):
                    if t in (QEvent.Show, QEvent.WindowActivate):
                        QTimer.singleShot(0, lambda o=obj: o.isVisible() and show_steps(o, win))
                    else:
                        QTimer.singleShot(0, lambda o=obj: (not o.isVisible()) and hide_steps(o, win))
            except Exception:
                pass
            return False
    win._eddy_steps_watch = _StepWatch(win)
    QApplication.instance().installEventFilter(win._eddy_steps_watch)
    # and a check every half second, in case IngeTrazo opens a plugin without the window noticing
    t = QTimer(win)
    t.setObjectName(STEPS_NAME + "_timer")
    t.setInterval(500)
    t.timeout.connect(lambda: _poll_steps(win))
    t.start()
    win._eddy_steps_timer = t
    print("%s %s: step toolbar ready" % (PLUGIN_NAME, VERSION))


def set_steps_on(on, win=None):
    s = load_settings()
    s['steps_bar'] = bool(on)
    save_settings(s)
    win = win or _main_window()
    if win is None:
        return
    if not on:
        _STEPS['dlg'] = None
        tb = _steps_bar(win, make=False)
        if tb is not None:
            tb.setVisible(False)
        return
    from PySide6.QtWidgets import QApplication
    for w in QApplication.instance().topLevelWidgets():
        try:
            if w.isVisible() and plugin_window_name(w):
                show_steps(w, win)
                break
        except Exception:
            continue


# ---------------------------------------------------------------------------
# What do you want to make? - a job's steps across the plugins, one at a time
# ---------------------------------------------------------------------------
PROJECT_NAME = TOOLBAR_NAME + "_project"

# EssexBrick Model Works videos on YouTube: add each plugin's link here as its video comes out
VIDEOS = {
    "Getting started": "https://youtu.be/ho2iT4jlClQ",
    "How to install": "https://youtu.be/UBjF1Qit-mA",
    "How to install one at a time": "https://youtu.be/BX8kHcEyds4",
    "3D Floor Plan": "https://youtu.be/PPgYvw2RL8I",
    "3D Openings": "https://youtu.be/2Y94tA5ecPQ",
    "3D Subframe": "https://youtu.be/HjO3KEXHdlY",
    "3D Period Windows": "https://youtu.be/dLsRhKhNmY8",
    "3D Period Doors": "https://youtu.be/FU5quEtEPTQ",
    "3D Chimneys": "https://youtu.be/ltoIpYbRxhQ",
    "3D Roof Tiles": "https://youtu.be/atuQ2b-Nx6k",
    "3D Brick & Block Studio": "https://youtu.be/acH3uugEmXI",
    "3D Gutters & Downpipes": "https://youtu.be/s0yIkavaSiA",
    "3D Soil & Waste Pipes": "https://youtu.be/eiuQK9xQjDA",
    "3D Layers & Colours": "https://youtu.be/27Vfeo2Jmj4",
    "3D Scale Studio": "https://youtu.be/IrMON6o8TE8",
    "3D Card Kit": "https://youtu.be/1Z8iHbJ2nJU",
    "3D Realistic Wall": "https://youtu.be/0Sd6ZMrLLf4",
    "3D Bridges & Arches": "https://youtu.be/Vz0gVbjloCY",
    "3D Canopies": "https://youtu.be/b-qGTZW5i-I",
    "3D Shop Fronts": "https://youtu.be/s9jfin4tTuo",
    "3D Low Relief": "https://youtu.be/aBd6WWBUhh0",
    "3D Photo to Building": "https://youtu.be/1UZKEkkU5ec",
    "3D Railway Signals": "https://youtu.be/OZCrMCU6j2k",
    "3D Wagon Loads": "https://youtu.be/AE3ChNp1UT4",
    "3D Tunnel Portals": "https://youtu.be/v_Glr4pOvI0",
    "3D Bend": "https://youtu.be/glwVS6FncJI",
    "3D Signs & Boards": "https://youtu.be/8hE_uhhBFTw",
    "3D Text on Object": "https://youtu.be/8hE_uhhBFTw",
    "3D Corrugated Iron": "https://youtu.be/L-bIHP2UCYU",
    "3D Platforms": "https://youtu.be/lLKsUDSlmys",
    "3D Industrial & Yard": "https://youtu.be/aoy_wD0LC3s",
    "3D Furniture & Fittings": "https://youtu.be/A7Dfjqlfkv0",
    "3D Age It": "https://youtu.be/GIQ9x7GTa1U",
    "3D Laser Cut": "https://youtu.be/LE7U5v-xXQs",
    "3D Ladders & Stairs": "https://youtu.be/OD4qxXVD9MI",
    "3D Lattice & Framework": "https://youtu.be/Jr9ZuKizY5Y",
    "3D Track Plan": "https://youtu.be/_nnjmF1_aXQ",
}


# longer walk-through videos: plugin -> (button text, link)
MORE_VIDEOS = {
    "3D Bridges & Arches": ("Every bridge style", "https://youtu.be/9Kh4gZIWa-w"),
}


def open_video(key):
    _open_url(VIDEOS.get(key) or "")


def _open_url(url):
    if not url:
        return
    try:
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtCore import QUrl
        QDesktopServices.openUrl(QUrl(url))
    except Exception as e:
        print("%s: couldn't open the video (%s): %s" % (PLUGIN_NAME, e, url))
# a step can be a choice: [(plugin, what it's called)] - you pick one when you get to it
ROOF_CHOICE = [("3D Roof Tiles", "Roof tiles"), ("3D Corrugated Iron", "Roof sheets")]
WALL_CHOICE = [("3D Brick & Block Studio", "Bricks"), ("3D Realistic Wall", "Realistic wall")]
# (what it's called, [(plugin or a choice, the step's name)]) - the building follows Eddy's build order
PROJECTS = [
    ("Make a building", [
        ("3D Floor Plan", "Floor plan"), ("3D Openings", "Openings"), ("3D Subframe", "Frame"),
        ("3D Period Windows", "Windows"), ("3D Period Doors", "Doors"), ("3D Chimneys", "Chimneys"),
        (ROOF_CHOICE, "Roof"), (WALL_CHOICE, "Walling"),
        ("3D Gutters & Downpipes", "Gutters"), ("3D Soil & Waste Pipes", "Soil pipes"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a building from a photo", [
        ("3D Photo to Building", "From photo"), ("3D Subframe", "Frame"),
        ("3D Period Windows", "Windows"), ("3D Period Doors", "Doors"), ("3D Chimneys", "Chimneys"),
        (ROOF_CHOICE, "Roof"), (WALL_CHOICE, "Walling"),
        ("3D Gutters & Downpipes", "Gutters"), ("3D Soil & Waste Pipes", "Soil pipes"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a low relief building", [
        ("3D Floor Plan", "Floor plan"), ("3D Openings", "Openings"), ("3D Subframe", "Frame"),
        ("3D Period Windows", "Windows"), ("3D Period Doors", "Doors"), ("3D Chimneys", "Chimneys"),
        (ROOF_CHOICE, "Roof"), (WALL_CHOICE, "Walling"),
        ("3D Gutters & Downpipes", "Gutters"), ("3D Soil & Waste Pipes", "Soil pipes"),
        ("3D Layers & Colours", "Colours"), ("3D Low Relief", "Low relief"), ("3D Scale Studio", "Scale & print")]),
    ("Make a shop", [
        ("3D Floor Plan", "Floor plan"), ("3D Openings", "Openings"), ("3D Subframe", "Frame"),
        ("3D Period Windows", "Windows"), ("3D Shop Fronts", "Shop front"), ("3D Period Doors", "Doors"),
        ("3D Chimneys", "Chimneys"), (ROOF_CHOICE, "Roof"), (WALL_CHOICE, "Walling"),
        ("3D Gutters & Downpipes", "Gutters"), ("3D Soil & Waste Pipes", "Soil pipes"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a station building", [
        ("3D Floor Plan", "Floor plan"), ("3D Openings", "Openings"), ("3D Subframe", "Frame"),
        ("3D Period Windows", "Windows"), ("3D Period Doors", "Doors"), ("3D Chimneys", "Chimneys"),
        (ROOF_CHOICE, "Roof"), (WALL_CHOICE, "Walling"), ("3D Canopies", "Canopy"),
        ("3D Gutters & Downpipes", "Gutters"), ("3D Soil & Waste Pipes", "Soil pipes"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a goods shed or engine shed", [
        ("3D Floor Plan", "Floor plan"), ("3D Openings", "Openings"), ("3D Subframe", "Frame"),
        ("3D Period Windows", "Windows"), ("3D Period Doors", "Goods doors"),
        (ROOF_CHOICE, "Roof"), (WALL_CHOICE, "Walling"), ("3D Gutters & Downpipes", "Gutters"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a timber building", [
        ("3D Floor Plan", "Floor plan"), ("3D Openings", "Openings"), ("3D Subframe", "Frame"),
        ("3D Period Windows", "Windows"), ("3D Period Doors", "Doors"), ("3D Wood Planking", "Cladding"),
        (ROOF_CHOICE, "Roof"), ("3D Gutters & Downpipes", "Gutters"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a tin shed", [
        ("3D Floor Plan", "Floor plan"), ("3D Openings", "Openings"), ("3D Subframe", "Frame"),
        ("3D Period Windows", "Windows"), ("3D Period Doors", "Doors"), ("3D Corrugated Iron", "Tin walls"),
        (ROOF_CHOICE, "Roof"), ("3D Gutters & Downpipes", "Gutters"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a farm building", [
        ("3D Farm & Industrial", "Farm building"), ("3D Gutters & Downpipes", "Gutters"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a factory unit", [
        ("3D Farm & Industrial", "Factory unit"), ("3D Gutters & Downpipes", "Gutters"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make industrial & yard items (pipes, valves, boilers, drums, pumps...)", [
        ("3D Industrial & Yard", "Industrial & yard"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make furniture & fittings (chairs, tables, pots, teapots...)", [
        ("3D Furniture & Fittings", "Furniture"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make ladders, stairs & scaffolding", [
        ("3D Ladders & Stairs", "Ladders & stairs"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make lattice steelwork (jibs, towers, girders)", [
        ("3D Lattice & Framework", "Lattice"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make a footbridge", [
        ("3D Ladders & Stairs", "Footbridge"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make a factory chimney", [
        ("3D Chimneys", "Chimney"), ("3D Wrap", "Bricks round it"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a bridge or arches", [
        ("3D Bridges & Arches", "Bridge"), (WALL_CHOICE, "Walling"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Plan the track (layout)", [
        ("3D Track Plan", "Track plan"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make a platform", [
        ("3D Platforms", "Platform"), (WALL_CHOICE, "Walling"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a tunnel portal", [
        ("3D Tunnel Portals", "Portal"), (WALL_CHOICE, "Walling"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Make a canopy or veranda", [
        ("3D Canopies", "Canopy"), (ROOF_CHOICE, "Roof"),
        ("3D Gutters & Downpipes", "Gutters"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make a railway signal", [
        ("3D Railway Signals", "Signal"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make fences and gates", [
        ("3D Fences & Gates", "Fences"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make a riveted part (loco or wagon)", [
        ("3D Loft", "Shape"), ("3D Blend", "Blend the joins"), ("3D Place Along Line", "Rivets"),
        ("3D Find & Replace", "Full rivets"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make a boiler with a dome", [
        ("3D Loft", "Boiler"), ("3D Blend", "Dome & collar"), ("3D Place Along Line", "Rivets & bands"),
        ("3D Layers & Colours", "Colours"), ("3D Scale Studio", "Scale & print")]),
    ("Get a model ready to print", [
        ("3D Layers & Colours", "Check parts"), ("3D Scale Studio", "Scale & pieces"),
        ("3D Print Scaler", "Fit the bed")]),
    ("Make a laser-cut kit", [
        ("3D Layers & Colours", "Check parts"), ("3D Laser Cut", "Laser cut")]),
    ("Make a card kit (print on paper)", [
        ("3D Layers & Colours", "Colours"), ("3D Card Kit", "Card kit")]),
    ("Make a wagon load (with a sheet)", [
        ("3D Wagon Loads", "Load & sheet"), ("3D Layers & Colours", "Colours"),
        ("3D Scale Studio", "Scale & print")]),
    ("Make a figure (person)", [
        ("3D Figures", "Figure"), ("3D Scale Studio", "Scale & print")]),
]
# the Make... menu, sorted into groups (any job not listed here goes under 'More')
PROJECT_GROUPS = [
    ("Buildings", ["Make a building", "Make a building from a photo", "Make a low relief building", "Make a shop", "Make a station building", "Make a goods shed or engine shed",
                   "Make a timber building", "Make a tin shed", "Make a factory chimney"]),
    ("Farm & industrial", ["Make a farm building", "Make a factory unit", "Make industrial & yard items (pipes, valves, boilers, drums, pumps...)"]),
    ("Railway & outside", ["Plan the track (layout)", "Make a bridge or arches", "Make a tunnel portal", "Make a platform", "Make a canopy or veranda", "Make fences and gates",
                           "Make a railway signal", "Make a figure (person)",
                           "Make furniture & fittings (chairs, tables, pots, teapots...)",
                           "Make a footbridge", "Make ladders, stairs & scaffolding",
                           "Make lattice steelwork (jibs, towers, girders)"]),
    ("Locos, wagons & parts", ["Make a riveted part (loco or wagon)", "Make a boiler with a dome",
                               "Make a wagon load (with a sheet)"]),
    ("Print & cut", ["Get a model ready to print", "Make a card kit (print on paper)", "Make a laser-cut kit"]),
]
MAKE_CSS = ("QToolButton { color: #4a0a16; background: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
            "stop:0 #ffe08a, stop:1 #e0b040); border: 2px solid #8e1d33; border-radius: 13px; "
            "padding: 3px 12px; font-weight: bold; } QToolButton:hover { background: #fff0b0; } "
            "QToolButton::menu-indicator { subcontrol-position: right center; right: 6px; }")
SMALL_CSS = ("QToolButton { color: #fff6e0; background: rgba(0,0,0,0.25); border: 1px solid #d4a83c; "
             "border-radius: 12px; padding: 2px 9px; } QToolButton:hover { background: rgba(0,0,0,0.4); }")


def _project():
    """The job you're on: (its name, its steps, the steps done) - or None."""
    st = load_settings()
    pj = st.get('project')
    for name, steps in PROJECTS:
        if name == pj:
            try:
                done = set(int(i) for i in st.get('project_done') or [])
            except Exception:
                done = set()
            known = {p[0] for p in PLUGINS}
            out = []
            for plug, label in steps:
                if isinstance(plug, list):
                    opts = [o for o in plug if o[0] in known]
                    if opts:
                        out.append((opts, label))
                elif plug in known:
                    out.append((plug, label))
            return name, out, done
    return None


def _save_project(name, done=(), cur=None):
    s = load_settings()
    s['project'] = name
    s['project_done'] = sorted(int(i) for i in done)
    s['project_cur'] = cur
    save_settings(s)


def _project_cur():
    """The step you're on (lit up), or None before you've started."""
    try:
        c = load_settings().get('project_cur')
        return None if c is None else int(c)
    except Exception:
        return None


def _fill_make_menu(menu, win):
    """The list of jobs (only those whose plugins are installed), the videos and Put away."""
    steps_of = dict(PROJECTS)

    def missing(name):
        """The plugins the job needs that aren't loaded (a choice step needs just one of its plugins)."""
        out = []
        try:
            for plug, _note in steps_of[name]:
                opts = [p_ for p_, _n in plug] if isinstance(plug, list) else [plug]
                if not any(find_tool_class(o) is not None or find_plugin_action(win, o, "") is not None
                           for o in opts):
                    out.append(opts[0])
        except Exception:
            return []
        return out

    def can_do(name):
        """The job is listed if its first step's plugin is there - a missing later step is named, not hidden."""
        try:
            first = steps_of[name][0][0]
            opts = [p_ for p_, _n in first] if isinstance(first, list) else [first]
            return any(find_tool_class(o) is not None or find_plugin_action(win, o, "") is not None for o in opts)
        except Exception:
            return True
    lacking = {n: missing(n) for n in steps_of}
    steps_of = {n: st for n, st in steps_of.items() if can_do(n)}
    listed = set()
    groups = [(g, [n for n in names if n in steps_of]) for g, names in PROJECT_GROUPS]
    for g, names in PROJECT_GROUPS:
        listed.update(names)
    rest = [n for n, _ in PROJECTS if n not in listed and n in steps_of]
    if rest:
        groups.append(("More", rest))
    for g, names in groups:
        if not names:
            continue
        sub = menu.addMenu(g.replace("&", "&&"))
        for name in names:
            miss = lacking.get(name) or []
            if miss:
                a = sub.addAction("%s   (%d steps - needs %s)" % (name.replace("&", "&&"), len(steps_of[name]), ", ".join(miss)))
                a.setToolTip("Get %s from Extensions > Extensions... (or the plugins folder), then restart "
                             "IngeTrazo. Until then that step is left out." % " and ".join(miss))
            else:
                a = sub.addAction("%s   (%d steps)" % (name.replace("&", "&&"), len(steps_of[name])))
            a.triggered.connect(lambda checked=False, n=name: start_project(n, win))
        try:
            sub.setToolTipsVisible(True)
        except Exception:
            pass
    menu.addSeparator()
    if VIDEOS.get("Getting started"):
        menu.addSeparator()
        vid = menu.addAction("\u25b6  Watch: Getting started (video)")
        vid.triggered.connect(lambda checked=False: open_video("Getting started"))
    if VIDEOS.get("How to install"):
        ins = menu.addAction("\u25b6  Watch: How to install (video)")
        ins.triggered.connect(lambda checked=False: open_video("How to install"))
    if VIDEOS.get("How to install one at a time"):
        one = menu.addAction("\u25b6  Watch: How to install one plugin at a time (video)")
        one.triggered.connect(lambda checked=False: open_video("How to install one at a time"))
    menu.addSeparator()
    off = menu.addAction("Put the steps away")
    off.triggered.connect(lambda checked=False: close_project(win))


def add_make_button(tb, win):
    """The big 'What do you want to make?' button, with the list of jobs."""
    from PySide6.QtWidgets import QToolButton, QMenu
    from PySide6.QtCore import Qt, QSize
    btn = QToolButton(tb)
    btn.setText("Make...")
    btn.setIcon(make_icon("make"))
    btn.setIconSize(tb.iconSize() if tb.iconSize().width() > 0 else QSize(28, 28))
    btn.setToolButtonStyle(tb.toolButtonStyle())
    btn.setAutoRaise(True)
    btn.setToolTip("What do you want to make? Pick a building, a bridge... and a toolbar takes you "
                   "through the plugins for it, one step at a time.")
    btn.setStatusTip("Pick what you want to make - a building, a bridge... - and a toolbar takes you "
                   "through the plugins for it, one step at a time.")
    btn.setPopupMode(QToolButton.InstantPopup)
    menu = QMenu(btn)
    menu.setObjectName(TOOLBAR_NAME + "_makemenu")

    def fill_menu():
        """Worked out each time the menu opens, so plugins loaded after the toolbar still count."""
        menu.clear()
        _fill_make_menu(menu, win)
    menu.aboutToShow.connect(fill_menu)
    fill_menu()
    btn.setMenu(menu)
    tb.toolButtonStyleChanged.connect(btn.setToolButtonStyle)     # labels on/off like the others
    act = tb.addWidget(btn)
    act._wf = True
    act.setObjectName(TOOLBAR_NAME + "_make")


def _project_bar(win, make=True):
    from PySide6.QtWidgets import QToolBar
    from PySide6.QtCore import Qt, QSize
    tb = win.findChild(QToolBar, PROJECT_NAME)
    if tb is None and make:
        win.addToolBarBreak(Qt.TopToolBarArea)
        tb = QToolBar("3D Plugins - What you're making", win)
        tb.setObjectName(PROJECT_NAME)
        tb.setIconSize(QSize(28, 28))
        tb.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        win.addToolBar(Qt.TopToolBarArea, tb)
        tb.setContextMenuPolicy(Qt.CustomContextMenu)
        tb.customContextMenuRequested.connect(lambda pos, tb=tb: choose_buttons(tb, tb.mapToGlobal(pos)))
    return tb


def start_project(name, win=None):
    win = win or _main_window()
    _save_project(name, (), None)
    show_project(win)
    pj = _project()
    if pj and pj[1]:
        project_step(win, 0)                    # straight on to step 1


def close_project(win=None):
    win = win or _main_window()
    _save_project(None, ())
    tb = _project_bar(win, make=False) if win is not None else None
    if tb is not None:
        tb.setVisible(False)


def _close_plugin_windows(except_name=None):
    """Closes the plugin you're in (as you move on to the next step)."""
    from PySide6.QtWidgets import QApplication
    for w in QApplication.instance().topLevelWidgets():
        try:
            nm = plugin_window_name(w) or (w.windowTitle() if w.isVisible() and
                                           any(w.windowTitle() == p[0] for p in PLUGINS) else None)
            if w.isVisible() and nm and nm != except_name:
                w.close()
        except Exception:
            continue


def _choices():
    c = load_settings().get('project_choice')
    return c if isinstance(c, dict) else {}


def _chosen(name, k, opts):
    """The covering you picked for this step before (or None)."""
    pick = _choices().get("%s|%d" % (name, k))
    return pick if pick in [o[0] for o in opts] else None


def _choose(name, k, plugin):
    s = load_settings()
    c = s.get('project_choice') if isinstance(s.get('project_choice'), dict) else {}
    c["%s|%d" % (name, k)] = plugin
    s['project_choice'] = c
    save_settings(s)


def _choice_menu(win, tb, k, opts):
    from PySide6.QtWidgets import QMenu
    menu = QMenu(tb)
    menu.setObjectName(TOOLBAR_NAME + "_choice")
    info = {p[0]: p for p in PLUGINS}
    for plug, label in opts:
        a = menu.addAction(make_icon(info[plug][3]), _amp(label))
        a.triggered.connect(lambda checked=False, plug=plug: project_step(win, k, True, plug))
    return menu


def _pop_choice(win, k):
    """Next step lands on a choice you haven't made yet: show the list under its button."""
    tb = _project_bar(win, make=False)
    if tb is None:
        return False
    for a in tb.actions():
        if getattr(a, '_pstep', None) == k and a.menu() is not None:
            w = tb.widgetForAction(a)
            if w is not None:
                a.menu().popup(w.mapToGlobal(w.rect().bottomLeft()))
                return True
    return False


def project_step(win, k, close_others=False, plugin=None):
    """Opens step k: it's lit up as the one you're on; the step you were on gets its tick."""
    pj = _project()
    if not pj or not (0 <= k < len(pj[1])):
        return
    name, steps, done = pj
    opts = steps[k][0] if isinstance(steps[k][0], list) else None
    if opts is not None:
        if plugin is None:
            plugin = _chosen(name, k, opts)
        if plugin is None:                      # not picked yet: ask which covering
            if not _pop_choice(win, k):
                plugin = opts[0][0]
            else:
                return
        _choose(name, k, plugin)
        pj = _project()
        name, steps, done = pj
    cur = _project_cur()
    if cur is not None and cur != k:
        done.add(cur)
    done.discard(k)
    if opts is None:
        plugin = steps[k][0]
    if close_others:
        _close_plugin_windows(plugin)
    _save_project(name, done, k)
    if opts is not None:
        show_project(win)                       # the button now shows the covering you picked
    else:
        _style_project(win)
    sc = next((p[1] for p in PLUGINS if p[0] == plugin), "")
    run_plugin(win, plugin, sc)


def project_next(win):
    """Ticks the step you're on and opens the next one."""
    pj = _project()
    if not pj:
        return
    name, steps, done = pj
    cur = _project_cur()
    after = [k for k in range(len(steps)) if (cur is None or k > cur) and k not in done]
    nxt = after[0] if after else next((k for k in range(len(steps)) if k not in done and k != cur), None)
    if nxt is None:                             # that was the last one
        if cur is not None:
            done.add(cur)
        _save_project(name, done, None)
        _style_project(win)
        return
    project_step(win, nxt, close_others=True)


def show_project(win=None):
    """Puts up the toolbar for the job you're on (or takes it away if there isn't one)."""
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QLabel
    win = win or _main_window()
    if win is None:
        return
    pj = _project()
    if not pj:
        tb = _project_bar(win, make=False)
        if tb is not None:
            tb.setVisible(False)
        return
    name, steps, done = pj
    tb = _project_bar(win)
    for a in list(tb.actions()):
        tb.removeAction(a)
        a.deleteLater()
    title = QLabel("  %s:  " % name.replace("Make ", "Making ", 1).replace("Get ", "Getting ", 1))
    title.setStyleSheet("font-weight: bold;")
    tb.addWidget(title)
    info = {p[0]: p for p in PLUGINS}
    for k, (plugin, label) in enumerate(steps):
        if isinstance(plugin, list):            # a choice: roof tiles or roof sheets...
            pick = _chosen(name, k, plugin)
            plabel = next((l for p_, l in plugin if p_ == pick), None)
            a = QAction(make_icon(info[pick or plugin[0][0]][3]), "", tb)
            a._pstep = k
            a._label = "%d  %s \u25be" % (k + 1, (plabel or label).replace("&", "&&"))
            a.setToolTip("Step %d: %s - pick %s" % (k + 1, label, " or ".join(l for _p, l in plugin)))
            a.setMenu(_choice_menu(win, tb, k, plugin))
            tb.addAction(a)
            try:
                from PySide6.QtWidgets import QToolButton
                w = tb.widgetForAction(a)
                if w is not None:
                    w.setPopupMode(QToolButton.InstantPopup)
            except Exception:
                pass
            continue
        icon = info[plugin][3]
        a = QAction(make_icon(icon), "", tb)
        a._pstep = k
        a._label = "%d  %s" % (k + 1, label.replace("&", "&&"))
        a.setToolTip("Step %d: %s - opens %s" % (k + 1, label, plugin))
        a.triggered.connect(lambda checked=False, k=k: project_step(win, k, close_others=True))
        tb.addAction(a)
    tb.addSeparator()
    nxt = QAction(make_icon("next"), "Next step", tb)
    nxt._pnext = True
    nxt.setToolTip("Closes the plugin you're in and opens the next step")
    nxt.triggered.connect(lambda checked=False: project_next(win))
    tb.addAction(nxt)
    for icon, text, tip, fn in (
            ("again", "Start again", "Clears the ticks, back to step 1", lambda: start_again(win)),
            ("openlast", "Open last", "Opens the model you last had open", lambda: open_last(win)),
            ("close", "Close", "Puts these steps away (pick again from Make...)", lambda: close_project(win))):
        a = QAction(make_icon(icon), text, tb)
        a.setToolTip(tip)
        a.triggered.connect(lambda checked=False, fn=fn: fn())
        tb.addAction(a)
    tb.setVisible(True)
    _style_project(win)


def start_again(win):
    pj = _project()
    if pj:
        _save_project(pj[0], (), None)
        _style_project(win)


def _style_project(win):
    tb = _project_bar(win, make=False)
    pj = _project()
    if tb is None or not pj:
        return
    _name, steps, done = pj
    cur = _project_cur()
    if cur is None:                             # not started yet: the first one not done is lit
        cur = next((k for k in range(len(steps)) if k not in done), None)
    left = [k for k in range(len(steps)) if k not in done and k != cur]
    for a in tb.actions():
        k = getattr(a, '_pstep', None)
        w = tb.widgetForAction(a)
        if k is not None:
            a.setText(("\u2713 " if k in done else "") + a._label)
            if w is not None:                   # the step you're on lit up, done ones in green
                w.setStyleSheet(NEXT_CSS if k == cur else (DONE_CSS if k in done else ""))
        elif getattr(a, '_pnext', False):
            a.setEnabled(cur is not None)
            a.setText("Finish" if cur is not None and not left else
                      ("All done" if cur is None else "Next step"))


# ---------------------------------------------------------------------------
# Workflow toolbars: numbered steps, the next one lit up, ticks as you go
# ---------------------------------------------------------------------------
NEXT_CSS = ("QToolButton { background-color: #fff3a0; border: 1px solid #c9a227; border-radius: 4px; "
            "font-weight: bold; }")
DONE_CSS = "QToolButton { color: #2e7d32; }"


def wf_done(bid):
    try:
        return set(int(i) for i in (load_settings().get('progress') or {}).get(bid, []))
    except Exception:
        return set()


def wf_set_done(bid, done):
    s = load_settings()
    pr = s.get('progress') if isinstance(s.get('progress'), dict) else {}
    pr[bid] = sorted(int(i) for i in done)
    s['progress'] = pr
    save_settings(s)


def build_workflow(tb, win, items):
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QLabel
    info = {p[0]: p for p in PLUGINS}
    title = QLabel("  %s:  " % tb._bar_name)
    title.setStyleSheet("font-weight: bold;")
    ta = tb.addWidget(title)
    ta._wf = True
    n = 0
    for entry in items:
        if entry == DIVIDER:
            sep = tb.addSeparator()
            sep.setObjectName(TOOLBAR_NAME + "_divider")
            continue
        nm, note = split_step(entry)
        if nm not in info:
            continue
        name, shortcut, label, icon = info[nm]
        n += 1
        act = QAction(make_icon(icon), "", tb)
        act.setObjectName("%s_step%d" % (TOOLBAR_NAME, n))
        act._plugin = (name, shortcut)
        act._step = n - 1
        short = note or label
        act._label = "%d %s" % (n, _amp(short if len(short) <= 16 else short[:15] + "\u2026"))
        act._tip = "Step %d: %s%s  (%s)" % (n, name, (" - " + note) if note else "", shortcut)
        act.triggered.connect(lambda checked=False, n_=name, s_=shortcut, k=n - 1:
                              step_clicked(tb, win, n_, s_, k))
        tb.addAction(act)
    again = QAction(make_icon("again"), "Start again", tb)
    again._wf = True
    again.setObjectName(TOOLBAR_NAME + "_again")
    again.setToolTip("Clears the ticks, back to step 1.")
    again.triggered.connect(lambda checked=False: reset_workflow(tb))
    tb.addAction(again)
    last = QAction(make_icon("openlast"), "Open last", tb)
    last._wf = True
    last.setObjectName(TOOLBAR_NAME + "_openlast")
    last.setToolTip("Opens the model you last had open (the top one in File > Open Recent).")
    last.triggered.connect(lambda checked=False: open_last(win))
    tb.addAction(last)
    style_workflow(tb)


# ---------------------------------------------------------------------------
# Open last: one click for the model you last had open. It uses IngeTrazo's own
# File > Open Recent list (so IngeTrazo still asks about saving the model you're in).
# ---------------------------------------------------------------------------
NOT_A_FILE = ("clear", "empty", "no recent", "none")


MODEL_TYPES = (".igz", ".ige", ".igt")


def _action_path(a):
    """The file an Open Recent entry opens, if it says (its data, else its text)."""
    try:
        d = a.data()
        if isinstance(d, str) and d.strip():
            return d.strip()
    except Exception:
        pass
    return (a.text() or "").split("\t")[0].replace("&", "").strip()


def _recent_menu(win):
    """IngeTrazo's list of recent models. If there's more than one 'recent' list (recent folders, say),
    the one with model files in it."""
    from PySide6.QtWidgets import QMenu
    best, best_n = None, -1
    for m in win.findChildren(QMenu):
        try:
            if "recent" not in _clean(m.title()) or _ours(m):
                continue
            try:
                m.aboutToShow.emit()
            except Exception:
                pass
            n = sum(1 for a in m.actions() if _action_path(a).lower().endswith(MODEL_TYPES)
                    or any(t in _action_path(a).lower() for t in MODEL_TYPES))
            if "folder" in _clean(m.title()) or "dir" in _clean(m.title()):
                n -= 1000
            if n > best_n:
                best, best_n = m, n
        except Exception:
            continue
    return best


def _recent_files(menu):
    """The entries in the Open Recent menu that are files, newest first."""
    try:
        menu.aboutToShow.emit()          # some programs fill the list just before it shows
    except Exception:
        pass
    out = []
    for a in menu.actions():
        try:
            if a.isSeparator() or a.menu() is not None or not a.isEnabled():
                continue
            t = _clean(a.text())
            if not t or any(w in t for w in NOT_A_FILE):
                continue
            out.append(a)
        except Exception:
            continue
    return out


def _open_action(win):
    from PySide6.QtGui import QAction
    for a in win.findChildren(QAction):
        try:
            if _clean(a.text()) in ("open", "open...", "open…", "open file", "open file...") and not _ours(a):
                return a
        except Exception:
            continue
    return None


def open_last(win=None):
    from PySide6.QtWidgets import QMessageBox
    win = win or _main_window()
    if win is None:
        return
    menu = _recent_menu(win)
    files = _recent_files(menu) if menu is not None else []
    if files:
        a = files[0]
        print("%s: Open last - %s" % (PLUGIN_NAME, (a.text() or "").replace("&", "")))
        a.trigger()
        return
    op = _open_action(win)
    if menu is None:
        why = "Couldn't find IngeTrazo's Open Recent list."
    else:
        why = "There's nothing in IngeTrazo's Open Recent list yet - open a model once and this button will work."
    if op is not None:
        QMessageBox.information(win, PLUGIN_NAME, why + "\n\nThe ordinary Open window will come up instead.")
        op.trigger()
    else:
        QMessageBox.information(win, PLUGIN_NAME, why)


# ---------------------------------------------------------------------------
# Start window: when IngeTrazo opens, open the last model, another one, or start new
# ---------------------------------------------------------------------------
def start_popup_on():
    return bool(load_settings().get('start_popup', True))


def set_start_popup(on):
    s = load_settings()
    s['start_popup'] = bool(on)
    save_settings(s)


def _recent_name(a):
    """The model's own name for an Open Recent entry (not its folder)."""
    import re
    for t in (_action_path(a), (a.text() or "").split("\t")[0].replace("&", "").strip()):
        m = re.search(r"([^\\/:]+?)(%s)\b" % "|".join(re.escape(x) for x in MODEL_TYPES), t, re.I)
        if m:
            got = m.group(1).strip()
            if t.lstrip("&")[:1].isdigit() and not ("\\" in t or "/" in t):
                got = re.sub(r"^\d+[.)]?\s+", "", got)      # '1 name' -> 'name'
            return got
    t = (a.text() or "").split("\t")[0].replace("&", "").strip()
    t = re.sub(r"^\d+[.)]?\s+", "", t)                    # '1 name' -> 'name'
    for sep in ("  ", " \u2014 ", " \u2013 ", " - ", " ("):
        if sep in t:
            t = t.split(sep)[0]
            break
    return os.path.splitext(os.path.basename(t.rstrip("\\/")))[0] or t


def start_popup(win=None):
    """A small window when IngeTrazo starts: Open last model, Open another, or Start a new one (the
    empty model IngeTrazo has open already)."""
    from PySide6.QtWidgets import QDialog, QVBoxLayout, QPushButton, QLabel, QCheckBox
    from PySide6.QtCore import Qt
    win = win or _main_window()
    if win is None or getattr(win, '_eddy_start_shown', False):
        return
    win._eddy_start_shown = True
    menu = _recent_menu(win)
    files = _recent_files(menu) if menu is not None else []
    op = _open_action(win)
    dlg = QDialog(win)
    dlg.setWindowTitle("Start")
    lay = QVBoxLayout(dlg)
    lab = QLabel("What would you like to do?")
    f = lab.font()
    f.setPointSize(f.pointSize() + 2)
    f.setBold(True)
    lab.setFont(f)
    lay.addWidget(lab)
    choice = [None]

    def pick(what):
        choice[0] = what
        dlg.accept()
    big = "QPushButton { padding: 8px 14px; text-align: left; font-size: 11pt; }"
    if files:
        b = QPushButton(make_icon("openlast"), "Open last:  %s" % _recent_name(files[0]))
        b.setToolTip((files[0].text() or "").replace("&", ""))
        b.setStyleSheet(big)
        b.setDefault(True)
        b.clicked.connect(lambda: pick('last'))
        lay.addWidget(b)
        for a in files[1:4]:                       # the next few from the recent list
            bb = QPushButton("      %s" % _recent_name(a))
            bb.setToolTip((a.text() or "").replace("&", ""))
            bb.setFlat(True)
            bb.setStyleSheet("QPushButton { text-align: left; padding: 3px 14px; }")
            bb.clicked.connect(lambda _=False, a=a: pick(a))
            lay.addWidget(bb)
    if op is not None:
        b = QPushButton("Open another model...")
        b.setStyleSheet(big)
        b.clicked.connect(lambda: pick('open'))
        lay.addWidget(b)
    b = QPushButton("Start a new model")
    b.setToolTip("Carries on with the empty model IngeTrazo has open.")
    b.setStyleSheet(big)
    b.clicked.connect(lambda: pick('new'))
    lay.addWidget(b)
    cb = QCheckBox("Show this when IngeTrazo starts")
    cb.setToolTip("Untick it to stop this window coming up. It can be put back from the right-click menu on "
                  "the 3D Plugins toolbar.")
    cb.setChecked(True)
    cb.toggled.connect(set_start_popup)
    lay.addWidget(cb)
    dlg.setWindowFlags(dlg.windowFlags() & ~Qt.WindowContextHelpButtonHint)
    dlg.exec()
    what = choice[0]
    if what not in (None, 'new'):
        _close_untitled_later(win)
    try:
        if what == 'last' and files:
            print("%s: Start - open last %s" % (PLUGIN_NAME, _recent_name(files[0])))
            files[0].trigger()
        elif what == 'open' and op is not None:
            op.trigger()
        elif what not in (None, 'new', 'last', 'open'):
            what.trigger()
    except Exception as e:
        print("%s: Start - couldn't open it (%s)" % (PLUGIN_NAME, e))


def _tab_name(t):
    return (t or "").replace("&", "").replace("\u2022", "").replace("*", "").strip().lower()


def _untitled_tab(win):
    """(tab bar, index, holder) of the empty 'Untitled' tab IngeTrazo starts with, when another model is
    open beside it - else None."""
    from PySide6.QtWidgets import QTabBar, QTabWidget
    for bar in win.findChildren(QTabBar):
        try:
            if _ours(bar) or bar.count() < 2:
                continue
            names = [_tab_name(bar.tabText(i)) for i in range(bar.count())]
            hits = [i for i, n in enumerate(names) if n.startswith("untitled")]
            if len(hits) != 1:
                continue
            i = hits[0]
            if bar.currentIndex() == i:                # the model hasn't opened beside it yet
                continue
            holder = bar.parent() if isinstance(bar.parent(), QTabWidget) else None
            if holder is not None and not _tab_is_empty(holder.widget(i)):
                return None                            # something's been drawn in it: leave it
            return bar, i, holder
        except Exception:
            continue
    return None


def _tab_is_empty(page):
    """True unless the tab's model clearly has something in it (when it can't tell, it's the fresh
    one IngeTrazo started with, so it counts as empty)."""
    if page is None:
        return True
    try:
        from PySide6.QtWidgets import QWidget
        for w in [page] + page.findChildren(QWidget):
            sc = getattr(w, 'scene', None)
            if sc is not None and not callable(sc):
                return not list(getattr(sc, 'groups', []) or [])
    except Exception:
        pass
    return True


def _close_untitled_later(win, tries=0):
    """After the Start window opens your model, closes the empty Untitled tab beside it (checks for up to
    15 seconds while the model loads)."""
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QTabBar, QApplication
    if QApplication.activeModalWidget() is not None and tries < 60:      # an Open window is still up
        QTimer.singleShot(500, lambda: _close_untitled_later(win, tries + 1))
        return
    found = _untitled_tab(win)
    if found is None:
        if tries < 30:
            QTimer.singleShot(500, lambda: _close_untitled_later(win, tries + 1))
        return
    bar, i, holder = found
    print("%s: Start - closing the empty Untitled tab" % PLUGIN_NAME)
    QTimer.singleShot(150, lambda: _answer_dont_save(0))   # IngeTrazo asks 'Save changes?': answer Don't Save
    try:
        btn = bar.tabButton(i, QTabBar.RightSide) or bar.tabButton(i, QTabBar.LeftSide)
        if btn is not None:
            btn.click()                                  # just as if you'd clicked its little x
        elif holder is not None:
            holder.tabCloseRequested.emit(i)
        else:
            bar.tabCloseRequested.emit(i)
    except Exception as e:
        print("%s: Start - couldn't close the Untitled tab (%s)" % (PLUGIN_NAME, e))


def _answer_dont_save(tries):
    """Just after the empty Untitled tab is closed: if IngeTrazo asks whether to save it, clicks Don't Save
    (only that one question, and only for about 3 seconds after the tab is closed)."""
    import re
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication, QMessageBox, QAbstractButton, QLabel
    dlg = QApplication.activeModalWidget()
    if dlg is None:
        if tries < 20:
            QTimer.singleShot(150, lambda: _answer_dont_save(tries + 1))
        return
    try:
        words = [dlg.windowTitle()] + [lb.text() for lb in dlg.findChildren(QLabel)]
        if isinstance(dlg, QMessageBox):
            words.append(dlg.text())
        if not re.search(r"save|unsaved|changes", " ".join(words), re.I):
            return                                     # some other question: leave it alone
        pick = None
        if isinstance(dlg, QMessageBox):
            for sb in (QMessageBox.Discard, QMessageBox.No):
                pick = dlg.button(sb)
                if pick is not None:
                    break
        if pick is None:
            for b in dlg.findChildren(QAbstractButton):
                if re.search(r"don.?t\s*save|discard|close without|^\s*no\s*$", b.text().replace("&", ""), re.I):
                    pick = b
                    break
        if pick is not None:
            print("%s: Start - answered Don't Save for the empty Untitled tab" % PLUGIN_NAME)
            pick.click()
    except Exception as e:
        print("%s: Start - couldn't answer the Save question (%s)" % (PLUGIN_NAME, e))


def _start_popup_when_ready(win, tries=0):
    """Waits until IngeTrazo's window is up (and nothing else is asking something) before the Start window."""
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication
    if not start_popup_on() or getattr(win, '_eddy_start_shown', False):
        return
    busy = QApplication.activeModalWidget() is not None
    if (not win.isVisible() or busy) and tries < 40:
        QTimer.singleShot(500, lambda: _start_popup_when_ready(win, tries + 1))
        return
    if win.isVisible():
        start_popup(win)


def style_workflow(tb):
    """Ticks on the steps you've done, and the next step lit up."""
    done = wf_done(tb._bar_id)
    steps = [a for a in tb.actions() if hasattr(a, '_step')]
    nxt = next((a._step for a in steps if a._step not in done), None)
    for a in steps:
        is_done = a._step in done
        a.setText(("\u2713 " if is_done else "") + a._label)
        a.setToolTip(a._tip + ("   - done" if is_done else ("   - next" if a._step == nxt else "")))
        w = tb.widgetForAction(a)
        if w is not None:
            w.setStyleSheet(NEXT_CSS if a._step == nxt else (DONE_CSS if is_done else ""))


def step_clicked(tb, win, name, shortcut, k):
    run_plugin(win, name, shortcut)
    done = wf_done(tb._bar_id)
    done.add(k)
    wf_set_done(tb._bar_id, done)
    style_workflow(tb)


def reset_workflow(tb):
    wf_set_done(tb._bar_id, set())
    style_workflow(tb)


def skip_step(tb):
    done = wf_done(tb._bar_id)
    steps = [a._step for a in tb.actions() if hasattr(a, '_step')]
    nxt = next((k for k in steps if k not in done), None)
    if nxt is not None:
        done.add(nxt)
        wf_set_done(tb._bar_id, done)
        style_workflow(tb)


def _make_bar(win, bar):
    from PySide6.QtWidgets import QToolBar
    from PySide6.QtCore import Qt, QSize
    tb = QToolBar(bar['name'] if bar['id'] == MAIN_ID else "3D Plugins - " + bar['name'], win)
    tb.setObjectName(bar_object_name(bar['id']))
    tb._bar_id = bar['id']
    tb._workflow = bool(bar.get('workflow'))
    tb._bar_name = bar['name']
    tb.setIconSize(QSize(28, 28))
    tb.setToolButtonStyle(Qt.ToolButtonTextUnderIcon if (tb._workflow or load_settings().get('labels', True))
                          else Qt.ToolButtonIconOnly)
    win.addToolBar(Qt.TopToolBarArea, tb)
    tb.setContextMenuPolicy(Qt.CustomContextMenu)
    tb.customContextMenuRequested.connect(lambda pos, tb=tb: choose_buttons(tb, tb.mapToGlobal(pos)))

    def vis_changed(on, bid=bar['id']):
        if getattr(tb, '_quiet', False):
            return
        bars = current_bars()
        for b in bars:
            if b['id'] == bid:
                b['visible'] = bool(on)
        save_bars(bars)
        if bid == MAIN_ID:
            s = load_settings()
            s['visible'] = bool(on)
            save_settings(s)
    tb.visibilityChanged.connect(vis_changed)
    return tb


def sync_toolbars(win=None):
    """Makes the window's toolbars match the saved layout: new ones made, gone ones taken away,
    every one's buttons and name brought up to date."""
    win = win or _main_window()
    if win is None:
        return None
    bars = current_bars()
    have = dict(all_toolbars(win))
    want = {b['id'] for b in bars}
    for bid, tb in have.items():
        if bid not in want:
            tb._quiet = True
            win.removeToolBar(tb)
            tb.deleteLater()
    main = None
    broke = False
    for b in bars:
        tb = have.get(b['id'])
        if tb is None:
            if b['id'] != MAIN_ID and not broke:
                # new small toolbars start on a row of their own (not squeezed beside the others);
                # drag them by their handles to wherever you like
                try:
                    from PySide6.QtCore import Qt
                    win.addToolBarBreak(Qt.TopToolBarArea)
                except Exception:
                    pass
                broke = True
            tb = _make_bar(win, b)
        tb.setWindowTitle(b['name'] if b['id'] == MAIN_ID else "3D Plugins - " + b['name'])
        tb._workflow = bool(b.get('workflow'))
        tb._bar_name = b['name']
        build_buttons(tb, win, b['items'])
        tb._quiet = True
        tb.setVisible(bool(b.get('visible', True)) and bool(b['items']))
        tb._quiet = False
        if b['id'] == MAIN_ID:
            main = tb
    for _bid, tb in all_toolbars(win):
        refresh_buttons(tb)
    return main


_TwoColumnTree_cls = None


def _TwoColumnTree():
    """The Arrange list in two columns side by side. It behaves like one QTreeWidget (toolbar 0, 1,
    2... run down the left column and carry on in the right one) and evens the columns up when
    toolbars are added, deleted or moved."""
    global _TwoColumnTree_cls
    if _TwoColumnTree_cls is None:
        from PySide6.QtWidgets import QWidget, QHBoxLayout, QTreeWidget
        from PySide6.QtCore import QTimer

        class _Sig:
            def __init__(self):
                self.fns = []

            def connect(self, fn):
                self.fns.append(fn)

            def fire(self, *a):
                for fn in list(self.fns):
                    fn(*a)

        class TwoTree(QWidget):
            def __init__(self):
                QWidget.__init__(self)
                h = QHBoxLayout(self)
                h.setContentsMargins(0, 0, 0, 0)
                h.setSpacing(6)
                self.L, self.R = QTreeWidget(), QTreeWidget()
                for t in (self.L, self.R):
                    h.addWidget(t, 1)
                self.cur_tree = self.L
                self.currentItemChanged = _Sig()
                self.itemChanged = _Sig()
                self._busy = False
                self._pending = False
                self.L.currentItemChanged.connect(lambda c, p: self._cur_changed(self.L, c, p))
                self.R.currentItemChanged.connect(lambda c, p: self._cur_changed(self.R, c, p))
                self.L.itemChanged.connect(lambda it, c: self._busy or self.itemChanged.fire(it, c))
                self.R.itemChanged.connect(lambda it, c: self._busy or self.itemChanged.fire(it, c))

            def _cur_changed(self, t, cur, prev):
                if self._busy:
                    return
                if cur is None:
                    if t is self.cur_tree:
                        self.currentItemChanged.fire(None, prev)
                    return
                other = self.R if t is self.L else self.L
                self.cur_tree = t
                if other.currentItem() is not None:
                    other.blockSignals(True)
                    other.setCurrentItem(None)
                    other.clearSelection()
                    other.blockSignals(False)
                self.currentItemChanged.fire(cur, prev)

            # --- one-list view ---
            def topLevelItemCount(self):
                return self.L.topLevelItemCount() + self.R.topLevelItemCount()

            def topLevelItem(self, i):
                n = self.L.topLevelItemCount()
                return self.L.topLevelItem(i) if i < n else self.R.topLevelItem(i - n)

            def indexOfTopLevelItem(self, it):
                i = self.L.indexOfTopLevelItem(it)
                if i >= 0:
                    return i
                j = self.R.indexOfTopLevelItem(it)
                return -1 if j < 0 else self.L.topLevelItemCount() + j

            def addTopLevelItem(self, it):
                self.R.addTopLevelItem(it)
                self._later()

            def insertTopLevelItem(self, i, it):
                n = self.L.topLevelItemCount()
                if i <= n and not (i == n and self.R.topLevelItemCount()):
                    self.L.insertTopLevelItem(i, it)
                else:
                    self.R.insertTopLevelItem(i - n, it)
                self._later()

            def takeTopLevelItem(self, i):
                n = self.L.topLevelItemCount()
                it = self.L.takeTopLevelItem(i) if i < n else self.R.takeTopLevelItem(i - n)
                self._later()
                return it

            def clear(self):
                self.L.clear()
                self.R.clear()

            def currentItem(self):
                return self.cur_tree.currentItem()

            def setCurrentItem(self, it):
                if it is None:
                    self.cur_tree.setCurrentItem(None)
                    return
                t = it.treeWidget()
                if t is None:
                    return
                t.setCurrentItem(it)
                t.scrollToItem(it)

            def blockSignals(self, b):
                self.L.blockSignals(b)
                self.R.blockSignals(b)
                return QWidget.blockSignals(self, b)

            def setHeaderHidden(self, b):
                self.L.setHeaderHidden(b)
                self.R.setHeaderHidden(b)

            def setIconSize(self, sz):
                self.L.setIconSize(sz)
                self.R.setIconSize(sz)

            # --- keep the two columns about the same length ---
            def _later(self):
                if not self._pending:
                    self._pending = True
                    QTimer.singleShot(0, self.balance)

            def balance(self):
                self._pending = False
                tops = [self.topLevelItem(i) for i in range(self.topLevelItemCount())]
                if not tops:
                    return
                rows = [1 + (t.childCount() if t.isExpanded() else 0) for t in tops]
                tot, best, k, run = sum(rows), None, 0, 0
                for i in range(len(tops) + 1):
                    d = abs(run - (tot - run))
                    if best is None or d < best:
                        best, k = d, i
                    if i < len(tops):
                        run += rows[i]
                if k == self.L.topLevelItemCount():
                    return
                cur = self.currentItem()
                self._busy = True
                try:
                    opened = [t.isExpanded() for t in tops]
                    while self.L.topLevelItemCount():
                        self.L.takeTopLevelItem(0)
                    while self.R.topLevelItemCount():
                        self.R.takeTopLevelItem(0)
                    for i, t in enumerate(tops):
                        (self.L if i < k else self.R).addTopLevelItem(t)
                    for t, o in zip(tops, opened):
                        t.setExpanded(o)
                finally:
                    self._busy = False
                if cur is not None and cur.treeWidget() is not None:
                    self.setCurrentItem(cur)

        _TwoColumnTree_cls = TwoTree
    return _TwoColumnTree_cls()


def arrange_buttons(tb=None):
    """Arrange toolbars: every toolbar with its buttons in one list. Move buttons up and down
    (and from one toolbar to the next), tick the ones to show, add dividers, make new small
    toolbars, rename or delete them - or pick the ready-made layout."""
    from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTreeWidget, QTreeWidgetItem,
                                   QPushButton, QLabel, QDialogButtonBox, QComboBox, QInputDialog,
                                   QLineEdit, QMessageBox)
    from PySide6.QtCore import Qt
    win = (tb.parent() if tb is not None else None) or _main_window()
    dlg = QDialog(win)
    dlg.setObjectName(TOOLBAR_NAME + "_arrange")
    dlg.setWindowTitle("Arrange the 3D Plugins toolbars  (version %s)" % VERSION)
    from PySide6.QtWidgets import QGroupBox, QGridLayout
    lay = QVBoxLayout(dlg)
    note = QLabel("<b>1.</b> Pick a button (or a toolbar) in the list.&nbsp;&nbsp; <b>2.</b> Use the boxes on "
                  "the right to move it - or copy it, to have it on more than one toolbar.&nbsp;&nbsp; "
                  "<b>3.</b> Click OK.<br>Untick a button to hide it. Bold lines are toolbars. Hover over "
                  "anything for a note on what it does.")
    note.setWordWrap(True)
    note.setStyleSheet("QLabel { background: #fbf3df; border: 1px solid #d9b765; border-radius: 4px; "
                       "padding: 6px; }")
    lay.addWidget(note)
    row = QHBoxLayout()
    tree = _TwoColumnTree()
    tree.setHeaderHidden(True)
    tree.setMinimumSize(560, 300)
    try:
        from PySide6.QtCore import QSize
        tree.setIconSize(QSize(22, 22))
    except Exception:
        pass
    row.addWidget(tree, 1)
    col = QVBoxLayout()

    def box(title):
        g = QGroupBox(title)
        g.setStyleSheet("QGroupBox { font-weight: bold; border: 1px solid #c9c2b4; border-radius: 5px; "
                        "margin-top: 9px; padding-top: 4px; } QGroupBox::title { subcontrol-origin: margin; "
                        "left: 8px; padding: 0 3px; color: #7a1426; }")
        gl = QGridLayout(g)
        gl.setContentsMargins(8, 10, 8, 8)
        gl.setHorizontalSpacing(6)
        gl.setVerticalSpacing(5)
        col.addWidget(g)
        return g, gl

    # -- the picked button --
    b_up, b_down = QPushButton("\u25b2  Up"), QPushButton("\u25bc  Down")
    cb_to = QComboBox()
    b_to = QPushButton("Move there")
    b_copy = QPushButton("Copy there")
    b_div, b_rem = QPushButton("Add divider"), QPushButton("Remove divider / step")
    b_note = QPushButton("Step note...")
    g_btn, gl = box("The picked button")
    gl.addWidget(b_up, 0, 0)
    gl.addWidget(b_down, 0, 1)
    gl.addWidget(QLabel("To toolbar:"), 1, 0, 1, 2)
    gl.addWidget(cb_to, 2, 0, 1, 2)
    gl.addWidget(b_to, 3, 0)
    gl.addWidget(b_copy, 3, 1)
    gl.addWidget(b_div, 4, 0)
    gl.addWidget(b_rem, 4, 1)
    gl.addWidget(b_note, 5, 0, 1, 2)
    # -- toolbars --
    b_new, b_wf = QPushButton("New toolbar..."), QPushButton("New workflow...")
    b_ren, b_del = QPushButton("Rename..."), QPushButton("Delete")
    b_bar_up, b_bar_down = QPushButton("\u25b2  Toolbar up"), QPushButton("\u25bc  Toolbar down")
    g_bar, gl = box("Toolbars")
    gl.addWidget(b_new, 0, 0)
    gl.addWidget(b_wf, 0, 1)
    gl.addWidget(b_ren, 1, 0)
    gl.addWidget(b_del, 1, 1)
    gl.addWidget(b_bar_up, 2, 0)
    gl.addWidget(b_bar_down, 2, 1)
    # -- ready-made layouts --
    b_one, b_grp = QPushButton("All on one toolbar"), QPushButton("A toolbar for each kind")
    b_ready = []
    cb_ready = QComboBox()
    cb_ready.addItem("All on one toolbar", ('one', None))
    cb_ready.addItem("A toolbar for each kind", ('grp', None))
    for nm_ in WORKFLOWS:
        cb_ready.addItem("Add workflow: " + nm_, ('wf', nm_))
    b_use = QPushButton("Use it")
    g_ready, gl = box("Ready-made")
    gl.addWidget(cb_ready, 0, 0)
    gl.addWidget(b_use, 0, 1)
    gl.setColumnStretch(0, 1)
    # -- your own layout --
    b_save, b_load = QPushButton("Save layout"), QPushButton("Put back saved")
    b_load.setEnabled(os.path.exists(SAVED_FILE))
    g_mine, gl = box("My layout")
    gl.addWidget(b_save, 0, 0)
    gl.addWidget(b_load, 0, 1)
    col.addStretch(1)
    for w_, t_ in [
            (b_up, "Moves the picked button up. Past the top of a toolbar it goes onto the one before."),
            (b_down, "Moves the picked button down. Past the bottom of a toolbar it goes onto the next one."),
            (cb_to, "The toolbar to send the picked button to."),
            (b_to, "Moves the picked button onto the toolbar chosen above."),
            (b_copy, "Puts a copy of the picked button on the toolbar chosen above, so it's on both. On a "
                     "workflow it becomes the next step (the same plugin can be on a workflow more than once)."),
            (b_div, "Puts a divider line after the picked button."),
            (b_rem, "Takes away the picked divider, or the picked step on a workflow."),
            (b_note, "Workflow steps: a few words shown on the step's button, e.g. 'Front windows'."),
            (b_new, "Makes a new small toolbar (Walls, Roofs ...). Then move buttons onto it."),
            (b_wf, "Makes a workflow toolbar: steps to work through in order. On the toolbar the next "
                   "step is lit up and each gets a tick when it's done."),
            (b_ren, "Gives the picked toolbar a new name."),
            (b_del, "Takes the picked toolbar away; its buttons go back onto the main toolbar."),
            (b_bar_up, "Moves the picked toolbar up the list."),
            (b_bar_down, "Moves the picked toolbar down the list."),
            (cb_ready, "Ready-made layouts: every button on one toolbar, a small toolbar for each kind of "
                       "plugin, or one of the ready-made workflows added to your toolbars."),
            (b_use, "Puts the ready-made layout chosen on the left into the list (click OK to keep it)."),
            (b_save, "Saves your toolbars as they are now - their buttons and where they sit - so you can "
                     "put them back if they ever get lost."),
            (b_load, "Puts back the layout you last saved. Click OK to use it.")]:
        w_.setToolTip(t_)
    row.addLayout(col)
    lay.addLayout(row)
    bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    lay.addWidget(bb)
    info = {p[0]: p for p in PLUGINS}
    ROLE = Qt.UserRole

    def bar_title(bid, name, wf):
        return name + ("   (main toolbar)" if bid == MAIN_ID else ("   (workflow - steps in order)" if wf else ""))

    def bar_item(bar):
        wf = bool(bar.get('workflow'))
        top = QTreeWidgetItem([bar_title(bar['id'], bar['name'], wf)])
        top.setData(0, ROLE, ('bar', bar['id'], bar['name'], wf))
        f = top.font(0)
        f.setBold(True)
        top.setFont(0, f)
        top.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
        return top

    def is_wf(top):
        return top is not None and bool(top.data(0, ROLE)[3])

    def button_item(entry, shown=True, wf=False):
        if entry == DIVIDER:
            it = QTreeWidgetItem(["-----------  divider  -----------"])
            it.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
        elif wf:
            nm, _note = split_step(entry)
            it = QTreeWidgetItem([nm])
            it.setIcon(0, make_icon(info[nm][3]))
            it.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)      # steps always show: no tick
        else:
            it = QTreeWidgetItem([entry])
            it.setIcon(0, item_icon(entry))
            it.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
            it.setCheckState(0, Qt.Checked if shown else Qt.Unchecked)
        it.setData(0, ROLE, ('item', entry))
        return it

    def renumber():
        """Workflow steps: '1. 3D Floor Plan - note'."""
        for i in range(tree.topLevelItemCount()):
            top = tree.topLevelItem(i)
            if not is_wf(top):
                continue
            n = 0
            for j in range(top.childCount()):
                it = top.child(j)
                e = it.data(0, ROLE)[1]
                if e == DIVIDER:
                    continue
                n += 1
                nm, note = split_step(e)
                it.setText(0, "%d.  %s%s" % (n, nm, ("   - " + note) if note else ""))

    def as_item(it, wf):
        """The same button for a toolbar of the other sort (a step keeps its note on a workflow)."""
        e = it.data(0, ROLE)[1]
        if e == DIVIDER:
            return button_item(DIVIDER)
        nm, note = split_step(e)
        return button_item(join_step(nm, note) if wf else nm, True, wf)

    def fill(bars, hidden, keep_workflows=False):
        keep = []
        if keep_workflows:
            keep = [b for b in read_tree()[0] if b.get('workflow')]
        tree.clear()
        for b in list(bars) + keep:
            top = bar_item(b)
            tree.addTopLevelItem(top)
            wf = bool(b.get('workflow'))
            for e in b['items']:
                top.addChild(button_item(e, split_step(e)[0] not in hidden, wf))
            top.setExpanded(True)
        renumber()
        fill_targets()

    def read_tree():
        bars_, hidden_ = [], []
        for i in range(tree.topLevelItemCount()):
            top = tree.topLevelItem(i)
            _k, bid, name, wf = top.data(0, ROLE)
            items = []
            for j in range(top.childCount()):
                it = top.child(j)
                e = it.data(0, ROLE)[1]
                if e == DIVIDER and (not items or items[-1] == DIVIDER):
                    continue                     # two dividers together count as one
                items.append(e)
                if not wf and e != DIVIDER and it.checkState(0) != Qt.Checked:
                    hidden_.append(e)
            while items and items[-1] == DIVIDER:
                items.pop()
            bars_.append({'id': bid, 'name': name, 'items': items, 'workflow': bool(wf)})
        return bars_, hidden_

    def fill_targets():
        cb_to.clear()
        for i in range(tree.topLevelItemCount()):
            d = tree.topLevelItem(i).data(0, ROLE)
            cb_to.addItem(d[2], i)

    def picked():
        it = tree.currentItem()
        if it is None:
            return None, None, None
        par = it.parent()
        if par is None:
            return it, None, None
        return it, par, par.indexOfChild(it)

    def move(d):
        it, par, i = picked()
        if par is None:
            return
        n = tree.indexOfTopLevelItem(par)
        if 0 <= i + d < par.childCount():
            par.takeChild(i)
            par.insertChild(i + d, it)
        elif d < 0 and n > 0 and is_wf(tree.topLevelItem(n - 1)) == is_wf(par):
            par.takeChild(i)                       # off the top: onto the end of the toolbar before
            tree.topLevelItem(n - 1).addChild(it)
        elif d > 0 and n < tree.topLevelItemCount() - 1 and is_wf(tree.topLevelItem(n + 1)) == is_wf(par):
            par.takeChild(i)                       # off the bottom: onto the start of the next
            tree.topLevelItem(n + 1).insertChild(0, it)
        else:
            return                                 # (onto or off a workflow: use Copy to toolbar)
        tree.setCurrentItem(it)
        renumber()

    def move_to():
        it, par, i = picked()
        n = cb_to.currentData()
        if par is None or n is None:
            return
        dest = tree.topLevelItem(int(n))
        if dest is par:
            return
        if is_wf(dest) and not is_wf(par):
            return copy_to()                       # onto a workflow, a button is copied, not moved
        if is_wf(par) and not is_wf(dest):
            QMessageBox.information(dlg, PLUGIN_NAME, "That plugin is on your ordinary toolbars already. To "
                                    "take a step off the workflow, use 'Remove divider / step'.")
            return
        nm0 = split_step(it.data(0, ROLE)[1])[0]
        if not is_wf(dest) and nm0 != DIVIDER and any(
                split_step(dest.child(j).data(0, ROLE)[1])[0] == nm0 for j in range(dest.childCount())):
            par.takeChild(i)                       # it's there already: just take it off this one
            tree.setCurrentItem(dest)
            return
        new = as_item(it, is_wf(dest))
        par.takeChild(i)
        dest.addChild(new)
        dest.setExpanded(True)
        tree.setCurrentItem(new)
        renumber()

    def copy_to():
        it, par, i = picked()
        n = cb_to.currentData()
        if par is None or n is None:
            return
        dest = tree.topLevelItem(int(n))
        if it.data(0, ROLE)[1] == DIVIDER:
            return
        if not is_wf(dest):
            nm0 = split_step(it.data(0, ROLE)[1])[0]
            if nm0 in SPECIAL:
                QMessageBox.information(dlg, PLUGIN_NAME, "Simple view and Make... are only on one toolbar - "
                                        "use 'Move there' to move them.")
                return
            if any(split_step(dest.child(j).data(0, ROLE)[1])[0] == nm0 for j in range(dest.childCount())):
                QMessageBox.information(dlg, PLUGIN_NAME, "That button is on that toolbar already.")
                return
            shown = True
            for k in range(tree.topLevelItemCount()):     # same tick as its other copies
                t_ = tree.topLevelItem(k)
                if not is_wf(t_):
                    for j in range(t_.childCount()):
                        if t_.child(j).data(0, ROLE)[1] == nm0:
                            shown = t_.child(j).checkState(0) == Qt.Checked
            new = button_item(nm0, shown, False)
            dest.addChild(new)
            dest.setExpanded(True)
            tree.setCurrentItem(new)
            return
        if it.data(0, ROLE)[1] in SPECIAL:
            QMessageBox.information(dlg, PLUGIN_NAME, "Simple view and Make... can be moved to any ordinary "
                                    "toolbar, but they aren't steps, so they don't go on workflows.")
            return
        new = as_item(it, True)
        if dest is par:
            par.insertChild(i + 1, new)            # the same step again, just after it
        else:
            dest.addChild(new)
        dest.setExpanded(True)
        tree.setCurrentItem(new)
        renumber()

    def step_note():
        it, par, i = picked()
        if par is None or not is_wf(par) or it.data(0, ROLE)[1] == DIVIDER:
            QMessageBox.information(dlg, PLUGIN_NAME, "Pick a step on a workflow toolbar first.")
            return
        nm, note = split_step(it.data(0, ROLE)[1])
        normal = QLineEdit.EchoMode.Normal if hasattr(QLineEdit, 'EchoMode') else QLineEdit.Normal
        res = QInputDialog.getText(dlg, "Step note", "What this step is for (shown on its button, e.g. "
                                   "'Front windows'). Empty = the plugin's own name:", normal, note)
        new, ok = (res[0], res[1]) if isinstance(res, (tuple, list)) else (res, bool(res))
        if ok:
            it.setData(0, ROLE, ('item', join_step(nm, new)))
            renumber()

    def ready_workflow(name):
        ids = [tree.topLevelItem(i).data(0, ROLE)[1] for i in range(tree.topLevelItemCount())]
        bar = {'id': _new_id([{'id': x} for x in ids]), 'name': name, 'workflow': True,
               'items': [join_step(p, nt) for p, nt in WORKFLOWS[name] if p in info]}
        top = bar_item(bar)
        tree.addTopLevelItem(top)
        for e in bar['items']:
            top.addChild(button_item(e, True, True))
        top.setExpanded(True)
        tree.setCurrentItem(top)
        renumber()
        fill_targets()

    def add_div():
        it, par, i = picked()
        if par is None and it is not None:          # a toolbar picked: divider at its end
            it.addChild(button_item(DIVIDER))
            return
        if par is not None:
            d = button_item(DIVIDER)
            par.insertChild(i + 1, d)
            tree.setCurrentItem(d)

    def rem_div():
        it, par, i = picked()
        if par is not None and (it.data(0, ROLE)[1] == DIVIDER or is_wf(par)):
            par.takeChild(i)
            renumber()

    def new_bar(workflow=False):
        normal = QLineEdit.EchoMode.Normal if hasattr(QLineEdit, 'EchoMode') else QLineEdit.Normal
        if workflow:
            res = QInputDialog.getText(dlg, "New workflow toolbar", "A name for the workflow (e.g. Make a "
                                       "signal box). Then copy buttons onto it in the order you'll use "
                                       "them:", normal, "")
        else:
            res = QInputDialog.getText(dlg, "New toolbar", "A name for the new toolbar (e.g. Walls):", normal, "")
        name, ok = (res[0], res[1]) if isinstance(res, (tuple, list)) else (res, bool(res))
        name = (name or "").strip()
        if not ok or not name:
            return
        ids = [tree.topLevelItem(i).data(0, ROLE)[1] for i in range(tree.topLevelItemCount())]
        top = bar_item({'id': _new_id([{'id': x} for x in ids]), 'name': name, 'workflow': workflow})
        tree.addTopLevelItem(top)
        top.setExpanded(True)
        tree.setCurrentItem(top)
        fill_targets()
        cb_to.setCurrentIndex(cb_to.count() - 1)

    def ren_bar():
        it, par, _i = picked()
        top = par or it
        if top is None:
            return
        kind, bid, name, wf = top.data(0, ROLE)
        normal = QLineEdit.EchoMode.Normal if hasattr(QLineEdit, 'EchoMode') else QLineEdit.Normal
        res = QInputDialog.getText(dlg, "Rename toolbar", "New name:", normal, name)
        new, ok = (res[0], res[1]) if isinstance(res, (tuple, list)) else (res, bool(res))
        new = (new or "").strip()
        if ok and new:
            top.setData(0, ROLE, (kind, bid, new, wf))
            top.setText(0, bar_title(bid, new, wf))
            fill_targets()

    def del_bar():
        it, par, _i = picked()
        top = par or it
        if top is None:
            return
        if top.data(0, ROLE)[1] == MAIN_ID:
            QMessageBox.information(dlg, PLUGIN_NAME, "The main toolbar stays - its buttons can be moved to "
                                                      "other toolbars, or hidden.")
            return
        main = tree.topLevelItem(0)
        while top.childCount():
            ch = top.takeChild(0)
            if not is_wf(top):
                e0 = ch.data(0, ROLE)[1]
                elsewhere = e0 != DIVIDER and any(
                    tree.topLevelItem(k) is not top and not is_wf(tree.topLevelItem(k)) and any(
                        tree.topLevelItem(k).child(j).data(0, ROLE)[1] == e0
                        for j in range(tree.topLevelItem(k).childCount()))
                    for k in range(tree.topLevelItemCount()))
                if not elsewhere:
                    main.addChild(ch)             # its buttons go back to the main toolbar
                # (a button that's on another toolbar too just goes from this one)
            # (a workflow's steps are copies: they just go)
        tree.takeTopLevelItem(tree.indexOfTopLevelItem(top))
        fill_targets()

    def move_bar(d):
        it, par, _i = picked()
        top = par or it
        if top is None:
            return
        n = tree.indexOfTopLevelItem(top)
        if n == 0 or not (1 <= n + d < tree.topLevelItemCount()):
            return                                  # the main toolbar stays first
        exp = top.isExpanded()
        tree.takeTopLevelItem(n)
        tree.insertTopLevelItem(n + d, top)
        top.setExpanded(exp)
        tree.setCurrentItem(top)
        fill_targets()

    def sync_ticks(src):
        """A button on more than one toolbar: its tick is the same on each (hidden is by name)."""
        try:
            d = src.data(0, ROLE)
            if not d or d[0] != 'item' or d[1] == DIVIDER or not (src.flags() & Qt.ItemIsUserCheckable):
                return
            st_ = src.checkState(0)
            tree.blockSignals(True)
            for k in range(tree.topLevelItemCount()):
                top = tree.topLevelItem(k)
                if is_wf(top):
                    continue
                for j in range(top.childCount()):
                    c = top.child(j)
                    if c is not src and c.data(0, ROLE)[1] == d[1] and c.checkState(0) != st_:
                        c.setCheckState(0, st_)
            tree.blockSignals(False)
        except Exception:
            tree.blockSignals(False)

    tree.itemChanged.connect(lambda it_, _c=0: sync_ticks(it_))

    def use_ready():
        kind, nm_ = cb_ready.currentData() or (None, None)
        if kind == 'one':
            b_one.click()
        elif kind == 'grp':
            b_grp.click()
        elif kind == 'wf':
            ready_workflow(nm_)

    def update_buttons(*_a):
        it, par, _i = picked()
        on_btn = par is not None
        on_bar = it is not None
        step = on_btn and is_wf(par)
        for w_ in (b_up, b_down, b_to, b_copy, b_div, b_rem):
            w_.setEnabled(on_btn)
        b_div.setEnabled(on_bar)
        b_note.setEnabled(bool(step) and it.data(0, ROLE)[1] != DIVIDER)
        for w_ in (b_ren, b_del, b_bar_up, b_bar_down):
            w_.setEnabled(on_bar)
        g_btn.setTitle(("The picked button:  " + it.text(0).strip()[:28]) if on_btn else
                       "The picked button  (pick one in the list)")
        g_bar.setTitle(("Toolbars  (picked: %s)" % (par or it).data(0, ROLE)[2][:20]) if on_bar else "Toolbars")

    tree.currentItemChanged.connect(update_buttons)
    b_use.clicked.connect(use_ready)
    fill(current_bars(), set(load_settings().get('hidden') or []))
    update_buttons()
    b_up.clicked.connect(lambda: move(-1))
    b_down.clicked.connect(lambda: move(1))
    b_to.clicked.connect(move_to)
    b_copy.clicked.connect(copy_to)
    b_note.clicked.connect(step_note)
    b_wf.clicked.connect(lambda: new_bar(True))
    for b_, nm_ in zip(b_ready, WORKFLOWS):
        b_.clicked.connect(lambda checked=False, nm_=nm_: ready_workflow(nm_))
    b_div.clicked.connect(add_div)
    b_rem.clicked.connect(rem_div)
    b_new.clicked.connect(lambda: new_bar(False))
    b_ren.clicked.connect(ren_bar)
    b_del.clicked.connect(del_bar)
    b_bar_up.clicked.connect(lambda: move_bar(-1))
    b_bar_down.clicked.connect(lambda: move_bar(1))
    b_one.clicked.connect(lambda: fill([{'id': MAIN_ID, 'name': "3D Plugins", 'visible': True,
                                         'items': [SIMPLE_ITEM, MAKE_ITEM, DIVIDER] + [p[0] for p in PLUGINS]}],
                                       set(), keep_workflows=True))
    b_grp.clicked.connect(lambda: fill(grouped_bars(), set(), keep_workflows=True))
    put_back = {'places': None}

    def save_layout():
        bars_, hidden_ = read_tree()
        d = {'version': 2, 'visible': True, 'labels': load_settings().get('labels', True),
             'bars': bars_, 'layout': bars_[0]['items'] if bars_ else [], 'hidden': hidden_}
        try:
            d['places'] = bytes(win.saveState(7).toHex()).decode('ascii')   # where the toolbars sit
        except Exception:
            pass
        try:
            tmp = SAVED_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(d, f)
            os.replace(tmp, SAVED_FILE)
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't save the layout:\n%s" % e)
            return
        b_load.setEnabled(True)
        QMessageBox.information(dlg, PLUGIN_NAME, "Layout saved - the toolbars, their buttons and where "
                                "they sit.\n\nIf it ever gets lost, open Arrange toolbars and click "
                                "Put back saved layout.")

    def load_layout():
        try:
            with open(SAVED_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            bars_ = d.get('bars')
            if not isinstance(bars_, list) or not bars_:
                raise ValueError("no toolbars in it")
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't read the saved layout:\n%s" % e)
            return
        fill(bars_, set(d.get('hidden') or []))
        put_back['places'] = d.get('places')
        QMessageBox.information(dlg, PLUGIN_NAME, "Your saved layout is back in the list. Click OK to use it.")
    b_save.clicked.connect(save_layout)
    b_load.clicked.connect(load_layout)
    bb.accepted.connect(dlg.accept)
    bb.rejected.connect(dlg.reject)
    eddy_window(dlg, PLUGIN_NAME + ' - arrange', EDDY_TIPS, place=True)  # eddy-window
    if dlg.exec() != QDialog.Accepted:
        return
    old = {b['id']: b for b in current_bars()}
    bars, hidden = read_tree()
    for b in bars:
        b['visible'] = old.get(b['id'], {}).get('visible', True)
        if b['workflow'] and old.get(b['id'], {}).get('items') != b['items']:
            wf_set_done(b['id'], set())          # the steps changed: start the workflow again
    if bars[0]['id'] != MAIN_ID:                 # (the main one can't be moved, but be sure)
        bars.sort(key=lambda b: b['id'] != MAIN_ID)
    save_bars(bars)
    s = load_settings()
    s['hidden'] = hidden
    if put_back['places']:
        s['places'] = put_back['places']
    save_settings(s)
    sync_toolbars(win)
    if put_back['places']:
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, lambda: restore_places(win))


def install_toolbar(win=None):
    """Puts up the main toolbar and any small ones you've made (once). Returns the main one."""
    win = win or _main_window()
    if win is None:
        return None
    tb = find_toolbar(win)
    if tb is not None:
        return tb
    st = load_settings()
    if st.get('version') != 2:
        # buttons hidden by the old bug (a click unticked them) all come back once
        st['hidden'] = []
        st['version'] = 2
        save_settings(st)
    tb = sync_toolbars(win)
    # where you left the toolbars: put back, and kept when IngeTrazo closes
    from PySide6.QtCore import QTimer
    QTimer.singleShot(0, lambda: restore_places(win))
    try:
        from PySide6.QtWidgets import QApplication
        if not getattr(win, '_eddy_bars_hooked', False):
            QApplication.instance().aboutToQuit.connect(lambda: keep_places(win))
            win._eddy_bars_hooked = True
    except Exception:
        pass
    # the other plugins may still be loading: check which ones are there a little later
    QTimer.singleShot(3000, lambda: [refresh_buttons(t) for _b, t in all_toolbars(win)])
    # Simple view left on last time: hide IngeTrazo's toolbars again once it has put them up
    try:
        _hook_close(win)
    except Exception:
        pass
    try:
        _hook_steps(win)                    # step toolbar when a plugin opens
        QTimer.singleShot(200, lambda: show_project(win))   # the job you were on, where you'd got to
        QTimer.singleShot(0, lambda: (_steps_bar(win, make=False) is not None
                                      and _STEPS['dlg'] is None and _steps_bar(win, make=False).setVisible(False)))
    except Exception as e:
        print("%s: step toolbar not set up (%s)" % (PLUGIN_NAME, e))
    if simple_view_on():
        for ms in (1500, 4000):
            QTimer.singleShot(ms, lambda: simple_view_on() and set_simple_view(True, win))
    if start_popup_on():
        QTimer.singleShot(2500, lambda: _start_popup_when_ready(win))   # after the plugins have loaded
    return tb


def keep_places(win):
    """Notes where every toolbar is (IngeTrazo puts its own back; these come after it)."""
    try:
        s = load_settings()
        s['places'] = bytes(win.saveState(7).toHex()).decode('ascii')
        save_settings(s)
    except Exception:
        pass


def restore_places(win):
    """Puts the toolbars back where they were left - only when there are small toolbars of
    your own (one toolbar needs nothing: IngeTrazo looks after it)."""
    try:
        if len(current_bars()) < 2:
            return
        hx = load_settings().get('places')
        if hx:
            from PySide6.QtCore import QByteArray
            win.restoreState(QByteArray.fromHex(hx.encode('ascii')), 7)
            for b in current_bars():          # restoring must not show a toolbar you've hidden
                for bid, t in all_toolbars(win):
                    if bid == b['id']:
                        t._quiet = True
                        t.setVisible(bool(b.get('visible', True)) and bool(b['items']))
                        t._quiet = False
    except Exception:
        pass


def set_all_visible(on, win=None):
    bars = current_bars()
    for b in bars:
        b['visible'] = bool(on)
    save_bars(bars)
    for _bid, t in all_toolbars(win):
        t._quiet = True
        t.setVisible(bool(on) and bool(t.actions()))
        t._quiet = False


def show_only_this(tb):
    """Just this one of the 3D Plugins toolbars showing (IngeTrazo's own tools stay as they are).
    'Show all my 3D Plugins toolbars' (or Ctrl+Alt+B twice) brings the rest back."""
    win = tb.parent()
    here = None
    for bid, t in all_toolbars(win):
        if t is tb:
            here = bid
    if here is None:
        return
    bars = current_bars()
    for b in bars:
        b['visible'] = (b['id'] == here)
    save_bars(bars)
    for bid, t in all_toolbars(win):
        t._quiet = True
        t.setVisible(bid == here and bool(t.actions()))
        t._quiet = False


def set_bar_visible(bid, on, win=None):
    """Shows or hides one of the 3D Plugins toolbars (and remembers it)."""
    bars = current_bars()
    for b in bars:
        if b['id'] == bid:
            b['visible'] = bool(on)
    save_bars(bars)
    for b_id, t in all_toolbars(win):
        if b_id == bid:
            t._quiet = True
            t.setVisible(bool(on) and bool(t.actions()))
            t._quiet = False


def _apply_hidden(tb, hidden):
    """Shows or hides every plugin button on all the 3D Plugins toolbars to match 'hidden'."""
    for _b, t in all_toolbars(tb.parent() if tb is not None else None):
        if getattr(t, '_workflow', False):
            continue                                  # workflow steps always show
        for act in t.actions():
            info = getattr(act, '_plugin', None)
            if info:
                act.setVisible(info[0] not in hidden and not getattr(act, '_missing', False))


def add_button_here(tb):
    """Pick buttons from a list and they move straight onto this toolbar (off the one they were on)."""
    from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QListWidget, QListWidgetItem,
                                   QDialogButtonBox, QAbstractItemView, QMessageBox)
    from PySide6.QtCore import Qt
    win = (tb.parent() if tb is not None else None) or _main_window()
    here = getattr(tb, '_bar_id', MAIN_ID)
    bars = current_bars()
    me = next((b for b in bars if b['id'] == here), None)
    if me is None or me.get('workflow'):
        return
    full = {p[0]: p for p in PLUGINS}
    where = {}
    for b in bars:
        if b.get('workflow'):
            continue
        for e in b['items']:
            if e in full:
                where[e] = b
    choices = [n for n in (p[0] for p in PLUGINS) if n in where and where[n]['id'] != here]
    if not choices:
        QMessageBox.information(win, "Add a button here", "Every button is on this toolbar already.")
        return
    dlg = QDialog(win)
    dlg.setWindowTitle("Add a button to '%s'" % me['name'])
    lay = QVBoxLayout(dlg)
    note = QLabel("Click the buttons you want on this toolbar (each one lights up - click again to drop it), "
                  "then OK. They move here from the toolbar they're on now.")
    note.setWordWrap(True)
    lay.addWidget(note)
    lst = QListWidget()
    lst.setMinimumSize(340, 380)
    lst.setSelectionMode(QAbstractItemView.MultiSelection)
    for n in choices:
        p = full[n]
        it = QListWidgetItem(make_icon(p[3]), "%s   (now on: %s)" % (n, where[n]['name']))
        it.setData(Qt.UserRole, n)
        lst.addItem(it)
    lay.addWidget(lst)
    bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    bb.accepted.connect(dlg.accept)
    bb.rejected.connect(dlg.reject)
    lay.addWidget(bb)
    if not dlg.exec():
        return
    pick = [lst.item(i).data(Qt.UserRole) for i in range(lst.count()) if lst.item(i).isSelected()]
    if not pick:
        return
    try:
        for b in bars:
            if not b.get('workflow') and b['id'] != here:
                b['items'] = [e for e in b['items'] if e not in pick]
                while b['items'] and b['items'][0] == DIVIDER:
                    b['items'].pop(0)
                while b['items'] and b['items'][-1] == DIVIDER:
                    b['items'].pop()
        me['items'] = me['items'] + pick
        save_bars(bars)
        st = load_settings()
        st['hidden'] = [h for h in (st.get('hidden') or []) if h not in pick]     # and make sure they show
        save_settings(st)
        sync_toolbars(win)
    except Exception as e:
        import traceback
        traceback.print_exc()
        QMessageBox.warning(win, "Add a button here", "Couldn't move the buttons:\n%s" % e)


QUICK_NAME = "EddyQuickToolbar"          # not one of the arranged toolbars: never saved in the layout


def quick_toolbar(tb):
    """A little extra toolbar with just the buttons you pick - for now. Your arranged toolbars aren't
    touched; close it with its X (it's gone next time IngeTrazo starts anyway)."""
    from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QListWidget, QListWidgetItem,
                                   QDialogButtonBox, QToolBar)
    from PySide6.QtGui import QAction
    from PySide6.QtCore import Qt
    win = (tb.parent() if tb is not None else None) or _main_window()
    acts, seen = [], set()
    for _b, t in all_toolbars(win):
        if getattr(t, '_workflow', False):
            continue
        for act in t.actions():
            info = getattr(act, '_plugin', None)
            if info and not getattr(act, '_missing', False) and info[0] not in seen:
                seen.add(info[0])
                acts.append((info[0], act))
    full = {p[0]: p for p in PLUGINS}
    dlg = QDialog(win)
    dlg.setWindowTitle("Quick toolbar")
    lay = QVBoxLayout(dlg)
    note = QLabel("Click the buttons you want (each one lights up - click again to drop it), then OK. "
                  "They go on a little toolbar of their own, for now. Your arranged toolbars aren't changed. "
                  "Close the quick toolbar with its X when you're done.")
    note.setWordWrap(True)
    lay.addWidget(note)
    from PySide6.QtWidgets import QAbstractItemView, QMessageBox
    lst = QListWidget()
    lst.setMinimumSize(320, 380)
    lst.setSelectionMode(QAbstractItemView.MultiSelection)
    for name, act in acts:
        p = full.get(name)
        label = ("%s  (%s)" % (p[2], name)) if p else name
        it = QListWidgetItem(make_icon(p[3]) if p else act.icon(), label)
        it.setData(Qt.UserRole, name)
        it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
        lst.addItem(it)
    lay.addWidget(lst)
    bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    bb.accepted.connect(dlg.accept)
    bb.rejected.connect(dlg.reject)
    lay.addWidget(bb)
    if not dlg.exec():
        return
    keep = [lst.item(i).data(Qt.UserRole) for i in range(lst.count()) if lst.item(i).isSelected()]
    if not keep:
        QMessageBox.information(win, "Quick toolbar", "No buttons were picked - click the names so they light "
                                "up, then OK.")
        return
    try:
        _make_quick(win, keep, acts, full)
    except Exception as e:
        import traceback
        traceback.print_exc()
        QMessageBox.warning(win, "Quick toolbar", "Couldn't make the quick toolbar:\n%s" % e)


def _make_quick(win, keep, acts, full):
    from PySide6.QtWidgets import QToolBar
    from PySide6.QtGui import QAction
    from PySide6.QtCore import Qt
    old = win.findChild(QToolBar, QUICK_NAME)
    if old is not None:
        win.removeToolBar(old)
        old.deleteLater()
    q = QToolBar("Quick toolbar", win)
    q.setObjectName(QUICK_NAME)
    q.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
    by_name = dict(acts)
    for name in keep:
        src = by_name.get(name)
        if src is None:
            continue
        p = full.get(name)
        a = QAction(make_icon(p[3]) if p else src.icon(), _amp(p[2] if p else name), q)
        a.setToolTip(src.toolTip() or name)
        a.triggered.connect(lambda _c=False, src=src: src.trigger())
        q.addAction(a)
    q.addSeparator()
    x = QAction("✕", q)
    x.setToolTip("Close the quick toolbar")

    def close_it():
        win.removeToolBar(q)
        q.deleteLater()
    x.triggered.connect(close_it)
    q.addAction(x)
    win.addToolBar(Qt.TopToolBarArea, q)
    q.show()


def back_to_usual(tb):
    s = load_settings()
    usual = s.get('hidden_usual')
    if usual is None:
        return
    s['hidden'] = list(usual)
    s['hidden_usual'] = None
    save_settings(s)
    _apply_hidden(tb, set(usual))


def choose_buttons(tb, where=None):
    """Right-click on a toolbar: tick its buttons, labels on/off, arrange all the toolbars."""
    from PySide6.QtWidgets import QMenu
    from PySide6.QtGui import QCursor
    from PySide6.QtCore import Qt, QTimer
    menu = QMenu(tb)
    menu.setObjectName(TOOLBAR_NAME + "_menu")
    wf = getattr(tb, '_workflow', False)
    if wf:
        menu.addSection("Workflow: " + getattr(tb, '_bar_name', ''))
        again = menu.addAction("Start again (clear the ticks)")
        again.triggered.connect(lambda: reset_workflow(tb))
        skip = menu.addAction("Skip the next step (tick it)")
        skip.triggered.connect(lambda: skip_step(tb))
    else:
        menu.addSection("Buttons on this toolbar")
    for act in ([] if wf else tb.actions()):
        info = getattr(act, '_plugin', None)
        if not info or getattr(act, '_missing', False):
            continue
        item = menu.addAction(act.icon(), _amp(info[0]))
        item.setCheckable(True)
        item.setChecked(act.isVisible())

        def toggled(on, act=act, name=info[0]):
            act.setVisible(on)
            s = load_settings()
            hid = set(s.get('hidden') or [])
            if on:
                hid.discard(name)
            else:
                hid.add(name)
            s['hidden'] = sorted(hid)
            save_settings(s)
        item.toggled.connect(toggled)
    menu.addSeparator()
    show_all = menu.addAction("Show all buttons")
    labels = menu.addAction("Show labels under the icons")
    labels.setCheckable(True)
    labels.setChecked(tb.toolButtonStyle() != Qt.ToolButtonIconOnly)

    def all_on():
        s = load_settings()
        s['hidden'] = []
        save_settings(s)
        for _b, t in all_toolbars(tb.parent()):
            for act in t.actions():
                if getattr(act, '_plugin', None):
                    act.setVisible(not getattr(act, '_missing', False))

    def set_labels(on):
        for _b, t in all_toolbars(tb.parent()):
            if not getattr(t, '_workflow', False):     # workflow steps always show their numbers
                t.setToolButtonStyle(Qt.ToolButtonTextUnderIcon if on else Qt.ToolButtonIconOnly)
        s = load_settings()
        s['labels'] = bool(on)
        save_settings(s)
    show_all.triggered.connect(all_on)
    labels.toggled.connect(set_labels)
    if not wf:
        add_here = menu.addAction("Add a button here...")
        add_here.triggered.connect(lambda: QTimer.singleShot(0, lambda: add_button_here(tb)))
    quick = menu.addAction("Quick toolbar... (just a few buttons, for now)")
    quick.triggered.connect(lambda: QTimer.singleShot(0, lambda: quick_toolbar(tb)))
    if load_settings().get('hidden_usual') is not None:          # left over from 3.39 / 3.40
        usual = menu.addAction("Back to my usual buttons")
        usual.triggered.connect(lambda: back_to_usual(tb))
    menu.addSeparator()
    arrange = menu.addAction("Arrange toolbars... (move buttons, small toolbars, workflows)")
    arrange.triggered.connect(lambda: QTimer.singleShot(0, lambda: arrange_buttons(tb)))
    menu.addSeparator()
    simple = menu.addAction("Simple view (hide IngeTrazo's other toolbars)")
    simple.setCheckable(True)
    simple.setChecked(simple_view_on())
    simple.toggled.connect(lambda on: set_simple_view(on, tb.parent()))
    steps = menu.addAction("Step toolbar when a plugin opens (its pages, 1, 2, 3...)")
    steps.setCheckable(True)
    steps.setChecked(steps_on())
    steps.toggled.connect(lambda on: set_steps_on(on, tb.parent()))
    startw = menu.addAction("Start window when IngeTrazo opens (open last, open, new)")
    startw.setCheckable(True)
    startw.setChecked(start_popup_on())
    startw.toggled.connect(set_start_popup)
    menu.addSeparator()
    show_all = menu.addAction("Show all my 3D Plugins toolbars (Ctrl+Alt+B twice does the same)")
    show_all.triggered.connect(lambda: set_all_visible(True, tb.parent()))
    which = menu.addMenu("Which toolbars show")
    shown = {bid: t.isVisible() for bid, t in all_toolbars(tb.parent())}
    for b in current_bars():
        if b['id'] not in shown:
            continue
        a = which.addAction(_amp(str(b.get('name') or "Toolbar")))
        a.setCheckable(True)
        a.setChecked(bool(shown[b['id']]))
        a.toggled.connect(lambda on, bid=b['id']: set_bar_visible(bid, on, tb.parent()))
    only = menu.addAction("Show only this toolbar (hide my others)")
    only.triggered.connect(lambda: show_only_this(tb))
    hide = menu.addAction("Hide this toolbar")
    hide.triggered.connect(lambda: tb.setVisible(False))
    hide_all = menu.addAction("Hide all the 3D Plugins toolbars (Ctrl+Alt+B brings them back)")
    hide_all.triggered.connect(lambda: set_all_visible(False, tb.parent()))
    menu.exec(where or QCursor.pos())
    menu.deleteLater()            # don't leave it lying about once it's closed


def _install_when_ready(tries=0):
    """IngeTrazo loads plugins before its window is up, so wait for the window."""
    try:
        from PySide6.QtCore import QTimer
        win = _main_window()
        if win is None or not win.isVisible():
            if tries < 240:
                QTimer.singleShot(500, lambda: _install_when_ready(tries + 1))
            return
        install_toolbar(win)
        _hook_steps(win)                    # (does nothing if it's already set up)
    except Exception as e:
        print("%s: could not add the toolbar (%s). Press Ctrl+Alt+B to try again." % (PLUGIN_NAME, e))


# --- Extensions menu (begin) ---
# ---------------------------------------------------------------------------
# Extensions menu: all of Eddy's plugins together under "3D Plugins by Eddy"
# ---------------------------------------------------------------------------
EDDY_MENU_TITLE = "3D Plugins by Eddy"
EDDY_STEMS = ("period_windows", "brick_block_studio", "gutters_downpipes", "soil_waste_pipes",
              "loft", "print_scaler", "part_splitter", "scale_converter", "roof_tiles", "notepad", "quick_links", "wood_planking",
              "period_doors", "fences_gates", "wrap", "chimneys", "corrugated_iron",
              "station_canopies", "centre_finder", "timeline", "find_replace", "place_along",
              "pieces_in", "blend", "subframe", "floor_plan", "openings", "plugins_toolbar",
              "update_checker", "realistic_wall", "shop_fronts", "photo_to_building")
EDDY_EXTRA_NAMES = ()


def _eddy_menu_key(a):
    return _clean(a.text()).replace("3d ", "", 1)


def _eddy_leaf_actions(sub):
    """Every plugin entry in the submenu, including those already in its kind sub-menus."""
    out = []
    kinds = set(id(m) for m in (getattr(sub, '_eddy_kinds', None) or {}).values())
    for a in sub.actions():
        if a.isSeparator():
            continue
        m = a.menu()
        if m is not None and id(m) in kinds:
            out += [x for x in m.actions() if not x.isSeparator()]
        elif m is None:
            out.append(a)
    return out


def _fill_eddy_groups(sub, acts):
    """'3D Plugins by Eddy' > Walls, Roofs, Doors & windows ... each with its plugins in A-Z order;
    a plugin not in any kind goes under 'More'."""
    from PySide6.QtWidgets import QMenu
    kinds = getattr(sub, '_eddy_kinds', None)
    if kinds is None:
        kinds = sub._eddy_kinds = {}
    for a in list(sub.actions()):
        sub.removeAction(a)
    by = {}
    for title, names in GROUPS:
        for n in names:
            by[_clean(n)] = title
    sorted_in = {}
    for a in acts:
        sorted_in.setdefault(by.get(_clean(a.text()), "More"), []).append(a)
    for title in [g[0] for g in GROUPS] + ["More"]:
        lst = sorted_in.get(title)
        if not lst:
            continue
        m = kinds.get(title)
        if m is None:
            m = kinds[title] = QMenu(title, sub)
            m.setObjectName("EddyPluginsMenu_" + title)
            m.setToolTipsVisible(True)
        for x in list(m.actions()):
            m.removeAction(x)
        for a in sorted(lst, key=_eddy_menu_key):
            m.addAction(a)
            try:
                if a.statusTip():
                    a.setToolTip(a.statusTip())     # the pop-up note says what the plugin does
            except Exception:
                pass
        sub.addMenu(m)


def group_eddy_menu(win=None):
    """Moves every one of the 3D plugins' entries in the Extensions menu into one
    submenu, '3D Plugins by Eddy'. Safe to run again: it only moves new entries."""
    from PySide6.QtWidgets import QMenu
    win = win or _main_window()
    if win is None:
        return 0
    menu = getattr(win, "_ext_menu", None)
    if menu is None:
        try:
            for a in win.menuBar().actions():
                if a.menu() is not None and _clean(a.text()) == "extensions":
                    menu = a.menu()
                    break
        except Exception:
            menu = None
    if menu is None:
        return 0
    names = {_clean(n) for n in [p[0] for p in PLUGINS] + [PLUGIN_NAME] + list(EDDY_EXTRA_NAMES)}
    owners = win.__dict__.get("_ext_action_owner", {}) or {}
    sub = None
    for a in menu.actions():
        if a.menu() is not None and _clean(a.text()) == _clean(EDDY_MENU_TITLE):
            sub = a.menu()
            break
    found = []

    def scan(m, depth):
        for a in list(m.actions()):
            if a.menu() is not None:
                if a.menu() is not sub and depth < 3:
                    scan(a.menu(), depth + 1)
                continue
            if a.isSeparator():
                continue
            stem = owners.get(a)
            if _clean(a.text()) in names or (stem is not None and (
                    stem in EDDY_STEMS or str(stem).lower().startswith("ed3d_") or str(stem) == "3D_Eddys")):
                found.append((m, a))
    scan(menu, 0)
    if not found:
        return 0
    if sub is None:
        sub = QMenu(EDDY_MENU_TITLE, menu)
        sub.setObjectName("EddyPluginsMenu")
        sub.setToolTipsVisible(True)
        first = None
        for m, a in found:
            if m is menu:
                first = a
                break
        if first is None:
            first = getattr(win, "_ext_anchor", None)
        if first is not None:
            menu.insertMenu(first, sub)
        else:
            menu.addMenu(sub)
    left = set()
    for m, a in found:
        m.removeAction(a)
        if m is not menu:
            left.add(m)
    # tidy: the plugins sorted into sub-menus by kind (Walls, Roofs, Doors & windows ...)
    acts = _eddy_leaf_actions(sub) + [a for _, a in found]
    seen, uniq = set(), []
    for a in acts:
        if id(a) not in seen:
            seen.add(id(a))
            uniq.append(a)
    _fill_eddy_groups(sub, uniq)
    # a category submenu that's now empty is hidden
    for m in left:
        try:
            if not [a for a in m.actions() if not a.isSeparator()]:
                m.menuAction().setVisible(False)
        except Exception:
            pass
    if not getattr(menu, "_eddy_hooked", False):
        try:
            menu.aboutToShow.connect(lambda: group_eddy_menu(win))
            menu._eddy_hooked = True
        except Exception:
            pass
    return len(found)


def _group_menu_when_ready(tries=0):
    """The plugins' menu entries are added a moment after the window opens: keep
    looking for a while, then the menu tidies itself each time it's opened."""
    try:
        from PySide6.QtCore import QTimer
        win = _main_window()
        if win is not None and win.isVisible():
            group_eddy_menu(win)
        if tries < 40:
            QTimer.singleShot(1500, lambda: _group_menu_when_ready(tries + 1))
    except Exception as e:
        print("%s: could not tidy the Extensions menu (%s)." % (PLUGIN_NAME, e))
# --- Extensions menu (end) ---


try:
    _install_when_ready()
except Exception:
    pass
try:  # eddy-window
    _group_menu_when_ready()  # eddy-window
except Exception:  # eddy-window
    pass  # eddy-window


# ---------------------------------------------------------------------------
# Tool: Ctrl+Alt+B shows or hides the toolbar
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

EDDY_TIPS = {'OK': 'Keeps the new layout of the toolbars.',
 'Move to toolbar': 'Sends the picked button to the toolbar chosen above.',
 'New toolbar...': 'Makes a new small toolbar (Walls, Roofs ...). Then move buttons onto it.',
 'Rename toolbar...': 'Gives the picked toolbar a new name.',
 'Delete toolbar': 'Takes the picked toolbar away; its buttons go back onto the main toolbar.',
 'Toolbar up': 'Moves the picked toolbar up the list.',
 'Toolbar down': 'Moves the picked toolbar down the list.',
 'Save layout': 'Saves your toolbars as they are now - their buttons and where they sit - so you can '
                'put them back if they ever get lost.',
 'Put back saved layout': 'Puts back the layout you last saved with Save layout. Click OK to use it.',
 'All on one toolbar': 'Every button on the main toolbar again, in the first order.',
 'A toolbar for each kind': 'Ready-made: a small toolbar each for walls, roofs, doors and windows, pipes, '
                            'railway and outside, shaping tools, scale and print, notes.',
 'Move up': 'Moves the picked button up the list (left along the toolbar).',
 'Move down': 'Moves the picked button down the list (right along the toolbar).',
 'Add divider': 'Puts a divider line on the toolbar after the picked button.',
 'Remove divider': 'Takes away the picked divider.',
 'Copy to toolbar': 'Copies the picked button onto the workflow toolbar chosen above, as a new step. '
                    'The same plugin can be a step as often as you like.',
 'Step note...': 'A note for the picked workflow step, shown on its button (e.g. Front windows).',
 'New workflow toolbar...': 'Makes a workflow toolbar: steps to work through in order. Copy buttons onto it.',
 'Remove divider / step': 'Takes away the picked divider, or the picked step of a workflow.',
 'Workflow: Make a building': 'Ready-made workflow: floor plan, bricks, windows, doors, frame, roof tiles, '
                              'chimneys, gutters, colours, scale and print. Change it as you like.',
 'Workflow: Get it ready to print': 'Ready-made workflow: check the parts, scale and pieces, fit the bed.',
 'Cancel': 'Leaves the buttons as they were.'}
EDDY_TIPS_END = None


class PluginsToolbarTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+B"
    description = ("Shows or hides the 3D Plugins toolbars: a button for each plugin, on one toolbar or on "
                   "small toolbars of your own (right-click a toolbar to arrange them).")

    def on_activate(self, viewport):
        win = None
        try:
            win = viewport.window()
        except Exception:
            pass
        tb = find_toolbar(win) or find_toolbar()
        if tb is None:
            install_toolbar(win)
            set_all_visible(True, win)
            return
        bars = all_toolbars(win)
        on = not any(t.isVisible() for _b, t in bars)
        set_all_visible(on, win)
        if on:
            for _b, t in bars:
                refresh_buttons(t)

    def on_deactivate(self, viewport):
        pass


def run(viewport=None):
    """Console entry point: run() adds the toolbar, or shows it."""
    tb = find_toolbar() or install_toolbar()
    if tb is not None:
        tb.setVisible(True)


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


# Other plugins look for this one as "ed3d_plugins_toolbar". IngeTrazo loads a plugin installed from its
# Extensions window under its catalogue name instead, so it's also put under that name here.
try:
    import sys as _ed3d_sys
    if __name__ != "ed3d_plugins_toolbar" and _ed3d_sys.modules.get(__name__) is not None:
        _ed3d_sys.modules.setdefault("ed3d_plugins_toolbar", _ed3d_sys.modules[__name__])
except Exception:
    pass
