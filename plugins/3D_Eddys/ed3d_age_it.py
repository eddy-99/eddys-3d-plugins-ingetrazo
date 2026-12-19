# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Age It for IngeTrazo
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
3D Age It - make a building old: weathered, neglected or derelict
Pick the building and how old it should look, and Blender (free - it has to be installed) ages it:
the roof sags along the ridge and between the rafters, slates slip and go missing in patches, ridge
tiles drop off, bricks fall out and wear back, walls crack from the window corners, render falls off
in bare patches, corners get chipped, panes go missing or get broken, windows get boarded up, gutters
sag, downpipes break off, chimney pots go missing and the stack leans, and boards drop off fences and
sheds. Everything stays joined on to what it was on, so each piece still prints. Bring it back into
the model when you're happy - each part goes back in its own place, the old one hidden or replaced.
Works on the parts the other 3D plugins make (it knows a slate from a brick from a pane of glass by
their names). Sizes are real-world mm - Scale Studio takes it down to your model scale.
Version 1.0: first version.
"""

import os
import json
import math
import re
import time
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtCore import Qt, QPointF, QRectF, QTimer
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QDoubleSpinBox, QSpinBox, QCheckBox, QComboBox,
    QMessageBox, QPushButton, QInputDialog, QListWidget, QListWidgetItem, QLineEdit, QLabel, QWidget,
    QTabWidget, QFileDialog
)

PLUGIN_NAME = "3D Age It"
VERSION = "4.6"             # 4.6: slates with nothing left under them (the roof cut away by a collapse or a shell, no batten there) come down, rafters must rest on the walls or the roof boards (not on slates) or lean on one from the other side, and the timbers no longer kink up where they run past the roof edge, and battens are trimmed back to the rafters holding them - no ends sticking out into the air, and no long bare spans where the rafters have gone, and a rafter left standing on its own (no roof boards or battens with it) comes down; 4.5: no more floating rafters - the rafters and battens showing through the roof holes bend down with a sagging roof (and the holes are cut right through it), and where the roof has come down (a collapse, or all of it on a Blitzed ruin) they come down too; 4.4: Blender opens in Simple view - just the model and the Age It panel (open at its tab), none of Blender's other buttons - with a Simple view / Normal view button at the top of the panel, like Eddy's Pieces; 4.3: chimney stacks (and their pots) go down with the roof when it sags - they were left floating above it; 4.2: chimney stacks age - the Chimneys plugin's Bricks, Core and Flaunching are known as the stack now (they were left as they were): bricks out of it, and on a ruin its top broken off (how much goes with the Ruin page's AG), the pots coming down with it; 4.1: rubble heaps without a collapse too - a small heap of fallen bricks at the foot of a wall where most bricks have come out, and a heap inside under each hole in the roof; 4.0: the roof under missing slates now opens up on Floor Plan buildings too - their roof was taken for part of the floor plan (the group's name has "Floor" in it) so it never got cut; 3.9: where slates are missing the roof under them goes too - holes right through, with the rafters and battens showing (Roof page AY-AZ); 3.8: a Damage page of its own - Shape, Use the shapes I've drawn, Draw a collapse, Undo last and Clear all moved there from under the picture, with the shell holes (AS-AU) and new potholes in decks and roads (AV-AX); coping stones left more than half hanging over nothing (the wall under them broken away) come down; 3.7: Use the shapes I've drawn turns each shape drawn on the model (a circle from IngeTrazo's Circle tool is easiest) into the Shape picked - Random, Shell hole or Blast - the same size and place, a new shape each one (Round keeps them as drawn); so shell holes and damage can be placed on the model itself, not in the preview; 3.6: place shell holes yourself - draw a collapse (or use a shape drawn) on top of a deck or road and it becomes a shell hole there (a ragged crater, or right through with rubble below - AU says how many go through), not a brick-stepped hole; 3.5: shell holes in decks and roads (Ruin page AS-AU) - ragged craters blown down into the deck, some right through with rubble below; Blitzed ruin has them (the grey road hardly got touched before); 3.4: Draw a collapse has a Shape choice - Round, Random, Shell hole or Blast - so damage comes out in natural ragged shapes (a new one every time) instead of freehand; the shape shows while you drag; 3.3: Send to printer (one piece) levels the bottom off where the building stands - the rubble heaps went a little lower, so the bridge started in mid-air; a model too big for the bed is saved as bed 1; 3.2: Send to printer no longer locks Blender up on a big model (3.1 tidied it a brick at a time - now all in one go, a few seconds); 3.1: Send to printer doesn't weld bricks to the wall they sit on (that made edges the slicer counts as errors); a model too big for the bed is saved as bed 1 (not bed 2); 3.0: paper-thin strips a collapse slices off a coping or string course are taken away; Send to printer closes the cut edges that don't quite meet and the small holes (far fewer open edges in the slicer) and drops crumbs too small to print, and says how many open edges are left; 2.9: Print it keeps all the detail - Make solid now starts off (it rounded off the mortar lines on a big model); the parts are just joined into one object, which PrusaSlicer and Chitubox print fine; 2.8: a Print it box in Blender's Age It panel - pick the scale and your printer (your Scale Studio printers) and Send to printer: the aged building made solid as one piece for resin (or a piece each, laid flat and split to fit), set on the bed and opened in your slicer; 2.7: Bring it back shows a box with how far it has got and how long so far, and first says it may take a while and that the aged copy is a different shape (check it before printing); 2.6: copings age too (Walls page AP-AR) - chips knocked off the top edges and ends of the stones, the odd stone gone; 2.5: the front wall is back (2.3/2.4 left a wall that isn't a closed solid inside out for the cut, and Blender threw it away) - Blender sorts the faces out for the cutting as before, then each piece is turned to face the same way as your original part before it comes back, so no blue (back) faces in IngeTrazo; 2.4: 2.3: Bring it back puts the aged building beside the old one for everyone now (an old "hide" setting from before 1.7 was still being used); 2.2: chips off the edges, corners and tops of walls are square, along the courses - a half or whole brick in, one to three courses - not pointed wedges; 2.1: holes, collapses and broken wall tops now go the way brickwork breaks - square steps along the courses, a half brick at a time, in layers (a course or two narrower further in) - no spikes or jagged points; 2.0: Blender no longer asks "Allow Execution?" when it opens to show the aged building; 1.9: Blender ages it in the background (no blank Blender screen; IngeTrazo stays usable, with a "please wait" and how long so far), then opens to show it; holes through walls blown through from both faces - wider where they burst out, stepped along the brick courses - not clean tubes; a collapse that stops inside ends in a rough dish, not a starburst; 1.8: loose bits left on their own come down; the brick heaps kept on the blob under them (higher, not spread wide); the broken edges at the back of a collapse lumpier, with more points (not big flat facets); (also: Use the shapes I've drawn ignores the building itself if it's selected - every face of it became a collapse); 1.7: Bring it back puts the aged building beside the old one, to its right (a whole new model - the aged parts and a copy of the rest), the old one left as it was (the other ways are still on the Program page); Blender no longer hangs on a collapse that stops inside (its cutter folded over itself); 1.6: a collapse that stops inside ends in a rough hollow, not a flat face; the heaps of rubble lower and wider; 1.5: much quicker in Blender - only the bricks near a collapse go through the cut, the rest put back as they were; a circle drawn on the picture cuts in from the face you drew it on, as deep as the Ruin page says (it was a ball right through everything); the tops of walls with something on them (a deck, a parapet) aren't broken down - that left gaps under them; 1.4: the heaps of rubble are bricks piled on each other (whole and broken, landing on what's under them) on a low hump, not a smooth blob; bricks left with no wall behind them after a collapse fall off; an arch ring's stones (right through the wall) are never taken out as loose bricks - they left holes; 1.3: Use the shapes I've drawn - draw round what collapses on the model itself in IngeTrazo (Rectangle, Circle or Line), select it and click; each shape is cut in from where it was drawn, with a ragged edge and rubble below; 1.2: How bad (Start here) - turns everything up or down together as a percentage; pieces left hanging in the air after the ruin (a deck with its walls gone, the end of a parapet) come down; 1.1: ruin - Draw a collapse on the picture (drag out a circle: everything in it collapses, right through, with a heap of rubble below), random collapses, the tops of walls broken away, holes right through; a Ruin page; Bomb damaged goes much further and a new Blitzed ruin preset; 1.0: first version

SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_age_it.json")
PRESET_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Age It")
WORK_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Age It")
AGED_KEY = "ed3d_aged"               # set on a part brought back aged
TILES_KEY = "ed3d_roof_tiles"        # set by 3D Roof Tiles on its tiles, ridge and flashing
OUTSIDE_KEY = "ed3d_outside"         # set by Bridges & Arches (and others): the way a piece's outside looks
_WALL_MAX = 0.6                      # thickest wall looked for, as a fraction of a metre-drawn model

# Every setting: (page, key, label, lowest, highest, decimals, unit, start value, note)
FIELDS = [
    ("Roof", 'roof_sag', "A   Ridge sags in the middle", 0.0, 2000.0, 0, " mm", 120.0,
     "How far the middle of the ridge has dropped. The gable ends stay where they are."),
    ("Roof", 'roof_belly', "B   Slopes dip between the rafters", 0.0, 1000.0, 0, " mm", 40.0,
     "How far each slope dips half way up (the rafters bending), most in the middle of the roof."),
    ("Roof", 'tiles_missing', "C   Slates missing", 0.0, 100.0, 0, " %", 6.0,
     "How many of the slates (or tiles) are gone - mostly in holes, with the odd one on its own."),
    ("Roof", 'tiles_patch', "D   Size of the holes", 50.0, 20000.0, 0, " mm",  900.0,
     "About how big the holes in the roof are, where the slates have gone."),
    ("Roof", 'tiles_slipped', "E   Slates slipped", 0.0, 100.0, 0, " %", 4.0,
     "How many slates have slipped down the roof and turned a little."),
    ("Roof", 'tiles_slip', "F   How far they slip", 0.0, 1000.0, 0, " mm", 70.0,
     "How far a slipped slate has come down."),
    ("Roof", 'tiles_turn', "G   How far they turn", 0.0, 45.0, 0, " °", 10.0,
     "How far a slipped slate has twisted round on its nail."),
    ("Roof", 'tiles_through', "AY  Holes go through to the rafters", 0.0, 100.0, 0, " %", 100.0,
     "Where slates are missing, how many of the holes go right through the roof under them, with the "
     "rafters and battens showing (a slate or two on its own stays a gap in the slates)."),
    ("Roof", 'rafter_spacing', "AZ  Rafters apart", 200.0, 1200.0, 0, " mm", 450.0,
     "How far apart the rafters are, middle to middle, where the roof has holes in it."),
    ("Roof", 'ridge_missing', "H   Ridge tiles missing", 0.0, 100.0, 0, " %", 10.0,
     "How many of the ridge (and hip) tiles have come off."),
    ("Walls", 'bricks_missing', "I   Bricks fallen out", 0.0, 100.0, 1, " %", 2.0,
     "How many of the bricks on the walls (from Brick & Block Studio) have fallen out - in patches, "
     "more at the corners and low down."),
    ("Walls", 'bricks_patch', "J   Size of the patches", 50.0, 20000.0, 0, " mm", 700.0,
     "About how big the patches of missing bricks are."),
    ("Walls", 'bricks_sunk', "K   Bricks worn back", 0.0, 100.0, 0, " %", 5.0,
     "How many bricks have worn or crumbled back into the wall."),
    ("Walls", 'sink_depth', "L   How far they're worn back", 0.0, 100.0, 0, " mm", 8.0,
     "How far a worn brick has gone back into the wall."),
    ("Walls", 'cracks', "M   Cracks in each wall", 0.0, 50.0, 0, "", 2.0,
     "How many cracks each wall gets - mostly running from the corners of the windows and doors."),
    ("Walls", 'crack_w', "N   Crack width", 1.0, 500.0, 0, " mm", 30.0,
     "How wide a crack is (real size - at 1:76, 30 mm is about 0.4 mm on the print)."),
    ("Walls", 'crack_depth', "O   Crack depth", 1.0, 500.0, 0, " mm", 40.0,
     "How deep a crack goes into the wall."),
    ("Walls", 'crack_len', "P   Crack length", 50.0, 20000.0, 0, " mm", 1200.0,
     "About how long a crack is."),
    ("Walls", 'patches', "Q   Bare patches in each wall", 0.0, 50.0, 0, "", 1.0,
     "Patches where the render (or the face of the bricks) has fallen off - more low down, where the damp "
     "gets in."),
    ("Walls", 'patch_size', "R   Patch size", 50.0, 10000.0, 0, " mm", 600.0,
     "About how big a bare patch is."),
    ("Walls", 'patch_depth', "S   Patch depth", 1.0, 200.0, 0, " mm", 12.0,
     "How deep a bare patch goes."),
    ("Walls", 'chips', "T   Chipped corners in each wall", 0.0, 100.0, 0, "", 3.0,
     "Bits knocked off the corners and the top of each wall."),
    ("Walls", 'chip_size', "U   Chip size", 10.0, 2000.0, 0, " mm", 120.0,
     "About how big a chip is."),
    ("Walls", 'coping_chips', "AP  Coping stones chipped", 0.0, 100.0, 0, " %", 20.0,
     "How many coping stones (on parapets and wing walls) have bits knocked off their top edges and ends."),
    ("Walls", 'coping_missing', "AQ  Coping stones missing", 0.0, 100.0, 0, " %", 2.0,
     "How many coping stones have come off altogether, leaving a gap on top of the wall."),
    ("Walls", 'coping_stone', "AR  Coping stone length", 100.0, 3000.0, 0, " mm", 600.0,
     "About how long one coping stone is (for the gaps and the chips)."),
    ("Windows", 'glass_missing', "V   Panes missing", 0.0, 100.0, 0, " %", 10.0,
     "How many panes of glass are gone (needs the windows' glass - 3D Period Windows' Glass tick)."),
    ("Windows", 'glass_broken', "W   Panes broken", 0.0, 100.0, 0, " %", 15.0,
     "How many panes have a jagged hole broken in them."),
    ("Windows", 'boarded', "X   Windows boarded up", 0.0, 100.0, 0, " %", 0.0,
     "How many of the window and door openings have boards nailed over them."),
    ("Windows", 'board_w', "Y   Board width", 20.0, 1000.0, 0, " mm", 175.0, "How wide each board is."),
    ("Windows", 'board_t', "Z   Board thickness", 5.0, 200.0, 0, " mm", 25.0, "How thick each board is."),
    ("Gutters & chimneys", 'gutter_sag', "AA  Gutters sag", 0.0, 1000.0, 0, " mm", 40.0,
     "How far the middle of each gutter has dropped."),
    ("Gutters & chimneys", 'downpipe_broken', "AB  Downpipes broken off", 0.0, 100.0, 0, " %", 30.0,
     "How many downpipes (and soil pipes) have broken off part way down."),
    ("Gutters & chimneys", 'pots_missing', "AC  Chimney pots missing", 0.0, 100.0, 0, " %", 20.0,
     "How many chimney pots are gone."),
    ("Gutters & chimneys", 'chimney_lean', "AD  Chimneys lean", 0.0, 15.0, 1, " °", 1.5,
     "How far the chimney stacks lean over, from the roof up."),
    ("Ruin", 'ruin_depth', "AG  Tops of walls broken away", 0.0, 20000.0, 0, " mm", 0.0,
     "How far down the tops of the walls (and parapets) have broken away - a jagged line, deepest in a few "
     "places. Everything on top (copings, roof) goes with it."),
    ("Ruin", 'roof_gone', "AN  Roof fallen in", 0.0, 100.0, 0, " %", 0.0,
     "How much of the roof has fallen in: holes right through it - or, at 100, no roof at all (and the "
     "chimneys and gutters gone with it), like a roofless ruin."),
    ("Ruin", 'holes_through', "AH  Holes right through each wall", 0.0, 20.0, 0, "", 0.0,
     "Holes blown right through each wall."),
    ("Ruin", 'through_size', "AI  Hole size", 100.0, 10000.0, 0, " mm", 900.0, "About how big a hole is."),
    ("Ruin", 'collapses', "AJ  Collapses (picked at random)", 0.0, 50.0, 0, "", 0.0,
     "Pieces of the building collapsed - at the ends and tops of walls - on top of any you draw on the "
     "picture (Draw a collapse)."),
    ("Ruin", 'collapse_size', "AK  Collapse size", 100.0, 20000.0, 0, " mm", 1800.0,
     "About how big a random collapse is."),
    ("Ruin", 'collapse_depth', "AO  How deep a drawn shape goes in", 50.0, 50000.0, 0, " mm", 1000.0,
     "A shape you've drawn on the model (Use the shapes I've drawn) is cut in this far from where you drew "
     "it - enough to go through a wall and what's on it, not right through the building."),
    ("Damage", 'deck_holes', "AS  Shell holes in decks & roads", 0.0, 50.0, 0, "", 0.0,
     "Craters blown down into the deck, road or floor (anything flat on top called a deck, road, floor "
     "or slab) - ragged, each a new shape."),
    ("Damage", 'deck_hole_size', "AT  Shell hole size", 100.0, 20000.0, 0, " mm", 2500.0,
     "About how big a shell hole is across."),
    ("Damage", 'deck_through', "AU  Shell holes right through", 0.0, 100.0, 0, " %", 30.0,
     "How many of the shell holes go right through the deck (with rubble below); the rest are craters."),
    ("Damage", 'potholes', "AV  Potholes in decks & roads", 0.0, 200.0, 0, "", 0.0,
     "Potholes worn into the top of the deck, road or floor - small, shallow and ragged, picked at random."),
    ("Damage", 'pothole_size', "AW  Pothole size", 50.0, 5000.0, 0, " mm", 600.0,
     "About how big a pothole is across."),
    ("Damage", 'pothole_depth', "AX  Pothole depth", 10.0, 1000.0, 0, " mm", 100.0,
     "How deep a pothole goes."),
    ("Ruin", 'rubble', "AL  Rubble at the foot", 0.0, 2000.0, 0, " pieces", 150.0,
     "How many broken bricks lie in a heap under each collapse and hole (each heap is one piece to print)."),
    ("Ruin", 'rubble_size', "AM  Rubble piece size", 20.0, 2000.0, 0, " mm", 215.0,
     "How big the biggest bits of rubble are (a brick is 215)."),
    ("Timber", 'timber_missing', "AE  Boards missing", 0.0, 100.0, 0, " %", 6.0,
     "How many boards are gone from fences, gates and timber cladding."),
    ("Timber", 'timber_hanging', "AF  Boards hanging off", 0.0, 100.0, 0, " %", 5.0,
     "How many boards hang off one nail, turned a little."),
]
DEFAULTS = {f[1]: f[7] for f in FIELDS}
DEFAULTS['seed'] = 1
SIZE_KEYS = ()


def _scaled(base, m):
    """A preset: every amount in base times m (sizes stay)."""
    amounts = ('roof_sag', 'roof_belly', 'tiles_missing', 'tiles_slipped', 'ridge_missing', 'bricks_missing',
               'bricks_sunk', 'cracks', 'patches', 'chips', 'glass_missing', 'glass_broken', 'boarded',
               'gutter_sag', 'downpipe_broken', 'pots_missing', 'chimney_lean', 'timber_missing', 'timber_hanging',
               'roof_gone', 'ruin_depth', 'holes_through', 'collapses', 'coping_chips', 'coping_missing')
    d = dict(base)
    for k in amounts:
        d[k] = round(base[k] * m, 1)
    return d


BUILTIN_PRESETS = {
    "Lightly weathered": dict(_scaled(DEFAULTS, 0.35), boarded=0.0, glass_missing=0.0, downpipe_broken=0.0,
                              pots_missing=0.0, bricks_missing=0.0),
    "Neglected": dict(DEFAULTS),
    "Derelict": dict(_scaled(DEFAULTS, 2.5), boarded=60.0, tiles_patch=1500.0, bricks_patch=1000.0,
                     glass_missing=40.0, glass_broken=40.0, downpipe_broken=70.0, pots_missing=50.0,
                     ruin_depth=300.0, collapses=1.0, collapse_size=1200.0, rubble=80.0),
    "Bomb damaged": dict(_scaled(DEFAULTS, 3.0), tiles_missing=55.0, tiles_patch=3000.0, bricks_missing=15.0,
                         bricks_patch=1800.0, glass_missing=90.0, glass_broken=10.0, boarded=10.0,
                         chips=12.0, chip_size=350.0, ridge_missing=60.0, cracks=6.0, crack_w=45.0,
                         ruin_depth=900.0, holes_through=1.0, through_size=1200.0, collapses=3.0,
                         collapse_size=2200.0, rubble=200.0, roof_sag=500.0, roof_belly=200.0, roof_gone=35.0,
                         deck_holes=3.0, deck_hole_size=2500.0, deck_through=30.0, potholes=10.0,
                         pothole_size=600.0, pothole_depth=120.0),
    "Blitzed ruin": dict(_scaled(DEFAULTS, 4.0), tiles_missing=85.0, tiles_patch=4000.0, bricks_missing=25.0,
                         bricks_patch=2500.0, glass_missing=100.0, glass_broken=0.0, boarded=0.0,
                         chips=20.0, chip_size=500.0, ridge_missing=90.0, cracks=8.0, crack_w=60.0,
                         ruin_depth=2500.0, holes_through=2.0, through_size=1800.0, collapses=6.0,
                         collapse_size=3000.0, rubble=350.0, roof_sag=900.0, roof_belly=400.0,
                         pots_missing=100.0, chimney_lean=8.0, roof_gone=100.0, deck_holes=8.0,
                         deck_hole_size=3500.0, deck_through=35.0, potholes=20.0, pothole_size=700.0,
                         pothole_depth=150.0),
}
# what the window remembers between times (besides the settings)
KEEP = {'blender': '', 'work_dir': WORK_DIR, 'keep_blend': True, 'back_mode': 'beside', 'tab': 0,
        'remember_tab': True, 'last_preset': None, 'preset_order': [], 'last_job': '', 'kinds': {},
        'severity': 100, 'damage_shape': 'random'}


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


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))

    def toTuple(self):
        return (self.x(), self.y(), self.z())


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


# ---------------------------------------------------------------------------
# What each part is (from its name, as 3D Layers & Colours tells them apart)
# ---------------------------------------------------------------------------
KINDS = [  # (role, label, colour in the picture)
    ("tiles", "Slates & tiles", (90, 100, 120)),
    ("ridge", "Ridge & hips", (60, 66, 80)),
    ("roof", "Roof", (150, 140, 130)),
    ("flashing", "Flashing", (120, 128, 140)),
    ("wall", "Walls", (176, 96, 70)),
    ("barrel", "Arch barrels", (150, 80, 60)),
    ("coping", "Copings", (215, 210, 195)),
    ("glass", "Glass", (90, 130, 160)),
    ("gutter", "Gutters", (40, 40, 44)),
    ("downpipe", "Downpipes & soil pipes", (70, 70, 76)),
    ("chimney", "Chimney stacks", (160, 84, 60)),
    ("pot", "Chimney pots", (200, 120, 80)),
    ("timber", "Fences, gates & boards", (150, 110, 70)),
    ("other", "Everything else (only cut by the ruin)", (196, 196, 200)),
]
KIND_LABEL = {k: l for k, l, _c in KINDS}
KIND_COLOUR = {k: c for k, _l, c in KINDS}
# which settings work on which parts (a part is only sent to Blender if something will change it)
KIND_KEYS = {
    "tiles": ('roof_sag', 'roof_belly', 'tiles_missing', 'tiles_slipped'),
    "ridge": ('roof_sag', 'roof_belly', 'ridge_missing'),
    "roof": ('roof_sag', 'roof_belly', 'tiles_missing'),
    "flashing": ('roof_sag', 'roof_belly'),
    "wall": ('bricks_missing', 'bricks_sunk', 'cracks', 'patches', 'chips', 'boarded'),
    "glass": ('glass_missing', 'glass_broken'),
    "barrel": ('bricks_missing',),
    "coping": ('coping_chips', 'coping_missing'),
    "gutter": ('gutter_sag',),
    "downpipe": ('downpipe_broken',),
    "chimney": ('chimney_lean', 'bricks_missing', 'ruin_depth'),
    "pot": ('pots_missing', 'chimney_lean'),
    "timber": ('timber_missing', 'timber_hanging'),
    "other": (),
}
RUIN_KEYS = ('ruin_depth', 'holes_through', 'collapses', 'roof_gone', 'deck_holes', 'potholes')    # these cut right through anything in the way


def _has(text, *words):
    return any(re.search(r"\b%s(s|es)?\b" % re.escape(w), text) for w in words)


def role_of(name, parents, ext):
    """What a part is, from its name (and the groups it's in): one of KINDS, or None."""
    low = (name or "").lower()
    up = " / ".join(p.lower() for p in parents)
    both = low + " / " + up
    if " - barrel" in low or low.startswith("barrel"):
        return "barrel"                                  # the curved underside of an arch (Bridges & Arches)
    if isinstance(ext, dict) and ext.get(TILES_KEY):
        if _has(low, "ridge", "hip"):
            return "ridge"
        if _has(low, "flashing"):
            return "flashing"
        return "tiles"
    if _has(low, "glass", "pane", "glazing") and not _has(low, "frame", "bar", "sash"):
        return "glass"
    if _has(low, "pot") and _has(both, "chimney", "pot"):
        return "pot"
    if _has(low, "chimney", "stack") and not _has(low, "soil", "pot"):
        return "chimney"
    if low.strip() in ("bricks", "core", "flaunching", "cap", "capping", "oversailing course", "corbel") and \
            not _has(up, "wall", "bridge", "arch", "parapet", "pier", "abutment"):
        return "chimney"                                 # 4.2: the Chimneys plugin's pieces of a stack
    if _has(low, "downpipe", "hopper", "shoe") or (_has(low, "soil", "waste") and _has(low, "stack", "pipe")):
        return "downpipe"
    if _has(low, "gutter"):
        return "gutter"
    if _has(low, "roof", "slope") and not _has(low, "truss", "rafter", "purlin", "subframe", "tile", "slate",
                                                "ridge", "flashing", "gutter", "fascia", "barge", "soffit"):
        return "roof"                                    # 4.0: Floor Plan's roof (its group says "Floor plan")
    if _has(both, "subframe", "truss", "rafter", "purlin", "ceiling", "base plate", "plinth") or \
            (_has(low, "floor") and not _has(low, "wall", "gable")):
        return None                                      # 4.0: "Ground floor - Wall 1" is a wall, not a floor
    if _has(low, "fence", "gate", "picket", "paling", "plank", "weatherboard", "cladding", "boarding") or \
            (_has(low, "board") and not _has(low, "barge", "fascia", "skirting", "sign", "name")):
        return "timber"
    if _has(low, "slate", "tile", "pantile") and _has(both, "roof", "slope"):
        return "tiles"
    if _has(low, "roof", "slope", "corrugated", "sheet") and _has(both, "roof", "slope"):
        return "roof"
    if _has(low, "coping", "copings", "capping", "copestone") and not _has(low, "pillar"):
        return "coping"                                  # 2.6: the stones on top of parapets and wing walls
    if _has(low, "wall", "gable", "pier", "parapet", "abutment", "infill", "spandrel", "storey", "front",
            "back", "side") and not _has(low, "window", "door", "sill", "lintel", "coping", "glass", "frame",
                                         "string", "course", "deck", "band", "cap", "lining", "ring"):
        if "inside wall" in low:
            return None
        return "wall"
    return None


def find_parts(scene, top):
    """Every part of one building that Age It knows: [dict(name, role, group, m, mesh, polys, front...)]."""
    out = []
    parents = {}

    def walk(g, above, depth=0):
        if depth > 40:
            return
        for c in _kids(g):
            parents[id(c)] = above + [str(getattr(g, 'name', '') or '')]
            walk(c, parents[id(c)], depth + 1)
    walk(top, [])
    allp = []
    places = list(_placements(top))
    for g, m in places:
        for f in _items(getattr(getattr(g, 'mesh', None), 'faces', None)):
            for v in _items(getattr(f, 'vertices', None)):
                q = _pos3(v)
                if q is not None:
                    allp.append(_wmap(m, q))
    if not allp:
        return out, 1.0
    centre = _mid(allp)
    size = max(max(q[i] for q in allp) - min(q[i] for q in allp) for i in range(3))
    k = 0.001 if size < 50.0 else 1.0                    # model units for each real mm
    seen = set()
    # aged before: the part as it was (hidden beside it) is aged afresh, and the aged one swapped for the
    # new one when it comes back - ageing again doesn't age the aged part on top
    pairs = {}
    for g, _m in places:
        for lst in (getattr(g, 'children', None), getattr(g, 'groups', None)):
            for c in _items(lst):
                key = (id(g), str(getattr(c, 'name', '') or ''))
                ext_ = getattr(c, 'ext', None)
                aged_ = isinstance(ext_, dict) and ext_.get(AGED_KEY)
                pairs.setdefault(key, [False, False])[0 if aged_ else 1] |= True
    parent_of = {}
    for g, _m in places:
        for c in _kids(g):
            parent_of[id(c)] = id(g)
    for g, m in places:
        if id(g) in seen:
            continue
        seen.add(id(g))
        mesh = getattr(g, 'mesh', None)
        if mesh is None or not _items(getattr(mesh, 'faces', None)):
            continue
        ext0 = getattr(g, 'ext', None)
        pk = (parent_of.get(id(g)), str(getattr(g, 'name', '') or ''))
        aged_pair = pairs.get(pk, [False, False])
        if isinstance(ext0, dict) and ext0.get(AGED_KEY):
            if aged_pair[1]:
                continue                                  # its old self is here: that's what gets aged
        elif getattr(g, 'hidden', False) and not aged_pair[0]:
            continue
        name = str(getattr(g, 'name', '') or 'Part')
        ext = getattr(g, 'ext', None)
        role = role_of(name, parents.get(id(g), []), ext) or "other"
        rec = {'name': name, 'role': role, 'group': g, 'm': m, 'mesh': mesh, 'k': k,
               'aged': bool(isinstance(ext, dict) and ext.get(AGED_KEY))}
        if role == "wall":
            polys = _wall_polys(mesh, m)
            hint = None
            try:
                hint = tuple(float(c) for c in ext.get(OUTSIDE_KEY))[:3] if isinstance(ext, dict) else None
                if hint is not None and (len(hint) != 3 or not any(abs(c) > 1e-9 for c in hint)):
                    hint = None
            except Exception:
                hint = None
            mid_ = _mid([q for fd_ in polys for q in fd_['pts']]) if polys else centre
            ref = tuple(mid_[i] - hint[i] * 1e6 for i in range(3)) if hint else centre
            got = _main_faces(polys, ref, False) if polys else None
            if got is None:
                continue
            fd = polys[got[0]]
            rec['normal'] = list(fd['n'])
            rec['point'] = list(fd['pts'][0])
            rec['holes'] = [list(map(list, h)) for h in fd['holes'] if len(h) >= 3]
            # openings whose edges are on the face but not cut as holes in it: none - kept simple
        out.append(rec)
    return out, k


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


def _mirrored(m):
    """2.3: does this placement turn the part inside out (a mirrored copy, like the far half of a bridge)?
    Its faces then have to be turned round, or they come back facing inwards."""
    try:
        o = _wmap(m, (0.0, 0.0, 0.0))
        a = [_wmap(m, e)[i] - o[i] for e in ((1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0)) for i in range(3)]
        x, y, z = a[0:3], a[3:6], a[6:9]
        det = (x[0] * (y[1] * z[2] - y[2] * z[1]) - x[1] * (y[0] * z[2] - y[2] * z[0])
               + x[2] * (y[0] * z[1] - y[1] * z[0]))
        return det < 0
    except Exception:
        return False


def part_mesh_data(part):
    """The part's triangles in the world, as (points, triangles) with shared corners."""
    pts, tris, index = [], [], {}
    m = part['m']
    flip = False            # 2.4: IngeTrazo's faces are already right in the world, mirrored or not
    for f in _items(getattr(part['mesh'], 'faces', None)):
        for t in face_triangles(f):
            q = [_pos3(v) for v in t]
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
                tris.append(ids[::-1] if flip else ids)
    return pts, tris


def wanted(part, values, zones=()):
    """Will any of the settings change this part? (Anything can be cut by a collapse or a broken top.)"""
    if zones or any(float(values.get(k, 0) or 0) > 0 for k in RUIN_KEYS):
        return True
    return any(float(values.get(k, 0) or 0) > 0 for k in KIND_KEYS.get(part['role'], ()))


def _studio_printers():
    """2.8: the printers saved in Scale Studio (3D print page), for the Print it box in Blender."""
    try:
        with open(os.path.join(os.path.expanduser("~"), ".ingetrazo_scale_converter.json"), "r",
                  encoding="utf-8") as f:
            st = json.load(f).get('studio') or {}
        return [p for p in (st.get('printers') or []) if isinstance(p, dict) and p.get('name')]
    except Exception:
        return []


def make_job(parts, values, k, work_dir, keep_blend, zones=(), ground=None):
    """Writes the job for Blender. Returns (job file, script file, the file it sends back)."""
    stamp = time.strftime("%Y-%m-%d %H%M%S")
    folder = os.path.join(work_dir or WORK_DIR, "Age It %s" % stamp)
    os.makedirs(folder, exist_ok=True)
    job = {'k': k, 'seed': int(values.get('seed', 1)),
           'opts': {key: float(values.get(key, DEFAULTS[key])) for key in DEFAULTS if key != 'seed'},
           'out_obj': os.path.join(folder, "aged.obj"),
           'out_blend': os.path.join(folder, "aged.blend") if keep_blend else "", 'parts': [],
           'zones': [dict(z) for z in zones], 'printers': _studio_printers()}
    roof_z = [q[2] for p in parts if p['role'] in ('roof', 'tiles')
              for q in part_mesh_data(p)[0]]
    eaves = min(roof_z) if roof_z else None
    used = {}
    for p in parts:
        pts, tris = part_mesh_data(p)
        if not tris:
            continue
        nm = p['name']
        used[nm] = used.get(nm, 0) + 1
        if used[nm] > 1:
            nm = "%s (%d)" % (nm, used[nm])
        rec = {'name': nm, 'role': p['role'], 'verts': pts, 'faces': tris}
        for key in ('normal', 'point', 'holes'):
            if p.get(key) is not None:
                rec[key] = p[key]
        if p['role'] in ('chimney', 'pot') and eaves is not None:
            rec['base'] = max(eaves, min(q[2] for q in pts))
        job['parts'].append(rec)
    allz = [q[2] for r in job['parts'] for q in r['verts']]
    job['ground'] = float(ground if ground is not None else (min(allz) if allz else 0.0))
    jp = os.path.join(folder, "job.json")
    with open(jp, "w", encoding="utf-8") as f:
        json.dump(job, f)
    sp = os.path.join(folder, "age_it_blender.py")
    with open(sp, "w", encoding="utf-8") as f:
        f.write(BLENDER_SCRIPT)
    return jp, sp, job['out_obj']


def _edge_ends(e):
    """A line's two ends as (x, y, z), or None if it isn't a line."""
    for a, b in (('a', 'b'), ('v0', 'v1'), ('v1', 'v2'), ('start', 'end')):
        try:
            p, q = _pos3(getattr(e, a, None)), _pos3(getattr(e, b, None))
        except Exception:
            continue
        if p is not None and q is not None:
            return p, q
    return None


def _loops(segs, tol):
    """Lines joined end to end into closed shapes: [[points]]."""
    key = lambda p: (int(round(p[0] / tol)), int(round(p[1] / tol)), int(round(p[2] / tol)))
    nbr, pos = {}, {}
    for a, b in segs:
        ka, kb = key(a), key(b)
        if ka == kb:
            continue
        pos[ka], pos[kb] = a, b
        nbr.setdefault(ka, []).append(kb)
        nbr.setdefault(kb, []).append(ka)
    seen, out = set(), []
    for k0 in list(nbr):
        if k0 in seen or len(nbr[k0]) != 2:
            continue
        loop, prev, cur = [k0], None, k0
        seen.add(k0)
        while True:
            nxt = [x for x in nbr[cur] if x != prev]
            if not nxt or len(nbr[cur]) != 2:
                loop = None
                break
            prev, cur = cur, nxt[0]
            if cur == k0:
                break
            if cur in seen:
                loop = None
                break
            seen.add(cur)
            loop.append(cur)
        if loop and len(loop) >= 3:
            out.append([pos[k] for k in loop])
    return out


def drawn_shapes(scene, skip=None):
    """The shapes you've drawn on the model and selected (lines round something, the face they make,
    or a group holding them), in the model's places: [[points]]."""
    sel = _items(getattr(scene, 'selection', None))
    m0 = None
    ctx = getattr(scene, 'edit_group', None)
    if ctx is not None:
        for top in _items(getattr(scene, 'groups', None)):
            for g, m in _placements(top):
                if g is ctx:
                    m0 = m
    shapes, segs = [], []
    for e in sel:
        if getattr(e, 'mesh', None) is not None:          # a group: its loose lines (and a small one's faces)
            if skip is not None and id(e) in skip:
                small = False                                 # part of the building: only loose lines in it
            else:
                small = sum(len(_items(getattr(getattr(g, 'mesh', None), 'faces', None)))
                            for g, _m in _placements(e)) <= 40
            for g, m in _placements(e):
                mesh = getattr(g, 'mesh', None)
                for f in (_items(getattr(mesh, 'faces', None)) if small else []):
                    pts = [q for q in (_pos3(v) for v in _items(getattr(f, 'vertices', None))) if q is not None]
                    if len(pts) >= 3:
                        shapes.append([_wmap(m, q) for q in pts])
                for ed in _items(getattr(mesh, 'edges', None)):
                    if _items(getattr(ed, 'faces', None)):
                        continue
                    ends = _edge_ends(ed)
                    if ends:
                        segs.append((_wmap(m, ends[0]), _wmap(m, ends[1])))
            continue
        vs = getattr(e, 'vertices', None)
        if vs is not None and not callable(vs) and len(_items(vs)) >= 3:      # a face
            pts = [q for q in (_pos3(v) for v in _items(vs)) if q is not None]
            shapes.append([_wmap(m0, q) for q in pts])
            continue
        ends = _edge_ends(e)                                                    # a line
        if ends:
            segs.append((_wmap(m0, ends[0]), _wmap(m0, ends[1])))
    if segs:
        span = max(_vlen(_vsub(b, a)) for a, b in segs) or 1.0
        shapes += _loops(segs, span * 1e-6)
    return shapes


def open_blender(prog, script, job, background=False):
    """Starts Blender. 1.9: background=True ages it with no Blender window (IngeTrazo stays usable, no
    blank Blender screen while it works) - returns (message, bad, the running Blender)."""
    import subprocess
    prog = _main_exe(prog)
    if not prog or not os.path.isfile(prog):
        return "Blender wasn't found - set where it is on the Program page.", True, None
    try:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        if background:
            log = open(os.path.join(os.path.dirname(job), "blender_log.txt"), "w", encoding="utf-8",
                       errors="replace")
            proc = subprocess.Popen([prog, "-b", "--python", script, "--", job], cwd=os.path.dirname(job),
                                    creationflags=flags, stdout=log, stderr=subprocess.STDOUT)
        else:
            if job.endswith(".blend"):               # the aged file, with the script that puts the panel back
                cmd = [prog, job, "--python", script]
            else:
                cmd = [prog, "--python", script, "--", job]
            proc = subprocess.Popen(cmd, cwd=os.path.dirname(job), creationflags=flags)
    except Exception as e:
        return "Couldn't open Blender: %s" % e, True, None
    return "Opening Blender...", False, proc


# ---------------------------------------------------------------------------
# Bringing the aged parts back in
# ---------------------------------------------------------------------------
BOARD_PAINT = {"color": (150 / 255.0, 110 / 255.0, 70 / 255.0)}
BACK_MODES = [("Put the aged building beside the old one (to its right)", 'beside'),
              ("Hide the old parts", 'hide'), ("Replace the old parts", 'replace'),
              ("Leave the old parts as they are", 'leave')]


def _new_mesh(verts, faces, boards, offset, report):
    """An IngeTrazo mesh from Blender's points and faces (moved by offset). Returns (mesh, [(face,
    corners)] for the colours, board faces)."""
    from core.mesh import Mesh
    target = Mesh()
    shared = {}
    dx, dy, dz = offset

    def P(i):
        v = shared.get(i)
        if v is None:
            q = verts[i]
            v = shared[i] = VertexWrapper(q[0] + dx, q[1] + dy, q[2] + dz)
        return v
    new_faces, board_faces = [], []
    for f, is_board in zip(faces, boards):
        tries = [f]
        if len(f) > 3:
            pts = [verts[i] for i in f]
            nrm = _unit(_newell(pts))
            if any(abs(_vdot(_vsub(q, pts[0]), nrm)) > 1e-7 for q in pts):
                tries = [[f[0], f[k], f[k + 1]] for k in range(1, len(f) - 1)]
        for t in tries:
            try:
                nf = target.add_face([P(i) for i in t])
            except Exception:
                nf = None
            if nf is None and len(t) > 3:
                for kk in range(1, len(t) - 1):
                    tri = [t[0], t[kk], t[kk + 1]]
                    try:
                        tf = target.add_face([P(i) for i in tri])
                    except Exception:
                        tf = None
                    if tf is not None:
                        (board_faces if is_board else new_faces).append((tf, tri))
                    else:
                        report['lost'] = report.get('lost', 0) + 1
                continue
            if nf is None:
                report['lost'] = report.get('lost', 0) + 1
            else:
                (board_faces if is_board else new_faces).append((nf, t))
    for fn in ('recompute_normals', 'update_normals', 'rebuild', 'invalidate'):
        mm = getattr(target, fn, None)
        if callable(mm):
            try:
                mm()
            except Exception:
                pass
    return target, new_faces, board_faces


PROGRESS = [None]          # 2.7: set by the window while bringing it back - called with (done, total, name)


def _tick(i, n, name=""):
    cb = PROGRESS[0]
    if cb is not None:
        try:
            cb(i, n, name)
        except Exception:
            pass


def bring_back_beside(viewport, path, top):
    """1.7: the aged building as a whole new model beside the old one, to its right - the aged parts
    from Blender and a copy of every part that didn't change, the old building left as it was."""
    objs = read_obj(path)
    report = {'groups': 0, 'faces': 0, 'lost': 0}

    def mutate(scene):
        from core.group import Group
        places = [(g, m) for g, m in _placements(top) if getattr(g, 'mesh', None) is not None
                  and _items(getattr(g.mesh, 'faces', None)) and not getattr(g, 'hidden', False)
                  and not (isinstance(getattr(g, 'ext', None), dict) and g.ext.get(AGED_KEY))]
        allp = [_wmap(m, q) for g, m in places for f in _items(g.mesh.faces)
                for q in (_pos3(v) for v in _items(getattr(f, 'vertices', None))) if q is not None]
        if not allp:
            raise RuntimeError("The building is empty.")
        lo = [min(q[i] for q in allp) for i in range(3)]
        hi = [max(q[i] for q in allp) for i in range(3)]
        off = ((hi[0] - lo[0]) * 1.25 + (hi[1] - lo[1]) * 0.0, 0.0, 0.0)
        aged_for = {}
        extra = []
        for name, verts, faces, boards in objs:
            if faces:
                used = sorted(set(i for f in faces for i in f))
                vlo = [min(verts[i][k] for i in used) for k in range(3)]
                vhi = [max(verts[i][k] for i in used) for k in range(3)]
                old = find_original(scene, name, vlo, vhi)
            else:
                old = None
                base_ = name.rsplit(" (", 1)[0] if name.endswith(")") else name
                for g, _m in places:
                    if str(getattr(g, 'name', '')) == base_ and id(g) not in aged_for:
                        old = (g, _m)
                        break
            if old is not None and any(g is old[0] for g, _m in places):
                aged_for[id(old[0])] = (verts, faces, boards)
            elif faces:
                extra.append((name, verts, faces, boards))       # rubble
        kids = []
        for gi, (g, m) in enumerate(places):
            nm = str(getattr(g, 'name', '') or 'Part')
            _tick(gi, len(places) + len(extra), nm)
            got = aged_for.get(id(g))
            if got is not None:
                verts, faces, boards = got
                if not faces:
                    continue                                    # gone in a collapse
                mesh, nfs, bfs = _new_mesh(verts, faces, boards, off, report)
                try:
                    copy_colours((g, m), [(f_, c_) for f_, c_ in nfs], [tuple(q[i] + off[i] for i in range(3))
                                                                         for q in verts]) if False else \
                        copy_colours((g, m), nfs, verts)
                except Exception:
                    pass
                for nf, _c in bfs:
                    try:
                        nf.attrs = dict(BOARD_PAINT)
                    except Exception:
                        pass
            else:                                               # unchanged: copied as it is
                verts, faces, attrs = [], [], []
                flip = False
                for f in _items(g.mesh.faces):
                    for t in face_triangles(f) if _items(getattr(f, 'holes', None)) else \
                            [_items(getattr(f, 'vertices', None))]:
                        q = [_pos3(v) for v in t]
                        if len(q) < 3 or any(x is None for x in q):
                            continue
                        ids_ = list(range(len(verts), len(verts) + len(q)))
                        faces.append(ids_[::-1] if flip else ids_)
                        verts += [_wmap(m, x) for x in q]
                        attrs.append(dict(getattr(f, 'attrs', None) or {}))
                mesh, nfs, _b = _new_mesh(verts, faces, [False] * len(faces), off, report)
                for (nf, _c), a in zip(nfs, attrs):
                    if a:
                        try:
                            nf.attrs = a
                        except Exception:
                            pass
            try:
                ng = Group(mesh, name=nm)
            except TypeError:
                ng = Group(nm)
                ng.mesh = mesh
            try:
                ng.name = nm
                ng.component = False
                ext = dict(getattr(g, 'ext', None) or {})
                ext[AGED_KEY] = 1
                ng.ext = ext
                for attr in ('layer', 'material'):
                    setattr(ng, attr, getattr(g, attr))
            except Exception:
                pass
            try:
                soften_edges(mesh)
            except Exception:
                pass
            kids.append(ng)
            report['groups'] += 1
        for ei, (name, verts, faces, boards) in enumerate(extra):
            _tick(len(places) + ei, len(places) + len(extra), name)
            mesh, _n, _b = _new_mesh(verts, faces, boards, off, report)
            try:
                ng = Group(mesh, name=name)
            except TypeError:
                ng = Group(name)
                ng.mesh = mesh
            try:
                ng.ext = {AGED_KEY: 1}
                ng.component = False
            except Exception:
                pass
            kids.append(ng)
            report['groups'] += 1
        tname = "%s - aged" % str(getattr(top, 'name', '') or 'Building')
        try:
            holder = Group(name=tname)
            if hasattr(holder, 'adopt'):
                holder.adopt(kids)
            else:
                holder.children = kids
            holder.component = False
            holder.ext = {AGED_KEY: 1}
            adds = [holder]
        except Exception:
            adds = kids
        for a in adds:
            if hasattr(scene, 'add_group'):
                scene.add_group(a)
            else:
                scene.groups.append(a)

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
        return "Bringing it back failed: %s" % e, True
    try:
        viewport.scene.version += 1
    except Exception:
        pass
    try:
        viewport.notify_scene_changed()
    except Exception:
        pass
    msg = ("The aged building is beside the old one, to its right - %d parts in '%s - aged'. The old one is "
           "left as it was." % (report['groups'], str(getattr(top, 'name', '') or 'Building')))
    if report.get('lost'):
        msg += " %d faces IngeTrazo wouldn't take were left out." % report['lost']
    return msg, False


def read_obj(path):
    """[(name, points, faces, which faces are boards)], one per object in the file Blender wrote."""
    objs, verts = [], []
    cur = None
    mat = "own"
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.split()
            if not parts or parts[0].startswith('#'):
                continue
            if parts[0] == 'o':
                cur = [line.strip()[1:].strip() or "Part", [], []]
                objs.append(cur)
                mat = "own"
            elif parts[0] == 'usemtl':
                mat = parts[1] if len(parts) > 1 else "own"
            elif parts[0] == 'v' and len(parts) >= 4:
                verts.append((float(parts[1]), float(parts[2]), float(parts[3])))
            elif parts[0] == 'f' and len(parts) >= 4:
                if cur is None:
                    cur = ["Part", [], []]
                    objs.append(cur)
                cur[1].append([int(t.split('/')[0]) - 1 for t in parts[1:]])
                cur[2].append(mat == "boards")
    return [(name, verts, faces, boards) for name, faces, boards in objs]


def find_original(scene, name, lo, hi):
    """The part an aged part was made from: the same name, and about the same place.
    (group, world matrix) or None."""
    base = name
    if base.endswith(")") and " (" in base:
        head, tail = base.rsplit(" (", 1)
        if tail[:-1].isdigit():
            base = head
    span = max(hi[i] - lo[i] for i in range(3)) or 1.0
    tol = span * 0.25
    best = None
    for top in _items(getattr(scene, 'groups', None)):
        for g, m in _placements(top):
            if str(getattr(g, 'name', '') or '') != base:
                continue
            ext = getattr(g, 'ext', None)
            if isinstance(ext, dict) and ext.get(AGED_KEY):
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


def bring_back(viewport, path, mode='hide'):
    """Puts the aged parts in the model, each where its old part is, and hides, replaces or leaves the
    old ones (mode). Returns (message, warning)."""
    objs = read_obj(path)
    report = {'groups': 0, 'faces': 0, 'lost': 0, 'replaced': 0, 'unmatched': 0}
    to_hide = []

    def mutate(scene):
        from core.mesh import Mesh
        from core.group import Group
        for oi, (name, verts, faces, boards) in enumerate(objs):
            _tick(oi, len(objs), name)
            if not faces:                                 # all of it gone (in a collapse): hide the old one
                base_ = name.rsplit(" (", 1)[0] if name.endswith(")") and name.rsplit(" (", 1)[-1][:-1].isdigit() else name
                for top_ in _items(getattr(scene, 'groups', None)):
                    for pg, _m in _placements(top_):
                        ex_ = getattr(pg, 'ext', None)
                        if str(getattr(pg, 'name', '')) == base_ and not (isinstance(ex_, dict) and ex_.get(AGED_KEY)):
                            if mode in ('hide', 'replace'):
                                to_hide.append(pg)
                            report['gone'] = report.get('gone', 0) + 1
                continue
            target = Mesh()
            shared = {}

            def P(i):
                v = shared.get(i)
                if v is None:
                    v = shared[i] = VertexWrapper(*verts[i])
                return v
            made = 0
            new_faces, board_faces = [], []
            for f, is_board in zip(faces, boards):
                tries = [f]
                if len(f) > 3:
                    pts = [verts[i] for i in f]
                    nrm = _unit(_newell(pts))
                    if any(abs(_vdot(_vsub(q, pts[0]), nrm)) > 1e-7 for q in pts):
                        tries = [[f[0], f[k], f[k + 1]] for k in range(1, len(f) - 1)]
                for t in tries:
                    nf = None
                    try:
                        nf = target.add_face([P(i) for i in t])
                    except Exception:
                        nf = None
                    if nf is None and len(t) > 3:
                        for kk in range(1, len(t) - 1):
                            tri = [t[0], t[kk], t[kk + 1]]
                            try:
                                tf = target.add_face([P(i) for i in tri])
                            except Exception:
                                tf = None
                            if tf is not None:
                                made += 1
                                (board_faces if is_board else new_faces).append((tf, tri))
                            else:
                                report['lost'] += 1
                        continue
                    if nf is None:
                        report['lost'] += 1
                    else:
                        made += 1
                        (board_faces if is_board else new_faces).append((nf, t))
            if not made:
                continue
            used = sorted(set(i for f in faces for i in f))
            lo = [min(verts[i][kk] for i in used) for kk in range(3)]
            hi = [max(verts[i][kk] for i in used) for kk in range(3)]
            old = find_original(scene, name, lo, hi)
            if old is None:
                report['unmatched'] += 1
            else:
                try:
                    copy_colours(old, new_faces, verts)
                except Exception as e:
                    print("%s: colours: %s" % (PLUGIN_NAME, e))
            for nf, _f in board_faces:
                try:
                    nf.attrs = dict(BOARD_PAINT)
                except Exception:
                    pass
            gname = str(old[0].name) if old else name
            try:
                g = Group(target, name=gname)
            except TypeError:
                g = Group(gname)
                g.mesh = target
            try:
                g.name = gname
                ext = getattr(g, 'ext', None)
                if not isinstance(ext, dict):
                    g.ext = ext = {}
                if old is not None and isinstance(getattr(old[0], 'ext', None), dict):
                    for kk, vv in old[0].ext.items():
                        ext.setdefault(kk, vv)        # keeps its marks (outside, print piece...)
                ext[AGED_KEY] = 1
            except Exception:
                pass
            placed = False
            if old is not None:
                og, m_old = old
                own = _as_matrix(getattr(og, 'xform', None))
                ok_ = True
                if m_old is None:
                    parent = None
                elif own is None:
                    parent = m_old
                else:
                    io = _inverse(own)
                    parent = (m_old * io) if io is not None else None
                    ok_ = io is not None
                inv = _inverse(parent) if parent is not None else None
                if parent is not None and inv is None:
                    ok_ = False
                lst = _owner_list(scene, og)
                if ok_ and isinstance(lst, list):
                    if inv is not None:
                        try:
                            g.xform = inv
                        except Exception:
                            pass
                    for attr in ('layer', 'material'):
                        try:
                            setattr(g, attr, getattr(og, attr))
                        except Exception:
                            pass
                    idx = next(i for i, x in enumerate(lst) if x is og)
                    prev = next((j for j, x in enumerate(lst) if x is not og and str(getattr(x, 'name', '')) == gname
                                 and isinstance(getattr(x, 'ext', None), dict) and x.ext.get(AGED_KEY)), None)
                    if prev is not None:                   # aged before: the new one takes its place
                        lst[prev] = g
                        report['again'] = report.get('again', 0) + 1
                    elif mode == 'replace':
                        lst[idx] = g
                        try:
                            scene.selection.discard(og)
                        except Exception:
                            pass
                        report['replaced'] += 1
                    else:
                        lst.insert(idx + 1, g)             # beside the old one, in the same group
                        if mode == 'hide':
                            to_hide.append(og)
                    if prev is not None and mode == 'hide' and not getattr(og, 'hidden', False):
                        to_hide.append(og)
                    placed = True
            if not placed and old is None:
                # something new (a heap of rubble): last time's one of the same name makes way for it
                for top_ in _items(getattr(scene, 'groups', None)):
                    for pg, _m in _placements(top_):
                        if placed:
                            break
                        if str(getattr(pg, 'name', '')) == gname and isinstance(getattr(pg, 'ext', None), dict) \
                                and pg.ext.get(AGED_KEY):
                            lst = _owner_list(scene, pg)
                            if isinstance(lst, list):
                                lst[next(i for i, x in enumerate(lst) if x is pg)] = g
                                placed = True
                                report['again'] = report.get('again', 0) + 1
                    if placed:
                        break
            if not placed:
                if hasattr(scene, 'add_group'):
                    scene.add_group(g)
                elif hasattr(scene, 'groups') and isinstance(scene.groups, list):
                    scene.groups.append(g)
                else:
                    raise RuntimeError("Could not add the part to the model.")
                if old is not None and mode in ('hide', 'replace'):
                    to_hide.append(old[0])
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
                soften_edges(target)
            except Exception:
                pass
        if not report['groups'] and not report.get('gone'):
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
        return "Bringing it back failed: %s" % e, True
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
    try:
        viewport.scene.version += 1
    except Exception:
        pass
    try:
        viewport.notify_scene_changed()
    except Exception:
        pass
    n = report['groups']
    msg = "Brought back %d aged part%s (%d faces)." % (n, "" if n == 1 else "s", report['faces'])
    if mode == 'hide' and to_hide:
        msg += " The old parts are hidden (Show / Hide brings them back)."
    elif mode == 'replace':
        msg += " %d old part%s replaced (Ctrl+Z puts them back)." % (report['replaced'], "" if report['replaced'] == 1 else "s")
    if report.get('gone'):
        msg += " %d part%s went altogether in the collapses (hidden)." % (report['gone'], "" if report['gone'] == 1 else "s")
    if report.get('again'):
        msg += " %d aged before - swapped for the new ones." % report['again']
    if report['unmatched']:
        msg += " %d new piece%s (rubble) went in on %s own." % (report['unmatched'], "" if report['unmatched'] == 1 else "s",
                                                              "its" if report['unmatched'] == 1 else "their")
    if report['lost']:
        msg += " %d faces IngeTrazo wouldn't take were left out." % report['lost']
    return msg, bool(report['lost'] > 50)


BLENDER_SCRIPT = r'''# Eddy's Model Works - Age It, Blender side.
# Run by the Age It plugin:  blender --python ed3d_age_it_blender.py -- job.json
# Ages a model sent from IngeTrazo: the roof sags, slates slip and go missing, bricks fall out,
# walls crack and crumble, windows get broken or boarded up, gutters sag, downpipes break,
# chimney pots go missing and boards drop off. Everything stays joined on, so it still prints.
# Works with Blender 4.x to 5.x (no importers/exporters used - the mesh comes in as JSON).

import json, math, os, sys, random

try:
    import bpy, bmesh
    import numpy as np
    from mathutils import Vector, Matrix
    IN_BLENDER = True
except ImportError:          # lets the maths be tested without Blender
    import numpy as np
    IN_BLENDER = False

TAG = "Age It"
PLAIN_COLL = "Age It - as it was"
SETTINGS_NAME = "age it settings.json"


def _h(text):
    """The same number for the same name every time (Python's own hash changes each run)."""
    return sum((i + 1) * ord(c) for i, c in enumerate(str(text)))


def say(*a):
    print(TAG + ":", *a)


# ---------------------------------------------------------------- maths (no Blender)
def unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def value_noise(x, y, seed):
    """Smooth random values 0..1 (one blob about every 1 unit of x, y)."""
    rng = np.random.default_rng(int(seed) + 12345)
    N = 64
    table = rng.random((N, N))
    x = np.asarray(x, float); y = np.asarray(y, float)
    xi = np.floor(x).astype(int); yi = np.floor(y).astype(int)
    tx = x - xi; ty = y - yi
    tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty)
    xi %= N; yi %= N
    x1 = (xi + 1) % N; y1 = (yi + 1) % N
    a = table[yi, xi] * (1 - tx) + table[yi, x1] * tx
    b = table[y1, xi] * (1 - tx) + table[y1, x1] * tx
    return a * (1 - ty) + b * ty


def islands(nv, polys):
    """Which loose part each point is in (joined by faces). Returns labels per point (0..n-1), n."""
    parent = list(range(nv))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for f in polys:
        r0 = find(int(f[0]))
        for i in f[1:]:
            r = find(int(i))
            if r != r0:
                parent[r] = r0
    roots = np.array([find(i) for i in range(nv)], dtype=np.int64)
    _u, lab = np.unique(roots, return_inverse=True)
    return lab, int(lab.max()) + 1 if nv else 0


def face_normals(P, polys):
    out = np.zeros((len(polys), 3))
    area = np.zeros(len(polys))
    for k, f in enumerate(polys):
        q = P[f]
        n = np.zeros(3)
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]
            n += np.cross(a, b)
        a_ = np.linalg.norm(n) / 2.0
        area[k] = a_
        out[k] = n / (2 * a_) if a_ > 1e-15 else n
    return out, area


def rot_about(axis, ang):
    a = unit(axis)
    x, y, z = a
    c, s = math.cos(ang), math.sin(ang)
    C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def wall_axes(normal):
    """u along the wall, v up it, n out of it."""
    n = unit(normal)
    up = np.array([0.0, 0.0, 1.0])
    if abs(n @ up) > 0.95:
        up = np.array([0.0, 1.0, 0.0])
    u = unit(np.cross(up, n))
    v = np.cross(n, u)
    return u, v, n


def jagged_ribbon(pts2, width, rng):
    """A thin closed outline round a wandering line (a crack), pointed at both ends."""
    pts2 = np.asarray(pts2, float)
    m = len(pts2)
    left, right = [], []
    for i in range(m):
        a = pts2[max(i - 1, 0)]
        b = pts2[min(i + 1, m - 1)]
        t = unit(b - a)
        nrm = np.array([-t[1], t[0]])
        w = width * (0.15 if i in (0, m - 1) else rng.uniform(0.6, 1.2)) / 2.0
        left.append(pts2[i] + nrm * w)
        right.append(pts2[i] - nrm * w)
    return np.array(left + right[::-1])


def blob(cx, cy, r, rng, n=12, rough=0.35):
    """A rough round outline (a patch of fallen render, a chip)."""
    a0 = rng.uniform(0, 2 * math.pi)
    out = []
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        rr = r * (1.0 + rng.uniform(-rough, rough))
        out.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * rng.uniform(0.7, 1.0)))
    return np.array(out)


def crack_line(start, direction, length, step, rng, wander=0.45):
    """A crack wandering from start, roughly along direction (2D)."""
    d = unit(direction)
    pts = [np.asarray(start, float)]
    n = max(3, int(length / step))
    for _i in range(n):
        ang = rng.uniform(-wander, wander)
        c, s = math.cos(ang), math.sin(ang)
        dd = np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c])
        pts.append(pts[-1] + dd * step * rng.uniform(0.6, 1.3))
        d = unit(d * 0.7 + dd * 0.3)
    return np.array(pts)


def inside2(x, y, poly):
    c = False
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]; bx, by = poly[(i + 1) % n]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c


def prism(poly2, axes, d_top, d_bot):
    """A closed solid from a 2D outline on the wall (u, v), from d_top down to d_bot along n.
    Returns (points, faces)."""
    u, v, n = axes
    poly2 = np.asarray(poly2, float)
    m = len(poly2)
    if m >= 3:
        s = sum(poly2[i][0] * poly2[(i + 1) % m][1] - poly2[(i + 1) % m][0] * poly2[i][1] for i in range(m))
        if s < 0:
            poly2 = poly2[::-1]
    top = poly2[:, :1] * u + poly2[:, 1:2] * v + d_top * n
    bot = poly2[:, :1] * u + poly2[:, 1:2] * v + d_bot * n
    P = np.vstack([top, bot])
    F = [list(range(m)), list(range(2 * m - 1, m - 1, -1))]
    for i in range(m):
        j = (i + 1) % m
        F.append([j, i, m + i, m + j])
    return P, F


def crater(poly2, axes, d_top, depth, rng, rings=12, centre=None):
    """_crater, checked: one whose sides cross themselves is made again (a crossed cutter can make
    Blender's cut take for ever); after a few goes, a plainer one."""
    try:
        from mathutils.bvhtree import BVHTree
    except Exception:
        return _crater(poly2, axes, d_top, depth, rng, rings, centre)
    for go in range(6):
        P, F = _crater(poly2, axes, d_top, depth, rng, rings if go < 4 else 6, centre)
        t = BVHTree.FromPolygons([tuple(q) for q in P], F)
        if not t.overlap(t):
            return P, F
    return P, F


def brick_steps(poly2, course, brick, rng, shift=0.0):
    """Any outline (u along the courses, v up) turned into the shape bricks leave when they come out:
    each course ends at a half brick (the joints staggered course to course), so the edge is square steps
    - no spikes. shift moves the grid a little (layers of one cut mustn't share faces). (u, v) points."""
    poly2 = np.asarray(poly2, float)
    half = max(brick * 0.5, 1e-9)
    course = max(course, 1e-9)
    lo_v, hi_v = poly2[:, 1].min(), poly2[:, 1].max()
    y0 = math.floor((lo_v - shift * course) / course) * course + shift * course
    rows = []
    y = y0
    m = len(poly2)
    while y < hi_v - course * 0.3:
        ym = y + course * 0.5
        xs = []
        for i in range(m):
            a, b = poly2[i], poly2[(i + 1) % m]
            if (a[1] - ym) * (b[1] - ym) < 0:
                xs.append(a[0] + (b[0] - a[0]) * (ym - a[1]) / (b[1] - a[1]))
        if len(xs) >= 2:
            off = half * 0.5 * (int(round((y - y0) / course)) % 2) + shift * half
            xl = math.floor((min(xs) - off) / half + rng.uniform(-0.45, 0.45)) * half + off
            xr = math.ceil((max(xs) - off) / half + rng.uniform(-0.45, 0.45)) * half + off
            if xr - xl < half:
                xr = xl + half
            rows.append([xl, xr, y, y + course])
        y += course
    if not rows:
        return [tuple(q) for q in poly2]
    for i in range(1, len(rows)):                        # each course overlaps the one under it
        rows[i][0] = min(rows[i][0], rows[i - 1][1] - half)
        rows[i][1] = max(rows[i][1], rows[i - 1][0] + half)
    R_, L_ = [], []
    for xl, xr, a, b in rows:
        R_ += [(xr, a), (xr, b)]
        L_ += [(xl, a), (xl, b)]
    out = []
    for q in R_ + L_[::-1]:
        if not out or abs(q[0] - out[-1][0]) + abs(q[1] - out[-1][1]) > 1e-9:
            out.append(q)
    return out


def brick_hole(poly2, axes, d_front, d_back, depth, rng, course, brick, through=False):
    """A hole where bricks have come out: square stepped edges along the courses, in layers - wider at
    the face, a course or two narrower further in (or wider again at the back if it goes through), as
    brickwork breaks. [(points, faces)] - the layers overlap, so the cut takes them all together."""
    poly2 = np.asarray(poly2, float)
    cc = poly2.mean(0)
    def sized(sc):
        return cc + (poly2 - cc) * sc
    cuts = []
    if through:
        T = d_front - d_back
        cuts.append(prism(brick_steps(sized(1.0), course, brick, rng, 0.0), axes, d_front + T, d_back - T))
        cuts.append(prism(brick_steps(sized(1.18), course, brick, rng, 0.13), axes, d_front + T * 0.5,
                          d_front - T * rng.uniform(0.25, 0.4)))
        cuts.append(prism(brick_steps(sized(1.1), course, brick, rng, 0.27), axes, d_back + T * rng.uniform(0.25, 0.4),
                          d_back - T * 0.5))
    else:
        top = d_front + max(depth, 1e-6) * 0.5
        for k, (sc, f) in enumerate([(1.0, rng.uniform(0.35, 0.5)), (0.84, rng.uniform(0.65, 0.8)), (0.7, 1.0)]):
            cuts.append(prism(brick_steps(sized(sc), course, brick, rng, 0.13 * k), axes, top, d_front - depth * f))
    return cuts


def stepped_blob(cx, cy, r, rng, course, brick):
    """A rough round outline whose edge steps along the brick courses - each course ends at its own
    half brick, as if the bricks had been pulled out. (u, v) points, anticlockwise."""
    course = max(course, r / 40.0)
    half = max(brick * 0.5, 1e-9)
    nrow = max(3, int(round(2 * r / course)))
    nrow += 1 - nrow % 2                                 # odd: the middle course straddles the centre
    y0 = cy - nrow * course / 2.0
    left, right = [], []
    for i in range(nrow):
        y = y0 + (i + 0.5) * course
        h = math.sqrt(max(0.0, 1.0 - ((y - cy) / r) ** 2))
        w = max(half * 0.6, r * h * rng.uniform(0.78, 1.12))
        off = half * 0.5 * (i % 2)                       # the courses' joints stagger
        xr = cx + math.ceil((w - off) / half) * half + off - half * rng.integers(0, 2)
        xl = cx - math.ceil((w + off) / half) * half + off + half * rng.integers(0, 2)
        if xr - xl < half:
            xr, xl = cx + half * 0.5, cx - half * 0.5
        right.append(xr)
        left.append(xl)
    # widest in the middle course, never wider again further up or down, so every step faces outwards
    # (seen from the middle, nothing hides behind anything - the cutter can't fold over itself)
    mid = min(nrow - 1, max(0, int((cy - y0) / course)))   # the course through the middle
    right[mid] = max(right); left[mid] = min(left)
    for i in list(range(mid + 1, nrow)):
        right[i] = min(right[i], right[i - 1]); left[i] = max(left[i], left[i - 1])
    for i in list(range(mid - 1, -1, -1)):
        right[i] = min(right[i], right[i + 1]); left[i] = max(left[i], left[i + 1])
    R_, L_ = [], []
    for i in range(nrow):
        a, b = y0 + i * course, y0 + (i + 1) * course
        R_ += [(right[i], a), (right[i], b)]
        L_ += [(left[i], a), (left[i], b)]
    out = []
    for q in R_ + L_[::-1]:                              # no repeated points
        if not out or abs(q[0] - out[-1][0]) + abs(q[1] - out[-1][1]) > 1e-9:
            out.append(q)
    return out


def _crater(poly2, axes, d_top, depth, rng, rings=12, centre=None):
    """A cut that goes in from a ragged outline and ends in a rough, broken hollow (not a flat face).
    The outline is filled in with more points, then every point goes its own way in: each step a
    little further in and a little deeper than the one before (never back), by its own random amount,
    so the sides are broken and lumpy without the cutter ever folding over itself (a folded one made
    the cut in Blender take for ever). (points, faces)"""
    u, v, n = axes
    poly2 = np.asarray(poly2, float)
    m0 = len(poly2)
    s_ = sum(poly2[i][0] * poly2[(i + 1) % m0][1] - poly2[(i + 1) % m0][0] * poly2[i][1] for i in range(m0))
    if s_ < 0:
        poly2 = poly2[::-1]
    # more points round the outline, so the broken edge isn't a few big flat facets
    seg = np.linalg.norm(np.roll(poly2, -1, 0) - poly2, axis=1)
    per = float(seg.sum()) or 1.0
    want = int(min(120, max(48, m0)))
    step = per / want
    pts = []
    for i in range(m0):
        a, b = poly2[i], poly2[(i + 1) % m0]
        k = max(1, int(round(seg[i] / step)))
        for t in range(k):
            pts.append(a + (b - a) * (t / float(k)))
    poly2 = np.array(pts)
    m = len(poly2)
    cc = poly2.mean(0) if centre is None else np.asarray(centre, float)
    # each point's own way in: how fast it closes in and how fast it goes deep, smoothed a little round
    # the outline so neighbours go roughly together (lumps, not spikes)
    def wobble(lo, hi):
        w = np.array([rng.uniform(lo, hi) for _ in range(m)])
        for _ in range(2):
            w = (np.roll(w, 1) + 2 * w + np.roll(w, -1)) / 4.0
        return w
    sc = np.ones(m)
    dd = np.full(m, float(d_top))
    P, F = [], []
    for j in range(m):
        q = poly2[j]
        P.append(q[0] * u + q[1] * v + d_top * n)
    # the sides go in steeply first, then the bottom closes in like a rough dish (lumpy rings, not a
    # starburst of long thin facets meeting at one point)
    n_side = max(2, int(round(rings * 0.45)))
    n_floor = rings - n_side
    for k in range(1, rings + 1):
        if k <= n_side:
            f = 1.0 - np.clip(wobble(0.0, 0.05), 0.0, 0.2)
            dd = dd - depth * 0.72 / n_side * wobble(0.4, 1.6)
        else:
            f = np.clip(0.12 ** (1.0 / n_floor) * rng.uniform(0.96, 1.04), 0.3, 1.0) * np.ones(m)
            dd = dd - depth * 0.28 / n_floor * wobble(0.5, 1.5)
        sc = sc * f
        for j in range(m):
            q = cc + (poly2[j] - cc) * sc[j]
            P.append(q[0] * u + q[1] * v + dd[j] * n)
    for k in range(rings):
        for j in range(m):
            a, b = k * m + j, k * m + (j + 1) % m
            F.append([b, a, a + m])
            F.append([b, a + m, b + m])
    # the bottom: lumpy, not a flat lid - a smaller ring pushed in further, then a middle point
    last = np.array(P[rings * m:rings * m + m])
    bc = last.mean(0)
    bc = bc + (cc[0] * u + cc[1] * v) - ((bc @ u) * u + (bc @ v) * v)     # on the line through the centre
    lowest = float((last @ n).min())
    P.append(bc + n * (lowest - depth * rng.uniform(0.02, 0.05) - (bc @ n)))   # a point past them all
    mid = len(P) - 1
    for j in range(m):
        a, b = rings * m + j, rings * m + (j + 1) % m
        F.append([b, a, mid])
    P.append(cc[0] * u + cc[1] * v + d_top * n)          # the front cap's middle
    ftop = len(P) - 1
    for j in range(m):
        F.append([j, (j + 1) % m, ftop])
    return np.array(P), F


def board(cu, cv, length, width, ang, axes, d0, thick):
    """One plank nailed over a window: a box on the wall face."""
    u, v, n = axes
    c, s = math.cos(ang), math.sin(ang)
    hl, hw = length / 2.0, width / 2.0
    corners = [(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)]
    poly = [(cu + x * c - y * s, cv + x * s + y * c) for x, y in corners]
    return prism(poly, axes, d0 + thick, d0 - thick * 0.05)


# ---------------------------------------------------------------- Blender part
def build_mesh(name, verts, faces, mats=None):
    me = bpy.data.meshes.new(name)
    verts = np.asarray(verts, dtype=np.float64).reshape(-1, 3)
    faces = [list(map(int, f)) for f in faces if len(f) >= 3]
    loops = np.array([i for f in faces for i in f], np.int32)
    sizes = np.array([len(f) for f in faces], np.int32)
    starts = np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32) if len(sizes) else np.zeros(0, np.int32)
    try:
        me.vertices.add(len(verts))
        me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
        me.loops.add(len(loops))
        me.loops.foreach_set("vertex_index", loops)
        me.polygons.add(len(sizes))
        me.polygons.foreach_set("loop_start", starts)
        try:
            me.polygons.foreach_set("loop_total", sizes)
        except Exception:
            pass
        me.update(calc_edges=True)
    except Exception as e:
        say("quick mesh build failed (%s), using from_pydata" % e)
        bpy.data.meshes.remove(me)
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in verts], [], [tuple(f) for f in faces])
    if mats is not None and len(mats) == len(me.polygons):
        me.polygons.foreach_set("material_index", np.asarray(mats, np.int32))
    me.validate()
    me.update()
    return me


def mesh_data(me):
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    np_ = len(me.polygons)
    ls = np.empty(np_, np.int32); lt = np.empty(np_, np.int32)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    return co.reshape(-1, 3), [vi[a:a + b] for a, b in zip(ls, lt)]


def set_mesh(ob, P, polys, mats=None):
    old = ob.data
    ob.data = build_mesh(ob.name, P, polys, mats)
    for m in old.materials:
        ob.data.materials.append(m)
    if old.users == 0:
        bpy.data.meshes.remove(old)


def mesh_mats(me):
    m = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", m)
    return m


def drop_unused(P, polys):
    used = np.zeros(len(P), bool)
    for f in polys:
        used[f] = True
    newi = np.cumsum(used) - 1
    return P[used], [newi[f] for f in polys]


def tidy(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    co = [v.co for v in bm.verts]
    size = max((max(c[i] for c in co) - min(c[i] for c in co)) for i in range(3)) if co else 1.0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=max(size * 1e-7, 1e-9))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()


def densify(ob, step):
    """Cuts the long edges of ob's faces up until none is longer than step, so a bend shows."""
    if step <= 0:
        return
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for _i in range(8):
        long_ = [e for e in bm.edges if e.calc_length() > step]
        if not long_ or len(bm.faces) > 400000:
            break
        bmesh.ops.subdivide_edges(bm, edges=long_, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def make_object(name, me, coll=None):
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def material(name, rgb):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (rgb[0], rgb[1], rgb[2], 1.0)
    return mat


ROLE_COLOUR = {"coping": (0.70, 0.68, 0.62), "tiles": (0.33, 0.35, 0.40), "ridge": (0.30, 0.30, 0.33), "roof": (0.45, 0.42, 0.40),
               "flashing": (0.45, 0.47, 0.50), "wall": (0.66, 0.36, 0.27), "glass": (0.30, 0.38, 0.45),
               "gutter": (0.15, 0.15, 0.16), "downpipe": (0.15, 0.15, 0.16), "pot": (0.72, 0.42, 0.28),
               "chimney": (0.62, 0.34, 0.26), "timber": (0.50, 0.38, 0.25), "barrel": (0.62, 0.34, 0.26), "other": (0.75, 0.73, 0.70)}


# ---- the effects ----
class Ager:
    def __init__(self, job, seed):
        self.job = job
        self.o = job.get("opts", {})
        self.k = float(job.get("k") or 1.0)          # model units for each real mm
        self.rng = random.Random(int(seed))
        self.seed = int(seed)
        self.notes = []
        self.roof_holes = []
        self.extra_spots = []            # 4.1: more places for rubble heaps (under bricks out, roof holes)

    def mm(self, key, default=0.0):
        return float(self.o.get(key, default)) * self.k

    def pc(self, key, default=0.0):
        return max(0.0, min(1.0, float(self.o.get(key, default)) / 100.0))

    # -------- roof sag
    def sag_roofs(self, obs):
        A, B = self.mm("roof_sag", 0), self.mm("roof_belly", 0)
        roofish = [ob for ob in obs if ob["ai_role"] in ("tiles", "ridge", "roof", "flashing")]
        if not roofish or (A <= 0 and B <= 0):
            return
        pts = np.vstack([mesh_data(ob.data)[0] for ob in roofish])
        ridge = [ob for ob in roofish if ob["ai_role"] == "ridge"]
        rp = np.vstack([mesh_data(ob.data)[0] for ob in ridge]) if ridge else pts
        xy = rp[:, :2] - rp[:, :2].mean(0)
        w, vec = np.linalg.eigh(xy.T @ xy)
        ax = np.array([vec[0, 1], vec[1, 1], 0.0])          # the ridge's way
        if not ridge:                                        # the roof's long way
            xy = pts[:, :2] - pts[:, :2].mean(0)
            w, vec = np.linalg.eigh(xy.T @ xy)
            ax = np.array([vec[0, 1], vec[1, 1], 0.0])
        s_all = pts @ ax
        s0, s1 = s_all.min(), s_all.max()
        z0, z1 = pts[:, 2].min(), pts[:, 2].max()
        if s1 - s0 < 1e-9 or z1 - z0 < 1e-9:
            return
        step = max(min(s1 - s0, z1 - z0) / 16.0, 1e-9)
        for ob in roofish:
            densify(ob, step)
            P, polys = mesh_data(ob.data)
            s = np.clip((P @ ax - s0) / (s1 - s0), 0, 1)
            h = np.clip((P[:, 2] - z0) / (z1 - z0), 0, 1)
            dz = -A * np.sin(math.pi * s) * h - B * np.sin(math.pi * h) * (0.4 + 0.6 * np.sin(math.pi * s))
            P[:, 2] += dz
            set_mesh(ob, P, polys)
            ob["ai_changed"] = 1
        # 4.3: the chimneys go down with it - the same sag where they stand (nothing below the eaves moves)
        for ob in obs:
            if ob["ai_role"] not in ("chimney", "pot") or not len(ob.data.polygons):
                continue
            P, polys = mesh_data(ob.data)
            c = P.mean(0)
            s = float(np.clip((c @ ax - s0) / (s1 - s0), 0, 1))
            h = np.clip((P[:, 2] - z0) / (z1 - z0), 0, 1)
            dz = -A * math.sin(math.pi * s) * h - B * np.sin(math.pi * h) * (0.4 + 0.6 * math.sin(math.pi * s))
            P[:, 2] += dz
            set_mesh(ob, P, polys, mesh_mats(ob.data))
            ob["ai_changed"] = 1
        self.notes.append("roof sagged")

    # -------- slates and tiles
    def age_tiles(self, ob, ridge=False):
        P, polys = mesh_data(ob.data)
        if not polys:
            return
        lab, n = islands(len(P), polys)
        if n < 3:
            return
        fn, area = face_normals(P, polys)
        flab = np.array([lab[f[0]] for f in polys])
        miss = self.pc("ridge_missing" if ridge else "tiles_missing")
        slip = 0.0 if ridge else self.pc("tiles_slipped")
        slip_d = self.mm("tiles_slip", 60)
        turn = math.radians(float(self.o.get("tiles_turn", 10)))
        patch = max(self.mm("tiles_patch", 900), 1e-9)
        cen = np.zeros((n, 3)); cnt = np.zeros(n)
        np.add.at(cen, lab, P); np.add.at(cnt, lab, 1)
        cen /= np.maximum(cnt, 1)[:, None]
        nrm = np.zeros((n, 3))
        np.add.at(nrm, flab, fn * area[:, None] * (fn[:, 2:3] > 0.2))
        noise = value_noise(cen[:, 0] / patch + cen[:, 2] / patch * 0.7, cen[:, 1] / patch, self.seed + (7 if ridge else 3))
        gone = np.zeros(n, bool)
        rng = np.random.default_rng(self.seed + (11 if ridge else 5))
        if miss > 0:
            # in holes (patches) mostly, plus the odd one on its own
            score = noise * 0.75 + rng.random(n) * 0.25
            k = int(round(n * miss))
            if k:
                gone[np.argsort(-score)[:k]] = True
        moved = 0
        if slip > 0:
            cand = np.flatnonzero(~gone)
            score = rng.random(len(cand)) + (1 - noise[cand]) * 0.0
            k = int(round(n * slip))
            for i in cand[np.argsort(-score)[:k]]:
                nn = unit(nrm[i]) if np.linalg.norm(nrm[i]) > 0 else np.array([0, 0, 1.0])
                down = np.array([0.0, 0.0, -1.0])
                d = down - (down @ nn) * nn
                if np.linalg.norm(d) < 1e-6:
                    continue
                d = unit(d)
                sel = lab == i
                R = rot_about(nn, rng.uniform(-turn, turn))
                c = cen[i]
                P[sel] = (P[sel] - c) @ R.T + c + d * slip_d * rng.uniform(0.5, 1.0)
                moved += 1
        if not ridge and gone.any():
            # 3.9: remember where the slates went, so the roof under them can be opened up (open_roof)
            nn = nrm[gone].sum(0)
            nn = unit(nn) if np.linalg.norm(nn) > 0 else np.array([0.0, 0.0, 1.0])
            axes = wall_axes(nn)
            u, v, w = axes
            U, V, W = P @ u, P @ v, P @ w
            ulo = np.full(n, np.inf); uhi = np.full(n, -np.inf)
            vlo = np.full(n, np.inf); vhi = np.full(n, -np.inf)
            wlo = np.full(n, np.inf)
            np.minimum.at(ulo, lab, U); np.maximum.at(uhi, lab, U)
            np.minimum.at(vlo, lab, V); np.maximum.at(vhi, lab, V)
            np.minimum.at(wlo, lab, W)
            g = np.flatnonzero(gone)
            self.roof_holes.append({"axes": axes, "rects": np.stack([ulo[g], uhi[g], vlo[g], vhi[g]], 1),
                                    "d_top": float(np.median(wlo)),
                                    "slate_w": float(np.median(uhi - ulo)), "slate_h": float(np.median(vhi - vlo))})
        keep = [f for f, l in zip(polys, flab) if not gone[l]]
        if gone.any() or moved:
            P2, k2 = drop_unused(P, keep)
            set_mesh(ob, P2, k2)
            ob["ai_changed"] = 1
            self.notes.append("%s: %d %s gone, %d slipped" % (ob.name, int(gone.sum()),
                                                               "ridge tiles" if ridge else "slates", moved))

    # -------- 3.9: holes in the roof where the slates have gone, rafters and battens showing
    def open_roof(self, obs):
        roofs = [ob for ob in obs if len(ob.data.polygons) and (ob["ai_role"] == "roof" or
                 (ob["ai_role"] == "other" and "roof" in ob.name.lower()))]
        thru = self.pc("tiles_through", 100)
        if not self.roof_holes or not roofs or thru <= 0:
            return []
        rng = np.random.default_rng(self.seed + 97)
        gap = max(self.mm("rafter_spacing", 450), 1e-9)
        bat_w, bat_d = self.mm("batten_w", 50), self.mm("batten_d", 25)
        raf_w, raf_d = self.mm("rafter_w", 50), self.mm("rafter_d", 100)
        made, holes_n = [], 0
        # 4.5: the roof as it is now (sagged, no holes yet), so the timbers can follow it down
        RP, RF, roff = [], [], 0
        for ob in roofs:
            Pq, Fq = mesh_data(ob.data)
            RP.append(Pq)
            RF.extend([tuple(int(x) + roff for x in f) for f in Fq])
            roff += len(Pq)
        rtree = None
        try:
            from mathutils.bvhtree import BVHTree
            from mathutils import Vector
            rtree = BVHTree.FromPolygons([tuple(q) for q in np.vstack(RP)], RF) if RF else None
        except Exception:
            rtree = None
        RPall = np.vstack(RP) if RP else np.zeros((0, 3))
        sag_w = self.mm("roof_sag", 0) + self.mm("roof_belly", 0)
        for h in self.roof_holes:
            axes = h["axes"]
            u, v, w = axes
            R = h["rects"]
            cs = max(min(h["slate_w"], h["slate_h"]) / 2.0, 1e-9)
            u0, v0 = R[:, 0].min() - cs, R[:, 2].min() - cs
            nu = int(math.ceil((R[:, 1].max() - u0) / cs)) + 2
            nv = int(math.ceil((R[:, 3].max() - v0) / cs)) + 2
            if nu * nv > 4_000_000:
                continue
            grid = np.zeros((nu, nv), bool)
            for a, b, c, d in R:
                i0, i1 = int(round((a - u0) / cs)), int(round((b - u0) / cs))
                j0, j1 = int(round((c - v0) / cs)), int(round((d - v0) / cs))
                if i1 > i0 and j1 > j0:
                    grid[i0:i1, j0:j1] = True
            # the holes: joined-up patches of cells, at least two slates' worth
            lab = np.zeros((nu, nv), int)
            nl = 0
            for i in range(nu):
                for j in range(nv):
                    if grid[i, j] and not lab[i, j]:
                        nl += 1
                        stack = [(i, j)]
                        lab[i, j] = nl
                        while stack:
                            x, y = stack.pop()
                            for xx, yy in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                                if 0 <= xx < nu and 0 <= yy < nv and grid[xx, yy] and not lab[xx, yy]:
                                    lab[xx, yy] = nl
                                    stack.append((xx, yy))
            per_slate = max(1.0, (h["slate_w"] * h["slate_h"]) / (cs * cs))
            keep = np.zeros(nl + 1, bool)
            for k in range(1, nl + 1):
                if (lab == k).sum() >= per_slate * 2 and rng.random() < thru:
                    keep[k] = True
            open_ = keep[lab]
            if not open_.any():
                continue
            # the roof under them: how thick it is
            d_top = h["d_top"]
            thick = 0.0
            for ob in roofs:
                Pq = mesh_data(ob.data)[0]
                Wq = Pq @ w
                near = np.abs(Wq - d_top) < max(cs * 20, 1e-9)
                if near.any():
                    thick = max(thick, float(d_top - Wq[near].min()))
            thick = max(thick, raf_d + bat_d)
            # cutters: runs of cells along each row, the same runs on rows above merged into one box
            boxes = []
            for j in range(nv):
                i = 0
                while i < nu:
                    if open_[i, j]:
                        k = i
                        while k < nu and open_[k, j]:
                            k += 1
                        if boxes and boxes[-1][3] == j and boxes[-1][0] == i and boxes[-1][1] == k:
                            boxes[-1][3] = j + 1
                        else:
                            found = None
                            for bx in boxes:
                                if bx[0] == i and bx[1] == k and bx[3] == j:
                                    found = bx
                                    break
                            if found is not None:
                                found[3] = j + 1
                            else:
                                boxes.append([i, k, j, j + 1])
                        i = k
                    else:
                        i += 1
            eps = cs * 0.01
            cuts = []
            RU, RV, RW = RPall @ u, RPall @ v, RPall @ w
            for i0, i1, j0, j1 in boxes:
                poly = [(u0 + i0 * cs - eps, v0 + j0 * cs - eps), (u0 + i1 * cs + eps, v0 + j0 * cs - eps),
                        (u0 + i1 * cs + eps, v0 + j1 * cs + eps), (u0 + i0 * cs - eps, v0 + j1 * cs + eps)]
                top_, bot_ = d_top + cs * 4, d_top - thick * 1.3 - cs
                if sag_w > 0 and len(RPall):
                    # 4.5: a sagged roof dips below the flat cut - go as deep as the roof does here
                    a0, a1 = u0 + i0 * cs - cs, u0 + i1 * cs + cs
                    b0, b1 = v0 + j0 * cs - cs, v0 + j1 * cs + cs
                    sel = (RU >= a0) & (RU <= a1) & (RV >= b0) & (RV <= b1) & \
                          (RW > d_top - thick * 1.3 - sag_w - cs) & (RW < d_top + sag_w + cs)
                    if sel.any():
                        top_ = max(top_, float(RW[sel].max()) + cs * 4)
                        bot_ = min(bot_, float(RW[sel].min()) - cs)
                cuts.append(prism(poly, axes, top_, bot_))
            for ob in roofs:
                if boolean_cut(ob, cuts):
                    ob["ai_changed"] = 1
            holes_n += int(keep.sum())
            # 4.1: what fell through lands inside, under each hole
            for kk in np.flatnonzero(keep):
                if kk == 0:
                    continue
                ii, jj = np.nonzero(lab == kk)
                if not len(ii):
                    continue
                cu_, cv_ = u0 + (ii.mean() + 0.5) * cs, v0 + (jj.mean() + 0.5) * cs
                area = len(ii) * cs * cs
                c3 = u * cu_ + v * cv_ + w * d_top
                self.extra_spots.append((c3, max(self.mm("rubble_size", 215) * 3.0, math.sqrt(area / math.pi) * 0.7)))
            # the timbers showing through: rafters up the slope, battens across them
            allP, allF, off = [], [], 0

            def box(a0, a1, b0, b1, top, bot):
                nonlocal off
                Pb, Fb = prism([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], axes, top, bot)
                allP.append(Pb)
                allF.extend([[int(x) + off for x in f] for f in Fb])
                off += len(Pb)
            bat_top, raf_top = d_top, d_top - bat_d
            for uc in np.arange(math.ceil((u0) / gap) * gap, u0 + nu * cs, gap):
                ci = int((uc - u0) / cs)
                if not (0 <= ci < nu):
                    continue
                col = open_[ci]
                j = 0
                while j < nv:
                    if col[j]:
                        k = j
                        while k < nv and col[k]:
                            k += 1
                        box(uc - raf_w / 2, uc + raf_w / 2, v0 + j * cs, v0 + k * cs, raf_top, raf_top - raf_d)
                        j = k
                    else:
                        j += 1
            gauge = max(h["slate_h"] * 0.5, bat_w * 2)
            for vc in np.arange(math.ceil(v0 / gauge) * gauge, v0 + nv * cs, gauge):
                cj = int((vc - v0) / cs)
                if not (0 <= cj < nv):
                    continue
                row = open_[:, cj]
                i = 0
                while i < nu:
                    if row[i]:
                        k = i
                        while k < nu and row[k]:
                            k += 1
                        box(u0 + i * cs, u0 + k * cs, vc - bat_w / 2, vc + bat_w / 2, bat_top, bat_top - bat_d)
                        i = k
                    else:
                        i += 1
            if allF:
                name = "Roof timbers - %d" % (len(made) + 1)
                me = build_mesh(name, np.vstack(allP), allF)
                me.materials.append(material("Age It - roof timbers", (0.45, 0.32, 0.2)))
                ob = make_object(name, me)
                if rtree is not None and sag_w > 0:
                    # 4.5: bend them down with the roof - each point dropped onto the roof under it
                    densify(ob, max(cs * 2, gap * 0.25))
                    Pt, Ft = mesh_data(ob.data)
                    Wt = Pt @ w
                    lift = d_top + sag_w * 2 + cs * 10
                    drop_ = np.full(len(Pt), np.nan)
                    for ii in range(len(Pt)):
                        o_ = Pt[ii] - w * (Wt[ii] - lift)
                        hit = rtree.ray_cast(Vector(o_), Vector(-w), sag_w * 4 + thick * 4 + cs * 40)
                        if hit[0] is not None:
                            dd = float(np.dot(np.array(hit[0]), w)) - d_top
                            if -(sag_w * 1.3 + thick + cs) <= dd <= cs * 2:    # not the far side of the roof
                                drop_[ii] = dd
                    ok_ = ~np.isnan(drop_)
                    if ok_.any():
                        if not ok_.all():
                            # past the roof's edge: the same drop as the nearest point that is over it
                            UV = np.stack([Pt @ u, Pt @ v], 1)
                            good = np.flatnonzero(ok_)
                            for ii in np.flatnonzero(~ok_):
                                jj = good[np.argmin(((UV[good] - UV[ii]) ** 2).sum(1))]
                                drop_[ii] = drop_[jj]
                        Pt = Pt + w[None, :] * drop_[:, None]
                    set_mesh(ob, Pt, Ft)
                shade_flat(ob.data)
                ob["ai_rubble"] = 1
                ob["ai_changed"] = 1
                made.append(ob)
        if holes_n:
            self.notes.append("%d hole%s through the roof, rafters showing" % (holes_n, "" if holes_n == 1 else "s"))
        return made

    # -------- walls
    def age_wall(self, ob):
        P, polys = mesh_data(ob.data)
        if not polys:
            return
        axes = wall_axes(ob.get("ai_normal", (0, -1, 0)))
        u, v, n = axes
        d0 = float(np.asarray(ob.get("ai_point", (0, 0, 0)), float) @ n)
        U, V, D = P @ u, P @ v, P @ n
        u0, u1, v0, v1 = U.min(), U.max(), V.min(), V.max()
        thick = max(D.max() - D.min(), 1e-6)
        holes = [np.array([[np.asarray(q) @ u, np.asarray(q) @ v] for q in h]) for h in (ob.get("ai_holes") or [])]
        rng = np.random.default_rng(self.seed + _h(ob.name) % 1000)
        changed = False
        # bricks: the loose parts on the wall (not the wall itself)
        lab, nis = islands(len(P), polys)
        flab = np.array([lab[f[0]] for f in polys]) if polys else np.zeros(0, int)
        if nis > 8:
            sizes = np.bincount(lab, minlength=nis)
            body = int(np.argmax(sizes))
            cen = np.zeros((nis, 3)); cnt = np.zeros(nis)
            np.add.at(cen, lab, P); np.add.at(cnt, lab, 1)
            cen /= np.maximum(cnt, 1)[:, None]
            cu, cv = cen @ u, cen @ v
            near_edge = np.minimum(np.minimum(cu - u0, u1 - cu), (cv - v0) * 0.6) / max(u1 - u0, v1 - v0, 1e-9)
            patch = max(self.mm("bricks_patch", 700), 1e-9)
            noise = value_noise(cu / patch, cv / patch, self.seed + 21)
            score = noise * 0.6 + (1 - np.clip(near_edge * 6, 0, 1)) * 0.25 + rng.random(nis) * 0.15
            score[body] = -1
            # only the bricks laid on the face (thin) - an arch ring's stones go right through the wall,
            # and taking one out left a hole through it
            dlo = np.full(nis, np.inf); dhi = np.full(nis, -np.inf)
            np.minimum.at(dlo, lab, D); np.maximum.at(dhi, lab, D)
            deep = (dhi - dlo) > thick * 0.45
            score[deep] = -1
            units = int((score >= 0).sum())
            gone = np.zeros(nis, bool)
            k = int(round(units * self.pc("bricks_missing")))
            if k:
                gone[np.argsort(-score)[:k]] = True
            sunk = 0
            ks = int(round(units * self.pc("bricks_sunk")))
            if ks:
                cand = [i for i in np.argsort(-(rng.random(nis) + noise * 0.5))
                        if i != body and not gone[i] and not deep[i]][:ks]
                depth = self.mm("sink_depth", 8)
                for i in cand:
                    sel = lab == i
                    P[sel] -= n * depth * rng.uniform(0.4, 1.0)
                    sunk += 1
            if gone.sum() >= 8:
                # 4.1: a small heap at the foot of the wall, under where most of them came out
                g_ = np.flatnonzero(gone)
                wcu = float(np.median(cu[g_]))
                Lb = self.mm("rubble_size", 215)
                r_ = max(Lb * 3.0, min(self.mm("collapse_size", 1800) * 0.35, math.sqrt(len(g_)) * Lb * 0.6))
                base = u * wcu + v * v0 + n * d0
                self.extra_spots.append((base + n * r_ * 0.8, r_))
            if gone.any() or sunk:
                polys = [f for f, l in zip(polys, flab) if not gone[l]]
                P, polys = drop_unused(P, polys)
                changed = True
                self.notes.append("%s: %d bricks out, %d worn back" % (ob.name, int(gone.sum()), sunk))
        # boards over windows
        new_parts = []
        nb = int(round(len(holes) * self.pc("boarded")))
        if nb and holes:
            bw, bt = self.mm("board_w", 175), self.mm("board_t", 25)
            pick = rng.permutation(len(holes))[:nb]
            for hi in pick:
                h = holes[hi]
                hu0, hu1, hv0, hv1 = h[:, 0].min(), h[:, 0].max(), h[:, 1].min(), h[:, 1].max()
                if hu1 - hu0 < bw * 0.5 or hv1 - hv0 < bw * 0.5:
                    continue
                length = (hu1 - hu0) + 2 * min(bw * 0.6, (hu1 - hu0) * 0.25)
                nboards = max(2, int((hv1 - hv0) / (bw * 1.6)))
                for j in range(nboards):
                    cvj = hv0 + (hv1 - hv0) * (j + 0.5) / nboards
                    new_parts.append(board((hu0 + hu1) / 2 + rng.uniform(-1, 1) * bw * 0.1, cvj, length, bw,
                                           rng.uniform(-0.08, 0.08), axes, d0, bt))
                if rng.random() < 0.5:                       # a brace across
                    ang = math.atan2(hv1 - hv0, hu1 - hu0) * (1 if rng.random() < 0.5 else -1)
                    new_parts.append(board((hu0 + hu1) / 2, (hv0 + hv1) / 2, math.hypot(hu1 - hu0, hv1 - hv0) * 0.95,
                                           bw * 0.8, ang, axes, d0 + bt, bt))
            if new_parts:
                self.notes.append("%s: %d window%s boarded up" % (ob.name, len(pick), "" if len(pick) == 1 else "s"))
        if changed:
            set_mesh(ob, P, polys)
            ob["ai_changed"] = 1
        # cracks, fallen render and chipped corners - cut in
        self.cut_wall(ob, axes, d0, (u0, u1, v0, v1), thick, holes, rng)
        if new_parts:                                    # the boards go on last, so nothing cuts them
            P, polys = mesh_data(ob.data)
            mats = list(mesh_mats(ob.data))
            allP, allF = [P], [list(f) for f in polys]
            off = len(P)
            for bp, bf in new_parts:
                allP.append(bp)
                allF += [[i + off for i in f] for f in bf]
                mats += [1] * len(bf)
                off += len(bp)
            if len(ob.data.materials) < 2:
                ob.data.materials.append(material("Age It - boards", ROLE_COLOUR["timber"]))
            set_mesh(ob, np.vstack(allP), allF, mats)
            ob["ai_changed"] = 1

    def cut_wall(self, ob, axes, d0, ext, thick, holes, rng):
        u, v, n = axes
        u0, u1, v0, v1 = ext
        W, H = u1 - u0, v1 - v0
        if W <= 0 or H <= 0:
            return
        cutters = []
        cw, cd, cl = self.mm("crack_w", 25), self.mm("crack_depth", 30), self.mm("crack_len", 900)
        ncr = int(self.o.get("cracks", 0))
        cd = min(cd, thick * 0.6)
        starts = []
        for h in holes:                                   # cracks run from the corners of openings
            hu0, hu1, hv0, hv1 = h[:, 0].min(), h[:, 0].max(), h[:, 1].min(), h[:, 1].max()
            starts += [((hu0, hv1), (-0.5, 1.0)), ((hu1, hv1), (0.5, 1.0)),
                       ((hu0, hv0), (-0.4, -1.0)), ((hu1, hv0), (0.4, -1.0))]
        rng.shuffle(starts)
        for i in range(ncr):
            if i < len(starts) and rng.random() < 0.75:
                s, d = starts[i]
            else:                                         # from the top or the bottom of the wall
                if rng.random() < 0.5:
                    s, d = (rng.uniform(u0 + W * 0.1, u1 - W * 0.1), v1), (rng.uniform(-0.5, 0.5), -1.0)
                else:
                    s, d = (rng.uniform(u0 + W * 0.1, u1 - W * 0.1), v0), (rng.uniform(-0.5, 0.5), 1.0)
            line = crack_line(s, d, cl * rng.uniform(0.6, 1.3), max(cw * 4, cl / 12), rng)
            line[:, 0] = np.clip(line[:, 0], u0 - cw, u1 + cw)
            line[:, 1] = np.clip(line[:, 1], v0 - cw, v1 + cw)
            cutters.append(prism(jagged_ribbon(line, cw, rng), axes, d0 + cw * 2, d0 - cd))
        npt = int(self.o.get("patches", 0))
        ps, pd = self.mm("patch_size", 500), min(self.mm("patch_depth", 15), thick * 0.4)
        for i in range(npt):
            for _try in range(20):
                cx = rng.uniform(u0 + ps * 0.3, u1 - ps * 0.3)
                cy = v0 + H * (rng.random() ** 1.6)       # more low down, where the damp gets in
                if not any(h[:, 0].min() - ps * 0.4 < cx < h[:, 0].max() + ps * 0.4 and
                           h[:, 1].min() - ps * 0.4 < cy < h[:, 1].max() + ps * 0.4 for h in holes):
                    break
            cutters.append(prism(blob(cx, cy, ps / 2 * rng.uniform(0.6, 1.2), rng, 14, 0.4), axes, d0 + pd, d0 - pd))
        nch = int(self.o.get("chips", 0))
        cs = self.mm("chip_size", 120)
        for i in range(nch):
            side = rng.random()
            if side < 0.4:
                cx, cy = u0, rng.uniform(v0, v1)
            elif side < 0.8:
                cx, cy = u1, rng.uniform(v0, v1)
            else:
                cx, cy = rng.uniform(u0, u1), v1
            r = cs * rng.uniform(0.5, 1.0)
            # 2.2: bricks knocked off the edge or corner - square along the courses, a half or whole brick
            # in, one to three courses - not a pointed wedge
            crs, brk = self.mm("course", 75), self.mm("rubble_size", 215)
            hb = max(brk * 0.5, 1e-9)
            nrow = int(rng.integers(1, 4))
            y0 = math.floor(cy / crs) * crs
            rows = []
            for k in range(nrow):
                w = hb * int(rng.integers(1, 3))
                rows.append((w, y0 + k * crs, y0 + (k + 1) * crs))
            if side < 0.4:                                # the left end: in from u0
                pts = [(u0 - brk, rows[0][1])] + [q for w, a, b in rows for q in ((u0 + w, a), (u0 + w, b))] + \
                      [(u0 - brk, rows[-1][2])]
            elif side < 0.8:                              # the right end: in from u1
                pts = [(u1 + brk, rows[0][1]), (u1 + brk, rows[-1][2])] + \
                      [q for w, a, b in reversed(rows) for q in ((u1 - w, b), (u1 - w, a))]
            else:                                         # the top: down from v1, a few half bricks wide
                x0 = math.floor(cx / hb) * hb
                ws = [hb * int(rng.integers(1, 4)) for _ in range(nrow)]
                pts = [(x0, v1 + crs)]
                for k, w in enumerate(ws):
                    pts.append((x0, v1 - (k + 1) * crs) if k == 0 else (x0, v1 - (k + 1) * crs))
                pts = [(x0, v1 + crs), (x0, v1 - crs * nrow), (x0 + max(ws), v1 - crs * nrow),
                       (x0 + max(ws), v1 + crs)]
            deep = min(brk * (0.5 if rng.random() < 0.6 else 1.0), thick * 0.5)
            cutters.append(prism(pts, axes, d0 + brk, d0 - deep))
        if not cutters:
            return
        done = boolean_cut(ob, cutters)
        if done:
            ob["ai_changed"] = 1
            bits = []
            if ncr:
                bits.append("%d cracks" % ncr)
            if npt:
                bits.append("%d bare patches" % npt)
            if nch:
                bits.append("%d chips" % nch)
            self.notes.append("%s: %s" % (ob.name, ", ".join(bits)))
        else:
            self.notes.append("%s: couldn't cut the cracks in (the wall isn't a closed solid)" % ob.name)

    # -------- bricks on anything (an arch barrel): some fall out, in patches
    def loose_bricks(self, ob):
        P, polys = mesh_data(ob.data)
        if not polys:
            return
        lab, nis = islands(len(P), polys)
        if nis < 9:
            return
        sizes = np.bincount(lab, minlength=nis)
        body = int(np.argmax(sizes))
        cen = np.zeros((nis, 3)); cnt = np.zeros(nis)
        np.add.at(cen, lab, P); np.add.at(cnt, lab, 1)
        cen /= np.maximum(cnt, 1)[:, None]
        patch = max(self.mm("bricks_patch", 700), 1e-9)
        noise = value_noise(cen[:, 0] / patch + cen[:, 2] / patch * 0.6, cen[:, 1] / patch, self.seed + 23)
        rng = np.random.default_rng(self.seed + _h(ob.name) % 1000)
        score = noise * 0.7 + rng.random(nis) * 0.3
        score[body] = -1
        k = int(round((nis - 1) * self.pc("bricks_missing")))
        if not k:
            return
        gone = np.zeros(nis, bool)
        gone[np.argsort(-score)[:k]] = True
        flab = np.array([lab[f[0]] for f in polys])
        keep = [f for f, l in zip(polys, flab) if not gone[l]]
        P2, k2 = drop_unused(P, keep)
        set_mesh(ob, P2, k2)
        ob["ai_changed"] = 1
        self.notes.append("%s: %d bricks out" % (ob.name, k))

    # -------- ruin: collapses, broken tops, holes right through
    def ruin_cutters(self, obs):
        """Cutters that go right through: the collapses drawn in IngeTrazo, random ones, the broken tops
        of the walls and holes through them. [(points, faces, why)] and the collapse places (for rubble)."""
        rng = np.random.default_rng(self.seed + 61)
        cuts, spots = [], []
        decks = [ob for ob in obs if ob["ai_role"] not in ("roof", "tiles", "ridge", "flashing", "wall") and
                 any(w in ob.name.lower() for w in ("deck", "road", "floor", "slab", "path", "track", "carriageway"))]
        self._decks = set(ob.name for ob in decks)
        thru = self.pc("deck_through")
        for i, z in enumerate(self.job.get("zones") or []):
            if z.get("loop"):
                # a shape drawn on the model in IngeTrazo: cut in along it, its edge made ragged
                L = np.asarray(z["loop"], float)
                nin = unit(z.get("n") or (0, 1, 0))
                axes = wall_axes(-nin)
                u, v, nout = axes
                c = L.mean(0)
                d_face = float(c @ nout)
                pts2 = np.stack([L @ u, L @ v], 1)
                if abs(nout[2]) > 0.6 and decks:
                    if nout[2] < 0:                     # the face's normal came out pointing down: turn it up
                        axes = wall_axes(nin)
                        u, v, nout = axes
                        d_face = float(c @ nout)
                        pts2 = np.stack([L @ u, L @ v], 1)
                    # 3.6: drawn on top of a deck or road: a shell hole there, not a brick-stepped hole
                    r = float(np.linalg.norm(pts2 - pts2.mean(0), axis=1).max())
                    near = [ob for ob in decks if len(mesh_data(ob.data)[0])]
                    th = 1.0
                    for ob in near:
                        Pq = mesh_data(ob.data)[0]
                        lo_, hi_ = Pq.min(0), Pq.max(0)
                        if (c[:2] >= lo_[:2] - r).all() and (c[:2] <= hi_[:2] + r).all():
                            th = float(np.ptp(Pq[:, 2])) or 1.0
                            break
                    if rng.random() < thru:
                        Pc, Fc = prism(pts2, axes, d_face + th * 0.5 + r * 0.1, d_face - th * 3.0 - r)
                        cuts.append((Pc, Fc, "deck"))
                        spots.append((c - nout * th * 0.5, r * 0.8))
                    else:
                        Pc, Fc = crater(pts2, axes, d_face + r * 0.02, min(r * 0.45, th * 0.8), rng, 10)
                        cuts.append((Pc, Fc, "deck"))
                    continue
                step = max(self.mm("rubble_size", 215) * 0.6, 1e-9)
                rough = []
                m = len(pts2)
                cc = pts2.mean(0)
                for j in range(m):
                    a, b = pts2[j], pts2[(j + 1) % m]
                    k = max(1, int(np.linalg.norm(b - a) / step))
                    for t in range(k):
                        q = a + (b - a) * (t / k)
                        out = unit(q - cc) if np.linalg.norm(q - cc) > 1e-12 else np.zeros(2)
                        rough.append(q + out * step * self.rng.uniform(-0.6, 0.6))
                depth = float(z.get("depth") or self.mm("collapse_depth", 1000))
                for P, F in brick_hole(pts2, axes, d_face, d_face - depth, depth, rng, self.mm("course", 75),
                                       self.mm("rubble_size", 215)):
                    cuts.append((P, F, "collapse"))
                r = float(np.linalg.norm(pts2 - cc, axis=1).max())
                spots.append((c + nout * r * 0.6, r))          # the heap falls out in front of it
                continue
            c, r = np.asarray(z["c"], float), float(z["r"])
            P, F = rough_ball(c, r, self.rng)
            cuts.append((P, F, "collapse"))
            spots.append((c, r))
        walls = [ob for ob in obs if ob["ai_role"] == "wall"]
        nrand = int(self.o.get("collapses", 0))
        csize = self.mm("collapse_size", 1500)
        if walls and nrand and csize > 0:
            for i in range(nrand):
                ob = walls[int(rng.integers(len(walls)))]
                P, _f = mesh_data(ob.data)
                u, v, n = wall_axes(ob.get("ai_normal", (0, -1, 0)))
                U, V = P @ u, P @ v
                d0 = float(np.asarray(ob.get("ai_point", (0, 0, 0)), float) @ n)
                if rng.random() < 0.5:                        # at an end, high up
                    cu = U.min() if rng.random() < 0.5 else U.max()
                    cv = V.max() - rng.uniform(0, 0.4) * np.ptp(V)
                else:                                         # in from the top
                    cu = rng.uniform(U.min(), U.max())
                    cv = V.max()
                r = csize * rng.uniform(0.6, 1.2) / 2.0
                c = u * cu + v * cv + n * d0
                D_ = P @ n
                ang = np.linspace(0, 2 * math.pi, 24, endpoint=False)
                ring = np.stack([cu + r * np.cos(ang) * rng.uniform(0.8, 1.2, 24),
                                 cv + r * 0.85 * np.sin(ang) * rng.uniform(0.8, 1.2, 24)], 1)
                for Pc, Fc in brick_hole(ring, (u, v, n), D_.max(), D_.min(), 0, rng, self.mm("course", 75),
                                         self.mm("rubble_size", 215), through=True):
                    cuts.append((Pc, Fc, "collapse"))
                spots.append((c, r))
        # 3.5: shell holes blown down into the decks and roads
        nd = int(self.o.get("deck_holes", 0))
        dsz = self.mm("deck_hole_size", 2500)
        tops = []                                   # (object, upward faces' corners, their areas)
        for ob in decks:
            P, polys = mesh_data(ob.data)
            if not len(P) or not polys:
                continue
            fa = []
            for f in polys:
                q = P[f]
                nrm = np.cross(q[1] - q[0], q[2] - q[0])
                for k in range(3, len(f)):
                    nrm = nrm + np.cross(q[k - 1] - q[0], q[k] - q[0])
                a = float(np.linalg.norm(nrm)) / 2.0
                if a > 0 and nrm[2] / (2 * a) > 0.6:
                    fa.append((q, a))
            if fa:
                tops.append((ob, fa, float(np.ptp(P[:, 2])) or 1.0))
        if nd and dsz > 0 and tops:
            tot = sum(a for _o, fa, _t in tops for _q, a in fa)
            for i in range(nd):
                # a spot on top, more likely on the bigger faces
                pick = rng.uniform(0, tot)
                for ob, fa, th in tops:
                    hit_ = None
                    for q, a in fa:
                        pick -= a
                        if pick <= 0:
                            hit_ = q
                            break
                    if hit_ is not None:
                        break
                if hit_ is None:
                    ob, fa, th = tops[-1]
                    hit_ = fa[-1][0]
                w_ = rng.dirichlet(np.ones(len(hit_)))
                c = (hit_ * w_[:, None]).sum(0)
                nrm = unit(np.cross(hit_[1] - hit_[0], hit_[2] - hit_[0]))
                axes = wall_axes(nrm)
                u, v, n = axes
                r = dsz * rng.uniform(0.6, 1.2) / 2.0
                m = 40
                ang = np.linspace(0, 2 * math.pi, m, endpoint=False)
                lump = sum(rng.uniform(0.3, 1.0) / k * np.sin(k * ang + rng.uniform(0, 2 * math.pi))
                           for k in range(2, 7))
                rad = r * (1.0 + 0.18 * lump + rng.uniform(-0.08, 0.08, m))
                spl = rng.random(m) < 0.12
                rad[spl] += r * rng.uniform(0.1, 0.3, spl.sum())       # splinters out of the edge
                cu, cv = float(c @ u), float(c @ v)
                ring = np.stack([cu + rad * np.cos(ang), cv + rad * np.sin(ang)], 1)
                d_top = float(c @ n) + th * 0.02 + 1e-6
                if rng.random() < thru:
                    Pc, Fc = prism(ring, axes, d_top + th * 0.5, d_top - th * 3.0 - r)
                    cuts.append((Pc, Fc, "deck"))
                    spots.append((c - n * th * 0.5, r * 0.8))           # rubble falls below
                else:
                    Pc, Fc = crater(ring, axes, d_top, min(r * 0.45, th * 0.8), rng, 10)
                    cuts.append((Pc, Fc, "deck"))
            self.notes.append("%d shell hole%s in the deck" % (nd, "" if nd == 1 else "s"))
        # 3.8: potholes worn into the top of the decks and roads
        npot = min(200, int(self.o.get("potholes", 0)))
        psz = self.mm("pothole_size", 600)
        pdep = self.mm("pothole_depth", 100)
        if npot and psz > 0 and pdep > 0 and tops:
            tot = sum(a for _o, fa, _t in tops for _q, a in fa)
            for i in range(npot):
                pick = rng.uniform(0, tot)
                hit_, th = None, 1.0
                for ob, fa, th_ in tops:
                    for q, a in fa:
                        pick -= a
                        if pick <= 0:
                            hit_, th = q, th_
                            break
                    if hit_ is not None:
                        break
                if hit_ is None:
                    hit_, th = tops[-1][1][-1][0], tops[-1][2]
                w_ = rng.dirichlet(np.ones(len(hit_)))
                c = (hit_ * w_[:, None]).sum(0)
                axes = wall_axes(unit(np.cross(hit_[1] - hit_[0], hit_[2] - hit_[0])))
                u, v, n = axes
                r = psz * rng.uniform(0.5, 1.2) / 2.0
                m = 24
                ang = np.linspace(0, 2 * math.pi, m, endpoint=False)
                lump = sum(rng.uniform(0.3, 1.0) / k * np.sin(k * ang + rng.uniform(0, 2 * math.pi))
                           for k in range(2, 5))
                rad = r * (1.0 + 0.3 * lump + rng.uniform(-0.06, 0.06, m))
                sq = rng.uniform(0.6, 1.0)
                ring = np.stack([float(c @ u) + rad * np.cos(ang), float(c @ v) + rad * sq * np.sin(ang)], 1)
                d_top = float(c @ n) + r * 0.02 + 1e-6
                Pc, Fc = crater(ring, axes, d_top, min(pdep * rng.uniform(0.6, 1.2), th * 0.6), rng, 6)
                cuts.append((Pc, Fc, "deck"))
            self.notes.append("%d pothole%s" % (npot, "" if npot == 1 else "s"))
        # the roof fallen in: holes through it, or all of it gone (and the chimneys with it)
        rg = self.pc("roof_gone")
        roofs = [ob for ob in obs if ob["ai_role"] in ("roof", "tiles", "ridge", "flashing")]
        if rg >= 0.99:
            for ob in [o for o in obs if o["ai_role"] in ("roof", "tiles", "ridge", "flashing", "chimney", "pot",
                                                         "gutter")]:
                set_mesh(ob, np.zeros((0, 3)), [])
                ob["ai_changed"] = 1
            self.notes.append("the roof has gone")
        elif rg > 0 and roofs:
            RP = np.vstack([mesh_data(o.data)[0] for o in roofs])
            span = float(np.ptp(RP[:, :2], axis=0).min()) or 1.0
            for i in range(max(1, int(round(rg * 8)))):
                c = RP[int(rng.integers(len(RP)))]
                r = span * rng.uniform(0.15, 0.3) * (0.6 + rg)
                Pc, Fc = rough_ball(c, r, self.rng)
                cuts.append((Pc, Fc, "roof"))
                spots.append((np.array([c[0], c[1], c[2]]), r * 0.7))
        rd = self.mm("ruin_depth", 0)
        nh = int(self.o.get("holes_through", 0))
        hs = self.mm("through_size", 900)
        covers = [ob for ob in obs if ob["ai_role"] in ("wall", "barrel") or
                  any(w in ob.name.lower() for w in ("deck", "floor", "slab", "roof"))]
        cover_boxes = []
        for ob in covers:
            Pq = mesh_data(ob.data)[0]
            if len(Pq):
                cover_boxes.append((ob, Pq.min(0), Pq.max(0)))
        for ob in walls:
            P, _f = mesh_data(ob.data)
            if not len(P):
                continue
            axes = wall_axes(ob.get("ai_normal", (0, -1, 0)))
            u, v, n = axes
            d0 = float(np.asarray(ob.get("ai_point", (0, 0, 0)), float) @ n)
            U, V, D = P @ u, P @ v, P @ n
            u0, u1, v0, v1 = U.min(), U.max(), V.min(), V.max()
            th = max(np.ptp(D), 1e-6)
            top_, bot_ = d0 + th * 2 + 0.01 * max(np.ptp(U), 1e-6), d0 - th * 3 - 0.01 * max(np.ptp(U), 1e-6)
            # something sits on top of this wall (the deck on a pier side, a parapet on a face wall):
            # its top stays - only walls with nothing on them are broken down from the top
            nb = 12
            bins = np.clip(((U - u0) / max(u1 - u0, 1e-9) * nb).astype(int), 0, nb - 1)
            covered = 0
            tops = 0
            for b_ in range(nb):
                sel_ = bins == b_
                if not sel_.any():
                    continue
                tops += 1
                q = P[sel_][np.argmax(V[sel_])] + v * th * 0.5      # just above the top edge here
                for oc, clo, chi in cover_boxes:
                    if oc is not ob and (q >= clo - th * 0.3).all() and (q <= chi + th * 0.3).all():
                        covered += 1
                        break
            sat_on = tops > 0 and covered >= tops * 0.5
            if rd > 0 and v1 - v0 > rd * 0.3 and not sat_on:
                # the top broken away: a jagged line in from the top, deepest in a few places
                m = max(8, int((u1 - u0) / max(rd * 0.25, 1e-9)))
                xs = np.linspace(u0 - rd * 0.1, u1 + rd * 0.1, m)
                low = value_noise(xs / max(rd * 2.5, 1e-9), np.full(m, 3.7), self.seed + 71)
                jag = rng.uniform(0, 1, m) * 0.25
                depth = np.clip(rd * (low * 1.2 - 0.1 + jag), 0, (v1 - v0) * 0.8)
                ys = v1 - depth
                if (depth > rd * 0.05).any():
                    # 2.1: stepped along the courses, a brick or half at a time - not a saw edge
                    crs, hb = max(self.mm("course", 75), 1e-9), max(self.mm("rubble_size", 215) * 0.5, 1e-9)
                    xs2 = np.arange(u0 - hb, u1 + hb * 2, hb)
                    ys2 = np.interp(xs2, xs, ys)
                    ys2 = v1 - np.round((v1 - ys2) / crs) * crs
                    ys2 = np.minimum(ys2 + 0.0, v1)
                    stair = []
                    for a_, b_, y_ in zip(xs2[:-1], xs2[1:], ys2[:-1]):
                        y_ = min(y_, v1 - crs * 0.0)
                        stair += [(a_, y_), (b_, y_)]
                    stair = [q for q in stair]
                    poly = [(u0 - rd, v1 + rd)] + stair + [(u1 + rd, v1 + rd)]
                    Pc, Fc = prism(poly, axes, top_, bot_)
                    cuts.append((Pc, Fc, "top"))
            for i in range(nh):
                if hs <= 0 or u1 - u0 < hs or v1 - v0 < hs:
                    break
                cx = rng.uniform(u0 + hs * 0.6, u1 - hs * 0.6)
                cy = rng.uniform(v0 + (v1 - v0) * 0.25, v1 - hs * 0.6)
                # 2.1: bricks knocked out - square steps along the courses, wider at each face
                rr_ = hs / 2 * rng.uniform(0.8, 1.2)
                ang = np.linspace(0, 2 * math.pi, 24, endpoint=False)
                ring = np.stack([cx + rr_ * np.cos(ang) * rng.uniform(0.85, 1.15, 24),
                                 cy + rr_ * np.sin(ang) * rng.uniform(0.85, 1.15, 24)], 1)
                for Pc, Fc in brick_hole(ring, axes, D.max(), D.min(), 0, rng, self.mm("course", 75),
                                         self.mm("rubble_size", 215), through=True):
                    cuts.append((Pc, Fc, "hole"))
                spots.append((u * cx + v * cy + n * d0, hs * 0.5))
        return cuts, spots

    def ruin(self, obs):
        cuts, spots = self.ruin_cutters(obs)
        if not cuts:
            return []
        boxes = [_bbox(c[0]) for c in cuts]
        hit = 0
        for ob in obs:
            P, polys = mesh_data(ob.data)
            if not len(P):
                continue
            bb = _bbox(P)
            mine = [(c[0], c[1]) for c, b in zip(cuts, boxes) if _overlap(bb, b) and
                    (c[2] != "deck" or ob.name in self._decks)]      # shell holes only cut the deck
            if not mine:
                continue
            if boolean_cut(ob, mine):
                ob["ai_changed"] = 1
                hit += 1
                self.drop_crumbs(ob)
                if ob["ai_role"] == "wall":
                    try:
                        self.drop_unbacked(ob)
                    except Exception as e:
                        say("%s: loose bricks: %s" % (ob.name, e))
        self.notes.append("ruin: %d cuts right through, %d parts cut" % (len(cuts), hit))
        try:
            self.drop_floating(obs)
        except Exception as e:
            say("floating bits:", e)
        try:
            self.drop_hanging_copings(obs)
        except Exception as e:
            say("copings:", e)
        return spots

    def drop_timbers(self, obs):
        """4.5: the rafters and battens showing through the roof holes stay only where something still holds them
        up - a rafter's foot resting on the walls or the roof, its top on the roof, a wall (gable) or the rafter
        coming up the other side; battens lying on rafters that stayed. Where it has all come down (a collapse,
        or the whole roof gone on a Blitzed ruin) they come down too, instead of being left floating in the air."""
        tim = [o for o in bpy.context.scene.objects if o.name.startswith("Roof timbers") and len(o.data.polygons)]
        if not tim:
            return
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector

        def tree_of(objs):
            TP, TF, off = [], [], 0
            for ob in objs:
                Pq, Fq = mesh_data(ob.data)
                if not len(Pq):
                    continue
                TP.append(Pq)
                TF.extend([tuple(int(x) + off for x in f) for f in Fq])
                off += len(Pq)
            return BVHTree.FromPolygons([tuple(q) for q in np.vstack(TP)], TF) if TF else None
        solid = tree_of([ob for ob in obs if len(ob.data.polygons) and not ob.get("ai_rubble") and
                         ob["ai_role"] not in ("tiles", "ridge", "glass")])
        tol = (self.mm("rafter_d", 100) + self.mm("batten_d", 25)) * 1.5 + self.mm("batten_w", 50)

        def near(tree, pts, reach=None):
            if tree is None:
                return False
            for q in pts[:: max(1, len(pts) // 24)]:
                hit = tree.find_nearest(Vector(q))
                if hit[0] is not None and hit[3] <= (reach or tol):
                    return True
            return False
        # a rafter's foot sits on the wall plate under the roof boards, a little way in from the eaves
        foot_reach = tol + self.mm("rafter_spacing", 450) * 0.75
        # every piece: its points, which way it runs, its two ends (lower first)
        pieces = []
        for ob in tim:
            P, polys = mesh_data(ob.data)
            lab, n = islands(len(P), polys)
            for k in range(n):
                Q = P[lab == k]
                c = Q.mean(0)
                X = Q - c
                ax = np.linalg.eigh(X.T @ X)[1][:, -1]
                t = X @ ax
                span = max(t.max() - t.min(), 1e-9)
                e0, e1 = Q[t <= t.min() + span * 0.25], Q[t >= t.max() - span * 0.25]
                if e0[:, 2].mean() > e1[:, 2].mean():
                    e0, e1 = e1, e0
                slope = abs(ax[2]) > 0.15                      # a rafter runs up the roof, a batten across it
                pieces.append(dict(ob=ob, k=k, Q=Q, e0=e0, e1=e1, rafter=slope, keep=False))
        # (the rafters coming up the other side of the ridge are in another timbers object)
        rafters = [pc for pc in pieces if pc["rafter"]]
        ridge_t = tree_of([ob for ob in obs if len(ob.data.polygons) and ob["ai_role"] == "ridge"])
        for pc in rafters:
            pc["foot"] = near(solid, pc["e0"], foot_reach)
            pc["head"] = near(solid, pc["e1"]) or near(ridge_t, pc["e1"], tol * 2)
        stub = self.mm("rafter_spacing", 450) * 4
        for pc in rafters:
            Q = pc["Q"]
            ln = float(np.linalg.norm(Q.max(0) - Q.min(0)))
            # held at both ends, or a short broken end still nailed to the wall plate
            if pc["foot"] and (pc["head"] or ln <= stub):
                pc["keep"] = True
        for pc in rafters:
            if pc["keep"] or not pc["foot"]:
                continue
            # leaning on one coming up the other side, at the ridge
            others = [o for o in rafters if o["ob"] is not pc["ob"] and o["foot"]]
            if not others:
                continue
            E = np.vstack([o["e1"] for o in others])
            for q in pc["e1"][:: max(1, len(pc["e1"]) // 12)]:
                if (((E - q) ** 2).sum(1)).min() <= (tol * 4) ** 2:
                    pc["keep"] = True
                    break
        roofonly = tree_of([ob for ob in obs if len(ob.data.polygons) and (ob["ai_role"] == "roof" or
                            (ob["ai_role"] == "other" and "roof" in ob.name.lower()))])
        for _pass in range(2):
            kept = [pc for pc in rafters if pc["keep"]]
            ktree = None
            if kept:
                KP, KF, off = [], [], 0
                for pc in kept:
                    Pq, Fq = mesh_data(pc["ob"].data)
                    lab, _n = islands(len(Pq), Fq)
                    m = lab == pc["k"]
                    idx = np.full(len(Pq), -1)
                    idx[m] = np.arange(m.sum()) + off
                    KP.append(Pq[m])
                    KF.extend([tuple(int(idx[x]) for x in f) for f in Fq if m[f[0]]])
                    off += int(m.sum())
                ktree = BVHTree.FromPolygons([tuple(q) for q in np.vstack(KP)], KF)
            for pc in pieces:
                if pc["rafter"]:
                    continue
                on = 0
                if ktree is not None:
                    # lying on at least two rafters that stayed
                    hits = set()
                    for q in pc["Q"][:: max(1, len(pc["Q"]) // 40)]:
                        hit = ktree.find_nearest(Vector(q))
                        if hit[0] is not None and hit[3] <= tol:
                            hits.add(round(float(np.dot(np.array(hit[0]), np.array([1.0, 0.7, 0.3]))) / max(tol, 1e-9)))
                    on = len(hits)
                pc["keep"] = on >= 2 or (near(solid, pc["e0"]) and near(solid, pc["e1"]))
                if pc["keep"]:
                    # trimmed back to what holds it - no batten ends sticking out into the air past the last rafter
                    Q = pc["Q"]
                    c = Q.mean(0)
                    ax = np.linalg.eigh((Q - c).T @ (Q - c))[1][:, -1]
                    t = (Q - c) @ ax
                    held_t = []
                    for q, tq in zip(Q, t):
                        for tr in (ktree, solid):
                            if tr is None:
                                continue
                            hit = tr.find_nearest(Vector(q))
                            if hit[0] is not None and hit[3] <= tol:
                                held_t.append(tq)
                                break
                    if held_t:
                        # only the longest run with something under it every rafter or two - a batten can't
                        # bridge a wide gap where the rafters have gone
                        ht = np.sort(np.array(held_t))
                        brk = np.flatnonzero(np.diff(ht) > self.mm("rafter_spacing", 450) * 1.6)
                        runs = np.split(ht, brk + 1)
                        best = max(runs, key=lambda r: (r[-1] - r[0], len(r)))
                        over = self.mm("rafter_w", 50) * 1.5
                        if best[-1] - best[0] < self.mm("rafter_spacing", 450) * 0.9:
                            pc["keep"] = False          # not even from one rafter to the next
                        else:
                            pc["clip"] = (c, ax, best[0] - over, best[-1] + over)
            if _pass:
                break
            # a rafter standing on its own - no roof boards along it and hardly a batten on it - comes down too
            bat = [pc for pc in pieces if not pc["rafter"] and pc["keep"]]
            changed = False
            for pc in rafters:
                if not pc["keep"]:
                    continue
                Q = pc["Q"][:: max(1, len(pc["Q"]) // 30)]
                on_roof = 0
                if roofonly is not None:
                    for q in Q:
                        hit = roofonly.find_nearest(Vector(q))
                        if hit[0] is not None and hit[3] <= tol:
                            on_roof += 1
                if on_roof >= len(Q) * 0.3:
                    continue
                lo_, hi_ = pc["Q"].min(0) - tol, pc["Q"].max(0) + tol
                n_b = 0
                for b_ in bat:
                    Bq = b_["Q"]
                    inb = ((Bq >= lo_) & (Bq <= hi_)).all(1)
                    if inb.any():
                        n_b += 1
                if n_b < 2:
                    pc["keep"] = False
                    changed = True
            if not changed:
                break
        gone_n = 0
        for ob in tim:
            mine = [pc for pc in pieces if pc["ob"] is ob]
            keep = np.array([pc["keep"] for pc in sorted(mine, key=lambda d: d["k"])], bool)
            clips = [pc for pc in mine if pc["keep"] and pc.get("clip")]
            if clips:
                P, polys = mesh_data(ob.data)
                lab, _n = islands(len(P), polys)
                for pc in clips:
                    c, ax, t0, t1 = pc["clip"]
                    m = lab == pc["k"]
                    t = (P[m] - c) @ ax
                    tc = np.clip(t, t0, t1)
                    P[m] = P[m] + ax[None, :] * (tc - t)[:, None]
                set_mesh(ob, P, polys)
            if keep.all():
                continue
            gone_n += int((~keep).sum())
            if not keep.any():
                me = ob.data
                bpy.data.objects.remove(ob, do_unlink=True)
                if me.users == 0:
                    bpy.data.meshes.remove(me)
                continue
            P, polys = mesh_data(ob.data)
            lab, _n = islands(len(P), polys)
            kp = [f for f in polys if keep[lab[f[0]]]]
            P2, k2 = drop_unused(P, kp)
            set_mesh(ob, P2, k2)
        if gone_n:
            self.notes.append("%d roof timber%s came down with the roof" % (gone_n, "" if gone_n == 1 else "s"))

    def drop_loose_slates(self, obs):
        """4.6: slates (and ridge tiles) left with nothing under them - the roof cut away from under them by a
        collapse or a shell, and no batten there to hang on - come down instead of hanging in the air."""
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector
        under = [ob for ob in obs if len(ob.data.polygons) and not ob.get("ai_rubble") and
                 ob["ai_role"] not in ("tiles", "ridge", "glass")]
        under += [o for o in bpy.context.scene.objects if o.name.startswith("Roof timbers") and len(o.data.polygons)]
        TP, TF, off = [], [], 0
        for ob in under:
            Pq, Fq = mesh_data(ob.data)
            TP.append(Pq)
            TF.extend([tuple(int(x) + off for x in f) for f in Fq])
            off += len(Pq)
        tree = BVHTree.FromPolygons([tuple(q) for q in np.vstack(TP)], TF) if TF else None
        tol = self.mm("batten_d", 25) + self.mm("touch", 40)
        gone_n = 0
        for ob in obs:
            if ob["ai_role"] not in ("tiles", "ridge") or not len(ob.data.polygons):
                continue
            P, polys = mesh_data(ob.data)
            lab, n = islands(len(P), polys)
            keep = np.zeros(n, bool)
            if tree is not None:
                for k in range(n):
                    Q = P[lab == k]
                    for q in Q[:: max(1, len(Q) // 16)]:
                        hit = tree.find_nearest(Vector(q))
                        if hit[0] is not None and hit[3] <= tol:
                            keep[k] = True
                            break
            if keep.all():
                continue
            gone_n += int((~keep).sum())
            fk = np.array([keep[lab[f[0]]] for f in polys], bool)
            kp = [f for f, y in zip(polys, fk) if y]
            km = mesh_mats(ob.data)[fk]
            P2, k2 = drop_unused(P, kp)
            set_mesh(ob, P2, k2, km)
            ob["ai_changed"] = 1
        if gone_n:
            self.notes.append("%d slate%s with nothing under them came down" % (gone_n, "" if gone_n == 1 else "s"))

    def drop_floating(self, obs):
        """After the ruin: big pieces left hanging in the air (a deck with its walls gone from under it, the
        end of a parapet) come down - they're taken away, with the bricks on them, and go to the rubble.
        A piece stays if it stands on the ground or touches a piece that does."""
        pad = max(self.mm("touch", 40), 1e-9)
        small = self.mm("rubble_size", 215) * 2.5
        ground = float(self.job.get("ground", 0.0))
        pieces = []                     # (object, island labels, label, lo, hi)
        data = {}
        for ob in obs:
            P, polys = mesh_data(ob.data)
            if not len(P) or not polys:
                continue
            lab, n = islands(len(P), polys)
            data[ob.name] = (P, polys, lab)
            lo = np.full((n, 3), np.inf); hi = np.full((n, 3), -np.inf)
            np.minimum.at(lo, lab, P); np.maximum.at(hi, lab, P)
            for i in range(n):
                pieces.append([ob, i, lo[i], hi[i], (hi[i] - lo[i]).max() >= small])
        big = [p for p in pieces if p[4]]
        if not big:
            return
        blo = np.array([p[2] for p in big]); bhi = np.array([p[3] for p in big])
        touch = ((blo[:, None, :] - pad <= bhi[None]) & (bhi[:, None, :] + pad >= blo[None])).all(2)
        held = blo[:, 2] <= ground + pad
        while True:
            more = held | (touch & held[None, :]).any(1)
            if (more == held).all():
                break
            held = more
        held = list(held)
        gone = [p for p, h in zip(big, held) if not h]
        kept = [p for p, h in zip(big, held) if h]
        drop = {}
        for p in gone:
            drop.setdefault(p[0].name, set()).add(p[1])
        smalls = [p for p in pieces if not p[4]]      # the bricks on a piece that came down go with it
        if smalls:
            slo = np.array([p[2] for p in smalls]); shi = np.array([p[3] for p in smalls])

            def touching(group):
                if not group:
                    return np.zeros(len(smalls), bool)
                glo = np.array([g[2] for g in group]) - pad; ghi = np.array([g[3] for g in group]) + pad
                hit = ((slo[:, None, :] <= ghi[None]) & (shi[:, None, :] >= glo[None])).all(2)
                return hit.any(1)
            # a small bit comes down unless it really touches a piece that stays (not just sits inside its
            # box), or a bit that does, or the ground - loose ends left hanging on their own go too
            from mathutils.bvhtree import BVHTree
            from mathutils import Vector
            KP, KF, o_ = [], [], 0
            for p in kept:
                P_, polys_, lab_ = data[p[0].name]
                fs = [f for f in polys_ if lab_[f[0]] == p[1]]
                KP.append(P_); KF += [[int(i) + o_ for i in f] for f in fs]; o_ += len(P_)
            tree = BVHTree.FromPolygons([tuple(q) for q in np.vstack(KP)], KF) if KF else None
            near = np.zeros(len(smalls), bool)
            for si, p in enumerate(smalls):
                if p[2][2] <= ground + pad:
                    near[si] = True
                    continue
                P_, polys_, lab_ = data[p[0].name]
                for q in P_[lab_ == p[1]]:
                    hit = tree.find_nearest(Vector(tuple(q)), pad) if tree is not None else (None,)
                    if hit[0] is not None:
                        near[si] = True
                        break
            for _ in range(4):                                      # bricks resting on bricks that stay
                nlo, nhi = slo[near] - pad, shi[near] + pad
                if not len(nlo):
                    break
                more = near | ((slo[:, None, :] <= nhi[None]) & (shi[:, None, :] >= nlo[None])).all(2).any(1)
                if (more == near).all():
                    break
                near = more
            fall = ~near
            if fall.any():
                self.notes.append("%d loose bits left on their own came down" % int(fall.sum()))
            for p, f_ in zip(smalls, fall):
                if f_:
                    drop.setdefault(p[0].name, set()).add(p[1])
        for ob in obs:
            d = drop.get(ob.name)
            if not d:
                continue
            P, polys, lab = data[ob.name]
            flab = np.array([lab[f[0]] for f in polys])
            mats = mesh_mats(ob.data)
            keep = [f for f, l in zip(polys, flab) if l not in d]
            km = [m for m, l in zip(mats, flab) if l not in d]
            if keep:
                P2, k2 = drop_unused(P, keep)
                set_mesh(ob, P2, k2, km)
            else:
                set_mesh(ob, np.zeros((0, 3)), [])
            ob["ai_changed"] = 1
        if gone:
            self.notes.append("%d piece%s left hanging in the air came down" % (len(gone), "" if len(gone) == 1 else "s"))

    def drop_hanging_copings(self, obs):
        """3.8: a coping stone with more than half of it hanging over nothing (the wall under it broken
        away) comes down. Looks straight down from points spread over each stone for something under it."""
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector
        cops = [ob for ob in obs if ob["ai_role"] == "coping"]
        if not cops:
            return
        SP, SF, o_ = [], [], 0
        for ob in obs:
            if ob["ai_role"] == "coping":
                continue
            P, polys = mesh_data(ob.data)
            if len(P) and polys:
                SP.append(P); SF += [[int(i) + o_ for i in f] for f in polys]; o_ += len(P)
        if not SF:
            return
        tree = BVHTree.FromPolygons([tuple(q) for q in np.vstack(SP)], SF)
        pad = max(self.mm("touch", 40), 1e-9)
        rng = np.random.default_rng(self.seed + 83)
        down = Vector((0.0, 0.0, -1.0))
        gone = 0
        for ob in cops:
            P, polys = mesh_data(ob.data)
            if not len(P) or not polys:
                continue
            lab, n = islands(len(P), polys)
            drop = set()
            for i in range(n):
                Q = P[lab == i]
                if len(Q) < 4:
                    continue
                h = float(np.ptp(Q[:, 2]))
                # a grid of points across the stone's middle (its own long and short ways, 15-85 % across -
                # copings overhang the wall on both sides, so the very edges never have wall under them)
                xy = Q[:, :2]
                c2 = xy.mean(0)
                w_, vec = np.linalg.eigh(np.cov((xy - c2).T) + np.eye(2) * 1e-12)
                a1, a2 = vec[:, 1], vec[:, 0]
                s1, s2 = (xy - c2) @ a1, (xy - c2) @ a2
                pick = []
                for f1 in np.linspace(0.15, 0.85, 5):
                    for f2 in np.linspace(0.25, 0.75, 3):
                        p2 = c2 + a1 * (s1.min() + f1 * np.ptp(s1)) + a2 * (s2.min() + f2 * np.ptp(s2))
                        near_ = Q[np.argsort(((xy - p2) ** 2).sum(1))[:3]]
                        pick.append((p2[0], p2[1], float(near_[:, 2].max())))
                held = 0
                for q in pick:
                    loc, _no, _ix, dist = tree.ray_cast(Vector((q[0], q[1], q[2] + pad * 0.1)), down, h + pad * 3)
                    if loc is not None:
                        held += 1
                if held < len(pick) * 0.5:
                    drop.add(i)
            if drop:
                flab = np.array([lab[f[0]] for f in polys])
                mats = mesh_mats(ob.data)
                keep = [f for f, l in zip(polys, flab) if l not in drop]
                km = [m for m, l in zip(mats, flab) if l not in drop]
                if keep:
                    P2, k2 = drop_unused(P, keep)
                    set_mesh(ob, P2, k2, km)
                else:
                    set_mesh(ob, np.zeros((0, 3)), [])
                ob["ai_changed"] = 1
                gone += len(drop)
        if gone:
            self.notes.append("%d coping stone%s left hanging came down" % (gone, "" if gone == 1 else "s"))

    def drop_unbacked(self, ob):
        """Bricks left on their own after a cut (the wall behind them gone) fall off: a brick stays only if
        there's wall straight behind it."""
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector
        P, polys = mesh_data(ob.data)
        if not polys:
            return
        lab, n = islands(len(P), polys)
        if n < 3:
            return
        u, v, nn = wall_axes(ob.get("ai_normal", (0, -1, 0)))
        D = P @ nn
        thick = max(np.ptp(D), 1e-9)
        dlo = np.full(n, np.inf); dhi = np.full(n, -np.inf)
        np.minimum.at(dlo, lab, D); np.maximum.at(dhi, lab, D)
        deep = (dhi - dlo) > thick * 0.45                 # the wall itself, arch rings: what holds bricks
        if not deep.any():
            return
        flab = np.array([lab[f[0]] for f in polys])
        backs = [list(map(int, f)) for f, l in zip(polys, flab) if deep[l]]
        tree = BVHTree.FromPolygons([tuple(p) for p in P], backs)
        cen = np.zeros((n, 3)); cnt = np.zeros(n)
        np.add.at(cen, lab, P); np.add.at(cnt, lab, 1)
        cen /= np.maximum(cnt, 1)[:, None]
        gone = np.zeros(n, bool)
        d = Vector(tuple(-nn))
        for i in np.flatnonzero(~deep):
            hitp = tree.ray_cast(Vector(tuple(cen[i])), d, thick * 1.5)
            if hitp[0] is None:
                gone[i] = True
        if gone.any():
            keep = [f for f, l in zip(polys, flab) if not gone[l]]
            mats = mesh_mats(ob.data)
            km = [m for m, l in zip(mats, flab) if not gone[l]]
            P2, k2 = drop_unused(P, keep)
            set_mesh(ob, P2, k2, km)
            self.notes.append("%s: %d bricks with nothing behind them fell off" % (ob.name, int(gone.sum())))

    def drop_crumbs(self, ob):
        """Bits a cut has left on their own and tiny (slivers of brick), taken away."""
        P, polys = mesh_data(ob.data)
        if not len(P) or not polys:
            return
        lab, n = islands(len(P), polys)
        if n < 2:
            return
        ext = np.zeros(n)
        for i in range(n):
            q = P[lab == i]
            ext[i] = np.ptp(q, axis=0).max() if len(q) else 0
        tiny = ext < max(self.mm("crumb", 25), ext.max() * 0.002)
        if ob.get("ai_role") not in ("tiles", "ridge", "glass", "timber", "roof", "flashing"):
            # 3.0: paper-thin strips a cut has sliced off the side of a coping or string course - long, but
            # thinner than anything that was built (thin on purpose things - slates, glass - are left)
            thin_lim = self.mm("sliver", 20)
            for i in range(n):
                if tiny[i]:
                    continue
                q = P[lab == i]
                if len(q) < 4:
                    tiny[i] = True
                    continue
                c = q - q.mean(0)
                try:
                    _w, vec = np.linalg.eigh(c.T @ c)
                except Exception:
                    continue
                thick = np.ptp(c @ vec[:, 0])
                if thick < thin_lim and ext[i] < ext.max() * 0.5:
                    tiny[i] = True
        if not tiny.any():
            return
        flab = np.array([lab[f[0]] for f in polys])
        keep = [f for f, l in zip(polys, flab) if not tiny[l]]
        mats = mesh_mats(ob.data)
        km = [m for m, l in zip(mats, flab) if not tiny[l]]
        P2, k2 = drop_unused(P, keep)
        set_mesh(ob, P2, k2, km)

    def rubble(self, spots, ground):
        """Heaps of broken bricks at the foot of each collapse: whole and broken bricks piled up on each
        other (each lands on what's under it), on a low hump of crushed stuff - each heap one piece."""
        per = int(self.o.get("rubble", 0))
        if per <= 0 or not spots:
            return []
        rng = np.random.default_rng(self.seed + 81)
        L = self.mm("rubble_size", 215)
        W_, H_ = L * 0.48, L * 0.3
        made = []
        F6 = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
        for k, (c, r) in enumerate(spots):
            n = max(6, int(per * min(2.5, max(0.3, r / max(self.mm("collapse_size", 1800) / 2, 1e-9)))))
            R = max(r * 1.25, L * 3.0)
            Rb = R * 0.7                                   # the blob of crushed brick they all sit on
            cell = L * 0.35
            g = int(math.ceil(2 * R / cell)) + 3
            hf = np.full((g, g), ground)                   # how high the heap is at each spot so far
            x0, y0 = c[0] - R - cell, c[1] - R - cell
            allP, allF, off = [], [], 0
            for i in range(n):
                # most land in the middle; a few roll out
                rr = Rb * 0.8 * min(1.0, abs(rng.normal(0, 0.55)))   # all on the blob under them
                ang = rng.uniform(0, 2 * math.pi)
                x, y = c[0] + rr * math.cos(ang), c[1] + rr * math.sin(ang)
                piece = rng.random()
                ln = L * (rng.uniform(0.85, 1.0) if piece < 0.45 else rng.uniform(0.3, 0.65))
                sx, sy, sz = ln, W_ * rng.uniform(0.9, 1.0), H_ * rng.uniform(0.9, 1.0)
                yaw = rng.uniform(0, math.pi)
                tilt = rng.uniform(0, 0.6) * (1 if rng.random() < 0.7 else 2.2)
                Rm = rot_about(np.array([0, 0, 1.0]), yaw) @ rot_about(unit(rng.normal(size=3) * [1, 1, 0.2]), tilt)
                corners = np.array([[dx * sx, dy * sy, dz * sz] for dx in (-.5, .5) for dy in (-.5, .5)
                                    for dz in (-.5, .5)]) @ Rm.T
                ix0 = int((x - x0 + corners[:, 0].min()) / cell); ix1 = int((x - x0 + corners[:, 0].max()) / cell)
                iy0 = int((y - y0 + corners[:, 1].min()) / cell); iy1 = int((y - y0 + corners[:, 1].max()) / cell)
                ix0, iy0 = max(0, ix0), max(0, iy0)
                ix1, iy1 = min(g - 1, max(ix0, ix1)), min(g - 1, max(iy0, iy1))
                under = hf[ix0:ix1 + 1, iy0:iy1 + 1]
                # it settles on what's under the middle of it, sinking in a little
                kx0, kx1 = int(round(ix0 + (ix1 - ix0) * 0.25)), int(round(ix1 - (ix1 - ix0) * 0.25))
                ky0, ky1 = int(round(iy0 + (iy1 - iy0) * 0.25)), int(round(iy1 - (iy1 - iy0) * 0.25))
                core = hf[kx0:kx1 + 1, ky0:ky1 + 1]
                z = (core.max() if core.size else ground) - corners[:, 2].min() - sz * 0.3
                # a heap has sides: no higher here than a slope of rubble allows - it pushes in among the rest
                cap = ground + Rb * 0.2 * max(0.0, 1.0 - (rr / Rb) ** 2) + sz * 0.5
                z = min(z, cap - corners[:, 2].min() - sz * 0.5)
                pts = corners + np.array([x, y, z])
                pts[:, 2] = np.maximum(pts[:, 2], ground)
                top = pts[:, 2].max()
                # only the middle of its footprint holds the next one up (a turned brick doesn't fill the
                # corners of its box - bricks were landing on thin air there)
                jx0, jx1 = int(round(ix0 + (ix1 - ix0) * 0.3)), int(round(ix1 - (ix1 - ix0) * 0.3))
                jy0, jy1 = int(round(iy0 + (iy1 - iy0) * 0.3)), int(round(iy1 - (iy1 - iy0) * 0.3))
                mid_ = hf[jx0:jx1 + 1, jy0:jy1 + 1]
                hf[jx0:jx1 + 1, jy0:jy1 + 1] = np.maximum(mid_, top - sz * 0.45)
                allP.append(pts)
                allF += [[j + off for j in f] for f in F6]
                off += 8
            # a low hump of crushed brick and dust under them, so the heap is one piece
            hump = max(float(np.percentile(hf[hf > ground], 25)) - ground - H_, H_ * 0.5) if (hf > ground).any() else H_ * 0.5
            base, bf = rough_ball(np.array([c[0], c[1], ground]), Rb, self.rng, squash=min(0.4, hump / Rb))
            base[:, 2] = np.maximum(base[:, 2], ground)
            allP.append(base)
            allF += [[j + off for j in f] for f in bf]
            name = "Rubble - %d" % (k + 1)
            me = build_mesh(name, np.vstack(allP), allF)
            me.materials.append(material("Age It - rubble", (0.55, 0.32, 0.25)))
            shade_flat(me)
            ob = make_object(name, me)
            ob["ai_rubble"] = 1
            ob["ai_changed"] = 1
            made.append(ob)
        self.notes.append("%d heap%s of rubble" % (len(made), "" if len(made) == 1 else "s"))
        return made

    # -------- windows
    def age_glass(self, ob):
        P, polys = mesh_data(ob.data)
        if not polys:
            return
        lab, n = islands(len(P), polys)
        rng = np.random.default_rng(self.seed + 31 + _h(ob.name) % 100)
        flab = np.array([lab[f[0]] for f in polys])
        gone = rng.random(n) < self.pc("glass_missing")
        broken = (~gone) & (rng.random(n) < self.pc("glass_broken"))
        changed = False
        if gone.any():
            polys = [f for f, l in zip(polys, flab) if not gone[l]]
            P, polys = drop_unused(P, polys)
            lab, n = islands(len(P), polys)
            set_mesh(ob, P, polys)
            changed = True
        nbroke = int(broken.sum())
        if nbroke:
            P, polys = mesh_data(ob.data)
            lab, n = islands(len(P), polys)
            fn, area = face_normals(P, polys)
            flab = np.array([lab[f[0]] for f in polys])
            cutters = []
            for i in rng.permutation(n)[:nbroke]:
                sel = flab == i
                if not sel.any():
                    continue
                nn = unit((fn[sel] * area[sel, None]).sum(0))
                if np.linalg.norm(nn) < 0.5:
                    continue
                axes = wall_axes(nn)
                q = P[lab == i]
                qu, qv = q @ axes[0], q @ axes[1]
                cu, cv = rng.uniform(qu.min(), qu.max()), rng.uniform(qv.min(), qv.max())
                r = min(qu.max() - qu.min(), qv.max() - qv.min()) * rng.uniform(0.25, 0.45)
                star = []
                m = 10
                for j in range(m):
                    a = 2 * math.pi * j / m + rng.uniform(-0.2, 0.2)
                    rr = r * (1.0 if j % 2 == 0 else rng.uniform(0.3, 0.55))
                    star.append((cu + rr * math.cos(a), cv + rr * math.sin(a)))
                dd = float(np.mean(q @ axes[2]))
                cutters.append(prism(star, axes, dd + r, dd - r))
            if cutters and boolean_cut(ob, cutters):
                changed = True
        if changed:
            ob["ai_changed"] = 1
            self.notes.append("%s: %d panes out, %d broken" % (ob.name, int(gone.sum()), nbroke))

    # -------- gutters and downpipes
    def sag_gutter(self, ob):
        g = self.mm("gutter_sag", 0)
        if g <= 0:
            return
        P, polys = mesh_data(ob.data)
        if not len(P):
            return
        xy = P[:, :2] - P[:, :2].mean(0)
        w, vec = np.linalg.eigh(xy.T @ xy)
        ax = np.array([vec[0, 1], vec[1, 1], 0.0])
        s = P @ ax
        if np.ptp(s) < 1e-9:
            return
        densify(ob, np.ptp(s) / 24.0)
        P, polys = mesh_data(ob.data)
        s = P @ ax
        t = (s - s.min()) / np.ptp(s)
        P[:, 2] -= g * np.sin(math.pi * t) * self.rng.uniform(0.6, 1.0)
        set_mesh(ob, P, polys)
        ob["ai_changed"] = 1

    def break_downpipe(self, ob):
        if self.rng.random() >= self.pc("downpipe_broken"):
            return
        P, polys = mesh_data(ob.data)
        if not len(P):
            return
        z0, z1 = P[:, 2].min(), P[:, 2].max()
        cut = z0 + (z1 - z0) * self.rng.uniform(0.25, 0.6)
        keep = [f for f in polys if P[f, 2].min() > cut]
        if len(keep) < len(polys) and keep:
            P2, k2 = drop_unused(P, keep)
            set_mesh(ob, P2, k2)
            ob["ai_changed"] = 1
            self.notes.append("%s: broken off" % ob.name)

    # -------- chimneys
    # -------- copings (2.6): chips off the top edges and ends of the stones, the odd stone gone
    def age_coping(self, ob):
        P, polys = mesh_data(ob.data)
        if len(P) < 4:
            return
        rng = np.random.default_rng(self.seed + 57 + _h(ob.name) % 100)
        c = P.mean(0)
        w, vecs = np.linalg.eigh(np.cov((P - c).T))
        lax = vecs[:, 2]                                   # along the coping
        up = np.array([0.0, 0.0, 1.0]) - lax * lax[2]
        if np.linalg.norm(up) < 1e-6:
            return
        up /= np.linalg.norm(up)
        ac = np.cross(lax, up)                             # across the top
        L, V, N = (P - c) @ lax, (P - c) @ up, (P - c) @ ac
        l0, l1, v0, v1, n0, n1 = L.min(), L.max(), V.min(), V.max(), N.min(), N.max()
        length = l1 - l0
        stone = max(self.mm("coping_stone", 600), 1e-9)
        nst = max(1, int(round(length / stone)))
        st = length / nst
        big = (v1 - v0 + n1 - n0 + st) * 2
        axes = (lax, up, ac)                               # right-handed: lax x up = ac
        cutters = []
        gone = [i for i in range(nst) if rng.random() < self.pc("coping_missing")]
        for i in gone:                                     # a stone gone - a gap right across
            a, b = l0 + i * st + st * 0.02, l0 + (i + 1) * st - st * 0.02
            rect = [(a, v0 + (v1 - v0) * 0.25 - 0.0), (b, v0 + (v1 - v0) * 0.25), (b, v1 + big), (a, v1 + big)]
            pts = [(x + float(c @ lax), y + float(c @ up)) for x, y in rect]
            cutters.append(prism(pts, axes, float(c @ ac) + n1 + big, float(c @ ac) + n0 - big))
        hgt, wid = v1 - v0, n1 - n0
        nch = 0
        for i in range(nst):
            if i in gone or rng.random() >= self.pc("coping_chips"):
                continue
            for _k in range(int(rng.integers(1, 3))):
                nch += 1
                ch = min(hgt * rng.uniform(0.45, 0.9), wid * 0.45)
                at_end = rng.random() < 0.5
                if at_end:                                 # a corner off the end of the stone
                    a = l0 + (i + (0 if rng.random() < 0.5 else 1)) * st - ch * rng.uniform(0.6, 1.2)
                    b = a + ch * rng.uniform(1.2, 2.2)
                else:                                      # a bite out of the top edge
                    a = l0 + i * st + rng.uniform(0.1, 0.7) * st
                    b = a + ch * rng.uniform(1.5, 3.5)
                side = rng.random() < 0.5
                vlo = v1 - ch * rng.uniform(0.6, 1.0)
                mid = a + (b - a) * rng.uniform(0.3, 0.7)          # a step in it, so it's not a neat slot
                vst = vlo + (v1 - vlo) * rng.uniform(0.3, 0.6)
                rect = [(a, vst), (mid, vst), (mid, vlo), (b, vlo), (b, v1 + big), (a, v1 + big)] \
                    if rng.random() < 0.5 else [(a, vlo), (mid, vlo), (mid, vst), (b, vst), (b, v1 + big),
                                                (a, v1 + big)]
                pts = [(x + float(c @ lax), y + float(c @ up)) for x, y in rect]
                base = float(c @ ac)
                if side:
                    cutters.append(prism(pts, axes, base + n1 + big, base + n1 - ch * rng.uniform(0.8, 1.6)))
                else:
                    cutters.append(prism(pts, axes, base + n0 + ch * rng.uniform(0.8, 1.6), base + n0 - big))
        if not cutters:
            return
        if boolean_cut(ob, cutters):
            ob["ai_changed"] = 1
            bits = []
            if nch:
                bits.append("%d chips" % nch)
            if gone:
                bits.append("%d stone%s gone" % (len(gone), "" if len(gone) == 1 else "s"))
            self.notes.append("%s: %s" % (ob.name, ", ".join(bits)))

    def age_pots(self, ob):
        P, polys = mesh_data(ob.data)
        lab, n = islands(len(P), polys)
        if not n:
            return
        rng = np.random.default_rng(self.seed + 41 + _h(ob.name) % 100)
        gone = rng.random(n) < self.pc("pots_missing")
        if gone.any():
            flab = np.array([lab[f[0]] for f in polys])
            keep = [f for f, l in zip(polys, flab) if not gone[l]]
            if keep:
                P2, k2 = drop_unused(P, keep)
                set_mesh(ob, P2, k2)
            else:
                set_mesh(ob, np.zeros((0, 3)), [])
            ob["ai_changed"] = 1
            self.notes.append("%s: %d pot%s gone" % (ob.name, int(gone.sum()), "" if gone.sum() == 1 else "s"))

    def age_chimneys(self, obs):
        """4.2: the stacks: bricks out (Walls page C), and on a ruin (AG) the top broken off in a ragged
        line, a course at a time - the core and flaunching cut down with it, the pots gone if it's below them."""
        chims = [ob for ob in obs if ob["ai_role"] == "chimney" and len(ob.data.polygons)]
        pots = [ob for ob in obs if ob["ai_role"] == "pot" and len(ob.data.polygons)]
        if not chims:
            return
        rng = np.random.default_rng(self.seed + 131)
        allP = np.vstack([mesh_data(ob.data)[0] for ob in chims])
        top = float(allP[:, 2].max())
        bases = [float(ob.get("ai_base")) for ob in chims if ob.get("ai_base") is not None]
        base = min(bases) if bases else float(np.percentile(allP[:, 2], 40))
        rd = self.mm("ruin_depth", 0)
        cut = None
        if rd > 0 and top - base > 1e-6:
            cut = top - min((top - base) * 0.9, rd * rng.uniform(0.4, 1.2))
        miss = self.pc("bricks_missing")
        course = max(self.mm("course", 75), 1e-9)
        out = 0
        for ob in chims:
            P, polys = mesh_data(ob.data)
            lab, n = islands(len(P), polys)
            flab = np.array([lab[f[0]] for f in polys])
            cen = np.zeros((n, 3)); cnt = np.zeros(n)
            np.add.at(cen, lab, P); np.add.at(cnt, lab, 1)
            cen /= np.maximum(cnt, 1)[:, None]
            gone = np.zeros(n, bool)
            if n > 8:                                           # bricks: loose pieces
                if cut is not None:
                    # a ragged broken top: each side a little different, in whole courses
                    jag = value_noise(cen[:, 0] / (course * 6) + cen[:, 1] / (course * 6), np.full(n, 1.3),
                                      self.seed + 133)
                    line = cut + np.round((jag - 0.5) * 3) * course
                    gone |= cen[:, 2] > line
                if miss > 0:
                    k = int(round(n * miss * 0.6))
                    if k:
                        score = rng.random(n)
                        score[gone] = -1
                        gone[np.argsort(-score)[:k]] = True
                if gone.any():
                    keep = [f for f, l in zip(polys, flab) if not gone[l]]
                    km = [m for m, l in zip(mesh_mats(ob.data), flab) if not gone[l]]
                    P2, k2 = drop_unused(P, keep)
                    set_mesh(ob, P2, k2, km)
                    ob["ai_changed"] = 1
                    out += int(gone.sum())
            elif cut is not None and P[:, 2].max() > cut:
                if P[:, 2].min() >= cut:                          # all above the break (the flaunching)
                    set_mesh(ob, np.zeros((0, 3)), [])
                else:                                             # the core: cut down to just under it
                    P = P.copy()
                    P[:, 2] = np.minimum(P[:, 2], cut - course * 0.5)
                    set_mesh(ob, P, polys, mesh_mats(ob.data))
                ob["ai_changed"] = 1
        if cut is not None:
            for ob in pots:
                if mesh_data(ob.data)[0][:, 2].min() >= cut - course:
                    set_mesh(ob, np.zeros((0, 3)), [])
                    ob["ai_changed"] = 1
            self.notes.append("chimney stack broken off %.0f mm down, %d bricks gone" % ((top - cut) / (self.k or 1), out))
            # what came off lands on the roof below it, or on the ground
            c = allP.mean(0)
            self.extra_spots.append((np.array([c[0], c[1], base]), max(self.mm("rubble_size", 215) * 3, (top - cut) * 0.4)))
        elif out:
            self.notes.append("chimney stack: %d bricks gone" % out)

    def lean_chimneys(self, chims):
        a = math.radians(float(self.o.get("chimney_lean", 0)))
        if a <= 0:
            return
        for ob in chims:
            P, polys = mesh_data(ob.data)
            if not len(P):
                continue
            base = ob.get("ai_base")
            z0 = float(base) if base is not None else P[:, 2].min()
            ang = self.rng.uniform(0, 2 * math.pi)
            d = np.array([math.cos(ang), math.sin(ang), 0.0])
            hz = np.clip(P[:, 2] - z0, 0, None)
            P += np.outer(hz * math.tan(a) * self.rng.uniform(0.5, 1.0), d)
            set_mesh(ob, P, polys)
            ob["ai_changed"] = 1

    # -------- timber
    def age_timber(self, ob):
        P, polys = mesh_data(ob.data)
        lab, n = islands(len(P), polys)
        if n < 3:
            return
        rng = np.random.default_rng(self.seed + 51 + _h(ob.name) % 100)
        flab = np.array([lab[f[0]] for f in polys])
        sizes = np.bincount(lab, minlength=n)
        gone = rng.random(n) < self.pc("timber_missing")
        gone[int(np.argmax(sizes))] = False                 # the biggest part (a post, the backing) stays
        hang = 0
        for i in np.flatnonzero((~gone) & (rng.random(n) < self.pc("timber_hanging"))):
            q = P[lab == i]
            ext = np.ptp(q, axis=0)
            long_ax = int(np.argmax(ext))
            if ext[long_ax] < 1e-9:
                continue
            # hangs off its top nail: turned about a point at one end, in its own face
            short = np.argsort(ext)[0]
            pivot_ax = np.zeros(3); pivot_ax[short] = 1.0
            end = q[np.argmax(q[:, 2])] if long_ax == 2 else q[np.argmin(q[:, long_ax])]
            R = rot_about(pivot_ax, rng.uniform(0.12, 0.35) * (1 if rng.random() < 0.5 else -1))
            sel = lab == i
            P[sel] = (P[sel] - end) @ R.T + end
            hang += 1
        if gone.any() or hang:
            keep = [f for f, l in zip(polys, flab) if not gone[l]]
            P2, k2 = drop_unused(P, keep)
            set_mesh(ob, P2, k2)
            ob["ai_changed"] = 1
            self.notes.append("%s: %d boards off, %d hanging" % (ob.name, int(gone.sum()), hang))


def rough_ball(c, r, rng, squash=1.0):
    """A rough lump (points, faces) - a collapse cut out of everything in it."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    for v in bm.verts:
        d = v.co.copy()
        k = 1.0 + 0.28 * (math.sin(d.x * 5.1 + rng.uniform(0, 6)) * math.cos(d.y * 4.3 + rng.uniform(0, 6)))
        k += rng.uniform(-0.08, 0.08)
        v.co = d * (r * k)
        v.co.z *= squash
        v.co += __import__("mathutils").Vector(c)
    bm.verts.index_update()
    P = np.array([tuple(v.co) for v in bm.verts])
    F = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return P, F


def _bbox(P):
    P = np.asarray(P, float)
    return P.min(0), P.max(0)


def _overlap(a, b, pad=0.0):
    return all(a[0][i] - pad <= b[1][i] and b[0][i] - pad <= a[1][i] for i in range(3))


def boolean_cut(ob, cutters):
    """Cuts all the cutters out of ob - only the loose parts near them go through the (slow) cut; the
    rest (thousands of bricks far away) are put back as they were. True if it worked."""
    P, polys = mesh_data(ob.data)
    if len(P) and len(polys) > 2000:
        lab, n = islands(len(P), polys)
        if n > 1:
            lo = np.full((n, 3), np.inf); hi = np.full((n, 3), -np.inf)
            np.minimum.at(lo, lab, P); np.maximum.at(hi, lab, P)
            near = np.zeros(n, bool)
            for cp, _cf in cutters:
                clo, chi = np.asarray(cp).min(0), np.asarray(cp).max(0)
                near |= ((lo <= chi) & (hi >= clo)).all(1)
            if not near.any():
                return False
            if not near.all():
                flab = np.array([lab[f[0]] for f in polys])
                mats = mesh_mats(ob.data)
                nf = [f for f, l in zip(polys, flab) if near[l]]
                ff = [f for f, l in zip(polys, flab) if not near[l]]
                nm = [m for m, l in zip(mats, flab) if near[l]]
                fm = [m for m, l in zip(mats, flab) if not near[l]]
                Pn, Fn = drop_unused(P, nf)
                tmp = make_object(ob.name + " (cut part)", build_mesh(ob.name + " cut", Pn, Fn, nm))
                for m in ob.data.materials:
                    tmp.data.materials.append(m)
                ok = _boolean_cut(tmp, cutters)
                Pc, Fc = mesh_data(tmp.data)
                mc = list(mesh_mats(tmp.data))
                me_t = tmp.data
                bpy.data.objects.remove(tmp, do_unlink=True)
                bpy.data.meshes.remove(me_t)
                if not ok:
                    return False
                Pf, Ff = drop_unused(P, ff)
                off = len(Pf)
                set_mesh(ob, np.vstack([Pf, Pc]) if len(Pc) else Pf,
                         [list(f) for f in Ff] + [[int(i) + off for i in f] for f in Fc], list(fm) + mc)
                return True
    return _boolean_cut(ob, cutters)


def _boolean_cut(ob, cutters):
    """Cuts all the cutters (each (points, faces)) out of ob. True if it worked."""
    coll = bpy.data.collections.new("ai cutters")
    bpy.context.scene.collection.children.link(coll)
    made = []
    for i, (cp, cf) in enumerate(cutters):
        me = build_mesh("ai cut %d" % i, cp, cf)
        tidy(me)
        made.append(make_object("ai cut %d" % i, me, coll))
    before = len(ob.data.polygons)
    P0, _p0 = mesh_data(ob.data)
    inside_all = False
    if len(P0):
        lo, hi = P0.min(0), P0.max(0)
        for cp, _cf in cutters:
            clo, chi = np.asarray(cp).min(0), np.asarray(cp).max(0)
            if (clo <= lo).all() and (chi >= hi).all():
                inside_all = True
    ok = False
    for solver in ("MANIFOLD", "EXACT"):
        mod = ob.modifiers.new("Age", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        try:
            mod.solver = solver
        except Exception:
            ob.modifiers.remove(mod)
            continue
        try:
            mod.operand_type = "COLLECTION"
            mod.collection = coll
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
            say(solver, e)
            ob.modifiers.remove(mod)
            continue
        ob.modifiers.remove(mod)
        good = (len(me.polygons) != before and len(me.polygons) > 0) or \
            (len(me.polygons) == 0 and inside_all) or (solver == "EXACT" and len(me.polygons) > 0)
        if good:
            old = ob.data
            ob.data = me
            if not len(me.materials):
                for m in old.materials:
                    me.materials.append(m)
            if old.users == 0:
                bpy.data.meshes.remove(old)
            ok = True
            break
        bpy.data.meshes.remove(me)
    for o in made:
        m_ = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(m_)
    bpy.data.collections.remove(coll)
    return ok


def age_all(context, seed=None):
    """Ages every part afresh from the model as it was. Returns the notes."""
    sc = context.scene
    job = json.loads(sc.get("ai_job", "{}") or "{}")
    if seed is None:
        seed = int(sc.get("ai_seed", job.get("seed", 1)))
    sc["ai_seed"] = int(seed)
    plains = bpy.data.collections.get(PLAIN_COLL)
    obs = []
    for ob in list(sc.objects):
        pl = bpy.data.objects.get(ob.get("ai_plain", "")) if ob.get("ai_plain") else None
        if pl is None:
            continue
        old = ob.data
        ob.data = pl.data.copy()
        if old.users == 0:
            bpy.data.meshes.remove(old)
        ob["ai_changed"] = 0
        obs.append(ob)
    A = Ager(job, seed)
    A.sag_roofs(obs)
    for ob in obs:
        r = ob["ai_role"]
        try:
            if r == "tiles":
                A.age_tiles(ob)
            elif r == "ridge":
                A.age_tiles(ob, ridge=True)
            elif r == "wall":
                A.age_wall(ob)
            elif r == "glass":
                A.age_glass(ob)
            elif r == "gutter":
                A.sag_gutter(ob)
            elif r == "downpipe":
                A.break_downpipe(ob)
            elif r == "pot":
                A.age_pots(ob)
            elif r == "timber":
                A.age_timber(ob)
            elif r == "barrel":
                A.loose_bricks(ob)
            elif r == "coping":
                A.age_coping(ob)
        except Exception as e:
            say("%s: %s" % (ob.name, e))
    try:
        A.age_chimneys(obs)
    except Exception as e:
        say("chimney stacks:", e)
    try:
        A.lean_chimneys([ob for ob in obs if ob["ai_role"] in ("chimney", "pot")])
    except Exception as e:
        say("chimneys:", e)
    for ob in [o for o in sc.objects if o.get("ai_rubble")]:      # last time's heaps
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    try:
        A.open_roof(obs)
    except Exception as e:
        say("roof holes:", e)
    try:
        spots = list(A.ruin(obs) or []) + list(A.extra_spots)
        try:
            A.drop_timbers(obs)
        except Exception as e:
            say("roof timbers:", e)
        try:
            A.drop_loose_slates(obs)
        except Exception as e:
            say("slates:", e)
        ground = float(job.get("ground", 0.0))
        A.rubble(spots, ground)
    except Exception as e:
        say("ruin:", e)
    for ob in obs:
        shade_flat(ob.data)
    for nline in A.notes:
        say(nline)
    return A.notes


def shade_flat(me):
    try:
        me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
    except Exception:
        pass


# ---- sending back ----
def faces_for_ingetrazo(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    co = [v.co for v in bm.verts]
    if not co:
        bm.free()
        return [], [], []
    size = max((max(c[i] for c in co) - min(c[i] for c in co)) for i in range(3))
    tol = max(size * 1e-6, 1e-9)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=tol)
    try:
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.3), use_dissolve_boundaries=False,
                                 verts=bm.verts[:], edges=bm.edges[:])
    except Exception:
        pass
    bent = []
    for f in bm.faces:
        if len(f.verts) <= 3:
            continue
        c = f.calc_center_median()
        if any(abs((vv.co - c).dot(f.normal)) > tol * 10 for vv in f.verts):
            bent.append(f)
    if bent:
        bmesh.ops.triangulate(bm, faces=bent)
    bm.verts.index_update()
    pts = [tuple(vv.co) for vv in bm.verts]
    faces = [[vv.index for vv in f.verts] for f in bm.faces]
    mats = [f.material_index for f in bm.faces]
    bm.free()
    return pts, faces, mats


def face_like_original(ob, pts, faces):
    """2.4: Blender works out which way each piece faces for the cutting; IngeTrazo wants them the way it
    had them. Each piece that came back (a run of faces joined together) is turned round if most of it
    faces the other way to the original part's nearest faces."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    ref = bpy.data.meshes.get("AIref " + ob.name)
    if ref is None or not len(ref.polygons) or not faces:
        return faces
    tree = BVHTree.FromPolygons([tuple(v.co) for v in ref.vertices], [tuple(p.vertices) for p in ref.polygons])
    rn = [p.normal.copy() for p in ref.polygons]
    P = np.asarray(pts, float)
    parent = list(range(len(P)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for fc in faces:
        r0 = find(fc[0])
        for i in fc[1:]:
            ri = find(i)
            if ri != r0:
                parent[ri] = r0
    span = float(np.ptp(P, axis=0).max()) or 1.0
    votes = {}
    for k, fc in enumerate(faces):
        q = P[fc]
        nrm = np.zeros(3)
        for t in range(1, len(fc) - 1):
            nrm += np.cross(q[t] - q[0], q[t + 1] - q[0])
        area = float(np.linalg.norm(nrm))
        if area <= 0:
            continue
        nrm /= area
        hit = tree.find_nearest(Vector(tuple(q.mean(0))), span * 0.002)
        if hit[0] is None:
            continue
        d = float(np.dot(nrm, rn[hit[2]]))
        if abs(d) < 0.7:
            continue
        isl = find(fc[0])
        votes[isl] = votes.get(isl, 0.0) + (area if d > 0 else -area)
    flip = set(i for i, v in votes.items() if v < 0)
    if not flip:
        return faces
    return [list(fc)[::-1] if find(fc[0]) in flip else fc for fc in faces]


def write_obj(path, obs):
    n = 0
    with open(path + ".part", "w") as f:
        f.write("# Eddy's Model Works - Age It\n")
        off = 1
        for ob in obs:
            pts, faces, mats = faces_for_ingetrazo(ob)
            try:
                faces = face_like_original(ob, pts, faces)
            except Exception as e:
                say("facing not checked:", ob.name, e)
            f.write("o %s\n" % ob.name)
            f.write("".join("v %.7f %.7f %.7f\n" % p for p in pts))
            cur = 0
            for fc, mi in zip(faces, mats):
                if mi != cur:
                    f.write("usemtl %s\n" % ("boards" if mi == 1 else "own"))
                    cur = mi
                f.write("f " + " ".join(str(i + off) for i in fc) + "\n")
            if cur:
                f.write("usemtl own\n")
            off += len(pts)
            n += 1
    os.replace(path + ".part", path)
    return n


def send_back(context):
    sc = context.scene
    out = sc.get("ai_out", "")
    if not out:
        return "Nowhere to send it (opened by hand?)"
    obs = [ob for ob in sc.objects if (ob.get("ai_plain") or ob.get("ai_rubble")) and ob.get("ai_changed")]
    n = write_obj(out, obs)
    try:
        with open(os.path.join(os.path.dirname(out), SETTINGS_NAME), "w", encoding="utf-8") as f:
            json.dump({"seed": int(sc.get("ai_seed", 1)), "sent": n}, f)
    except Exception as e:
        say("settings not kept:", e)
    return "%d aged part%s ready - click 'Bring it back' in IngeTrazo." % (n, "" if n == 1 else "s")



# ---- 2.8: Print it - send the aged building to the printer, at the scale picked, from here ----
PS_SRC = """# Eddy's Model Works - 3D Print Studio (the Blender side)
# Opened by IngeTrazo's 3D Print Studio plugin: blender --python this.py -- job.json
import bpy
import bmesh
import json
import math
import os
import re
import subprocess
import sys
import numpy as np
from mathutils import Vector, Matrix

COLL = "Print Studio - pieces"
BEDS = "Print Studio - beds"


def say(*a):
    print("Print Studio:", *a)


def job_of(sc):
    try:
        return json.loads(sc.get("ps_job", "{}"))
    except Exception:
        return {}


def note(sc, lines):
    if isinstance(lines, str):
        lines = [lines]
    sc["ps_note"] = "\\n".join(lines)
    for l in lines:
        say(l)


def pieces(sc):
    c = bpy.data.collections.get(COLL)
    return [o for o in (c.objects if c else []) if o.type == 'MESH']


def bed_of(sc):
    j = job_of(sc)
    b = (j.get("printer") or {}).get("bed") or [220, 220, 250]
    return [float(x) for x in b[:3]]


def margin_of(sc):
    j = job_of(sc)
    return max(2.0, float((j.get("printer") or {}).get("gap", 5.0) or 5.0))


# ---------------------------------------------------------------- building the pieces
def build(job):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    us = sc.unit_settings
    us.system = 'METRIC'
    us.scale_length = 0.001
    us.length_unit = 'MILLIMETERS'
    col = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    k = float(job.get("k") or 1.0)
    scale = float(job.get("scale") or 1.0)
    f = 1.0 / (k * scale)                       # model units -> mm on the print
    for p in job["parts"]:
        P = np.asarray(p["verts"], float) * f
        me = bpy.data.meshes.new(p["name"])
        me.from_pydata(P.tolist(), [], [list(map(int, x)) for x in p["faces"]])
        me.update(calc_edges=True)
        ob = bpy.data.objects.new(p["name"], me)
        col.objects.link(ob)
    obs = pieces(sc)
    if obs:
        lo = np.min([np.min(np.array([v.co for v in o.data.vertices]), 0) for o in obs if len(o.data.vertices)], 0)
        for o in obs:
            o.data.transform(Matrix.Translation(Vector((-lo[0], -lo[1], -lo[2]))))
    return obs


# ---------------------------------------------------------------- check and repair
def check(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold and not e.is_wire)
    bound = sum(1 for e in bm.edges if e.is_boundary)
    loose = sum(1 for v in bm.verts if not v.link_faces)
    zero = sum(1 for fc in bm.faces if fc.calc_area() < 1e-8)
    vol = bm.calc_volume(signed=True) if bm.faces else 0.0
    bm.free()
    return {"nonmanifold": nm, "holes": bound, "loose": loose, "zero": zero, "inside_out": vol < 0}


def repair(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0001)
    lv = [v for v in bm.verts if not v.link_faces]
    if lv:
        bmesh.ops.delete(bm, geom=lv, context='VERTS')
    le = [e for e in bm.edges if not e.link_faces]
    if le:
        bmesh.ops.delete(bm, geom=le, context='EDGES')
    be = [e for e in bm.edges if e.is_boundary]
    if be:
        try:
            bmesh.ops.holes_fill(bm, edges=be, sides=0)
        except Exception as e:
            say("holes not filled:", ob.name, e)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def make_solid(ob, voxel):
    \"\"\"One watertight skin round everything in the piece (overlapping parts melted together).\"\"\"
    d = ob.dimensions
    v = max(voxel, 0.005)
    while (d.x / v) * (d.y / v) * (d.z / v) > 2.5e8:
        v *= 1.25
    m = ob.modifiers.new("Make solid", 'REMESH')
    m.mode = 'VOXEL'
    m.voxel_size = v
    m.use_smooth_shade = False
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier=m.name)
    return v


# ---------------------------------------------------------------- laying flat
def lay_flat(ob):
    \"\"\"Turns the piece so its biggest flat face on the outside is on the bed.\"\"\"
    me = ob.data
    if not len(me.polygons):
        return
    P = np.array([v.co for v in me.vertices])
    bins = {}
    for p in me.polygons:
        n = p.normal
        if n.length < 0.5:
            continue
        key = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
        b = bins.setdefault(key, [0.0, Vector((0, 0, 0)), []])
        b[0] += p.area
        b[1] += n * p.area
        b[2].append(p.index)
    best, best_a = None, 0.0
    for key, (area, nsum, idx) in sorted(bins.items(), key=lambda kv: -kv[1][0])[:8]:
        n = nsum.normalized()
        far = float((P @ np.array(n)).max())
        outer = sum(me.polygons[i].area for i in idx
                    if abs(Vector(me.polygons[i].center).dot(n) - far) < 0.05 + 1e-3 * far)
        if outer > best_a:
            best, best_a = n, outer
    if best is None:
        return
    rot = best.rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4()
    me.transform(rot)
    P = np.array([v.co for v in me.vertices])
    me.transform(Matrix.Translation(Vector((-P[:, 0].min(), -P[:, 1].min(), -P[:, 2].min()))))
    me.update()


# ---------------------------------------------------------------- splitting to fit
def _cut(ob, axis, at):
    \"\"\"Cuts ob in two at at along axis (0 x, 1 y, 2 z) - both halves closed. Returns the new half (or None).\"\"\"
    no = Vector((0, 0, 0))
    no[axis] = 1.0
    co = Vector((0, 0, 0))
    co[axis] = at
    halves = []
    for keep_above in (False, True):
        me = ob.data.copy()
        bm = bmesh.new()
        bm.from_mesh(me)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no,
                                   clear_inner=keep_above, clear_outer=not keep_above, dist=1e-6)
        cut_edges = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if cut_edges:
            try:
                bmesh.ops.holes_fill(bm, edges=[e for e in cut_edges if e.is_valid and e.is_boundary], sides=0)
            except Exception:
                pass
        bm.to_mesh(me)
        bm.free()
        halves.append(me)
    if not len(halves[0].polygons) or not len(halves[1].polygons):
        for me in halves:
            bpy.data.meshes.remove(me)
        return None
    old = ob.data
    ob.data = halves[0]
    bpy.data.meshes.remove(old)
    nob = bpy.data.objects.new(ob.name, halves[1])
    for c in ob.users_collection:
        c.objects.link(nob)
    return nob


def split_to_fit(ob, bed, margin):
    \"\"\"Cuts a piece too big for the bed into equal pieces that fit, each still flat on the bed.\"\"\"
    out = [ob]
    room = [bed[0] - 2 * margin, bed[1] - 2 * margin, bed[2] - 1.0]
    for axis in (0, 1, 2):
        nxt = []
        for o in out:
            P = np.array([v.co for v in o.data.vertices])
            if not len(P):
                continue
            lo, hi = P[:, axis].min(), P[:, axis].max()
            size = hi - lo
            if size <= room[axis] or room[axis] <= 0:
                nxt.append(o)
                continue
            n = int(math.ceil(size / room[axis]))
            parts = [o]
            for i in range(1, n):
                at = lo + size * i / n
                last = parts[-1]
                new = _cut(last, axis, at)
                if new is not None:
                    parts.append(new)
            nxt += parts
        out = nxt
    base = re.sub(r"\\.\\d{3}$", "", ob.name.split(" - part ")[0])
    for i, o in enumerate(out):
        if len(out) > 1:
            o.name = "%s - part %d" % (base, i + 1)
        P = np.array([v.co for v in o.data.vertices])
        o.data.transform(Matrix.Translation(Vector((-P[:, 0].min(), -P[:, 1].min(), -P[:, 2].min()))))
    return out


# ---------------------------------------------------------------- arranging on the bed(s)
def arrange(sc):
    bed = bed_of(sc)
    gap = margin_of(sc)
    obs = sorted(pieces(sc), key=lambda o: -max(o.dimensions.x, o.dimensions.y))
    for o in obs:
        P = np.array([v.co for v in o.data.vertices]) if len(o.data.vertices) else np.zeros((1, 3))
        o.data.transform(Matrix.Translation(Vector((-P[:, 0].min(), -P[:, 1].min(), -P[:, 2].min()))))
        if o.dimensions.y > o.dimensions.x and o.dimensions.y > bed[1] - 2 * gap >= o.dimensions.x:
            o.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z'))
            P = np.array([v.co for v in o.data.vertices])
            o.data.transform(Matrix.Translation(Vector((-P[:, 0].min(), -P[:, 1].min(), 0))))
    nbed, x, y, row = 0, gap, gap, 0.0
    spacing = bed[0] + 40.0
    placed = []
    for o in obs:
        w, d = o.dimensions.x, o.dimensions.y
        if x + w > bed[0] - gap + 1e-6 and x > gap + 1e-6:
            x, y, row = gap, y + row + gap, 0.0
        if y + d > bed[1] - gap + 1e-6 and (x > gap + 1e-6 or y > gap + 1e-6):
            nbed += 1
            x, y, row = gap, gap, 0.0
        o.location = (nbed * spacing + x, y, 0.0)
        o["ps_bed"] = nbed
        placed.append(o)
        x += w + gap
        row = max(row, d)
    beds = bpy.data.collections.get(BEDS) or bpy.data.collections.new(BEDS)
    if beds.name not in sc.collection.children:
        sc.collection.children.link(beds)
    for o in list(beds.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for i in range(nbed + 1):
        me = bpy.data.meshes.new("Bed %d" % (i + 1))
        x0 = i * spacing
        me.from_pydata([(x0, 0, -0.2), (x0 + bed[0], 0, -0.2), (x0 + bed[0], bed[1], -0.2), (x0, bed[1], -0.2)],
                       [], [(0, 1, 2, 3)])
        bo = bpy.data.objects.new("Bed %d" % (i + 1), me)
        bo.display_type = 'WIRE'
        bo.hide_select = True
        beds.objects.link(bo)
    return nbed + 1, [o for o in obs if o.dimensions.z > bed[2] + 1e-6]


# ---------------------------------------------------------------- the jobs the buttons do
def do_check(sc):
    bed = bed_of(sc)
    lines, bad = [], 0
    for o in pieces(sc):
        r = check(o)
        prob = []
        if r["holes"]:
            prob.append("%d open edges" % r["holes"])
        if r["nonmanifold"] - r["holes"] > 0:
            prob.append("%d edges shared by too many faces" % (r["nonmanifold"] - r["holes"]))
        if r["inside_out"]:
            prob.append("inside out")
        if r["loose"]:
            prob.append("%d loose points" % r["loose"])
        d = o.dimensions
        if d.x > bed[0] or d.y > bed[1] or d.z > bed[2]:
            if sorted([d.x, d.y, d.z])[:2] > sorted(bed)[:2] or max(d) > max(bed):
                prob.append("too big for the bed")
        if prob:
            bad += 1
            lines.append("%s: %s" % (o.name, ", ".join(prob)))
    n = len(pieces(sc))
    head = ("All %d pieces look fine to print." % n) if not bad else \\
        ("%d of %d pieces need looking at (Repair, or Make solid for the worst):" % (bad, n))
    return [head] + lines[:12] + (["...and %d more" % (len(lines) - 12)] if len(lines) > 12 else [])


def do_repair(sc):
    for o in pieces(sc):
        repair(o)
    return ["Repaired: joined loose corners, filled holes, turned faces the right way out."] + do_check(sc)[:1]


def do_solid(sc, voxel):
    used = []
    for o in pieces(sc):
        used.append(make_solid(o, voxel))
    return ["Made solid: every piece is now one closed skin (detail finer than %.2f mm is smoothed over)."
            % (max(used) if used else voxel)] + do_check(sc)[:1]


def do_flat(sc):
    for o in pieces(sc):
        lay_flat(o)
    n, tall = arrange(sc)
    return ["Laid flat: each piece is on its biggest flat face, on %d bed%s." % (n, "" if n == 1 else "s")]


def do_split(sc):
    bed, m = bed_of(sc), margin_of(sc)
    before = len(pieces(sc))
    for o in list(pieces(sc)):
        split_to_fit(o, bed, m)
    n, tall = arrange(sc)
    after = len(pieces(sc))
    out = ["Split to fit: %d piece%s became %d, on %d bed%s." % (before, "" if before == 1 else "s", after, n,
                                                                  "" if n == 1 else "s")]
    if tall:
        out.append("Still too tall: %s" % ", ".join(o.name for o in tall[:5]))
    return out


def do_send(sc):
    j = job_of(sc)
    out_dir = j.get("out_dir") or bpy.path.abspath("//")
    os.makedirs(out_dir, exist_ok=True)
    beds = {}
    for o in pieces(sc):
        beds.setdefault(int(o.get("ps_bed", 0)), []).append(o)
    bed = bed_of(sc)
    spacing = bed[0] + 40.0
    files = []
    name = j.get("name") or "Print"
    for b, obs in sorted(beds.items()):
        for o in list(bpy.data.objects):
            try:
                o.select_set(False)
            except Exception:
                pass
        moved = []
        for o in obs:
            o.location.x -= b * spacing                 # each bed's file starts at the bed's corner
            o.select_set(True)
            moved.append(o)
        bpy.context.view_layer.objects.active = obs[0]
        fn = os.path.join(out_dir, "%s - bed %d.stl" % (name, b + 1))
        try:
            bpy.ops.wm.stl_export(filepath=fn, export_selected_objects=True, apply_modifiers=True, global_scale=1.0)
            files.append(fn)
        finally:
            for o in moved:
                o.location.x += b * spacing
    pr = j.get("printer") or {}
    slicer = (pr.get("slicer") or "") or next((s for s in (pr.get("slicers") or []) if s), "")
    if not files:
        return ["Nothing to send."]
    msg = ["Saved %d bed%s in %s." % (len(files), "" if len(files) == 1 else "s", out_dir)]
    if slicer and os.path.isfile(slicer):
        try:
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
            subprocess.Popen([slicer, files[0]], creationflags=flags)
            msg.append("Opening bed 1 in %s%s." % (os.path.splitext(os.path.basename(slicer))[0],
                                                   " (the other beds are in the folder)" if len(files) > 1 else ""))
        except Exception as e:
            msg.append("Couldn't open the slicer: %s" % e)
    else:
        msg.append("No slicer set for this printer (Scale Studio's 3D print page) - opening the folder.")
        try:
            if os.name == "nt":
                os.startfile(out_dir)
        except Exception:
            pass
    return msg


"""
PS = {}
try:
    exec(compile(PS_SRC, "print_studio", "exec"), PS)
except Exception as _e:
    print("Age It: print part didn't load:", _e)

PS_SCALES = [("80", "1:80", ""), ("76.2", "OO  1:76.2", ""), ("87.1", "HO  1:87", ""), ("120", "TT  1:120", ""),
             ("148", "N (UK)  1:148", ""), ("160", "N  1:160", ""), ("43.5", "O (UK)  1:43.5", ""),
             ("48", "O (US) / 1:48", ""), ("32", "Gauge 1  1:32", ""), ("22.5", "G  1:22.5", ""),
             ("12", "1:12", ""), ("24", "1:24", ""), ("100", "1:100", "")]
PS_BEDS = [("Small resin", [130.0, 80.0, 160.0], 'resin'), ("Medium resin", [220.0, 125.0, 250.0], 'resin'),
           ("Medium FDM", [220.0, 220.0, 250.0], 'fdm'), ("Large FDM", [256.0, 256.0, 256.0], 'fdm')]


def ps_printers(sc):
    j = job_of_age(sc)
    own = [p for p in (j.get("printers") or []) if isinstance(p, dict) and p.get("name")]
    return own + [{"name": n, "bed": b, "kind": k, "gap": 5.0, "slicer": "", "slicers": []} for n, b, k in PS_BEDS]


def job_of_age(sc):
    try:
        return json.loads(sc.get("ai_job", "{}"))
    except Exception:
        return {}


def ps_printer_items(self, context):
    out = []
    for i, p in enumerate(ps_printers(context.scene)):
        b = p.get("bed") or [0, 0, 0]
        out.append((str(i), "%s  (%g x %g)" % (p["name"], b[0], b[1]), p.get("kind", "")))
    return out


def print_it(context):
    """Copies what's showing of the aged building (and its rubble), at the scale picked, into one solid
    object (or a piece each), sets it on the printer's bed and opens the slicer."""
    sc = context.scene
    if not PS:
        return ["The print part didn't load."]
    j = job_of_age(sc)
    k = float(j.get("k") or 1.0)
    scale = float(sc.ai_ps_scale)
    prs = ps_printers(sc)
    pr = prs[min(int(sc.ai_ps_printer or 0), len(prs) - 1)]
    out_dir = os.path.join(os.path.dirname(j.get("out_obj") or bpy.path.abspath("//") or "."), "Print")
    sc["ps_job"] = json.dumps({"name": "Aged", "k": k, "scale": scale, "printer": pr, "out_dir": out_dir})
    col = bpy.data.collections.get(PS["COLL"]) or bpy.data.collections.new(PS["COLL"])
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    f = 1.0 / (k * scale)
    src = [o for o in sc.objects if o.type == 'MESH' and (o.get("ai_plain") or o.get("ai_rubble"))
           and o.visible_get() and len(o.data.polygons)]
    if not src:
        return ["Nothing to print - age it first."]
    made = []
    for o in src:
        me = o.data.copy()
        me.transform(Matrix.Scale(f, 4) @ o.matrix_world)
        me.materials.clear()
        no = bpy.data.objects.new(o.name, me)
        col.objects.link(no)
        made.append(no)
    one = sc.ai_ps_one
    lines = []
    # 3.3: where the building itself stands (not the rubble, whose heaps can go a little lower)
    zs = [min((v.co.z for v in o.data.vertices), default=None) for o, s0 in zip(made, src) if not s0.get("ai_rubble")]
    zs = [z for z in zs if z is not None]
    z_floor = None
    if zs:
        import collections
        # the level most of the building's feet are at (a stray bit lower down doesn't count)
        lows = sorted(zs)
        z_floor = lows[len(lows) // 4] if len(lows) > 3 else lows[0]
    if one and len(made) > 1:                          # all joined into one object
        with bpy.context.temp_override(active_object=made[0], selected_editable_objects=made,
                                       selected_objects=made, object=made[0]):
            bpy.ops.object.join()
        made = [made[0]]
        made[0].name = "Aged - one piece"
    for o in made:                                     # keeps every detail; Make solid only if asked
        if sc.ai_ps_solid:
            used = PS["make_solid"](o, float(sc.ai_ps_detail))
            if used > float(sc.ai_ps_detail) * 1.05:
                lines.append("Made solid at %.2f mm detail (it's too big for %.2f) - fine detail is rounded off."
                             % (used, float(sc.ai_ps_detail)))
        else:                                          # light tidy only - filling holes could close off
            bm = bmesh.new()                           # open pieces like the arch linings wrongly
            bm.from_mesh(o.data)
            # cut edges a hair apart joined up - but only within each piece: welding a brick to the wall it
            # sits on makes edges shared by four faces, which the slicer counts as errors
            # (3.2: all in one go - 3.1 did it a brick at a time, which locked Blender up on a big model)
            bm.verts.ensure_lookup_table()
            nv = len(bm.verts)
            if nv:
                ev = np.array([(e.verts[0].index, e.verts[1].index) for e in bm.edges], dtype=np.int64) \
                    if len(bm.edges) else np.zeros((0, 2), np.int64)
                par = np.arange(nv)
                for _it in range(64):                     # which piece each corner is in (label spreading)
                    if not len(ev):
                        break
                    m = np.minimum(par[ev[:, 0]], par[ev[:, 1]])
                    np.minimum.at(par, ev[:, 0], m)
                    np.minimum.at(par, ev[:, 1], m)
                    new_par = par[par]
                    if np.array_equal(new_par, par):
                        break
                    par = new_par
                co = np.array([v.co for v in bm.verts])
                key = np.column_stack([par, np.round(co / 0.005).astype(np.int64)])
                _u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
                inv = inv.ravel()
                tgt = first[inv]
                tmap = {bm.verts[i]: bm.verts[t] for i, t in enumerate(tgt) if t != i}
                if tmap:
                    bmesh.ops.weld_verts(bm, targetmap=tmap)
            bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0005)
            before = sum(1 for e in bm.edges if e.is_boundary)
            for _pass in range(2):                                         # small holes closed (big ones,
                be = [e for e in bm.edges if e.is_boundary]                # like an arch lining's edge, left)
                if not be:
                    break
                try:
                    bmesh.ops.holes_fill(bm, edges=be, sides=64)
                except Exception:
                    break
            bm.faces.ensure_lookup_table()
            seen, kill = set(), []                                         # crumbs too small to print
            for f0 in bm.faces:
                if f0.index in seen:
                    continue
                isl, stack = [], [f0]
                seen.add(f0.index)
                while stack:
                    f = stack.pop()
                    isl.append(f)
                    for e in f.edges:
                        for g in e.link_faces:
                            if g.index not in seen:
                                seen.add(g.index)
                                stack.append(g)
                co = np.array([v.co for f in isl for v in f.verts])
                if np.ptp(co, axis=0).min() < 0.15:
                    kill += isl
            if kill:
                bmesh.ops.delete(bm, geom=list(set(kill)), context='FACES')
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            after = sum(1 for e in bm.edges if e.is_boundary)
            lines.append("Tidied: %d open edges closed%s." % (max(0, before - after),
                         (", %d left (open parts of the model)" % after) if after else ""))
            bm.to_mesh(o.data)
            bm.free()
    bed = [float(x) for x in pr["bed"]]
    if one and z_floor is not None:                    # everything below where it stands cut off flat
        o = made[0]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        if min(v.co.z for v in bm.verts) < z_floor - 0.01:
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector((0, 0, z_floor)), plane_no=Vector((0, 0, 1)),
                                       clear_inner=True, dist=1e-6)
            ce = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
            if ce:
                try:
                    bmesh.ops.holes_fill(bm, edges=ce, sides=0)
                except Exception:
                    pass
            bm.to_mesh(o.data)
            lines.append("Levelled the bottom where the building stands, so it all starts on the bed.")
        bm.free()
    if one:
        o = made[0]
        P = np.array([v.co for v in o.data.vertices])
        o.data.transform(Matrix.Translation(Vector((-P[:, 0].min(), -P[:, 1].min(), -P[:, 2].min()))))
        d = o.dimensions
        if d.y > d.x and d.y > bed[0] - 10 and d.x <= bed[1] - 10:
            o.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z'))
        PS["arrange"](sc)
        d = o.dimensions
        if d.x > bed[0] or d.y > bed[1] or d.z > bed[2]:
            lines.append("Warning: at 1:%g it's %d x %d x %d mm - bigger than the %s's bed (%g x %g x %g)."
                         % (scale, d.x, d.y, d.z, pr["name"], bed[0], bed[1], bed[2]))
        else:
            lines.append("One piece, standing up: %d x %d x %d mm." % (d.x, d.y, d.z))
    else:
        for o in list(made):
            PS["lay_flat"](o)
            PS["split_to_fit"](o, bed, 5.0)
        n, _t = PS["arrange"](sc)
        lines.append("%d pieces, laid flat, on %d bed%s." % (len(PS["pieces"](sc)), n, "" if n == 1 else "s"))
    lines += PS["do_send"](sc)
    for o in sc.objects:                               # the print copies out of the way - the building shows
        if o.users_collection and o.users_collection[0].name in (PS["COLL"], PS["BEDS"]):
            o.hide_set(True)
    return lines


# ---- the panel ----
def register():
    from bpy.props import IntProperty, StringProperty

    class AI_OT_again(bpy.types.Operator):
        bl_idname = "eddy_ai.again"
        bl_label = "Age it again (a new pattern)"
        bl_description = "The same settings with a different random pattern"

        def execute(self, context):
            sc = context.scene
            age_all(context, int(sc.get("ai_seed", 1)) + 1)
            sc["ai_note"] = send_back(context)
            return {'FINISHED'}

    class AI_OT_send(bpy.types.Operator):
        bl_idname = "eddy_ai.send"
        bl_label = "Send to IngeTrazo"
        bl_description = "Saves the aged parts for IngeTrazo's 'Bring it back' button"

        def execute(self, context):
            context.scene["ai_note"] = send_back(context)
            return {'FINISHED'}

    class AI_OT_simple(bpy.types.Operator):
        bl_idname = "eddy_ai.simple_view"
        bl_label = "Simple view"
        bl_description = ("Simple view: just the model and this panel, nothing else of Blender's to get in the "
                          "way. Press again for Blender's normal layout")

        def execute(self, context):
            ai_simple_view(context, not ai_is_simple(context))
            return {'FINISHED'}

    class AI_PT_panel(bpy.types.Panel):
        bl_label = "Age It"
        bl_idname = "AI_PT_panel"
        bl_space_type = 'VIEW_3D'
        bl_region_type = 'UI'
        bl_category = "Age It"

        def draw(self, context):
            col = self.layout.column()
            sc = context.scene
            col.operator("eddy_ai.simple_view", text="Normal view" if ai_is_simple(context) else "Simple view",
                         icon='FULLSCREEN_EXIT' if ai_is_simple(context) else 'FULLSCREEN_ENTER')
            col.separator()
            col.label(text="Pattern %d" % int(sc.get("ai_seed", 1)))
            col.operator("eddy_ai.again", icon='FILE_REFRESH')
            col.operator("eddy_ai.send", icon='EXPORT')
            note = sc.get("ai_note", "")
            if note:
                for part in [note[i:i + 40] for i in range(0, len(note), 40)]:
                    col.label(text=part)
            box = self.layout.box()                       # 2.8: print it from here
            box.label(text="Print it", icon='EXPORT')
            box.prop(sc, "ai_ps_scale")
            box.prop(sc, "ai_ps_printer")
            box.prop(sc, "ai_ps_one")
            row = box.row(align=True)
            row.prop(sc, "ai_ps_solid")
            row.prop(sc, "ai_ps_detail", text="mm")
            box.operator("eddy_ai.print", icon='CHECKMARK')
            for line in str(sc.get("ai_print_note", "")).split("\n")[:6]:
                for part in [line[i:i + 42] for i in range(0, len(line), 42)] or [""]:
                    box.label(text=part)

    class AI_OT_print(bpy.types.Operator):
        bl_idname = "eddy_ai.print"
        bl_label = "Send to printer"
        bl_description = ("Makes the aged building (and its rubble) the size it'll be at the scale picked, one "
                          "solid piece for resin (or a piece each), sets it on the bed and opens your slicer")

        def execute(self, context):
            try:
                lines = print_it(context)
            except Exception as e:
                lines = ["Couldn't send it: %s" % e]
            context.scene["ai_print_note"] = "\n".join(lines)
            for l in lines:
                say(l)
            return {'FINISHED'}

    from bpy.props import EnumProperty, BoolProperty, FloatProperty
    bpy.types.Scene.ai_ps_scale = EnumProperty(name="Scale", items=PS_SCALES, default="80")
    bpy.types.Scene.ai_ps_printer = EnumProperty(name="Printer", items=ps_printer_items)
    bpy.types.Scene.ai_ps_one = BoolProperty(name="One piece (resin)", default=True,
                                             description="The whole building joined into one solid object, "
                                                         "standing up - untick for a piece each, laid flat")
    bpy.types.Scene.ai_ps_solid = BoolProperty(name="Make solid", default=False,
                                               description="Only if your slicer complains: melts it into one closed "
                                                           "skin - but it rounds off fine detail like the mortar "
                                                           "lines (a big model more so)")
    bpy.types.Scene.ai_ps_detail = FloatProperty(name="Detail", default=0.05, min=0.01, max=1.0,
                                                 description="How fine Make solid works, in mm on the print "
                                                             "(smaller is finer but slower)")
    for c in (AI_OT_again, AI_OT_send, AI_OT_print, AI_OT_simple, AI_PT_panel):
        try:
            bpy.utils.register_class(c)
        except Exception:
            pass


def _ai_win(context):
    return context.window or context.window_manager.windows[0]


def ai_is_simple(context):
    try:
        return _ai_win(context).screen.name.endswith("-nonnormal")
    except Exception:
        return False


def ai_simple_view(context, on=True):
    """4.4: Simple view - the 3D view fills the window with just the Age It panel beside it (no tool strip,
    timeline or other panels). Off: Blender's own layout back."""
    win = _ai_win(context)
    if ai_is_simple(context) != on:
        area = next((a for a in win.screen.areas if a.type == 'VIEW_3D'), None)
        if area is None:
            return
        region = next((r for r in area.regions if r.type == 'WINDOW'), None)
        try:
            with context.temp_override(window=win, area=area, region=region):
                bpy.ops.screen.screen_full_area()
        except Exception as e:
            say("simple view:", e)
            return
    win = _ai_win(context)
    for a in win.screen.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces.active
            try:
                sp.show_region_toolbar = not on
                sp.show_region_ui = True
                sp.show_region_tool_header = not on
            except Exception:
                pass
            for r in a.regions:
                if r.type == 'UI':
                    try:
                        r.active_panel_category = "Age It"
                    except Exception:
                        pass
            a.tag_redraw()


def view_nicely():
    try:
        ai_simple_view(bpy.context, True)
    except Exception as e:
        say("simple view:", e)
    try:
        for win in bpy.context.window_manager.windows:
            for area in win.screen.areas:
                if area.type == "VIEW_3D":
                    sh = area.spaces[0].shading
                    sh.type = "SOLID"
                    sh.color_type = "MATERIAL"
                    sh.show_cavity = True
                    sh.cavity_type = "BOTH"
                    for region in area.regions:
                        if region.type == "WINDOW":
                            with bpy.context.temp_override(window=win, area=area, region=region):
                                bpy.ops.view3d.view_all()
                    try:
                        area.spaces[0].show_region_ui = True
                    except Exception:
                        pass
    except Exception as e:
        say("view:", e)
    return None


def run(job_path):
    job = json.load(open(job_path))
    register()
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene
    sc["ai_job"] = json.dumps({k: v for k, v in job.items() if k != "parts"})
    sc["ai_out"] = job.get("out_obj", "")
    sc["ai_seed"] = int(job.get("seed", 1))
    plains = bpy.data.collections.get(PLAIN_COLL) or bpy.data.collections.new(PLAIN_COLL)
    if plains.name not in sc.collection.children:
        sc.collection.children.link(plains)
    for part in job["parts"]:
        me = build_mesh(part["name"] + " (as it was)", part["verts"], part["faces"])
        try:                                   # 2.4: the faces the way IngeTrazo had them, to turn them back
            ref = build_mesh("AIref " + part["name"], part["verts"], part["faces"])
            ref.use_fake_user = True
        except Exception:
            pass
        tidy(me)
        mat = material("Age It - " + part["role"], ROLE_COLOUR.get(part["role"], ROLE_COLOUR["other"]))
        me.materials.append(mat)
        pl = make_object(part["name"] + " (as it was)", me, plains)
        ob = make_object(part["name"], me.copy())
        ob["ai_plain"] = pl.name
        ob["ai_role"] = part["role"]
        for key in ("normal", "point", "holes", "base"):
            if part.get(key) is not None:
                ob["ai_" + key] = part[key]
    plains.hide_viewport = True
    plains.hide_render = True
    notes = age_all(bpy.context, int(job.get("seed", 1)))
    sc["ai_note"] = send_back(bpy.context)
    try:
        src = open(__file__, encoding="utf-8").read()
        t = bpy.data.texts.get("age_it.py") or bpy.data.texts.new("age_it.py")
        t.clear()
        t.write(src)
        # 1.9: not set to run itself when the file opens - Blender asked "Allow Execution?"; IngeTrazo opens
        # the file with this script instead, which puts the panel back
        t.use_module = not bpy.app.background
    except Exception as e:
        say("script not kept in the file:", e)
    blend = job.get("out_blend")
    if bpy.app.background:
        # 1.9: aged with no Blender window (IngeTrazo stays usable); the file is opened to look at after
        if blend:
            try:
                bpy.ops.wm.save_as_mainfile(filepath=blend)
            except Exception as e:
                say("Blender file not saved:", e)
        say("done - %d changes" % len(notes))
        return
    bpy.app.timers.register(view_nicely, first_interval=0.5)
    if blend:
        def save_later():
            try:
                bpy.ops.wm.save_as_mainfile(filepath=blend)
            except Exception as e:
                say("Blender file not saved:", e)
            return None
        bpy.app.timers.register(save_later, first_interval=2.0)
    say("done - %d changes" % len(notes))


if IN_BLENDER:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if __name__ == "__main__" and argv:
        run(argv[0])
    else:
        register()             # opened again from a saved file: just put the panel back
        if not bpy.app.background:
            try:
                bpy.app.timers.register(view_nicely, first_interval=1.0)
            except Exception:
                pass
'''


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
    "age it": "Sends the building to Blender, which ages it and shows it. Nothing in the model changes until "
              "you bring it back.",
    "bring it back": "Puts the aged parts into the model, each in its old part's place (Program page says "
                     "what happens to the old parts).",
    "find the parts again": "Looks through the building again (after you've added or changed parts).",
    "use the selected one": "Picks the building you've selected in the model.",
    "pattern": "Change this for a different random pattern - which slates go, where the cracks run.",
    "find it": "Looks for Blender in the usual places (the newest version first).",
    "keep blender's file": "Saves Blender's own file beside the aged parts, so you can open it again later.",
    "info": "Shows how to use it.",
    "open at the last page used": "Ticked, the window opens at the page you had open last time.",
    "reset to defaults": "Puts all the settings back to how they start (Neglected).",
}

