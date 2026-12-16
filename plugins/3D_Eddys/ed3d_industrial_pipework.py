# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Industrial & Yard for IngeTrazo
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
3D Industrial & Yard - steel pipe runs, valves, boilers, plant and yard clutter for IngeTrazo, ready to print
UK (BS 10 Table E - the steam era), USA (ASME B16.5 Class 150) or Europe (EN 1092-1 PN16 - modern
UK too): the right flanges, bolt counts and pipe sizes for each, and the colour codes for what the
pipe carries (BS 1710, ASME A13.1, DIN 2403).

  Pipe run   Mark the run (or select lines you've drawn) and the pipe is built along it: bends at
             the corners (long or short radius, mitred, or flanged), flanged, welded or screwed
             joints at each pipe length, valves, pressure gauges, end flanges, blind flanges or
             caps, lagging with cladding bands, colour bands, and supports - stands, a pipe rack,
             hangers, wall brackets or concrete sleepers - down to the ground. Lines that meet make
             tees. The whole run is one smooth piece (no overlapping faces in the pipe itself), and
             everything goes into one group that prints as one piece.
  Parts      Gate, globe, ball, butterfly, check and safety valves, Y-strainer, steam trap, sight
             glass, expansion bellows, reducer, tee, flange joint, pressure gauge, pump and motor,
             vertical and Lancashire / Cornish boilers, air receiver, horizontal tank and gas holder.
  Yard       Oil drums (plain, on a cradle with a tap, with a hand pump), jerry can, oil feeder can, oil jug,
             petrol pumps (1930s with its globe, and modern), gas bottles and a fire bucket stand.
             The Parts page shows them all as pictures: click one to see it in the Preview.

Sizes are real-world mm - everything is built full size and Scale Studio takes it down to your model
scale. Ctrl+Alt+Shift+I.

Version 1.0: the first version.
"""

import os
import json
import math
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QDoubleSpinBox, QComboBox, QCheckBox,
    QPushButton, QLabel, QMessageBox, QWidget, QInputDialog, QSpinBox, QTabWidget, QLineEdit
)

PLUGIN_NAME = "3D Industrial & Yard"
VERSION = "2.6"           # 2.6: tidied a note in the code for the IngeTrazo catalogue (works the same); 2.5: each pipe run keeps its own colours - a second run in another service colour (water green, fire red) no longer comes out in the first run's colour; 2.4: the water pump handles end in a rounded knob (the point would not print); the PHONE plate on the lineside phone cabinet moved down clear of the top hinge; PETROL on the 1930s pump runs down the door; the fire bucket stand's hood brackets made properly (an upright and a strut seated square on the rail and under the board); Smoother round parts (Print & colour page) - twice or three times the sides on everything round, for smoother prints; 2.3: bolts on the flanges of the pipe parts (straight pipe, elbows, return bend, tee, cross, lateral, offset) and on the end flanges of the pipe fittings (strainer, trap, sight glass, bellows, reducer, flange joint, valves); 2.2: the jerry can remade to match the real can - rounded pressed halves with the seam between, the X and the square pressed in, three handles over the dip in the top and the spout on the sloping corner; 2.1 and 2.0: jerry can tries; 1.9: new - galvanised bucket, coal sack, domestic oil tank, barrels, crates, lorry tyre, rope, bicycle and rack, hand cart, lineside phone cabinet, village and yard water pumps, wooden tool box, yard broom and a gas bottle made to hold the litres you type; 1.8: My own models - add your own STL files, with the scale they are made at, any size, and litres for the gas bottles; 1.7: proper raised lettering (clean outline letters, no lumps at the corners); 1.6: build a pipe piece by piece (new page: click Pipe, Bend, Valve, Tee, Reducer, Pump, Gauge... and each joins onto the end; it remembers its open ends so you can carry on later); straight pipe, elbows (90, 45, any angle), return bend, tee, cross, lateral and offset as parts; pipe ends on parts flanged, plain, socket or none; Width / Depth / Height for the yard, workshop and crew parts (the middle stretches, the ends keep their shape); the 20 litre jerry can as made (tall middle panel, X to the corners, handle frame, flame sign); fire buckets open with empty, water or sand; the bucket stand joined up; coal shovel, coal fork and spade; the gang's shovel, fireman's shovel and lamps rebuilt; flags rolled or open; a simple gas holder for FDM; nothing black (mid grey); every part checked for loose bits and fixed; 1.5: train crew - loco headlamp, tail lamp, guard's hand lamp, fireman's shovel, fire irons, tea can, single line token and guard's flags; pillar drill, workbench with vice, track gang's tools and a stack of old sleepers; workshop parts - pallet, trolley jack, bottle jack, axle stands, square 1 gallon oil can, tool box and tool chest; pumps in the run (inline circulating, twin-head, vertical inline, separator or strainer, Pumps go on the Valves & ends page) and thermometers; new parts: the pumps on their own, dirt / air separator, plate heat exchanger, expansion vessel, thermometer, and generators (modern portable, canopied diesel, vintage set on a skid, old portable on wheels); a manifold (header) - the main pipe with a row of smaller branches swept round to their own flanges, on stands; the jerry cans follow the real pressing - a rim round each side, a panel in the middle with four ridges out to the corners, 20L pressed in, rounded corners and the handles grouped away from the spout; the gas bottles are held by a retaining bar on wall brackets (its own piece, to print apart or swap for real chain) instead of a modelled chain; 1.4: fire buckets flat bottomed with a foot ring (the stand's too); the old round-bottomed one is its own part in the catalogue; 1.3: valves grey, so they show up; Thicken thin parts (Print page) also thickens valve wheels, stems, gauge pipes, U-bolts and hanger rods; the Preview draws small details properly; the air receiver's fittings sit on its domed top; the yard parts gone over with much more detail for resin printing and nothing left floating: fire bucket with a round bottom, rolled rim, riveted ears, its bail on the ears and FIRE raised on it (and a stand with hooks the bails hang from); British WD jerry can (welded seam, pressed X, tube handles, cam-lever cap, WD broad arrow) and a water jerry can with WATER raised on it; oil feeder can and oil jug that print (thick spouts, handles fixed at both ends); drum pump and petrol pump hoses and nozzles joined up; 1930s pump with dials, door and PETROL raised; modern pump with keypads, displays and bollards; gas bottles chained to a wall; lattice gas holder columns; new Thinnest rods and handles setting; 1.2: the parts catalogue is on the left, beside the Preview and Key, with its own Add the part button; 1.1: renamed 3D Industrial & Yard (it makes more than pipework); a picture catalogue of every part on the Parts page - click one and it shows in the Preview; new parts: oil drums (plain, on a cradle with a tap, with a hand pump), jerry can, oil feeder can, oil jug, petrol pumps (1930s and modern), gas holder (gasometer), gas bottles and a fire bucket stand; 1.0: the first version - pipe runs along your line, valves and fittings, boilers and plant, UK / USA / Europe

SCALE = 0.001             # IngeTrazo stores metres; everything is worked out in real-world mm
PRESET_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Industrial Pipework")   # kept, so presets saved in 1.0 still show
UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_industrial_pipework.json")
NOT_WALL_KEY = "ed3d_not_wall"      # read by 3D Brick & Block Studio: pieces that get no walling
MM = " mm"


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
# The standards. Each pipe size: (label, outside diameter, wall, flange diameter, flange thickness,
# bolt circle, number of bolts, bolt diameter) - all mm. Near enough for modelling.
# ---------------------------------------------------------------------------
STANDARDS = {
    'uk': {
        'name': "UK - BS 10 Table E (imperial, steam era)",
        'short': "UK",
        'sizes': [
            ('1/2"', 21.3, 2.6, 95.3, 9.5, 66.7, 4, 12.7),
            ('3/4"', 26.9, 2.6, 101.6, 9.5, 73.0, 4, 12.7),
            ('1"', 33.7, 3.2, 114.3, 11.1, 82.6, 4, 12.7),
            ('1 1/2"', 48.3, 3.2, 133.4, 12.7, 98.4, 4, 12.7),
            ('2"', 60.3, 3.6, 152.4, 12.7, 114.3, 4, 15.9),
            ('3"', 88.9, 4.0, 184.2, 15.9, 146.1, 4, 15.9),
            ('4"', 114.3, 4.5, 215.9, 15.9, 177.8, 8, 15.9),
            ('6"', 165.1, 5.0, 279.4, 19.1, 235.0, 8, 19.1),
            ('8"', 219.1, 6.3, 336.6, 19.1, 292.1, 8, 19.1),
            ('10"', 273.0, 6.3, 406.4, 22.2, 355.6, 12, 19.1),
            ('12"', 323.9, 7.1, 457.2, 25.4, 406.4, 12, 22.2),
        ],
        'wheel': (190, 30, 30), 'valve': (130, 134, 138),
    },
    'usa': {
        'name': "USA - ASME B16.5 Class 150 (NPS, schedule 40)",
        'short': "USA",
        'sizes': [
            ('1/2" NPS', 21.3, 2.77, 90.0, 11.2, 60.3, 4, 12.7),
            ('3/4" NPS', 26.7, 2.87, 100.0, 12.7, 69.9, 4, 12.7),
            ('1" NPS', 33.4, 3.38, 110.0, 14.3, 79.4, 4, 12.7),
            ('1 1/2" NPS', 48.3, 3.68, 125.0, 17.5, 98.4, 4, 12.7),
            ('2" NPS', 60.3, 3.91, 150.0, 19.1, 120.7, 4, 15.9),
            ('3" NPS', 88.9, 5.49, 190.0, 23.9, 152.4, 4, 15.9),
            ('4" NPS', 114.3, 6.02, 230.0, 23.9, 190.5, 8, 15.9),
            ('6" NPS', 168.3, 7.11, 280.0, 25.4, 241.3, 8, 19.1),
            ('8" NPS', 219.1, 8.18, 345.0, 28.6, 298.5, 8, 19.1),
            ('10" NPS', 273.1, 9.27, 405.0, 30.2, 362.0, 12, 22.2),
            ('12" NPS', 323.9, 9.53, 485.0, 31.8, 431.8, 12, 22.2),
        ],
        'wheel': (200, 40, 30), 'valve': (130, 134, 138),
    },
    'euro': {
        'name': "Europe - EN 1092-1 PN16 (DN sizes - modern UK too)",
        'short': "Europe",
        'sizes': [
            ('DN15', 21.3, 2.6, 95.0, 16.0, 65.0, 4, 12.0),
            ('DN20', 26.9, 2.6, 105.0, 18.0, 75.0, 4, 12.0),
            ('DN25', 33.7, 3.2, 115.0, 18.0, 85.0, 4, 12.0),
            ('DN40', 48.3, 3.2, 150.0, 18.0, 110.0, 4, 16.0),
            ('DN50', 60.3, 3.6, 165.0, 18.0, 125.0, 4, 16.0),
            ('DN80', 88.9, 4.0, 200.0, 20.0, 160.0, 8, 16.0),
            ('DN100', 114.3, 4.5, 220.0, 20.0, 180.0, 8, 16.0),
            ('DN150', 168.3, 5.0, 285.0, 22.0, 240.0, 8, 20.0),
            ('DN200', 219.1, 6.3, 340.0, 24.0, 295.0, 12, 20.0),
            ('DN250', 273.0, 6.3, 405.0, 26.0, 355.0, 12, 24.0),
            ('DN300', 323.9, 7.1, 460.0, 28.0, 410.0, 12, 24.0),
        ],
        'wheel': (205, 35, 35), 'valve': (130, 134, 138),
    },
}
STANDARD_LIST = [(STANDARDS[k]['name'], k) for k in ('uk', 'usa', 'euro')]

# What the pipe carries: (label, key, base colour, the middle band's colour or None)
SERVICES = {
    'uk': [   # BS 1710 / BS 4800
        ("Steam", 'steam', (170, 172, 172), None),
        ("Water - drinking", 'water_d', (40, 130, 70), (40, 90, 190)),
        ("Water - cooling", 'water_c', (40, 130, 70), (235, 235, 235)),
        ("Water - boiler feed", 'water_f', (40, 130, 70), (150, 30, 40)),
        ("Water - hot (heating)", 'water_h', (40, 130, 70), (225, 110, 30)),
        ("Compressed air", 'air', (120, 175, 215), None),
        ("Gas", 'gas', (200, 155, 50), None),
        ("Oil", 'oil', (120, 75, 40), None),
        ("Acids & alkalis", 'acid', (125, 70, 150), None),
        ("Fire water", 'fire', (200, 35, 35), None),
        ("Drainage", 'drain', (95, 95, 97), None),
    ],
    'usa': [  # ASME A13.1
        ("Steam (hot - yellow)", 'steam', (230, 190, 30), None),
        ("Water - potable / cooling / boiler feed", 'water', (40, 140, 70), None),
        ("Compressed air", 'air', (40, 90, 190), None),
        ("Fire quenching", 'fire', (200, 35, 35), None),
        ("Flammable", 'flam', (230, 190, 30), None),
        ("Combustible", 'comb', (120, 75, 40), None),
        ("Toxic & corrosive", 'toxic', (235, 120, 30), None),
        ("User defined (purple)", 'other', (125, 70, 150), None),
    ],
    'euro': [  # DIN 2403
        ("Steam", 'steam', (190, 40, 40), None),
        ("Water", 'water', (40, 130, 70), None),
        ("Air", 'air', (150, 155, 160), None),
        ("Flammable gas", 'fgas', (225, 190, 40), (190, 40, 40)),
        ("Non-flammable gas", 'gas', (225, 190, 40), (90, 90, 92)),
        ("Acids", 'acid', (235, 120, 30), None),
        ("Alkalis", 'alk', (125, 70, 150), None),
        ("Flammable liquids", 'fliq', (120, 75, 40), (190, 40, 40)),
        ("Non-flammable liquids", 'liq', (120, 75, 40), (90, 90, 92)),
        ("Oxygen", 'oxy', (40, 90, 190), None),
    ],
}
PLAIN_FINISHES = [
    ("Plain - mid grey (shows the detail)", 'black', (128, 128, 128)),
    ("Plain - black (old steam plant)", 'trueblack', (35, 35, 37)),
    ("Plain - grey primer", 'grey', (130, 133, 136)),
    ("Plain - rusty", 'rust', (125, 70, 45)),
    ("Plain - galvanised", 'galv', (180, 184, 186)),
]

COLOUR_MODES = [("Service colour all over", 'all'), ("Colour bands only (plain pipe)", 'bands'),
                ("No colour code (plain finish)", 'plain')]
LAGGING = [("None - bare pipe", 'none'), ("Aluminium cladding (bands at the joins)", 'alu'),
           ("Canvas / plaster (old style, white)", 'canvas')]
JOINTS = [("Flanged (bolted)", 'flanged'), ("Welded", 'welded'), ("Screwed (sockets - small bore)", 'screwed')]
BENDS = [("Long radius elbow (1.5 x pipe)", 'long'), ("Short radius elbow (1 x pipe)", 'short'),
         ("Mitred (sharp corner)", 'mitre'), ("Easy bend (your own radius)", 'custom')]
ENDS = [("Open (plain end)", 'open'), ("Flange", 'flange'), ("Blind flange (bolted shut)", 'blind'),
        ("Cap (welded)", 'cap'), ("Valve and blind flange", 'valve_blind')]
VALVE_TYPES = [("Gate valve (rising stem)", 'gate'), ("Globe valve", 'globe'), ("Ball valve (lever)", 'ball'),
               ("Butterfly valve", 'butterfly'), ("Check valve (swing)", 'check')]
PUMP_TYPES = [("Inline circulating pump", 'circ'), ("Twin-head circulating pump", 'twin'),
              ("Vertical inline pump", 'vpump'), ("Dirt / air separator", 'dirtsep'), ("Y-strainer", 'strainer')]
PUMP_WHERE = [("None", 'none'), ("Near the start", 'start'), ("Near the end", 'end'),
              ("In the middle of every straight", 'middle')]
VALVE_WHERE = [("None", 'none'), ("At the start", 'start'), ("At the end", 'end'), ("At both ends", 'both'),
               ("In the middle of every straight", 'middle')]
SUPPORTS = [("None", 'none'), ("Stands to the ground", 'stands'), ("Pipe rack (portal frames)", 'rack'),
            ("Hangers from above", 'hangers'), ("Wall brackets", 'wall'), ("Concrete sleepers", 'sleepers')]
WALL_SIDES = [("Left of the run", 'left'), ("Right of the run", 'right')]
WHAT_MODES = [("A pipe run along a line", 'run'), ("A single part", 'part'), ("Piece by piece", 'chain')]
CHAIN_STARTS = [("The middle of the model", 'middle'), ("The start of a selected line", 'line'),
                ("The open end of a selected pipe", 'end')]
CHAIN_DIRS = [("Along red (X)", 'x'), ("Back along red (-X)", '-x'), ("Along green (Y)", 'y'),
              ("Back along green (-Y)", '-y'), ("Up", 'z'), ("Down", '-z')]
CHAIN_ENDS = [("Open", 'open'), ("Blind flange (or a cap, when not flanged)", 'blind'), ("Cap", 'cap')]
BUCKET_FILLS = [("Empty", 'empty'), ("Water", 'water'), ("Sand", 'sand')]
FLAG_STYLES = [("Rolled up", 'rolled'), ("Open", 'open'), ("One of each", 'mixed')]
DIR_VEC = {'x': (1.0, 0.0, 0.0), '-x': (-1.0, 0.0, 0.0), 'y': (0.0, 1.0, 0.0), '-y': (0.0, -1.0, 0.0),
           'z': (0.0, 0.0, 1.0), '-z': (0.0, 0.0, -1.0)}

CATALOGUE = [      # (category, [(name, key), ...])
    ("Valves", [
        ("Gate valve (rising stem)", 'gate'), ("Globe valve", 'globe'), ("Ball valve (lever)", 'ball'),
        ("Butterfly valve", 'butterfly'), ("Check valve (swing)", 'check'),
        ("Safety valve (spring, with lever)", 'safety')]),
    ("Pipe & bends", [
        ("Straight pipe", 'straight'), ("Elbow 90", 'elbow90'), ("Elbow 45", 'elbow45'),
        ("Elbow (any angle)", 'elbowang'), ("Return bend (180)", 'return'), ("Equal tee", 'tee'), ("Cross", 'cross'),
        ("Lateral (45 branch)", 'lateral'), ("Offset (two 45s)", 'offset')]),
    ("Pipe fittings", [
        ("Y-strainer", 'strainer'), ("Steam trap", 'trap'), ("Sight glass", 'sight'),
        ("Expansion bellows", 'bellows'), ("Reducer (one size down)", 'reducer'),
        ("Flange joint", 'joint'), ("Pressure gauge", 'gauge'), ("Thermometer", 'thermo'),
        ("Manifold (header with branches)", 'manifold')]),
    ("Pumps & plant room", [
        ("Inline circulating pump", 'circ'), ("Twin-head circulating pump", 'twin'),
        ("Vertical inline pump", 'vpump'), ("Pump and motor (end suction)", 'pump'),
        ("Dirt / air separator", 'dirtsep'), ("Plate heat exchanger", 'platehx'), ("Expansion vessel", 'expvessel')]),
    ("Generators", [
        ("Portable generator (modern)", 'gen_portable'), ("Canopied diesel generator", 'gen_canopy'),
        ("Vintage generating set (on a skid)", 'gen_vintage'), ("Old portable generator (on wheels)", 'gen_old_portable')]),
    ("Workshop", [
        ("Pallet (1200 x 1000)", 'pallet'), ("Trolley jack", 'trolleyjack'), ("Bottle jack", 'bottlejack'),
        ("Axle stands (pair)", 'axlestands'), ("Square oil can (1 gallon)", 'gallon'), ("Wooden tool box", 'toolbox_wood'), ("Yard broom", 'broom'), ("Tool box (steel)", 'toolbox'),
        ("Tool chest on roller cabinet", 'toolchest'), ("Pillar drill", 'pillardrill'),
        ("Workbench with vice", 'workbench'), ("Track gang's tools", 'tracktools'), ("Coal shovel", 'coalshovel'),
        ("Coal fork", 'coalfork'), ("Spade", 'spade'), ("Stack of old sleepers", 'sleepers')]),
    ("Train crew", [
        ("Loco headlamp", 'headlamp'), ("Tail lamp", 'taillamp'), ("Guard's hand lamp", 'handlamp'),
        ("Fireman's shovel", 'shovel'), ("Fire irons (dart, rake, pricker)", 'fireirons'), ("Tea can", 'teacan'),
        ("Single line token on its hoop", 'token'), ("Guard's flags", 'flags')]),
    ("Plant", [
        ("Vertical boiler (cross tube)", 'vboiler'),
        ("Lancashire / Cornish boiler", 'lboiler'), ("Air receiver (upright tank)", 'receiver'),
        ("Horizontal tank (on saddles)", 'htank'), ("Gas holder (gasometer)", 'gasholder'),
        ("Gas holder (simple, for FDM)", 'gasholder_simple')]),
    ("Yard & forecourt", [
        ("Oil drum (45 gallon)", 'drum'), ("Oil drum on a cradle, with tap", 'drum_tap'),
        ("Oil drum with hand pump", 'drum_pump'), ("Jerry can (20 litre)", 'jerrycan'),
        ("Water jerry can", 'watercan'), ("Oil feeder can", 'oilcan'), ("Oil jug (pourer)", 'oiljug'),
        ("Petrol pump (1930s, with globe)", 'petrol_old'), ("Petrol pump (modern)", 'petrol_new'),
        ("Gas bottles", 'gasbottles'), ("Gas bottle (any size, by litres)", 'gasbottle1'), ("Fire bucket", 'firebucket'),
        ("Fire bucket (old round bottom)", 'firebucket_round'), ("Fire bucket stand", 'firebuckets'),
        ("Bucket (galvanised)", 'bucket'), ("Coal sack", 'coalsack'), ("Domestic oil tank", 'oiltank'),
        ("Barrel (open top)", 'barrel_open'), ("Barrel (closed)", 'barrel_shut'), ("Crate (long)", 'crate_long'),
        ("Crate with its lid off", 'crate_lid'), ("Lorry tyre", 'tyre'), ("Rope (coil)", 'rope'),
        ("Bicycle", 'bicycle'), ("Bicycle rack", 'bikerack'), ("Hand cart", 'handcart'),
        ("Lineside phone cabinet", 'phonecab'), ("Village water pump", 'waterpump'), ("Yard water pump (small)", 'waterpump_small')]),
]
PARTS = [p for _cat, items in CATALOGUE for p in items]
PART_CAT = {k: cat for cat, items in CATALOGUE for _n, k in items}
PART_NAMES = {k: n for n, k in PARTS}
MY_FOLDER = ""            # one folder of my own models, shared with 3D Furniture & Fittings
MY_PAINT = 'mymodel'
PACK_PLUGIN = 'ind'          # which of the ready-made models are this plugin's


def _my_item(name, key):
    return (name, key)





# ---------------------------------------------------------------------------
# My own models: STL files kept in a private folder (Documents / IngeTrazo / My models / <this plugin>) show in
# the catalogue under "My own models", to preview and add like the plugin's own parts. They stay on this
# computer: they are never part of the plugin file.
# ---------------------------------------------------------------------------
MY_CAT = "My own models"
MY_SCALES = [("1:80", 80.0), ("1:76 (OO)", 76.0), ("1:87 (HO)", 87.0), ("1:148 (N)", 148.0), ("1:120 (TT)", 120.0),
             ("1:43.5 (O)", 43.5), ("1:48", 48.0), ("1:32 (gauge 1)", 32.0), ("1:24", 24.0), ("1:12 (doll's house)", 12.0),
             ("Full size", 1.0)]
_MY_MESH = {}            # file -> (mtime, vertices, triangles)


def my_models_dir():
    import os
    docs = None
    try:
        from PySide6.QtCore import QStandardPaths
        docs = QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation)
    except Exception:
        pass
    if not docs:
        docs = os.path.join(os.path.expanduser("~"), "Documents")
    return os.path.join(docs, "IngeTrazo", "My models", MY_FOLDER)


def _my_index_path():
    import os
    return os.path.join(my_models_dir(), "models.json")


def my_models_index():
    """{file name: {'name': shown name, 'scale': the scale the file is made at}} for every STL in the folder."""
    import os
    import json
    d = my_models_dir()
    try:
        files = sorted(f for f in os.listdir(d) if f.lower().endswith('.stl'))
    except Exception:
        return {}
    try:
        with open(_my_index_path(), encoding='utf-8') as fh:
            idx = json.load(fh)
    except Exception:
        idx = {}
    out = {}
    for f in files:
        e = idx.get(f) or {}
        nm = e.get('name') or os.path.splitext(f)[0].replace('_', ' ').strip()
        try:
            sc = float(e.get('scale', 76.0))
        except Exception:
            sc = 76.0
        out[f] = {'name': nm, 'scale': sc if sc > 0 else 76.0}
        try:
            if float(e.get('litres', 0) or 0) > 0:
                out[f]['litres'] = float(e['litres'])
        except Exception:
            pass
    return out


def save_my_models_index(idx):
    import os
    import json
    os.makedirs(my_models_dir(), exist_ok=True)
    with open(_my_index_path(), 'w', encoding='utf-8') as fh:
        json.dump(idx, fh, indent=1)


def refresh_my_models():
    """Puts the files in the folder into the catalogue (CATALOGUE, PARTS, PART_CAT and PART_NAMES are changed
    in place, so everything that uses them sees the change)."""
    for i in range(len(CATALOGUE) - 1, -1, -1):
        if CATALOGUE[i][0] == MY_CAT:
            del CATALOGUE[i]
    idx = my_models_index()
    items = [_my_item(idx[f]['name'], 'my:' + f) for f in idx]
    if items:
        CATALOGUE.append((MY_CAT, items))
    PARTS[:] = [(it[0], it[1]) for _c, its in CATALOGUE for it in its]
    PART_CAT.clear()
    PART_CAT.update({it[1]: c for c, its in CATALOGUE for it in its})
    PART_NAMES.clear()
    PART_NAMES.update({k: n for n, k in PARTS})
    extra = globals().get('_my_refresh_extra')
    if extra:
        extra()


def _read_stl(path):
    """(vertices, triangles) from an STL file (binary or text), the corners shared."""
    import struct
    with open(path, 'rb') as fh:
        data = fh.read()
    tris = []
    binary = False
    if len(data) >= 84:
        n = struct.unpack('<I', data[80:84])[0]
        binary = (84 + n * 50 == len(data))
    if binary:
        for i in range(n):
            o = 84 + i * 50 + 12
            tris.append(struct.unpack('<9f', data[o:o + 36]))
    else:
        cur = []
        for line in data.decode('utf-8', 'ignore').splitlines():
            t = line.strip().split()
            if t and t[0] == 'vertex' and len(t) >= 4:
                cur += [float(t[1]), float(t[2]), float(t[3])]
                if len(cur) == 9:
                    tris.append(tuple(cur))
                    cur = []
    verts, look, out = [], {}, []
    for t in tris:
        ix = []
        for j in range(3):
            p = (t[3 * j], t[3 * j + 1], t[3 * j + 2])
            k = (round(p[0], 5), round(p[1], 5), round(p[2], 5))
            if k not in look:
                look[k] = len(verts)
                verts.append(p)
            ix.append(look[k])
        if ix[0] != ix[1] and ix[1] != ix[2] and ix[0] != ix[2]:
            out.append(tuple(ix))
    return verts, _drop_crumbs(verts, out)


def _drop_crumbs(verts, tris):
    """Leaves out stray specks (tiny loose slivers) that some STL exports carry; real loose parts (spokes,
    a lid) stay."""
    par = list(range(len(verts)))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for a, b, c in tris:
        ra = find(a)
        rb = find(b)
        if rb != ra:
            par[rb] = ra
        rc = find(c)
        if rc != ra:
            par[rc] = ra
    lo, hi = {}, {}
    for v_i in range(len(verts)):
        r = find(v_i)
        p = verts[v_i]
        if r not in lo:
            lo[r], hi[r] = list(p), list(p)
        else:
            l_, h_ = lo[r], hi[r]
            for i in range(3):
                if p[i] < l_[i]:
                    l_[i] = p[i]
                if p[i] > h_[i]:
                    h_[i] = p[i]
    if len(lo) < 2:
        return tris
    allo = [min(l_[i] for l_ in lo.values()) for i in range(3)]
    alhi = [max(h_[i] for h_ in hi.values()) for i in range(3)]
    whole = sum((alhi[i] - allo[i]) ** 2 for i in range(3)) ** 0.5
    keep = {r for r in lo if sum((hi[r][i] - lo[r][i]) ** 2 for i in range(3)) ** 0.5 >= whole * 0.012}
    return [t for t in tris if find(t[0]) in keep]


def _my_mesh(f):
    import os
    path = os.path.join(my_models_dir(), f)
    mt = os.path.getmtime(path)
    m = _MY_MESH.get(f)
    if m is None or m[0] != mt:
        verts, tris = _read_stl(path)
        m = (mt, verts, tris)
        _MY_MESH[f] = m
    return m


def my_model_groups(kind, v):
    """One of my own models at full size: the file times its scale, standing on the ground in the middle."""
    f = kind[3:]
    idx = my_models_index()
    e = idx.get(f, {'name': f, 'scale': 76.0})
    _mt, verts, tris = _my_mesh(f)
    if not tris:
        raise RuntimeError("Nothing could be read from %s." % f)
    sc = e['scale']
    lo = [min(p[i] for p in verts) for i in range(3)]
    hi = [max(p[i] for p in verts) for i in range(3)]
    cx, cy = (lo[0] + hi[0]) / 2.0, (lo[1] + hi[1]) / 2.0
    t = [float(v.get('fit_w', 0.0) or 0.0), float(v.get('fit_d', 0.0) or 0.0), float(v.get('fit_h', 0.0) or 0.0)]
    nat = [(hi[i] - lo[i]) * sc for i in range(3)]
    ks = [sc, sc, sc]
    given = [i for i in range(3) if t[i] > 0 and nat[i] > 1e-6 and abs(t[i] - nat[i]) >= 0.5]
    if len(given) == 1:                         # one size typed: the whole model grows to it, keeping its shape
        ks = [sc * t[given[0]] / nat[given[0]]] * 3
    else:
        for i in given:
            ks[i] = sc * t[i] / nat[i]
    key = (f, _mt, tuple(round(k_, 6) for k_ in ks), e['name'])
    hit = _MY_BUILT.get(key)
    if hit is None:
        pts = [((p[0] - cx) * ks[0], (p[1] - cy) * ks[1], (p[2] - lo[2]) * ks[2]) for p in verts]
        sol = Solid(MY_PAINT)
        sol.faces = [([pts[a], pts[b], pts[c]], MY_PAINT) for a, b, c in tris]
        sol._my = True
        hit = [("%s (one piece)" % e['name'], [sol])]
        if len(_MY_BUILT) > 6:
            _MY_BUILT.clear()
        _MY_BUILT[key] = hit
    return [(n_, list(ss)) for n_, ss in hit]


_MY_BUILT = {}
_MY_DRAWN = {}


def my_render_cache():
    """The pictures of my own models (they can be big - a bike of 400,000 faces) are worked out once and kept,
    so the Preview stays quick."""
    g = globals()
    st0, zb0 = g['scene_tris'], g['zbuffer_image']
    if getattr(st0, '_my_cached', False):
        return

    def scene_tris(groups, paints):
        sols = [so for _n, ss in groups for so in ss]
        if not sols or not all(getattr(so, '_my', False) for so in sols):
            return st0(groups, paints)
        rgb = (paints or {}).get(MY_PAINT, (None, None))[1]
        key = ('t', tuple(id(so) for so in sols), tuple(g.get('VIEW', ())), rgb)
        if key not in _MY_DRAWN:
            if len(_MY_DRAWN) > 12:
                _MY_DRAWN.clear()
            _MY_DRAWN[key] = (st0(groups, paints), sols)
        return _MY_DRAWN[key][0]

    def zbuffer_image(tris, W, H, *a, **kw):
        if tris is None or not any(k_[0] == 't' and v_[0] is tris for k_, v_ in list(_MY_DRAWN.items())):
            return zb0(tris, W, H, *a, **kw)
        key = ('z', id(tris), W, H, a, tuple(sorted(kw.items())))
        if key not in _MY_DRAWN:
            _MY_DRAWN[key] = (zb0(tris, W, H, *a, **kw), tris)
        return _MY_DRAWN[key][0]
    scene_tris._my_cached = True
    g['scene_tris'] = scene_tris
    g['zbuffer_image'] = zbuffer_image

    pt0 = g.get('part_thumbnail')
    if pt0 is not None:
        def part_thumbnail(kind, v, size=96):
            if not str(kind).startswith(('my:', 'pk:')):
                return pt0(kind, v, size)
            import os
            from PySide6.QtGui import QPixmap
            if kind.startswith('pk:'):
                src = os.path.join(pack_dir(), kind[3:] + ".ed3m")
                png = os.path.join(my_models_dir(), ".pictures", "ready-made %s.%d.png" % (kind[3:], size))
            else:
                src = os.path.join(my_models_dir(), kind[3:])
                png = os.path.join(my_models_dir(), ".pictures", "%s.%d.png" % (kind[3:], size))
            try:
                if os.path.getmtime(png) >= os.path.getmtime(src):
                    pm = QPixmap(png)
                    if not pm.isNull():
                        return pm
            except Exception:
                pass
            pm = pt0(kind, v, size)
            try:
                os.makedirs(os.path.dirname(png), exist_ok=True)
                pm.save(png, "PNG")
            except Exception:
                pass
            return pm
        g['part_thumbnail'] = part_thumbnail


def my_natural_size(kind):
    f = kind[3:]
    e = my_models_index().get(f, {'scale': 76.0})
    _mt, verts, _t = _my_mesh(f)
    return tuple((max(p[i] for p in verts) - min(p[i] for p in verts)) * e['scale'] for i in range(3))


def add_my_model(parent):
    """Asks for an STL file, its name and the scale it was made at, and puts a copy in the My models folder.
    Returns the new part's key, or None."""
    import os
    import shutil
    from PySide6.QtWidgets import QFileDialog, QInputDialog
    path, _f = QFileDialog.getOpenFileName(parent, "Add one of my models", os.path.expanduser("~"),
                                           "3D print files (*.stl)")
    if not path:
        return None
    base = os.path.basename(path)
    name, ok = QInputDialog.getText(parent, "Add one of my models", "Name in the catalogue:",
                                    text=os.path.splitext(base)[0].replace('_', ' ').strip())
    if not ok or not name.strip():
        return None
    labels = [l for l, _s in MY_SCALES]
    lab, ok = QInputDialog.getItem(parent, "Add one of my models", "What scale is the file made at?\n"
                                   "(as it would print - 1 in the file = 1 mm printed)", labels, 1, False)
    if not ok:
        return None
    sc = dict(MY_SCALES)[lab]
    d = my_models_dir()
    os.makedirs(d, exist_ok=True)
    dest = os.path.join(d, base)
    if os.path.abspath(path) != os.path.abspath(dest):
        shutil.copyfile(path, dest)
    idx = my_models_index()
    idx[base] = {'name': name.strip(), 'scale': sc}
    save_my_models_index(idx)
    refresh_my_models()
    return 'my:' + base


def set_my_scale(kind, scale):
    idx = my_models_index()
    f = kind[3:]
    if f in idx:
        old = idx[f]['scale']
        idx[f]['scale'] = float(scale)
        if idx[f].get('litres') and old > 0:
            idx[f]['litres'] = idx[f]['litres'] * (float(scale) / old) ** 3
        save_my_models_index(idx)


def open_my_models_folder():
    import os
    d = my_models_dir()
    os.makedirs(d, exist_ok=True)
    try:
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtCore import QUrl
        QDesktopServices.openUrl(QUrl.fromLocalFile(d))
    except Exception:
        pass


# ---- the window's part of it: buttons under the catalogue, and the scale of the model picked
def my_controls(dlg, layout):
    from PySide6.QtWidgets import QHBoxLayout, QPushButton, QComboBox, QLabel, QWidget
    row = QHBoxLayout()
    b_add = QPushButton("Add one of my models...")
    b_add.setToolTip("Puts one of your own STL files into the catalogue, under '%s' - to preview and add like "
                     "the rest. It's copied into your own folder on this computer (never into the plugin)." % MY_CAT)
    b_add.clicked.connect(lambda: my_add_clicked(dlg))
    b_dir = QPushButton("Folder")
    b_dir.setToolTip("Opens your models folder. STL files put straight in there show up next time the window "
                     "opens (set their scale below).")
    b_dir.clicked.connect(open_my_models_folder)
    row.addWidget(b_add, 1)
    row.addWidget(b_dir)
    layout.addLayout(row)
    w = QWidget()
    r2 = QHBoxLayout(w)
    r2.setContentsMargins(0, 0, 0, 0)
    r2.addWidget(QLabel("File made at"))
    cb = QComboBox()
    for lab, s in MY_SCALES:
        cb.addItem(lab, s)
    cb.setToolTip("The scale this model's file is made at (1 in the file = 1 mm printed), so it comes in at "
                  "full size like everything else. Change it if it comes in too big or too small.")
    r2.addWidget(cb, 1)
    layout.addWidget(w)
    dlg._my_scale_box, dlg._my_scale_cb = w, cb
    w.setVisible(False)
    cb.currentIndexChanged.connect(lambda _i: my_scale_changed(dlg))
    from PySide6.QtWidgets import QDoubleSpinBox
    wl = QWidget()
    r3 = QHBoxLayout(wl)
    r3.setContentsMargins(0, 0, 0, 0)
    r3.addWidget(QLabel("Holds"))
    sl = QDoubleSpinBox()
    sl.setRange(0.1, 100000.0)
    sl.setDecimals(1)
    sl.setSuffix(" litres")
    sl.setKeyboardTracking(False)
    sl.setToolTip("Make it to hold this many litres - it grows or shrinks all over, keeping its shape.")
    r3.addWidget(sl, 1)
    layout.addWidget(wl)
    wl.setVisible(False)
    dlg._my_litre_box, dlg._my_litre_sp = wl, sl
    sl.valueChanged.connect(lambda _v: my_litres_changed(dlg))


def my_show_scale(dlg, kind):
    box_, cb = getattr(dlg, '_my_scale_box', None), getattr(dlg, '_my_scale_cb', None)
    if box_ is None:
        return
    dlg._my_kind = kind
    mine = bool(kind) and str(kind).startswith('my:')
    box_.setVisible(mine)
    if mine:
        sc = my_models_index().get(kind[3:], {}).get('scale', 76.0)
        cb.blockSignals(True)
        i = cb.findData(sc)
        if i < 0:
            cb.addItem("1:%g" % sc, sc)
            i = cb.count() - 1
        cb.setCurrentIndex(i)
        cb.blockSignals(False)
    my_show_litres(dlg)


def _my_fit_spins(dlg):
    return [dlg.sp[k_][0] for k_ in ('fit_w', 'fit_d', 'fit_h')]


def my_show_litres(dlg):
    """Shows how many litres the model holds at the size it's set to (if it's known what it holds)."""
    wl, sl = getattr(dlg, '_my_litre_box', None), getattr(dlg, '_my_litre_sp', None)
    k = getattr(dlg, '_my_kind', None)
    if wl is None:
        return
    L0 = model_entry(k).get('litres')
    wl.setVisible(bool(L0))
    if not L0:
        return
    try:
        nat = model_natural_size(k)
        h = _my_fit_spins(dlg)[2].value()
        r = (h / nat[2]) if nat[2] > 0 and h > 0 else 1.0
    except Exception:
        r = 1.0
    sl.blockSignals(True)
    sl.setValue(round(L0 * r ** 3, 1))
    sl.blockSignals(False)


def my_litres_changed(dlg):
    k = getattr(dlg, '_my_kind', None)
    L0 = model_entry(k).get('litres')
    if not L0:
        return
    r = (dlg._my_litre_sp.value() / L0) ** (1.0 / 3.0)
    nat = model_natural_size(k)
    was = dlg._busy
    dlg._busy = True
    try:
        for sp_, n_ in zip(_my_fit_spins(dlg), nat):
            sp_.setValue(round(n_ * r))
    finally:
        dlg._busy = was
    dlg.changed()


def my_scale_changed(dlg):
    k = getattr(dlg, '_my_kind', None)
    if not k or not str(k).startswith('my:'):
        return
    set_my_scale(k, dlg._my_scale_cb.currentData())
    my_after_change(dlg, k)


def my_after_change(dlg, k, relist=False):
    dlg._my_after_change(k, relist)


def my_add_clicked(dlg):
    try:
        k = add_my_model(dlg)
    except Exception as e:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't add it:\n%s" % e)
        return
    if k:
        my_after_change(dlg, k, relist=True)


# ---------------------------------------------------------------------------
# Ready-made models that come with the plugin (the ed3d_models folder beside it): each a full mesh for the
# model and a lighter one for the Preview and the catalogue pictures, so the window stays quick.
# ---------------------------------------------------------------------------
_PACK = {}
_PACK_MESH = {}
_PACK_FULL = [False]


def pack_dir():
    import os
    try:
        here = os.path.dirname(os.path.abspath(__file__))
    except Exception:
        here = "."
    return os.path.join(here, "ed3d_models")


def load_pack():
    """Puts the ready-made models into their places in the catalogue (once)."""
    import os
    import json
    if _PACK:
        return
    try:
        with open(os.path.join(pack_dir(), "models.json"), encoding='utf-8') as fh:
            idx = json.load(fh)
    except Exception:
        return
    for pid, e in idx.items():
        if e.get('plugin') != PACK_PLUGIN:
            continue
        _PACK[pid] = e
        key = 'pk:' + pid
        cat = e.get('cat') or "Ready-made models"
        for c, items in CATALOGUE:
            if c == cat:
                items.append(_my_item(e['name'], key))
                break
        else:
            pos = len(CATALOGUE)
            for i, (c, _its) in enumerate(CATALOGUE):
                if c == MY_CAT:
                    pos = i
                    break
            CATALOGUE.insert(pos, (cat, [_my_item(e['name'], key)]))


def _pack_mesh(pid, full):
    import os
    import zlib
    import struct
    from array import array
    m = _PACK_MESH.get(pid)
    if m is None:
        with open(os.path.join(pack_dir(), pid + ".ed3m"), 'rb') as fh:
            raw = fh.read()
        blob = zlib.decompress(raw[4:])
        n = struct.unpack('<I', blob[:4])[0]
        import json
        h = json.loads(blob[4:4 + n].decode('utf-8'))
        o = 4 + n
        parts = []
        for nv, nf in ((h['nv'], h['nf']), (h['pv'], h['pf'])):
            fv = array('f')
            fv.frombytes(blob[o:o + nv * 12])
            o += nv * 12
            ft = array('I')
            ft.frombytes(blob[o:o + nf * 12])
            o += nf * 12
            verts = [(fv[3 * i], fv[3 * i + 1], fv[3 * i + 2]) for i in range(nv)]
            tris = [(ft[3 * i], ft[3 * i + 1], ft[3 * i + 2]) for i in range(nf)]
            parts.append((verts, tris))
        m = parts
        _PACK_MESH[pid] = m
    return m[0] if full else m[1]


def pack_groups(kind, v):
    pid = kind[3:]
    e = _PACK.get(pid) or {'name': pid, 'size': [1, 1, 1]}
    full = bool(_PACK_FULL[0])
    verts, tris = _pack_mesh(pid, full)
    nat = e['size']
    t = [float(v.get('fit_w', 0.0) or 0.0), float(v.get('fit_d', 0.0) or 0.0), float(v.get('fit_h', 0.0) or 0.0)]
    ks = [1.0, 1.0, 1.0]
    given = [i for i in range(3) if t[i] > 0 and nat[i] > 1e-6 and abs(t[i] - nat[i]) >= 0.5]
    if len(given) == 1:
        ks = [t[given[0]] / nat[given[0]]] * 3
    else:
        for i in given:
            ks[i] = t[i] / nat[i]
    key = ('pk', pid, full, tuple(round(k_, 6) for k_ in ks))
    hit = _MY_BUILT.get(key)
    if hit is None:
        pts = [(p[0] * ks[0], p[1] * ks[1], p[2] * ks[2]) for p in verts]
        sol = Solid(MY_PAINT)
        sol.faces = [([pts[a], pts[b], pts[c]], MY_PAINT) for a, b, c in tris]
        sol._my = True
        hit = [("%s (one piece)" % e['name'], [sol])]
        if len(_MY_BUILT) > 8:
            _MY_BUILT.clear()
        _MY_BUILT[key] = hit
    return [(n_, list(ss)) for n_, ss in hit]


def model_entry(kind):
    """What's known about one of the models (mine or ready-made): name, litres..."""
    k = str(kind or '')
    if k.startswith('pk:'):
        return _PACK.get(k[3:], {})
    if k.startswith('my:'):
        return my_models_index().get(k[3:], {})
    return {}


def model_natural_size(kind):
    if str(kind).startswith('pk:'):
        return tuple(_PACK.get(kind[3:], {}).get('size', (1.0, 1.0, 1.0)))
    return my_natural_size(kind)


def full_meshes(fn):
    """Runs fn with the ready-made models at full detail (for the model itself, not the Preview)."""
    def run(*a, **k):
        _PACK_FULL[0] = True
        try:
            return fn(*a, **k)
        finally:
            _PACK_FULL[0] = False
    return run


try:
    refresh_my_models()
except Exception as _e:
    print("My own models: %s" % _e)
BIG_PARTS = ('bucket', 'coalsack', 'oiltank', 'barrel_open', 'barrel_shut', 'crate_long', 'crate_lid', 'tyre', 'rope',
             'bicycle', 'bikerack', 'handcart', 'phonecab', 'waterpump', 'waterpump_small', 'gasbottle1', 'toolbox_wood', 'broom',
             'pump', 'vboiler', 'lboiler', 'receiver', 'htank', 'gasholder', 'drum', 'drum_tap', 'drum_pump',
             'jerrycan', 'watercan', 'oilcan', 'oiljug', 'petrol_old', 'petrol_new', 'gasbottles', 'firebuckets',
             'firebucket', 'firebucket_round', 'platehx', 'expvessel', 'gen_portable', 'gen_canopy', 'gen_vintage',
             'gen_old_portable', 'pallet', 'trolleyjack', 'bottlejack', 'axlestands', 'gallon', 'toolbox', 'toolchest',
             'pillardrill', 'workbench', 'tracktools', 'sleepers', 'headlamp', 'taillamp', 'handlamp', 'shovel',
             'fireirons', 'teacan', 'token', 'flags', 'gasholder_simple', 'coalshovel', 'coalfork', 'spade')
class _FitParts(tuple):
    # my own models can be sized too
    def __contains__(self, k):
        return str(k).startswith(('my:', 'pk:')) or tuple.__contains__(self, k)


FIT_PARTS = _FitParts(k for k in BIG_PARTS if k not in ('vboiler', 'lboiler', 'receiver', 'htank', 'gasholder',
                                                        'expvessel', 'gasholder_simple', 'gasbottle1'))
NO_PIPE_SIZE = _FitParts(k for k in BIG_PARTS if k not in ('pump', 'platehx'))     # parts that don't use the pipe size

# The paint for each kind of face: key -> (material name, colour)
PAINT = {
    'mymodel': ("My model", (150, 150, 150)),
    'valve': ("Valve body", (130, 134, 138)),
    'wheel': ("Handwheel", (190, 30, 30)),
    'bolt': ("Bolts", (105, 107, 110)),
    'steel': ("Steelwork", (95, 100, 105)),
    'galv': ("Galvanised", (180, 184, 186)),
    'concrete': ("Concrete", (175, 172, 162)),
    'brass': ("Brass", (200, 165, 70)),
    'glass': ("Glass", (170, 210, 225)),
    'dial': ("Gauge face", (240, 240, 235)),
    'boiler': ("Boiler", (128, 128, 128)),
    'boiler2': ("Boiler front", (30, 70, 45)),
    'brick': ("Brick seating", (160, 75, 55)),
    'motor': ("Motor", (40, 95, 150)),
    'pump': ("Pump", (60, 110, 160)),
    'gasket': ("Gasket", (90, 90, 92)),
    'cladding': ("Cladding", (195, 198, 200)),
    'canvas': ("Canvas lagging", (232, 228, 214)),
    'tank': ("Tank", (110, 120, 110)),
    'fire': ("Fire door", (100, 100, 102)),
    'guard': ("Coupling guard", (230, 190, 30)),
    'drum': ("Oil drum", (40, 85, 150)),
    'wood': ("Timber", (120, 85, 55)),
    'pumpred': ("Pump red", (190, 30, 30)),
    'chrome': ("Chrome", (200, 203, 206)),
    'globe': ("Pump globe", (238, 236, 228)),
    'rubber': ("Rubber hose", (112, 112, 114)),
    'water': ("Water", (90, 140, 175)),
    'sand': ("Sand", (215, 190, 135)),
    'lampbody': ("Lamp body", (128, 128, 128)),
    'coal': ("Coal", (100, 100, 102)),
    'jerry': ("Jerry can", (96, 116, 58)),
    'watercan': ("Water can", (55, 85, 55)),
    'white': ("White lettering", (240, 240, 236)),
    'bollard': ("Bollard", (235, 190, 30)),
    'oilcan': ("Oil can", (40, 80, 50)),
    'gasholder': ("Gas holder", (85, 105, 90)),
    'gasbottle': ("Gas bottle", (220, 110, 30)),
    'bucket': ("Fire bucket", (200, 30, 30)),
    'pumpgreen': ("Pump green", (0, 150, 130)),
    'pumpblue': ("Plant blue", (35, 85, 165)),
    'genyellow': ("Generator yellow", (240, 185, 20)),
    'oldgreen': ("Old engine green", (65, 120, 100)),
    'dynamo': ("Dynamo", (45, 95, 85)),
    'rust': ("Rust", (120, 65, 40)),
    'sleeper': ("Old sleeper", (80, 62, 48)),
    'redlens': ("Red", (200, 25, 25)),
    'greenflag': ("Green flag", (30, 140, 60)),
    'leather': ("Leather", (110, 70, 40)),
    'sleeper2': ("Sleeper splits", (50, 40, 32)),
}


# ---------------------------------------------------------------------------
# Vectors (plain tuples)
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


def v_lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def rotate(v, axis, ang):
    c, s = math.cos(ang), math.sin(ang)
    return v_add(v_add(v_mul(v, c), v_mul(v_cross(axis, v), s)), v_mul(axis, v_dot(axis, v) * (1 - c)))


def rot_between(a, b):
    ax = v_cross(a, b)
    s = v_len(ax)
    c = max(-1.0, min(1.0, v_dot(a, b)))
    if s < 1e-12:
        if c > 0:
            return None
        p = (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 1.0, 0.0)
        return v_norm(v_cross(a, p)), math.pi
    return v_mul(ax, 1.0 / s), math.atan2(s, c)


X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def perp_up(T, want=Z):
    """A unit vector square to T, as near to `want` as it can be."""
    u = v_sub(want, v_mul(T, v_dot(want, T)))
    if v_len(u) < 1e-6:
        for alt in (X, Y, Z):
            u = v_sub(alt, v_mul(T, v_dot(alt, T)))
            if v_len(u) > 1e-3:
                break
    return v_norm(u)


def _newell(pts):
    nx = ny = nz = 0.0
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return (nx, ny, nz)


class Solid:
    """The faces of one closed solid; each face carries the paint it gets."""

    def __init__(self, paint='pipe'):
        self.faces = []            # (points, paint key)
        self.paint = paint

    def add(self, pts, paint=None):
        out = []
        for p in pts:
            if not out or v_len(v_sub(p, out[-1])) > 1e-7:
                out.append(tuple(p))
        while len(out) > 1 and v_len(v_sub(out[0], out[-1])) <= 1e-7:
            out.pop()
        if len(out) >= 3 and v_len(_newell(out)) > 1e-12:
            self.faces.append((out, paint or self.paint))

    def volume(self):
        v = 0.0
        for pts, _ in self.faces:
            for j in range(1, len(pts) - 1):
                v += v_dot(pts[0], v_cross(pts[j], pts[j + 1]))
        return v / 6.0

    def fix(self):
        if self.volume() < 0:
            self.faces = [(list(reversed(p)), c) for p, c in self.faces]
        return self

    def mapped(self, fn):
        s = Solid(self.paint)
        s.faces = [([fn(p) for p in pts], c) for pts, c in self.faces]
        return s.fix()

    def painted(self, paint):
        self.paint = paint
        self.faces = [(p, paint) for p, _c in self.faces]
        return self


def frame_fn(origin, ex, ey, ez):
    """Local (x, y, z) -> the model, on the axes given."""
    def fn(p):
        return (origin[0] + ex[0] * p[0] + ey[0] * p[1] + ez[0] * p[2],
                origin[1] + ex[1] * p[0] + ey[1] * p[1] + ez[1] * p[2],
                origin[2] + ex[2] * p[0] + ey[2] * p[1] + ez[2] * p[2])
    return fn


def place(solids, origin, ex, ey=None, ez=None):
    ez = ez or perp_up(ex)
    ey = ey or v_cross(ez, ex)
    fn = frame_fn(origin, ex, ey, ez)
    return [s.mapped(fn) for s in solids]


# ---------------------------------------------------------------------------
# Sweeping a round (or n-sided) section along a path, its size changing point by point
# ---------------------------------------------------------------------------
def _frames(path, up0, closed=False):
    N = len(path)
    if closed:
        T = [v_norm(v_sub(path[(k + 1) % N], path[k])) for k in range(N)]
    else:
        T = [v_norm(v_sub(path[k + 1], path[k])) for k in range(N - 1)]
    up = perp_up(T[0], up0 or Z)
    ups = [up]
    for k in range(1, len(T)):
        r = rot_between(T[k - 1], T[k])
        up = rotate(up, r[0], r[1]) if r else up
        up = v_norm(v_sub(up, v_mul(T[k], v_dot(up, T[k]))))
        ups.append(up)
    lefts = [v_cross(ups[k], T[k]) for k in range(len(T))]
    return T, ups, lefts


SMOOTH = [1.0]          # 2.4: 'Smoother round parts' - more sides on everything round (not nuts or 8-sided things)


def _sm(n):
    n = int(n)
    return n if n < 10 or SMOOTH[0] <= 1.0 else min(96, int(round(n * SMOOTH[0])))


def sweep(path, radii, paints=None, up0=None, n=24, bore=None, closed=False, paint='pipe', phase=None,
          end_paints=None):
    """A solid swept along path: at each point a ring of n sides, radius radii[j] (0 = a point).
    paints: the paint of each stretch between points. bore: a round hole right through (hollow pipe).
    closed: the path is a loop (a ring)."""
    n = _sm(n)
    N = len(path)
    if N < 2:
        return Solid(paint)
    paints = paints or [paint] * (N if closed else N - 1)
    T, ups, lefts = _frames(path, up0, closed)
    ph = (math.pi / n) if phase is None else phase
    circ = [(math.cos(ph + 2 * math.pi * i / n), math.sin(ph + 2 * math.pi * i / n)) for i in range(n)]

    def rings_for(rad):
        rings = []
        for j in range(N):
            if closed:
                kp, k = (j - 1) % N, j
                mitre = True
            else:
                kp = j - 1 if j > 0 else 0
                k = min(j, N - 2)
                mitre = 0 < j < N - 1
            r = rad[j]
            ring = []
            for a, b in circ:
                if mitre:
                    o = v_add(v_mul(lefts[kp], a * r), v_mul(ups[kp], b * r))
                    m = v_norm(v_add(T[kp], T[k]))
                    lam = -v_dot(o, m) / (v_dot(T[kp], m) or 1e-12)
                    ring.append(v_add(v_add(path[j], o), v_mul(T[kp], lam)))
                else:
                    ring.append(v_add(path[j], v_add(v_mul(lefts[k], a * r), v_mul(ups[k], b * r))))
            rings.append(ring)
        return rings
    sol = Solid(paint)
    outer = rings_for(radii)
    inner = None
    if bore:
        inner = rings_for([min(bore, r * 0.95) if r > 1e-6 else bore for r in radii])
    spans = range(N) if closed else range(N - 1)
    for k in spans:
        k2 = (k + 1) % N
        r0, r1 = outer[k], outer[k2]
        for i in range(n):
            j = (i + 1) % n
            sol.add([r0[i], r0[j], r1[j], r1[i]], paints[k])
        if inner:
            q0, q1 = inner[k], inner[k2]
            for i in range(n):
                j = (i + 1) % n
                sol.add([q1[i], q1[j], q0[j], q0[i]], paints[k])
    if not closed:
        ep = end_paints or (paints[0], paints[-1])
        if inner:
            for i in range(n):
                j = (i + 1) % n
                sol.add([outer[0][j], outer[0][i], inner[0][i], inner[0][j]], ep[0])
                sol.add([outer[-1][i], outer[-1][j], inner[-1][j], inner[-1][i]], ep[1])
        else:
            sol.add(list(reversed(outer[0])), ep[0])
            sol.add(list(outer[-1]), ep[1])
    return sol.fix()


def revolve(stations, axis_from=(0, 0, 0), axis=X, n=24, paint='pipe', up0=None, phase=None):
    """A solid of revolution: stations = [(distance along the axis, radius), ...] (radius 0 = a point).
    Two stations at the same distance make a step."""
    n = _sm(n)
    pts, rad = [], []
    last = None
    way = 1.0 if stations[-1][0] >= stations[0][0] else -1.0
    for x, r in stations:
        if last is not None and abs(x - last) < 1e-6:
            x = last + 0.02 * way
        pts.append(v_add(axis_from, v_mul(axis, x)))
        rad.append(max(0.0, r))
        last = x
    return sweep(pts, rad, up0=up0, n=n, paint=paint, phase=phase)


THICK = [0.0]       # the thinnest a rod may be (radius, mm): set from 'Thicken thin parts' at each build


def thk(r):
    return max(r, THICK[0])


def cyl(a, b, r, n=16, paint='pipe', up0=None, phase=None):
    n = _sm(n)
    r = thk(r)
    return sweep([a, b], [r, r], n=n, paint=paint, up0=up0, phase=phase)


def hexagon(a, b, across_flats, paint='bolt', up0=None):
    return sweep([a, b], [across_flats / 2.0 / math.cos(math.pi / 6)] * 2, n=6, paint=paint, up0=up0, phase=0.0)


def box(x0, x1, y0, y1, z0, z1, paint='steel'):
    sol = Solid(paint)
    p = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        sol.add([p[i] for i in f])
    return sol.fix()


def box_c(c, sx, sy, sz, paint='steel'):
    return box(c[0] - sx / 2, c[0] + sx / 2, c[1] - sy / 2, c[1] + sy / 2, c[2] - sz / 2, c[2] + sz / 2, paint)


def extrude(poly, d0, d1, axes='xzy', paint='steel'):
    """A flat outline poly [(p, q)] pushed out from d0 to d1. axes: which model axes p, q and the
    depth run along ('xzy' = p along x, q up z, depth along y)."""
    ix = {'x': 0, 'y': 1, 'z': 2}

    def pt(p, q, d):
        out = [0.0, 0.0, 0.0]
        out[ix[axes[0]]] = p
        out[ix[axes[1]]] = q
        out[ix[axes[2]]] = d
        return tuple(out)
    sol = Solid(paint)
    n = len(poly)
    sol.add([pt(p, q, d0) for p, q in poly])
    sol.add([pt(p, q, d1) for p, q in reversed(poly)])
    for i in range(n):
        (p0, q0), (p1, q1) = poly[i], poly[(i + 1) % n]
        sol.add([pt(p1, q1, d0), pt(p0, q0, d0), pt(p0, q0, d1), pt(p1, q1, d1)])
    return sol.fix()


def arc_pts(c, e1, e2, R, a0, a1, segs):
    return [v_add(c, v_add(v_mul(e1, R * math.cos(a0 + (a1 - a0) * i / segs)),
                           v_mul(e2, R * math.sin(a0 + (a1 - a0) * i / segs)))) for i in range(segs + 1)]


def torus(c, axis, R, r, n_big=32, n_small=10, a0=0.0, a1=None, paint='wheel'):
    """A ring (or part of one, from angle a0 to a1) of tube radius r round axis through c."""
    r = thk(r)
    e1 = perp_up(axis, X if abs(axis[0]) < 0.9 else Y)
    e2 = v_cross(axis, e1)
    if a1 is None:
        pts = arc_pts(c, e1, e2, R, 0.0, 2 * math.pi, n_big)[:-1]
        return sweep(pts, [r] * len(pts), n=n_small, closed=True, paint=paint, up0=axis)
    segs = max(3, int(n_big * abs(a1 - a0) / (2 * math.pi)) + 1)
    pts = arc_pts(c, e1, e2, R, a0, a1, segs)
    return sweep(pts, [r] * len(pts), n=n_small, paint=paint, up0=axis)


def dish(stations_r, depth, n_steps=6):
    """Stations for a dished end: from radius R down to a point, depth long (x from 0 to depth)."""
    out = []
    for i in range(n_steps + 1):
        a = (math.pi / 2) * i / n_steps
        out.append((depth * math.sin(a), stations_r * math.cos(a)))
    return out


def handwheel(c, axis, R, n_spokes=5, paint='wheel'):
    """A valve handwheel: rim, spokes and hub, square to axis, centred at c."""
    r = thk(max(2.5, R * 0.075))
    out = [torus(c, axis, R, r, n_big=36, n_small=8, paint=paint)]
    hub_r = max(r * 1.6, R * 0.16)
    out.append(cyl(v_add(c, v_mul(axis, -r * 1.4)), v_add(c, v_mul(axis, r * 1.4)), hub_r, n=12, paint=paint))
    e1 = perp_up(axis, X if abs(axis[0]) < 0.9 else Y)
    e2 = v_cross(axis, e1)
    for k in range(n_spokes):
        a = 2 * math.pi * k / n_spokes
        d = v_add(v_mul(e1, math.cos(a)), v_mul(e2, math.sin(a)))
        out.append(cyl(v_add(c, v_mul(d, hub_r * 0.8)), v_add(c, v_mul(d, R)), r * 0.75, n=6, paint=paint))
    return out


def rivet_ring(c, axis, R, n, size, paint='boiler'):
    """A row of rivet heads round a shell of radius R."""
    out = []
    e1 = perp_up(axis, Z if abs(axis[2]) < 0.9 else X)
    e2 = v_cross(axis, e1)
    for k in range(n):
        a = 2 * math.pi * k / n
        d = v_add(v_mul(e1, math.cos(a)), v_mul(e2, math.sin(a)))
        p = v_add(c, v_mul(d, R - size * 0.3))
        out.append(revolve([(0, size * 0.5), (size * 0.45, size * 0.42), (size * 0.75, 0.0)], p, d, n=8,
                           paint=paint))
    return out


# ---------------------------------------------------------------------------
# Pipe sizes, flanges and the 'features' along a pipe (flanged joints, welds, sockets, valves,
# end fittings). A feature is a run of (distance along, radius) knots that the pipe's outline
# follows - so a run with all its flanges and valve bodies is ONE smooth solid, with no faces
# lying on top of each other - plus the bits that stick out (bolts, valve bonnets, wheels).
# ---------------------------------------------------------------------------
def pipe_spec(v, idx=None, std=None):
    std = std or v.get('standard', 'uk')
    sizes = STANDARDS.get(std, STANDARDS['uk'])['sizes']
    i = int(v.get('size', 6) if idx is None else idx)
    i = max(0, min(len(sizes) - 1, i))
    lab, D, wall, F, T, bc, nb, bd = sizes[i]
    P = dict(label=lab, D=D, wall=wall, F=F, T=T, bc=bc, nb=nb, bd=bd, idx=i, std=std)
    P['R'] = D / 2.0
    P['F2'] = F / 2.0
    P['g'] = max(2.0, 0.012 * D)                       # the gasket between two flanges
    P['rg'] = bc / 2.0 - bd * 0.75                        # gasket's outside (inside the bolts)
    P['H'] = max(T * 1.2, 0.33 * D)                       # weld neck hub length
    P['rh'] = P['R'] + 0.45 * max(1.0, (bc / 2.0 - 0.95 * bd) - P['R'])   # hub at the flange
    P['nut_h'] = 0.85 * bd
    P['nut_af'] = 1.6 * bd
    P['stick'] = 0.5 * bd                                 # stud past the nut
    P['clear'] = max(P['H'], P['nut_h'] + P['stick'] + 6.0)    # bare pipe behind a flange
    return P


def _feat(knots, paints, **kw):
    d = dict(knots=knots, paints=paints, x0=knots[0][0], x1=knots[-1][0], bolts=[], tops=[], bare=True)
    d.update(kw)
    return d


def joint_feature(c, P, kind='flanged', fp='flange'):
    """A joint centred at c: a flange pair (weld neck flanges, gasket, bolts), a weld bead or a socket."""
    R = P['R']
    if kind == 'welded':
        b = max(1.2, 0.03 * P['D'])
        w = max(5.0, 0.08 * P['D'])
        return _feat([(c - w / 2, R), (c - w / 2, R + b), (c + w / 2, R + b), (c + w / 2, R)],
                     ['pipe', 'weld', 'pipe'], bare=False, kind='weld')
    if kind == 'screwed':
        rs = R + max(2.5, 0.12 * P['D'])
        ls = max(30.0, 0.9 * P['D'] + 15.0)
        return _feat([(c - ls / 2, R), (c - ls / 2, rs), (c + ls / 2, rs), (c + ls / 2, R)],
                     ['pipe', fp, 'pipe'], bare=False, kind='socket')
    g, T, H, F2, rh, rg = P['g'], P['T'], P['H'], P['F2'], P['rh'], P['rg']
    a, b = c - g / 2, c + g / 2
    k = [(a - T - P['clear'], R), (a - T - H, R), (a - T, rh), (a - T, F2), (a, F2), (a, rg), (b, rg),
         (b, F2), (b + T, F2), (b + T, rh), (b + T + H, R), (b + T + P['clear'], R)]
    p = ['pipe', fp, fp, fp, fp, 'gasket', fp, fp, fp, fp, 'pipe']
    return _feat(k, p, bolts=[(a - T, b + T)], kind='flange')


def half_flange(face, P, facing, fp='flange'):
    """One weld neck flange whose face is at `face`, facing +1 (towards +x) or -1."""
    R, T, H, F2, rh = P['R'], P['T'], P['H'], P['F2'], P['rh']
    if facing > 0:
        return [(face - T - P['clear'], R), (face - T - H, R), (face - T, rh), (face - T, F2), (face, F2)], \
               ['pipe', fp, fp, fp]
    return [(face, F2), (face + T, F2), (face + T, rh), (face + T + H, R), (face + T + P['clear'], R)], \
           [fp, fp, fp, 'pipe']


VALVE_BODIES = {     # (face to face as a part of the flange dia, + mm), body outline [(0..1, radius x F/2)]
    'gate': (0.95, 20.0, [(0.0, 0.55), (0.18, 0.74), (0.82, 0.74), (1.0, 0.55)]),
    'globe': (1.15, 30.0, [(0.0, 0.55), (0.1, 0.68), (0.25, 0.9), (0.5, 0.98), (0.75, 0.9), (0.9, 0.68),
                           (1.0, 0.55)]),
    'ball': (0.85, 20.0, [(0.0, 0.55), (0.12, 0.8), (0.88, 0.8), (1.0, 0.55)]),
    'check': (1.1, 30.0, [(0.0, 0.55), (0.12, 0.72), (0.88, 0.72), (1.0, 0.55)]),
    'strainer': (1.15, 30.0, [(0.0, 0.5), (0.15, 0.62), (0.85, 0.62), (1.0, 0.5)]),
    'trap': (1.1, 30.0, [(0.0, 0.5), (0.15, 0.6), (0.85, 0.6), (1.0, 0.5)]),
    'sight': (1.0, 30.0, [(0.0, 0.55), (0.15, 0.7), (0.85, 0.7), (1.0, 0.55)]),
    'circ': (1.25, 40.0, [(0.0, 0.55), (0.15, 0.72), (0.5, 0.85), (0.85, 0.72), (1.0, 0.55)]),
    'twin': (1.45, 60.0, [(0.0, 0.55), (0.12, 0.75), (0.5, 0.88), (0.88, 0.75), (1.0, 0.55)]),
    'vpump': (1.6, 80.0, [(0.0, 0.55), (0.2, 0.8), (0.8, 0.8), (1.0, 0.55)]),
    'dirtsep': (1.7, 60.0, [(0.0, 0.5), (0.1, 0.56), (0.9, 0.56), (1.0, 0.5)]),
}


def valve_length(kind, P):
    if kind == 'butterfly':
        return 0.18 * P['D'] + 35.0
    if kind == 'bellows':
        return 1.3 * P['F'] + 60.0
    if kind == 'tee':
        return 2.0 * (P['F2'] + 30.0)
    a, b, _o = VALVE_BODIES.get(kind, VALVE_BODIES['gate'])
    return a * P['F'] + b


def valve_feature(c, kind, P, mate_left=True, mate_right=True):
    """A flanged valve (or inline fitting) centred at c, with the pipe's own flanges bolted to it
    (mate_left/right). Its bonnet, stem and wheel are made later on the frame at c."""
    L = valve_length(kind, P)
    g, T, F2, R, H, rh, rg, cl = P['g'], P['T'], P['F2'], P['R'], P['H'], P['rh'], P['rg'], P['clear']
    a, b = c - L / 2, c + L / 2               # the valve's flange faces
    K, Pn = [], []

    def go(x, r, paint=None):
        if K:
            Pn.append(paint)
        K.append((x, r))
    bolts = []
    if kind == 'butterfly':
        rw = P['bc'] / 2.0 - P['bd'] * 0.65
        if mate_left:
            go(a - T - cl, R)
            go(a - T - H, R, 'pipe')
            go(a - T, rh, 'flange')
            go(a - T, F2, 'flange')
            go(a, F2, 'flange')
            go(a, rw, 'flange')
        else:
            go(a, rw * 0.9)
            go(a, rw, 'valve')
        go(b, rw, 'valve')
        if mate_right:
            go(b, F2, 'valve')
            go(b + T, F2, 'flange')
            go(b + T, rh, 'flange')
            go(b + T + H, R, 'flange')
            go(b + T + cl, R, 'pipe')
        else:
            go(b, rw * 0.9, 'valve')
        if mate_left and mate_right:
            bolts.append((a - T, b + T))
        return _check_knots(_feat(K, Pn, kind='valve', vkind=kind, L=L, bolts=bolts))
    if mate_left:
        go(a - g - T - cl, R)
        go(a - g - T - H, R, 'pipe')
        go(a - g - T, rh, 'flange')
        go(a - g - T, F2, 'flange')
        go(a - g, F2, 'flange')
        go(a - g, rg, 'flange')
        go(a, rg, 'gasket')
        go(a, F2, 'valve')
        bolts.append((a - g - T, a + T))
    else:
        go(a, F2 * 0.55)
        go(a, F2, 'valve')
        bolts.append((a, a + T))
    x0, x1 = a + T, b - T
    go(x0, F2, 'valve')
    if kind == 'bellows':
        rc = R * 1.25 + 8.0
        n_c = max(4, int(L / max(18.0, P['D'] * 0.14)))
        go(x0, R * 1.1, 'valve')
        for i in range(n_c * 2 + 1):
            t = i / float(n_c * 2)
            go(x0 + 12 + (x1 - x0 - 24) * t, rc if i % 2 else R * 1.08, 'valve')
        go(x1, R * 1.1, 'valve')
    else:
        if kind == 'tee':
            k_ = P['R'] * 1.06 / F2
            outline = [(0.0, k_), (1.0, k_)]
        else:
            _a, _b, outline = VALVE_BODIES.get(kind, VALVE_BODIES['gate'])
        for u, r in outline:
            go(x0 + (x1 - x0) * u, F2 * r, 'valve')
    go(x1, F2, 'valve')
    go(b, F2, 'valve')
    if mate_right:
        go(b, rg, 'valve')
        go(b + g, rg, 'gasket')
        go(b + g, F2, 'flange')
        go(b + g + T, F2, 'flange')
        go(b + g + T, rh, 'flange')
        go(b + g + T + H, R, 'flange')
        go(b + g + T + cl, R, 'pipe')
        bolts.append((b - T, b + g + T))
    else:
        go(b, F2 * 0.55, 'valve')
        bolts.append((b - T, b))
    if kind in PUMP_KINDS:
        Pn = [('pumpgreen' if p_ == 'valve' else p_) for p_ in Pn]
    return _check_knots(_feat(K, Pn, kind='valve', vkind=kind, L=L, bolts=bolts))


PUMP_KINDS = ('circ', 'twin', 'vpump')


def _check_knots(f):
    """Sanity: knots run forwards and there is one paint between each pair."""
    ks = f['knots']
    if len(f['paints']) != len(ks) - 1:
        raise ValueError("feature %s: %d knots, %d paints" % (f.get('kind'), len(ks), len(f['paints'])))
    for (x0, _r0), (x1, _r1) in zip(ks[:-1], ks[1:]):
        if x1 < x0 - 1e-6:
            raise ValueError("feature %s goes backwards" % f.get('kind'))
    return f


def end_feature(e, kind, P, at_start):
    """What finishes a run at distance e: a flange, blind flange, cap, or valve + blind flange.
    at_start: the run starts here (the fitting faces back along the run)."""
    R, g, T, F2, H, rh, rg, cl = P['R'], P['g'], P['T'], P['F2'], P['H'], P['rh'], P['rg'], P['clear']
    sgn = -1 if at_start else 1
    K, Pn = [], []

    def go(x, r, paint=None):
        if K:
            Pn.append(paint)
        K.append((x, r))

    def done(extra_bolts=(), **kw):
        # built facing +x and ending at 0; turned round for the start, and moved to e
        k2 = [(e + sgn * x, r) for x, r in K]
        p2 = list(Pn)
        if at_start:
            k2, p2 = list(reversed(k2)), list(reversed(p2))
        bl = [tuple(sorted((e + sgn * a, e + sgn * b))) for a, b in extra_bolts]
        return _check_knots(_feat(k2, p2, bolts=bl, **kw))
    if kind == 'flange':
        go(-T - cl, R)
        go(-T - H, R, 'pipe')
        go(-T, rh, 'flange')
        go(-T, F2, 'flange')
        go(0.0, F2, 'flange')
        return done(kind='endflange')
    if kind == 'blind':
        o = -T * 0.4                     # the blind flange's raised middle ends at the end of the line
        go(o - 2 * T - g - cl, R)
        go(o - 2 * T - g - H, R, 'pipe')
        go(o - 2 * T - g, rh, 'flange')
        go(o - 2 * T - g, F2, 'flange')
        go(o - T - g, F2, 'flange')
        go(o - T - g, rg, 'flange')
        go(o - T, rg, 'gasket')
        go(o - T, F2, 'flange')
        go(o, F2, 'flange')
        go(o, F2 * 0.35, 'flange')
        go(0.0, F2 * 0.35, 'flange')
        return done([(o - 2 * T - g, o)], kind='blind')
    if kind == 'cap':
        L = max(0.4 * P['D'], 15.0)
        go(-L - 10.0, R)
        go(-L, R, 'pipe')
        for i in range(1, 7):
            a = (math.pi / 2) * i / 6
            go(-L + L * math.sin(a), R * math.cos(a) if i < 6 else 0.0, 'flange')
        return done(kind='cap', bare=False)
    if kind == 'valve_blind':
        Lv = valve_length('gate', P)
        cv = -(Lv / 2 + g + T * 1.4)
        vf = valve_feature(cv, 'gate', P, mate_left=True, mate_right=False)
        K.extend(vf['knots'][:-1])
        Pn.extend(vf['paints'][:-1])
        b = cv + Lv / 2
        go(b, rg, 'valve')
        go(b + g, rg, 'gasket')
        go(b + g, F2, 'flange')
        go(b + g + T, F2, 'flange')
        go(b + g + T, F2 * 0.35, 'flange')
        go(b + g + T * 1.4, F2 * 0.35, 'flange')
        f = done(list(vf['bolts'][:1]) + [(b - T, b + g + T)], kind='valve', vkind='gate', L=Lv)
        f['vcentre'] = e + sgn * cv
        return f
    return None


# ---------------------------------------------------------------------------
# Bolts, and the parts of a valve above the pipe. Built on a local frame: x along the pipe,
# z up (the way the stem points), y across. Everything in mm.
# ---------------------------------------------------------------------------
def bolt_set(xa, xb, P):
    """Studs with a nut on each end, round the bolt circle, gripping from xa to xb."""
    out = []
    n, rb, bd = P['nb'], P['bc'] / 2.0, P['bd']
    nh, af, st = P['nut_h'], P['nut_af'], P['stick']
    for k in range(n):
        a = math.pi / n + 2 * math.pi * k / n
        y, z = rb * math.cos(a), rb * math.sin(a)
        out.append(cyl((xa - nh - st, y, z), (xb + nh + st, y, z), bd * 0.46, n=8, paint='bolt', up0=Z))
        out.append(hexagon((xa - nh, y, z), (xa, y, z), af, up0=Z))
        out.append(hexagon((xb, y, z), (xb + nh, y, z), af, up0=Z))
    return out


def valve_top(kind, P, wheel_rgb_key='wheel'):
    """The bonnet, stem and wheel (or lever) of a valve centred at the origin, stem up +z."""
    F2, T, D = P['F2'], P['T'], P['D']
    out = []
    small_nuts = lambda zc, rr, n, size: [hexagon((rr * math.cos(2 * math.pi * k / n + 0.3),
                                                   rr * math.sin(2 * math.pi * k / n + 0.3), zc),
                                                  (rr * math.cos(2 * math.pi * k / n + 0.3),
                                                   rr * math.sin(2 * math.pi * k / n + 0.3), zc + size * 0.8),
                                                  size * 1.6, up0=X) for k in range(n)]
    if kind == 'gate':
        zb = 0.95 * F2
        out.append(cyl((0, 0, 0.3 * F2), (0, 0, zb), 0.42 * F2, n=20, paint='valve'))
        out.append(revolve([(zb, 0.62 * F2), (zb + 0.7 * T, 0.62 * F2), (zb + 0.7 * T, 0.42 * F2),
                            (1.7 * F2, 0.3 * F2), (1.85 * F2, 0.3 * F2), (1.85 * F2, 0.0)], axis=Z, n=20,
                           paint='valve'))
        out += small_nuts(zb + 0.7 * T, 0.53 * F2, 6, max(4.0, P['bd'] * 0.55))
        yt, ytk = 2.9 * F2, 0.14 * F2
        for sx in (-1, 1):
            out.append(box_c((sx * 0.3 * F2, 0, (1.82 * F2 + yt) / 2), 0.11 * F2, 0.2 * F2, yt - 1.82 * F2,
                             paint='valve'))
        out.append(box_c((0, 0, yt + ytk / 2), 0.75 * F2, 0.24 * F2, ytk, paint='valve'))
        out.append(hexagon((0, 0, yt + ytk), (0, 0, yt + ytk + 0.12 * F2), 0.3 * F2, paint='brass', up0=X))
        rw = max(55.0, 0.8 * F2)
        zw = yt + ytk + 0.2 * F2
        out.append(cyl((0, 0, 1.85 * F2), (0, 0, zw + 0.75 * F2), max(3.0, 0.065 * F2), n=10, paint='bolt'))
        out += handwheel((0, 0, zw), Z, rw, 5, paint=wheel_rgb_key)
    elif kind == 'globe':
        zb = 0.85 * F2
        out.append(cyl((0, 0, 0.3 * F2), (0, 0, zb), 0.48 * F2, n=20, paint='valve'))
        out.append(revolve([(zb, 0.64 * F2), (zb + 0.7 * T, 0.64 * F2), (zb + 0.7 * T, 0.4 * F2),
                            (1.85 * F2, 0.3 * F2), (1.85 * F2, 0.2 * F2), (2.2 * F2, 0.2 * F2), (2.2 * F2, 0.0)],
                           axis=Z, n=20, paint='valve'))
        out += small_nuts(zb + 0.7 * T, 0.55 * F2, 6, max(4.0, P['bd'] * 0.55))
        zw = 2.35 * F2
        out.append(cyl((0, 0, 2.1 * F2), (0, 0, zw + 0.3 * F2), max(3.0, 0.065 * F2), n=10, paint='bolt'))
        out += handwheel((0, 0, zw), Z, max(45.0, 0.65 * F2), 5, paint=wheel_rgb_key)
    elif kind == 'ball':
        zt = 0.95 * F2
        out.append(cyl((0, 0, 0.3 * F2), (0, 0, zt), 0.26 * F2, n=16, paint='valve'))
        out.append(box_c((0, 0, zt + 0.04 * F2), 0.5 * F2, 0.5 * F2, 0.08 * F2, paint='valve'))
        out.append(hexagon((0, 0, zt + 0.08 * F2), (0, 0, zt + 0.22 * F2), 0.22 * F2, paint='bolt', up0=X))
        lv = max(120.0, 2.2 * F2)
        out.append(box(-0.15 * F2, lv, -0.07 * F2, 0.07 * F2, zt + 0.22 * F2, zt + 0.3 * F2, paint=wheel_rgb_key))
        out.append(cyl((lv * 0.55, 0, zt + 0.26 * F2), (lv + 0.02 * F2, 0, zt + 0.26 * F2), 0.1 * F2, n=10,
                       paint=wheel_rgb_key))
    elif kind == 'butterfly':
        rw = P['bc'] / 2.0 - P['bd'] * 0.65
        zt = 1.35 * F2
        out.append(cyl((0, 0, rw * 0.85), (0, 0, zt), 0.2 * F2, n=16, paint='valve'))
        out.append(cyl((0, 0, -rw * 0.85), (0, 0, -rw - 0.12 * F2), 0.16 * F2, n=16, paint='valve'))
        out.append(box_c((0, 0, zt + 0.03 * F2), 0.55 * F2, 0.55 * F2, 0.06 * F2, paint='valve'))
        if D <= 170:
            # lever over a notched quadrant
            q = [(0.0, 0.0)] + [(0.95 * F2 * math.cos(a), 0.95 * F2 * math.sin(a))
                                for a in [math.radians(d) for d in range(-10, 101, 10)]]
            out.append(extrude(q, zt + 0.06 * F2, zt + 0.1 * F2, axes='xyz', paint='valve'))
            out.append(cyl((0, 0, zt + 0.05 * F2), (0, 0, zt + 0.14 * F2), 0.1 * F2, n=12, paint='valve'))
            out.append(box(-0.1 * F2, 1.7 * F2, -0.07 * F2, 0.07 * F2, zt + 0.12 * F2, zt + 0.2 * F2,
                           paint=wheel_rgb_key))
            out.append(cyl((1.1 * F2, 0, zt + 0.16 * F2), (1.75 * F2, 0, zt + 0.16 * F2), 0.09 * F2, n=10,
                           paint=wheel_rgb_key))
        else:
            # gearbox with a handwheel on its side
            out.append(box_c((0.1 * F2, 0, zt + 0.32 * F2), 0.9 * F2, 0.6 * F2, 0.52 * F2, paint='valve'))
            out.append(cyl((0.25 * F2, 0.3 * F2, zt + 0.32 * F2), (0.25 * F2, 0.75 * F2, zt + 0.32 * F2),
                           0.05 * F2, n=10, paint='bolt'))
            out += handwheel((0.25 * F2, 0.75 * F2, zt + 0.32 * F2), Y, 0.55 * F2, 5, paint=wheel_rgb_key)
    elif kind == 'check':
        zc = 0.7 * F2
        out.append(cyl((0, 0, 0.3 * F2), (0, 0, zc), 0.55 * F2, n=20, paint='valve'))
        out.append(revolve([(zc, 0.7 * F2), (zc + 0.9 * T, 0.7 * F2), (zc + 0.9 * T, 0.5 * F2),
                            (zc + 0.9 * T + 0.1 * F2, 0.35 * F2), (zc + 0.9 * T + 0.1 * F2, 0.0)], axis=Z, n=20,
                           paint='valve'))
        out += small_nuts(zc + 0.9 * T, 0.6 * F2, 8, max(4.0, P['bd'] * 0.55))
        out.append(cyl((-0.3 * F2, -0.62 * F2, 0.5 * F2), (-0.3 * F2, 0.62 * F2, 0.5 * F2), 0.11 * F2, n=10,
                       paint='valve'))
    elif kind == 'strainer':
        a = math.radians(45)
        d = (math.cos(a), 0.0, -math.sin(a))
        L = 1.05 * F2
        out.append(revolve([(0.0, 0.42 * F2), (L, 0.42 * F2), (L, 0.5 * F2), (L + 0.6 * T, 0.5 * F2),
                            (L + 0.6 * T, 0.18 * F2), (L + 0.6 * T + 0.12 * F2, 0.18 * F2),
                            (L + 0.6 * T + 0.12 * F2, 0.0)], axis_from=(-0.2 * F2, 0, 0), axis=d, n=18,
                           paint='valve'))
    elif kind == 'trap':
        # an inverted bucket body hanging under the pipe, with a bolted bottom cap
        zb = -1.6 * F2
        out.append(revolve([(0.0, 0.55 * F2), (-1.2 * F2, 0.62 * F2), (zb, 0.62 * F2), (zb, 0.72 * F2),
                            (zb - 0.6 * T, 0.72 * F2), (zb - 0.6 * T, 0.4 * F2), (zb - 0.6 * T - 0.15 * F2, 0.4 * F2),
                            (zb - 0.6 * T - 0.15 * F2, 0.0)], axis=Z, n=20, paint='valve'))
        out += small_nuts(zb - 0.6 * T - max(4.0, P['bd'] * 0.55) * 0.8, 0.66 * F2, 6, max(4.0, P['bd'] * 0.55))
    elif kind == 'sight':
        # round windows in both sides
        for sy in (-1, 1):
            out.append(revolve([(0.55 * F2, 0.38 * F2), (0.78 * F2, 0.38 * F2), (0.78 * F2, 0.28 * F2),
                                (0.8 * F2, 0.28 * F2), (0.8 * F2, 0.0)], axis=(0.0, float(sy), 0.0), n=18,
                               paint='valve'))
            out.append(cyl((0, sy * 0.78 * F2, 0), (0, sy * 0.805 * F2, 0), 0.26 * F2, n=18, paint='glass'))
    elif kind in ('circ', 'twin'):
        # an inline circulating pump: the volute on the pipe, the motor out to the side with its fins,
        # and the control box with its display on the end (two heads side by side on a twin pump)
        heads = (0.0,) if kind == 'circ' else (-0.42 * F2, 0.42 * F2)
        rm = 0.48 * F2 if kind == 'circ' else 0.4 * F2
        for xh in heads:
            out.append(revolve([(0.0, 0.62 * F2), (0.75 * F2, 0.62 * F2), (0.82 * F2, rm * 1.1), (0.9 * F2, rm * 1.1),
                                (0.9 * F2, 0.0)], axis_from=(xh, 0.0, 0.0), axis=Y, n=28, paint='pumpgreen', up0=Z))
            st = [(0.9 * F2, 0.0), (0.9 * F2, rm)]
            nf = 6
            for k in range(nf):
                y0 = 0.95 * F2 + k * 0.16 * F2
                st += [(y0, rm), (y0, rm * 1.07), (y0 + 0.05 * F2, rm * 1.07), (y0 + 0.05 * F2, rm)]
            ye = 0.95 * F2 + nf * 0.16 * F2
            st += [(ye, rm), (ye, 0.0)]
            out.append(revolve(st, axis_from=(xh, 0.0, 0.0), axis=Y, n=28, paint='pumpgreen', up0=Z))
            bw = 2.0 * rm * 1.05
            out.append(box(xh - bw / 2, xh + bw / 2, ye - 2.0, ye + 0.5 * F2, -bw / 2, bw / 2, paint='rubber'))
            out.append(box(xh - bw * 0.35, xh + bw * 0.35, ye + 0.5 * F2 - 1.0, ye + 0.5 * F2 + 3.0, -bw * 0.05,
                           bw * 0.35, paint='glass'))                                # the display
            for kk, col in enumerate(('pumpgreen', 'wheel')):
                out.append(cyl((xh - bw * 0.25 + kk * bw * 0.15, ye + 0.5 * F2, -bw * 0.25),
                               (xh - bw * 0.25 + kk * bw * 0.15, ye + 0.5 * F2 + 5.0, -bw * 0.25), 6.0, n=8,
                               paint=col, up0=Z))                                    # buttons / lights
            out.append(cyl((xh, ye + 0.2 * F2, -bw / 2), (xh, ye + 0.2 * F2, -bw / 2 - 30.0), 12.0, n=8,
                           paint='rubber'))                                          # cable gland
        if kind == 'twin':
            out.append(box(-0.25 * F2, 0.25 * F2, -0.3 * F2, 0.3 * F2, 0.5 * F2, 0.85 * F2, paint='pumpgreen'))  # flap
        out = [so.mapped(lambda p: (p[0], -p[1], p[2])) for so in out]       # the heads to the front
    elif kind == 'vpump':
        # a vertical inline pump: lantern (motor stool) up off the body, the motor standing on it
        zs, zm = 0.8 * F2, 1.6 * F2
        out.append(cyl((0, 0, 0.3 * F2), (0, 0, zs), 0.55 * F2, n=28, paint='pumpgreen'))
        out.append(revolve([(zs, 0.62 * F2), (zs + 0.08 * F2, 0.62 * F2), (zs + 0.08 * F2, 0.4 * F2), (zm - 0.08 * F2, 0.4 * F2),
                            (zm - 0.08 * F2, 0.62 * F2), (zm, 0.62 * F2), (zm, 0.0)], axis=Z, n=28, paint='pumpgreen'))
        out.append(box(-0.25 * F2, 0.25 * F2, -0.45 * F2, -0.38 * F2, zs + 0.15 * F2, zm - 0.15 * F2, paint='guard'))
        rm = 0.6 * F2
        st = [(zm, 0.0), (zm, rm * 0.9), (zm + 0.1 * F2, rm)]
        for k in range(8):
            z0 = zm + 0.15 * F2 + k * 0.22 * F2
            st += [(z0, rm), (z0, rm * 1.06), (z0 + 0.06 * F2, rm * 1.06), (z0 + 0.06 * F2, rm)]
        zt = zm + 0.15 * F2 + 8 * 0.22 * F2
        st += [(zt, rm), (zt + 0.4 * F2, rm * 0.95), (zt + 0.45 * F2, rm * 0.6), (zt + 0.45 * F2, 0.0)]
        out.append(revolve(st, axis=Z, n=32, paint='motor'))
        out.append(box(rm * 0.85, rm * 1.45, -0.3 * F2, 0.3 * F2, zm + 0.6 * F2, zm + 1.1 * F2, paint='motor'))
        out.append(torus((0.0, 0.0, zt + 0.45 * F2 + 0.15 * F2), X, 0.12 * F2, 0.03 * F2 + 3.0, n_big=16, n_small=6,
                         paint='steel'))                                              # lifting eye
    elif kind == 'dirtsep':
        # a dirt / air separator: an upright vessel the pipe runs through, air vent on top, drain cock below
        Rv = 0.75 * F2
        hz = 1.5 * F2
        st = [(-hz - 0.35 * Rv, 0.0)]
        for i in range(1, 7):
            a = (math.pi / 2) * (1 - i / 6.0)
            st.append((-hz - 0.35 * Rv * math.sin(a), Rv * math.cos(a)))
        for i in range(0, 7):
            a = (math.pi / 2) * i / 6.0
            st.append((hz + 0.35 * Rv * math.sin(a), Rv * math.cos(a) if i < 6 else 0.0))
        out.append(revolve(st, axis=Z, n=32, paint='valve'))
        out.append(cyl((0, 0, hz + 0.3 * Rv), (0, 0, hz + 0.35 * Rv + 60.0), 14.0, n=10, paint='brass'))
        out.append(revolve([(0.0, 24.0), (45.0, 24.0), (55.0, 12.0), (55.0, 0.0)], axis_from=(0.0, 0.0, hz + 0.35 * Rv + 60.0),
                           axis=Z, n=12, paint='brass'))                             # automatic air vent
        out.append(cyl((0, 0, -hz - 0.3 * Rv), (0, 0, -hz - 0.35 * Rv - 70.0), 14.0, n=10, paint='brass'))
        out.append(box_c((0, 0, -hz - 0.35 * Rv - 90.0), 36.0, 36.0, 40.0, paint='brass'))
        out.append(box(-4.0, 4.0, 0.0, 90.0, -hz - 0.35 * Rv - 96.0, -hz - 0.35 * Rv - 84.0, paint='wheel'))  # drain lever
    elif kind == 'bellows':
        L = valve_length('bellows', P)
        rr = P['F2'] * 0.94
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            y, z = rr * math.cos(a), rr * math.sin(a)
            out.append(cyl((-L / 2 - P['T'] - 20, y, z), (L / 2 + P['T'] + 20, y, z), P['bd'] * 0.45, n=8,
                           paint='bolt', up0=Z))
            for xx in (-L / 2 - P['T'], L / 2 + P['T']):
                s_ = -1 if xx < 0 else 1
                out.append(hexagon((xx, y, z), (xx + s_ * P['nut_h'], y, z), P['nut_af'], up0=Z))
            for xx in (-L / 2 + P['T'], L / 2 - P['T']):
                out.append(box_c((xx, y * 1.0, z * 1.0), P['T'] * 0.9, P['bd'] * 2.2, P['bd'] * 2.2, paint='valve'))
    return out


def thermometer_assembly(top_z, side=Y, dial_r=40.0):
    """A dial thermometer in its pocket on top of a pipe (local frame, the pipe along x), dial facing side."""
    out = []
    z = top_z
    out.append(revolve([(z - 8.0, 16.0), (z + 18.0, 16.0), (z + 18.0, 0.0)], axis=Z, n=6, paint='brass', phase=0.0))
    out.append(cyl((0, 0, z + 18.0), (0, 0, z + 70.0), 7.0, n=8, paint='chrome'))
    zg = z + 70.0 + dial_r
    back = v_mul(side, -dial_r * 0.3)
    front = v_mul(side, dial_r * 0.3)
    out.append(sweep([v_add((0, 0, zg), back), v_add((0, 0, zg), front)], [dial_r, dial_r], n=24,
                     paint='chrome', end_paints=('chrome', 'dial'), up0=Z))
    out.append(torus(v_add((0, 0, zg), front), side, dial_r - 1.5, 3.0, n_big=24, n_small=6, paint='chrome'))
    out.append(box_c(v_add((0, 0, zg), v_mul(side, dial_r * 0.32)), 4.0, 2.0, dial_r * 1.2, paint='wheel').mapped(
        lambda q, c=v_add((0, 0, zg), v_mul(side, dial_r * 0.32)): v_add(c, rotate(v_sub(q, c), side, 0.7))))
    return out


def gauge_assembly(top_z, side=Y, dial_r=50.0, paint_case='steel'):
    """A pressure gauge on a syphon (pigtail) and cock, standing on a pipe whose top is at top_z
    (local frame, the pipe along x). The dial faces `side`."""
    out = []
    z = top_z
    out.append(cyl((0, 0, z - 6.0), (0, 0, z + 22.0), 9.0, n=10, paint='brass'))
    out.append(hexagon((0, 0, z + 22.0), (0, 0, z + 38.0), 24.0, paint='brass', up0=X))
    # the pigtail: a full turn in the xz plane
    out.append(torus((0, 0, z + 38.0 + 26.0), Y, 22.0, 5.0, n_big=20, n_small=8, paint='brass'))
    out.append(cyl((0, 0, z + 36.0), (0, 0, z + 44.0), 5.0, n=8, paint='brass'))
    # cock
    zc = z + 100.0
    out.append(cyl((0, 0, z + 86.0), (0, 0, zc + 25.0), 6.0, n=8, paint='brass'))
    out.append(box_c((0, 0, zc), 22.0, 22.0, 26.0, paint='brass'))
    out.append(box(-2.0, 45.0, -3.0, 3.0, zc + 13.0, zc + 18.0, paint='brass'))
    # the gauge case, its dial facing out
    zg = zc + 25.0 + dial_r
    out.append(cyl((0, 0, zc + 13.0), (0, 0, zg - dial_r + 4.0), 8.0, n=8, paint='brass'))
    back = v_mul(side, -dial_r * 0.35)
    front = v_mul(side, dial_r * 0.35)
    out.append(sweep([v_add((0, 0, zg), back), v_add((0, 0, zg), front)], [dial_r, dial_r], n=24,
                     paint=paint_case, end_paints=(paint_case, 'dial'), up0=Z))
    out.append(torus(v_add((0, 0, zg), front), side, dial_r - 1.5, 3.0, n_big=24, n_small=6, paint='brass'))
    return out


# ---------------------------------------------------------------------------
# The centre line of a run: straights joined by bends (arcs)
# ---------------------------------------------------------------------------
class Centreline:
    def __init__(self, pts):
        self.pts = [tuple(p) for p in pts]
        self.s = [0.0]
        for a, b in zip(self.pts[:-1], self.pts[1:]):
            self.s.append(self.s[-1] + v_len(v_sub(b, a)))
        self.L = self.s[-1]
        self.arcs = []          # (s0, s1, radius) of each bend
        self.spans = []         # (s0, s1, direction) of each straight

    def _seg(self, s):
        import bisect
        k = bisect.bisect_right(self.s, s) - 1
        return max(0, min(len(self.pts) - 2, k))

    def point_at(self, s):
        k = self._seg(s)
        ds = self.s[k + 1] - self.s[k]
        t = 0.0 if ds < 1e-12 else (s - self.s[k]) / ds
        return v_lerp(self.pts[k], self.pts[k + 1], max(0.0, min(1.0, t)))

    def tangent_at(self, s):
        k = self._seg(s)
        return v_norm(v_sub(self.pts[k + 1], self.pts[k]))

    def on_arc(self, s, tol=1e-6):
        return any(a - tol <= s <= b + tol for a, b, _r in self.arcs)


def make_centreline(points, bend_r_fn):
    """Straight lines through points, each corner rounded into a bend of radius bend_r_fn(i, angle)
    (0 = a sharp mitred corner). Returns the Centreline and a note list."""
    pts = [tuple(p) for p in points]
    notes = []
    n = len(pts)
    d = [v_norm(v_sub(pts[i + 1], pts[i])) for i in range(n - 1)]
    ln = [v_len(v_sub(pts[i + 1], pts[i])) for i in range(n - 1)]
    want = [0.0] * n                    # the trim at each corner
    ang = [0.0] * n
    rad = [0.0] * n
    for i in range(1, n - 1):
        c = max(-1.0, min(1.0, v_dot(d[i - 1], d[i])))
        th = math.acos(c)
        ang[i] = th
        if th < math.radians(0.5):
            continue
        if th > math.radians(170):
            notes.append("a corner turns right back on itself, so it's left sharp")
            continue
        r = bend_r_fn(i, th)
        rad[i] = r
        want[i] = r * math.tan(th / 2)
    # each straight can only give so much to the bends at its two ends
    for _it in range(3):
        for k in range(n - 1):
            need = want[k] + want[k + 1]
            room = ln[k] * 0.98
            if need > room and need > 1e-9:
                f = room / need
                want[k] *= f
                want[k + 1] *= f
    out = [pts[0]]
    arcs = []
    for i in range(1, n - 1):
        t = want[i]
        th = ang[i]
        if t < 1e-6 or th < math.radians(0.5) or th > math.radians(170):
            out.append(pts[i])
            continue
        r = t / math.tan(th / 2)
        if r < rad[i] * 0.999:
            notes.append("a bend was made tighter to fit its short straight")
        A = v_sub(pts[i], v_mul(d[i - 1], t))
        B = v_add(pts[i], v_mul(d[i], t))
        ax = v_norm(v_cross(d[i - 1], d[i]))
        inward = v_norm(v_sub(d[i], d[i - 1]))
        C = v_add(pts[i], v_mul(inward, r / math.cos(th / 2)))
        segs = max(3, int(math.ceil(th / math.radians(7.5))))
        rel = v_sub(A, C)
        arc = [v_add(C, rotate(rel, ax, th * k / segs)) for k in range(segs + 1)]
        arc[-1] = B
        out.append(A)
        arcs.append((len(out) - 1, len(out) - 1 + segs, r))
        out.extend(arc[1:])
    out.append(pts[-1])
    # drop points on top of each other
    clean = [out[0]]
    remap = {0: 0}
    for j, p in enumerate(out[1:], 1):
        if v_len(v_sub(p, clean[-1])) > 1e-6:
            clean.append(p)
        remap[j] = len(clean) - 1
    C_ = Centreline(clean)
    for a, b, r in arcs:
        C_.arcs.append((C_.s[remap[a]], C_.s[remap[b]], r))
    # the straights between the bends
    edges = [0.0]
    for a, b, _r in C_.arcs:
        edges += [a, b]
    edges.append(C_.L)
    for k in range(0, len(edges), 2):
        s0, s1 = edges[k], edges[k + 1]
        if s1 - s0 > 1e-6:
            C_.spans.append((s0, s1, C_.tangent_at((s0 + s1) / 2)))
    return C_, notes


def profile_rings(C, base_r, features, base_paint, bands=(), arc_r=None, extra=()):
    """The rings the pipe is swept through: [(s, radius, paint of the stretch after it)].
    features must not overlap; bands: [(s0, s1, paint)]; extra: [(s, r)] raised bits (cladding)."""
    feats = sorted(features, key=lambda f: f['x0'])

    def in_feat(s, strict=True):
        for f in feats:
            if (f['x0'] < s < f['x1']) if strict else (f['x0'] <= s <= f['x1']):
                return f
        return None

    def base_at(s):
        if arc_r is not None and C.on_arc(s):
            return arc_r
        return base_r
    ev = []                   # (s, order, r, paint_after)
    for s in C.s:
        if not in_feat(s) and not ((s < 1e-6 or s > C.L - 1e-6) and in_feat(s, strict=False)):
            ev.append((s, 0, base_at(s), None))
    for f in feats:
        ks, ps = f['knots'], f['paints']
        b0, b1 = base_at(f['x0']), base_at(f['x1'])
        if abs(ks[0][1] - b0) > 1e-6 and f['x0'] > 1e-6:
            ev.append((f['x0'], -1, b0, None))
        for i, (x, r) in enumerate(ks):
            ev.append((x, i + 1, r, ps[i] if i < len(ps) else None))
        if abs(ks[-1][1] - b1) > 1e-6 and f['x1'] < C.L - 1e-6:
            ev.append((f['x1'], 10000, b1, None))
    for s0, s1, _p in bands:
        for s in (s0, s1):
            if not in_feat(s, strict=False):
                ev.append((s, 0, base_at(s), None))
    for s, r in extra:
        if not in_feat(s, strict=False):
            ev.append((s, 5, r, None))
    ev = [e for e in ev if -1e-6 <= e[0] <= C.L + 1e-6]
    ev.sort(key=lambda e: (round(e[0], 6), e[1]))
    rings = []
    last = None
    for s, _o, r, p in ev:
        if last is not None and s <= last + 1e-6:
            if rings and abs(rings[-1][1] - r) < 1e-6:
                if p is not None:
                    rings[-1] = (rings[-1][0], r, p)
                continue
            s = last + 0.02
        rings.append((s, r, p))
        last = s
    out = []
    for k, (s, r, p) in enumerate(rings):
        if p is None and k < len(rings) - 1:
            m = (s + rings[k + 1][0]) / 2
            p = base_paint
            for b0, b1, bp in bands:
                if b0 <= m <= b1:
                    p = bp
        out.append((min(s, C.L), r, p or base_paint))
    return out


def sweep_rings(C, rings, n=24, bore=None, up0=Z):
    n = _sm(n)
    path = [C.point_at(s) for s, _r, _p in rings]
    radii = [r for _s, r, _p in rings]
    paints = [p for _s, _r, p in rings[:-1]]
    return sweep(path, radii, paints, up0=up0, n=n, bore=bore)


def frame_at(C, s, side=None):
    """origin, along, across, up at distance s: up is as near straight up as it can be (on an
    upright pipe it points to `side`)."""
    o = C.point_at(s)
    ex = C.tangent_at(s)
    if abs(ex[2]) > 0.95:
        ez = perp_up(ex, side or X)
    else:
        ez = perp_up(ex, Z)
    ey = v_cross(ez, ex)
    return o, ex, ey, ez


def place_at(C, s, solids, side=None):
    o, ex, ey, ez = frame_at(C, s, side)
    return [so.mapped(frame_fn(o, ex, ey, ez)) for so in solids]


# ---------------------------------------------------------------------------
# Supports (built with the pipe along x through the origin, y across, z up)
# ---------------------------------------------------------------------------
def _h_section(b, d):
    tf, tw = max(3.0, 0.11 * b), max(2.5, 0.07 * b)
    return [(-b / 2, -d / 2), (b / 2, -d / 2), (b / 2, -d / 2 + tf), (tw / 2, -d / 2 + tf), (tw / 2, d / 2 - tf),
            (b / 2, d / 2 - tf), (b / 2, d / 2), (-b / 2, d / 2), (-b / 2, d / 2 - tf), (-tw / 2, d / 2 - tf),
            (-tw / 2, -d / 2 + tf), (-b / 2, -d / 2 + tf)]


def _saddle(ro, zb, bw, paint='steel'):
    w = ro * 0.866
    arc = [(ro * math.cos(math.radians(a)), ro * math.sin(math.radians(a))) for a in range(-30, -151, -10)]
    poly = [(-w, zb), (w, zb)] + arc
    return extrude(poly, -bw / 2, bw / 2, axes='yzx', paint=paint)


def _ubolt(ro, z_plate, paint='galv'):
    rr = max(3.0, 0.035 * ro * 2)
    R = ro + rr
    out = [torus((0, 0, 0), X, R, rr, n_big=24, n_small=8, a0=0.0, a1=math.pi, paint=paint)]
    for sy in (-1, 1):
        out.append(cyl((0, sy * R, 0), (0, sy * R, z_plate - rr * 3.2), rr, n=8, paint=paint))
        out.append(hexagon((0, sy * R, z_plate - rr * 2.2), (0, sy * R, z_plate), rr * 3.4, paint=paint, up0=X))
    return out


def support_solids(kind, ro, zg, v, along=1.0):
    """One support for a level pipe of outside radius ro; the ground is zg below... (local z of the
    ground). Returns [] when there's no room."""
    out = []
    b = max(80.0, min(260.0, 0.9 * ro + 40.0))
    hs = max(25.0, 0.25 * ro)
    tp = max(10.0, 0.06 * b)
    tb = max(12.0, 0.07 * b)
    zb = -ro - hs
    if kind in ('stands', 'rack', 'sleepers') and zb - tp - zg < 60.0:
        return []
    if kind == 'stands':
        out.append(_saddle(ro, zb, max(60.0, 0.7 * b)))
        out.append(box(-0.65 * b, 0.65 * b, -0.65 * b, 0.65 * b, zb - tp, zb))
        out.append(extrude(_h_section(b, b), zg + tb, zb - tp, axes='xyz'))
        out.append(box(-b, b, -b, b, zg, zg + tb))
        for sx in (-1, 1):
            for sy in (-1, 1):
                out.append(hexagon((sx * 0.75 * b, sy * 0.75 * b, zg + tb), (sx * 0.75 * b, sy * 0.75 * b,
                                                                             zg + tb + 0.09 * b), 0.14 * b, up0=X))
        out += _ubolt(ro, zb - tp)
    elif kind == 'rack':
        W = max(900.0, 5.0 * ro + 400.0)
        out.append(_saddle(ro, zb, max(60.0, 0.7 * b)))
        out.append(extrude([(x_, z_ + zb - b / 2) for x_, z_ in _h_section(b, b)], -W / 2 - b / 2, W / 2 + b / 2,
                           axes='xzy'))
        for sy in (-1, 1):
            yc = sy * W / 2
            out.append(extrude([(x_, y_ + yc) for x_, y_ in _h_section(b, b)], zg + tb, zb - b, axes='xyz'))
            out.append(box(-b, b, yc - b, yc + b, zg, zg + tb))
            kb = min(0.3 * W, max(150.0, (zb - b - zg) * 0.3))
            out.append(cyl((0, yc - sy * b * 0.45, zb - b - kb), (0, yc - sy * (b * 0.45 + kb), zb - b), 0.06 * b,
                           n=8))
        out += _ubolt(ro, zb)
    elif kind == 'hangers':
        rb = max(3.0, 0.05 * ro + 2.0)
        hh = max(200.0, float(v.get('hang_h', 600.0)))
        rod = max(5.0, 0.06 * ro + 3.0)
        out.append(torus((0, 0, 0), X, ro + rb, rb, n_big=28, n_small=8, paint='galv'))
        out.append(box_c((0, 0, ro + 2 * rb + 8), 3 * rod, 4 * rod, 16, paint='galv'))
        zt = ro + hh
        out.append(cyl((0, 0, ro + 2 * rb + 16), (0, 0, zt), rod, n=8, paint='galv'))
        zm = (ro + zt) / 2
        out.append(hexagon((0, 0, zm - 0.08 * hh), (0, 0, zm + 0.08 * hh), rod * 3.2, paint='galv', up0=X))
        out.append(box(-75, 75, -75, 75, zt, zt + 12))
        if v.get('hang_beam', True):
            bb = 120.0
            out.append(extrude([(x_, z_ + zt + 12 + bb / 2) for x_, z_ in _h_section(bb, bb)], -400, 400,
                               axes='xzy'))
    elif kind == 'wall':
        s = 1.0 if v.get('wall_side', 'left') == 'left' else -1.0
        wo = max(ro + 60.0, float(v.get('wall_off', 300.0)))
        a = max(50.0, 0.5 * ro)
        t = max(5.0, 0.1 * a)
        L = [(-a / 2, 0), (a / 2, 0), (a / 2, -t), (-a / 2 + t, -t), (-a / 2 + t, -a), (-a / 2, -a)]
        L = [(x_, z_ + zb) for x_, z_ in L]
        y_far = -s * (ro + 40.0)
        out.append(extrude(L, min(y_far, s * wo), max(y_far, s * wo), axes='xzy'))
        out.append(box(-0.8 * a, 0.8 * a, min(s * wo, s * (wo - 10)), max(s * wo, s * (wo - 10)),
                       zb - 2.4 * a, zb + 0.2 * a))
        out.append(cyl((0, s * (wo - 10), zb - 2.1 * a), (0, s * (wo - 0.55 * (wo + ro)), zb - a * 0.8), t * 1.2,
                       n=8))
        out.append(_saddle(ro, zb, max(50.0, 0.6 * a)))
        out += _ubolt(ro, zb)
    elif kind == 'sleepers':
        lx = max(250.0, 1.6 * ro)
        ly = max(400.0, 3.0 * ro)
        out.append(box(-lx / 2, lx / 2, -ly / 2, ly / 2, zg, zb - tp, paint='concrete'))
        out.append(box(-0.6 * b, 0.6 * b, -0.6 * b, 0.6 * b, zb - tp, zb))
        out.append(_saddle(ro, zb, max(60.0, 0.7 * b)))
        out += _ubolt(ro, zb - tp)
    return out


def riser_clamp(ro, v):
    """A clamp round an upright pipe (local x up the pipe), with its arms to the wall if it has one."""
    out = []
    rb = max(3.0, 0.05 * ro + 2.0)
    out.append(torus((0, 0, 0), X, ro + rb, rb * 1.2, n_big=28, n_small=8, paint='galv'))
    for sy in (-1, 1):
        out.append(box_c((0, sy * (ro + rb * 2 + 18), 0), 6 * rb, 36, 4 * rb, paint='galv'))
    if v.get('support') == 'wall':
        s = 1.0 if v.get('wall_side', 'left') == 'left' else -1.0
        wo = max(ro + 60.0, float(v.get('wall_off', 300.0)))
        out.append(box(-3 * rb, 3 * rb, min(s * (ro + rb * 2 + 30), s * wo), max(s * (ro + rb * 2 + 30), s * wo),
                       -12, 12))
        out.append(box(-60, 60, min(s * wo, s * (wo - 10)), max(s * wo, s * (wo - 10)), -50, 50))
    return out


# ---------------------------------------------------------------------------
# Building a run along your lines
# ---------------------------------------------------------------------------
def _clean_chain(pts, tol=1.0):
    out = []
    for p in pts:
        if not out or v_len(v_sub(p, out[-1])) > tol:
            out.append(tuple(p))
    k = 1
    while k < len(out) - 1:                 # straight on through a point: not a corner
        a, b, c = out[k - 1], out[k], out[k + 1]
        if v_dot(v_norm(v_sub(b, a)), v_norm(v_sub(c, b))) > math.cos(math.radians(0.5)):
            out.pop(k)
        else:
            k += 1
    return out


def _dist_to_seg(p, a, b):
    ab = v_sub(b, a)
    L2 = v_dot(ab, ab)
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, v_dot(v_sub(p, a), ab) / L2))
    return v_len(v_sub(p, v_add(a, v_mul(ab, t)))), t


def join_runs(chains, tol=5.0):
    """Runs drawn as separate lines that meet end to end are joined into one; where three meet, the two
    most in line carry on as one and the other becomes a branch (a tee). A run that ends on the middle of
    another is a branch of it. Returns [{'pts', 'branch_start': main index or None, 'branch_end'}]."""
    runs = [list(c) for c in chains if len(c) >= 2]
    changed = True
    while changed:
        changed = False
        ends = []
        for i, r in enumerate(runs):
            ends.append((i, 0, r[0], v_norm(v_sub(r[1], r[0]))))
            ends.append((i, 1, r[-1], v_norm(v_sub(r[-2], r[-1]))))
        for a in range(len(ends)):
            group = [ends[a]] + [e for e in ends[a + 1:] if e[0] != ends[a][0]
                                 and v_len(v_sub(e[2], ends[a][2])) < tol]
            if len(group) < 2:
                continue
            best = None
            for x in range(len(group)):
                for y in range(x + 1, len(group)):
                    if group[x][0] == group[y][0]:
                        continue
                    d = v_dot(group[x][3], group[y][3])        # -1 = straight through
                    if best is None or d < best[0]:
                        best = (d, group[x], group[y])
            if best is None or (len(group) > 2 and best[0] > -0.7):
                continue
            _d, e1, e2 = best
            r1 = runs[e1[0]] if e1[1] == 1 else list(reversed(runs[e1[0]]))
            r2 = runs[e2[0]] if e2[1] == 0 else list(reversed(runs[e2[0]]))
            joined = r1 + r2[1:]
            keep = [r for k, r in enumerate(runs) if k not in (e1[0], e2[0])]
            runs = keep + [joined]
            changed = True
            break
    out = [{'pts': r, 'branch_start': None, 'branch_end': None} for r in runs]
    for i, o in enumerate(out):
        for which, p in (('branch_start', o['pts'][0]), ('branch_end', o['pts'][-1])):
            for j, m in enumerate(out):
                if j == i:
                    continue
                mp = m['pts']
                if v_len(v_sub(p, mp[0])) < tol or v_len(v_sub(p, mp[-1])) < tol:
                    # meets the end of a run that carried on past it: still a branch of it
                    if len([q for q in out if q is not o and (v_len(v_sub(p, q['pts'][0])) < tol or
                                                              v_len(v_sub(p, q['pts'][-1])) < tol)]) == 0:
                        continue
                for a, b in zip(mp[:-1], mp[1:]):
                    dd, _t = _dist_to_seg(p, a, b)
                    if dd < tol:
                        o[which] = j
                        break
                if o[which] is not None:
                    break
    return out


def run_paints(v):
    """The colours of this run's faces: {paint key: (name, rgb)}."""
    std = v.get('standard', 'uk')
    svc = None
    for lab, k, rgb, aux in SERVICES.get(std, SERVICES['uk']):
        if k == v.get('service'):
            svc = (lab, rgb, aux)
    if svc is None:
        lab, k, rgb, aux = SERVICES.get(std, SERVICES['uk'])[0]
        svc = (lab, rgb, aux)
    plain = dict((k, rgb) for _l, k, rgb in PLAIN_FINISHES).get(v.get('finish', 'black'), (128, 128, 128))
    mode = v.get('colour_mode', 'all')
    pipe_rgb = svc[1] if mode == 'all' else plain
    out = dict(PAINT)
    out['pipe'] = ("Pipe", pipe_rgb)
    out['flange'] = ("Pipe", pipe_rgb)
    out['weld'] = ("Pipe", pipe_rgb)
    out['band'] = ("Colour band", svc[1])
    out['aux'] = ("Colour band middle", svc[2] or svc[1])
    S = STANDARDS.get(std, STANDARDS['uk'])
    out['wheel'] = ("Handwheel", S['wheel'])
    out['valve'] = ("Valve body", S['valve'])
    return out


def build_run(chains_mm, v):
    """Every run as groups: [(group name, [solids])], a note list and the total length (mm)."""
    _set_thick(v)
    P = pipe_spec(v)
    R = P['R']
    lag = v.get('lagging', 'none')
    lt = max(10.0, float(v.get('lag_t', 50.0))) if lag != 'none' else 0.0
    Rb = R + lt
    joint = v.get('joint', 'flanged')
    if lag != 'none' and joint != 'flanged':
        joint_hidden = True             # welds and sockets are under the lagging
    else:
        joint_hidden = False
    base_paint = {'none': 'pipe', 'alu': 'cladding', 'canvas': 'canvas'}[lag]
    n_sides = int(v.get('sides', 24))
    hollow = bool(v.get('hollow', False))
    notes = []
    groups = []
    runs = join_runs([_clean_chain(c) for c, _closed in chains_mm])
    total = 0.0
    for ri, run in enumerate(runs):
        pts = run['pts']
        if len(pts) < 2:
            continue
        # start a branch inside the pipe it comes off
        for which, idx in (('branch_start', 0), ('branch_end', -1)):
            if run[which] is not None:
                a, b = (pts[0], pts[1]) if idx == 0 else (pts[-1], pts[-2])
                dlen = v_len(v_sub(b, a))
                cut = min(Rb * 0.55, dlen * 0.4)
                p = v_add(a, v_mul(v_norm(v_sub(b, a)), cut))
                if idx == 0:
                    pts[0] = p
                else:
                    pts[-1] = p
        style = v.get('bend', 'long')
        if joint == 'screwed' and style in ('long', 'short'):
            style = 'short'

        def bend_r(i, th):
            if style == 'mitre':
                return 0.0
            if style == 'custom':
                return max(R * 1.05, float(v.get('bend_r', 3.0 * P['D'])))
            return (1.5 if style == 'long' else 1.0) * P['D'] + (lt if lag != 'none' else 0.0) * 0.0
        C, cn = make_centreline(pts, bend_r)
        notes += cn
        total += C.L
        feats = []

        def fits(f, pad=20.0):
            if f['x0'] < -1e-6 or f['x1'] > C.L + 1e-6:
                return False
            for g in feats:
                if f['x0'] < g['x1'] + pad and g['x0'] < f['x1'] + pad:
                    return False
            for a, b, _r in C.arcs:            # nothing but bend joints over a bend
                if f['x0'] < b - 1e-6 and a + 1e-6 < f['x1'] and f.get('kind') not in ('weld', 'bendsock'):
                    return False
            return True

        def add(f, why=None):
            if f is None:
                return False
            if fits(f):
                feats.append(f)
                return True
            if why:
                notes.append(why)
            return False
        # the ends
        if run['branch_start'] is None:
            add(end_feature(0.0, v.get('end_start', 'flange'), P, True),
                "the start fitting didn't fit on the first straight")
        if run['branch_end'] is None:
            add(end_feature(C.L, v.get('end_finish', 'blind'), P, False),
                "the end fitting didn't fit on the last straight")
        # a flanged branch: a flange joint just off the main pipe
        if joint == 'flanged':
            if run['branch_start'] is not None:
                c0 = Rb + P['clear'] + P['T'] + P['H'] + P['g'] / 2 + 30.0
                add(joint_feature(c0, P, 'flanged'))
            if run['branch_end'] is not None:
                c1 = C.L - (Rb + P['clear'] + P['T'] + P['H'] + P['g'] / 2 + 30.0)
                add(joint_feature(c1, P, 'flanged'))
        # joints at the bends
        for a, b, _r in C.arcs:
            if joint == 'flanged' and v.get('flange_bends', True):
                off = P['g'] / 2 + P['T'] + P['H']
                add(joint_feature(a - off, P, 'flanged'))
                add(joint_feature(b + off, P, 'flanged'))
            elif joint == 'welded' and not joint_hidden:
                f1, f2 = joint_feature(a, P, 'welded'), joint_feature(b, P, 'welded')
                add(f1)
                add(f2)
            elif joint == 'screwed' and not joint_hidden:
                rs = R + max(2.5, 0.12 * P['D'])
                ls = max(30.0, 0.9 * P['D'] + 15.0) / 2
                add(_feat([(a - ls, R), (a - ls, rs), (a, rs)], ['pipe', 'flange'], kind='bendsock', bare=False))
                add(_feat([(b, rs), (b + ls, rs), (b + ls, R)], ['flange', 'flange'], kind='bendsock', bare=False))
        # valves
        where = v.get('valve_where', 'none')
        vk = v.get('valve_type', 'gate')
        Lv = valve_length(vk, P)
        need = Lv + 2 * (P['T'] + P['clear'] + P['g']) + 40.0
        spots = []
        if C.spans:
            s0, s1, _d = C.spans[0]
            e0 = max([f['x1'] for f in feats if f['x1'] <= s0 + need + 600] + [s0])
            if where in ('start', 'both'):
                spots.append(e0 + need / 2 + 80.0)
            s0, s1, _d = C.spans[-1]
            e1 = min([f['x0'] for f in feats if f['x0'] >= s1 - need - 600] + [s1])
            if where in ('end', 'both'):
                spots.append(e1 - need / 2 - 80.0)
            if where == 'middle':
                for s0, s1, _d in C.spans:
                    if s1 - s0 > need + 200:
                        spots.append((s0 + s1) / 2)
        n_valves = 0
        for c in spots:
            f = valve_feature(c, vk, P, True, True)
            if add(f, "a valve didn't fit (the straight is too short) - it was left out"):
                n_valves += 1
        # pumps (and other inline plant) put in the run
        pw = v.get('pump_where', 'none')
        pk_ = v.get('pump_type', 'circ')
        if pw != 'none' and C.spans:
            Lp = valve_length(pk_, P)
            needp = Lp + 2 * (P['T'] + P['clear'] + P['g']) + 40.0
            pspots = []
            if pw == 'middle':
                for s0, s1, _d in C.spans:
                    if s1 - s0 > needp + 200:
                        pspots.append((s0 + s1) / 2)
            else:
                s0, s1, _d = C.spans[0] if pw == 'start' else C.spans[-1]
                pspots.append(s0 + (s1 - s0) * (0.35 if pw == 'start' else 0.65))
            for c in pspots:
                placed = False
                for shift in (0.0, 300.0, -300.0, 700.0, -700.0, 1200.0, -1200.0):
                    f = valve_feature(c + shift, pk_, P, True, True)
                    if fits(f):
                        feats.append(f)
                        placed = True
                        break
                if not placed:
                    notes.append("a pump didn't fit (the straight is too short or full) - it was left out")
        # pipe lengths: a joint every so often along each straight
        maxl = max(500.0, float(v.get('max_len', 6000.0)))
        for s0, s1, _d in C.spans:
            n = int((s1 - s0) / maxl)
            for k in range(1, n + 1):
                c = s0 + (s1 - s0) * k / (n + 1)
                if joint == 'flanged':
                    f = joint_feature(c, P, 'flanged')
                elif not joint_hidden:
                    f = joint_feature(c, P, joint)
                else:
                    f = None
                if f is not None and not fits(f):
                    for shift in (300.0, -300.0, 700.0, -700.0):
                        f2 = joint_feature(c + shift, P, joint)
                        if fits(f2):
                            f = f2
                            break
                add(f)
        for f in feats:
            _check_knots(f)
        # bands of colour, and the cladding's raised joins
        bands, extra = [], []
        mode = v.get('colour_mode', 'all')
        svc_aux = None
        for _l, k, _rgb, aux in SERVICES.get(v.get('standard', 'uk'), SERVICES['uk']):
            if k == v.get('service'):
                svc_aux = aux
        bw = max(150.0, 1.5 * P['D'])
        free = []
        edges = sorted([(f['x0'], f['x1']) for f in feats] + [(a, b) for a, b, _r in C.arcs])
        cur = 0.0
        for a, b in edges:
            if a > cur:
                free.append((cur, a))
            cur = max(cur, b)
        if cur < C.L:
            free.append((cur, C.L))
        if mode != 'plain':
            every = max(1000.0, float(v.get('band_every', 4000.0)))
            for a, b in free:
                if b - a < bw + 200:
                    continue
                cs = [a + 100 + bw / 2, b - 100 - bw / 2]
                n = int((b - a) / every)
                cs += [a + (b - a) * k / (n + 1) for k in range(1, n + 1)]
                cs = sorted(cs)
                kept = []
                for c in cs:
                    if not kept or c - kept[-1] > bw * 1.5:
                        kept.append(c)
                for c in kept:
                    if mode == 'bands':
                        if svc_aux:
                            bands += [(c - bw / 2, c - bw / 6, 'band'), (c - bw / 6, c + bw / 6, 'aux'),
                                      (c + bw / 6, c + bw / 2, 'band')]
                        else:
                            bands.append((c - bw / 2, c + bw / 2, 'band'))
                    elif svc_aux:
                        bands.append((c - bw / 6, c + bw / 6, 'aux'))
        if lag != 'none':
            step = 1000.0 if lag == 'alu' else 450.0
            wdt = 30.0 if lag == 'alu' else 12.0
            up = 1.5 if lag == 'alu' else 1.0
            for a, b in free:
                if b - a < step * 0.6:
                    continue
                n = int((b - a) / step)
                for k in range(1, n + 1):
                    c = a + (b - a) * k / (n + 1)
                    if any(b0 - wdt < c < b1 + wdt for b0, b1, _p in bands):
                        continue
                    extra += [(c - wdt / 2, Rb), (c - wdt / 2, Rb + up), (c + wdt / 2, Rb + up), (c + wdt / 2, Rb)]
        arc_r = Rb
        if joint == 'screwed' and lag == 'none':
            arc_r = (R + max(2.5, 0.12 * P['D'])) * 0.93
        rings = profile_rings(C, Rb, feats, base_paint, bands=bands, arc_r=arc_r, extra=extra)
        bore = (R - P['wall']) if hollow else None
        pipe = sweep_rings(C, rings, n=n_sides, bore=bore)
        tag = "Run %d - " % (ri + 1) if len(runs) > 1 else ""
        groups.append((tag + "pipe", [pipe]))
        # bolts, valve tops, gauges
        bolts, tops, gauges = [], [], []
        side = None
        if v.get('support') == 'wall':
            side = None
        for f in feats:
            for xa, xb in f.get('bolts', ()):
                sc = (xa + xb) / 2
                bolts += place_at(C, sc, bolt_set(xa - sc, xb - sc, P), side)
            if f.get('kind') == 'valve':
                c = f.get('c', (f['x0'] + f['x1']) / 2) if 'vcentre' not in f else f['vcentre']
                tops += place_at(C, c, valve_top(f.get('vkind', 'gate'), P), side)
                if v.get('gauges', False):
                    sg = f['x1'] - P['clear'] * 0.5 if f['x1'] < C.L - 1 else f['x0'] + P['clear'] * 0.5
                    gauges += place_at(C, sg, gauge_assembly(R, Y), side)
                if v.get('thermos', False) and f['x0'] > 1:
                    st_ = f['x0'] + P['clear'] * 0.5
                    gauges += place_at(C, st_, thermometer_assembly(R, Y), side)
        if bolts:
            groups.append((tag + "flange bolts", bolts))
        if tops:
            groups.append((tag + "valves", tops))
        if gauges:
            groups.append((tag + "pressure gauges", gauges))
        # supports
        sk = v.get('support', 'none')
        sups = []
        if sk != 'none':
            space = max(800.0, float(v.get('sup_space', 3000.0)))
            zg_world = float(v.get('ground', 0.0))
            for s0, s1, dvec in C.spans:
                Ls = s1 - s0
                if Ls < 300:
                    continue
                n = max(1, int(round(Ls / space)))
                for k in range(n):
                    s = s0 + Ls * (k + 0.5) / n
                    # off the flanges and valves
                    for f in feats:
                        if f['x0'] - 120 < s < f['x1'] + 120:
                            s = f['x1'] + 160 if (f['x1'] + 160) < s1 - 100 else f['x0'] - 160
                    if not (s0 + 80 < s < s1 - 80) or any(f['x0'] - 100 < s < f['x1'] + 100 for f in feats):
                        continue
                    if abs(dvec[2]) < 0.25:
                        o = C.point_at(s)
                        ex = v_norm((dvec[0], dvec[1], 0.0))
                        ey = v_cross(Z, ex)
                        loc = support_solids(sk, Rb, zg_world - o[2], v)
                        sups += [so.mapped(frame_fn(o, ex, ey, Z)) for so in loc]
                    elif abs(dvec[2]) > 0.8:
                        o = C.point_at(s)
                        ex = dvec
                        ref = C.spans[0][2] if abs(C.spans[0][2][2]) < 0.8 else X
                        ey = v_norm(v_cross(Z, (ref[0], ref[1], 0.0))) if abs(ref[2]) < 0.8 else Y
                        if v_len(ey) < 0.5:
                            ey = Y
                        ez = v_cross(ex, ey)
                        sups += [so.mapped(frame_fn(o, ex, ey, ez)) for so in riser_clamp(Rb, v)]
            if sups:
                groups.append((tag + "supports", sups))
    return groups, sorted(set(notes)), total, P


# ---------------------------------------------------------------------------
# Single parts (at the origin: a pipe part along x, centred, z up; plant stands on z = 0)
# ---------------------------------------------------------------------------
def straight_part(feats, x0, x1, base_r, n=24, paint='pipe'):
    C = Centreline([(x0, 0.0, 0.0), (x1, 0.0, 0.0)])
    C.spans = [(0.0, C.L, X)]
    shifted = []
    for f in feats:
        g = dict(f)
        g['knots'] = [(x - x0, r) for x, r in f['knots']]
        g['x0'], g['x1'] = f['x0'] - x0, f['x1'] - x0
        g['bolts'] = [(a - x0, b - x0) for a, b in f.get('bolts', ())]
        shifted.append(g)
    rings = profile_rings(C, base_r, shifted, paint)
    return sweep_rings(C, rings, n=n)


def inline_part(kind, v, P):
    ends = v.get('part_ends', 'plain')
    stub = max(0.0, float(v.get('stub', 150.0)))
    with_pipe = stub > 1.0 and ends != 'none'
    if ends == 'flanged' and not with_pipe:
        with_pipe = False
    f = valve_feature(0.0, kind, P, with_pipe, with_pipe)
    feats = [f]
    x0 = f['x0']
    x1 = f['x1']
    if with_pipe:
        need = end_len(ends, P) + 10.0
        stub = max(stub, need)
        x0, x1 = x0 - stub, x1 + stub
        if ends in ('flanged', 'socket'):
            K, Pn, E = end_knots(ends, P)
            feats.append(_feat([(x0 + x, r) for x, r in K], Pn))
            feats.append(_feat([(x1 - x, r) for x, r in reversed(K)], list(reversed(Pn))))
    body = straight_part(feats, x0, x1, P['R'], n=int(v.get('sides', 24)))
    bolts = []
    for xa, xb in f['bolts']:
        if not with_pipe and ends == 'none':
            pass
        sc = (xa + xb) / 2
        bolts += [so.mapped(lambda p, sc=sc: (p[0] + sc, p[1], p[2])) for so in bolt_set(xa - sc, xb - sc, P)]
    if with_pipe and ends == 'flanged':
        # the flanges on the two pipe ends get their bolts too (2.3)
        bolts += end_bolts(P, (x0, 0.0, 0.0), X) + end_bolts(P, (x1, 0.0, 0.0), (-1.0, 0.0, 0.0))
    out = [("body", [body])]
    if bolts:
        out.append(("bolts", bolts))
    tops = valve_top(kind, P)
    if tops:
        out.append(("bonnet and wheel" if kind in ('gate', 'globe') else "top", tops))
    return out



# ---------------------------------------------------------------------------
# Pipe pieces that join end to end (1.6): each piece starts with its inlet face at the origin, the pipe
# running along +x; its ends can be flanged, plain or socketed. The same pieces build a pipe piece by piece.
# ---------------------------------------------------------------------------
PART_ENDS = [("Flanged (bolt to the next part)", 'flanged'), ("Plain (weld or butt up)", 'plain'),
             ("Socket (a pipe pushes in)", 'socket'), ("No pipe stubs (just the body)", 'none')]
PIPE_PARTS = ('straight', 'elbow90', 'elbow45', 'elbowang', 'return', 'tee', 'cross', 'lateral', 'offset')
TURNS = [("Left", 'left'), ("Right", 'right'), ("Up", 'up'), ("Down", 'down')]
TURN_ROLL = {'left': 0.0, 'up': math.pi / 2, 'right': math.pi, 'down': -math.pi / 2}
CHAIN_JOINTS = {'flanged': 'flanged', 'welded': 'plain', 'screwed': 'socket'}


def _sock(P):
    rs = P['R'] + max(2.5, 0.12 * P['D'])
    ls = max(30.0, 0.9 * P['D'] + 15.0) * 0.55
    return rs, ls


def end_knots(kind, P, fp='flange'):
    """An end, its face at x = 0 and the pipe going off along +x: ([(x, r)], [paints], length used)."""
    R, T, H, F2, rh = P['R'], P['T'], P['H'], P['F2'], P['rh']
    if kind == 'flanged':
        return [(0.0, F2), (T, F2), (T, rh), (T + H, R)], [fp, fp, fp], T + H
    if kind == 'socket':
        rs, ls = _sock(P)
        return [(0.0, rs), (ls, rs), (ls, R)], [fp, fp], ls
    return [(0.0, R)], [], 0.0


def end_len(kind, P):
    return end_knots(kind, P)[2]


class _Path:
    """Points along a pipe's middle, each with a radius and the paint of the stretch up to it."""
    def __init__(self):
        self.pts, self.rad, self.paints = [], [], []

    def go(self, p, r, paint='pipe', d=None):
        if self.pts and v_len(v_sub(p, self.pts[-1])) < 1e-6:
            dd = d or (v_norm(v_sub(self.pts[-1], self.pts[-2])) if len(self.pts) > 1 else X)
            p = v_add(p, v_mul(dd, 0.02))
        if self.pts:
            self.paints.append(paint)
        self.pts.append(p)
        self.rad.append(r)

    def solid(self, n, up0=Z):
        return sweep(self.pts, self.rad, self.paints, up0=up0, n=n)


def _end_out(path, kind, P, base, d, at_start, fp='flange'):
    """Adds an end's knots to path: at the start (face at base, going along d) or at the finish (face at base,
    the knots coming up to it along d)."""
    K, Pn, E = end_knots(kind, P, fp)
    if at_start:
        for i, (x, r) in enumerate(K):
            path.go(v_add(base, v_mul(d, x)), r, Pn[i - 1] if i else 'pipe', d)
    else:
        rev = list(reversed(K))
        pr = list(reversed(Pn))
        for i, (x, r) in enumerate(rev):
            path.go(v_sub(base, v_mul(d, x)), r, 'pipe' if i == 0 else pr[i - 1], d)
    return E


def piece_straight(L, P, el, er, n):
    """A length of pipe from x = 0 to L. Returns (solids, length)."""
    L = max(L, end_len(el, P) + end_len(er, P) + 5.0)
    path = _Path()
    _end_out(path, el, P, (0.0, 0.0, 0.0), X, True)
    _end_out(path, er, P, (L, 0.0, 0.0), X, False)
    if len(path.pts) < 2:
        path.go((0.0, 0.0, 0.0), P['R'])
        path.go((L, 0.0, 0.0), P['R'])
    return [path.solid(n)], L


def elbow_radius(v, P):
    return P['D'] * (1.0 if v.get('bend') == 'short' else 1.5)


def piece_elbow(ang_deg, P, el, er, n, Rb):
    """A bend turning towards +y by ang_deg. Returns (solids, exit point, exit direction)."""
    a = math.radians(max(1.0, min(180.0, ang_deg)))
    path = _Path()
    El = _end_out(path, el, P, (0.0, 0.0, 0.0), X, True)
    if El > 0:
        path.go((El + 0.5, 0.0, 0.0), P['R'], 'pipe')
    x0 = El + (0.5 if El > 0 else 0.0)
    segs = max(4, int(math.degrees(a) / 7.5))
    for i in range(0 if not path.pts else 1, segs + 1):
        t = a * i / segs
        path.go((x0 + Rb * math.sin(t), Rb * (1 - math.cos(t)), 0.0), P['R'], 'pipe')
    q = path.pts[-1]
    d = (math.cos(a), math.sin(a), 0.0)
    Er = end_len(er, P)
    face = v_add(q, v_mul(d, Er + (0.5 if Er > 0 else 0.0)))
    _end_out(path, er, P, face, d, False)
    return [path.solid(n)], face, d


def piece_branch_body(C, P, el, er, eb, n, branches=(Y,), lateral=False):
    """A tee / cross / lateral: the run from x = 0 to 2C, and branches from the middle (or, for a lateral, a
    45 degree branch). Returns (solids, run length, [(branch face point, branch direction)])."""
    L = 2 * C
    body, L = piece_straight(L, P, el, er, n)
    out = list(body)
    faces = []
    for bd in branches:
        if lateral:
            d = v_norm((1.0, 1.0, 0.0))
            o = (C - P['R'] * 0.8, 0.0, 0.0)
            Lb = 1.5 * C
        else:
            d = bd
            o = (C, 0.0, 0.0)
            Lb = C
        path = _Path()
        path.go(o, P['R'] * 0.98, 'pipe')
        face = v_add(o, v_mul(d, Lb))
        Eb = end_len(eb, P)
        if Eb < Lb - 5.0:
            _end_out(path, eb, P, face, d, False)
        else:
            path.go(face, P['R'], 'pipe')
        out.append(path.solid(n, up0=X if abs(d[2]) > 0.9 else Z))
        faces.append((face, d))
    return out, L, faces


def tee_c(P, ends):
    return max(1.25 * P['D'], P['R'] + end_len(ends, P) + 25.0)


def end_bolts(P, pos=(0.0, 0.0, 0.0), d=X, up=Z):
    """Bolts in a lone flange: studs through it with a nut on the back, nothing past the face so it still
    meets the next part. Face at pos, the pipe going off along d."""
    out = []
    n, rb, bd = P['nb'], P['bc'] / 2.0, P['bd']
    nh, af, st, T = P['nut_h'], P['nut_af'], P['stick'], P['T']
    for k in range(n):
        a = math.pi / n + 2 * math.pi * k / n
        y, z = rb * math.cos(a), rb * math.sin(a)
        out.append(cyl((0.2, y, z), (T + nh + st, y, z), bd * 0.46, n=8, paint='bolt', up0=Z))
        out.append(hexagon((T, y, z), (T + nh, y, z), af, up0=Z))
    if d == X and pos == (0.0, 0.0, 0.0):
        return out
    if abs(v_dot(v_norm(d), up)) > 0.9:
        up = X
    fn = _frame_fn(pos, d, up)
    return [so.mapped(fn) for so in out]


def build_pipe_part(kind, v, P):
    """Straight pipe, elbows, return bend, tee, cross, lateral and offset, with the ends picked."""
    n = int(v.get('sides', 24))
    e = v.get('part_ends', 'flanged')
    e = 'plain' if e == 'none' else e
    Rb = elbow_radius(v, P)
    fl = e == 'flanged'

    def eb(ends):
        # bolts at each (face, outward direction): the pipe goes off the other way
        out = []
        if fl:
            for pos, dout in ends:
                out += end_bolts(P, pos, v_mul(dout, -1.0))
        return out
    if kind == 'straight':
        sols, L = piece_straight(float(v.get('pipe_len', 1000.0)), P, e, e, n)
        sols += eb([((0.0, 0.0, 0.0), (-1.0, 0.0, 0.0)), ((L, 0.0, 0.0), X)])
        return [("straight pipe %.0f mm" % L, sols)]
    if kind in ('elbow90', 'elbow45', 'elbowang', 'return'):
        ang = {'elbow90': 90.0, 'elbow45': 45.0, 'return': 180.0}.get(kind, float(v.get('elbow_ang', 60.0)))
        sols, f, d = piece_elbow(ang, P, e, e, n, Rb)
        sols += eb([((0.0, 0.0, 0.0), (-1.0, 0.0, 0.0)), (f, d)])
        nm = "return bend" if kind == 'return' else "%.0f degree elbow" % ang
        return [(nm, sols)]
    if kind in ('tee', 'cross', 'lateral'):
        C = tee_c(P, e) * (1.2 if kind == 'lateral' else 1.0)
        br = (Y, (0.0, -1.0, 0.0)) if kind == 'cross' else (Y,)
        sols, L, faces = piece_branch_body(C, P, e, e, e, n, br, lateral=(kind == 'lateral'))
        if fl and end_len(e, P) >= (1.5 * C if kind == 'lateral' else C) - 5.0:
            faces = []
        sols += eb([((0.0, 0.0, 0.0), (-1.0, 0.0, 0.0)), ((L, 0.0, 0.0), X)] + list(faces))
        nm = {'tee': "equal tee", 'cross': "cross", 'lateral': "lateral (45 degree branch)"}[kind]
        return [(nm, moved_x(sols, -L / 2))]
    if kind == 'offset':
        out = []
        Lm = max(50.0, float(v.get('pipe_len', 1000.0)) * 0.4)
        s1, f1, d1 = piece_elbow(45.0, P, e, 'plain', n, Rb)
        out += s1
        mid, Lm = piece_straight(Lm, P, 'plain', 'plain', n)
        fn = _frame_fn(f1, d1, Z)
        out += [so.mapped(fn) for so in mid]
        p2 = fn((Lm, 0.0, 0.0))
        s2, f2, d2 = piece_elbow(45.0, P, 'plain', e, n, Rb)
        fn2 = _frame_fn(p2, d1, Z)
        out += [so.mapped(fn2) for so in _roll(s2, math.pi)]
        a = fn2(_rollv(f2, math.pi))
        b = fn2(_rollv(v_add(f2, d2), math.pi))
        out += eb([((0.0, 0.0, 0.0), (-1.0, 0.0, 0.0)), (a, v_norm(v_sub(b, a)))])
        return [("offset (two 45s)", out)]
    return None


def moved_x(sols, dx):
    return [so.mapped(lambda p: (p[0] + dx, p[1], p[2])) for so in sols]


# ------------------------------------------------------------------ building piece by piece
CHAIN_BUTTONS = [("Pipe", 'pipe'), ("Bend 90", 'elbow90'), ("Bend 45", 'elbow45'), ("Valve", 'valve'),
                 ("Tee", 'tee'), ("Reducer", 'reducer'), ("Strainer", 'strainer'), ("Pump", 'pump'),
                 ("Sight glass", 'sight'), ("Gauge", 'gauge'), ("Thermometer", 'thermo'), ("Bellows", 'bellows')]


def chain_label(pc):
    k = pc['k']
    if k == 'pipe':
        return "pipe %.0f" % pc.get('len', 1000.0)
    if k == 'elbow':
        return "bend %.0f %s" % (pc.get('ang', 90.0), pc.get('turn', 'left'))
    if k == 'tee':
        return "tee, branch %s" % pc.get('turn', 'left')
    if k in ('valve', 'pump'):
        return "%s (%s)" % (k, pc.get('kind', ''))
    return k


def _frame_fn(pos, d, up):
    left = v_cross(up, d)
    return frame_fn(pos, d, left, up)


def _roll(sols, phi):
    if abs(phi) < 1e-9:
        return sols
    c, s = math.cos(phi), math.sin(phi)
    return [so.mapped(lambda p: (p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c)) for so in sols]


def _rollv(vv, phi):
    c, s = math.cos(phi), math.sin(phi)
    return (vv[0], vv[1] * c - vv[2] * s, vv[1] * s + vv[2] * c)


def build_chain(chain, v, pos, d, up, start_end='open', finish_end='open', inner=None):
    """Builds a pipe from the pieces in chain, starting at pos going along d (up = which way is up), in mm.
    Returns ([(group name, [solids])], open ends [(pos, dir, up, size index)])."""
    _set_thick(v)
    n = int(v.get('sides', 24))
    mode = inner or CHAIN_JOINTS.get(v.get('joint', 'flanged'), 'flanged')
    P = pipe_spec(v)
    pipe_out, bolts_out, tops_out = [], [], []
    open_ends = []
    pos, d, up = tuple(pos), v_norm(d), v_norm(up)
    if abs(v_dot(d, up)) > 0.99:
        up = perp_up(d, X)
    up = v_norm(v_sub(up, v_mul(d, v_dot(up, d))))
    first = True

    def joint_here(P_):
        """Between two pieces: a gasket and bolts (flanged), a weld bead (plain) or nothing (socket)."""
        nonlocal pos
        if first:
            return
        fn = _frame_fn(pos, d, up)
        if mode == 'flanged':
            g = P_['g']
            pipe_out.append(cyl(fn((-0.5, 0, 0)), fn((g + 0.5, 0, 0)), P_['rg'], n=n, paint='gasket',
                                up0=up))
            bolts_out.extend(so.mapped(fn) for so in bolt_set(-P_['T'], g + P_['T'], P_))
            pos = v_add(pos, v_mul(d, g))
        elif mode == 'plain':
            b = max(1.2, 0.03 * P_['D'])
            pipe_out.append(torus(pos, d, P_['R'], b, n_big=n, n_small=6, paint='weld'))
        elif mode == 'socket':
            _rs, ls = _sock(P_)
            pos = v_sub(pos, v_mul(d, ls * 0.85))

    def put(sols, target):
        fn = _frame_fn(pos, d, up)
        target.extend(so.mapped(fn) for so in sols)

    def ends_for():
        ein = 'plain' if mode == 'socket' else mode
        eout = 'socket' if mode == 'socket' else mode
        return ein, eout

    # the start end
    if start_end in ('blind', 'cap'):
        cap = end_piece(start_end, P, mode, n)
        fn = _frame_fn(pos, v_mul(d, -1.0), up)
        pipe_out.extend(so.mapped(fn) for so in cap[0])
        bolts_out.extend(so.mapped(fn) for so in cap[1])
        if cap[2]:
            pos = v_add(pos, v_mul(d, cap[2]))
            first = False
    for pc in chain:
        k = pc['k']
        ein, eout = ends_for()
        joint_here(P)
        first = False
        if k == 'pipe':
            sols, L = piece_straight(float(pc.get('len', 1000.0)), P, ein, eout, n)
            put(sols, pipe_out)
            pos = v_add(pos, v_mul(d, L))
        elif k == 'elbow':
            phi = TURN_ROLL.get(pc.get('turn', 'left'), 0.0)
            ang = float(pc.get('ang', 90.0))
            sols, face, dl = piece_elbow(ang, P, ein, eout, n, elbow_radius(v, P))
            sols = _roll(sols, phi)
            face, dl = _rollv(face, phi), _rollv(dl, phi)
            fn = _frame_fn(pos, d, up)
            pipe_out.extend(so.mapped(fn) for so in sols)
            left = v_cross(up, d)
            axis_l = _rollv(Z, phi)
            axis = v_norm(v_add(v_add(v_mul(d, axis_l[0]), v_mul(left, axis_l[1])), v_mul(up, axis_l[2])))
            pos = fn(face)
            a = math.radians(ang)
            d, up = v_norm(rotate(d, axis, a)), v_norm(rotate(up, axis, a))
        elif k == 'tee':
            phi = TURN_ROLL.get(pc.get('turn', 'left'), 0.0)
            C = tee_c(P, eout)
            sols, L, faces = piece_branch_body(C, P, ein, eout, eout, n, (Y,))
            sols = _roll(sols, phi)
            fn = _frame_fn(pos, d, up)
            pipe_out.extend(so.mapped(fn) for so in sols)
            bf, bd = faces[0]
            bf, bd = _rollv(bf, phi), _rollv(bd, phi)
            left = v_cross(up, d)
            bdw = v_norm(v_add(v_add(v_mul(d, bd[0]), v_mul(left, bd[1])), v_mul(up, bd[2])))
            r = rot_between(d, bdw)
            bup = v_norm(rotate(up, r[0], r[1])) if r else up
            open_ends.append((fn(bf), bdw, bup, P['idx']))
            pos = v_add(pos, v_mul(d, L))
        elif k == 'reducer':
            P2 = pipe_spec(v, idx=max(0, P['idx'] - 1))
            path = _Path()
            El = _end_out(path, ein, P, (0.0, 0.0, 0.0), X, True)
            Lc = max(120.0, 2.5 * (P['R'] - P2['R']) + 80.0)
            path.go((El + 10.0, 0.0, 0.0), P['R'], 'pipe')
            path.go((El + 10.0 + Lc, 0.0, 0.0), P2['R'], 'pipe')
            Er = end_len(eout, P2)
            L = El + Lc + 20.0 + Er
            _end_out(path, eout, P2, (L, 0.0, 0.0), X, False)
            put([path.solid(n)], pipe_out)
            pos = v_add(pos, v_mul(d, L))
            P = P2
        elif k in ('gauge', 'thermo'):
            sols, L = piece_straight(300.0, P, ein, eout, n)
            asm = gauge_assembly(P['R'], (0.0, -1.0, 0.0)) if k == 'gauge' else thermometer_assembly(P['R'], (0.0, -1.0, 0.0))
            put(sols, pipe_out)
            put(moved_x(asm, L / 2), tops_out)
            pos = v_add(pos, v_mul(d, L))
        else:       # valves, pumps and inline fittings
            vk = pc.get('kind', 'gate') if k in ('valve', 'pump') else k
            mate = mode != 'flanged'
            f = valve_feature(0.0, vk, P, mate, mate)
            body = straight_part([f], f['x0'], f['x1'], P['R'], n=n)
            x0 = f['x0']
            sols = moved_x([body], -x0)
            if mate:
                for xa, xb in f['bolts']:
                    sc = (xa + xb) / 2
                    bolts_out.extend(so.mapped(_frame_fn(pos, d, up)) for so in
                                     moved_x(bolt_set(xa - sc, xb - sc, P), sc - x0))
            put(sols, pipe_out)
            tops = valve_top(vk, P)
            if tops:
                put(moved_x(tops, -x0), tops_out)
            L = f['x1'] - x0
            if mode == 'socket':
                # a socket on its outlet so the next pipe can push in
                rs, ls = _sock(P)
                put([cyl((L - ls, 0, 0), (L, 0, 0), rs, n=n, paint='flange')], pipe_out)
            pos = v_add(pos, v_mul(d, L))
    # the finish end
    if finish_end in ('blind', 'cap'):
        joint_here(P)
        cap = end_piece(finish_end, P, mode, n)
        fn = _frame_fn(pos, d, up)
        pipe_out.extend(so.mapped(fn) for so in cap[0])
        bolts_out.extend(so.mapped(fn) for so in cap[1])
    else:
        open_ends.insert(0, (pos, d, up, P['idx']))
    groups = [("pipe", pipe_out)]
    if bolts_out:
        groups.append(("bolts", bolts_out))
    if tops_out:
        groups.append(("valve tops and gauges", tops_out))
    return groups, open_ends


def end_piece(kind, P, mode, n):
    """What closes an end, built from x = 0 along +x (the pipe's end face is at 0): (solids, bolts, length)."""
    if kind == 'blind' and mode == 'flanged':
        T = P['T']
        disc = cyl((0.0, 0, 0), (T, 0, 0), P['F2'], n=n, paint='flange', up0=Z)
        return [disc], [], T
    # a dished cap on the plain end
    R = P['R']
    st = [(0.0, R)]
    for i in range(1, 7):
        a = (math.pi / 2) * i / 6
        st.append((0.5 * R * math.sin(a), R * math.cos(a) if i < 6 else 0.0))
    return [revolve(st, axis_from=(-1.0, 0.0, 0.0), axis=X, n=n, paint='flange')], [], 0.0




# ---------------------------------------------------------------------------
# Width, depth and height (1.6): the part is stretched to the sizes typed, the stretch going into its middle so
# the ends (feet, handles, wheels, flanges) keep their shape and thickness.
# ---------------------------------------------------------------------------
def groups_bbox(groups):
    lo, hi = [1e18] * 3, [-1e18] * 3
    for _n, sols in groups:
        for so in sols:
            for pts, _pk in so.faces:
                for p in pts:
                    for i in range(3):
                        lo[i] = min(lo[i], p[i])
                        hi[i] = max(hi[i], p[i])
    return lo, hi


def fit_groups(groups, target):
    """target = (width x, depth y, height z) in mm; 0 = leave that way alone."""
    lo, hi = groups_bbox(groups)
    maps = []
    for ax in range(3):
        t = float(target[ax] or 0.0)
        s = hi[ax] - lo[ax]
        if t <= 0.0 or s <= 1e-6 or abs(t - s) < 0.5:
            maps.append(None)
            continue
        c = (lo[ax] + hi[ax]) / 2.0
        half = s / 2.0
        core = 0.5 * half
        delta = t - s
        k = (2 * core + delta) / (2 * core)
        if k < 0.25:
            u = t / s                                   # too much smaller to stretch the middle: scale it all
            maps.append(lambda x, c=c, u=u, lo_=lo[ax], ax=ax: (lo_ + (x - lo_) * u) if ax == 2 else c + (x - c) * u)
            continue
        shift = delta / 2.0 if ax == 2 else 0.0         # the bottom stays where it is

        def m(x, c=c, core=core, k=k, shift=shift):
            d = x - c
            if abs(d) <= core:
                return c + d * k + shift
            sg = 1.0 if d > 0 else -1.0
            return c + sg * (core * k + abs(d) - core) + shift
        maps.append(m)
    if not any(maps):
        return groups

    def fn(p):
        return tuple(maps[i](p[i]) if maps[i] else p[i] for i in range(3))
    return [(n_, [so.mapped(fn) for so in sols]) for n_, sols in groups]


def build_part(kind, v):
    """A single part, at the sizes typed in Width / Depth / Height (if any)."""
    groups = _build_part_raw(kind, v)
    t = (float(v.get('fit_w', 0.0) or 0.0), float(v.get('fit_d', 0.0) or 0.0), float(v.get('fit_h', 0.0) or 0.0))
    if kind in FIT_PARTS and any(t):
        groups = fit_groups(groups, t)
    return groups


def natural_size(kind, v):
    vv = dict(v)
    vv['fit_w'] = vv['fit_d'] = vv['fit_h'] = 0.0
    lo, hi = groups_bbox(_build_part_raw(kind, vv))
    return (hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])


def _build_part_raw(kind, v):
    """A single part: [(group name, [solids])] in mm, at the origin."""
    if kind.startswith('my:'):
        return my_model_groups(kind, v)
    if kind.startswith('pk:'):
        return pack_groups(kind, v)
    _set_thick(v)
    P = pipe_spec(v)
    n = int(v.get('sides', 24))
    if kind in PIPE_PARTS:
        return build_pipe_part(kind, v, P)
    if kind in ('gate', 'globe', 'ball', 'butterfly', 'check', 'strainer', 'trap', 'sight', 'bellows', 'circ', 'twin',
                'vpump', 'dirtsep'):
        return inline_part(kind, v, P)
    stub = max(0.0, float(v.get('stub', 150.0)))
    if kind == 'joint':
        L = max(stub, 100.0)
        f = joint_feature(0.0, P, 'flanged')
        body = straight_part([f], f['x0'] - L, f['x1'] + L, P['R'], n=n)
        xa, xb = f['bolts'][0]
        return [("flange joint", [body]), ("bolts", bolt_set(xa, xb, P))]
    if kind == 'reducer':
        P2 = pipe_spec(v, idx=max(0, P['idx'] - 1))
        L = max(150.0, 2.5 * (P['R'] - P2['R']) + 100.0)
        a, b = -L / 2, L / 2
        K, Pn = [], []

        def go(x, r, p=None):
            if K:
                Pn.append(p)
            K.append((x, r))
        if stub > 1:
            go(a - P['g'] - P['T'] - P['clear'] - stub, P['R'])
            go(a - P['g'] - P['T'] - P['H'], P['R'], 'pipe')
            go(a - P['g'] - P['T'], P['rh'], 'flange')
            go(a - P['g'] - P['T'], P['F2'], 'flange')
            go(a - P['g'], P['F2'], 'flange')
            go(a - P['g'], P['rg'], 'flange')
            go(a, P['rg'], 'gasket')
        else:
            go(a, P['R'] * 0.9)
        go(a, P['F2'], 'valve')
        go(a + P['T'], P['F2'], 'valve')
        go(a + P['T'], P['R'] * 1.06, 'valve')
        go(b - P2['T'], P2['R'] * 1.06, 'valve')
        go(b - P2['T'], P2['F2'], 'valve')
        go(b, P2['F2'], 'valve')
        if stub > 1:
            go(b, P2['rg'], 'valve')
            go(b + P2['g'], P2['rg'], 'gasket')
            go(b + P2['g'], P2['F2'], 'flange')
            go(b + P2['g'] + P2['T'], P2['F2'], 'flange')
            go(b + P2['g'] + P2['T'], P2['rh'], 'flange')
            go(b + P2['g'] + P2['T'] + P2['H'], P2['R'], 'flange')
            go(b + P2['g'] + P2['T'] + P2['clear'] + stub, P2['R'], 'pipe')
        else:
            go(b, P2['R'] * 0.9, 'valve')
        f = _check_knots(_feat(K, Pn))
        body = straight_part([f], f['x0'], f['x1'], P['R'], n=n)
        bolts = []
        if stub > 1:
            bolts += [so.mapped(lambda p, s_=a - P['g'] / 2: (p[0] + s_, p[1], p[2]))
                      for so in bolt_set(-P['g'] / 2 - P['T'], P['g'] / 2 + P['T'], P)]
            bolts += [so.mapped(lambda p, s_=b + P2['g'] / 2: (p[0] + s_, p[1], p[2]))
                      for so in bolt_set(-P2['g'] / 2 - P2['T'], P2['g'] / 2 + P2['T'], P2)]
        else:
            bolts += end_bolts(P, (a, 0.0, 0.0), X) + end_bolts(P2, (b, 0.0, 0.0), (-1.0, 0.0, 0.0))
        out = [("reducer %s x %s" % (P['label'], P2['label']), [body])]
        if bolts:
            out.append(("bolts", bolts))
        return out
    if kind == 'tee':
        f = valve_feature(0.0, 'tee', P, stub > 1, stub > 1)
        x0 = f['x0'] - (stub if stub > 1 else 0.0)
        x1 = f['x1'] + (stub if stub > 1 else 0.0)
        body = straight_part([f], x0, x1, P['R'], n=n)
        Lv = f['L']
        st = [(0.0, P['R'] * 1.06), (Lv / 2 - P['T'], P['R'] * 1.06), (Lv / 2 - P['T'], P['F2']), (Lv / 2, P['F2'])]
        if stub > 1:
            st += [(Lv / 2, P['rg']), (Lv / 2 + P['g'], P['rg']), (Lv / 2 + P['g'], P['F2']),
                   (Lv / 2 + P['g'] + P['T'], P['F2']), (Lv / 2 + P['g'] + P['T'], P['rh']),
                   (Lv / 2 + P['g'] + P['T'] + P['H'], P['R']), (Lv / 2 + P['g'] + P['T'] + P['clear'] + stub, P['R'])]
        branch = revolve(st, axis=Z, n=n, paint='valve')
        bolts = []
        for xa, xb in f['bolts']:
            sc = (xa + xb) / 2
            bolts += [so.mapped(lambda p, sc=sc: (p[0] + sc, p[1], p[2])) for so in bolt_set(xa - sc, xb - sc, P)]
        if stub > 1:
            zc = Lv / 2 + P['g'] / 2
            bolts += place(bolt_set(-P['g'] / 2 - P['T'], P['g'] / 2 + P['T'], P), (0, 0, zc), Z, Y, (-1.0, 0.0, 0.0))
        out = [("equal tee", [body, branch])]
        if bolts:
            out.append(("bolts", bolts))
        return out
    if kind == 'manifold':
        return manifold(v, P)
    if kind == 'thermo':
        L = max(stub, 150.0)
        body = cyl((-L, 0, 0), (L, 0, 0), P['R'], n=n, paint='pipe')
        return [("pipe", [body]), ("thermometer", thermometer_assembly(P['R'], Y))]
    if kind == 'gauge':
        L = max(stub, 150.0)
        body = cyl((-L, 0, 0), (L, 0, 0), P['R'], n=n, paint='pipe')
        return [("pipe", [body]), ("pressure gauge", gauge_assembly(P['R'], Y))]
    if kind == 'safety':
        return safety_valve(v, P)
    return build_plant(kind, v, P)


def manifold(v, P):
    """A manifold (header): the main pipe with a flange each end and a row of smaller branches rising off it,
    each swept round in a long bend to its own flange, all standing on stands to the ground."""
    n_sides = int(v.get('sides', 24))
    nb = max(1, int(round(float(v.get('branches', 5)))))
    P2 = pipe_spec(v, idx=max(0, P['idx'] - int(round(float(v.get('branch_drop', 2))))))
    R, R2 = P['R'], P2['R']
    zc = max(700.0, R + 550.0)                     # the main pipe's middle above the ground
    pitch = max(P2['F'] + 120.0, 2.6 * P2['D'])
    end_len = max(P['F'], 300.0)
    Lm = 2 * end_len + pitch * (nb - 1)
    groups = []
    C = Centreline([(0.0, 0.0, zc), (Lm, 0.0, zc)])
    C.spans = [(0.0, C.L, X)]
    f0 = end_feature(0.0, 'flange', P, True)
    f1 = end_feature(C.L, 'flange', P, False)
    pipe = [sweep_rings(C, profile_rings(C, R, [f0, f1], 'pipe'), n=max(24, n_sides), bore=R - P['wall'])]
    # the branches: up out of the top of the main, a long bend round to the side, a flange on the end
    rise = max(2.0 * P2['D'], 300.0)
    reach = max(3.0 * P2['D'], 450.0)
    bend = 1.5 * P2['D'] + R2
    for k in range(nb):
        x = end_len + pitch * k
        pts = [(x, 0.0, zc + R * 0.5), (x, 0.0, zc + R + rise), (x, -reach, zc + R + rise)]
        Cb, _n = make_centreline(pts, lambda i, th: bend)
        fb = end_feature(Cb.L, 'flange', P2, False)
        pipe.append(sweep_rings(Cb, profile_rings(Cb, R2, [fb], 'pipe', arc_r=R2), n=n_sides, bore=R2 - P2['wall']))
        # a weld bead where it meets the main pipe
        pipe.append(torus((x, 0.0, zc + R * 0.98), Z, R2 + 2.0, max(2.5, 0.03 * P2['D']), n_big=24, n_small=6,
                          paint='weld'))
    groups.append(("manifold", pipe))
    # stands: two, under the ends
    sups = []
    for x in (end_len * 0.6, Lm - end_len * 0.6):
        o = (x, 0.0, zc)
        sups += [so.mapped(frame_fn(o, X, Y, Z)) for so in support_solids('stands', R, -zc, v)]
    if sups:
        groups.append(("stands", sups))
    return groups


def safety_valve(v, P, at=(0.0, 0.0, 0.0)):
    """A spring safety valve standing up on its inlet flange (with a stub of pipe below if wanted)."""
    stub = max(0.0, float(v.get('stub', 150.0)))
    F2, T, F = P['F2'], P['T'], P['F']
    K, Pn = [], []

    def go(x, r, p=None):
        if K:
            Pn.append(p)
        K.append((x, r))
    if stub > 1:
        go(-P['g'] - T - P['clear'] - stub, P['R'])
        go(-P['g'] - T - P['H'], P['R'], 'pipe')
        go(-P['g'] - T, P['rh'], 'flange')
        go(-P['g'] - T, F2, 'flange')
        go(-P['g'], F2, 'flange')
        go(-P['g'], P['rg'], 'flange')
        go(0.0, P['rg'], 'gasket')
    else:
        go(0.0, P['R'])
    go(0.0, F2, 'valve')
    go(T, F2, 'valve')
    go(T, 0.5 * F2, 'valve')
    go(0.3 * F, 0.62 * F2, 'valve')
    go(0.42 * F, 0.68 * F2, 'valve')
    go(0.62 * F, 0.62 * F2, 'valve')
    go(0.7 * F, 0.5 * F2, 'valve')
    go(0.7 * F, 0.38 * F2, 'valve')
    go(1.55 * F, 0.3 * F2, 'valve')
    go(1.55 * F, 0.22 * F2, 'valve')
    go(1.72 * F, 0.22 * F2, 'valve')
    go(1.72 * F, 0.0, 'valve')
    f = _check_knots(_feat(K, Pn))
    body = straight_part([f], f['x0'], f['x1'], P['R'], n=int(v.get('sides', 24)))
    # outlet (one size up, to the side) and the easing lever; built along x, then stood up
    extra = []
    xo = 0.45 * F
    extra.append(revolve([(0.0, 0.42 * F2), (0.78 * F2, 0.42 * F2), (0.78 * F2, 0.85 * F2),
                          (0.78 * F2 + T, 0.85 * F2), (0.78 * F2 + T, 0.0)], axis_from=(xo, 0, 0), axis=Z,
                         n=20, paint='valve'))
    extra.append(box(1.62 * F, 1.68 * F, -0.06 * F2, 0.06 * F2, -0.05 * F2, 1.05 * F))
    extra.append(cyl((1.65 * F, 0, 1.05 * F), (1.65 * F, 0, 1.12 * F), 0.08 * F2 + 6, n=10, paint='valve'))
    bolts = []
    if stub > 1:
        bolts = [so.mapped(lambda p: (p[0] - P['g'] / 2, p[1], p[2]))
                 for so in bolt_set(-P['g'] / 2 - T, P['g'] / 2 + T, P)]
    up = lambda sols: [so.mapped(frame_fn(at, Z, Y, (-1.0, 0.0, 0.0))) for so in sols]
    out = [("safety valve", up([body] + extra))]
    if bolts:
        out.append(("bolts", up(bolts)))
    return out


# ---------------------------------------------------------------------------
# Yard and forecourt: drums, pumps, cans, bottles, buckets, gas holders. Real sizes, standing on the
# ground (z = 0), in mm. Made with plenty of detail for resin printing; thin rods, handles and hoses are
# never thinner than 'Thinnest rods' on the Print page, so they still print at small scales.
# ---------------------------------------------------------------------------
def _minr(v):
    return max(0.0, float(v.get('min_rod', 0.0))) / 2.0


def _set_thick(v):
    THICK[0] = max(0.0, float(v.get('min_rod', 0.0))) / 2.0
    SMOOTH[0] = float(v.get('smooth', 1.0))


def rod(points, r, v, paint, bend=None, n=12):
    """A round rod or tube along points, its corners bent smoothly (bend radius `bend`, or 2.5 x the rod)."""
    rr = max(r, _minr(v))
    pts = [tuple(p) for p in points]
    if len(pts) > 2:
        br = bend if bend is not None else 2.5 * rr
        C, _n = make_centreline(pts, lambda i, th, br=br: br)
        pts = C.pts
    return sweep(pts, [rr] * len(pts), n=n, paint=paint, up0=perp_up(v_norm(v_sub(pts[1], pts[0]))))


def ridge(a, b, w0, w1, h, origin, eu, ev, en, paint):
    """A raised strip from a to b (2D points on the plane origin + u*eu + v*ev), w0 wide at its foot and w1 at
    its top, standing h out along en (and sunk 1 mm into the surface so it joins it)."""
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay) or 1.0
    dx, dy = (bx - ax) / L, (by - ay) / L
    nx, ny = -dy, dx

    def P(u, w_, s, t):
        uu, vv = u[0] + nx * w_ * s, u[1] + ny * w_ * s
        return v_add(origin, v_add(v_add(v_mul(eu, uu), v_mul(ev, vv)), v_mul(en, t)))
    sa = (ax - dx * w1 * 0.0, ay - dy * w1 * 0.0)
    pts_b = [P(sa, w0 / 2, -1, -1.0), P((bx, by), w0 / 2, -1, -1.0), P((bx, by), w0 / 2, 1, -1.0), P(sa, w0 / 2, 1, -1.0)]
    pts_t = [P(sa, w1 / 2, -1, h), P((bx, by), w1 / 2, -1, h), P((bx, by), w1 / 2, 1, h), P(sa, w1 / 2, 1, h)]
    sol = Solid(paint)
    sol.add(list(reversed(pts_b)))
    sol.add(pts_t)
    for i in range(4):
        j = (i + 1) % 4
        sol.add([pts_b[i], pts_b[j], pts_t[j], pts_t[i]])
    return sol.fix()


# A block font for raised lettering: each letter's outline on a 4 wide x 6 high grid (made from strokes,
# with holes split so every piece is one plain outline), and that outline cut into convex pieces for its face.
GLYPHS = {
    'A': [([(2.0, 2.1), (2.0, 3.1), (0.5, 3.1), (0.5, 4.293), (1.707, 5.5), (2.0, 5.5), (2.0, 6.5), (1.293, 6.5), (-0.5, 4.707), (-0.5, -0.5), (0.5, -0.5), (0.5, 2.1)], [[11, 0, 1, 2], [4, 5, 6, 7], [4, 7, 8, 3], [8, 9, 10, 11, 2, 3]]), ([(4.5, 4.707), (2.707, 6.5), (2.0, 6.5), (2.0, 5.5), (2.293, 5.5), (3.5, 4.293), (3.5, 3.1), (2.0, 3.1), (2.0, 2.1), (3.5, 2.1), (3.5, -0.5), (4.5, -0.5)], [[10, 11, 0, 5, 6, 9], [0, 1, 2, 4, 5], [2, 3, 4], [6, 7, 8, 9]])],
    'B': [([(1.885, -0.5), (1.885, 0.5), (0.5, 0.5), (0.5, 2.5), (1.885, 2.5), (1.885, 3.5), (0.5, 3.5), (0.5, 5.5), (1.885, 5.5), (1.885, 6.5), (-0.5, 6.5), (-0.5, -0.5)], [[11, 0, 1, 2], [11, 2, 3, 6, 7, 10], [3, 4, 5, 6], [7, 8, 9, 10]]), ([(3.207, -0.5), (4.5, 0.793), (4.5, 2.207), (3.707, 3.0), (4.5, 3.793), (4.5, 5.207), (3.207, 6.5), (1.885, 6.5), (1.885, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (2.793, 3.5), (1.885, 3.5), (1.885, 2.5), (2.793, 2.5), (3.5, 1.793), (3.5, 1.207), (2.793, 0.5), (1.885, 0.5), (1.885, -0.5)], [[19, 20, 0, 18], [0, 1, 2, 17, 18], [3, 4, 5, 10, 11], [5, 6, 7, 9, 10], [7, 8, 9], [12, 13, 14, 15], [12, 15, 16, 3, 11], [17, 2, 3, 16]])],
    'C': [([(1.207, 5.5), (2.793, 5.5), (4.0, 4.293), (4.5, 4.793), (4.5, 5.207), (3.207, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 1.207), (4.0, 1.707), (2.793, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 4.793)], [[1, 2, 3, 4, 5], [1, 5, 6, 0], [6, 7, 8, 17], [8, 9, 10, 15], [10, 11, 12, 13, 14], [10, 14, 15], [8, 15, 16], [8, 16, 17], [17, 0, 6]])],
    'D': [([(1.93, 6.5), (1.93, 5.5), (2.593, 5.5), (3.5, 4.593), (3.5, 1.407), (2.593, 0.5), (1.93, 0.5), (1.93, -0.5), (3.007, -0.5), (4.5, 0.993), (4.5, 5.007), (3.007, 6.5)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(-0.5, 6.5), (-0.5, -0.5), (1.93, -0.5), (1.93, 0.5), (0.5, 0.5), (0.5, 5.5), (1.93, 5.5), (1.93, 6.5)], [[6, 7, 0, 5], [1, 2, 3, 4], [1, 4, 5, 0]])],
    'E': [([(3.5, 2.5), (3.5, 3.5), (0.5, 3.5), (0.5, 5.5), (4.5, 5.5), (4.5, 6.5), (-0.5, 6.5), (-0.5, -0.5), (4.5, -0.5), (4.5, 0.5), (0.5, 0.5), (0.5, 2.5)], [[11, 0, 1, 2], [3, 4, 5, 6], [3, 6, 7, 10, 11, 2], [7, 8, 9, 10]])],
    'F': [([(3.5, 2.5), (3.5, 3.5), (0.5, 3.5), (0.5, 5.5), (4.5, 5.5), (4.5, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 2.5)], [[9, 0, 1, 2], [3, 4, 5, 6], [3, 6, 7, 8, 9, 2]])],
    'G': [([(1.207, 5.5), (2.793, 5.5), (4.0, 4.293), (4.5, 4.793), (4.5, 5.207), (3.207, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 3.5), (1.7, 3.5), (1.7, 2.5), (3.5, 2.5), (3.5, 1.207), (2.793, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 4.793)], [[1, 2, 3, 4, 5], [1, 5, 6, 0], [6, 7, 8, 20], [8, 9, 10, 18], [10, 11, 12, 16], [12, 13, 14, 15], [12, 15, 16], [10, 16, 17], [10, 17, 18], [20, 0, 6], [8, 18, 19], [8, 19, 20]])],
    'H': [([(0.5, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 2.5), (3.5, 2.5), (3.5, -0.5), (4.5, -0.5), (4.5, 6.5), (3.5, 6.5), (3.5, 3.5), (0.5, 3.5)], [[11, 0, 1, 2, 3, 4], [5, 6, 7, 8, 9, 10], [11, 4, 5, 10]])],
    'I': [([(3.7, -0.5), (3.7, 0.5), (2.5, 0.5), (2.5, 5.5), (3.7, 5.5), (3.7, 6.5), (0.3, 6.5), (0.3, 5.5), (1.5, 5.5), (1.5, 0.5), (0.3, 0.5), (0.3, -0.5)], [[10, 11, 0, 1, 2, 9], [3, 4, 5, 6, 7, 8], [9, 2, 3, 8]])],
    'J': [([(4.5, 0.793), (4.5, 6.5), (1.0, 6.5), (1.0, 5.5), (3.5, 5.5), (3.5, 1.207), (2.793, 0.5), (1.207, 0.5), (0.0, 1.707), (-0.5, 1.207), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5)], [[11, 12, 0, 6], [1, 2, 3, 4], [1, 4, 5, 0], [7, 8, 9, 10, 11], [0, 5, 6], [6, 7, 11]])],
    'K': [([(4.159, -0.5), (4.5, -0.259), (4.5, 0.159), (2.169, 3.462), (4.5, 5.793), (4.5, 6.207), (4.207, 6.5), (3.793, 6.5), (0.5, 3.207), (0.5, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 1.993), (0.6, 1.893), (1.451, 2.744), (3.741, -0.5)], [[15, 16, 0, 1, 2, 3], [3, 4, 5, 6, 7, 8, 13, 14, 15], [8, 9, 10, 11, 12, 13]])],
    'L': [([(0.5, 0.5), (0.5, 6.5), (-0.5, 6.5), (-0.5, -0.5), (4.5, -0.5), (4.5, 0.5)], [[4, 5, 0, 3], [0, 1, 2, 3]])],
    'M': [([(2.0, 3.901), (0.268, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 4.349), (2.0, 2.099), (3.5, 4.349), (3.5, -0.5), (4.5, -0.5), (4.5, 6.5), (3.732, 6.5)], [[10, 11, 0, 6, 7], [0, 1, 2, 5, 6], [2, 3, 4, 5], [7, 8, 9, 10]])],
    'N': [([(3.5, 1.651), (0.268, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 4.349), (3.732, -0.5), (4.5, -0.5), (4.5, 6.5), (3.5, 6.5)], [[8, 9, 0, 7], [0, 1, 2, 5, 6, 7], [2, 3, 4, 5]])],
    'O': [([(2.0, 6.5), (2.0, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 1.207), (2.793, 0.5), (2.0, 0.5), (2.0, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 5.207), (3.207, 6.5)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(-0.5, 0.793), (0.793, -0.5), (2.0, -0.5), (2.0, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 4.793), (1.207, 5.5), (2.0, 5.5), (2.0, 6.5), (0.793, 6.5), (-0.5, 5.207)], [[10, 11, 0, 6], [0, 1, 2, 4, 5], [2, 3, 4], [7, 8, 9, 10], [0, 5, 6], [6, 7, 10]])],
    'P': [([(1.885, 6.5), (1.885, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (2.793, 3.5), (1.885, 3.5), (1.885, 2.5), (3.207, 2.5), (4.5, 3.793), (4.5, 5.207), (3.207, 6.5)], [[10, 11, 0, 2, 3, 9], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [9, 3, 4]]), ([(-0.5, -0.5), (0.5, -0.5), (0.5, 2.5), (1.885, 2.5), (1.885, 3.5), (0.5, 3.5), (0.5, 5.5), (1.885, 5.5), (1.885, 6.5), (-0.5, 6.5)], [[9, 0, 1, 2, 5, 6], [2, 3, 4, 5], [6, 7, 8, 9]])],
    'Q': [([(1.693, 1.6), (1.925, 1.367), (1.925, 1.833)], [[1, 2, 0]]), ([(1.925, -0.5), (1.925, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 4.793), (1.207, 5.5), (1.925, 5.5), (1.925, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 0.793), (0.793, -0.5)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(4.407, -0.7), (4.7, -0.407), (4.7, 0.007), (4.207, 0.5), (4.5, 0.793), (4.5, 5.207), (3.207, 6.5), (1.925, 6.5), (1.925, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 1.207), (2.4, 2.307), (1.925, 1.833), (1.925, 1.367), (2.793, 0.5), (1.925, 0.5), (1.925, -0.5), (3.207, -0.5), (3.5, -0.207), (3.993, -0.7)], [[19, 20, 0, 1, 2, 3, 11, 15], [3, 4, 5, 10, 11], [5, 6, 7, 9, 10], [7, 8, 9], [11, 12, 13, 14, 15], [15, 16, 17, 18, 19]])],
    'R': [([(1.884, 2.273), (1.884, 3.523), (1.849, 3.5), (0.5, 3.5), (0.5, 5.5), (1.884, 5.5), (1.884, 6.5), (-0.5, 6.5), (-0.5, -0.5), (0.5, -0.5), (0.5, 2.5), (1.732, 2.5)], [[11, 0, 1, 2], [11, 2, 3, 10], [4, 5, 6, 7], [4, 7, 8, 9, 10, 3]]), ([(4.151, -0.5), (4.5, -0.268), (4.5, 0.151), (2.934, 2.5), (3.207, 2.5), (4.5, 3.793), (4.5, 5.207), (3.207, 6.5), (1.884, 6.5), (1.884, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (2.793, 3.5), (2.268, 3.5), (2.139, 3.693), (1.884, 3.523), (1.884, 2.273), (3.732, -0.5)], [[17, 18, 0, 1, 2, 3], [3, 4, 5, 6, 12, 13], [6, 7, 8, 10, 11], [8, 9, 10], [14, 15, 16, 17, 3], [6, 11, 12], [13, 14, 3]])],
    'S': [([(1.207, 5.5), (2.793, 5.5), (4.0, 4.293), (4.5, 4.793), (4.5, 5.207), (3.207, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 3.793), (0.793, 2.5), (2.793, 2.5), (3.5, 1.793), (3.5, 1.207), (2.793, 0.5), (1.207, 0.5), (0.0, 1.707), (-0.5, 1.207), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 2.207), (3.207, 3.5), (1.207, 3.5), (0.5, 4.207), (0.5, 4.793)], [[1, 2, 3, 4, 5], [1, 5, 6, 0], [6, 7, 8, 25, 0], [8, 9, 10, 23], [14, 15, 16, 17, 18], [14, 18, 19, 13], [19, 20, 21, 12, 13], [21, 22, 23, 10], [24, 25, 8], [11, 12, 21], [23, 24, 8], [10, 11, 21]])],
    'T': [([(1.5, -0.5), (2.5, -0.5), (2.5, 5.5), (4.5, 5.5), (4.5, 6.5), (-0.5, 6.5), (-0.5, 5.5), (1.5, 5.5)], [[7, 0, 1, 2], [2, 3, 4, 5, 6, 7]])],
    'U': [([(1.207, 0.5), (0.5, 1.207), (0.5, 6.5), (-0.5, 6.5), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 6.5), (3.5, 6.5), (3.5, 1.207), (2.793, 0.5)], [[1, 2, 3, 4], [1, 4, 5, 0], [5, 6, 7, 11], [7, 8, 9, 10], [7, 10, 11], [5, 11, 0]])],
    'V': [([(2.0, 1.581), (0.36, 6.5), (-0.081, 6.5), (-0.5, 6.36), (-0.5, 5.919), (1.64, -0.5), (2.36, -0.5), (4.5, 5.919), (4.5, 6.36), (4.081, 6.5), (3.64, 6.5)], [[9, 10, 0, 5, 6, 7, 8], [0, 1, 2, 3, 4, 5]])],
    'W': [([(1.813, 4.7), (1.067, 2.257), (0.431, 6.5), (-0.037, 6.5), (-0.5, 6.431), (-0.5, 5.963), (0.469, -0.5), (1.27, -0.5), (2.0, 1.889), (2.73, -0.5), (3.531, -0.5), (4.5, 5.963), (4.5, 6.431), (4.037, 6.5), (3.569, 6.5), (2.933, 2.257), (2.187, 4.7)], [[15, 16, 0, 1, 8], [1, 2, 3, 4, 5, 6, 7], [1, 7, 8], [8, 9, 10, 15], [10, 11, 12, 13, 14, 15]])],
    'X': [([(4.151, -0.5), (4.5, -0.268), (4.5, 0.151), (2.601, 3.0), (4.5, 5.849), (4.5, 6.268), (4.151, 6.5), (3.732, 6.5), (2.0, 3.901), (0.268, 6.5), (-0.151, 6.5), (-0.5, 6.268), (-0.5, 5.849), (1.399, 3.0), (-0.5, 0.151), (-0.5, -0.268), (-0.151, -0.5), (0.268, -0.5), (2.0, 2.099), (3.732, -0.5)], [[18, 19, 0, 1, 2, 3], [18, 3, 4, 5, 6, 7, 8], [18, 8, 9, 10, 11, 12, 13], [18, 13, 14, 15, 16, 17]])],
    'Y': [([(1.5, -0.5), (2.5, -0.5), (2.5, 2.849), (4.5, 5.849), (4.5, 6.268), (4.151, 6.5), (3.732, 6.5), (2.0, 3.901), (0.268, 6.5), (-0.151, 6.5), (-0.5, 6.268), (-0.5, 5.849), (1.5, 2.849)], [[12, 0, 1, 2], [12, 2, 3, 4, 5, 6, 7], [12, 7, 8, 9, 10, 11]])],
    'Z': [([(0.934, 0.5), (4.5, 5.849), (4.5, 6.5), (-0.5, 6.5), (-0.5, 5.5), (3.066, 5.5), (-0.5, 0.151), (-0.5, -0.5), (4.5, -0.5), (4.5, 0.5)], [[8, 9, 0, 7], [0, 1, 2, 5, 6, 7], [2, 3, 4, 5]])],
    '0': [([(2.0, 6.5), (2.0, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 1.207), (2.793, 0.5), (2.0, 0.5), (2.0, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 5.207), (3.207, 6.5)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(-0.5, 0.793), (0.793, -0.5), (2.0, -0.5), (2.0, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 4.793), (1.207, 5.5), (2.0, 5.5), (2.0, 6.5), (0.793, 6.5), (-0.5, 5.207)], [[10, 11, 0, 6], [0, 1, 2, 4, 5], [2, 3, 4], [7, 8, 9, 10], [0, 5, 6], [6, 7, 10]])],
    '1': [([(4.1, -0.5), (4.1, 0.5), (2.7, 0.5), (2.7, 6.5), (1.993, 6.5), (0.093, 4.6), (0.8, 3.893), (1.7, 4.793), (1.7, 0.5), (0.3, 0.5), (0.3, -0.5)], [[9, 10, 0, 1, 2, 8], [2, 3, 4, 7, 8], [4, 5, 6, 7]])],
    '2': [([(3.207, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 4.793), (0.0, 4.293), (1.207, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (-0.5, 0.207), (-0.5, -0.5), (4.5, -0.5), (4.5, 0.5), (1.207, 0.5), (4.5, 3.793), (4.5, 5.207)], [[14, 15, 0, 6, 7], [0, 1, 2, 3, 5], [3, 4, 5], [8, 9, 10, 13, 14], [10, 11, 12, 13], [0, 5, 6], [14, 7, 8]])],
    '3': [([(3.207, -0.5), (4.5, 0.793), (4.5, 2.207), (3.707, 3.0), (4.5, 3.793), (4.5, 5.207), (3.207, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 4.793), (0.0, 4.293), (1.207, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (2.793, 3.5), (0.9, 3.5), (0.9, 2.5), (2.793, 2.5), (3.5, 1.793), (3.5, 1.207), (2.793, 0.5), (1.207, 0.5), (0.0, 1.707), (-0.5, 1.207), (-0.5, 0.793), (0.793, -0.5)], [[25, 26, 0, 22, 24], [0, 1, 2, 20, 21], [3, 4, 5, 13, 14], [5, 6, 7, 12], [7, 8, 9, 10, 11], [7, 11, 12], [15, 16, 17, 18], [15, 18, 19, 3, 14], [22, 23, 24], [5, 12, 13], [21, 22, 0], [3, 19, 20, 2]])],
    '4': [([(1.991, 5.447), (1.991, 3.727), (2.5, 4.44), (2.5, 2.3), (1.991, 2.3), (1.991, 1.3), (2.5, 1.3), (2.5, -0.5), (3.5, -0.5), (3.5, 1.3), (4.5, 1.3), (4.5, 2.3), (3.5, 2.3), (3.5, 6.5), (2.743, 6.5)], [[13, 14, 0, 1, 2], [13, 2, 3, 6, 7, 8, 9, 12], [3, 4, 5, 6], [9, 10, 11, 12]]), ([(-0.5, 1.3), (1.991, 1.3), (1.991, 2.3), (0.972, 2.3), (1.991, 3.727), (1.991, 5.447), (-0.5, 1.96)], [[5, 6, 0, 3, 4], [0, 1, 2, 3]])],
    '5': [([(0.5, 3.9), (0.5, 5.5), (4.5, 5.5), (4.5, 6.5), (-0.5, 6.5), (-0.5, 2.9), (2.793, 2.9), (3.5, 2.193), (3.5, 1.207), (2.793, 0.5), (1.207, 0.5), (0.0, 1.707), (-0.5, 1.207), (-0.5, 0.793), (0.793, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 2.607), (3.207, 3.9)], [[17, 18, 0, 6], [1, 2, 3, 4], [1, 4, 5, 0], [10, 11, 12, 13, 14], [10, 14, 15, 9], [15, 16, 17, 8], [0, 5, 6], [17, 6, 7], [17, 7, 8], [8, 9, 15]])],
    '6': [([(1.951, 3.9), (1.951, 2.9), (2.793, 2.9), (3.5, 2.193), (3.5, 1.207), (2.793, 0.5), (1.951, 0.5), (1.951, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 2.607), (3.207, 3.9)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(1.951, 6.5), (1.951, 5.5), (2.793, 5.5), (4.0, 4.293), (4.5, 4.793), (4.5, 5.207), (3.207, 6.5)], [[5, 6, 0, 2, 3, 4], [0, 1, 2]]), ([(-0.5, 0.793), (0.793, -0.5), (1.951, -0.5), (1.951, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 2.9), (1.951, 2.9), (1.951, 3.9), (0.5, 3.9), (0.5, 4.793), (1.207, 5.5), (1.951, 5.5), (1.951, 6.5), (0.793, 6.5), (-0.5, 5.207)], [[14, 15, 0, 10], [0, 1, 2, 4, 5], [2, 3, 4], [6, 7, 8, 9], [11, 12, 13, 14], [0, 5, 6, 9, 10], [10, 11, 14]])],
    '7': [([(4.5, 5.896), (4.5, 6.5), (-0.5, 6.5), (-0.5, 5.5), (3.238, 5.5), (0.742, -0.26), (1.296, -0.5), (1.728, -0.5)], [[6, 7, 0, 1, 4, 5], [1, 2, 3, 4]])],
    '8': [([(2.0, 6.5), (2.0, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 4.207), (2.793, 3.5), (2.0, 3.5), (2.0, 2.5), (2.793, 2.5), (3.5, 1.793), (3.5, 1.207), (2.793, 0.5), (2.0, 0.5), (2.0, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 2.207), (3.707, 3.0), (4.5, 3.793), (4.5, 5.207), (3.207, 6.5)], [[19, 20, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 17, 4], [11, 12, 13, 14], [11, 14, 15, 16, 10], [17, 18, 19, 3, 4], [10, 16, 17, 9]]), ([(-0.5, 5.207), (-0.5, 3.793), (0.293, 3.0), (-0.5, 2.207), (-0.5, 0.793), (0.793, -0.5), (2.0, -0.5), (2.0, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 1.793), (1.207, 2.5), (2.0, 2.5), (2.0, 3.5), (1.207, 3.5), (0.5, 4.207), (0.5, 4.793), (1.207, 5.5), (2.0, 5.5), (2.0, 6.5), (0.793, 6.5)], [[19, 20, 0, 1, 16, 17], [2, 3, 4, 11], [4, 5, 6, 8, 9], [6, 7, 8], [11, 12, 13, 14], [11, 14, 15, 2], [17, 18, 19], [4, 9, 10], [11, 10, 4], [16, 1, 2, 15]])],
    '9': [([(2.049, -0.5), (2.049, 0.5), (1.207, 0.5), (0.0, 1.707), (-0.5, 1.207), (-0.5, 0.793), (0.793, -0.5)], [[5, 6, 0, 2, 3, 4], [0, 1, 2]]), ([(2.049, 2.1), (2.049, 3.1), (1.207, 3.1), (0.5, 3.807), (0.5, 4.793), (1.207, 5.5), (2.049, 5.5), (2.049, 6.5), (0.793, 6.5), (-0.5, 5.207), (-0.5, 3.393), (0.793, 2.1)], [[10, 11, 0, 2, 3], [0, 1, 2], [5, 6, 7, 8], [5, 8, 9, 4], [10, 3, 4, 9]]), ([(2.793, 0.5), (2.049, 0.5), (2.049, -0.5), (3.207, -0.5), (4.5, 0.793), (4.5, 5.207), (3.207, 6.5), (2.049, 6.5), (2.049, 5.5), (2.793, 5.5), (3.5, 4.793), (3.5, 3.1), (2.049, 3.1), (2.049, 2.1), (3.5, 2.1), (3.5, 1.207)], [[0, 1, 2, 3], [0, 3, 4, 15], [4, 5, 6, 10], [6, 7, 8, 9], [6, 9, 10], [11, 12, 13, 14], [4, 10, 11, 14, 15]])],
    '-': [([(3.7, 3.5), (0.3, 3.5), (0.3, 2.5), (3.7, 2.5)], [[2, 3, 0, 1]])],
    '.': [([(1.5, 0.9), (1.5, -0.5), (2.5, -0.5), (2.5, 0.9)], [[2, 3, 0, 1]])],
    '/': [([(3.3, 6.5), (-0.276, -0.206), (0.275, -0.5), (0.7, -0.5), (4.276, 6.206), (3.725, 6.5)], [[4, 5, 0, 1, 2, 3]])],
    '&': [([(1.545, 6.452), (1.545, 5.038), (2.007, 5.5), (2.35, 5.5), (2.7, 5.033), (2.7, 4.827), (1.832, 4.067), (1.545, 4.488), (1.545, 2.487), (1.641, 2.572), (2.642, 1.103), (2.16, 0.5), (1.545, 0.5), (1.545, -0.5), (2.64, -0.5), (3.232, 0.239), (3.736, -0.5), (4.154, -0.5), (4.5, -0.264), (4.5, 0.154), (3.885, 1.056), (4.5, 1.825), (4.5, 2.24), (3.922, 2.703), (3.296, 1.92), (2.399, 3.235), (3.7, 4.373), (3.7, 5.367), (2.85, 6.5), (1.593, 6.5)], [[28, 29, 0, 1, 2], [28, 2, 3], [28, 3, 4], [28, 4, 5, 27], [6, 7, 8, 9], [6, 9, 10, 25], [11, 12, 13, 14, 15], [15, 16, 17, 18, 19, 20], [20, 21, 22, 23, 24], [20, 24, 25, 10, 15], [25, 26, 27, 5, 6], [10, 11, 15]]), ([(0.5, 5.407), (0.5, 4.246), (1.074, 3.404), (-0.5, 2.027), (-0.5, 0.793), (0.793, -0.5), (1.545, -0.5), (1.545, 0.5), (1.207, 0.5), (0.5, 1.207), (0.5, 1.573), (1.545, 2.487), (1.545, 4.488), (1.5, 4.554), (1.5, 4.993), (1.545, 5.038), (1.545, 6.452)], [[15, 16, 0, 1, 14], [2, 3, 4, 10], [4, 5, 6, 8, 9], [6, 7, 8], [10, 11, 12, 13, 2], [14, 1, 2, 13], [4, 9, 10]])],
    '^': [([(1.5, 6.5), (1.5, 6.133), (-0.5, 2.633), (-0.5, 2.21), (0.186, 1.818), (1.5, 4.117), (1.5, -0.5), (2.5, -0.5), (2.5, 4.117), (3.814, 1.818), (4.5, 2.21), (4.5, 2.633), (2.5, 6.133), (2.5, 6.5)], [[12, 13, 0, 1], [12, 1, 2, 3, 4, 5], [12, 5, 6, 7, 8], [8, 9, 10, 11, 12]])],
}
FONT = GLYPHS


def text_strokes(text, height, origin, eu, ev, en, depth, paint, centre=True):
    """Raised block letters on a flat face: origin is the middle (or left end) of the text's baseline. Each
    letter is a proper outline pushed out (sunk 1 mm into the surface so it joins it) - clean corners."""
    unit = height / 6.0
    adv = 5.6 * unit
    total = adv * len(text) - 1.6 * unit
    x0 = -total / 2.0 if centre else 0.0
    out = []

    def P(u, v, t):
        return v_add(origin, v_add(v_add(v_mul(eu, u), v_mul(ev, v)), v_mul(en, t)))
    for k, ch in enumerate(text.upper()):
        for poly, parts in GLYPHS.get(ch, []):
            uv = [(x0 + k * adv + x * unit, y * unit) for x, y in poly]
            bot = [P(u, v, -1.0) for u, v in uv]
            top = [P(u, v, depth) for u, v in uv]
            sol = Solid(paint)
            for ix in parts:
                sol.add([top[i] for i in ix])
                sol.add([bot[i] for i in reversed(ix)])
            n = len(uv)
            for i in range(n):
                j = (i + 1) % n
                sol.add([bot[i], bot[j], top[j], top[i]])
            out.append(sol.fix())
    return out


def text_round(text, height, centre, axis_z, radius, facing, depth, paint, taper=0.0):
    """Raised letters round a cylinder (axis up z), each letter on its own flat, centred on the angle facing.
    taper: how much the radius grows per mm up (a tapered bucket), so the letters lie on the side."""
    unit = height / 6.0
    adv = 5.6 * unit
    out = []
    n = len(text)
    a0 = math.atan2(facing[1], facing[0])
    for k, ch in enumerate(text):
        da = (k - (n - 1) / 2.0) * adv / radius
        a = a0 + da
        er = (math.cos(a), math.sin(a), 0.0)
        eu = (-math.sin(a), math.cos(a), 0.0)
        ev = v_norm((er[0] * taper, er[1] * taper, 1.0))
        en = v_cross(eu, ev)
        o = (centre[0] + er[0] * radius, centre[1] + er[1] * radius, axis_z)
        out += text_strokes(ch, height, o, eu, ev, en, depth, paint)
    return out


def rivet(p, n, size, paint):
    return revolve([(0.0, size * 0.5), (size * 0.4, size * 0.42), (size * 0.7, 0.0)], axis_from=v_sub(p, v_mul(n, size * 0.2)),
                   axis=n, n=8, paint=paint)


# ------------------------------------------------------------------ drums
DRUM_D, DRUM_H = 572.0, 851.0           # a 205 litre (45 gallon / 55 US gallon) steel drum


def drum_stations(h=DRUM_H, d=DRUM_D):
    """A steel drum's outline: the rolled chimes (rims) and the lid sunk a little inside them, two rolling hoops."""
    r = d / 2.0
    hoop = 7.0
    st = [(8.0, 0.0), (8.0, r - 14.0), (0.0, r - 8.0), (0.0, r - 2.0), (4.0, r + 3.0), (14.0, r + 3.0), (20.0, r)]
    for zc in (h / 3.0, 2.0 * h / 3.0):
        st += [(zc - 14.0, r), (zc - 7.0, r + hoop), (zc + 7.0, r + hoop), (zc + 14.0, r)]
    st += [(h - 20.0, r), (h - 14.0, r + 3.0), (h - 4.0, r + 3.0), (h, r - 2.0), (h, r - 8.0), (h - 8.0, r - 14.0),
           (h - 8.0, 0.0)]
    return st


def drum_body(v, at=(0.0, 0.0, 0.0), axis=Z, up0=None):
    out = [revolve(drum_stations(), axis_from=at, axis=axis, n=48, paint='drum', up0=up0)]
    return out


def drum_bungs_on(top, eu, ev, en, paint='drum'):
    """The bungs on a drum's lid: the 2 inch and 3/4 inch, each a raised flange with a hex-headed plug."""
    r = DRUM_D / 2.0
    out = []
    for off, rf, rp in ((r * 0.62, 38.0, 24.0), (-r * 0.62, 22.0, 13.0)):
        c = v_add(top, v_mul(eu, off))
        out.append(revolve([(0.0, rf), (6.0, rf), (6.0, rf * 0.8), (8.0, rf * 0.8), (8.0, 0.0)],
                           axis_from=v_sub(c, v_mul(en, 2.0)), axis=en, n=20, paint=paint))
        out.append(hexagon(v_add(c, v_mul(en, 6.0)), v_add(c, v_mul(en, 18.0)), rp * 1.5, paint='steel', up0=ev))
    return out


def drum_seam(v, at, axis, side, paint='drum'):
    """The welded side seam running up the drum."""
    s = v_norm(side)
    p0 = v_add(at, v_add(v_mul(axis, 22.0), v_mul(s, DRUM_D / 2.0 - 1.0)))
    p1 = v_add(at, v_add(v_mul(axis, DRUM_H - 22.0), v_mul(s, DRUM_D / 2.0 - 1.0)))
    return [cyl(p0, p1, 3.0, n=6, paint=paint)]


def yard_drum(v):
    out = drum_body(v)
    out += drum_bungs_on((0.0, 0.0, DRUM_H - 8.0), X, Y, Z)
    out += drum_seam(v, (0, 0, 0), Z, (0.0, -1.0, 0.0))
    return [("oil drum", out)]


def yard_drum_tap(v):
    """A drum lying on its side on a timber cradle, a brass tap in its lower bung, and a drip tray under it."""
    r = DRUM_D / 2.0
    zc = r + 340.0
    out = drum_body(v, (-DRUM_H / 2.0, 0.0, zc), X, Z)
    xe = DRUM_H / 2.0 - 8.0                           # the end's lid, sunk inside the chime
    out += drum_bungs_on((xe, 0.0, zc), (0.0, 0.0, -1.0), Y, X)
    out += drum_seam(v, (-DRUM_H / 2.0, 0.0, zc), X, (0.0, 0.0, 1.0))
    # the tap screwed into the big (lower) bung
    zt = zc - r * 0.62
    tr = max(10.0, _minr(v))
    out.append(cyl((xe + 14.0, 0, zt), (xe + 80.0, 0, zt), tr, n=12, paint='brass'))
    out.append(revolve([(0.0, 26.0), (46.0, 26.0), (46.0, 0.0)], axis_from=(xe + 80.0, 0.0, zt + 23.0), axis=(0.0, 0.0, -1.0),
                       n=14, paint='brass'))                                         # the tap body
    out.append(revolve([(0.0, tr), (40.0, tr * 0.85), (40.0, 0.0)], axis_from=(xe + 80.0, 0.0, zt - 23.0),
                       axis=(0.0, 0.0, -1.0), n=12, paint='brass'))                  # the spout
    out.append(cyl((xe + 80.0, 0, zt + 23.0), (xe + 80.0, 0, zt + 40.0), tr * 0.6, n=8, paint='brass'))
    out.append(box(xe + 72.0, xe + 88.0, -60.0, 60.0, zt + 40.0, zt + 52.0, paint='brass'))  # the tee handle
    # the cradle: two timber frames with curved tops the drum sits in, joined by rails, on feet
    for x in (-DRUM_H * 0.3, DRUM_H * 0.3):
        top = [(r * math.sin(math.radians(a)), zc - r * math.cos(math.radians(a))) for a in range(45, -46, -9)]
        poly = [(-r * 0.85, 60.0), (r * 0.85, 60.0), (r * 0.85, zc - r * 0.6)] + top + [(-r * 0.85, zc - r * 0.6)]
        out.append(extrude(poly, x - 38.0, x + 38.0, axes='yzx', paint='wood'))
        out.append(box(x - 50.0, x + 50.0, -r * 0.95, r * 0.95, 0.0, 60.0, paint='wood'))
        for sy in (-1, 1):
            out.append(hexagon((x + 39.0, sy * r * 0.6, zc - r * 0.75), (x + 47.0, sy * r * 0.6, zc - r * 0.75), 22.0,
                               paint='steel', up0=Z))
    for sy in (-1, 1):
        y0 = sy * r * 0.7
        out.append(box(-DRUM_H * 0.3 - 38.0, DRUM_H * 0.3 + 38.0, y0 - 35.0, y0 + 35.0, 160.0, 230.0, paint='wood'))
    # drip tray under the tap: a base and four low sides
    x0, x1 = xe + 20.0, xe + 200.0
    tray = [box(x0, x1, -150.0, 150.0, 0.0, 6.0, paint='steel')]
    for a, b, c, d in ((x0, x0 + 5.0, -150.0, 150.0), (x1 - 5.0, x1, -150.0, 150.0), (x0 + 5.0, x1 - 5.0, -150.0, -145.0),
                       (x0 + 5.0, x1 - 5.0, 145.0, 150.0)):
        tray.append(box(a, b, c, d, 3.0, 55.0, paint='steel'))
    return [("drum on a cradle", out), ("drip tray (separate)", tray)]


def yard_drum_pump(v):
    """An upright drum with a rotary hand pump in its big bung: suction tube, pump body, crank and spout."""
    out = drum_body(v)
    out += drum_bungs_on((0.0, 0.0, DRUM_H - 8.0), X, Y, Z)[2:]          # the small bung (the pump has the big one)
    out += drum_seam(v, (0, 0, 0), Z, (0.0, -1.0, 0.0))
    r = DRUM_D / 2.0
    x0 = r * 0.62
    top = DRUM_H - 8.0
    tr = max(17.0, _minr(v))
    # the threaded adaptor in the bung, and the pump's upright tube
    out.append(revolve([(0.0, 38.0), (6.0, 38.0), (6.0, 30.0), (26.0, 30.0), (26.0, 0.0)], axis_from=(x0, 0.0, top - 2.0),
                       axis=Z, n=6, paint='steel', phase=0.0))
    zb = top + 300.0                                  # middle of the pump body
    out.append(cyl((x0, 0, top + 20.0), (x0, 0, zb - 60.0), tr, n=14, paint='pumpred'))
    # the pump body: a drum shaped case on its side, its face to +y, with a bolted cover
    out.append(revolve([(-50.0, 0.0), (-50.0, 80.0), (-44.0, 86.0), (36.0, 86.0), (40.0, 92.0), (52.0, 92.0), (52.0, 0.0)],
                       axis_from=(x0, 0.0, zb), axis=Y, n=36, paint='pumpred', up0=Z))
    for k in range(6):
        a = 2 * math.pi * k / 6
        p = (x0 + 80.0 * math.cos(a), 52.0, zb + 80.0 * math.sin(a))
        out.append(hexagon(p, v_add(p, (0, 6.0, 0)), 12.0, paint='steel', up0=Z))
    # the inlet and outlet bosses
    out.append(revolve([(0.0, tr + 8.0), (30.0, tr + 8.0), (30.0, 0.0)], axis_from=(x0, 0.0, zb - 85.0), axis=Z, n=14,
                       paint='pumpred'))
    # the crank: hub, arm and turning handle
    out.append(cyl((x0, 52.0, zb), (x0, 78.0, zb), 26.0, n=16, paint='steel', up0=Z))
    out.append(box(x0 - 14.0, x0 + 14.0, 70.0, 84.0, zb - 10.0, zb + 175.0, paint='steel'))
    out.append(cyl((x0, 70.0, zb + 165.0), (x0, 84.0, zb + 165.0), 20.0, n=14, paint='steel', up0=Z))
    out.append(rod([(x0, 82.0, zb + 165.0), (x0, 190.0, zb + 165.0)], 15.0, v, 'wood', n=14))
    out.append(cyl((x0, 186.0, zb + 165.0), (x0, 196.0, zb + 165.0), max(18.0, _minr(v) + 3), n=14, paint='wood', up0=Z))
    # the spout: up out of the body, over and down, with a hose tail at the end
    sr = max(14.0, _minr(v))
    out.append(rod([(x0, 0.0, zb + 70.0), (x0, 0.0, zb + 150.0), (x0 + 230.0, 0.0, zb + 150.0),
                    (x0 + 230.0, 0.0, zb + 40.0)], sr, v, 'pumpred', bend=45.0, n=14))
    out.append(revolve([(0.0, sr + 2.0), (12.0, sr + 2.0), (12.0, sr), (40.0, sr - 2.0), (40.0, 0.0)],
                       axis_from=(x0 + 230.0, 0.0, zb + 45.0), axis=(0.0, 0.0, -1.0), n=14, paint='steel'))
    return [("drum with hand pump", out)]


# ------------------------------------------------------------------ jerry cans
# The 20 litre jerry can, modelled as a mesh: the two pressed halves with rounded edges and the seam between them,
# the X and the square pressed into each side, the dip in the top with the three handles over it, and the
# spout with its cap and clamp lever on the sloping corner.
JERRY_MESH = (
    "c-mB53A|2K_rBzd5He)Sm?Wu$BI7=LBb87oLK#vap}K}7ZpuvFWc~`3kjN0Cf%kpQL&%i*Ual#rG)caO|9RGa)_u?a{(krOK4+b^_g;HidpLWq"
    "_4Bo9X}^?BOZ)7*o7T^o6HE3k_It4ER*xs2KOSUWsj$9xY?|OTUsPP*s^{Cuv~%-==XzEUoU7qmL7`aH^&iGZ3B7Qun*|>%vNo92^_KNNHy$Z*"
    "&Uo=gp|>9La<Hz^O@a}&*{pIB59qgDzE0A*IG|Z@Zd7r>t#0WSH0V)Qc$SoXEXX)mO7KHH?-4rU*}Ldx13GZY7OPF#Ro4rC@Sh2S!QZ=SmEgH!"
    "H%Odc#y<_-T2Nl_)W%zaXOEO#pO!XL@>pt2DZ!xkm{CSB<p1TX>jfh$WD|Ok_eEylMxVVMq@|S=T;!nww#T6xL!6$hH>hJ^3sn|8Vo0r^-oXlj"
    "PnRtmy!$~l!MlE39JG4qX2HAdG@+y1AWx4O)rAfjP@cf^OKu2;v?wRI(B4y~sx2Y-aH*1JUdd8|`!0IUOuV6z<grro{PyJv9z(X)ZK_KB0%xtR"
    "D0IYsaF@s3Z~8O%B+c^xKmDM`h-b<mU#FnA+~_grcW?0+aduwn%MCo&|Lrk&uK(NT1voA3R>7X%(<R-?g++$^57!iobeoR(+)R3+pqF9m`+~vq"
    "=L=PWwnqvG{hsr)4KU~<a^DyX>XT3Ck3BNgARfrDy~>yXVS$r%UYD@I`Cc6^{J^bCW(21j6_fV!=#bu$7V=g7&RtEw4?K3|`X*oA>iN^sG6G<v"
    "Rp!zZ0}L7Z=PNI90vE4aUU(3;;OYN10Uh|?$KP!N*?>`Z1zs&G<)CQ+{~pY4>}5_*4y^fgV=rfV^68iBH}o>3hccw4wP|=d33(Rf?`}W(<80E)"
    "mTpJZ$QHc6V<&t49*=*U_k>+|B~x&hQIA^<yYR|uIXok4j9?p%B~ooTmOvZ!?KYM`yY+1{mOz{IZ9A4g+xG1+mOwl7^&3n0_TX`<4a5>?1HKK%"
    "5~*^CB~T7N@392(?#m>WK$-Y*h$T=CX=w*V=1+>WwU7O0cTT>L_ZK?Mko;Ep^+a;Pl_^pt;0In^x{DpWcSjBnu$I;Lx9!L&D~$(b;?tTe@$?$q"
    "RCpR+lO58lg?M!MU(nS#Rw~))lL<)|<Z<=u+?yPln2_B2Qz6&lOoK4pF~Z~fdn|$e?)!Kwfj;Q_bu58??dvy|K>b309=vjA0(ug94;Xq6x)fOT"
    "FfjBm>Sa*A#u6v$3mEzY`WZaX&(Qf5FYS+m2l^9q)t|u7pBM|kgRs!~6`%Vku6i37@?cy5M!LhRRtja#5dPt=qTpw1Z41sgPrv!IIYIIsj~^;K"
    "C;0s~k8c_^JGkkU@`8sf&j>C)>2cKuh6Sh1je;lbO=?(!u#D3nPR3&p&)L?VzhAix!GrgCe6s)gAp4yvf)_6PF(}*F<2Tl3hkE-a!E;{7Z|nT*"
    ")9o?xQ;o+&;xUMaVGY7kHUrsEFDM5cr+_g|{aC)F#CgN)Cjyi$=opV`Pb@C<wHHkA>6+^VAKH9tu=Kk!f|otmB4|~htl%p}?hnfS&(o*hc%RZu"
    "gl<4DTiB<yykfba?044-UXUmoy!l~K!R@mDFjN2X^s`UhplKPT#jplp$z#C7cnsnxRJELheKX(eVAJ!ytjgS+q1XVk9!;bk4eAl&1=^vG7r^NI"
    "7*l|C+(CQOaR(Uu7_)%E|N1H4X3%b5`Jcz&uhpWmVDR7YfXCpkd)e1@;{|yw+kinEAl-n@Hek>OppzjFbP@CqFmw^d1@sFY7euyjJc3>V55@)P"
    "C1B`w(7}VT34IxK)&HRD*aVC*&W}?W@uSnqah%GCZ~yE%j#FXXwJ5@IDkFYoNP(c{=t6=&zG0u)e#^Cjr#!X8G=0n0b<YEr%)>)GE_u}@GyN$a"
    "HZ3h~*d7ep1Nlva-+=#OiED)awm;*BX_-h`25BK*kYC3>@Za02K)|pDVRgQ7e9Atjb0m-b901sU(_VDxvg#S`k%{93_nJJ`>3DR!&O)c-1^Bi7"
    "0BhUuar(ZzW7$3z%Htwqw9|1JSjS?|<HyhzFRTi{-+9`<HuuJs$zktKOy1SDP>wwJcl%THJal-UtMei+PUm}r_U^VicKA5G-Uils_jF%AtP6v>"
    "2(i<8S(?9n@@T>7$xZ7D=ak8#rwhB$Up|)HU36OVf!_<etQN(RDrfP3iwXaNEC1RyCqle+T5?sfG`FBx8IeD}Gj~qdeI+xT=IhXvjL3L2+^sHM"
    "T=1kni{#)wR}XV4Pf#x-XDqvEUWQAJcf;M}5yh>hTk(T3R?`i6Y^toPSsfq4_^qau*5E3U$J|-M%{l*5fV39nE(M%Wobkku3FNm;ol@Yp%CGdL"
    "+Xv?GxBYuyPMq<bgTWJMSdK>q;}LbQf$pV#Hqg)1{|5S>y3Rn?QO_9Y8R{Pc{X?B&B09&QJ#ZW}7ze4_4RkyExQX;}6Y1k7(#H+@IQx`An^7Hw"
    "wykNQ&9nVTThe*H_7SvmVAY4fI^TOV*T*h3S6rM!|M;Iza{686?Ms}_AxHeS#Ob`Tc<ZH3*B1>x+vjwR0IchXh0h;wx{d(WwZ_&@4me$J0_z&H"
    "-E{|@u04Tuy_xaa5%=;4zuvrc=TWEY4y2{)5yY?SO~k2dQiRnt>96GvJ6(?;tgcfKR@Z<?SJ!=rXZ8laPR#w}Avbim$M;S<<k~wgPrtm!T-6W#"
    "nh`wzdCFt(Tz$%~88<9A?1o-dPQn7e@`+!E_C9jh<(}wyfOTE@=kX&>*GgVak0Gb72O*oT2S=_w<aEsl`E^}ctkMzp_2Yi6jdEL5(qqWneuH0k"
    "|4{0<TQuFT&4C~7>*-S;IPN}jo(`<*@l`(_cX___Yu>l_9Cf-jzp-_un{azk;c1e{bXkQ;3w=?gEa3;e^~p@v?j65=|I%hTUB5qg&q?72K2RXr"
    ">6-o6u`J;S{Y(u{2hO`C+jV;0ub0<8AIfm6$5+ii>K?7**V-4_WVwekD+!+bdX{_iQ@<YX(<IaB8obh|6Ykhhzm8t`_(}Kbk&=Qxx%-sUHTBMK"
    "PPwaF`8D;d5~o~h-FIB_3;g=BqfXbDpFV%g=^D1*t65Ihut!Q{yYzB??fJm|V@}tb<Ni4&bnxdroh2CjFTI-WbPfCIyll7m@1m0TS$CWg9@O<S"
    "_ndaRmYmnkV`-m-PB>kMep%RK#8YiSw$pWJ+3u&Eu04^*9~%0#C*t&SriXH#cBwVy8K-N{asQllx{gb=&sZYWK4S^APhBUX9s2r;B~tYjOQh;6"
    "mPplCEP?vcwPdP}!uWIQD3(aoQ7n;?KbFuk0fwBZHPjiW>%{YaFLk<3gdS^g`$`!{UN{tYaobJkEo*LZlUqI~_^<O@+_~D13jXP#&92nrZ3MrZ"
    "ce6YB+Y-TR8y$8Vm+wq!+W^)w2iCd(*7EoKzHCd@A1Pt~-n+w@+ye#QS#X<c{PR%3OMcttMhtmF@T4|7+^i-`1^@ZTVfUk3A^5?*N8IAHxsn#>"
    "7gv5D7_$AHXMtewEN|@PJQKD(V9-AZ+su|0TZDe$#4*93fAn*fd#mJELf@9_n9J<GS#Z5W9)st%b6FA(@>^(rwuA*PJ~mr;fIGjI?S__1O4xBD"
    "kGWBQdYqi*G2$6IKkP4Od|Kto9uo}u;p$l~|Lto8PaB#k@&J#zE=%GBZZS1W;z3&9HSuXl-?=^89qP0q34OBiQkKYu^3U7+w8#vc>#5TsC-B3K"
    "PP>!!RwmKcO8nx(0%vAri#&+4+4_^N{@gV}A6NU7`)|M1zTR6M6*+;A^f~I<eedh#r>RGT2XcP(M5fSzKc077>Q45%h8=gytIroXOXbaU_q{$("
    "@W9OD?wYDg1vej;<t{w7MDTAfWVuUA77DJuHq$-*{KtaxWM&FKWP721w(tX&@02Y(z_)KbDPe)zE;uRa0^6TYNV>r9ZPoS=>e3UZS?}R~=AqMU"
    "Kj~rnIW1+5ay$0FQ(^!5JUR62z~nQ9PrC;`Tb=Cn=Rl#482DxKjt>S%*_O$T@);EVpO*Lseb+N5{ubXpmlOYriw{ZspAOoQ+*z}0^4?3Q-J#hV"
    "lkczZn_QYa?Y=p&Rp@1^o^{VoPYNBlYNLe6c697%_ubh<@~zlQ$qsLyc54o=OOE<2Jz4Fg(;_GEf$z=;-qfOZvh<j95)a}`zkJU9wd*~Jr`n|x"
    "Zq5C(1Yh6egnMqn`+~13dD2}qa#eD}x`D~}zdhx8zPc>=QJ#UxLfuZe?jNsA{`g^74x3N8ZcCRY=N%uAtbYF~cX7|6Wbxbsl5eidcI!S_ATm_H"
    "KHKGgX}-kS``k(D1h22&dl|S*vj4xQog2JEFl2tJ$`-+p8S;P9s&n$KS>L&K^Akb`1|2vp?Yxv{%fhX4%Cpw4#!{XrLtrgKVB{TPA6{l89@Nq3"
    ">+jB~qt(^wMA|?sfjChwog3DadO<wEh!f@Cw{Hz8f5ch;v)VZ_zg*x}$xFXY>jc*yblUxR(-+A%4pftN0-h1gt0f<*fj0A5(yup8JKb-@oX3yp"
    "u>{6+KSswA7^D686-!|J(!B+p9|B`+(!B_bU%KZ29^EU$JWBV|bPfrOIi&8JAs*cy1HbN9AWq$j0M<PU#IJi72&;Q#I@iU%5Yp0pv%{SZ$-EbI"
    "%-?kX>U8mMo$hH|&cEO3e%CEwndqJd=(^Vde%<dXwIK%^VBK5WyyuY9y|VYW9CC$6dfDDte8e@n==XebH9GEY+2>_jeD6_B*C1WpA46E(6GNPg"
    "#~>biZ3PKC;-kYdFGYFkyc8JoQp`DlG3Ug*6d3bT%nyMvKh*tC%o{O31lIW>Fy@DtpQGG#t_zHKD8GUHnCpU$v~=$d^Vmw;{l3<=lZRdTKW-5G"
    "Q`Ms)19&i}MY_P4$LgLQ=Bv8bm$z7^dwZkb-+SwHrpy0`$M0R8<tnxG<$3RKN8Hc*d|GQ(98+w7S>^_1uKR(LzRGmE2bjGo)9K#epe32E!$hBM"
    "@$*?qH=yg@Aoz8!5Ao=}&~G=NboDy={lI+ggvMhK59tPU^eOZU%&&BR4D&9`OHt-JFGc&;xhr@uFV(#-%z1S03v*iC`@-B<_dgTwWjWmk3yPg!"
    "Uk>+02cK}M{i|%J`<X9QJn3}5YhIO;N;jbEUKaAGdtBi8<D%ay+r2&q8{qgxPoKT{q#Jp}<C>dJI^72=`&SN+iSU>Rj{%SF(UqR-=ibPp&b?*t"
    "^uwII805u|v*8>#XPgbcxg7HP5E%M!>gTHjV>|_(dUZ7!TPGY}nY>b|T5{g`aBVVwS@Opn)sppwopN&yE=|_|y;}10)1EGI4)grL;4l5tqGW;0"
    "TauUdWDCE1y9xQT-&i0z8DkT8KnD-TzNb3Zl(El`gW(*$q#v`iet|W=`HSyOYJJUkW`DBZ$T9J^kDqWC@*YTPIb5G-zwEt%2V)B2(fJrK@{TzM"
    "F!C#Nh7jxg4QXM{S!DYT!T-+Ab~lV!pDeYfSfb{QrzD<y<*!ckDeA-aD0)@mNd8kYe?z;){0;LxV9fVwkN+y!es{UV#k5oIrbb_evQ<p9{xh5N"
    "fmj0b0nDSouk$Ei%%l7~A(p^A0dp$QF{i>D5*Twx%*TK+AHzHi81u9r7OqK-&RaI|>gsH_DSKtIRJ-Dd!nbC-9;a3%<K;^vdf%Vz>RcPjys>nm"
    ";@oUEv*k+3BkHKrYg>~=%KZ~>`#-<dsQA`~_|?XjXMFCKc-wZ_u1de9$(qei#?KBoA?ZS2VLti8Rm+mQ?^zTtwj|3<`NPw1nv><a{2I20aUaI#"
    "kMMI&&@tzHIpmr1=6msR&t$pl7c5H}vnAf)PCsu159X`cC6-A2cKpE4X+g)F_Rpd33$DE3nEOoTJYgUF{HT;6=sJ%D#yl2rqI@tHZF={zWS2n`"
    ";{8KC_TU4{k{QFs#J`=G=~{l})B1bcad-QPWrCa6&vgHLW{%*mx*c<8?^rCjNxx9H^jai1f2%C_?xha}Kl#&f_x=6Lq<t2NWxA6Mm*nsdKfEZJ"
    "bv`}bx2q4EQN5{zy=t|WKmK^8d*%E>w&5JQ0iE$1#IN597gvwDE_W1_z2a(RMmzn^h<&zmA6%DIdbM$LWlg$$V%+I>N$kJ1n6p>t_l`-pw8`5A"
    "S8tbay;r^@>xkal{Q9x<bJLU8U$et?GXs+CZk#S_MyzMSv--+*_sqt=$)Bf8P5xZrYgzMxp3iKTbuRFtuG`%G+gr<;;--!}WX%iuT_v}<cb4BH"
    "^wP;~ZpXKE1iwFUn;Vd5F1Y`k?ZUJ1<F}Hp+_~MYsL(*xO%uj%7x@uSo*5eigWmVf%@P*tj@e^(O4v&+CnRsbZ--#e-J-80E#MtpzjpUu^7+Mj"
    "xnZ66CEc@&kGYe-^b=gQ>25day~l+gc=EWZg2Ch3&XD=`>2O@WSgW((Dns^2`$Sl@&pC%@3P0L&n*%;9=xsiDSNQvvJmJ!2`*<q;l_~o0ojH9)"
    "H$qqZbFq)C9fm(KTh<rocL<wj&$AMCNumGBydCWddLv^|Pg!5&dE)uxJ7uSaYxb|*Z+)K<c@A~o=`Lk-6x?CR*KX~==LLTe-zD_b{l_KE%e!2u"
    "bsdsd3XT=}<kjs(=53XBOFhcjn`XP*GfmnhKgvHMxvb`Hx8t*pBLAAp-?*b4S|o2v&qyvVxyuzg`e^dTuCFJL-L~7MEqzFMzI|u6%bmDS@Z&3X"
    "xteb_6FjfwE|+IjL&5o1?R0gH)D=AWxt-x0KA+XK9&l>SmCx#$E7tn=K+EUy%I^X#lZs#Gwz@v@bregWjtVcH!F5d*%RiPt`TIHz$FHzXQMOpW"
    "AReE`SOR(U^2ZX8-{&iqK)$@p;l5KSv(HN`fxLM6{TeFk(=&ml3pq7@@TAr?`K+!}P}hImR!{00c?1vgD0ThF-BQ<R8%jr;$zAwPX*0;Xj=yuh"
    "{UCw5{-^pzxBA_85~#=jW^b0hkM@7&nGNpZ#6^k0?@ms>dTfL2Wr2SCck4xm$Ue#J^{!3J<%whSrzG!wdxOxQ8~=8)TE&g-;{6juhxB!Ecd_#z"
    "!OhBhjIg<GUoSksw?497=;*W0Z`vsF0RK{Vlkfmf{eGjQRr%ao$(C0(ikzT7^zSB-bJfgA$&#~t*bNW8oh)<rMv)mjGhW-|db~AR^7!hq%@Sw*"
    "YsMv)AKv5+P9K{%o*0uHQDC#kfIWvU!#BH%<6am3A0G1jMf;CT4x6>v#pg~G9=pWT<=oEv%`Ri^`w6tqZa-{sX*0$r(%Qd~Y`k`}t2ce7(3^d+"
    "#VsiRdgA=~LCJiDwy;b>digCbqt+XO$2Z#I`jr?WxMk&#C-;3)ZXe}|3r1NzQ+&PKy{>M;?+1E1^7zf7jY9YPfu6_j6K)h9$ho1%W}*9i!p)37"
    "J&b<~<HVlf7Um_EKwiB3u>|Dza>f#n)5{;y%d4ERL@FNaGi-5Py8j+v|0GuKq&xTBxd3}0E5`V?t$Pc=x+ef0>=l3qVX@vvSn%k&9{L>PIL3mZ"
    "7rV$<c};~KqKjmX(b4O6V2mRR&$JVs4&ArAYV&&g@z;FqI!!Zzugu==diAt|&wjDp?f&+DKkkp%=F<LdCU{hXZO#sAEn}{mxx@W(<YA#V%i5vz"
    "IOvSWARdfOm^Wf<f;^aSV5|XdGyOjaj6ui?=op(Y20><wci>s-HpVf=p`U_|eu{AoabjGf{08#xzF|c|*8Y_?aU6*ypdY+04d>*cF2$IIv~<h@"
    "#+bFR$_FBUFy@GicSuXeJ7DnNeZrU9{?ohM+PyCd9#&zeYdEf};DzmXx_oaxCwM}r1Icf|k1-Bu>DUL1vG3WwKHXPlhkKZ}zbCldtYeA|Fy~qZ"
    "b1jS=7cR9;VC=wHvwGpZ35+!uj}RxuBaAiEpX{B$ScCQ;=bD=N@vG+a3JHu~C}+?y)?>Uw9(BAk4;N2hyu<hix{i;)7$3X;;mcv%eP6qo?fVKY"
    "@y^$7)>}{dyyVI$2ZM4T-GI)rGAJvyAA|Pe`+F>b{ti71*`SA^D{539nSic<?gAaU3;GA^6zCt(Gv>hr^bB;7oE4ex^%yYp80h`lHB3NvL8r;S"
    "N2t@F_e%X-DFM9)of*$w7>CXTZgbE4ICOZab8DqtJ^IxKm$7`N;AU@aboELt6Z}u1P1^Ph+Mb_VX2jdywL#KFTZP{CV?o%b&Url#I`q8PAsO+#"
    ">qC8YWR>80<2JZ{-z*nAHhqKW{F=i@#4)}=&v&UdHIDJ9P5;TlGr#{vSF_h(!4KS$gAFkBKhlE!$9Ms(<Hek|tKt|h5dZF16LE|wkRLoc?o?Y<"
    "GJ!FI`8CKd%fX-=D1(6v(19p()v<ov>akz9dLCftYOgah;&m6QKF7Lsy-S<=yx@*y!!hoj#)8-7+L*(WmbOuOOoYcocno;-{6J)%&_wnLO=O?Y"
    "V4qOWFko+x`)LOIY233i*t6pPlEMBG_pc20uk@TlWN*qu_NEN>ru3{rWFN*v_F)Y6Vf1{0?r+E$iEu5?^}g(BaE&i?t_Ka)gIuo}tk<{(G*|<2"
    "jb<WiG=p^(*Ia_RzB5?gagAmoYczxT81<fk-s8AqFz#@CF&JMsUKorQ97hbs5%wd4enfq1pl_)I4Rj!Ni;3tK1Kq+g%V5l6zcA<*>@NoWh5gH*"
    "f3Xi5^g(S8XjklO27Qff&!Fw$?2w)@Zu_5oR?oOzxXqtC!a3Da^O{>dk6L}!c&lfY%s1@?Klf*0iAT?C_5L6{x5KkT)k>7MdS<o#iDFjI7wP#K"
    "oUze3aV|^a{JKI0+Jn=x*1&q^IXu(i^lUchdcGQTJ*N#EIfL!=Tr}u<*4l^lXP!O3KNp>rcGT**-$hrlbIN3Njk7stv5N0Gn^Qh*8h&T>jP!y("
    "zPEZtTIo3dto%6Z>(ljTjKi}!E^_|d>G|`pkGRMgb*E>`LDw_qz<Q=VJPRSX#3~oOd3#a86%O7jbnx#!Fe!NKol*{S{s9Z>2H~Ew;EZhzg2Q)~"
    "_4xBgg3%8Zm$2oxbjF!dr*|A6gPvDE)2Nu!bL`;JI}zb|6-g_z!ZwjX%IfT7i4%BV=A7W*Dj$FAQcnv8{fAK>;2wn2dk{6Id3l!Re_Uin{9QM#"
    "FpwE|K>n``WCrek{(=F&obed@hiN{moYQ+BGhe*X>D`dt$8K<XN8{?Jyqr_UZ3@D(H$n$~=16I$_cf+2EF<{I;(r8LS1LHYs}k=2OZ;hLCI*8>"
    "czl1kw}a2WsOa<#%d8DPPL#ur$8QoDz~k%DpSMTd>G}Ndyn)ku76o4|>h!FB`0Yt>jXV3BqeIIHetyb#X2_9}g0K3hyQ!A9qTn<6iv|bZs~~vQ"
    "=LK;;!s-2pLfa~eJjlzNH&k+ZcVkcmk8!Rn{NCjBZqAu29)myph9dGKzu|W)r}uFhcD`Bgw(H`-J0DbYdaq>1i?;|y*zjz>)B7oHKfO`#-9_66"
    ";h7D=Wva}OuzFXe;jNy&YvL4%2Y5!QO<`SB7mPUDw5jU!j>$6*ddzdbPVb3?-{73y9|_NPI=v4Po-J{DPsI0kf9BtpxxW|S>%!j`@Z}utMTh0="
    "%RiPt`TKH?B~Z@3{KM~+Vfp*~`nwE1FX3H=FfTs8u|z7r{*HssS1f^idD;B^1?Y#!Szi}91MKvCFX(y(*y|I2cGu_2pXm+19XLH_yX}^1ou1<*"
    "UCz+@HtEj;d+hH-__h~IpzZm(izQHZzFuMp)Qc}$f6oG8^*l4$cI2G1)AP*G6?*<3Iz-PrqmKh?9|zVx4y=7#zSD($9Q|7FEFi7OIcKNmoL8*5"
    "&gr>#q^oD+!#Ro2vu|x8x&?IT!|?l#({t?MnPjKupIL5lCYf|Os~mm<a(e#x#hzsZ|GLx$;rAe?XQU@@^lAO@pbN+^=by<V=c1XeoR<#2iwS?h"
    "*(F6k%XiyQKO^tJ(1$1!p@+Kq&2ygrhejQP;}4b;T<*;-0d%0=p$Nab3BBJ}l>^3a5I^Y#bjoiaf9}C$g}?S+ZGtMVly`b>f^-9Vc=q1u9SZ0}"
    "xuZdS2n<~Zy&-o-pf{?Pb9%PF@^&Bg*}cnxaGoi6*|RHgr^D%;4(L+7_fceIC839d3+@6qy%$hzpXaYL;=d}7+yx+y+!vtya$kV_2K?c9SEu(f"
    "pwskj3)(i?E&3z$Ht5I;^dZ_9=+Jwz-lX2s`!CR+dY>hnS3A9{vix_C5tex|$jcdXqtm-5=URJ=`yegv^BDI*8c(bu`0sDN3+9aS_`X5sf-d7d"
    "-g)D98jsu)VOY6K!Z_uQ3B#I5Sc9<8laYH9PVY@Xuj>7Xa2??ycORVIeSjX;dlPqG_VVDq17$XlnRMQR@Mqdr3|Q!N+yPd-4XnCa>5vCl)Ac-3"
    "cXFRX>#_2rg*=n*&ofgWnutD>^Uu_EaxR*>!bEh1oTH|GFwhU|zXtu6ea%Grnn7P<+cuH5Z6a;kMB28T4`<sjk+xybHdxLkQqFSTTl0%N>O36Z"
    "dUSq{?>jng$C<<N*G;y%HwdhIfS&I6_keYu5LovEr$76e?e|-6;fWO(Xt7@hoR&7$?)&Bi!TTn^Zu6b&BlvQ;{<i&rPJ(OP{v!9ZJ$=C~PH@2v"
    "1FY@`E^1X$_TI6Ny}M><t7of#^?cNv^*38Re+7O$ceJHN6{}~Hz^`YDM*mjB>iH#v)pJMS(epxx2m6OeSMO8cn^%qJVmW!azn?F+X8*2pgIdiH"
    "{MYyE+_r8X2rkuPovXa~UBN>>U*{HFGgI)bXV$r^yU!B*^Cv#6d<*+uQh0#R{hpNgW#2n2b6~j>J%6Lb33|P4o*(o_-t=_f54vrXIDxB7-st*V"
    "<K_9cwNDpe7q3kU9r%mRNs$?NUpr4n*s7N|2tRP?b{k#sZA&fYtJUI3!I;ZEywInG_E56TW|0TD`Td(kX5h|GZ5G*pr<LFA7FAg!VVhpF$!&T5"
    "W5K(MZ*u)^Tqf}ctGzr(x5>o~LI=-t?{8$8hkM}vZf2RMhh@H*<(wXt^JbQFdRWezMSi(oQ*5)l{Qg3r0~f#WkzmM!_FOf0FR9ZW(<kM$XQZ{W"
    "aZgEWe7hO;^TQpJE5fvDHJC2#t;xmBu1kw05>J^Go7|W0d0czZCXsDtzD^<=<Z03LQITiGq?yw8)@G{Au>@rH^28F52mGtQxL^2vUSbJg$k6<z"
    "rXmC4ul0wM_<g=&3FOPm6V4lR<cTF9&-l5oTHRl&dCyRLZe@eSvUWc2y4Unc7nCjci_%8g7Oid#``~8k0l(Ko9@#HKKmE6}$tkN^iMyq&d>w`R"
    "{Qvr}hyT7yczk`u5`VD_(eF@(K7QZduk4B0?_a(%r!HazYA2PhJfGh-Atx^gtGGw@_?&z}2GG&=kS?&cPhhl9ls_=a9Q<<sbiQxT!00>R0Y;xf"
    "Tax=z#e5san67OY7;P9l;75N!8wN%jMt=bh`U~1KaH>6L#P`fy&+-ZPFyC4)aw07HwQmFAxvX*P*=EA;7hTp%KLwBWQ`uv0yPo|$BR)RVA%p5J"
    "5Pa<$NtdklU%{o$Zg4Z7m?F5~KO5YJ%kK$p^llE_fKGk`{)**&x+A{L!3Ow1%*S7KNYZU+zff?4%j?~olU|0lLv!Lch@W%=dYxV$3C|<f=3oPi"
    "vcg;rdIn_$44qIU;~UBE>*;YfeZ(%I7uc}QWgXll@tk}(t}+<NP;cl?+h*UCc<WB<+~r;EZ2KxD!}fE~U7Xz6mfBV((e<PKZu)y&?dWcI3cby9"
    "?Jdr+99wkI)oj_`E}d35(dn*3E??))cK5(ii3*bsyXn_;wX5GKli2sde#|>0Z0!~M-RKg1By54V_X$1UhlLWhxW{Q}M&eiguOB!pc=h_ciSmt)"
    "x>A(~+L{mMPfX3d&kbqwhNN}kx&5xr9k1ueHsJDD;RjY8$a8S*<F?cvxdbnm)WPEH&9RM#Mdo<k5990BA9V*Rj<PsU^6t95Zuq*<Hlyd!bxo)2"
    "l{j%y<YZ#6>%L%&;B{m6x{Pu|C7vk-ygW7MhC3iL_qq<{#@dU&?2I1{?+t;j@n0!4K`>-)x^0AD@OR2J(YEP6D}K50x9<8oC)%YSPLJoR`K`Oq"
    "b6l8KR{ZYg54le+jk8O$j>dn#=a5_7ajea1use>tyx(_%q_x%@bb}hcY2$4Zapb*D*NHZ5jEOH9e89D-5wr0(W~^KNpvRCOb#eE2k3X+*z{L-B"
    "5_w9zbkub@{DfV4*QEGsD~?L}xA}Eay!g0duK3U=rF<%GJL)bx-&w+@bvh<(0}wpE9`SeF4XHdv;%q$eh^w`8wB)h)(j!t|%HQM2D4X?EnfUA>"
    "M_rZ0qlEr<82^UlqeT9HyB~GBzvu6h`u#)P2hsgQ%*}K^5clI!`-F>g=(r!JdyJT$Xq=ei>AnZ%z-#lCl(}@-7ni!j>kA1k+~ZSMlY2g|Ok3z~"
    "|J36e%@?_Pm;Aoglj|3|zt;G@uOro$xIFKAp4uZ9xzXD^Pb}>dmww3aUxBB{V9(#@sql^-_l^+%yghzT3Gom4(qqK4v;_B>!n8)u@bMsQ?(=>R"
    "4e=jc==aLj^jj9*U-S7wJQ>{2LHrN@;P;?Jw&vWA3gaAmz=s`Gdzm{}#?ujJ)<VBG1$xb49wYvR5BYtnPM4Or?yvZ@2GV+ldqha9{?i^Kt(x2;"
    "@@42T`1`E&dt8tKSmp_Pmxg8Nc@P%y0RJ>)iPOCi)K^XJ?WE!i_f?uJe=GrhT~C4E#~F_GVVsZ|<CMxE^MNp3gasWu$UDX$<Q@41Mt)I-h!Z@|"
    "aIFU!GPu42Mx3(d4fBP%03B(y<hl<$_y6P9u%M$ZWGx)>qnwcz${BS5I_jeQInR%D+Xh_!hWw~^=y~wBebTSrvkEPdIt3l_59L~N&36l3_c<Q-"
    "IloBh2K1%*{k}oz7e94XNBZ^huZ@<tP2D~Jtf`9?8({Jn@GLCi`A45zqVXHVkA8&qxqaX&!Dv@?i>z_C&n+SCt=_>^u5EU4zc;(%bD^VMbxW=x"
    "J={MG=@;_)eeZkUS?+%P*Z0lL4xb7}{QvE>%GJBz_q|6>T;>`M^!#fFFL&uH{T}!;bC<fm#(18>pDz=PusgP{kobYGTC`Ha0uLU$(wQtTXTI$|"
    "e$egg74FS;exLvB`IW9!FTbyTPxX-hoc|Wkuiz??4f(zLsx=Z1@>Of)8n?7SS&0X7-hFd9!O%HB?(=);kaO$~ALo*PSGXeQ{N8)hlb^axQ#_tn"
    "e1+@Q!S9n#+q>Mgn(1+#|1KBVkk)nkSBq@GPZeM7R^9IRoWXy5P9?#JA87#}`tCD#LodI#kNCTP=`qqpzT_;^rPc143VvVx%G%G}=!Slud~w~+"
    "+%q@(ef4f>pSu-PJw9}NjT^h!@3Eh$yxQG=*zcv+?e>{_zmJy(GOwNF`+mzJ%UrGDe!qHJ{pGH?^|<;=%U!|te&5@cS>>MG=J&m)6j<pt{KwNL"
    "v|L5mVhPCR<q6N*<j50CKprncECCt3{ILY&_wmFMh{vZDOQh0@C6JbvGdx$2BWJiC3FX{9@DKZD>n{_{m#%a9OQ(hOc%sm^Yh8^2c^v5b|NhGL"
    "DE5;b*=<?krq|-Gce}H;``p=y4}*m3vLK%W{Zfsu+~_kWWe$Ja(uCX6HOsDAKPs_gN62&gVY}tAM-%t{m~fM)eJgY04yQxhe_uF87fl>%op3$="
    "`?a52o?Pp)ZrCN`=`BykS^nW(dRYEXjx6Yq?ttE3vTVct6_)LuwS@%#`1cpmRuMniYM#A?9b~w6-WSq0K}X-5bYD>ic~&g{+#S5r?>X0K__=F4"
    "u9$;7Rf9FI_bbI*Jy$w$>%cW`cmHB;djGPC%rR@E?SWt09x&P-+L)Zv2-_IiFtD~^V6@@U6~g$#`D%lGt3)2?H|UT{`HQ)ltz+>mpRN-5K}VlO"
    "oN})u?2i}!E$V8{nGpZ<{Z;OlS$+@s(cLTEj-=mPzPDM}$4?a#{M4GyoGnyB@QzPby0l8%2mWz|Yy7&$lh?0s!#joPu3QseJM%O5&i%zCtvet5"
    "%x&pd%q^|6I=*G{XRhjAzn}bDS`IeA$QSsbH;`XBBNXZrl!@4-3CrhjU%$sY>#Jp=2S7)EMBfKSU!Ggb>-=IZ!@ZZ2elPduPnL>Kkh9rg|0-44"
    ">-HxHER{Zv@<bnpJ^_#RcUiB6@waX3_p7ftvfRbWc^SU@X_-5h^n3DCK3wTC{_*9oe%>m@2ADhsJU49j@!U~62OHq5xqkdw6pmS!FMIj-<Xf)T"
    "0C&I5=cVJHpDH%M9H$J%Dd-T$j66cW0i#Sf9vO^BOv@lGuG8h)J=c{cvaU3`u9Pt`wU#tkOLF~aBI`#JSw9-AAGy{uSnIJr8uUl5J4|HVVX!XX"
    "x+%bXp6jUq>nW~TgwC~3fVB_TO@XeP!nIF;`8?MwO|WL+TE<{4!*z$jx`S(hCRht_jbN}w;JU+L-NAK@(RB@ELs+hH4Av}MznIAS#bEuy^;ZyC"
    "e~J8D3mB{gxIQviA92lMz|Xae!CHoE9}`*on8@14AWp7N1FTQEZk2SoRt+L+)c|W%u1N!|Nx2RUbR8P5J%h;FGl;A`1FSu{#uOf|gACR|Tq~K#"
    "TFGEt!}XNGdWvftgEbD<gHrEY;~1=QxIQviAL$-7=Bu15n#f$yV6Mn{poz=_4d#KI`x(srxZXEd?^CB4=rrm*6VZDHdXKu!K-W>f8R$3aJp;X0"
    "ya~dlr4{?&Gu00!q8|+O1ND!A{-N$N&|TC~20Dtm$UqnQd#@D}{>=I3az_Sx&bS*33_9+pVy%rmXYk-&jNbpnniTuhxEl+sJh%gb{cV5uHZ2YO"
    "{!VUMn#K>Dx_gVi^UhRXBJt>XT9plF!u385&U@=!9`L9<p5MoVGv|5_#h*p@_f2sA7J1RLyV0~X@4zZQ^JVnTFR<SE#ThD<AMIK1M~5;8keOu|"
    "M9R=a%FsY&=GQ<5-Z?VJBku|s+!f;erXX^^DZu?E-f0RV<sfk~?{dD2<z^z~mcy@dvK)+_PllX&J~@>~DIdurzB_2!!1oAk8^GEg@XbQoga6*)"
    ">)L<s@a@5W<M8c)VWn&te-MdZ%8hXvy(`_XZw-sP(zp{nxWKIzccM|wPd2P+!NdE}R_{lHN9!oOM_{!LhkLwM+c2=!QFwmaYW=>^yqb;Nt+tSj"
    "_sVUmZMU(hw%x`??v-1#NyNXqW>>3i30T|GqE?-SAM`ov`{u~7rA2RvpZD~w-qVl8Ub1>mfAnwZ7WedFH=yPR19I{Uy5=|I>_7`U1GFa~^7CG#"
    "jogd0xaY`w8CLJ1Xj$RTPWR3=E$-~_j)q0M!u>~-E!q|DWmvt-qddF=V$mjf*Td?)9;NfHhs9kF-p91KUx_=F1v784xKqhHn-+I7(VjJ3-aWCA"
    "yC)dK^!|%rq=j-uT98LE?-^OWdxA2D%)E~y<p3K67d{NjFtkxXI|deZ3}CmR_n!l;x95=0YJKsJlGS@F8mHWg{JD?Sdn>3T$j|#wQns{vU}5(F"
    "_7LVCA7Eh*0X7pB<QZsTGl4b`ENmdaHiE{3{)_gn`VH+_^;@d_%iRR4cN5SKl}Fnl;z2u9J)ms~eG~C$-_*XwZ<kj4zV;)2>$H(?omRhfYWoM)"
    "Hjl8{NB9jiCtb*ZbgOMkw=>5D$!98UaV^KaXeV50p6vC|7I$#N3xdZE@brr9io`)5{Z%iU|FL_MRX1;SgHHF9Z#v(%3hzOr^{`7<FN&vSY!{v`"
    "v-8Kn1N!$p>L)=z*P)kuZ#{WshhXSBV0`zPy|`v_?E_mRPUt$s+2Qj^w(5qOB2T_=CfT&Nuf)$h?lJg*8@@Nyo@!EC<Y`l9nvJ)-5X!L4wck3`"
    "W*n=PeDhCFe|A8vB<NYar`ejBr{g6zdtAC{?Idv8_0w#u?mfve^LB(XPq!CqZ;`wp{)ZoJkUU)PYoQPS^KQutWZQlGPbm}dWTl;v{36}7;@`!Q"
    "F5=8^tKx_g<%u#xdE&bj`0?H9{p`^q&z35ir5un)lmoumEzO)RJox60crxm5mhW^TTlk$W&kKX3tRC9CS?aM%^Jn9zM|_J%Ib5i<*=;F3UgTN$"
    ";AW|pg9~#dkQd+wrraU<>N2sPeEWW@^-ihl1;1aPnEHvw(`@x5@aX3U%l)#O+wBtBCSHF_vh{*pq*qLU4%sSxoj)AQcDu3tUza%NXL|bTmbWEA"
    "uikpBw1FyHcL_!t07jWS^I08<6J?uLWL_NU3U1s$WPqF)D<LOj*z#f71o)8_=tv9k>~4BE4m#?k-=iPKkw=~}2=G0TWo5L@hxKAmk1S7v^5pl^"
    "K);`cbzvfPVNe(Rt{Q;OdNHUMeoGC2S-%GL%epYA3$_8{!%BS_)EC=;K^x%rO^KiFP2}YFP?3%8%Aj2Vzj>v(1!f;K+E0-$?WgB^)VFBE?6XGu"
    "Cguj{j|hAJlsl}pld!*A#KUj0fj{pdeZj}$+qsGK9f=cV3wa<j;)i}i{L~v3@=*U+)CKD3pU%eW_umUI-)Z%`@SMdpEy{#?z^EPoUG)IU6LL~-"
    "NV?Pm7X6WZ)2L49F`$-(PN3c}5&dAG6R2Ax@1U1yTH8i+g++d;AEd0<-V89?u#vvw`(2=Y4f8RyVPNQg?RQgcb*ud@?1Mq7-&G9Izt{(@_QA0I"
    "2WaQ)Usn4a;@5r`_Qyc`9qL#69qK~+UD#htPQPp1Kx9DtZ(e_k)&2!JwSR^EROq`K{x09_zDi`dBH#Zk-^Kccch9^3_^VBuwKhJfX_gx_@hAEI"
    "b-3ekH~!)eHf>0iwOI#`xhlIZ%QwMMPn~qdtNmroS8L)^VLRfvza^fX;k;|hhJPe%y{czi@xnjK{PtXEzpm5B|4F(}{+jLHIscE)H%&a_cFxc1"
    ";xnqodk;SAnlH`k=6rQ)eAA$_uErO6oq6F_p##scx5pO@IP0EllHbJ-w~asj=NZ@LtNadWRk`}C;4U{m5<i!9#@$}GfY9&SdPc$`tvPGYx|W-+"
    "7Tj#!S@%ni{DKjG(*xo8v1gmD8#d^SYxPM%q2IasjB8QsTEXx4KBHw~P$n!l6Dc=?a%0{N^3F0bC=-^sL7B4*O{5GB%8=z_P(Cd4#wc@^kI`}n"
    "%S15qZjg7Do6&L$%gRK`%Al-RCI)4~vN9+u=Di8>zOempe~v5cQ_z_>$Ax|hT_^XlL;7R$-^$?`RG_b%lc_#6yc60mUC!Gmzud*1>h*xev-`x1"
    "9G>n~rpujf#G^duo5};+bnrVl@dM*-DfpFspeJ<KEPp;Nq$4cmHi#cQxPKa@BTl4?JJg`l#)yH95!%5p5jz+Lb}(os#K2An?PeI*&7f_N0JcGB"
    "GbDh`5ZV$6U`vFyK?2wYp$!TH8x*u1VPHFgb}9_)RM1w2fvpVM(=f27K|31;b~b2#!@&Lq?TrMmH$r<L0qlX$?neN-AHI&#(olx=J{u_b?4?cq"
    "Okg+<89!>1)R*inT=H1<4Nh$I=d8$swt=vqqYWtbZ6o~4*eK-;eyv}`sr7|8wJu~`%(_r{e4TnZ6{qSK@o!U^jmj)*{FIy~k{5$GnU>M^0RD&!"
    "Mr8m$=(JsCBeu&d?CQ`4npK-}(8I7@Mtf@(_SR@K&BDGJ?a^7apN9E7!qR@7jo7b~_z@@O|A>=)%4(lNSjdmOg9jLOA!`BlN5wp!X(Q)0ZR9+s"
    ")$^Z-6PV{hZR8x6)pMlbc`zF}GiGs4jQvPt;Mp*XvtjI0R_hvTt4P0-F_&lIEY6kjjGV<8Ire4AFVEE3$Qe9~Gk83kCv@eH^!=Q)w5$;SmxnuA"
    "J%hJ9Uni^Q*}wytk*^(%drH0#C)Rz@c(iR`-3mI-$67r%E9=dvIcI2nnfr66sre7<i~3XILD^Qz-OEPKG5$Y(q?<lGuY9vBzi+2|<J3R$o$l4A"
    "cRSPOD)~<L&)i*ZYGwiX#&_n**KT#gBErA8(%0@npW?!^Gqm4Qu-s+&epk29H*Qd`ALTpU<bS_$JI4Pa-}07B|Hj3Se=p~+E;iodR^<L(`r4yy"
    "_qh7k<#C1D9Y`E7d)?)&|Jb=_;)#B@>~oh_{VDi~GrQfz5kK1@1?MIjE&s-SJ}Q^+um3x|XFdIr&>#AJALTqJa@M=?8n<I?cH*U`dt9lWg@pcR"
    "qi@{m8CMIvbFT2dc7gnoms%zFxa6V#NM5cxx5sVxUoQD>_|}5GZpHq8?2b-L5?$(q``g>{xuz9PC$@Jz>=tdm%C)bvGtsZZ5qI(+_M9&#dN(-e"
    "#@|;!;(6orA@}BUc_p4a^A5XHwTp_(&pv<J?a7-*zB8_Eb;QjZb*)1lb3b;*Rq1<;Ltai+I_vVy`@`nnGA7aB>`_;3=V`kjc4s1ce<<716H;z1"
    "8}4=0PMjC|rBVmnqR&s-ngv$IU#z@0G!bxC@W`hRxGn3?2!EGh2i)Zy=WU-;8HtIH?{Swie-ixuJNsRcntw~(J@C*zw`2AnQeW$j>~qVT<dW~6"
    "cON?92EF>L)aiU1@;~v9;4<c@>-5e4q)rD83-|edz9=})@cnK@iHnkM&uRNz%ipgEJ~}!42Gsf&J7-s;MCIPc+`OV!JIGLb>si<M?W-K}GP>D0"
    "*YH0-+1RK={K{9y+?#LYl6le3AD?p>*W`A{SIJ4|-1(NJq-<Nqw!1oim6vjR(`|F<b+4ClzUK0Fw=}zqlx^R_+g+{a%LyL-@J_d4L?z*Wf8^Kh"
    ";+Tr^4Y%H<t!~GzO7gw+$f~VwPov6`?!fo9x_L{>N_|Z^8|v*r<)ut+cw(Dd9)356{Egn(>S~>=BKV=q&>qpjDw3D)Dr|K#yWTALuWmcswlh^F"
    "&S7i9b!ER>1i$^)c6Xp_Rms=md&Bj}_tgYHfBg>E^6@Gn&rg5ua4#0SQRIB!p08co%~d4q*i$>)g}Vy5QVoAiq_sWdI-M;q?Xysc1McuErG<W|"
    "^0#izH<hH#U)TMlOTXzl!M%Um;VykrOmIfs-RvWA=_B<w6_tLG=)T+i7B3~`S+2n@*XQ!}(zZ{&y^C!=E^R)~-KB)TPPcDe{FTCjKP-O8^*T^S"
    ">Zse^ovvPw8zgMow+^_wn^zS2{@wfCh33^9`q#^LpPQ9kRnq$8*%R($vyviPo)=EJ<hUE8|BmaG?aG|FQTkoa8}_@S6K|C|Ej}#E{qoU`Qb%R0"
    "?RQTuxI^l<_NSTdXr9_qFDDCRx~lcd3(tb;J6((1m82eP&iUG1np9WHv&t>UUGW#I3jKq3L%$DWZ+B>`tMc!4$>X;=^v8E6?sW}cuO@Y|_U?VI"
    "`Byb1Y@>JgxTbI1C3XGg#N)2i)?1|Ry8W@&RjgZGc>X>S_SrjXI<)P~)q7m-LUpCC|FOsQY^uT8RO(3sJ;`&e2IpF-R|Du(o_#eq`^s|>0nSD6"
    "yhMQW64bo`bT7|T1UOTHvlgq@j|y<s0(u)5dYk7l0-VR-SP<w~FuL2a0Am5pe#BaT8Q|;(&Uk<xIpY!Fj0eUP@L){g`H%qTLpY8E(9bw40v?<d"
    "!I%P!F$L#C5GT%uP^TH_H0r<rI*|I!K)+E32GD^VBLa*O&~?2}WdzW5)Jq0>iFz!69;5Cu&|TDN0dyL4Bf>&Aa(oFezEB?q(1+BM0rVvFIm!_F"
    "9J&-3x|HKcfN_LlL4dJ<`prPUQ6C1-htzKd`i=T9fIj3H6krU(xKMD*m;mDf^e5zm{^ZyZVC>+y8DQMRSXr>$fdFGA$JPL2E5=;VG3IjIlzPE9"
    "i1Noc$Z<1>jGF<*O^&Sr##W4>s5^|I82b<wV;}SY=+FZkH-pHy8AQg-06K)@V1RLuXIBi)uJEjj!C4ochcP%0LtSm4t9cg1M9!iZoJHYz6@&9C"
    "JgXB#&guj>t3&-CK>zdHPJnYeI17Y&#91Kde_-f;o&^eU7KrDF0-Ph_cobkf;u)a;XM{Lj1Q;(kP6ZgJI0gk6gD{Su9x;wk=bMPm51{ioE*Ojp"
    "94`#U3yw8GWUL7=)?hqBoEVQVPeZ+6p2jm#0nS8WtVA1#jFmxTtPC(#Qili7;n1Hbhlu_Rpg*B|L5J?8ZV#Z_skZ~@ZR$e<eMtQoKz~xl2GFt8"
    "jV7WS4Rj;*Y5=`T{Tx6)bL<E(c0fO)UqC-Y=OgdX`5X%Zj0GICq`h&xleUfV3vCtS7sftdjC~v{1B{gz`%s1$`#5d}7&kFKq6{%UVvGY1#yF0}"
    "0mfpE(E-M2j>|!0Tn;cUV}6KuFhAtj7hvq;co#&*y8z=I#!B#Gtfb9n@%ci#&;jnE(*Cni|Cs0_>K_vrzS8KUEdZt;w*Ys3=|jx`(_ffTzn0*E"
    "e>d7CHtJIh^oWnPKz&?-2luAwr!T<WcKYuN;J=Ul6oQoB$yk89?X+thsJ~9^X-9m<1;`hD)ddk>bwSD>Wh{X2Kl)+_<UYRlVHd!M9sK|X@B>IY"
    "+u}oqcDaLypDz>f^JQosKzJhl!UEa{kT@eg1cQ_x$ylI%BoPnpo6~Ps5b@h()NdCs@8%2Uoqb75{XBvWdnvSO9N@k`{elI&M=uz8r;ow__6q37"
    "Fo^gu3{pNEV}bf`L|FQVTJQJv!><C~f2fW4549=Zi|IDydokUnd@rWkl<&oKoASMwZd1M&({056rcL=?Ot%pqlr|-Ex=s0BOt&fDi|H2f({HIw"
    "wT<u_ZjK+rber;H=<jl%{m+Y!vg*eWSp66Rs~<yP^<(%;<B?X|Brw_}`T}^gF94%2pgjYtf5Y&+w2k<*wd%((Jlkv|{%5WFF$6}s^hqTA^l@V&"
    "{%0-vDgD$~^gH^;vG7+*KeiTrZ0U2>Mtsg%_?D$FB$182hit_Etnkq1td01bwGp4QHsW*EsvkX+kNRc>*1iJ_9{OXl5x=fh`yDWN=-0_c{Kg8M"
    "ew`#NeJ2T~za+^E{VPdW^b4e`e)NFVj~?m>{Soa7boHGFjQ)i-1B`w_->(*Zmi}}s`ZayOTJ&G~+_CC67BZ;6SJ2g0EO5j>tVMsPPgooA32P%h"
    "VJ&PH(eICq_<OYxf3G&;@72Qg5&ddeZ(m6KYFXGFqF*hmeno*{r-**FY{Va{jre1=Dc_?rZN$&1@Y6q?g{>#mpDF)(u^{4W&#GTAlr6B<FR;cF"
    "@w;bnPl`694D;(E`pT)kq8~k*!Z~H-B4y>YtZ4UG%At)B|2r1;rfBO}%7iwPt@p1gb_t{%@*ch9o%h6rpZ@YJd<ZIr?>zd;v$SU=X~CWqZCfc8"
    "I{d`xSQGJAXw}ak@&c@5J^VH3_yrqoI%Y-uN{Br-oj<^yn~r^;>--_&Zz4dPIu?Up$GeEHB?+rzH+)j)c#U{;Tvoqe!0^GOV>jZY|Ahel7wBWc"
    "M0_y>;y1zjP%sf63P$~ffd`oW8UpxGpg#o@@uy(mPl0|DOvG=3QU6~uhY9^S=o|(<6zJ<AfUgJocL*Z>9fFkquUG(oQuHAeM0`jE@F7J%Q-S!I"
    "^1ecXl>e`A{*dx56-0bX1rgs;LCXJEEP!tjomZ$oFJSd|01UqdI%j|le4R7E4+4E91nMgR^oTzNNsGQq0{AYWPb=Zkc>-+gr{)RjlPeaad~&7R"
    "h|f41@fl}RKDp9u$|qO4jrdTr5g%$c;zP}*d~${Jhm_wm8}XZFBYx9t#HW}|`Q%EsDW6=>6=&36fKfkLnlJhkko?llzfs>(po{%~Z(H7|za(JT"
    "ETuhp6R{_6U{9WQ><#SL(+0kQ4Sd?+57b{0u=+~^j@bDR)L#;?`bz?aje7bo2qOLq0-Rl>e}^FA-yy(vBKjZ*B0dNL_#mLagFt;ffFGDXcLIEe"
    "qHhR^pS}r#l&_*#kn&X&w*T-99(@o5@IgQy5P|xP5P623QeO{2#2-X}^NRFSCiSIbQ^a?qjrfkV5#NzE;ycntd`DW`vDLY2%8yUFP5JRjw<$k9"
    "=~n&tV9ZiKKEUe72N-Q$=ZC6GF~@)|)j1Es>YNAsIzL1_I&Xw7)wyEC2c^WL^CE=R`5VIOya@5@yb)pPv(iGZ>U=5UYf^Z0zJxe+9u@IBY2j0n"
    "z9ud7Fnv&3_?M)wNx}3%Dg5*`Y2j;<J}7O(@1%|RowO0ZlNNp_F)pASbSwZyy3qN+s`G)N=b@{C)i00C!|9g?SoJor_~r3_CvC*nq}A~PSjP)s"
    "9WQ{@&kiug2%T?7{83u?qofZ?3m=s9J89u}GBtlYF6|2KM0GDP^p(y()n^T``bk84fX=7SN2@*`5x@F*1Ree#>F3eH&m(<1+K6vQtK)^#W9WAe"
    ";{wVD<ATmP;TKZpmJuJ0R>u@zj5RtZjQBLP5ub(@J`L%|(87-){To{NH>6KP8}Vsq;nR@*-Q;^W{To{KZ>VKLpN3X_8mescfhgrnpN1Ab8tBK+"
    "!jB>S8(R1`q)$T&{}l9NXyK!f{tYes7}BSqjrcUQ5ub*_PhWL5;;YW8pEAg-IvH4XGBCyw=v!duSm<HY1@tg|y;=3?0IdFBz@y^=aLWHnx>f%#"
    "psW8EVCY_qHNZO70AsA7Peu!$jP%23;fIm_87=%X(hs9mKa8Nm_ac2VTKHt7??oH&y=dWkk^UL2j-dz(-;VUjXd^xuZNw*|g-=HMShVo5NdJr$"
    "{u$|q(ZUZS{T^EQJ)|E-8}Y+v;fIm_6D|BF(kG*ZPe%HAwD9wYF%e~gF_C@`Eyig2I<ygAhgQdQV2tVXpJ*fg6D{Tgz=#uLG<`K%_-dqoMjP?Z"
    "XyKocz9ubvP10ARjreM`@YP6PAr|)1b)5oxU%IZr*he2O7Cv0)+r`4S3+;mmKkeb0h&_A*d-$|xZeY)xw)72b>C^taiP)bv>SG0SB-pX1z4}0X"
    "sf2dy1NEf>y82Q9hJAI~t2eM$Puub)Vq4y*FBR}d?9vC|p>K`=zB%ZFBY+PM`uZ^ud-8$$QUOl+Qi%mAUn;QxzC38x-N3FpZNHm{?e{=^orJdH"
    "1NC)+IMvsQ?61<-NoapQfc<&eoDX1go<2bW_ymEy`g51s1}R@Bu^{E^Bo?H6orLqH9A77~Am!^MTx*1WL+D4wrph7QiwnzvK2~hX|46z``5#HQ"
    "DgPtk96QJVNV-M*^eJHAQ-Jo>O~k&sfqiw_fj6)NPrK+w?V<yVU3YKG-N2SR?Wh~|%>jDE*1A#O9HE_gqrN%7qrN#%w(6TBw7VXtZ;sGLeW1QM"
    "Fn5Jbd)mnlU?-oxDgyYbpndy5eRhO)?*sMOfw1bcL-t_j=h)8=QhqvOf%@qPZSMyuKOG@G$4^HrNcriA1?r~*c~Ku6e%+B{6F!L8gbz}FH)27="
    "Uq+DfyOC~FemBx>%I`+HP5Ipj={bHk(rv_lhnx}8y^e@qCmZqWWZ~Bd{+rt0I9<j^`aH7gBe>La(=B{F(f5;u?<e|rvheXlzfKl@o#@NSLeJ1o"
    "lZ8H^zb6ZSPxR|#p?~P_$->_geLPv{9Qtyy>MsL&RsCgzKAWui%K%;V&!&&xvg#uP@u-gs!~>l}KS~yTpMHg``ocgws&jy$bLj8MM*KYq4}CMq"
    "y(j1y@T>j-hW<f+uiW)@tNtk#<R4+xKLvQyKSho746FVrWWTzZ_elY)J}Hnc^bh?m38v2`t3D}0-%J+zivF7{^f`SzS@?K@AFf}fOttXCMV~TO"
    "eM}%N^)Yeo{2;47CO}so6PUN;_?T$_hE*REvZqQP6Ts?YBJ_`A)yIU)=fgfopIjC`x#*Y2s*j0Y<KMQ>E%Ym7;a7;hhit_6kQHAKp>8=ke~MKf"
    "Lozp*o#Q{qivJ+*Z^){@A<)IgkoP@g#rKf+C1h210Yi7uPmonV5x~%0^bKT1|9GE47J7;PiLB^D?|aCqFNx4Uk%bOK-$eOn-}m#|&FaU;!jBLA"
    "`&jt*q3<56zI*&!H^;w^Ro&v}!y9GqRQIuU+{b<<?SjhwC++Rqh`oK;hop^t3mf~iy>BD-{4MPH)Ap2Ad-aiTST6Ey%jtJ3+NlmwcJ=*tDB9T$"
    "_<hIe_Z`|^HfoDr_B=yd$Fvu1xF_%QTN~|52Wo#_zq`?<w0^I2`n{5Nk`3%6)4p^7`_i<fY+y^7wx)xKt?3|QYdTPS^7<{6cBkbVEA1Yeh}~nO"
    "cHs3}Eo}$~pwlLHpf<7fn;q?q2Pxa{{<|LSZwD#c@38>3$7ydofW2|rCl6qsoHoe=*d(Xz<v?w=N4_aL{iaNt#wKFZIDk!K+At4NHrr!C%4T~k"
    "h}bZf@4U2u9H{MgV2RV)KMzv2++#t?mU~QiXlGcy&(i*te4nN5-#~4->$h6k)Cy9z-2Jy&`fji(TkiflBkk(jlr8sg&6Q)zJ>8~kxu@HdE%$JJ"
    "nq$k|e;cJ;dYiK4o^B(y>ut)Gd%8{8a`)du(dPBr6XcA1lXCi<i2f|B_9^|=L*EuQ;@iSTd|Sx3B-)y@5nmNH;;X_&d{x+puL>LSRbeB(D&*S`"
    "{S?@g9r$#cvIC!PQ+D9fZORV3|K^LZ`aKS9Ucb|!Z|b*H^haQ|_YSOm5Lo-5?Elc-yMEiHzYO_i2R)$Q`{*x2zTeSrg;l>5`kjvcGUQtxeQMZ<"
    "PYwC5M?V@Cel+MW!-{=)@6W=*p9TGESoqhVzYGh18T6xJp>ya9!@>syeQ;R#;Gi!ItG+OR;s1huF)aLI&=-b$pQWD;t9Ialp}Xkk!m2Kk@5?El"
    "6jp7p%lGb(PX8A+;{U?J=LLOLh@A9!A#IqxFyz}Y{a*;CzYGaWpBM67oBk$j#NUL(LtEd{Ht2goc%U008{~wJ((m$US7<W`i~gnG<>`~cs=ksr"
    "Rj9A%w?cTJD<a>foqn69?L-^#8DXP3Ct`0rNZBEe5&Q3h5xeD9`4K-b{jSOyT*qIm({*gccTd{pHEN4n*8;Sc8|WPhISVv@quPu$uo+7mwkBf3"
    ")~F3zVA!Xn{a6G0v9wPcs6A(-6|t8az+NtG-UhIFOB<~wVx!fl-Dbq8cALSkc5V@m+JXjFySuVh%CYAh3sUx+V*zX<)4pz?_I2f(Z;n0Zm|)sT"
    "4sefywv;7)+CvT^_K*YEL#DlGo3g!}Zoy9*(KcmEIn>)J+s+nYRexfi6Lq2UG}=+OYDZn?X0)T8bN@x>W3*E(cTZ@`TJDnQcVw)^^!qaQQEB_y"
    "s*Po&tM-k7wZ4GWzA-TJg>sX*A8i+-FR1NeV70#ujQT?T0;4_9&bf`)Ik&KLPW$8*_Q`4U+`{HL?VMZKIj8+|3;XA^d2S;%&uzr!xmBCza!zJ`"
    "jtz5*HcUI`He%=8qCL|Vx`i!t+BvroJLfiH=iEl@oLksAr)_hqeF0ee0(2DGHtmpGZO@>iozots*e{|DOtD`?`<X^<kji|CHb~J&V6T!kEltD*"
    "rcryOXy<B=6c{|T!x<ng+V%{P7VUNhu-i#{p@G^a1rKDPt<E52gEZ_5IW|aR!bAI_LBzgjkg`XbZd3M1({04YsZH^xTkz|g0p~PyUJ<cjYa=#n"
    "ZN!GHe5cc}(1AJ+LHk!doU(Bm_Q8>h)P}8v4O`l_wXicu8@3`FZQF{>v}bE0_H1p$o~@18v$YX>wl-qV*1{$&?b8aTJzGhOc5Wpt+Ow6kXy;bq"
    "r#)L6v1e;hzo=96O|>x#taesK|Il_T=vt>T-i7g_&7hyE9amtr<BD>N*uu4He-%91_CSX`w4-aaJp)4?+Rl~uY0K2AEmO2%*e9e-LKCq`Xke3&"
    "wiW}}TBJQd6R`(qBK80c>;ckVpMkwT+5<EZdw>SE?`S(Qh}cdHU^|ia08PYJUZA!>fg|=91GNPT9I*`;s4Y<0Ck*X0(k5gOvDX?P@3g}iq-=!7"
    "f|QNWa9=THlQW3e<P2bwllCeD*sG*{zaV8JG~63Z+1?Cbdy}?0gNUup0Jb`5-!g!GOWO7fQZ_=<ZOTSyxHp)xS!z@Aq}!B@&~%%!5t?pOHbT>F"
    "#2%?l*$55yg;KUmE#yR5p<SV@XcyPQE-r21TC@||$hEMMOS`ES<v=^A7I{INK|E+Ps5@Y-J7Be?Df>~hr3tL<0T}IpHg#>prml_H)U~jwOFOz2"
    "c64c9*TQZsZR*;HO<fzYscT_Vm$q}Qwt4v`9=3Vf+O-i|yB4-~X<yey?CaWyeO-%wL7Tc3Hg#zuSMrXwihQX}OVG8C0HfWa4a=C${sKDMKke>H"
    "UTB-wMr`wn&ZK=^i*|@MiFmXh0VAHY23Of(?@mm{cMf)|OBc5bu8c|cxq6uMwyZ{nd!569lb~-M@`melPthd&IX;$awA-?vsNK6_TJpVLM!E4t"
    "izXFssa-mWIOj|s>3ZB%D*5HS3CTB(j&MzTl(LEuzs5P|{7(VmZ2R{>H+M{Ft6`V!Drz;Y;{O&yx)y#UCyxkyN^T9m%NI*?ZBB%A;swphBs1Qf"
    "XyZF`JNlgze(x`Rbog6P^Q9R1vVE@3tMUl0bF5S{^iyf!r;<J^1&8G${FDAHf^w6z%$+5)+=L$HC4qDo<t`;<t2`AyC}UMN=2v(WBkvj(Si_=T"
    "G%eN<WgeE3F6)bV%&9MnvekS6vo0*kA9aK{QO>BleJiF})E&xS>8xw3b*((C7on%hbGX*8#GkgYrPSjMeG9o3XBtRdgJ;Vv_u90z6O!LtT{uE7"
    "m_vVWMn-5WwY}7P%R5r|{@sOh;;eHa!<}05nB8AwTJn+HMRM?$MKWCOjV&c#hpuF}`gQJ24oyt3dw(jFL%*wSAvgNV$CA5?PO}gEUKsI99yhHM"
    "d8FJRX9^e0iRY$y898D1mCVQq8`R6tyl7afVIecph0M&OMcx%7zsiHMVty_1j(i;`GR-27N=G>;9r?wY;)M<~#P=xHFAJ_rNv<y4#a8+Cv|ztJ"
    "!MbL$V9de5kG)*Q2&-6q79i}_Axm5;p2az7VJ?@7bFtH~dKOFLsq*WIq=r?x4|_1F@%ytSJ|29lipJBg!wlJ{Vmw@HNmz?Kf?s)*KXr!Luc;uj"
    "@=#`>GhbHABo$WjF7Ye<|A$?y<zpk|W3?Q>kGyNTI`37iaz@I>YWXOS<}p$}R?8>Fla`h%{LjsQ;H$#_Jbb>&8}Cf}58vVMYChvPFL4?%X!#ia"
    "8os-R@#H5xA8C0=&qY4q0^xtb@c-KIzYw2+3-dQ0aS=Y__d4<x;qSGi73Fg=_}pN6`T3lOzxm0ZhdjCYTY?xo*GFh2Nxz=Y#VKzw#sgf6&%mYm"
    "T#8|e5traIa2Y=1w=D6slnwd4A^a~#jNkIa6(VI^k$l&XUXeI2pDXdd0{QduS#jm?|3=~)$#+Afu8?LGmT`I3K|bOle7=e0UWB|=iL3G*@Xg_W"
    "HP~i{y%n~b+{Cwr|26n~GjVnPrjd3VpKoRy`g}WiZX>S2_jg2SdC7AJpFyw5XYk(1w5t=}%;%D%<!1d<<GYgNQ~r{yyRv*P!QWcsuf=ya^S2h?"
    "-_G*SOId1@2HEP6b{BbW=li>e>+l&oceB3~A}+({qI?FuE-`5J!vA|ns~`S1Agv*BeZIe&Jiv|k+?e<t^4`O+4fqbvO^87=d~U!tQkOCW3|E)9"
    "F5g=|13Su6kGLV91M=15uOlwNepirXP&z^@!#>xDSj(v?>!cCoEJN9wL}*P(Zx;SHryTgdm-%W=tTYp$8`7E*gVus^HKgqK5#Psm4awV->7x(b"
    "&oa56dDgPJpYI>wGjL1BYe|2Q_(8t2{B1?PR!m!Q3qAw4=5w3y{~?yu!{PrU#E<YDa9h4BOWsF`@%tEYJL)p%nD*2ocz&F^s{-{<2ja@aH}ZWu"
    "hDErJ)Hj`|YZTwaXY`dP7zg^wlcb^VbSA9}%Lrk*vW)QDjb()Ar&tzv?#?p7^V7^T^7Ra#wS1ms**rqrhP=;4-uH;mdy>|Z^k*4gPriSK_-W!^"
    "e147?wBE$eF^-2Ae-G9Ho}VY~LHrn>`;dk>`!b&1r1#^yetho9_b(75o);O{OMLFZ`t8WNYR6~PbvmCbvfk5)JMbCx-k;B?y8*1%DvWPHq^`TL"
    "?w(+n%B<%nSl6BTtaaU$_1l$o{2+gyV*NhFI&Q_^fvoRAl)oME%Y26HgGqmd&yQ1<A<RPu;>XD|n0%nUO8TpO_c-Z8`HbIT#IN$*EBqbC_k$@@"
    "JId8DQuZ&iyfRo`io5XnWj-tYHNHdK!<p9WOau50rZt%KH;6~@`4xs6L5z4tl7|0Ld^eI9w9(=J7}&81|HtteczpOjA@crB(kJp6^ccf{{#N)u"
    "iDBLj|0feq=DP`ua|$uipGtYA@EvH=7>~v`Jrd81NL({1!+%+hgNWbZGs@=O2<<hN@jLu|nRpi8&E_-s=a7!)_bA)@#Q6PyzjKK{<U8Pb;s1O-"
    "FJRdBD9dcdKb{!0kI1j#7Lb1qd6ah!<ylBx@O;ehcwWTtcwWqS=Cd6B%kuez&#$xWUuXG`V>+XWm+*N!`9?A9)Cld9NE`fwdHICz-(?(2`HVQ1"
    "MdDq~@_T}PsXz6^r=&q|tRQVAd7j|=mBcIftUSZW2ihvq!1GyzHjMPo_ze1LKCd8c4f#O(JQ8jV`_1RXs~GkR@_xa0z+dutHQV;vY_q^$@p%pT"
    "r||a+;x8C}3e%gy@?R67A^ckQ3B<RKG`x?KmY|-6K1ou~b|rp_&##fM3xAX3S<mO!NK25mfxk-M$hh#kiFgCwDgQ=3ZzhlOb|?QP>iO=(Tll<{"
    "coX~LHm19c@xI1Bv5oJ6w@2P@W?DP=4EookZy@gu(s%IP2LA3O->&d~H~Z2z;r||D{O@I3-pjPd^ZhQq-^Vb(`}q#f2gtLBaqlJ1x5S_w<S+OR"
    "@tyK+XL@@n_jcm1`MjBBw~4=pS&lpTjQ2-K-%9!s;-id9W!cGij}Y(WI_wzNZpXM@x`lJE<9wgVd0tJ<OS1U>1pJy3XYm<0n|&T(PO&d`CSJ|w"
    ")9e?k`Fn=#9rN_FjOQHZ_|1r$M&|tAk=~lP1>4zq(!S@M3-h-N;r|bmy)Wlly*R&mk#nqmeD1;bKXN|yBj5F8oP8PZPn;)0&WlXv8P?6ulm&J2"
    "3u!3xUrGBd{QsTh|100^r7RaH=MOAX;7j5EAEaI8^AF^`O#El~e}(el_kYCr{fqc7=B+Q|%VO9|#D6fpzez*<|B&_~@dcLCKct~-{v{2YP`Pq>"
    "TJBsv&P$9B&zBhPZ^n65F8}-z<G?d8;>g2z@cS>*`JVagOMHdT|H<X^srkM-m(Oe7Tt2_R`551ir2ojWxF(mE8}IUmzXihog8T=*HvBJ?%fAC("
    "VZH;s2<Zj+dtHR52<b&g*Y~-|Q<Qv&XC~)iqd6~&MdoI2M&@f1`EDY|-x%jj%SoHY`IXMIW^$Zb%ej`$xu$X6HJx}S>1&Cn@p&f4pXHHs@LVjH"
    "$8#g|rVk@?r-hu)EGM4J|AmqFA9J4bG3PoT@pm!jIg9yjA>-LcT%2i_$mMw!k#8TvEM&PX<2+?4!;dFzDd#QA`8<)dWu#rt_>o88l6=NLFw$Me"
    "vU;24v5sT(T0YMtElyggFih!O{<%yp{|sC<mw%3v_l8_PU10Fz`2fcc9Xk$2^13fFHtpwlw4Y<r9{%p<```GxoMreM@j>$8T{+V6{vgxa&EKOO"
    "M}Fh8#(9*_<rx-nR3HYeA~9%383wwp66tskT$#@|GXEG0s^s!zglD|Ji99DcHbM7R&E>}}9mj6Y<;SVxd{>RMOpaff9G~j&_f%wTI?eG2ztwX2"
    "aS6X?B4ZTfo5J`Z$1S-$#&7lT|5iQ&*C4)?_%=S{_x4;V8SjA1{Jk^$uf^Zm;eQ?e-bGxMyvXYv<gH2mI(!E2-F&V~3|c)t-^DODGaiJwhctw#"
    "pDRVXne_U62E75F>oD$y#Etl_4rz@dxB;K*@)_Y8GtbCV6XxL#;@W&Rl(#m^t1<Z-lTY~@^F44t{(#|Y^EV)`WmzCz7ydUTtr>qoZ_am?VVjZO"
    "jPF3dH~eowKH&TK+??q^p5_eSg!E>7Zq6_o_I`%P?*kEhFL@u}b92^1OV&+&;(J)e4@PL2Z2J%L8T3|s25)OV1GfqPA0lqZXT=Xi-nS+l<@Ye("
    "qx>G>b3M}P5;r9szir8f-$#ib3;)~kxdq=j=KnF$nldiS_f5(37@xt@p3nEOtlASl&gbT&bs!&bM?T}X6Y&$_|C4-fOWsHM+nKU<AbyN|ok>Hu"
    "E~Ir0|GPzKok{P;XV9PGb61v8cb45F#9F@HS@us8KSG(FA%;xPlGcNKkMMmD;%E5`o}PSeN4a_uL#|$=^&-79WqgkBA#-oio+n=yzJH#$H=n`N"
    "hh>kxfV$|*`sm0yc!0Ey#C=$2&H3Ar@B6WC9_Mez$onT)w)lO4W!sNfX<bPNev!{Fk?(Qh7x>(V&!DG=|NZ&gpFD~O@Oc2^1Rlue{-iy{v|c3r"
    "DgF*3#_!9-FY_7i2lIIV<w<9{z_0K*ofv5iA=dW;BlK5EdzEy3KbY~qN(|aiV$g=ME>*T+#KZX9o4*;v2=^LkuaW*T;~dWS_<x=6hZ7H`etLsC"
    "3;JmUY0yt2sk2%Ww_<-7MH>3V=tv(KLs}2wr`h($l7_ZFjx@CK@uZ<GPay4i;$CdaZ<2<5P9zQai;?ykaR&4BRwR#;NW+-_Hv0m8Cllj$3h~tN"
    "cN+2ZT>cq&MlSyhJd^bd{9o2Fp5I};4Iv)NXYjmB`n!AwJd^J<>@0?vO}U4XHk)`3!yw)F!r%9aKj1rH&^{nWKHek#Kd#O?Op2rH;$dfHb{7cl"
    "?yiC0PVnFs+%32U3GVLh?h@SHElBX-?hptXzB+IH>e+t2KkB*XoO|n*^>p{N%q%i?G4+>#r7gueeHp%`aQT*-vVy*@ggd+nz8WrljVWv4D;V=k"
    "Vpn+bt;4qpyn=eGs4Ki4z5y)l587A>-Uyf71YV8L#caaAn!d~cZ^kdX1-u$8ZL2BU&^FP&@^6R#LF{%<I~$0TwgYV&ajVfbpznk$b{Bj*^D&G0"
    "Sr2#fGzXvb-Dn%Y()JLu4s8#3FMI=S?gOjM{b&ck(hgE*1F;7^crRSr$|1%jdl<YJI|F<KzwA*@>{d_Rt!PKV(vHE8kmnd!+v#z%<LJUCh!;PJ"
    "J<i;pVs5vAx6saMv@`Id_;(S1ih0?Ib_#qNth#66Tj|?L+Fb&6+6nq}hB{l(&Uo7WllIPmPvJlBY3CgJS@hG`bKnc`GvG6{qdr^&U&JT;7yKma"
    "zmM(VPxt}0qq%Hb+Kw)vX<N9Ac7>Qd_^*I3!xeMYlxx(xidB2p;leklvzOQ#;J@KliT@j{+&5`Y^=^6EzfGUyzk_y{7#Dk!c<J}h?x73chs*!K"
    "l!w%Pi01Hp_#@&j)AvW7m<Pl?K);Vw++*-#blE3h*{9%VtnUTZ?KxQb3w&C)m&~Wu@fF%Ru(a32xY+B&zrrW|4g4H=--6%bJ4c&u@!w#L)c1eT"
    "<$ni%!Fs&sICqCNy22daVcw<vOYA-P9q<RZ@JIMl@ICN7&%Av?`%KJJw9nu#;7{cJK-;okJ@`Mka(qMk0R9hM4_SR9pYTWWM+&f7Bpy`!Ouc{r"
    "TUXc@V7b~046tLD9u#1G!odNS%Z7lzgMTBxA5AtCpC2pzEBXJW-+^dh<WyXEfaRf-F!adyq(y-X>-_O9*LVhVK3Se~#=)FJMh&pMBIl3d6*+$#"
    "$~ok4xXvNJ53sx?=a1qoIe#3%IpipK3(grwaSj<R!1A`7KZ>{I{BaEDkmKMwhm0Ozd4J9y#rt#qIG%Gzjp-iOt~90?j9X)h8DKSyDJJ6_iY_fy"
    "fUP@-da<Z0e+=qMyU+D7X|aim36>TIuH13q!m@Gk$;JcA#`ow6&=S&CEOIBLt@!Ym#K!l;>w28($e#!;5xQ_<cx>t=1}jezv?S=lN#P0TTQYER"
    "d<oE!dvFSPN>fq=*z1C7KM^<)`Gr#xC!CnJgp-h8I4Svrl`jog_0rNtI#be<D>Ym=gDDx&GQm@mFEe>EqX}mrE;S`9xs)RtnsQ`EQ)~`2jXNi~"
    "_4)XLb=T)37n(jFx%kYCK$oV^NA3WtjRKD(M_lqK_6PF(NS+bI{s`9RDNlgSp^`Vi`laPXj|Lyj=S*0dK4<v?td@@$;rs!XkEK5;=u<AR(~_YV"
    "fajuL1;M$&PAh<}`Om`K$`)c?3lpb$Mc}!~U4XeRKul5m#o$H2g&B7d&pZ@CD-O=X_=<x|fTfj$3+IQs*q^8`e<?KiOQRK_UpXn6**1!TbJEu`"
    "XvM%z%k0rJd$h95Q!)CG8C#70$X|{a`O2eJFy&|M&rPX>&5W%KmcI&`;;W)nf>)%iQpA^Hyu#IpbNWxrNojZqVyY9TQiHtGYNBZ$UyJQc`}kUD"
    "wONC)_-lLcFZg8ZfNN7%xGvb`t3zyEurwV*>Jl>nEUg}K6TtQ14Os8|;D&JFM(_sYZ-i~^@s;*$FHJmi*p&Hb0(W{dd=2rHhBqg^1u-tRCH_{X"
    "v_@}4U6-R3dSkfjX9LDnhw;ka#*|;F(-z)}dTqhd+7YMH-V@&ezw&h?XD3rS!#k3zF<KL}`t+kN@#1bBI(h1Kp`G`f6Aa+oEs*m!ou75({7vU%"
    "-8g3p0SAG@;9;CcbtlJr&UM2%r|OQ?IaUwsZ(!M;;9jQmHl+`m`0r?aP3ed2Z^{7dKyX*u4xmq6>2nzEcO!NX@sVk>J8k_A?@c>>Xul7>zSQf-"
    "`0BBp3lC<VWru)=GS^z4VLFb1hvVx^Y$xJ7!8_w0LH!}r@67l{(tcNPAY&WFn7f0!F`m(ABk7;&j)8Y2c1%D-zOlqf8;3StV<lE)BL2~E<)1{H"
    "_+<DfG~p@Oso>GXjbcrvnKGRsJj0Zkrpy9s4Q4Z@KH%S3k2z=q!2QTM9c?yk^`K0q{ki!1P;V}H5;0S;^T6{>S>VYx8=ve#@B;8`^34Y?0?(yi"
    "bLiVx)_5@UJ(f9N3?IXMF9uJ5kD{L9mtdEA@HqGoG;Kr6=*L{zUk+Z5Pk04<C3ckuuZFJzuQ6pUbyr}QgV&j|-jofd{9(#Qv`waLW)3!CXJ9we"
    "uhrz4gSHyHfjTqDCBB7iWCQvZ@GN4tdU9;0&zsSOw-Kj0+fCVlwjS>Eo%q&+owf^oBffRuo$%e@J*MoX-A%Ny7rY(5fqeVOxgV|^2jIKWc7hLL"
    "mH!ZNPCpDj0$0pYQ;wN(+>{ewr=3JU6=3fp=zhX+u(Z<w_Wpsc!=Hf*%YO!ZHo#uPU&wX+KLae5JqOnHe8tV@y1smhmH$t4;j_e_rLOdo^hf>D"
    "J&p4LHs5*Tg)e}mUBoK(FSzif02}9GE`g^J=i<dR=F0(=Pe;E(J?U5RT_ev${MW!&;flF#$_@BcxWhN#r^)-jxyI+(x#_8Yi#Be6rQJ5=4%%J#"
    "4eH$mYklqo*lXIdOCv?#`|t<gd(7oM>Rs??!VlmNO?gC}hu8<;$M}Swz@G-#Ys&8ajJU4Z-p98T?U_e^j_(oJY0m;8V*ldWukZ`FitzugFQUu;"
    "oa>Ai@IU7o<V#|n)7R&;Df|-tD!^U`d_fLz;n(<{aV_&T_)UPt&&mImHvR#-Hs2BR7VNY)=<ju{i@E<0VEF~KkKha72gLkK+y{J@z@PB_3;sxX"
    "NL^{4(LSR){D~Z2u$RD};a}mG*hasCZ-KAje@GqS|KMN2U)Yv!dA8>}Y}4P^mLBqA^ncX51s9HFYydu=&vJ(Y;EMI3|3_Zsl>ZxAATf%)L;hRz"
    "CkQRb;}7;(?)-uHu5q0|1nl?OYs=TUW-a}1xbRD^T?;Gr3D=@SefIk96Rt&v`Rw)RcWj5^uh`y%RbI0VX<G{SS^S1;+RFc$YvaPNxE?MX*=J*v"
    "U-KQsXFmr~eRkW`cKf~0a^YxL#Y9J!KZeiN*PO;={xzpDv4Lo@n0L)#Z01oV4l!|k_8PRtFRW|C;u_OiK2PuXOi7DJKh+QQCq8{j;Ir3}-8E)$"
    "UHeVwv)@lb`CjlFn#yl{cTt{1rX<ED0Vf70r6e;YIac32g!}RxL-~619YeSm?Fski`$j_Q59GVf|BkmD3uIIH>@h+1rsw#Ol5J1N<WxRePxfze"
    "==dq_{HgJ!@mVf^TA$^@vgz=pBi_|ZPu;Zm(x9b4PfwhDCy7(e3_gpcWi&REFG5RCd}i{b1*at@6Wrk}p4jxnWra)62G2}vHgI-Raxix}u|N1M"
    "&JLH&McfZ)DTv8RTvlQn&Pi-mYzq9j$&&-DT(T*_ivN*V**xHE@T~Md4_Y2{hjSCJn7nBD(1r7xQUIP0E?f|tk9zrtFXXeI!@F!#g}}MNDXCYG"
    "yt0MCdExosMQBU@qG(0o1&J>PE<%3A7l*s};^1O%#g{-Yie3U-(v+WkcKa#?c3LKM;nMIj@KWHi9)A{M%EFzV7oYTUXywp_%fp?&7(VG0&?=w{"
    "{|qnB98_ctGzXQ?G}g*!CBVhWQ3Xvos-h`pH8dRys&l-k0oSp>&oRmE^F!G0SBL+@@hX(#koK)LsH^>}_Os#aU*oZlRcuX;RW;dnyZv@8_T9Cq"
    "6P^8MZSXJfr0fHK0oP*R9f^H*9roLG*hhzY_M6&g)-|@CDfLZhU`j)u)npsts|T)+UXPf@=q^^gi78D@X@=ea-Vm)ZxVb4UOle7-R^ZmAv@zvZ"
    "Q`%C$F1R&Zr5$;twMT1@?))8Svm?IN=*_6BzI3Af&hTa&v!ZicP6F@3{EE-yTA7Yp)38a=qfzfA=K|3<9~j7Wn?c0SgeM}t3%R@C)A>LY&Iw|2"
    "+}H8HE9V4(XfZe+h=VVX^MW{>7br(J`XSpL+(XA}Q+n#y>a*XMrS--qy^k+K`<=KR=)Z%zk*7Phn<r;q@=oJgmAhu8F>c|!s2^kQ&OAhe_a|ni"
    "=Nd*obQj;x7m?!+t}XP3uj9H(KTqGp9UcJhPwW=PKLCFZ`tIUnH)3~su3-%H+3N<fgTT@U`>fWDHPAW@Va;NKhr)-#r4PeuEr**j0^Anf)l(-1"
    "@k6OI0`B5RP-htZ7>X4ii5&rUz8GvfZOEf-X_QB6i#`e-2d$0gvpb5<ukwv%dl(H@TVqTa3myj_i8h|t(QJ1;i5W}WIQBJTvE$e;jit^=$_Vrk"
    "^sg?sF8Vm)>eFT;+Eb1R;PGImjYn?;R+|&~JoNVXny_!1h}HtzlF!W~J|FT=roPG){JqK1lDbogt;l)=bF8b#@vbsl$Gd6p5*+KMfvducajdJ#"
    "@vb84<<@yRYgZ9GiX1b@JB>UuXmdKT^36n(Z<a^vNZd?pCHymqnGILHIdI{*aHr40H;=lr(C2~Yqt64+!#@{32P?jS*!kdv92?rx$JWflbo$?#"
    "<H;h=F=Zj~3-PtXznB==CE%qTW168Y1xs7Tv1d8;m1~75E5WNwSq)zS7hYq^TH09$7hX@UwcvFgeKBpUgRcdz_2gSg+;Z?*@OtWQU<`}#FQ=a?"
    "@hzsm8_@pHz7xL5l+DcfX6A7wcnf?hcr)=^J$MUz8+a3Swy+MH$*26=@jJW?z5>30ZDAF71u@&vR-kVKcc7hZw6zf2f%V+MdTMTVqG`;#(Da$x"
    "&F7~IZO`EIxX0t4i+>N?>8tQb-|Nx#G2gQL!SWw~?}Izv0s3`-wb_90fX9CjpYS2L@L>->LX7xPH2IIA?W2FYX@4JB@AjqQeM3EilahD;((+7B"
    "DxSef%d<CW9M*MhpRFr=!e_Z~TAr~HKIyYQ;Zr`#g-`n|7tTr>>3AL|E6<H&hiBw@oa{W4lb)Eg__M>a6PK0eBTjqrm#05DcoroqHV4n8l!Lox"
    "Rmywvl;c^8%5eAm#TlP%L-?%Ea^XLHmJ6TrSzeAh%6;Bv_3}KIQJH5js>0p#8ddRC=9!A}*s45VQ4?N?=LKr=%s^Fi)w|%c?WyiXpXDx33v&MD"
    "v%d1=Xo0^ad7GlO<Qat4@M_$j|BJfK(Or%%<ZlUYj&{js>$HZu*vmfaYsWJN?pcG@Ja5o}=MdVUx5L*CUu$fafQZ~zd^WG}RiEWuh-*vCHJ|m#"
    "UiaWG+}9pKOcTx}Z|HiF&*Gc#TX3h}_St(`hq>3Kds}yW79S3X@abOHE$ZDh<sP|&@B3_>+i3T}(p2|0ZQVk@?Tg6$fbVe+vCTP$(RZvz=#TZC"
    "2Hpw&i1<##bb>blKP7G%T*u01^y2~FGY0!2&b#}f4`M#{pbz4ld@%K&gP${}gW#$&i9EeHFPp@<*<^Sh&dVlqZuUao`DphAR%3Yue@MN_o<2_k"
    "Pr~;A|5We;aC6F3&IeoJYtEcJWnNzEdINkT#~tn4-{N};{s+F3n5Wpc9{dizgEriG$_`?7Q2!}*2gkcz@Fg4{Hgb$O3O~s4;V8!lwey~~Ho{%|"
    "|Kd9W-$=c8Xve_PKKSf!m$=_BdC2dW=r>E`D~a}!_t~G|({Gr3^x5AQY0htqJmq&rUgB%+eh0(g&%_E#`{J{4Uw!uXNS^SUByaeA68$F0e?H5v"
    "@;fBrSNUy{x4fsXT;F{5w>4z-TN|JF&5htl5x=*gAAi;FY{-Uqet*NyZ*9ni@;e*h{QiaeZH;h#A0rh0zuyrFwC$;VVOfn)^#TIzZ)f<74Ggqn"
    "3^F!2(9UTH*lCZLYhgcJ_91Jc_)ucQhzUju1Ba7Oc_IheI^tTZaCF(o=zi)xWbVU>jY5q06S#0xbaAcQ_knheg`)*pE*w43a^V<(mJ7!Wv|Kn="
    "pyjdPv9WOiEq+bAYCkS*i^m~O+fF=#<1@|#V5fzm$7hV<3Bl45!G#lJ6Mz%JlYpfqH6<BZa;)?e_{3A1k_w(0e*$oFcpCbszNN(<k9kdlo(7-v"
    "bkt9Po(^AHa014Zh;>W|c3OJ$WN`H}17lG?Gs4~YG7^^ooQyGLBqkGBT4u1*(o;7JzD(FG9{)@BB`NWzVs28<w-n4{QfyY@G}dg)MK<a<oB}SK"
    "9iD^wDbR9w^ql0)flZ0_13VX4T5kHE314n-7RIA-{Rozp2cCu4JRUtgzPzU7gXf2*Cnh&-{{U8-1@K8L2$ojJl)@gZFnJ1-*X7Sg8-<B0h+dc+"
    "xyYydMevIkWt(%`W-->GI5-WT%c8`{mhi+DC%yzY4K^EkN!CXEC)Oi7F{RK;5tj}76EUS(pB&&^aQVxim%*2VIncJJIVlU4Rt}%$qddNRV8xUr"
    "ro2b5fbVDOX%2-e!qt~b%wZ+wv;ejc^DA5#UYYvBRmk%*dKGY0u(WE#h*zh*(%>5K8ni83llH`Gk)sGPwb5%6R|#8-m|C=58C#8ZYk{Tx0+v<>"
    "{0n_7$DCAT?!@adhvm`hf$QNbPmX%{>!a60Zvbw9uO96-z~2zP0eT~FBYeV**<Q8%Henkr3N8+B%JwJTjO|anIonxDa2a?D)<L`_>mlBXxfXBD"
    "T-N~CgtuY-#D8V}#M?54U%-vv?HEfVj+JpaKE`Ei8drO`{2kE6bw1S|UA6;yN9xGm30++0TpiJ6JE3=`j{IHF#dTiR8C|vudRJ4r1=@2r{Z3L>"
    "aCh{s<b2EdT^G1;5Aq0W9KW$%zp-X+?V7S)O<A*2*q*FcPu9$>T?^K$1#4Cs+luv)?ZtZaV$IyzwPC&5ux7Qey;-l`teIQ8cC43dAJ(q}W6+p>"
    "XAHlAo5DN5o!%E;Ke+t;(SJuD;EC-|`~a|v>5n#$Ia16Z=BOFCIeaj4)EwLr-k<tSv4cEy2Ycd&P)BwsxD);8fE`A@9&q`GqxWO|d!YBg*AF{_"
    "IF*s)83C3y%9PP?ZEIuLmd1jmjSI9~c)TeS;KON8@gv~E6R7KQOhlhZ+rpFZO+Xt(A12eEQPdlSe@dXOqxh-R6`y9xbofZ-T4S8STn|Ja4IYhe"
    "Aa*cuGg*Vd=(E7H@Hu@neVmO?+8knB>|AoqWle|B$BFcF9(X!=W{`6t){T9(r>!~Up9q#VpIpkb0H63mQx?Hx7lW6WvJ`C@eN!Koo3a9JC7Q;u"
    "3Qc@9apG%CSqq;?ojH`1p1LdXFQpHzFYD0P!<Q1f%G1^=V%ESXqOGP68_1*je~?RgHlm4dB2IiW@f*mohW>8>PsG0kJd}N0OK>mv3iffmz-{1L"
    "*~f`*V;}b`xGj7rbzI%;#BZm*@D5XU!c}&WXBWAC#lH>zHhf#DyAA&e+FM5c6^wT)d^u~l6}%g~7Q6$#1}=RMSlV8&w0)-RXZ~alfDeM5b_o3t"
    "^DKNAF8>j*w4>Bl-DCL0kK-3VK^^gv)D=I)v7{}y4}2Tk>8J7SfXjad{S;$7i(mFn{Cm-Mqo0Axf6l|tkmn5gX~w;WIov|7J>awOE#wkE57*c("
    "z=bcOpXZ$WFRrEN{P8a|of}@_oKoj~mpNZ-2(Higub`=aSJBRaPt%ucXj{P2uA6cLP3JA|_>IWF;qG@IyK@es<4AXWin$4vy#<!N9T-t>oaY!c"
    "o@2^1xMHTEkE7llblJP$@f<%UV5f5Im`biO*!k>Brx7=ved#pv+=aV#rxJG${Vq8cupeH4J`uZwec(dkrhym0@57bv0a)5Y@B{W~OW=>N57GW$"
    "ANU9R!S&cp>;pHkAKZZ5$7fJ^9+PVm^_Sq^<k2_cQ|uG;edOANb{+jXJ{NP8&+<_|&j+!``79sj^L!Y4lF#x<w);cG93|gz>L0~_9Q`S6yS`jN"
    "zd+vO;FItRe3s5*ud_Wr11sNiu(TIoX)nP}yGXuQaQXF)&+9<@%&qJjus)+cKC^EF?Q^x#g){P;t#C=6nG`O?vy}e?+Gi!j-v!#|9Ls>q^W5Y6"
    "K>G}0dE)=2j_kX@i1-iG`DpAX>PUN!{#n<C(WQL`OZx~`y{}-||G=`}z_R+YE#XK(_PItq?-&4<CLGFh_dc*R;hH?#7zlTI5I)(sJo^}o?)<fQ"
    "4l)Gp{2}=KXn|NCI27(DHW*Df0nbH-!9&r+>tGYmrg(UeeMZvx#I>gXu&&xJA_v)RATmB-&3Tj{JMU40?E0zB_d%8mM+>rCIJ&Vh;4y<N|DF<y"
    "Ix)cC<ByFNhx}3T$01%eF1}dcIMj<pUFC^~rV<~Yv;=6X_l|8bAv_kb3Bd{AijT$^z6U3Qt0bn)#Iz9|e`5Sez=^1v1e_G?v}D93rfua)4o-|e"
    "IXDH})k}#_<M_bmO5;d{79T7vHC%bq5FZzR8sbyK6_*yCfHu;B)8k8kmfnNY!ZpSW^fLqfPJ+!q-;;qenvx0ba7xek($T*9n3;a30;i#mS?IUg"
    "&x$7hd-g9`;EKscd}?B|fwNOT9XJO(2V8ni>Nq_oSh;_oJ(XNR_A?_b7rNTaO>Ay_nQ8w=`jiJ>7RH{JcJsnBfpehegG<j({Ve3m4=w;#I|bp{"
    "7)K#+A$-{wQ(=$42)?4G6oU&FhpR6osHeV^L{r~>LeqY?8qcJc3bN1oh?fqs&(OGMf64^e=W)sg*=KHqRksxNWlK|Ewp>s|z4FwRE$hisfn16$"
    "L;TP5NymhW##S<=vME(esmj=dE5fUpQr(mq;2OjiVlIj>XN8!z67ZbNM+xTSCwN}ktVW)i<gZ4%m1w&tT>Ys<Ty4hv3%CrtHd-xkZQ`quuZ|~w"
    "T{Pvdho-*QM=K021TF!uL*8oSs6(E5@G8XBBai$Is3U(vw0hvW#5Y1yJB`tVo4{3?qBj9Mt&vA>hSuDa7N)dh&Ra0=CBY@IO~5VTF18uIGW5SZ"
    "wv`7rgv+)Dw=v~cctf~wTl7ZQHsE%&r8e6W*NoDZm=5^bQQG70h_4-Om!)s5!O}XJ(iz^Gw##DMg4>d_EVcu<3-!yAqbpciH?;1i^g!!CpUPr?"
    "^W^DHOiy@Oa4)z@Z{no&LHpg5zGw|tkJ`*_1Gc3$@OsQw8*nqY+aB66&;971cz<|1V)}dZj`#-P(>5{?UvtLS5#E!&_Cg=T7zg2V;~h-g5aLvK"
    "s42rt8E(o5xbR50@F@6jVn>@Y#>2;;jRnh&1CJ+8cmlbGgNNf6o``RfDU*qxf`1I!6!28A(<Tr%jXV>;6Yx)k3r}Y(YHJ2ucqV)leV;^IvrL(7"
    "${g%mu>AArgY10p0#g>!-XhwbjDL{_FNQCs4dErk3onHWFC(9P%i&Y8EAXwLZQ+%~DP|RXD*0A{XE6@tUrl?$Yv7CUuLZBg=kPlCdge{@w*fwr"
    "b(qO~{^8L!5+}Y1F1#5&llaZxE#N;G+d}dzL=)Z$*Z8-ArEMohd<T3Xb_>3paQS!P-v-_R*LT(3LH7IV9v#EcRQ3f~pYZ-5%lE?%7<<r^L-4(D"
    "S68}XF2Qx3>M*=6*Qmtna*gUT*Qt&e?I?MU8G9To{e-?lVUM7nf*+@xK$ksDyzCjU>{;-iLADLW|4IF0^zl!Reh%OHAlshs1=>1=ejzBLFBd#*"
    "UZg!~f1&?{?=-p3dvadFe;J?JKa9P^oLzxmA?{D?dFosx*Lm<Yxa@ULJK{H}dzJXV(Otcp#N5IsU2AoPe%+@274$pcJNT|(uM#JG7k-z#SIK<~"
    "?H=`&?;dsjmly8z`}iJEUv(eCg&$!R^BCV<>ODe#girbt+EzPHi4%WDocMF%9}$0rYpS}QD&B`{s4s%-HC5TGTwlF`Zws+c$^Vo#?qgq)|0V4`"
    "BF9tOd_|o2YhvC|UgCR$F8)^65A^+<JnyOdo?OEJ!sY)LUHk)Wyg_?I{*NB*9r@qT)(7xEaAA%66Ya=;24ADS7ib^Rzff1Xzrz0`<{NQe@P8L<"
    "?KiOWNWnHf0507JmiCRhA8Gqv&)7dQu8+j1|2OFWHP-Pn<M>9Oqy?J1LBSTkf(r+u2hy&z@9?QF4u=F=?hm$Dn(Bq31!1L23xkK75*ZwYc*VYD"
    "pRQ|1N4YK{95vWpM-bn`e(rzQor3N6U0o}P7HqE}xa$q#(xV64@1L2dchr+#d80Y&+6cCJRaZ6!ZOBFk%f=+H^29PYwkdIfEf<ajcY0KOM~D}W"
    "YivAXrN<Apno0tEM~I7so)DjSB624N$D&SRZ~|~V;*!vhMBq5&OH6E1cwDq(#7aw!mV~)do)mD!q-5TbV55Phr$S2wPXdmCu5qWP-LuTmNo*RA"
    "KPfR6@hLVfKE<SAzAjQPExPKZV;rf$Nf}=X`kx%07=Lo&)06iiZDk-w8nCoW93S0rG9&RBsV|(K_%y_43bwJ=IksIu%ZQ$Vex#-^ndzUjENEGY"
    "SG{beWXGR_wp^Pz&~u_?M9YSrg7rv38$Y0>0H>n;AMj^^C#TIU<cZFjDn1uH7476ERylt3<jmvIa-rveOV0~eY(8uja^(i+BQ7&qKJ-h>uRAZe"
    "#JPcNe&#Jd^C)~1{SwFLo7Bz8e5EHgCvzx&0df??=Wro-Vd~~&9&*sfB4}CBilP?==OCsqafRTDe@OoxaE@>j{*eB-eifuYn%82ihvv07n&!0x"
    "T3&D-=C350`t%c;`c=x)&(dh>R~fWIU}?|k(_@aw1?YQO`X*kEI^yMn?R6LJS1Z7Ue-5@>xT3L@h?Bn}xN@+KQ;hb_mBEUwLX2!xuxvH3th+uW"
    "Tpcc313ZB5{LQgL_|7i>0Ims0s~K#+&&v+-Tmz^TY`^yx<Jb|MbtuMKlz{)p+}CFQYvaqyI+SEBO2KoJ?-#~g8edV?p)~7K2VRJEdCl6qW<9hP"
    "Wm%7c*gC{3e_h&8f9s*C)W;{>0A3F)ts%IPDUD5O;_){{uZP|gy`Bd*Bxf^Inlt9&#1vz0TA*pJTB0eg74uaRT${KS)Nctcfxjg&&Ed+?+LSh?"
    "{7MmSYf3v)+Jifo(h=UCIHz~Q*BLCWiz!{<?a<nzcOq8xyV1{X%w0X&?`}#Da1Z=#=xcXyH*)-@?T);?OzF)y`@mb#hu-v~H+pAcy1;)orLQUd"
    "g6+Ag&Q1Gk+eaISJ_y{5`pv<E;X}ZEu|v?shmuR$F!bT@zRXz{^xpJQeICI$-59&z>&kg)C;W;VN$#%X2>}lSk05>&bw;9%29GgiEZT7D4FQM1"
    "2QXj#z#;J8iR%jvfe&Kt`hy2BhaqSI;6d>I%zpq{2zADR-TAoqcvB|8g(otG5oi;^vXk&hpN!Um?V}#HEx0$l1=~|^a4&c(*1ivT3j33C?4Jhn"
    "`6>-A#r|n1nqsG-ePth|ebp3lltrHco<e*b^tXK98cKfGPBYq_N?XeRmi^!d>V1VrBA33GO{I-~*hs9A;{&l@gCag3k@)^Ln6}(DK9zcrStG62"
    "G_cdAvtGJqb<FeL`HW!uPM~yQX<fOuRhH}VUAZRT1KtV$%wStbcvi6GU5Sx4JJ{;NbAl}wo*Qhr@VsElD^RaDb$ioZcdps@=DK}fxUPrK54QCc"
    "zaZH13e@ZE$v2pseZWrZ>$wjw82`dxo2vraLa>gvgSpne$l%4MEHP!NDa*jJi@?iGSz*e`V0&G8Rj|G0D!UrICfHtY{ol3NV0+#5f7f4wEf-eo"
    "8c+N>^z~qA8))wjQ#QhdH^JA?<|gn){KA`qZ7$(0@HP0ifVY~m&6MqEJBSnB3EySPZnQn{E!5rP!P`B2H}&_Lvd@(L*aP4L%<q2e67WIlti<jI"
    "AHuhixjzJ!|1elNj-VYu7d{GK!q}G+e+<5o*kc}j3%(=p!{phDb_9G3y9Ina*j^9UwQpfrZBHlg3F{j6Nqn2Z(oYe$m~HJ8_#|yFrW|D~Tet=;"
    "|LI_hcfy6w1luAk|5^BHtoWbgKSSO#Y!6$(TRr-p_+D|HNY9F$gTLguP%zhm&ZEnJ0el{O5w7bw!Qe2i_4v`EaGfU#*MdTcQ{BJxy$k*q#~<NK"
    ";BZgQDDZHwbba10^O=`j2)<(MRa347TYMdU!<4_#u7Iy|u5^=gfS&kna{M2~Ilx%>2x3MPH<`Rw(0Wqm2EJS9lZlxC4q<;kfqlNT+r$gsG374!"
    "F1~wk&Ch+X)9zDeGI_(XlWAiTV;F-riDUg(@M!F0&$xSXJ~WM7<H$RWW7c%Av<Ld0XUZe&V-J1;e`?Az@DsSh&*3UBh?9K@mj4z0SNMcq!{yiS"
    "(!U9|zez8<i{Gc;#qX#u<9F6~;n#2TtKSRwo&L9s<1PIb{wLV}e!l9yqmKA{`mMP4v@iZIeG*rjAL!41ey3erzg_V$*mC9nL>r%pRm^AFUPe8|"
    "e<1c9@$cxX>-!h_^MyXSzI~-XU+Ld-=I=k|SNI$J75D|?_%6h1vfuDWGC05#A6j6Dt*e+IG!@}Mv`FAUu<GhJI)X#&?{0*ISnP)jhj@JY%?`C0"
    "YDySZJUqmXNo~9SMyAamu-emaeMAYdbAKOvhul%g|2=JnlRFwX5?Gq*ePj)z!&O%~qJv|QQ@NBg23Y-!8Djew4WIJIf~%dF^x2Ig7JBRuyRKU2"
    "IACeQ?^*M>A$E<$<Aqor2m3xa0>>vVK7A5SfG&Rmta2oT$HO0!I*H(}ULt(zZ(_z16J6s-0!|7~gywv)C`qWFl-vo4O@Nlnl;ozQz@{`M6*v{T"
    "Y-+G<8nA3ya5{Kua-^r8YzDCW8L5*NoQb-b@uvZ2M9<>kS&0|U2G0!6NNjer?C8#)gLvsV(S9%`7rxwZ;UD37h|PnZ4W0unH#jeKq~(JP=QpK*"
    "DFvB>{2pA8IVr@PIh+n&*pwos6a^Q97XcSHrGzOZP5H@`Qt;y7lJL@|l%YNKr7XBCKH+l2sIBtMV>)nlcm>+|*_4W=R03Bvr3zYA#;>tgGo?D3"
    "Yz=T#a6aa;Ch^(9Imuazyj8%pP5H%?Iv!jXUeA>J<ZeLQRnZ!N71z*|M$~KQsaq9YbK97C(A+g)KAYex&U`gxy&5xjMX?2$$EK{MThnID=TFRI"
    "3FfZ?bJ!eSk?}SMH)9RlTC`xES}<3_EvZwR@w5cDVqAGV<8MU0R_LwitNPsr+!|a6{wuf*xEZ`H-0AJ`wWF^N%hw*<0$&GkJ8(N<TENxEj^IxC"
    "ex=RM@U|XbXJXr<X?$H6x69QE+`+>;5~pWZyBgaK{4>0}DLv4CGo_~~y}-Tk_d@Su%I~K11y|>J(SGDmUghae{a%zl)EN+BV^wFMv4hZL#Rr=*"
    "#FU}nVPI*)O&NhU(v(rAjK+$O!9NN-mfUJ<EcwO9k$WI`JbXOu45qDN@DcD)lnJyuk-2emG?6*zkEZdL;+f$d^h3|tPBM6Mh<)z19DE9X;aWVC"
    "tGZJ|>@&-<)4(di<*?JiQ)zF8u`@%g6`zUiLA$ePdpcZorOifH5uQY!rZAUtSo^t@d1&*&3rtxE7hYt_VzecuEHz~rb_ss*<?t2Ym8Pu1u4cRW"
    "ownA{mTPkj`a;^0z80+f>)?xMV;y)o?MYh?R(l(0b2NQe@6lJ`n*dkLAEs<HWfN9>Gi8e@TTR)9-HzP?-ht0y*`22Bf(!4)?lEOAKBw;m@58^}"
    "lmqaCI%hTIFnv2>%288}nQ|N}e!`TKXo@*Sy+7#ZW^(T&|3UIQe3~}Tm~z&XKTSDD{Y~UPPyP$EaSVHb_Rf3yb&5W_zMmt{MN|GF?<G?%)Akip"
    "u9|Yql<V*V_^yL*nDRF<H}%~BehYq^a)$n2C#Q1Vq25*S4fqY}{*Ars$#a)n_n4D2^yf0UrQJ8>0rnwSYw?IVdu+-R_*3{ZQ=Xgh0{jC0Qs1@o"
    "J;szb*jMP{Z%z4!BK%J0_1K5B@q~7t(AHB=8^ZsBmGcAKwfh154_s}2guAvrg73p0G7tCA&auW?-%la-+1FJ(-}*VkJ_GwD#A-`;*7a+M_5T-Q"
    "`5K;Y6&F^XWjs?WyqsrhrF{#r&)&)|;5ppy{Py`%@koCAJn2^OE}kz9@JBpzD!h~DO?`gb?mGJW#nb0c^jr2DeNx{)d;0&CF~}e2w|$WP4lEnV"
    "AJLxxe?%XG=tr=zA*T4Tq2Mr6!oi_%r$@#o8wDKIZ*wW;dvH{I(a@uz`KcEjzibR}4C0&~6HV8)WBIub4qnG~@7VZvfH!kJT6jIzl;ilVU*p!b"
    "OpQIR-(Jsj*E!?)?e$7shmP;J^%D5)wQF|`TYNXyH52;nwM~^oetRu@J6Q3F{dSGjPxUu3SpAAcpVhC}^i6HX@w6MCw$#sf^i{bNkYDX5q7U*X"
    "r2iUYT*jG%_0YU0^;;g5IZg^r29}nb81WSFq{O5Ir^F|m%9PajQ{zj<nk6Hr)-VlP8jn8>^~EFezaeS;*6M#l()q2e0e1f#lHPCMp%u^Ix9`V_"
    "3+wzTp67o;G8!$D-(va1dvcx?pWOOi5yiOwa}w77g!Cjvwl@D4BCP)k>4W_}Bm&Eq7){)r^XR`q=3(dJ(|fTxp9sf>@m{Tq)BCeJKS{{@w3+>O"
    "4)iXv>?hty7XHY4%Zf=$+-LX~-l@%uCY;4@xk`HKWB^Oc0vFCjynDwm3)&Cv{XxUCnv#ur(z1fHk;mceaN!*Aue^(`InM}p_&?sY{>FRO(z^4V"
    "BO`0w9W3ozU<B?8m;IUd?=mrOnx8!MGdJ%qW<|@-JB;G8IT>F8u=D-EIDTL(!a3pc=R*GhJvTTvKH-AoEWmqxInjiFq+T&_5#G)F5v?lNX?cj3"
    "%}X13XwS8u2VL*`>AO=^tm->lk@o~^z$;@16IY$@Z8fk1!0!844f>Oh_Eb;UX?f9w^?fTZb|iQ(-`(UN%J(VZVSJ|&9>I6DeEx|2MLM?M$i9f}"
    "IfQ*hcJ>h&SQBAsHTbNjV_x(gd=C1k&!RN<`E=hoq_5<Agg%=KLLxq^3-~-Q;=6_LQocJZg)ig#fbyuFm0)Rsyz8$%_<1is7k%-AM^j&QNAi6_"
    "co_fdJe>a$*8PMj*hk=b@TvTVu(112Vc~`R_pjphf55t5GLHWS)_?r!-pDZi_g8oc{{t+%l=x@VnLwV2{718})5h~3&5yVzvzQ!1`5$575sc><"
    "_YFpHA7w57|0}$L{|**j#sBTDg0JL1Z-w{rU%0|s`S06(__w03K@;A_Z-?ji+us&f`{M35#dZHdzL(s`a9RPs)rAZCEf+52w_Lce-}3*smm#kE"
    "6Gi+HxTxQ9;bMNvg^T+w59FSP;!F7Ly$$y}<l-ew`N?nZYm~&wCtM0He`&C^GGJ+C!P5NPE0Lyq66O51A3p9;6h|-bx4!c53fM5P?lI{*x$ZOR"
    "TE}PZF@1!)`%u03?*19Q7uQA<*PCl3!aw_M+$Zi`tpU%$_T@YNTkc`$yS?6b6xVx<ihsvFuGqv4<sHE|+yl`&k+G@g_()>JNAf<L;-~XIobU|Z"
    "dlQxxk9#B15^{fI6W3OB{YPV&$k>Eua!shB-<BTex^AQEHI@AKI?OZ=maXi!*I;yAMtCyUd4y+i-9~s4*KLGVuL^am;;W2S6@3cVb;PG~jY#!o"
    "&_{=7!mClgl0SkAS0`r`v>M<V_=E>?-KeJD+9}|1TzeC)NuQK!2-o0h5hI`Qc&^h459gX(E$Y@LW)#=xgnxkxPvDx}FU0;rd>!gnrN4E+vUTy*"
    "rH*hte?$)H^}+S=32R%_wmF*jY8P|u=`Gu=dk0t7pvJP@&S%@5&owJy#jFj9h?5=1`>ncOH3>T}C<2coZUwsYi_hoX)m6;H3a)E8eLdH<7Q+=Y"
    "i+5awXY<~v@Lb-f)tEQ(dDwv6$h)AcxIU)%4O}n#g?XAyo+Etrqj3N8DECB<!lU9p!sq2E*NmcYU-US!F}QAW9DJ0zC*Y5`U;5aCAK`lpkH-B&"
    "J#&+o`-lfT&nt;9#qQ&|B*&Lw7kQo$)BVO%Jnxf~dy&$Ua4+&XZ6@a0mOfV+<01IZ%+DdPySAvf27KOxr8NL==GtNd^vz(EhSX`u=hNZp@J3*1"
    "?s}!_ZR0wmuxw-UH73^SyYTJenxyb<t{XNcz7ch#HA36NwM6l~T+?*1b?8$QK5uo<n}B7T;*)L0_SKZnr2C9EMOQmb$Z>^hc;W}R&ew#P1K{S="
    "6;^C>5B?i|i|c*OiPyEmX4tdf=JZXuZgYK6n!Ele{Fv?G8P~=1JfG^U;`u^hX{*rn?AvRuxh)5;z#iiHxDD{-;J2P@gW~SG;0B%<6qbF5-2~pm"
    "^M&uYekZIx>RCK($9s7e?>SmDwr_W>GBGjF>Dx<=m-=iZ<nwTx=iY=*@Z4K7_BC3&2h5AKvs^0`*8TVv#<uj^`|Pd!mZ#vpyKpk@+qd@HBCL4b"
    "UvFdVui&<R%T-TWD{!Weh?sVM8>jp0?fsT#;(mKO^bUUO6Yl7@JS+Fl#dB~kUbqR@zKd`zyou+2>;<lgpNBi#nD{5)li2g%3e+tD*8SE_erub9"
    "FW@^xsemqjXMY5)0)N7N-^QN%=r6z@xR?5hd!((Yr~9*A{MOb1*Wq4eSHHa<sr!=M{8sA%{)_9t-Tl^{1E1r5fckcres@Bb?M}aYfPVu^>kN0e"
    "C%hL}+GXx5^!D3p^q0YX;KILyrCsG(zO*~sAL#41<tlnVxbRKx8T9vCdk1`%`v<~jxOX7jpS-F+04_X`IPrVjTNp^pK;i}w+YdY#E;|G~6fA8R"
    "SlV!~(+2n>`Y?hvM#6`HN5EBg6#8hev@u|5W5LqKft@y<y0R0<I}tt#JOMtQwp|~_6W@h(?F^m-7oH673U=BQ^eOPE*lFPDaMkOEJ{i56CsyN`"
    "ft^O5r_pcWneZ9dndI+AjEkMcI49zp#b@v-pS`Di{@k+|FSsA`0q*cCK9B$K*>s=Lf4Cph2KyfTo^46<*cPmQ=vf1&wL$O9vk4>ccLsOl*#y;l"
    "&%GVR-{)SBa256ko!KXJWi7NHn9e*`Wq;u2Sb1kL7ahs3clu`g?R$N5{Pvx_O1$Sc*Ke`x9I)OCoJYO+e#?L6UAP5)i<NIKITbtG6F-kS3;p(;"
    "z$)NsyeqiKZ{P9LyMT-R)>Z>Af)C*xKfUv}#BcdP-VGEV!25&3(p7JXKf*tVcL#-Q@!sH4@Dj$l&>zva#q@8PvCDPtuj^Dgw*W7PJG>e`hj|cQ"
    "hA#ga>PlaWZxv-3d1Tj7NAc_NuR&kWysn{*dEnXj))K!C?6h^B+#5{!gZgXe&pNc#*p1*#IzKjL3wSGh8+a4(+o`hw-yhiR9=r*z`a3*1ccSlt"
    "OW&<?T=*`y@Lrv3(&zm;2Sq!8?)*#GZiJV@6@QRe;Y09)#2rA}hqjpQVI^~M7<`y^96kbH$l9-@?Zx1I@Rh_KCf|Oz@KIBafj7d1kE0(Yc0X+$"
    "0xRYOd^NErz$d}S$a50BlYASQ_nqLK#2qE}6!m3KgHO|z@ENeQv+&czp9O0T|77h>l3(~7y7T+ceZ&c$*ZCIy<Mhwf-NQC<9=;oUp7@L4-Q@70"
    "f8zeKv~S#B7XHFLWntY<{tx__`^y)&NA2_EJ4Ii8jQ12dFVJ=%{5<!f1JNVF|KeVBBybS?BK$kz9d|eY9>V?Qi`<(I0S9xhQ&{g3U-H}ibX~AC"
    "eeN&o`<&nIzvr_LzXVtOW%du^SM~jk_{(tNOYjBQ>-gI9ZpW|K*5Hot_PkSj!*AcA)%&!6`>oa*+?`nA*1R8b({DAst9;9E$E0_cZ~G(Ok-kO0"
    "q&4K-=ccsP2zwhWd&?h@?=p375px-P1KfoAO?g-N23j|8WBPl8v8ca))8{)nXC=>F=1TaU-};2_<GX`?AFO;2h<Sid_#t`jqd&qY`xyKfzrzpV"
    "e^ciM+7nZr`fZ;d;Ftak-$Uv@!v7Gg<G^$F>o0Ua08RE4__Zl-*q+{SyjjEXYd&}lcme*m98dlMuOrVIw!L?7hu?VGc}M(v>aWB8OD^dj&~$A2"
    "NIyRkvlaUR{1)E^>^AVf@VCVNOU`$!%Q`+c@95`s+Fl3#1eg5`zJ|}`xW;Gd3o(lQ%3N=y-LGJ2|1tNU@x2Fsg=?+8v0ke4U8vP$zu|uc-%9Kb"
    "&vAPf$LJlz>_*$c{`NoWzeM{+oZ62RYWpY~0RBSX)JGq2P74f;i2aZ8y`qip&=eyaNSuog#2*Cy%6tZg+BpmfwfH*N2Uq#RJO`tHp}mWYF^qk#"
    "w8(JbQ1-jRQFt~;I6BYz2*>1^9$`QHJNj{#&t@p?s$XHIgwy}0^z}M8l$eKbr$-L8K9wlc^}&UskXKl_gTPV2;rOG1pODk#jzX^QLoI*8e&Ty@"
    "6m)Uv(ZJED`#m-~?a0Oe$DrLXV*L31_@c9(e%3vR_&}^590M#(?<&R&weKtHd{ErI%NQ%v`lQDSjnHDF$1x=?TsR&)7ToFa@g*=NAv_K|J~k0P"
    "*~F$KK~L<_lA<RwCAldn&{Co&MN0`z22W*5YU;?QF(s`j=}buvPDWgE{OQnB!BaD?rJT3MfeU9aHY4~D+~G{2mS+yN*l8I(ddAQQEemy}XGPQb"
    "V>ar_W(Vg8wfqd{SvkNtiIGoQPH-0HUHP*xzj0_M3vK-Xc3NWMvM{IOx#+k0kR2|Z+t?pz`$zQbw4WQCnKrWG{{bx*ZHVVFB`-Ph;uFpXmX;r$"
    "m)v=X$%9Y2k7w%6V)aa2flzB>gA+4vE+!{)RuG?JV)NXca2%ey6OPZbcEYl%<8tO^+zEIFPri6OcULIXY6-y!d48`D?Ir>jh8Lm)u@C*8XYej!"
    "lY^7<+}%am3G(DA#6G$R{d40h!u%<wDDBA>0p|v5UW<X{FHRlhER4_T#qcF#o6)+KFr_3o7u?~W;6D)~Tna9KX>w&@&C8(6mIaq2E(>)_Qok%b"
    "7q*-yHWhhG^BGTtzcexB!O|*_s|<QM@|A@P|BPRKtVo?Q=oP{F;rW=$pV2CUrB%XKHl@n{)AF+xMVM>FRK;Hztq5yS9G~=Rq4u3`_a3@<byI4f"
    "SI5>2wcjUd!sV|OYPoQ2u(V&mPSg3Z>ehkFU)Pj+p;oI8c3MsJ2BtJLr4d%Vu_;a9!cD1DpSWgd&Cr_?+sxx{j;{&0A*H#;-@=rZ^j-bY`Fksl"
    "%?~-BuSuTPq1Gq8O=yJw*HFua+lE^1aJ$e5e>>{5ga1k&6k8A67T%7&DZV{*+tSze;O6kQ#I}cbFr_2MwvLRyF~_tH=pE2IvW+)KYYy)OZi3z!"
    "-U-|V-i5Z^Ty{038(6kGS`WDJZ}1d658N}<+SK3_*o!;^921@jE}WWYgN1vttzU#I-p^V^V=a4e&LrLoD}QhFUaW5~^w#*q`<U`Oak72EeL0U3"
    "?g#&!vA1UJdV{-TTY&qMUw8mHdNW7;(c2T>j``}3zYlc=q7T5=AKV+;hrE60pZYck+y~r;JblqMp25tiA8oKlA4L2hxcoy*8Or`{m?^{IrP=1("
    "`BZ7PrPAy-M-W$*y2HUvE6u)jBz!p92)09Mqu{cm(H(a&qu~|lYX$5u+Ny%D2zUs*3Nb@ihmmZ*Eyz2P@*DaX_;6yn(DoQ&M#4LL`qlz%H1VBj"
    "a}0T^fQNwxzz4v`nlcVt2|FHLb^>@Jag{hGOa#kL!Z#6Lan^sL2T$_ERw2G8ZB#+;3GPX|;~Dn=wo}({rwwLXnrzAxw8>cYc`AG?{=uGlQ}9o~"
    "jzynJ`_AX^6mm^7Wx6RdOqprQEbTAMf7s17b`D(r+4!Z+MW2n89zT-Jktk9`F6D7NCU!c$c{=YjTI@(R=X_HZU>AaA7ZJMvtN6v#okxuGD|RtF"
    "P9)p6xRGpGK;2pRVuI&-V&;-(F5?tl0$ys$GO)DejDI?FxB@J@(xb2RXsggyQhya?Ir<!OF2$|}F9*-2?iy3pg4g0-#@x*TFNCjSUKXOS2g_~%"
    "Zy-+i4^uYM_f24Fn@!n*rnR2NHuDFu@gmtW4S#}2)+cQfand%EBVi<4Hlc51Jkw}rBXL{do6*(~Cv6*=Vz#60AZ8=}9pLS7#Uzeox1Yt#%}%zP"
    "UAjgE-$~qJaFR%t?<7WCc8|`PBU!r_ybpahC26FHc=^Q@yI<e04L(3!)j5E^mm<IFNYj62itnON>ia?ZEqn;Ri1j?=i8+L}3%(n>54?}I)rZ4y"
    "`Hx`NfsewE5_b@L%#-6dV>kxi2R;rLJ^??;=Skc7DYjAZ(`@t0*~ZU+*MQgJKk4~wo@KlKlWp4Jb#QG9=g6UL;XInQjSFZO8K>&}#W=+;F;4Nz"
    "j6wVgV>w3u&(fEZaE;|Ed^O{`3O)nZxURv~x9jwKJ^8MC#&VIqoukeg#&M3ZT!6c={6+u&Vhl&Im+Ajy#&8UKgYo=L|4)K%!qxX%=(pjg!MEV*"
    "*B!=l27DTO7krmGPQQ(Ii}p^^<~_!Lleutnd=vd1^WyMDxbS_r@;{&r*@xgeV5dDoe@s7wpU|IM=uf~;;kT*x6s$bY&>n%GVjqK_)BnH0FW@ie"
    "^F8oAkNy&$+J8m8*Z7{Jy#_zQD*qd}+I|an_%Z$Z$CP*A_r$yfzeRrse}?}RdH*%#1KJ1lH^lx6eg~HJ5iIQ!{2klxXSN+}zhBTUfY0N<L(CVr"
    "V!pyJpgkl`+J9(@`R36cqJM)+|1Qk(uW0`eCoNK#)f5wnxB#%Uhs0}sd|?*<M?D{PWdrd=0!ve#PaZ9Z7!~1n*g$X~@xsCAk<fy{!EpIP!tCe&"
    "BHNJoMXVoRDA;M2*k=e|W}gujX7>@7(ZleChuQtc74Q{eg(Kq&CAZp-5@z{*w(F>1*(l&pupb)+{+_&H=--2*h1p#CJP1dHzlKYXPMp)C5Ep|y"
    ";xSE$1&@YLdTg-MViFSv9D|rRVA;6%KCqp?!oK$44}2az(m(m)g<1XyEjH~cXLNjV(8c57lOBsX52t^zz_Ri2B>+oHh>ZzO0FMig2~GfyOM3~h"
    "acMh|DT&$Uk{Fv5EG-FGS~75Q>IkO@vs_sIlwjFZ;M8F@PB=}NJ?GOoVJglkbuO7U%pS|-OBZJM2jc0&>}UD{_&az8K6~OB$Ss~R%(f?<3I2(5"
    "n#^JLJWS^<S;DM#0(_j~XVx&QX|A)e{by&slt*))!?PASSP%JgqWxe>E>m)w@+0^M<|7Yz<jadDe?H>#n^J%=WP}SBBu@DXnNrx4B4Kt8HK&`I"
    "+oH^`Y+A5vI_9@nn4OnT%yas%h`BA!d=_U;-P{%<{*2zaGx)ULuQT?iFxzG+u(Z;qltC+NN;$NW#2)uqpZE!%<!Knl3GzxSO%7>g$#F{mrHxPe"
    "DX_HD#GRs#W$9-L`cRfW7Ns9$;A*2hyfj(`;-vkIRvs*^qA8WoDq>61PDOA<cqK|@;-pnUtH2r+C3gkdstPYpy{h0UaMi6wuIi@LfY*deF9ENH"
    "R*N`kwZYPUf!8tRtk1@3o&WUNSZU{cHdfkspN*Av!IZjTRujHxO1&^^|1zaMZI>XY>)%=O)g)&f`f`qZb;2Ursg17zeU(-hE?f^R?E>xBr4RM-"
    "t1k`1ELUlSF0HXgYk=MuF1-o7A#>T3`K<x2MjxA@sgKRk$`PY=YXMeFOLz_HwFEbZt8Od!FZ8PwSp8~^)*8J5eQbkYeg4%mj<&?M0XM?mh8WFH"
    "JH~hk?6fB6m*Mia53^X>6}a=ar_NQwJA_&P6|j6A!z_0GP9D8eSVUZB^2l}p%XS5KWeg5?fp?)!d-8Sh;BIi0?!<QkOY1>gNAPcOm7c`@2JXb?"
    "wHKdZeO`N`>GRqLtunYO+rjT>+7|kHwvB#hEx|3=7W$)UTNr?*H6MtkbsdD(7VOq~Fq+0W1WjWd>KXe`G>vJPXN<$quJdmARcuGrZUl2AE`0=e"
    "B=zN!HVQlnpKt-<^YgCw2sGi*)GGuo$UEeP;iJi=7-?hBihv9A4*3|gzj;qw?~LCtWo($$o|`hx;F~^MgyolSe3-4HG9k>qOD_8p@0(8yv+t3M"
    "PYSc|k(UCO;azj#vb<}q_(@?AF(JHT9>VYP3QtCtKb+sSl{O{JTIuTJSo*0xP6&(W<3#!=|M;+oaZC-1@J}Jn1hBMe#JJcg_@|+brQPY^>G*_a"
    "z~y(p9jy1?XR=0G7p=ogu-@mN6=v6G7QUjykED*Y+0;?Y9JJ!pDaO0^bJ2=}<&&KUmYollT>xH4TQg~AA$Sg4Z7qV&qTV9#V&-TX<6Z)mz7$`1"
    "`lCM1qfgQ_H_O88{LDiWUPfOl5EIV2hhmpe77#ZNJfH1iIex9%3N-a&CE9Z0m*HPd%qsX4VpoBe!lyD%tNA=@ZuGw3Lgq&A2+n41^xohc+R^X)"
    "E}|X%&g}wn>vv{X(58NWb~)|nw`W(;u6{FhC2OL03P+N=CHY(M-r+*pZ$TfD@&2OPP0nu_3#a7wix<(al;8~f9`OSDm;qdX-{xITzsiP0^t}N6"
    "FT?NUs-H#qo!6zDQ|ml=4Mlh@cAW>Whi?E&`vYE#<4HP>DZSwpIEM7*n6eRGnd8Yua9?;8jv;+Hrfh<@<an|PJOJK|<H-PyDTClTrfi0{<#@6g"
    "JOti`W5^JWDO=#(IG$_)4~O?;Oz9b?#<UepW7>wc5iD&x@x6%M4&Dau&A7KwZwL5y@J{$n`0wN>PG05Mg|-bWZ8tI7(RPFPz+KM0;Jx^qz7K65"
    "`d;+?Xv%khHg<t`6MGPCA9xS`48$LT@4|n`6Mq<OKX@Pb2>bxsS_bMJMLP&SMBFj7<HR4pe;j-qF5e08LF%0VpMcAE5`37xoCKfJcQv@|8Sq)+"
    "PokX#|Ecc^#GVKLNgHSA&oS^(>YYJ52Ugt+aOJoNclj<5cLCoSK2LwK{pj;_$)oK=zXb2g=j;-({lU^MgQZ=8_viC>1w0TufY0Amv}@=C(XN3v"
    "!w2!Xyo#pJ<#n{{=)yPPL+I}j#&8MjwEgI(;Fsv{-{31?r=3E-377vC{0jZO1-=Tt2EGlyO5bi{?|ATC_;to`mwugM+c-tLr?EF#)4$n9oPHjz"
    "_U;jP6MP<f(X(ybXB$vI9#BvHc<9mYp)2kY+oAS_kD2Eu^mz!{6OaBF-xlyt_Lq;*wEujHHViD^Gw^WgKW9!}(C3Tv>jC%yJ~yUE^!EY$1^6NS"
    "r75q#cj0$v=Ox-h>fA<q=$V_B)K!kx;McS({09DtoNuY~65lJdHy-UD>bwQNVJ_Y=2k-FRz&`ijcf>x03%{p7ugUk`gCD_#|Al`5|HJ%$B;QAJ"
    "J|*U($Nvw$kNCttaqQQ2@)<7t1upzm_aDHr-@vlpg<HIu_1Ae?D}J-VokO+ZJW6&o=X7nsZTO9bNa0q~*aAE`pOIJC7jC)69T;w7gTn1to-rnI"
    "=MVP81foj|Kv%vXa!L!KUB9uRU}<4sSwC3*ugpWZ!I8-;90jft75#g3=Z}hC<6g~tv}YdL@tYLU!mXy?p@<$Hp+!QM77bl7`ppVyx%mGG;UD;K"
    "2;toPH$-%D#GvhHU}^Hj43E%!#KeL}!ygN*d@-r_BmXxMJKWlQ;C%egLTqAUlS5jZaLZNVpvN^Oo+<Gu!U;@CXi6e*J^n*Lv5oi-g}CIbPTuPL"
    "|AKHe{(m8HxV8E}h9u~TX}bZMxco`OEw9giGbE+mxb#a{HYwXzGPXI{<lq!wr=>(sWlCzaG^V6Q3#5+X(}4rQ>ES8B$+4+Cc~YS%cLwx~U}>4)"
    "&YzN)OmO)!o00_{OiTb;O7yJYEZ}T#jUzkxWOIOXYFmWo0B5GZnLK^VO#Za+RK#b7t6na6W^fj4R&WgF%g1(_1}!Ey7XBb&(!gWTZW>~9!(+02"
    "<o4)s@Wo-AY1wXaz!Nj(9JG_pvyN$4qa<uQKZ1XxP9A-J*v|8^ttB8fKALbo>Lf)I&rf~D7l0S!bCVyvAXr)<_DLyO!$RPc=vw!}VEKx`9WF$@"
    "qS&n9B5>Ja)G1CLhrfpxp+Cha`SBOS7G~XlWSxJ6=LF|N&&NDu1!qOiOP^fd@_5=TKpQ3KPXWsJ9z6;?FLhmx{N#zldb@Q`Lf>=@Eotmerj#<J"
    "bhzchW#Er=&&b$^#y&BnoJT8<ULoA_NBAp%AH!AesVP5)TTQkcxT3L@;L<C4a3v3~Ox{XhX;n<AidGF?iMrLn)$s|}(6Q9C`9Qznse3Kq7T3fl"
    "T+7(n@LJfK;9u~`)&VPD-Ee!YRIzo@o}=r!pKLv_V(JrD8|<`t;SsSjxMnEa0Inje>uUAU>(Q6`<XghEwrRvJ;W}JH;_DON5ZuU=7pAYTeAbF<"
    "ZnU=29x_*rnFskBdtw?9C)@<y2;7)bi@MU9qBVt=2iHPxhE^8b6y6+OmhGT9xH7l`{#w)#ZUJu&mevy7oVqPN{#L}dVvU7co6-jVuW*Okz+1wl"
    "w*|Mv-wM4d?YV8Ws%QIciBEbvw5nkF+Jl|HExP*Hf%Vjy7v?&f)?EL4wU~9+e<?L!{q=uW@^@q#P~F1(FVj-$6{c=+{y$6cKk+|V%2AU4&2ssQ"
    "6Vr)4Y0RA&|F7U*>9@2l#AsYy8IwvkVzjU5&gZy0pJCyDjNZf8*FIZ>-}r3#je6343y;uxqW47aL7txAw_vAr_q5*=e=l_5-r<%DzlS^AC*1Pi"
    "P3cR&`(gW2s*|f9an-Q{sM8DH4?Mu*A4p7JaCKt(k-HbRJ9rTFWCw!>Q+EJ;9Yky&e7&)Qz|x1HslB0WhqA-K!&u8|<Q_`waQI;G2)OJ>4;}>{"
    "LY#{qg?~7{QPdem8{(s>t1<?^w6SPo;iJeg4m^fD1Bn?={5be1v@z%t;A4rI0G`MkY5o88SuXqzENv2TP8&iU>67tIMi-s}cm8qsq)$bgiY`12"
    "K7}z&XFb&S8EESJOtcB$@#L6=rW~`;lyeT6&J*T_+wa@LI$sdick6k4-;|vXo=+Y3{d57}QH2-67w}y*4E&Yvtc&<=>qlP%UIY&%$6~nb67bS+"
    "`<-9c0HpoLwSgt%UqI|qe5$()Z8`c9a;#u{%ka6FmBh)e0I#5q!>g#f8Z2#%DQitxXUcl&F9)xIucVHP-+;CO-TD6@?<(eBZEYk@^?v66^R$28"
    "1Q+fIZ^&_@Bm4h~{I{Nbo$&p_e!C0%?9K4DXr0)Hcf;3~eR((b<y%bIN*f*E9a*~&&fBBHg}0fq9c?>$RMvMP+7{xrVz;3G!vFZ`dw6C34{#G$"
    "c1O7VUqo@?+Wb#qLi8PccW=o59qRjYUH&&Q9ylJ~`)gA#9wnjYyZ;WpyQs~baFt!?2|eF+cB1cKJUgkk726T51n2v^;04fjdgh@7co+VHXxo^>"
    "DDbGvSqIi{H*47$ya&DqE`2XnYrM~t{owWR&BW{>Za>_`>?h9U?S$O|?#Ab0GuzJrkG3BD0K6OZ4zlhC;fG8)j6H%q3O-ESA^Nq&)BawMz8`!D"
    "yo?-&!29XXa`19=<v&In2iab?Q}-}^I7-Z6{70!P?YO7zas0=LarhW~J@er9B?s7_OlR)ev%jCtK7S@$`}`B|3GDArfM>(UvA>_~+2@zy``}61"
    ">PqgDVC6VP-V@|GMVlvymG3l~d}ln`N%XVm&VQPiKk-RF2S0^9gHQN8Trn5WF0yZ2Mc+>{S0|Z2hd09iV&AHL=q2i}Vqbd+ypgyK*gvRqneWV+"
    "vx^)D=aJ(I{0ean%Xby+3&+fBaOb~7%r!I@e+_&cE_}n3zv;(KQ*ObplSh5M4R`ns^{!LzGWZ7k65Qp#NzU7zdUw!oux=Zf*Sn_NGvz*ZBmR5X"
    "`>fX;@Oktztl?>oc7d1+Xn%swp+BHK;fLS{^z#AwZF~=C^R}mNkLcfHu<P$5*7+{Jd*Fxo?qXfNhr~Z*jvc-YpGBWf@i}{frqA6|k9H3IDO~z9"
    "U1MNfU+DWcTw{5~8pysT_9pfgx>tKa-Phn}v~!2HpW=H$-8<mdaA7?Uo;fVyneo2^?Q`RLHarW@hwIt!tUMq7CfxGKJP$4&ndiZC@Jx7ics!l~"
    "&(1T|`FIXo&wjtvceQZ)oOfR0^nAFqd_4dCF5JfD;u-Mw;r2Q3e|0a$l#k&Se}b$3pTq4KWWQ*x^j}lqmdpPi`e%y#ikEgP&~lCYEAg`b5t|h*"
    "|2Oon=-<HKMYj4k=II;$NRh2iJiyp{rk%T{_zb=uXu0|j7}@qiHprCQ1_wvBT>cRBK#Kf|mv$%6a$)5b_Zu8aoglD$vH{>QV;=<Ceh5Ddv|M$="
    "BS*yg=(lWG<cRpl)CngplzKk6a1?k{>iW>4di3wf6%`wX77Z>O-NPRR+IC|Y{5a6^m<B%yv^<u<PXjHFMto%I$AHVmq`qt{>PII=v9XDX!P*A1"
    "7P29%L!8KVzNE#)DmEUzVEiGGBkK8ClX&1bY$I{0D;uBq_{0Tc!>N;ic@$5`+=(Y*zM_Jo!xIx551as=fcjCeNvNBI`ccV|lzB+Xyu`r9VvdB9"
    "!Bvv82C~lrBXA0MGGY{)5?wqM?Wyh5;8e659W4#*NlQz+uKkqcNe7mep8P4%(}UB(lY!I2GmtwqI1M}vacV0g@#2}l8ENNvpdDjogI@$%p2gso"
    "ftD*KGjXz6h)a(ye^&I&<jw}phA%ViX2YKyJsWxsa1MOJIoZavt^L5Z6&D;2o{Q~6JU82i_>XKK3BXC<c~~p)ysVXYKITt6Kl7LxoCaQi`4cb5"
    "{D~K03>m>W;Ds5>|Hj6?Rr}RQj7{Sz64`S3i=vC`cvS>lwkUcr>d0RlU0lbsV(7BP(MwQA{u1coIpH}t?v+3jE=j$gh!>Vt3S0`G!}6(K>B#o@"
    "sN-ZAu(YyZY30Du%7dj<06R_m=g9V$DgHBaQ;}_;BHMx69&)h_<YGHWjIG2rP>JopZ4Y_a2J)~SB*Nxn8<4HcHc*-Ez-<o&*aix)9i+upVH>Ez"
    "cHp*$!fXSwRoNzrG6s#Q8e^!4UJWc;oiWt_SEJ;jPIY|ZH5s#TEykQ1{3E;uaW1}=CngVZwV8`N=(WMJzu=Rt1FlP-ih}FGi^H8>pZ4ovtD!qh"
    "{s!=d_>`j&zPfC84bdColinEqe_fq<cum(D#vLN5I@{P%w^eGW7S;CBDyp<DT17|IpmjBdAclk>VxCh|%wrHUHOCk;iHadAG}I7+sG;Werslie"
    "XZ`lge(oRZ`QG>azV)qduf22j+UJ~{)qrdA2e51iz7XPF+!o%3alc1v2XBj&zrAT4&^iz!9BNuev=GMD-$Dpui+953>YeG^nY?YWVdM$J7Xoe%"
    "4`V#VbTO?fJPaPnSYh<-h91V>R3~a^&AHb+cjp{8=a`yv%<b?s=lFt&3+LPi<L`*x5nnJig188-lNQ9cqyCQY4#an){s?$iS~z+S^2p!Qv`91^"
    "UoT?2fn6;Ey%WALaBp~T;<};tL5ni2FPdyLxF2Ii5Ze>p3tt4W{qgm~*PHl$;AnU!#)@W~e&{{0(d5y&iy~fl0R3bKf}_CE#0<he7+rV}d;oJ<"
    "lfU1VyvEgJUTeW4d5x<@Or%F2f=_lRcqp%f!ozqStPTDEu9)HI!|~NdABGmmcs<A;$vg~&_hgQTf=8G(5<UvsA3Op+lKex_hM`3h*B^ZpS`4q("
    "s{2P?x9iX^20aE}9s0)LAB`S^J_bAnpNmIuZbrl1b2Wk*2BQz;+>J)lI%_QJGp(V<p}h@$lX}OaWpfXGz;kFU*T@9&3aj3U^cxM9HUX|UeMe)G"
    "-+oVHGF<Q5O!3>C$~`mCevYKio~HWkXGG!&LH0AAsl>=9J<;f!f~+o^0G2-yoWOoc>c1@r-T0^ZEf?MsWU;iQAj^eQgDjtJ@C?6=)%ddlEf<~*"
    "mKJB)OuyA;(PuW=Ebtul@!MG0nc%r_`Q!W+OPi-YVA(iuJp6xtd^0$<sf;-fZ6;V+JbX5N=7Z;J4;8=7t>0W;h!&5oaby>QWfyty0^+4D_UQWE"
    "Woi1I<;C<_LY*_HYY8|WuKJe3RoisV%`{?{(SIIz39-x3)b}T}74X>{>k1EEiEjmbDcUOVeDF%fna;S&;Tmf-Jf1OEgV(^9l4A{cG3U!YZ}Z*r"
    "YT8=(TKHn{D)e=5>AJSlxxTfRS1S8<sikt=sz&YKHJuu@H`g+1)LvN2sWAafHLgeNPp;|o>rdZ7?D3_(!`OFgIW=w|hicr2rkXdQX&<sVd}iC5"
    "J<Ejqut%A26#JCT;XT~Ve*0Q+9-P5@g2K|a`0e|Eb9j$1(Qn^#)O&zi{Z>=V9o{dzMPKFU%YIqv8_m90!tVZ9!m``^7Rzn{Z};2$?l_5_v9_ZR"
    "XHPQC&q($k(>#x2|FPA~{V4Ey_)pB`dggN@d=+!Kk@?)=xBHA~-!b)zVJ|c3<Jg02r{C^5CaxMcGe5ih_O)1ZyW4MhL*`~TSjRh+eY<8c57V%-"
    "Jo|s`@ms91gk!<6?01$xtufTLllm09jlRNr;qoVuOYzBQ3E&;XZXrGiz6XC2@%!Kj%;i20-T;^V*@O4P)l$$mqHkdS51<`H--vb)tn1+r*M#h0"
    "a4Oi<j-dZy+EFywH1IKe!pHIb!u9nl<H)9yTlNI~WKYs>EB-^or+Tzwp0SRT|2M`uPR?V*o<KWB?%&{P9E<Xt0;l0mBbV@L_!;8T(9U@DBlv{R"
    "!ZYZvG0)+Xb{_0%r_oOnpTTvpoogkD<Jrq~k&d>H+{w((c4E@udpY)WVot)7IsYl1>*XZ*Qt)MfGw|)F-VCmn1MqX;Ouf&|v7N(S;P@_}xiM$a"
    "_mk@!>$|i-yT%&_ufm#c9P7G^I){Na?vl=7pygxnNteAuT$bh`(8kGL)?8pu1m@u1;aB{YUnNHtV`QN#$2G94T_^qzY8VT?1iwM7_)Wj<pT#l#"
    ";fcRN%q{ph@C}duHhpiCOZW~sZ)0zQ@8T1_hrPjk-ty%C6a6px+(x^Heh;7Y|IkM{vWXM_n>g|N#EU;*oviipLtewhA7SNx{C}GG6TNS!_X{1X"
    "$v(vY6#ImF#<PZxW$muD{X~4yeU9a$@r#efpH2PQ9K)a3+>WhZ_CCjw$KU|!$!lyNI0*e2Y>-FK=h)aFtn_E$iqG#@F6=kW0W0?ef6iD1&<dgl"
    "q7_8X2Y1IRgeF_qgM%2)VQh_61mCl0MZks0slG*tDZ*T4Gk?!HcD}NCetO=qSoS$^G3KziV_R<e6h{|-!Lf1DO2CVgqd4)>|6$sTroBX*a7p;f"
    "rj>H+*s7%z{l$IwT)i~D(w=c%B!6*i32<qA#mV909F&F^pq1i$6a*{gCHfYk#-h~u3cL{h(#&^ZZ~>1`+5+~J(Q`>r_JI+8p8a9m=am;c&nzW)"
    "ZYjY&Fv9MBFv7Cy{5kk#_{;3~B3zdJUWCiAmy59WZYkriXN+Tcg?u?&F{juQ;WW0aWA{XmUe2-F8H39^R+Il5_E3<&tdrC4TlPv24)*Mo5KL?^"
    "KH*m#>vM5SV$Yf}Dj1#-XxnR!9shO5`p#>QHq$CP7GE%}lED`PZIhnKJt9l@pFnFXJ2qCjv=batIgU%?l=qBP!O5xRHR=(51Fo1V#Oc0t#dB|Z"
    ")3Ia9R(5j6uS5-Rq03*9T<1BCiX6+^#{LsuRdm;16}=i-Wwf`^%QL6tsP!GRchJjo9Pi+-0<XZBRmh{*R_s;ru4DJ0Xa#P|o)n6C*U8b_uqQ=z"
    "u(ayLyb2CyUxxSKuHKqGELziFF*>Fi)TMfB60dq|p}h~ULR<~7V&5aa7F_YQ;cw8lHn;{{eXp?IaMuo3SU<>qz`2us3w#}2{%V|$O8BdBj;@i*"
    "%~^*Wb%_)HkiOM8pH->rBQ(X`WestMwZL__^3)?n{r*MY55ZN*^C7wF!QGs7oSeGqQcpPN;&skfeJ6+OHKYRmGH9CP2F$zWxFPdi8(fPy{uoX5"
    "eS)SM8+mH}6iqcYMym(@i2KrA)-k#-)!{grP``Ln`qZVyO}uAtgtbB<>s;X@+{-uf-1M1a*UXz(4}b31*aP^qPX5BNzD#n&dis7zjQZuFue2{b"
    "eLttaYWs}(>QifV=CVHX*$`fn`TL4F{0d)f=JI3avk|-obJ>XbYz)_Yehsh3d=_I4Wt%XEO_;~J*sqCKUCpSq8TAW)V_I{@Zh)^oHGYexnu9%B"
    "GxT71LyjYuSmkPg)&l)w#%Y1SCG*@0`yKc@e65)8@9?)|EhzlGUVqU3jV|5>>-qzT`N8AYc?==9Y+J@?N34t6!`qY3#ckjr#C}eWcJTI$*9O~x"
    "u|x4Gt|PwoTz8)_r=8#~ZpJuY!b7P4OK>o`LYddj@aCM?&e$+;7jRc>7j*G%rgdk|{H$Zcncvpn0Jx4R!ZXJXeIkf+^&a@b!2!%wDDx0Xz3s7`"
    "nU~It;o=B*S88;qy(@WpvJT9TeTB7NcYF?UT|Irn$=d~AII;OXYx$zA&)vC;;CgS%xoHLtK@Ww0%ee`~w&3_$aBh?@lE2NSthXci+m-EwuMy|z"
    "6J7(t&>C~TJ|(V~M+@`Bena10_!=`-6P^ts8NUf@^I|+FlpwAcwuEP`U6S>7FZy@K7G?fi-V<9AUl=vG*IF-PU%{{Zx%J&O^L@;MruEi3-Di0p"
    "JtO!mk21Kgt|gz<qQKF{rsOv7eVEqIvAn-yvFrfT2AVbqtQ>>UH0}_`jwRb0EZc`VWTU8KD0!7<7~@8x4P)%VjOC6wl=vuo8h^NBzwfEv03KoR"
    "NYh4PN8pbkM)*fPXPY+0w6Ug*1Iv!5Z!9s2ouKD4v`MB-Myt#BODEB93Vo+A?kH@Gr-r}yZt7^pc54{V_!Aj7mT@LB)>OF0(wI}h(;WMI$J33S"
    "VcJa7W|=k{8;7Pi#mq5nF8VyMw0N+z`FgHHTWH!MG=0{%7)|-=@LS8X8C&BmVeB~aEdkG<k7`+pFP?Fhf)~Lx)?&EE(&wCu89zVQRuN+haBb!1"
    "x)RT4+B00w!pn?ZZrV?#tpLlv94>tb*KQH=4e{jcP2MQ3;e7OsBF{>4YMfQ3tv2nk`Mh<Fv1{RL@QVio*f_<=t|Mk0ac=xd`XrdP-n0#-ZG;PN"
    "0!w?J-@%r)nQL~7)_K_VoP$_=Tj{HK_1gyChR@BNNZ&;AZo$TpCysL-i=6<T$+bCwYfgVBlZcs#J`>+0><9c__iV2JiCph9z*D(?CUf0Q<?mp-"
    "u{-Fq)3jai8C-`G={LjEcN+O-bA76>^6aMXZgTCwzul964`b{#EeS514A15}=E=nGBW53QZhST|Kbw|I-`Dn89OSe7K_06;G<HANntUl-x8kxX"
    "T*Hc2e>cy5a>*Vb{s8g92aSD{$6jO74wC1o(R=}R+`K-^A5u$R>RCo#_xcuo3>RKazGdXRoy*qb)+m18;DQ0RzWW^G&)`Dn@(Um0cn(pkaA9=$"
    "i+~G*i^647=%;#$1=#vhm=ooBju^!XKM$8Z$auxT(sW<C6JYOEci{cFFNyc#J|!$IPk{Z~UIkvoYk>a75A%1P%DpU#*ODXP!|;{hHM~wJ&tdQ{"
    "j5UZHsf@22N6B*(-OYJ~ys7jbguNSJbM44$<MM!a!)1?<<0yGjv1#Bv#3)vHFI+Z_SdHb+YsVA57hw54xbp0T3-8Knc`D=V^5A5HlgKSAUou={"
    "UNG0%F+HdItUV4^6RwD@<g@r!u(Wi?a^Vwj;Y@NWcOGKJpXRc0ZoJl0>8w#sdh%8F*)fFQ@L4Wg#b<dHxZ)?lg(v$gPbc4G4?djRa^VBHEmxgS"
    "sPzf83d^e2<J7D=-Fo{n?s=o<_Sqb=k8@f4n4H1`SQGAN-KI68aDUcr!UM3XsW0oeleB@<I*>J;a4GiG_|38HW%k}E&AuDbPT`X-d>SrW`q>;@"
    "mVUzJ*n8s)Seo#={0~tz{>Mn#OXMxd-W{jVgwHa58L;cmV9YY?M{$<>WrmaE|B;w6j4kZOonrl0jT)3=1AeU|t5f58;?H{4tY^qQhMZgA8Tdz$"
    "cLVqHv#c97FwQ1;dG^-W1a{ZZ8ha#b*y^mIYqQse)~@GRzm5k_!H)2(g~j!MS-Ov&XU(hoYbN(r-BT~1DfUnPkLx0QEd4HmGvVs{H~-JIha8#Y"
    "k#>RHG1Q@)T7$=cljy&Pd-&gI_xb;@WbWC@r93tHf3tI7S$)S|b?N){HP9}4bbZ%eKGk&z-z9Vx>pS@Fck+d$HHKf}m>Pr6!!Kf+@csR!e0M*S"
    "d1&gvs$X1dYJFF50c&jGMXa$uVSTU9MEA005#GmIW(waclrM{Q(Gu43m%+cYev<DB{dR-ZU;HY4ma^X0cV?DSi|_*SWsx(ByxXx?$f?+?<he?p"
    "x%eOO+3q7g%e_M1N8rnF<-P`Xwa4^(!e_p}6Y~T-neX;!%w2r9M|d~yqh6&R;mg>EVA*SorO%F^!gDc(>wn7l*B$%Y+4{}wKOD<lyo%q=UITaW"
    "4aaiXn_$^n;7a@+_jUMY^4<cw@o{Lkc`lUJfd31ZwwAHh@LS#M;OqF^&KuMqd=vWs{D9x^6qdbB{<-9S$nTCcfN!Pl>pYumrRGHVb!txp$H8y$"
    "d>cpptvu&c;<=|5`v}Ezj5@aYJdX-5<ax9{zlpXGJdeCLJzRDE7k7}wVE"
)
_JERRY = []


def _jerry_mesh():
    if not _JERRY:
        import base64
        import zlib
        import struct
        from array import array
        blob = zlib.decompress(base64.b85decode("".join(JERRY_MESH)))
        nv, nf = struct.unpack('<II', blob[:8])
        fv = array('f')
        fv.frombytes(blob[8:8 + nv * 12])
        ft = array('I')
        ft.frombytes(blob[8 + nv * 12:8 + nv * 12 + nf * 12])
        verts = [(fv[3 * i], fv[3 * i + 1], fv[3 * i + 2]) for i in range(nv)]
        tris = [(ft[3 * i], ft[3 * i + 1], ft[3 * i + 2]) for i in range(nf)]
        _JERRY.append((verts, tris))
    return _JERRY[0]


def jerry_can(v, water=False):
    """The 20 litre jerry can, as the real one: rounded pressed halves with the seam between them, the X and the
    square pressed into each side, three handles over the dip in the top and the spout on the sloping corner
    (WATER on the sides of the water can)."""
    paint = 'watercan' if water else 'jerry'
    verts, tris = _jerry_mesh()
    sol = Solid(paint)
    sol.faces = [([verts[a], verts[b], verts[c]], paint) for a, b, c in tris]
    out = [sol.fix()]
    if water:
        for sy in (-1, 1):
            en = (0.0, float(sy), 0.0)
            eu = (-1.0, 0.0, 0.0) if sy > 0 else (1.0, 0.0, 0.0)
            out += text_strokes("WATER", 13.0, (0.0, sy * 76.0, 194.0), eu, Z, en, 2.5, 'white')
    return [("water jerry can" if water else "jerry can (20 litre)", out)]


def yard_jerrycan(v):
    return jerry_can(v, water=False)


def yard_watercan(v):
    return jerry_can(v, water=True)


# ------------------------------------------------------------------ oil cans
def yard_oilcan(v):
    """An engine driver's oil feeder: a wide rolled base, a cone body with a seam, a thick tapering spout
    soldered into the shoulder, a filler cap and a strap handle fixed to the body at both ends."""
    st = [(0.0, 0.0), (0.0, 84.0), (3.0, 88.0), (10.0, 90.0), (16.0, 88.0), (22.0, 86.0), (30.0, 80.0), (140.0, 30.0),
          (148.0, 28.0), (148.0, 0.0)]
    out = [revolve(st, axis=Z, n=40, paint='oilcan')]
    out.append(revolve([(0.0, 24.0), (14.0, 24.0), (14.0, 26.0), (24.0, 26.0), (24.0, 18.0), (30.0, 18.0), (30.0, 0.0)],
                       axis_from=(0.0, 0.0, 146.0), axis=Z, n=20, paint='brass'))
    # the spout: soldered into the shoulder, tapering, thick enough to print
    a = math.radians(32)
    sb = (24.0, 0.0, 128.0)
    d = (math.cos(a), 0.0, math.sin(a))
    L = 300.0
    r0, r1 = max(12.0, _minr(v) + 2.0), max(5.0, _minr(v))
    out.append(sweep([v_sub(sb, v_mul(d, 15.0)), v_add(sb, v_mul(d, 30.0)), v_add(sb, v_mul(d, L))],
                     [r0 + 4.0, r0, r1], n=14, paint='brass', up0=Z))
    out.append(revolve([(0.0, r0 + 6.0), (16.0, r0 + 6.0), (20.0, r0 + 3.0), (20.0, 0.0)], axis_from=sb, axis=d, n=14,
                       paint='brass'))
    # the handle: a flat strap bent round, fixed on the shoulder and low on the body
    hr = max(6.0, _minr(v))
    hp = [(-40.0, 0.0, 116.0), (-95.0, 0.0, 138.0), (-140.0, 0.0, 110.0), (-140.0, 0.0, 60.0), (-90.0, 0.0, 30.0),
          (-66.0, 0.0, 34.0)]
    out.append(rod(hp, hr, v, 'oilcan', bend=24.0, n=10))
    for p in (hp[0], hp[-1]):
        out.append(box_c(p, 22.0, 26.0, 22.0, paint='oilcan'))
    return [("oil feeder can", out)]


def yard_oiljug(v):
    """A garage oil jug (pourer): rolled base, body with a seam band, hinged lid with thumb piece, a spout
    rising from low down and a strap handle fixed at both ends."""
    st = [(0.0, 0.0), (0.0, 76.0), (4.0, 80.0), (12.0, 80.0), (14.0, 78.0), (100.0, 78.0), (104.0, 81.0), (110.0, 81.0),
          (114.0, 78.0), (180.0, 78.0), (198.0, 62.0), (212.0, 60.0), (212.0, 0.0)]
    out = [revolve(st, axis=Z, n=40, paint='oilcan')]
    out.append(revolve([(0.0, 64.0), (10.0, 64.0), (18.0, 40.0), (22.0, 20.0), (22.0, 0.0)], axis_from=(0.0, 0.0, 210.0),
                       axis=Z, n=28, paint='oilcan'))
    out.append(box(-80.0, -50.0, -10.0, 10.0, 214.0, 232.0, paint='oilcan'))              # thumb piece
    sr0, sr1 = max(16.0, _minr(v) + 4.0), max(8.0, _minr(v))
    sp = [(60.0, 0.0, 30.0), (110.0, 0.0, 70.0), (180.0, 0.0, 190.0), (230.0, 0.0, 250.0)]
    C, _n = make_centreline(sp, lambda i, th: 60.0)
    rr = [sr0 + (sr1 - sr0) * (C.s[k] / C.L) for k in range(len(C.pts))]
    out.append(sweep(C.pts, rr, n=16, paint='oilcan', up0=Y))
    hr = max(7.0, _minr(v))
    hp = [(-74.0, 0.0, 170.0), (-140.0, 0.0, 170.0), (-150.0, 0.0, 70.0), (-74.0, 0.0, 50.0)]
    out.append(rod(hp, hr, v, 'oilcan', bend=30.0, n=10))
    for p in (hp[0], hp[-1]):
        out.append(box_c(p, 18.0, 24.0, 26.0, paint='oilcan'))
    return [("oil jug", out)]


# ------------------------------------------------------------------ petrol pumps
def fuel_nozzle(at, d, v, paint='chrome', grip='rubber'):
    """A fuel nozzle pointing its spout along d (unit, mostly down/out): body, grip, trigger and guard.
    at is where the hose joins its tail. Returns (solids, the tail point)."""
    d = v_norm(d)
    up = perp_up(d, Z)
    side = v_cross(d, up)
    fn = frame_fn(at, d, side, up)
    out = []
    out.append(revolve([(0.0, 18.0), (20.0, 22.0), (120.0, 24.0), (150.0, 18.0), (150.0, 0.0)], axis=X, n=16, paint=paint,
                       up0=Z).mapped(fn))                                             # the body
    out.append(box(10.0, 110.0, -16.0, 16.0, -70.0, -14.0, paint=grip).mapped(fn))   # the grip
    out.append(box(30.0, 100.0, -6.0, 6.0, -60.0, -40.0, paint=paint).mapped(fn))    # the trigger
    out.append(rod([(10.0, 0.0, -76.0), (115.0, 0.0, -76.0), (130.0, 0.0, -20.0)], 5.0, v, paint, bend=15.0,
                   n=8).mapped(fn))                                                   # the guard
    out.append(sweep([(145.0, 0.0, 4.0), (230.0, 0.0, -6.0), (330.0, 0.0, -50.0)],
                     [12.0, 11.0, max(9.0, _minr(v))], n=12, paint=paint, up0=Z).mapped(fn))   # the spout
    return out, at


def hose_drape(a, b, sag, n=14):
    """Points for a hose hanging from a to b, sagging `sag` below the lower end."""
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        p = v_lerp(a, b, t)
        dip = sag * 4.0 * t * (1 - t)
        pts.append((p[0], p[1], p[2] - dip))
    return pts


def yard_petrol_old(v):
    """A 1930s petrol pump: stepped plinth, a tall fluted column with a door, the clock head with a dial on
    each face, a glass globe on top, and the hose hung from its swivel with the nozzle in a holster."""
    out = []
    out.append(box(-280.0, 280.0, -280.0, 280.0, 0.0, 120.0, paint='concrete'))
    out.append(box(-230.0, 230.0, -230.0, 230.0, 120.0, 160.0, paint='pumpred'))
    s, c = 175.0, 40.0
    col = [(-s + c, -s), (s - c, -s), (s, -s + c), (s, s - c), (s - c, s), (-s + c, s), (-s, s - c), (-s, -s + c)]
    out.append(extrude([(x * 1.15, y * 1.15) for x, y in col], 160.0, 360.0, axes='xyz', paint='pumpred'))
    out.append(extrude(col, 360.0, 1480.0, axes='xyz', paint='pumpred'))
    out.append(extrude([(x * 1.12, y * 1.12) for x, y in col], 1480.0, 1530.0, axes='xyz', paint='pumpred'))
    # fluting up the corners, and the door on the front (-y) with its hinges and handle
    for x, y in ((-s + c / 2, -s + c / 2), (s - c / 2, -s + c / 2), (s - c / 2, s - c / 2), (-s + c / 2, s - c / 2)):
        out.append(cyl((x * 1.03, y * 1.03, 380.0), (x * 1.03, y * 1.03, 1460.0), 9.0, n=8, paint='pumpred'))
    out.append(box(-120.0, 120.0, -s - 8.0, -s + 2.0, 480.0, 1300.0, paint='pumpred'))
    out.append(box(-100.0, 100.0, -s - 12.0, -s - 6.0, 500.0, 1280.0, paint='pumpred'))
    for z in (560.0, 1220.0):
        out.append(cyl((-122.0, -s - 10.0, z - 30.0), (-122.0, -s - 10.0, z + 30.0), 8.0, n=8, paint='chrome'))
    out.append(box(80.0, 92.0, -s - 26.0, -s - 10.0, 860.0, 940.0, paint='chrome'))
    for i, ch in enumerate("PETROL"):                                                # down the door, letter under letter
        out += text_strokes(ch, 80.0, (0.0, -s - 12.0, 1150.0 - i * 115.0), X, Z, (0.0, -1.0, 0.0), 3.0, 'globe')
    # the clock head: a drum on its side with a dial each side (front and back)
    zh = 1800.0
    R = 250.0
    out.append(revolve([(-120.0, 0.0), (-120.0, R - 30.0), (-110.0, R), (110.0, R), (120.0, R - 30.0), (120.0, 0.0)],
                       axis_from=(0.0, 0.0, zh), axis=Y, n=48, paint='pumpred', up0=Z))
    out.append(box(-140.0, 140.0, -100.0, 100.0, 1530.0, zh - R + 40.0, paint='pumpred'))
    for sy in (-1, 1):
        f = (0.0, float(sy), 0.0)
        face = (0.0, sy * 121.0, zh)
        out.append(sweep([v_sub(face, v_mul(f, 2.0)), v_add(face, v_mul(f, 1.0))], [R - 32.0, R - 32.0], n=48,
                         paint='dial', end_paints=('dial', 'dial'), up0=Z))
        out.append(torus(v_add(face, v_mul(f, 2.0)), f, R - 28.0, 8.0, n_big=48, n_small=8, paint='chrome'))
        for k in range(12):                                                   # the hour marks
            a = 2 * math.pi * k / 12
            p = v_add(face, (math.cos(a) * (R - 60.0), 0.0, math.sin(a) * (R - 60.0)))
            out.append(box_c(v_add(p, v_mul(f, 2.0)), 10.0 if k % 3 else 14.0, 4.0, 28.0 if k % 3 else 40.0,
                             paint='rubber').mapped(lambda q, p=p, a=a: v_add(p, rotate(v_sub(q, p), Y, -a + math.pi / 2))))
        hub = v_add(face, v_mul(f, 0.5))
        out.append(cyl(hub, v_add(hub, v_mul(f, 6.0)), 12.0, n=12, paint='rubber', up0=Z))
        out.append(box_c(v_add(hub, (40.0, sy * 3.0, 60.0)), 10.0, 4.0, 150.0, paint='rubber').mapped(
            lambda q, h=hub: v_add(h, rotate(v_sub(q, h), Y, -0.6))))
        out.append(box_c(v_add(hub, (0.0, sy * 5.0, 50.0)), 8.0, 4.0, 110.0, paint='rubber'))
    # the globe on its collar
    out.append(revolve([(zh + R - 10.0, 60.0), (zh + R + 40.0, 60.0), (zh + R + 40.0, 85.0), (zh + R + 60.0, 85.0),
                        (zh + R + 60.0, 70.0)] +
                       [(zh + R + 60.0 + 175.0 - 175.0 * math.cos(math.pi * i / 16), 175.0 * math.sin(math.pi * i / 16) + 70.0 *
                         (1 if i == 0 else 0)) for i in range(1, 16)] + [(zh + R + 60.0 + 350.0, 0.0)],
                       axis=Z, n=36, paint='globe'))
    out.append(torus((0.0, 0.0, zh + R + 60.0 + 175.0), Z, 176.0, 10.0, n_big=36, n_small=8, paint='pumpred'))
    # the hose: from its swivel on the side of the head, down in a loop, up to the nozzle in its holster
    hr = max(14.0, _minr(v))
    out.append(cyl((s - 10.0, 0.0, 1600.0), (s + 40.0, 0.0, 1600.0), 26.0, n=14, paint='chrome', up0=Z))
    out.append(cyl((s + 40.0, 0.0, 1600.0), (s + 40.0, 0.0, 1560.0), 22.0, n=14, paint='chrome'))
    # holster: a cup on a bracket on the side of the column
    hol = (s + 90.0, -60.0, 1100.0)
    out.append(box(s - 5.0, s + 70.0, -90.0, -30.0, 1040.0, 1080.0, paint='chrome'))
    out.append(revolve([(0.0, 0.0), (0.0, 30.0), (90.0, 38.0), (90.0, 0.0)], axis_from=(s + 90.0, -60.0, 1010.0), axis=Z,
                       n=14, paint='chrome'))
    noz, tail = fuel_nozzle(v_add(hol, (-60.0, 0.0, 300.0)), v_norm((0.45, 0.0, -1.0)), v)
    out += noz
    hose = [(s + 40.0, 0.0, 1560.0), (s + 80.0, 0.0, 1300.0), (s + 200.0, 30.0, 700.0), (s + 260.0, 20.0, 520.0),
            (s + 230.0, -40.0, 650.0), (s + 120.0, -60.0, 1100.0), tail]
    C, _n = make_centreline(hose, lambda i, th: 120.0)
    out.append(sweep(C.pts, [hr] * len(C.pts), n=12, paint='rubber', up0=X))
    return [("petrol pump (1930s)", out)]


def yard_petrol_new(v):
    """A modern forecourt dispenser on its island: a nozzle and hose each side, displays, keypads, grade
    buttons and the price boards, with yellow crash bollards at each end of the island."""
    out = []
    out.append(extrude([(-1000.0, -650.0), (1000.0, -650.0), (1200.0, -450.0), (1200.0, 450.0), (1000.0, 650.0),
                        (-1000.0, 650.0), (-1200.0, 450.0), (-1200.0, -450.0)], 0.0, 180.0, axes='xyz', paint='concrete'))
    for x in (-1050.0, 1050.0):
        out.append(revolve([(180.0, 70.0), (1000.0, 70.0), (1040.0, 50.0), (1040.0, 0.0)], axis_from=(x, 0.0, 0.0),
                           axis=Z, n=20, paint='bollard'))
        for z in (700.0, 900.0):
            out.append(revolve([(0.0, 71.0), (40.0, 71.0), (40.0, 0.0)], axis_from=(x, 0.0, z), axis=Z, n=20,
                               paint='rubber'))
    out.append(box(-560.0, 560.0, -260.0, 260.0, 180.0, 230.0, paint='steel'))
    out.append(box(-540.0, 540.0, -240.0, 240.0, 230.0, 1050.0, paint='chrome'))
    out.append(box(-560.0, 560.0, -260.0, 260.0, 1050.0, 1750.0, paint='pumpred'))
    out.append(box(-580.0, 580.0, -275.0, 275.0, 1750.0, 2150.0, paint='globe'))
    for sy in (-1, 1):
        yf = sy * 260.0
        lo, hi = (lambda a, b: (min(a, b), max(a, b)))(yf, yf + sy * 8.0)
        # lower panel grille lines
        for z in range(320, 1000, 60):
            out.append(box(-500.0, 500.0, min(sy * 240.0, sy * 244.0), max(sy * 240.0, sy * 244.0), z, z + 14.0,
                           paint='steel'))
        out.append(box(-360.0, 220.0, lo, hi, 1380.0, 1680.0, paint='glass'))       # the display
        out.append(box(-370.0, 230.0, min(yf, yf + sy * 4.0), max(yf, yf + sy * 4.0), 1370.0, 1690.0, paint='rubber'))
        out.append(box(250.0, 450.0, lo, hi, 1200.0, 1460.0, paint='steel'))        # the keypad
        for i in range(3):
            for j in range(4):
                p = (280.0 + i * 60.0, yf + sy * 10.0, 1230.0 + j * 55.0)
                out.append(box_c(p, 40.0, 6.0, 36.0, paint='rubber'))
        for i in range(3):                                                            # the grade buttons
            out.append(box_c((-300.0 + i * 160.0, yf + sy * 4.0, 1200.0), 120.0, 30.0, 80.0, paint='globe'))
        out.append(box(-500.0, 500.0, min(sy * 275.0, sy * 283.0), max(sy * 275.0, sy * 283.0), 1820.0, 2080.0,
                       paint='glass'))                                                # the price board
        # the holster with the nozzle in it, and the hose from the top outlet down and back up to the nozzle
        hx = -470.0
        out.append(box(hx - 60.0, hx + 60.0, min(yf, yf + sy * 90.0), max(yf, yf + sy * 90.0), 1100.0, 1240.0,
                       paint='rubber'))
        noz, tail = fuel_nozzle((hx, yf + sy * 70.0, 1500.0), v_norm((0.0, sy * 0.25, -1.0)), v)
        out += noz
        hr = max(14.0, _minr(v))
        outl = (-520.0, yf + sy * 10.0, 1900.0)
        out.append(cyl(v_sub(outl, (0.0, sy * 20.0, 0.0)), v_add(outl, (0.0, sy * 30.0, 0.0)), 24.0, n=14, paint='steel',
                       up0=Z))
        hp = [v_add(outl, (0.0, sy * 30.0, 0.0)), (-560.0, yf + sy * 200.0, 1700.0), (-600.0, yf + sy * 420.0, 900.0),
              (-560.0, yf + sy * 380.0, 760.0), (-500.0, yf + sy * 260.0, 1000.0), tail]
        C, _n = make_centreline(hp, lambda i, th: 140.0)
        out.append(sweep(C.pts, [hr] * len(C.pts), n=12, paint='rubber', up0=X))
    return [("petrol pump (modern)", out)]


# ------------------------------------------------------------------ gas
def yard_gasholder(v):
    """A column-guided gas holder (gasometer): the brick tank wall, the bell (lift) with its domed crown and
    rollers, and the ring of lattice guide columns joined by girders, with diagonal bracing."""
    D = float(v.get('eq_d', 20000.0))
    H = float(v.get('eq_l', 15000.0))
    R = D / 2.0
    out = []
    tank_h = 0.18 * H
    out.append(revolve([(0.0, R + 400.0), (tank_h, R + 400.0), (tank_h, R + 150.0), (tank_h + 1.0, 0.0)], axis=Z, n=96,
                       paint='brick'))
    out.append(torus((0.0, 0.0, tank_h), Z, R + 280.0, 150.0, n_big=96, n_small=8, paint='concrete'))
    lift_top = tank_h + 0.55 * H
    st = [(tank_h - 200.0, R - 150.0), (lift_top, R - 150.0)]
    for i in range(1, 11):
        a = (math.pi / 2) * i / 10
        st.append((lift_top + 0.08 * D * math.sin(a), (R - 150.0) * math.cos(a) if i < 10 else 0.0))
    out.append(revolve(st, axis=Z, n=96, paint='gasholder'))
    out.append(torus((0.0, 0.0, lift_top), Z, R - 120.0, 90.0, n_big=96, n_small=6, paint='gasholder'))
    # plate seams on the bell
    for k in range(1, 4):
        out.append(torus((0.0, 0.0, tank_h + (lift_top - tank_h) * k / 4.0), Z, R - 150.0, 25.0, n_big=96, n_small=4,
                         paint='gasholder'))
    n = max(8, int(round(D / 3500.0)))
    cw = max(400.0, 0.025 * D)
    rr = R + 400.0 + cw / 2
    for k in range(n):
        a = 2 * math.pi * k / n
        er = (math.cos(a), math.sin(a), 0.0)
        et = (-math.sin(a), math.cos(a), 0.0)
        c0 = v_mul(er, rr)
        # a lattice column: four corner angles and zig-zag lacing up each face
        corners = [v_add(c0, v_add(v_mul(er, sx * cw / 2), v_mul(et, sy * cw / 2))) for sx, sy in
                   ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for cp in corners:
            out.append(cyl(cp, v_add(cp, (0, 0, H)), cw * 0.07, n=6, paint='gasholder'))
        steps = int(H / cw)
        for f in range(4):
            p0, p1 = corners[f], corners[(f + 1) % 4]
            for j in range(steps):
                za, zb = j * H / steps, (j + 1) * H / steps
                a_ = (p0 if j % 2 == 0 else p1)
                b_ = (p1 if j % 2 == 0 else p0)
                out.append(cyl(v_add(a_, (0, 0, za)), v_add(b_, (0, 0, zb)), cw * 0.03, n=4, paint='gasholder'))
        out.append(box_c(v_add(c0, (0, 0, H + 150.0)), cw * 1.4, cw * 1.4, 300.0, paint='gasholder').mapped(
            lambda p, c=c0, a=a: v_add(c, rotate(v_sub(p, c), Z, a))))
        out.append(box_c(v_add(c0, (0, 0, 60.0)), cw * 1.6, cw * 1.6, 120.0, paint='concrete'))
    for z in (H * 0.5, H - 100.0):
        out.append(torus((0.0, 0.0, z), Z, rr, cw * 0.3, n_big=n * 6, n_small=6, paint='gasholder'))
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        for z0, z1 in ((tank_h, H * 0.5), (H * 0.5, H - 100.0)):
            p0 = (rr * math.cos(a0), rr * math.sin(a0), z0)
            p1 = (rr * math.cos(a1), rr * math.sin(a1), z1)
            out.append(cyl(p0, p1, cw * 0.1, n=6, paint='gasholder'))
            q0 = (rr * math.cos(a1), rr * math.sin(a1), z0)
            q1 = (rr * math.cos(a0), rr * math.sin(a0), z1)
            out.append(cyl(q0, q1, cw * 0.1, n=6, paint='gasholder'))
    return [("gas holder", out)]


def yard_gas_bottles(v):
    """Three gas bottles standing on a base board against a wall plate, held by a retaining bar on wall
    brackets (its own piece, so you can print it apart or fit real chain): each bottle with a foot ring, the
    valve with its handwheel and outlet, and the shroud ring round the valve."""
    out = []
    r, h = 160.0, 1150.0
    out.append(box(-700.0, 700.0, -260.0, r + 80.0, 0.0, 40.0, paint='concrete'))
    out.append(box(-700.0, 700.0, r + 40.0, r + 80.0, 40.0, 1400.0, paint='concrete'))     # the wall it stands against
    for k in range(3):
        x = (k - 1) * 400.0
        st = [(40.0, 0.0), (40.0, r - 10.0), (60.0, r), (h - 170.0, r)]
        for i in range(1, 9):
            a = (math.pi / 2) * i / 8
            st.append((h - 170.0 + 150.0 * math.sin(a), max(34.0, r * math.cos(a))))
        st += [(h - 15.0, 34.0), (h - 15.0, 0.0)]
        out.append(revolve(st, axis_from=(x, 0.0, 0.0), axis=Z, n=40, paint='gasbottle'))
        out.append(revolve([(40.0, r + 6.0), (100.0, r + 6.0), (100.0, r - 4.0), (100.1, 0.0)], axis_from=(x, 0.0, 0.0),
                           axis=Z, n=40, paint='gasbottle'))                               # the foot ring
        out.append(torus((x, 0.0, h - 380.0), Z, r + 1.0, 6.0, n_big=40, n_small=6, paint='gasbottle'))
        # the valve: body, handwheel, outlet
        vb = (x, 0.0, h - 20.0)
        out.append(hexagon(vb, v_add(vb, (0, 0, 70.0)), 46.0, paint='brass', up0=X))
        out.append(cyl(v_add(vb, (0, 0, 70.0)), v_add(vb, (0, 0, 110.0)), max(8.0, _minr(v)), n=8, paint='brass'))
        out += handwheel(v_add(vb, (0, 0, 115.0)), Z, 38.0, 4, paint='brass')
        out.append(cyl(v_add(vb, (0, 0, 40.0)), v_add(vb, (0, -60.0, 40.0)), max(11.0, _minr(v)), n=10, paint='brass',
                       up0=Z))
        out.append(hexagon(v_add(vb, (0, -50.0, 40.0)), v_add(vb, (0, -66.0, 40.0)), 30.0, paint='brass', up0=Z))
        # the shroud: a ring on three legs
        out.append(torus(v_add(vb, (0, 0, 120.0)), Z, 78.0, max(8.0, _minr(v)), n_big=24, n_small=6, paint='gasbottle'))
        for kk in range(3):
            a = 2 * math.pi * kk / 3 + math.pi / 2
            p0 = (x + 70.0 * math.cos(a), 70.0 * math.sin(a), h - 70.0)
            out.append(cyl(p0, v_add(p0, (8.0 * math.cos(a), 8.0 * math.sin(a), 190.0)), max(6.0, _minr(v)), n=6,
                           paint='gasbottle'))
    # a retaining bar across the front of the bottles (printed on its own, so you can add real chain instead):
    # a flat bar on two wall brackets, hinged at one end with a hasp and pin at the other
    zc = 760.0
    bar = []
    yb = -r - 22.0
    for xh in (-660.0, 660.0):
        out.append(box(xh - 30.0, xh + 30.0, yb - 10.0, r + 45.0, zc - 40.0, zc + 40.0, paint='steel'))   # wall brackets
        out.append(box(xh - 40.0, xh + 40.0, r + 35.0, r + 45.0, zc - 70.0, zc + 70.0, paint='steel'))
        for dz in (-45.0, 45.0):
            out.append(hexagon((xh, r + 35.0, zc + dz), (xh, r + 25.0, zc + dz), 22.0, paint='steel', up0=Z))
    bar.append(box(-662.0, 640.0, yb - 22.0, yb - 10.0, zc - 25.0, zc + 25.0, paint='steel'))
    bar.append(cyl((-655.0, yb - 16.0, zc - 45.0), (-655.0, yb - 16.0, zc + 45.0), max(8.0, _minr(v)), n=10,
                   paint='steel'))                                                    # hinge pin
    bar.append(box(630.0, 690.0, yb - 22.0, yb - 10.0, zc - 25.0, zc + 25.0, paint='steel'))     # hasp over the bracket
    bar.append(cyl((660.0, yb - 16.0, zc + 20.0), (660.0, yb - 16.0, zc + 70.0), max(6.0, _minr(v)), n=8,
                   paint='brass'))                                                    # the pin
    return [("gas bottles", out), ("retaining bar (prints on its own)", bar)]


# ------------------------------------------------------------------ fire buckets
def fire_bucket(c, v, letters=True, round_bottom=False):
    """A fire bucket, hollow and open at the top (empty, or holding water or sand): tapered, flat bottomed with a
    foot ring (or the old round bottomed kind), rolled rim, riveted ears and the wire bail, hanging from the
    bail at c (the top of the bail)."""
    out = []
    R, Hb = 150.0, 300.0
    bail_h = 140.0
    rim = (c[0], c[1], c[2] - bail_h)
    zb = rim[2] - Hb
    if round_bottom:
        prof = [(0.0, 2.0)]
        for i in range(1, 9):
            a = (math.pi / 2) * i / 8
            prof.append((95.0 - 95.0 * math.cos(a), max(2.0, 0.88 * R * math.sin(a))))
        r_low, z_low = 0.88 * R, 95.0
        base = 12.0
    else:
        r_low, z_low = 0.76 * R, 14.0
        prof = [(0.0, r_low - 6.0), (3.0, r_low + 2.0), (11.0, r_low + 2.0), (z_low, r_low)]
        base = 20.0
    prof += [(Hb - 10.0, R), (Hb - 6.0, R + 2.0), (Hb, R + 2.0)]
    out.append(pot(prof, 4.0, base, 'bucket', n=48, at=(rim[0], rim[1], zb)))
    out.append(torus((rim[0], rim[1], rim[2] - 2.0), Z, R + 2.0, 5.0, n_big=48, n_small=8, paint='bucket'))   # rolled rim
    k_ = (R - r_low) / (Hb - 10.0 - z_low)
    zbd = 0.0 if round_bottom else 40.0
    out.append(torus((rim[0], rim[1], zb + z_low + zbd), Z, r_low + k_ * zbd + 1.0, 4.0, n_big=48, n_small=6,
                     paint='bucket'))
    fill = v.get('bucket_fill', 'empty')
    if fill in ('water', 'sand'):
        zf = rim[2] - (60.0 if fill == 'water' else 45.0)
        wall = max(4.0, THICK[0] * 0.5, 0.6)

        def r_in(z):
            return r_low + k_ * (z - zb - z_low) - wall - 1.0
        z0f = zb + base - 1.0
        st = [(0.0, r_in(zb + max(base, z_low + 2.0))), (zf - z0f, r_in(zf))]
        if fill == 'sand':
            st += [(zf - z0f + 12.0, r_in(zf) * 0.6), (zf - z0f + 16.0, 0.0)]
        out.append(revolve(st, axis_from=(rim[0], rim[1], z0f), axis=Z, n=48, paint=fill))
    br = max(4.0, _minr(v))
    for sx in (-1, 1):
        ex = rim[0] + sx * (R + 6.0)
        out.append(box_c((ex - sx * 2.0, rim[1], rim[2] - 35.0), 16.0, 40.0, 56.0, paint='bucket'))
        for dz in (-55.0, -25.0):
            out.append(rivet((ex - sx * 2.0, rim[1], rim[2] + dz), (float(sx), 0.0, 0.0), 10.0, 'bucket'))
    bail = []
    for i in range(17):
        a = math.pi * i / 16
        bail.append((rim[0] - math.cos(a) * (R + 14.0), rim[1], rim[2] - 30.0 + math.sin(a) * (bail_h + 30.0)))
    out.append(sweep(bail, [br] * len(bail), n=8, paint='steel', up0=Y))
    for sx in (-1, 1):
        out.append(cyl((rim[0] + sx * (R + 2.0), rim[1], rim[2] - 30.0), (rim[0] + sx * (R + 22.0), rim[1], rim[2] - 30.0),
                       br, n=8, paint='steel', up0=Z))
    if letters:
        zt = rim[2] - 175.0
        rt = r_low + k_ * (zt - zb - z_low)
        out += text_round("FIRE", 62.0, (rim[0], rim[1]), zt, rt - 0.5, (0.0, -1.0, 0.0), 3.0, 'white', taper=k_)
    return out


def yard_fire_buckets(v):
    """A fire bucket stand: a post in a concrete base with braces, a rail with four hooks the buckets hang from,
    and a sloping hood board over them, carried by the post and three brackets."""
    out = []

    def under(y):
        return 1760.0 + (80.0 - y) * 0.18                 # the hood board's underside
    out.append(box(-80.0, 80.0, -50.0, 50.0, 0.0, under(-50.0) + 6.0, paint='wood'))
    out.append(box(-300.0, 300.0, -250.0, 250.0, 0.0, 40.0, paint='concrete'))
    for sx in (-1, 1):
        out.append(extrude([(sx * 70.0, 30.0), (sx * 300.0, 30.0), (sx * 70.0, 400.0)], -30.0, 30.0, axes='xzy',
                           paint='wood'))
        out.append(extrude([(sx * 70.0, 1250.0), (sx * 70.0, 1430.0), (sx * 340.0, 1430.0)], -30.0, 30.0, axes='xzy',
                           paint='wood'))
    out.append(box(-780.0, 780.0, -50.0, 50.0, 1420.0, 1500.0, paint='wood'))
    out.append(extrude([(-850.0, 1760.0), (850.0, 1760.0), (850.0, 1790.0), (-850.0, 1790.0)], -320.0, 80.0, axes='xzy',
                       paint='wood').mapped(lambda p: (p[0], p[1], p[2] + (80.0 - p[1]) * 0.18)))
    for x in (-700.0, 0.0, 700.0):
        # each bracket: an upright from the rail to the board, and a square-ended strut seated flat on the rail
        # and flat under the board (2.4: was a thin triangle that met the rail in a sliver)
        up = [(0.0, 1494.0), (45.0, 1494.0), (45.0, under(45.0) + 8.0), (0.0, under(0.0) + 8.0)]
        out.append(extrude(up, x - 22.0, x + 22.0, axes='yzx', paint='wood'))
        st = [(0.0, 1494.0), (-48.0, 1494.0), (-48.0, 1500.0), (-300.0, under(-300.0) + 8.0),
              (-230.0, under(-230.0) + 8.0), (0.0, 1560.0)]
        out.append(extrude(st, x - 22.0, x + 22.0, axes='yzx', paint='wood'))
    out.append(box(-200.0, 200.0, -70.0, -48.0, 820.0, 980.0, paint='bucket'))
    out += text_strokes("FIRE", 85.0, (0.0, -70.0, 857.0), X, Z, (0.0, -1.0, 0.0), 4.0, 'white')
    for k in range(4):
        x = -560.0 + k * 375.0
        hk = (x, -50.0, 1450.0)
        # the hook: out from the rail, down, along under the bucket's bail and turned up at the end
        out.append(rod([v_add(hk, (0, 10.0, 0)), v_add(hk, (0, -70.0, 0)), v_add(hk, (0, -110.0, -50.0)),
                        v_add(hk, (0, -110.0, -110.0)), v_add(hk, (0, -200.0, -110.0)), v_add(hk, (0, -200.0, -80.0))],
                       8.0, v, 'steel', bend=14.0))
        out += fire_bucket((x, -50.0 - 130.0, 1450.0 - 104.0), v)
    return [("fire bucket stand", out)]


def yard_fire_bucket(v):
    """One fire bucket standing on its flat bottom."""
    return [("fire bucket", fire_bucket((0.0, 0.0, 300.0 + 140.0), v))]


def yard_fire_bucket_round(v):
    """One old round-bottomed fire bucket, sitting in a ring so it stays up."""
    out = fire_bucket((0.0, 0.0, 300.0 + 140.0 + 6.0), v, round_bottom=True)
    out.append(torus((0.0, 0.0, 9.0), Z, 52.0, 9.0, n_big=24, n_small=8, paint='steel'))
    out.append(cyl((0.0, 0.0, 0.0), (0.0, 0.0, 8.0), 62.0, n=24, paint='steel'))
    return [("fire bucket (round bottom)", out)]


def pot(prof, wall, base, paint, n=40, at=(0.0, 0.0, 0.0), inner_paint=None):
    """A hollow pot turned round z, open at the top: prof = [(z, outer radius)] going up, walls `wall` thick,
    the inside floor `base` up from the bottom."""
    wall = max(wall, THICK[0] * 0.5, 0.6)
    ang = [2 * math.pi * (i + 0.5) / n for i in range(n)]

    def ring(z, r):
        return [(at[0] + r * math.cos(a), at[1] + r * math.sin(a), at[2] + z) for a in ang]

    def r_at(z):
        for (za, ra), (zb, rb) in zip(prof[:-1], prof[1:]):
            if za <= z <= zb and zb > za:
                return ra + (rb - ra) * (z - za) / (zb - za)
        return prof[-1][1]
    outer = [ring(z, r) for z, r in prof]
    zs = [base] + [z for z, _r in prof if z > base + 0.5]
    inner = [ring(z, max(0.3, r_at(z) - wall)) for z in zs]
    ip = inner_paint or paint
    sol = Solid(paint)
    for k in range(len(outer) - 1):
        r0, r1 = outer[k], outer[k + 1]
        for i in range(n):
            j = (i + 1) % n
            sol.add([r0[i], r0[j], r1[j], r1[i]])
    for k in range(len(inner) - 1):
        q0, q1 = inner[k], inner[k + 1]
        for i in range(n):
            j = (i + 1) % n
            sol.add([q1[i], q1[j], q0[j], q0[i]], ip)
    for i in range(n):
        j = (i + 1) % n
        sol.add([outer[-1][i], outer[-1][j], inner[-1][j], inner[-1][i]])
    sol.add(list(reversed(outer[0])))
    sol.add(list(inner[0]), ip)
    return sol.fix()


def _d_handle(v, x_end, y=0.0, z=None, r=15.0, paint='wood'):
    """A D handle on the end of a shaft lying along -x from x_end, flat side down: the grip across and the two
    cheeks running back into the shaft, all one piece."""
    rr = max(r, _minr(v))
    z = rr if z is None else z
    out = []
    w = 70.0
    gx = x_end - 130.0
    out.append(rod([(x_end + 20.0, y, z), (x_end - 10.0, y - w, z), (gx, y - w, z), (gx, y + w, z), (x_end - 10.0, y + w, z),
                    (x_end + 20.0, y, z)], rr * 0.8, v, paint, bend=22.0, n=10))
    out.append(cyl((gx, y - w + 5.0, z), (gx, y + w - 5.0, z), rr * 1.1, n=12, paint=paint, up0=Z))
    return out


def _shaft(v, x0, x1, y=0.0, r=16.0, paint='wood'):
    rr = max(r, _minr(v))
    return [cyl((x0, y, rr), (x1, y, rr), rr, n=12, paint=paint, up0=Z)], rr


def _blade_tray(x0, x1, w0, w1, side_h, back_h, t, paint='steel', y=0.0):
    """A shovel blade lying flat: the plate tapering from w0 (back) to w1 (front), its sides turned up side_h
    (lower towards the front) and its back turned up back_h - every part standing on the plate."""
    t = max(t, THICK[0])
    out = [extrude([(x0, y - w0 / 2), (x1, y - w1 / 2), (x1, y + w1 / 2), (x0, y + w0 / 2)], 0.0, t, axes='xyz', paint=paint)]
    if side_h > 0:
        for s in (-1, 1):
            strip = [(x0, y + s * w0 / 2), (x1, y + s * w1 / 2), (x1, y + s * (w1 / 2 - t)), (x0, y + s * (w0 / 2 - t))]
            sol = extrude(strip, 0.0, side_h, axes='xyz', paint=paint)
            out.append(sol.mapped(lambda p: (p[0], p[1], p[2] * (1.0 - 0.6 * (p[0] - x0) / (x1 - x0)))))
    if back_h > 0:
        out.append(box(x0, x0 + t, y - w0 / 2, y + w0 / 2, 0.0, back_h, paint=paint))
    return out


def coal_shovel(v):
    """A coal shovel (coal stage / coal yard): a big square-mouthed blade with turned-up sides and back, a riveted
    socket on a long ash shaft, and a D handle - lying flat to print."""
    out, rr = _shaft(v, 0.0, 900.0, r=17.0)
    out += _d_handle(v, 0.0, r=15.0)
    out.append(revolve([(0.0, rr + 6.0), (120.0, rr + 3.0), (140.0, 24.0), (150.0, 0.0)], axis_from=(860.0, 0.0, rr),
                       axis=X, n=12, paint='steel'))
    out.append(box(960.0, 1010.0, -30.0, 30.0, 0.0, rr + 12.0, paint='steel'))
    out += _blade_tray(1000.0, 1400.0, 330.0, 360.0, 70.0, 90.0, 5.0)
    for y in (-20.0, 20.0):
        out.append(rivet((900.0, y, rr + 6.0), Z, 9.0, 'steel'))
    return [("coal shovel", out)]


def coal_fork(v):
    """A coal fork: a broad fork with ten round-tipped tines, the strap socket on the shaft and a D handle."""
    out, rr = _shaft(v, 0.0, 900.0, r=17.0)
    out += _d_handle(v, 0.0, r=15.0)
    out.append(revolve([(0.0, rr + 6.0), (100.0, rr + 3.0), (120.0, 20.0)], axis_from=(860.0, 0.0, rr), axis=X, n=12,
                       paint='steel'))
    out.append(box(970.0, 1010.0, -160.0, 160.0, 0.0, 26.0, paint='steel'))          # the cross bar the tines hang from
    tr = max(7.0, _minr(v))
    for k in range(10):
        y = -144.0 + k * 32.0
        out.append(rod([(990.0, y, tr), (1300.0, y, tr), (1340.0, y, tr + 12.0)], tr, v, 'steel', bend=40.0, n=8))
        out.append(revolve([(0.0, tr), (tr * 0.8, tr * 0.6), (tr, 0.0)], axis_from=(1338.0, y, tr + 11.0), axis=v_norm((1.0, 0.0, 0.3)),
                           n=8, paint='steel'))
    return [("coal fork", out)]


def garden_spade(v):
    """A spade: the flat blade with the treads on top for your foot, the strapped socket and a D handle."""
    out, rr = _shaft(v, 0.0, 760.0, r=16.0)
    out += _d_handle(v, 0.0, r=14.0)
    for s in (-1, 1):
        out.append(box(700.0, 900.0, s * (rr * 0.9) - 4.0, s * (rr * 0.9) + 4.0, 0.0, rr * 2.0, paint='steel'))   # the straps
    out.append(box(880.0, 920.0, -95.0, 95.0, 0.0, 22.0, paint='steel'))              # treads
    t = max(5.0, THICK[0])
    out.append(extrude([(900.0, -95.0), (1180.0, -90.0), (1195.0, -70.0), (1195.0, 70.0), (1180.0, 90.0), (900.0, 95.0)],
                       0.0, t, axes='xyz', paint='steel'))
    return [("spade", out)]


def _track_shovel(v, y):
    """The gang's shovel: dished round-mouthed blade on a socket, shaft and a D handle."""
    out, rr = _shaft(v, 0.0, 820.0, y=y, r=16.0)
    out += _d_handle(v, 0.0, y=y, r=14.0)
    out.append(revolve([(0.0, rr + 5.0), (110.0, rr + 2.0), (130.0, 18.0)], axis_from=(800.0, y, rr), axis=X, n=12,
                       paint='steel'))
    t = max(5.0, THICK[0])
    blade = [(900.0, y - 120.0), (1120.0, y - 130.0), (1180.0, y - 90.0), (1205.0, y), (1180.0, y + 90.0),
             (1120.0, y + 130.0), (900.0, y + 120.0)]
    out.append(extrude(blade, 0.0, t, axes='xyz', paint='steel'))
    for s in (-1, 1):                                    # the edges turned up a little, so it reads as dished
        ye = y + s * 118.0
        out.append(box(900.0, 1120.0, ye - 6.0, ye + 6.0, 0.0, 22.0, paint='steel'))
    out.append(box(900.0, 930.0, y - 120.0, y + 120.0, 0.0, 26.0, paint='steel'))
    return out


def _flag(v, y, col, opened):
    """A guard's flag on its stick: rolled round it, or open with a gentle wave and a hem along the edges."""
    r = max(10.0, _minr(v))
    out = [cyl((0.0, y, r), (600.0, y, r), r, n=12, paint='wood', up0=Z)]
    out.append(revolve([(0.0, r * 1.3), (12.0, r * 1.3), (20.0, 0.0)], axis_from=(598.0, y, r), axis=X, n=10, paint='wood'))
    if not opened:
        out.append(sweep([(150.0, y, r), (200.0, y, r), (520.0, y, r), (540.0, y, r)], [r + 10.0, r + 30.0, r + 26.0, r + 8.0],
                         n=12, paint=col, up0=Z))
        return out
    t = max(4.0, THICK[0])
    # the cloth: 450 along the stick, 400 out from it, lying flat with a soft wave, sunk into the stick
    cols, rows = 10, 8
    pts = {}
    for i in range(cols + 1):
        for j in range(rows + 1):
            x = 150.0 + 450.0 * i / cols
            yy = y + r * 0.3 + 400.0 * j / rows
            z = r + 18.0 * math.sin(math.pi * j / rows * 1.5) * (j / rows)
            pts[(i, j)] = (x, yy, z)
    sol = Solid(col)
    for i in range(cols):
        for j in range(rows):
            a, b, c_, d_ = pts[(i, j)], pts[(i + 1, j)], pts[(i + 1, j + 1)], pts[(i, j + 1)]
            up = (0.0, 0.0, t / 2)
            sol.add([v_add(a, up), v_add(b, up), v_add(c_, up), v_add(d_, up)])
            sol.add([v_sub(d_, up), v_sub(c_, up), v_sub(b, up), v_sub(a, up)])
    for i in range(cols):                      # the edges
        for j0, j1 in ((0, 0), (rows, rows)):
            a, b = pts[(i, j0)], pts[(i + 1, j0)]
            q = [v_add(a, (0, 0, t / 2)), v_add(b, (0, 0, t / 2)), v_sub(b, (0, 0, t / 2)), v_sub(a, (0, 0, t / 2))]
            sol.add(q if j0 == rows else list(reversed(q)))
    for j in range(rows):
        for i0 in (0, cols):
            a, b = pts[(i0, j)], pts[(i0, j + 1)]
            q = [v_add(a, (0, 0, t / 2)), v_add(b, (0, 0, t / 2)), v_sub(b, (0, 0, t / 2)), v_sub(a, (0, 0, t / 2))]
            sol.add(list(reversed(q)) if i0 == cols else q)
    out.append(sol.fix())
    # hem along the outer edge
    out.append(sweep([pts[(i, rows)] for i in range(cols + 1)], [t * 0.9] * (cols + 1), n=6, paint=col, up0=Z))
    return out


def yard_gasholder_simple(v):
    """A gas holder made to FDM print: solid square columns with the lattice pressed into their faces, chunky
    flat guide rings, a few thick braces, a plain bell with its lifts as shallow steps and a gently domed crown,
    on a solid brick tank - nothing thin, nothing over 45 degrees."""
    D = float(v.get('eq_d', 20000.0))
    H = float(v.get('eq_l', 15000.0))
    R = D / 2.0
    out = []
    tank_h = 0.18 * H
    out.append(revolve([(0.0, R + 500.0), (tank_h, R + 500.0), (tank_h + 150.0, R + 650.0), (tank_h + 250.0, R + 650.0),
                        (tank_h + 250.0, R - 150.0), (tank_h + 251.0, 0.0)], axis=Z, n=96, paint='brick'))
    lift = tank_h + 0.5 * H
    st = [(tank_h, R - 200.0)]
    nl = 3
    for k in range(1, nl + 1):
        z = tank_h + (lift - tank_h) * k / nl
        rr = R - 200.0 - (k - 1) * 250.0
        st += [(z - 250.0, rr), (z, rr - 250.0)] if k < nl else [(z, rr)]
    rtop = st[-1][1]
    for i in range(1, 7):
        a = (math.pi / 4) * i / 6                         # a shallow dome, under 45 degrees
        st.append((lift + rtop * (1 - math.cos(a)) * 0.6, rtop * math.cos(a) if i < 6 else 0.0))
    out.append(revolve(st, axis=Z, n=96, paint='gasholder'))
    n = max(8, int(round(D / 3500.0)))
    cw = max(500.0, 0.03 * D)
    rr = R + 650.0 + cw / 2 - 60.0
    for k in range(n):
        a = 2 * math.pi * k / n
        er = (math.cos(a), math.sin(a), 0.0)
        et = (-math.sin(a), math.cos(a), 0.0)
        c0 = v_mul(er, rr)

        def put(sol, a=a, c0=c0):
            return sol.mapped(lambda p: v_add(c0, rotate(p, Z, a)))
        out.append(put(box(-cw / 2, cw / 2, -cw / 2, cw / 2, 0.0, H)))
        steps = int(H / cw)
        for j in range(steps):                           # the lattice pressed in: raised diagonal ribs on the outer face
            za, zb = j * H / steps + 40.0, (j + 1) * H / steps - 40.0
            sgn = 1 if j % 2 == 0 else -1
            out.append(put(ridge((-sgn * cw * 0.4, za), (sgn * cw * 0.4, zb), cw * 0.12, cw * 0.09, cw * 0.04,
                                 (cw / 2, 0.0, 0.0), Y, Z, X, 'gasholder')))
        out.append(put(box(-cw * 0.7, cw * 0.7, -cw * 0.7, cw * 0.7, H, H + 300.0)))
        out.append(put(box(-cw * 0.8, cw * 0.8, -cw * 0.8, cw * 0.8, 0.0, 200.0, paint='concrete')))
    for z in (H * 0.5, H - 200.0):
        out.append(torus((0.0, 0.0, z), Z, rr, cw * 0.55, n_big=n * 8, n_small=4, paint='gasholder'))
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        p0 = (rr * math.cos(a0), rr * math.sin(a0), tank_h + 300.0)
        p1 = (rr * math.cos(a1), rr * math.sin(a1), H * 0.5 - 200.0)
        out.append(cyl(p0, p1, cw * 0.18, n=8, paint='gasholder'))
    return [("gas holder (simple, for FDM)", out)]


YARD_BUILDERS = {
    'drum': yard_drum, 'drum_tap': yard_drum_tap, 'drum_pump': yard_drum_pump, 'jerrycan': yard_jerrycan,
    'watercan': yard_watercan, 'oilcan': yard_oilcan, 'oiljug': yard_oiljug, 'petrol_old': yard_petrol_old,
    'petrol_new': yard_petrol_new, 'gasholder': yard_gasholder, 'gasbottles': yard_gas_bottles,
    'firebuckets': yard_fire_buckets, 'firebucket': yard_fire_bucket, 'firebucket_round': yard_fire_bucket_round,
    'gasholder_simple': yard_gasholder_simple, 'coalshovel': coal_shovel, 'coalfork': coal_fork, 'spade': garden_spade,
}


# ---------------------------------------------------------------------------
# More yard and workshop things (1.9): coal sack, domestic oil tank, barrel, lineside phone cabinet, bucket,
# crates, bicycle and rack, hand cart, rope, tyre, village pump, broom, wooden tool box and a gas bottle sized
# by what it holds.
# ---------------------------------------------------------------------------
def loft(rings, paint='steel', cap0=True, cap1=True):
    """A solid through rings of points (each ring the same number of points, going round the same way)."""
    sol = Solid(paint)
    n = len(rings[0])
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            sol.add([a[i], a[j], b[j], b[i]])
    if cap0:
        sol.add(list(reversed(rings[0])))
    if cap1:
        sol.add(list(rings[-1]))
    return sol.fix()


def lathe(profile, n=32, c=(0.0, 0.0, 0.0), paint='rubber'):
    """A ring turned round z from a closed outline profile [(radius, z)] (a tyre, a hoop)."""
    n = _sm(n)
    m = len(profile)
    rings = []
    for k in range(n):
        a = 2 * math.pi * k / n
        ca, sa = math.cos(a), math.sin(a)
        rings.append([(c[0] + r * ca, c[1] + r * sa, c[2] + z) for r, z in profile])
    sol = Solid(paint)
    for k in range(n):
        A, B = rings[k], rings[(k + 1) % n]
        for i in range(m):
            j = (i + 1) % m
            sol.add([A[i], A[j], B[j], B[i]])
    return sol.fix()


def squircle(cx, cy, z, hx, hy, p=4.0, n=32, rot=0.0):
    """A ring of points round a rounded rectangle (superellipse) half-sizes hx, hy at height z."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n + rot
        ca, sa = math.cos(a), math.sin(a)
        x = hx * math.copysign(abs(ca) ** (2.0 / p), ca)
        y = hy * math.copysign(abs(sa) ** (2.0 / p), sa)
        out.append((cx + x, cy + y, z))
    return out


def yard_coal_sack(v):
    """A full coal sack standing up: a soft, bulging sack, slumped a little, its top gathered and tied off."""
    W, D, H = 460.0, 300.0, 600.0
    rings = [squircle(0.0, 0.0, 0.0, W / 2 * 0.9, D / 2 * 0.9, p=3.0, n=36)]
    steps = 16
    for i in range(1, steps + 1):
        t = i / steps
        z = H * t
        bulge = 1.0 + 0.08 * math.sin(math.pi * min(1.0, t * 1.1))
        if t <= 0.8:
            k = 1.0
        else:
            u = (t - 0.8) / 0.2
            k = max(0.16, math.cos(u * math.pi / 2) ** 0.8)
        lean = 14.0 * t * t
        rings.append(squircle(lean, 0.0, z, W / 2 * bulge * k, D / 2 * bulge * max(k, 0.3), p=3.0 if t < 0.85 else 2.2, n=36))
    out = [loft(rings, 'canvas')]
    zt = H
    out.append(torus((14.0, 0.0, zt - 6.0), Z, W / 2 * 0.16 + 4.0, 9.0, n_big=20, n_small=8, paint='canvas'))   # the tie
    tuft = [(0.0, W / 2 * 0.16), (30.0, W / 2 * 0.24), (55.0, W / 2 * 0.3), (70.0, W / 2 * 0.26), (76.0, 0.0)]
    out.append(revolve(tuft, axis_from=(14.0, 0.0, zt - 8.0), axis=Z, n=16, paint='canvas'))   # gathered top
    return [("coal sack", out)]


def yard_oil_tank(v):
    """A domestic heating oil tank: a steel tank with rounded corners on brick piers, its manhole lid, sight
    gauge, vent and the outlet valve and filter."""
    L, W, H = 1500.0, 900.0, 900.0
    zb = 450.0
    out = []
    rings = [squircle(0.0, 0.0, zb, L / 2, W / 2, p=5.0, n=48)]
    for i in range(1, 7):
        a = (math.pi / 2) * i / 6
        k = 1.0 - (1.0 - math.cos(a)) * 0.06
        rings.append(squircle(0.0, 0.0, zb + 60.0 * math.sin(a) + (H - 120.0) * (i == 6) * 0.0, L / 2 * k, W / 2 * k, p=5.0, n=48))
    rings = [squircle(0.0, 0.0, zb, L / 2 - 30.0, W / 2 - 30.0, p=5.0, n=48),
             squircle(0.0, 0.0, zb + 30.0, L / 2, W / 2, p=5.0, n=48),
             squircle(0.0, 0.0, zb + H - 30.0, L / 2, W / 2, p=5.0, n=48),
             squircle(0.0, 0.0, zb + H, L / 2 - 30.0, W / 2 - 30.0, p=5.0, n=48)]
    out.append(loft(rings, 'oldgreen'))
    for x in (-L / 2 + 150.0, 0.0, L / 2 - 150.0):                                   # brick piers
        out.append(box(x - 115.0, x + 115.0, -W / 2 + 20.0, W / 2 - 20.0, 0.0, zb, paint='brick'))
    out.append(box(-L / 2 - 20.0, L / 2 + 20.0, -W / 2 - 10.0, W / 2 + 10.0, zb - 40.0, zb, paint='concrete'))   # the slab
    zt = zb + H
    out.append(box(-180.0, 180.0, -150.0, 150.0, zt - 2.0, zt + 14.0, paint='oldgreen'))               # manhole lid
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(hexagon((sx * 150.0, sy * 120.0, zt + 14.0), (sx * 150.0, sy * 120.0, zt + 26.0), 22.0, paint='bolt'))
    out.append(cyl((-120.0, 0.0, zt + 14.0), (120.0, 0.0, zt + 14.0), 16.0, n=10, paint='oldgreen', up0=Z))
    out.append(cyl((L / 2 - 200.0, 0.0, zt - 2.0), (L / 2 - 200.0, 0.0, zt + 120.0), 22.0, n=12, paint='steel'))   # vent
    out.append(revolve([(0.0, 50.0), (30.0, 40.0), (30.0, 0.0)], axis_from=(L / 2 - 200.0, 0.0, zt + 120.0), axis=Z,
                       n=12, paint='steel'))
    # the sight gauge down the end
    xg = L / 2 + 25.0
    out.append(cyl((xg - 25.0, 0.0, zb + 120.0), (xg, 0.0, zb + 120.0), 12.0, n=10, paint='steel'))
    out.append(cyl((xg - 25.0, 0.0, zb + H - 120.0), (xg, 0.0, zb + H - 120.0), 12.0, n=10, paint='steel'))
    out.append(cyl((xg, 0.0, zb + 100.0), (xg, 0.0, zb + H - 100.0), 14.0, n=10, paint='glass'))
    # outlet valve and filter low on the end
    zo = zb + 60.0
    out.append(cyl((xg - 25.0, 0.0, zo), (xg + 80.0, 0.0, zo), 16.0, n=12, paint='brass'))
    out.append(cyl((xg + 40.0, 0.0, zo), (xg + 40.0, 0.0, zo + 60.0), 9.0, n=8, paint='brass'))
    out.append(box(xg + 20.0, xg + 60.0, -40.0, 40.0, zo + 58.0, zo + 70.0, paint='pumpred'))
    out.append(revolve([(0.0, 40.0), (110.0, 40.0), (110.0, 0.0)], axis_from=(xg + 120.0, 0.0, zo + 30.0), axis=(0, 0, -1),
                       n=14, paint='glass'))                                          # filter bowl
    out.append(cyl((xg + 80.0, 0.0, zo), (xg + 120.0, 0.0, zo), 16.0, n=12, paint='brass'))
    return [("domestic oil tank", out)]


def yard_barrel(v, open_top=True):
    """A wooden barrel: the staves bulging out, iron hoops round it, open at the top (or with its head in)."""
    H, Rm, Re = 880.0, 300.0, 255.0
    prof = []
    for i in range(13):
        t = i / 12.0
        prof.append((H * t, Re + (Rm - Re) * math.sin(math.pi * t)))
    n = max(28, int(v.get('sides', 24)) + 8)
    out = []
    if open_top:
        out.append(pot(prof, 22.0, 50.0, 'wood', n=n))
    else:
        out.append(revolve([(0.0, 0.0)] + [(z, r) for z, r in prof] + [(H, 0.0)], axis_from=(0, 0, 0), axis=Z, n=n,
                           paint='wood'))
        out.append(revolve([(H - 20.0, Re - 22.0), (H - 2.0, Re - 22.0), (H - 2.0, 0.0)], axis=Z, n=n, paint='wood'))
    for t in (0.06, 0.20, 0.80, 0.94):
        z = H * t
        r = Re + (Rm - Re) * math.sin(math.pi * t)
        out.append(lathe([(r - 4.0, z - 22.0), (r + 5.0, z - 22.0), (r + 5.0, z + 22.0), (r - 4.0, z + 22.0)], n=n,
                         paint='rust'))
    # the joins between the staves, as shallow grooves would not print: thin raised lines instead
    for k in range(16):
        a = 2 * math.pi * k / 16
        pts = [(math.cos(a) * (Re + (Rm - Re) * math.sin(math.pi * t) + 0.8), math.sin(a) * (Re + (Rm - Re) * math.sin(math.pi * t) + 0.8),
                H * t) for t in (0.22, 0.4, 0.5, 0.6, 0.78)]
        out.append(sweep(pts, [2.2] * len(pts), n=6, paint='wood'))
    return [("barrel", out)]


def yard_phone_cabinet(v):
    """A lineside telephone cabinet: a wooden box on its post with a sloping roof and a planked door, its handle and
    hinges - like the ones by signals and level crossings."""
    W, D, H = 300.0, 260.0, 430.0
    zp = 650.0
    out = [box(-45.0, 45.0, -45.0, 45.0, 0.0, zp + 40.0, paint='sleeper')]           # the post
    out.append(box(-W / 2, W / 2, -D / 2, D / 2, zp, zp + H, paint='oldgreen'))
    roof = [(-D / 2 - 40.0, zp + H), (D / 2 + 50.0, zp + H), (D / 2 + 50.0, zp + H + 18.0), (-D / 2 - 40.0, zp + H + 70.0)]
    out.append(extrude(roof, -W / 2 - 30.0, W / 2 + 30.0, axes='yzx', paint='oldgreen'))
    y = -D / 2
    out.append(box(-W / 2 + 18.0, W / 2 - 18.0, y - 12.0, y + 1.0, zp + 18.0, zp + H - 18.0, paint='oldgreen'))   # door
    for k in range(1, 4):
        x = -W / 2 + 18.0 + k * (W - 36.0) / 4
        out.append(box(x - 2.5, x + 2.5, y - 14.0, y - 11.0, zp + 22.0, zp + H - 22.0, paint='oldgreen'))
    for z in (zp + 60.0, zp + H - 60.0):
        out.append(box(-W / 2 + 22.0, -W / 2 + 120.0, y - 16.0, y - 11.0, z - 10.0, z + 10.0, paint='steel'))   # hinges
    out.append(cyl((W / 2 - 50.0, y - 11.0, zp + H / 2), (W / 2 - 50.0, y - 40.0, zp + H / 2), 9.0, n=10, paint='steel'))
    out.append(box(W / 2 - 62.0, W / 2 - 38.0, y - 46.0, y - 36.0, zp + H / 2 - 30.0, zp + H / 2 + 6.0, paint='steel'))
    out.append(box(-W / 2 + 40.0, W / 2 - 40.0, y - 14.0, y - 11.0, zp + H - 190.0, zp + H - 130.0, paint='white'))
    out += text_strokes("PHONE", 36.0, (0.0, y - 14.0, zp + H - 178.0), X, Z, (0.0, -1.0, 0.0), 2.5, 'bolt')
    return [("lineside phone cabinet", out)]


def yard_bucket(v):
    """A plain galvanised bucket with its wire handle (the fire bucket's shape, without the red and the lettering)."""
    out = fire_bucket((0.0, 0.0, 300.0 + 140.0), v, letters=False)
    out = [so.painted('galv') if getattr(so, 'paint', '') in ('bucket', 'fire') else so for so in out]
    return [("bucket", out)]


def _plank_box(x0, x1, y0, y1, z0, z1, rows, t=20.0, paint='wood', top=False):
    """A wooden crate's sides: planks run round, each its own solid with a little gap, on corner battens."""
    out = []
    h = (z1 - z0) / rows
    for k in range(rows):
        za, zb = z0 + k * h + 2.0, z0 + (k + 1) * h - 2.0
        out.append(box(x0, x1, y0, y0 + t, za, zb, paint=paint))
        out.append(box(x0, x1, y1 - t, y1, za, zb, paint=paint))
        out.append(box(x0, x0 + t, y0 + t, y1 - t, za, zb, paint=paint))
        out.append(box(x1 - t, x1, y0 + t, y1 - t, za, zb, paint=paint))
    out.append(box(x0 + t, x1 - t, y0 + t, y1 - t, z0, z0 + t, paint=paint))        # the floor
    for xa in (x0 - 16.0, x1):                                                         # end battens, as on real crates
        for ya in (y0, y1 - 60.0):
            out.append(box(xa, xa + 16.0, ya, ya + 60.0, z0, z1, paint=paint))
    return out


def _crate_lid(x0, x1, y0, y1, z, t=20.0, paint='wood'):
    out = []
    n = max(3, int((y1 - y0) / 110.0))
    w = (y1 - y0) / n
    for k in range(n):
        out.append(box(x0, x1, y0 + k * w + 2.0, y0 + (k + 1) * w - 2.0, z, z + t, paint=paint))
    for x in (x0 + 60.0, x1 - 120.0):
        out.append(box(x, x + 60.0, y0 + 5.0, y1 - 5.0, z - 16.0, z, paint=paint))     # battens under it
    return out


def yard_crate(v):
    """A wooden packing crate, long and low, its lid nailed on."""
    L, W, H = 1500.0, 560.0, 560.0
    out = _plank_box(-L / 2, L / 2, -W / 2, W / 2, 0.0, H, 5)
    out += _crate_lid(-L / 2 - 16.0, L / 2 + 16.0, -W / 2, W / 2, H)
    for x in (-L / 4, L / 4):                                                          # straps round the middle
        out.append(box(x - 25.0, x + 25.0, -W / 2 - 4.0, -W / 2, 20.0, H - 20.0, paint='wood'))
        out.append(box(x - 25.0, x + 25.0, W / 2, W / 2 + 4.0, 20.0, H - 20.0, paint='wood'))
    return [("crate", out)]


def yard_crate_lid(v):
    """A wooden crate with its lid off and laid beside it (two pieces, to print apart)."""
    L, W, H = 700.0, 600.0, 620.0
    box_ = _plank_box(-L / 2, L / 2, -W / 2, W / 2, 0.0, H, 4)
    lid = [so.mapped(lambda p: (p[0] + L + 150.0, p[1], p[2])) for so in _crate_lid(-L / 2, L / 2, -W / 2, W / 2, 16.0)]
    return [("crate (separate)", box_), ("crate lid (separate)", lid)]


def yard_bike_rack(v):
    """A tube bicycle rack: two end hoops and a top rail, with a row of loops to stand the front wheels in."""
    L, H = 1760.0, 700.0
    out = []
    r = max(19.0, _minr(v))
    for x in (-L / 2, L / 2):
        out.append(rod([(x, -60.0, 0.0), (x, -60.0, H - 60.0), (x, 0.0, H), (x, 60.0, H - 60.0), (x, 60.0, 0.0)], r, v,
                       'galv', bend=60.0))
    out.append(cyl((-L / 2, 0.0, H), (L / 2, 0.0, H), r, n=12, paint='galv'))
    out.append(cyl((-L / 2, 0.0, 120.0), (L / 2, 0.0, 120.0), r * 0.8, n=12, paint='galv'))
    n = 6
    for k in range(n):
        x = -L / 2 + (k + 1) * L / (n + 1)
        for s in (-1, 1):
            xs = x + s * 55.0
            out.append(rod([(xs, 0.0, H), (xs, -40.0, H - 60.0), (xs, -40.0, 220.0), (xs, 0.0, 120.0)], r * 0.6, v, 'galv',
                           bend=40.0))
    return [("bicycle rack", out)]


def _wheel(c, R, v, spokes=32, tyre=19.0, paint='steel'):
    """A bicycle wheel standing in the x-z plane at c: tyre, rim, hub and spokes."""
    out = []
    out.append(torus(c, Y, R - tyre, tyre, n_big=48, n_small=10, paint='rubber'))
    out.append(torus(c, Y, R - 2 * tyre - 4.0, 6.0, n_big=48, n_small=6, paint=paint))
    out.append(cyl((c[0], c[1] - 45.0, c[2]), (c[0], c[1] + 45.0, c[2]), 18.0, n=12, paint=paint))
    rs = max(1.6, _minr(v))
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        side = 38.0 if k % 2 else -38.0
        hub = (c[0] + 16.0 * math.cos(a + 0.5), c[1] + side, c[2] + 16.0 * math.sin(a + 0.5))
        rim = (c[0] + (R - 2 * tyre - 6.0) * math.cos(a), c[1], c[2] + (R - 2 * tyre - 6.0) * math.sin(a))
        out.append(cyl(hub, rim, rs, n=5, paint=paint))
    return out


def yard_bicycle(v):
    """An old roadster bicycle on its stand: wheels with spokes and mudguards, the frame, fork, handlebars,
    saddle, chain case, pedals and a lamp."""
    R = 340.0
    wb = 1120.0
    rear, front = (-wb / 2, 0.0, R), (wb / 2, 0.0, R)
    out = _wheel(rear, R, v) + _wheel(front, R, v)
    r = max(14.0, _minr(v))
    bb = (-70.0, 0.0, 290.0)                                                           # bottom bracket
    st = (-190.0, 0.0, 860.0)                                                          # seat lug
    ht0, ht1 = (380.0, 0.0, 640.0), (340.0, 0.0, 820.0)                               # head tube
    for a, b in ((bb, st), (st, ht1), (bb, ht0), (ht0, ht1)):
        out.append(cyl(a, b, r, n=10, paint='lampbody'))
    for s in (-1, 1):
        y = s * 45.0
        out.append(cyl((rear[0], y, R), (bb[0], s * 20.0, bb[2]), r * 0.7, n=8, paint='lampbody'))       # chain stays
        out.append(cyl((rear[0], y, R), (st[0], s * 15.0, st[2] - 40.0), r * 0.7, n=8, paint='lampbody'))  # seat stays
        out.append(cyl((ht0[0], s * 15.0, ht0[2]), (front[0], y, R), r * 0.75, n=8, paint='lampbody'))     # the fork
    out.append(cyl(st, (st[0] - 20.0, 0.0, st[2] + 120.0), r * 0.8, n=10, paint='chrome'))    # seat pillar
    sx, sz = st[0] - 20.0, st[2] + 130.0
    out.append(revolve([(0.0, 0.0), (10.0, 70.0), (40.0, 95.0), (60.0, 90.0)], axis_from=(sx - 110.0, 0.0, sz), axis=X, n=14,
                       paint='leather').mapped(lambda p: (p[0], p[1] * (1.0 if p[0] < sx - 60 else 1.0), sz + (p[2] - sz) * 0.45)))
    out.append(revolve([(0.0, 95.0), (150.0, 40.0), (190.0, 0.0)], axis_from=(sx - 50.0, 0.0, sz), axis=X, n=14,
                       paint='leather').mapped(lambda p: (p[0], p[1], sz + (p[2] - sz) * 0.45)))     # saddle
    out.append(cyl(ht1, (ht1[0] - 15.0, 0.0, ht1[2] + 90.0), r * 0.8, n=10, paint='chrome'))       # stem
    hx, hz = ht1[0] - 15.0, ht1[2] + 90.0
    out.append(rod([(hx - 160.0, -300.0, hz + 20.0), (hx, -250.0, hz), (hx, 250.0, hz),
                    (hx - 160.0, 300.0, hz + 20.0)], r * 0.75, v, 'chrome', bend=60.0))               # handlebars
    for s in (-1, 1):
        out.append(cyl((hx - 160.0, s * 300.0, hz + 20.0), (hx - 260.0, s * 310.0, hz + 25.0), r * 1.2, n=10, paint='rubber'))
    # mudguards: part rings over each wheel
    for c, a0, a1 in ((rear, math.radians(-10), math.radians(150)), (front, math.radians(20), math.radians(170))):
        out.append(torus(c, (0.0, -1.0, 0.0), R + 8.0, 12.0, n_big=40, n_small=8, a0=a0, a1=a1, paint='lampbody'))
    # chain wheel, chain case and pedals, on the bottom bracket axle
    out.append(cyl((bb[0], -80.0, bb[2]), (bb[0], 80.0, bb[2]), 13.0, n=10, paint='chrome'))
    out.append(cyl((bb[0], -40.0, bb[2]), (bb[0], -50.0, bb[2]), 100.0, n=24, paint='lampbody'))
    case = [(bb[0] + 110.0, bb[2] + 30.0), (rear[0], R + 55.0), (rear[0] - 60.0, R), (rear[0], R - 55.0), (bb[0] + 110.0, bb[2] - 110.0),
            (bb[0] - 100.0, bb[2] - 60.0), (bb[0] - 100.0, bb[2] + 60.0)]
    out.append(extrude(case, -62.0, -52.0, axes='xzy', paint='lampbody'))
    for s, a in ((-1, 0.4), (1, 0.4 + math.pi)):
        px, pz = bb[0] + 165.0 * math.cos(a), bb[2] + 165.0 * math.sin(a)
        out.append(box(min(bb[0], px) - 10.0, max(bb[0], px) + 10.0, s * 70.0 - 8.0, s * 70.0 + 8.0, min(bb[2], pz) - 10.0,
                       max(bb[2], pz) + 10.0, paint='chrome').mapped(lambda p: p))
        out.append(box(px - 45.0, px + 45.0, s * 70.0 + s * 8.0 - 50.0 * (s < 0), s * 70.0 + s * 8.0 + 50.0 * (s > 0),
                       pz - 12.0, pz + 12.0, paint='rubber'))
    # the stand under the back wheel and a lamp on the fork
    for s in (-1, 1):
        out.append(cyl((rear[0], s * 50.0, R), (rear[0] - 60.0, s * 90.0, 0.0), r * 0.6, n=8, paint='lampbody'))
    out.append(cyl((rear[0] - 70.0, -95.0, 8.0), (rear[0] - 50.0, 95.0, 8.0), r * 0.6, n=8, paint='lampbody'))
    out.append(revolve([(0.0, 0.0), (10.0, 45.0), (70.0, 50.0), (70.0, 0.0)], axis_from=(ht0[0] + 50.0, -60.0, ht0[2] - 20.0),
                       axis=X, n=16, paint='chrome'))
    out.append(cyl((ht0[0], -15.0, ht0[2] - 20.0), (ht0[0] + 50.0, -60.0, ht0[2] - 20.0), 8.0, n=8, paint='chrome'))
    return [("bicycle", out)]


def yard_hand_cart(v):
    """A two-wheeled wooden hand cart: a planked box body, big spoked wheels on an iron axle, the handles out
    front and a pair of legs to stand on."""
    L, W, Hb = 1150.0, 700.0, 330.0
    zf = 420.0
    R = 420.0
    out = []
    x0 = -L / 2
    out += _plank_box(x0, x0 + L, -W / 2, W / 2, zf, zf + Hb, 3, t=22.0)
    for s in (-1, 1):                                                                   # the side rails, on into handles
        out.append(box(x0 - 520.0, x0 + L, s * W / 2 - 25.0 * (s > 0), s * W / 2 + 25.0 * (s < 0) + 0.0, zf - 60.0, zf,
                       paint='wood'))
        out.append(cyl((x0 - 520.0, s * (W / 2 - 12.0), zf - 30.0), (x0 - 640.0, s * (W / 2 - 12.0), zf - 20.0), 22.0, n=10,
                       paint='wood'))
        out.append(box(x0 - 60.0, x0 - 20.0, s * W / 2 - 40.0 * (s > 0), s * W / 2 + 40.0 * (s < 0), 0.0, zf - 60.0,
                       paint='wood'))                                                   # legs
    out.append(cyl((x0 - 540.0, -W / 2 + 12.0, zf - 30.0), (x0 - 540.0, W / 2 - 12.0, zf - 30.0), 20.0, n=10, paint='wood'))
    xa = x0 + L * 0.62
    out.append(cyl((xa, -W / 2 - 110.0, R), (xa, W / 2 + 110.0, R), 20.0, n=12, paint='steel'))     # axle
    for s in (-1, 1):
        y = s * (W / 2 + 70.0)
        out.append(lathe([(R - 45.0, -30.0), (R, -30.0), (R, 30.0), (R - 45.0, 30.0)], n=40,
                         c=(0.0, 0.0, 0.0), paint='wood').mapped(lambda p, y=y: (xa + p[0], y + p[2], R + p[1])))
        out.append(lathe([(R, -24.0), (R + 8.0, -24.0), (R + 8.0, 24.0), (R, 24.0)], n=40,
                         paint='steel').mapped(lambda p, y=y: (xa + p[0], y + p[2], R + p[1])))   # iron tyre
        out.append(cyl((xa, y - 55.0, R), (xa, y + 55.0, R), 70.0, n=16, paint='wood'))            # hub
        for k in range(12):
            a = 2 * math.pi * k / 12
            out.append(sweep([(xa + 60.0 * math.cos(a), y, R + 60.0 * math.sin(a)),
                              (xa + (R - 40.0) * math.cos(a), y, R + (R - 40.0) * math.sin(a))], [17.0, 13.0], n=8, paint='wood'))
        out.append(box(xa - 40.0, xa + 40.0, s * W / 2 - 25.0 * (s > 0) - 0.0, s * (W / 2 + 25.0), R - 30.0, zf - 60.0,
                       paint='wood'))                                                   # axle block to the body
    return [("hand cart", out)]


def yard_rope(v):
    """A coil of rope, flaked down in a loose stack of turns, the end lying out across the top."""
    r = max(14.0, _minr(v))
    pts = []
    turns = 4.6
    N = 260
    for i in range(N + 1):
        t = i / N
        a = 2 * math.pi * turns * t
        layer = t * turns
        R = 190.0 - 22.0 * (layer % 1.0 > 0.5) * 0.0 - 4.0 * layer
        z = r + 2.0 * r * 0.85 * (layer - (layer % 1.0)) + 2.0 * r * 0.85 * (layer % 1.0)
        pts.append((R * math.cos(a), R * math.sin(a), z))
    pts.append((pts[-1][0] + 60.0, pts[-1][1] + 120.0, pts[-1][2] - 5.0))
    pts.append((pts[-1][0] + 60.0, pts[-1][1] + 160.0, r))
    out = [sweep(pts, [r] * len(pts), n=10, paint='canvas')]
    return [("rope coil", out)]


def yard_tyre(v):
    """A lorry tyre lying flat: the rounded tyre with tread blocks round it and the bead hole in the middle."""
    Ro, Ri, w = 440.0, 255.0, 240.0
    prof = []
    for i in range(13):
        a = -math.pi / 2 + math.pi * i / 12
        prof.append((Ro - 60.0 + 60.0 * math.cos(a), w / 2 + w / 2 * math.sin(a)))
    prof += [(Ri + 20.0, w - 30.0), (Ri, w - 40.0), (Ri, 40.0), (Ri + 20.0, 30.0)]
    prof = [(r, z) for r, z in prof]
    n = 48
    out = [lathe(prof, n=n, paint='rubber')]
    blocks = 40
    for k in range(blocks):
        a = 2 * math.pi * k / blocks
        ca, sa = math.cos(a), math.sin(a)
        for z0, z1, off in ((30.0, 110.0, 0.0), (130.0, 210.0, 0.5)):
            aa = a + off * 2 * math.pi / blocks
            c, s_ = math.cos(aa), math.sin(aa)
            out.append(box(-1.0, 13.0, -22.0, 22.0, z0, z1, paint='rubber').mapped(
                lambda p, c=c, s_=s_: ((Ro - 4.0 + p[0]) * c - p[1] * s_, (Ro - 4.0 + p[0]) * s_ + p[1] * c, p[2])))
    return [("lorry tyre", out)]


def yard_water_pump(v, small=False):
    """A cast-iron village water pump: the fluted column on its base, the spout with its bucket hook, and the
    long curved handle (or the smaller yard pump on a stone)."""
    k = 0.7 if small else 1.0
    H = 1150.0 * k
    n = 20
    out = []
    if small:
        out.append(box(-260.0, 260.0, -260.0, 260.0, 0.0, 180.0, paint='concrete'))
        z0 = 180.0
    else:
        z0 = 0.0
    out.append(revolve([(0.0, 120.0 * k), (40.0 * k, 110.0 * k), (60.0 * k, 75.0 * k), (H * 0.55, 62.0 * k), (H * 0.6, 85.0 * k),
                        (H * 0.62, 85.0 * k), (H * 0.65, 64.0 * k), (H * 0.86, 64.0 * k), (H * 0.9, 80.0 * k),
                        (H * 0.95, 72.0 * k), (H, 50.0 * k), (H + 30.0 * k, 0.0)], axis_from=(0.0, 0.0, z0), axis=Z, n=n,
                       paint='oldgreen'))
    for kk in range(8):                                                                # flutes up the column
        a = 2 * math.pi * kk / 8
        out.append(cyl((63.0 * k * math.cos(a), 63.0 * k * math.sin(a), z0 + 100.0 * k),
                       (60.0 * k * math.cos(a), 60.0 * k * math.sin(a), z0 + H * 0.52), 7.0 * k, n=6, paint='oldgreen'))
    zs = z0 + H * 0.74
    out.append(rod([(0.0, 0.0, zs), (-200.0 * k, 0.0, zs + 10.0 * k), (-260.0 * k, 0.0, zs - 50.0 * k)], 32.0 * k, v, 'oldgreen',
                   bend=60.0 * k))                                                     # spout
    out.append(revolve([(0.0, 40.0 * k), (25.0 * k, 36.0 * k), (25.0 * k, 0.0)], axis_from=(-260.0 * k, 0.0, zs - 50.0 * k),
                       axis=(0, 0, -1), n=14, paint='oldgreen'))
    zh = z0 + H + 10.0 * k
    out.append(box(-20.0 * k, 20.0 * k, -38.0 * k, 38.0 * k, zh - 40.0 * k, zh + 40.0 * k, paint='oldgreen'))   # the pivot
    out.append(cyl((0.0, -45.0 * k, zh), (0.0, 45.0 * k, zh), 12.0 * k, n=10, paint='steel'))
    hpts = [(0.0, 0.0, zh)]
    for i in range(1, 9):
        t = i / 8
        hpts.append((260.0 * k * t + 120.0 * k * t * t, 0.0, zh + 120.0 * k * math.sin(math.pi * t * 0.6) - 260.0 * k * t * t))
    out.append(sweep(hpts, [20.0 * k] + [18.0 * k] * 6 + [22.0 * k, 24.0 * k], n=10, paint='oldgreen'))
    # a rounded knob on the end of the handle (2.4: it used to taper to a point that wouldn't print)
    dn = v_norm(v_sub(hpts[-1], hpts[-2]))
    out.append(revolve([(-2.0 * k, 24.0 * k), (8.0 * k, 26.0 * k), (20.0 * k, 21.0 * k), (28.0 * k, 12.0 * k),
                        (31.0 * k, 0.0)], axis_from=hpts[-1], axis=dn, n=10, paint='oldgreen'))
    return [("water pump", out)]


def yard_broom(v):
    """A yard broom: the stiff bristle head on its stock, the long handle and its stay."""
    out = [box(-230.0, 230.0, -35.0, 35.0, 90.0, 140.0, paint='wood')]                # stock
    out.append(box(-225.0, 225.0, -30.0, 30.0, 0.0, 92.0, paint='coal'))               # bristles
    for k in range(-10, 11):
        out.append(box(k * 21.0 - 4.0, k * 21.0 + 4.0, -32.0, -29.0, 2.0, 92.0, paint='coal'))
    r = max(14.0, _minr(v))
    top = (0.0, -380.0, 1250.0)
    out.append(cyl((0.0, 0.0, 130.0), top, r, n=12, paint='wood'))
    out.append(rod([(-150.0, 0.0, 140.0), (0.0, -90.0, 420.0), (150.0, 0.0, 140.0)], r * 0.45, v, 'steel', bend=30.0))
    return [("yard broom", out)]


def yard_tool_box_wood(v):
    """A carpenter's wooden tool box: an open tote with sloping ends and a round handle rail along the middle."""
    L, W, H = 640.0, 260.0, 150.0
    out = [box(-L / 2, L / 2, -W / 2, W / 2, 0.0, 15.0, paint='wood')]
    for s in (-1, 1):
        out.append(box(-L / 2, L / 2, s * W / 2 - 15.0 * (s > 0), s * W / 2 + 15.0 * (s < 0), 15.0, H, paint='wood'))
        end = [(-W / 2, 15.0), (W / 2, 15.0), (W / 2, H), (30.0, 330.0), (-30.0, 330.0), (-W / 2, H)]
        x = s * (L / 2 - 9.0)
        out.append(extrude(end, x - 9.0, x + 9.0, axes='yzx', paint='wood'))
    out.append(cyl((-L / 2 + 10.0, 0.0, 290.0), (L / 2 - 10.0, 0.0, 290.0), max(16.0, _minr(v)), n=12, paint='wood'))
    out.append(box(-L / 2 + 40.0, L / 2 - 40.0, -7.0, 7.0, 15.0, 150.0, paint='wood'))     # the divider
    return [("wooden tool box", out)]


GAS_LITRES = [("6 litre", 6.0), ("13 litre (camping)", 13.0), ("26 litre (patio)", 26.0), ("27 litre (13 kg)", 27.0),
              ("47 litre (19 kg)", 47.0), ("112 litre (47 kg)", 112.0)]


def yard_gas_bottle(v):
    """A gas bottle made to hold the litres asked for: the welded body with its shroud round the valve and
    the foot ring, sized so the water it holds matches."""
    L = max(1.0, float(v.get('gas_litres', 27.0) or 27.0))
    # a 27 litre bottle is about 305 across and 575 high (the body itself about 450): keep that shape
    s = (L / 27.0) ** (1.0 / 3.0)
    R, Hb = 152.0 * s, 450.0 * s
    out = []
    n = 32
    foot = 70.0 * s
    prof = [(0.0, R * 0.8)]
    prof.append((foot, R * 0.8))
    prof.append((foot, R))
    prof.append((foot + Hb - 0.6 * R, R))
    for i in range(1, 8):
        a = (math.pi / 2) * i / 7
        prof.append((foot + Hb - 0.6 * R + 0.6 * R * math.sin(a), R * math.cos(a) * 0.92 + R * 0.08 * (i < 7)))
    out.append(revolve([(z, r) for z, r in prof[:-1]] + [(prof[-1][0], 0.0)], axis=Z, n=n, paint='gasbottle'))
    out.append(lathe([(R * 0.78, 4.0), (R * 0.82, 4.0), (R * 0.82, foot + 10.0), (R * 0.78, foot + 10.0)], n=n,
                     paint='gasbottle'))                                                # foot ring (one with the body)
    out.append(lathe([(R - 2.0, foot + Hb * 0.5 - 6.0), (R + 3.0, foot + Hb * 0.5 - 6.0), (R + 3.0, foot + Hb * 0.5 + 6.0),
                      (R - 2.0, foot + Hb * 0.5 + 6.0)], n=n, paint='gasbottle'))     # the weld seam
    zt = foot + Hb
    rs = R * 0.55
    hs = 130.0 * max(0.7, s)
    ring = [(rs - 8.0, zt - 30.0), (rs, zt - 30.0), (rs, zt + hs), (rs - 8.0, zt + hs)]
    out.append(lathe(ring, n=n, paint='gasbottle'))                                     # the shroud
    out.append(cyl((0.0, 0.0, zt - 20.0), (0.0, 0.0, zt + hs * 0.6), 18.0 * max(0.8, s), n=12, paint='brass'))
    out.append(cyl((0.0, 0.0, zt + hs * 0.5), (0.0, 50.0 * max(0.8, s), zt + hs * 0.5), 10.0, n=10, paint='brass'))
    out.append(cyl((0.0, 0.0, zt + hs * 0.6), (0.0, 0.0, zt + hs * 0.7), 30.0 * max(0.8, s), n=14, paint='brass'))
    return [("gas bottle %g litre" % L, out)]


YARD_BUILDERS.update({
    'coalsack': yard_coal_sack, 'oiltank': yard_oil_tank, 'barrel_open': yard_barrel,
    'barrel_shut': lambda v: yard_barrel(v, open_top=False), 'phonecab': yard_phone_cabinet, 'bucket': yard_bucket,
    'crate_long': yard_crate, 'crate_lid': yard_crate_lid, 'bikerack': yard_bike_rack, 'bicycle': yard_bicycle,
    'handcart': yard_hand_cart, 'rope': yard_rope, 'tyre': yard_tyre, 'waterpump': yard_water_pump,
    'waterpump_small': lambda v: yard_water_pump(v, small=True), 'broom': yard_broom, 'toolbox_wood': yard_tool_box_wood,
    'gasbottle1': yard_gas_bottle,
})


# ---------------------------------------------------------------------------
# Plant room and generators
# ---------------------------------------------------------------------------
def plate_hx(v, P):
    """A plate heat exchanger: fixed and pressure frame plates, the pack of plates between them, carrying
    and guide bars, the tie bolts and the four flanged connections, on its support foot."""
    F2 = P['F2']
    W = max(320.0, 2.6 * P['F'])
    H = W * 2.4
    tf = max(40.0, 0.12 * W)
    npl = max(30, int(W / 6.0))
    pack = npl * 3.2
    zb = 120.0
    out = []
    x0 = 0.0
    out.append(box(x0, x0 + tf, -W / 2, W / 2, zb, zb + H, paint='pumpblue'))          # fixed frame plate
    xp = x0 + tf
    out.append(box(xp - 1.0, xp + pack + 3.0, -W / 2 + 22.0, W / 2 - 22.0, zb - 8.0, zb + H + 8.0, paint='steel'))   # the plate pack
    for k in range(0, npl, 2):                                                        # the plates' edges showing
        out.append(box(xp + k * 3.2, xp + k * 3.2 + 2.6, -W / 2 + 18.0, W / 2 - 18.0, zb + 70.0, zb + H - 70.0,
                       paint='chrome'))
    xq = xp + pack + 2.0
    out.append(box(xq, xq + tf, -W / 2, W / 2, zb, zb + H, paint='pumpblue'))          # pressure plate
    Lb = (xq + tf) + 0.6 * W
    out.append(box(x0, Lb, -0.06 * W, 0.06 * W, zb + H - 10.0, zb + H + 0.1 * W, paint='steel'))   # carrying bar
    out.append(box(x0, Lb, -0.05 * W, 0.05 * W, zb - 10.0, zb + 0.06 * W, paint='steel'))         # guide bar
    out.append(box(Lb - 0.1 * W, Lb, -0.25 * W, 0.25 * W, 0.0, zb + H + 0.1 * W, paint='pumpblue'))  # the support column
    out.append(box(x0 - 30.0, x0 + tf + 30.0, -W / 2, W / 2, 0.0, zb, paint='pumpblue'))
    for sy in (-1, 1):                                                                # tie bolts
        for zz in (zb + 0.25 * H, zb + 0.5 * H, zb + 0.75 * H):
            y = sy * (W / 2 + 10.0)
            out.append(cyl((x0 - 40.0, y, zz), (xq + tf + 60.0, y, zz), 14.0, n=10, paint='bolt', up0=Z))
            for xx in (x0 - 28.0, xq + tf):
                out.append(hexagon((xx, y, zz), (xx + 28.0, y, zz), 46.0, paint='bolt', up0=Z))
    for yy, zz in ((-W * 0.28, zb + H * 0.85), (W * 0.28, zb + H * 0.85), (-W * 0.28, zb + H * 0.15),
                   (W * 0.28, zb + H * 0.15)):                                       # the four connections
        out.append(nozzle((x0 + 5.0, yy, zz), (-1.0, 0.0, 0.0), P, 0.6 * F2 + 120.0, paint='steel'))
    return [("plate heat exchanger", out)]


def expansion_vessel(v, P):
    """A red expansion vessel standing on its feet, with its connection, isolating valve and air valve."""
    D = float(v.get('eq_d', 600.0))
    Hh = float(v.get('eq_l', 900.0))
    R = D / 2.0
    lh = 180.0
    dd = 0.22 * D
    st = [(lh, 0.0)]
    for i in range(1, 9):
        a = (math.pi / 2) * (1 - i / 8.0)
        st.append((lh + dd * (1 - math.sin(a)), R * math.cos(a)))
    top0 = lh + dd + Hh
    st += [(lh + dd + Hh * 0.48, R), (lh + dd + Hh * 0.48, R + 8.0), (lh + dd + Hh * 0.52, R + 8.0),
           (lh + dd + Hh * 0.52, R)]                                                  # the welded band
    for i in range(0, 9):
        a = (math.pi / 2) * i / 8.0
        st.append((top0 + dd * math.sin(a), R * math.cos(a) if i < 8 else 0.0))
    out = [revolve(st, axis=Z, n=40, paint='bucket')]
    for k in range(3):                                                                # feet
        a = 2 * math.pi * k / 3
        p = (R * 0.6 * math.cos(a), R * 0.6 * math.sin(a))
        out.append(box_c((p[0], p[1], (lh + dd * 0.5) / 2), 50.0, 50.0, lh + dd * 0.5, paint='steel'))
        out.append(box_c((p[0], p[1], 5.0), 110.0, 110.0, 10.0, paint='steel'))
    out.append(cyl((0, 0, lh + 10.0), (0, 0, 40.0), 18.0, n=10, paint='brass'))        # connection at the bottom
    out.append(cyl((0, 0, 80.0), (R + 120.0, 0, 80.0), 18.0, n=10, paint='brass'))
    out.append(box_c((R * 0.6, 0, 80.0), 50.0, 50.0, 50.0, paint='brass'))            # isolating valve
    out.append(box(R * 0.6 - 4.0, R * 0.6 + 4.0, 0.0, 70.0, 105.0, 115.0, paint='wheel'))
    out.append(cyl((0, 0, top0 + dd - 10.0), (0, 0, top0 + dd + 30.0), 12.0, n=8, paint='brass'))  # air valve
    out.append(revolve([(0.0, 16.0), (16.0, 16.0), (16.0, 0.0)], axis_from=(0.0, 0.0, top0 + dd + 30.0), axis=Z, n=6,
                       paint='rubber', phase=0.0))
    return [("expansion vessel", out)]


def _engine_block(at, L, W, H, paint, cyl_n=2):
    """A simple engine: crankcase, cylinders with finned barrels and rocker covers."""
    x0, y0, z0 = at
    out = [box(x0, x0 + L, y0 - W / 2, y0 + W / 2, z0, z0 + H * 0.5, paint=paint)]
    for k in range(cyl_n):
        cx = x0 + L * (k + 0.5) / cyl_n
        st = []
        for f in range(6):
            zz = z0 + H * 0.5 + f * H * 0.06
            st += [(zz, W * 0.32), (zz, W * 0.4), (zz + H * 0.025, W * 0.4), (zz + H * 0.025, W * 0.32)]
        st += [(z0 + H * 0.88, W * 0.32), (z0 + H * 0.88, 0.0)]
        out.append(revolve(st, axis_from=(cx, y0, 0.0), axis=Z, n=20, paint=paint))
        out.append(box_c((cx, y0, z0 + H * 0.93), W * 0.6, W * 0.55, H * 0.1, paint=paint))
    return out


def generator(v, kind):
    out = []
    if kind == 'gen_portable':
        # a modern open-frame portable: tube frame, engine with recoil starter and fuel tank, alternator and
        # control panel with sockets, wheels and a handle
        L, W, H = 700.0, 520.0, 560.0
        tr = max(14.0, _minr(v))
        fr = [(-L / 2, -W / 2, 40.0), (L / 2, -W / 2, 40.0), (L / 2, -W / 2, H), (-L / 2, -W / 2, H)]
        for sy in (-1, 1):
            pts = [(x, sy * W / 2, z) for x, _y, z in fr] + [(fr[0][0], sy * W / 2, fr[0][2] + 1.0)]
            out.append(rod(pts, tr, v, 'rubber', bend=60.0, n=10))
        for x, z in ((-L / 2, 40.0), (L / 2, 40.0), (-L / 2, H), (L / 2, H)):
            out.append(cyl((x, -W / 2, z), (x, W / 2, z), tr, n=10, paint='rubber', up0=Z))
        out.append(box(-L / 2 + 40.0, L / 2 - 40.0, -W / 2 + 40.0, W / 2 - 40.0, 40.0, 70.0, paint='rubber'))
        out.append(box(-L * 0.42, L * 0.05, -W * 0.38, W * 0.38, 68.0, 402.0, paint='genyellow'))     # engine
        out.append(cyl((-L * 0.42, 0.0, 240.0), (-L * 0.48, 0.0, 240.0), 110.0, n=24, paint='rubber'))  # starter
        out.append(box(-L * 0.4, L * 0.4, -W * 0.4, W * 0.4, 400.0, 520.0, paint='genyellow'))     # fuel tank
        out.append(revolve([(520.0, 45.0), (545.0, 45.0), (545.0, 0.0)], axis_from=(L * 0.1, 0.0, 0.0), axis=Z, n=16,
                           paint='rubber'))
        out.append(cyl((L * 0.03, 0.0, 230.0), (L * 0.4, 0.0, 230.0), 150.0, n=28, paint='rubber'))   # alternator
        out.append(box(L * 0.04, L * 0.4, W * 0.26, W * 0.42, 68.0, 380.0, paint='steel'))            # panel
        for k, col in enumerate(('pumpblue', 'genyellow', 'pumpblue')):
            out.append(cyl((L * 0.15 + k * 80.0, W * 0.42, 280.0), (L * 0.15 + k * 80.0, W * 0.42 + 30.0, 280.0), 32.0,
                           n=14, paint=col, up0=Z))
        for sy in (-1, 1):
            out.append(torus((L / 2 - 30.0, sy * (W / 2 + 40.0), 90.0), Y, 70.0, 22.0, n_big=24, n_small=8,
                             paint='rubber'))
            out.append(cyl((L / 2 - 30.0, sy * (W / 2 + 20.0), 90.0), (L / 2 - 30.0, sy * (W / 2 + 60.0), 90.0), 55.0,
                           n=16, paint='steel', up0=Z))
            out.append(box_c((L / 2 - 30.0, sy * (W / 2 - 5.0), 62.0), 50.0, 40.0, 70.0, paint='steel'))   # axle bracket
        out.append(cyl((L / 2 - 30.0, -W / 2 - 60.0, 90.0), (L / 2 - 30.0, W / 2 + 60.0, 90.0), 20.0, n=12, paint='steel',
                       up0=Z))
        out.append(rod([(-L / 2, -W / 2, H), (-L / 2 - 180.0, -W / 2, H + 60.0), (-L / 2 - 180.0, W / 2, H + 60.0),
                        (-L / 2, W / 2, H)], tr, v, 'rubber', bend=50.0))
        for sy in (-1, 1):
            out.append(box_c((-L / 2 + 40.0, sy * (W / 2 - 30.0), 20.0), 60.0, 60.0, 40.0, paint='rubber'))
        return [("portable generator", out)]
    if kind == 'gen_canopy':
        # a canopied diesel set: the sound-proofed box on its fuel-tank base, doors with handles, louvres,
        # exhaust out of the roof, lifting eyes and the control panel window
        L, W, H = 2600.0, 1100.0, 1500.0
        out.append(box(-L / 2, L / 2, -W / 2, W / 2, 0.0, 300.0, paint='rubber'))          # base / fuel tank
        out.append(box(-L / 2 + 20.0, L / 2 - 20.0, -W / 2 + 20.0, W / 2 - 20.0, 300.0, 300.0 + H, paint='genyellow'))
        out.append(box(-L / 2, L / 2, -W / 2, W / 2, 300.0 + H, 340.0 + H, paint='genyellow'))
        for sy in (-1, 1):
            yf = sy * (W / 2 - 20.0)
            lo, hi = sorted((yf, yf + sy * 6.0))
            for k in range(3):                                                         # doors
                x = -L / 2 + 250.0 + k * 750.0
                out.append(box(x, x + 650.0, lo, hi, 400.0, 1650.0, paint='genyellow'))
                out.append(box(x + 560.0, x + 600.0, min(hi, lo) - (0 if sy > 0 else 20.0),
                               max(hi, lo) + (20.0 if sy > 0 else 0.0), 950.0, 1100.0, paint='rubber'))
            for z in range(500, 1500, 60):                                              # louvres at the end
                out.append(box(L / 2 - 20.0, L / 2 + 10.0, -W / 2 + 120.0, W / 2 - 120.0, z, z + 25.0, paint='rubber'))
        out.append(box(-L / 2 - 6.0, -L / 2 + 20.0, -250.0, 250.0, 900.0, 1250.0, paint='glass'))  # panel window
        out.append(cyl((L * 0.3, 0.0, 340.0 + H), (L * 0.3, 0.0, 340.0 + H + 350.0), 70.0, n=16, paint='rubber'))
        out.append(revolve([(0.0, 90.0), (40.0, 90.0), (40.0, 0.0)], axis_from=(L * 0.3, 0.0, 340.0 + H + 330.0), axis=Z,
                           n=16, paint='rubber'))
        for x in (-L / 2 + 150.0, L / 2 - 150.0):
            for sy in (-1, 1):
                out.append(torus((x, sy * (W / 2 - 100.0), 340.0 + H + 50.0), X, 45.0, max(12.0, _minr(v)), n_big=16,
                                 n_small=6, paint='steel'))
        return [("canopied diesel generator", out)]
    if kind == 'gen_vintage':
        # an old stationary engine generating set on its skid: a two cylinder engine with big flywheel, the
        # dynamo coupled to it, the radiator and fuel tank, on timber bearers
        out.append(box(-1200.0, 1200.0, -350.0, -250.0, 0.0, 150.0, paint='wood'))
        out.append(box(-1200.0, 1200.0, 250.0, 350.0, 0.0, 150.0, paint='wood'))
        out.append(box(-1150.0, 1150.0, -380.0, 380.0, 150.0, 260.0, paint='steel'))       # the skid
        out += _engine_block((-900.0, 0.0, 260.0), 700.0, 480.0, 900.0, 'oldgreen', cyl_n=2)
        # the flywheel and its spokes, between engine and dynamo
        fx = -150.0
        out.append(torus((fx, 0.0, 600.0), X, 330.0, 45.0, n_big=40, n_small=10, paint='oldgreen'))
        out.append(cyl((fx - 50.0, 0.0, 600.0), (fx + 50.0, 0.0, 600.0), 90.0, n=20, paint='oldgreen', up0=Z))
        for k in range(6):
            a = 2 * math.pi * k / 6
            d = (0.0, math.cos(a), math.sin(a))
            out.append(cyl(v_add((fx, 0.0, 600.0), v_mul(d, 80.0)), v_add((fx, 0.0, 600.0), v_mul(d, 300.0)), 22.0, n=8,
                           paint='oldgreen'))
        out.append(cyl((-200.0, 0.0, 600.0), (fx + 60.0, 0.0, 600.0), 40.0, n=12, paint='steel', up0=Z))
        # the dynamo: a big drum with end bells and cooling grille, on feet
        st = [(100.0, 0.0), (100.0, 220.0), (130.0, 270.0)]
        for k in range(10):
            x = 160.0 + k * 55.0
            st += [(x, 270.0), (x, 282.0), (x + 15.0, 282.0), (x + 15.0, 270.0)]
        st += [(730.0, 270.0), (760.0, 220.0), (800.0, 200.0), (800.0, 0.0)]
        out.append(revolve(st, axis_from=(0.0, 0.0, 600.0), axis=X, n=40, paint='dynamo', up0=Z))
        out.append(box(150.0, 750.0, -260.0, 260.0, 260.0, 380.0, paint='dynamo'))
        out.append(box(350.0, 550.0, -120.0, 120.0, 860.0, 960.0, paint='rubber'))       # terminal box
        out.append(revolve([(800.0, 150.0), (860.0, 150.0), (860.0, 0.0)], axis_from=(0.0, 0.0, 600.0), axis=X, n=24,
                           paint='chrome', up0=Z))
        # radiator at the front, fuel tank above the engine, exhaust pipe and silencer
        out.append(box(-1150.0, -1000.0, -320.0, 320.0, 260.0, 1250.0, paint='oldgreen'))
        for z in range(320, 1200, 40):
            out.append(box(-1160.0, -1150.0, -280.0, 280.0, z, z + 14.0, paint='rubber'))
        out.append(cyl((-800.0, 0.0, 1290.0), (-350.0, 0.0, 1290.0), 150.0, n=24, paint='oldgreen'))
        out.append(rod([(-420.0, 100.0, 1000.0), (-500.0, 400.0, 1100.0), (-500.0, 400.0, 1600.0)], 35.0, v, 'rust',
                       bend=80.0))
        out.append(cyl((-500.0, 400.0, 1400.0), (-500.0, 400.0, 1650.0), 80.0, n=16, paint='rust'))
        return [("vintage generating set", out)]
    if kind == 'gen_old_portable':
        # an old portable on iron wheels and a drawbar: single cylinder engine, dynamo, tank on top, tube frame
        tr = max(16.0, _minr(v))
        L, W = 1400.0, 700.0
        out.append(box(-L / 2, L / 2, -W / 2, W / 2, 330.0, 400.0, paint='steel'))       # chassis
        for x in (-L * 0.3, L * 0.3):
            out.append(cyl((x, -W / 2 - 120.0, 260.0), (x, W / 2 + 120.0, 260.0), 25.0, n=10, paint='steel', up0=Z))
            for sy in (-1, 1):
                out.append(box_c((x, sy * (W / 2 - 40.0), 300.0), 70.0, 50.0, 110.0, paint='steel'))   # axle brackets
            for sy in (-1, 1):
                y = sy * (W / 2 + 70.0)
                out.append(torus((x, y, 260.0), Y, 230.0, 30.0, n_big=36, n_small=8, paint='rust'))
                out.append(cyl((x, y - 30.0, 260.0), (x, y + 30.0, 260.0), 70.0, n=16, paint='rust', up0=Z))
                for k in range(8):
                    a = 2 * math.pi * k / 8
                    d = (math.cos(a), 0.0, math.sin(a))
                    out.append(cyl(v_add((x, y, 260.0), v_mul(d, 60.0)), v_add((x, y, 260.0), v_mul(d, 210.0)), 14.0,
                                   n=6, paint='rust'))
        out.append(rod([(-L / 2, 0.0, 365.0), (-L / 2 - 600.0, 0.0, 300.0)], 30.0, v, 'steel'))
        out.append(torus((-L / 2 - 650.0, 0.0, 300.0), Z, 50.0, 18.0, n_big=16, n_small=6, paint='steel'))
        out += _engine_block((-500.0, 0.0, 400.0), 420.0, 420.0, 800.0, 'oldgreen', cyl_n=1)
        out.append(torus((-40.0, 0.0, 700.0), X, 250.0, 35.0, n_big=32, n_small=8, paint='oldgreen'))
        out.append(cyl((-95.0, 0.0, 700.0), (60.0, 0.0, 700.0), 70.0, n=16, paint='oldgreen', up0=Z))
        for k in range(6):                                                               # flywheel spokes
            a = 2 * math.pi * k / 6
            d = (0.0, math.cos(a), math.sin(a))
            out.append(cyl(v_add((-40.0, 0.0, 700.0), v_mul(d, 60.0)), v_add((-40.0, 0.0, 700.0), v_mul(d, 235.0)), 16.0,
                           n=8, paint='oldgreen'))
        out.append(revolve([(50.0, 0.0), (50.0, 190.0), (80.0, 220.0), (500.0, 220.0), (530.0, 190.0), (530.0, 0.0)],
                           axis_from=(0.0, 0.0, 700.0), axis=X, n=32, paint='dynamo', up0=Z))
        out.append(box(100.0, 480.0, -150.0, 150.0, 395.0, 520.0, paint='dynamo'))         # its feet
        out.append(box(-450.0, 450.0, -250.0, 250.0, 1175.0, 1490.0, paint='oldgreen'))    # tank
        for x in (-300.0, 300.0):                                                          # straps to the frame
            out.append(box(x - 30.0, x + 30.0, -W / 2, W / 2, 1470.0, 1500.0, paint='steel'))
        for x in (-600.0, 600.0):                                                          # tube frame
            out.append(rod([(x, -W / 2, 400.0), (x, -W / 2, 1500.0), (x, W / 2, 1500.0), (x, W / 2, 400.0)], tr, v,
                           'steel', bend=60.0))
        for sy in (-1, 1):
            out.append(cyl((-600.0, sy * W / 2, 1500.0), (600.0, sy * W / 2, 1500.0), tr, n=10, paint='steel', up0=Z))
        return [("old portable generator", out)]
    return []


MORE_BUILDERS = {'platehx': plate_hx, 'expvessel': expansion_vessel}
GEN_KINDS = ('gen_portable', 'gen_canopy', 'gen_vintage', 'gen_old_portable')


# ---------------------------------------------------------------------------
# Workshop: pallets, jacks, cans and tool boxes
# ---------------------------------------------------------------------------
def yard_pallet(v):
    """A 1200 x 1000 wooden pallet: top deck boards, three stringer boards on nine blocks, bottom boards,
    with nail heads on the top boards."""
    L, W = 1200.0, 1000.0
    out = []
    bt, bh = 145.0, 78.0                         # block size and height
    for x in (-L / 2 + bt / 2, 0.0, L / 2 - bt / 2):
        out.append(box(x - 50.0, x + 50.0, -W / 2, W / 2, 0.0, 22.0, paint='wood'))   # bottom boards
        for y in (-W / 2 + 50.0, 0.0, W / 2 - 50.0):
            out.append(box(x - bt / 2, x + bt / 2, y - 50.0, y + 50.0, 22.0, 22.0 + bh, paint='wood'))   # blocks
    for y in (-W / 2 + 50.0, 0.0, W / 2 - 50.0):
        out.append(box(-L / 2, L / 2, y - 50.0, y + 50.0, 22.0 + bh, 44.0 + bh, paint='wood'))   # stringer boards
    n = 7
    for k in range(n):                                                                       # top deck boards
        x = -L / 2 + 50.0 + k * (L - 100.0) / (n - 1)
        w = 100.0 if k in (0, n - 1) else 85.0
        out.append(box(x - w / 2, x + w / 2, -W / 2, W / 2, 44.0 + bh, 66.0 + bh, paint='wood'))
        for y in (-W / 2 + 30.0, -W / 2 + 70.0, -20.0, 20.0, W / 2 - 70.0, W / 2 - 30.0):
            out.append(cyl((x, y, 65.0 + bh), (x, y, 67.5 + bh), 4.5, n=6, paint='steel'))
    return [("pallet", out)]


def yard_trolley_jack(v):
    """A trolley jack: the low chassis on its wheels and swivel casters, the lifting arm with its saddle,
    the ram and the long handle."""
    L, W = 650.0, 300.0
    out = []
    for sy in (-1, 1):
        side = [(-L / 2, 60.0), (L / 2, 60.0), (L / 2, 120.0), (-L / 2 + 120.0, 170.0), (-L / 2, 170.0)]
        out.append(extrude(side, sy * W / 2 - 3.0, sy * W / 2 + 3.0, axes='xzy', paint='pumpred'))
    out.append(box(-L / 2, -L / 2 + 140.0, -W / 2, W / 2, 60.0, 170.0, paint='pumpred'))     # the pump end
    out.append(box(-L / 2 + 20.0, L / 2 - 20.0, -W / 2 + 6.0, W / 2 - 6.0, 60.0, 70.0, paint='pumpred'))
    # wheels at the front, swivel casters at the back
    for sy in (-1, 1):
        out.append(cyl((L / 2 - 60.0, sy * (W / 2 - 2.0), 50.0), (L / 2 - 60.0, sy * (W / 2 + 34.0), 50.0), 50.0, n=20,
                       paint='rubber', up0=Z))
        out.append(cyl((-L / 2 + 60.0, sy * (W / 2 - 40.0), 35.0), (-L / 2 + 60.0, sy * (W / 2 - 10.0), 35.0), 35.0,
                       n=16, paint='rubber', up0=Z))
        out.append(box_c((-L / 2 + 60.0, sy * (W / 2 - 25.0), 62.0), 50.0, 40.0, 24.0, paint='steel'))
    # the lifting arm, raised a little, with its round saddle
    a = math.radians(18)
    p0 = (-L / 2 + 160.0, 0.0, 120.0)
    p1 = (L / 2 - 40.0, 0.0, 120.0 + (L - 200.0) * math.sin(a))
    out.append(sweep([p0, p1], [32.0, 32.0], n=4, paint='pumpred', phase=math.pi / 4, up0=Z))
    out.append(revolve([(0.0, 55.0), (25.0, 55.0), (25.0, 60.0), (35.0, 60.0), (35.0, 0.0)], axis_from=v_add(p1, (0, 0, 10.0)),
                       axis=Z, n=24, paint='steel'))
    out.append(cyl((-L / 2 + 90.0, 0.0, 120.0), (-L / 2 + 200.0, 0.0, 230.0), 30.0, n=14, paint='chrome'))   # the ram
    # the handle socket and handle, sloping up and back
    out.append(cyl((-L / 2 + 40.0, 0.0, 170.0), (-L / 2 + 40.0, 0.0, 230.0), 26.0, n=12, paint='pumpred'))
    hr = max(13.0, _minr(v))
    out.append(rod([(-L / 2 + 40.0, 0.0, 220.0), (-L / 2 - 650.0, 0.0, 900.0)], hr, v, 'steel'))
    out.append(cyl((-L / 2 - 600.0, 0.0, 850.0), (-L / 2 - 700.0, 0.0, 950.0), hr + 6.0, n=12, paint='rubber'))
    return [("trolley jack", out)]


def yard_bottle_jack(v):
    """A bottle jack: the square base, the body, the ram and screw with its saddle, the pump and release."""
    out = [box(-80.0, 80.0, -70.0, 70.0, 0.0, 30.0, paint='pumpred')]
    out.append(revolve([(30.0, 60.0), (210.0, 55.0), (230.0, 48.0), (230.0, 0.0)], axis=Z, n=28, paint='pumpred'))
    out.append(cyl((0, 0, 225.0), (0, 0, 300.0), 32.0, n=20, paint='chrome'))
    out.append(cyl((0, 0, 300.0), (0, 0, 340.0), 22.0, n=14, paint='steel'))
    out.append(revolve([(0.0, 36.0), (14.0, 36.0), (14.0, 0.0)], axis_from=(0.0, 0.0, 340.0), axis=Z, n=20, paint='steel'))
    out.append(box(55.0, 120.0, -18.0, 18.0, 60.0, 110.0, paint='pumpred'))                   # pump housing
    out.append(cyl((95.0, 0, 110.0), (95.0, 0, 170.0), max(12.0, _minr(v)), n=10, paint='steel'))   # pump socket
    out.append(cyl((-35.0, 35.0, 45.0), (-75.0, 75.0, 45.0), max(8.0, _minr(v)), n=8, paint='steel'))  # release valve
    return [("bottle jack", out)]


def yard_axle_stands(v):
    """A pair of axle stands: three-legged base, the column and the ratchet bar with its saddle and pawl."""
    out = []
    for xo in (-250.0, 250.0):
        for k in range(3):
            a = 2 * math.pi * k / 3
            foot = (xo + 140.0 * math.cos(a), 140.0 * math.sin(a), 0.0)
            out.append(box_c(v_add(foot, (0, 0, 4.0)), 40.0, 40.0, 8.0, paint='pumpred'))
            out.append(cyl(v_add(foot, (0, 0, 6.0)), (xo, 0.0, 200.0), max(12.0, _minr(v)), n=8, paint='pumpred'))
        out.append(revolve([(180.0, 32.0), (300.0, 28.0), (300.0, 0.0)], axis_from=(xo, 0.0, 0.0), axis=Z, n=20,
                           paint='pumpred'))
        out.append(box(xo - 14.0, xo + 14.0, -14.0, 14.0, 290.0, 420.0, paint='steel'))
        for z in range(300, 410, 18):                                                     # ratchet teeth
            out.append(box(xo + 14.0, xo + 20.0, -12.0, 12.0, z, z + 8.0, paint='steel'))
        out.append(extrude([(-45.0, 0.0), (45.0, 0.0), (45.0, 40.0), (25.0, 40.0), (25.0, 14.0), (-25.0, 14.0), (-25.0, 40.0),
                            (-45.0, 40.0)], -30.0, 30.0, axes='xzy', paint='steel').mapped(
            lambda p, xo=xo: (p[0] + xo, p[1], p[2] + 420.0)))                           # the V saddle
        out.append(box(xo + 20.0, xo + 80.0, -10.0, 10.0, 270.0, 285.0, paint='steel'))    # pawl lever
    half = len(out) // 2
    return [("axle stand 1 (separate)", out[:half]), ("axle stand 2 (separate)", out[half:])]


def yard_gallon_can(v):
    """A square 1 gallon oil can: rounded corners, rolled top and bottom seams, a raised panel on the front
    with OIL pressed in, the screw cap spout and the folding wire handle."""
    W, D, H = 160.0, 105.0, 255.0
    r = 14.0
    outline = []
    for cx, cy, a0 in ((W / 2 - r, D / 2 - r, 0), (-W / 2 + r, D / 2 - r, 90), (-W / 2 + r, -D / 2 + r, 180),
                       (W / 2 - r, -D / 2 + r, 270)):
        for k in range(5):
            a = math.radians(a0 + 90.0 * k / 4)
            outline.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    out = [extrude(outline, 6.0, H - 6.0, axes='xyz', paint='oilcan')]
    big = [(x * (1 + 4.0 / W), y * (1 + 4.0 / D)) for x, y in outline]
    out.append(extrude(big, 0.0, 6.0, axes='xyz', paint='oilcan'))
    out.append(extrude(big, H - 6.0, H, axes='xyz', paint='oilcan'))
    # the raised panel and its lettering on the front (-y)
    o = (0.0, -D / 2, 0.0)
    en = (0.0, -1.0, 0.0)
    rim = [(-W / 2 + 18.0, 30.0), (W / 2 - 18.0, 30.0), (W / 2 - 18.0, H - 40.0), (-W / 2 + 18.0, H - 40.0)]
    for i in range(4):
        out.append(ridge(rim[i - 1], rim[i], 7.0, 4.0, 1.5, o, X, Z, en, 'oilcan'))
    out += text_strokes("OIL", 42.0, (0.0, -D / 2, H * 0.45), X, Z, en, 1.8, 'brass')
    # the spout with screw cap, on the top at one corner
    sx, sy_ = W / 2 - 38.0, 0.0
    out.append(revolve([(0.0, 22.0), (6.0, 22.0), (6.0, 16.0), (26.0, 16.0), (26.0, 0.0)], axis_from=(sx, sy_, H - 2.0),
                       axis=Z, n=20, paint='oilcan'))
    out.append(revolve([(0.0, 19.0), (20.0, 19.0), (24.0, 16.0), (24.0, 0.0)], axis_from=(sx, sy_, H + 22.0), axis=Z, n=6,
                       paint='brass', phase=0.0))
    # the wire handle, folded down along the top, on its two lugs
    hr = max(3.0, _minr(v))
    for x in (-W / 2 + 22.0, W / 2 - 70.0):
        out.append(box_c((x, 0.0, H + 6.0), 14.0, 14.0, 12.0, paint='oilcan'))
    out.append(rod([(-W / 2 + 22.0, 0.0, H + 10.0), (-W / 2 + 22.0, -D * 0.35, H + 12.0), (W / 2 - 70.0, -D * 0.35, H + 12.0),
                    (W / 2 - 70.0, 0.0, H + 10.0)], hr, v, 'steel', bend=8.0, n=8))
    return [("1 gallon oil can", out)]


def yard_toolbox(v):
    """A steel cantilever tool box, closed: the body with its rolled edges, the two-part lid, the carrying
    handle on its pivots, the hasp and the side catches."""
    L, W, H = 500.0, 210.0, 230.0
    out = [box(-L / 2, L / 2, -W / 2, W / 2, 0.0, H * 0.7, paint='pumpred')]
    out.append(box(-L / 2 - 4.0, L / 2 + 4.0, -W / 2 - 4.0, W / 2 + 4.0, H * 0.68, H * 0.72, paint='pumpred'))   # rolled edge
    for sy in (-1, 1):                                                                       # the two lids
        lid = [(0.0, H * 0.72), (sy * W / 2, H * 0.72), (sy * W / 2, H * 0.9), (sy * W * 0.05, H), (0.0, H)]
        out.append(extrude(lid, -L / 2, L / 2, axes='yzx', paint='pumpred'))
    out.append(box(-L / 2, L / 2, -6.0, 6.0, H - 4.0, H + 4.0, paint='pumpred'))
    # the handle on two pivots
    hr = max(8.0, _minr(v))
    for x in (-L / 2 + 70.0, L / 2 - 70.0):
        out.append(box_c((x, 0.0, H + 14.0), 20.0, 26.0, 28.0, paint='steel'))
    out.append(rod([(-L / 2 + 70.0, 0.0, H + 20.0), (-L / 2 + 70.0, 0.0, H + 80.0), (L / 2 - 70.0, 0.0, H + 80.0),
                    (L / 2 - 70.0, 0.0, H + 20.0)], hr, v, 'steel', bend=25.0))
    out.append(cyl((-L / 2 + 110.0, 0.0, H + 80.0), (L / 2 - 110.0, 0.0, H + 80.0), hr + 6.0, n=12, paint='rubber'))
    # catches on the ends, and the hasp at the front
    for x in (-L / 2, L / 2):
        s = -1 if x < 0 else 1
        out.append(box(min(x, x + s * 10.0), max(x, x + s * 10.0), -25.0, 25.0, H * 0.55, H * 0.8, paint='chrome'))
    out.append(box(-20.0, 20.0, -W / 2 - 8.0, -W / 2, H * 0.55, H * 0.85, paint='chrome'))
    return [("tool box", out)]


def yard_tool_chest(v):
    """A tool chest on its roller cabinet: drawers with handles in both, the chest's lift-up lid, side
    handles, and four castors."""
    L, W = 680.0, 460.0
    out = []
    z = 110.0
    hc, ht = 800.0, 420.0
    out.append(box(-L / 2, L / 2, -W / 2, W / 2, z, z + hc, paint='pumpred'))                 # roller cabinet
    out.append(box(-L / 2 - 10.0, L / 2 + 10.0, -W / 2 - 10.0, W / 2 + 10.0, z + hc, z + hc + 20.0, paint='rubber'))  # mat top
    out.append(box(-L / 2 + 10.0, L / 2 - 10.0, -W / 2 + 30.0, W / 2 - 10.0, z + hc + 20.0, z + hc + 20.0 + ht,
                   paint='pumpred'))                                                         # top chest
    out.append(box(-L / 2 + 6.0, L / 2 - 6.0, -W / 2 + 26.0, W / 2 - 6.0, z + hc + ht, z + hc + ht + 40.0,
                   paint='pumpred'))                                                         # its lid
    def drawers(z0, z1, n, yf):
        hgt = (z1 - z0) / n
        for k in range(n):
            za = z0 + k * hgt + 6.0
            out.append(box(-L / 2 + 20.0, L / 2 - 20.0, yf - 4.0, yf + 1.0, za, za + hgt - 12.0, paint='pumpred'))
            out.append(box(-L / 4, L / 4, yf - 14.0, yf - 4.0, za + hgt - 30.0, za + hgt - 18.0, paint='chrome'))
    drawers(z + 20.0, z + hc - 20.0, 5, -W / 2)
    drawers(z + hc + 40.0, z + hc + ht - 20.0, 4, -W / 2 + 30.0)
    for x in (-L / 2, L / 2):                                                                # side handles
        s = -1 if x < 0 else 1
        out.append(rod([(x, -120.0, z + hc - 100.0), (x + s * 50.0, -120.0, z + hc - 100.0), (x + s * 50.0, 120.0, z + hc - 100.0),
                        (x, 120.0, z + hc - 100.0)], max(9.0, _minr(v)), v, 'chrome', bend=20.0))
    for x in (-L / 2 + 60.0, L / 2 - 60.0):                                                  # castors
        for y in (-W / 2 + 60.0, W / 2 - 60.0):
            out.append(box_c((x, y, z - 15.0), 60.0, 60.0, 30.0, paint='steel'))
            out.append(cyl((x, y - 18.0, 45.0), (x, y + 18.0, 45.0), 45.0, n=16, paint='rubber', up0=Z))
            out.append(box_c((x, y, 75.0), 40.0, 50.0, 60.0, paint='steel'))
    return [("tool chest", out)]


WORKSHOP_BUILDERS = {
    'pallet': yard_pallet, 'trolleyjack': yard_trolley_jack, 'bottlejack': yard_bottle_jack,
    'axlestands': yard_axle_stands, 'gallon': yard_gallon_can, 'toolbox': yard_toolbox, 'toolchest': yard_tool_chest,
}


# ---------------------------------------------------------------------------
# Sleepers, drills and tools
# ---------------------------------------------------------------------------
def _timber(x0, x1, y0, y1, z0, z1, paint='sleeper', grain=True):
    """A timber baulk with chamfered edges and a few grain splits on its top."""
    c = min(6.0, (z1 - z0) * 0.08)
    poly = [(y0 + c, z0), (y1 - c, z0), (y1, z0 + c), (y1, z1 - c), (y1 - c, z1), (y0 + c, z1), (y0, z1 - c), (y0, z0 + c)]
    out = [extrude(poly, x0, x1, axes='yzx', paint=paint)]
    if grain:
        for k, f in enumerate((0.3, 0.55, 0.8)):
            y = y0 + (y1 - y0) * f
            xa = x0 + (x1 - x0) * (0.1 + 0.07 * k)
            xb = x1 - (x1 - x0) * (0.15 + 0.05 * k)
            out.append(box(xa, xb, y - 1.5, y + 1.5, z1 - 2.0, z1 + 0.6, paint='sleeper2'))
    return out


def yard_sleepers(v):
    """A pile of old railway sleepers (2600 x 250 x 130): laid side by side in layers, each layer the same way,
    with a couple of loose ones on top and chairs' bolt holes and plates showing."""
    L, Wd, Hd = 2600.0, 250.0, 130.0
    out = []
    layers = [5, 4, 3]
    for li, n in enumerate(layers):
        z0 = li * Hd
        y_start = -n * (Wd + 8.0) / 2.0
        for k in range(n):
            y0 = y_start + k * (Wd + 8.0) + (li * 30.0)
            dx = (k % 2) * 60.0 - 30.0 + li * 25.0
            out += _timber(-L / 2 + dx, L / 2 + dx, y0, y0 + Wd, z0, z0 + Hd)
            if li == len(layers) - 1:
                for xc in (-0.29 * L, 0.29 * L):                                    # old chair bolt holes
                    for yo in (0.3, 0.7):
                        out.append(cyl((xc + dx, y0 + Wd * yo, z0 + Hd - 3.0), (xc + dx, y0 + Wd * yo, z0 + Hd + 0.5),
                                       12.0, n=8, paint='rubber'))
    # a loose one across the top, and a chair plate left lying on it
    zt = len(layers) * Hd
    out += _timber(-Wd / 2 - 200.0, Wd / 2 - 200.0, -L * 0.35, L * 0.35, zt, zt + Hd)[:1]
    out.append(box(-500.0, -500.0 + 340.0, -100.0, 100.0, zt, zt + 25.0, paint='rust'))
    return [("sleeper stack", out)]


def yard_pillar_drill(v):
    """A floor-standing pillar drill: base, column, the table on its bracket and crank, the head with its
    motor, belt guard, quill and chuck with a bit, and the three feed handles."""
    out = []
    out.append(box(-260.0, 260.0, -200.0, 340.0, 0.0, 70.0, paint='oldgreen'))
    out.append(cyl((0, 0, 60.0), (0, 0, 1650.0), 45.0, n=24, paint='chrome'))
    out.append(revolve([(60.0, 70.0), (100.0, 70.0), (100.0, 0.0)], axis=Z, n=20, paint='oldgreen'))   # column foot
    # the table and its bracket
    out.append(box(-70.0, 70.0, -60.0, 60.0, 780.0, 900.0, paint='oldgreen'))
    out.append(box(-40.0, 40.0, -380.0, -60.0, 840.0, 880.0, paint='oldgreen'))
    out.append(revolve([(0.0, 160.0), (30.0, 160.0), (30.0, 0.0)], axis_from=(0.0, -380.0, 880.0), axis=Z, n=32,
                       paint='oldgreen'))
    for k in range(4):                                                               # table slots
        a = math.pi / 4 + k * math.pi / 2
        out.append(box_c((80.0 * math.cos(a), -380.0 + 80.0 * math.sin(a), 911.0), 16.0, 16.0, 2.0, paint='rubber').mapped(
            lambda p, a=a: v_add((0.0, -380.0, 911.0), rotate(v_sub(p, (0.0, -380.0, 911.0)), Z, a))))
    out.append(rod([(70.0, 0.0, 820.0), (160.0, 0.0, 820.0), (160.0, 0.0, 760.0)], 10.0, v, 'chrome', bend=15.0))
    # the head: casting, motor behind, belt guard on top, quill and chuck
    out.append(box(-120.0, 120.0, -420.0, 90.0, 1400.0, 1640.0, paint='oldgreen'))
    out.append(revolve([(0.0, 110.0), (300.0, 110.0), (320.0, 90.0), (320.0, 0.0)], axis_from=(0.0, 150.0, 1450.0), axis=Z,
                       n=24, paint='motor'))
    out.append(box(-160.0, 160.0, -440.0, 280.0, 1640.0, 1760.0, paint='oldgreen'))
    out.append(cyl((0, -340.0, 1400.0), (0, -340.0, 1280.0), 40.0, n=16, paint='chrome'))
    out.append(revolve([(0.0, 30.0), (40.0, 30.0), (60.0, 14.0), (60.0, 0.0)], axis_from=(0.0, -340.0, 1280.0),
                       axis=(0.0, 0.0, -1.0), n=16, paint='steel'))
    out.append(cyl((0, -340.0, 1220.0), (0, -340.0, 1100.0), max(5.0, _minr(v)), n=8, paint='steel'))
    hub = (130.0, -300.0, 1500.0)
    out.append(cyl(v_sub(hub, (10.0, 0, 0)), v_add(hub, (40.0, 0, 0)), 35.0, n=14, paint='chrome', up0=Z))
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        d = (0.0, math.cos(a), math.sin(a))
        tip = v_add(v_add(hub, (25.0, 0, 0)), v_mul(d, 220.0))
        out.append(rod([v_add(hub, (25.0, 0, 0)), tip], 9.0, v, 'chrome'))
        out.append(revolve([(0.0, 22.0), (30.0, 22.0), (30.0, 0.0)], axis_from=tip, axis=d, n=12, paint='rubber'))
    out.append(box(-160.0, -120.0, -200.0, -40.0, 1450.0, 1560.0, paint='wheel'))        # the switch box
    return [("pillar drill", out)]


def yard_workbench(v):
    """A heavy workshop bench: thick top, legs and stretchers, a shelf below, and a big vice on the front."""
    L, W, H = 1800.0, 700.0, 860.0
    out = [box(-L / 2, L / 2, -W / 2, W / 2, H - 60.0, H, paint='wood')]
    for x in (-L / 2 + 50.0, L / 2 - 50.0):
        for y in (-W / 2 + 50.0, W / 2 - 50.0):
            out.append(box_c((x, y, (H - 60.0) / 2), 80.0, 80.0, H - 60.0, paint='wood'))
    out.append(box(-L / 2 + 20.0, L / 2 - 20.0, -W / 2 + 20.0, W / 2 - 20.0, 150.0, 180.0, paint='wood'))
    # the engineer's vice
    vx = L / 2 - 300.0
    yf = -W / 2
    out.append(box(vx - 90.0, vx + 90.0, yf - 60.0, yf + 180.0, H, H + 40.0, paint='pumpblue'))
    out.append(box(vx - 100.0, vx + 100.0, yf + 40.0, yf + 140.0, H + 40.0, H + 190.0, paint='pumpblue'))   # fixed jaw
    out.append(box(vx - 100.0, vx + 100.0, yf - 70.0, yf + 10.0, H + 40.0, H + 190.0, paint='pumpblue'))    # moving jaw
    out.append(box(vx - 95.0, vx + 95.0, yf + 10.0, yf + 14.0, H + 140.0, H + 188.0, paint='steel'))
    out.append(box(vx - 95.0, vx + 95.0, yf + 36.0, yf + 40.0, H + 140.0, H + 188.0, paint='steel'))
    out.append(box(vx - 40.0, vx + 40.0, yf - 10.0, yf + 40.0, H + 60.0, H + 110.0, paint='pumpblue'))      # slide
    out.append(cyl((vx, yf - 70.0, H + 90.0), (vx, yf - 120.0, H + 90.0), 22.0, n=12, paint='chrome', up0=Z))
    out.append(cyl((vx - 160.0, yf - 115.0, H + 90.0), (vx + 160.0, yf - 115.0, H + 90.0), max(10.0, _minr(v)), n=10,
                   paint='chrome', up0=Z))                                                # the tommy bar
    for x in (vx - 165.0, vx + 165.0):
        out.append(cyl((x - 10.0, yf - 115.0, H + 90.0), (x + 10.0, yf - 115.0, H + 90.0), 18.0, n=10, paint='chrome',
                       up0=Z))
    return [("workbench with vice", out)]


def yard_track_tools(v):
    """A permanent way gang's tools, laid on the ground: sledge hammer, pick, shovel, crowbar and the track
    spanner - each its own piece, flat-sided underneath so it prints lying down."""
    groups = []
    hr = max(16.0, _minr(v))
    groups.append(("sledge hammer", [cyl((0.0, 0.0, hr), (900.0, 0.0, hr), hr, n=12, paint='wood', up0=Z),
                                     box(880.0, 970.0, -90.0, 90.0, 0.0, 90.0, paint='steel')]))
    pick = [cyl((0.0, 250.0, hr), (850.0, 250.0, hr), hr, n=12, paint='wood', up0=Z),
            box_c((860.0, 250.0, 35.0), 70.0, 70.0, 70.0, paint='steel'),
            sweep([(860.0, 250.0, 30.0), (870.0, 520.0, 30.0)], [30.0, 8.0], n=8, paint='steel', up0=Z),
            sweep([(860.0, 250.0, 30.0), (870.0, -20.0, 30.0)], [30.0, 10.0], n=4, paint='steel', up0=Z, phase=math.pi / 4)]
    groups.append(("pick", pick))
    groups.append(("shovel", _track_shovel(v, 650.0)))
    groups.append(("crowbar", [rod([(0.0, 900.0, hr * 0.9), (1200.0, 900.0, hr * 0.9), (1260.0, 940.0, hr * 0.9)], hr * 0.9,
                                   v, 'steel', bend=60.0)]))
    sp = [box(0.0, 600.0, 1080.0, 1120.0, 0.0, 14.0, paint='steel'),
          extrude([(590.0, 1060.0), (680.0, 1050.0), (690.0, 1080.0), (640.0, 1085.0), (640.0, 1115.0), (690.0, 1120.0),
                   (680.0, 1150.0), (590.0, 1140.0)], 0.0, 14.0, axes='xyz', paint='steel')]
    groups.append(("track spanner", sp))
    return [("track tools - " + n_ + " (separate)", s_) for n_, s_ in groups]


TOOL_BUILDERS = {'sleepers': yard_sleepers, 'pillardrill': yard_pillar_drill, 'workbench': yard_workbench,
                 'tracktools': yard_track_tools}


# ---------------------------------------------------------------------------
# Train crew: lamps, the fireman's shovel and fire irons, the tea can, the token, the guard's flags
# ---------------------------------------------------------------------------
def _lamp(v, w, h, d, lens_r, lens_paint, body_paint, with_socket=True, red_slide=False):
    """A railway lamp: the body tapering a little, a rim round its top, the domed top with the vent hood (a
    chimney with its cap), the flat strip handle on two riveted posts, the lens in a raised bezel on the front
    door (hinges and catch), and at the back the bracket that drops onto the lamp iron."""
    out = []
    zt = h * 0.78
    body = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2 - 6.0, zt), (-w / 2 + 6.0, zt)]
    out.append(extrude(body, -d / 2, d / 2, axes='xzy', paint=body_paint))
    out.append(box(-w / 2 - 3.0, w / 2 + 3.0, -d / 2 - 3.0, d / 2 + 3.0, 0.0, 10.0, paint=body_paint))   # foot rim
    out.append(box(-w / 2 + 3.0, w / 2 - 3.0, -d / 2 - 0.0, d / 2 + 0.0, zt - 2.0, zt + 10.0, paint=body_paint))   # top rim
    # the domed top: a squashed dome over the body, then the vent chimney and its cap
    dome = [(0.0, w * 0.5)]
    for i in range(1, 7):
        a = (math.pi / 2) * i / 6
        dome.append((h * 0.12 * math.sin(a), max(w * 0.16, w * 0.5 * math.cos(a))))
    out.append(revolve(dome, axis_from=(0.0, 0.0, zt + 8.0), axis=Z, n=28, paint=body_paint).mapped(
        lambda p: (p[0], p[1] * d / w, p[2])))
    zc = zt + 8.0 + h * 0.12
    out.append(cyl((0.0, 0.0, zc - 6.0), (0.0, 0.0, zc + h * 0.08), w * 0.13, n=16, paint=body_paint))
    out.append(revolve([(0.0, w * 0.21), (h * 0.03, w * 0.21), (h * 0.07, w * 0.12), (h * 0.08, 0.0)],
                       axis_from=(0.0, 0.0, zc + h * 0.07), axis=Z, n=16, paint=body_paint))      # vent cap
    for sx in (-1, 1):
        out.append(cyl((sx * w * 0.13, 0.0, zc - 10.0), (sx * w * 0.13, 0.0, zc + h * 0.075), 4.0, n=6, paint=body_paint))
    # the handle: a flat strip on two posts
    hs = max(5.0, _minr(v))
    hx = w * 0.32
    zh = zc + h * 0.26
    for sx in (-1, 1):
        out.append(box_c((sx * hx, 0.0, (zt + 6.0 + zh) / 2), 14.0, 14.0, zh - zt - 6.0, paint=body_paint))
        out.append(rivet((sx * hx, 0.0, zt + 9.0), Z, 10.0, body_paint))
    out.append(box(-hx - 7.0, hx + 7.0, -12.0, 12.0, zh - hs, zh + hs, paint=body_paint))
    # the front door with its lens, bezel, hinges and catch
    zl = h * 0.42
    out.append(box(-w / 2 + 12.0, w / 2 - 12.0, -d / 2 - 4.0, -d / 2 + 1.0, 18.0, zt - 12.0, paint=body_paint))
    out.append(revolve([(0.0, lens_r + 16.0), (10.0, lens_r + 16.0), (16.0, lens_r + 8.0), (22.0, lens_r + 6.0), (22.0, 0.0)],
                       axis_from=(0.0, -d / 2 - 3.0, zl), axis=(0.0, -1.0, 0.0), n=28, paint='chrome'))
    out.append(cyl((0, -d / 2 - 20.0, zl), (0, -d / 2 - 26.0, zl), lens_r, n=28, paint=lens_paint))
    for z in (40.0, zt - 40.0):
        out.append(cyl((-w / 2 + 6.0, -d / 2 - 4.0, z - 18.0), (-w / 2 + 6.0, -d / 2 - 4.0, z + 18.0), 6.0, n=8,
                       paint=body_paint))
    out.append(box(w / 2 - 26.0, w / 2 - 10.0, -d / 2 - 12.0, -d / 2, zl - 12.0, zl + 12.0, paint='steel'))
    if red_slide:
        out.append(box(w / 2 - 4.0, w / 2 + 6.0, -40.0, 40.0, zl - 40.0, zl + 40.0, paint='redlens'))
        out.append(box(w / 2 - 4.0, w / 2 + 14.0, -8.0, 8.0, zl + 30.0, zl + 60.0, paint='steel'))
    if with_socket:
        out.append(box(-32.0, 32.0, d / 2 - 2.0, d / 2 + 28.0, h * 0.08, h * 0.5, paint=body_paint))
        out.append(box(-20.0, 20.0, d / 2 + 6.0, d / 2 + 22.0, h * 0.06, h * 0.12, paint=body_paint))
    return out


def crew_headlamp(v):
    """A loco headlamp: the lamp that goes on the lamp irons to show the train's class."""
    return [("loco headlamp", _lamp(v, 230.0, 300.0, 190.0, 75.0, 'glass', 'globe'))]


def crew_taillamp(v):
    """A tail lamp with its red lens, for the back of the train."""
    return [("tail lamp", _lamp(v, 190.0, 250.0, 165.0, 58.0, 'redlens', 'lampbody', red_slide=True))]


def crew_handlamp(v):
    """A guard's hand lamp: round body, the lens on the front in its bezel, the knob that turns the red / green
    slides, the vent top and the tall carrying handle."""
    out = [revolve([(0.0, 75.0), (10.0, 80.0), (190.0, 80.0), (195.0, 84.0), (203.0, 84.0), (205.0, 62.0), (215.0, 28.0),
                    (225.0, 28.0)], axis=Z, n=32, paint='lampbody')]
    out.append(revolve([(0.0, 40.0), (14.0, 40.0), (20.0, 22.0), (22.0, 0.0)], axis_from=(0.0, 0.0, 223.0), axis=Z, n=20,
                       paint='lampbody'))
    out.append(revolve([(0.0, 52.0), (12.0, 52.0), (12.0, 44.0), (20.0, 44.0), (20.0, 0.0)], axis_from=(0.0, -76.0, 110.0),
                       axis=(0.0, -1.0, 0.0), n=24, paint='chrome'))
    out.append(cyl((0, -94.0, 110.0), (0, -98.0, 110.0), 42.0, n=24, paint='glass'))
    out.append(cyl((70.0, 0.0, 150.0), (95.0, 0.0, 150.0), 14.0, n=10, paint='chrome', up0=Z))       # the slide knob
    hr = max(7.0, _minr(v))
    for sx in (-1, 1):
        out.append(box_c((sx * 60.0, 0.0, 205.0), 20.0, 20.0, 30.0, paint='lampbody'))
    out.append(rod([(-60.0, 0.0, 200.0), (-60.0, 0.0, 330.0), (60.0, 0.0, 330.0), (60.0, 0.0, 200.0)], hr, v, 'steel',
                   bend=30.0, n=8))
    return [("guard's hand lamp", out)]


def crew_shovel(v):
    """A fireman's shovel: the short wide blade with its sides and back turned up, the socket round the round
    ash shaft, and the D handle - all one piece, lying flat."""
    out, rr = _shaft(v, 0.0, 720.0, r=16.0)
    out += _d_handle(v, 0.0, r=14.0)
    out.append(revolve([(0.0, rr + 6.0), (60.0, rr + 4.0), (80.0, 24.0), (95.0, 0.0)], axis_from=(680.0, 0.0, rr), axis=X,
                       n=12, paint='steel'))
    out.append(box(760.0, 790.0, -28.0, 28.0, 0.0, rr + 10.0, paint='steel'))
    out += _blade_tray(770.0, 1090.0, 300.0, 320.0, 45.0, 50.0, 5.0)
    return [("fireman's shovel", out)]


def crew_fire_irons(v):
    """The fire irons: the dart (pointed bar), the rake (T head) and the pricker, long bars with a loop handle
    at the end - each its own piece, lying flat."""
    groups = []
    r = max(14.0, _minr(v))
    L = 2400.0
    for k, kind in enumerate(('dart', 'rake', 'pricker')):
        y = k * 160.0
        out = [cyl((0.0, y, r), (L, y, r), r, n=12, paint='steel', up0=Z)]
        out.append(torus((-60.0 + r * 0.3, y, r), Z, 60.0, r * 0.8, n_big=16, n_small=6, paint='steel'))
        if kind == 'dart':
            out.append(sweep([(L - 5.0, y, r), (L + 220.0, y, r)], [r * 2.2, 1.0], n=4, paint='steel', up0=Z, phase=math.pi / 4))
        elif kind == 'rake':
            out.append(box(L - 10.0, L + 20.0, y - 120.0, y + 120.0, 0.0, 70.0, paint='steel'))
        else:
            out.append(rod([(L - 5.0, y, r), (L + 40.0, y, r), (L + 40.0, y + 120.0, r)], r, v, 'steel', bend=25.0))
        groups.append(("fire iron - %s (separate)" % kind, out))
    return groups


def crew_teacan(v):
    """The crew's tea can (billy can): the can, its rolled rim and lid, and the wire bail handle."""
    out = [revolve([(0.0, 0.0), (0.0, 72.0), (4.0, 75.0), (170.0, 75.0), (174.0, 79.0), (180.0, 79.0), (180.0, 0.0)], axis=Z,
                   n=32, paint='oilcan')]
    out.append(revolve([(178.0, 82.0), (192.0, 82.0), (196.0, 60.0), (202.0, 20.0), (205.0, 0.0)], axis=Z, n=32,
                       paint='oilcan'))                                                 # the lid
    hr = max(3.5, _minr(v))
    bail = [(-82.0 * math.cos(math.pi * i / 16), 0.0, 165.0 + 110.0 * math.sin(math.pi * i / 16)) for i in range(17)]
    out.append(sweep(bail, [hr] * len(bail), n=8, paint='steel', up0=Y))
    for sx in (-1, 1):
        out.append(box_c((sx * 78.0, 0.0, 160.0), 8.0, 22.0, 22.0, paint='oilcan'))
    return [("tea can", out)]


def crew_token(v):
    """A single line token in its pouch on the big carrying hoop, as handed up to the crew."""
    out = []
    hr = max(9.0, _minr(v))
    out.append(torus((0.0, 0.0, 380.0), Y, 380.0, hr, n_big=48, n_small=8, paint='rubber'))
    out.append(box(-90.0, 90.0, -35.0, 35.0, -60.0, 140.0, paint='leather'))           # the pouch
    out.append(box(-95.0, 95.0, -38.0, 38.0, 110.0, 150.0, paint='leather'))          # its flap
    out.append(cyl((0, -33.0, 60.0), (0, -42.0, 60.0), 40.0, n=20, paint='brass', up0=Z))   # the tablet showing
    return [("single line token", out)]


def crew_flags(v):
    """The guard's red and green flags: rolled up, open, or one of each - each flag its own piece."""
    st = v.get('flag_style', 'rolled')
    out = []
    for k, col in enumerate(('redlens', 'greenflag')):
        opened = st == 'open' or (st == 'mixed' and col == 'greenflag')
        y = k * (520.0 if st != 'rolled' else 120.0)
        out.append(("guard's %s flag (separate)" % ('red' if k == 0 else 'green'), _flag(v, y, col, opened)))
    return out


CREW_BUILDERS = {'headlamp': crew_headlamp, 'taillamp': crew_taillamp, 'handlamp': crew_handlamp,
                 'shovel': crew_shovel, 'fireirons': crew_fire_irons, 'teacan': crew_teacan, 'token': crew_token,
                 'flags': crew_flags}


# ---------------------------------------------------------------------------
# Plant: pump, boilers and tanks. Built standing on the ground (z = 0), in mm.
# ---------------------------------------------------------------------------
def nozzle(base, axis, P, length, paint='tank', n=20):
    """A flanged branch (nozzle) sticking out of a vessel along axis, starting inside it at base."""
    st = [(0.0, P['R'] * 1.05), (length - P['T'] - P['H'], P['R'] * 1.05), (length - P['T'], P['rh']),
          (length - P['T'], P['F2']), (length, P['F2']), (length, 0.0)]
    return revolve(st, axis_from=base, axis=axis, n=n, paint=paint)


def stop_valve_on(top, P, out_dir=X, rise=250.0, kind='globe'):
    """A stand pipe going up from top, with a valve on it (its outlet along out_dir) - for boilers."""
    out = [cyl(v_add(top, (0, 0, -40.0)), v_add(top, (0, 0, rise)), P['R'] * 1.05, n=20, paint='boiler')]
    out.append(revolve([(0.0, P['F2']), (P['T'], P['F2']), (P['T'], 0.0)], axis_from=v_add(top, (0, 0, rise)),
                       axis=Z, n=20, paint='boiler'))
    f = valve_feature(0.0, kind, P, False, False)
    Lv = f['L']
    body = straight_part([f], f['x0'], f['x1'], P['R'], n=20)
    zc = rise + P['T'] + P['F2'] * 0.75
    o = v_add(top, (0, 0, zc))
    ex = v_norm(out_dir)
    ey = v_cross(Z, ex)
    fn = frame_fn(v_add(o, v_mul(ex, -Lv / 2)), ex, ey, Z)
    out.append(body.mapped(fn))
    fn0 = frame_fn(o, ex, ey, Z)
    out += [so.mapped(fn0) for so in valve_top(kind, P)]
    # the bend down from the stand pipe into the valve
    out.append(cyl(v_add(top, (0, 0, rise + P['T'])), v_add(o, (0, 0, 0)), P['R'] * 1.05, n=16, paint='valve'))
    return out


def dead_weight_safety(base, r, h, paint='boiler'):
    """An old dead-weight safety valve: a tall cylinder with a stack of weights."""
    out = [revolve([(0.0, r * 1.4), (r * 0.25, r * 1.4), (r * 0.25, r), (h * 0.7, r), (h * 0.7, r * 1.25),
                    (h * 0.95, r * 1.25), (h, r * 0.8), (h, 0.0)], axis_from=base, axis=Z, n=20, paint=paint)]
    out.append(cyl(v_add(base, (r * 0.9, 0, h * 0.45)), v_add(base, (r * 2.6, 0, h * 0.45)), r * 0.35, n=12,
                   paint=paint))
    return out


def spring_safety(base, r, paint='brass'):
    """A small spring safety valve with its easing lever."""
    h = r * 7.0
    out = [revolve([(0.0, r * 1.6), (r * 0.3, r * 1.6), (r * 0.3, r), (h * 0.35, r * 1.1), (h * 0.4, r * 0.7),
                    (h * 0.9, r * 0.55), (h * 0.9, r * 0.4), (h, r * 0.4), (h, 0.0)], axis_from=base, axis=Z, n=16,
                   paint=paint)]
    out.append(cyl(v_add(base, (0, 0, h * 0.3)), v_add(base, (r * 2.0, 0, h * 0.42)), r * 0.55, n=12, paint=paint))
    out.append(box_c(v_add(base, (-r * 1.4, 0, h * 0.95)), r * 3.4, r * 0.3, r * 0.3, paint='steel'))
    return out


def water_gauge(at, out_dir, height, paint='brass'):
    """A boiler water gauge glass: two brass cocks off the boiler and the glass between them."""
    out = []
    d = v_norm(out_dir)
    for z, k in ((0.0, 0), (height, 1)):
        p0 = v_add(at, (0, 0, z))
        p1 = v_add(p0, v_mul(d, 90.0))
        out.append(cyl(v_sub(p0, v_mul(d, 30.0)), p1, 12.0, n=10, paint=paint))
        out.append(box_c(p1, 36.0, 36.0, 36.0, paint=paint))
        out.append(box_c(v_add(p1, (0, 0, -26.0 if k == 0 else 26.0)), 10, 10, 20, paint=paint))
    g0 = v_add(at, v_add(v_mul(d, 90.0), (0, 0, 18.0)))
    g1 = v_add(at, v_add(v_mul(d, 90.0), (0, 0, height - 18.0)))
    out.append(cyl(g0, g1, 11.0, n=10, paint='glass'))
    # the protector bars
    e = v_norm(v_cross(Z, d))
    for s in (-1, 1):
        out.append(cyl(v_add(g0, v_mul(e, 16.0 * s)), v_add(g1, v_mul(e, 16.0 * s)), 3.0, n=6, paint=paint))
    out.append(cyl(v_add(at, v_add(v_mul(d, 90.0), (0, 0, -33.0))), v_add(at, v_add(v_mul(d, 90.0), (0, 0, -150.0))),
                   8.0, n=8, paint=paint))
    return out


def gauge_on(at, up=Z, face=Y, dial_r=75.0):
    """A pressure gauge standing on a point at, its stem going along up and its dial facing face."""
    up = v_norm(up)
    face = v_norm(face)
    side = v_cross(up, face)
    loc = gauge_assembly(0.0, Y, dial_r=dial_r)
    # local: z up the stem, y the way the dial faces
    fn = frame_fn(at, v_mul(side, -1.0), face, up)
    return [so.mapped(fn) for so in loc]


def build_plant(kind, v, P):
    if kind in YARD_BUILDERS:
        return YARD_BUILDERS[kind](v)
    if kind in MORE_BUILDERS:
        return MORE_BUILDERS[kind](v, P)
    if kind in WORKSHOP_BUILDERS:
        return WORKSHOP_BUILDERS[kind](v)
    if kind in TOOL_BUILDERS:
        return TOOL_BUILDERS[kind](v)
    if kind in CREW_BUILDERS:
        return CREW_BUILDERS[kind](v)
    if kind in GEN_KINDS:
        return generator(v, kind)
    rivets = bool(v.get('rivets', True))
    n = max(24, int(v.get('sides', 24)) * 2)
    D_ = float(v.get('eq_d', 1500.0))
    L_ = float(v.get('eq_l', 3000.0))
    if kind == 'pump':
        return pump(P, v)
    if kind == 'vboiler':
        Rb = D_ / 2.0
        Hb = L_
        z0 = 150.0
        Hc = float(v.get('chimney', 3000.0))
        ru = max(120.0, 0.12 * D_)
        out_shell = []
        out_shell.append(revolve([(0.0, Rb + 50.0), (z0, Rb + 50.0), (z0, 0.0)], axis=Z, n=n, paint='brick'))
        dz = 0.32 * D_
        st = [(z0, Rb), (z0 + Hb, Rb)]
        for i in range(1, 9):
            a = (math.pi / 2) * i / 8
            r = Rb * math.cos(a)
            if r < ru:
                break
            st.append((z0 + Hb + dz * math.sin(a), r))
        zc = st[-1][0]
        crown_z = lambda r: z0 + Hb + dz * math.sin(math.acos(max(-1.0, min(1.0, r / Rb))))
        st += [(zc, ru), (zc + Hc, ru), (zc + Hc, ru * 1.3), (zc + Hc + 80.0, ru * 1.3), (zc + Hc + 80.0, 0.0)]
        shell = revolve(st, axis=Z, n=n, paint='boiler')
        out_shell.append(shell)
        fit = []
        # firehole door and ash pit door (front = -y)
        fw, fz0, fz1 = 0.42 * D_, z0 + 0.12 * Hb, z0 + 0.3 * Hb
        fit.append(box(-fw / 2 - 40, fw / 2 + 40, -Rb - 45.0, -Rb * 0.85, fz0 - 40, fz1 + 40, paint='boiler'))
        fit.append(box(-fw / 2, fw / 2, -Rb - 75.0, -Rb - 40.0, fz0, fz1, paint='fire'))
        fit.append(box(fw / 2 - 60, fw / 2 - 20, -Rb - 100.0, -Rb - 70.0, (fz0 + fz1) / 2 - 15, (fz0 + fz1) / 2 + 15,
                       paint='steel'))
        fit.append(box(-fw / 2, fw / 2, -Rb - 80.0, -Rb + 30.0, 15.0, z0 - 15.0, paint='fire'))
        # mudhole doors either side, low down
        for sx in (-1, 1):
            fit.append(box_c((sx * (Rb + 20.0), 0.0, z0 + 0.06 * Hb), 50.0, 0.16 * D_, 0.07 * Hb, paint='boiler'))
            fit.append(box_c((sx * (Rb + 52.0), 0.0, z0 + 0.06 * Hb), 30.0, 50.0, 22.0, paint='steel'))
        # water gauges on the front, and the pressure gauge on the crown
        for k, xg in enumerate((0.3 * Rb, 0.55 * Rb)):
            yy = -math.sqrt(max(0.0, Rb * Rb - xg * xg))
            fit += water_gauge((xg, yy, z0 + 0.55 * Hb), (0.0, -1.0, 0.0), min(380.0, 0.2 * Hb))
        rg = 0.55 * Rb
        fit += gauge_on((-rg * 0.3, -rg, crown_z(rg)), Z, (0.0, -1.0, 0.0), dial_r=max(60.0, 0.05 * D_))
        # safety valve and steam stop valve on the crown
        rs = 0.5 * Rb
        fit += spring_safety((-rs, 0.0, crown_z(rs) - 20.0), max(25.0, 0.035 * D_))
        fit += stop_valve_on((rs * 0.9, rs * 0.4, crown_z(rs) - 10.0), P, X)
        # feed check valve on the side
        fit.append(cyl((Rb - 30.0, 0, z0 + 0.62 * Hb), (Rb + 140.0, 0, z0 + 0.62 * Hb), P['R'], n=16, paint='brass'))
        fit.append(box_c((Rb + 140.0, 0, z0 + 0.62 * Hb), 90.0, 90.0, 110.0, paint='brass'))
        if rivets:
            pitch = 70.0
            for z in (z0 + 40.0, z0 + Hb * 0.5, z0 + Hb - 30.0):
                fit += rivet_ring((0, 0, z), Z, Rb, max(12, int(2 * math.pi * Rb / pitch)), 16.0)
        out = [("vertical boiler", out_shell), ("boiler fittings", fit)]
        return out
    if kind == 'lboiler':
        Rb = D_ / 2.0
        Lb = L_
        flues = 1 if v.get('flues', 2) == 1 else 2
        zc = Rb + 650.0
        shell = sweep([(0.0, 0.0, zc), (Lb, 0.0, zc)], [Rb, Rb], n=n, paint='boiler', end_paints=('boiler2', 'boiler'),
                      up0=Z)
        seat = box(300.0, Lb + 300.0, -Rb - 450.0, Rb + 450.0, 0.0, zc, paint='brick')
        fit = []
        fl = [(-0.42 * Rb, 0.36 * Rb), (0.42 * Rb, 0.36 * Rb)] if flues == 2 else [(0.0, 0.52 * Rb)]
        for yc, rf in fl:
            zf = zc - 0.25 * Rb
            fit.append(cyl((-35.0, yc, zf), (5.0, yc, zf), rf, n=n // 2, paint='boiler', up0=Z))
            fit.append(box(-80.0, -30.0, yc - 0.55 * rf, yc + 0.55 * rf, zf - 0.6 * rf, zf + 0.05 * rf, paint='fire'))
            fit.append(box(-95.0, -78.0, yc - 0.12 * rf, yc + 0.12 * rf, zf - 0.32 * rf, zf - 0.22 * rf, paint='steel'))
            fit.append(box(-60.0, 300.0, yc - 0.6 * rf, yc + 0.6 * rf, 0.0, 250.0, paint='fire'))
        # front: water gauges and the pressure gauge
        for yg in (-0.15 * Rb, 0.15 * Rb):
            fit += water_gauge((0.0, yg, zc + 0.12 * Rb), (-1.0, 0.0, 0.0), 360.0)
        top = zc + Rb
        fit += gauge_on((0.06 * Lb, 0.0, top - 10.0), Z, (-1.0, 0.0, 0.0), dial_r=max(75.0, 0.04 * D_))
        # on top: stop valve, two safety valves, manhole, feed valve
        fit += stop_valve_on((0.3 * Lb, 0.0, top - 10.0), P, Y)
        for k in range(2):
            fit += dead_weight_safety((0.52 * Lb + k * 0.09 * Lb, 0.0, top - 20.0), max(60.0, 0.05 * D_),
                                      max(500.0, 0.3 * D_))
        mh = 0.2 * Rb
        fit.append(revolve([(0.0, mh * 1.25), (60.0, mh * 1.25), (60.0, mh * 1.1), (90.0, mh * 1.1), (90.0, 0.0)],
                           axis_from=(0.8 * Lb, 0.0, top - 40.0), axis=Z, n=n // 2, paint='boiler'))
        for k in range(10):
            a = 2 * math.pi * k / 10
            p = (0.8 * Lb + mh * 1.0 * math.cos(a), mh * 1.0 * math.sin(a), top + 49.0)
            fit.append(hexagon(p, v_add(p, (0, 0, 14.0)), 26.0, paint='steel', up0=X))
        fit.append(cyl((0.12 * Lb, 0.5 * Rb, top - 0.2 * Rb), (0.12 * Lb, 0.5 * Rb, top + 150.0), P['R'], n=16,
                       paint='boiler'))
        fit.append(box_c((0.12 * Lb, 0.5 * Rb, top + 150.0), 140.0, 140.0, 120.0, paint='brass'))
        if rivets:
            pitch = 75.0
            for x in [Lb * k / 5.0 for k in range(1, 5)] + [40.0, Lb - 40.0]:
                fit += rivet_ring((x, 0.0, zc), X, Rb, max(16, int(2 * math.pi * Rb / pitch)), 18.0)
        return [("Lancashire boiler" if flues == 2 else "Cornish boiler", [shell]), ("brick seating", [seat]),
                ("boiler fittings", fit)]
    if kind == 'receiver':
        Rr = D_ / 2.0
        Hr = L_
        lh = max(300.0, 0.35 * D_)
        dd = 0.25 * D_
        st = [(lh, 0.0)]
        for i in range(1, 9):
            a = (math.pi / 2) * (1 - i / 8.0)
            st.append((lh + dd * (1 - math.sin(a)), Rr * math.cos(a)))
        top0 = lh + dd + Hr
        for i in range(1, 9):
            a = (math.pi / 2) * i / 8.0
            st.append((top0 + dd * math.sin(a), Rr * math.cos(a) if i < 8 else 0.0))
        shell = revolve([(z, r) for z, r in st], axis=Z, n=n, paint='tank')
        fit = []
        a_ = max(60.0, 0.1 * D_)
        for k in range(3):
            ang = 2 * math.pi * k / 3 + math.pi / 6
            c = (math.cos(ang) * Rr * 0.88, math.sin(ang) * Rr * 0.88)
            Lp = [(-a_ / 2, -a_ / 2), (a_ / 2, -a_ / 2), (a_ / 2, -a_ / 2 + 8), (-a_ / 2 + 8, -a_ / 2 + 8),
                  (-a_ / 2 + 8, a_ / 2), (-a_ / 2, a_ / 2)]
            ca, sa = math.cos(ang), math.sin(ang)
            Lp = [(c[0] + x * ca - y * sa, c[1] + x * sa + y * ca) for x, y in Lp]
            fit.append(extrude(Lp, 12.0, lh + dd * 0.9, axes='xyz', paint='tank'))
            fit.append(box_c((c[0], c[1], 6.0), a_ * 1.8, a_ * 1.8, 12.0, paint='tank'))
        zi = lh + dd + 0.3 * Hr
        fit.append(nozzle((Rr * 0.8, 0.0, zi), X, P, Rr * 0.2 + 180.0))
        fit.append(nozzle((0.0, 0.0, top0 + dd * 0.8), Z, P, dd * 0.2 + 200.0))
        dish_z = lambda rr_: top0 + dd * math.sqrt(max(0.0, 1.0 - (rr_ / Rr) ** 2))
        fit += spring_safety((Rr * 0.45, 0.0, dish_z(Rr * 0.45) - 6.0), max(22.0, 0.03 * D_))
        fit += gauge_on((-Rr * 0.4, -Rr * 0.2, dish_z(Rr * 0.447) - 6.0), Z, (0.0, -1.0, 0.0), dial_r=max(50.0, 0.05 * D_))
        mh = max(150.0, 0.25 * Rr)
        zm = lh + dd + 0.55 * Hr
        fit.append(revolve([(0.0, mh), (Rr * 0.15 + 60.0, mh), (Rr * 0.15 + 60.0, mh * 1.25), (Rr * 0.15 + 100.0, mh * 1.25),
                            (Rr * 0.15 + 100.0, 0.0)], axis_from=(-Rr * 0.85, 0.0, zm), axis=(-1.0, 0.0, 0.0), n=24,
                           paint='tank'))
        fit.append(cyl((0, 0, lh + 10.0), (0, 0, lh - 120.0), 15.0, n=10, paint='brass'))
        return [("air receiver", [shell]), ("legs and fittings", fit)]
    if kind == 'htank':
        Rt = D_ / 2.0
        Lt = L_
        zc = Rt + 500.0
        dd = 0.2 * D_
        st = [(-dd, 0.0)]
        for i in range(1, 9):
            a = (math.pi / 2) * (1 - i / 8.0)
            st.append((-dd * math.sin(a), Rt * math.cos(a)))
        for i in range(0, 9):
            a = (math.pi / 2) * i / 8.0
            st.append((Lt + dd * math.sin(a), Rt * math.cos(a) if i < 8 else 0.0))
        shell = revolve(st, axis_from=(0.0, 0.0, zc), axis=X, n=n, paint='tank', up0=Z)
        fit = []
        for xs in (0.2 * Lt, 0.8 * Lt):
            fit.append(box(xs - 160.0, xs + 160.0, -Rt * 0.8, Rt * 0.8, 0.0, zc - Rt * 0.6, paint='concrete'))
            arc = [(Rt * math.cos(math.radians(a)), zc + Rt * math.sin(math.radians(a))) for a in range(-40, -141, -10)]
            poly = [(-Rt * 0.78, zc - Rt * 0.6), (Rt * 0.78, zc - Rt * 0.6)] + arc
            fit.append(extrude(poly, xs - 120.0, xs + 120.0, axes='yzx', paint='steel'))
        mh = max(250.0, 0.25 * Rt)
        top = zc + Rt
        fit.append(revolve([(0.0, mh), (300.0, mh), (300.0, mh * 1.25), (340.0, mh * 1.25), (340.0, 0.0)],
                           axis_from=(0.5 * Lt, 0.0, top - 60.0), axis=Z, n=24, paint='tank'))
        for k in range(12):
            a = 2 * math.pi * k / 12
            p = (0.5 * Lt + mh * 1.12 * math.cos(a), mh * 1.12 * math.sin(a), top + 280.0)
            fit.append(hexagon(p, v_add(p, (0, 0, 16.0)), 28.0, paint='steel', up0=X))
        for xn in (0.15 * Lt, 0.85 * Lt):
            fit.append(nozzle((xn, 0.0, top - 60.0), Z, P, 260.0))
        # a vent with a gooseneck
        vx = 0.3 * Lt
        fit.append(cyl((vx, 0, top - 40.0), (vx, 0, top + 400.0), 40.0, n=12, paint='tank'))
        fit.append(torus((vx + 90.0, 0.0, top + 400.0), Y, 90.0, 40.0, n_big=24, n_small=12, a0=math.pi * 0.0,
                         a1=math.pi, paint='tank'))
        return [("horizontal tank", [shell]), ("saddles and fittings", fit)]
    return []


def pump(P, v):
    """An end-suction centrifugal pump and its motor on a baseplate, on a concrete plinth."""
    D = P['D']
    Rc = max(120.0, 1.6 * D)
    wc = max(80.0, 0.8 * D + 40.0)
    Rm = 0.85 * Rc
    plinth = 150.0
    bt = 0.12 * Rc + 30.0
    hc = plinth + bt + max(Rc, Rm) + 60.0
    P2 = pipe_spec(v, idx=max(0, P['idx'] - 1))
    out = []
    xm0 = wc / 2 + 1.95 * Rc
    Lm = 2.4 * Rc
    xm1 = xm0 + Lm
    xs0 = -wc / 2 - 1.2 * D - 60.0
    out.append(box(xs0 - 100.0, xm1 + 0.6 * Rc, -Rm - 160.0, Rm + 160.0, 0.0, plinth, paint='concrete'))
    out.append(box(xs0 + 40.0, xm1 + 0.5 * Rc, -Rm - 60.0, Rm + 60.0, plinth, plinth + bt, paint='steel'))
    # the casing
    out.append(revolve([(-wc / 2, 0.3 * Rc), (-wc / 2, 0.95 * Rc), (-wc / 2 + 12, Rc), (wc / 2 - 12, Rc), (wc / 2, 0.95 * Rc),
                        (wc / 2, 0.42 * Rc)], axis_from=(0.0, 0.0, hc), axis=X, n=40, paint='pump', up0=Z))
    out.append(box(-wc / 2 * 0.9, wc / 2 * 0.9, 0.0, Rc * 0.78, hc, hc + Rc * 0.82, paint='pump'))
    # suction (along -x) and discharge (up)
    Ls = -xs0 - wc / 2 + 20.0
    out.append(nozzle((-wc / 2 + 20.0, 0.0, hc), (-1.0, 0.0, 0.0), P, Ls, paint='pump'))
    out.append(nozzle((0.0, Rc * 0.55, hc + Rc * 0.5), Z, P2, Rc * 0.5 + 0.9 * P2['D'] + 60.0, paint='pump'))
    # feet under the casing
    out.append(box(-wc / 2, wc / 2, -Rc * 0.5, Rc * 0.5, plinth + bt, hc - Rc * 0.7, paint='pump'))
    # bearing frame, shaft, coupling guard
    xb = wc / 2
    out.append(revolve([(xb, 0.42 * Rc), (xb + 0.15 * Rc, 0.42 * Rc), (xb + 0.22 * Rc, 0.3 * Rc), (xb + 1.2 * Rc, 0.3 * Rc),
                        (xb + 1.25 * Rc, 0.36 * Rc), (xb + 1.35 * Rc, 0.36 * Rc), (xb + 1.35 * Rc, 0.0)],
                       axis_from=(0.0, 0.0, hc), axis=X, n=24, paint='pump', up0=Z))
    out.append(box(xb + 0.4 * Rc, xb + 1.1 * Rc, -0.25 * Rc, 0.25 * Rc, plinth + bt, hc - 0.25 * Rc, paint='pump'))
    out.append(cyl((xb + 1.35 * Rc, 0, hc), (xm0, 0, hc), 0.08 * Rc, n=12, paint='steel'))
    out.append(box(xb + 1.45 * Rc, xm0 - 0.1 * Rc, -0.32 * Rc, 0.32 * Rc, hc - 0.32 * Rc, hc + 0.32 * Rc, paint='guard'))
    # the motor, with cooling fins
    st = [(xm0, 0.55 * Rm), (xm0 + 0.12 * Rc, Rm)]
    nf = max(6, int((Lm - 0.5 * Rc) / (0.09 * Rc)))
    for k in range(nf):
        x = xm0 + 0.15 * Rc + (Lm - 0.35 * Rc) * k / nf
        st += [(x, Rm), (x, Rm * 1.07), (x + 0.03 * Rc, Rm * 1.07), (x + 0.03 * Rc, Rm)]
    st += [(xm1 - 0.12 * Rc, Rm), (xm1, 0.9 * Rm), (xm1 + 0.35 * Rc, 0.92 * Rm), (xm1 + 0.42 * Rc, 0.6 * Rm),
           (xm1 + 0.42 * Rc, 0.0)]
    out.append(revolve(st, axis_from=(0.0, 0.0, hc), axis=X, n=40, paint='motor', up0=Z))
    out.append(box(xm0 + 0.35 * Lm, xm0 + 0.65 * Lm, -0.35 * Rm, 0.35 * Rm, hc + Rm * 0.9, hc + Rm * 1.4, paint='motor'))
    for xf in (xm0 + 0.2 * Lm, xm0 + 0.8 * Lm):
        out.append(box(xf - 0.1 * Rc, xf + 0.1 * Rc, -Rm * 0.8, Rm * 0.8, plinth + bt, hc - Rm * 0.6, paint='motor'))
    for x in (xs0 + 80.0, xm1 + 0.4 * Rc):
        for sy in (-1, 1):
            p = (x, sy * (Rm + 20.0), plinth + bt)
            out.append(hexagon(p, v_add(p, (0, 0, 18.0)), 30.0, paint='steel', up0=X))
    return [("pump and motor", out)]


# ---------------------------------------------------------------------------
# Reading lines from the model (from 3D Soil & Waste Pipes)
# ---------------------------------------------------------------------------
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




def _r_is_group(e):
    return getattr(e, 'mesh', None) is not None and not hasattr(e, 'loop')


def _r_vpos(v):
    p = _pos(v)
    if p is None and v is not None:
        p = _pos(getattr(v, 'position', None)) if getattr(v, 'position', None) is not None else None
    return p


def _r_edge_ends(e):
    """A line's two ends as (x, y, z), or None if it isn't a line."""
    for a, b in (('a', 'b'), ('v0', 'v1'), ('v1', 'v2'), ('start', 'end')):
        pa, pb = getattr(e, a, None), getattr(e, b, None)
        if pa is None or pb is None:
            continue
        p, q = _r_vpos(pa), _r_vpos(pb)
        if p is not None and q is not None:
            return p, q
    return None


def _r_is_face(e):
    if _r_is_group(e):
        return False
    if hasattr(e, 'loop') or 'face' in type(e).__name__.lower():
        return True
    return hasattr(e, 'vertices') and _r_edge_ends(e) is None


def _r_m_from_q(q):
    if q is None:
        return None
    try:
        d = list(q.data())                     # column by column
    except Exception:
        return None
    return [[float(d[c * 4 + r]) for c in range(4)] for r in range(4)]


def _r_m_mul(a, b):
    return [[sum(a[r][k] * b[k][c] for k in range(4)) for c in range(4)] for r in range(4)]


def _r_m_apply(m, p):
    if m is None:
        return p
    return tuple(m[r][0] * p[0] + m[r][1] * p[1] + m[r][2] * p[2] + m[r][3] for r in range(3))


def _r_iter_placements(group, base=None):
    try:
        from core.group import iter_placements
        yield from iter_placements(group, base)
        return
    except ImportError:
        pass
    m = getattr(group, 'xform', None)
    if base is not None:
        m = base if m is None else base * m
    yield group, m
    for ch in getattr(group, 'children', None) or ():
        yield from _r_iter_placements(ch, m)


def _r_ctx_world(scene):
    """Where an open group's own space sits in the model, or None at the top."""
    ctx = getattr(scene, 'edit_group', None)
    if ctx is None:
        return None
    for top in _items(getattr(scene, 'groups', None)):
        for g, m in _r_iter_placements(top):
            if g is ctx:
                return _r_m_from_q(m)
    return _r_m_from_q(getattr(ctx, 'xform', None))


def _r_chain(segs, tol=1e-7):
    """Joins line segments [(a, b)] end to end: [(points, closed)]. Where three or more
    lines meet, a chain stops there."""
    def key(p):
        return (int(round(p[0] / tol)), int(round(p[1] / tol)), int(round(p[2] / tol)))
    segs = [(a, b) for a, b in segs if key(a) != key(b)]
    ends = {}
    for k, (a, b) in enumerate(segs):
        ends.setdefault(key(a), []).append(k)
        ends.setdefault(key(b), []).append(k)
    used = [False] * len(segs)

    def walk(k, kp):
        out = []
        while True:
            used[k] = True
            a, b = segs[k]
            p, kp = (b, key(b)) if key(a) == kp else (a, key(a))
            out.append(p)
            cand = [j for j in ends.get(kp, []) if not used[j]]
            if len(ends.get(kp, [])) != 2 or not cand:
                return out, kp
            k = cand[0]
    chains = []
    order = sorted(range(len(segs)), key=lambda k: -max(len(ends[key(segs[k][0])]) != 2,
                                                          len(ends[key(segs[k][1])]) != 2))
    for k0 in order:
        if used[k0]:
            continue
        a, b = segs[k0]
        if len(ends[key(a)]) == 2 and len(ends[key(b)]) != 2:
            a, b = b, a
        used[k0] = True
        fwd, kend = [], key(b)
        cand = [j for j in ends.get(key(b), []) if not used[j]]
        if len(ends.get(key(b), [])) == 2 and cand:
            fwd, kend = walk(cand[0], key(b))
        if kend == key(a) and len(fwd) >= 2:
            chains.append(([a, b] + fwd[:-1], True))
            continue
        back = []
        cand = [j for j in ends.get(key(a), []) if not used[j]]
        if len(ends.get(key(a), [])) == 2 and cand:
            back, _k = walk(cand[0], key(a))
        chains.append((list(reversed(back)) + [a, b] + fwd, False))
    return chains


def route_lines(scene, selection):
    """The lines you've selected, joined end to end: [(points, closed)] in the model. With a
    group selected instead, the loose lines in it (lines not round any face)."""
    sel = list(selection or [])
    m0 = _r_ctx_world(scene)
    segs = []
    for e in sel:
        if _r_is_group(e) or _r_is_face(e):
            continue
        ends = _r_edge_ends(e)
        if ends:
            segs.append((_r_m_apply(m0, ends[0]), _r_m_apply(m0, ends[1])))
    if not segs:
        for g in sel:
            if not _r_is_group(g):
                continue
            for pg, q in _r_iter_placements(g):
                m = _r_m_from_q(q)
                if m0 is not None:
                    m = m0 if m is None else _r_m_mul(m0, m)
                for e in _items(getattr(getattr(pg, 'mesh', None), 'edges', None)):
                    if _items(getattr(e, 'faces', None)):
                        continue
                    ends = _r_edge_ends(e)
                    if ends:
                        segs.append((_r_m_apply(m, ends[0]), _r_m_apply(m, ends[1])))
    if not segs:
        return []
    span = max(v_len(v_sub(b, a)) for a, b in segs)
    return _r_chain(segs, tol=max(1e-9, span * 1e-7))




def _soften_pipe_edges(mesh, made_faces, max_angle=30.0):
    """Softens (hides and smooths) the edges between faces that meet at less than max_angle
    degrees - round the pipes and along the bends - so a pipe looks smooth and shows its
    real colour from a distance (all its lines made it look black). Sharp edges stay.
    made_faces: [(face, normal)] as they were added. (As 3D Blend does it.)"""
    def items(x):
        if x is None:
            return []
        if isinstance(x, dict):
            return list(x.values())
        try:
            return list(x)
        except Exception:
            return []

    def val(o, name):
        x = getattr(o, name, None)
        if callable(x):
            try:
                x = x()
            except Exception:
                return None
        return x

    def xyz(p):
        if p is None:
            return None
        try:
            if callable(getattr(p, 'x', None)):
                return (float(p.x()), float(p.y()), float(p.z()))
            if hasattr(p, 'x'):
                return (float(p.x), float(p.y), float(p.z))
            return (float(p[0]), float(p[1]), float(p[2]))
        except Exception:
            return None

    normals = {}

    def normal_of(f):
        k = id(f)
        if k not in normals:
            nrm = None
            pts = [xyz(v) for v in items(val(f, 'vertices'))]
            pts = [q for q in pts if q is not None]
            if len(pts) >= 3:
                nrm = v_norm(_newell(pts))
            if nrm is None or v_len(nrm) < 0.5:
                nrm = xyz(val(f, 'normal'))
                nrm = v_norm(nrm) if nrm else None
            normals[k] = nrm
        return normals[k]

    # IngeTrazo's edges know their faces and have a 'soft' setting
    cos_lim = math.cos(math.radians(max_angle))
    soft = 0
    for e in items(val(mesh, 'edges')):
        fs = items(val(e, 'faces'))
        if len(fs) != 2:
            continue
        n1, n2 = normal_of(fs[0]), normal_of(fs[1])
        if n1 is None or n2 is None:
            continue
        if v_dot(n1, n2) >= cos_lim:
            try:
                e.soft = True
                soft += 1
            except Exception:
                pass
    return soft




class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))

def _paint_attrs(scene, name, rgb):
    """The face paint for a kind of piece: a material of its own in the document, set to rgb. If the document
    already has that material in another colour (an earlier build with other colours), a second one is made
    with the colour in its name, so every build keeps the colours it was built with."""
    colour = (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
    base = "Eddy - Pipework " + name
    mats = getattr(scene, 'materials', None)
    if mats is not None:
        try:
            mname = base
            mat = mats.get(mname)
            if mat is not None and not _mat_is(mat, colour):
                mname = "%s (%d, %d, %d)" % (base, rgb[0], rgb[1], rgb[2])
                mat = mats.get(mname)
            if mat is None:
                from core.materials import Material
                mat = mats[mname] = Material(mname, color=colour, opacity=1.0)
            return dict(mat.face_attrs())
        except Exception as e:
            print("%s: colour: %s" % (PLUGIN_NAME, e))
    return {"color": colour}


def _mat_is(mat, colour):
    """True if the material is (near enough) this colour - or if its colour can't be read."""
    c = getattr(mat, 'color', None)
    if c is None:
        try:
            c = dict(mat.face_attrs()).get('color')
        except Exception:
            c = None
    try:
        c = tuple(float(x) for x in c)[:3]
        if max(c) > 1.5:
            c = tuple(x / 255.0 for x in c)
        return all(abs(a - b) < 0.01 for a, b in zip(c, colour))
    except Exception:
        return True




class AutoSpin(QDoubleSpinBox):
    """A size box where 0 means 'auto'. The box itself only ever holds a plain number, so you can
    type straight into it; what auto comes to is shown in the label beside it ('auto 320 mm').
    The up arrow from 0 starts at the auto size instead of 1 mm."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._auto = None

    def stepBy(self, steps):
        if steps > 0 and self.value() <= self.minimum() and self._auto:
            self.setValue(min(self.maximum(), round(self._auto, self.decimals())))
            return
        super().stepBy(steps)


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


def _safe_name(name):
    return "".join(c if c.isalnum() or c in " -_" else "_" for c in name).strip() or "preset"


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


def save_preset(name, values):
    os.makedirs(PRESET_DIR, exist_ok=True)
    d = {'name': name}
    d.update({k: values[k] for k in DEFAULTS if k in values})
    with open(os.path.join(PRESET_DIR, _safe_name(name) + ".json"), "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2)


# --- Eddy's 3D plugins: the 'Start here' page - a few steps, one at a time, with Back and Next ---
class StartHere:
    """The 'Start here' page: steps to go through one at a time. Each step has its own copies of the boxes
    from the other pages ('mirrors'), kept in step with them both ways - so filling in a step fills in the
    page it belongs to, and the other pages are still there to fine-tune afterwards.
    steps: [(title, words, [item...])] where an item is one of
      ('spin', key_in_dlg_sp)              a size box from dlg.sp
      ('combo', label, combo)              a drop-down list
      ('check', tick)                      a tick box
      ('line', label, line_edit)           a text box
      ('spinint', label, int_spin_box)     a whole-number box
      ('note', words)                      a grey note
      ('button', words, callback)          a button
      ('widget', label, widget)            any widget of its own (not mirrored)
    on_show: {step number: callback} - run when that step is shown."""

    def __init__(self, dlg, page, steps, on_show=None, intro="", skip=None):
        from PySide6.QtWidgets import QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QPushButton, QWidget
        self.dlg = dlg
        self.on_show = on_show or {}
        self.skip = skip or {}
        self.pages = []
        self._sync = False
        lay = QVBoxLayout(page)
        if intro:
            li = QLabel(intro)
            li.setWordWrap(True)
            li.setStyleSheet("color: gray;")
            lay.addWidget(li)
        self.lbl_step = QLabel()
        self.lbl_step.setWordWrap(True)
        lay.addWidget(self.lbl_step)
        for title, words, items in steps:
            w = QWidget()
            fl = QFormLayout(w)
            if words:
                lw = QLabel(words)
                lw.setWordWrap(True)
                fl.addRow(lw)
            for it in items:
                try:
                    self._add(fl, it)
                except Exception as e:
                    print("Start here: a box left out: %s" % e)
            lay.addWidget(w)
            w.setVisible(False)
            self.pages.append((title, w))
        lay.addStretch(1)
        row = QHBoxLayout()
        self.b_back = QPushButton("< Back")
        self.b_next = QPushButton("Next >")
        self.b_back.clicked.connect(lambda: self.go(self.at - 1, -1))
        self.b_next.clicked.connect(lambda: self.go(self.at + 1, 1))
        self.b_next.setStyleSheet("QPushButton { background-color: #2e7d32; color: white; font-weight: bold; "
                                  "padding: 5px 14px; border-radius: 4px; }"
                                  "QPushButton:hover { background-color: #388e3c; }"
                                  "QPushButton:disabled { background-color: palette(button); color: gray; }")
        self.lbl_next = QLabel("")
        self.lbl_next.setStyleSheet("color: #2e7d32; font-weight: bold;")
        self.b_again = QPushButton("\u21ba Start again")
        self.b_again.setToolTip("Back to step 1.")
        self.b_again.clicked.connect(lambda: self.go(0))
        row.addWidget(self.b_back)
        row.addWidget(self.b_again)
        row.addStretch(1)
        row.addWidget(self.lbl_next)
        row.addWidget(self.b_next)
        lay.addLayout(row)
        self.at = 0
        self.go(0)

    def _add(self, fl, it):
        from PySide6.QtWidgets import QLabel, QPushButton, QCheckBox, QComboBox, QDoubleSpinBox, QLineEdit, QSpinBox
        kind = it[0]
        if kind == 'warn':
            n_ = QLabel("\u26a0  " + it[1])
            n_.setWordWrap(True)
            n_.setStyleSheet("QLabel { background-color: #fff3cd; color: #7a4a00; border: 2px solid #e0a800; border-radius: 5px; padding: 6px; font-weight: bold; }")
            fl.addRow(n_)
        elif kind == 'note':
            n_ = QLabel(it[1])
            n_.setWordWrap(True)
            n_.setStyleSheet("color: gray;")
            fl.addRow(n_)
        elif kind == 'button':
            b = QPushButton(it[1])
            b.clicked.connect(lambda *_a, f=it[2]: f())
            fl.addRow(b)
        elif kind == 'widget':
            if it[1]:
                fl.addRow(it[1], it[2])
            else:
                fl.addRow(it[2])
        elif kind == 'spin':
            main, lab = self.dlg.sp[it[1]]
            m = AutoSpin()
            m.setDecimals(main.decimals())
            m.setRange(main.minimum(), main.maximum())
            m.setSuffix(main.suffix())
            m.setValue(main.value())
            m.setToolTip(main.toolTip())
            import re as _re
            ml = QLabel(_re.sub(r'^[A-Z]{1,2}\s{2,}', '', lab.text()))   # no Key letters on Start here
            ml.setToolTip(main.toolTip())
            fl.addRow(ml, m)
            self._pair(m.valueChanged, lambda v, mn=main: mn.setValue(v),
                       main.valueChanged, lambda v, mi=m: mi.setValue(v), m)
            self._enable(m, main, ml)
            self._spins = getattr(self, '_spins', [])
            self._spins.append((m, main))
        elif kind == 'spinint':
            main = it[2]
            m = QSpinBox()
            m.setRange(main.minimum(), main.maximum())
            m.setValue(main.value())
            m.setToolTip(main.toolTip())
            fl.addRow(it[1], m)
            self._pair(m.valueChanged, lambda v, mn=main: mn.setValue(v),
                       main.valueChanged, lambda v, mi=m: mi.setValue(v), m)
            self._enable(m, main, fl.labelForField(m))
        elif kind == 'combo':
            main = it[2]
            m = QComboBox()
            for i in range(main.count()):
                m.addItem(main.itemText(i), main.itemData(i))
            m.setCurrentIndex(main.currentIndex())
            m.setToolTip(main.toolTip())
            fl.addRow(it[1], m)
            self._pair(m.currentIndexChanged, lambda i, mn=main: mn.setCurrentIndex(i),
                       main.currentIndexChanged, lambda i, mi=m: mi.setCurrentIndex(i), m)
            self._enable(m, main, fl.labelForField(m))
        elif kind == 'check':
            main = it[1]
            m = QCheckBox(main.text())
            m.setChecked(main.isChecked())
            m.setToolTip(main.toolTip())
            fl.addRow(m)
            self._pair(m.toggled, lambda on, mn=main: mn.setChecked(on),
                       main.toggled, lambda on, mi=m: mi.setChecked(on), m)
            self._enable(m, main)
        elif kind == 'line':
            main = it[2]
            m = QLineEdit()
            m.setText(main.text())
            m.setPlaceholderText(main.placeholderText())
            m.setToolTip(main.toolTip())
            fl.addRow(it[1], m)
            self._pair(m.textChanged, lambda t, mn=main: mn.setText(t) if mn.text() != t else None,
                       main.textChanged, lambda t, mi=m: mi.setText(t) if mi.text() != t else None, m)
            self._enable(m, main, fl.labelForField(m))

    def _pair(self, sig_m, to_main, sig_main, to_m, m):
        """Keeps a mirror and the box it copies in step, both ways, without going round in circles."""
        def a(*args):
            if self._sync:
                return
            self._sync = True
            try:
                to_main(*args)
            finally:
                self._sync = False

        def b(*args):
            if self._sync:
                return
            self._sync = True
            try:
                m.blockSignals(True)
                to_m(*args)
            finally:
                m.blockSignals(False)
                self._sync = False
        sig_m.connect(a)
        sig_main.connect(b)

    def _enable(self, m, main, lab=None):
        """Greyed out when the box it copies is (checked whenever the step is shown)."""
        self._en = getattr(self, '_en', [])
        self._en.append((m, main, lab))

    def refresh_enabled(self):
        """What doesn't apply (greyed out on its own page) is hidden here, to keep the steps simple."""
        for m, main, lab in getattr(self, '_en', []):
            try:
                on = main.isEnabled()
                m.setVisible(on)
                if lab is not None:
                    lab.setVisible(on)
            except Exception:
                pass

    def sync_ranges(self):
        """After the size boxes change between real and model mm: the copies here follow."""
        for m, main in getattr(self, '_spins', []):
            try:
                m.blockSignals(True)
                m.setDecimals(main.decimals())
                m.setRange(main.minimum(), main.maximum())
                m.setSuffix(main.suffix())
                m.setValue(main.value())
            finally:
                m.blockSignals(False)

    def _skipped(self, k):
        f = self.skip.get(k)
        try:
            return bool(f and f())
        except Exception:
            return False

    def go(self, k, way=1):
        k = max(0, min(len(self.pages) - 1, k))
        while self._skipped(k) and 0 < k < len(self.pages) - 1:
            k += 1 if way >= 0 else -1
        self.at = k
        for i, (_t, w) in enumerate(self.pages):
            w.setVisible(i == k)
        self.lbl_step.setText("<b>Step %d of %d: %s</b>" % (k + 1, len(self.pages), self.pages[k][0]))
        self.b_back.setEnabled(k > 0)
        try:
            self.b_again.setEnabled(k > 0)
        except Exception:
            pass
        self.b_next.setEnabled(k < len(self.pages) - 1)
        shown = [i for i in range(len(self.pages)) if not self._skipped(i)]
        nxt = [i for i in shown if i > k]
        try:
            if nxt:
                self.lbl_next.setText("Press Next for: %s" % self.pages[nxt[0]][0])
            else:
                self.lbl_next.setText("")
        except Exception:
            pass
        if k in shown:
            self.lbl_step.setText("<b>Step %d of %d: %s</b>" % (shown.index(k) + 1, len(shown), self.pages[k][0]))
        f = self.on_show.get(k)
        if f:
            try:
                f()
            except Exception as e:
                print("Start here: %s" % e)
        self.refresh_enabled()
# --- 'Start here' page (end) ---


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
        hidden = getattr(self, '_hidden', set())
        shown = [b for i, b in enumerate(self._buttons) if i not in hidden]
        n = len(shown)
        per = max(1, -(-n // self._rows))         # tabs on each row
        for b in self._buttons:
            self._grid.removeWidget(b)
        for i, b in enumerate(self._buttons):
            b.setVisible(b in shown)
        for i, b in enumerate(shown):
            self._grid.addWidget(b, i // per, i % per)

    def setTabVisible(self, i, on):
        """Shows or hides a page's tab (a hidden page can't be picked; if it was open, the first shows)."""
        self._hidden = getattr(self, '_hidden', set())
        was = i in self._hidden
        if on:
            self._hidden.discard(i)
        else:
            self._hidden.add(i)
        if was != (not on):
            self._relayout()
            if not on and self.currentIndex() == i:
                self.setCurrentIndex(0)

    def addTab(self, widget, title):
        b = QPushButton(title.replace("&", "&&"))      # "&" shown as itself, not as a shortcut mark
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
        return self._buttons[i].text().replace("&&", "&") if 0 <= i < len(self._buttons) else ""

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




MARK_DEFAULT_PX = 5
MARK_DEFAULT_RGB = (255, 214, 0)          # bright yellow, with a dark edge round it
AXIS_NAMES = ("red (X)", "green (Y)", "blue (Z, up and down)")
AXIS_RGB = ((230, 40, 40), (40, 170, 60), (40, 90, 235))


def _px(vp, q):
    """Screen position of a world point, or None (behind the camera)."""
    f = getattr(vp, 'world_to_pixel', None) or getattr(vp, '_world_to_pixel', None)
    if f is None:
        return None
    try:
        r = f(q)
    except Exception:
        return None
    if r is None:
        return None
    try:
        return float(r[0]), float(r[1])
    except Exception:
        try:
            return float(r.x()), float(r.y())
        except Exception:
            return None


def _mark_segments_px(vp, segs):
    """World segments [(a, b)] as screen segments, cut to the view."""
    out = []
    clip = getattr(vp, '_clip_pixel_line', None)
    for a, b in segs:
        pa, pb = _px(vp, QVector3D(*a)), _px(vp, QVector3D(*b))
        if pa is None or pb is None:
            continue
        if clip is not None:
            try:
                seg = clip(pa, pb, margin=0.0)
            except Exception:
                seg = (pa, pb)
            if seg is None:
                continue
            pa, pb = seg
        out.append((pa, pb))
    return out


def make_mark_tool(dlg):
    """The clicking tool, made here (not at module level, so it gets no menu entry of its own)."""
    from PySide6.QtCore import Qt

    class _MarkTool(Tool):
        name = "Industrial & Yard - mark the run"
        shortcut = None
        uses_snap = True
        wireframe_color = (1.0, 0.84, 0.0, 1.0)

        def on_activate(self, viewport):
            dlg.mark_hover = None

        def on_deactivate(self, viewport):
            dlg.mark_hover = None
            dlg.mark_tool_gone(self)

        def on_hover(self, ctx):
            try:
                q = ctx.world
                dlg.mark_hover = dlg.mark_snap(dlg.mark_constrain((float(q.x()), float(q.y()), float(q.z()))))
                ctx.viewport.update()
            except Exception:
                pass

        def on_click(self, ctx):
            try:
                q = ctx.world
                dlg.mark_clicked(dlg.mark_snap(dlg.mark_constrain((float(q.x()), float(q.y()), float(q.z())))))
            except Exception as e:
                print("%s: marking: %s" % (PLUGIN_NAME, e))

        def on_double_click(self, ctx):
            dlg.mark_finish_run()

        def on_key(self, viewport, key, modifiers):
            return dlg.mark_key(key)

        def on_cancel(self, viewport):
            # IngeTrazo sends Esc to the tool here: end this line, or (again) finished marking
            dlg.mark_key(Qt.Key_Escape)

        def status_clause(self):
            lk = dlg.mark_lock
            t = ("Locked to %s. " % AXIS_NAMES[lk]) if lk is not None else ""
            return (t + "Mark the run: click the points. Arrows lock to an axis (Right = red, Left = green, "
                    "Up = blue, Down = free). Esc, right-click, Enter or double-click = end this line, "
                    "Esc or right-click again = finished marking, Backspace = take the last point off")

        def rubber_band_lines(self):
            return []                 # the plugin draws its own thick line instead
    return _MarkTool()



# ---------------------------------------------------------------------------
# Dialog - laid out like the other plugins: pictures on the left, pages on the right
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Settings, presets and the help text
# ---------------------------------------------------------------------------
DEFAULTS = {
    'what': 'run', 'part': 'gate', 'standard': 'uk', 'size': 6, 'service': 'steam', 'colour_mode': 'bands',
    'finish': 'black', 'lagging': 'none', 'lag_t': 50.0, 'hollow': False, 'sides': 24, 'smooth': 1.0,
    'joint': 'flanged', 'max_len': 6000.0, 'flange_bends': True, 'bend': 'long', 'bend_r': 600.0,
    'end_start': 'flange', 'end_finish': 'blind', 'valve_type': 'gate', 'valve_where': 'start', 'gauges': True,
    'support': 'stands', 'sup_space': 3000.0, 'ground': 0.0, 'hang_h': 600.0, 'hang_beam': True,
    'wall_side': 'left', 'wall_off': 300.0, 'band_every': 4000.0, 'stub': 150.0, 'eq_d': 1500.0,
    'eq_l': 3000.0, 'chimney': 3000.0, 'flues': 2, 'rivets': True, 'paint': True, 'min_rod': 12.0,
    'branches': 5.0, 'branch_drop': 2.0, 'pump_where': 'none', 'pump_type': 'circ', 'thermos': False,
    'part_ends': 'flanged', 'pipe_len': 1000.0, 'elbow_ang': 60.0, 'chain_start': 'middle', 'chain_dir': 'x',
    'turn': 'left', 'piece_len': 1000.0, 'chain_end_s': 'open', 'chain_end_f': 'blind', 'bucket_fill': 'empty', 'gas_litres': 27.0,
    'flag_style': 'rolled', 'fit_w': 0.0, 'fit_d': 0.0, 'fit_h': 0.0,
}
# sensible sizes for each bit of plant: (diameter, height or length)
PLANT_SIZES = {'vboiler': (1500.0, 3000.0), 'lboiler': (2100.0, 7000.0), 'receiver': (900.0, 1800.0),
               'htank': (2000.0, 5000.0), 'gasholder': (20000.0, 15000.0), 'expvessel': (600.0, 900.0),
               'gasholder_simple': (20000.0, 15000.0)}

BUILTIN_PRESETS = {
    "UK steam main - lagged (canvas), flanged": dict(
        standard='uk', size=6, service='steam', colour_mode='bands', finish='black', lagging='canvas', lag_t=50.0,
        joint='flanged', bend='long', flange_bends=True, valve_type='gate', valve_where='both', gauges=True,
        support='stands', end_start='flange', end_finish='blind'),
    "UK boiler house - black steam pipe on the wall": dict(
        standard='uk', size=5, service='steam', colour_mode='bands', finish='black', lagging='none', joint='flanged',
        bend='long', flange_bends=True, valve_type='globe', valve_where='start', gauges=True, support='wall',
        end_start='valve_blind', end_finish='blind'),
    "UK water main - green with blue bands": dict(
        standard='uk', size=7, service='water_d', colour_mode='all', lagging='none', joint='flanged', bend='long',
        flange_bends=False, valve_type='gate', valve_where='middle', gauges=False, support='sleepers',
        end_start='blind', end_finish='blind'),
    "UK compressed air - small bore, screwed": dict(
        standard='uk', size=2, service='air', colour_mode='all', lagging='none', joint='screwed', bend='short',
        valve_type='ball', valve_where='end', gauges=True, support='wall', end_start='cap', end_finish='cap'),
    "USA refinery rack - insulated steam": dict(
        standard='usa', size=7, service='steam', colour_mode='bands', finish='grey', lagging='alu', lag_t=75.0,
        joint='flanged', bend='long', flange_bends=True, valve_type='gate', valve_where='both', gauges=True,
        support='rack', end_start='flange', end_finish='blind'),
    "USA fire water - red": dict(
        standard='usa', size=6, service='fire', colour_mode='all', lagging='none', joint='flanged', bend='long',
        flange_bends=False, valve_type='butterfly', valve_where='start', gauges=True, support='stands',
        end_start='flange', end_finish='blind'),
    "Europe steam - DIN red, on hangers": dict(
        standard='euro', size=6, service='steam', colour_mode='all', lagging='none', joint='welded', bend='long',
        valve_type='globe', valve_where='both', gauges=True, support='hangers', end_start='flange',
        end_finish='cap'),
    "Europe water - green, welded": dict(
        standard='euro', size=7, service='water', colour_mode='all', lagging='none', joint='welded', bend='long',
        valve_type='butterfly', valve_where='middle', gauges=False, support='sleepers', end_start='flange',
        end_finish='blind'),
}

INFO_TEXT = (
    "<b>A pipe run</b>: on the <b>Mark the run</b> page click <b>Mark the run</b> and click where the pipe goes, "
    "corner to corner (snapping works as usual; the window hides while you mark - Esc or right-click ends a line, "
    "again when you've finished). Or draw lines yourself and select them. Then <b>Build along the lines</b>. "
    "Each corner gets a bend, each pipe length a joint, and the valves, ends and supports you've picked. Lines that "
    "meet in a T make a branch; lines that meet end to end make one run.<br>"
    "<b>A single part</b>: pick it from the pictures on the <b>Parts</b> page (it shows in the Preview) and click "
    "<b>Add the part</b>. With a line selected it "
    "goes at the start of the line, pointing along it; otherwise at the middle of the model.<br>"
    "Everything is built full size - Scale Studio scales it down to print. The run goes into one group with "
    "'(one piece)' in its name, so Scale Studio prints it as one piece. The pipe itself is one smooth solid; "
    "bolts, wheels and supports sit on it.<br>"
    "Sizes and flanges: UK = BS 10 Table E (imperial, the steam era); USA = ASME B16.5 Class 150; Europe = "
    "EN 1092-1 PN16 (modern UK plant uses this one). Colours: BS 1710, ASME A13.1, DIN 2403.")

EDDY_TIPS = {
    "What to make": "A pipe run built along the lines you mark (or select) - or a single part (a valve, boiler, "
                    "pump, tank...).",
    "Standard": "Whose pipe sizes, flanges and colour code: UK (BS 10 Table E, the steam era), USA (ASME Class 150) "
                "or Europe (EN 1092 PN16 - modern UK too).",
    "Pipe size": "The pipe's nominal size. Its outside diameter, flange size and number of bolts follow the "
                 "standard (see the Key).",
    "What it carries": "What's in the pipe - this picks its colour from the standard's colour code.",
    "Colour": "The whole pipe in the colour of what it carries, colour bands on a plain pipe (BS 1710 style), "
              "or just a plain finish.",
    "Plain finish": "The colour of the pipe when it isn't all in the code colour.",
    "Lagging": "Insulation round the pipe: aluminium cladding (with raised bands where the sheets overlap) or old "
               "canvas / plaster lagging (white, with straps). It stops short of the flanges and valves.",
    "Lagging thickness": "How thick the lagging is (added to the pipe all round).",
    "Hollow pipe (bore)": "Ticked, the pipe has a hole right through, so the open ends look like pipe. Leave it "
                          "unticked for printing small - a solid rod prints better.",
    "Roundness": "How many flat sides the pipe has. More is rounder but heavier for IngeTrazo.",
    "Joints": "How the pipe lengths are joined: flanges (bolted), welds (a small bead) or screwed sockets "
              "(small bore). Hidden under lagging, except flanges.",
    "Pipe length": "A joint every this far along a straight (pipe comes in lengths - about 6 m / 20 ft).",
    "Flanges at the bends": "Ticked, each bend is a flanged elbow - a flange joint at each end of it.",
    "Bends": "How the corners are turned: long radius elbows (1.5 x the pipe), short radius (1 x), sharp mitred "
             "corners, or an easy bend of your own radius.",
    "Bend radius": "For 'Easy bend': the radius of the bend, to the middle of the pipe.",
    "Start of the run": "What's on the first end of the run.",
    "End of the run": "What's on the last end of the run.",
    "Valve": "The kind of valve put in the run.",
    "Pumps go": "Pumps (or a separator or strainer) put in the run, like the valves - bolted in with flanges.",
    "Pump": "Which pump goes in the run: an inline circulating pump (motor out to the side, control box on its "
            "end), a twin-head one, a vertical inline pump (motor standing on top), a dirt / air separator or a "
            "Y-strainer.",
    "Thermometer before each valve and pump": "A dial thermometer in its pocket, just before each valve and pump.",
    "Valves go": "Where valves go: at the start, the end, both, or in the middle of every straight long enough.",
    "Pressure gauge after each valve": "A pressure gauge on a syphon (pigtail) and cock, just after each valve.",
    "Supports": "What holds the pipe up. Stands, pipe racks and concrete sleepers go down to the ground; hangers "
                "go up; wall brackets go to a wall to the side. Upright pipes get clamps.",
    "Support spacing": "About how far apart the supports are along a straight.",
    "Ground height": "Where the ground is (height in the model, mm) - stands, racks and sleepers go down to it.",
    "Hanger rod length": "How far above the pipe the hangers are fixed.",
    "Steel beam over the hangers": "Ticked, each hanger hangs from a short steel beam.",
    "Wall is on the": "Which side of the run the wall is (looking along the run from its start).",
    "Wall distance": "From the middle of the pipe to the wall.",
    "Colour bands every": "How far apart the colour bands are along a long straight (they also go next to each "
                          "valve and flange joint).",
    "Thicken thin parts to at least": "Valve wheels and their spokes, stems, gauge pipes, U-bolts, hanger rods, handles, "
                                      "hoses, spouts, chains and bails are never made thinner than this (real-world mm "
                                      "across), so they still print when scaled down. About 12 mm for resin at 1:76-1:80, "
                                      "20-30 mm for FDM or smaller scales; 0 = true to life.",
    "Paint the parts": "Ticked, every part is coloured (pipe in its code colour, valves, wheels, bolts...).",
    "Part": "The part to add.",
    "Pipe stubs": "Short pieces of pipe either side of a valve or fitting, with their flanges bolted on. 0 = just "
                  "the valve or fitting.",
    "Diameter": "For boilers and tanks: how big round it is.",
    "Branches": "For the manifold: how many branches come off the main pipe.",
    "Branch size (sizes smaller)": "For the manifold: how many pipe sizes smaller the branches are than the main "
                                   "pipe (0 = the same size).",
    "Height / length": "For boilers and tanks: how tall (upright ones) or long (lying down).",
    "Chimney height": "For the vertical boiler: the chimney above the crown.",
    "Flues": "Lancashire boilers have 2 flues (fire tubes), Cornish boilers 1.",
    "Rivets": "Ticked, rows of rivet heads at the boiler's seams.",
    "Build along the lines": "Builds the pipe along your marked runs, or the lines you've selected.",
    "Add the part": "Adds the part - at the start of a selected line, or at the middle of the model.",
    "@b_build": "Builds what's picked in 'What to make'.",
}


def _combo_items_sizes(std):
    return [(lab, i) for i, (lab, *_r) in enumerate(STANDARDS[std]['sizes'])]


def _combo_items_services(std):
    return [(lab, k) for lab, k, _rgb, _aux in SERVICES[std]]


# ---------------------------------------------------------------------------
# Preview and key
# ---------------------------------------------------------------------------
VIEW = v_norm((0.9, -1.35, 0.85))
LIGHT = v_norm((0.4, -0.6, 1.0))


def preview_groups(v):
    if v.get('what') == 'chain':
        ch = v.get('chain') or [dict(k='pipe', len=float(v.get('piece_len', 1000.0)))]
        groups, _e = build_chain(ch, v, (0.0, 0.0, 0.0), X, Z, v.get('chain_end_s', 'open'), v.get('chain_end_f', 'open'))
        return groups, "Piece by piece: %d piece%s" % (len(ch), "" if len(ch) == 1 else "s"), ""
    if v.get('what') == 'part':
        k = v.get('part', 'gate')
        groups = build_part(k, v)
        cap = PART_NAMES.get(k, k)
        if k not in BIG_PARTS:
            cap += " - %s %s" % (STANDARDS[v.get('standard', 'uk')]['short'], pipe_spec(v)['label'])
        return groups, cap, ""
    P = pipe_spec(v)
    D = P['D']
    a = max(2500.0, 22.0 * D)
    b = max(1800.0, 14.0 * D)
    h = max(1200.0, float(v.get('ground', 0.0)) + 6.0 * D + 600.0)
    vv = dict(v)
    vv['max_len'] = min(float(v.get('max_len', 6000.0)), a * 0.55)
    vv['sup_space'] = min(float(v.get('sup_space', 3000.0)), a * 0.45)
    vv['band_every'] = min(float(v.get('band_every', 4000.0)), a * 0.5)
    groups, notes, L, _P = build_run([([(0.0, 0.0, h), (a, 0.0, h), (a, b, h)], False)], vv)
    cap = "%s %s %s" % (STANDARDS[v.get('standard', 'uk')]['short'], P['label'],
                        next((lab for lab, k in _combo_items_services(v.get('standard', 'uk'))
                              if k == v.get('service')), ""))
    return groups, cap + " (a sample run)", "; ".join(notes)


def _split_big(pts, max_len, out):
    """Big faces cut into small triangles, so the painter's sort draws small raised details in front of them."""
    tris = [(pts[0], pts[j], pts[j + 1]) for j in range(1, len(pts) - 1)]
    while tris:
        a, b, c = tris.pop()
        la, lb, lc = v_len(v_sub(b, a)), v_len(v_sub(c, b)), v_len(v_sub(a, c))
        m = max(la, lb, lc)
        if m <= max_len or len(out) > 400:
            out.append([a, b, c])
        elif m == la:
            d = v_lerp(a, b, 0.5)
            tris += [(a, d, c), (d, b, c)]
        elif m == lb:
            d = v_lerp(b, c, 0.5)
            tris += [(a, b, d), (a, d, c)]
        else:
            d = v_lerp(c, a, 0.5)
            tris += [(a, b, d), (d, b, c)]


def shade_items(groups, paints, fine=True):
    """Faces turned to the view, shaded and sorted back to front: [(depth, 2D points, rgb)]."""
    right = v_norm(v_cross(Z, VIEW))
    up = v_cross(VIEW, right)
    items = []
    lo, hi = [1e18] * 3, [-1e18] * 3
    for _n, sols in groups:
        for so in sols:
            for pts, _pk in so.faces:
                for p in pts:
                    for i in range(3):
                        lo[i] = min(lo[i], p[i])
                        hi[i] = max(hi[i], p[i])
    max_len = max(1.0, max(hi[i] - lo[i] for i in range(3)) / (45.0 if fine else 16.0))
    budget = [45000 if fine else 5000]                               # small triangles we may cut big faces into (keeps it quick)
    for _n, sols in groups:
        for so in sols:
            for pts, pk in so.faces:
                nrm = v_norm(_newell(pts))
                if v_dot(nrm, VIEW) <= 0:
                    continue
                rgb = paints.get(pk, (None, (150, 152, 155)))[1] if paints else (150, 152, 155)
                k = 0.45 + 0.55 * max(0.0, v_dot(nrm, LIGHT))
                col = (int(rgb[0] * k), int(rgb[1] * k), int(rgb[2] * k))
                big = max(v_len(v_sub(pts[i], pts[i - 1])) for i in range(len(pts))) > max_len
                pieces = []
                if big and budget[0] > 0:
                    _split_big(pts, max_len, pieces)
                    budget[0] -= len(pieces)
                else:
                    pieces = [pts]
                for q in pieces:
                    d = sum(v_dot(p, VIEW) for p in q) / len(q)
                    items.append((d, [(v_dot(p, right), -v_dot(p, up)) for p in q], col))
    items.sort(key=lambda t: t[0])
    return items


def scene_tris(groups, paints):
    """Every face as triangles in view space: (N,3,3) points (right, down, depth) and (N,3) shaded colours.
    None if numpy isn't there (then the preview falls back to drawing faces back to front)."""
    try:
        import numpy as np
    except Exception:
        return None
    right = v_norm(v_cross(Z, VIEW))
    up = v_cross(VIEW, right)
    P, C = [], []
    for _n, sols in groups:
        for so in sols:
            for pts, pk in so.faces:
                nrm = v_norm(_newell(pts))
                if v_dot(nrm, VIEW) <= 0:
                    continue
                rgb = paints.get(pk, (None, (150, 152, 155)))[1] if paints else (150, 152, 155)
                k = 0.45 + 0.55 * max(0.0, v_dot(nrm, LIGHT))
                col = (rgb[0] * k, rgb[1] * k, rgb[2] * k)
                q = [(v_dot(p, right), -v_dot(p, up), v_dot(p, VIEW)) for p in pts]
                for j in range(1, len(q) - 1):
                    P.append((q[0], q[j], q[j + 1]))
                    C.append(col)
    if not P:
        return None
    return np.array(P, dtype=np.float64), np.array(C, dtype=np.float32)


def zbuffer_image(tris, W, H, bg=(246, 246, 242), ss=2):
    """Draws the triangles with a depth buffer (so things that pass through each other look right),
    fitted into W x H, smoothed by drawing ss times bigger. Returns a QImage, or None."""
    try:
        import numpy as np
        from PySide6.QtGui import QImage
    except Exception:
        return None
    P, C = tris
    w, h = W * ss, H * ss
    xy = P[:, :, :2]
    mn = xy.reshape(-1, 2).min(axis=0)
    mx = xy.reshape(-1, 2).max(axis=0)
    span = np.maximum(mx - mn, 1e-9)
    sc = min((w - 4 * ss) / span[0], (h - 4 * ss) / span[1])
    off = np.array([(w - span[0] * sc) / 2.0, (h - span[1] * sc) / 2.0]) - mn * sc
    S = xy * sc + off                                   # (N,3,2) pixels
    D = P[:, :, 2]                                      # bigger = nearer
    img = np.empty((h, w, 3), dtype=np.float32)
    img[:] = bg
    zb = np.full((h, w), -np.inf)
    x0 = np.clip(np.floor(S[:, :, 0].min(axis=1)).astype(int), 0, w - 1)
    x1 = np.clip(np.ceil(S[:, :, 0].max(axis=1)).astype(int), 0, w - 1)
    y0 = np.clip(np.floor(S[:, :, 1].min(axis=1)).astype(int), 0, h - 1)
    y1 = np.clip(np.ceil(S[:, :, 1].max(axis=1)).astype(int), 0, h - 1)
    small = ((x1 - x0) <= 1) & ((y1 - y0) <= 1)
    # tiny triangles: one pixel each, nearest wins
    idx = np.nonzero(small)[0]
    if len(idx):
        cx = np.clip(S[idx, :, 0].mean(axis=1).astype(int), 0, w - 1)
        cy = np.clip(S[idx, :, 1].mean(axis=1).astype(int), 0, h - 1)
        cd = D[idx].max(axis=1)
        order = np.argsort(cd)
        img[cy[order], cx[order]] = C[idx[order]]
        zb[cy[order], cx[order]] = cd[order]
    for t in np.nonzero(~small)[0]:
        xs = np.arange(x0[t], x1[t] + 1) + 0.5
        ys = np.arange(y0[t], y1[t] + 1) + 0.5
        gx, gy = np.meshgrid(xs, ys)
        (ax, ay), (bx, by), (cx_, cy_) = S[t]
        den = (by - cy_) * (ax - cx_) + (cx_ - bx) * (ay - cy_)
        if abs(den) < 1e-12:
            continue
        l1 = ((by - cy_) * (gx - cx_) + (cx_ - bx) * (gy - cy_)) / den
        l2 = ((cy_ - ay) * (gx - cx_) + (ax - cx_) * (gy - cy_)) / den
        l3 = 1.0 - l1 - l2
        e = -1e-3
        inside = (l1 >= e) & (l2 >= e) & (l3 >= e)
        if not inside.any():
            continue
        z = l1 * D[t, 0] + l2 * D[t, 1] + l3 * D[t, 2]
        sub = zb[y0[t]:y1[t] + 1, x0[t]:x1[t] + 1]
        m = inside & (z > sub)
        sub[m] = z[m]
        img[y0[t]:y1[t] + 1, x0[t]:x1[t] + 1][m] = C[t]
    if ss > 1:
        img = img.reshape(H, ss, W, ss, 3).mean(axis=(1, 3))
    a = np.ascontiguousarray(np.clip(img, 0, 255).astype(np.uint8))
    qi = QImage(a.data, W, H, 3 * W, QImage.Format_RGB888)
    return qi.copy()


def draw_items(p, items, x, y, W, H):
    """Draws shaded faces fitted into the box x, y, W, H."""
    from PySide6.QtGui import QColor, QPolygonF, QPen
    from PySide6.QtCore import QPointF
    if not items:
        return
    xs = [a for _d, P, _c in items for a, _b in P]
    ys = [b for _d, P, _c in items for _a, b in P]
    sc = min(W / ((max(xs) - min(xs)) or 1.0), H / ((max(ys) - min(ys)) or 1.0))
    ox = x + (W - (max(xs) - min(xs)) * sc) / 2 - min(xs) * sc
    oy = y + (H - (max(ys) - min(ys)) * sc) / 2 - min(ys) * sc
    for _d, P, c in items:
        col = QColor(*c)
        p.setBrush(col)
        p.setPen(QPen(col, 0.8))            # hides the hairline gaps between faces
        p.drawPolygon(QPolygonF([QPointF(ox + a * sc, oy + b * sc) for a, b in P]))


def part_thumbnail(kind, v, size=96):
    """A little shaded picture of a part, for the catalogue."""
    from PySide6.QtGui import QPixmap, QPainter, QColor
    vv = dict(v)
    vv['sides'] = 12
    vv['fit_w'] = vv['fit_d'] = vv['fit_h'] = 0.0
    if kind in PLANT_SIZES:
        vv['eq_d'], vv['eq_l'] = PLANT_SIZES[kind]
    pm = QPixmap(size, size)
    pm.fill(QColor(246, 246, 242))
    try:
        groups = build_part(kind, vv)
        tris = scene_tris(groups, run_paints(vv))
        items = shade_items(groups, run_paints(vv), fine=False) if tris is None else None
    except Exception as e:
        print("%s: thumbnail %s: %s" % (PLUGIN_NAME, kind, e))
        return pm
    p = QPainter(pm)
    try:
        p.setRenderHint(QPainter.Antialiasing)
        img = zbuffer_image(tris, size - 8, size - 8) if tris is not None else None
        if img is not None:
            p.drawImage(4, 4, img)
        else:
            draw_items(p, items or [], 4, 4, size - 8, size - 8)
    finally:
        p.end()
    return pm


class PipePreview(QWidget):
    """The run (a sample L) or the part, drawn shaded."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(340, 300)
        self.items = []
        self.tris = None
        self._img = None
        self.caption = ""
        self.msg = ""

    def show_it(self, v):
        try:
            groups, cap, note = preview_groups(v)
            paints = run_paints(v) if v.get('paint', True) else {}
            self.tris = scene_tris(groups, paints)
            self._img = None
            items = [] if self.tris is not None else shade_items(groups, paints)
            if self.tris is not None:
                items = [(0.0, [(0.0, 0.0)], (0, 0, 0))]       # something there: the picture is drawn from tris
            self.items = items
            self.caption = cap
            self.msg = note
        except Exception as e:
            self.items = []
            self.msg = "Can't draw it: %s" % e
        self.update()

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPolygonF, QFont
        from PySide6.QtCore import QPointF, Qt
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing)
            p.fillRect(self.rect(), QColor(246, 246, 242))
            if not self.items:
                p.drawText(self.rect(), Qt.AlignCenter | Qt.TextWordWrap, self.msg or "No preview")
                return
            top, bot = 26, 22 if self.msg else 8
            W_, H_ = max(10, self.width() - 16), max(10, self.height() - top - bot)
            if getattr(self, 'tris', None) is not None:
                if self._img is None or self._img.width() != W_ or self._img.height() != H_:
                    self._img = zbuffer_image(self.tris, W_, H_)
                if self._img is not None:
                    p.drawImage(8, top, self._img)
            else:
                draw_items(p, self.items, 8, top, W_, H_)
            f = QFont()
            f.setBold(True)
            p.setFont(f)
            p.setPen(QColor(50, 50, 50))
            p.drawText(8, 4, self.width() - 16, 20, Qt.AlignLeft | Qt.AlignVCenter, self.caption)
            if self.msg:
                p.setFont(QFont())
                p.setPen(QColor(170, 90, 0))
                p.drawText(8, self.height() - 20, self.width() - 16, 18, Qt.AlignLeft | Qt.AlignVCenter, self.msg)
        finally:
            p.end()


class PipeKey(QWidget):
    """What each lettered size is, with the sizes of the pipe you've picked."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(340, 420)
        self.v = dict(DEFAULTS)

    def show_it(self, v):
        self.v = dict(v)
        self.update()

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont
        from PySide6.QtCore import QPointF, Qt, QRectF
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing)
            p.fillRect(self.rect(), QColor(250, 250, 247))
            f = QFont()
            f.setPointSize(9)
            p.setFont(f)
            red = QColor(200, 30, 30)

            def arrow(x1, y1, x2, y2, letter, tx, ty):
                p.setPen(QPen(red, 1.2))
                p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
                for (ax, ay), (bx, by) in (((x1, y1), (x2, y2)), ((x2, y2), (x1, y1))):
                    d = math.hypot(bx - ax, by - ay) or 1.0
                    ux, uy = (bx - ax) / d, (by - ay) / d
                    p.drawLine(QPointF(ax, ay), QPointF(ax + ux * 6 - uy * 3, ay + uy * 6 + ux * 3))
                    p.drawLine(QPointF(ax, ay), QPointF(ax + ux * 6 + uy * 3, ay + uy * 6 - ux * 3))
                fb = QFont(f)
                fb.setBold(True)
                p.setFont(fb)
                p.drawText(QRectF(tx - 20, ty - 8, 40, 16), Qt.AlignCenter, letter)
                p.setFont(f)
            p.setPen(QColor(60, 60, 60))
            p.drawText(10, 16, "A flange joint, from the side")
            cx, cy = 150, 120
            pr, fr, ft, bc = 26, 62, 14, 48
            p.setPen(QPen(QColor(60, 60, 60), 1))
            p.setBrush(QColor(60, 60, 64))
            p.drawRect(QRectF(cx - 130, cy - pr, 130 - ft - 2, 2 * pr))
            p.drawRect(QRectF(cx + ft + 2, cy - pr, 130 - ft - 2, 2 * pr))
            p.setBrush(QColor(90, 90, 96))
            p.drawRect(QRectF(cx - ft - 2, cy - fr, ft, 2 * fr))
            p.drawRect(QRectF(cx + 2, cy - fr, ft, 2 * fr))
            p.setBrush(QColor(130, 130, 136))
            for s in (-1, 1):
                p.drawRect(QRectF(cx - ft - 12, cy + s * bc - 5, 2 * ft + 24, 10))
            arrow(cx - 110, cy - pr, cx - 110, cy + pr, "A", cx - 122, cy)
            arrow(cx + 40, cy - fr, cx + 40, cy + fr, "B", cx + 52, cy - fr + 18)
            arrow(cx + 2, cy - fr - 10, cx + 2 + ft, cy - fr - 10, "C", cx + 9, cy - fr - 22)
            arrow(cx - 60, cy - bc, cx - 60, cy + bc, "D", cx - 72, cy - 20)
            p.setPen(QColor(60, 60, 60))
            p.drawText(10, 214, "A bend and a support, from the side")
            gx, gy = 30, 400
            p.setPen(QPen(QColor(150, 140, 120), 1))
            p.drawLine(QPointF(10, gy), QPointF(330, gy))
            p.setPen(QPen(QColor(60, 60, 64), 14))
            p.drawLine(QPointF(gx, 270), QPointF(200, 270))
            from PySide6.QtGui import QPainterPath
            path = QPainterPath()
            path.moveTo(200, 270)
            path.arcTo(QRectF(160, 270, 80, 80), 90, -90)
            p.setBrush(Qt.NoBrush)
            p.drawPath(path)
            p.drawLine(QPointF(240, 310), QPointF(240, 330))
            p.setPen(QPen(QColor(110, 115, 120), 8))
            for x in (70, 150):
                p.drawLine(QPointF(x, 278), QPointF(x, gy))
            arrow(200, 310, 240, 310, "E", 215, 322)
            arrow(70, 250, 150, 250, "F", 110, 240)
            arrow(110, 270, 110, gy, "G", 122, 340)
            # the sizes for the pipe picked
            P = pipe_spec(self.v)
            S = STANDARDS.get(self.v.get('standard', 'uk'), STANDARDS['uk'])
            lines = ["%s  %s" % (S['short'], P['label']),
                     "A  pipe outside diameter  %.1f mm" % P['D'],
                     "B  flange diameter  %.1f mm" % P['F'],
                     "C  flange thickness  %.1f mm" % P['T'],
                     "D  bolt circle  %.1f mm  (%d bolts, %.1f mm)" % (P['bc'], P['nb'], P['bd']),
                     "E  bend radius (to the middle of the pipe)",
                     "F  support spacing      G  height to the ground"]
            p.setPen(QColor(40, 40, 40))
            y0 = 420
            for i, t in enumerate(lines):
                p.drawText(10, y0 + i * 16, t)
        finally:
            p.end()

    def sizeHint(self):
        from PySide6.QtCore import QSize
        return QSize(340, 540)


# ---------------------------------------------------------------------------
# The window
# ---------------------------------------------------------------------------
SIZE_FIELDS = [
    ('lag_t', "Lagging thickness", 10.0, 300.0, 0, MM),
]
JOINT_FIELDS = [('max_len', "Pipe length", 500.0, 20000.0, 0, MM), ('bend_r', "Bend radius", 50.0, 20000.0, 0, MM)]
SUPPORT_FIELDS = [('sup_space', "Support spacing", 800.0, 20000.0, 0, MM),
                  ('ground', "Ground height", -100000.0, 100000.0, 0, MM),
                  ('hang_h', "Hanger rod length", 200.0, 10000.0, 0, MM),
                  ('wall_off', "Wall distance", 60.0, 5000.0, 0, MM)]
PART_FIELDS = [('pipe_len', "Pipe length", 100.0, 20000.0, 0, MM), ('elbow_ang', "Angle", 5.0, 180.0, 0, " deg"),
               ('branches', "Branches", 1.0, 12.0, 0, ""), ('branch_drop', "Branch size (sizes smaller)", 0.0, 6.0, 0, ""),
               ('stub', "Pipe stubs", 0.0, 3000.0, 0, MM), ('eq_d', "Diameter", 300.0, 6000.0, 0, MM),
               ('eq_l', "Height / length", 500.0, 30000.0, 0, MM), ('chimney', "Chimney height", 0.0, 20000.0, 0, MM),
               ('gas_litres', "Gas bottle holds", 1.0, 500.0, 1, " litres")]
FIT_FIELDS = [('fit_w', "Width", 0.0, 100000.0, 0, MM), ('fit_d', "Depth", 0.0, 100000.0, 0, MM),
              ('fit_h', "Height", 0.0, 100000.0, 0, MM)]
PRINT_FIELDS = [('band_every', "Colour bands every", 1000.0, 50000.0, 0, MM),
                ('min_rod', "Thicken thin parts to at least", 0.0, 100.0, 0, MM)]




class PipeworkDialog(QDialog):
    def __init__(self, cur, viewport, tool):
        super().__init__(viewport)
        try:
            refresh_my_models()          # picks up models put in the folder since IngeTrazo started
        except Exception as e:
            print("My own models: %s" % e)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self.user_presets = load_presets()
        self._busy = False
        self.marks = []            # runs marked with the thick line: lists of world points (metres)
        self.mark_run = []
        self.mark_hover = None
        self.marking = False
        self.mark_tool = None
        self.mark_lock = None
        self._hid_for_marking = False
        self.mark_snapped = None
        lay = QVBoxLayout(self)
        self.info_box = QWidget()
        ib = QVBoxLayout(self.info_box)
        ib.setContentsMargins(0, 0, 0, 0)
        self.lbl_info = QLabel(INFO_TEXT)
        self.lbl_info.setWordWrap(True)
        ib.addWidget(self.lbl_info)
        self.lbl_report = QLabel()
        self.lbl_report.setWordWrap(True)
        self.lbl_report.setVisible(False)
        ib.addWidget(self.lbl_report)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)

        row = QHBoxLayout()
        lay.addLayout(row)
        self.preview = PipePreview()
        self.key = PipeKey()
        self.left = QTabWidget()
        self.left.addTab(self.preview, "Preview")
        from PySide6.QtWidgets import QScrollArea
        sc_ = QScrollArea()
        sc_.setWidgetResizable(True)
        sc_.setWidget(self.key)
        self.left.addTab(sc_, "Key (A - G)")
        self.left.setTabToolTip(1, "What each lettered size is, and the sizes of the pipe you've picked.")
        row.addWidget(self.left, 1)
        self.tabs = TwoRowTabs(2)
        row.addWidget(self.tabs, 1)
        self.sp = {}
        self.ck = {}
        self.page_start = QWidget()
        self.tabs.addTab(self.page_start, "Start here")

        def page(title):
            w = QWidget()
            fl = QFormLayout(w)
            self.tabs.addTab(w, title)
            return fl

        def spins(fl, fields):
            for key, label, lo, hi, dec, unit in fields:
                s = AutoSpin()
                s.setDecimals(dec)
                s.setRange(lo, hi)
                s.setSuffix(unit)
                s.setSingleStep(1.0 if hi <= 20 else (10.0 if hi <= 1000 else 100.0))
                lab = QLabel(label)
                fl.addRow(lab, s)
                self.sp[key] = (s, lab)
                s.valueChanged.connect(self.changed)

        def combo(fl, label, items):
            c = QComboBox()
            for lab, k in items:
                c.addItem(lab, k)
            lb = QLabel(label)
            fl.addRow(lb, c)
            c.currentIndexChanged.connect(self.changed)
            return c

        def check(fl, key, text):
            c = QCheckBox(text)
            fl.addRow(c)
            c.toggled.connect(self.changed)
            self.ck[key] = c
            return c

        def note(fl, text):
            n_ = QLabel(text)
            n_.setWordWrap(True)
            n_.setStyleSheet("color: gray;")
            fl.addRow(n_)
            return n_

        # ---- Pipe
        fp = page("Pipe")
        self.cb_what = combo(fp, "What to make", WHAT_MODES)
        self.cb_std = combo(fp, "Standard", STANDARD_LIST)
        self.cb_size = combo(fp, "Pipe size", _combo_items_sizes('uk'))
        self.lbl_size = note(fp, "")
        self.cb_service = combo(fp, "What it carries", _combo_items_services('uk'))
        self.cb_cmode = combo(fp, "Colour", COLOUR_MODES)
        self.cb_finish = combo(fp, "Plain finish", [(lab, k) for lab, k, _rgb in PLAIN_FINISHES])
        self.cb_lag = combo(fp, "Lagging", LAGGING)
        spins(fp, SIZE_FIELDS)
        self.cb_std.currentIndexChanged.connect(self.standard_changed)
        # ---- Joints & bends
        fj = page("Joints & bends")
        self.cb_joint = combo(fj, "Joints", JOINTS)
        spins(fj, JOINT_FIELDS[:1])
        check(fj, 'flange_bends', "Flanges at the bends")
        self.cb_bend = combo(fj, "Bends", BENDS)
        spins(fj, JOINT_FIELDS[1:])
        note(fj, "Lines that meet in a T make a branch off the pipe they meet; lines that meet end to end are "
                 "one run. A bend too big for a short straight is made tighter to fit.")
        # ---- Valves & ends
        fv = page("Valves & ends")
        self.cb_end_s = combo(fv, "Start of the run", ENDS)
        self.cb_end_f = combo(fv, "End of the run", ENDS)
        self.cb_valve = combo(fv, "Valve", VALVE_TYPES)
        self.cb_vwhere = combo(fv, "Valves go", VALVE_WHERE)
        check(fv, 'gauges', "Pressure gauge after each valve")
        self.cb_pwhere = combo(fv, "Pumps go", PUMP_WHERE)
        self.cb_ptype = combo(fv, "Pump", PUMP_TYPES)
        check(fv, 'thermos', "Thermometer before each valve and pump")
        note(fv, "A valve is only put in where its straight is long enough - Info says if any were left out.")
        # ---- Supports
        fs = page("Supports")
        self.cb_sup = combo(fs, "Supports", SUPPORTS)
        spins(fs, SUPPORT_FIELDS[:3])
        check(fs, 'hang_beam', "Steel beam over the hangers")
        self.cb_wside = combo(fs, "Wall is on the", WALL_SIDES)
        spins(fs, SUPPORT_FIELDS[3:])
        note(fs, "Supports go on level straights, kept off the flanges and valves. Upright pipes get clamps (to the "
                 "wall, with wall brackets).")
        # ---- Mark the run
        fm = page("Mark the run")
        mi = QLabel("Click 'Mark the run', then click where the pipe goes, corner to corner (snapping works as "
                    "usual). The window hides while you mark. Arrow keys lock the line to an axis: Right = red, "
                    "Left = green, Up = blue (up and down), Down = free. Esc or right-click ends the line you're on; "
                    "start the next one on another line to make a branch. Backspace takes the last point off. Esc "
                    "or right-click again when you've finished. Or draw lines yourself and select them.")
        mi.setWordWrap(True)
        fm.addRow(mi)
        mrow = QHBoxLayout()
        self.b_mark = QPushButton("Mark the run")
        self.b_mark.setCheckable(True)
        self.b_mark.setToolTip("Starts clicking points. IngeTrazo's snapping works as normal, but the line is drawn "
                               "thick and bright by this plugin.")
        self.b_mark.toggled.connect(lambda on: self.start_marking() if on else self.stop_marking())
        b_mclear = QPushButton("Clear marks")
        b_mclear.setToolTip("Takes all the marked runs away (nothing in the model is changed).")
        b_mclear.clicked.connect(self.clear_marks)
        mrow.addWidget(self.b_mark)
        mrow.addWidget(b_mclear)
        mrow.addStretch(1)
        fm.addRow(mrow)
        mst = _ui_settings()
        self.sp_mark_px = QSpinBox()
        self.sp_mark_px.setRange(1, 20)
        self.sp_mark_px.setSuffix(" px")
        try:
            self.sp_mark_px.setValue(int(mst.get('mark_px', MARK_DEFAULT_PX)))
        except Exception:
            self.sp_mark_px.setValue(MARK_DEFAULT_PX)
        self.sp_mark_px.setToolTip("How thick the marker line is on screen.")
        self.sp_mark_px.valueChanged.connect(lambda v_: (_ui_settings_save(mark_px=int(v_)), self.viewport.update()))
        fm.addRow("Line thickness", self.sp_mark_px)
        try:
            rgb = tuple(int(c) for c in mst.get('mark_rgb', MARK_DEFAULT_RGB))[:3]
            assert len(rgb) == 3
        except Exception:
            rgb = MARK_DEFAULT_RGB
        self.mark_rgb = rgb
        self.b_mark_col = QPushButton()
        self.b_mark_col.setFixedWidth(60)
        self.b_mark_col.setToolTip("Click to pick the marker line's colour.")
        self.b_mark_col.clicked.connect(self.pick_mark_colour)
        self._show_mark_colour()
        fm.addRow("Line colour", self.b_mark_col)
        self.cb_selthick = QCheckBox("Show my selected lines thick too")
        self.cb_selthick.setChecked(bool(mst.get('sel_thick', True)))
        self.cb_selthick.setToolTip("Lines you've drawn and selected are drawn thick in the marker colour (dashed).")
        self.cb_selthick.toggled.connect(lambda on: (_ui_settings_save(sel_thick=bool(on)), self.viewport.update()))
        fm.addRow(self.cb_selthick)
        self.cb_markhide = QCheckBox("Hide this window while marking (it comes back when you've finished)")
        self.cb_markhide.setChecked(bool(mst.get('mark_hide', True)))
        self.cb_markhide.toggled.connect(lambda on: _ui_settings_save(mark_hide=bool(on)))
        fm.addRow(self.cb_markhide)
        self.cb_rgroup = QCheckBox("Put the whole build into one group (prints as one piece)")
        self.cb_rgroup.setChecked(bool(mst.get('route_group', True)))
        self.cb_rgroup.setToolTip("Ticked, the pipe and all its bolts, valves and supports go into one group with "
                                  "'(one piece)' in its name, so Scale Studio prints it as one piece. Each part "
                                  "stays its own group inside it.")
        self.cb_rgroup.toggled.connect(lambda on: _ui_settings_save(route_group=bool(on)))
        fm.addRow(self.cb_rgroup)
        self.lbl_marks = QLabel()
        self.lbl_marks.setStyleSheet("color: gray;")
        fm.addRow(self.lbl_marks)
        b_run = QPushButton("Build along the lines")
        b_run.clicked.connect(lambda: self.tool.build(self, 'run'))
        fm.addRow(b_run)
        self._mark_label()
        self._hook_overlay()
        self.finished.connect(lambda *_: self._unhook_overlay())
        # ---- Piece by piece
        self.chain = []
        fc = page("Piece by piece")
        nc = QLabel("Click the pieces in order and each one joins onto the end of the last - the Preview shows it "
                    "as you go. Then Build the pipe. Joints (flanged, welded or screwed) come from Joints & bends, "
                    "the valve and pump from Valves & ends, size and colour from Pipe.")
        nc.setWordWrap(True)
        fc.addRow(nc)
        self.cb_cstart = combo(fc, "Start from", CHAIN_STARTS)
        self.cb_cdir = combo(fc, "Setting off", CHAIN_DIRS)
        self.cb_turn = combo(fc, "Bends and branches go", TURNS)
        spins(fc, [('piece_len', "Pipe length", 50.0, 20000.0, 0, MM)])
        from PySide6.QtWidgets import QGridLayout as _QG
        gw = QWidget()
        gl = _QG(gw)
        gl.setContentsMargins(0, 0, 0, 0)
        for i_, (lab_, key_) in enumerate(CHAIN_BUTTONS):
            b_ = QPushButton(lab_)
            b_.setToolTip("Adds a %s onto the end of the pipe." % lab_.lower())
            b_.clicked.connect(lambda _c=False, k_=key_: self.add_piece(k_))
            gl.addWidget(b_, i_ // 4, i_ % 4)
        fc.addRow(gw)
        self.lbl_chain = QLabel()
        self.lbl_chain.setWordWrap(True)
        self.lbl_chain.setStyleSheet("color: #303060;")
        fc.addRow(self.lbl_chain)
        crow = QHBoxLayout()
        b_last = QPushButton("Take off last")
        b_last.clicked.connect(self.take_piece)
        b_clr = QPushButton("Clear")
        b_clr.clicked.connect(self.clear_pieces)
        crow.addWidget(b_last)
        crow.addWidget(b_clr)
        crow.addStretch(1)
        fc.addRow(crow)
        self.cb_cend_s = combo(fc, "Start end", CHAIN_ENDS)
        self.cb_cend_f = combo(fc, "Finish end", CHAIN_ENDS)
        b_chain = QPushButton("Build the pipe")
        b_chain.setToolTip("Puts the pipe into the model as one piece. It remembers its open ends, so you can "
                           "select it later and carry on from one ('Start from: the open end of a selected pipe').")
        b_chain.clicked.connect(lambda: self.tool.build(self, 'chain'))
        fc.addRow(b_chain)
        self._chain_label()
        # ---- Parts
        fpt = page("Parts")
        self.cb_cat = QComboBox()
        self.cb_cat.addItem("Everything", None)
        for cat, _items in CATALOGUE:
            self.cb_cat.addItem(cat, cat)
        self.cb_cat.setToolTip("Show just one kind of part in the catalogue.")
        # the catalogue sits on the far left, beside the Preview and Key, so it's always there to pick from
        cat_panel = QWidget()
        cpl = QVBoxLayout(cat_panel)
        cpl.setContentsMargins(0, 0, 0, 0)
        lab_cat = QLabel("<b>Parts catalogue</b>")
        lab_cat.setToolTip("Click a part to see it in the Preview, then 'Add the part'.")
        cpl.addWidget(lab_cat)
        cpl.addWidget(self.cb_cat)
        from PySide6.QtWidgets import QListWidget, QListView
        from PySide6.QtCore import QSize
        self.lst_cat = QListWidget()
        self.lst_cat.setViewMode(QListView.IconMode)
        self.lst_cat.setIconSize(QSize(96, 96))
        self.lst_cat.setGridSize(QSize(118, 140))
        self.lst_cat.setResizeMode(QListView.Adjust)
        self.lst_cat.setMovement(QListView.Static)
        self.lst_cat.setWordWrap(True)
        self.lst_cat.setUniformItemSizes(True)
        self.lst_cat.setMinimumHeight(300)
        self.lst_cat.setSpacing(2)
        self.lst_cat.setToolTip("Click a part to see it in the Preview - then 'Add the part'.")
        cpl.addWidget(self.lst_cat, 1)
        b_add_cat = QPushButton("Add the part")
        b_add_cat.setToolTip("Adds the part picked here - at the start of a selected line, or at the middle of the model.")
        b_add_cat.clicked.connect(lambda: self.tool.build(self, 'part'))
        cpl.addWidget(b_add_cat)
        my_controls(self, cpl)
        cat_panel.setFixedWidth(270)
        row.insertWidget(0, cat_panel)
        self.cb_part = combo(fpt, "Part", PARTS)
        self.cb_pends = combo(fpt, "Pipe ends", PART_ENDS)
        self.cb_fill = combo(fpt, "Fire bucket holds", BUCKET_FILLS)
        self.cb_flags = combo(fpt, "Flags", FLAG_STYLES)
        self._fill_catalogue()
        self.cb_cat.currentIndexChanged.connect(self._filter_catalogue)
        self.lst_cat.currentItemChanged.connect(self._catalogue_picked)
        spins(fpt, PART_FIELDS)
        spins(fpt, FIT_FIELDS)
        self._natural = None
        b_usual = QPushButton("Back to usual size")
        b_usual.setToolTip("Puts the width, depth and height back to the part's usual sizes.")
        b_usual.clicked.connect(lambda: (self._reset_fit(), self.changed()))
        fpt.addRow(b_usual)
        self.b_usual = b_usual
        self.cb_flues = combo(fpt, "Flues", [("2 - Lancashire", 2), ("1 - Cornish", 1)])
        check(fpt, 'rivets', "Rivets")
        self.lbl_part = note(fpt, "")
        b_part = QPushButton("Add the part")
        b_part.clicked.connect(lambda: self.tool.build(self, 'part'))
        fpt.addRow(b_part)
        self.cb_part.currentIndexChanged.connect(self.part_changed)
        self.cb_part.currentIndexChanged.connect(self._show_in_catalogue)
        # ---- Print & colour
        fz = page("Print & colour")
        check(fz, 'paint', "Paint the parts")
        spins(fz, PRINT_FIELDS)
        check(fz, 'hollow', "Hollow pipe (bore)")
        self.cb_sides = combo(fz, "Roundness", [("12 sides (light)", 12), ("16 sides", 16), ("24 sides", 24),
                                                ("32 sides", 32), ("48 sides (very round)", 48)])
        self.cb_smooth = combo(fz, "Smoother round parts", [("Normal", 1.0), ("Smoother (twice the sides)", 2.0),
                                                            ("Smoothest (three times)", 3.0)])
        note(fz, "Everything is built full size. In Scale Studio pick your scale; the run comes out as one piece. "
                 "Very small bolts and gauges may be too fine to print at small scales - they're separate groups "
                 "inside the run's group, so you can hide or delete them.")

        # ---- presets
        prow = QHBoxLayout()
        prow.setContentsMargins(0, 0, 0, 0)
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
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
        b_saveas = QPushButton("Save as...")
        self.btn_preset_save = b_save
        b_del = QPushButton("Delete")
        b_dir = QPushButton("Folder")
        for b in (b_save, b_saveas, b_del, b_dir):
            prow.addWidget(b)
        self.preset_bar = QWidget()
        self.preset_bar.setLayout(prow)
        lay.addWidget(self.preset_bar)
        brow = QHBoxLayout()
        self.b_build = QPushButton("Build along the lines")
        self.b_build.setDefault(True)
        b_close = QPushButton("Close")
        self.cb_lasttab = QCheckBox("Open at the last page used")
        self.cb_lasttab.setToolTip("Ticked, the window opens at the page you had open last time.")
        st = _ui_settings()
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        brow.addWidget(self.b_build)
        brow.addStretch(1)
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.setToolTip("Shows how to use it, and what the last build came out like.")
        self.b_info.toggled.connect(self.toggle_info)
        brow.addWidget(self.b_info)
        brow.addWidget(self.cb_lasttab)
        brow.addWidget(b_close)
        lay.addLayout(brow)
        self.cb_preset.currentIndexChanged.connect(self.apply_preset)
        b_save.clicked.connect(self.save_preset)
        b_saveas.clicked.connect(lambda: self.save_preset_as())
        b_del.clicked.connect(self.delete_preset)
        b_dir.clicked.connect(self.open_folder)
        self.b_build.clicked.connect(lambda: self.tool.build(self, None))
        b_close.clicked.connect(self.close)
        try:
            from PySide6.QtCore import QTimer
            self._pv_timer = QTimer(self)
            self._pv_timer.setSingleShot(True)
            self._pv_timer.timeout.connect(self.redraw)
        except Exception:
            self._pv_timer = None
        self.refresh_presets()
        self.set_values(cur)
        last = _ui_settings().get('last_preset')
        if last and last in self.preset_order():
            self.refresh_presets(select=last)
        self.make_start_here()
        if self.cb_lasttab.isChecked():
            try:
                self.tabs.setCurrentIndex(int(st.get('tab', 0)))
            except Exception:
                pass
        self.tabs.currentChanged.connect(lambda i: _ui_settings_save(tab=int(i)))
        self.tabs.currentChanged.connect(lambda i: self.preset_bar.setVisible(int(i) != 0))
        self.preset_bar.setVisible(self.tabs.currentIndex() != 0)
        self.cb_lasttab.toggled.connect(lambda on: _ui_settings_save(remember_tab=bool(on)))
        self.changed()

    # ------------------------------------------------------------ the catalogue
    def _fill_catalogue(self):
        from PySide6.QtWidgets import QListWidgetItem
        from PySide6.QtGui import QIcon, QPixmap, QColor
        from PySide6.QtCore import Qt
        self.lst_cat.clear()
        self._cat_items = {}
        blank = QPixmap(96, 96)
        blank.fill(QColor(246, 246, 242))
        for cat, items in CATALOGUE:
            for name, k in items:
                it = QListWidgetItem(QIcon(blank), name)
                it.setData(Qt.UserRole, k)
                it.setToolTip("%s - %s" % (cat, name))
                self.lst_cat.addItem(it)
                self._cat_items[k] = it
        self._thumb_todo = [k for _n, k in PARTS]
        self._thumb_key = None
        try:
            from PySide6.QtCore import QTimer
            self._thumb_timer = QTimer(self)
            self._thumb_timer.timeout.connect(self._thumb_tick)
            self._thumb_timer.start(15)
        except Exception:
            self._thumb_timer = None

    def _thumb_tick(self):
        # one picture at a time, so the window stays quick
        if not self._thumb_todo:
            self._thumb_timer.stop()
            return
        k = self._thumb_todo.pop(0)
        try:
            from PySide6.QtGui import QIcon
            v = self.values()
            self._cat_items[k].setIcon(QIcon(part_thumbnail(k, v)))
        except Exception as e:
            print("%s: catalogue picture %s: %s" % (PLUGIN_NAME, k, e))

    def _thumbs_follow_size(self, v):
        # the pipe parts' pictures follow the standard and size picked
        key = (v.get('standard'), v.get('size'))
        if key == self._thumb_key:
            return
        first = self._thumb_key is None
        self._thumb_key = key
        if first or self._thumb_timer is None:
            return
        redo = [k for _n, k in PARTS if k not in NO_PIPE_SIZE]
        self._thumb_todo = redo + [k for k in self._thumb_todo if k not in redo]
        self._thumb_timer.start(15)

    def _filter_catalogue(self, *_):
        cat = self.cb_cat.currentData()
        for k, it in self._cat_items.items():
            it.setHidden(cat is not None and PART_CAT.get(k) != cat)

    def _catalogue_picked(self, cur, _prev=None):
        if cur is None or self._busy:
            return
        from PySide6.QtCore import Qt
        k = cur.data(Qt.UserRole)
        i = self.cb_part.findData(k)
        if i >= 0 and self.cb_part.currentIndex() != i:
            self.cb_part.setCurrentIndex(i)
        if self.cb_what.currentData() != 'part':
            self.cb_what.setCurrentIndex(self.cb_what.findData('part'))
        try:
            self.left.setCurrentIndex(0)
        except Exception:
            pass

    def _my_after_change(self, k, relist=False):
        if relist:
            self._busy = True
            try:
                self.cb_cat.clear()
                self.cb_cat.addItem("Everything", None)
                for cat, _items in CATALOGUE:
                    self.cb_cat.addItem(cat, cat)
                self.cb_part.clear()
                for n, kk in PARTS:
                    self.cb_part.addItem(n, kk)
            finally:
                self._busy = False
            self._fill_catalogue()
        else:
            self._thumb_todo = [k] + [x for x in self._thumb_todo if x != k]
            if self._thumb_timer is not None:
                self._thumb_timer.start(15)
        i = self.cb_part.findData(k)
        if i >= 0:
            self.cb_part.setCurrentIndex(i)
        if self.cb_what.currentData() != 'part':
            self.cb_what.setCurrentIndex(self.cb_what.findData('part'))
        self._reset_fit()
        self._show_in_catalogue()
        self.changed()

    def _show_in_catalogue(self, *_):
        my_show_scale(self, self.cb_part.currentData())
        it = self._cat_items.get(self.cb_part.currentData())
        if it is not None and self.lst_cat.currentItem() is not it:
            self.lst_cat.blockSignals(True)
            self.lst_cat.setCurrentItem(it)
            self.lst_cat.blockSignals(False)
            self.lst_cat.scrollToItem(it)

    # ------------------------------------------------------------ Start here
    def make_start_here(self):
        self.lbl_picked = QLabel()
        self.lbl_picked.setWordWrap(True)

        def picked():
            try:
                n_m = len(self.marked_chains())
                scene = getattr(self.viewport, 'scene', None)
                n_l = len(route_lines(scene, list(getattr(scene, 'selection', None) or []))) if scene is not None else 0
            except Exception:
                n_m, n_l = 0, 0
            if n_m:
                self.lbl_picked.setText("%d run(s) marked - the pipe goes along them." % n_m)
                self.lbl_picked.setStyleSheet("color: #2e7d32;")
            elif n_l:
                self.lbl_picked.setText("%d line(s) selected - the pipe goes along them." % n_l)
                self.lbl_picked.setStyleSheet("color: #2e7d32;")
            else:
                self.lbl_picked.setText("Nothing marked or selected yet.")
                self.lbl_picked.setStyleSheet("color: #b35900;")
        self._picked = picked
        try:
            from PySide6.QtCore import QTimer
            self._pick_timer = QTimer(self)
            self._pick_timer.timeout.connect(picked)
            self._pick_timer.start(800)
        except Exception:
            pass
        picked()

        def mark_now():
            self.b_mark.setChecked(True)
        is_part = lambda: self.cb_what.currentData() == 'part'
        steps = [
            ("What to make", "A pipe run along a line, or a single part - and whose standard: the UK (the steam era), "
                             "the USA or Europe.",
             [('combo', "What to make", self.cb_what), ('combo', "Standard", self.cb_std),
              ('combo', "Or a preset", self.cb_preset),
              ('warn', "Everything is BUILT FULL SIZE (real world) in IngeTrazo. Scale Studio scales it down when "
                       "you print.")]),
            ("The pipe", "How big it is and what it carries (that gives its colour).",
             [('combo', "Pipe size", self.cb_size), ('widget', None, self.lbl_size),
              ('combo', "What it carries", self.cb_service), ('combo', "Colour", self.cb_cmode),
              ('combo', "Lagging", self.cb_lag)]),
            ("Joints and bends", "How the lengths are joined and the corners turned.",
             [('combo', "Joints", self.cb_joint), ('spin', 'max_len'), ('check', self.ck['flange_bends']),
              ('combo', "Bends", self.cb_bend)]),
            ("Valves and ends", "What's on the ends, and where the valves go.",
             [('combo', "Start of the run", self.cb_end_s), ('combo', "End of the run", self.cb_end_f),
              ('combo', "Valve", self.cb_valve), ('combo', "Valves go", self.cb_vwhere),
              ('combo', "Pumps go", self.cb_pwhere), ('combo', "Pump", self.cb_ptype),
              ('check', self.ck['gauges'])]),
            ("Supports", "What holds it up.",
             [('combo', "Supports", self.cb_sup), ('spin', 'sup_space'), ('spin', 'ground'),
              ('combo', "Wall is on the", self.cb_wside), ('spin', 'wall_off')]),
            ("Where it goes", "Mark the run, corner to corner - or draw lines and select them.",
             [('button', "Mark the run", mark_now), ('widget', None, self.lbl_picked),
              ('note', "Esc or right-click ends a line; again when you've finished. A line started on another "
                       "makes a branch (a tee).")]),
            ("Which part", "Pick the part (the Parts page shows them all as pictures). Pipe parts use the pipe size "
                           "from 'The pipe'.",
             [('combo', "Part", self.cb_part), ('spin', 'stub'), ('spin', 'eq_d'), ('spin', 'eq_l'),
              ('spin', 'chimney'), ('combo', "Flues", self.cb_flues),
              ('note', "With a line selected the part goes at its start, pointing along it; otherwise at the "
                       "middle of the model.")]),
            ("Build it", "Build it.",
             [('button', "Build along the lines / Add the part", lambda: self.tool.build(self, None)),
              ('button', "↺ Start again", lambda: self.start.go(0)),
              ('note', "What it made shows under Info. Then Layers & Colours and Scale Studio to print. Everything "
                       "is on the pages to the right to fine-tune.")]),
        ]
        skip = {2: is_part, 3: is_part, 4: is_part, 5: is_part, 6: lambda: not is_part()}
        try:
            self.start = StartHere(self, self.page_start, steps, on_show={5: picked}, skip=skip,
                                   intro="Go through the steps with Next - each one fills in the pages to the right, "
                                         "so you can fine-tune them there afterwards.")
            self.start.b_again.setToolTip("Back to step 1.")
        except Exception as e:
            print("%s: 'Start here' page not made: %s" % (PLUGIN_NAME, e))

    # ------------------------------------------------------------ values
    def standard_changed(self, *_):
        if self._busy:
            return
        std = self.cb_std.currentData() or 'uk'
        self._fill_std_combos(std, self.cb_size.currentData(), self.cb_service.currentData())
        self.changed()

    def _fill_std_combos(self, std, size_i, service):
        for cb, items, want in ((self.cb_size, _combo_items_sizes(std), size_i),
                                (self.cb_service, _combo_items_services(std), service)):
            cb.blockSignals(True)
            cb.clear()
            for lab, k in items:
                cb.addItem(lab, k)
            i = cb.findData(want)
            cb.setCurrentIndex(i if i >= 0 else 0)
            cb.blockSignals(False)
        st_ = getattr(self, 'start', None)          # the Start here copies of these lists follow
        if st_ is not None:
            for m, main, _lab in getattr(st_, '_en', []):
                if main in (self.cb_size, self.cb_service) and isinstance(m, QComboBox):
                    m.blockSignals(True)
                    m.clear()
                    for i in range(main.count()):
                        m.addItem(main.itemText(i), main.itemData(i))
                    m.setCurrentIndex(main.currentIndex())
                    m.blockSignals(False)

    def part_changed(self, *_):
        if self._busy:
            return
        k = self.cb_part.currentData()
        self._reset_fit()
        if k in PLANT_SIZES:
            d, l = PLANT_SIZES[k]
            self._busy = True
            try:
                self.sp['eq_d'][0].setValue(d)
                self.sp['eq_l'][0].setValue(l)
            finally:
                self._busy = False
        self.changed()

    COMBOS = (('cb_what', 'what'), ('cb_std', 'standard'), ('cb_cmode', 'colour_mode'), ('cb_finish', 'finish'),
              ('cb_lag', 'lagging'), ('cb_joint', 'joint'), ('cb_bend', 'bend'), ('cb_end_s', 'end_start'),
              ('cb_end_f', 'end_finish'), ('cb_valve', 'valve_type'), ('cb_vwhere', 'valve_where'),
              ('cb_sup', 'support'), ('cb_wside', 'wall_side'), ('cb_part', 'part'), ('cb_flues', 'flues'),
              ('cb_sides', 'sides'), ('cb_smooth', 'smooth'), ('cb_pwhere', 'pump_where'), ('cb_ptype', 'pump_type'), ('cb_pends', 'part_ends'),
              ('cb_cstart', 'chain_start'), ('cb_cdir', 'chain_dir'), ('cb_turn', 'turn'), ('cb_cend_s', 'chain_end_s'),
              ('cb_cend_f', 'chain_end_f'), ('cb_fill', 'bucket_fill'), ('cb_flags', 'flag_style'))

    def values(self):
        v = {}
        for attr, key in self.COMBOS:
            d = getattr(self, attr).currentData()
            v[key] = DEFAULTS[key] if d is None else d
        v['size'] = self.cb_size.currentData() if self.cb_size.currentData() is not None else DEFAULTS['size']
        v['service'] = self.cb_service.currentData() or DEFAULTS['service']
        for key, c in self.ck.items():
            v[key] = c.isChecked()
        for key, (s, _l) in self.sp.items():
            v[key] = float(s.value())
        v['chain'] = list(getattr(self, 'chain', []))
        nat = getattr(self, '_natural', None)
        for i_, k_ in enumerate(('fit_w', 'fit_d', 'fit_h')):
            if nat is None or v.get('part') not in FIT_PARTS or abs(v.get(k_, 0.0) - nat[i_]) < 0.5:
                v[k_] = 0.0
        return v

    def _reset_fit(self):
        v = self.values()
        k = v.get('part')
        if k not in FIT_PARTS:
            self._natural = None
            return
        try:
            nat = natural_size(k, v)
        except Exception as e:
            print("%s: size: %s" % (PLUGIN_NAME, e))
            return
        self._natural = nat
        was = self._busy
        self._busy = True
        try:
            for i_, k_ in enumerate(('fit_w', 'fit_d', 'fit_h')):
                self.sp[k_][0].setValue(round(nat[i_]))
        finally:
            self._busy = was

    # ------------------------------------------------------------ piece by piece
    def add_piece(self, k):
        v = self.values()
        turn = v.get('turn', 'left')
        if k == 'pipe':
            pc = dict(k='pipe', len=float(v.get('piece_len', 1000.0)))
        elif k in ('elbow90', 'elbow45'):
            pc = dict(k='elbow', ang=90.0 if k == 'elbow90' else 45.0, turn=turn)
        elif k == 'tee':
            pc = dict(k='tee', turn=turn)
        elif k == 'valve':
            pc = dict(k='valve', kind=v.get('valve_type', 'gate'))
        elif k == 'pump':
            pc = dict(k='pump', kind=v.get('pump_type', 'circ'))
        else:
            pc = dict(k=k)
        self.chain.append(pc)
        self._chain_label()
        if self.cb_what.currentData() != 'chain':
            self.cb_what.setCurrentIndex(self.cb_what.findData('chain'))
        self.changed()

    def take_piece(self):
        if self.chain:
            self.chain.pop()
        self._chain_label()
        self.changed()

    def clear_pieces(self):
        self.chain = []
        self._chain_label()
        self.changed()

    def _chain_label(self):
        if not self.chain:
            self.lbl_chain.setText("No pieces yet - click Pipe to start.")
        else:
            self.lbl_chain.setText("  >  ".join("%d %s" % (i + 1, chain_label(pc)) for i, pc in enumerate(self.chain)))

    def set_values(self, d):
        self._busy = True
        try:
            std = d.get('standard', DEFAULTS['standard'])
            if std not in STANDARDS:
                std = 'uk'
            for attr, key in self.COMBOS:
                cb = getattr(self, attr)
                i_ = cb.findData(d.get(key, DEFAULTS[key]))
                cb.setCurrentIndex(max(0, i_))
            self._fill_std_combos(std, d.get('size', DEFAULTS['size']), d.get('service', DEFAULTS['service']))
            for key, c in self.ck.items():
                c.setChecked(bool(d.get(key, DEFAULTS[key])))
            for key, (s, _l) in self.sp.items():
                s.setValue(float(d.get(key, DEFAULTS[key])))
        finally:
            self._busy = False
        self.changed()

    def changed(self, *_):
        if self._busy:
            return
        v = self.values()
        my_show_litres(self)
        _ui_settings_save(last_values={k: v[k] for k in DEFAULTS if k in v})
        run = v['what'] == 'run'
        lag = v['lagging'] != 'none'
        self.sp['lag_t'][0].setEnabled(lag)
        self.cb_finish.setEnabled(v['colour_mode'] != 'all')
        self.sp['bend_r'][0].setEnabled(v['bend'] == 'custom')
        self.ck['flange_bends'].setEnabled(v['joint'] == 'flanged')
        self.sp['max_len'][0].setEnabled(v['joint'] == 'flanged' or not lag)
        self.cb_valve.setEnabled(v['valve_where'] != 'none')
        self.ck['gauges'].setEnabled(v['valve_where'] != 'none' or v['pump_where'] != 'none')
        self.cb_ptype.setEnabled(v['pump_where'] != 'none')
        sk = v['support']
        self.sp['sup_space'][0].setEnabled(sk != 'none')
        self.sp['ground'][0].setEnabled(sk in ('stands', 'rack', 'sleepers'))
        self.sp['hang_h'][0].setEnabled(sk == 'hangers')
        self.ck['hang_beam'].setEnabled(sk == 'hangers')
        self.cb_wside.setEnabled(sk == 'wall')
        self.sp['wall_off'][0].setEnabled(sk == 'wall')
        self.sp['band_every'][0].setEnabled(v['colour_mode'] != 'plain')
        pk = v['part']
        self.sp['stub'][0].setEnabled(pk not in BIG_PARTS)
        self.sp['eq_d'][0].setEnabled(pk in PLANT_SIZES)
        self.sp['eq_l'][0].setEnabled(pk in PLANT_SIZES)
        self.sp['chimney'][0].setEnabled(pk == 'vboiler')
        self.cb_flues.setEnabled(pk == 'lboiler')
        self.sp['branches'][0].setEnabled(pk == 'manifold')
        self.sp['branch_drop'][0].setEnabled(pk == 'manifold')
        self.ck['rivets'].setEnabled(pk in ('vboiler', 'lboiler'))
        for k_ in ('fit_w', 'fit_d', 'fit_h'):
            self.sp[k_][0].setEnabled(pk in FIT_PARTS)
        self.b_usual.setEnabled(pk in FIT_PARTS)
        self.cb_pends.setEnabled(pk not in BIG_PARTS and pk not in ('manifold', 'safety', 'thermo', 'gauge', 'reducer', 'joint'))
        self.sp['pipe_len'][0].setEnabled(pk in ('straight', 'offset'))
        self.sp['elbow_ang'][0].setEnabled(pk == 'elbowang')
        self.cb_fill.setEnabled(pk in ('firebucket', 'firebucket_round', 'firebuckets', 'bucket'))
        self.sp['gas_litres'][0].setEnabled(pk == 'gasbottle1')
        self.cb_flags.setEnabled(pk == 'flags')
        P = pipe_spec(v)
        self.lbl_size.setText("Outside %.1f mm, flange %.0f mm x %.1f mm thick, %d bolts on a %.0f mm circle." % (
            P['D'], P['F'], P['T'], P['nb'], P['bc']))
        self.lbl_part.setText("Uses the pump's suction size from the Pipe page; the outlet is one size smaller."
                              if pk == 'pump' else
                              "The steam stop valve is the pipe size from the Pipe page." if pk in ('vboiler', 'lboiler')
                              else "")
        self.b_build.setText("Build along the lines" if run else "Add the part")
        try:
            self.start.refresh_enabled()
        except Exception:
            pass
        self.key.show_it(v)
        try:
            self._thumbs_follow_size(v)
        except Exception:
            pass
        if self._pv_timer is not None:
            self._pv_timer.start(150)
        else:
            self.redraw()

    def redraw(self):
        try:
            self.preview.show_it(self.values())
        except Exception as e:
            print("%s: preview: %s" % (PLUGIN_NAME, e))

    def show_report(self, text, bad=False):
        self.lbl_report.setStyleSheet("color: %s;" % ("#b35900" if bad else "#2e7d32"))
        self.lbl_report.setText(text)
        self.lbl_report.setVisible(True)
        if not self.b_info.isChecked():
            self.b_info.setText("Info (!)" if bad else "Info (new)")
            self.b_info.setStyleSheet("font-weight: bold; color: %s;" % ("#b35900" if bad else "#2e7d32"))

    def toggle_info(self, on):
        self.info_box.setVisible(bool(on))
        if on:
            self.b_info.setText("Info")
            self.b_info.setStyleSheet("")
        try:
            self.adjustSize()
        except Exception:
            pass

    # ------------------------------------------------------------ presets
    def preset_order(self):
        names = list(BUILTIN_PRESETS) + sorted(n for n in self.user_presets if n not in BUILTIN_PRESETS)
        order = [n for n in _ui_settings().get('preset_order', []) if n in names]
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
            _ui_settings_save(preset_order=order)
            self.refresh_presets(select=name)

    def apply_preset(self, *_):
        name = self.cb_preset.currentData()
        _ui_settings_save(last_preset=name or None)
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
        self.set_values(d)

    def save_preset(self):
        name = self.cb_preset.currentData()
        if name and name in self.user_presets and name not in BUILTIN_PRESETS:
            if self.save_preset_as(quiet_name=name):
                try:
                    from PySide6.QtCore import QTimer
                    self.btn_preset_save.setText("Saved")
                    QTimer.singleShot(1500, lambda: self.btn_preset_save.setText("Save"))
                except Exception:
                    pass
        else:
            self.save_preset_as(prefill=(name + " (my copy)") if name else "")

    def delete_preset(self):
        name = self.cb_preset.currentData()
        if not name or name not in self.user_presets or name in BUILTIN_PRESETS:
            QMessageBox.information(self, PLUGIN_NAME, "Pick one of your own presets to delete "
                                    "(built-in presets can't be deleted).")
            return
        if QMessageBox.question(self, PLUGIN_NAME, "Delete preset '%s'?" % name) != QMessageBox.Yes:
            return
        try:
            os.remove(os.path.join(PRESET_DIR, _safe_name(name) + ".json"))
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not delete it:\n%s" % e)
            return
        self.user_presets = load_presets()
        self.refresh_presets()

    def open_folder(self):
        try:
            os.makedirs(PRESET_DIR, exist_ok=True)
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(PRESET_DIR))
        except Exception as e:
            QMessageBox.information(self, PLUGIN_NAME, "Presets folder:\n%s\n\n(%s)" % (PRESET_DIR, e))

    def save_preset_as(self, prefill="", quiet_name=None):
        if quiet_name:
            name, ok = quiet_name, True
        else:
            name, ok = QInputDialog.getText(self, "Save preset", "Preset name:", QLineEdit.Normal, prefill)
        name = (name or "").strip()
        if not ok or not name:
            return False
        if name in BUILTIN_PRESETS:
            QMessageBox.warning(self, PLUGIN_NAME, "That name is used by a built-in preset.")
            return False
        if not quiet_name and name in self.user_presets and QMessageBox.question(
                self, PLUGIN_NAME, "Preset '%s' already exists. Overwrite it?" % name) != QMessageBox.Yes:
            return False
        try:
            save_preset(name, self.values())
        except Exception as e:
            QMessageBox.warning(self, PLUGIN_NAME, "Could not save the preset:\n%s" % e)
            return False
        self.user_presets = load_presets()
        self.refresh_presets(select=name)
        _ui_settings_save(last_preset=name)
        return True

    # ------------------------------------------------------------ mark the run
    def _hook_overlay(self):
        ov = getattr(self.viewport, '_ext_overlays', None)
        if ov is None:
            print("%s: this IngeTrazo can't draw the thick marker line (no overlays)." % PLUGIN_NAME)
            return
        if self.paint_marks not in ov:
            ov.append(self.paint_marks)

    def _unhook_overlay(self):
        try:
            self.stop_marking()
        except Exception:
            pass
        ov = getattr(self.viewport, '_ext_overlays', None)
        try:
            while ov is not None and self.paint_marks in ov:
                ov.remove(self.paint_marks)
            self.viewport.update()
        except Exception:
            pass

    def _show_mark_colour(self):
        r, g, b = self.mark_rgb
        self.b_mark_col.setStyleSheet("background-color: rgb(%d, %d, %d); border: 1px solid #444;"
                                      % (r, g, b))

    def pick_mark_colour(self):
        from PySide6.QtWidgets import QColorDialog
        from PySide6.QtGui import QColor
        c = QColorDialog.getColor(QColor(*self.mark_rgb), self, "Marker line colour")
        if c.isValid():
            self.mark_rgb = (c.red(), c.green(), c.blue())
            _ui_settings_save(mark_rgb=list(self.mark_rgb))
            self._show_mark_colour()
            self.viewport.update()

    def _mark_label(self):
        n = len(self.marks) + (1 if len(self.mark_run) >= 2 else 0)
        if self.marking:
            t = "Marking: %d point(s) in this run. " % len(self.mark_run)
            if self.mark_lock is not None:
                t += "Locked to %s. " % AXIS_NAMES[self.mark_lock]
        else:
            t = ""
        t += "%d run(s) marked." % n if n else "No runs marked yet."
        try:
            self.lbl_marks.setText(t)
        except Exception:
            pass

    def start_marking(self):
        vp = self.viewport
        try:
            if self.mark_tool is None:
                self.mark_tool = make_mark_tool(self)
            self.marking = True
            vp.set_active_tool(self.mark_tool)
            self._grab_keys(True)
            if self.cb_markhide.isChecked():
                self._hid_for_marking = True
                self.hide()
            self._keys_to_view()
            try:
                from PySide6.QtCore import QTimer
                QTimer.singleShot(150, self._keys_to_view)   # again, once Windows has caught up
            except Exception:
                pass
            try:
                vp.scene.selection.clear()      # so nothing else is lit up
            except Exception:
                pass
        except Exception as e:
            self.marking = False
            QMessageBox.warning(self, PLUGIN_NAME, "Couldn't start marking: %s" % e)
        self._sync_mark_button()
        self._mark_label()
        vp.update()

    def stop_marking(self):
        """Esc: stop clicking. A run with two or more points is kept."""
        was = self.marking
        self.marking = False
        try:
            self._grab_keys(False)
        except Exception:
            pass
        if len(self.mark_run) >= 2:
            self.marks.append(self.mark_run)
        self.mark_run = []
        self.mark_hover = None
        self.mark_lock = None
        if was:
            try:
                win = self.viewport.window()
                act = getattr(win, "_activate_tool", None)
                if callable(act):
                    act("select")
                else:
                    self.viewport.set_active_tool(None)
            except Exception:
                pass
        self._sync_mark_button()
        self._mark_label()
        self._come_back()
        try:
            self.viewport.update()
        except Exception:
            pass

    def _come_back(self):
        """Shows the window again if it was hidden for marking."""
        if self._hid_for_marking:
            self._hid_for_marking = False
            try:
                self.show()
                self.raise_()
                self.activateWindow()
            except Exception:
                pass

    def _sync_mark_button(self):
        try:
            self.b_mark.blockSignals(True)
            self.b_mark.setChecked(self.marking)
        finally:
            self.b_mark.blockSignals(False)

    def mark_tool_gone(self, tool):
        """Another tool was picked: stop marking (what's marked is kept)."""
        if tool is self.mark_tool and self.marking:
            self.marking = False
            try:
                self._grab_keys(False)
            except Exception:
                pass
            if len(self.mark_run) >= 2:
                self.marks.append(self.mark_run)
            self.mark_run = []
            self._sync_mark_button()
            self._mark_label()
            self._come_back()

    def mark_key(self, key):
        """A key while marking. True if it was one of ours."""
        from PySide6.QtCore import Qt
        if not self.marking:
            return False
        if key == Qt.Key_Escape:
            if self.mark_run:
                self.mark_finish_run()      # first Esc: end this line, carry on marking
            else:
                self.stop_marking()         # Esc again: finished marking
            return True
        if key in (Qt.Key_Return, Qt.Key_Enter):
            self.mark_finish_run()
            return True
        if key == Qt.Key_Backspace:
            self.mark_take_last()
            return True
        arrows = {Qt.Key_Right: 0, Qt.Key_Left: 1, Qt.Key_Up: 2, Qt.Key_Down: None}
        if key in arrows:
            self.mark_set_lock(arrows[key])
            return True
        return False

    def _grab_keys(self, on):
        """While marking, catch our keys before IngeTrazo does (it uses Esc and the arrows itself)."""
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            return
        f = getattr(self, '_key_filter', None)
        if on:
            if f is None:
                from PySide6.QtCore import QObject, QEvent, Qt
                dlg = self
                ours = (Qt.Key_Escape, Qt.Key_Return, Qt.Key_Enter, Qt.Key_Backspace,
                        Qt.Key_Right, Qt.Key_Left, Qt.Key_Up, Qt.Key_Down)

                class _Keys(QObject):
                    def eventFilter(self, obj, ev):
                        try:
                            t = ev.type()
                            # a quick right-click (not a drag - IngeTrazo may pan with it) on
                            # the view ends the line; the press and release still go through
                            if t == QEvent.Type.MouseButtonPress and dlg.marking:
                                if ev.button() == Qt.RightButton and dlg._on_view(obj):
                                    import time as _t
                                    p_ = ev.position() if hasattr(ev, 'position') else ev.pos()
                                    dlg._rpress = (p_.x(), p_.y(), _t.time())
                                return False
                            if t == QEvent.Type.MouseButtonRelease and dlg.marking:
                                rp = getattr(dlg, '_rpress', None)
                                if ev.button() == Qt.RightButton and rp is not None:
                                    import time as _t
                                    dlg._rpress = None
                                    p_ = ev.position() if hasattr(ev, 'position') else ev.pos()
                                    if abs(p_.x() - rp[0]) + abs(p_.y() - rp[1]) < 6 and _t.time() - rp[2] < 0.6:
                                        from PySide6.QtCore import QTimer
                                        QTimer.singleShot(0, dlg.mark_right_click)
                                return False
                            if t == QEvent.Type.ContextMenu and dlg.marking and dlg._on_view(obj):
                                return True           # no pop-up menu while marking
                            if t not in (QEvent.Type.ShortcutOverride, QEvent.Type.KeyPress):
                                return False
                            if not dlg.marking or ev.key() not in ours:
                                return False
                            from PySide6.QtWidgets import QLineEdit, QAbstractSpinBox, QTextEdit
                            if isinstance(obj, (QLineEdit, QAbstractSpinBox, QTextEdit)):
                                return False          # typing in a box somewhere else
                            if t == QEvent.Type.ShortcutOverride:
                                ev.accept()           # don't let a menu shortcut have it
                                return True
                            if ev.isAutoRepeat():
                                return True
                            dlg.mark_key(ev.key())
                            return True
                        except Exception:
                            return False
                f = self._key_filter = _Keys(self)
            try:
                app.removeEventFilter(f)      # never in twice
            except Exception:
                pass
            app.installEventFilter(f)
        elif f is not None:
            app.removeEventFilter(f)

    def _on_view(self, obj):
        """Is obj the 3D view (or inside it)?"""
        vp = self.viewport
        w = obj
        for _ in range(6):
            if w is None:
                return False
            if w is vp:
                return True
            try:
                w = w.parent()
            except Exception:
                return False
        return False

    def mark_right_click(self):
        """Right-click: ends the line you're on; with no line on the go, finished marking."""
        if self.mark_run:
            self.mark_finish_run()
        else:
            self.stop_marking()

    def _keys_to_view(self):
        """Makes IngeTrazo's window the active one with the 3D view taking the keys, so Esc
        and the arrows reach it (with this window hidden, Windows can leave none active)."""
        vp = self.viewport
        try:
            win = vp.window()
            win.raise_()
            win.activateWindow()
        except Exception:
            pass
        try:
            vp.setFocus()
        except Exception:
            pass

    def mark_set_lock(self, axis):
        """Arrow keys: lock to an axis, or free again. The same arrow twice frees it."""
        self.mark_lock = None if (axis is None or axis == self.mark_lock) else axis
        if self.mark_hover is not None and self.mark_run:
            self.mark_hover = self.mark_constrain(self.mark_hover)
        self._mark_label()
        self.viewport.update()

    def mark_constrain(self, p):
        """The point slid onto the locked axis through the last point clicked."""
        if self.mark_lock is None or not self.mark_run:
            return p
        q = list(self.mark_run[-1])
        q[self.mark_lock] = p[self.mark_lock]
        return tuple(q)

    def mark_snap(self, p, end_px=14.0, on_px=9.0):
        """Snaps to the ends of marked lines (and the points clicked), or onto a marked line,
        when the mouse is near one on screen. IngeTrazo can't snap to these, as they're only drawn."""
        self.mark_snapped = None
        vp = self.viewport
        sp = _px(vp, QVector3D(*p))
        if sp is None:
            return p
        runs = [r for r in self.marks]
        cur = list(self.mark_run)
        best = None
        for pt in [q for r in runs for q in r] + cur[:-1]:
            s_ = _px(vp, QVector3D(*pt))
            if s_ is None:
                continue
            d = math.hypot(s_[0] - sp[0], s_[1] - sp[1])
            if d <= end_px and (best is None or d < best[0]):
                best = (d, tuple(pt))
        if best is not None:
            self.mark_snapped = (best[1], 'end')
            return best[1]
        for r in runs:
            for a, b in zip(r[:-1], r[1:]):
                sa, sb = _px(vp, QVector3D(*a)), _px(vp, QVector3D(*b))
                if sa is None or sb is None:
                    continue
                dx, dy = sb[0] - sa[0], sb[1] - sa[1]
                L2 = dx * dx + dy * dy
                if L2 < 1.0:
                    continue
                t = max(0.0, min(1.0, ((sp[0] - sa[0]) * dx + (sp[1] - sa[1]) * dy) / L2))
                d = math.hypot(sa[0] + dx * t - sp[0], sa[1] + dy * t - sp[1])
                if d <= on_px and (best is None or d < best[0]):
                    best = (d, tuple(a[k] + (b[k] - a[k]) * t for k in range(3)))
        if best is not None:
            self.mark_snapped = (best[1], 'on')
            return best[1]
        return p

    def mark_clicked(self, p):
        if self.mark_run and v_len(v_sub(p, self.mark_run[-1])) < 1e-6:
            return                      # the same point again (a double-click)
        self.mark_run.append(p)
        self.mark_lock = None           # each new line starts free again
        try:
            if not self.viewport.hasFocus():
                self._keys_to_view()
        except Exception:
            pass
        self._mark_label()
        self.viewport.update()

    def mark_finish_run(self):
        if len(self.mark_run) >= 2:
            self.marks.append(self.mark_run)
        self.mark_run = []
        self.mark_lock = None
        self._mark_label()
        self.viewport.update()

    def mark_take_last(self):
        if self.mark_run:
            self.mark_run.pop()
        elif self.marks:
            self.mark_run = self.marks.pop()   # back into the last run, to carry on or take more off
            self.mark_run.pop()
        self._mark_label()
        self.viewport.update()

    def clear_marks(self):
        self.marks, self.mark_run = [], []
        self._mark_label()
        self.viewport.update()

    def marked_chains(self):
        """The marked runs, each one on its own (each is a pipe run). A run ending where it
        started is a loop."""
        out = []
        for run in self.marks + ([self.mark_run] if len(self.mark_run) >= 2 else []):
            P = [tuple(q) for q in run]
            closed = len(P) >= 4 and v_len(v_sub(P[0], P[-1])) < 1e-6
            if closed:
                P = P[:-1]
            if len(P) >= 2:
                out.append((P, closed))
        return out

    def paint_marks(self, vp, painter):
        """Draws the marked runs (and the selected lines) thick, over the model."""
        if vp is not self.viewport:
            return
        try:
            from PySide6.QtGui import QPen, QColor, QPainter
            from PySide6.QtCore import QPointF, Qt
            w = float(self.sp_mark_px.value())
            col = QColor(*self.mark_rgb)
            dark = QColor(20, 20, 20, 200)
            runs = list(self.marks)
            if self.mark_run:
                runs.append(self.mark_run)
            segs = []
            for run in runs:
                segs += [(run[i], run[i + 1]) for i in range(len(run) - 1)]
            live = []
            if self.marking and self.mark_run and self.mark_hover is not None:
                live = [(self.mark_run[-1], self.mark_hover)]
            sel = []
            if self.cb_selthick.isChecked():
                scene = getattr(vp, 'scene', None)
                items = list(getattr(scene, 'selection', None) or [])
                if items and len(items) < 5000:
                    m0 = _r_ctx_world(scene)
                    for e in items:
                        if _r_is_group(e) or _r_is_face(e):
                            continue
                        ends = _r_edge_ends(e)
                        if ends:
                            sel.append((_r_m_apply(m0, ends[0]), _r_m_apply(m0, ends[1])))
            if not (segs or live or sel or self.marking):
                return
            painter.save()
            if self.marking:
                from PySide6.QtGui import QFont
                from PySide6.QtCore import QRectF
                if self.mark_run:
                    head = "MARKING - line on the go (%d point%s)" % (len(self.mark_run),
                                                                    "" if len(self.mark_run) == 1 else "s")
                else:
                    head = "MARKING - click to start a line"
                if self.mark_lock is not None:
                    head += "   [locked to %s]" % AXIS_NAMES[self.mark_lock]
                lines = [head,
                         "Esc or right-click: end this line   (again: finished marking)",
                         "Arrows: Right red, Left green, Up blue, Down free   Backspace: undo point"]
                fnt = QFont()
                fnt.setPointSizeF(9.5)
                painter.setFont(fnt)
                fm = painter.fontMetrics()
                bw = max(fm.horizontalAdvance(t) for t in lines) + 16
                bh = fm.height() * len(lines) + 12
                painter.setPen(Qt.NoPen)
                painter.setBrush(QColor(20, 20, 20, 190))
                painter.drawRoundedRect(QRectF(10, 10, bw, bh), 6, 6)
                for i, t in enumerate(lines):
                    painter.setPen(QColor(*self.mark_rgb) if i == 0 else QColor(235, 235, 235))
                    painter.drawText(QPointF(18, 10 + 6 + fm.ascent() + i * fm.height()), t)
                painter.setBrush(Qt.NoBrush)
            painter.setRenderHint(QPainter.Antialiasing, True)

            def draw(screen, width, colour, style=Qt.SolidLine):
                pen = QPen(colour, width, style, Qt.RoundCap, Qt.RoundJoin)
                painter.setPen(pen)
                for (x0, y0), (x1, y1) in screen:
                    painter.drawLine(QPointF(x0, y0), QPointF(x1, y1))

            s_sel = _mark_segments_px(vp, sel)
            s_runs = _mark_segments_px(vp, segs)
            s_live = _mark_segments_px(vp, live)
            if s_sel:
                draw(s_sel, w + 3, dark)
                draw(s_sel, w, col, Qt.DashLine)
            if s_runs:
                draw(s_runs, w + 3, dark)
                draw(s_runs, w, col)
            if s_live:
                draw(s_live, w + 3, dark)
                if self.mark_lock is not None:
                    draw(s_live, w, QColor(*AXIS_RGB[self.mark_lock]))
                else:
                    draw(s_live, w, col.lighter(130), Qt.DashLine)
            # where it's snapped to one of the marks: a ring (green = an end, blue = on the line)
            if self.marking and self.mark_snapped is not None:
                q = _px(vp, QVector3D(*self.mark_snapped[0]))
                if q is not None:
                    ring = QColor(30, 200, 60) if self.mark_snapped[1] == 'end' else QColor(30, 140, 255)
                    painter.setBrush(Qt.NoBrush)
                    painter.setPen(QPen(dark, 5.0))
                    painter.drawEllipse(QPointF(q[0], q[1]), w + 7, w + 7)
                    painter.setPen(QPen(ring, 3.0))
                    painter.drawEllipse(QPointF(q[0], q[1]), w + 7, w + 7)
            # a dot on each clicked point
            painter.setPen(QPen(dark, 1.5))
            painter.setBrush(col)
            r = max(3.0, w * 0.9)
            for run in runs:
                for p in run:
                    q = _px(vp, QVector3D(*p))
                    if q is not None:
                        painter.drawEllipse(QPointF(q[0], q[1]), r, r)
            painter.restore()
        except Exception as e:
            try:
                painter.restore()
            except Exception:
                pass
            print("%s: drawing the marker line: %s" % (PLUGIN_NAME, e))



# ---------------------------------------------------------------------------
# The tool
# ---------------------------------------------------------------------------
class IndustrialPipeworkTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+I"
    description = "Industrial & yard: steel pipe runs with flanges, bends, valves, gauges, lagging and supports " \
                  "built along your line, plus valves, boilers, pumps, tanks, a gas holder, oil drums, petrol " \
                  "pumps, cans and more - UK, USA or Europe."

    _dialog = None

    def on_activate(self, viewport):
        dlg = IndustrialPipeworkTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.viewport = viewport
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        cur = dict(DEFAULTS)
        last = _ui_settings().get('last_values')
        if isinstance(last, dict):
            cur.update({k: last[k] for k in DEFAULTS if k in last})
        dlg = PipeworkDialog(cur, viewport, self)
        IndustrialPipeworkTool._dialog = dlg

        def closed(*_):
            IndustrialPipeworkTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    @full_meshes
    def build(self, dlg, what=None):
        v = dlg.values()
        what = what or v['what']
        _ui_settings_save(last_values={k: v[k] for k in DEFAULTS if k in v})
        scene = getattr(dlg.viewport, 'scene', None)
        if scene is None:
            return
        sel = list(getattr(scene, 'selection', None) or [])
        if what == 'part':
            self.build_part(dlg, v, scene, sel)
            return
        if what == 'chain':
            self.build_chain(dlg, v, scene, sel)
            return
        chains, marked = [], False
        try:
            if dlg.marking:
                dlg.stop_marking()
            chains = dlg.marked_chains()
            marked = bool(chains)
        except Exception as e:
            print("%s: reading the marked runs: %s" % (PLUGIN_NAME, e))
        if not marked:
            try:
                chains = route_lines(scene, sel)
            except Exception as e:
                chains = []
                print("%s: reading the lines: %s" % (PLUGIN_NAME, e))
        if not chains:
            QMessageBox.information(dlg, PLUGIN_NAME, "Mark the run first (the Mark the run page), or select the lines "
                                    "you've drawn (Ctrl-click each one, or select a group with the lines in it), then "
                                    "click this again.\n\nDraw a line corner to corner where the pipe goes.")
            return
        chains_mm = [([(p[0] / SCALE, p[1] / SCALE, p[2] / SCALE) for p in pts], closed) for pts, closed in chains]
        try:
            groups, notes, total, P = build_run(chains_mm, v)
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't build along the lines:\n%s" % e)
            return
        if not groups:
            QMessageBox.information(dlg, PLUGIN_NAME, "Nothing could be built along those lines.")
            return
        S = STANDARDS[v['standard']]
        svc = next((lab for lab, k in _combo_items_services(v['standard']) if k == v['service']), "")
        what_ = "%s %s %s pipe, %.1f m" % (S['short'], P['label'], svc.lower(), total / 1000.0)
        holder = ("Industrial pipework (one piece) - %s" % what_) if dlg.cb_rgroup.isChecked() else None
        if not self.add_to_scene(dlg.viewport, groups, v, holder):
            return
        if marked:
            dlg.clear_marks()
        n_runs = len([g for g in groups if g[0].endswith("pipe")])
        msg = "Built %d run%s of %s." % (n_runs, "" if n_runs == 1 else "s", what_)
        if holder:
            msg += " It's all in one group, so Scale Studio prints it as one piece."
        if notes:
            msg += "\nNote: " + "; ".join(notes) + "."
        dlg.show_report(msg, bad=bool(notes))

    def build_part(self, dlg, v, scene, sel):
        k = v['part']
        try:
            groups = build_part(k, v)
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't make the part:\n%s" % e)
            return
        origin, ex = (0.0, 0.0, 0.0), X
        where = "at the middle of the model"
        try:
            chains = route_lines(scene, sel)
        except Exception:
            chains = []
        if chains:
            pts = chains[0][0]
            a = tuple(c / SCALE for c in pts[0])
            b = tuple(c / SCALE for c in pts[1])
            d = (b[0] - a[0], b[1] - a[1], 0.0)
            origin = a
            if v_len(d) > 1e-6:
                ex = v_norm(d)
            where = "at the start of your line"
        ey = v_cross(Z, ex)
        fn = frame_fn(origin, ex, ey, Z)
        groups = [(n, [so.mapped(fn) for so in sols]) for n, sols in groups]
        name = PART_NAMES.get(k, k)
        if k not in BIG_PARTS and not k.startswith(('my:', 'pk:')):
            name += " - %s %s" % (STANDARDS[v['standard']]['short'], pipe_spec(v)['label'])
        sep = any(('separate' in n_ or 'on its own' in n_) for n_, _s in groups)
        if sep:
            # some pieces print on their own: each piece is a group that prints as one piece, in a plain holder
            whole = [so for n_, ss in groups if not ('separate' in n_ or 'on its own' in n_) for so in ss]
            parts_ = ([(name, whole)] if whole else []) + [(n_.replace(" (separate)", ""), ss) for n_, ss in groups
                                                           if ('separate' in n_ or 'on its own' in n_)]
            groups = [("%s (one piece)" % n_, ss) for n_, ss in parts_]
            holder = name if len(groups) > 1 else None
        else:
            holder = "%s (one piece)" % name if len(groups) > 1 else None
        if len(groups) == 1:
            groups = [(groups[0][0] if sep else name, groups[0][1])]
        if self.add_to_scene(dlg.viewport, groups, v, holder):
            dlg.show_report("Added: %s, %s." % (name, where))

    def build_chain(self, dlg, v, scene, sel):
        if not v.get('chain'):
            QMessageBox.information(dlg, PLUGIN_NAME, "Add some pieces first (Pipe, Bend, Valve...) on the Piece by "
                                    "piece page.")
            return
        pos, d, up = (0.0, 0.0, 0.0), DIR_VEC.get(v.get('chain_dir', 'x'), X), Z
        where = "at the middle of the model"
        st = v.get('chain_start', 'middle')
        if st == 'line':
            try:
                chains = route_lines(scene, sel)
            except Exception:
                chains = []
            if not chains:
                QMessageBox.information(dlg, PLUGIN_NAME, "Select a line first - the pipe starts at its start, "
                                        "going along it.")
                return
            pts = chains[0][0]
            a = tuple(c_ / SCALE for c_ in pts[0])
            b = tuple(c_ / SCALE for c_ in pts[1])
            pos, d = a, v_norm(v_sub(b, a))
            where = "at the start of your line"
        elif st == 'end':
            found = None
            for it in sel:
                for g in [it] + list(getattr(it, 'children', None) or []):
                    ext = getattr(g, 'ext', None)
                    if isinstance(ext, dict) and ext.get('ed3d_pipe_ends'):
                        found = ext['ed3d_pipe_ends']
                        break
                if found:
                    break
            if not found:
                QMessageBox.information(dlg, PLUGIN_NAME, "Select a pipe built piece by piece first - it carries on "
                                        "from that pipe's open end.")
                return
            e = found[0]
            pos = tuple(c_ / SCALE for c_ in e['pos'])
            d, up = tuple(e['dir']), tuple(e['up'])
            v = dict(v)
            v['size'] = int(e.get('size', v['size']))
            v['standard'] = e.get('standard', v['standard'])
            where = "from the open end of your pipe"
        if abs(v_dot(d, up)) > 0.99:
            up = X
        try:
            groups, ends = build_chain(v['chain'], v, pos, d, up, v.get('chain_end_s', 'open'),
                                       v.get('chain_end_f', 'open'))
        except Exception as e_:
            import traceback
            traceback.print_exc()
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't build the pipe:\n%s" % e_)
            return
        ext = {'ed3d_pipe_ends': [dict(pos=[c_ * SCALE for c_ in p_], dir=list(d_), up=list(u_), size=i_,
                                       standard=v.get('standard', 'uk')) for p_, d_, u_, i_ in ends]}
        name = "Pipework piece by piece - %s %s (one piece)" % (STANDARDS[v['standard']]['short'], pipe_spec(v)['label'])
        if self.add_to_scene(dlg.viewport, groups, v, name, ext=ext):
            dlg.show_report("Built the pipe (%d pieces), %s. It has %d open end%s to carry on from." % (
                len(v['chain']), where, len(ends), "" if len(ends) == 1 else "s"))

    def add_to_scene(self, viewport, groups, v, holder, ext=None):
        """groups: [(name, [solids in mm])]. One undo step for all of it."""
        stats = {'faces': 0, 'errors': 0, 'err': None}
        tol = 1e-7
        paint = bool(v.get('paint', True))
        paints = run_paints(v)

        def make_group(Group, mesh, name):
            try:
                g = Group(mesh, name=name)
            except TypeError:
                g = Group(name)
                g.mesh = mesh
            try:
                g.name = name
            except Exception:
                pass
            return g

        def make_holder(Group, name, kids):
            try:
                try:
                    h = Group(name=name)
                except TypeError:
                    h = Group(name)
                try:
                    h.name = name
                except Exception:
                    pass
                if hasattr(h, 'adopt'):
                    h.adopt(kids)
                else:
                    h.children = kids
                try:
                    h.component = False
                except Exception:
                    pass
                return h
            except Exception as e:
                print("%s: couldn't make the one group, so the parts go in loose: %s" % (PLUGIN_NAME, e))
                return None

        def mutate(scene):
            from core.mesh import Mesh
            from core.group import Group
            attrs = {}
            made = []
            meshes = []
            for name, sols in groups:
                mesh = Mesh()
                n_made = 0
                for so in sols:
                    verts = {}

                    def vx(q):
                        k = (round(q[0] / tol), round(q[1] / tol), round(q[2] / tol))
                        if k not in verts:
                            verts[k] = VertexWrapper(*q)
                        return verts[k]
                    for pts, pk in so.faces:
                        try:
                            f = mesh.add_face([vx((p[0] * SCALE, p[1] * SCALE, p[2] * SCALE)) for p in pts])
                            n_made += 1
                        except Exception as e:
                            stats['errors'] += 1
                            stats['err'] = e
                            continue
                        if paint and f is not None:
                            if pk not in attrs:
                                nm, rgb = paints.get(pk, paints['pipe'])
                                attrs[pk] = _paint_attrs(scene, nm, rgb)
                            try:
                                a_ = dict(getattr(f, 'attrs', None) or {})
                                a_.update(attrs[pk])
                                f.attrs = a_
                            except Exception:
                                pass
                if not n_made:
                    continue
                stats['faces'] += n_made
                g = make_group(Group, mesh, name)
                try:
                    g.component = False
                except Exception:
                    pass
                try:
                    if not isinstance(getattr(g, 'ext', None), dict):
                        g.ext = {}
                    g.ext[NOT_WALL_KEY] = True
                except Exception:
                    pass
                made.append(g)
                meshes.append(mesh)
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be created (%s)." % stats['err'])
            top = make_holder(Group, holder, made) if holder and len(made) > 1 else None
            if ext:
                for g_ in ([top] if top is not None else made):
                    try:
                        if not isinstance(getattr(g_, 'ext', None), dict):
                            g_.ext = {}
                        g_.ext.update(ext)
                    except Exception:
                        pass
            for g in ([top] if top is not None else made):
                _ed3d_organise(scene, g)
                if hasattr(scene, 'add_group'):
                    scene.add_group(g)
                else:
                    scene.groups.append(g)
            for mesh in meshes:
                for fn_ in ('recompute_normals', 'update_normals', 'rebuild', 'invalidate'):
                    m_ = getattr(mesh, fn_, None)
                    if callable(m_):
                        try:
                            m_()
                        except Exception:
                            pass
                try:
                    _soften_pipe_edges(mesh, [])
                except Exception as e:
                    print("%s: softening: %s" % (PLUGIN_NAME, e))
        try:
            viewport.history.execute(SnapshotImport(mutate))
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add it:\n%s" % e)
            return False
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        msg = "%s: %d groups, %d faces" % (PLUGIN_NAME, len(groups), stats['faces'])
        print(msg)
        if stats['errors']:
            print("%s: %d faces couldn't be made (%s)" % (PLUGIN_NAME, stats['errors'], stats['err']))
        try:
            viewport.flash_status(msg, 3000)
        except Exception:
            pass
        return True


def _find_viewport():
    from PySide6.QtWidgets import QApplication
    for w in QApplication.allWidgets():
        if hasattr(w, 'scene') and hasattr(w, 'history') and hasattr(w, 'notify_scene_changed'):
            return w
    return None


my_render_cache()


def run(viewport=None):
    viewport = viewport or _find_viewport()
    if viewport is None:
        print("%s: could not find the viewport." % PLUGIN_NAME)
        return
    IndustrialPipeworkTool().on_activate(viewport)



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


# Other plugins look for this one as "ed3d_industrial_pipework". IngeTrazo loads a plugin installed from its
# Extensions window under its catalogue name instead, so it's also put under that name here.
try:
    import sys as _ed3d_sys
    if __name__ != "ed3d_industrial_pipework" and _ed3d_sys.modules.get(__name__) is not None:
        _ed3d_sys.modules.setdefault("ed3d_industrial_pipework", _ed3d_sys.modules[__name__])
except Exception:
    pass