INFO_TEXT = ("<b>How to use it</b> (needs Blender - free from blender.org)<br>"
             "1. <b>Start here</b>: pick the building (the selected one is picked for you). The parts it found "
             "are listed by kind, and coloured in the picture on the left. Untick any kind you want left as it "
             "is.<br>"
             "2. Pick how old it looks from the <b>Preset</b> list - Lightly weathered, Neglected, Derelict or "
             "Bomb damaged - or set each thing yourself on the Roof, Walls, Windows, Gutters & chimneys and "
             "Timber pages.<br>"
             "3. Click <b>Age it</b>. Blender opens with the building aged. Not happy with where things fell? "
             "Click <b>Age it again</b> in Blender's Age It panel (press N) for a new pattern, or change the "
             "settings here and click Age it again.<br>"
             "4. Click <b>Bring it back</b> here: each aged part goes into the model where its old part is, "
             "with its colours. The old parts are hidden (or replaced - Program page), so Ctrl+Z or Show / "
             "Hide gets them back.<br><br>"
             "Everything stays joined on to what it's on - a slipped slate on the roof, a board on its wall - "
             "so every piece still prints. Sizes are real-world mm: a crack 30 mm wide is about 0.4 mm on the "
             "print at 1:76. It knows the parts the other 3D plugins make by their names (slates, ridge, walls, "
             "glass, gutters, downpipes, chimneys and pots, fences and boards). Bricks fall out of walls "
             "bricked with Brick & Block Studio; panes go from windows with their Glass part.")


def damage_outline(kind, seed, n=None):
    """A damage shape round (0, 0), about 1 across each way: [(x, y)]. kind: 'round', 'random' (a lumpy
    blob), 'shell' (a shell hole: roundish with a chewed edge) or 'blast' (ragged, with spikes). The
    same seed always gives the same shape."""
    import random as _r
    rng = _r.Random(seed)
    if kind == 'round':
        n = n or 24
        return [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    n = n or {'random': 32, 'shell': 48, 'blast': 40}.get(kind, 32)
    waves = [(k, rng.uniform(0, 2 * math.pi), rng.uniform(0.3, 1.0) / k) for k in range(2, 7)]
    sq = rng.uniform(0.7, 1.0) if kind != 'shell' else rng.uniform(0.85, 1.0)   # a bit squashed
    turn = rng.uniform(0, math.pi)
    rad = []
    for i in range(n):
        t = 2 * math.pi * i / n
        lump = sum(a * math.sin(k * t + ph) for k, ph, a in waves)
        if kind == 'random':
            r = 1.0 + 0.45 * lump
        elif kind == 'shell':
            r = 1.0 + 0.12 * lump + rng.uniform(-0.08, 0.08)
            if rng.random() < 0.1:
                r += rng.uniform(0.1, 0.25)          # a splinter out of the edge
        else:                                         # blast: lumpy, a few uneven spikes added below
            r = 0.7 + 0.3 * lump + rng.uniform(-0.06, 0.06)
        rad.append(max(0.3, r))
    if kind == 'blast':
        for _k in range(rng.randint(5, 9)):
            j, h, w = rng.randrange(n), rng.uniform(0.2, 0.65), rng.randint(1, 2)
            for d in range(-w, w + 1):
                rad[(j + d) % n] += h * (1.0 - abs(d) / (w + 1.0))
    mx = max(rad)
    pts = []
    for i, r in enumerate(rad):
        t = 2 * math.pi * i / n
        x, y = r / mx * math.cos(t), r / mx * math.sin(t) * sq
        pts.append((x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)))
    return pts


DAMAGE_SHAPES = [("Round", 'round'), ("Random", 'random'), ("Shell hole", 'shell'), ("Blast", 'blast')]


class PartsView(QWidget):
    """The building, coloured by what Age It will do to each part. Drag to turn, the wheel to zoom."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parts = []
        self.off = set()
        self.yaw, self.pitch, self.zoom = -35.0, 25.0, 1.0
        self._press = None
        self._polys = []
        self._drawn = []
        self.zones = []                  # collapses drawn on the picture: [{'c': (x, y, z), 'r': r}]
        self.drawing = False             # Draw a collapse is on
        self.on_zones = None
        self._circle = None
        self.shape = 'random'            # the shape of a drawn collapse (DAMAGE_SHAPES)
        self._seed = 1
        self.setMinimumSize(320, 300)
        self.setMouseTracking(True)

    def set_parts(self, parts, off):
        self.parts = parts
        self.off = set(off)
        polys = []
        for i, pt in enumerate(parts):
            if 'polys' not in pt:
                try:
                    pt['polys'] = _wall_polys(pt['mesh'], pt['m'])
                except Exception:
                    pt['polys'] = []
            ps = sorted(pt['polys'], key=lambda q: -abs(q['area']))[:1500]
            polys += [(i, q) for q in ps]
        self._polys = polys
        self.update()

    def _project(self):
        pts = [q for _i, p in self._polys for q in p['pts']]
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
        return rot, s, self.width() / 2.0, (self.height() + 24) / 2.0, (cy, sy, cp, sp)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath, QBrush
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(236, 238, 240))
        p.setPen(QColor(70, 70, 70))
        p.drawText(QRectF(6, 4, self.width() - 12, 22), Qt.AlignLeft | Qt.AlignVCenter,
                   "Coloured by what gets aged (Key tab). Drag to turn, wheel to zoom." if self.parts else
                   "Pick the building on the Start here page to see it here.")
        pr = self._project()
        if pr is None:
            p.end()
            return
        rot, s, ox, oy, (cy, sy, cp, sp) = pr
        self._pr = pr
        self._drawn = []
        items = []
        for i, poly in self._polys:
            rr = [rot(q) for q in poly['pts']]
            n = poly['n']
            ny = (n[0] * sy + n[1] * cy) * cp + n[2] * sp
            items.append((sum(r[1] for r in rr) / len(rr), i, rr, poly, ny))
        items.sort(key=lambda t: -t[0])
        for _d, i, rr, poly, facing in items:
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
            role = self.parts[i]['role']
            base = (205, 205, 208) if role in self.off else KIND_COLOUR.get(role, (200, 200, 200))
            light = 0.65 + 0.35 * min(1.0, abs(facing))
            p.setBrush(QBrush(QColor(*[int(min(255, c * light)) for c in base])))
            p.setPen(QPen(QColor(90, 90, 90), 0.5))
            p.drawPath(path)
            self._drawn.append((path, poly))
        # the collapses drawn so far
        for z in self.zones:
            if z.get('loop'):
                from PySide6.QtGui import QPolygonF
                poly = QPolygonF([QPointF(ox + rot(q)[0] * s, oy - rot(q)[2] * s) for q in z['loop']])
                p.setBrush(QBrush(QColor(200, 30, 30, 70)))
                p.setPen(QPen(QColor(200, 30, 30), 2.0, Qt.DashLine))
                p.drawPolygon(poly)
                continue
            r_ = rot(z['c'])
            cx, cyy, rr = ox + r_[0] * s, oy - r_[2] * s, z['r'] * s
            p.setBrush(QBrush(QColor(200, 30, 30, 70)))
            p.setPen(QPen(QColor(200, 30, 30), 2.0, Qt.DashLine))
            p.drawEllipse(QPointF(cx, cyy), rr, rr)
        if self._circle is not None:
            from PySide6.QtGui import QPolygonF
            (x0, y0), rr = self._circle
            p.setBrush(QBrush(QColor(200, 30, 30, 50)))
            p.setPen(QPen(QColor(200, 30, 30), 2.0))
            p.drawPolygon(QPolygonF([QPointF(x0 + rr * a, y0 - rr * b)
                                     for a, b in damage_outline(self.shape, self._seed)]))
        if self.drawing:
            p.setPen(QColor(170, 20, 20))
            p.drawText(QRectF(6, self.height() - 26, self.width() - 12, 22), Qt.AlignLeft | Qt.AlignVCenter,
                       "Drag out the damage on the building - a new shape each time.")
        p.end()

    def _point_at(self, X, Y):
        """The spot on the building under the mouse, in the model (or None)."""
        pr = getattr(self, '_pr', None)
        if pr is None:
            return None
        rot, s, ox, oy, (cy, sy, cp, sp) = pr
        x, z = (X - ox) / s, (oy - Y) / s
        for path, poly in reversed(self._drawn):
            if not path.contains(QPointF(X, Y)):
                continue
            n = poly['n']
            nx, ny = n[0] * cy - n[1] * sy, n[0] * sy + n[1] * cy
            ny, nz = ny * cp + n[2] * sp, -ny * sp + n[2] * cp
            q = rot(poly['pts'][0])
            if abs(ny) < 1e-6:
                y = q[1]
            else:
                y = q[1] + (nx * (q[0] - x) + nz * (q[2] - z)) / ny
            # turned back into the model's own places
            y2, z2 = y * cp - z * sp, y * sp + z * cp
            x3, y3 = x * cy + y2 * sy, -x * sy + y2 * cy
            pts = [qq for _i, pp in self._polys for qq in pp['pts']]
            c = _mid(pts)
            self._hit_normal = tuple(n)
            return (x3 + c[0], y3 + c[1], z2 + c[2])
        return None

    def mousePressEvent(self, ev):
        if self.drawing:
            import random as _r
            self._seed = _r.randrange(1, 10 ** 9)       # a new shape each time
        self._press = (ev.position() if hasattr(ev, 'position') else ev.pos(), self.yaw, self.pitch)

    def mouseMoveEvent(self, ev):
        pos = ev.position() if hasattr(ev, 'position') else ev.pos()
        if self._press is not None and ev.buttons():
            p0, y0, t0 = self._press
            if self.drawing:
                self._circle = ((p0.x(), p0.y()), math.hypot(pos.x() - p0.x(), pos.y() - p0.y()))
                self.update()
                return
            self.yaw = y0 + (pos.x() - p0.x()) * 0.5
            self.pitch = max(-89.0, min(89.0, t0 + (pos.y() - p0.y()) * 0.5))
            self.update()

    def mouseReleaseEvent(self, ev):
        pos = ev.position() if hasattr(ev, 'position') else ev.pos()
        if self.drawing and self._press is not None:
            p0 = self._press[0]
            rr = math.hypot(pos.x() - p0.x(), pos.y() - p0.y())
            self._circle = None
            c = self._point_at(p0.x(), p0.y())
            pr = getattr(self, '_pr', None)
            if c is not None and rr > 4 and pr is not None:
                # 1.5: a circle on the face you pressed on, cut in from there (how deep: Ruin page) - not a
                # ball right through everything
                r = rr / pr[1]
                n = _unit(getattr(self, '_hit_normal', (0.0, 0.0, 1.0)))
                a = _unit((n[1], -n[0], 0.0)) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
                b = (n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0])
                # screen right is the view's right, screen up is up: keep the shape as it looked when drawn
                yaw = math.radians(self.yaw)
                sr = (math.cos(yaw), -math.sin(yaw), 0.0)
                su = (0.0, 0.0, 1.0)
                ra = _unit(_vsub(sr, tuple(n[i] * _vdot(sr, n) for i in range(3))))
                if _vlen(ra) < 1e-6:
                    ra = a
                rb = (n[1] * ra[2] - n[2] * ra[1], n[2] * ra[0] - n[0] * ra[2], n[0] * ra[1] - n[1] * ra[0])
                if _vdot(rb, su) < 0 and abs(n[2]) < 0.9:
                    rb = (-rb[0], -rb[1], -rb[2])
                loop = [[c[i] + r * (x * ra[i] + y * rb[i]) for i in range(3)]
                        for x, y in damage_outline(self.shape, self._seed)]
                self.zones.append({'loop': loop, 'n': [-n[0], -n[1], -n[2]], 'depth': None, 'c': c, 'r': r})
                if self.on_zones:
                    self.on_zones()
            self.update()
        self._press = None

    def wheelEvent(self, ev):
        d = ev.angleDelta().y()
        self.zoom = max(0.3, min(8.0, self.zoom * (1.15 if d > 0 else 1 / 1.15)))
        self.update()


class KeyView(QWidget):
    """What each colour in the picture is."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 300)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(250, 250, 248))
        y = 14
        p.setPen(QColor(40, 40, 40))
        p.drawText(QRectF(12, y, self.width() - 24, 20), Qt.AlignLeft | Qt.AlignVCenter, "What gets aged:")
        y += 28
        what = {"tiles": "slip, go missing in holes", "ridge": "come off", "roof": "sags",
                "flashing": "sags with the roof", "wall": "bricks fall out, cracks, bare patches, chips, boards",
                "glass": "panes go, panes break", "gutter": "sags", "downpipe": "breaks off",
                "chimney": "leans", "pot": "go missing", "timber": "boards go, boards hang off",
                "barrel": "bricks fall out", "other": "only cut by collapses and broken tops"}
        for role, label, col in KINDS:
            p.setPen(QPen(QColor(90, 90, 90), 0.8))
            p.setBrush(QColor(*col))
            p.drawRect(QRectF(14, y + 2, 22, 16))
            p.setPen(QColor(30, 30, 30))
            p.drawText(QRectF(46, y, self.width() - 56, 20), Qt.AlignLeft | Qt.AlignVCenter,
                       "%s - %s" % (label, what.get(role, "")))
            y += 26
        p.setPen(QPen(QColor(90, 90, 90), 0.8))
        p.setBrush(QColor(205, 205, 208))
        p.drawRect(QRectF(14, y + 2, 22, 16))
        p.setPen(QColor(30, 30, 30))
        p.drawText(QRectF(46, y, self.width() - 56, 20), Qt.AlignLeft | Qt.AlignVCenter, "Left as it is (unticked)")
        p.end()


class AgeItDialog(QDialog):
    CUSTOM = "-- Custom --"

    def __init__(self, viewport, tool=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self.parts = []
        self.k = 1.0
        self._tops = []
        self.user_presets = load_presets()
        self._busy = False
        self._job_obj = None
        self._job_started = 0.0
        self._seen = None
        self.sp = {}
        st = load_settings()

        lay = QVBoxLayout(self)
        self.info_box = QLabel(INFO_TEXT)
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)
        side = QHBoxLayout()
        lay.addLayout(side, 1)
        self.views = QTabWidget()
        self.view = PartsView()
        pv = QWidget()
        pl = QVBoxLayout(pv)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.addWidget(self.view, 1)
        zr = QHBoxLayout()
        self.b_draw = QPushButton("Draw a collapse")
        self.b_draw.setCheckable(True)
        self.b_draw.setToolTip("Then press on the building and drag out the damage (pick its Shape): everything in it collapses - "
                               "right through, with a heap of rubble below. Draw as many as you like. Click "
                               "it again to go back to turning the picture.")
        self.b_use_drawn = QPushButton("Use the shapes I've drawn")
        self.b_use_drawn.setToolTip("Draw a circle on the model itself where you want the damage - IngeTrazo's "
                                    "Circle tool on a wall, deck or road (or Rectangle / Line) - select them (or the "
                                    "faces they make), then click this. Each one becomes the Shape picked, the same size "
                                    "(Round keeps it as drawn); on top of a deck or road it's a shell hole. Each shape is cut in from where you drew it (how deep: Ruin "
                                    "page), with a ragged edge and rubble below.")
        self.cb_shape = QComboBox()
        for label, k in DAMAGE_SHAPES:
            self.cb_shape.addItem(label, k)
        self.cb_shape.setToolTip("The shape of each collapse you draw: Round, Random (a lumpy blob), Shell hole "
                                 "(roundish with a chewed edge) or Blast (ragged with spikes). Every one you "
                                 "draw comes out a new shape.")
        self.b_undo_zone = QPushButton("Undo last")
        self.b_clear_zones = QPushButton("Clear all")
        self.lbl_zones = QLabel("")
        # 3.8: these live on the Damage page now
        self.views.addTab(pv, "Preview")
        self.views.addTab(KeyView(), "Key")
        side.addWidget(self.views, 1)
        self.view.on_zones = self._zones_changed
        _sk = [k for _l, k in DAMAGE_SHAPES]
        _cur = load_settings().get('damage_shape', 'random')
        self.cb_shape.setCurrentIndex(_sk.index(_cur) if _cur in _sk else 1)
        self.view.shape = self.cb_shape.currentData()

        def _shape_changed(*_):
            self.view.shape = self.cb_shape.currentData()
            save_settings(damage_shape=self.view.shape)
        self.cb_shape.currentIndexChanged.connect(_shape_changed)
        self.b_draw.toggled.connect(self._draw_toggled)
        self.b_use_drawn.clicked.connect(self.use_drawn)
        self.b_undo_zone.clicked.connect(lambda: (self.view.zones.pop() if self.view.zones else None,
                                                  self._zones_changed()))
        self.b_clear_zones.clicked.connect(lambda: (self.view.zones.clear(), self._zones_changed()))
        self.tabs = TwoRowTabs(2)
        side.addWidget(self.tabs, 1)
        self._start_page(st)
        for page in ("Roof", "Walls", "Windows", "Gutters & chimneys", "Timber", "Ruin", "Damage"):
            self._fields_page(page)
        self._program_page(st)

        # ---- presets ----
        prow = QHBoxLayout()
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        prow.addWidget(self.cb_preset, 1)
        b_up = QPushButton("▲")
        b_dn = QPushButton("▼")
        b_up.setToolTip("Moves the preset you have open up the list.")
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
        lay.addLayout(prow)

        brow = QHBoxLayout()
        self.btn_make = QPushButton("Age it")
        self.btn_make.setDefault(True)
        self.btn_back = QPushButton("Bring it back")
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.toggled.connect(self.info_box.setVisible)
        self.cb_lasttab = QCheckBox("Open at the last page used")
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        b_close = QPushButton("Close")
        self.b_reset = QPushButton("Reset to defaults")
        brow.addWidget(self.btn_make)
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
        elif not last:
            self.refresh_presets(select="Neglected")
        self._watch = QTimer(self)
        self._watch.timeout.connect(self.watch_job)
        self._watch.start(2000)
        if st.get('last_job') and os.path.isfile(st['last_job']):
            self._job_obj = st['last_job']
        QTimer.singleShot(150, self._first_find)

    # ---- pages ----
    def _page(self, title):
        from PySide6.QtWidgets import QScrollArea, QFrame
        pg = QWidget()
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QFrame.NoFrame)
        sa.setWidget(pg)
        self.tabs.addTab(sa, title.replace("&", "&&&&"))
        return pg

    def _start_page(self, st):
        lay = QVBoxLayout(self._page("Start here"))
        info = QLabel("Pick the building, untick anything you want left as it is, pick how old it looks "
                      "(Preset, at the bottom) and click Age it. Blender opens with it aged - then Bring it back.")
        info.setWordWrap(True)
        lay.addWidget(info)
        row = QHBoxLayout()
        row.addWidget(QLabel("Building:"))
        self.cb_building = QComboBox()
        row.addWidget(self.cb_building, 1)
        b_sel = QPushButton("Use the selected one")
        row.addWidget(b_sel)
        lay.addLayout(row)
        b_find = QPushButton("Find the parts again")
        lay.addWidget(b_find)
        self.lst_kinds = QListWidget()
        self.lst_kinds.setToolTip("The parts found, by kind. Untick a kind to leave it as it is.")
        lay.addWidget(self.lst_kinds, 1)
        hrow = QHBoxLayout()
        hrow.addWidget(QLabel("How bad:"))
        self.sp_sev = QSpinBox()
        self.sp_sev.setRange(5, 300)
        self.sp_sev.setSingleStep(10)
        self.sp_sev.setSuffix(" %")
        self.sp_sev.setValue(int(st.get('severity', 100) or 100))
        self.sp_sev.setToolTip("Turns everything up or down together: 100 % is the preset as it is, 50 % half as "
                               "bad (half the slates gone, half the collapses, walls broken half as far down), "
                               "150 % half as bad again. Sizes stay the same.")
        hrow.addWidget(self.sp_sev)
        hrow.addStretch(1)
        lay.addLayout(hrow)
        self.sp_sev.valueChanged.connect(lambda v_: save_settings(severity=int(v_)))
        srow = QHBoxLayout()
        srow.addWidget(QLabel("Pattern:"))
        self.sp_seed = QSpinBox()
        self.sp_seed.setRange(1, 99999)
        srow.addWidget(self.sp_seed)
        srow.addStretch(1)
        lay.addLayout(srow)
        self.sp['seed'] = self.sp_seed
        self.sp_seed.valueChanged.connect(self._touched)
        self.cb_building.currentIndexChanged.connect(lambda _i: None if self._busy else self.find())
        b_sel.clicked.connect(lambda: (self.refresh_buildings(use_selected=True), self.find()))
        b_find.clicked.connect(self.find)
        self.lst_kinds.itemChanged.connect(self._kinds_changed)

    def _fields_page(self, page):
        fl = _form(self._page(page))
        if page == "Damage":
            # 3.8: marking where the damage goes, then the settings for decks and roads
            info = QLabel("Put damage where you want it: draw circles on the model with IngeTrazo's Circle tool, "
                          "select them and click Use the shapes I've drawn - or Draw a collapse on the picture. "
                          "Each one comes out the Shape picked. On top of a deck or road it's a shell hole.")
            info.setWordWrap(True)
            fl.addRow(info)
            fl.addRow(QLabel("Shape:"), self.cb_shape)
            r1 = QHBoxLayout()
            r1.addWidget(self.b_use_drawn)
            r1.addWidget(self.b_draw)
            fl.addRow(r1)
            r2 = QHBoxLayout()
            r2.addWidget(self.b_undo_zone)
            r2.addWidget(self.b_clear_zones)
            r2.addWidget(self.lbl_zones, 1)
            fl.addRow(r2)
            line = QLabel("Decks and roads")
            line.setStyleSheet("font-weight: bold; margin-top: 8px;")
            fl.addRow(line)
        for pg, key, label, lo, hi, dec, unit, _dv, tip in FIELDS:
            if pg != page:
                continue
            sb = QDoubleSpinBox()
            sb.setRange(lo, hi)
            sb.setDecimals(dec)
            sb.setSuffix(unit)
            sb.setToolTip(tip)
            lab = QLabel(label)
            lab.setToolTip(tip)
            fl.addRow(lab, sb)
            self.sp[key] = sb
            sb.valueChanged.connect(self._touched)

    def _program_page(self, st):
        lay = QVBoxLayout(self._page("Program"))
        info = QLabel("Age It uses Blender (free from blender.org) to do the ageing. It has to be installed.")
        info.setWordWrap(True)
        lay.addWidget(info)
        lay.addWidget(QLabel("Blender:"))
        self.ed_blender = QLineEdit(st.get('blender') or find_blender(""))
        lay.addWidget(self.ed_blender)
        r = QHBoxLayout()
        b_find = QPushButton("Find it")
        b_pick = QPushButton("Choose...")
        r.addWidget(b_find)
        r.addWidget(b_pick)
        r.addStretch(1)
        lay.addLayout(r)
        lay.addWidget(QLabel("The aged parts are saved in:"))
        self.ed_work = QLineEdit(st.get('work_dir') or WORK_DIR)
        lay.addWidget(self.ed_work)
        r2 = QHBoxLayout()
        b_w = QPushButton("Choose...")
        b_wo = QPushButton("Open folder")
        r2.addWidget(b_w)
        r2.addWidget(b_wo)
        r2.addStretch(1)
        lay.addLayout(r2)
        self.cb_keep = QCheckBox("Keep Blender's file")
        self.cb_keep.setChecked(bool(st.get('keep_blend', True)))
        lay.addWidget(self.cb_keep)
        lay.addWidget(QLabel("When the aged parts come back:"))
        self.cb_back = QComboBox()
        for label, mode in BACK_MODES:
            self.cb_back.addItem(label, mode)
        i = next((i for i, (_l, m) in enumerate(BACK_MODES) if m == st.get('back_mode2', 'beside')), 0)
        self.cb_back.setCurrentIndex(i)
        lay.addWidget(self.cb_back)
        lay.addStretch(1)
        b_find.clicked.connect(lambda: self.ed_blender.setText(find_blender("") or self.ed_blender.text()))
        b_pick.clicked.connect(self.pick_blender)
        b_w.clicked.connect(self.pick_work)
        b_wo.clicked.connect(lambda: self._open_in_windows(self.ed_work.text() or WORK_DIR))
        self.ed_blender.editingFinished.connect(lambda: save_settings(blender=self.ed_blender.text().strip()))
        self.cb_keep.toggled.connect(lambda on: save_settings(keep_blend=bool(on)))
        self.cb_back.currentIndexChanged.connect(lambda _i: save_settings(back_mode2=self.cb_back.currentData()))

    def pick_blender(self):
        try:
            opt = QFileDialog.Option.DontUseNativeDialog
        except Exception:
            opt = QFileDialog.DontUseNativeDialog
        path, _f = QFileDialog.getOpenFileName(self, "Where is Blender?", os.path.dirname(self.ed_blender.text()),
                                               "Blender (blender*.exe blender*);;All files (*)", options=opt)
        if path:
            self.ed_blender.setText(_main_exe(path))
            save_settings(blender=self.ed_blender.text())

    def pick_work(self):
        d = QFileDialog.getExistingDirectory(self, "Save the aged parts in", self.ed_work.text() or WORK_DIR)
        if d:
            self.ed_work.setText(d)
            save_settings(work_dir=d)

    def _open_in_windows(self, folder):
        try:
            os.makedirs(folder, exist_ok=True)
            if hasattr(os, "startfile"):
                os.startfile(folder)
        except Exception as e:
            self.say("Couldn't open the folder: %s" % e, True)

    # ---- the building and its parts ----
    def _first_find(self):
        try:
            self.refresh_buildings()
            self.find()
        except Exception as e:
            print("%s: couldn't find the parts by itself: %s" % (PLUGIN_NAME, e))

    def refresh_buildings(self, use_selected=False):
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
            chosen = max(tops, key=_model_size)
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
        i = self.cb_building.currentData()
        if scene is None or i is None or i >= len(self._tops):
            self.parts = []
            self._fill_kinds()
            return
        if getattr(self, '_zone_top', None) is not self._tops[i]:
            self.view.zones = []
            self._zone_top = self._tops[i]
            self._zones_changed()
        try:
            self.parts, self.k = find_parts(scene, self._tops[i])
        except Exception as e:
            self.parts = []
            self.say("Couldn't look through the building: %s" % e, True)
        self._fill_kinds()
        n = len(self.parts)
        self.say("Found %d part%s Age It knows. Pick how old it looks and click Age it." % (n, "" if n == 1 else "s")
                 if n else "Nothing found that Age It knows - it works on the parts the other 3D plugins make.",
                 not n)

    def _fill_kinds(self):
        off = load_settings().get('kinds') or {}
        self._busy = True
        self.lst_kinds.clear()
        counts = {}
        for p in self.parts:
            counts[p['role']] = counts.get(p['role'], 0) + 1
        for role, label, _c in KINDS:
            if not counts.get(role):
                continue
            it = QListWidgetItem("%s  (%d)" % (label, counts[role]))
            it.setData(Qt.UserRole, role)
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
            it.setCheckState(Qt.Unchecked if off.get(role) is False else Qt.Checked)
            self.lst_kinds.addItem(it)
        self._busy = False
        self.view.set_parts(self.parts, self.kinds_off())

    def kinds_off(self):
        out = []
        for r in range(self.lst_kinds.count()):
            it = self.lst_kinds.item(r)
            if it.checkState() != Qt.Checked:
                out.append(it.data(Qt.UserRole))
        return out

    def _kinds_changed(self, _it=None):
        if self._busy:
            return
        kinds = dict(load_settings().get('kinds') or {})
        for r in range(self.lst_kinds.count()):
            it = self.lst_kinds.item(r)
            kinds[it.data(Qt.UserRole)] = it.checkState() == Qt.Checked
        save_settings(kinds=kinds)
        self.view.set_parts(self.parts, self.kinds_off())

    def _draw_toggled(self, on):
        self.view.drawing = bool(on)
        self.view.setCursor(Qt.CrossCursor if on else Qt.ArrowCursor)
        self.view.update()

    def use_drawn(self):
        scene = getattr(self.viewport, 'scene', None)
        i = self.cb_building.currentData()
        top = self._tops[i] if i is not None and i < len(self._tops) else None
        skip = set(id(g) for g, _m in _placements(top)) if top is not None else None
        shapes = drawn_shapes(scene, skip) if scene is not None else []
        if len(shapes) > 30:
            QMessageBox.information(self, PLUGIN_NAME, "That's %d shapes - it looks like the whole building (or a "
                                                       "wall) is selected, not just what you've drawn. Select only "
                                                       "the lines you drew round what collapses (or the face they "
                                                       "make), then click again." % len(shapes))
            return
        if not shapes:
            QMessageBox.information(self, PLUGIN_NAME, "Nothing drawn is selected. Draw round what collapses on "
                                                       "the model (Rectangle, Circle or Line tool, on the wall), "
                                                       "select the lines or the face they make, then click this.")
            return
        allp = [q for p in self.parts for q in (p.get('polys') and [qq for pp in p['polys'] for qq in pp['pts']]
                                                or part_mesh_data(p)[0][:50])]
        centre = _mid(allp) if allp else None
        depth = float(self.sp['collapse_depth'].value()) * (self.k or 1.0)
        for loop in shapes:
            n = _unit(_newell(loop))
            c = (sum(q[0] for q in loop) / len(loop), sum(q[1] for q in loop) / len(loop),
                 sum(q[2] for q in loop) / len(loop))
            if centre is not None and _vdot(_vsub(centre, c), n) < 0:
                n = (-n[0], -n[1], -n[2])                 # cut in towards the middle of the building
            r = max(_vlen(_vsub(q, c)) for q in loop)
            if self.view.shape != 'round':
                # 3.7: a circle (or any shape) drawn on the model becomes the Shape picked, same place and size
                import random as _r
                nn = _unit(_newell(loop))
                a = _unit((nn[1], -nn[0], 0.0)) if abs(nn[2]) < 0.9 else (1.0, 0.0, 0.0)
                b = (nn[1] * a[2] - nn[2] * a[1], nn[2] * a[0] - nn[0] * a[2], nn[0] * a[1] - nn[1] * a[0])
                if abs(nn[2]) < 0.9 and b[2] < 0:
                    b = (-b[0], -b[1], -b[2])
                rs = sum(_vlen(_vsub(q, c)) for q in loop) / len(loop)       # about its size, not its far corner
                loop = [tuple(c[i] + rs * (x * a[i] + y * b[i]) for i in range(3))
                        for x, y in damage_outline(self.view.shape, _r.randrange(1, 10 ** 9))]
                r = max(_vlen(_vsub(q, c)) for q in loop)
            self.view.zones.append({'loop': [list(q) for q in loop], 'n': list(n), 'depth': depth,
                                    'c': c, 'r': r})
        self._zones_changed()
        self.say("%d shape%s you've drawn will collapse - click Age it." % (len(shapes), "" if len(shapes) == 1 else "s"))

    def _zones_changed(self):
        n = len(self.view.zones)
        self.lbl_zones.setText("%d collapse%s drawn" % (n, "" if n == 1 else "s") if n else "")
        self.view.update()

    # ---- Blender ----
    def make_it(self):
        if not self.parts:
            self.find()
        off = set(self.kinds_off())
        vals = self.get_values()
        save_settings(**vals)
        sev = self.sp_sev.value() / 100.0
        if abs(sev - 1.0) > 1e-6:                          # How bad: everything up or down together
            vals = _scaled(vals, sev)
            for k_ in [f[1] for f in FIELDS if f[6] == " %"]:
                vals[k_] = min(100.0, vals[k_])
            for k_ in ('cracks', 'patches', 'chips', 'holes_through', 'collapses', 'deck_holes', 'potholes'):
                vals[k_] = float(int(round(vals[k_])))
        zones = list(self.view.zones)
        parts = [p for p in self.parts if p['role'] not in off and wanted(p, vals, zones)]
        if not parts:
            self.tabs.setCurrentIndex(0)
            QMessageBox.information(self, PLUGIN_NAME, "Nothing to age: pick the building (Start here), and make "
                                                       "sure some kinds are ticked and some settings aren't 0.")
            return
        prog = self.ed_blender.text().strip() or find_blender("")
        if not prog or not os.path.isfile(prog):
            self.tabs.setCurrentIndex(self.tabs.count() - 1)
            QMessageBox.information(self, PLUGIN_NAME, "Blender wasn't found. Age It needs Blender (free from "
                                                       "blender.org): install it, then click Find it, or Choose... "
                                                       "and pick it (Program page).")
            return
        self.say("Getting the building ready for Blender...")
        try:
            from PySide6.QtWidgets import QApplication
            QApplication.processEvents()
        except Exception:
            pass
        try:
            job, script, obj = make_job(parts, vals, self.k, self.ed_work.text() or WORK_DIR, self.cb_keep.isChecked(),
                                        zones)
        except Exception as e:
            self.say("Couldn't get the building ready: %s" % e, True)
            return
        msg, warn, proc = open_blender(prog, script, job, background=True)
        if warn:
            self.say(msg, warn)
            return
        self._job_obj = obj
        self._job_started = time.time()
        self._seen = None
        self._proc = proc
        self._prog = prog
        self._job_dir = os.path.dirname(job)
        self.btn_make.setEnabled(False)
        self.say(self._busy_text())
        save_settings(last_job=obj)
        try:
            self._watch.start(1000)
        except Exception:
            pass

    def _busy_text(self):
        t = int(time.time() - (getattr(self, '_proc_t0', None) or self._job_started))
        return ("Blender is ageing it in the background - %d:%02d so far. A big building (a bricked bridge, a "
                "blitz) can take several minutes: please wait, and leave IngeTrazo open. Blender opens to show "
                "it when it's done." % (t // 60, t % 60))

    def watch_job(self):
        proc = getattr(self, '_proc', None)
        if proc is not None:
            if not hasattr(self, '_proc_t0') or self._proc_t0 is None:
                self._proc_t0 = self._job_started
            code = proc.poll()
            if code is None:
                self.say(self._busy_text())
                return
            took = int(time.time() - self._proc_t0)
            self._proc = None
            self._proc_t0 = None
            self.btn_make.setEnabled(True)
            ok = self._job_obj and os.path.isfile(self._job_obj) and \
                os.path.getmtime(self._job_obj) >= self._job_started - 1
            if not ok:
                tail = ""
                try:
                    lines = open(os.path.join(self._job_dir, "blender_log.txt"), encoding="utf-8",
                                 errors="replace").read().strip().splitlines()
                    tail = " ".join(l for l in lines[-4:] if l.strip())[-300:]
                except Exception:
                    pass
                self.say("Blender stopped without finishing (after %d:%02d). %s" % (took // 60, took % 60, tail),
                         True)
                return
            self._job_started = 0.0
            self._seen = os.path.getmtime(self._job_obj)
            blend = os.path.join(self._job_dir, "aged.blend")
            shown = ""
            if os.path.isfile(blend):
                m_, w_, _p = open_blender(self._prog, os.path.join(self._job_dir, "age_it_blender.py"), blend)
                shown = "" if w_ else " Blender is opening to show it."
            self.say("It's aged (took %d:%02d) - click Bring it back.%s Not happy? 'Age it again' in Blender's "
                     "Age It panel (N key) for a new pattern." % (took // 60, took % 60, shown))
            try:
                self._watch.start(2000)
            except Exception:
                pass
            return
        if not self._job_obj:
            return
        try:
            if not os.path.isfile(self._job_obj):
                return
            t = os.path.getmtime(self._job_obj)
        except Exception:
            return
        if self._job_started and t >= self._job_started - 1:
            self._job_started = 0.0
            self._seen = t
            self.say("It's aged - have a look in Blender. Not happy? 'Age it again' in Blender's Age It panel (N "
                     "key) for a new pattern. Then click Bring it back.")
            return
        if self._seen is not None and t > self._seen + 0.5:
            self._seen = t
            self.say("A new pattern was sent from Blender - click Bring it back to use it.")

    def bring_back_clicked(self):
        path = self._job_obj
        if not path or not os.path.isfile(path):
            try:
                opt = QFileDialog.Option.DontUseNativeDialog
            except Exception:
                opt = QFileDialog.DontUseNativeDialog
            path, _f = QFileDialog.getOpenFileName(self, "Aged parts to bring back", self.ed_work.text(),
                                                   "Aged parts (*.obj)", options=opt)
            if not path:
                if self._job_started:
                    self.say("Blender hasn't finished yet - wait for it, then try again.", True)
                return
        st = load_settings()
        if not st.get('back_warned'):
            box = QMessageBox(self)
            box.setWindowTitle(PLUGIN_NAME)
            box.setIcon(QMessageBox.Information)
            box.setText("<b>Before you bring it back</b>")
            box.setInformativeText(
                "On a big building (a bricked bridge, a blitz) this can take a few minutes, and IngeTrazo looks "
                "busy while it works - a box shows how far it has got. Leave it to finish.<br><br>"
                "The aged copy is a different shape from your model: it has been cut, cracked and broken, with "
                "bricks and stones gone and heaps of rubble added. Check it in Scale Studio before you print, "
                "and keep the original (Bring it back puts the aged copy beside it, so it's still there).")
            cb = QCheckBox("Don't tell me again")
            box.setCheckBox(cb)
            box.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
            if box.exec() != QMessageBox.Ok:
                return
            if cb.isChecked():
                save_settings(back_warned=True)
        self.say("Bringing it back...")
        from PySide6.QtWidgets import QApplication, QProgressDialog
        t0 = time.time()
        dlg = QProgressDialog("Bringing it back...", None, 0, 100, self)
        dlg.setWindowTitle(PLUGIN_NAME)
        dlg.setMinimumDuration(0)
        dlg.setMinimumWidth(420)
        try:
            dlg.setWindowModality(Qt.WindowModal)
        except Exception:
            pass
        dlg.show()
        QApplication.processEvents()

        def prog(i, n, name):
            t = int(time.time() - t0)
            dlg.setMaximum(max(1, n))
            dlg.setValue(min(i, n))
            dlg.setLabelText("Bringing it back - part %d of %d (%d:%02d so far)\n%s\n\nA big building can take a few "
                             "minutes. Please wait." % (i + 1, n, t // 60, t % 60, (name or "")[:60]))
            QApplication.processEvents()
        PROGRESS[0] = prog
        prog(0, 1, "reading the aged parts")
        mode = self.cb_back.currentData() or 'beside'
        if mode == 'beside':
            i = self.cb_building.currentData()
            top = self._tops[i] if i is not None and i < len(self._tops) else None
            if top is None:
                PROGRESS[0] = None
                dlg.close()
                self.say("Pick the building on Start here first.", True)
                return
            try:
                msg, warn = bring_back_beside(self.viewport, path, top)
            finally:
                PROGRESS[0] = None
                dlg.close()
        else:
            try:
                msg, warn = bring_back(self.viewport, path, mode)
            finally:
                PROGRESS[0] = None
                dlg.close()
        t = int(time.time() - t0)
        msg += "  (took %d:%02d)" % (t // 60, t % 60)
        self.say(msg, warn)
        if not warn:
            self.find()

    # ---- values ----
    def _touched(self, *_):
        if self._busy:
            return
        self._busy = True
        try:
            self.cb_preset.setCurrentIndex(0)
        finally:
            self._busy = False

    def get_values(self):
        out = {}
        for k, sb in self.sp.items():
            out[k] = int(sb.value()) if k == 'seed' else float(sb.value())
        return out

    def set_values(self, d):
        self._busy = True
        try:
            for k, sb in self.sp.items():
                if k in d:
                    try:
                        sb.setValue(int(d[k]) if k == 'seed' else float(d[k]))
                    except Exception:
                        pass
        finally:
            self._busy = False

    def reset_defaults(self):
        self.set_values(DEFAULTS)
        save_settings(**DEFAULTS)
        self.refresh_presets(select="Neglected")
        self.say("Settings back to how they start (Neglected).")

    def say(self, text, bad=False):
        self.lbl_status.setStyleSheet("color: #a02020;" if bad else "")
        self.lbl_status.setText(text)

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
            self.set_values({k: v for k, v in p.items() if k in DEFAULTS and k != 'seed'})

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


class AgeItTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+D"
    description = ("Makes a building old - weathered, neglected or derelict: sagging roof, slipped and missing "
                   "slates, fallen bricks, cracks, broken and boarded windows, sagging gutters and more "
                   "(needs Blender).")

    _dialog = None

    def on_activate(self, viewport):
        dlg = AgeItTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.viewport = viewport
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        dialog = AgeItDialog(viewport, tool=self, parent=viewport)
        AgeItTool._dialog = dialog

        def closed(*_):
            AgeItTool._dialog = None
        dialog.finished.connect(closed)
        eddy_window(dialog, PLUGIN_NAME, EDDY_TIPS, place=True)
        dialog.show()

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
